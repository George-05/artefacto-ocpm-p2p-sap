"""CP-21 — Regresión de DEF-02 y DEF-03 (RF-02, RD-04, DEC-05).

DEF-02: el pago en 2025 de una factura contabilizada fuera del periodo debe seguir en O1.
DEF-03: las hojas de entrada de servicios se cuentan aparte y valen como recepción.
Se agregan filas SINTÉTICAS a una copia de los datos de prueba.
"""
import shutil

from src.flatten.aplanar import aplanar
from src.ocel.construir import construir
from src.pseudo import seudonimizar
from src.quality.conciliacion import comparar, leer_conteos
from src.quality.controles import conciliacion_posiciones
from tests.conftest import FIXTURES


def _agregar(ruta, filas):
    with open(ruta, "a", encoding="utf-8") as f:
        f.write("\n".join(filas) + "\n")


def _o1(tmp_path):
    raw = tmp_path / "raw"
    shutil.copytree(FIXTURES, raw)
    # Pago 1500000009 (2025) de una factura FI de 2024 que no está en la extracción
    _agregar(raw / "BKPF_SINTETICO.csv",
             ["PE01;1500000009;2025;KZ;;F110;20250110;20250110;20250110;100000;BKPF;;;;USUARIO_I"])
    _agregar(raw / "BSEG_SINTETICO.csv", ["PE01;1500000009;2025;001;K;25;S;20250110;1500000009;2025;;;V100"])
    # Hoja de entrada de servicios para la posición 20 de la orden 4500000008
    _agregar(raw / "EKBE_SINTETICO.csv",
             ["4500000008;00020;00;9;2025;5000000009;0001;D;;S;20250402;20250402;080000;;;;EC01;USUARIO_F"])
    seudonimizar.ejecutar(raw, tmp_path / "pseudo", tmp_path / "priv" / "eq.csv")
    return construir(tmp_path / "pseudo")


def test_pago_de_factura_fuera_del_periodo_se_conserva(tmp_path):
    o1 = _o1(tmp_path)
    ev = o1.eventos.set_index("evento_id")
    assert ev.loc["EV-PAG-PE01-2025-1500000009", "actividad"] == "Pagar factura"
    assert "EV-PAG-PE01-2025-1500000009" not in set(aplanar(o1).evento_id)  # sin orden → se pierde en O2


def test_hoja_de_servicios_cuenta_aparte_y_como_recepcion(tmp_path):
    o1 = _o1(tmp_path)
    c = conciliacion_posiciones(o1).set_index("posicion").categoria
    assert c["POS-4500000008-00020"] == "Conciliación 3 vías (orden, entrada y factura)"
    (tmp_path / "c.md").write_text("| Entradas de mercancía | EC01 | 2 |\n| Hojas de entrada de servicios | EC01 | 1 |\n"
                                   "| Pagos (documentos de compensación) | PE01 | 2 |\n", encoding="utf-8")
    r = comparar(o1, leer_conteos(tmp_path / "c.md"))
    assert (r.diferencia_no_explicada == 0).all(), r.to_string()
