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


def draw_window(img, cx, y0, y1, hw, shutter_col, open_shutters=False, arched=False, grille=False,
                timpano=None, cornice="pietra"):
    """timpano: None, "tri" (triangolare) o "curvo" sopra l'architrave (palazzi); cornice: "pietra" leccese
    o "intonaco" (case popolari: fascia di calce in rilievo, dello stesso colore del muro)."""
    muro = np.median(img.reshape(-1, 3), axis=0)
    if cornice == "intonaco":
        S, S_HI, S_SH = muro * 1.03, np.minimum(muro * 1.08, 1), muro * 0.78
    elif cornice != "pietra":
        # fascia dipinta attorno alle finestre (case di mare: gialla o azzurra sulla calce, bianca sul pastello)
        c = np.array(cornice, dtype=np.float32)
        S, S_HI, S_SH = c, np.minimum(c * 1.05, 1), c * 0.8
    else:
        S, S_HI, S_SH = STONE, STONE_HI, STONE_SH
    registra(t="finestra", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=shutter_col, aperta=bool(open_shutters),
             arco=bool(arched), grata=bool(grille), timpano=timpano or "",
             cornice="pietra" if isinstance(cornice, str) and cornice == "pietra" else _rgb(S))
    # ombra portata leggera sotto davanzale e architrave
    mult_rect(img, cx - hw - 14, y0 - 14, cx + hw + 14, y0 - 4, 0.76)
    mult_rect(img, cx - hw - 12, y1 - 2, cx + hw + 12, y1 + 8, 0.80)
    # cornice in pietra leccese (o fascia d'intonaco)
    fill_rect(img, cx - hw - 10, y0, cx + hw + 10, y1 + 6, S)
    fill_rect(img, cx - hw - 16, y0 - 7, cx + hw + 16, y0 + 2, S_HI)    # davanzale
    fill_rect(img, cx - hw - 16, y0 - 9, cx + hw + 16, y0 - 6, S_SH)
    fill_rect(img, cx - hw - 15, y1 + 4, cx + hw + 15, y1 + 14, S_HI)   # architrave
    fill_rect(img, cx - hw - 15, y1 + 1, cx + hw + 15, y1 + 5, S_SH)
    COLATURE.append((cx - hw - 16, cx + hw + 16, y0 - 9))
    if timpano:
        H, W, _ = img.shape
        ya, yb = int(y1 + 14), min(H, int(y1 + 44))
        xa, xb = max(0, int(cx - hw - 20)), min(W, int(cx + hw + 20))
        yy, xx = np.mgrid[ya:yb, xa:xb]
        dx = np.abs(xx - cx) / (hw + 18.0)
        if timpano == "tri":
            top = (yy - ya) <= 26 * (1 - dx)
            bordo = top & ((yy - ya) > 26 * (1 - dx) - 5)
        else:
            r2 = dx ** 2 + ((yy - ya) / 24.0) ** 2
            top, bordo = r2 <= 1.0, (r2 <= 1.0) & (r2 > 0.72)
        sub = img[ya:yb, xa:xb]
        sub[top] = S
        sub[bordo] = S_HI
        mult_rect(img, cx - hw - 18, y1 + 14, cx + hw + 18, y1 + 16, 0.7)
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


def _arco(img, cx, z_imp, rx_in, ry_in, spess, conci, col_a, col_b, giunto=0.55):
    """Arco a conci radiali sopra z_imp: 'conci' blocchi alternati chiaro/scuro con le fughe lungo i raggi."""
    H, W, _ = img.shape
    rx_o, ry_o = rx_in + spess, ry_in + spess
    ya, yb = int(z_imp), min(H, int(z_imp + ry_o + 2))
    xa, xb = max(0, int(cx - rx_o - 2)), min(W, int(cx + rx_o + 2))
    yy, xx = np.mgrid[ya:yb, xa:xb]
    ro = ((xx - cx) / rx_o) ** 2 + ((yy - z_imp) / ry_o) ** 2
    ri = ((xx - cx) / rx_in) ** 2 + ((yy - z_imp) / ry_in) ** 2
    anello = (ro <= 1) & (ri > 1)
    ang = np.arctan2(yy - z_imp, xx - cx)                 # 0..pi
    k = np.floor(ang / np.pi * conci).astype(int)
    sub = img[ya:yb, xa:xb]
    col = np.where((k % 2 == 0)[..., None], col_a, col_b)
    sub[anello] = col[anello]
    fuga = anello & (np.abs(np.sin(ang * conci / 2 * 2)) < 0.07)
    sub[fuga] *= giunto
    sub[anello & (ro > 0.9)] *= 1.08
    return ri, sub, yy, xx


def draw_paracarri(img, cx, hw):
    """Due paracarri in pietra a cono ai lati del portone (salvano gli stipiti dai carri)."""
    for sx in (-1, 1):
        x = cx + sx * (hw + 10)
        for yk in range(0, 30):
            w_ = 9 - yk * 0.22
            fill_rect(img, x - w_, yk, x + w_, yk + 1, STONE * (0.85 + 0.15 * (sx > 0)))
        mult_rect(img, x - 10, 0, x + 10, 3, 0.7)


def _lunetta(sub, ri, yy, xx, z_imp):
    sub[ri <= 1.0] = (0.09, 0.09, 0.11)
    ang = np.arctan2(yy - z_imp, xx - xx.mean())
    ventaglio = (ri <= 1.0) & ((np.abs(np.sin(ang * 6)) < 0.09) | ((ri > 0.16) & (ri < 0.24)) |
                               ((ri > 0.62) & (ri < 0.7)) | (np.abs(np.sin(ang * 12)) < 0.05) & (ri > 0.66))
    sub[ventaglio] = IRON


