"""Sagome di una carrozzeria da un disegno in proiezione ortogonale (fianco col muso a destra, fronte, sopra),
per `kit.scafo_da_sagome` (Modelli/officina): per ogni vista il contorno della sola carrozzeria (senza ruote,
cassone, specchietti), in metri. Il disegno resta un riferimento: nel progetto va solo il JSON.
Le costanti in cima (bordi della vista di fianco, terra, ruota, pavimento, zone) sono quelle del disegno dell'Ape 50.
Uso: python3 Tools/sagome_da_proiezioni.py <disegno> <uscita.json>"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

X0, X1, TERRA = 166, 1269, 875          # vista di fianco: retro del cassone, muso, riga della terra (pixel)
LUNGHEZZA = 2.53                        # metri
RUOTA_AV = (1172, 788, 92)              # ruota davanti nella vista di fianco: centro e raggio (pixel)
PAVIMENTO = 0.235                       # sotto il pavimento della cabina (m) non c'è carrozzeria
ZONA_FRONTE = (1380, 2100)              # colonne della vista di fronte
ZONA_SOPRA = (1000, 1720)               # righe della vista da sopra


def maschera(src):
    im = Image.open(src).convert("L")
    lin = im.point(lambda v: 0 if v < 170 else 255).filter(ImageFilter.MinFilter(3))
    f = lin.convert("RGB")
    ImageDraw.floodfill(f, (5, 5), (255, 0, 0), thresh=10)
    a = np.asarray(f)
    return ~((a[..., 0] == 255) & (a[..., 1] == 0))


def apri(m, n):
    p = Image.fromarray((m * 255).astype(np.uint8))
    return np.asarray(p.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.MaxFilter(n))) > 127


def contorno(m, seme):
    """Contorno (Moore) del pezzo che contiene `seme` (riga, colonna): lista di (riga, colonna)."""
    m = m.copy()
    # tengo solo il pezzo del seme
    f = Image.fromarray((m * 255).astype(np.uint8)).convert("RGB")
    ImageDraw.floodfill(f, (int(seme[1]), int(seme[0])), (255, 0, 0), thresh=10)
    a = np.asarray(f)
    m = (a[..., 0] == 255) & (a[..., 1] == 0)
    rs, cs = np.nonzero(m)
    i = np.lexsort((cs, rs))[0]
    start = (rs[i], cs[i])
    vicini = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    pts, p, d = [start], start, 6
    for _ in range(200000):
        for k in range(8):
            dd = (d + k) % 8
            q = (p[0] + vicini[dd][0], p[1] + vicini[dd][1])
            if 0 <= q[0] < m.shape[0] and 0 <= q[1] < m.shape[1] and m[q]:
                p, d = q, (dd + 6) % 8
                break
        if p == start:
            break
        pts.append(p)
    return pts


def semplifica(pts, eps):
    """Ramer-Douglas-Peucker."""
    pts = np.asarray(pts, dtype=float)
    if len(pts) < 3:
        return pts.tolist()
    a, b = pts[0], pts[-1]
    ab = b - a
    n = np.hypot(*ab) or 1e-9
    dist = np.abs(ab[0] * (pts[:, 1] - a[1]) - ab[1] * (pts[:, 0] - a[0])) / n
    i = int(dist.argmax())
    if dist[i] > eps:
        return semplifica(pts[:i + 1], eps)[:-1] + semplifica(pts[i:], eps)
    return [a.tolist(), b.tolist()]


def chiuso(pts, eps=1.2, liscia=15):
    """Contorno chiuso: lisciato lungo la linea (via i dentini dei pixel), poi semplificato."""
    a = np.asarray(pts, dtype=float)
    n = len(a)
    k = np.ones(liscia) / liscia
    a = np.stack([np.convolve(np.concatenate([a[-liscia:, i], a[:, i], a[:liscia, i]]), k, mode="same")
                  [liscia:liscia + n] for i in range(2)], axis=1)
    pts = a.tolist()
    h = len(pts) // 2
    return semplifica(pts[:h + 1], eps)[:-1] + semplifica(pts[h:] + [pts[0]], eps)[:-1]


def main(src, out):
    M = maschera(src)
    K = (X1 - X0) / LUNGHEZZA
    XM = (X0 + X1) / 2
    # fianco: la cabina comincia dove finisce il cassone (misurato a 1,15 m d'altezza)
    xb = int(np.nonzero(M[TERRA - int(1.15 * K), :1300])[0].min())
    side = M[:, :1330].copy()
    side[:, :xb + 2] = False
    side[TERRA - int(PAVIMENTO * K):, :] = False
    rr, cc = np.mgrid[0:side.shape[0], 0:side.shape[1]]
    cx, cy, r = RUOTA_AV
    side[(cc - cx) ** 2 + (rr - cy) ** 2 < r * r] = False
    side = apri(side, 15)                   # via staffa dello specchietto e tergicristallo
    # fronte: centro dal cassone; senza specchietti; sotto il pavimento niente
    a0, a1 = ZONA_FRONTE
    fr = np.zeros_like(M)
    fr[:, a0:a1] = apri(M[:, a0:a1], 21)
    fr[TERRA - int(PAVIMENTO * K):, :] = False
    rb = np.nonzero(M[TERRA - int(0.65 * K), a0:a1])[0]
    FC = a0 + (rb.min() + rb.max()) / 2
    # sopra: solo la cabina, senza specchietti
    s0, s1 = ZONA_SOPRA
    top = np.zeros_like(M)
    top[s0:s1, :1330] = apri(M[s0:s1, :1330], 21)
    top[:, :xb + 2] = False
    cb = np.nonzero(M[s0:s1, 400])[0]
    TC = s0 + (cb.min() + cb.max()) / 2
    zc = TERRA - int(0.9 * K)
    sag = {
        "fianco": [[(XM - c) / K, (TERRA - r_) / K] for r_, c in
                   chiuso(contorno(side, (zc, xb + 40)))],                       # (y, z)
        "fronte": [[(c - FC) / K, (TERRA - r_) / K] for r_, c in
                   chiuso(contorno(fr, (zc, FC)))],                               # (x, z)
        "sopra": [[(TC - r_) / K, (XM - c) / K] for r_, c in
                  chiuso(contorno(top, (TC, xb + 40)))],                          # (x, y)
    }
    sag = {k: [[round(float(a), 4), round(float(b), 4)] for a, b in v] for k, v in sag.items()}
    json.dump(sag, open(out, "w"))
    print({k: len(v) for k, v in sag.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
