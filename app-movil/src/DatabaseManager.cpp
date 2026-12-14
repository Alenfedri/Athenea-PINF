// =============================================================================
//  DatabaseManager.cpp  -  Implementación del archivero (SQLite)
//  Cada función lleva un comentario que explica qué hace con palabras sencillas.
// =============================================================================
#include "DatabaseManager.h"
#include <QSqlQuery>
#include <QSqlError>
#include <QStandardPaths>
#include <QDir>
#include <QFileInfo>
#include <QDateTime>
#include <QCryptographicHash>
#include <QUuid>
#include <QJsonDocument>
#include <QJsonArray>
#include <QJsonObject>
#include <QFile>
#include <QRegularExpression>
#include <QSettings>
#include <QDebug>
#include <QtMath>
#include <QHash>
#include <QSet>

static qint64 nowMs() { return QDateTime::currentMSecsSinceEpoch(); }

static qint64 msToSec(qint64 ms)
{
    return ms > 0 ? (ms / 1000) : 0;
}

static int clampInt16(int v)
{
    return qBound(-32767, v, 32767);
}

DatabaseManager::DatabaseManager(QObject *parent) : QObject(parent)
{
    // Reloj para que la pantalla vea avanzar los segundos de una actividad.
    m_clock.setInterval(1000);
    connect(&m_clock, &QTimer::timeout, this, &DatabaseManager::activityTick);
    m_lastSync = QSettings().value("lastSync", 0).toLongLong();
}

// ---------------------------------------------------------------------------
//  Abrir (o crear) el archivo de la base de datos
// ---------------------------------------------------------------------------
bool DatabaseManager::open()
{
    // Carpeta privada de la app (el sistema la reserva solo para esta app).
    const QString dir = QStandardPaths::writableLocation(QStandardPaths::AppDataLocation);
    QDir().mkpath(dir);
    m_db = QSqlDatabase::addDatabase("QSQLITE");
    m_db.setDatabaseName(dir + "/vitaband.sqlite");
    if (!m_db.open()) { qWarning() << "No se pudo abrir la BD:" << m_db.lastError(); return false; }
    exec("PRAGMA foreign_keys = ON");
    createTables();
    return true;
}


//
// Comunicación API REST con el ordenador
//
QByteArray DatabaseManager::buildSyncPayload()
{
    if (!loggedIn()) return {};

    const QString ownerEmail = m_userEmail.trimmed().toLower();
    if (ownerEmail.isEmpty() || !ownerEmail.contains('@')) return {};

    QHash<qint64, QString> actIdToUid;
    QJsonArray actividadesArr;
    QSet<QString> incluidasActUids;

    QSqlQuery qActAll(m_db);
    qActAll.prepare("SELECT id, uid, type, start_ts, end_ts, synced FROM activities "
                    "WHERE user_id = ? AND end_ts IS NOT NULL AND end_ts >= start_ts ORDER BY start_ts ASC");
    qActAll.addBindValue(m_userId);
    qActAll.exec();
    while (qActAll.next()) {
        const qint64 actId = qActAll.value(0).toLongLong();
        QString actUid = qActAll.value(1).toString().trimmed();
        if (actUid.isEmpty()) actUid = QString("act-%1").arg(actId);
        actIdToUid[actId] = actUid;

        const qint64 startSec = qActAll.value(3).toLongLong() > 0 ? (qActAll.value(3).toLongLong() / 1000) : 0;
        const qint64 endSec   = qActAll.value(4).toLongLong() > 0 ? (qActAll.value(4).toLongLong() / 1000) : 0;
        const int actSynced   = qActAll.value(5).toInt();
        const QString tipo    = qActAll.value(2).toString().trimmed().left(40);

        if (actSynced == 0 && startSec > 0 && endSec >= startSec && !incluidasActUids.contains(actUid)) {
            incluidasActUids.insert(actUid);
            QJsonObject aObj{{"uid", actUid}, {"inicio", startSec}, {"fin", endSec}};
            if (!tipo.isEmpty()) aObj["tipo"] = tipo;
            actividadesArr << aObj;
        }
    }

    QJsonArray medicionesArr;
    QJsonArray ecgArr;

    QSqlQuery qMed(m_db);
    qMed.prepare("SELECT uuid, ts, hr, rr, temp, activity, kind, activity_id, has_ecg, ecg_data "
                 "FROM measurements WHERE user_id = ? AND synced = 0 ORDER BY ts ASC");
    qMed.addBindValue(m_userId);
    qMed.exec();

    while (qMed.next()) {
        const QString uid = qMed.value(0).toString().trimmed();
        const qint64 tsSec = qMed.value(1).toLongLong() > 0 ? (qMed.value(1).toLongLong() / 1000) : 0;
        const double hr = qMed.value(2).toDouble();
        if (uid.isEmpty() || tsSec <= 0 || hr < 20.0 || hr > 250.0) continue;

        QJsonObject mObj{{"uid", uid}, {"ts", tsSec}, {"bpm", hr}};

        const double rr = qMed.value(3).toDouble();
        if (!qMed.value(3).isNull() && rr >= 0.0 && rr <= 100.0) mObj["rpm"] = rr;

        const double temp = qMed.value(4).toDouble();
        if (!qMed.value(4).isNull() && temp >= 20.0 && temp <= 45.0) mObj["temp"] = temp;

        const int actLevel = qMed.value(5).toInt();
        if (!qMed.value(5).isNull() && (actLevel == 0 || actLevel == 1 || actLevel == 2 || actLevel == 255)) {
            mObj["actividad"] = actLevel;
        }

        const QString kind = qMed.value(6).toString().trimmed().toLower();
        const qint64 actId = qMed.value(7).toLongLong();
        const QString resolvedActUid = actIdToUid.value(actId);

        if (kind == "activity" && !resolvedActUid.isEmpty()) {
            mObj["etiqueta"] = "ACTIVIDAD";
            mObj["actividad_uid"] = resolvedActUid;
        } else {
            mObj["etiqueta"] = "PERIODICO";
        }

        medicionesArr << mObj;

        const bool hasEcg = qMed.value(8).toInt() == 1;
        const QVariantList samples = hasEcg ? parseEcg(qMed.value(9).toString()) : QVariantList();
        if (hasEcg && !samples.isEmpty()) {
            QJsonArray minsArr, maxsArr;
            const int n = qMin(static_cast<int>(samples.size()), 3600);
            for (int i = 0; i < n; ++i) {
                const int val = qBound(-32767, samples.at(i).toInt(), 32767);
                minsArr.append(val);
                maxsArr.append(val);
            }
            if (!minsArr.isEmpty()) {
                ecgArr << QJsonObject{
                    {"ts_inicio", tsSec},
                    {"paso_s", 1},
                    {"minimos", minsArr},
                    {"maximos", maxsArr}
                };
            }
        }
    }

    if (actividadesArr.isEmpty() && medicionesArr.isEmpty() && ecgArr.isEmpty()) {
        return {};
    }

    QJsonObject root{
        {"version", 1},
        {"usuario", ownerEmail},
        {"generado", QDateTime::currentDateTimeUtc().toString(Qt::ISODate)},
        {"actividades", actividadesArr},
        {"mediciones", medicionesArr},
        {"ecg", ecgArr}
    };

    return QJsonDocument(root).toJson(QJsonDocument::Compact);
}

