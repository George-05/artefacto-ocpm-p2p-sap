"""CP-04 — Todo evento de O1 tiene objeto; las relaciones O2O tienen ambos extremos (RF-02)."""
from src.ocel.construir import RELACIONES, TIPOS


def test_todo_evento_tiene_al_menos_un_objeto(corrida):
    o1 = corrida["o1"]
    assert set(o1.eventos.evento_id) <= set(o1.e2o.evento_id)


def test_eventos_unicos(corrida):
    assert corrida["o1"].eventos.evento_id.is_unique


def test_relaciones_con_ambos_extremos(corrida):
    o1 = corrida["o1"]
    ids = set(o1.objetos.objeto_id)
    assert o1.o2o.origen.isin(ids).all() and o1.o2o.destino.isin(ids).all()
    assert set(o1.e2o.objeto_id) <= ids


def test_existen_los_seis_tipos_y_las_cinco_relaciones(corrida):
    o1 = corrida["o1"]
    assert set(o1.objetos.tipo) == set(TIPOS)
    assert set(o1.o2o.relacion) == set(RELACIONES)
