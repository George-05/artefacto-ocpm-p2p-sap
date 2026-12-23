"""Paso 0 - Inventario de data/raw (solo estructura y conteos).

Lee cada exportación de SAP presente en data/raw/ y registra: tabla, columnas, número de
filas, sociedades (BUKRS), rango de fechas y granularidad temporal. Nunca imprime filas:
los usuarios, proveedores y montos no salen de data/raw/.

Salida: docs/inventario.md y su copia como evidencia evidence/EV-001_inventario.md.
"""
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
DOC = ROOT / "docs" / "inventario.md"
EVIDENCIA = ROOT / "evidence" / "EV-001_inventario.md"

ALCANCE_INICIO, ALCANCE_FIN = pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31")

# Estructura estándar SAP esperada por tabla (a verificar contra las exportaciones reales).
#   claves: identificador del objeto · fechas/horas: marcas de tiempo del evento
#   relacion: campos que enlazan con otros objetos · personales: seudonimizar o eliminar
TABLAS = {
    "EBAN": dict(objeto="Solicitud de pedido", claves=["BANFN", "BNFPO"],
                 fechas=["BADAT", "FRGDT"], horas=[], bukrs=False,
                 relacion=["EBELN", "EBELP", "WERKS"], personales=["ERNAM", "AFNAM"]),
    "EKKO": dict(objeto="Orden de compra (cabecera)", claves=["EBELN"],
                 fechas=["AEDAT", "BEDAT"], horas=[], bukrs=True,
                 relacion=["LIFNR"], personales=["ERNAM", "LIFNR", "VERKF", "TELF1", "ADRNR"]),
    "EKPO": dict(objeto="Posición de orden de compra", claves=["EBELN", "EBELP"],
                 fechas=["AEDAT"], horas=[], bukrs=True,
                 relacion=["BANFN", "BNFPO", "WERKS"], personales=[]),
    "EKBE": dict(objeto="Historial de pedido (EM / factura)", claves=["EBELN", "EBELP", "VGABE", "GJAHR", "BELNR", "BUZEI"],
                 fechas=["BUDAT", "CPUDT"], horas=["CPUTM"], bukrs=False,
                 relacion=["BEWTP", "SHKZG"], personales=["ERNAM"]),
    "RBKP": dict(objeto="Factura de proveedor (cabecera)", claves=["BELNR", "GJAHR"],
                 fechas=["BLDAT", "BUDAT", "CPUDT"], horas=["CPUTM"], bukrs=True,
                 relacion=["LIFNR", "STBLG"], personales=["USNAM", "LIFNR"]),
    "RSEG": dict(objeto="Factura de proveedor (posición)", claves=["BELNR", "GJAHR", "BUZEI"],
                 fechas=[], horas=[], bukrs=True,
                 relacion=["EBELN", "EBELP"], personales=[]),
    "BKPF": dict(objeto="Documento contable (cabecera)", claves=["BUKRS", "BELNR", "GJAHR"],
                 fechas=["BLDAT", "BUDAT", "CPUDT"], horas=["CPUTM"], bukrs=True,
                 relacion=["AWKEY", "AWTYP", "BLART"], personales=["USNAM", "BKTXT"]),
    "BSEG": dict(objeto="Documento contable (posición) / pago", claves=["BUKRS", "BELNR", "GJAHR", "BUZEI"],
                 fechas=["AUGDT"], horas=[], bukrs=True,
                 relacion=["AUGBL", "KOART", "EBELN", "EBELP", "LIFNR"], personales=["LIFNR", "SGTXT", "ZUONR"]),
    "CDHDR": dict(objeto="Cabecera de documento de modificación", claves=["OBJECTCLAS", "OBJECTID", "CHANGENR"],
                  fechas=["UDATE"], horas=["UTIME"], bukrs=False,
                  relacion=["TCODE"], personales=["USERNAME"]),
    "CDPOS": dict(objeto="Posición de documento de modificación", claves=["OBJECTCLAS", "OBJECTID", "CHANGENR", "TABNAME", "TABKEY", "FNAME"],
                  fechas=[], horas=[], bukrs=False,
                  relacion=["CHNGIND"], personales=["VALUE_NEW", "VALUE_OLD"]),
}

EXTENSIONES = {".csv", ".txt", ".tsv", ".xlsx", ".xls", ".parquet"}
SOCIEDADES_ESPERADAS = 3


