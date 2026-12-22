"""
Santuario del SS. Crocifisso della Pietà, Galatone (1683-1694, campanile 1702). Facciata in carparo e pietra leccese a tre ordini.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/galatone_crocifisso.blend --python Modelli/galatone_crocifisso.py [-- bozza]
    blender -b Modelli/galatone_crocifisso.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto incrociate con Tools/fotocamera_foto.py (Tools/sorgenti/galatone_crocifisso/misure.json); profondità di transetto, cupola e
retro dalle ortofoto 2019 e 2023, altezze controllate sulla carta tecnica regionale. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dalla piazza, d sporgenza dal muro. Il sagrato sta a 0,45. Tutte le quote sono già quelle vere.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, half_disc, lathe, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, chiocciola, curva, lastra, nastro, posa  # noqa: E402

ID = "galatone_crocifisso"
MEZZA, SOGLIA = 9.65, 0.45
M, MA, ME, MB, CO, OM, FR, FA = "gcx_carparo", "gcx_muro_alto", "gcx_membri", "gcx_membri_alti", "gcx_cornice", "gcx_ombra", "gcx_fregio", "gcx_fregio_alto"
FI, FC, ST, PO, PL = "gcx_figure", "gcx_figure_chiare", "gcx_statua", "gcx_portale", "gcx_pietra_chiara"
ZO, SO, SA, LE, BU, FE = "gcx_zoccolo", "gcx_solco", "gcx_solco_alto", "gcx_porta", "gcx_buio", "gcx_ferro"
FL, IN, TE, TT, GI = "gcx_fianco", "gcx_intonaco", "gcx_coppi", "gcx_terrazza", "gcx_gradino"
kit.COLORS.update({
    M: (0.78, 0.59, 0.39), MA: (0.78, 0.64, 0.47), ME: (0.78, 0.60, 0.40), MB: (0.79, 0.66, 0.49), CO: (0.47, 0.40, 0.31), OM: (0.38, 0.27, 0.18),
    FR: (0.74, 0.56, 0.38), FA: (0.80, 0.65, 0.47), FI: (0.80, 0.62, 0.44), FC: (0.82, 0.68, 0.51), ST: (0.82, 0.75, 0.63), PO: (0.86, 0.62, 0.32), PL: (0.86, 0.73, 0.54),
    ZO: (0.78, 0.60, 0.42), SO: (0.64, 0.46, 0.30), SA: (0.72, 0.59, 0.43), LE: (0.27, 0.22, 0.18), BU: (0.07, 0.06, 0.06), FE: (0.17, 0.18, 0.20),
    FL: (0.75, 0.64, 0.50), IN: (0.90, 0.86, 0.74), TE: (0.62, 0.45, 0.31), TT: (0.70, 0.65, 0.57), GI: (0.84, 0.80, 0.72),
})
kit.TILE.update({M: 3.2, MA: 3.2, ME: 2.4, MB: 2.4, CO: 3.0, OM: 2.0, FR: 0.84, FA: 0.92, FI: 1.5, FC: 1.5, ST: 1.5, PO: 2.0, PL: 2.0, ZO: 3.0, SO: 1.5, SA: 1.5, LE: 1.5,
                 BU: 1.0, FE: 1.0, FL: 4.0, IN: 4.0, TE: 2.4, TT: 4.0, GI: 2.0})
A, B = (-MEZZA, -12.0), (MEZZA, -12.0)                     # lato della facciata nella pianta (coordinate del .blend)

# lesene di ogni metà, dall'asse in fuori: striscia larga (x0, x1) con la lesena vera (a, b) davanti
DS, DL = 0.12, 0.26                                        # sporgenza della striscia e della lesena
BASSE = ((1.85, 3.30, 2.05, 2.95), (4.88, 6.42, 5.15, 6.05), (8.00, MEZZA, 8.30, 9.28))
ALTE = ((1.94, 2.95, 2.03, 2.68), (4.88, 5.98, 5.08, 5.72))
NIN, NES, NAL = 4.09, 7.21, 3.97                           # assi delle nicchie: interne, esterne, alte
MURO2, MURO3 = 6.55, 3.02                                  # mezza larghezza del secondo e del terzo ordine


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def prisma(mat, pts, d0, d1):
    """prism con il verso giusto comunque siano dati i punti."""
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(pts, pts[1:] + pts[:1]))
    kit.prism(mat, pts if area > 0 else pts[::-1], d0, d1)


def fascia(mat, tratti, z0, z1, sporto, dietro=0.4, capi=(1, 1)):
    """fascia orizzontale che segue le risalite: tratti = [(x0, x1, d)]; gira di fianco nei tratti in fuori e ai capi liberi."""
    base = min(t[2] for t in tratti)
    a, b = min(t[0] for t in tratti), max(t[1] for t in tratti)
    for x0, x1, d in tratti:
        e0 = sporto if d > base + 0.01 or (x0 == a and capi[0]) else 0.0
        e1 = sporto if d > base + 0.01 or (x1 == b and capi[1]) else 0.0
        box(mat, x0 - e0, x1 + e1, z0, z1, d - dietro, d + sporto)


def dentelli(mat, a, b, z0, z1, d0, d1, passo=0.15):
    n = max(1, round((b - a) / passo))
    for i in range(n):
        x = a + (b - a) * (i + 0.5) / n
        box(mat, x - passo * 0.29, x + passo * 0.29, z0, z1, d0, d1)


def scanalata(mat, solco, x0, x1, d, z0, z1, n, zs=None):
    """fusto con n scanalature fra x0 e x1: listelli in rilievo e solchi più scuri; sotto zs la pietra resta liscia."""
    box(mat, x0, x1, z0, z1, d - 0.35, d)
    zs = zs or z0
    w = (x1 - x0) / n
    for k in range(n):
        x = x0 + w * (k + 0.5)
        box(solco, x - w * 0.32, x + w * 0.32, zs + 0.02, z1 - 0.05, d, d + 0.004)
    for k in range(n + 1):
        x = x0 + w * k
        box(mat, max(x0, x - w * 0.19), min(x1, x + w * 0.19), zs, z1, d, d + 0.035)
    if zs > z0:
        box(mat, x0, x1, z0, zs, d, d + 0.035)


def ricciolo(mat, x, z, r, d0, d1, s, d=0.05):
    """rotolo di pietra: disco spesso con la spirale sulla faccia."""
    disc(mat, x, z, r, d0, d1, seg=12)
    chiocciola(mat, x, z, r, d1, d1 + d, s=s, giri=1.5 if r > 0.19 else 1.0, spesso=0.28)


def tralcio(B_, mat, x, z0, z1, d, largo, denso=0.50):
    """festone verticale: ciocche d'alloro alternate, rivolte in su, con le bacche in mezzo."""
    n = max(2, round((z1 - z0) / (largo * denso)))
    for i in range(n):
        z, q = z0 + (z1 - z0) * (i + 0.5) / n, 1 if i % 2 else -1
        posa(mat, B_["alloro"], x + q * largo * 0.20, z, d - 0.02, largo * 2.5, 1, giro=math.pi / 2 - q * 0.75)
        if i % 3 == 0:
            ball(mat, x - q * largo * 0.18, z, d + largo * 0.10, largo * 0.21, seg=5)


def girali(B_, mat, a, b, z, alto, d, centro=None):
    """fregio di girali che partono dal centro del tratto e vanno verso i capi."""
    k = alto * 1.45
    c, r = (a + b) / 2, (0.26 * k if centro else 0.0)
    if centro:
        posa(mat, centro, c, z, d, k * 1.25)
    lung = (b - a) / 2 - r
    n = max(1, round(lung / (k * 0.66)))
    for s in (-1, 1):
        for i in range(n):
            su = 1 if i % 2 == 0 else -1
            posa(mat, B_["girale"], c + s * (r + lung * (i + 0.5) / n), z + su * alto * 0.06, d - 0.01, k * 0.86, s * su, giro=0.0 if su > 0 else math.pi)


def lato(s, x, d):
    """porta il piano di facciata sul fianco x = s * x; lungo il piano la coordinata è t = -s * (quota d - d). Rende il piano di prima."""
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    kit.frame[:] = [cx + s * x * ux + d * nx, cy + s * x * uy + d * ny, -s * nx, -s * ny, s * ux, s * uy]
    return prima


def quattro(x, d, hx, hd):
    """le quattro facce di una torre: rende (piano, mezza larghezza) da usare con kit.frame."""
    cx, cy, ux, uy, nx, ny = kit.frame
    ox, oy = cx + x * ux + d * nx, cy + x * uy + d * ny
    return [([ox + hd * nx, oy + hd * ny, ux, uy, nx, ny], hx), ([ox + hx * ux, oy + hx * uy, -nx, -ny, ux, uy], hd),
            ([ox - hd * nx, oy - hd * ny, -ux, -uy, -nx, -ny], hx), ([ox - hx * ux, oy - hx * uy, nx, ny, -ux, -uy], hd)]


def conca(mat, c, r, z0, zs, fondo, raggi=None):
    """interno curvo di una nicchia larga 2r, da z0 all'imposta zs, con la calotta a conchiglia. È un guscio chiuso, spesso 4 cm:
    fatto di quadretti sciolti, il ricalcolo delle normali li girava a caso e togli_nascoste ne cancellava metà."""
    n, m = 10, 4
    v, righe = [], []
    for e in (0.0, 0.04):                                  # dentro e fuori
        for z, f in [(z0, 1.0)] + [(zs + (r + e) * math.sin(math.pi / 2 * j / m), math.cos(math.pi / 2 * j / m)) for j in range(m)]:
            righe.append(len(v))
            v += [kit.P(c + (r + e) * math.cos(math.pi * i / n) * f, z, -(fondo + e) * math.sin(math.pi * i / n) * f - e / 4) for i in range(n + 1)]
        v.append(kit.P(c, zs + r + e, -e / 4))
    q, cima = m + 1, [righe[m] + n + 1, righe[2 * m + 1] + n + 1]
    f = []
    for k in (0, 1):
        for a, b in zip(righe[k * q:(k + 1) * q], righe[k * q + 1:(k + 1) * q]):
            f += [[a + i, a + i + 1, b + i + 1, b + i][::1 - 2 * k] for i in range(n)]
        a = righe[k * q + m]
        f += [[a + i, a + i + 1, cima[k]][::1 - 2 * k] for i in range(n)]
    f += [[righe[0] + i, righe[q] + i, righe[q] + i + 1, righe[0] + i + 1] for i in range(n)]       # sotto, e i due orli sul davanti
    for i in (0, n):
        o = [r_ + i for r_ in righe[:q]] + [cima[0], cima[1]] + [r_ + i for r_ in righe[q:][::-1]]
        f += [[o[k], o[k + 1], o[-2 - k], o[-1 - k]][::1 if i else -1] for k in range(m + 1)]
    kit.add(mat, v, f)
    for i in range(1, n) if raggi else ():
        t = math.pi * i / n
        tube(raggi, (c + r * 0.93 * math.cos(t), zs + 0.02, -fondo * 0.93 * math.sin(t)), (c, zs + r * 0.90, -0.05), 0.022, 0.012, seg=4)


def aureola(x, z, d, r):
    """nimbo di pietra: un disco sottile inclinato sopra la testa."""
    seg = 14
    kit.add(ST, [kit.P(x + r * math.cos(t) * k, z + h + 0.22 * r * math.sin(t) * k, d - 0.04 + r * 0.9 * math.sin(t) * k)
                 for h in (-0.025, 0.025) for k in (1.0,) for t in (2 * math.pi * i / seg for i in range(seg))],
            [list(range(seg))[::-1], list(range(seg, 2 * seg))] + [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)])


