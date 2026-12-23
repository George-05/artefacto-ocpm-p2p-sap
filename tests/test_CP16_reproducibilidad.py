"""CP-16 — Dos corridas sobre los mismos datos producen las mismas salidas (RF-09).
La ejecución desde un clon limpio se verifica aparte (docs/casos_prueba.md)."""
import hashlib

import pandas as pd

from tests.conftest import correr

ARCHIVOS = ["O1.jsonocel", "O1_ocel2.json", "O2.jsonocel", "O2_aplanado.csv", "indicadores.json",
            "indicadores_desagregados.csv", "resultados_estadisticos.json"]


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_salidas_identicas(corrida, tmp_path):
    (tmp_path / "docs").mkdir()
    correr(tmp_path)
    for a in ARCHIVOS:
        assert _sha(corrida["base"] / "out" / a) == _sha(tmp_path / "out" / a), a
    for hoja in ("Ficha", "I6-I9 por actividad", "Pruebas HE2"):
        pd.testing.assert_frame_equal(
            pd.read_excel(corrida["base"] / "out" / "ficha_indicadores.xlsx", sheet_name=hoja),
            pd.read_excel(tmp_path / "out" / "ficha_indicadores.xlsx", sheet_name=hoja))
