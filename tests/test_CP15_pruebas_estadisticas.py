"""CP-15 — Selección entre t y Wilcoxon; estadístico y p-valor iguales a scipy (RF-07)."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.stats.pruebas import descriptivos, prueba_pareada

rng = np.random.default_rng(7)


def test_diferencias_normales_usan_t():
    x = pd.Series(rng.normal(30, 5, 200))
    y = x - pd.Series(rng.normal(1, 2, 200))
    r = prueba_pareada(x, y)
    assert r["prueba"] == "t para muestras correlacionadas"
    assert r["p_valor"] == pytest.approx(stats.ttest_rel(x, y).pvalue)


def test_diferencias_no_normales_usan_wilcoxon():
    x = pd.Series(rng.exponential(20, 200))
    y = x - pd.Series(rng.exponential(5, 200))
    r = prueba_pareada(x, y)
    assert r["prueba"] == "Wilcoxon de rangos con signo"
    assert r["estadistico"] == pytest.approx(stats.wilcoxon(x, y).statistic)


def test_muestra_grande_usa_lilliefors():
    x = pd.Series(rng.normal(30, 5, 6000))
    r = prueba_pareada(x, x - pd.Series(rng.normal(0.5, 1, 6000)))
    assert r["prueba_normalidad"] == "Kolmogorov–Smirnov (Lilliefors)"


def test_diferencias_nulas_no_aplican_prueba(corrida):
    r = corrida["estadistica"]["I12"]["prueba"]
    assert r["prueba"] == "no aplicable" and r["decision"] == "sin diferencias entre O1 y O2"


def test_descriptivos():
    d = descriptivos(pd.Series([1.0, 2.0, 2.0, 5.0]))
    assert (d["media"], d["mediana"], d["moda"], d["rango"]) == (2.5, 2.0, 2.0, 4.0)
    assert d["varianza"] == pytest.approx(3.0)
