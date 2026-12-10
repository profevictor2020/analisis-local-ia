"""Genera un inventario de dependencias de un repositorio, solo localmente.

Lee requirements.txt y package.json y entrega un JSON con nombres y versiones.
No lee codigo fuente, no lee .env ni secretos, y no hace llamadas de red.
Uso: python inventario.py RUTA_DEL_REPO
"""
import json
import re
import sys
from pathlib import Path

IGNORAR = {".git", "node_modules", ".venv", "venv", "__pycache__"}


def leer_requirements(ruta):
    deps = []
    for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
        linea = linea.split("#")[0].strip()
        if not linea or linea.startswith("-"):
            continue
        m = re.match(r"([A-Za-z0-9_.\-]+)\s*(?:[=<>!~]=?\s*([\w.*]+))?", linea)
        if m:
            deps.append({"nombre": m.group(1).lower(), "version": m.group(2)})
    return deps


def leer_package_json(ruta):
    datos = json.loads(ruta.read_text(encoding="utf-8", errors="ignore"))
    deps = []
    for seccion in ("dependencies", "devDependencies"):
        for nombre, version in datos.get(seccion, {}).items():
            deps.append({"nombre": nombre, "version": version})
    return deps


def inventario(repo):
    repo = Path(repo)
    salida = {"python": [], "node": []}
    for ruta in repo.rglob("*"):
        if any(p in IGNORAR for p in ruta.parts):
            continue
        if ruta.name == "requirements.txt":
            salida["python"] += leer_requirements(ruta)
        elif ruta.name == "package.json":
            try:
                salida["node"] += leer_package_json(ruta)
            except json.JSONDecodeError:
                pass
    return salida


if __name__ == "__main__":
    print(json.dumps(inventario(sys.argv[1]), indent=2, ensure_ascii=False))
