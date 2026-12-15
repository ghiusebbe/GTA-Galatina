"""Profili di una carrozzeria da un disegno in proiezione ortogonale (fianco col muso a destra, fronte, sopra),
in metri, per `kit.scafo_da_viste` (Modelli/officina). Il disegno resta un riferimento: nel progetto va solo il JSON.
Le costanti in cima (bordi della vista di fianco, terra, ruota, pavimento) sono quelle del disegno dell'Ape 50.
Uso: python3 Tools/sagome_da_proiezioni.py <disegno> <uscita.json>"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("L")
lin = im.point(lambda v: 0 if v < 170 else 255).filter(ImageFilter.MinFilter(3))
f = lin.convert("RGB"); ImageDraw.floodfill(f, (5, 5), (255, 0, 0), thresh=10)
a = np.asarray(f); M = ~((a[..., 0] == 255) & (a[..., 1] == 0))
def apri(m, n):
    p = Image.fromarray((m * 255).astype(np.uint8))
    return np.asarray(p.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.MaxFilter(n))) > 127
X0, X1, TERRA = 166, 1269, 875                     # vista di fianco: retro, muso, terra
K = (X1 - X0) / 2.53                               # px/m
XM = (X0 + X1) / 2
# --- fianco: dove finisce il cassone e comincia la cabina
riga = M[TERRA - int(1.15 * K), :1300]
xb = np.nonzero(riga)[0].min()                      # retro cabina a 1,15 m d'altezza
pavimento = TERRA - int(0.235 * K)
side = M[:, :1330].copy()
side[:, :xb + 2] = False
side[pavimento:, :] = False
# ruota davanti fuori: cerchio
ys, xs = np.mgrid[0:side.shape[0], 0:side.shape[1]]
cx, cy, r = 1172, 788, 92
side[(xs - cx) ** 2 + (ys - cy) ** 2 < r * r] = False
side = apri(side, 5)
# --- fronte: centro dal cassone, opening per staccare gli specchietti
fr = apri(M[:, 1380:2100], 21)
rb = TERRA - int(0.65 * K)                          # riga del cassone
xs_b = np.nonzero(M[rb, 1380:2100])[0]
FC = (xs_b.min() + xs_b.max()) / 2
# --- sopra: righe 1000..1720, centro dalla riga del cassone
top = apri(M[1000:1720, :1330], 21)
cb = np.nonzero(M[1000:1720, 400])[0]
TC = (cb.min() + cb.max()) / 2
prof = {"px_m": K, "fette": [], "pianta": []}
for y in range(0, pavimento):
    run = np.nonzero(side[y])[0]
    if len(run) == 0:
        continue
    z = (TERRA - y) / K
    yd = (XM - run.max()) / K                       # muso (y negativo)
    yr = (XM - run.min()) / K                       # retro
    c = int(FC)
    row = fr[y]
    if not row[c]:
        continue
    l = c
    while l > 0 and row[l - 1]: l -= 1
    rr = c
    while rr < len(row) - 1 and row[rr + 1]: rr += 1
    w = (rr - l) / 2 / K
    prof["fette"].append([round(float(z), 4), round(float(yd), 4), round(float(yr), 4), round(float(w), 4)])
for x in range(xb + 3, 1330):
    col = top[:, x]
    c = int(TC)
    if not col[c]:
        continue
    l = c
    while l > 0 and col[l - 1]: l -= 1
    rr = c
    while rr < len(col) - 1 and col[rr + 1]: rr += 1
    prof["pianta"].append([round(float((XM - x) / K), 4), round(float((rr - l) / 2 / K), 4)])
json.dump(prof, open(out, "w"))
print("fette", len(prof["fette"]), "pianta", len(prof["pianta"]))
