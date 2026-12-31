"""Wilder Hip-Hop-Beat im New Yorker Stil um 2000 zum Matterhorn-Video (eigene Komposition, lizenzfrei).

python3 matterhorn-hiphop.py public/matterhorn-hiphop.wav

84 BPM mit Percussion im Doppeltempo, 14 Schläge = 10 s, d-Moll/phrygisch. Schlag hier = 2 Schläge in index.html:
  0–4    Trommeln allein, Gruppenrufe, Sirene und Wirbel
  4–12   Beat: stotternder Bass, Bläserstösse, Trommeln; HAPPY 4, NEW 5, YEAR 6
  8      zweite Hälfte dichter, mit Zupfmotiv; 2027 auf 11, Roger auf 12 (Stopp und Antwort)
  13     Schlussschlag
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 84
n = int(SR * DUR)
rng = np.random.default_rng(84)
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


def bass808(m, d, von=None):  # tiefer Sinus mit Obertönen, damit ihn auch das Handy zeigt
    t = zeit(d)
    f = hz(m) * (1 + 1.2 * np.exp(-t * 55))
    if von:
        f = f * 2 ** ((von - m) / 12 * np.exp(-t * 22))
    s = np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3))
    return s * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.04, 0, 1)


def dumpf():  # trockene Hip-Hop-Bassdrum
    t = zeit(0.24)
    return np.tanh(2 * np.sin(2 * np.pi * (56 * t + 5 * (1 - np.exp(-t * 45)))) * np.exp(-t * 13)) + 0.35 * band(rausch(0.24), 1500, 5000) * np.exp(-t * 200)


def snare():
    t = zeit(0.26)
    return 0.7 * np.sin(2 * np.pi * (195 * t + 1.2 * (1 - np.exp(-t * 70)))) * np.exp(-t * 24) + 0.9 * band(rausch(0.26), 1100, 8500) * np.exp(-t * 20)


def streicher(m, d):  # kurz gestrichenes Ensemble
    t = zeit(d + 0.10)
    s = sum(saege(m, d, h, 7, 0.007, 0.02, 0.10)[: len(t)] for h in (1500, 3200)) / 2
    return band(s, 90, 5000)


def trommel(f, d=0.34, fell=1.0):  # Handtrommel
    t = zeit(d)
    return np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 11) + fell * 0.35 * band(rausch(d), 500, 4500) * np.exp(-t * 90)


def holz(f):  # Holzblock
    t = zeit(0.08)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 60)


def rassel(d=0.07):
    t = zeit(d)
    return band(rausch(d), 5000, 12000) * np.sin(np.pi * t / d) ** 2


def stoss(m, d):  # Bläserstoss mit Anriss von unten
    t = zeit(d + 0.05)
    f = hz(m) * 2 ** (-1.6 / 12 * np.exp(-t * 38))
    ph = 2 * np.pi * np.cumsum(f) / SR
    hell = 0.35 + 0.65 * np.exp(-t * 7)
    s = sum(np.sin(ph * k) / k**0.75 * hell ** (k / 3) for k in range(1, 15))
    return np.tanh(0.8 * s) * np.minimum(1, t / 0.008) * np.clip((d + 0.05 - t) / 0.05, 0, 1)


def zupf(m):  # dunkles, trockenes Zupfmotiv
    t = zeit(0.24)
    return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.sin(np.pi * k * 0.22) / k * np.exp(-t * (8 + 4 * k)) for k in range(1, 14)) * np.minimum(1, t / 0.002)


def scratch(d, auf):
    t = zeit(d)
    x = np.sin(np.pi * t / d) ** 0.7
    f = 350 + 1500 * (x if auf else 1 - x)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + band(rausch(d)[: len(t)], 700, 4500)) * x


SW = 0.02   # Shuffle: jede zweite Sechzehntel kommt etwas später
sw = lambda q: q + (SW if round(q * 4) % 2 else 0)

# ---------- Trommeln: durchgehend, das Herz des Beats ----------
# (Schlag im Takt, Tonhöhe, Stärke, Seite), Raster aus Sechzehnteln und Zweiunddreissigsteln
MUSTER = [(0, 98, 1, -.3), (.375, 147, .6, .4), (.5, 131, .8, .3), (.75, 98, .7, -.3), (1.25, 147, .7, .4), (1.375, 147, .5, .4), (1.5, 110, .9, -.1), (1.875, 131, .5, .3),
          (2, 98, .9, -.3), (2.25, 147, .6, .4), (2.5, 131, .8, .3), (2.625, 131, .5, .3), (2.75, 110, .9, -.1), (3.25, 147, .7, .4), (3.5, 131, .8, .3), (3.625, 110, .7, -.1), (3.75, 98, .9, -.3)]
for st in (0, 4, 8):
    for q, f, g, pan in MUSTER:
        add(trommel(f * 1.15), st + sw(q), (0.52 if st == 0 else 0.30) * g, pan, 0.30)
        add(trommel(f * 2.3, 0.14), st + sw(q), 0.26 * g, pan, 0.25)
    for q in np.arange(0, 4, 0.125):
        add(rassel(), st + q, 0.13 if q % 0.25 == 0 else 0.07, 0.55, 0.08)
    for q, f in ((.25, 820), (.75, 820), (1.125, 1090), (1.75, 820), (2.375, 1090), (2.75, 820), (3.125, 1090), (3.375, 820)):
        add(holz(f), st + q, 0.20, -0.6, 0.25)

# ---------- Beat ab Schlag 4 ----------
KICK = (0, .375, .75, 1.5, 2, 2.375, 2.75, 3.625)
BASS = [(0, 38, .30), (.375, 38, .14), (.75, 38, .22), (1.25, 39, .20), (1.5, 38, .40), (2, 38, .30), (2.375, 38, .14), (2.75, 41, .22), (3.125, 39, .30), (3.625, 36, .30)]
for st in (4, 8):
    for q in KICK:
        add(dumpf(), st + q, 0.42 if q in (0, 1.5, 2) else 0.30, 0, 0.03)
    for q in (1, 3):
        add(snare(), st + q, 0.62, 0.03, 0.18); add(clap(), st + q, 0.42, -0.05, 0.25)
    for q, m, d in BASS:                                  # stotternder Bass, tief und mit Knurren darüber
        add(bass808(m - 12, d * S), st + q, 0.15, 0, 0.02)
        x = saege(m, d * S, 700, 3, 0.006, 0.004, 0.02)
        add(np.tanh(2.5 * x), st + q, 0.21, 0, 0.05)
        add(np.tanh(2 * saege(m + 12, d * S, 1500, 3, 0.008, 0.004, 0.02)), st + q, 0.16, 0, 0.1)
    for q in np.arange(0, 4, 0.25):
        add(hat(0.04), st + q, 0.13, 0.3, 0.04)

# Bläserstösse: kurz, hart, mit Lücken; zweite Hälfte antwortet sich selbst
ST1 = [(0, 0, .16), (.75, 0, .10), (2.5, 1, .12), (2.75, 0, .22)]
ST2 = [(0, 0, .16), (.75, 0, .10), (1.25, 1, .10), (2, 0, .12), (2.25, 3, .12), (2.5, 1, .12), (2.75, 0, .22), (3.5, 1, .10), (3.75, 0, .10)]
for st, muster in ((4, ST1), (8, ST2)):
    for q, h, d in muster:
        for m, pan in ((50, -.5), (57, .5), (62, -.2), (65, .3)):
            add(stoss(m + h, d * S), st + q, 0.17, pan, 0.3)

# Zupfmotiv in der zweiten Hälfte (eigenes Motiv)
for r in range(2):
    for i, m in enumerate((74, 75, 74, 70, 69, 70, 74, 77)):
        q = 8 + r * 2 + i * 0.25
        if q < 12:
            add(zupf(m), q, 0.52, 0.5 if i % 2 else -0.5, 0.3); add(zupf(m - 12), q, 0.32, 0, 0.2)

# ---------- Einleitung: Rufe, Sirene, Wirbel ----------
t = zeit(4 * S * 0.97)
x = t / t[-1]
f = 420 + 420 * x + 130 * np.sin(2 * np.pi * (1.4 * t + 1.4 * x**2 * t[-1] / 2))
ph = 2 * np.pi * np.cumsum(f) / SR
add((np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * x**1.3, 0, 0.08, 0.2, 0.5)
add(band(rng.standard_normal(len(t)), 1200, 10000) * x**3, 0, 0.13, 0, 0.3)
for q in (1, 2, 3):
    add(clap(), q, 0.34, 0, 0.35)
add(dumpf(), 0, 0.5); add(dumpf(), 2, 0.5)
for i, q in enumerate(np.concatenate([np.arange(3, 3.5, 0.125), np.arange(3.5, 3.95, 0.0625)])):
    add(snare(), q, 0.12 + 0.032 * i, 0.1 * (-1) ** i, 0.2)
add(scratch(0.12, True), 7.75, 0.18, 0.4, 0.2); add(scratch(0.10, False), 7.88, 0.18, 0.4, 0.2)

for q, g in ((.5, .40), (1.5, .40), (2.5, .42), (3.5, .46), (4.5, .32), (5.5, .36), (6.5, .32), (7.5, .40), (8.5, .32), (9.5, .36), (10.5, .32), (11.25, .32), (11.5, .40), (12.5, .50), (12.75, .50), (13, .46)):
    add(hey(), q, g, 0.35 if q % 1 else 0, 0.3)

# ---------- Stopp bei «Roger», dann Schlussschlag ----------
def schlag(q, g):
    add(dumpf(), q, 0.55 * g); add(snare(), q, 0.55 * g, 0, 0.4); add(bass808(26, 0.5), q, 0.18 * g)
    for m, pan in ((50, -.5), (57, .5), (62, -.2), (65, .3), (74, 0)):
        add(stoss(m, 0.13), q, 0.19 * g, pan, 0.5)


schlag(12, 1.0); schlag(12.25, 0.8)
for q, f in ((12.5, 170), (12.625, 150), (12.75, 130), (12.875, 113)):
    add(trommel(f), q, 0.5, 0, 0.3); add(trommel(f * 2, 0.14), q, 0.25, 0, 0.3)
schlag(13, 1.2)
for q, g in ((4, .16), (8, .13), (13, .20)):
    t = zeit(1.4)
    add(band(rausch(1.4), 4000, 12000) * np.exp(-t * 3.2), q, g, 0.3, 0.3)
for q, x, k in ((0.12, 800, 1), (2, 850, .9), (4, 540, 1.7), (8, 170, 1), (13, 540, 1.7)):   # Feuerwerk
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7.5), q, 0.11 * k, (x - 540) / 600, 0.7)

t = zeit(1.1)
for c in range(2):
    ir = band(rausch(1.1), 250, 6500) * np.exp(-t * 6)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.55 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.35)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.2 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