bool DatabaseManager::exec(const QString &sql, const QVariantList &args)
{
    QSqlQuery q(m_db);
    q.prepare(sql);
    for (const auto &a : args) q.addBindValue(a);   // los "?" del SQL se rellenan con args
    if (!q.exec()) { qWarning() << "SQL:" << q.lastError().text() << sql; return false; }
    return true;
}

// Los "cajones" (tablas). Solo se crean si aún no existen.
void DatabaseManager::createTables()
{
    exec("CREATE TABLE IF NOT EXISTS users ("
         " id INTEGER PRIMARY KEY AUTOINCREMENT,"
         " username TEXT UNIQUE NOT NULL,"       // UNIQUE = no puede haber dos iguales (RF-41)
         " name TEXT, surname TEXT, email TEXT,"
         " salt TEXT NOT NULL, pass_hash TEXT NOT NULL,"   // NUNCA se guarda la contraseña en claro
         " created_at INTEGER)");
    exec("CREATE TABLE IF NOT EXISTS activities ("
         " id INTEGER PRIMARY KEY AUTOINCREMENT,"
         " uid TEXT,"
         " user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,"
         " type TEXT, start_ts INTEGER, end_ts INTEGER,"
         " avg_hr REAL, max_hr REAL, min_hr REAL, avg_rr REAL, avg_temp REAL,"
         " synced INTEGER DEFAULT 0)");
    exec("CREATE TABLE IF NOT EXISTS measurements ("
         " id INTEGER PRIMARY KEY AUTOINCREMENT,"
         " uuid TEXT UNIQUE NOT NULL,"             // identificador único: evita duplicados al sincronizar (RF-20)
         " user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,"
         " ts INTEGER NOT NULL,"                   // fecha y hora en milisegundos (RF-13)
         " hr REAL, rr REAL, temp REAL, activity INTEGER,"
         " kind TEXT NOT NULL,"                    // 'periodic', 'activity' o 'ecg' (RF-43)
         " activity_id INTEGER REFERENCES activities(id) ON DELETE CASCADE,"
         " has_ecg INTEGER DEFAULT 0,"             // 1 si lleva trazado ECG adjunto
         " ecg_data TEXT,"                         // muestras ECG serializadas
         " synced INTEGER DEFAULT 0)");            // 0 = pendiente, 1 = ya enviado (RF-21, 28)

    // Migración segura para bases de datos existentes creadas sin columnas nuevas.
    QSqlQuery actInfo(m_db);
    bool hasActUidCol = false;
    if (actInfo.exec("PRAGMA table_info(activities)")) {
        while (actInfo.next()) {
            if (actInfo.value(1).toString() == "uid") hasActUidCol = true;
        }
    }
    if (!hasActUidCol) exec("ALTER TABLE activities ADD COLUMN uid TEXT");
    exec("UPDATE activities SET uid = 'act-' || id WHERE uid IS NULL OR trim(uid) = ''");
    exec("CREATE UNIQUE INDEX IF NOT EXISTS idx_activities_uid ON activities(uid)");

    QSqlQuery info(m_db);
    bool hasEcgCol = false, hasEcgDataCol = false;
    if (info.exec("PRAGMA table_info(measurements)")) {
        while (info.next()) {
            const QString col = info.value(1).toString();
            if (col == "has_ecg") hasEcgCol = true;
            if (col == "ecg_data") hasEcgDataCol = true;
        }
    }
    if (!hasEcgCol) exec("ALTER TABLE measurements ADD COLUMN has_ecg INTEGER DEFAULT 0");
    if (!hasEcgDataCol) exec("ALTER TABLE measurements ADD COLUMN ecg_data TEXT");
    exec("CREATE INDEX IF NOT EXISTS idx_meas_user_ts ON measurements(user_id, ts)");  // búsquedas rápidas
}

