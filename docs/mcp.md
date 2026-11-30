# MCP: Factorum para asistentes de IA

El servidor MCP de Factorum y sus herramientas. La API REST está en [API.md](API.md).

## MCP

`POST /mcp` es Streamable HTTP, con una clave de API (cada clave ve solo sus clientes). La pantalla **Conectar** trae los bloques listos para Claude Code y Claude Desktop. Para un asistente, conviene una clave de rol lectura. Factorum no necesita un LLM, pero uno se le puede conectar así:

| Herramienta | Qué hace |
|---|---|
| `verificar_factura` | Veredicto de legalidad, sin guardar nada |
| `procesar_factura` | Carga y procesa una factura (solo con clave de rol usuario o más) |
| `buscar_comprobantes` | Busca entre lo cargado |
| `comprobante` | Un comprobante con todos sus datos |
| `pendientes_revision` | Lo que tiene que mirar una persona |
| `resumen` | Totales por alícuota |
| `conciliar` | Lo cargado de un cliente contra lo que ARCA dice que recibió |
| `libro_iva_resumen` | El resumen, la presentación y los problemas del Libro IVA Digital de compras, ventas o importaciones de un mes (solo con clave de rol usuario o más) |
| `estado_lote` | Progreso de un lote |

---

[Volver al índice de la documentación](README.md) · [README](../README.md)
