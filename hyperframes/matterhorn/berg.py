"""Rechnet das Matterhorn für das Video «Happy New Year».

python3 berg.py     -> assets/berg.png (Mondnacht), licht-links.jpg, licht-rechts.jpg, licht-mitte.jpg

Umgebung: offene Höhendaten (AWS Terrain Tiles, Terrarium, Zoom 13), Blick vom Stellisee.
Gipfelaufbau: aus den vier Graten nachgeformt, weil die offenen Daten ihn glattschleifen.
Die drei Lichtbilder sind additiv; index.html färbt sie mit dem Feuerwerk ein.
"""
import io
import math
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ZOOM, NK = 13, 2**13
MPP = 156543.03 * math.cos(math.radians(45.98)) / NK
W, H, SS = 1296, 1100, 2          # 1.2-fach breiter als das Video, für die Kamerafahrt
GIPFEL_Y = 70                     # Zeile der Gipfelspitze im Bild
F = 3150.0


def kachel(la, lo):
    return (lo + 180) / 360 * NK, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * NK


x0, y0 = map(int, kachel(46.09, 7.50))
x1, y1 = map(int, kachel(45.90, 7.86))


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


M, K = ort(45.9763, 7.6586), ort(46.0165, 7.7960)
v = (M - K) * MPP
D = float(np.hypot(*v))
v /= D
CELL = 6.0
U0, U1, Z0, Z1 = -3700.0, 3700.0, 500.0, D + 5200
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


# ---------- Gipfelaufbau: vier Grate mit Höhenprofil, dazwischen Wände ----------
r0 = np.hypot(U, Z - D)
Un = U - 62 * np.exp(-((r0 / 210) ** 2))          # der Kopf neigt sich leicht nach rechts
ost = v[0] * (Z - D) - v[1] * Un
nord = -(v[1] * (Z - D) + v[0] * Un)
gw = noise(U / 210 + 7, Z / 210)
wl = np.clip(r0 / 300, 0.15, 1)
ost, nord = ost + 120 * wl * (gw - 0.5), nord + 120 * wl * (noise(U / 190, Z / 190 + 40) - 0.5)
GRATE = [  # Azimut (Grad), Entfernung vom Gipfel (m), Höhe (m)
    (64, [0, 60, 250, 430, 1000, 1500, 2300], [4478, 4425, 4190, 3985, 3560, 3270, 2900]),     # Hörnli
    (140, [0, 60, 200, 290, 450, 1000, 1900], [4478, 4440, 4215, 4130, 3900, 3400, 3000]),     # Furggen
    (246, [0, 110, 400, 620, 1100, 1900], [4476, 4400, 4241, 4000, 3580, 3300]),               # Lion
    (300, [0, 75, 160, 300, 470, 1050, 2000], [4478, 4445, 4220, 4140, 3900, 3560, 3100]),     # Zmutt
]
spitz = np.full_like(U, -1e9)
for i in range(4):
    (a1, r1, h1), (a2, r2, h2) = GRATE[i], GRATE[(i + 1) % 4]
    e1, e2 = [np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]) for a in (a1, a2)]
    det = e1[0] * e2[1] - e1[1] * e2[0]
    p, q = (ost * e2[1] - nord * e2[0]) / det, (e1[0] * nord - e1[1] * ost) / det
    drin = (p >= 0) & (q >= 0)
    h = 4478 - (4478 - np.interp(p, r1, h1)) - (4478 - np.interp(q, r2, h2))
    # Höhenlinien der Wand verlaufen als Sehne von Grat zu Grat, leicht eingewölbt
    s = p + q + 1e-6
    sehne = (p * np.interp(s, r1, h1) + q * np.interp(s, r2, h2)) / s - 0.16 * s * 4 * p * q / s**2
    spitz = np.where(drin, sehne, spitz)