// ---------------------------------------------------------------------------
//  Usuarios
// ---------------------------------------------------------------------------
QString DatabaseManager::hash(const QString &salt, const QString &pw)
{   // "Sal + contraseña" -> huella SHA-256. Es una huella: no se puede volver atrás.
    return QCryptographicHash::hash((salt + pw).toUtf8(), QCryptographicHash::Sha256).toHex();
}

QString DatabaseManager::registerUser(const QString &name, const QString &surname, const QString &username,
                                      const QString &email, const QString &password, const QString &confirm)
{
    static const QRegularExpression mailRe(R"(^[^@\s]+@[^@\s]+\.[^@\s]+$)");
    static constexpr int kMinPasswordLength = 10;      // longitud mínima obligatoria de la contraseña
    if (name.trimmed().isEmpty() || surname.trimmed().isEmpty() || username.trimmed().size() < 3) return "invalid";
    if (!mailRe.match(email).hasMatch()) return "email";
    if (password.size() < kMinPasswordLength) return "weak";
    if (password != confirm) return "mismatch";

    QSqlQuery q(m_db);
    q.prepare("SELECT 1 FROM users WHERE username = ?");
    q.addBindValue(username.trimmed());
    if (q.exec() && q.next()) return "exists";

    const QString salt = QUuid::createUuid().toString(QUuid::WithoutBraces);
    exec("INSERT INTO users(username,name,surname,email,salt,pass_hash,created_at) VALUES(?,?,?,?,?,?,?)",
         {username.trimmed(), name.trimmed(), surname.trimmed(), email.trimmed().toLower(),
          salt, hash(salt, password), nowMs()});
    return login(username, password) ? QString() : "invalid";   // tras registrarse, entra directamente
}

bool DatabaseManager::login(const QString &username, const QString &password)
{
    QSqlQuery q(m_db);
    q.prepare("SELECT id,name,email,salt,pass_hash FROM users WHERE username = ?");
    q.addBindValue(username.trimmed());
    if (!q.exec() || !q.next()) return false;
    if (hash(q.value(3).toString(), password) != q.value(4).toString()) return false;
    m_userId = q.value(0).toInt();
    m_displayName = q.value(1).toString();
    m_userEmail = q.value(2).toString().trimmed().toLower();
    purgeOld(30);       // al entrar, limpia mediciones periódicas de más de 30 días (RF-40)
    emit sessionChanged(); emit dataChanged();
    return true;
}

void DatabaseManager::logout()
{
    if (activityActive()) finishActivity();
    m_userId = 0; m_displayName.clear(); m_userEmail.clear();
    emit sessionChanged();
}

bool DatabaseManager::deleteAccount()
{
    if (!loggedIn()) return false;
    const bool ok = exec("DELETE FROM users WHERE id = ?", {m_userId});  // ON DELETE CASCADE borra sus datos
    logout();
    return ok;
}

// ---------------------------------------------------------------------------
//  Guardado automático (RF-12, 26, 30, 37)
// ---------------------------------------------------------------------------
QString DatabaseManager::serializeEcg(const QVariantList &samples)
{
    QStringList parts;
    parts.reserve(samples.size());
    for (const auto &v : samples) parts << QString::number(v.toInt());
    return parts.join(',');
}

QVariantList DatabaseManager::parseEcg(const QString &data)
{
    QVariantList out;
    if (data.isEmpty()) return out;
    const QStringList parts = data.split(',', Qt::SkipEmptyParts);
    out.reserve(parts.size());
    for (const auto &p : parts) out << p.toInt();
    return out;
}

void DatabaseManager::onSnapshot(double hr, double rr, double temp, int activity)
{
    if (!loggedIn() || hr <= 0) return;      // sin sesión o sin dato válido: no se guarda
    ++m_tick;
    if (activityActive()) saveMeasurement(hr, rr, temp, activity, "activity", m_activityId);   // detallado: 1/segundo
    if (m_tick % 10 == 0)  saveMeasurement(hr, rr, temp, activity, "periodic", 0);             // periódico: 1 cada 10 s
}

