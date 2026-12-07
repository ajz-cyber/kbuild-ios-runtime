# Librerías en la plantilla iOS de KBuild

Regla de fondo: en iOS **no se puede cargar código nativo nuevo** después de firmar
(App Store y firma normal lo prohíben, y la plantilla no recompila). Por eso:

- **Python puro** → se copia junto al proyecto (en `YourApp/app/` o en `site-packages`) y
  funciona **sin recompilar** la plantilla.
- **Con C/C++/Cython/Rust** → necesita una **receta de kivy-ios** compilada en macOS, y por
  tanto **otra versión de la plantilla** (otro F1).

El inventario real, medido dentro del simulador, está en `f3_modules.txt` (artefacto
`f2-f3-evidence`). Esta tabla resume ese inventario y lo que hay que hacer con lo demás.

## Incluidas en la plantilla (compiladas o instaladas en F1)

| Librería | Versión | Tipo | Cómo entra |
|---|---|---|---|
| Python | 3.11.6 | nativo | receta `python3` |
| Kivy | la de kivy-ios 2025.5.17 | nativo | receta `kivy` (SDL2) |
| Pillow | 8.2.0 | nativo | receta `pillow` |
| pyobjus | de la receta | nativo | receta `pyobjus` (acceso a APIs de iOS desde Python) |
| pixman 0.42.2 | — | nativo | receta propia de KBuild (`recipes/pixman`) |
| cairo 1.16.0 (solo superficies de imagen) | — | nativo | receta propia de KBuild (`recipes/cairo`) |
| pycairo 1.23.0 | — | nativo | receta propia de KBuild (`recipes/pycairo`) |
| KivyMD | 2.0.1.dev0 (git 19995ff) | puro | `toolchain pip` |
| materialyoucolor | 3.1.0 | puro (modo `MYCP_PURE_PYTHON`) | `toolchain pip` |
| materialshapes 0.3, asynckivy 0.6.4, asyncgui 0.6.3 | — | puro | `toolchain pip` |
| requests 2.34.2, urllib3 2.8.0, idna 3.21, certifi 2026.11.20, chardet 7.7.0 | — | puro | `toolchain pip` |
| plyer | 2.1.0 | puro | `toolchain pip` (las funciones que tenga para iOS) |

Sobre cairo: KivyMD 19995ff importa `materialshapes`, que dibuja las formas (FitImage,
LoadingIndicator, el efecto al pulsar) con pycairo. kivy-ios no tiene receta de cairo, así que
KBuild trae tres recetas propias. Solo se compila el motor de imagen de cairo (sin Quartz,
FreeType, PNG, PDF, PS ni SVG), que es lo que usa materialshapes. En Android KBuild usa las
recetas de p4a para lo mismo.

Sobre materialyoucolor: la receta de kivy-ios trae la 2.0.9, pero KivyMD 19995ff necesita la
3.0.3 o superior (`dynamiccolor.color_spec`). Se usa la 3.1.0 sin su extensión C++, así que
**no** está `ImageQuantizeCelebi`, que saca el color del tema a partir de una imagen o del fondo
de pantalla. Los temas Material You por color base funcionan (probado en F2).

## Funcionan sin recompilar (Python puro)

Cualquier librería que sea solo `.py`, por ejemplo: `websockets`, `httpx` (sin extras
nativos), `pyyaml` en modo puro, `beautifulsoup4`, `python-dateutil`, `pytz`, `six`,
`attrs`, `toml`/`tomli`, `jinja2` (con `markupsafe` en su versión pura), `paho-mqtt`.
Hay que comprobar cada una con el inventario y que **no** traiga `.so` ni extensiones
opcionales que se activen solas.

Medido en el simulador (ejecución 47755232791, `f3_modules.txt`):

- **Sí importan:** `ssl`, `sqlite3`, `ctypes`, `hashlib`, `zlib`, `bz2`, `json`, `decimal`,
  `asyncio`, más todo lo de la tabla de arriba (incluido `cairo`).
- **No están:** `lzma` (kivy-ios no compila `_lzma`), `tkinter`, `numpy` (hay receta, no va
  en esta plantilla), `websockets` (es puro: basta copiarlo junto al proyecto), y
  `android`/`jnius`, que son solo de Android. En iOS el equivalente es `pyobjus`.

## Necesitan receta nativa (otra plantilla)

| Librería | ¿Receta en kivy-ios 2025.5.17? |
|---|---|
| numpy | sí (`numpy`) |
| matplotlib | sí (`matplotlib`, con kiwisolver, freetype, libpng) |
| ffpyplayer (vídeo) | sí (`ffpyplayer`, `ffmpeg`) |
| audiostream | sí |
| pycryptodome / cryptography | solo `pycrypto` (antigua); `cryptography` no (Rust) |
| pyzbar / lector de códigos | sí (`zbarlight`, `libzbar`) |
| netifaces, kiwisolver, pyyaml con C | sí |
| pandas, scipy, opencv, pydantic-core, orjson, lxml | **no**: habría que escribir la receta |
| tensorflow, torch | no es viable en esta plantilla |

Recetas disponibles en kivy-ios 2025.5.17 (de `manifest.json`): audiostream, click,
curly, cymunk, ffmpeg, ffpyplayer, flask, freetype, itsdangerous, jinja2, kivent_core,
kivy, kiwisolver, libcurl, libffi, libjpeg, libpng, libzbar, markupsafe, materialyoucolor,
matplotlib, netifaces, numpy, openssl, photolibrary, pillow, plyer, py3dns, pycrypto,
pykka, pyobjus, python3, pyyaml, sdl2 (+image/mixer/ttf), sdl3 (+image/mixer/ttf),
werkzeug, zbarlight.

## Lo que esto significa para KBuild

KBuild (Android) puede revisar el proyecto antes de empaquetar para iOS. Si encuentra un
`import` de una librería con código nativo que la plantilla no trae, debe avisar de que
hace falta otra plantilla compilada en macOS, en vez de generar una app que se cierra
al abrir.
