"""RF-02 — Construcción de O1 (registro de eventos centrado en objetos) desde data/pseudo/.

Implementa el mapeo tabla → evento / objeto de docs/mapeo.md. Un evento de O1 es un hecho de
negocio a nivel de documento (una solicitud, una orden, un documento de material, una factura,
un pago, un documento de modificación), no una fila: así O1 no duplica eventos (I7 = 0).
Además se guardan las "filas" de origen de cada evento, que O2 usa para el aplanamiento.
"""
from dataclasses import dataclass

import pandas as pd

from src.comun import cargar, en_periodo, marca
from src.quality.inventario import TABLAS

# Actividades y su rango para desempatar marcas de tiempo iguales (granularidad de día)
ACTIVIDADES = [
    "Crear solicitud de pedido", "Liberar solicitud de pedido", "Modificar solicitud de pedido",
    "Borrar solicitud de pedido", "Crear orden de compra", "Liberar orden de compra",
    "Modificar orden de compra", "Modificar precio", "Modificar cantidad",
    "Modificar fecha de entrega", "Borrar posición de orden de compra",
    "Registrar entrada de mercancía", "Anular entrada de mercancía",
    "Registrar hoja de entrada de servicios", "Anular hoja de entrada de servicios",
    "Registrar factura", "Registrar nota de crédito", "Modificar factura",
    "Modificar bloqueo de pago", "Anular factura", "Pagar factura",
]
RANGO = {a: i for i, a in enumerate(ACTIVIDADES)}

TIPOS = ["solicitud", "orden", "posicion", "entrada", "factura", "pago"]
RELACIONES = ["solicitud-posicion", "orden-posicion", "posicion-entrada", "posicion-factura",
              "factura-pago"]

# Prioridad de campos modificados (CDPOS.FNAME) para nombrar el evento de cambio
CAMBIOS = [
    ({"LOEKZ"}, {"BANF": "Borrar solicitud de pedido",
                 "EINKBELEG": "Borrar posición de orden de compra"}),
    ({"FRGKZ", "FRGZU", "FRGKE", "FRGST"}, {"BANF": "Liberar solicitud de pedido",
                                           "EINKBELEG": "Liberar orden de compra"}),
    ({"NETPR"}, {"EINKBELEG": "Modificar precio"}),
    ({"MENGE"}, {"EINKBELEG": "Modificar cantidad", "BANF": "Modificar solicitud de pedido"}),
    ({"EINDT"}, {"EINKBELEG": "Modificar fecha de entrega"}),
    ({"ZLSPR"}, {"INCOMINGINVOICE": "Modificar bloqueo de pago", "BELEG": "Modificar bloqueo de pago"}),
]
CAMBIO_GENERICO = {"BANF": "Modificar solicitud de pedido", "EINKBELEG": "Modificar orden de compra",
                   "INCOMINGINVOICE": "Modificar factura", "BELEG": "Modificar factura"}

FECHA_PROPIA = {"EBAN": "BADAT", "EKKO": "AEDAT", "EKBE": "BUDAT", "RBKP": "BUDAT", "CDHDR": "UDATE"}
HIJAS = {"EKKO": ("EKPO", ["EBELN"]), "RBKP": ("RSEG", ["BELNR", "GJAHR"]),
         "CDHDR": ("CDPOS", ["OBJECTCLAS", "OBJECTID", "CHANGENR"])}

M_NULA = "Marca de tiempo nula o inválida"
M_PERIODO = "Fuera del periodo 2025"
M_SIN_OBJETO = "Evento sin objeto"


@dataclass
class O1:
    eventos: pd.DataFrame        # evento_id, actividad, timestamp, bukrs, usuario, fuente, granularidad
    objetos: pd.DataFrame        # objeto_id, tipo, bukrs, proveedor, origen
    e2o: pd.DataFrame            # evento_id, objeto_id, tipo
    o2o: pd.DataFrame            # origen, destino, relacion
    filas: pd.DataFrame          # evento_id, ebeln, ebelp, documento (grano de fila de origen, para O2)
    candidatos: pd.DataFrame     # evento_id, actividad, bukrs, motivo, cuenta_I6
    relaciones_sap: pd.DataFrame  # origen, destino, relacion, bukrs (existentes en las tablas)
    exclusiones: pd.DataFrame    # tabla, clave, motivo, cuenta_I6


def _clave(tabla: str, fila) -> str:
    return "-".join(str(fila.get(c, "")) for c in TABLAS[tabla]["claves"])


