# Conteos de control obtenidos directamente en SAP

**Estado: pendiente.** Se llenan con el resultado de la consulta 11 de
`src/extract/extraccion_p2p.sql`, ejecutada por personal de la empresa en SAP. No inventar ni
estimar valores: si un conteo no se entrega, se deja la fila sin número y RD-04 queda bloqueado.

- Fecha de obtención: —
- Ejecutado por (rol, no nombre): —
- Sistema / mandante: —

El pipeline (`src/quality/conciliacion.py`) lee solo las filas cuya tercera columna es un número.
Escribir el código BUKRS real en la segunda columna (una fila por objeto y sociedad).

| Objeto | BUKRS | Documentos |
|---|---|---|
| Solicitudes de pedido | <SOC_PE> | |
| Solicitudes de pedido | <SOC_CL> | |
| Solicitudes de pedido | <SOC_EC> | |
| Órdenes de compra | <SOC_PE> | |
| Órdenes de compra | <SOC_CL> | |
| Órdenes de compra | <SOC_EC> | |
| Entradas de mercancía | <SOC_PE> | |
| Entradas de mercancía | <SOC_CL> | |
| Entradas de mercancía | <SOC_EC> | |
| Facturas de proveedor (RBKP) | <SOC_PE> | |
| Facturas de proveedor (RBKP) | <SOC_CL> | |
| Facturas de proveedor (RBKP) | <SOC_EC> | |
| Pagos (documentos de compensación) | <SOC_PE> | |
| Pagos (documentos de compensación) | <SOC_CL> | |
| Pagos (documentos de compensación) | <SOC_EC> | |
