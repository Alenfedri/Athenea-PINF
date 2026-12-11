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


def test_clima_interior_cache_y_sin_red(tmp_path, monkeypatch):
    from services import clima as cl
    monkeypatch.delenv("VITABAND_OFFLINE", raising=False)
    ruta = str(tmp_path / "c.json")
    assert cl.clima_para("Cinta / Carrera", 1000.0, ruta=ruta).condicion == "Interior / Climatizado"
    monkeypatch.setattr(cl, "geolocalizar_ip", lambda timeout=3: (36.5, -6.3))
    monkeypatch.setattr(cl, "clima_automatico", lambda lat, lon, timeout=3: cl.Clima(21.0, 55.0, "Despejado", "auto"))
    c = cl.clima_para("Carrera exterior", 1000.0, ruta=ruta)
    assert (c.temp_c, c.origen) == (21.0, "auto")
    monkeypatch.setattr(cl, "clima_automatico", lambda *a, **k: None)          # sin internet: usa la caché
    c2 = cl.clima_para("Carrera exterior", 1500.0, ruta=ruta)
    assert c2.temp_c == 21.0 and c2.origen == "cache"
    assert cl.clima_para("Carrera exterior", 1000.0 + 10 * 3600, ruta=ruta).condicion == "Exterior"


def test_datos_ejemplo_todas_las_curvas():
    from services import datos_ejemplo as de
    p = de.construir_paquete("x@y", 1_800_000_000)
    ms = p["mediciones"]
    for k in ("bpm", "rpm", "temp", "spo2", "actividad"):
        assert all(m.get(k) is not None for m in ms), k
    assert {m["actividad"] for m in ms} == {0, 1, 2}
    assert all(32 <= m["temp"] <= 37 for m in ms)
