"""RF-04 — Indicadores I1–I13 (Tabla 3 de la tesis).

Definiciones operativas que no están explícitas en la fórmula: docs/decisiones.md
(DEC-08 relación de un par directamente-sigue, DEC-09 caso de O1, DEC-10 unidades de tiempo).
"""
from collections import defaultdict

import pandas as pd

from src.ocel.construir import O1, RANGO

FICHA = [
    ("I1", "Número de tipos de objeto del OCEL", "VI", "Conteo de tipos de objeto distintos"),
    ("I2", "Número de relaciones evento–objeto", "VI", "Conteo de vínculos entre eventos y objetos"),
    ("I3", "Número de relaciones objeto–objeto", "VI", "Conteo de vínculos entre objetos"),
    ("I4", "Número de actividades del OC-DFG", "VI", "Conteo de actividades distintas por tipo de objeto"),
    ("I5", "Número de arcos del OC-DFG", "VI", "Conteo de relaciones de directamente-sigue por tipo de objeto"),
    ("I6", "% de eventos faltantes (deficiencia)", "VD-D1",
     "[(eventos en tablas de SAP − eventos distintos en el registro) / eventos en tablas de SAP] × 100"),
    ("I7", "% de eventos duplicados (convergencia)", "VD-D1",
     "[(eventos en el registro − eventos distintos en el registro) / eventos en el registro] × 100"),
    ("I8", "% de pares de directamente-sigue incorrectos (divergencia)", "VD-D1",
     "(pares entre eventos de objetos no relacionados / total de pares) × 100"),
    ("I9", "% de relaciones objeto–objeto preservadas", "VD-D1",
     "(relaciones representadas en el registro / relaciones existentes en SAP) × 100"),
    ("I10", "Número de variantes", "VD-D2", "Conteo de secuencias únicas de actividades"),
    ("I11", "% de casos en las diez variantes más frecuentes", "VD-D2",
     "(casos en las diez variantes más frecuentes / total de casos) × 100"),
    ("I12", "Tiempo de ciclo de extremo a extremo (días)", "VD-D2",
     "Marca de tiempo del último evento − marca de tiempo del primer evento, por orden de compra"),
    ("I13", "Tiempo entre actividades consecutivas (días)", "VD-D2",
     "Marca de tiempo de la actividad siguiente − marca de tiempo de la actividad anterior"),
]

DIA = pd.Timedelta(days=1)


def _pct(num, den):
    return round(100 * num / den, 4) if den else None


# ---------------- VI: I1–I5 (solo O1) ----------------
def pares_o1(o1: O1) -> pd.DataFrame:
    """Pares directamente-sigue del OC-DFG: en el ciclo de vida de cada objeto."""
    x = o1.e2o.merge(o1.eventos[["evento_id", "actividad", "timestamp"]], on="evento_id")
    x["rango"] = x.actividad.map(RANGO)
    x = x.sort_values(["objeto_id", "timestamp", "rango", "evento_id"])
    sig = x.groupby("objeto_id").shift(-1)
    p = pd.DataFrame({"objeto_id": x.objeto_id, "tipo": x.tipo, "e1": x.evento_id, "a1": x.actividad,
                      "e2": sig.evento_id, "a2": sig.actividad}).dropna(subset=["e2"])
    return p.reset_index(drop=True)


def vi(o1: O1, pares: pd.DataFrame) -> dict:
    act_tipo = o1.e2o.merge(o1.eventos[["evento_id", "actividad"]], on="evento_id") \
        .groupby("tipo").actividad.nunique()
    arcos_tipo = pares.drop_duplicates(["tipo", "a1", "a2"]).groupby("tipo").size()
    return {
        "I1": int(o1.objetos.tipo.nunique()),
        "I2": int(len(o1.e2o)),
        "I3": int(len(o1.o2o)),
        "I4": int(act_tipo.sum()),
        "I5": int(arcos_tipo.sum()),
        "I4_por_tipo": act_tipo.to_dict(),
        "I5_por_tipo": arcos_tipo.to_dict(),
    }


# ---------------- I8: relación entre eventos de un par ----------------
def _objetos_por_tipo(o1: O1) -> dict:
    d = defaultdict(lambda: defaultdict(set))
    for r in o1.e2o.itertuples():
        d[r.evento_id][r.tipo].add(r.objeto_id)
    return d


def par_incorrecto(obj, e1, e2, tipo_secuencia) -> bool:
    """DEC-08: el par es incorrecto si ambos eventos se refieren a objetos de algún tipo común
    (distinto del tipo cuya secuencia se analiza) y, para todos esos tipos, los objetos son
    distintos: son eventos de objetos no relacionados intercalados en la misma secuencia."""
    comunes = (set(obj[e1]) & set(obj[e2])) - {tipo_secuencia}
    return bool(comunes) and all(not (obj[e1][t] & obj[e2][t]) for t in comunes)


# ---------------- VD-D1 y VD-D2 ----------------
def _secuencias(df: pd.DataFrame) -> pd.Series:
    return df.groupby("caso").actividad.agg(tuple)


