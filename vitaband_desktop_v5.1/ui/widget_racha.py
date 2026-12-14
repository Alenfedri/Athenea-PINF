"""Widget de racha diaria: llama vectorial grande y «N Días de racha». Solo vive en Historial periódico."""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class Llama(QWidget):
    """Llama de ~64x64 px: degradado ámbar→naranja si hay racha, gris apagado si es 0."""

    def __init__(self, encendida: bool = False, parent=None, lado: int = 30):
        super().__init__(parent)
        self.encendida = encendida
        self.setFixedSize(lado, lado)

    def set_encendida(self, v: bool) -> None:
        if v != self.encendida:
            self.encendida = v
            self.update()

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        s = self.width() / 64.0
        p.scale(s, s)
        g = QLinearGradient(QPointF(32, 4), QPointF(32, 62))
        if self.encendida:
            g.setColorAt(0.0, QColor("#FF9500"))
            g.setColorAt(1.0, QColor("#FF5E00"))
        else:
            g.setColorAt(0.0, QColor("#6B7280"))
            g.setColorAt(1.0, QColor("#4B5563"))
        llama = QPainterPath(QPointF(34, 3))                      # contorno exterior
        llama.cubicTo(36, 16, 54, 24, 54, 42)
        llama.cubicTo(54, 54, 44, 62, 32, 62)
        llama.cubicTo(20, 62, 10, 54, 10, 42)
        llama.cubicTo(10, 33, 15, 27, 20, 22)
        llama.cubicTo(21, 28, 24, 31, 27, 32)
        llama.cubicTo(24, 20, 28, 9, 34, 3)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(g))
        p.drawPath(llama)
        nucleo = QPainterPath(QPointF(32, 30))                    # corazón de la llama, más claro
        nucleo.cubicTo(36, 38, 43, 41, 43, 49)
        nucleo.cubicTo(43, 56, 38, 59, 32, 59)
        nucleo.cubicTo(26, 59, 21, 56, 21, 49)
        nucleo.cubicTo(21, 43, 28, 40, 32, 30)
        p.setBrush(QColor("#FFD27A") if self.encendida else QColor("#9CA3AF"))
        p.drawPath(nucleo)


class WidgetRacha(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("widgetRacha")
        self.setFixedWidth(150)                                   # compacto: ~130–160 px
        capa = QVBoxLayout(self)
        capa.setContentsMargins(6, 6, 6, 6)
        capa.setSpacing(0)
        capa.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.llama = Llama(lado=30)
        capa.addWidget(self.llama, 0, Qt.AlignmentFlag.AlignHCenter)
        self.lbl_numero = QLabel("0")
        self.lbl_numero.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_texto = QLabel("Días de racha")
        self.lbl_texto.setAlignment(Qt.AlignmentFlag.AlignCenter)
        capa.addWidget(self.lbl_numero)
        capa.addWidget(self.lbl_texto)
        self.mostrar(0)

    def mostrar(self, dias: int) -> None:
        dias = max(0, int(dias))
        self.dias = dias
        self.llama.set_encendida(dias > 0)
        color = "#FF9500" if dias > 0 else "#6B7280"
        self.lbl_numero.setText(str(dias))
        self.lbl_numero.setStyleSheet(f"font-size:17pt; font-weight:bold; color:{color};")
        self.lbl_texto.setText("Día de racha" if dias == 1 else "Días de racha")
        self.lbl_texto.setStyleSheet("font-size:9pt;")
