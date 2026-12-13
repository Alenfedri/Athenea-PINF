#pragma once

#include <QObject>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QTimer>
#include <QString>

class DatabaseManager;

class Sync_client : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString serverUrl READ serverUrl WRITE setServerUrl NOTIFY serverUrlChanged)
    Q_PROPERTY(bool syncing READ syncing NOTIFY syncingChanged)
    Q_PROPERTY(bool connected READ connected NOTIFY connectedChanged)
    Q_PROPERTY(bool autoSync READ autoSync WRITE setAutoSync NOTIFY autoSyncChanged)
    Q_PROPERTY(int autoSyncIntervalSec READ autoSyncIntervalSec WRITE setAutoSyncIntervalSec NOTIFY autoSyncIntervalSecChanged)
    Q_PROPERTY(QString lastMessage READ lastMessage NOTIFY lastMessageChanged)

public:
    explicit Sync_client(DatabaseManager *db, QObject *parent = nullptr);

    QString serverUrl() const { return m_serverUrl; }
    Q_INVOKABLE void setServerUrl(const QString &url);

    bool syncing() const { return m_syncing; }
    bool connected() const { return m_connected; }
    bool autoSync() const { return m_autoSync; }
    Q_INVOKABLE void setAutoSync(bool enabled);

    int autoSyncIntervalSec() const { return m_autoSyncIntervalSec; }
    Q_INVOKABLE void setAutoSyncIntervalSec(int seconds);

    QString lastMessage() const { return m_lastMessage; }

    Q_INVOKABLE void testConnection();
    Q_INVOKABLE void syncNow();

signals:
    void serverUrlChanged();
    void syncingChanged();
    void connectedChanged();
    void autoSyncChanged();
    void autoSyncIntervalSecChanged();
    void lastMessageChanged();
    void syncFinished(bool ok, const QString &message);
    void connectionChecked(bool ok, const QString &message);

private slots:
    void onReplyFinished(QNetworkReply *reply);
    void onAutoSyncTick();
    void onDatabaseChanged();

private:
    void setSyncing(bool value);
    void setConnected(bool value);
    void setLastMessage(const QString &msg);
    void updateTimerState();
    QUrl endpointUrl(const QString &path) const;

    DatabaseManager *m_db = nullptr;
    QNetworkAccessManager m_nam;
    QTimer m_autoTimer;

    QString m_serverUrl = "http://192.168.1.50:8000";
    bool m_syncing = false;
    bool m_connected = false;
    bool m_autoSync = true;
    int m_autoSyncIntervalSec = 60;
    QString m_lastMessage;
};