# Mapeo tabla → evento / objeto (Paso 3 · PM2 Procesamiento · tesis 4.4)

- Versión: 1.0 · Fecha: 2026-10-25 · Implementación: `src/ocel/construir.py`, `src/flatten/aplanar.py`
- **Estado: confirmado por el tesista (2026-10-25).** Está
  implementada y verificada con datos sintéticos; si cambias algo, se ajusta el código y se
  repiten las pruebas.
- Se verifica contra los campos reales cuando lleguen las exportaciones (inventario EV-001).

## 1. Tipos de objeto (I1)

| Tipo | Identificador | Tabla de origen | Atributos |
|---|---|---|---|
| solicitud de pedido | `SOL-<BANFN>` | EBAN | sociedad |
| orden de compra | `OC-<EBELN>` | EKKO | sociedad, proveedor (seudónimo) |
| posición de orden | `POS-<EBELN>-<EBELP>` | EKPO | sociedad |
| entrada de mercancía | `EM-<GJAHR>-<MBLNR>` | EKBE (VGABE 1 y 9) | sociedad |
| factura | `FAC-<GJAHR>-<BELNR>` | RBKP | sociedad, proveedor (seudónimo) |
| pago | `PAG-<BUKRS>-<AUGGJ>-<AUGBL>` | BSEG (compensación) + BKPF | sociedad |

Un objeto referenciado por un evento de 2025 pero creado fuera del periodo (por ejemplo, una
entrada de 2025 sobre una orden de 2024) se crea con `origen = referencia` (DEC-05).

## 2. Eventos (un evento = un documento de negocio, no una fila)

| Actividad | Tabla(s) | Regla | Marca de tiempo | Granularidad | Objetos relacionados (E2O) |
|---|---|---|---|---|---|
| Crear solicitud de pedido | EBAN | una por BANFN | BADAT (mínima) | día | solicitud |
| Crear orden de compra | EKKO + EKPO | una por EBELN | EKKO.AEDAT | día | orden + todas sus posiciones |
| Registrar entrada de mercancía | EKBE | VGABE = 1, SHKZG = S, una por documento de material | CPUDT + CPUTM (o BUDAT) | segundo | entrada + posiciones + órdenes |
| Anular entrada de mercancía | EKBE | VGABE = 1, SHKZG = H | CPUDT + CPUTM | segundo | entrada (de anulación) + posiciones + órdenes |
| Registrar / anular hoja de entrada de servicios | EKBE | VGABE = 9 (S / H) | CPUDT + CPUTM | segundo | entrada + posiciones + órdenes |
| Registrar factura / nota de crédito | RBKP + RSEG | una por factura que no sea documento de anulación; XRECH = X → factura | CPUDT + CPUTM (o BUDAT) | segundo | factura + posiciones (RSEG) + órdenes |
| Anular factura | RBKP | factura con STBLG/STJAH presente en RBKP | CPUDT + CPUTM del documento de anulación | segundo | los mismos de la factura original |
| Pagar factura | BSEG + BKPF | partidas de acreedor (KOART = K) compensadas, una por documento de compensación; se excluye la propia partida del pago | BKPF del pago: CPUDT + CPUTM (o AUGDT) | segundo | pago + facturas que paga (BKPF.AWTYP = RMRP, AWKEY = BELNR + GJAHR) |
| Liberar / modificar / borrar solicitud | CDHDR + CDPOS (BANF) | uno por documento de modificación | UDATE + UTIME | segundo | solicitud |
| Liberar orden, Modificar precio / cantidad / fecha de entrega / orden, Borrar posición | CDHDR + CDPOS (EINKBELEG) | uno por documento de modificación; el nombre se elige por el campo (CDPOS.FNAME) con la prioridad LOEKZ > FRGKE/FRGZU > NETPR > MENGE > EINDT | UDATE + UTIME | segundo | orden + posiciones de TABKEY |
| Modificar factura / bloqueo de pago | CDHDR + CDPOS (INCOMINGINVOICE, BELEG) | ZLSPR → bloqueo de pago; BELEG solo si el documento contable es una factura del P2P | UDATE + UTIME | segundo | factura |

- **No son eventos:** EKBE con VGABE = 2 (la factura se toma de RBKP para no duplicarla), CDHDR con
  CHANGE_IND = I (la creación ya está en EBAN, EKKO o RBKP) y cambios contables sin factura del P2P
  (se registran en `docs/exclusiones.md` como "fuera del mapeo").
- **Desempate (RD-02):** los eventos con granularidad de día quedan a las 00:00:00. Si dos eventos
  tienen la misma marca de tiempo, se ordenan por el orden lógico del P2P (solicitud → orden →
  modificación → entrada → factura → pago) y luego por su identificador.

## 3. Relaciones objeto–objeto (I3, I9)

| Relación | Fuente |
|---|---|
| solicitud – posición | EKPO.BANFN/BNFPO y EBAN.EBELN/EBELP |
| orden – posición | EKPO.EBELN |
| posición – entrada | EKBE (VGABE 1 y 9) |
| posición – factura | RSEG.EBELN/EBELP |
| factura – pago | BSEG.AUGBL de la partida de acreedor → BKPF.AWKEY → RBKP |

"Relaciones existentes en SAP" (denominador de I9) son las que se derivan de las tablas dentro del
alcance antes de las exclusiones de calidad.

## 4. Algoritmo de aplanamiento (O2, caso = EBELN)

Se reproduce la extracción tradicional que une cada tabla con la orden a nivel de **fila de origen**:

| Actividad | Fila de O2 por… | Caso |
|---|---|---|
| Crear solicitud | cada posición de solicitud (EBAN) con orden | EBAN.EBELN o EKPO por BANFN/BNFPO |
| Crear orden | cada posición (EKPO) | EBELN |
| Entrada / anulación | cada fila de EKBE | EKBE.EBELN |
| Factura / anulación | cada fila de RSEG | RSEG.EBELN |
| Pago | cada posición de la factura pagada | RSEG.EBELN de la factura |
| Modificaciones | cada campo modificado (CDPOS) | OBJECTID o la orden de la factura o solicitud |

Consecuencias que miden I6 e I7: un evento ligado a varias órdenes se replica en cada caso; uno con
varias filas en la misma orden se repite dentro del caso; uno sin orden (solicitud sin pedido,
factura sin orden, pago de factura sin orden) no aparece en O2. Cada fila de O2 conserva solo el
caso, la posición (EBELP) y el documento propio del evento. Por eso la relación factura–pago no
queda representada en O2.

## 5. Caso de O1 para comparar con O2 (I10–I13, DEC-09)

Para cada orden de compra, el caso de O1 está formado por los eventos de los objetos alcanzables
desde la orden: orden → posiciones → solicitudes, entradas y facturas → pagos. Cada evento cuenta
**una sola vez**, ordenado como en la sección 2.
