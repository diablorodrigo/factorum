'use strict';
// Arma los comprobantes de la demostración a partir de datos.js:
//
//   - las facturas en PDF, con el modelo «ARCA» de Arcanum (copia de Comprobantes en línea, con su
//     QR), igual que scripts/fixtures.js;
//   - una factura fotografiada con el celular (torcida, con sombra y ruido);
//   - tickets de controlador fiscal fotografiados;
//   - un despacho de importación en PDF con texto.
//
// Requisitos: el repositorio de Arcanum al lado (o ARCANUM_DIR) con sus dependencias instaladas,
// Playwright con Chromium y pdftoppm (poppler).
//
// Uso:  node docs/fuentes/demo/generar.js <carpeta de salida>
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const D = require('./datos');

const RAIZ = path.resolve(__dirname, '..', '..', '..');
const ARCANUM = process.env.ARCANUM_DIR || path.join(RAIZ, '..', 'arcanum');
const OUT = path.resolve(process.argv[2] || path.join(RAIZ, 'docs', 'fuentes', 'demo', 'comprobantes'));
fs.mkdirSync(OUT, { recursive: true });

process.env.ARCANUM_API_KEY = process.env.ARCANUM_API_KEY || 'x'.repeat(48);
process.env.ARCANUM_MASTER_KEY = process.env.ARCANUM_MASTER_KEY || '0'.repeat(64);
// Adulterada: el QR conserva el total que autorizó ARCA (raw.qrImporte) y el texto muestra otro.
const comun = require(path.join(ARCANUM, 'src/services/pdfComun.js'));
const qrOriginal = comun.qrUrl;
comun.qrUrl = (cmp) => qrOriginal(cmp.raw && cmp.raw.qrImporte ? { ...cmp, importe_total: cmp.raw.qrImporte } : cmp);
const { generar } = require(path.join(ARCANUM, 'src/services/pdfArca.js'));
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const ar = (n) => n.toLocaleString('es-AR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function comprobante(f) {
  const cli = D.CLIENTES[f.cliente];
  const imp = D.importes(f);
  const raw = { concepto: f.concepto || 1, receptorNombre: cli.nombre, condicionIvaReceptor: cli.cond, receptorDomicilio: cli.domicilio };
  if (f.concepto === 2) {
    const [a, m] = f.fecha.split('-');
    const prev = new Date(Date.UTC(Number(a), Number(m) - 2, 1));
    const fin = new Date(Date.UTC(Number(a), Number(m) - 1, 0));
    Object.assign(raw, { fechaServicioDesde: prev.toISOString().slice(0, 10), fechaServicioHasta: fin.toISOString().slice(0, 10), fechaVtoPago: f.fecha });
  }
  let total = imp.total;
  if (f.tipo !== 11) {
    Object.assign(raw, { importeNeto: imp.neto, importeIva: imp.iva, alicuotasIva: imp.alicuotas, importeTributos: imp.tributos || undefined });
    raw.items = f.items.map(([descripcion, neto, id]) => ({ descripcion, cantidad: 1, precioUnitario: neto, subtotal: neto, alicuotaIva: id }));
  }
  if (f.dolares) Object.assign(raw, { moneda: f.dolares[0], cotizacion: f.dolares[1] });
  if (f.noCierra) total = f.noCierra;
  if (f.adulterada) {
    raw.qrImporte = imp.total;
    total = D.r2(imp.total * f.adulterada);
    raw.importeNeto = D.r2(imp.neto * f.adulterada);
    raw.importeIva = D.r2(imp.iva * f.adulterada);
    raw.alicuotasIva = imp.alicuotas.map((a) => ({ ...a, baseImp: D.r2(a.baseImp * f.adulterada), importe: D.r2(a.importe * f.adulterada) }));
    raw.items = raw.items.map((it) => ({ ...it, precioUnitario: D.r2(it.precioUnitario * f.adulterada), subtotal: D.r2(it.subtotal * f.adulterada) }));
  }
  const vto = new Date(f.fecha + 'T12:00:00Z');
  vto.setUTCDate(vto.getUTCDate() + 10);
  return {
    cuit: D.PROVEEDORES[f.emisor].cuit, punto_venta: f.pv, tipo_cbte: f.tipo, numero: f.numero, fecha: f.fecha,
    importe_total: total, doc_tipo: 80, doc_nro: cli.cuit, cae: D.cae(f), cae_vto: vto.toISOString().slice(0, 10), raw,
  };
}

