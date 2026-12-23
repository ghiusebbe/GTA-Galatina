"""
Piazza Garibaldi a Tuglie, il lato alto (1912): la scalinata a sinistra del monumento, il muro ad archi in fondo e la strada alta dietro la chiesa.

    blender -b Modelli/tuglie_terrazza.blend --python Modelli/tuglie_terrazza.py            (-- bozza: senza la pulizia finale)
    blender -b Modelli/tuglie_terrazza.blend --python Tools/blender_landmark.py -- esporta

Pianta e quote dalla Carta Tecnica della Regione (piazza 78,4 m, in cima alla scalinata 84,1; da lì la strada alta scende verso la chiesa: quote del Database Topografico), alzati dalle foto: Tools/sorgenti/tuglie_chiesa_madre/LEGGIMI.md.
Il terreno a più livelli sta in Tools/sorgenti/terrapieni.json ("tuglie"): se cambia lì cambia anche qui.
Unità: metri; x e d come nella Chiesa Madre (x dall'asse della sua facciata, d verso la piazza), z dal selciato della piazza.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, lathe, prism, tube  # noqa: E402
from scultura import arco_muro, corsa, lastra  # noqa: E402

ID = "tuglie_terrazza"
PUNTO = (-30.5, -31.0)                                     # il punto del luogo in world.json
MU, BI, CO, GR, PO, VE, FE, CA, ZO, VA, FO, FI, LA = ("ttz_muro", "ttz_bianco", "ttz_cornice", "ttz_gradino", "ttz_porta", "ttz_vetro", "ttz_ferro", "ttz_calce",
                                                      "ttz_zoccolo", "ttz_vaso", "ttz_foglie", "ttz_fiori", "ttz_lapide")
kit.COLORS.update({MU: (0.92, 0.85, 0.68), BI: (0.97, 0.97, 0.96), CO: (0.80, 0.76, 0.67), GR: (0.82, 0.79, 0.73), PO: (0.27, 0.15, 0.11), VE: (0.13, 0.15, 0.17),
                   FE: (0.20, 0.21, 0.22), CA: (0.94, 0.93, 0.89), ZO: (0.95, 0.95, 0.93), VA: (0.97, 0.97, 0.95), FO: (0.20, 0.33, 0.12), FI: (0.70, 0.14, 0.12),
                   LA: (0.82, 0.81, 0.78)})
kit.TILE.update({MU: 2.4, BI: 3.0, CO: 2.0, GR: 2.0, PO: 1.0, VE: 1.0, FE: 1.0, CA: 5.0, ZO: 4.0, VA: 1.0, FO: 0.8, FI: 0.3, LA: 1.0})
SU = 5.7                                                   # la strada alta, in cima alla scalinata
FILO = -32.55                                              # faccia del muro ad archi
XA, XB = -42.62, -42.20                                    # muretto della scalinata: faccia di dentro e faccia sulla piazza
ARCHI = (-39.7, -34.7, -29.6, -24.4, -19.75)
LESENE = (-37.2, -32.15, -26.8, -22.05)
# la strada dietro la chiesa e il muretto davanti alle case: (x, d, altezza della strada)
MURETTO = (((-47.05, -39.3, 6.12), (-33.5, -38.6, 5.69)), ((-29.5, -38.35, 5.56), (-23.6, -38.1, 5.37), (-17.6, -37.6, 5.17), (-9.5, -36.85, 4.56), (-1.4, -36.1, 3.96), (3.7, -35.6, 3.57), (8.3, -34.45, 3.18),
                                                                (10.62, -33.75, 2.98)))
casa = lambda d: -45.36 + (d + 7.9) * 0.0549               # filo delle case a sinistra della scalinata, più dentro di 2 cm


# ---- muro ad archi -------------------------------------------------------------------------------------------------------
def arcata(sol):
    f = kit.frame[:]
    kit.frame[:] = [f[0] + FILO * f[4], f[1] + FILO * f[5]] + f[2:]      # da qui d = 0 è la faccia del muro
    x0, x1, r, zi, rec = XA, -18.3, 0.74, 2.86, -0.34
    # muro: un pezzo per campata, con la porta incassata
    tagli = [x0] + [(a + b) / 2 for a, b in zip(ARCHI, ARCHI[1:])] + [x1]
    for c, a, b in zip(ARCHI, tagli, tagli[1:]):
        sol(True)
        box(MU, a, c - r, 0.0, zi, -0.75, 0.0)
        box(MU, c + r, b, 0.0, zi, -0.75, 0.0)
        arco_muro(MU, c, zi, r, a, b, 5.08, -0.75, 0.0, 12)
        box(PO, c - r, c + r, 0.06, zi + r, rec - 0.2, rec - 0.09)         # le porte sono chiuse: dietro c'è la terra
        sol(False)
        porta(c, r, zi, rec)
    sol(True)
    box(MU, x0, x1, 5.08, SU, -0.75, 0.0)
    box(BI, x0, x1, SU, 6.32, -0.62, -0.16)                              # parapetto
    sol(False)
    # zoccolo, lesene, fasce: girano attorno alle porte
    bordi = [x0] + [v for c in ARCHI for v in (c - r - 0.20, c + r + 0.20)] + [x1]
    for a, b in zip(bordi[::2], bordi[1::2]):
        box(ZO, a, b, 0.0, 0.88, -0.05, 0.055)
        box(CO, a, b, 0.88, 0.95, -0.05, 0.075)
    for i, c in enumerate((x0 + 0.62,) + LESENE + (x1 - 0.32,)):
        w = 0.29
        box(BI, c - w, c + w, 0.0, 5.06, -0.05, 0.10)
        box(ZO, c - w - 0.05, c + w + 0.05, 0.0, 0.95, -0.05, 0.13)
        box(CO, c - w - 0.05, c + w + 0.05, 4.86, 5.06, -0.05, 0.15)
        sol(True)
        box(BI, c - w - 0.03, c + w + 0.03, 5.6, 6.44, -0.66, -0.10)     # pilastrino del parapetto
        sol(False)
        box(CO, c - w - 0.09, c + w + 0.09, 6.44, 6.54, -0.72, -0.04)
    corsa(CO, [(x0, 0.0), (x1, 0.0)], [(0.0, 5.02), (0.10, 5.05), (0.13, 5.14), (0.05, 5.18), (0.05, 5.34), (0.14, 5.38), (0.22, 5.46), (0.30, 5.50), (0.30, 5.58), (0.0, 5.66)], -0.5)
    box(CO, x0, x1, 6.32, 6.41, -0.68, -0.10)
    # cantone con la canonica
    kit.frame[:] = f
    h = kit.set_frame(*(G(p) for p in ((-18.62, -32.62), (-17.0, -31.05))))
    sol(True)
    box(MU, -h, h, 0.0, SU, -0.7, 0.0)
    box(BI, -h, h, SU, 6.32, -0.62, -0.16)
    sol(False)
    box(ZO, -h, h, 0.0, 0.88, -0.05, 0.055)
    corsa(CO, [(-h, 0.0), (h, 0.0)], [(0.0, 5.02), (0.10, 5.05), (0.13, 5.14), (0.05, 5.18), (0.05, 5.34), (0.14, 5.38), (0.30, 5.50), (0.30, 5.58), (0.0, 5.66)], -0.5)
    box(CO, -h, h, 6.32, 6.41, -0.68, -0.10)
    kit.frame[:] = f


def porta(c, r, zi, rec):
    """porta ad arco delle botteghe sotto la strada: due ante scure, traversa, lunetta con la rosta di ferro, cornice bianca."""
    box(GR, c - r, c + r, 0.0, 0.06, -0.75, 0.10)
    box(PO, c - r, c + r, 0.06, zi, rec - 0.08, rec)
    kit.half_disc(VE, c, zi, r, rec - 0.08, rec - 0.03, seg=12)
    for s in (-1, 1):
        a, b = sorted((c + s * 0.03, c + s * (r - 0.05)))
        for z0, z1 in ((0.20, 0.86), (0.96, 1.62), (1.72, zi - 0.26)):
            box(PO if z0 < 0.9 else VE, a + 0.07, b - 0.07, z0, z1, rec - 0.02, rec + 0.025)
        box(PO, *sorted((c + s * r, c + s * (r - 0.05))), 0.06, zi, rec, rec + 0.05)
    box(PO, c - 0.03, c + 0.03, 0.06, zi - 0.14, rec, rec + 0.045)
    box(PO, c - r, c + r, zi - 0.14, zi + 0.03, rec, rec + 0.07)
    for k in range(1, 6):                                                 # rosta: raggi e un giro in mezzo
        t = math.pi * k / 6
        tube(FE, (c + 0.12 * math.cos(t), zi + 0.05 + 0.12 * math.sin(t), rec + 0.03), (c + 0.70 * math.cos(t), zi + 0.70 * math.sin(t), rec + 0.03), 0.014, seg=4)
    for q in (0.16, 0.44):
        kit.arch_band(FE, c, zi + 0.02, q, q, 0.03, rec + 0.015, rec + 0.045, 10)
    for s in (-1, 1):
        box(BI, *sorted((c + s * r, c + s * (r + 0.21))), 0.0, zi, -0.10, 0.075)
    kit.arch_band(BI, c, zi, r + 0.21, r + 0.21, 0.21, -0.10, 0.075, 14)
    kit.arch_band(CO, c, zi, r + 0.27, r + 0.27, 0.07, -0.05, 0.10, 14)
    prism(BI, [(c - 0.11, zi + r - 0.02), (c + 0.11, zi + r - 0.02), (c + 0.17, zi + r + 0.36), (c - 0.17, zi + r + 0.36)], -0.05, 0.14)
    for s in (-1, 1):
        box(CO, *sorted((c + s * (r - 0.01), c + s * (r + 0.29))), zi - 0.10, zi + 0.02, -0.10, 0.12)


# ---- scalinata -----------------------------------------------------------------------------------------------------------
ALZ1, PED1, D1, D2, PED2, N1, N2 = 1.2 / 8, 0.45, -3.6, -10.5, 0.33, 8, 14
D3, SPIANO = D2 - PED2 * 14, 3.3                             # fine della seconda rampa e quota del ripiano
CORDONI = (-17.0, -20.1, -23.3, -26.1, -28.8)               # le pedate lunghe della cordonata, come sulla carta


def cordonata():
    """[(d da, d a, z da, z a)] delle pedate in salita, dal ripiano alla strada alta."""
    capi, salto = list(CORDONI) + [-32.95], 0.16
    pend = (SU - SPIANO - salto * len(CORDONI)) / (CORDONI[0] + 32.7)
    z, out = SPIANO, []
    for a, b in zip(capi, capi[1:]):
        z0 = z + salto
        z = min(SU, z0 + pend * (a - max(b, -32.7)))
        out.append((a, b, z0, z))
    return out


def scala(sol):
    sol(True)
    # prima rampa: gli scalini voltano a sinistra, nel vicolo fra le due case
    lato = lambda i: -45.25 - 0.30 * i
    for i in range(N1 - 1):
        a, b, u, v = D1 - PED1 * i, D1 - PED1 * (i + 1) - 0.03, lato(i), lato(i + 1) - 0.03
        lastra(GR, [(XB, a), (XB, b), (v, b), (v, -3.0), (u, -3.0), (u, a)], ALZ1 * i - 0.06, ALZ1 * (i + 1))
    a, u = D1 - PED1 * (N1 - 1), lato(N1 - 1)
    lastra(GR, [(XB, a), (XB, D2 - 0.02), (casa(D2), D2 - 0.02), (casa(-8.0), -8.0), (-47.75, -7.8), (-47.75, -3.0), (u, -3.0), (u, a)], 0.8, 1.2)
    v = [kit.P(x, z, d) for x, d, z0, z1 in ((-47.70, -2.95, 0.5, 1.2), (-48.6, -2.95, 0.5, 1.0), (-48.6, -7.95, 0.5, 1.54), (-47.70, -7.9, 0.5, 1.2)) for z in (z0, z1)]
    kit.add(GR, v, [[0, 2, 4, 6], [1, 7, 5, 3], [0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [6, 7, 1, 0]])
    # seconda rampa
    alz = (SPIANO - 1.2) / N2
    for i in range(N2 - 1):
        a, b = D2 - PED2 * i, D2 - PED2 * (i + 1) - 0.03
        lastra(GR, [(XB, a), (XB, b), (casa(b), b), (casa(a), a)], 1.2 + alz * i - 0.06, 1.2 + alz * (i + 1))
    a = D2 - PED2 * (N2 - 1)
    lastra(GR, [(XB, a), (XB, CORDONI[0] - 0.02), (casa(CORDONI[0]), CORDONI[0] - 0.02), (casa(a), a)], 2.9, SPIANO)
    for a, b, z0, z1 in cordonata():
        n = max(1, round((a - b) / 1.5))
        for k in range(n):
            da, db = a + (b - a) * k / n, a + (b - a) * (k + 1) / n - 0.01
            za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
            v = [kit.P(x, z, d) for x, d, z in ((XB, da, za - 0.4), (XB, db, zb - 0.4), (casa(db), db, zb - 0.4), (casa(da), da, za - 0.4), (XB, da, za), (XB, db, zb), (casa(db), db, zb), (casa(da), da, za))]
            kit.add(GR, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    sol(False)


def fianco(sol):
    """il muro della scalinata visto dalla piazza: zoccolo alto bianco, specchi color crema fra le lesene, parapetto di pietra che sale con gli scalini."""
    f = kit.frame[:]
    h = kit.set_frame(G((XB, D1 + 0.15)), G((XB, FILO + 0.02)))
    s = lambda d: -h + (D1 + 0.15 - d)
    al = lambda z: z + 0.92
    cima = [(D1 + 0.15, 0.98), (D1 - PED1 * 7, al(1.2)), (D2 + 0.15, al(1.2)), (D3, al(SPIANO)), (CORDONI[0], al(SPIANO))]
    cima += [(b if b > -32.7 else FILO + 0.02, al(z1) - 0.10) for a, b, z0, z1 in cordonata()]
    cima[-1] = (FILO + 0.02, 6.32)
    alto = lambda d: next(za + (zb - za) * (d - da) / (db - da) for (da, za), (db, zb) in zip(cima, cima[1:]) if db - 1e-6 <= d <= da + 1e-6)
    pa, pb, ph = -17.05, -18.35, 2.12                        # la porta del deposito sotto le scale
    ZB = 1.5
    sol(True)
    tratti = [(D1 + 0.15, pa), (pa, pb), (pb, FILO + 0.02)]
    for a, b in tratti:                                      # a pezzi convessi: uno per tratto di pendenza
        capi = [a] + [d for d, _ in cima if b + 1e-6 < d < a - 1e-6] + [b]
        for da, db in zip(capi, capi[1:]):
            z0 = ph if (a, b) == (pa, pb) else 0.0
            prism(MU, [(s(da), z0), (s(db), z0), (s(db), alto(db)), (s(da), alto(da))], XA - XB, 0.0)
    sol(False)
    # zoccolo bianco, più alto a destra della porta
    for a, b in ((D1 + 0.15, pa + 0.16), (pb - 0.16, FILO)):
        capi = [a] + [d for d in (-5.4,) if b < d < a] + [b]
        for da, db in zip(capi, capi[1:]):
            za, zb = min(ZB, alto(max(da, FILO + 0.02)) - 0.16), min(ZB, alto(max(db, FILO + 0.02)) - 0.16)
            prism(ZO, [(s(da), 0.0), (s(db), 0.0), (s(db), zb), (s(da), za)], -0.05, 0.06)
    for d, w in ((-7.0, 0.22), (D2 - 0.05, 0.22), (D3 - 0.1, 0.24), (-20.6, 0.24), (-24.9, 0.24), (-29.1, 0.24), (-32.25, 0.26)):
        z = alto(max(d - w, FILO + 0.03))
        z1 = alto(d + w)
        prism(BI, [(s(d + w), 0.0), (s(d - w), 0.0), (s(d - w), z - 0.06), (s(d + w), z1 - 0.06)], -0.05, 0.09)
    # specchi: cornicetta bianca lungo il bordo alto
    for (da, za), (db, zb) in zip(cima, cima[1:]):
        prism(BI, [(s(da), za - 0.26), (s(db), zb - 0.26), (s(db), zb), (s(da), za)], -0.05, 0.05)
        prism(CO, [(s(da) - 0.01, za), (s(db) + 0.01, zb), (s(db) + 0.01, zb + 0.10), (s(da) - 0.01, za + 0.10)], XA - XB - 0.06, 0.09)
        if za > 0:                                           # la parte di dentro del parapetto è bianca
            prism(BI, [(s(da), za - 0.95), (s(db), zb - 0.95), (s(db), zb), (s(da), za)], XA - XB - 0.012, XA - XB + 0.05)
    # pilastro all'attacco della scala
    sol(True)
    box(CO, s(D1 + 0.52), s(D1 + 0.02), 0.0, 1.05, XA - XB - 0.05, 0.05)
    sol(False)
    box(CO, s(D1 + 0.56), s(D1 - 0.02), 1.05, 1.14, XA - XB - 0.09, 0.09)
    # porta del deposito
    sol(True)
    box(PO, s(pa), s(pb), 0.0, ph, -0.30, -0.24)
    sol(False)
    for k in range(6):
        x = s(pa) + (s(pb) - s(pa)) * (k + 0.5) / 6
        box(PO, x - 0.085, x + 0.085, 0.10, ph - 0.06, -0.24, -0.215)
    for a, b, z0, z1 in ((s(pa) - 0.16, s(pa), 0.0, ph + 0.16), (s(pb), s(pb) + 0.16, 0.0, ph + 0.16), (s(pa), s(pb), ph, ph + 0.16)):
        box(BI, a, b, z0, z1, -0.24, 0.10)
    box(GR, s(pa) - 0.1, s(pb) + 0.1, 0.0, 0.10, -0.3, 0.32)
    # lapide del centenario, senza scritte leggibili
    box(LA, s(-8.35), s(-9.25), 1.05, 1.62, -0.05, 0.035)
    for k in range(5):
        w = (0.30, 0.36, 0.33, 0.37, 0.22)[k]
        box(FE, s(-8.8) - w, s(-8.8) + w, 1.52 - 0.09 * k, 1.535 - 0.09 * k, 0.0, 0.039)
    kit.frame[:] = f


def lampada(x, d, z):
    """lanterna su un braccio corto: ce n'è una sul parapetto a ogni cambio di rampa."""
    tube(FE, (x, z, d), (x, z + 1.15, d), 0.035, 0.028, seg=6)
    lathe(FE, x, d, z, [(0.0, 0.10), (0.06, 0.10), (0.12, 0.05), (0.2, 0.035)], seg=8)
    lathe(VE, x, d, z + 1.15, [(0.0, 0.08), (0.34, 0.15)], seg=6)
    lathe(FE, x, d, z + 1.49, [(0.0, 0.18), (0.05, 0.17), (0.14, 0.07), (0.2, 0.03), (0.27, 0.0)], seg=6)


