"""Genera un inventario de dependencias de un repositorio, solo en local.

Lee requirements.txt y package.json y entrega un JSON con nombres y versiones.

Garantias de diseno:
  * No lee codigo fuente.
  * No abre .env, claves ni certificados (solo informa cuantos hay, en local).
  * No hace llamadas de red.
  * La salida pasa por una lista blanca: solo salen los campos
    "nombre" y "version", y solo si cumplen un formato estricto.

Uso:
    python inventario.py RUTA_DEL_REPO
    python inventario.py RUTA_DEL_REPO --resumen   (muestra solo el aviso local)
"""
import argparse
import json
import re
import sys
from pathlib import Path

IGNORAR = {".git", "node_modules", ".venv", "venv", "__pycache__"}

# Archivos que podrian contener secretos: se cuentan, nunca se abren.
PATRONES_SENSIBLES = (".env", ".pem", ".key", ".p12", "id_rsa", "credentials")

# Lista blanca de formatos. Lo que no calce se descarta y se cuenta.
RE_NOMBRE = re.compile(r"^[A-Za-z0-9_.@/\-]{1,100}$")
RE_VERSION = re.compile(r"^[A-Za-z0-9_.*^~<>=!,\- ]{1,40}$")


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
            deps.append({"nombre": nombre, "version": str(version)})
    return deps


def depurar(deps):
    """Aplica la lista blanca. Devuelve (dependencias_validas, descartadas)."""
    validas, descartadas = [], 0
    for d in deps:
        nombre, version = d.get("nombre"), d.get("version")
        if not isinstance(nombre, str) or not RE_NOMBRE.match(nombre):
            descartadas += 1
            continue
        if version is not None and (
            not isinstance(version, str) or not RE_VERSION.match(version)
        ):
            descartadas += 1
            continue
        validas.append({"nombre": nombre, "version": version})
    return validas, descartadas


def contar_sensibles(repo):
    cuenta = 0
    for ruta in Path(repo).rglob("*"):
        if any(p in IGNORAR for p in ruta.parts) or not ruta.is_file():
            continue
        nombre = ruta.name.lower()
        if any(nombre == p or nombre.endswith(p) or nombre.startswith(p)
               for p in PATRONES_SENSIBLES):
            cuenta += 1
    return cuenta


def inventario(repo):
    repo = Path(repo)
    python, node = [], []
    for ruta in repo.rglob("*"):
        if any(p in IGNORAR for p in ruta.parts) or not ruta.is_file():
            continue
        if ruta.name == "requirements.txt":
            python += leer_requirements(ruta)
        elif ruta.name == "package.json":
            try:
                node += leer_package_json(ruta)
            except (json.JSONDecodeError, AttributeError):
                pass
    python, d1 = depurar(python)
    node, d2 = depurar(node)
    return {"python": python, "node": node}, d1 + d2


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo")
    ap.add_argument("--resumen", action="store_true",
                    help="muestra solo el aviso local, sin el JSON")
    args = ap.parse_args(argv)

    salida, descartadas = inventario(args.repo)
    sensibles = contar_sensibles(args.repo)

    # El aviso va a stderr: es para quien analiza, NO forma parte de lo que se envia.
    print(f"[local] archivos sensibles detectados y no leidos: {sensibles}",
          file=sys.stderr)
    print(f"[local] entradas descartadas por formato: {descartadas}",
          file=sys.stderr)
    if not args.resumen:
        print(json.dumps(salida, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
