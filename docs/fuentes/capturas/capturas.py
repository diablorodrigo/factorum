"""Capturas de la pantalla para el README, las guías y el video.

Corre contra el Factorum de demostración con datos ficticios (ver demo/demo.sh): nunca contra una
instalación real, porque las capturas se publican. Requisitos: playwright (con Chromium) y Pillow.

Uso:  python capturas.py [URL] [email] [contraseña]
      COMPROBANTES=/tmp/factorum-demo/comprobantes python capturas.py   (para Cargar y Verificar)
      python capturas.py --solo inicio,revision                         (algunas nomás)
"""
from __future__ import annotations

import argparse
import io
import os
import pathlib
import sys
import time

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from comun import CAPTURAS, chromium  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('url', nargs='?', default='http://localhost:18970')
ap.add_argument('email', nargs='?', default='valeria@estudio.example')
ap.add_argument('clave', nargs='?', default='Demo-Factorum-2026')
ap.add_argument('--solo', default='')
A = ap.parse_args()
CBTES = pathlib.Path(os.environ.get('COMPROBANTES', '/tmp/factorum-demo/comprobantes'))
SOLO = set(filter(None, A.solo.split(',')))
ESPIGA = '30888888884'
ANCHO_FINAL = 2880  # 1440 a doble densidad

# Sin animaciones: cada captura sale igual, sin cuadros a mitad de una transición.
QUIETO = '*,*::before,*::after{transition:none!important;animation:none!important;caret-color:transparent!important}'


def guardar(png: bytes, nombre: str) -> None:
    img = Image.open(io.BytesIO(png)).convert('RGB')
    if img.width > ANCHO_FINAL:
        img = img.resize((ANCHO_FINAL, round(img.height * ANCHO_FINAL / img.width)), Image.LANCZOS)
    # 256 colores sin tramado: la interfaz es plana y la captura pesa la tercera parte.
    img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(CAPTURAS / f'{nombre}.png', optimize=True)
    print(f'  {nombre}.png  {img.width}x{img.height}')


def quiero(nombre: str) -> bool:
    return not SOLO or nombre in SOLO


def entrar(nav, tema='light', movil=False):
    if movil:
        ctx = nav.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                              locale='es-AR', timezone_id='America/Argentina/Buenos_Aires')
    else:
        ctx = nav.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2, locale='es-AR',
                              timezone_id='America/Argentina/Buenos_Aires')
    ctx.add_init_script(f"try{{localStorage.setItem('factorum.version_vista','99.0.0');localStorage.setItem('factorum.tema','{tema}')}}catch(e){{}}")
    pag = ctx.new_page()
    pag.on('pageerror', lambda e: print('  error de JS:', e))
    pag.goto(A.url)
    pag.add_style_tag(content=QUIETO)
    pag.fill('#loginEmail', A.email)
    pag.fill('#loginClave', A.clave)
    pag.click('#loginForm button[type=submit]')
    pag.wait_for_selector('#yoBtn .avatar:not(:empty)')
    pag.add_style_tag(content=QUIETO)
    time.sleep(1.2)
    return pag


def ir(pag, vista, espera=1.6):
    pag.evaluate(f"window.scrollTo(0,0); ir('{vista}')")
    time.sleep(espera)


def foto(pag, nombre, alto=900):
    """Captura la ventana con el alto pedido (más alto que la pantalla, si hace falta)."""
    pag.set_viewport_size({'width': pag.viewport_size['width'], 'height': alto})
    time.sleep(0.5)
    guardar(pag.screenshot(), nombre)


def revision(pag, archivo):
    ir(pag, 'comprobantes')
    pag.evaluate(f"abrirRevision(listado.findIndex(c => c.archivo === '{archivo}'))")
    pag.wait_for_selector('#revDoc img', timeout=15000)
    time.sleep(1.2)


