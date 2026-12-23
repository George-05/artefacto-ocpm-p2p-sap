# Requisitos del artefacto (Paso 1 · PM2 Planificación · tesis 4.2)

- Versión del documento: 1.0 (borrador para revisión del tesista)
- Fecha: 2026-10-25
- Artefacto: solución de minería de procesos centrada en objetos para el P2P (SAP S/4HANA)
- Criticidad: **C** = crítico (afecta OE1/OE2, I6–I9 o la privacidad) · **M** = medio · **B** = bajo

Cada requisito tiene una especificación y un **criterio de aceptación verificable**: una condición
que una prueba (CP-xx) puede declarar cumplida o no sin interpretación.

---

## Requisitos funcionales (RF)

### RF-01 · Seudonimizar usuarios y proveedores antes de procesar · C
**Especificación.** Antes de cualquier otro procesamiento, el componente `src/pseudo/` reemplaza
los campos de usuario (ERNAM, USNAM, USERNAME) por `USR-xxxx` y el proveedor (LIFNR) por
`PROV-xxxx`, con una asignación determinística (el mismo valor original recibe siempre el mismo
seudónimo en todas las tablas). La tabla de equivalencias se guarda fuera del repositorio.
**Criterio de aceptación.**
1. En `data/pseudo/`, el 100 % de los valores no vacíos de los campos de usuario cumple `^USR-\d{4}$`
   y el de LIFNR cumple `^PROV-\d{4}$`.
2. Ningún valor original de esos campos aparece en `data/pseudo/` ni en `data/output/`.
3. Un mismo valor original presente en dos tablas recibe el mismo seudónimo (0 conflictos).
4. La tabla de equivalencias no está dentro del repositorio (`git ls-files` no la lista).

### RF-02 · Construir O1 (registro centrado en objetos) · C
**Especificación.** El componente `src/ocel/` construye O1 con los tipos de objeto del P2P
(solicitud de pedido, orden de compra, posición de orden, entrada de mercancía, factura, pago),
los eventos definidos en `docs/mapeo.md`, las relaciones evento–objeto (E2O) y las relaciones
objeto–objeto (O2O) solicitud–posición, orden–posición, posición–entrada, posición–factura y
factura–pago.
**Criterio de aceptación.**
1. Cada evento de O1 tiene al menos una relación E2O (0 eventos sin objeto).
2. Cada evento de O1 corresponde a un único registro de origen en las tablas SAP según el mapeo
   (0 eventos duplicados: I7 de O1 = 0 %).
3. Cada relación O2O de O1 tiene ambos extremos presentes como objetos.
4. Los cinco tipos de relación O2O listados existen en O1 cuando existen en las tablas de origen.

### RF-03 · Construir O2 (registro aplanado, caso = orden de compra) · C
**Especificación.** El componente `src/flatten/` aplana los mismos eventos con EBELN como
identificador de caso. Un evento vinculado a *n* órdenes se replica *n* veces; un evento sin
orden vinculada queda fuera de O2. El algoritmo se documenta en `docs/mapeo.md`.
**Criterio de aceptación.**
1. Cada evento de O2 tiene exactamente un identificador de caso (EBELN) no vacío.
2. Con los datos de prueba, el número de réplicas y de eventos perdidos coincide con el
   calculado a mano (resultado esperado del caso de prueba).
3. O1 y O2 se construyen a partir del mismo conjunto de eventos seudonimizados.

### RF-04 · Calcular los indicadores I1–I13 · C
**Especificación.** El componente `src/metrics/` calcula I1–I5 para O1 e I6–I13 para O1 y O2,
con las fórmulas exactas de la Tabla 3 de la tesis. I6–I9 se desagregan
por actividad y por sociedad.
**Criterio de aceptación.**
1. Con los datos de prueba, cada indicador coincide con el valor calculado a mano (tolerancia 0
   para conteos y 0,01 para porcentajes y días).
2. La salida contiene I6–I9 por actividad y por sociedad, además del total.
3. Los nombres y las fórmulas que se muestran coinciden con la Tabla 3.

### RF-05 · Exportar O1 en un formato importable por OC-PM · C
**Especificación.** O1 se exporta en formato OCEL a `data/output/`. Se genera la versión que
importa OC-PM (OCEL 1.0 JSON, `.jsonocel`) y, si hace falta conservar las relaciones O2O que
OCEL 1.0 no representa, también OCEL 2.0 (ver DEC-06).
**Criterio de aceptación.**
1. El archivo se valida contra el esquema del formato (0 errores).
2. Al releerlo, el número de eventos, objetos y relaciones E2O es igual al de O1 en memoria.
3. OC-PM importa el archivo y muestra el OC-DFG (evidencia: captura con ID y fecha; paso manual).

### RF-06 · Generar la ficha de registro de indicadores en Excel · M
**Especificación.** Se genera `data/output/ficha_indicadores.xlsx` con una fila por indicador y
las columnas: ID, indicador, dimensión, fórmula, valor O1, valor O2, diferencia (O1 − O2).
**Criterio de aceptación.**
1. La ficha tiene 13 filas (I1–I13) y las 7 columnas indicadas.
2. Los valores coinciden con la salida de `src/metrics/`.
3. En I1–I5 el valor de O2 figura como "no aplica" (indicadores solo de O1).

