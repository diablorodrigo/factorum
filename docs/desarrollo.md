# Desarrollo

Cómo correr Factorum desde el código, las pruebas y qué hay en cada paquete. Para aportar, ver [CONTRIBUTING.md](../CONTRIBUTING.md).

## Desarrollo

Requisitos: Go 1.26 y poppler-utils.

```bash
go test ./...
FACTORUM_TEST_DB=postgres://... go test ./internal/api/   # prueba de punta a punta con Postgres
ARCANUM_DIR=../arcanum node scripts/fixtures.js testdata/pdf   # regenerar las facturas de prueba
```

Las facturas de prueba se generan con el modelo "ARCA" de Arcanum, que copia "Comprobantes en línea". Los CUIT y CAE son de fantasía.

### Estructura

| Paquete | Qué tiene |
|---|---|
| `internal/arca` | CUIT, tipos de comprobante, QR de la RG 4892 |
| `internal/qrscan` | Lector de QR (gozxing con normalización de grilla, más zbar de respaldo) |
| `internal/pdfx` | poppler |
| `internal/extractor` | Parser de texto, Tesseract, visión |
| `internal/pipeline` | La cascada |
| `internal/validar` | Los controles |
| `internal/store` | Postgres |
| `internal/app` | Orquestación, cola y canales |
| `internal/almacen` | Disco o R2, con zstd y AES-GCM (también en flujo, para las copias) |
| `internal/mudanza` | El pase de lo del disco a R2: verificado, reanudable y sin borrar nada solo |
| `internal/copias` | Copias de seguridad de la base: hacer, guardar, podar, programar y restaurar |
| `internal/arcanum` | Constatación, padrón y los recibidos de Mis Comprobantes |
| `internal/conciliar` | El cruce entre lo cargado y Mis Comprobantes (puro, en centavos) |
| `internal/libroiva` | Los archivos de compras, ventas e importaciones del Libro IVA Digital y sus problemas (puro, en centavos, con golden files) |
| `internal/despacho` | El lector conservador del texto de un despacho de importación |
| `internal/auth` | Roles, identidad y alcance por CUIT, argon2id, tokens y límite de intentos |
| `internal/oidc` | Lockatus (OIDC): discovery, Authorization Code con PKCE y la verificación del `id_token`; `oidctest` tiene un Lockatus de mentira |
| `internal/ajustes` | La configuración desde la pantalla, con el entorno que gana y la recarga en caliente |
| `internal/api` | REST, sesiones, Lockatus, usuarios, claves, auditoría y el pase de la suite |
| `internal/mcpserver` | MCP |
| `internal/canal/*` | Telegram, WhatsApp y webhook |
| `internal/correo` | Leer mails (solo adjuntos), IMAP, Gmail, Cloudflare y proveedores, SMTP y las plantillas; `correotest` tiene SMTP e IMAP de prueba |
| `web/` | UI sin build, con el sistema de diseño de la suite |

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
