#pragma once

#include <QObject>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QString>

class DatabaseManager;

class SyncClient : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString serverUrl READ serverUrl WRITE setServerUrl NOTIFY serverUrlChanged)
    Q_PROPERTY(bool syncing READ syncing NOTIFY syncingChanged)
    Q_PROPERTY(QString lastMessage READ lastMessage NOTIFY lastMessageChanged)

public:
    explicit SyncClient(DatabaseManager *db, QObject *parent = nullptr);

    QString serverUrl() const { return m_serverUrl; }
    void setServerUrl(const QString &url);

    bool syncing() const { return m_syncing; }
    QString lastMessage() const { return m_lastMessage; }

    Q_INVOKABLE void syncNow();

signals:
    void serverUrlChanged();
    void syncingChanged();
    void lastMessageChanged();
    void syncFinished(bool ok, const QString &message);

private slots:
    void onReplyFinished(QNetworkReply *reply);

private:
    void setSyncing(bool value);
    void setLastMessage(const QString &msg);

    DatabaseManager *m_db = nullptr;
    QNetworkAccessManager m_nam;
    QString m_serverUrl = "http://192.168.1.50:8000";
    bool m_syncing = false;
    QString m_lastMessage;
};