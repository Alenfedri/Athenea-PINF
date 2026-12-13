import os
import sys

# Sin consola (--windowed) stdout/stderr son None: las librerías que imprimen romperían en silencio
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")


def ensure_dependencies() -> None:
    """Instala en silencio lo que falte (solo al ejecutar desde código, no en el .exe). Nunca cierra la app."""
    if getattr(sys, "frozen", False):
        return
    import importlib.util
    import subprocess
    requeridos = {
        "PySide6": "PySide6",
        "pyqtgraph": "pyqtgraph",
        "numpy": "numpy",
        "scipy": "scipy",
        "qrcode": "qrcode",
        "edge_tts": "edge-tts",
        "sounddevice": "sounddevice",
        "faster_whisper": "faster-whisper",
        "flask": "flask",
    }

    def hay(mod: str) -> bool:
        try:
            return importlib.util.find_spec(mod) is not None
        except (ImportError, ValueError):
            return False

    faltantes = [pip for mod, pip in requeridos.items() if not hay(mod)]
    if not faltantes:
        return
    print("Preparando entorno de VitaBand por primera vez, instalando dependencias...", flush=True)
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", *faltantes])
    except (subprocess.CalledProcessError, OSError) as err:
        print(f"No se pudieron instalar {', '.join(faltantes)} (¿sin conexión?): {err}\n"
              "VitaBand arrancará igualmente; las funciones que dependan de ellos pueden no estar disponibles.", flush=True)


ensure_dependencies()

import faulthandler
import json
import logging
import threading
import time
import traceback
from pathlib import Path
from werkzeug.serving import make_server
from flask import Flask, jsonify, request

# Registro de cierres nativos (C++) y excepciones sin capturar en crash.log (junto a los datos)
_dir_crash = Path(sys.executable).parent / "datos" if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
try:
    _dir_crash.mkdir(parents=True, exist_ok=True)
    _crash_fh = open(_dir_crash / "crash.log", "a", buffering=1, encoding="utf-8")
    faulthandler.enable(file=_crash_fh, all_threads=True)
except OSError:
    _crash_fh = None


def _excepthook(tipo, valor, tb):
    try:
        if _crash_fh is not None:
            _crash_fh.write("".join(traceback.format_exception(tipo, valor, tb)) + "\n")
    finally:
        sys.__excepthook__(tipo, valor, tb)


sys.excepthook = _excepthook

from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from domain.paquete_sync import PaqueteInvalido, parsear_paquete
from services.ajustes import Ajustes, AjustesInvalidos
from services.repositorio_cuentas import RepositorioCuentas
from services.repositorio_historial import RepositorioHistorial
from services.servicio_auth import ServicioAuth
from ui.login_dialog import LoginDialog
from ui.sesion_activa import SesionActiva
from ui.tema_vitaband import aplicar_tema_global


