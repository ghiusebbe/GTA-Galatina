#!/usr/bin/env python3
"""
Texture disegnate per gli effetti particellari (nessuna foto, niente asset esterni):
  Assets/Salento/Resources/Salento/Effetti/fumo.png        16 fotogrammi (4x4) di sbuffo di fumo, RGBA, grigio chiaro:
                                                          il colore vero (bianco, grigio, nero) lo dà il particellare
  Assets/Salento/Resources/Salento/Effetti/fuoco.png       16 fotogrammi di lingua di fuoco, RGB su nero (additivo)
  Assets/Salento/Resources/Salento/Effetti/esplosione.png  16 fotogrammi di palla di fuoco che diventa fumo, RGBA
  Assets/Salento/Resources/Salento/Effetti/lampo.png       lampo di bocca dell'arma visto di fronte, RGB su nero
  Assets/Salento/Resources/Salento/Effetti/scintilla.png   puntino luminoso allungato (scintille, braci), RGB su nero
  Assets/Salento/Resources/Salento/Effetti/acqua.png       velo d'acqua di uno zampillo, che si ripete nei due versi (World/Fontana.cs), RGBA
  Assets/Salento/Resources/Salento/Effetti/cascata.png     acqua bianca che scende, che si ripete nei due versi (World/Cascata.cs), RGBA
  Assets/Salento/Resources/Salento/Effetti/goccia.png      goccia, RGBA
  Assets/Salento/Resources/Salento/Effetti/cerchio.png     cerchio che si allarga sull'acqua, RGBA
  Assets/Salento/Resources/Salento/Effetti/alone.png       chiarore di un faro sott'acqua, RGB su nero

Stile PS2: atlanti da 256 px (fotogrammi da 64 px), morbidi, pochi colori.
Uso:  python3 Tools/genera_effetti.py [--anteprima cartella]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Effetti")
F = 64          # lato di un fotogramma
N = 4           # fotogrammi per lato dell'atlante


# ---------------------------------------------------------------- rumore 3D (x, y, tempo)

def _value_noise3(shape, cells, rng):
    """Rumore a valori con interpolazione morbida; cells = celle per asse (x, y, t)."""
    cx, cy, ct = cells
    lat = rng.random((ct + 2, cy + 2, cx + 2)).astype(np.float32)
    T, H, W = shape
    t = np.linspace(0, ct, T, endpoint=False, dtype=np.float32)[:, None, None]
    y = np.linspace(0, cy, H, endpoint=False, dtype=np.float32)[None, :, None]
    x = np.linspace(0, cx, W, endpoint=False, dtype=np.float32)[None, None, :]
    t0, y0, x0 = t.astype(int), y.astype(int), x.astype(int)
    s = lambda v: v * v * (3 - 2 * v)
    ft, fy, fx = s(t - t0), s(y - y0), s(x - x0)

    def g(dt, dy, dx):
        return lat[t0 + dt, y0 + dy, x0 + dx]

    c00 = g(0, 0, 0) * (1 - fx) + g(0, 0, 1) * fx
    c01 = g(0, 1, 0) * (1 - fx) + g(0, 1, 1) * fx
    c10 = g(1, 0, 0) * (1 - fx) + g(1, 0, 1) * fx
    c11 = g(1, 1, 0) * (1 - fx) + g(1, 1, 1) * fx
    c0 = c00 * (1 - fy) + c01 * fy
    c1 = c10 * (1 - fy) + c11 * fy
    return c0 * (1 - ft) + c1 * ft


def fbm(shape, seed, base=(4, 4, 3), octaves=4):
    rng = np.random.default_rng(seed)
    tot = np.zeros(shape, np.float32)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        k = 2 ** o
        tot += amp * _value_noise3(shape, (base[0] * k, base[1] * k, base[2] * k), rng)
        norm += amp
        amp *= 0.5
    return tot / norm


def griglia():
    y, x = np.mgrid[0:F, 0:F].astype(np.float32)
    return (x + 0.5) / F * 2 - 1, (y + 0.5) / F * 2 - 1     # da -1 a 1, y verso il basso


def atlante(frames):
    """frames: lista di 16 array (F, F, C) in 0..1 -> immagine 256x256."""
    C = frames[0].shape[2]
    img = np.zeros((F * N, F * N, C), np.float32)
    for i, fr in enumerate(frames):
        r, c = divmod(i, N)
        img[r * F:(r + 1) * F, c * F:(c + 1) * F] = fr
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def rampa(v, stops):
    """Colore da una rampa: stops = [(posizione, (r,g,b)), ...] con posizioni crescenti in 0..1."""
    pos = np.array([s[0] for s in stops], np.float32)
    col = np.array([s[1] for s in stops], np.float32) / 255.0
    out = np.empty(v.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(v, pos, col[:, ch])
    return out


# ---------------------------------------------------------------- fumo

def fumo():
    X, Y = griglia()
    n = fbm((16, F, F), seed=11)
    d = fbm((16, F, F), seed=12, base=(3, 3, 2), octaves=2)          # deformazione del bordo
    frames = []
    for i in range(16):
        t = i / 15.0
        r = np.sqrt(X ** 2 + Y ** 2) + (d[i] - 0.5) * 0.9
        raggio = 0.55 + 0.35 * t                                   # lo sbuffo si allarga
        forma = np.clip((raggio - r) / 0.35, 0, 1)
        dens = forma * np.clip(n[i] * 1.8 - 0.15 - 0.3 * t, 0, 1)
        a = np.clip(dens * 2.0, 0, 1) * (1 - t) ** 0.6              # e si dirada
        # luce dall'alto: più chiaro sopra, ombra sotto e nelle zone dense
        luce = 0.74 + 0.22 * (-Y) - 0.55 * np.clip(n[i] - 0.45, 0, 1)   # grumi più scuri: volume
        g = np.clip(luce, 0.45, 1.0)
        frames.append(np.dstack([g, g, g * 0.98, a]))
    return atlante(frames)


# ---------------------------------------------------------------- fuoco

def fuoco():
    X, Y = griglia()
    # il rumore sale: lo si legge più in basso col passare del tempo
    big = fbm((16, F * 2, F), seed=21, base=(4, 8, 3))
    frames = []
    for i in range(16):
        off = int(i / 16 * F)
        n = big[i, F - off:2 * F - off]
        h = (1 - Y) / 2                                           # 0 in basso, 1 in alto
        x = X + (n - 0.5) * 0.7 * h                                # la punta ondeggia
        larg = 0.55 * (1 - h * 0.75)                               # più stretta in alto
        lato = np.exp(-(x / larg) ** 2)
        base = np.clip(h / 0.18, 0, 1)                             # sfuma anche sotto: le fiamme si sovrappongono
        calore = lato * base * (1.25 - h * 1.25) + (n - 0.5) * 1.3 * lato
        calore *= np.clip((0.97 - h) / 0.25, 0, 1)                 # mai toccare il bordo di sopra
        calore = np.clip(calore, 0, 1) ** 1.2
        col = rampa(np.clip(calore, 0, 1), [
            (0.00, (0, 0, 0)), (0.18, (90, 10, 0)), (0.40, (210, 60, 5)),
            (0.65, (255, 150, 30)), (0.85, (255, 220, 110)), (1.00, (255, 250, 220))])
        frames.append(col)
    return atlante(frames)


# ---------------------------------------------------------------- esplosione

def esplosione():
    X, Y = griglia()
    n = fbm((16, F, F), seed=31, base=(5, 5, 4))
    d = fbm((16, F, F), seed=32, base=(3, 3, 3), octaves=2)
    frames = []
    for i in range(16):
        t = i / 15.0
        r = np.sqrt(X ** 2 + (Y + 0.15 * t) ** 2) + (d[i] - 0.5) * 0.6
        raggio = 0.35 + 0.55 * (1 - (1 - t) ** 2.5)                # cresce in fretta e poi rallenta
        forma = np.clip((raggio - r) / 0.3, 0, 1)
        dens = forma * np.clip(n[i] * 1.5 - 0.1, 0, 1)
        # il fuoco si spegne dall'esterno verso l'interno e lascia fumo scuro
        fuocoa = np.clip(1.25 - t * 1.6 - r * 0.8 + (n[i] - 0.5), 0, 1)
        fiamma = rampa(fuocoa, [(0.0, (40, 30, 26)), (0.25, (150, 40, 5)), (0.55, (250, 120, 20)),
                                (0.8, (255, 210, 90)), (1.0, (255, 250, 210))])
        fumoc = 0.16 + 0.22 * np.clip(-Y * 0.5 + 0.5, 0, 1)        # nero fumo, un po' più chiaro sopra
        mix = np.clip(fuocoa * 2.2, 0, 1)[..., None]
        col = fiamma * mix + np.dstack([fumoc] * 3) * (1 - mix)
        a = np.clip(dens * 1.7, 0, 1) * np.clip((1 - t) * 1.6, 0, 1)
        frames.append(np.dstack([col, a]))
    return atlante(frames)


# ---------------------------------------------------------------- lampo e scintilla

def lampo():
    X, Y = griglia()
    r = np.sqrt(X ** 2 + Y ** 2)
    ang = np.arctan2(Y, X)
    raggi = np.abs(np.cos(ang * 2.5)) ** 6                          # 5 punte
    v = np.clip(1 - r / (0.35 + 0.6 * raggi), 0, 1) ** 1.6
    v = np.maximum(v, np.clip(1 - r / 0.3, 0, 1))
    col = rampa(v, [(0, (0, 0, 0)), (0.3, (200, 80, 10)), (0.6, (255, 190, 70)), (1, (255, 252, 230))])
    return (np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)


def scintilla():
    y, x = np.mgrid[0:32, 0:32].astype(np.float32)
    X, Y = (x + 0.5) / 32 * 2 - 1, (y + 0.5) / 32 * 2 - 1
    v = np.clip(1 - np.sqrt((X / 0.35) ** 2 + (Y / 0.95) ** 2), 0, 1) ** 1.5   # allungata in verticale
    col = rampa(v, [(0, (0, 0, 0)), (0.4, (255, 120, 20)), (1, (255, 245, 200))])
    return (np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- acqua

def _rumore_ripetuto(n, sx, sy, seed):
    """Rumore 0..1 senza giunte, allungato: sx, sy = grandezza delle macchie in pixel nei due versi."""
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    v = np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))) * np.exp(-2 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
    v = np.real(np.fft.ifft2(v))
    return np.clip(v / (v.std() * 5) + 0.5, 0, 1)


def acqua():
    n = 128
    fili = _rumore_ripetuto(n, 2.0, 11, 41)                         # filamenti lungo il getto
    grumi = _rumore_ripetuto(n, 3.0, 4.5, 42)                       # grumi e buchi
    a = np.clip((fili * 0.6 + grumi * 0.4 - 0.34) / 0.38, 0, 1)
    luci = np.clip((_rumore_ripetuto(n, 1.3, 3.0, 43) - 0.60) / 0.18, 0, 1)
    alfa = np.clip(0.16 + 0.62 * a + 0.4 * luci, 0, 1)
    v = 0.80 + 0.12 * fili + 0.25 * luci
    return (np.clip(np.dstack([v * 0.95, v * 0.99, v * 1.02, alfa]), 0, 1) * 255 + 0.5).astype(np.uint8)


def cascata():
    """Acqua bianca che scende (World/Cascata.cs): fili lunghi lungo la corrente, schiuma, buchi da cui si vede la roccia."""
    n = 256
    fili = _rumore_ripetuto(n, 1.6, 26, 51)
    grumi = _rumore_ripetuto(n, 5.0, 12, 52)
    bolle = _rumore_ripetuto(n, 1.4, 2.2, 53)
    a = np.clip((fili * 0.55 + grumi * 0.45 - 0.36) / 0.26, 0, 1)
    alfa = np.clip(0.30 + 0.66 * a + 0.20 * (bolle - 0.5), 0, 1)
    v = 0.70 + 0.26 * a + 0.16 * (bolle - 0.5)
    return (np.clip(np.dstack([v * 0.96, v, v * 1.02, alfa]), 0, 1) * 255 + 0.5).astype(np.uint8)


def _tondo(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return np.hypot((x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1)


def goccia():
    r = _tondo(32)
    return (np.dstack([np.ones_like(r)] * 3 + [np.clip((0.9 - r) / 0.5, 0, 1)]) * 255 + 0.5).astype(np.uint8)


def cerchio():
    r = _tondo(64)
    a = np.exp(-((r - 0.82) / 0.07) ** 2) + 0.45 * np.exp(-((r - 0.52) / 0.06) ** 2)
    return (np.dstack([np.ones_like(r)] * 3 + [np.clip(a, 0, 1) * (r < 0.98)]) * 255 + 0.5).astype(np.uint8)


def alone():
    r = _tondo(64)
    v = np.clip(1 - r, 0, 1) ** 2.2 * 0.75 + np.clip(1 - r / 0.28, 0, 1) ** 1.2 * 0.6
    return (np.clip(np.dstack([v, v, v]), 0, 1) * 255 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- anteprima

def anteprima(cartella, imgs):
    """GIF animata con i tre effetti in fila, su sfondo di cielo e su asfalto."""
    os.makedirs(cartella, exist_ok=True)
    S = 3                                                           # ingrandimento
    W, H = F * S * 3 + 40, F * S + 20
    fotogrammi = []
    for i in range(16):
        bg = np.zeros((H, W, 3), np.float32)
        bg[:] = np.linspace([0.55, 0.70, 0.86], [0.42, 0.42, 0.44], H)[:, None, :]   # cielo -> strada
        for k, nome in enumerate(("fumo", "fuoco", "esplosione")):
            a = imgs[nome]
            r, c = divmod(i, N)
            fr = a[r * F:(r + 1) * F, c * F:(c + 1) * F].astype(np.float32) / 255
            fr = np.kron(fr, np.ones((S, S, 1), np.float32))
            x0 = 10 + k * (F * S + 10)
            dst = bg[10:10 + F * S, x0:x0 + F * S]
            if nome == "fumo":
                tinta = np.array([0.35, 0.35, 0.37])                # fumo del motore, come nel gioco
                dst[:] = dst * (1 - fr[..., 3:]) + fr[..., :3] * tinta * fr[..., 3:]
            elif nome == "fuoco":
                dst[:] = np.clip(dst + fr[..., :3], 0, 1)           # additivo
            else:
                dst[:] = dst * (1 - fr[..., 3:]) + fr[..., :3] * fr[..., 3:]
        fotogrammi.append(Image.fromarray((bg * 255).astype(np.uint8)))
    p = os.path.join(cartella, "effetti_anteprima.gif")
    fotogrammi[0].save(p, save_all=True, append_images=fotogrammi[1:], duration=70, loop=0)
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    imgs = {"fumo": fumo(), "fuoco": fuoco(), "esplosione": esplosione()}
    Image.fromarray(imgs["fumo"], "RGBA").save(os.path.join(OUT, "fumo.png"))
    Image.fromarray(imgs["fuoco"], "RGB").save(os.path.join(OUT, "fuoco.png"))
    Image.fromarray(imgs["esplosione"], "RGBA").save(os.path.join(OUT, "esplosione.png"))
    Image.fromarray(lampo(), "RGB").save(os.path.join(OUT, "lampo.png"))
    Image.fromarray(scintilla(), "RGB").save(os.path.join(OUT, "scintilla.png"))
    Image.fromarray(alone(), "RGB").save(os.path.join(OUT, "alone.png"))
    for nome, f in (("acqua", acqua), ("cascata", cascata), ("goccia", goccia), ("cerchio", cerchio)):
        Image.fromarray(f(), "RGBA").save(os.path.join(OUT, nome + ".png"))
    print("scritte le texture in", os.path.normpath(OUT))
    if "--anteprima" in sys.argv:
        print("anteprima:", anteprima(sys.argv[sys.argv.index("--anteprima") + 1], imgs))


if __name__ == "__main__":
    main()