// ---------- Tickets de controlador fiscal (como scripts/tickets.js, con datos de la demo) ----------
const lr = (izq, der, w) => izq + ' '.repeat(Math.max(1, w - izq.length - der.length)) + der;
const centro = (s, w) => ' '.repeat(Math.max(0, Math.floor((w - s.length) / 2))) + s;
const linea = (w) => '-'.repeat(w);
const TICKETS = [
  { nombre: 'ticket-super-ceferino', mm: 80, giro: -1.6, lineas: (w) => [
    centro('DON CEFERINO', w), centro('SUPERMERCADOS DON CEFERINO S.A.', w), centro('Bv. de los Sauces 900 - Ciudad Demo', w),
    centro('C.U.I.T. Nro.: 30-87878787-7', w), centro('IVA RESPONSABLE INSCRIPTO', w), linea(w),
    'TIQUE FACTURA B Nro 0006-00031877', lr('Fecha: 16/11/2026', 'Hora: 18:22:41', w), 'A CONSUMIDOR FINAL', linea(w),
    lr('YERBA MATE 1KG (21,00)', '6.200,00', w), lr('CAFE MOLIDO 500G (21,00)', '9.850,00', w), lr('AZUCAR 1KG (10,50)', '1.480,00', w),
    lr('LECHE ENTERA 1L (10,50)', '2.300,00', w), 'SERVILLETAS PAPEL (21,00)', lr('  3 x 1.390,00', '4.170,00', w), linea(w),
    lr('SUBTOTAL', ar(24000), w), lr('NETO GRAVADO', ar(20131.55), w), lr('IVA 21,00%', ar(3509.26), w), lr('IVA 10,50%', ar(359.19), w), '',
    lr('TOTAL', '$ ' + ar(24000), w), '', lr('TARJETA DEBITO', ar(24000), w), linea(w), centro('GRACIAS POR SU COMPRA', w), lr('CAJA 02', 'P.V. 0006', w)] },
  { nombre: 'ticket-combustible-tilos', mm: 58, giro: 1.8, lineas: (w) => [
    centro('LOS TILOS', w), centro('ESTACION DE SERVICIO', w), centro('LOS TILOS S.R.L.', w), centro('Ruta 99 Km 40 - Demo', w),
    'CUIT: 30-89898989-1', 'IVA RESPONSABLE INSCRIPTO', linea(w), centro('TIQUE', w), 'P.V. Nro.: 0002', 'Nro. T.: 00072215',
    lr('Fecha: 19/11/26', 'Hora: 07:48:02', w), 'CF: A CONSUMIDOR FINAL', linea(w), 'NAFTA SUPER (21,00)', lr(' 40,000 L x 1.310,00', ar(52400), w), linea(w),
    lr('TOTAL', '$' + ar(52400), w), lr('IVA CONTENIDO', ar(9094.21), w), lr('TARJETA DEBITO', ar(52400), w), linea(w), centro('SURTIDOR 3', w)] },
  { nombre: 'ticket-farmacia-sanjorge', mm: 58, giro: -1.4, lineas: (w) => [
    centro('FARMACIA SAN JORGE', w), centro('DEL PARQUE S.C.S.', w), centro('Plaza Central 14 - Demo', w), 'CUIT: 33-94949494-8',
    'IVA RESPONSABLE INSCRIPTO', linea(w), 'TIQUE FACTURA B', 'Nro 0003-00004412', lr('Fecha: 23/11/2026', '11:05:37', w), 'A CONSUMIDOR FINAL', linea(w),
    'PROTECTOR SOLAR FPS50', lr(' 1 x 12.900,00', '12.900,00', w), 'ALCOHOL EN GEL 250ML', lr(' 2 x 2.150,00', '4.300,00', w), linea(w),
    lr('TOTAL', '$ ' + ar(17200), w), lr('IVA CONTENIDO', ar(2985.12), w), lr('EFECTIVO', ar(20000), w), lr('SU VUELTO', ar(2800), w), linea(w), centro('CONSERVE ESTE TICKET', w)] },
];

