"""Erdiger Südstaaten-Rock zum Goldvideo 2027 (eigenes Riff und Synthese, lizenzfrei).

python3 glamour-rock.py public/glamour-rock.wav

120 BPM, 5 Takte = 20 Schläge = 10 s, E-Dur-Blues. Schläge wie in index.html:
  0–4    Tremolo-Gitarre allein mit dem Riff, Kuhglocke
  4–8    Bass und Schlagzeug steigen ein, Trommelwirbel auf 7
  8–18   ganze Band: Schrammelgitarre, Sologitarre, Tamburin
  18     Schlussakkord, der im Tremolo ausklingt
"""
import sys
import wave

import numpy as np

SR, DUR, S = 44100, 10.0, 60 / 120
n = int(SR * DUR)
rng = np.random.default_rng(1969)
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


def saite(m, d, hell=0.5, halt=0.996, daempf=0.03):
    """Gezupfte Saite (Karplus-Strong), Tonhöhe durch Umrechnen genau gestimmt."""
    f = hz(m)
    N = int(SR / f)
    faktor = f / (SR / (N + 0.5))
    laenge = int((d + daempf) * SR * faktor) + 2 * N
    y = np.zeros(laenge + N + 1)
    r = rng.uniform(-1, 1, N + 1)
    for _ in range(int(6 * (1 - hell))):
        r = 0.5 * (r + np.roll(r, 1))
    p = max(2, int(N * 0.17))                       # Anschlagstelle nahe am Steg
    r = r - np.roll(r, p)
    y[: N + 1] = (r - r.mean()) / (np.abs(r).max() + 1e-9)
    i = N + 1
    while i < len(y):
        e = min(i + N, len(y))
        y[i:e] = halt * 0.5 * (y[i - N : e - N] + y[i - N - 1 : e - N - 1])
        i = e
    t = zeit(d + daempf)
    y = np.interp(np.arange(len(t)) * faktor, np.arange(len(y)), y)
    return y * np.clip((d + daempf - t) / daempf, 0, 1) * np.minimum(1, t / 0.0008)


def kick():
    t = zeit(0.24)
    return np.sin(2 * np.pi * (56 * t + 3.2 * (1 - np.exp(-t * 45)))) * np.exp(-t * 14) + 0.25 * band(rausch(0.24), 1200, 4000) * np.exp(-t * 160)


def snare(d=0.22):
    t = zeit(d)
    return 0.6 * (np.sin(2 * np.pi * 188 * t) + 0.6 * np.sin(2 * np.pi * 292 * t)) * np.exp(-t * 26) + 0.75 * band(rausch(d), 1300, 8500) * np.exp(-t * 19)


