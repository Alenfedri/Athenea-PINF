// MonitorPage.qml - Pestaña "Inicio" (wireframe 4.1):
// Barra de estado + interruptor ON/OFF y 5 tarjetas interactivas:
//   1. Frecuencia cardíaca (abre Modo Cardíaco)
//   2. Frecuencia respiratoria (abre Modo Respiración)
//   3. Temperatura corporal (abre Evolución en Temperatura)
//   4. Nivel de actividad (abre pestaña Deporte/Actividad)
//   5. Electrocardiograma ECG (abre pestaña ECG)
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page
    signal openTab(int index)

    // Historial reciente de cada dato para las mini-gráficas (últimos 60 segundos)
    property var hrH: []
    property var rrH: []
    property var tH: []
    property var hrDayStats: ({ count: 0, min: 0, max: 0, avg: 0 })

    // Valores suavizados para los números grandes
    property real shownHr: ble.heartRate
    property real shownRr: ble.respRate
    property real shownTemp: ble.temperature
    Behavior on shownHr   { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
    Behavior on shownRr   { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
    Behavior on shownTemp { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }

    function pushVal(arr, v) {
        if (v <= 0) return arr
        var a = arr.slice()
        a.push({ t: Date.now(), v: v })
        if (a.length > 60) a.shift()
        return a
    }
    function refreshDayStats() {
        if (!db.loggedIn) return
        var d = new Date(); d.setHours(0, 0, 0, 0)
        hrDayStats = db.fieldStats(d.getTime(), Date.now(), "hr")
    }
    function hrStatVal(key) {
        if (hrDayStats && Number(hrDayStats.count || 0) > 0 && hrDayStats[key] !== undefined && hrDayStats[key] !== null) {
            return Math.round(Number(hrDayStats[key]))
        }
        if (hrH.length === 0) return null
        var mn = 999, mx = 0, sum = 0
        for (var i = 0; i < hrH.length; i++) {
            var val = hrH[i].v
            mn = Math.min(mn, val); mx = Math.max(mx, val); sum += val
        }
        if (key === "min") return Math.round(mn)
        if (key === "max") return Math.round(mx)
        return Math.round(sum / hrH.length)
    }
    function hrStatLabel(prefixKey, statKey) {
        var v = hrStatVal(statKey)
        return Lang.t(prefixKey) + " " + (v !== null ? (v + " " + Lang.t("bpm")) : "--")
    }
    function actText(a) {
        return a === 0 ? Lang.t("rest") : a === 1 ? Lang.t("medium") : a === 2 ? Lang.t("intense") : "--"
    }
    function tempBadgeText() {
        if (ble.state !== "connected" || ble.temperature <= 0) return "--"
        if (ble.temperature > 37.5) return Lang.t("tempHigh")
        if (ble.temperature < 35.5) return Lang.t("tempLow")
        return Lang.t("tempNormal")
    }
    function tempBadgeColor() {
        if (ble.state !== "connected" || ble.temperature <= 0) return Theme.gray
        if (ble.temperature > 37.5 || ble.temperature < 35.5) return Theme.danger
        return "#1E8E3E"
    }

    Timer {
        interval: 1000; repeat: true; running: ble.state === "connected" && ble.streaming
        onTriggered: {
            hrH = pushVal(hrH, ble.heartRate)
            rrH = pushVal(rrH, ble.respRate)
            tH = pushVal(tH, ble.temperature)
        }
    }
    Component.onCompleted: refreshDayStats()
    onVisibleChanged: if (visible) refreshDayStats()
    Connections { target: db; function onDataChanged() { if (page.visible) page.refreshDayStats() } }

    Flickable {
        anchors.fill: parent
        contentHeight: col.height + 30; clip: true

        ColumnLayout {
            id: col
            x: Theme.margin; width: parent.width - 2 * Theme.margin; spacing: 12

            // --- Barra de estado de conexión + interruptor ON/OFF ---
            VCard {
                Layout.fillWidth: true; padding: 12
                accent: ble.state === "connected" ? (ble.streaming ? "#1E8E3E" : Theme.danger) : Theme.blue
                RowLayout {
                    width: parent.width; spacing: 10
                    Item {
                        Layout.fillWidth: true; implicitHeight: connRow.implicitHeight
                        RowLayout {
                            id: connRow; anchors.fill: parent; spacing: 10
                            StatusDot {
                                color: ble.state === "connected" ? (ble.streaming ? "#1E8E3E" : Theme.danger) : Theme.gray
                                pulsing: ble.state === "connected" && ble.streaming
                            }
                            ColumnLayout {
                                Layout.fillWidth: true; spacing: 1
                                Text {
                                    text: ble.state === "connected"
                                          ? (ble.streaming ? Lang.t("bandConnected") : Lang.t("streamPaused"))
                                          : Lang.t(ble.state)
                                    color: ble.state === "connected"
                                           ? (ble.streaming ? "#1E8E3E" : Theme.danger)
                                           : Theme.white
                                    font.bold: true; font.pixelSize: Theme.fontSmall + 1
                                }
                                Text {
                                    text: ble.state === "connected"
                                          ? (ble.streaming ? Lang.t("liveAutoUpdate") : Lang.t("tapToConnectOrResume"))
                                          : Lang.t("firstTime")
                                    color: Theme.gray; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                                }
                            }
                        }
                        MouseArea { anchors.fill: parent; onClicked: Nav.push("connection") }
                    }
                    Switch {
                        checked: ble.state === "connected" && ble.streaming
                        onToggled: {
                            if (ble.state !== "connected") {
                                checked = false
                                Nav.push("connection")
                            } else {
                                ble.streaming = checked
                            }
                        }
                    }
                }
            }

            // --- Aviso del microcontrolador (taquicardia, depresión vital, colapso) ---
            VCard {
                Layout.fillWidth: true; accent: Theme.danger; visible: ble.alert >= 0 && ble.alert <= 2 && ble.state === "connected"
                RowLayout { width: parent.width; spacing: 10
                    Icon { name: "warning"; color: Theme.danger }
                    Text { text: Lang.t("alert" + ble.alert); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody; Layout.fillWidth: true }
                }
            }
            // --- Calibrando ---
            Text { visible: ble.state === "connecting"; text: Lang.t("calibrating"); color: Theme.cyan; Layout.alignment: Qt.AlignHCenter }

            // --- 1. Tarjeta Frecuencia Cardíaca (ancho completo -> Modo Cardíaco) ---
            VCard {
                Layout.fillWidth: true; delay: 0; accent: Theme.heart; clickable: true; padding: 14
                onClicked: Nav.push("evolution", { metric: "hr" })
                ColumnLayout {
                    width: parent.width; spacing: 10
                    RowLayout {
                        Layout.fillWidth: true; spacing: 10
                        Rectangle {
                            width: 38; height: 38; radius: 19
                            color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.14)
                            Icon {
                                anchors.centerIn: parent; name: "heart"; size: 20; color: Theme.heart
                                SequentialAnimation on scale {
                                    running: ble.state === "connected" && ble.streaming && ble.heartRate > 0
                                    loops: Animation.Infinite
                                    NumberAnimation { to: 1.28; duration: Math.max(120, 60000 / Math.max(ble.heartRate, 40) * 0.25); easing.type: Easing.OutQuad }
                                    NumberAnimation { to: 1.0;  duration: Math.max(180, 60000 / Math.max(ble.heartRate, 40) * 0.75); easing.type: Easing.InOutQuad }
                                }
                            }
                        }
                        ColumnLayout {
                            Layout.fillWidth: true; spacing: 1
                            Text { text: Lang.t("heartRateFull"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody }
                            Text { text: Lang.t("tapCardiacMode") + " →"; color: Theme.gray; font.pixelSize: 11 }
                        }
                        Row {
                            spacing: 4
                            Text {
                                text: ble.state === "connected" && ble.heartRate > 0 ? Math.round(page.shownHr) : "--"
                                color: Theme.white; font.pixelSize: 32; font.bold: true
                            }
                            Text { text: Lang.t("bpm"); color: Theme.heart; font.pixelSize: Theme.fontSmall + 1; font.bold: true; y: 14 }
                        }
                    }

                    LineChart {
                        Layout.fillWidth: true; Layout.preferredHeight: 44
                        compact: true; lineColor: Theme.heart; points: page.hrH; reveal: 1
                    }

                    GridLayout {
                        Layout.fillWidth: true; columns: 3; columnSpacing: 8
                        Repeater {
                            model: [
                                { p: "minShort", k: "min" },
                                { p: "maxShort", k: "max" },
                                { p: "avgShort", k: "avg" }
                            ]
                            delegate: Rectangle {
                                Layout.fillWidth: true; height: 28; radius: 10; color: Theme.surface2
                                Text {
                                    anchors.centerIn: parent
                                    text: page.hrStatLabel(modelData.p, modelData.k)
                                    color: Theme.gray; font.pixelSize: 11; font.bold: true
                                }
                            }
                        }
                    }
                }
            }

            // --- Grid 2 columnas: 2. Respiración (Modo Respiración) + 3. Temperatura (Evolución Temp) ---
            GridLayout {
                Layout.fillWidth: true; columns: 2; columnSpacing: 12; rowSpacing: 12

                // 2. Frecuencia Respiratoria
                VCard {
                    Layout.fillWidth: true; Layout.preferredHeight: 162; autoHeight: false
                    delay: 80; accent: Theme.resp; clickable: true; padding: 14
                    onClicked: Nav.push("evolution", { metric: "rr" })
                    ColumnLayout {
                        anchors.fill: parent; spacing: 6
                        RowLayout {
                            Layout.fillWidth: true
                            Rectangle {
                                width: 32; height: 32; radius: 16
                                color: Qt.rgba(Theme.resp.r, Theme.resp.g, Theme.resp.b, 0.14)
                                Icon { anchors.centerIn: parent; name: "lungs"; size: 17; color: Theme.resp }
                            }
                            Item { Layout.fillWidth: true }
                            Rectangle {
                                height: 20; width: rpmTag.implicitWidth + 14; radius: 10
                                color: Qt.rgba(Theme.resp.r, Theme.resp.g, Theme.resp.b, 0.14)
                                Text { id: rpmTag; anchors.centerIn: parent; text: Lang.t("rpm").toUpperCase(); color: Theme.resp; font.pixelSize: 10; font.bold: true }
                            }
                        }
                        Text { text: Lang.t("respRate"); color: Theme.gray; font.pixelSize: Theme.fontSmall; elide: Text.ElideRight; Layout.fillWidth: true }
                        Row {
                            spacing: 4
                            Text {
                                text: ble.state === "connected" && ble.respRate > 0 ? page.shownRr.toFixed(1) : "--"
                                color: Theme.resp; font.pixelSize: 28; font.bold: true
                            }
                            Text { text: Lang.t("rpm"); color: Theme.gray; font.pixelSize: Theme.fontSmall; y: 12 }
                        }
                        LineChart {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            compact: true; lineColor: Theme.resp; points: page.rrH; reveal: 1
                        }
                    }
                }

                // 3. Temperatura Corporal
                VCard {
                    Layout.fillWidth: true; Layout.preferredHeight: 162; autoHeight: false
                    delay: 140; accent: Theme.temp; clickable: true; padding: 14
                    onClicked: Nav.push("evolution", { metric: "temp" })
                    ColumnLayout {
                        anchors.fill: parent; spacing: 6
                        RowLayout {
                            Layout.fillWidth: true
                            Rectangle {
                                width: 32; height: 32; radius: 16
                                color: Qt.rgba(Theme.temp.r, Theme.temp.g, Theme.temp.b, 0.14)
                                Icon { anchors.centerIn: parent; name: "thermo"; size: 17; color: Theme.temp }
                            }
                            Item { Layout.fillWidth: true }
                            Rectangle {
                                height: 20; width: tTag.implicitWidth + 14; radius: 10
                                color: Qt.rgba(page.tempBadgeColor().r, page.tempBadgeColor().g, page.tempBadgeColor().b, 0.15)
                                Text { id: tTag; anchors.centerIn: parent; text: page.tempBadgeText(); color: page.tempBadgeColor(); font.pixelSize: 10; font.bold: true }
                            }
                        }
                        Text { text: Lang.t("temperature"); color: Theme.gray; font.pixelSize: Theme.fontSmall; elide: Text.ElideRight; Layout.fillWidth: true }
                        Row {
                            spacing: 4
                            Text {
                                text: ble.state === "connected" && ble.temperature > 0 ? page.shownTemp.toFixed(1) : "--"
                                color: Theme.white; font.pixelSize: 28; font.bold: true
                            }
                            Text { text: Lang.t("celsius"); color: Theme.temp; font.pixelSize: Theme.fontSmall + 1; font.bold: true; y: 12 }
                        }
                        LineChart {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            compact: true; lineColor: Theme.temp; points: page.tH; reveal: 1
                        }
                    }
                }
            }

            // --- 4. Nivel de Actividad Física (ancho completo -> pestaña Deporte/Actividad) ---
            VCard {
                Layout.fillWidth: true; delay: 200; accent: Theme.act; clickable: true; padding: 14
                onClicked: page.openTab(3)
                RowLayout {
                    width: parent.width; spacing: 12
                    Rectangle {
                        width: 40; height: 40; radius: 14
                        color: Qt.rgba(Theme.act.r, Theme.act.g, Theme.act.b, 0.14)
                        Icon { anchors.centerIn: parent; name: "bolt"; size: 21; color: Theme.act }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 2
                        Text { text: Lang.t("activityLevelFull"); color: Theme.gray; font.pixelSize: Theme.fontSmall }
                        RowLayout {
                            spacing: 6
                            Text {
                                text: ble.state === "connected" ? page.actText(ble.activity) : "--"
                                color: Theme.white; font.pixelSize: 17; font.bold: true
                            }
                            Text {
                                text: db.activityActive
                                      ? ("· " + Lang.t("recording") + " " + Lang.t(db.activityType))
                                      : (ble.state === "connected" ? ("· " + Math.round(ble.heartRate) + " " + Lang.t("bpm")) : Lang.t("tapSportHint"))
                                color: db.activityActive ? Theme.cyan : Theme.gray
                                font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                            }
                        }
                    }
                    Icon { name: "chevron"; rotation: -90; size: 18; color: Theme.gray }
                }
            }

            // --- 5. Acceso directo a Señal ECG en directo (ancho completo -> pestaña ECG) ---
            VCard {
                Layout.fillWidth: true; delay: 260; accent: Theme.heart; clickable: true; padding: 14
                onClicked: page.openTab(1)
                RowLayout {
                    width: parent.width; spacing: 12
                    Rectangle {
                        width: 40; height: 40; radius: 14
                        color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.14)
                        Icon { anchors.centerIn: parent; name: "ecg"; size: 21; color: Theme.heart }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 2
                        Text { text: Lang.t("ecgCardTitle"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody - 1 }
                        Text {
                            text: ble.state === "connected"
                                  ? (ble.streaming ? ("● " + Lang.t("ecgStable") + " · " + ble.ecgSampleRate + " Hz") : ("● " + Lang.t("streamPaused")))
                                  : ("● " + Lang.t("noSignal"))
                            color: ble.state === "connected" && ble.streaming ? "#1E8E3E" : Theme.gray
                            font.pixelSize: 11; font.bold: ble.state === "connected"
                        }
                    }
                    Text { text: Lang.t("open") + " →"; color: Theme.heart; font.bold: true; font.pixelSize: Theme.fontSmall }
                }
            }

            Text { text: Lang.t("infoOnly"); color: Theme.gray; font.pixelSize: 11; wrapMode: Text.Wrap; Layout.fillWidth: true }
        }
    }
}
