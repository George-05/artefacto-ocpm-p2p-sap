"""CP-22 — El generador didáctico es reproducible, queda rotulado como SINTÉTICO y el pipeline lo
procesa sin errores de formato y con la validación cruzada en cero (DEC-12)."""
import hashlib

from src.pipeline import ejecutar
from src.sintetico.generar import Generador, escribir


def _generar(destino, semilla=7):
    t = Generador(120, semilla).ejecutar()
    escribir(t, destino, semilla, 120)
    return destino


def _sha(carpeta):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(carpeta.glob("*.csv"))}


def test_reproducible_y_rotulado(tmp_path):
    a, b = _generar(tmp_path / "a"), _generar(tmp_path / "b")
    assert _sha(a) == _sha(b) and len(_sha(a)) == 10
    assert all("SINTETICO" in n for n in _sha(a))
    assert "DATOS INVENTADOS" in (a / "LEEME_SINTETICO.txt").read_text(encoding="utf-8")


def test_pipeline_sobre_dataset_didactico(tmp_path):
    raw = _generar(tmp_path / "raw")
    r = ejecutar(raw, tmp_path / "pseudo", tmp_path / "out", tmp_path / "priv" / "eq.csv", tmp_path / "out",
                 raw / "conteos_control_SINTETICO.md", version="prueba")
    assert all(not e for e in r["validacion"].values())
    assert (r["validacion_cruzada"].diferencia_no_explicada == 0).all()
    assert r["indicadores"]["indicadores"]["O1"]["I7"] == 0.0
