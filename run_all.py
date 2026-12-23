"""Comando único del artefacto: ejecuta el pipeline completo y las pruebas.

Uso:  python run_all.py
Cada etapa se agrega aquí a medida que se implementa (Pasos 0 a 5 del desarrollo, según las etapas de PM2).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ETAPAS = [
    ("Paso 0 - Inventario de data/raw", [sys.executable, "-m", "src.quality.inventario"]),
    ("Pasos 3 y 4 - Seudonimización, O1, O2, calidad, indicadores, estadística y ficha",
     [sys.executable, "-m", "src.pipeline"]),
    ("Pruebas", [sys.executable, "-m", "pytest", "-q", "tests"]),
]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    for nombre, cmd in ETAPAS:
        print(f"\n=== {nombre} ===", flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        # pytest devuelve 5 cuando aún no hay pruebas; no es un fallo del pipeline
        if r.returncode not in (0, 5):
            print(f"Falló: {nombre} (código {r.returncode})")
            return r.returncode
    print("\nPipeline completo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
