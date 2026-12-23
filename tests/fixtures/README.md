# Datos de prueba SINTÉTICOS (DEC-04)

**Estos archivos no son datos de SAP ni de la empresa.** Se escribieron a mano para los casos de
prueba CP-02 a CP-20, con el mismo formato que produce `src/extract/extraccion_p2p.sql`. Sirven para
verificar el artefacto con resultados esperados calculados a mano; nunca se usan como resultados de
la tesis ni se mezclan con `data/raw/`.

Usuarios (`USUARIO_A`…), proveedores (`V100`…) y documentos son ficticios.

## Escenarios que contienen

| Escenario | Documentos | Técnica |
|---|---|---|
| Orden con solicitud, cambio de precio, entrada, factura y pago | OC 4500000001 (2 posiciones), SOL 1000001 | Normal |
| Orden sin solicitud; factura antes de la entrada | OC 4500000002 | Partición de equivalencia / mala práctica |
| Factura que cubre dos órdenes (convergencia en O2) | Factura 5100000003 → OC 4500000002 y 4500000003 | Basada en riesgo (I7) |
| Solicitud sin orden (se pierde en O2) | SOL 1000002 | Partición de equivalencia (I6) |
| Factura sin orden de compra (se pierde en O2) | Factura 5100000004 | Partición de equivalencia (I6) |
| Borrado de posición | OC 4500000004 | Normal |
| Valores límite de fecha | OC 4500000005 (31/12/2024), SOL 1000003 (01/01/2025), OC 4500000007 (31/12/2025), OC 4500000006 (01/01/2026) | Valores límite |
| Entrada y su anulación | OC 4500000008 pos. 10: EM 5000000004 y 5000000005 | Transiciones de estado |
| Pago antes de la factura (imposible en SAP) | Pago 1500000003 / factura 5100000006 | Transiciones de estado (error) |
| Fila duplicada exacta | EKBE de la EM 5000000004 | Error |
| Factura sin marca de tiempo | Factura 5100000007 | Error (RD-02) |
| Posiciones intercaladas de la misma orden (divergencia) | OC 4500000008 pos. 10 y 20 | Basada en riesgo (I8) |

Los valores esperados de cada indicador se calcularon a mano y están en `tests/test_CP09_indicadores.py`.
