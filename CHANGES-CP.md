# Cambios de Contadores+ sobre Factorum

## Propósito

Este fork existe para que Contadores+ integre Factorum como un servicio
aparte, en la sección Compras y Libro IVA. Es la base publicada por
Diego Parras, fijada en una versión ya probada, y la mantiene Cristian
Bernaldez (GitHub: [diablorodrigo](https://github.com/diablorodrigo))
para esa integración.

El proyecto original está en
<https://github.com/diegoparras/factorum> y se distribuye bajo
Apache-2.0. El archivo `LICENSE` se conserva tal como lo publicó el
autor. El aviso de este fork está en `NOTICE`.

«Factorum» es el nombre del proyecto del autor original. Este fork no
reclama esa marca.

## Versión base

- Versión upstream: **v0.11.4**
- Commit: `1ecf0efa5fce583fba4abfd2137a3e9ecc12687f` (`1ecf0ef`)
- Rama de este pin: `cp-v0.11.4`
- Licencia: Apache-2.0

## Política

Las ramas `cp-v*` quedan fijadas a un release de upstream que ya se
probó con Contadores+. El pin apunta a ese tag o commit probado.

Cuando haya cambios propios, cada archivo modificado lleva, en un lugar
visible, un aviso de que fue cambiado, como pide la sección 4(b) de
Apache-2.0. Esos cambios se anotan también en el registro de este
archivo.

Las correcciones de defectos de Factorum se proponen primero en
[diegoparras/factorum](https://github.com/diegoparras/factorum). En este
fork quedan los ajustes que la integración con Contadores+ necesita y
que todavía no están en el release fijado.

Para sincronizar con upstream:

1. Tomar un tag de release de diegoparras/factorum.
2. Probar ese tag con la integración de Contadores+ (Compras y Libro IVA).
3. Si la prueba cierra, crear la rama `cp-v<versión>` apuntando a ese
   commit y registrar aquí la nueva base. Los cambios propios que sigan
   haciendo falta se reaplican sobre esa base, se marcan según la
   sección 4(b) y se documentan en este archivo.

## Registro de cambios

### v0.11.4 (`1ecf0ef`)

Sin cambios de código respecto de v0.11.4.
