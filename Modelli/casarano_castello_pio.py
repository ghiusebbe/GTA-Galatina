"""
Castello Pio di Casarano, la villa neogotica in forma di castello su Corso Venti Settembre: la facciata merlata con le bifore, la loggia e la torre con la
polifora e il balcone traforato, la scalinata a due rampe con la statua, i fianchi con le verande, le torri di dietro coi portici carrabili e il retro coi balconi.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/casarano_castello_pio.blend --python Modelli/casarano_castello_pio.py [-- bozza]
    blender -b Modelli/casarano_castello_pio.blend --python Tools/blender_landmark.py -- esporta

Misure: tre foto della facciata e due del retro con le macchine ricostruite, le foto aeree 2011-2023, la carta regionale (Tools/sorgenti/casarano_castello_pio/).
Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri; x lungo la facciata (0 = mezzo della loggia, positivo a destra di chi guarda, cioè a ovest), d verso la strada (0 = filo del muro), z dal
piazzale davanti al primo gradino. Il luogo segue il pendio vero ("terrenoVero"): il punto del luogo sta ZR metri sotto il piazzale, dietro si scende di due metri.
"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import melpignano_palazzo_marchesale as mpm  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import LAT, nebbia, prisma_lato  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, lathe, tube  # noqa: E402
from lecce_santirene import foglia_acanto  # noqa: E402
from melpignano_palazzo_marchesale import alzato, conci, coppi  # noqa: E402
from nardo_teatro import lontana, lontano_tornito, rett  # noqa: E402
from scultura import corsa, lastra, posa, sagoma, scolpisci, solido, viso, volto  # noqa: E402
from soleto_assunta import faccia  # noqa: E402

ID = "casarano_castello_pio"
N, FILE = "ccp_", "casarano_cp_"
MU, MT, MB, MS, CS, CO, AR, BA, OC, PE, BC, PV, BU, LE, TE, FE, PR, GR, PL, PF, ST, NE, VS, VD, CT, TT, CX, VO, VT, PG, RO, BL = (N + n for n in (
    "muro", "torre", "bugnato", "parapetto", "fasce", "cornici", "archetti", "balaustre", "ocra", "pesca", "bianco", "persiane", "buio", "legno", "tende", "ferro", "pietrame", "gradini",
    "piazzale", "piazzale_fasce", "statua", "nero", "vasi", "foglie", "coccio", "terrazza", "coppi", "volte", "vetri", "pergola", "rosso", "blu"))
kit.COLORS.update({
    MU: (0.725, 0.622, 0.492), MT: (0.630, 0.562, 0.488), MB: (0.670, 0.582, 0.472), MS: (0.500, 0.445, 0.385), CS: (0.440, 0.375, 0.315), CO: (0.830, 0.768, 0.655), AR: (0.735, 0.615, 0.455), BA: (0.830, 0.768, 0.655), OC: (0.860, 0.620, 0.270), PE: (0.850, 0.680, 0.530), BC: (0.880, 0.860, 0.815), PV: (0.085, 0.165, 0.135),
    BU: (0.050, 0.048, 0.050), LE: (0.200, 0.095, 0.070), TE: (0.840, 0.830, 0.820), FE: (0.090, 0.100, 0.100), PR: (0.620, 0.550, 0.475), GR: (0.700, 0.670, 0.630), PL: (0.735, 0.645, 0.535), PF: (0.470, 0.330, 0.255), ST: (0.870, 0.880, 0.880), NE: (0.150, 0.150, 0.165),
    VS: (0.900, 0.885, 0.840), VD: (0.265, 0.370, 0.140), CT: (0.690, 0.370, 0.235), TT: (0.830, 0.815, 0.780), CX: (0.690, 0.400, 0.270), VO: (0.700, 0.590, 0.440), VT: (0.300, 0.340, 0.350), PG: (0.070, 0.190, 0.170), RO: (0.720, 0.150, 0.140), BL: (0.110, 0.190, 0.480)})
kit.TILE.update({MU: 3.3, MT: 3.3, MB: 3.2, MS: 2.8, CS: 1.6, CO: 1.8, AR: 1.8, BA: 1.8, OC: 3.0, PE: 3.0, BC: 3.0, PV: 1.0, BU: 1.0, LE: 1.0, TE: 1.0, FE: 1.0, PR: 2.4, GR: 2.2, PL: 4.2, PF: 1.0, ST: 1.0, NE: 1.0, VS: 1.0, VD: 1.0, CT: 1.0, TT: 3.4, CX: 2.0, VO: 2.6, VT: 1.0, PG: 1.0, RO: 1.0, BL: 1.0})

YF = -3.0                                                  # filo della facciata: il punto del luogo sta tre metri dentro
ZR = 0.84                                                  # quota del piazzale rispetto al terreno nel punto del luogo
ZF = -4.10                                                 # piede delle fondazioni: dietro il terreno è due metri e mezzo più giù
XF, XC, XT = 12.70, 10.40, 18.30                           # mezze larghezze: corpo davanti e ali, corpo di mezzo, filo esterno delle torri
DB, DT, DW, DI, DR = -6.70, -17.20, -24.40, -23.70, -22.00                 # retro del corpo davanti, fronte e retro delle ali (fuori, dentro), fondo del rientro
DF, DU, DP = -18.30, -23.40, -29.85                        # fronte e retro delle torri, testata dei portici
ZT, ZD, ZM, ZB = 2.41, 3.40, 9.30, 6.60                    # toro (pavimenti), marcapiano, cima dei muri lisci: corpi alti, torri di dietro
XP, WP = 15.50, 1.75                                       # mezzo e mezza luce dei passaggi sotto torri e portici
CP = -27.00                                                # mezzo degli archi laterali dei portici


# ---- terreno ---------------------------------------------------------------------------------------------------------------------------------
_T = json.load(open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8"))


def suolo(x, d):
    """quota del terreno del gioco in un punto della pianta (stessi triangoli di Rilievo.cs), in metri dal piazzale."""
    a = math.radians(_T["verso"])
    f, r = (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a))
    e, n = x * r[0] + (d - YF) * f[0], x * r[1] + (d - YF) * f[1]
    gx, gz = _T["punto"][0] + e / _T["passo"], _T["punto"][1] + n / _T["passo"]
    i, j = int(gx), int(gz)
    u, v, q = gx - i, gz - j, _T["quote"]
    a, b, c, e = q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return (a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v) - ZR


def pavimento(mat, x0, x1, d0, d1, passo=1.0, alto=0.10, sotto=0.35):
    """lastricato che segue il pendio."""
    n, m = max(1, round((x1 - x0) / passo)), max(1, round((d1 - d0) / passo))
    pt = [(x0 + (x1 - x0) * i / n, d0 + (d1 - d0) * j / m) for j in range(m + 1) for i in range(n + 1)]
    v = [kit.P(x, suolo(x, d) + alto, d) for x, d in pt]
    f = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)]
    bordo = [i for i in range(n + 1)] + [j * (n + 1) + n for j in range(1, m + 1)] + [m * (n + 1) + i for i in range(n - 1, -1, -1)] + [j * (n + 1) for j in range(m - 1, 0, -1)]
    o, k = len(v), len(bordo)
    v += [kit.P(pt[b][0], suolo(*pt[b]) - sotto, pt[b][1]) for b in bordo]
    f += [[bordo[i], o + i, o + (i + 1) % k, bordo[(i + 1) % k]] for i in range(k)] + [[o + i for i in range(k)]]
    kit.add(mat, v, f)


# ---- contorni --------------------------------------------------------------------------------------------------------------------------------
def arco_acuto(c, w, zi, zc, n=7):
    """linea dell'arco acuto, da destra a sinistra (senso antiorario): mezza luce, imposta, colmo."""
    h = zc - zi
    r = (w * w + h * h) / (2 * w)
    a = math.asin(min(1.0, h / r)) if h <= r else math.pi - math.asin(h / r)
    dx = [(w - r + r * math.cos(a * k / n), zi + r * math.sin(a * k / n)) for k in range(n + 1)]
    return [(c + x, z) for x, z in dx] + [(c - x, z) for x, z in dx[-2::-1]]


def acuto(c, w, z0, zi, zc, n=7):
    return [(c - w, z0), (c + w, z0)] + arco_acuto(c, w, zi, zc, n)


def tondo(c, w, z0, zi, n=10):
    """vano a tutto sesto."""
    return [(c - w, z0), (c + w, z0)] + [(c + w * math.cos(math.pi * k / n), zi + w * math.sin(math.pi * k / n)) for k in range(n + 1)]


def ribassato(c, w, zi, zc, n=12):
    h = zc - zi
    r = (w * w + h * h) / (2 * h)
    a = math.asin(w / r)
    return [(c + r * math.sin(a - 2 * a * k / n), zc - r + r * math.cos(a - 2 * a * k / n)) for k in range(n + 1)]


def cerchio(c, z, r, n=12):
    return [(c + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def quadrifoglio(c, z, a, r, n=5):
    """quattro lobi messi a croce di sant'Andrea."""
    out = []
    for q in range(4):
        t = math.pi / 4 + q * math.pi / 2
        e = a / math.sqrt(2)
        s = math.acos(((e + math.sqrt(r * r - e * e)) / math.sqrt(2) - a) / r)      # dove il lobo incontra i vicini
        out += [(c + a * math.cos(t) + r * math.cos(t + s * (2 * k / (n + 1) - 1)), z + a * math.sin(t) + r * math.sin(t + s * (2 * k / (n + 1) - 1))) for k in range(n + 1)]
    return out


def archivolto(mat, linea, h0, h1, sp, dietro=-0.06):
    """fascia sporgente che segue un arco (linea in senso antiorario), da h0 a h1 fuori dal suo filo."""
    sagoma(mat, linea[::-1], [(h0, 0.0), (h0, sp), (h1, sp), (h1, 0.0)], 0.0, dietro)


def blocco(mat, pts, d0, d1):
    """pezzo che si vede solo da lontano: come lontana(), ma chiuso anche dietro."""
    n = len(pts)
    v = [kit.P(x, z, d) for d in (d1, d0) for x, z in pts]
    scultura.lontano(mat, v, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)], 1)


def specchio(pl):
    """la stessa linea di pianta sull'altra metà, sempre da sinistra a destra di chi guarda da fuori."""
    return [(-x, d) for x, d in pl[::-1]]


def lato(p, q, s):
    """faccia p -> q della metà destra, o la sua gemella a sinistra."""
    return faccia(p, q) if s > 0 else faccia((-q[0], q[1]), (-p[0], p[1]))


# ---- sculture --------------------------------------------------------------------------------------------------------------------------------
def catalogo():
    D = {"foglia": foglia_acanto()}
    # figura in piedi in giacca, le mani raccolte davanti
    f = [("b", (0.0, 0.03, 0.02), (0.235, 0.030, 0.200)), ("u", (0.0, 1.33, -0.01), (0.215, 0.075, 0.100)), ("c", (0.0, 1.32, 0.0), (0.0, 1.45, 0.025), 0.062, 0.056)]
    f += [("u", (0.0, z, d), (w, h, g)) for z, h, w, g, d in ((1.18, 0.20, 0.205, 0.130, 0.0), (0.98, 0.20, 0.190, 0.130, 0.005), (0.82, 0.14, 0.195, 0.140, 0.005))] + [("t", (0.0, 0.69, 0.005), (0.0, 1.02, 0.0), 0.222, 0.165)]
    for l in LAT:
        f += [("c", (l * 0.102, 0.10, 0.0), (l * 0.096, 0.80, 0.0), 0.073, 0.098), ("u", (l * 0.112, 0.085, 0.075), (0.054, 0.040, 0.120)),
              ("c", (l * 0.205, 1.30, -0.005), (l * 0.270, 1.05, 0.015), 0.074, 0.064), ("c", (l * 0.270, 1.05, 0.015), (l * 0.075, 0.86, 0.200), 0.064, 0.046), ("u", (l * 0.030, 0.835, 0.222), (0.048, 0.048, 0.036)),
              ("c", (l * 0.075, 1.375, 0.060), (l * 0.012, 1.13, 0.140), 0.024, 0.014)]
    f += [("u", (0.0, 1.375, 0.065), (0.034, 0.028, 0.026)), ("u", (0.0, 1.615, 0.0), (0.106, 0.092, 0.112))]
    D["figura"] = scolpisci("ccp_figura", f + viso(0.0, 1.565, 0.030, 0.115, 0.03, 0), 0.0105, 3200, 1)
    q = [("u", (0.10 * math.cos(2.4 * k) * math.sqrt(k / 9), 0.02 * (k % 3), 0.10 * math.sin(2.4 * k) * math.sqrt(k / 9)), (0.05, 0.04, 0.05)) for k in range(10)]
    D["cespo"] = scolpisci("ccp_cespo", q, 0.0140, 260, 1)
    return D