# ---- statue --------------------------------------------------------------------------------------------------------------
def statue(S):
    """le figure che il catalogo non ha: i quattro Evangelisti col loro simbolo, San Paolo, San Michele, l'Angelo custode, il Battista, il Cristo."""
    ritto, uomo, viso, fai = scultura._ritto, scultura._uomo, scultura.viso, scultura.scolpisci
    B, V = viso(0.02, 1.535, 0.045, 0.124, 0.10), viso(0.02, 1.535, 0.045, 0.120)
    giu = lambda l: (l * 0.29, 0.97, 0.05)
    scoglio = [("u", (0.0, 0.05, 0.02), (0.36, 0.11, 0.27)), ("u", (-0.20, 0.10, 0.08), (0.16, 0.10, 0.15)), ("u", (0.20, 0.08, 0.05), (0.15, 0.09, 0.17))]
    libro = [("b", (0.20, 1.02, 0.225), (0.10, 0.13, 0.030))]
    leone = [("c", (0.30, 0.24, 0.10), (0.02, 0.26, 0.20), 0.12, 0.13), ("u", (-0.10, 0.36, 0.24), (0.125, 0.13, 0.115)), ("u", (-0.15, 0.33, 0.34), (0.055, 0.050, 0.055)),
             ("c", (-0.03, 0.18, 0.28), (-0.17, 0.12, 0.36), 0.045, 0.035), ("c", (0.30, 0.18, 0.16), (0.16, 0.10, 0.28), 0.06, 0.04)]
    bue = [("c", (0.32, 0.24, 0.08), (0.02, 0.27, 0.18), 0.13, 0.12), ("u", (-0.12, 0.34, 0.25), (0.085, 0.10, 0.10)), ("u", (-0.17, 0.28, 0.32), (0.055, 0.055, 0.06)),
           ("c", (-0.17, 0.42, 0.25), (-0.25, 0.49, 0.26), 0.022, 0.012), ("c", (-0.07, 0.43, 0.25), (-0.02, 0.50, 0.26), 0.022, 0.012), ("c", (0.0, 0.17, 0.25), (-0.14, 0.12, 0.33), 0.045, 0.035)]
    aquila = [("u", (0.22, 0.32, 0.18), (0.095, 0.17, 0.09), 0.2), ("u", (0.18, 0.50, 0.22), (0.055, 0.06, 0.055)), ("c", (0.15, 0.50, 0.25), (0.10, 0.47, 0.28), 0.022, 0.010),
              ("c", (0.28, 0.40, 0.14), (0.38, 0.16, 0.12), 0.07, 0.03), ("c", (0.14, 0.38, 0.14), (0.07, 0.16, 0.16), 0.06, 0.03)]
    angioletto = [("u", (-0.24, 0.24, 0.16), (0.085, 0.15, 0.08)), ("c", (-0.20, 0.32, 0.18), (-0.12, 0.52, 0.22), 0.032, 0.026), ("c", (-0.28, 0.14, 0.18), (-0.26, 0.02, 0.26), 0.045, 0.03),
                  ("c", (-0.30, 0.32, 0.10), (-0.40, 0.48, 0.04), 0.05, 0.03)] + viso(-0.24, 0.45, 0.18, 0.075)
    scrive = ((-0.30, 1.00, 0.06), (0.30, 0.97, 0.05)), ((-0.04, 1.06, 0.24), (0.22, 0.90, 0.20))
    petto = ((-0.29, 0.97, 0.05), (0.30, 0.98, 0.05)), ((-0.08, 1.14, 0.20), (0.10, 0.94, 0.22))
    for nome, pezzi in (
            ("matteo", ritto(*scrive, B, libro + scoglio + angioletto)), ("marco", ritto(*petto, B, libro + scoglio + leone, manto=-1)),
            ("luca", ritto(*scrive, B, libro + scoglio + bue, manto=-1)), ("giovanni", ritto(*petto, V, libro + scoglio + aquila))):
        S[nome] = fai("gcx_" + nome, pezzi, 0.0110, 2600, 1)
    S["paolo"] = fai("gcx_paolo", ritto((giu(-1), (0.33, 1.00, 0.02)), ((-0.12, 0.98, 0.22), (0.24, 1.06, 0.18)), viso(0.02, 1.535, 0.045, 0.124, 0.17),
                                        [("b", (-0.05, 1.00, 0.235), (0.12, 0.085, 0.030))] + [("c", (0.33 + 0.03 * n, 1.18, -0.06 - 0.04 * n), (0.34 + 0.03 * n, 0.12, -0.02 - 0.05 * n), 0.055, 0.070) for n in range(3)]), 0.0110, 2800, 1)
    S["battista"] = fai("gcx_battista", uomo(
        (-0.02, 0.905, 0.05), (0.0, 0.70, 0.02), (0.02, 0.47, 0.02), ((-0.24, 0.62, 0.02), (0.25, 0.60, 0.03)), ((-0.20, 0.50, 0.12), (0.14, 0.52, 0.16)),
        ((-0.06, 0.25, 0.05), (0.08, 0.26, 0.05)), ((-0.07, 0.02, 0.0), (0.09, 0.02, 0.05)), 0.03,
        extra=(("t", (0.02, 0.28, 0.03), (0.02, 0.58, 0.03), 0.165, 0.150), ("c", (-0.14, 0.80, 0.08), (0.10, 0.46, 0.14), 0.05, 0.05), ("c", (0.17, 0.02, 0.18), (0.13, 0.98, 0.14), 0.015, 0.015),
               ("b", (0.133, 0.93, 0.14), (0.055, 0.013, 0.013)), ("u", (0.0, 0.0, 0.03), (0.24, 0.04, 0.18)), ("u", (0.20, 0.13, 0.10), (0.09, 0.085, 0.10)), ("u", (0.23, 0.24, 0.16), (0.045, 0.05, 0.055)))), 0.0085, 2400, 1)
    # San Michele: corazza, gonnellino a strisce, spada levata, ali, il demonio sotto i piedi
    ali = [("c", (l * 0.10, 1.22, -0.12), (l * (0.16 + 0.24 * math.cos(a)), 1.20 + ln * math.sin(a), -0.20), 0.075, 0.050) for l in (-1, 1) for ln, a in ((0.42, 1.0), (0.30, 0.5), (0.34, -0.6), (0.62, -1.05))]
    S["michele"] = fai("gcx_michele", ritto(((-0.34, 1.16, 0.06), (0.33, 1.00, 0.04)), ((-0.28, 1.42, 0.12), (0.30, 0.82, 0.16)), V, ali + [
        ("c", (-0.28, 1.42, 0.12), (0.06, 1.74, 0.02), 0.020, 0.012), ("u", (0.0, 0.08, 0.06), (0.40, 0.14, 0.24)), ("u", (-0.30, 0.20, 0.14), (0.11, 0.10, 0.10)), ("c", (0.25, 0.12, 0.05), (0.42, 0.36, 0.0), 0.06, 0.02)],
        gonna=False, manto=0), 0.0125, 1900, 1)
    # Angelo custode: un braccio levato verso il cielo, l'altro sul bambino
    bimbo = [("t", (0.36, 0.04, 0.10), (0.36, 0.42, 0.10), 0.115, 0.075), ("u", (0.36, 0.46, 0.10), (0.085, 0.085, 0.07)), ("c", (0.30, 0.48, 0.12), (0.24, 0.62, 0.16), 0.032, 0.026)] + viso(0.36, 0.66, 0.11, 0.085)
    S["custode"] = fai("gcx_custode", ritto(((-0.33, 1.20, 0.05), (0.32, 0.98, 0.06)), ((-0.30, 1.52, 0.08), (0.34, 0.76, 0.14)), V, ali[:4] + [("c", (-0.12, 1.22, -0.10), (-0.52, 0.80, -0.14), 0.09, 0.06)] + bimbo), 0.0125, 1900, 1)
    S["angelo_ritto"] = fai("gcx_angelo", ritto((giu(-1), giu(1)), ((-0.02, 1.17, 0.215), (0.05, 1.17, 0.215)), V, ali), 0.0135, 1100, 1)
    # busto del Cristo con le braccia sul petto e l'aureola, sul globo (alto 0,75)
    S["cristo"] = fai("gcx_cristo", [("u", (0, 0.10, 0.0), (0.19, 0.12, 0.15)), ("t", (0, 0.10, 0), (0, 0.34, 0), 0.13, 0.15), ("u", (0, 0.38, 0.0), (0.19, 0.09, 0.11)), ("c", (0, 0.42, 0.01), (0, 0.52, 0.03), 0.05, 0.045)]
                      + [("c", (l * 0.18, 0.38, 0.0), (l * 0.24, 0.20, 0.06), 0.052, 0.045) for l in (-1, 1)] + [("c", (l * 0.24, 0.20, 0.06), (-l * 0.03, 0.27, 0.15), 0.042, 0.030) for l in (-1, 1)]
                      + viso(0, 0.62, 0.05, 0.105, 0.05), 0.0095, 900, 1)
    S["testina"], S["putto_ala"] = scultura.leggera("testina", 420), scultura.leggera("putto_ala", 1100)
    S["capitello"], S["frutta"] = scultura.leggera("capitello_lesena", 1500), scultura.leggera("grappolo", 380)


