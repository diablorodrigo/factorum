'use strict';
// Carga la demostración en un Factorum recién creado (base vacía): el primer superadmin, la
// configuración (Arcanum y la IA de mentira, todo local), las personas de los cuatro roles, los
// lotes de los tres clientes, el Libro IVA de octubre presentado, algo en la papelera y una copia.
//
// Uso:  node demo.js <URL de Factorum> <carpeta de datos de Factorum> <carpeta de comprobantes>
//       (las URL de Arcanum y la IA de mentira, con ARCANUM_FALSO e IA_FALSA; la que ve el navegador,
//       con URL_PUBLICA si no es la misma)
const fs = require('fs');
const path = require('path');
const D = require('./datos');

const B = (process.argv[2] || 'http://localhost:18970').replace(/\/$/, '');
const DATOS = process.argv[3];
const CBTES = process.argv[4] || path.join(__dirname, 'comprobantes');
const ARCANUM = process.env.ARCANUM_FALSO || 'http://127.0.0.1:18972';
const IA = process.env.IA_FALSA || 'http://127.0.0.1:18973';
const PUBLICA = process.env.URL_PUBLICA || B;
const CLAVE = 'Demo-Factorum-2026';
const SUPER = { email: 'valeria@estudio.example', nombre: 'Valeria Ríos' };
const PERSONAS = [
  { email: 'martin@estudio.example', nombre: 'Martín Acosta', rol: 'admin', cuits: [] },
  { email: 'julieta@estudio.example', nombre: 'Julieta Paz', rol: 'usuario', cuits: [D.CLIENTES.espiga.cuit, D.CLIENTES.tornillo.cuit] },
  { email: 'tomas@estudio.example', nombre: 'Tomás Ibarra', rol: 'lectura', cuits: [D.CLIENTES.quiroga.cuit] },
];

let cookie = '';
async function pedir(metodo, ruta, cuerpo, { form = false, cookieDe = null } = {}) {
  const h = { 'X-Factorum': '1', Origin: B };
  const c = cookieDe === null ? cookie : cookieDe;
  if (c) h.Cookie = c;
  let body = cuerpo;
  if (cuerpo && !form) { h['Content-Type'] = 'application/json'; body = JSON.stringify(cuerpo); }
  const r = await fetch(B + ruta, { method: metodo, headers: h, body });
  const sc = r.headers.get('set-cookie');
  if (sc && cookieDe === null) cookie = sc.split(';')[0];
  const t = await r.text();
  let j; try { j = JSON.parse(t); } catch { j = t; }
  if (r.status >= 400) throw new Error(`${metodo} ${ruta}: ${r.status} ${typeof j === 'string' ? j.slice(0, 200) : j.error}`);
  return j;
}
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

async function lote(nombre, cliente, archivos, { constatar = true } = {}) {
  const fd = new FormData();
  fd.append('nombre', nombre);
  fd.append('cliente_cuit', cliente);
  fd.append('constatar', String(constatar));
  fd.append('ia', 'false');
  for (const a of archivos) {
    const tipo = a.endsWith('.pdf') ? 'application/pdf' : 'image/jpeg';
    fd.append('archivos', new Blob([fs.readFileSync(path.join(CBTES, a))], { type: tipo }), a);
  }
  const r = await pedir('POST', '/api/lotes', fd, { form: true });
  const id = r.lote.id;
  for (let i = 0; i < 240; i++) {
    const l = await pedir('GET', `/api/lotes/${id}`);
    const x = l.lote || l;
    if (x.estado === 'terminado' && !(x.constatando > 0)) break;
    await esperar(500);
  }
  await esperar(1200); // la constatación termina en segundo plano
  console.log(`  lote ${id}: ${nombre} (${archivos.length} archivos)`);
  return id;
}

async function comprobantes(q) {
  return (await pedir('GET', `/api/comprobantes?limite=500&${q}`)).comprobantes;
}