void DatabaseManager::onEcgSnapshot(double hr, double rr, double temp, int activity, const QVariantList &samples)
{
    if (!loggedIn() || hr <= 0 || samples.isEmpty()) return;
    const QString encoded = serializeEcg(samples);
    const qint64 now = nowMs();

    // Si acaba de guardarse una medición periódica/actividad en los últimos 3 s, adjuntamos el ECG ahí
    // para evitar filas duplicadas en el mismo instante.
    QSqlQuery q(m_db);
    q.prepare("SELECT id FROM measurements WHERE user_id=? AND ts >= ? AND has_ecg=0 ORDER BY ts DESC LIMIT 1");
    q.addBindValue(m_userId);
    q.addBindValue(now - 3000);
    if (q.exec() && q.next()) {
        exec("UPDATE measurements SET has_ecg=1, ecg_data=?, synced=0 WHERE id=?", {encoded, q.value(0).toLongLong()});
        emit dataChanged();
    } else {
        saveMeasurement(hr, rr, temp, activity, activityActive() ? "activity" : "periodic",
                        activityActive() ? m_activityId : 0, true, encoded);
        emit dataChanged();
    }
}

bool DatabaseManager::saveEcgRecord(double hr, double rr, double temp, int activity, const QVariantList &ecgSamples)
{
    if (!loggedIn() || hr <= 0 || ecgSamples.isEmpty()) return false;
    saveMeasurement(hr, rr, temp, activity, activityActive() ? "activity" : "ecg",
                    activityActive() ? m_activityId : 0, true, serializeEcg(ecgSamples));
    emit dataChanged();
    return true;
}

void DatabaseManager::saveMeasurement(double hr, double rr, double t, int act, const QString &kind,
                                      qint64 activityId, bool hasEcg, const QString &ecgData)
{
    exec("INSERT INTO measurements(uuid,user_id,ts,hr,rr,temp,activity,kind,activity_id,has_ecg,ecg_data,synced) "
         "VALUES(?,?,?,?,?,?,?,?,?,?,?,0)",
         {QUuid::createUuid().toString(QUuid::WithoutBraces), m_userId, nowMs(), hr, rr, t, act, kind,
          activityId > 0 ? QVariant(activityId) : QVariant(), hasEcg ? 1 : 0,
          hasEcg ? QVariant(ecgData) : QVariant()});
    if (m_tick % 10 == 0) emit dataChanged();   // no avisar cada segundo para no saturar la pantalla
}

// ---------------------------------------------------------------------------
//  Actividades deportivas
// ---------------------------------------------------------------------------
int DatabaseManager::activitySeconds() const
{
    return activityActive() ? int((nowMs() - m_activityStart) / 1000) : 0;
}

void DatabaseManager::startActivity(const QString &type)
{
    if (!loggedIn() || activityActive()) return;
    m_activityStart = nowMs();
    m_activityType = type;
    const QString actUid = "act-" + QUuid::createUuid().toString(QUuid::WithoutBraces).left(16);
    QSqlQuery q(m_db);
    q.prepare("INSERT INTO activities(uid,user_id,type,start_ts,synced) VALUES(?,?,?,?,0)");
    q.addBindValue(actUid); q.addBindValue(m_userId); q.addBindValue(type); q.addBindValue(m_activityStart);
    q.exec();
    m_activityId = q.lastInsertId().toLongLong();
    m_clock.start();
    emit activityChanged();
}

QVariantMap DatabaseManager::finishActivity()
{
    QVariantMap out;
    if (!activityActive()) return out;
    const qint64 end = nowMs();
    QSqlQuery q(m_db);
    q.prepare("SELECT AVG(hr),MAX(hr),MIN(hr),AVG(rr),AVG(temp) FROM measurements WHERE activity_id = ?");
    q.addBindValue(m_activityId);
    q.exec();
    if (q.next()) {
        out = {{"type", m_activityType}, {"start", m_activityStart}, {"end", end}, {"seconds", int((end - m_activityStart) / 1000)},
               {"avgHr", q.value(0)}, {"maxHr", q.value(1)}, {"minHr", q.value(2)}, {"avgRr", q.value(3)}, {"avgTemp", q.value(4)}};
        exec("UPDATE activities SET end_ts=?,avg_hr=?,max_hr=?,min_hr=?,avg_rr=?,avg_temp=?,synced=0 WHERE id=?",
             {end, q.value(0), q.value(1), q.value(2), q.value(3), q.value(4), m_activityId});
    }
    out["id"] = m_activityId;
    m_clock.stop();
    m_activityId = 0; m_activityType.clear();
    emit activityChanged(); emit dataChanged();
    return out;
}

QVariantList DatabaseManager::activities()
{
    QVariantList list;
    QSqlQuery q(m_db);
    q.prepare("SELECT id,type,start_ts,end_ts,avg_hr,max_hr,min_hr,avg_rr FROM activities "
              "WHERE user_id=? AND end_ts IS NOT NULL ORDER BY start_ts DESC LIMIT 50");
    q.addBindValue(m_userId);
    q.exec();
    while (q.next())
        list << QVariantMap{{"id", q.value(0)}, {"type", q.value(1)}, {"start", q.value(2)},
                            {"seconds", int((q.value(3).toLongLong() - q.value(2).toLongLong()) / 1000)},
                            {"avgHr", q.value(4)}, {"maxHr", q.value(5)}, {"minHr", q.value(6)}, {"avgRr", q.value(7)}};
    return list;
}

