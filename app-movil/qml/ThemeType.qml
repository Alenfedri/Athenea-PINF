// =============================================================================
//  ThemeType.qml  -  "La paleta de colores y medidas"  [se publica como "Theme" desde main.cpp]
//  Hay 4 TEMAS intercambiables. Se cambian en  Ajustes -> Tema.
//      dark         Oscuro      : azul, cian, gris, negro y blanco (el original)
//      light        Claro       : crema, terracota y verde salvia (wireframe vitaband_v2)
//      cardiac      Cardíaco    : rojo suave   (wireframe: modo cardíaco)
//      respiration  Respiración : azul pastel  (wireframe: modo respiración)
//  Todas las pantallas leen estos nombres (Theme.bg, Theme.cyan, Theme.white...),
//  así que al cambiar de tema TODA la app cambia a la vez. Para crear un tema nuevo
//  basta con añadir otra entrada en la lista "palettes" y otra casilla en SettingsPage.
//  OJO: "white" = color del TEXTO, "cyan" = color principal de acento y "blue" =
//  acento secundario, sea cual sea el tema.
// =============================================================================
import QtQuick
import QtCore

QtObject {
    id: root

    // ---- Qué tema está elegido (se recuerda al cerrar la app) ----
    property Settings store: Settings {
        category: "theme"
        property string mode: "dark"
        property bool contextual: true     // tinte según pestaña (solo con el tema claro)
    }
    readonly property string userMode: store.mode          // lo que eligió la persona
    readonly property bool contextual: store.contextual
    property string override: ""                            // lo pone Shell: p. ej. "cardiac" en la pestaña ECG
    readonly property string mode: override !== "" ? override : store.mode   // el que se usa AHORA
    function setMode(m) { store.mode = m }
    function setContextual(on) { store.contextual = on }

    // ---- Las paletas ----
    readonly property var palettes: ({
        dark: { bg: "#07101F", surface: "#0E1B30", surface2: "#14264A", glow: "#0B3D91", blue: "#2F7BFF", cyan: "#22D3EE", gray: "#8A97AD", grayDark: "#2A3850", text: "#F4F8FF", onAccent: "#050A14", barBg: "#050A14", ecgBg: "#050A14", ecgGrid: "#14264A", ecgLine: "#22D3EE", danger: "#FF7B8A", overlay: "#CC050A14", gradA: "#2F7BFF", gradB: "#22D3EE", heart: "#22D3EE", resp: "#2F7BFF", temp: "#BFD3F2", act: "#7FA8FF", glowOpacity: 0.35, wavesOpacity: 0.8 },
        light: { bg: "#F8F5EE", surface: "#FFFFFF", surface2: "#E3E7DC", glow: "#E3E7DC", blue: "#3B66A3", cyan: "#9E472A", gray: "#7A7772", grayDark: "#E2DDD0", text: "#2B2B2B", onAccent: "#FFFFFF", barBg: "#FFFFFF", ecgBg: "#FFFFFF", ecgGrid: "#F6E3E3", ecgLine: "#E11D48", danger: "#DC2626", overlay: "#AA2B2B2B", gradA: "#B5573A", gradB: "#9E472A", heart: "#E11D48", resp: "#0284C7", temp: "#D97724", act: "#3F5741", glowOpacity: 0.9, wavesOpacity: 0.16 },
        cardiac: { bg: "#FEE2E2", surface: "#FFFFFF", surface2: "#FECACA", glow: "#FECACA", blue: "#B91C1C", cyan: "#E11D48", gray: "#7A7772", grayDark: "#F4C7C7", text: "#2B2B2B", onAccent: "#FFFFFF", barBg: "#FFFFFF", ecgBg: "#FFFFFF", ecgGrid: "#FBE0E0", ecgLine: "#E11D48", danger: "#B91C1C", overlay: "#AA2B2B2B", gradA: "#F43F5E", gradB: "#E11D48", heart: "#E11D48", resp: "#0284C7", temp: "#D97724", act: "#3F5741", glowOpacity: 0.9, wavesOpacity: 0.16 },
        respiration: { bg: "#E0F2FE", surface: "#FFFFFF", surface2: "#BAE6FD", glow: "#BAE6FD", blue: "#0369A1", cyan: "#0284C7", gray: "#5C6672", grayDark: "#BFE3F7", text: "#1E293B", onAccent: "#FFFFFF", barBg: "#FFFFFF", ecgBg: "#FFFFFF", ecgGrid: "#D9EEFB", ecgLine: "#0284C7", danger: "#B91C1C", overlay: "#AA1E293B", gradA: "#0EA5E9", gradB: "#0284C7", heart: "#E11D48", resp: "#0284C7", temp: "#D97724", act: "#3F5741", glowOpacity: 0.9, wavesOpacity: 0.16 }
    })
    readonly property var p: palettes[mode] || palettes.dark

    // ---- Colores publicados para las pantallas ----
    readonly property color bg: p.bg
    readonly property color surface: p.surface
    readonly property color surface2: p.surface2
    readonly property color glow: p.glow
    readonly property color blue: p.blue
    readonly property color cyan: p.cyan
    readonly property color gray: p.gray
    readonly property color grayDark: p.grayDark
    readonly property color text: p.text
    readonly property color onAccent: p.onAccent
    readonly property color barBg: p.barBg
    readonly property color ecgBg: p.ecgBg
    readonly property color ecgGrid: p.ecgGrid
    readonly property color ecgLine: p.ecgLine
    readonly property color danger: p.danger
    readonly property color overlay: p.overlay
    readonly property color gradA: p.gradA
    readonly property color gradB: p.gradB
    readonly property color heart: p.heart
    readonly property color resp: p.resp
    readonly property color temp: p.temp
    readonly property color act: p.act
    // Nombres antiguos que usan todas las pantallas (se mantienen para no tocar cada archivo):
    readonly property color white: p.text          // color del TEXTO principal
    readonly property color black: p.barBg         // fondo de barras
    readonly property color navy: p.glow           // resplandor del fondo
    readonly property real glowOpacity: p.glowOpacity
    readonly property real wavesOpacity: p.wavesOpacity

    // ---- Medidas comunes (iguales en todos los temas) ----
    readonly property int radius: 20
    readonly property int margin: 18
    readonly property int fontSmall: 12
    readonly property int fontBody: 15
    readonly property int fontTitle: 22
    readonly property int fontBig: 40
}
