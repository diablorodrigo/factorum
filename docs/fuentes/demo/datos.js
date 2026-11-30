'use strict';
// Datos de la demostración: un estudio contable inventado, sus clientes, sus proveedores y lo que
// cada uno facturó en octubre y noviembre de 2026. Todo es ficticio.
//
// Los CUIT tienen dígito verificador válido pero están en rangos que ARCA todavía no asignó
// (sociedades 30-8x/30-9x/33-8x/33-9x, personas con DNI de 77 u 88 millones): no son de nadie.
// Los CAE son inventados. Las razones sociales son de fantasía.
//
// Lo usan los tres scripts de la demo: generar.js (arma los PDF y las fotos), arcanum-falso.js
// (contesta como Arcanum: constatación, apócrifos, padrón y Mis Comprobantes) y demo.js (carga
// todo en Factorum).

const ESTUDIO = { cuit: '30999999995', nombre: 'ESTUDIO CONTABLE DEMO S.R.L.' };

const CLIENTES = {
  espiga: { cuit: '30888888884', nombre: 'PANADERIA LA ESPIGA DORADA S.R.L.', domicilio: 'Av. de los Trigales 1450 - Ciudad Demo', cond: 1 },
  tornillo: { cuit: '30808080806', nombre: 'FERRETERIA EL TORNILLO FELIZ S.A.', domicilio: 'Calle del Herrero 88 - Villa Ficticia', cond: 1 },
  quiroga: { cuit: '27888888883', nombre: 'QUIROGA MARIANA BELEN', domicilio: 'Pasaje Las Glicinas 12 - Ciudad Demo', cond: 1 },
};

