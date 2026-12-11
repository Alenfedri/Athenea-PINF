"""Datos de EJEMPLO (sintéticos) para ver todas las gráficas y el contexto del Coach sin banda real.

Genera ~12 semanas de entrenamientos con carga creciente, una semana de descarga, fatiga reciente,
un registro periódico de la última semana, HRV en reposo, ventanas R-R (Poincaré), ECG en forma de
envolvente, RPE y disciplina. Todo es ficticio: no representa a ninguna persona.

Es idempotente: los ``uid`` son deterministas (prefijo ``ejemplo-``), así que cargarlo dos veces
no duplica nada. Se importa con el mismo camino que el móvil (``importar_paquete``).
"""

from __future__ import annotations

import json
import math
import random
import time
from datetime import datetime, timedelta
from typing import Optional

from domain.paquete_sync import parsear_paquete
from services.repositorio_historial import RepositorioHistorial

PREFIJO = "ejemplo"
SEMANAS = 12
_TIPOS = {  # tipo -> (disciplina, FC media esfuerzo suave, FC media esfuerzo duro)
    "carrera": ("Carrera exterior", 138, 164),
    "bicicleta": ("Rodillo/Ciclismo", 125, 150),
    "caminata rápida": ("Caminata", 100, 118),
}


def _plan_actividades(ahora: int, rng: random.Random) -> list[dict]:
    """Calendario de sesiones: 3-4 por semana, rampa de carga y semanas de descarga (5.ª y 10.ª)."""
    hoy = datetime.fromtimestamp(ahora).replace(hour=0, minute=0, second=0, microsecond=0)
    acts = []
    for dia in range(SEMANAS * 7, 0, -1):                       # del pasado hacia ayer
        fecha = hoy - timedelta(days=dia)
        semana = (SEMANAS * 7 - dia) // 7                       # 0 = la más antigua
        descarga = semana in (4, 9)
        if fecha.weekday() == 1:
            tipo, base = "carrera", 32
        elif fecha.weekday() == 3:
            tipo, base = "bicicleta", 40
        elif fecha.weekday() == 5:
            tipo, base = "carrera", 45
        elif fecha.weekday() == 6 and semana % 2 == 0:
            tipo, base = "caminata rápida", 50
        else:
            continue
        minutos = int((base + semana * 1.8) * (0.6 if descarga else 1.0)) + rng.randint(-3, 3)
        duro = (not descarga) and (fecha.weekday() in (1, 5)) and semana >= 5
        if dia in (1, 2):                                       # fatiga reciente: dos sesiones duras seguidas
            tipo, minutos, duro = "carrera", 52 + rng.randint(0, 6), True
        ini = int(fecha.replace(hour=rng.choice((7, 8, 18, 19)), minute=rng.choice((0, 15, 30))).timestamp())
        acts.append({"uid": f"{PREFIJO}-act-{dia}", "inicio": ini, "fin": ini + minutos * 60 + COOLDOWN_S,
                     "tipo": tipo, "duro": duro, "rpe": 8 if duro else rng.choice((4, 5, 6))})
    return acts


COOLDOWN_S = 180          # vuelta a la calma incluida en la sesión (recuperación gradual, sin salto al final)
TAU_BPM_S = 22.0          # constante de tiempo de la FC (retardo fisiológico respecto al esfuerzo)
TAU_SPO2_S = 35.0
FC_REPOSO_EJ = 62.0


