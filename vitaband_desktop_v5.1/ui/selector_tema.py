"""Selector visual de tema: 4 tarjetas en cuadrícula 2x2 (Oscuro, Claro, Cardíaco, Respiración)."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from services.temas import TEMAS


class TarjetaTema(QFrame):
    clicada = Signal(str)

    def __init__(self, nombre: str, parent=None):
        super().__init__(parent)
        self.nombre, self.t = nombre, TEMAS[nombre]
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(150, 84)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(f"Tema {nombre}")
        capa = QVBoxLayout(self)
        capa.setContentsMargins(14, 12, 14, 12)
        arriba = QHBoxLayout()
        arriba.setSpacing(6)
        self.puntos = []
        for color in (self.t["acento"], self.t["acento2"]):
            p = QLabel()
            p.setFixedSize(16, 16)
            p.setStyleSheet(f"background:{color}; border-radius:8px; border:none;")
            arriba.addWidget(p)
            self.puntos.append(p)
        arriba.addStretch()
        self.lbl_check = QLabel("✓")
        arriba.addWidget(self.lbl_check)
        capa.addLayout(arriba)
        capa.addStretch()
        self.lbl_nombre = QLabel(nombre)
        capa.addWidget(self.lbl_nombre)
        self.marcar(False)

    def marcar(self, activa: bool) -> None:
        t = self.t
        borde = f"2px solid {t['acento']}" if activa else f"1px solid {t['texto2']}"
        self.setStyleSheet(f"TarjetaTema {{ background:{t['fondo']}; border:{borde}; border-radius:12px; }}")
        self.lbl_nombre.setStyleSheet(f"color:{t['texto']}; font-weight:bold; font-size:14px; background:transparent; border:none;")
        self.lbl_check.setStyleSheet(f"color:{t['acento']}; font-weight:bold; font-size:16px; background:transparent; border:none;")
        self.lbl_check.setVisible(activa)

    def mousePressEvent(self, ev):
        self.clicada.emit(self.nombre)

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.clicada.emit(self.nombre)
        else:
            super().keyPressEvent(ev)


class SelectorTema(QWidget):
    tema_elegido = Signal(str)

    def __init__(self, actual: str, parent=None):
        super().__init__(parent)
        capa = QVBoxLayout(self)
        capa.setContentsMargins(0, 0, 0, 0)
        capa.addWidget(QLabel("Tema"))
        grid = QGridLayout()
        grid.setSpacing(10)
        self.tarjetas = {}
        for i, nombre in enumerate(TEMAS):
            t = TarjetaTema(nombre)
            t.clicada.connect(self.elegir)
            grid.addWidget(t, i // 2, i % 2)
            self.tarjetas[nombre] = t
        capa.addLayout(grid)
        self.actual = actual if actual in TEMAS else next(iter(TEMAS))
        self._pintar()

    def _pintar(self) -> None:
        for n, t in self.tarjetas.items():
            t.marcar(n == self.actual)

    def elegir(self, nombre: str) -> None:
        if nombre not in TEMAS or nombre == self.actual:
            return
        self.actual = nombre
        self._pintar()
        self.tema_elegido.emit(nombre)
