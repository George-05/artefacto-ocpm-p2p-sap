"""CP-11 — Transiciones de estado: secuencias prohibidas o malas prácticas del P2P (RF-10)."""


def test_detecta_pago_antes_de_factura(corrida):
    assert corrida["calidad"]["pago_antes_de_factura"] == 1


def test_detecta_factura_antes_de_entrada(corrida):
    assert corrida["calidad"]["factura_antes_de_entrada"] == 1


def test_anulacion_con_entrada_previa_no_es_anomalia(corrida):
    assert corrida["calidad"]["anulacion_entrada_sin_entrada"] == 0


def test_las_anomalias_se_reportan_no_se_excluyen(corrida):
    assert "EV-PAG-EC01-2025-1500000003" in set(corrida["o1"].eventos.evento_id)
