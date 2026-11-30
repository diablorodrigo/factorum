"""Adelanto animado: un tramo del video convertido en GIF con paleta optimizada.

Requisitos: ffmpeg y el video ya renderizado (video.py).
Uso:  python adelanto.py [--desde 28] [--duracion 8] [--ancho 640] [--fps 10]
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import MEDIA, ffmpeg  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', default=str(MEDIA / 'factorum.mp4'))
    ap.add_argument('--salida', default=str(MEDIA / 'adelanto.gif'))
    ap.add_argument('--desde', type=float, default=28.0)   # el montaje de pantallas
    ap.add_argument('--duracion', type=float, default=8.0)
    ap.add_argument('--ancho', type=int, default=640)
    ap.add_argument('--fps', type=int, default=10)
    a = ap.parse_args()

    filtro = (f'fps={a.fps},scale={a.ancho}:-1:flags=lanczos,split[x][y];'
              '[x]palettegen=max_colors=128:stats_mode=diff[p];'
              '[y][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error',
                    '-ss', str(a.desde), '-t', str(a.duracion), '-i', a.video,
                    '-filter_complex', filtro, '-loop', '0', a.salida], check=True)
    print(a.salida, f'{pathlib.Path(a.salida).stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
