#include "Sync_client.h"
#include "DatabaseManager.h"
#include <QNetworkRequest>
#include <QUrl>
#include <QSettings>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>

Sync_client::Sync_client(DatabaseManager *db, QObject *parent)
    : QObject(parent), m_db(db)
{
    QSettings settings;
    m_serverUrl = settings.value("sync/serverUrl", m_serverUrl).toString().trimmed();
    if (m_serverUrl.isEmpty()) {
        m_serverUrl = "http://192.168.1.50:8000";
    }
    m_autoSync = settings.value("sync/autoSync", true).toBool();
    m_autoSyncIntervalSec = qMax(5, settings.value("sync/autoSyncIntervalSec", 60).toInt());

    m_autoTimer.setInterval(m_autoSyncIntervalSec * 1000);
    connect(&m_autoTimer, &QTimer::timeout, this, &Sync_client::onAutoSyncTick);
    connect(&m_nam, &QNetworkAccessManager::finished, this, &Sync_client::onReplyFinished);

    if (m_db) {
        connect(m_db, &DatabaseManager::dataChanged, this, &Sync_client::onDatabaseChanged);
        connect(m_db, &DatabaseManager::sessionChanged, this, &Sync_client::onDatabaseChanged);
    }

    updateTimerState();
}

QUrl Sync_client::endpointUrl(const QString &path) const
{
    QString base = m_serverUrl.trimmed();
    while (base.endsWith('/')) base.chop(1);
    if (!base.startsWith("http://", Qt::CaseInsensitive) && !base.startsWith("https://", Qt::CaseInsensitive)) {
        base = "http://" + base;
    }
    const QString cleanPath = path.startsWith('/') ? path : ("/" + path);
    return QUrl(base + cleanPath);
}

void Sync_client::setServerUrl(const QString &url)
{
    QString cleaned = url.trimmed();
    if (cleaned.isEmpty()) return;
    if (!cleaned.startsWith("http://", Qt::CaseInsensitive) && !cleaned.startsWith("https://", Qt::CaseInsensitive)) {
        cleaned = "http://" + cleaned;
    }
    if (cleaned == m_serverUrl) return;
    m_serverUrl = cleaned;
    QSettings().setValue("sync/serverUrl", m_serverUrl);
    setConnected(false);
    emit serverUrlChanged();
}

void Sync_client::setAutoSync(bool enabled)
{
    if (m_autoSync == enabled) return;
    m_autoSync = enabled;
    QSettings().setValue("sync/autoSync", m_autoSync);
    updateTimerState();
    emit autoSyncChanged();
}

void Sync_client::setAutoSyncIntervalSec(int seconds)
{
    const int clamped = qMax(5, seconds);
    if (m_autoSyncIntervalSec == clamped) return;
    m_autoSyncIntervalSec = clamped;
    QSettings().setValue("sync/autoSyncIntervalSec", m_autoSyncIntervalSec);
    m_autoTimer.setInterval(m_autoSyncIntervalSec * 1000);
    emit autoSyncIntervalSecChanged();
}

void Sync_client::updateTimerState()
{
    if (m_autoSync && m_db && m_db->loggedIn()) {
        if (!m_autoTimer.isActive()) m_autoTimer.start();
    } else {
        m_autoTimer.stop();
    }
}

void Sync_client::setSyncing(bool value)
{
    if (m_syncing == value) return;
    m_syncing = value;
    emit syncingChanged();
}

void Sync_client::setConnected(bool value)
{
    if (m_connected == value) return;
    m_connected = value;
    emit connectedChanged();
}

void Sync_client::setLastMessage(const QString &msg)
{
    if (m_lastMessage == msg) return;
    m_lastMessage = msg;
    emit lastMessageChanged();
}

void Sync_client::onDatabaseChanged()
{
    updateTimerState();
    if (m_autoSync && m_db && m_db->loggedIn() && m_db->pendingCount() > 0 && !m_syncing) {
        syncNow();
    }
}

