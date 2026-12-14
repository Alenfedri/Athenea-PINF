import sqlite3
import xml.etree.ElementTree as ET
from domain.modelos import Actividad, Medicion
from services import calculos_fisiologicos as calc, exportar_tcx as tcx
from services.repositorio_historial import RepositorioHistorial


def test_marcar_vuelta_split_media_max():
    s = calc.SesionDirecto()
    s.actualizar(True, True, 100, 15, 1000.0)
    for t, b in ((1001.0, 120), (1002.0, 140), (1003.0, 160)):
        s.actualizar(True, True, b, 15, t)
    l1 = s.marcar_vuelta(1004.0)
    assert l1["numero"] == 1 and l1["split_s"] == 4.0 and l1["bpm_max"] == 160 and abs(l1["bpm_medio"] - 140) < 1e-6
    s.actualizar(True, True, 150, 15, 1005.0)
    l2 = s.marcar_vuelta(1010.0)
    assert l2["split_s"] == 6.0 and l2["bpm_medio"] == 150 and len(s.laps) == 2


def test_migracion_vueltas_y_guardado(tmp_path):
    r = RepositorioHistorial(str(tmp_path / "h.db"), usuario_id=1)
    r.guardar_vuelta(100, 1, 12.0, 150.0, 170.0)
    fila = r._conn.execute("SELECT split_s, bpm_medio, bpm_max FROM vueltas_sesion").fetchone()
    assert tuple(fila) == (12.0, 150.0, 170.0)


def test_tcx_un_lap_por_vuelta():
    a = Actividad(1, "a1", 0, 100, "carrera")
    ms = [Medicion(i, f"m{i}", t, 100 + t // 10, 15.0, 36.5, 1, "ACTIVIDAD", 1) for i, t in enumerate(range(0, 101, 5))]
    raiz = tcx.construir_tcx(a, ms, [40, 70])
    assert len(raiz.findall(".//{*}Lap")) == 3


def test_datos_ejemplo_todas_las_curvas():
    from services import datos_ejemplo as de
    p = de.construir_paquete("x@y", 1_800_000_000)
    ms = p["mediciones"]
    for k in ("bpm", "rpm", "temp", "spo2", "actividad"):
        assert all(m.get(k) is not None for m in ms), k
    assert {m["actividad"] for m in ms} == {0, 1, 2}
    assert all(32 <= m["temp"] <= 37 for m in ms)


def test_temas_contraste_y_selector(tmp_path, monkeypatch):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from services import temas
    assert list(temas.TEMAS) == ["Oscuro", "Claro", "Cardíaco", "Respiración"]
    for n, t in temas.TEMAS.items():
        for fg in ("texto", "texto2"):
            for bg in ("fondo", "tarjeta"):
                assert temas.contraste(t[fg], t[bg]) >= 4.5, (n, fg, bg)
        assert len({t["ecg"], t["bpm"], t["rpm"]}) == 3
    base = open("styles/vitaband_pino.qss", encoding="utf-8").read()
    q = temas.construir_qss(base, "Claro")
    assert "#FAF5ED" in q and "#090E0C" not in q
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from ui.selector_tema import SelectorTema
    s = SelectorTema("Oscuro"); vistos = []
    s.tema_elegido.connect(vistos.append)
    s.tarjetas["Claro"].clicada.emit("Claro")
    assert vistos == ["Claro"] and s.actual == "Claro"
    assert s.tarjetas["Claro"].lbl_check.isHidden() is False and s.tarjetas["Oscuro"].lbl_check.isHidden()


def test_disciplina_reemplaza_el_nombre(tmp_path):
    from services import repositorio_historial as rh
    from ui.vista_actividades import VistaActividades
    r = RepositorioHistorial(str(tmp_path / "d.db"), usuario_id=1)
    r._conn.execute("INSERT INTO actividades (usuario_id, uid, inicio_ts, fin_ts, tipo) VALUES (1, 'u', 0, 600, 'Carrera')")
    r._conn.commit()
    aid = r._conn.execute("SELECT id FROM actividades").fetchone()[0]
    r.guardar_disciplina(aid, "Pilates")
    assert r._conn.execute("SELECT tipo FROM actividades WHERE id = ?", (aid,)).fetchone()[0] == "Pilates"
    assert r.disciplinas()[aid] == "Pilates"


def test_glosario_terminos_y_tooltips():
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QLabel, QTableWidget
    QApplication.instance() or QApplication([])
    from services import glossary as g
    for k in ("LPM", "ECG", "PPG", "SpO2", "HRV", "RMSSD", "SDNN", "RPM", "TRIMP", "ACWR", "VO2", "UMBRAL",
              "Z1", "Z2", "Z3", "Z4", "Z5", "ACOPLAMIENTO", "TEMP"):
        assert k in g.GLOSSARY
    l = QLabel("TRIMP: 45")
    g.attach_glossary_tooltip(l, "TRIMP")
    assert "TRIMP" in l.toolTip() and "dotted" in l.styleSheet() and l.toolTipDuration() == 10000
    t = QTableWidget(0, 3); t.setHorizontalHeaderLabels(["Fecha", "LPM medio", "RMSSD"])
    assert g.attach_header_tooltips(t) == 2 and "Latidos" in t.horizontalHeaderItem(1).toolTip()
    assert g.clave_para_texto("Z3") == "Z3" and g.clave_para_texto("Zona 2") == "Z2"


def test_racha_diaria_reset_y_widget(tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from datetime import date, timedelta
    from services import constancia as c
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    hoy = date(2026, 12, 10)
    act = lambda d: c.DiaActividad(minutos=30, kcal=200) if hasattr(c, "DiaActividad") else None
    dias = {hoy - timedelta(days=i): act(0) for i in (1, 2, 3)}
    assert c.racha_dias(dias, hoy) == 3                     # hoy sin sesión: cuenta desde ayer
    assert c.racha_dias({hoy - timedelta(days=2): act(0)}, hoy) == 0   # ayer y hoy vacíos: reseteo
    from ui.widget_racha import WidgetRacha
    w = WidgetRacha(); w.mostrar(5)
    assert w.lbl_numero.text() == "5" and w.lbl_texto.text() == "Días de racha" and w.llama.encendida
    w.mostrar(0)
    assert w.lbl_numero.text() == "0" and not w.llama.encendida