def _serie_actividad(act: dict, rng: random.Random) -> list[tuple]:
    """(ts, LPM, RPM, SpO2, temp cutánea °C, nivel de actividad 0/1/2) cada 10 s con calentamiento progresivo, meseta con deriva cardíaca y recuperación gradual.

    Relaciones: la FC sigue al esfuerzo con retardo (1.er orden); RPM = LPM / (4,8 → 4,2) según esfuerzo (relación
    pulso/respiración 4:1–5:1); la SpO2 baja ligeramente con el esfuerzo y se recupera con retardo.
    """
    _, suave, duro = _TIPOS[act["tipo"]]
    objetivo = duro if act["duro"] else suave
    ini, fin = act["inicio"], act["fin"]
    activo_fin = fin - COOLDOWN_S
    dur = max(activo_fin - ini, 1)
    bpm = rpm = None
    spo2 = 98.3
    temp = 33.9                                                      # temperatura cutánea: sube con el esfuerzo y se enfría al sudar
    nivel_act = 0
    ruido = 0.0
    salida = []
    for ts in range(ini, fin, 10):
        t = ts - ini
        if ts < activo_fin:
            rampa = 1 - math.exp(-t / 300.0)                          # calentamiento progresivo (~10 min al 95 %)
            nivel = FC_REPOSO_EJ + 28 + (objetivo - FC_REPOSO_EJ - 28) * rampa + 6.0 * t / dur   # + deriva cardíaca
        else:
            nivel = FC_REPOSO_EJ + 22                                   # vuelta a la calma: la FC cae con su retardo
        tau = TAU_BPM_S if ts < activo_fin else 90.0                    # recuperación más lenta que la subida (HRR realista)
        bpm = nivel if bpm is None else bpm + (nivel - bpm) * (1 - math.exp(-10 / tau))
        ruido = 0.85 * ruido + rng.gauss(0, 0.9)                        # ruido autocorrelado: sin dientes de sierra
        fc = max(55.0, min(190.0, bpm + ruido + 2.0 * math.sin(ts / 55)))
        esfuerzo = min(max((fc - FC_REPOSO_EJ) / (objetivo + 8 - FC_REPOSO_EJ), 0.0), 1.0)
        ratio = 4.8 - 0.6 * esfuerzo
        rpm_obj = fc / ratio + rng.gauss(0, 0.5)
        rpm = rpm_obj if rpm is None else rpm + (rpm_obj - rpm) * (1 - math.exp(-10 / 15.0))
        spo2_obj = 98.4 - 3.4 * esfuerzo ** 1.5 + rng.gauss(0, 0.15)
        spo2 += (spo2_obj - spo2) * (1 - math.exp(-10 / TAU_SPO2_S))
        temp_obj = 33.9 + 1.5 * esfuerzo ** 0.8 - 0.35 * min(t / 1800.0, 1.0) * esfuerzo + rng.gauss(0, 0.04)
        temp += (temp_obj - temp) * (1 - math.exp(-10 / 240.0))
        nivel_act = 2 if esfuerzo >= 0.6 else 1 if esfuerzo >= 0.25 else 0   # reposo / media / intensa según el esfuerzo
        salida.append((ts, round(fc, 1), round(min(max(rpm, 10.0), 55.0), 1), round(min(99.0, max(93.0, spo2)), 1),
                       round(min(max(temp, 32.0), 37.0), 2), nivel_act))
    return salida


def _bloque_ecg(t0: int, t1: int, rng: random.Random) -> dict:
    n = max(1, min(t1 - t0, 3600))                              # el formato admite 1-3600 s por bloque
    return {"ts_inicio": t0, "paso_s": 1,
            "minimos": [int(1250 + rng.gauss(0, 35)) for _ in range(n)],
            "maximos": [int(2050 + rng.gauss(0, 55)) for _ in range(n)]}


def construir_paquete(usuario: str, ahora_ts: Optional[int] = None, semilla: int = 7) -> dict:
    ahora = int(ahora_ts if ahora_ts is not None else time.time())
    rng = random.Random(semilla)
    acts = _plan_actividades(ahora, rng)

    mediciones = []
    for a in acts:
        for ts, fc, rr_, sp, tc, na in _serie_actividad(a, rng):
            mediciones.append({"uid": f"{a['uid']}-{ts}", "ts": ts, "bpm": fc, "rpm": rr_,
                               "temp": tc,
                               "actividad": na, "etiqueta": "ACTIVIDAD", "spo2": sp, "actividad_uid": a["uid"]})
    en_actividad = lambda ts: any(a["inicio"] <= ts <= a["fin"] for a in acts[-12:])
    for ts in range(ahora - 7 * 86400, ahora, 60):             # registro periódico de la última semana
        if en_actividad(ts):
            continue
        h = datetime.fromtimestamp(ts).hour + datetime.fromtimestamp(ts).minute / 60
        fc_p = round(64 + 7 * math.sin(2 * math.pi * (h - 10) / 24) + rng.gauss(0, 1.8), 1)
        mediciones.append({"uid": f"{PREFIJO}-per-{ts}", "ts": ts, "bpm": fc_p,
                           "rpm": round(min(max(fc_p / 4.7 + rng.gauss(0, 0.5), 10), 20), 1),      # relación ~4,7:1
                           "temp": round(min(max(33.6 + 0.7 * math.sin(2 * math.pi * (h - 3) / 24)       # cutánea: más cálida de noche
                                                 + rng.gauss(0, .08), 32.5), 35.0), 2),
                           "actividad": 1 if (8 <= h <= 21 and fc_p > 69 + rng.gauss(0, 2)) else 0,
                           "spo2": round(min(99.0, max(96.0, 97.8 + rng.gauss(0, .4))), 1)})
    mediciones.sort(key=lambda m: m["ts"])
    ecg = [_bloque_ecg(a["inicio"], a["fin"], rng) for a in acts[-3:]] + [_bloque_ecg(ahora - 600, ahora, rng)]
    return {"version": 1, "usuario": usuario, "generado": datetime.fromtimestamp(ahora).strftime("%Y-%m-%dT%H:%M:%S"),
            "actividades": [{k: a[k] for k in ("uid", "inicio", "fin", "tipo")} for a in acts],
            "mediciones": mediciones, "ecg": ecg, "_plan": acts}


