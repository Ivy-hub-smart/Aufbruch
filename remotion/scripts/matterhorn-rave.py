"""Happy Hardcore im Stil der 90er zum Matterhorn-Video (eigene Komposition, lizenzfrei).

python3 matterhorn-rave.py public/matterhorn-rave.wav

168 BPM, 7 Takte = 28 Schläge = 10 s, E-Dur. Schläge wie in index.html:
  0–8    Klavier allein mit Fläche, Wirbel und Anlauf
  8–26   Drop: harte Bassdrum, Klavierstiche, Leadsynth, HAPPY (8) NEW (10) YEAR (12)
  26     Schlussakkord
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 168
n = int(SR * DUR)
rng = np.random.default_rng(168)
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


def hart():  # übersteuerte Hardcore-Bassdrum
    t = zeit(0.30)
    s = np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 7)
    return (np.tanh(4.5 * s) * 0.8 + 0.4 * band(rausch(0.30), 1800, 6000) * np.exp(-t * 200)) * np.exp(-t * 5.5)


def lead(m, d):  # heller Rave-Synth
    return saege(m, d, 6000, 7, 0.011, 0.004, 0.07) + 0.5 * saege(m + 12, d, 7000, 5, 0.009, 0.004, 0.07)


# Akkorde: (Schlag, Ende, Bass, Griff)
TEIL = [(0, 4, 40, (56, 59, 64, 68)), (4, 6, 45, (57, 61, 64, 69)), (6, 8, 47, (54, 59, 63, 66)),
        (8, 12, 40, (56, 59, 64, 68)), (12, 14, 47, (54, 59, 63, 66)), (14, 16, 44, (56, 59, 63, 68)),
        (16, 20, 45, (57, 61, 64, 69)), (20, 24, 49, (56, 61, 64, 68)), (24, 26, 47, (54, 59, 63, 66))]
for a, e, bass, akk in TEIL:
    drop = a >= 8
    stiche = [q for q in np.arange(a, e, 0.5) if q % 4 in (0, .5, 1.5, 2, 3, 3.5)] if not drop else np.arange(a + 0.5, e, 1)
    for q in stiche:
        for m in akk:
            add(klavier(m + 12, 0.42 * S), q, 0.15 if drop else 0.17, (m - 62) / 14, 0.35)
            add(klavier(m, 0.42 * S), q, 0.10, (m - 62) / 14, 0.35)
    if not drop:
        add(klavier(bass, 1.2 * S), a, 0.30, -0.2, 0.3); add(klavier(bass, 0.8 * S), a + 1.5, 0.22, -0.2, 0.3)
    for m in akk:
        add(saege(m, (e - a) * S * 0.98, 1500 if not drop else 2300, 5, 0.01, 0.03, 0.06), a, 0.045 if not drop else 0.04, 0, 0.35, pump)
    if drop:
        for b in range(a, e):
            add(hart(), b, 0.62)
            add(hat(0.10), b + 0.5, 0.20, 0.3)
            for q in (0.25, 0.75):
                add(hat(0.03), b + q, 0.08, -0.3)
            if b % 2:
                add(clap(), b, 0.34, 0, 0.25)
            t = zeit(0.42 * S)
            add(np.tanh(2 * sum(np.sin(2 * np.pi * hz(bass - 12) * k * t) / k for k in range(1, 7))) * np.clip((t[-1] - t) / 0.02, 0, 1) * np.minimum(1, t / 0.004), b + 0.5, 0.26, 0, 0.02)
        for q in (1.75, 3.25, 3.75):                  # Breakbeat-Tupfer
            if a + q < e:
                add(clap(), a + q, 0.13, -0.3, 0.2)

# Eigene Melodie: zuerst Klavier, im Drop Leadsynth
for b, m, d in ((0, 83, .9), (1, 80, .4), (1.5, 78, .9), (2.5, 76, .4), (3, 80, .9), (4, 81, .9), (5, 85, .4), (5.5, 83, .4), (6, 78, .9), (7, 87, .9)):
    add(klavier(m, d * S + 0.15), b, 0.40, 0.1, 0.55); add(klavier(m + 12, d * S), b, 0.14, 0.2, 0.55)
for b, m, d in ((8, 80, .7), (8.75, 83, .7), (9.5, 88, .9), (10.5, 87, .4), (11, 83, .9), (12, 85, .7), (12.75, 83, .7), (13.5, 78, .4), (14, 80, .7), (14.75, 83, .7), (15.5, 87, .4),
                (16, 88, .7), (16.75, 85, .7), (17.5, 81, .9), (18.5, 83, .4), (19, 85, .9), (20, 88, .7), (20.75, 87, .7), (21.5, 85, .4), (22, 83, .9), (23, 80, .9),
                (24, 83, .45), (24.5, 85, .45), (25, 87, .45), (25.5, 90, .45)):
    for v, g, pan in ((0, 0.080, 0.05), (0.75, 0.020, -0.6), (1.5, 0.011, 0.6)):
        add(lead(m, d * S), b + v, g, pan, 0.3)

# Wirbel und Anlauf in den Drop
for q in np.concatenate([np.arange(4, 6, 0.5), np.arange(6, 7, 0.25), np.arange(7, 8, 0.125)]):
    add(clap(), q, 0.07 + 0.055 * (q - 4), 0.15, 0.25)
t = zeit(5 * S * 0.98)
x = t / t[-1]
add(band(rng.standard_normal(len(t)), 1500, 10000) * x**2.4, 3, 0.17, 0, 0.3)
f = 165 * 2 ** (2.3 * x**1.5)
add(sum(np.sin(2 * np.pi * np.cumsum(f * v) / SR * k) / k for v in (0.995, 1.006) for k in range(1, 8)) * x**1.8, 3, 0.045, 0, 0.3)
for q in (24.5, 25, 25.25, 25.5, 25.75):
    add(clap(), q, 0.26, 0.1, 0.25)

for b, g in ((7.5, .40), (11.5, .32), (15.5, .36), (19.5, .32), (23.5, .36), (26, .45)):
    add(hey(), b, g, 0, 0.35)
for b in (8, 16, 24, 26):
    t = zeit(1.6)
    add(band(rausch(1.6), 4000, 12000) * np.exp(-t * 3), b, 0.18, 0.25, 0.3)
for b, x, k in ((0.25, 800, 1), (2, 250, .9), (4, 850, .9), (5.5, 200, .8), (8, 540, 1.8), (12, 860, .9), (16, 170, 1), (20, 100, .9), (26, 540, 1.8)):   # Feuerwerk
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7.5), b, 0.15 * k, (x - 540) / 600, 0.7)

# Schlussakkord auf Schlag 26
add(hart(), 26, 0.75); add(clap(), 26, 0.4, 0, 0.5)
for m in (40, 47, 52, 56, 59, 64, 68, 71, 76):
    add(saege(m, 0.25, 4500, 5, 0.008, 0.004, 0.4), 26, 0.07, (m - 58) / 40, 0.5)
    add(klavier(m + 12, 0.6), 26, 0.12, (m - 58) / 40, 0.5)
add(lead(88, 0.25), 26, 0.08, 0, 0.5)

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
mix *= np.interp(schlaege, [0, 5, 7.9, 8], [0.42, 0.46, 0.62, 1.0])   # Anfang leiser, der Drop knallt
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.7)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.2 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
