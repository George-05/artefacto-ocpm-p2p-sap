/* =====================================================================================
   SCRIPT REPLICABLE DE EXTRACCIÓN — Proceso Purchase-to-Pay (P2P) · SAP S/4HANA (SQL HANA)
   -------------------------------------------------------------------------------------
   Este es un script REPLICABLE escrito para el artefacto de la tesis. No es necesariamente
   el que se usó para obtener las exportaciones de data/raw/ (esa extracción la realizó
   personal de la empresa). Si la empresa lo ejecuta, debe registrarse en docs/bitacora.md.

   Alcance : 3 sociedades (Perú, Chile, Ecuador) · transacciones del 01/01/2025 al 31/12/2025
   Tablas  : EBAN, EKKO, EKPO, EKBE, RBKP, RSEG, BKPF, BSEG, CDHDR, CDPOS
             (+ T001W/T001K solo para asignar sociedad a las solicitudes por centro)

   Antes de ejecutar, reemplazar los marcadores (buscar "<"):
     <ESQUEMA>    esquema de la base de datos de S/4HANA (p. ej. SAPHANADB)
     <MANDANTE>   mandante productivo (p. ej. '100')
     <SOC_PE>, <SOC_CL>, <SOC_EC>   códigos BUKRS de las tres sociedades

   Criterio de alcance (DEC-05): cada tabla se filtra por la sociedad y por su PROPIA fecha
   del evento dentro de 2025. Las referencias a documentos fuera del alcance (p. ej. una
   factura de 2025 sobre una orden de 2024) se conservan como clave y se controlan en el
   procesamiento (src/quality/), no aquí.

   Minimización: solo se extraen los campos que necesitan los indicadores I1–I13 y la
   seudonimización. NO se extraen montos, textos libres, nombres, direcciones, teléfonos
   ni los valores antiguos/nuevos de CDPOS.

   Exportación: un archivo por consulta, nombre TABLA_2025.csv (p. ej. EKBE_2025.csv),
   UTF-8, separador ';', con cabecera, fechas y horas en formato interno SAP
   (AAAAMMDD y HHMMSS), sin formato de miles. Copiar los archivos a data/raw/.
   ===================================================================================== */


/* -------------------------------------------------------------------------------------
   1. EBAN — Solicitudes de pedido (objeto: solicitud / posición de solicitud)
   EBAN no tiene BUKRS: la sociedad se asigna por el centro (T001W.BWKEY → T001K.BUKRS).
   Evento: crear solicitud (BADAT); liberar solicitud (FRGDT).
   ------------------------------------------------------------------------------------- */
SELECT  b.BANFN, b.BNFPO, b.BSART, b.LOEKZ, b.STATU, b.FRGKZ,
        b.BADAT, b.FRGDT,
        b.WERKS, k.BUKRS, b.EKORG, b.MATKL,
        b.EBELN, b.EBELP,                -- relación solicitud → posición de orden
        b.ERNAM                          -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".EBAN  b
JOIN    "<ESQUEMA>".T001W w ON w.MANDT = b.MANDT AND w.WERKS = b.WERKS
JOIN    "<ESQUEMA>".T001K k ON k.MANDT = w.MANDT AND k.BWKEY = w.BWKEY
WHERE   b.MANDT = '<MANDANTE>'
  AND   k.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   b.BADAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   2. EKKO — Órdenes de compra, cabecera (objeto: orden de compra)
   Evento: crear orden (AEDAT; en EKKO estándar solo hay fecha, sin hora → RD-02).
   ------------------------------------------------------------------------------------- */
SELECT  h.EBELN, h.BUKRS, h.BSTYP, h.BSART, h.LOEKZ, h.STATU,
        h.AEDAT, h.BEDAT,
        h.EKORG, h.FRGKE,
        h.LIFNR,                         -- proveedor (se seudonimiza → PROV-xxxx)
        h.ERNAM                          -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".EKKO h
WHERE   h.MANDT = '<MANDANTE>'
  AND   h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   h.BSTYP = 'F'                    -- solo pedidos (excluye contratos y planes de entrega)
  AND   h.AEDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   3. EKPO — Posiciones de orden de compra (objeto: posición de orden)
   Mismo alcance que EKKO (las posiciones heredan sociedad y fecha de su orden).
   ------------------------------------------------------------------------------------- */