# ---- coronamento: mensole, archetti pensili, dentelli, parapetto e merli ------------------------------------------------------------------------
def merlo(c, z0, z1, w=0.36, coda=0.0, d0=-0.10, d1=0.28, feritoia=True):
    p = [(c - w, z0 - 0.02), (c + w, z0 - 0.02), (c + w, z1), (c, z1 - coda), (c - w, z1)] if coda else rett(c - w, c + w, z0 - 0.02, z1)
    solido(MS, p, [(rett(c - 0.045, c + 0.045, z0 + 0.02, z0 + 0.34), None)] if feritoia else [], d0, d1)
    blocco(MS, [(c - w, z0), (c + w, z0)] + p[2:], d0, d1)


def merli(h, z0, z1, da, a, passo=1.30, coda=0.0, w=0.36, capi=(1, 1), d1=0.28):
    """merli lungo una faccia larga 2h fra le ascisse da e a (fuori tutto): capi = 1 c'è il merlo d'angolo intero, 0 lo mette la faccia vicina, 2 non è un angolo."""
    n = max(1, round((a - da - 2 * w) / passo))
    for i in range(n + 1):
        c = da + w + (a - da - 2 * w) * i / n
        capo = capi[0] if i == 0 else capi[1] if i == n else 2
        if capo == 0:                                      # gomito del merlo d'angolo: lo spessore del vicino c'è già
            s = 1 if i == 0 else -1
            e = c - s * w + s * 0.38
            box(MS, *sorted((e, c + s * w)), z0 - 0.02, z1, -0.10, d1)
            blocco(MS, rett(*sorted((e, c + s * w)), z0, z1), -0.10, d1)
        else:
            merlo(c, z0, z1, w, coda, d1=d1)


def archetti(h, z, passo=0.65, da=0.0, a=0.0, mat=None, sp=0.25, vuoto=None, q=1.0):
    """fila di archetti pensili sulle mensole a gradini: z = piede delle mensole, da/a = quanto il pannello si allunga oltre gli spigoli."""
    n = max(1, round(2 * h / passo))
    p = 2 * h / n
    w = p * 0.355
    x0, x1 = -h - da, h + a
    tratti = [(0, n)]
    if vuoto:                                              # dove passa il balcone la fila si interrompe
        i0, i1 = round((vuoto[0] + h) / p), round((vuoto[1] + h) / p)
        tratti = [(0, i0), (i1, n)]
    for i0, i1 in tratti:
        b0, b1 = (x0 if i0 == 0 else -h + p * i0 - 0.09), (x1 if i1 == n else -h + p * i1 + 0.09)
        giro = [(b0, z + 0.52 * q)]
        for i in range(i0, i1):
            c = -h + p * (i + 0.5)
            giro += [(c - w, z + 0.52 * q), (c - w, z + 0.60 * q)] + [(c - w * math.cos(math.pi * k / 6), z + 0.60 * q + 0.195 * q * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(c + w, z + 0.60 * q), (c + w, z + 0.52 * q)]
        solido(mat or AR, giro + [(b1, z + 0.52 * q), (b1, z + 0.96 * q), (b0, z + 0.96 * q)], [], -0.04, sp)
        for i in range(i0, i1 + 1):
            c = -h + p * i
            for k in range(4):
                a0, a1 = (c - 0.095, c + 0.095)
                if i == 0:
                    a0 = max(a0, -h) if da <= 0 else c - (0.08 + 0.055 * k)
                if i == n:
                    a1 = min(a1, h) if a <= 0 else c + (0.08 + 0.055 * k)
                if a1 - a0 > 0.02:
                    box(mat or AR, a0, a1, z + 0.13 * q * k, z + 0.13 * q * (k + 1), -0.04, sp * (0.30 + 0.235 * k))


def dentelli(h, z, da=0.0, a=0.0, passo=0.13, d=0.25, alti=0.16):
    n = round((2 * h + da + a) / passo)
    p = (2 * h + da + a) / n
    for i in range(n):
        c = -h - da + p * (i + 0.5)
        prisma_lato(MS, c - p * 0.30, c + p * 0.30, [(d - 0.02, z), (d + 0.045, z + 0.015), (d + 0.075, z + alti), (d - 0.02, z + alti)])


def corona(chain, z=8.35, passo=0.65, zp=10.30, zm=10.97, coda=0.0, w=0.36, gira=None, mat=None, passo_m=1.30, vuoto=None, vuoto_m=None, k=1.0):
    """tutto il coronamento lungo una linea di pianta (da sinistra a destra di chi guarda da fuori); chiusa se finisce dove comincia."""
    b0 = z + 0.96 * k                                      # sopra gli archetti
    chiusa = math.dist(chain[0], chain[-1]) < 1e-6
    m = len(chain) - 1
    def piega(i):                                          # 1 = spigolo in fuori, -1 = angolo in dentro, 0 = capo libero
        if not chiusa and i in (0, m):
            return 0
        a, b, c = chain[(i - 1) % m], chain[i % m], chain[(i + 1) % m]
        return -1 if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0 else 1
    for i in range(m):
        a, b = piega(i), piega(i + 1)
        with faccia(chain[i], chain[i + 1]) as h:
            v = vuoto if vuoto and i == vuoto[0] else None
            if h > 0.5:
                archetti(h, z, passo, 0.0 if a >= 0 else -0.25, 0.25 if b > 0 else 0.0, mat, vuoto=v and v[1:], q=k)
            for s in ([(-h, h)] if not v else [(-h, v[1]), (v[2], h)]):
                with_da, with_a = (0.25 if a > 0 else -0.25 if a < 0 else 0.0) if s[0] == -h else 0.0, (0.25 if b > 0 else -0.25 if b < 0 else 0.0) if s[1] == h else 0.0
                c, e = (s[0] + s[1]) / 2, (s[1] - s[0]) / 2
                prima = volto(c, 0.0, 0.0)
                if e > 0.3:
                    dentelli(e, b0 + 0.04, with_da, with_a)
                kit.frame[:] = prima
            e0, e1 = -h - (0.28 if a > 0 else -0.28 if a < 0 else 0.0), h + (0.28 if b > 0 else -0.28 if b < 0 else 0.0)
            capi = (1 if a > 0 else 2, 0 if b > 0 else 2)
            for x0, x1 in [(e0, vuoto_m[1]), (vuoto_m[2], e1)] if vuoto_m and i == vuoto_m[0] else [(e0, e1)]:
                blocco(MS, rett(x0, x1, b0 - 0.01, zp), -0.10, 0.29)
            if vuoto_m and i == vuoto_m[0]:
                merli(h, zp, zm, e0, vuoto_m[1], passo_m, coda, w, (capi[0], 2))
                merli(h, zp, zm, vuoto_m[2], e1, passo_m, coda, w, (2, capi[1]))
            elif e1 - e0 > 1.0:
                merli(h, zp, zm, e0, e1, passo_m, coda, w, capi)
    pl = list(chain)
    if chiusa:                                             # si comincia a metà di una faccia: gli spigoli restano tutti a quartabuono
        c = ((pl[0][0] + pl[1][0]) / 2, (pl[0][1] + pl[1][1]) / 2)
        pl = [c] + pl[1:-1] + [pl[0], c]
    for tr in ([pl] if not vuoto_m else spezza(pl, vuoto_m)):
        corsa(MS, tr, [(0.25, b0 - 0.01), (0.27, b0 + 0.05), (0.27, b0 + 0.06), (0.28, b0 + 0.20), (0.355, b0 + 0.21), (0.365, b0 + 0.25), (0.28, b0 + 0.30), (0.28, zp - 0.05), (0.31, zp - 0.05), (0.31, zp)], -0.10)


def spezza(pl, v):
    """toglie dalla faccia v[0] il tratto fra le ascisse v[1] e v[2] (misurate dal suo mezzo)."""
    i = v[0]
    p, q = pl[i], pl[i + 1]
    ln, m = math.dist(p, q), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    e = ((q[0] - p[0]) / ln, (q[1] - p[1]) / ln)
    a, b = ((m[0] + e[0] * t, m[1] + e[1] * t) for t in v[1:])
    return [pl[:i + 1] + [a], [b] + pl[i + 1:]]


# ---- fasce ------------------------------------------------------------------------------------------------------------------------------------
TORO = [(0.03, ZT - 0.12), (0.09, ZT - 0.10), (0.145, ZT - 0.03), (0.155, ZT + 0.03), (0.13, ZT + 0.10), (0.07, ZT + 0.14), (0.0, ZT + 0.15)]
MARCA = [(0.03, ZD), (0.05, ZD + 0.07), (0.11, ZD + 0.12), (0.14, ZD + 0.14), (0.14, ZD + 0.20), (0.0, ZD + 0.25)]
ALTA = [(0.03, 5.67), (0.05, 5.76), (0.11, 5.82), (0.13, 5.84), (0.13, 5.92), (0.0, 5.97)]


def fascia(prof, tratti, due=True):
    for t in tratti:
        for pl in ([t, specchio(t)] if due else [t]):
            corsa(CS, pl, prof, -0.12)


# ---- finestre ---------------------------------------------------------------------------------------------------------------------------------
def persiana(x0, x1, z0, z1, d, passo=0.095):
    """anta chiusa a stecche vere."""
    box(BU, x0, x1, z0, z1, d - 0.05, d - 0.03)
    for a, b in ((x0, x0 + 0.045), (x1 - 0.045, x1)):
        box(PV, a, b, z0, z1, d - 0.03, d + 0.02)
    for z in (z0, (z0 + z1) / 2 - 0.12, z1 - 0.07):
        box(PV, x0 + 0.04, x1 - 0.04, z, z + 0.07, d - 0.03, d + 0.018)
    n = int((z1 - z0 - 0.1) / passo)
    for k in range(n):
        z = z0 + 0.07 + (z1 - z0 - 0.14) * k / n
        prisma_lato(PV, x0 + 0.04, x1 - 0.04, [(d + 0.012, z), (d + 0.012, z + 0.016), (d - 0.028, z + passo * 0.95), (d - 0.028, z + passo * 0.95 - 0.016)])
    lontana(PV, rett(x0, x1, z0, z1), d - 0.05, d + 0.02, False)


def capitello(D, x, d, z0, z1, r, n=6):
    """capitellino a foglie col collarino e la tavoletta."""
    h = z1 - z0
    lathe(CO, x, d, z0, [(0.0, r * 1.02), (0.02, r * 1.25), (0.045, r * 1.02), (h * 0.40, r * 1.12), (h * 0.80, r * 1.75)], seg=10)
    box(CO, x - r * 2.05, x + r * 2.05, z1 - h * 0.20, z1, d - r * 2.05, d + r * 2.05)
    for i in range(n):
        prima = volto(x, d, 2 * math.pi * i / n)
        posa(CO, D["foglia"], 0.0, z0 + 0.04, r * 0.98, r * 1.25, 1, kz=h * 0.80)
        kit.frame[:] = prima


def colonnina(D, x, d, z0, z1, r, hc=0.20):
    lathe(CO, x, d, z0, [(0.0, r * 1.75), (0.05, r * 1.75), (0.06, r * 1.35), (0.09, r * 1.50), (0.12, r * 1.05), (z1 - z0 - hc, r * 0.92)], seg=12)
    capitello(D, x, d, z1 - hc, z1, r * 0.95)
    lontano_tornito(CO, x, d, [(z0, r * 1.3), (z1 - hc, r), (z1, r * 1.9)], 5)


def bifora_vano(c=0.0):
    return acuto(c, 0.83, 3.66, 5.90, 7.10)


def bifora(D, c=0.0, giro=True):
    """bifora con la colonnina, il tondo cieco, la ghiera chiara e la cornice scura che si allaccia alla fascia alta."""
    alti = []
    for s in (-1, 1):
        k = c + s * 0.425
        alti += [(k - 0.325, 5.90)] + [(k - 0.325 * math.cos(math.pi * i / 10), 5.93 + 0.325 * math.sin(math.pi * i / 10)) for i in range(11)] + [(k + 0.325, 5.90)]
    solido(CO, [(c - 0.84, 5.90)] + alti + [(c + 0.84, 5.90)] + arco_acuto(c, 0.84, 5.92, 7.11), [(cerchio(c, 6.70, 0.205, 14), -0.19)], -0.36, -0.10)
    sagoma(CO, [(c - 0.205 * math.cos(2 * math.pi * k / 16), 6.70 + 0.205 * math.sin(2 * math.pi * k / 16)) for k in range(17)], [(0.0, 0.0), (0.0, 0.035), (0.045, 0.035), (0.045, 0.0)], -0.10, -0.02)
    for s in (-1, 1):                                      # cordoncino attorno ai due archetti
        k = c + s * 0.425
        sagoma(CO, [(k - 0.325 * math.cos(math.pi * i / 10), 5.93 + 0.325 * math.sin(math.pi * i / 10)) for i in range(11)], [(0.0, 0.0), (0.0, 0.030), (0.05, 0.030), (0.05, 0.0)], -0.10, -0.02)
        box(CO, *sorted((c + s * 0.75, c + s * 0.84)), 3.60, 5.91, -0.36, -0.06)
        persiana(*sorted((c + s * 0.06, c + s * 0.75)), 3.66, 6.27, -0.31)
    box(CO, c - 0.86, c + 0.86, 3.58, 3.68, -0.40, 0.04)
    colonnina(D, c, -0.20, 3.67, 5.91, 0.072)
    a = arco_acuto(c, 0.83, 5.90, 7.10)
    archivolto(CO, a, 0.0, 0.225, 0.035)
    archivolto(CO, a, 0.03, 0.075, 0.060)
    archivolto(CS, a, 0.225, 0.330, 0.105)
    if giro:                                               # i due risvolti della cornice scura
        for s in (-1, 1):
            box(CS, *sorted((c + s * 1.055, c + s * 1.32)), 5.80, 5.93, -0.06, 0.105)


def finestra_acuta(c, z0=7.10, zi=7.62, zc=8.00, w=0.24):
    """finestrina acuta: solo quello che sta dentro il vano."""
    box(BU, c - w, c + w, z0, zc, -0.32, -0.27)
    box(VT, c - w, c + w, z0, zc, -0.28, -0.25)
    for x in (c - w + 0.02, c, c + w - 0.02):
        box(PV, x - 0.02, x + 0.02, z0, zc, -0.26, -0.225)
    box(PV, c - w, c + w, zi - 0.03, zi + 0.02, -0.26, -0.225)
    box(CS, c - w - 0.06, c + w + 0.06, z0 - 0.07, z0, -0.2, 0.035)


def finestra_ante(c, z0, z1=5.35, w=0.60, zi=5.62, zc=6.62, wg=0.78):
    """finestra (o porta del balcone) con le persiane aperte sul muro e, sopra, l'arco acuto cieco con la sua ghiera."""
    box(BU, c - w, c + w, z0, z1, -0.34, -0.30)
    for x0, x1 in ((c - w, c - 0.02), (c + 0.02, c + w)):
        box(VT, x0 + 0.06, x1 - 0.06, z0 + 0.10, z1 - 0.08, -0.31, -0.275)
        for a, b in ((x0, x0 + 0.07), (x1 - 0.07, x1)):
            box(BC, a, b, z0, z1, -0.31, -0.25)
        for z in (z0, z0 + (z1 - z0) * 0.62, z1 - 0.08):
            box(BC, x0, x1, z, z + 0.08, -0.31, -0.25)
    for s in (-1, 1):                                      # ante aperte, un po' di sbieco
        a, b = c + s * (w + 0.02), c + s * (w + 0.60)
        x0, x1 = min(a, b), max(a, b)
        prima = volto(a, 0.05, 0.0)
        persiana(x0 - a, x1 - a, z0 + 0.02, z1, 0.05)
        kit.frame[:] = prima
    archivolto(CO, arco_acuto(c, wg, zi, zc), -0.02, 0.20, 0.07)
    archivolto(CO, arco_acuto(c, wg, zi, zc), 0.20, 0.26, 0.11)
    for s in (-1, 1):
        box(CO, *sorted((c + s * (wg - 0.02), c + s * (wg + 0.30))), zi - 0.14, zi + 0.02, -0.04, 0.13)


TB = (5.08, 0.50, 5.16, 5.80, 0.60)                         # finestre delle torri: cima, mezza luce, ghiera (imposta, colmo, mezza luce)


def ante_vani(c, z0, z1=5.35, w=0.60, zi=5.62, zc=6.62, wg=0.78):
    return [(rett(c - w, c + w, z0, z1), -0.33), (acuto(c, wg - 0.03, zi, zi + 0.01, zc - 0.03), -0.10)]


# ---- facciata ----------------------------------------------------------------------------------------------------------------------------------
BIF = (-9.60, -5.15, 5.15, 9.60)
WL = 2.30                                                  # riquadro della loggia


def facciata(D):
    solido(MU, [(-XF, ZT), (-WL, ZT), (-WL, 7.85), (WL, 7.85), (WL, ZT), (XF, ZT), (XF, ZM), (-XF, ZM)], [(bifora_vano(c), None) for c in BIF], -0.50, 0.0)
    cieche = [rett(s * 8.95 - 0.70, s * 8.95 + 0.70, 0.02, 1.42) for s in LAT]
    solido(MB, rett(-XF, XF, ZF, ZT + 0.02), [(c, -0.07) for c in cieche], -0.50, 0.0)
    for c in cieche:                                       # finestre murate del basamento, con la piattabanda a ventaglio
        box(CO, c[0][0] + 0.02, c[1][0] - 0.02, 0.04, 1.40, -0.075, -0.062)
        m = (c[0][0] + c[1][0]) / 2
        for k in range(7):
            t0, t1 = (k - 3.5) / 3.5, (k - 2.5) / 3.5
            prisma(MU, [(m + t0 * 0.70 + 0.012, 1.42), (m + t1 * 0.70 - 0.012, 1.42), (m + t1 * 0.93 - 0.012, 1.86), (m + t0 * 0.93 + 0.012, 1.86)], -0.03, 0.022)
    for c in BIF:
        bifora(D, c)
    # borchie di pietra fra le finestre
    for x in (-10.95, -8.2, -6.55, -3.75, 3.75, 6.55, 8.2, 10.95):
        box(CO, x - 0.11, x + 0.11, 5.10, 5.32, -0.03, 0.018)
        lathe(CO, x, 0.0, 5.21, [(-0.05, 0.03), (0.0, 0.055), (0.05, 0.03)], seg=6)
    for s in LAT:                                          # aste e bandiere
        x = s * 2.95
        tube(FE, (x, 4.75, 0.02), (x, 5.65, 0.75), 0.014, seg=5)
        colori = (BL, BL, BL) if s < 0 else (VD, BC, RO)
        for k, m in enumerate(colori):                     # la stoffa ricade lungo l'asta
            a, b = 0.70 - 0.14 * k, 0.56 - 0.14 * k
            z = lambda e: 4.75 + 0.90 * (e - 0.02) / 0.73
            v = [(x, z(a), a), (x, z(b), b), (x + 0.05, z(b) - 0.95, b + 0.02), (x - 0.03, z(a) - 0.95, a - 0.03)]
            kit.add(m, [kit.P(p[0] + e, p[1], p[2]) for e in (-0.006, 0.006) for p in v], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])


