"""RD-04 — Validación cruzada de O1 con los conteos de control obtenidos directamente en SAP.

Lee la tabla de docs/conteos_control.md (filas: | Objeto | BUKRS | Documentos |) y compara:
diferencia no explicada = conteo SAP − documentos en O1 − exclusiones documentadas (cuenta en I6).
"""
import re

import pandas as pd

from src.ocel.construir import O1

OBJETOS = {
    "Solicitudes de pedido": "solicitud",
    "Órdenes de compra": "orden",
    "Entradas de mercancía": "entrada",
    "Hojas de entrada de servicios": "hoja de servicios",
    "Facturas de proveedor (RBKP)": "factura",
    "Pagos (documentos de compensación)": "pago",
}
FUENTE_EXCLUSION = {"solicitud": "EBAN", "orden": "EKKO/EKPO", "entrada": "EKBE",
                    "factura": "RBKP/RSEG", "pago": "BSEG/BKPF"}


def leer_conteos(ruta) -> pd.DataFrame:
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 3 and celdas[0] in OBJETOS and re.fullmatch(r"\d+", celdas[2]):
            filas.append({"objeto": celdas[0], "bukrs": celdas[1], "sap": int(celdas[2])})
    return pd.DataFrame(filas, columns=["objeto", "bukrs", "sap"])


def documentos_o1(o1: O1) -> pd.DataFrame:
    ob = o1.objetos[o1.objetos.origen == "extraído"].copy()
    # Entradas: la consulta 11 cuenta por separado mercancía (VGABE 1) y servicios (VGABE 9) (DEF-03)
    act = o1.e2o.merge(o1.eventos[["evento_id", "actividad"]], on="evento_id")
    servicios = set(act[(act.tipo == "entrada")
                        & act.actividad.str.contains("hoja de entrada de servicios")].objeto_id)
    ob.loc[ob.objeto_id.isin(servicios), "tipo"] = "hoja de servicios"
    n = ob.groupby(["tipo", "bukrs"]).size().rename("o1").reset_index()
    # Los documentos de anulación de factura son documentos RBKP propios: se suman a facturas
    anul = o1.eventos[o1.eventos.actividad == "Anular factura"].groupby("bukrs").size()
    for b, k in anul.items():
        m = (n.tipo == "factura") & (n.bukrs == b)
        n.loc[m, "o1"] += k
    return n


def comparar(o1: O1, conteos: pd.DataFrame) -> pd.DataFrame:
    if conteos.empty:
        return pd.DataFrame(columns=["objeto", "bukrs", "sap", "o1", "excluidos", "diferencia_no_explicada"])
    c = conteos.assign(tipo=conteos.objeto.map(OBJETOS))
    c = c.merge(documentos_o1(o1), on=["tipo", "bukrs"], how="left").fillna({"o1": 0})
    ex = o1.candidatos[(o1.candidatos.motivo != "") & o1.candidatos.cuenta_I6]
    fuente = {"EV-SOL": "solicitud", "EV-OC-": "orden", "EV-EM-": "entrada", "EV-FAC": "factura", "EV-PAG": "pago"}
    ex = ex.assign(tipo=ex.evento_id.str[:6].map(fuente))
    ex.loc[ex.actividad.str.contains("hoja de entrada de servicios"), "tipo"] = "hoja de servicios"
    ex = ex.groupby(["tipo", "bukrs"]).size().rename("excluidos")
    c = c.merge(ex.reset_index(), on=["tipo", "bukrs"], how="left").fillna({"excluidos": 0})
    c["o1"] = c.o1.astype(int)
    c["excluidos"] = c.excluidos.astype(int)
    c["diferencia_no_explicada"] = c.sap - c.o1 - c.excluidos
    return c[["objeto", "bukrs", "sap", "o1", "excluidos", "diferencia_no_explicada"]]
