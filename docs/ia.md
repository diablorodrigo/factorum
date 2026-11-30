# La IA en Factorum

Factorum no necesita IA. Si querés que complete lo que el QR, el texto y el OCR no pudieron leer, acá está cómo elegirla y qué pasa con los datos.

## Elegir la IA

La IA es opcional: sin ella, Factorum lee con el QR, el texto del PDF y el OCR, y lo que no pueda leer queda para completar a mano. Si querés que complete lo que falta, en Configuración, **IA (visión)**:

1. **Proveedor**: Ollama (en tu servidor), OpenAI, Anthropic (Claude), Google Gemini, OpenRouter u otro compatible con OpenAI (LM Studio, vLLM, un gateway). La URL se completa sola; se cambia solo en Ollama (si corre en otra máquina) y en «Otro». Con OpenAI elegís también la región, si usás su residencia de datos (hay que habilitarla en el proyecto de OpenAI).
2. **Clave**, si el proveedor la pide (Ollama no). Al lado está el link a dónde se saca.
3. **Modelo**: Factorum le pide la lista al proveedor (desde el servidor, sin guardar nada) y deja los que leen imágenes. Arriba, los **probados por Factorum**. Si el tuyo no está, «Otro modelo…».
4. **Probar** le manda un ticket de prueba con lo que está en pantalla y te dice qué leyó y cuánto tardó. **Guardar** lo aplica sin reiniciar.