def recorrida(nav, tema):
    t = '' if tema == 'light' else '-oscuro'
    pag = entrar(nav, tema)
    if quiero('inicio'):
        ir(pag, 'inicio')
        foto(pag, 'inicio' + t, 760)
    if tema == 'dark':
        if quiero('revision'):
            revision(pag, 'harinera-12098.pdf')
            foto(pag, 'revision-oscuro', 900)
        if quiero('configuracion'):
            ir(pag, 'configuracion', 2.5)
            foto(pag, 'configuracion-oscuro', 900)
        pag.context.close()
        return
    if quiero('subir') and CBTES.is_dir():
        ir(pag, 'subir')
        archivos = ['harinera-12001.pdf', 'lacteos-4410.pdf', 'cartonera-881.pdf', 'ticket-super-ceferino.jpg', 'fernandez-81-foto.jpg']
        pag.set_input_files('#archSubir', [str(CBTES / a) for a in archivos])
        pag.evaluate(f"""(() => {{ const s = document.querySelector('#loteNombre'); if (s) s.value = 'Compras diciembre · La Espiga Dorada';
            const c = document.querySelector('#loteCliente'); if (c) {{ c.value = '30-88888888-4'; c.dispatchEvent(new Event('input')); }} }})()""")
        time.sleep(0.8)
        foto(pag, 'cargar', 820)
    if quiero('revision'):
        revision(pag, 'harinera-12098.pdf')
        foto(pag, 'revision', 900)
        pag.evaluate('cerrarRevision()')
    if quiero('comprobantes'):
        ir(pag, 'comprobantes')
        pag.evaluate("document.querySelector('#v-comprobantes table, #main table')?.scrollIntoView({block:'start'}); window.scrollTo(0,0)")
        foto(pag, 'comprobantes', 900)
    if quiero('verificar') and CBTES.is_dir():
        ir(pag, 'verificar')
        pag.set_input_files('#archVerificar', str(CBTES / 'insumos-93.pdf'))
        pag.evaluate("document.querySelector('#fVerificar').requestSubmit()")
        time.sleep(3.5)
        foto(pag, 'verificar', 900)
    if quiero('libro-iva'):
        ir(pag, 'libro_iva')
        pag.evaluate(f"""(async () => {{ document.querySelector('#libCliente').value = '{ESPIGA}';
            document.querySelector('#libPeriodo').value = '2026-11'; marcarLibAtajo(); await armarLibro(); }})()""")
        time.sleep(2.5)
        foto(pag, 'libro-iva', 1000)
    if quiero('conciliacion'):
        ir(pag, 'conciliacion')
        pag.evaluate(f"""(async () => {{ document.querySelector('#concCliente').value = '{ESPIGA}';
            document.querySelector('#concDesde').value = '2026-11-01'; document.querySelector('#concHasta').value = '2026-11-30';
            marcarAtajo(); await conciliar(); }})()""")
        time.sleep(2.5)
        foto(pag, 'conciliacion', 1000)
    if quiero('configuracion'):
        ir(pag, 'configuracion', 2.5)
        foto(pag, 'configuracion', 900)
        pag.click('#conf-arcanum [data-accion="guia"]')
        time.sleep(0.8)
        foto(pag, 'configuracion-guia', 900)
        pag.keyboard.press('Escape')
    if quiero('buscador'):
        ir(pag, 'inicio')
        pag.keyboard.press('Control+k')
        time.sleep(0.4)
        pag.keyboard.type('harinera', delay=40)
        time.sleep(1.2)
        pag.keyboard.press('ArrowDown')
        time.sleep(0.3)
        foto(pag, 'buscador', 760)
        pag.keyboard.press('Escape')
    if quiero('papelera'):
        ir(pag, 'papelera')
        foto(pag, 'papelera', 620)
    if quiero('usuarios'):
        ir(pag, 'usuarios')
        foto(pag, 'usuarios', 700)
    if quiero('resumen'):
        ir(pag, 'resumen')
        foto(pag, 'resumen', 900)
    if quiero('lotes'):
        ir(pag, 'lotes')
        foto(pag, 'lotes', 620)
    if quiero('conectar'):
        ir(pag, 'conectar')
        foto(pag, 'conectar', 900)
    pag.context.close()


def celular(nav):
    if not (quiero('celular') or quiero('celular-revision')):
        return
    pag = entrar(nav, 'light', movil=True)
    if quiero('celular'):
        time.sleep(0.8)
        guardar(pag.screenshot(), 'celular')
    if quiero('celular-revision'):
        revision(pag, 'ticket-super-ceferino.jpg')
        guardar(pag.screenshot(), 'celular-revision')
    pag.context.close()


def main() -> None:
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        nav = chromium(p)
        recorrida(nav, 'light')
        recorrida(nav, 'dark')
        celular(nav)
        nav.close()


if __name__ == '__main__':
    main()