def identificar_tabla(nombre: str) -> str | None:
    """Detecta la tabla SAP por el nombre del archivo (EKBE_2025.csv -> EKBE)."""
    n = nombre.upper()
    for t in TABLAS:
        if re.search(rf"(?<![A-Z]){t}(?![A-Z])", n):
            return t
    return None


def leer(path: Path) -> pd.DataFrame:
    """Lee todo como texto para no alterar ceros a la izquierda ni formatos de fecha."""
    ext = path.suffix.lower()
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=str)
    if ext == ".parquet":
        return pd.read_parquet(path).astype(str)
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        cabecera = f.readline()
    sep = max([";", ",", "\t", "|"], key=cabecera.count)
    return pd.read_csv(path, sep=sep, dtype=str, encoding="utf-8-sig",
                       encoding_errors="replace", keep_default_na=False, na_values=[""])


def parsear_fecha(s: pd.Series) -> pd.Series:
    """Formatos habituales en exportaciones SAP: AAAAMMDD, DD.MM.AAAA, AAAA-MM-DD."""
    s = s.str.strip().replace({"": None, "00000000": None, "00.00.0000": None, "0000-00-00": None})
    # Se elige el formato que interpreta más valores; los que no encajan quedan nulos (NaT)
    # y se excluyen con motivo, en lugar de adivinar su formato (DEF-01).
    intentos = [pd.to_datetime(s, format=fmt, errors="coerce")
                for fmt in ("%Y%m%d", "%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y")]
    return max(intentos, key=lambda p: p.notna().sum())


def perfil(path: Path, tabla: str | None) -> dict:
    df = leer(path)
    cols = [c.strip().upper() for c in df.columns]
    df.columns = cols
    info = dict(archivo=path.name, tabla=tabla, filas=len(df), columnas=cols,
                sociedades=None, fechas={}, horas=[], faltantes=[])
    if tabla is None:
        return info
    esp = TABLAS[tabla]
    esperadas = set(esp["claves"] + esp["fechas"] + esp["horas"] + esp["relacion"])
    if esp["bukrs"]:
        esperadas.add("BUKRS")
    info["faltantes"] = sorted(esperadas - set(cols))
    if "BUKRS" in cols:
        # Los códigos de sociedad no son datos personales: se reporta su conteo de filas
        info["sociedades"] = df["BUKRS"].fillna("(vacío)").value_counts().sort_index().to_dict()
    for c in esp["fechas"]:
        if c in cols:
            f = parsear_fecha(df[c].astype("string"))
            info["fechas"][c] = dict(
                nulas=int(f.isna().sum()),
                min=f.min().date().isoformat() if f.notna().any() else "-",
                max=f.max().date().isoformat() if f.notna().any() else "-",
                fuera_2025=int(((f < ALCANCE_INICIO) | (f > ALCANCE_FIN)).sum()),
            )
    info["horas"] = [c for c in esp["horas"] if c in cols]
    return info


