'use strict';
// Un Arcanum de mentira para la demostración: contesta lo que Factorum le pide a Arcanum con los
// datos inventados de datos.js, sin hablar nunca con ARCA.
//
//   GET  /api/health                         versión
//   GET  /api/tenants                        el CUIT consultante (para «Probar»)
//   POST /api/constatacion                   WSCDC: válida, salvo la del CAE inventado; y apócrifos
//   GET  /api/apoc/:cuit                     base de apócrifos
//   GET  /api/padron/a5/:cuit                razón social y actividad principal
//   GET  /api/mis-comprobantes/:cuit/recibidos   lo que ARCA dice que recibió el cliente
//   GET  /api/mis-comprobantes/:cuit/emitidos    las ventas del cliente
//   POST /api/suite/pase                     el pase para «abrir Arcanum» (vuelve a esta misma página)
//   GET  /suite/entrar                       una página que dice que esto es una demo
//
// Uso:  node arcanum-falso.js [puerto]      (por defecto 18972; escucha solo en 127.0.0.1)
const http = require('http');
const D = require('./datos');

const PUERTO = Number(process.argv[2] || process.env.PUERTO || 18972);
const HOST = process.env.HOST || '127.0.0.1';
const PROV = Object.fromEntries(Object.values(D.PROVEEDORES).map((p) => [p.cuit, p]));
const CLI = Object.fromEntries(Object.values(D.CLIENTES).map((c) => [c.cuit, c]));
const COMP = Object.fromEntries(Object.values(D.COMPRADORES).map((c) => [c.cuit, c]));
const APOCRIFOS = new Set(Object.values(D.PROVEEDORES).filter((p) => p.apocrifo).map((p) => p.cuit));
const INVALIDO = new Set(D.FACTURAS.filter((f) => f.invalida).map((f) => D.cae(f)));

const COBERTURA = {
  sincronizado: true, cubre: true, rangos: [{ desde: '2026-01-01', hasta: '2026-11-29' }], faltan: [],
  ultimaSincronizacion: { corrida: 42, terminada: '2026-11-30T09:14:00.000Z', desde: '2026-01-01', hasta: '2026-11-29', cantidad: 0 },
  ultimaCorrida: null, enCurso: null, credencial: true, sincronizarDiaria: true,
};

function recibidos(cuit, desde, hasta) {
  return D.FACTURAS.filter((f) => D.CLIENTES[f.cliente].cuit === cuit && !f.invalida && !D.PROVEEDORES[f.emisor].apocrifo && f.fecha >= desde && f.fecha <= hasta)
    .map((f) => {
      const imp = D.importes(f);
      const p = D.PROVEEDORES[f.emisor];
      return {
        fecha: f.fecha, cbteTipo: f.tipo, puntoVenta: f.pv, numeroDesde: f.numero, numeroHasta: f.numero, cae: D.cae(f), docTipo: 80,
        cuitEmisor: p.cuit, emisor: p.razonSocial, moneda: f.dolares ? 'DOL' : 'PES', tipoCambio: f.dolares ? f.dolares[1] : 1,
        netoGravado: imp.neto, noGravado: 0, exento: 0, iva: imp.iva, total: f.arcaTotal || f.noCierra || imp.total, emisorApocrifo: false,
      };
    });
}

function emitidos(cuit, desde, hasta) {
  if (cuit !== D.CLIENTES.espiga.cuit) return [];
  return D.VENTAS.filter(([fecha]) => fecha >= desde && fecha <= hasta).map(([fecha, tipo, pv, numero, comprador, alics]) => {
    const alicuotas = alics.map(([neto, id]) => ({ id, netoGravado: neto, iva: D.r2(neto * D.PCT[id]) }));
    const neto = D.r2(alicuotas.reduce((s, a) => s + a.netoGravado, 0));
    const iva = D.r2(alicuotas.reduce((s, a) => s + a.iva, 0));
    const c = comprador ? D.COMPRADORES[comprador] : null;
    return {
      fecha, cbteTipo: tipo, puntoVenta: pv, numeroDesde: numero, numeroHasta: numero, cae: '7650' + String(numero).padStart(10, '0'),
      docTipo: c ? 80 : 99, docNro: c ? c.cuit : '0', receptor: c ? c.nombre : 'CONSUMIDOR FINAL', moneda: 'PES', tipoCambio: 1,
      netoGravado: neto, noGravado: 0, exento: 0, iva, otrosTributos: 0, total: D.r2(neto + iva), alicuotas,
      fuenteAlicuotas: 'mis_comprobantes', desgloseDistinto: false, tributos: [], emisionArcanum: false, fechaVtoPago: '',
    };
  });
}

