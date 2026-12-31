"""Rechnet das Bergpanorama für das Neujahrsvideo (eigenes Höhenmodell, lizenzfrei).

python3 berge.py            -> assets/berge-nacht.png, -daemmerung.png, -sonne.png

Ein erodiertes Höhenmodell wird perspektivisch vom Seeufer aus abgetastet und in drei
Lichtstimmungen beleuchtet. Himmel bleibt transparent; index.html blendet die drei über.
"""
from multiprocessing import Pool

import numpy as np
from PIL import Image

W, SS = 1080, 2
OBEN, UFER = 820, 1240        # Bildausschnitt in Videopixeln
F, CX, CAM = 1500.0, 540.0, 14.0
rng = np.random.default_rng(2027)
N = 1800
X0, X1, Z0, Z1 = -4200.0, 4200.0, 2600.0, 11000.0
xs, zs = np.linspace(X0, X1, N), np.linspace(Z0, Z1, N)
X, Z = np.meshgrid(xs, zs)
cell = xs[1] - xs[0]

tab = rng.random((512, 512))


def noise(x, z):
    xi, zi = np.floor(x).astype(int), np.floor(z).astype(int)
    xf, zf = x - xi, z - zi
    u, v = xf**3 * (xf * (xf * 6 - 15) + 10), zf**3 * (zf * (zf * 6 - 15) + 10)
    g = lambda i, j: tab[(zi + j) & 511, (xi + i) & 511]
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v


def ridged(x, z, o=9):
    s, a, w, tot = 0, 0.5, 1.0, 0
    c, d = np.cos(0.6), np.sin(0.6)
    for i in range(o):
        r = (1 - np.abs(noise(x, z) * 2 - 1)) ** 2
        s = s + a * r * w
        tot += a
        w = np.clip(r * 1.6, 0, 1)
        x, z = (c * x - d * z) * 2.02 + 31.7, (d * x + c * z) * 2.02 + 11.3
        a *= 0.5
    return s / tot


wx = X + 260 * (noise(X / 700, Z / 700) - 0.5)
wz = Z + 260 * (noise(X / 700 + 50, Z / 700 + 9) - 0.5)


def gipfel(x, z, h, bx, bz, p=1.25):
    d = np.sqrt(((wx - x) / bx) ** 2 + ((wz - z) / bz) ** 2)
    return h * np.clip(1 - d, 0, 1) ** p


env = np.maximum.reduce([
    gipfel(930, 6100, 1250, 2300, 2900),
    gipfel(930, 6000, 1930, 1250, 2300, 1.35),
    gipfel(-1750, 6400, 1200, 1900, 2800),
    gipfel(2300, 7600, 1500, 2100, 2600),
    gipfel(-3100, 8200, 1700, 2100, 2600),
    gipfel(-500, 10200, 1050, 2600, 1500),
    gipfel(1500, 10300, 1300, 2600, 1500),
])
H = env * (0.52 + 0.75 * ridged(X / 1500 + 3.1, Z / 1500 + 7.7))
# Talboden und Uferhügel
H = H + 60 * noise(X / 500, Z / 500) * np.clip((Z - 3000) / 700, 0, 1) - 6 * (Z < 3000)

gz, gx = np.gradient(H, cell)
nl = np.sqrt(gx**2 + gz**2 + 1)
nx, ny, nz = -gx / nl, 1 / nl, -gz / nl
fein = noise(X / 26, Z / 26)
schnee = np.clip((ny - 0.56 + 0.22 * (fein - 0.5)) / 0.13, 0, 1) * np.clip((H - 60 - 160 * noise(X / 240, Z / 240)) / 200, 0, 1)
wald = np.clip((430 - H + 260 * (noise(X / 160, Z / 160) - 0.5)) / 130, 0, 1) * np.clip((ny - 0.6) / 0.15, 0, 1)


def schatten(l):
    """Schlagschatten: entlang der Lichtrichtung durch das Höhenfeld laufen."""
    lx, ly, lz = l
    hor = np.hypot(lx, lz)
    s = np.ones_like(H)
    ii, jj = np.meshgrid(np.arange(N), np.arange(N))
    for k in range(2, 170, 2):
        i = np.clip((ii + lx / hor * k).astype(int), 0, N - 1)
        j = np.clip((jj + lz / hor * k).astype(int), 0, N - 1)
        s = np.minimum(s, np.clip(1 - (H[j, i] - H - k * cell * ly / hor) / 25, 0, 1))
    return s