def _battenti(img, cx, y0, z_top, hw, wood):
    fill_rect(img, cx - hw, y0, cx + hw, z_top, wood)
    fill_rect(img, cx - 2, y0, cx + 2, z_top, wood * 0.45)
    for sx in (-1, 1):
        px0 = cx - hw + 8 if sx == -1 else cx + 6
        px1 = cx - 6 if sx == -1 else cx + hw - 8
        for py0, py1 in ((y0 + 12, y0 + 68), (y0 + 80, z_top - 12)):
            fill_rect(img, px0, py0, px1, py1, wood * 0.78)
            fill_rect(img, px0 + 4, py0 + 4, px1 - 4, py1 - 4, wood * 1.12)
    for sx in (-1, 1):                                      # battenti a testa di leone
        fill_rect(img, cx + sx * 16 - 4, y0 + 96, cx + sx * 16 + 4, y0 + 106, (0.40, 0.30, 0.18))


def draw_portale(img, cx, y0, y1, hw, wood, stile="raggiera"):
    """Portale delle case a corte: arco a tutto sesto con i conci a raggiera (raggiera) o portale barocco
    bugnato con le bugne a cuscino e lo stemma sopra la chiave (barocco); ventaglio in ferro nella lunetta,
    battenti a specchiature con battiporta, paracarri di pietra ai lati."""
    registra(t="portale", cx=cx, y0=y0, h=y1 - y0, hw=hw, col=wood, stile=stile)
    z_imp = y0 + int((y1 - y0) * 0.70)
    ry = int((y1 - z_imp))
    if stile == "barocco":
        for k, yb in enumerate(range(int(y0), int(z_imp), 22)):      # stipiti a bugne alterne
            w_ = 22 if k % 2 == 0 else 14
            for sx in (-1, 1):
                x0, x1 = sorted((cx + sx * hw, cx + sx * (hw + w_)))
                fill_rect(img, x0, yb, x1, yb + 20, STONE_HI)
                fill_rect(img, x0, yb, x1, yb + 3, STONE_SH)
                fill_rect(img, x0 + 2, yb + 15, x1 - 2, yb + 20, np.minimum(STONE_HI * 1.05, 1))
        ri, sub, yy, xx = _arco(img, cx, z_imp, hw, ry, 22, 13, STONE_HI, STONE)
        # stemma sopra la chiave: scudo ovale con corona
        sy = int(z_imp + ry + 24)
        H, W, _ = img.shape
        yy2, xx2 = np.mgrid[max(0, sy - 18):min(H, sy + 18), cx - 16:cx + 16]
        sc = ((xx2 - cx) / 13.0) ** 2 + ((yy2 - sy) / 16.0) ** 2
        p = img[max(0, sy - 18):min(H, sy + 18), cx - 16:cx + 16]
        p[sc <= 1] = STONE_HI
        p[(sc <= 0.55) & (sc > 0.4)] = STONE_SH
        fill_rect(img, cx - 14, sy + 14, cx + 14, sy + 20, STONE)
    else:
        for sx in (-1, 1):                                          # stipiti lisci con imposta
            x0, x1 = sorted((cx + sx * hw, cx + sx * (hw + 16)))
            fill_rect(img, x0, y0, x1, z_imp, STONE)
            fill_rect(img, x0 - 2, z_imp - 6, x1 + 2, z_imp, STONE_HI)
        ri, sub, yy, xx = _arco(img, cx, z_imp, hw, ry, 26, 15, STONE, STONE_HI * 0.97)
    _lunetta(sub, ri, yy, xx, z_imp)
    fill_rect(img, cx - 8, z_imp + ry - 4, cx + 8, z_imp + ry + 24, STONE_HI)     # chiave di volta
    _battenti(img, cx, y0, z_imp, hw, wood)
    draw_paracarri(img, cx, hw)
    COLATURE.append((cx - hw - 20, cx + hw + 20, z_imp + ry + 20))


def draw_murata(img, cx, y0, y1, hw):
    """Finestra murata: resta la cornice in pietra, dentro tufo e intonaco rappezzato."""
    registra(t="murata", cx=cx, y0=y0, h=y1 - y0, hw=hw)
    fill_rect(img, cx - hw - 10, y0, cx + hw + 10, y1 + 6, STONE)
    fill_rect(img, cx - hw - 16, y0 - 7, cx + hw + 16, y0 + 2, STONE_HI)
    fill_rect(img, cx - hw - 15, y1 + 4, cx + hw + 15, y1 + 14, STONE_HI)
    H, W, _ = img.shape
    m = muratura(max(1, int(y1 - y0)), 2 * hw, np.random.default_rng(int(cx + y0)))
    img[int(y0):int(y1), int(cx - hw):int(cx + hw)] = m * 0.95
    mult_rect(img, cx - hw, y0, cx + hw, y0 + int((y1 - y0) * 0.45), 1.15)        # rappezzo d'intonaco in basso


def _arco_mask(H, W, cx, y0, y_imp, rx, ry):
    """Vano ad arco: rettangolo da y0 a y_imp e mezzo ellisse sopra (y cresce verso l'alto)."""
    yy, xx = np.mgrid[0:H, 0:W]
    rett = (np.abs(xx - cx) <= rx) & (yy >= y0) & (yy < y_imp)
    arco = (((xx - cx) / max(rx, 1)) ** 2 + ((yy - y_imp) / max(ry, 1)) ** 2 <= 1) & (yy >= y_imp)
    return rett | arco


SANTI = ("madonna", "paolo", "antonio", "cuore")
SORGENTI_EDICOLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sorgenti", "edicole")
_IMMAGINI = {}


def _immagine(nome):
    """Immagine di Tools/sorgenti/edicole come array float (y=0 in basso), in cache."""
    if nome not in _IMMAGINI:
        im = bpy.data.images.load(os.path.join(SORGENTI_EDICOLE, nome + ".png"), check_existing=False)
        w, h = im.size
        _IMMAGINI[nome] = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[:, :, :3].copy()
        bpy.data.images.remove(im)
    return _IMMAGINI[nome]


def _riduci(a, h, w):
    """Riduzione per media d'area (niente scalettature da pixel art)."""
    sh, sw, _ = a.shape
    ys = (np.arange(h + 1) * sh / h).astype(int)
    xs = (np.arange(w + 1) * sw / w).astype(int)
    c = np.zeros((sh + 1, sw + 1, 3), np.float32)
    c[1:, 1:] = a.cumsum(0).cumsum(1)
    s_ = c[ys[1:]][:, xs[1:]] - c[ys[:-1]][:, xs[1:]] - c[ys[1:]][:, xs[:-1]] + c[ys[:-1]][:, xs[:-1]]
    n = ((ys[1:] - ys[:-1])[:, None] * (xs[1:] - xs[:-1])[None, :]).astype(np.float32)
    return s_ / np.maximum(n, 1)[..., None]


