"""
Genera le texture procedurali coerenti con la palette del Salento per gli edifici secondari,
i vicoli e le terrazze di tutta la città (usate a runtime da SalentoMaterials.cs e OsmTownBuilder.cs):

  Assets/Salento/Resources/Salento/Textures/
    - pietra_leccese.png, tufo.png, intonaco_calce.png, intonaco_panna.png, intonaco_ocra.png
    - lastrico.png, basolato.png
    - con --varianti: facciata_<id>.png (piani sopra, 2 campate x 2 piani: nobile sotto, normale sopra)
      e facciata_pt_<id>.png (piano terra), id s1..s9 centri storici, r1..r6 case recenti; elenco in facciate.json

Uso (da Blender, non richiede PIL):
    blender -b --python Tools/genera_texture_citta.py
    blender -b --python Tools/genera_texture_citta.py -- --varianti   (facciate facciata_s*/r* + Resources/Salento/facciate.json)
"""
import math
import os
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Textures"))
os.makedirs(OUT, exist_ok=True)


def save_png(arr, filename):
    """arr: float32 (H, W, 3) con y=0 in basso (convenzione UV di OpenGL/Unity/Blender)."""
    h, w, _ = arr.shape
    rgba = np.concatenate([np.clip(arr, 0.0, 1.0), np.ones((h, w, 1), dtype=np.float32)], axis=2)
    im = bpy.data.images.new(filename, w, h, alpha=False)
    im.pixels[:] = rgba.ravel()
    im.file_format = "PNG"
    im.filepath_raw = os.path.join(OUT, filename)
    im.save()
    bpy.data.images.remove(im)


def seamless_noise(h, w, gh, gw, rng):
    """Rumore morbido periodico (interpolazione bilineare su griglia gh x gw)."""
    grid = rng.uniform(-1.0, 1.0, (gh, gw)).astype(np.float32)
    ys = np.linspace(0, gh, h, endpoint=False)
    xs = np.linspace(0, gw, w, endpoint=False)
    y0 = np.floor(ys).astype(int) % gh
    x0 = np.floor(xs).astype(int) % gw
    y1 = (y0 + 1) % gh
    x1 = (x0 + 1) % gw
    fy = (ys - np.floor(ys)).astype(np.float32)[:, None]
    fx = (xs - np.floor(xs)).astype(np.float32)[None, :]
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    c00 = grid[y0[:, None], x0[None, :]]
    c10 = grid[y0[:, None], x1[None, :]]
    c01 = grid[y1[:, None], x0[None, :]]
    c11 = grid[y1[:, None], x1[None, :]]
    return (c00 * (1 - fx) + c10 * fx) * (1 - fy) + (c01 * (1 - fx) + c11 * fx) * fy


def plaster(h, w, base_rgb, rng, stain_amp=0.055):
    t = np.ones((h, w, 3), dtype=np.float32) * np.array(base_rgb, dtype=np.float32)
    n1 = seamless_noise(h, w, 6, 6, rng) * stain_amp
    n2 = seamless_noise(h, w, 24, 24, rng) * (stain_amp * 0.45)
    grain = rng.uniform(-0.015, 0.015, (h, w)).astype(np.float32)
    return np.clip(t * (1.0 + n1 + n2 + grain)[..., None], 0.0, 1.0)


