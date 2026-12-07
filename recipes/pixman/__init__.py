"""pixman (static) for iOS: dependency of cairo. Recipe of KBuild, not part of kivy-ios.

Licence of pixman: MIT. Only the portable C code is built (all SIMD/asm paths off),
so the same flags work for iphoneos-arm64, iphonesimulator-arm64 and -x86_64.
"""
import os
import shutil
from os.path import join

import sh
from kivy_ios.toolchain import Recipe, shprint

NO_ERR = ("-Wno-error=implicit-function-declaration -Wno-error=int-conversion "
          "-Wno-error=incompatible-function-pointer-types")


def prefix_for(ctx, plat):
    return join(ctx.build_dir, "kbuild-cairo-prefix", plat.name)


class PixmanRecipe(Recipe):
    version = "0.42.2"
    url = "https://cairographics.org/releases/pixman-{version}.tar.gz"
    library = "libpixman-1.a"
    depends = []

    def build_platform(self, plat):
        env = plat.get_env()
        prefix = prefix_for(self.ctx, plat)
        os.makedirs(prefix, exist_ok=True)
        run_env = dict(os.environ)
        configure = sh.Command(join(self.build_dir, "configure"))
        shprint(configure,
                "CC={}".format(env["CC"]),
                "AR={}".format(env["AR"]),
                "CFLAGS={} {}".format(env["CFLAGS"], NO_ERR),
                "LDFLAGS={}".format(env["LDFLAGS"]),
                "--prefix={}".format(prefix),
                "--host={}".format(plat.triple),
                "--disable-shared", "--enable-static",
                "--disable-openmp", "--disable-loongson-mmi", "--disable-mmx",
                "--disable-sse2", "--disable-ssse3", "--disable-vmx",
                "--disable-arm-simd", "--disable-arm-neon", "--disable-arm-a64-neon",
                "--disable-arm-iwmmxt", "--disable-arm-iwmmxt2", "--disable-mips-dspr2",
                "--disable-gcc-inline-asm", "--disable-timers", "--disable-gtk",
                "--disable-libpng",
                _env=run_env)
        shprint(sh.make, "-C", "pixman", self.ctx.concurrent_make, _env=run_env)
        shprint(sh.make, "-C", "pixman", "install", _env=run_env)
        shprint(sh.make, "install-pkgconfigDATA", _env=run_env)
        shutil.copy(join(prefix, "lib", "libpixman-1.a"), join(self.build_dir, "libpixman-1.a"))


recipe = PixmanRecipe()
