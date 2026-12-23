"""CP-07 — Valores límite del periodo: 31/12/2024, 01/01/2025, 31/12/2025 y 01/01/2026 (RD-01, RF-10)."""
import pandas as pd

from src.comun import en_periodo


def test_limites_en_la_funcion_de_periodo():
    ts = pd.Series(pd.to_datetime(["2024-12-31 23:59:59", "2025-01-01 00:00:00",
                                   "2025-12-31 23:59:59", "2026-01-01 00:00:00"]))
    assert list(en_periodo(ts)) == [False, True, True, False]


def test_limites_en_el_registro(corrida):
    ev = set(corrida["o1"].eventos.evento_id)
    assert "EV-OC-4500000007" in ev        # 31/12/2025
    assert "EV-SOL-0001000003" in ev       # 01/01/2025
    assert "EV-OC-4500000005" not in ev    # 31/12/2024
    assert "EV-OC-4500000006" not in ev    # 01/01/2026
    ex = corrida["o1"].exclusiones
    assert {"4500000005", "4500000006"} <= set(ex[ex.motivo == "Fuera del periodo 2025"].clave)
    assert not ex[ex.clave.isin(["4500000005", "4500000006"])].cuenta_I6.any()
