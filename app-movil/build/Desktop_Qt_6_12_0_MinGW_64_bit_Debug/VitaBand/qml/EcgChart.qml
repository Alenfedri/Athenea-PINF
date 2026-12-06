// EcgChart.qml - Monitor de ECG clínico realista con papel milimetrado (25 mm/s · 10 mm/mV),
// pulso de calibración de 1 mV, ejes numéricos (mV y segundos), detección de picos R y modo reproducción.
import QtQuick

Canvas {
    id: c
    property bool active: false          // ¿llega señal en directo?
    property int size: 400               // 4.0 s a 100 Hz
    property var buf: []
    property int pos: 0
    property var staticSamples: []       // si se rellena, dibuja un trazado guardado (modo historial)
    property real bpm: ble.heartRate
    property int rrMs: ble.rrIntervalMs
    property real peakMv: 0

    readonly property bool replayMode: staticSamples && staticSamples.length > 0

    Component.onCompleted: resetBuf()
    function resetBuf() {
        buf = new Array(size)
        for (var i = 0; i < size; i++) buf[i] = null
        pos = 0
        requestPaint()
    }

    onStaticSamplesChanged: requestPaint()
    onActiveChanged: if (!active && !replayMode) requestPaint()

    Connections {
        target: ble
        function onEcgSample(v) {
            if (c.replayMode) return
            c.buf[c.pos] = v
            c.pos = (c.pos + 1) % c.size
        }
        function onStateChanged() {
            if (ble.state === "disconnected" && !c.replayMode) c.resetBuf()
        }
    }
    Connections { target: Theme; function onModeChanged() { c.requestPaint() } }
    Timer { interval: 33; running: c.visible && !c.replayMode; repeat: true; onTriggered: c.requestPaint() }

    onPaint: {
        var ctx = getContext("2d")
        ctx.reset()
        var w = width, h = height
        if (w <= 40 || h <= 40) return

        // Márgenes para los numeritos clínicos (eje mV a la izquierda, tiempos abajo, cabecera arriba)
        var L = 36, R = 8, T = 20, B = 18
        var pw = w - L - R
        var ph = h - T - B
        if (pw <= 10 || ph <= 10) return

        // Cuadrícula médica: 20 cuadros grandes en X (0.20 s/cuadro -> 4.0 s totales)
        // y rango vertical calibrado -0.8 mV .. +1.6 mV (2.4 mV = 4.8 cuadros de 0.5 mV)
        var minMv = -0.8, maxMv = 1.6
        var spanMv = maxMv - minMv

        function X(i, total) { return L + (i / Math.max(1, total - 1)) * pw }
        function Ymv(mv) { return T + (1.0 - (mv - minMv) / spanMv) * ph }

        // 1) Subdivisión fina (1 mm = 0.04 s x 0.1 mV)
        ctx.strokeStyle = Qt.rgba(Theme.ecgGrid.r, Theme.ecgGrid.g, Theme.ecgGrid.b, 0.45)
        ctx.lineWidth = 0.6
        for (var mx = 0; mx <= 100; mx++) {
            if (mx % 5 === 0) continue
            var gx = L + (mx / 100.0) * pw
            ctx.beginPath(); ctx.moveTo(gx, T); ctx.lineTo(gx, T + ph); ctx.stroke()
        }
        for (var mvStep = -8; mvStep <= 16; mvStep++) {
            if (mvStep % 5 === 0) continue
            var gy = Ymv(mvStep * 0.1)
            ctx.beginPath(); ctx.moveTo(L, gy); ctx.lineTo(L + pw, gy); ctx.stroke()
        }

        // 2) Cuadrícula mayor (5 mm = 0.20 s x 0.5 mV)
        ctx.strokeStyle = Theme.ecgGrid
        ctx.lineWidth = 1.1
        for (var cx = 0; cx <= 20; cx++) {
            var xMaj = L + (cx / 20.0) * pw
            ctx.beginPath(); ctx.moveTo(xMaj, T); ctx.lineTo(xMaj, T + ph); ctx.stroke()
        }
        var majorMvs = [-0.5, 0.0, 0.5, 1.0, 1.5]
        for (var m = 0; m < majorMvs.length; m++) {
            var mvVal = majorMvs[m]
            var yMaj = Ymv(mvVal)
            ctx.strokeStyle = (mvVal === 0.0)
                              ? Qt.rgba(Theme.gray.r, Theme.gray.g, Theme.gray.b, 0.45)
                              : Theme.ecgGrid
            ctx.lineWidth = (mvVal === 0.0) ? 1.2 : 1.0
            ctx.beginPath(); ctx.moveTo(L, yMaj); ctx.lineTo(L + pw, yMaj); ctx.stroke()
        }

        // 3) Numeritos de escala vertical (mV) y horizontal (segundos)
        ctx.fillStyle = Theme.gray
        ctx.font = "10px monospace"
        ctx.textAlign = "right"
        ctx.fillText("mV", L - 4, T - 6)
        for (var ym = 0; ym < majorMvs.length; ym++) {
            var lblMv = majorMvs[ym]
            var txtMv = (lblMv > 0 ? "+" : "") + lblMv.toFixed(1)
            ctx.fillText(txtMv, L - 4, Ymv(lblMv) + 3)
        }

        ctx.textAlign = "center"
        for (var sIdx = 0; sIdx <= 5; sIdx++) {
            var sec = sIdx * 0.8
            var sx = L + (sIdx / 5.0) * pw
            if (sIdx === 0) ctx.textAlign = "left"
            else if (sIdx === 5) ctx.textAlign = "right"
            else ctx.textAlign = "center"
            ctx.fillText(sec.toFixed(1) + "s", sx, h - 4)
        }

        // 4) Pulso estándar de calibración 1.0 mV a la izquierda
        ctx.strokeStyle = Qt.rgba(Theme.ecgLine.r, Theme.ecgLine.g, Theme.ecgLine.b, 0.65)
        ctx.lineWidth = 1.4
        var calX0 = L + 2, calX1 = L + 5, calX2 = L + 13, calX3 = L + 16
        var y0 = Ymv(0.0), y1 = Ymv(1.0)
        ctx.beginPath()
        ctx.moveTo(calX0, y0); ctx.lineTo(calX1, y0)
        ctx.lineTo(calX1, y1); ctx.lineTo(calX2, y1)
        ctx.lineTo(calX2, y0); ctx.lineTo(calX3, y0)
        ctx.stroke()

        // 5) Cabecera clínica superior con datos reales
        ctx.font = "bold 10px monospace"
        ctx.fillStyle = Theme.gray
        ctx.textAlign = "left"
        var filterTxt = ble.ecgFilterOff ? Lang.t("ecgRaw") : Lang.t("ecgFiltered")
        ctx.fillText("25 mm/s · 10 mm/mV · 100 Hz · " + filterTxt, L, 13)

        var src = replayMode ? staticSamples : buf
        var total = src ? src.length : 0
        if (total < 2) return

        // Detección de baseline (2048 para ADC 12-bit VitaBand, o media si el hardware envía otro offset)
        var sum = 0, cnt = 0, mnRaw = 1e9, mxRaw = -1e9
        for (var i = 0; i < total; i++) {
            var raw = src[i]
            if (raw === null || raw === undefined) continue
            sum += raw; cnt++
            if (raw < mnRaw) mnRaw = raw
            if (raw > mxRaw) mxRaw = raw
        }
        if (cnt === 0) return
        var avgRaw = sum / cnt
        var baseline = (avgRaw > 1200 && avgRaw < 2900) ? 2048.0 : avgRaw
        var gain = 750.0
        if ((mxRaw - mnRaw) / gain > 2.3) gain = (mxRaw - mnRaw) / 2.1

        function toMv(v) { return (v - baseline) / gain }

        // Detectar picos R locales para anotar amplitud en mV sobre el trazado
        var rPeaks = []
        var maxPeak = 0
        for (var p = 2; p < total - 2; p++) {
            if (src[p] === null || src[p - 1] === null || src[p + 1] === null) continue
            if (!replayMode && (p >= pos && p < pos + 12)) continue
            var mvP = toMv(src[p])
            if (mvP > 0.55 && src[p] >= src[p - 1] && src[p] >= src[p + 1] && src[p] >= src[p - 2] && src[p] >= src[p + 2]) {
                if (rPeaks.length === 0 || (p - rPeaks[rPeaks.length - 1].idx) >= 24) {
                    rPeaks.push({ idx: p, mv: mvP })
                    if (mvP > maxPeak) maxPeak = mvP
                }
            }
        }
        peakMv = maxPeak

        // Telemetría numérica arriba a la derecha
        ctx.textAlign = "right"
        ctx.fillStyle = Theme.ecgLine
        if (replayMode) {
            ctx.fillText((maxPeak > 0 ? ("R: +" + maxPeak.toFixed(2) + " mV · ") : "") + (total / 100.0).toFixed(1) + " s", L + pw, 13)
        } else if (active) {
            var latestIdx = (pos + total - 1) % total
            var latestMv = src[latestIdx] !== null ? toMv(src[latestIdx]) : 0
            var bpmTxt = bpm > 0 ? (Math.round(bpm) + " " + Lang.t("bpm")) : "--"
            var rrTxt = rrMs > 0 ? ("RR " + rrMs + "ms") : ""
            var mvTxt = (latestMv >= 0 ? "+" : "") + latestMv.toFixed(2) + " mV"
            ctx.fillText(bpmTxt + (rrTxt !== "" ? (" · " + rrTxt) : "") + " · " + mvTxt, L + pw, 13)
        }

        // 6) Recortar área de trazado y dibujar línea ECG con brillo hospitalario
        ctx.save()
        ctx.beginPath(); ctx.rect(L, T, pw, ph); ctx.clip()
        ctx.lineJoin = "round"; ctx.lineCap = "round"
        for (var pass = 0; pass < 2; pass++) {
            ctx.strokeStyle = pass === 0 ? Qt.rgba(Theme.ecgLine.r, Theme.ecgLine.g, Theme.ecgLine.b, 0.24) : Theme.ecgLine
            ctx.lineWidth = pass === 0 ? 6.5 : 2.1
            ctx.beginPath()
            var started = false
            for (var k = 0; k < total; k++) {
                if (src[k] === null || src[k] === undefined) { started = false; continue }
                var gapAhead = !replayMode && (k >= pos && k < pos + 12)
                if (gapAhead) { started = false; continue }
                var px = X(k, total)
                var py = Ymv(toMv(src[k]))
                if (!started) { ctx.moveTo(px, py); started = true } else ctx.lineTo(px, py)
            }
            ctx.stroke()
        }

        // Marcadores numéricos de pico R sobre las ondas R
        ctx.font = "9px monospace"
        ctx.textAlign = "center"
        for (var r = 0; r < rPeaks.length; r++) {
            var pk = rPeaks[r]
            var rx = X(pk.idx, total)
            var ry = Math.max(T + 11, Ymv(pk.mv))
            ctx.fillStyle = Theme.ecgLine
            ctx.beginPath(); ctx.arc(rx, Ymv(pk.mv), 2.5, 0, 6.2832); ctx.fill()
            ctx.fillStyle = Theme.white
            ctx.fillText("+" + pk.mv.toFixed(2), rx, ry - 5)
        }

        // Cursor luminoso de barrido
        if (active && !replayMode) {
            var curIdx = (pos + total - 1) % total
            var curVal = src[curIdx]
            if (curVal !== null && curVal !== undefined) {
                var cxPos = X(curIdx, total)
                var cyPos = Ymv(toMv(curVal))
                ctx.fillStyle = Qt.rgba(Theme.ecgLine.r, Theme.ecgLine.g, Theme.ecgLine.b, 0.35)
                ctx.beginPath(); ctx.arc(cxPos, cyPos, 7, 0, 6.2832); ctx.fill()
                ctx.fillStyle = Theme.white
                ctx.beginPath(); ctx.arc(cxPos, cyPos, 3.5, 0, 6.2832); ctx.fill()
            }
        }
        ctx.restore()
    }
}
