"""Eje X de horas con UNA sola fila de marcas (el DateAxisItem apilaba dos niveles superpuestos)."""

from __future__ import annotations

import math
from datetime import datetime

import pyqtgraph as pg

_PASOS = (1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600, 7200, 10800, 21600, 43200, 86400, 172800, 604800)


class EjeHoras(pg.AxisItem):

    def __init__(self, **kw):
        super().__init__(orientation="bottom", **kw)

    def tickValues(self, minVal, maxVal, size):
        """Nunca lanza: una excepción dentro de paint() cierra la app (en Windows fromtimestamp falla con valores < 0)."""
        try:
            if not (math.isfinite(minVal) and math.isfinite(maxVal)) or minVal < 86400 or maxVal > 4e9:
                return []
            span = maxVal - minVal
            if not span > 0:
                return []
            objetivo = max(2, int(size / 90))                   # ~90 px por etiqueta
            paso = next((p for p in _PASOS if span / p <= objetivo), _PASOS[-1])
            off = datetime.fromtimestamp(minVal).astimezone().utcoffset().total_seconds()   # alinea a hora local
            primero = math.ceil((minVal + off) / paso) * paso - off
            n = min(int(span // paso) + 1, 200)
            return [(paso, [primero + i * paso for i in range(n) if primero + i * paso <= maxVal])]
        except Exception:
            return []

    def tickStrings(self, values, scale, spacing):
        try:
            a, b = self.range
        except Exception:
            return [""] * len(values)
        formato = "%d/%m %H:%M" if (b - a) > 1.5 * 86400 else "%H:%M:%S" if spacing < 60 else "%H:%M"
        out = []
        for v in values:
            try:
                out.append(datetime.fromtimestamp(v).strftime(formato))
            except Exception:
                out.append("")
        return out
