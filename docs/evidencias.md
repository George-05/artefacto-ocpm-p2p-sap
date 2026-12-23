# Registro de evidencias

| ID | Archivo | Fecha | Versión | Paso | Requisito / caso | Descripción |
|---|---|---|---|---|---|---|
| EV-001 | `evidence/EV-001_inventario.md` | 2026-10-25 | pre-v1.0 | 0 | RD-01 | Inventario de `data/raw/`: 0 de 10 tablas presentes |
| EV-002 | `evidence/EV-002_CP01_script_sql.txt` | 2026-10-25 | pre-v1.0 | 2 | RF-08 / CP-01 | Prueba estática del script SQL replicable: 6/6 aprobadas |
| EV-003 | `evidence/EV-003_arquitectura.png` | 2026-10-25 | pre-v1.0 | 2 | RF-08, RF-09 | Diagrama de arquitectura del pipeline (fuente editable: `docs/diagramas/arquitectura.mmd`) |
| EV-004 | `evidence/EV-004_ejecucion_casos_prueba.txt` | 2026-10-25 | v1.0 | 5 | CP-01 a CP-20 | Ejecución de las 65 pruebas automáticas: 65 aprobadas (datos sintéticos) |
| EV-005 | `evidence/EV-005_ficha_indicadores_SINTETICO.xlsx` | 2026-10-25 | v1.0 | 4 | RF-04, RF-06 / CP-09, CP-14 | Ficha de indicadores generada con **datos sintéticos de prueba** (no son resultados de la tesis) |
| EV-006 | `evidence/EV-006_exclusiones_SINTETICO.md` | 2026-10-25 | v1.0 | 3 | RF-10 / CP-07, CP-17 | Registro de exclusiones con **datos sintéticos de prueba** |
| EV-007 | `evidence/EV-007_clon_limpio.txt` | 2026-10-25 | v1.0 | 6 | RF-09 / CP-16 | Ejecución desde un clon limpio: código 0, 65/65 pruebas |
| EV-008 | `evidence/EV-008_regresion_v1_1.txt` | 2026-10-25 | v1.1 | 5 | DEF-02, DEF-03 / CP-01 a CP-22 | Regresión tras la corrección: 69/69 pruebas aprobadas |
| EV-009 | `evidence/EV-009_OCDFG_O1_completo_SINTETICO_DIDACTICO.svg` / `.png` | 2026-10-25 | v1.1 | 4 | RF-05 / CP-13 (parte manual) | OC-DFG de O1 en OC-PM (100 % actividades y caminos). **Datos sintéticos didácticos (DEC-12)**: demuestra que OC-PM importa el OCEL; no es resultado de la tesis |
| EV-010 | `evidence/EV-010_OCDFG_O1_simplificado_SINTETICO_DIDACTICO.svg` / `.png` | 2026-10-25 | v1.1 | 4 | RF-05 / CP-13 (parte manual) | OC-DFG de O1 en OC-PM filtrado (100 % actividades, 40 % caminos). **Datos sintéticos didácticos** |
| EV-011 | `evidence/EV-011_DFG_O2_completo_SINTETICO_DIDACTICO.svg` / `.png` | 2026-10-25 | v1.1 | 4 | RF-03 / OE1, OE2 | DFG de O2 (aplanado, caso = orden) en OC-PM, 100 % actividades y caminos. **Datos sintéticos didácticos** |
| EV-012 | `evidence/EV-012_DFG_O2_simplificado_SINTETICO_DIDACTICO.svg` / `.png` | 2026-10-25 | v1.1 | 4 | RF-03 / OE1, OE2 | DFG de O2 filtrado (100 % actividades, 40 % caminos). **Datos sintéticos didácticos** |
| EV-013 | `evidence/EV-013_comparacion_O1_O2_SINTETICO_DIDACTICO.png` | 2026-10-25 | v1.1 | 4 | OE1, OE2 / I6, I7, I9, I10, I13 | Lámina comparativa O1 frente a O2 con las cifras de OC-PM y de los indicadores. **Datos sintéticos didácticos**: material de explicación, no resultado de la tesis |
