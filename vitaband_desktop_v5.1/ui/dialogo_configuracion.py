"""Configuración: tema visual (4 tarjetas) y dispositivo de medida (multi-banda) automático."""

from __future__ import annotations

from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QGroupBox,
                               QLabel, QVBoxLayout)

from services import configuracion as cfg


class DialogoConfiguracion(QDialog):
    def __init__(self, parent, chk_demo, combo_escenario, btn_ejemplo, on_cambio):
        super().__init__(parent)
        self.setWindowTitle("Configuración")
        self.setMinimumWidth(460)
        self._on_cambio = on_cambio
        self._chk_demo = chk_demo
        self.datos = cfg.cargar()
        capa = QVBoxLayout(self)

        from ui.selector_tema import SelectorTema
        self.selector_tema = SelectorTema(self.datos["paleta"])
        self.selector_tema.tema_elegido.connect(lambda t: self._set("paleta", t))
        capa.addWidget(self.selector_tema)

        g2 = QGroupBox("Dispositivo de medida")
        f2 = QFormLayout(g2)
        self.combo_dispositivo = QComboBox()
        for d in cfg.DISPOSITIVOS:
            self.combo_dispositivo.addItem(d["nombre"], d["id"])
            if not d["disponible"]:
                self.combo_dispositivo.model().item(self.combo_dispositivo.count() - 1).setEnabled(False)
        self._sincronizar_dispositivo()
        self.combo_dispositivo.setToolTip("Banda pectoral ECG (mide la señal eléctrica), reloj óptico PPG (luz en la muñeca) o simulador. "
                                          "La arquitectura admite más bandas en el futuro.")
        self.combo_dispositivo.currentIndexChanged.connect(self._cambio_dispositivo)
        chk_demo.toggled.connect(lambda _=False: self._sincronizar_dispositivo())
        f2.addRow("Dispositivo", self.combo_dispositivo)
        for w in (chk_demo, combo_escenario):
            w.setParent(g2)
        f2.addRow(chk_demo)
        f2.addRow("Escenario del simulador", combo_escenario)
        btn_ejemplo.setParent(g2)
        f2.addRow(btn_ejemplo)
        capa.addWidget(g2)

        capa.addWidget(QLabel("Los cambios se guardan automáticamente."))
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        botones.rejected.connect(self.close)
        capa.addWidget(botones)

    def _sincronizar_dispositivo(self) -> None:
        """El selector refleja la realidad: «Simulador» solo si el Modo Demo está activo."""
        ident = "simulador" if self._chk_demo.isChecked() else (
            self.datos["dispositivo"] if self.datos["dispositivo"] != "simulador" else "vitaband-ecg")
        self.combo_dispositivo.blockSignals(True)
        self.combo_dispositivo.setCurrentIndex(max(self.combo_dispositivo.findData(ident), 0))
        self.combo_dispositivo.blockSignals(False)

    def _set(self, clave, valor) -> None:
        self.datos[clave] = valor
        cfg.guardar(self.datos)
        self._on_cambio(self.datos)

    def _cambio_dispositivo(self) -> None:
        ident = self.combo_dispositivo.currentData()
        self._set("dispositivo", ident)
        if ident == "simulador" and not self._chk_demo.isChecked():
            self._chk_demo.setChecked(True)
        elif ident != "simulador" and self._chk_demo.isChecked():
            self._chk_demo.setChecked(False)
