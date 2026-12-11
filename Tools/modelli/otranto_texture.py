"""
Texture del Castello Aragonese di Otranto, ricavate da una foto vera del lato d'ingresso
(Tools/sorgenti/otranto/portale_ovest.jpg, vedi LEGGIMI.md lì accanto per autore e licenza).

    python3 Tools/modelli/otranto_texture.py        (serve Pillow + numpy; va bene anche il Python di Blender)

Scrive in Assets/Salento/Resources/Salento/Textures/:
    otr_muro.jpg     conci grigio-dorati della parte alta (ripetibile, 256 px = 6 m)
    otr_scarpa.jpg   muratura annerita e muschiata della scarpa (ripetibile, 256 px = 6 m)
    otr_pietra_chiara.jpg  conci chiari di portale, cornici e davanzali
    otr_stemma.jpg   stemma di Carlo V sopra il portale
"""
import os

import numpy as np
from PIL import Image, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
FOTO = os.path.join(RADICE, "Tools", "sorgenti", "otranto", "portale_ovest.jpg")
CALDO = (1.07, 1.0, 0.88)
OUT = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")


def ripetibile(im, lato=256, sfuma=0.22):
    """Rende il ritaglio ripetibile: toglie la luce a grandi chiazze e sfuma i bordi sulla copia traslata di mezzo lato."""
    im = im.resize((lato, lato), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    media = a.mean(axis=(0, 1))
    chiazze = np.asarray(im.filter(ImageFilter.GaussianBlur(lato * 0.18))).astype(np.float32)
    a = a - (chiazze - media) * 0.75
    b = np.roll(a, (lato // 2, lato // 2), axis=(0, 1))
    t = np.abs(np.linspace(-1, 1, lato, endpoint=False))          # 1 sui bordi, 0 al centro
    w = np.clip((t - (1 - 2 * sfuma)) / (2 * sfuma), 0, 1)
    w = np.maximum(w[None, :], w[:, None])[..., None]
    a = (a * (1 - w) + b * w) * np.array(CALDO, np.float32)   # la foto è sotto un cielo bianco: un filo più calda
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    foto = Image.open(FOTO).convert("RGB")
    os.makedirs(OUT, exist_ok=True)
    muro = ripetibile(foto.crop((560, 52, 850, 205)))
    a = np.asarray(muro).astype(np.float32)
    Image.fromarray(np.clip(a * 1.18, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "otr_muro.jpg"), quality=88)
    # pietra chiara di portale, cornici e davanzali: gli stessi conci, schiariti verso il crema della fascia dello stemma
    chiara = a * 0.42 + np.array((226, 216, 194), np.float32) * 0.58
    Image.fromarray(np.clip(chiara, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "otr_pietra_chiara.jpg"), quality=88)
    ripetibile(foto.crop((762, 598, 940, 706))).save(os.path.join(OUT, "otr_scarpa.jpg"), quality=88)
    foto.crop((388, 172, 524, 300)).resize((160, 150), Image.LANCZOS).save(os.path.join(OUT, "otr_stemma.jpg"), quality=90)
    print("texture del castello di Otranto scritte in", OUT)


if __name__ == "__main__":
    main()
