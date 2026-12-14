"""Temas visuales de VitaBand: 4 paletas con contraste WCAG ≥ 4.5:1 en textos y curvas diferenciables."""

from __future__ import annotations

TEMA_DEFECTO = "Oscuro"

TEMAS: dict[str, dict[str, str]] = {
    "Oscuro": {"fondo": "#07111E", "tarjeta": "#0D1B2A", "texto": "#F8FAFC", "texto2": "#94A3B8",
               "acento": "#22D3EE", "acento2": "#3B82F6", "ecg": "#22D3EE", "bpm": "#F59E0B", "rpm": "#3B82F6"},
    "Claro": {"fondo": "#FAF5ED", "tarjeta": "#F2EAE0", "texto": "#1E293B", "texto2": "#475569",
              "acento": "#B44C27", "acento2": "#3F5E45", "ecg": "#B44C27", "bpm": "#0072B2", "rpm": "#3F5E45"},
    "Cardíaco": {"fondo": "#FCE4E6", "tarjeta": "#F9D2D6", "texto": "#1E293B", "texto2": "#572830",
                 "acento": "#E11D48", "acento2": "#B91C1C", "ecg": "#E11D48", "bpm": "#0072B2", "rpm": "#6D28D9"},
    "Respiración": {"fondo": "#E6F2FD", "tarjeta": "#D4E8FB", "texto": "#1E293B", "texto2": "#2C4A63",
                    "acento": "#0284C7", "acento2": "#0369A1", "ecg": "#0284C7", "bpm": "#C2410C", "rpm": "#6D28D9"},
}


def _rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def mezclar(a: str, b: str, t: float) -> str:
    """Mezcla lineal a→b (t = 0 → a, t = 1 → b)."""
    x, y = _rgb(a), _rgb(b)
    return "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(x, y))


def contraste(a: str, b: str) -> float:
    def lum(h):
        c = [(v / 255) / 12.92 if v / 255 <= 0.03928 else (((v / 255) + 0.055) / 1.055) ** 2.4 for v in _rgb(h)]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def paleta_curvas(nombre: str) -> dict[str, str]:
    t = TEMAS.get(nombre, TEMAS[TEMA_DEFECTO])
    return {k: t[k] for k in ("ecg", "bpm", "rpm")}


def construir_qss(base: str, nombre: str) -> str:
    """Traduce la hoja de estilos base (Obsidiana) a la paleta pedida sustituyendo sus colores."""
    t = TEMAS.get(nombre, TEMAS[TEMA_DEFECTO])
    mapa = {"#090E0C": t["fondo"], "#111916": t["tarjeta"],
            "#17221E": mezclar(t["tarjeta"], t["texto"], 0.06), "#1A2622": mezclar(t["tarjeta"], t["texto"], 0.09),
            "#21312B": mezclar(t["fondo"], t["texto"], 0.22), "#14406E": mezclar(t["fondo"], t["acento"], 0.35),
            "#3B82F6": t["acento2"], "#56B4E9": t["acento"], "#5B6B63": mezclar(t["texto2"], t["fondo"], 0.35),
            "#8BA096": t["texto2"], "#F2F6F4": t["texto"]}
    for viejo, nuevo in mapa.items():                          # un solo paso sobre el original: sin sustituciones en cadena
        base = base.replace(viejo, "@@" + viejo[1:] + "@@")
    for viejo, nuevo in mapa.items():
        base = base.replace("@@" + viejo[1:] + "@@", nuevo)
    return base
