"""Arma las guías en PDF: tapa a página completa + cuerpo con encabezado y número de página.

Las capturas entran como JPEG de 1600 px de ancho (se arman en una carpeta temporal), para que los
PDF no pesen de más.

Requisitos: playwright (con Chromium), Pillow y pypdf.
Uso:  python guias.py [version]      (por defecto, la primera del CHANGELOG)
"""
from __future__ import annotations

import io
import pathlib
import sys
import tempfile

from PIL import Image
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import CAPTURAS, GUIAS, chromium, version  # noqa: E402

TITULOS = {'instalacion': 'Guía de instalación', 'uso': 'Guía de uso'}

ENCABEZADO = """<div style="width:100%;font-family:Inter,Arial,sans-serif;font-size:7.5pt;color:#7f9398;
  padding:0 18mm;display:flex;justify-content:space-between"><span>Factorum · {titulo}</span><span>v{version}</span></div>"""
PIE = """<div style="width:100%;font-family:Inter,Arial,sans-serif;font-size:7.5pt;color:#7f9398;
  padding:0 18mm;display:flex;justify-content:space-between"><span>github.com/diegoparras/factorum</span>
  <span class="pageNumber"></span></div>"""


def capturas_livianas() -> pathlib.Path:
    """Copia las capturas como JPEG de 1600 px a una carpeta temporal y la devuelve."""
    destino = pathlib.Path(tempfile.mkdtemp(prefix='factorum-guias-'))
    for png in CAPTURAS.glob('*.png'):
        img = Image.open(png).convert('RGB')
        ancho = 1600 if img.width > 1000 else img.width
        img = img.resize((ancho, round(img.height * ancho / img.width)), Image.LANCZOS)
        img.save(destino / (png.stem + '.jpg'), quality=86, optimize=True, progressive=True)
    return destino


def main() -> None:
    v = sys.argv[1] if len(sys.argv) > 1 else version()
    GUIAS.mkdir(parents=True, exist_ok=True)
    jpgs = capturas_livianas()
    with sync_playwright() as p:
        nav = chromium(p)
        for nombre, titulo in TITULOS.items():
            pag = nav.new_page()
            pag.goto((AQUI / f'{nombre}.html').as_uri())
            pag.evaluate(f"document.body.innerHTML = document.body.innerHTML.replaceAll('{{{{VERSION}}}}', '{v}')")
            pag.evaluate("""(base) => { for (const im of document.images) {
                const m = im.getAttribute('src').match(/capturas\\/([\\w-]+)\\.png$/); if (m) im.src = base + m[1] + '.jpg'; } }""",
                         jpgs.as_uri() + '/')
            pag.wait_for_load_state('networkidle')
            pag.evaluate('document.fonts.ready')
            pag.wait_for_function('[...document.images].every(i => i.complete)')
            # Tapa: sin márgenes ni encabezado.
            pag.add_style_tag(content='main.cuerpo{display:none}')
            tapa = pag.pdf(format='A4', print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'},
                           page_ranges='1')
            # Cuerpo: márgenes, encabezado y número de página.
            pag.add_style_tag(content='main.cuerpo{display:block!important}.tapa{display:none}')
            cuerpo = pag.pdf(format='A4', print_background=True, display_header_footer=True,
                             header_template=ENCABEZADO.format(titulo=titulo, version=v), footer_template=PIE,
                             margin={'top': '20mm', 'bottom': '18mm', 'left': '18mm', 'right': '18mm'})
            w = PdfWriter()
            for parte in (tapa, cuerpo):
                for hoja in PdfReader(io.BytesIO(parte)).pages:
                    w.add_page(hoja)
            w.add_metadata({'/Title': f'Factorum · {titulo}', '/Author': 'Diego Parras · Suite Escriba',
                            '/Subject': 'Lector self-hosted de facturas y tickets de ARCA', '/Creator': 'Factorum'})
            destino = GUIAS / f'factorum-guia-{nombre}.pdf'
            with open(destino, 'wb') as f:
                w.write(f)
            print(f'{destino.name}: {len(w.pages)} páginas, {destino.stat().st_size // 1024} KB')
            pag.close()
        nav.close()


if __name__ == '__main__':
    main()
