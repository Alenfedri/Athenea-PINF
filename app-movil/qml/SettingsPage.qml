// SettingsPage.qml - Wireframes 9 y 9.1: idioma, gestión de datos y eliminación de cuenta.
// Todas las operaciones de borrado piden CONFIRMACIÓN antes de ejecutarse.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: page
    property string pending: ""          // qué se va a borrar: "meas" | "all" | "account"

    GradientBg { anchors.fill: parent }
    PageHeader { id: hdr; title: Lang.t("settings"); anchors { top: parent.top; left: parent.left; right: parent.right } }

    Flickable {
        anchors { top: hdr.bottom; left: parent.left; right: parent.right; bottom: parent.bottom }
        contentHeight: col.height + 30; clip: true
        ColumnLayout {
            id: col; x: Theme.margin; width: parent.width - 2 * Theme.margin; spacing: 12

            // ----- Idioma: selector con "píldora" deslizante -----
            Text { text: Lang.t("language"); color: Theme.gray }
            Rectangle { Layout.fillWidth: true; height: 52; radius: 26; color: Theme.surface; border.color: Theme.grayDark
                Rectangle { width: parent.width / 2 - 6; height: 44; radius: 22; y: 4
                    x: (Lang.code === "es" ? 0 : parent.width / 2) + 3
                    Behavior on x { NumberAnimation { duration: 260; easing.type: Easing.OutBack } }
                    gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: Theme.gradA } GradientStop { position: 1; color: Theme.gradB } } }
                Row { anchors.fill: parent
                    Repeater { model: [ { c: "es", k: "spanish" }, { c: "en", k: "english" } ]
                        delegate: Item { width: parent.width / 2; height: parent.height
                            Text { anchors.centerIn: parent; text: Lang.t(modelData.k); font.bold: true; color: Lang.code === modelData.c ? Theme.onAccent : Theme.white }
                            MouseArea { anchors.fill: parent; onClicked: Lang.setLanguage(modelData.c) } } } }
            }

            // ----- Tema: 4 tarjetas con vista previa de colores; la elegida lleva borde y check -----
            Text { text: Lang.t("theme"); color: Theme.gray }
            GridLayout { Layout.fillWidth: true; columns: 2; columnSpacing: 10; rowSpacing: 10
                Repeater {
                    model: [ { m: "dark",        k: "themeDark",    c: ["#07101F", "#22D3EE", "#2F7BFF"], t: "#F4F8FF" },
                             { m: "light",       k: "themeLight",   c: ["#F8F5EE", "#9E472A", "#3F5741"], t: "#2B2B2B" },
                             { m: "cardiac",     k: "themeCardiac", c: ["#FEE2E2", "#E11D48", "#B91C1C"], t: "#2B2B2B" },
                             { m: "respiration", k: "themeResp",    c: ["#E0F2FE", "#0284C7", "#0369A1"], t: "#1E293B" } ]
                    delegate: Rectangle {
                        id: tile
                        property bool sel: Theme.userMode === modelData.m
                        property var dots: [modelData.c[1], modelData.c[2]]
                        Layout.fillWidth: true; Layout.preferredHeight: 84; radius: 16
                        color: modelData.c[0]
                        border.width: sel ? 3 : 1; border.color: sel ? Theme.cyan : Theme.grayDark
                        scale: tmouse.pressed ? 0.96 : (sel ? 1.03 : 1)
                        Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }
                        Behavior on border.width { NumberAnimation { duration: 150 } }
                        Row { x: 12; y: 12; spacing: 6                       // dos puntos con los colores de acento del tema
                            Repeater { model: tile.dots; delegate: Rectangle { width: 16; height: 16; radius: 8; color: modelData } } }
                        Text { x: 12; anchors.bottom: parent.bottom; anchors.bottomMargin: 10; text: Lang.t(modelData.k); color: modelData.t; font.bold: true; font.pixelSize: Theme.fontSmall + 2 }
                        Icon { visible: sel; anchors { right: parent.right; top: parent.top; margins: 10 } name: "check"; size: 20; color: modelData.c[1] }
                        MouseArea { id: tmouse; anchors.fill: parent; onClicked: Theme.setMode(modelData.m) }
                    }
                }
            }
            RowLayout { Layout.fillWidth: true; visible: Theme.userMode === "light"
                Text { text: Lang.t("themeContext"); color: Theme.white; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: Theme.fontSmall + 2 }
                Switch { checked: Theme.contextual; onToggled: Theme.setContextual(checked) } }

            // ----- Gestión de datos (solo con sesión iniciada) -----
            Collapsible { visible: db.loggedIn; Layout.fillWidth: true; title: Lang.t("dataMgmt")
                VButton { width: parent.width; text: Lang.t("delMeas"); iconName: "trash"; primary: false; onClicked: { page.pending = "meas"; confirm.open() } }
                VButton { width: parent.width; text: Lang.t("delAll"); iconName: "trash"; primary: false; onClicked: { page.pending = "all"; confirm.open() } }
                VButton { width: parent.width; text: Lang.t("delAccount"); iconName: "warning"; primary: false; tint: Theme.danger; onClicked: { page.pending = "account"; confirm.open() } }
            }
            Collapsible { Layout.fillWidth: true; title: Lang.t("about")
                Text { width: parent.width; text: "VitaBand Software\n" + Lang.t("version") + " 1.0\nAthenea"; color: Theme.gray; wrapMode: Text.Wrap }
            }
        }
    }

    // ----- Ventana de confirmación (wireframe 9.1 / 17) -----
    Popup {
        id: confirm
        modal: true; anchors.centerIn: parent; width: parent.width - 48; padding: 20
        enter: Transition { ParallelAnimation {
            NumberAnimation { property: "scale"; from: 0.85; to: 1; duration: 220; easing.type: Easing.OutBack }
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 180 } } }
        Overlay.modal: Rectangle { color: Theme.overlay }
        background: Rectangle { radius: Theme.radius; color: Theme.surface; border.color: page.pending === "account" ? Theme.danger : Theme.cyan }
        contentItem: ColumnLayout { spacing: 14
            Text { text: Lang.t("areYouSure"); color: Theme.white; font.bold: true; font.pixelSize: Theme.fontTitle - 2 }
            Text { Layout.fillWidth: true; wrapMode: Text.Wrap; color: Theme.gray
                   text: page.pending === "meas" ? Lang.t("delMeasMsg") : page.pending === "all" ? Lang.t("delAllMsg") : Lang.t("delAccMsg") }
            RowLayout { spacing: 10
                VButton { text: Lang.t("cancel"); primary: false; Layout.fillWidth: true; onClicked: confirm.close() }
                VButton { text: Lang.t("confirm"); tint: Theme.danger; Layout.fillWidth: true
                    onClicked: {
                        confirm.close()
                        if (page.pending === "meas") db.deleteMeasurements()
                        else if (page.pending === "all") db.deleteEverything()
                        else if (page.pending === "account") { db.deleteAccount(); Nav.goRoot("login"); return }
                        Nav.toast(Lang.t("done"))
                    } }
            }
        }
    }
}
