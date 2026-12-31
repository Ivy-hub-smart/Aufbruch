"""Walzer zum Video «2027» (eigene Synthese, lizenzfrei).

python3 walzer-musik.py public/walzer-musik.wav

Melodie: Johann Strauss (Sohn), «An der schönen blauen Donau» op. 314 (1867), gemeinfrei.
Gekürzt auf 20 Takte, D-Dur, Takt = 0.93 s, Takt 1 bei 1.2 s (gleich wie index.html).
Besetzung: Streicher, Horn, Holzbläser für die Antworten, Harfe, Glockenspiel, Pauke.
Der zweite Schlag kommt wie in Wien einen Hauch zu früh.
"""
import sys
import wave

import numpy as np

SR, DUR = 44100, 22.0
TAKT, T1 = 0.93, 1.2
n = int(SR * DUR)
rng = np.random.default_rng(1867)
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


# Melodie: (Takt, Schlag, Ton, Dauer in Schlägen); Takt 0 Schlag 2 = Auftakt
MELODIE = [
    (0, 2, 62, 1), (1, 0, 62, 1), (1, 1, 66, 1), (1, 2, 69, 1), (2, 0, 69, 2),
    (4, 2, 61, 1), (5, 0, 61, 1), (5, 1, 64, 1), (5, 2, 71, 1), (6, 0, 71, 2),
    (8, 2, 62, 1), (9, 0, 62, 1), (9, 1, 66, 1), (9, 2, 69, 1), (10, 0, 74, 2),
    (12, 2, 64, 1), (13, 0, 64, 1), (13, 1, 67, 1), (13, 2, 71, 1), (14, 0, 71, 3), (15, 0, 71, 1), (15, 1, 68, 1), (15, 2, 69, 1),
    (16, 0, 78, 3), (17, 0, 78, 1), (17, 1, 74, 1), (17, 2, 66, 1), (18, 0, 66, 2), (18, 2, 64, 1), (19, 0, 71, 2), (19, 2, 69, 1), (20, 0, 74, 4),
]
# Antworten der Bläser: je zwei leichte Akkorde (Schlag 3 und 1)
ANTWORT = [(2, (78, 81)), (3, (74, 78)), (6, (79, 83)), (7, (74, 78)), (10, (81, 86)), (11, (79, 83))]
# Begleitung: Bass und Akkord je Takt
D, A7, G, EM = (38, (57, 62, 66)), (45, (57, 61, 67)), (43, (59, 62, 67)), (40, (59, 64, 67))
AKKORDE = [D, D, D, D, A7, A7, A7, D, D, D, G, G, EM, EM, EM, D, D, A7, A7]

for takt, s, m, d in MELODIE:
    leise = 0.75 if takt < 4 else 1.0 if takt < 12 else 1.12
    st, dd = wann(takt, s), d * TAKT / 3 * 0.97
    add(streicher(m, dd, 0.045 if d == 1 else 0.06), st, 0.150 * leise, -0.25)
    add(streicher(m - 12, dd, 0.06, hell=1500, stimmen=3), st, 0.090 * leise, 0.3)
    if takt < 12:
        add(horn(m - 12, dd), st, 0.050, 0.35, 0.6)
    if takt >= 8:      # zweite Hälfte: volles Orchester, Geigen in der Oktave
        add(streicher(m + 12, dd, 0.05, hell=3400), st, 0.075, -0.4)
        add(glocksp(m + 24), st, 0.016, 0.25, 0.7)

for takt, toene in ANTWORT:
    for st in (wann(takt, 2), wann(takt + 1, 0)):
        for m in toene:
            add(floete(m, 0.15), st, 0.060, 0.4, 0.55)
            add(zupf(m, 0.5), st, 0.075, -0.45, 0.5)
        add(glocksp(toene[1] + 12), st, 0.014, 0.1, 0.7)

for i, (bass, akk) in enumerate(AKKORDE, 1):
    laut = 0.75 if i < 4 else 1.0
    b = bass if i % 2 else bass + (7 if bass < 43 else -5)
    add(zupf(b, 0.9, 2.2), wann(i), 0.30 * laut, 0.15, 0.3)
    add(zupf(b + 12, 0.7, 3.0), wann(i), 0.10 * laut, 0.15, 0.3)
    for s, frueh, g in ((1, 0.030, 1.0), (2, 0.0, 0.85)):
        for m in akk:
            add(streicher(m, 0.13, 0.015, 0.09, 1800, 3), wann(i, s) - frueh, 0.055 * g * laut, 0.05, 0.3)
            add(horn(m, 0.10), wann(i, s) - frueh, 0.014 * g * laut, 0.35, 0.4)
    if i > 8:          # liegende Akkorde als Wärme
        for m in akk:
            add(streicher(m, TAKT, 0.2, 0.25, 1100, 3), wann(i), 0.026, 0.4)

# Harfe: Einleitung, Übergang zur zweiten Hälfte, Schluss
for st, d, toene in ((0.05, 0.80, [45, 50, 54, 57, 62, 66, 69, 74, 78, 81]), (wann(8, 0.2), 0.52, [50, 57, 62, 66, 69, 74, 78, 81, 86]), (wann(19, 1), 0.60, [57, 61, 64, 67, 69, 73, 76, 79, 81, 85])):
    for j, m in enumerate(toene):
        add(zupf(m, 1.6, 1.6), st + d * j / len(toene), 0.085, -0.5 + j / len(toene), 0.6)
t, h = huelle(0.62, 0.55, 0.05)   # Becken in den Schlussakkord
add(band(rng.standard_normal(len(t)), 3000, 9000) * (t / 0.62) ** 2 * h, wann(20) - 0.6, 0.05, 0.2)

# Schluss: Akkord, dann zwei Tupfer und Pauke
for st, d, g in ((wann(20), 0.55, 1.0), (wann(21), 0.13, 0.95), (wann(21, 1), 0.13, 0.0), (wann(22) - 0.31, 1.0, 1.15)):
    if not g:
        continue
    for m in (50, 57, 62, 66, 69, 74, 78, 86):
        add(streicher(m, d, 0.02, 0.18, 2600, 4), st, 0.060 * g, (m - 66) / 40, 0.6)
    for m in (50, 57, 62, 66):
        add(horn(m, d), st, 0.040 * g, 0.3, 0.6)
    add(pauke(38), st, 0.26 * g, 0.1, 0.5)
    add(zupf(38, 1.2, 2), st, 0.30 * g)
    add(glocksp(98), st, 0.022 * g, 0.2, 0.8)
for i in (9, 11, 13, 16, 18):
    add(pauke(45 if i == 18 else 38), wann(i), 0.12, 0.1, 0.5)

# Konzertsaal
t = np.arange(int(2.2 * SR)) / SR
for c in range(2):
    ir = band(rng.standard_normal(len(t)), 160, 4200) * np.exp(-t * 3.0) * np.minimum(1, t / 0.012)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    trocken[c] += 0.7 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]

aus = np.tanh(trocken / np.abs(trocken).max() * 1.7)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.45 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
