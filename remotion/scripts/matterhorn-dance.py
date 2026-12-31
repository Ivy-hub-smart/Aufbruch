"""Melodischer Dance-Hit im Radio-Stil um 2001 zum Matterhorn-Video (eigene Komposition, lizenzfrei).

python3 matterhorn-dance.py public/matterhorn-dance.wav

168 BPM, 7 Takte = 28 Schläge = 10 s, E-Dur. Schläge wie in index.html:
  0–8    Klavier mit warmer Fläche, Wirbel und Anlauf
  8–26   Refrain: saubere Bassdrum, rollender Bass, breite Synthesizer, perlende Begleitung
  26     Schlussakkord
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 168
n = int(SR * DUR)
rng = np.random.default_rng(2001)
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


def breit(m, d, hell=6500, ab=0.10):  # Supersaw, links und rechts getrennt gestimmt
    return saege(m, d, hell, 7, 0.012, 0.004, ab), saege(m, d, hell, 7, 0.014, 0.004, ab)


def leadton(m, b, d, g):
    for v, k in ((0, 1.0), (0.75, 0.26), (1.5, 0.13)):      # Echo im Takt
        l, r = breit(m, d * S)
        add(l, b + v, g * k, -0.6, 0.35); add(r, b + v, g * k, 0.6, 0.35)
        l, r = breit(m + 12, d * S, 8000)
        add(l, b + v, g * k * 0.38, 0.5, 0.35); add(r, b + v, g * k * 0.38, -0.5, 0.35)


def rollbass(m, d):
    t = zeit(d + 0.02)
    s = sum(np.sin(2 * np.pi * hz(m) * k * t) / k * np.exp(-t * (2 + 3.5 * k)) for k in range(1, 12))
    return np.tanh(1.8 * s) * np.minimum(1, t / 0.003) * np.clip((d + 0.02 - t) / 0.02, 0, 1)


def perle(m):  # kurzer, heller Zupfton
    t = zeit(0.30)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) / k * np.exp(-t * (9 + 5 * k)) for k in range(1, 9)) * np.minimum(1, t / 0.002)


# Akkorde: (Schlag, Ende, Bass, Griff) – cis-Moll, A, E, H
TEIL = [(0, 4, 37, (56, 61, 64, 68)), (4, 6, 45, (57, 61, 64, 69)), (6, 8, 47, (54, 59, 63, 66)),
        (8, 12, 45, (57, 61, 64, 69)), (12, 16, 40, (56, 59, 64, 68)), (16, 20, 47, (54, 59, 63, 66)),
        (20, 22, 37, (56, 61, 64, 68)), (22, 24, 45, (57, 61, 64, 69)), (24, 26, 47, (54, 59, 63, 66))]
for a, e, bass, akk in TEIL:
    drop = a >= 8
    for m in akk:                                            # Fläche, im Refrain mit Pumpen
        add(saege(m, (e - a) * S * 0.98, 1500 if not drop else 3000, 7, 0.012, 0.05, 0.08), a, 0.055, (m - 62) / 9, 0.45, pump)
    if not drop:                                             # Klavier, gebrochen gespielt
        add(klavier(bass, 1.6 * S), a, 0.34, -0.2, 0.35); add(klavier(bass + 12, 1.6 * S), a, 0.20, -0.2, 0.35)
        for i, q in enumerate(np.arange(a, e, 0.5)):
            add(klavier(akk[(0, 2, 1, 3)[i % 4]], 0.9 * S), q, 0.17, -0.25 + 0.15 * (i % 4), 0.45)
        continue
    for b in range(a, e):
        add(kick(), b, 0.66)
        if b % 2:
            add(clap(), b, 0.36, 0, 0.35)
        add(hat(0.12), b + 0.5, 0.22, 0.25)
        for q in (0.25, 0.75):
            add(hat(0.03), b + q, 0.08, -0.3)
        for q, g in ((0.25, .8), (0.5, 1), (0.75, .85)):     # rollender Bass zwischen den Schlägen
            add(rollbass(bass - 12 if bass > 40 else bass, 0.23 * S), b + q, 0.20 * g, 0, 0.02, pump)
            add(rollbass(bass if bass > 40 else bass + 12, 0.2 * S), b + q, 0.15 * g, 0, 0.02, pump)
        for i, q in enumerate(np.arange(0, 1, 0.25)):        # perlende Begleitung
            m = akk[(i + b) % 4] + (24 if (i + b) % 3 == 0 else 12)
            add(perle(m), b + q, 0.12, 0.7 if i % 2 else -0.7, 0.5)
    for q in np.arange(a, e, 1):                             # Klavierstiche auf der Zwei-und
        for m in akk:
            add(klavier(m + 12, 0.4 * S), q + 0.5, 0.075, (m - 62) / 12, 0.3)

# Eigene Melodie: Anfang Klavier, Refrain Supersaw mit langen Bögen
for b, m, d in ((0, 80, 1.4), (1.5, 76, .5), (2, 75, .9), (3, 73, .9), (4, 76, 1.4), (5.5, 73, .5), (6, 75, .9), (7, 78, 1.0)):
    add(klavier(m, d * S + 0.3), b, 0.46, 0.1, 0.6); add(klavier(m + 12, d * S + 0.2), b, 0.13, 0.25, 0.6)
for b, m, d in ((8, 85, 1.4), (9.5, 83, .45), (10, 81, .9), (11, 76, .9), (12, 80, 1.9), (14, 78, .45), (14.5, 80, .45), (15, 83, .9),
                (16, 83, 1.4), (17.5, 80, .45), (18, 78, .9), (19, 75, .9), (20, 76, .9), (21, 80, .9), (22, 81, .9), (23, 85, .9),
                (24, 87, .7), (24.75, 85, .7), (25.5, 90, .45)):
    leadton(m, b, d, 0.115)
    add(klavier(m, d * S), b, 0.12, 0, 0.3)

# Wirbel, Rauschen und Anlauf in den Refrain
for q in np.concatenate([np.arange(5, 6.5, 0.5), np.arange(6.5, 7.25, 0.25), np.arange(7.25, 7.8, 0.125)]):
    add(clap(), q, 0.07 + 0.06 * (q - 5), 0.15, 0.3)
t = zeit(5 * S * 0.96)
x = t / t[-1]
add(band(rng.standard_normal(len(t)), 1200, 11000) * x**2.2, 3, 0.18, 0, 0.35)
for q in (25, 25.25, 25.5, 25.75):
    add(clap(), q, 0.24, 0.1, 0.25)

for b in (8, 16, 24, 26):
    t = zeit(1.8)
    add(band(rausch(1.8), 4000, 13000) * np.exp(-t * 2.8), b, 0.18, 0.25, 0.35)
for b, x, k in ((0.25, 800, 1), (2, 250, .9), (4, 850, .9), (5.5, 200, .8), (8, 540, 1.7), (12, 860, .9), (16, 170, 1), (20, 100, .9), (26, 540, 1.7)):   # Feuerwerk
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7.5), b, 0.13 * k, (x - 540) / 600, 0.7)

# Schlussakkord auf Schlag 26: E-Dur
add(kick(), 26, 0.85); add(clap(), 26, 0.4, 0, 0.6)
for m in (40, 52, 56, 59, 64, 68, 71, 76, 80):
    add(saege(m, 0.25, 5000, 7, 0.011, 0.004, 0.42), 26, 0.075, (m - 60) / 30, 0.6)
    add(klavier(m + 12, 0.6), 26, 0.11, (m - 60) / 30, 0.6)
leadton(88, 26, 0.7, 0.10)

# Sidechain: Bass und Flächen weichen der Bassdrum
q = (np.arange(n) / SR / S) % 1.0
mix += pump * (0.25 + 0.75 * np.clip(q / 0.38, 0, 1) ** 1.3)
t = zeit(1.1)
for c in range(2):
    ir = band(rausch(1.1), 250, 6500) * np.exp(-t * 6)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.55 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
schlaege = np.arange(n) / SR / S
mix *= np.interp(schlaege, [0, 5, 7.9, 8], [0.62, 0.62, 0.72, 1.0])   # Anfang leiser, der Drop knallt
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.35)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.2 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