def tom(f):
    t = zeit(0.35)
    return np.sin(2 * np.pi * (f * t + 1.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 10) + 0.2 * band(rausch(0.35), 500, 3000) * np.exp(-t * 60)


def hat(d=0.05):
    t = zeit(d)
    return band(rausch(d), 6000, 14000) * np.exp(-t * 3.2 / d)


def becken(d=2.0):
    t = zeit(d)
    return band(rausch(d), 3000, 12500) * np.exp(-t * 2.6)


def kuhglocke():
    t = zeit(0.22)
    return (np.sin(2 * np.pi * 562 * t) + 0.8 * np.sin(2 * np.pi * 845 * t)) * np.exp(-t * 17)


rhythmus, tremolo, solo, bass = (np.zeros((2, n)) for _ in range(4))   # Verstärker


def schlag(toene, b, d, g, pan, bus, runter=True, **k):
    for i, m in enumerate(toene if runter else toene[::-1]):
        add(saite(m, d * S, **k), b + i * 0.014, g, pan, 0.03, bus)


# Tremolo-Gitarre: eigenes Riff in E (Schlag, Ton, Dauer)
RIFF = [(0, 40, .9), (0.5, 52, .5), (1, 55, .25), (1.25, 56, .75), (2, 59, .5), (2.5, 57, .25), (2.75, 55, .5), (3.25, 52, .75)]
for takt in (0, 4):
    for b, m, d in RIFF:
        add(saite(m, d * S + 0.15, 0.55), takt + b, 0.62, -0.25, 0.06, tremolo)
        if takt and m > 40:
            add(saite(m + 12, d * S, 0.6), takt + b, 0.26, 0.35, 0.06, tremolo)
schlag((40, 47, 52, 56, 59, 64), 0, 3.2, 0.24, -0.1, tremolo, hell=0.5)
schlag((40, 47, 52, 56, 59, 62), 4, 3.0, 0.22, 0.1, tremolo, hell=0.5)

# Akkorde ab 8: E7 | A7 | E7 | D A | H7
E7, A7, D5, H7 = (40, 47, 52, 56, 59, 62), (45, 52, 55, 61, 64), (50, 57, 62, 66), (47, 51, 57, 59, 66)
TEIL = [(8, 10, 28, E7), (10, 12, 33, A7), (12, 14, 28, E7), (14, 15, 38, D5), (15, 16, 33, A7), (16, 18, 35, H7)]
for a, e, tief_, akk in TEIL:
    for b in range(a, e):
        # Schrammelmuster: lang auf den Schlag, dann gedämpfte Sechzehntel und Aufschlag
        schlag(akk, b, 0.46, 0.34, -0.55, rhythmus, hell=0.7)
        schlag(akk[2:], b + 0.5, 0.20, 0.24, -0.55, rhythmus, False, hell=0.7)
        schlag(akk[2:], b + 0.75, 0.22, 0.30, -0.55, rhythmus, False, hell=0.75)
        schlag(akk[1:], b, 0.40, 0.24, 0.6, rhythmus, hell=0.8)
        for q in (0.25, 0.5):
            t = zeit(0.04)
            add(band(rausch(0.04), 700, 3500) * np.exp(-t * 90), b + q, 0.16, 0.6, 0.02, rhythmus)
        schlag(akk[2:], b + 0.75, 0.22, 0.20, 0.6, rhythmus, False, hell=0.8)

# Bass: rollende Achtel
LINIE = [(b, m) for b, m in zip(np.arange(4, 8, 0.5), (28, 28, 31, 32, 35, 33, 31, 28))]
for a, e, w, _ in TEIL:
    for i, q in enumerate(np.arange(a, e, 0.5)):
        LINIE.append((q, w + (0, 0, 7, 10 if e - a == 2 else 0)[i % 4]))
for b, m in LINIE:
    t = zeit(0.46 * S)
    add(saite(m, 0.44 * S, 0.25, 0.998), b, 0.75, 0, 0.0, bass)
    add(np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 3) * np.minimum(1, t / 0.006) * np.clip((t[-1] - t) / 0.02, 0, 1), b, 0.50, 0, 0.0, bass)

# Sologitarre: eigene Antworten, Terzen und Bendings
SOLO = [(8, 64, .5), (8.5, 67, .25), (8.75, 68, .75), (9.5, 71, .5), (10, 73, .5), (10.5, 71, .25), (10.75, 69, .75), (11.5, 67, .5),
        (12, 68, .25), (12.25, 71, .25), (12.5, 74, .75), (13.25, 71, .25), (13.5, 68, .5), (14, 74, .5), (14.5, 78, .5), (15, 76, .5), (15.5, 73, .5),
        (16, 71, .25), (16.25, 74, .25), (16.5, 75, .5), (17, 78, .5), (17.5, 81, .5)]
for b, m, d in SOLO:
    s = saite(m, d * S + 0.05, 0.8, 0.9985)
    t = np.arange(len(s))
    if d >= 0.5:                                   # von einem Halbton tiefer hochziehen, leichtes Vibrato
        lauf = np.cumsum(2 ** ((-1.0 * np.exp(-t / SR * 26) + 0.12 * np.sin(2 * np.pi * 5.5 * t / SR) * np.clip(t / SR * 5 - 0.6, 0, 1)) / 12))
        s = np.interp(lauf, t, s, right=0)
    add(s, b, 0.62, 0.18, 0.10, solo)

