"""Generador de un dataset SINTÉTICO DIDÁCTICO de las 10 tablas del P2P (DEC-12).

ADVERTENCIA: los datos que produce este módulo son INVENTADOS. No provienen de SAP ni de la
empresa y no deben presentarse como tales. Sirven para explicar y demostrar el artefacto con
un volumen realista. Las salidas se rotulan como SINTÉTICAS.

Simula, con semilla fija (reproducible): solicitudes, órdenes multiposición, liberaciones y
cambios (CDHDR/CDPOS), entradas parciales y anuladas, facturas (antes o después de la entrada,
que cubren varias órdenes, sin orden o anuladas), bloqueos de pago y corridas de pago que
compensan varias facturas. Al final aplica el mismo filtro de alcance que el script SQL (cada
tabla por su propia fecha en 2025) y escribe un archivo por tabla con el formato de exportación.

Uso:  python -m src.sintetico.generar [--ordenes 1500] [--semilla 2025]
"""
import argparse
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.comun import PERMITIDOS, ROOT

DESTINO = ROOT / "data" / "sintetico_didactico"
SOCIEDADES = {"PE01": ("PE10", 0.55), "CL01": ("CL10", 0.30), "EC01": ("EC10", 0.15)}
ESTACIONALIDAD = [0.80, 0.85, 1.00, 0.95, 1.00, 0.95, 0.90, 1.05, 1.10, 1.20, 1.15, 0.95]
FERIADOS = {date(2025, 1, 1), date(2025, 4, 17), date(2025, 4, 18), date(2025, 5, 1),
            date(2025, 7, 28), date(2025, 7, 29), date(2025, 12, 8), date(2025, 12, 25)}


