# Contribuir a Factorum

Gracias por querer aportar. Factorum es parte de la **Suite Escriba** y se publica con licencia Apache-2.0: al enviar un aporte aceptás que se distribuya bajo esa licencia.

## Entorno de desarrollo

Requisitos: Go 1.26, poppler-utils (PDF) y, para el OCR, Tesseract con el idioma español. Para las pruebas de punta a punta, un PostgreSQL.

```bash
go build ./... && go vet ./... && go test ./...
FACTORUM_TEST_DB='postgres://usuario@localhost:5432/factorum_test?sslmode=disable' go test ./...   # con Postgres
```

| Comando | Qué hace |
|---|---|
| `go test ./...` | Las pruebas; las que necesitan Postgres se saltean sin `FACTORUM_TEST_DB` |
| `gofmt -l .` | Tiene que salir vacío (la CI lo controla) |
| `go run ./cmd/factorum serve` | El servidor, con `FACTORUM_DATABASE_URL` y `FACTORUM_MASTER_KEY` |
| `go run ./cmd/factorum procesar carpeta/` | Lee una carpeta sin base de datos |
| `go run ./internal/oidc/oidctest/lockatus-falso -puerto 9099` | Un Lockatus de mentira para probar el inicio de sesión único |

La CI corre `gofmt`, `go vet` y `go test -race` contra un Postgres 17 en cada push y cada PR. Qué hay en cada paquete: [docs/desarrollo.md](docs/desarrollo.md).

**Nunca pruebes con facturas reales de clientes.** Las facturas de prueba (`testdata/`) se generan con `scripts/fixtures.js` y `scripts/tickets.js`, con CUIT y CAE de fantasía. Para probar la constatación sin ARCA, `docs/fuentes/demo/arcanum-falso.js` imita lo que Factorum le pide a Arcanum.

## Estilo y arquitectura

- Go con la biblioteca estándar siempre que alcance. La interfaz es HTML, CSS y JavaScript sin build (`web/`), embebidos en el binario.
- **El QR manda.** Ningún paso de la cascada pisa un dato que vino del QR, y la IA solo completa campos vacíos. Todo dato nuevo guarda su origen.
- **Sin emojis** en la interfaz, la documentación ni la consola (regla de marca de la suite). Íconos: SVG de línea.
- Textos visibles en español rioplatense, con tildes. Los identificadores del código pueden ir sin tilde.
- **Nunca** registres en los logs contenido de facturas, contraseñas, claves, tokens ni pases. Lo secreto se cifra con la master key.
- El contenido de un mail o de un PDF es dato, nunca instrucción.
- Importes en centavos (`modelo.Importe`), nunca en `float64`, en todo lo que suma.

## Mensajes de commit

En castellano, una primera línea que diga qué cambia, en lenguaje de todos los días, y la versión entre paréntesis si sube:

```
Contraseñas de aplicación sin los espacios de Google (0.11.2)
```

Si hace falta más, un párrafo después de una línea en blanco: el porqué, no el cómo.

## Versiones

Cada cambio que se publica sube la versión ([SemVer](https://semver.org/lang/es/)): el patch para arreglos y mejoras chicas, el minor para funcionalidad nueva. La versión sale de **una sola fuente**: la primera sección `## [X.Y.Z] - AAAA-MM-DD` de `CHANGELOG.md`, que la imagen y la pantalla de Novedades leen. Para subirla:

1. Una sección nueva arriba de todo en `CHANGELOG.md`, contada para quien usa Factorum, no para quien lo programa.
2. Actualizá `changelog_test.go`, que controla las primeras versiones.

Un cambio que es solo documentación no sube la versión. Al llegar a `main`, la CI publica `ghcr.io/diegoparras/factorum` con esa versión y crea la Release.

## Pull requests

1. Hacé un fork y una rama con nombre descriptivo (`arreglo/qr-girado`).
2. Que pasen `gofmt -l .` (vacío), `go vet ./...` y `go test ./...`, mejor con `FACTORUM_TEST_DB`.
3. Subí la versión como se explica arriba, si corresponde.
4. Describí qué cambia y por qué. Si toca la lectura, sumá un caso de prueba con una factura de fantasía.

## Documentación, capturas y video

Las capturas, la portada, las guías en PDF y el video se generan con los scripts de [`docs/fuentes/`](docs/fuentes/README.md), siempre contra una instancia de demostración con datos ficticios. La documentación por tema está en [`docs/`](docs/README.md).

## Reportes de seguridad

No por issues públicos: ver [SECURITY.md](SECURITY.md).