class _Constructor:
    def __init__(self, t: dict[str, pd.DataFrame]):
        self.t = t
        self.objetos: dict[str, dict] = {}
        self.rels: set[tuple[str, str, str]] = set()
        self.cand: list[dict] = []
        self.excl: list[dict] = []

    # ---------- objetos y relaciones ----------
    def obj(self, oid, tipo, bukrs="", proveedor="", origen="extraído"):
        o = self.objetos.get(oid)
        if o is None:
            self.objetos[oid] = dict(objeto_id=oid, tipo=tipo, bukrs=bukrs or "N/D",
                                     proveedor=proveedor, origen=origen)
        elif origen == "extraído" and o["origen"] != "extraído":
            o.update(bukrs=bukrs or o["bukrs"], proveedor=proveedor or o["proveedor"], origen=origen)
        return oid

    def posicion(self, ebeln, ebelp, bukrs):
        """Posición referenciada por un evento; si no se extrajo (orden de otro periodo) se crea como referencia."""
        oc = self.obj(f"OC-{ebeln}", "orden", bukrs, origen="referencia")
        pos = self.obj(f"POS-{ebeln}-{ebelp}", "posicion", bukrs, origen="referencia")
        self.rels.add((oc, pos, "orden-posicion"))
        return oc, pos

    def evento(self, **e):
        e.setdefault("propios", [])
        self.cand.append(e)

    # ---------- preparación ----------
    def preparar(self):
        for nombre, df in self.t.items():
            dup = df.duplicated(keep="first")
            for _, f in df[dup].iterrows():
                self.excl.append(dict(tabla=nombre, clave=_clave(nombre, f), motivo="Duplicado exacto", cuenta_I6=False))
            self.t[nombre] = df[~dup].reset_index(drop=True)
        for nombre, campo in FECHA_PROPIA.items():
            df = self.t[nombre]
            f = marca(df[campo])
            fuera = f.notna() & ~en_periodo(f)
            for _, fila in df[fuera].iterrows():
                self.excl.append(dict(tabla=nombre, clave=_clave(nombre, fila), motivo=M_PERIODO, cuenta_I6=False))
            self.t[nombre] = df[~fuera].reset_index(drop=True)
            if nombre in HIJAS:
                hija, claves = HIJAS[nombre]
                h = self.t[hija]
                quedan = h.set_index(claves).index.isin(self.t[nombre].set_index(claves).index)
                for _, fila in h[~quedan].iterrows():
                    self.excl.append(dict(tabla=hija, clave=_clave(hija, fila),
                                          motivo=f"Cabecera {nombre} fuera del periodo o ausente", cuenta_I6=False))
                self.t[hija] = h[quedan].reset_index(drop=True)

    # ---------- eventos por tabla ----------
    def solicitudes_y_ordenes(self):
        eban, ekko, ekpo = self.t["EBAN"], self.t["EKKO"], self.t["EKPO"]
        self.pos_de_sol = {(r.BANFN, r.BNFPO): (r.EBELN, r.EBELP) for r in ekpo.itertuples() if r.BANFN}
        self.pos_de_sol.update({(r.BANFN, r.BNFPO): (r.EBELN, r.EBELP) for r in eban.itertuples() if r.EBELN})

        eban = eban.assign(ts=marca(eban.BADAT))
        for banfn, g in eban.groupby("BANFN", sort=True):
            sol = self.obj(f"SOL-{banfn}", "solicitud", g.BUKRS.iloc[0])
            filas = [(po[0], po[1], sol) for r in g.itertuples()
                     if (po := self.pos_de_sol.get((banfn, r.BNFPO)))]
            self.evento(evento_id=f"EV-SOL-{banfn}", actividad="Crear solicitud de pedido", ts=g.ts.min(),
                        bukrs=g.BUKRS.iloc[0], usuario=g.ERNAM.iloc[0], fuente="EBAN", granularidad="día",
                        objetos=[sol], filas=filas, propios=[sol])
        for r in eban.itertuples():
            if r.EBELN:
                self.rels.add((f"SOL-{r.BANFN}", f"POS-{r.EBELN}-{r.EBELP}", "solicitud-posicion"))

        ekko = ekko.assign(ts=marca(ekko.AEDAT))
        items = dict(tuple(ekpo.groupby("EBELN")))
        for r in ekko.itertuples():
            oc = self.obj(f"OC-{r.EBELN}", "orden", r.BUKRS, r.LIFNR)
            posiciones, filas = [], []
            for p in items.get(r.EBELN, pd.DataFrame(columns=ekpo.columns)).itertuples():
                pos = self.obj(f"POS-{p.EBELN}-{p.EBELP}", "posicion", r.BUKRS)
                self.rels.add((oc, pos, "orden-posicion"))
                if p.BANFN:
                    self.rels.add((f"SOL-{p.BANFN}", pos, "solicitud-posicion"))
                posiciones.append(pos)
                filas.append((p.EBELN, p.EBELP, ""))
            self.evento(evento_id=f"EV-OC-{r.EBELN}", actividad="Crear orden de compra", ts=r.ts,
                        bukrs=r.BUKRS, usuario=r.ERNAM, fuente="EKKO/EKPO", granularidad="día",
                        objetos=[oc] + posiciones, filas=filas or [(r.EBELN, "", "")],
                        propios=[oc] + posiciones)

    def entradas(self):
        e = self.t["EKBE"]
        e = e[e.VGABE.isin(["1", "9"])]
        e = e.assign(ts=marca(e.CPUDT, e.CPUTM).fillna(marca(e.BUDAT)))
        for (gjahr, belnr), g in e.groupby(["GJAHR", "BELNR"], sort=True):
            bukrs = g.BUKRS.iloc[0]
            em = self.obj(f"EM-{gjahr}-{belnr}", "entrada", bukrs)
            anula = (g.SHKZG == "H").any()
            if g.VGABE.iloc[0] == "1":
                act = "Anular entrada de mercancía" if anula else "Registrar entrada de mercancía"
            else:
                act = "Anular hoja de entrada de servicios" if anula else "Registrar hoja de entrada de servicios"
            objetos, filas = [em], []
            for r in g.itertuples():
                oc, pos = self.posicion(r.EBELN, r.EBELP, bukrs)
                self.rels.add((pos, em, "posicion-entrada"))
                objetos += [pos, oc]
                filas.append((r.EBELN, r.EBELP, em))
            self.evento(evento_id=f"EV-EM-{gjahr}-{belnr}", actividad=act, ts=g.ts.min(), bukrs=bukrs,
                        usuario=g.ERNAM.iloc[0], fuente="EKBE",
                        granularidad="segundo" if g.CPUTM.ne("").all() else "día",
                        objetos=objetos, filas=filas, propios=[em])

    def facturas(self):
        rb, rs = self.t["RBKP"], self.t["RSEG"]
        rb = rb.assign(ts=marca(rb.CPUDT, rb.CPUTM).fillna(marca(rb.BUDAT)))
        indice = {(r.GJAHR, r.BELNR): r for r in rb.itertuples()}
        anulaciones = {(r.STJAH, r.STBLG) for r in rb.itertuples() if r.STBLG}
        posiciones = dict(tuple(rs.groupby(["GJAHR", "BELNR"])))
        self.filas_fac: dict[str, list] = {}
        for r in rb.itertuples():
            if (r.GJAHR, r.BELNR) in anulaciones:
                continue  # el documento de anulación se representa como evento de la factura original
            fac = self.obj(f"FAC-{r.GJAHR}-{r.BELNR}", "factura", r.BUKRS, r.LIFNR)
            objetos, filas = [fac], []
            for s in posiciones.get((r.GJAHR, r.BELNR), pd.DataFrame(columns=rs.columns)).itertuples():
                if not s.EBELN:
                    continue
                oc, pos = self.posicion(s.EBELN, s.EBELP, r.BUKRS)
                self.rels.add((pos, fac, "posicion-factura"))
                objetos += [pos, oc]
                filas.append((s.EBELN, s.EBELP, fac))
            self.filas_fac[fac] = filas
            self.evento(evento_id=f"EV-FAC-{r.GJAHR}-{r.BELNR}",
                        actividad="Registrar factura" if r.XRECH == "X" else "Registrar nota de crédito",
                        ts=r.ts, bukrs=r.BUKRS, usuario=r.USNAM, fuente="RBKP/RSEG",
                        granularidad="segundo" if r.CPUTM else "día",
                        objetos=objetos, filas=filas, propios=[fac])
            rev = indice.get((r.STJAH, r.STBLG)) if r.STBLG else None
            if rev is not None:
                self.evento(evento_id=f"EV-FAC-{r.GJAHR}-{r.BELNR}-ANUL", actividad="Anular factura",
                            ts=rev.ts, bukrs=r.BUKRS, usuario=rev.USNAM, fuente="RBKP",
                            granularidad="segundo" if rev.CPUTM else "día",
                            objetos=list(objetos), filas=list(filas))

    def pagos(self):
        bseg, bkpf = self.t["BSEG"], self.t["BKPF"]
        self.bkpf = {(r.BUKRS, r.BELNR, r.GJAHR): r for r in bkpf.itertuples()}
        # Todas las partidas de acreedor compensadas, incluida la del propio documento de pago: así
        # se conserva el pago de 2025 de una factura contabilizada fuera del periodo (DEC-05, DEF-02).
        todas = bseg[(bseg.KOART == "K") & (bseg.AUGBL != "")]
        propia = (todas.BELNR == todas.AUGBL) & (todas.GJAHR == todas.AUGGJ)
        for (bukrs, auggj, augbl), g_todas in todas.groupby(["BUKRS", "AUGGJ", "AUGBL"], sort=True):
            g = g_todas[~propia[g_todas.index]]
            pag = self.obj(f"PAG-{bukrs}-{auggj}-{augbl}", "pago", bukrs)
            comp = self.bkpf.get((bukrs, augbl, auggj))
            if comp is not None and comp.CPUDT:
                ts = marca(pd.Series([comp.CPUDT]), pd.Series([comp.CPUTM])).iloc[0]
            else:
                ts = marca(g_todas.AUGDT).min()
            objetos, filas = [pag], []
            for r in g.itertuples():
                doc = self.bkpf.get((r.BUKRS, r.BELNR, r.GJAHR))
                if doc is None or doc.AWTYP != "RMRP" or len(doc.AWKEY) < 14:
                    continue
                fac = f"FAC-{doc.AWKEY[10:14]}-{doc.AWKEY[:10]}"
                if fac in self.objetos and fac not in objetos:
                    self.rels.add((fac, pag, "factura-pago"))
                    objetos.append(fac)
                    filas += [(e, p, pag) for e, p, _ in self.filas_fac.get(fac, [])]
            self.evento(evento_id=f"EV-PAG-{bukrs}-{auggj}-{augbl}", actividad="Pagar factura", ts=ts,
                        bukrs=bukrs, usuario=comp.USNAM if comp is not None else "", fuente="BSEG/BKPF",
                        granularidad="segundo" if comp is not None and comp.CPUTM else "día",
                        objetos=objetos, filas=filas, propios=[pag])

    def modificaciones(self):
        cd, cp = self.t["CDHDR"], self.t["CDPOS"]
        cd = cd[cd.CHANGE_IND != "I"]  # la creación ya está representada por EBAN/EKKO/RBKP
        cd = cd.assign(ts=marca(cd.UDATE, cd.UTIME))
        pos_cd = dict(tuple(cp.groupby(["OBJECTCLAS", "OBJECTID", "CHANGENR"])))
        for r in cd.itertuples():
            filas_cd = pos_cd.get((r.OBJECTCLAS, r.OBJECTID, r.CHANGENR), pd.DataFrame(columns=cp.columns))
            campos = set(filas_cd.FNAME)
            act = next((m[r.OBJECTCLAS] for f, m in CAMBIOS if f & campos and r.OBJECTCLAS in m),
                       CAMBIO_GENERICO.get(r.OBJECTCLAS))
            objetos, filas = [], []
            if r.OBJECTCLAS == "EINKBELEG":
                oc = self.obj(f"OC-{r.OBJECTID}", "orden", origen="referencia")
                objetos.append(oc)
                for p in filas_cd.itertuples():
                    ebelp = p.TABKEY[13:18] if p.TABNAME in ("EKPO", "EKET") else ""
                    if ebelp:
                        _, pos = self.posicion(r.OBJECTID, ebelp, self.objetos[oc]["bukrs"])
                        objetos.append(pos)
                    filas.append((r.OBJECTID, ebelp, ""))
            elif r.OBJECTCLAS == "BANF":
                sol = self.obj(f"SOL-{r.OBJECTID}", "solicitud", origen="referencia")
                objetos.append(sol)
                for p in filas_cd.itertuples():
                    if po := self.pos_de_sol.get((r.OBJECTID, p.TABKEY[13:18])):
                        filas.append((po[0], po[1], sol))
            else:
                fac = None
                if r.OBJECTCLAS == "INCOMINGINVOICE":
                    fac = f"FAC-{r.OBJECTID[10:14]}-{r.OBJECTID[:10]}"
                elif r.OBJECTCLAS == "BELEG":
                    doc = self.bkpf.get((r.OBJECTID[3:7], r.OBJECTID[7:17], r.OBJECTID[17:21]))
                    if doc is not None and doc.AWTYP == "RMRP":
                        fac = f"FAC-{doc.AWKEY[10:14]}-{doc.AWKEY[:10]}"
                if fac is None or fac not in self.objetos:
                    self.excl.append(dict(tabla="CDHDR", clave=_clave("CDHDR", r._asdict()),
                                          motivo="Modificación fuera del mapeo (sin objeto del P2P)",
                                          cuenta_I6=False))
                    continue
                objetos.append(fac)
                filas = [(e, p, fac) for e, p, _ in self.filas_fac.get(fac, [])]
            bukrs = self.objetos[objetos[0]]["bukrs"]
            self.evento(evento_id=f"EV-CD-{r.OBJECTCLAS}-{r.OBJECTID}-{r.CHANGENR}", actividad=act,
                        ts=r.ts, bukrs=bukrs, usuario=r.USERNAME, fuente="CDHDR/CDPOS",
                        granularidad="segundo", objetos=objetos, filas=filas)

    # ---------- calidad y ensamblado ----------
    def ensamblar(self) -> O1:
        candidatos_obj = set(self.objetos)
        quitar = set()
        for e in self.cand:
            if pd.isna(e["ts"]):
                e["motivo"], e["cuenta_I6"] = M_NULA, True
            elif not en_periodo(pd.Series([e["ts"]])).iloc[0]:
                e["motivo"], e["cuenta_I6"] = M_PERIODO, False
            elif not e["objetos"]:
                e["motivo"], e["cuenta_I6"] = M_SIN_OBJETO, True
            else:
                e["motivo"], e["cuenta_I6"] = "", True
            if e["motivo"]:
                self.excl.append(dict(tabla=e["fuente"], clave=e["evento_id"], motivo=e["motivo"],
                                      cuenta_I6=e["cuenta_I6"]))
                if e["cuenta_I6"]:
                    quitar |= set(e["propios"])
        validos = [e for e in self.cand if not e["motivo"]]
        objetos = pd.DataFrame([o for k, o in sorted(self.objetos.items()) if k not in quitar],
                               columns=["objeto_id", "tipo", "bukrs", "proveedor", "origen"])
        vivos = set(objetos.objeto_id)

        eventos = pd.DataFrame([{k: e[k] for k in ("evento_id", "actividad", "bukrs", "usuario", "fuente",
                                                    "granularidad")} | {"timestamp": e["ts"]} for e in validos],
                               columns=["evento_id", "actividad", "timestamp", "bukrs", "usuario", "fuente",
                                        "granularidad"])
        eventos["rango"] = eventos.actividad.map(RANGO)
        eventos = eventos.sort_values(["timestamp", "rango", "evento_id"]).drop(columns="rango").reset_index(drop=True)

        tipo = objetos.set_index("objeto_id").tipo
        e2o = pd.DataFrame([(e["evento_id"], o) for e in validos for o in dict.fromkeys(e["objetos"]) if o in vivos],
                           columns=["evento_id", "objeto_id"])
        e2o["tipo"] = e2o.objeto_id.map(tipo)

        rels = pd.DataFrame(sorted(self.rels), columns=["origen", "destino", "relacion"])
        rels = rels[rels.origen.isin(candidatos_obj) & rels.destino.isin(candidatos_obj)]
        rels["bukrs"] = rels.origen.map({k: o["bukrs"] for k, o in self.objetos.items()})
        o2o = rels[rels.origen.isin(vivos) & rels.destino.isin(vivos)][["origen", "destino", "relacion"]]

        filas = pd.DataFrame([(e["evento_id"], *f) for e in validos for f in e["filas"] if f[0]],
                             columns=["evento_id", "ebeln", "ebelp", "documento"])
        candidatos = pd.DataFrame([{k: e[k] for k in ("evento_id", "actividad", "bukrs", "motivo", "cuenta_I6")}
                                   for e in self.cand],
                                  columns=["evento_id", "actividad", "bukrs", "motivo", "cuenta_I6"])
        exclusiones = pd.DataFrame(self.excl, columns=["tabla", "clave", "motivo", "cuenta_I6"])
        return O1(eventos, objetos, e2o, o2o.reset_index(drop=True), filas, candidatos,
                  rels.reset_index(drop=True), exclusiones)


def construir(pseudo_dir) -> O1:
    c = _Constructor(cargar(pseudo_dir))
    c.preparar()
    c.solicitudes_y_ordenes()
    c.entradas()
    c.facturas()
    c.pagos()
    c.modificaciones()
    return c.ensamblar()
