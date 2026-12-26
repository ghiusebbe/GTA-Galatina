"""
Chiesa di Santa Chiara a Nardò, su Via Giovanni Zuccaro: facciata a due ordini di pietra dorata coi capitelli a volute, i festoni coi puttini, quattro
nicchie vuote, gli stemmi a cartiglio, il portone verde a formelle, il finestrone ad arco e il fastigio curvo con l'oculo; dietro la navata col tetto di
tegole, il campaniletto a vela e il presbiterio con la volta che sporge sul terrazzo.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md; pezzi comuni in facciata.py.

    blender -b Modelli/nardo_santa_chiara.blend --python Modelli/nardo_santa_chiara.py [-- bozza]
    blender -b Modelli/nardo_santa_chiara.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto di scorcio risolte insieme (Tools/sorgenti/nardo_santa_chiara/misure.json), scala dalle foto aeree. Stime: LEGGIMI.md.
z = 0 è il selciato davanti alla porta.
"""
import math
import os
import sys

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facciata as F  # noqa: E402
import kit  # noqa: E402
import leuca_daniele as ldn  # noqa: E402
import scultura  # noqa: E402
from facciata import LAT, anello, arco, box, centina, conca, conci, corsa, dadi_arco, dentelli, disco, fascia, intonaco, lastra, lato, linea, modana, pietra, prisma, rett, rilievo, snello, solido, tra, tube, tutta  # noqa: E402
from statue import curva, filo, foglia  # noqa: E402

MU, MA, CO, CA, OR, OA, PO, MF, PT, VE, TL, BU, FE, GR, IN, TG, TE, ER, BZ = F.prepara("nardo_santa_chiara", "nardo_schi_", "nsc_", {
    "sotto": ((0.735, 0.640, 0.460), 4.0), "sopra": ((0.735, 0.695, 0.590), 4.0), "cornici": ((0.765, 0.690, 0.555), 2.0), "cornici_alte": ((0.640, 0.565, 0.430), 2.0),
    "ornati": ((0.790, 0.715, 0.585), 1.4), "ornati_alti": ((0.730, 0.660, 0.530), 1.4), "portale": ((0.795, 0.715, 0.560), 1.8), "muffa": ((0.300, 0.250, 0.185), 1.6),
    "porta": ((0.105, 0.215, 0.150), 1.0), "vetri": ((0.465, 0.465, 0.445), 1.86), "telaio": ((0.760, 0.750, 0.720), 1.0), "buio": ((0.055, 0.048, 0.042), 1.0),
    "ferro": ((0.120, 0.115, 0.115), 0.5), "gradini": ((0.665, 0.625, 0.545), 1.8), "fianchi": ((0.610, 0.585, 0.520), 4.0), "tegole": ((0.520, 0.485, 0.400), 2.4),
    "terrazza": ((0.590, 0.575, 0.525), 4.0), "erba": ((0.420, 0.390, 0.200), 0.5), "bronzo": ((0.230, 0.235, 0.190), 0.8)}, ("cornici", "cornici_alte", "portale", "ornati", "ornati_alti"))
FONDO = F.FONDO

# ---- misure (metà destra; z dal selciato davanti alla porta) -------------------------------------------------------------------------------------------
W, DF = 6.28, -1.75                                         # mezza larghezza, dietro della facciata
WD, ZS, ZD, DP = 1.12, 0.28, 4.63, -0.35                    # porta: mezza luce, ripiano, architrave, filo dei battenti
XN, RN = 4.60, 0.42                                         # nicchie: asse e mezza luce
NB, NA = (3.16, 5.00), (12.12, 13.96)                       # davanzale e imposta delle nicchie basse e alte
WF, FF, ZF = 0.93, 11.30, 13.96                             # finestrone: mezza luce, piede, imposta
OC, RO = 17.93, 0.46                                        # oculo
AZ, AR, AQ = 17.79, 2.53, 18.95                             # fastigio: centro dell'arco, raggio alla quota del gocciolatoio
LB = [(2.10, 0.0, 0.10), (2.47, 0.10, 0.24), (3.25, 0.24, 0.10), (3.66, 0.10, 0.0), (5.52, 0.0, 0.14)]
LH = [(2.46, 0.0, 0.08), (2.72, 0.08, 0.165), (3.34, 0.165, 0.08), (3.60, 0.08, 0.0), (5.70, 0.0, 0.08)]
_coda_bassa = lambda o: [(W + o, 0.14 + o), (W + o, DF)]    # noqa: E731
_coda_alta = lambda o: [(W + o, 0.08 + o), (W + o, -0.54 - o * 0.9), (W - 0.14 + o * 0.70, -0.54 - o * 0.9), (W - 0.14 + o * 0.70, DF)]  # noqa: E731
BASSO, ALTO = linea(LB, _coda_bassa), linea(LH, _coda_alta)


def _corsa_fini(mat, *a):
    corsa(F.fini(mat), *a)


def _semplice(mat, x0, x1, z0, z1, d0, d1):
    """blocco che si vede solo da lontano, al posto di un pezzo fine."""
    box("_lontano", x0, x1, z0, z1, d0, d1)
    _lontano(mat)


def _lontano(mat):
    """passa al modello lontano quello che è stato disegnato col materiale provvisorio "_lontano"."""
    v, q = kit.parts.pop("_lontano")
    scultura._LONTANO.append((mat, v, [g[::-1] for g in q]))


def _tre(x, w, sp=-0.05):
    """pianta di una cornicetta coi ritorni ai lati (per corsa)."""
    return [(x - w, sp), (x - w, 0.0), (x + w, 0.0), (x + w, sp)]


# ---- muri ------------------------------------------------------------------------------------------------------------------------------------------------
def muri():
    g = [arco(s * XN, RN, *NB, 14) for s in LAT]
    solido(MU, rett(-W, W, FONDO, 10.18), [(g[0], None), (g[1], None), (rett(-WD - 0.02, WD + 0.02, 0.10, ZD + 0.02), None)], -0.55, 0.0)
    box(MU, -W, W, FONDO, 10.18, DF, -0.54)
    g = [arco(s * XN, RN, *NA, 14) for s in LAT]
    q = W - 0.14
    solido(MA, rett(-q, q, 10.10, 16.20), [(g[0], None), (g[1], None), (arco(0.0, WF + 0.02, FF - 0.02, ZF, 20), None)], -0.55, 0.0)
    box(MA, -q, q, 10.10, 16.20, DF, -0.54)
    for s in LAT:
        # lesene dell'ordine basso e di quello alto
        for a, b, d in ((2.10, 3.66, 0.10), (2.47, 3.25, 0.24), (5.52, W, 0.14)):
            box(MU, *tra(s, a, b), FONDO, 9.45, -0.03, d)
        for a, b, d in ((2.46, 3.60, 0.08), (2.72, 3.34, 0.165)):
            box(MA, *tra(s, a, b), 10.20, 15.92, -0.03, d)
        box(MA, *tra(s, 5.70, W), 10.20, 15.92, -0.54, 0.08)
        box(MA, *tra(s, W - 0.17, W), 10.20, 15.92, DF, -0.84)
        for z0, zi in (NB, NA):
            conca(PO, s * XN, RN, z0, zi, 0.40, 12)
        # piede delle lesene
        z = [(.10, FONDO), (.10, .80), (.085, .82), (.115, .835), (.130, .875), (.115, .915), (.060, .935), (.045, .975), (.055, 1.0), (.070, 1.03), (.055, 1.06), (.020, 1.075), (0, 1.12)]
        for p in ([(2.10, -0.05), (2.10, 0.10), (2.47, 0.10), (2.47, 0.24), (3.25, 0.24), (3.25, 0.10), (3.66, 0.10), (3.66, -0.05)], [(5.52, -0.05), (5.52, 0.14), (W, 0.14), (W, -0.4)]):
            corsa(MU, lato(p, s), z, -0.05)
        box(MU, *tra(s, 1.42, 2.12), 0.945, 1.0, -0.03, 0.035), box(MU, *tra(s, 3.64, 5.54), 0.945, 1.0, -0.03, 0.035)
        # collarini
        for p in ([(2.10, -0.05), (2.10, 0.10), (2.47, 0.10), (2.47, 0.24), (3.25, 0.24), (3.25, 0.10), (3.66, 0.10), (3.66, -0.05)], [(5.52, -0.05), (5.52, 0.14), (W, 0.14), (W, -0.4)]):
            corsa(CO, lato(p, s), [(.004, 7.20), (.004, 7.33), (.03, 7.345), (.055, 7.37), (.055, 7.40), (.03, 7.42), (0, 7.43)], -0.05)
        for p in ([(2.46, -0.05), (2.46, 0.08), (2.72, 0.08), (2.72, 0.165), (3.34, 0.165), (3.34, 0.08), (3.60, 0.08), (3.60, -0.05)], [(5.70, -0.05), (5.70, 0.08), (W, 0.08), (W, -0.54), (W - 0.14, -0.54)]):
            corsa(CA, lato(p, s), [(.004, 14.42), (.004, 14.60), (.03, 14.615), (.05, 14.64), (.05, 14.67), (.03, 14.69), (0, 14.70)], -0.05)


# ---- trabeazioni ------------------------------------------------------------------------------------------------------------------------------------------
def _rotte(linea_, z, seme, dentro=0.30, alto=(0.035, 0.10), salta=0.16):
    """lastre consumate sull'orlo di una cornice: pezzi di altezza diversa, qualcuno manca."""
    rng = np.random.default_rng(seme)
    for a, b in zip(linea_, linea_[1:]):
        with F.gsd.parete(a, b) as L:
            x = 0.0
            while L > 0.3 and x < L - 0.05:
                w = min(L - x, rng.uniform(0.22, 0.62))
                if rng.random() > salta:
                    h, e, t = rng.uniform(*alto), rng.uniform(0.0, 0.05), rng.uniform(0.0, 0.03)
                    v = [kit.P(q, z + k * h - (0.03 if not k else 0.0), d) for k in (0, 1) for q, d in ((x + 0.004, -dentro), (x + w - 0.004 - t, -dentro), (x + w - 0.004, -e), (x + 0.004 + t, -e - 0.02))]
                    kit.add(MF, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)])
                x += w


def _masso():
    """pietra tonda rimasta sotto l'oculo, dove il cornicione è caduto."""
    return scultura.scolpisci("nsc_masso", [("u", (0.02, 0.34, 0.02), (0.33, 0.29, 0.27), 0.25), ("u", (-0.20, 0.20, 0.0), (0.20, 0.17, 0.11)), ("u", (0.20, 0.14, 0.0), (0.18, 0.12, 0.09)), ("b", (0, 0.30, -0.04), (0.36, 0.28, 0.05))], 0.024, 420, 2)


