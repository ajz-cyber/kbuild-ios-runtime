#!/usr/bin/env bash
# Comprueba en Linux/PC (sin iOS) que el lanzador y los proyectos A y B funcionan con
# Kivy/KivyMD instalados: valida la lógica de las pruebas antes de gastar una Mac.
#   requisitos: python3, kivy, kivymd (mismo commit que la plantilla), xvfb-run
set -euo pipefail
cd "$(dirname "$0")/.."
H=$(mktemp -d); mkdir -p "$H"
for P in a_kivymd b_kivy; do
  W=$(mktemp -d); cp launcher/main.py "$W/"; cp -R "projects/$P" "$W/app"
  ( cd "$W" && HOME="$H" KBUILD_AUTOQUIT=1 timeout 120 xvfb-run -a python3 main.py ) 2>&1 \
    | grep -E "KBUILD_IOS_(CHECK|OK|FAILED)|kbuild-ios" | grep -v REPORT
done
ls -la "$H/Documents"
