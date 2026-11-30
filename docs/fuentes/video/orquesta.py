"""Motor de la banda sonora del video: instrumentos sintetizados, sala, mezcla, master y mediciones.

Todo sale de osciladores, ruido y filtros (sin samples ni nada con derechos de terceros):
- las sierras son de banda limitada (PolyBLEP), así los agudos no se ensucian;
- cada nota tiene envolvente (ataque y final suaves: sin clics);
- las cuerdas, los metales y el coro son secciones: varias voces desafinadas, cada una con su
  vibrato y su lugar en el estéreo;
- la sala es una convolución con una respuesta al impulso sintética (reflexiones tempranas y una
  cola que apaga antes los agudos que los graves);
- el master tiene compresión suave del bus y un limitador con anticipación que mira los picos
  verdaderos (sobremuestreo x4).

musica.py arma las tres partituras con estas piezas.
"""
from __future__ import annotations

import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
rng = np.random.default_rng(1)


def semilla(n: int) -> None:
    global rng
    rng = np.random.default_rng(n)


# --- básicos ------------------------------------------------------------------------------------
def n_(seg: float) -> int:
    return max(int(round(seg * SR)), 1)


def tt(n: int) -> np.ndarray:
    return np.arange(n) / SR


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def sierra(f, n: int, fase0: float | None = None) -> np.ndarray:
    """Sierra de banda limitada (PolyBLEP). f puede ser un número o un arreglo de n frecuencias."""
    f = np.broadcast_to(np.asarray(f, dtype=float), (n,))
    dt = np.minimum(f / SR, 0.45)
    ph = (np.cumsum(dt) + (rng.random() if fase0 is None else fase0)) % 1.0
    y = 2 * ph - 1
    m = ph < dt
    x = ph[m] / dt[m]
    y[m] -= x + x - x * x - 1
    m = ph > 1 - dt
    x = (ph[m] - 1) / dt[m]
    y[m] -= x * x + x + x + 1
    return y


def env(n: int, a: float = 0.01, d: float = 0.1, s: float = 1.0, r: float = 0.1) -> np.ndarray:
    """ADSR suave: ataque en coseno, caída exponencial, final en coseno hasta cero exacto."""
    nr = min(n_(r), n - 1)
    ng = n - nr
    t = tt(ng)
    if a > 0:
        ata = 0.5 - 0.5 * np.cos(np.pi * np.minimum(t / a, 1.0))
    else:
        ata = np.ones(ng)
    cae = s + (1 - s) * np.exp(-np.maximum(t - a, 0) / max(d / 3, 1e-4))
    e = np.where(t < a, ata, cae)
    v = e[-1] if ng else 0.0
    rel = v * (0.5 + 0.5 * np.cos(np.pi * np.arange(nr) / max(nr - 1, 1)))
    return np.concatenate([e, rel])