def trabeazioni():
    # ordine basso: architrave a fasce, fregio liscio, cornicione coi dentelli
    modana(CO, BASSO, [(0, 8.31), (.026, 8.32), (.026, 8.52), (.050, 8.53), (.050, 8.735), (.072, 8.745), (.072, 8.82), (.095, 8.845), (.140, 8.885), (.140, 8.935), (0, 8.97)])
    modana(CO, BASSO, [(0, 9.39), (.030, 9.41), (.050, 9.45), (.090, 9.485), (.110, 9.49)])
    modana(CA, BASSO, [(.10, 9.485), (.110, 9.49), (.110, 9.69), (.210, 9.70), (.260, 9.735), (.300, 9.765), (.460, 9.775)], tol=0.05)    # il sotto del cornicione è scuro, mangiato dall'umido
    modana(CO, BASSO, [(.44, 9.780), (.470, 9.765), (.520, 9.765), (.520, 9.90)], tol=0.05)
    modana(MF, BASSO, [(.50, 9.885), (.545, 9.895), (.560, 9.94), (.600, 9.985), (.610, 10.01), (.610, 10.08), (.03, 10.30)], None, False)
    dentelli(F.fini(CA), tutta(BASSO), 0.105, 9.505, 9.675, 0.155, 0.62, 0.085)
    _rotte(tutta(BASSO, 0.60), 10.08, 5)
    # ordine alto
    modana(CA, ALTO, [(0, 15.26), (.022, 15.27), (.022, 15.36), (.042, 15.37), (.042, 15.46), (.065, 15.475), (.105, 15.53), (.105, 15.57), (0, 15.60)])
    modana(CA, ALTO, [(0, 15.85), (.040, 15.86), (.075, 15.89), (.110, 15.925), (.110, 16.085), (.200, 16.095)], tol=0.03)
    dentelli(F.fini(CA), tutta(ALTO), 0.105, 15.94, 16.08, 0.125, 0.60, 0.085)
    for s, a in ((-1, 0.52), (1, 0.42)):                     # in mezzo il gocciolatoio è spezzato, sotto l'oculo
        f = linea(LH, _coda_alta, a)
        modana(CA, f, [(.10, 16.085), (.200, 16.092), (.370, 16.096), (.380, 16.085), (.420, 16.085), (.420, 16.170)], (s,), tol=0.03)
        modana(MF, f, [(.405, 16.158), (.440, 16.165), (.450, 16.21), (.480, 16.25), (.485, 16.33), (.03, 16.42)], (s,), False)
        _rotte(lato(f(0.475), s), 16.33, 9 + s)
    box(PO, -0.50, 0.40, 16.09, 17.14, -0.10, 0.020)
    rilievo(PO, _masso, 40, -0.05, 16.10, 0.0)
    # cornicetta coi dentelli sopra le nicchie alte
    for s in LAT:
        c, w = s * 4.65, 0.93
        _corsa_fini(CA, [(c - w, 0.0), (c + w, 0.0)], [(0, 14.90), (.030, 14.91), (.050, 14.95), (.050, 15.045), (.120, 15.05), (.150, 15.075), (.235, 15.08), (.235, 15.15), (.265, 15.19), (.270, 15.22), (0, 15.26)], -0.05)
        _semplice(CA, c - w, c + w, 14.98, 15.24, -0.02, 0.25)
        dentelli(F.fini(CA), [(c - w, 0.0), (c + w, 0.0)], 0.045, 14.96, 15.035, 0.085, 0.60, 0.055)
        corsa(MF, [(c - w, 0.0), (c + w, 0.0)], [(.20, 15.215), (.275, 15.22), (.275, 15.245), (0, 15.285)], -0.05)


# ---- capitelli --------------------------------------------------------------------------------------------------------------------------------------------
def _foglia():
    """foglia bassa: coste fitte come i denti di un pettine, accostata alla campana, con la punta che si arriccia."""
    return F.acanto("nsc_foglia", [(0.0, 0.006, 0.074), (0.13, 0.010, 0.078), (0.245, 0.022, 0.076), (0.305, 0.052, 0.068), (0.318, 0.092, 0.056), (0.290, 0.112, 0.040), (0.262, 0.100, 0.026)], 5, 0.015, 0.016, 0.012)


def _fogliona():
    """foglia larga che si rovescia sotto la voluta e la regge."""
    return F.acanto("nsc_fogliona", [(-0.20, 0.000, 0.080), (-0.06, 0.012, 0.115), (0.060, 0.045, 0.150), (0.125, 0.120, 0.172), (0.115, 0.205, 0.176), (0.050, 0.262, 0.160), (-0.030, 0.262, 0.120), (-0.062, 0.215, 0.070)], 6, 0.024, 0.030, 0.030)


def _fiore():
    """fiore a otto petali in mezzo all'abaco."""
    q = [("u", (0, 0, 0.02), (0.075, 0.070, 0.040)), ("u", (0, 0, 0.062), (0.028, 0.028, 0.024))]
    q += [("u", (0.066 * math.cos(a), 0.062 * math.sin(a), 0.034), (0.034, 0.034, 0.024)) for a in (math.pi / 4 * k for k in range(8))]
    return scultura.scolpisci("nsc_fiore", q, 0.0110, 340, 1)


def _pendente():
    """mazzetto di foglie e bacche fra le due volute."""
    rng = np.random.default_rng(3)
    q = [("u", (0, 0, 0.0), (0.11, 0.10, 0.045))]
    q += [("u", (rng.uniform(-0.10, 0.10), rng.uniform(-0.09, 0.09), rng.uniform(0.03, 0.06)), (0.030, 0.030, 0.026)) for _ in range(13)]
    return scultura.scolpisci("nsc_pendente", q, 0.0120, 330, 1)


def _testa():
    """testina di putto fra le volute dei capitelli alti."""
    q = [("u", (0, 0.0, 0.03), (0.070, 0.088, 0.070)), ("u", (0, 0.055, 0.030), (0.082, 0.058, 0.066)), ("u", (0, -0.010, 0.100), (0.014, 0.022, 0.014)), ("u", (0, -0.05, 0.085), (0.028, 0.012, 0.014))]
    for s in LAT:
        q += [("u", (s * 0.030, 0.012, 0.088), (0.014, 0.009, 0.010)), ("u", (s * 0.036, -0.030, 0.074), (0.026, 0.022, 0.020))]
        q += filo([(s * 0.04, -0.08, 0.02), (s * 0.12, -0.11, 0.04), (s * 0.19, -0.05, 0.04), (s * 0.20, 0.03, 0.02)], 0.034, 0.018)
    return scultura.scolpisci("nsc_testa", q, 0.0120, 460, 1)


def _voluta(mat, x, z, r, s, d0, d1):
    o = F.fini(mat)
    scultura.chiocciola(o, x, z, r, d0, d1, s, 1.75, 0.28)
    disco(o, x, z, r * 0.82, d0, d1 - 0.035, 14)
    disco(o, x, z, r * 0.18, d0, d1 + 0.012, 8)
    disco("_lontano", x, z, r, d0, d1 - 0.02, 8)
    scultura._LONTANO.append((mat, *kit.parts.pop("_lontano")))


def _abaco(mat, x0, x1, d, z0, z1, corni, forte):
    """abaco incavato in pianta: i corni sporgono sopra le volute. corni = (sinistro, destro)."""
    c, w, n = (x0 + x1) / 2, (x1 - x0) / 2, 8
    a, b = (x0 - 0.10 if corni[0] else x0 - 0.02), (x1 + 0.10 if corni[1] else x1 + 0.02)
    for e, za, zb in ((0.0, z0 + 0.40 * (z1 - z0), z1), (0.030, z0, z0 + 0.42 * (z1 - z0))):
        p = [(a + e, d - 0.06), (a + e, d + (forte - 0.035 if corni[0] else 0.10))]
        for k in range(n + 1):
            x = a + e + 0.075 + (b - a - 2 * e - 0.15) * k / n
            u = (x - c) / w
            p.append((x, d + 0.10 + (forte - 0.10) * (abs(u) ** 2.2 if corni[0 if u < 0 else 1] else 0.0) * 0.92 - e))
        p += [(b - e, d + (forte - 0.035 if corni[1] else 0.10)), (b - e, d - 0.06)]
        lastra(F.fini(mat), p[::-1], za, zb)
    _semplice(mat, a, b, z0, z1, d - 0.05, d + forte * 0.72)


def capitello(mat, x0, x1, d, z0, z1, corni=(1, 1), basso=True, seme=0):
    """capitello composito di una lesena fra x0 e x1 (sinistra, destra di chi guarda) al filo d; corni = dove stanno le volute."""
    h, w = z1 - z0, x1 - x0
    box(mat, x0 + 0.004, x1 - 0.004, z0, z1 - 0.09 * h, d - 0.06, d + 0.022)
    _abaco(mat, x0, x1, d, z1 - 0.105 * h, z1, corni, 0.36 if basso else 0.30)
    r = 0.148 * h if basso else 0.20 * h
    zv = z1 - 0.105 * h - r * 1.02
    for lato_, s in ((0, -1), (1, 1)):
        if not corni[lato_]:
            continue
        x = (x0 - 0.005) if s < 0 else (x1 + 0.005)
        _voluta(mat, x, zv, r, -s, d - 0.02, d + 0.27 if basso else d + 0.22)
        rilievo(mat, _fogliona, 60, x - s * 0.02, zv - r * 1.75, d + 0.02, 0.94 if basso else 0.80, s)
    if basso:
        n = max(2, round(w / 0.185))
        for k in range(n):
            rilievo(mat, _foglia, 14, x0 + w * (k + 0.5) / n, z0 + 0.01, d + 0.015, w / n / 0.150, 1)
        for k in range(1, n):
            rilievo(mat, _foglia, 0, x0 + w * k / n, z0 + 0.06, d + 0.004, w / n / 0.150, 1)
    if corni == (1, 1):
        rilievo(mat, _fiore, 30, (x0 + x1) / 2, z1 - 0.06 * h, d + 0.12, 1.0 if basso else 0.8, 1 if seme % 2 else -1)
        rilievo(mat, _lingua, 0, (x0 + x1) / 2 + (0.03 if seme % 2 else -0.03), z1 - 0.02 * h, d + 0.10, 0.85 if basso else 0.70, 1, 0.18 if seme % 2 else -0.18)
        rilievo(mat, _pendente if basso else _testa, 44, (x0 + x1) / 2, zv - (0.07 if basso else 0.02), d + 0.04, 1.0, 1)


def capitelli():
    for s in LAT:
        zb, za = (7.43, 8.31), (14.70, 15.27)
        for a, b, d, co in ((2.10, 2.47, 0.10, (1, 0)), (3.25, 3.66, 0.10, (0, 1)), (2.47, 3.25, 0.24, (1, 1)), (5.52, W, 0.14, (1, 1))):
            capitello(OR, *tra(s, a, b), d, *zb, co if s > 0 else co[::-1], True, s)
        for a, b, d, co in ((2.46, 2.72, 0.08, (1, 0)), (3.34, 3.60, 0.08, (0, 1)), (2.72, 3.34, 0.165, (1, 1)), (5.70, W, 0.08, (1, 1))):
            capitello(OA, *tra(s, a, b), d, *za, co if s > 0 else co[::-1], False, s)
        # i lati che si vedono dalla via
        p, q = ((W, 0.14), (W, -0.62)) if s > 0 else ((-W, -0.62), (-W, 0.14))
        with ldn.lato(p, q) as m:
            capitello(OR, -m, m, 0.0, *zb, (1, 0) if s > 0 else (0, 1), True, 1)
        for d0, d1, co in ((0.08, -0.54, (1, 1)), (-0.84, DF, (1, 0))):
            p, q = ((W, d0), (W, d1)) if s > 0 else ((-W, d1), (-W, d0))
            with ldn.lato(p, q) as m:
                capitello(OA, -m, m, 0.0, *za, co if s > 0 else co[::-1], False, 1)


