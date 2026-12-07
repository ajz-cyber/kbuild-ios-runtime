#!/usr/bin/env python3
"""Manifiesto de la plantilla iOS: versiones, módulos, licencias y SHA-256 de cada artefacto.

uso: manifest.py <dir_build_kivy_ios> <dir_artefactos> <versions.txt> <salida.json>
"""
import hashlib
import json
import os
import re
import subprocess
import sys


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(build, arts, versions_txt, out):
    m = {"name": "kbuild-ios-runtime", "schema": 1}
    m["host"] = open(versions_txt).read().splitlines()
    try:
        rec = subprocess.run(["toolchain", "recipes"], cwd=build, capture_output=True, text=True).stdout
        m["recipes_available"] = rec.split("\n")
    except Exception as e:  # noqa: BLE001
        m["recipes_available"] = ["error: %s" % e]
    st = os.path.join(build, "dist", "state.db")
    m["recipes_built"] = []
    if os.path.exists(st):
        try:
            data = json.load(open(st))
            m["recipes_built"] = sorted(k for k in data if k.endswith(".build_all") or k.endswith(".install"))
        except Exception:  # noqa: BLE001
            pass
    # site-packages que va DENTRO de la app (dist/root/python3), no el de hostpython3
    site = os.path.join(build, "dist", "root", "python3", "lib", "python3.11", "site-packages")
    if not os.path.isdir(site):
        site = None
    pkgs = {}
    if site:
        for d in os.listdir(site):
            mm = re.match(r"(.+?)-([\w.+]+)\.(dist|egg)-info$", d)
            if mm:
                pkgs[mm.group(1)] = mm.group(2)
    m["site_packages"] = pkgs
    lic = os.path.join(arts, "LICENSES")
    m["licenses"] = sorted(os.listdir(lic)) if os.path.isdir(lic) else []
    m["artifacts"] = {f: {"sha256": sha256(os.path.join(arts, f)), "bytes": os.path.getsize(os.path.join(arts, f))}
                      for f in sorted(os.listdir(arts)) if os.path.isfile(os.path.join(arts, f))}
    m["not_included"] = ["iOS SDK / Xcode / frameworks del sistema de Apple (no redistribuibles)"]
    with open(out, "w") as f:
        json.dump(m, f, indent=1)
    print(json.dumps({k: v for k, v in m.items() if k != "recipes_available"}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