def bordes(x: np.ndarray, ini: float = 0.0015, fin: float = 0.01) -> np.ndarray:
    """Entrada y salida de unos milisegundos: ninguna nota empieza ni termina de golpe."""
    x = np.array(x, dtype=float, copy=True)
    a, b = min(n_(ini), x.shape[-1] // 2), min(n_(fin), x.shape[-1] // 2)
    x[..., :a] *= np.linspace(0, 1, a) ** 2
    x[..., -b:] *= np.linspace(1, 0, b) ** 2
    return x


def sos(f, tipo='low', orden=2):
    f = np.atleast_1d(np.asarray(f, dtype=float))
    f = np.clip(f / (SR / 2), 1e-4, 0.995)
    return signal.butter(orden, f if len(f) > 1 else f[0], tipo, output='sos')


def filtro(x, f, tipo='low', orden=2):
    return signal.sosfilt(sos(f, tipo, orden), x, axis=-1)


def pico(x, f, q=1.0, ganancia_db=0.0):
    """Ecualizador de campana (RBJ)."""
    A = 10 ** (ganancia_db / 40)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return signal.lfilter(b, a, x, axis=-1)


def estante(x, f, ganancia_db, tipo='alto'):
    """Estante (RBJ, pendiente 1): sube o baja todo lo que está arriba (o abajo) de f."""
    A = 10 ** (ganancia_db / 40)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / 2 * np.sqrt(2)
    c = np.cos(w)
    sa = 2 * np.sqrt(A) * al
    if tipo == 'alto':
        b = [A * ((A + 1) + (A - 1) * c + sa), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sa)]
        a = [(A + 1) - (A - 1) * c + sa, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sa]
    else:
        b = [A * ((A + 1) - (A - 1) * c + sa), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sa)]
        a = [(A + 1) + (A - 1) * c + sa, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sa]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def lp_var(x: np.ndarray, fc: np.ndarray, q: float = 0.707, bloque: int = 128) -> np.ndarray:
    """Pasabajos resonante (RBJ) cuyo corte se mueve: coeficientes por bloque, estado continuo."""
    out = np.empty_like(x)
    zi = np.zeros(2)
    for i in range(0, len(x), bloque):
        f = float(np.clip(fc[min(i + bloque // 2, len(fc) - 1)], 20, SR * 0.45))
        w = 2 * np.pi * f / SR
        al = np.sin(w) / (2 * q)
        c = np.cos(w)
        b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2]) / (1 + al)
        a = np.array([1, -2 * c / (1 + al), (1 - al) / (1 + al)])
        out[i:i + bloque], zi = signal.lfilter(b, a, x[i:i + bloque], zi=zi)
    return out


def paneo(x: np.ndarray, pan: float) -> np.ndarray:
    """Mono a estéreo con paneo de potencia constante (-1 izquierda, 1 derecha)."""
    ang = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)])


def ruido(n: int) -> np.ndarray:
    return rng.standard_normal(n)


def deriva(n: int, cents: float = 2.0) -> np.ndarray:
    """Desafinación lenta y aleatoria (dos senos lentos), como un músico de verdad."""
    t = tt(n)
    f1, f2 = rng.uniform(0.15, 0.35), rng.uniform(0.4, 0.8)
    c = cents * (0.6 * np.sin(2 * np.pi * f1 * t + rng.random() * 6.28) + 0.4 * np.sin(2 * np.pi * f2 * t + rng.random() * 6.28))
    return 2 ** (c / 1200)


def vibrato(n: int, prof: float, vel: float, demora: float) -> np.ndarray:
    t = tt(n)
    entra = np.clip((t - demora) / 0.5, 0, 1)
    return 1 + prof * entra * np.sin(2 * np.pi * vel * t + rng.random() * 6.28)


# --- instrumentos -------------------------------------------------------------------------------
def cuerdas(notas, largo, vel=0.7, brillo=None, ataque=0.35, final=0.7, pan=0.0, ancho=0.6,
            voces=6, vib=0.0035, tremolo=False):
    """Sección de cuerdas: varias sierras desafinadas por nota, vibrato que entra tarde, pasabajos
    con envolvente lenta (abre con el arco) y un poco de ruido de arco."""
    n = n_(largo + final)
    L = np.zeros((2, n))
    for m in notas:
        f0 = hz(m)
        for k in range(voces):
            c = (k / max(voces - 1, 1) - 0.5) * 14 + rng.uniform(-2, 2)
            f = f0 * 2 ** (c / 1200) * vibrato(n, vib, rng.uniform(4.8, 5.9), rng.uniform(0.15, 0.45)) * deriva(n, 1.5)
            x = sierra(f, n)
            p = pan + ancho * (k / max(voces - 1, 1) - 0.5) * 2
            L += paneo(x, p)
    L /= np.sqrt(voces * len(notas)) * 1.6
    e = env(n, ataque, 0.4, 0.92, final)
    br = brillo if brillo is not None else 1500 + 6000 * vel ** 1.2
    curva = 0.3 + 0.7 * env(n, ataque * 1.6, 0.5, 0.85, final * 1.2)
    fc = br * curva
    for ch in range(2):
        L[ch] = lp_var(L[ch], fc, 0.75)
    L = filtro(filtro(L, 10000, orden=2), 55, 'high')
    L = pico(L, 2800, 0.9, 2.5)        # el «filo» del arco
    arco = filtro(ruido(n), [2200, 7000], 'band') * 0.03 * vel
    L += paneo(arco, pan) * 0.7
    if tremolo:
        t = tt(n)
        tr = 0.62 + 0.38 * np.abs(np.sin(np.pi * 7.5 * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)))
        L *= tr
    return L * e * (0.35 + 0.65 * vel)


