"""Voz automática del Coach IA: edge-tts (voz neuronal) con respaldo offline de Windows (System.Speech).

La síntesis corre en un QThread; la reproducción (QMediaPlayer) en el hilo principal. Cada respuesta nueva o
``detener()`` invalida el turno anterior, así que nunca suenan dos voces a la vez.
"""

from __future__ import annotations

import asyncio
import os
import re
import subprocess
import sys
import tempfile
import uuid
from typing import Optional

from collections import deque

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot

try:                                                       # PySide6-Addons; si falta, solo habrá respaldo del sistema
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
    from PySide6.QtCore import QUrl
except ImportError:                                        # pragma: no cover
    QAudioOutput = QMediaPlayer = QUrl = None

VOCES = {"Elvira": "es-ES-ElviraNeural", "Álvaro": "es-ES-AlvaroNeural"}
VOZ_DEFECTO = VOCES["Elvira"]
RITMO = "+2%"
MAX_CARACTERES = 1500

_SIGLAS = (
    (r"\bBPM\b", "latidos por minuto"), (r"\bLPM\b", "latidos por minuto"), (r"\bRPM\b", "respiraciones por minuto"),
    (r"\bHRV\b", "variabilidad cardíaca"), (r"\bTSB\b", "estado de forma"),
    (r"\bTRIMP\b", "carga de entrenamiento"), (r"\bkcal\b", "kilocalorías"),
)
_RE_EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]+")


def clean_for_speech(texto: str) -> str:
    """Texto limpio y pronunciable: sin etiquetas de acción, código, Markdown ni emojis; siglas en español hablado."""
    t = texto or ""
    t = re.sub(r"<?ACTION>.*?<?/ACTION>?", " ", t, flags=re.S | re.I)
    t = re.sub(r"<?ACTION>\s*\{[^{}]*\}", " ", t, flags=re.I)
    t = re.sub(r"\[ACCION:[A-Z0-9_]+\]", " ", t)
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"^\s*(?:[-*•·▪◦]|\d+[.)])\s+", "", t, flags=re.M)      # viñetas y numeración
    t = re.sub(r"^\s*#{1,6}\s*", "", t, flags=re.M)
    t = t.replace("*", "").replace("#", "").replace("_", " ")
    t = _RE_EMOJI.sub(" ", t)
    for patron, hablado in _SIGLAS:
        t = re.sub(patron, hablado, t, flags=re.I if patron.endswith(r"kcal\b") else 0)
    t = re.sub(r"\s*\n+\s*", ". ", t)
    t = re.sub(r"\.\s*\.", ".", t)
    t = re.sub(r"[ \t]+", " ", t).strip(" .") 
    return (t + ".") if t else ""


