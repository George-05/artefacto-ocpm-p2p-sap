# Insumos para el informe de verificación (Capítulo IV)

- Artefacto: solución de minería de procesos centrada en objetos para el P2P (SAP S/4HANA)
- Versión: **v1.1** (v1.0 + corrección de DEF-02 y DEF-03) · Fecha: 2026-10-25
- **Advertencia:** toda la verificación se ejecutó con **datos de prueba sintéticos** (DEC-04).
  Todavía no hay exportaciones reales de SAP, así que este documento verifica el artefacto, no
  presenta resultados del proceso de la empresa. HE1 y HE2 se contrastan cuando se ejecute con los
  datos reales.

---

## 1. Objetivo, alcance y versión

- **Objetivo de la verificación:** comprobar que el artefacto construye O1 y O2 a partir de las
  10 tablas del P2P y calcula I1–I13 y las pruebas de HE2 según la Tabla 3 y la sección 3.10 de la
  tesis, respetando la privacidad.
- **Alcance del artefacto:** 3 sociedades, periodo 01/01/2025–31/12/2025, tablas EBAN, EKKO, EKPO,
  EKBE, RBKP, RSEG, BKPF, BSEG, CDHDR y CDPOS.
- **Versiones:** v1.0 (etiqueta git). Historial: `143ec01` (Pasos 0–1), `2ce80c0` (Paso 2),
  `070d1ac` (Pasos 3–5).
- **Componentes:** ver el diagrama EV-003 y `docs/mapeo.md`.

## 2. Requisitos, criterios y trazabilidad

- 15 requisitos (10 RF y 5 RD), 11 críticos, cada uno con criterio de aceptación verificable:
  `docs/requisitos.md`.
- Matriz de trazabilidad (requisito → OE/indicador → componente → caso → resultado → evidencia →
  estado): `docs/trazabilidad.md`.
- Estado: 12 aprobados; RF-05 en prueba (falta la importación manual en OC-PM); RD-01 y RD-04
  bloqueados (faltan datos y conteos reales).

## 3. Ambiente, datos, técnicas y casos

- **Ambiente:** Windows 11 (10.0.26200), Python 3.12.10, pandas 3.0.5, SciPy 1.18.1, openpyxl 3.1.5,
  pytest 9.1.1 (`docs/ambiente.md`). No se usan librerías de minería de procesos (`docs/dependencias.md`).
- **Datos de prueba:** 10 tablas sintéticas escritas a mano (`tests/fixtures/`), con 12 escenarios
  (normales, límite y de error) y un oráculo calculado a mano.
- **Técnicas:**
  - Partición de equivalencia: CP-03, CP-05, CP-06.
  - Valores límite: CP-07, CP-17.
  - Tabla de decisión: CP-12.
  - Transiciones de estado: CP-11.
  - Basadas en riesgo: CP-04, CP-08, CP-10.
  - Privacidad: CP-02, CP-19, CP-20.
  - Oráculo: CP-09, CP-15.
  - Reproducibilidad: CP-16.
  - Validación cruzada: CP-18.
  - Revisión estática: CP-01.
- **Casos:** 20 (CP-01 a CP-20) con 65 pruebas automáticas: `docs/casos_prueba.md`.

## 4. Resultados, métricas, defectos y correcciones

| Métrica | Valor |
|---|---|
| Casos ejecutados / aprobados | 20 / 20 (100 %) |
| Pruebas automáticas aprobadas | 65 / 65 |
| Cobertura de requisitos (con caso ejecutado) | 15 / 15 (100 %) |
| Requisitos aceptados | 12 / 15 (80 %) |
| Defectos: total / cerrados / abiertos / reabiertos | 1 / 1 / 0 / 0 |
| Reproducibilidad | 2 corridas con el mismo SHA-256; clon limpio con código 0 (EV-007) |

Resultados de los indicadores con los datos **sintéticos**, solo como verificación del cálculo (EV-005):

| Indicador | O1 | O2 | Lectura |
|---|---|---|---|
| I6 eventos faltantes | 3,85 % | 11,54 % | O1 solo pierde el evento excluido por calidad; O2 pierde además la solicitud y la factura sin orden |
| I7 eventos duplicados | 0 % | 23,33 % | O2 replica eventos por fila y por orden |
| I8 pares incorrectos | 3,23 % | 4,17 % | Divergencia en la orden con posiciones intercaladas |
| I9 relaciones preservadas | 96,43 % | 85,71 % | O2 no representa factura–pago |

Estos valores demuestran que el artefacto distingue los dos registros; **no son evidencia de
HE1 ni HE2**.

- **Defecto DEF-01** (baja): fechas vacías o inválidas interpretadas con un formato adivinado.
  Corregido antes de v1.0.
- **Defectos DEF-02** (alta: se perdían los pagos de 2025 de facturas anteriores al periodo) y
  **DEF-03** (media: las hojas de servicios se contaban como entradas de mercancía). Los detectó la
  validación cruzada sobre el dataset didáctico de 1.432 órdenes (DEC-12) y se corrigieron en
  **v1.1**. Regresión: CP-21 (con un fallo intermedio corregido) y la suite completa, 69/69 (EV-008).
  Causas raíz y cambios en `docs/defectos.md`.
- **Métricas v1.1:** 22 casos y 69 pruebas, todos aprobados; 3 defectos cerrados, 0 abiertos y 0 reabiertos.
- **Contraste de hipótesis:** pendiente de los datos reales.
  - HE1 queda respaldada si O1 presenta I6 = 0 e I7 = 0 (o solo exclusiones documentadas) y O2 no.
  - HE2 queda respaldada si las variantes y los tiempos difieren, según la prueba de la hoja "Pruebas HE2".

## 5. Ética, seguridad, privacidad y limitaciones

- **Autorización:** los datos reales provienen de la empresa, con autorización para uso académico.
  `data/raw/` no se versiona.
- **Privacidad:** seudonimización determinística (`USR-xxxx`, `PROV-xxxx`) antes de cualquier
  procesamiento, con la tabla de equivalencias fuera del repositorio. Minimización: sin montos,
  textos libres, contactos ni valores de CDPOS. Barrido automático (CP-19) sin coincidencias con
  datos personales ni con el nombre de la empresa (que se compara por hash y no está escrito en el
  repositorio).
- **Seguridad:** sin credenciales en el código ni en el script SQL (CP-01).
- **Integridad de datos:** el log XES de la versión anterior (`*_realista.xes`) se descartó porque
  contenía datos modificados y generados (DEC-01). No se inventa ningún dato, conteo ni resultado.
- **Limitaciones:**
  - Granularidad de día en solicitud y orden (EKKO no guarda la hora de creación).
  - Truncamiento de fin de año: órdenes de diciembre sin factura ni pago.
  - OCEL 1.0, el formato que importa OC-PM, no guarda relaciones objeto–objeto (por eso se exporta también OCEL 2.0).
  - El formato de OBJECTID de la clase BELEG debe confirmarse en el sistema.
  - Las definiciones operativas DEC-08 y DEC-09 fueron confirmadas por el tesista; deben explicarse en la metodología.
