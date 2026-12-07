"""
Genera le texture procedurali coerenti con la palette del Salento per gli edifici secondari,
i vicoli e le terrazze di tutta la città (usate a runtime da SalentoMaterials.cs e OsmTownBuilder.cs):

  Assets/Salento/Resources/Salento/Textures/
    - pietra_leccese.png, tufo.png, intonaco_calce.png, intonaco_panna.png, intonaco_ocra.png
    - lastrico.png, basolato.png
    - facciata_calce.png, facciata_panna.png, facciata_ocra.png, facciata_pietra.png        (2 campate = 7.6 x 3.7 m)
    - facciata_pt_calce.png, facciata_pt_panna.png, facciata_pt_ocra.png, facciata_pt_pietra.png (piano terra: portone + finestra)

Uso (da Blender, non richiede PIL):
    blender -b --python Tools/genera_texture_citta.py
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
    # riflesso diagonale morbido del cielo
    diag = np.abs(((xx - x0) + (yy - y0)) - (x1 - x0 + y1 - y0) * 0.48) < 10
    pane[diag] += 0.11
    img[y0:y1, x0:x1] = np.clip(pane, 0.0, 1.0)
    # montanti del serramento interno
    xm, ym = (x0 + x1) // 2, (y0 + y1) // 2
    fill_rect(img, xm - 2, y0, xm + 2, y1, (0.28, 0.25, 0.22))
    fill_rect(img, x0, ym - 2, x1, ym + 2, (0.28, 0.25, 0.22))


def draw_window(img, cx, y0, y1, hw, shutter_col, open_shutters=False, arched=False, grille=False):
    # ombra portata leggera sotto davanzale e architrave
    mult_rect(img, cx - hw - 14, y0 - 14, cx + hw + 14, y0 - 4, 0.76)
    mult_rect(img, cx - hw - 12, y1 - 2, cx + hw + 12, y1 + 8, 0.80)
    # cornice in pietra leccese
    fill_rect(img, cx - hw - 10, y0, cx + hw + 10, y1 + 6, STONE)
    fill_rect(img, cx - hw - 16, y0 - 7, cx + hw + 16, y0 + 2, STONE_HI)    # davanzale
    fill_rect(img, cx - hw - 16, y0 - 9, cx + hw + 16, y0 - 6, STONE_SH)
    fill_rect(img, cx - hw - 15, y1 + 4, cx + hw + 15, y1 + 14, STONE_HI)   # architrave
    fill_rect(img, cx - hw - 15, y1 + 1, cx + hw + 15, y1 + 5, STONE_SH)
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

    if grille:
        # inferriata al piano terra
        for gx in range(int(cx - hw + 8), int(cx + hw), 12):
            fill_rect(img, gx, y0 + 2, gx + 2, y1, IRON)
        for gy in (y0 + (y1 - y0) // 3, y0 + 2 * (y1 - y0) // 3):
            fill_rect(img, cx - hw, gy, cx + hw, gy + 2, IRON)


def draw_door(img, cx, y0, y1, hw, wood_col):
    """Portone salentino ad arco in pietra leccese con battenti a pannelli e lunetta con grata."""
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

    # 2. Facciate piani superiori (2 campate = 7.6 x 3.7 m) sulle basi fotografiche (o procedurali se mancano)
    bg_calce = bg_or("intonaco_calce", lambda h, w, r: plaster(h, w, (0.94, 0.925, 0.886), r, 0.045))
    bg_panna = bg_or("intonaco_panna", lambda h, w, r: plaster(h, w, (0.91, 0.86, 0.77), r, 0.055))
    bg_ocra = bg_or("intonaco_ocra", lambda h, w, r: plaster(h, w, (0.87, 0.77, 0.59), r, 0.060))
    bg_pietra = bg_or("pietra_leccese", lambda h, w, r: stone_blocks(h, w, (0.886, 0.745, 0.502), 10, 8, r, 0.06, 0.84))
    zoc_tufo = bg_or("tufo", lambda h, w, r: tufo_wall(h, w, r), scale=2)

    save_png(make_upper_facade(bg_calce, SHUTTER_G, False, 101), "facciata_calce.png")
    save_png(make_upper_facade(bg_panna, SHUTTER_B, True, 102), "facciata_panna.png")
    save_png(make_upper_facade(bg_ocra, SHUTTER_G, False, 103), "facciata_ocra.png")
    save_png(make_upper_facade(bg_pietra, SHUTTER_B, True, 104), "facciata_pietra.png")

    # 3. Facciate piano terra (zoccolo + portone ad arco + finestra ferrata)
    save_png(make_ground_facade(bg_calce, SHUTTER_G, WOOD, False, 201, zoc_tufo), "facciata_pt_calce.png")
    save_png(make_ground_facade(bg_panna, SHUTTER_B, WOOD * 0.88, True, 202, zoc_tufo), "facciata_pt_panna.png")
    save_png(make_ground_facade(bg_ocra, SHUTTER_G, WOOD, False, 203, zoc_tufo), "facciata_pt_ocra.png")
    save_png(make_ground_facade(bg_pietra, SHUTTER_B, WOOD * 0.82, True, 204, zoc_tufo), "facciata_pt_pietra.png")

    print(f"Generate facciate citta in {OUT} (basi fotografiche mantenute: {kept}/{len(base_specs)})")


if __name__ == "__main__":
    import sys
    main(force_procedural="--procedurale" in sys.argv)