# ---- ordine basso --------------------------------------------------------------------------------------------------------
def ordine_basso(S, B_, sol):
    r = 0.40
    sol(True)
    for s in (-1, 1):
        for (a, b), c in (((3.30, 4.88), NIN), ((6.42, 8.00), NES)):
            a, b = X(s, a, b)
            box(M, a, b, 0.0, 3.97, -1.0, 0.0)
            for q0, q1 in ((a, s * c - r), (s * c + r, b)):
                box(M, q0, q1, 3.97, 5.55, -1.0, 0.0)
            arco_muro(M, s * c, 5.55, r, a, b, 6.10, -1.0, 0.0, 10)
            box(M, a, b, 6.10, 8.45, -1.0, 0.0)
        for x0, x1, a, b in BASSE:
            box(M, *X(s, x0, x1), 0.0, 8.45, -1.0, DS)
        box(PO, *X(s, 1.03, 1.86), 0.0, 5.40, -0.9, 0.02)
    box(M, -1.86, 1.86, 5.0, 8.45, -1.0, 0.0)
    sol(False)
    for s in (-1, 1):
        for x0, x1, a, b in BASSE:
            # fusti scanalati fino a 3,3 m; più sotto il carparo è liscio
            scanalata(ME, SO, *X(s, a, b), DL, 1.35, 7.42, 9, 3.30)
            scanalata(ME, SO, *X(s, x0, a), DS, 1.35, 7.42, 3 if a - x0 > 0.22 else 2, 3.30)
            scanalata(ME, SO, *X(s, b, x1), DS, 1.35, 7.42, 4 if x1 - b > 0.35 else 3, 3.30)
        t = [(*X(s, 1.86, MEZZA), 0.0)] + [(*X(s, x0, x1), DS) for x0, x1, a, b in BASSE] + [(*X(s, a, b), DL) for x0, x1, a, b in BASSE]
        capi = (1, 0) if s < 0 else (0, 1)
        # zoccolo e base
        fascia(ZO, t, 0.0, 1.00, 0.14, 0.9, capi)
        fascia(ME, t, 1.00, 1.09, 0.17, 0.9, capi)
        fascia(ME, t, 1.09, 1.17, 0.11, 0.9, capi)
        fascia(ME, t, 1.17, 1.25, 0.08, 0.9, capi)
        fascia(ME, t, 1.25, 1.35, 0.13, 0.9, capi)
        # collarino, capitelli compositi, pulvini
        fascia(ME, t, 7.42, 7.52, 0.05, 0.9, capi)
        for x0, x1, a, b in BASSE:
            c, w = s * (a + b) / 2, b - a
            for m0, m1, d in ((x0, x1, DS), (a, b, DL)):       # collo liscio con le gocce, poi la fila di riccioli e foglie
                box(ME, *X(s, m0, m1), 7.52, 7.90, 0.0, d + 0.02)
                box(FI, *X(s, m0 - 0.02, m1 + 0.02), 7.90, 8.32, 0.0, d + 0.05)
                box(FI, *X(s, m0 - 0.08, m1 + 0.08), 8.32, 8.40, 0.0, d + 0.17)
                n = 5 if d == DL else 0
                for i in range(n):
                    x = m0 + (m1 - m0) * (i + 0.5) / n
                    wedge(FI, *X(s, x - 0.055, x + 0.055), [(d, 7.62), (d + 0.09, 7.74), (d, 7.80)])
            for x, d, q in ((x0 + 0.02, DS, -1), (a - 0.02, DL, -1), (a + w * 0.30, DL, 1), (a + w * 0.70, DL, -1), (b + 0.02, DL, 1), (x1 - 0.02, DS, 1)):
                ricciolo(FI, s * x, 8.21, 0.085, d - 0.05, d + 0.16, s * q, 0.05)
                posa(FI, B_["acanto"], s * x, 8.06, d + 0.07, 0.36, s * q)
            posa(FI, B_["fiore"], c, 8.20, DL + 0.09, 0.62)
            box(ME, *X(s, x0, x1), 8.40, 8.86, 0.0, DS + 0.02)
        # architrave, fregio, dentelli, cornice
        fascia(ME, t, 8.38, 8.60, 0.02, 0.9, capi)
        fascia(ME, t, 8.60, 8.84, 0.05, 0.9, capi)
        fascia(ME, t, 8.84, 8.95, 0.12, 0.9, capi)
        sol(True)
        fascia(FR, t, 8.95, 9.40, 0.03, 0.9, capi)
        sol(False)
        fascia(ME, t, 9.40, 9.46, 0.09, 0.9, capi)
        fascia(SO, t, 9.46, 9.64, 0.12, 0.9, capi)
        fascia(ME, t, 9.64, 9.70, 0.25, 0.9, capi)
        fascia(OM, t, 9.70, 9.76, 0.38, 0.9, capi)
        sol(True)
        fascia(ME, t, 9.76, 9.90, 0.46, 0.9, capi)
        fascia(CO, t, 9.90, 10.08, 0.52, 0.9, capi)
        sol(False)
        for a, b, d in [(*X(s, 3.42, 4.76), 0.0), (*X(s, 6.54, 7.88), 0.0)] + t[4:] + [(*X(s, m0, m1), DS) for x0, x1, a, b in BASSE for m0, m1 in ((x0 - 0.12, a - 0.12), (b + 0.12, x1 + 0.12))]:
            dentelli(ME, a, b, 9.46, 9.63, d + 0.1, d + 0.22)
        for a, b, centro in ((3.36, 4.82, B_["fiore"]), (6.48, 7.94, B_["fiore"])):
            girali(B_, FI, *X(s, a, b), 9.18, 0.36, 0.04, centro)
        for x0, x1, a, b in BASSE:
            girali(B_, FI, *X(s, a + 0.02, b - 0.02), 9.18, 0.36, DL + 0.04, B_["testina_piccola"])
    # fregio e cornice sopra il portale
    t = [(-1.86, 1.86, 0.0)]
    for m, z0, z1, sp in ((ME, 7.42, 7.52, 0.05), (ME, 8.38, 8.60, 0.02), (ME, 8.60, 8.84, 0.05), (ME, 8.84, 8.95, 0.12), (FR, 8.95, 9.40, 0.03), (ME, 9.40, 9.46, 0.09),
                          (SO, 9.46, 9.64, 0.12), (ME, 9.64, 9.70, 0.25), (OM, 9.70, 9.76, 0.38), (ME, 9.76, 9.90, 0.46), (CO, 9.90, 10.08, 0.52)):
        sol(z1 in (9.40, 10.08))
        fascia(m, t, z0, z1, sp, 0.9, (0, 0))
    sol(False)
    dentelli(ME, -1.80, 1.80, 9.46, 9.63, 0.1, 0.22)
    girali(B_, FI, -1.82, 1.82, 9.18, 0.36, 0.04, B_["fiore"])
    for s in (-1, 1):
        nicchia_bassa(S, B_, s * NIN, S["marco"] if s < 0 else S["luca"], s, False)
        nicchia_bassa(S, B_, s * NES, S["matteo"] if s < 0 else S["giovanni"], s, True)


