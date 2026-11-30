# Configuración

Qué se configura desde la pantalla, qué variables de entorno hacen falta y cuáles ganan sobre la pantalla. La lista completa y comentada está en [.env.example](../.env.example).

## Configuración

Hacen falta solo tres variables de entorno; todo lo demás se configura desde la pantalla **Configuración** (superadmin). Arriba dice cuántas secciones están listas y deja ver solo las **Pendientes**; a la izquierda, el índice por grupos (Instalación, Suite Escriba, Correo, Canales, Inteligencia, Datos) con el estado de cada una: **lista**, **falta configurar** (con el motivo) o **apagada**, porque es opcional (Lockatus, Telegram, WhatsApp, Webhook, Clientes y canales, IA, R2 y los avisos; el correo entrante, si se apaga a propósito). Cada sección tiene **Probar** y una **Guía** con el paso a paso. Hay un solo guardado: la barra de abajo junta los cambios de todas las secciones y los guarda juntos (si uno está mal, lo marca y no guarda nada); al salir con cambios sin guardar, avisa. Al guardar, se aplica sin reiniciar (Arcanum, el modelo de visión, el almacén, Telegram, WhatsApp, el webhook y el correo). En el celular, cada sección se abre en su pantalla.

| Variable | Para qué |
|---|---|
| `FACTORUM_DATABASE_URL` | Postgres (obligatoria) |
| `FACTORUM_MASTER_KEY` | Obligatoria. Cifra los archivos y la configuración secreta (AES-256-GCM). Guardala fuera del servidor |
| `FACTORUM_PUERTO` | Puerto (por defecto 8095) |

Si una variable de configuración está puesta, **gana**: en la pantalla el campo aparece bloqueado con «fijado por el servidor (variable X)». Las que se pueden poner son estas (ver [.env.example](../.env.example)):

| Variable | Para qué |
|---|---|
| `FACTORUM_URL_PUBLICA`, `FACTORUM_NOMBRE` | La dirección que ve el navegador (cookies seguras y suite) y el nombre de la instalación |
| `FACTORUM_PROXIES` | Opcional: IPs o redes de tus proxies inversos, separadas por coma (por ejemplo `172.18.0.2,10.0.0.0/8`). Sin esto se le cree solo al proxy que conecta desde una IP privada; ponelo si hay más de uno en cadena (Cloudflare y Caddy, por ejemplo) |
| `FACTORUM_API_KEY` / `FACTORUM_API_KEY_LECTURA` | Claves del entorno: de rol usuario (la que usa Arcanum) y de lectura. Las demás claves se crean en **Claves de API** |
| `FACTORUM_API_KEY_SUITE_TOPE` | Habilita `FACTORUM_API_KEY` para abrir sesiones desde Arcanum, con ese rol tope (`lectura`, `usuario`, `admin` o `superadmin`) |
| `FACTORUM_SUITE_CREAR_USUARIOS` | Crear la cuenta de quien llega desde otra app de la suite (por defecto, sí) |
| `FACTORUM_OIDC_ISSUER`, `FACTORUM_OIDC_CLIENT_ID`, `FACTORUM_OIDC_CLIENT_SECRET`, `FACTORUM_OIDC_SCOPE`, `FACTORUM_OIDC_ROLE_CLAIM`, `FACTORUM_OIDC_DEFAULT_ROLE`, `FACTORUM_OIDC_CREAR_USUARIOS`, `FACTORUM_OIDC_SOLO` | Inicio de sesión único con Lockatus (ver [Lockatus](usuarios-y-roles.md#lockatus-inicio-de-sesión-único)) |
| `FACTORUM_LOGIN_LOCAL` | Salida de emergencia: `1` vuelve a dejar entrar con email y contraseña aunque esté «Solo se entra con Lockatus». Solo por el entorno |
| `FACTORUM_IA_POR_DEFECTO`, `FACTORUM_CONSTATAR_POR_DEFECTO` | Lo que viene marcado al cargar |
| `FACTORUM_R2_*` | R2 o cualquier S3. Sin esto, guarda en disco (`/data`) |
| `FACTORUM_COPIAS`, `FACTORUM_COPIAS_HORA`, `FACTORUM_COPIAS_DIARIAS`, `FACTORUM_COPIAS_MENSUALES` | Copia diaria de la base (por defecto sí, a las 03:30, 14 diarias y 12 mensuales) |
| `FACTORUM_PAPELERA_DIAS` | Días que queda lo borrado en la papelera antes del borrado definitivo (1 a 365, por defecto 30) |
| `FACTORUM_IA_PROVEEDOR`, `LLM_API_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` | Modelo de visión compatible con OpenAI. Mejor elegirlo en la pantalla, de una lista (ver [Elegir la IA](ia.md#elegir-la-ia)). El proveedor es `ollama`, `openai`, `anthropic`, `gemini`, `openrouter` u `otro`; sin él, sale de la URL. Una IA externa no se usa hasta que un superadmin acepta su aviso en la pantalla |
| `ARCANUM_URL`, `ARCANUM_URL_PUBLICA`, `ARCANUM_API_KEY`, `ARCANUM_CUIT_CONSULTANTE` | Constatación, apócrifos, padrón y el pase de la suite |
| `FACTORUM_TELEGRAM_TOKEN`, `FACTORUM_TELEGRAM_PERMITIDOS` | Bot de Telegram |
| `FACTORUM_WHATSAPP`, `FACTORUM_WHATSAPP_PERMITIDOS` | WhatsApp como dispositivo vinculado |
| `FACTORUM_WEBHOOK_TOKEN`, `FACTORUM_WEBHOOK_SALIDA_URL` | Webhook genérico (secretaria, Evolution API, n8n) |
| `FACTORUM_CANAL_CLIENTES` | Qué cliente es cada remitente de chat o de mail (`5491155550000=20222222223,@cliente.com.ar=30711111111`) |
| `FACTORUM_CORREO_*`, `FACTORUM_IMAP_*`, `FACTORUM_CLOUDFLARE_SECRETO`, `FACTORUM_MAILGUN_SIGNING_KEY`, `FACTORUM_GOOGLE_*`, `FACTORUM_GMAIL_*` | Correo entrante (ver [.env.example](../.env.example)) |
| `FACTORUM_SMTP_*` | Correo saliente |
| `FACTORUM_AVISO_*` | Avisos por mail |
| `FACTORUM_WORKERS` | Documentos en paralelo (por defecto, los núcleos) |

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
