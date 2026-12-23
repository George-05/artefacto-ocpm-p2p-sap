"""CP-14 — Estructura y valores de la ficha de indicadores en Excel (RF-06)."""
import pandas as pd


def test_ficha(corrida):
    f = pd.read_excel(corrida["base"] / "out" / "ficha_indicadores.xlsx", sheet_name="Ficha")
    assert list(f.columns) == ["ID", "Indicador", "Dimensión", "Fórmula", "Valor O1", "Valor O2",
                               "Diferencia (O1 − O2)"]
    assert list(f.ID) == [f"I{i}" for i in range(1, 14)]
    assert (f[f.ID.isin(["I1", "I2", "I3", "I4", "I5"])]["Valor O2"] == "no aplica").all()
    ind = corrida["indicadores"]["indicadores"]
    fila = f.set_index("ID")
    assert float(fila.loc["I7", "Valor O2"]) == ind["O2"]["I7"]
    assert float(fila.loc["I6", "Diferencia (O1 − O2)"]) == round(ind["O1"]["I6"] - ind["O2"]["I6"], 4)


def test_hojas_desagregadas(corrida):
    hojas = pd.ExcelFile(corrida["base"] / "out" / "ficha_indicadores.xlsx").sheet_names
    assert {"I6-I9 por actividad", "I6-I9 por sociedad", "Tiempos", "Pruebas HE2"} <= set(hojas)