def _santo(img, cx, yb, hw, ht, santo, ceramica=False, vetro=False, arco=True):
    """Immagine sacra dentro la nicchia ad arco (larga 2hw, alta ht dal fondo yb): dipinti veri di pubblico dominio
    (Madonna orante da Quentin Massys, Sacro Cuore di Pompeo Batoni, Sant'Antonio di Murillo, San Paolo),
    vedi Tools/sorgenti/edicole/LEGGIMI.md. ceramica: maiolica bianca e blu (edicole barocche).
    vetro: riflesso di una strada vera (Palermo, Poly Haven) sopra, più forte in una fascia diagonale."""
    H, W, _ = img.shape
    x0, y0 = int(cx - hw), int(yb)
    w, h = int(2 * hw), int(min(ht, H - y0))
    quadro = _riduci(_immagine("santo_" + santo), h, w)
    if ceramica:
        lum = quadro.mean(axis=2, keepdims=True)
        lum = np.clip((lum - lum.min()) / max(1e-3, float(lum.max() - lum.min())), 0, 1)
        quadro = np.array((0.16, 0.30, 0.62), np.float32) * (1 - lum) + np.array((0.96, 0.96, 0.93), np.float32) * lum
    if vetro:
        rifl = _riduci(_immagine("riflesso_vetro"), h, w)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        banda = np.exp(-((xx - yy * 0.6 - w * 0.1) / (w * 0.18)) ** 2)        # luce di sbieco sul vetro
        a = (0.16 + 0.45 * banda)[..., None]
        quadro = quadro * (1 - a) + rifl * a
    m = (_arco_mask(H, W, cx, yb, yb + ht - hw, hw, hw)[y0:y0 + h, x0:x0 + w] if arco
         else np.ones((h, w), bool))
    sub = img[y0:y0 + h, x0:x0 + w]
    sub[m] = quadro[m]
    # ombra della nicchia: il quadro è incassato, l'arco fa ombra in alto e ai lati
    ombra = np.ones((h, w), np.float32)
    ombra[-6:] *= np.linspace(1.0, 0.6, 6)[:, None]
    ombra[:, :3] *= 0.75
    sub[m] *= ombra[m][:, None]


def pannelli_edicole():
    """Quadri delle edicole votive (modelli 3D edicola_* di Tools/modelli/kit_facciate.py): per ogni santo
    la versione dietro il vetro (col riflesso di una strada vera), senza vetro (teca aperta) e in maiolica
    (edicole barocche); più la toppa di calce bianca con l'orlo irregolare (trasparente fuori)."""
    import os as _os
    cartella = _os.path.join(OUT, "edicole")
    _os.makedirs(cartella, exist_ok=True)
    w, h = 128, 200                                  # 2hw x (h + hw) delle nicchie, in proporzione
    for santo in SANTI:
        for var in ("vetro", "nudo", "ceramica"):
            img = np.zeros((h, w, 3), np.float32)
            _santo(img, w / 2, 0, w / 2, h, santo, ceramica=var == "ceramica", vetro=var == "vetro", arco=False)
            save_png(img, _os.path.join("edicole", f"{santo}_{var}.png"))
    rng = np.random.default_rng(5)
    H = W = 256
    calce = load_base("intonaco_calce", H, W)
    calce = calce if calce is not None else np.full((H, W, 3), 0.93, np.float32)
    calce = np.clip(calce / calce.reshape(-1, 3).mean(axis=0) * np.array((0.94, 0.93, 0.90), np.float32), 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bordo = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    alfa = (bordo > 14 + (frattale(H, W, rng, 12, 4, 0.6) - 0.5) * 40).astype(np.float32)
    rgba = np.concatenate([calce, alfa[..., None]], axis=2)
    im = bpy.data.images.new("toppa", W, H, alpha=True)
    im.pixels[:] = rgba.ravel()
    im.file_format = "PNG"
    im.filepath_raw = _os.path.join(cartella, "toppa.png")
    im.save()
    bpy.data.images.remove(im)


def draw_cavi(img, rng, y):
    """Cavi della luce e del telefono tesi sulla facciata, con le staffe ogni campata (periodici su 512 px)."""
    H, W, _ = img.shape
    for k, dy in enumerate((0, 7)):
        freccia = rng.uniform(3, 7)
        for x in range(W):
            t = (x % 256) / 256.0
            yc = int(y + dy - freccia * 4 * t * (1 - t))
            if 0 <= yc < H - 1:
                img[yc, x] *= 0.35
                img[yc + 1, x] *= 0.85
        for x in (0, 256):
            fill_rect(img, x - 2, y + dy - 2, x + 3, y + dy + 4, (0.92, 0.92, 0.90))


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
    # paesi di mare (Otranto, Gallipoli): calce rifatta ogni anno, più bianca; Lecce: rosa-pesca scrostato
    "bianco": (0.97, 0.965, 0.95), "pesca": (0.91, 0.77, 0.64),
    # case color pastello sul lungomare (Santa Maria al Bagno)
    "verdino": (0.80, 0.85, 0.76), "lilla": (0.84, 0.79, 0.84),
}
PERSIANE = {
    "verde": SHUTTER_G, "marrone": SHUTTER_B, "grigio": np.array((0.52, 0.55, 0.54), dtype=np.float32),
    "azzurro": np.array((0.33, 0.48, 0.58), dtype=np.float32), "avorio": np.array((0.84, 0.81, 0.72), dtype=np.float32),
    "bordeaux": np.array((0.42, 0.16, 0.14), dtype=np.float32),
}
# id: (colore, persiane, finestra piano nobile, finestra piani sopra, portone, marcapiano)
# Centro storico salentino (riferimenti: foto del centro di Galatina su Wikimedia Commons). Quattro tipi:
#  corte   - casa a corte: muro a calce quasi cieco, portale ad arco a raggiera con ventaglio e paracarri,
#            finestrella alta con grata, finestre murate, edicola votiva, balconcino (mignano)
#  schiera - casa popolare a schiera: porta rettangolare col sopraluce, cornici in intonaco, zoccolo grigio
#  palazzo - palazzo signorile: piano terra bugnato, portale barocco con stemma, lesene, finestre col timpano,
#            balconi su mensoloni con ringhiera panciuta
#  bottega - piano terra con due botteghe ad arco
# degrado: "" tenuta, "tufo" vecchia, "rudere", "strati" (tinte vecchie sfogliate), "muratura" (tufo a vista)
def _s(tipo, colore, pers, degrado="", timpano="tri", portale="raggiera", zona="", corn=None, balaustra=False,
       lungo=False, beccatelli=False):
    """zona: "" ovunque, "lecce" (Lecce, Nardò, Galatone, Copertino, Maglie), "costa" (paesi di mare);
    corn: colore della fascia dipinta attorno alle finestre (None: pietra o intonaco secondo il tipo)."""
    return {"tipo": tipo, "colore": colore, "pers": pers, "degrado": degrado, "timpano": timpano, "portale": portale,
            "zona": zona, "corn": corn, "balaustra": balaustra, "lungo": lungo, "beccatelli": beccatelli}