class Generador:
    def __init__(self, n_ordenes: int, semilla: int):
        self.n = n_ordenes
        self.r = np.random.default_rng(semilla)
        self.t = {t: [] for t in PERMITIDOS}
        self.num = {"BANFN": 10000000, "EBELN": 4500000000, "MBLNR": 5000000000, "RBKP": 5100000000,
                    "FI": 1900000000, "PAG": 1500000000, "CHG": 0}
        self.usuarios = {b: {rol: [f"SIM_{b[:2]}_{rol}_{i}" for i in range(1, k + 1)]
                             for rol, k in (("COM", 5), ("ALM", 3), ("CXP", 3), ("TES", 2))}
                         for b in SOCIEDADES}
        self.proveedores = {b: [f"SIM{b[:2]}{i:04d}" for i in range(1, 81)] for b in SOCIEDADES}
        self.peso_prov = {b: self._zipf(80) for b in SOCIEDADES}
        self.facturas = []  # (bukrs, lifnr, gjahr, belnr, ts_registro, plazo)

    # ---------- utilidades ----------
    def _zipf(self, n):
        w = 1 / np.arange(1, n + 1) ** 1.1
        return w / w.sum()

    def sig(self, clave):
        self.num[clave] += 1
        return str(self.num[clave])

    def usuario(self, b, rol):
        return self.r.choice(self.usuarios[b][rol])

    def habil(self, d: datetime) -> datetime:
        while d.weekday() >= 5 or d.date() in FERIADOS:
            d += timedelta(days=1)
        return d

    def hora(self, d: datetime, ini=8, fin=18) -> datetime:
        s = int(self.r.integers(ini * 3600, fin * 3600))
        return datetime(d.year, d.month, d.day) + timedelta(seconds=s)

    def mas_dias(self, d: datetime, media: float, minimo=0) -> datetime:
        dias = max(minimo, self.r.lognormal(np.log(max(media, 1)), 0.5))
        return self.hora(self.habil(d + timedelta(days=float(dias))))

    @staticmethod
    def f(d):
        return d.strftime("%Y%m%d") if d else ""

    @staticmethod
    def h(d):
        return d.strftime("%H%M%S") if d else ""

    def cambio(self, clase, objeto, ts, usuario, campos, tabname="EKPO", ebelp=""):
        nr = self.sig("CHG").zfill(10)
        self.t["CDHDR"].append(dict(OBJECTCLAS=clase, OBJECTID=objeto, CHANGENR=nr, TCODE="ME22N",
                                    CHANGE_IND="U", UDATE=self.f(ts), UTIME=self.h(ts), USERNAME=usuario))
        for fname in campos:
            tabkey = "100" + objeto + ebelp if ebelp else "100" + objeto
            self.t["CDPOS"].append(dict(OBJECTCLAS=clase, OBJECTID=objeto, CHANGENR=nr, TABNAME=tabname,
                                        TABKEY=tabkey, FNAME=fname, CHNGIND="U"))

    # ---------- procesos ----------
    def fecha_creacion(self):
        mes = self.r.choice(12, p=np.array(ESTACIONALIDAD) / sum(ESTACIONALIDAD))
        anio = 2025
        if self.r.random() < 0.04:  # órdenes de fines de 2024 con eventos en 2025 (DEC-05)
            anio, mes = 2024, int(self.r.choice([10, 11]))
        d = datetime(anio, mes + 1, 1) + timedelta(days=int(self.r.integers(0, 28)))
        return self.hora(self.habil(d))

    def orden(self, creacion: datetime):
        b = self.r.choice(list(SOCIEDADES), p=[v[1] for v in SOCIEDADES.values()])
        werks = SOCIEDADES[b][0]
        lifnr = self.r.choice(self.proveedores[b], p=self.peso_prov[b])
        ebeln = self.sig("EBELN")
        comprador = self.usuario(b, "COM")
        n_pos = int(self.r.choice([1, 2, 3, 4, 5], p=[0.5, 0.25, 0.13, 0.08, 0.04]))
        servicio = self.r.random() < 0.12
        posiciones = [str(10 * (i + 1)).zfill(5) for i in range(n_pos)]

        banfn = ""
        if self.r.random() < 0.7:
            banfn = self.sig("BANFN")
            badat = self.habil(creacion - timedelta(days=int(self.r.integers(1, 12))))
            for p in posiciones:
                self.t["EBAN"].append(dict(BANFN=banfn, BNFPO=p, BSART="NB", LOEKZ="", STATU="B", FRGKZ="2",
                                           BADAT=self.f(badat), FRGDT=self.f(badat + timedelta(days=1)),
                                           WERKS=werks, BUKRS=b, EKORG=b[:2] + "00", MATKL="SRV1" if servicio else "MP01",
                                           EBELN=ebeln, EBELP=p, ERNAM=self.usuario(b, "COM")))
            if self.r.random() < 0.3:
                self.cambio("BANF", banfn.zfill(10), self.hora(badat, 9, 17), comprador, ["FRGZU"], "EBAN",
                            posiciones[0])

        self.t["EKKO"].append(dict(EBELN=ebeln, BUKRS=b, BSTYP="F", BSART="NB", LOEKZ="", STATU="",
                                   AEDAT=self.f(creacion), BEDAT=self.f(creacion), EKORG=b[:2] + "00", FRGKE="",
                                   LIFNR=lifnr, ERNAM=comprador))
        borradas = set()
        for p in posiciones:
            self.t["EKPO"].append(dict(EBELN=ebeln, EBELP=p, BUKRS=b, LOEKZ="", AEDAT=self.f(creacion),
                                       WERKS=werks, MATKL="SRV1" if servicio else "MP01", PSTYP="9" if servicio else "0",
                                       KNTTP="K" if servicio else "", WEPOS="X", WEBRE="X" if self.r.random() < 0.3 else "",
                                       REPOS="X", BANFN=banfn, BNFPO=p if banfn else ""))
        # Liberación y modificaciones de la orden
        if self.r.random() < 0.6:
            self.cambio("EINKBELEG", ebeln, creacion + timedelta(minutes=int(self.r.integers(20, 600))),
                        self.usuario(b, "COM"), ["FRGKE", "FRGZU"], "EKKO")
        for p in posiciones:
            u = self.r.random()
            ts = self.mas_dias(creacion, 3, 1)
            if u < 0.10:
                self.cambio("EINKBELEG", ebeln, ts, comprador, ["NETPR"], "EKPO", p)
            elif u < 0.15:
                self.cambio("EINKBELEG", ebeln, ts, comprador, ["MENGE"], "EKPO", p)
            elif u < 0.19:
                self.cambio("EINKBELEG", ebeln, ts, comprador, ["EINDT"], "EKET", p)
            elif u < 0.22 and len(posiciones) > 1:
                self.cambio("EINKBELEG", ebeln, ts, comprador, ["LOEKZ"], "EKPO", p)
                borradas.add(p)
        vivas = [p for p in posiciones if p not in borradas]
        return dict(b=b, ebeln=ebeln, lifnr=lifnr, creacion=creacion, vivas=vivas, servicio=servicio)

    def entradas(self, o):
        vgabe = "9" if o["servicio"] else "1"
        recibidas = {}
        if self.r.random() < 0.06:
            return recibidas  # orden abierta, sin recepción
        grupos = [o["vivas"]] if self.r.random() < 0.7 else [[p] for p in o["vivas"]]
        for g in grupos:
            ts = self.mas_dias(o["creacion"], 12, 1)
            self._em(o, g, ts, vgabe, "S")
            if self.r.random() < 0.04:  # anulación y nueva entrada
                ts_a = self.mas_dias(ts, 1.5, 0)
                self._em(o, g, ts_a, vgabe, "H")
                ts = self.mas_dias(ts_a, 2, 0)
                self._em(o, g, ts, vgabe, "S")
            if self.r.random() < 0.08:  # entrega parcial: segunda entrada
                self._em(o, g, self.mas_dias(ts, 7, 1), vgabe, "S")
            for p in g:
                recibidas.setdefault(p, ts)
        return recibidas

    def _em(self, o, posiciones, ts, vgabe, shkzg):
        mblnr = self.sig("MBLNR")
        alm = self.usuario(o["b"], "ALM" if self.r.random() > 0.05 else "COM")
        for i, p in enumerate(posiciones, 1):
            self.t["EKBE"].append(dict(EBELN=o["ebeln"], EBELP=p, ZEKKN="00", VGABE=vgabe, GJAHR=str(ts.year),
                                       BELNR=mblnr, BUZEI=str(i).zfill(4), BEWTP="E" if vgabe == "1" else "D",
                                       BWART=("101" if shkzg == "S" else "102") if vgabe == "1" else "",
                                       SHKZG=shkzg, BUDAT=self.f(ts), CPUDT=self.f(ts), CPUTM=self.h(ts),
                                       LFGJA="", LFBNR="", LFPOS="", BUKRS=o["b"], ERNAM=alm))

    def factura(self, b, lifnr, lineas, ts, con_orden=True):
        belnr = self.sig("RBKP")
        gjahr = str(ts.year)
        cxp = self.usuario(b, "CXP")
        emision = self.habil(ts - timedelta(days=int(self.r.integers(1, 8))))
        self.t["RBKP"].append(dict(BELNR=belnr, GJAHR=gjahr, BUKRS=b, BLART="RE", RBSTAT="5", XRECH="X",
                                   BLDAT=self.f(emision), BUDAT=self.f(ts), CPUDT=self.f(ts), CPUTM=self.h(ts),
                                   STBLG="", STJAH="", LIFNR=lifnr, USNAM=cxp))
        for i, (ebeln, ebelp) in enumerate(lineas if con_orden else [], 1):
            self.t["RSEG"].append(dict(BELNR=belnr, GJAHR=gjahr, BUZEI=str(i).zfill(6), BUKRS=b, EBELN=ebeln,
                                       EBELP=ebelp, SHKZG="S", LFGJA="", LFBNR="", LFPOS=""))
            self.t["EKBE"].append(dict(EBELN=ebeln, EBELP=ebelp, ZEKKN="00", VGABE="2", GJAHR=gjahr, BELNR=belnr,
                                       BUZEI=str(i).zfill(4), BEWTP="Q", BWART="", SHKZG="S", BUDAT=self.f(ts),
                                       CPUDT=self.f(ts), CPUTM=self.h(ts), LFGJA="", LFBNR="", LFPOS="",
                                       BUKRS=b, ERNAM=cxp))
        fi = self.sig("FI")
        self.t["BKPF"].append(dict(BUKRS=b, BELNR=fi, GJAHR=gjahr, BLART="RE", BSTAT="", TCODE="MIRO",
                                   BLDAT=self.f(emision), BUDAT=self.f(ts), CPUDT=self.f(ts), CPUTM=self.h(ts),
                                   AWTYP="RMRP", AWKEY=belnr + gjahr, STBLG="", STJAH="", USNAM=cxp))
        partida = dict(BUKRS=b, BELNR=fi, GJAHR=gjahr, BUZEI="001", KOART="K", BSCHL="31", SHKZG="H",
                       AUGDT="", AUGBL="", AUGGJ="", EBELN="", EBELP="", LIFNR=lifnr)
        self.t["BSEG"].append(partida)
        if self.r.random() < 0.10:  # bloqueo / liberación de pago
            self.cambio("INCOMINGINVOICE", belnr + gjahr, self.mas_dias(ts, 4, 1), self.usuario(b, "CXP"),
                        ["ZLSPR"], "RBKP")
        anulada = self.r.random() < 0.02
        if anulada:
            rev = self.sig("RBKP")
            ts_r = self.mas_dias(ts, 2, 0)
            for fila in self.t["RBKP"]:
                if fila["BELNR"] == belnr:
                    fila.update(STBLG=rev, STJAH=str(ts_r.year))
            self.t["RBKP"].append(dict(BELNR=rev, GJAHR=str(ts_r.year), BUKRS=b, BLART="RE", RBSTAT="5", XRECH="X",
                                       BLDAT=self.f(ts_r), BUDAT=self.f(ts_r), CPUDT=self.f(ts_r), CPUTM=self.h(ts_r),
                                       STBLG="", STJAH="", LIFNR=lifnr, USNAM=cxp))
        else:
            self.facturas.append(dict(b=b, lifnr=lifnr, partida=partida, ts=ts,
                                      plazo=int(self.r.choice([15, 30, 45, 60, 90], p=[.15, .35, .2, .2, .1]))))
        return anulada

    def facturar_orden(self, o, recibidas, pendientes):
        if not o["vivas"]:
            return
        if self.r.random() < 0.05:
            return  # sin factura todavía
        antes = self.r.random() < 0.08  # mala práctica: factura antes de la entrada
        base = o["creacion"] if antes or not recibidas else max(recibidas.values())
        ts = self.mas_dias(base, 3 if antes else 8, 1)
        lineas = [(o["ebeln"], p) for p in o["vivas"]]
        # Factura que cubre también otra orden del mismo proveedor (convergencia)
        clave = (o["b"], o["lifnr"])
        if self.r.random() < 0.05 and clave in pendientes:
            lineas += pendientes.pop(clave)
        elif self.r.random() < 0.05:
            pendientes[clave] = lineas
            return
        if self.factura(o["b"], o["lifnr"], lineas, ts):
            self.factura(o["b"], o["lifnr"], lineas, self.mas_dias(ts, 3, 1))

    def pagos(self):
        """Corridas de pago los martes y jueves: compensan las facturas vencidas de cada proveedor."""
        df = pd.DataFrame(self.facturas)
        df["vence"] = [ts + timedelta(days=p + float(self.r.normal(3, 6))) for ts, p in zip(df.ts, df.plazo)]
        df["corrida"] = [self.habil(v + timedelta(days=min((1 - v.weekday()) % 7, (3 - v.weekday()) % 7)))
                         .replace(hour=0, minute=0, second=0) for v in df.vence]
        for (b, lifnr, corrida), g in df.groupby(["b", "lifnr", "corrida"]):
            ts = self.hora(corrida, 10, 16)
            pag, gjahr = self.sig("PAG"), str(ts.year)
            self.t["BKPF"].append(dict(BUKRS=b, BELNR=pag, GJAHR=gjahr, BLART="KZ", BSTAT="", TCODE="F110",
                                       BLDAT=self.f(ts), BUDAT=self.f(ts), CPUDT=self.f(ts), CPUTM=self.h(ts),
                                       AWTYP="BKPF", AWKEY="", STBLG="", STJAH="", USNAM=self.usuario(b, "TES")))
            self.t["BSEG"].append(dict(BUKRS=b, BELNR=pag, GJAHR=gjahr, BUZEI="001", KOART="K", BSCHL="25",
                                       SHKZG="S", AUGDT=self.f(ts), AUGBL=pag, AUGGJ=gjahr, EBELN="", EBELP="",
                                       LIFNR=lifnr))
            for partida in g.partida:
                partida.update(AUGDT=self.f(ts), AUGBL=pag, AUGGJ=gjahr)

    def ejecutar(self):
        pendientes = {}
        for creacion in sorted(self.fecha_creacion() for _ in range(self.n)):
            o = self.orden(creacion)
            self.facturar_orden(o, self.entradas(o), pendientes)
        for b in SOCIEDADES:  # facturas sin orden de compra (gastos directos)
            for _ in range(int(self.n * SOCIEDADES[b][1] * 0.05)):
                d = self.hora(self.habil(datetime(2025, 1, 1) + timedelta(days=int(self.r.integers(0, 360)))))
                self.factura(b, self.r.choice(self.proveedores[b]), [], d, con_orden=False)
        for _ in range(int(self.n * 0.05)):  # solicitudes que no llegan a orden
            b = self.r.choice(list(SOCIEDADES), p=[v[1] for v in SOCIEDADES.values()])
            d = self.habil(datetime(2025, 1, 1) + timedelta(days=int(self.r.integers(0, 360))))
            self.t["EBAN"].append(dict(BANFN=self.sig("BANFN"), BNFPO="00010", BSART="NB", LOEKZ="", STATU="N",
                                       FRGKZ="2", BADAT=self.f(d), FRGDT="", WERKS=SOCIEDADES[b][0], BUKRS=b,
                                       EKORG=b[:2] + "00", MATKL="MP01", EBELN="", EBELP="",
                                       ERNAM=self.usuario(b, "COM")))
        self.pagos()
        return self.alcance()

    def alcance(self) -> dict[str, pd.DataFrame]:
        """Mismo filtro que el script SQL: cada tabla por su propia fecha en 2025 (DEC-05)."""
        t = {k: pd.DataFrame(v, columns=PERMITIDOS[k]).astype(str) for k, v in self.t.items()}
        en25 = lambda s: s.str.startswith("2025")
        t["EBAN"] = t["EBAN"][en25(t["EBAN"].BADAT)]
        t["EKKO"] = t["EKKO"][en25(t["EKKO"].AEDAT)]
        t["EKPO"] = t["EKPO"][t["EKPO"].EBELN.isin(t["EKKO"].EBELN)]
        t["EKBE"] = t["EKBE"][en25(t["EKBE"].BUDAT)]
        t["RBKP"] = t["RBKP"][en25(t["RBKP"].BUDAT)]
        t["RSEG"] = t["RSEG"][(t["RSEG"].BELNR + t["RSEG"].GJAHR).isin(t["RBKP"].BELNR + t["RBKP"].GJAHR)]
        t["BKPF"] = t["BKPF"][en25(t["BKPF"].BUDAT)]
        clave = lambda d: d.BUKRS + d.BELNR + d.GJAHR
        t["BSEG"] = t["BSEG"][clave(t["BSEG"]).isin(clave(t["BKPF"]))]
        fuera = ~en25(t["BSEG"].AUGDT)  # compensaciones de 2026 aún no existen al extraer
        t["BSEG"].loc[fuera, ["AUGDT", "AUGBL", "AUGGJ"]] = ""
        t["CDHDR"] = t["CDHDR"][en25(t["CDHDR"].UDATE)]
        t["CDPOS"] = t["CDPOS"][t["CDPOS"].CHANGENR.isin(t["CDHDR"].CHANGENR)]
        # Ruido de exportación: 0,3 % de filas de EKBE repetidas (las detectan los controles de calidad)
        dup = t["EKBE"].sample(frac=0.003, random_state=int(self.r.integers(1 << 31)))
        t["EKBE"] = pd.concat([t["EKBE"], dup]).sort_values(["EBELN", "EBELP", "BELNR"], kind="stable")
        return {k: v.reset_index(drop=True) for k, v in t.items()}


