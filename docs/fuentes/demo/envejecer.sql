-- La demo carga todo de una vez; en un estudio de verdad las facturas llegan a lo largo del mes.
-- Esto reparte la fecha de carga entre uno y cinco días después de la fecha de cada comprobante
-- (nunca en el futuro), para que Inicio y Lotes se vean como un mes de trabajo. Solo para la demo.
UPDATE comprobantes
   SET creado = LEAST(now() - interval '3 hours',
                      fecha + interval '1 day' + (id % 5) * interval '1 day' + interval '9 hours' + (id % 7) * interval '41 minutes')
 WHERE fecha IS NOT NULL AND borrado_en IS NULL
   AND (periodo_iva IS NULL OR periodo_iva = to_char(fecha, 'YYYY-MM')); -- lo que llegó tarde queda con su fecha de carga
UPDATE documentos d
   SET creado = x.creado
  FROM (SELECT documento_id, min(creado) AS creado FROM comprobantes GROUP BY documento_id) x
 WHERE x.documento_id = d.id AND d.borrado_en IS NULL;
UPDATE lotes l
   SET creado = x.creado - interval '2 minutes'
  FROM (SELECT lote_id, max(creado) AS creado FROM documentos GROUP BY lote_id) x
 WHERE x.lote_id = l.id AND l.borrado_en IS NULL;
UPDATE lotes SET terminado = creado + interval '1 minute' WHERE terminado IS NOT NULL AND borrado_en IS NULL;
