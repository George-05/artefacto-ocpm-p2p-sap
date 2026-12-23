# Dependencias que deben citarse en la tesis

El artefacto **no usa ninguna librería de minería de procesos** (por ejemplo, PM4Py). O1, O2, el
OC-DFG (pares directamente-sigue por tipo de objeto), las variantes y los indicadores I1–I13 se
implementaron directamente con pandas, a partir de las definiciones de la tesis. Las decisiones
de cálculo están en `docs/decisiones.md`.

| Librería | Versión | Uso | Cita sugerida |
|---|---|---|---|
| pandas | 3.0.5 | Transformación, O1, O2 e indicadores | The pandas development team. *pandas-dev/pandas: Pandas*. Zenodo. |
| NumPy | 2.5.3 | Cálculo numérico | Harris, C. R. et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. |
| SciPy | 1.18.1 | Shapiro–Wilk, KS-Lilliefors (`goodness_of_fit`), t para muestras correlacionadas, Wilcoxon | Virtanen, P. et al. (2020). SciPy 1.0. *Nature Methods*, 17, 261–272. |
| openpyxl | 3.1.5 | Ficha de indicadores en Excel | Gazoni, E. y Clark, C. *openpyxl*. |
| pytest | 9.1.1 | Casos de prueba | Krekel, H. et al. *pytest*. |

Formatos y herramientas externas:
- **OCEL 1.0 (JSON-OCEL)** y **OCEL 2.0**: Ghahfarokhi, A. F., Park, G., Berti, A. y van der Aalst, W. M. P. (2021). *OCEL: A Standard for Object-Centric Event Logs*; Berti, A. et al. (2024). *OCEL 2.0 Specification*.
- **OC-PM** (https://ocpm.info): Berti, A. y van der Aalst, W. M. P. (2022). OC-PM: Analyzing object-centric event logs and process models. *International Journal on Software Tools for Technology Transfer*.

Antes de la entrega, verifica las referencias bibliográficas contra las fuentes originales.
