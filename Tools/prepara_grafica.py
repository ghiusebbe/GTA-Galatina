#!/usr/bin/env python3
"""
Prepara per il gioco un'immagine fatta a mano con l'IA (Nano Banana): il risultato va in Tools/grafiche_ia/,
da dove genera_negozi.py e genera_pubblicita.py la copiano nel gioco al posto di quella disegnata dallo script.

Uso:
  python3 Tools/prepara_grafica.py <immagine> <uscita.png> --insegna <larghezza in metri>
      insegna su sfondo verde pieno (#00FF00): toglie il verde e la mette al centro di una tela trasparente
      1024x320 (= 3,2 x 1 m sulla facciata), larga quanto indicato (es. 0.85 per un pannello di 85 cm).
      Un'insegna rettangolare che occupa tutta la fascia si prepara con 3.2.
  python3 Tools/prepara_grafica.py <immagine> Tools/grafiche_ia/insegne/<id>_bandiera.png --bandiera <metri>
      insegna a bandiera su sfondo verde: tiene solo il pannello (staffa e catene le fa il gioco in 3D) e lo porta
      a 400 px per metro, largo quanto indicato (es. 0.75). Nel gioco sporge dal muro a sinistra della vetrina.
  python3 Tools/prepara_grafica.py <immagine> <uscita.png> --logo <pixel>
      logo su sfondo verde: toglie il verde, ritaglia sul bordo e riduce a <pixel> sul lato lungo (es. 256).
  python3 Tools/prepara_grafica.py <immagine> <uscita.jpg> --cartellone
      manifesto 16:9: ritaglia al centro a 2:1 e riduce a 1536x768, la misura dei cartelloni.
  Aggiungi --forte quando nel disegno non ci sono scritte verdi: toglie anche il verde chiaro rimasto chiuso nelle forme.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def togli_verde(im, chiuso=190):
    """Toglie lo sfondo verde: quello collegato al bordo e quello pieno chiuso nelle forme; le scritte verdi restano."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    verde = g - np.maximum(r, b)                      # quanto il pixel è "più verde" del resto
    piena = Image.fromarray(((verde > 40) * 255).astype(np.uint8), "L").copy()   # copy: floodfill deve poter scrivere
    H, W = verde.shape
    m = 6                                             # un po' dentro: certe immagini hanno un filo scuro sul bordo
    for x, y in [(x, m) for x in range(m, W - m, 8)] + [(x, H - 1 - m) for x in range(m, W - m, 8)] + \
                [(m, y) for y in range(m, H - m, 8)] + [(W - 1 - m, y) for y in range(m, H - m, 8)]:
        if piena.getpixel((x, y)) == 255:
            ImageDraw.floodfill(piena, (x, y), 128)
    # verde collegato al bordo, più il verde "da chroma" (quasi #00FF00) chiuso dentro lettere e ricci:
    # le scritte verdi vere arrivano al massimo a ~150 di differenza, il verde pieno a ~250
    sfondo = (np.asarray(piena) == 128) | (verde > chiuso)
    bordo = np.asarray(Image.fromarray((sfondo * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    alpha = np.where(bordo, np.clip(1.0 - (verde - 40.0) / 90.0, 0, 1), 1.0)
    alpha[sfondo] = 0
    alpha[:m, :] = alpha[-m:, :] = 0                  # il filo sul bordo va via comunque
    alpha[:, :m] = alpha[:, -m:] = 0
    g2 = np.where(bordo, np.minimum(g, np.maximum(r, b) + 12), g)   # toglie l'alone verde solo sul contorno
    out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    return img.crop(img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())


def pannello(img):
    """Dall'insegna a bandiera tiene solo il pannello: il blocco più alto di righe piene (la staffa la fa il gioco in 3D)."""
    al = np.asarray(img.getchannel("A")) > 128
    piene = al.mean(axis=1) > 0.45
    best, cur, start = (0, 0), 0, 0
    for i, v in enumerate(list(piene) + [False]):
        if v and cur == 0:
            start = i
        cur = cur + 1 if v else 0
        if not v and i - start > best[1] - best[0] and piene[start]:
            best = (start, i)
    img = img.crop((0, best[0], img.width, best[1]))
    # tiene solo il pezzo attaccato al centro del pannello (via i resti della staffa e delle catene)
    m = img.getchannel("A").point(lambda v: 255 if v > 128 else 0).copy()
    ImageDraw.floodfill(m, (m.width // 2, m.height // 2), 128)
    tieni = Image.fromarray(((np.asarray(m) == 128) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    a = np.minimum(np.asarray(img.getchannel("A")), np.asarray(tieni))
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return img.crop(img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())


def main():
    forte = "--forte" in sys.argv          # niente scritte verdi nel disegno: via anche il verde chiaro chiuso nelle forme
    args = [a for a in sys.argv if a != "--forte"]
    src, dst, modo = args[1], args[2], args[3]
    val = float(args[4]) if len(args) > 4 else 0
    togli = (lambda im: togli_verde(im, 70)) if forte else togli_verde
    if modo == "--insegna":
        img = togli(Image.open(src))
        W, H = 1024, 320                               # 3,2 m x 1 m: il riquadro dell'insegna nel gioco
        w = round(W * val / 3.2)
        h = round(img.height * w / img.width)
        if h > H:
            w, h = round(w * H / h), H
        img = img.resize((w, h), Image.LANCZOS)
        tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tela.paste(img, ((W - w) // 2, (H - h) // 2), img)
        img = tela
    elif modo == "--bandiera":
        img = pannello(togli(Image.open(src)))
        w = round(val * 400)                           # 400 px = 1 m, come BandieraPxPerMetro nel gioco
        img = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
    elif modo == "--logo":
        img = togli(Image.open(src))
        img.thumbnail((int(val), int(val)), Image.LANCZOS)
    elif modo == "--cartellone":
        img = Image.open(src).convert("RGB")
        h = img.width // 2
        if h <= img.height:
            top = (img.height - h) // 2
            img = img.crop((0, top, img.width, top + h))
        else:
            w = img.height * 2
            left = (img.width - w) // 2
            img = img.crop((left, 0, left + w, img.height))
        img = img.resize((1536, 768), Image.LANCZOS)
    else:
        sys.exit(__doc__)
    if dst.lower().endswith(".jpg"):
        img.convert("RGB").save(dst, quality=88, optimize=True)
    else:
        img.save(dst, optimize=True)
    print(dst, img.size)


if __name__ == "__main__":
    main()