function padron(cuit) {
  const p = PROV[cuit];
  if (p) {
    const act = p.actividad ? { idActividad: p.actividad[0], descripcionActividad: p.actividad[1], orden: 1 } : undefined;
    return { datosGenerales: { razonSocial: p.razonSocial }, datosRegimenGeneral: act ? { actividad: [act] } : undefined };
  }
  const c = CLI[cuit] || COMP[cuit];
  return { datosGenerales: { razonSocial: c ? c.nombre : 'CONTRIBUYENTE DE DEMOSTRACION' } };
}

function responder(res, status, cuerpo) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(cuerpo));
}

http.createServer((req, res) => {
  let cuerpo = '';
  req.on('data', (c) => { cuerpo += c; });
  req.on('end', () => {
    const u = new URL(req.url, 'http://arcanum-falso');
    const p = u.pathname;
    const partes = p.split('/');
    if (p === '/api/health') return responder(res, 200, { ok: true, service: 'arcanum', version: '2.4.1', demo: true });
    if (p === '/api/tenants') return responder(res, 200, { ok: true, tenants: [{ cuit: D.ESTUDIO.cuit, nombre: D.ESTUDIO.nombre }] });
    if (p === '/api/constatacion' && req.method === 'POST') {
      const b = JSON.parse(cuerpo || '{}');
      const resultados = (b.items || []).map((it) => {
        const valido = !INVALIDO.has(String(it.cae));
        return {
          valido, resultado: valido ? 'A' : 'R',
          observaciones: valido ? [] : [{ code: 602, message: 'No existe en las bases de ARCA un comprobante autorizado con esos datos.' }],
          apoc: { consultado: true, esApocrifo: APOCRIFOS.has(String(it.cuitEmisor)) },
        };
      });
      return responder(res, 200, { ok: true, constatacion: { resultados } });
    }
    if (partes[2] === 'apoc') {
      const cuit = partes[3];
      const apo = APOCRIFOS.has(cuit);
      return responder(res, 200, { ok: true, cuit, esApocrifo: apo, codigo: apo ? 1 : null, descripcion: apo ? 'Facturas apócrifas (demo)' : null, fechaCondicion: apo ? '2026-09-15' : null });
    }
    if (partes[2] === 'padron' && partes[3] === 'a5') return responder(res, 200, { ok: true, datos: padron(partes[4]) });
    if (partes[2] === 'mis-comprobantes' && (partes[4] === 'recibidos' || partes[4] === 'emitidos')) {
      const cuit = partes[3];
      const desde = u.searchParams.get('desde') || '2026-01-01';
      const hasta = u.searchParams.get('hasta') || '2026-12-31';
      const cbs = partes[4] === 'recibidos' ? recibidos(cuit, desde, hasta) : emitidos(cuit, desde, hasta);
      // La demo dice que Arcanum ya bajó todo el período pedido.
      const cob = { ...COBERTURA, rangos: [{ desde: desde < '2026-01-01' ? desde : '2026-01-01', hasta }],
        ultimaSincronizacion: { ...COBERTURA.ultimaSincronizacion, hasta, cantidad: cbs.length } };
      return responder(res, 200, { ok: true, cuit, desde, hasta, total: cbs.length, tope: 20000, truncado: false, cobertura: cob, comprobantes: cbs });
    }
    if (p === '/api/suite/pase' && req.method === 'POST') {
      return responder(res, 200, { ok: true, url: `http://${req.headers.host}/suite/entrar?pase=demo`, vence: 60 });
    }
    if (p === '/suite/entrar') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end('<!doctype html><meta charset="utf-8"><title>Arcanum (demo)</title><body style="font-family:Inter,sans-serif;display:grid;place-items:center;height:100vh;margin:0;background:#101a3a;color:#fff"><div style="text-align:center"><h1>Arcanum</h1><p>Esta es la demostración: acá se abriría tu Arcanum, sin volver a loguearte.</p></div>');
    }
    responder(res, 404, { ok: false, error: 'No existe en el Arcanum de la demo' });
  });
}).listen(PUERTO, HOST, () => console.log(`Arcanum de mentira en http://${HOST}:${PUERTO}`));