def staccato(m, vel=0.7, largo=0.11, brillo=3000, pan=0.0, ancho=0.3, voces=3):
    """Nota corta de cuerdas (spiccato/marcato): el filtro abre en el ataque y se cierra enseguida."""
    n = n_(largo + 0.16)
    t = tt(n)
    f0 = hz(m)
    out = np.zeros((2, n))
    for k in range(voces):
        c = (k / max(voces - 1, 1) - 0.5) * 12 + rng.uniform(-3, 3)
        x = sierra(f0 * 2 ** (c / 1200) * (1 + 0.004 * np.exp(-t / 0.02)), n)
        out += paneo(x, pan + ancho * (k / max(voces - 1, 1) - 0.5) * 2)
    out /= np.sqrt(voces) * 1.4
    br = brillo * (0.5 + 0.5 * vel)
    oscuro = filtro(out, br * 0.45, orden=2)
    claro = filtro(out, br, orden=2)
    abre = np.exp(-t / 0.035)
    y = oscuro + (claro - oscuro) * abre
    roce = filtro(ruido(n), [1800, 6000], 'band') * np.exp(-t / 0.012) * 0.12 * vel
    y += paneo(roce, pan)
    y = filtro(y, 70, 'high')
    return y * env(n, 0.006, largo, 0.55, 0.12) * (0.3 + 0.7 * vel)


def metales(notas, largo, vel=0.7, pan=0.0, ancho=0.35, voces=4, oscuro=1.0, ataque=0.09, final=0.35):
    """Sección de metales (trompas por defecto): sierras con la altura que entra de abajo, filtro que
    abre con la fuerza del soplido y una saturación suave que da el «filo» en fortissimo."""
    n = n_(largo + final)
    t = tt(n)
    out = np.zeros((2, n))
    for m in notas:
        for k in range(voces):
            c = (k / max(voces - 1, 1) - 0.5) * 10 + rng.uniform(-2, 2)
            f = hz(m) * 2 ** (c / 1200) * (1 - 0.012 * np.exp(-t / 0.05)) * vibrato(n, 0.002, 5.2, 0.5) * deriva(n, 1.2)
            out += paneo(sierra(f, n), pan + ancho * (k / max(voces - 1, 1) - 0.5) * 2)
    out /= np.sqrt(voces * len(notas)) * 1.5
    sopla = env(n, ataque, 0.3, 0.8, final)
    fc = (350 + (500 + 2600 * vel ** 1.6) * sopla) / oscuro
    for ch in range(2):
        out[ch] = lp_var(lp_var(out[ch], fc, 0.7), fc * 1.3, 0.6)
    out = np.tanh(out * (1.2 + 2.2 * vel)) / np.tanh(1.2 + 2.2 * vel)
    out = filtro(out, 6000)
    out = filtro(out, 60, 'high')
    return out * env(n, ataque * 0.8, 0.3, 0.9, final) * (0.3 + 0.7 * vel) * 0.55


