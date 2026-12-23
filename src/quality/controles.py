"""RF-10 / RD-02 — Controles de calidad sobre O1 y registro de exclusiones.

Las exclusiones (duplicados exactos, fuera de periodo, marcas nulas, eventos sin objeto) se
deciden al construir O1 (src/ocel/construir.py). Aquí se resumen y se detectan secuencias del
P2P que SAP no debería permitir o que son malas prácticas; estas no se excluyen: se reportan.
"""
import pandas as pd

from src.ocel.construir import O1

# La recepción de servicios (hoja de entrada) cumple el papel de la entrada de mercancía (DEF-03)
RECEPCION = ("Registrar entrada de mercancía", "Registrar hoja de entrada de servicios")


def anomalias(o1: O1) -> dict:
    ev = o1.eventos.set_index("evento_id")
    e2o = o1.e2o.merge(o1.eventos[["evento_id", "actividad", "timestamp"]], on="evento_id")

    def primero(tipo, *actividades):
        x = e2o[(e2o.tipo == tipo) & e2o.actividad.isin(actividades)]
        return x.groupby("objeto_id").timestamp.min()

    # Pago antes del registro de la factura que paga (imposible en SAP)
    fp = o1.o2o[o1.o2o.relacion == "factura-pago"]
    t_fac = primero("factura", "Registrar factura")
    t_pag = primero("pago", "Pagar factura")
    pago_antes = int((fp.destino.map(t_pag) < fp.origen.map(t_fac)).sum())

    # Factura registrada antes de la primera entrada de mercancía de la posición (mala práctica)
    em = primero("posicion", *RECEPCION)
    fa = primero("posicion", "Registrar factura")
    ambos = em.index.intersection(fa.index)
    factura_antes_em = int((fa[ambos] < em[ambos]).sum())

    # Anulación de entrada sin una entrada registrada antes en la misma posición
    an = e2o[(e2o.tipo == "posicion") & (e2o.actividad == "Anular entrada de mercancía")]
    anul_sin_em = int(sum(1 for r in an.itertuples() if not (em.get(r.objeto_id, pd.NaT) <= r.timestamp)))

    gran = o1.eventos.groupby("actividad").granularidad.agg(lambda s: ", ".join(sorted(set(s))))
    return {
        "pago_antes_de_factura": pago_antes,
        "factura_antes_de_entrada": factura_antes_em,
        "anulacion_entrada_sin_entrada": anul_sin_em,
        "eventos_granularidad_dia": int((o1.eventos.granularidad == "día").sum()),
        "actividades_granularidad_mixta": sorted(a for a, g in gran.items() if "," in g),
        "granularidad_por_actividad": gran.to_dict(),
        "eventos_sin_objeto_en_O1": int((~ev.index.isin(o1.e2o.evento_id)).sum()),
    }


def conciliacion_posiciones(o1: O1) -> pd.DataFrame:
    """Tabla de decisión orden–entrada–factura por posición (CP-12)."""
    x = o1.e2o.merge(o1.eventos[["evento_id", "actividad"]], on="evento_id")
    x = x[x.tipo == "posicion"]
    pos = o1.objetos[o1.objetos.tipo == "posicion"].objeto_id
    em = set(x[x.actividad.isin(RECEPCION)].objeto_id)
    fa = set(x[x.actividad == "Registrar factura"].objeto_id)
    regla = {(True, True): "Conciliación 3 vías (orden, entrada y factura)",
             (False, True): "Factura sin entrada de mercancía",
             (True, False): "Entrada sin factura (pendiente de facturar)",
             (False, False): "Sin entrada ni factura (abierta)"}
    return pd.DataFrame({"posicion": pos, "tiene_entrada": pos.isin(em), "tiene_factura": pos.isin(fa)}) \
        .assign(categoria=lambda d: [regla[(a, b)] for a, b in zip(d.tiene_entrada, d.tiene_factura)]) \
        .reset_index(drop=True)


def resumen_exclusiones(o1: O1) -> pd.DataFrame:
    if o1.exclusiones.empty:
        return pd.DataFrame(columns=["tabla", "motivo", "registros", "cuenta_I6"])
    return (o1.exclusiones.groupby(["tabla", "motivo", "cuenta_I6"]).size()
            .rename("registros").reset_index()[["tabla", "motivo", "registros", "cuenta_I6"]])


def escribir_exclusiones(o1: O1, ruta, entrada: dict, fecha: str) -> None:
    res = resumen_exclusiones(o1)
    md = ["# Registros excluidos con motivo (RF-10)", "",
          f"- Generado por `src/quality/controles.py` · {fecha}",
          "- `cuenta_I6 = True`: el evento está en el alcance de SAP y falta en el registro (cuenta como "
          "evento faltante en I6). `False`: fuera del alcance (periodo, mapeo) o duplicado de fila.", "",
          "## Cuadre por tabla (registros de entrada = usados + excluidos)", "",
          "| Tabla | Filas de entrada | Excluidas | Usadas |", "|---|---|---|---|"]
    por_tabla = o1.exclusiones[o1.exclusiones.tabla.isin(entrada)].groupby("tabla").size()
    for t, n in entrada.items():
        x = int(por_tabla.get(t, 0))
        md.append(f"| {t} | {n} | {x} | {n - x} |")
    md += ["", "## Resumen por motivo", "", "| Tabla | Motivo | Registros | Cuenta en I6 |", "|---|---|---|---|"]
    md += [f"| {r.tabla} | {r.motivo} | {r.registros} | {'Sí' if r.cuenta_I6 else 'No'} |" for r in res.itertuples()]
    if res.empty:
        md.append("| — | Sin exclusiones | 0 | — |")
    md += ["", "## Detalle", "", "| Tabla | Clave | Motivo |", "|---|---|---|"]
    md += [f"| {r.tabla} | {r.clave} | {r.motivo} |" for r in o1.exclusiones.itertuples()]
    ruta.write_text("\n".join(md) + "\n", encoding="utf-8")
