"""Contexto meteorológico de una sesión (temperatura ambiente, humedad y condición). Manual o automático (opcional)."""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Optional

CONDICIONES = ("Despejado", "Calor", "Lluvia", "Interior / cinta", "Interior / Climatizado", "Exterior")
DISCIPLINAS_INTERIOR = ("Cinta / Carrera", "Fuerza", "Rodillo/Ciclismo")
TIMEOUT_S = 3.0
CACHE = "clima_cache.json"
CACHE_VALIDEZ_S = 6 * 3600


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
        return Clima(None, None, "Interior / Climatizado", "interior")
    return None


def clima_automatico(lat: float, lon: float, timeout: float = TIMEOUT_S) -> Optional[Clima]:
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


def _leer_cache(ruta: str = CACHE) -> dict:
    try:
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _guardar_cache(d: dict, ruta: str = CACHE) -> None:
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(d, f)
    except OSError:
        pass


def geolocalizar_ip(timeout: float = TIMEOUT_S) -> Optional[tuple[float, float]]:
    """Ubicación aproximada por IP (sin clave). None si no hay red; nunca lanza."""
    for url, kl, kn in (("https://ipapi.co/json/", "latitude", "longitude"), ("https://ipwho.is/", "latitude", "longitude")):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:              # noqa: S310 (URL fija https)
                d = json.loads(r.read().decode("utf-8"))
            return float(d[kl]), float(d[kn])
        except Exception:
            continue
    return None


def clima_desde_cache(ahora: float, ruta: str = CACHE) -> Optional[Clima]:
    c = _leer_cache(ruta).get("clima")
    try:
        if c and ahora - float(c["ts"]) <= CACHE_VALIDEZ_S:
            return Clima(c["temp_c"], c["humedad"], c["condicion"], "cache")
    except (KeyError, TypeError, ValueError):
        pass
    return None


def clima_respaldo(disciplina: Optional[str], ahora: float, ruta: str = CACHE) -> Clima:
    """Sin red: interior por disciplina, o el último clima en caché, o solo «Exterior» (sin inventar cifras)."""
    return clima_interior(disciplina) or clima_desde_cache(ahora, ruta) or Clima(None, None, "Exterior", "auto")


def clima_para(disciplina: Optional[str], ahora: float, lat: Optional[float] = None, lon: Optional[float] = None,
               auto: bool = True, timeout: float = TIMEOUT_S, ruta: str = CACHE) -> Clima:
    """Clima de la sesión sin intervención: interior → etiqueta; si no, Open-Meteo (ubicación configurada, caché o IP)."""
    interior = clima_interior(disciplina)
    if interior is not None or not auto or os.environ.get("VITABAND_OFFLINE"):
        return interior or clima_respaldo(disciplina, ahora, ruta)
    cache = _leer_cache(ruta)
    if lat is None or lon is None:
        pos = cache.get("pos")
        if not pos:
            g = geolocalizar_ip(timeout)
            pos = list(g) if g else None
        lat, lon = (pos if pos else (None, None))
    if lat is not None and lon is not None:
        c = clima_automatico(lat, lon, timeout)
        if c is not None:
            _guardar_cache({"pos": [lat, lon], "clima": {"ts": ahora, "temp_c": c.temp_c, "humedad": c.humedad,
                                                       "condicion": c.condicion}}, ruta)
            return c
    return clima_respaldo(disciplina, ahora, ruta)


try:
    from PySide6.QtCore import QThread, Signal

    class ClimaTask(QThread):
        """Obtiene el clima en segundo plano (timeout de 3 s por petición); emite ``listo(Clima)``."""
        listo = Signal(object)

        def __init__(self, disciplina, ahora, lat=None, lon=None, auto=True, parent=None):
            super().__init__(parent)
            self._args = (disciplina, ahora, lat, lon, auto)

        def run(self) -> None:
            try:
                self.listo.emit(clima_para(*self._args))
            except Exception:
                self.listo.emit(clima_respaldo(self._args[0], self._args[1]))
except ImportError:           # pragma: no cover - sin Qt solo quedan las funciones puras
    ClimaTask = None
