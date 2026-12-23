"""RF-03 — Construcción de O2: registro aplanado con la orden de compra (EBELN) como caso.

Algoritmo (docs/mapeo.md, sección 4): se reproduce la extracción tradicional que une cada
tabla con la orden de compra a nivel de FILA de origen.
- Cada fila de origen vinculada a una orden genera una fila de O2 en el caso de esa orden
  (EBAN por posición de solicitud, EKPO por posición de orden, EKBE por posición de documento
  de material, RSEG por posición de factura, partidas de pago por cada posición de la factura
  pagada, CDPOS por campo modificado).
- Un evento vinculado a n órdenes se replica en los n casos (convergencia entre casos) y uno
  con varias filas en la misma orden se repite dentro del caso (convergencia dentro del caso).
- Un evento sin orden vinculada no aparece en O2 (deficiencia).
"""
import pandas as pd

from src.ocel.construir import O1, RANGO


def aplanar(o1: O1) -> pd.DataFrame:
    bukrs_oc = o1.objetos.set_index("objeto_id").bukrs
    f = o1.filas.merge(o1.eventos[["evento_id", "actividad", "timestamp", "bukrs"]], on="evento_id")
    f = f.rename(columns={"ebeln": "caso"})
    f["bukrs"] = ("OC-" + f.caso).map(bukrs_oc).fillna(f.bukrs)
    f["rango"] = f.actividad.map(RANGO)
    f = f.sort_values(["caso", "timestamp", "rango", "ebelp", "evento_id"]).drop(columns="rango")
    f = f.reset_index(drop=True)
    f.insert(0, "fila_id", [f"F{i + 1:07d}" for i in range(len(f))])
    return f[["fila_id", "caso", "evento_id", "actividad", "timestamp", "bukrs", "ebelp", "documento"]]


def casos_o1(o1: O1) -> pd.DataFrame:
    """Caso de O1 por orden de compra (DEC-09): eventos de los objetos alcanzables desde la orden
    (orden → posiciones → solicitudes, entradas y facturas → pagos), cada evento una sola vez."""
    r = o1.o2o
    ordenes = o1.objetos[o1.objetos.tipo == "orden"].objeto_id
    pos = r[r.relacion == "orden-posicion"].rename(columns={"origen": "oc", "destino": "obj"})[["oc", "obj"]]
    sol = pos.merge(r[r.relacion == "solicitud-posicion"], left_on="obj", right_on="destino")[["oc", "origen"]]
    sig = pos.merge(r[r.relacion.isin(["posicion-entrada", "posicion-factura"])],
                    left_on="obj", right_on="origen")[["oc", "destino"]]
    pag = sig.merge(r[r.relacion == "factura-pago"], left_on="destino", right_on="origen")[["oc", "destino_y"]]
    alcance = pd.concat([
        pd.DataFrame({"oc": ordenes, "obj": ordenes}), pos,
        sol.set_axis(["oc", "obj"], axis=1), sig.set_axis(["oc", "obj"], axis=1),
        pag.set_axis(["oc", "obj"], axis=1)]).drop_duplicates()
    c = alcance.merge(o1.e2o[["evento_id", "objeto_id"]], left_on="obj", right_on="objeto_id")
    c = c[["oc", "evento_id"]].drop_duplicates()
    c = c.merge(o1.eventos[["evento_id", "actividad", "timestamp", "bukrs"]], on="evento_id")
    c["caso"] = c.oc.str[3:]
    c["bukrs"] = c.oc.map(o1.objetos.set_index("objeto_id").bukrs)
    c["rango"] = c.actividad.map(RANGO)
    c = c.sort_values(["caso", "timestamp", "rango", "evento_id"]).drop(columns=["rango", "oc"])
    return c[["caso", "evento_id", "actividad", "timestamp", "bukrs"]].reset_index(drop=True)