def braam(raiz, largo=3.0, vel=1.0, abre=1800, pan=0.0):
    """El «braam» de tráiler: metales graves desafinados que se abren de golpe y se cierran lentos,
    con un sub que cae."""
    n = n_(largo)
    t = tt(n)
    out = np.zeros((2, n))
    for m in (raiz - 12, raiz, raiz + 7, raiz + 12):
        for k in range(5):
            c = (k - 2) * 9 + rng.uniform(-3, 3)
            f = hz(m) * 2 ** (c / 1200) * (1 - 0.02 * np.exp(-t / 0.06))
            out += paneo(sierra(f, n), pan + (k - 2) * 0.22)
    out /= np.sqrt(20) * 1.3
    fc = 140 + abre * vel * (1 - np.exp(-t / 0.05)) * np.exp(-t / (largo * 0.45))
    for ch in range(2):
        out[ch] = lp_var(lp_var(out[ch], fc, 0.9), fc * 1.2, 0.7)
    out = np.tanh(out * 3.5) / np.tanh(3.5)
    sub = np.sin(2 * np.pi * np.cumsum(hz(raiz - 12) * (1 + 0.25 * np.exp(-t / 0.08))) / SR) * np.exp(-t / (largo * 0.4))
    out += paneo(sub, 0) * 0.5
    soplo = filtro(ruido(n), [200, 1200], 'band') * np.exp(-t / 0.04) * 0.25
    out += paneo(soplo, pan)
    return filtro(out, 35, 'high') * env(n, 0.035, 0.6, 0.7, largo * 0.5) * vel


def piano(m, largo, vel=0.6, pedal=1.5):
    """Piano: parciales con inarmonía, cada uno con su caída en dos etapas (los agudos se apagan
    antes), tres cuerdas apenas desafinadas que laten, y el golpe del martillo."""
    f0 = hz(m)
    n = n_(largo + pedal)
    t = tt(n)
    B = 0.00012 * 2 ** ((m - 48) / 18)
    y = np.zeros(n)
    nmax = int(min(28, (SR * 0.42) / f0))
    for p in range(1, nmax + 1):
        fp = f0 * p * np.sqrt(1 + B * p * p)
        if fp > SR * 0.42:
            break
        amp = (1 / p ** (1.9 - 0.8 * vel)) * abs(np.sin(np.pi * p * 0.117)) ** 0.6
        tau1 = 0.9 * 2 ** (-(m - 60) / 24) / (1 + 0.28 * (p - 1))
        tau2 = 6.0 * 2 ** (-(m - 60) / 20) / (1 + 0.12 * (p - 1))
        caida = 0.65 * np.exp(-t / tau1) + 0.35 * np.exp(-t / tau2)
        for d in (-0.35, 0.0, 0.4):
            y += amp * caida * np.sin(2 * np.pi * fp * (1 + d / 1200 * (1 + p * 0.05)) * t + rng.random() * 6.28) / 3
    martillo = filtro(ruido(n), [600, 2500 + 2500 * vel], 'band') * np.exp(-t / 0.006) * 0.04 * vel
    y += martillo
    y = y * 1.4 * (0.25 + 0.75 * vel)
    # Apagador: al soltar la tecla (con el pedal, más tarde) el sonido se va en un ratito.
    suelta = np.ones(n)
    i = n_(largo)
    if i < n:
        suelta[i:] = np.exp(-(t[i:] - t[i]) / 0.25)
    y = bordes(y * suelta, 0.0005, 0.02)
    pan = np.clip((m - 64) / 30, -0.6, 0.6)
    return paneo(y, pan)


def timbal(m=36, vel=0.8, largo=2.6, pan=-0.15):
    """Timbal: modos de la membrana (no armónicos), la altura que baja apenas al golpear y la maza."""
    n = n_(largo)
    t = tt(n)
    f0 = hz(m)
    caida = 1 + 0.035 * vel * np.exp(-t / 0.035)
    y = np.zeros(n)
    for r, a, tau in ((1.0, 1.0, 0.9), (1.504, 0.55, 0.55), (1.742, 0.3, 0.4), (2.0, 0.28, 0.35), (2.245, 0.16, 0.25), (2.494, 0.12, 0.2)):
        y += a * (0.5 + 0.5 * vel) ** (r - 1) * np.sin(2 * np.pi * np.cumsum(f0 * r * caida) / SR + rng.random()) * np.exp(-t / tau)
    maza = filtro(ruido(n), 700 + 2500 * vel) * np.exp(-t / 0.012) * 0.6 * vel
    y += maza
    y = filtro(y, 30, 'high')
    return paneo(bordes(np.tanh(y * 1.2) * vel, 0.0008, 0.05), pan)