def nicchia_bassa(S, B_, c, santo, s, esterna):
    """edicola di un Evangelista: riquadro a punta di diamante, mensola coi festoni, pilastrini scanalati, conchiglia, cornice e cimasa."""
    r = 0.40
    conca(PL, c, r, 3.97, 5.55, 0.52, PL)
    for q in (-1, 1):
        a, b = sorted((c + q * (r + 0.02), c + q * 0.64))
        scanalata(PL, FI, a, b, 0.09, 3.97, 5.50, 3)
        box(PL, a - 0.05, b + 0.05, 5.50, 5.56, 0.0, 0.17)
        box(PL, a - 0.02, b + 0.02, 5.56, 5.62, 0.0, 0.13)
        box(PL, a - 0.07, b + 0.07, 5.62, 5.70, 0.0, 0.20)
        if esterna:                                        # dadi scolpiti e la testa d'angelo sotto la cornice
            box(PL, a, b, 5.70, 6.52, 0.0, 0.08)
            posa(FC, S["frutta"], (a + b) / 2, 5.92, 0.08, 0.17, q, 0.24)
            posa(FC, B_["girale"], (a + b) / 2, 6.30, 0.08, 0.30, q)
            box(PL, a - 0.03, b + 0.03, 6.06, 6.12, 0.0, 0.14)
        else:
            box(PL, a - (0.10 if q > 0 else 0), b + (0.10 if q < 0 else 0), 5.70, 6.50, 0.0, 0.05)
            posa(FC, B_["girale"], c + q * 0.46, 6.02, 0.05, 0.26, q)
        nastro(FC, curva([(c + q * 0.12, 7.03), (c + q * 0.26, 7.20), (c + q * 0.44, 7.08), (c + q * 0.56, 7.02)]), 0.09, 0.0, 0.22)
        ricciolo(FC, c + q * 0.56, 7.14, 0.13, 0.0, 0.24, q)
        ricciolo(FC, c + q * 0.24, 7.26, 0.10, 0.0, 0.22, -q)
        # festoni ai lati della testina, sotto la mensola
        nastro(FC, curva([(c + q * 0.62, 3.74), (c + q * 0.52, 3.48), (c + q * 0.36, 3.42), (c + q * 0.20, 3.62)], 4), 0.11, 0.0, 0.17)
        ricciolo(FC, c + q * 0.60, 3.70, 0.10, 0.0, 0.16, -q)
        ball(FC, c + q * 0.42, 3.42, 0.12, 0.075, seg=6)
        # piedini del riquadro
        disc(PL, c + q * 0.50, 1.95, 0.085, 0.0, 0.14, seg=8)
        box(PL, c + q * 0.50 - 0.13, c + q * 0.50 + 0.13, 2.00, 2.07, 0.0, 0.16)
    if not esterna:
        arco(PL, c, 5.55, r + 0.05, r + 0.05, 0.09, 0.0, 0.10, n=12)
        box(PL, c - 0.64, c + 0.64, 6.12, 6.50, 0.0, 0.04)
        box(FI, c - 0.30, c + 0.30, 6.20, 6.38, 0.04, 0.06)
        box(FR, c - 0.66, c + 0.66, 6.50, 6.72, 0.0, 0.12)
        for q in (-0.44, 0.0, 0.44):
            posa(FC, B_["girale"] if q else B_["testina_piccola"], c + q, 6.61, 0.12, 0.34, 1 if q > 0 else -1)
    else:
        arco(PL, c, 5.55, r + 0.04, r + 0.04, 0.08, 0.0, 0.08, n=12)
        posa(FC, S["testina"], c, 6.40, 0.02, 0.86)
        box(PL, c - 0.66, c + 0.66, 6.62, 6.72, 0.0, 0.12)
    for z0, z1, sp, m in ((6.72, 6.78, 0.14, PL), (6.78, 6.88, 0.24, PL), (6.88, 6.96, 0.32, CO)):
        box(m, c - 0.62 - sp, c + 0.62 + sp, z0, z1, 0.0, sp + 0.06)
    prisma(FC, [(c - 0.13, 6.96), (c + 0.13, 6.96), (c + 0.20, 7.30), (c + 0.13, 7.56), (c, 7.62), (c - 0.13, 7.56), (c - 0.20, 7.30)], 0.0, 0.18)
    posa(FC, B_["conchiglia"], c, 7.36, 0.16, 0.34)
    # mensola, fregio coi festoni, riquadro a punta di diamante
    box(PL, c - 0.72, c + 0.72, 3.90, 3.97, -0.5, 0.26)
    box(CO, c - 0.70, c + 0.70, 3.84, 3.90, 0.0, 0.22)
    box(PL, c - 0.66, c + 0.66, 3.78, 3.84, 0.0, 0.14)
    posa(FC, S["testina"], c, 3.55, 0.02, 0.62)
    box(PL, c - 0.66, c + 0.66, 3.10, 3.18, 0.0, 0.15)
    box(PL, c - 0.60, c + 0.60, 2.07, 3.10, 0.0, 0.05)
    for z0, z1 in ((2.07, 2.16), (3.00, 3.10)):
        box(PL, c - 0.60, c + 0.60, z0, z1, 0.05, 0.11)
    for q in (-1, 1):
        box(PL, *sorted((c + q * 0.51, c + q * 0.60)), 2.16, 3.00, 0.05, 0.11)
    P = kit.P
    v = [P(c - 0.48, 2.19, 0.05), P(c + 0.48, 2.19, 0.05), P(c + 0.48, 2.97, 0.05), P(c - 0.48, 2.97, 0.05),
         P(c - 0.17, 2.46, 0.15), P(c + 0.17, 2.46, 0.15), P(c + 0.17, 2.70, 0.15), P(c - 0.17, 2.70, 0.15)]
    kit.add(PL, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
    posa(ST, santo, c, 3.97, -0.16, 1.0, 1)


def portale(S, B_, sol):
    """porta di bronzo scuro a formelle, mostra liscia a orecchie, tralci, architrave scolpito; sopra il Cristo fra i cherubini e due angeli."""
    w, z0, z1 = 1.03, SOGLIA + 0.05, 5.0
    sol(True)
    box(LE, -w, w, z0, z1, -0.62, -0.50)
    sol(False)
    righe = [z0 + 0.06, 1.10, 1.72, 2.34, 2.92, 3.02, 3.66, 4.00, 4.62, z1 - 0.04]
    for za, zb in zip(righe, righe[1:]):
        if zb - za < 0.2:
            box(LE, -w, w, za, zb, -0.50, -0.42)
            continue
        for i in range(6):
            a = -w + 0.05 + (2 * w - 0.10) * i / 6
            b = a + (2 * w - 0.10) / 6
            box(LE, a + 0.03, b - 0.03, za + 0.03, zb - 0.03, -0.50, -0.465)
            box(BU, a + 0.065, b - 0.065, za + 0.075, zb - 0.075, -0.465, -0.460)
            disc(LE, (a + b) / 2, (za + zb) / 2, 0.07, -0.465, -0.43, seg=6)
    box(BU, -0.012, 0.012, z0, 2.95, -0.50, -0.42)
    for s in (-1, 1):
        box(PO, *X(s, 1.03, 1.13), z0, z1 + 0.10, -0.50, 0.12)
        box(PO, *X(s, 1.13, 1.32), z0, z1 + 0.10, 0.0, 0.08)
        box(PO, *X(s, 1.32, 1.42), z0, 5.0, 0.0, 0.15)
        box(PO, *X(s, 1.42, 1.50), 4.60, 5.38, 0.0, 0.15)      # orecchie
        box(PO, *X(s, 1.03, 1.50), SOGLIA - 0.1, 0.72, 0.0, 0.17)
        box(FI, *X(s, 1.50, 1.85), 1.35, 5.45, 0.0, 0.05)
        tralcio(B_, PO, s * 1.68, 1.38, 5.45, 0.05, 0.30, 0.46)
        for z in (2.1, 3.1, 4.1):
            posa(PO, B_["fiore"], s * 1.68, z, 0.12, 0.55)
        box(ZO, *X(s, 1.50, 1.86), 0.0, 1.35, 0.0, 0.12)
    box(PO, -w, w, z1, z1 + 0.10, -0.50, 0.12)
    box(PO, -1.32, 1.32, z1 + 0.10, 5.28, 0.0, 0.08)
    box(PO, -1.50, 1.50, 5.28, 5.38, 0.0, 0.15)
    box(PO, -1.58, 1.58, 5.40, 5.76, 0.0, 0.10)
    girali(B_, PO, -1.55, 1.55, 5.58, 0.30, 0.10, B_["testina_piccola"])
    for z0_, z1_, sp in ((5.76, 5.83, 0.06), (5.83, 5.91, 0.14), (5.91, 6.03, 0.22), (6.03, 6.10, 0.28)):
        box(PO, -1.56 - sp * 0.9, 1.56 + sp * 0.9, z0_, z1_, 0.0, sp + 0.12)
    for s in (-1, 1):
        posa(PL, S["angelo_ritto"], s * 1.52, 6.10, 0.20, 0.60, s)
        posa(PL, S["putto_ala"], s * 0.80, 6.28, 0.18, 0.80, s)
        posa(PL, S["frutta"], s * 0.80, 6.20, 0.16, 0.26, s, 0.22)
        posa(PL, S["frutta"], s * 1.14, 6.19, 0.16, 0.22, s, 0.20)
        nastro(PL, curva([(s * 0.14, 6.14), (s * 0.34, 6.20), (s * 0.30, 6.42), (s * 0.18, 6.52)], 4), 0.13, 0.02, 0.30)
        ricciolo(PL, s * 0.32, 6.24, 0.13, 0.02, 0.32, s)
        # cartella col baldacchino in alto
        box(PO, *X(s, 0.44, 0.52), 7.55, 8.10, 0.0, 0.16)
        nastro(PO, curva([(s * 0.56, 8.12), (s * 0.70, 7.98), (s * 0.60, 7.80), (s * 0.72, 7.60), (s * 0.60, 7.44)], 4), 0.12, 0.0, 0.16)
        ricciolo(PO, s * 0.64, 8.04, 0.11, 0.0, 0.18, s)
        ricciolo(PO, s * 0.62, 7.54, 0.10, 0.0, 0.17, -s)
    prisma(PL, [(-0.24, 6.10), (0.24, 6.10), (0.17, 6.55), (0.24, 6.62), (0.24, 6.70), (-0.24, 6.70), (-0.24, 6.62), (-0.17, 6.55)], 0.0, 0.36)
    posa(PL, S["testina"], 0.0, 6.34, 0.34, 0.36)
    posa(PL, S["cristo"], 0.0, 6.68, 0.20, 1.12)
    arco(PL, 0.0, 7.40, 0.17, 0.17, 0.025, 0.10, 0.13, t1=2 * math.pi, n=14)
    box(FR, -0.44, 0.44, 7.52, 8.10, 0.0, 0.05)
    box(PO, -0.52, 0.52, 7.50, 7.57, 0.0, 0.14)
    for z in (7.72, 7.94):
        for x in (-0.28, 0.0, 0.28):
            posa(PO, B_["fiore"], x, z, 0.05, 0.62)
    for z0_, z1_, sp in ((8.10, 8.17, 0.10), (8.17, 8.24, 0.18), (8.24, 8.31, 0.25)):
        box(PO, -0.46 - sp * 0.7, 0.46 + sp * 0.7, z0_, z1_, 0.0, sp + 0.05)


# ---- secondo ordine ------------------------------------------------------------------------------------------------------
VOLUTA = [(6.55, 12.66), (6.80, 12.44), (6.92, 12.12), (7.14, 11.86), (7.45, 11.70), (7.85, 11.62), (8.12, 11.62)]


def ordine_alto(S, B_, sol):
    r = 0.41
    sol(True)
    for s in (-1, 1):
        a, b, c = *X(s, 2.95, 4.88), s * NAL
        box(MA, a, b, 11.0, 12.43, -0.95, 0.0)
        for q0, q1 in ((a, c - r), (c + r, b)):
            box(MA, q0, q1, 12.43, 13.87, -0.95, 0.0)
        arco_muro(MA, c, 13.87, r, a, b, 14.40, -0.95, 0.0, 10)
        box(MA, a, b, 14.40, 16.45, -0.95, 0.0)
        for x0, x1, p, q in ALTE:
            box(MA, *X(s, x0, x1), 11.0, 16.45, -0.95, 0.08)
        box(MA, *X(s, 5.98, MURO2), 11.0, 16.45, -0.95, 0.0)
        box(MA, *X(s, 0.75, 1.94), 11.0, 16.45, -0.95, 0.0)
        box(MA, *X(s, 0.0, 8.05), 10.05, 11.02, -0.95, 0.02)       # parapetto basso
        box(MA, *X(s, 8.02, 9.22), 10.05, 11.05, -0.85, 0.12)
    box(MA, -0.75, 0.75, 11.0, 12.02, -0.95, 0.0)
    box(MA, -0.75, 0.75, 15.50, 16.45, -0.95, 0.0)
    sol(False)
    D1, D2 = 0.08, 0.20
    for s in (-1, 1):
        for x0, x1, a, b in ALTE:
            scanalata(MB, SA, *X(s, a, b), D2, 11.12, 15.36, 8)
            scanalata(MB, SA, *X(s, x0, a), D1, 11.12, 15.36, 1 if a - x0 < 0.15 else 2)
            scanalata(MB, SA, *X(s, b, x1), D1, 11.12, 15.36, 3)
        t = [(*X(s, 0.0, MURO2), 0.0)] + [(*X(s, x0, x1), D1) for x0, x1, a, b in ALTE] + [(*X(s, a, b), D2) for x0, x1, a, b in ALTE]
        capi = (1, 0) if s < 0 else (0, 1)
        # base bianca su tutta la larghezza, fin sotto la statua
        tb = [(*X(s, 0.0, 8.02), 0.02)] + t[1:]
        fascia(PL, tb, 10.98, 11.05, 0.08, 0.9, capi)
        fascia(PL, tb, 11.05, 11.12, 0.04, 0.9, capi)
        for x0, x1, a, b in ALTE:                          # i risalti continuano nel parapetto
            box(MA, *X(s, x0, x1), 10.05, 10.98, 0.0, D1 + 0.03)
            box(MA, *X(s, a, b), 10.05, 10.98, 0.0, D2 + 0.03)
        # marcapiano del solo tratto esterno e collarino
        box(MB, *X(s, 5.98, MURO2 + 0.08), 12.60, 12.70, -0.9, 0.08)
        box(MB, *X(s, 5.98, MURO2 + 0.05), 12.54, 12.60, -0.9, 0.04)
        fascia(MB, t, 15.36, 15.43, 0.04, 0.9, capi)
        # capitelli ionici: fogliette, rotoli, abaco incurvato
        for x0, x1, a, b in ALTE:
            c = s * (a + b) / 2
            for j in range(4):
                posa(FC, B_["acanto"], s * (a + (b - a) * (j + 0.5) / 4), 15.54, D2 - 0.02, 0.20, 1 if j % 2 else -1)
            for x, q, d in ((a + 0.05, -1, D2), (b - 0.05, 1, D2), (x0 - 0.02, -1, D1), (x1 + 0.02, 1, D1)):
                ricciolo(FC, s * x, 15.82, 0.145, d - 0.06, d + 0.15, -s * q, 0.05)
            box(FC, *X(s, a, b), 15.74, 15.88, 0.0, D2 + 0.13)
            for j in range(5):
                ball(FC, s * (a + 0.16 + (b - a - 0.32) * j / 4), 15.76, D2 + 0.13, 0.045, seg=5)
            box(FC, *X(s, x0 - 0.10, x1 + 0.10), 15.94, 16.02, 0.0, D1 + 0.14)
            box(FC, *X(s, a - 0.06, b + 0.06), 15.94, 16.02, 0.0, D2 + 0.17)
            posa(FC, B_["fiore"], c, 15.92, D2 + 0.12, 0.42)
        # trabeazione
        fascia(MB, t, 16.02, 16.20, 0.02, 0.9, capi)
        fascia(MB, t, 16.20, 16.36, 0.05, 0.9, capi)
        fascia(MB, t, 16.36, 16.44, 0.11, 0.9, capi)
        sol(True)
        fascia(FA, t, 16.44, 16.86, 0.03, 0.9, capi)
        sol(False)
        fascia(MB, t, 16.86, 16.92, 0.08, 0.9, capi)
        fascia(SA, t, 16.92, 17.05, 0.09, 0.9, capi)
        fascia(MB, t, 17.05, 17.10, 0.20, 0.9, capi)
        fascia(OM, t, 17.10, 17.14, 0.28, 0.9, capi)
        sol(True)
        fascia(MB, t, 17.14, 17.26, 0.32, 0.95, capi)
        fascia(CO, t, 17.26, 17.38, 0.38, 0.95, capi)
        sol(False)
        for a, b, d in ((*X(s, 0.02, 1.9), 0.0), (*X(s, 3.0, 4.84), 0.0), (*X(s, 6.02, MURO2), 0.0), *t[3:]):
            dentelli(MB, a, b, 16.93, 17.05, d + 0.08, d + 0.18, 0.125)
        girali(B_, FC, *X(s, 3.0, 4.84), 16.66, 0.38, 0.04, B_["fiore"])
        for x0, x1, a, b in ALTE:
            girali(B_, FC, *X(s, a, b), 16.66, 0.38, D2 + 0.04, B_["vaso"])
        posa(FC, B_["fiore"], s * 6.27, 16.66, 0.03, 0.92)
        girali(B_, FC, *X(s, 1.12, 1.92), 16.66, 0.38, 0.04)
        # voluta fra il muro alto e il piedistallo del santo
        linea = curva([(s * x, z) for x, z in VOLUTA], 4)
        sol(True)
        for (xa, za), (xb, zb) in zip(linea, linea[1:]):
            prisma(MA, [(xa, 11.0), (xb, 11.0), (xb, zb), (xa, za)], -0.70, 0.02)
        sol(False)
        nastro(CO, linea, 0.07, -0.72, 0.05)
        for x, z, q in ((6.82, 12.58, 0.15), (7.00, 12.14, 0.085), (7.26, 11.90, 0.10), (7.60, 11.76, 0.08)):
            ricciolo(FC, s * x, z, q, -0.40, 0.10, -s, 0.05)
        # piedistallo con le mensole a rotolo e statua: San Pietro a sinistra, San Paolo a destra
        c = s * 8.54
        sol(True)
        box(PL, c - 0.42, c + 0.42, 11.05, 12.02, -0.62, 0.20)
        sol(False)
        box(PL, c - 0.62, c + 0.62, 11.05, 11.13, -0.72, 0.32)
        for q in (-1, 1):
            nastro(FC, curva([(c + q * 0.46, 11.98), (c + q * 0.60, 11.76), (c + q * 0.46, 11.54), (c + q * 0.60, 11.28), (c + q * 0.46, 11.14)], 4), 0.15, -0.45, 0.24)
            ricciolo(FC, c + q * 0.56, 11.82, 0.165, -0.45, 0.27, -q)
            ricciolo(FC, c + q * 0.56, 11.30, 0.150, -0.45, 0.27, q)
        posa(FC, B_["fiore"], c, 11.56, 0.20, 1.10)
        for g in (-1, 1):
            posa(FC, B_["girale"], c + g * 0.22, 11.78, 0.20, 0.36, g)
            posa(FC, B_["girale"], c + g * 0.22, 11.32, 0.20, 0.36, -g, giro=math.pi)
        box(PL, c - 0.48, c + 0.48, 12.02, 12.09, -0.68, 0.28)
        box(PL, c - 0.54, c + 0.54, 12.09, 12.18, -0.74, 0.34)
        box(ST, c - 0.38, c + 0.38, 12.18, 12.28, -0.56, 0.18)
        posa(ST, S["pietro"] if s < 0 else S["paolo"], c, 12.26, -0.18, 1.17, 1)
        aureola(c + 0.02, 14.24, -0.16, 0.27)
        nicchia_alta(S, B_, s * NAL, s)
    finestrone(S, B_, sol)


def nicchia_alta(S, B_, c, s):
    """nicchia di San Sebastiano (sinistra) e di San Giovanni Battista (destra): cornice a dentelli, girali, vasi di fiori, cartiglio."""
    r, zi = 0.41, 13.87
    conca("gcx_nicchia", c, r, 12.43, zi, 0.50)
    arco(PL, c, zi, r + 0.05, r + 0.05, 0.10, -0.02, 0.09, n=12)
    for q in (-1, 1):
        box(PL, *sorted((c + q * r, c + q * (r + 0.10))), 12.43, zi, -0.02, 0.09)
        dentelli_v(FC, c + q * (r + 0.05), 12.50, zi, 0.09, 0.11)
        box(FC, *sorted((c + q * (r + 0.10), c + q * 0.68)), 12.43, 14.85, 0.0, 0.05)
        nastro(FC, curva([(c + q * 0.60, 12.90), (c + q * 0.70, 13.10), (c + q * 0.58, 13.40), (c + q * 0.70, 13.65), (c + q * 0.60, 13.90)], 3), 0.06, 0.03, 0.12)
        for z, k in ((14.08, 0.42), (14.40, 0.46), (14.72, 0.40)):
            posa(FC, B_["girale"], c + q * (0.56 if z < 14.5 else 0.48), z, 0.04, k, q)
        # voluta e vaso di fiori sulla mensola
        ricciolo(FC, c + q * 0.84, 12.58, 0.13, 0.0, 0.20, q)
        box(FC, *sorted((c + q * 0.72, c + q * 0.94)), 12.70, 12.76, 0.0, 0.18)
        posa(FC, S["frutta"], c + q * 0.82, 12.96, 0.08, 0.19, q, 0.27)
        # testine alate e cartiglio sotto la mensola
        posa(FC, S["testina"], c + q * 0.66, 11.98, 0.03, 0.44, q)
        ricciolo(FC, c + q * 0.40, 12.10, 0.10, 0.0, 0.16, q)
        ricciolo(FC, c + q * 0.36, 11.62, 0.10, 0.0, 0.16, -q)
        # cimasa
        ricciolo(FC, c + q * 0.52, 15.25, 0.11, 0.0, 0.20, q)
        posa(FC, B_["girale"], c + q * 0.30, 15.34, 0.04, 0.50, q)
        posa(FC, B_["fiore"], c + q * 0.42, 15.42, 0.06, 0.60, q)
        posa(FC, B_["girale"], c + q * 0.16, 15.60, 0.04, 0.40, q)
    box(PL, c - 0.34, c + 0.34, 14.40, 14.92, 0.0, 0.03)
    box(CO, c - 0.10, c + 0.10, 14.30, 14.40, 0.0, 0.16)
    for z0, z1, sp, m in ((14.92, 14.98, 0.04, PL), (14.98, 15.06, 0.10, FC), (15.06, 15.13, 0.17, CO)):
        box(m, c - 0.44 - sp, c + 0.44 + sp, z0, z1, 0.0, sp + 0.08)
    posa(FC, B_["conchiglia"], c, 15.36, 0.06, 0.40)
    posa(FC, S["frutta"], c, 15.68, 0.06, 0.13, 1, 0.24)
    for z0, z1, sp, m in ((12.36, 12.43, 0.30, CO), (12.29, 12.36, 0.24, FC), (12.23, 12.29, 0.16, FC)):
        box(m, c - 0.68 - sp, c + 0.68 + sp, z0, z1, -0.45 if m == CO else 0.0, sp + 0.04)
    ov = lambda a, b, n=18: [(c + a * math.cos(t), 11.86 + b * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
    prisma(FC, ov(0.46, 0.37), 0.0, 0.09)
    prisma(PL, ov(0.33, 0.25), 0.09, 0.13)
    nastro(FC, ov(0.38, 0.30) + ov(0.38, 0.30)[:1], 0.06, 0.09, 0.15)
    posa(PL, S["sebastiano"] if s < 0 else S["battista"], c, 12.50, -0.14, 1.33 if s < 0 else 1.28)
    box(PL, c - 0.27, c + 0.27, 12.43, 12.52, -0.36, 0.10)


def dentelli_v(mat, x, z0, z1, d0, d1, passo=0.11):
    n = round((z1 - z0) / passo)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        box(mat, x - 0.03, x + 0.03, z - passo * 0.28, z + passo * 0.28, d0, d1)


def finestrone(S, B_, sol):
    """finestra grande con la transenna traforata, fra pilastrini scolpiti, mensole coi vasi, erme e la cornice che s'incurva."""
    w, z0, z1, f = 0.73, 12.02, 15.28, 0.27
    n = 12
    R = (w * w + f * f) / (2 * f)
    tm = math.asin(w / R)
    arcone = lambda e=0.0: [(((R + e) * math.sin(-tm + 2 * tm * i / n)), z1 + f - R + (R + e) * math.cos(-tm + 2 * tm * i / n)) for i in range(n + 1)]
    luce = [(-w, z0), (w, z0)] + arcone()[::-1]
    prisma(BU, luce, -0.52, -0.46)                         # da lontano (LOD1) resta questa, scura come la si vede dalla piazza
    a, b = w - 0.025, 0.42
    for k in range(8):                                     # la pietra è a riquadri sotto 0,85 m, che da lontano spariscono
        za, zb = z0 + 0.02 + b * k, min(z0 + 0.02 + b * (k + 1), z1)
        for q in (-1, 1):
            box("gcx_transenna", *X(q, 0.0, a), za, zb, -0.46, -0.42)
    for q in (-1, 1):
        prisma("gcx_transenna", [(0.0, z1), (q * a, z1), *[(x, z - 0.02) for x, z in (arcone() if q < 0 else arcone()[::-1]) if x * q > 0.01], (0.0, z1 + f - 0.02)], -0.46, -0.42)
    for j in range(16):                                    # fori alterni: esagoni e fiori a quattro petali
        z = z0 + 0.13 + 0.215 * j
        for i in range(-2, 3):
            x = 0.268 * i
            if z > z1 + f - 0.10 - 0.45 * x * x:
                continue
            if (i + j) % 2:
                prisma(BU, [(x + 0.112 * math.cos(math.pi * k / 3), z + 0.085 * math.sin(math.pi * k / 3)) for k in range(6)], -0.42, -0.413)
            else:
                prisma(BU, [(x + (0.096 if k % 2 == 0 else 0.052) * math.cos(math.pi * k / 4), z + (0.096 if k % 2 == 0 else 0.052) * math.sin(math.pi * k / 4)) for k in range(8)], -0.42, -0.413)
    for (xa, za), (xb, zb) in zip(arcone(), arcone()[1:]):
        prisma(MA, [(xa, za), (xb, zb), (xb, 15.62), (xa, 15.62)], -0.95, 0.0)
    nastro(FC, arcone(0.10), 0.16, -0.02, 0.10)
    for s in (-1, 1):
        # pilastrini scolpiti e fianchi del vano
        cc = s * 0.88
        box(PL, cc - 0.13, cc + 0.13, 12.14, 14.92, 0.0, 0.12)
        tralcio(B_, FC, cc, 12.18, 14.88, 0.12, 0.23, 0.44)
        for z in (13.0, 13.62, 14.24):
            posa(FC, B_["fiore"], cc, z, 0.14, 0.55)
        box(PL, cc - 0.17, cc + 0.17, 12.02, 12.14, 0.0, 0.22)
        box(PL, cc - 0.16, cc + 0.16, 14.92, 15.00, 0.0, 0.20)
        posa(FC, S["testina"], cc, 15.22, 0.10, 0.40)
        posa(FC, S["frutta"], s * 1.12, 15.28, 0.04, 0.17, s, 0.20)
        # fascia esterna mossa, erma in alto, vaso di fiori sulla voluta
        box(PL, *X(s, 1.02, 1.10), 12.14, 15.02, 0.0, 0.07)
        nastro(FC, curva([(s * 1.14, 12.55), (s * 1.22, 12.95), (s * 1.12, 13.35), (s * 1.18, 13.75), (s * 1.12, 14.05)], 4), 0.09, 0.0, 0.13)
        posa(FC, S["testina"], s * 1.30, 14.62, 0.04, 0.42, s)
        nastro(FC, curva([(s * 1.26, 14.42), (s * 1.18, 14.22), (s * 1.26, 14.02)], 3), 0.13, 0.0, 0.14)
        posa(FC, B_["acanto"], s * 1.30, 14.30, 0.04, 0.34, s)
        c = s * 1.47
        box(PL, c - 0.32, c + 0.32, 12.02, 12.20, 0.0, 0.24)
        ricciolo(FC, c + s * 0.02, 12.44, 0.24, 0.0, 0.24, s, 0.06)
        nastro(FC, curva([(c - s * 0.18, 12.50), (c - s * 0.12, 12.72), (c, 12.84)], 3), 0.10, 0.0, 0.22)
        lathe(FC, c, 0.10, 12.72, [(0.0, 0.20), (0.06, 0.20), (0.10, 0.08), (0.18, 0.10), (0.28, 0.17), (0.34, 0.12)], seg=8)
        posa(FC, S["frutta"], c, 13.22, 0.08, 0.22, s, 0.30)
        posa(FC, S["frutta"], c, 13.58, 0.08, 0.12, s, 0.28)
        # sotto il davanzale: festoni e teste-mensola
        nastro(FC, curva([(c - 0.28, 11.84), (c - 0.18, 11.62), (c, 11.54), (c + 0.18, 11.62), (c + 0.28, 11.84)], 3), 0.12, 0.0, 0.20)
        posa(FC, B_["conchiglia"], s * 0.92, 11.72, 0.06, 0.34)
        lathe(FC, s * 0.92, 0.10, 11.40, [(0.0, 0.03), (0.07, 0.07), (0.16, 0.05), (0.20, 0.09)], seg=7)
        nastro(FC, curva([(s * 0.12, 11.82), (s * 0.24, 11.64), (s * 0.42, 11.58), (s * 0.58, 11.66), (s * 0.68, 11.82)], 3), 0.10, 0.0, 0.18)
        posa(FC, B_["fiore"], s * 0.40, 11.76, 0.04, 0.44)
        # fregio sopra la finestra: gruppi di girali che salgono verso il cartiglio
        for x, z, k in ((0.50, 16.52, 0.62), (0.86, 16.44, 0.58), (0.68, 16.76, 0.50), (1.20, 16.26, 0.46), (1.34, 16.06, 0.34)):
            posa(FC, B_["girale"], s * x, z, 0.06, k, s)
        posa(FC, S["frutta"], s * 0.78, 16.60, 0.08, 0.16, s, 0.18)
        ricciolo(FC, s * 0.28, 16.86, 0.10, 0.0, 0.22, -s)
        ricciolo(FC, s * 0.28, 16.42, 0.09, 0.0, 0.22, s)
    posa(FC, B_["alloro"], 0.0, 11.72, 0.08, 0.75, giro=math.pi / 2)
    posa(FC, S["frutta"], 0.0, 11.56, 0.06, 0.10, 1, 0.18)
    box(FC, -1.80, 1.80, 11.86, 11.95, 0.0, 0.20)
    box(CO, -1.84, 1.84, 11.95, 12.02, -0.45, 0.27)
    # archivolto fiorito, chiave e cornice mistilinea coi dentelli
    for i, (x, z) in enumerate(arcone(0.12)[1:-1]):
        posa(FC, B_["fiore"] if i % 2 else B_["alloro"], x, z, 0.08, 0.55 if i % 2 else 0.42, 1 if x > 0 else -1)
    prisma(FC, [(-0.10, 15.50), (0.10, 15.50), (0.15, 15.84), (-0.15, 15.84)], 0.0, 0.28)
    ricciolo(FC, 0.0, 15.78, 0.11, 0.0, 0.30, 1)
    cima = [(-1.50, 15.74), (-1.20, 15.74), (-1.00, 15.80), (-0.70, 15.96), (-0.36, 16.07), (0.0, 16.11), (0.36, 16.07), (0.70, 15.96), (1.00, 15.80), (1.20, 15.74), (1.50, 15.74)]
    for m, dz, l, sp in ((FC, 0.0, 0.10, 0.18), (MB, 0.09, 0.09, 0.28), (CO, 0.18, 0.09, 0.36)):
        nastro(m, [(x * (1 + sp * 0.12), z + dz) for x, z in cima], l, 0.0, sp + 0.10)
    for (xa, za), (xb, zb) in zip(cima, cima[1:]):
        k = max(1, round(math.hypot(xb - xa, zb - za) / 0.125))
        for j in range(k):
            x, z = xa + (xb - xa) * (j + 0.5) / k, za + (zb - za) * (j + 0.5) / k
            box(FC, x - 0.035, x + 0.035, z - 0.04, z + 0.05, 0.26, 0.33)
    prisma(FC, [(-0.22, 16.36), (0.22, 16.36), (0.28, 16.62), (0.20, 16.90), (-0.20, 16.90), (-0.28, 16.62)], 0.0, 0.18)
    box(FC, -0.24, 0.24, 16.90, 16.98, 0.0, 0.24)


# ---- terzo ordine --------------------------------------------------------------------------------------------------------
ALI = [(3.02, 19.72), (3.12, 19.34), (3.36, 18.98), (3.72, 18.70), (4.12, 18.50), (4.52, 18.40), (5.00, 18.38)]


def coronamento(S, B_, sol):
    """attico col finestrino, ali a volute con gli angeli, timpano spezzato e la croce."""
    z0 = 17.38
    sol(True)
    for s in (-1, 1):
        box(MA, *X(s, 0.42, MURO3), z0, 20.32, -0.85, 0.0)
    box(MA, -0.42, 0.42, z0, 18.08, -0.85, 0.0)
    box(MA, -0.42, 0.42, 19.00, 20.32, -0.85, 0.0)
    sol(False)
    # finestrino: transenna, mostra, davanzale, riccioli ai lati
    box(BU, -0.42, 0.42, 18.08, 19.00, -0.46, -0.40)
    for q in (-1, 1):
        box("gcx_transenna", *X(q, 0.0, 0.40), 18.10, 18.54, -0.40, -0.36)
        box("gcx_transenna", *X(q, 0.0, 0.40), 18.54, 18.98, -0.40, -0.36)
    for j in range(4):
        for i in range(-1, 2):
            x, z, k = 0.25 * i, 18.20 + 0.225 * j, (i + j) % 2
            prisma(BU, [(x + (0.095 if k else (0.085 if q % 2 == 0 else 0.038)) * math.cos(math.pi * q / (3 if k else 4)), z + (0.080 if k else (0.085 if q % 2 == 0 else 0.038)) * math.sin(math.pi * q / (3 if k else 4)))
                        for q in range(6 if k else 8)], -0.36, -0.353)
    for s in (-1, 1):
        box(MB, *X(s, 0.42, 0.55), 17.96, 19.12, -0.36, 0.10)
        box(FC, *X(s, 0.55, 0.70), 17.88, 19.26, 0.0, 0.15)
        nastro(FC, curva([(s * 0.86, 18.02), (s * 0.98, 18.16), (s * 0.84, 18.36), (s * 0.96, 18.54), (s * 1.18, 18.52)], 4), 0.09, 0.0, 0.10)
        nastro(FC, curva([(s * 0.96, 18.56), (s * 0.86, 18.74), (s * 1.00, 18.92), (s * 0.86, 19.08)], 4), 0.08, 0.0, 0.10)
        for x, z, r in ((0.88, 18.02, 0.09), (1.18, 18.56, 0.09), (0.92, 19.06, 0.09)):
            ricciolo(FC, s * x, z, r, 0.0, 0.11, s, 0.04)
        nastro(FC, curva([(s * 0.08, 19.36), (s * 0.24, 19.44), (s * 0.44, 19.36), (s * 0.62, 19.44)], 3), 0.09, 0.0, 0.10)
        ricciolo(FC, s * 0.60, 19.46, 0.10, 0.0, 0.12, s, 0.04)
    box(MB, -0.55, 0.55, 19.00, 19.12, -0.36, 0.10)
    box(FC, -0.70, 0.70, 19.12, 19.26, 0.0, 0.15)
    box(CO, -0.78, 0.78, 19.26, 19.34, 0.0, 0.24)
    dentelli(FC, -0.72, 0.72, 19.20, 19.26, 0.15, 0.20, 0.14)
    box(MB, -0.55, 0.55, 17.96, 18.08, -0.36, 0.10)
    box(CO, -0.78, 0.78, 17.82, 17.90, 0.0, 0.18)
    posa(FC, B_["conchiglia"], 0.0, 19.56, 0.02, 0.46)
    # lesene, fregio, cornice
    D1, D2 = 0.07, 0.17
    for s in (-1, 1):
        scanalata(MB, SA, *X(s, 2.04, 2.74), D2, z0, 19.80, 8, 17.98)
        scanalata(MB, SA, *X(s, 1.94, 2.04), D1, z0, 19.80, 1, 17.98)
        scanalata(MB, SA, *X(s, 2.74, MURO3), D1, z0, 19.80, 3, 17.98)
    t = [(-MURO3, MURO3, 0.0)] + [(*X(s, 1.94, MURO3), D1) for s in (-1, 1)] + [(*X(s, 2.04, 2.74), D2) for s in (-1, 1)]
    fascia(MB, t, 19.80, 19.90, 0.05, 0.85)
    fascia(FA, t, 19.90, 20.24, 0.02, 0.85)
    fascia(MB, t, 20.24, 20.30, 0.07, 0.85)
    fascia(SA, t, 20.30, 20.42, 0.08, 0.85)
    fascia(MB, t, 20.42, 20.47, 0.17, 0.85)
    sol(True)
    fascia(MB, t, 20.47, 20.58, 0.22, 0.88)
    fascia(CO, t, 20.58, 20.70, 0.27, 0.88)
    sol(False)
    for a, b, d in ((-1.9, 1.9, 0.0), *t[3:]):
        dentelli(MB, a, b, 20.31, 20.42, d + 0.07, d + 0.15, 0.125)
    for s in (-1, 1):
        # timpano spezzato: il corpo è un cuneo, la cornice inclinata gli sta sopra
        pie, colmo = (s * 3.10, 20.70), (s * 1.02, 21.66)
        prisma(MA, [(s * 3.0, 20.70), (s * 1.02, 20.70), (s * 1.02, 21.62)], -0.80, 0.02)
        for m, dz, l, sp in ((SA, -0.10, 0.10, 0.10), (MB, 0.0, 0.10, 0.18), (CO, 0.09, 0.09, 0.26)):
            nastro(m, [(pie[0] + s * dz * 1.2, pie[1] + dz), (colmo[0], colmo[1] + dz)], l, -0.85, sp)
        for i in range(13):
            f = (i + 0.7) / 13.4
            x, z = pie[0] + (colmo[0] - pie[0]) * f, pie[1] + (colmo[1] - pie[1]) * f - 0.09
            if z - 0.05 > 20.70:
                box(MB, x - 0.035, x + 0.035, z - 0.05, z + 0.05, 0.05, 0.15)
        # ali a voluta
        linea = curva([(s * x, z) for x, z in ALI], 4)
        sol(True)
        for (xa, za), (xb, zb) in zip(linea, linea[1:]):
            prisma(MA, [(xa, z0), (xb, z0), (xb, zb), (xa, za)], -0.62, 0.0)
        sol(False)
        nastro(CO, linea, 0.07, -0.66, 0.05)
        for x, z, r in ((3.22, 19.64, 0.13), (3.42, 19.16, 0.12), (3.84, 18.80, 0.15), (4.42, 18.55, 0.14)):
            ricciolo(FC, s * x, z, r, -0.42, 0.05, -s, 0.05)
        # piedistallo con la grande spirale e l'angelo
        c = s * 5.52
        sol(True)
        box(MA, c - 0.58, c + 0.58, z0, 18.90, -0.72, 0.12)
        sol(False)
        box(MB, c - 0.62, c + 0.62, z0, 17.62, -0.76, 0.17)
        chiocciola(MB, c, 18.32, 0.36, 0.12, 0.20, s=s, giri=2.0, spesso=0.22)
        disc(MB, c, 18.32, 0.30, 0.12, 0.135, seg=18)
        for q in (-1, 1):
            ricciolo(MB, c + q * 0.58, 18.62, 0.17, -0.55, 0.12, q, 0.04)
            ricciolo(MB, c + q * 0.60, 18.20, 0.14, -0.55, 0.12, -q, 0.04)
        box(CO, c - 0.50, c + 0.50, 18.88, 18.98, -0.72, 0.18)
        box(MB, c - 0.36, c + 0.36, 18.98, 19.18, -0.58, 0.06)
        box(MB, c - 0.42, c + 0.42, 19.18, 19.25, -0.64, 0.12)
        box(ST, c - 0.30, c + 0.30, 19.25, 19.34, -0.52, 0.0)
        posa(ST, S["michele"] if s < 0 else S["custode"], c, 19.33, -0.26, 0.70, 1)
    # piedistallo della croce: dado, foglia d'acanto rovesciata, abaco, sfera, croce trilobata
    sol(True)
    box(MA, -0.72, 0.72, 20.70, 21.08, -0.70, 0.02)
    sol(False)
    profilo = [(0.70, 21.08), (0.62, 21.30), (0.46, 21.52), (0.34, 21.76), (0.27, 22.00)]
    prisma(MA, [(-x, z) for x, z in profilo] + [(x, z) for x, z in profilo[::-1]], -0.55, -0.04)
    posa(MB, B_["acanto"], -0.12, 21.72, -0.05, 0.62, -1)
    posa(MB, B_["acanto"], 0.12, 21.72, -0.05, 0.62, 1)
    for s in (-1, 1):
        ricciolo(MB, s * 0.46, 21.62, 0.10, -0.40, 0.0, s, 0.04)
    box(MB, -0.31, 0.31, 21.98, 22.14, -0.58, 0.0)
    box(CO, -0.37, 0.37, 22.14, 22.24, -0.64, 0.06)
    lathe(MB, 0.0, -0.29, 22.24, [(0.0, 0.24), (0.08, 0.24), (0.12, 0.19), (0.22, 0.29), (0.36, 0.31), (0.48, 0.24), (0.55, 0.12)], seg=12)
    g, h = 0.065, 23.505
    prisma(ST, [(-g, 22.74), (g, 22.74), (g, h - g), (0.36, h - g), (0.36, h + g), (g, h + g), (g, 23.94), (-g, 23.94), (-g, h + g), (-0.36, h + g), (-0.36, h - g), (-g, h - g)], -0.35, -0.23)
    for x, z in ((0.0, 23.98), (-0.07, 23.90), (0.07, 23.90), (-0.40, 23.505), (-0.33, 23.58), (-0.33, 23.43), (0.40, 23.505), (0.33, 23.58), (0.33, 23.43)):
        disc(ST, x, z, 0.062, -0.35, -0.23, seg=7)
    tube(FE, (-0.20, 21.2, -0.62), (-0.20, 25.1, -0.62), 0.018, seg=4)


# ---- sagrato, fianchi, corpo, cupola, campanile --------------------------------------------------------------------------
def sagrato(sol):
    """quattro gradini che girano sui lati e due lampioni a tre lanterne."""
    sol(True)
    for j, e in enumerate((0.96, 0.64, 0.32, 0.0)):        # verso la piazza il sagrato si stringe
        lastra(GI, [(-8.75 - e, -0.5), (-7.25 - e, 4.30 + e), (7.10 + e, 4.30 + e), (8.60 + e, -0.5)][::-1], 0.0, SOGLIA * (j + 1) / 4)
    sol(False)
    for s in (-1, 1):
        x, d, z = s * 6.95, 3.65, SOGLIA
        lathe(FE, x, d, z, [(0.0, 0.24), (0.12, 0.24), (0.16, 0.19), (0.55, 0.15), (0.62, 0.18), (0.70, 0.12), (1.10, 0.10), (1.18, 0.13), (1.26, 0.07), (2.10, 0.05), (2.17, 0.08), (2.31, 0.05)], seg=8)
        for a, b, alto in ((0.0, 0.0, 2.40), (-0.42, 0.0, 2.15), (0.42, 0.0, 2.15)):
            if a:
                pt = curva([(x, z + 1.85), (x + a * 0.55, z + 1.78), (x + a, z + 2.02)], 3)
                for u, v in zip(pt, pt[1:]):
                    tube(FE, (*u, d), (*v, d), 0.018, seg=4)
            lathe(FE, x + a, d, z + alto - 0.12, [(0.0, 0.03), (0.06, 0.08), (0.12, 0.08)], seg=6)
            lathe("gcx_vetro", x + a, d, z + alto, [(0.0, 0.075), (0.26, 0.135)], seg=6)
            lathe(FE, x + a, d, z + alto + 0.26, [(0.0, 0.16), (0.04, 0.16), (0.16, 0.06), (0.24, 0.02)], seg=6)


DT, DR = -14.5, -28.9                                      # inizio e fine del transetto
DC, AC = -19.5, 5.62                                       # centro della cupola e apotema del tamburo


def corpo(sol):
    P = kit.P
    sol(True)
    box(FL, -9.50, 9.50, 0.0, 9.45, DT, -0.9)                                             # navate laterali
    box(FL, -6.05, 6.05, 9.4, 17.0, DT, -0.9)                                             # navata maggiore
    box(FL, -9.60, 9.60, 0.0, 15.95, DR, DT)                                              # transetto e crociera
    box(FL, -4.2, 5.6, 0.0, 11.5, -34.3, DR)                                              # presbiterio
    box(FL, 5.6, 9.6, 0.0, 7.4, -32.6, DR)                                                # sagrestia
    sol(False)
    box(TT, -9.45, 9.45, 9.45, 9.48, DT, -0.9)
    box(TT, -9.55, 9.55, 15.95, 15.98, DR, DT)
    box(TT, -4.15, 5.55, 11.5, 11.53, -34.2, DR)
    box(TT, 5.6, 9.5, 7.4, 7.43, -32.5, DR)
    # tetto della navata a due falde basse, dietro il parapetto
    v = [P(x, z, d) for d in (-0.95, DT) for x, z in ((-5.95, 17.02), (5.95, 17.02), (0.0, 18.05))]
    kit.add(TT, v, [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2], [0, 2, 5, 3], [0, 3, 4, 1]])
    # cordoli del presbiterio, della sagrestia e della testata
    for x0, x1, d0, d1, z in ((-4.3, 5.7, -34.4, -34.1, 11.62), (-4.3, -4.0, -34.1, DR, 11.62), (5.4, 5.7, -34.1, DR, 11.62), (5.7, 9.7, -32.7, -32.4, 7.52), (9.4, 9.7, -32.4, DR, 7.52)):
        box(CO, x0, x1, z - 0.24, z + 0.10, d0, d1)
    for d0, d1 in ((DT - 0.35, DT + 0.12), (DR - 0.12, DR + 0.35)):
        for a, b in (((-9.72, -6.05), (6.05, 9.72)) if d1 > DT else ((-9.72, 9.72),)):
            box(ME, a, b, 15.72, 15.92, d0, d1)
            box(CO, a, b, 15.92, 16.22, d0 - 0.04, d1 + 0.05)
    for x0, x1, d0, d1 in ((5.6, 9.72, -32.72, -32.5), (9.5, 9.72, -32.6, DR), (-4.32, 5.6, -34.42, -34.2)):
        box(ZO, x0, x1, 0.0, 1.05, d0, d1)
    # finestra del braccio destro, sopra la terrazza: strombo, arco e transenna
    c, w = 7.28, 0.46
    for m, e, d in ((ME, 0.20, 0.05), ):
        box(m, c - w - e, c - w, 11.35, 13.15, DT, DT + d)
        box(m, c + w, c + w + e, 11.35, 13.15, DT, DT + d)
        arco(m, c, 13.15, w + e / 2, w + e / 2, e, DT, DT + d, n=12)
        box(m, c - w - e - 0.05, c + w + e + 0.05, 11.22, 11.35, DT, DT + 0.12)
    transenna(c, 11.35, 13.15, w, DT + 0.012)
    for s in (-1, 1):
        # fianco della navata laterale: zoccolo, paraste, specchiature, cornice
        prima = lato(s, 9.50, 0.0)
        t = lambda d: -s * d
        tr = lambda a, b: sorted((t(a), t(b)))
        box(ZO, *tr(-0.9, DT), 0.0, 1.05, -0.2, 0.14)
        box(ME, *tr(-0.9, DT), 1.05, 1.20, -0.2, 0.17)
        box(ME, *tr(-0.9, DT), 1.20, 1.32, -0.2, 0.10)
        for a, b in ((-0.9, -1.75), (-5.0, -5.95), (-9.3, -10.25), (-13.55, DT)):
            box(FL, *tr(a, b), 1.32, 8.80, -0.1, 0.12)
        box(FL, *tr(-0.9, DT), 8.55, 9.05, -0.1, 0.12)
        box(ME, *tr(-0.9, DT), 9.05, 9.20, -0.3, 0.20)
        box(CO, *tr(-0.9, DT), 9.20, 9.45, -0.4, 0.28)
        box(CO, *tr(-0.9, DT), 9.45, 9.62, -0.45, 0.16)
        for a in (-3.4, -7.6, -11.9):                      # doccioni di pietra
            box(CO, t(a) - 0.09, t(a) + 0.09, 9.22, 9.36, 0.2, 0.55)
        kit.frame[:] = prima
        # fianco della navata maggiore: due specchiature, cornice a mensole, parapetto
        prima = lato(s, 6.05, 0.0)
        box(FL, *tr(-0.9, -2.0), 9.4, 16.35, -0.1, 0.16)
        for a, b in ((-8.35, -9.12), (-13.6, DT)):
            box(FL, *tr(a, b), 9.4, 16.35, -0.1, 0.16)
        box(FL, *tr(-0.9, DT), 15.10, 16.35, -0.1, 0.16)
        box(ME, *tr(-0.9, DT), 16.35, 16.44, -0.1, 0.22)
        n = 34
        for i in range(n):
            d = -1.2 + (DT + 1.4) * (i + 0.5) / n
            box(ME, t(d) - 0.10, t(d) + 0.10, 16.44, 16.64, 0.0, 0.42)
        box(CO, *tr(-0.9, DT + 0.1), 16.64, 16.78, -0.2, 0.52)
        box(FL, *tr(-0.9, DT + 0.1), 16.78, 17.28, -0.25, 0.10)
        box(CO, *tr(-0.9, DT + 0.1), 17.28, 17.36, -0.30, 0.15)
        for a in (-3.6, -6.4, -9.6, -12.4):
            box(CO, t(a) - 0.09, t(a) + 0.09, 16.80, 16.94, 0.0, 0.66)
        for a in (-3.45, -6.6, -11.4):                     # finestre ad arco basse, sopra la terrazza
            half_disc(BU, t(a), 12.45, 0.60, 0.0, 0.02, seg=12)
            box(BU, t(a) - 0.60, t(a) + 0.60, 11.55, 12.45, 0.0, 0.02)
            arco(ME, t(a), 12.45, 0.68, 0.68, 0.16, 0.0, 0.07, n=12)
        kit.frame[:] = prima
        # fianco del transetto
        prima = lato(s, 9.60, 0.0)
        box(ZO, *tr(DT, DR), 0.0, 1.05, -0.2, 0.12)
        box(ME, *tr(DT, DR), 1.05, 1.32, -0.2, 0.10)
        for a, b in ((DT, -15.6), (-17.6, -18.35), (-21.65, -22.4), (-24.2, -24.9), (-27.8, DR)):
            box(FL, *tr(a, b), 1.32, 15.45, -0.1, 0.12)
        box(FL, *tr(DT, DR), 15.25, 15.72, -0.1, 0.12)
        box(ME, *tr(DT, DR), 15.72, 15.92, -0.3, 0.20)
        box(CO, *tr(DT, DR), 15.92, 16.22, -0.4, 0.26)
        a = t(-20.0)
        for q in (-1, 1):
            box(ME, *sorted((a + q * 0.95, a + q * 1.15)), 10.6, 13.9, 0.0, 0.10)
        arco(ME, a, 13.9, 1.05, 1.05, 0.20, 0.0, 0.10, n=14)
        box(ME, a - 1.25, a + 1.25, 10.45, 10.6, 0.0, 0.18)
        transenna(a, 10.6, 13.9, 0.95, 0.012)
        a = t(-26.35)                                      # porticina del fondo
        box(LE, a - 0.55, a + 0.55, 0.0, 2.4, 0.0, 0.05)
        for q in (-1, 1):
            box(ME, *sorted((a + q * 0.55, a + q * 0.75)), 0.0, 2.6, 0.0, 0.16)
        box(ME, a - 0.75, a + 0.75, 2.4, 2.6, 0.0, 0.16)
        kit.frame[:] = prima
    cupola(sol)


def transenna(c, z0, zs, w, d):
    """finestra ad arco chiusa da una transenna di pietra a fori."""
    half_disc(BU, c, zs, w, d - 0.03, d - 0.015, seg=12)
    box(BU, c - w, c + w, z0, zs, d - 0.03, d - 0.015)
    m = max(1, math.ceil((zs - z0) / 0.8))
    for q in (-1, 1):
        for k in range(m):
            box("gcx_transenna", *sorted((c, c + q * (w - 0.025))), z0 + 0.02 + (zs - z0 - 0.02) * k / m, z0 + 0.02 + (zs - z0 - 0.02) * (k + 1) / m, d - 0.015, d)
        g = [(c + q * (w - 0.025) * math.cos(math.pi * i / 12), zs + (w - 0.025) * math.sin(math.pi * i / 12)) for i in range(7)]
        prisma("gcx_transenna", [(c, zs)] + g, d - 0.015, d)
    p = 0.26
    n = max(1, int((2 * w - 0.10) / p))
    for j in range(int((zs + w - z0) / p)):
        z = z0 + 0.17 + p * j
        for i in range(n):
            x = p * (i - (n - 1) / 2)
            if z > zs and math.hypot(x, z - zs) > w - 0.13:
                continue
            k = (i + j) % 2
            prisma(BU, [(c + x + (0.095 if k else (0.090 if q % 2 == 0 else 0.045)) * math.cos(math.pi * q / (3 if k else 4)), z + (0.090 if k or q % 2 == 0 else 0.045) * math.sin(math.pi * q / (3 if k else 4)))
                        for q in range(6 if k else 8)], d, d + 0.006)


def ottagono(a, fase=0.5):
    """pianta di un ottagono di apotema a centrato sulla cupola, con quattro lati paralleli ai muri."""
    r = a / math.cos(math.pi / 8)
    return [(r * math.cos(math.pi * (k + fase) / 4), DC + r * math.sin(math.pi * (k + fase) / 4)) for k in range(8)]


def cupola(sol):
    """tamburo ottagonale intonacato, gronda a mensole, tetto di coppi con le costole, lanternino."""
    P = kit.P
    sol(True)
    lastra(IN, ottagono(AC), 15.95, 20.36)
    sol(False)
    lastra(ME, ottagono(AC + 0.12), 20.24, 20.36)
    lastra(CO, ottagono(AC + 0.48), 20.56, 20.80)
    lastra(ME, ottagono(AC + 0.40), 20.50, 20.56)
    basso, alto = ottagono(AC + 0.34), ottagono(0.92)
    # le otto falde sono un solido chiuso: con fogli sciolti kit sceglie da sé il verso delle facce e in gioco il tetto è bucato
    kit.add(TE, [P(x, 20.78, d) for x, d in basso] + [P(x, 23.98, d) for x, d in alto],
            [list(range(8))[::-1], list(range(8, 16))] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)])
    for (xa, da), (xd, dd) in zip(basso, alto):            # costole
        tube(TE, (xa, 20.84, da), (xd, 24.02, dd), 0.13, 0.10, seg=5)
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    ox, oy = cx + DC * nx, cy + DC * ny
    for k in range(8):                                     # facce del tamburo: mensole e, su quattro lati, la finestra ad arco
        t = math.pi * k / 4
        c, s = math.cos(t), math.sin(t)
        vx, vy = nx * c + ux * s, ny * c + uy * s          # normale della faccia
        kit.frame[:] = [ox + AC * vx, oy + AC * vy, ux * c - nx * s, uy * c - ny * s, vx, vy]
        m = AC * math.tan(math.pi / 8)
        for i in range(9):
            x = -m + 2 * m * (i + 0.5) / 9
            box(ME, x - 0.10, x + 0.10, 20.32, 20.50, 0.0, 0.36)
        if k % 4 == 2:                                     # nelle foto la finestra c'è sui due lati verso le strade
            box(BU, -0.68, 0.68, 17.0, 18.45, 0.0, 0.015)
            half_disc(BU, 0.0, 18.45, 0.68, 0.0, 0.015, seg=14)
            arco(IN, 0.0, 18.45, 0.76, 0.76, 0.16, 0.0, 0.06, n=14)
            for q in (-1, 1):
                box(IN, *sorted((q * 0.68, q * 0.84)), 17.0, 18.45, 0.0, 0.06)
            box(ME, -0.92, 0.92, 16.88, 17.0, 0.0, 0.14)
            for q in (-0.34, 0.0, 0.34):
                box(FE, q - 0.025, q + 0.025, 17.0, 18.45 + math.sqrt(0.46 - q * q), 0.015, 0.04)
            box(FE, -0.68, 0.68, 17.9, 17.95, 0.015, 0.04)
        box(CO, -0.09, 0.09, 20.58, 20.72, 0.4, 0.95) if k % 2 else None
    kit.frame[:] = base
    # lanternino: piatto, volute, dado con le aperture, cappello a piramide, asta
    lathe(CO, 0.0, DC, 23.92, [(0.0, 1.05), (0.16, 1.08), (0.20, 0.95)], seg=16)
    lathe(PL, 0.0, DC, 24.10, [(0.0, 0.86), (0.18, 0.92), (0.40, 0.80), (0.62, 0.52), (0.85, 0.42), (1.02, 0.42)], seg=8)
    for k in range(8):
        t = math.pi * (k + 0.5) / 4
        ball(PL, 0.74 * math.cos(t), 24.38, DC + 0.74 * math.sin(t), 0.25, seg=7)
        tube(PL, (0.80 * math.cos(t), 24.45, DC + 0.80 * math.sin(t)), (0.42 * math.cos(t), 25.05, DC + 0.42 * math.sin(t)), 0.10, 0.06, seg=5)
    for f, h in quattro(0.0, DC, 0.36, 0.36):
        kit.frame[:] = f
        box(PL, -0.36, 0.36, 25.05, 25.72, -0.36, 0.0)
        box(CO, -0.46, 0.46, 25.12, 25.20, -0.36, 0.10)
        box(BU, -0.15, 0.15, 25.32, 25.60, 0.0, 0.01)
        box(CO, -0.44, 0.44, 25.72, 25.80, -0.36, 0.08)
        kit.frame[:] = base
    lathe(PL, 0.0, DC, 25.80, [(0.0, 0.52), (0.10, 0.34), (0.26, 0.05)], seg=4)
    tube(FE, (0.0, 25.9, DC), (0.0, 28.6, DC), 0.03, 0.015, seg=5)


