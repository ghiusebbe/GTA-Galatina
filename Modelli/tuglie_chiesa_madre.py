"""
Chiesa Madre di Maria SS. Annunziata a Tuglie (1721-1736, navate laterali 1850 e 1880) con la torre dell'orologio (1884), il sagrato
con la balaustra, la canonica e il campanile (1831): un lato intero di piazza Garibaldi.
Metodo di San Domenico (.claude/skills/salento-modelli-3d/monumenti-da-foto.md).

    blender -b Modelli/tuglie_chiesa_madre.blend --python Modelli/tuglie_chiesa_madre.py            (-- bozza: senza la pulizia finale)
    blender -b Modelli/tuglie_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: due foto incrociate con Tools/fotocamera_foto.py (Tools/sorgenti/tuglie_chiesa_madre/misure.json, scarto medio 2,6 e 3,3 pixel
su foto larghe 1920); la scala viene dalla pianta della Regione, 26,8 m fra torre e chiesa. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse della facciata, z dal piano del sagrato, d sporgenza dal muro. Il sagrato sta TERRA metri sopra la piazza.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, half_disc, lathe, prism, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, chiocciola, corsa, curva, lastra, muro_tondo, nastro, posa, tornito  # noqa: E402

ID = "tuglie_chiesa_madre"
FONDO = 0.7                                                # i muri continuano sotto la piazza, che verso valle scende fino a 40 cm
TERRA = 1.6
FILO = -2.0                                                # y del muro di facciata: il punto del luogo sta 2 m dentro la chiesa
M, ME, CO, OM, FR, ST, SC, DE, ZO = "tcm_muro", "tcm_membri", "tcm_cornice", "tcm_ombra", "tcm_fregio", "tcm_statua", "tcm_triglifi", "tcm_dentelli", "tcm_zoccolo"
TO, TB, TG, TN, CL, NE = "tcm_torre", "tcm_bugnato", "tcm_cella", "tcm_licheni", "tcm_quadrante", "tcm_nero"
OC, GI, BI, CA, TE, IN = "tcm_ocra", "tcm_giallo", "tcm_balaustri", "tcm_calce", "tcm_tetto", "tcm_intonaco"
PV, PE, BU, FE, BR, GR, VE, PB = "tcm_porta", "tcm_persiana", "tcm_buio", "tcm_ferro", "tcm_bronzo", "tcm_gradino", "tcm_vetro", "tcm_piombo"
CE, FO, VA, FL = "tcm_cemento", "tcm_foglie", "tcm_vaso", "tcm_fiori"
kit.COLORS.update({
    M: (0.86, 0.75, 0.53), ME: (0.84, 0.72, 0.49), CO: (0.60, 0.52, 0.38), OM: (0.40, 0.31, 0.19), FR: (0.86, 0.74, 0.52), ST: (0.80, 0.77, 0.68),
    SC: (0.84, 0.72, 0.50), DE: (0.78, 0.65, 0.43), ZO: (0.78, 0.67, 0.47), TO: (0.72, 0.69, 0.60), TB: (0.80, 0.71, 0.53), TG: (0.60, 0.57, 0.49), TN: (0.44, 0.42, 0.36),
    CL: (0.90, 0.91, 0.91), NE: (0.16, 0.16, 0.18), OC: (0.79, 0.61, 0.33), GI: (0.86, 0.72, 0.38), BI: (0.86, 0.83, 0.77), CA: (0.84, 0.80, 0.70),
    TE: (0.74, 0.69, 0.59), IN: (0.80, 0.66, 0.49), PV: (0.12, 0.42, 0.38), PE: (0.36, 0.50, 0.38), BU: (0.10, 0.09, 0.08), FE: (0.24, 0.26, 0.27),
    BR: (0.30, 0.26, 0.19), GR: (0.74, 0.70, 0.64), VE: (0.17, 0.19, 0.24), PB: (0.55, 0.57, 0.58), CE: (0.66, 0.64, 0.58), FO: (0.17, 0.30, 0.10),
    VA: (0.66, 0.36, 0.22), FL: (0.45, 0.26, 0.56),
})
kit.TILE.update({M: 3.3, ME: 2.4, CO: 3.0, OM: 2.0, FR: 2.4, ST: 1.5, SC: 0.36, DE: 0.96, ZO: 2.6, TO: 3.4, TB: 2.6, TG: 3.0, TN: 2.5, CL: 2.0, NE: 1.0, OC: 7.0,
                 GI: 3.0, BI: 1.5, CA: 6.0, TE: 4.0, IN: 4.5, PV: 1.0, PE: 0.5, BU: 1.0, FE: 1.0, BR: 1.0, GR: 2.0, VE: 1.0, PB: 1.0, CE: 1.5, FO: 0.8,
                 VA: 1.0, FL: 0.3})
W = 10.45                                                  # mezza facciata
# lesene di mezza facciata: (da, a, sporgenza) del corpo centrale e dei due mezzi gradini
BASSE = ((1.50, 1.85, 0.11), (1.85, 2.62, 0.22), (2.62, 2.94, 0.11), (4.13, 4.45, 0.11), (4.45, 5.30, 0.22), (5.30, 5.62, 0.11), (9.37, 9.75, 0.11), (9.75, W, 0.22))
WA, WT = 5.38, 5.12                                       # mezzo ordine alto: fino al gradino esterno delle lesene, e al filo della trabeazione
ALTE = ((1.55, 1.84, 0.12), (1.84, 2.48, 0.24), (2.48, 2.76, 0.12), (4.34, 4.58, 0.12), (4.58, WT, 0.24), (WT, WA, 0.12))
# pianta del sagrato, da sinistra a destra di chi guarda: pilastrini della balaustra
SAGRATO_SX = [(-8.95, 2.15), (-10.15, 2.45), (-8.62, 4.35), (-6.05, 6.02), (-2.33, 6.22), (-1.93, 3.88)]
SAGRATO_DX = [(0.88, 3.84), (1.45, 6.20), (5.13, 6.08), (8.78, 3.77), (W - 0.05, 0.12)]


def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def risalti(lesene, w, base=0.0):
    """pianta (x, d) della facciata da sinistra a destra coi risalti delle lesene: la seguono capitelli, trabeazioni e basi."""
    tr = sorted([(*X(s, a, b), base + d) for s in (-1, 1) for a, b, d in lesene])
    pl, x = [], -w
    for a, b, d in tr:
        if a > x + 1e-6:
            pl += [(x, base), (a, base)]
        pl += [(a, d), (b, d)]
        x = b
    if x < w - 1e-6:
        pl += [(x, base), (w, base)]
    return [p for i, p in enumerate(pl) if i == 0 or math.dist(p, pl[i - 1]) > 1e-6]


def girato(pl, w, fondo):
    """la stessa pianta, ma la modanatura gira anche sui fianchi fino a d = fondo."""
    return [(-w, fondo)] + pl + [(w, fondo)]


def quadro(mat, x, d, z, profilo):
    """come lathe, ma a pianta quadrata: profilo = [(altezza, mezzo lato)]."""
    v = [kit.P(x + a * r, z + h, d + b * r) for h, r in profilo for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(profilo)
    kit.add(mat, v, [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]
            + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(n - 1) for i in range(4)])


def nicchia(x, z0, zi, r, x0, x1, zb, zt, fondo=-0.42):
    """nicchia curva aperta in un pezzo di muro (x0, x1, zb, zt); z0 = piano, zi = imposta dell'arco."""
    box(M, x0, x - r, zb, zi, fondo, 0.0)
    box(M, x + r, x1, zb, zi, fondo, 0.0)
    box(M, x - r, x + r, zb, z0, fondo, 0.0)
    arco_muro(M, x, zi, r, x0, x1, zt, fondo, 0.0, 10)
    n = 8
    pianta = [(x + r * math.cos(math.pi * i / n), fondo * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (xa, da), (xb, db) in zip(pianta, pianta[1:]):
        kit.add(ZO, [kit.P(xa, z0, da), kit.P(xb, z0, db), kit.P(xb, zi, db), kit.P(xa, zi, da)], [[0, 1, 2, 3]])
        kit.add(ZO, [kit.P(xa, zi, da), kit.P(xb, zi, db), kit.P(x, zi + 0.93 * r, -0.04)], [[0, 1, 2]])


def porta(c, w, h, d, righe):
    """portone verde a due ante, coi riquadri a bugna."""
    box(PV, c - w, c + w, 0.0, h, d - 0.1, d)
    for i in range(4):
        x0 = c - w + i * w / 2
        for j in range(righe):
            z0, z1 = 0.10 + (h - 0.12) * j / righe, 0.10 + (h - 0.12) * (j + 1) / righe
            box(PV, x0 + 0.05, x0 + w / 2 - 0.05, z0 + 0.05, z1 - 0.04, d, d + 0.035)
            box(PV, x0 + 0.11, x0 + w / 2 - 0.11, z0 + 0.11, z1 - 0.10, d + 0.035, d + 0.055)
    box(BU, c - 0.012, c + 0.012, 0.0, h, d, d + 0.04)


def mostra(c, w, h, fuori, orecchio, alto, sotto):
    """cornice di porta con le orecchie: w, h = luce; fuori = bordo degli stipiti, orecchio = bordo in alto, sotto = da dove comincia."""
    for q in (-1, 1):
        for a, b, z0, z1, d in ((w, fuori, 0.0, h, 0.05), (w, orecchio, sotto, alto, 0.05), (w, w + 0.13, 0.0, h, 0.10), (w + 0.13, w + 0.20, 0.0, h + 0.06, 0.075)):
            box(ME, *sorted((c + q * a, c + q * b)), z0, z1, -0.05, d)
        box(ME, *sorted((c + q * (orecchio - 0.07), c + q * orecchio)), sotto, alto, 0.0, 0.085)
        box(ME, *sorted((c + q * (fuori - 0.05), c + q * fuori)), 0.45, sotto, 0.0, 0.08)
        for k in range(3):                                 # goccia che scende dall'orecchio
            box(ME, *sorted((c + q * (fuori - 0.01), c + q * (fuori + 0.07 - 0.02 * k))), sotto - 0.07 * (k + 1), sotto - 0.07 * k, 0.0, 0.05)
    box(ME, c - w, c + w, h, alto, -0.05, 0.05)
    box(ME, c - w - 0.13, c + w + 0.13, h, h + 0.12, -0.05, 0.10)
    box(ME, c - w - 0.24, c + w + 0.24, h + 0.12, h + 0.20, -0.05, 0.16)
    box(ME, c - orecchio - 0.02, c + orecchio + 0.02, alto - 0.07, alto, 0.0, 0.10)
    box(ME, c - 0.62 * orecchio, c + 0.62 * orecchio, alto, alto + 0.09, 0.0, 0.09)


def vetrata(c, z, r, d):
    """vetro scuro coi piombi chiari: una figura col suo nimbo."""
    disc(VE, c, z, r, d - 0.05, d, seg=20)
    for a, b, q in ((0.0, 0.20, 0.13), (0.0, 0.17, 0.075)):
        nastro(PB, [(c + a + q * math.cos(math.pi * k / 7), z + b + q * math.sin(math.pi * k / 7)) for k in range(15)], 0.022, d, d + 0.012)
    nastro(PB, curva([(c - 0.30, z - 0.36), (c - 0.21, z - 0.05), (c - 0.05, z + 0.09), (c + 0.05, z + 0.09), (c + 0.21, z - 0.05), (c + 0.30, z - 0.36)], 3), 0.022, d, d + 0.012)
    nastro(PB, curva([(c - 0.10, z - 0.45), (c - 0.04, z - 0.18), (c + 0.12, z - 0.06)], 3), 0.02, d, d + 0.012)
    for k in range(7):
        t = math.radians(-30 + 40 * k)
        tube(PB, (c + 0.16 * math.cos(t), z + 0.20 + 0.16 * math.sin(t), d), (c + 0.49 * math.cos(t), z + 0.05 + 0.47 * math.sin(t), d), 0.011, seg=4)


# ---- facciata ------------------------------------------------------------------------------------------------------------
def ordine_basso(D, S, sol):
    porte, lato = 7.37, 0.665
    ZT = 6.72                                              # sotto la trabeazione
    sol(True)
    for s in (-1, 1):
        c = s * porte
        box(M, *X(s, porte + lato, W), 0.0, 4.35, -1.2, 0.0)
        box(M, *X(s, 3.95, porte - lato), 0.0, 4.35, -1.2, 0.0)
        box(M, c - lato, c + lato, 3.36, 4.35, -1.2, 0.0)
        box(M, *X(s, porte + 0.95, W), 4.35, ZT, -1.2, 0.0)
        box(M, *X(s, 3.95, porte - 0.95), 4.35, ZT, -1.2, 0.0)
        muro_tondo(M, c, 5.33, 0.56, c - 0.95, c + 0.95, 4.35, ZT, -1.2, 0.0, 20)
        box(M, *X(s, 0.79, 2.90), 0.0, ZT, -1.2, 0.0)
        box(M, *X(s, 2.90, 3.95), 0.0, 2.40, -1.2, 0.0)
        nicchia(s * 3.42, 2.66, 3.74, 0.35, *X(s, 2.90, 3.95), 2.40, 4.40)
        box(M, *X(s, 2.90, 3.95), 4.40, ZT, -1.2, 0.0)
        for a, b, d in BASSE:
            box(M, *X(s, a, b), 0.0, 6.35, -0.9 if b > 10 else -0.2, d)
    box(M, -0.79, 0.79, 3.60, ZT, -1.2, 0.0)
    box(CA, -W + 0.1, W - 0.1, 0.0, 8.6, -1.6, -1.2)       # dietro ai vuoti
    sol(False)

    pl = risalti(BASSE, W)
    giro = girato(pl, W, -1.0)
    for a, b in ((0.0, 1.55), (2.85, 6.65), (8.10, W)):    # zoccolo, interrotto dalle porte
        for s in (-1, 1):
            q = [(min(max(x, a), b), d) for x, d in risalti(BASSE, W) if a - 1e-6 <= x <= b + 1e-6 and x > 0]
            if b > 10:
                q = q + [(W, -1.0)]
            if a == 0.0 or len(q) < 2:
                continue
            q = [(a, 0.0)] + q if q[0][0] > a + 1e-6 else q
            q = q if b > 10 or q[-1][0] > b - 1e-6 else q + [(b, 0.0)]
            q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
            corsa(ZO, q, [(0.07, 0.0), (0.07, 0.36), (0.04, 0.42), (0.02, 0.50)])
    # capitelli: tre listelli sulle sole lesene
    for s in (-1, 1):
        for a, b in ((1.50, 2.94), (4.13, 5.62), (9.37, W)):
            q = [p for p in risalti(BASSE, W) if a - 1e-6 <= p[0] <= b + 1e-6 and p[1] > 0]
            q = [(a, 0.0)] + q + ([(b, 0.0)] if b < 10 else [(W, -0.9)])
            q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
            corsa(ME, q, [(0.02, 6.24), (0.05, 6.27), (0.02, 6.31), (0.03, 6.38), (0.07, 6.44), (0.08, 6.50), (0.12, 6.53), (0.15, 6.60), (0.16, 6.70), (0.10, 6.72)], -0.1)
    # trabeazione: architrave liscio, fregio coi triglifi, gola, dentelli, gocciolatoio e lastra
    sol(True)
    corsa(FR, giro, [(0.0, ZT), (0.0, 7.46)], -1.2)
    sol(False)
    corsa(ME, giro, [(0.02, ZT), (0.045, 6.75), (0.02, 6.78)])
    corsa(ME, giro, [(0.02, 6.98), (0.045, 7.00), (0.02, 7.03)])
    corsa(ME, giro, [(0.01, 7.43), (0.06, 7.46), (0.08, 7.52), (0.10, 7.54)])
    corsa(DE, giro, [(0.09, 7.54), (0.17, 7.545), (0.17, 7.65), (0.10, 7.66)])
    sol(True)
    corsa(ME, giro, [(0.10, 7.66), (0.20, 7.67), (0.23, 7.71), (0.40, 7.725), (0.40, 7.79), (0.43, 7.80)], -1.2)
    corsa(CO, giro, [(0.43, 7.80), (0.47, 7.84), (0.52, 7.90), (0.0, 7.97)], -1.2)
    sol(False)

    def triglifo(x, d):
        box(SC, x - 0.18, x + 0.18, 7.03, 7.42, d - 0.05, d + 0.04)
        box(ME, x - 0.20, x + 0.20, 7.385, 7.43, d - 0.05, d + 0.06)
        for k in range(5):
            box(ME, x - 0.17 + 0.072 * k, x - 0.13 + 0.072 * k, 6.89, 6.97, d - 0.05, d + 0.03)

    for s in (-1, 1):
        for a, b, d in BASSE:
            if b - a > 0.6:
                triglifo(s * (a + b) / 2 if b < 10 else s * (a + b - 0.05) / 2, d)
        for x in (3.24, 3.86, *(5.98 + 0.605 * k for k in range(6))):
            triglifo(s * x, 0.0)
        for x in (0.36, 1.08):
            triglifo(s * x, 0.0)

    for s in (-1, 1):
        c = s * porte
        porta(c, lato, 3.36, -0.30, 8)
        mostra(c, lato, 3.36, 0.92, 1.05, 3.68, 2.86)
        tornito(ME, c, 5.33, [(0.75, -0.02), (0.75, 0.07), (0.70, 0.09), (0.66, 0.07), (0.65, 0.05), (0.60, 0.06), (0.585, 0.03), (0.54, 0.02), (0.53, -0.22), (0.60, -0.22)], seg=32)
        vetrata(c, 5.33, 0.56, -0.20)
        # nicchia: mostra ad arco, davanzale e statua (a sinistra l'Annunziata, a destra l'arcangelo Gabriele)
        c = s * 3.42
        arco(ME, c, 3.74, 0.44, 0.44, 0.09, -0.02, 0.045, n=14)
        for q in (-1, 1):
            box(ME, *sorted((c + q * 0.35, c + q * 0.44)), 2.66, 3.74, -0.02, 0.045)
        box(ME, c - 0.47, c + 0.47, 2.55, 2.66, -0.1, 0.09)
        box(ST, c - 0.19, c + 0.19, 2.66, 2.88, -0.30, 0.02)
        posa(ST, S["orante" if s < 0 else "mano_alzata"], c, 2.88, -0.14, 0.60, s)
        if s > 0:                                          # le ali di Gabriele
            for q in (-1, 1):
                for k in range(4):
                    tube(ST, (c + q * 0.07, 3.60, -0.22), (c + q * (0.16 + 0.03 * k), 3.70 - 0.16 * k, -0.24), 0.035, 0.02, seg=5)
    porta(0.0, 0.79, 3.60, -0.32, 8)
    mostra(0.0, 0.79, 3.60, 1.06, 1.26, 4.02, 3.08)
    for k in range(11):                                    # arco di scarico di conci chiari sopra la porta
        t0, t1 = math.pi * (k + 0.04) / 11, math.pi * (k + 0.96) / 11
        prism(ME, [(r * math.cos(t), 4.16 + 0.98 * r * math.sin(t)) for r, t in ((0.94, t0), (1.20, t0), (1.20, t1), (0.94, t1))], -0.05, 0.012)


VOLUTA = [(5.36, 12.66), (5.80, 12.27), (6.33, 11.73), (7.13, 11.02), (7.91, 10.46), (8.35, 10.27), (8.72, 10.25)]


def ordine_alto(D, S, sol):
    zb, wa = 7.95, WA
    sol(True)
    for s in (-1, 1):
        box(M, *X(s, 0.56, WT), zb, 13.0, -0.5, 0.0)
        for a, b, d in ALTE:
            box(M, *X(s, a, b), zb, 12.55, -0.45, d)
    box(M, -0.56, 0.56, zb, 9.50, -0.5, 0.0)
    sol(False)
    arco_muro(M, 0.0, 11.28, 0.56, -0.56, 0.56, 13.0, -0.5, 0.0, 14)
    sol(True)
    box(CA, -WT + 0.06, WT - 0.06, zb, 14.0, -1.05, -0.5)
    sol(False)
    # finestra: vetrata, cornice con le orecchie, centina rialzata, davanzale
    box(VE, -0.56, 0.56, 9.50, 11.28, -0.30, -0.25)
    half_disc(VE, 0.0, 11.28, 0.56, -0.30, -0.25, seg=14)
    for x, z, r in ((0.12, 11.38, 0.15), (0.12, 11.38, 0.085), (-0.24, 10.72, 0.14), (-0.24, 10.72, 0.22)):
        nastro(PB, [(x + r * math.cos(math.pi * k / 7), z + r * math.sin(math.pi * k / 7)) for k in range(15)], 0.02, -0.25, -0.235)
    for linea in ([(-0.05, 9.75), (-0.02, 10.5), (0.02, 11.05), (0.12, 11.24), (0.26, 11.02), (0.34, 10.4), (0.36, 9.75)],
                  [(-0.45, 9.70), (-0.42, 10.1), (-0.36, 10.5), (-0.24, 10.58), (-0.12, 10.45), (-0.08, 10.1), (-0.10, 9.7)], [(0.02, 11.02), (-0.10, 10.85), (-0.14, 10.65)]):
        nastro(PB, curva(linea, 3), 0.02, -0.25, -0.235)
    for z in (9.75, 10.2, 10.65, 11.1):
        box(PB, -0.56, 0.56, z - 0.008, z + 0.008, -0.25, -0.24)
    for q in (-1, 1):
        box(ME, *X(q, 0.56, 0.70), 9.50, 11.28, -0.25, 0.09)
        box(ME, *X(q, 0.70, 0.80), 9.50, 11.52, -0.05, 0.06)
        box(ME, *X(q, 0.78, 0.92), 9.50, 10.02, -0.05, 0.05)
        box(ME, *X(q, 0.70, 0.93), 11.22, 11.52, -0.05, 0.05)
        box(ME, *X(q, 0.62, 1.00), 11.52, 11.60, -0.05, 0.13)
        box(ME, *X(q, 0.62, 0.95), 9.22, 9.32, 0.0, 0.10)
    arco(ME, 0.0, 11.28, 0.70, 0.71, 0.14, -0.25, 0.09, n=16)
    arco(ME, 0.0, 11.34, 0.80, 0.77, 0.10, -0.05, 0.06, n=16, t1=math.pi)
    nastro(ME, curva([(-0.98, 11.58), (-0.74, 11.60), (-0.50, 11.92), (0.0, 12.12), (0.50, 11.92), (0.74, 11.60), (0.98, 11.58)], 4), 0.09, -0.05, 0.14)
    box(ME, -0.94, 0.94, 9.32, 9.50, -0.25, 0.12)
    # basi delle lesene
    pl = risalti(ALTE, wa)
    for s in (-1, 1):
        for a, b in ((1.55, 2.76), (4.34, WA)):
            q = [(a, 0.0)] + [p for p in pl if a - 1e-6 <= p[0] <= b + 1e-6 and p[1] > 0] + [(b, 0.0)]
            q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
            corsa(M, q, [(0.05, 7.95), (0.05, 8.72)], -0.1)
            corsa(ME, q, [(0.05, 8.72), (0.08, 8.76), (0.05, 8.80), (0.02, 8.86)], -0.1)
            # capitello: collarino, tre listelli; sotto, i riccioli ionici agli spigoli
            corsa(ME, q, [(0.02, 12.46), (0.04, 12.52), (0.05, 12.62), (0.10, 12.68), (0.11, 12.76), (0.16, 12.82), (0.18, 12.90), (0.19, 13.00), (0.08, 13.02)], -0.1)
            for x, d in ((a + 0.07, 0.12), (a + 0.36, 0.24), (b - 0.36, 0.24), (b - 0.07, 0.12)):
                disc(ME, s * x, 12.49, 0.075, d - 0.02, d + 0.13, seg=10)
                ball(ME, s * x, 12.49, d + 0.13, 0.035, seg=6)
                ball(ME, s * x, 12.38, d + 0.05, 0.045, seg=6)
    # trabeazione
    alto = [p for p in risalti(ALTE[:-1], WT)]
    giro = girato(alto, WT, -0.5)
    sol(True)
    corsa(M, giro, [(0.0, 13.0), (0.0, 13.95)], -0.5)
    sol(False)
    corsa(ME, giro, [(0.01, 13.44), (0.05, 13.47), (0.05, 13.56), (0.08, 13.58), (0.09, 13.65), (0.13, 13.69), (0.14, 13.77)], -0.3)
    corsa(OM, giro, [(0.14, 13.77), (0.24, 13.78), (0.24, 13.80), (0.15, 13.81)], -0.3)
    sol(True)
    corsa(ME, giro, [(0.24, 13.80), (0.31, 13.83), (0.33, 13.93), (0.36, 13.97), (0.38, 14.05)], -0.8)
    corsa(CO, giro, [(0.38, 14.05), (0.41, 14.11), (0.44, 14.18), (0.05, 14.30)], -0.8)
    sol(False)
    corsa(ME, alto, [(0.01, 12.93), (0.04, 12.96), (0.01, 12.99)], -0.1)

    for s in (-1, 1):
        # attico sopra l'ordine basso, volute laterali, piedistalli delle piramidi
        linea = curva([(s * x, z) for x, z in VOLUTA], 4)
        sol(True)
        for (xa, za), (xb, zb2) in zip(linea, linea[1:]):
            q = [(xa, zb), (xb, zb), (xb, zb2 - 0.05), (xa, za - 0.05)]
            prism(M, q if s > 0 else q[::-1], -0.85, 0.0)
        box(M, *X(s, 8.68, W - 0.06), zb, 8.90, -0.85, 0.0)
        disc(M, s * 8.72, 9.55, 0.70, -0.85, 0.02, seg=22)
        sol(False)
        nastro(ME, [(x, z - 0.12) for x, z in linea], 0.26, -0.87, 0.05)
        nastro(CO, linea, 0.05, -0.90, 0.08)
        nastro(OM, [(x - s * 0.10, z - 0.30) for x, z in linea[:-3]], 0.035, 0.0, 0.012)
        nastro(OM, curva([(s * 7.95, 9.86), (s * 7.05, 10.55), (s * 6.25, 11.22), (s * 6.18, 11.25)], 3), 0.045, 0.0, 0.012)
        nastro(OM, curva([(s * 7.95, 9.86), (s * 7.80, 9.40), (s * 7.85, 9.05)], 3), 0.045, 0.0, 0.012)
        chiocciola(ME, s * 8.72, 9.55, 0.66, 0.02, 0.10, s=-s, giri=2.05, spesso=0.27)
        ball(ME, s * 8.72, 9.55, 0.06, 0.09, seg=8)
        arco(ME, s * 8.72, 9.55, 0.72, 0.72, 0.16, -0.87, 0.05, t1=2 * math.pi, n=28)
        box(ME, *X(s, 8.60, W - 0.02), 8.84, 8.93, -0.90, 0.05)
        box(M, *X(s, 9.72, W - 0.04), zb, 9.02, -0.80, 0.03)
        box(ME, *X(s, 9.66, W + 0.02), 8.95, 9.06, -0.86, 0.09)
        c = s * 10.08
        quadro(ME, c, -0.38, 9.06, [(0.0, 0.40), (0.05, 0.40), (0.16, 0.24), (0.30, 0.13), (0.36, 0.13), (0.46, 0.22), (0.60, 0.40), (0.68, 0.41), (0.74, 0.38), (1.66, 0.11),
                                    (1.70, 0.17), (1.76, 0.17), (1.79, 0.10), (1.90, 0.12), (1.98, 0.03)])

    # attico alto: due piedritti, raccordi curvi coi riccioli, blocchi d'angolo, frontone spezzato, croce
    zf = 14.22
    sol(True)
    box(M, -1.62, 1.62, zf, 16.9, -0.85, 0.0)
    for s in (-1, 1):
        box(M, *X(s, 1.62, 2.80), zf, 16.42, -0.85, 0.0)
        box(M, *X(s, 1.90, 2.72), zf, 16.42, -0.80, 0.18)
        box(M, *X(s, 1.62, 1.90), zf, 16.42, -0.80, 0.09)
        box(M, *X(s, 4.48, WT - 0.02), zf, 15.42, -0.80, 0.16)
        box(M, *X(s, 4.22, 4.48), zf, 15.42, -0.80, 0.08)
    sol(False)
    for s in (-1, 1):
        for a, b, d in ((1.58, 1.90, 0.11), (1.90, 2.77, 0.20)):
            box(ME, *X(s, a, b), 15.12, 15.20, 0.0, d + 0.02)
        q = [(1.60, 0.0), (1.60, 0.09), (1.90, 0.09), (1.90, 0.18), (2.74, 0.18), (2.74, -0.80)]
        q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
        corsa(ME, q, [(0.02, 16.34), (0.05, 16.38), (0.05, 16.46), (0.10, 16.50), (0.12, 16.58), (0.17, 16.62)], -0.5)
        corsa(CO, q, [(0.17, 16.62), (0.20, 16.70), (0.02, 16.76)], -0.6)
        quadro(CO, s * 2.20, -0.25, 16.70, [(0.0, 0.52), (0.10, 0.42), (0.32, 0.20), (0.40, 0.20)])
        pinnacolo(s * 2.20, -0.25, 17.08, 0.98)
        q = [(4.22, 0.0), (4.22, 0.08), (4.48, 0.08), (4.48, 0.16), (WT - 0.02, 0.16), (WT - 0.02, -0.80)]
        q = q if s > 0 else [(-x, d) for x, d in q[::-1]]
        corsa(ME, q, [(0.01, 15.36), (0.05, 15.40), (0.06, 15.47), (0.10, 15.50), (0.02, 15.56)], -0.6)
        quadro(CO, s * 4.80, -0.25, 15.52, [(0.0, 0.42), (0.14, 0.30), (0.22, 0.24), (0.26, 0.24)])
        pinnacolo(s * 4.80, -0.25, 15.76, 0.98)
        linea = curva([(s * 4.30, 15.44), (s * 3.95, 15.36), (s * 3.55, 15.38), (s * 3.20, 15.60), (s * 2.95, 15.92), (s * 2.86, 16.20)], 4)
        sol(True)
        for (xa, za), (xb, zb2) in zip(linea, linea[1:]):
            q = [(xa, zf), (xa, za), (xb, zb2), (xb, zf)]
            prism(M, q if s > 0 else q[::-1], -0.80, 0.0)
        sol(False)
        nastro(ME, linea, 0.15, -0.82, 0.07)
        nastro(CO, [(x + s * 0.02, z + 0.07) for x, z in linea], 0.03, -0.84, 0.09)
        for x, z, r in ((4.20, 15.62, 0.24), (3.00, 16.22, 0.15)):
            disc(ME, s * x, z, r, -0.80, 0.06, seg=14)
            chiocciola(ME, s * x, z, r, 0.06, 0.12, s=s, giri=1.6, spesso=0.32)
        # falda del frontone, spezzata in mezzo
        a, b = (1.68, 17.02), (0.60, 17.72)
        prism(M, [(s * 1.62, 16.88), (s * 0.55, 16.88), (s * 0.55, 17.62), (s * 1.62, 16.94)][::s], -0.80, 0.0)
        for giu, h, sp, mat in ((0.16, 0.10, 0.06, ME), (0.07, 0.10, 0.13, ME), (0.0, 0.06, 0.18, CO)):
            nastro(mat, [(s * a[0], a[1] - giu), (s * b[0], b[1] - giu)], h, -0.84, sp)
    prism(M, [(-0.55, 16.88), (0.55, 16.88), (0.55, 17.36), (0.36, 17.62), (0.16, 17.86), (-0.16, 17.86), (-0.36, 17.62), (-0.55, 17.36)], -0.75, 0.02)
    for a, b in (((-0.13, 17.84), (0.13, 17.84)), ((0.17, 18.70), (-0.17, 18.70))):        # croce patente di pietra
        prism(CO, [a, b, (0.055 if b[0] > 0 else -0.055, 18.30), (-0.055 if a[0] < 0 else 0.055, 18.30)], -0.42, -0.24)
    for s in (-1, 1):
        prism(CO, [(s * 0.03, 18.24), (s * 0.40, 18.13), (s * 0.40, 18.47), (s * 0.03, 18.36)][::s], -0.42, -0.24)
    box(ST, -0.30, 0.30, 15.45, 16.12, -0.05, 0.02)


def pinnacolo(x, d, z, k):
    """acroterio a goccia dei piedritti."""
    lathe(CO, x, d, z, [(0.0, 0.13), (0.05, 0.22), (0.18, 0.25), (0.30, 0.20), (0.40, 0.10), (0.46, 0.10), (0.52, 0.15), (0.64, 0.13), (0.80, 0.09), (0.94, 0.03)], k=k, seg=10)


# ---- torre dell'orologio -------------------------------------------------------------------------------------------------
TX, TD, TL = -13.66, -2.30, 2.13                           # asse, centro in profondità, mezza canna


def torre(D, S, sol):
    cx, cy, ux, uy, nx, ny = base = kit.frame[:]
    ox, oy = cx + ux * TX + nx * TD, cy + uy * TX + ny * TD
    b = 2.36                                               # mezza base
    sol(True)
    box(TB, TX - b + 0.14, TX + b - 0.14, -TERRA, 3.4, TD - b + 0.14, TD + b - 0.14)
    box(TO, TX - TL + 0.02, TX + TL - 0.02, 3.4, 15.0, TD - TL + 0.02, TD + TL - 0.02)
    sol(False)
    # quattro facce: davanti, verso la piazza, dietro, verso la chiesa
    for k, (ax, ay, bx, by) in enumerate(((ux, uy, nx, ny), (nx, ny, -ux, -uy), (-ux, -uy, -nx, -ny), (-nx, -ny, ux, uy))):
        kit.frame[:] = [ox + bx * b, oy + by * b, ax, ay, bx, by]
        if k < 2:
            faccia_bassa(b, k == 1)
        kit.frame[:] = [ox + bx * TL, oy + by * TL, ax, ay, bx, by]
        faccia_alta(k < 2, D, S if k == 0 else None)
    kit.frame[:] = base
    giro = lambda h: [(TX - h, TD - h), (TX - h, TD + h), (TX + h, TD + h), (TX + h, TD - h), (TX - h, TD - h)]
    for mat, h, prof in ((TO, TL + 0.02, [(0.10, 3.62), (0.14, 3.70), (0.14, 3.92), (0.20, 3.95), (0.22, 4.02), (0.18, 4.09), (0.02, 4.13)]),
                         (TO, TL, [(0.0, 14.22), (0.05, 14.25), (0.06, 14.33), (0.10, 14.36), (0.12, 14.44), (0.03, 14.48)]),
                         (TO, TL, [(0.0, 14.90), (0.05, 14.96), (0.08, 15.08), (0.13, 15.12), (0.27, 15.20), (0.29, 15.30)]),
                         (TN, TL, [(0.29, 15.30), (0.32, 15.36), (0.35, 15.48), (0.37, 15.58)])):
        corsa(mat, giro(h), prof, -0.3)
    lastra(TG, [(TX - 2.42, TD - 2.42), (TX + 2.42, TD - 2.42), (TX + 2.42, TD + 2.42), (TX - 2.42, TD + 2.42)], 15.50, 15.62)
    cella(sol)


def faccia_bassa(h, piazza):
    """base a bugne con l'arco cieco (o la porta, verso la piazza) e la cornice a sopracciglio."""
    luce, zi, fr = (0.56, 2.05, 0.32) if piazza else (0.68, 2.36, 0.21)
    box(IN, -h - 0.05, h + 0.05, -TERRA, 0.10, -0.2, 0.05)
    cima = kit.arc_pts(0.0, zi, luce, fr, 0, math.pi, 10)
    if piazza:
        box(PE, -luce, luce, 0.0, zi, -0.20, -0.16)
        prism(PE, cima, -0.20, -0.16)
        for x in (-0.28, 0.0, 0.28):
            box(BU, x - 0.012, x + 0.012, 0.0, zi + 0.2, -0.16, -0.15)
    passo = (3.12 - 0.10) / 6
    for i in range(6):                                     # corsi di bugne, coi pilastri d'angolo un po' più in fuori
        z0, z1 = 0.10 + passo * i, 0.10 + passo * (i + 1) - 0.045
        for s in (-1, 1):
            box(TB, *X(s, h - 0.84, h + 0.06), z0, z1, -0.3, 0.09)
            if z1 < zi:
                box(TB, *X(s, luce, h - 0.88), z0, z1, -0.25, 0.03)
            else:
                box(TB, *X(s, luce + 0.42, h - 0.88), z0, z1, -0.25, 0.03)
                if z0 < zi:
                    box(TB, *X(s, luce, luce + 0.42), z0, zi, -0.25, 0.03)
    if not piazza:
        box(ZO, -luce, luce, 0.10, zi, -0.3, -0.13)
        prism(ZO, cima, -0.3, -0.13)
        nastro(OM, [(-luce, 0.10), (-luce, zi)] + cima[::-1] + [(luce, zi), (luce, 0.10)], 0.03, -0.14, -0.12)
    for a0, a1, r, d in ((8, 42, 0.0, 0.05), (45, 72, 0.0, 0.05), (75, 105, 0.0, 0.09), (108, 135, 0.0, 0.05), (138, 172, 0.0, 0.05)):      # cunei
        t0, t1 = math.radians(a0), math.radians(a1)
        alto = min(3.36, 3.14 + 0.24 * math.sin((t0 + t1) / 2) ** 6)
        k = lambda t: min((alto - zi) / max(0.05, math.sin(t)), 1.10 / max(0.05, abs(math.cos(t))))
        prism(TB, [(luce * math.cos(t0), zi + fr * math.sin(t0)), (k(t0) * math.cos(t0), zi + k(t0) * math.sin(t0)), (k(t1) * math.cos(t1), zi + k(t1) * math.sin(t1)),
                   (luce * math.cos(t1), zi + fr * math.sin(t1))], -0.25, d)
    box(TB, -h, h, 3.0, 3.42, -0.3, -0.02)
    ciglio = [(-h - 0.10, 3.28), (-1.50, 3.28), (-1.05, 3.33), (-0.55, 3.48), (0.0, 3.54), (0.55, 3.48), (1.05, 3.33), (1.50, 3.28), (h + 0.10, 3.28)]
    linea = [ciglio[0]] + curva(ciglio[1:-1], 4) + [ciglio[-1]]
    nastro(TB, [(x, z - 0.10) for x, z in linea], 0.12, -0.3, 0.10)
    nastro(TO, linea, 0.12, -0.3, 0.20)
    nastro(TN, [(x * 1.03, z + 0.10) for x, z in linea], 0.10, -0.3, 0.30)
    base = [(x, z + 0.13) for x, z in linea]               # il dado sopra, che riempie fino alla canna
    prism(TO, base + [(h + 0.1, 3.70), (-h - 0.1, 3.70)], -0.4, -0.04)


def faccia_alta(orologio, D, S):
    """canna: specchiatura con tre costole, orologio, stemma."""
    z0 = 4.05
    box(TO, -TL, TL, z0, 15.0, -0.4, 0.0)
    for c in (-1.38, -0.46, 0.46, 1.38):                   # quattro listelli, con l'ombra ai lati
        zt = 11.66 if orologio and abs(c) < 1 else 14.02   # i due in mezzo si fermano sotto l'orologio
        box(TO, c - 0.165, c + 0.165, z0, zt, -0.1, 0.07)
        for q in (-0.18, 0.18):
            box(OM, c + q - 0.018, c + q + 0.018, z0, zt, -0.1, 0.006)
    box(TO, -1.56, 1.56, 14.02, 14.24, -0.1, 0.07)
    if not orologio:
        return
    zc, r = 12.80, 1.09
    tornito(TO, 0.0, zc, [(r, -0.15), (r, 0.05), (r - 0.03, 0.10), (r - 0.10, 0.13), (r - 0.15, 0.10), (r - 0.16, 0.0)], seg=36)
    disc(CL, 0.0, zc, r - 0.12, -0.15, 0.05, seg=36)
    for h in range(1, 13):
        t = math.pi / 2 - math.pi * h / 6
        x, z = 0.74 * math.cos(t), zc + 0.74 * math.sin(t)
        kit.inscription(str(h), x - 0.12, x + 0.12, z, 0.20, 0.054, mat=NE, res=2)
    for t, ln, w in ((math.radians(-24), 0.50, 0.06), (math.radians(176), 0.76, 0.045)):       # le quattro meno un quarto
        ca, sa = math.cos(t), math.sin(t)
        prism(NE, [(x * ca - z * sa, zc + x * sa + z * ca) for x, z in ((-0.14, -w), (ln, -w * 0.4), (ln, w * 0.4), (-0.14, w))], 0.065, 0.085)
    disc(NE, 0.0, zc, 0.06, 0.05, 0.10, seg=10)
    box(TO, -0.42, 0.42, zc - r - 0.10, zc - r + 0.03, -0.1, 0.08)
    if S:                                                  # stemma del Comune con la data, sotto la sua mensola
        box(TG, -0.36, 0.36, 4.12, 4.52, -0.1, 0.12)
        box(TG, -0.41, 0.41, 4.10, 4.17, -0.1, 0.16)
        kit.inscription("A.D.", -0.2, 0.2, 4.42, 0.10, 0.125, mat=OM, res=1)
        kit.inscription("1884", -0.24, 0.24, 4.26, 0.13, 0.125, mat=OM, res=1)
        posa(ZO, S["stemma_corona"], 0.0, 4.98, -0.02, 0.92)
        box(TG, -0.34, 0.34, 5.42, 5.50, -0.1, 0.24)
        box(TN, -0.39, 0.39, 5.50, 5.60, -0.1, 0.30)


def cella(sol):
    """cella campanaria a vela, sul filo davanti della torre: zoccolo curvo, arco con due campane, timpanetto, palla, banderuola."""
    fr = TD + TL + 0.02                                    # filo davanti
    dt = fr - 0.92
    mezzo = [(2.24, 15.60), (2.24, 15.88), (2.12, 16.12), (1.92, 16.28), (1.62, 16.42), (1.36, 16.58), (1.16, 16.84), (1.10, 17.10)]
    linea = curva([(TX + x, z) for x, z in mezzo[1:]], 3)
    profilo = [(TX - 2.24, 15.60), (TX + 2.24, 15.60)] + linea + [(2 * TX - x, z) for x, z in linea[::-1]]
    sol(True)
    prism(TG, profilo, dt - 0.10, fr)
    kit.add(TG, [kit.P(TX - 2.24, 15.6, dt), kit.P(TX + 2.24, 15.6, dt), kit.P(TX + 1.1, 17.0, dt), kit.P(TX - 1.1, 17.0, dt),
                 kit.P(TX - 2.24, 15.6, TD - 2.2), kit.P(TX + 2.24, 15.6, TD - 2.2), kit.P(TX + 1.6, 15.78, TD - 2.0), kit.P(TX - 1.6, 15.78, TD - 2.0)],
            [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7], [0, 3, 7, 4], [2, 1, 5, 6], [1, 0, 4, 5]])
    w, luce = 1.04, 0.44
    for s in (-1, 1):
        box(TG, *sorted((TX + s * luce, TX + s * w)), 17.1, 19.30, dt, fr - 0.04)
    sol(False)
    for q in (-1, 1):                                      # filo inciso che segue la curva dello zoccolo
        nastro(TN, [(TX + q * (x - TX) * 0.90, z - 0.10) for x, z in linea[2:]], 0.04, fr, fr + 0.012)
    arco_muro(TG, TX, 18.96, luce, TX - w, TX + w, 20.92, dt, fr - 0.04, 12)
    gira = [(TX - w, dt), (TX - w, fr - 0.04), (TX + w, fr - 0.04), (TX + w, dt), (TX - w, dt)]
    for s in (-1, 1):                                      # basi, specchi e imposte dei due piedritti
        a, b = sorted((TX + s * luce, TX + s * w))
        p = [(a, dt), (a, fr - 0.04), (b, fr - 0.04), (b, dt), (a, dt)]
        corsa(TG, p, [(0.07, 17.08), (0.07, 17.20), (0.03, 17.28)], -0.1)
        corsa(TG, p, [(0.01, 19.20), (0.05, 19.24), (0.09, 19.32), (0.09, 19.36)], -0.1)
        nastro(TN, [(a + 0.10, 17.45), (a + 0.10, 19.0)], 0.03, fr - 0.04, fr - 0.03)
        nastro(TN, [(b - 0.10, 17.45), (b - 0.10, 19.0)], 0.03, fr - 0.04, fr - 0.03)
        nastro(TN, [((a + b) / 2 + 0.12 * math.cos(math.pi * k / 6), 19.12 - 0.12 * math.sin(math.pi * k / 6)) for k in range(7)], 0.03, fr - 0.04, fr - 0.025)
    arco(TG, TX, 18.96, luce + 0.14, luce + 0.14, 0.14, fr - 0.06, fr, n=14)
    corsa(TG, gira, [(0.01, 20.10), (0.05, 20.13), (0.05, 20.20), (0.10, 20.26), (0.10, 20.32), (0.02, 20.36)], -0.1)
    corsa(TG, gira, [(0.02, 20.82), (0.05, 20.86), (0.07, 20.98), (0.12, 21.04)], -0.4)
    corsa(TN, gira, [(0.12, 21.04), (0.14, 21.12), (0.16, 21.20)], -0.4)
    cima = [(1.00, 21.20), (0.98, 21.42), (0.80, 21.56), (0.60, 21.62), (0.42, 21.78), (0.28, 22.06), (0.17, 22.24)]
    linea = curva([(TX + x, z) for x, z in cima], 3)
    prism(TG, linea + [(2 * TX - x, z) for x, z in linea[::-1]], dt + 0.10, fr - 0.10)
    for s in (-1, 1):
        chiocciola(TG, TX + s * 0.42, 21.45, 0.16, fr - 0.10, fr - 0.04, s=s, giri=1.2, spesso=0.4)
    ball(TG, TX, 22.42, (dt + fr) / 2, 0.24, seg=12)
    c = (dt + fr) / 2
    tube(FE, (TX, 22.6, c), (TX, 23.7, c), 0.025, seg=5)   # banderuola
    prism(FE, [(TX + 0.03, 23.25), (TX + 0.52, 23.22), (TX + 0.40, 23.36), (TX + 0.52, 23.52), (TX + 0.03, 23.50)], c - 0.01, c + 0.01)
    prism(FE, [(TX - 0.36, 23.34), (TX - 0.03, 23.30), (TX - 0.03, 23.42)], c - 0.01, c + 0.01)
    for z, k in ((18.52, 0.80), (17.72, 1.0)):             # due campane, una sopra l'altra
        tube(BR, (TX - luce, z + 0.14, c), (TX + luce, z + 0.14, c), 0.035, seg=5)
        campana(TX, c, z - 0.42 * k, k)


def campana(x, d, z, k):
    lathe(BR, x, d, z, [(0.0, 0.29), (0.05, 0.29), (0.10, 0.245), (0.26, 0.19), (0.42, 0.165), (0.50, 0.11), (0.53, 0.04)], k=k, seg=12)
    ball(NE, x, z - 0.01, d, 0.05 * k, seg=6)


# ---- sagrato -------------------------------------------------------------------------------------------------------------
def sagrato(sol):
    pianta = [(-8.95, -0.6)] + SAGRATO_SX + SAGRATO_DX + [(W - 0.05, -0.6)]
    sol(True)
    lastra(GR, pianta, -TERRA, 0.0)
    # scala grande: nove alzate, fra i due fianchi che si aprono; gli ultimi tre gradini escono e si allargano
    alz, ped = TERRA / 9, 0.31
    (xa, da), (xb, db), (xc, dc), (xd, dd) = SAGRATO_SX[-1], SAGRATO_SX[-2], SAGRATO_DX[0], SAGRATO_DX[1]
    lato = lambda a, da, b, db, d: a + (b - a) * (d - da) / (db - da)
    for i in range(1, 9):
        d = 3.80 + ped * i
        e = 0.45 + 0.22 * (i - 7) if i >= 7 else 0.0
        f = min(d, 6.1)
        lastra(GR, [(xa, 3.5), (xc, 3.5), (lato(xc, dc, xd, dd, f) + e, f), (lato(xc, dc, xd, dd, f) + e, d), (lato(xa, da, xb, db, f) - e, d), (lato(xa, da, xb, db, f) - e, f)][::-1], -TERRA, -alz * i)
    for i in range(1, 11):                                 # scaletta lungo la facciata, verso la torre: due gradini in più, lì la piazza è più bassa di 28 cm
        box(GR, -8.95 - 0.30 * i, -8.90, -TERRA - FONDO, 0.002 - alz * i, -0.55, 2.10)
    sol(False)
    for i in range(1, 9):                                  # orlo del gradino, in ombra sotto
        d = 3.80 + ped * i
        f = min(d, 6.1)
        e = 0.45 + 0.22 * (i - 7) if i >= 7 else 0.0
        a, b = lato(xa, da, xb, db, f) - e, lato(xc, dc, xd, dd, f) + e
        box(CE, a, b, -alz * i - 0.045, -alz * i + 0.004, d - 0.05, d + 0.03)
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    G = lambda p: (cx + ux * p[0] + nx * p[1], cy + uy * p[0] + ny * p[1])
    for lista in (SAGRATO_SX, SAGRATO_DX):
        for i, (p, q) in enumerate(zip(lista, lista[1:])):
            h = kit.set_frame(G(p), G(q))
            parapetto(h, sol, tondi=math.dist(p, q) > 2.5)
            kit.frame[:] = base
        for i, p in enumerate(lista):                      # pilastrini, girati a metà fra i due tratti
            a, b = lista[max(0, i - 1)], lista[min(len(lista) - 1, i + 1)]
            ln = math.dist(a, b)
            e = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
            if p == lista[-1] and lista is SAGRATO_DX:
                continue
            g = G(p)
            kit.set_frame((g[0] - ux * e[0] - nx * e[1], g[1] - uy * e[0] - ny * e[1]), (g[0] + ux * e[0] + nx * e[1], g[1] + uy * e[0] + ny * e[1]))
            sol(True)
            box(BI, -0.25, 0.25, 0.0, 0.98, -0.34, 0.06)
            sol(False)
            box(IN, -0.33, 0.33, -TERRA, -0.12, -0.42, 0.13)
            box(CE, -0.38, 0.38, -0.12, 0.10, -0.46, 0.19)
            box(BI, -0.31, 0.31, 0.95, 1.06, -0.40, 0.12)
            box(BI, -0.16, 0.16, 0.24, 0.84, 0.06, 0.085)
            if i not in (0, len(lista) - 1) or lista is SAGRATO_DX:
                vaso(0.0, -0.14, 1.06, i)
            kit.frame[:] = base
    for s, p, q in ((-1, SAGRATO_SX[-1], SAGRATO_SX[-2]), (1, SAGRATO_DX[0], SAGRATO_DX[1])):     # corrimano di ferro
        a, b = (p[0] - s * 0.40, p[1] + 0.1), (q[0] - s * 0.42, q[1] + 0.25)
        for (x, d), z in ((a, 0.0), (b, -1.42)):
            tube(FE, (x, z - 0.15, d), (x, z + 0.92, d), 0.022, seg=5)
        tube(FE, (a[0], 0.92, a[1]), (b[0], -0.50, b[1]), 0.026, seg=6)


def parapetto(h, sol, tondi):
    """un tratto di muro del sagrato: zoccolo, specchi col tondo, cordolo, balaustri a pera e cimasa."""
    sol(True)
    box(IN, -h, h, -TERRA, -0.10, -0.3, 0.04)
    box(BI, -h, h, 0.0, 0.98, -0.24, -0.04)
    sol(False)
    kit.parts[BI] = (kit.parts[BI][0][:-8], kit.parts[BI][1][:-6])      # la lastra piena serve solo alle collisioni
    box(IN, -h, h, -TERRA, -1.18, -0.3, 0.09)
    box(IN, -h, h, -1.18, -1.12, -0.3, 0.06)
    box(CE, -h, h, -0.10, 0.08, -0.34, 0.12)
    box(CE, -h, h, -0.16, -0.10, -0.3, 0.08)
    w = h - 0.50
    if w > 0.3:                                            # specchio inciso, col tondo in mezzo
        for z in (-0.98, -0.36):
            box(OM, -w, w, z - 0.012, z + 0.012, 0.03, 0.048)
        for x in (-w, w):
            box(OM, x - 0.012, x + 0.012, -0.98, -0.36, 0.03, 0.048)
        if tondi:
            nastro(OM, [(0.27 * math.cos(math.pi * k / 10), -0.67 + 0.27 * math.sin(math.pi * k / 10)) for k in range(21)], 0.024, 0.03, 0.048)
    box(BI, -h, h, 0.08, 0.16, -0.27, 0.0)
    box(BI, -h, h, 0.84, 0.90, -0.27, 0.0)
    box(BI, -h, h, 0.90, 0.99, -0.33, 0.06)
    w = h - 0.25
    n = max(1, round(2 * w / 0.255))
    for k in range(n):
        x = -w + 2 * w * (k + 0.5) / n
        box(BI, x - 0.085, x + 0.085, 0.16, 0.22, -0.225, -0.055)
        lathe(BI, x, -0.14, 0.22, [(0.0, 0.055), (0.05, 0.075), (0.16, 0.10), (0.26, 0.085), (0.40, 0.045), (0.46, 0.04), (0.48, 0.06), (0.52, 0.06), (0.54, 0.045), (0.58, 0.05)], seg=8)
        box(BI, x - 0.075, x + 0.075, 0.79, 0.84, -0.215, -0.065)


def vaso(x, d, z, seme):
    """vaso di coccio coi fiori viola."""
    rng = random.Random(seme * 7 + 1)
    lathe(VA, x, d, z, [(0.0, 0.13), (0.16, 0.19), (0.17, 0.22), (0.22, 0.22)], seg=10)
    for k in range(9):
        t, r = 2.4 * k, 0.16 * math.sqrt(k / 9)
        ball(FL if k % 3 else FO, x + r * math.cos(t), z + 0.27 + rng.uniform(-0.02, 0.06), d + r * math.sin(t), rng.uniform(0.07, 0.10), seg=6)


# ---- canonica, campanile, corpo della chiesa -----------------------------------------------------------------------------
def canonica(sol, G, base):
    """le tre case dell'arciprete lungo la piazza. Nel piano di lavoro s = metri dal filo della torre, verso nord."""
    h = kit.set_frame(G((-17.05, -31.3)), G((-16.42, 0.0)))
    s_ = lambda s: h - s                                   # x del piano per la distanza s dal davanti
    f = kit.frame[:]
    sol(True)
    box(OC, s_(6.15), s_(4.2), -TERRA, 7.0, -4.6, 0.0)
    box(OC, s_(15.7), s_(6.15), -TERRA, 10.45, -5.6, 0.0)
    box(OC, s_(18.1), s_(15.7), -TERRA, 9.4, -5.6, 0.0)
    box(OC, s_(19.4), s_(15.7), 9.4, 10.95, -5.6, -0.7)
    box(OC, -h, s_(18.1), -TERRA, 8.60, -5.6, 0.0)
    box(OC, -h, s_(18.1), 8.60, 9.45, -0.45, -0.12)
    box(OC, -h, -h + 0.3, 8.60, 9.45, -5.6, -0.12)
    sol(False)
    for a, b, z, d0, d1 in ((4.2, 6.10, 7.0, -4.7, 0.10), (6.10, 15.75, 10.45, -5.7, 0.08), (15.75, 19.45, 10.95, -5.7, -0.62), (18.1, 31.3, 9.45, -0.5, -0.06)):
        box(CO, s_(b), s_(a) + 0.04, z, z + 0.09, d0, d1)
    for a, b, z in ((4.2, 6.15, 7.0), (6.15, 15.7, 10.45), (15.7, 18.1, 9.40), (15.7, 19.4, 10.95), (18.1, 31.25, 8.60)):
        box(TE, s_(b) + 0.05, s_(a) - 0.05, z, z + (0.12 if z != 8.60 else 0.06), -4.5 if z == 7.0 else -5.5, -0.15 if z != 10.95 else -0.8)
    box(CO, s_(18.1), s_(15.7), 9.40, 9.54, -0.75, 0.05)
    box(OC, s_(16.15), s_(15.70), -TERRA, 10.45, -0.1, 0.06)                              # lesena fra i due corpi
    for a, b, d in ((8.38, 8.50, 0.08), (8.50, 8.62, 0.22)):                              # cornicione giallo del corpo basso
        box(GI, -h - d, s_(17.9), a, b, -0.4, d)
    box(CO, -h - 0.36, s_(17.85), 8.62, 8.76, -0.4, 0.36)
    box(GI, -h, s_(16.2), 4.00, 5.05, -0.1, 0.012)
    box(GI, -h - 0.08, s_(16.2), 3.86, 4.02, -0.2, 0.10)
    box(ZO, -h - 0.03, s_(4.2), -TERRA, -0.85, -0.2, 0.03)
    for a in (6.4, 19.0):                                  # pluviali
        tube(PB if a > 10 else OC, (s_(a), -TERRA, 0.09), (s_(a), 7.6 if a > 10 else 6.9, 0.09), 0.05, seg=6)

    def finestra(s0, s1, z0, z1, tipo, balcone=False):
        a, b = s_(s1), s_(s0)
        for x0, x1 in ((a - 0.20, a), (b, b + 0.20)):
            box(GI, x0, x1, z0, z1 + 0.20, -0.05, 0.03)
        box(GI, a, b, z1, z1 + 0.20, -0.05, 0.03)
        box(BU, a, b, z0, z1, -0.05, 0.006)
        if tipo == "persiana":
            for x0, x1 in ((a + 0.02, (a + b) / 2 - 0.01), ((a + b) / 2 + 0.01, b - 0.02)):
                box(PE, x0, x1, z0 + 0.02, z1 - 0.02, 0.0, 0.05)
        elif tipo == "grata":
            n = max(3, round((b - a) / 0.14))
            for k in range(n + 1):
                tube(FE, (a + (b - a) * k / n, z0, 0.05), (a + (b - a) * k / n, z1, 0.05), 0.012, seg=4)
            for k in range(1, max(2, round((z1 - z0) / 0.3))):
                z = z0 + (z1 - z0) * k / max(2, round((z1 - z0) / 0.3))
                tube(FE, (a, z, 0.05), (b, z, 0.05), 0.010, seg=4)
        else:                                              # vetrata con le bacchette
            box(PB, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, z0, z1, 0.0, 0.02)
            for k in (1, 2, 3):
                box(PB, a, b, z0 + (z1 - z0) * k / 4 - 0.012, z0 + (z1 - z0) * k / 4 + 0.012, 0.0, 0.02)
        if not balcone:
            box(GI, a - 0.22, b + 0.22, z0 - 0.09, z0, -0.05, 0.10)
            return
        a, b = a - 0.68, b + 0.68
        box(GI, a, b, z0 - 0.22, z0 - 0.08, -0.05, 0.62)
        box(CO, a - 0.05, b + 0.05, z0 - 0.08, z0, -0.05, 0.68)
        for (x0, d0), (x1, d1) in (((a, 0.0), (a, 0.62)), ((a, 0.62), (b, 0.62)), ((b, 0.62), (b, 0.0))):
            for z in (z0 + 0.10, z0 + 1.02):
                tube(FE, (x0, z, d0), (x1, z, d1), 0.018, seg=4)
            n = max(2, round(math.dist((x0, d0), (x1, d1)) / 0.13))
            for k in range(n + 1):
                x, d = x0 + (x1 - x0) * k / n, d0 + (d1 - d0) * k / n
                tube(FE, (x, z0, d), (x, z0 + 1.02, d), 0.010, seg=4)

    finestra(8.62, 9.52, 5.86, 8.25, "vetri", True)
    finestra(13.22, 14.15, 5.76, 8.12, "persiana", True)
    finestra(4.86, 5.62, 3.70, 5.20, "grata")
    finestra(8.52, 9.20, 3.96, 4.96, "grata")
    finestra(13.35, 14.05, 3.76, 4.70, "grata")
    finestra(16.32, 16.85, 6.52, 7.12, "vetri")
    finestra(16.42, 17.22, 3.20, 3.80, "grata")
    finestra(20.45, 21.35, 5.22, 6.72, "persiana")
    finestra(25.05, 25.95, 5.20, 6.70, "vetri")
    finestra(28.80, 29.55, 5.22, 6.60, "vetri")
    for c, mat in ((25.6, PE), (29.0, PE), (21.3, PE)):    # portoni a terra, nascosti dagli alberi nella foto
        x, w, z = s_(c), 0.72, 0.65
        box(BU, x - w, x + w, -TERRA, z, -0.05, 0.01)
        half_disc(BU, x, z, w, -0.05, 0.01, seg=10)
        box(mat, x - w + 0.03, x - 0.01, -TERRA, z, 0.0, 0.05)
        box(mat, x + 0.01, x + w - 0.03, -TERRA, z, 0.0, 0.05)
        arco(GI, x, z, w + 0.18, w + 0.18, 0.18, -0.05, 0.05, n=12)
        for q in (-1, 1):
            box(GI, *sorted((x + q * w, x + q * (w + 0.18))), -TERRA, z, -0.05, 0.05)
    kit.frame[:] = f
    # testata nord, senza finestre conosciute: solo le cornici
    kit.frame[:] = base


def campanile(sol):
    """campanile a pianta quadrata del 1831, dietro la canonica."""
    x0, x1, d0, d1, z = -13.95, -10.80, -18.70, -15.60, 16.42
    xm, dm, r = (x0 + x1) / 2, (d0 + d1) / 2, 0.50
    cx, cy, ux, uy, nx, ny = base = kit.frame[:]
    sol(True)
    box(CA, x0, x1, 5.0, 13.9, d0, d1)
    for a, b, c, d in ((x0, x0 + 0.50, d0, d0 + 0.50), (x1 - 0.50, x1, d0, d0 + 0.50), (x0, x0 + 0.50, d1 - 0.50, d1), (x1 - 0.50, x1, d1 - 0.50, d1)):
        box(CA, a, b, 13.9, z, c, d)
    box(CA, x0 + 0.2, x1 - 0.2, 16.2, z, d0 + 0.2, d1 - 0.2)
    sol(False)
    ox, oy = cx + ux * xm + nx * dm, cy + uy * xm + ny * dm
    h = (x1 - x0) / 2
    for ax, ay, bx, by, q, w in ((ux, uy, nx, ny, d1 - dm, h), (nx, ny, -ux, -uy, h, d1 - dm), (-ux, -uy, -nx, -ny, d1 - dm, h), (-nx, -ny, ux, uy, h, d1 - dm)):
        kit.frame[:] = [ox + bx * q, oy + by * q, ax, ay, bx, by]
        for s in (-1, 1):
            box(CA, *X(s, r, w), 13.9, 15.58, -0.45, 0.0)
            box(CA, *X(s, w - 0.46, w + 0.05), 5.0, 15.55, -0.3, 0.06)                   # paraste d'angolo coi capitelli
            box(ME, *X(s, w - 0.50, w + 0.10), 15.55, 15.66, -0.3, 0.11)
            box(ME, *X(s, w - 0.53, w + 0.14), 15.66, 15.80, -0.3, 0.16)
            box(CA, *X(s, w - 0.46, w + 0.05), 15.80, z, -0.3, 0.06)
            box(ME, *X(s, w - 0.52, w + 0.12), 12.76, 12.90, -0.3, 0.14)
        arco_muro(CA, 0.0, 15.58, r, -w, w, z, -0.45, 0.0, 10)
        box(ME, -w, w, 12.90, 13.02, -0.3, 0.12)
        box(ME, -r - 0.12, r + 0.12, 13.80, 13.92, -0.45, 0.10)
        arco(ME, 0.0, 15.58, r + 0.10, r + 0.10, 0.10, -0.02, 0.03, n=12)
        for a, b, k, mat in ((16.42, 16.52, 0.10, ME), (16.52, 16.64, 0.22, ME), (16.64, 16.82, 0.38, CO)):
            box(mat, -w - k, w + k, a, b, -0.6, k)
        box(CA, -w - 0.02, w + 0.02, 16.82, 17.02, -0.28, 0.0)                            # parapetto traforato
        n = 7
        for k in range(n + 1):
            x = -w + 0.12 + (2 * w - 0.24) * k / n
            box(CA, x - 0.12, x + 0.12, 17.02, 17.62, -0.24, -0.04)
        box(CA, -w - 0.04, w + 0.04, 17.62, 17.80, -0.30, 0.02)
        box(CO, -w - 0.06, w + 0.06, 17.80, 17.87, -0.32, 0.04)
    kit.frame[:] = base
    lastra(TE, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], 16.70, 16.86)
    for d in (d1 - 0.62, dm - 0.4):
        tube(FE, (xm - 0.6, 15.36, d), (xm + 0.6, 15.36, d), 0.04, seg=5)
        campana(xm, d, 14.52, 1.45)
    tornito(FE, xm + 0.30, 15.05, [(0.46, d1 - 0.40), (0.46, d1 - 0.36), (0.42, d1 - 0.36), (0.42, d1 - 0.40)], seg=16)
    wedge(CA, x0 - 1.5, x0 + 0.4, [(d1 - 0.4, 9.3), (d1 - 0.4, 12.4), (d1 - 1.2, 12.4), (d1 - 3.0, 10.4), (d1 - 3.0, 9.3)])      # torrino della scala


