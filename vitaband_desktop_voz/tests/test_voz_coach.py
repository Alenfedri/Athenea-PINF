import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, ".")
from services.voice_coach import clean_for_speech


def test_limpieza_para_voz():
    t = clean_for_speech('## Hola 😀\n- Tu **LPM** es 60 y tu HRV baja; TSB bajo, TRIMP alto, 300 kcal, 14 RPM.\n'
                         '```py\nx=1\n```\nACTION>{"type": "PLAN_ZONA2"}</ACTION>')
    for malo in ("#", "*", "😀", "ACTION", "x=1", "LPM", "HRV", "TSB", "TRIMP", "kcal", "RPM", "{"):
        assert malo not in t, (malo, t)
    for bueno in ("latidos por minuto", "variabilidad cardíaca", "estado de forma", "carga de entrenamiento",
                  "kilocalorías", "respiraciones por minuto"):
        assert bueno in t
    assert clean_for_speech("<ACTION>{\"type\": \"PLAN_ZONA2\"}</ACTION>") == ""


def test_servicio_invalida_turnos_y_no_congela():
    from PySide6.QtWidgets import QApplication
    from services import voice_coach as vc
    app = QApplication.instance() or QApplication([])
    s = vc.VoiceCoachService()
    llamadas = []
    s._al_listo(s.turno_actual - 1, "/no/existe.mp3")              # turno viejo: ignorado sin error
    s.reproduciendo_cambiado.connect(llamadas.append)
    s.hablar("")                                                   # texto vacío: no arranca nada
    assert not s.reproduciendo
    s.detener()
    s.cerrar()


def test_entrada_voz_vacia_y_error_sin_micro():
    from unittest.mock import patch, MagicMock
    from PySide6.QtWidgets import QApplication
    from services.voice_coach import VoiceInputService
    app = QApplication.instance() or QApplication([])
    s = VoiceInputService()
    textos, errores = [], []
    s.transcription_ready.connect(textos.append)
    s.transcription_error.connect(errores.append)
    s.stop_and_transcribe()                                        # sin audio: "" y sin hilo
    assert textos == [""] and not s.transcribiendo
    with patch.dict("sys.modules", {"sounddevice": MagicMock(InputStream=MagicMock(side_effect=OSError("sin micro")))}):
        assert s.start() is False
    assert errores and "micrófono" in errores[0] and not s.grabando


def test_widget_microfono_envia_transcripcion():
    from PySide6.QtWidgets import QApplication
    from tests.test_coach_streaming_timeout import _widget
    app = QApplication.instance() or QApplication([])
    w = _widget()
    enviados = []
    w.enviar = lambda t, repetir=False: enviados.append(t)
    w._on_transcripcion("  ")
    w._on_transcripcion("cómo está mi HRV")
    assert enviados == ["cómo está mi HRV"] and w.btn_mic.text() == "🎤 Hablar"
    w.close()


def _ctrl():
    from PySide6.QtWidgets import QApplication
    from unittest.mock import MagicMock
    from services import voice_coach as vc
    app = QApplication.instance() or QApplication([])
    voz = vc.VoiceCoachService()
    ent = MagicMock()
    c = vc.LiveChatController(voz, entrada=ent)
    c._entrada = ent
    return app, vc, voz, c, ent


def _bloque(n, amp):
    import numpy as np
    return (np.random.default_rng(1).standard_normal(n).astype("float32") * amp)


def test_live_calibra_detecta_frase_y_antieco():
    app, vc, voz, c, ent = _ctrl()
    c.estado = vc.LISTENING
    for _ in range(5):
        c.alimentar(_bloque(1600, 0.002))                      # 0.5 s de ruido de sala
    assert c.umbral == 0.015 or c.umbral > 0.005
    c.alimentar(_bloque(800, 0.2))                             # golpe de 0.05 s: se ignora
    c.alimentar(_bloque(1600, 0.002))
    assert c.estado == vc.LISTENING and not c._en_frase
    for _ in range(4):
        c.alimentar(_bloque(1600, 0.2))                        # 0.4 s de voz
    assert c._en_frase
    for _ in range(13):
        c.alimentar(_bloque(1600, 0.002))                      # >1.2 s de silencio
    assert c.estado == vc.TRANSCRIBING and ent.transcribir_audio.called
    antes = len(c._frase)
    c.alimentar(_bloque(1600, 0.5))                            # anti-eco: descartado
    assert len(c._frase) == antes and c.estado == vc.TRANSCRIBING


def test_live_turnos_barge_in_y_stop():
    app, vc, voz, c, ent = _ctrl()
    frases = []
    c.frase_lista.connect(frases.append)
    c.estado = vc.TRANSCRIBING
    c._on_texto("")                                            # sin voz: vuelve a escuchar
    assert c.estado == vc.LISTENING
    c.estado = vc.TRANSCRIBING
    c._on_texto("hola coach")
    assert frases == ["hola coach"] and c.estado == vc.THINKING
    c.respuesta_lista(True)
    assert c.estado == vc.SPEAKING
    c.barge_in()
    assert c.estado == vc.LISTENING
    c.estado = vc.SPEAKING
    c._on_voz(False)                                           # fin de locución → reanuda a los 350 ms
    t = __import__("time").time()
    while __import__("time").time() - t < 0.8:
        app.processEvents()
    assert c.estado == vc.LISTENING
    c.stop()
    assert c.estado == vc.IDLE and c._stream is None
