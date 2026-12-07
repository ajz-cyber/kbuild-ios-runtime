# Procedimiento de pruebas F1–F4

Se ejecuta con **Actions → kbuild-ios-runtime → Run workflow**. Cada fase falla en rojo si
no cumple su criterio, y sube sus logs aunque falle.

| Fase | Criterio de aprobación | Evidencia (artefacto) |
|---|---|---|
| F1 compilación | `toolchain build` y los dos `xcodebuild` terminan sin error; `otool -l` (LC_BUILD_VERSION / LC_VERSION_MIN_IPHONEOS) muestra iOS en `device` e IOSSIMULATOR en `simulator`; `otool -L` solo lista librerías del sistema | `f1-logs`, `f1-runtime` (zips, `manifest.json`, `versions.txt`, `SHA256SUMS`, `LICENSES.zip`) |
| F2 KivyMD real | el proyecto A imprime `KBUILD_IOS_OK A`: árbol KivyMD, tema Material You, campo+botón cambian el texto, diálogo abierto, snackbar, tema oscuro, captura | `f2-f3-evidence`: `f2_console.log`, `kbuild_report.json`, `f2_simulator_A.png` |
| F3 inventario | lista real de módulos que importan o no en iOS | `f3_modules.txt` |
| F4 mismo ejecutable | `inject.py` (Linux) no toca el ejecutable; en macOS el SHA-256 sin firma de A y B es idéntico **y** B arranca en el simulador (`KBUILD_IOS_OK B`, reporte escrito por la app, captura) | `f4-injected`, `f4-evidence`: `f4_same_executable.txt`, `f4_console.log`, `kbuild_report_B.json`, `f4_verdict.txt`, `f4_simulator_B.png` |

Antes de usar la Mac: `scripts/test_local.sh` valida A y B en Linux.

Pendiente y **no garantizado**: F5 (firma fuera de macOS) y F6 (instalación en iPhone real).
