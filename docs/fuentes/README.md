# Fuentes de la documentación

Todo lo visual del repositorio (capturas, portada, guías en PDF y video) se genera con los scripts de esta carpeta, igual que en Arcanum. Nada se edita a mano: si cambia la pantalla, se vuelve a correr la cadena y el material queda al día.

## Requisitos

- Go 1.26, poppler-utils y Tesseract con español (los mismos que para correr Factorum desde el código).
- PostgreSQL (para la demo local) o Docker (para la variante en contenedores).
- Node 22 con Playwright al alcance de `require` (`npm install -g playwright` con `NODE_PATH`, o la ruta en `PLAYWRIGHT_MODULE`), y el repositorio de [Arcanum](https://github.com/diegoparras/arcanum) al lado (o `ARCANUM_DIR`) con sus dependencias instaladas: las facturas de la demo salen de su modelo de PDF «ARCA», como las de `testdata/`.
- Python 3.11 o superior con:

```bash
pip install playwright pillow numpy scipy pypdf imageio-ffmpeg
python -m playwright install chromium
```

`imageio-ffmpeg` trae su propio ffmpeg: si ya tenés uno en el `PATH`, se usa ese. Si Playwright no puede bajar su Chromium, cualquier Chromium sirve con `CHROMIUM_PATH=/ruta/a/chrome`.

## La cadena, en orden

| Paso | Comando | Produce |
|---|---|---|
| 1. Demo con datos ficticios | `bash docs/fuentes/demo/demo.sh up` | Factorum en `http://localhost:18970` |
| 2. Capturas | `COMPROBANTES=/tmp/factorum-demo/comprobantes python docs/fuentes/capturas/capturas.py` | `docs/media/capturas/*.png` |
| 3. Portada | `python docs/fuentes/portada/portada.py` | `docs/media/portada.png` y `docs/media/social.jpg` |
| 4. Guías | `python docs/fuentes/guias/guias.py` | `docs/guias/factorum-guia-instalacion.pdf` y `docs/guias/factorum-guia-uso.pdf` |
| 5. Video | `python docs/fuentes/video/video.py` | `docs/media/factorum.mp4` (60 s, 1080p, con música) |
| 6. Versión web y adelanto | `python docs/fuentes/video/web.py` y `python docs/fuentes/video/adelanto.py` | `docs/media/factorum-web.mp4` y `docs/media/adelanto.gif` |
| 7. Apagar la demo | `bash docs/fuentes/demo/demo.sh down` | |

Los pasos 3 a 6 usan las capturas del paso 2. Las guías toman la versión del CHANGELOG (o la que se les pase como argumento). `comun.py` tiene lo que comparten los scripts de Python: las rutas, cómo abrir Chromium en castellano de Argentina (así las fechas de los formularios salen 25/11/2026) y dónde está ffmpeg.

### La demo es inofensiva por diseño

`demo/demo.sh` compila Factorum con el código del repo, crea una base nueva (`factorum_demo`) en el Postgres que le digas y carga un estudio inventado. Con el Postgres de desarrollo:

```bash
DEMO_PG=postgres://factorum@localhost:5433 DEMO_PG_OPC=host=/tmp bash docs/fuentes/demo/demo.sh up
```

- **Los datos son de fantasía** (`demo/datos.js`): un estudio, tres clientes (una panadería, una ferretería y una arquitecta), quince proveedores y sus compras de octubre y noviembre de 2026. Los CUIT tienen dígito verificador válido pero están en rangos que ARCA todavía no asignó (sociedades 30-8x, 30-9x, 33-8x, 33-9x; personas con DNI de 77 u 88 millones), así que no son de nadie. Los CAE son inventados y los emails son de `estudio.example`, un dominio reservado que no existe.
- **Los comprobantes se arman en el momento** (`demo/generar.js`): las facturas en PDF con el modelo de Arcanum, una factura fotografiada con el celular, tres tickets fotografiados y un despacho de importación. Hay casos para cada pantalla: un emisor apócrifo, un PDF adulterado (el texto dice diez veces lo que dice el QR), una factura que no cierra, otra que ARCA no reconoce, una en dólares, una que llega después de presentar su mes y tres que el cliente no mandó.
- **Nada sale a internet.** `demo/arcanum-falso.js` contesta como Arcanum (constatación, apócrifos, padrón, Mis Comprobantes recibidos y emitidos, el pase de la suite) con los datos de `datos.js`, y `demo/ia-falsa.js` imita la lista de modelos de Ollama para que la sección IA se vea configurada; los dos escuchan solo en `127.0.0.1`. La demo carga todo sin IA y Factorum no queda configurado con nada de afuera: ni ARCA, ni R2, ni correo, ni canales.
- **`demo/demo.js` carga todo por la API**, como lo haría una persona: el primer superadmin, la configuración, una persona de cada rol, los lotes, el Libro IVA de octubre presentado, un lote en la papelera y una copia de seguridad. Después, `demo/envejecer.sql` reparte la fecha de carga a lo largo del mes, para que Inicio se vea como un mes de trabajo y no como una carga de un solo día.

Usuarios (todos con la contraseña `Demo-Factorum-2026`, solo para esta instancia descartable): `valeria@estudio.example` (superadmin), `martin@estudio.example` (admin), `julieta@estudio.example` (usuario, con la panadería y la ferretería) y `tomas@estudio.example` (lectura, con la arquitecta).

**Nunca corras `capturas.py` contra una instalación real**: las capturas se publican.

### La demo con Docker

`demo/docker-compose.demo.yml` levanta lo mismo en contenedores: Postgres, el Arcanum y la IA de mentira, Factorum construido con el código del repo (con `dns: 127.0.0.1`: resuelve los otros servicios de la demo y ningún nombre de internet) y un servicio `sembrar` que corre `demo.js`. Los pasos están al principio del archivo.

### Capturas

`capturas/capturas.py` entra como superadmin con una ventana de 1440 × 900 a doble densidad y recorre las pantallas en tema claro (y algunas en oscuro): Inicio, Cargar facturas (con archivos elegidos), la revisión del PDF adulterado, Comprobantes, Verificar (con el emisor apócrifo), Libro IVA Digital, Conciliación, Configuración (con y sin la guía), el buscador, la papelera, Usuarios, Resumen, Lotes y Conectar; y el celular a 390 × 844. Corta las animaciones para que cada captura salga igual y guarda cada una con 256 colores, que en una interfaz plana no se nota y pesa la tercera parte. Con `--solo inicio,revision` se rehacen algunas.

### Video y música

El video dura 60 s, con ritmo de tráiler: el caos de fin de mes, el logo, «Lo lee solo» (QR, texto, OCR, IA), los controles y el adulterado, la constatación con ARCA a través de Arcanum, un montaje de cinco pantallas, «Tus datos. Tu servidor.» con tres cifras y el cierre con Factorum y Arcanum.

- `video/grilla.js` es la grilla de tiempos, definida una sola vez: dónde empieza cada escena y qué tan fuerte es el golpe del corte. La usan las dos partes: `video.html` para las escenas y `musica.py` para los golpes. Todo cae en tramos de 2 s, que en las tres músicas son un compás, así que cada corte cae en un tiempo fuerte cualquiera sea la música.

| Segundo | Escena | Golpe |
|---|---|---|
| 0 | Fin de mes: los papeles llegan de todos lados | |
| 4 · 6 | Cada CAE, uno por uno · El Libro IVA, a mano | chico |
| 8 | Hasta ahora. (subida y silencio) | chico |
| 10 | FACTORUM | grande |
| 14 | Lo lee solo: QR y texto; una foto, con OCR | mediano |
| 20 | Controla como un contador (y encuentra el adulterado) | mediano |
| 24 | Constata con ARCA, a través de Arcanum (válida, apócrifo, desconocida) | mediano |
| 28 · 30 · 32 · 34 · 36 | Montaje: revisión, Libro IVA, conciliación, buscador, celular | mediano y chico |
| 38 | Tus datos. (subida y silencio) | chico |
| 40 | Tus datos. Tu servidor. | grande |
| 44 | 15 ms · 1.000 facturas en 27 s · 0 IA obligatoria | mediano |
| 48 | Cierre: Factorum · Arcanum · Suite Escriba y la dirección del repositorio | grande |

- `video/video.html` dibuja cada escena en función del tiempo (`window.render(t)`), así cada cuadro es determinista. Abierto en el navegador, `video.html?t=31` muestra ese segundo y `video.html?play` lo reproduce en tiempo real (sin sonido).
- `video/musica.py` sintetiza la banda sonora desde cero, sin samples ni licencias de terceros, con los instrumentos de `video/orquesta.py`: cuerdas, metales y coro como secciones de varias voces desafinadas (sierras de banda limitada, filtro con envolvente, vibrato), piano con parciales que se apagan cada uno a su ritmo, timbales y taikos con la altura que cae y ruido filtrado, una sala de 2,3 a 3 s por convolución, compresión suave del bus y un limitador de pico verdadero. Hay tres músicas, las tres orquestales de tráiler y bien distintas:
  - **A, «Tema heroico»** (`--variante a`): Do menor, 12/8 con la negra con punto a 120. Un motivo de cuatro notas (do-re-mib-lab) que el piano dice solo en el caos, las cuerdas repiten sobre un galope de corcheas y las trompas toman en el clímax, sobre i-VI-III-VII; termina en Do mayor, luminoso, con el logo.
  - **B, «Pulso y tensión»** (`--variante b`): Mi menor, 4/4 a 120, más de tráiler de tecnología. Un reloj col legno en el caos, ostinato de cuerdas en semicorcheas staccato, taikos, «braams» graves en cada golpe, subidas con un tiempo de silencio antes de los golpes grandes, un coro «aah» con formantes en el clímax y un final con un mi grave y notas de piano que caen.
  - **C, «Emotivo y grande»** (`--variante c`): Re mayor, negra a 60. Empieza íntimo, con piano en mucha sala y cuerdas suaves; crece despacio (celli, violines, trompas, timbales) hasta el clímax con toda la orquesta y el coro, y el final respira con el piano solo.
- Las tres salen a −14 LUFS integrados con los picos verdaderos debajo de −1 dBTP. `python musica.py --variante b --medir` genera una y la mide: sonoridad, pico, muestras recortadas, nivel y espectro por tramo, y a cuántos milisegundos del corte cae cada golpe.
- `video.py` junta las dos cosas: captura los cuadros con Chromium, los codifica con ffmpeg (H.264) y les pone la música (AAC). La que va en `docs/media` es la de `VARIANTE` en `video.py` (hoy, la B, la que eligió Diego). Para elegir otra: `python video.py --variante a`; para probar las tres sin capturar tres veces, `python video.py otra.mp4 --variante b --reusar` usa el video mudo de la vez anterior.
- Para revisar escenas sin renderizar todo: `python video.py --cuadros 11.5,29,46` guarda esos segundos como `cuadro-*.png` en esta carpeta (git los ignora).

### Video en el README

GitHub solo reproduce dentro del README los videos subidos como adjunto, de hasta 10 MB. `video/web.py` arma esa versión (720p, unos 9 MB, con el logo como primer cuadro para que la vista previa no quede negra) en `docs/media/factorum-web.mp4`; con `--video` toma otro 1080p (por ejemplo, el de otra música). Se arrastra el archivo a un comentario de GitHub sin publicarlo, y el enlace `https://github.com/user-attachments/assets/...` que devuelve va solo en una línea del README, en lugar del adelanto animado (hoy el README muestra `adelanto.gif` con un enlace al mp4 de 1080p).

### Adelanto animado

```bash
python docs/fuentes/video/adelanto.py
```

Toma un tramo del video (por defecto, el montaje de pantallas) y lo convierte en GIF con paleta optimizada.

### Portada

`portada/portada.html` es la portada (1280 × 640, a doble densidad, con la captura de la revisión); `portada.py` la imprime en `docs/media/portada.png` y arma `docs/media/social.jpg`, la vista previa para compartir el repositorio (GitHub, Settings, Social preview).

### Guías en PDF

`guias/instalacion.html` y `guias/uso.html` son el contenido; `guias/guia.css`, el diseño (A4, tapa, capítulos, avisos), con el petróleo de Factorum. `guias.py` pasa las capturas a JPEG livianos, imprime la tapa y el cuerpo por separado con Chromium (el cuerpo lleva encabezado y número de página) y los une con pypdf.