GIALLO_C, AZZURRO_C, BIANCO_C = (0.93, 0.80, 0.45), (0.55, 0.72, 0.84), (0.97, 0.96, 0.94)


STILI_STORICI = {
    "s1": _s("corte", "calce", "verde"), "s2": _s("corte", "calce", "marrone", "strati"),
    "s3": _s("corte", "panna", "verde", "tufo"), "s4": _s("corte", "calce", "grigio", "rudere"),
    "s5": _s("corte", "ocra", "marrone"), "s6": _s("schiera", "calce", "verde"),
    "s7": _s("schiera", "calce", "bordeaux", "tufo"), "s8": _s("schiera", "panna", "azzurro"),
    "s9": _s("schiera", "rosa", "verde", "strati"), "s10": _s("schiera", "calce", "marrone", "rudere"),
    "s11": _s("schiera", "giallo", "verde"), "s12": _s("palazzo", "pietra", "verde", "", "tri", "barocco"),
    "s13": _s("palazzo", "panna", "marrone", "", "curvo", "barocco"), "s14": _s("palazzo", "ocra", "verde", "strati", "tri"),
    "s15": _s("palazzo", "calce", "grigio", "", "curvo", "barocco"), "s16": _s("palazzo", "rosa", "verde", "tufo", "tri"),
    "s17": _s("bottega", "calce", "verde"), "s18": _s("bottega", "panna", "marrone", "tufo"),
    "s19": _s("bottega", "calce", "bordeaux", "rudere"), "s20": _s("corte", "muratura", "marrone", "muratura"),
    "s21": _s("schiera", "muratura", "verde", "muratura"), "s22": _s("palazzo", "giallo", "azzurro", "rudere", "curvo", "barocco"),
    # Lecce e i centri del barocco leccese (foto "Streets in Lecce", Wikimedia Commons):
    #  l1 palazzo in pietra leccese a vista con balconi a balaustra su mensoloni (via Palmieri)
    #  l2 palazzetto in pietra con balconcino in ferro e portone in legno (via dei Perroni)
    #  l3 casa rosa-pesca con l'intonaco che cade a strati (via Paladini)
    #  l4 corte vecchia a pietrame irregolare (dietro San Matteo)
    #  l5 palazzo a intonaco panna, balaustra e timpani curvi
    "l1": _s("palazzo", "pietra", "verde", "", "curvo", "barocco", "lecce", balaustra=True),
    "l2": _s("schiera", "pietra", "marrone", "", zona="lecce", corn="pietra"),
    "l3": _s("schiera", "pesca", "verde", "strati", zona="lecce"),
    "l4": _s("corte", "pietrame", "marrone", "muratura", zona="lecce"),
    "l5": _s("palazzo", "panna", "verde", "tufo", "curvo", "barocco", "lecce", balaustra=True),
    # paesi di mare (foto di Otranto e Santa Maria al Bagno): calce bianchissima, fasce dipinte attorno alle
    # finestre, persiane verdi o azzurre, case color pastello sul lungomare con le cornici bianche
    "c1": _s("schiera", "bianco", "verde", zona="costa", corn=GIALLO_C),
    "c2": _s("schiera", "bianco", "azzurro", zona="costa", corn=AZZURRO_C),
    "c3": _s("corte", "bianco", "verde", "tufo", zona="costa"),
    "c4": _s("palazzo", "bianco", "verde", "", "curvo", "raggiera", "costa"),
    "c5": _s("schiera", "verdino", "avorio", zona="costa", corn=BIANCO_C),
    "c6": _s("schiera", "lilla", "verde", "strati", zona="costa", corn=BIANCO_C),
    "c7": _s("bottega", "bianco", "azzurro", "rudere", zona="costa"),
    #  l6 palazzo col balcone lungo su tutto il piano nobile (municipio di Maglie, palazzi di via Basilica a Otranto)
    #  l7 palazzo a calce con la fila di beccatelli sotto il cornicione (Galatone, palazzo marchesale)
    #  c8 casa a calce con il balcone a balaustra in pietra (Otranto)
    "l6": _s("palazzo", "pietra", "verde", "", "tri", "barocco", "lecce", lungo=True),
    "l7": _s("palazzo", "calce", "marrone", "tufo", "tri", "raggiera", "lecce", beccatelli=True),
    "c8": _s("schiera", "bianco", "verde", zona="costa", corn=BIANCO_C, balaustra=True),
}
# id: (colore, tapparelle, telaio)
STILI_RECENTI = {
    "r1": ("calce", (0.80, 0.80, 0.78), (0.92, 0.92, 0.90)),
    "r2": ("panna", (0.74, 0.66, 0.52), (0.40, 0.30, 0.22)),
    "r3": ("giallo", (0.62, 0.63, 0.62), (0.92, 0.92, 0.90)),
    "r4": ("rosa", (0.90, 0.88, 0.84), (0.92, 0.92, 0.90)),
    "r5": ("grigio", (0.40, 0.41, 0.42), (0.30, 0.31, 0.33)),
    "r6": ("ocra", (0.74, 0.66, 0.52), (0.55, 0.42, 0.30)),
    "r7": ("bianco", (0.86, 0.86, 0.84), (0.36, 0.55, 0.70)),    # villette al mare: infissi azzurri
    "r8": ("bianco", (0.55, 0.42, 0.30), (0.92, 0.92, 0.90)),
    "r9": ("pesca", (0.80, 0.80, 0.78), (0.92, 0.92, 0.90)),
}
ZONA_RECENTI = {"r7": "costa", "r8": "costa", "r9": "lecce"}


