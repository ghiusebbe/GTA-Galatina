#!/usr/bin/env python3
"""
Prepara per il gioco un'immagine fatta a mano con l'IA (Nano Banana): il risultato va in Tools/grafiche_ia/,
da dove genera_negozi.py e genera_pubblicita.py la copiano nel gioco al posto di quella disegnata dallo script.

Uso:
  python3 Tools/prepara_grafica.py <immagine> <uscita.png> --insegna <larghezza in metri>
      insegna su sfondo verde pieno (#00FF00): toglie il verde e la mette al centro di una tela trasparente
      1024x320 (= 3,2 x 1 m sulla facciata), larga quanto indicato (es. 0.85 per un pannello di 85 cm).
      Un'insegna rettangolare che occupa tutta la fascia si prepara con 3.2.
  python3 Tools/prepara_grafica.py <immagine> <uscita.png> --logo <pixel>
      logo su sfondo verde: toglie il verde, ritaglia sul bordo e riduce a <pixel> sul lato lungo (es. 256).
  python3 Tools/prepara_grafica.py <immagine> <uscita.jpg> --cartellone
      manifesto 16:9: ritaglia al centro a 2:1 e riduce a 1536x768, la misura dei cartelloni.
"""
import sys
import numpy as np
from PIL import Image


def togli_verde(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    verde = g - np.maximum(r, b)                      # quanto il pixel è "più verde" del resto
    alpha = np.clip(1.0 - (verde - 40.0) / 90.0, 0, 1)
    g2 = np.minimum(g, np.maximum(r, b) + 12)          # toglie l'alone verde dai bordi
    out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    return img.crop(img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())


def main():
    src, dst, modo = sys.argv[1], sys.argv[2], sys.argv[3]
    val = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    if modo == "--insegna":
        img = togli_verde(Image.open(src))
        W, H = 1024, 320                               # 3,2 m x 1 m: il riquadro dell'insegna nel gioco
        w = round(W * val / 3.2)
        h = round(img.height * w / img.width)
        if h > H:
            w, h = round(w * H / h), H
        img = img.resize((w, h), Image.LANCZOS)
        tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tela.paste(img, ((W - w) // 2, (H - h) // 2), img)
        img = tela
    elif modo == "--logo":
        img = togli_verde(Image.open(src))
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