void Sync_client::onAutoSyncTick()
{
    if (!m_autoSync || m_syncing || !m_db || !m_db->loggedIn()) return;
    if (m_db->pendingCount() > 0) {
        syncNow();
    } else {
        testConnection();
    }
}

void Sync_client::testConnection()
{
    const QUrl url = endpointUrl("/api/health");
    if (!url.isValid()) {
        setConnected(false);
        setLastMessage("URL del servidor no válida.");
        emit connectionChecked(false, m_lastMessage);
        return;
    }

    QNetworkRequest req(url);
    req.setTransferTimeout(5000);
    m_nam.get(req);
}

void Sync_client::syncNow()
{
    if (m_syncing) return;
    if (!m_db || !m_db->loggedIn()) {
        setLastMessage("Inicia sesión antes de sincronizar.");
        emit syncFinished(false, m_lastMessage);
        return;
    }

    const QByteArray payload = m_db->buildSyncPayload();
    if (payload.isEmpty()) {
        setConnected(true);
        setLastMessage("Todo al día (sin pendientes).");
        emit syncFinished(true, m_lastMessage);
        return;
    }

    const QUrl url = endpointUrl("/api/sync");
    if (!url.isValid()) {
        setConnected(false);
        setLastMessage("URL del servidor no válida.");
        emit syncFinished(false, m_lastMessage);
        return;
    }

    QNetworkRequest req(url);
    req.setHeader(QNetworkRequest::ContentTypeHeader, "application/json");
    req.setTransferTimeout(10000);

    setSyncing(true);
    setLastMessage("Enviando datos al ordenador...");
    m_nam.post(req, payload);
}

void Sync_client::onReplyFinished(QNetworkReply *reply)
{
    if (!reply) return;

    const bool isHealth = reply->url().path().endsWith("/api/health");
    const int httpStatus = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
    const QByteArray body = reply->isOpen() ? reply->readAll() : QByteArray();
    const QNetworkReply::NetworkError netErr = reply->error();
    const QString netErrStr = reply->errorString();
    reply->deleteLater();

    if (isHealth) {
        const bool ok = (netErr == QNetworkReply::NoError && httpStatus >= 200 && httpStatus < 300);
        setConnected(ok);
        setLastMessage(ok ? "Conectado al ordenador." : ("Sin enlace con el PC: " + netErrStr));
        emit connectionChecked(ok, m_lastMessage);
        return;
    }

    setSyncing(false);

    if (netErr != QNetworkReply::NoError && httpStatus == 0) {
        setConnected(false);
        setLastMessage("Error de red: " + netErrStr);
        emit syncFinished(false, m_lastMessage);
        return;
    }

    const QJsonDocument doc = QJsonDocument::fromJson(body);
    const QJsonObject obj = doc.isObject() ? doc.object() : QJsonObject();

    if (httpStatus >= 200 && httpStatus < 300 && obj.value("ok").toBool(true)) {
        setConnected(true);
        if (m_db) m_db->markSynced();
        const int nuevas = obj.value("mediciones_nuevas").toInt();
        const int dupes = obj.value("mediciones_duplicadas").toInt();
        setLastMessage(QString("Sincronizado (%1 nuevas, %2 duplicadas).").arg(nuevas).arg(dupes));
        emit syncFinished(true, m_lastMessage);
    } else {
        QString detalle = obj.value("error").toString();
        if (detalle.isEmpty() && obj.contains("errores") && obj.value("errores").isArray()) {
            QStringList errs;
            for (const auto &v : obj.value("errores").toArray()) errs << v.toString();
            detalle = errs.join(" | ");
        }
        if (detalle.isEmpty()) detalle = netErrStr.isEmpty() ? QString("HTTP %1").arg(httpStatus) : netErrStr;
        setLastMessage("Rechazado: " + detalle);
        emit syncFinished(false, m_lastMessage);
    }
}