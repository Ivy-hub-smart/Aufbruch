"""Eurodance im Stil der 90er zum lila-goldenen Neujahrsvideo (eigene Komposition, lizenzfrei).

python3 lila-dance.py public/lila-dance.wav

144 BPM, 6 Takte = 10 s, a-Moll nach C-Dur. Ein Takt pro Bild in index.html:
  1 Glücklich  2 Friedlich  3 Erfolgreich  4 Gesund (Break und Anlauf)
  5 Sonnenaufgang, voller Refrain  6 die Sonne ist die Null, Schlussakkord auf Schlag 22
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 144
n = int(SR * DUR)
rng = np.random.default_rng(144)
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


def orgelbass(m, d):
    t = zeit(d + 0.03)
    s = sum(a * np.sin(2 * np.pi * hz(m) * k * t) for k, a in ((1, 1), (2, .7), (3, .35), (4, .25), (6, .12)))
    return np.tanh(1.6 * s) * np.exp(-t * 4) * np.minimum(1, t / 0.003) * np.clip((d + 0.03 - t) / 0.03, 0, 1)


def synth(m, d):  # Leadsynth mit Oktave und leichtem Echo
    return saege(m, d, 5200, 7, 0.009, 0.004, 0.06) + 0.5 * saege(m + 12, d, 6500, 5, 0.008, 0.004, 0.06)


# Akkorde je Takt: Am | F | C | G-Break | F G | C
TAKTE = [(0, 45, (57, 60, 64, 69)), (4, 41, (57, 60, 65, 69)), (8, 48, (55, 60, 64, 67)), (12, 43, (55, 59, 62, 67)), (16, 41, (57, 60, 65, 69)), (18, 43, (55, 59, 62, 67)), (20, 48, (55, 60, 64, 72))]
STICH = (0, .75, 1.5, 2.5, 3.25)                   # synkopierte Klavierstiche
for i, (st, bass, akk) in enumerate(TAKTE):
    ende = TAKTE[i + 1][0] if i + 1 < len(TAKTE) else 22
    brk = st == 12
    for k in range(ende - st):
        b = st + k
        if not brk or k < 2:
            add(kick(), b, 0.72)
        if b % 2 and not brk:
            add(clap(), b, 0.36)
        add(hat(0.10), b + 0.5, 0.18, 0.3)
        for q in (0.25, 0.75):
            add(hat(0.03), b + q, 0.07, -0.3)
        if not brk:
            for q, g in ((0.5, 1), (0.75, 0.7)):
                add(orgelbass(bass - 12 if bass > 44 else bass, 0.22 * S), b + q, 0.30 * g, 0, 0.02, pump)
                add(orgelbass(bass, 0.2 * S), b + q, 0.16 * g, 0, 0.02, pump)
    for q in STICH:
        if st + q < ende:
            for m in akk:
                add(klavier(m + 12, 0.45 * S), st + q, 0.10, (m - 63) / 16, 0.3)
                add(klavier(m, 0.45 * S), st + q, 0.07, (m - 63) / 16, 0.3)
    for m in akk:                                   # Fläche
        add(saege(m, (ende - st) * S * 0.98, 1800, 5, 0.01, 0.03, 0.08), st, 0.040, 0.0, 0.3, pump)

# Eigene Hookline auf dem Leadsynth
HOOK = [(0, 76, .4), (.5, 76, .4), (1, 72, .4), (1.75, 74, .4), (2.5, 76, .4), (3, 81, .8),
        (4, 77, .4), (4.5, 77, .4), (5, 72, .4), (5.75, 74, .4), (6.5, 72, .4), (7, 69, .8),
        (8, 76, .4), (8.5, 79, .4), (9, 76, .4), (9.75, 79, .4), (10.5, 81, .4), (11, 84, .8),
        (16, 81, .4), (16.5, 81, .4), (17, 84, .8), (18, 83, .4), (18.5, 83, .4), (19, 86, .8),
        (20, 88, .4), (20.5, 86, .4), (21, 84, .4), (21.5, 79, .4)]
for b, m, d in HOOK:
    for v, g, pan in ((0, 0.080, 0.05), (0.75, 0.022, -0.6), (1.5, 0.012, 0.6)):
        add(synth(m, d * S), b + v, g, pan, 0.25)

# Break (Seerosen): gebrochener Akkord wie Glöckchen, Wirbel und Anlauf
for i, m in enumerate((67, 71, 74, 79, 83, 86, 91, 95)):
    t = zeit(1.0)
    add((np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 5) + 0.3 * np.sin(2 * np.pi * hz(m) * 3 * t) * np.exp(-t * 9)) * np.minimum(1, t / 0.002), 12 + i * 0.25, 0.10, -0.6 + i * 0.17, 0.7)
for i, b in enumerate(np.arange(14, 16, 0.25)):
    add(clap(), b, 0.12 + 0.04 * i, 0.2 * (-1) ** i)
t = zeit(4 * S * 0.97)
x = t / t[-1]
add(band(rng.standard_normal(len(t)), 1500, 10000) * x**2.2, 12, 0.17, 0, 0.3)
f = 196 * 2 ** (2 * x**1.4)
add(sum(np.sin(2 * np.pi * np.cumsum(f * v) / SR * k) / k for v in (0.995, 1.006) for k in range(1, 8)) * x**1.6, 12, 0.045, 0, 0.3)

for b, g in ((3.5, .34), (7.5, .34), (11.5, .36), (15.5, .46), (19.5, .36)):
    add(hey(), b, g, 0, 0.3)
for b in (0, 8, 16, 22):
    t = zeit(1.7)
    add(band(rausch(1.7), 4000, 12000) * np.exp(-t * 3), b, 0.17, 0.25, 0.3)
for t0, x, k in ((2.62, 540, 1.25), (3.3, 880, 1), (4.05, 800, .8), (4.62, 640, 1.3), (5.2, 330, .95)):   # Feuerwerk
    t = zeit(0.8)
    add(band(rausch(0.8), 45, 700) * np.exp(-t * 8), max(0, (t0 - 2.74) / 1.55) / S, 0.13 * k, (x - 540) / 600, 0.6)

# Schlussakkord auf Schlag 22
add(kick(), 22, 0.8); add(clap(), 22, 0.4, 0, 0.5)
for m in (36, 48, 55, 60, 64, 67, 72, 76):
    add(saege(m, 0.35, 4200, 5, 0.008, 0.004, 0.45), 22, 0.075, (m - 58) / 40, 0.5)
    add(klavier(m + 12, 0.7), 22, 0.11, (m - 58) / 40, 0.5)
add(synth(84, 0.35), 22, 0.09, 0, 0.5)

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
