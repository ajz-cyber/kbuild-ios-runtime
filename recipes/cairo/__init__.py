"""cairo 1.16.0 (static, image surfaces only) for iOS: needed by pycairo -> materialshapes -> KivyMD.

Recipe of KBuild, not part of kivy-ios. Licence of cairo: LGPL-2.1 or MPL-1.1.
Only the image backend is built (no Quartz/X11/PDF/PS/SVG/PNG/FreeType), which is what
materialshapes uses (ImageSurface + paths). Last cairo release that still has autotools.
"""
import os
import shutil
import tarfile
from os.path import join

import sh
from kivy_ios.toolchain import Recipe, shprint

NO_ERR = ("-Wno-error=implicit-function-declaration -Wno-error=int-conversion "
          "-Wno-error=incompatible-function-pointer-types")


def prefix_for(ctx, plat):
    return join(ctx.build_dir, "kbuild-cairo-prefix", plat.name)


class CairoRecipe(Recipe):
    version = "1.16.0"
    url = "https://cairographics.org/releases/cairo-{version}.tar.xz"
    library = "libcairo.a"
    depends = ["pixman"]
    pbx_libraries = ["libz"]

    # kivy-ios only knows .tar.gz/.tar.bz2/.zip; cairo is published as .tar.xz
    def extract_file(self, filename, cwd):
        if filename and filename.endswith(".tar.xz"):
            shprint(sh.tar, "-C", cwd, "-xJf", filename)
            return
        return super().extract_file(filename, cwd)

    def get_archive_rootdir(self, filename):
        if filename and filename.endswith(".tar.xz"):
            with tarfile.open(filename) as t:
                return t.next().path.split("/")[0]
        return super().get_archive_rootdir(filename)

    def build_platform(self, plat):
        env = plat.get_env()
        prefix = prefix_for(self.ctx, plat)
        pc = join(prefix, "lib", "pkgconfig")
        run_env = dict(os.environ, PKG_CONFIG_PATH=pc, PKG_CONFIG_LIBDIR=pc)
        configure = sh.Command(join(self.build_dir, "configure"))
        off = ["xlib", "xlib-xrender", "xcb", "xlib-xcb", "xcb-shm", "quartz", "quartz-font",
               "quartz-image", "ft", "fc", "png", "ps", "pdf", "svg", "script", "interpreter",
               "trace", "symbol-lookup", "gobject", "valgrind", "full-testing", "gtk-doc",
               "tee", "egl", "glx", "wgl", "gl", "glesv2", "glesv3", "drm", "directfb", "vg",
               "cogl", "os2", "beos", "qt", "win32", "win32-font"]
        shprint(configure,
                "CC={}".format(env["CC"]),
                "AR={}".format(env["AR"]),
                "CFLAGS={} {}".format(env["CFLAGS"], NO_ERR),
                "LDFLAGS={}".format(env["LDFLAGS"]),
                "--prefix={}".format(prefix),
                "--host={}".format(plat.triple),
                "--disable-shared", "--enable-static",
                *["--disable-{}".format(o) for o in off],
                "ax_cv_c_float_words_bigendian=no",
                _env=run_env)
        shprint(sh.make, "-C", "src", self.ctx.concurrent_make, _env=run_env)
        shprint(sh.make, "-C", "src", "install", _env=run_env)
        shutil.copy(join(prefix, "lib", "libcairo.a"), join(self.build_dir, "libcairo.a"))


recipe = CairoRecipe()