def get_resource_path(rel_path: str) -> Path:
    """Recurso estático (settings.json, assets, estilos): dentro del paquete congelado o junto al código."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel_path


def get_app_data_dir() -> Path:
    """Carpeta persistente y escribible (BD SQLite, exportaciones, intercambio): junto al .exe o al código."""
    if getattr(sys, "frozen", False):
        datos = Path(sys.executable).resolve().parent / "datos"
        datos.mkdir(parents=True, exist_ok=True)
        return datos
    return Path(__file__).resolve().parent


class ServidorRestSync:
    """Servidor HTTP local en segundo plano para recibir paquetes REST desde el móvil."""

    def __init__(self, ruta_bd: str, usuario_id: int, usuario_email: str, host: str = "0.0.0.0", port: int = 8000):
        self._ruta_bd = ruta_bd
        self._usuario_id = usuario_id
        self._usuario_email = usuario_email.strip().lower()
        self._host = host
        self._port = port
        self._app = Flask("vitaband_rest_sync")
        self._server = None
        self._thread = None
        self._lock = threading.Lock()
        self._configurar_rutas()

    def _configurar_rutas(self) -> None:
        app = self._app
        ruta_bd = self._ruta_bd
        usuario_id = self._usuario_id
        usuario_esperado = self._usuario_email
        lock = self._lock

        @app.get("/api/health")
        def health():
            return jsonify({"ok": True, "servicio": "vitaband-rest"}), 200

        @app.post("/api/sync")
        def sync_paquete():
            datos_bytes = request.get_data()
            if not datos_bytes:
                return jsonify({"ok": False, "errores": ["Cuerpo de petición vacío."]}), 400

            ahora_ts = int(time.time())
            try:
                paquete = parsear_paquete(datos_bytes, ahora_ts)
                if usuario_esperado and paquete.usuario != usuario_esperado:
                    return jsonify({
                        "ok": False,
                        "errores": [f"El paquete pertenece a {paquete.usuario}, sesión activa: {usuario_esperado}."]
                    }), 403

                with lock:
                    repo = RepositorioHistorial(ruta_bd, usuario_id=usuario_id)
                    try:
                        resultado = repo.importar_paquete(paquete)
                    finally:
                        if hasattr(repo, "cerrar"):
                            repo.cerrar()
            except PaqueteInvalido as exc:
                return jsonify({"ok": False, "errores": exc.errores}), 400
            except Exception as exc:
                logging.exception("Error importando paquete REST")
                return jsonify({"ok": False, "errores": [f"Error interno al importar: {exc}"]}), 500

            return jsonify({
                "ok": True,
                "usuario": paquete.usuario,
                "mediciones_nuevas": resultado.mediciones_nuevas,
                "mediciones_duplicadas": resultado.mediciones_duplicadas,
                "actividades_nuevas": resultado.actividades_nuevas,
                "segundos_ecg_nuevos": resultado.segundos_ecg_nuevos,
            }), 200

    def iniciar(self) -> None:
        if self._thread is not None:
            return
        try:
            self._server = make_server(self._host, self._port, self._app, threaded=True)
            self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
            self._thread.start()
            logging.info("Servidor REST de sincronización escuchando en http://%s:%s", self._host, self._port)
        except Exception:
            logging.exception("No se pudo iniciar el servidor REST en %s:%s", self._host, self._port)

    def detener(self) -> None:
        if self._server is not None:
            try:
                self._server.shutdown()
            except Exception:
                logging.exception("Error deteniendo el servidor REST")
            self._server = None
        self._thread = None


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    os.chdir(get_app_data_dir())                        # funciona lance desde donde lance

    # Cargar configuración
    with open(get_resource_path("settings.json"), "r", encoding="utf-8") as archivo:
        config = json.load(archivo)

    ruta_bd = config.get("persistencia", {}).get("ruta_bd", "vitaband_historial.db")

    import pyqtgraph as pg
    pg.setConfigOptions(useOpenGL=False, antialias=False)    # sin OpenGL ni antialias: repintados estables
    app = QApplication(sys.argv)
    aplicar_tema_global(app)
    # La salida se decide aquí, no por el cierre de la última ventana
    app.setQuitOnLastWindowClosed(False)

    # Se validan los ajustes antes del login: un valor erróneo se detecta al arrancar
    try:
        ajustes = Ajustes.desde_config(config)
    except AjustesInvalidos as error:
        logging.error("%s", error)
        QMessageBox.critical(None, "VitaBand: configuración no válida", str(error))
        return 2

    repo_cuentas = RepositorioCuentas(ruta_bd)
    auth = ServicioAuth(repo_cuentas)

    try:
        while True:

            # 1. Acceso: sin sesión autenticada no se abre nada (RF-01, RF-42)
            dialogo = LoginDialog(auth)
            if dialogo.exec() != QDialog.DialogCode.Accepted:
                break

            # 2. Sesión: API REST, ViewModel y ventana atados a este usuario (RF-03)
            sesion = auth.requerir_sesion()
            correo_usuario = getattr(sesion, "email", "") or getattr(sesion, "correo", "") or ""
            servidor_rest = ServidorRestSync(
                ruta_bd,
                usuario_id=sesion.usuario_id,
                usuario_email=sesion.email,
                host="0.0.0.0",
                port=8000,
            )
            servidor_rest.iniciar()

            activa = SesionActiva(app, config, sesion, ruta_bd, ajustes, auth=auth)
            activa.mostrar()
            app.exec()

            # 3. Cierre: se libera todo y se destruye la sesión (RF-02)
            volver = activa.volver_al_login
            activa.liberar()
            servidor_rest.detener()
            auth.cerrar_sesion()

            if not volver:
                break
    finally:
        auth.cerrar_sesion()
        repo_cuentas.cerrar()

    return 0


if __name__ == "__main__":
    sys.exit(main())