# Conciliación y Libro IVA Digital

Cruzar lo que cargó el estudio con Mis Comprobantes de ARCA (a través de Arcanum) y armar los archivos del Libro IVA Digital de compras, ventas e importaciones. El diseño de registro y las fuentes oficiales están en [libro-iva-digital.md](libro-iva-digital.md).

## Conciliación con ARCA

Lo que el cliente te mandó contra lo que ARCA dice que recibió. En **Conciliación** (menú Datos) elegís el cliente y el período (mes pasado, este mes, últimos 3 meses o las fechas que quieras) y Factorum le pide a [Arcanum](https://github.com/diegoparras/arcanum) los comprobantes **recibidos** de Mis Comprobantes para cruzarlos con lo cargado:

- **Coinciden:** mismo emisor, tipo, punto de venta, número, fecha y total (y neto e IVA en las facturas A cuando ARCA los trae), con un centavo de tolerancia.
- **Con diferencias:** te dice qué no cierra y cuánto. Si el emisor y el número coinciden pero no el punto de venta o el tipo, lo marca como **casi igual**: suele ser un error de lectura y lo corregís en Revisar.
- **Falta cargar:** está en ARCA y no en Factorum. Copiás la lista o bajás un Excel para pedírsela al cliente.
- **No figura en ARCA:** separa las causas legítimas (tiques de controlador fiscal, moneda extranjera o exterior, a nombre de otro CUIT o consumidor final, período que Arcanum todavía no bajó, notas de crédito y débito) del resto, que conviene constatar; si ya se constató y el emisor es apócrifo, lo marca en rojo.

Arriba ves cuándo sincronizó Arcanum por última vez y qué fechas tiene bajadas, con un aviso si el período no está completo. Totales por grupo (las notas de crédito restan; la moneda extranjera va aparte), Excel con una hoja por grupo, CSV, la API (`GET /api/conciliacion`) y la herramienta MCP `conciliar`. Necesita Arcanum 2.3.0 o superior con Mis Comprobantes sincronizado para ese CUIT, y que la clave de Arcanum que usa Factorum incluya al cliente.

## Libro IVA Digital

Las compras, las ventas y las importaciones de un cliente en un mes, listas para «Importar archivos» en el Libro IVA Digital de ARCA (RG 4597, hoy el módulo de registración de IVA Simple). En **Libro IVA Digital** (menú Datos, o «Exportar al Libro IVA» desde Conciliación) elegís la pestaña (**Compras · Ventas · Importaciones**), el cliente y el mes, y Factorum arma los dos archivos del diseño de registro oficial, en ISO 8859-1.

- **Compras:** lo que cargaste. Comprobantes (325 posiciones) y alícuotas (84). A y M con un registro por alícuota y el crédito fiscal igual al IVA (sin prorrateo); B, C y tiques sin alícuotas y sin crédito fiscal; exento y no gravado con alícuota 0 y su código de operación; moneda extranjera en la moneda original con su cotización; las percepciones que separaste en Revisar, en su campo, y el resto en «Otros tributos».
- **Ventas:** los emitidos de Mis Comprobantes que baja Arcanum (2.4.0 o superior). Comprobantes (266) y alícuotas (62), con el comprador (CUIT, DNI o consumidor final) y el detalle por alícuota de ARCA o de lo que Arcanum emitió. Avisa si Arcanum no bajó todo el mes.
- **Importaciones:** los despachos (066), con su número de despacho y la fecha de oficialización. Se cargan en Revisar («Es un despacho de importación») o subiendo el PDF del despacho, que Factorum lee con cuidado.
- **Antes de bajar, los problemas:** lo que no puede ir, lo que no deberías computar y lo que conviene mirar, cada uno con **Abrir** para corregirlo en Revisar. **Todos o solo los listos.**
- **Presentado:** bajar el ZIP deja el mes presentado (quién, cuándo, la huella de cada archivo). La pantalla avisa si algo cambió desde entonces. Lo que llega después con fecha de un mes presentado va al primer mes abierto («Entraron de meses anteriores»); en Revisar se puede elegir otro período.
- El ZIP trae además un `resumen.csv` legible. Por API, `GET /api/libro-iva` y `/api/libro-iva/archivos.zip` con `libro=compras|ventas|importaciones`; por MCP, `libro_iva_resumen` (sin archivos).

El diseño de registro, las fuentes oficiales de ARCA y lo que no se pudo confirmar están en [docs/libro-iva-digital.md](libro-iva-digital.md).

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
