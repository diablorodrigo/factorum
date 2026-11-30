'use strict';
// Una IA de mentira para la demostración: imita la lista de modelos de Ollama para que la sección
// IA (visión) de Configuración se vea configurada con un modelo local. No lee ningún comprobante:
// la demo carga todo sin IA.
//
// Uso:  node ia-falsa.js [puerto]      (por defecto 18973; escucha solo en 127.0.0.1)
const http = require('http');

const PUERTO = Number(process.argv[2] || process.env.PUERTO || 18973);
const HOST = process.env.HOST || '127.0.0.1';
const MODELOS = [
  { name: 'qwen3-vl:4b-instruct', model: 'qwen3-vl:4b-instruct', size: 3300000000, capabilities: ['completion', 'vision'] },
  { name: 'gemma4:e4b', model: 'gemma4:e4b', size: 9600000000, capabilities: ['completion', 'vision'] },
  { name: 'qwen2.5:7b', model: 'qwen2.5:7b', size: 4700000000, capabilities: ['completion'] },
];

http.createServer((req, res) => {
  res.setHeader('Content-Type', 'application/json');
  const p = req.url.split('?')[0];
  if (p === '/api/tags') return res.end(JSON.stringify({ models: MODELOS }));
  if (p === '/api/show') return res.end(JSON.stringify({ capabilities: ['completion', 'vision'] }));
  if (p === '/v1/models') return res.end(JSON.stringify({ object: 'list', data: MODELOS.map((m) => ({ id: m.name, object: 'model' })) }));
  res.statusCode = 404;
  res.end(JSON.stringify({ error: 'La IA de la demo no lee comprobantes' }));
}).listen(PUERTO, HOST, () => console.log(`IA de mentira en http://${HOST}:${PUERTO}`));