// ---------------------------------------------------------------------------
//  Consultas
// ---------------------------------------------------------------------------
QVariantList DatabaseManager::history(qint64 fromMs, qint64 toMs, const QString &kind, int limit)
{
    QVariantList list;
    QString sql = "SELECT m.id,m.ts,m.hr,m.rr,m.temp,m.activity,m.kind,m.has_ecg,m.ecg_data,a.type "
                  "FROM measurements m LEFT JOIN activities a ON m.activity_id=a.id "
                  "WHERE m.user_id=? AND m.ts BETWEEN ? AND ?";
    if (kind == "periodic" || kind == "activity" || kind == "ecg") sql += " AND m.kind = '" + kind + "'";
    sql += " ORDER BY m.ts DESC LIMIT ?";
    QSqlQuery q(m_db);
    q.prepare(sql);
    q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs); q.addBindValue(limit);
    q.exec();
    while (q.next()) {
        const bool hasEcg = q.value(7).toInt() == 1;
        list << QVariantMap{{"id", q.value(0)}, {"ts", q.value(1)}, {"hr", q.value(2)}, {"rr", q.value(3)},
                            {"temp", q.value(4)}, {"activity", q.value(5)}, {"kind", q.value(6)},
                            {"hasEcg", hasEcg}, {"ecgSamples", hasEcg ? parseEcg(q.value(8).toString()) : QVariantList()},
                            {"activityLabel", q.value(9).toString()}};
    }
    return list;
}

QVariantList DatabaseManager::filteredHistory(qint64 fromMs, qint64 toMs, const QString &paramType,
                                              const QString &timeActivityFilter, int limit)
{
    QVariantList list;
    if (!loggedIn()) return list;

    QString sql = "SELECT m.id,m.ts,m.hr,m.rr,m.temp,m.activity,m.kind,m.has_ecg,m.ecg_data,a.type "
                  "FROM measurements m LEFT JOIN activities a ON m.activity_id=a.id "
                  "WHERE m.user_id=?";
    QVariantList args;
    args << m_userId;

    if (fromMs > 0) { sql += " AND m.ts >= ?"; args << fromMs; }
    if (toMs > 0)   { sql += " AND m.ts <= ?"; args << toMs; }

    if (paramType == "hr")        sql += " AND m.hr > 0";
    else if (paramType == "rr")   sql += " AND m.rr > 0";
    else if (paramType == "temp") sql += " AND m.temp > 0";
    else if (paramType == "ecg")  sql += " AND m.has_ecg = 1";

    if (timeActivityFilter == "rest")         sql += " AND m.activity = 0";
    else if (timeActivityFilter == "medium")  sql += " AND m.activity = 1";
    else if (timeActivityFilter == "intense") sql += " AND m.activity = 2";
    else if (timeActivityFilter == "sport")   sql += " AND m.kind = 'activity'";
    else if (timeActivityFilter.startsWith("sport:")) {
        sql += " AND m.kind = 'activity' AND a.type = ?";
        args << timeActivityFilter.mid(6);
    }

    const bool timeSlice = (timeActivityFilter == "morning" || timeActivityFilter == "afternoon" || timeActivityFilter == "night");
    sql += " ORDER BY m.ts DESC LIMIT ?";
    args << (timeSlice ? qMax(limit * 4, 800) : limit);

    QSqlQuery q(m_db);
    q.prepare(sql);
    for (const auto &a : args) q.addBindValue(a);
    q.exec();

    while (q.next()) {
        const qint64 ts = q.value(1).toLongLong();
        if (timeSlice) {
            const int hour = QDateTime::fromMSecsSinceEpoch(ts).time().hour();
            if (timeActivityFilter == "morning"   && (hour < 8 || hour >= 14)) continue;
            if (timeActivityFilter == "afternoon" && (hour < 14 || hour >= 21)) continue;
            if (timeActivityFilter == "night"     && (hour >= 8 && hour < 21)) continue;
        }
        const bool hasEcg = q.value(7).toInt() == 1;
        list << QVariantMap{{"id", q.value(0)}, {"ts", ts}, {"hr", q.value(2)}, {"rr", q.value(3)},
                            {"temp", q.value(4)}, {"activity", q.value(5)}, {"kind", q.value(6)},
                            {"hasEcg", hasEcg}, {"ecgSamples", hasEcg ? parseEcg(q.value(8).toString()) : QVariantList()},
                            {"activityLabel", q.value(9).toString()}};
        if (list.size() >= limit) break;
    }
    return list;
}

QVariantList DatabaseManager::ecgRecords(int limit)
{
    QVariantList list;
    if (!loggedIn()) return list;
    QSqlQuery q(m_db);
    q.prepare("SELECT m.id,m.ts,m.hr,m.rr,m.temp,m.activity,m.kind,m.ecg_data,a.type "
              "FROM measurements m LEFT JOIN activities a ON m.activity_id=a.id "
              "WHERE m.user_id=? AND m.has_ecg=1 ORDER BY m.ts DESC LIMIT ?");
    q.addBindValue(m_userId);
    q.addBindValue(limit);
    q.exec();
    while (q.next()) {
        list << QVariantMap{{"id", q.value(0)}, {"ts", q.value(1)}, {"hr", q.value(2)}, {"rr", q.value(3)},
                            {"temp", q.value(4)}, {"activity", q.value(5)}, {"kind", q.value(6)},
                            {"ecgSamples", parseEcg(q.value(7).toString())},
                            {"activityLabel", q.value(8).toString()}};
    }
    return list;
}

