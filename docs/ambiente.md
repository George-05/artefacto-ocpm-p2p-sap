# Ambiente y configuración (Paso 2 · PM2 Extracción · tesis 4.3)

- Fecha de registro: 2026-10-25 · Versión del artefacto: pre-v1.0

## 1. Ambiente de ejecución del artefacto

| Elemento | Valor |
|---|---|
| Sistema operativo | Microsoft Windows 11 Home Single Language, versión 10.0.26200 (64 bits) |
| Procesador | Intel Core Ultra 7 255U (12 núcleos / 14 hilos) |
| Memoria RAM | 23,4 GB |
| Lenguaje | Python 3.12.10 (64 bits) |
| Entorno virtual | `.venv` (venv de Python), creado con `python -m venv .venv` |
| Control de versiones | git 2.55.0.windows.5 |
| Node.js | v24.19.0 (solo para regenerar el diagrama de arquitectura) |

## 2. Dependencias de Python (`requirements.txt`)

| Paquete | Versión | Uso en el artefacto |
|---|---|---|
| pandas | 3.0.5 | Lectura de exportaciones, transformación, O1, O2 e indicadores |
| numpy | 2.5.3 | Cálculos numéricos (dependencia de pandas y scipy) |
| scipy | 1.18.1 | Pruebas de normalidad, t para muestras correlacionadas y Wilcoxon (RF-07) |
| openpyxl | 3.1.5 | Escritura de la ficha de indicadores en Excel (RF-06) |
| pytest | 9.1.1 | Ejecución de los casos de prueba CP-xx |

Por ahora no se usa ninguna librería de minería de procesos (por ejemplo, PM4Py). Si se
incorpora, se registrará en `docs/dependencias.md` con su versión y su uso.

## 3. Herramientas externas

| Herramienta | Versión | Uso |
|---|---|---|
| SAP S/4HANA (SQL de HANA) | Por confirmar con la empresa | Origen de datos; ejecución del script `src/extract/extraccion_p2p.sql` y de los conteos de control |
| OC-PM (https://ocpm.info) | Por registrar en el momento de uso | Importación de O1 y visualización del OC-DFG (paso manual, RF-05) |
| Microsoft Excel | Por registrar | Lectura de la ficha de registro de indicadores |
| Mermaid CLI (`@mermaid-js/mermaid-cli`) | 11.4.2 (vía `npx`) | Exportación del diagrama de arquitectura a imagen (EV-003) |

## 4. Configuración del artefacto

| Parámetro | Valor | Dónde se define |
|---|---|---|
| Periodo de análisis | 01/01/2025 – 31/12/2025 | Script SQL; `src/quality/inventario.py` |
| Sociedades | 3 (Perú, Chile, Ecuador); los códigos BUKRS los fija la empresa al ejecutar el script | Marcadores `<SOC_PE>`, `<SOC_CL>` y `<SOC_EC>` del script SQL |
| Formato de exportación | CSV, UTF-8, separador `;`, con cabecera, fechas AAAAMMDD y horas HHMMSS | Encabezado del script SQL |
| Lectura de datos | Todo como texto (DEC-02) | `src/quality/inventario.py` |
| Nivel de significancia | α = 0,05 | Sección 3.10 de la tesis |
| Tabla de equivalencias | Fuera del repositorio (ruta pendiente de definir) | `docs/decisiones.md` |

## 5. Reproducción

```
git clone <repositorio> && cd <repositorio>
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
# copiar las exportaciones de SAP a data/raw/
.venv\Scripts\python run_all.py
```

Regenerar el diagrama de arquitectura (fuente editable `docs/diagramas/arquitectura.mmd`):

```
npx -y @mermaid-js/mermaid-cli@11.4.2 -i docs/diagramas/arquitectura.mmd -o evidence/EV-003_arquitectura.png -b white -s 2
```