def corpo(sol, G, base):
    """navata, transetto, coro, navate laterali e stanze sul retro: pianta della Regione e tetti dall'ortofoto, altezze dalle foto; quelle che dalla piazza
    non si vedono (navate laterali e retro) dalle quote di gronda della Carta Tecnica, con il sagrato a 79,8 m sul mare."""
    ZN, ZA, ZS, ZR, ZL = 12.72, 9.20, 8.40, 8.00, 7.00     # navata, navate laterali, cappella a destra, retro a destra e a sinistra
    sol(True)
    box(CA, -5.05, 5.05, 0.0, ZN, -15.4, -1.0)
    box(CA, -11.2, 10.9, 0.0, ZN, -24.4, -15.4)
    box(CA, -5.05, 5.05, 0.0, ZN, -27.7, -24.4)
    lastra(CA, [(-W, -1.2), (-W, -15.4), (-5.0, -15.4), (-5.0, -1.2)][::-1], -TERRA, ZA)
    lastra(CA, [(5.0, -1.2), (5.0, -16.5), (11.40, -16.5), (W + 0.02, -1.2)], -TERRA, ZA)
    lastra(CA, [(10.5, -16.7), (10.5, -23.2), (15.45, -23.1), (15.19, -16.7)], -TERRA, ZS)
    lastra(CA, [(-11.4, -15.0), (-16.9, -30.9), (-4.4, -29.85), (-4.4, -24.0), (-11.0, -24.0)][::-1], -TERRA, ZL)
    lastra(CA, [(-4.4, -29.85), (4.57, -29.1), (4.68, -27.15), (9.87, -27.1), (9.84, -24.0), (-4.4, -24.0)][::-1], -TERRA, ZR)
    sol(False)
    # coperture: lastrico di chianche con il parapetto; volte leggermente a schiena
    for x0, x1, d0, d1, z in ((-5.05, 5.05, -15.4, -1.2, ZN), (-11.2, 10.9, -24.4, -15.4, ZN), (-5.05, 5.05, -27.7, -24.4, ZN)):
        box(TE, x0 + 0.3, x1 - 0.3, z, z + 0.05, d0 + 0.0, d1)
    prism(TE, [(-4.6, ZN)] + [(4.6 * math.cos(t), ZN + 0.55 * math.sin(t)) for t in (math.pi * k / 8 for k in range(7, 0, -1))] + [(4.6, ZN)], -24.4, -1.3)
    for x0, x1, d0, d1 in ((-5.05, -4.75, -15.4, -1.2), (4.75, 5.05, -15.4, -1.2), (-11.2, -10.9, -24.4, -15.4), (10.6, 10.9, -24.4, -15.4), (-11.2, -5.0, -15.7, -15.4), (5.0, 10.9, -15.7, -15.4),
                           (-11.2, -5.0, -24.4, -24.1), (5.0, 10.9, -24.4, -24.1), (-5.05, -4.75, -27.7, -24.4), (4.75, 5.05, -27.7, -24.4), (-5.05, 5.05, -27.7, -27.4)):
        box(CA, x0, x1, ZN, ZN + 0.36, d0, d1)
        box(CO, x0 - 0.05, x1 + 0.05, ZN + 0.36, ZN + 0.43, d0 - 0.05, d1 + 0.05)
    lathe(CA, -0.3, -25.7, ZN, [(0.0, 1.75), (0.35, 1.70), (0.75, 1.30), (1.0, 0.75)], seg=18)                      # cupolino del coro con l'occhio
    lathe(CA, -0.3, -25.7, ZN + 0.9, [(0.0, 0.62), (0.55, 0.62), (0.56, 0.72), (0.66, 0.72)], seg=14)
    lathe(BU, -0.3, -25.7, ZN + 1.5, [(0.0, 0.48), (0.075, 0.48)], seg=14)
    # pianerottolo più alto dietro la facciata, come si vede dalla piazza
    for s in (-1, 1):
        wedge(CA, *X(s, 4.65, 5.05), [(-0.5, 9.0), (-0.5, 14.02), (-1.6, 13.95), (-2.4, 13.72), (-3.35, 13.45), (-3.35, 9.0)][::-1])
        wedge(CO, *X(s, 4.60, 5.09), [(-0.6, 14.02), (-0.6, 14.09), (-1.6, 14.02), (-2.4, 13.79), (-3.40, 13.52), (-3.40, 13.45), (-2.4, 13.72), (-1.6, 13.95)][::-1])
        box(OM, *sorted((s * 5.05, s * 5.065)), 9.5, 13.94, -1.64, -1.60)
    cx, cy, ux, uy, nx, ny = base
    for s in (-1, 1):                                      # lunettoni della navata, contrafforti, fianchi delle navate laterali
        kit.frame[:] = [cx + s * 5.05 * ux - 8.3 * nx, cy + s * 5.05 * uy - 8.3 * ny, -s * nx, -s * ny, s * ux, s * uy]
        for c in (5.0 * s, 0.15 * s, -4.7 * s):            # x del fianco: + verso la piazza a destra, - a sinistra
            half_disc(BU, c, 11.42, 0.88, -0.05, 0.02, seg=14)
            box(BU, c - 0.88, c + 0.88, 10.9, 11.42, -0.05, 0.02)
            for q in (-0.30, 0.30):
                box(FE, c + q - 0.02, c + q + 0.02, 10.9, 12.2, 0.02, 0.05)
            arco(CA, c, 11.42, 1.02, 1.02, 0.14, -0.05, 0.55, n=14)
            for q in (-1, 1):
                box(CA, *sorted((c + q * 0.88, c + q * 1.02)), 10.9, 11.42, -0.05, 0.55)
            box(CA, c - 1.02, c + 1.02, 10.78, 10.9, -0.05, 0.62)
        for c in (2.5 * s, -2.3 * s, -7.0 * s):
            tube(CE, (c, ZA, 0.06), (c, ZN - 0.2, 0.06), 0.05, seg=6)
    kit.frame[:] = base
    for p, q, z, fin in (((W + 0.02, -1.0), (11.40, -16.5), ZA, 3), ((15.19, -16.7), (15.45, -23.1), ZS, 2), ((11.40, -16.6), (15.19, -16.7), ZS, 1), ((-4.4, -29.85), (4.57, -29.1), ZR, 2),
                         ((-W - 0.0, -15.4), (-W, -1.2), ZA, 0), ((15.45, -23.1), (10.5, -23.2), ZS, 0), ((9.84, -24.0), (9.87, -27.1), ZR, 0), ((-16.9, -30.9), (-4.4, -29.85), ZL, 0)):
        h = kit.set_frame(G(q), G(p)) if (p[0] > 9 or p[1] < -28) else kit.set_frame(G(p), G(q))
        if p[1] < -28:
            h = kit.set_frame(G(q), G(p))
        box(ZO, -h, h, -TERRA, -0.7, -0.2, 0.05)
        box(ME, -h, h, z - 0.32, z - 0.18, -0.2, 0.10)
        box(CO, -h, h, z - 0.18, z + 0.02, -0.3, 0.24)
        box(CA, -h, h, z, z + 0.26, -0.35, -0.02)
        box(CO, -h, h, z + 0.26, z + 0.33, -0.40, 0.03)
        for k in range(fin):
            c = -h + 2 * h * (k + 0.5) / fin
            zz = z - 3.1
            box(BU, c - 0.45, c + 0.45, zz, zz + 1.2, -0.05, 0.02)
            half_disc(BU, c, zz + 1.2, 0.45, -0.05, 0.02, seg=8)
            arco(ME, c, zz + 1.2, 0.58, 0.58, 0.13, -0.02, 0.06, n=10)
            for s in (-1, 1):
                box(ME, *sorted((c + s * 0.45, c + s * 0.58)), zz, zz + 1.2, -0.02, 0.06)
            box(ME, c - 0.66, c + 0.66, zz - 0.12, zz, -0.02, 0.12)
        if fin == 3:                                       # lesene del fianco sulla via
            for k in range(4):
                c = min(h - 0.3, max(-h + 0.3, -h + 2 * h * k / 3))
                box(CA, c - 0.3, c + 0.3, -TERRA, z - 0.32, -0.1, 0.07)
        kit.frame[:] = base
    # striscia intonacata fra la torre e la facciata, con la finestrella
    sol(True)
    box(CA, -11.8, -W + 0.05, -TERRA, 9.4, -4.5, -0.55)
    sol(False)
    box(CO, -11.8, -W + 0.05, 9.4, 9.50, -4.6, -0.45)
    box(BU, -11.05, -10.72, 3.10, 3.42, -0.6, -0.54)


