# Casos de prueba (Paso 5 · PM2 Evaluación · tesis 4.6)

- Versión del artefacto: v1.0 · Fecha de ejecución: 2026-10-25 · Ejecutor: pytest 9.1.1 (automático) sobre Python 3.12.10
- Datos de entrada: **datos de prueba sintéticos** (`tests/fixtures/`, DEC-04), salvo CP-01, que
  revisa el script SQL. Ningún caso se ha ejecutado aún con las exportaciones reales de SAP.
- Comando: `python run_all.py` (o `python -m pytest -v tests`) · Evidencia de la corrida: EV-004.
- Precondición común (CP-02 a CP-20): entorno `.venv` con `requirements.txt`. El pipeline se ejecuta
  una vez sobre `tests/fixtures/sap_sintetico/`, en una carpeta temporal fuera del repositorio
  (`tests/conftest.py`).

## Resumen

| CP | Objetivo | Requisito | Técnica | Pruebas | Estado | Evidencia |
|---|---|---|---|---|---|---|
| CP-01 | Script SQL: 10 tablas, 3 sociedades, 2025, sin campos innecesarios | RF-08 | Revisión estática | 6/6 | aprobado | EV-002, EV-004 |
| CP-02 | Formato USR/PROV y sin valores originales | RF-01, RD-03 | Privacidad | 2/2 | aprobado | EV-004 |
| CP-03 | Seudónimo consistente entre tablas y corridas; equivalencias fuera del repo | RF-01 | Partición de equivalencia | 3/3 | aprobado | EV-004 |
| CP-04 | Integridad de O1 (E2O, O2O, tipos) | RF-02 | Basada en riesgo | 4/4 | aprobado | EV-004 |
| CP-05 | Facturas con y sin orden | RF-02, RF-03 | Partición de equivalencia | 3/3 | aprobado | EV-004 |
| CP-06 | Órdenes con y sin solicitud | RF-02, RF-03 | Partición de equivalencia | 3/3 | aprobado | EV-004 |
| CP-07 | Fechas límite 31/12/2024 – 01/01/2026 | RD-01, RF-10 | Valores límite | 2/2 | aprobado | EV-004, EV-006 |
| CP-08 | Réplicas y pérdidas en O2 | RF-03 | Basada en riesgo (I6, I7) | 4/4 | aprobado | EV-004 |
| CP-09 | I1–I13 = oráculo manual | RF-04 | Oráculo manual | 7/7 | aprobado | EV-004, EV-005 |
| CP-10 | Divergencia I8 | RF-04 | Basada en riesgo (I8) | 2/2 | aprobado | EV-004 |
| CP-11 | Secuencias prohibidas del P2P | RF-10 | Transiciones de estado | 4/4 | aprobado | EV-004 |
| CP-12 | Conciliación orden–entrada–factura | RF-02 | Tabla de decisión | 1/1 | aprobado | EV-004 |
| CP-13 | OCEL válido y conteos conservados | RF-05 | Validación de formato | 3/3 | aprobado (parte automática); OC-PM pendiente | EV-004 |
| CP-14 | Ficha Excel | RF-06 | Revisión de salida | 2/2 | aprobado | EV-004, EV-005 |
| CP-15 | Selección t / Wilcoxon y valores de scipy | RF-07 | Oráculo (scipy) | 5/5 | aprobado | EV-004 |
| CP-16 | Reproducibilidad (dos corridas idénticas; clon limpio) | RF-09 | Reproducibilidad | 1/1 | aprobado | EV-004, EV-007 |
| CP-17 | Marcas de tiempo nulas, inválidas, granularidad; duplicados | RD-02, RF-10 | Valores límite / error | 6/6 | aprobado | EV-004 |
| CP-18 | Validación cruzada con conteos de control | RD-04 | Validación cruzada | 3/3 | aprobado con conteos sintéticos; bloqueado con datos reales | EV-004 |
| CP-19 | Barrido de privacidad y del nombre de la empresa | RD-03 | Privacidad | 2/2 | aprobado | EV-004 |
| CP-20 | Minimización de columnas | RD-05 | Privacidad | 2/2 | aprobado | EV-004 |
| CP-21 | Regresión DEF-02 y DEF-03: pago de factura fuera del periodo; hojas de servicios | RF-02, RF-10, RD-04 | Basada en riesgo / regresión | 2/2 | aprobado (v1.1; falló 1 vez durante la corrección de DEF-03) | EV-008 |
| CP-22 | Dataset didáctico reproducible, rotulado y procesable | DEC-12, RF-09 | Reproducibilidad | 2/2 | aprobado | EV-008 |

**Total v1.0:** 20 casos ejecutados, 20 aprobados (65 pruebas).
**Total v1.1:** 22 casos ejecutados, 22 aprobados (69 pruebas automáticas, 69 aprobadas) — EV-008.

---

## Detalle

