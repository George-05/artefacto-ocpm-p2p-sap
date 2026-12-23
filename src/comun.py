"""Utilidades compartidas: lectura de tablas, normalización de claves y marcas de tiempo."""
import os
from pathlib import Path

import pandas as pd

from src.quality.inventario import TABLAS, identificar_tabla, leer, parsear_fecha

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PSEUDO = ROOT / "data" / "pseudo"
OUTPUT = ROOT / "data" / "output"
DOCS = ROOT / "docs"

INICIO, FIN = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-01-01")  # [inicio, fin)

# Campos permitidos por tabla (RD-03, RD-05): los mismos que extrae el script SQL.
PERMITIDOS = {
    "EBAN": ["BANFN", "BNFPO", "BSART", "LOEKZ", "STATU", "FRGKZ", "BADAT", "FRGDT", "WERKS", "BUKRS",
             "EKORG", "MATKL", "EBELN", "EBELP", "ERNAM"],
    "EKKO": ["EBELN", "BUKRS", "BSTYP", "BSART", "LOEKZ", "STATU", "AEDAT", "BEDAT", "EKORG", "FRGKE",
             "LIFNR", "ERNAM"],
    "EKPO": ["EBELN", "EBELP", "BUKRS", "LOEKZ", "AEDAT", "WERKS", "MATKL", "PSTYP", "KNTTP", "WEPOS",
             "WEBRE", "REPOS", "BANFN", "BNFPO"],
    "EKBE": ["EBELN", "EBELP", "ZEKKN", "VGABE", "GJAHR", "BELNR", "BUZEI", "BEWTP", "BWART", "SHKZG",
             "BUDAT", "CPUDT", "CPUTM", "LFGJA", "LFBNR", "LFPOS", "BUKRS", "ERNAM"],
    "RBKP": ["BELNR", "GJAHR", "BUKRS", "BLART", "RBSTAT", "XRECH", "BLDAT", "BUDAT", "CPUDT", "CPUTM",
             "STBLG", "STJAH", "LIFNR", "USNAM"],
    "RSEG": ["BELNR", "GJAHR", "BUZEI", "BUKRS", "EBELN", "EBELP", "SHKZG", "LFGJA", "LFBNR", "LFPOS"],
    "BKPF": ["BUKRS", "BELNR", "GJAHR", "BLART", "BSTAT", "TCODE", "BLDAT", "BUDAT", "CPUDT", "CPUTM",
             "AWTYP", "AWKEY", "STBLG", "STJAH", "USNAM"],
    "BSEG": ["BUKRS", "BELNR", "GJAHR", "BUZEI", "KOART", "BSCHL", "SHKZG", "AUGDT", "AUGBL", "AUGGJ",
             "EBELN", "EBELP", "LIFNR"],
    "CDHDR": ["OBJECTCLAS", "OBJECTID", "CHANGENR", "TCODE", "CHANGE_IND", "UDATE", "UTIME", "USERNAME"],
    "CDPOS": ["OBJECTCLAS", "OBJECTID", "CHANGENR", "TABNAME", "TABKEY", "FNAME", "CHNGIND"],
}

# Longitud SAP de las claves numéricas (las exportaciones a veces pierden ceros a la izquierda)
LONGITUD = {"BANFN": 10, "BNFPO": 5, "EBELN": 10, "EBELP": 5, "BELNR": 10, "AUGBL": 10,
            "STBLG": 10, "LFBNR": 10, "CHANGENR": 10}


def ruta_equivalencias() -> Path:
    """Tabla de equivalencias de seudónimos: siempre fuera del repositorio."""
    defecto = Path.home() / "TesisData_privado" / "equivalencias_seudonimos.csv"
    return Path(os.environ.get("TESIS_EQUIVALENCIAS", defecto))


def archivos_por_tabla(carpeta: Path) -> dict[str, Path]:
    encontrados = {}
    for p in sorted(Path(carpeta).glob("*")):
        t = identificar_tabla(p.name) if p.is_file() else None
        if t and t not in encontrados:
            encontrados[t] = p
    return encontrados


def cargar(carpeta: Path) -> dict[str, pd.DataFrame]:
    """Carga las 10 tablas como texto; una tabla ausente queda vacía con sus columnas."""
    archivos = archivos_por_tabla(carpeta)
    tablas = {}
    for t in TABLAS:
        if t in archivos:
            df = leer(archivos[t])
            df.columns = [c.strip().upper() for c in df.columns]
            df = df.fillna("").astype(str).apply(lambda s: s.str.strip())
        else:
            df = pd.DataFrame(columns=PERMITIDOS[t], dtype=str)
        for c in PERMITIDOS[t]:
            if c not in df.columns:
                df[c] = ""
        for c, n in LONGITUD.items():
            if c in df.columns:
                df[c] = df[c].map(lambda v, n=n: v.zfill(n) if v.isdigit() else v)
        tablas[t] = df
    return tablas


def fecha(s: pd.Series) -> pd.Series:
    return parsear_fecha(s.astype("string")) if len(s) else pd.Series([], dtype="datetime64[ns]")


def marca(fechas: pd.Series, horas: pd.Series | None = None) -> pd.Series:
    """Fecha AAAAMMDD (+ hora HHMMSS opcional) → Timestamp. Sin hora válida queda a las 00:00:00."""
    f = fecha(fechas)
    if horas is None:
        return f
    h = horas.astype(str).str.replace(":", "", regex=False).str.zfill(6)
    seg = pd.to_timedelta(
        pd.to_numeric(h.str[:2], errors="coerce").fillna(0) * 3600
        + pd.to_numeric(h.str[2:4], errors="coerce").fillna(0) * 60
        + pd.to_numeric(h.str[4:6], errors="coerce").fillna(0), unit="s")
    return f + seg.where(h.str.isdigit(), pd.Timedelta(0))


def en_periodo(ts: pd.Series) -> pd.Series:
    return (ts >= INICIO) & (ts < FIN)