def _rr_ventana(fc: float, rmssd_obj: float, rng: random.Random) -> list[float]:
    """60 s de intervalos R-R con arritmia sinusal respiratoria (forma de elipse en Poincaré)."""
    rr, t, out = 60000 / fc, 0.0, []
    while t < 60000:
        v = rr + (rmssd_obj * 0.9) * math.sin(2 * math.pi * t / 4200) + rng.gauss(0, rmssd_obj * 0.35)
        out.append(round(v, 1)); t += v
    return out


def cargar(repo: RepositorioHistorial, ahora_ts: Optional[int] = None, usuario: str = "ejemplo@vitaband.local") -> dict:
    """Importa el conjunto de ejemplo en el historial del usuario de ``repo``. Devuelve un resumen."""
    ahora = int(ahora_ts if ahora_ts is not None else time.time())
    datos = construir_paquete(usuario, ahora)
    plan = datos.pop("_plan")
    ecg_previos = repo.minutos_ecg()
    paquete = parsear_paquete(json.dumps(datos).encode("utf-8"), ahora)
    res = repo.importar_paquete(paquete)

    rng = random.Random(11)
    ids = {a.uid: a.id for a in repo.actividades_rango(ahora - SEMANAS * 8 * 86400, ahora + 86400)}
    for a in plan:                                              # RPE y disciplina de cada sesión
        sid = ids.get(a["uid"])
        if sid is not None:
            repo.guardar_nota_sesion(sid, a["rpe"], "Sesión de ejemplo")
            repo.guardar_disciplina(sid, _TIPOS[a["tipo"]][0])
    if repo.perfil() is None:                                   # no pisa un perfil que ya exista
        repo.guardar_perfil(34, "Hombre", 72.0, 150)

    from domain import hrv                                      # HRV y R-R en reposo (con bajada reciente)
    ts_hrv: list[int] = []
    ts_rr: list[int] = []
    for d in range(30, 0, -1):
        ts = int(datetime.fromtimestamp(ahora - d * 86400).replace(hour=7, minute=30, second=0).timestamp())
        ts_hrv.append(ts)
        rmssd = 52 - (10 if d <= 2 else 0) + rng.gauss(0, 3)
        repo.guardar_hrv(hrv.ResultadoHrv(ts, round(rmssd, 1), round(60 + rng.gauss(0, 1.5), 1), 60))
        if d <= 7:
            for k in range(2):
                repo.guardar_rr(ts + k * 3600, _rr_ventana(61, max(rmssd, 25), rng))
                ts_rr.append(ts + k * 3600)
    for k in range(72):                                         # últimas 24 h, una ventana cada 20 min
        repo.guardar_rr(ahora - 60 * (20 * k + 5), _rr_ventana(64, 38, rng))
        ts_rr.append(ahora - 60 * (20 * k + 5))
    repo.marcar_demo(PREFIJO + "-", ts_hrv, ts_rr, ecg_previos)          # is_demo = 1: se pueden borrar sin tocar lo real
    return {"actividades": res.actividades_nuevas, "mediciones": res.mediciones_nuevas}
