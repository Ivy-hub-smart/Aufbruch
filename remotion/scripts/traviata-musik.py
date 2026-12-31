"""Musik zum 10-Sekunden-Video «La Traviata 2027» (eigene Synthese, lizenzfrei).

python3 traviata-musik.py public/traviata-musik.wav

Giuseppe Verdi: «Libiamo ne' lieti calici» (Trinklied, La Traviata, 1. Akt, 1853), gemeinfrei.
Orchestereinleitung in B-Dur, 3/8, Originaltempo (Viertel punktiert = 69, Takt = 0.87 s).
Noten nach Mutopia-2008/01/13-1215 (Alberto Corella, CC0). Der Schluss (Takt 9–10) ist
für das Video angefügt.
"""
import sys
import wave

import numpy as np

SR, DUR = 44100, 10.0
TAKT, T1 = 0.87, 0.45
n = int(SR * DUR)
rng = np.random.default_rng(1853)
trocken, hall = np.zeros((2, n)), np.zeros((2, n))


def wann(takt, schlag=0.0):
    return T1 + (takt - 1) * TAKT + schlag * TAKT / 3


def add(sig, start, gain, pan=0.0, raum=0.35):
    i = max(0, int(start * SR))
    sig = sig[: max(0, n - i)] * gain
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * sig
    trocken[:, i : i + len(sig)] += lr
    hall[:, i : i + len(sig)] += lr * raum


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hi) ** 4) * (1 - 1 / (1 + (f / lo) ** 4)), len(x))


def huelle(d, an, ab):
    t = np.arange(int(d * SR)) / SR
    return t, np.minimum(1, t / an) * np.clip((d - t) / ab, 0, 1)


def streicher(m, d, an=0.05, ab=0.12, hell=2600, stimmen=5):
    """Streichergruppe: mehrere leicht verstimmte Stimmen mit Vibrato und Korpusklang."""
    t, h = huelle(d + ab, an, ab)
    f, s = hz(m), np.zeros_like(t)
    for _ in range(stimmen):
        vib = 0.0035 * np.sin(2 * np.pi * rng.uniform(5.1, 6.2) * t + rng.random() * 6.28) * np.clip((t - 0.08) / 0.2, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * (1 + rng.normal(0, 0.0022) + vib)) / SR + rng.random() * 6.28
        for k in range(1, 15):
            if f * k > 9000:
                break
            s += np.sin(ph * k) / k * (1 / (1 + (f * k / hell) ** 2)) * (1.25 if 380 < f * k < 1300 else 1)
    return s * h / stimmen


def horn(m, d):
    t, h = huelle(d + 0.12, 0.05, 0.14)
    ph = 2 * np.pi * hz(m) * t
    return sum(np.sin(ph * k) * a for k, a in ((1, 1), (2, 0.55), (3, 0.28), (4, 0.10), (5, 0.05))) * h


def floete(m, d):
    t, h = huelle(d + 0.06, 0.018, 0.07)
    ph = 2 * np.pi * hz(m) * t + 0.12 * np.sin(2 * np.pi * 5.5 * t)
    return (np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * h


def zupf(m, d=0.7, k0=5.0):
    t, h = huelle(d, 0.004, 0.08)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (k0 + 2.2 * k)) / k**1.25 for k in range(1, 9)) * h


def glocksp(m, d=1.6):
    t, h = huelle(d, 0.002, 0.2)
    return (np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 3.2) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 8)) * h


def pauke(m, d=1.4):
    t, h = huelle(d, 0.003, 0.2)
    f = hz(m)
    return (np.sin(2 * np.pi * (f * t + 0.6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 3.4) + 0.4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 6)) * h + band(rng.standard_normal(len(t)), 60, 500) * np.exp(-t * 32) * 0.8


# Melodie: (Takt, Achtel, Ton, Dauer in Achteln, Vorschläge)
MELODIE = [
    (0, 2, 65, .8, ()), (1, 0, 74, 4, ()), (2, 1, 65, .6, ()), (2, 2, 74, .6, ()),
    (3, 0, 74, .6, ()), (3, 1, 65, .6, ()), (3, 2, 74, .6, ()), (4, 0, 74, .9, ()), (4, 1, 73, .95, (75, 74)), (4, 2, 74, .95, ()),
    (5, 0, 77, 4, ()), (6, 1, 75, 1, ()), (6, 2, 74, 1, ()),
    (7, 0, 72, .7, ()), (7, 1, 72, .5, (74,)), (7, 1.5, 71, .5, ()), (7, 2, 72, .5, ()), (7, 2.5, 74, .5, ()),
    (8, 0, 72, .7, ()), (8, 1, 72, .5, (74,)), (8, 1.5, 71, .5, ()), (8, 2, 72, .5, ()), (8, 2.5, 74, .5, ()),
]
B, F7 = (46, (53, 58, 62)), (41, (57, 60, 63))
AKKORDE = [B, B, B, B, B, B, F7, F7]
ACHTEL = TAKT / 3

