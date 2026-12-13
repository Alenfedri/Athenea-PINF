# VitaBand (escritorio)

Aplicación de escritorio para monitorizar una banda pectoral **ECG** (100 Hz): ritmo cardíaco (LPM), respiración (RPM), HRV, carga de entrenamiento y forma (TRIMP, CTL/ATL/TSB). Incluye un **Coach IA local** (Ollama, voz opcional). Todo funciona en tu PC: los datos no salen de él.

## Arranque rápido (Windows 10/11, un clic)
1. Instala **Python 3.10 o superior** (python.org, marcando *Add python.exe to PATH*).
2. Doble clic en **`Iniciar_VitaBand.bat`**. La primera vez crea `.venv` e instala las dependencias (1–5 min, con internet); después abre la app al instante. La base de datos SQLite se crea sola.

Alternativa manual: `pip install -r requirements.txt` y `python main.py`.

## Probar sin banda física
1. **Tiempo real →** abre *Cuenta y datos → Configuración*, elige **Simulador (Modo Demo)** (o marca *Modo Demo*) y el escenario (Reposo, Esfuerzo Z3, Estrés).
2. **Datos de ejemplo:** *Configuración → Datos de ejemplo* carga ~12 semanas de entrenamientos simulados (marcados como demo).
3. **Limpiar:** *Cuenta y datos → Registros VitaBand → Borrar datos demo* elimina solo lo simulado; tus registros reales no se tocan.

## Pestañas
- **Tiempo real:** ECG en vivo, LPM, RPM, SpO₂ (simulador), zonas con rango, acoplamiento pulso-respiración, vueltas (split y FC por tramo), guía por bloques con cuenta atrás y alertas.
- **Historial periódico:** racha diaria (llama), series por periodo, resúmenes, observaciones y ECG histórico.
- **Actividades:** sesiones con zonas, TRIMP, RPE, disciplina y exportación (PDF, PNG, CSV, TCX).
- **Análisis avanzado:** HRV/RMSSD, carga (CTL/ATL/TSB), VO2máx, umbrales, Poincaré.
- **Planificación:** entrenamientos estructurados y calendario.
- **Modo Entrenador:** importa/exporta *Coach Packs* (`.vbcoach`) de varios deportistas.
- **Coach IA:** chat con Ollama (voz automática, micrófono puntual «Hablar» opcionales).

## Requisitos por función
| Función | Necesita |
|---|---|
| App base, Modo Demo, datos de ejemplo, exportaciones | Python 3.10+ y `requirements.txt` (sin internet tras instalar) |
| Banda real | Banda VitaBand + broker MQTT (`settings.json`, por defecto `localhost:1883`) |
| Coach IA | [Ollama](https://ollama.com) en local; modelo `vitaband-coach` (se crea desde `qwen2.5` u otro modelo, con consentimiento) |
| Voz neuronal del Coach | `edge-tts` + internet; sin red usa la voz de Windows |
| Micrófono (Hablar) | `sounddevice`, `faster-whisper` (descarga el modelo la primera vez) y un micrófono |

## Apariencia y ayuda
- *Configuración → Tema*: 4 temas (Oscuro por defecto, Claro, Cardíaco, Respiración) que se aplican al instante y se recuerdan.
- Glosario emergente: pasa el ratón sobre LPM, SpO₂, HRV, TRIMP, zonas, etc. para ver su explicación.
- *Planificación → Iniciar ahora* salta a Tiempo real y arranca la sesión (con el simulador si no hay banda).

## Estado y límites conocidos
- Listo y probado con pruebas automáticas (~1080) y datos simulados: Demo, historial, actividades, exportaciones, Coach Pack, planificación.
- **No validado** con una banda real de uso prolongado, ni en equipos Windows distintos al de desarrollo; el `.bat` y el `.exe` (PyInstaller) no se han ejecutado en Windows por quien lo desarrolló en Linux.
- Voz, micrófono y la calidad conversacional del Coach con Ollama no se han probado de extremo a extremo con hardware real.
- SpO₂: la banda ECG no la mide; solo aparece con el simulador, los datos de ejemplo o un sensor compatible.
- Las métricas son **orientativas, no diagnóstico**; VitaBand no es un producto sanitario.
