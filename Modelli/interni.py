"""
Attrezzi per gli interni in cui si entra a piedi (nati col Bar Sport di Galatina): le tinte unite tutte in un materiale solo, le figure
appese (Tools/figure_interni.py), e i mobili che si ripetono: sedie, tavolini, bottiglie, quadri, porte.

    import interni
    from interni import T, L                          # T("rosso") = tinta opaca, L("ottone") = tinta lucida
    interni.fogli("galatina_bar", "bar_figure", "bar_giochi")
    box(T("rosso"), ...); interni.figura("bar_figure", "squadra", x0, x1, z0, z1, d)
    ob = interni.costruisci("galatina_bar")           # al posto di kit.build()

Tinte e figure non aggiungono materiali: ogni faccia pesca il suo colore da un quadretto di Modelli/textures/interno_tinte.png. In gioco conta,
perché ogni materiale è un disegno in più per la scheda video.
"""
import json
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit import box, lathe, prism, tube, wedge  # noqa: E402

TINTE = {"bianco": (0.88, 0.87, 0.84), "panna": (0.86, 0.80, 0.66), "carta": (0.90, 0.87, 0.78), "nero": (0.07, 0.065, 0.065), "buio": (0.03, 0.028, 0.028), "grigio": (0.46, 0.47, 0.47),
         "ferro": (0.17, 0.17, 0.18), "acciaio": (0.66, 0.68, 0.70), "cromo": (0.80, 0.82, 0.84), "ottone": (0.74, 0.57, 0.27), "rame": (0.64, 0.36, 0.22), "rosso": (0.62, 0.10, 0.09),
         "granata": (0.36, 0.07, 0.08), "arancio": (0.84, 0.40, 0.12), "giallo": (0.88, 0.70, 0.22), "verde": (0.11, 0.38, 0.23), "panno": (0.07, 0.33, 0.19), "verde_vetro": (0.09, 0.25, 0.13),
         "ambra": (0.52, 0.24, 0.06), "vino": (0.24, 0.03, 0.05), "vetro": (0.72, 0.80, 0.80), "specchio": (0.55, 0.62, 0.64), "blu": (0.12, 0.24, 0.48), "azzurro": (0.36, 0.60, 0.74),
         "legno": (0.44, 0.27, 0.15), "legno_scuro": (0.25, 0.145, 0.085), "legno_chiaro": (0.66, 0.47, 0.28), "paglia": (0.76, 0.62, 0.36), "crosta": (0.76, 0.49, 0.20), "crema": (0.93, 0.80, 0.48),
         "cioccolato": (0.23, 0.12, 0.07), "terracotta": (0.66, 0.36, 0.23), "foglia": (0.21, 0.36, 0.14), "rosa": (0.80, 0.48, 0.48), "neon": (1.0, 1.0, 0.96), "lampada": (1.0, 0.90, 0.68),
         "marmo": (0.80, 0.78, 0.74), "pietra": (0.80, 0.70, 0.53), "cuoio": (0.34, 0.17, 0.10), "pelle": (0.78, 0.58, 0.44)}
