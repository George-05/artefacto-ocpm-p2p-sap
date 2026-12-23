"""CP-01 — Verificar que el script SQL replicable cumple RF-08 (alcance y minimización).

Prueba estática: el script no se ejecuta contra SAP, se inspecciona su texto.
"""
import re
from pathlib import Path

SQL = Path(__file__).resolve().parents[1] / "src" / "extract" / "extraccion_p2p.sql"
TABLAS = ["EBAN", "EKKO", "EKPO", "EKBE", "RBKP", "RSEG", "BKPF", "BSEG", "CDHDR", "CDPOS"]
# Montos, textos libres, contacto y valores de CDPOS: no los necesita ningún indicador
PROHIBIDOS = ["NETWR", "WRBTR", "DMBTR", "BRTWR", "RMWWR", "AFNAM", "VERKF", "TELF1",
              "ADRNR", "SGTXT", "BKTXT", "ZUONR", "VALUE_NEW", "VALUE_OLD", "NAME1", "STCD1"]

texto = SQL.read_text(encoding="utf-8")
codigo = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
codigo = re.sub(r"--[^\n]*", "", codigo)
consultas = [c for c in codigo.split(";") if "SELECT" in c]
extraccion = consultas[:10]  # la 11.ª son los conteos de control


def test_encabezado_declara_script_replicable():
    assert "SCRIPT REPLICABLE" in texto[:400]


def test_extrae_las_10_tablas_una_por_consulta():
    assert len(consultas) == 11
    for tabla, consulta in zip(TABLAS, extraccion):
        assert re.search(rf'"<ESQUEMA>"\.{tabla}\s', consulta), tabla


def test_cada_consulta_filtra_por_las_tres_sociedades_o_por_su_documento():
    for tabla, consulta in zip(TABLAS, extraccion):
        if tabla == "CDPOS":  # se restringe por su cabecera CDHDR
            assert "JOIN" in consulta and "CDHDR" in consulta
            continue
        assert all(s in consulta for s in ("<SOC_PE>", "<SOC_CL>", "<SOC_EC>")), tabla


def test_cada_consulta_filtra_el_periodo_2025():
    for tabla, consulta in zip(TABLAS, extraccion):
        assert "BETWEEN '20250101' AND '20251231'" in consulta, tabla


def test_no_extrae_campos_innecesarios_ni_personales_libres():
    for campo in PROHIBIDOS:
        assert not re.search(rf"\b{campo}\b", codigo), campo


def test_no_contiene_credenciales():
    assert not re.search(r"(?i)password|pwd\s*=|secret", texto)