def loggia(D):
    P0 = -0.36
    solido(BC, [(-WL, 6.0), (-1.90, 6.0), (-1.90, 6.80)] + ribassato(0.0, 1.90, 6.80, 7.42, 14)[::-1] + [(1.90, 6.0), (WL, 6.0), (WL, 7.85), (-WL, 7.85)], [], P0, -0.03)
    linea = [(-1.90, 6.0)] + ribassato(0.0, 1.90, 6.80, 7.42, 14)[::-1] + [(1.90, 6.0)]
    sagoma(CO, linea, [(0.0, 0.0), (0.0, 0.05), (0.24, 0.05), (0.24, 0.0)], 0.0, -0.05)
    sagoma(CO, linea, [(0.03, 0.0), (0.03, 0.085), (0.08, 0.085), (0.08, 0.0)], 0.0, -0.05)
    arco = ribassato(0.0, 2.16, 6.86, 7.66, 26)[::-1]
    for x, z in arco:                                      # orlo di perle
        box(CO, x - 0.035, x + 0.035, z - 0.035, z + 0.035, -0.04, 0.07)
    for x0, x1, z0, z1 in ((-WL - 0.09, WL + 0.09, 7.82, 7.95), (-WL - 0.09, -WL + 0.01, 6.0, 7.83), (WL - 0.01, WL + 0.09, 6.0, 7.83)):
        box(CO, x0, x1, z0, z1, -0.05, 0.06)
    for s in LAT:
        box(CO, *sorted((s * 1.93, s * WL)), 2.45, 6.02, P0, -0.12)
        colonnina(D, s * 2.10, 0.0, 2.50, 6.0, 0.145, 0.42)
        box(CO, *sorted((s * 1.86, s * (WL + 0.09))), 5.96, 6.06, -0.30, 0.27)
    # dentro: pareti ocra, rosa pesca in basso, la porta acuta in fondo
    x, f, zc, z0 = 2.32, -2.95, 7.55, 2.50
    solido(OC, [(-x, z0), (-0.74, z0), (-0.74, 5.75)] + arco_acuto(0.0, 0.74, 5.75, 6.98)[::-1] + [(0.74, z0), (x, z0), (x, zc), (-x, zc)], [], f - 0.30, f)
    for s in LAT:
        box(OC, *sorted((s * x, s * (x + 0.10))), z0, zc, f, P0)
        box(PE, *sorted((s * (x - 0.015), s * (x + 0.05))), z0, 5.88, f, P0)
        box(CO, *sorted((s * (x - 0.03), s * (x + 0.05))), 5.88, 5.94, f, P0)
        box(PE, *sorted((s * 0.90, s * x)), z0, 5.88, f - 0.05, f + 0.015)
        box(CO, *sorted((s * 1.36, s * x)), 5.88, 5.94, f - 0.05, f + 0.03)
        colonnina(D, s * 1.20, f + 0.09, z0, 5.88, 0.062, 0.32)
        box(CO, *sorted((s * 0.728, s * 0.93)), z0, 5.80, f - 0.28, f + 0.05)
        # lanterne
        a = s * 1.86
        tube(FE, (a, 5.42, f + 0.02), (a, 5.48, f + 0.20), 0.014, seg=5)
        lathe(FE, a, f + 0.20, 5.02, [(0.0, 0.015), (0.03, 0.05), (0.05, 0.065)], seg=6)
        lathe(TE, a, f + 0.20, 5.07, [(0.0, 0.060), (0.24, 0.085)], seg=6)
        lathe(FE, a, f + 0.20, 5.31, [(0.0, 0.105), (0.03, 0.10), (0.12, 0.03), (0.18, 0.012)], seg=6)
    g = arco_acuto(0.0, 0.74, 5.80, 6.98)
    for h0, h1, sp in ((0.0, 0.17, 0.06), (0.36, 0.56, 0.09), (0.40, 0.46, 0.13)):
        prima = volto(0.0, f, 0.0)
        archivolto(CO, g, h0, h1, sp)
        kit.frame[:] = prima
    box(OC, -x - 0.1, x + 0.1, zc, zc + 0.12, f - 0.1, P0)
    box(GR, -x - 0.05, x + 0.05, 2.30, z0, f - 0.4, 0.02)
    for k in range(-5, 6):                                 # una fila di quadrotte ogni due sul pavimento
        box(CT, k * 0.42 - 0.012, k * 0.42 + 0.012, z0 - 0.02, z0 + 0.003, f, P0)
    # porta: architrave, lunetta scura, due ante coi vetri e le tende
    box(CO, -0.80, 0.80, 5.78, 5.96, f - 0.30, f + 0.02)
    prisma(LE, acuto(0.0, 0.74, 5.96, 5.97, 6.98), f - 0.24, f - 0.18)
    box(BU, -0.75, 0.75, z0, 5.8, f - 0.30, f - 0.26)
    for s in LAT:
        a, b = sorted((s * 0.01, s * 0.74))
        for x0, x1 in ((a, a + 0.11), (b - 0.11, b)):
            box(LE, x0, x1, z0, 5.78, f - 0.26, f - 0.17)
        for zz, zh in ((z0, 0.42), (5.55, 0.23)):
            box(LE, a, b, zz, zz + zh, f - 0.26, f - 0.18)
        box(TE, a + 0.10, b - 0.10, z0 + 0.40, 5.56, f - 0.25, f - 0.215)
        for k in range(5):
            prisma_lato(TE, a + 0.11 + 0.10 * k, a + 0.16 + 0.10 * k, [(f - 0.22, z0 + 0.42), (f - 0.200, z0 + 0.42), (f - 0.200, 5.55), (f - 0.22, 5.55)])
    lontana(LE, acuto(0.0, 0.76, z0, 5.80, 6.98), f - 0.26, f - 0.18)
    for s in LAT:
        lontana(TE, rett(*sorted((s * 0.12, s * 0.63)), z0 + 0.42, 5.55), f - 0.19, f - 0.17)
    tube(FE, (0.10, 3.55, f - 0.15), (0.10, 3.72, f - 0.15), 0.014, seg=5)