SELECT  p.EBELN, p.EBELP, p.BUKRS, p.LOEKZ, p.AEDAT,
        p.WERKS, p.MATKL, p.PSTYP, p.KNTTP,
        p.WEPOS, p.WEBRE, p.REPOS,       -- EM prevista / verificación de factura basada en EM / factura prevista
        p.BANFN, p.BNFPO                 -- relación posición → solicitud
FROM    "<ESQUEMA>".EKPO p
JOIN    "<ESQUEMA>".EKKO h ON h.MANDT = p.MANDT AND h.EBELN = p.EBELN
WHERE   p.MANDT = '<MANDANTE>'
  AND   h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   h.BSTYP = 'F'
  AND   h.AEDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   4. EKBE — Historial de la orden (eventos: entrada de mercancía VGABE=1, factura VGABE=2,
   cargo/abono posterior VGABE=3, hoja de entrada de servicios VGABE=9).
   EKBE no tiene BUKRS: se toma de EKKO. Fecha propia del evento: BUDAT; hora de registro:
   CPUDT + CPUTM. SHKZG/BWART permiten identificar anulaciones.
   ------------------------------------------------------------------------------------- */
SELECT  e.EBELN, e.EBELP, e.ZEKKN, e.VGABE, e.GJAHR, e.BELNR, e.BUZEI,
        e.BEWTP, e.BWART, e.SHKZG,
        e.BUDAT, e.CPUDT, e.CPUTM,
        e.LFGJA, e.LFBNR, e.LFPOS,       -- documento de referencia (EM a la que se asocia la factura)
        h.BUKRS,
        e.ERNAM                          -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".EKBE e
JOIN    "<ESQUEMA>".EKKO h ON h.MANDT = e.MANDT AND h.EBELN = e.EBELN
WHERE   e.MANDT = '<MANDANTE>'
  AND   h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   e.VGABE IN ('1', '2', '3', '9')
  AND   e.BUDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   5. RBKP — Facturas de proveedor, cabecera (objeto: factura)
   Evento: registrar factura (CPUDT + CPUTM); fecha del documento del proveedor: BLDAT.
   STBLG/STJAH identifican la factura de anulación.
   ------------------------------------------------------------------------------------- */
SELECT  r.BELNR, r.GJAHR, r.BUKRS, r.BLART, r.RBSTAT, r.XRECH,
        r.BLDAT, r.BUDAT, r.CPUDT, r.CPUTM,
        r.STBLG, r.STJAH,
        r.LIFNR,                         -- proveedor (se seudonimiza → PROV-xxxx)
        r.USNAM                          -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".RBKP r
WHERE   r.MANDT = '<MANDANTE>'
  AND   r.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   r.BUDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   6. RSEG — Posiciones de factura (relación factura → posición de orden)
   Mismo alcance que RBKP.
   ------------------------------------------------------------------------------------- */
SELECT  s.BELNR, s.GJAHR, s.BUZEI, s.BUKRS,
        s.EBELN, s.EBELP, s.SHKZG,
        s.LFGJA, s.LFBNR, s.LFPOS        -- relación factura → entrada de mercancía
FROM    "<ESQUEMA>".RSEG s
JOIN    "<ESQUEMA>".RBKP r ON r.MANDT = s.MANDT AND r.BELNR = s.BELNR AND r.GJAHR = s.GJAHR
WHERE   s.MANDT = '<MANDANTE>'
  AND   r.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   r.BUDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   7. BKPF — Documentos contables con partidas de proveedor (factura en FI y pago)
   Solo documentos que tienen al menos una partida de acreedor (KOART = 'K').
   AWTYP/AWKEY enlazan el documento FI con la factura logística (AWTYP = 'RMRP',
   AWKEY = BELNR + GJAHR de RBKP).
   ------------------------------------------------------------------------------------- */
SELECT  f.BUKRS, f.BELNR, f.GJAHR, f.BLART, f.BSTAT, f.TCODE,
        f.BLDAT, f.BUDAT, f.CPUDT, f.CPUTM,
        f.AWTYP, f.AWKEY, f.STBLG, f.STJAH,
        f.USNAM                          -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".BKPF f
