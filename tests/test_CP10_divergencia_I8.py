"""CP-10 — I8: pares directamente-sigue entre eventos de objetos no relacionados (RF-04, DEC-08)."""
from src.metrics.indicadores import par_incorrecto


def test_regla_de_par_incorrecto():
    obj = {"a": {"posicion": {"P10"}, "factura": {"F1"}},
           "b": {"posicion": {"P20"}, "entrada": {"E1"}},
           "c": {"posicion": {"P10"}, "entrada": {"E2"}},
           "d": {"pago": {"G1"}, "factura": {"F1"}}}
    assert par_incorrecto(obj, "a", "b", "orden")        # posiciones distintas, nada en común
    assert not par_incorrecto(obj, "a", "c", "orden")    # comparten la posición P10
    assert not par_incorrecto(obj, "a", "d", "orden")    # comparten la factura F1
    assert not par_incorrecto(obj, "b", "d", "orden")    # sin tipos en común: no se intercalan


def test_par_divergente_de_la_orden_4500000008(corrida):
    i = corrida["indicadores"]["indicadores"]
    assert i["O1"]["I8_pares"] == 31 and i["O2"]["I8_pares"] == 24
    d = corrida["indicadores"]["desagregados"]
    o1 = d[(d.indicador == "I8") & (d.registro == "O1") & (d.dimension == "actividad")].set_index("valor")
    assert o1.loc["Registrar factura", "numerador"] == 1
    assert o1.numerador.sum() == 1
