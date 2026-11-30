"""Versión web del video para el reproductor del README: 720p, menos de 10 MB (límite de GitHub).

El primer cuadro es el logo con el lema, para que la vista previa del reproductor no quede negra.
Después se sube arrastrando el archivo a un comentario de GitHub (sin publicarlo) y el enlace
https://github.com/user-attachments/assets/... va solo en una línea del README.

Requisitos: ffmpeg y el video ya renderizado (video.py).
Uso:  python web.py [salida.mp4] [--video factorum.mp4] [--portada 12]
"""
from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import MEDIA, ffmpeg  # noqa: E402



def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('salida', nargs='?', default=str(MEDIA / 'factorum-web.mp4'))
    ap.add_argument('--video', default=str(MEDIA / 'factorum.mp4'), help='el video en 1080p (video.py)')
    ap.add_argument('--portada', type=float, default=12.0, help='segundo del video que se usa como portada')
    ap.add_argument('--kbps', type=int, default=1050, help='video, en kbit/s (el audio va a 128)')
    a = ap.parse_args()

    ff = ffmpeg()
    VIDEO = a.video
    tmp = pathlib.Path(tempfile.mkdtemp())
    portada = tmp / 'portada.png'
    subprocess.run([ff, '-y', '-loglevel', 'error', '-ss', str(a.portada), '-i', str(VIDEO), '-frames:v', '1',
                    '-vf', 'scale=1280:-2:flags=lanczos', str(portada)], check=True)
    base = [ff, '-y', '-loglevel', 'error', '-i', str(VIDEO), '-loop', '1', '-i', str(portada),
            '-filter_complex', "[0:v]scale=1280:-2:flags=lanczos[b];[b][1:v]overlay=enable='lt(t,0.07)':shortest=1[o]",
            '-map', '[o]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{a.kbps}k', '-pix_fmt', 'yuv420p',
            '-passlogfile', str(tmp / 'pase')]
    nulo = 'NUL' if os.name == 'nt' else '/dev/null'
    subprocess.run(base + ['-pass', '1', '-an', '-f', 'mp4', nulo], check=True)
    subprocess.run(base + ['-pass', '2', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', a.salida], check=True)
    mb = pathlib.Path(a.salida).stat().st_size / 1048576
    print(f'{a.salida}  {mb:.1f} MB' + ('' if mb < 10 else '  (pasa de 10 MB: GitHub no lo acepta)'))


if __name__ == '__main__':
    main()
