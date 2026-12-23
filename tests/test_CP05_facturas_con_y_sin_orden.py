"""CP-05 — Partición de equivalencia: facturas con y sin orden de compra (RF-02, RF-03)."""


def test_factura_con_orden_en_O1_y_O2(corrida):
    o2 = corrida["o2"]
    assert "EV-FAC-2025-5100000001" in set(corrida["o1"].eventos.evento_id)
    assert set(o2[o2.evento_id == "EV-FAC-2025-5100000001"].caso) == {"4500000001"}


def test_factura_sin_orden_solo_en_O1(corrida):
    o1 = corrida["o1"]
    assert "EV-FAC-2025-5100000004" in set(o1.eventos.evento_id)
    assert set(o1.e2o[o1.e2o.evento_id == "EV-FAC-2025-5100000004"].objeto_id) == {"FAC-2025-5100000004"}
    assert "EV-FAC-2025-5100000004" not in set(corrida["o2"].evento_id)


def test_factura_de_dos_ordenes_se_replica_en_O2(corrida):
    o2 = corrida["o2"]
    assert set(o2[o2.evento_id == "EV-FAC-2025-5100000003"].caso) == {"4500000002", "4500000003"}
    assert (corrida["o1"].eventos.evento_id == "EV-FAC-2025-5100000003").sum() == 1
