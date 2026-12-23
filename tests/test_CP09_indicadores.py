"""CP-09 — I1–I13 coinciden con los valores calculados a mano sobre los datos sintéticos (RF-04).

Oráculo manual (ver tests/fixtures/README.md):
- 26 eventos de SAP en el alcance; O1 tiene 25 (factura 5100000007 sin marca de tiempo).
- O2: 30 filas, 23 eventos distintos (se pierden SOL 1000002, factura 5100000004 y 5100000007).
- 28 relaciones O2O en SAP; O1 conserva 27; O2 representa 24 (8 orden–pos., 3 sol.–pos.,
  6 pos.–entrada, 7 pos.–factura, 0 factura–pago).
- Pares directamente-sigue: O1 31 (1 incorrecto), O2 24 (1 incorrecto): factura 5100000006
  (pos. 20) seguida de la entrada 5000000004 (pos. 10) en la orden 4500000008.
- Ciclo por orden (días): 45,625; 19,4583; 10,4583; 1,5; 364,0; 29,5 → media 78,4236.
"""
import pytest

O1 = {"I1": 6, "I2": 62, "I3": 27, "I4": 18, "I5": 20, "I6": 100 / 26, "I7": 0.0, "I8": 100 / 31,
      "I9": 2700 / 28, "I10": 6, "I11": 100.0, "I12": 470.5417 / 6}
O2 = {"I6": 300 / 26, "I7": 700 / 30, "I8": 100 / 24, "I9": 2400 / 28, "I10": 6, "I11": 100.0,
      "I12": 470.5417 / 6}


@pytest.mark.parametrize("registro,esperado", [("O1", O1), ("O2", O2)])
def test_valores(corrida, registro, esperado):
    obtenido = corrida["indicadores"]["indicadores"][registro]
    for k, v in esperado.items():
        tol = 0 if isinstance(v, int) else 0.01
        assert obtenido[k] == pytest.approx(v, abs=tol), k


def test_I4_I5_por_tipo(corrida):
    o1 = corrida["indicadores"]["indicadores"]["O1"]
    assert o1["I4_por_tipo"] == {"solicitud": 1, "orden": 6, "posicion": 6, "entrada": 2, "factura": 2, "pago": 1}
    assert o1["I5_por_tipo"] == {"orden": 9, "posicion": 9, "factura": 2}


def test_I12_por_orden(corrida):
    ciclo = corrida["indicadores"]["tiempos"]["O1"]["I12"].round(4).to_dict()
    assert ciclo == {"4500000001": 45.625, "4500000002": 19.4583, "4500000003": 10.4583,
                     "4500000004": 1.5, "4500000007": 364.0, "4500000008": 29.5}


def test_variantes_difieren_por_duplicacion(corrida):
    v = corrida["indicadores"]["variantes"]
    assert set(v["O1"].index) != set(v["O2"].index)
    assert ("Crear orden de compra", "Borrar posición de orden de compra") in set(v["O2"].index)


def test_I13_O2_incluye_intervalos_cero_por_duplicados(corrida):
    t = corrida["indicadores"]["tiempos"]
    assert (t["O2"]["I13"] == 0).sum() > (t["O1"]["I13"] == 0).sum()


def test_desagregado_por_actividad_y_sociedad(corrida):
    d = corrida["indicadores"]["desagregados"]
    for i in ("I6", "I7", "I8", "I9"):
        assert "bukrs" in set(d[d.indicador == i].dimension)
    i6 = d[(d.indicador == "I6") & (d.registro == "O1") & (d.dimension == "bukrs")].set_index("valor")
    assert i6.denominador.to_dict() == {"CL01": 4, "EC01": 8, "PE01": 14}
    assert i6.numerador.to_dict() == {"CL01": 0, "EC01": 1, "PE01": 0}
