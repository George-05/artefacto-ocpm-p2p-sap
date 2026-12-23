"""CP-20 — data/pseudo solo contiene campos permitidos; sin montos ni textos libres (RD-05)."""
import shutil

from src.comun import PERMITIDOS, cargar
from src.pseudo import seudonimizar
from tests.conftest import FIXTURES

PROHIBIDOS = {"NETWR", "WRBTR", "DMBTR", "SGTXT", "BKTXT", "AFNAM", "VALUE_NEW", "VALUE_OLD", "NAME1"}


def test_columnas_permitidas(corrida):
    for t, df in cargar(corrida["base"] / "pseudo").items():
        assert set(df.columns) <= set(PERMITIDOS[t]), t
        assert not set(df.columns) & PROHIBIDOS


def test_columna_extra_se_elimina(tmp_path):
    raw = tmp_path / "raw"
    shutil.copytree(FIXTURES, raw)
    ekko = raw / "EKKO_SINTETICO.csv"
    lineas = ekko.read_text(encoding="utf-8").splitlines()
    ekko.write_text("\n".join([lineas[0] + ";NETWR"] + [x + ";1000.00" for x in lineas[1:]]) + "\n",
                    encoding="utf-8")
    rep = seudonimizar.ejecutar(raw, tmp_path / "pseudo", tmp_path / "priv" / "eq.csv")
    assert rep["tablas"]["EKKO"]["eliminadas"] == ["NETWR"]
    assert "NETWR" not in (tmp_path / "pseudo" / "EKKO.csv").read_text(encoding="utf-8")
