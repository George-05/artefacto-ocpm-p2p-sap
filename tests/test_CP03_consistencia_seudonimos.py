"""CP-03 — El mismo usuario o proveedor recibe el mismo seudónimo en todas las tablas y corridas (RF-01)."""
import pandas as pd
import pytest

from src.comun import ROOT, cargar
from src.pseudo import seudonimizar
from tests.conftest import FIXTURES


def test_mismo_original_mismo_seudonimo_entre_tablas(corrida):
    raw, ps = cargar(FIXTURES), cargar(corrida["base"] / "pseudo")
    pares = set()
    for t, campo in (("EKKO", "ERNAM"), ("CDHDR", "USERNAME"), ("EKKO", "LIFNR"), ("RBKP", "LIFNR"),
                     ("BSEG", "LIFNR")):
        pares |= set(zip(raw[t][campo], ps[t][campo]))
    por_original = {}
    for o, s in pares:
        por_original.setdefault(o, set()).add(s)
    assert all(len(s) == 1 for s in por_original.values())
    assert "USUARIO_B" in por_original and "V100" in por_original


def test_equivalencias_estables_entre_corridas(corrida, tmp_path):
    ruta = corrida["base"] / "privado" / "equivalencias.csv"
    antes = pd.read_csv(ruta, dtype=str)
    seudonimizar.ejecutar(FIXTURES, tmp_path / "pseudo2", ruta)
    pd.testing.assert_frame_equal(antes, pd.read_csv(ruta, dtype=str))


def test_equivalencias_dentro_del_repositorio_se_rechaza(tmp_path):
    with pytest.raises(ValueError):
        seudonimizar.ejecutar(FIXTURES, tmp_path / "p", ROOT / "equivalencias_prueba.csv")
    assert not (ROOT / "equivalencias_prueba.csv").exists()