### CP-01 · Script SQL replicable
- **Objetivo:** verificar que el script cubre el alcance y aplica minimización. **Requisito:** RF-08.
- **Precondiciones:** `src/extract/extraccion_p2p.sql` existe. **Datos:** el texto del script.
- **Pasos:** quitar comentarios; separar consultas; revisar tablas, filtros de BUKRS y fechas, y campos.
- **Resultado esperado:** 11 consultas (10 tablas + conteos); 3 sociedades y 2025 en cada consulta; ningún campo prohibido; sin credenciales.
- **Criterio de aprobación:** las 6 pruebas pasan. **Observado:** 6/6. **Estado:** aprobado.

### CP-02 · Privacidad de seudónimos
- **Objetivo:** verificar que ningún usuario o proveedor original sale de `data/raw`. **Requisito:** RF-01, RD-03.
- **Datos:** fixture con usuarios `USUARIO_A`… y proveedores `V100`….
- **Pasos:** seudonimizar; revisar el formato de los campos de usuario y proveedor; buscar los originales (de la tabla de equivalencias) en pseudo y en las salidas.
- **Esperado:** 100 % `USR-\d{4}` / `PROV-\d{4}`; 0 coincidencias. **Observado:** 0 coincidencias; todos con formato válido. **Estado:** aprobado.

### CP-03 · Consistencia de seudónimos
- **Objetivo:** mismo original → mismo seudónimo; equivalencias estables y fuera del repositorio. **Requisito:** RF-01.
- **Pasos:** comparar pares original–seudónimo en EKKO, CDHDR, RBKP y BSEG; volver a seudonimizar y comparar la tabla de equivalencias; intentar guardarla dentro del repositorio.
- **Esperado:** 1 seudónimo por original; tabla idéntica; error `ValueError` y ningún archivo creado. **Observado:** igual al esperado. **Estado:** aprobado.

### CP-04 · Integridad de O1
- **Objetivo:** 0 eventos sin objeto, 0 eventos duplicados, relaciones con ambos extremos, 6 tipos y 5 relaciones. **Requisito:** RF-02.
- **Observado:** 25 eventos, todos con objeto; 6 tipos; 5 tipos de relación. **Estado:** aprobado.

### CP-05 · Facturas con y sin orden
- **Datos:** factura 5100000001 (con orden), 5100000004 (sin orden) y 5100000003 (dos órdenes).
- **Esperado:** la factura sin orden está en O1 y no en O2; la de dos órdenes aparece 1 vez en O1 y en 2 casos de O2. **Observado:** igual. **Estado:** aprobado.

### CP-06 · Órdenes con y sin solicitud
- **Datos:** OC 4500000001 (con solicitud), 4500000002 (sin solicitud), SOL 1000002 (sin orden).
- **Esperado:** la solicitud encabeza el caso de la orden 4500000001 (2 filas en O2 por sus 2 posiciones); la solicitud sin orden está solo en O1. **Observado:** igual. **Estado:** aprobado.

### CP-07 · Valores límite del periodo
- **Datos:** OC del 31/12/2024 y del 01/01/2026 (fuera); SOL del 01/01/2025 y OC del 31/12/2025 (dentro).
- **Esperado:** solo entran los dos del periodo; los de fuera se excluyen con el motivo "Fuera del periodo 2025", sin contar en I6. **Observado:** igual. **Estado:** aprobado.

### CP-08 · Aplanamiento O2
- **Esperado (cálculo manual):** 30 filas, 23 eventos distintos; se pierden SOL 1000002, FAC 5100000004 y FAC 5100000007; la orden 4500000001 tiene 2 filas de creación y 2 de pago. **Observado:** igual. **Estado:** aprobado.

### CP-09 · Indicadores I1–I13
- **Esperado (cálculo manual):** O1: I1 = 6, I2 = 62, I3 = 27, I4 = 18, I5 = 20, I6 = 3,85 %, I7 = 0 %, I8 = 3,23 %, I9 = 96,43 %, I10 = 6, I11 = 100 %, I12 = 78,42 días. O2: I6 = 11,54 %, I7 = 23,33 %, I8 = 4,17 %, I9 = 85,71 %, I10 = 6, I11 = 100 %, I12 = 78,42 días.
- **Criterio:** conteos exactos; porcentajes y días con tolerancia de ±0,01. **Observado:** coincide en todos. **Estado:** aprobado.

### CP-10 · Divergencia I8
- **Esperado:** la regla de DEC-08 clasifica bien 4 pares de ejemplo; 31 pares en O1 y 24 en O2, con 1 incorrecto en cada uno (factura de la pos. 20 → entrada de la pos. 10). **Observado:** igual. **Estado:** aprobado.

### CP-11 · Transiciones prohibidas
- **Esperado:** 1 pago antes de factura (1500000003); 1 factura antes de la entrada (pos. 4500000002/10); 0 anulaciones sin entrada previa; las anomalías se reportan, no se excluyen. **Observado:** igual. **Estado:** aprobado.

### CP-12 · Conciliación orden–entrada–factura
- **Esperado:** 5 posiciones con conciliación de 3 vías, 1 factura sin entrada, 2 sin entrada ni factura. **Observado:** igual. **Estado:** aprobado.