WHERE   f.MANDT = '<MANDANTE>'
  AND   f.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   f.BUDAT BETWEEN '20250101' AND '20251231'
  AND   EXISTS (SELECT 1 FROM "<ESQUEMA>".BSEG g
                WHERE g.MANDT = f.MANDT AND g.BUKRS = f.BUKRS
                  AND g.BELNR = f.BELNR AND g.GJAHR = f.GJAHR
                  AND g.KOART = 'K');


/* -------------------------------------------------------------------------------------
   8. BSEG — Partidas de proveedor (objeto: pago, por compensación)
   El pago de una factura se identifica por AUGBL (documento de compensación) y AUGDT
   (fecha de compensación) en la partida de acreedor de la factura.
   ------------------------------------------------------------------------------------- */
SELECT  g.BUKRS, g.BELNR, g.GJAHR, g.BUZEI, g.KOART, g.BSCHL, g.SHKZG,
        g.AUGDT, g.AUGBL, g.AUGGJ,
        g.EBELN, g.EBELP,
        g.LIFNR                          -- proveedor (se seudonimiza → PROV-xxxx)
FROM    "<ESQUEMA>".BSEG g
JOIN    "<ESQUEMA>".BKPF f ON f.MANDT = g.MANDT AND f.BUKRS = g.BUKRS
                          AND f.BELNR = g.BELNR AND f.GJAHR = g.GJAHR
WHERE   g.MANDT = '<MANDANTE>'
  AND   g.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND   g.KOART = 'K'
  AND   f.BUDAT BETWEEN '20250101' AND '20251231';


/* -------------------------------------------------------------------------------------
   9. CDHDR — Cabeceras de modificación (eventos de cambio)
   Clases de objeto: BANF (solicitud), EINKBELEG (orden de compra),
   INCOMINGINVOICE (factura logística), BELEG (documento contable).
   CDHDR no tiene BUKRS: se restringe por el documento modificado.
   VERIFICAR en el sistema el formato de OBJECTID de la clase BELEG
   (habitualmente MANDT + BUKRS + BELNR + GJAHR).
   ------------------------------------------------------------------------------------- */
SELECT  c.OBJECTCLAS, c.OBJECTID, c.CHANGENR, c.TCODE, c.CHANGE_IND,
        c.UDATE, c.UTIME,
        c.USERNAME                       -- usuario (se seudonimiza → USR-xxxx)
