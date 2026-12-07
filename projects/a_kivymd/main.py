# -*- coding: utf-8 -*-
"""Proyecto A (F2/F3): KivyMD funcionando de verdad, no solo importado.

Arma una pantalla KivyMD, la usa por código (escribe en el campo, toca el botón, abre un
diálogo y un snackbar, cambia el tema), comprueba el resultado de cada paso y además hace
el inventario de módulos. Deja el reporte en ~/Documents/kbuild_report.json y en la salida
(líneas KBUILD_IOS_*), y una captura de pantalla.
"""
import json
import os
import sys
import time
import traceback

REPORT = {"proyecto": "A-kivymd", "python": sys.version, "platform": sys.platform,
          "checks": [], "modules": {}, "t0": time.time()}
OUT_DIR = os.path.expanduser("~/Documents")


def check(name, ok, detail=""):
    d = str(detail)
    REPORT["checks"].append({"name": name, "ok": bool(ok), "detail": d[:400] if ok else d[-4000:]})
    print("KBUILD_IOS_CHECK %s %s %s" % ("OK" if ok else "FAIL", name, d[:200] if ok else d[-4000:]))
    sys.stdout.flush()


def inventory():
    mods = ["kivy", "kivymd", "PIL", "PIL.Image", "cairo", "materialyoucolor", "materialshapes", "asynckivy",
            "asyncgui", "requests", "certifi", "urllib3", "idna", "chardet", "ssl", "sqlite3",
            "ctypes", "json", "zlib", "bz2", "lzma", "hashlib", "decimal", "asyncio", "pyobjus", "plyer",
            "numpy", "websockets", "jnius", "android"]
    for m in mods:
        try:
            mod = __import__(m)
            for part in m.split(".")[1:]:
                mod = getattr(mod, part)
            REPORT["modules"][m] = {"ok": True, "version": str(getattr(mod, "__version__", ""))}
        except BaseException as e:  # noqa: BLE001
            REPORT["modules"][m] = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}


def save():
    REPORT["elapsed"] = round(time.time() - REPORT["t0"], 2)
    REPORT["all_ok"] = all(c["ok"] for c in REPORT["checks"]) and len(REPORT["checks"]) >= 8
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, "kbuild_report.json"), "w") as f:
            json.dump(REPORT, f, indent=1)
    except Exception as e:  # noqa: BLE001
        print("KBUILD_IOS_WARN no se pudo guardar el reporte:", e)
    print("KBUILD_IOS_REPORT " + json.dumps(REPORT))
    print("KBUILD_IOS_%s A" % ("OK" if REPORT["all_ok"] else "FAILED"))
    sys.stdout.flush()
    if os.environ.get("KBUILD_AUTOQUIT"):   # solo en pruebas locales (PC)
        from kivy.app import App as _A
        Clock.schedule_once(lambda dt: _A.get_running_app().stop(), 1)


inventory()

from kivy.clock import Clock  # noqa: E402
from kivy.core.window import Window  # noqa: E402
from kivy.lang import Builder  # noqa: E402
from kivymd.app import MDApp  # noqa: E402

KV = """
MDScreen:
    md_bg_color: self.theme_cls.backgroundColor
    MDBoxLayout:
        orientation: 'vertical'
        MDTopAppBar:
            type: 'small'
            MDTopAppBarTitle:
                text: 'KBuild iOS · KivyMD'
        MDBoxLayout:
            orientation: 'vertical'
            padding: dp(24)
            spacing: dp(16)
            MDTextField:
                id: campo
                mode: 'outlined'
                MDTextFieldHintText:
                    text: 'Nombre'
            MDButton:
                id: boton
                style: 'filled'
                on_release: app.saludar()
                MDButtonText:
                    text: 'Saludar'
            MDLabel:
                id: salida
                text: 'Esperando'
                halign: 'center'
"""


class PruebaA(MDApp):
    def build(self):
        self.title = "KBuild iOS A"
        self.theme_cls.primary_palette = "Teal"
        return Builder.load_string(KV)

    def saludar(self):
        self.root.ids.salida.text = "Hola %s" % self.root.ids.campo.text

    def on_start(self):
        Clock.schedule_once(self.paso1, 1.5)

    def paso1(self, _dt):
        try:
            ids = self.root.ids
            check("arbol_kivymd", all(k in ids for k in ("campo", "boton", "salida")), list(ids.keys()))
            check("tema_material_you", self.theme_cls.primaryColor is not None, self.theme_cls.primaryColor)
            ids.campo.text = "KivyMD"
            ids.boton.dispatch("on_release")
            check("boton_y_texto", ids.salida.text == "Hola KivyMD", ids.salida.text)
            check("ventana", Window.width > 0 and Window.height > 0, Window.size)
            from kivymd.uix.dialog import MDDialog, MDDialogHeadlineText, MDDialogSupportingText
            self._dlg = MDDialog(MDDialogHeadlineText(text="Diálogo"), MDDialogSupportingText(text="KivyMD en iOS"))
            self._dlg.open()
            Clock.schedule_once(self.paso2, 1.0)
        except Exception:  # noqa: BLE001
            check("paso1", False, traceback.format_exc())
            save()

    def paso2(self, _dt):
        try:
            check("dialogo_abierto", self._dlg.parent is not None, self._dlg.parent)
            self._dlg.dismiss()
            from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
            sb = MDSnackbar(MDSnackbarText(text="Snackbar OK"), y=24, pos_hint={"center_x": .5}, size_hint_x=.8)
            sb.open()
            check("snackbar", True, "abierto")
            # KivyMD dibuja formas (FitImage, LoadingIndicator) con materialshapes -> pycairo -> cairo nativo
            import cairo
            from materialshapes.kivy_widget import MaterialShape
            forma = MaterialShape(shape="heart", size=(120, 120), size_hint=(None, None), padding=0,
                                  fill_color=[1, 0, 0, 1])
            forma.update_texture()
            px = forma.texture.pixels
            centro = (60 * 120 + 60) * 4
            check("cairo_forma", forma.texture is not None and px[centro + 3] > 0,
                  "cairo %s, alfa centro=%d" % (cairo.cairo_version_string(), px[centro + 3]))
            antes = list(self.theme_cls.backgroundColor)
            self.theme_cls.theme_style = "Dark"
            Clock.schedule_once(lambda dt: self.paso3(antes), 0.8)
        except Exception:  # noqa: BLE001
            check("paso2", False, traceback.format_exc())
            save()

    def paso3(self, antes):
        try:
            despues = list(self.theme_cls.backgroundColor)
            check("tema_oscuro", antes != despues, "%s -> %s" % (antes, despues))
            os.makedirs(OUT_DIR, exist_ok=True)
            self._shot = Window.screenshot(name=os.path.join(OUT_DIR, "kbuild_shot_A.png"))
            Clock.schedule_once(self.paso4, 1.0)     # la captura se guarda en el siguiente cuadro
            return
        except Exception:  # noqa: BLE001
            check("paso3", False, traceback.format_exc())
        save()

    def paso4(self, _dt):
        check("captura", bool(self._shot) and os.path.isfile(self._shot), self._shot)
        save()


PruebaA().run()
