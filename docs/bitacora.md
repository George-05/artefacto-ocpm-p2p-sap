# Bitácora del artefacto

## 2026-10-25 — Paso 0: preparación e inventario

- Repositorio git inicializado, con la estructura de carpetas definida para el artefacto.
- `.gitignore`: excluye `data/raw/`, `data/pseudo/`, `data/output/`, tablas de equivalencias y el material heredado (XES modificado y scripts `.js`). Ver DEC-01.
- Entorno virtual `.venv` con Python 3.12.10; dependencias fijadas en `requirements.txt`.
- Comando único: `python run_all.py` (inventario + pruebas).
- `src/quality/inventario.py` probado con un archivo ficticio de 3 filas fuera del repositorio: detecta la tabla, las sociedades, los rangos de fechas y las filas fuera de 2025.
- Inventario real: `data/raw/` vacío, 0 de 10 tablas (EV-001).
- **Parada del Paso 0**: a la espera de las exportaciones de SAP.

## 2026-10-25 — Paso 2 (parcial): script SQL replicable

- `src/extract/extraccion_p2p.sql`: 10 consultas (una por tabla) más los conteos de control, para SQL de HANA. Usa marcadores `<ESQUEMA>`, `<MANDANTE>`, `<SOC_PE>`, `<SOC_CL>` y `<SOC_EC>`; no incluye montos, textos libres ni VALUE_NEW/VALUE_OLD.
- CP-01 automatizado (`tests/test_CP01_script_sql.py`): 6/6 aprobadas (EV-002).
- Pendiente del Paso 2: diagrama de arquitectura y `docs/ambiente.md` (completados más abajo).
- Nuevas decisiones propuestas: DEC-05 (filtro por fecha propia del evento), DEC-06 (formato OCEL), DEC-07 (prueba de normalidad).

## 2026-10-25 — Paso 1: requisitos y trazabilidad

- `docs/requisitos.md`: 10 RF y 5 RD, cada uno con criterio de aceptación verificable; 11 críticos.
- `docs/trazabilidad.md`: 15 requisitos, 20 casos de prueba planificados (CP-01 a CP-20). Cobertura planificada: 100 %. Probados: 1 de 15.
- `docs/conteos_control.md`: plantilla a la espera de los conteos de SAP.
- **Parada del Paso 1**: a la espera de la revisión del tesista.

## 2026-10-25 — Revisión del Paso 1

- El tesista aprobó los requisitos (RF-01 a RF-10, RD-01 a RD-05) y las decisiones DEC-03 a DEC-07.

## 2026-10-25 — Paso 2: diagrama de arquitectura y ambiente

- Commit `143ec01` con los Pasos 0 y 1 y el script SQL.
- Diagrama de arquitectura en Mermaid (`docs/diagramas/arquitectura.mmd`), exportado a PNG con mermaid-cli 11.4.2 (EV-003). Se usa la disposición vertical para que quepa en una página.
- `docs/ambiente.md`: sistema operativo, hardware, Python, dependencias, herramientas externas, configuración y pasos de reproducción.
- Pendiente del tesista: conteos de control de SAP (`docs/conteos_control.md`) y exportaciones en `data/raw/`.

## 2026-10-25 — Pasos 3 a 6 (v1.0)

- El tesista pidió continuar con todo. El mapeo (`docs/mapeo.md`) y las decisiones DEC-08 a DEC-11 quedan **implementados como propuesta** y requieren su confirmación (punto de parada del Paso 3). Si cambian, se ajusta el código y se repiten las pruebas.
- Implementado: seudonimización y minimización, O1 (OCEL 1.0 y 2.0), O2 aplanado, controles de calidad, validación cruzada, indicadores I1–I13 desagregados, pruebas de HE2 y ficha Excel.
- Datos de prueba sintéticos (`tests/fixtures/`) con oráculo manual; 20 casos y 65 pruebas, todas aprobadas (EV-004).
- DEF-01 detectado en la primera corrida y corregido; regresión 65/65.
- Clon limpio: `run_all.py` termina con código 0 (EV-007).
- Commit `070d1ac`; etiqueta **v1.0**.
- Pendientes del tesista: exportaciones de SAP en `data/raw/`, conteos de control, ruta de la tabla de equivalencias, importación en OC-PM y confirmación del mapeo y de DEC-08 a DEC-11.

## 2026-10-25 — Confirmación del Paso 3

- El tesista confirmó el mapeo (`docs/mapeo.md`) y las decisiones DEC-08 a DEC-11 tal como están. No cambia el código: la versión sigue siendo v1.0.
- Sigue pendiente: exportaciones de SAP, conteos de control, ruta propia de la tabla de equivalencias (si no, se usa la de DEC-11) e importación en OC-PM.

## 2026-10-25 — Dataset didáctico y v1.1

- A pedido del tesista, con fines didácticos, se agrega el generador de un dataset **sintético** de las 10 tablas (DEC-12, `docs/dataset_didactico.md`). Las salidas van a `data/output_didactico/`, rotuladas como sintéticas.
- No se modificó ni reutilizó el XES "realista": el dataset se genera desde cero y se declara inventado.
- La validación cruzada sobre 1.432 órdenes simuladas detectó DEF-02 (alta) y DEF-03 (media). Se corrigieron; CP-21 falló una vez durante la corrección de DEF-03 y luego pasó. Regresión 69/69 (EV-008).
- Etiqueta **v1.1**.

## 2026-10-25 — OC-PM con el dataset didáctico

- El tesista cargó `data/output_didactico/O1.jsonocel` en OC-PM (https://www.ocpm.info, carga OCEL). El navegador no permite que la página lea archivos locales por sí sola.
- OC-PM muestra 8.981 eventos, 9.782 objetos únicos y 21.997 relaciones evento–objeto; esta última cifra coincide con I2 calculado por el artefacto.
- Se exportó el OC-DFG como SVG desde OC-PM y se convirtió a PNG con un rótulo de datos sintéticos (EV-009 completo, EV-010 filtrado).
- Pendiente: cargar `O2.jsonocel` para la comparación visual. Con datos reales, repetir y registrar como evidencia de RF-05.

## 2026-10-25 — OC-PM: O2 y comparación (dataset didáctico)

- El tesista cargó `O2.jsonocel` en el navegador integrado. OC-PM muestra 15.028 eventos y 1.449 casos, igual que `O2_aplanado.csv` (15.028 filas; 8.717 eventos distintos → I7 = 41,99 %).
- Se exportaron los DFG de O2 (EV-011 completo y EV-012 filtrado) con la ventana a 1600×1000, el mismo tamaño usado para O1. La primera exportación, con el panel angosto, salió reducida y se descartó.
- Lámina comparativa O1 frente a O2 (EV-013).
