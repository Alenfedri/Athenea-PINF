#include "Sync_client.h"
#include "DatabaseManager.h"
#include <QNetworkRequest>
#include <QUrl>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>

SyncClient::SyncClient(DatabaseManager *db, QObject *parent)
    : QObject(parent), m_db(db)
{
    connect(&m_nam, &QNetworkAccessManager::finished, this, &SyncClient::onReplyFinished);
}

void SyncClient::setServerUrl(const QString &url)
{
    const QString cleaned = url.trimmed();
    if (cleaned.isEmpty() || cleaned == m_serverUrl) return;
    m_serverUrl = cleaned;
    emit serverUrlChanged();
}

void SyncClient::setSyncing(bool value)
{
    if (m_syncing == value) return;
    m_syncing = value;
    emit syncingChanged();
}

void SyncClient::setLastMessage(const QString &msg)
{
    if (m_lastMessage == msg) return;
    m_lastMessage = msg;
    emit lastMessageChanged();
}

void SyncClient::syncNow()
{
    if (m_syncing) return;
    if (!m_db || !m_db->loggedIn()) {
        setLastMessage("Inicia sesión antes de sincronizar.");
        emit syncFinished(false, m_lastMessage);
        return;
    }

    const QByteArray payload = m_db->buildSyncPayload();
    if (payload.isEmpty()) {
        setLastMessage("No hay datos pendientes de sincronizar.");
        emit syncFinished(true, m_lastMessage);
        return;
    }

    QString base = m_serverUrl;
    while (base.endsWith('/')) base.chop(1);
    const QUrl url(base + "/api/sync");
    if (!url.isValid()) {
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

void SyncClient::onReplyFinished(QNetworkReply *reply)
{
    setSyncing(false);
    if (!reply) return;

    const int httpStatus = reply->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
    const QByteArray body = reply->readAll();
    const QNetworkReply::NetworkError netErr = reply->error();
    const QString netErrStr = reply->errorString();
    reply->deleteLater();

    if (netErr != QNetworkReply::NoError && httpStatus == 0) {
        setLastMessage("Error de red: " + netErrStr);
        emit syncFinished(false, m_lastMessage);
        return;
    }

    const QJsonDocument doc = QJsonDocument::fromJson(body);
    const QJsonObject obj = doc.isObject() ? doc.object() : QJsonObject();

    if (httpStatus >= 200 && httpStatus < 300 && obj.value("ok").toBool(true)) {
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