# 🫀 VitaBand — Aplicación móvil

![Universidad de Cádiz](https://img.shields.io/badge/UCA-Escuela_Superior_de_Ingenier%C3%ADa-005A8B?style=flat-square)
![Qt](https://img.shields.io/badge/Qt-6.12_·_QML-41CD52?style=flat-square)
![Estado](https://img.shields.io/badge/Estado-Prototipo_Acad%C3%A9mico-lightgrey?style=flat-square)

> [!CAUTION]
> **VitaBand es un prototipo académico, no un dispositivo médico.** Los valores y los avisos que muestra la app son **orientativos y experimentales**: no constituyen un diagnóstico ni sustituyen la valoración de un profesional sanitario.

Esta guía explica **cómo se usa la app móvil** (mini tutorial) y **cómo compilarla y ejecutarla** con Qt Creator, tanto en el kit de escritorio como en el de Android.

## Índice

1. [Qué hace la app](#1-qué-hace-la-app)
2. [Mapa de pantallas](#2-mapa-de-pantallas)
3. [Tutorial de uso](#3-tutorial-de-uso)
4. [Qué significan los mensajes](#4-qué-significan-los-mensajes)
5. [Compilar y ejecutar con Qt Creator](#5-compilar-y-ejecutar-con-qt-creator)
6. [Solución de problemas](#6-solución-de-problemas)

---

## 1. Qué hace la app

La app muestra en el móvil lo que mide la banda **VitaBand** (un cinturón que se coloca sobre el esternón) y lo guarda para consultarlo después:

- **Tiempo real:** frecuencia cardíaca, frecuencia respiratoria, temperatura cutánea y nivel de actividad.
- **ECG en directo**, con opción de ver la señal filtrada o sin filtrar.
- **Historial** con filtros, **gráficas de evolución**, **estadísticas** y **observaciones** orientativas.
- **Registro de actividades deportivas** con su resumen.
- **Sincronización con el ordenador** de tu cuenta.
- **Español e inglés**, con varios temas de color.

Si no tienes la banda a mano, la app incluye un **modo simulador** para probarlo todo.

---

## 2. Mapa de pantallas

La app tiene cinco pestañas en la barra inferior:

| Pestaña | Para qué sirve |
| :--- | :--- |
| **Inicio** | Panel de constantes vitales en tiempo real y estado de la banda |
| **ECG** | Electrocardiograma en directo y registros ECG guardados |
| **Historial** | Mediciones guardadas, filtros y evolución |
| **Deporte** | Elegir y registrar una actividad deportiva |
| **Más** | Conexión · Sincronización · Estadísticas · Ajustes · Cerrar sesión |

```text
Inicio de sesión ─► (Crear cuenta) ─► Conexión ─► Pestañas:  Inicio · ECG · Historial · Deporte · Más
                                                                                              │
                                              Conexión · Sincronización · Estadísticas · Ajustes
```

---

## 3. Tutorial de uso

### 3.1. Crear una cuenta e iniciar sesión

1. En la pantalla de inicio de sesión pulsa **Registrarse** / **Crear cuenta**.
2. Rellena nombre, apellidos, nombre de usuario (mínimo 3 caracteres), correo electrónico y contraseña.
3. La **contraseña debe tener al menos 10 caracteres**. Si es más corta, la app no te deja crear la cuenta.
4. Pulsa **Crear cuenta**. Si todo está bien, entras directamente en la app.

Para volver a entrar otro día, escribe tu usuario y contraseña en **Iniciar sesión**.
Tus datos son **de tu cuenta**: cada usuario solo ve sus propias mediciones.

### 3.2. Conectar la banda

Ve a **Más → Conexión** (la app también puede mostrarla al arrancar).

1. Enciende la banda y acércala al móvil.
2. Pulsa **Buscar VitaBand** y elige tu banda en la lista de dispositivos encontrados.
3. Cuando aparezca **VitaBand conectada**, pulsa **Continuar**.
4. Para dejar de recibir datos, pulsa **Desconectar**.

Otras opciones de esta pantalla:

- **Probar con simulador:** genera datos de ejemplo sin necesidad de la banda.
- **No mostrar esta pantalla al iniciar:** si la marcas, la app entra directamente al panel principal.

> [!NOTE]
> La primera vez, Android pide permiso de **Bluetooth** (y de **ubicación** en versiones antiguas). Si lo deniegas, la app no podrá buscar la banda; actívalo en los ajustes del sistema.

> ⚠️ **Por confirmar:** este apartado describe la conexión por Bluetooth y el simulador. Si tu versión recibe los datos por un servidor MQTT (pasarela), indica aquí cómo configurarlo.

### 3.3. Pestaña «Inicio»: constantes vitales

Muestra cuatro tarjetas con su valor y su unidad:

| Tarjeta | Qué muestra |
| :--- | :--- |
| **Frecuencia cardíaca** | Pulsaciones por minuto (lpm), con mínimo, máximo y media |
| **Frecuencia respiratoria** | Respiraciones por minuto (rpm) |
| **Temperatura** | Temperatura cutánea en °C |
| **Actividad** | **Reposo**, **Media** o **Intensa** |

También ves el **estado de la conexión** (conectado, buscando, conectando, desconectado o error de comunicación). Si algo se detiene, la app indica **«Transmisión pausada»** y te permite **pulsar para conectar o reanudar**.

Si la banda detecta una situación fuera de lo habitual, la app muestra un **aviso experimental**. Es solo orientativo.

### 3.4. Pestaña «ECG»

- Verás la señal **en directo** (indicador **EN DIRECTO**) con una ventana deslizante de unos segundos y el estado de la señal (**Señal ECG estable** / **Sin señal**).
- **Desactivar filtro ECG** cambia entre la señal filtrada (recomendada) y la **cruda**.
- **Guardar registro ECG** guarda un fragmento. Los guardados aparecen en **Registros ECG almacenados**, donde puedes abrir cada uno para ver su detalle.

### 3.5. Pestaña «Historial»

- Lista las mediciones guardadas, marcadas como **Periódico** (la app las guarda sola) o **Deportivo** (de una actividad).
- Puedes elegir el periodo: **Última hora**, **Hoy**, **Últimos 7 días** o **Últimos 30 días**.
- Pulsa **Filtros** para afinar la búsqueda:
  - **Fecha de inicio** y **Fecha de fin**.
  - **Tipo de parámetro:** todos, frecuencia cardíaca, frecuencia respiratoria, temperatura o con registro ECG.
  - **Intervalo horario o actividad:** todo el día, mañana, tarde, noche, nivel de actividad o actividades deportivas.
  - **Limpiar** quita los filtros y **Aplicar** los activa.
- Pulsa una medición para ver su **detalle**.
- La pantalla de **Evolución** dibuja gráficas de cada variable en el periodo elegido y escribe un **resumen** breve.

> El historial **periódico se conserva 30 días**; las actividades deportivas guardadas se conservan más tiempo.

### 3.6. Pestaña «Deporte»

1. Elige una actividad: **Caminar, Correr, Ciclismo, Natación, Senderismo, Fuerza, Entrenamiento general** u **Otra**.
2. Pulsa **Iniciar actividad**. Mientras graba verás **Grabando**.
3. Al terminar, pulsa **Finalizar y guardar**.
4. Se abre el **Resumen de actividad** (duración, evolución de la frecuencia cardíaca y respiratoria, nivel de actividad). Las actividades quedan en **Actividades guardadas**.

El registro de una actividad **convive** con el historial periódico: no tienes que pararlo ni cambiar nada.

### 3.7. Más → «Estadísticas y observaciones»

Elige **Día**, **Semana** o **Mes** para ver valores medios, mínimos y máximos, y las **observaciones** que la app genera sobre tus datos (por ejemplo, tu frecuencia media en reposo).

> La información es **orientativa** y no sustituye la valoración de un profesional sanitario.

### 3.8. Más → «Sincronización» (móvil → ordenador)

Sirve para enviar tus mediciones al programa de tu ordenador.

1. Asegúrate de que **móvil y ordenador están en la misma red Wi-Fi** y de que el programa del ordenador está **en marcha**.
2. Averigua la **dirección IP del ordenador**:
   - Windows: abre una terminal y escribe `ipconfig`.
   - macOS / Linux: `ifconfig` o `ip a`.
3. En el campo **Servidor del ordenador (IP y puerto)** escribe la dirección completa, por ejemplo `http://192.168.1.50:8000`.
   Si tienes dudas, pulsa el botón **?** de esa pantalla.
4. Pulsa **Probar**. Si todo va bien, el estado del ordenador pasa a **Conectado**.
5. Pulsa **Sincronizar ahora**. Verás el progreso y el mensaje de resultado.
   Activa **Sincronización automática** si quieres que se envíe sola.

La pantalla muestra cuántas mediciones están **pendientes de enviar** y la **última sincronización**. Si el ordenador no responde, los datos **no se pierden**: se quedan pendientes y se envían la próxima vez.

### 3.9. Más → «Ajustes»

- **Idioma:** Español o English. El cambio se aplica a toda la app y se recuerda.
- **Tema:** Oscuro, Claro, Cardíaco o Respiración.
- **Cuenta y gestión de datos:**
  - **Borrar historial periódico** (las actividades guardadas se conservan).
  - **Borrar todo el historial** (mediciones y actividades de este móvil).
  - **Eliminar cuenta** (borra tu cuenta y todos sus datos).
  Cada borrado pide confirmación y **no se puede deshacer**.
- **Acerca de:** versión de la app.

**Cerrar sesión** está al final del menú **Más**.

---

## 4. Qué significan los mensajes

| Lo que ves | Qué significa |
| :--- | :--- |
| **Calibrando respiración…** | Al conectar, la banda tarda unos **6 segundos** en calibrar la respiración y **no envía datos** hasta terminar. Es normal. Si no consigue una calibración válida, la repite; ajusta bien el cinturón. |
| **«–»** o **0** en pulso o respiración justo después | La banda necesita detectar al menos **2 latidos** o **2 respiraciones** seguidos antes de dar un valor. Espera unos segundos. |
| Actividad **sin clasificar** | La banda no puede asignar un nivel de actividad en ese momento (por ejemplo, al parar de golpe tras correr). **No es un error.** |
| **Aviso experimental** | Indicación orientativa de la banda (por ejemplo, niveles inusuales en reposo). No es un diagnóstico. |
| **Transmisión pausada** / **Se ha perdido la conexión con VitaBand** | Se cortó el enlace. Pulsa para reconectar o ve a **Más → Conexión**. |
| **Falta el permiso de Bluetooth** | Concede el permiso en los ajustes del sistema. |

**Consejos para una buena medida:** coloca el cinturón sobre el esternón, ajustado pero cómodo. Inclinarte mucho hacia delante puede **congelar un momento la frecuencia respiratoria**, y correr, el sudor o el vello pueden añadir **ruido a la señal ECG**.

---

## 5. Compilar y ejecutar con Qt Creator

### 5.1. Qué necesitas

| Herramienta | Versión | Para qué |
| :--- | :--- | :--- |
| **Qt** | 6.12 (la del proyecto) | Librerías y kits de compilación |
| **Qt Creator** | La que trae el instalador de Qt | Editor y compilador |
| **CMake** | 3.21 o superior | Configurar el proyecto (lo instala el instalador de Qt) |
| **Ninja** | Cualquiera reciente | Compilar (también lo instala el instalador de Qt) |
| **JDK** | 17 (comprueba la versión que pide tu versión de Qt) | Solo para Android |

### 5.2. Instalar Qt

1. Descarga el **Qt Online Installer** desde <https://www.qt.io/download> e inicia sesión (la cuenta Qt es gratuita).
2. En **Select Components**, dentro de **Qt 6.12.x**, marca:
   - Un kit de **escritorio** para tu sistema: **MinGW 64-bit** o **MSVC 2022 64-bit** (Windows), **gcc 64-bit** (Linux) o **macOS**.
   - **Android** (arm64-v8a). Marca también **x86_64** si vas a usar el emulador.
   - Los **módulos adicionales** que use el proyecto: **Qt Connectivity** (Bluetooth) y, si tu versión usa MQTT, **Qt MQTT**. La lista exacta está en la línea `find_package(Qt6 ...)` de `CMakeLists.txt`.
3. En **Developer and Designer Tools** deja marcados **Qt Creator**, **CMake** y **Ninja**.
4. Termina la instalación.

> Si al compilar aparece `Could not find a package configuration file provided by "Qt6Bluetooth"` (o de otro módulo), falta instalarlo. Abre **Qt Maintenance Tool → Add or remove components** y márcalo.

### 5.3. Abrir el proyecto (válido para cualquier kit)

1. Abre **Qt Creator**.
2. **File → Open File or Project…** y elige el archivo **`CMakeLists.txt`** de la raíz del proyecto.
3. En la pantalla **Configure Project** marca los kits que vayas a usar (**Desktop** y/o **Android**) y pulsa **Configure Project**.
4. Espera a que termine de configurar (barra inferior derecha). Si hay errores, aparecen en **General Messages**.

El **selector de kit** está abajo a la izquierda (icono de monitor): ahí eliges con qué kit compilar y ejecutar.

### 5.4. Kit de escritorio (Desktop)

Es lo más rápido para probar la interfaz. Usa el **simulador** para tener datos.

1. En el selector de kit elige **Desktop Qt 6.12.x …** (por ejemplo, *Desktop Qt 6.12.0 MinGW 64-bit*).
2. Elige el modo **Debug** (para probar) o **Release**.
3. **Compilar:** `Ctrl+B` (`Cmd+B` en macOS).
4. **Ejecutar:** `Ctrl+R` (`Cmd+R` en macOS).
5. La ventana es de tamaño móvil. Si no se ve bien, redimensiónala a unos **390 × 800 px**.

Detalles por sistema operativo:

- **Windows (MinGW):** viene incluido con Qt. Con **MSVC** necesitas además *Visual Studio Build Tools* con la carga de trabajo «Desarrollo para el escritorio con C++».
- **Linux (Ubuntu/Debian):**
  ```bash
  sudo apt install build-essential libgl1-mesa-dev libxkbcommon-dev
  sudo apt install bluez    # solo si quieres probar Bluetooth real
  ```
- **macOS:** instala las herramientas de línea de comandos con `xcode-select --install`. El Bluetooth necesita el permiso `NSBluetoothAlwaysUsageDescription` en el `Info.plist`.

> En escritorio, el Bluetooth real depende del adaptador del equipo. Para desarrollar, lo normal es usar **Probar con simulador**.

### 5.5. Kit de Android

**A) Preparar Android en Qt Creator (solo la primera vez)**

1. Instala un **JDK 17** (por ejemplo, Eclipse Temurin u OpenJDK).
2. En Qt Creator abre **Edit → Preferences → Devices → Android** (en macOS: **Qt Creator → Settings**).
3. En **JDK location** indica la carpeta del JDK.
4. Pulsa **Set Up SDK**: Qt Creator descarga el SDK de Android, las herramientas y el **NDK** adecuado. Acepta las licencias.
5. Comprueba que todo aparece con una marca verde. Si no, pulsa el botón de **Android Settings** que indica qué falta.

**B) Activar el kit**

1. Ve a **Projects** (barra izquierda) → **Build & Run**.
2. Activa el kit **Android Qt 6.12.x Clang arm64-v8a**.
3. Selecciónalo en el selector de kit.

**C) Ejecutar en un móvil Android (recomendado)**

1. En el móvil: **Ajustes → Acerca del teléfono** y pulsa 7 veces **Número de compilación** para activar las *Opciones de desarrollador*.
2. En **Opciones de desarrollador** activa **Depuración por USB**.
3. Conecta el móvil al ordenador con un **cable de datos** y acepta el aviso «¿Permitir depuración USB?».
4. En Qt Creator, el móvil aparece en **Preferences → Devices**.
5. Pulsa **Ejecutar** (`Ctrl+R`) y elige el móvil en la ventana **Select Android Device**.
6. La app se instala y arranca. Concede los permisos de Bluetooth cuando los pida.

**D) Ejecutar en el emulador**

1. **Preferences → Devices → Android → Add → Android Virtual Device** y elige un perfil y una versión de Android.
2. Arráncalo y ejecútalo igual que en un móvil real.
3. **El emulador no tiene Bluetooth real**: usa **Probar con simulador**.

**E) Permisos de Android**

Qt añade los permisos de los módulos que usa la app. En Android 12 o superior se necesitan `BLUETOOTH_SCAN` y `BLUETOOTH_CONNECT`; en Android 11 o inferior, además, el de ubicación (`ACCESS_FINE_LOCATION`). Si necesitas editarlos: **Projects → Build Steps → Build Android APK → Create Templates**, y modifica `AndroidManifest.xml`.

**F) Generar un APK para instalar en otros móviles**

1. En **Projects → Build Steps**, en **Build Android APK**, revisa que apunta a una versión de Android compatible.
2. Compila en **Release** y usa **Build → Build Android APK**.
3. El archivo `.apk` queda en la carpeta de compilación, dentro de `android-build/build/outputs/apk/`.
4. Para publicarlo o repartirlo hay que **firmarlo** (activa *Sign package* en el mismo paso).

> La versión mínima de Android que admite la app depende de la versión de Qt. Consúltala en la documentación *Qt for Android* de tu versión.

### 5.6. Primer arranque, paso a paso

1. Compila y ejecuta.
2. **Crea una cuenta** (contraseña de al menos 10 caracteres).
3. En **Conexión**, pulsa **Probar con simulador** (o busca tu banda).
4. Mira **Inicio** y **ECG**. Espera unos segundos a que termine la calibración.
5. Prueba **Deporte** y mira el resumen.
6. Si tienes el programa del ordenador, ve a **Más → Sincronización** y escribe su IP.

---

## 6. Solución de problemas

| Problema | Qué hacer |
| :--- | :--- |
| Error de CMake: «Could not find Qt6…» | Falta un módulo de Qt. Instálalo con **Qt Maintenance Tool** (ver 5.2). |
| No aparece el kit de Android | Revisa **Preferences → Devices → Android** (JDK y SDK con marca verde) y actívalo en **Projects**. |
| El móvil no aparece en la lista de dispositivos | Activa **Depuración por USB**, usa un cable de datos y acepta el aviso del móvil. En Windows puede hacer falta el *driver USB* del fabricante. |
| No encuentra la banda | Comprueba que la banda está encendida y cerca, el Bluetooth del móvil activo y los permisos concedidos (en Android 11 o inferior, también la ubicación). |
| Sincronización: «Esperando al ordenador» | Móvil y ordenador en la **misma Wi-Fi**, programa del ordenador en marcha, IP y puerto correctos y puerto permitido en el **cortafuegos** del ordenador. |
| Cambié un texto o una pantalla y no se ve | Los archivos QML van dentro del ejecutable: **vuelve a compilar** (*Build → Rebuild*) antes de ejecutar. |
| La app se cierra o sale una pantalla en blanco | Abre **Application Output** en Qt Creator: el error de QML aparece ahí con el archivo y la línea. |
| Las gráficas están vacías | Aún no hay datos guardados. Con el simulador espera unos segundos, y recuerda que el historial periódico se guarda de forma automática cada cierto tiempo. |
