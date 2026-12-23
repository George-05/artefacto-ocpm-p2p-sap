# Inventario del dataset (Paso 0) — EV-001

- Fecha de generación: 2026-10-25
- Generado por: `src/quality/inventario.py` (solo estructura y conteos; no se imprimen filas)
- Carpeta inspeccionada: `data/raw/`
- Archivos de datos encontrados: **0**

## 1. Tablas presentes frente a las 10 tablas del alcance

| Tabla | Objeto P2P | Presente | Filas | Archivo(s) |
|---|---|---|---|---|
| EBAN | Solicitud de pedido | **No** | - | - |
| EKKO | Orden de compra (cabecera) | **No** | - | - |
| EKPO | Posición de orden de compra | **No** | - | - |
| EKBE | Historial de pedido (EM / factura) | **No** | - | - |
| RBKP | Factura de proveedor (cabecera) | **No** | - | - |
| RSEG | Factura de proveedor (posición) | **No** | - | - |
| BKPF | Documento contable (cabecera) | **No** | - | - |
| BSEG | Documento contable (posición) / pago | **No** | - | - |
| CDHDR | Cabecera de documento de modificación | **No** | - | - |
| CDPOS | Posición de documento de modificación | **No** | - | - |

## 2. Estructura por archivo

_No hay archivos en `data/raw/`. No se puede inventariar ninguna tabla._

## 3. Diferencias con el alcance de la tesis

- Faltan 10 de 10 tablas: EBAN, EKKO, EKPO, EKBE, RBKP, RSEG, BKPF, BSEG, CDHDR, CDPOS.

## 4. Campos con datos personales y campos necesarios para I1–I13

Según la estructura estándar de SAP; se verifica contra las exportaciones reales cuando lleguen.

| Tabla | Necesarios para I1–I13 | Personales (seudonimizar / eliminar) |
|---|---|---|
| EBAN | BANFN, BNFPO, BADAT, FRGDT, EBELN, EBELP, WERKS | ERNAM, AFNAM |
| EKKO | EBELN, AEDAT, BEDAT, LIFNR, BUKRS | ERNAM, LIFNR, VERKF, TELF1, ADRNR |
| EKPO | EBELN, EBELP, AEDAT, BANFN, BNFPO, WERKS, BUKRS | - |
| EKBE | EBELN, EBELP, VGABE, GJAHR, BELNR, BUZEI, BUDAT, CPUDT, CPUTM, BEWTP, SHKZG | ERNAM |
| RBKP | BELNR, GJAHR, BLDAT, BUDAT, CPUDT, CPUTM, LIFNR, STBLG, BUKRS | USNAM, LIFNR |
| RSEG | BELNR, GJAHR, BUZEI, EBELN, EBELP, BUKRS | - |
| BKPF | BUKRS, BELNR, GJAHR, BLDAT, BUDAT, CPUDT, CPUTM, AWKEY, AWTYP, BLART | USNAM, BKTXT |
| BSEG | BUKRS, BELNR, GJAHR, BUZEI, AUGDT, AUGBL, KOART, EBELN, EBELP, LIFNR | LIFNR, SGTXT, ZUONR |
| CDHDR | OBJECTCLAS, OBJECTID, CHANGENR, UDATE, UTIME, TCODE | USERNAME |
| CDPOS | OBJECTCLAS, OBJECTID, CHANGENR, TABNAME, TABKEY, FNAME, CHNGIND | VALUE_NEW, VALUE_OLD |

- Usuarios (ERNAM, USNAM, USERNAME) → `USR-xxxx`; proveedores (LIFNR) → `PROV-xxxx`.
- Textos libres y datos de contacto (AFNAM, VERKF, TELF1, ADRNR, BKTXT, SGTXT, ZUONR) se eliminan.
- CDPOS VALUE_NEW/VALUE_OLD se eliminan: I1–I13 solo necesitan qué campo cambió (TABNAME, FNAME, CHNGIND).
- Montos (NETWR, WRBTR, DMBTR…) no se conservan: ningún indicador I1–I13 los requiere.