def tinta(colore, rng):
    """Sfondo d'intonaco: la foto della calce ricolorata (resta la grana vera), o il procedurale."""
    def _bg(h, w, r):
        if colore == "muratura":
            return muratura(h, w, r)
        if colore == "pietrame":
            return pietrame(h, w, r)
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


def pietrame(H, W, rng, n=None):
    """Muro a pietrame irregolare (case rurali e corti vecchie, foto di Lecce): pietre di tufo di misure diverse,
    più larghe che alte, con la malta grossa in mezzo. Celle di Voronoi schiacciate, ripetibile in orizzontale."""
    n = n or H * W // 520
    px = rng.uniform(0, W, n).astype(np.float32)
    py = rng.uniform(0, H, n).astype(np.float32)
    tono = rng.uniform(0.86, 1.08, n).astype(np.float32)
    px3 = np.concatenate([px - W, px, px + W]); py3 = np.concatenate([py, py, py]); t3 = np.concatenate([tono] * 3)
    d1 = np.empty((H, W), np.float32); d2 = np.empty((H, W), np.float32); idx = np.empty((H, W), np.int32)
    # contorni deformati da un rumore: pietre tonde e storte, non poligoni
    wx = (frattale(H, W, rng, 8, 3, 0.5) - 0.5).astype(np.float32) * 14
    wy = (frattale(H, W, rng, 8, 3, 0.5) - 0.5).astype(np.float32) * 9
    xs = np.arange(W, dtype=np.float32)
    for y0 in range(0, H, 32):
        ys = np.arange(y0, min(H, y0 + 32), dtype=np.float32)
        X = xs[None, :] + wx[y0:y0 + len(ys)]
        Y = ys[:, None] + wy[y0:y0 + len(ys)]
        dx = X[..., None] - px3[None, None, :]
        dy = (Y[..., None] - py3[None, None, :]) * 1.7               # pietre più larghe che alte
        d = dx * dx + dy * dy
        o = np.argpartition(d, 1, axis=2)[..., :2]
        a = np.take_along_axis(d, o, 2)
        sw = a[..., 0] > a[..., 1]
        i0 = np.where(sw, o[..., 1], o[..., 0]); a0 = np.minimum(a[..., 0], a[..., 1]); a1 = np.maximum(a[..., 0], a[..., 1])
        d1[y0:y0 + len(ys)], d2[y0:y0 + len(ys)], idx[y0:y0 + len(ys)] = np.sqrt(a0), np.sqrt(a1), i0
    tufo = load_base("tufo", H, W, scale=2)
    if tufo is None:
        tufo = np.full((H, W, 3), 0.8, np.float32)
    img = np.clip(tufo / tufo.reshape(-1, 3).mean(axis=0) * np.array((0.80, 0.72, 0.56), np.float32), 0, 1)
    # ogni pietra ha il suo colore: tufo giallo, calcare grigio, qualche pietra bruciata dal sole
    tinte = np.array([(1.0, 1.0, 1.0), (0.93, 0.95, 1.02), (1.04, 0.98, 0.88), (0.88, 0.86, 0.84)], np.float32)
    t_idx = rng.integers(0, len(tinte), n)
    img *= (t3[idx][..., None] * tinte[np.concatenate([t_idx] * 3)][idx])
    bordo = d2 - d1
    # pietra bombata: luce dall'alto (y cresce verso l'alto nella texture), ombra sotto e verso la malta
    ys = np.arange(H, dtype=np.float32)[:, None]
    alto = np.clip((ys - py3[idx]) / 9.0, -1, 1)
    img *= (0.94 + 0.10 * alto)[..., None]
    img *= np.clip(0.62 + bordo / 9.0, 0.62, 1.0)[..., None] ** 0.6
    grana = frattale(H, W, rng, 48, 3, 0.6)                                  # pori e alveoli del tufo
    img *= (0.93 + 0.14 * grana)[..., None]
    # colore medio delle pietre riportato al tufo chiaro delle foto (le ombre sopra lo scurivano troppo)
    img *= np.array((0.80, 0.72, 0.57), np.float32) / img[d2 - d1 >= 4.0].mean(axis=0)
    # malta grossa e incassata, con granelli
    malta = bordo < 4.0
    m = np.array((0.66, 0.62, 0.55), np.float32) * (0.8 + 0.2 * rng.random((int(malta.sum()), 1))).astype(np.float32)
    img[malta] = m
    sotto = np.zeros_like(malta); sotto[:-1] = malta[:-1] & ~malta[1:]       # malta subito sotto una pietra: ombra
    for k in range(3):
        img[np.roll(sotto, -k, 0)] *= 0.72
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


