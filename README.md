# kbuild-ios-runtime

Plantilla iOS de KBuild: Python 3.11 + Kivy + KivyMD compilados **una vez** en macOS
(GitHub Actions) para que KBuild reutilice el mismo ejecutable con cualquier proyecto.

| Fase | Job | Dónde | Qué demuestra |
|---|---|---|---|
| F1 | `build` | macOS | compila con kivy-ios y crea `KBuild.app` para **iPhone real** (`iphoneos`) y **simulador** (`iphonesimulator`) por separado |
| F2 | `test-a` | macOS | el proyecto A usa KivyMD de verdad (campo, botón, diálogo, snackbar, tema oscuro) + captura |
| F3 | `test-a` | macOS | inventario real de módulos (`f3_modules.txt`) |
| F4 | `inject` + `test-b` | Linux + macOS | el proyecto B (Kivy puro, .kv, imagen, sonido, JSON, paquete propio) entra en la **misma** plantilla sin compilar, y el ejecutable es idéntico byte a byte (sin contar la firma) |

## Cómo funciona la plantilla

`YourApp/main.pyc` es un lanzador fijo (`launcher/main.py`). El proyecto del usuario va
como código fuente en `YourApp/app/` (main.py, .kv, assets…), y el lanzador lo ejecuta.
Cambiar el proyecto = cambiar esa carpeta; el ejecutable no se toca.

## Qué NO incluye

Nada del SDK de iOS, de Xcode ni frameworks del sistema de Apple. Solo lo que compila
kivy-ios (licencias en `LICENSES.zip`) y el registro de versiones y SHA-256 (`manifest.json`,
`SHA256SUMS`).

## Pendiente (no garantizado)

- F5: firmar fuera de macOS. F6: instalar en un iPhone real.

Librerías compatibles y las que necesitan receta nativa: `docs/LIBRERIAS.md`.