# ---- festoni e stemmi --------------------------------------------------------------------------------------------------------------------------------------
def _putto():
    """bambino paffuto seduto sul festone, voltato verso il mezzo (a sinistra), una mano alla voluta; z = 0 dove siede."""
    q = [("u", (0, 0.315, 0.130), (0.064, 0.076, 0.070)), ("u", (0.006, 0.345, 0.115), (0.074, 0.058, 0.074)), ("u", (-0.018, 0.300, 0.200), (0.016, 0.020, 0.016)), ("u", (-0.040, 0.285, 0.178), (0.026, 0.024, 0.022)), ("u", (0.024, 0.283, 0.180), (0.026, 0.024, 0.022))]
    q += [("u", (0.010, 0.165, 0.092), (0.082, 0.098, 0.072), 0.12), ("u", (0.0, 0.095, 0.118), (0.078, 0.070, 0.072)), ("u", (0.012, 0.030, 0.085), (0.098, 0.066, 0.080))]
    q += filo([(0.070, 0.225, 0.100), (0.135, 0.140, 0.115), (0.140, 0.045, 0.125), (0.105, 0.010, 0.135)], 0.041, 0.028) + filo([(-0.062, 0.225, 0.110), (-0.140, 0.245, 0.130), (-0.205, 0.330, 0.115)], 0.041, 0.028)
    q += filo([(0.045, 0.015, 0.130), (0.062, -0.020, 0.205), (0.066, -0.110, 0.205), (0.050, -0.165, 0.190)], 0.058, 0.032) + filo([(-0.045, 0.015, 0.130), (-0.090, -0.010, 0.200), (-0.115, -0.105, 0.190), (-0.140, -0.150, 0.185)], 0.058, 0.032)
    return scultura.scolpisci("nsc_putto", q, 0.0110, 1500, 1)


def _drappo():
    return F.drappo("nsc_drappo", [(0.09, 0.40), (0.24, 0.27), (0.43, 0.20), (0.62, 0.28), (0.80, 0.52)], [(0.07, 0.20), (0.22, 0.00), (0.42, -0.08), (0.64, 0.05), (0.82, 0.34)], 6, 0.022, 0.085, 13)


def _lembo():
    """il capo del panno che scende accanto alla frutta."""
    return F.drappo("nsc_lembo", [(0.06, 0.36), (0.075, 0.18), (0.095, -0.02)], [(0.15, 0.34), (0.19, 0.16), (0.245, 0.03)], 3, 0.018, 0.050, 5)


def _lingua():
    """fogliolina che sale davanti all'abaco."""
    return F.acanto("nsc_lingua", [(-0.02, 0.030, 0.040), (0.050, 0.052, 0.050), (0.115, 0.070, 0.042), (0.160, 0.092, 0.026), (0.165, 0.118, 0.012)], 2, 0.012, 0.016)


def _frutta():
    """il mazzo di frutta in mezzo al festone; z = 0 dove pende l'ultimo grano."""
    q, rng = [], np.random.default_rng(6)
    for z, n, r in ((0.275, 5, 0.110), (0.218, 6, 0.130), (0.160, 5, 0.118), (0.102, 4, 0.088), (0.050, 3, 0.055), (0.0, 2, 0.024)):
        q += [("u", (-r + 2 * r * k / (n - 1) + rng.uniform(-0.007, 0.007), z, 0.128 - 0.055 * abs(2 * k / (n - 1) - 1)), (0.031, 0.031, 0.033)) for k in range(n)]
    q += [("u", (0, 0.16, 0.05), (0.11, 0.15, 0.055)), ("b", (0, 0.44, 0.0), (0.20, 0.17, 0.035)), ("u", (0, 0.38, 0.04), (0.11, 0.07, 0.05))]
    return scultura.scolpisci("nsc_frutta", q, 0.0110, 1500, 1)


def _stemma():
    """cartiglio: ovale con l'orlo di perle e il fiore a croce, volute in cima, cornucopie ai lati; z = 0 sopra la cornicetta."""
    q = [("u", (0, 0.335, 0.0), (0.262, 0.240, 0.050)), ("b", (0, 0.45, -0.02), (0.30, 0.44, 0.03))]
    ov = lambda r, d, n: [(0.245 * r * math.cos(t), 0.335 + 0.225 * r * math.sin(t), d) for t in (2 * math.pi * k / n for k in range(n + 1))]           # noqa: E731
    q += filo(ov(1.10, 0.035, 28), 0.028) + [("u", p, (0.017, 0.017, 0.016)) for p in ov(0.96, 0.060, 34)[:-1]]
    for k in range(8):
        a, l = math.pi / 4 * k, 0.150 if k % 2 == 0 else 0.095
        q += filo([(0.03 * math.cos(a), 0.335 + 0.03 * math.sin(a), 0.058), (l * math.cos(a), 0.335 + l * 0.92 * math.sin(a), 0.060)], 0.013, 0.022)
    q += [("u", (0, 0.335, 0.065), (0.030, 0.030, 0.020))]
    for s in LAT:
        for p, a, b in (([(0.045, 0.60, 0.05), (0.075, 0.74, 0.075), (0.150, 0.86, 0.09), (0.255, 0.895, 0.09), (0.325, 0.825, 0.09), (0.305, 0.735, 0.09), (0.235, 0.735, 0.09), (0.225, 0.790, 0.09)], 0.034, 0.030),
                        ([(0.115, 0.60, 0.05), (0.150, 0.70, 0.07), (0.215, 0.655, 0.08), (0.30, 0.62, 0.07)], 0.030, 0.020), ([(0.02, 0.92, 0.05), (0.085, 1.000, 0.07), (0.165, 0.985, 0.08), (0.205, 0.930, 0.07)], 0.032, 0.022),
                        ([(0.335, 0.80, 0.04), (0.370, 0.67, 0.065), (0.350, 0.55, 0.07), (0.395, 0.47, 0.07), (0.455, 0.50, 0.07), (0.440, 0.56, 0.07)], 0.030, 0.024), ([(0.345, 0.60, 0.04), (0.430, 0.64, 0.06), (0.470, 0.585, 0.05)], 0.028, 0.018),
                        ([(0.335, 0.44, 0.04), (0.350, 0.30, 0.06), (0.310, 0.16, 0.07), (0.360, 0.075, 0.08), (0.460, 0.070, 0.09), (0.520, 0.130, 0.09)], 0.034, 0.036), ([(0.300, 0.10, 0.05), (0.20, 0.055, 0.07), (0.10, 0.075, 0.05)], 0.034, 0.022)):
            q += filo(curva([(s * x, z, d) for x, z, d in p], 0.05), a, b)
        q += [("u", (s * 0.445, 0.155, 0.055), (0.095, 0.080, 0.060)), ("u", (s * 0.245, 0.815, 0.06), (0.075, 0.075, 0.045))]           # la coppa coi fiori, il ricciolo pieno
        q += [("u", (s * x, z, 0.09), (0.036, 0.034, 0.034)) for x, z in ((0.40, 0.245), (0.47, 0.265), (0.545, 0.225), (0.585, 0.155), (0.560, 0.085), (0.505, 0.185))]
        q += filo([(s * 0.55, 0.24, 0.05), (s * 0.625, 0.285, 0.055), (s * 0.660, 0.245, 0.04)], 0.026, 0.014)
    for k in range(5):
        a = math.radians(30 + 30 * k)
        q += [("c", (0.03 * math.cos(a), 0.70 + 0.03 * math.sin(a), 0.055), (0.085 * math.cos(a), 0.71 + 0.125 * math.sin(a), 0.075), 0.016, 0.026)]
    return scultura.scolpisci("nsc_stemma", q, 0.0120, 5200, 1)


def _ghirlanda():
    """festone di fiori e frutta sotto le nicchie alte: due rosette ai capi, il pendaglio in mezzo; z = 0 sotto il davanzale."""
    rng = np.random.default_rng(12)
    q = [("b", (0, -0.13, -0.01), (0.56, 0.14, 0.030)), ("b", (0, -0.26, -0.01), (0.40, 0.10, 0.030))]
    for s in LAT:
        g = curva([(s * 0.52, -0.14, 0.04), (s * 0.40, -0.30, 0.06), (s * 0.21, -0.36, 0.07), (s * 0.05, -0.25, 0.06)], 0.05)
        q += filo(g, 0.085)
        for x, z, d in g:
            q += [("u", (x + 0.072 * math.cos(a), z + 0.078 * math.sin(a), d + 0.055 + rng.uniform(-0.008, 0.018)), (rng.uniform(0.028, 0.040),) * 2 + (0.034,)) for a in (rng.uniform(0, 1) + 2.1 * k for k in range(3))]
            q += [("u", (x, z, d + 0.085), (0.032, 0.032, 0.030))]
        for c, z, r in ((s * 0.54, -0.13, 0.100), (0.0, -0.13, 0.100)):
            q += [("u", (c, z, 0.06), (r, r, 0.05)), ("u", (c, z, 0.112), (r * 0.34, r * 0.34, 0.030))] + [("u", (c + r * 0.74 * math.cos(a), z + r * 0.74 * math.sin(a), 0.086), (r * 0.34, r * 0.34, 0.034)) for a in (math.pi / 3 * k for k in range(6))]
        q += filo([(s * 0.23, -0.07, 0.05), (s * 0.31, -0.13, 0.07), (s * 0.38, -0.08, 0.05)], 0.040, 0.030)
        for k in range(3):                                   # i nastri che pendono
            q += filo([(s * (0.50 + 0.045 * k), -0.20, 0.03), (s * (0.53 + 0.050 * k), -0.33, 0.045), (s * (0.50 + 0.060 * k), -0.47 + 0.05 * k, 0.03)], 0.026, 0.014)
        q += filo([(s * 0.05, -0.42, 0.05), (s * 0.14, -0.50, 0.07), (s * 0.18, -0.60, 0.05)], 0.048, 0.022)
    q += [("u", (0.055 * math.cos(a) * w, -0.44 - 0.20 * h, 0.085), (0.036, 0.036, 0.034)) for h, w in ((0.0, 1.5), (0.35, 1.4), (0.7, 0.9), (1.0, 0.3)) for a in (0.3, 1.57, 2.8)]
    q += [("u", (0, -0.42, 0.05), (0.100, 0.090, 0.060)), ("u", (0, -0.54, 0.045), (0.085, 0.100, 0.050))]
    return scultura.scolpisci("nsc_ghirlanda", q, 0.0125, 5200, 1)


