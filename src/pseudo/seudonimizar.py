"""RF-01 / RD-05 — Seudonimización y minimización (primer procesamiento sobre data/raw/).

Técnica: seudonimización determinística por tabla de equivalencias persistente. Cada valor
original distinto de un campo de usuario recibe USR-xxxx y cada proveedor PROV-xxxx; el mismo
original recibe el mismo seudónimo en todas las tablas y en todas las ejecuciones. La tabla de
equivalencias se guarda fuera del repositorio. Se conservan solo los campos permitidos.
"""
import random

import pandas as pd

from src.comun import PERMITIDOS, ROOT, cargar

CAMPOS_USUARIO = ["ERNAM", "USNAM", "USERNAME"]
CAMPOS_PROVEEDOR = ["LIFNR"]
PREFIJO = {"usuario": "USR", "proveedor": "PROV"}


def _cargar_equivalencias(ruta) -> pd.DataFrame:
    if ruta.exists():
        return pd.read_csv(ruta, dtype=str, keep_default_na=False)
    return pd.DataFrame(columns=["tipo", "original", "seudonimo"])


def _asignar(eq: pd.DataFrame, tipo: str, originales: set[str]) -> pd.DataFrame:
    actuales = eq[eq.tipo == tipo]
    nuevos = sorted(originales - set(actuales.original))
    if not nuevos:
        return eq
    random.Random(2025).shuffle(nuevos)  # el orden del seudónimo no revela el orden alfabético
    usados = actuales.seudonimo.str.split("-").str[1].astype(int)
    inicio = (usados.max() if len(usados) else 0) + 1
    ancho = max(4, len(str(inicio + len(nuevos))))
    filas = [{"tipo": tipo, "original": o, "seudonimo": f"{PREFIJO[tipo]}-{inicio + i:0{ancho}d}"}
             for i, o in enumerate(nuevos)]
    return pd.concat([eq, pd.DataFrame(filas)], ignore_index=True)


def ejecutar(raw_dir, pseudo_dir, ruta_eq) -> dict:
    ruta_eq = ruta_eq.resolve()
    if ruta_eq.is_relative_to(ROOT):
        raise ValueError("La tabla de equivalencias debe estar fuera del repositorio (RF-01).")
    pseudo_dir.mkdir(parents=True, exist_ok=True)
    tablas = cargar(raw_dir)

    originales = {"usuario": set(), "proveedor": set()}
    for df in tablas.values():
        for tipo, campos in (("usuario", CAMPOS_USUARIO), ("proveedor", CAMPOS_PROVEEDOR)):
            for c in campos:
                if c in df.columns:
                    originales[tipo] |= set(df[c][df[c] != ""])

    eq = _cargar_equivalencias(ruta_eq)
    for tipo in originales:
        eq = _asignar(eq, tipo, originales[tipo])
    ruta_eq.parent.mkdir(parents=True, exist_ok=True)
    eq.to_csv(ruta_eq, index=False)
    mapa = {t: dict(zip(g.original, g.seudonimo)) for t, g in eq.groupby("tipo")}

    reporte = {"tablas": {}, "usuarios": len(originales["usuario"]),
               "proveedores": len(originales["proveedor"])}
    for t, df in tablas.items():
        eliminadas = sorted(set(df.columns) - set(PERMITIDOS[t]))
        df = df[PERMITIDOS[t]].copy()
        seudo = []
        for tipo, campos in (("usuario", CAMPOS_USUARIO), ("proveedor", CAMPOS_PROVEEDOR)):
            for c in campos:
                if c in df.columns:
                    df[c] = df[c].map(lambda v, m=mapa.get(tipo, {}): m.get(v, "") if v else "")
                    seudo.append(c)
        df.to_csv(pseudo_dir / f"{t}.csv", sep=";", index=False, encoding="utf-8")
        reporte["tablas"][t] = {"filas": len(df), "seudonimizadas": seudo, "eliminadas": eliminadas}
    return reporte
