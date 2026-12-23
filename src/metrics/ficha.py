"""RF-06 — Ficha de registro de indicadores (Excel): indicador, fórmula, valor O1, valor O2, diferencia."""
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.metrics.indicadores import FICHA

NO_APLICA = "no aplica"


def tabla_ficha(ind: dict) -> pd.DataFrame:
    filas = []
    for i, nombre, dim, formula in FICHA:
        v1 = ind["O1"].get(i)
        v2 = ind["O2"].get(i, NO_APLICA) if dim != "VI" else NO_APLICA
        dif = round(v1 - v2, 4) if isinstance(v1, (int, float)) and isinstance(v2, (int, float)) else NO_APLICA
        filas.append({"ID": i, "Indicador": nombre, "Dimensión": dim, "Fórmula": formula,
                      "Valor O1": v1, "Valor O2": v2, "Diferencia (O1 − O2)": dif})
    return pd.DataFrame(filas)


def _formato(ws, anchos):
    for j, a in enumerate(anchos, 1):
        ws.column_dimensions[get_column_letter(j)].width = a
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2F5597")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"


def escribir(ruta, ind: dict, desag: pd.DataFrame, est: dict, calidad: dict, version: str) -> None:
    ficha = tabla_ficha(ind)
    desc = [{"Medida": m, "Registro": k, **v} for m in ("I12", "I13_caso", "I13")
            for k, v in est[m]["descriptivos"].items()]
    pruebas = [{"Medida": m, **est[m]["prueba"]} for m in ("I12", "I13_caso")]
    meta = pd.DataFrame([("Versión del artefacto", version), ("Casos O1", ind["O1"].get("casos")),
                         ("Casos O2", ind["O2"].get("casos")),
                         ("Nota", "I12 e I13 en la ficha: media en días; ver hoja Tiempos (DEC-10)")] +
                        [(f"Calidad: {k}", str(v)) for k, v in calidad.items() if k != "granularidad_por_actividad"],
                        columns=["Campo", "Valor"])
    with pd.ExcelWriter(ruta, engine="openpyxl") as xw:
        ficha.to_excel(xw, sheet_name="Ficha", index=False)
        _formato(xw.sheets["Ficha"], [6, 38, 9, 60, 14, 14, 16])
        for dim, hoja in (("actividad", "I6-I9 por actividad"), ("bukrs", "I6-I9 por sociedad"),
                          ("relacion", "I9 por relación")):
            d = desag[desag.dimension == dim].drop(columns="dimension") if len(desag) else desag
            d.to_excel(xw, sheet_name=hoja, index=False)
            _formato(xw.sheets[hoja], [9, 10, 34, 12, 13, 12])
        pd.DataFrame(desc).to_excel(xw, sheet_name="Tiempos", index=False)
        _formato(xw.sheets["Tiempos"], [11, 9] + [14] * 7)
        pd.DataFrame(pruebas).to_excel(xw, sheet_name="Pruebas HE2", index=False)
        _formato(xw.sheets["Pruebas HE2"], [11] + [16] * 12)
        meta.to_excel(xw, sheet_name="Metadatos", index=False)
        _formato(xw.sheets["Metadatos"], [36, 70])
