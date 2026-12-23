"""Ejecuta el pipeline una vez sobre los datos de prueba SINTÉTICOS (tests/fixtures/) en una carpeta
temporal fuera del repositorio. Ningún resultado de prueba se escribe en data/ ni en docs/."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FIXTURES = ROOT / "tests" / "fixtures" / "sap_sintetico"
CONTEOS = ROOT / "tests" / "fixtures" / "conteos_control_sintetico.md"


def correr(base: Path):
    from src.pipeline import ejecutar
    return ejecutar(FIXTURES, base / "pseudo", base / "out", base / "privado" / "equivalencias.csv",
                    base / "docs", CONTEOS, version="prueba")


@pytest.fixture(scope="session")
def corrida(tmp_path_factory):
    base = tmp_path_factory.mktemp("corrida")
    (base / "docs").mkdir()
    res = correr(base)
    res["base"] = base
    return res