def redoble(m, largo, v0=0.15, v1=0.9, pan=-0.15):
    """Redoble de timbal que crece."""
    out = np.zeros((2, n_(largo + 1.5)))
    s = 0.0
    k = 0
    while s < largo:
        v = v0 + (v1 - v0) * (s / largo) ** 1.6
        g = timbal(m, v * rng.uniform(0.85, 1.0), 1.4, pan)
        i = n_(s)
        fin = min(out.shape[1], i + g.shape[1])
        out[:, i:fin] += g[:, :fin - i] * 0.55
        s += 1 / 13 + rng.uniform(-0.006, 0.006)
        k += 1
    return out


def taiko(vel=0.9, f0=68.0, pan=0.0):
    """Taiko: un golpe grave con la piel que suena un instante y la madera del borde."""
    n = n_(1.4)
    t = tt(n)
    f0 *= rng.uniform(0.97, 1.03)
    f = f0 * (1 + 0.7 * np.exp(-t / 0.022))
    cuerpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.32)
    cuerpo += 0.35 * np.sin(2 * np.pi * np.cumsum(f * 1.58) / SR) * np.exp(-t / 0.12)
    piel = filtro(ruido(n), [120, 1400], 'band') * np.exp(-t / 0.03) * 0.9
    chasquido = filtro(ruido(n), [1500, 5000], 'band') * np.exp(-t / 0.004) * 0.3
    y = np.tanh((cuerpo + piel + chasquido) * 1.8) * vel
    return paneo(bordes(filtro(y, 30, 'high'), 0.0005, 0.05), pan)


def bombo(vel=1.0, f0=56.0, pan=0.0):
    """Bombo sinfónico (gran cassa): grave, largo y con el parche que retumba."""
    n = n_(2.0)
    t = tt(n)
    f = f0 * (1 + 0.45 * np.exp(-t / 0.03))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7)
    y += 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.47) / SR) * np.exp(-t / 0.25)
    y += filtro(ruido(n), [60, 500], 'band') * np.exp(-t / 0.08) * 0.8
    y = np.tanh(y * 1.5) * vel
    return paneo(bordes(filtro(y, 38, 'high'), 0.0005, 0.08), pan)


def platillo(vel=0.8, largo=3.5, pan=0.3):
    """Platillo de choque: ruido con resonancias metálicas que se apaga lento."""
    n = n_(largo)
    t = tt(n)
    x = ruido(n)
    y = filtro(x, 3500, 'high', 2) * 0.5
    for f in (3150, 4420, 5280, 6810, 8090, 9630):
        y += signal.lfilter(*signal.iirpeak(f / (SR / 2), 12), x) * 0.35
    y = filtro(y, 13000) * (np.exp(-t / (largo * 0.33)) * 0.8 + np.exp(-t / 0.12) * 0.6)
    return paneo(bordes(y * vel, 0.001, 0.1), pan) * 0.5


def platillo_al_reves(largo=2.0, pan=0.0):
    """Platillo dado vuelta: crece hasta el golpe («swell»)."""
    p = platillo(1.0, largo + 0.5, pan)[:, :n_(largo)]
    p = p[:, ::-1] * np.linspace(0, 1, p.shape[1]) ** 0.5
    return bordes(p, 0.05, 0.004)