def campanile(B_, sol):
    """torre quadrata del 1702 dietro il braccio sinistro: cella campanaria, dado alto col quadrilobo, cuspide a volute e croce."""
    x, d, h = -7.17, -30.62, 1.72
    base = kit.frame[:]
    sol(True)
    box(FL, x - h, x + h, 0.0, 21.6, d - h, d + h)
    box(FL, x - h + 0.10, x + h - 0.10, 21.6, 24.5, d - h + 0.10, d + h - 0.10)
    sol(False)
    for k, (f, _) in enumerate(quattro(x, d, h, h)):
        kit.frame[:] = f
        for q in (-1, 1):                                  # cantonali
            box(ME, *X(q, h - 0.42, h + 0.05), 0.0, 21.45, -0.1, 0.05)
            box(ME, *X(q, h - 0.62, h + 0.09), 20.66, 20.80, -0.1, 0.09)
            ricciolo(ME, q * (h - 0.62), 20.72, 0.09, 0.0, 0.09, q, 0.03)
        box(ME, -h - 0.10, h + 0.10, 17.72, 17.86, -0.2, 0.11)
        for q in (-1, 1):                                  # il secondo marcapiano si ferma ai lati dell'arco
            box(ME, *X(q, 0.56, h + 0.10), 19.42, 19.56, -0.2, 0.11)
        # cella: arco buio con la campana
        w, z0, zs = 0.38, 17.95, 20.0
        box(BU, -w, w, z0, zs, 0.0, 0.015)
        half_disc(BU, 0.0, zs, w, 0.0, 0.015, seg=12)
        arco(ME, 0.0, zs, w + 0.09, w + 0.09, 0.18, 0.0, 0.05, n=12)
        for q in (-1, 1):
            box(ME, *sorted((q * w, q * (w + 0.18))), z0, zs, 0.0, 0.05)
        lathe("bronzo_patina", 0.0, 0.0, 18.75, [(0.0, 0.29), (0.05, 0.28), (0.18, 0.20), (0.42, 0.16), (0.54, 0.13), (0.60, 0.03)], seg=12)
        box(LE, -0.34, 0.34, 19.34, 19.46, 0.0, 0.05)
        # cornice a mensole
        for i in range(9):
            q = -h + 0.12 + (2 * h - 0.24) * i / 8
            box(ME, q - 0.10, q + 0.10, 21.45, 21.65, 0.0, 0.26)
        box(CO, -h - 0.34, h + 0.34, 21.65, 21.80, -0.3, 0.34)
        box(CO, -h - 0.22, h + 0.22, 21.80, 21.88, -0.3, 0.22)
        # dado alto: riquadro incassato e quadrilobo
        e = h - 0.10
        for q in (-1, 1):
            box(FL, *X(q, e - 0.42, e + 0.05), 21.88, 24.42, -0.2, -0.04)
        box(FL, -e, e, 24.05, 24.42, -0.2, -0.04)
        for a, b in ((0.20, 0.0), (-0.20, 0.0), (0.0, 0.20), (0.0, -0.20)):
            disc(ME, a, 23.10 + b, 0.27, -0.12, -0.03, seg=12)
        disc(PL, 0.0, 23.10, 0.26, -0.05, -0.02, seg=12)
        box(CO, -e - 0.16, e + 0.16, 24.42, 24.62, -0.4, 0.06)
        for q in (-1, 1):
            box(CO, *X(q, e - 0.12, e + 0.16), 24.62, 25.20, -0.30, 0.02)
    kit.frame[:] = base
    r = [(24.62, 1.15), (24.90, 0.98), (25.20, 0.72), (25.48, 0.46), (25.70, 0.36), (25.86, 0.36)]
    lathe(CO, x, d, 0.0, [(z, q * 1.30) for z, q in r], seg=4)
    for q in (-1, 1):
        ricciolo(CO, x + q * 0.40, 25.78, 0.15, d - 0.2, d + 0.2, q, 0.04)
    box(CO, x - 0.08, x + 0.08, 25.8, 27.0, d - 0.07, d + 0.07)
    box(CO, x - 0.42, x + 0.42, 26.55, 26.70, d - 0.07, d + 0.07)


