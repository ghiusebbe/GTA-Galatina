"""
Normal map delle texture del mondo (facciate, intonaci, pietra, strade, tetti), ricavate dalla luminosità:
scuro = incavato (finestre, fughe, crepe), chiaro = in rilievo (cornici, pietre). Escono come <nome>_n.png
accanto alla texture, con il .meta da normal map; SalentoMaterials le aggancia da sola.
Più la grana fine dell'intonaco (ambientCG Plaster001, CC0) come "dettaglio_intonaco_n" per le facciate.

    blender -b --python Tools/normal_map.py -- [<cartella con Plaster001_1K-JPG_NormalGL.jpg>]
"""
import os
import random
import re
import sys

import bpy
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Textures")
# texture e forza del rilievo
FORZA = {"facciata_": 3.0, "intonaco_": 1.5, "pietra_": 2.5, "tufo": 2.5, "basolato": 3.0,
         "asfalto": 1.5, "lastrico": 2.0, "muretto": 3.0, "muratura": 3.0, "cordolo": 2.0, "coppi_": 2.5, "pietrisco": 2.5,
         "sterrato": 1.5, "guaina": 1.5, "siepe": 2.5}


def leggi(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)   # righe dal basso, come le UV
    bpy.data.images.remove(img)
    return px


def salva(rgb, path):
    h, w, _ = rgb.shape
    img = bpy.data.images.new("n", w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = rgb
    img.pixels[:] = px.ravel()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def normali(px, forza):
    """Altezza = luminosità un po' sfocata; normale dalle differenze (con ripetizione ai bordi: le texture si ripetono)."""
    alt = px[..., 0] * 0.3 + px[..., 1] * 0.59 + px[..., 2] * 0.11
    for _ in range(2):
        alt = (alt + np.roll(alt, 1, 0) + np.roll(alt, -1, 0) + np.roll(alt, 1, 1) + np.roll(alt, -1, 1)) / 5
    dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * 0.5 * forza
    dy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * 0.5 * forza   # righe dal basso: +y = su (convenzione OpenGL)
    n = np.stack([-dx, -dy, np.ones_like(alt)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def meta(png):
    """.meta da normal map (copiato da quello di una texture vicina, con un guid nuovo)."""
    m = png + ".meta"
    if os.path.exists(m):
        return
    modello = open(os.path.join(TEX, "intonaco_calce.png.meta"), encoding="utf-8").read()
    rnd = random.Random(os.path.basename(png))
    testo = re.sub(r"guid: [0-9a-f]+", "guid: " + "%032x" % rnd.getrandbits(128), modello, count=1)
    testo = testo.replace("textureType: 0", "textureType: 1").replace("sRGBTexture: 1", "sRGBTexture: 0")
    open(m, "w", encoding="utf-8").write(testo)


def _verifica():
    # piano inclinato verso +x: la normale pende verso -x, y resta neutra
    px = np.zeros((8, 8, 4), dtype=np.float32)
    px[..., :3] = 0.5
    n = normali(px, 3.0)
    assert np.allclose(n, [0.5, 0.5, 1.0])
    px[3:5, 3:5, :3] = 1.0   # un rilievo al centro: a sinistra la normale guarda a sinistra
    n = normali(px, 3.0)
    assert n[4, 2, 0] < 0.5 < n[4, 5, 0]


def main():
    _verifica()
    for f in sorted(os.listdir(TEX)):
        if not f.endswith(".png") or f.endswith("_n.png") or f in ("asfalto_difetti.png", "muro_difetti.png"):
            continue
        nome = f[:-4]
        forza = next((v for k, v in FORZA.items() if nome.startswith(k)), None)
        if forza is None:
            continue
        out = os.path.join(TEX, nome + "_n.png")
        salva(normali(leggi(os.path.join(TEX, f)), forza), out)
        meta(out)
        print("normal map:", nome)

    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv:
        src = os.path.join(argv[0], "Plaster001_1K-JPG_NormalGL.jpg")
        px = leggi(src)[..., :3]
        h, w, _ = px.shape
        px = px.reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))   # 1024 -> 512
        out = os.path.join(TEX, "dettaglio_intonaco_n.png")
        salva(px, out)
        meta(out)
        print("dettaglio intonaco (ambientCG Plaster001, CC0)")


main()