def subida(largo, desde=250, hasta=9000, tono=40):
    """Subida (riser): ruido con un filtro que sube, un tono que sube dos octavas y un platillo al
    revés; todo termina exacto en el final de `largo`."""
    n = n_(largo)
    t = tt(n)
    x = ruido(n)
    fc = desde * (hasta / desde) ** ((t / largo) ** 1.3)
    y = lp_var(x, fc, 2.0) - lp_var(x, fc * 0.4, 0.7) * 0.8
    f = hz(tono) * 2 ** (2 * (t / largo) ** 1.8)
    ton = sum(sierra(f * 2 ** (d / 1200), n) for d in (-8, 0, 8)) / 3
    ton = lp_var(ton, np.minimum(f * 6, 9000), 0.7) * 0.5
    curva = (t / largo) ** 2.2
    y = np.stack([y * curva, np.roll(y, 211) * curva]) * 0.3 + paneo(ton * curva, 0) + platillo_al_reves(largo) * 0.8
    return bordes(y, 0.05, 0.003)


def caida_sub(largo=3.0, f0=60, f1=28, vel=1.0):
    """Sub que cae: el «boom» grave debajo de un golpe."""
    n = n_(largo)
    t = tt(n)
    f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (largo * 0.35))
    return paneo(bordes(y * vel, 0.002, 0.1), 0)


def tic(vel=0.6, pan=0.0):
    """Col legno: la madera del arco contra la cuerda, como un reloj."""
    n = n_(0.12)
    t = tt(n)
    y = signal.lfilter(*signal.iirpeak(1900 / (SR / 2), 9), ruido(n)) * np.exp(-t / 0.012)
    y += filtro(ruido(n), [3000, 8000], 'band') * np.exp(-t / 0.003) * 0.3
    return paneo(bordes(y * vel, 0.0003, 0.02), pan)


# Formantes de la «a» abierta (frecuencia, ancho, nivel en dB) por cuerda de voz.
FORMANTES = {
    'grave': [(650, 80, 0), (1080, 90, -6), (2650, 120, -7), (2900, 130, -8), (3250, 140, -22)],
    'agudo': [(800, 80, 0), (1150, 90, -4), (2800, 120, -20), (3500, 130, -36), (4950, 140, -60)],
    'u':     [(350, 60, 0), (600, 60, -20), (2700, 100, -32), (2900, 120, -28), (3300, 120, -36)],
}


def coro(notas, largo, vel=0.7, vocal='a', pan=0.0, ancho=0.8, voces=6, ataque=0.5, final=1.0):
    """Coro «aah»: cada voz es una sierra con vibrato y aire, y el conjunto pasa por los formantes
    de la vocal (resonadores en paralelo), separados para voces graves y agudas."""
    n = n_(largo + final)
    out = np.zeros((2, n))
    for m in notas:
        fuente = np.zeros((2, n))
        for k in range(voces):
            c = (k / max(voces - 1, 1) - 0.5) * 22 + rng.uniform(-4, 4)
            f = hz(m) * 2 ** (c / 1200) * vibrato(n, 0.006, rng.uniform(4.6, 5.8), rng.uniform(0.2, 0.6)) * deriva(n, 3)
            x = sierra(f, n) + ruido(n) * 0.06
            fuente += paneo(x, pan + ancho * (k / max(voces - 1, 1) - 0.5) * 2)
        tabla = FORMANTES['u'] if vocal == 'u' else FORMANTES['grave' if m < 60 else 'agudo']
        y = np.zeros((2, n))
        for f, bw, db in tabla:
            b, a = signal.iirpeak(f / (SR / 2), f / bw)
            y += signal.lfilter(b, a, fuente, axis=-1) * 10 ** (db / 20)
        y += filtro(fuente, 500) * 0.15
        out += y
    out /= np.sqrt(voces * len(notas))
    out = filtro(filtro(out, 7500), 90, 'high')
    return out * env(n, ataque, 0.5, 0.9, final) * (0.3 + 0.7 * vel) * 1.6


