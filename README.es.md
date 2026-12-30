# Sound3DS Share 📲🎵

[English](README.md) | **Español**

### Pasa música del PC a tu Nintendo 3DS / 2DS escaneando un QR

**Sound3DS Share** manda canciones desde el PC a la consola por Wi-Fi, sin sacar la tarjeta SD. Eliges las canciones en el PC, revisas sus álbumes y carátulas, y la consola las descarga al escanear un QR. Quedan listas en **[Sound3DS](https://github.com/PeppiDev/sound3ds) > Local**, cada una en su álbum dentro del cover flow.

Son dos programas que trabajan juntos:

| | Dónde corre | Qué hace |
|---|---|---|
| **Sound3DS Share** | PC (Linux o Windows) | Explora tus archivos, arma la lista por álbum y genera el QR |
| **[Sound3DS](https://github.com/PeppiDev/sound3ds)** 0.7 o más nueva | 3DS / 2DS / New 3DS | En **Configuración → Recibir desde el PC** escanea el QR con la cámara y descarga las canciones a `sdmc:/music` (o conecta tu cuenta de SoundCloud, tu servidor propio o Bandcamp) |
| **Sound3DS QR** (opcional) | 3DS / 2DS / New 3DS | La app aparte de antes, que hace lo mismo; ya no hace falta con Sound3DS 0.7 |

<p align="center">
  <img src="docs/share-pc.png" alt="Sound3DS Share: explorador de archivos y canciones agrupadas por álbum" width="760">
</p>

---

## 📥 Instalación

### En la consola: Sound3DS
Instala **[Sound3DS](https://github.com/PeppiDev/sound3ds)** con el QR de su repositorio. Desde la versión 0.7 trae el lector de QR en **Configuración → Recibir desde el PC**, así que no necesitas nada más.

#### Opcional: Sound3DS QR
Si prefieres la app aparte (o usas una versión anterior de Sound3DS):
<p align="center">
  <a href="https://github.com/PeppiDev/sound3ds-share/releases/latest/download/sound3ds-qr.cia">
    <img src="docs/qr-cia.png" alt="QR para instalar sound3ds-qr.cia con FBI" width="200">
  </a>
</p>

En la consola abre **FBI → Remote Install → Scan QR Code** y escanea el código: instala el `.cia` de la última versión. Al terminar, Sound3DS QR aparece en el menú HOME. Requiere una consola con CFW (Luma3DS) y conexión Wi-Fi.

También puedes bajar `sound3ds-qr.cia` (o `sound3ds-qr.3dsx` para el Homebrew Launcher) desde [Releases](https://github.com/PeppiDev/sound3ds-share/releases/latest).

Las canciones se escuchan en **Sound3DS > Local**.

### En el PC: Sound3DS Share
Baja el ejecutable de tu sistema desde [Releases](https://github.com/PeppiDev/sound3ds-share/releases/latest):

| Sistema | Archivo | Cómo abrirlo |
|---|---|---|
| **Windows 10 / 11** | `Sound3DS-Share.exe` | Doble clic. La primera vez Windows pregunta por el firewall: marca **Redes privadas** y toca **Permitir**, si no la consola no podrá conectarse. Si aparece SmartScreen ("Windows protegió su PC"), toca **Más información → Ejecutar de todas formas**. |
| **Windows 7 SP1** | `Sound3DS-Share-Win7.exe` | Igual que el anterior, compilado con Python 3.8 (32 bits, sirve en Windows de 32 y de 64 bits). Necesita Windows 7 SP1 con la actualización del Universal C Runtime (KB2999226). Windows 7 no trae Edge: **Conectar SoundCloud** necesita Chrome 109 (la última versión para Windows 7); sin él la interfaz se abre en tu navegador predeterminado. |
| **Linux** | `Sound3DS-Share` | Dale permiso de ejecución (`chmod +x Sound3DS-Share` o Propiedades → Permisos → "Permitir ejecutar") y ábrelo. Funciona en casi cualquier distro de los últimos años: Ubuntu 20.04+, Debian 11+, Fedora, Arch, Mint, openSUSE, Pop!_OS... |
| **macOS** (experimental) | Código fuente | Todavía sin ejecutable, mira [macOS](#macos) más abajo. |

En Windows y Linux no hay que instalar nada más. La interfaz se abre como ventana propia si tienes Edge, Chrome, Chromium o Brave (Windows siempre trae Edge); si no, se abre en tu navegador predeterminado.

#### macOS
Se ejecuta desde el código fuente, en Apple Silicon e Intel. **Experimental**: aún no se ha probado en un Mac real, así que cualquier reporte ayuda.

1. Baja el [código fuente](https://github.com/PeppiDev/sound3ds-share/archive/refs/heads/main.zip) y descomprímelo.
2. Abre **Terminal**, escribe `bash ` (con el espacio), arrastra el archivo `pc/run_mac.sh` a la ventana y pulsa Enter. Si macOS ofrece instalar las herramientas de desarrollo de línea de comandos, acepta y vuelve a ejecutarlo.
3. La primera vez tarda un poco en prepararse. Si macOS lo pregunta, permite el acceso a tus carpetas y las conexiones entrantes; si no, la consola no podrá conectarse.

**Conectar SoundCloud** y **Conectar Bandcamp** necesitan Chrome, Edge, Brave, Chromium o Vivaldi en Aplicaciones; Safari no sirve para iniciar sesión.

<details>
<summary>Linux: agregarla al menú de aplicaciones (opcional)</summary>

```bash
install -Dm755 Sound3DS-Share ~/.local/bin/Sound3DS-Share
cat > ~/.local/share/applications/sound3ds-share.desktop <<EOF
[Desktop Entry]
Type=Application
Name=Sound3DS Share
Comment=Envía canciones a la consola con Sound3DS QR
Exec=$HOME/.local/bin/Sound3DS-Share %F
Icon=audio-x-generic
Terminal=false
Categories=AudioVideo;Audio;
EOF
```
</details>

---

## 🚀 Cómo se usa

1. **En el PC**, abre Sound3DS Share.
2. **Explora tus carpetas** a la izquierda. Marca canciones y toca **Agregar**, o usa **+ carpeta** para agregar una carpeta entera (también sirve doble clic sobre una canción).
3. **Revisa la lista** de la derecha. Las canciones se agrupan por álbum con la carátula y las etiquetas que traen. Corrige lo que quieras (ver más abajo).
4. Toca **Generar QR**.
5. **En la consola**, abre **Sound3DS → Configuración → Recibir desde el PC** (o la app Sound3DS QR) y apunta la cámara de afuera al QR, a unos 20 cm.
6. La consola descarga las canciones y el PC muestra el avance de cada una. Al terminar, ábrelas en **Sound3DS > Local**.

**Letras** (requiere Sound3DS 1.0.0): si una canción tiene un archivo `.lrc` al lado o la letra guardada en sus etiquetas, siempre se envía con ella, sin internet. Para encontrar las que falten, marca **Buscar las letras en internet (LRCLIB)** antes de generar el QR; viene desmarcada, y envía a [lrclib.net](https://lrclib.net) el título, el artista, el álbum y la duración de cada canción. En la consola se abren con el botón del micrófono, en Local.

**Modo segundo plano** (requiere Sound3DS 1.0.0): para escuchar tus canciones dentro de los juegos, marca **Preparar también para el modo segundo plano** antes de generar el QR. Share envía además una versión liviana de cada MP3 y FLAC (unos 2,6 MB por minuto en la SD), así la consola no tiene que convertirlas, que tarda mucho más. Los `.aac` se convierten en la consola. Al terminar, actívalo en **Sound3DS → Configuración → Reproducción → Segundo plano**; necesita dos opciones de Luma3DS, explicadas en la [guía de Sound3DS](https://github.com/PeppiDev/sound3ds/blob/main/README.es.md#modo-segundo-plano-beta).

Para canciones que ya están en la consola, envíalas otra vez con la opción marcada: solo se baja lo que falte.

**Bibliotecas grandes** (requiere Sound3DS 1.1.0): si copias la música directo a la tarjeta SD, ábrela en el explorador de Share y toca **Preparar biblioteca**. El PC lee todas las canciones y deja la lista hecha, así la consola no tiene que leerlas una por una. Tus canciones no se modifican. Hazlo de nuevo cuando agregues más música, y expulsa la tarjeta antes de sacarla.

**Radios por internet**: también puedes enviar playlists `.m3u` con direcciones de streams (por ejemplo el `https://.../radio.mp3` de una emisora). Aparecen en el álbum **Radios**; la consola las guarda en `sdmc:/3ds/sound3ds/playlists/` y aparecen en Local al instante (requiere Sound3DS 0.9.0). Las playlists que solo apuntan a canciones de tu PC se saltan, porque esas rutas no existen en la consola.

<p align="center">
  <img src="docs/share-qr.png" alt="QR generado y avance de la descarga en el PC" width="620">
</p>

<p align="center">
  <img src="docs/qr-scan.png" alt="Sound3DS QR buscando el código" width="300">
  &nbsp;
  <img src="docs/qr-done.png" alt="Sound3DS QR con las 9 canciones descargadas" width="300">
  <br>
  <em>Sound3DS QR buscando el código y al terminar la descarga</em>
</p>

---

## ☁️ Conectar tu cuenta de SoundCloud

Con tu cuenta conectada, Sound3DS muestra tus **likes, playlists y feed** en la consola.

1. Toca el botón naranja **Conectar SoundCloud** arriba. Lee la advertencia y continúa.
2. Se abre la **página oficial** de SoundCloud en una ventana aparte (Edge, Chrome, Chromium o Brave). Inicia sesión como siempre: con correo, Google, Apple o verificación en dos pasos. **Tu contraseña nunca pasa por Sound3DS Share.**
3. Al entrar, la ventana se cierra sola y aparece un QR. En la consola abre **Sound3DS → Configuración → Recibir desde el PC** y escanéalo.

El QR lleva un enlace de **un solo uso** que vence en 10 minutos; no lleva tu sesión. Sound3DS Share no guarda la sesión en el PC: el perfil temporal del navegador se borra al terminar.

**Importante:** Sound3DS guardará tu sesión de SoundCloud en la tarjeta SD. Cualquiera que copie la SD podría usar tu cuenta. No compartas la tarjeta y usa **Desconectar** en Configuración si vas a prestarla o venderla. No es una integración oficial de SoundCloud: usa la misma API que su web y podría dejar de funcionar si SoundCloud la cambia.

Si no tienes ninguno de esos navegadores, en el engranaje (Configuración) hay una opción avanzada para pegar la sesión a mano.

## 🖥️ Conectar tu servidor propio (Navidrome / Subsonic)

Si tienes un servidor de música con la API de Subsonic (**Navidrome**, Airsonic, Gonic…), Sound3DS puede escucharlo y descargar de él (la tarjeta **Servidor**, Sound3DS 0.8 o más nueva).

1. Toca el botón azul **Conectar servidor** arriba.
2. Escribe la dirección del servidor (por ejemplo `http://192.168.1.10:4533`; si pegas la dirección de la web de Navidrome, el `/app` se quita solo), tu usuario y contraseña, y toca **Conectar**. Share los prueba contra el servidor.
3. Escanea el QR desde **Sound3DS → Configuración → Recibir desde el PC**.

La consola nunca recibe tu contraseña, solo el token de Subsonic (`md5(contraseña + sal)`), por un enlace de un solo uso que vence en 10 minutos. Si escribes `localhost`, Share lo cambia por la IP del PC para que la consola llegue. Para usar el servidor fuera de casa, conecta la dirección que publiques con **HTTPS** (un proxy inverso o un túnel) o por una VPN; evita exponerlo por HTTP sin cifrar.

## 🎵 Conectar Bandcamp (experimental)

El botón **Conectar Bandcamp** funciona como el de SoundCloud: se abre la página oficial de inicio de sesión de Bandcamp en una ventana aparte y el QR lleva la sesión a la consola, donde la pestaña del medio de la tarjeta Bandcamp pasa a ser **Tu colección**. Tu contraseña nunca pasa por Share. **Es experimental**: en nuestras pruebas la colección apareció vacía, así que puede no funcionarte. Sin cuenta, Bandcamp en Sound3DS igual sirve para buscar y para Descubrir.

---

## 💿 Álbumes, carátulas y etiquetas

Sound3DS ordena tu música local por la **etiqueta de álbum** de cada canción, no por carpetas. Sound3DS Share te deja dejarlo bien antes de enviar.

**Se detecta solo:**
- Título, artista, álbum, artista del álbum y número de pista desde las etiquetas ID3.
- La carátula incrustada en la canción. Si no trae, se usa `cover.jpg`, `folder.jpg` o `front.jpg` de su carpeta.
- Si falta el título o el artista, se toman del nombre del archivo (`01. Artista - Título.mp3`).

**Puedes cambiar:**
- **Nombre del álbum** y **artista del álbum**: se aplica a todas las canciones del álbum. Si escribes el nombre de otro álbum de la lista, se juntan.
- **Número, título y artista** de cada canción, directamente en la tabla.
- **Mover a**: pasa una canción a otro álbum de la lista o a uno nuevo.
- **Carátula**: toca el recuadro para elegir una imagen (JPG o PNG). Si un álbum no tiene carátula, el recuadro sale naranja. Si sus canciones traen carátulas distintas, toca el aviso **unificar** para usar la principal en todas.

Las canciones del PC **no se modifican**. Al enviarlas se les pone una etiqueta nueva con lo que ves en pantalla y la carátula reducida a 500 px, el tamaño que mejor maneja la consola. En la consola se guardan como `Artista - Título.mp3`.

Se pueden enviar archivos `.mp3`, `.aac` y `.flac`, que son los que reproduce Sound3DS. Los **FLAC** conservan sus propias etiquetas (comentarios Vorbis y carátula) en lugar de una ID3, y los de más de 48 kHz (hi-res de 88,2/96/176,4/192 kHz) se **convierten a 16-bit / 44,1 o 48 kHz** antes de enviarlos: una Old 3DS no alcanza a decodificar 192 kHz en tiempo real y la consola sale a unos 32,7 kHz de todos modos, así que suenan igual, pesan unas 5 veces menos y gastan menos batería. Las copias convertidas se guardan, así que reenviarlas es instantáneo.

---

## 🎮 Sound3DS QR en la consola

- La imagen de la cámara se ve en la pantalla de arriba con un visor. Al reconocer el código, las esquinas se ponen verdes.
- Mientras descarga, arriba se ve el avance total, la canción actual, MB y velocidad. Abajo, la lista con el estado de cada canción.
- **(B)**: cancela la descarga. **HOME** funciona mientras descarga y cerrar la tapa no la corta.
- **(A)**: escanea otro QR al terminar. **START**: sale.
- Las canciones que ya estaban en la SD se saltan.
- Usa el mismo idioma que elegiste en Sound3DS (inglés o español).

El QR también puede ser directamente la URL de un `.mp3`/`.aac`/`.flac`, o la de una lista de texto con una URL por línea.

---

## 🛠️ Problemas comunes

| Problema | Qué revisar |
|---|---|
| La consola lee el QR pero no descarga | Que el PC y la consola estén en la **misma red Wi-Fi** y que el firewall permita Sound3DS Share (en Windows, "Redes privadas"). Algunos routers de invitados aíslan los dispositivos entre sí. |
| El PC tiene varias redes (VPN, Tailscale, cable + Wi-Fi) | Arriba, junto al interruptor del servicio, elige la dirección IP de la red de tu casa y genera el QR de nuevo. |
| La cámara no reconoce el código | Acércate o aléjate un poco, evita reflejos en la pantalla del PC y sube el brillo. |
| No aparece la ventana | La app abre tu navegador en `http://127.0.0.1:8764`. Puedes abrir esa dirección a mano. |

**Puertos:** la interfaz usa `127.0.0.1:8764` y solo es accesible desde tu PC, porque permite explorar tus archivos. La consola se conecta al puerto `8765` (o al siguiente libre), que solo entrega las canciones de la lista.

---

## 🔧 Compilación

### PC
Desde el código, con Python 3.9 o más nuevo:
```bash
cd pc
pip install -r requirements.txt
python3 sound3ds_share.py
```

Ejecutables (requieren `podman`):
```bash
./pc/build_linux.sh     # pc/dist/linux/Sound3DS-Share (compilado sobre Debian 11, glibc 2.31)
./pc/build_windows.sh   # pc/dist/windows/Sound3DS-Share.exe (Python para Windows bajo Wine)
./pc/build_windows7.sh  # pc/dist/windows7/Sound3DS-Share-Win7.exe (Python 3.8, para Windows 7)
```

### Consola
Con la imagen de devkitARM en `podman`:
```bash
./3ds/build.sh          # 3ds/sound3ds-qr.3dsx
./3ds/build_cia.sh      # 3ds/sound3ds-qr.cia (requiere makerom y bannertool)
```
`build_cia.sh` busca las herramientas en `~/.local/share/3ds-tools`. Puedes cambiar la ruta con `CTR_TOOLS_DIR`, o indicar cada una con `MAKEROM` y `BANNERTOOL`.

### Estructura
```
pc/                 Sound3DS Share (Python: servidor + interfaz web en pc/web)
3ds/                Sound3DS QR (C, libctru + citro2d)
  source/camera.c   captura continua de la cámara en su propio hilo
  source/job.c      lectura de la lista y descargas con libcurl
  source/ui.c       interfaz de ambas pantallas
  source/quirc/     decodificador de QR (licencia ISC)
docs/               imágenes de este README
```

---

## 🤖 Uso de IA

Sí, Sound3DS Share (igual que [Sound3DS](https://github.com/PeppiDev/sound3ds)) se desarrolló con IA (Claude). No lo escondo, y aquí está cómo.

No fue *vibe coding* (pedirle cosas a un chat y pegar lo que salga). Se trabajó con **desarrollo guiado por especificaciones** (SDD, *spec-driven development*):

1. **Primero la especificación.** Cada función parte de un documento: qué debe hacer, por qué, qué límites tiene (la CPU y la memoria de una Old 3DS, un formato, un servicio) y cómo se sabe que está terminada. El diseño, el alcance y lo que *no* se hace los decido yo.
2. **La IA implementa contra esa especificación**, en Python en el PC y en C con devkitPro en la consola, las mismas herramientas que usa cualquier homebrew.
3. **Se verifica.** Primero con pruebas automáticas en el emulador (Azahar) y después en consolas reales: Old 2DS, New 3DS XL y New 2DS XL. Nada sale en una versión sin funcionar en hardware.
4. **Manda lo que dice el hardware.** Varias decisiones salieron de medir en la consola y no de la teoría: el botón de los audífonos se encontró leyendo los registros del códec en una 2DS, los FLAC de 192 kHz se descartaron porque una Old 2DS no alcanza a decodificarlos, y un cuelgue al adelantar se encontró y se corrigió en la consola.

La IA escribe la mayor parte del código; las decisiones, las pruebas y la responsabilidad por lo que se publica son mías. Si algo falla, abre un issue: lo voy a leer yo.

<details>
<summary>Si llegaste hasta aquí solo para ver si se usó IA</summary>

<br>

Entonces esta parte es para ti. Si tu revisión de este proyecto empezó y terminó en esta sección, no revisaste el proyecto: revisaste una palabra. Si descartas una app, un homebrew o cualquier código apenas lees "IA", te invito a revisar ese criterio, porque un criterio que cabe en un Ctrl+F no es un criterio, es un filtro. Juzgar un programa por cómo se escribió y no por lo que hace es como juzgar un libro por la máquina de escribir con que se escribió. Es muy probable que ya uses software hecho en parte con IA; la diferencia es que aquí te lo dijeron.

La pregunta útil no es "¿se usó IA?", sino: ¿funciona?, ¿es estable?, ¿respeta a quien lo usa?, ¿su código está abierto para revisarlo? Todo Sound3DS Share está en este repositorio. Léelo, pruébalo en tu consola y critícalo por lo que encuentres. Esa crítica sí me sirve. "AI slop", en cambio, no es una crítica: es la forma más rápida de opinar sobre algo sin haberlo abierto.

La 3DS lleva años sin soporte oficial. Lo que la mantiene viva es gente haciéndole cosas nuevas, con las herramientas que tenga a mano. Comentar "AI slop" bajo el trabajo de otro todavía no ha mantenido viva ninguna consola. Si de verdad te importa la calidad del homebrew, el repositorio acepta issues y pull requests; eso sí, cuesta un poco más que un comentario.

</details>

## 🙌 Créditos

- [quirc](https://github.com/dlbeer/quirc) (ISC) para leer los códigos QR en la consola.
- [mutagen](https://github.com/quodlibet/mutagen), [Pillow](https://python-pillow.org), [python-qrcode](https://github.com/lincolnloop/python-qrcode), [certifi](https://github.com/certifi/python-certifi), [NumPy](https://numpy.org), [soundfile](https://github.com/bastibe/python-soundfile) (libsndfile) y [soxr](https://github.com/dofuuz/python-soxr) en el PC.
- [devkitPro](https://devkitpro.org) (libctru, citro2d, libcurl) para la app de la consola.

## 📄 Licencia

Sound3DS Share y Sound3DS QR se publican bajo la [licencia MIT](LICENSE). quirc (en `3ds/source/quirc/`) mantiene su licencia ISC.