def ornamenti():
    for s in LAT:
        c = s * 4.60
        rilievo(OR, _frutta, 70, c, 7.64, 0.02, 1.0, s)
        for t in LAT:
            rilievo(OR, _drappo, 60, c, 7.66, 0.005, 1.0, t), rilievo(OR, _lembo, 0, c, 7.66, 0.055, 1.0, t)
            rilievo(OR, _putto, 80, c + t * 0.43, 7.885, 0.03, 0.92, t, -0.10 * t)
        for t in LAT:                                        # le due volute in cima al mazzo
            _voluta(OR, s * 4.60 + t * 0.105, 8.10, 0.105, -t, 0.03, 0.135)
        box(PO, s * 4.60 - 0.51, s * 4.60 + 0.51, 6.09, 7.20, -0.03, 0.022)
        rilievo(OR, _stemma, 460, s * 4.60, 6.115, 0.03, 1.0, s)
        rilievo(OA, _ghirlanda, 300, s * 4.60, 11.90, 0.02, 1.0, s)


# ---- nicchie ----------------------------------------------------------------------------------------------------------------------------------------------
def _spicchio():
    """fogliame consumato nell'angolo fra l'arco e la cornice della nicchia alta (0, 0 = angolo alto di fuori, verso destra e in giù)."""
    rng = np.random.default_rng(8)
    q = [("b", (-0.10, -0.16, 0.0), (0.09, 0.15, 0.016)), ("b", (-0.26, -0.07, 0.0), (0.18, 0.06, 0.016))]
    for _ in range(110):
        x, z = rng.uniform(-0.60, -0.02), rng.uniform(-0.50, -0.02)
        if math.hypot(x + 0.62, z + 0.88) > 0.53:
            q += [("u", (x, z, 0.012), (rng.uniform(0.024, 0.060), rng.uniform(0.020, 0.044), rng.uniform(0.020, 0.046)), rng.uniform(-1.5, 1.5))]
    return scultura.scolpisci("nsc_spicchio", q, 0.0115, 1300, 1)


def _striscia():
    """tratto di bordo scolpito e consumato, alto 40 cm."""
    rng = np.random.default_rng(18)
    q = [("b", (0, 0.20, 0.0), (0.050, 0.20, 0.012))]
    q += [("u", (rng.uniform(-0.035, 0.035), 0.012 + 0.0145 * k, 0.012), (rng.uniform(0.014, 0.026), rng.uniform(0.012, 0.022), rng.uniform(0.012, 0.024)), rng.uniform(-1, 1)) for k in range(27)]
    return scultura.scolpisci("nsc_striscia", q, 0.0105, 330, 1)


def _otto(c, z, r, k=0.4142):
    """ottagono col lato in basso, apotema r."""
    return [(c + a * r, z + b * r) for a, b in ((-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k), (-1, -k))]


def nicchie():
    for s in LAT:
        c = s * XN
        # ordine basso: mostra con le orecchie, cornicetta, cappello coi dentelli, davanzale, ottagono
        g = arco(c, RN, NB[0], NB[1], 14)
        w, o = 0.62, 0.115
        fuori = [(c - w, NB[0] - 0.02), (c + w, NB[0] - 0.02), (c + w, 5.60), (c - w, 5.60)]
        solido(PO, fuori, [([(x, max(z, NB[0])) for x, z in arco(c, RN + 0.002, NB[0], NB[1], 14)], None)], -0.02, 0.055)
        anello(F.fini(PO), g, arco(c, RN + 0.075, NB[0], NB[1], 14), [(0, -0.05), (0, 0.075), (0.35, 0.095), (0.75, 0.085), (1, 0.050)])
        for t in LAT:
            for z0, z1 in ((4.50, 5.00), (3.17, 3.43)):
                box(PO, *sorted((c + t * (w - 0.02), c + t * (w + o))), z0, z1, -0.02, 0.055)
                box(F.fini(PO), *sorted((c + t * (w - 0.02), c + t * (w + o - 0.035))), z0 + 0.05, z1 - 0.04, 0.05, 0.080)
            box(F.fini(PO), *sorted((c + t * 0.535, c + t * 0.585)), NB[0] + 0.02, 5.42, 0.05, 0.075)
            box(PO, *sorted((c + t * 0.36, c + t * 0.52)), 5.60, 5.82, -0.02, 0.050)           # mensoline sotto il cappello
        _corsa_fini(PO, _tre(c, 0.585), [(.05, 5.45), (.075, 5.455), (.075, 5.49), (.095, 5.50), (.105, 5.54), (.130, 5.57), (.130, 5.60), (0, 5.63)], -0.05)
        _semplice(PO, c - 0.70, c + 0.70, 5.47, 5.62, -0.02, 0.12)
        box(PO, c - 0.56, c + 0.56, 5.58, 5.86, -0.02, 0.028)
        _corsa_fini(CO, _tre(c, 0.54), [(0, 5.78), (.035, 5.79), (.060, 5.83), (.060, 5.90), (.125, 5.905), (.160, 5.935), (.255, 5.94), (.255, 5.995), (.290, 6.02), (.300, 6.045)], -0.05)
        _semplice(CO, c - 0.80, c + 0.80, 5.86, 6.05, -0.02, 0.26)
        dentelli(F.fini(CO), _tre(c, 0.54), 0.055, 5.835, 5.895, 0.072, 0.60, 0.050)
        corsa(MF, _tre(c, 0.54), [(.285, 6.035), (.315, 6.04), (.320, 6.085), (0, 6.12)], -0.05)
        _rotte([(c - 0.83, 0.30), (c + 0.83, 0.30)], 6.085, 31 + s, 0.2, (0.015, 0.045), 0.2)
        corsa(PO, _tre(c, 0.62), [(0, 2.97), (.035, 2.985), (.055, 3.03), (.120, 3.06), (.145, 3.07), (.145, 3.135), (.120, 3.16), (-0.05, 3.165)], -0.05)
        anello(PO, _otto(c, 2.47, 0.355), _otto(c, 2.47, 0.475), [(0, -0.02), (0, 0.020), (0.22, 0.045), (0.55, 0.030), (0.80, 0.055), (1, 0.050), (1, -0.02)])
        prisma(PO, _otto(c, 2.47, 0.365), -0.03, 0.014)
        # ordine alto: cornice piatta coi rilievi mangiati dal sale, davanzale
        w = 0.655
        solido(CA, [(c - w, NA[0] - 0.02), (c + w, NA[0] - 0.02), (c + w, 14.88), (c - w, 14.88)], [([(x, max(z, NA[0])) for x, z in arco(c, RN + 0.002, NA[0], NA[1], 14)], None)], -0.02, 0.034)
        anello(CA, arco(c, RN + 0.115, NA[0], NA[1], 14), arco(c, RN + 0.150, NA[0], NA[1], 14), [(0, 0.02), (0, 0.055), (1, 0.055), (1, 0.02)])
        for t in LAT:
            box(CA, *sorted((c + t * (w - 0.045), c + t * w)), NA[0], 14.88, 0.02, 0.070)
            rilievo(OA, _spicchio, 40, c + t * 0.62, 14.84, 0.034, 1.0, t)
            for k in range(5):
                rilievo(OA, _striscia, 0, c + t * 0.480, NA[0] + 0.02 + 0.37 * k, 0.030, 0.92, t)
        _corsa_fini(CA, _tre(c, 0.52), [(0, 11.86), (.030, 11.87), (.050, 11.90), (.050, 11.945), (.105, 11.95), (.130, 11.965), (.215, 11.97), (.215, 12.045), (.240, 12.075), (.245, 12.115), (-0.05, 12.125)], -0.05)
        _semplice(CA, c - 0.75, c + 0.75, 11.92, 12.12, -0.02, 0.23)
        dentelli(F.fini(CA), _tre(c, 0.52), 0.045, 11.90, 11.94, 0.066, 0.60, 0.045)


# ---- portale ----------------------------------------------------------------------------------------------------------------------------------------------
def _intaglio():
    """fogliame fitto delle formelle del portone: quadro di 20 x 50 cm, x e z dal centro."""
    q = [("b", (0, 0, -0.01), (0.092, 0.242, 0.010))]
    for s in LAT:
        for z0, v in ((-0.20, 1), (0.02, 1), (0.20, -1), (-0.02, -1)):
            q += filo(curva([(s * 0.010, z0, 0.004), (s * 0.060, z0 + v * 0.030, 0.012), (s * 0.075, z0 + v * 0.090, 0.014), (s * 0.035, z0 + v * 0.115, 0.014), (s * 0.028, z0 + v * 0.070, 0.012)], 0.03), 0.012, 0.010)
        q += [("u", (s * 0.045, z, 0.010), (0.016, 0.022, 0.012)) for z in (-0.13, 0.0, 0.13)]
    q += filo([(0, -0.225, 0.006), (0.006, 0.0, 0.012), (0, 0.225, 0.006)], 0.011) + [("u", (0, z, 0.012), (0.024, 0.026, 0.014)) for z in (-0.215, 0.0, 0.215)]
    return scultura.scolpisci("nsc_intaglio", q, 0.0090, 520, 0)


def _rosone():
    """fiore delle formelle basse."""
    q = [("b", (0, 0, -0.01), (0.082, 0.082, 0.010)), ("u", (0, 0, 0.012), (0.020, 0.020, 0.014))]
    q += [("u", (0.045 * math.cos(a), 0.045 * math.sin(a), 0.006), (0.025, 0.025, 0.012)) for a in (math.pi / 4 * k for k in range(8))]
    return scultura.scolpisci("nsc_rosone", q, 0.0090, 170, 0)


RIGHE = [(0.63, 1.18, 1), (1.23, 1.49, 0), (1.57, 2.12, 1), (2.19, 2.505, 0), (2.59, 3.11, 1), (3.16, 3.475, 0), (3.55, 4.20, 1)]
COLONNE = [(0.030, 0.335), (0.335, 0.770), (0.770, 1.075)]


def porta():
    box(BU, -WD - 0.02, WD + 0.02, 0.05, ZD + 0.02, DP - 0.16, DP - 0.10)
    for s in LAT:
        x0, x1 = tra(s, 0.006, WD + 0.01)
        box(PT, x0, x1, ZS + 0.01, 4.245, DP - 0.09, DP)
        box(PT, *tra(s, 0.02, 1.09), ZS + 0.03, 0.575, DP - 0.02, DP + 0.022)
        for z0, z1, alta in RIGHE:
            box(PT, x0, x1, z0 - 0.047, z0 - 0.008, DP - 0.02, DP + 0.030)
            for a, b in COLONNE:
                xa, xb = tra(s, a + 0.018, b - 0.018)
                za, zb = z0 + 0.012, z1 - 0.012
                e = 0.062
                anello(PT, rett(xa + e, xb - e, za + e, zb - e), rett(xa, xb, za, zb), [(0, 0.004 + DP), (0.35, 0.020 + DP), (0.80, 0.050 + DP), (1, 0.050 + DP), (1, DP - 0.01)])
                w, h = (xb - xa) / 2 - e, (zb - za) / 2 - e
                nome, kw, kh = (_intaglio, w / 0.092, h / 0.242) if alta else (_rosone, w / 0.082, h / 0.082)
                v, q = nome()
                kit.add(FV, [kit.P((xa + xb) / 2 + x * kw, (za + zb) / 2 + z * kh, DP + 0.012 + d) for x, z, d in v], q)
                _semplice(PT, xa + e, xb - e, za + e, zb - e, DP - 0.01, DP + 0.012)
        box(PT, x0, x1, 4.20, 4.245, DP - 0.02, DP + 0.040)
    box(PT, -WD - 0.01, WD + 0.01, 4.24, ZD + 0.01, DP - 0.09, DP - 0.045)                 # la fascia sopra i battenti, in un pezzo solo
    box(PT, -0.030, 0.030, ZS + 0.01, 4.245, DP - 0.02, DP + 0.045)                        # battuta fra i due battenti


