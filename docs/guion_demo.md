# Guion de la demostración (EP2)

Duración estimada: 12–15 minutos. Antes de empezar, ten abiertos la terminal en la carpeta del
proyecto, el navegador en https://ocpm.info y Excel.

## 1. Contexto (1 min)
- Objetivo: comparar el registro centrado en objetos (O1) con el aplanado (O2) para el P2P.
- Mostrar el diagrama de arquitectura: `evidence/EV-003_arquitectura.png`.

## 2. Extracción y privacidad (2 min)
- Abrir `src/extract/extraccion_p2p.sql`: 10 tablas, filtros de sociedad y 2025, sin montos ni textos.
- Explicar la seudonimización: `USR-xxxx` / `PROV-xxxx`; la tabla de equivalencias está fuera del repositorio.

## 3. Ejecución con un solo comando (2 min)
```
.venv\Scripts\python run_all.py
```
- Señalar en la salida: inventario → pipeline → 65 pruebas aprobadas.
- Abrir `data/output/`: `O1.jsonocel`, `O1_ocel2.json`, `O2_aplanado.csv`, `ficha_indicadores.xlsx`.

## 4. O1 en OC-PM (3 min) — paso manual
- Cargar `data/output/O1.jsonocel` en OC-PM → OC-DFG por tipo de objeto (I4, I5).
- Cargar `data/output/O2.jsonocel` → DFG aplanado. Comparar con O1: actividades repetidas y arcos de más.
- Usar las capturas guardadas como evidencias (EV-0xx con fecha).

## 5. Ficha de indicadores (2 min)
- Hoja "Ficha": valores de O1 y O2 y diferencia; I6–I9 para HE1.
- Hojas "I6-I9 por actividad" y "I6-I9 por sociedad".
- Hoja "Pruebas HE2": normalidad, prueba aplicada, p-valor y decisión.

## 6. Pruebas, defectos y regresión (3 min)
- `docs/casos_prueba.md`: técnicas (partición, valores límite, tabla de decisión, transiciones, privacidad).
- `docs/defectos.md`: DEF-01 → causa raíz → corrección → regresión 65/65.
- `docs/trazabilidad.md`: cobertura de requisitos, tasa de aprobación y brechas (RD-01 y RD-04 con datos reales).

## 7. Cierre (1 min)
- Contraste de HE1 y HE2 según los criterios de la sección 3.10 (con los resultados reales).
- Limitaciones: truncamiento de fin de año, granularidad de día en solicitud y orden, OCEL 1.0 sin O2O.

> Si la demostración se hace antes de tener los datos reales, debe decirse explícitamente que
> los valores mostrados vienen de datos de prueba sintéticos (EV-005).
