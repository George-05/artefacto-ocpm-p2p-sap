> **EV-006 · DATOS SINTÉTICOS DE PRUEBA (tests/fixtures).** No son resultados de SAP ni de la tesis.

# Registros excluidos con motivo (RF-10)

- Generado por `src/quality/controles.py` · 2026-10-25
- `cuenta_I6 = True`: el evento está en el alcance de SAP y falta en el registro (cuenta como evento faltante en I6). `False`: fuera del alcance (periodo, mapeo) o duplicado de fila.

## Cuadre por tabla (registros de entrada = usados + excluidos)

| Tabla | Filas de entrada | Excluidas | Usadas |
|---|---|---|---|
| EBAN | 4 | 0 | 4 |
| EKKO | 8 | 2 | 6 |
| EKPO | 10 | 2 | 8 |
| EKBE | 8 | 1 | 7 |
| RBKP | 7 | 0 | 7 |
| RSEG | 8 | 0 | 8 |
| BKPF | 6 | 0 | 6 |
| BSEG | 6 | 0 | 6 |
| CDHDR | 2 | 0 | 2 |
| CDPOS | 2 | 0 | 2 |

## Resumen por motivo

| Tabla | Motivo | Registros | Cuenta en I6 |
|---|---|---|---|
| EKBE | Duplicado exacto | 1 | No |
| EKKO | Fuera del periodo 2025 | 2 | No |
| EKPO | Cabecera EKKO fuera del periodo o ausente | 2 | No |
| RBKP/RSEG | Marca de tiempo nula o inválida | 1 | Sí |

## Detalle

| Tabla | Clave | Motivo |
|---|---|---|
| EKBE | 4500000008-00010-1-2025-5000000004-0001 | Duplicado exacto |
| EKKO | 4500000005 | Fuera del periodo 2025 |
| EKKO | 4500000006 | Fuera del periodo 2025 |
| EKPO | 4500000005-00010 | Cabecera EKKO fuera del periodo o ausente |
| EKPO | 4500000006-00010 | Cabecera EKKO fuera del periodo o ausente |
| RBKP/RSEG | EV-FAC-2025-5100000007 | Marca de tiempo nula o inválida |
