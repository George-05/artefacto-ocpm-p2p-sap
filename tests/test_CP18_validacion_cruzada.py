"""CP-18 — Conteos de O1 = conteos de control de SAP − exclusiones documentadas (RD-04)."""
from src.comun import DOCS
from src.quality.conciliacion import comparar, leer_conteos
from tests.conftest import CONTEOS


def test_sin_diferencias_no_explicadas(corrida):
    c = corrida["validacion_cruzada"]
    assert len(c) == 11
    assert (c.diferencia_no_explicada == 0).all(), c.to_string()
    fila = c[(c.objeto == "Facturas de proveedor (RBKP)") & (c.bukrs == "EC01")].iloc[0]
    assert (fila.sap, fila.o1, fila.excluidos) == (3, 2, 1)


def test_detecta_una_diferencia(corrida, tmp_path):
    texto = CONTEOS.read_text(encoding="utf-8").replace(
        "| Pagos (documentos de compensación) | PE01 | 1 |", "| Pagos (documentos de compensación) | PE01 | 2 |")
    (tmp_path / "c.md").write_text(texto, encoding="utf-8")
    c = comparar(corrida["o1"], leer_conteos(tmp_path / "c.md"))
    assert c.diferencia_no_explicada.abs().sum() == 1


def test_plantilla_vacia_no_inventa_conteos():
    assert leer_conteos(DOCS / "conteos_control.md").empty
