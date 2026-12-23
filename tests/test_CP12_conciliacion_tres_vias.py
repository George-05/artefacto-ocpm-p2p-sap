"""CP-12 — Tabla de decisión orden–entrada–factura por posición (RF-02)."""
from src.quality.controles import conciliacion_posiciones


def test_tabla_de_decision(corrida):
    c = conciliacion_posiciones(corrida["o1"]).set_index("posicion").categoria
    assert c["POS-4500000001-00010"] == "Conciliación 3 vías (orden, entrada y factura)"
    assert c["POS-4500000008-00020"] == "Factura sin entrada de mercancía"
    assert c["POS-4500000004-00010"] == "Sin entrada ni factura (abierta)"
    assert c.value_counts().to_dict() == {"Conciliación 3 vías (orden, entrada y factura)": 5,
                                          "Sin entrada ni factura (abierta)": 2,
                                          "Factura sin entrada de mercancía": 1}
