"""CP-17 — Marcas de tiempo nulas, inválidas y granularidad (RD-02, RF-10)."""
import pandas as pd

from src.comun import marca


def test_conversion_de_fecha_y_hora():
    ts = marca(pd.Series(["20250120", "", "20251399"]), pd.Series(["093000", "101500", "000000"]))
    assert ts.iloc[0] == pd.Timestamp("2025-01-20 09:30:00")
    assert ts.iloc[1:].isna().all()


def test_sin_marcas_nulas_en_registros(corrida):
    assert corrida["o1"].eventos.timestamp.notna().all()
    assert corrida["o2"].timestamp.notna().all()


def test_evento_sin_marca_excluido_con_motivo(corrida):
    c = corrida["o1"].candidatos.set_index("evento_id")
    assert c.loc["EV-FAC-2025-5100000007", "motivo"] == "Marca de tiempo nula o inválida"
    assert bool(c.loc["EV-FAC-2025-5100000007", "cuenta_I6"])


def test_granularidad_documentada(corrida):
    g = corrida["calidad"]["granularidad_por_actividad"]
    assert g["Crear orden de compra"] == "día" and g["Crear solicitud de pedido"] == "día"
    assert g["Registrar factura"] == "segundo"


def test_duplicado_exacto_excluido(corrida):
    assert (corrida["o1"].exclusiones.motivo == "Duplicado exacto").sum() == 1


def test_cuadre_de_exclusiones(corrida):
    texto = (corrida["base"] / "docs" / "exclusiones.md").read_text(encoding="utf-8")
    assert "| EKBE | 8 | 1 | 7 |" in texto
