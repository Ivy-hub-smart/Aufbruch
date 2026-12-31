"""Rechnet Eiger, Mönch und Jungfrau für das Video «Happy New Year 2027» in Schwarz und Gold.

python3 berge.py     -> assets/berge.png (Nacht), licht-links.jpg, licht-mitte.jpg, licht-rechts.jpg

Offene Höhendaten (AWS Terrain Tiles, Terrarium, Zoom 13), Blick aus der Gegend der Schynigen
Platte, Höhen leicht überhöht, Felsstruktur ergänzt. Die drei Lichtbilder sind additiv und werden
in index.html mit dem Feuerwerk eingefärbt.
"""
import io
import math
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ZOOM, NK = 13, 2**13
MPP = 156543.03 * math.cos(math.radians(46.6)) / NK
W, H, SS = 1240, 860, 2
JUNGFRAU_Y = 120                  # Bildzeile der Jungfrau
F, HOCH, CAM = 2150.0, 1.45, 2350.0


def kachel(la, lo):
    return (lo + 180) / 360 * NK, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * NK


x0, y0 = map(int, kachel(46.70, 7.78))
x1, y1 = map(int, kachel(46.44, 8.16))


def hol(a):
    u = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{ZOOM}/{a[0]}/{a[1]}.png"
    r = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())).convert("RGB")).astype(float)
    return a, r[..., 0] * 256 + r[..., 1] + r[..., 2] / 256 - 32768


DEM = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
with ThreadPoolExecutor(12) as p:
    for (x, y), r in p.map(hol, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]):
        DEM[(y - y0) * 256 : (y - y0 + 1) * 256, (x - x0) * 256 : (x - x0 + 1) * 256] = r


def bil(A, px, py):
    i, j = np.clip(px.astype(int), 0, A.shape[1] - 2), np.clip(py.astype(int), 0, A.shape[0] - 2)
    a, b = np.clip(px - i, 0, 1), np.clip(py - j, 0, 1)
    if A.ndim == 3:
        a, b = a[..., None], b[..., None]
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b


# ---------- Geländegitter im Kamerasystem: u nach rechts, z in die Tiefe ----------
def ort(la, lo):
    x, y = kachel(la, lo)
    return np.array([(x - x0) * 256, (y - y0) * 256])


M, K = ort(46.5560, 7.9840), ort(46.6500, 7.9000)
v = (M - K) * MPP
D = float(np.hypot(*v))
v /= D
CELL = 8.0
U0, U1, Z0, Z1 = -5400.0, 5400.0, 500.0, D + 6000
us, zs = np.arange(U0, U1, CELL), np.arange(Z0, Z1, CELL)
U, Z = np.meshgrid(us, zs)
hoehe = bil(DEM, K[0] + (v[0] * Z - v[1] * U) / MPP, K[1] + (v[1] * Z + v[0] * U) / MPP)

rng = np.random.default_rng(4478)
tab = rng.random((512, 512))


def noise(x, z):
    xi, zi = np.floor(x).astype(int), np.floor(z).astype(int)
    a, b = x - xi, z - zi
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda i, j: tab[(zi + j) & 511, (xi + i) & 511]
    return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b


def ridged(x, z, o=6):
    s, a, w, tot = 0, 0.5, 1.0, 0
    c, d = math.cos(0.6), math.sin(0.6)
    for _ in range(o):
        r = (1 - np.abs(noise(x, z) * 2 - 1)) ** 2
        s, tot = s + a * r * w, tot + a
        w = np.clip(r * 1.6, 0, 1)
        x, z, a = (c * x - d * z) * 2.02 + 31.7, (d * x + c * z) * 2.02 + 11.3, a * 0.5
    return s / tot


# ---------- Felsstruktur: Rippen und Rinnen, die den glatten Daten fehlen ----------
gz, gu = np.gradient(hoehe, CELL)
steil = np.clip((np.hypot(gu, gz) - 0.35) / 0.6, 0, 1)
berg = np.clip((hoehe - 2000) / 900, 0, 1)
HF = hoehe + berg * steil * 330 * (ridged(U / 520 + 2, Z / 520 + 5, 7) - 0.42) + berg * 60 * (ridged(U / 260, Z / 260, 5) - 0.4)

gz, gu = np.gradient(HF, CELL)
nl = np.sqrt(gu**2 + gz**2 + 1)
nx, ny, nz = -gu / nl, 1 / nl, -gz / nl
fein = noise(U / 17, Z / 17)
schnee = np.clip((HF - 1700) / 500, 0, 1) * np.clip((ny - 0.50 + 0.30 * (fein - 0.5) + 0.22 * (noise(U / 70, Z / 70) - 0.5)) / 0.12, 0, 1)
wald = np.clip((2000 - HF + 260 * (noise(U / 150, Z / 150) - 0.5)) / 110, 0, 1) * (0.72 + 0.28 * fein)