def _tiempos(df: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    g = df.groupby("caso").timestamp
    ciclo = (g.max() - g.min()) / DIA
    d = df.assign(delta=g.diff() / DIA).dropna(subset=["delta"])
    return ciclo, d.groupby("caso").delta.mean(), d


def calcular(o1: O1, o2: pd.DataFrame, c1: pd.DataFrame) -> dict:
    pares1 = pares_o1(o1)
    res = {"O1": vi(o1, pares1), "O2": {}}
    ev = o1.eventos.set_index("evento_id")
    obj = _objetos_por_tipo(o1)
    tipo_obj = o1.objetos.set_index("objeto_id")
    o2e = o2.merge(o1.eventos[["evento_id", "bukrs"]].rename(columns={"bukrs": "bukrs_evento"}), on="evento_id")

    # I6 — eventos faltantes (denominador: eventos de SAP dentro del alcance)
    sap = o1.candidatos[o1.candidatos.cuenta_I6]
    reg = {"O1": o1.eventos[["evento_id", "actividad", "bukrs"]],
           "O2": o2e.drop_duplicates("evento_id")[["evento_id", "actividad", "bukrs_evento"]]
           .rename(columns={"bukrs_evento": "bukrs"})}
    desag = []
    for k, r in reg.items():
        res[k]["I6"] = _pct(len(sap) - r.evento_id.nunique(), len(sap))
        for dim in ("actividad", "bukrs"):
            n_sap = sap.groupby(dim).size()
            n_reg = r.groupby(dim).evento_id.nunique().reindex(n_sap.index, fill_value=0)
            for v in n_sap.index:
                desag.append(dict(registro=k, indicador="I6", dimension=dim, valor=v,
                                  numerador=int(n_sap[v] - n_reg[v]), denominador=int(n_sap[v]),
                                  porcentaje=_pct(n_sap[v] - n_reg[v], n_sap[v])))

    # I7 — eventos duplicados
    filas = {"O1": o1.eventos[["evento_id", "actividad", "bukrs"]],
             "O2": o2e[["evento_id", "actividad", "bukrs_evento"]].rename(columns={"bukrs_evento": "bukrs"})}
    for k, f in filas.items():
        res[k]["I7"] = _pct(len(f) - f.evento_id.nunique(), len(f))
        for dim in ("actividad", "bukrs"):
            for v, g in f.groupby(dim):
                desag.append(dict(registro=k, indicador="I7", dimension=dim, valor=v,
                                  numerador=int(len(g) - g.evento_id.nunique()), denominador=int(len(g)),
                                  porcentaje=_pct(len(g) - g.evento_id.nunique(), len(g))))

    # I8 — pares directamente-sigue incorrectos
    p1 = pares1.assign(bukrs=pares1.objeto_id.map(tipo_obj.bukrs))
    p1["incorrecto"] = [par_incorrecto(obj, r.e1, r.e2, r.tipo) for r in p1.itertuples()]
    s2 = o2.groupby("caso").shift(-1)
    p2 = pd.DataFrame({"e1": o2.evento_id, "a1": o2.actividad, "e2": s2.evento_id, "bukrs": o2.bukrs}).dropna(subset=["e2"])
    p2["incorrecto"] = [par_incorrecto(obj, r.e1, r.e2, "orden") for r in p2.itertuples()]
    for k, p in (("O1", p1), ("O2", p2)):
        res[k]["I8"] = _pct(int(p.incorrecto.sum()), len(p))
        res[k]["I8_pares"] = int(len(p))
        for dim, col in (("actividad", "a1"), ("bukrs", "bukrs")):
            for v, g in p.groupby(col):
                desag.append(dict(registro=k, indicador="I8", dimension=dim, valor=v,
                                  numerador=int(g.incorrecto.sum()), denominador=int(len(g)),
                                  porcentaje=_pct(int(g.incorrecto.sum()), len(g))))

    # I9 — relaciones objeto–objeto preservadas
    rs = o1.relaciones_sap
    clave = lambda a, b: frozenset((a, b))
    en_o1 = {clave(r.origen, r.destino) for r in o1.o2o.itertuples()}
    en_o2 = set()
    for r in o2.itertuples():
        if r.ebelp:
            pos = f"POS-{r.caso}-{r.ebelp}"
            en_o2.add(clave(f"OC-{r.caso}", pos))
            if r.documento:
                en_o2.add(clave(r.documento, pos))
    for k, conj in (("O1", en_o1), ("O2", en_o2)):
        ok = pd.Series([clave(r.origen, r.destino) in conj for r in rs.itertuples()], index=rs.index, dtype=bool)
        res[k]["I9"] = _pct(int(ok.sum()), len(rs))
        for dim, col in (("relacion", "relacion"), ("bukrs", "bukrs")):
            for v, g in ok.groupby(rs[col]):
                desag.append(dict(registro=k, indicador="I9", dimension=dim, valor=v,
                                  numerador=int(g.sum()), denominador=int(len(g)), porcentaje=_pct(int(g.sum()), len(g))))

    # I10–I13 — variantes y tiempos por orden de compra
    tiempos = {}
    variantes = {}
    for k, df in (("O1", c1), ("O2", o2)):
        seq = _secuencias(df)
        frec = seq.value_counts()
        res[k]["I10"] = int(len(frec))
        res[k]["I11"] = _pct(int(frec.head(10).sum()), len(seq))
        ciclo, inter_caso, deltas = _tiempos(df)
        res[k]["I12"] = round(float(ciclo.mean()), 4) if len(ciclo) else None
        res[k]["I13"] = round(float(deltas.delta.mean()), 4) if len(deltas) else None
        res[k]["casos"] = int(len(seq))
        tiempos[k] = {"I12": ciclo, "I13_caso": inter_caso, "I13": deltas.delta}
        variantes[k] = frec
    return {"indicadores": res, "desagregados": pd.DataFrame(desag), "tiempos": tiempos,
            "variantes": variantes}