class _SintesisWorker(QObject):
    listo = Signal(int, str)            # (turno, ruta mp3)
    respaldo = Signal(int)              # (turno) se habló con el sistema
    fallo = Signal(int, str)
    terminado = Signal()

    def __init__(self, turno: int, texto: str, voz: str, ruta: str, servicio):
        super().__init__()
        self.turno, self.texto, self.voz, self.ruta, self._svc = turno, texto, voz, ruta, servicio

    @Slot()
    def run(self) -> None:
        try:
            try:
                import edge_tts
                asyncio.run(edge_tts.Communicate(self.texto, self.voz, rate=RITMO).save(self.ruta))
                if os.path.getsize(self.ruta) == 0:
                    raise RuntimeError("audio vacío")
                self.listo.emit(self.turno, self.ruta)
            except Exception as err:                     # sin red, edge-tts ausente, etc. → voz del sistema
                self._quitar(self.ruta)
                if not self._hablar_sistema():
                    self.fallo.emit(self.turno, str(err))
        finally:
            self.terminado.emit()

    @staticmethod
    def _quitar(ruta: str) -> None:
        try:
            os.remove(ruta)
        except OSError:
            pass

    def _hablar_sistema(self) -> bool:
        if sys.platform != "win32" or self._svc.turno_actual != self.turno:
            return False
        script = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                  "$s.Speak($env:VB_TEXTO_VOZ)")
        try:
            proc = subprocess.Popen(["powershell", "-NoProfile", "-Command", script],
                                    env={**os.environ, "VB_TEXTO_VOZ": self.texto},
                                    creationflags=0x08000000, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            return False
        self._svc._proc = proc
        self.respaldo.emit(self.turno)
        proc.wait()
        return True


class VoiceCoachService(QObject):
    reproduciendo_cambiado = Signal(bool)
    error = Signal(str)

    def __init__(self, parent=None, voz: str = VOZ_DEFECTO):
        super().__init__(parent)
        self.voz = voz
        self.turno_actual = 0
        self._reproduciendo = False
        self._ruta: Optional[str] = None
        self._proc: Optional[subprocess.Popen] = None
        self._hilos: list[tuple[QThread, _SintesisWorker]] = []   # referencias vivas (evita el recolector)
        self._player = None
        self._salida = None

    @property
    def reproduciendo(self) -> bool:
        return self._reproduciendo

    def set_voz(self, voz: str) -> None:
        self.voz = VOCES.get(voz, voz)

    def _poner(self, valor: bool) -> None:
        if valor != self._reproduciendo:
            self._reproduciendo = valor
            self.reproduciendo_cambiado.emit(valor)

    # --- API ---
    def hablar(self, texto: str) -> None:
        limpio = clean_for_speech(texto)[:MAX_CARACTERES]
        self.detener()
        if not limpio:
            return
        self.turno_actual += 1
        turno = self.turno_actual
        self._poner(True)
        ruta = os.path.join(tempfile.gettempdir(), f"vitaband_voz_{uuid.uuid4().hex}.mp3")
        w = _SintesisWorker(turno, limpio, self.voz, ruta, self)
        hilo = QThread()
        w.moveToThread(hilo)
        hilo.started.connect(w.run)
        w.listo.connect(self._al_listo)
        w.respaldo.connect(self._al_respaldo)
        w.fallo.connect(self._al_fallo)
        w.terminado.connect(lambda t=turno: self._al_terminar_hilo(t))
        w.terminado.connect(hilo.quit)
        hilo.finished.connect(lambda h=hilo, ww=w: self._liberar(h, ww))
        self._hilos.append((hilo, w))
        hilo.start()

    def detener(self) -> None:
        self.turno_actual += 1                           # invalida cualquier síntesis/reproducción anterior
        if self._player is not None:
            self._player.stop()
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.kill()
            except OSError:
                pass
        self._proc = None
        self._borrar_audio()
        self._poner(False)

    def cerrar(self) -> None:
        self.detener()
        for hilo, _ in list(self._hilos):
            hilo.quit()
            hilo.wait(3000)

    # --- internos (hilo principal) ---
    @Slot(int, str)
    def _al_listo(self, turno: int, ruta: str) -> None:
        if turno != self.turno_actual:
            self._borrar(ruta)
            return
        if QMediaPlayer is None:
            self._borrar(ruta)
            self.error.emit("QtMultimedia no disponible: no se puede reproducir la voz")
            self._poner(False)
            return
        if self._player is None:
            self._player = QMediaPlayer(self)
            self._salida = QAudioOutput(self)
            self._player.setAudioOutput(self._salida)
            self._player.mediaStatusChanged.connect(self._estado_medio)
        self._borrar_audio()
        self._ruta = ruta
        self._player.setSource(QUrl.fromLocalFile(ruta))
        self._player.play()

    def _estado_medio(self, estado) -> None:
        if QMediaPlayer is not None and estado == QMediaPlayer.MediaStatus.EndOfMedia:
            self._borrar_audio()
            self._poner(False)

    @Slot(int)
    def _al_respaldo(self, turno: int) -> None:
        pass                                             # el worker habla con el sistema; sigue «reproduciendo»

    @Slot(int, str)
    def _al_fallo(self, turno: int, msg: str) -> None:
        if turno == self.turno_actual:
            self.error.emit(msg)
            self._poner(False)

    def _al_terminar_hilo(self, turno: int) -> None:
        # Fin del respaldo del sistema: si seguía vigente y no hay mp3 sonando, se apaga el estado
        if turno == self.turno_actual and self._ruta is None and self._proc is not None:
            self._proc = None
            self._poner(False)

    def _liberar(self, hilo: QThread, w: _SintesisWorker) -> None:
        self._hilos = [(h, x) for h, x in self._hilos if h is not hilo]
        w.deleteLater()
        hilo.deleteLater()

    def _borrar_audio(self) -> None:
        if self._player is not None:
            self._player.setSource(QUrl())               # suelta el archivo (Windows lo bloquea si no)
        if self._ruta:
            self._borrar(self._ruta)
            self._ruta = None

    @staticmethod
    def _borrar(ruta: str) -> None:
        try:
            os.remove(ruta)
        except OSError:
            pass


# ====================================================================== Entrada por micrófono (STT local)

PROMPT_VOCABULARIO = ("VitaBand, ECG, frecuencia cardíaca, LPM, RPM, HRV, RMSSD, TSB, ATL, CTL, TRIMP, Zona 2, "
                      "VO2máx, umbral aeróbico, fatiga, agujetas.")
FS_ENTRADA = 16000
MIN_MUESTRAS = int(FS_ENTRADA * 0.4)


class _TranscribirWorker(QObject):
    listo = Signal(str)
    fallo = Signal(str)
    terminado = Signal()
    _modelo = None                                         # cacheado: solo la primera vez tarda en cargar

    def __init__(self, audio):
        super().__init__()
        self._audio = audio

    @classmethod
    def modelo(cls):
        if cls._modelo is None:
            from faster_whisper import WhisperModel
            cls._modelo = WhisperModel("base", device="cpu", compute_type="int8")
        return cls._modelo

    @Slot()
    def run(self) -> None:
        try:
            segmentos, _ = self.modelo().transcribe(self._audio, language="es", vad_filter=True,
                                                    initial_prompt=PROMPT_VOCABULARIO)
            self.listo.emit(" ".join(s.text.strip() for s in segmentos).strip())
        except Exception as err:
            self.fallo.emit(str(err))
        finally:
            self.terminado.emit()


class VoiceInputService(QObject):
    transcription_ready = Signal(str)          # texto transcrito ("" si no se detectó voz)
    transcription_error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._stream = None                    # referencias fuertes: stream de audio e hilo
        self._bloques: list = []
        self._hilo: Optional[QThread] = None
        self._worker: Optional[_TranscribirWorker] = None

    @property
    def grabando(self) -> bool:
        return self._stream is not None

    @property
    def transcribiendo(self) -> bool:
        return self._hilo is not None and self._hilo.isRunning()

    def start(self) -> bool:
        if self.grabando or self.transcribiendo:
            return False
        try:
            import sounddevice as sd
            self._bloques = []
            self._stream = sd.InputStream(samplerate=FS_ENTRADA, channels=1, dtype="float32",
                                          callback=lambda datos, *_: self._bloques.append(datos.copy()))
            self._stream.start()
            return True
        except Exception as err:               # sin micrófono, sin permisos o sounddevice ausente
            self._stream = None
            self.transcription_error.emit(f"No se pudo abrir el micrófono: {err}")
            return False

    def _cerrar_stream(self) -> None:
        s, self._stream = self._stream, None
        if s is not None:
            try:
                s.stop()
                s.close()
            except Exception:
                pass

    def cancel(self) -> None:
        self._cerrar_stream()
        self._bloques = []

    def stop_and_transcribe(self) -> None:
        self._cerrar_stream()
        import numpy as np
        audio = np.concatenate(self._bloques).reshape(-1) if self._bloques else np.zeros(0, dtype="float32")
        self._bloques = []
        if len(audio) < MIN_MUESTRAS:
            self.transcription_ready.emit("")
            return
        self.transcribir_audio(audio)

    def transcribir_audio(self, audio) -> None:
        """Transcribe un array float32 16 kHz en un QThread (reutilizado por Live Chat)."""
        if self.transcribiendo:
            return
        self._worker = _TranscribirWorker(audio)
        self._hilo = QThread()
        self._worker.moveToThread(self._hilo)
        self._hilo.started.connect(self._worker.run)
        self._worker.listo.connect(self.transcription_ready)
        self._worker.fallo.connect(self.transcription_error)
        self._worker.terminado.connect(self._hilo.quit)
        self._hilo.start()

    def cerrar(self) -> None:
        self.cancel()
        if self._hilo is not None and self._hilo.isRunning():
            self._hilo.quit()
            self._hilo.wait(3000)


# ====================================================================== Live Chat (conversación continua)

IDLE, LISTENING, TRANSCRIBING, THINKING, SPEAKING = "IDLE", "LISTENING", "TRANSCRIBING", "THINKING", "SPEAKING"
T_CALIBRACION, UMBRAL_MIN, FACTOR_RUIDO = 0.4, 0.015, 2.8
T_VOZ_MIN, T_SILENCIO, T_MAX_FRASE, T_REANUDAR_MS = 0.25, 1.2, 20.0, 350
INSTRUCCION_LIVE = ("Modo conversación en vivo: responde en máximo 2 o 3 frases cortas, naturales y directas, "
                    "como en una llamada telefónica, sin listas largas.")


class LiveChatController(QObject):
    """Máquina de estados IDLE→LISTENING→TRANSCRIBING→THINKING→SPEAKING→LISTENING… con VAD por energía.

    Anti-eco: solo en LISTENING se procesa el micrófono; en cualquier otro estado los frames se descartan.
    """
    estado_cambiado = Signal(str)
    frase_lista = Signal(str)          # texto transcrito para enviar al Coach
    error = Signal(str)

    def __init__(self, voz: VoiceCoachService, parent=None, entrada: Optional[VoiceInputService] = None):
        super().__init__(parent)
        self._voz = voz
        self._entrada = entrada or VoiceInputService(self)
        self._entrada.transcription_ready.connect(self._on_texto)
        self._entrada.transcription_error.connect(self._on_error)
        voz.reproduciendo_cambiado.connect(self._on_voz)
        self.estado = IDLE
        self._token = 0
        self._stream = None                                    # referencia fuerte al stream
        self._cola: deque = deque()
        self._timer = QTimer(self)
        self._timer.setInterval(40)
        self._timer.timeout.connect(self._drenar)
        self._reset_turno()
        self._calib: list[float] = []
        self._t_calib = 0.0
        self.umbral: Optional[float] = None

    # --- estado ---
    def _set(self, nuevo: str) -> None:
        if nuevo != self.estado:
            self.estado = nuevo
            self.estado_cambiado.emit(nuevo)

    def _reset_turno(self) -> None:
        self._pre: list = []
        self._frase: list = []
        self._en_frase = False
        self._t_voz = 0.0
        self._t_sil = 0.0
        self._t_frase = 0.0

    # --- ciclo de vida ---
    def start(self) -> bool:
        if self.estado != IDLE:
            return False
        try:
            import sounddevice as sd
            self._stream = sd.InputStream(samplerate=FS_ENTRADA, channels=1, dtype="float32",
                                          callback=lambda d, *_: self._cola.append(d[:, 0].copy()))
            self._stream.start()
        except Exception as err:
            self._stream = None
            self.error.emit(f"No se pudo abrir el micrófono: {err}")
            return False
        self._voz.detener()
        self._token += 1
        self._cola.clear()
        self._reset_turno()
        self._calib, self._t_calib, self.umbral = [], 0.0, None      # calibra el ruido ambiente en cada activación
        self._set(LISTENING)
        self._timer.start()
        return True

    def stop(self) -> None:
        self._token += 1                                       # invalida reanudaciones y transcripciones pendientes
        self._timer.stop()
        s, self._stream = self._stream, None
        if s is not None:
            try:
                s.stop()
                s.close()
            except Exception:
                pass
        self._cola.clear()
        self._reset_turno()
        self._set(IDLE)
        self._voz.detener()
        self._entrada.cerrar()

    def barge_in(self) -> None:
        """Salta la locución actual y vuelve a escuchar al instante."""
        if self.estado == SPEAKING:
            self._token += 1
            self._a_escuchar()
            self._voz.detener()

    # --- audio ---
    @Slot()
    def _drenar(self) -> None:
        while self._cola:
            self.alimentar(self._cola.popleft())

    def alimentar(self, frame) -> None:
        if self.estado != LISTENING:                           # anti-eco: TRANSCRIBING/THINKING/SPEAKING descartan
            return
        import numpy as np
        f = np.asarray(frame, dtype="float32").reshape(-1)
        if len(f) == 0:
            return
        dt = len(f) / FS_ENTRADA
        rms = float(np.sqrt(np.mean(f * f)))
        if self.umbral is None:                                # calibración de los primeros 0.4 s
            self._calib.append(rms)
            self._t_calib += dt
            if self._t_calib >= T_CALIBRACION:
                self.umbral = max(sum(self._calib) / len(self._calib) * FACTOR_RUIDO, UMBRAL_MIN)
            return
        if not self._en_frase:
            self._pre.append(f)
            self._pre = self._pre[-int(T_VOZ_MIN * FS_ENTRADA / max(len(f), 1)) - 3:]     # pre-roll breve
            if rms > self.umbral:
                self._t_voz += dt
                if self._t_voz >= T_VOZ_MIN:
                    self._en_frase, self._frase, self._t_sil = True, list(self._pre), 0.0
                    self._t_frase = sum(len(x) for x in self._frase) / FS_ENTRADA
            else:
                self._t_voz = 0.0                              # golpe o ruido breve: se ignora
            return
        self._frase.append(f)
        self._t_frase += dt
        self._t_sil = 0.0 if rms > self.umbral else self._t_sil + dt
        if self._t_sil >= T_SILENCIO or self._t_frase >= T_MAX_FRASE:
            self._cortar()

    def _cortar(self) -> None:
        import numpy as np
        audio = np.concatenate(self._frase)
        self._reset_turno()
        self._set(TRANSCRIBING)
        self._entrada.transcribir_audio(audio)

    # --- transcripción → Coach → voz ---
    @Slot(str)
    def _on_texto(self, texto: str) -> None:
        if self.estado != TRANSCRIBING:
            return
        texto = (texto or "").strip()
        if not texto:
            self._a_escuchar()
            return
        self._set(THINKING)
        self.frase_lista.emit(texto)

    @Slot(str)
    def _on_error(self, msg: str) -> None:
        if self.estado == TRANSCRIBING:
            self.error.emit(msg)
            self._a_escuchar()

    def respuesta_lista(self, habla: bool) -> None:
        """La UI avisa de que el Coach respondió; ``habla`` indica si se locutará."""
        if self.estado != THINKING:
            return
        if habla:
            self._set(SPEAKING)
        else:
            self._reanudar_en_breve()

    def sin_respuesta(self) -> None:
        if self.estado == THINKING:
            self._a_escuchar()

    @Slot(bool)
    def _on_voz(self, activa: bool) -> None:
        if not activa and self.estado == SPEAKING:             # fin de locución (EndOfMedia o respaldo)
            self._reanudar_en_breve()

    def _reanudar_en_breve(self) -> None:
        t = self._token
        QTimer.singleShot(T_REANUDAR_MS, lambda: self._reanudar(t))

    def _reanudar(self, token: int) -> None:
        if token == self._token and self.estado in (SPEAKING, THINKING):
            self._a_escuchar()

    def _a_escuchar(self) -> None:
        self._cola.clear()                                     # descarta lo captado durante la locución
        self._reset_turno()
        if self.estado != IDLE:
            self._set(LISTENING)