def masse(sol):
    """collisioni della parte alta: scatole semplici e invisibili al posto di cornici, archi e volute."""
    vera, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    sol(True)
    for x0, x1, z0, z1, d0, d1 in ((-9.95, 9.95, 8.95, 10.08, -0.9, 0.60), (-9.2, 9.2, 10.08, 11.05, -0.9, 0.10), (-MURO2, MURO2, 11.05, 17.38, -0.95, 0.1), (-8.1, -MURO2, 11.05, 11.9, -0.7, 0.05), (MURO2, 8.1, 11.05, 11.9, -0.7, 0.05),
                                   (-9.0, -8.1, 11.05, 14.2, -0.6, 0.2), (8.1, 9.0, 11.05, 14.2, -0.6, 0.2), (-MURO3, MURO3, 17.38, 20.7, -0.85, 0.1), (-6.1, -MURO3, 17.38, 18.7, -0.7, 0.1), (MURO3, 6.1, 17.38, 18.7, -0.7, 0.1),
                                   (-6.05, 6.05, 9.4, 17.3, DT, -0.9), (-5.6, 5.6, 15.95, 20.8, DC - 5.6, DC + 5.6), (-3.2, 3.2, 20.8, 23.0, DC - 3.2, DC + 3.2), (-8.9, -5.45, 15.9, 24.6, -32.34, -28.9)):
        box(M, x0, x1, z0, z1, d0, d1)
    sol(False)
    scultura._COLL["add"] = vera


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.COLORS["gcx_nicchia"], kit.COLORS["gcx_transenna"], kit.COLORS["gcx_vetro"] = (0.85, 0.60, 0.34), (0.80, 0.69, 0.51), (0.80, 0.80, 0.74)
    kit.start()
    kit.set_frame(A, B)
    sol = scultura.collisioni_inizio()
    sol(False)
    S, B_ = dict(scultura.santi()), dict(scultura.bestiario())
    import gallipoli_cattedrale as g                       # solo per il San Sebastiano, già scolpito lì
    g.Quota.attiva = False
    g.statue_nuove(scultura.figure(), S)
    B_["acanto"], B_["vaso"] = scultura.leggera("foglia_soffitto", 150), scultura.leggera("vaso_fregio", 200)
    statue(S)
    muto = lambda v: None                                  # in alto le collisioni le fa masse()
    ordine_basso(S, B_, sol)
    portale(S, B_, sol)
    ordine_alto(S, B_, muto)
    coronamento(S, B_, muto)
    sagrato(sol)
    corpo(sol)
    campanile(B_, sol)
    masse(sol)
    ob = kit.build(ID)
    # da lontano muri, cornici e scanalature restano interi: si alleggeriscono solo statue e intagli
    ob["lod1_min"], ob["lod1_fermi"] = 0.85, ",".join(m for m in kit.COLORS if m.startswith("gcx_") and m not in (FI, FC, ST))
    if not bozza:                                          # "-- bozza": salta la pulizia (un minuto) nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("galatone_cx_", 1694, {
        M: ("conci", 256, 11, 5, 0.045, 0.90, 0.10), MA: ("conci", 256, 12, 5, 0.045, 0.90, 0.10), FL: ("conci", 256, 13, 6, 0.055, 0.88, 0.09), ZO: ("conci", 256, 6, 3, 0.06, 0.84, 0.16),
        ME: rumore(0.10, 0.012), MB: rumore(0.10, 0.012), CO: rumore(0.24, 0.010), OM: rumore(0.10, 0.0), FI: rumore(0.10), FC: rumore(0.10), ST: rumore(0.08, 0.003), PO: rumore(0.10, 0.008), PL: rumore(0.08, 0.006),
        SO: rumore(0.08, 0.0), SA: rumore(0.08, 0.0), LE: rumore(0.12, 0.010), BU: rumore(0.05, 0.0), FE: rumore(0.05, 0.0), IN: rumore(0.05, 0.003), TT: rumore(0.12, 0.006),
        TE: ("conci", 128, 12, 12, 0.10, 0.62, 0.10), GI: ("conci", 128, 3, 2, 0.05, 0.88, 0.08), "gcx_nicchia": rumore(0.10), "gcx_transenna": rumore(0.08), "gcx_vetro": rumore(0.04, 0.0)})
    img[FR] = scultura.girali(FR, "galatone_cx_fregio.png", forza=0.8)
    img[FA] = scultura.girali(FA, "galatone_cx_fregio_alto.png", forza=0.8)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
