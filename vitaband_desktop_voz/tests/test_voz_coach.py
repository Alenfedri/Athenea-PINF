import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, ".")
from services.voice_coach import clean_for_speech


def test_limpieza_para_voz():
    t = clean_for_speech('## Hola 😀\n- Tu **BPM** es 60 y tu HRV baja; TSB bajo, TRIMP alto, 300 kcal, 14 RPM.\n'
                         '```py\nx=1\n```\nACTION>{"type": "PLAN_ZONA2"}</ACTION>')
    for malo in ("#", "*", "😀", "ACTION", "x=1", "BPM", "HRV", "TSB", "TRIMP", "kcal", "RPM", "{"):
        assert malo not in t, (malo, t)
    for bueno in ("pulsaciones por minuto", "variabilidad cardíaca", "estado de forma", "carga de entrenamiento",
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