**Local o externa.** Una IA **local** (Ollama en tu servidor) no saca los comprobantes de tu servidor, pero sin GPU es lenta y lee menos. Una **externa** es rápida y lee mejor, pero los comprobantes que necesitan IA salen de tu servidor: antes de usarla tenés que aceptar el aviso de qué pasa con los datos (ver [IA y privacidad](ia.md#ia-y-privacidad)).

Lo que midió Factorum (prueba chica del 27/11/2026: 8 tickets de compra, 4 limpios y 4 fotos movidas, con el mismo pedido que hace Factorum; Ollama en un servidor de 4 núcleos sin GPU):

| Modelo | Proveedor | Campos bien leídos | Por imagen |
|---|---|---|---|
| `gpt-6.1-terra` | OpenAI | 56 de 56 (100 %) | ~7 s |
| `gpt-6-luna` | OpenAI | 53 de 56 (95 %) | ~4 s |
| `qwen3-vl:4b-instruct` | Ollama | 44 de 56 (79 %) | ~73 s |
| `gemma4:e4b` | Ollama | 17 de 28 (61 %), en la mitad de la prueba | ~3 min 45 s |

Es una prueba chica: sirve para elegir por dónde empezar, no para prometer un resultado. Con GPU, Ollama tarda mucho menos. La tabla está en `internal/iaproveedor/recomendados.go`.

Las configuraciones de antes (solo con la URL) siguen andando: el proveedor se deduce de la URL. La clave guardada nunca viaja a otro host: si cambiás de proveedor sin escribir una nueva, se borra.

## IA y privacidad

Por defecto **ninguna IA ve los comprobantes**. La IA (visión) es opcional y es el último recurso: solo se usa cuando el QR, el texto del PDF y el OCR no pudieron leer un comprobante completo, y solo si se pide («Usar IA si hace falta» en Verificar o Cargar; en los chats, el correo y MCP, según `FACTORUM_IA_POR_DEFECTO`).

**Qué viaja.** La imagen de la página del comprobante (o su texto) que no se pudo leer, junto con las instrucciones de Factorum. Solo esas páginas, no todo el lote, pero con todo lo que tengan: CUIT, razones sociales, importes y CAE. Lo que la IA leyó queda marcado como «IA» para que una persona lo revise, y Factorum no le manda nada más.

**Local o externa.** Factorum mira el host del endpoint:

| Endpoint | Para Factorum |
|---|---|
| `localhost`, un nombre sin punto (`ollama`, `lmstudio`), `*.internal`, una IP privada | **Local**: las imágenes no salen de tu servidor. No hay aviso, solo el sello. |
| `api.openai.com` y los regionales (`eu.api.openai.com`, `us.`, `au.`, `jp.`, `in.`, `ae.`, `ca.`, `sg.`, `kr.`, `gb.`) | OpenAI (con la región, si es regional). Factorum le manda `"store": false`. |
| `api.anthropic.com` | Anthropic |
| `generativelanguage.googleapis.com` | Google Gemini |
| `openrouter.ai` | OpenRouter: el aviso dice que le pasa cada pedido al proveedor del modelo elegido y que Factorum no tiene datos verificados de sus políticas |
| Cualquier otro | Externo desconocido: el aviso dice que Factorum no conoce sus políticas |

**Una IA externa no se usa sin aceptar el aviso.** Al guardarla en Configuración, IA (visión), aparece el aviso: a dónde viajan los datos, cuánto tiempo se guardan, si entrenan con ellos y qué queda en Factorum, con los datos tomados de las páginas oficiales de cada proveedor el 27/11/2026 y sus links. Para guardarla hay que tocar «Entiendo y quiero usarla»; queda registrado quién lo aceptó, cuándo y para qué host (y en la auditoría, `ia.aviso_aceptado`). Si la IA viene por variables de entorno, Factorum **no la usa** (ni en la pantalla, ni en los chats, ni por mail, ni por MCP) hasta que un superadmin la acepta desde Configuración; el log del arranque lo avisa. Si cambia el host o el texto del aviso, se pide de nuevo.

**Cada persona** ve el mismo aviso la primera vez que va a usar la IA externa («Entendido, usar IA» o «Seguir sin IA»). Se recuerda en la base, por persona y host. Al lado de la casilla «Usar IA si hace falta» está siempre el sello («IA externa: OpenAI» o «Local») y el link «Qué pasa con los datos».

Lo que dice cada proveedor (resumido; el aviso trae los links):

- **OpenAI**: desde el 1/3/2023 lo que se manda a la API no se usa para entrenar ni mejorar sus modelos, salvo que la organización lo habilite. Guarda registros de monitoreo de abuso hasta 30 días (salvo que la ley exija más o sea razonablemente necesario para proteger sus servicios o a terceros). Analiza las imágenes para detectar material de abuso sexual infantil y, si lo detecta, retiene la imagen para revisión manual. La retención cero existe, con aprobación previa de OpenAI. Sin residencia de datos configurada, esa página no dice dónde se procesa; con residencia de datos se elige la región (Estados Unidos, Europa, Australia, Japón, India y Emiratos procesan y guardan en la región; Canadá, Singapur, Corea del Sur y Reino Unido solo guardan) y se usa el dominio regional.
- **Anthropic**: borra lo que recibe y lo que genera dentro de los 30 días, salvo servicios con retención que controla el cliente, otro acuerdo (como retención cero) o lo necesario para su política de uso o la ley; lo marcado por violar la política de uso, hasta 2 años (y las puntuaciones de seguridad, hasta 7). Por defecto no entrena con lo que se manda por la API, salvo que se le envíe feedback.
- **Google Gemini**: con el plan pago (proyecto de Cloud con facturación activa) no usa lo que se manda para mejorar sus productos; **con el plan gratuito, sí**. Guarda lo que se manda «por un tiempo limitado», solo para detectar abusos, sin decir cuántos días, y puede guardarlo de forma transitoria o en caché en cualquier país donde tenga instalaciones. Usá una clave de un proyecto con facturación.

Estos datos pueden cambiar: revisalos en las páginas de cada proveedor antes de usarlo con datos sensibles. Por consola, `factorum procesar -ia` no tiene dónde guardar la aceptación: pedir `-ia` es la decisión de quien lo corre, y avisa a dónde van los datos.

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
