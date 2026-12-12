import time
from flask import Flask, jsonify, request
from domain.paquete_sync import PaqueteInvalido, parsear_paquete
from services.repositorio_historial import RepositorioHistorial

app = Flask(__name__)

# Ajusta aquí cómo instanciáis vuestro repositorio de escritorio si lleva ruta o sesión
repo = RepositorioHistorial()


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "servicio": "vitaband-sync"}), 200


@app.post("/api/sync")
def sync_paquete():
    datos_bytes = request.get_data()
    if not datos_bytes:
        return jsonify({"ok": False, "errores": ["Cuerpo de petición vacío."]}), 400

    ahora_ts = int(time.time())
    try:
        paquete = parsear_paquete(datos_bytes, ahora_ts)
        resultado = repo.importar_paquete(paquete)
    except PaqueteInvalido as exc:
        return jsonify({"ok": False, "errores": exc.errores}), 400
    except Exception as exc:
        return jsonify({"ok": False, "errores": [f"Error interno al importar: {exc}"]}), 500

    return jsonify({
        "ok": True,
        "usuario": paquete.usuario,
        "mediciones_nuevas": resultado.mediciones_nuevas,
        "mediciones_duplicadas": resultado.mediciones_duplicadas,
        "actividades_nuevas": resultado.actividades_nuevas,
        "segundos_ecg_nuevos": resultado.segundos_ecg_nuevos,
    }), 200


if __name__ == "__main__":
    # 0.0.0.0 permite que el móvil Vivo conecte desde la red Wi-Fi local
    app.run(host="0.0.0.0", port=8000, debug=True)