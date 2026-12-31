"""Hardrock zum Matterhorn-Video (eigene Komposition und Synthese, lizenzfrei).

python3 matterhorn-rock.py public/matterhorn-rock.wav

168 BPM, 7 Takte = 28 Schläge = 10 s, A-Dur-Blues. Schläge wie in index.html:
  0–8    Donner, eine Gitarre allein, Gruppenrufe, Trommelwirbel
  8–26   ganze Band: Akkord-Riff mit Lücken, gerader Beat, ab 16 Leadgitarre
  26     Schlussakkord
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 168
n = int(SR * DUR)
rng = np.random.default_rng(1168)
mix, hall = np.zeros((2, n)), np.zeros((2, n))
git = {-1: np.zeros(n), 1: np.zeros(n)}          # Gitarrenspuren vor dem Verstärker
lead = np.zeros(n)


def add(sig, schlag, gain=1.0, pan=0.0, raum=0.12):
    i = max(0, int(schlag * S * SR))
    sig = sig[: max(0, n - i)] * gain
    lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])[:, None] * sig
    mix[:, i : i + len(sig)] += lr
    hall[:, i : i + len(sig)] += lr * raum


def spur(ziel, sig, schlag, gain=1.0):
    i = max(0, int(schlag * S * SR))
    sig = sig[: max(0, n - i)]
    ziel[i : i + len(sig)] += sig * gain


def zeit(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def band(x, lo, hi, o=4):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hi) ** o) * (1 - 1 / (1 + (f / lo) ** o)), len(x))


def rausch(d):
    return rng.standard_normal(int(d * SR))


# ---------- Gitarren ----------
def saite(m, d, stumm=False, vib=0.0, zieh=0.0):
    t = zeit(d)
    f = hz(m) * 2 ** ((-zieh * np.exp(-t * 16) + vib * np.sin(2 * np.pi * 5.8 * t) * np.clip(t / 0.25 - 0.4, 0, 1)) / 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.zeros_like(t)
    for k in range(1, 26):
        if hz(m) * k > 7000:
            break
        s += np.sin(np.pi * k * 0.14) / k * np.sin(ph * k + rng.random() * 0.5) * np.exp(-t * ((16 + 5 * k) if stumm else (0.5 + 0.13 * k)))
    s += band(rausch(d)[: len(t)], 1200, 5000) * np.exp(-t * 220) * 0.12
    return s * np.minimum(1, t / 0.002) * np.clip((d - t) / 0.012, 0, 1)


def power(m, b, d, stumm=False, g=1.0):          # Powerchord: Grundton, Quinte, Oktave, doppelt gespielt
    for seite in (-1, 1):
        v = 0.05 * seite + rng.normal(0, 0.015)
        w = b + abs(rng.normal(0, 0.006))
        for q, a in ((0, 1), (7, 0.8), (12, 0.6)):
            spur(git[seite], saite(m + q + v, d * S, stumm), w, a * g)


def verstaerker(x, drive, hi=4300):              # Vorfilter, Röhrenverzerrung, Lautsprecherbox
    x = band(x, 110, 6500)
    x = x / (np.percentile(np.abs(x), 99.5) + 1e-9)
    y = np.tanh(drive * x + 0.18) - np.tanh(0.18)
    y = np.tanh(1.6 * band(y, 90, 7000))
    y = band(y, 95, hi, 6)
    return y + 0.45 * band(y, 1700, 3400) - 0.25 * band(y, 350, 650)


# ---------- Schlagzeug ----------
def kick():
    t = zeit(0.28)
    return np.sin(2 * np.pi * (50 * t + 6 * (1 - np.exp(-t * 38)))) * np.exp(-t * 11) + 0.5 * band(rausch(0.28), 2000, 6000) * np.exp(-t * 170)


def snare():
    t = zeit(0.3)
    return 0.8 * np.sin(2 * np.pi * (185 * t + 1.6 * (1 - np.exp(-t * 60)))) * np.exp(-t * 20) + 0.75 * band(rausch(0.3), 900, 9000) * np.exp(-t * 17)


def tom(f):
    t = zeit(0.38)
    return np.sin(2 * np.pi * (f * t + 2.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9) + 0.25 * band(rausch(0.38), 300, 3000) * np.exp(-t * 45)


def hat(offen=False):
    d = 0.24 if offen else 0.06
    t = zeit(d)
    return band(rausch(d), 6500, 14000) * np.exp(-t * (11 if offen else 65))


def crash(d=1.8):
    t = zeit(d)
    return band(rausch(d), 3200, 13000) * (np.exp(-t * 2.6) + 0.6 * np.exp(-t * 14))


def clap():
    t = zeit(0.2)
    h = sum(np.where(t >= x, np.exp(-np.clip(t - x, 0, None) * k), 0) * g for x, k, g in ((0, 180, .6), (0.011, 180, .7), (0.022, 26, 1)))
    return band(rausch(0.2), 850, 6500) * h


def hey():
    t = zeit(0.34)
    s, x = np.zeros_like(t), np.clip(t / 0.22, 0, 1)
    f1, f2 = 560 - 190 * x, 1750 + 400 * x
    for _ in range(10):
        f0 = rng.choice([123, 165, 208, 247]) * rng.uniform(0.94, 1.06) * (1 + 0.10 * np.exp(-t * 14) - 0.18 * t / 0.34)
        ph = 2 * np.pi * np.cumsum(f0) / SR + rng.random() * 6
        for k in range(1, 26):
            s += np.sin(ph * k) / k**0.6 * (np.exp(-((f0 * k - f1) / 130) ** 2) + 0.55 * np.exp(-((f0 * k - f2) / 210) ** 2) + 0.2 * np.exp(-((f0 * k - 2700) / 300) ** 2))
    s += band(rausch(0.34), 900, 4000)[: len(t)] * np.exp(-t * 45) * 1.2
    return s / 10 * np.minimum(1, t / 0.015) * np.exp(-np.clip(t - 0.13, 0, None) * 13)


# ---------- Riff: (Schlag, Ton, Dauer, abgedämpft) ----------
A, C, Dd, E, G = 45, 48, 50, 40, 43
T1 = [(0, A, .9, 0), (1.5, A, .4, 0), (2, Dd, .9, 0), (3, A, .42, 0), (3.5, G, .45, 0)]
T2 = [(0, A, .9, 0), (1.5, C, .4, 0), (2, Dd, .9, 0), (3, C, .42, 0), (3.5, G, .45, 0)]
T3 = [(0, Dd, 1.3, 0), (1.5, Dd, .4, 0), (2, E, 1.4, 0), (3.5, G, .45, 0)]
RIFF = [(8 + b, m, d, s) for b, m, d, s in T1] + [(12 + b, m, d, s) for b, m, d, s in T2]
RIFF += [(16 + b, m, d, s) for b, m, d, s in T1] + [(20 + b, m, d, s) for b, m, d, s in T3]
RIFF += [(24, E, .45, 0), (24.5, E, .45, 0), (25, G, .45, 0), (25.5, G, .4, 0)]
for b, m, d, s in RIFF:
    power(m, b, d, bool(s))
power(A, 26, 2.0, False, 1.15)

# Einleitung: linke Gitarre allein, Takt 2 beide
for b, m, d, s in T1:
    for q, a in ((0, 1), (7, .8), (12, .6)):
        spur(git[-1], saite(m + q, d * S, bool(s)), b, a)
for b in np.arange(4, 7, 0.5):
    power(A, b, 0.4, True, 0.95)
power(C, 7, .42); power(Dd, 7.5, .42)

# Leadgitarre, eigene Blues-Melodie
for b, m, d, z in ((16, 69, .9, 2), (17, 72, .45, 0), (17.5, 74, .45, 0), (18, 76, 1.4, 1), (19.5, 74, .45, 0), (20, 78, .9, 2), (21, 76, .45, 0), (21.5, 74, .45, 0),
                   (22, 76, .9, 1), (23, 79, .9, 2), (24, 81, .45, 0), (24.5, 83, .45, 0), (25, 86, .9, 2), (26, 88, 1.9, 2)):
    spur(lead, saite(m, d * S, False, 0.35, z), b)

for seite in (-1, 1):   # knackig statt matschig: weniger Verzerrung als bei Metal
    add(verstaerker(git[seite], 5.5, 4900 + 250 * seite), 0, 0.36, 0.85 * seite, 0.12)
add(verstaerker(lead, 6, 5400), 0, 0.20, 0.08, 0.4)

# Bass: gerade Achtel auf dem Grundton des Riffs
grund = lambda b: [m for q, m, _, _ in RIFF if q <= b + 1e-6][-1]
for b, m, d in [(b, grund(b), .45) for b in np.arange(8, 26, 0.5)] + [(26, A, 1.8)]:
    t = zeit(d * S + 0.03)
    s = sum(np.sin(2 * np.pi * hz(m - 12) * k * t) / k * np.exp(-t * (0.5 + 0.5 * k)) for k in range(1, 12)) * np.minimum(1, t / 0.004) * np.clip((t[-1] - t) / 0.03, 0, 1)
    add(np.tanh(2 * s), b, 0.24, 0, 0.02)

# Schlagzeug: gerader Rockbeat
for b in range(8, 26):
    if b % 2 == 0:
        add(kick(), b, 0.66, 0, 0.03)
        if b % 4 == 2:
            add(kick(), b + 0.5, 0.50, 0, 0.03)
    else:
        add(snare(), b, 0.58, 0.05, 0.35)
    add(hat(True), b, 0.13, 0.4); add(hat(), b + 0.5, 0.15, 0.4)
for b in range(0, 8):
    add(hat(), b, 0.16, 0.4)
    if b >= 4:
        add(kick(), b, 0.55, 0, 0.03)
for i, q in enumerate(np.arange(6, 8, 0.25)):
    add(snare() if i < 4 else tom((165, 140, 115, 90)[i - 4]), q, 0.24 + 0.04 * i, (i - 4) / 8, 0.25)
for q in (25, 25.25, 25.5, 25.75):
    add(snare(), q, 0.36, 0.05, 0.3)
for b, g in ((8, .26), (12, .15), (16, .22), (20, .15), (24, .18), (26, .30)):
    add(crash(), b, g, -0.35 if b % 8 else 0.35, 0.2)
add(kick(), 26, 0.8); add(snare(), 26, 0.55, 0, 0.5)

for b, g in ((3, .50), (5, .46), (7, .55), (11, .40), (15, .42), (19, .36), (23, .42), (26, .5)):   # Gruppenrufe
    add(hey(), b, g, 0, 0.4)

# Donner am Anfang und beim Einsatz
for b, g, d in ((0, .55, 2.6), (8, .30, 1.8)):
    t = zeit(d)
    roll = 0.6 + 0.4 * np.interp(t, np.linspace(0, d, 24), rng.random(24))
    add(band(rausch(d)[: len(t)], 30, 260) * np.exp(-t * 1.6) * roll * np.minimum(1, t / 0.01), b, g, -0.1, 0.5)
    add(band(rausch(d)[: len(t)], 500, 5000) * np.exp(-t * 16), b, g * 0.35, 0.1, 0.5)
for b, x, k in ((2, 250, .9), (4, 850, .9), (12, 860, .9), (16, 170, 1), (20, 100, .9), (26, 540, 1.6)):   # Feuerwerk
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7.5), b, 0.13 * k, (x - 540) / 600, 0.7)

t = zeit(1.2)
for c in range(2):
    ir = band(rausch(1.2), 250, 6000) * np.exp(-t * 5.5)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.55 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
mix *= np.interp(np.arange(n) / SR / S, [0, 7.9, 8], [1.25, 1.0, 1.0])   # Anfang etwas angehoben
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * 1.2)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.2 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
