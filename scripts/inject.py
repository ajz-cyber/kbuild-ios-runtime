#!/usr/bin/env python3
"""F4: mete OTRO proyecto en la plantilla ya compilada, sin compilar nada.

Lo hace en Linux (sin macOS ni Xcode): solo copia archivos dentro del bundle .app.
El ejecutable precompilado no se toca: se registra su SHA-256 antes y después.

uso: inject.py <plantilla.zip|.app> <carpeta_proyecto> <salida.zip> <reporte.json>
"""
import hashlib
import json
import os
import plistlib
import shutil
import sys
import tempfile
import zipfile


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def find_app(root):
    for dp, dirs, _files in os.walk(root):
        for d in dirs:
            if d.endswith(".app"):
                return os.path.join(dp, d)
    raise SystemExit("no hay ningún .app en " + root)


def main(src, project, out_zip, report_path):
    work = tempfile.mkdtemp()
    if src.endswith(".zip"):
        with zipfile.ZipFile(src) as z:
            for info in z.infolist():
                z.extract(info, work)
                mode = (info.external_attr >> 16) & 0o777
                if mode:
                    os.chmod(os.path.join(work, info.filename), mode)
        app = find_app(work)
    else:
        app = os.path.join(work, os.path.basename(src.rstrip("/")))
        shutil.copytree(src, app, symlinks=True)
    with open(os.path.join(app, "Info.plist"), "rb") as f:
        info = plistlib.load(f)
    exe = os.path.join(app, info["CFBundleExecutable"])
    before = sha256(exe)
    dest = os.path.join(app, "YourApp", "app")
    old = sorted(os.path.relpath(os.path.join(dp, f), dest) for dp, _d, fs in os.walk(dest) for f in fs) \
        if os.path.isdir(dest) else []
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(project, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".*"))
    # la firma anterior ya no corresponde a los recursos: se quita (se vuelve a firmar después)
    shutil.rmtree(os.path.join(app, "_CodeSignature"), ignore_errors=True)
    after = sha256(exe)
    new = sorted(os.path.relpath(os.path.join(dp, f), dest) for dp, _d, fs in os.walk(dest) for f in fs)
    if os.path.exists(out_zip):
        os.remove(out_zip)
    base = os.path.dirname(app)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, dirs, fs in os.walk(app):
            for name in fs + [d for d in dirs if os.path.islink(os.path.join(dp, d))]:
                p = os.path.join(dp, name)
                zi = zipfile.ZipInfo.from_file(p, os.path.relpath(p, base))
                if os.path.islink(p):
                    zi.external_attr = (0o120777 << 16)
                    z.writestr(zi, os.readlink(p))
                else:
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    with open(p, "rb") as f:
                        z.writestr(zi, f.read())
    rep = {"template": os.path.basename(src), "project": os.path.basename(project.rstrip("/")),
           "executable": info["CFBundleExecutable"], "bundle_id": info.get("CFBundleIdentifier"),
           "executable_sha256_before": before, "executable_sha256_after": after,
           "executable_untouched": before == after, "replaced_files": old, "injected_files": new,
           "host": os.uname().sysname, "output": os.path.basename(out_zip), "output_sha256": sha256(out_zip)}
    with open(report_path, "w") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps(rep, indent=1))
    if before != after:
        raise SystemExit("ERROR: el ejecutable cambió")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