# Schlagzeug
for b in range(0, 4):
    add(kuhglocke(), b, 0.13, 0.4, 0.15)
    add(hat(0.04), b + 0.5, 0.10, 0.3)
for b in range(4, 18):
    if b != 7:
        add(kick(), b, 0.70 if b % 2 == 0 else 0.0)
        if b % 2 == 0:
            add(kick(), b + 0.75 if b % 4 == 0 else b + 0.5, 0.48)
        else:
            add(snare(), b, 0.62, 0.05, 0.22)
    for q in (0, 0.5):
        add(hat(0.06 if q == 0 else 0.10), b + q, 0.17 if q == 0 else 0.13, 0.35)
    if b >= 8:                                     # Tamburin
        for q, g in ((0, .05), (.25, .04), (.5, .11), (.75, .04)):
            add(hat(0.07), b + q, g, -0.5)
        if b % 2 == 0:
            add(kuhglocke(), b, 0.08, 0.45, 0.1)
for i, q in enumerate(np.arange(7, 8, 0.25)):      # Wirbel vor der Zahl und vor dem Schluss
    add(snare() if i < 2 else tom(150 - 35 * (i - 2)), q, 0.45 + 0.08 * i, 0.4 - 0.25 * i, 0.2)
for i, q in enumerate(np.arange(17.5, 18, 0.25)):
    add(tom(140 - 30 * i), q, 0.6, 0.3 - 0.5 * i, 0.2)
for b, g in ((4, .16), (8, .30), (12, .20), (16, .22), (18, .32)):
    add(becken(), b, g, 0.3, 0.15)

# Feuerwerk, dezent
for b, x0, k in ((8, 540, 1.4), (9.5, 900, .6), (12, 540, .9), (16, 540, 1), (18, 540, 1.5)):
    t = zeit(0.9)
    add(band(rausch(0.9), 45, 600) * np.exp(-t * 7), b, 0.12 * k, (x0 - 540) / 600, 0.5)

# Schlussakkord E7 auf 18
add(kick(), 18, 1.0); add(snare(), 18, 0.55, 0, 0.3)
schlag((40, 47, 52, 56, 59, 64), 18, 1.9, 0.36, -0.4, rhythmus, hell=0.7, halt=0.998)
schlag((40, 47, 52, 56, 62, 64, 68), 18, 1.9, 0.42, 0.2, tremolo, hell=0.6, halt=0.998)
add(saite(28, 0.9, 0.3, 0.998), 18, 1.0, 0, 0, bass)
add(saite(76, 0.9, 0.8, 0.9985), 18, 0.6, 0.18, 0.1, solo)

# Verstärker: Röhrenzerre und Lautsprecher, die Tremolo-Gitarre pulsiert in Achteltriolen
t = np.arange(n) / SR
puls = 0.62 + 0.38 * np.sin(2 * np.pi * 6 * t + 1.2)
for c in range(2):
    mix[c] += 0.46 * band(np.tanh(rhythmus[c] * 2.6), 110, 4200)
    mix[c] += 0.42 * band(np.tanh(tremolo[c] * 1.7), 80, 3800) * puls * np.where(t < 4 * S, 2.3, 1.1)
    mix[c] += 0.50 * band(np.tanh(solo[c] * 3.4), 180, 4600)
    mix[c] += 0.36 * band(np.tanh(bass[c] * 1.3), 35, 1400)

# Halle
t = zeit(0.9)
for c in range(2):
    ir = band(rausch(0.9), 200, 6000) * np.exp(-t * 7)
    ir /= np.sqrt((ir**2).sum())
    m = 2 ** int(np.ceil(np.log2(n + len(ir))))
    mix[c] += 0.5 * np.fft.irfft(np.fft.rfft(hall[c], m) * np.fft.rfft(ir, m), m)[:n]
aus = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.3)
aus *= 0.87 / np.abs(aus).max()
aus *= np.clip((n - np.arange(n)) / (0.4 * SR), 0, 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((aus.T * 32767).astype("<i2").tobytes())
