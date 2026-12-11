// EcgPage.qml - Pestaña ECG (wireframe 4.3): señal del corazón en directo con datos reales,
// cuadrícula calibrada con numeritos, interruptor del filtro, guardado y lista de ECGs almacenados.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: ecgPage
    property string clock: Qt.formatTime(new Date(), "hh:mm:ss")
    property var stored: []
    property var selectedRecord: ({})

    function reloadStored() {
        if (db.loggedIn) stored = db.ecgRecords(30)
    }
    function actName(rec) {
        if (rec.activityLabel && rec.activityLabel !== "") return Lang.t(rec.activityLabel)
        var a = rec.activity
        return a === 0 ? Lang.t("rest") : a === 1 ? Lang.t("medium") : a === 2 ? Lang.t("intense") : Lang.t("other")
    }

    Timer {
        interval: 1000; running: ecgPage.visible; repeat: true
        onTriggered: ecgPage.clock = Qt.formatTime(new Date(), "hh:mm:ss")
    }
    Component.onCompleted: reloadStored()
    onVisibleChanged: if (visible) reloadStored()
    Connections { target: db; function onDataChanged() { if (ecgPage.visible) ecgPage.reloadStored() } }

    Flickable {
        anchors.fill: parent
        contentHeight: col.height + 30; clip: true

        ColumnLayout {
            id: col
            x: Theme.margin; y: 6; width: parent.width - 2 * Theme.margin; spacing: 12

            Text { text: Lang.t("ecgTitle"); color: Theme.white; font.pixelSize: Theme.fontTitle; font.bold: true }

            // ---------- Estado en directo ----------
            RowLayout {
                Layout.fillWidth: true; spacing: 8
                Rectangle {
                    radius: 12; color: Theme.surface
                    border.color: live ? "#1E8E3E" : Theme.grayDark
                    Layout.preferredHeight: 28; Layout.preferredWidth: lbl.implicitWidth + 36
                    property bool live: ble.state === "connected" && ble.streaming
                    Row {
                        anchors.centerIn: parent; spacing: 6
                        StatusDot {
                            anchors.verticalCenter: parent.verticalCenter
                            color: parent.parent.live ? "#1E8E3E" : Theme.gray
                            pulsing: parent.parent.live
                        }
                        Text {
                            id: lbl
                            text: parent.parent.live ? Lang.t("live") : (ble.state === "connected" ? Lang.t("streamPaused") : Lang.t("noSignal"))
                            color: Theme.white; font.pixelSize: 11; font.bold: true
                        }
                    }
                }
                Item { Layout.fillWidth: true }
                Rectangle {
                    radius: 10; color: Theme.surface2; height: 26; width: rateTxt.implicitWidth + 18
                    Text { id: rateTxt; anchors.centerIn: parent; text: ble.ecgSampleRate + " Hz · 25 mm/s"; color: Theme.gray; font.pixelSize: 11; font.bold: true }
                }
            }

            // ---------- Monitor ECG clínico ----------
            Rectangle {
                Layout.fillWidth: true; Layout.preferredHeight: 270; radius: Theme.radius
                color: Theme.ecgBg; border.width: 1; border.color: Theme.ecgLine; clip: true

                EcgChart {
                    id: liveChart
                    anchors.fill: parent; anchors.margins: 6
                    active: ble.state === "connected" && ble.streaming
                }

                Column {
                    anchors.centerIn: parent; spacing: 8; visible: ble.state !== "connected"
                    Image { source: "../assets/img/empty.svg"; anchors.horizontalCenter: parent.horizontalCenter }
                    Text { text: Lang.t("noSignal"); color: Theme.gray; anchors.horizontalCenter: parent.horizontalCenter }
                }
            }

            // ---------- Tarjetas de datos ECG en directo (Wireframe 4.3) ----------
            GridLayout {
                Layout.fillWidth: true; columns: 2; columnSpacing: 10; rowSpacing: 10

                VCard {
                    Layout.fillWidth: true; accent: Theme.heart; padding: 12
                    RowLayout {
                        width: parent.width; spacing: 10
                        Rectangle {
                            width: 36; height: 36; radius: 18
                            color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.14)
                            Icon { anchors.centerIn: parent; name: "heart"; size: 18; color: Theme.heart }
                        }
                        ColumnLayout {
                            spacing: 1; Layout.fillWidth: true
                            Text {
                                text: ble.state === "connected" && ble.heartRate > 0 ? Math.round(ble.heartRate) : "--"
                                color: Theme.white; font.pixelSize: 20; font.bold: true
                            }
                            Text {
                                text: Lang.t("bpm") + (ble.rrIntervalMs > 0 ? (" · RR " + ble.rrIntervalMs + " ms") : "")
                                color: Theme.gray; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                            }
                        }
                    }
                }

                VCard {
                    Layout.fillWidth: true; accent: Theme.blue; padding: 12
                    RowLayout {
                        width: parent.width; spacing: 10
                        Rectangle {
                            width: 36; height: 36; radius: 18
                            color: Qt.rgba(Theme.blue.r, Theme.blue.g, Theme.blue.b, 0.14)
                            Icon { anchors.centerIn: parent; name: "timer"; size: 18; color: Theme.blue }
                        }
                        ColumnLayout {
                            spacing: 1; Layout.fillWidth: true
                            Text { text: ecgPage.clock; color: Theme.white; font.pixelSize: 17; font.bold: true }
                            Text {
                                text: liveChart.peakMv > 0
                                      ? ("R +" + liveChart.peakMv.toFixed(2) + " mV")
                                      : Lang.t("lastUpdate")
                                color: Theme.gray; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                            }
                        }
                    }
                }
            }

            // ---------- Banner de estado de señal ----------
            Rectangle {
                Layout.fillWidth: true; height: 42; radius: 14
                property bool hasAlert: ble.state === "connected" && ble.alert >= 0 && ble.alert <= 2
                property bool okSignal: ble.state === "connected" && ble.streaming && !hasAlert
                color: hasAlert ? Qt.rgba(Theme.danger.r, Theme.danger.g, Theme.danger.b, 0.14)
                                : (okSignal ? Qt.rgba(0.12, 0.56, 0.24, 0.14) : Theme.surface2)
                border.width: 1
                border.color: hasAlert ? Theme.danger : (okSignal ? "#1E8E3E" : Theme.grayDark)
                RowLayout {
                    anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12; spacing: 8
                    Icon {
                        name: hasAlert ? "warning" : "check"
                        size: 16
                        color: hasAlert ? Theme.danger : (okSignal ? "#1E8E3E" : Theme.gray)
                    }
                    Text {
                        text: hasAlert ? Lang.t("alert" + ble.alert)
                                       : (okSignal ? Lang.t("ecgStable") : (ble.state === "connected" ? Lang.t("streamPaused") : Lang.t("noSignal")))
                        color: hasAlert ? Theme.danger : (okSignal ? "#1E8E3E" : Theme.gray)
                        font.bold: true; font.pixelSize: Theme.fontSmall + 1; Layout.fillWidth: true
                    }
                }
            }

            // ---------- Interruptor de filtro ECG ----------
            VCard {
                Layout.fillWidth: true; accent: Theme.blue; padding: 12
                RowLayout {
                    width: parent.width
                    Text { text: Lang.t("filterOff"); color: Theme.white; Layout.fillWidth: true; font.pixelSize: Theme.fontBody }
                    Switch { checked: ble.ecgFilterOff; onToggled: ble.ecgFilterOff = checked }
                }
            }

            // ---------- Botón para guardar registro ECG ----------
            VButton {
                Layout.fillWidth: true; text: Lang.t("saveEcg"); iconName: "plus"
                enabled: ble.state === "connected" && ble.heartRate > 0 && ble.streaming
                onClicked: {
                    var samples = ble.recentEcgSamples()
                    if (db.saveEcgRecord(ble.heartRate, ble.respRate, ble.temperature, ble.activity, samples)) {
                        ecgPage.reloadStored()
                        Nav.toast(Lang.t("ecgSaved"))
                    }
                }
            }

            // ---------- Registros ECG almacenados (Wireframe 4.3) ----------
            VCard {
                Layout.fillWidth: true; accent: Theme.cyan; padding: 14
                ColumnLayout {
                    width: parent.width; spacing: 10
                    RowLayout {
                        Layout.fillWidth: true
                        Text { text: Lang.t("storedEcgTitle"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody - 1; Layout.fillWidth: true }
                        Text { text: ecgPage.stored.length; color: Theme.cyan; font.bold: true; font.pixelSize: Theme.fontSmall }
                    }
                    Text {
                        visible: ecgPage.stored.length === 0
                        text: Lang.t("noEcgStored"); color: Theme.gray; font.pixelSize: Theme.fontSmall
                    }
                    Repeater {
                        model: ecgPage.stored
                        delegate: Rectangle {
                            Layout.fillWidth: true; height: 48; radius: 12; color: Theme.surface2
                            RowLayout {
                                anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12; spacing: 8
                                Text {
                                    text: Qt.formatDateTime(new Date(modelData.ts), "dd/MM/yyyy · hh:mm") + " (" + ecgPage.actName(modelData) + ")"
                                    color: Theme.white; font.pixelSize: Theme.fontSmall; elide: Text.ElideRight; Layout.fillWidth: true
                                }
                                Text { text: Math.round(modelData.hr) + " " + Lang.t("bpm"); color: Theme.cyan; font.bold: true; font.pixelSize: Theme.fontSmall }
                                Icon { name: "chevron"; rotation: -90; size: 15; color: Theme.gray }
                            }
                            MouseArea {
                                anchors.fill: parent
                                onClicked: { ecgPage.selectedRecord = modelData; replayPopup.open() }
                            }
                        }
                    }
                }
            }
        }
    }

    // ---------- Popup de reproducción de un registro ECG almacenado ----------
    Popup {
        id: replayPopup
        modal: true; anchors.centerIn: parent; width: parent.width - 32; padding: 16
        enter: Transition { ParallelAnimation {
            NumberAnimation { property: "scale"; from: 0.9; to: 1; duration: 200; easing.type: Easing.OutBack }
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 160 } } }
        Overlay.modal: Rectangle { color: Theme.overlay }
        background: Rectangle { radius: Theme.radius; color: Theme.surface; border.color: Theme.ecgLine; border.width: 1 }
        contentItem: ColumnLayout {
            spacing: 12
            Text {
                text: Lang.t("ecgRecordDetail")
                color: Theme.white; font.bold: true; font.pixelSize: Theme.fontTitle - 4
            }
            Text {
                text: ecgPage.selectedRecord.ts
                      ? (Qt.formatDateTime(new Date(ecgPage.selectedRecord.ts), "dd/MM/yyyy · hh:mm:ss") + " · " + ecgPage.actName(ecgPage.selectedRecord))
                      : ""
                color: Theme.gray; font.pixelSize: Theme.fontSmall
            }
            Rectangle {
                Layout.fillWidth: true; Layout.preferredHeight: 210; radius: 14
                color: Theme.ecgBg; border.width: 1; border.color: Theme.ecgLine; clip: true
                EcgChart {
                    anchors.fill: parent; anchors.margins: 4
                    staticSamples: ecgPage.selectedRecord.ecgSamples || []
                    bpm: ecgPage.selectedRecord.hr || 0
                }
            }
            GridLayout {
                Layout.fillWidth: true; columns: 3; columnSpacing: 8
                Rectangle {
                    Layout.fillWidth: true; height: 48; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("heartRate"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(ecgPage.selectedRecord.hr || 0) + " " + Lang.t("bpm"); color: Theme.heart; font.bold: true; font.pixelSize: 13 }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 48; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("respRate"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Number(ecgPage.selectedRecord.rr || 0).toFixed(1) + " " + Lang.t("rpm"); color: Theme.resp; font.bold: true; font.pixelSize: 13 }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 48; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("temperature"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Number(ecgPage.selectedRecord.temp || 0).toFixed(1) + " " + Lang.t("celsius"); color: Theme.temp; font.bold: true; font.pixelSize: 13 }
                    }
                }
            }
            VButton { text: Lang.t("close"); Layout.fillWidth: true; onClicked: replayPopup.close() }
        }
    }
}
