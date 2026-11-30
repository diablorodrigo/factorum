<div align="center">

<img src="docs/media/portada.png" alt="Factorum: cada factura, leída y constatada. En tu servidor." width="100%">

# Factorum

**Las facturas de tus clientes, leídas, controladas y constatadas. En tu servidor.**

Lector self-hosted de facturas y tickets de ARCA para estudios contables: lee el QR, el texto y las fotos, controla como un contador, constata con ARCA a través de Arcanum y arma el Libro IVA Digital. Sin IA obligatoria.

[![Última versión](https://img.shields.io/github/v/release/diegoparras/factorum?label=versi%C3%B3n&color=0b5d6b)](https://github.com/diegoparras/factorum/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/diegoparras/factorum/ci.yml?label=CI)](https://github.com/diegoparras/factorum/actions/workflows/ci.yml)
[![Imagen Docker](https://img.shields.io/badge/imagen-ghcr.io-0b5d6b)](https://github.com/diegoparras/factorum/pkgs/container/factorum)
[![Licencia Apache-2.0](https://img.shields.io/badge/licencia-Apache--2.0-0b5d6b)](LICENSE)

[**Guía de instalación (PDF)**](docs/guias/factorum-guia-instalacion.pdf) · [**Guía de uso (PDF)**](docs/guias/factorum-guia-uso.pdf) · [**Instalalo ya**](#instalalo-en-minutos)

</div>

<div align="center"><a href="docs/media/factorum.mp4"><img src="docs/media/adelanto.gif" alt="Adelanto del video de Factorum: tocalo para ver el video completo" width="100%"></a></div>

<div align="center"><sub>Un adelanto: <b>tocalo para ver Factorum en 60 segundos, con sonido</b> (<a href="docs/media/factorum.mp4">factorum.mp4, 1080p</a>). La música es original y sintetizada, sin samples; tiene tres versiones (heroica, de pulso y emotiva) y se elige al generar el video: <a href="docs/fuentes/README.md#video-y-música">docs/fuentes</a>.</sub></div>

---

## La historia de siempre

Es fin de mes en el estudio. Las facturas de compra de cada cliente llegan como llegan: un mail reenviado con doce adjuntos, un ZIP que se llama `compras_nov_v2`, una foto torcida del ticket de la nafta por WhatsApp, un PDF escaneado al revés.

De cada una hay que sacar fecha, tipo, número, CUIT, razón social, neto, IVA por alícuota, otros tributos y total, y controlar que todo cierre. Después, **constatar el CAE en ARCA, uno por uno**, y fijarse que el emisor no sea apócrifo. Y al final, pasar todo al **Libro IVA Digital**, con su diseño de registro de posiciones fijas, a mano o con una planilla que nadie se anima a tocar.

Pasárselas a un chat con IA parece un atajo, pero tiene tres problemas: los datos del cliente salen de tu compu, el mismo pedido no da siempre lo mismo y, si un inspector pregunta de dónde salió un importe, no hay respuesta.

## Lo que cambia con Factorum

Factorum hace ese trabajo **con código, no con adivinanzas**, en tu servidor. Lee primero lo que firmó ARCA (el QR), después el texto del PDF y, solo si hace falta, el OCR. La IA es el último recurso y es opcional: local, o externa si aceptás por escrito qué pasa con los datos. Cada dato dice de dónde salió y una persona aprueba.

```
  mail · WhatsApp · Telegram · web · ZIP ──►  Factorum  ──►  Arcanum  ──►  ARCA
                                              ├─ 1. QR de ARCA (el dato oficial)
                                              ├─ 2. texto del PDF, controlado contra el QR
                                              ├─ 3. OCR para fotos y tickets
                                              ├─ 4. IA, opcional y último recurso
                                              ├─ controles de contador y constatación (WSCDC y apócrifos)
                                              └─ PostgreSQL + archivos cifrados (disco o R2)
                                                   │
                                                   ▼
                     revisión · Excel y CSV · conciliación · Libro IVA Digital · API · MCP
```

Una factura de «Comprobantes en línea» se resuelve con el QR y el texto en unos **15 ms**. Mil facturas distintas en un ZIP, de punta a punta (subida, cola, Postgres y almacén cifrado), en **27 segundos**, en 4 núcleos y sin IA.

---

## Todo lo que hace

<table>
<tr>
<td width="50%" valign="top">

**Lee solo, sin IA obligatoria**
QR de ARCA, texto del PDF y OCR, en cascada: cada paso corre solo si el anterior no alcanzó. El modelo de visión, si lo prendés, completa campos vacíos y nunca pisa al QR.

</td>
<td width="50%" valign="top">

**Controla como un contador**
Neto más IVA más otros igual al total, IVA contra el neto, dígito verificador del CUIT, letra contra tipo, CAE vigente, fechas, moneda extranjera, duplicados y archivos repetidos.

</td>
</tr>
<tr>
<td valign="top">

**Detecta lo que no cierra**
Si el texto del PDF dice otra cosa que el QR, avisa: puede estar **adulterado**. Con Arcanum, cada comprobante se constata con WSCDC y el emisor se busca en la base de apócrifos.

</td>
<td valign="top">

**Tickets y fotos del celular**
Tique y tique factura de supermercado, estación de servicio, farmacia o bar. Empareja la luz y estira el contraste antes del OCR, y clasifica el gasto por rubro.

</td>
</tr>
<tr>
<td valign="top">

**Conciliación y Libro IVA Digital**
Lo cargado contra Mis Comprobantes: qué coincide, qué tiene diferencias y qué falta pedirle al cliente. Compras, ventas e importaciones listas para «Importar archivos» en ARCA.

</td>
<td valign="top">

**Llega por donde llegue**
Pantalla web (PDF, fotos o un ZIP con cientos), correo (IMAP, Gmail, Cloudflare o proveedores), Telegram, WhatsApp, un webhook para tu bot, la API REST y MCP.

</td>
</tr>
<tr>
<td valign="top">

**Papel de trabajo**
Cada dato guarda su origen: QR, texto, OCR, IA, una persona o Arcanum. Cada corrección queda con el antes, el después, quién y cuándo. Lo borrado espera 30 días en la papelera.

</td>
<td valign="top">

**Hecho para un estudio entero**
Cuatro roles con alcance por cliente, Lockatus para entrar una sola vez, claves de API, el buscador **Ctrl+K** y toda la configuración desde la pantalla, con su guía y su botón Probar.

</td>
</tr>
</table>

## Cómo se ve

| | |
|---|---|
| ![Inicio](docs/media/capturas/inicio.png) | ![Revisión de un comprobante](docs/media/capturas/revision.png) |
| **Inicio.** Lo que hay para revisar, los apócrifos, los posibles adulterados y los últimos lotes. | **Revisión.** El original al lado, los controles arriba y el origen de cada dato. |
| ![Verificar](docs/media/capturas/verificar.png) | ![Conciliación](docs/media/capturas/conciliacion.png) |
| **Verificar.** Subís una factura y te dice si es legal, sin guardar nada. | **Conciliación.** Lo cargado contra lo que ARCA dice que recibió el cliente. |
| ![Libro IVA Digital](docs/media/capturas/libro-iva.png) | ![Configuración](docs/media/capturas/configuracion.png) |
| **Libro IVA Digital.** El mes, sus problemas y el ZIP para importar en ARCA. | **Configuración.** Cada sección con su estado, su guía y su Probar. |
| ![Buscador](docs/media/capturas/buscador.png) | ![Tema oscuro](docs/media/capturas/inicio-oscuro.png) |
| **Buscador.** Ctrl+K desde cualquier pantalla: comprobantes, proveedores, lotes y ajustes. | **Tema oscuro.** Para el cierre de mes que termina tarde. |

<p align="center">
  <img src="docs/media/capturas/celular.png" alt="Factorum en el celular: Inicio" width="250">
  &nbsp;&nbsp;
  <img src="docs/media/capturas/celular-revision.png" alt="Factorum en el celular: revisión de un ticket" width="250">
</p>

<div align="center"><sub>En el celular, también. Datos de demostración ficticios: los CUIT, los CAE y las razones sociales son inventados.</sub></div>

---

## Hermano de Arcanum

Factorum y [Arcanum](https://github.com/diegoparras/arcanum) son parte de la **Suite Escriba**. Arcanum habla con ARCA: firma, factura, baja Mis Comprobantes y constata. Factorum lee lo que el estudio recibe. Cada uno se usa solo; juntos, se completan.

```
                       ┌──────────── pase de la suite / Lockatus ────────────┐
                       ▼                                                     ▼
  facturas recibidas ► Factorum ── constatación, apócrifos, padrón ──► Arcanum ──► ARCA
                          ▲      ◄── Mis Comprobantes (recibidos y emitidos) ──┘
                          └── «Facturas recibidas» y herramientas MCP en Arcanum
```

- **Constatar sin certificados en Factorum.** Factorum le pide a Arcanum que constate cada comprobante con **WSCDC** y busque al emisor en la **base de apócrifos**, y le consulta el **padrón** para el rubro. Usa una clave de Arcanum de rol `lectura`, limitada a los CUIT que constatan: no puede emitir nada aunque se filtre. Los certificados y la firma quedan en Arcanum.
- **Conciliar con Mis Comprobantes.** Arcanum baja los recibidos y los emitidos del portal de ARCA; Factorum los cruza con lo cargado (Conciliación) y arma con los emitidos el libro de ventas.
- **Pasar de una a la otra sin volver a loguearse.** Arriba a la derecha aparece la grilla de la suite. El pase sirve una vez, vence a los 60 segundos y la persona entra con **su** rol en la otra app: venir de la otra no la escala. Contrato: [docs/suite-pase.md](docs/suite-pase.md).
- **Una sola cuenta para todo.** Con **Lockatus**, el inicio de sesión único de la suite (OpenID Connect), cada persona entra con la misma cuenta a Arcanum, a Factorum y a las demás apps.
- **Facturas recibidas en Arcanum.** Con Factorum conectado, Arcanum suma la pestaña «Facturas recibidas» y herramientas MCP para leer y verificar facturas.

Cómo conectarlas, en los dos sentidos: [docs/despliegue.md](docs/despliegue.md#junto-a-arcanum).

---

## Instalalo en minutos

Necesitás un servidor con Docker y, para usarlo desde afuera, un dominio con HTTPS.

```bash
git clone https://github.com/diegoparras/factorum
cd factorum
cp .env.example .env        # completá FACTORUM_DB_PASSWORD y FACTORUM_MASTER_KEY
docker compose up -d
docker compose exec factorum factorum salud   # muestra el código para crear el primer superadmin
```

Factorum queda en el puerto `8095`. Entrás, creás el primer superadmin con el código de un solo uso y el resto (Arcanum, correo, canales, IA, R2, copias) se configura desde la pantalla, sin reiniciar. También corre en **EasyPanel, Coolify, Dokploy y Portainer** con la imagen `ghcr.io/diegoparras/factorum:latest`.

La **[Guía de instalación (PDF)](docs/guias/factorum-guia-instalacion.pdf)** lleva paso a paso del servidor vacío a la primera factura constatada: secretos, Docker y EasyPanel, el primer superadmin, Arcanum, Lockatus, correo, IA, R2 y copias. El detalle está también en [docs/despliegue.md](docs/despliegue.md).

> **Sin servidor también.** `factorum procesar -xlsx compras.xlsx carpeta-con-pdfs/` lee una carpeta o un ZIP y arma el Excel, sin base de datos.

---

## Seguridad y privacidad

- **Por defecto, ninguna IA ve los comprobantes.** La IA es opcional y es el último recurso. Una IA local (Ollama en tu servidor) no saca nada de tu servidor. Una externa no se usa hasta que un superadmin acepta el aviso de a dónde viajan los datos, cuánto tiempo se guardan y si entrenan con ellos; queda registrado quién, cuándo y para qué host, y cada persona lo ve antes de usarla. Detalle: [docs/ia.md](docs/ia.md#ia-y-privacidad).
- **Cifrado antes de salir del proceso.** Los archivos y las copias de la base se guardan comprimidos y cifrados con AES-256-GCM: ni el disco ni el bucket de R2 los ven en claro. Sin la master key no se abren.
- **La configuración secreta también.** Las claves de Arcanum, R2, el modelo, Telegram, el webhook, IMAP, SMTP y el permiso de Google se guardan cifradas y nunca vuelven completas por la API.
- **El mail es dato, nunca instrucción.** Del correo se toman solo los adjuntos; el texto ni se lee ni se guarda. Lo de remitentes desconocidos queda retenido hasta que un admin lo acepta.
- **Roles y alcance por cliente.** Lectura, usuario, admin y superadmin; cada persona y cada clave ve solo sus clientes, en la pantalla, la API y MCP.
- **Sesiones y contraseñas cuidadas.** Contraseñas con argon2id, límite de intentos, sesiones por cookie HttpOnly que vencen a las 12 horas sin uso (y a los 30 días como máximo), protección CSRF y CSP. Las claves de API se guardan por su SHA-256.
- **Todo queda registrado.** Entradas, salidas, personas, claves, configuración (qué cambió, nunca el valor), correcciones, aprobaciones, exportaciones, borrados y pases de la suite.
- **Los logs no llevan contenido.** Ni facturas, ni contraseñas, ni claves, ni tokens, ni pases.

Para reportar una vulnerabilidad, en privado: [SECURITY.md](SECURITY.md).

---

## Referencia

<details>
<summary><b>Documentación por tema</b></summary>

| | |
|---|---|
| [Despliegue](docs/despliegue.md) | Docker Compose, EasyPanel, el primer superadmin, junto a Arcanum y la consola |
| [Configuración](docs/configuracion.md) | La pantalla de Configuración y todas las variables de entorno |
| [Cómo lee](docs/como-lee.md) | La cascada, los controles, la constatación, los tickets y la velocidad |
| [Conciliación y Libro IVA](docs/conciliacion-y-libro-iva.md) | Mis Comprobantes, compras, ventas e importaciones |
| [Buscar y la papelera](docs/buscar-y-papelera.md) | Ctrl+K, borrar, restaurar y el borrado definitivo |
| [Correo](docs/correo.md) · [Canales](docs/canales.md) | IMAP, Gmail, Cloudflare, proveedores, SMTP; Telegram, WhatsApp y webhook |
| [Usuarios y roles](docs/usuarios-y-roles.md) | Roles, claves de API, Lockatus y el pase de la suite |
| [Almacenamiento y copias](docs/almacenamiento-y-copias.md) | R2, el pase del disco a R2 y las copias cifradas |
| [IA](docs/ia.md) | Elegir el modelo y qué pasa con los datos |
| [API](docs/API.md) · [MCP](docs/mcp.md) | La API REST y el servidor MCP |
| [Libro IVA Digital, técnico](docs/libro-iva-digital.md) | El diseño de registro y las fuentes oficiales |
| [Desarrollo](docs/desarrollo.md) | Desde el código, las pruebas y los paquetes |

El índice completo está en [docs/README.md](docs/README.md).

</details>

<details>
<summary><b>Veredictos de la constatación</b></summary>

| Veredicto | Qué significa |
|---|---|
| `valida` | ARCA confirma el comprobante con esos datos |
| `invalida` | ARCA lo rechaza |
| `apocrifa` | El emisor figura en la base de apócrifos |
| `tique_controlado` | Un ticket de controlador fiscal: el CUIT es válido y el emisor no es apócrifo |
| `con_errores` | Hay errores locales, aunque ARCA lo confirme |
| `no_verificable` | No hay Arcanum, faltan datos o ARCA no respondió |

Los tiques no se constatan en ARCA (WSCDC no los cubre): se controla el CUIT y la base de apócrifos.

</details>

<details>
<summary><b>Servidor MCP para asistentes de IA</b></summary>

`POST /mcp` es Streamable HTTP, con una clave de API (cada clave ve solo sus clientes). La pantalla **Conectar** trae los bloques listos para Claude Code y Claude Desktop. Factorum no necesita un LLM, pero uno se le puede conectar así.

| Herramienta | Qué hace |
|---|---|
| `verificar_factura` | Veredicto de legalidad, sin guardar nada |
| `procesar_factura` | Carga y procesa una factura (clave de rol usuario o más) |
| `buscar_comprobantes` · `comprobante` | Busca entre lo cargado; un comprobante con todos sus datos |
| `pendientes_revision` · `estado_lote` | Lo que tiene que mirar una persona; el progreso de un lote |
| `resumen` | Totales por alícuota |
| `conciliar` | Lo cargado de un cliente contra lo que ARCA dice que recibió |
| `libro_iva_resumen` | El resumen y los problemas del Libro IVA Digital de un mes (clave de rol usuario o más) |

Detalle en [docs/mcp.md](docs/mcp.md); la API REST, en [docs/API.md](docs/API.md).

</details>

<details>
<summary><b>Versiones y publicación</b></summary>

Cada push corre `gofmt`, `go vet` y las pruebas con `-race` contra un Postgres de verdad. En `main`, si pasan, se publica la imagen multi-arquitectura (amd64 y arm64) en GHCR como `:latest` y `:X.Y.Z`, con su Release y sus notas. La versión sale de una sola fuente, el [CHANGELOG](CHANGELOG.md): la primera sección `## [X.Y.Z]`. La pantalla la muestra después de cada actualización (menú, **Novedades**).

</details>

---

## Parte de la Suite Escriba

Factorum se usa solo y se potencia con el resto de la suite: **[Arcanum](https://github.com/diegoparras/arcanum)** habla con ARCA, **[Fisherboy](https://github.com/diegoparras/fisherboy)** baja Mis Comprobantes para Arcanum y **Lockatus** da el ingreso único a todas las aplicaciones.

## Contribuir

Los aportes son bienvenidos. [CONTRIBUTING.md](CONTRIBUTING.md) explica cómo correr el proyecto, las pruebas y la convención de commits; [docs/desarrollo.md](docs/desarrollo.md), qué hay en cada paquete.

```bash
go build ./... && go vet ./... && go test ./...
```

## Licencia

[Apache-2.0](LICENSE): podés usarlo, modificarlo y redistribuirlo, también dentro de un producto o servicio propio, con el aviso de copyright y la licencia.

<sub>Factorum es un proyecto independiente, sin relación con ARCA ni respaldo de ARCA. Diego Parras · Suite Escriba.</sub>
