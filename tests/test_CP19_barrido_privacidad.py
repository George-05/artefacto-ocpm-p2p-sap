"""CP-19 — Barrido de salidas y evidencias: sin datos personales ni nombre de la empresa (RD-03).

El nombre de la empresa no se escribe en el repositorio: se compara el hash SHA-256 de cada palabra.
"""
import hashlib
import re

import pandas as pd

from src.comun import ROOT

HASH_EMPRESA = "060fe78fd3cb7897dd671e893aee3b0cbdae05dfe83006230227ba30503be3ff"
EXT = {".md", ".txt", ".csv", ".json", ".jsonocel", ".py", ".sql", ".mmd"}


def _palabras(texto):
    return {hashlib.sha256(p.encode()).hexdigest() for p in re.findall(r"\w+", texto.lower())}


def _archivos(carpetas):
    for c in carpetas:
        for p in c.rglob("*"):
            if p.is_file() and p.suffix in EXT:
                yield p


def test_sin_nombre_de_empresa_en_repositorio_ni_salidas(corrida):
    carpetas = [ROOT / "evidence", ROOT / "docs", ROOT / "src", ROOT / "tests", corrida["base"] / "out"]
    for p in _archivos(carpetas):
        assert HASH_EMPRESA not in _palabras(p.read_text(encoding="utf-8", errors="ignore")), p.name


def test_sin_valores_originales_en_evidencias(corrida):
    eq = pd.read_csv(corrida["base"] / "privado" / "equivalencias.csv", dtype=str)
    patron = re.compile(r"\b(" + "|".join(map(re.escape, eq.original)) + r")\b")
    for p in _archivos([ROOT / "evidence", corrida["base"] / "out"]):
        assert not patron.search(p.read_text(encoding="utf-8", errors="ignore")), p.name