// Proveedores. actividad: la principal del padrón (para el rubro); apocrifo: figura en la base de
// apócrifos de la demo.
const PROVEEDORES = {
  harinera: { cuit: '30919191917', razonSocial: 'HARINERA PAMPA SERENA S.A.', domicilio: 'Ruta Provincial 99 Km 12 - Pueblo Trigal', condicionIva: 'RI', iibb: '901-919191-7', inicioActividades: '2004-05-01', actividad: ['106110', 'Molienda de trigo'] },
  lacteos: { cuit: '30929292924', razonSocial: 'LACTEOS VALLE ESCONDIDO S.A.', domicilio: 'Camino de las Vacas 300 - Valle Escondido', condicionIva: 'RI', iibb: '901-929292-4', inicioActividades: '2010-09-01', actividad: ['105020', 'Elaboración de quesos'] },
  cartonera: { cuit: '30939393931', razonSocial: 'CARTONERA LA GRULLA S.R.L.', domicilio: 'Parque Industrial Demo, Nave 4', condicionIva: 'RI', iibb: '901-939393-1', inicioActividades: '2016-02-01', actividad: ['170201', 'Fabricación de envases de papel y cartón'] },
  energia: { cuit: '30818181813', razonSocial: 'ENERGIA BRISA AUSTRAL S.A.', domicilio: 'Av. del Viento 2000 - Ciudad Demo', condicionIva: 'RI', iibb: '901-818181-3', inicioActividades: '1999-01-01', actividad: ['352020', 'Distribución de gas'] },
  transportes: { cuit: '30828282820', razonSocial: 'TRANSPORTES RUTA CELESTE S.R.L.', domicilio: 'Colectora Sur 450 - Villa Ficticia', condicionIva: 'RI', iibb: '901-828282-0', inicioActividades: '2012-07-01', actividad: ['492299', 'Transporte automotor de cargas'] },
  nube: { cuit: '33989898987', razonSocial: 'NUBE CLARA SOFTWARE S.A.', domicilio: 'Calle Byte 1010 - Ciudad Demo', condicionIva: 'RI', iibb: '901-989898-7', inicioActividades: '2018-03-01', actividad: ['620100', 'Servicios de consultores en informática'] },
  romero: { cuit: '20777777778', razonSocial: 'ROMERO AGUSTIN TOMAS', domicilio: 'Los Aromos 77 - Ciudad Demo', condicionIva: 'MONOTRIBUTO', iibb: '20-77777777-8', inicioActividades: '2021-04-01', actividad: ['812010', 'Servicios de limpieza'] },
  fernandez: { cuit: '27777777772', razonSocial: 'FERNANDEZ LUCIA INES', domicilio: 'Paseo del Arte 5 - Villa Ficticia', condicionIva: 'MONOTRIBUTO', iibb: '27-77777777-2', inicioActividades: '2020-10-01', actividad: ['741000', 'Servicios de diseño gráfico'] },
  insumos: { cuit: '30838383838', razonSocial: 'INSUMOS GENERALES DEL NORTE S.R.L.', domicilio: 'Sin domicilio conocido', condicionIva: 'RI', iibb: '901-838383-8', inicioActividades: '2025-06-01', actividad: ['469090', 'Venta al por mayor de mercaderías n.c.p.'], apocrifo: true },
  horizonte: { cuit: '33888888883', razonSocial: 'IMPORTADORA HORIZONTE ANDINO S.A.', domicilio: 'Dársena Norte 3 - Puerto Demo', condicionIva: 'RI', iibb: '901-888888-3', inicioActividades: '2008-11-01', actividad: ['465100', 'Venta al por mayor de maquinaria'] },
  yunque: { cuit: '30848484845', razonSocial: 'FERRETERA MAYORISTA EL YUNQUE S.A.', domicilio: 'Av. Industrial 7700 - Villa Ficticia', condicionIva: 'RI', iibb: '901-848484-5', inicioActividades: '2001-08-01', actividad: ['466310', 'Venta al por mayor de artículos de ferretería'] },
  arcoiris: { cuit: '30858585852', razonSocial: 'PINTURERIAS ARCOIRIS DEL OESTE S.A.', domicilio: 'Calle de los Colores 321 - Villa Ficticia', condicionIva: 'RI', iibb: '901-858585-2', inicioActividades: '2014-12-01', actividad: ['466330', 'Venta al por mayor de pinturas'] },
  // Los de los tickets.
  ceferino: { cuit: '30878787877', razonSocial: 'SUPERMERCADOS DON CEFERINO S.A.', condicionIva: 'RI', actividad: ['471110', 'Venta al por menor en hipermercados y supermercados'] },
  tilos: { cuit: '30898989891', razonSocial: 'ESTACION DE SERVICIO LOS TILOS S.R.L.', condicionIva: 'RI', actividad: ['473000', 'Venta al por menor de combustible'] },
  sanjorge: { cuit: '33949494948', razonSocial: 'FARMACIA SAN JORGE DEL PARQUE S.C.S.', condicionIva: 'RI', actividad: ['477311', 'Venta al por menor de productos farmacéuticos'] },
};

// Compradores de las ventas (Mis Comprobantes emitidos de la panadería).
const COMPRADORES = {
  hotel: { cuit: '30800000080', nombre: 'HOTEL MIRADOR DE LAS SIERRAS S.A.' },
  cafe: { cuit: '30900000096', nombre: 'CAFE DE LOS ANDENES S.R.L.' },
  club: { cuit: '30880000884', nombre: 'CLUB SOCIAL LOS ALMENDROS' },
};

// Alícuotas de ARCA: 4 = 10,5 %, 5 = 21 %, 6 = 27 %.
const PCT = { 3: 0, 4: 0.105, 5: 0.21, 6: 0.27, 8: 0.05, 9: 0.025 };
const r2 = (n) => Math.round(n * 100) / 100;