# --- partitura ----------------------------------------------------------------------------------
class Mesa:
    """Las pistas de la mezcla, cada una con su volumen y cuánto manda a la sala."""

    def __init__(self, dur: float, pistas: dict[str, tuple[float, float]]):
        self.n = n_(dur)
        self.dur = dur
        self.conf = pistas
        self.p = {k: np.zeros((2, self.n)) for k in pistas}

    def poner(self, pista: str, sonido: np.ndarray, seg: float, gan: float = 1.0) -> None:
        i = int(round(seg * SR))
        if i >= self.n:
            return
        if i < 0:
            sonido, i = sonido[:, -i:], 0
        fin = min(self.n, i + sonido.shape[1])
        self.p[pista][:, i:fin] += sonido[:, :fin - i] * gan

    def callar(self, desde: float, hasta: float, pistas=None) -> None:
        """Silencio de verdad (antes de un golpe): baja todo en 15 ms y deja el hueco."""
        a, b = n_(desde), n_(hasta)
        r = n_(0.015)
        for k in pistas or self.p:
            x = self.p[k]
            x[:, a:a + r] *= np.linspace(1, 0, r)
            x[:, a + r:b] = 0

    def dinamica(self, puntos) -> np.ndarray:
        """La curva de volumen del director: puntos (segundo, dB), interpolados en dB."""
        ts, db = zip(*puntos)
        return 10 ** (np.interp(tt(self.n), ts, db) / 20)

    def mezclar(self, sala_ir: np.ndarray) -> tuple[np.ndarray, dict]:
        seco = np.zeros((2, self.n))
        envio = np.zeros((2, self.n))
        for k, (vol, rev) in self.conf.items():
            seco += self.p[k] * vol
            envio += self.p[k] * vol * rev
        humedo = np.stack([signal.fftconvolve(envio[c], sala_ir[c])[:self.n] for c in range(2)])
        humedo += 0.15 * humedo[::-1]
        return seco + humedo, {k: self.p[k] * v for k, (v, _) in self.conf.items()}


def sala(rt60=2.6, predelay=0.024, semilla_ir=7) -> np.ndarray:
    """Respuesta al impulso sintética de una sala grande: reflexiones tempranas y una cola por bandas
    (los graves duran más que los agudos), distinta en cada canal."""
    r = np.random.default_rng(semilla_ir)
    n = n_(rt60 * 1.25)
    t = tt(n)
    ir = np.zeros((2, n + n_(predelay)))
    for c in range(2):
        x = r.standard_normal(n)
        cola = np.zeros(n)
        for banda, f, factor in (('low', 350, 1.15), ('band', (350, 1800), 1.0), ('band', (1800, 6000), 0.7), ('high', 6000, 0.4)):
            cola += filtro(x, f, banda) * np.exp(-6.91 * t / (rt60 * factor))
        cola *= 1 - np.exp(-t / 0.02)
        temp = np.zeros(n)
        for _ in range(14):
            d = r.uniform(0.006, 0.085)
            temp[n_(d)] += r.choice([-1, 1]) * 0.9 * np.exp(-d / 0.05)
        temp = filtro(temp, 7000)
        y = cola / np.sqrt((cola ** 2).sum()) + temp * 0.6
        ir[c, n_(predelay):] = y
    return ir / np.sqrt((ir ** 2).sum(axis=1).mean())


# --- master -------------------------------------------------------------------------------------
def compresor(x, umbral_db=-16.0, ratio=2.0, ataque=0.03, relajo=0.3, rodilla=8.0, bloque=64):
    """Compresión suave del bus: detector RMS estéreo por bloques, rodilla blanda."""
    nb = x.shape[1] // bloque
    pot = (x[:, :nb * bloque] ** 2).mean(axis=0).reshape(nb, bloque).mean(axis=1)
    nivel = 10 * np.log10(pot + 1e-12)
    sobre = nivel - umbral_db
    red = np.where(sobre <= -rodilla / 2, 0.0,
                   np.where(sobre >= rodilla / 2, sobre * (1 - 1 / ratio),
                            (1 - 1 / ratio) * (sobre + rodilla / 2) ** 2 / (2 * rodilla)))
    ca = np.exp(-bloque / (ataque * SR))
    cr = np.exp(-bloque / (relajo * SR))
    g = np.zeros(nb)
    v = 0.0
    for i in range(nb):
        c = ca if red[i] > v else cr
        v = c * v + (1 - c) * red[i]
        g[i] = v
    gan = 10 ** (-np.repeat(g, bloque) / 20)
    gan = np.concatenate([gan, np.full(x.shape[1] - len(gan), gan[-1] if len(gan) else 1.0)])
    return x * gan, g