def conteos_control(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Equivalente a la consulta 11 del script SQL, calculado sobre el dataset sintético."""
    filas = []
    for b, n in t["EBAN"].groupby("BUKRS").BANFN.nunique().items():
        filas.append(("Solicitudes de pedido", b, n))
    for b, n in t["EKKO"].groupby("BUKRS").EBELN.nunique().items():
        filas.append(("Órdenes de compra", b, n))
    for vgabe, objeto in (("1", "Entradas de mercancía"), ("9", "Hojas de entrada de servicios")):
        em = t["EKBE"][t["EKBE"].VGABE == vgabe].drop_duplicates()
        for b, g in em.groupby("BUKRS"):
            filas.append((objeto, b, (g.GJAHR + g.BELNR).nunique()))
    for b, n in t["RBKP"].groupby("BUKRS").size().items():
        filas.append(("Facturas de proveedor (RBKP)", b, n))
    k = t["BSEG"][(t["BSEG"].KOART == "K") & (t["BSEG"].AUGBL != "")]
    for b, n in k.groupby("BUKRS").apply(lambda g: (g.AUGGJ + g.AUGBL).nunique()).items():
        filas.append(("Pagos (documentos de compensación)", b, n))
    return pd.DataFrame(filas, columns=["objeto", "bukrs", "documentos"])


def escribir(t: dict[str, pd.DataFrame], destino: Path, semilla: int, n: int) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for nombre, df in t.items():
        df.to_csv(destino / f"{nombre}_2025_SINTETICO.csv", sep=";", index=False, encoding="utf-8")
    c = conteos_control(t)
    md = ["# Conteos de control SINTÉTICOS (dataset didáctico; no son de SAP)", "",
          "| Objeto | BUKRS | Documentos |", "|---|---|---|"]
    md += [f"| {r.objeto} | {r.bukrs} | {r.documentos} |" for r in c.itertuples()]
    (destino / "conteos_control_SINTETICO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (destino / "LEEME_SINTETICO.txt").write_text(
        "DATASET SINTÉTICO DIDÁCTICO — DATOS INVENTADOS\n"
        "No provienen de SAP ni de ninguna empresa. No presentarlos como datos reales.\n"
        f"Generado por src/sintetico/generar.py · semilla {semilla} · {n} órdenes simuladas.\n"
        "Filas por tabla: " + ", ".join(f"{k}={len(v)}" for k, v in t.items()) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ordenes", type=int, default=1500)
    ap.add_argument("--semilla", type=int, default=2025)
    ap.add_argument("--destino", type=Path, default=DESTINO)
    a = ap.parse_args()
    t = Generador(a.ordenes, a.semilla).ejecutar()
    escribir(t, a.destino, a.semilla, a.ordenes)
    print(f"Dataset SINTÉTICO escrito en {a.destino}: " + ", ".join(f"{k}={len(v)}" for k, v in t.items()))


if __name__ == "__main__":
    main()
