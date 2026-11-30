# Canales de mensajería

Telegram, WhatsApp y un webhook para tu propio bot: mandás la factura por chat y Factorum contesta cuando termina.

## Canales de mensajería

Mandás el PDF o la foto por chat y Factorum contesta cuando termina el lote:

```
Listo: 3 comprobante(s). 2 bien, 1 para revisar, 0 con errores.

- Factura A 00002-00001543, DISTRIBUIDORA EJEMPLO S.R.L., $ 121.000,00: bien
- Factura B 00003-00020077, DISTRIBUIDORA EJEMPLO S.R.L., $ 60.500,00: revisar (...)
```

- Con el texto **"verificar"** junto a la factura, contesta en el momento si es legal.
- **"estado"** cuenta cómo va lo último que mandaste.
- Solo responde a remitentes habilitados.

| Canal | Cómo |
|---|---|
| **Telegram** | Bot API oficial, sin riesgo de bloqueo |
| **WhatsApp** | whatsmeow, como dispositivo vinculado. Se vincula desde Configuración, WhatsApp, con el QR o con un código. No es oficial: el número se puede bloquear |
| **Webhook** | Tu bot existente (la secretaria con Baileys, Evolution API, n8n) manda `POST /api/canales/webhook` y recibe la respuesta. Los avisos posteriores van firmados con HMAC a `FACTORUM_WEBHOOK_SALIDA_URL` |

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
