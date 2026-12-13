// SyncPage.qml - Sincronización móvil -> ordenador vía API REST.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page
    property bool lastSyncOk: true

    Component.onCompleted: syncClient.testConnection()

    Connections {
        target: syncClient
        function onSyncFinished(ok, message) {
            page.lastSyncOk = ok
        }
        function onConnectionChecked(ok, message) {
            page.lastSyncOk = ok
        }
    }

    GradientBg { anchors.fill: parent }
    PageHeader { id: hdr; title: Lang.t("sync"); anchors { top: parent.top; left: parent.left; right: parent.right } }

    Flickable {
        anchors { top: hdr.bottom; left: parent.left; right: parent.right; bottom: parent.bottom }
        contentHeight: mainCol.implicitHeight + Theme.margin * 2
        clip: true

        ColumnLayout {
            id: mainCol
            anchors { top: parent.top; left: parent.left; right: parent.right; margins: Theme.margin }
            spacing: 14

            // Estado móvil y ordenador
            RowLayout {
                spacing: 12
                Layout.fillWidth: true

                VCard {
                    Layout.fillWidth: true
                    accent: Theme.cyan
                    padding: 12
                    ColumnLayout {
                        width: parent.width
                        spacing: 2
                        Text { text: Lang.t("mobileState"); color: Theme.gray; font.pixelSize: Theme.fontSmall }
                        Row {
                            spacing: 6
                            StatusDot { color: Theme.cyan; pulsing: true; anchors.verticalCenter: parent.verticalCenter }
                            Text { text: Lang.t("ready"); color: Theme.white; font.bold: true }
                        }
                    }
                }

                VCard {
                    Layout.fillWidth: true
                    accent: syncClient.connected ? Theme.cyan : Theme.blue
                    padding: 12
                    ColumnLayout {
                        width: parent.width
                        spacing: 2
                        Text { text: Lang.t("pcState"); color: Theme.gray; font.pixelSize: Theme.fontSmall }
                        Row {
                            spacing: 6
                            StatusDot {
                                color: syncClient.connected ? Theme.cyan : Theme.gray
                                pulsing: syncClient.connected
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            Text {
                                text: syncClient.connected ? "Conectado" : Lang.t("waitingPc")
                                color: Theme.white
                                font.bold: true
                                font.pixelSize: Theme.fontSmall + 1
                            }
                        }
                    }
                }
            }

            // Configuración de conexión REST y sincronización automática
            VCard {
                Layout.fillWidth: true
                accent: Theme.blue
                ColumnLayout {
                    width: parent.width
                    spacing: 10

                    Text {
                        text: "Servidor del ordenador (IP y puerto)"
                        color: Theme.gray
                        font.pixelSize: Theme.fontSmall
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8

                        VField {
                            id: urlField
                            Layout.fillWidth: true
                            text: syncClient.serverUrl
                            placeholderText: "http://192.168.1.50:8000"
                            onEditingFinished: syncClient.setServerUrl(text)
                        }

                        VButton {
                            text: "Probar"
                            enabled: !syncClient.syncing
                            onClicked: {
                                syncClient.setServerUrl(urlField.text)
                                syncClient.testConnection()
                            }
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        Text {
                            text: "Sincronización automática"
                            color: Theme.white
                            font.pixelSize: Theme.fontSmall
                            Layout.fillWidth: true
                        }
                        Switch {
                            checked: syncClient.autoSync
                            onToggled: syncClient.setAutoSync(checked)
                        }
                    }
                }
            }

            // Pendientes y progreso
            VCard {
                Layout.fillWidth: true
                accent: Theme.blue
                ColumnLayout {
                    width: parent.width
                    spacing: 8

                    Text { text: Lang.t("pending"); color: Theme.gray }
                    Text { text: db.pendingCount; color: Theme.white; font.pixelSize: Theme.fontBig; font.bold: true }
                    Text {
                        text: Lang.t("lastSync") + ": " + (db.lastSync > 0 ? Qt.formatDateTime(new Date(db.lastSync), "dd/MM/yy hh:mm") : Lang.t("never"))
                        color: Theme.gray
                        font.pixelSize: Theme.fontSmall
                    }

                    // Barra de progreso
                    Rectangle {
                        Layout.fillWidth: true
                        height: 10
                        radius: 5
                        color: Theme.grayDark
                        Rectangle {
                            width: parent.width * (syncClient.syncing ? 0.6 : (db.pendingCount === 0 && syncClient.connected ? 1.0 : 0.0))
                            height: parent.height
                            radius: 5
                            Behavior on width { NumberAnimation { duration: 250 } }
                            gradient: Gradient {
                                orientation: Gradient.Horizontal
                                GradientStop { position: 0; color: Theme.gradA }
                                GradientStop { position: 1; color: Theme.gradB }
                            }
                        }
                    }

                    Text {
                        text: syncClient.syncing ? "Enviando..." : (db.pendingCount === 0 && syncClient.connected ? "100 %" : "0 %")
                        color: Theme.cyan
                        font.pixelSize: Theme.fontSmall
                    }
                }
            }

            // Botón principal de envío REST
            VButton {
                text: syncClient.syncing ? Lang.t("syncing") : Lang.t("syncNow")
                iconName: "sync"
                Layout.fillWidth: true
                enabled: !syncClient.syncing
                onClicked: {
                    syncClient.setServerUrl(urlField.text)
                    syncClient.syncNow()
                }
            }

            // Mensaje de respuesta del servidor o error de red
            Text {
                text: syncClient.lastMessage
                color: page.lastSyncOk ? Theme.cyan : "#FF6B6B"
                font.bold: true
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                visible: text !== ""
                Layout.fillWidth: true
            }
        }
    }
}