CELLE = {n: (i % 8, i // 8) for i, n in enumerate(TINTE)}
OPACHE, LUCIDE = "interno_tinte", "ferro_interno_tinte"                # i nomi che cominciano per "ferro" in gioco luccicano (LandmarkBuilder.Opachi)
FOGLI = {}
_uv = {}


def T(nome):
    return "tinta:" + nome if nome in TINTE else sys.exit("tinta che non c'è: " + nome)


def L(nome):
    return "lucida:" + nome if nome in TINTE else sys.exit("tinta che non c'è: " + nome)


@contextmanager
def qui(x, d, gradi=0.0):
    """piano di lavoro con lo zero in (x, d) e girato di tanti gradi (antiorari visti da sopra), dentro quello di adesso: si possono annidare.
    Sui muri: 0 = parete di fondo, 90 = parete di sinistra, -90 = di destra, 180 = dietro la facciata."""
    prima, a = list(kit.frame), math.radians(gradi)
    ux, uy, nx, ny = prima[2:]
    c, s = math.cos(a), math.sin(a)
    kit.frame[:] = [*kit.P(x, 0.0, d)[:2], c * ux - s * nx, c * uy - s * ny, s * ux + c * nx, s * uy + c * ny]
    yield
    kit.frame[:] = prima


def rett(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def linea(mat, punti, r, seg=5):
    for a, b in zip(punti, punti[1:]):
        tube(mat, a, b, r, seg=seg)


# ---- figure ---------------------------------------------------------------------------------------------------------------
def fogli(luogo, *nomi):
    with open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", luogo, "figure.json"), encoding="utf-8") as f:
        d = json.load(f)
    for n in nomi:
        FOGLI[n] = d[n]
        _uv[n] = []
        kit.COLORS[n] = (0.5, 0.5, 0.5)
        if n not in kit.FLAT_SHEETS:
            kit.FLAT_SHEETS += (n,)


def sagoma(foglio, nome, punti, x0, x1, z0, z1, d, parte=(0, 0, 1, 1)):
    """un disegno del foglio su un contorno (x, z) piano, che guarda verso d crescente. d può essere una funzione d(z), per i piani inclinati."""
    a, b, w, h = FOGLI[foglio][nome]
    p0, q0, p1, q1 = parte                                             # il pezzo del disegno che si usa (0-1, dall'alto a sinistra)
    a, b, w, h = a + w * p0 + 0.6, b + h * q0 + 0.6, w * (p1 - p0) - 1.2, h * (q1 - q0) - 1.2
    f = d if callable(d) else lambda z: d
    kit.add(foglio, [kit.P(x, z, f(z)) for x, z in punti], [list(range(len(punti)))])
    _uv[foglio].append([((a + w * (x - x0) / (x1 - x0)) / 256, 1 - (b + h * (z1 - z) / (z1 - z0)) / 256) for x, z in punti])


def figura(foglio, nome, x0, x1, z0, z1, d, parte=(0, 0, 1, 1)):
    sagoma(foglio, nome, rett(x0, x1, z0, z1), x0, x1, z0, z1, d, parte)


def distesa(foglio, nome, x, z, d, w, h, gradi=0.0, parte=(0, 0, 1, 1)):
    """un disegno sdraiato (carte, giornale, campo da gioco): alto del disegno verso d decrescente."""
    a, b, lw, lh = FOGLI[foglio][nome]
    p0, q0, p1, q1 = parte
    a, b, lw, lh = a + lw * p0 + 0.4, b + lh * q0 + 0.4, lw * (p1 - p0) - 0.8, lh * (q1 - q0) - 0.8
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
    v, uv = [], []
    for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1)):                  # in senso antiorario visto da sopra
        p, q = i * w / 2, j * h / 2
        v.append(kit.P(x + p * c - q * s, z, d + p * s + q * c))
        uv.append(((a + lw * (i + 1) / 2) / 256, 1 - (b + lh * (j + 1) / 2) / 256))
    kit.add(foglio, v, [[0, 1, 2, 3]])
    _uv[foglio].append(uv)


def quadro(foglio, nome, x, z, w, mat=None, d=0.0, t=0.035, sp=0.03, parte=(0, 0, 1, 1)):
    """disegno in cornice appeso al muro (d = faccia del muro), alto quanto vogliono le sue proporzioni. Rende l'altezza."""
    lw, lh = FOGLI[foglio][nome][2:]
    h = w * lh * (parte[3] - parte[1]) / (lw * (parte[2] - parte[0]))
    figura(foglio, nome, x - w / 2, x + w / 2, z - h / 2, z + h / 2, d + sp * 0.45, parte)
    mat = mat or T("legno_scuro")
    if t:
        for a, b, c, e in ((x - w / 2 - t, x + w / 2 + t, z - h / 2 - t, z - h / 2), (x - w / 2 - t, x + w / 2 + t, z + h / 2, z + h / 2 + t),
                           (x - w / 2 - t, x - w / 2, z - h / 2, z + h / 2), (x + w / 2, x + w / 2 + t, z - h / 2, z + h / 2)):
            box(mat, a, b, c, e, d, d + sp)
    else:
        box(T("carta"), x - w / 2, x + w / 2, z - h / 2, z + h / 2, d, d + sp * 0.40)
    return h


# ---- costruzione -------------------------------------------------------------------------------------------------------------
def tavolozza():
    n, lato = 8, 64
    t = np.zeros((lato, lato, 3), np.float32)
    k = lato // n
    for nome, (i, j) in CELLE.items():
        t[j * k:(j + 1) * k, i * k:(i + 1) * k] = TINTE[nome]
    return t


def immagine(nome, t):
    """scrive in Modelli/textures una texture (righe dal basso in alto)."""
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", nome + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def costruisci(nome, immagini):
    """kit.build() con tinte e figure al loro posto. immagini = {materiale: immagine} delle altre texture del modello."""
    import scultura
    for insieme, chiave in ((OPACHE, "tinta:"), (LUCIDE, "lucida:")):
        kit.COLORS.setdefault(insieme, (0.5, 0.5, 0.5))
        _uv[insieme] = []
        for m in [m for m in kit.parts if m.startswith(chiave)]:
            v, f = kit.parts.pop(m)
            i, j = CELLE[m[len(chiave):]]
            kit.add(insieme, v, f)
            _uv[insieme] += [((i + 0.5) / 8, (j + 0.5) / 8)] * len(f)
    ob = kit.build(nome)
    dati, me = ob.data.uv_layers["UVMap"].data, ob.data
    conta = {}
    for p in me.polygons:
        m = me.materials[p.material_index].name
        if m not in _uv:
            continue
        k = conta.get(m, 0)
        conta[m] = k + 1
        uv = _uv[m][k]
        for n, li in enumerate(p.loop_indices):
            dati[li].uv = uv if isinstance(uv, tuple) else uv[n]
    im = dict(immagini)
    im[OPACHE] = im[LUCIDE] = immagine(OPACHE, tavolozza())
    for f in FOGLI:
        if f in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[f])
        im[f] = bpy.data.images.load(os.path.join(kit.HERE, "textures", f + ".png"))
        im[f].name = f
    scultura.vesti(ob, im)
    return ob


