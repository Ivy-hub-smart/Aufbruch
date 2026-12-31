"""Après-Ski-Hüttenmusik zum Familienvideo 2027 (eigene Komposition und Synthese, lizenzfrei).

python3 familie-party.py public/familie-party.wav

144 BPM, 6 Takte = 10 s, C-Dur. Schläge wie in index.html:
  0–4    Akkordeon-Auftakt mit Humpa-Bass und Kuhglocken, je Schlag hüpft eine Figur herein
  4–8    Hüttenparty: Bassdrum, Klatschen, Humpa-Bass, Akkordeon, Trompeten
  8–12   die Ziffern: vier steigende Treffer
  12–22  Mitsing-Refrain («oh oh oh»), 22 Schlusssprung mit «Hey!»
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


def akkordeon(m, d):  # drei leicht verstimmte Zungen, dazu die Oktave, atmender Balg
    t = zeit(d + 0.03)
    s = np.zeros_like(t)
    for v, okt, g in ((-0.005, 1, .8), (0, 1, 1), (0.0055, 1, .8), (0.001, 2, .45), (0, 0.5, .35)):
        f, p = hz(m) * okt * (1 + v), rng.random() * 6
        for k in range(1, 16):
            if f * k > 9000:
                break
            s += g * np.sin(2 * np.pi * f * k * t + p * k) / k**0.9 * (1 if k % 2 else 0.6) / (1 + (f * k / 3800) ** 2)
    return s / 3 * np.minimum(1, t / 0.012) * np.clip((d + 0.03 - t) / 0.03, 0, 1) * (1 + 0.12 * np.sin(2 * np.pi * 6.2 * t))


def tuba(m, d):
    t = zeit(d + 0.04)
    ph = 2 * np.pi * np.cumsum(hz(m) * (1 - 0.05 * np.exp(-t * 40))) / SR
    return sum(np.sin(ph * k) * a for k, a in ((1, 1), (2, .7), (3, .42), (4, .22), (5, .1))) * np.minimum(1, t / 0.012) * np.exp(-t * 3.2) * np.clip((d + 0.04 - t) / 0.04, 0, 1)


def kuhglocke(f):
    t = zeit(0.5)
    return sum(a * np.sin(2 * np.pi * f * v * t) * np.exp(-t * z) for v, a, z in ((1, 1, 9), (1.51, .7, 12), (2.63, .4, 18), (3.9, .25, 26))) * np.minimum(1, t / 0.001)


# Akkorde: (Schlag, Ende, Grundton, Quinte im Bass, Griff)
TEIL = [(0, 4, 36, 43, (60, 64, 67)), (4, 6, 36, 43, (60, 64, 67)), (6, 8, 43, 38, (59, 62, 67)), (8, 9, 36, 43, (60, 64, 67)), (9, 10, 38, 45, (62, 65, 69)), (10, 11, 40, 47, (64, 67, 71)), (11, 12, 43, 38, (62, 67, 71)),
        (12, 14, 36, 43, (60, 64, 67)), (14, 16, 41, 36, (60, 65, 69)), (16, 18, 36, 43, (60, 64, 67)), (18, 20, 43, 38, (59, 62, 67)), (20, 22, 43, 38, (59, 65, 67))]
for a, e, g1, g2, akk in TEIL:
    for b in range(a, e):
        voll = a >= 4
        add(kick(), b, 0.74 if voll else 0.42)
        add(tuba((g1 if (b - a) % 2 == 0 else g2), 0.42 * S), b, 0.44, 0, 0.06)      # Hum
        add(saege((g1 if (b - a) % 2 == 0 else g2) + 12, 0.36 * S, 900, 1, 0), b, 0.16)
        for m in akk:                                                                    # pa!
            add(akkordeon(m + 12, 0.26 * S), b + 0.5, 0.105, -0.3 + 0.1 * (m % 7), 0.18)
            add(akkordeon(m, 0.26 * S), b + 0.5, 0.075, 0.3, 0.18)
        add(hat(0.09), b + 0.5, 0.17 if voll else 0.09, 0.3)
        if voll:
            add(hat(0.03), b + 0.25, 0.05, -0.3); add(hat(0.03), b + 0.75, 0.06, -0.3)
        if b % 2:
            add(clap(), b, 0.44 if voll else 0.32, 0, 0.2)
        if a >= 12:
            add(clap(), b + 0.5, 0.12, 0.4, 0.2)

# Melodie: Akkordeon mit Vorschlag, ab 4 mit Trompeten
MELODIE = [(0, 67, .45), (.5, 72, .45), (1, 76, .7), (1.75, 74, .22), (2, 72, .45), (2.5, 76, .45), (3, 79, .9),
           (4, 79, .45), (4.5, 76, .45), (5, 72, .45), (5.5, 76, .45), (6, 74, .45), (6.5, 79, .45), (7, 83, .45), (7.5, 79, .45),
           (12, 79, .7), (12.75, 79, .22), (13, 76, .45), (13.5, 79, .45), (14, 81, .9), (15, 77, .9),
           (16, 79, .7), (16.75, 79, .22), (17, 76, .45), (17.5, 72, .45), (18, 74, .9), (19, 79, .9),
           (20, 77, .45), (20.5, 77, .22), (20.75, 77, .22), (21, 74, .45), (21.5, 71, .45)]
for b, m, d in MELODIE:
    add(akkordeon(m + 12, d * S), b, 0.17, -0.2, 0.22); add(akkordeon(m, d * S), b, 0.13, 0.2, 0.22)
    if b >= 4:
        terz = {79: 76, 76: 72, 72: 67, 74: 71, 83: 79, 81: 77, 77: 74, 71: 67}[m]
        add(blaeser(m, d * S), b, 0.095, 0.15, 0.25); add(blaeser(terz, d * S), b, 0.055, -0.45, 0.25)
    if b >= 12:                                                                          # ganze Hütte singt mit
        for i in range(7):
            m2 = m - 12 if i < 4 else m - 24 + 12 * (i == 6)
            add(gesang(m2 + rng.normal(0, 0.13), d * S * 0.9, m2 - 0.6, "o" if d < .8 else "a", 0.03), b + abs(rng.normal(0, 0.03)), 0.075, rng.uniform(-.8, .8), 0.35)

# Ziffern: vier steigende Treffer
for i, (_, _, _, _, akk) in enumerate(TEIL[3:7]):
    for m in akk + (akk[0] + 12,):
        add(blaeser(m + 12, 0.42 * S), 8 + i, 0.075, (m - 66) / 14, 0.3); add(akkordeon(m + 12, 0.42 * S), 8 + i, 0.08, 0, 0.2)
    add(hopp(), 8 + i - 0.35, 0.11, -0.6 + 0.4 * i, 0.2)
    add(hey(), 8 + i + 0.5, 0.22, 0.2 * (-1) ** i, 0.3)

for b, pan in ((1, -.6), (2, -.2), (3, .2), (4, .6)):                                     # Hereinhüpfen
    add(hopp(), b - 0.62, 0.15, pan, 0.2)
for b, f in ((0, 640), (.5, 820), (2, 640), (2.5, 820), (4, 700), (12, 640), (13.5, 820), (14, 700), (15.5, 860), (16, 640), (17.5, 820), (19.5, 860), (22, 700)):
    add(kuhglocke(f), b, 0.13, 0.55 if f > 750 else -0.55, 0.3)

for b, g in ((3.5, .36), (7.5, .40), (11.5, .42), (15.5, .34), (19.5, .40), (21.5, .40), (22, .52)):
    add(hey(), b, g, 0, 0.3); add(kinder(), b + 0.02, g * 0.6, 0.35, 0.3)
for q in np.arange(20.5, 22, 0.25):
    add(clap(), q, 0.12 + 0.12 * (q - 20.5), 0.1, 0.2)

for b, x, k in ((0, 540, 1.3), (1.5, 200, .7), (4, 540, 1.5), (6, 920, .7), (8, 190, .8), (9, 410, .7), (10, 670, .7), (11, 890, .8), (13, 140, .8), (16, 540, 1), (18, 960, .8), (20, 160, .8), (22, 540, 1.6)):   # Feuerwerk
    t = zeit(1.0)
    add(band(rausch(1.0), 40, 700) * np.exp(-t * 7), b, 0.12 * k, (x - 540) / 600, 0.5)
for b in (4, 12, 22):
    t = zeit(1.6)
    add(band(rausch(1.6), 4000, 12000) * np.exp(-t * 3), b, 0.15, 0.2, 0.3)

# Schluss auf Schlag 22
add(kick(), 22, 0.8); add(clap(), 22, 0.4, 0, 0.4); add(tuba(36, 0.5), 22, 0.5)
for m in (60, 64, 67, 72, 76, 79, 84):
    add(akkordeon(m, 0.42), 22, 0.12, (m - 70) / 20, 0.4)
add(blaeser(84, 0.45), 22, 0.11, 0.1, 0.4); add(blaeser(79, 0.45), 22, 0.07, -0.3, 0.4)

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
