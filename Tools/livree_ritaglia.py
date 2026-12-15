"""Ritaglia il foglio dipinto da Nano Banana (fatto da Tools/livree_viste.py) e rimette ogni vista alla misura
esatta del modello, pronta per la livrea 'dipinto' di Modelli/veicoli_esterni.json.
Uso (Pillow + numpy):  python3 Tools/livree_ritaglia.py <cartella_viste> <foglio_dipinto.png|jpg> [<uscita>]
Esce: <uscita>/dipinto_<id>_{sinistra,destra,sopra}.png e dipinto_<id>_viste.json (uscita = Modelli/veicoli_esterni)."""
import json, os, shutil, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bbox(m):
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def main(cartella, dipinto, out):
    info = json.load(open(os.path.join(cartella, "foglio.json")))
    fo = Image.open(dipinto).convert("RGB")
    F = np.asarray(fo).astype(np.float32)
    sx, sy = fo.width / info["size"][0], fo.height / info["size"][1]
    fatti = set()
    for k, (x, y, w, h) in info["pos"].items():
        i, v = k.split("_")
        A = np.asarray(Image.open(os.path.join(cartella, f"{i}_{v}.png")).convert("RGBA"))[..., 3] > 128
        mg = 20                                   # margine attorno alla vista, ma non sopra (lì c'è il titolo)
        X0, Y0 = int((x - mg) * sx), int((y - 5) * sy)
        X1, Y1 = int((x + w + mg) * sx), int((y + h + mg) * sy)
        c = F[Y0:Y1, X0:X1]
        sag = np.abs(c - np.array(info.get("fondo", (208, 208, 208)))).max(-1) > 22   # fogli vecchi: grigio 208
        sag &= (sag.sum(0)[None, :] > 2) & (sag.sum(1)[:, None] > 2)
        a, b = bbox(A), bbox(sag)
        kx, ky = (b[2] - b[0]) / (a[2] - a[0]), (b[3] - b[1]) / (a[3] - a[1])
        H, W = A.shape
        yy, xx = np.mgrid[0:H, 0:W]
        px = np.clip(b[0] + (xx - a[0] + 0.5) * kx, 0, c.shape[1] - 1).astype(int)
        py = np.clip(b[1] + (yy - a[1] + 0.5) * ky, 0, c.shape[0] - 1).astype(int)
        col = c[py, px]
        dentro = A.copy()                         # fuori dalla sagoma: allargo i colori vicini (bordi puliti)
        for _ in range(40):
            if dentro.all():
                break
            n = np.zeros_like(col)
            cnt = np.zeros(dentro.shape)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                dd = np.roll(dentro, d, (0, 1))
                n += np.roll(col, d, (0, 1)) * dd[..., None]
                cnt += dd
            nuovi = (~dentro) & (cnt > 0)
            col[nuovi] = n[nuovi] / cnt[nuovi][:, None]
            dentro |= nuovi
        Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(os.path.join(out, f"dipinto_{i}_{v}.png"))
        print(f"{k}: scala {kx:.3f} x {ky:.3f}")
        if i not in fatti:
            shutil.copy(os.path.join(cartella, f"{i}_viste.json"), os.path.join(out, f"dipinto_{i}_viste.json"))
            fatti.add(i)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2] if len(a) > 2 else os.path.join(ROOT, "Modelli", "veicoli_esterni"))
