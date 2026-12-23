"""CP-08 — Réplicas y pérdidas de eventos en O2 frente a lo calculado a mano (RF-03)."""


def test_filas_y_eventos_distintos(corrida):
    o2 = corrida["o2"]
    assert len(o2) == 30
    assert o2.evento_id.nunique() == 23
    assert o2.caso.ne("").all()


def test_eventos_perdidos(corrida):
    sap = corrida["o1"].candidatos
    sap = set(sap[sap.cuenta_I6].evento_id)
    assert sap - set(corrida["o2"].evento_id) == {
        "EV-SOL-0001000002", "EV-FAC-2025-5100000004", "EV-FAC-2025-5100000007"}


def test_replica_dentro_del_caso(corrida):
    caso = corrida["o2"][corrida["o2"].caso == "4500000001"]
    assert (caso.evento_id == "EV-OC-4500000001").sum() == 2
    assert (caso.evento_id == "EV-PAG-PE01-2025-1500000001").sum() == 2


def test_O1_y_O2_desde_los_mismos_eventos(corrida):
    assert set(corrida["o2"].evento_id) <= set(corrida["o1"].eventos.evento_id)
