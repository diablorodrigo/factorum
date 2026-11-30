"""Lo que comparten los scripts de docs/fuentes: rutas y cómo abrir Chromium."""
from __future__ import annotations

import os
import pathlib
import re

FUENTES = pathlib.Path(__file__).resolve().parent
RAIZ = FUENTES.parents[1]
MEDIA = RAIZ / 'docs' / 'media'
CAPTURAS = MEDIA / 'capturas'
GUIAS = RAIZ / 'docs' / 'guias'


def chromium(p, **opciones):
    """Abre el Chromium de Playwright (o el de CHROMIUM_PATH) en castellano de Argentina: así las
    fechas de los formularios salen 25/11/2026 y no 11/25/2026."""
    opciones.setdefault('args', ['--lang=es-AR'])
    opciones.setdefault('env', {**os.environ, 'LANG': 'es_AR.UTF-8', 'LANGUAGE': 'es_AR:es'})
    ruta = os.environ.get('CHROMIUM_PATH')
    if ruta:
        return p.chromium.launch(executable_path=ruta, **opciones)
    return p.chromium.launch(**opciones)


def version() -> str:
    """La versión de Factorum: la primera sección «## [X.Y.Z]» del CHANGELOG, como la imagen."""
    m = re.search(r'^## \[([0-9][0-9.]*)\]', (RAIZ / 'CHANGELOG.md').read_text(encoding='utf-8'), re.M)
    return m.group(1) if m else '0.0.0'


def ffmpeg() -> str:
    """El ffmpeg del sistema o, si no hay, el que trae imageio-ffmpeg."""
    import shutil
    ruta = shutil.which('ffmpeg')
    if ruta:
        return ruta
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