def schatten(l):
    hor, s = math.hypot(l[0], l[2]), np.ones_like(HF)
    jj, ii = np.mgrid[0 : HF.shape[0], 0 : HF.shape[1]]
    for k in range(3, 330, 6):
        i = np.clip((ii + l[0] / hor * k).astype(int), 0, HF.shape[1] - 1)
        j = np.clip((jj + l[2] / hor * k).astype(int), 0, HF.shape[0] - 1)
        s = np.minimum(s, np.clip(1 - (HF[j, i] - HF - k * CELL * l[1] / hor) / 40, 0, 1))
    return s


alb = (0.17 + 0.16 * fein) * (1 - schnee) + 0.95 * schnee
alb = alb * (1 - 0.85 * wald) + 0.04 * 0.85 * wald


def strahl(richtung, schlag=True):
    l = np.array(richtung, float)
    l /= np.linalg.norm(l)
    d = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1)
    return alb * d * (schatten(l) if schlag else 1)


with ThreadPoolExecutor(4) as p:
    mond, links, rechts, mitte = p.map(lambda a: strahl(*a), [((-0.80, 0.46, -0.42),), ((-0.72, 0.50, -0.50),), ((0.78, 0.50, -0.42),), ((0.05, 0.62, -0.78), False)])
umgebung = alb * (0.5 + 0.5 * ny)
LICHT = np.dstack([mond, links, rechts, mitte, umgebung])

# ---------- Abtasten: Strahl je Spalte, von vorne nach hinten ----------
w2, h2 = W * SS, H * SS
spalte = (np.arange(w2) + 0.5) / SS - W / 2
top = np.full(w2, h2)
bild, tiefe, maske = np.zeros((h2, w2, 5)), np.zeros((h2, w2)), np.zeros((h2, w2), bool)
zeilen = np.arange(h2)[:, None]
z = 900.0
while z < Z1 - 20:
    u = spalte / F * z
    hh = bil(HF, (u - U0) / CELL, np.full(w2, (z - Z0) / CELL))
    y = (JUNGFRAU_Y + ((4158 - CAM) / 13400 - (hh - CAM) / z) * F * HOCH) * SS
    neu = np.clip(np.ceil(y), 0, h2).astype(int)
    treff = np.nonzero(neu < top)[0]
    if len(treff):
        rr, cc = np.nonzero((zeilen >= neu[treff]) & (zeilen < top[treff]))
        cc = treff[cc]
        bild[rr, cc] = bil(LICHT, (u[cc] - U0) / CELL, np.full(len(cc), (z - Z0) / CELL))
        tiefe[rr, cc], maske[rr, cc] = z, True
    top = np.minimum(top, neu)
    z += 3.0

dunst = (1 - np.exp(-np.clip(tiefe - 3000, 0, None) * 0.000035))
dunst = np.clip(dunst + 0.30 * np.clip((zeilen / h2 - 0.45) / 0.55, 0, 1) * np.clip((tiefe - 2500) / 5000, 0, 1), 0, 1)[..., None]
klein = lambda a: a.reshape(H, SS, W, SS, -1).mean((1, 3))

farbe = bild[..., 0:1] * np.array([0.42, 0.27, 0.07]) + bild[..., 4:5] * np.array([0.020, 0.014, 0.006])
farbe = farbe * (1 - dunst) + np.array([0.050, 0.032, 0.008]) * dunst
farbe = np.clip(farbe / (1 + 0.2 * farbe), 0, 1) ** (1 / 2.2)
m = klein(maske[..., None].astype(float))
rgb = klein(farbe * maske[..., None]) / np.maximum(m, 1e-4)
Image.fromarray((np.clip(np.dstack([rgb, m]), 0, 1) * 255 + 0.5).astype("uint8")).save("assets/berge.png", optimize=True)
for i, n in ((1, "links"), (2, "rechts"), (3, "mitte")):
    g = klein(np.clip(bild[..., i : i + 1] * (1 - 0.7 * dunst) * 1.15, 0, 1) ** (1 / 1.9) * maske[..., None])[..., 0]
    Image.fromarray((g * 255 + 0.5).astype("uint8")).save(f"assets/licht-{n}.jpg", quality=90)
sil = top[::SS] / SS
print("Silhouette:", sil[::80].round())
