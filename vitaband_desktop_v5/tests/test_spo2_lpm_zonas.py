import os, sqlite3, sys, tempfile
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, ".")
from domain import analisis
from domain.zonas_actividad import rango_zona_texto
from services.repositorio_historial import RepositorioHistorial
from services.simulador_demo import ESCENARIOS, GeneradorDemo


def test_rango_zona_en_lpm():
    assert rango_zona_texto(0, 190) == "Z1 · ≤ 114 LPM"
    assert rango_zona_texto(1, 190) == "Z2 · 114–133 LPM"
    assert rango_zona_texto(4, 190) == "Z5 · ≥ 171 LPM"


def test_simulador_spo2_en_rangos():
    for nombre, (lo, hi) in (("Reposo", (96, 99)), ("Esfuerzo Z3", (93, 98))):
        g = GeneradorDemo(nombre)
        v = [(g.siguiente(), g.spo2)[1] for _ in range(4000)]
        assert lo <= min(v) and max(v) <= hi, (nombre, min(v), max(v))


def test_migracion_y_guardado_spo2():
    p = os.path.join(tempfile.mkdtemp(), "v.db")
    c = sqlite3.connect(p)
    c.executescript("CREATE TABLE mediciones(id INTEGER PRIMARY KEY AUTOINCREMENT,usuario_id INTEGER NOT NULL,"
                    "uid TEXT NOT NULL,ts INTEGER NOT NULL,bpm REAL NOT NULL,rpm REAL,temp_c REAL,"
                    "etiqueta TEXT NOT NULL DEFAULT 'PERIODICO',actividad_id INTEGER,nivel_actividad INTEGER,"
                    "UNIQUE(usuario_id,uid));")
    c.close()
    r = RepositorioHistorial(p, usuario_id=1)
    r.guardar_medicion(60, spo2=97.0)
    r.guardar_medicion(61)
    ms = r.mediciones_rango(0, 2 ** 31) if hasattr(r, "mediciones_rango") else None
    assert ms is not None
    assert [m.spo2 for m in ms] == [97.0, None]
    assert analisis.pares_de(ms, "spo2")[0][1] == 97.0 and "spo2" in analisis.VARIABLES


def test_acoplamiento_fase_respiratoria_y_pulso_correlacionados():
    import math
    import numpy as np
    from services.funciones_en_vivo import AcoplamientoPulsoResp
    a = AcoplamientoPulsoResp()
    rpm = 12.0
    for i in range(400):
        t = i * 0.1
        a.agregar(t, 70 + 5 * math.sin(2 * math.pi * rpm / 60 * t + 0.7), rpm)
    t, resp, bpm = a.ondas()
    assert len(t) > 100
    r = float(np.corrcoef(resp, bpm)[0, 1])
    assert r > 0.95, r                      # en fase (no invertida ni intercambiada)
    assert max(abs(x) for x in bpm) < 6 and a.resultado().indice > 80


def test_disciplinas_clima_y_configuracion():
    from services import clima, configuracion as cfg, disciplinas as d
    assert "Cinta / Carrera" in d.DISCIPLINAS and "Carrera exterior" in d.DISCIPLINAS
    assert d.normalizar_disciplina("carrera") == "Carrera exterior"
    assert clima.clima_interior("Cinta / Carrera").condicion == "Interior / Climatizado"
    assert clima.clima_interior("Carrera exterior") is None
    assert "28 °C" in clima.Clima(28, 60, "Calor").texto()
    p = os.path.join(tempfile.mkdtemp(), "c.json")
    assert cfg.guardar({"paleta": "Alto contraste", "lat": 1.5}, p) and cfg.cargar(p)["paleta"] == "Alto contraste"
    r = RepositorioHistorial(os.path.join(tempfile.mkdtemp(), "w.db"), usuario_id=1)
    r.guardar_clima(1, 24.0, 55, "Despejado")
    assert r.clima(1).texto().startswith("24 °C")
    r.guardar_clima(1, None, None, "")
    assert r.clima(1) is None


def test_datos_ejemplo_fisiologicos_y_borrado_demo():
    import random, statistics, time
    from services import datos_ejemplo as de, metricas_avanzadas as ma
    ahora = int(time.time())
    r = RepositorioHistorial(os.path.join(tempfile.mkdtemp(), "d.db"), usuario_id=1)
    r.guardar_medicion(71, uid="real-1")
    de.cargar(r, ahora)
    for a in r.actividades_rango(0, 2 ** 31):
        ms = r.mediciones_de_actividad(a.id)
        b = [m.bpm for m in ms]
        assert max(abs(b[i + 1] - b[i]) for i in range(len(b) - 1)) <= 14            # sin saltos bruscos
        assert b[len(b) // 2] > b[0] + 5 and b[-1] < max(b) - 10                    # calentamiento y recuperación
        ratios = [m.bpm / m.rpm for m in ms]
        assert 3.7 <= min(ratios) and max(ratios) <= 5.4 and 4.0 <= statistics.fmean(ratios) <= 5.0
        assert all(93 <= m.spo2 <= 99 for m in ms)
    antes = r.contar_demo()
    assert antes["actividades"] > 0 and antes["ecg"] > 0
    r.borrar_demo()
    assert r.contar_demo() == {k: 0 for k in antes}
    assert len(r.actividades_rango(0, 2 ** 31)) == 0
    assert r._conn.execute("SELECT COUNT(*) FROM mediciones").fetchone()[0] == 1         # la real sigue ahí


def test_migracion_is_demo_en_bd_antigua():
    p = os.path.join(tempfile.mkdtemp(), "v.db")
    c = sqlite3.connect(p)
    c.executescript("CREATE TABLE mediciones(id INTEGER PRIMARY KEY AUTOINCREMENT,usuario_id INTEGER NOT NULL,"
                    "uid TEXT NOT NULL,ts INTEGER NOT NULL,bpm REAL NOT NULL,rpm REAL,temp_c REAL,"
                    "etiqueta TEXT NOT NULL DEFAULT 'PERIODICO',actividad_id INTEGER,nivel_actividad INTEGER,"
                    "UNIQUE(usuario_id,uid));")
    c.close()
    r = RepositorioHistorial(p, usuario_id=1)
    for t in ("mediciones", "actividades", "ecg_bloques", "hrv_reposo", "rr_ventanas"):
        assert "is_demo" in [f[1] for f in r._conn.execute(f"PRAGMA table_info({t})")]
