# Hallazgos del P2P (Paso 6 · tesis 4.7)

**Pendiente: no hay hallazgos todavía.** Solo pueden salir de las exportaciones reales de SAP, y
`data/raw/` está vacío. Las reglas del proyecto prohíben inventar valores, y los resultados con datos de prueba
sintéticos no describen el proceso de la empresa, así que no se reportan aquí.

Cuando se ejecute el pipeline con los datos reales, esta sección se llenará solo con valores
calculados. Las salidas que la alimentan son:

| Hallazgo posible | Fuente en `data/output/` |
|---|---|
| Facturas sin orden de compra | `indicadores_desagregados.csv` (I6 de O2 por actividad) y `calidad.json` |
| Factura registrada antes de la entrada de mercancía | `calidad.json` → `factura_antes_de_entrada` |
| Pagos antes de la factura (imposibles en SAP) | `calidad.json` → `pago_antes_de_factura` |
| Modificaciones posteriores (precio, cantidad, borrado) | `variantes_O1.csv` |
| Posiciones sin entrada o sin factura | `conciliacion_posiciones.csv` |
| Tiempos de ciclo atípicos | `resultados_estadisticos.json`, hoja "Tiempos" de la ficha |
| Órdenes sin solicitud previa | `variantes_O1.csv` |
