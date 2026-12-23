# Matriz de trazabilidad

- Versión: 2.0 (Paso 5) · Fecha: 2026-10-25 · Versión del artefacto: v1.0
- Estados: **planificado** · **en prueba** · **aprobado** · **fallido** · **bloqueado**
- Los resultados son con **datos de prueba sintéticos** (DEC-04). Cuando lleguen los datos reales se
  vuelve a ejecutar todo y se actualiza esta matriz.

## Matriz

| ID requisito | Especificación | OE / indicador | Componente | Caso de prueba | Resultado | Evidencia | Estado |
|---|---|---|---|---|---|---|---|
| RF-01 | Seudonimizar usuarios y proveedores antes de procesar | RD-03 (privacidad) | `src/pseudo/` | CP-02, CP-03 | 5/5 pruebas aprobadas | EV-004 | aprobado |
| RF-02 | Construir O1 con tipos de objeto, E2O y O2O | OE1 · I1–I5, I6–I9 | `src/ocel/construir.py` | CP-04, CP-05, CP-06, CP-12 | 11/11 aprobadas | EV-004 | aprobado |
| RF-03 | Construir O2 con EBELN como caso | OE1, OE2 · I6–I13 | `src/flatten/` | CP-05, CP-06, CP-08 | 10/10 aprobadas | EV-004 | aprobado |
| RF-04 | Calcular I1–I13 según la Tabla 3 | OE1, OE2 · I1–I13 | `src/metrics/` | CP-09, CP-10 | 9/9 aprobadas | EV-004, EV-005 | aprobado |
| RF-05 | Exportar O1 importable por OC-PM | OE1 · I1–I5 | `src/ocel/exportar.py` | CP-13 | 3/3 automáticas; importación en OC-PM pendiente | EV-004 | en prueba |
| RF-06 | Ficha de indicadores en Excel | OE1, OE2 · I1–I13 | `src/metrics/ficha.py` | CP-14 | 2/2 aprobadas | EV-004, EV-005 | aprobado |
| RF-07 | Pruebas estadísticas de HE2 | OE2 · I12, I13 | `src/stats/` | CP-15 | 5/5 aprobadas | EV-004 | aprobado |
| RF-08 | Script SQL de extracción replicable | RD-01 | `src/extract/` | CP-01 | 6/6 aprobadas | EV-002, EV-004 | aprobado |
| RF-09 | Ejecución con un solo comando, reproducible | Todos | `run_all.py` | CP-16 | hashes idénticos; clon limpio con código 0 | EV-004, EV-007 | aprobado |
| RF-10 | Controles de calidad y exclusiones | OE1 · I6, I7 | `src/quality/` | CP-07, CP-11, CP-17 | 12/12 aprobadas | EV-004, EV-006 | aprobado |
| RD-01 | 3 sociedades y periodo 2025 | OE1 · I6 | `src/quality/` | CP-07, CP-18 | Límites aprobados con datos sintéticos; criterios 1 y 2 requieren datos reales (`data/raw/` vacío) | EV-001, EV-004 | bloqueado |
| RD-02 | Marcas de tiempo válidas; granularidad documentada | OE2 · I12, I13 | `src/quality/`, `docs/mapeo.md` | CP-17 | 6/6 aprobadas (tras corregir DEF-01) | EV-004 | aprobado |
| RD-03 | Sin datos personales en las salidas | Ética y privacidad | `src/pseudo/`, `tests/` | CP-02, CP-19 | 4/4 aprobadas | EV-004 | aprobado |
| RD-04 | Conciliación con conteos de control de SAP | OE1 · I6 | `src/quality/conciliacion.py` | CP-18 | Mecanismo aprobado con conteos sintéticos; faltan los conteos reales | EV-004 | bloqueado |
| RD-05 | Minimización de datos | Ética y privacidad | `src/pseudo/` | CP-20 | 2/2 aprobadas | EV-004 | aprobado |

CP-21 (regresión de DEF-02 y DEF-03) cubre además RF-02, RF-10 y RD-04, y CP-22 cubre DEC-12 y RF-09 (EV-008).

## Métricas de verificación (v1.1)

| Métrica | Fórmula | Valor |
|---|---|---|
| Cobertura de requisitos | requisitos con al menos un caso ejecutado / requisitos aplicables × 100 | 15 / 15 = **100 %** |
| Requisitos aceptados | requisitos en estado aprobado / requisitos aplicables × 100 | 12 / 15 = **80 %** |
| Tasa de aprobación de casos (v1.1) | casos aprobados / casos ejecutados × 100 | 22 / 22 = **100 %** (69 / 69 pruebas) |
| Ejecuciones fallidas durante la corrección | — | 1 (CP-21, durante la corrección de DEF-03; luego aprobado) |
| Defectos abiertos por severidad | — | crítica 0 · alta 0 · media 0 · baja 0 |
| Defectos reabiertos | — | 0 |
| Defectos cerrados | — | 3 (DEF-01 baja · DEF-02 alta · DEF-03 media) |

## Brechas

- **RD-01 y RD-04:** bloqueados hasta recibir las exportaciones de SAP y los conteos de control.
- **RF-05:** falta importar O1 en OC-PM y capturar el OC-DFG (paso manual del tesista).
- **Todos:** los resultados son con datos sintéticos. Hay que repetir la corrida con los datos
  reales antes de redactar los resultados del Capítulo IV.
