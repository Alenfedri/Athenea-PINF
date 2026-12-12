"""Identidad visual «Verde Pino & Obsidiana» de VitaBand (banda pectoral ECG)."""

from __future__ import annotations

from pathlib import Path

import pyqtgraph as pg

FONDO_OBSIDIANA = "#090E0C"
TARJETA_PINO = "#111916"
TARJETA_ELEVADA = "#17221E"
BORDE_BOSQUE = "#21312B"
VERDE_PINO = "#14406E"
ESMERALDA_ECG = "#3B82F6"
ESMERALDA_BRILLO = "#56B4E9"
ORO_CHAMPAN = "#D4AF37"
CORAL_PULSO = "#E69F00"
TEXTO_MARFIL = "#F2F6F4"
TEXTO_SALVIA = "#8BA096"
COLORES_ZONAS = {"Z1": "#64748B", "Z2": "#56B4E9", "Z3": "#F0E442", "Z4": "#E69F00", "Z5": "#D55E00"}
ALFA_REJILLA = 0.15

RUTA_QSS = Path(__file__).resolve().parents[1] / "styles" / "vitaband_pino.qss"


def configurar_pyqtgraph() -> None:
    pg.setConfigOption("background", TARJETA_PINO)
    pg.setConfigOption("foreground", TEXTO_SALVIA)
    pg.setConfigOption("antialias", True)


def cargar_qss(ruta: Path = RUTA_QSS) -> str:
    return ruta.read_text(encoding="utf-8")


def aplicar_tema_global(app, nombre: str | None = None) -> bool:
    """Configura pyqtgraph y carga la hoja de estilos del tema elegido (el guardado si no se indica).

    Devuelve False (sin excepción) si falta el QSS."""
    from services import configuracion as cfg, temas
    if nombre is None:
        nombre = cfg.cargar()["paleta"]
    t = temas.TEMAS.get(nombre, temas.TEMAS[temas.TEMA_DEFECTO])
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    QApplication.setEffectEnabled(Qt.UIEffect.UI_FadeTooltip, False)    # aparece al instante
    configurar_pyqtgraph()
    pg.setConfigOption("background", t["tarjeta"])
    pg.setConfigOption("foreground", t["texto2"])
    try:
        app.setStyleSheet(temas.construir_qss(cargar_qss(), nombre))
    except OSError:
        return False
    for w in app.allWidgets():                                  # gráficas ya creadas: fondo y ejes del tema
        if isinstance(w, pg.PlotWidget):
            try:
                w.setBackground(t["tarjeta"])
                for eje in ("left", "bottom", "right", "top"):
                    ax = w.getPlotItem().getAxis(eje)
                    ax.setPen(pg.mkPen(t["texto2"]))
                    ax.setTextPen(pg.mkPen(t["texto2"]))
            except Exception:
                pass
    return True