### RF-07 · Ejecutar las pruebas estadísticas de HE2 · C
**Especificación.** El componente `src/stats/` compara los tiempos por orden de compra de O1 y O2
(muestras correlacionadas): calcula media, mediana, moda, rango, desviación estándar y varianza;
aplica una prueba de normalidad a las diferencias pareadas; si se cumple, aplica la prueba t
para muestras correlacionadas; si no, la prueba de Wilcoxon; α = 0,05.
**Criterio de aceptación.**
1. Con una muestra de prueba normal, el componente elige la prueba t; con una no normal, Wilcoxon.
2. El estadístico y el p-valor coinciden con los de `scipy.stats` para los mismos datos.
3. La salida registra: n, prueba de normalidad y su p-valor, prueba aplicada, estadístico,
   p-valor y decisión (rechaza o no H0).

### RF-08 · Script SQL de extracción replicable · M
**Especificación.** `src/extract/extraccion_p2p.sql` extrae las 10 tablas para S/4HANA con filtro
de sociedad (BUKRS) y periodo 2025, solo con los campos necesarios, comentado por bloque y con
un encabezado que lo declara replicable. Incluye las consultas de conteos de control.
**Criterio de aceptación.**
1. El script contiene una consulta por tabla (10) y una de conteos de control.
2. Cada consulta filtra por las tres sociedades (directamente o por su documento) y por 2025.
3. No selecciona montos, textos libres, datos de contacto ni VALUE_NEW/VALUE_OLD.

### RF-09 · Ejecución reproducible con un solo comando · M
**Especificación.** `python run_all.py` ejecuta el pipeline completo y las pruebas.
**Criterio de aceptación.**
1. Desde un clon limpio, con `requirements.txt` instalado y los datos en `data/raw/`, el comando
   termina con código 0.
2. Dos ejecuciones sobre los mismos datos producen O1, O2 y la ficha con el mismo contenido
   (hash SHA-256 idéntico).

### RF-10 · Controles de calidad y registro de exclusiones · C
**Especificación.** El componente `src/quality/` detecta marcas de tiempo nulas, fuera de 2025 o
con granularidad mixta, eventos sin objeto, relaciones E2O faltantes, duplicados exactos y
secuencias imposibles en el P2P (por ejemplo, pago antes de factura). Todo registro excluido se
anota en `docs/exclusiones.md` con su motivo.
**Criterio de aceptación.**
1. Con los datos de prueba, cada tipo de anomalía sembrada se detecta (0 falsos negativos).
2. Registros de entrada = registros usados + registros excluidos (cuadre exacto por tabla).
3. Cada exclusión tiene un motivo de una lista cerrada.

---

## Requisitos de datos (RD)

### RD-01 · Cobertura del alcance · C
**Especificación.** Los datos cubren las 3 sociedades (Perú, Chile y Ecuador) y el periodo del
01/01/2025 al 31/12/2025.
**Criterio de aceptación.**
1. Las 10 tablas están presentes en `data/raw/` (inventario EV-001).
2. Se observan exactamente 3 valores de BUKRS, que corresponden al alcance.
3. Con los valores límite (31/12/2024, 01/01/2025, 31/12/2025 y 01/01/2026), solo entran los dos
   del periodo.

### RD-02 · Marcas de tiempo válidas, ordenables y con granularidad documentada · C
**Especificación.** Todo evento tiene una marca de tiempo válida. Se documenta qué eventos tienen
precisión de segundo (fecha + hora: EKBE, RBKP, BKPF, CDHDR) y cuáles solo de día (EBAN, EKKO,
EKPO), y cómo se ordenan los empates.
**Criterio de aceptación.**
1. 0 eventos con marca de tiempo nula o no interpretable en O1 y O2 (los que haya se excluyen
   con motivo, según RF-10).
2. `docs/mapeo.md` indica la granularidad de cada actividad y la regla de desempate.

### RD-03 · Ningún dato personal identificable en las salidas · C
**Especificación.** O1, O2, la ficha, los resultados estadísticos y las evidencias no contienen
usuarios, proveedores, nombres, documentos de identidad, direcciones ni el nombre de la empresa.
**Criterio de aceptación.**
1. Un barrido automático de `data/output/` y `evidence/` no encuentra valores originales de los
   campos personales ni el nombre de la empresa (0 coincidencias).
2. Las columnas de esas salidas pertenecen a la lista de campos permitidos de `docs/mapeo.md`.

### RD-04 · Conciliación con los conteos de control de SAP · C
**Especificación.** Los conteos de documentos por objeto y sociedad de O1 se comparan con los
conteos obtenidos directamente en SAP (`docs/conteos_control.md`).
**Criterio de aceptación.**
1. Para cada objeto y sociedad, conteo de O1 = conteo de SAP − exclusiones documentadas
   (diferencia no explicada = 0).

### RD-05 · Minimización de datos · M
**Especificación.** `data/pseudo/` conserva solo los campos que necesitan I1–I13 y la
trazabilidad; no conserva montos ni textos libres.
**Criterio de aceptación.**
1. Las columnas de `data/pseudo/` son un subconjunto de la lista de campos permitidos.
2. No existen columnas de monto (NETWR, WRBTR, DMBTR…) ni de texto libre.

---

## Resumen

| Tipo | Cantidad | Críticos |
|---|---|---|
| Funcionales (RF) | 10 | 7 (RF-01, 02, 03, 04, 05, 07, 10) |
| De datos (RD) | 5 | 4 (RD-01, 02, 03, 04) |
| **Total** | **15** | **11** |
