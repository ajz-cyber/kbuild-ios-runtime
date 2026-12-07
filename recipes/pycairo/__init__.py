"""pycairo 1.23.0 (C extension cairo._cairo, linked statically) for iOS.

Recipe of KBuild, not part of kivy-ios. Licence: LGPL-2.1-only OR MPL-1.1.
Last pycairo with setup.py (1.24+ uses meson). The module is linked into the app like
PIL._imaging: kivy-ios' builtin importer loads PyInit__cairo from the executable.
"""
from os.path import join

import sh
from kivy_ios.toolchain import CythonRecipe, shprint


def prefix_for(ctx, plat):
    return join(ctx.build_dir, "kbuild-cairo-prefix", plat.name)


class PycairoRecipe(CythonRecipe):
    version = "1.23.0"
    url = "https://pypi.python.org/packages/source/p/pycairo/pycairo-{version}.tar.gz"
    library = "libpycairo.a"
    depends = ["hostpython3", "python3", "cairo"]
    python_depends = ["setuptools"]
    hostpython_prerequisites = []
    cythonize = False

    def get_recipe_env(self, plat):
        env = super().get_recipe_env(plat)
        prefix = prefix_for(self.ctx, plat)
        env["PYCAIRO_BUILD_NO_PKGCONFIG"] = "1"
        env["CFLAGS"] += " -I{}".format(join(prefix, "include", "cairo"))
        return env

    def build_platform(self, plat):
        env = self.get_recipe_env(plat)
        hostpython = sh.Command(self.ctx.hostpython)
        shprint(hostpython, "setup.py", "build_ext", "-g", _env=env)
        self.biglink()


recipe = PycairoRecipe()
