"""Hip-Hop-Beat im Westküsten-Stil um 2000 zum Matterhorn-Video (eigene Komposition, lizenzfrei).

python3 matterhorn-hiphop.py public/matterhorn-hiphop.wav

84 BPM = halbes Tempo von index.html (168), 14 Schläge = 10 s, f-Moll. Schlag hier = 2 Schläge dort:
  0–4    Streicher und Klavier mit Vinylknistern, Snare-Auftakt
  4–12   Beat: tiefer 808-Bass, trockene Snare, geshuffelte Hi-Hats; HAPPY 4, NEW 5, YEAR 6
  8      Pfeif-Synth dazu; 2027 auf 11, Roger auf 12 (kurzer Break)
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


def pfeif(m, d, von):  # Pfeif-Synth mit Gleiten von Ton zu Ton
    t = zeit(d)
    f = hz(m) * 2 ** ((von - m) / 12 * np.exp(-t * 20)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.2 - 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.minimum(1, t / 0.012) * np.clip((d - t) / 0.03, 0, 1)


def scratch(d, auf):
    t = zeit(d)
    x = np.sin(np.pi * t / d) ** 0.7
    f = 350 + 1500 * (x if auf else 1 - x)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + band(rausch(d)[: len(t)], 700, 4500)) * x


SW = 0.045   # Shuffle: jede zweite Sechzehntel kommt etwas später
sw = lambda q: q + (SW if round(q * 4) % 2 else 0)

# Vinylknistern
kn = np.where(rng.random(n) > 0.9994, rng.standard_normal(n), 0)
add(band(np.convolve(kn, np.exp(-np.arange(60) / 9))[:n], 900, 8000), 0, 0.10, 0.1, 0)
add(band(rng.standard_normal(n), 2500, 9000), 0, 0.004, 0, 0)

# Streicher-Riff (eigenes Motiv): (Schlag im Takt, Töne, Dauer)
FM, DB, C7, BM = (53, 60, 65, 68), (49, 61, 65, 68), (48, 58, 64, 67), (46, 61, 65, 70)
R1 = [(0, FM, .55), (0.75, FM, .2), (1.5, (56, 63, 68, 72), .4), (2, DB, .55), (2.75, DB, .2), (3.25, C7, .2), (3.5, C7, .4)]
R2 = [(0, FM, .55), (0.75, FM, .2), (1.5, (56, 63, 68, 72), .4), (2, BM, .55), (2.75, BM, .2), (3, C7, .4), (3.5, C7, .4)]
for st, riff, g in ((0, R1, 0.21), (4, R1, 0.21), (8, R2, 0.20)):
    for q, akk, d in riff:
        for m in akk:
            add(streicher(m, d * S), st + sw(q), g, (m - 60) / 16, 0.35)

for st, akk, d in ((0, FM, 2), (2, DB, 1.3), (3.3, C7, .7)):
    for m in akk:
        add(saege(m, d * S * 0.97, 1300, 7, 0.009, 0.06, 0.1), st, 0.12, (m - 60) / 12, 0.4)

# Klavier: tiefe Oktaven und eine kleine Antwort in der Höhe
for st in (0, 4, 8):
    for q, m in ((0, 41), (2, 37 if st < 8 else 46), (3.5, 36)):
        add(klavier(m, 0.9), st + q, 0.36, -0.2, 0.25); add(klavier(m + 12, 0.8), st + q, 0.32, -0.2, 0.25)
    for q, m in ((1, 80), (1.25, 79), (1.75, 77), (3, 76), (3.25, 77)) if st != 8 else ((1, 84), (1.25, 82), (1.75, 80), (3, 79), (3.25, 76)):
        add(klavier(m, 0.35), st + sw(q), 0.42, 0.3, 0.45)

# Bass und Schlagzeug ab Schlag 4
for st, rest in ((4, 37), (8, 34)):
    for q, m, d, von in ((0, 29, .7, None), (0.75, 29, .5, None), (1.75, 32, .25, 29), (2, rest, .7, None), (2.75, rest, .3, None), (3.25, 36, .7, rest)):
        add(bass808(m, d * S, von), st + sw(q), 0.27, 0, 0.02)
        add(dumpf(), st + sw(q), 0.46 if q in (0, 2, 2.75) else 0.32, 0, 0.03)
    for q in (1, 3):
        add(snare(), st + q, 0.62, 0.03, 0.22); add(clap(), st + q, 0.30, -0.05, 0.25)
    add(snare(), st + sw(3.75), 0.16, 0.1, 0.2)
    for q in np.arange(0, 4, 0.25):
        offen = q in (1.5, 3.5)
        add(hat(0.14 if offen else 0.045), st + sw(q), 0.17 if q % 0.5 == 0 else 0.10, 0.35, 0.05)
    for q in (2.25, 2.333, 2.417):                    # kleiner Hi-Hat-Wirbel
        add(hat(0.03), st + q, 0.10, -0.35, 0.05)
for q in (1, 2, 3):                                   # Einleitung: nur Fingerschnippen und Hi-Hat
    add(clap(), q, 0.20, 0.2, 0.4)
for q in np.arange(0.5, 3.5, 0.5):
    add(hat(0.04), q, 0.09, 0.35)
for i, q in enumerate((3.25, 3.5, 3.625, 3.75, 3.875)):
    add(snare(), q, 0.24 + 0.07 * i, 0.05, 0.2)
add(scratch(0.16, True), 3.0, 0.20, -0.4, 0.2); add(scratch(0.12, False), 3.25, 0.18, -0.4, 0.2)
add(scratch(0.14, True), 7.5, 0.16, 0.4, 0.2); add(scratch(0.14, False), 7.75, 0.16, 0.4, 0.2)

# Pfeif-Synth, eigene Melodie
letzt = 84
for q, m, d in ((8, 84, .7), (8.75, 87, .25), (9, 89, .9), (10, 85, .5), (10.5, 84, .25), (10.75, 82, .25), (11, 79, .5), (11.5, 80, .45), (12, 77, .9)):
    add(pfeif(m, d * S, letzt), sw(q), 0.19, 0.15, 0.5); letzt = m

# Break bei «Roger», dann Schlussschlag
add(bass808(29, 0.8 * S), 12, 0.30); add(dumpf(), 12, 0.5)
for m in FM:
    add(streicher(m, 0.45 * S), 12, 0.21, (m - 60) / 16, 0.4)
for i, q in enumerate((12.5, 12.625, 12.75, 12.875)):
    add(snare(), q, 0.34 + 0.06 * i, 0.05, 0.2)
add(dumpf(), 13, 0.6); add(snare(), 13, 0.6, 0, 0.5); add(bass808(29, 0.62), 13, 0.32)
for m in FM + (72, 77):
    add(streicher(m, 0.30), 13, 0.20, (m - 62) / 16, 0.6); add(klavier(m + 12, 0.5), 13, 0.14, (m - 62) / 16, 0.6)

for q, g in ((3.5, .34), (5.5, .30), (7.5, .34), (9.5, .30), (11.5, .36), (13, .42)):   # Gruppenrufe
    add(hey(), q, g, 0, 0.3)
for q, g in ((4, .15), (8, .12), (13, .18)):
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