# ---- texture che si ripetono negli interni -------------------------------------------------------------------------------------
def perline(colore, n=128, tavole=8, seme=3):
    """rivestimento di tavolette di legno in verticale."""
    rng = np.random.default_rng(seme)
    x = np.arange(n)
    k = n // tavole
    tono = np.repeat(1 + rng.uniform(-0.10, 0.08, tavole), k)
    vena = np.repeat(rng.uniform(-0.07, 0.07, n)[None, :], n, 0) + np.repeat(np.repeat(rng.uniform(-0.05, 0.05, (n // 8, n)), 8, 0)[:n], 1, 1)
    t = np.ones((n, n, 3)) * np.array(colore) * (tono[None, :] + vena)[..., None]
    t[:, x % k == 0] *= 0.42
    t[:, x % k == 1] *= 0.80
    t[:, x % k == k - 1] *= 1.12
    for _ in range(7):                                                 # nodi
        cx, cy = int(rng.integers(0, n)), int(rng.integers(0, n))
        yy, xx = np.mgrid[0:n, 0:n]
        q = np.hypot((xx - cx), (yy - cy) * 0.6) < 2.2
        t[q] *= 0.62
    return t


def scacchi(a, b, n=256, lato=8, seme=5):
    """marmette di graniglia a scacchiera."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    k = n // lato
    t = np.where(((x // k + y // k) % 2 == 0)[..., None], np.array(a), np.array(b))
    t = t * (1 + np.kron(rng.uniform(-0.07, 0.05, (lato, lato)), np.ones((k, k))))[..., None]
    g = rng.random((n, n))
    t[g < 0.05] *= 0.70
    t[g > 0.95] = t[g > 0.95] * 0.6 + 0.36
    t[(x % k == 0) | (y % k == 0)] *= 0.72
    return t


# ---- mobili --------------------------------------------------------------------------------------------------------------------
def sedia(x, d, az, z, legno=None, seduta=None):
    """sedia da bar impagliata: guarda verso d (gradi az), seduta a 46 cm."""
    legno, seduta = legno or T("legno"), seduta or T("paglia")
    with qui(x, d, az):
        for s in (-1, 1):
            tube(legno, (s * 0.19, z, 0.18), (s * 0.18, z + 0.44, 0.17), 0.015, 0.019, 6)
            linea(legno, [(s * 0.18, z, -0.23), (s * 0.18, z + 0.44, -0.19), (s * 0.17, z + 0.88, -0.26)], 0.017, 6)
            tube(legno, (s * 0.185, z + 0.20, 0.175), (s * 0.18, z + 0.20, -0.21), 0.010, seg=5)
        for q, zz in ((0.175, 0.26), (-0.21, 0.24)):
            tube(legno, (-0.185, z + zz, q), (0.185, z + zz, q), 0.010, seg=5)
        wedge(seduta, -0.205, 0.205, [(-0.20, z + 0.425), (0.20, z + 0.425), (0.205, z + 0.455), (0.0, z + 0.462), (-0.20, z + 0.455)])
        for zz in (0.62, 0.74, 0.85):
            wedge(legno, -0.175, 0.175, [(-0.205 - 0.16 * (zz - 0.44), z + zz - 0.030), (-0.188 - 0.16 * (zz - 0.44), z + zz - 0.030), (-0.198 - 0.16 * (zz - 0.44), z + zz + 0.030), (-0.215 - 0.16 * (zz - 0.44), z + zz + 0.030)])


def tavolino(x, d, z, r=0.33, alto=0.74):
    """tavolino tondo di marmo col piede di ghisa."""
    lathe(T("ferro"), x, d, z, [(0.0, 0.20), (0.03, 0.20), (0.06, 0.06), (0.10, 0.030), (alto * 0.55, 0.026), (alto * 0.60, 0.045), (alto * 0.66, 0.026), (alto - 0.05, 0.03), (alto - 0.03, 0.12)], seg=12)
    lathe(L("ottone"), x, d, z + alto - 0.030, [(0.0, r - 0.012), (0.0, r + 0.004), (0.022, r + 0.004)], seg=20)
    lathe(T("marmo"), x, d, z + alto - 0.022, [(0.0, r), (0.022, r), (0.024, r - 0.01)], seg=20)


def bottiglia(x, d, z, vetro, h=0.30, r=0.037, etichetta="carta", tappo="ferro", seg=7):
    lathe(L(vetro), x, d, z, [(0.0, r * 0.94), (0.012, r), (h * 0.58, r), (h * 0.72, r * 0.40), (h * 0.93, r * 0.36)], seg=seg)
    lathe(T(tappo), x, d, z + h * 0.92, [(0.0, r * 0.42), (h * 0.08, r * 0.42)], seg=5)
    if etichetta:
        lathe(T(etichetta), x, d, z + h * 0.16, [(0.0, r * 1.04), (h * 0.27, r * 1.04)], seg=seg)


def bicchiere(x, d, z, h=0.085, r=0.030, dentro=None):
    lathe(L("vetro"), x, d, z, [(0.0, r * 0.80), (h, r), (h, r * 0.90), (h * 0.5, r * 0.78)], seg=8)
    if dentro:
        lathe(T(dentro), x, d, z + h * 0.30, [(0.0, r * 0.70), (h * 0.35, r * 0.84)], seg=8)


def tazzina(x, d, z, piattino=True):
    if piattino:
        lathe(T("bianco"), x, d, z, [(0.0, 0.030), (0.004, 0.056), (0.010, 0.060), (0.006, 0.030)], seg=10)
        z += 0.006
    lathe(T("bianco"), x, d, z, [(0.0, 0.018), (0.020, 0.030), (0.050, 0.034), (0.050, 0.029), (0.036, 0.027)], seg=9)
    lathe(T("cioccolato"), x, d, z + 0.030, [(0.0, 0.020), (0.008, 0.0275)], seg=9)


def globo(x, z, d, alto, r=0.11):
    """lampada a palla di vetro bianco appesa a un tubo d'ottone."""
    tube(L("ottone"), (x, z + r, d), (x, alto, d), 0.009, seg=5)
    lathe(L("ottone"), x, d, z + r * 0.86, [(0.0, 0.055), (0.03, 0.050), (0.045, 0.012)], seg=10)
    kit.ball(T("lampada"), x, z, d, r, 14)


def neon(x, z, d, lungo=1.25):
    """plafoniera a due tubi, appesa al soffitto piatto a quota z."""
    box(T("bianco"), x - lungo / 2, x + lungo / 2, z - 0.05, z, d - 0.09, d + 0.09)
    for s in (-1, 1):
        tube(T("neon"), (x - lungo / 2 + 0.03, z - 0.072, d + s * 0.045), (x + lungo / 2 - 0.03, z - 0.072, d + s * 0.045), 0.016, seg=7)
        box(T("grigio"), x + s * (lungo / 2 - 0.02) - 0.02, x + s * (lungo / 2 - 0.02) + 0.02, z - 0.10, z, d - 0.09, d + 0.09)


def porta_chiusa(x, w, z0, z1, mat, mostra, d=0.0, mano=1):
    """porta a riquadri chiusa contro un muro (d = faccia del muro)."""
    box(mat, x - w / 2, x + w / 2, z0, z1, d, d + 0.03)
    for a, b in ((0.06, 0.40), (0.46, 0.94)):
        prism(mat, rett(x - w / 2 + 0.10, x + w / 2 - 0.10, z0 + (z1 - z0) * a, z0 + (z1 - z0) * b), d + 0.028, d + 0.045)
        prism(mat, rett(x - w / 2 + 0.16, x + w / 2 - 0.16, z0 + (z1 - z0) * a + 0.06, z0 + (z1 - z0) * b - 0.06), d + 0.044, d + 0.058)
    for s in (-1, 1):
        box(mostra, *sorted((x + s * w / 2, x + s * (w / 2 + 0.09))), z0, z1 + 0.09, d, d + 0.055)
    box(mostra, x - w / 2, x + w / 2, z1, z1 + 0.09, d, d + 0.055)
    q = x + mano * (w / 2 - 0.07)
    kit.ball(L("ottone"), q, z0 + 1.02, d + 0.085, 0.026, 8)
    tube(L("ottone"), (q, z0 + 1.02, d + 0.02), (q, z0 + 1.02, d + 0.07), 0.012, seg=6)


def anta_vetri(x, d, w, z0, z1, gradi, mano, legno, sp=0.045, base=0.62):
    """anta di porta a vetri coi cardini in (x, d); i vetri sono puliti: non si disegnano."""
    with qui(x, d, gradi):
        for p, q in ((0.0, 0.085), (w - 0.085, w)):
            box(legno, *sorted((mano * p, mano * q)), z0, z1, -sp / 2, sp / 2)
        for p, q in ((z0, z0 + 0.12), (z0 + base, z0 + base + 0.09), (z1 - 0.10, z1), (z0 + (z1 - z0) * 0.68, z0 + (z1 - z0) * 0.68 + 0.04)):
            box(legno, *sorted((mano * 0.08, mano * (w - 0.08))), p, q, -sp / 2 + 0.003, sp / 2 - 0.003)
        box(legno, *sorted((mano * 0.08, mano * (w - 0.08))), z0 + 0.10, z0 + base, -0.010, 0.010)
        for s in (-1, 1):
            prism(legno, rett(*sorted((mano * 0.15, mano * (w - 0.15))), z0 + 0.17, z0 + base - 0.06), *sorted((s * 0.009, s * 0.020)))
            tube(L("ottone"), (mano * (w - 0.045), z0 + base + 0.16, s * 0.060), (mano * (w - 0.045), z0 + base + 0.46, s * 0.060), 0.012, seg=6)
            for zz in (0.18, 0.44):
                tube(L("ottone"), (mano * (w - 0.045), z0 + base + zz, 0.0), (mano * (w - 0.045), z0 + base + zz, s * 0.060), 0.008, seg=5)


def finestra_vetri(x, w, z0, z1, d, legno, trav=(0.72,), montanti=(0.0,)):
    """telaio di vetrina: si vede dentro e fuori, i vetri non si disegnano. w = mezza larghezza."""
    for s in (-1, 1):
        box(legno, *sorted((x + s * w, x + s * (w - 0.07))), z0, z1, d - 0.035, d + 0.035)
    for z in (z0 + 0.035, z1 - 0.035):
        box(legno, x - w, x + w, z - 0.035, z + 0.035, d - 0.032, d + 0.032)
    for k in trav:
        z = z0 + (z1 - z0) * k
        box(legno, x - w + 0.06, x + w - 0.06, z - 0.022, z + 0.022, d - 0.026, d + 0.026)
    for m in montanti:
        box(legno, x + m * w - 0.025, x + m * w + 0.025, z0 + 0.05, z1 - 0.05, d - 0.028, d + 0.028)


def ventilatore(x, z, d, alto, gradi=20):
    """ventilatore da soffitto a quattro pale."""
    tube(L("ottone"), (x, z, d), (x, alto, d), 0.012, seg=6)
    lathe(L("ottone"), x, d, z - 0.08, [(0.0, 0.04), (0.02, 0.10), (0.09, 0.11), (0.13, 0.05), (0.15, 0.015)], seg=12)
    kit.ball(T("lampada"), x, z - 0.12, d, 0.065, 10)
    for k in range(4):
        with qui(x, d, gradi + 90 * k):
            box(L("ottone"), 0.08, 0.22, z - 0.005, z + 0.005, -0.02, 0.02)
            slab_ = [(0.18, -0.045), (0.62, -0.075), (0.66, 0.0), (0.62, 0.075), (0.18, 0.045)]
            v = [kit.P(a, z + 0.004 + 0.10 * b, b) for a, b in slab_] + [kit.P(a, z + 0.018 + 0.10 * b, b) for a, b in slab_]
            n = len(slab_)
            kit.add(T("legno"), v, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])


def caso(seme):
    return random.Random(seme)