QVariantMap DatabaseManager::fieldStats(qint64 fromMs, qint64 toMs, const QString &field)
{
    static const QStringList ok = {"hr", "rr", "temp", "activity"};
    if (!ok.contains(field) || !loggedIn()) return {};
    QSqlQuery q(m_db);
    q.prepare("SELECT COUNT(*),AVG(" + field + "),MIN(" + field + "),MAX(" + field + ") "
                                                                                     "FROM measurements WHERE user_id=? AND ts BETWEEN ? AND ? AND " + field + " >= 0");
    q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs);
    q.exec();
    if (q.next())
        return {{"count", q.value(0)}, {"avg", q.value(1)}, {"min", q.value(2)}, {"max", q.value(3)}};
    return {};
}

QVariantList DatabaseManager::series(qint64 fromMs, qint64 toMs, const QString &field, int maxPoints)
{
    // 'field' solo puede ser una de estas palabras (así nadie puede "colar" SQL).
    static const QStringList ok = {"hr", "rr", "temp", "activity"};
    if (!ok.contains(field)) return {};
    QSqlQuery q(m_db);
    q.prepare("SELECT ts," + field + " FROM measurements WHERE user_id=? AND ts BETWEEN ? AND ? ORDER BY ts");
    q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs);
    q.exec();
    QList<QPair<qint64, double>> raw;
    while (q.next()) raw.append({q.value(0).toLongLong(), q.value(1).toDouble()});

    // Resumir: si hay demasiados puntos, se agrupan y se hace la media (RF-16).
    const int step = qMax(1, int(qCeil(double(raw.size()) / maxPoints)));
    QVariantList out;
    qint64 lastT = 0;
    const qint64 gap = 120000;                  // más de 2 minutos sin datos = hueco (RF-27)
    for (int i = 0; i < raw.size(); i += step) {
        double sum = 0; int n = 0;
        for (int j = i; j < qMin(i + step, int(raw.size())); ++j) { sum += raw[j].second; ++n; }
        const qint64 t = raw[i].first;
        if (lastT && t - lastT > gap * step)
            out << QVariantMap{{"t", lastT + 1}, {"v", QVariant()}};  // v vacío = "aquí no hay medición"
        out << QVariantMap{{"t", t}, {"v", sum / n}};
        lastT = t;
    }
    return out;
}

QVariantList DatabaseManager::activitySeries(qint64 activityId, const QString &field)
{   // Puntos (1 por segundo) de una actividad concreta, para dibujar su gráfica (RF-32)
    static const QStringList ok = {"hr", "rr", "temp", "activity"};
    if (!ok.contains(field)) return {};
    QSqlQuery q(m_db);
    q.prepare("SELECT ts," + field + " FROM measurements WHERE activity_id=? ORDER BY ts");
    q.addBindValue(activityId);
    q.exec();
    QVariantList out;
    while (q.next()) out << QVariantMap{{"t", q.value(0)}, {"v", q.value(1)}};
    return out;
}

QVariantMap DatabaseManager::stats(qint64 fromMs, qint64 toMs)
{
    QSqlQuery q(m_db);
    q.prepare("SELECT COUNT(*),AVG(hr),MIN(hr),MAX(hr),AVG(rr),MIN(rr),MAX(rr),AVG(temp),MIN(temp),MAX(temp) "
              "FROM measurements WHERE user_id=? AND ts BETWEEN ? AND ?");
    q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs);
    q.exec();
    QVariantMap m;
    if (q.next()) m = {{"count", q.value(0)}, {"hrAvg", q.value(1)}, {"hrMin", q.value(2)}, {"hrMax", q.value(3)},
             {"rrAvg", q.value(4)}, {"rrMin", q.value(5)}, {"rrMax", q.value(6)},
             {"tAvg", q.value(7)}, {"tMin", q.value(8)}, {"tMax", q.value(9)}};
    return m;
}

QVariantList DatabaseManager::activityDistribution(qint64 fromMs, qint64 toMs)
{   // Cuántas mediciones hubo en reposo / media / intensa (para el gráfico de barras)
    QVariantList out;
    for (int level = 0; level < 3; ++level) {
        QSqlQuery q(m_db);
        q.prepare("SELECT COUNT(*) FROM measurements WHERE user_id=? AND ts BETWEEN ? AND ? AND activity=?");
        q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs); q.addBindValue(level);
        q.exec();
        out << (q.next() ? q.value(0).toInt() : 0);
    }
    return out;
}

