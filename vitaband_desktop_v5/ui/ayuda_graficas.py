"""Etiquetas de unidad en los ejes y explicaciones al pasar el ratón (español, didácticas) para gráficas y métricas."""

from __future__ import annotations

GLOSARIO = {
    "lpm": "LPM = latidos por minuto (frecuencia cardíaca). Se mide con el ECG de la banda pectoral: señal eléctrica del corazón. "
           "En reposo suele estar entre 50 y 90; sube con el esfuerzo.",
    "rpm": "RPM = respiraciones por minuto. En reposo, lo habitual son 12–20. Si sube mucho sin esfuerzo, conviene vigilarlo.",
    "zona": "Zona de entrenamiento según tu FC máxima: Z1 muy suave, Z2 base aeróbica, Z3 tempo, Z4 umbral, Z5 máximo esfuerzo. "
            "El rango en LPM se ajusta a tu perfil.",
    "spo2": "SpO2 = saturación de oxígeno en sangre (%). Lo normal es 95–100 %. Por debajo de 92 % consulta a un profesional. "
            "La banda ECG no la mide: solo aparece con el simulador o un sensor óptico compatible.",
    "ppg_ecg": "ECG (banda pectoral) mide la señal eléctrica del corazón: más precisa en esfuerzo. PPG (relojes) mide luz reflejada "
               "en la muñeca: cómoda, pero más sensible al movimiento.",
    "temp": "Temperatura cutánea (°C). Es la de la piel, no la corporal: sube con el esfuerzo y el ambiente.",
    "ratio": "Pulso/respiración: cuántos latidos hay por cada respiración. Entre 3,5 y 5 es habitual en reposo.",
    "trimp": "TRIMP (u.a.) = carga de entrenamiento de la sesión: combina duración e intensidad cardíaca. "
             "Más alto = sesión más exigente.",
    "hrv": "HRV/RMSSD (ms) = variabilidad entre latidos. Más alto suele indicar mejor recuperación; una bajada sostenida "
           "respecto a tu normal sugiere fatiga o estrés.",
    "pmc": "CTL = forma crónica (≈42 días), ATL = fatiga reciente (≈7 días), TSB = CTL − ATL = frescura. "
           "TSB muy negativo = cansado; ligeramente positivo = en forma para competir.",
    "desacop": "Desacoplamiento (%) = cuánto sube tu pulso respecto al ritmo a lo largo de la sesión. "
               "Menos de 5 % indica buena base aeróbica; más de 10 % indica fatiga o base insuficiente.",
    "fc_media": "FC media (LPM) de la sesión: el promedio de latidos por minuto durante la actividad.",
    "kcal": "Energía estimada (kcal) a partir de tu pulso, peso y duración. Es orientativa.",
    "acopl": "Acoplamiento pulso-respiración: la curva verde es la fase de tu respiración (RPM) y la rosa la variación del pulso (LPM). "
             "Si suben y bajan a la vez, tu corazón sigue a la respiración (arritmia sinusal respiratoria, buena señal).",
    "ecg": "Señal eléctrica del corazón (ADC de 12 bits, 0–4095). Cada pico alto es un latido (complejo QRS).",
    "tiempo_s": "Tiempo en segundos (0 = ahora; hacia la izquierda es el pasado).",
    "hora": "Hora del día (hh:mm). Pasa el ratón para ver el valor exacto.",
}


def etiquetar(plot, izquierda: str | None = None, abajo: str | None = None, tip: str | None = None,
              tip_x: str | None = None, tip_y: str | None = None) -> None:
    """Pone unidad/escala en los ejes de un PlotWidget/PlotItem y explicaciones en eje y gráfica."""
    item = plot.getPlotItem() if hasattr(plot, "getPlotItem") else plot
    if izquierda:
        item.setLabel("left", izquierda)
    if abajo:
        item.setLabel("bottom", abajo)
    if tip_y:
        item.getAxis("left").setToolTip(tip_y)
    if tip_x:
        item.getAxis("bottom").setToolTip(tip_x)
    if tip and hasattr(plot, "setToolTip"):
        plot.setToolTip(tip)
