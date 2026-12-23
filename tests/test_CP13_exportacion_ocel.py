"""CP-13 — El OCEL exportado es válido y conserva conteos (RF-05). La importación en OC-PM es manual."""
import copy
import json

from src.ocel.exportar import validar_ocel1, validar_ocel2


def _leer(corrida, nombre):
    return json.loads((corrida["base"] / "out" / nombre).read_text(encoding="utf-8"))


def test_sin_errores_de_validacion(corrida):
    assert all(not e for e in corrida["validacion"].values())


def test_releer_conserva_conteos(corrida):
    o1 = corrida["o1"]
    d1 = _leer(corrida, "O1.jsonocel")
    assert len(d1["ocel:events"]) == len(o1.eventos)
    assert len(d1["ocel:objects"]) == len(o1.objetos)
    assert sum(len(e["ocel:omap"]) for e in d1["ocel:events"].values()) == len(o1.e2o)
    d2 = _leer(corrida, "O1_ocel2.json")
    assert sum(len(o["relationships"]) for o in d2["objects"]) == len(o1.o2o)
    assert len(_leer(corrida, "O2.jsonocel")["ocel:events"]) == len(corrida["o2"])


def test_el_validador_detecta_errores(corrida):
    d = copy.deepcopy(_leer(corrida, "O1.jsonocel"))
    eid = next(iter(d["ocel:events"]))
    d["ocel:events"][eid]["ocel:omap"] = ["OBJETO-INEXISTENTE"]
    assert validar_ocel1(d)
    d2 = copy.deepcopy(_leer(corrida, "O1_ocel2.json"))
    d2["events"][0]["type"] = "Actividad no declarada"
    assert validar_ocel2(d2)