(async () => {
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch(B + '/healthz')).ok) break; } catch { /* todavía no */ }
    await esperar(500);
  }
  const codigo = fs.readFileSync(path.join(DATOS, 'codigo-arranque.txt'), 'utf8').trim();
  await pedir('POST', '/api/arranque', { codigo, email: SUPER.email, nombre: SUPER.nombre, clave: CLAVE });
  if (!cookie) await pedir('POST', '/api/sesion', { email: SUPER.email, clave: CLAVE });
  console.log('superadmin:', SUPER.email);

  // Configuración: todo local. Correo, canales, Lockatus y R2 quedan sin configurar.
  await pedir('PUT', '/api/configuracion', { cambios: {
    'general.nombre': 'Estudio Demo',
    'general.constatar_por_defecto': true,
    'arcanum.url': ARCANUM,
    'arcanum.url_publica': ARCANUM,
    'arcanum.api_key': 'ark_demo_' + 'x'.repeat(40),
    'arcanum.cuit_consultante': D.ESTUDIO.cuit,
    'ia.proveedor': 'ollama',
    'ia.url': IA + '/v1',
    'ia.modelo': 'qwen3-vl:4b-instruct',
    'copias.activo': true,
    'papelera.dias': 30,
    'clientes.canales': { '@laespigadorada.example': D.CLIENTES.espiga.cuit, '@eltornillofeliz.example': D.CLIENTES.tornillo.cuit, '5490000000000': D.CLIENTES.quiroga.cuit },
  } });
  console.log('configuración guardada');

  // Personas de los cuatro roles, con la contraseña de la demo.
  for (const p of PERSONAS) {
    const r = await pedir('POST', '/api/usuarios', { email: p.email, nombre: p.nombre, rol: p.rol, cuits: p.cuits.length ? p.cuits : null });
    const temporal = r.clave_temporal;
    const h = { 'X-Factorum': '1', Origin: B, 'Content-Type': 'application/json' };
    const s = await fetch(B + '/api/sesion', { method: 'POST', headers: h, body: JSON.stringify({ email: p.email, clave: temporal }) });
    const suya = (s.headers.get('set-cookie') || '').split(';')[0];
    await pedir('POST', '/api/sesion/clave', { actual: temporal, nueva: CLAVE }, { cookieDe: suya });
    console.log(`persona: ${p.email} (${p.rol})`);
  }

  const de = (l) => D.FACTURAS.filter((f) => f.lote === l && f.archivo).map((f) => f.archivo);
  const { espiga, tornillo, quiroga } = D.CLIENTES;

  // Octubre de la panadería, y su Libro IVA de compras presentado.
  await lote('Compras octubre · La Espiga Dorada', espiga.cuit, de('oct'));
  const zip = await fetch(`${B}/api/libro-iva/archivos.zip?cliente=${espiga.cuit}&periodo=2026-10&libro=compras`, { headers: { Cookie: cookie, 'X-Factorum': '1' } });
  console.log('Libro IVA de octubre presentado:', zip.status);

  // Noviembre.
  await lote('Compras noviembre · La Espiga Dorada', espiga.cuit, de('nov'));
  await lote('Noviembre · El Tornillo Feliz', tornillo.cuit, [...de('tornillo'), 'despacho-26099IC04900123Z.pdf']);
  await lote('Gastos de noviembre · Mariana Quiroga', quiroga.cuit,
    ['ticket-super-ceferino.jpg', 'ticket-combustible-tilos.jpg', 'ticket-farmacia-sanjorge.jpg', 'fernandez-81-foto.jpg', 'nube-7790.pdf']);

  // Revisión: lo que está bien se aprueba; una corrección a mano queda registrada.
  const nov = await comprobantes(`cliente=${espiga.cuit}`);
  let aprobados = 0;
  for (const c of nov) {
    if (c.estado === 'ok' && aprobados < 7) { await pedir('PATCH', `/api/comprobantes/${c.id}`, { campos: {}, aprobar: true }); aprobados++; }
  }
  console.log(`aprobados: ${aprobados}`);

  // Un lote cargado al cliente equivocado: va a la papelera.
  const err = await lote('Escaneos sueltos (cliente equivocado)', tornillo.cuit, ['fernandez-81.pdf'], { constatar: false });
  await pedir('DELETE', `/api/lotes/${err}`);
  console.log('lote a la papelera');

  // Una copia de seguridad para que la lista no esté vacía.
  await pedir('POST', '/api/copias', {});
  // La URL pública va al final: desde ahí, Factorum controla que los pedidos vengan de esa dirección.
  await pedir('PUT', '/api/configuracion', { cambios: { 'general.url_publica': PUBLICA } });
  console.log(`\nListo. Entrá a ${PUBLICA} con ${SUPER.email} / ${CLAVE}`);
})().catch((e) => { console.error(e.message || e); process.exit(1); });