FV = "nsc_formelle"


def portale():
    # mostra: gola larga sugli stipiti, orecchie in alto, il piede liscio
    ze = 4.22
    de = [(WD, 0.80), (WD, ze), (WD, ze + 0.02), (WD, ZD), (-WD, ZD), (-WD, ze + 0.02), (-WD, ze), (-WD, 0.80)]
    fu = [(1.44, 0.80), (1.44, ze), (1.55, ze + 0.02), (1.55, 4.99), (-1.55, 4.99), (-1.55, ze + 0.02), (-1.44, ze), (-1.44, 0.80)]
    fascia(F.fini(PO), de, fu, [(0, DP - 0.02), (0, 0.020), (0.16, 0.026), (0.20, 0.046), (0.42, 0.050), (0.47, 0.072), (0.58, 0.078), (0.64, 0.100), (0.86, 0.105), (0.92, 0.080), (1.0, 0.080), (1.0, 0.0)])
    g = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(de, fu)] for t, d in ((0, DP - 0.02), (0, 0.03), (1.0, 0.09), (1.0, 0.0))]
    scultura._LONTANO.append((PO, [kit.P(*p) for r in g for p in r], [[(j + 1) * 8 + i, (j + 1) * 8 + i + 1, j * 8 + i + 1, j * 8 + i] for j in range(3) for i in range(7)]))
    for s in LAT:
        box(PO, *tra(s, WD, 1.48), FONDO, 0.80, DP - 0.02, 0.095)
        box(PO, *tra(s, 1.30, 1.50), 4.99, 5.27, -0.02, 0.075)                              # mensole lisce ai capi del fregio
    # fascia a gola sopra l'architrave, fregio, cappello coi dentelli
    _corsa_fini(PO, _tre(0.0, 0.84), [(.05, 4.62), (.095, 4.64), (.095, 4.70), (.120, 4.715), (.120, 4.775), (.150, 4.80), (.180, 4.86), (.200, 4.875), (.200, 4.94), (0, 4.975)], -0.02)
    _semplice(PO, -1.0, 1.0, 4.68, 4.95, -0.02, 0.18)
    box(PO, -1.50, 1.50, 4.95, 5.30, -0.02, 0.040)
    _corsa_fini(CO, _tre(0.0, 1.36), [(.03, 5.25), (.055, 5.265), (.085, 5.315), (.085, 5.41), (.150, 5.415), (.190, 5.445), (.320, 5.45), (.330, 5.44), (.350, 5.44), (.350, 5.545), (.380, 5.575), (.400, 5.615)], -0.05)
    _semplice(CO, -1.72, 1.72, 5.36, 5.62, -0.02, 0.36)
    dentelli(F.fini(CO), _tre(0.0, 1.36), 0.080, 5.325, 5.400, 0.082, 0.60, 0.055)
    corsa(MF, _tre(0.0, 1.36), [(.385, 5.605), (.420, 5.61), (.420, 5.675), (0, 5.74)], -0.05)
    _rotte([(-1.77, 0.41), (1.77, 0.41)], 5.675, 44, 0.3, (0.012, 0.05), 0.12)
    # arco di scarico nella muratura
    for k in range(11):
        a, b = (math.radians(58.0 + 64.0 * (k + e) / 11) for e in (0.03, 0.97))
        prisma(MU, [(q * math.cos(t), 4.33 + q * math.sin(t)) for q, t in ((1.80, b), (1.80, a), (2.05, a), (2.05, b))], -0.01, 0.006)
    porta()


# ---- finestrone -------------------------------------------------------------------------------------------------------------------------------------------
def _testina():
    """testa in chiave al finestrone, con la conchiglia sopra."""
    q = [("u", (0, 0.0, 0.05), (0.072, 0.095, 0.080)), ("u", (0, 0.065, 0.045), (0.088, 0.055, 0.078)), ("u", (0, -0.012, 0.130), (0.016, 0.026, 0.018)), ("u", (0, -0.060, 0.110), (0.032, 0.014, 0.016)), ("b", (0, 0.05, -0.05), (0.07, 0.14, 0.05))]
    for s in LAT:
        q += [("u", (s * 0.030, 0.014, 0.118), (0.016, 0.010, 0.010)), ("u", (s * 0.038, -0.034, 0.100), (0.028, 0.024, 0.022)), ("u", (s * 0.085, -0.02, 0.04), (0.034, 0.075, 0.045)), ("u", (s * 0.075, 0.125, 0.05), (0.045, 0.045, 0.040))]
    return scultura.scolpisci("nsc_testina", q + [("u", (0, 0.15, 0.06), (0.055, 0.060, 0.045))], 0.0120, 560, 1)


def _pennacchio():
    """ciuffo di foglie in cima al cappello del finestrone."""
    q = [("u", (0, 0.03, 0.0), (0.10, 0.05, 0.06))]
    for x, z, r in ((0.0, 0.30, 0.030), (-0.075, 0.23, 0.026), (0.075, 0.23, 0.026), (-0.125, 0.13, 0.026), (0.125, 0.13, 0.026)):
        q += filo([(x * 0.25, 0.02, 0.0), (x * 0.8, z * 0.65, 0.025), (x, z, 0.060)], 0.034, r * 0.7)
    return scultura.scolpisci("nsc_pennacchio", q, 0.0125, 380, 1)


def _mensolina():
    """mensolina di foglie sotto i capi del cappello."""
    q = [("u", (0, 0.05, 0.04), (0.105, 0.085, 0.085)), ("u", (0, -0.07, 0.03), (0.080, 0.080, 0.060)), ("u", (0, -0.17, 0.02), (0.045, 0.060, 0.035)), ("b", (0, 0.13, 0.05), (0.13, 0.020, 0.10))]
    for s in LAT:
        q += filo([(s * 0.02, -0.12, 0.05), (s * 0.085, -0.03, 0.085), (s * 0.115, 0.075, 0.10)], 0.030, 0.026)
    return scultura.scolpisci("nsc_mensolina", q, 0.0125, 360, 1)


def _bordo():
    """tratto di fregio a ovuli del finestrone, alto 24 cm."""
    q = [("b", (0, 0.12, 0.0), (0.030, 0.12, 0.010))]
    for k in range(3):
        z = 0.04 + 0.08 * k
        q += [("u", (0, z, 0.012), (0.024, 0.026, 0.020)), ("u", (-0.018, z + 0.040, 0.010), (0.012, 0.018, 0.014)), ("u", (0.018, z + 0.040, 0.010), (0.012, 0.018, 0.014))]
    return scultura.scolpisci("nsc_bordo", q, 0.0090, 120, 1)


def finestrone():
    g = arco(0.0, WF, FF, ZF, 20)
    prisma(VE, arco(0.0, WF + 0.03, FF - 0.02, ZF, 20), -0.20, -0.115)
    for x, w in ((0.0, 0.024), (-0.465, 0.009), (0.465, 0.009)):
        box(TL, x - w, x + w, FF, ZF + math.sqrt(WF * WF - x * x) - 0.005, -0.13, -0.085 if w > 0.02 else -0.105)
    for z, w in ((FF + 0.03, 0.03), (12.98, 0.026), (14.21, 0.026)):
        k = WF if z < ZF else math.sqrt(WF * WF - (z - ZF) ** 2)
        box(TL, -k, k, z - w, z + w, -0.13, -0.083)
    anello(TL, arco(0.0, WF - 0.045, FF + 0.04, ZF, 20), g, [(0, -0.13), (0, -0.088), (1, -0.088), (1, -0.13)])
    de, fu = [g[k] for k in range(len(g))], arco(0.0, 1.19, FF, ZF, 20)
    fascia(F.fini(PO), de, fu, [(0, -0.16), (0, 0.020), (0.20, 0.028), (0.24, 0.045), (0.50, 0.050), (0.55, 0.030), (0.86, 0.030), (0.90, 0.075), (1.0, 0.075), (1.0, 0.0)])
    r = [[(xa + (xb - xa) * t, za + (zb - za) * t, d) for (xa, za), (xb, zb) in zip(de, fu)] for t, d in ((0, -0.16), (0, 0.03), (1.0, 0.06), (1.0, 0.0))]
    n = len(de)
    scultura._LONTANO.append((PO, [kit.P(*p) for q in r for p in q], [[(j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1, j * n + i] for j in range(3) for i in range(n - 1)]))
    for s in LAT:                                            # ovuli sulla fascia di fuori
        for k in range(11):
            rilievo(PO, _bordo, 0, s * 1.112, FF + 0.02 + 0.24 * k, 0.028, 1.0, s)
        for k in range(6):
            a = math.radians(4 + 15 * k)
            rilievo(PO, _bordo, 0, s * 1.112 * math.cos(a), ZF + 1.112 * math.sin(a), 0.028, 1.0, s, s * a)
        rilievo(OA, _mensolina, 40, s * 1.20, 14.44, 0.03, 0.95, s)
        box(PO, *tra(s, 1.17, 1.33), 10.99, 14.30, -0.02, 0.022)
    corsa(PO, _tre(0.0, 1.19), [(0.0, 10.97), (.035, 10.98), (.055, 11.02), (.055, 11.18), (.085, 11.20), (.085, 11.265), (-0.10, 11.30)], -0.16)
    f = lambda o: [(0.985 + o, o), (0.985 + o, -0.05)]       # noqa: E731
    centina(CA, [(.030, 14.60), (.055, 14.615), (.070, 14.66), (.070, 14.735), (.130, 14.74), (.170, 14.775), (.280, 14.785), (.290, 14.775), (.310, 14.775), (.310, 14.905), (.340, 14.94), (.355, 14.985)], f, 13.8075, 1.5225, 14.91, 18)
    centina(MF, [(.340, 14.975), (.375, 14.98), (.380, 15.045), (0, 15.12)], f, 13.8075, 1.5225, 14.91, 18, False)
    a0 = math.asin((14.70 - 13.8075) / 1.3125)
    dadi_arco(F.fini(CA), 13.8075, 1.285, 1.340, a0, math.pi - a0, 0.070, 0.60, 0.05, 0.125)
    rilievo(OA, _testina, 90, 0.0, 14.90, 0.11, 1.05)
    rilievo(OA, _pennacchio, 50, 0.0, 15.43, 0.18, 1.0)
    for x in (-1.74, 1.72):                                  # i due fori di un vecchio ponteggio
        box(BU, x - 0.055, x + 0.055, 14.38, 14.62, -0.02, 0.004)


# ---- fastigio e pinnacoli ---------------------------------------------------------------------------------------------------------------------------------
def _lapide():
    """riquadro scolpito e del tutto consumato: gobbe di pietra."""
    rng = np.random.default_rng(21)
    q = [("b", (0, 0, 0.0), (0.47, 0.41, 0.020))]
    q += [("u", (rng.uniform(-0.43, 0.43), rng.uniform(-0.37, 0.37), 0.018), (rng.uniform(0.025, 0.075), rng.uniform(0.025, 0.070), rng.uniform(0.025, 0.075)), rng.uniform(-1, 1)) for _ in range(95)]
    return scultura.scolpisci("nsc_lapide", q, 0.0150, 2000, 1)


def _angolino():
    q = [("u", (0, 0, 0.0), (0.075, 0.075, 0.030)), ("u", (0, 0, 0.03), (0.028, 0.028, 0.02))] + [("u", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.018), (0.030, 0.030, 0.020)) for a in (math.pi / 2.5 * k for k in range(5))]
    return scultura.scolpisci("nsc_angolino", q, 0.0120, 200, 1)


