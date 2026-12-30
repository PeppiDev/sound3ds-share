# Historial de cambios

## [1.4.0] - 2026-12-30

### Sound3DS Share (PC)
- **Preparar biblioteca**: con la tarjeta SD de la consola en el PC, al abrirla en el explorador aparece un botón que lee toda la música y deja lista la biblioteca de Local. La consola la muestra apenas se abre, sin leer las canciones una por una. No cambia ni mueve ninguna canción. Necesita Sound3DS 1.1.0; las versiones anteriores la ignoran y leen la música como siempre.

## [1.3.0] - 2026-12-25

### Sound3DS Share (PC)
- **Letras**: con cada canción se envía su letra como `.lrc`, si tiene una junto al archivo o guardada en sus etiquetas (antes se perdía al enviar). La casilla **Buscar las letras en internet** (desmarcada) busca en [LRCLIB](https://lrclib.net) las que falten o no tengan tiempos; envía a ese sitio el título, el artista, el álbum y la duración. Sirve también para canciones que ya están en la consola. Necesita Sound3DS 1.0.0; las versiones anteriores las ignoran.
- **Preparar también para el modo segundo plano**: casilla (desmarcada) para enviar, junto con cada `.mp3` o `.flac`, una versión liviana que Sound3DS 1.0.0 usa para seguir tocando dentro de los juegos. El PC la convierte en segundos; una 2DS tarda mucho más. Ocupa unos 2,6 MB por minuto en la SD y no aparece en la biblioteca. Si la canción ya está en la consola, se envía solo la versión liviana. Los `.aac` se convierten en la consola.
- **macOS** (desde el código, con `bash pc/run_mac.sh`; sin ejecutable todavía): **Conectar SoundCloud** y **Conectar Bandcamp** encuentran Chrome, Edge, Brave, Chromium y Vivaldi en Aplicaciones, la interfaz se abre como ventana propia, cerrar la ventana de inicio de sesión cancela la conexión y los discos externos aparecen en la barra lateral. Aún sin probar en un Mac real.
- Los nombres largos con tildes o letras japonesas ya no pierden la extensión en la consola.

## [1.2.1] - 2026-11-15

### Sound3DS Share (PC)
- **Radios por internet**: se pueden elegir y enviar playlists `.m3u`/`.m3u8` con direcciones `http(s)://` (las que solo traen rutas del PC se ignoran). Aparecen en el álbum **Radios** y se envían tal cual; Sound3DS 0.9.0 las guarda en `sdmc:/3ds/sound3ds/playlists/`.
- **Conectar SoundCloud** volvía a fallar porque SoundCloud cambió el `client_id` público de su web y el de Share quedó revocado (401 al validar la cuenta). Ahora parte con el actual y, si vuelve a cambiar, busca el nuevo en los scripts de soundcloud.com y reintenta.
- **Windows 7**: nuevo ejecutable `Sound3DS-Share-Win7.exe` (Python 3.8, 32 bits; script `pc/build_windows7.sh`). Para **Conectar SoundCloud** necesita Chrome 109, el último para Windows 7; sin él la interfaz se abre en el navegador predeterminado. La búsqueda de navegador también mira `Archivos de programa` de 64 bits desde un ejecutable de 32 bits.

## [1.2.0] - 2026-10-24

### Sound3DS Share (PC)
- **Conectar servidor** (Navidrome, Airsonic, Gonic… con la API de Subsonic): se escribe la dirección, el usuario y la contraseña, Share los prueba contra el servidor y muestra un QR de un solo uso (vence en 10 minutos). La consola recibe la dirección, el usuario y el token de Subsonic (`md5(contraseña + sal)`), nunca la contraseña. `localhost` se cambia por la IP del PC y se quitan `/app` o `/rest` del final de la dirección. Los errores se explican: datos incompletos, sin conexión, usuario o contraseña rechazados, o un servidor que no es Subsonic.
- **FLAC**: se pueden elegir y enviar `.flac`. Se leen sus etiquetas Vorbis y su carátula, y se envía una copia con las etiquetas y la carátula elegidas en la app (Sound3DS lee las etiquetas propias de FLAC, no ID3). Los FLAC de más de 48 kHz se convierten a FLAC de 16 bits a 44,1 o 48 kHz con soundfile (libsndfile) y soxr, con dither: en la 3DS suenan igual y pesan unas 5 veces menos. Las copias quedan en una carpeta temporal y se reutilizan; la consola espera mientras se prepara cada una.
- **Conectar Bandcamp** (experimental): inicio de sesión en la página oficial de Bandcamp, como con SoundCloud, y un QR de un solo uso que lleva la sesión a la consola para la pestaña Tu colección. La sesión se valida con Bandcamp antes de mostrar el QR. En las pruebas la colección apareció vacía.
- El ejecutable trae NumPy, soundfile y soxr (el de Linux pasa de unos 15 MB a 34 MB).

## [1.1.0] - 2026-10-19

### Sound3DS Share (PC)
- **Conectar SoundCloud**: botón en la barra superior. Abre la página oficial de inicio de sesión en una ventana aparte (Edge, Chrome, Chromium o Brave con un perfil temporal), detecta solo cuando el usuario entra (con Google, Apple o verificación en dos pasos) y muestra un QR para la consola. La contraseña nunca pasa por la app.
- La sesión se lee por el protocolo de depuración del navegador, sin dependencias nuevas. Al terminar se cierra la ventana y se borra el perfil temporal; los tokens quedan solo en memoria.
- El QR lleva un enlace de un solo uso (código aleatorio de 128 bits) que vence en 10 minutos; nunca lleva el token.
- Antes de iniciar sesión se muestra la advertencia de seguridad sobre guardar la sesión en la SD.
- Opción avanzada, oculta en Configuración, para pegar el token a mano si no hay un navegador compatible.
- Linux: el ejecutable trae sus propios certificados (certifi) para las conexiones HTTPS con SoundCloud; antes fallaban en distribuciones que no guardan los certificados donde Debian (Fedora, Nobara, Arch...).
- Las instrucciones indican escanear desde **Sound3DS > Configuración > Recibir desde el PC**, que reemplaza a Sound3DS QR (la app aparte sigue funcionando).

### Sound3DS QR (consola)
- Reconoce el QR de **Conectar SoundCloud**: baja la cuenta del enlace de un solo uso y la guarda en `sdmc:/3ds/sound3ds/account.json` (escrita a un temporal y luego renombrada, solo con los campos conocidos y la hora de la consola). Muestra "Cuenta conectada" con el usuario y, una vez, la advertencia de seguridad. Si el QR ya se usó o venció lo explica y no toca la cuenta guardada.

## [1.0.0] - 2026-10-18

Primera versión pública.

### Sound3DS Share (PC)
- Interfaz gráfica para Linux y Windows: explorador de archivos con accesos a Música, Descargas, Escritorio y discos, filtro, selección múltiple y "+ carpeta".
- Canciones agrupadas por álbum según su etiqueta, con carátula incrustada o de la carpeta (`cover.jpg`, `folder.jpg`, `front.jpg`).
- Edición de álbum, artista del álbum, número, título y artista; mover canciones entre álbumes; elegir o unificar carátulas.
- Al enviar, cada canción lleva una etiqueta ID3v2.3 nueva con la carátula reducida a 500 px; los archivos del PC no se modifican.
- QR con el avance de cada descarga en vivo, selector de red si el PC tiene varias e interruptor del servicio.
- Interfaz en español e inglés.
- Ejecutable único: Linux (glibc 2.31 o más nueva) y Windows 10/11.

### Sound3DS QR (consola)
- La cámara captura en su propio hilo y se relanza sola si se detiene, así la imagen no se queda pegada.
- Lectura del QR en segundo plano, también de códigos en espejo.
- Descargas en segundo plano con avance total, por canción, MB y velocidad; (B) cancela, HOME funciona y cerrar la tapa no corta la descarga.
- Nueva interfaz con visor animado, pasos, lista de descargas y resumen.
- Usa el idioma elegido en Sound3DS.