# ---- arredo della piazza davanti al sagrato --------------------------------------------------------------------------------
def vasca(x, d, s):
    """vasca tonda di cemento; l'alberello è un leccio della libreria (campo "arredi" del luogo in world.json)."""
    z = s - TERRA
    lathe(CE, x, d, z, [(0.0, 0.62), (0.08, 0.80), (0.38, 0.92), (0.50, 0.92), (0.52, 0.78), (0.44, 0.76)], seg=16)
    lathe(BR, x, d, z + 0.40, [(0.0, 0.77), (0.07, 0.77)], seg=16)


# x, d e quanto il terreno lì sta sotto la base della chiesa (78,4 m): la piazza pende verso valle
VASCHE = ((-15.0, 5.4, -0.48), (-11.3, 7.3, -0.42), (-4.3, 10.4, -0.26), (4.6, 8.2, -0.06))
DISSUASORI = ((-8.6, 9.4, -0.35), (-6.5, 10.9, -0.31), (-2.2, 11.6, -0.19), (0.1, 11.5, -0.16), (2.3, 11.0, -0.11))


def arredo(sol):
    """vasche e paracarri con la catena; lampioni e alberelli li mette il gioco (campo "arredi" del luogo)."""
    for x, d, s in VASCHE:
        vasca(x, d, s)
    for x, d, s in DISSUASORI:
        lathe(CE, x, d, s - TERRA, [(0.0, 0.20), (0.42, 0.19), (0.55, 0.15), (0.63, 0.07)], seg=10)
    for (xa, da, sa), (xb, db, sb) in zip(DISSUASORI, DISSUASORI[1:]):
        if xb - xa > 3:                                    # il varco davanti alla scala
            continue
        pt = [(xa + (xb - xa) * t, -TERRA + sa + (sb - sa) * t + 0.45 - 0.9 * t * (1 - t), da + (db - da) * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        for p, q in zip(pt, pt[1:]):
            tube(FE, p, q, 0.016, seg=4)
    sol(True)
    v, f = kit.parts[CE]
    prima, facce = len(v), len(f)
    for x, d, s in VASCHE:
        lathe(CE, x, d, s - TERRA, [(0.0, 0.85), (0.52, 0.90)], seg=8)
    for x, d, s in DISSUASORI:
        box(CE, x - 0.17, x + 0.17, s - TERRA, s - TERRA + 0.6, d - 0.17, d + 0.17)
    sol(False)
    del v[prima:], f[facce:]                               # queste sagome servono solo alle collisioni


def collisioni(sol):
    """sagome semplici di facciata e torre: si toccano e basta, non si vedono."""
    prima = {m: (len(v), len(f)) for m, (v, f) in kit.parts.items()}
    sol(True)
    box(M, -W, W, 0.0, 7.95, -1.2, 0.0)
    box(M, -W, W, 7.70, 7.95, -1.0, 0.55)
    for s in (-1, 1):
        for a, b, d in BASSE:
            if b - a > 0.6:
                box(M, *X(s, a, b), 0.0, 7.70, -0.2, d)
        prism(M, [(s * x, z) for x, z in [(WA, 7.95), (9.40, 7.95), (9.40, 9.55), (8.72, 10.2), (7.9, 10.4), (7.1, 11.0), (WA, 12.6)]][::s], -0.85, 0.05)
        box(M, *X(s, 9.70, W), 7.95, 9.3, -0.8, 0.05)
        prism(M, [(s * x, z) for x, z in [(0.0, 14.2), (WT, 14.2), (WT, 15.5), (4.2, 15.5), (2.9, 15.9), (2.75, 16.7), (1.6, 16.95), (0.2, 17.85), (0.0, 17.85)]][::s], -0.8, 0.1)
    box(M, -WA, WA, 7.95, 14.2, -0.5, 0.1)
    box(M, -WT - 0.4, WT + 0.4, 13.85, 14.2, -0.9, 0.5)
    b, fr = 2.36, TD + TL
    box(TB, TX - b, TX + b, -TERRA, 3.45, TD - b, TD + b)
    box(TB, TX - TL, TX + TL, 3.45, 15.2, TD - TL, TD + TL)
    box(TB, TX - 2.45, TX + 2.45, 15.2, 15.6, TD - 2.45, TD + 2.45)
    prism(TB, [(TX + x, z) for x, z in ((-2.2, 15.6), (2.2, 15.6), (2.1, 16.1), (1.3, 16.6), (1.05, 17.1), (-1.05, 17.1), (-1.3, 16.6), (-2.1, 16.1))], fr - 0.95, fr)
    for s in (-1, 1):
        box(TB, *sorted((TX + s * 0.44, TX + s * 1.04)), 17.1, 19.3, fr - 0.92, fr)
    box(TB, TX - 1.04, TX + 1.04, 19.3, 21.2, fr - 0.92, fr)
    sol(False)
    for m, (v, f) in kit.parts.items():
        del v[prima.get(m, (0, 0))[0]:], f[prima.get(m, (0, 0))[1]:]


def main():
    kit.start()
    kit.set_frame((-W, FILO), (W, FILO))
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    G = lambda p: (cx + ux * p[0] + nx * p[1], cy + uy * p[0] + ny * p[1])
    sol = scultura.collisioni_inizio()
    diretto = kit.add
    kit.add = lambda mat, v, f: diretto(mat, [(x, y, z + TERRA if z > -TERRA + 1e-6 or z < -TERRA - 1e-6 else -FONDO) for x, y, z in v], f)
    sol(False)
    D, S = scultura.figure(), scultura.santi()
    muto = lambda si: None                                 # facciata e torre: collisioni a parte, fatte di poche scatole
    ordine_basso(D, S, muto)
    ordine_alto(D, S, muto)
    torre(D, S, muto)
    collisioni(sol)
    sagrato(sol)
    canonica(sol, G, base)
    campanile(sol)
    corpo(sol, G, base)
    arredo(sol)
    kit.add = diretto

    ob = kit.build(ID)
    if "bozza" not in sys.argv:                            # "-- bozza": salta la pulizia nei giri di prova
        for v in ob.data.vertices:                         # vasche, paracarri e catena scendono sotto lo zero: non sono sottoterra
            v.co.z += FONDO
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
        for v in ob.data.vertices:
            v.co.z -= FONDO
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("tuglie_cm_", 1721, {
        M: ("conci", 256, 12, 5, 0.035, 0.94, 0.06), ZO: ("conci", 128, 6, 3, 0.05, 0.90, 0.14), FR: ("rumore", 128, 0.07, 0.004), ME: ("rumore", 128, 0.08, 0.004), CO: ("rumore", 128, 0.20, 0.010),
        SC: ("rumore", 64, 0.05, 0.0), DE: ("rumore", 128, 0.05, 0.0), OM: ("rumore", 64, 0.08, 0.0), ST: ("rumore", 128, 0.06, 0.002), TO: ("conci", 256, 12, 7, 0.08, 1.15, 0.06),
        TB: ("conci", 256, 6, 3, 0.06, 0.93, 0.14), TG: ("rumore", 128, 0.16, 0.012), TN: ("rumore", 128, 0.20, 0.010), CL: ("rumore", 64, 0.03, 0.0), NE: ("rumore", 64, 0.04, 0.0),
        OC: ("colature", 256, 0.17, (0.84, 0.72, 0.54)), GI: ("rumore", 128, 0.10, 0.004), IN: ("colature", 256, 0.15, (0.80, 0.72, 0.60)), CA: ("colature", 256, 0.12, (0.74, 0.66, 0.54)),
        TE: ("conci", 128, 6, 5, 0.06, 0.88, 0.10), BI: ("rumore", 128, 0.09, 0.004), PV: ("rumore", 128, 0.10, 0.004), PE: ("rumore", 128, 0.05, 0.0), BU: ("rumore", 64, 0.05, 0.0),
        FE: ("rumore", 64, 0.06, 0.0), BR: ("rumore", 64, 0.14, 0.0), GR: ("conci", 128, 4, 2, 0.05, 0.88, 0.08), VE: ("rumore", 64, 0.30, 0.0), PB: ("rumore", 64, 0.05, 0.0),
        CE: ("rumore", 128, 0.16, 0.012), FO: ("rumore", 128, 0.30, 0.28), VA: ("rumore", 64, 0.10, 0.0), FL: ("rumore", 64, 0.25, 0.20)})
    scultura.righe(img[SC], 4, 0.66)
    scultura.righe(img[DE], 12, 0.52)
    persiane(img[PE])
    scultura.vesti(ob, img)
    ob["lod1_fermi"] = CL
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def persiane(img):
    """stecche orizzontali sulla texture delle persiane."""
    import numpy as np
    n = img.size[0]
    a = np.array(img.pixels[:], dtype=np.float32).reshape(n, n, 4)
    y = np.arange(n) * 8 % n
    a[..., :3] *= np.where(y < n * 0.28, 0.55, np.where(y > n * 0.80, 1.18, 1.0))[:, None, None].astype(np.float32)
    img.pixels[:] = np.clip(a, 0, 1).ravel()
    img.save()


main()
