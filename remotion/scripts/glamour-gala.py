"""Glamouröse Silvester-Disco zum Goldvideo 2027 (eigene Komposition und Synthese, lizenzfrei).

python3 glamour-gala.py public/glamour-gala.wav

120 BPM, 5 Takte = 20 Schläge = 10 s, A-Dur. Schläge wie in index.html:
  0–8    Harfe, Glitzer und Streicher, die Sternschnuppen rauschen vorbei, Anlauf
  8–18   Disco-Gala: Bassdrum, Oktavbass, Klavier, Streicherläufe, Fanfaren, Chor
  18     Schlussakkord
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 120
n = int(SR * DUR)
rng = np.random.default_rng(1231)
mix, hall, pump = np.zeros((2, n)), np.zeros((2, n)), np.zeros((2, n))


def add(sig, schlag, gain=1.0, pan=0.0, raum=0.15, bus=None):
    i = max(0, int(schlag * S * SR))
    sig = sig[: max(0, n - i)] * gain
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * sig
    (mix if bus is None else bus)[:, i : i + len(sig)] += lr
    hall[:, i : i + len(sig)] += lr * raum


def zeit(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hi) ** 6) * (1 - 1 / (1 + (f / lo) ** 6)), len(x))


def rausch(d):
    return rng.standard_normal(int(d * SR))


def kick():
    t = zeit(0.3)
    return np.sin(2 * np.pi * (48 * t + 7.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 9) + 0.5 * np.exp(-t * 400)


def clap():
    t = zeit(0.22)
    h = sum(np.where(t >= d, np.exp(-np.clip(t - d, 0, None) * k), 0) * g for d, k, g in ((0, 180, .6), (0.011, 180, .7), (0.022, 24, 1)))
    return band(rausch(0.22), 800, 6500) * h


def hat(d=0.05):
    t = zeit(d)
    return band(rausch(d), 7000, 14000) * np.exp(-t * 3 / d)


def saege(m, d, hell=4000, stimmen=5, breit=0.006, an=0.006, ab=0.05):
    t = zeit(d + ab)
    s = np.zeros_like(t)
    for v in np.linspace(-1, 1, stimmen):
        f, p = hz(m) * (1 + v * breit), rng.random() * 6.28
        for k in range(1, 22):
            if f * k > 11000:
                break
            s += np.sin(2 * np.pi * f * k * t + p * k) / k / (1 + (f * k / hell) ** 2)
    return s / stimmen * np.minimum(1, t / an) * np.clip((d + ab - t) / ab, 0, 1)


def klavier(m, d):  # House-Piano: hell und kurz angeschlagen
    t = zeit(d + 0.12)
    f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.0004 * k * k) * t) / k**1.05 * np.exp(-t * (2.2 + 1.1 * k)) for k in range(1, 14) if f * k < 10000)
    return (s + band(rausch(d + 0.12)[: len(t)], 1500, 6000) * np.exp(-t * 220) * 0.15) * np.minimum(1, t / 0.002) * np.clip((d + 0.12 - t) / 0.12, 0, 1)


def gesang(m, d, von, vokal="o", weich=0.06):
    """Eine gesungene Note: Obertöne durch die Resonanzen eines Vokals, mit Gleiten und Vibrato."""
    F = {"a": ((750, 110, 1), (1200, 130, .6), (2750, 220, .32), (3300, 260, .22)),
         "o": ((480, 100, 1), (880, 120, .55), (2650, 220, .22), (3200, 260, .16))}[vokal]
    t = zeit(d + 0.14)
    vib = 0.010 * np.sin(2 * np.pi * (5.3 + rng.uniform(-.3, .3)) * t + rng.random() * 6) * np.clip(t / 0.35 - 0.45, 0, 1)
    f = hz(m) * 2 ** ((von - m) / 12 * np.exp(-t * 17)) * (1 + vib + 0.0015 * np.sin(2 * np.pi * 1.7 * t + rng.random() * 6))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.zeros_like(t)
    for k in range(1, 34):
        fk = f * k
        if fk.min() > 5200:
            break
        s += np.sin(ph * k + k * 0.4) / k**0.85 * (0.05 + sum(a * np.exp(-0.5 * ((fk - c) / b) ** 2) for c, b, a in F))
    s += band(rausch(d + 0.14)[: len(t)], 1500, 6000) * 0.012
    return s * np.minimum(1, t / weich) * np.clip((d + 0.14 - t) / 0.14, 0, 1)


def chor(toene, b, d, g, vokal="a"):
    for m in toene:
        for i in range(5):
            add(gesang(m + rng.normal(0, 0.09), d * S, m - 0.3, vokal, 0.10), b + abs(rng.normal(0, 0.02)), g, rng.uniform(-.85, .85), 0.6)


def horn(m, d):
    t = zeit(d + 0.12)
    f = hz(m) * (1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t - 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    hell = 0.55 + 0.35 * np.minimum(1, t / 0.12)
    s = sum(np.sin(ph * k) * hell**k * (1.0 if k < 5 else 0.7) for k in range(1, 12))
    return s * np.minimum(1, t / 0.035) * np.clip((d + 0.12 - t) / 0.12, 0, 1)


def pauke(m, d=1.3):
    t = zeit(d)
    f = hz(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * z) for k, a, z in ((1, 1, 3.2), (1.5, .6, 4.5), (1.98, .4, 6), (2.44, .25, 8))) + 0.35 * band(rausch(d), 60, 900) * np.exp(-t * 30)


def tief(d=1.6):  # grosse Trommel
    t = zeit(d)
    return np.sin(2 * np.pi * (44 * t + 2.4 * (1 - np.exp(-t * 22)))) * np.exp(-t * 4) + 0.6 * band(rausch(d), 60, 1600) * np.exp(-t * 24)


def glocke(m, d=1.1):
    t = zeit(d)
    return (np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 8) + 0.15 * np.sin(2 * np.pi * hz(m) * 5.4 * t) * np.exp(-t * 16)) * np.exp(-t * 5) * np.minimum(1, t / 0.002)


def harfe(m, d=1.3):
    t = zeit(d)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (2.6 + 1.6 * k)) / k**1.2 for k in range(1, 8)) * np.minimum(1, t / 0.003)


def streicher(m, d, g, b, breit=0.8, hell=3600):
    for i in range(4):
        add(saege(m, d * S, hell, 5, 0.005 + 0.001 * i, 0.03, 0.12), b + 0.01 * i, g, -breit + 2 * breit * i / 3, 0.45, pump)


# Akkorde: (Schlag, Ende, Bass, Griff) – fis-Moll, D | E | A, E, fis, D, E | A
TEIL = [(0, 3, 42, (57, 61, 66)), (3, 6, 38, (57, 62, 66)), (6, 8, 40, (56, 59, 64)), (8, 10, 33, (57, 61, 64)), (10, 12, 40, (56, 59, 64)), (12, 14, 42, (57, 61, 66)), (14, 16, 38, (57, 62, 66)), (16, 18, 40, (59, 62, 68)), (18, 20, 33, (57, 61, 64))]

# Auftakt
for a, e, bass, akk in TEIL[:3]:
    add(saege(bass, (e - a) * S, 500, 3, 0.003, 0.05, 0.2), a, 0.26, 0, 0.2)
    for m in akk:
        streicher(m, e - a, 0.030 + 0.010 * a / 3, a, 0.9, 2600)
        streicher(m + 12, e - a, 0.014 + 0.012 * a / 3, a, 0.6, 3000)
    toene = sorted(m + 12 * o for m in akk for o in (0, 1, 2))
    for i in range(int((e - a) * 4)):                                    # Harfenläufe
        m = toene[i % len(toene)] if (i // len(toene)) % 2 == 0 else toene[-1 - i % len(toene)]
        add(harfe(m), a + i * 0.25, 0.17, -0.7 + 1.4 * (i % 9) / 8, 0.6)
for b in range(4, 8):
    add(kick(), b, 0.40 + 0.06 * (b - 4)); add(hat(0.06), b + 0.5, 0.10, 0.3)
for i, q in enumerate(np.arange(6, 8, 0.25)):
    add(clap(), q, 0.07 + 0.035 * i, 0.1, 0.3)
for i, q in enumerate(np.arange(7, 8, 0.125)):
    add(pauke(40, 0.5), q, 0.14 + 0.045 * i, -0.2, 0.4)
t = zeit(4 * S * 0.97)
x = t / t[-1]
add(band(rng.standard_normal(len(t)), 1500, 11000) * x**2.6, 4, 0.17, 0, 0.4)

# Sternschnuppen: Rauschen von einer Seite zur andern, dazu ein fallender Glockenlauf (Zeiten wie SCHNUPPEN)
for b, seite, g in ((.1, 1, 1.2), (.9, 1, .6), (1.5, 1, .8), (2.4, -1, 1), (3.6, 1, .7), (5, 1, .8), (6.2, -1, .7), (6.8, 1, 1), (9.6, 1, .5), (11.4, -1, .5), (13.2, 1, .4), (14.6, 1, .5), (17, 1, .6), (17.2, -1, .6)):
    t = zeit(0.8)
    r = band(rausch(0.8), 2500, 9000) * np.sin(np.pi * np.minimum(1, t / 0.8)) ** 2
    for j in range(8):
        i0, i1 = j * len(t) // 8, (j + 1) * len(t) // 8
        add(r[i0:i1], b + i0 / SR / S, 0.10 * g, seite * (0.9 - 0.25 * j), 0.3)
    for j, m in enumerate((97, 93, 90, 88, 85, 81)):
        add(glocke(m, 0.7), b + j * 0.125, 0.055 * g, seite * (0.8 - 0.3 * j), 0.8)

# Gala
for a, e, bass, akk in TEIL[3:8]:
    for b in range(a, e):
        add(kick(), b, 0.82); add(hat(0.10), b + 0.5, 0.20, 0.3)
        for q in (0.25, 0.75):
            add(hat(0.03), b + q, 0.08, -0.3)
        if b % 2:
            add(clap(), b, 0.46, 0, 0.3)
        for q, o in ((0, 0), (0.25, 12), (0.5, 0), (0.75, 12)):           # Oktavbass
            add(saege(bass + o, 0.21 * S, 1300, 3, 0.004), b + q, 0.34 if o == 0 else 0.24, 0, 0.02, pump)
        for q in ((0, 0.75) if b % 2 == 0 else (0.5,)):                    # Klavier synkopisch
            for m in akk:
                add(klavier(m + 12, 0.45 * S), b + q, 0.15, (m - 62) / 10, 0.3)
    for m in akk:
        streicher(m, e - a, 0.026, a)
    chor(akk, a, e - a, 0.050)
# eigene Fanfare und Streicherlauf
for b, m, d in ((8, 69, .5), (8.75, 73, .25), (9, 76, 1), (10, 75, .5), (10.5, 71, .5), (11, 68, 1), (12, 69, .5), (12.75, 73, .25), (13, 78, 1), (14, 78, .5), (14.5, 76, .5), (15, 74, 1), (16, 76, .5), (16.5, 78, .5), (17, 80, 1), (18, 81, 1.7)):
    add(horn(m, d * S), b, 0.085, -0.4, 0.45); add(horn(m, d * S), b + 0.015, 0.060, 0.4, 0.45)
    add(saege(m, d * S, 5200, 5, 0.007, 0.012), b, 0.085, 0, 0.35); add(glocke(m + 12), b, 0.060, 0.3, 0.6)
LAEUFE = {9: (76, 78, 80, 81, 83, 85, 87, 88), 11: (87, 85, 83, 80, 83, 85, 87, 88), 13: (85, 86, 88, 90, 88, 90, 92, 93), 15: (90, 88, 86, 85, 86, 88, 90, 92), 17: (83, 85, 86, 88, 90, 92, 93, 95)}
for b, lauf in LAEUFE.items():
    for i, m in enumerate(lauf):
        streicher(m, 0.12, 0.050, b + i * 0.125, 0.7, 6000)

for b, g in ((8, .75), (16, .5), (18, .85)):
    add(tief(), b, g, 0, 0.5); t = zeit(2.0)
    add(band(rausch(2.0), 3500, 12000) * np.exp(-t * 2.4), b, 0.24 * g, 0.25, 0.4)
for b, x0, k in ((8, 540, 1.6), (9, 190, .8), (9.5, 900, .8), (11, 930, .8), (12, 540, 1.1), (13.5, 910, .8), (15, 900, .8), (16, 540, 1.2), (16.5, 130, .8), (18, 540, 1.6), (18.5, 160, .9)):   # Feuerwerk (Zeiten wie RAKETEN)
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7), b, 0.13 * k, (x0 - 540) / 600, 0.6)
    t = zeit(1.4)
    kn = np.where(rng.random(len(t)) > 0.9985, rng.standard_normal(len(t)), 0)
    kn = np.convolve(kn, np.exp(-np.arange(160) / 25) * rng.standard_normal(160))[: len(t)]
    add(kn * np.exp(-(((t - 0.7) / 0.35) ** 2)), b, 0.05 * k, (x0 - 540) / 600, 0.4)

# Schlussakkord
add(kick(), 18, 0.8); add(clap(), 18, 0.4, 0, 0.5); add(pauke(33), 18, 0.4, -0.2, 0.5)
for m in (33, 45, 52, 57, 61, 64, 69, 73, 76):
    add(saege(m, 0.75, 4200, 5, 0.008, 0.005, 0.25), 18, 0.055, (m - 57) / 40, 0.5)
chor((57, 61, 64, 69), 18, 1.6, 0.07)
for i, m in enumerate((81, 85, 88, 93, 97, 100, 97, 100)):
    add(glocke(m), 18 + i * 0.125, 0.09, -0.6 + 0.17 * i, 0.8)

# Bassdrum drückt Bass und Streicher weg
q = (np.arange(n) / SR / S) % 1.0
mix += pump * np.where(np.arange(n) / SR / S >= 8, 0.3 + 0.7 * np.clip(q / 0.4, 0, 1) ** 1.2, 1)

# Halle
t = zeit(2.2)
for c in range(2):
    ir = band(rausch(2.2), 200, 6000) * np.exp(-t * 3.0)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.65 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.3)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.4 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
