"""Musik zum lila Neujahrsvideo (eigene Komposition und Synthese, lizenzfrei).

python3 lila-gitarre.py public/lila-gitarre.wav

120 BPM, 5 Takte = 10 s, A-Dur. Akustikgitarre von Anfang an, Bass, Besen-Schlagzeug.
  Takt 1  Glücklich    (Feuerwerk leise im Hintergrund)
  Takt 2  Friedlich    gezupft
  Takt 3  Erfolgreich  Glöckchen steigen mit dem Lichterweg
  Takt 4  Sonnenaufgang, Anlauf
  Takt 5  Schlussakkord, die Sonne ist die Null
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 0.5
n = int(SR * DUR)
rng = np.random.default_rng(1027)
mix, hall = np.zeros((2, n)), np.zeros((2, n))


def add(sig, schlag, gain=1.0, pan=0.0, raum=0.2):
    i = max(0, int(schlag * S * SR))
    sig = sig[: max(0, n - i)] * gain
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * sig
    mix[:, i : i + len(sig)] += lr
    hall[:, i : i + len(sig)] += lr * raum


def zeit(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hi) ** 4) * (1 - 1 / (1 + (f / lo) ** 4)), len(x))


def saite(m, d, hell=0.5, hart=1.0):
    """Gezupfte Stahlsaite: Teiltöne mit Anschlagpunkt, Inharmonizität und eigenem Abklingen."""
    t, f = zeit(d), hz(m)
    s = np.zeros_like(t)
    for k in range(1, 40):
        fk = f * k * np.sqrt(1 + 0.00011 * k * k)
        if fk > 9500:
            break
        a = np.sin(np.pi * k * 0.17) / k * np.exp(-k * (0.09 - 0.06 * hell))
        ab = 1.1 + 0.42 * k * (f / 220) ** 0.3
        s += a * np.sin(2 * np.pi * fk * t + rng.random() * 0.4) * (0.75 * np.exp(-t * ab * 1.6) + 0.25 * np.exp(-t * ab * 0.45))
    s += band(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 260) * 0.10 * hart
    korpus = band(s, 85, 260) * 0.55
    return (s + korpus) * np.minimum(1, t / 0.0015) * np.clip((d - t) / 0.03, 0, 1)


# Griffe von der tiefen zur hohen Saite
GRIFF = {"A": (45, 52, 57, 61, 64), "D": (50, 57, 62, 66), "E": (40, 47, 52, 56, 59, 64), "Fm": (42, 49, 54, 57, 61, 66), "Dadd": (50, 57, 64, 66), "Asus": (45, 52, 57, 62, 64)}


def schlag(akk, b, d, g, ab=True):
    toene = GRIFF[akk] if ab else GRIFF[akk][::-1][:4]
    for j, m in enumerate(toene):
        for v, pan in ((0.0, -0.45), (0.06, 0.45)):              # zwei Gitarren, links und rechts
            add(saite(m + v, d * S, 0.75 if ab else 0.9), b + (j * 0.011 + (pan > 0) * 0.012) / S, g * (0.95 if ab else 0.7), pan)


# Takt 1 und 3–4: geschlagen, Takt 2: gezupft
RASTER = [(0, .95, 1, 1.0), (1, .5, 1, .75), (1.5, .5, 0, .8), (2, .5, 1, .9), (2.5, .5, 0, .75), (3, .5, 1, .8), (3.5, .5, 0, .8)]
AKK = {0: ("A", "D"), 2: ("Fm", "D"), 3: ("D", "E")}
for takt, (a1, a2) in AKK.items():
    laut = {0: .125, 2: .125, 3: .14}[takt]
    for b, d, ab, g in RASTER:
        schlag(a1 if b < 2 else a2, takt * 4 + b, d + 0.35, laut * g, bool(ab))
for b, m in zip(np.arange(4, 8, 0.5), (45, 61, 57, 64, 50, 66, 57, 62)):
    add(saite(m, 1.6, 0.6), b, 0.32, -0.3, 0.35); add(saite(m + 12.04, 1.2, 0.6), b, 0.10, 0.4, 0.4)

# Kleine Gesangslinie als zweite Gitarre (eigene Melodie)
for b, m, g in ((0.5, 76, .8), (1, 73, .9), (1.5, 76, .8), (2, 78, 1), (3, 74, .9), (4, 73, .8), (5.5, 71, .7), (6, 74, .9), (7, 69, .8),
                (8, 69, .9), (8.5, 73, .8), (9, 78, 1), (10, 76, .9), (10.5, 74, .8), (11, 78, 1), (12, 78, .9), (12.5, 81, 1), (13.5, 78, .9), (14, 80, 1), (15, 83, 1), (16, 81, 1.2)):
    add(saite(m, 1.5 if b < 16 else 2.4, 0.7), b, 0.24 * g, 0.12, 0.5)

# Bass
for b, m in ((0, 45), (2, 50), (3.5, 49), (4, 45), (6, 50), (8, 42), (9.5, 42), (10, 38), (12, 38), (13, 38), (13.5, 39), (14, 40), (15, 40), (16, 33)):
    t = zeit(0.95 if b < 16 else 2.0)
    s = sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (1.6 + k)) / k**1.4 for k in range(1, 7)) * np.minimum(1, t / 0.006)
    add(s, b, 0.33, 0, 0.05)

# Schlagzeug: weiche Bassdrum, Besen, Tamburin
def bum():
    t = zeit(0.25)
    return np.sin(2 * np.pi * (52 * t + 3 * (1 - np.exp(-t * 35)))) * np.exp(-t * 13)


def besen(d=0.16):
    t = zeit(d)
    return band(rng.standard_normal(len(t)), 900, 6000) * np.exp(-t * 22) * np.minimum(1, t / 0.004)


def schelle():
    t = zeit(0.09)
    return band(rng.standard_normal(len(t)), 6500, 13000) * np.exp(-t * 45)


for takt in (0, 2, 3):
    for b in (0, 2, 2.5):
        add(bum(), takt * 4 + b, 0.42, 0, 0.05)
    for b in (1, 3):
        add(besen(), takt * 4 + b, 0.26, 0.1)
    for b in np.arange(0, 4, 0.5):
        add(schelle(), takt * 4 + b, 0.09 if b % 1 else 0.05, 0.4)
for b in np.arange(14.5, 16, 0.25):
    add(besen(), b, 0.10 + 0.12 * (b - 14.5), -0.1)

# Feuerwerk leise dahinter, Szenenzeit wie in index.html: (t0 - 2.74) / 1.3
for t0, x, k in ((2.62, 540, 1.25), (3.0, 220, .9), (3.3, 880, 1), (3.72, 420, 1.05), (4.05, 800, .8), (4.3, 180, 1), (4.62, 640, 1.3), (4.95, 930, .85), (5.2, 330, .95)):
    t = zeit(0.8)
    add(band(rng.standard_normal(len(t)), 40, 480) * np.exp(-t * 8), max(0, (t0 - 2.74) / 1.3) / S, 0.17 * k, (x - 540) / 600, 0.7)


def gloeckchen(m, d=1.6):
    t = zeit(d)
    return (np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 3) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 7)) * np.minimum(1, t / 0.002)


for i, m in enumerate((81, 85, 88, 90, 93, 97)):                 # Lichterweg
    add(gloeckchen(m), 8 + i * 0.5, 0.05, -0.3 + i * 0.12, 0.7)

# Schluss: voller A-Dur-Schlag, Glöckchen, Becken
schlag("A", 16, 4, 0.19)
for j, m in enumerate((69, 73, 76, 81)):
    add(saite(m, 2.2, 0.7), 16 + 0.5 * j, 0.17, 0.2, 0.6)
add(bum(), 16, 0.5); add(gloeckchen(93, 2), 16, 0.06, 0.2, 0.8); add(gloeckchen(100, 2), 17, 0.03, -0.2, 0.8)
t = zeit(2.0)
add(band(rng.standard_normal(len(t)), 4500, 12000) * np.where(t < 0.9, (t / 0.9) ** 3, np.exp(-(t - 0.9) * 3.5)), 16 - 0.9 / S, 0.06, 0.2, 0.4)

t = zeit(1.6)
for c in range(2):
    ir = band(rng.standard_normal(len(t)), 220, 5500) * np.exp(-t * 4)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.6 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.9) * 1.2)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.5 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