def draw_railing(img, cx, y0, hw, mensoloni=False, balaustra=False):
    """Ringhiera in ferro dipinta davanti a una portafinestra (balconcino). mensoloni: balcone dei palazzi
    su tre mensoloni scolpiti in pietra leccese e ringhiera panciuta ("a petto d'oca").
    balaustra: parapetto in pietra a colonnine (palazzi di Lecce e Nardò)."""
    spec = dict(t="balcone", cx=cx, y0=y0, hw=hw, mensoloni=bool(mensoloni))
    if balaustra:
        spec["balaustra"] = True
    registra(**spec)
    if mensoloni:
        for mx in np.linspace(cx - hw - 6, cx + hw + 6, max(3, round((2 * hw + 12) / 90) + 1)):
            for k, (w_, h_) in enumerate(((9, 10), (7, 10), (5, 12))):
                fill_rect(img, mx - w_, y0 - 8 - 10 * k - h_, mx + w_, y0 - 8 - 10 * k, STONE if k % 2 else STONE_HI)
            mult_rect(img, mx - 9, y0 - 46, mx + 9, y0 - 40, 0.75)
    fill_rect(img, cx - hw - 20, y0 - 8, cx + hw + 20, y0, STONE_HI)          # lastra del balconcino
    mult_rect(img, cx - hw - 20, y0 - 16, cx + hw + 20, y0 - 8, 0.72)        # ombra sotto
    if balaustra:
        H, W, _ = img.shape
        xa, xb = int(cx - hw - 20), int(cx + hw + 20)
        mult_rect(img, xa, y0, xb, y0 + 58, 0.55)                            # ombra dietro le colonnine
        fill_rect(img, xa, y0, xb, y0 + 7, STONE_SH)                         # zoccolo
        yy = np.arange(y0 + 7, y0 + 56)
        prof = 2.0 + 2.6 * np.sin(np.clip((yy - y0 - 7) / 49.0, 0, 1) * np.pi) ** 1.5   # colonnina a vaso
        for gx in range(xa + 7, xb - 4, 11):
            for y, r in zip(yy, prof):
                if 0 <= y < H:
                    img[y, max(0, int(gx - r)):min(W, int(gx + r) + 1)] = STONE
                    img[y, max(0, int(gx - r)):max(0, int(gx - r)) + 1] = STONE_HI
        fill_rect(img, xa - 2, y0 + 56, xb + 2, y0 + 66, STONE_HI)          # corrimano in pietra
        mult_rect(img, xa - 2, y0 + 56, xb + 2, y0 + 58, 0.8)
        for x0 in (xa, xb - 6):                                              # pilastrini alle estremità
            fill_rect(img, x0, y0 + 7, x0 + 6, y0 + 56, STONE)
        COLATURE.append((xa, xb, y0 - 16))
        return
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


def facciata_storica(st, seed):
    """Piani sopra, 512x1024 = 4 fasce da 3.8 m: piano nobile, due piani normali diversi, ultimo piano (finestre basse)."""
    tipo, colore = st["tipo"], st["colore"]
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(1024, 512, rng)
    sh = PERSIANE[st["pers"]]
    palazzo = tipo == "palazzo"
    corn = st.get("corn") or ("intonaco" if tipo == "schiera" else "pietra")
    sasso = colore in ("pietra", "muratura", "pietrame")
    if palazzo:                                                     # lesene in pietra leccese ai lati
        for x0 in (0, 498):
            fill_rect(img, x0, 0, x0 + 14, 1024, STONE)
            fill_rect(img, x0 + (0 if x0 else 12), 0, x0 + (2 if x0 else 14), 1024, STONE_SH)
    for fascia in range(4):
        sub = img[fascia * 256:(fascia + 1) * 256]
        if palazzo and fascia < 3:
            fill_rect(sub, 0, 256 - 14, 512, 256, STONE)
            fill_rect(sub, 0, 256 - 16, 512, 256 - 14, STONE_SH)
            mult_rect(sub, 0, 256 - 24, 512, 256 - 16, 0.86)
        else:
            mult_rect(sub, 0, 256 - 6, 512, 256, 0.9)
        if fascia == 0 and not palazzo:
            draw_cavi(sub, rng, 236)
        for i, cx in enumerate((128, 384)):
            aperta = (i == 1) != (fascia % 2 == 1)
            if fascia == 3:
                draw_window(sub, cx, 92, 190, 30, sh, open_shutters=aperta, cornice=corn)
            elif palazzo and fascia == 0:
                draw_window(sub, cx, 14, 214, 36, sh, open_shutters=True, timpano=st["timpano"])
                if st.get("lungo"):
                    if i == 1:                                           # un balcone solo da una campata all'altra
                        draw_railing(sub, 256, 14, 214, mensoloni=True, balaustra=st.get("balaustra", False))
                else:
                    draw_railing(sub, cx, 14, 36, mensoloni=True, balaustra=st.get("balaustra", False))
            elif palazzo and fascia == 1:
                draw_window(sub, cx, 62, 204, 34, sh, open_shutters=aperta,
                            timpano="curvo" if st["timpano"] == "tri" else "tri")
            elif fascia == 0 and i == 0:
                # come nelle case vere: un solo balcone, al primo piano e sopra il portone
                draw_window(sub, cx, 14, 214, 34, sh, open_shutters=True, cornice=corn)
                draw_railing(sub, cx, 14, 34, balaustra=st.get("balaustra", False))
            elif not palazzo and fascia >= 1 and i == 1 and rng.random() < 0.3:
                draw_murata(sub, cx, 62, 196, 32)
            else:
                draw_window(sub, cx, 62, 204, 34, sh, open_shutters=aperta, cornice=corn,
                            arched=tipo != "schiera" and fascia == 2)
        if fascia == 3 and st.get("beccatelli"):
            # beccatelli: mensolette in pietra a tre gradoni sotto il cornicione, come una merlatura rovesciata
            fill_rect(sub, 0, 244, 512, 256, STONE)
            for bx in range(8, 512, 32):
                for k, (w_, h_) in enumerate(((10, 8), (8, 8), (6, 8))):
                    fill_rect(sub, bx - w_, 244 - 8 * (k + 1), bx + w_, 244 - 8 * k, STONE_HI if k == 0 else STONE)
                mult_rect(sub, bx - 6, 212, bx + 6, 220, 0.72)
            mult_rect(sub, 0, 242, 512, 244, 0.7)
        invecchia(sub, rng, storico=not sasso, marcapiano_y=256 - 16 if palazzo else None,
                  grado=GRADO.get(st["degrado"], 0), cima=fascia == 3)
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
            if i == 0:   # condominio: balconi in colonna a ogni piano, sopra il garage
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


