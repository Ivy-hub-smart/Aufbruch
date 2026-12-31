"""Fröhlicher Partysong zum Familienvideo 2027 (eigene Komposition und Synthese, lizenzfrei).

python3 familie-party.py public/familie-party.wav

144 BPM, 6 Takte = 10 s, C-Dur. Schläge wie in index.html:
  0–4    Klatschen und Marimba, auf 1, 2, 3, 4 hüpft je eine Figur herein
  4–8    Party mit Bass, Bläsern und Klavier
  8–12   die Ziffern: vier steigende Treffer auf 8, 9, 10, 11
  12–22  Refrain mit Kinderrufen, 22 Schlusssprung
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 144
n = int(SR * DUR)
rng = np.random.default_rng(1442)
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


def blaeser(m, d):  # Trompete mit kleinem Anriss, dazu eine Oktave tiefer Posaune
    t = zeit(d + 0.05)
    f = hz(m) * (1 - 0.035 * np.exp(-t * 45)) * (1 + 0.004 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / 0.25 - 0.5, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    hell = np.exp(-t * 3) * 0.6 + 0.4
    s = sum(np.sin(ph * k) * a * hell ** (k / 4) for k, a in ((1, 1), (2, .85), (3, .75), (4, .5), (5, .36), (6, .22), (7, .13), (8, .08)))
    s = s + 0.55 * sum(np.sin(ph * k / 2) / k for k in range(1, 7))
    return s * np.minimum(1, t / 0.014) * np.clip((d + 0.05 - t) / 0.05, 0, 1)


def hey():  # Gruppe ruft «Hey!»: Stimmen mit Formanten von E nach I
    t = zeit(0.34)
    s = np.zeros_like(t)
    for _ in range(9):
        f0 = rng.choice([130, 165, 220, 262]) * rng.uniform(0.94, 1.06) * (1 + 0.10 * np.exp(-t * 14) - 0.18 * t / 0.34)
        ph = 2 * np.pi * np.cumsum(f0) / SR + rng.random() * 6
        x = np.clip(t / 0.22, 0, 1)
        f1, f2 = 560 - 190 * x, 1750 + 400 * x
        for k in range(1, 26):
            fk = f0 * k
            s += np.sin(ph * k) / k**0.6 * (np.exp(-((fk - f1) / 130) ** 2) + 0.55 * np.exp(-((fk - f2) / 210) ** 2) + 0.2 * np.exp(-((fk - 2700) / 300) ** 2))
    s += band(rausch(0.34), 900, 4000) * np.exp(-t * 45) * 1.2
    return s / 9 * np.minimum(1, t / 0.015) * np.exp(-np.clip(t - 0.13, 0, None) * 13)


def klavier(m, d):  # House-Piano: hell und kurz angeschlagen
    t = zeit(d + 0.12)
    f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.0004 * k * k) * t) / k**1.05 * np.exp(-t * (2.2 + 1.1 * k)) for k in range(1, 14) if f * k < 10000)
    return (s + band(rausch(d + 0.12)[: len(t)], 1500, 6000) * np.exp(-t * 220) * 0.15) * np.minimum(1, t / 0.002) * np.clip((d + 0.12 - t) / 0.12, 0, 1)


def kinder():  # dieselben Rufe, höher und kürzer
    s = hey()
    return np.interp(np.arange(0, len(s), 1.42), np.arange(len(s)), s)


def marimba(m):
    t = zeit(0.45)
    return (np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * hz(m) * 3.93 * t) * np.exp(-t * 26)) * np.minimum(1, t / 0.002)


def hopp():  # «Boing» beim Hereinhüpfen
    t = zeit(0.26)
    f = 260 + 520 * (t / 0.26) ** 0.6
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.26)


# Akkorde: (Schlag, Ende, Bass, Griff)
TEIL = [(0, 4, 36, (60, 64, 67)), (4, 6, 36, (60, 64, 67)), (6, 8, 41, (60, 65, 69)), (8, 9, 36, (60, 64, 67)), (9, 10, 38, (62, 65, 69)), (10, 11, 40, (64, 67, 71)), (11, 12, 43, (62, 67, 71)),
        (12, 14, 41, (60, 65, 69)), (14, 16, 36, (60, 64, 67)), (16, 18, 45, (60, 64, 69)), (18, 20, 41, (60, 65, 69)), (20, 22, 43, (59, 62, 67))]
for a, e, bass, akk in TEIL:
    for b in range(a, e):
        add(kick(), b, 0.72 if a >= 4 else 0.45)
        if b % 2:
            add(clap(), b, 0.40)
        add(hat(0.08), b + 0.5, 0.17, 0.3)
        if a < 4:
            continue
        for q in (0.25, 0.75):
            add(hat(0.03), b + q, 0.07, -0.3)
        add(saege(bass, 0.40 * S, 1000, 3, 0.004), b + 0.5, 0.40, 0, 0.02, pump)     # hüpfender Bass
        add(saege(bass + 12, 0.18 * S, 1300, 3, 0.004), b + 0.75, 0.20, 0, 0.02, pump)
        for m in akk:
            add(klavier(m + 12, 0.35 * S), b + 0.5, 0.13, (m - 65) / 9, 0.25)
            add(saege(m, S, 2400, 5, 0.009, 0.02), b, 0.034, (m - 65) / 9, 0.25, pump)
        if a >= 12:                                                                   # Tamburin
            for q in np.arange(0, 1, 0.25):
                add(hat(0.05), b + q, 0.06 if q % 0.5 else 0.10, -0.6)

# Einleitung: Marimba läuft hoch, bei jedem Hüpfer ein «Boing» und ein Treffer
for i, m in enumerate((72, 76, 79, 76, 74, 77, 81, 77)):
    add(marimba(m), i * 0.5, 0.34, 0.3 * (-1) ** i, 0.35)
for b, m, pan in ((1, 79, -.6), (2, 72, -.2), (3, 76, .2), (4, 84, .6)):
    add(hopp(), b - 0.62, 0.17, pan, 0.2); add(marimba(m + 12), b, 0.24, pan, 0.4)
for q in np.arange(3, 4, 0.25):
    add(clap(), q, 0.14 + 0.16 * (q - 3), 0.1)

# Bläser: eigene Melodie, bei den Ziffern vier steigende Treffer
MELODIE = [(4, 79, .45), (4.5, 76, .45), (5, 79, .45), (5.75, 81, .5), (6.5, 81, .45), (7, 77, .45), (7.5, 79, .45),
           (12, 81, .7), (12.75, 81, .22), (13, 84, .45), (13.5, 81, .45), (14, 79, .9), (15, 76, .45), (15.5, 79, .45),
           (16, 84, .7), (16.75, 83, .22), (17, 81, .45), (17.5, 79, .45), (18, 81, .45), (18.5, 77, .45), (19, 84, .9), (20, 83, .45), (20.5, 79, .45), (21, 83, .45), (21.5, 86, .45)]
for b, m, d in MELODIE:
    add(blaeser(m, d * S), b, 0.105, 0.15, 0.3); add(blaeser(m - 12, d * S), b, 0.040, -0.4, 0.3)
    add(marimba(m + 12), b, 0.13, -0.2, 0.35); add(saege(m + 12, d * S * 0.8, 6000, 3, 0.007), b, 0.028, -0.15, 0.3)
for i, (_, _, _, akk) in enumerate(TEIL[3:7]):
    for m in akk + (akk[0] + 12,):
        add(blaeser(m + 12, 0.42 * S), 8 + i, 0.075, (m - 66) / 14, 0.4)
    add(hopp(), 8 + i - 0.35, 0.12, -0.6 + 0.4 * i, 0.2)
    for j, z in enumerate((0, 4, 7, 12)):
        add(marimba(akk[0] + 12 + z), 8 + i + 0.5 + j * 0.125, 0.15, -0.6 + 0.4 * i, 0.4)

for b, g in ((3.5, .30), (5.5, .30), (7.5, .34), (11.5, .36), (13.5, .30), (15.5, .36), (17.5, .30), (19.5, .36), (21.5, .32), (22, .42)):
    add(kinder(), b, g, 0.35, 0.3); add(kinder(), b + 0.03, g * 0.8, -0.35, 0.3); add(hey(), b, g * 0.7, 0, 0.3)
for q in np.arange(20.5, 22, 0.25):
    add(clap(), q, 0.12 + 0.12 * (q - 20.5), 0.1, 0.2)

for b, x, k in ((0, 540, 1.5), (1.5, 200, .8), (4, 540, 1.6), (6, 920, .8), (8, 190, .8), (9, 410, .7), (10, 670, .7), (11, 890, .8), (13, 140, .9), (16, 540, 1.1), (18, 960, .9), (20, 160, .9), (22, 540, 1.7)):   # Feuerwerk
    t = zeit(1.0)
    add(band(rausch(1.0), 40, 700) * np.exp(-t * 7), b, 0.14 * k, (x - 540) / 600, 0.6)
for b in (4, 12, 22):
    t = zeit(1.6)
    add(band(rausch(1.6), 4000, 12000) * np.exp(-t * 3), b, 0.16, 0.2, 0.3)

# Schluss auf Schlag 22
add(kick(), 22, 0.8); add(clap(), 22, 0.4, 0, 0.4)
for m in (36, 48, 55, 60, 64, 67, 72, 76, 79):
    add(saege(m, 0.40, 4500, 5, 0.008, 0.005, 0.25), 22, 0.070, (m - 60) / 40, 0.5)
add(blaeser(84, 0.45), 22, 0.11, 0.1, 0.5); add(blaeser(79, 0.45), 22, 0.07, -0.3, 0.5)
for i, m in enumerate((84, 88, 91, 96)):
    add(marimba(m), 22 + i * 0.125, 0.2, 0.2, 0.5)

# Sidechain: Bass und Flächen weichen der Bassdrum
q = (np.arange(n) / SR / S) % 1.0
mix += pump * (0.25 + 0.75 * np.clip(q / 0.38, 0, 1) ** 1.3)
t = zeit(1.1)
for c in range(2):
    ir = band(rausch(1.1), 250, 6500) * np.exp(-t * 6)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.55 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.15)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.25 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
