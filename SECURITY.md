# Política de seguridad

## Reportar una vulnerabilidad

Si encontrás una vulnerabilidad en Factorum, **no abras un issue público**. Reportala de forma
privada por una de estas vías:

- GitHub → pestaña **Security** → *Report a vulnerability* (Private Vulnerability Reporting).
- O por correo al mantenedor.

Incluí, si podés: descripción, pasos para reproducir, impacto y versión afectada (menú → Acerca de,
o `factorum version`). Te respondemos a la brevedad y coordinamos la divulgación una vez que haya
un arreglo. No mandes facturas, CUIT ni datos reales de clientes: con un ejemplo inventado alcanza.

## Buenas prácticas al desplegar

Factorum guarda comprobantes de terceros: datos fiscales e importes de los clientes del estudio. En
producción:

- Definí **siempre** `FACTORUM_MASTER_KEY` (cifra los archivos, las copias de la base y la
  configuración secreta) y guardala **fuera del servidor**. Sin ella no se abre nada, tampoco las
  copias.
- Serví la app **detrás de HTTPS** (proxy inverso) y cargá la URL pública con `https://`: así la
  cookie de sesión sale con `Secure`. Factorum no termina TLS.
- No expongas el puerto de Postgres y usá una contraseña propia (`FACTORUM_DB_PASSWORD`).
- Usá roles: `lectura` y `usuario` para el día a día, `superadmin` solo para administrar, y asigná
  a cada persona y a cada clave de API solo los clientes que le tocan.
- Para conectar Arcanum, una clave de Arcanum de rol `lectura` limitada a los CUIT que constatan;
  nunca la clave maestra.
- Una IA externa saca de tu servidor las páginas que necesitan IA: leé el aviso antes de aceptarla
  (Configuración, IA). Por defecto, ninguna IA ve los comprobantes.
- Activá las copias de seguridad (mejor en R2 que en el mismo disco) y bajá una de vez en cuando.

## Alcance

Factorum no está afiliado ni respaldado por ARCA. Es software self-hosted: la seguridad de la
instancia (red, secretos, copias) es responsabilidad de quien la opera.
