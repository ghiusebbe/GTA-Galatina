"""
Santa Croce (Lecce): foto della facciata raddrizzata con la griglia in metri, per un'occhiata veloce.

    python3 Tools/modelli/lecce_santa_croce_texture.py --prova griglia.png        (serve Pillow + numpy)

Usa una foto sola (Tools/sorgenti/lecce_santa_croce/facciata.jpg) e un'omografia, quindi vale solo per ciò che sta sul piano
delle colonne: le cose sporgenti o arretrate vengono sfalsate. Le misure del modello vengono invece da quattro foto con la
fotocamera ricostruita (Tools/sorgenti/lecce_santa_croce/misure.json, Tools/fotocamera_foto.py).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
FOTO = os.path.join(RADICE, "Tools", "sorgenti", "lecce_santa_croce", "facciata.jpg")

FOTO_PX = [(182.5, 872.5), (826, 886.5), (828.5, 611), (184, 666)]   # assi colonne esterne: basso sx, basso dx, alto dx, alto sx
A, C, H = 10.85, -0.3, 8.1                                            # semidistanza fra gli assi, centro, altezza colonne
Z_ORDINI = (0.0, 13.3, 27.9)                                          # gradinata, cima della balaustra, cima del fastigio
ROSONE = (0.05, 16.0, 1.62)                                           # centro e raggio del vetro (resta blu)
ASSE = -0.32                                                          # asse di simmetria della facciata (fra le colonne)


def omografia(a, b):
    righe = []
    for (x, y), (u, v) in zip(a, b):
        righe.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        righe.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    return np.linalg.svd(np.array(righe, float))[2][-1].reshape(3, 3)


def raddrizza(x0, x1, z0, z1, larga, alta):
    """Pezzo della facciata fra x0..x1 e z0..z1 (metri), in un'immagine larga x alta."""
    m = omografia([(-A + C, 0), (A + C, 0), (A + C, H), (-A + C, H)], FOTO_PX)
    foto = np.asarray(Image.open(FOTO).convert("RGB")).astype(np.float32)
    xs, zs = np.meshgrid(x0 + (np.arange(larga) + 0.5) * (x1 - x0) / larga, z1 - (np.arange(alta) + 0.5) * (z1 - z0) / alta)
    p = m @ np.stack([xs.ravel(), zs.ravel(), np.ones(larga * alta)])
    u, v = (p[0] / p[2]).reshape(alta, larga), (p[1] / p[2]).reshape(alta, larga)
    u0 = np.clip(np.floor(u).astype(int), 0, foto.shape[1] - 2)
    v0 = np.clip(np.floor(v).astype(int), 0, foto.shape[0] - 2)
    fu, fv = np.clip(u - u0, 0, 1)[..., None], np.clip(v - v0, 0, 1)[..., None]
    out = (foto[v0, u0] * (1 - fu) + foto[v0, u0 + 1] * fu) * (1 - fv) + (foto[v0 + 1, u0] * (1 - fu) + foto[v0 + 1, u0 + 1] * fu) * fv
    fuori = (u < 0) | (u > foto.shape[1] - 1) | (v < 0) | (v > foto.shape[0] - 1)
    return out, xs, zs, fuori


def cielo_di(out, xs, zs, fuori, soglia=15):
    """Azzurro pieno del cielo (la pietra in ombra è grigia, non azzurra); il vetro del rosone non conta."""
    c = (out[..., 2] > out[..., 0] + soglia) | fuori
    return c & (np.hypot(xs - ROSONE[0], zs - ROSONE[1]) > ROSONE[2])


def semplifica(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    ln = np.hypot(x1 - x0, y1 - y0) or 1e-9
    dist = [abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / ln for x, y in pts]
    k = int(np.argmax(dist))
    if dist[k] <= tol:
        return [pts[0], pts[-1]]
    return semplifica(pts[:k + 1], tol)[:-1] + semplifica(pts[k:], tol)


def profili():
    """Contorni contro il cielo, in metri sul piano della foto raddrizzata."""
    px = 40

    def pietra(x0, x1, z0, z1):
        out, xs, zs, fuori = raddrizza(x0, x1, z0, z1, int(round((x1 - x0) * px)), int(round((z1 - z0) * px)))
        return ~cielo_di(out, xs, zs, fuori), xs[0], zs[:, 0]

    def mediana(v, k=2):
        return [float(np.median(v[max(0, i - k):i + k + 1])) for i in range(len(v))]

    # fastigio: per ogni colonna di pixel la prima pietra dall'alto (almeno 4 pixel di fila)
    m, xs, zs = pietra(-9.4, 9.0, 21.6, 28.4)
    cima = []
    for j in range(m.shape[1]):
        col = m[:, j]
        fila = col[:-3] & col[1:-2] & col[2:-1] & col[3:]
        cima.append(max(22.0, zs[int(np.argmax(fila))] + 0.5 / px) if fila.any() else 22.0)
    cima = mediana(np.array(cima))
    fastigio = semplifica(list(zip(map(float, xs), cima)), 0.06)

    def lato_destro(x0, x1, z0, z1, minimo):
        m, xs, zs = pietra(x0, x1, z0, z1)
        v = np.array([xs[len(xs) - 1 - int(np.argmax(r[::-1]))] + 0.5 / px if r.any() else minimo for r in m])
        return semplifica(list(zip(mediana(np.maximum(v, minimo)), map(float, zs))), 0.05)       # dall'alto in basso

    voluta = lato_destro(8.2, 9.1, 15.0, 19.7, 8.3)
    piede = lato_destro(8.2, 11.3, 13.3, 15.0, 8.3)
    m, xs, zs = pietra(9.1, 11.0, 15.0, 18.4)
    righe = [i for i in range(m.shape[0]) if m[i].sum() >= 3]
    sx = [float(xs[int(np.argmax(m[i]))]) for i in righe]
    dx = [float(xs[len(xs) - 1 - int(np.argmax(m[i][::-1]))]) for i in righe]
    zr = [float(zs[i]) for i in righe]
    statua = semplifica(list(zip(mediana(np.array(dx)), zr)), 0.05) + semplifica(list(zip(mediana(np.array(sx)), zr)), 0.05)[::-1]
    return {"fastigio": fastigio, "voluta": voluta, "piede": piede, "statua": statua}


def main():
    if "--prova" in sys.argv:                       # tutta la facciata con la griglia in metri, per misurare
        px = 40
        out, xs, zs, _ = raddrizza(-14, 14, -1.5, 31, 28 * px, int(32.5 * px))
        im = Image.fromarray(out.astype(np.uint8))
        d = ImageDraw.Draw(im)
        for x in range(-14, 15, 2):
            d.line([((x + 14) * px, 0), ((x + 14) * px, im.height)], fill=(255, 0, 0) if x == 0 else (0, 255, 255))
            d.text(((x + 14) * px + 2, 2), str(x), fill=(255, 255, 0))
        for z in range(0, 31, 2):
            d.line([(0, (31 - z) * px), (im.width, (31 - z) * px)], fill=(0, 255, 255))
            d.text((2, (31 - z) * px + 2), str(z), fill=(255, 255, 0))
        for nome, pts in profili().items():
            d.line([((x + 14) * px, (31 - z) * px) for x, z in pts], fill=(255, 0, 255), width=2)
        im.save(sys.argv[sys.argv.index("--prova") + 1])
        return
    sys.exit("Serve --prova <file.png>: le texture di pietra adesso le genera Modelli/citta_salento.py")


if __name__ == "__main__":
    main()
