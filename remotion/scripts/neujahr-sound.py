"""Klang zum Neujahrsvideo 2027 (eigene Synthese, lizenzfrei).

python3 neujahr-sound.py public/neujahr-sound.wav

0.5–2 s      vier leise Schläge zählen auf Mitternacht zu
2.5 s        Mitternacht: Kirchenglocken, D-Dur geht auf
2.6–5.5 s    Feuerwerk (Zeiten wie RAKETEN in index.html)
5.9–9 s      Klavier und Fläche, ganz ruhig (Laternen)
9.2–11.4 s   Glöckchen steigen Ton für Ton (Lichterweg), 11.4 s Gipfel
11.7–14.3 s  Klavier, je ein Glöckchen pro Seerose («Gesund»)
14.5–16.5 s  Anschwellen, dann voller Schlussakkord: die Sonne ist da
"""
import sys
import wave

import numpy as np

SR = 44100
DUR = 20.5
n = int(SR * DUR)
rng = np.random.default_rng(2027)
trocken = np.zeros((2, n))
hall = np.zeros((2, n))


def add(sig, start, gain=1.0, pan=0.0, raum=0.3):
    i = int(start * SR)
    sig = sig[: max(0, n - i)] * gain
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * sig
    trocken[:, i : i + len(sig)] += lr
    hall[:, i : i + len(sig)] += lr * raum


def band(sig, lo, hi):
    """Weicher Bandpass über die FFT."""
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    g = 1 / (1 + (f / hi) ** 4) * (1 - 1 / (1 + (f / max(lo, 1)) ** 4))
    return np.fft.irfft(np.fft.rfft(sig) * g, len(sig))


def zeit(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def klavier(m, d=3.2):
    t, f = zeit(d), hz(m)
    s = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.0004 * k * k) * t) * np.exp(-t * (0.9 + 0.55 * k)) / k**1.5 for k in range(1, 9))
    return s * np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.1)


def gloeckchen(m, d=2.0):
    t, f = zeit(d), hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + 0.35 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t * 6)) * np.minimum(1, t / 0.002)


def glocke(f, d=6.0):
    t = zeit(d)
    teile = [(0.5, 0.7, 0.45), (1, 0.8, 0.7), (1.19, 0.6, 0.9), (1.5, 0.35, 1.2), (2, 0.8, 1.3), (2.52, 0.25, 2.2), (3.01, 0.25, 2.6), (4.1, 0.15, 3.8)]
    s = sum(a * np.sin(2 * np.pi * f * v * t + i) * np.exp(-t * k) for i, (v, a, k) in enumerate(teile))
    return s * np.minimum(1, t / 0.003) * np.minimum(1, (d - t) / 0.3)


def flaeche(toene, d, an, ab):
    t = zeit(d)
    s = np.zeros_like(t)
    for m in toene:
        for c in (-0.06, 0.0, 0.07):
            f, p = hz(m + c), rng.random() * 6.28
            s += sum(np.sin(2 * np.pi * f * k * t + p * k) / k**2.1 for k in (1, 2, 3, 4))
    return s / len(toene) * np.clip(t / an, 0, 1) ** 1.5 * np.clip((d - t) / ab, 0, 1)


# Nachtluft über dem See, leiser werdend zum Morgen
luft = band(rng.standard_normal(n), 120, 650)
add(luft * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR)), 0, 0.028, 0, 0)

# Warten auf Mitternacht
add(flaeche([38, 50, 57], 3.4, 0.8, 0.9), 0, 0.10)
for i, s in enumerate((0.5, 1.0, 1.5, 2.0)):
    add(klavier(62 if i < 3 else 64, 1.4), s, 0.10 + 0.02 * i)
    add(klavier(50, 1.4), s, 0.07)

# Glocken
for i in range(5):
    add(glocke(146.8), 2.5 + i * 1.5, 0.19 * 0.80**i, -0.35, 0.6)
for i in range(4):
    add(glocke(220.0), 3.1 + i * 1.28, 0.11 * 0.78**i, 0.35, 0.6)