def _specchiatura():
    """rilievo sul dado dei pinnacoli, consumato."""
    rng = np.random.default_rng(33)
    q = [("b", (0, 0, 0.0), (0.23, 0.55, 0.016))]
    q += [("u", (rng.uniform(-0.20, 0.20), rng.uniform(-0.50, 0.50), 0.014), (rng.uniform(0.025, 0.070), rng.uniform(0.025, 0.070), rng.uniform(0.025, 0.070)), rng.uniform(-1, 1)) for _ in range(60)]
    return scultura.scolpisci("nsc_specchiatura", q, 0.0140, 1300, 1)


def _pigna():
    """pinnacolo di destra: fiamma di foglie ondulate su un collo stretto; z = 0 alla base del collo, alto 1,22 m, tondo."""
    q = [("t", (0, -0.03, 0), (0, 0.06, 0), 0.17, 0.12), ("t", (0, 0.05, 0), (0, 0.14, 0), 0.11, 0.16), ("u", (0, 0.36, 0), (0.285, 0.225, 0.285)), ("c", (0, 0.50, 0), (0, 0.86, 0), 0.185, 0.085), ("c", (0, 0.84, 0), (0, 1.16, 0), 0.085, 0.024)]
    for k in range(9):
        a, p = 2 * math.pi * k / 9, []
        for z, r in ((0.15, 0.17), (0.26, 0.275), (0.40, 0.290), (0.54, 0.225), (0.70, 0.155), (0.90, 0.090), (1.10, 0.045)):
            t = a + 0.55 * z
            p.append((r * math.cos(t), z, r * math.sin(t)))
        q += filo(p, 0.045, 0.016)
        t = a + 0.30
        q += [("u", (0.265 * math.cos(t), 0.42, 0.265 * math.sin(t)), (0.055, 0.065, 0.055)), ("u", (0.245 * math.cos(t), 0.27, 0.245 * math.sin(t)), (0.045, 0.045, 0.045))]
    return scultura.scolpisci("nsc_pigna", q, 0.0190, 2400, 1)


def _moncone():
    """pinnacolo di sinistra, rotto: resta la base a due riccioli con le foglie."""
    rng = np.random.default_rng(5)
    q = [("b", (0, 0.05, 0), (0.30, 0.07, 0.24)), ("b", (0, 0.24, 0), (0.24, 0.18, 0.18)), ("u", (-0.08, 0.50, 0), (0.15, 0.16, 0.15)), ("u", (0.08, 0.44, 0.02), (0.12, 0.10, 0.13)), ("u", (-0.12, 0.60, 0.0), (0.06, 0.08, 0.07))]
    q += filo([(-0.24, 0.20, 0.10), (0.0, 0.30, 0.16), (0.10, 0.44, 0.12)], 0.06, 0.04) + [("u", (0.0, 0.52, 0.06), (0.17, 0.10, 0.14), 0.5)]
    q += [("u", (rng.uniform(-0.2, 0.2), rng.uniform(0.36, 0.56), rng.uniform(-0.12, 0.14)), (0.05, 0.05, 0.05)) for _ in range(9)]
    return scultura.scolpisci("nsc_moncone", q, 0.0190, 1700, 1)


def fastigio():
    # muro: il profilo segue la cornice; l'oculo passa da parte a parte
    zz = lambda z: AR + z - AQ                               # noqa: E731  (raggio dell'arco alla quota z del profilo)
    def sagoma(x, z, e=0.0):
        r = zz(z)
        a = math.asin((z - AZ) / r)
        return [(-x, 16.15), (x, 16.15), (x, z), (r * math.cos(a) + e, z)] + [(r * math.cos(t), AZ + r * math.sin(t)) for t in (a + (math.pi - 2 * a) * k / 24 for k in range(1, 24))] + [(-r * math.cos(a) - e, z), (-x, z)]
    solido(MA, sagoma(3.90, 19.12), [([(RO * math.cos(t), OC + RO * math.sin(t)) for t in (2 * math.pi * k / 24 for k in range(24))], None)], -0.55, 0.0)
    prisma(MA, sagoma(3.90, 19.12), -0.92, -0.54)
    disco(VE, 0.0, OC, RO + 0.03, -0.53, -0.46, 24)
    for t in (-0.16, 0.16):                                  # i ferri della vetrata
        k = math.sqrt(RO * RO - t * t)
        box(TL, t - 0.012, t + 0.012, OC - k, OC + k, -0.47, -0.44), box(TL, -k, k, OC + t - 0.012, OC + t + 0.012, -0.47, -0.44)
    for s in LAT:
        box(MA, *tra(s, 2.70, 3.30), 16.30, 18.62, -0.03, 0.08)
        prisma(MA, [(s * x, z) for x, z in ((3.85, 16.2), (4.42, 16.2), (4.30, 16.65), (4.14, 17.15), (4.02, 17.70), (3.94, 18.25), (3.85, 18.4))][::s], -0.80, -0.06)
    # cornice: orizzontale ai lati e ad arco nel mezzo
    f = lambda o: [(3.30 + o, 0.08 + o), (3.30 + o, o), (3.90 + o, o), (3.90 + o, -0.92)]    # noqa: E731
    centina(CA, [(0, 18.53), (.030, 18.54), (.045, 18.60), (.085, 18.65), (.105, 18.66), (.105, 18.815), (.190, 18.825), (.225, 18.855), (.300, 18.862), (.305, 18.852), (.345, 18.852), (.345, 18.955)], f, AZ, AR, AQ, 24, tol=0.05)
    centina(MF, [(.330, 18.945), (.365, 18.952), (.380, 19.00), (.410, 19.04), (.420, 19.08), (.420, 19.15), (0, 19.26)], f, AZ, AR, AQ, 24, False)
    dadi_arco(F.fini(CA), AZ, zz(18.67), zz(18.805), math.asin((18.67 - AZ) / zz(18.67)) + 0.02, math.pi - math.asin((18.67 - AZ) / zz(18.67)) - 0.02, 0.120, 0.60, 0.17, 0.265)
    for s in LAT:
        dentelli(F.fini(CA), lato([(2.28, 0.08), (3.30, 0.08), (3.30, 0.0), (3.90, 0.0), (3.90, -0.9)], s), 0.10, 18.67, 18.805, 0.120, 0.60, 0.085)
        _rotte(lato([(2.42, 0.49), (3.70, 0.49)], s), 19.15, 50 + s), _rotte(lato([(3.74, 0.41), (4.30, 0.41)], s), 19.15, 60 + s)
    rng = np.random.default_rng(71)
    a, r = 0.62, zz(19.15)
    while a < math.pi - 0.62:                                # le lastre sull'arco, disuguali
        b = min(math.pi - 0.60, a + rng.uniform(0.10, 0.20))
        if rng.random() > 0.15:
            h = rng.uniform(0.02, 0.085)
            prisma(MF, [(q * math.cos(t), AZ + q * math.sin(t)) for q, t in ((r - 0.03, b - 0.003), (r - 0.03, a + 0.003), (r + h, a + 0.006), (r + h * 0.9, b - 0.006))], 0.10, 0.49 - rng.uniform(0, 0.04))
        a = b
    # oculo nella sua lastra, con la cornice tonda; sopra il riquadro consumato
    solido(PO, rett(-0.74, 0.74, 17.13, 18.80), [([(RO * math.cos(t), OC + RO * math.sin(t)) for t in (2 * math.pi * k / 24 for k in range(24))], None)], -0.02, 0.030)
    q = [(math.cos(t), math.sin(t)) for t in (2 * math.pi * k / 28 for k in range(28))]
    ce = lambda r_: [(r_ * x, OC + r_ * z) for x, z in q]    # noqa: E731
    anello(F.fini(PO), ce(RO), ce(0.645), [(0, -0.20), (0, 0.065), (0.12, 0.085), (0.30, 0.090), (0.38, 0.115), (0.62, 0.130), (0.82, 0.115), (0.92, 0.070), (1.0, 0.060), (1.0, 0.0)])
    anello("_lontano", [ce(RO)[k] for k in range(0, 28, 2)], [ce(0.645)[k] for k in range(0, 28, 2)], [(0, -0.20), (0, 0.08), (0.6, 0.12), (1.0, 0.03)])
    _lontano(PO)
    for s in LAT:
        rilievo(OA, _angolino, 0, s * 0.625, 18.68, 0.03)
    rilievo(OA, _lapide, 60, 0.0, 19.50, 0.01)
    # pinnacoli sugli spigoli: dado col rilievo, cornicetta, voluta verso il mezzo
    for s in LAT:
        c, dc = s * 5.93, -0.20
        box(MA, c - 0.325, c + 0.325, 16.25, 18.06, dc - 0.27, dc + 0.27)
        anello(CA, rett(c - 0.24, c + 0.24, 16.72, 17.92), rett(c - 0.325, c + 0.325, 16.62, 18.02), [(0, dc + 0.26), (0, dc + 0.30), (1, dc + 0.30), (1, dc + 0.26)])
        rilievo(OA, _specchiatura, 0, c, 17.32, dc + 0.265)
        p = [(c - 0.325, dc + 0.27), (c + 0.325, dc + 0.27), (c + 0.325, dc - 0.27), (c - 0.325, dc - 0.27), (c - 0.325, dc + 0.27)]
        corsa(CA, [(c - 0.325, dc - 0.27), *p[0:3], (c - 0.325, dc - 0.27)], [(0, 18.02), (.03, 18.03), (.05, 18.08), (.09, 18.11), (.09, 18.18), (0, 18.22)], -0.30)
        box(MF, c - 0.36, c + 0.36, 18.15, 18.215, dc - 0.31, dc + 0.31)
        m = curva([(5.62, 17.62), (5.44, 17.52), (5.36, 17.30), (5.30, 17.02), (5.10, 16.74), (4.94, 16.42)], 0.10)
        prisma(MA, [(s * x, z) for x, z in [(5.62, 16.30), (4.94, 16.30)][::-1] + [(5.62, 17.62)] + m[1:]][::s], dc - 0.16, dc + 0.16)
        if s > 0:
            rilievo(OA, _pigna, 170, c, 18.21, dc)
        else:
            rilievo(OA, _moncone, 150, c, 18.21, dc)
            for x, z, r, t in ((-0.13, 0.42, 0.135, 1), (0.17, 0.25, 0.120, -1)):
                _voluta(OA, c + x, 18.21 + z, r, t, dc + 0.10, dc + 0.245)
                disco(F.fini(OA), c + x, 18.21 + z, r, dc - 0.21, dc + 0.10, 16)


