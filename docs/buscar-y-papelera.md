# Buscar y la papelera

El buscador de la cabecera (Ctrl+K) y qué pasa cuando se borra algo.

## Buscar

Arriba, en el centro de todas las pantallas, el buscador (**Ctrl+K**, o **Cmd+K** en Mac; en el celular, la lupa). Busca a la vez comprobantes (por número, CUIT del emisor o del cliente, razón social o importe), proveedores con cuántos comprobantes tienen, lotes, ajustes de la configuración (lleva a la sección y resalta el campo) y acciones (Cargar facturas, Libro IVA Digital, Nueva persona...). Se maneja con el teclado: flechas, Enter y Esc. Cada uno ve solo lo de sus clientes, nada de la papelera, y los ajustes solo quien configura. Por API, `GET /api/buscar?q=`.

## Borrar lo que se cargó mal: la papelera

¿Cargaste un lote al cliente equivocado o subiste lo que no era? Nada se borra de golpe:

- **Un lote entero** (admin o superadmin): en **Lotes** (o arriba de sus comprobantes), «Borrar». Para confirmar hay que escribir el nombre del lote (o «lote 12» si no tiene). Si todavía se está procesando, lo que falta se cancela.
- **Comprobantes sueltos** (usuario o más, de sus clientes): en **Comprobantes**, marcá las casillas (o «elegir todos los de esta página») y tocá «Borrar (N)»; o «Borrar» en la revisión de uno. Si a un archivo no le queda ningún comprobante, se va con ellos.
- **Si solo le erraste al cliente**, no hace falta borrar: «Cambiar cliente» en el lote pasa el lote y sus comprobantes al CUIT correcto (con el dígito verificador controlado). Lo que ya se había constatado con ARCA usando el CUIT del cliente viejo como consultante se vuelve a constatar con el nuevo.

Todo va a la **Papelera** (menú Datos): ahí se ve qué se borró, cuándo, quién, de qué lote y cliente, y cuántos días faltan para que se borre para siempre. **Restaurar** lo deja tal cual estaba, con sus estados, correcciones y constatación (lo que había quedado sin procesar se termina de procesar). Mientras está en la papelera no aparece en Comprobantes, Revisar, Resumen, Inicio, las exportaciones, MCP, los chats ni los avisos por mail.

- **Volver a subir** lo que está en la papelera funciona: no cuenta como repetido y se procesa como nuevo. Después no se puede restaurar el viejo (quedarían dos iguales): primero hay que borrar el nuevo.
- **Para siempre:** a los 30 días (Configuración, **Papelera**, de 1 a 365; o `FACTORUM_PAPELERA_DIAS`) Factorum lo borra de verdad, junto con los archivos del disco y de R2 que no use ningún otro lote (el mismo PDF subido dos veces es un solo archivo y se queda mientras alguien lo use). Lo revisa cada hora; mientras corre el pase a R2, los archivos esperan. Un superadmin puede **Vaciar la papelera** o **Borrar ya** algo, escribiendo «borrar» (con la sesión; una clave de API no puede).
- Todo queda en la auditoría: quién borró, restauró, vació o cambió el cliente, y el borrado automático.

Las copias de seguridad de la base llevan lo que está en la papelera: al restaurar una, vuelve a estar en la papelera con su fecha. Ojo: si la copia es de antes de un borrado definitivo, esas filas vuelven pero sus archivos ya no están.

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