def trilobo(c):
    """luce della polifora: arco acuto con due punte che la stringono."""
    m = [(0.45, 12.10), (0.462, 12.22), (0.445, 12.34), (0.395, 12.43), (0.315, 12.475), (0.345, 12.56), (0.335, 12.65), (0.285, 12.75), (0.195, 12.84), (0.10, 12.90), (0.0, 12.95)]
    return m, [(c + x, z) for x, z in m] + [(c - x, z) for x, z in m[-2::-1]]


def torre(D):
    """la torre sulla loggia: polifora di quattro archi, dentro ocra, e il balcone traforato."""
    W, d0, d1, zf = 3.27, -3.60, 0.20, 10.0
    chain = [(-W, d0), (-W, d1), (W, d1), (W, d0), (-W, d0)]
    cc = [-1.65, -0.55, 0.55, 1.65]
    with faccia((-W, d1), (W, d1)):
        giro = [(-W, 9.55), (cc[0] - 0.45, 9.55)]
        for c in cc:
            giro += trilobo(c)[1][::-1]
        giro += [(cc[-1] + 0.45, 9.55), (W, 9.55), (W, 14.32), (-W, 14.32)]
        # sotto le imposte è tutto un vano: le colonnine stanno davanti
        solido(MT, giro, [], -0.36, 0.0)
        for c in cc:
            a = arco_acuto(c, 0.47, 12.10, 12.97)
            archivolto(CO, a, 0.0, 0.10, 0.045)
            archivolto(CO, a, 0.10, 0.145, 0.085)
        for x in (-1.10, 0.0, 1.10):
            colonnina(D, x, -0.16, zf, 12.12, 0.078, 0.24)
        for s in LAT:
            box(CO, *sorted((s * 2.06, s * 2.20)), zf, 12.10, -0.34, 0.03)
            box(CO, *sorted((s * 2.02, s * 2.24)), 11.98, 12.12, -0.36, 0.07)
    for p, q in zip(chain, chain[1:]):
        if p[1] == q[1] == d1:
            continue
        with faccia(p, q) as h:
            dietro = p[1] == q[1]
            solido(MT, rett(-h, h, 9.55, 14.32), [(tondo(0.95, 0.52, 10.05, 11.15), None)] if dietro else [], -0.36, 0.0)
    for s in LAT:                                          # fascia all'imposta degli archi
        corsa(CS, [(W, d0), (W, d1), (2.24, d1)][::-1] if s > 0 else [(-W, d0), (-W, d1), (-2.24, d1)], [(0.02, 12.10), (0.06, 12.19), (0.11, 12.23), (0.11, 12.31), (0.0, 12.36)], -0.1)
    corsa(CS, [(W, d0 + 0.4), (W, d0), (-W, d0), (-W, d0 + 0.4)], [(0.02, 12.10), (0.06, 12.19), (0.11, 12.23), (0.11, 12.31), (0.0, 12.36)], -0.1)
    box(MU, -3.30, 3.30, ZM - 0.05, 9.62, -0.45, 0.0)
    # dentro
    x, a, b, zc = W - 0.36, d0 + 0.36, d1 - 0.36, 13.10
    for s in LAT:
        box(OC, *sorted((s * (x - 0.012), s * (x + 0.05))), zf, zc, a, b)
    solido(OC, rett(-x, x, zf, zc), [(tondo(-0.95, 0.52, zf + 0.05, 11.15), None)], a - 0.05, a + 0.012)
    solido(OC, [(-x, zf), (-2.07, zf), (-2.07, 12.98), (2.07, 12.98), (2.07, zf), (x, zf), (x, zc), (-x, zc)], [], b - 0.012, b + 0.03)
    box(OC, -x, x, zc, zc + 0.06, a, b)
    box(TT, -W + 0.1, W - 0.1, zf - 0.15, zf + 0.01, d0 + 0.1, d1 - 0.05)
    lastra(TT, [(-W, d0), (W, d0), (W, d1), (-W, d1)], 14.30, 14.62)
    corona(chain[:], 13.30, 0.65, 15.02, 15.80, 0.075, 0.31, passo_m=1.06, mat=MT)
    # balcone: mensoloni a gradini, archi, dentelli, lastra, parapetto coi quadrifogli
    B, S = 2.62, 0.68
    for i in range(7):
        c = -B + 0.12 + (2 * B - 0.24) * i / 6
        for k in range(8):
            z = 8.18 + 0.135 * k
            box(AR, c - 0.115, c + 0.115, z, z + 0.137, -0.04, 0.10 + 0.52 * ((k + 1) / 8) ** 1.25)
    p = (2 * B - 0.24) / 6
    giro = [(-B, 9.25)]
    for i in range(6):
        c = -B + 0.12 + p * (i + 0.5)
        giro += [(c - 0.31 * math.cos(math.pi * k / 8), 9.25 + 0.30 * math.sin(math.pi * k / 8)) for k in range(9)]
    solido(AR, giro + [(B, 9.25), (B, 9.76), (-B, 9.76)], [], 0.0, 0.62)
    prima = volto(0.0, 0.37, 0.0)
    dentelli(B, 9.74, 0.0, 0.0, 0.125, alti=0.15)
    kit.frame[:] = prima
    for s in LAT:
        with lato((B, 0.62), (B, 0.0), s) as h:
            prima = volto(0.0, -0.25, 0.0)
            dentelli(h, 9.74, 0.0, 0.0, 0.125, alti=0.15)
            kit.frame[:] = prima
    box(MS, -B, B, 9.73, 9.92, 0.0, 0.625)
    blocco(MS, rett(-B - 0.08, B + 0.08, 9.74, 10.02), 0.0, 0.70)
    blocco(MS, rett(-B - 0.05, B + 0.05, 10.68, 10.80), 0.42, 0.68)
    corsa(MS, [(-B, 0.0), (-B, 0.62), (B, 0.62), (B, 0.0)], [(0.06, 9.90), (0.10, 9.93), (0.10, 9.99), (0.05, 10.03)], -0.45)
    passo = (2 * B - 0.24) / 9
    traforo(-B, B, 10.03, 10.70, 0.46, 0.62, [-B + 0.12 + passo * (i + 0.5) for i in range(9)])
    for s in LAT:
        with lato((B, 0.62), (B, 0.0), s) as h:
            traforo(-h + 0.16, h, 10.03, 10.70, -0.16, 0.0, [0.10])
    corsa(MS, [(-B, 0.0), (-B, 0.62), (B, 0.62), (B, 0.0)], [(0.0, 10.68), (0.05, 10.71), (0.06, 10.76), (0.02, 10.80)], -0.20)


def traforo(x0, x1, z0, z1, d0, d1, centri):
    """parapetto di pietra bucato a quadrifogli, coi puntini negli angoli."""
    zc = (z0 + z1) / 2
    solido(CO, rett(x0, x1, z0, z1), [(quadrifoglio(c, zc, 0.105, 0.088), None) for c in centri], d0, d1)
    for c in centri:
        for a in LAT:
            for b in LAT:
                x, z = c + a * 0.235, zc + b * 0.235
                kit.add(BU, [kit.P(x + 0.026 * math.cos(math.pi * k / 3), z + 0.026 * math.sin(math.pi * k / 3), d) for d in (d1 - 0.01, d1 + 0.003) for k in range(6)], [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]] + [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)])


# ---- scalinata ---------------------------------------------------------------------------------------------------------------------------------
def balaustrino(x, d, z0, z1, r=0.062):
    h = z1 - z0
    lathe(BA, x, d, z0, [(0.0, r), (0.06 * h, r), (0.10 * h, r * 0.62), (0.30 * h, r * 1.05), (0.48 * h, r * 0.72), (0.52 * h, r * 0.92), (0.56 * h, r * 0.66), (0.90 * h, r * 0.62), (0.94 * h, r), (h, r)], seg=7)


def ringhiera(x0, x1, z0, z1, d0, d1, n, mat=CO, dado=0.0):
    """tratto dritto di balaustra: zoccolo, balaustrini, cimasa."""
    box(mat, x0, x1, z0, z0 + 0.12, d0, d1)
    box(mat, x0 - 0.02, x1 + 0.02, z1 - 0.14, z1, d0 - 0.04, d1 + 0.04)
    for i in range(n):
        balaustrino(x0 + (x1 - x0) * (i + 0.5) / n, (d0 + d1) / 2, z0 + 0.12, z1 - 0.14)
    blocco(BA, rett(x0, x1, z0 + 0.1, z1 - 0.1), d0 + 0.05, d1 - 0.05)


def vaso(x, d, z, k=1.0, pianta_=1, seme=1):
    lathe(VS, x, d, z, [(0.0, 0.15 * k), (0.03 * k, 0.16 * k), (0.06 * k, 0.13 * k), (0.12 * k, 0.24 * k), (0.22 * k, 0.315 * k), (0.31 * k, 0.32 * k), (0.38 * k, 0.27 * k), (0.41 * k, 0.29 * k), (0.45 * k, 0.29 * k), (0.45 * k, 0.24 * k), (0.40 * k, 0.23 * k)], seg=16)
    lontano_tornito(VS, x, d, [(z, 0.15 * k), (z + 0.25 * k, 0.32 * k), (z + 0.45 * k, 0.28 * k)], 6)
    if pianta_:
        ciuffo(x, d, z + 0.40 * k, 0.42 * pianta_, 0.30 * pianta_, seme)