QStringList DatabaseManager::observations(qint64 fromMs, qint64 toMs)
{   // Reglas sencillas y orientativas (RF-23, 25). Distinguen reposo de ejercicio.
    QStringList out;
    auto avg = [&](const QString &col, int act) {
        QSqlQuery q(m_db);
        q.prepare("SELECT AVG(" + col + "),COUNT(*) FROM measurements WHERE user_id=? AND ts BETWEEN ? AND ? AND activity" + (act == 0 ? "=0" : ">=1"));
        q.addBindValue(m_userId); q.addBindValue(fromMs); q.addBindValue(toMs);
        q.exec();
        return q.next() && q.value(1).toInt() >= 5 ? q.value(0).toDouble() : -1.0;
    };
    const double hrRest = avg("hr", 0), hrAct = avg("hr", 1), temp = avg("temp", 0), rrRest = avg("rr", 0);
    if (hrRest > 0) out << QString("REST_HR:%1").arg(hrRest, 0, 'f', 0);
    if (hrRest > 100) out << "HIGH_REST_HR";
    if (hrRest > 0 && hrRest < 50) out << "LOW_REST_HR";
    if (hrAct > 0)  out << QString("ACT_HR:%1").arg(hrAct, 0, 'f', 0);
    if (rrRest > 20) out << "HIGH_REST_RR";
    if (temp > 37.8) out << "HIGH_TEMP";
    if (out.isEmpty()) out << "NO_DATA";
    return out;   // La pantalla traduce estos códigos al idioma elegido.
}

// ---------------------------------------------------------------------------
//  Sincronización móvil -> escritorio (Contrato v1: escritura .tmp -> .json)
// ---------------------------------------------------------------------------
QString DatabaseManager::exportPending(const QString &targetDir)
{
    if (!loggedIn()) return QString();

    const QString ownerEmail = m_userEmail.trimmed().toLower();
    if (ownerEmail.isEmpty() || !ownerEmail.contains('@')) return QString();

    // Mapa activity_id -> uid estable para enlazar mediciones sin romper referencias.
    QHash<qint64, QString> actIdToUid;
    QJsonArray actividadesArr;
    QSet<QString> incluidasActUids;

    QSqlQuery qActAll(m_db);
    qActAll.prepare("SELECT id, uid, type, start_ts, end_ts, synced FROM activities "
                    "WHERE user_id = ? AND end_ts IS NOT NULL AND end_ts >= start_ts ORDER BY start_ts ASC");
    qActAll.addBindValue(m_userId);
    qActAll.exec();
    while (qActAll.next()) {
        const qint64 actId = qActAll.value(0).toLongLong();
        QString actUid = qActAll.value(1).toString().trimmed();
        if (actUid.isEmpty()) actUid = QString("act-%1").arg(actId);
        actIdToUid[actId] = actUid;

        const qint64 startSec = msToSec(qActAll.value(3).toLongLong());
        const qint64 endSec = msToSec(qActAll.value(4).toLongLong());
        const int actSynced = qActAll.value(5).toInt();
        const QString tipo = qActAll.value(2).toString().trimmed().left(40);

        if (actSynced == 0 && startSec > 0 && endSec >= startSec && !incluidasActUids.contains(actUid)) {
            incluidasActUids.insert(actUid);
            QJsonObject aObj{
                {"uid", actUid},
                {"inicio", startSec},
                {"fin", endSec}
            };
            if (!tipo.isEmpty()) aObj["tipo"] = tipo;
            actividadesArr << aObj;
        }
    }

    QJsonArray medicionesArr;
    QJsonArray ecgArr;

    QSqlQuery qMed(m_db);
    qMed.prepare("SELECT uuid, ts, hr, rr, temp, activity, kind, activity_id, has_ecg, ecg_data "
                 "FROM measurements WHERE user_id = ? AND synced = 0 ORDER BY ts ASC");
    qMed.addBindValue(m_userId);
    qMed.exec();

    while (qMed.next()) {
        const QString uid = qMed.value(0).toString().trimmed();
        const qint64 tsSec = msToSec(qMed.value(1).toLongLong());
        const double hr = qMed.value(2).toDouble();
        if (uid.isEmpty() || tsSec <= 0 || hr < 20.0 || hr > 250.0) continue;

        QJsonObject mObj{
            {"uid", uid},
            {"ts", tsSec},
            {"bpm", hr}
        };

        const double rr = qMed.value(3).toDouble();
        if (!qMed.value(3).isNull() && rr >= 0.0 && rr <= 100.0) {
            mObj["rpm"] = rr;
        }

        const double temp = qMed.value(4).toDouble();
        if (!qMed.value(4).isNull() && temp >= 20.0 && temp <= 45.0) {
            mObj["temp"] = temp;
        }

        const int actLevel = qMed.value(5).toInt();
        if (!qMed.value(5).isNull() && (actLevel == 0 || actLevel == 1 || actLevel == 2 || actLevel == 255)) {
            mObj["actividad"] = actLevel;
        }

        const QString kind = qMed.value(6).toString().trimmed().toLower();
        const qint64 actId = qMed.value(7).toLongLong();
        const QString resolvedActUid = actIdToUid.value(actId);

        // Regla del contrato: si lleva actividad asociada y corresponde a actividad,
        // etiqueta = "ACTIVIDAD" con actividad_uid; si es periódica sin actividad,
        // etiqueta = "PERIODICO" y NO lleva actividad_uid.
        if (kind == "activity" && !resolvedActUid.isEmpty()) {
            mObj["etiqueta"] = "ACTIVIDAD";
            mObj["actividad_uid"] = resolvedActUid;
            if (!incluidasActUids.contains(resolvedActUid)) {
                QSqlQuery qSingleAct(m_db);
                qSingleAct.prepare("SELECT type, start_ts, end_ts FROM activities WHERE id = ? AND user_id = ?");
                qSingleAct.addBindValue(actId);
                qSingleAct.addBindValue(m_userId);
                if (qSingleAct.exec() && qSingleAct.next()) {
                    const qint64 sSec = msToSec(qSingleAct.value(1).toLongLong());
                    const qint64 eSec = msToSec(qSingleAct.value(2).toLongLong());
                    if (sSec > 0 && eSec >= sSec) {
                        incluidasActUids.insert(resolvedActUid);
                        QJsonObject aObj{
                            {"uid", resolvedActUid},
                            {"inicio", sSec},
                            {"fin", eSec}
                        };
                        const QString t = qSingleAct.value(0).toString().trimmed().left(40);
                        if (!t.isEmpty()) aObj["tipo"] = t;
                        actividadesArr << aObj;
                    }
                }
            }
        } else {
            mObj["etiqueta"] = "PERIODICO";
        }

        medicionesArr << mObj;

        // Envolvente ECG por segundo (paso_s = 1, minimos <= maximos, int16)
        const bool hasEcg = qMed.value(8).toInt() == 1;
        const QVariantList samples = hasEcg ? parseEcg(qMed.value(9).toString()) : QVariantList();
        if (hasEcg && !samples.isEmpty()) {
            QJsonArray minsArr;
            QJsonArray maxsArr;
            const int n = qMin(static_cast<int>(samples.size()), 3600);
            for (int i = 0; i < n; ++i) {
                const int val = clampInt16(samples.at(i).toInt());
                minsArr.append(val);
                maxsArr.append(val);
            }
            if (!minsArr.isEmpty()) {
                ecgArr << QJsonObject{
                    {"ts_inicio", tsSec},
                    {"paso_s", 1},
                    {"minimos", minsArr},
                    {"maximos", maxsArr}
                };
            }
        }
    }

    QJsonObject root{
        {"version", 1},
        {"usuario", ownerEmail},
        {"generado", QDateTime::currentDateTimeUtc().toString(Qt::ISODate)},
        {"actividades", actividadesArr},
        {"mediciones", medicionesArr},
        {"ecg", ecgArr}
    };

    const QString dir = targetDir.trimmed().isEmpty()
                            ? (QStandardPaths::writableLocation(QStandardPaths::AppDataLocation) + "/exports")
                            : targetDir.trimmed();
    QDir().mkpath(dir);

    const QString baseName = "sync_" + QDateTime::currentDateTimeUtc().toString("yyyyMMdd_HHmmss") + ".json";
    const QString finalPath = dir + "/" + baseName;
    const QString tmpPath = finalPath + ".tmp";

    QFile tmpFile(tmpPath);
    if (!tmpFile.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        return QString();
    }
    const QByteArray payload = QJsonDocument(root).toJson(QJsonDocument::Compact);
    if (tmpFile.write(payload) != payload.size()) {
        tmpFile.close();
        tmpFile.remove();
        return QString();
    }
    tmpFile.flush();
    tmpFile.close();

    if (QFile::exists(finalPath)) {
        QFile::remove(finalPath);
    }
    if (!QFile::rename(tmpPath, finalPath)) {
        tmpFile.remove();
        return QString();
    }

    return finalPath;
}