def piano_terra_storico(st, seed, vecchio=False):
    tipo, colore = st["tipo"], st["colore"]
    rng = np.random.default_rng(seed)
    img = tinta(colore, rng)(256, 512, rng)
    palazzo = tipo == "palazzo"
    if palazzo:
        bugnato(img, 256 - 18)
    elif st["degrado"] in ("tufo", "rudere") or vecchio:
        zoc = load_base("tufo", 64, 512, scale=2)
        img[0:64, :] = zoc if zoc is not None else tufo_wall(64, 512, rng)
        fill_rect(img, 0, 62, 512, 67, STONE_HI)
    elif colore not in ("muratura", "pietrame", "pietra"):
        # zoccolatura grigia (pietra di Trani o cemento dipinto) delle case a calce
        fill_rect(img, 0, 0, 512, 40, (0.60, 0.60, 0.58))
        fill_rect(img, 0, 40, 512, 43, (0.70, 0.70, 0.68))
        img[0:40] *= (0.92 + 0.08 * frattale(40, 512, rng, 4, 4, 0.6)[..., None])
    mult_rect(img, 0, 0, 512, 14, 0.82)
    if palazzo:
        fill_rect(img, 0, 256 - 16, 512, 256, STONE)
        fill_rect(img, 0, 256 - 18, 512, 256 - 16, STONE_SH)
    else:
        fill_rect(img, 0, 256 - 8, 512, 256, np.minimum(np.median(img.reshape(-1, 3), axis=0) * 1.05, 1))
        mult_rect(img, 0, 256 - 12, 512, 256 - 8, 0.82)
    verde = np.array((0.20, 0.36, 0.30), dtype=np.float32)
    wood = (verde if st["pers"] == "verde" and rng.random() < 0.6 else WOOD) * float(rng.uniform(0.82, 1.05))
    sh = PERSIANE[st["pers"]]
    if tipo == "corte":
        draw_portale(img, 128, 0, 214, 48, wood, "raggiera")
        draw_window(img, 384, 140, 200, 22, sh, grille=True)                  # finestrella alta della corte
    elif tipo == "schiera":
        draw_rect_door(img, 128, 0, 196, 40, wood)
        draw_window(img, 384, 86, 200, 32, sh, grille=True, cornice=st.get("corn") or "intonaco")
    elif tipo == "palazzo":
        draw_portale(img, 128, 0, 216, 48, wood, st["portale"])
        draw_window(img, 384, 90, 204, 34, sh, grille=True)
    else:
        draw_door(img, 128, 0, 206, 50, wood)
        draw_door(img, 384, 0, 206, 50, wood * 0.9)
    g = GRADO.get(st["degrado"], 0)
    invecchia(img, rng, terra=not palazzo or vecchio, storico=colore not in ("pietra", "muratura", "pietrame") and not palazzo,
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

    def stile(sid, storico, intonaco, su_fn, pt_fn, pt_v_fn, zona=""):
        FASCE.clear()
        ELEMENTI.clear()
        save_png(su_fn(), f"facciata_{sid}.png")
        su = list(FASCE)
        save_png(pt_fn(), f"facciata_pt_{sid}.png")
        pt = prendi_elementi()
        save_png(pt_v_fn(), f"facciata_pt_{sid}_v.png")
        pt_v = prendi_elementi()
        stili.append({"id": sid, "storico": storico, "intonaco": intonaco, "vecchio": True, "zona": zona,
                      "su": [{"e": f} for f in su], "pt": pt, "pt_v": pt_v})

    for k, (sid, st) in enumerate(STILI_STORICI.items()):
        stile(sid, True, "pietra" if st["colore"] == "pietra" else "intonaco_" + st["colore"],
              lambda: facciata_storica(st, 300 + k), lambda: piano_terra_storico(st, 400 + k),
              lambda: piano_terra_storico(st, 700 + k, vecchio=True), st["zona"])
    for k, (sid, st) in enumerate(STILI_RECENTI.items()):
        stile(sid, False, "intonaco_" + st[0],
              lambda: facciata_recente(st, 500 + k), lambda: piano_terra_recente(st, 600 + k),
              lambda: piano_terra_recente(st, 800 + k, vecchio=True), ZONA_RECENTI.get(sid, ""))
    # intonaci lisci dei colori nuovi (lati corti e muri ciechi)
    rng = np.random.default_rng(7)
    for colore in COLORI:
        if colore != "calce":
            save_png(tinta(colore, rng)(256, 256, rng), f"intonaco_{colore}.png")
    save_png(muratura(255, 272, rng), "intonaco_muratura.png")
    save_png(pietrame(256, 256, rng), "intonaco_pietrame.png")
    pannelli_edicole()
    json.dump({"stili": stili}, open(os.path.join(OUT, "..", "facciate.json"), "w", encoding="utf-8"), indent=0)
    json.dump(KIT, open(os.path.join(HERE, "modelli", "kit_facciate.json"), "w", encoding="utf-8"), indent=1)
    print(f"Varianti facciate: {len(stili)} stili, {len(KIT)} pezzi del kit")


def _righe(rng, W, lmin, lmax):
    """Lunghezze casuali che sommano esattamente a W (riga di lastre ripetibile in orizzontale)."""
    out = []
    while sum(out) < W:
        out.append(int(rng.integers(lmin, lmax + 1)))
    out[-1] -= sum(out) - W
    if out[-1] < lmin // 2 and len(out) > 1:
        out[-2] += out.pop()
    return out


def chianche(N=512, riga=32, seed=11):
    """Chianche del centro storico (pietra di Cursi / leccese): file da ~40 cm di lastre lunghe 45-90 cm,
    sfalsate, ognuna col suo tono, consumate e lucidate dal passaggio, fughe sporche, qualche spigolo rotto
    e qualche lastra crepata. 512 px = 6.25 m (UV mondo 0.16)."""
    rng = np.random.default_rng(seed)
    img = np.ones((N, N, 3), dtype=np.float32) * np.array((0.74, 0.72, 0.66), dtype=np.float32)
    grana = frattale(N, N, rng, 16, 5, 0.55)
    macchie = frattale(N, N, rng, 3, 6, 0.6)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for r in range(N // riga):
        y0 = r * riga
        x = int(rng.integers(0, 60))
        for l in _righe(rng, N, 48, 96):
            tono = np.array((0.75, 0.73, 0.67), dtype=np.float32) * rng.uniform(0.91, 1.04)
            tono = tono * np.array((1, 1, rng.uniform(0.96, 1.03)), dtype=np.float32)
            xs = np.arange(x, x + l) % N
            blk = img[y0:y0 + riga][:, xs]
            # bordi della lastra più scuri, centro lucidato più chiaro
            ly, lx = np.mgrid[0:riga, 0:l].astype(np.float32)
            d = np.minimum(np.minimum(lx, l - 1 - lx), np.minimum(ly, riga - 1 - ly))
            lucido = np.clip(d / 6.0, 0, 1)
            blk[:] = tono * (0.84 + 0.2 * lucido)[..., None]
            if rng.random() < 0.08:                                   # spigolo rotto
                cx_, cy_ = (0 if rng.random() < 0.5 else l - 1), (0 if rng.random() < 0.5 else riga - 1)
                rotto = (lx - cx_) ** 2 + (ly - cy_) ** 2 < rng.uniform(16, 60)
                blk[rotto] *= 0.62
            if rng.random() < 0.04:                                   # crepa in diagonale
                t = np.linspace(0, 1, 60)
                cxs = (t * l + 3 * np.sin(t * 9)).astype(int).clip(0, l - 1)
                cys = (t * riga * rng.uniform(0.3, 1)).astype(int).clip(0, riga - 1)
                blk[cys, cxs] *= 0.55
            img[y0:y0 + riga, xs] = blk
            img[y0:y0 + riga, xs[:1]] = (0.40, 0.38, 0.34)            # fuga verticale
            x += l
        img[y0:y0 + 1] = (0.40, 0.38, 0.34)                           # fuga orizzontale
    img *= (1 + 0.09 * grana)[..., None]
    img *= (1 - 0.10 * np.clip(macchie, 0, 1))[..., None]              # sporco e umido a chiazze larghe
    # macchie scure (olio, gomme) qua e là
    for _ in range(18):
        cx_, cy_, rr = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(2, 7)
        m = ((xx - cx_) ** 2 + (yy - cy_) ** 2) < rr * rr
        img[m] *= rng.uniform(0.7, 0.88)
    return np.clip(img, 0, 1)


def mattonelle(N=512, lato=32, seed=12):
    """Marciapiede dei quartieri: mattonelle di cemento (graniglia) da ~40 cm, grigio caldo, con fughe sottili,
    qualche mattonella rifatta di un altro tono, crepe, gomme da masticare e macchie. 512 px = 6.25 m."""
    rng = np.random.default_rng(seed)
    n = N // lato
    base = np.array((0.68, 0.67, 0.63), dtype=np.float32)
    img = np.zeros((N, N, 3), dtype=np.float32)
    for i in range(n):
        for j in range(n):
            t = base * rng.uniform(0.94, 1.04)
            if rng.random() < 0.05:
                t = t * np.array((1.06, 1.03, 0.95)) if rng.random() < 0.5 else t * 0.86   # mattonella rifatta
            img[i * lato:(i + 1) * lato, j * lato:(j + 1) * lato] = t
            if rng.random() < 0.06:
                cy_ = i * lato + int(rng.integers(4, lato - 4))
                img[cy_:cy_ + 1, j * lato:(j + 1) * lato] *= 0.6
    # graniglia: puntini chiari e scuri
    pun = rng.random((N, N))
    img[pun < 0.05] *= 0.82
    img[pun > 0.96] = np.minimum(img[pun > 0.96] * 1.15, 1)
    for k in range(n):
        img[k * lato:k * lato + 1] *= 0.62
        img[:, k * lato:k * lato + 1] *= 0.62
        img[k * lato + 1:k * lato + 2] *= 1.06
        img[:, k * lato + 1:k * lato + 2] *= 1.06
    img *= (1 + 0.06 * frattale(N, N, rng, 12, 5, 0.55))[..., None]
    img *= (1 - 0.12 * np.clip(frattale(N, N, rng, 3, 6, 0.6), 0, 1))[..., None]
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for _ in range(40):                                                   # gomme e macchie
        cx_, cy_, rr = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(1, 3) if rng.random() < 0.7 else rng.uniform(4, 10)
        m = ((xx - cx_) ** 2 + (yy - cy_) ** 2) < rr * rr
        img[m] *= rng.uniform(0.55, 0.85)
    return np.clip(img, 0, 1)


def cordolo(N=256, seed=13):
    """Cordolo in pietra di Trani: un blocco per metro (u 0..1 = 1 m), fronte alto 15 cm (v 0..0.15 = 38 px):
    sporco in basso dove batte l'asfalto, spigolo in alto consumato e chiaro, scheggiature."""
    rng = np.random.default_rng(seed)
    img = np.ones((N, N, 3), dtype=np.float32) * np.array((0.84, 0.82, 0.77), dtype=np.float32)
    img *= (1 + 0.07 * frattale(N, N, rng, 8, 5, 0.55))[..., None]
    yy = np.mgrid[0:N, 0:N][0].astype(np.float32)
    img *= (0.72 + 0.28 * np.clip(yy / 30.0, 0, 1))[..., None]          # sporco della strada in basso
    img[34:38] = np.minimum(img[34:38] * 1.1, 1)                          # spigolo consumato
    img[:, 0:3] *= 0.55                                                   # giunto tra i blocchi
    for _ in range(6):
        x = int(rng.integers(4, N - 10))
        img[30:38, x:x + int(rng.integers(3, 9))] *= 0.75
    return np.clip(img, 0, 1)


def pavimenti():
    save_png(chianche(), "basolato.png")
    save_png(mattonelle(), "lastrico.png")
    save_png(cordolo(), "cordolo.png")
    print("Pavimenti: basolato (chianche), lastrico (mattonelle), cordolo")


if __name__ == "__main__":
    import sys
    if "--pavimenti" in sys.argv:
        pavimenti()
    elif "--varianti" in sys.argv:
        varianti()
    else:
        main(force_procedural="--procedurale" in sys.argv)
