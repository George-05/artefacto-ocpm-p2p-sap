# MVP del artefacto · v1.1

Minería de procesos centrada en objetos del proceso Purchase-to-Pay (P2P) a partir de datos de
SAP S/4HANA. Tesis de Bachiller en Ingeniería de Sistemas (UNI, FIIS).

## Objetivo del artefacto

Construir, a partir de una sola extracción de las tablas del P2P de SAP (EBAN, EKKO, EKPO, EKBE,
RBKP, RSEG, BKPF, BSEG, CDHDR y CDPOS), dos registros de eventos:

- **O1:** registro centrado en objetos (OCEL 1.0 para OC-PM y OCEL 2.0), con 6 tipos de objeto y sus relaciones evento–objeto y objeto–objeto.
- **O2:** registro aplanado tradicional, con la orden de compra (EBELN) como caso.

Con ambos registros, el artefacto calcula los indicadores **I1–I13**, ejecuta las pruebas
estadísticas de HE2 y genera la ficha de indicadores en Excel. Así se compara en qué medida O1
preserva los eventos y relaciones del P2P y cómo cambian las variantes y los tiempos frente a O2.

> **Sobre los datos.** Este paquete **no contiene datos de SAP ni de la empresa**. Las pruebas
> usan datos **sintéticos** escritos a mano (`tests/fixtures/`), y el generador didáctico produce
> datos **inventados** con fines de demostración (`docs/dataset_didactico.md`). Los resultados con
> esos datos verifican el artefacto; no son resultados del proceso real.

## Estructura de carpetas

```
run_all.py            comando único: inventario → pipeline → pruebas
requirements.txt      dependencias con versión fijada
src/
  extract/            extraccion_p2p.sql — script SQL REPLICABLE para S/4HANA (10 tablas + conteos de control)
  pseudo/             seudonimización (USR-xxxx, PROV-xxxx) y minimización
  ocel/               construcción de O1 y exportación OCEL 1.0 / 2.0
  flatten/            construcción de O2 (caso = orden de compra) y caso de O1 por orden
  quality/            inventario, controles de calidad, exclusiones y validación cruzada
  metrics/            indicadores I1–I13 y ficha Excel
  stats/              pruebas estadísticas de HE2
  sintetico/          generador del dataset sintético didáctico
  pipeline.py         orquestación (datos reales en data/raw/, o --didactico)
tests/                CP-01 a CP-22 (69 pruebas) y tests/fixtures/ (datos de prueba SINTÉTICOS)
docs/                 requisitos, trazabilidad, mapeo, decisiones, casos de prueba, defectos,
                      informe de verificación, ambiente, dependencias, bitácora, guion de demo
evidence/             evidencias EV-001 a EV-013
data/raw/             (vacío) aquí van las exportaciones reales de SAP; nunca se versionan
data/pseudo/, data/output/   (vacíos) salidas del pipeline con datos reales
```

## Requisitos

- **Python 3.12** (probado con 3.12.10 en Windows 11)
- Dependencias de `requirements.txt`: pandas 3.0.5, NumPy 2.5.3, SciPy 1.18.1, openpyxl 3.1.5 y pytest 9.1.1

## Instalación

Windows:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Linux / macOS:

```
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Ejecución

```
.venv\Scripts\python run_all.py
```

### Resultado esperado

- **Inventario:** como `data/raw/` está vacío, reporta 0 de 10 tablas y regenera `docs/inventario.md` y `evidence/EV-001_inventario.md`.
- **Pipeline:** informa que faltan las tablas de SAP y se omite, sin generar resultados.
- **Pruebas:** **69 passed** (69/69 aprobadas).
- El comando termina con **código 0**.

Con las exportaciones reales en `data/raw/` (un archivo por tabla, con el nombre de la tabla en el
archivo, por ejemplo `EKBE_2025.csv`), el mismo comando genera O1, O2, los indicadores, la
estadística y la ficha en `data/output/`. La tabla de equivalencias de seudónimos se guarda fuera
del proyecto (por defecto en `%USERPROFILE%\TesisData_privado\`, configurable con la variable
`TESIS_EQUIVALENCIAS`).

## Generar los datos de prueba (dataset sintético didáctico)

```
.venv\Scripts\python -m src.sintetico.generar
.venv\Scripts\python -m src.pipeline --didactico
```

- El primer comando crea `data/sintetico_didactico/`: 10 tablas `*_SINTETICO.csv` con 1.432 órdenes simuladas y los conteos de control sintéticos. Admite `--ordenes N` y `--semilla S`.
- El segundo procesa esos datos y deja en `data/output_didactico/` los archivos `O1.jsonocel` y `O2.jsonocel` (que se pueden abrir en https://www.ocpm.info), la ficha Excel y los demás resultados, rotulados como **datos sintéticos didácticos**.

## Versión y origen del paquete

- Código (`src/`, `tests/`, `run_all.py`, `requirements.txt`): etiqueta git **v1.1** (commit `2b30ac6`).
- `docs/` y `evidence/`: commit `b9708e8`. Agrega EV-009 a EV-013 (capturas de OC-PM con datos sintéticos) y la actualización de la documentación, sin cambios de código respecto de v1.1.
- Excluido: datos de SAP (`data/raw/`), datos seudonimizados y de salida, salidas didácticas, la tabla de equivalencias, el entorno virtual y cualquier credencial.