def tabla_md(filas: list[list], cabecera: list[str]) -> str:
    out = ["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
    out += ["| " + " | ".join(str(x) for x in f) + " |" for f in filas]
    return "\n".join(out)


def generar() -> str:
    archivos = sorted(p for p in RAW.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONES)
    perfiles = [perfil(p, identificar_tabla(p.name)) for p in archivos]
    presentes = {p["tabla"] for p in perfiles if p["tabla"]}

    md = [
        "# Inventario del dataset (Paso 0) — EV-001",
        "",
        f"- Fecha de generación: {date.today().isoformat()}",
        "- Generado por: `src/quality/inventario.py` (solo estructura y conteos; no se imprimen filas)",
        "- Carpeta inspeccionada: `data/raw/`",
        f"- Archivos de datos encontrados: **{len(archivos)}**",
        "",
        "## 1. Tablas presentes frente a las 10 tablas del alcance",
        "",
    ]
    filas = []
    for t, esp in TABLAS.items():
        ps = [p for p in perfiles if p["tabla"] == t]
        filas.append([t, esp["objeto"], "Sí" if ps else "**No**",
                      sum(p["filas"] for p in ps) if ps else "-",
                      ", ".join(p["archivo"] for p in ps) or "-"])
    md += [tabla_md(filas, ["Tabla", "Objeto P2P", "Presente", "Filas", "Archivo(s)"]), ""]
    sin_tabla = [p["archivo"] for p in perfiles if p["tabla"] is None]
    if sin_tabla:
        md += [f"Archivos no reconocidos como tabla SAP: {', '.join(sin_tabla)}", ""]

    md += ["## 2. Estructura por archivo", ""]
    if not perfiles:
        md += ["_No hay archivos en `data/raw/`. No se puede inventariar ninguna tabla._", ""]
    for p in perfiles:
        md += [f"### {p['archivo']} ({p['tabla'] or 'no reconocido'})", "",
               f"- Filas: {p['filas']:,}".replace(",", "."),
               f"- Columnas ({len(p['columnas'])}): {', '.join(p['columnas'])}"]
        if p["faltantes"]:
            md.append(f"- Campos esperados ausentes: {', '.join(p['faltantes'])}")
        if p["sociedades"] is not None:
            soc = ", ".join(f"{k}: {v}" for k, v in p["sociedades"].items())
            md.append(f"- Sociedades (BUKRS → filas): {soc}")
        for c, r in p["fechas"].items():
            md.append(f"- {c}: {r['min']} → {r['max']} · nulas {r['nulas']} · fuera de 2025 {r['fuera_2025']}")
        if p["tabla"]:
            g = "fecha + hora (" + ", ".join(p["horas"]) + ")" if p["horas"] else "solo fecha (día)"
            md.append(f"- Granularidad temporal: {g}")
        md.append("")

    md += ["## 3. Diferencias con el alcance de la tesis", ""]
    dif = []
    faltan = [t for t in TABLAS if t not in presentes]
    if faltan:
        dif.append(f"Faltan {len(faltan)} de 10 tablas: {', '.join(faltan)}.")
    socs = set()
    for p in perfiles:
        socs |= set((p["sociedades"] or {}).keys())
    if perfiles and len(socs) != SOCIEDADES_ESPERADAS:
        dif.append(f"Se observan {len(socs)} sociedades; el alcance declara {SOCIEDADES_ESPERADAS}.")
    for p in perfiles:
        for c, r in p["fechas"].items():
            if r["fuera_2025"]:
                dif.append(f"{p['archivo']}: {r['fuera_2025']} filas con {c} fuera de 2025.")
        if p["faltantes"]:
            dif.append(f"{p['archivo']}: faltan campos {', '.join(p['faltantes'])}.")
    md += [f"- {d}" for d in dif] or ["- Sin diferencias."]
    md.append("")

    md += ["## 4. Campos con datos personales y campos necesarios para I1–I13", "",
           "Según la estructura estándar de SAP; se verifica contra las exportaciones reales cuando lleguen.", ""]
    filas = []
    for t, esp in TABLAS.items():
        necesarios = esp["claves"] + esp["fechas"] + esp["horas"] + esp["relacion"] + (["BUKRS"] if esp["bukrs"] else [])
        necesarios = [c for c in dict.fromkeys(necesarios) if c not in esp["personales"] or c == "LIFNR"]
        filas.append([t, ", ".join(necesarios), ", ".join(esp["personales"]) or "-"])
    md += [tabla_md(filas, ["Tabla", "Necesarios para I1–I13", "Personales (seudonimizar / eliminar)"]), "",
           "- Usuarios (ERNAM, USNAM, USERNAME) → `USR-xxxx`; proveedores (LIFNR) → `PROV-xxxx`.",
           "- Textos libres y datos de contacto (AFNAM, VERKF, TELF1, ADRNR, BKTXT, SGTXT, ZUONR) se eliminan.",
           "- CDPOS VALUE_NEW/VALUE_OLD se eliminan: I1–I13 solo necesitan qué campo cambió (TABNAME, FNAME, CHNGIND).",
           "- Montos (NETWR, WRBTR, DMBTR…) no se conservan: ningún indicador I1–I13 los requiere.",
           ""]
    return "\n".join(md)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # consola de Windows (cp1252)
    contenido = generar()
    DOC.write_text(contenido, encoding="utf-8")
    shutil.copyfile(DOC, EVIDENCIA)
    print(contenido.split("## 2.")[0])
    print(f"Inventario escrito en {DOC.relative_to(ROOT)} y {EVIDENCIA.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
