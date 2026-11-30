"""Renderiza el video de presentación de Factorum: video.html cuadro por cuadro + la música -> MP4.

Requisitos: playwright (con Chromium), numpy y scipy (para la música) y ffmpeg (el del sistema o
el de imageio-ffmpeg).
Uso:  python video.py [salida.mp4] [--variante a|b|c] [--fps 30]
      python video.py --variante c --reusar          (no vuelve a capturar: usa el video mudo de la
                                                       última vez y le pone otra música)
      python video.py --musica mia.wav               (una música ya generada con musica.py)
      python video.py --cuadros 12,28.5,51           (guarda esos segundos como PNG, para revisar)
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from comun import MEDIA, chromium, ffmpeg  # noqa: E402

# La variante que va en docs/media mientras Diego no elija otra.
VARIANTE = 'b'


def capturar(destino: pathlib.Path | None, fps: int, cuadros: str | None) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = chromium(p)
        pag = nav.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
        pag.goto((AQUI / 'video.html').as_uri())
        pag.wait_for_function('window.listo && window.listo()', timeout=30000)
        dur = pag.evaluate('window.DURACION')

        if cuadros:
            for s in cuadros.split(','):
                pag.evaluate(f'render({float(s)})')
                png = AQUI / f'cuadro-{float(s):06.2f}.png'
                pag.screenshot(path=str(png))
                print(png)
            nav.close()
            return

        cmd = [ffmpeg(), '-y', '-loglevel', 'error',
               '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
               '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
               '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
               '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-tune', 'animation', '-movflags', '+faststart',
               str(destino)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        total = int(round(dur * fps))
        for i in range(total):
            t = i / fps
            pag.evaluate(f'render({t})')
            proc.stdin.write(pag.screenshot(type='jpeg', quality=93))
            if i % (fps * 5) == 0:
                print(f'  {t:5.1f} s / {dur:.1f} s', flush=True)
        proc.stdin.close()
        proc.wait()
        nav.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('salida', nargs='?', default=str(MEDIA / 'factorum.mp4'))
    ap.add_argument('--variante', choices=['a', 'b', 'c'], default=VARIANTE, help='la música (ver musica.py)')
    ap.add_argument('--musica', help='un WAV ya generado, en vez de generar la variante')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--mudo', default=str(pathlib.Path(tempfile.gettempdir()) / 'factorum-mudo.mp4'),
                    help='dónde queda el video sin sonido (sirve para --reusar)')
    ap.add_argument('--reusar', action='store_true', help='no captura: usa el video mudo que ya está')
    ap.add_argument('--cuadros', help='en vez del video, guarda PNG de estos segundos (coma)')
    a = ap.parse_args()

    if a.cuadros:
        capturar(None, a.fps, a.cuadros)
        return

    musica = pathlib.Path(a.musica) if a.musica else pathlib.Path(tempfile.gettempdir()) / f'factorum-musica-{a.variante}.wav'
    if not a.musica:
        subprocess.run([sys.executable, str(AQUI / 'musica.py'), '--variante', a.variante, str(musica)], check=True)
    mudo = pathlib.Path(a.mudo)
    if not (a.reusar and mudo.exists()):
        capturar(mudo, a.fps, None)
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', str(mudo), '-i', str(musica),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', a.salida], check=True)
    mb = pathlib.Path(a.salida).stat().st_size / 1048576
    print(f'listo: {a.salida}  {mb:.1f} MB')


if __name__ == '__main__':
    main()
