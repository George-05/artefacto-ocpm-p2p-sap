"""Pipeline del artefacto (Pasos 3 y 4): seudonimización → O1 → O2 → calidad → indicadores →
estadística → ficha. Se ejecuta desde run_all.py; sin las 10 tablas en data/raw/ no hace nada.
"""
import argparse
import json
import sys
from datetime import date

from src.comun import DOCS, OUTPUT, PSEUDO, RAW, ROOT, archivos_por_tabla, cargar, ruta_equivalencias
from src.flatten.aplanar import aplanar, casos_o1
from src.metrics import ficha, indicadores
from src.ocel import exportar
from src.ocel.construir import construir
from src.pseudo import seudonimizar
from src.quality import conciliacion, controles
from src.quality.inventario import TABLAS
from src.stats import pruebas

VERSION = "v1.1"


def _json(obj, ruta):
    ruta.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def ejecutar(raw_dir, pseudo_dir, out_dir, ruta_eq, docs_dir=None, conteos=None, version=VERSION) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    entrada = {t: len(df) for t, df in cargar(raw_dir).items()}
    rep_pseudo = seudonimizar.ejecutar(raw_dir, pseudo_dir, ruta_eq)

    o1 = construir(pseudo_dir)
    o2 = aplanar(o1)
    c1 = casos_o1(o1)
    calidad = controles.anomalias(o1)
    r = indicadores.calcular(o1, o2, c1)
    est = pruebas.analizar(r["tiempos"])

    d1, d2, d1v2 = exportar.ocel1(o1), exportar.o2_ocel1(o2), exportar.ocel2(o1)
    errores = {"O1_ocel1": exportar.validar_ocel1(d1), "O2_ocel1": exportar.validar_ocel1(d2),
               "O1_ocel2": exportar.validar_ocel2(d1v2)}
    exportar.guardar(d1, out_dir / "O1.jsonocel")
    exportar.guardar(d1v2, out_dir / "O1_ocel2.json")
    exportar.guardar(d2, out_dir / "O2.jsonocel")
    o2.to_csv(out_dir / "O2_aplanado.csv", sep=";", index=False, encoding="utf-8")
    r["desagregados"].to_csv(out_dir / "indicadores_desagregados.csv", sep=";", index=False, encoding="utf-8")
    pd_var = {k: v.rename_axis("variante").reset_index(name="casos") for k, v in r["variantes"].items()}
    for k, v in pd_var.items():
        v["variante"] = v.variante.map(" → ".join)
        v.to_csv(out_dir / f"variantes_{k}.csv", sep=";", index=False, encoding="utf-8")
    _json(r["indicadores"], out_dir / "indicadores.json")
    _json(est, out_dir / "resultados_estadisticos.json")
    _json({"anomalias": calidad, "validacion_ocel": errores, "seudonimizacion": rep_pseudo,
           "filas_entrada": entrada}, out_dir / "calidad.json")
    ficha.escribir(out_dir / "ficha_indicadores.xlsx", r["indicadores"], r["desagregados"], est, calidad, version)
    controles.conciliacion_posiciones(o1).to_csv(out_dir / "conciliacion_posiciones.csv", sep=";",
                                                 index=False, encoding="utf-8")
    cruce = None
    if conteos is not None and conteos.exists():
        cruce = conciliacion.comparar(o1, conciliacion.leer_conteos(conteos))
        cruce.to_csv(out_dir / "validacion_cruzada.csv", sep=";", index=False, encoding="utf-8")
    if docs_dir is not None:
        controles.escribir_exclusiones(o1, docs_dir / "exclusiones.md", entrada, date.today().isoformat())
    return {"o1": o1, "o2": o2, "c1": c1, "indicadores": r, "estadistica": est, "calidad": calidad,
            "validacion": errores, "seudonimizacion": rep_pseudo, "validacion_cruzada": cruce}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Pipeline del artefacto. Sin argumentos usa los datos reales.")
    ap.add_argument("--didactico", action="store_true",
                    help="usa el dataset SINTÉTICO de data/sintetico_didactico/ (DEC-12)")
    a = ap.parse_args()
    if a.didactico:
        raw, out = ROOT / "data" / "sintetico_didactico", ROOT / "data" / "output_didactico"
        pseudo, docs, conteos = ROOT / "data" / "pseudo_didactico", out, raw / "conteos_control_SINTETICO.md"
        eq = ruta_equivalencias().with_name("equivalencias_DIDACTICO.csv")
        version = f"{VERSION} — DATOS SINTÉTICOS DIDÁCTICOS (no son de SAP)"
    else:
        raw, out, pseudo, docs, conteos = RAW, OUTPUT, PSEUDO, DOCS, DOCS / "conteos_control.md"
        eq, version = ruta_equivalencias(), VERSION
    faltan = [t for t in TABLAS if t not in archivos_por_tabla(raw)]
    if faltan:
        print(f"Sin datos completos en {raw.relative_to(ROOT)} (faltan {len(faltan)} de 10 tablas: "
              f"{', '.join(faltan)}). Se omite el pipeline; no se generan resultados.")
        return 0
    res = ejecutar(raw, pseudo, out, eq, docs, conteos, version)
    if a.didactico:
        print("*** RESULTADOS CON DATOS SINTÉTICOS DIDÁCTICOS: no son resultados de la tesis ***")
    ind = res["indicadores"]["indicadores"]
    print("Indicadores:", json.dumps({k: {i: v for i, v in d.items() if not i.endswith("por_tipo")}
                                      for k, d in ind.items()}, ensure_ascii=False))
    print("Errores de validación OCEL:", {k: len(v) for k, v in res["validacion"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
