# Dataset sintético didáctico (DEC-12)

> **Los datos de este dataset son INVENTADOS.** No provienen de SAP ni de la empresa. Sirven para
> explicar y demostrar el artefacto con un volumen realista. No deben presentarse como datos de
> la empresa ni como resultados de la tesis, y no sirven para contrastar HE1 ni HE2.

## Cómo generarlo y procesarlo

```
.venv\Scripts\python -m src.sintetico.generar
.venv\Scripts\python -m src.pipeline --didactico
```

- Datos: `data/sintetico_didactico/` (10 tablas `*_2025_SINTETICO.csv`, conteos de control sintéticos y `LEEME_SINTETICO.txt`).
- Resultados: `data/output_didactico/` (O1/O2 en OCEL, ficha Excel con la versión "DATOS SINTÉTICOS DIDÁCTICOS", exclusiones, variantes, validación cruzada).
- Opciones: `--ordenes N` y `--semilla S`. Con la misma semilla se obtiene exactamente el mismo dataset (CP-22).

## Qué simula

| Comportamiento | Parámetro aproximado |
|---|---|
| Sociedades PE01 / CL01 / EC01 | 55 % / 30 % / 15 % de las órdenes |
| Estacionalidad mensual | pico en septiembre–noviembre |
| Órdenes con solicitud previa | 70 %; 5 % de solicitudes sin orden |
| Posiciones por orden | 1 (50 %) a 5 |
| Servicios (hoja de entrada en vez de entrada de mercancía) | 12 % de las órdenes |
| Liberación de la orden; cambios de precio, cantidad o fecha; borrado de posición | 60 %; 10 %, 5 %, 4 %; 3 % |
| Entrada única o por posición; parcial; anulación y nueva entrada | 70 % / 30 %; 8 %; 4 % |
| Factura antes de la entrada (mala práctica) | 8 % |
| Factura que cubre dos órdenes; factura sin orden; anulación de factura | 5 %; 5 % de las facturas; 2 % |
| Bloqueo o liberación de pago | 10 % de las facturas |
| Pago en corridas de martes y jueves, por proveedor, según el plazo (15–90 días) | — |
| Órdenes de octubre–noviembre de 2024 con eventos en 2025 | 4 % |
| Filas duplicadas en la exportación de EKBE | 0,3 % |

Al final se aplica el mismo alcance que el script SQL (cada tabla por su fecha en 2025). Por eso
hay truncamiento de fin de año: órdenes de diciembre sin factura ni pago, igual que en una
extracción real.

## Uso en la explicación

- Mostrar el flujo completo: generar → `--didactico` → abrir `O1.jsonocel` en OC-PM → ficha.
- Mostrar cómo la validación cruzada detectó DEF-02 y DEF-03 (`docs/defectos.md`).
- Si se usan capturas o cifras de este dataset en un documento, rotularlas como **"datos sintéticos de demostración"**.
