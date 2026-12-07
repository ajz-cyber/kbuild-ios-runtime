#!/usr/bin/env python3
"""Ajusta el proyecto Xcode que crea kivy-ios para que sirva de PLANTILLA reutilizable:

- solo se compila a .pyc el lanzador (YourApp/main.py) y no se borran los .py de
  YourApp/app/: el proyecto del usuario va como código fuente y se puede cambiar
  sin recompilar el ejecutable.

uso: patch_xcodeproj.py <ruta/project.pbxproj>
"""
import re
import sys

p = sys.argv[1]
s = open(p).read()
n1 = len(re.findall(r"-m compileall -f -b", s))
s = s.replace("-m compileall -f -b", "-m compileall -l -f -b")
OLD = r"""find \"$PROJECT_DIR\"/YourApp/ -regex '.*\\.py' -delete"""
NEW = r"""find \"$PROJECT_DIR\"/YourApp/ -maxdepth 1 -name '*.py' -delete"""
n2 = s.count(OLD)
s = s.replace(OLD, NEW)
if n1 != 1 or n2 != 1:
    print(open(p).read()[-4000:])
    raise SystemExit("no encontré las fases a modificar (compileall=%d, delete=%d)" % (n1, n2))
open(p, "w").write(s)
print("pbxproj ajustado: compileall -l (solo el lanzador) y sin borrar YourApp/app/*.py")