def ciuffo(x, d, z, r, h, seme, n=44):
    """pianta che ricade: tante foglie strette e piegate."""
    rnd = random.Random(seme)
    for k in range(n):
        a, e, l = 2.4 * k, rnd.uniform(0.15, 1.0), rnd.uniform(0.75, 1.1)
        c, s = math.cos(a), math.sin(a)
        w = 0.030 + 0.012 * rnd.random()
        p0 = (x + 0.05 * c, z, d + 0.05 * s)
        p1 = (x + r * 0.55 * e * l * c, z + h * (1.25 - 0.55 * e) * l, d + r * 0.55 * e * l * s)
        p2 = (x + r * (0.35 + 0.65 * e) * l * c, z + h * (1.0 - 1.15 * e) * l, d + r * (0.35 + 0.65 * e) * l * s)
        nx, nd = -s * w, c * w
        v = [(p0[0] - nx * 0.5, p0[1], p0[2] - nd * 0.5), (p0[0] + nx * 0.5, p0[1], p0[2] + nd * 0.5), (p1[0] + nx, p1[1], p1[2] + nd), (p1[0] - nx, p1[1], p1[2] - nd), p2, (p1[0], p1[1] - 0.014, p1[2])]
        kit.add(VD, [kit.P(*q) for q in v], [[0, 1, 2, 3], [3, 2, 4], [0, 3, 5], [3, 4, 5], [4, 2, 5], [2, 1, 5], [1, 0, 5]])
    lontano_tornito(VD, x, d, [(z, 0.10), (z + h * 0.35, r * 0.85), (z + h * 0.9, r * 0.6), (z + h * 1.2, 0.05)], 5)


HP = 2.50                                                  # pianerottolo alto = soglia della loggia


def scalinata(D):
    # gradoni davanti e platea
    for k, (x, d) in enumerate(((2.55, 8.90), (2.20, 8.48), (2.05, 8.06), (1.66, 7.64))):
        z = 0.15 * (k + 1)
        box(GR, -x, x, z - 0.60 if k == 0 else z - 0.17, z - 0.035, 2.3, d - 0.025)
        box(GR, -x - 0.01, x + 0.01, z - 0.036, z, 2.3, d)
    box(PF, -1.40, 1.40, 0.595, 0.603, 2.45, 7.30)
    box(GR, -1.28, 1.28, 0.60, 0.606, 2.55, 7.18)
    for s in LAT:
        X = lambda a, b: sorted((s * a, s * b))
        # fra i pilastri: muretto di pietrame coi balaustrini sopra
        box(PR, *X(1.66, 3.92), ZF + 2.5, 0.62, 2.3, 7.10)
        box(PR, *X(2.05, 3.70), 0.0 - 0.8, 1.02, 7.00, 7.28)
        ringhiera(*X(2.08, 3.68), 1.00, 1.86, 7.02, 7.26, 8)
        for a, b in ((1.62, 2.08), (3.66, 4.14)):
            box(CO, *X(a + 0.04, b - 0.04), -0.8, 1.72, 6.93, 7.37)
            box(CO, *X(a, b), -0.8, 0.36, 6.89, 7.41)
            box(CO, *X(a, b), 1.70, 1.86, 6.88, 7.42)
            lontana(CO, rett(*X(a + 0.04, b - 0.04), 0.3, 1.8), 6.93, 7.37)
        vaso(s * 1.86, 7.15, 1.86, 0.70, 1.45, 3 + s)
        vaso(s * 3.90, 7.15, 1.86, 1.0, 0.75, 7 + s)
        vaso(s * 2.32, 8.45, 0.15, 1.12, 0.40, 11 + s)
        # due scalini di lato e il primo pianerottolo
        box(GR, *X(1.66, 3.72), 0.55, 0.775, 5.60, 7.02)
        box(GR, *X(2.0, 3.72), 0.77, 0.95, 5.60, 7.02)
        # rampa: nove alzate
        for k in range(9):
            z, d = 0.95 + (HP - 0.95) / 9 * (k + 1), 5.60 - 0.355 * k
            box(GR, *X(1.84, 3.72), z - 0.19 if k else 0.5, z - 0.035, 2.25, d - 0.02)
            box(GR, *X(1.84, 3.72), z - 0.036, z, 2.25, d)
        # parapetti inclinati: pietrame e cimasa ruvida, dentro e fuori
        t = (HP - 0.95) / (5.60 - 2.40)
        for a, b in ((1.62, 1.86), (3.70, 3.94)):
            prisma_lato(PR, *X(a, b), [(2.25, -0.9), (6.95, -0.9), (6.95, 0.98), (5.62, 1.02), (2.25, 1.02 + t * 3.37)] if a > 3 else [(2.25, 0.4), (5.60, 0.4), (5.60, 1.02), (2.25, 1.02 + t * 3.35)])
            for k in range(9):
                d = 5.42 - 0.355 * k
                balaustrino(s * (a + b) / 2, d, 1.00 + t * (5.60 - d), 1.62 + t * (5.60 - d), 0.055)
            prisma_lato(PR, *X(a - 0.04, b + 0.04), [(2.20, 1.62 + t * 3.40), (5.72, 1.60), (5.72, 1.84), (2.20, 1.86 + t * 3.40)])
        for k in range(5):                                 # il tratto in piano verso il pilastro
            balaustrino(s * 3.82, 5.95 + 0.22 * k, 0.98, 1.62, 0.055)
        box(CO, *X(3.68, 3.96), 1.60, 1.84, 5.70, 6.95)
        box(CO, *X(1.60, 1.88), 0.40, 1.86, 5.52, 5.76)
        # pianerottolo alto e il suo parapetto di fianco
        box(PR, *X(1.6, 3.94), ZF + 2.5, HP - 0.12, 0.0, 2.32)
        with lato((3.94, 2.32), (3.94, 0.0), s) as h:
            ringhiera(-h + 0.24, h, HP, 3.47, -0.24, 0.0, 9)
        box(CO, *X(3.66, 3.98), HP - 0.1, 3.62, 2.04, 2.36)
        box(CO, *X(1.58, 1.90), HP - 0.1, 3.62, 2.04, 2.36)
    box(PR, -1.7, 1.7, 0.3, HP - 0.12, 1.4, 1.6)
    solido(PR, rett(-1.66, 1.66, 0.4, HP - 0.12), [(acuto(0.0, 0.38, 0.62, 1.35, 1.98), None)], 1.55, 2.30)
    box(BU, -0.5, 0.5, 0.5, 2.1, 1.58, 1.64)
    box(GR, -3.94, 3.94, HP - 0.14, HP, 0.0, 2.30)
    box(CO, -1.62, 1.62, HP - 0.16, HP + 0.02, 2.02, 2.36)
    ringhiera(-1.60, 1.60, HP, 3.47, 2.06, 2.30, 13)
    # statua: zoccolo nero, piedistallo rastremato, la figura
    box(GR, -0.68, 0.68, 0.60, 0.75, 2.95, 4.35)
    box(NE, -0.42, 0.42, 0.75, 0.97, 3.20, 4.05)
    prisma(ST, [(-0.34, 0.97), (0.34, 0.97), (0.32, 1.12), (0.27, 1.16), (0.235, 1.50), (-0.235, 1.50), (-0.27, 1.16), (-0.32, 1.12)], 3.36, 3.92)
    box(ST, -0.27, 0.27, 1.48, 1.56, 3.38, 3.90)
    posa(ST, D["figura"], 0.0, 1.55, 3.62, 1.05)
    lontana(ST, [(-0.2, 1.5), (0.2, 1.5), (0.26, 2.9), (0.10, 3.3), (-0.10, 3.3), (-0.26, 2.9)], 3.5, 3.75)
    for s in LAT:
        c, d = s * 0.92, 3.55
        lathe(CT, c, d, 0.60, [(0.0, 0.16), (0.30, 0.225), (0.31, 0.25), (0.38, 0.25), (0.38, 0.20), (0.33, 0.19)], seg=14)
        lontano_tornito(CT, c, d, [(0.6, 0.16), (0.98, 0.25)], 6)
        ciuffo(c, d, 0.92, 0.26, 0.30, 20 + s, 26)


# ---- fianchi, verande, torri, portici ----------------------------------------------------------------------------------------------------------
def quinta(p, q, s, su=(), giu=(), z1=ZM, base=True, mat=MU, sp=0.50):
    """una faccia di muro della metà destra (s = 1) o della gemella: sopra il toro liscia, sotto bugnata."""
    with lato(p, q, s) as h:
        solido(mat, rett(-h, h, ZT, z1), [(c, f) for c, f in su], -sp, 0.0)
        if base:
            solido(MB, rett(-h, h, ZF, ZT + 0.02), [(c, f) for c, f in giu], -sp, 0.0)


def fianchi(D, s):
    # corpo davanti: una bifora in mezzo al fianco, il risvolto dietro
    quinta((XF, 0.0), (XF, DB), s, [(bifora_vano(), None)])
    with lato((XF, 0.0), (XF, DB), s):
        bifora(D)
    quinta((XF, DB), (XC, DB), s)
    # corpo di mezzo: muro liscio sopra la veranda, col parapetto dritto
    quinta((XC, DB), (XC, DT), s, z1=9.62)
    with lato((XC, DB), (XC, DT), s) as h:
        for z in (9.30, 9.95):
            prisma_lato(CS, -h, h, [(-0.3, z), (0.05, z), (0.12, z + 0.08), (0.12, z + 0.14), (-0.3, z + 0.17)])
        box(MS, -h, h, 9.60, 9.98, -0.32, 0.02)
    # veranda: muri bianchi, quattro finestroni con le persiane, tettino a coppi
    xv, a, b = 13.35, DB, DF
    with lato((xv, a), (xv, b), s) as h:
        vani = [(-h + 2 * h * (i + 0.5) / 4) for i in range(4)]
        solido(BC, rett(-h, h, ZT, 6.45), [(rett(c - 0.78, c + 0.78, 2.72, 5.45), None) for c in vani], -0.30, 0.0)
        for i, c in enumerate(vani):
            for x0, x1 in ((c - 0.78, c - 0.01), (c + 0.01, c + 0.78)):
                if i in (0, 3):
                    persiana(x0, x1, 2.72, 5.45, -0.12)
                else:
                    box(BU, x0, x1, 2.72, 5.45, -0.24, -0.20)
                    box(VT, x0 + 0.06, x1 - 0.06, 2.80, 5.38, -0.21, -0.185)
                    for u0, u1, z0, z1 in ((x0, x0 + 0.07, 2.72, 5.45), (x1 - 0.07, x1, 2.72, 5.45), (x0, x1, 2.72, 2.82), (x0, x1, 4.55, 4.62), (x0, x1, 5.37, 5.45)):
                        box(PV, u0, u1, z0, z1, -0.21, -0.16)
            box(CO, c - 0.86, c + 0.86, 2.62, 2.73, -0.2, 0.06)
        solido(MB, rett(-h, h, ZF, ZT + 0.02), [(tondo(c, 0.55, -1.2, 0.35), -0.22) for c in vani[1::2]], -0.40, 0.0)
        for c in vani[1::2]:
            persiana(c - 0.55, c + 0.55, -1.2, 0.36, -0.17)
        # falda: dal muro alto a fuori filo
        prisma_lato(CX, -h, h, [(-(xv - XC) - 0.05, 7.25), (0.32, 6.42), (0.32, 6.52), (-(xv - XC) - 0.05, 7.36)])
        box(CO, -h, h, 6.30, 6.44, -0.2, 0.10)
    # testata e fianco dell'ala, che sbucano sopra la veranda e la torre
    quinta((XC, DT), (XF, DT), s)
    quinta((XF, DT), (XF, DW), s)
    # torre di dietro, più bassa del resto
    X0, X1 = XF, XT
    m, h = (X0 + X1) / 2, (X1 - X0) / 2
    c = XP - m
    with lato((X0, DF), (X1, DF), s):
        k = c * s
        solido(MU, rett(-h, h, ZT, ZB), ante_vani(k, 3.68, *TB), -0.50, 0.0)
        finestra_ante(k, 3.68, *TB)
        solido(MB, [(-h, ZF), (k - WP, ZF), (k - WP, -0.45)] + arco_acuto(k, WP, -0.45, 1.86, 9)[::-1] + [(k + WP, ZF), (h, ZF), (h, ZT + 0.02), (-h, ZT + 0.02)], [], -0.80, 0.0)
        archivolto(CO, [(k + WP, ZF)] + arco_acuto(k, WP, -0.45, 1.86, 9) + [(k - WP, ZF)], 0.0, 0.26, 0.05)
        # davanzale traforato: due quadrifogli, quattro sotto la finestra, due
        traforo(k - 0.98, k + 0.98, 2.62, ZD + 0.02, -0.1, 0.13, [k + 0.46 * (i - 1.5) for i in range(4)])
        for e in LAT:
            a, b = sorted((k + e * 1.02, k + e * 2.02))
            traforo(a, b, 2.62, ZD + 0.02, -0.1, 0.07, [(a + b) / 2 + 0.46 * (i - 0.5) for i in range(2)])
    with lato((X1, DF), (X1, DU), s) as g:
        solido(MU, rett(-g, g, ZT, ZB), [(tondo(0.0, 0.33, 3.68, 4.95), None)], -0.50, 0.0)
        persiana(-0.33, 0.33, 3.68, 5.28, -0.22)
        archivolto(CO, tondo(0.0, 0.33, 3.68, 4.95)[2:], 0.0, 0.12, 0.03)
        solido(MB, rett(-g, g, ZF, ZT + 0.02), [], -(X1 - XP - WP), 0.0)
    with lato((X1, DU), (X0, DU), s) as g:                 # verso la terrazza: una porta con le persiane
        k = (m - XP) * s
        solido(MU, rett(-g, g, ZT - 0.02, ZB), ante_vani(k, 2.55, *TB), -0.50, 0.0)
        finestra_ante(k, 2.55, *TB)
    box(VO, *sorted((s * XF, s * (XP - WP))), ZF, ZT, DW - 0.1, DF - 0.4)


