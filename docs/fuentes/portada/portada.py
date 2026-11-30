"""Genera la portada del README y la imagen para compartir el repositorio.

  docs/media/portada.png   1280x640 a doble densidad (2560x1280), para el README.
  docs/media/social.jpg    1280x640, liviana: la vista previa social de GitHub (Settings > Social preview).

Uso:  python portada.py      (requiere playwright con Chromium y Pillow; usa docs/media/capturas/revision.png)
"""
import pathlib
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import MEDIA, chromium  # noqa: E402

SALIDA = MEDIA / 'portada.png'
SOCIAL = MEDIA / 'social.jpg'

with sync_playwright() as p:
    nav = chromium(p)
    pag = nav.new_page(viewport={'width': 1280, 'height': 640}, device_scale_factor=2)
    pag.goto((AQUI / 'portada.html').as_uri())
    pag.wait_for_load_state('networkidle')
    pag.evaluate('document.fonts.ready')
    png = pag.screenshot()
    nav.close()
img = Image.open(__import__('io').BytesIO(png)).convert('RGB')
img.save(SALIDA, optimize=True)
img.resize((1280, 640), Image.LANCZOS).save(SOCIAL, quality=90, optimize=True)
print(SALIDA, f'{SALIDA.stat().st_size // 1024} KB')
print(SOCIAL, f'{SOCIAL.stat().st_size // 1024} KB')