def stone_blocks(h, w, base_rgb, courses, per_row, rng, jitter=0.065, joint=0.80):
    y, x = np.mgrid[0:h, 0:w]
    course = (y * courses) // h
    xo = (x + (course % 2) * (w // (2 * per_row)) + course * 31) % w
    block = (xo * per_row) // w
    tone = 1.0 + rng.uniform(-jitter, jitter * 0.85, (courses, per_row)).astype(np.float32)[course, block]
    n_soft = seamless_noise(h, w, 8, 8, rng) * 0.045
    grain = rng.uniform(-0.018, 0.018, (h, w)).astype(np.float32)
    t = np.ones((h, w, 3), dtype=np.float32) * np.array(base_rgb, dtype=np.float32)
    t *= (tone + n_soft + grain)[..., None]
    # fughe orizzontali e verticali + leggera luce sullo spigolo superiore del concio
    jy = (y * courses) % h
    jx = (xo * per_row) % w
    t[(jy < courses * 1.3) | (jx < per_row * 1.3)] *= joint
    t[(jy >= courses * 1.3) & (jy < courses * 2.4)] *= 1.05
    return np.clip(t, 0.0, 1.0)


def tufo_wall(h, w, rng):
    t = stone_blocks(h, w, (0.71, 0.60, 0.43), 8, 4, rng, jitter=0.08, joint=0.76)
    pores = rng.random((h, w)) < 0.045
    t[pores] *= 0.72
    return np.clip(t, 0.0, 1.0)


# ---- primitive 2D per disegnare finestre, persiane, portoni e cornici ---------------
STONE = np.array((0.88, 0.76, 0.54), dtype=np.float32)
STONE_HI = np.array((0.94, 0.85, 0.66), dtype=np.float32)
STONE_SH = np.array((0.64, 0.54, 0.38), dtype=np.float32)
SHUTTER_G = np.array((0.22, 0.39, 0.34), dtype=np.float32)
SHUTTER_B = np.array((0.40, 0.28, 0.18), dtype=np.float32)
WOOD = np.array((0.46, 0.32, 0.20), dtype=np.float32)
GLASS = np.array((0.15, 0.21, 0.27), dtype=np.float32)
IRON = np.array((0.18, 0.19, 0.21), dtype=np.float32)


# sporgenze da cui cola l'acqua piovana (x0, x1, y): le riempiono i disegni, le consuma invecchia()
COLATURE = []
# finestre, porte e ringhiere disegnate (in px della fascia): il gioco ci mette sopra i pezzi 3D del kit
# (Tools/modelli/kit_facciate.py), così da vicino hanno rilievo e da lontano resta il disegno
ELEMENTI = []
KIT = {}


def _rgb(c):
    return [round(float(x), 2) for x in c]


def registra(**spec):
    """Elemento disegnato -> pezzo del kit (stesso spec = stesso modello 3D)."""
    cx, y0 = spec.pop("cx"), spec.pop("y0")
    for k, v in list(spec.items()):
        if isinstance(v, (np.ndarray, tuple, list)):
            spec[k] = _rgb(v)
        elif isinstance(v, (float, np.floating)):
            spec[k] = round(float(v), 2)
        elif isinstance(v, (np.integer,)):
            spec[k] = int(v)
    import hashlib, json as _j
    nome = "kit_" + spec["t"] + "_" + hashlib.md5(_j.dumps(spec, sort_keys=True).encode()).hexdigest()[:8]
    KIT[nome] = spec
    ELEMENTI.append({"k": nome, "u": round(cx / 512.0, 4), "v": round(y0 / 256.0, 4)})


def prendi_elementi():
    out = list(ELEMENTI)
    ELEMENTI.clear()
    return out


def fill_rect(img, x0, y0, x1, y1, col):
    h, w, _ = img.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = col


def mult_rect(img, x0, y0, x1, y1, factor):
    h, w, _ = img.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] *= factor


def draw_shutter_leaf(img, x0, y0, x1, y1, col):
    fill_rect(img, x0, y0, x1, y1, col)
    # bordo del telaio della persiana
    fill_rect(img, x0, y0, x1, y0 + 5, col * 0.85)
    fill_rect(img, x0, y1 - 5, x1, y1, col * 1.12)
    fill_rect(img, x0, y0, x0 + 4, y1, col * 0.85)
    fill_rect(img, x1 - 4, y0, x1, y1, col * 0.85)
    # stecche orizzontali
    for sy in range(int(y0) + 8, int(y1) - 6, 7):
        fill_rect(img, x0 + 5, sy, x1 - 5, sy + 2, col * 0.58)
        fill_rect(img, x0 + 5, sy + 2, x1 - 5, sy + 4, col * 1.16)
    # traversa centrale
    ym = (y0 + y1) // 2
    fill_rect(img, x0 + 2, ym - 3, x1 - 2, ym + 3, col * 0.92)


def draw_glass_pane(img, x0, y0, x1, y1):
    h, w, _ = img.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    grad = 0.78 + 0.42 * (yy - y0) / max(1, (y1 - y0))
    pane = GLASS[None, None, :] * grad[..., None]
    # riflesso del cielo morbido in alto, tenda chiara dietro il vetro in una finestra su due
    pane += (0.05 * np.clip((yy - y0) / max(1, (y1 - y0)) - 0.4, 0, 1))[..., None]
    if (x0 * 7 + y0 * 3) % 5 < 3:
        tenda = (yy - y0) < (y1 - y0) * float(0.45 + ((x0 + y0) % 7) * 0.05)
        pieghe = 0.9 + 0.1 * np.sin((xx - x0) * 0.9)
        pane[tenda] = (np.array((0.62, 0.60, 0.55)) * pieghe[tenda][:, None]) * 0.85
    img[y0:y1, x0:x1] = np.clip(pane, 0.0, 1.0)
    # montanti del serramento interno
    xm, ym = (x0 + x1) // 2, (y0 + y1) // 2
    fill_rect(img, xm - 2, y0, xm + 2, y1, (0.28, 0.25, 0.22))
    fill_rect(img, x0, ym - 2, x1, ym + 2, (0.28, 0.25, 0.22))


def draw_window(img, cx, y0, y1, hw, shutter_col, open_shutters=False, arched=False, grille=False):
    registra(t="finestra", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=shutter_col, aperta=bool(open_shutters),
             arco=bool(arched), grata=bool(grille))
    # ombra portata leggera sotto davanzale e architrave
    mult_rect(img, cx - hw - 14, y0 - 14, cx + hw + 14, y0 - 4, 0.76)
    mult_rect(img, cx - hw - 12, y1 - 2, cx + hw + 12, y1 + 8, 0.80)
    # cornice in pietra leccese
    fill_rect(img, cx - hw - 10, y0, cx + hw + 10, y1 + 6, STONE)
    fill_rect(img, cx - hw - 16, y0 - 7, cx + hw + 16, y0 + 2, STONE_HI)    # davanzale
    fill_rect(img, cx - hw - 16, y0 - 9, cx + hw + 16, y0 - 6, STONE_SH)
    fill_rect(img, cx - hw - 15, y1 + 4, cx + hw + 15, y1 + 14, STONE_HI)   # architrave
    fill_rect(img, cx - hw - 15, y1 + 1, cx + hw + 15, y1 + 5, STONE_SH)
    COLATURE.append((cx - hw - 16, cx + hw + 16, y0 - 9))
    if arched:
        # leggero timpano/lunetta in pietra sopra l'architrave
        yy, xx = np.mgrid[int(y1 + 10):min(img.shape[0], int(y1 + 28)), max(0, int(cx - hw - 8)):min(img.shape[1], int(cx + hw + 8))]
        r2 = ((xx - cx) / max(1, hw + 6)) ** 2 + ((yy - (y1 + 10)) / 16.0) ** 2
        mask = r2 <= 1.0
        patch = img[int(y1 + 10):min(img.shape[0], int(y1 + 28)), max(0, int(cx - hw - 8)):min(img.shape[1], int(cx + hw + 8))]
        patch[mask] = STONE
        patch[(r2 <= 1.0) & (r2 > 0.76)] = STONE_HI

    if open_shutters:
        # vetro scuro al centro + ante aperte ai lati
        draw_glass_pane(img, cx - hw, y0 + 2, cx + hw, y1)
        leaf_w = hw - 2
        draw_shutter_leaf(img, cx - hw - 10 - leaf_w, y0 + 2, cx - hw - 10, y1, shutter_col)
        draw_shutter_leaf(img, cx + hw + 10, y0 + 2, cx + hw + 10 + leaf_w, y1, shutter_col)
    else:
        # persiane chiuse a doppia anta
        draw_shutter_leaf(img, cx - hw, y0 + 2, cx - 2, y1, shutter_col)
        draw_shutter_leaf(img, cx + 2, y0 + 2, cx + hw, y1, shutter_col)
        fill_rect(img, cx - 2, y0 + 2, cx + 2, y1, shutter_col * 0.45)

    # vano incassato: ombra dell'architrave sulle persiane/vetro e del lato sinistro
    mult_rect(img, cx - hw, y1 - 10, cx + hw, y1, 0.62)
    mult_rect(img, cx - hw, y0 + 2, cx - hw + 5, y1 - 10, 0.8)

    if grille:
        # inferriata al piano terra
        for gx in range(int(cx - hw + 8), int(cx + hw), 12):
            fill_rect(img, gx, y0 + 2, gx + 2, y1, IRON)
        for gy in (y0 + (y1 - y0) // 3, y0 + 2 * (y1 - y0) // 3):
            fill_rect(img, cx - hw, gy, cx + hw, gy + 2, IRON)


def draw_door(img, cx, y0, y1, hw, wood_col):
    """Portone salentino ad arco in pietra leccese con battenti a pannelli e lunetta con grata."""
    registra(t="portone", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=wood_col)
    z_imp = y0 + int((y1 - y0) * 0.72)
    # stipiti in pietra
    fill_rect(img, cx - hw - 14, y0, cx + hw + 14, z_imp + 4, STONE)
    fill_rect(img, cx - hw - 16, z_imp, cx + hw + 16, z_imp + 7, STONE_HI)  # imposte
    # arco superiore in pietra
    h_im, w_im, _ = img.shape
    ry = int((y1 - z_imp) * 1.18)
    y_top = min(h_im, z_imp + ry + 4)
    x_l, x_r = max(0, cx - hw - 18), min(w_im, cx + hw + 18)
    yy, xx = np.mgrid[z_imp:y_top, x_l:x_r]
    ro = ((xx - cx) / (hw + 14.0)) ** 2 + ((yy - z_imp) / max(1.0, float(ry))) ** 2
    ri = ((xx - cx) / max(1.0, float(hw))) ** 2 + ((yy - z_imp) / max(1.0, float(ry - 14))) ** 2
    sub = img[z_imp:y_top, x_l:x_r]
    sub[ro <= 1.0] = STONE
    sub[(ro <= 1.0) & (ro > 0.85)] = STONE_HI
    sub[ri <= 1.0] = (0.09, 0.09, 0.11)  # fondo buio lunetta
    # raggiera in ferro nella lunetta
    ang = np.arctan2(yy - z_imp, xx - cx)
    spokes = (ri <= 1.0) & ((np.abs(np.sin(ang * 4)) < 0.08) | ((ri > 0.30) & (ri < 0.38)))
    sub[spokes] = IRON
    # chiave di volta
    fill_rect(img, cx - 7, z_imp + ry - 15, cx + 7, z_imp + ry + 2, STONE_HI)

    # battenti in legno con specchiature in rilievo
    fill_rect(img, cx - hw, y0, cx + hw, z_imp, wood_col)
    fill_rect(img, cx - 2, y0, cx + 2, z_imp, wood_col * 0.45)
    for sx in (-1, 1):
        px0 = cx - hw + 8 if sx == -1 else cx + 6
        px1 = cx - 6 if sx == -1 else cx + hw - 8
        for py0, py1 in ((y0 + 12, y0 + 68), (y0 + 80, z_imp - 12)):
            fill_rect(img, px0, py0, px1, py1, wood_col * 0.78)
            fill_rect(img, px0 + 4, py0 + 4, px1 - 4, py1 - 4, wood_col * 1.12)
    # maniglia in bronzo + gradino in pietra alla soglia
    fill_rect(img, cx + 6, y0 + 62, cx + 11, y0 + 78, (0.28, 0.22, 0.14))
    fill_rect(img, cx - hw - 16, y0, cx + hw + 16, y0 + 9, STONE_SH)


def make_upper_facade(bg_fn, shutter_col, arched, seed):
    """2 campate (7.6 m x 3.7 m) -> 512x256: due finestre con leggera varietà + marcapiano in alto."""
    rng = np.random.default_rng(seed)
    H, W = 256, 512
    img = bg_fn(H, W, rng)
    # fascia marcapiano in pietra in cima al piano + leggera ombra sotto
    fill_rect(img, 0, H - 14, W, H, STONE)
    fill_rect(img, 0, H - 16, W, H - 14, STONE_SH)
    mult_rect(img, 0, H - 24, W, H - 16, 0.86)
    # due finestre (una chiusa, una con persiane aperte sul vetro per rendere la via viva!)
    draw_window(img, 128, 62, 206, 36, shutter_col, open_shutters=False, arched=arched)
    draw_window(img, 384, 62, 206, 36, shutter_col, open_shutters=True, arched=arched)
    return img


def load_base(name, h, w, scale=1):
    """Carica una texture fotografica da OUT/<name>.png (generata da prepara_texture_reali.py)
    e la piastrella senza cuciture fino a (h, w). Ritorna None se il file non esiste."""
    p = os.path.join(OUT, name + ".png")
    if not os.path.exists(p):
        return None
    im = bpy.data.images.load(p, check_existing=False)
    im.alpha_mode = "CHANNEL_PACKED"
    bw, bh = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(bh, bw, im.channels)[:, :, :3].copy()
    bpy.data.images.remove(im)
    if scale > 1:
        nh, nw = max(1, bh // scale), max(1, bw // scale)
        px = px[: nh * scale, : nw * scale].reshape(nh, scale, nw, scale, 3).mean(axis=(1, 3))
        bh, bw = nh, nw
    ry = (h + bh - 1) // bh
    rx = (w + bw - 1) // bw
    return np.clip(np.tile(px, (ry, rx, 1))[:h, :w], 0.0, 1.0)


def make_ground_facade(bg_fn, shutter_col, wood_col, arched, seed, zoc_fn=None):
    """Piano terra (7.6 m x 3.7 m) -> 512x256: zoccolo in tufo, portone ad arco + finestra con inferriata."""
    rng = np.random.default_rng(seed)
    H, W = 256, 512
    img = bg_fn(H, W, rng)
    # zoccolo in carparo/tufo (0..0.9 m -> 62 px) con leggera sporcatura da strada alla base
    zoc = zoc_fn(64, W, rng) if zoc_fn is not None else tufo_wall(64, W, rng)
    img[0:64, :] = zoc
    fill_rect(img, 0, 62, W, 67, STONE_HI)
    mult_rect(img, 0, 0, W, 14, 0.82)
    # marcapiano in cima al piano terra
    fill_rect(img, 0, H - 16, W, H, STONE)
    fill_rect(img, 0, H - 18, W, H - 16, STONE_SH)
    mult_rect(img, 0, H - 26, W, H - 18, 0.85)
    # sinistra: portone salentino ad arco; destra: finestra con persiane e inferriata
    draw_door(img, 128, 0, 198, 44, wood_col)
    draw_window(img, 384, 82, 204, 36, shutter_col, open_shutters=False, arched=arched, grille=True)
    return img


def main(force_procedural=False):
    rng = np.random.default_rng(42)

    # 1. Materiali base senza finestre: se ci sono gia' le foto CC0 di prepara_texture_reali.py le conserva
    base_specs = [
        ("pietra_leccese.png", lambda: stone_blocks(256, 256, (0.886, 0.745, 0.502), 12, 5, rng, 0.06, 0.84)),
        ("tufo.png",           lambda: tufo_wall(256, 256, rng)),
        ("intonaco_calce.png", lambda: plaster(256, 256, (0.94, 0.925, 0.886), rng, 0.045)),
        ("intonaco_panna.png", lambda: plaster(256, 256, (0.91, 0.86, 0.77), rng, 0.055)),
        ("intonaco_ocra.png",  lambda: plaster(256, 256, (0.87, 0.77, 0.59), rng, 0.06)),
        ("lastrico.png",       lambda: stone_blocks(256, 256, (0.76, 0.74, 0.70), 6, 6, rng, 0.05, 0.82)),
        ("basolato.png",       lambda: stone_blocks(256, 256, (0.78, 0.72, 0.60), 8, 4, rng, 0.08, 0.73)),
    ]
    kept = 0
    for fname, fn in base_specs:
        if force_procedural or not os.path.exists(os.path.join(OUT, fname)):
            save_png(fn(), fname)
        else:
            kept += 1

    def bg_or(base_name, fallback_fn, scale=1):
        def _bg(h, w, r):
            if not force_procedural:
                real = load_base(base_name, h, w, scale=scale)
                if real is not None:
                    return real
            return fallback_fn(h, w, r)
        return _bg

    # le facciate con finestre sono in varianti() (--varianti)

    print(f"Generate facciate citta in {OUT} (basi fotografiche mantenute: {kept}/{len(base_specs)})")




# ---- varianti: tante facciate diverse (centri storici e case recenti) ---------------------------------
# Ogni stile: piano terra 512x256 (2 campate x 1 piano da 3.8 m), anche "vecchio" (_v: umidità alta, salnitro,
# intonaco sbriciolato), e piani superiori 512x1024 in 4 fasce da 3.8 m: piano nobile, due piani normali diversi,
# ultimo piano (il gioco sceglie la fascia per piano, vedi OsmTownBuilder.BuildSalentoBuilding).
# Il portone del piano terra resta a u = 0.25 (x = 128): lì il gioco mette portoni e serrande 3D.
COLORI = {
    "calce": (0.94, 0.925, 0.886), "panna": (0.91, 0.86, 0.77), "ocra": (0.87, 0.77, 0.59),
    # tinte sbiadite dal sole come sulle case vere (prima giallo, rosa e celeste erano da cartolina ligure)
    "giallo": (0.90, 0.81, 0.62), "rosa": (0.88, 0.79, 0.73), "grigio": (0.80, 0.79, 0.76),
    "celeste": (0.84, 0.86, 0.85),
}
PERSIANE = {
    "verde": SHUTTER_G, "marrone": SHUTTER_B, "grigio": np.array((0.52, 0.55, 0.54), dtype=np.float32),
    "azzurro": np.array((0.33, 0.48, 0.58), dtype=np.float32), "avorio": np.array((0.84, 0.81, 0.72), dtype=np.float32),
    "bordeaux": np.array((0.42, 0.16, 0.14), dtype=np.float32),
}
# id: (colore, persiane, finestra piano nobile, finestra piani sopra, portone, marcapiano)
STILI_STORICI = {
    "s1": ("calce", "verde", "portafinestra", "finestra", "arco", True),
    "s2": ("panna", "marrone", "arco", "arco", "arco", True),
    "s3": ("ocra", "verde", "portafinestra", "arco", "rettangolare", True),
    "s4": ("giallo", "grigio", "finestra", "finestra", "arco", False),
    "s5": ("rosa", "verde", "portafinestra", "finestra", "rettangolare", True),
    "s6": ("pietra", "marrone", "arco", "arco", "arco", True),
    "s7": ("grigio", "azzurro", "portafinestra", "finestra", "rettangolare", False),
    "s8": ("celeste", "avorio", "finestra", "finestra", "arco", True),
    "s9": ("calce", "bordeaux", "arco", "finestra", "rettangolare", False),
    # centro storico di Galatina: palazzi signorili col piano terra a bugnato in pietra leccese,
    # case vecchie con l'intonaco caduto e il tufo a vista, palazzo tutto in pietra
    "s10": ("calce", "verde", "portafinestra", "finestra", "arco", True, "bugnato"),
    "s11": ("panna", "marrone", "arco", "finestra", "arco", True, "bugnato"),
    "s12": ("calce", "verde", "finestra", "finestra", "arco", False, "tufo"),
    "s13": ("ocra", "bordeaux", "portafinestra", "arco", "rettangolare", True, "tufo"),
    "s14": ("pietra", "verde", "portafinestra", "arco", "arco", True, "bugnato"),
    # case del centro storico lasciate andare: "rudere" = intonaco caduto a grandi pezzi e muffa,
    # "strati" = sotto la tinta nuova si vedono le vecchie, "muratura" = conci di tufo a vista, mai intonacati
    "s15": ("calce", "marrone", "finestra", "arco", "arco", False, "rudere"),
    "s16": ("ocra", "verde", "arco", "finestra", "rettangolare", True, "strati"),
    "s17": ("rosa", "grigio", "portafinestra", "finestra", "arco", True, "tufo"),
    "s18": ("muratura", "marrone", "finestra", "finestra", "rettangolare", False, "muratura"),
    "s19": ("panna", "verde", "portafinestra", "arco", "arco", True, "bugnato"),
    "s20": ("giallo", "marrone", "finestra", "arco", "arco", True, "rudere"),
    "s21": ("celeste", "bordeaux", "finestra", "finestra", "rettangolare", False, "strati"),
    "s22": ("muratura", "azzurro", "arco", "arco", "arco", False, "muratura"),
}
# id: (colore, tapparelle, telaio)
STILI_RECENTI = {
    "r1": ("calce", (0.80, 0.80, 0.78), (0.92, 0.92, 0.90)),
    "r2": ("panna", (0.74, 0.66, 0.52), (0.40, 0.30, 0.22)),
    "r3": ("giallo", (0.62, 0.63, 0.62), (0.92, 0.92, 0.90)),
    "r4": ("rosa", (0.90, 0.88, 0.84), (0.92, 0.92, 0.90)),
    "r5": ("grigio", (0.40, 0.41, 0.42), (0.30, 0.31, 0.33)),
    "r6": ("ocra", (0.74, 0.66, 0.52), (0.55, 0.42, 0.30)),
}


def tinta(colore, rng):
    """Sfondo d'intonaco: la foto della calce ricolorata (resta la grana vera), o il procedurale."""
    def _bg(h, w, r):
        if colore == "muratura":
            return muratura(h, w, r)
        if colore == "pietra":
            real = load_base("pietra_leccese", h, w)
            return real if real is not None else stone_blocks(h, w, (0.886, 0.745, 0.502), 10, 8, r, 0.06, 0.84)
        base = load_base("intonaco_calce", h, w)
        if base is None:
            return plaster(h, w, COLORI[colore], r, 0.05)
        return np.clip(base / base.reshape(-1, 3).mean(axis=0) * np.array(COLORI[colore], dtype=np.float32), 0, 1)
    return _bg


def frattale(H, W, rng, base=4, ottave=6, persistenza=0.55):
    """Rumore frattale periodico (fbm): somma di ottave sempre più fini, -1..1 circa. Dà bordi frastagliati e
    'filigrane' come le macchie vere, non le chiazze tonde del rumore semplice."""
    tot = np.zeros((H, W), dtype=np.float32)
    amp, norm = 1.0, 0.0
    gh = max(2, round(base * H / W)) if W >= H else base
    gw = base if W >= H else max(2, round(base * W / H))
    for _ in range(ottave):
        tot += amp * seamless_noise(H, W, min(gh, H), min(gw, W), rng)
        norm += amp
        amp *= persistenza
        gh, gw = gh * 2, gw * 2
    return tot / norm * 1.6


def venature(H, W, rng, base=6):
    """Filigrana di venature sottili (rumore 'a creste'): sporco che segue le microfessure dell'intonaco."""
    n = frattale(H, W, rng, base, 5, 0.5)
    return np.clip(1.0 - np.abs(n) * 6.0, 0, 1) ** 3


def bolle(img, rng, H, W, xx, yy, piatto, zone, quante, grandi):
    """Intonaco che si gonfia per l'umidità e si sfoglia: in ogni zona un gruppo di bolle storte che si fondono.
    Dove è già caduto resta una scaglia frastagliata sul tufo; attorno l'intonaco ancora gonfio (luce sopra,
    ombra sotto) e qualche bolla intatta."""
    buchi = np.zeros((H, W), dtype=bool)
    gonfio = np.zeros((H, W), dtype=np.float32)
    frast = frattale(H, W, rng, 10, 5, 0.65)
    for _ in range(quante):
        zx, zy = zone[int(rng.integers(len(zone)))]
        gx = rng.uniform(0, W) if zx is None else zx + rng.normal(0, 25)
        gy = rng.uniform(H * 0.1, H * 0.9) if zy is None else zy - abs(rng.normal(0, 18))
        for _ in range(int(rng.integers(2, 6))):
            cx, cy = gx + rng.normal(0, 10), gy + rng.normal(0, 6)
            rx = rng.uniform(4, 12) * (1.7 if rng.random() < grandi else 1.0)
            ry = rx * rng.uniform(0.35, 0.8)                  # le scaglie si allungano in orizzontale
            sl = (slice(max(0, int(cy - 2.5 * ry)), min(H, int(cy + 2.5 * ry) + 1)), slice(max(0, int(cx - 2.5 * rx)), min(W, int(cx + 2.5 * rx) + 1)))
            if sl[0].start >= sl[0].stop or sl[1].start >= sl[1].stop:
                continue
            d = np.sqrt(((xx[sl] - cx) / rx) ** 2 + ((yy[sl] - cy) / ry) ** 2) + 0.7 * frast[sl]
            gonfio[sl] = np.maximum(gonfio[sl], np.clip(1.6 - d, 0, 1))
            if rng.random() < 0.35 + 0.35 * grandi:
                buchi[sl] |= (d < 0.75) & piatto[sl]
    # rilievo dell'intonaco gonfio: gradiente verticale del gonfiore (y cresce verso l'alto)
    gy_, _ = np.gradient(gonfio)
    k = (piatto & ~buchi)
    img[k] *= (1.0 + np.clip(gy_[k] * 0.9, -0.12, 0.12))[:, None]
    img[k] *= (1.0 - 0.04 * gonfio[k])[:, None]
    return buchi


def muratura(H, W, rng, alto=17, lungo=34):
    """Muro in conci di tufo (50x25 cm) a corsi sfalsati con la malta: quello che c'è sotto l'intonaco.
    Ripetibile in orizzontale (W multiplo di 'lungo')."""
    tufo = load_base("tufo", H, W, scale=2)
    if tufo is None:
        tufo = np.full((H, W, 3), (0.80, 0.70, 0.52), dtype=np.float32)
    # il tufo salentino è giallo-crema, non bruno: la foto si scalda e si schiarisce
    img = np.clip(tufo / tufo.reshape(-1, 3).mean(axis=0) * np.array((0.82, 0.73, 0.55), dtype=np.float32), 0, 1)
    malta = np.array((0.80, 0.75, 0.64), dtype=np.float32)
    for k, y in enumerate(range(0, H, alto)):
        sfasa = (k % 2) * lungo // 2 + int(rng.integers(-4, 5))
        img[y:y + alto] *= np.float32(rng.uniform(0.9, 1.06))
        for x in range(-lungo, W + lungo, lungo):
            x0 = (x + sfasa) % W
            l = lungo + int(rng.integers(-5, 6))
            xs = (np.arange(x0, x0 + l) % W)
            img[y:y + alto, xs] *= np.float32(rng.uniform(0.93, 1.05))   # concio più o meno cotto dal sole
            img[y:y + alto, xs[:1]] = malta * np.float32(rng.uniform(0.85, 1.0))                  # giunto verticale
        img[y:y + 1] = malta * 0.92                                                          # letto di malta
        img[min(H - 1, y + 2)] *= 0.85                                                       # ombra sotto il concio
        img[min(H - 1, y + alto - 1)] *= 1.06                                                    # spigolo in luce
    # tufo eroso: alveoli scuri sparsi
    buchi = seamless_noise(H, W, max(2, H // 6), max(2, W // 6), rng) > 0.72
    img[buchi] *= 0.82
    return np.clip(img, 0, 1)


_MURO = {}


def scrosta(img, buco, rng):
    """Intonaco caduto dentro la maschera 'buco': conci di tufo veri, l'orlo dell'intonaco che fa ombra in alto
    (luce dall'alto: lo spessore dell'intonaco scurisce la parte alta del buco) e un bordo sbriciolato più chiaro."""
    H, W, _ = img.shape
    if (H, W) not in _MURO:
        _MURO[(H, W)] = muratura(H, W, np.random.default_rng(H * 7 + W))
    muro = _MURO[(H, W)]
    img[buco] = muro[buco] * 0.92
    su = np.zeros_like(buco)
    su[:-3] = buco[:-3] & ~buco[3:]                 # buco qui ma intonaco 3 px sopra: ombra dell'orlo
    img[su] *= 0.62
    giu = np.zeros_like(buco)
    giu[2:] = ~buco[2:] & buco[:-2]                 # intonaco subito sotto il buco: orlo rotto in luce
    img[giu] = np.minimum(img[giu] * 1.12, 1)
    lati = buco ^ (np.roll(buco, 2, 1) & np.roll(buco, -2, 1))
    img[lati & buco] *= 0.8


def muffa(img, rng, dove, forza):
    """Muffa e alghe: verde scuro / nero a chiazze dove la maschera 'dove' (0..1) lo permette."""
    H, W, _ = img.shape
    n = frattale(H, W, rng, 6, 6, 0.62)
    k = np.clip((n + 0.1) * 1.6, 0, 1) ** 1.3 * dove * forza
    col = np.array((0.42, 0.46, 0.36), dtype=np.float32)          # verde muschio scuro
    nero = np.array((0.30, 0.31, 0.29), dtype=np.float32)
    t = np.clip(seamless_noise(H, W, max(2, H // 40), max(2, W // 40), rng) + 0.5, 0, 1)[..., None]
    misto = col * (1 - t) + nero * t
    img[:] = img * (1 - k[..., None]) + img * misto * k[..., None]


def crepe(img, rng, punti, piatto):
    """Crepe sottili che partono dagli angoli di finestre e porte e scendono storte (solo sull'intonaco)."""
    H, W, _ = img.shape
    for x, y in punti:
        for _ in range(int(rng.integers(1, 3))):
            px, py = float(x), float(y)
            dx = rng.choice((-1.0, 1.0)) * rng.uniform(0.2, 0.8)
            for _ in range(int(rng.integers(20, 70))):
                xi, yi = int(px) % W, int(py)
                if not (0 < yi < H - 1):
                    break
                if piatto[yi, xi]:
                    img[yi, xi] *= 0.55
                    img[yi + 1, xi] = np.minimum(img[yi + 1, xi] * 1.08, 1)
                px += dx + rng.uniform(-0.7, 0.7)
                py -= rng.uniform(0.6, 1.2)
                if rng.random() < 0.06:
                    dx = -dx


def invecchia(img, rng, terra=False, storico=True, marcapiano_y=None, vecchio=False, grado=None, cima=False):
    """Sporco vero: macchie d'umido, colature sotto davanzali/balconi/marcapiano, umidità di risalita al piano terra
    (con il bordo di salnitro), intonaco scrostato sul tufo nelle case vecchie. y=0 in basso; ripetibile in orizzontale."""
    H, W, _ = img.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # grado di degrado: 0 casa tenuta, 1 vecchia (umidità alta, tufo alla base), 2 rudere, "strati" = tinte vecchie
    if grado is None:
        grado = 1 if vecchio else 0
    strati = grado == "strati"
    if strati:
        grado = 1
    vecchio = vecchio or grado >= 1
    piatto0 = np.abs(img - np.median(img.reshape(-1, 3), axis=0)).sum(axis=-1) < 0.25   # intonaco, non infissi
    punti_crepe = [(x0, y) for x0, x1, y in COLATURE] + [(x1, y) for x0, x1, y in COLATURE]
    # macchie larghe e grana di sporco
    m = frattale(H, W, rng, 3, 7, 0.6)
    img *= (1.0 - 0.07 * np.clip(m + 0.3, 0, 1.4))[..., None]
    # filigrana: venature di sporco nelle microfessure, più fitte in basso dove l'acqua schizza
    vena = venature(H, W, rng) * (0.5 + 0.5 * np.clip(1 - yy / H, 0, 1))
    img *= (1.0 - (0.08 if storico else 0.04) * vena)[..., None]
    # colature: righe verticali morbide sotto ogni sporgenza, più scure in alto
    sporgenze = list(COLATURE)
    COLATURE.clear()
    if marcapiano_y is not None:
        sporgenze += [(x, x + 40, marcapiano_y) for x in rng.uniform(0, W, 4)]   # il marcapiano cola solo a tratti
    for x0, x1, y in sporgenze:
        for _ in range(max(2, int((x1 - x0) / 7))):
            if rng.random() < 0.35:
                continue
            x = rng.uniform(x0, x1)
            lung = rng.uniform(18, 110)
            larg = rng.uniform(1.2, 3.5)
            forza = rng.uniform(0.04, 0.13)
            y0b = max(0, int(y - lung))
            yb = slice(y0b, max(y0b, int(y)))
            xb = slice(max(0, int(x - 4 * larg)), min(W, int(x + 4 * larg) + 1))
            g = np.exp(-((xx[yb, xb] - x) / larg) ** 2)
            fade = np.clip((yy[yb, xb] - (y - lung)) / lung, 0, 1) ** 1.5
            img[yb, xb] *= (1.0 - forza * g * fade)[..., None]
    if terra:
        # umidità di risalita: fascia scura e un po' verdastra fino a ~1 m, con il bordo ondulato e il salnitro chiaro
        alto = 110 if vecchio else 66
        bordo = alto + (18 if vecchio else 10) * seamless_noise(1, W, 1, 5, rng)[0] + 5 * seamless_noise(1, W, 1, 23, rng)[0]
        sotto = np.clip((bordo[None, :] + 14 * frattale(H, W, rng, 6, 5, 0.6) - yy) / 22.0, 0, 1) ** 0.8
        macchia = 0.8 + 0.2 * frattale(H, W, rng, 8, 5, 0.6)
        umido = np.array((0.76, 0.75, 0.68) if vecchio else (0.86, 0.85, 0.79), dtype=np.float32)
        muro = np.abs(img - np.median(img.reshape(-1, 3), axis=0)).sum(axis=-1) < 0.35   # non sporca porte e serrande
        k = (sotto * muro)[..., None]
        img *= (1 - k * (1 - umido[None, None, :] * macchia[..., None]))
        img += (np.exp(-((yy - bordo[None, :]) / (4.0 if vecchio else 2.5)) ** 2) * (0.08 if vecchio else 0.035) * muro)[..., None]
        if vecchio:
            # intonaco sbriciolato alla base: si vede il tufo a chiazze nei primi 50 cm
            tufo = load_base("tufo", H, W, scale=2)
            if tufo is not None:
                sbr = (seamless_noise(H, W, max(2, H // 12), 40, rng) + (40 - yy) / 40.0) > 0.55
                sbr &= muro & (yy < 48)
                img[sbr] = tufo[sbr] * 0.85
    piatto = piatto0 & (np.abs(img - np.median(img.reshape(-1, 3), axis=0)).sum(axis=-1) < 0.3)
    if strati and storico:
        # tinte vecchie: dove la pittura nuova si è sfogliata si vede quella di prima (ocra, rosa, calce)
        for _ in range(int(rng.integers(4, 8))):
            vecchia = np.array(list(COLORI.values())[int(rng.integers(len(COLORI)))], dtype=np.float32)
            cx, cy = rng.uniform(0, W), rng.uniform(H * 0.05, H * 0.95)
            rx, ry = rng.uniform(20, 70), rng.uniform(10, 35)
            r = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + 0.5 * seamless_noise(H, W, max(2, H // 12), 40, rng)
            m = (r < 1.0) & piatto
            img[m] = img[m] / np.maximum(img[m].mean(axis=0), 1e-3) * vecchia * 0.97
            orlo = (r >= 1.0) & (r < 1.12) & piatto
            img[orlo] = np.minimum(img[orlo] * 1.1, 1)          # bordo della pellicola sollevata
    if storico:
        # intonaco caduto a bolle: dove c'è umidità (base, sotto davanzali e marcapiano) e qualche punto a caso
        zone = [(None, None)] + [((x0 + x1) / 2, y) for x0, x1, y in sporgenze]
        if terra:
            zone += [(None, 70.0)] * 3
        quante = int(rng.integers(*{0: (2, 4), 1: (5, 9), 2: (10, 16)}[grado]))
        buchi = bolle(img, rng, H, W, xx, yy, piatto, zone, quante, (0.05, 0.15, 0.35)[grado])
        scrosta(img, buchi & piatto, rng)
    if storico or grado >= 1:
        # crepe dagli spigoli di davanzali e balconi
        crepe(img, rng, [p for p in punti_crepe if rng.random() < (0.25, 0.5, 0.8)[grado]], piatto)
    # muffa: alla base sopra l'umidità, sotto le sporgenze dove cola l'acqua, e sotto il cornicione all'ultimo piano
    dove = np.zeros((H, W), dtype=np.float32)
    if terra:
        dove = np.maximum(dove, np.clip(1 - yy / (140 if vecchio else 80), 0, 1))
    for x0, x1, y in sporgenze:
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 + 6
        sfuma = np.exp(-np.maximum(np.abs(xx - cx) - hw * 0.6, 0) / (hw * 0.3 + 1)) * np.clip(1 - (y - yy) / 45, 0, 1) * (yy < y)
        dove = np.maximum(dove, 0.55 * sfuma)
    if cima:
        dove = np.maximum(dove, np.clip((yy - (H - 70)) / 70, 0, 1))
    if storico or grado >= 1:
        muffa(img, rng, dove * piatto0, (0.25, 0.45, 0.7)[grado])
    np.clip(img, 0, 1, out=img)
    return img


def draw_railing(img, cx, y0, hw):
    """Ringhiera in ferro dipinta davanti a una portafinestra (balconcino)."""
    registra(t="balcone", cx=cx, y0=y0, hw=hw)
    fill_rect(img, cx - hw - 20, y0 - 8, cx + hw + 20, y0, STONE_HI)          # lastra del balconcino
    mult_rect(img, cx - hw - 20, y0 - 16, cx + hw + 20, y0 - 8, 0.72)        # ombra sotto
    for gx in range(int(cx - hw - 16), int(cx + hw + 18), 9):
        fill_rect(img, gx, y0, gx + 2, y0 + 64, IRON)
    fill_rect(img, cx - hw - 18, y0 + 62, cx + hw + 18, y0 + 66, IRON)
    fill_rect(img, cx - hw - 18, y0 + 14, cx + hw + 18, y0 + 16, IRON)
    COLATURE.append((cx - hw - 20, cx + hw + 20, y0 - 16))


def draw_rect_door(img, cx, y0, y1, hw, wood_col):
    """Portone rettangolare con cornice in pietra e sopraluce a grata."""
    registra(t="portone_rett", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=wood_col)
    fill_rect(img, cx - hw - 14, y0, cx + hw + 14, y1 + 14, STONE)
    fill_rect(img, cx - hw - 18, y1 + 10, cx + hw + 18, y1 + 20, STONE_HI)
    fill_rect(img, cx - hw, y1 - 34, cx + hw, y1, (0.09, 0.09, 0.11))
    for gx in range(int(cx - hw + 6), int(cx + hw), 10):
        fill_rect(img, gx, y1 - 34, gx + 2, y1, IRON)
    fill_rect(img, cx - hw, y0, cx + hw, y1 - 36, wood_col)
    fill_rect(img, cx - 2, y0, cx + 2, y1 - 36, wood_col * 0.45)
    for sx in (-1, 1):
        px0 = cx - hw + 8 if sx == -1 else cx + 6
        px1 = cx - 6 if sx == -1 else cx + hw - 8
        for py0, py1 in ((y0 + 12, y0 + 60), (y0 + 70, y1 - 46)):
            fill_rect(img, px0, py0, px1, py1, wood_col * 0.78)
            fill_rect(img, px0 + 4, py0 + 4, px1 - 4, py1 - 4, wood_col * 1.12)
    fill_rect(img, cx - hw - 16, y0, cx + hw + 16, y0 + 9, STONE_SH)


def draw_modern_window(img, cx, y0, y1, hw, frame, tap, frac):
    """Finestra in alluminio con cassonetto e tapparella abbassata per 'frac'."""
    registra(t="moderna", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=frame, tap=tap, frac=round(float(frac), 2))
    frame = np.array(frame, dtype=np.float32)
    tap = np.array(tap, dtype=np.float32)
    mult_rect(img, cx - hw - 6, y1, cx + hw + 6, y1 + 22, 0.93)                 # cassonetto
    fill_rect(img, cx - hw - 10, y0 - 6, cx + hw + 10, y0, (0.86, 0.85, 0.82))   # davanzale in marmo
    mult_rect(img, cx - hw - 10, y0 - 12, cx + hw + 10, y0 - 6, 0.8)
    COLATURE.append((cx - hw - 10, cx + hw + 10, y0 - 12))
    fill_rect(img, cx - hw, y0, cx + hw, y1, frame)
    draw_glass_pane(img, cx - hw + 5, y0 + 5, cx + hw - 5, y1 - 5)
    yt = int(y1 - (y1 - y0) * frac)
    fill_rect(img, cx - hw + 3, yt, cx + hw - 3, y1 - 2, tap)
    for sy in range(yt, int(y1) - 2, 5):
        fill_rect(img, cx - hw + 3, sy, cx + hw - 3, sy + 1, tap * 0.8)


FASCE = []


GRADO = {"tufo": 1, "rudere": 2, "strati": "strati", "muratura": 1}


def facciata_storica(stile, seed):
    """Piani sopra, 512x1024 = 4 fasce da 3.8 m: piano nobile, due piani normali diversi, ultimo piano (finestre basse)."""
    colore, pers, nobile, sopra, _, marcap = stile[:6]
    speciale = stile[6] if len(stile) > 6 else None
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(1024, 512, rng)
    sh = PERSIANE[pers]
    altro = "arco" if sopra == "finestra" else "finestra"
    for fascia, tipo in enumerate((nobile, sopra, altro, "ultimo")):
        sub = img[fascia * 256:(fascia + 1) * 256]
        if marcap and fascia < 3:
            fill_rect(sub, 0, 256 - 14, 512, 256, STONE)
            fill_rect(sub, 0, 256 - 16, 512, 256 - 14, STONE_SH)
            mult_rect(sub, 0, 256 - 24, 512, 256 - 16, 0.86)
        else:
            mult_rect(sub, 0, 256 - 6, 512, 256, 0.9)
        for i, cx in enumerate((128, 384)):
            aperta = (i == 1) != (fascia % 2 == 1)
            if tipo == "portafinestra" or (fascia == 2 and i == 1):
                draw_window(sub, cx, 14, 214, 34, sh, open_shutters=True, arched=False)
                draw_railing(sub, cx, 14, 34)
            elif tipo == "ultimo":
                draw_window(sub, cx, 92, 190, 30, sh, open_shutters=aperta, arched=False)
            else:
                draw_window(sub, cx, 66 if fascia == 0 else 62, 210 if fascia == 0 else 204, 36, sh,
                            open_shutters=aperta, arched=(tipo == "arco"))
        invecchia(sub, rng, storico=colore not in ("pietra", "muratura"), marcapiano_y=256 - 16 if marcap else None,
                  grado=GRADO.get(speciale, 0), cima=tipo == "ultimo")
        FASCE.append(prendi_elementi())
    return img


def facciata_recente(stile, seed):
    colore, tap, telaio = stile
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(1024, 512, rng)
    for meta in range(4):
        sub = img[meta * 256:(meta + 1) * 256]
        fill_rect(sub, 0, 256 - 10, 512, 256, (0.74, 0.73, 0.70))       # cordolo del solaio
        mult_rect(sub, 0, 256 - 14, 512, 256 - 10, 0.85)
        for i, cx in enumerate((128, 384)):
            frac = (0.3, 0.6, 0.15, 0.9, 0.45, 0.05)[(i + 2 * meta + seed) % 6]
            if (meta == 0 and i == 0) or (meta == 2 and i == 1):
                draw_modern_window(sub, cx, 10, 206, 40, telaio, tap, frac)   # portafinestra sul balcone
                draw_railing(sub, cx, 10, 40)
            else:
                draw_modern_window(sub, cx, 80, 200, 44, telaio, tap, frac)
        invecchia(sub, rng, storico=False, marcapiano_y=256 - 14)
        FASCE.append(prendi_elementi())
    return img


def bugnato(img, y1):
    """Piano terra a bugnato in pietra leccese (palazzi signorili): filari da 40 cm con fughe incise e conci sfalsati."""
    pietra = load_base("pietra_leccese", img.shape[0], img.shape[1])
    if pietra is not None:
        img[:y1] = pietra[:y1] * 1.02
    for k, y in enumerate(range(0, y1, 27)):
        mult_rect(img, 0, y, 512, y + 3, 0.62)              # fuga orizzontale
        fill_rect(img, 0, y + 3, 512, y + 5, STONE_HI)       # spigolo del concio in luce
        for x in range((k % 2) * 48, 512, 96):
            mult_rect(img, x, y, x + 3, y + 27, 0.7)


def piano_terra_storico(stile, seed, vecchio=False):
    colore, pers, _, _, portone, _ = stile[:6]
    speciale = stile[6] if len(stile) > 6 else None
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(256, 512, rng)
    if speciale == "bugnato":
        bugnato(img, 256 - 18)
    else:
        zoc = load_base("tufo", 64, 512, scale=2)
        img[0:64, :] = zoc if zoc is not None else tufo_wall(64, 512, rng)
        fill_rect(img, 0, 62, 512, 67, STONE_HI)
    mult_rect(img, 0, 0, 512, 14, 0.82)
    fill_rect(img, 0, 256 - 16, 512, 256, STONE)
    fill_rect(img, 0, 256 - 18, 512, 256 - 16, STONE_SH)
    wood = WOOD * float(rng.uniform(0.78, 1.05))
    if portone == "arco":
        draw_door(img, 128, 0, 198, 44, wood)
    else:
        draw_rect_door(img, 128, 0, 196, 44, wood)
    draw_window(img, 384, 82, 204, 36, PERSIANE[pers], open_shutters=False, arched=False, grille=True)
    g = GRADO.get(speciale, 0)
    invecchia(img, rng, terra=speciale != "bugnato" or vecchio, storico=colore not in ("pietra", "muratura") and speciale != "bugnato",
              marcapiano_y=256 - 18, grado=2 if (vecchio and g == 1) else (1 if vecchio and g == 0 else g))
    return img


def piano_terra_recente(stile, seed, vecchio=False):
    colore, tap, telaio = stile
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(256, 512, rng)
    fill_rect(img, 0, 0, 512, 46, (0.66, 0.65, 0.62))                # zoccolo in pietra di Trani / cemento
    for gx in range(0, 512, 64):
        fill_rect(img, gx, 0, gx + 2, 46, (0.55, 0.54, 0.52))
    fill_rect(img, 0, 46, 512, 50, (0.78, 0.77, 0.74))
    fill_rect(img, 0, 256 - 10, 512, 256, (0.74, 0.73, 0.70))
    # garage / bottega con serranda e finestra con grata
    registra(t="serranda", cx=128, y0=0, h=196, hw=50)
    fill_rect(img, 128 - 50, 0, 128 + 50, 196, (0.55, 0.56, 0.57))
    for sy in range(4, 192, 6):
        fill_rect(img, 128 - 48, sy, 128 + 48, sy + 2, (0.45, 0.46, 0.47))
    fill_rect(img, 128 - 54, 196, 128 + 54, 204, (0.40, 0.41, 0.42))
    draw_modern_window(img, 384, 90, 200, 44, telaio, tap, 0.5)
    for gx in range(384 - 40, 384 + 44, 11):
        fill_rect(img, gx, 90, gx + 2, 200, IRON)
    registra(t="grata", cx=384, y0=90, h=110, hw=44)
    invecchia(img, rng, terra=True, storico=False, marcapiano_y=256 - 10, vecchio=vecchio)
    return img


def varianti():
    import json
    stili = []

    def stile(sid, storico, intonaco, su_fn, pt_fn, pt_v_fn):
        FASCE.clear()
        ELEMENTI.clear()
        save_png(su_fn(), f"facciata_{sid}.png")
        su = list(FASCE)
        save_png(pt_fn(), f"facciata_pt_{sid}.png")
        pt = prendi_elementi()
        save_png(pt_v_fn(), f"facciata_pt_{sid}_v.png")
        pt_v = prendi_elementi()
        stili.append({"id": sid, "storico": storico, "intonaco": intonaco, "vecchio": True,
                      "su": [{"e": f} for f in su], "pt": pt, "pt_v": pt_v})

    for k, (sid, st) in enumerate(STILI_STORICI.items()):
        stile(sid, True, "pietra" if st[0] == "pietra" else "intonaco_" + st[0],
              lambda: facciata_storica(st, 300 + k), lambda: piano_terra_storico(st, 400 + k),
              lambda: piano_terra_storico(st, 700 + k, vecchio=True))
    for k, (sid, st) in enumerate(STILI_RECENTI.items()):
        stile(sid, False, "intonaco_" + st[0],
              lambda: facciata_recente(st, 500 + k), lambda: piano_terra_recente(st, 600 + k),
              lambda: piano_terra_recente(st, 800 + k, vecchio=True))
    # intonaci lisci dei colori nuovi (lati corti e muri ciechi)
    rng = np.random.default_rng(7)
    for colore in COLORI:
        if colore != "calce":
            save_png(tinta(colore, rng)(256, 256, rng), f"intonaco_{colore}.png")
    save_png(muratura(255, 272, rng), "intonaco_muratura.png")
    json.dump({"stili": stili}, open(os.path.join(OUT, "..", "facciate.json"), "w", encoding="utf-8"), indent=0)
    json.dump(KIT, open(os.path.join(HERE, "modelli", "kit_facciate.json"), "w", encoding="utf-8"), indent=1)
    print(f"Varianti facciate: {len(stili)} stili, {len(KIT)} pezzi del kit")


if __name__ == "__main__":
    import sys
    if "--varianti" in sys.argv:
        varianti()
    else:
        main(force_procedural="--procedurale" in sys.argv)