def vaso(x, d, z, seme, k=1.0):
    rng = random.Random(seme)
    lathe(VA, x, d, z, [(0.0, 0.20 * k), (0.40 * k, 0.29 * k), (0.40 * k, 0.33 * k), (0.47 * k, 0.33 * k), (0.47 * k, 0.26 * k)], seg=10)
    for i in range(9):
        a, r = 2.4 * i, 0.20 * k * math.sqrt(i / 9)
        ball(FO, x + r * math.cos(a), z + (0.55 + rng.uniform(0, 0.12)) * k, d + r * math.sin(a), 0.13 * k, seg=5)
    for i in range(12):
        a, r = 2.4 * i + 1, 0.27 * k * math.sqrt((i + 1) / 12)
        ball(FI, x + r * math.cos(a), z + (0.66 + rng.uniform(-0.05, 0.10)) * k, d + r * math.sin(a), 0.05 * k, seg=4)


def muretto(sol):
    """il muro basso di là dalla strada alta, davanti alle case: scende con la salita dietro la chiesa."""
    f = kit.frame[:]
    for giro in MURETTO:
        for (xa, da, za), (xb, db, zb) in zip(giro, giro[1:]):
            h = kit.set_frame(G((xa, da)), G((xb, db)))
            n = max(1, round(2 * h / 6))
            for k in range(n):
                a, b = -h + 2 * h * k / n, -h + 2 * h * (k + 1) / n
                qa, qb = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n
                sol(True)
                prism(CA, [(a, qa - 0.5), (b, qb - 0.5), (b, qb + 1.02), (a, qa + 1.02)], -0.34, 0.0)
                sol(False)
                prism(CO, [(a, qa + 1.02), (b, qb + 1.02), (b, qb + 1.10), (a, qa + 1.10)], -0.39, 0.05)
                prism(ZO, [(a, qa - 0.4), (b, qb - 0.4), (b, qb + 0.32), (a, qa + 0.32)], -0.05, 0.04)
        for i in (0, -1):                                    # pilastri ai due capi, dove si passa
            x, d, z = giro[i]
            kit.frame[:] = f
            sol(True)
            box(CA, x - 0.22, x + 0.22, z - 0.5, z + 1.35, d - 0.32, d + 0.12)
            sol(False)
            box(CO, x - 0.27, x + 0.27, z + 1.35, z + 1.45, d - 0.37, d + 0.17)
    kit.frame[:] = f


