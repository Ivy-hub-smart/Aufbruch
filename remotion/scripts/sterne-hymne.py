"""Heroische Hymne zum Sternenvideo «Happy New Year 2027» (eigene Komposition und Synthese, lizenzfrei).

python3 sterne-hymne.py public/sterne-hymne.wav

120 BPM, 5 Takte = 20 Schläge = 10 s, D-Dur. Schläge wie in index.html:
  0–8    Solostimme mit Klavier und Streichern, Pauken und Chor wachsen an
  8–18   Höhepunkt: Chor, Hörner, Streicher, grosser Beat; 2027 auf 8, Name auf 12
  18     Schlussakkord
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 120
n = int(SR * DUR)
rng = np.random.default_rng(2027)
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


# Akkorde: (Schlag, Ende, Bass, Griff) – G, A | D, h-Moll, G, A | D
TEIL = [(0, 4, 43, (55, 59, 62, 69)), (4, 8, 45, (57, 61, 64, 69)), (8, 12, 38, (57, 62, 66, 69)), (12, 14, 47, (54, 59, 62, 66)),
        (14, 16, 43, (55, 59, 62, 67)), (16, 18, 45, (57, 61, 64, 69)), (18, 20, 38, (57, 62, 66, 69))]
for a, e, bass, akk in TEIL:
    gross = a >= 8
    d = (e - a) * S * 0.99
    for m in akk + ((akk[1] + 12, akk[2] + 12) if gross else ()):      # Streicher
        add(saege(m, d, 2600 if gross else 1500, 7, 0.008, 0.09 if gross else 0.25, 0.12), a, 0.055 if gross else 0.050, (m - 64) / 14, 0.5)
    add(saege(bass, d, 700, 5, 0.005, 0.05, 0.1), a, 0.34 if gross else 0.16, 0, 0.2)
    if a == 18:
        continue
    for i, q in enumerate(np.arange(a, e, 0.5)):                        # Klavier in Achteln, auf- und absteigend
        m = akk[(0, 1, 2, 3, 2, 1, 2, 1)[i % 8]] + 12
        add(klavier(m, 0.7 * S), q, 0.20 if gross else 0.26, 0.25 * (-1) ** i, 0.45)
    add(klavier(bass, d), a, 0.30, -0.1, 0.4); add(klavier(bass + 12, d), a, 0.20, -0.1, 0.4)
    if gross:
        for q in range(a, e):                                           # grosser Beat
            add(kick(), q, 0.95)
            if q % 2:
                add(clap(), q, 0.50, 0, 0.5)
            add(hat(0.10), q + 0.5, 0.30, 0.3)
            for z in (0.5, 0.75):
                add(saege(bass if bass > 40 else bass + 12, 0.22 * S, 1100, 3, 0.005, 0.004, 0.02), q + z, 0.26, 0, 0.05)
        for q in np.arange(a, e, 0.25):                                 # Streicher-Ostinato
            m = akk[int(q * 4) % 4] + 12
            add(saege(m, 0.15 * S, 3600, 5, 0.007, 0.006, 0.03), q, 0.050, 0.6 * (-1) ** int(q * 4), 0.35)

# Heroische Solostimme (eigene Melodie), ab dem Höhepunkt vom Chor getragen
LIED = [(0, 59, 1.5, "o"), (1.5, 57, .5, "o"), (2, 62, 2, "o"), (4, 61, 1.5, "o"), (5.5, 59, .5, "o"), (6, 64, 1.95, "a"),
        (8, 66, 2, "a"), (10, 64, .5, "o"), (10.5, 62, .5, "o"), (11, 69, 1, "a"), (12, 66, 1.5, "a"), (13.5, 64, .5, "o"),
        (14, 62, 1, "o"), (15, 67, 1, "a"), (16, 64, 1, "a"), (17, 69, 1, "a"), (18, 74, 1.7, "a")]
von = 57
for b, m, d, v in LIED:
    for i, (g, pan) in enumerate(((1, 0), (.45, -.35), (.45, .35))):    # Solist und zwei Dopplungen
        add(gesang(m + (0, .06, -.06)[i], d * S, von, v), b + (0, .02, .03)[i], (0.62 if b < 8 else 0.70) * g, pan, 0.6)
    if b >= 8:                                                          # Frauenstimmen eine Oktave höher
        for i in range(4):
            add(gesang(m + 12 + rng.normal(0, .08), d * S, von + 12, v, 0.08), b + 0.02, 0.20, rng.uniform(-.8, .8), 0.7)
    von = m
for a, e, bass, akk in TEIL:
    if a >= 4:
        chor(akk, a, e - a - (0.4 if a == 18 else 0), 0.045 if a == 4 else 0.075)
        if a >= 8:
            chor((akk[0] - 12, akk[2] - 12), a, e - a - (0.4 if a == 18 else 0), 0.06, "o")

# Hörner antworten der Stimme
for b, m, d in ((9, 57, .5), (9.5, 62, .5), (10, 66, 1.9), (13, 59, .5), (13.5, 62, .5), (14, 67, .9), (15, 62, .9), (16, 64, .9), (17, 61, .9), (18, 62, 1.6), (18, 57, 1.6), (18, 50, 1.6)):
    add(horn(m, d * S), b, 0.075, -0.45, 0.6); add(horn(m, d * S), b + 0.02, 0.055, 0.45, 0.6)

# Aufbau: Pauken, grosse Trommel, Anlauf
for b, m, g in ((4, 45, .4), (5, 45, .3), (6, 45, .45), (6.5, 45, .35)):
    add(pauke(m), b, g, -0.2, 0.5)
for i, q in enumerate(np.arange(7, 8, 0.125)):
    add(pauke(45, 0.5), q, 0.16 + 0.045 * i, -0.2, 0.4)
t = zeit(4 * S * 0.97)
x = t / t[-1]
add(band(rng.standard_normal(len(t)), 1500, 11000) * x**2.8, 4, 0.16, 0, 0.4)
for b, g in ((8, .75), (12, .5), (16, .6), (18, .85)):
    add(tief(), b, g, 0, 0.5); add(pauke(38 if b in (8, 18) else 45), b, 0.4, -0.2, 0.5)
    t = zeit(2.0)
    add(band(rausch(2.0), 3500, 12000) * np.exp(-t * 2.4), b, 0.24 * g, 0.25, 0.4)
for i, q in enumerate(np.arange(17, 18, 0.25)):
    add(tief(0.6), q, 0.22 + 0.07 * i, 0.1, 0.3)

# Sternenglitzer am Anfang und wenn sich die Zahl bildet
for q in np.concatenate([np.arange(0, 4, 0.75), np.arange(5, 8, 0.25)]):
    m = rng.choice([86, 88, 90, 93, 95, 98])
    t = zeit(0.9)
    add((np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 6) * np.minimum(1, t / 0.002), q, 0.045, rng.uniform(-.8, .8), 0.8)
for b, x, k in ((8.5, 150, .9), (10, 250, 1), (12, 110, 1), (14, 170, 1), (16, 540, 1.3), (18, 540, 1.6)):   # Feuerwerk
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 700) * np.exp(-t * 7), b, 0.12 * k, (x - 540) / 600, 0.7)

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