def pico_verdadero(x: np.ndarray) -> np.ndarray:
    """Pico verdadero por muestra (sobremuestreo x4), el máximo de los dos canales."""
    up = signal.resample_poly(x, 4, 1, axis=1)
    m = np.abs(up).max(axis=0)
    n = x.shape[1]
    return m[:n * 4].reshape(n, 4).max(axis=1)


def limitador(x, techo_db=-1.3, anticipo=0.004, relajo=0.12):
    """Limitador con anticipación sobre el pico verdadero: la ganancia baja suave antes del pico y
    vuelve sola después. Devuelve la señal y la reducción en dB."""
    techo = 10 ** (techo_db / 20)
    pk = pico_verdadero(x)
    g = np.minimum(1.0, techo / np.maximum(pk, 1e-9))
    L = n_(anticipo)
    # Mínimo en una ventana de ±L y promedio en otra igual: en cada pico la ganancia ya llegó a lo
    # que hace falta, y empezó a bajar L muestras antes (offline no hace falta retrasar la señal).
    gmin = minimum_filter1d(g, size=2 * L + 1)
    suave = uniform_filter1d(gmin, size=2 * L + 1)
    bloque = 32
    nb = len(suave) // bloque + 1
    bl = np.ones(nb)
    for i in range(nb):
        seg = suave[i * bloque:(i + 1) * bloque]
        bl[i] = seg.min() if len(seg) else 1.0
    cr = np.exp(-bloque / (relajo * SR))
    v = 1.0
    out = np.empty(nb)
    for i in range(nb):
        v = bl[i] if bl[i] < v else cr * v + (1 - cr) * bl[i]
        out[i] = v
    gan = np.repeat(out, bloque)[:len(suave)]
    gan = np.minimum(gan, suave)
    y = x * gan
    # Seguro final: si algo pasó el techo (no debería), se recorta suave ahí.
    pk2 = pico_verdadero(y).max()
    if pk2 > techo:
        y *= techo / pk2
    return y, -20 * np.log10(gan + 1e-12)


# --- mediciones ---------------------------------------------------------------------------------
def k_ponderar(x: np.ndarray) -> np.ndarray:
    """Filtro K de la ITU-R BS.1770 (coeficientes para 48 kHz)."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs(x: np.ndarray) -> float:
    """Sonoridad integrada (BS.1770-4): bloques de 400 ms con 75 % de solapamiento y las dos compuertas."""
    k = k_ponderar(x)
    blq, paso = n_(0.4), n_(0.1)
    zs = np.array([(k[:, i:i + blq] ** 2).mean(axis=1).sum() for i in range(0, k.shape[1] - blq + 1, paso)])
    l = -0.691 + 10 * np.log10(zs + 1e-12)
    zs = zs[l > -70]
    rel = -0.691 + 10 * np.log10(zs.mean()) - 10
    zs = zs[(-0.691 + 10 * np.log10(zs + 1e-12)) > rel]
    return float(-0.691 + 10 * np.log10(zs.mean()))


def corto_plazo(x: np.ndarray, desde: float, hasta: float) -> float:
    """Sonoridad de un tramo (como la de corto plazo, pero sobre el tramo entero)."""
    k = k_ponderar(x)[:, n_(desde):n_(hasta)]
    return float(-0.691 + 10 * np.log10((k ** 2).mean(axis=1).sum() + 1e-12))