def G(p):
    """da (x, d) della piazza alle coordinate del modello in Blender."""
    return (p[0] - PUNTO[0], PUNTO[1] - p[1])


def main():
    kit.start()
    base = G((0, 0))
    kit.frame[:] = [base[0], base[1], 1.0, 0.0, 0.0, -1.0]
    sol = scultura.collisioni_inizio()
    sol(False)
    arcata(sol)
    scala(sol)
    fianco(sol)
    muretto(sol)
    for d in (-9.7, -16.2):
        z = {-9.7: 1.2, -16.2: SPIANO}[d] + 1.02
        lampada((XA + XB) / 2, d, z)
    for i, (x, d, z, k) in enumerate(((-44.95, -8.5, 1.2, 1.0), (-45.05, -10.0, 1.2, 0.9), (-45.4, -16.1, SPIANO, 0.9), (-33.9, -38.0, 5.67, 1.0), (-29.1, -37.8, 5.51, 1.0))):
        vaso(x, d, z, 31 + i, k)
    ob = kit.build(ID)
    if "bozza" not in sys.argv:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("tuglie_tz_", 1912, {
        MU: ("rumore", 256, 0.10, 0.006), BI: ("colature", 128, 0.10, (0.84, 0.81, 0.74)), CO: ("rumore", 128, 0.18, 0.012), GR: ("conci", 128, 5, 2, 0.06, 0.86, 0.08), PO: ("rumore", 64, 0.16, 0.0),
        VE: ("rumore", 64, 0.20, 0.0), FE: ("rumore", 64, 0.08, 0.0), CA: ("colature", 256, 0.14, (0.80, 0.76, 0.68)), ZO: ("colature", 256, 0.16, (0.74, 0.71, 0.64)), VA: ("rumore", 64, 0.06, 0.0),
        FO: ("rumore", 64, 0.30, 0.20), FI: ("rumore", 64, 0.20, 0.10), LA: ("rumore", 64, 0.06, 0.0)})
    bugnato(img[MU], 6)
    scultura.vesti(ob, img)
    ob["lod1_min"], ob["lod1_fermi"] = 0.8, ",".join((MU, GR, BI, ZO, CA))    # piani grandi con poche facce: dimezzandole si storcono
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def bugnato(img, corsi):
    """fughe orizzontali sottili: il muro di 2,4 m di texture ha sei corsi da 40 cm."""
    import numpy as np
    n = img.size[0]
    a = np.array(img.pixels[:], dtype=np.float32).reshape(n, n, 4)
    y = (np.arange(n) * corsi / n) % 1.0
    a[..., :3] *= np.where(y < 0.075, 0.70, np.where(y > 0.93, 1.06, 1.0))[:, None, None].astype(np.float32)
    img.pixels[:] = np.clip(a, 0, 1).ravel()
    img.save()


main()
