"""Configuración de la app (tema visual y dispositivo de medida). JSON junto a los datos."""

from __future__ import annotations

import json
import os
from typing import Any

ARCHIVO = "configuracion_app.json"

from services.temas import TEMAS, TEMA_DEFECTO, paleta_curvas

PALETAS = {n: paleta_curvas(n) for n in TEMAS}      # tema → colores de las curvas (ECG, pulso, respiración)

# Catálogo escalable de dispositivos: añadir una fila basta para ofrecer otro modelo en Configuración
DISPOSITIVOS = (
    {"id": "vitaband-ecg", "nombre": "VitaBand · banda pectoral ECG (BLE)", "tipo": "ECG", "disponible": True},
    {"id": "banda-ecg-generica", "nombre": "Otra banda pectoral ECG (multi-banda, próximamente)", "tipo": "ECG", "disponible": False},
    {"id": "reloj-ppg", "nombre": "Reloj óptico PPG (próximamente)", "tipo": "PPG", "disponible": False},
    {"id": "simulador", "nombre": "Simulador fisiológico (Modo Demo)", "tipo": "SIM", "disponible": True},
)

DEFECTO: dict[str, Any] = {"paleta": TEMA_DEFECTO, "dispositivo": "vitaband-ecg"}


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
