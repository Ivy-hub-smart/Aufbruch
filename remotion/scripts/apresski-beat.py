"""Après-Ski-Partybeat zum Video «2027» in Pink (eigene Komposition und Synthese, lizenzfrei).

python3 apresski-beat.py public/apresski-beat.wav

144 BPM, 6 Takte = 10 s. Schläge wie in index.html (S = 60/144):
  0–8    Aufbau: Klatschen, Helm/Brille/Ski mit je einem Treffer (1, 2, 3), Wirbel, Anlauf
  8      Drop: Bassdrum, Offbeat-Bass, Bläser-Melodie, «Hey!», Feuerwerk
  22     Schlusstreffer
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


def treffer(m, g=1.0):
    return sum(saege(x, 0.16, 5200, 5) for x in (m, m + 4, m + 7, m + 12)) * g


# ---------- Aufbau (Schlag 0–8), G-Dur ----------
for b in range(0, 8):
    add(kick(), b, 0.55 if b < 4 else 0.62)
    if b % 2:
        add(clap(), b, 0.30)
for b in np.arange(0.5, 8, 1):
    add(hat(0.07), b, 0.12, 0.3)
for b, m in ((1, 55), (2, 57), (3, 59)):          # Helm – Brille – Ski rasten ein
    add(treffer(m), b, 0.13)
    t = zeit(0.12)
    add(band(rausch(0.12), 1500, 7000) * np.exp(-t * 50), b, 0.35)
    t = zeit(0.22)
    add(band(rausch(0.22), 500, 3500) * (t / 0.22) ** 2, b - 0.53, 0.14)
for b in np.arange(4, 7.5, 0.5):                  # Wirbel wird dichter
    add(clap(), b, 0.10 + 0.05 * (b - 4), 0.2)
for b in np.arange(6, 7.75, 0.25):
    add(clap(), b, 0.10 + 0.08 * (b - 6), -0.2)
t = zeit(4 * S * 0.96)
x = t / t[-1]
add(band(rausch(len(t) / SR + 1e-9)[: len(t)], 1500, 9000) * x**2.2, 4, 0.16, 0, 0.3)
f = 220 * 2 ** (2 * x**1.4)
add(sum(np.sin(2 * np.pi * np.cumsum(f * v) / SR * k) / k for v in (0.995, 1, 1.006) for k in range(1, 8)) * x**1.5, 4, 0.035, 0, 0.3)
add(hey(), 7, 0.42)

# ---------- Drop (Schlag 8–22): G | D | Em C | G ----------
AKKORDE = [(8, 4, 43, (55, 59, 62)), (12, 4, 38, (54, 57, 62)), (16, 2, 40, (55, 59, 64)), (18, 2, 36, (55, 60, 64)), (20, 2, 38, (54, 57, 60))]
for st, d, bass, akk in AKKORDE:
    for k in range(d):
        b = st + k
        add(kick(), b, 0.72)
        if b % 2:
            add(clap(), b, 0.36)
        add(hat(0.09), b + 0.5, 0.17, 0.3)
        add(hat(0.03), b + 0.25, 0.06, -0.3); add(hat(0.03), b + 0.75, 0.07, -0.3)
        add(saege(bass, 0.42 * S, 900, 3, 0.003), b + 0.5, 0.42, 0, 0.02, pump)
        add(saege(bass - 12 if bass > 40 else bass, 0.40 * S, 300, 1, 0), b + 0.5, 0.30, 0, 0, pump)
        for m in akk:                             # Akkordeon-Quetsch auf dem Offbeat
            add(saege(m + 12, 0.32 * S, 3200, 3, 0.008), b + 0.5, 0.060, -0.35, 0.2, pump)
        for m in akk:
            add(saege(m, S, 2200, 5, 0.009, 0.02), b, 0.034, 0.3, 0.2, pump)

MELODIE = [  # (Schlag, Ton, Dauer), eigene Melodie
    (8, 74, .45), (8.5, 71, .45), (9, 67, .45), (9.5, 71, .45), (10, 74, .7), (10.75, 76, .22), (11, 74, .8),
    (12, 78, .45), (12.5, 74, .45), (13, 69, .45), (13.5, 74, .45), (14, 78, .7), (14.75, 79, .22), (15, 78, .8),
    (16, 79, .45), (16.5, 79, .45), (17, 76, .8), (18, 76, .45), (18.5, 79, .45), (19, 84, .8),
    (20, 81, .45), (20.5, 78, .45), (21, 74, .45), (21.5, 78, .45)]
for b, m, d in MELODIE:
    add(blaeser(m, d * S), b, 0.105, 0.12, 0.3)
    add(blaeser(m - (3 if m in (74, 79, 71) else 4) if b < 20 else m - 3 if m == 81 else m - 4, d * S), b, 0.035, -0.4, 0.3)
    add(saege(m + 12, d * S * 0.8, 6000, 3, 0.007), b, 0.030, -0.15, 0.3)
for b in (11.5, 15.5, 19.5):
    add(hey(), b, 0.46, 0, 0.3)

# Feuerwerk (Zeiten wie RAKETEN)
for b, x, k in ((8, 540, 1.6), (9.5, 900, .8), (10.5, 270, .8), (12, 190, .8), (13, 410, .8), (14, 660, .8), (15, 890, .8), (16, 540, 1.2), (17, 960, .9), (18.5, 930, .9), (20, 940, 1), (22, 540, 1.6)):
    t = zeit(1.0)
    add(band(rausch(1.0), 40, 700) * np.exp(-t * 7), b, 0.17 * k, (x - 540) / 600, 0.6)
    kn = np.where(rng.random(len(t)) > 0.998, rng.standard_normal(len(t)), 0)
    kn = np.convolve(kn, np.exp(-np.arange(160) / 25) * rng.standard_normal(160))[: len(t)]
    add(kn * np.exp(-(((t - 0.45) / 0.25) ** 2)), b, 0.05 * k, (x - 540) / 600, 0.4)
for b in (8, 16, 22):
    t = zeit(1.6)
    add(band(rausch(1.6), 4000, 12000) * np.exp(-t * 3), b, 0.16, 0.2, 0.3)

# Schluss auf Schlag 22
add(kick(), 22, 0.8)
for m in (43, 55, 59, 62, 67, 71, 74, 79):
    add(saege(m, 0.42, 4500, 5, 0.008, 0.005, 0.25), 22, 0.075, (m - 62) / 40, 0.5)
add(blaeser(79, 0.45), 22, 0.12, 0.1, 0.5); add(blaeser(74, 0.45), 22, 0.07, -0.3, 0.5)
add(hey(), 22, 0.5, 0, 0.5)

# Mit «vier» als zweitem Argument: vier Schneemänner fliegen herein (Landung auf 15, 16, 17, 18)
if sys.argv[2:] == ["vier"]:
    for b, seite, gross in ((15, -1, 1), (16, 1, 1), (17, -1, 0), (18, 1, 0)):
        t = zeit(0.8)                             # Fahrtwind, von der Seite zur Mitte
        r = band(rausch(0.8), 600 if gross else 1200, 5500) * (t / 0.8) ** 1.6
        for j in range(6):
            i0, i1 = j * len(t) // 6, (j + 1) * len(t) // 6
            add(r[i0:i1], b - 0.8 / S + i0 / SR / S, 0.26, seite * (0.95 - 0.1 * j), 0.1)
        t = zeit(0.35)                            # Landung im Schnee
        add(band(rausch(0.35), 300, 4500) * np.exp(-t * 14), b, 0.34, seite * 0.4, 0.2)
        s = hey()                                 # Kinder rufen höher
        add(s if gross else np.interp(np.arange(0, len(s), 1.45), np.arange(len(s)), s), b, 0.48, seite * 0.4, 0.3)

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