// Cada factura: quién la emite, a qué cliente, tipo (1 FA, 3 NCA, 6 FB, 11 FC), punto de venta,
// número, fecha, ítems [descripción, neto, alícuota] y casos especiales:
//   lote:        en qué lote se carga (o null: está en ARCA pero el cliente no la mandó)
//   adulterada:  el texto del PDF dice un total y el QR (lo que firmó ARCA) otro
//   noCierra:    el total impreso no es la suma de neto, IVA y tributos
//   invalida:    ARCA no la reconoce (el CAE es inventado)
//   arcaTotal:   lo que dice Mis Comprobantes, si difiere de lo cargado
//   dolares:     [moneda, cotización]
const F = (o) => o;
const FACTURAS = [
  // ---- Panadería La Espiga Dorada: octubre (presentado) ----
  F({ archivo: 'espiga-oct-harinera-11890.pdf', lote: 'oct', emisor: 'harinera', cliente: 'espiga', tipo: 1, pv: 4, numero: 11890, fecha: '2026-10-06', items: [['Harina 000 x 25 kg', 455000, 4]] }),
  F({ archivo: 'espiga-oct-lacteos-4301.pdf', lote: 'oct', emisor: 'lacteos', cliente: 'espiga', tipo: 1, pv: 11, numero: 4301, fecha: '2026-10-09', items: [['Manteca x 5 kg', 142000, 5], ['Crema de leche x 5 l', 61000, 4]] }),
  F({ archivo: 'espiga-oct-cartonera-850.pdf', lote: 'oct', emisor: 'cartonera', cliente: 'espiga', tipo: 1, pv: 2, numero: 850, fecha: '2026-10-14', items: [['Cajas para tortas x 500', 88400, 5]] }),
  F({ archivo: 'espiga-oct-energia-97012.pdf', lote: 'oct', emisor: 'energia', cliente: 'espiga', tipo: 1, pv: 7, numero: 97012, fecha: '2026-10-10', concepto: 2, items: [['Gas natural, período septiembre', 58900, 6]] }),
  F({ archivo: 'espiga-oct-romero-141.pdf', lote: 'oct', emisor: 'romero', cliente: 'espiga', tipo: 11, pv: 2, numero: 141, fecha: '2026-10-20', concepto: 2, total: 165000 }),
  // ---- Noviembre ----
  F({ archivo: 'harinera-12001.pdf', lote: 'nov', emisor: 'harinera', cliente: 'espiga', tipo: 1, pv: 4, numero: 12001, fecha: '2026-11-03', items: [['Harina 000 x 25 kg', 480000, 4]] }),
  F({ archivo: 'harinera-12057.pdf', lote: 'nov', emisor: 'harinera', cliente: 'espiga', tipo: 1, pv: 4, numero: 12057, fecha: '2026-11-17', items: [['Harina 0000 x 25 kg', 362000, 4], ['Harina integral x 25 kg', 158000, 4]], tributos: 15600 }),
  F({ archivo: 'lacteos-4410.pdf', lote: 'nov', emisor: 'lacteos', cliente: 'espiga', tipo: 1, pv: 11, numero: 4410, fecha: '2026-11-05', items: [['Manteca x 5 kg', 150000, 5], ['Crema de leche x 5 l', 90000, 4]] }),
  F({ archivo: 'lacteos-4502.pdf', lote: 'nov', emisor: 'lacteos', cliente: 'espiga', tipo: 1, pv: 11, numero: 4502, fecha: '2026-11-19', items: [['Queso crema x 3 kg', 210000, 5]] }),
  F({ archivo: 'cartonera-881.pdf', lote: 'nov', emisor: 'cartonera', cliente: 'espiga', tipo: 1, pv: 2, numero: 881, fecha: '2026-11-08', items: [['Cajas para tortas x 500', 96500, 5]] }),
  F({ archivo: 'energia-98765.pdf', lote: 'nov', emisor: 'energia', cliente: 'espiga', tipo: 1, pv: 7, numero: 98765, fecha: '2026-11-10', concepto: 2, items: [['Gas natural, período octubre', 64200, 6]] }),
  F({ archivo: 'transportes-2230.pdf', lote: 'nov', emisor: 'transportes', cliente: 'espiga', tipo: 1, pv: 3, numero: 2230, fecha: '2026-11-12', concepto: 2, items: [['Flete Pueblo Trigal - Ciudad Demo', 45000, 5]] }),
  F({ archivo: 'nube-7781.pdf', lote: 'nov', emisor: 'nube', cliente: 'espiga', tipo: 1, pv: 1, numero: 7781, fecha: '2026-11-02', concepto: 2, items: [['Abono sistema de gestión, noviembre', 38000, 5]] }),
  F({ archivo: 'romero-154.pdf', lote: 'nov', emisor: 'romero', cliente: 'espiga', tipo: 11, pv: 2, numero: 154, fecha: '2026-11-14', concepto: 2, total: 180000 }),
  F({ archivo: 'fernandez-77.pdf', lote: 'nov', emisor: 'fernandez', cliente: 'espiga', tipo: 11, pv: 1, numero: 77, fecha: '2026-11-20', concepto: 2, total: 95000 }),
  F({ archivo: 'harinera-nc-310.pdf', lote: 'nov', emisor: 'harinera', cliente: 'espiga', tipo: 3, pv: 4, numero: 310, fecha: '2026-11-21', items: [['Bonificación por volumen', 20000, 4]] }),
  F({ archivo: 'horizonte-412-usd.pdf', lote: 'nov', emisor: 'horizonte', cliente: 'espiga', tipo: 1, pv: 5, numero: 412, fecha: '2026-11-22', items: [['Repuestos para horno rotativo', 1800, 5]], dolares: ['DOL', 1085.5] }),
  F({ archivo: 'insumos-93.pdf', lote: 'nov', emisor: 'insumos', cliente: 'espiga', tipo: 1, pv: 1, numero: 93, fecha: '2026-11-24', items: [['Insumos varios', 350000, 5]] }),
  F({ archivo: 'harinera-12098.pdf', lote: 'nov', emisor: 'harinera', cliente: 'espiga', tipo: 1, pv: 4, numero: 12098, fecha: '2026-11-25', items: [['Harina 000 x 25 kg', 500000, 4]], adulterada: 10 }),
  F({ archivo: 'cartonera-902.pdf', lote: 'nov', emisor: 'cartonera', cliente: 'espiga', tipo: 1, pv: 2, numero: 902, fecha: '2026-11-26', items: [['Bandejas de cartón x 1000', 74000, 5]], noCierra: 90554 }),
  F({ archivo: 'transportes-2299.pdf', lote: 'nov', emisor: 'transportes', cliente: 'espiga', tipo: 1, pv: 3, numero: 2299, fecha: '2026-11-27', concepto: 2, items: [['Flete urgente', 52000, 5]], invalida: true }),
  F({ archivo: 'lacteos-4587.pdf', lote: 'nov', emisor: 'lacteos', cliente: 'espiga', tipo: 1, pv: 11, numero: 4587, fecha: '2026-11-28', items: [['Manteca x 5 kg', 202500, 5]], arcaTotal: 254100 }),
  // Llega tarde: es de octubre y octubre ya está presentado.
  F({ archivo: 'nube-7702-octubre.pdf', lote: 'nov', emisor: 'nube', cliente: 'espiga', tipo: 1, pv: 1, numero: 7702, fecha: '2026-10-02', concepto: 2, items: [['Abono sistema de gestión, octubre', 38000, 5]] }),
  // En ARCA pero el cliente no las mandó: «Falta cargar».
  F({ archivo: null, lote: null, emisor: 'energia', cliente: 'espiga', tipo: 1, pv: 7, numero: 99120, fecha: '2026-11-24', concepto: 2, items: [['Gas natural, ajuste', 18300, 6]] }),
  F({ archivo: null, lote: null, emisor: 'transportes', cliente: 'espiga', tipo: 1, pv: 3, numero: 2251, fecha: '2026-11-18', concepto: 2, items: [['Flete Pueblo Trigal - Ciudad Demo', 45000, 5]] }),
  F({ archivo: null, lote: null, emisor: 'lacteos', cliente: 'espiga', tipo: 1, pv: 11, numero: 4533, fecha: '2026-11-23', items: [['Crema de leche x 5 l', 88000, 4]] }),

  // ---- Ferretería El Tornillo Feliz ----
  F({ archivo: 'yunque-55102.pdf', lote: 'tornillo', emisor: 'yunque', cliente: 'tornillo', tipo: 1, pv: 6, numero: 55102, fecha: '2026-11-04', items: [['Tornillos autoperforantes x 1000', 186000, 5], ['Bulones zincados x 500', 94500, 5]] }),
  F({ archivo: 'yunque-55230.pdf', lote: 'tornillo', emisor: 'yunque', cliente: 'tornillo', tipo: 1, pv: 6, numero: 55230, fecha: '2026-11-18', items: [['Taladros percutores x 6', 642000, 5]] }),
  F({ archivo: 'arcoiris-3307.pdf', lote: 'tornillo', emisor: 'arcoiris', cliente: 'tornillo', tipo: 1, pv: 3, numero: 3307, fecha: '2026-11-11', items: [['Látex interior 20 l x 12', 516000, 5]] }),
  F({ archivo: 'energia-98801.pdf', lote: 'tornillo', emisor: 'energia', cliente: 'tornillo', tipo: 1, pv: 7, numero: 98801, fecha: '2026-11-10', concepto: 2, items: [['Gas natural, período octubre', 31800, 6]] }),
  F({ archivo: 'transportes-2241.pdf', lote: 'tornillo', emisor: 'transportes', cliente: 'tornillo', tipo: 1, pv: 3, numero: 2241, fecha: '2026-11-15', concepto: 2, items: [['Flete Puerto Demo - Villa Ficticia', 67000, 5]] }),
  F({ archivo: 'fernandez-79.pdf', lote: 'tornillo', emisor: 'fernandez', cliente: 'tornillo', tipo: 11, pv: 1, numero: 79, fecha: '2026-11-25', concepto: 2, total: 72000 }),

  // ---- Mariana Quiroga (además de los tickets) ----
  F({ archivo: 'fernandez-81.pdf', lote: 'quiroga', emisor: 'fernandez', cliente: 'quiroga', tipo: 11, pv: 1, numero: 81, fecha: '2026-11-26', concepto: 2, total: 48000 }),
  F({ archivo: 'nube-7790.pdf', lote: 'quiroga', emisor: 'nube', cliente: 'quiroga', tipo: 1, pv: 1, numero: 7790, fecha: '2026-11-02', concepto: 2, items: [['Abono sistema de gestión, noviembre', 21000, 5]] }),
];

