"""«Registros VitaBand»: borrar datos demo y gestionar/limpiar registros reales (siempre con confirmación)."""

from __future__ import annotations

from datetime import datetime, timedelta

from PySide6.QtWidgets import (QAbstractItemView, QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QSpinBox,
                               QTableWidget, QTableWidgetItem, QVBoxLayout)

from ui import animations


def borrar_datos_demo(parent, vm) -> bool:
    c = vm.contar_demo()
    if not c or not any(c.values()):
        animations.show_toast(parent, "No hay datos de ejemplo que borrar", "ℹ")
        return False
    r = QMessageBox.question(
        parent, "Borrar datos demo",
        f"Se eliminarán SOLO los datos de ejemplo: {c['actividades']} sesiones y {c['mediciones']} mediciones "
        f"(más su HRV, R-R y ECG).\n\nTus entrenamientos reales no se tocarán. ¿Continuar?",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
    if r != QMessageBox.StandardButton.Yes:
        return False
    vm.borrar_demo()
    animations.show_toast(parent, "Datos demo eliminados", "🗑")
    return True


class DialogoRegistrosReales(QDialog):
    def __init__(self, parent, vm):
        super().__init__(parent)
        self.vm = vm
        self.setWindowTitle("Gestionar / Limpiar registros reales")
        self.setMinimumSize(560, 420)
        capa = QVBoxLayout(self)
        capa.addWidget(QLabel("Sesiones reales guardadas (los datos de ejemplo no aparecen aquí). "
                              "Selecciona las que quieras eliminar."))
        self.tabla = QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["Fecha", "Duración (min)", "Tipo"])
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.horizontalHeader().setStretchLastSection(True)
        capa.addWidget(self.tabla, 1)
        self.btn_borrar_sel = QPushButton("Eliminar sesiones seleccionadas…")
        self.btn_borrar_sel.clicked.connect(self._borrar_seleccion)
        capa.addWidget(self.btn_borrar_sel)
        fila = QHBoxLayout()
        fila.addWidget(QLabel("Borrar mediciones periódicas reales de hace más de"))
        self.spin_dias = QSpinBox(); self.spin_dias.setRange(7, 3650); self.spin_dias.setValue(180); self.spin_dias.setSuffix(" días")
        self.btn_antiguas = QPushButton("Borrar antiguas…")
        self.btn_antiguas.clicked.connect(self._borrar_antiguas)
        fila.addWidget(self.spin_dias); fila.addWidget(self.btn_antiguas); fila.addStretch()
        capa.addLayout(fila)
        self._cargar()

    def _cargar(self) -> None:
        self._acts = self.vm.actividades_reales()
        self.tabla.setRowCount(len(self._acts))
        for i, a in enumerate(self._acts):
            for j, txt in enumerate((datetime.fromtimestamp(a.inicio_ts).strftime("%d/%m/%Y %H:%M"),
                                     f"{a.duracion_s / 60:.0f}", str(getattr(a, "tipo", "") or ""))):
                self.tabla.setItem(i, j, QTableWidgetItem(txt))
        self.btn_borrar_sel.setEnabled(bool(self._acts))

    def _borrar_seleccion(self) -> None:
        filas = sorted({i.row() for i in self.tabla.selectedIndexes()})
        if not filas:
            animations.show_toast(self, "Selecciona alguna sesión", "ℹ")
            return
        r = QMessageBox.warning(self, "Eliminar sesiones reales",
                                f"Vas a eliminar {len(filas)} sesión(es) REAL(ES) y sus datos. No se puede deshacer.\n¿Continuar?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if r != QMessageBox.StandardButton.Yes:
            return
        for i in filas:
            self.vm.borrar_actividad(self._acts[i].id)
        self._cargar()
        animations.show_toast(self, f"{len(filas)} sesión(es) eliminada(s)", "🗑")

    def _borrar_antiguas(self) -> None:
        dias = self.spin_dias.value()
        corte = int((datetime.now() - timedelta(days=dias)).timestamp())
        r = QMessageBox.warning(self, "Borrar registros antiguos",
                                f"Se borrarán las mediciones periódicas reales de hace más de {dias} días. "
                                "Las sesiones y los datos de ejemplo no se tocan. No se puede deshacer.\n¿Continuar?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if r == QMessageBox.StandardButton.Yes:
            n = self.vm.borrar_periodicas_reales_antes(corte)
            animations.show_toast(self, f"{n} medición(es) eliminada(s)", "🗑")


def gestionar_registros_reales(parent, vm) -> None:
    DialogoRegistrosReales(parent, vm).exec()
