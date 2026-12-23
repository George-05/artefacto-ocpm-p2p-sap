"""CP-06 — Partición de equivalencia: órdenes con y sin solicitud (RF-02, RF-03)."""


def _acts(df, caso):
    return list(df[df.caso == caso].actividad)


def test_orden_con_solicitud(corrida):
    assert _acts(corrida["c1"], "4500000001")[0] == "Crear solicitud de pedido"
    assert _acts(corrida["o2"], "4500000001")[:2] == ["Crear solicitud de pedido"] * 2


def test_orden_sin_solicitud(corrida):
    for df in (corrida["c1"], corrida["o2"]):
        assert "Crear solicitud de pedido" not in _acts(df, "4500000002")


def test_solicitud_sin_orden_solo_en_O1(corrida):
    assert "EV-SOL-0001000002" in set(corrida["o1"].eventos.evento_id)
    assert "EV-SOL-0001000002" not in set(corrida["o2"].evento_id)