// CAE de fantasía, estable para cada factura.
function cae(f) {
  if (f.invalida) return '76999999999999';
  let h = 7;
  for (const ch of `${f.emisor}${f.pv}${f.numero}`) h = (h * 31 + ch.charCodeAt(0)) % 1e9;
  return '76' + String(h).padStart(9, '0') + String(f.numero % 1000).padStart(3, '0');
}

// Importes de una factura: neto, IVA por alícuota, tributos y total (en la moneda de la factura).
function importes(f) {
  if (f.tipo === 11) return { neto: 0, iva: 0, alicuotas: [], tributos: 0, total: f.total };
  const porAlic = {};
  for (const [, neto, id] of f.items) porAlic[id] = r2((porAlic[id] || 0) + neto);
  const alicuotas = Object.entries(porAlic).map(([id, base]) => ({ id: Number(id), baseImp: base, importe: r2(base * PCT[id]) }));
  const neto = r2(alicuotas.reduce((s, a) => s + a.baseImp, 0));
  const iva = r2(alicuotas.reduce((s, a) => s + a.importe, 0));
  const tributos = f.tributos || 0;
  return { neto, iva, alicuotas, tributos, total: r2(neto + iva + tributos) };
}

// Ventas de la panadería en noviembre, como las bajaría Arcanum de Mis Comprobantes (emitidos).
const VENTAS = [
  ['2026-11-04', 1, 3, 2101, 'hotel', [[260000, 4]]],
  ['2026-11-06', 6, 3, 8801, null, [[35000, 4]]],
  ['2026-11-11', 1, 3, 2102, 'cafe', [[148000, 4], [22000, 5]]],
  ['2026-11-13', 6, 3, 8802, null, [[41200, 4]]],
  ['2026-11-18', 1, 3, 2103, 'club', [[95000, 4]]],
  ['2026-11-20', 1, 3, 2104, 'hotel', [[312000, 4]]],
  ['2026-11-25', 6, 3, 8803, null, [[29800, 4]]],
  ['2026-11-27', 1, 3, 2105, 'cafe', [[176000, 4]]],
];

module.exports = { ESTUDIO, CLIENTES, PROVEEDORES, COMPRADORES, FACTURAS, VENTAS, PCT, cae, importes, r2 };
