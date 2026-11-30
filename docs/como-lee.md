# Cómo lee Factorum

El problema que resuelve, la cascada de lectura (QR, texto, OCR y, si querés, IA), los controles de contador, la constatación con ARCA, los tickets de compra y cuánto tarda.

## El problema

El cliente manda los PDF sueltos, por mail o por WhatsApp. Hay que sacar fecha, tipo, número, CUIT, razón social, neto, IVA por alícuota, otros tributos y total, y controlar que todo cierre.

Pasárselos a un chat con IA tiene tres problemas:

- Los datos del cliente salen de tu compu.
- El mismo pedido no da siempre lo mismo.
- Si un inspector pregunta de dónde salió un importe, no hay respuesta.

Esto ya lo explica la presentación [Facturas e IA](https://github.com/diegoparras/contadorfacturas) (tres caminos: Claude, IA local y código).

## La solución

Factorum hace el "camino C" de esa presentación (código, no IA) a escala. A la IA la deja como último recurso y opcional: local, o externa si aceptás el aviso de qué pasa con los datos ([Elegir la IA](ia.md#elegir-la-ia)).

```
 Entradas                       Factorum (Go)                          Salidas
┌───────────────┐    ┌──────────────────────────────────┐    ┌──────────────────────┐
│ Web (PDF/ZIP) │    │ Cola en Postgres (River)         │    │ Revisión en pantalla │
│ Correo        │    │                                  │    │ Respuesta por mail   │
│ WhatsApp      │───▶│   1. QR de ARCA (dato oficial)   │───▶│ Excel / CSV          │
│ Telegram      │    │   2. Texto del PDF               │    │ Resumen por alícuota │
│ Webhook       │    │   3. OCR (Tesseract)             │    │ API REST             │
│ MCP / Arcanum │    │   4. Visión (IA), opcional       │    │ MCP                  │
└───────────────┘    │   Controles + WSCDC (Arcanum)    │    │ Avisos por el chat   │
                     └──────────────────────────────────┘    └──────────────────────┘
```

### 1. El QR manda

Toda factura electrónica trae un QR (RG 4892) con CUIT, tipo, punto de venta, número, fecha, total y CAE. Factorum lo lee de la imagen embebida en el PDF, sin rasterizar, y si hace falta de la página entera o de una foto.

Si el texto del PDF dice otra cosa que el QR, avisa: el PDF puede estar **adulterado**.

### 2. La cascada se corta cuando alcanza

Cada paso corre solo si el anterior no completó los datos:

1. QR
2. Texto
3. OCR
4. Modelo de visión

Una factura de "Comprobantes en línea" se resuelve con los dos primeros en unos 15 ms. El modelo de visión es opcional:

- Si está prendido, solo completa campos vacíos, nunca pisa al QR, y todo lo que aporta queda para que lo revise una persona.
- Si no es local, no se usa hasta que un superadmin acepta el aviso de qué pasa con los datos (ver [IA y privacidad](ia.md#ia-y-privacidad)).

### 3. Controles de contador

- Neto + IVA + otros = total.
- IVA contra el neto (con una sola alícuota).
- Dígito verificador del CUIT.
- Letra contra tipo.
- CAE presente y no vencido a la emisión.
- Fechas.
- Moneda extranjera.
- Duplicados: mismo emisor, tipo, punto de venta y número.
- Archivos repetidos: mismo SHA-256.

### 4. ¿Es legal?

Con [Arcanum](https://github.com/diegoparras/arcanum), cada comprobante se constata con **WSCDC** y el emisor se busca en la **base de apócrifos**.

| Veredicto | Qué significa |
|---|---|
| `valida` | ARCA confirma el comprobante con esos datos |
| `invalida` | ARCA lo rechaza |
| `apocrifa` | El emisor figura en la base de apócrifos |
| `tique_controlado` | Un ticket de controlador fiscal: el CUIT es válido y el emisor no es apócrifo |
| `con_errores` | Hay errores locales, aunque ARCA lo confirme |
| `no_verificable` | No hay Arcanum, faltan datos o ARCA no respondió |

### 5. Papel de trabajo

Cada dato guarda su origen: `qr`, `texto`, `ocr`, `vision`, `manual` o `arcanum`. Cada corrección queda registrada con el valor de antes, el de después, quién y cuándo. Una persona aprueba.

## Tickets de compra

Además de facturas, Factorum lee los **tickets de controlador fiscal**: el tique a consumidor final y el tique factura A, B o C del supermercado, la estación de servicio, la farmacia o el bar. Casi siempre llegan como foto del celular.

- **Qué lee:** comercio y razón social, CUIT, condición frente al IVA, tipo (tique o tique factura y su letra), punto de venta y número, fecha (también con el año en dos dígitos) y hora, neto, IVA por alícuota, IVA contenido, subtotal y total. El pago, el vuelto y el "recibimos" no se toman como total.
- **Fotos:** antes del OCR, la foto pasa a grises, se agranda si es angosta, se empareja la luz, se estira el contraste y, si hace falta, se binariza con Otsu. Tesseract la lee con dos segmentaciones de página y gana la lectura con más datos. El parser tolera el ruido típico (O por 0, espacios dentro de los números, "$" mal leído, "T O T A L") y nunca completa un dato que no está escrito.
- **¿Es legal?** Los tiques **no se constatan en ARCA**: WSCDC no los cubre. Factorum controla el dígito verificador del CUIT y busca al emisor en la **base de apócrifos**. Si todo da bien, el veredicto es `tique_controlado`. No se pide CAE.
- **Rubros:** cada ticket lleva un rubro de gasto: `supermercado`, `combustible`, `farmacia`, `gastronomia`, `transporte`, `servicios` u `otros`. Sale de las palabras clave del comercio (YPF, SHELL, AXION o "estación de servicio" es combustible), de la actividad principal del emisor en el padrón de ARCA (le gana a las palabras clave, y también les pone rubro a las facturas) o de la corrección de una persona, que se recuerda por CUIT y le gana a todo.

Con el filtro `clase=tickets` se ven solo los tickets; el resumen trae cuántos hay, cuánto suman y el total por rubro.

## Velocidad

Medido en 4 núcleos, sin IA:

| Qué | Tiempo |
|---|---|
| Un PDF de ARCA (QR + texto + controles) | 15 ms |
| 1.000 facturas distintas en un ZIP, de punta a punta (subida, cola, Postgres, almacén cifrado) | 27 s |
| Excel de 1.000 filas | 0,2 s |

El cuello de botella posible es el modelo de visión (segundos por página), y por eso es el último recurso.

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
