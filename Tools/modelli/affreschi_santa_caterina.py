"""
Texture VERE e COERENTI della Basilica di Santa Caterina d'Alessandria (Galatina), da 46 foto di Wikimedia Commons:
- facciata (portale maggiore e rosone, portali laterali, intonaco caldo)
- pareti affrescate delle 3 campate della navata centrale (1: Apocalisse, 2: Genesi, 3: Nuovo Testamento)
  ricomposte con vera impaginazione architettonica trecentesca (lunetta gotica, archi dipinti, fasce cosmatesche,
  zoccolo a finti marmi/velarium al posto delle panche/transenne fotografate)
- controfacciata pulita, pilastri con stemma Orsini (senza panche in basso), sottarchi decorati (sc_sottarco),
  pareti delle navatelle affrescate (sc_navatella), arco trionfale (sc_arco_trionfale),
  volte a crociera (sc_volta_c1/c2/c3), presbiterio (Storie di Santa Caterina senza lacune bianche) e volta stellata.

Escono come sc_<nome>.jpg in Tools/modelli/texture (per Blender) e in Resources/Salento/Textures (Unity).
Autori e licenze: Tools/modelli/texture/LEGGIMI_santa_caterina.md

    blender -b --python Tools/modelli/affreschi_santa_caterina.py
Le foto scaricate restano in Tools/ref_models/santa_caterina/ (non si riscaricano).
"""
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import bpy
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
CACHE = os.path.join(RADICE, "Tools", "ref_models", "santa_caterina")
OUT = [os.path.join(QUI, "texture"), os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")]
UA = {"User-Agent": "SalentoStories-model-tool/1.0 (educational game project)"}
fonti = {}   # titolo -> (autore, licenza)
META = os.path.join(CACHE, "_meta.json")
meta = json.load(open(META, encoding="utf-8")) if os.path.exists(META) else {}

# Palette trecentesca calda armonizzata sui veri affreschi di Galatina
CREMA = np.array([0.80, 0.73, 0.60], np.float32)
OCRA = np.array([0.66, 0.49, 0.27], np.float32)
ROSSO = np.array([0.50, 0.17, 0.12], np.float32)
BLU = np.array([0.14, 0.20, 0.30], np.float32)
PIETRA = np.array([0.58, 0.51, 0.41], np.float32)
OMBRA_ARCO = np.array([0.10, 0.08, 0.07], np.float32)


def scarica(url):
    """GET con pausa e nuovi tentativi (Commons risponde 429 se si va troppo veloci)."""
    for prova in range(6):
        try:
            time.sleep(1.5)
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(10 * (prova + 1))
    raise RuntimeError("troppi 429 da Commons: " + url)


# ---------------------------------------------------------------- foto
_cache_img = {}


def foto(titolo):
    """Foto da Commons, larga 1280 px, come array RGB dall'alto in basso (0..1)."""
    if titolo in _cache_img:
        return _cache_img[titolo]
    os.makedirs(CACHE, exist_ok=True)
    nome = re.sub(r"[^A-Za-z0-9._-]", "_", titolo)
    path = os.path.join(CACHE, nome)
    if titolo not in meta:
        q = "https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1280&format=json&titles=" + urllib.parse.quote("File:" + titolo)
        pag = next(iter(json.loads(scarica(q))["query"]["pages"].values()))
        if "imageinfo" not in pag:
            raise FileNotFoundError(f"File non trovato su Commons: {titolo}")
        info = pag["imageinfo"][0]
        m = info.get("extmetadata", {})
        autore = re.sub(r"<[^>]*>", "", m.get("Artist", {}).get("value", "?")).strip()
        meta[titolo] = [autore, m.get("LicenseShortName", {}).get("value", "?"), info["thumburl"]]
        json.dump(meta, open(META, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    fonti[titolo] = tuple(meta[titolo][:2])
    if not os.path.exists(path):
        print("scarico:", titolo, flush=True)
        dati = scarica(meta[titolo][2])
        open(path, "wb").write(dati)
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    arr = a.reshape(h, w, 4)[::-1, :, :3].copy()
    _cache_img[titolo] = arr
    return arr


def ritaglia(a, x0, y0, x1, y1):
    """Ritaglio in frazioni (y dall'alto)."""
    h, w, _ = a.shape
    return a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]


def ridim(a, w, h):
    """Ridimensiona (bilineare)."""
    H, W, _ = a.shape
    ys, xs = np.linspace(0, H - 1, h), np.linspace(0, W - 1, w)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    y1, x1 = np.minimum(y0 + 1, H - 1), np.minimum(x0 + 1, W - 1)
    fy, fx = (ys - y0)[:, None, None], (xs - x0)[None, :, None]
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx
    bot = a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx
    return top * (1 - fy) + bot * fy


def riempi(a, w, h):
    """Ritaglio centrale che riempie w x h senza deformare (object-fit: cover)."""
    H, W, _ = a.shape
    if W / H > w / h:
        nw = max(1, int(H * w / h))
        a = a[:, (W - nw) // 2:(W - nw) // 2 + nw]
    else:
        nh = max(1, int(W * h / w))
        a = a[(H - nh) // 2:(H - nh) // 2 + nh]
    return ridim(a, w, h)


def salva(nome, a):
    h, w, _ = a.shape
    img = bpy.data.images.new(nome, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(a[::-1], 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.file_format = "JPEG"
    for d in OUT:
        os.makedirs(d, exist_ok=True)
        img.filepath_raw = os.path.join(d, nome + ".jpg")
        img.save()
    bpy.data.images.remove(img)
    print("texture", nome, w, "x", h)


# ---------------------------------------------------------------- patina trecentesca e decorazioni architettoniche
def patina_intonaco(h, w, seme=1, forza=0.07):
    """Variazione minerale dolce (intonaco a calce e pigmenti naturali, mai colori digitali piatti)."""
    rng = np.random.default_rng(seme)
    piccolo = rng.uniform(1.0 - forza, 1.0 + forza, (max(8, h // 24), max(8, w // 24), 1)).astype(np.float32)
    medio = ridim(piccolo, w, h)
    fine = rng.uniform(1.0 - forza * 0.45, 1.0 + forza * 0.45, (h, w, 1)).astype(np.float32)
    return medio * fine


def armonizza(a, target_mean=np.array([0.46, 0.40, 0.33], np.float32), forza=0.45):
    """Uniforma leggermente tonalità ed esposizione fra foto scattate con luci diverse, tenendo i colori vivi."""
    a = a.astype(np.float32)
    m = np.maximum(a.mean(axis=(0, 1)), 0.05)
    scala = (1.0 - forza) + forza * np.clip(target_mean / m, 0.72, 1.38)
    out = np.clip(a * scala[None, None, :], 0.0, 1.0)
    # leggero calore ocra sui mezzi toni (tipico della pietra/calce di Galatina)
    out = np.clip(out * np.array([1.02, 1.00, 0.96], np.float32), 0.0, 1.0)
    return out


def fascia_cosmatesca_h(t, y0, y1, x0=0, x1=None):
    """Fascia orizzontale trecentesca: crema + filetti rossi + dentelli geometrici alternati."""
    H, W, _ = t.shape
    if x1 is None:
        x1 = W
    y0, y1 = max(0, y0), min(H, y1)
    x0, x1 = max(0, x0), min(W, x1)
    if y1 <= y0 or x1 <= x0:
        return
    sp = y1 - y0
    t[y0:y1, x0:x1] = CREMA * 0.92
    b = max(2, sp // 5)
    t[y0:y0 + b, x0:x1] = ROSSO
    t[y1 - b:y1, x0:x1] = ROSSO
    # motivo geometrico a losanghe/dentelli nella striscia centrale
    ym0, ym1 = y0 + b, y1 - b
    if ym1 > ym0 + 2:
        passo = max(10, sp)
        xs = np.arange(x0, x1) - x0
        ys = np.arange(ym0, ym1) - ym0
        xx, yy = np.meshgrid(xs, ys)
        u = (xx % passo) / passo - 0.5
        v = (yy / max(1, ym1 - ym0)) - 0.5
        rombo = (np.abs(u) + np.abs(v)) < 0.38
        blocco = t[ym0:ym1, x0:x1]
        blocco[:, :] = BLU * 1.15
        blocco[rombo] = OCRA * 1.08
        centro = (np.abs(u) + np.abs(v)) < 0.16
        blocco[centro] = CREMA


def fascia_cosmatesca_v(t, x0, x1, y0=0, y1=None):
    """Fascia verticale trecentesca fra riquadri affrescati."""
    H, W, _ = t.shape
    if y1 is None:
        y1 = H
    x0, x1 = max(0, x0), min(W, x1)
    y0, y1 = max(0, y0), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    sp = x1 - x0
    t[y0:y1, x0:x1] = CREMA * 0.92
    b = max(2, sp // 5)
    t[y0:y1, x0:x0 + b] = ROSSO
    t[y0:y1, x1 - b:x1] = ROSSO
    xm0, xm1 = x0 + b, x1 - b
    if xm1 > xm0 + 2:
        passo = max(10, sp)
        ys = np.arange(y0, y1) - y0
        xs = np.arange(xm0, xm1) - xm0
        xx, yy = np.meshgrid(xs, ys)
        v = (yy % passo) / passo - 0.5
        u = (xx / max(1, xm1 - xm0)) - 0.5
        rombo = (np.abs(u) + np.abs(v)) < 0.38
        blocco = t[y0:y1, xm0:xm1]
        blocco[:, :] = BLU * 1.15
        blocco[rombo] = OCRA * 1.08


def disegna_zoccolo(t, y_inizio_frac=0.895, n_specchi=4, seme=11):
    """
    Zoccolo dipinto trecentesco (finti marmi/velarium + cornice cosmatesca) nella parte bassa della parete:
    elimina panche, transenne, interruttori e cartelli presenti nelle foto originali!
    """
    H, W, _ = t.shape
    y0 = int(y_inizio_frac * H)
    if y0 >= H - 8:
        return
    # Sfondo caldo pietra/calce con patina
    t[y0:H, :] = PIETRA * 1.06
    # Specchiature dipinte (rettangoli incorniciati a finto marmo venato rosso/ocra)
    pad_y = max(8, (H - y0) // 7)
    pw = W / n_specchi
    for k in range(n_specchi):
        xa = int(k * pw + pw * 0.07)
        xb = int((k + 1) * pw - pw * 0.07)
        ya = y0 + pad_y * 2
        yb = H - pad_y
        if yb <= ya + 4 or xb <= xa + 4:
            continue
        t[ya:yb, xa:xb] = CREMA * 0.92
        # cornice rossa e filetti interni
        b = max(3, (H - y0) // 28)
        t[ya:ya + b, xa:xb] = ROSSO
        t[yb - b:yb, xa:xb] = ROSSO
        t[ya:yb, xa:xa + b] = ROSSO
        t[ya:yb, xb - b:xb] = ROSSO
        # rombo centrale finto porfido/ocra (tipico dei basamenti gotici salentini)
        yy, xx = np.mgrid[ya + b:yb - b, xa + b:xb - b]
        u = (xx - (xa + xb) * 0.5) / max(1.0, (xb - xa) * 0.42)
        v = (yy - (ya + yb) * 0.5) / max(1.0, (yb - ya) * 0.42)
        d = np.abs(u) + np.abs(v)
        blocco = t[ya + b:yb - b, xa + b:xb - b]
        blocco[d < 0.85] = OCRA * 0.92
        blocco[d < 0.72] = ROSSO * 0.78
        blocco[d < 0.55] = CREMA * 0.86
    # Fascia orizzontale cosmatesca in cima allo zoccolo + zoccolino scuro in basso
    fascia_cosmatesca_h(t, y0, y0 + max(14, (H - y0) // 6))
    t[H - max(6, (H - y0) // 14):H, :] = PIETRA * 0.65
    t[y0:H, :] = np.clip(t[y0:H, :] * patina_intonaco(H - y0, W, seme=seme, forza=0.09), 0, 1)


def disegna_lunetta_e_arco(t, con_arco=True, arch_w_frac=0.566, arch_imp_frac=0.247, arch_freccia_frac=0.188):
    """
    Incornicia una parete ricomposta con:
    1) Lunetta gotica dipinta in alto (segue esattamente la curva della volta a crociera 3D da z=14.2 a 17.0!)
    2) Ghiere dipinte trecentesche lungo l'arco ogivale in basso (segue ESATTAMENTE il taglio 3D dell'arcata!).
    """
    H, W, _ = t.shape
    yy, xx = np.mgrid[0:H, 0:W]
    u = (xx + 0.5) / W                 # 0..1 da sinistra a destra
    v = 1.0 - (yy + 0.5) / H           # 0..1 dal basso verso l'alto (come le UV in Blender!)

    # 1) Lunetta superiore (z_imposta/HC = 14.2/17.0 = 0.835 -> 1.0 al centro)
    v_lun = 0.835 + 0.165 * np.sin(np.pi * u)
    dist_lun = v - v_lun
    # fascia decorativa dipinta lungo la curva della lunetta
    t[(dist_lun >= -0.024) & (dist_lun < 0.008)] = CREMA * 0.92
    t[(dist_lun >= -0.020) & (dist_lun < -0.015)] = ROSSO
    t[(dist_lun >= -0.004) & (dist_lun < 0.002)] = ROSSO
    # motivo a dentelli lungo l'estradosso della lunetta
    dent = ((np.floor(u * 48).astype(int) % 2) == 0)
    m_mid = (dist_lun >= -0.015) & (dist_lun < -0.004)
    t[m_mid] = BLU * 1.15
    t[m_mid & dent] = OCRA * 1.05
    # spigoli sopra la curva della lunetta (dietro il costolone della crociera): caldo scuro coerente
    t[dist_lun >= 0.008] = PIETRA * 0.72

    # 2) Arco ogivale in basso (combacia al centimetro con arco_campata in galatina_santa_caterina.py!)
    if con_arco:
        hw = arch_w_frac / 2.0
        du = np.abs(u - 0.5)
        # curva dell'arco: per du <= hw, z = arch_imp + arch_freccia * sin(arccos(du/hw))^0.85
        ratio = np.clip(du / hw, 0.0, 1.0)
        s = np.sqrt(np.maximum(0.0, 1.0 - ratio * ratio)) ** 0.85
        v_arco = np.where(du <= hw, arch_imp_frac + arch_freccia_frac * s, 0.0)
        dentro = (du <= hw) & (v <= v_arco)

        # Calcola la distanza radiale esterna dal profilo dell'arco per disegnare la ghiera affrescata!
        # Fascia verticale lungo i piedritti (v <= arch_imp) e curva sopra l'imposta
        r_norm = np.where(
            v <= arch_imp_frac,
            du / hw,
            np.hypot(du / hw, np.maximum(0.0, (v - arch_imp_frac) / arch_freccia_frac))
        )
        # Ghiera a 3 bande dipinte attorno all'arco (r_norm da 1.00 a 1.13)
        t[(r_norm >= 0.98) & (r_norm < 1.13) & (~dentro)] = CREMA * 0.92
        t[(r_norm >= 1.11) & (r_norm < 1.135) & (~dentro)] = ROSSO
        t[(r_norm >= 1.00) & (r_norm < 1.022) & (~dentro)] = ROSSO
        ang_arco = np.arctan2(np.maximum(0.0, v - arch_imp_frac), u - 0.5)
        med = ((np.floor((ang_arco * 14 + v * 36)).astype(int) % 2) == 0)
        m_gh = (r_norm >= 1.022) & (r_norm < 1.11) & (~dentro)
        t[m_gh] = BLU * 1.15
        t[m_gh & med] = OCRA * 1.05
        # Interno dell'arco (che verrà tagliato via in 3D, ma tinto caldo-scuro così non c'è mai sbavatura blu)
        t[dentro] = OMBRA_ARCO


def parete_coerente(righe, basso=(), W=1024, H=1792, con_finestra=True, con_arco=True, seme=3):
    """
    Parete affrescata a pieno campo (ZERO sfondo blu vuoto!):
    - scene armonizzate nella stessa patina calda di c1/c2
    - fasce cosmatesche trecentesche fra i registri e i riquadri
    - finestra monofora dipinta con strombatura in pietra calda (dove presente)
    - lunetta gotica superiore + ghiera affrescata attorno all'arco 3D + zoccolo trecentesco in basso.
    """
    t = np.zeros((H, W, 3), np.float32) + PIETRA * 0.95
    # Ogni riga riempie tutta la larghezza da 0.015 a 0.985 (niente margini vuoti!)
    pad_x = 0.016
    for i, (y0, y1, scene) in enumerate(righe):
        ya, yb = int(y0 * H), int(y1 * H)
        if yb <= ya + 4 or not scene:
            continue
        if i == 0 and con_finestra:
            celle = [(pad_x, 0.43), (0.57, 1.0 - pad_x)]
            # Strombatura affrescata e vetrata centrale luminosa calda (come nelle foto vere c1/c2!)
            fx0, fx1 = int(0.44 * W), int(0.56 * W)
            g = np.linspace(0.95, 0.68, yb - ya)[:, None, None]
            t[ya:yb, fx0:fx1] = np.array([0.88, 0.86, 0.78], np.float32) * g
            fascia_cosmatesca_v(t, fx0 - 12, fx0 + 2, ya, yb)
            fascia_cosmatesca_v(t, fx1 - 2, fx1 + 12, ya, yb)
            fascia_cosmatesca_h(t, ya - 6, ya + 8, fx0 - 12, fx1 + 12)
            fascia_cosmatesca_h(t, yb - 10, yb + 6, fx0 - 12, fx1 + 12)
        else:
            n = len(scene)
            span = (1.0 - 2 * pad_x) / n
            celle = [(pad_x + k * span + 0.005, pad_x + (k + 1) * span - 0.005) for k in range(n)]
        for idx_c, ((x0, x1), s) in enumerate(zip(celle, scene)):
            xa, xb = int(x0 * W), int(x1 * W)
            img_s = armonizza(riempi(foto(s), xb - xa, yb - ya))
            t[ya:yb, xa:xb] = img_s
            if idx_c > 0 and not (i == 0 and con_finestra):
                fascia_cosmatesca_v(t, xa - 9, xa + 5, ya, yb)
        fascia_cosmatesca_h(t, ya - 7, ya + 7)
        fascia_cosmatesca_h(t, yb - 7, yb + 7)

    # Fascia bassa ai fianchi dell'arco (riempie fino all'archivolto e fino allo zoccolo!)
    if basso:
        ya, yb = int(0.56 * H), int(0.90 * H)
        for (x0, x1), s in zip(((0.015, 0.24), (0.76, 0.985)), basso):
            xa, xb = int(x0 * W), int(x1 * W)
            t[ya:yb, xa:xb] = armonizza(riempi(foto(s), xb - xa, yb - ya))
            fascia_cosmatesca_h(t, ya - 7, ya + 7, xa, xb)
        # Pennacchi triangolari sopra le spalle dell'arco (usando ritagli caldi dalle stesse scene!)
        yp0, yp1 = int(0.545 * H), int(0.66 * H)
        t[yp0:yp1, int(0.22 * W):int(0.78 * W)] = armonizza(riempi(foto(basso[0]), int(0.56 * W), yp1 - yp0)) * 0.9

    # Cornici verticali sui bordi laterali della campata
    fascia_cosmatesca_v(t, 0, 16)
    fascia_cosmatesca_v(t, W - 16, W)
    # Zoccolo trecentesco in basso + lunetta e ghiera d'arco
    disegna_zoccolo(t, y_inizio_frac=0.895, n_specchi=4 if not con_arco else 2, seme=seme)
    disegna_lunetta_e_arco(t, con_arco=con_arco)
    # Patina unitaria finale
    t = np.clip(t * patina_intonaco(H, W, seme=seme + 10, forza=0.05), 0, 1)
    return t


def pulisci_parete_reale(titolo, crop, W=1024, H=1792, con_zoccolo=True, seme=20):
    """Pulisce una foto frontale intera (c1_s, c1_d, c2_d, controfacciata) sostituendo il bordo basso
    (dove nelle foto compaiono panche di legno, transenne e leggii moderni) con lo zoccolo dipinto trecentesco."""
    a = ridim(ritaglia(foto(titolo), *crop), W, H)
    a = armonizza(a, forza=0.25)
    if con_zoccolo:
        disegna_zoccolo(a, y_inizio_frac=0.895, n_specchi=4, seme=seme)
    return a


def volta_a_spicchi(alto_basso, lati, N=1024):
    """Volta a crociera vista da sotto, ricomposta da foto di singole vele con costoloni trecenteschi."""
    v = np.zeros((N, N, 3), np.float32)
    yy, xx = np.mgrid[0:N, 0:N]
    x, y = (xx + 0.5) / N * 2 - 1, (yy + 0.5) / N * 2 - 1
    for sorgente, maschera, t, s in (
            (alto_basso, (np.abs(y) >= np.abs(x)) & (y < 0), -y, x),
            (alto_basso, (np.abs(y) >= np.abs(x)) & (y >= 0), y, -x),
            (lati, (np.abs(x) > np.abs(y)) & (x < 0), -x, -y),
            (lati, (np.abs(x) > np.abs(y)) & (x >= 0), x, y)):
        a = armonizza(sorgente, forza=0.25)
        H, W, _ = a.shape
        tt = np.clip(t[maschera], 1e-3, 1)
        py = (0.06 + 0.86 * tt) * (H - 1)
        px = (0.5 + 0.47 * np.clip(s[maschera] / tt, -1, 1) * tt) * (W - 1)
        v[maschera] = a[py.astype(int), px.astype(int)]
    d = np.minimum(np.abs(x - y), np.abs(x + y))
    v[d < 0.025] = CREMA
    v[(d >= 0.025) & (d < 0.042)] = ROSSO
    return np.clip(v * patina_intonaco(N, N, seme=99, forza=0.04), 0, 1)


def cielo_stellato(N=1024):
    """Volta stellata blu lapislazzuli con stelle dorate a 8 punte, costoloni e patina d'affresco."""
    rng = np.random.default_rng(7)
    v = np.zeros((N, N, 3), np.float32) + BLU * 1.35
    v *= patina_intonaco(N, N, seme=7, forza=0.14)
    # stelle dorate a 8 punte
    for _ in range(380):
        cy, cx = rng.integers(14, N - 14, 2)
        oro = np.array([0.92, 0.78, 0.42], np.float32) * rng.uniform(0.8, 1.1)
        v[cy - 4:cy + 5, cx - 1:cx + 2] = oro
        v[cy - 1:cy + 2, cx - 4:cx + 5] = oro
        v[cy - 2:cy + 3, cx - 2:cx + 3] = np.clip(oro * 1.15, 0, 1)
    yy, xx = np.mgrid[0:N, 0:N]
    x, y = xx / N * 2 - 1, yy / N * 2 - 1
    d = np.minimum(np.abs(x - y), np.abs(x + y))
    v[d < 0.024] = CREMA * 0.92
    v[(d >= 0.024) & (d < 0.040)] = ROSSO
    # bordo perimetrale dipinto
    b = (np.abs(x) > 0.95) | (np.abs(y) > 0.95)
    v[b] = CREMA * 0.88
    return np.clip(v, 0, 1)


def crea_sottarco(W=512, H=1024):
    """
    Intradosso dipinto degli archi gotici (sottarco): fasce cosmatesche ai bordi + 4 clipei/medaglioni
    con busti di santi/angeli ricavati dai veri affreschi di Santa Caterina su sfondo blu-ocra trecentesco.
    """
    t = np.zeros((H, W, 3), np.float32) + BLU * 1.15
    # fasce cosmatesche lungo i due lati dell'arco
    fascia_cosmatesca_v(t, 0, 56)
    fascia_cosmatesca_v(t, W - 56, W)
    # 4 clipei/medaglioni con santi e angeli reali ritagliati dagli affreschi (ben distanziati, volti centrati)
    sorgenti = [
        ritaglia(foto("La Trinità e angeli. Galatina, Santa Caterina -FG.jpg"), 0.30, 0.08, 0.85, 0.62),
        ritaglia(foto("Annunciazione. Galatina, Santa Caterina -FG.jpg"), 0.56, 0.34, 0.94, 0.78),
        ritaglia(foto("Santa Caterina in trono. Galatina, chiesa di Santa Caterina -FG 04.jpg"), 0.24, 0.36, 0.76, 0.84),
        ritaglia(foto("Visitazione. Galatina, Santa Caterina -FG.jpg"), 0.26, 0.28, 0.78, 0.82),
    ]
    yy, xx = np.mgrid[0:H, 0:W]
    for k, s_img in enumerate(sorgenti):
        yc = int((k + 0.5) * H / 4)
        xc = W // 2
        r = int(W * 0.20)
        patch = armonizza(riempi(s_img, 2 * r, 2 * r))
        dist = np.hypot(xx - xc, yy - yc)
        # cornice circolare dorata/rossa del clipeo
        t[(dist >= r) & (dist < r + 14)] = CREMA * 0.95
        t[(dist >= r + 14) & (dist < r + 22)] = ROSSO
        t[(dist >= r - 6) & (dist < r)] = OCRA * 1.1
        m_in = dist < r - 4
        py = np.clip(yy[m_in] - (yc - r), 0, 2 * r - 1)
        px = np.clip(xx[m_in] - (xc - r), 0, 2 * r - 1)
        t[m_in] = patch[py, px]
        # divisorio orizzontale fra i clipei
        if k > 0:
            fascia_cosmatesca_h(t, k * (H // 4) - 10, k * (H // 4) + 10, 56, W - 56)
    return np.clip(t * patina_intonaco(H, W, seme=55, forza=0.07), 0, 1)


def crea_navatella(W=1024, H=1024):
    """
    Parete affrescata coerente per le navatelle laterali (mai pareti beige vuote!):
    zoccolo a finti marmi + fascia intermedia con nicchie/santi reali incorniciati su intonaco caldo affrescato
    + fregio superiore cosmatesco.
    """
    t = np.zeros((H, W, 3), np.float32) + CREMA * 0.86
    # Zoccolo inferiore (v = 0..0.22 -> y = 0.78..1.0)
    disegna_zoccolo(t, y_inizio_frac=0.78, n_specchi=3, seme=71)
    # Fregio superiore sotto la volta (y = 0..0.12)
    t[0:int(0.12 * H), :] = BLU * 1.15
    fascia_cosmatesca_h(t, 0, 24)
    fascia_cosmatesca_h(t, int(0.11 * H), int(0.15 * H))
    # 3 riquadri votivi con santi e scene reali di Santa Caterina (y = 0.18..0.74)
    pannelli = [
        ritaglia(foto("Figure di santi alle pareti del presbiterio di Santa Caterina d'Alessandria a Galatina -FG.jpg"), 0.05, 0.02, 0.50, 0.92),
        ritaglia(foto("Santa Caterina in trono. Galatina, chiesa di Santa Caterina -FG 04.jpg"), 0.08, 0.05, 0.92, 0.92),
        ritaglia(foto("La Trinità e angeli. Galatina, Santa Caterina -FG.jpg"), 0.08, 0.05, 0.92, 0.92),
    ]
    ya, yb = int(0.19 * H), int(0.74 * H)
    for k, p_img in enumerate(pannelli):
        xa = int((0.05 + k * 0.315) * W)
        xb = int((0.315 + k * 0.315) * W)
        t[ya:yb, xa:xb] = armonizza(riempi(p_img, xb - xa, yb - ya))
        fascia_cosmatesca_h(t, ya - 10, ya + 4, xa - 10, xb + 10)
        fascia_cosmatesca_h(t, yb - 4, yb + 10, xa - 10, xb + 10)
        fascia_cosmatesca_v(t, xa - 10, xa + 4, ya - 10, yb + 10)
        fascia_cosmatesca_v(t, xb - 4, xb + 10, ya - 10, yb + 10)
    return np.clip(t * patina_intonaco(H, W, seme=72, forza=0.07), 0, 1)


# ---------------------------------------------------------------- facciata
P = "Galatina - Santa Caterina d'Alessandria - 01.jpg"
salva("sc_facciata_portale", ridim(foto(P), 1024, 1820))
salva("sc_porta_sx", ridim(ritaglia(foto("03- Santa Caterina d'Alessandria, porta di sinistra -FG.jpg"), 0.27, 0.06, 0.74, 0.81), 512, 1224))
salva("sc_porta_dx", ridim(ritaglia(foto("07- Santa Caterina d'Alessandria, porta di destra -FG.jpg"), 0.17, 0.02, 0.82, 0.94), 512, 1088))
salva("sc_intonaco_facciata", ridim(ritaglia(foto("03- Santa Caterina d'Alessandria, porta di sinistra -FG.jpg"), 0.02, 0.30, 0.22, 0.55), 256, 256))

# ---------------------------------------------------------------- pareti reali ripulite (zero panche/cartelli fotografati!)
salva("sc_parete_c1_d", pulisci_parete_reale("Prima campata - Storie dell'Apocalisse, parete destra -FG.jpg", (0.11, 0.11, 0.89, 0.91), seme=21))
salva("sc_parete_c1_s", pulisci_parete_reale("Prima campata - Storie dell'Apocalisse, parete sinistra -FG.jpg", (0.13, 0.155, 0.92, 0.92), seme=22))
salva("sc_parete_c2_d", pulisci_parete_reale("Seconda campata - Storie della Genesi, parete destra -FG.jpg", (0.04, 0.083, 0.955, 0.92), seme=23))
salva("sc_controfacciata", pulisci_parete_reale("Prima campata - Storie dell'Apocalisse, parete di controfacciata -FG.jpg", (0.055, 0.0, 0.915, 0.90), seme=24))

# Pilastro affrescato: solo la parte alta integra con decoro floreale e stemma Orsini (zero panca nera in basso!)
pil_raw = ritaglia(foto("Prima campata - Storie dell'Apocalisse, parete destra -FG.jpg"), 0.0, 0.47, 0.095, 0.78)
pil = armonizza(ridim(pil_raw, 256, 1024), forza=0.25)
fascia_cosmatesca_h(pil, 900, 932)
pil[932:1024, :] = PIETRA * 0.88
salva("sc_pilastro", pil)

# ---------------------------------------------------------------- pareti ricomposte con vera impaginazione architettonica trecentesca
G = ". Galatina, Santa Caterina -FG.jpg"
salva("sc_parete_c2_s", parete_coerente([
    (0.03, 0.24, ["La creazione delle acque" + G, "La creazione della terra" + G]),
    (0.24, 0.40, ["Caino e Abele" + G, "La punizione di Caino. Galatina, Santa Caterina -FG 05.jpg"]),
    (0.40, 0.56, ["La costruzione dell'arca 1" + G, "Il diluvio universale" + G, "Il sacrificio di Isacco" + G])],
    basso=["La Trinità e angeli" + G, "La creazione degli animali" + G], seme=31))

salva("sc_parete_c3_s", parete_coerente([
    (0.03, 0.24, ["Annunciazione" + G, "Visitazione" + G]),
    (0.24, 0.40, ["Natività - Adorazione dei magi" + G, "La strage degli innocenti" + G]),
    (0.40, 0.56, ["Presentazione di Gesù al Tempio - Fuga in Egitto" + G, "Gesù tra i Dottori" + G, "Battesimo di Cristo" + G])],
    basso=["Cena in casa del fariseo" + G, "Resurrezione di Lazzaro" + G], seme=32))

salva("sc_parete_c3_d", parete_coerente([
    (0.03, 0.24, ["Trasfigurazione" + G, "Entrata a Gerusalemme" + G]),
    (0.24, 0.40, ["L'Ultima Cena" + G, "Lavanda dei piedi" + G]),
    (0.40, 0.56, ["Orazione nell'orto" + G, "Il bacio di Giuda" + G, "Flagellazione" + G])],
    basso=["Crocifissione" + G, "Resurrezione" + G], seme=33))

# Presbiterio (Storie di Santa Caterina — solo scene integre, zero grandi macchie bianche di intonaco mancante!)
PG = ". Galatina, chiesa di Santa Caterina -FG"
DP = "Dipinti del presbiterio di Santa Caterina d'Alessandria a Galatina, con storie di Santa Caterina -FG"
salva("sc_presbiterio_s", parete_coerente([
    (0.02, 0.34, ["Disputa di Santa Caterina con i saggi" + PG + " 02.jpg", "Disputa di Santa Caterina con l'imperatore" + PG + ".jpg"]),
    (0.34, 0.64, ["Santa Caterina in trono" + PG + " 04.jpg", DP + "1.jpg"]),
    (0.64, 0.90, ["Figure di santi alle pareti del presbiterio di Santa Caterina d'Alessandria a Galatina -FG.jpg", "La Trinità e angeli" + G])],
    con_finestra=False, con_arco=False, seme=41))

salva("sc_presbiterio_d", parete_coerente([
    (0.02, 0.34, ["Le ruote dentate del martirio distrutte dagli angeli" + PG + " 03.jpg", "Santa Caterina in trono" + PG + " 04.jpg"]),
    (0.34, 0.64, ["Disputa di Santa Caterina con l'imperatore" + PG + ".jpg", "Disputa di Santa Caterina con i saggi" + PG + " 02.jpg"]),
    (0.64, 0.90, ["Crocifissione" + G, "Resurrezione" + G])],
    con_finestra=False, con_arco=False, seme=42))

# Arco trionfale verso il presbiterio (registri sacri sopra l'arco + ghiera cosmatesca attorno al fornice!)
salva("sc_arco_trionfale", parete_coerente([
    (0.02, 0.25, ["Trasfigurazione" + G, "La Trinità e angeli" + G]),
    (0.25, 0.44, ["Santa Caterina in trono" + PG + " 04.jpg", "Annunciazione" + G, "Visitazione" + G])],
    basso=["Figure di santi alle pareti del presbiterio di Santa Caterina d'Alessandria a Galatina -FG.jpg",
           "Disputa di Santa Caterina con i saggi" + PG + " 02.jpg"],
    con_finestra=False, con_arco=True, seme=45))

# Nuove texture coerenti per sottarchi e navatelle laterali!
salva("sc_sottarco", crea_sottarco())
salva("sc_navatella", crea_navatella())

# ---------------------------------------------------------------- volte (vista da sotto)
V = " navata centrale. Basilica di Santa Caterina d'Alessandria, Galatina -FG"
salva("sc_volta_c1", armonizza(ridim(ritaglia(foto("Campata 1" + V + "1.jpg"), 0.03, 0.0, 0.97, 1.0), 1024, 1024), forza=0.2))
salva("sc_volta_c2", armonizza(ridim(ritaglia(foto("Campata 2" + V + "1.jpg"), 0.1, 0.0, 0.9, 0.72), 1024, 1024), forza=0.2))
salva("sc_volta_c3", volta_a_spicchi(foto("Campata 3" + V + "3.jpg"), foto("Campata 3" + V + "2.jpg")))
salva("sc_volta_presbiterio", cielo_stellato())

# ---------------------------------------------------------------- crediti (CC BY-SA: vanno citati)
with open(os.path.join(QUI, "texture", "LEGGIMI_santa_caterina.md"), "w", encoding="utf-8") as f:
    f.write("# Texture di Santa Caterina d'Alessandria (Galatina)\n\n"
            "Ricavate da foto di Wikimedia Commons con `Tools/modelli/affreschi_santa_caterina.py` (ritagli, pulitura zoccoli e composizioni architettoniche trecentesche).\n"
            "Le texture `sc_*.jpg` sono opere derivate e restano sotto la licenza della foto di partenza (per lo più CC BY-SA 4.0).\n\n"
            "| File su Commons | Autore | Licenza |\n|---|---|---|\n")
    for t, (a, l) in sorted(fonti.items()):
        f.write(f"| [{t}](https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(t.replace(' ', '_'))}) | {a} | {l} |\n")
print("fonti:", len(fonti))
