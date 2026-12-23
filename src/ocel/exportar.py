"""RF-05 — Exportación de O1 (y de O2 para comparar en OC-PM) a formatos OCEL.

- OCEL 1.0 JSON (`.jsonocel`): formato que importa OC-PM. No representa relaciones objeto–objeto.
- OCEL 2.0 JSON: conserva las relaciones objeto–objeto (DEC-06).
Incluye validadores estructurales (claves obligatorias e integridad referencial).
"""
import json

import pandas as pd

from src.ocel.construir import O1

NOMBRE_TIPO = {"solicitud": "solicitud de pedido", "orden": "orden de compra",
               "posicion": "posición de orden", "entrada": "entrada de mercancía",
               "factura": "factura", "pago": "pago"}


def _iso(ts) -> str:
    return pd.Timestamp(ts).strftime("%Y-%m-%dT%H:%M:%S")


def ocel1(o1: O1) -> dict:
    omap = o1.e2o.groupby("evento_id").objeto_id.apply(list).to_dict()
    tipos = sorted(o1.objetos.tipo.map(NOMBRE_TIPO).unique())
    return {
        "ocel:global-event": {"ocel:activity": "__INVALID__"},
        "ocel:global-object": {"ocel:type": "__INVALID__"},
        "ocel:global-log": {"ocel:attribute-names": ["sociedad", "usuario"], "ocel:object-types": tipos,
                            "ocel:version": "1.0", "ocel:ordering": "timestamp"},
        "ocel:events": {
            e.evento_id: {"ocel:activity": e.actividad, "ocel:timestamp": _iso(e.timestamp),
                          "ocel:omap": omap.get(e.evento_id, []),
                          "ocel:vmap": {"sociedad": e.bukrs, "usuario": e.usuario}}
            for e in o1.eventos.itertuples()},
        "ocel:objects": {
            o.objeto_id: {"ocel:type": NOMBRE_TIPO[o.tipo], "ocel:ovmap": {"sociedad": o.bukrs}}
            for o in o1.objetos.itertuples()},
    }


def ocel2(o1: O1) -> dict:
    rel_e = o1.e2o.groupby("evento_id")[["objeto_id", "tipo"]].apply(
        lambda g: [{"objectId": r.objeto_id, "qualifier": r.tipo} for r in g.itertuples()]).to_dict()
    rel_o = o1.o2o.groupby("origen")[["destino", "relacion"]].apply(
        lambda g: [{"objectId": r.destino, "qualifier": r.relacion} for r in g.itertuples()]).to_dict()
    return {
        "objectTypes": [{"name": NOMBRE_TIPO[t], "attributes": [{"name": "sociedad", "type": "string"}]}
                        for t in sorted(o1.objetos.tipo.unique())],
        "eventTypes": [{"name": a, "attributes": [{"name": "sociedad", "type": "string"},
                                                   {"name": "usuario", "type": "string"}]}
                       for a in sorted(o1.eventos.actividad.unique())],
        "objects": [{"id": o.objeto_id, "type": NOMBRE_TIPO[o.tipo],
                     "attributes": [{"name": "sociedad", "time": "1970-01-01T00:00:00", "value": o.bukrs}],
                     "relationships": rel_o.get(o.objeto_id, [])} for o in o1.objetos.itertuples()],
        "events": [{"id": e.evento_id, "type": e.actividad, "time": _iso(e.timestamp),
                    "attributes": [{"name": "sociedad", "value": e.bukrs}, {"name": "usuario", "value": e.usuario}],
                    "relationships": rel_e.get(e.evento_id, [])} for e in o1.eventos.itertuples()],
    }


def o2_ocel1(o2: pd.DataFrame) -> dict:
    """O2 como OCEL 1.0 con un único tipo de objeto (la orden = caso), para abrirlo también en OC-PM."""
    return {
        "ocel:global-event": {"ocel:activity": "__INVALID__"},
        "ocel:global-object": {"ocel:type": "__INVALID__"},
        "ocel:global-log": {"ocel:attribute-names": ["sociedad"], "ocel:object-types": ["orden de compra"],
                            "ocel:version": "1.0", "ocel:ordering": "timestamp"},
        "ocel:events": {
            r.fila_id: {"ocel:activity": r.actividad, "ocel:timestamp": _iso(r.timestamp),
                        "ocel:omap": [f"OC-{r.caso}"], "ocel:vmap": {"sociedad": r.bukrs}}
            for r in o2.itertuples()},
        "ocel:objects": {f"OC-{c}": {"ocel:type": "orden de compra", "ocel:ovmap": {}}
                         for c in o2.caso.unique()},
    }


def validar_ocel1(d: dict) -> list[str]:
    errores = []
    for k in ("ocel:global-log", "ocel:events", "ocel:objects"):
        if k not in d:
            errores.append(f"falta {k}")
    objetos = d.get("ocel:objects", {})
    tipos = set(d.get("ocel:global-log", {}).get("ocel:object-types", []))
    for oid, o in objetos.items():
        if o.get("ocel:type") not in tipos:
            errores.append(f"objeto {oid}: tipo no declarado")
    for eid, e in d.get("ocel:events", {}).items():
        for k in ("ocel:activity", "ocel:timestamp", "ocel:omap", "ocel:vmap"):
            if k not in e:
                errores.append(f"evento {eid}: falta {k}")
        try:
            pd.Timestamp(e.get("ocel:timestamp"))
        except (ValueError, TypeError):
            errores.append(f"evento {eid}: marca de tiempo inválida")
        if not e.get("ocel:omap"):
            errores.append(f"evento {eid}: sin objetos")
        errores += [f"evento {eid}: objeto {o} inexistente" for o in e.get("ocel:omap", []) if o not in objetos]
    return errores


def validar_ocel2(d: dict) -> list[str]:
    errores = [f"falta {k}" for k in ("objectTypes", "eventTypes", "objects", "events") if k not in d]
    ids = {o["id"] for o in d.get("objects", [])}
    tipos_o = {t["name"] for t in d.get("objectTypes", [])}
    tipos_e = {t["name"] for t in d.get("eventTypes", [])}
    for o in d.get("objects", []):
        if o["type"] not in tipos_o:
            errores.append(f"objeto {o['id']}: tipo no declarado")
        errores += [f"objeto {o['id']}: relación con {r['objectId']} inexistente"
                    for r in o.get("relationships", []) if r["objectId"] not in ids]
    for e in d.get("events", []):
        if e["type"] not in tipos_e:
            errores.append(f"evento {e['id']}: tipo no declarado")
        errores += [f"evento {e['id']}: objeto {r['objectId']} inexistente"
                    for r in e.get("relationships", []) if r["objectId"] not in ids]
    return errores


def guardar(d: dict, ruta) -> None:
    ruta.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
