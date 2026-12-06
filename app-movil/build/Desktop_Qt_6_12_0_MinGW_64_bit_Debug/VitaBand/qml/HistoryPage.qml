// HistoryPage.qml - Pestaña Historial (wireframes 5.1 y 5.2):
// Botones Estadísticas / Consejos / Filtros, modal de filtros por fecha/parámetro/horario/actividad,
// y lista de registros con insignia ECG y detalle interactivo.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page
    property var rows: []
    property var selectedRecord: ({})

    // Estado de filtros activos
    property bool dateFilterOn: false
    property var startDate: defaultStartDate()
    property var endDate: new Date()
    property int paramIdx: 0       // 0: all, 1: hr, 2: rr, 3: temp, 4: ecg
    property int timeActIdx: 0     // 0: all, 1: morning, ...

    // Borrador dentro del modal antes de pulsar "Aplicar"
    property bool draftDateOn: false
    property var draftStart: defaultStartDate()
    property var draftEnd: new Date()
    property int draftParamIdx: 0
    property int draftTimeActIdx: 0

    readonly property var paramKeys: ["all", "hr", "rr", "temp", "ecg"]
    readonly property var timeActKeys: ["all", "morning", "afternoon", "night", "rest", "medium", "intense", "sport", "sport:run", "sport:walk", "sport:cycling"]

    function defaultStartDate() {
        var d = new Date()
        d.setDate(d.getDate() - 7)
        return d
    }
    function startOfDayMs(d) {
        var x = new Date(d.getTime()); x.setHours(0, 0, 0, 0); return x.getTime()
    }
    function endOfDayMs(d) {
        var x = new Date(d.getTime()); x.setHours(23, 59, 59, 999); return x.getTime()
    }
    function shiftDate(d, days) {
        var x = new Date(d.getTime()); x.setDate(x.getDate() + days); return x
    }
    function fmtDate(d) {
        return Qt.formatDate(d, "dd/MM/yyyy")
    }
    function actLabel(rec) {
        if (rec.activityLabel && rec.activityLabel !== "") return Lang.t(rec.activityLabel)
        var a = rec.activity
        return a === 0 ? Lang.t("rest") : a === 1 ? Lang.t("medium") : a === 2 ? Lang.t("intense") : Lang.t("other")
    }
    function activeFilterCount() {
        var n = 0
        if (dateFilterOn) n++
        if (paramIdx !== 0) n++
        if (timeActIdx !== 0) n++
        return n
    }

    function openFilters() {
        draftDateOn = dateFilterOn
        draftStart = new Date(startDate.getTime())
        draftEnd = new Date(endDate.getTime())
        draftParamIdx = paramIdx
        draftTimeActIdx = timeActIdx
        filterModal.open()
    }
    function applyFilters() {
        dateFilterOn = draftDateOn
        startDate = new Date(draftStart.getTime())
        endDate = new Date(draftEnd.getTime())
        paramIdx = draftParamIdx
        timeActIdx = draftTimeActIdx
        filterModal.close()
        reload()
    }
    function clearFilters() {
        dateFilterOn = false
        startDate = defaultStartDate()
        endDate = new Date()
        paramIdx = 0
        timeActIdx = 0
        draftDateOn = false
        draftStart = defaultStartDate()
        draftEnd = new Date()
        draftParamIdx = 0
        draftTimeActIdx = 0
        filterModal.close()
        reload()
    }

    function reload() {
        if (!db.loggedIn) return
        var fromMs = dateFilterOn ? startOfDayMs(startDate) : 0
        var toMs = dateFilterOn ? endOfDayMs(endDate) : 0
        rows = db.filteredHistory(fromMs, toMs, paramKeys[paramIdx], timeActKeys[timeActIdx], 200)
    }

    Component.onCompleted: reload()
    onVisibleChanged: if (visible) reload()
    Connections { target: db; function onDataChanged() { if (page.visible) page.reload() } }

    ListView {
        id: list
        anchors.fill: parent; clip: true; spacing: 10
        model: page.rows
        leftMargin: Theme.margin; rightMargin: Theme.margin; bottomMargin: 20

        header: ColumnLayout {
            width: list.width - 2 * Theme.margin; spacing: 12

            Text { text: Lang.t("history"); color: Theme.white; font.pixelSize: Theme.fontTitle; font.bold: true }

            // ---------- Barra superior: Estadísticas · Consejos · Filtros (Wireframe 5.1) ----------
            RowLayout {
                Layout.fillWidth: true; spacing: 8

                Rectangle {
                    height: 36; radius: 14; color: Theme.surface; border.width: 1; border.color: Theme.grayDark
                    Layout.preferredWidth: statsRow.implicitWidth + 20
                    RowLayout {
                        id: statsRow; anchors.centerIn: parent; spacing: 6
                        Icon { name: "chart"; size: 15; color: Theme.cyan }
                        Text { text: Lang.t("statsShort"); color: Theme.white; font.pixelSize: 12; font.bold: true }
                    }
                    MouseArea { anchors.fill: parent; onClicked: Nav.push("stats") }
                }

                Rectangle {
                    height: 36; radius: 14; color: Theme.surface; border.width: 1; border.color: Theme.grayDark
                    Layout.preferredWidth: adviceRow.implicitWidth + 20
                    RowLayout {
                        id: adviceRow; anchors.centerIn: parent; spacing: 6
                        Icon { name: "check"; size: 15; color: Theme.temp }
                        Text { text: Lang.t("adviceShort"); color: Theme.white; font.pixelSize: 12; font.bold: true }
                    }
                    MouseArea { anchors.fill: parent; onClicked: Nav.push("stats", { focusAdvice: true }) }
                }

                Item { Layout.fillWidth: true }

                Rectangle {
                    height: 36; radius: 14
                    color: page.activeFilterCount() > 0 ? Theme.cyan : Theme.surface2
                    border.width: 1; border.color: page.activeFilterCount() > 0 ? Theme.cyan : Theme.grayDark
                    Layout.preferredWidth: fRow.implicitWidth + 24
                    RowLayout {
                        id: fRow; anchors.centerIn: parent; spacing: 6
                        Icon { name: "settings"; size: 15; color: page.activeFilterCount() > 0 ? Theme.onAccent : Theme.white }
                        Text {
                            text: Lang.t("filters") + (page.activeFilterCount() > 0 ? (" (" + page.activeFilterCount() + ")") : "")
                            color: page.activeFilterCount() > 0 ? Theme.onAccent : Theme.white
                            font.pixelSize: 12; font.bold: true
                        }
                    }
                    MouseArea { anchors.fill: parent; onClicked: page.openFilters() }
                }
            }

            // Resumen de filtros activos (si hay alguno puesto)
            RowLayout {
                visible: page.activeFilterCount() > 0
                Layout.fillWidth: true; spacing: 8
                Text {
                    text: (page.dateFilterOn ? (page.fmtDate(page.startDate) + " – " + page.fmtDate(page.endDate) + " · ") : "")
                          + (page.paramIdx > 0 ? (Lang.t("param_" + page.paramKeys[page.paramIdx]) + " · ") : "")
                          + (page.timeActIdx > 0 ? Lang.t("filter_" + page.timeActKeys[page.timeActIdx].replace(":", "_")) : "")
                    color: Theme.cyan; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                }
                Text {
                    text: Lang.t("clear")
                    color: Theme.danger; font.pixelSize: 11; font.bold: true
                    MouseArea { anchors.fill: parent; onClicked: page.clearFilters() }
                }
            }

            Text {
                visible: page.rows.length === 0
                text: Lang.t("noData")
                color: Theme.gray; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 28
            }
        }

        delegate: VCard {
            width: list.width - 2 * Theme.margin; padding: 14; clickable: true
            accent: modelData.hasEcg ? Theme.heart : (modelData.kind === "activity" ? Theme.blue : Theme.cyan)
            onClicked: { page.selectedRecord = modelData; detailPopup.open() }

            RowLayout {
                width: parent.width; spacing: 12
                Rectangle {
                    width: 40; height: 40; radius: 20
                    color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.12)
                    Icon { anchors.centerIn: parent; name: "heart"; size: 20; color: Theme.heart }
                }
                ColumnLayout {
                    Layout.fillWidth: true; spacing: 3
                    RowLayout {
                        spacing: 6
                        Text {
                            text: Math.round(modelData.hr) + " " + Lang.t("bpm")
                            color: Theme.white; font.bold: true; font.pixelSize: 14
                        }
                        Text {
                            text: "· " + Number(modelData.rr).toFixed(1) + " " + Lang.t("rpm")
                            color: Theme.resp; font.bold: true; font.pixelSize: 12
                        }
                        Text {
                            text: "· " + Number(modelData.temp).toFixed(1) + " " + Lang.t("celsius")
                            color: page.paramIdx === 3 ? Theme.temp : Theme.gray; font.pixelSize: 12
                        }
                    }
                    Text {
                        text: Qt.formatDateTime(new Date(modelData.ts), "dd/MM/yyyy · hh:mm") + " · " + page.actLabel(modelData)
                        color: Theme.gray; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true
                    }
                }
                Rectangle {
                    visible: modelData.hasEcg
                    height: 22; width: ecgBadge.implicitWidth + 12; radius: 6
                    color: Qt.rgba(Theme.heart.r, Theme.heart.g, Theme.heart.b, 0.14)
                    Text { id: ecgBadge; anchors.centerIn: parent; text: "ECG"; color: Theme.heart; font.pixelSize: 10; font.bold: true }
                }
                Icon { name: "chevron"; rotation: -90; size: 16; color: Theme.gray }
            }
        }

        add: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 220 } }
    }

    // ---------- Modal 5.2: Búsqueda y filtrado del historial ----------
    Popup {
        id: filterModal
        modal: true; anchors.centerIn: parent; width: parent.width - 32; padding: 18
        enter: Transition { ParallelAnimation {
            NumberAnimation { property: "scale"; from: 0.9; to: 1; duration: 200; easing.type: Easing.OutBack }
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 160 } } }
        Overlay.modal: Rectangle { color: Theme.overlay }
        background: Rectangle { radius: 24; color: Theme.surface; border.color: Theme.cyan; border.width: 1 }

        contentItem: ColumnLayout {
            spacing: 12

            RowLayout {
                Layout.fillWidth: true
                Text { text: Lang.t("filters"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontTitle - 3; Layout.fillWidth: true }
                Rectangle {
                    width: 30; height: 30; radius: 15; color: Theme.surface2
                    Text { anchors.centerIn: parent; text: "✕"; color: Theme.white; font.bold: true; font.pixelSize: 13 }
                    MouseArea { anchors.fill: parent; onClicked: filterModal.close() }
                }
            }

            // Rango rápido o personalizado de fechas
            RowLayout {
                Layout.fillWidth: true; spacing: 6
                Repeater {
                    model: [
                        { k: "all",   days: -1 },
                        { k: "today", days: 0 },
                        { k: "last7", days: 7 },
                        { k: "last30", days: 30 }
                    ]
                    delegate: Rectangle {
                        Layout.fillWidth: true; height: 30; radius: 10
                        property bool sel: (modelData.days < 0 && !page.draftDateOn)
                                           || (modelData.days >= 0 && page.draftDateOn
                                               && page.fmtDate(page.draftEnd) === page.fmtDate(new Date())
                                               && page.fmtDate(page.draftStart) === page.fmtDate(page.shiftDate(new Date(), -modelData.days)))
                        color: sel ? Theme.cyan : Theme.surface2
                        Text {
                            anchors.centerIn: parent; text: Lang.t(modelData.k)
                            color: sel ? Theme.onAccent : Theme.white; font.pixelSize: 11; font.bold: true
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                if (modelData.days < 0) {
                                    page.draftDateOn = false
                                } else {
                                    page.draftDateOn = true
                                    page.draftEnd = new Date()
                                    page.draftStart = page.shiftDate(new Date(), -modelData.days)
                                }
                            }
                        }
                    }
                }
            }

            // Fecha de inicio
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Text { text: Lang.t("startDate"); color: Theme.gray; font.pixelSize: 11; font.bold: true }
                Rectangle {
                    Layout.fillWidth: true; height: 42; radius: 12; color: Theme.surface2; border.width: 1; border.color: page.draftDateOn ? Theme.cyan : Theme.grayDark
                    RowLayout {
                        anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 8
                        Rectangle {
                            width: 30; height: 28; radius: 8; color: Theme.surface
                            Text { anchors.centerIn: parent; text: "−"; color: Theme.white; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: { page.draftDateOn = true; page.draftStart = page.shiftDate(page.draftStart, -1) } }
                        }
                        Text {
                            Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter
                            text: page.draftDateOn ? page.fmtDate(page.draftStart) : Lang.t("anyDate")
                            color: Theme.white; font.pixelSize: 13; font.bold: true
                        }
                        Rectangle {
                            width: 30; height: 28; radius: 8; color: Theme.surface
                            Text { anchors.centerIn: parent; text: "+"; color: Theme.white; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: { page.draftDateOn = true; page.draftStart = page.shiftDate(page.draftStart, 1) } }
                        }
                    }
                }
            }

            // Fecha de fin
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Text { text: Lang.t("endDate"); color: Theme.gray; font.pixelSize: 11; font.bold: true }
                Rectangle {
                    Layout.fillWidth: true; height: 42; radius: 12; color: Theme.surface2; border.width: 1; border.color: page.draftDateOn ? Theme.cyan : Theme.grayDark
                    RowLayout {
                        anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 8
                        Rectangle {
                            width: 30; height: 28; radius: 8; color: Theme.surface
                            Text { anchors.centerIn: parent; text: "−"; color: Theme.white; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: { page.draftDateOn = true; page.draftEnd = page.shiftDate(page.draftEnd, -1) } }
                        }
                        Text {
                            Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter
                            text: page.draftDateOn ? page.fmtDate(page.draftEnd) : Lang.t("anyDate")
                            color: Theme.white; font.pixelSize: 13; font.bold: true
                        }
                        Rectangle {
                            width: 30; height: 28; radius: 8; color: Theme.surface
                            Text { anchors.centerIn: parent; text: "+"; color: Theme.white; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: { page.draftDateOn = true; page.draftEnd = page.shiftDate(page.draftEnd, 1) } }
                        }
                    }
                }
            }

            // Tipo de parámetro
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Text { text: Lang.t("paramType"); color: Theme.gray; font.pixelSize: 11; font.bold: true }
                VCombo {
                    Layout.fillWidth: true
                    model: [
                        Lang.t("param_all"),
                        Lang.t("param_hr"),
                        Lang.t("param_rr"),
                        Lang.t("param_temp"),
                        Lang.t("param_ecg")
                    ]
                    currentIndex: page.draftParamIdx
                    onActivated: page.draftParamIdx = currentIndex
                }
            }

            // Intervalo horario / Actividad
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Text { text: Lang.t("timeOrActivity"); color: Theme.gray; font.pixelSize: 11; font.bold: true }
                VCombo {
                    Layout.fillWidth: true
                    model: [
                        Lang.t("filter_all"),
                        Lang.t("filter_morning"),
                        Lang.t("filter_afternoon"),
                        Lang.t("filter_night"),
                        Lang.t("filter_rest"),
                        Lang.t("filter_medium"),
                        Lang.t("filter_intense"),
                        Lang.t("filter_sport"),
                        Lang.t("filter_sport_run"),
                        Lang.t("filter_sport_walk"),
                        Lang.t("filter_sport_cycling")
                    ]
                    currentIndex: page.draftTimeActIdx
                    onActivated: page.draftTimeActIdx = currentIndex
                }
            }

            RowLayout {
                Layout.fillWidth: true; spacing: 10; Layout.topMargin: 4
                VButton { text: Lang.t("clear"); primary: false; Layout.fillWidth: true; onClicked: page.clearFilters() }
                VButton { text: Lang.t("apply"); Layout.fillWidth: true; onClicked: page.applyFilters() }
            }
        }
    }

    // ---------- Popup de detalle del registro (con trazado ECG si existe) ----------
    Popup {
        id: detailPopup
        modal: true; anchors.centerIn: parent; width: parent.width - 32; padding: 16
        enter: Transition { ParallelAnimation {
            NumberAnimation { property: "scale"; from: 0.9; to: 1; duration: 200; easing.type: Easing.OutBack }
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 160 } } }
        Overlay.modal: Rectangle { color: Theme.overlay }
        background: Rectangle { radius: Theme.radius; color: Theme.surface; border.color: page.selectedRecord.hasEcg ? Theme.heart : Theme.cyan; border.width: 1 }

        contentItem: ColumnLayout {
            spacing: 12
            Text {
                text: page.selectedRecord.hasEcg ? Lang.t("ecgRecordDetail") : Lang.t("recordDetail")
                color: Theme.white; font.bold: true; font.pixelSize: Theme.fontTitle - 4
            }
            Text {
                text: page.selectedRecord.ts
                      ? (Qt.formatDateTime(new Date(page.selectedRecord.ts), "dd/MM/yyyy · hh:mm:ss") + " · " + page.actLabel(page.selectedRecord))
                      : ""
                color: Theme.gray; font.pixelSize: Theme.fontSmall
            }

            Rectangle {
                visible: !!page.selectedRecord.hasEcg
                Layout.fillWidth: true; Layout.preferredHeight: 200; radius: 14
                color: Theme.ecgBg; border.width: 1; border.color: Theme.ecgLine; clip: true
                EcgChart {
                    anchors.fill: parent; anchors.margins: 4
                    staticSamples: page.selectedRecord.ecgSamples || []
                    bpm: page.selectedRecord.hr || 0
                }
            }

            GridLayout {
                Layout.fillWidth: true; columns: 3; columnSpacing: 8
                Rectangle {
                    Layout.fillWidth: true; height: 50; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("heartRate"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(page.selectedRecord.hr || 0) + " " + Lang.t("bpm"); color: Theme.heart; font.bold: true; font.pixelSize: 13 }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 50; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("respRate"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Number(page.selectedRecord.rr || 0).toFixed(1) + " " + Lang.t("rpm"); color: Theme.resp; font.bold: true; font.pixelSize: 13 }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; height: 50; radius: 12; color: Theme.surface2
                    Column { anchors.centerIn: parent; spacing: 1
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Lang.t("temperature"); color: Theme.gray; font.pixelSize: 10 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Number(page.selectedRecord.temp || 0).toFixed(1) + " " + Lang.t("celsius"); color: Theme.temp; font.bold: true; font.pixelSize: 13 }
                    }
                }
            }
            VButton { text: Lang.t("close"); Layout.fillWidth: true; onClicked: detailPopup.close() }
        }
    }
}
