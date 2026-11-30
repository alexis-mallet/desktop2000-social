"""Bruitages synthétisés + musique chiptune."""
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.05):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr and nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def bp(x, lo, hi, o=2):
    b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return lfilter(b, a, x)


def sq(f, d, duty=0.5):
    t = t_(d)
    return np.where((t * f) % 1 < duty, 1.0, -1.0)


def tri(f, d):
    t = t_(d)
    return 2 * np.abs(2 * ((t * f) % 1) - 1) - 1


def click():
    n = int(0.03 * SR)
    x = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.003 * SR))
    return bp(x, 1500, 7000) * 1.5


def blip(f=880, d=0.08):
    x = sq(f, d, 0.25) * 0.4
    return x * env(len(x), 0.002, d * 0.6)


def step_sfx():
    a = np.concatenate([blip(660, 0.05), blip(990, 0.07)])
    return a * 0.8


def whoosh(d=0.25):
    n = int(d * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    for i in range(0, n, 512):
        f = 400 + 3000 * (i / n)
        seg = bp(x[i:i + 512], f, min(f * 2, 15000))
        out[i:i + len(seg)] = seg
    return out * np.sin(np.linspace(0, np.pi, n)) * 0.6


def thump():
    t = t_(0.35)
    f = 120 * np.exp(-t * 8) + 45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    n = rng.standard_normal(len(t)) * np.exp(-t * 30) * 0.4
    return (x + bp(n, 200, 3000)) * 0.9


def ding():
    t = t_(1.2)
    x = (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t))
    return x * np.exp(-t * 3.5) * 0.35


def card_flick():
    n = int(0.05 * SR)
    x = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.01 * SR))
    return bp(x, 2000, 9000) * 0.8


def pop():
    t = t_(0.09)
    f = 300 + 1600 * t / 0.09
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.04) * 0.5


def boom():
    t = t_(0.6)
    x = rng.standard_normal(len(t)) * np.exp(-t * 6)
    return (bp(x, 40, 900) * 1.6 + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 5)) * 0.7


# ---------- modem ----------
DT = {'1': (697, 1209), '2': (697, 1336), '3': (697, 1477), '4': (770, 1209), '5': (770, 1336), '6': (770, 1477),
      '7': (852, 1209), '8': (852, 1336), '9': (852, 1477), '0': (941, 1336)}


def dtmf(num, on=0.09, off=0.05):
    out = []
    for c in num:
        f1, f2 = DT[c]
        t = t_(on)
        out.append((np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t)) * 0.3 * env(len(t), 0.004, 0.01))
        out.append(np.zeros(int(off * SR)))
    return np.concatenate(out)


def answer_tone(d=1.2):
    """2100 Hz avec inversions de phase toutes les 450 ms (ANSam)."""
    t = t_(d)
    ph = np.floor(t / 0.45) % 2 * np.pi
    am = 1 + 0.2 * np.sin(2 * np.pi * 15 * t)
    return np.sin(2 * np.pi * 2100 * t + ph) * am * 0.35 * env(len(t), 0.01, 0.03)


def probing(d=1.0):
    """Sondage de ligne : bouquet de fréquences + rafales."""
    t = t_(d)
    fs = np.arange(150, 3750, 150)
    x = sum(np.cos(2 * np.pi * f * t + rng.uniform(0, 6)) for f in fs) / len(fs) * 3
    gate = ((t * 6) % 1 < 0.7).astype(float)
    return x * gate * 0.35 * env(len(t), 0.01, 0.03)


def training(d=1.0):
    """Le « chhhh » final (signal brouillé)."""
    n = int(d * SR)
    x = bp(rng.standard_normal(n), 300, 3400, 4)
    x = x / np.abs(x).max()
    return x * 0.45 * env(n, 0.01, 0.05)


def v8_chirps(d=0.6):
    t = t_(d)
    bits = rng.integers(0, 2, int(d * 300) + 1)
    f = np.where(bits[(t * 300).astype(int)] == 1, 1650, 1850)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3


def screech(d=0.85):
    """Concentré du cri du modem pour le hook."""
    parts = [answer_tone(0.25), v8_chirps(0.2), probing(0.2), training(0.2)]
    x = np.concatenate(parts)[:int(d * SR)]
    x = np.tanh(x * 2.2) * 0.55
    return x


# ---------- musique ----------
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)


def chiptune(d, bpm=112, prog=((48, 'maj'), (45, 'min'), (41, 'maj'), (43, 'maj')), seed=1):
    n = int(d * SR)
    out = np.zeros(n)
    beat = 60 / bpm
    e8 = beat / 2
    t = 0.0
    k = 0
    while t < d:
        root, q = prog[(k // 8) % len(prog)]
        third = 4 if q == 'maj' else 3
        arp = [root + 12, root + 12 + third, root + 19, root + 24]
        f = NOTE(arp[k % 4] + 12)
        x = sq(f, e8 * 0.9, 0.25) * 0.18
        x *= env(len(x), 0.003, e8 * 0.5)
        i = int(t * SR)
        out[i:i + len(x)] += x[:max(0, n - i)]
        if k % 2 == 0:
            b = tri(NOTE(root - 12 + (7 if k % 8 == 4 else 0)), beat * 0.9) * 0.35
            b *= env(len(b), 0.003, 0.05)
            out[i:i + len(b)] += b[:max(0, n - i)]
        if k % 4 == 2:
            h = bp(rng.standard_normal(int(0.04 * SR)), 5000, 12000) * np.exp(-np.arange(int(0.04 * SR)) / 300) * 0.25
            out[i:i + len(h)] += h[:max(0, n - i)]
        t += e8
        k += 1
    return out


def end_chord(root=60):
    t = t_(1.6)
    x = sum(sq(NOTE(m), 1.6, 0.3) for m in (root, root + 4, root + 7, root + 12)) * 0.08
    return x * np.exp(-t * 1.8)


# ---------- mixage ----------
def place(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * g


def duck(voice, depth=0.6):
    e = np.abs(voice)
    k = int(0.08 * SR)
    e = np.convolve(e, np.ones(k) / k, 'same')
    e = np.clip(e / 0.08, 0, 1)
    return 1 - depth * e
