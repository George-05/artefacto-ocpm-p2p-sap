"""CP-02 — Formato USR-xxxx / PROV-xxxx y ausencia de valores originales (RF-01, RD-03)."""
import re

import pandas as pd

from src.comun import cargar
from src.pseudo.seudonimizar import CAMPOS_PROVEEDOR, CAMPOS_USUARIO


def test_campos_personales_seudonimizados(corrida):
    tablas = cargar(corrida["base"] / "pseudo")
    for nombre, df in tablas.items():
        for c in CAMPOS_USUARIO:
            if c in df:
                v = df[c][df[c] != ""]
                assert v.str.fullmatch(r"USR-\d{4}").all(), (nombre, c)
        for c in CAMPOS_PROVEEDOR:
            if c in df:
                v = df[c][df[c] != ""]
                assert v.str.fullmatch(r"PROV-\d{4}").all(), (nombre, c)


def test_ningun_valor_original_en_pseudo_ni_salidas(corrida):
    eq = pd.read_csv(corrida["base"] / "privado" / "equivalencias.csv", dtype=str)
    patron = re.compile(r"\b(" + "|".join(map(re.escape, eq.original)) + r")\b")
    for carpeta in ("pseudo", "out"):
        for f in (corrida["base"] / carpeta).iterdir():
            if f.suffix in (".csv", ".json", ".jsonocel"):
                assert not patron.search(f.read_text(encoding="utf-8")), f.name
