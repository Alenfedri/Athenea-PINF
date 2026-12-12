"""Glosario central de VitaBand: explicaciones emergentes (estilo glosario) de métricas y términos técnicos."""

from __future__ import annotations

import re
from typing import Optional

# clave → (título, qué es, qué indica en el entrenamiento)
GLOSSARY: dict[str, tuple[str, str, str]] = {
    "LPM": ("LPM · Latidos por minuto", "Tu frecuencia cardíaca: cuántas veces late el corazón en un minuto.",
            "Sube con la intensidad: te dice cuánto esfuerzo hace tu cuerpo ahora mismo."),
    "ECG": ("ECG · Electrocardiograma", "Señal eléctrica del corazón captada por la banda pectoral; cada pico alto es un latido.",
            "Es la medida más precisa del pulso durante el esfuerzo."),
    "PPG": ("PPG · Fotopletismografía", "Medida óptica del pulso con luz sobre la piel (relojes de muñeca).",
            "Cómoda, pero más sensible al movimiento que el ECG de la banda."),
    "SpO2": ("SpO₂ · Oxígeno en sangre", "Porcentaje de hemoglobina cargada de oxígeno. Lo normal es 95–100 %.",
             "Una bajada marcada en esfuerzo puede indicar mala adaptación a la altura o problemas respiratorios. La banda ECG no la mide."),
    "HRV": ("HRV · Variabilidad cardíaca", "Pequeñas diferencias de tiempo entre un latido y el siguiente.",
            "Más variabilidad en reposo suele indicar mejor recuperación; una bajada sostenida sugiere fatiga o estrés."),
    "RMSSD": ("RMSSD (ms)", "Medida de la HRV basada en cambios latido a latido; refleja el tono del sistema parasimpático.",
              "Es el mejor indicador diario de recuperación: compáralo con tu propia media."),
    "SDNN": ("SDNN (ms)", "Desviación típica de todos los intervalos entre latidos; mide la variabilidad global.",
             "Valores altos indican un sistema autónomo flexible y buena condición."),
    "RPM": ("RPM · Frecuencia respiratoria", "Respiraciones por minuto. En reposo, lo habitual son 12–20.",
            "Con el esfuerzo sube; un aumento sin esfuerzo puede indicar estrés, fiebre o fatiga."),
    "TRIMP": ("TRIMP · Carga interna", "Puntuación que combina duración e intensidad cardíaca de una sesión.",
              "Más alto = sesión más exigente. Sumarlo por semana te ayuda a dosificar la carga."),
    "ACWR": ("ACWR · Ratio carga aguda/crónica", "Compara la carga de los últimos 7 días con la media de las últimas 4 semanas.",
             "Entre 0,8 y 1,3 es la zona segura; por encima de 1,5 aumenta el riesgo de lesión o sobreentrenamiento."),
    "VO2": ("VO₂ máx", "Máximo de oxígeno que tu cuerpo puede usar por minuto (ml/kg/min).",
            "Es la medida clásica de capacidad aeróbica: más alto = más resistencia potencial."),
    "UMBRAL": ("Umbral anaeróbico", "Intensidad a partir de la cual el lactato se acumula más rápido de lo que se elimina.",
               "Entrenar justo por debajo lo eleva; por encima solo se aguanta poco tiempo."),
    "Z1": ("Zona Z1 · Recuperación", "Esfuerzo muy suave (≈ 50–60 % de tu FC máx.).", "Calentar, enfriar y recuperar sin fatiga."),
    "Z2": ("Zona Z2 · Base aeróbica", "Esfuerzo cómodo en el que aún puedes hablar (≈ 60–70 %).",
           "Construye resistencia y eficiencia al quemar grasa; es la base de casi cualquier plan."),
    "Z3": ("Zona Z3 · Tempo", "Esfuerzo moderado-duro y sostenible (≈ 70–80 %).", "Mejora el ritmo de carrera continuo; cansa más de lo que parece."),
    "Z4": ("Zona Z4 · Umbral", "Esfuerzo duro cercano a tu umbral anaeróbico (≈ 80–90 %).", "Sube el umbral; úsala en series y bloques cortos."),
    "Z5": ("Zona Z5 · Máximo", "Esfuerzo casi máximo (> 90 %).", "Potencia y velocidad en intervalos muy cortos; exige mucha recuperación."),
    "ACOPLAMIENTO": ("Acoplamiento cardiorrespiratorio", "Relación entre tu respiración y las variaciones del pulso.",
                     "Si suben y bajan a la vez hay arritmia sinusal respiratoria, señal de buena regulación del corazón."),
    "TEMP": ("Temperatura cutánea", "Temperatura de la piel (°C), no la corporal.",
             "Sube con el esfuerzo y el ambiente; ayuda a valorar sudoración y calor."),
}

