"""Trasforma le foto reali CC0 di Poly Haven (Tools/ref_textures/ph/*.jpg) nelle texture del gioco
in Assets/Salento/Resources/Salento/Textures/ (256 px, budget PS2), coerenti con la palette del Salento.

Sono le basi fotografiche che Tools/genera_texture_citta.py usa come fondo delle facciate e che
SalentoMaterials.cs carica per terreno, strade, pavimenti e muretti di tutti i 20 paesi.

Uso: blender -b --python Tools/prepara_texture_reali.py
     blender -b --python Tools/prepara_texture_reali.py -- --prova
"""
import os
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "ref_textures", "ph")
OUT = os.path.normpath(os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Textures"))

# nome di gioco -> (file Poly Haven, lato px, tinta media su palette o None, appiattisci_luce)
# le tinte sono allineate a SalentoMaterials.cs / genera_texture_citta.py
RICETTE = {
    # muri degli edifici (fondo delle facciate disegnate)
    "pietra_leccese":  ("sandstone_blocks_08.jpg",  256, (0.886, 0.745, 0.502), False),
    "tufo":            ("yellow_stone_wall.jpg",     256, (0.710, 0.600, 0.430), False),
    "intonaco_calce":  ("white_stucco_02.jpg",       256, (0.940, 0.925, 0.886), True),
    "intonaco_panna":  ("white_stucco_02.jpg",       256, (0.910, 0.860, 0.770), True),
    "intonaco_ocra":   ("white_stucco_02.jpg",       256, (0.870, 0.770, 0.590), True),
    # pavimentazioni
    "basolato":        ("rectangular_paving.jpg",    256, (0.780, 0.720, 0.600), False),
    "lastrico":        ("precast_stone_paving.jpg",  256, (0.760, 0.740, 0.700), False),
    # terreno, strade, verde, muretti a secco (SalentoMaterials.cs)
    "asfalto":         ("asphalt_02.jpg",            256, (0.235, 0.235, 0.240), False),
    "terra_rossa":     ("brown_mud_dry.jpg",         256, (0.560, 0.330, 0.210), False),
    "prato":           ("coast_sand_rocks_02.jpg",   256, (0.430, 0.480, 0.280), False),
    "muretto":         ("stacked_stone_wall.jpg",    256, (0.640, 0.600, 0.540), False),
}


def carica_rgb(path):
    im = bpy.data.images.load(path, check_existing=False)
    im.alpha_mode = "CHANNEL_PACKED"
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)
    bpy.data.images.remove(im)
    # per le immagini a 8 bit Blender da' i valori grezzi (gia' sRGB): nessuna conversione
    return np.clip(px[:, :, :3], 0.0, 1.0).copy()


def salva(arr, nome):
    h, w, _ = arr.shape
    rgba = np.concatenate([np.clip(arr, 0.0, 1.0), np.ones((h, w, 1), np.float32)], axis=2)
    im = bpy.data.images.new(nome, w, h, alpha=False)
    im.pixels[:] = rgba.ravel()
    im.file_format = "PNG"
    im.filepath_raw = os.path.join(OUT, nome + ".png")
    im.save()
    bpy.data.images.remove(im)


def box_blur(a, r):
    if r < 1:
        return a.copy()
    k = 2 * r + 1
    out = a
    for axis in (0, 1):
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        cs = np.cumsum(np.pad(out, pad, mode="reflect"), axis=axis)
        zero = np.zeros_like(np.take(cs, [0], axis=axis))
        cs = np.concatenate([zero, cs], axis=axis)
        n = a.shape[axis]
        out = (np.take(cs, range(k, k + n), axis=axis) - np.take(cs, range(0, n), axis=axis)) / k
    return out


def appiattisci_luce(img, raggio_frazione=0.3, limite=1.6):
    """Toglie eventuali gradienti di luce di fondo (per le foto piu' uniformi)."""
    h = img.shape[0]
    fondo = box_blur(img.mean(axis=2), max(1, int(h * raggio_frazione)))
    medio = float(fondo.mean())
    if medio < 1e-5:
        return img
    g = np.clip(medio / np.maximum(fondo, 1e-5), 1.0 / limite, limite)
    return np.clip(img * g[..., None], 0.0, 1.0)


def riduci(img, lato):
    """Riduzione per media di blocchi interi (antialiasing, nessuna dipendenza esterna)."""
    h, w, _ = img.shape
    fy, fx = h // lato, w // lato
    if fy < 1 or fx < 1:
        return img
    return img[: fy * lato, : fx * lato].reshape(lato, fy, lato, fx, 3).mean(axis=(1, 3))


def intona(img, tinta):
    """Riporta la media della texture alla tinta della palette, tenendo il contrasto della foto."""
    if tinta is None:
        return img
    media = img.reshape(-1, 3).mean(axis=0)
    return np.clip(img * (np.array(tinta, np.float32) / np.maximum(media, 1e-4))[None, None, :], 0.0, 1.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    fatte, mancanti = [], []
    for nome, (src, lato, tinta, luce) in RICETTE.items():
        p = os.path.join(PH, src)
        if not os.path.exists(p):
            mancanti.append(src)
            continue
        img = carica_rgb(p)
        if luce:
            img = appiattisci_luce(img)
        img = riduci(img, lato)
        img = intona(img, tinta)
        salva(img, nome)
        fatte.append(nome)
    print("Texture reali scritte:", ", ".join(fatte))
    if mancanti:
        print("MANCANO (scaricare da Poly Haven):", ", ".join(mancanti))


def _prova():
    assert riduci(np.ones((128, 128, 3), np.float32), 32).shape == (32, 32, 3)
    t = intona(np.full((8, 8, 3), 0.2, np.float32), (0.6, 0.6, 0.6))
    assert abs(float(t.mean()) - 0.6) < 1e-3, t.mean()
    v = np.linspace(0.2, 0.9, 64, dtype=np.float32)[:, None, None] * np.ones((64, 64, 3), np.float32)
    assert float(appiattisci_luce(v).std()) < float(v.std())
    # riduci deve mediare: blocco 2x2 -> 1 pixel con la media
    a = np.zeros((4, 4, 3), np.float32); a[::2, ::2] = 1.0
    assert abs(float(riduci(a, 2).mean()) - 0.25) < 1e-6
    print("prove ok")


if __name__ == "__main__":
    import sys
    _prova() if "--prova" in sys.argv else main()
