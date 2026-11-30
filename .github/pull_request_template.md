## Qué cambia

<!-- Una o dos líneas: qué hace este PR y por qué. -->

## Cómo se verificó

<!-- Pruebas nuevas, pasos manuales y, si toca la lectura, con qué factura de fantasía se probó. -->

## Lista de control

- [ ] `gofmt -l .` sale vacío y pasan `go vet ./...` y `go test ./...` (mejor con `FACTORUM_TEST_DB`).
- [ ] Si se publica, hay una sección nueva en `CHANGELOG.md` y `changelog_test.go` está al día.
- [ ] El mensaje de commit sigue la convención de [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md#mensajes-de-commit).
- [ ] No hay facturas reales, CUIT de clientes, claves ni secretos en el código, las pruebas ni los logs.
- [ ] Los textos nuevos de la pantalla están en castellano, con tildes y sin emojis.