def norm(*v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def licht(richtung, sonne, himmel, albedo_wald):
    l = norm(*richtung)
    d = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1) * schatten(l)
    amb = 0.55 + 0.45 * ny
    fels = np.array([0.20, 0.19, 0.20])[None, None] * (0.7 + 0.6 * fein[..., None])
    alb = fels * (1 - schnee[..., None]) + np.array([0.93, 0.94, 0.97]) * schnee[..., None]
    alb = alb * (1 - 0.88 * wald[..., None]) + np.array(albedo_wald) * 0.88 * wald[..., None]
    return alb * (d[..., None] * np.array(sonne) + amb[..., None] * np.array(himmel))


stimmungen = {
    # Mond von links vorne, kalt
    "nacht": (((-0.75, 0.55, -0.55), (0.42, 0.55, 0.85), (0.045, 0.065, 0.14), (0.02, 0.03, 0.04)),
              (0.055, 0.085, 0.18), 0.00009),
    # Alpenglühen: nur die Gipfel rosa
    "daemmerung": (((-0.80, 0.22, -0.40), (1.15, 0.50, 0.42), (0.20, 0.20, 0.36), (0.03, 0.04, 0.05)),
                   (0.62, 0.42, 0.52), 0.00011),
    # Sonne im Sattel, streift von links
    "sonne": (((-0.85, 0.42, -0.10), (1.55, 1.05, 0.62), (0.30, 0.32, 0.46), (0.06, 0.07, 0.05)),
              (1.0, 0.76, 0.56), 0.00012),
}

with Pool(3) as p:       # drei Stimmungen gleichzeitig
    farben = p.starmap(licht, [v[0] for v in stimmungen.values()])

w, h = W * SS, (UFER - OBEN) * SS
hor = UFER - 1                 # Horizontlinie = Wasserlinie
cols = (np.arange(w) + 0.5) / SS
top = np.full(w, h)            # bisher höchste gefüllte Zeile je Spalte
iz = np.zeros((h, w)); ix = np.zeros((h, w)); dist = np.zeros((h, w)); maske = np.zeros((h, w), bool)
zeilen = np.arange(h)[:, None]
z = 2950.0
while z < Z1 - 20:
    x = (cols - CX) / F * z
    fx, fz = (x - X0) / cell, (z - Z0) / cell
    i0, j0 = np.clip(fx.astype(int), 0, N - 2), min(int(fz), N - 2)
    a, b = np.clip(fx - i0, 0, 1), fz - j0
    hh = (H[j0, i0] * (1 - a) + H[j0, i0 + 1] * a) * (1 - b) + (H[j0 + 1, i0] * (1 - a) + H[j0 + 1, i0 + 1] * a) * b
    ys = ((hor - (hh - CAM) / z * F) - OBEN) * SS
    neu = np.clip(np.ceil(ys), 0, h).astype(int)
    m = (zeilen >= neu) & (zeilen < top)
    if m.any():
        r, c = np.nonzero(m)
        iz[r, c], ix[r, c], dist[r, c], maske[r, c] = fz, fx[c], z, True
    top = np.minimum(top, neu)
    z += 2.0 + z * 0.0002


def probe(A):
    i, j = np.clip(ix.astype(int), 0, N - 2), np.clip(iz.astype(int), 0, N - 2)
    a, b = np.clip(ix - i, 0, 1)[..., None], np.clip(iz - j, 0, 1)[..., None]
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b


for (name, (_, dunst, dichte)), farbe in zip(stimmungen.items(), farben):
    c = probe(farbe)
    nebel = 1 - np.exp(-np.clip(dist - 3500, 0, None) * dichte)
    # Talnebel über dem Ufer
    nebel = np.clip(nebel + 0.35 * np.exp(-(h - zeilen) / (26.0 * SS)), 0, 1)[..., None]
    c = c * (1 - nebel) + np.array(dunst) * nebel
    c = c / (1 + 0.25 * c)
    c = np.clip(c, 0, 1) ** (1 / 2.2)
    rgba = np.dstack([c, maske.astype(float)])
    rgba[..., :3] *= rgba[..., 3:]
    rgba = rgba.reshape(h // SS, SS, W, SS, 4).mean((1, 3))
    rgba[..., :3] /= np.maximum(rgba[..., 3:], 1e-4)
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype("uint8")).save(f"assets/berge-{name}.png", optimize=True)

# Silhouette ausgeben (für Gipfel und Weg in index.html)
sil = (top[::SS] / SS + OBEN).round().astype(int)
print("Gipfel rechts:", 560 + sil[560:900].argmin(), sil[560:900].min(), " Sattel:", sil[380:480:20])
