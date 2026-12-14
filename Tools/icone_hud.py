"""Prepara le icone delle armi dell'HUD da disegni CC0 (non le disegna: le ritaglia, le porta a 128 px e aggiunge
un bordo chiaro perché si leggano sul gioco). Uso:
  blender -b --python Tools/icone_hud.py -- <cartella sorgenti> <cartella uscita>
Sorgenti: "10 pixel weapons" di pixelmannen (opengameart.org/content/10-pixel-weapons-0, CC0) e
"Gray Fist" da openclipart.org/detail/318615 (CC0)."""
import sys, os, bpy, numpy as np

src, out = sys.argv[sys.argv.index("--") + 1:][:2]
ICONE = {0: "fist_318615.png", 336: "pix/Baseballbat.png", 346: "pix/ColtPixel.png", 350: "pix/Shotgun.png",
         352: "pix/Mp5Pixel.png", 357: "pix/HuntingRifle.png"}
L, DENTRO, BORDO = 128, 112, 2

def carica(p):
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    return a

def dilata(m, r):
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                o = np.maximum(o, np.roll(np.roll(m, dy, 0), dx, 1))
    return o

for arma, nome in ICONE.items():
    a = carica(os.path.join(src, nome))
    ys, xs = np.where(a[..., 3] > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = a.shape[:2]
    k = DENTRO / max(h, w)
    nh, nw = max(1, round(h * k)), max(1, round(w * k))
    # riduzione a media di blocchi (i disegni sono più grandi dell'icona)
    yy = (np.arange(nh) + 0.5) / k; xx = (np.arange(nw) + 0.5) / k
    piccolo = a[np.clip(yy.astype(int), 0, h - 1)][:, np.clip(xx.astype(int), 0, w - 1)]
    tela = np.zeros((L, L, 4), np.float32)
    y0, x0 = (L - nh) // 2, (L - nw) // 2
    tela[y0:y0 + nh, x0:x0 + nw] = piccolo
    alfa = tela[..., 3]
    largo = dilata(alfa, BORDO)
    esce = np.zeros_like(tela)
    esce[..., :3] = 0.93
    esce[..., 3] = largo
    esce[..., :3] = esce[..., :3] * (1 - alfa[..., None]) + tela[..., :3] * alfa[..., None]
    im = bpy.data.images.new(f"arma_{arma}", L, L, alpha=True)
    im.pixels = esce.ravel()
    im.filepath_raw = os.path.join(out, f"arma_{arma}.png")
    im.file_format = 'PNG'
    im.save()
    print("fatta", arma, nome, f"{w}x{h}")