# ---- gradini, corrimano, erba -----------------------------------------------------------------------------------------------------------------------------
GRAD = [(2.80, 1.72), (2.40, 1.35)]


def _mezza(a, b, n=26):
    return [(-a * math.cos(math.pi * k / n), b * math.sin(math.pi * k / n)) for k in range(n + 1)]


def gradini():
    for i, (a, b) in enumerate(GRAD):
        z = ZS / 2 * (i + 1)
        pl = _mezza(a, b)
        pl = [(pl[0][0], -0.02)] + pl[1:-1] + [(pl[-1][0], -0.02)]
        corsa(GR, pl, [(-0.03, FONDO if i == 0 else z - 0.16), (-0.03, z - 0.065), (-0.008, z - 0.055), (0.0, z - 0.035), (-0.006, z - 0.012), (-0.025, z)], -0.10)
        lastra(GR, scultura.scosta(pl, -0.06), FONDO if i == 0 else z - 0.16, z - 0.001)
    box(GR, -WD, WD, 0.05, ZS + 0.012, DP - 0.12, 0.02)
    for s in LAT:                                            # corrimano di ferro ai lati della porta
        x, d = s * 1.55, 0.30
        v = [kit.P(x + r * math.cos(t), z, d + r * math.sin(t)) for z, r in ((ZS - 0.01, 0.135), (ZS + 0.02, 0.135), (0.56, 0.045)) for t in (math.pi / 4 * k for k in range(8))]
        kit.add(FE, v, [[8 * j + k, 8 * j + 8 + k, 8 * j + 8 + (k + 1) % 8, 8 * j + (k + 1) % 8] for j in range(2) for k in range(8)] + [list(range(16, 24))[::-1]])
        tube(FE, (x, 0.50, d), (x, 1.17, d), 0.024, 0.020, 8)
        p = [(s * 1.28, 1.265, d), (s * 2.62, 0.71, d), (s * 2.72, 0.62, d), (s * 2.745, 0.50, d), (s * 2.70, 0.40, d), (s * 2.62, 0.375, d), (s * 2.57, 0.43, d)]
        for a, b in zip(p, p[1:]):
            tube(FE, a, b, 0.019, 0.019, 6)
        disco(FE, p[0][0], p[0][1], 0.030, d - 0.03, d + 0.03, 8)
        tube(FE, (s * 2.44, 0.10, d), (s * 2.44, 0.785, d), 0.017, 0.017, 6)


def erba():
    """il ciuffo secco cresciuto sul cornicione, a sinistra del finestrone, e qualche filo altrove."""
    rng = np.random.default_rng(4)
    for x0, d0, z0, n, h in ((-1.72, 0.42, 10.17, 46, 0.80), (0.95, 0.36, 10.17, 10, 0.28), (-4.30, 0.38, 10.17, 14, 0.36), (3.05, 0.55, 10.17, 9, 0.24), (5.05, 0.30, 16.35, 10, 0.26), (-4.75, 0.28, 16.35, 12, 0.30)):
        for _ in range(n):
            x, d, l = x0 + rng.normal(0, 0.13), d0 + rng.uniform(-0.08, 0.06), h * rng.uniform(0.45, 1.0)
            dx, dd = rng.normal(0.10, 0.28) * l, rng.uniform(-0.10, 0.25) * l
            foglia(ER, (x, z0 - 0.03, d), (x + dx, z0 + l, d + dd), 0.010, (0.2, 0.0, 1.0), 0.004)


# ---- dietro: navata, campaniletto, presbiterio ------------------------------------------------------------------------------------------------------------
NX, ND, ZG, ZC = 5.45, -27.30, 17.15, 19.70                 # mezza larghezza, fondo, gronda e colmo della navata
PR = (-7.00, 5.60, -40.20, ND, 17.40)                       # presbiterio


def _finestra_fianco(x, stretta=1.0):
    """finestra ad arco ribassato, strombata, come quella che si vede nelle foto."""
    r, z0, zi = 0.95 * stretta, 11.35, 12.92
    a, b = arco(x, r - 0.22, z0 + 0.30, zi, 12), arco(x, r, z0, zi, 12)
    anello(IN, a, b, [(0, -0.42), (1, 0.004), (1.02, -0.02)])
    prisma(BU, arco(x, r - 0.20, z0 + 0.28, zi, 12), -0.60, -0.40)
    prisma(VE, arco(x, r - 0.20, z0 + 0.28, zi, 12), -0.44, -0.39)
    for u in (-0.24, 0.24):
        box(TL, x + u - 0.015, x + u + 0.015, z0 + 0.3, zi + 0.55, -0.40, -0.37)
    for z in (z0 + 0.95, zi):
        box(TL, x - r + 0.22, x + r - 0.22, z - 0.015, z + 0.015, -0.40, -0.37)


