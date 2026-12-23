"""RF-07 — Pruebas estadísticas de HE2 sobre tiempos por orden de compra (muestras correlacionadas).

Procedimiento (tesis 3.10; DEC-07): diferencias pareadas d = O1 − O2 por orden de compra;
normalidad de d con Shapiro–Wilk (n ≤ 5.000) o Kolmogorov–Smirnov con corrección de
Lilliefors (n > 5.000); si es normal, t para muestras correlacionadas; si no, Wilcoxon; α = 0,05.
"""
import numpy as np
import pandas as pd
from scipy import stats

ALFA = 0.05
LIMITE_SHAPIRO = 5000


def descriptivos(x: pd.Series) -> dict:
    x = pd.Series(x, dtype=float).dropna()
    if x.empty:
        return {"n": 0}
    moda = stats.mode(np.round(x, 0), keepdims=False)  # moda de los días redondeados (DEC-10)
    return {"n": int(len(x)), "media": float(x.mean()), "mediana": float(x.median()),
            "moda": float(moda.mode), "rango": float(x.max() - x.min()),
            "desviacion_estandar": float(x.std(ddof=1)) if len(x) > 1 else 0.0,
            "varianza": float(x.var(ddof=1)) if len(x) > 1 else 0.0}


def normalidad(d: np.ndarray) -> tuple[str, float]:
    if len(d) <= LIMITE_SHAPIRO:
        return "Shapiro–Wilk", float(stats.shapiro(d).pvalue)
    r = stats.goodness_of_fit(stats.norm, d, statistic="ks", n_mc_samples=1000,
                              rng=np.random.default_rng(2025))  # KS con parámetros estimados = Lilliefors
    return "Kolmogorov–Smirnov (Lilliefors)", float(r.pvalue)


def prueba_pareada(x: pd.Series, y: pd.Series, alfa: float = ALFA) -> dict:
    par = pd.concat([x.rename("O1"), y.rename("O2")], axis=1, join="inner").dropna()
    d = (par.O1 - par.O2).to_numpy()
    out = {"n_pares": int(len(d)), "alfa": alfa, "media_diferencia": float(d.mean()) if len(d) else None}
    if len(d) < 3 or np.allclose(d, d[0]):
        out.update(prueba_normalidad=None, p_normalidad=None, prueba="no aplicable", estadistico=None,
                   p_valor=None, decision=("sin diferencias entre O1 y O2" if len(d) and np.allclose(d, 0)
                                           else "muestra insuficiente o diferencias constantes"))
        return out
    nombre, p_norm = normalidad(d)
    if p_norm > alfa:
        r = stats.ttest_rel(par.O1, par.O2)
        prueba = "t para muestras correlacionadas"
    else:
        r = stats.wilcoxon(par.O1, par.O2)
        prueba = "Wilcoxon de rangos con signo"
    out.update(prueba_normalidad=nombre, p_normalidad=p_norm, normal=p_norm > alfa, prueba=prueba,
               estadistico=float(r.statistic), p_valor=float(r.pvalue),
               decision="se rechaza H0: los tiempos difieren" if r.pvalue < alfa
               else "no se rechaza H0: no hay evidencia de diferencia")
    return out


def analizar(tiempos: dict) -> dict:
    res = {}
    for medida in ("I12", "I13_caso"):
        res[medida] = {"descriptivos": {k: descriptivos(tiempos[k][medida]) for k in ("O1", "O2")},
                       "prueba": prueba_pareada(tiempos["O1"][medida], tiempos["O2"][medida])}
    res["I13"] = {"descriptivos": {k: descriptivos(tiempos[k]["I13"]) for k in ("O1", "O2")}}
    return res
