// EvolutionPage.qml - Wireframe 4.2: Evolución de parámetros biométricos (Modo Cardíaco / Modo Respiración / Evolución).
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page
    property string metric: "hr"   // "hr" | "rr" | "temp" | "activity"
    property int rangeIdx: 1       // 0: 1h, 1: 24h, 2: 7d, 3: 30d
    property var pts: []
    property var stat: ({})

    readonly property var rangeSpans: [3600000, 86400000, 7 * 86400000, 30 * 86400000]
    readonly property var rangeLabels: ["1h", "24h", "7d", "30d"]
    readonly property var rangeLongKeys: ["last1h", "last24h", "last7", "last30"]

    function metricColor(m) {
        switch (m) {
        case "hr": return Theme.heart
        case "rr": return Theme.resp
        case "temp": return Theme.temp
        default: return Theme.act
        }
    }
    function metricTitle(m) {
        switch (m) {
        case "hr": return Lang.t("heartRateFull")
        case "rr": return Lang.t("respRateFull")
        case "temp": return Lang.t("tempFull")
        default: return Lang.t("activityFull")
        }
    }
    function metricUnit(m) {
        switch (m) {
        case "hr": return " " + Lang.t("bpm")
        case "rr": return " " + Lang.t("rpm")
        case "temp": return " " + Lang.t("celsius")
        default: return ""
        }
    }
    function headerTitle() {
        if (metric === "hr") return Lang.t("modeCardiac")
        if (metric === "rr") return Lang.t("modeResp")
        return Lang.t("evoTitle")
    }
    function formatStat(v) {
        if (v === null || v === undefined || Number(stat.count || 0) === 0) return "--"
        if (metric === "activity") {
            var r = Math.round(Number(v))
            return r <= 0 ? Lang.t("rest") : (r === 1 ? Lang.t("medium") : Lang.t("intense"))
        }
        var dec = (metric === "hr") ? 0 : 1
        return Number(v).toFixed(dec) + metricUnit(metric)
    }
    function summaryText() {
        if (!stat || Number(stat.count || 0) === 0) return Lang.t("evoNoData")
        var avg = Number(stat.avg)
        if (metric === "hr") {
            if (avg > 100) return Lang.t("evoHrHigh").arg(Math.round(avg))
            if (avg < 55) return Lang.t("evoHrLow").arg(Math.round(avg))
            return Lang.t("evoHrNormal").arg(Math.round(avg))
        }
        if (metric === "rr") {
            return avg > 20 ? Lang.t("evoRrHigh").arg(avg.toFixed(1)) : Lang.t("evoRrNormal").arg(avg.toFixed(1))
        }
        if (metric === "temp") {
            return avg > 37.5 ? Lang.t("evoTempHigh").arg(avg.toFixed(1)) : Lang.t("evoTempNormal").arg(avg.toFixed(1))
        }
        return Lang.t("evoActSummary").arg(stat.count)
    }

    function updateTheme() {
        if (Theme.contextual && Theme.userMode === "light") {
            Theme.override = (metric === "hr") ? "cardiac" : (metric === "rr" ? "respiration" : "")
        } else {
            Theme.override = ""
        }
    }
    function reload() {
        if (!db.loggedIn) return
        var now = Date.now()
        var from = now - rangeSpans[rangeIdx]
        pts = db.series(from, now, metric, 120)
        stat = db.fieldStats(from, now, metric)
    }

    onMetricChanged: { updateTheme(); reload() }
    onRangeIdxChanged: reload()
    Component.onCompleted: { updateTheme(); reload() }
    StackView.onActivated: { updateTheme(); reload() }
    Component.onDestruction: Theme.override = ""
    Connections { target: db; function onDataChanged() { if (page.visible) page.reload() } }

    GradientBg { anchors.fill: parent }
    PageHeader { id: hdr; title: page.headerTitle(); anchors { top: parent.top; left: parent.left; right: parent.right } }

    Flickable {
        anchors { top: hdr.bottom; left: parent.left; right: parent.right; bottom: parent.bottom }
        contentHeight: col.height + 30; clip: true

        ColumnLayout {
            id: col
            x: Theme.margin; width: parent.width - 2 * Theme.margin; spacing: 14

            // ---------- Selector de intervalo temporal (1h, 24h, 7d, 30d) ----------
            Rectangle {
                Layout.fillWidth: true; height: 44; radius: 16
                color: Theme.surface; border.width: 1; border.color: Theme.grayDark
                RowLayout {
                    anchors.fill: parent; anchors.margins: 4; spacing: 4
                    Repeater {
                        model: page.rangeLabels
                        delegate: Rectangle {
                            Layout.fillWidth: true; Layout.fillHeight: true; radius: 12
                            property bool active: page.rangeIdx === index
                            color: active ? Theme.cyan : "transparent"
                            Behavior on color { ColorAnimation { duration: 160 } }
                            Text {
                                anchors.centerIn: parent; text: modelData
                                color: active ? Theme.onAccent : Theme.gray
                                font.pixelSize: Theme.fontSmall + 1; font.bold: true
                            }
                            MouseArea { anchors.fill: parent; onClicked: page.rangeIdx = index }
                        }
                    }
                }
            }

            // ---------- Selector de parámetro ----------
            Flickable {
                Layout.fillWidth: true; height: 38; contentWidth: pillRow.implicitWidth; clip: true
                Row {
                    id: pillRow; spacing: 8
                    Repeater {
                        model: [
                            { m: "hr",       k: "heartRate" },
                            { m: "rr",       k: "respRate" },
                            { m: "temp",     k: "temperature" },
                            { m: "activity", k: "activityLevel" }
                        ]
                        delegate: Rectangle {
                            height: 34; width: pTxt.implicitWidth + 24; radius: 17
                            property bool on: page.metric === modelData.m
                            property color colAccent: page.metricColor(modelData.m)
                            color: on ? colAccent : Theme.surface
                            border.width: 1; border.color: on ? colAccent : Theme.grayDark
                            Behavior on color { ColorAnimation { duration: 180 } }
                            Text {
                                id: pTxt; anchors.centerIn: parent; text: Lang.t(modelData.k)
                                color: on ? Theme.onAccent : Theme.white
                                font.pixelSize: Theme.fontSmall; font.bold: on
                            }
                            MouseArea { anchors.fill: parent; onClicked: page.metric = modelData.m }
                        }
                    }
                }
            }

            // ---------- Gráfica principal + Media / Máximo / Mínimo + Resumen ----------
            VCard {
                Layout.fillWidth: true; accent: page.metricColor(page.metric)
                ColumnLayout {
                    width: parent.width; spacing: 12
                    RowLayout {
                        Layout.fillWidth: true
                        Rectangle { width: 10; height: 10; radius: 5; color: page.metricColor(page.metric) }
                        Text { text: page.metricTitle(page.metric); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody; Layout.fillWidth: true }
                        Text { text: Lang.t(page.rangeLongKeys[page.rangeIdx]); color: Theme.gray; font.pixelSize: Theme.fontSmall }
                    }

                    LineChart {
                        Layout.fillWidth: true; Layout.preferredHeight: 170
                        animateOnChange: true; points: page.pts; lineColor: page.metricColor(page.metric)
                    }

                    GridLayout {
                        Layout.fillWidth: true; columns: 3; columnSpacing: 8
                        Repeater {
                            model: [
                                { k: "avg", v: page.formatStat(page.stat.avg) },
                                { k: "max", v: page.formatStat(page.stat.max) },
                                { k: "min", v: page.formatStat(page.stat.min) }
                            ]
                            delegate: Rectangle {
                                Layout.fillWidth: true; height: 54; radius: 14; color: Theme.surface2
                                Column {
                                    anchors.centerIn: parent; spacing: 2
                                    Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t(modelData.k); color: Theme.gray; font.pixelSize: 11 }
                                    Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.v; color: Theme.white; font.bold: true; font.pixelSize: 14 }
                                }
                            }
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true; radius: 14; color: Theme.surface2
                        implicitHeight: sumRow.implicitHeight + 20
                        RowLayout {
                            id: sumRow
                            anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 12 }
                            spacing: 10
                            Icon { name: "chart"; size: 18; color: page.metricColor(page.metric); Layout.alignment: Qt.AlignTop }
                            ColumnLayout {
                                Layout.fillWidth: true; spacing: 2
                                Text { text: Lang.t("summaryLabel"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontSmall }
                                Text { text: page.summaryText(); color: Theme.gray; font.pixelSize: Theme.fontSmall; wrapMode: Text.Wrap; Layout.fillWidth: true }
                            }
                        }
                    }
                }
            }

            // ---------- Acceso directo a ECG en vivo (solo en Modo Cardíaco) ----------
            VCard {
                visible: page.metric === "hr"; Layout.fillWidth: true; accent: Theme.heart; clickable: true; padding: 14
                onClicked: Nav.goTab(1)
                RowLayout {
                    width: parent.width; spacing: 12
                    Rectangle {
                        width: 40; height: 40; radius: 12; color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.14)
                        Icon { anchors.centerIn: parent; name: "ecg"; size: 22; color: Theme.heart }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 2
                        Text { text: Lang.t("ecgLiveTitle"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontBody - 1 }
                        Text { text: Lang.t("ecgLiveSub"); color: Theme.gray; font.pixelSize: Theme.fontSmall }
                    }
                    Text { text: Lang.t("viewEcg") + " →"; color: Theme.heart; font.bold: true; font.pixelSize: Theme.fontSmall }
                }
            }
        }
    }
}
