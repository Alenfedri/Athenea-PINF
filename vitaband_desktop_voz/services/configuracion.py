"""Configuración de la app (tema de curvas, dispositivo de medida y ubicación para el clima). JSON junto a los datos."""

from __future__ import annotations

import json
import os
from typing import Any

ARCHIVO = "configuracion_app.json"

PALETAS = {                                   # curvas: ECG, pulso, respiración
    "Verde Pino (por defecto)": {"ecg": "#10B981", "bpm": "#F43F5E", "rpm": "#34D399"},
    "Alto contraste": {"ecg": "#FFFF00", "bpm": "#FF4D4D", "rpm": "#00E5FF"},
    "Apto para daltonismo": {"ecg": "#56B4E9", "bpm": "#E69F00", "rpm": "#009E73"},
}

# Catálogo escalable de dispositivos: añadir una fila basta para ofrecer otro modelo en Configuración
DISPOSITIVOS = (
    {"id": "vitaband-ecg", "nombre": "VitaBand · banda pectoral ECG (BLE)", "tipo": "ECG", "disponible": True},
    {"id": "banda-ecg-generica", "nombre": "Otra banda pectoral ECG (multi-banda, próximamente)", "tipo": "ECG", "disponible": False},
    {"id": "reloj-ppg", "nombre": "Reloj óptico PPG (próximamente)", "tipo": "PPG", "disponible": False},
    {"id": "simulador", "nombre": "Simulador fisiológico (Modo Demo)", "tipo": "SIM", "disponible": True},
)

DEFECTO: dict[str, Any] = {"paleta": "Verde Pino (por defecto)", "dispositivo": "vitaband-ecg",
                           "clima_auto": False, "lat": None, "lon": None}


def cargar(ruta: str = ARCHIVO) -> dict[str, Any]:
    datos = dict(DEFECTO)
    try:
        with open(ruta, encoding="utf-8") as f:
            leidos = json.load(f)
        if isinstance(leidos, dict):
            datos.update({k: v for k, v in leidos.items() if k in DEFECTO})
    except (OSError, ValueError):
        pass
    if datos["paleta"] not in PALETAS:
        datos["paleta"] = DEFECTO["paleta"]
    return datos


def guardar(datos: dict[str, Any], ruta: str = ARCHIVO) -> bool:
    try:
        tmp = ruta + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({k: datos.get(k, DEFECTO[k]) for k in DEFECTO}, f, ensure_ascii=False, indent=1)
        os.replace(tmp, ruta)
        return True
    except OSError:
        return False
