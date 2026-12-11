"""
Texture della facciata di Santa Croce (Lecce) da una foto vera, raddrizzata.

    python3 Tools/modelli/lecce_santa_croce_texture.py [--prova griglia.png]     (serve Pillow + numpy)

La foto (Tools/sorgenti/lecce_santa_croce/facciata.jpg, vedi LEGGIMI.md) è presa di sbieco e dal basso:
la si riporta sul piano della facciata con un'omografia fra gli assi delle due colonne esterne
(alla base e in cima al capitello). L'altezza H delle colonne è regolata finché il rosone torna tondo.
Le misure qui sotto sono in metri sul piano della facciata: x dal centro, z dal piano in cima alla gradinata.
Modelli/citta_salento.py usa le stesse (X0, X1, Z_ORDINI) per le coordinate texture.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
FOTO = os.path.join(RADICE, "Tools", "sorgenti", "lecce_santa_croce", "facciata.jpg")
OUT = os.path.join(RADICE, "Modelli", "textures")

FOTO_PX = [(182.5, 872.5), (826, 886.5), (828.5, 611), (184, 666)]   # assi colonne esterne: basso sx, basso dx, alto dx, alto sx
A, C, H = 10.85, -0.3, 8.1                                            # semidistanza fra gli assi, centro, altezza colonne
X0, X1 = -12.1, 11.3                                                  # bordi della facciata nella foto raddrizzata
Z_ORDINI = (0.0, 13.3, 27.9)                                          # gradinata, cima della balaustra, cima del fastigio
ROSONE = (0.05, 16.0, 1.62)                                           # centro e raggio del vetro (resta blu)
CREMA = (226, 214, 190)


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
        im.save(sys.argv[sys.argv.index("--prova") + 1])
        return
    os.makedirs(OUT, exist_ok=True)
    for nome, z0, z1 in (("bassa", Z_ORDINI[0], Z_ORDINI[1]), ("alta", Z_ORDINI[1], Z_ORDINI[2])):
        out, xs, zs, fuori = raddrizza(X0, X1, z0, z1, 512, 512)
        if nome == "alta":                          # il cielo attorno al fastigio diventa pietra: niente bordi azzurri
            cielo = (out[..., 2] > out[..., 0] - 8) | fuori
            cielo &= np.hypot(xs - ROSONE[0], zs - ROSONE[1]) > ROSONE[2]
            out[cielo] = CREMA
        else:
            # cielo oltre lo spigolo destro, sopra la casa accanto
            out[(xs > 10.9) & (out[..., 2] > out[..., 0] + 12)] = CREMA
            # nel portale di destra c'è una persona sulla soglia: ci va il portone chiuso di quello di sinistra, a specchio
            px = lambda x: int(round((x - X0) / (X1 - X0) * 512))      # noqa: E731
            pz = lambda z: int(round((z1 - z) / (z1 - z0) * 512))      # noqa: E731
            sin = out[pz(2.75):pz(0.0), px(-6.7):px(-5.6)][:, ::-1]
            r0, c0 = pz(2.75), px(5.35)
            im = Image.fromarray(sin.astype(np.uint8)).resize((px(6.6) - c0, pz(0.0) - r0), Image.LANCZOS)
            out[r0:pz(0.0), c0:px(6.6)] = np.asarray(im).astype(np.float32)
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"lecce_sc_facciata_{nome}.png"))
    print("texture della facciata di Santa Croce scritte in", OUT)


if __name__ == "__main__":
    main()
