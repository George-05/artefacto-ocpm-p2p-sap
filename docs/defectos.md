# Registro de defectos

Estados: abierto → asignado → corregido → verificado → cerrado. Severidad: crítica / alta / media / baja.

| ID | Requisito | Severidad | Prioridad | Estado | Versión detectada | Versión corregida |
|---|---|---|---|---|---|---|
| DEF-01 | RD-02 | baja | media | cerrado | pre-v1.0 | v1.0 |
| DEF-02 | RF-02, RD-04 (I6) | alta | alta | cerrado | v1.0 | v1.1 |
| DEF-03 | RF-10, RD-04 | media | alta | cerrado | v1.0 | v1.1 |

## DEF-01 · Interpretación de fechas vacías o inválidas con un formato adivinado

- **Requisito:** RD-02 (marcas de tiempo válidas). **Componente:** `src/quality/inventario.py` (`parsear_fecha`), usado por todo el pipeline.
- **Cómo se detectó:** primera corrida del pipeline sobre los datos sintéticos (2026-10-25): pandas emitió el aviso `Parsing dates in %Y%m%d format when dayfirst=True was specified`.
- **Pasos para reproducir:** convertir `pd.Series(["20250120", ""])` o una fecha inválida como `"20251399"` con la versión anterior de `parsear_fecha`.
- **Esperado:** las fechas vacías o inválidas quedan nulas y se excluyen con motivo (RF-10).
- **Observado:** (1) las cadenas vacías se contaban como valores, de modo que ningún formato alcanzaba el 90 % de aciertos; (2) entonces se usaba una interpretación libre con `dayfirst=True`, que podía asignar una fecha a un valor ambiguo en lugar de dejarlo nulo.
- **Causa raíz:** la función heredaba la heurística del inventario (Paso 0), pensada para mostrar rangos, no para validar.
- **Corrección:** las cadenas vacías se tratan como nulas; se elige el formato SAP que interpreta más valores, y lo que no encaja queda nulo. Se elimina la interpretación libre.
- **Evidencia:** EV-004 (CP-17 `test_conversion_de_fecha_y_hora` y `test_evento_sin_marca_excluido_con_motivo`).
- **Regresión:** se volvieron a ejecutar CP-17 y la suite completa: 65/65 aprobadas, sin avisos.
- **Reaperturas:** 0.

## DEF-02 · Se pierden los pagos de 2025 de facturas contabilizadas fuera del periodo

- **Requisito:** RF-02 (O1 completo), RD-04 (validación cruzada). Afecta a I6 de O1 y, por tanto, a HE1. **Componente:** `src/ocel/construir.py` (`pagos`).
- **Cómo se detectó:** validación cruzada (CP-18) sobre el dataset didáctico de 1.432 órdenes: O1 tenía menos pagos que el conteo de control (PE01 637 frente a 612; CL01 358 frente a 344; EC01 161 frente a 157).
- **Pasos para reproducir:** un documento de pago de 2025 cuya partida de acreedor compensada pertenece a una factura FI anterior a 2025 (fuera de la extracción): en BSEG solo queda la partida del propio pago.
- **Esperado:** el evento "Pagar factura" está en O1 (DEC-05: los eventos de 2025 sobre documentos anteriores se conservan).
- **Observado:** el pago se descartaba, porque solo se agrupaban las partidas compensadas distintas del propio pago.
- **Causa raíz:** la regla excluía la partida del propio documento de pago antes de agrupar.
- **Corrección:** se agrupan todas las partidas de acreedor compensadas (incluida la propia) y solo las compensadas se usan para relacionar el pago con facturas.
- **Regresión:** CP-21 `test_pago_de_factura_fuera_del_periodo_se_conserva`; CP-18 y la suite completa, 69/69; validación cruzada del dataset didáctico en 0.

## DEF-03 · Las hojas de entrada de servicios se cuentan como entradas de mercancía y no valen como recepción

- **Requisito:** RF-10 (controles), RD-04 (validación cruzada). **Componentes:** `src/quality/conciliacion.py`, `src/quality/controles.py`.
- **Cómo se detectó:** en el dataset didáctico, O1 tenía más "Entradas de mercancía" que el conteo de control (PE01 1.069 frente a 927), y había 483 posiciones con "Factura sin entrada", casi todas de servicios.
- **Esperado:** las hojas de servicios (EKBE VGABE = 9) se cuentan aparte, como hace la consulta 11 del script SQL, y cuentan como recepción en la conciliación de 3 vías y en "factura antes de la entrada".
- **Causa raíz:** el objeto "entrada" agrupa mercancía y servicios, y los controles solo miraban la actividad "Registrar entrada de mercancía".
- **Corrección:** la conciliación separa las hojas de servicios; los controles aceptan ambas recepciones. En la primera versión de la corrección, CP-21 detectó que también se reclasificaban la posición y la orden relacionadas; se limitó a los objetos de tipo entrada y se repitió la prueba.
- **Regresión:** CP-21 `test_hoja_de_servicios_cuenta_aparte_y_como_recepcion`; suite 69/69; validación cruzada del dataset didáctico en 0.

## Defectos pendientes aceptados

Ninguno.
