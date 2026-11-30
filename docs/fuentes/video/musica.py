"""Música del video de Factorum: tres bandas sonoras orquestales de tráiler, sintetizadas desde cero.

Las tres siguen la misma grilla que el video (grilla.js): cada escena empieza en un tramo de 2 s y
los golpes caen en los cortes. Cambia todo lo demás:

  A  «Tema heroico»     Do menor, 12/8 con la negra con punto a 120 (el compás = un tramo).
                        Un motivo de cuatro notas (do-re-mib-lab) que el piano dice solo, las
                        cuerdas repiten sobre un galope de corcheas y las trompas toman en el
                        clímax; i-VI-III-VII y un final en Do mayor, luminoso, con el logo.
  B  «Pulso y tensión»  Mi menor, 4/4 a 120. Ostinato de cuerdas en semicorcheas staccato,
                        «braams» graves en los golpes, taikos, un reloj col legno en el caos,
                        subidas con un tiempo de silencio antes de los golpes grandes y un coro
                        «aah» con formantes en el clímax.
  C  «Emotivo y grande» Re mayor, negra a 60 (dos negras por tramo). Piano íntimo con mucha sala
                        y cuerdas suaves; crece despacio hasta el clímax con toda la orquesta y
                        el coro, y el final respira con el piano solo.

Uso:  python musica.py --variante a [salida.wav]      (sin salida: musica-a.wav en el directorio actual)
      python musica.py --variante b --medir           (genera y mide: LUFS, pico, espectro, golpes)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np
from scipy.io import wavfile

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import orquesta as o  # noqa: E402
from orquesta import SR  # noqa: E402


def leer_grilla() -> dict:
    texto = (AQUI / 'grilla.js').read_text(encoding='utf-8')
    return json.loads(texto[texto.index('{'):texto.rindex('}') + 1])


GRILLA = leer_grilla()
DUR = float(GRILLA['duracion'])
TRAMO = float(GRILLA['tramo'])
ESCENAS = GRILLA['escenas']
E = {e['id']: float(e['t']) for e in ESCENAS}
GOLPES = [(float(e['t']), e['golpe']) for e in ESCENAS if e['golpe']]
COMPASES = int(round(DUR / TRAMO))


def k_(t: float) -> int:
    return int(round(t / TRAMO))


PISTAS = {  # volumen, envío a la sala
    'cuerdas': (1.0, 0.38), 'melodia': (1.0, 0.36), 'ostinato': (1.0, 0.2), 'metales': (1.0, 0.42),
    'piano': (1.0, 0.4), 'coro': (1.0, 0.5), 'perc': (1.0, 0.16), 'fx': (1.0, 0.3), 'sub': (1.0, 0.0),
}


def linea(mesa, pista, notas, t0, unidad, vel, octavas=(0,), solape=0.12, **kw):
    """Una melodía legato de cuerdas: cada nota se pisa apenas con la siguiente."""
    for desde, m, largo in notas:
        for oc in octavas:
            s = o.cuerdas([m + oc], largo * unidad + solape, vel, ataque=kw.get('ataque', 0.07),
                          final=kw.get('final', 0.3), pan=kw.get('pan', -0.25), ancho=kw.get('ancho', 0.35),
                          voces=kw.get('voces', 6), vib=kw.get('vib', 0.005))
            mesa.poner(pista, s, t0 + desde * unidad, kw.get('gan', 1.0) * (0.75 if oc > 0 else 1.0))


def melodia_metales(mesa, notas, t0, unidad, vel, octavas=(0,), pan=-0.2, gan=1.0):
    for desde, m, largo in notas:
        for oc in octavas:
            s = o.metales([m + oc], largo * unidad + 0.08, vel, pan=pan + (0.15 if oc else 0), ataque=0.07, final=0.3)
            mesa.poner('metales', s, t0 + desde * unidad, gan)


# ================================================================================================
# A. Tema heroico: Do menor, 12/8 (negra con punto = 120). Un compás = un tramo de 2 s.
# ================================================================================================
def variante_a() -> o.Mesa:
    o.semilla(1201)
    mesa = o.Mesa(DUR, PISTAS)
    C8 = TRAMO / 12          # la corchea
    AC = {  # bajo, acorde en la zona media
        'Cm': (36, [60, 63, 67]), 'Ab': (32, [60, 63, 68]), 'Eb': (39, [58, 63, 67]), 'Bb': (34, [58, 62, 65]),
        'G': (31, [59, 62, 67]), 'Gsus': (31, [60, 62, 67]), 'C': (36, [60, 64, 67]), 'F/C': (36, [60, 65, 69]),
    }
    SEC = ['Cm', 'Ab', 'Eb', 'Bb', 'G', 'Cm', 'Ab', 'Eb', 'Bb', 'Cm', 'Ab', 'Eb', 'Bb', 'G', 'Cm', 'Ab', 'Eb',
           'Bb', 'Ab', 'G', 'Cm', 'Ab', 'Eb', 'Bb', 'C', 'F/C', 'C', 'C', 'C', 'C']
    # El motivo: do-re-mib | LAB, y la respuesta que baja. (compás, corchea, nota, corcheas)
    P1 = [(0, 0, 72, 6), (0, 6, 74, 3), (0, 9, 75, 3), (1, 0, 80, 12), (2, 0, 79, 6), (2, 6, 77, 3), (2, 9, 75, 3), (3, 0, 74, 12)]
    # La versión que crece: después del lab sube hasta el do agudo.
    P2 = [(0, 0, 72, 6), (0, 6, 74, 3), (0, 9, 75, 3), (1, 0, 80, 6), (1, 6, 82, 3), (1, 9, 84, 3),
          (2, 0, 82, 6), (2, 6, 80, 3), (2, 9, 79, 3), (3, 0, 77, 6), (3, 6, 74, 6)]

    def frase(f, k0, trans=0):
        return [((c * 12 + e), m + trans, d) for c, e, m, d in f], k0 * TRAMO

    for k in range(COMPASES):
        t0 = k * TRAMO
        bajo, ac = AC[SEC[k]]
        sec = ('caos' if t0 < E['hasta'] else 'quiebre' if t0 < E['logo'] else 'tema' if t0 < E['revision']
               else 'montaje' if t0 < E['tusdatos'] else 'subida' if t0 < E['servidor'] else 'climax' if t0 < E['cierre'] else 'cierre')

        # Colchón de cuerdas graves y medias.
        if sec != 'cierre':
            v = {'caos': 0.3 + 0.06 * k, 'quiebre': 0.55, 'tema': 0.55, 'montaje': 0.65, 'subida': 0.75, 'climax': 0.85}[sec]
            if sec == 'quiebre':
                mesa.poner('cuerdas', o.cuerdas([31, 43], TRAMO, 0.5, ataque=0.8, final=0.15, pan=0.35, tremolo=True), t0, 1.0)
                mesa.poner('cuerdas', o.cuerdas([62, 67, 72], TRAMO * 0.5, 0.5, ataque=0.5, final=0.3, pan=0.1), t0, 0.7)
                mesa.poner('cuerdas', o.cuerdas([62, 67, 71], TRAMO * 0.42, 0.6, ataque=0.2, final=0.08, pan=0.1), t0 + 1.0, 0.8)
            elif sec == 'subida':
                mesa.poner('cuerdas', o.cuerdas([31, 43, 50], TRAMO - 0.17, 0.8, ataque=0.3, final=0.02, pan=0.35, tremolo=True), t0, 1.1)
                mesa.poner('cuerdas', o.cuerdas([67, 71, 74, 79], TRAMO - 0.17, 0.75, ataque=1.2, final=0.02, pan=-0.1, tremolo=True), t0, 0.8)
            else:
                mesa.poner('cuerdas', o.cuerdas([bajo, bajo + 12], TRAMO + 0.25, v, ataque=0.25 if k else 1.2, final=0.5, pan=0.4, ancho=0.4), t0, 0.9)
                if sec != 'caos' or k >= 2:
                    mesa.poner('cuerdas', o.cuerdas(ac, TRAMO + 0.25, v * 0.9, ataque=0.3, final=0.5, pan=0.05, ancho=0.7), t0, 0.55)
                if sec in ('montaje', 'climax'):
                    mesa.poner('cuerdas', o.cuerdas([m + 12 for m in ac], TRAMO + 0.25, v, ataque=0.25, final=0.5, pan=-0.35, ancho=0.5), t0, 0.4)

        # El galope: corcheas de 12/8 con acento en cada negra con punto (TA-ta-ta).
        if sec in ('tema', 'montaje', 'climax') or (sec == 'caos' and k >= 2):
            for e in range(12):
                pulso, sub = divmod(e, 3)
                nota = (bajo + 12 if bajo < 36 else bajo) + 12
                if sub == 2 and pulso in (1, 3):
                    nota += 7
                if pulso == 2 and sub == 0:
                    nota += 12
                acento = 1.0 if sub == 0 else 0.62
                if sec == 'caos':
                    g, br = 0.25 + 0.2 * (k - 2) + 0.12 * e / 12, 1600
                else:
                    g, br = {'tema': (0.6, 2200), 'montaje': (0.72, 2800), 'climax': (0.85, 3300)}[sec]
                mesa.poner('ostinato', o.staccato(nota, g * acento, 0.12, br, pan=0.35, voces=3), t0 + e * C8, 0.9)
                if sec in ('montaje', 'climax') or (sec == 'tema' and k >= 9):
                    alta = ac[e % 3 if sub else 0] + 12 * (sec != 'tema')
                    mesa.poner('ostinato', o.staccato(alta, g * acento * 0.8, 0.1, br + 600, pan=-0.4, voces=3), t0 + e * C8, 0.55)

        # Percusión.
        if sec == 'caos' and k == 2:
            mesa.poner('perc', o.timbal(36, 0.45), t0, 0.8)
        if sec == 'tema' or sec == 'montaje' or sec == 'climax':
            for pulso in range(4):
                tp = t0 + pulso * 3 * C8
                if pulso in (0, 2):
                    mesa.poner('perc', o.bombo(0.7 if sec == 'tema' else 0.85), tp, 0.8)
                if sec != 'tema' or k >= 9:
                    mesa.poner('perc', o.taiko(0.5, 80), tp + 2 * C8, 0.45)
                if sec == 'climax':
                    mesa.poner('perc', o.taiko(0.75, 62), tp, 0.6)
            mesa.poner('perc', o.timbal(bajo + 12 if bajo < 36 else bajo, 0.7), t0, 0.7)

    # La melodía: el piano la dice solo, las cuerdas la repiten, las trompas la toman en el clímax.
    notas, t0 = frase(P1, 0, -12)
    for desde, m, largo in notas:
        mesa.poner('piano', o.piano(m, largo * C8 + 0.05, 0.5), t0 + desde * C8, 1.0)
        if desde % 12 == 0:
            b = AC[SEC[desde // 12]][0] + 12
            mesa.poner('piano', o.piano(b, 1.9, 0.38), t0 + desde * C8, 0.8)
            mesa.poner('piano', o.piano(b + 7, 1.6, 0.3), t0 + desde * C8 + 3 * C8, 0.7)
    notas, t0 = frase(P1, k_(E['logo']))
    linea(mesa, 'melodia', notas, t0, C8, 0.6, octavas=(0,))
    notas, t0 = frase(P2, k_(E['logo']) + 4)
    linea(mesa, 'melodia', notas, t0, C8, 0.68, octavas=(0, -12), gan=1.0)
    notas, t0 = frase(P1, k_(E['revision']))
    linea(mesa, 'melodia', notas, t0, C8, 0.75, octavas=(0, 12), gan=0.95)
    melodia_metales(mesa, [(d, m - 12, la) for d, m, la in notas], t0, C8, 0.55, gan=0.6)
    notas, t0 = frase(P2, k_(E['servidor']))
    melodia_metales(mesa, [(d, m - 12, la) for d, m, la in notas], t0, C8, 0.95, octavas=(0, -12), gan=1.2)
    linea(mesa, 'melodia', notas, t0, C8, 0.85, octavas=(0, 12), gan=0.8)
    for i, nombre in enumerate(SEC[k_(t0):k_(t0) + 4]):
        bajo, ac = AC[nombre]
        mesa.poner('coro', o.coro([bajo + 24] + ac + [ac[-1] + 5 if nombre == 'Cm' else ac[1] + 12], TRAMO + 0.1, 0.75, ataque=0.25, final=0.4), t0 + i * TRAMO, 0.6)
    # Final: el motivo en mayor (do-re-mi | la, sobre Fa) y el do que se queda.
    t0 = E['cierre']
    FIN = [(0, 60, 6), (6, 62, 3), (9, 64, 3), (12, 69, 12), (24, 67, 6), (30, 72, 30)]
    melodia_metales(mesa, FIN, t0, C8, 0.85, octavas=(0, 12), gan=1.0)
    largo = DUR - t0 - 2.6
    mesa.poner('cuerdas', o.cuerdas([24, 36, 43], largo, 0.75, ataque=0.05, final=2.4, pan=0.35), t0, 1.0)
    mesa.poner('cuerdas', o.cuerdas([60, 64, 67, 72], largo, 0.7, ataque=0.08, final=2.4, pan=0.0, ancho=0.8), t0, 0.6)
    mesa.poner('cuerdas', o.cuerdas([76, 79, 84], largo - 1.5, 0.55, ataque=1.5, final=2.5, pan=-0.3, vib=0.006), t0 + 1.0, 0.45)
    mesa.poner('coro', o.coro([60, 64, 67, 72, 76], largo - 0.5, 0.7, ataque=0.3, final=2.6), t0, 0.7)
    mesa.poner('metales', o.metales([48, 55, 60, 64], 4.0, 0.7, ataque=0.05, final=1.8), t0, 0.7)

    # Golpes en los cortes.
    for t, g in GOLPES:
        if g == 3:
            mesa.poner('perc', o.bombo(1.0, 54), t, 1.1)
            mesa.poner('perc', o.timbal(36, 1.0), t, 1.0)
            mesa.poner('fx', o.platillo(0.9, 4.0), t, 1.0)
            mesa.poner('sub', o.caida_sub(3.0, 60, 30), t, 0.9)
            if t < E['cierre']:
                mesa.poner('metales', o.metales([36, 43, 48], 1.6, 0.95, ataque=0.03, final=0.8, voces=4), t, 0.9)
        elif g == 2:
            mesa.poner('perc', o.bombo(0.85, 56), t, 0.9)
            mesa.poner('fx', o.platillo(0.55, 2.5, 0.35), t, 0.6)
        else:
            mesa.poner('perc', o.timbal(36, 0.85), t, 0.9)
            mesa.poner('perc', o.bombo(0.8), t, 0.8)
            mesa.poner('fx', o.platillo(0.4, 1.8, -0.3), t, 0.6)
    # Subidas: redoble de timbal en Sol, cuerdas en trémolo y un respiro de una corchea antes del golpe.
    for t in (E['hasta'], E['tusdatos']):
        fuerte = t == E['tusdatos']
        mesa.poner('perc', o.redoble(43, TRAMO - C8 - 0.05, 0.1, 0.8 if fuerte else 0.6), t + 0.25, 1.0)
        mesa.poner('fx', o.subida(TRAMO - C8, 300, 9000, 43), t, 0.5 if fuerte else 0.35)
        mesa.callar(t + TRAMO - C8, t + TRAMO, ['cuerdas', 'melodia', 'ostinato', 'perc', 'metales', 'coro', 'fx'])
    mesa.callar(E['tusdatos'] - C8, E['tusdatos'], ['ostinato', 'perc'])
    # La orquesta entera corta una corchea y llega el Do mayor.
    mesa.callar(E['cierre'] - C8, E['cierre'], ['ostinato', 'perc', 'cuerdas', 'melodia', 'metales', 'coro'])
    return mesa


# ================================================================================================
# B. Pulso y tensión: Mi menor, 4/4 a 120. Un compás = un tramo de 2 s.
# ================================================================================================
def variante_b() -> o.Mesa:
    o.semilla(2402)
    mesa = o.Mesa(DUR, PISTAS)
    NEGRA = TRAMO / 4
    S16 = NEGRA / 4
    AC = {
        'Em': (40, [59, 64, 67]), 'C': (36, [60, 64, 67]), 'Am': (45, [57, 60, 64]), 'B': (35, [59, 63, 66]),
        'G': (43, [59, 62, 67]), 'D': (38, [57, 62, 66]), 'F/E': (40, [57, 60, 65]),
    }
    SEC = ['Em', 'Em', 'F/E', 'Em', 'B', 'Em', 'C', 'Am', 'B', 'Em', 'C', 'Am', 'B', 'C', 'Em', 'C', 'G', 'D',
           'C', 'B', 'Em', 'C', 'G', 'D', 'Em', 'Em', 'Em', 'Em', 'Em', 'Em']
    ACENTOS = {0, 3, 6, 9, 12, 14}      # 3+3+3+3+2+2

    for k in range(COMPASES):
        t0 = k * TRAMO
        bajo, ac = AC[SEC[k]]
        sec = ('caos' if t0 < E['hasta'] else 'quiebre' if t0 < E['logo'] else 'tema' if t0 < E['revision']
               else 'montaje' if t0 < E['tusdatos'] else 'subida' if t0 < E['servidor'] else 'climax' if t0 < E['cierre'] else 'cierre')
        raiz = (bajo if bajo >= 40 else bajo + 12) + 12

        # El reloj del caos: col legno en cada negra, en corcheas al final.
        if sec in ('caos', 'quiebre'):
            paso = NEGRA if k < 3 else NEGRA / 2
            for i in range(int(TRAMO / paso)):
                mesa.poner('perc', o.tic(0.7 if i % 2 == 0 else 0.5, 0.3), t0 + i * paso, 0.8 + 0.1 * k)

        # Colchón: graves sostenidos y el acorde, más brillante a medida que avanza.
        if sec in ('caos', 'tema', 'montaje', 'climax'):
            v = {'caos': 0.3 + 0.05 * k, 'tema': 0.5, 'montaje': 0.6, 'climax': 0.75}[sec]
            mesa.poner('cuerdas', o.cuerdas([bajo - 12 if bajo >= 40 else bajo, bajo + (0 if bajo >= 40 else 12)], TRAMO + 0.2, v,
                                            ataque=0.2 if k else 1.0, final=0.4, pan=0.4, ancho=0.3), t0, 0.8)
            if sec != 'caos' or k >= 2:
                mesa.poner('cuerdas', o.cuerdas(ac, TRAMO + 0.2, v * 0.85, ataque=0.25, final=0.4, pan=-0.05, ancho=0.7), t0, 0.5)

        # Ostinato en semicorcheas: celli abajo; violas desde el tema; violines en montaje y clímax.
        if sec in ('caos', 'tema', 'montaje', 'climax', 'subida'):
            for s in range(16):
                if sec == 'caos' and k < 2 and s % 2:
                    continue
                if sec == 'subida' and s >= 12:
                    break
                ac_ = s in ACENTOS
                nota = raiz + (12 if s in (6, 14) else 0)
                if sec == 'caos':
                    g, br = 0.3 + 0.12 * k, 2200 + 400 * k
                else:
                    g, br = {'tema': (0.65, 3600), 'montaje': (0.75, 4400), 'climax': (0.85, 5200), 'subida': (0.8, 5000)}[sec]
                mesa.poner('ostinato', o.staccato(nota, g * (1.0 if ac_ else 0.55), 0.07, br, pan=0.35), t0 + s * S16, 1.0)
                if sec in ('montaje', 'climax', 'subida') or (sec == 'tema' and k >= 9):
                    alto = ac[(s // 2) % 3] + 12 * (sec in ('climax',))
                    mesa.poner('ostinato', o.staccato(alto, g * (0.9 if ac_ else 0.5), 0.06, br + 800, pan=-0.4), t0 + s * S16, 0.55)
                if sec in ('montaje', 'climax') and s % 2 == 0:
                    mesa.poner('ostinato', o.staccato(raiz + 12 + (7 if s % 8 == 4 else 0), g * 0.6, 0.06, br + 1500, pan=-0.6), t0 + s * S16, 0.35)
                if s in ACENTOS and sec in ('tema', 'montaje', 'climax'):
                    mesa.poner('ostinato', o.staccato(raiz - 12, g * 0.7, 0.09, 1200, pan=0.45), t0 + s * S16, 0.5)

        # Taikos: un patrón sincopado que se llena; redoble antes de los golpes.
        if sec in ('tema', 'montaje', 'climax'):
            patron = [(0, 1.0, 62), (6, 0.7, 80), (8, 0.85, 62), (11, 0.6, 95), (12, 0.9, 70), (14, 0.7, 80)]
            if sec != 'tema':
                patron += [(3, 0.55, 95), (10, 0.5, 95), (15, 0.6, 110)]
            for s, v, f in patron:
                mesa.poner('perc', o.taiko(v, f, pan=0.15 if f > 75 else -0.1), t0 + s * S16, 0.85)
            if sec == 'climax':
                for b in range(4):
                    mesa.poner('perc', o.bombo(0.9, 56), t0 + b * NEGRA, 0.8)
        if sec == 'caos' and k >= 2:
            mesa.poner('perc', o.taiko(0.6, 60), t0, 0.8)
            mesa.poner('perc', o.taiko(0.45, 60), t0 + 2.5 * NEGRA, 0.7)

        # Metales: acordes graves que respiran desde el montaje.
        if sec in ('montaje',):
            mesa.poner('metales', o.metales([bajo, bajo + 7, bajo + 12], TRAMO * 0.9, 0.6, ataque=0.25, final=0.3, oscuro=1.3), t0, 0.7)

    # Un motivo en las trompas (mi-sol-mi | la | fa#-re#) a mitad del tema, y el himno del clímax.
    t0 = E['lee'] + 2 * TRAMO
    melodia_metales(mesa, [(0, 64, 4), (4, 67, 2), (6, 64, 2), (8, 69, 4), (12, 66, 2), (14, 63, 2)], t0, NEGRA, 0.55, gan=0.6)
    t0 = E['servidor']
    HIMNO = [(0, 76, 4), (4, 79, 2), (6, 78, 1), (7, 76, 1), (8, 74, 4), (12, 78, 2), (14, 81, 2)]
    melodia_metales(mesa, [(d, m - 12, la) for d, m, la in HIMNO], t0, NEGRA, 0.95, octavas=(0, 12), gan=1.0)
    linea(mesa, 'melodia', HIMNO, t0, NEGRA, 0.8, octavas=(0,), gan=0.7)
    for i, nombre in enumerate(['Em', 'C', 'G', 'D']):
        bajo, ac = AC[nombre]
        mesa.poner('coro', o.coro([m + 12 for m in ac] + [ac[0]], TRAMO + 0.1, 0.8, ataque=0.25, final=0.4), t0 + i * TRAMO, 0.75)

    # Golpes: braams en los grandes y medianos; taiko y platillo en los chicos.
    for t, g in GOLPES:
        raiz = AC[SEC[k_(t)]][0]
        raiz = raiz if raiz >= 38 else raiz + 12
        if g == 3:
            mesa.poner('metales', o.braam(raiz, 4.5 if t == E['cierre'] else 3.2, 1.0, 2200), t, 0.95)
            mesa.poner('perc', o.bombo(1.0, 52), t, 1.1)
            mesa.poner('perc', o.taiko(1.0, 55), t, 1.0)
            mesa.poner('fx', o.platillo(1.0, 4.5), t, 1.0)
            mesa.poner('sub', o.caida_sub(4.0, 62, 28), t, 1.0)
        elif g == 2:
            mesa.poner('metales', o.braam(raiz, 2.2, 0.8, 1700), t, 0.75)
            mesa.poner('perc', o.taiko(1.0, 58), t, 1.0)
            mesa.poner('perc', o.bombo(0.8), t, 0.8)
            mesa.poner('fx', o.platillo(0.6, 2.5), t, 0.7)
            mesa.poner('sub', o.caida_sub(2.0, 55, 30), t, 0.5)
        else:
            mesa.poner('perc', o.taiko(1.0, 60), t, 1.0)
            mesa.poner('perc', o.bombo(0.6), t, 0.6)
            mesa.poner('fx', o.platillo(0.45, 1.6, -0.3), t, 0.6)
    # Subidas y el silencio de un tiempo antes de los dos golpes grandes.
    for t in (E['hasta'], E['tusdatos']):
        fuerte = t == E['tusdatos']
        mesa.poner('fx', o.subida(TRAMO - NEGRA, 200, 10000, 40), t, 0.65 if fuerte else 0.5)
        for i in range(12):
            v = 0.25 + 0.6 * i / 11
            mesa.poner('perc', o.taiko(v, 90 if i % 2 else 75), t + NEGRA * 1.5 + i * S16 * (2 if i < 4 else 1) - (0 if i < 4 else S16 * 4), 0.6)
        if not fuerte:
            mesa.poner('cuerdas', o.cuerdas([35, 47], TRAMO - NEGRA, 0.6, ataque=1.0, final=0.02, pan=0.3, tremolo=True), t, 0.8)
        mesa.callar(t + TRAMO - NEGRA, t + TRAMO)
    mesa.callar(E['cierre'] - NEGRA / 2, E['cierre'], ['ostinato', 'perc', 'cuerdas', 'melodia', 'coro', 'metales'])
    # Cierre: queda un mi grave, el coro en «u» y unas notas de piano que caen con la sala.
    t0 = E['cierre']
    largo = DUR - t0 - 3.0
    mesa.poner('cuerdas', o.cuerdas([28, 40, 47], largo, 0.6, ataque=0.05, final=2.8, pan=0.3), t0, 1.0)
    mesa.poner('cuerdas', o.cuerdas([64, 66, 71], largo - 1, 0.4, ataque=2.0, final=3.0, pan=-0.2, ancho=0.8), t0 + 0.5, 0.55)
    mesa.poner('coro', o.coro([52, 59, 64, 67], largo - 1, 0.55, vocal='u', ataque=1.5, final=3.0), t0 + 1.0, 0.7)
    for i, (m, dt) in enumerate([(88, 1.0), (83, 2.5), (79, 4.0), (76, 5.5), (71, 7.5)]):
        mesa.poner('piano', o.piano(m, 1.2, 0.55 - 0.05 * i, pedal=3.5), t0 + dt, 0.9)
    return mesa


# ================================================================================================
# C. Emotivo y grande: Re mayor, negra a 60. Un tramo = dos negras.
# ================================================================================================
def variante_c() -> o.Mesa:
    o.semilla(3603)
    mesa = o.Mesa(DUR, PISTAS)
    NEGRA = TRAMO / 2
    CO = NEGRA / 2
    AC = {
        'D': (38, [62, 66, 69]), 'A/C#': (37, [61, 64, 69]), 'Bm': (35, [62, 66, 71]), 'G': (31, [62, 67, 71]),
        'D/F#': (42, [62, 66, 69]), 'A': (33, [61, 64, 69]), 'Em7': (40, [62, 67, 71]), 'Asus': (33, [62, 64, 69]),
        'G/D': (38, [62, 67, 71]),
    }
    SEC = ['D', 'A/C#', 'Bm', 'G', 'Em7', 'D', 'A/C#', 'Bm', 'G', 'D/F#', 'G', 'A', 'Bm', 'G', 'D', 'A/C#', 'Bm',
           'G', 'Em7', 'Asus', 'D', 'A/C#', 'Bm', 'G', 'D', 'G/D', 'D', 'D', 'D', 'D']
    T1 = [(0, 74, 1), (1, 76, .5), (1.5, 78, .5), (2, 76, 2), (4, 74, 1), (5, 73, .5), (5.5, 71, .5), (6, 69, 1.5), (7.5, 71, .5)]
    T2 = [(0, 74, 1), (1, 76, .5), (1.5, 78, .5), (2, 81, 2), (4, 78, 1), (5, 76, .5), (5.5, 74, .5), (6, 76, 1), (7, 74, 1)]
    intens = lambda t: float(np.clip((t - E['logo']) / (E['servidor'] - E['logo']), 0, 1))  # noqa: E731

    for k in range(COMPASES):
        t0 = k * TRAMO
        bajo, ac = AC[SEC[k]]
        sec = ('intimo' if t0 < E['hasta'] else 'quiebre' if t0 < E['logo'] else 'crece' if t0 < E['tusdatos']
               else 'subida' if t0 < E['servidor'] else 'climax' if t0 < E['cierre'] else 'cierre')
        x = intens(t0)

        # Piano: arpegio en corcheas (bajo, quinta, décima, quinta), siempre presente salvo en el clímax.
        if sec in ('intimo', 'quiebre', 'crece') or (sec == 'cierre' and k <= 26):
            b = bajo + 12 if bajo < 40 else bajo
            figura = [b, b + 7, ac[1] + (12 if ac[1] < b + 12 else 0), b + 7]
            if sec == 'quiebre':
                figura = [b, b + 7, b + 14, b + 19]
            for i, m in enumerate(figura):
                v = (0.42 if i == 0 else 0.3) + 0.15 * x
                mesa.poner('piano', o.piano(m, CO * (4 - i) + 0.2, v, pedal=1.0), t0 + i * CO, 0.9)

        # Cuerdas: un colchón suave que entra a los 4 s y crece de a poco.
        if sec in ('intimo', 'quiebre', 'crece', 'subida', 'climax') and t0 >= E['cae']:
            v = 0.25 + 0.5 * x + (0.2 if sec == 'climax' else 0)
            mesa.poner('cuerdas', o.cuerdas([bajo, bajo + 12], TRAMO + 0.4, v, ataque=0.6 if sec != 'climax' else 0.15, final=0.7,
                                            pan=0.4, ancho=0.4, vib=0.004), t0, 0.85)
            mesa.poner('cuerdas', o.cuerdas(ac, TRAMO + 0.4, v * 0.9, ataque=0.7 if sec != 'climax' else 0.2, final=0.7, pan=-0.05, ancho=0.8), t0, 0.55)
            if x > 0.45 or sec == 'climax':
                mesa.poner('cuerdas', o.cuerdas([m + 12 for m in ac], TRAMO + 0.4, v * 0.9, ataque=0.5, final=0.7, pan=-0.35, ancho=0.5), t0, 0.35 + 0.15 * x)

        # Pulso de corcheas en las cuerdas medias, desde el montaje.
        if t0 >= E['revision'] and sec in ('crece', 'climax'):
            for i in range(4):
                v = 0.5 + 0.3 * x + (0.1 if sec == 'climax' else 0)
                mesa.poner('ostinato', o.staccato(ac[0] - 12 if i % 2 == 0 else ac[2] - 12, v, 0.22, 1600, pan=0.25, voces=4),
                           t0 + i * CO, 0.6)

        # Trompas: acordes que respiran desde los 20 s.
        if t0 >= E['controla'] and sec in ('crece', 'climax'):
            mesa.poner('metales', o.metales([ac[0] - 12, ac[1] - 12, ac[2] - 12], TRAMO * 0.95, 0.35 + 0.45 * x + (0.15 if sec == 'climax' else 0),
                                            ataque=0.35 if sec != 'climax' else 0.08, final=0.4, pan=-0.25), t0, 0.55)

        # Percusión: timbal suave en cada tramo desde los 24 s; bombo en el clímax.
        if t0 >= E['constata'] and sec in ('crece', 'climax'):
            mesa.poner('perc', o.timbal(bajo + 12 if bajo < 38 else bajo, 0.35 + 0.4 * x), t0, 0.7)
            if t0 >= E['revision']:
                mesa.poner('perc', o.timbal(bajo + 12 if bajo < 38 else bajo, 0.3 + 0.3 * x), t0 + NEGRA, 0.5)
        if sec == 'climax':
            for b in range(2):
                mesa.poner('perc', o.bombo(0.75, 56), t0 + b * NEGRA, 0.8)
                mesa.poner('perc', o.taiko(0.45, 75), t0 + b * NEGRA + CO, 0.4)

    # La melodía: el piano solo, después los celli, los violines, y en el clímax todos con el coro.
    for d, m, la in T1:
        mesa.poner('piano', o.piano(m, la * NEGRA + 0.05, 0.55, pedal=1.5), d * NEGRA, 1.0)
    mesa.poner('piano', o.piano(69, 1.5, 0.45, pedal=2), E['hasta'], 0.9)
    mesa.poner('piano', o.piano(71, 1.0, 0.4, pedal=2), E['hasta'] + 1.0, 0.9)
    linea(mesa, 'melodia', [(d, m - 12, la) for d, m, la in T1], E['logo'], NEGRA, 0.5, pan=0.3, ataque=0.15, gan=1.0)
    linea(mesa, 'melodia', T2, E['logo'] + 4 * TRAMO, NEGRA, 0.55, ataque=0.12, gan=0.9)
    linea(mesa, 'melodia', T1, E['revision'], NEGRA, 0.65, octavas=(0, 12), ataque=0.1, gan=0.9)
    linea(mesa, 'melodia', [(8 + 0, 74, 1), (9, 76, 1)], E['revision'], NEGRA, 0.7, octavas=(0, 12), gan=0.8)
    t0 = E['servidor']
    linea(mesa, 'melodia', T2, t0, NEGRA, 0.85, octavas=(0, 12), ataque=0.06, gan=0.9)
    melodia_metales(mesa, [(d, m - 12, la) for d, m, la in T2], t0, NEGRA, 0.9, octavas=(0,), gan=1.1)
    for i, nombre in enumerate(['D', 'A/C#', 'Bm', 'G']):
        bajo, ac = AC[nombre]
        mesa.poner('coro', o.coro([ac[0] - 12, ac[1], ac[2]] + [m + 12 for m in ac], TRAMO + 0.15, 0.85, ataque=0.2, final=0.5), t0 + i * TRAMO, 0.7)
    mesa.poner('coro', o.coro([62, 69], E['servidor'] - E['revision'] - 0.5, 0.45, vocal='u', ataque=3.0, final=0.6), E['revision'] + 0.5, 0.5)

    # Golpes: en C son acentos (timbal y graves) más que golpes, salvo el clímax y el cierre.
    for t, g in GOLPES:
        bajo = AC[SEC[k_(t)]][0]
        if g == 3:
            fin = t == E['cierre']
            mesa.poner('perc', o.timbal(38, 1.0), t, 1.0)
            mesa.poner('perc', o.bombo(1.0, 54), t, 1.1)
            mesa.poner('fx', o.platillo(0.5 if t == E['logo'] else 0.9, 4.5), t, 0.9)
            mesa.poner('sub', o.caida_sub(3.0, 55, 32, 0.5 if t == E['logo'] else 1.0), t, 0.7)
            if t == E['logo']:
                mesa.poner('coro', o.coro([62, 69, 74], 3.6, 0.4, vocal='u', ataque=0.6, final=1.0), t, 0.6)
            if fin:
                mesa.poner('metales', o.metales([38, 50, 57, 62, 66], 2.6, 0.8, ataque=0.04, final=2.0), t, 0.75)
        elif g == 2:
            mesa.poner('perc', o.timbal(bajo + 12 if bajo < 38 else bajo, 0.95), t, 1.0)
            mesa.poner('perc', o.bombo(0.9 if t > E['servidor'] else 0.6), t, 0.9 if t > E['servidor'] else 0.7)
            mesa.poner('fx', o.platillo(0.7 if t > E['servidor'] else 0.45, 3.0, 0.3), t, 0.8)
            mesa.poner('perc', o.taiko(0.85, 62), t, 0.8)
        else:
            mesa.poner('perc', o.timbal(bajo + 12 if bajo < 38 else bajo, 0.8), t, 0.9)
            mesa.poner('perc', o.bombo(0.5), t, 0.5)
    for t, fuerte in ((E['hasta'], 0.45), (E['tusdatos'], 1.0)):
        mesa.poner('fx', o.platillo_al_reves(TRAMO - 0.08), t, fuerte * 0.7)
        mesa.poner('perc', o.redoble(45, TRAMO - 0.3, 0.05, 0.4 + 0.45 * fuerte), t, 0.9)
    mesa.callar(E['tusdatos'] - CO / 2, E['tusdatos'], ['ostinato', 'perc', 'melodia'])
    mesa.poner('perc', o.timbal(45, 0.9), E['tusdatos'], 0.9)
    mesa.poner('cuerdas', o.cuerdas([57, 62, 64, 69, 74], TRAMO - 0.05, 0.85, ataque=1.4, final=0.1, pan=0, ancho=0.8, tremolo=True), E['tusdatos'], 0.6)
    mesa.poner('coro', o.coro([57, 62, 64, 69], TRAMO, 0.7, ataque=1.6, final=0.15), E['tusdatos'], 0.5)

    # Final que respira: el acorde grande se abre y queda el piano diciendo el motivo una vez más.
    t0 = E['cierre']
    largo = DUR - t0 - 2.8
    mesa.poner('cuerdas', o.cuerdas([26, 38, 45], largo, 0.6, ataque=0.05, final=2.6, pan=0.35), t0, 1.0)
    mesa.poner('cuerdas', o.cuerdas([62, 66, 69, 74], 3.5, 0.8, ataque=0.06, final=3.0, pan=0, ancho=0.8), t0, 0.7)
    mesa.poner('cuerdas', o.cuerdas([66, 69, 74, 76, 78], largo - 2, 0.4, ataque=2.5, final=3.0, pan=-0.2, ancho=0.8, vib=0.005), t0 + 2.0, 0.6)
    mesa.poner('coro', o.coro([50, 57, 62, 66, 69, 74], 3.0, 0.8, ataque=0.06, final=2.5), t0, 0.7)
    for d, m, la in [(0, 74, 1), (1, 76, .5), (1.5, 78, .5), (2, 76, 1.5), (3.5, 74, 4)]:
        mesa.poner('piano', o.piano(m, la * NEGRA, 0.5, pedal=3.0), t0 + 2 * TRAMO + d * NEGRA, 1.0)
    for i, m in enumerate([50, 57, 62, 64, 66]):
        mesa.poner('piano', o.piano(m, 4.0 - i * 0.3, 0.38, pedal=3.0), t0 + 2 * TRAMO + 3.5 * NEGRA + i * 0.18, 0.8)
    return mesa


VARIANTES = {'a': variante_a, 'b': variante_b, 'c': variante_c}
NOMBRES = {'a': 'Tema heroico', 'b': 'Pulso y tensión', 'c': 'Emotivo y grande'}
MEZCLA = {  # volumen por pista en cada variante (se ajustó midiendo cada pista por tramo)
    'a': {'cuerdas': 1.0, 'melodia': 1.0, 'ostinato': 1.0, 'metales': 0.5, 'piano': 1.0, 'coro': 1.6, 'perc': 0.45, 'fx': 1.0, 'sub': 0.22},
    'b': {'cuerdas': 0.9, 'melodia': 0.8, 'ostinato': 1.0, 'metales': 0.6, 'piano': 1.0, 'coro': 1.6, 'perc': 0.5, 'fx': 1.0, 'sub': 0.25},
    'c': {'cuerdas': 1.0, 'melodia': 1.0, 'ostinato': 0.7, 'metales': 0.5, 'piano': 1.25, 'coro': 1.5, 'perc': 0.45, 'fx': 0.9, 'sub': 0.2},
}
SALA = {'a': 2.6, 'b': 2.3, 'c': 3.0}
# La mano del director: volumen general por tramo, en dB (se interpola entre los puntos).
DINAMICA = {
    'a': [(0, -6), (8, -4), (9.8, -2), (10, -3), (27.9, -2), (28, -1.5), (38, -1), (40, 0.5), (48, 0.5), (52, -1.5), (60, -4)],
    'b': [(0, -5), (8, -4), (10, -3.5), (27.9, -3), (28, -1.5), (38, -1), (40, 0.5), (48, 0.5), (50, -1), (60, -3)],
    'c': [(0, -8), (8, -7.5), (10, -6.5), (20, -5), (28, -3), (38, -1), (40, 0.5), (48, 0.5), (52, -2), (60, -4)],
}


def generar(variante: str, objetivo_lufs: float = -14.0) -> tuple[np.ndarray, dict]:
    mesa = VARIANTES[variante]()
    for k, v in MEZCLA[variante].items():
        mesa.conf[k] = (v, mesa.conf[k][1])
    mezcla, pistas = mesa.mezclar(o.sala(SALA[variante]))
    mezcla *= mesa.dinamica(DINAMICA[variante])
    # Bus: fuera lo que está debajo de los 30 Hz, un poco menos de barro, más aire; compresión suave.
    x = o.filtro(mezcla, 30, 'high', 2)
    x = o.pico(x, 260, 1.0, -2.0)
    x = o.pico(x, 2600, 0.8, 1.5)
    x = o.estante(x, 6000, 3.0)
    x = x / (np.sqrt((x ** 2).mean()) + 1e-12) * 0.1
    x, red_comp = o.compresor(x, umbral_db=-22, ratio=1.8, ataque=0.03, relajo=0.35, rodilla=10)
    # Entrada de 20 ms y cola: que la sala cierre con el logo (fundido del último segundo, sin
    # silencio muerto).
    n = x.shape[1]
    f = np.ones(n)
    m = o.n_(1.2)
    f[-m:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, m))
    f[:o.n_(0.02)] = np.linspace(0, 1, o.n_(0.02)) ** 2
    x *= f
    g = 1.0
    for _ in range(5):
        y, red = o.limitador(x * g, techo_db=-1.8)
        l = o.lufs(y)
        g *= 10 ** ((objetivo_lufs - l) / 20)
    y, red = o.limitador(x * g, techo_db=-1.8)
    y[:, -o.n_(0.01):] *= np.linspace(1, 0, o.n_(0.01))
    info = {'lufs': o.lufs(y), 'pico_tp_db': 20 * np.log10(o.pico_verdadero(y).max()),
            'limitador_max_db': float(red.max()), 'limitador_medio_db': float(red.mean()),
            'compresor_max_db': float(red_comp.max()), 'pistas': pistas}
    return y, info


def guardar(y: np.ndarray, salida: str) -> int:
    q = np.clip(np.round(y.T * 32767), -32768, 32767).astype(np.int16)
    wavfile.write(salida, SR, q)
    return int((np.abs(q.astype(np.int32)) >= 32767).sum())


def medir(y: np.ndarray, info: dict, recortes: int) -> None:
    print(f"  sonoridad integrada: {info['lufs']:.1f} LUFS · pico verdadero: {info['pico_tp_db']:.2f} dBTP · "
          f"muestras recortadas: {recortes}")
    print(f"  limitador: máx {info['limitador_max_db']:.1f} dB, promedio {info['limitador_medio_db']:.2f} dB · "
          f"compresor del bus: máx {info['compresor_max_db']:.1f} dB")
    print(f"  primeras y últimas muestras: {np.abs(y[:, :48]).max():.5f} / {np.abs(y[:, -48:]).max():.5f} · "
          f"nivel en el último medio segundo: {20 * np.log10(np.sqrt((y[:, -o.n_(0.5):] ** 2).mean()) + 1e-12):.0f} dBFS")
    # Intensidad y espectro por tramo.
    bandas = [('sub', 20, 60), ('graves', 60, 250), ('medios', 250, 2000), ('presencia', 2000, 6000), ('aire', 6000, 16000)]
    print('  tramo   s    escena         RMS dB  LUFS  | ' + '  '.join(f'{b[0]:>9s}' for b in bandas))
    escena_de = {int(e['t'] // TRAMO): e['id'] for e in ESCENAS}
    for k in range(COMPASES):
        a, b = o.n_(k * TRAMO), o.n_((k + 1) * TRAMO)
        seg = y[:, a:b]
        rms = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-12)
        lu = o.corto_plazo(y, k * TRAMO, (k + 1) * TRAMO)
        esp = np.abs(np.fft.rfft(seg.mean(axis=0) * np.hanning(seg.shape[1]))) ** 2
        fr = np.fft.rfftfreq(seg.shape[1], 1 / SR)
        tot = esp[(fr >= 20) & (fr < 16000)].sum() + 1e-12
        partes = [10 * np.log10(esp[(fr >= lo) & (fr < hi)].sum() / tot + 1e-12) for _, lo, hi in bandas]
        print(f'  {k:5d} {k * TRAMO:5.0f}  {escena_de.get(k, ""):13s} {rms:6.1f} {lu:6.1f} | ' + '  '.join(f'{p:9.1f}' for p in partes))
    # Los golpes: dónde arranca el salto de energía grave (30-250 Hz) más fuerte cerca de cada corte,
    # medido contra lo que sonaba en los 100 ms anteriores.
    mono = y.mean(axis=0)
    hop = o.n_(0.002)

    def fuerza(x, ven):
        p = np.convolve(x ** 2, np.ones(o.n_(ven)) / o.n_(ven), mode='same')[::hop] + 1e-10
        antes = np.convolve(p, np.ones(40) / 40, mode='full')[:len(p)]       # promedio de los 80 ms previos
        return 10 * np.log10(p / np.concatenate([np.full(5, antes[0]), antes[:-5]]))

    # Salto de energía (grave o aguda, la que salte más) respecto de los 80 ms anteriores.
    f = np.maximum(fuerza(o.filtro(mono, [30, 300], 'band', 2), 0.012), fuerza(o.filtro(mono, 1500, 'high', 2), 0.004))
    print('  golpes (corte -> ataque más cercano que salta 4 dB en los chicos y 6 dB en los demás):')
    desv = []
    for t, g in GOLPES:
        c = int(round(t * SR / hop))
        ventana = np.arange(c - 50, c + 51)
        umbral = 4 if g == 1 else 6
        cand = [i for i in ventana if f[i] >= umbral and f[i] >= f[i - 1] and f[i] >= f[i + 1]]
        if not cand:
            print(f'    {t:5.1f} s  golpe {g}  sin ataque claro (máx {f[ventana].max():.1f} dB)')
            desv.append(0.1)
            continue
        i = min(cand, key=lambda j: abs(j - c))
        j = i
        while j > ventana[0] and f[j - 1] >= 3:     # el comienzo de la subida
            j -= 1
        dt = j * hop / SR - t
        desv.append(abs(dt))
        print(f'    {t:5.1f} s  golpe {g}  ataque a {dt * 1000:+6.1f} ms  (salto de {f[i]:4.1f} dB)')
    print(f'  desvío máximo de los golpes: {max(desv) * 1000:.1f} ms')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('salida', nargs='?')
    ap.add_argument('--variante', choices=sorted(VARIANTES), default='a')
    ap.add_argument('--medir', action='store_true')
    a = ap.parse_args()
    salida = a.salida or f'musica-{a.variante}.wav'
    y, info = generar(a.variante)
    recortes = guardar(y, salida)
    print(f'{salida}: variante {a.variante.upper()} «{NOMBRES[a.variante]}», {DUR:.1f} s')
    if a.medir:
        medir(y, info, recortes)


if __name__ == '__main__':
    main()