def portico(s):
    """il portico carrabile dietro la torre: archi acuti su tre lati, volte, terrazza col parapetto."""
    X0, X1 = 12.90, 17.90
    X = lambda a, b: sorted((s * a, s * b))
    arco = lambda k: [(k - WP, ZF), (k - WP, -0.45)] + arco_acuto(k, WP, -0.45, 1.86, 9)[::-1] + [(k + WP, -0.45), (k + WP, ZF)]
    for p, q, c, sp in (((X1, DP), (X0, DP), None, 0.80), ((X0, DP), (X0, DW), CP, XP - WP - X0), ((X1, DU), (X1, DP), CP, X1 - XP - WP)):
        with lato(p, q, s) as h:
            if c is None:
                k = ((p[0] + q[0]) / 2 - XP) * s
            else:
                k = (c - (p[1] + q[1]) / 2) * (1 if q[1] > p[1] else -1) * s
            solido(MB, [(-h, ZF)] + arco(k) + [(h, ZF), (h, ZT + 0.02), (-h, ZT + 0.02)], [], -sp, 0.0)
            archivolto(CO, [(k + WP, ZF)] + arco_acuto(k, WP, -0.45, 1.86, 9) + [(k - WP, ZF)], 0.0, 0.24, 0.05)
    box(MB, *X(X1 - 0.02, X1 - (X1 - XP - WP)), ZF, ZT, DU - 0.3, DU + 0.3)
    # volta: una botte acuta lungo il passaggio, incrociata nella campata dei tre archi
    ws, zi, zc = WP + 0.02, -0.45, 1.98
    r = (ws * ws + (zc - zi) ** 2) / (2 * ws)
    alt = lambda t: zi + math.sqrt(max(0.0, r * r - (abs(t) + r - ws) ** 2)) if abs(t) <= ws else zi
    xs = [XP + ws * math.sin(math.pi / 2 * t) for t in np.linspace(-1, 1, 15)]
    ds = [*np.linspace(DF - 0.78, CP + ws, 5)[:-1], *[CP + ws * math.sin(math.pi / 2 * t) for t in np.linspace(1, -1, 15)], DP + 0.78]
    n, k = len(xs), len(ds)
    v = [kit.P(s * x, max(alt(x - XP), alt(d - CP)), d) for d in ds for x in xs] + [kit.P(s * x, ZT - 0.03, d) for d in ds for x in xs]
    f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(k - 1) for i in range(n - 1)]
    o = n * k
    f += [[o + i for i in q[::-1]] for q in f]
    bordo = [i for i in range(n)] + [j * n + n - 1 for j in range(1, k)] + [(k - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(k - 2, 0, -1)]
    f += [[bordo[i], bordo[(i + 1) % len(bordo)], o + bordo[(i + 1) % len(bordo)], o + bordo[i]] for i in range(len(bordo))]
    kit.add(VO, v, f)
    for d in (-22.0, CP + ws + 0.35):                  # archi di traverso, coi loro pilastri
        prima = volto(s * XP, d, 0.0)
        g = arco_acuto(0.0, WP - 0.22, -0.45, 1.66, 9)
        sagoma(VO, g[::-1], [(0.0, -0.22), (0.0, 0.22), (0.30, 0.22), (0.30, -0.22)], 0.0, -0.22)
        for e in LAT:
            box(VO, *sorted((e * (WP - 0.24), e * (WP + 0.05))), ZF, -0.45, -0.30, 0.30)
            box(CO, *sorted((e * (WP - 0.28), e * (WP + 0.05))), -0.53, -0.41, -0.34, 0.34)
        kit.frame[:] = prima
    for a in LAT:                                          # costoloni
        p = [(s * XP + a * ws * t, max(alt(ws * t), alt(ws * t)) - 0.02, CP + ws * t) for t in np.linspace(-1, 1, 13)]
        for u, w in zip(p, p[1:]):
            tube(VO, u, w, 0.075, seg=5)
    # terrazza e parapetto a pilastrini
    lastra(TT, [(a, d) for a, d in ((s * X0, DP), (s * X1, DP), (s * X1, DU), (s * XF, DU), (s * XF, DW), (s * X0, DW))], ZT - 0.05, ZT + 0.09)
    for p, q in (((X1, DU), (X1, DP)), ((X1, DP), (X0, DP)), ((X0, DP), (X0, DW))):
        with lato(p, q, s) as h:
            box(CO, -h, h, 2.50, 2.66, -0.24, 0.0)
            box(CO, -h - 0.02, h + 0.02, 3.34, 3.50, -0.28, 0.04)
            n = round(2 * h / 0.36)
            for i in range(n):
                c = -h + 2 * h * (i + 0.5) / n
                box(BA, c - 0.105, c + 0.105, 2.64, 3.36, -0.20, -0.04)
            for c in (-h + 0.14, h - 0.14):
                box(CO, c - 0.14, c + 0.14, 2.5, 3.42, -0.25, 0.012)
            blocco(BA, rett(-h, h, 2.6, 3.4), -0.2, -0.04)
    if s > 0:                                              # pergola di ferro col telo verde, bordo tondo
        zt = 5.0
        for x in (X0 + 0.35, X1 - 0.35):
            for d in (DP + 0.35, (DP + DU) / 2, DU - 0.35):
                tube(PG, (x, 2.5, d), (x, zt, d), 0.035, seg=6)
        for z in (3.95, 4.45):
            tube(PG, (X0 + 0.35, z, DP + 0.35), (X1 - 0.35, z, DP + 0.35), 0.018, seg=4)
            for x in (X0 + 0.35, X1 - 0.35):
                tube(PG, (x, z, DP + 0.35), (x, z, DU - 0.35), 0.018, seg=4)
        pr = [(X0 + 0.1, zt - 0.35), (X0 + 0.16, zt - 0.10), (X0 + 0.40, zt + 0.06), (X1 - 0.40, zt + 0.06), (X1 - 0.16, zt - 0.10), (X1 - 0.1, zt - 0.35)]
        solido(PG, pr + [(X1 - 0.13, zt - 0.35), (X1 - 0.19, zt - 0.12), (X1 - 0.41, zt + 0.03), (X0 + 0.41, zt + 0.03), (X0 + 0.19, zt - 0.12), (X0 + 0.13, zt - 0.35)], [], DP + 0.1, DU - 0.1)


# ---- retro --------------------------------------------------------------------------------------------------------------------------------------
XI, XR = 6.70, 1.65                                        # dove l'ala rientra, mezza larghezza del rientro


def balcone(c, w, sp, n):
    """balcone di pietra con la balaustra tornita, su mensoloni ad arco: piano della faccia, c = mezzo, w = mezza larghezza."""
    box(CO, c - w, c + w, ZT - 0.16, ZT + 0.08, 0.0, sp)
    corsa(CO, [(c - w, 0.0), (c - w, sp), (c + w, sp), (c + w, 0.0)], [(0.0, ZT - 0.20), (0.05, ZT - 0.14), (0.05, ZT + 0.02), (0.0, ZT + 0.06)], -0.3)
    ringhiera(c - w + 0.2, c + w - 0.2, ZT + 0.08, 3.46, sp - 0.22, sp - 0.02, n)
    for e in LAT:
        box(CO, *sorted((c + e * w, c + e * (w - 0.24))), ZT + 0.05, 3.50, sp - 0.24, sp)
        box(CO, *sorted((c + e * (w - 0.02), c + e * (w - 0.22))), ZT + 0.06, ZT + 0.2, 0.0, sp - 0.2)
        box(CO, *sorted((c + e * (w + 0.03), c + e * (w - 0.27))), 3.32, 3.46, 0.0, sp - 0.2)
        for k in range(max(1, round((sp - 0.24) / 0.27))):
            balaustrino(c + e * (w - 0.12), 0.14 + 0.27 * k, ZT + 0.2, 3.32)


def retro(D, s):
    W, I, C = (XF + XI) / 2, (XI + XR) / 2, 9.0
    # ala, parte sporgente: porta-finestra sul balcone, finestrina, nicchia bianca con la porta
    hw = (XF - XI) / 2
    k = (W - C) * s
    f = (W - 11.6) * s
    with lato((XF, DW), (XI, DW), s) as h:
        nk = (W - 9.65) * s
        nicchia = tondo(nk, 0.92, -2.9, 0.40, 12)
        solido(MU, rett(-h, h, ZT, ZM), ante_vani(k, 2.50) + [(acuto(f, 0.24, 7.10, 7.62, 8.0, 5), None)], -0.50, 0.0)
        finestra_ante(k, 2.50)
        finestra_acuta(f)
        solido(MB, rett(-h, h, ZF, ZT + 0.02), [(nicchia, -0.30)], -0.50, 0.0)
        prisma(BC, [(x * 0.999 + nk * 0.001, z) for x, z in nicchia], -0.31, -0.285)
        ps = (W - 9.39) * s                                # la porta non sta in mezzo alla nicchia
        box(PV, ps - 0.50, ps + 0.50, -2.9, -0.40, -0.30, -0.25)
        box(BU, nk - 0.36, nk + 0.36, 0.75, 0.98, -0.30, -0.27)
        b0, b1 = sorted(((W - 12.0) * s, (W - 7.2) * s))
        balcone((b0 + b1) / 2, (b1 - b0) / 2, 1.12, 13)
        for x in (b0 + 0.19, b0 + (b1 - b0) * 0.36, b0 + (b1 - b0) * 0.68, b1 - 0.19):      # mensoloni a quarto di cerchio
            pr = [(0.0, 0.95), (0.10, 0.95), (0.13, 1.18), (0.26, 1.20), (0.30, 1.42), (0.46, 1.45), (0.52, 1.66), (0.72, 1.70), (0.80, 1.90), (1.02, 1.95), (1.06, ZT - 0.14), (0.0, ZT - 0.14)]
            prisma_lato(AR, x - 0.17, x + 0.17, pr)
        z0 = [b0 + 0.36, b0 + (b1 - b0) * 0.36 - 0.17, b0 + (b1 - b0) * 0.36 + 0.17, b0 + (b1 - b0) * 0.68 - 0.17, b0 + (b1 - b0) * 0.68 + 0.17, b1 - 0.36]
        for a, b in zip(z0[::2], z0[1::2]):                # archi fra una mensola e l'altra
            m, r = (a + b) / 2, (b - a) / 2
            solido(AR, [(a, 1.62)] + [(m - r * math.cos(math.pi * i / 10), 1.62 + 0.50 * math.sin(math.pi * i / 10)) for i in range(11)] + [(b, 1.62), (b, ZT - 0.14), (a, ZT - 0.14)], [], 0.86, 1.06)
    quinta((XI, DW), (XI, DI), s)
    # parte interna: finestrone con la ghiera, due finestrine, porta ad arco acuto al piano terra
    with lato((XI, DI), (XR, DI), s) as h:
        k, fa, fb = (I - 4.50) * s, (I - 2.40) * s, (I - 6.25) * s
        solido(MU, rett(-h, h, ZT, ZM), [(bifora_vano(k), None), (acuto(fa, 0.24, 7.10, 7.60, 8.00, 5), None), (acuto(fb, 0.24, 7.10, 7.60, 8.00, 5), None)], -0.50, 0.0)
        bifora(D, k)
        for q in (fa, fb):
            finestra_acuta(q, 7.10, 7.60, 8.00)
        p = acuto(k, 0.95, -3.0, -0.35, 0.85, 7)
        solido(MB, rett(-h, h, ZF, ZT + 0.02), [(p, -0.32)], -0.50, 0.0)
        prisma(BC, acuto(k, 0.94, -3.0, -0.35, 0.84, 7), -0.33, -0.30)
        for a, b in ((k - 0.80, k - 0.02), (k + 0.02, k + 0.80)):
            box(PV, a, b, -3.0, -0.42, -0.31, -0.25)
            box(VT, a + 0.10, b - 0.10, -1.9, -0.52, -0.26, -0.24)
        archivolto(CO, [(k + 0.95, -3.0)] + arco_acuto(k, 0.95, -0.35, 0.85) + [(k - 0.95, -3.0)], 0.0, 0.17, 0.04)
    # fianco intonacato del rientro
    with lato((XR, DI + 0.015), (XR, DR - 0.3), s) as h:
        box(BC, -h, h, ZF, 8.36, -0.4, 0.015)
        box(MU, -h, h, 8.36, ZM, -0.4, 0.010)


def rientro():
    """il muro bianco in fondo al rientro, la porta sul balcone di mezzo e la torretta sulle mensole coi merli a coda di rondine."""
    with faccia((XR, DR - 0.02), (-XR, DR - 0.02)) as h:
        porta = tondo(0.0, 0.72, ZT + 0.10, 4.90, 12)
        solido(BC, rett(-h - 0.3, h + 0.3, ZT, 8.10), [(porta, -0.20)], -0.4, 0.0)
        solido(BC, rett(-h - 0.3, h + 0.3, ZF, ZT + 0.01), [(tondo(0.0, 0.75, -3.0, -0.4, 10), -0.25)], -0.4, 0.0)
        prisma(PV, tondo(0.0, 0.74, -3.0, -0.4, 10), -0.26, -0.20)
        archivolto(CO, porta[2:], 0.0, 0.16, 0.05)
        box(BU, -0.72, 0.72, ZT + 0.1, 5.55, -0.22, -0.19)
        for a, b in ((-0.71, -0.01), (0.01, 0.71)):
            persiana(a, b, ZT + 0.10, 4.87, -0.13)
        for k in range(1, 6):                              # raggiera della lunetta
            t = math.pi * k / 6
            tube(PV, (0.0, 4.93, -0.15), (0.70 * math.cos(t), 4.91 + 0.70 * math.sin(t), -0.15), 0.018, seg=4)
        box(GR, -h, h, ZT - 0.1, ZT + 0.09, 0.0, DR - 0.02 - DI + 0.02)
        prima = volto(0.0, DR - 0.02 - DI, 0.0)
        balcone(0.0, 2.35, 0.62, 13)
        kit.frame[:] = prima
    # torretta
    W, a, b, zt = 3.20, -18.20, DR - 0.28, 11.55
    chain = [(W, b), (-W, b), (-W, a), (W, a), (W, b)]
    for i, (p, q) in enumerate(zip(chain, chain[1:])):
        with faccia(p, q) as h:
            z0 = 8.06 if i == 0 else 9.2
            solido(MU, rett(-h, h, z0, zt), [(acuto(0.0, 0.27, 8.70, 9.62, 10.10, 6), None)] if i == 0 else [], -0.45, 0.0)
            if i == 0:
                finestra_acuta(0.0, 8.70, 9.62, 10.10, 0.27)
                archivolto(CO, acuto(0.0, 0.27, 8.70, 9.62, 10.10, 6)[2:], 0.0, 0.10, 0.03)
            n = round(2 * h / 0.62)
            for k in range(n + 1):
                c = -h + 2 * h * k / n
                box(CO, max(-h, c - 0.08), min(h, c + 0.08), zt - 0.46, zt - 0.22, -0.03, 0.10)
                box(CO, max(-h, c - 0.08), min(h, c + 0.08), zt - 0.23, zt + 0.01, -0.03, 0.20)
            blocco(MS, rett(-h - 0.22, h + 0.22, zt, 12.66), -0.10, 0.22)
            merli(h, 12.66, 13.48, -h - 0.22, h + 0.22, 1.02, 0.36, 0.30, (1, 0), 0.22)
    m = [(0.0, b), (-W, b), (-W, a), (W, a), (W, b), (0.0, b)]
    corsa(MS, m, [(0.20, zt), (0.24, zt + 0.04), (0.24, zt + 0.12), (0.22, zt + 0.16), (0.22, 12.66)], -0.10)
    lastra(TT, [(-W, a), (W, a), (W, b), (-W, b)], zt, zt + 0.20)
    with faccia((XR, b), (-XR, b)) as h:                   # archetti e mensole sotto la torretta
        n = 7
        giro = [(-h, 7.82)]
        for i in range(n):
            c = -h + 2 * h * (i + 0.5) / n
            giro += [(c - 0.19 * math.cos(math.pi * k / 6), 7.82 + 0.17 * math.sin(math.pi * k / 6)) for k in range(7)]
        solido(AR, giro + [(h, 7.82), (h, 8.10), (-h, 8.10)], [], -0.30, 0.03)
        for i in range(n + 1):
            c = -h + 2 * h * i / n
            for k in range(3):
                box(AR, max(-h, c - 0.085), min(h, c + 0.085), 7.48 + 0.115 * k, 7.60 + 0.115 * k, -0.30, -0.16 + 0.085 * k)


# ---- tetti, comignolo, cinta -------------------------------------------------------------------------------------------------------------------
def tetti():
    e = 0.02
    lastra(TT, [(-XF, DB), (XF, DB), (XF, -e), (-XF, -e)], 9.30, 9.62)
    lastra(TT, [(-XC + 0.3, DT - 0.3), (XC - 0.3, DT - 0.3), (XC - 0.3, DB + 0.3), (-XC + 0.3, DB + 0.3)], 9.30, 9.60)
    for s in LAT:
        p = [(XR, DR - 0.4), (XR, DI), (XI, DI), (XI, DW), (XF, DW), (XF, DT), (XR, DT)]
        lastra(TT, [(s * x, d) for x, d in p], 9.31, 9.61)
        lastra(TT, [(s * x, d) for x, d in ((XF, DU), (XT, DU), (XT, DF), (XF, DF))], ZB - 0.02, ZB + 0.16)
    # comignolo in forma di torretta
    x, d, w = 8.60, -5.10, 0.46
    box(MT, x - w, x + w, 9.5, 11.35, d - w, d + w)
    for a in range(4):
        prima = volto(x, d, a * math.pi / 2)
        box(BU, -0.13, 0.13, 10.62, 11.0, w - 0.02, w + 0.006)
        for c in (-w, -w / 3, w / 3, w):
            box(MS, c - 0.05, c + 0.05, 11.14, 11.36, w - 0.02, w + 0.09)
        kit.frame[:] = prima
    box(MS, x - w - 0.10, x + w + 0.10, 11.35, 11.50, d - w - 0.10, d + w + 0.10)
    blocco(MS, rett(x - w - 0.10, x + w + 0.10, 11.35, 11.90), d - w - 0.10, d + w + 0.10)
    for a in LAT:
        for b in LAT:
            box(MS, *sorted((x + a * (w + 0.10), x + a * (w - 0.26))), 11.48, 11.95, *sorted((d + b * (w + 0.10), d + b * (w - 0.26))))


def coronamenti():
    davanti = [(-XC, DB), (-XF, DB), (-XF, 0.0), (XF, 0.0), (XF, DB), (XC, DB)]
    corona(davanti, vuoto=(2, -2.72, 2.72), vuoto_m=(2, -3.27, 3.27))
    ala = [(XC, DT), (XF, DT), (XF, DW), (XI, DW), (XI, DI), (XR + 0.20, DI), (XR + 0.20, DR - 0.55)]
    torretta = [(XF, DF), (XT, DF), (XT, DU), (XF, DU)]
    for pl in (ala, specchio(ala)):
        corona(pl)
    for pl in (torretta, specchio(torretta)):
        corona(pl, 6.04, zp=7.02, zm=7.64, w=0.32, passo_m=1.05, k=0.55)
    # toro, marcapiano e fascia alta
    fascia(TORO, [[(WL + 1.66, 0.0), (XF, 0.0), (XF, DB), (XC, DB)], [(13.35, DF), (XT, DF), (XT, DU), (17.90, DU), (17.90, DP), (12.90, DP), (12.90, DW), (12.0, DW)], [(7.2, DW), (XI, DW), (XI, DI), (2.4, DI)]])
    fascia(TORO, [[(13.35, DB), (13.35, DF)]])
    fascia(MARCA, [[(WL + 0.10, 0.0), (XF, 0.0), (XF, DB), (XC, DB)], [(XF, DF), (XT, DF), (XT, DU), (XF, DU), (XF, DW), (10.25, DW)], [(7.78, DW), (XI, DW), (XI, DI), (XR, DI)]])
    b = 1.055
    fascia(ALTA, [[(WL + 0.10, 0.0), (5.15 - b, 0.0)], [(5.15 + b, 0.0), (9.60 - b, 0.0)], [(9.60 + b, 0.0), (XF, 0.0), (XF, DB / 2 + b)], [(XF, DB / 2 - b), (XF, DB), (XC, DB)]])


def cancello():
    """le due ali del muro che portano al cancello sulla strada, i pilastri e i battenti di ferro aperti."""
    for s, x0, d0 in ((1, 5.05, 21.45), (-1, 5.15, 21.20)):
        punti = [(x0, d0), (4.35, d0 + 0.10), (3.55, 21.75), (2.85, 22.15), (2.45, 22.40)]
        for (xa, da), (xb, db) in zip(punti, punti[1:]):
            z = max(suolo(s * xa, da), suolo(s * xb, db))
            with lato((xb, db), (xa, da), s) as h:
                box(MU, -h - 0.03, h + 0.03, z - 0.9, z + 1.90, -0.36, 0.0)
                box(CO, -h - 0.05, h + 0.05, z + 1.88, z + 1.98, -0.42, 0.06)
        x, d = s * 2.15, 22.45
        z = suolo(x, d)
        box(CO, x - 0.32, x + 0.32, z - 0.6, z + 0.30, d - 0.32, d + 0.32)
        box(MU, x - 0.27, x + 0.27, z + 0.28, z + 2.45, d - 0.27, d + 0.27)
        box(CO, x - 0.34, x + 0.34, z + 2.43, z + 2.60, d - 0.34, d + 0.34)
        blocco(MS, rett(x - 0.33, x + 0.33, z + 2.58, z + 2.85), d - 0.33, d + 0.33)
        for a in LAT:                                      # quattro merli in cima al pilastro
            for b in LAT:
                box(MS, x + a * 0.21 - 0.12, x + a * 0.21 + 0.12, z + 2.58, z + 2.92, d + b * 0.21 - 0.12, d + b * 0.21 + 0.12)
        # battente aperto, ripiegato contro l'ala del muro
        with lato((3.30, 21.45), (1.86, 22.12), s) as h:
            for k in range(12):
                c = -h + 0.05 + (2 * h - 0.1) * k / 11
                tube(FE, (c, z + 0.14, 0.0), (c, z + 1.95 + 0.25 * math.sin(math.pi * k / 11), 0.0), 0.012, seg=5)
            for a in (0.18, 0.95, 1.88):
                box(FE, -h, h, z + a, z + a + 0.045, -0.02, 0.02)
            for c in (-h, h):
                box(FE, c - 0.02, c + 0.02, z + 0.12, z + 2.0, -0.02, 0.02)
            lontana(FE, rett(-h, h, z + 0.2, z + 2.0), -0.01, 0.0)


def piazzali():
    pavimento(PL, -6.5, 6.5, 7.0, 19.0)
    pavimento(PL, -4.3, 4.3, 19.0, 23.6)
    pavimento(PL, -15.2, -4.0, 0.0, 7.0, alto=0.095)
    pavimento(PL, 4.0, 14.4, 0.0, 7.0, alto=0.095)
    pavimento(PL, -17.8, -12.6, -17.3, 0.0, alto=0.095)
    for s in LAT:
        pavimento(PL, *sorted((s * 13.0, s * 18.0)), -31.0, -17.3, alto=0.10)
    pavimento(PL, -13.0, 13.0, -32.0, -21.9, alto=0.10)
    for a in (-2.15, 2.15):                                # fasce scure dello stampato
        pavimento(PF, a - 0.16, a + 0.16, 8.95, 23.5, alto=0.122)
    for d in (14.1, 18.7):
        pavimento(PF, -6.45, 6.45, d - 0.16, d + 0.16, alto=0.126)
    for x in (-8.0, -3.0, 2.0, 7.0):
        pavimento(PF, x - 0.15, x + 0.15, -31.95, -24.6, alto=0.122)
    pavimento(PF, -12.8, 12.8, -28.2, -27.9, alto=0.126)


# ---- collisioni --------------------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        for x0, x1, d0, d1, z in ((-XF, -WL, DB, 0.0, 10.3), (WL, XF, DB, 0.0, 10.3), (-XF, XF, DB, -2.95, 10.3), (-XC, XC, DT, DB, 10.0), (-3.27, 3.27, -3.6, -3.24, 15.0), (-3.2, 3.2, -22.28, -18.2, 12.66)):
            box(MU, x0, x1, ZF, z, d0, d1)
        box(GR, -WL, WL, ZF, HP, -3.0, 0.02)
        box(MU, -WL, WL, 7.42, 10.3, -3.0, 0.0)
        for s in LAT:
            X = lambda a, b: sorted((s * a, s * b))
            box(MU, *X(XI, XF), ZF, 10.3, DW, DT)
            box(MU, *X(XR, XI), ZF, 10.3, DI, DT)
            box(MU, *X(XF, XT), ZT, 7.02, DU, DF)
            box(BC, *X(XC, 13.35), ZF, 6.45, DF, DB)
            prisma(CX, [(s * XC, 6.4), (s * 13.6, 6.4), (s * 13.6, 6.5), (s * XC, 7.3)], DF, DB)
            box(MU, *X(2.0, 3.27), 9.6, 15.0, -3.6, 0.2)
            box(MU, *X(2.0, 3.27), 9.6, 15.0, -0.16, 0.2)
            box(BC, *X(1.93, WL), ZF, 7.5, -0.36, 0.05)
            # passaggi: solo i pilastri e il solaio
            box(MB, *X(XF, XP - WP), ZF, ZT, -24.6, DF)
            box(MB, *X(XP + WP, XT), ZF, ZT, DU, DF)
            box(MB, *X(XP + WP, 17.9), ZF, ZT, CP + WP, DU)
            for a, b in ((12.9, XP - WP), (XP + WP, 17.9)):
                box(MB, *X(a, b), ZF, ZT, DP, CP - WP)
            box(MB, *X(12.9, XP - WP), ZF, ZT, CP + WP, DW)
            box(TT, *X(12.7, 17.9), 1.95, ZT + 0.09, DP, DU)
            box(TT, *X(12.7, XT), 1.95, ZT, DU, DF)
            for a, b, c, e in ((12.9, 17.9, DP, DP + 0.25), (17.65, 17.9, DP, DU), (12.9, 13.15, DP, DW)):
                box(CO, *X(a, b), ZT, 3.5, c, e)
            box(CO, *X(7.2, 12.0), ZT - 0.2, 3.46, DW - 1.12, DW)
            # scala
            box(GR, *X(1.66, 3.72), -0.9, 0.95, 5.60, 7.05)
            prisma_lato(GR, *X(1.84, 3.72), [(2.25, -0.9), (5.95, -0.9), (5.95, 0.95), (2.40, HP), (2.25, HP)])
            for a, b, c in ((1.62, 1.86, 5.72), (3.70, 3.94, 6.95)):
                prisma_lato(PR, *X(a, b), [(2.0, -0.9), (c, -0.9), (c, 1.84), (5.72, 1.84), (2.2, 3.5), (2.0, 3.5)])
            box(CO, *X(1.62, 4.14), -0.8, 1.86, 6.93, 7.37)
            box(VS, s * 2.32 - 0.28, s * 2.32 + 0.28, 0.0, 0.65, 8.17, 8.73)
            box(CO, *X(3.70, 3.94), HP, 3.47, 0.0, 2.32)
            box(CT, s * 0.92 - 0.2, s * 0.92 + 0.2, 0.5, 1.0, 3.35, 3.75)
            # cancello
            y = suolo(s * 3.4, 21.8)
            for (xa, da), (xb, db) in (((5.1, 21.3), (3.55, 21.75)), ((3.55, 21.75), (2.3, 22.45))):
                with lato((xb, db), (xa, da), s) as h:
                    box(MU, -h, h, y - 0.9, y + 1.95, -0.36, 0.0)
            z = suolo(s * 2.15, 22.45)
            box(MU, s * 2.15 - 0.3, s * 2.15 + 0.3, z - 0.6, z + 2.9, 22.15, 22.75)
            with lato((3.30, 21.45), (1.86, 22.12), s) as h:
                box(FE, -h, h, z, z + 2.1, -0.03, 0.03)
        for k, (x, d) in enumerate(((2.55, 8.90), (2.20, 8.48), (2.05, 8.06), (1.66, 7.64))):
            box(GR, -x, x, -0.6, 0.15 * (k + 1), 2.3, d)
        box(PR, -3.94, 3.94, -1.6, HP, 0.0, 2.32)
        box(CO, -1.62, 1.62, HP, 3.47, 2.06, 2.32)
        box(ST, -0.42, 0.42, 0.6, 3.3, 3.2, 4.05)
        box(CO, -2.35, 2.35, ZT - 0.2, ZT + 0.09, DI - 0.62, DR)
        box(CO, -2.35, 2.35, ZT, 3.46, DI - 0.62, DI - 0.40)
        for x0, x1, d0, d1 in ((-6.5, 6.5, 7.0, 19.0), (-4.3, 4.3, 19.0, 23.6), (-15.2, -4.0, 0.0, 7.0), (4.0, 14.4, 0.0, 7.0), (-17.8, -12.6, -17.3, 0.0), (13.0, 18.0, -31.0, -17.3), (-18.0, -13.0, -31.0, -17.3), (-13.0, 13.0, -32.0, -21.9)):
            pavimento(PL, x0, x1, d0, d1, 3.0)
    solo_urto(f)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------
def opera_incerta(nome, seme, n=256, celle=11):
    """pietrame: sassi di tutte le forme con la malta scura in mezzo."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    px = (np.arange(celle)[None] + rng.uniform(0.1, 0.9, (celle, celle))) * n / celle
    py = (np.arange(celle)[:, None] + rng.uniform(0.1, 0.9, (celle, celle))) * n / celle
    p = np.stack((px.ravel(), py.ravel()), 1)
    q = np.concatenate([p + np.array((a, b)) * n for a in (-1, 0, 1) for b in (-1, 0, 1)])
    dist = np.sqrt((x[..., None] - q[:, 0]) ** 2 + ((y[..., None] - q[:, 1]) * 1.25) ** 2)
    o = np.sort(dist, -1)
    quale = np.argmin(dist, -1) % len(p)
    tono = rng.uniform(0.90, 1.10, len(p))[quale] * (0.90 + 0.20 * nebbia(rng, n, 1.1))
    caldo = rng.uniform(-0.03, 0.03, len(p))[quale]
    t = np.stack((tono * (1 + caldo), tono, tono * (1 - caldo)), -1)
    t[(o[..., 1] - o[..., 0]) < 2.0] *= 0.78
    return salva(nome, np.clip(np.array(kit.COLORS[nome]) * t, 0, 1), FILE)


CALDI = ((1.0, 1.0, 1.0), (1.06, 1.045, 1.02), (0.95, 0.94, 0.93), (1.02, 0.99, 0.95), (0.86, 0.82, 0.80), (1.03, 1.03, 1.04))


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, YF), (1.0, YF))
    sol = scultura.collisioni_inizio()
    sol(False)
    D = catalogo()
    with alzato(ZR):
        facciata(D)
        loggia(D)
        torre(D)
        scalinata(D)
        for s in LAT:
            fianchi(D, s)
            portico(s)
            retro(D, s)
        rientro()
        tetti()
        coronamenti()
        cancello()
        piazzali()
        masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((MU, MB, MT, BC, OC, PE, TT, CX, PL, BU))
    ob["lod1_via"] = ",".join((MS, BA, PV, FE, ST, VS, VD, CT, NE, LE, TE, RO, BL, PF))
    if not bozza:
        def tieni(p):                                      # loggia, torre e portici si vedono da dentro
            x, d, z = abs(p[0]), YF - p[1], p[2] - ZR
            return (x < 2.4 and -3.0 < d < 0.1 and 2.4 < z < 7.7) or (x < 3.0 and -3.4 < d < 0.1 and 9.9 < z < 13.2) or (12.8 < x < 18.0 and DP < d < DF and z < ZT)
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9, tieni=tieni))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1897, {
        CS: r(0.20, 0.02), CO: r(0.08, 0.0), AR: r(0.12, 0.004), BA: r(0.08, 0.0), OC: r(0.05, 0.0), PE: r(0.05, 0.0), BC: r(0.05, 0.002), PV: r(0.12, 0.0), BU: r(0.05, 0.0), LE: r(0.12, 0.0), TE: r(0.04, 0.0), FE: r(0.10, 0.0), PF: r(0.16, 0.02), ST: r(0.05, 0.0), NE: r(0.10, 0.0),
        VS: r(0.05, 0.0), VD: r(0.22, 0.0), CT: r(0.10, 0.0), VT: r(0.12, 0.0), PG: r(0.08, 0.0), RO: r(0.06, 0.0), BL: r(0.06, 0.0)})
    mpm.FILE = FILE                                        # conci() e coppi() scrivono col prefisso del loro modulo
    img[MU] = conci(MU, 12, CALDI, 3, giunto=0.72, malta=1.30, colature=0.10, macchie=0.18, largo=(24, 54))
    img[MT] = conci(MT, 12, CALDI, 13, giunto=0.45, malta=1.20, colature=0.16, macchie=0.24, sporco=0.30, largo=(24, 54))
    img[MB] = conci(MB, 11, CALDI, 5, giunto=0.62, malta=0.62, colature=0.14, macchie=0.22, sporco=0.22, largo=(30, 60))
    img[MS] = conci(MS, 9, CALDI, 7, giunto=0.30, malta=0.90, colature=0.20, macchie=0.34, sporco=0.42, largo=(30, 60))
    img[VO] = conci(VO, 12, CALDI[:4], 9, giunto=0.40, malta=0.78, macchie=0.16, largo=(20, 40))
    img[GR] = conci(GR, 4, ((1.0, 1.0, 1.0), (0.96, 0.96, 0.97), (1.03, 1.02, 1.01)), 21, giunto=0.35, malta=0.80, macchie=0.18, largo=(60, 110))
    img[PL] = conci(PL, 13, ((1.0, 1.0, 1.0), (1.04, 1.03, 1.01), (0.95, 0.94, 0.93), (1.0, 0.97, 0.93)), 23, giunto=0.45, malta=0.70, macchie=0.20, largo=(20, 52))
    img[TT] = conci(TT, 7, ((1.0, 1.0, 1.0), (0.97, 0.97, 0.97), (1.02, 1.02, 1.0)), 11, giunto=0.25, malta=0.85, sporco=0.35, largo=(36, 40))
    img[PR] = opera_incerta(PR, 17)
    img[CX] = coppi(CX, False, 4)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