def navata():
    d1 = DF + 0.10
    box(IN, -NX + 0.62, NX - 0.62, FONDO, ZG - 0.05, ND - 0.05, d1)
    fuori = [(NX, d1), (NX, ND)]
    for s in LAT:
        p, q = fuori if s > 0 else [(-x, d) for x, d in fuori[::-1]]
        with ldn.lato(p, q) as m:
            assi = [s * (-m + (d1 + 4.30) + 5.10 * k) for k in range(5)]                    # la prima è quella delle foto (4,3 m dietro la facciata)
            solido(IN, rett(-m, m, FONDO, ZG), [(arco(x, 0.95, 11.35, 12.92, 12), None) for x in assi], -0.64, 0.0)
            for x in assi:
                _finestra_fianco(x)
            corsa(CA, [(-m, 0.0), (m, 0.0)], [(0, 15.28), (.03, 15.30), (.05, 15.38), (.05, 15.45), (0, 15.50)], -0.05)
            corsa(CA, [(-m, 0.0), (m, 0.0)], [(0, 16.52), (.04, 16.54), (.06, 16.64), (.15, 16.78), (.17, 16.84), (.25, 16.86), (.25, 17.06), (0, 17.10)], -0.05)
    # tetto a due falde, coi coppi del colmo e la gronda
    e = NX + 0.12                                            # dalla strada si vede solo la gronda di pietra
    for s in LAT:
        v = [kit.P(s * e, ZG - 0.06, d1 + 0.12), kit.P(0.0, ZC, d1 + 0.12), kit.P(0.0, ZC, ND - 0.02), kit.P(s * e, ZG - 0.06, ND - 0.02)]
        v += [kit.P(s * e, ZG - 0.14, d1 + 0.12), kit.P(0.0, ZC - 0.11, d1 + 0.12), kit.P(0.0, ZC - 0.11, ND - 0.02), kit.P(s * e, ZG - 0.14, ND - 0.02)]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [2, 6, 7, 3], [3, 7, 4, 0]]
        kit.add(TG, v, f if s > 0 else [q[::-1] for q in f])
    tube(TG, (0.0, ZC + 0.01, d1 + 0.14), (0.0, ZC + 0.01, ND), 0.11, 0.11, 6)
    prisma(IN, [(-NX, ZG - 0.05), (NX, ZG - 0.05), (0.0, ZC - 0.12)], d1 - 0.40, d1)
    prisma(IN, [(-NX - 0.1, ZG - 0.2), (NX + 0.1, ZG - 0.2), (NX + 0.1, ZG + 0.25), (0.0, ZC + 0.30), (-NX - 0.1, ZG + 0.25)], ND - 0.45, ND)
    # corpo basso a sinistra e campaniletto a vela (visti solo dall'alto)
    box(IN, -7.70, -NX + 0.05, FONDO, 14.60, ND, -20.90)
    with ldn.lato((-7.80, ND), (-7.80, -20.85)) as m:          # tettoia a una pendenza verso il cortile
        kit.add(TE, [kit.P(x, z, d) for x in (-m, m) for z, d in ((14.45, 0.0), (14.60, 0.0), (14.95, -2.35), (14.45, -2.35))], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[4 + k, 4 + (k + 1) % 4, (k + 1) % 4, k] for k in range(4)])
    box(IN, -7.85, -NX + 0.05, FONDO, 16.60, -21.0, -18.90)
    corsa(CA, [(-NX, -18.9), (-NX, -21.0), (-7.85, -21.0), (-7.85, -18.9), (-NX, -18.9)][::-1], [(0, 16.42), (.10, 16.50), (.10, 16.62), (0, 16.68)], -0.05)
    with ldn.lato((-7.85, -21.0), (-7.85, -18.9)) as m:
        solido(IN, [(-m, 16.6), (m, 16.6), (m, 19.05), (0.0, 19.75), (-m, 19.05)], [(arco(0.0, 0.52, 16.95, 18.15, 12), None)], -0.62, 0.0)
        for t in LAT:
            corsa(CA, [(-m if t < 0 else 0.0, 0.0), (0.0 if t < 0 else m, 0.0)], [(0, 16.50), (0, 16.51)], -0.01) if False else None
        fascia(CA, arco(0.0, 0.52, 16.95, 18.15, 12), arco(0.0, 0.66, 16.95, 18.15, 12), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
        prisma(MF, [(-m - 0.10, 18.98), (-m - 0.10, 19.08), (0.0, 19.86), (m + 0.10, 19.08), (m + 0.10, 18.98), (0.0, 19.74)][::-1], -0.72, 0.10)
        n, v = 12, []
        for z, r in ((17.38, 0.300), (17.42, 0.300), (17.52, 0.245), (17.75, 0.195), (17.92, 0.170), (18.00, 0.100)):
            v += [kit.P(r * math.cos(t), z, -0.31 + r * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
        kit.add(BZ, v, [[n * j + k, n * j + n + k, n * j + n + (k + 1) % n, n * j + (k + 1) % n] for j in range(5) for k in range(n)] + [list(range(5 * n, 6 * n))[::-1], list(range(n))])
        tube(BZ, (0, 17.30, -0.31), (0, 17.6, -0.31), 0.045, 0.02, 6)
        box(FE, -0.55, 0.55, 18.02, 18.10, -0.35, -0.27)


def presbiterio():
    x0, x1, d0, d1, z = PR
    box(IN, x0, x1, FONDO, z, d0, d1)
    corsa(CA, [(x1, d1 - 0.01), (x1, d0), (x0, d0), (x0, d1 - 0.01)][::-1], [(0, z - 0.72), (.05, z - 0.70), (.07, z - 0.52), (.20, z - 0.36), (.24, z - 0.30), (.34, z - 0.28), (.34, z - 0.06), (0, z)], -0.05)
    corsa(CA, [(x1, d1 - 0.01), (x1, d0), (x0, d0), (x0, d1 - 0.01)][::-1], [(0, z - 1.85), (.05, z - 1.83), (.05, z - 1.68), (0, z - 1.64)], -0.05)
    box(TE, x0 - 0.02, x1 + 0.02, z - 0.02, z + 0.04, d0 - 0.02, d1 - 0.40)
    # la volta sporge dal terrazzo: cupola bassa su pianta rettangolare con gli angoli tondi
    cx, cd, a, b = -0.95, -33.30, 3.60, 4.85
    n, g = 32, []
    for k, h in ((1.0, 0.02), (0.985, 0.16), (0.86, 0.34), (0.62, 0.52), (0.32, 0.62)):
        g.append([kit.P(cx + a * k * math.copysign(abs(math.cos(t)) ** 0.42, math.cos(t)), z + h, cd + b * k * math.copysign(abs(math.sin(t)) ** 0.42, math.sin(t))) for t in (2 * math.pi * (i + 0.5) / n for i in range(n))])
    v = [p for r in g for p in r] + [kit.P(cx, z + 0.66, cd)]
    kit.add(TE, v, [[n * j + i, n * j + n + i, n * j + n + (i + 1) % n, n * j + (i + 1) % n] for j in range(len(g) - 1) for i in range(n)] + [[n * (len(g) - 1) + i, len(v) - 1, n * (len(g) - 1) + (i + 1) % n] for i in range(n)])
    for p, q in (((x1, d1), (x1, d0)), ((x0, d0), (x0, d1))):
        with ldn.lato(p, q):
            anello(CA, arco(0.0, 0.85, 11.6, 13.4, 12), arco(0.0, 1.02, 11.6, 13.4, 12), [(0, -0.02), (0, 0.05), (1, 0.05), (1, -0.02)])
            prisma(VE, arco(0.0, 0.86, 11.6, 13.4, 12), -0.05, 0.012)
            for u in (-0.28, 0.28):
                box(TL, u - 0.016, u + 0.016, 11.6, 14.15, 0.0, 0.028)
            for h in (12.3, 13.0, 13.7):
                k = 0.85 if h < 13.4 else math.sqrt(0.85 ** 2 - (h - 13.4) ** 2)
                box(TL, -k, k, h - 0.016, h + 0.016, 0.0, 0.028)


# ---- collisioni -------------------------------------------------------------------------------------------------------------------------------------------
def masse():
    """pochi blocchi al posto dei pezzi fini."""
    for s in LAT:
        box(MU, *tra(s, WD, W), FONDO, 10.10, DF, 0.0)
        box(MU, *tra(s, 2.47, 3.25), FONDO, 9.6, -0.1, 0.30), box(MU, *tra(s, 2.05, 3.70), FONDO, 9.6, -0.1, 0.14), box(MU, *tra(s, 5.48, W + 0.04), FONDO, 9.6, -0.1, 0.20)
        box(PO, *tra(s, WD, 1.50), FONDO, 5.3, -0.36, 0.09)
        box(CO, *tra(s, 3.78, 5.42), 5.80, 6.10, -0.1, 0.28)
    box(MU, -WD, WD, ZD, 10.10, DF, 0.0), box(PT, -WD, WD, FONDO, ZD, DF, DP)
    box(CO, -1.75, 1.75, 5.42, 5.72, -0.1, 0.38)
    box(MF, -W - 0.55, W + 0.55, 9.75, 10.14, -0.5, 0.62), box(MF, -W - 0.45, W + 0.45, 16.05, 16.38, -0.9, 0.46)
    box(MA, -W, W, 10.0, 16.2, DF, 0.08), box(MA, -3.9, 3.9, 16.2, 19.15, -0.92, 0.05), prisma(MA, [(-2.4, 19.1), (2.4, 19.1), (1.5, 20.2), (0.0, 20.7), (-1.5, 20.2)], -0.92, 0.1)
    for a, b in GRAD:
        lastra(GR, [(x, d if 0 < k < 10 else -0.02) for k, (x, d) in enumerate(_mezza(a, b, 10))], FONDO, ZS / 2 if a > 2.5 else ZS)
    box(GR, -WD, WD, 0.0, ZS, DP - 0.1, 0.1)
    for s in LAT:
        box(FE, *tra(s, 1.40, 2.75), 0.10, 1.10, 0.27, 0.33)
        box(MA, s * 5.93 - 0.33, s * 5.93 + 0.33, 16.2, 18.2, -0.5, 0.1)
    box(IN, -NX, NX, FONDO, ZG, ND, DF)
    prisma(TG, [(-NX - 0.3, ZG), (NX + 0.3, ZG), (0.0, ZC)], ND, DF)
    x0, x1, d0, d1, z = PR
    box(IN, x0, x1, FONDO, z, d0, d1)
    box(IN, -7.70, -NX, FONDO, 14.9, ND, -20.9), box(IN, -7.85, -NX, FONDO, 16.65, -21.0, -18.9)


# ---- texture ----------------------------------------------------------------------------------------------------------------------------------------------
def _tegole(nome, seme, n=256):
    """file di coppi viste dall'alto: solchi lungo la pendenza, giunti a corsi, chiazze di lichene."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    for colore, q in (((0.400, 0.360, 0.290), 0.40), ((0.620, 0.560, 0.440), 0.30), ((0.330, 0.320, 0.280), 0.18)):
        s = F.soffio(rng, n, 9, 9) + 0.6 * F.soffio(rng, n, 3, 3)
        s = (s - s.mean()) / s.std()
        m = np.clip((s - np.quantile(s, 1 - q)) / 1.3 + 0.3, 0, 1)[..., None] * 0.7
        t = t * (1 - m) + np.array(colore) * m
    onda = 0.5 + 0.5 * np.cos(2 * math.pi * y / (n / 12))    # dodici file ogni 2,4 m
    corso = (x + (np.floor(y / (n / 12)) % 2) * 7) % (n / 8) < 1.6
    t *= (0.62 + 0.42 * onda)[..., None]
    t[corso] *= 0.72
    return F.salva(nome, np.clip(t * (1 + rng.uniform(-0.05, 0.05, (n, n)))[..., None], 0, 1), F.FILE)


def _vetri(nome, seme, n=128):
    """vetri piombati grigi: rettangoli piccoli di toni diversi, col piombo scuro."""
    rng = np.random.default_rng(seme)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome])
    a, b = n // 16, n // 8
    for j in range(0, n, b):
        for i in range(0, n, a):
            t[j:j + b, i:i + a] *= 1 + rng.uniform(-0.16, 0.16)
    t[::b] *= 0.70
    t[:, ::a] *= 0.74
    return F.salva(nome, np.clip(t * (1 + 0.05 * F.soffio(rng, n, 9, 14))[..., None], 0, 1), F.FILE)


def texture():
    grigio, nero = (0.560, 0.520, 0.440), (0.300, 0.265, 0.205)
    img = {MU: conci(MU, 11, 16, 0.055, (((0.775, 0.685, 0.505), 0.26), ((0.685, 0.580, 0.405), 0.18), ((0.690, 0.615, 0.470), 0.10)), 0.005, 1.10, 256, (22, 44)),
           MA: conci(MA, 12, 16, 0.045, (((0.780, 0.745, 0.645), 0.28), ((0.655, 0.625, 0.545), 0.24), ((0.725, 0.655, 0.510), 0.12)), 0.006, 1.13, 256, (22, 44)),
           IN: conci(IN, 13, 14, 0.050, (((0.670, 0.645, 0.575), 0.26), ((0.540, 0.515, 0.455), 0.26)), 0.006, 1.08, 256, (24, 48)),
           CO: pietra(CO, 21, 0.050, (((0.835, 0.765, 0.635), 0.26), ((0.625, 0.520, 0.370), 0.26), (grigio, 0.14)), 0.010, lungo=2.0),
           CA: pietra(CA, 22, 0.075, (((0.745, 0.690, 0.575), 0.24), ((0.470, 0.365, 0.225), 0.30), (nero, 0.16)), 0.020, lungo=1.6),
           OR: pietra(OR, 23, 0.050, (((0.850, 0.785, 0.665), 0.28), ((0.650, 0.545, 0.400), 0.24)), 0.010), OA: pietra(OA, 24, 0.070, (((0.800, 0.745, 0.625), 0.26), ((0.530, 0.430, 0.290), 0.28), (nero, 0.10)), 0.022),
           PO: pietra(PO, 25, 0.040, (((0.840, 0.775, 0.630), 0.26), ((0.710, 0.615, 0.450), 0.24)), 0.008), MF: pietra(MF, 26, 0.140, (((0.480, 0.420, 0.320), 0.26), ((0.165, 0.140, 0.108), 0.38)), 0.050),
           PT: F.legno(PT, 16, 128, 0.07), TL: F.legno(TL, 17, 64, 0.03), VE: _vetri(VE, 18), TG: _tegole(TG, 19),
           GR: conci(GR, 27, 6, 0.040, (((0.715, 0.675, 0.590), 0.28), ((0.585, 0.545, 0.470), 0.24)), 0.002, 0.88, 128, (34, 70)),
           TE: intonaco(TE, 14, (((0.500, 0.485, 0.440), 0.38, 0.65), ((0.690, 0.670, 0.605), 0.28, 0.60)), (), 256, 0.03),
           ER: intonaco(ER, 15, (((0.560, 0.500, 0.280), 0.35, 0.7), ((0.250, 0.270, 0.120), 0.25, 0.7)), (), 64), BZ: intonaco(BZ, 28, (((0.200, 0.300, 0.240), 0.35, 0.6), ((0.130, 0.125, 0.100), 0.3, 0.6)), (), 64)}
    img[FV] = img[PT]
    return img


def _tieni(x, d, z):
    """intradossi di porta, finestrone, nicchie e oculo; i fianchi strombati e la cella campanaria: si vedono solo di sbieco."""
    if -0.62 < d < 0.02:
        return abs(x) < 1.2 and 0.2 < z < 4.7 or abs(x) < 1.0 and 11.2 < z < 15.0 or math.hypot(x, z - OC) < RO + 0.05 or abs(abs(x) - XN) < RN + 0.05 and (3.1 < z < 5.5 or 12.0 < z < 14.45)
    return d < -2 and 4.7 < abs(x) < 5.5 and 11.3 < z < 14.0 or x < -7.0 and -21.1 < d < -18.8 and 16.8 < z < 18.8


if __name__ == "__main__":
    r = lambda v, p=0.004: ("rumore", 128, v, p)            # noqa: E731
    kit.COLORS[FV], kit.TILE[FV] = kit.COLORS[PT], kit.TILE[PT]
    F.costruisci([muri, trabeazioni, capitelli, ornamenti, nicchie, portale, finestrone, fastigio, gradini, erba, navata, presbiterio], masse,
                 (MU, MA, CO, CA, PO, MF, PT, VE, TL, BU, FE, GR, IN, TG, TE, ER), (FV,), texture, F.occhi(W, 20.5, -40.0, 20.0), _tieni, {FE: r(0.12, 0.01), BU: r(0.08, 0.0)})
