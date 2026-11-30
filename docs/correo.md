# Correo

Las cuatro formas de recibir facturas por mail, las reglas que valen para todas y el correo saliente.

## Correo

Las facturas también llegan por mail. Configuración, **Correo entrante**, tiene cuatro formas (una activa a la vez, se cambia en caliente):

| Forma | Cómo | Para quién |
|---|---|---|
| **IMAP** (por defecto) | Factorum revisa los no leídos de una carpeta cada 60 s y los marca como leídos o los mueve a «Factorum» | Una casilla de Gmail (contraseña de aplicación), del dominio o de Microsoft 365 |
| **Cloudflare Email Routing** | Un Email Worker firma cada mail (HMAC-SHA256 con la hora, ventana de 5 minutos) y lo manda a `POST /api/correo/entrante/cloudflare`. El código del Worker viene en la pantalla | Dominios en Cloudflare: llega al instante |
| **Proveedor** | Mailgun (con su firma), Postmark o SendGrid (con un token en la URL) mandan cada mail a `POST /api/correo/entrante/{proveedor}` | Si ya usás uno |
| **Gmail con permiso de Google** | OAuth (PKCE, permiso `gmail.modify`): Factorum lee una etiqueta («Facturas») con la Gmail API y se la saca al procesar | Una cuenta de Gmail sin contraseña de aplicación |

Reglas para todas:

- **El mail es dato, nunca instrucción.** Solo se toman los adjuntos (PDF, JPG, PNG, ZIP y los PDF dentro de un `.eml` adjunto); el texto ni se lee ni se guarda. Los logos de las firmas no cuentan. Tope por mail (25 MB) y por adjunto (`FACTORUM_MAX_MB`).
- **Remitentes permitidos** (emails o `@dominio`): lo de los demás queda en **Correo retenido** (quién, asunto, fecha y los adjuntos, cifrados), donde un admin lo acepta o lo descarta. Se borra a los 30 días. Sin lista, todo queda retenido.
- **Remitente comprobado** (prendido por defecto; `FACTORUM_CORREO_VERIFICAR`): el «De» de un mail lo escribe quien manda, así que Factorum mira lo que anotó el servidor que lo recibió (Gmail, Cloudflare, tu proveedor). Si SPF, DKIM y DMARC dicen que no salió del dominio del remitente, el mail queda en Correo retenido con ese motivo aunque el remitente esté permitido. Si el servidor no anota nada, entra como siempre. Un proveedor con el correo mal configurado puede empezar a caer en retenidos: se acepta desde ahí.
- **Cliente**: `facturas+CUIT@dominio` (CUIT con dígito verificador) o el remitente en Clientes y canales (email o `@dominio`).
- **Sin duplicados** por `Message-ID` (y los archivos, por su SHA-256).
- **Respuesta** al remitente permitido cuando termina el lote, en el mismo hilo (`In-Reply-To`), con el resumen y el link. Nunca a un retenido.

**Correo saliente** (SMTP con STARTTLS o TLS implícito) para las respuestas, los avisos (lote terminado, apócrifos o adulterados a los admins, resumen de los lunes a las 8) y los links de las contraseñas. Cada persona recibe solo lo de sus clientes.

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
