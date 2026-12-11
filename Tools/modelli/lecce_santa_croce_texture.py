"""
Texture della facciata di Santa Croce (Lecce) da una foto vera, raddrizzata.

    python3 Tools/modelli/lecce_santa_croce_texture.py [--prova griglia.png]     (serve Pillow + numpy)

La foto (Tools/sorgenti/lecce_santa_croce/facciata.jpg, vedi LEGGIMI.md) è presa di sbieco e dal basso:
la si riporta sul piano della facciata con un'omografia fra gli assi delle due colonne esterne
(alla base e in cima al capitello). L'altezza H delle colonne è regolata finché il rosone torna tondo.
Le misure qui sotto sono in metri sul piano della facciata: x dal centro, z dal piano in cima alla gradinata.
Modelli/citta_salento.py usa le stesse (X0, X1, Z_ORDINI) per le coordinate texture.

Oltre alle due texture della facciata (una per ordine) scrive:
  - lecce_sc_pietra.png   : conci lisci di pietra leccese, dello stesso colore medio della facciata (fianchi, cupola)
  - lecce_sc_profilo.json : i contorni ricalcati sul cielo della foto (fastigio, statua e voluta di destra),
                            così la geometria segue la sagoma vera invece di un ritaglio a occhio
Le ombre portate della foto vengono attenuate: nel gioco le ombre le fanno i rilievi veri.
La statua di sinistra nella foto ha dietro Palazzo dei Celestini: al suo posto va quella di destra a specchio.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
FOTO = os.path.join(RADICE, "Tools", "sorgenti", "lecce_santa_croce", "facciata.jpg")
OUT = os.path.join(RADICE, "Modelli", "textures")

FOTO_PX = [(182.5, 872.5), (826, 886.5), (828.5, 611), (184, 666)]   # assi colonne esterne: basso sx, basso dx, alto dx, alto sx
A, C, H = 10.85, -0.3, 8.1                                            # semidistanza fra gli assi, centro, altezza colonne
X0, X1 = -12.1, 11.3                                                  # bordi della facciata nella foto raddrizzata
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


def riempi(out, buchi, giri=400):
    """Riempie i pixel 'buchi' allargando la pietra vicina: niente bordi azzurri né toppe a tinta unita."""
    out, buchi = out.copy(), buchi.copy()
    for _ in range(giri):
        if not buchi.any():
            break
        somma, quanti = np.zeros_like(out), np.zeros(buchi.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            buoni = np.roll(~buchi, (dy, dx), (0, 1))
            somma += np.roll(out, (dy, dx), (0, 1)) * buoni[..., None]
            quanti += buoni
        ora = buchi & (quanti > 0)
        out[ora] = somma[ora] / quanti[ora][..., None]
        buchi &= ~ora
    return out


def appiana(out, metri_x, metri_z, forza=0.55):
    """Attenua le ombre portate (sotto la balconata, accanto alle colonne) senza toccare il dettaglio."""
    lum = out.mean(axis=2)
    h, w = lum.shape
    px = 24.0                                                  # passa da un'immagine con pixel quadrati
    im = Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8)).resize((int(metri_x * px), int(metri_z * px)), Image.BILINEAR)
    sfoc = np.asarray(im.filter(ImageFilter.GaussianBlur(0.9 * px)).resize((w, h), Image.BILINEAR)).astype(np.float32)
    pietra = np.median(lum[lum > 110])
    guadagno = np.clip((pietra / np.maximum(sfoc, 30.0)) ** forza, 0.85, 1.5)
    guadagno = np.where(lum < 70, 1.0 + (guadagno - 1.0) * lum / 70.0, guadagno)     # portoni e vetri restano scuri
    return out * guadagno[..., None]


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


def conci(colore, n=256, corsi=8, rng=None):
    """Paramento liscio di pietra leccese: corsi regolari, giunti sottili, qualche concio più chiaro o più scuro."""
    rng = rng or np.random.default_rng(11)
    y, x = np.mgrid[0:n, 0:n]
    corso = y * corsi // n
    per_riga = 4
    xo = (x + corso * 83 + (corso % 2) * (n // (2 * per_riga))) % n
    blocco = xo * per_riga // n
    tono = 1 + rng.uniform(-0.045, 0.04, (corsi, per_riga))[corso, blocco]
    macchie = np.asarray(Image.fromarray(rng.uniform(0, 255, (8, 8)).astype(np.uint8)).resize((n, n), Image.BICUBIC)) / 255.0
    t = np.array(colore, np.float32) * (tono + (macchie - 0.5) * 0.10 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
    giunto = ((y * corsi % n) < corsi) | ((xo * per_riga % n) < per_riga)
    t[giunto] *= 0.90
    return np.clip(t, 0, 255).astype(np.uint8)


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
    os.makedirs(OUT, exist_ok=True)
    medie = []
    for nome, z0, z1 in (("bassa", Z_ORDINI[0], Z_ORDINI[1]), ("alta", Z_ORDINI[1], Z_ORDINI[2])):
        out, xs, zs, fuori = raddrizza(X0, X1, z0, z1, 512, 512)
        px = lambda x: int(round((x - X0) / (X1 - X0) * 512))      # noqa: E731
        pz = lambda z: int(round((z1 - z) / (z1 - z0) * 512))      # noqa: E731
        if nome == "alta":
            # a sinistra, dietro la statua, c'è Palazzo dei Celestini: ci va il lato destro (cielo pulito) a specchio
            c0, c1 = px(8.35), px(11.25)
            s1 = px(2 * ASSE - 8.35)
            r0, r1 = pz(19.7), pz(13.3)
            out[r0:r1, s1 - (c1 - c0):s1] = out[r0:r1, c0:c1][:, ::-1]
            fuori[r0:r1, s1 - (c1 - c0):s1] = fuori[r0:r1, c0:c1][:, ::-1]
            out = riempi(out, cielo_di(out, xs, zs, fuori))
        else:
            # cielo e casa accanto oltre lo spigolo destro
            out = riempi(out, ((xs > 10.95) & (out[..., 2] > out[..., 0] - 20)) | (xs > 11.15) | fuori)
            # nel portale di destra c'è una persona sulla soglia: ci va il portone chiuso di quello di sinistra, a specchio
            sin = out[pz(2.75):pz(0.0), px(-6.7):px(-5.6)][:, ::-1]
            r0, c0 = pz(2.75), px(5.35)
            im = Image.fromarray(np.clip(sin, 0, 255).astype(np.uint8)).resize((px(6.6) - c0, pz(0.0) - r0), Image.LANCZOS)
            out[r0:pz(0.0), c0:px(6.6)] = np.asarray(im).astype(np.float32)
        out = appiana(out, X1 - X0, z1 - z0)
        if nome == "bassa":                         # colore della pietra liscia: il muro nudo fra le due colonne di sinistra
            medie.append(out[pz(4.0):pz(1.2), px(-10.3):px(-9.7)].reshape(-1, 3).mean(axis=0))
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"lecce_sc_facciata_{nome}.png"))
    colore = np.mean(medie, axis=0)                 # tinta del muro nudo, portata alla luminosità della facciata al sole
    colore = colore * (0.6 * 0.76 * 255.0 / colore.mean()) + 0.4 * 0.76 * 255.0
    colore = [float(c) for c in colore]
    Image.fromarray(conci(colore)).save(os.path.join(OUT, "lecce_sc_pietra.png"))
    dati = profili()
    dati["pietra"] = [round(c / 255.0, 3) for c in colore]
    dati = {k: [[round(a, 2), round(b, 2)] for a, b in v] if k != "pietra" else v for k, v in dati.items()}
    with open(os.path.join(OUT, "lecce_sc_profilo.json"), "w", encoding="utf-8") as f:
        json.dump(dati, f, indent=1)
    print("texture e profili della facciata di Santa Croce scritti in", OUT, "- pietra", dati["pietra"],
          "- punti", {k: len(v) for k, v in dati.items()})


if __name__ == "__main__":
    main()
