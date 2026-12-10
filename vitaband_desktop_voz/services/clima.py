"""Contexto meteorológico de una sesión (temperatura ambiente, humedad y condición). Manual o automático (opcional)."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from typing import Optional

CONDICIONES = ("Despejado", "Calor", "Lluvia", "Interior / cinta")
DISCIPLINAS_INTERIOR = ("Cinta / Carrera",)


@dataclass(frozen=True)
class Clima:
    temp_c: Optional[float]
    humedad: Optional[float]
    condicion: str
    origen: str = "manual"            # manual | auto | interior

    def texto(self) -> str:
        partes = []
        if self.temp_c is not None:
            partes.append(f"{self.temp_c:.0f} °C")
        if self.humedad is not None:
            partes.append(f"{self.humedad:.0f} % humedad")
        if self.condicion:
            partes.append(self.condicion.lower())
        return " · ".join(partes) if partes else "sin datos"


def condicion_de(temp_c: Optional[float], lluvia_mm: float = 0.0, nubosidad: Optional[float] = None) -> str:
    if lluvia_mm and lluvia_mm > 0.1:
        return "Lluvia"
    if temp_c is not None and temp_c >= 28:
        return "Calor"
    return "Despejado"


def clima_interior(disciplina: Optional[str]) -> Optional[Clima]:
    """Cinta: contexto interior sin consultar nada (temperatura/humedad quedan para anotar a mano)."""
    if disciplina in DISCIPLINAS_INTERIOR:
        return Clima(None, None, "Interior / cinta", "interior")
    return None


def clima_automatico(lat: float, lon: float, timeout: float = 4.0) -> Optional[Clima]:
    """Condiciones actuales de Open-Meteo (sin clave). None si no hay red: nunca lanza."""
    try:
        url = (f"https://api.open-meteo.com/v1/forecast?latitude={lat:.3f}&longitude={lon:.3f}"
               "&current=temperature_2m,relative_humidity_2m,precipitation")
        with urllib.request.urlopen(url, timeout=timeout) as r:                  # noqa: S310 (URL fija https)
            c = json.loads(r.read().decode("utf-8"))["current"]
        t, h, p = float(c["temperature_2m"]), float(c["relative_humidity_2m"]), float(c.get("precipitation") or 0)
        return Clima(round(t, 1), round(h), condicion_de(t, p), "auto")
    except Exception:
        return None