r = np.hypot(ost, nord)
w = 1 - np.clip((r - 900) / 1100, 0, 1)
w = w * w * (3 - 2 * w)
fels = ridged(U / 330 + 2, Z / 330 + 5) - 0.45
fuss = np.clip(r / 260, 0.06, 1)
HF = hoehe * (1 - w) + np.maximum(spitz, hoehe - 260) * w
baender = np.abs(((HF + 0.18 * U + 40 * noise(U / 160, Z / 160)) / 74) % 1 - 0.5)   # Gesteinsbänder
berg = np.clip((HF - 2700) / 700, 0, 1)
HF = HF + berg * fuss * (150 * fels + 20 * (baender - 0.25)) + (1 - berg) * 34 * (ridged(U / 420, Z / 420, 5) - 0.4)

gz, gu = np.gradient(HF, CELL)
nl = np.sqrt(gu**2 + gz**2 + 1)
nx, ny, nz = -gu / nl, 1 / nl, -gz / nl
fein = noise(U / 17, Z / 17)
schnee = np.clip((ny - 0.50 + 0.30 * (fein - 0.5) + 0.22 * (noise(U / 70, Z / 70) - 0.5)) / 0.12, 0, 1)
wald = np.clip((2230 - HF + 260 * (noise(U / 150, Z / 150) - 0.5)) / 110, 0, 1) * (0.72 + 0.28 * fein)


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
CAM = 2700.0
spalte = (np.arange(w2) + 0.5) / SS - W / 2
top = np.full(w2, h2)
bild, tiefe, maske = np.zeros((h2, w2, 5)), np.zeros((h2, w2)), np.zeros((h2, w2), bool)
zeilen = np.arange(h2)[:, None]
z = 900.0
while z < Z1 - 20:
    u = spalte / F * z
    hh = bil(HF, (u - U0) / CELL, np.full(w2, (z - Z0) / CELL))
    y = (GIPFEL_Y + ((4478 - CAM) / D - (hh - CAM) / z) * F * 1.14) * SS
    neu = np.clip(np.ceil(y), 0, h2).astype(int)
    treff = np.nonzero(neu < top)[0]
    if len(treff):
        rr, cc = np.nonzero((zeilen >= neu[treff]) & (zeilen < top[treff]))
        cc = treff[cc]
        bild[rr, cc] = bil(LICHT, (u[cc] - U0) / CELL, np.full(len(cc), (z - Z0) / CELL))
        tiefe[rr, cc], maske[rr, cc] = z, True
    top = np.minimum(top, neu)
    z += 3.0

dunst = (1 - np.exp(-np.clip(tiefe - 3000, 0, None) * 0.00003))
dunst = np.clip(dunst + 0.30 * np.clip((zeilen / h2 - 0.45) / 0.55, 0, 1) * np.clip((tiefe - 2500) / 5000, 0, 1), 0, 1)[..., None]
klein = lambda a: a.reshape(H, SS, W, SS, -1).mean((1, 3))

farbe = bild[..., 0:1] * np.array([0.30, 0.46, 1.05]) + bild[..., 4:5] * np.array([0.045, 0.050, 0.20])
farbe = farbe * (1 - dunst) + np.array([0.060, 0.050, 0.26]) * dunst
farbe = np.clip(farbe / (1 + 0.2 * farbe), 0, 1) ** (1 / 2.2)
m = klein(maske[..., None].astype(float))
rgb = klein(farbe * maske[..., None]) / np.maximum(m, 1e-4)
Image.fromarray((np.clip(np.dstack([rgb, m]), 0, 1) * 255 + 0.5).astype("uint8")).save("assets/berg.png", optimize=True)
for i, n in ((1, "links"), (2, "rechts"), (3, "mitte")):
    g = klein(np.clip(bild[..., i : i + 1] * (1 - 0.7 * dunst) * 1.15, 0, 1) ** (1 / 1.9) * maske[..., None])[..., 0]
    Image.fromarray((g * 255 + 0.5).astype("uint8")).save(f"assets/licht-{n}.jpg", quality=90)
sil = top[::SS] / SS
print("Gipfel x/y:", int(sil.argmin()), sil.min(), " links/rechts:", sil[0], sil[-1], "D", round(D))