# Feuerwerk: Pfeifen, Knall, Knistern
for t0, x, k in [(2.62, 540, 1.25), (3.0, 220, 0.9), (3.3, 880, 1.0), (3.72, 420, 1.05), (4.05, 800, 0.8), (4.3, 180, 1.0), (4.62, 640, 1.3), (4.95, 930, 0.85), (5.2, 330, 0.95)]:
    pan = (x - 540) / 540 * 0.8
    t = zeit(0.55)
    if t0 > 2.7:
        f = 900 + 1500 * (t / 0.55) ** 0.7
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.55) ** 2, t0 - 0.6, 0.010, pan)
    t = zeit(1.3)
    knall = band(rng.standard_normal(len(t)), 30, 420) * np.exp(-t * 7) * 1.7 + np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 16)))) * np.exp(-t * 6)
    add(knall, t0 + 0.04, 0.21 * k, pan, 0.8)
    t = zeit(1.4)
    kn = np.where(rng.random(len(t)) > 0.9984, rng.standard_normal(len(t)), 0)
    kn = np.convolve(kn, np.exp(-np.arange(200) / 32) * rng.standard_normal(200))[: len(t)]
    add(kn * np.exp(-((t - 0.6) / 0.35) ** 2), t0 + 0.1, 0.05 * k, pan, 0.5)

# Harmonie
for toene, s, d, g in [
    ([38, 50, 57, 62, 66], 2.5, 3.9, 0.20), ([43, 50, 59, 62, 69], 5.9, 2.0, 0.17), ([42, 50, 57, 62, 66], 7.5, 2.1, 0.17),
    ([47, 54, 59, 62, 66], 9.1, 1.6, 0.18), ([43, 55, 59, 62, 67], 10.3, 1.9, 0.20), ([47, 54, 59, 62, 66], 11.75, 1.3, 0.17), ([40, 52, 59, 64, 67], 13.0, 1.4, 0.18),
    ([45, 52, 57, 61, 64, 69], 14.3, 2.5, 0.25),
    ([38, 50, 57, 62, 66, 69, 74], 16.45, 4.05, 0.30)]:
    add(flaeche(toene, d + 0.5, 0.5 if s < 14 else (1.9 if s < 16 else 0.12), 0.8 if s < 16 else 2.8), s, g)

# Klavier
for s, m, g in [
    (2.9, 66, .15), (3.4, 69, .16), (3.9, 74, .18), (4.6, 73, .14), (5.1, 69, .13),
    (5.9, 43, .14), (6.1, 71, .16), (6.7, 74, .15), (7.2, 69, .14), (7.5, 42, .13), (7.9, 66, .15), (8.5, 69, .13), (8.8, 64, .12),
    (9.1, 47, .15), (10.3, 43, .15), (11.4, 78, .17), (11.4, 74, .13), (14.40, 45, .16), (15.10, 57, .10), (15.70, 64, .12), (16.10, 73, .14),
    (16.50, 38, .24), (16.50, 50, .18), (16.52, 66, .16), (16.54, 69, .16), (16.56, 74, .20), (17.30, 78, .14), (17.90, 81, .11), (18.50, 86, .08),
    (11.8, 47, .13), (12.1, 66, .14), (12.6, 71, .14), (13.05, 40, .14), (13.1, 67, .13), (13.6, 71, .13), (14.0, 74, .12), (17.6, 74, .12)]:
    add(klavier(m), s, g, (m - 62) / 60, 0.5)

# Lichterweg: Glöckchen steigen mit dem Licht den Berg hoch
for i, m in enumerate([62, 66, 69, 71, 74, 76, 78, 81, 83, 86]):
    add(gloeckchen(m + 12), 9.25 + i * 0.235, 0.055, -0.3 + 0.07 * i, 0.7)
for t0, m in zip((12.0, 12.25, 12.45, 12.65, 12.9, 13.15), (78, 83, 86, 90, 88, 95)):
    add(gloeckchen(m), t0 + 0.1, 0.045, 0, 0.8)
add(glocke(293.7, 5), 16.5, 0.12, 0.2, 0.7)

# Aufhellendes Rauschen in den Sonnenaufgang
t = zeit(2.6)
add(band(rng.standard_normal(len(t)), 1800, 7000) * np.where(t < 2.0, (t / 2.0) ** 3, np.exp(-(t - 2.0) * 7)), 14.5, 0.035, 0, 0.6)

# Hall: exponentiell ausklingendes Rauschen, stereo
t = zeit(2.8)
for c in range(2):
    ir = band(rng.standard_normal(len(t)), 150, 4200) * np.exp(-t * 2.3)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    trocken[c] += 0.75 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]

aus = np.tanh(trocken / np.abs(trocken).max() * 1.5)
aus *= 0.89 / np.abs(aus).max()
aus *= np.clip(np.arange(n) / (0.05 * SR), 0, 1) * np.clip((n - np.arange(n)) / (0.7 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
