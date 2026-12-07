# -*- coding: utf-8 -*-
"""Proyecto B (F4): un proyecto COMPLETAMENTE distinto al A.

Kivy puro (sin KivyMD), con su propio .kv, una imagen, un sonido, un JSON y un paquete
propio. Sirve para comprobar que el MISMO ejecutable precompilado corre otro proyecto
solo cambiando los archivos de YourApp/app/.
"""
import json
import os
import sys
import time
import traceback

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.lang import Builder

from paquete.util import saludo, version_paquete

R = {"proyecto": "B-kivy", "python": sys.version, "checks": [], "t0": time.time()}
OUT_DIR = os.path.expanduser("~/Documents")


def check(name, ok, detail=""):
    R["checks"].append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
    print("KBUILD_IOS_CHECK %s %s %s" % ("OK" if ok else "FAIL", name, str(detail)[:200]))
    sys.stdout.flush()


class PruebaB(App):
    def build(self):
        self.title = "KBuild iOS B"
        Window.clearcolor = (0.55, 0.12, 0.12, 1)       # rojo: se distingue del A en la captura
        return Builder.load_file("ui.kv")

    def on_start(self):
        Clock.schedule_once(self.probar, 1.2)

    def probar(self, _dt):
        try:
            check("kv_propio", self.root.ids.titulo.text == "Proyecto B", self.root.ids.titulo.text)
            img = self.root.ids.logo
            check("imagen_assets", img.texture is not None and img.texture.size[0] > 0,
                  img.texture.size if img.texture else None)
            snd = SoundLoader.load("assets/beep.wav")
            # cargado = el archivo se leyó y se decodificó (la duración puede ser 0 sin salida de audio)
            check("sonido_assets", snd is not None, "length=%s" % getattr(snd, "length", None))
            if snd is not None:
                snd.volume = 0.2
                snd.play()
            with open("assets/datos.json") as f:
                datos = json.load(f)
            check("json_assets", datos.get("marca") == "B", datos)
            check("paquete_propio", saludo("iOS") == "Hola iOS desde B" and version_paquete() == "b-1", saludo("iOS"))
            check("sin_kivymd", "kivymd" not in sys.modules, sorted(m for m in sys.modules if m.startswith("kivymd"))[:3])
            os.makedirs(OUT_DIR, exist_ok=True)
            self._shot = Window.screenshot(name=os.path.join(OUT_DIR, "kbuild_shot_B.png"))
            Clock.schedule_once(self.terminar, 1.0)
            return
        except Exception:  # noqa: BLE001
            check("probar", False, traceback.format_exc())
        self.terminar(0)

    def terminar(self, _dt):
        shot = getattr(self, "_shot", None)
        check("captura", bool(shot) and os.path.isfile(shot), shot)
        R["elapsed"] = round(time.time() - R["t0"], 2)
        R["all_ok"] = all(c["ok"] for c in R["checks"]) and len(R["checks"]) >= 6
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, "kbuild_report_B.json"), "w") as f:
            json.dump(R, f, indent=1)
        print("KBUILD_IOS_REPORT " + json.dumps(R))
        print("KBUILD_IOS_%s B" % ("OK" if R["all_ok"] else "FAILED"))
        sys.stdout.flush()
        if os.environ.get("KBUILD_AUTOQUIT"):   # solo en pruebas locales (PC)
            from kivy.app import App as _A
            Clock.schedule_once(lambda dt: _A.get_running_app().stop(), 1)


PruebaB().run()