void DatabaseManager::markSynced()
{
    exec("UPDATE measurements SET synced=1 WHERE user_id=? AND synced=0", {m_userId});
    exec("UPDATE activities SET synced=1 WHERE user_id=? AND synced=0", {m_userId});
    m_lastSync = nowMs();
    QSettings().setValue("lastSync", m_lastSync);
    emit dataChanged();
}

int DatabaseManager::pendingCount() const
{
    QSqlQuery q(m_db);
    q.prepare("SELECT COUNT(*) FROM measurements WHERE user_id=? AND synced=0");
    q.addBindValue(m_userId);
    return q.exec() && q.next() ? q.value(0).toInt() : 0;
}

// ---------------------------------------------------------------------------
//  Borrado y política de conservación (RF-38, 40, 44, 46)
// ---------------------------------------------------------------------------
void DatabaseManager::deleteMeasurements()
{   // Borra solo el historial periódico; las actividades guardadas se conservan.
    exec("DELETE FROM measurements WHERE user_id=? AND kind='periodic'", {m_userId});
    emit dataChanged();
}

void DatabaseManager::deleteEverything()
{
    exec("DELETE FROM measurements WHERE user_id=?", {m_userId});
    exec("DELETE FROM activities WHERE user_id=?", {m_userId});
    emit dataChanged();
}

void DatabaseManager::purgeOld(int days)
{   // Mediciones periódicas con más de 'days' días: fuera. Las de actividad no se tocan.
    exec("DELETE FROM measurements WHERE user_id=? AND kind='periodic' AND ts < ?",
         {m_userId, nowMs() - qint64(days) * 86400000LL});
}