### CP-13 · Exportación OCEL
- **Esperado:** 0 errores de validación en O1 (OCEL 1.0 y 2.0) y O2; al releer se conservan los conteos de eventos, objetos, E2O y O2O; el validador detecta un objeto inexistente y un tipo no declarado.
- **Observado:** igual. **Estado:** aprobado en su parte automática. **Pendiente (manual):** importar en OC-PM y capturar el OC-DFG.

### CP-14 · Ficha Excel
- **Esperado:** 13 filas, 7 columnas; "no aplica" en el valor O2 de I1–I5; los valores coinciden con `indicadores.json`; hojas desagregadas. **Observado:** igual. **Estado:** aprobado.

### CP-15 · Pruebas estadísticas
- **Esperado:** diferencias normales → t; no normales → Wilcoxon; n = 6.000 → Lilliefors; p-valor y estadístico iguales a los de scipy; con diferencias nulas, "no aplicable"; descriptivos correctos. **Observado:** igual. **Estado:** aprobado.

### CP-16 · Reproducibilidad
- **Esperado:** dos corridas producen O1, O2, indicadores y estadística con el mismo SHA-256, y las mismas hojas de la ficha; desde un clon limpio, `python run_all.py` termina con código 0.
- **Observado:** hashes idénticos; clon limpio verificado (EV-007). **Estado:** aprobado.

### CP-17 · Marcas de tiempo
- **Esperado:** se convierte "20250120 093000"; una fecha vacía o inválida queda nula; 0 nulos en O1 y O2; la factura sin marca se excluye con motivo y cuenta en I6; granularidad de día en solicitud y orden; 1 duplicado exacto; cuadre de EKBE: 8 = 7 + 1. **Observado:** igual. **Estado:** aprobado.

### CP-18 · Validación cruzada
- **Datos:** conteos de control **sintéticos** (`tests/fixtures/conteos_control_sintetico.md`).
- **Esperado:** 11 filas con diferencia no explicada 0 (facturas EC01: 3 = 2 + 1 excluida); un conteo alterado da diferencia 1; la plantilla real vacía no produce conteos. **Observado:** igual.
- **Estado:** aprobado con datos sintéticos. **Bloqueado** con datos reales hasta recibir los conteos de SAP.

### CP-19 · Barrido de privacidad
- **Esperado:** ninguna palabra de `docs/`, `src/`, `tests/`, `evidence/` ni de las salidas coincide con el hash del nombre de la empresa; ningún valor original aparece en las evidencias ni en las salidas. **Observado:** 0 coincidencias. **Estado:** aprobado.

### CP-20 · Minimización
- **Esperado:** `data/pseudo` solo tiene campos permitidos; una columna NETWR añadida a la entrada se elimina. **Observado:** igual. **Estado:** aprobado.

### CP-21 · Regresión de DEF-02 y DEF-03
- **Objetivo:** confirmar que el pago en 2025 de una factura anterior al periodo sigue en O1 y que las hojas de servicios se cuentan aparte y valen como recepción. **Requisito:** RF-02, RF-10, RD-04.
- **Datos:** copia de los datos sintéticos, más el pago 1500000009 (solo su propia partida) y la hoja de servicios 5000000009 de la posición 4500000008/20.
- **Esperado:** el evento `EV-PAG-PE01-2025-1500000009` está en O1 y no en O2; la posición 4500000008/20 queda en conciliación de 3 vías; la validación cruzada da 0 con 2 entradas, 1 hoja y 2 pagos.
- **Observado:** primera ejecución **fallida**: hojas O1 = 3 frente a SAP = 1, porque también se reclasificaban la posición y la orden. Es un error del sistema en la corrección de DEF-03; se corrigió y la segunda ejecución salió **aprobada**. **Versión:** v1.1.

### CP-22 · Dataset didáctico
- **Objetivo:** el generador (DEC-12) es reproducible, rotula todo como SINTÉTICO y el pipeline lo procesa con 0 errores de OCEL y validación cruzada en 0.
- **Esperado / observado:** dos generaciones con la semilla 7 producen los mismos SHA-256; 10 archivos `*_SINTETICO.csv`; LEEME con "DATOS INVENTADOS"; I7 de O1 = 0. **Estado:** aprobado.

## Distinción de fallos

Durante el desarrollo hubo estas incidencias:
- **Error del sistema:** DEF-01 (`docs/defectos.md`), corregido antes de v1.0. DEF-02 y DEF-03, detectados en v1.0 por la validación cruzada sobre el dataset didáctico y corregidos en v1.1 (además, el fallo de CP-21 en la corrección de DEF-03).
- **Limitación del ambiente:** la creación de los archivos de prueba con un *heredoc* de bash falló por el intérprete de la consola. No es un defecto del artefacto: los archivos se crearon de otra forma y no hubo pruebas afectadas.
- **Error de documentación:** una línea en blanco cortaba la tabla de `docs/decisiones.md`. Se corrigió en el momento y no afecta al artefacto.