FROM    "<ESQUEMA>".CDHDR c
WHERE   c.MANDANT = '<MANDANTE>'
  AND   c.UDATE BETWEEN '20250101' AND '20251231'
  AND (
        (c.OBJECTCLAS = 'EINKBELEG' AND c.OBJECTID IN
            (SELECT h.EBELN FROM "<ESQUEMA>".EKKO h
             WHERE h.MANDT = c.MANDANT AND h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')))
     OR (c.OBJECTCLAS = 'BANF' AND c.OBJECTID IN
            (SELECT b.BANFN FROM "<ESQUEMA>".EBAN b
             JOIN "<ESQUEMA>".T001W w ON w.MANDT = b.MANDT AND w.WERKS = b.WERKS
             JOIN "<ESQUEMA>".T001K k ON k.MANDT = w.MANDT AND k.BWKEY = w.BWKEY
             WHERE b.MANDT = c.MANDANT AND k.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')))
     OR (c.OBJECTCLAS = 'INCOMINGINVOICE' AND c.OBJECTID IN
            (SELECT r.BELNR || r.GJAHR FROM "<ESQUEMA>".RBKP r
             WHERE r.MANDT = c.MANDANT AND r.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')))
     OR (c.OBJECTCLAS = 'BELEG'
            AND SUBSTRING(c.OBJECTID, 4, 4) IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>'))
      );


/* -------------------------------------------------------------------------------------
   10. CDPOS — Posiciones de modificación (qué tabla y campo cambió)
   Por minimización NO se extraen VALUE_NEW ni VALUE_OLD (pueden contener datos
   personales o montos y no los necesita ningún indicador).
   ------------------------------------------------------------------------------------- */
SELECT  d.OBJECTCLAS, d.OBJECTID, d.CHANGENR,
        d.TABNAME, d.TABKEY, d.FNAME, d.CHNGIND
FROM    "<ESQUEMA>".CDPOS d
JOIN    "<ESQUEMA>".CDHDR c ON c.MANDANT = d.MANDANT AND c.OBJECTCLAS = d.OBJECTCLAS
                           AND c.OBJECTID = d.OBJECTID AND c.CHANGENR = d.CHANGENR
WHERE   d.MANDANT = '<MANDANTE>'
  AND   d.OBJECTCLAS IN ('BANF', 'EINKBELEG', 'INCOMINGINVOICE', 'BELEG')
  AND   c.UDATE BETWEEN '20250101' AND '20251231'
  AND   d.TABNAME IN ('EBAN', 'EKKO', 'EKPO', 'EKET', 'RBKP', 'RSEG', 'BKPF', 'BSEG');
  -- Para restringir CDPOS a las mismas sociedades que CDHDR, unir con el resultado de la
  -- consulta 9 en el procesamiento (OBJECTCLAS + OBJECTID + CHANGENR).


/* =====================================================================================
   11. CONTEOS DE CONTROL (validación cruzada — docs/conteos_control.md)
   Se ejecutan directamente en SAP, sin exportar filas. Los resultados se comparan con
   los eventos de O1 y O2 (requisito RD-04).
   ===================================================================================== */
SELECT 'Solicitudes de pedido' AS objeto, k.BUKRS, COUNT(DISTINCT b.BANFN) AS documentos, COUNT(*) AS posiciones
FROM   "<ESQUEMA>".EBAN b
JOIN   "<ESQUEMA>".T001W w ON w.MANDT = b.MANDT AND w.WERKS = b.WERKS
JOIN   "<ESQUEMA>".T001K k ON k.MANDT = w.MANDT AND k.BWKEY = w.BWKEY
WHERE  b.MANDT = '<MANDANTE>' AND k.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND  b.BADAT BETWEEN '20250101' AND '20251231'
GROUP  BY k.BUKRS
UNION ALL
SELECT 'Órdenes de compra', h.BUKRS, COUNT(DISTINCT h.EBELN), COUNT(p.EBELP)
FROM   "<ESQUEMA>".EKKO h
JOIN   "<ESQUEMA>".EKPO p ON p.MANDT = h.MANDT AND p.EBELN = h.EBELN
WHERE  h.MANDT = '<MANDANTE>' AND h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND  h.BSTYP = 'F' AND h.AEDAT BETWEEN '20250101' AND '20251231'
GROUP  BY h.BUKRS
UNION ALL
SELECT CASE e.VGABE WHEN '1' THEN 'Entradas de mercancía' WHEN '2' THEN 'Facturas (EKBE)'
                    WHEN '3' THEN 'Cargos/abonos posteriores' ELSE 'Hojas de entrada de servicios' END,
       h.BUKRS, COUNT(DISTINCT e.GJAHR || e.BELNR), COUNT(*)
FROM   "<ESQUEMA>".EKBE e
JOIN   "<ESQUEMA>".EKKO h ON h.MANDT = e.MANDT AND h.EBELN = e.EBELN
WHERE  e.MANDT = '<MANDANTE>' AND h.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND  e.VGABE IN ('1', '2', '3', '9') AND e.BUDAT BETWEEN '20250101' AND '20251231'
GROUP  BY e.VGABE, h.BUKRS
UNION ALL
SELECT 'Facturas de proveedor (RBKP)', r.BUKRS, COUNT(*), NULL
FROM   "<ESQUEMA>".RBKP r
WHERE  r.MANDT = '<MANDANTE>' AND r.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND  r.BUDAT BETWEEN '20250101' AND '20251231'
GROUP  BY r.BUKRS
UNION ALL
SELECT 'Pagos (documentos de compensación)', g.BUKRS, COUNT(DISTINCT g.AUGGJ || g.AUGBL), COUNT(*)
FROM   "<ESQUEMA>".BSEG g
WHERE  g.MANDT = '<MANDANTE>' AND g.BUKRS IN ('<SOC_PE>', '<SOC_CL>', '<SOC_EC>')
  AND  g.KOART = 'K' AND g.AUGBL <> '' AND g.AUGDT BETWEEN '20250101' AND '20251231'
GROUP  BY g.BUKRS
ORDER  BY 1, 2;
