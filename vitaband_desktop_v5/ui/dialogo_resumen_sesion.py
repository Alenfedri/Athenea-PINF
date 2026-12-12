"""Resumen post-sesión: KPIs de la sesión recién guardada (hereda el tema activo por la hoja de estilos global)."""

from __future__ import annotations

from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


def _f(v, fmt="{:.0f}", suf=""):
    return "—" if v is None else fmt.format(v) + suf


class DialogoResumenSesion(QDialog):
    def __init__(self, r: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sesión guardada")
        self.setMinimumWidth(420)
        self.ver_actividades = False
        capa = QVBoxLayout(self)
        titulo = QLabel(f"<b style='font-size:18px'>✅ {r['disciplina']}</b>" + ("  <i>(demo)</i>" if r.get("demo") else ""))
        capa.addWidget(titulo)
        s = int(r["duracion_s"])
        kpis = [("Duración", f"{s // 3600:d}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"),
                ("LPM medio / máx", f"{_f(r['bpm_medio'])} / {_f(r['bpm_max'])}"),
                ("HRV (RMSSD)", _f(r.get("rmssd"), "{:.0f}", " ms")),
                ("Calorías", _f(r.get("kcal"), "{:.0f}", " kcal")),
                ("TRIMP", _f(r.get("trimp"), "{:.0f}")),
                ("Vueltas", str(len(r.get("vueltas") or [])))]
        grid = QGridLayout()
        for i, (nombre, valor) in enumerate(kpis):
            caja = QVBoxLayout()
            v = QLabel(valor)
            v.setStyleSheet("font-size:22px; font-weight:bold;")
            n = QLabel(nombre)
            n.setStyleSheet("color:#94A3B8;")
            caja.addWidget(v)
            caja.addWidget(n)
            grid.addLayout(caja, i // 3, i % 3)
        capa.addLayout(grid)
        fila = QHBoxLayout()
        self.btn_ver = QPushButton("Ver en Actividades")
        self.btn_listo = QPushButton("Listo")
        self.btn_ver.clicked.connect(self._ver)
        self.btn_listo.clicked.connect(self.accept)
        fila.addStretch()
        fila.addWidget(self.btn_ver)
        fila.addWidget(self.btn_listo)
        capa.addLayout(fila)

    def _ver(self) -> None:
        self.ver_actividades = True
        self.accept()