# patrón de texto → clave (el primero que encaja gana)
_PATRONES = [
    (r"acoplamiento|cardiorrespiratorio", "ACOPLAMIENTO"), (r"\bACWR\b", "ACWR"), (r"VO[₂2]\s*m[aá]x|\bVO[₂2]\b", "VO2"),
    (r"umbral", "UMBRAL"), (r"\bRMSSD\b", "RMSSD"), (r"\bSDNN\b", "SDNN"), (r"\bHRV\b", "HRV"), (r"\bTRIMP\b", "TRIMP"),
    (r"SpO[₂2]", "SpO2"), (r"\bPPG\b", "PPG"), (r"\bECG\b", "ECG"), (r"\bRPM\b", "RPM"), (r"\bLPM\b", "LPM"),
    (r"temperatura|\btemp\b", "TEMP"),
]


def clave_para_texto(texto: str) -> Optional[str]:
    t = re.sub(r"<[^>]+>", "", texto or "")
    m = re.search(r"\bZ([1-5])\b|Zona\s*([1-5])\b", t)
    if m and len(t) < 40:
        return "Z" + (m.group(1) or m.group(2))
    for pat, k in _PATRONES:
        if re.search(pat, t, re.IGNORECASE if k in ("ACOPLAMIENTO", "UMBRAL", "TEMP") else 0):
            return k
    return None


def tooltip_html(term_key: str, color: str = "#22D3EE") -> str:
    titulo, que, indica = GLOSSARY[term_key]
    return (f"<div style='max-width:320px'><b style='color:{color}; font-size:13px'>{titulo}</b><br>{que}<br>"
            f"<i>En tu entrenamiento:</i> {indica}</div>")


def attach_glossary_tooltip(widget, term_key: str, subrayado: bool = True) -> None:
    """Asigna el tooltip del glosario (10 s) y, en etiquetas, un subrayado punteado discreto como pista visual."""
    if term_key not in GLOSSARY:
        return
    widget.setToolTip(tooltip_html(term_key))
    try:
        widget.setToolTipDuration(10000)
    except Exception:
        pass
    if subrayado and widget.metaObject().className() == "QLabel" and "dotted" not in widget.styleSheet():
        widget.setStyleSheet(widget.styleSheet() + " border-bottom: 1px dotted #94A3B8;")


def attach_header_tooltips(tabla) -> int:
    """Pone tooltip del glosario en las cabeceras técnicas de una QTableWidget (ToolTipRole)."""
    from PySide6.QtCore import Qt
    n = 0
    for c in range(tabla.columnCount()):
        it = tabla.horizontalHeaderItem(c)
        k = clave_para_texto(it.text()) if it is not None else None
        if k:
            it.setData(Qt.ItemDataRole.ToolTipRole, tooltip_html(k))
            n += 1
    return n


def aplicar_glosario(raiz) -> int:
    """Recorre una ventana: etiquetas y cabeceras de tabla con términos técnicos reciben su tooltip."""
    from PySide6.QtWidgets import QLabel, QTableWidget
    n = 0
    for tabla in raiz.findChildren(QTableWidget):
        n += attach_header_tooltips(tabla)
    for lbl in raiz.findChildren(QLabel):
        if lbl.toolTip() and "max-width:320px" in lbl.toolTip():
            continue
        k = clave_para_texto(lbl.text()) if len(lbl.text()) < 80 else None
        if k:
            attach_glossary_tooltip(lbl, k)
            n += 1
    return n
