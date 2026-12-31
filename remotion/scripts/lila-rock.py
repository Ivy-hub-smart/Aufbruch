"""Rockiger Partysong zum lila Neujahrsvideo (eigene Komposition und Synthese, lizenzfrei).

python3 lila-rock.py public/lila-rock.wav

120 BPM, 5 Takte = 10 s, E-Mixolydisch. Zwei verzerrte E-Gitarren links/rechts, Bass, Schlagzeug.
  Takt 1  Glücklich    Riff, volle Band, Feuerwerk
  Takt 2  Friedlich    abgedämpfte Achtel, Toms und Klatschen
  Takt 3  Erfolgreich  Riff mit Leadgitarre, die mit dem Lichterweg steigt
  Takt 4  Sonnenaufgang, Wirbel und Anlauf
  Takt 5  Schlussakkord, die Sonne ist die Null
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 0.5
n = int(SR * DUR)
rng = np.random.default_rng(666)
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


# ---------- Riff: (Schlag im Takt, Ton, Dauer, abgedämpft) ----------
RIFF = [(0, 40, .7, 0), (.75, 40, .22, 1), (1, 43, .45, 0), (1.5, 45, .7, 0), (2.25, 40, .22, 1), (2.5, 40, .22, 1), (2.75, 40, .22, 1), (3, 50, .45, 0), (3.5, 47, .48, 0)]
for takt in (0, 2):
    for b, m, d, st in RIFF:
        power(m, takt * 4 + b, d, bool(st))
for i, b in enumerate(np.arange(4, 7.5, 0.5)):   # Takt 2: abgedämpfte Achtel
    power((45, 45, 45, 45, 40, 40, 40)[i], b, 0.4, True, 0.9)
power(43, 7.5, 0.48)
for b, m, d in ((12, 45, .95), (13, 45, .45), (13.5, 47, .48), (14, 47, .45), (14.5, 47, .45), (15, 50, .45), (15.5, 50, .3)):
    power(m, b, d)
power(40, 16, 4.0, False, 1.1)

# Leadgitarre (eigene Melodie), steigt mit dem Lichterweg
for b, m, d, z in ((8, 64, .5, 0), (8.5, 67, .5, 0), (9, 69, .9, 1), (10, 71, .5, 0), (10.5, 74, .5, 0), (11, 76, 1, 2),
                   (12, 73, .5, 0), (12.5, 76, .5, 0), (13, 81, .95, 2), (14, 78, .5, 0), (14.5, 81, .5, 0), (15, 83, .95, 2), (16, 88, 3.6, 2)):
    spur(lead, saite(m, d * S, False, 0.35, z), b)

for seite in (-1, 1):
    add(verstaerker(git[seite], 9, 4300 + 250 * seite), 0, 0.32, 0.85 * seite, 0.12)
add(verstaerker(lead, 7, 5200), 0, 0.23, 0.08, 0.45)

# Bass folgt dem Riff
bass = [(t4 * 4 + b, m, d) for t4 in (0, 2) for b, m, d, _ in RIFF]
bass += [(b, 45 if b < 6 else 40 if b < 7.5 else 43, .45) for b in np.arange(4, 8, 0.5)]
bass += [(b, 45 if b < 13.5 else 47 if b < 15 else 50, .45) for b in np.arange(12, 16, 0.5)] + [(16, 40, 3.8)]
for b, m, d in bass:
    t = zeit(d * S + 0.03)
    s = sum(np.sin(2 * np.pi * hz(m - 12) * k * t) / k * np.exp(-t * (0.5 + 0.5 * k)) for k in range(1, 12)) * np.minimum(1, t / 0.004) * np.clip((t[-1] - t) / 0.03, 0, 1)
    add(np.tanh(2.2 * s), b, 0.25, 0, 0.02)

# Schlagzeug
for takt in (0, 2, 3):
    for b in (0, .75, 1.5, 2, 2.5):
        add(kick(), takt * 4 + b, 0.60, 0, 0.03)
    for b in (1, 3):
        if takt * 4 + b < 14:
            add(snare(), takt * 4 + b, 0.50, 0.05, 0.3); add(clap(), takt * 4 + b, 0.18, -0.1, 0.3)
    for b in np.arange(0, 4, 0.5):
        add(hat(b % 1 == 0.5), takt * 4 + b, 0.17, 0.4)
for b in range(4, 8):
    add(kick(), b, 0.60, 0, 0.03); add(clap(), b, 0.30 if b % 2 else 0.14, 0.1, 0.35)
for b, f in ((4.5, 110), (5.5, 110), (6.5, 95), (7, 150), (7.25, 150), (7.5, 120), (7.75, 90)):
    add(tom(f), b, 0.42, (120 - f) / 80, 0.25)
for i, b in enumerate(np.arange(14, 16, 0.25)):  # Wirbel in den Schluss
    add(snare(), b, 0.26 + 0.035 * i, 0.05, 0.25)
for b in (0, 8, 12, 16):
    add(crash(), b, 0.21 if b < 16 else 0.27, -0.35 if b % 8 else 0.35, 0.2)
add(kick(), 16, 0.75); add(snare(), 16, 0.5, 0, 0.5)
for b, g in ((3.5, .42), (5, .34), (7, .38), (11.5, .42), (15.5, .42), (16, .5)):
    add(hey(), b, g, 0, 0.35)

# Feuerwerk, Szenenzeit wie in index.html: (t0 - 2.74) / 1.3
for t0, x, k in ((2.62, 540, 1.25), (3.3, 880, 1), (4.05, 800, .8), (4.62, 640, 1.3), (5.2, 330, .95)):
    t = zeit(0.8)
    add(band(rausch(0.8), 45, 700) * np.exp(-t * 8), max(0, (t0 - 2.74) / 1.3) / S, 0.13 * k, (x - 540) / 600, 0.6)

t = zeit(1.2)
for c in range(2):
    ir = band(rausch(1.2), 250, 6000) * np.exp(-t * 5.5)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.55 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * 1.2)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.6 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