for takt, s, m, d, vor in MELODIE:
    g = 1.0 if takt < 7 else 0.85 + 0.25 * (takt - 7 + s / 3)      # Anlauf zum Schluss
    st, dd = wann(takt, s), d * ACHTEL * 0.96
    for j, v in enumerate(vor):
        add(streicher(v, 0.05, 0.008, 0.03, 3200, 3), st, 0.11 * g, -0.25)
        add(floete(v + 12, 0.05), st, 0.03 * g, 0.3)
        st += 0.055; dd -= 0.055
    an = 0.018 if d < 1 else 0.04
    add(streicher(m, dd, an, 0.09, 3000), st, 0.165 * g, -0.3)
    add(streicher(m + 12, dd, an, 0.09, 3600), st, 0.095 * g, -0.4)
    add(horn(m, dd), st, 0.040 * g, 0.35, 0.5)
    add(floete(m + 12, dd), st, 0.045 * g, 0.3, 0.5)
    if takt >= 7:
        add(glocksp(m + 24, 0.9), st, 0.012 * g, 0.2, 0.7)

# hm-ta-ta: Bass auf 1, Akkorde auf 2 und 3
for i, (bass, akk) in enumerate(AKKORDE, 1):
    add(zupf(bass, 0.9, 2.2), wann(i), 0.32, 0.15, 0.3)
    add(zupf(bass - 12 if bass > 45 else bass + 12, 0.8, 2.6), wann(i), 0.13, 0.15, 0.3)
    for s, g in ((1, 1.0), (2, 0.85)):
        for m in akk:
            add(streicher(m, 0.11, 0.012, 0.08, 1900, 3), wann(i, s), 0.062 * g, 0.05, 0.3)
            add(horn(m, 0.09), wann(i, s), 0.018 * g, 0.35, 0.4)
    if i in (1, 3, 5):
        add(pauke(46 - 12 + 12), wann(i), 0.13, 0.1, 0.5)

# Wirbel und Becken in den Schluss
t, h = huelle(TAKT * 0.98, 0.7, 0.04)
wirbel = np.sin(2 * np.pi * hz(41) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 15 * t)) * (t / TAKT) ** 1.5 * h
add(wirbel, wann(8), 0.20, 0.1, 0.5)
add(band(rng.standard_normal(len(t)), 3000, 9000) * (t / TAKT) ** 3 * h, wann(8), 0.06, 0.2)

# Takt 9: Tutti in B-Dur mit Harfe aufwärts, Takt 10: Schlussakkord
def tutti(st, d, g):
    for m in (46, 53, 58, 62, 65, 70, 74, 77, 82):
        add(streicher(m, d, 0.018, 0.2, 2800, 4), st, 0.060 * g, (m - 66) / 45, 0.6)
    for m in (46, 53, 58, 62, 65):
        add(horn(m, d), st, 0.042 * g, 0.3, 0.6)
    add(pauke(46), st, 0.28 * g, 0.1, 0.5)
    add(zupf(34, 1.3, 1.8), st, 0.32 * g)
    add(glocksp(94), st, 0.022 * g, 0.2, 0.8)

tutti(wann(9), 0.20, 1.0)
for j, m in enumerate((58, 62, 65, 70, 74, 77, 82, 86)):
    add(zupf(m, 1.4, 1.8), wann(9, 1) + j * ACHTEL * 2 / 8, 0.11, -0.4 + j / 9, 0.6)
    add(streicher(m, 0.06, 0.01, 0.04, 3000, 3), wann(9, 1) + j * ACHTEL * 2 / 8, 0.055, -0.3)
tutti(wann(10), 0.75, 1.1)

# Konzertsaal
t = np.arange(int(2.2 * SR)) / SR
for c in range(2):
    ir = band(rng.standard_normal(len(t)), 160, 4200) * np.exp(-t * 3.0) * np.minimum(1, t / 0.012)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    trocken[c] += 0.7 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]

aus = np.tanh(trocken / np.abs(trocken).max() * 1.7)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.35 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