// Foto de celular: mesa con luz despareja, papel torcido, sombra, un poco de desenfoque y ruido.
const RUIDO = `<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)' opacity='0.35'/></svg>`;
function foto(contenido, giro, fondo = 'radial-gradient(ellipse at 30% 20%, #b5b1a8, #6d6a63 75%)', desenfoque = 0.5) {
  return `<html><body style="margin:0;background:${fondo};padding:46px 52px;display:inline-block">
    <div style="transform: rotate(${giro}deg); filter: blur(${desenfoque}px) contrast(0.9); box-shadow: 4px 7px 16px rgba(0,0,0,.45); display:inline-block">${contenido}</div>
    <div style="position:fixed;inset:0;background:url(&quot;data:image/svg+xml,${RUIDO}&quot;);mix-blend-mode:multiply;opacity:.45"></div></body></html>`;
}
function ticketHTML(t) {
  const w = t.mm === 58 ? 32 : 48;
  const px = t.mm === 58 ? 219 : 302;
  const fuente = (px - 16) / w / 0.6;
  const texto = t.lineas(w).map((l) => l.replace(/&/g, '&amp;').replace(/</g, '&lt;')).join('\n');
  return foto(`<div style="font-family:'DejaVu Sans Mono',monospace;font-size:${fuente.toFixed(2)}px;line-height:1.25;white-space:pre;width:${px - 16}px;
    padding:14px 8px 24px;color:#3a3a3a;background:linear-gradient(170deg,#f3efe4,#dcd7ca)">${texto}</div>`, t.giro);
}

// Despacho de importación con texto, para el lector de despachos (no es un documento real).
function despachoHTML() {
  return `<html><body style="margin:48px;font-family:'DejaVu Sans Mono',monospace;font-size:11px"><pre>DIRECCION GENERAL DE ADUANAS
DECLARACION DETALLADA - IMPORTACION A CONSUMO

Destinación: 26 099 IC04 900123 Z         Aduana: 099 PUERTO DEMO
Fecha de oficialización: 09/11/2026
Importador: 30-80808080-6 FERRETERIA EL TORNILLO FELIZ S.A.
Vendedor: TALLERES KAIRO DEMO LTD (CHINA)

LIQUIDACION
Concepto                       Base imponible   Alícuota        Importe
010 DERECHOS DE IMPORTACION        800.000,00      16,00     128.000,00
011 TASA DE ESTADISTICA            800.000,00       3,00      24.000,00
020 IVA                            952.000,00      21,00     199.920,00
021 IVA ADICIONAL                  952.000,00      20,00     190.400,00
030 IMPUESTO A LAS GANANCIAS       952.000,00       6,00      57.120,00
040 INGRESOS BRUTOS                952.000,00       2,50      23.800,00

Documento de demostración de Factorum: no es un despacho real.</pre></body></html>`;
}

(async () => {
  const lista = [];
  for (const f of D.FACTURAS.filter((x) => x.archivo)) {
    const pdf = await generar(comprobante(f), D.PROVEEDORES[f.emisor], { copias: 1 });
    fs.writeFileSync(path.join(OUT, f.archivo), pdf);
    lista.push(f.archivo);
  }
  const nav = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
  const ctx = await nav.newContext({ deviceScaleFactor: 1.6, viewport: { width: 420, height: 400 } });
  const pag = await ctx.newPage();
  for (const t of TICKETS) {
    await pag.setContent(ticketHTML(t));
    await pag.screenshot({ path: path.join(OUT, t.nombre + '.jpg'), fullPage: true, type: 'jpeg', quality: 66 });
    lista.push(t.nombre + '.jpg');
  }
  // Una factura C de Mariana, fotografiada en vez de escaneada.
  const base = path.join(OUT, 'fernandez-81');
  execFileSync('pdftoppm', ['-r', '150', '-png', '-f', '1', '-l', '1', '-singlefile', base + '.pdf', base + '-pagina']);
  const png = fs.readFileSync(base + '-pagina.png').toString('base64');
  await pag.setViewportSize({ width: 1000, height: 1300 });
  await pag.setContent(foto(`<img src="data:image/png;base64,${png}" style="display:block;width:820px">`, -1.8, 'radial-gradient(ellipse at 60% 30%, #8a7f6e, #4a4237 80%)', 0.3));
  await pag.screenshot({ path: base + '-foto.jpg', fullPage: true, type: 'jpeg', quality: 70 });
  fs.unlinkSync(base + '-pagina.png');
  lista.push('fernandez-81-foto.jpg');
  await pag.setContent(despachoHTML());
  await pag.pdf({ path: path.join(OUT, 'despacho-26099IC04900123Z.pdf'), format: 'A4' });
  lista.push('despacho-26099IC04900123Z.pdf');
  await nav.close();
  console.log(`${lista.length} comprobantes en ${OUT}`);
})().catch((e) => { console.error(e); process.exit(1); });
