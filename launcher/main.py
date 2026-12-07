# -*- coding: utf-8 -*-
"""Lanzador fijo de la plantilla iOS de KBuild.

Este archivo se compila UNA vez en la Mac (queda como YourApp/main.pyc dentro de KBuild.app).
El proyecto del usuario va como código fuente en YourApp/app/ y se puede cambiar sin
recompilar el ejecutable: Python lo lee desde el bundle al arrancar.
"""
import os
import runpy
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app")


def _log(msg):
    print("[kbuild-ios] " + msg)
    sys.stdout.flush()


def main():
    entry = os.path.join(APP, "main.py")
    if not os.path.isfile(entry):
        _log("FALTA app/main.py en el bundle")
        return 1
    os.chdir(APP)                 # rutas relativas del usuario: 'assets/x.png', 'pantallas.kv'
    if APP not in sys.path:
        sys.path.insert(0, APP)
    _log("python %s · ejecutando app/main.py" % sys.version.split()[0])
    try:
        runpy.run_path(entry, run_name="__main__")
    except SystemExit as e:
        return e.code or 0
    except BaseException:
        _log("ERROR NO CONTROLADO:\n" + traceback.format_exc())
        return 1
    return 0


main()
