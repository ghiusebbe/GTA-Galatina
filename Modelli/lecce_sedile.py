"""
Sedile (Palazzo del Seggio, 1592) e chiesetta di San Marco (1543), Piazza Sant'Oronzo, Lecce.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/lecce_sedile.blend --python Modelli/lecce_sedile.py [-- bozza]
    blender -b Modelli/lecce_sedile.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto risolte insieme (Tools/sorgenti/lecce_sedile/misure.json), dove i quattro pilastri uguali fanno da righello; la grandezza vera viene
da San Marco (altezza della Carta Tecnica Regionale, larghezza di OSM) e dal tetto nelle ortofoto. Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri veri, z = 0 sulla piazza. Ogni lato si lavora in piano: x lungo il muro da sinistra a destra, d = 0 sul filo dei pilastri.
Lati: 0 = piazza (gradini), 1 = verso San Marco, 2 = dietro, 3 = anfiteatro.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, lathe, prism, tube  # noqa: E402
from scultura import anello, arco, chiocciola, corsa, curva, muro_forato, muro_tondo, nastro, posa, tornito  # noqa: E402

ID = "lecce_sedile"
A, B = 4.83, 4.99                                          # mezzi lati sul filo dei pilastri
W, R = 1.74, 0.34                                          # pilastro d'angolo; quanto il muro è più indietro
T = 1.10                                                   # spessore dei muri
PIANO, ZOC = 1.05, 1.69                                    # pavimento interno; cima dello zoccolo
OVALI = ((2.00, 3.94), (4.24, 6.20), (6.55, 8.56), (8.82, 10.72), (11.02, 12.94))
TERR, RING, ARC, CIMA = 10.16, 11.32, 13.50, 14.82         # terrazza, corrimano, architrave, cima della cornice
VA, VS, VK = 2.66, 5.50, 8.70                              # arcone: mezza luce, imposta, chiave
XV = -1.05 - T                                             # d a cui stanno i vetri
SX0, SX1, SY, SD, SH = 4.42, 10.10, 0.31, 8.80, 7.12       # San Marco: da x a x, quanto sporge dai pilastri, profondità, altezza

MU, ME, CO, SC, ZO, CL = "lsd_muro", "lsd_membri", "lsd_cornice", "lsd_cornice_scura", "lsd_zoccolo", "lsd_colonne"
RI, FO, OM, TE, GR, FU = "lsd_rilievi", "lsd_foglie", "lsd_ombra", "lsd_terrazza", "lsd_gradino", "lsd_fusti"   # fusti = colonne lisce, ferme anche da lontano
IN, AF, PV, CA = "lsd_interno", "lsd_affresco", "lsd_pavimento", "lsd_camino"
SM, SP, SF, SR, SL = "lsd_marco", "lsd_marco_portale", "lsd_marco_fregio", "lsd_marco_rovinato", "lsd_leone"
PO, PP, VE, BU, FE, VT, AC, OT, TC, FD, FR, BI, LG = ("lsd_porta", "lsd_porta_pannelli", "lsd_vetro", "lsd_buio", "lsd_ferro", "lsd_lastre", "lsd_acciaio",
                                                       "lsd_ottone", "lsd_terracotta", "lsd_foglie_vaso", "lsd_fiori", "lsd_bianco", "lsd_legno")
kit.COLORS.update({
    MU: (0.91, 0.78, 0.61), ME: (0.93, 0.81, 0.64), CO: (0.86, 0.74, 0.57), SC: (0.60, 0.53, 0.42), ZO: (0.86, 0.73, 0.56), CL: (0.94, 0.82, 0.65), FU: (0.92, 0.80, 0.63),
    RI: (0.91, 0.78, 0.60), FO: (0.87, 0.74, 0.56), OM: (0.60, 0.52, 0.41), TE: (0.70, 0.65, 0.56), GR: (0.64, 0.60, 0.53),
    IN: (0.86, 0.78, 0.65), AF: (0.58, 0.60, 0.58), PV: (0.66, 0.62, 0.55), CA: (0.72, 0.64, 0.52),
    SM: (0.88, 0.76, 0.58), SP: (0.82, 0.72, 0.56), SF: (0.76, 0.66, 0.50), SR: (0.74, 0.64, 0.49), SL: (0.80, 0.71, 0.56),
    PO: (0.10, 0.20, 0.17), PP: (0.13, 0.25, 0.21), VE: (0.22, 0.27, 0.31), BU: (0.09, 0.08, 0.07), FE: (0.17, 0.16, 0.15), VT: (0.50, 0.56, 0.52),
    AC: (0.66, 0.66, 0.63), OT: (0.76, 0.60, 0.24), TC: (0.60, 0.52, 0.43), FD: (0.23, 0.33, 0.15), FR: (0.86, 0.66, 0.16), BI: (0.90, 0.88, 0.82), LG: (0.36, 0.23, 0.14)})
kit.TILE.update({MU: 3.4, ME: 2.4, CO: 3.0, SC: 3.0, ZO: 3.0, CL: 2.4, FU: 2.4, RI: 1.6, FO: 1.4, OM: 2.0, TE: 3.5, GR: 2.0, IN: 3.4, AF: 3.4, PV: 1.8, CA: 2.0,
                 SM: 3.0, SP: 1.6, SF: 1.3, SR: 1.4, SL: 1.4, PO: 1.4, PP: 1.4, VE: 1.0, BU: 1.0, FE: 1.0, VT: 1.0, AC: 1.0, OT: 1.0, TC: 1.0, FD: 0.8, FR: 0.6, BI: 1.0, LG: 1.2})
S_ = {}


def lato(i):
    """piano di lavoro sul lato i; rende la mezza lunghezza."""
    a = [((-A, -B), (A, -B)), ((A, -B), (A, B)), ((A, B), (-A, B)), ((-A, B), (-A, -B))][i]
    return kit.set_frame(*a)


# ---- attrezzi ------------------------------------------------------------------------------------------------------------
# mezzo contorno dell'arcone letto sulla foto di fronte (x per mezza luce 2,66): quasi dritto verso la punta, più dolce ai fianchi
DENTRO = ((2.66, 5.50), (2.60, 6.13), (2.31, 6.86), (1.66, 7.58), (1.02, 8.09), (0.42, 8.47), (0.0, 8.70))
FUORI = ((3.12, 5.50), (2.93, 6.55), (2.33, 7.62), (1.66, 8.28), (1.02, 8.72), (0.45, 9.01), (0.0, 9.17))


def acuto(tab, k):
    """dall'imposta destra alla chiave; k = quanto è più stretto l'arco."""
    return curva([(x * k, z) for x, z in tab], 3)


def intero(mezzo):
    """da destra a sinistra, passando per la chiave."""
    return mezzo + [(-x, z) for x, z in mezzo[-2::-1]]


def muro_sagomato(mat, sotto, zt, d0, d1):
    """muro dal profilo inferiore `sotto` [(x, z)] (x mai decrescente: archi e vani) fino a zt, in un solido senza facce interne."""
    n, v = len(sotto), []
    for x, z in sotto:
        v += [kit.P(x, z, d1), kit.P(x, zt, d1), kit.P(x, zt, d0), kit.P(x, z, d0)]
    f = []
    for i in range(n - 1):
        p, q = 4 * i, 4 * i + 4
        largo = sotto[i + 1][0] - sotto[i][0] > 1e-5
        f += [[p + k, q + k, q + (k + 1) % 4, p + (k + 1) % 4] for k in range(4) if largo or k == 3]
    kit.add(mat, v, f + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])


def fascia_arco(mat, dentro, fuori, prof):
    """mostra aperta che segue un arco: prof = [(t, d)], t da 0 (vano) a 1 (fuori)."""
    n, m, v = len(dentro), len(prof), []
    for (xa, za), (xb, zb) in zip(dentro, fuori):
        v += [kit.P(xa + (xb - xa) * t, za + (zb - za) * t, d) for t, d in prof]
    f = [[i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m] for i in range(n - 1) for k in range(m)]
    kit.add(mat, v, f + [list(range(m)), list(range((n - 1) * m, n * m))[::-1]])


def giro(mat, pianta, prof, dietro=-0.3):
    """modanatura chiusa tutto attorno a un corpo: pianta = [(x, y)] in senso antiorario, prof = [(sporgenza, z)] dal basso in alto."""
    g = list(prof) + [(dietro, prof[-1][1]), (dietro, prof[0][1])]
    n, m = len(pianta), len(g)
    linee = [scultura.allarga(pianta, o) for o, _ in g]
    v = [(*linee[j][i], g[j][1]) for i in range(n) for j in range(m)]
    kit.add(mat, v, [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(n) for j in range(m)])


def pianta_mossa(r):
    """contorno del Sedile coi pilastri in avanti e i muri rientrati di r."""
    a, b, w = A, B, W
    return [(-a, -b), (-a + w, -b), (-a + w, -b + r), (a - w, -b + r), (a - w, -b), (a, -b), (a, -b + w), (a - r, -b + w), (a - r, b - w), (a, b - w),
            (a, b), (a - w, b), (a - w, b - r), (-a + w, b - r), (-a + w, b), (-a, b), (-a, b - w), (-a + r, b - w), (-a + r, -b + w), (-a, -b + w)]


# ---- sculture ------------------------------------------------------------------------------------------------------------
def sculture():
    """trofei d'armi, stemmi, mascherone, capitelli dei pilastri, leone di San Marco."""
    cs, sn, pi, fai = math.cos, math.sin, math.pi, scultura.scolpisci

    def corazza(px, pz, ang, k=1.0):
        """corazza anatomica col gonnellino a strisce: origine alla vita, ang = quanto pende il collo verso il centro."""
        o = []

        def m(p):
            x, z, d = p[0] * k, p[1] * k, p[2]
            return (px + x * cs(ang) - z * sn(ang), pz + x * sn(ang) + z * cs(ang), d)
        q = [("u", (0, 0.42, 0.06), (0.40, 0.33, 0.15)), ("u", (0, 0.12, 0.06), (0.33, 0.30, 0.15)), ("t", (0, 0.62, 0.05), (0, 0.90, 0.05), 0.17, 0.15)]
        q += [("c", (0.155 * sn(a), 0.90 - 0.09 * j, 0.05 + 0.15 * cs(a)), (0.155 * sn(a + 0.6), 0.90 - 0.09 * j, 0.05 + 0.15 * cs(a + 0.6)), 0.024, 0.024) for j in range(3) for a in (-1.5 + 0.6 * e for e in range(5))]
        q += [("u", (l * 0.17, 0.46, 0.17), (0.165, 0.12, 0.065)) for l in (-1, 1)] + [("u", (l * 0.085, 0.24 - 0.125 * j, 0.20), (0.075, 0.050, 0.035)) for l in (-1, 1) for j in range(3)]
        q += [("u", (l * 0.23, 0.20 - 0.09 * j, 0.15), (0.06, 0.030, 0.035), l * 0.5) for l in (-1, 1) for j in range(3)]
        q += [("u", (0.36 * sn(a), -0.16 - 0.03 * cs(a), 0.06 + 0.15 * cs(a)), (0.040, 0.040, 0.035)) for a in (-1.5 + 0.23 * j for j in range(14))]                     # cintura a borchie
        for riga, n_, za, zb, ra, rb in ((0, 11, -0.20, -0.50, 0.35, 0.52), (1, 12, -0.32, -0.66, 0.40, 0.60)):                                                                   # due giri di strisce
            for j in range(n_):
                a = -1.42 + 2.84 * j / (n_ - 1)
                q.append(("c", (ra * sn(a), za, 0.05 + 0.12 * cs(a) - 0.02 * riga), (rb * sn(a), zb - 0.04 * cs(a), 0.05 + 0.16 * cs(a) - 0.02 * riga), 0.036, 0.046))
        for l, giu in ((-1, 0.0), (1, 0.12)):                                 # maniche corte, anche loro a strisce
            q += [("u", (l * 0.42, 0.52 - giu, 0.07), (0.16, 0.17, 0.12)), ("c", (l * 0.44, 0.46 - giu, 0.07), (l * 0.58, 0.20 - giu, 0.09), 0.125, 0.11)]
            q += [("c", (l * (0.50 + 0.075 * e), 0.26 - 0.06 * abs(e) + 0.05 * e - giu, 0.11), (l * (0.60 + 0.10 * e), 0.02 + 0.06 * e - giu, 0.12), 0.034, 0.042) for e in (-1.4, -0.7, 0, 0.7, 1.4)]
        for t, *r in q:
            o.append((t, m(r[0]), (r[1][0] * k, r[1][1] * k, r[1][2]), (r[2] if len(r) > 2 else 0.0) - ang) if t == "u" else (t, m(r[0]), m(r[1]), r[2] * k, r[3] * k))
        return o

    def scudo_tondo(x, z, r, tipo):
        q = [("t", (x, z, 0.0), (x, z, 0.09), r, r), ("t", (x, z, 0.0), (x, z, 0.115), r * 0.72, r * 0.72), ("u", (x, z, 0.13), (r * 0.17, r * 0.17, 0.045))]
        q += [("c", (x + r * 0.93 * cs(t), z + r * 0.93 * sn(t), 0.10), (x + r * 0.93 * cs(t + 0.3), z + r * 0.93 * sn(t + 0.3), 0.10), 0.034, 0.034) for t in (0.3 * k for k in range(21))]
        if tipo:                                           # a raggi, oppure a girali
            q += [("c", (x + 0.2 * r * cs(t), z + 0.2 * r * sn(t), 0.13), (x + 0.78 * r * cs(t), z + 0.78 * r * sn(t), 0.115), 0.016, 0.034) for t in (2 * pi * k / 10 for k in range(10))]
        else:
            q += [("c", (x + 0.50 * r * cs(t) + 0.17 * r * cs(u), z + 0.50 * r * sn(t) + 0.17 * r * sn(u), 0.125), (x + 0.50 * r * cs(t) + 0.17 * r * cs(u + 0.8), z + 0.50 * r * sn(t) + 0.17 * r * sn(u + 0.8), 0.125), 0.022, 0.022)
                  for t in (2 * pi * k / 6 for k in range(6)) for u in (0.8 * e for e in range(6))]
        return q

    def elmo(x, z, s):
        q = [("u", (x, z, 0.08), (0.245, 0.25, 0.17)), ("c", (x - s * 0.24, z - 0.17, 0.12), (x + s * 0.20, z - 0.24, 0.17), 0.042, 0.042), ("c", (x + s * 0.20, z - 0.24, 0.17), (x + s * 0.36, z - 0.20, 0.12), 0.042, 0.022)]
        q += [("c", (x - 0.20 * cs(t), z + 0.02 + 0.20 * sn(t), 0.17), (x - 0.20 * cs(t + 0.6), z + 0.02 + 0.20 * sn(t + 0.6), 0.17), 0.018, 0.018) for t in (0.2 + 0.6 * k for k in range(4))]
        for k in range(9):                                 # cimiero: penne corte lungo la cresta, che scendono dietro
            t = 1.75 + 0.27 * k
            q.append(("c", (x + s * 0.26 * cs(t), z + 0.27 * sn(t), 0.05), (x + s * 0.40 * cs(t + 0.16), z + 0.42 * sn(t + 0.16), 0.04), 0.045, 0.050))
        q += [("c", (x + s * 0.10, z - 0.25, 0.08), (x + s * (0.02 + 0.13 * k), z - 0.47 + 0.05 * k, 0.07), 0.040, 0.050) for k in range(4)]                              # barba di nastri
        return q

    def asta(p, q, r=0.030, punta=0):
        o = [("c", (*p, 0.05), (*q, 0.05), r, r)]
        dx, dz = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dz)
        dx, dz = dx / ln, dz / ln
        if punta == 1:
            o += [("c", (q[0] - 0.10 * dx, q[1] - 0.10 * dz, 0.06), (q[0] + 0.12 * dx, q[1] + 0.12 * dz, 0.06), 0.075, 0.015)]
        if punta == 2:                                     # scure
            o += [("c", (q[0] - 0.12 * dx + l * 0.02 * dz, q[1] - 0.12 * dz - l * 0.02 * dx, 0.07), (q[0] - 0.10 * dx + l * 0.17 * dz, q[1] - 0.10 * dz - l * 0.17 * dx, 0.07), 0.05, 0.085) for l in (-1, 1)]
        if punta == 3:                                     # pomo
            o += [("u", (q[0], q[1], 0.08), (0.075, 0.075, 0.07))]
        return o

    def fiocco(x, z):
        q = [("u", (x, z, 0.10), (0.06, 0.06, 0.06))]
        for l in (-1, 1):
            q += [("c", (x, z, 0.09), (x + l * 0.17, z + 0.08, 0.10), 0.028, 0.042), ("c", (x + l * 0.17, z + 0.08, 0.10), (x + l * 0.20, z - 0.03, 0.10), 0.042, 0.036), ("c", (x + l * 0.20, z - 0.03, 0.10), (x, z - 0.01, 0.09), 0.036, 0.028),
                  ("c", (x, z, 0.09), (x + l * 0.15, z - 0.24, 0.08), 0.030, 0.040)]
        return q

    def nastri(xs, z0, z1, n, amp):
        """nastro che scende a onde accanto all'arco."""
        p = [(xs[0] + (xs[1] - xs[0]) * i / n + amp * (1 if i % 2 else -1) * (1 - 0.45 * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
        p = curva(p, 3)
        return [("c", (*a, 0.05 + 0.05 * sn(1.1 * i)), (*b, 0.05 + 0.05 * sn(1.1 * i + 1.1)), 0.050, 0.050) for i, (a, b) in enumerate(zip(p, p[1:]))]

    # pennacchi: quello di destra visto dalla piazza e dall'anfiteatro (x dall'asse in fuori, z vera). Due versioni, per i due lati dell'arco
    for nome, tipo, dz in (("trofeo_a", 0, 0.0), ("trofeo_b", 1, 0.03)):
        q = scudo_tondo(2.68, 9.40 + dz, 0.42 if tipo == 0 else 0.37, tipo)
        q += corazza(2.36, 8.60, 0.62 if tipo == 0 else 0.55, 1.0)
        q += elmo(0.86, 9.30, -1 if tipo == 0 else 1)
        q += fiocco(1.68, 9.86) + asta((1.28, 8.95), (1.62, 9.88), 0.030) + asta((0.98, 8.92), (1.42, 9.62), 0.032, 2) + asta((1.80, 9.05), (1.20, 9.74), 0.030, 1)
        q += asta((2.96, 7.50), (1.95, 9.86), 0.032, 3) + asta((2.10, 9.18), (3.04, 9.92), 0.036, 3) + asta((1.58, 8.42), (3.02, 8.92), 0.034, 3)
        q += [("c", (1.30, 8.98, 0.05), (1.52, 9.30, 0.09), 0.09, 0.05), ("c", (1.36, 8.94, 0.05), (1.62, 9.12, 0.09), 0.08, 0.05), ("c", (2.55, 9.88, 0.05), (2.70, 9.80, 0.07), 0.05, 0.05)]
        q += nastri((2.70, 2.98), 7.72, 6.35, 9, 0.17)
        S_[nome] = fai("lsd_" + nome, q, 0.0150, 6600, 1)
    # lo stemma della città: scudo dritto con la corona larga, la lupa sotto il leccio (origine in basso; alto 1,55 con la corona)
    q = [("b", (0, 0.72, 0.05), (0.385, 0.42, 0.07)), ("u", (0, 0.36, 0.05), (0.385, 0.30, 0.075)), ("b", (0, 1.10, 0.05), (0.40, 0.045, 0.075))]
    q += [("c", (0.0, 0.40, 0.135), (0.0, 0.86, 0.14), 0.026, 0.022)]
    for x, z in ((-0.23, 0.86), (0.0, 1.00), (0.23, 0.86), (-0.12, 0.95), (0.12, 0.95)):                                              # il leccio, a mazzetti
        q += [("c", (0.0, 0.70, 0.135), (x, z, 0.14), 0.016, 0.016)] + [("u", (x + 0.050 * cs(t), z + 0.042 * sn(t), 0.15), (0.038, 0.034, 0.032)) for t in (2 * pi * e / 5 for e in range(5))] + [("u", (x, z, 0.17), (0.036, 0.034, 0.03))]
    q += [("c", (-0.13, 0.575, 0.155), (0.13, 0.565, 0.155), 0.052, 0.060), ("c", (-0.15, 0.59, 0.155), (-0.20, 0.68, 0.165), 0.042, 0.034), ("c", (-0.20, 0.69, 0.17), (-0.28, 0.665, 0.17), 0.038, 0.020),
          ("c", (-0.185, 0.72, 0.165), (-0.175, 0.76, 0.16), 0.018, 0.010), ("c", (0.17, 0.60, 0.15), (0.25, 0.48, 0.15), 0.020, 0.024)]                 # la lupa
    q += [("c", (x, 0.55, 0.15), (x + e, 0.36, 0.15), 0.026, 0.018) for x, e in ((-0.14, -0.05), (-0.09, 0.02), (0.09, -0.02), (0.15, 0.04))] + [("u", (0, 0.31, 0.11), (0.27, 0.055, 0.055))]
    S_["stemma_lecce"] = fai("lsd_stemma_lecce", q, 0.0095, 3600, 1)
    # lo stemma reale di Filippo II: scudo a quarti fra cartocci, corona e collare del Toson d'oro (origine in basso, alto 1,45)
    q = [("b", (0, 0.80, 0.08), (0.36, 0.30, 0.09)), ("u", (0, 0.50, 0.08), (0.36, 0.34, 0.10))]
    q += [("b", (0, 0.70, 0.18), (0.012, 0.42, 0.012)), ("b", (0, 0.72, 0.18), (0.34, 0.012, 0.012)), ("b", (-0.18, 0.92, 0.18), (0.10, 0.012, 0.012)), ("b", (-0.18, 0.92, 0.18), (0.012, 0.12, 0.012)), ("u", (0, 0.72, 0.19), (0.10, 0.12, 0.03))]
    q += [("b", (0.10 + 0.075 * k, 0.92, 0.18), (0.014, 0.12, 0.014)) for k in range(4)] + [("u", (-0.18, 0.52, 0.18), (0.07, 0.10, 0.03)), ("u", (0.18, 0.50, 0.18), (0.08, 0.09, 0.03))]
    orlo = [(0.42 * sn(t) * (1.02 if t < 2.2 else 0.96), 0.70 - 0.60 * cs(t)) for t in (pi * k / 11 for k in range(10))]
    for l in (-1, 1):
        q += [("u", (l * x, z, 0.09), (0.060, 0.060, 0.085)) for x, z in orlo] + [("c", (l * a[0], a[1], 0.05), (l * b[0], b[1], 0.05), 0.055, 0.055) for a, b in zip(orlo, orlo[1:])]
    q += [("c", (0, 0.10, 0.10), (0, -0.04, 0.12), 0.05, 0.075)]
    S_["stemma_reale"] = fai("lsd_stemma_reale", q, 0.0105, 3400, 1)
    # mascherone in chiave (alto 0,6)
    q = scultura.viso(0.0, 0.06, 0.04, 0.155, 0.10, 1)
    for l in (-1, 1):
        q += [("u", (l * 0.06, 0.225, 0.10), (0.060, 0.050, 0.055)), ("u", (l * 0.135, 0.17, 0.07), (0.055, 0.055, 0.05)), ("u", (l * 0.165, 0.085, 0.05), (0.048, 0.055, 0.045)), ("c", (l * 0.14, 0.00, 0.05), (l * 0.18, -0.16, 0.03), 0.045, 0.03), ("u", (l * 0.062, 0.085, 0.175), (0.030, 0.017, 0.02))]
    S_["maschera"] = fai("lsd_maschera", q, 0.0098, 700, 1)
    # capitello dei pilastri: il fiore al centro (largo 0,75) e la voluta (raggio 0,20); origine al centro
    q = [("u", (0, 0.02, 0.10), (0.12, 0.11, 0.12)), ("u", (0, 0.02, 0.20), (0.055, 0.055, 0.045))]
    for k in range(9):
        t = 2 * pi * k / 9 + 0.2
        q += [("c", (0.10 * cs(t), 0.10 * sn(t), 0.09), (0.27 * cs(t), 0.23 * sn(t), 0.14 - 0.03 * sn(t)), 0.060, 0.070), ("c", (0.27 * cs(t), 0.23 * sn(t), 0.14), (0.36 * cs(t), 0.31 * sn(t) - 0.02, 0.06), 0.058, 0.026)]
    S_["fiore_cap"] = fai("lsd_fiore_cap", q, 0.0150, 760, 1)
    q = [("t", (0, 0, -0.04), (0, 0, 0.05), 0.20, 0.195), ("u", (0, 0, 0.12), (0.05, 0.05, 0.05))]
    sp = [(0.19 * (1 - 0.80 * i / 22) * cs(5.0 * pi * i / 22 / 1.6), 0.19 * (1 - 0.80 * i / 22) * sn(5.0 * pi * i / 22 / 1.6)) for i in range(23)]
    q += [("c", (*a, 0.08), (*b, 0.085), 0.034, 0.032) for a, b in zip(sp, sp[1:])]
    q += [("c", (0.17, 0.08, 0.06), (0.46, 0.15, 0.05), 0.040, 0.030), ("c", (0.10, -0.17, 0.03), (0.02, -0.30, 0.02), 0.055, 0.03)]
    S_["voluta_cap"] = fai("lsd_voluta_cap", q, 0.0125, 420, 1)
    # foglia gonfia dei collarini d'imposta (alta 0,44) e foglia della ghirlanda sull'archivolto (larga 0,2)
    q = [("c", (0, 0.03, 0.02), (0, 0.22, 0.055), 0.045, 0.055), ("c", (0, 0.22, 0.055), (0, 0.37, 0.10), 0.055, 0.052), ("u", (0, 0.40, 0.13), (0.055, 0.04, 0.045))]
    S_["baccello"] = fai("lsd_baccello", q, 0.017, 64, 1)
    q = [("u", (0, 0, 0.03), (0.075, 0.085, 0.055))] + [("c", (l * 0.02, -0.08, 0.02), (l * 0.085, 0.05, 0.05), 0.034, 0.030) for l in (-1, 1)] + [("u", (0, 0.09, 0.05), (0.04, 0.03, 0.03))]
    S_["ovolo"] = fai("lsd_ovolo", q, 0.0135, 70, 1)
    # il leone di San Marco: guarda chi entra, zampa sul libro, ali alzate, coda ad arco (largo 1,15, alto 0,72; origine in basso al centro)
    testa = scultura.viso(-0.30, 0.45, 0.20, 0.100) + [("u", (-0.31, 0.405, 0.30), (0.060, 0.045, 0.05))]
    testa += [("u", (-0.30 + 0.115 * cs(t), 0.45 + 0.125 * sn(t), 0.15), (0.050, 0.055, 0.07)) for t in (2 * pi * k / 10 for k in range(10))] + [("u", (-0.30 + l * 0.085, 0.555, 0.17), (0.028, 0.032, 0.025)) for l in (-1, 1)]
    q = testa + [("t", (-0.31, 0.47, 0.06), (-0.31, 0.47, 0.085), 0.17, 0.17), ("u", (-0.18, 0.31, 0.13), (0.15, 0.17, 0.12)), ("c", (-0.12, 0.31, 0.12), (0.22, 0.35, 0.11), 0.115, 0.105), ("u", (0.27, 0.33, 0.11), (0.12, 0.135, 0.10))]
    q += [("u", (-0.24 + 0.055 * (k % 4), 0.34 - 0.055 * (k // 4), 0.215 - 0.01 * (k // 4)), (0.036, 0.045, 0.03)) for k in range(16)]                          # criniera
    q += [("c", (-0.12, 0.26, 0.17), (-0.09, 0.05, 0.19), 0.060, 0.040), ("u", (-0.10, 0.03, 0.21), (0.055, 0.03, 0.06)), ("c", (-0.25, 0.25, 0.18), (-0.33, 0.20, 0.24), 0.052, 0.042), ("u", (-0.34, 0.215, 0.26), (0.055, 0.03, 0.045))]
    q += [("c", (0.29, 0.29, 0.16), (0.24, 0.16, 0.18), 0.072, 0.045), ("c", (0.24, 0.16, 0.18), (0.31, 0.04, 0.18), 0.043, 0.034), ("u", (0.29, 0.03, 0.20), (0.055, 0.03, 0.05)), ("c", (0.31, 0.28, 0.06), (0.37, 0.16, 0.05), 0.065, 0.042), ("c", (0.37, 0.16, 0.05), (0.44, 0.04, 0.05), 0.042, 0.034)]
    q += [("b", (-0.33, 0.10, 0.22), (0.095, 0.10, 0.04))]                                                                                              # il libro
    coda = [(0.37, 0.36), (0.46, 0.47), (0.55, 0.44), (0.55, 0.33), (0.47, 0.30)]
    q += [("c", (*a, 0.07), (*b, 0.07), 0.024, 0.022) for a, b in zip(coda, coda[1:])]
    for d, n, ln in ((0.15, 7, 0.44), (0.05, 6, 0.40)):                                                                                                 # le ali, penne in fila
        q += [("c", (-0.10 + 0.02 * k, 0.44 + 0.030 * k, d), (-0.10 + 0.02 * k + ln * cs(0.12 + 0.085 * k), 0.44 + 0.030 * k + ln * 0.62 * sn(0.12 + 0.12 * k), d - 0.02), 0.040, 0.026) for k in range(n)]
        q += [("c", (-0.13, 0.42, d), (-0.09, 0.66, d - 0.01), 0.055, 0.045)]
    S_["leone"] = fai("lsd_leone", q, 0.0088, 3200, 1)
    # fiore in cima alla lunetta
    q = [("u", (0, 0.06, 0.05), (0.06, 0.07, 0.05)), ("u", (0, 0.24, 0.05), (0.055, 0.075, 0.045))]
    for l in (-1, 1):
        q += [("c", (0, 0.05, 0.04), (l * 0.12, 0.14, 0.05), 0.035, 0.035), ("c", (l * 0.12, 0.14, 0.05), (l * 0.17, 0.09, 0.05), 0.035, 0.03), ("c", (0, 0.14, 0.04), (l * 0.10, 0.27, 0.05), 0.032, 0.035), ("c", (0, 0.02, 0.04), (l * 0.20, 0.0, 0.04), 0.03, 0.03), ("u", (l * 0.22, 0.03, 0.04), (0.035, 0.035, 0.035))]
    S_["palmetta"] = fai("lsd_palmetta", q, 0.0115, 420, 1)
    S_["capitello"] = scultura.leggera("capitello", 420)
    S_["cap_lesena"] = scultura.leggera("capitello_lesena", 700)
    B_ = scultura.bestiario()
    S_["fiore"], S_["alloro"], S_["girale"] = B_["fiore"], B_["alloro"], B_["girale"]


# ---- Sedile --------------------------------------------------------------------------------------------------------------
def facce_pilastro(h, sol):
    """le due facce dei pilastri su questo lato: lastra coi cinque ovali da cui si vede la colonna chiusa dentro."""
    tagli = [ZOC - 0.02] + [(a[1] + b[0]) / 2 for a, b in zip(OVALI, OVALI[1:])] + [ARC]
    for s in (-1, 1):
        x0, x1 = (-h, -h + W) if s < 0 else (h - W, h - 0.22)                 # sullo spigolo destro arriva la lastra del lato accanto
        c = s * (h - W / 2)
        for (za, zb), t0, t1 in zip(OVALI, tagli, tagli[1:]):
            m, e = (za + zb) / 2, (zb - za) / 2
            ov = lambda a, b: [(c + a * math.cos(t), m + b * math.sin(t)) for t in (2 * math.pi * (k + 0.5) / 26 for k in range(24))]
            muro_forato(MU, x0, x1, t0, t1, ov(0.53, e - 0.045), -0.22, 0.0)
            anello(ME, ov(0.53, e - 0.045), ov(0.60, e + 0.01), [(0, -0.03), (0.0, 0.022), (0.85, 0.022), (1, -0.02)])
        lathe(FU, c, -0.05 - 0.62, ZOC, [(0, 0.62), (ARC - ZOC - 0.1, 0.62)], seg=36)
        # listello a mezza altezza della loggia, che attraversa anche l'ovale
        box(ME, c - W / 2 - (0.0 if s > 0 else 0.045), c + W / 2 + (0.0 if s < 0 else 0.045), 12.41, 12.48, -0.24, 0.045)
        # capitello: fiore in mezzo, volute agli spigoli, cordone, abaco incavato
        posa(RI, S_["fiore_cap"], c, 13.17, 0.0)
        for l in (-1, 1):
            posa(RI, S_["voluta_cap"], c + l * (W / 2 - 0.13), 13.13, 0.02, 1.0, -l)
        pl = [(c - W / 2 - 0.17, 0.17), (c - W / 2 + 0.10, 0.085), (c, 0.05), (c + W / 2 - 0.10, 0.085), (c + W / 2 + 0.17, 0.17)]
        scultura.lastra(ME, [(pl[0][0] + 0.17, -0.2)] + pl + [(pl[-1][0] - 0.17, -0.2)], 13.36, 13.50)


def loggia(h, i, sol):
    """balaustra, colonnine, tre archi: uguale sui quattro lati."""
    g = h - W                                                                 # mezza luce fra i pilastri
    p = g * 0.655                                                             # interasse degli archi
    ra, zi = 0.73, 12.53
    d1 = -R - 0.20
    sotto = [(-g - 0.02, TERR)]
    for k in (-1, 0, 1):
        a = [(k * p + ra * math.cos(t), zi + ra * math.sin(t)) for t in (math.pi * (1 - j / 14) for j in range(15))]
        sotto += [(k * p - ra, TERR)] + a + [(k * p + ra, TERR)]
    sotto += [(g + 0.02, TERR)]
    muro_sagomato(MU, sotto, ARC + 0.05, d1 - 0.42, d1)
    # davanzale su cui poggia la balaustra
    corsa(CO, [(-g, -R), (g, -R)], [(0.0, 9.96), (0.03, 9.99), (0.03, 10.10), (0.07, 10.14), (0.10, 10.20), (0.17, 10.24), (0.17, 10.31), (0.13, 10.37)], -0.45)
    dd = -R - 0.02                                                            # mezzeria della balaustra
    for x, w in ((-p / 2, 0.23), (p / 2, 0.23), (-g + 0.13, 0.13), (g - 0.13, 0.13)):
        box(ME, x - w, x + w, 10.36, RING, dd - 0.21, dd + 0.17)
        box(ME, x - w - 0.03 * (w > 0.2), x + w + 0.03 * (w > 0.2), 10.36, 10.45, dd - 0.21, dd + 0.20)
        box(CO, x - w - 0.04 * (w > 0.2), x + w + 0.04 * (w > 0.2), RING - 0.10, RING + 0.02, dd - 0.21, dd + 0.21)
        r = 0.158 if w > 0.2 else 0.115
        lathe(FU, x, dd, RING + 0.02, [(0, r * 1.35), (0.05, r * 1.38), (0.09, r * 1.12), (0.13, r * 1.2), (0.18, r), (1.0, r * 0.97), (1.84, r * 0.88), (1.86, r * 1.0), (1.90, r * 1.0), (1.92, r * 0.86)], seg=12)
        posa(RI, S_["capitello"], x, 13.24, dd, r / 0.2 * 0.92, kz=0.60)
        box(ME, x - r * 1.5, x + r * 1.5, 13.46, ARC + 0.02, dd - r * 1.5, dd + r * 1.35)
    for a, b in ((-g + 0.26, -p / 2 - 0.23), (-p / 2 + 0.23, p / 2 - 0.23), (p / 2 + 0.23, g - 0.26)):
        box(CO, a, b, RING - 0.26, RING - 0.20, dd - 0.11, dd + 0.11)
        box(CO, a, b, RING - 0.20, RING, dd - 0.15, dd + 0.15)
        box(CO, a, b, 10.36, 10.42, dd - 0.12, dd + 0.12)
        for k in range(5):
            x = a + (b - a) * (k + 0.5) / 5
            lathe(CL, x, dd, 10.42, [(0, 0.075), (0.045, 0.075), (0.06, 0.05), (0.16, 0.088), (0.24, 0.092), (0.36, 0.055), (0.47, 0.043), (0.50, 0.060), (0.53, 0.050), (0.58, 0.078), (0.64, 0.078)], seg=10)


def corona(x, z, d, r0, r1, alta, schiaccia):
    """corona aperta: cerchio che si allarga e giro di punte."""
    lathe(RI, x, d, z, [(0, r0 * 0.9), (0.02, r0), (0.05, r0), (0.06, r0 * 0.95), (alta * 0.8, r1 * 0.97), (alta * 0.85, r1), (alta, r1), (alta, r1 * 0.85), (alta * 0.6, r0 * 0.8)], seg=24, squash=schiaccia)
    for k in range(22):
        t = 2 * math.pi * k / 22
        ball(RI, x + r1 * 0.95 * math.cos(t), z + alta + 0.02, d + r1 * 0.95 * schiaccia * math.sin(t), 0.042, 5)


def arcone(h, i, sol):
    """grande arco acuto: muro, archivolto a foglie, collarini d'imposta, trofei e stemma; lato 0 piazza, lato 3 anfiteatro."""
    g = h - W
    z0 = PIANO - 0.03 if i == 0 else ZOC
    dm, dd = -R, -R - T
    ka = min(1.0, (g - 0.02) / 3.14)
    a = VA * ka
    m = acuto(DENTRO, ka)
    arc = intero(m)[::-1]                                                     # da sinistra a destra
    sol(True)
    muro_sagomato(MU, [(-g - 0.02, 0.0 if i == 3 else z0), (-a, 0.0 if i == 3 else z0), (-a, VS)] + arc[1:-1] + [(a, VS), (a, 0.0 if i == 3 else z0), (g + 0.02, 0.0 if i == 3 else z0)], TERR, dd, dm)
    if i == 3:                                                                # parapetto pieno sotto il vetro
        box(ZO, -a - 0.01, a + 0.01, 0.0, ZOC - 0.03, dd, dm)
    sol(False)
    # archivolto: fascia a foglie dentro, gole lisce fuori
    f = intero(acuto(FUORI, ka))[::-1]
    fascia_arco(CO, arc, f, [(0.02, dm - 0.05), (0.02, dm + 0.05), (0.08, dm + 0.085), (0.40, dm + 0.07), (0.44, dm + 0.03), (0.44, dm - 0.05)])
    fascia_arco(ME, arc, f, [(0.43, dm - 0.05), (0.43, dm + 0.10), (0.52, dm + 0.125), (0.60, dm + 0.10), (0.66, dm + 0.10), (0.72, dm + 0.13), (0.90, dm + 0.16), (1.0, dm + 0.12), (1.0, dm - 0.05)])
    c = [(p[0] + (q[0] - p[0]) * 0.24, p[1] + (q[1] - p[1]) * 0.24) for p, q in zip(arc, f)]
    lung = [0.0]
    for p, q in zip(c, c[1:]):
        lung.append(lung[-1] + math.dist(p, q))
    n = round(lung[-1] / 0.165)
    for k in range(n):
        s = lung[-1] * (k + 0.5) / n
        if abs(s - lung[-1] / 2) < 0.24:
            continue
        j = next(j for j, v in enumerate(lung) if v >= s)
        u = (s - lung[j - 1]) / (lung[j] - lung[j - 1])
        p, q = c[j - 1], c[j]
        ang = math.atan2(q[1] - p[1], q[0] - p[0]) + (-math.pi / 2 if s < lung[-1] / 2 else math.pi / 2)
        posa(FO, S_["ovolo"], p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, dm + 0.06, 1.0, giro=ang)
    zk = 8.80
    if i == 3:
        posa(RI, S_["maschera"], 0.0, zk - 0.06, dm + 0.06, 1.25)
    else:                                                                     # sulla piazza la chiave è un ricciolo di foglie
        posa(RI, S_["palmetta"], 0.0, zk - 0.26, dm + 0.08, 1.35)
        chiocciola(ME, 0.0, zk - 0.26, 0.17, dm + 0.02, dm + 0.20, 1, 1.5)
    # collarini d'imposta: capitello ionico sotto, foglie gonfie sopra; girano dentro il vano fino al vetro
    for s in (-1, 1):
        if s < 0:
            pl = [(-g, dm), (-a, dm), (-a, dd)]
            corsa(ME, pl, [(0.0, 4.70), (0.045, 4.73), (0.045, 4.79), (0.0, 4.82)], -0.1)
            corsa(ME, pl, [(0.02, 5.00), (0.09, 5.03), (0.09, 5.09), (0.03, 5.12)], -0.1)
            corsa(CO, pl, [(0.05, 5.46), (0.17, 5.49), (0.19, 5.55), (0.10, 5.58)], -0.1)
            corsa(FO, pl, [(0.02, 5.11), (0.05, 5.47)], -0.1)
        else:
            pl = [(a, dd), (a, dm), (g, dm)]
            for mt, pr in ((ME, [(0.0, 4.70), (0.045, 4.73), (0.045, 4.79), (0.0, 4.82)]), (ME, [(0.02, 5.00), (0.09, 5.03), (0.09, 5.09), (0.03, 5.12)]),
                           (CO, [(0.05, 5.46), (0.17, 5.49), (0.19, 5.55), (0.10, 5.58)]), (FO, [(0.02, 5.11), (0.05, 5.47)])):
                corsa(mt, pl, pr, -0.1)
        nf = max(3, round((g - a) / 0.105))
        for k in range(nf):
            posa(FO, S_["baccello"], s * (a + (g - a) * (k + 0.5) / nf), 5.08, dm + 0.03)
        chiocciola(ME, s * (a + 0.07), 4.93, 0.085, dm - 0.02, dm + 0.11, s, 1.5)
        prima = kit.frame[:]                                                  # le stesse foglie sullo stipite
        cx, cy, ux, uy, nx, ny = prima
        px, py = cx + ux * s * a + nx * (dm + dd) / 2, cy + uy * s * a + ny * (dm + dd) / 2
        kit.frame[:] = [px, py, s * nx, s * ny, -s * ux, -s * uy]
        for k in range(10):
            posa(FO, S_["baccello"], -T / 2 + T * (k + 0.5) / 10, 5.08, 0.03)
        kit.frame[:] = prima
    # listello sotto il davanzale e rilievi
    box(ME, -g, g, 9.90, 9.97, dm - 0.1, dm + 0.035)
    A_, B_ = ("trofeo_a", "trofeo_b") if i == 3 else ("trofeo_b", "trofeo_a")
    kx = g / 3.25
    posa(RI, S_[A_], 0.0, 0.0, dm - 0.02, kx, 1, 1.0)
    posa(RI, S_[B_], 0.0, 0.0, dm - 0.02, kx, -1, 1.0)
    if i == 3:
        posa(RI, S_["stemma_lecce"], 0.0, 8.94, dm + 0.03, 1.0)
        corona(0.0, 10.06, dm + 0.08, 0.40, 0.58, 0.20, 0.55)
    else:
        posa(RI, S_["stemma_reale"], 0.0, 9.16, dm + 0.10, 1.10)
        corona(0.0, 10.36, dm + 0.20, 0.32, 0.40, 0.16, 0.6)
    # vetrata: due costole verticali e i giunti, coi ragni d'acciaio. Le lastre sono trasparenti: non si disegnano
    zv = ZOC if i == 3 else PIANO
    alto = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(arc, arc[1:]) if p[0] <= x <= q[0])
    dv = dd + 0.22
    for x in (-0.88, 0.88):
        box(VT, x - 0.012, x + 0.012, zv, alto(abs(x)) - 0.03, dv - 0.17, dv - 0.02)
        box(AC, x - 0.018, x + 0.018, zv, alto(abs(x)) - 0.03, dv - 0.018, dv + 0.004)
    zz = [z for z in (3.33, 5.74, 7.25) if z > zv]
    for z in zz[:2]:
        w = a - 0.02 if z < VS else next(x for x in [a - 0.02 * k for k in range(150)] if alto(x) >= z) - 0.02
        box(VT, -w, w, z - 0.012, z + 0.012, dv - 0.02, dv)
        for x in (-w + 0.10, w - 0.10):
            disc(AC, x, z + 0.10, 0.028, dv - 0.04, dv + 0.025, 8)
    for x in (-0.88, 0.88):
        for z in zz + ([1.98] if i == 0 else [2.45]):
            for p, q in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                tube(AC, (x, z, dv - 0.05), (x + p * 0.11, z + q * 0.11, dv - 0.02), 0.012, seg=5)
                disc(AC, x + p * 0.11, z + q * 0.11, 0.026, dv - 0.03, dv + 0.02, 8)
    if i == 0:
        for s in (-1, 1):                                                     # la porta di vetro, aperta in dentro: maniglioni e cerniere
            box(AC, s * 0.84 - 0.03, s * 0.84 + 0.03, PIANO, PIANO + 0.10, dv - 0.95, dv - 0.04)
            tube(AC, (s * 0.80, PIANO + 0.35, dv - 0.86), (s * 0.80, PIANO + 1.75, dv - 0.86), 0.018, seg=8)


def zoccoli(sol):
    """zoccolo coi pilastri in risalto: gira tutto attorno e si apre sotto l'arco della piazza."""
    prof = [(0.12, 0.0), (0.12, 1.38), (0.15, 1.42), (0.15, 1.50), (0.10, 1.56), (0.07, 1.62), (0.02, ZOC)]
    a, b, w, r = A, B, W, R
    dentro = VA * (a - w - 0.02) / 3.14
    giro_ = [(dentro, -b + r + 0.9), (dentro, -b + r), (a - w, -b + r), (a - w, -b), (a, -b), (a, -b + w), (a - r, -b + w), (a - r, b - w), (a, b - w), (a, b), (a - w, b), (a - w, b - r),
             (-a + w, b - r), (-a + w, b), (-a, b), (-a, b - w), (-a + r, b - w), (-a + r, -b + w), (-a, -b + w), (-a, -b), (-a + w, -b), (-a + w, -b + r), (-dentro, -b + r), (-dentro, -b + r + 0.9)]
    kit.set_origin()
    corsa(ZO, [(x, -y) for x, y in giro_], prof, -0.2)
    # verso l'anfiteatro lo zoccolo poggia su un cordolo più largo
    lato(3)
    box(ZO, -B - 0.05, B - 0.10, 0.0, 0.24, -0.1, 0.40)
    box(CO, -B - 0.05, B - 0.10, 0.24, 0.31, -0.1, 0.46)
    for x in (-B + W / 2, B - W / 2):                                         # i faretti
        box(FE, x - 0.12, x + 0.12, 0.31, 0.42, 0.22, 0.40)


def corpo(sol):
    """nuclei dei pilastri, muri ciechi, terrazza, trabeazione."""
    sol(True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kit.set_origin()
            x0, x1 = sorted((sx * (A - 0.22), sx * (A - W)))
            y0, y1 = sorted((-sy * (B - 0.22), -sy * (B - W)))
            box(ME, x0, x1, ZOC - 0.05, ARC + 0.3, y0, y1)                    # dentro gli ovali, di fianco alla colonna, si vede questo
            x0, x1 = sorted((sx * A, sx * (A - W)))
            y0, y1 = sorted((-sy * B, -sy * (B - W)))
            box(ZO, x0, x1, 0.0, ZOC - 0.05, y0, y1)
    for i in (1, 2):                                                          # i due lati ciechi
        g = lato(i) - W
        box(MU, -g - 0.02, g + 0.02, 0.0, TERR, -R - T, -R)
    kit.set_origin()
    box(TE, -A + R + 0.3, A - R - 0.3, 9.90, TERR, -B + R + 0.3, B - R - 0.3)
    sol(False)
    # sulla terrazza: la botola col lucernario
    box(TE, -1.9, 1.6, TERR - 0.02, TERR + 0.35, -2.6, -1.0)
    box(CO, -1.98, 1.68, TERR + 0.35, TERR + 0.43, -2.68, -0.92)
    box(VE, 0.6, 1.5, TERR + 0.43, TERR + 0.50, 0.4, 1.8)
    box(TE, 0.5, 1.6, TERR - 0.02, TERR + 0.43, 0.3, 1.9)
    # trabeazione: due fasce, fregio liscio, cornice a gradini sottili. Un giro solo, coi pilastri in risalto
    pm = pianta_mossa(0.24)
    giro(ME, pm, [(-0.02, ARC - 0.01), (0.02, ARC), (0.02, 13.62), (0.05, 13.63), (0.05, 13.76), (0.08, 13.78), (0.12, 13.85), (0.12, 13.90), (0.0, 13.93), (0.0, 14.28)], -0.62)
    giro(CO, pm, [(0.0, 14.27), (0.05, 14.31), (0.06, 14.38), (0.14, 14.42), (0.15, 14.49), (0.24, 14.53), (0.26, 14.61), (0.35, 14.65)], -0.62)
    giro(SC, pm, [(0.35, 14.645), (0.41, 14.68), (0.43, 14.76), (0.43, CIMA)], -0.62)
    for i in range(4):
        h = lato(i)
        facce_pilastro(h, sol)
        loggia(h, i, sol)
    # il lato di dietro: armadio dei contatori, scatola del gas
    g = lato(2) - W
    box(FE, g - 1.05, g - 0.50, ZOC - 0.02, ZOC + 1.25, -R - 0.02, -R + 0.05)
    box(VE, g - 1.0, g - 0.55, ZOC + 0.04, ZOC + 1.19, -R + 0.04, -R + 0.062)
    box(BI, -g + 1.15, -g + 1.40, ZOC + 1.15, ZOC + 1.55, -R - 0.02, -R + 0.12)


def interno(sol):
    """sala col pavimento, crociera affrescata, camino, busto di Carlo di Borbone sulla lapide, statua antica di Sant'Oronzo."""
    ix, iy = A - R - T, B - R - T
    kit.set_origin()
    sol(True)
    box(PV, -ix - 0.05, ix + 0.05, PIANO - 0.25, PIANO, -iy - 0.05, iy + 0.05)
    box(GR, -2.62, 2.62, PIANO - 0.25, PIANO, iy, B - R + 0.02)                # la soglia sotto l'arco della piazza
    sol(False)
    for i in range(4):                                                        # pareti interne: una pelle chiara, solo dove il muro non è già l'arco
        h = lato(i) - R - T
        if i in (1, 2):
            box(IN, -h, h, PIANO, 9.0, -R - T - 0.03, -R - T + 0.02)
    # crociera acuta: la volta è il più alto dei due archi
    f = lambda t, a: VS + 0.05 + 3.75 * math.sqrt(max(0.0, 1 - (abs(t) / a) ** 1.9))
    n = 10
    q = [math.sin(math.pi / 2 * (-1 + 2 * k / n)) for k in range(n + 1)]
    m = n + 1                                                                 # solido chiuso (sotto la volta, sopra un piano nascosto): così le facce guardano in basso
    v = [(x * ix, y * iy, max(f(x, 1.0), f(y, 1.0))) for y in q for x in q] + [(x * ix, y * iy, 9.80) for y in q for x in q]
    fc = [[j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1] for j in range(n) for i in range(n)]
    fc += [[m * m + k for k in reversed(a)] for a in fc]
    bordo = [i for i in range(n)] + [j * m + n for j in range(n)] + [n * m + i for i in range(n, 0, -1)] + [j * m for j in range(n, 0, -1)]
    kit.add(AF, v, fc + [[a, b, m * m + b, m * m + a] for a, b in zip(bordo, bordo[1:] + bordo[:1])])
    for s in (-1, 1):                                                         # costoloni sulle diagonali, a festoni
        p = [(s * t * ix, -t * iy, f(t, 1.0) - 0.05) for t in (0.93 * math.sin(math.pi / 2 * (-1 + 2 * k / 24)) for k in range(25))]
        kit.set_origin()
        scultura.cordone(ME, [(x, z, d) for x, d, z in p], 0.13, 0, seg=6)
    lathe(ME, 0.0, 0.0, 9.0, [(0.0, 0.10), (0.05, 0.42), (0.14, 0.50), (0.30, 0.50)], seg=16)
    for sx in (-1, 1):                                                        # peducci negli angoli
        for sy in (-1, 1):
            px, py = A - W - 0.03, B - W - 0.03                               # il pilastro che dentro fa da angolo, con la sua fascia
            for mt, z0, z1, e in ((IN, PIANO, 9.0, 0.0), (ME, 4.70, 4.80, 0.05), (ME, 5.00, 5.10, 0.08), (FO, 5.10, 5.46, 0.04), (CO, 5.46, 5.57, 0.14)):
                a, b = sorted((sx * (px - e), sx * (ix + 0.02)))
                c, d_ = sorted((-sy * (py - e), -sy * (iy + 0.02)))
                box(mt, a, b, z0, z1, c, d_)
    # lapide e busto: di fronte a chi guarda dall'anfiteatro
    h = lato(1)
    kit.frame[4:] = [-kit.frame[4], -kit.frame[5]]                            # si lavora dal di dentro
    kit.frame[2:4] = [-kit.frame[2], -kit.frame[3]]
    d = R + T - 0.02
    box(ME, -1.02, 1.02, 3.05, 6.55, d, d + 0.10)
    box(BI, -0.86, 0.86, 3.20, 5.05, d + 0.08, d + 0.13)
    for k in range(7):
        box(CA, -0.70, 0.70 - 0.10 * (k % 3), 4.78 - 0.22 * k, 4.81 - 0.22 * k, d + 0.12, d + 0.134)
    box(CO, -1.16, 1.16, 2.93, 3.07, d, d + 0.18)
    box(CO, -0.62, 0.62, 5.08, 5.20, d + 0.05, d + 0.42)
    posa(BI, scultura.leggera("erma", 900), 0.0, 5.18, d + 0.22, 0.80)
    corsa(CO, [(-1.16, d + 0.05), (1.16, d + 0.05)], [(0.0, 6.50), (0.12, 6.56), (0.16, 6.64)], -0.05)
    # camino grande sulla parete di fondo e due porticine
    h = lato(2)
    kit.frame[2:] = [-c for c in kit.frame[2:]]
    for s in (-1, 1):
        box(CA, s * 1.30 - 0.18, s * 1.30 + 0.18, PIANO, 3.05, d, d + 0.42)
        chiocciola(ME, s * 1.30, 2.86, 0.16, d + 0.30, d + 0.50, s, 1.5)
        box(LG, s * 2.45 - 0.40, s * 2.45 + 0.40, PIANO, PIANO + 2.0, d, d + 0.075)
        box(CA, s * 2.45 - 0.50, s * 2.45 + 0.50, PIANO + 2.0, PIANO + 2.14, d, d + 0.12)
    box(BU, -1.13, 1.13, PIANO, 2.80, d - 0.01, d + 0.075)
    box(CA, -1.62, 1.62, 3.02, 3.30, d, d + 0.55)
    box(CO, -1.75, 1.75, 3.28, 3.40, d, d + 0.66)
    kit.prism(CA, [(-1.45, 3.40), (1.45, 3.40), (0.75, 5.0), (-0.75, 5.0)], d, d + 0.35)
    posa(RI, scultura.leggera("stemma_corona", 900), 0.0, 4.25, d + 0.33, 1.0)
    # il banco dell'infopoint, qualche sedia
    kit.set_origin()
    box(BI, 1.35, 2.95, PIANO, PIANO + 1.05, -1.2, -0.65)
    box(LG, 1.28, 3.02, PIANO + 1.05, PIANO + 1.10, -1.28, -0.57)
    santo_antico()


def santo_antico():
    """la statua vera del 1739 (legno e rame), scesa dalla colonna: la stessa scolpita per `lecce_santoronzo`, su una base bassa."""
    import monumenti
    prima, cornice = {k: v for k, v in kit.parts.items()}, kit.frame[:]
    kit.parts.clear()
    monumenti._so_statua()
    pezzi = dict(kit.parts)
    kit.parts.clear()
    kit.parts.update(prima)
    cx, cy, ux, uy, nx, ny = kit.frame
    zmin = min(p[2] for v, _ in pezzi.values() for p in v)
    giro_, px, py = math.radians(-128), -1.55, 1.55                           # sta in fondo a sinistra e guarda chi entra dalla piazza
    c, s = math.cos(giro_), math.sin(giro_)
    for m, (v, f) in pezzi.items():
        w = []
        for x, y, z in v:
            a, b = (x - cx) * ux + (y - cy) * uy, (x - cx) * nx + (y - cy) * ny       # a = lungo il fianco, b = davanti
            w.append((px + a * math.cos(giro_ + math.pi / 2) + b * c, py + a * math.sin(giro_ + math.pi / 2) + b * s, PIANO + 0.32 + z - zmin))
        me = bpy.data.meshes.new("so")
        me.from_pydata(w, [], f)
        ob = bpy.data.objects.new("so", me)
        bpy.context.scene.collection.objects.link(ob)
        r = ob.modifiers.new("a", "DECIMATE")
        r.ratio = 0.42 if sum(len(q) - 2 for q in f) > 3000 else 1.0
        bpy.context.view_layer.update()
        m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        kit.add(m, [tuple(p.co) for p in m2.vertices], [list(p.vertices) for p in m2.polygons])
        bpy.data.objects.remove(ob)
    kit.frame[:] = cornice
    kit.set_origin()
    lathe(CA, px, -py, PIANO, [(0, 0.95), (0.06, 0.95), (0.08, 0.88), (0.30, 0.88), (0.33, 0.92)], seg=24)


def gradinata(sol):
    """i gradini della piazza: a sinistra li chiude il parapetto traforato, a destra girano davanti a San Marco."""
    kit.set_origin()
    sol(True)
    n, al = 6, PIANO / 6
    for k in range(n):
        e = 0.35 * k
        z1 = PIANO - al * k
        box(GR, -A - 0.02, 3.55 + e, 0.0 if k == n - 1 else z1 - al - 0.02, z1 - 0.045, B - R - 0.6, B + 0.55 + e)
        box(GR, -A - 0.02, 3.58 + e, z1 - 0.05, z1, B - R - 0.6, B + 0.585 + e)
    box(ZO, -A - 0.16, -A + 0.10, 0.0, 1.46, B + 0.05, B + 2.62)
    sol(False)
    box(CO, -A - 0.22, -A + 0.16, 1.46, 1.60, B + 0.05, B + 2.70)
    kit.frame[:] = [-A - 0.16, -B - 1.33, 0.0, -1.0, -1.0, 0.0]               # le due X scolpite, viste dall'anfiteatro
    for x in (-0.62, 0.62):
        for s in (-1, 1):
            box(ZO, x + s * 0.55 - 0.06, x + s * 0.55 + 0.06, 0.30, 1.46, -0.02, 0.05)
            nastro(ZO, [(x - 0.50, 0.88 - s * 0.42), (x + 0.50, 0.88 + s * 0.42)], 0.12, -0.02, 0.05)
        box(ZO, x - 0.6, x + 0.6, 0.30, 0.42, -0.02, 0.05)
        disc(ZO, x, 0.88, 0.13, -0.02, 0.075, 8)
        box(OM, x - 0.5, x + 0.5, 0.42, 1.44, -0.02, 0.006)


# ---- San Marco -----------------------------------------------------------------------------------------------------------
def san_marco(sol):
    x0, x1, y0 = SX0, SX1, -B - SY
    xa = A - R - 0.02                                                         # il fianco interno muore contro il Sedile
    y1 = y0 + SD
    kit.set_origin()
    pianta = [(x0, y0), (x1, y0), (x1, y1), (xa, y1)]
    h = kit.set_frame((x0, y0), (x1, y0))
    oc, op = -0.03, -0.12                                                     # assi dell'oculo e del portale
    zo, ro = 5.30, 0.47
    sol(True)
    muro_tondo(SM, oc, zo, ro, -h, h, 4.60, SH - 0.14, -0.5, 0.0, 20)
    box(SM, -h, op - 0.565, 0.0, 4.60, -0.5, 0.0)
    box(SM, op + 0.565, h, 0.0, 4.60, -0.5, 0.0)
    box(SM, op - 0.565, op + 0.565, 2.45, 4.60, -0.5, 0.0)
    kit.set_origin()
    box(SM, xa, x1, 0.0, SH - 0.14, -y1, -y0 - 0.5)
    box(TE, xa, x1 - 0.02, SH - 0.2, SH - 0.10, -y1, -y0 - 0.05)
    sol(False)
    # zoccolo, trabeazione, lesene d'angolo; girano anche sul fianco libero e dietro
    giro_ = [(x0, y0 + 0.55), (x0, y0), (x1, y0), (x1, y1), (A + 0.02, y1)]
    pl = [(x, -y) for x, y in giro_]
    prof = [(0.09, 0.0), (0.09, 0.20), (0.06, 0.24), (0.06, 0.34), (0.02, 0.40)]
    kit.set_frame((x0, y0), (x1, y0))
    pf = [(-h, -0.5), (-h, 0.0), (op - 1.17, 0.0)]
    corsa(SM, pf, prof, -0.1)
    corsa(SM, [(op + 1.17, 0.0), (h, 0.0), (h, -SD), (-0.9, -SD)], prof, -0.1)
    kit.set_origin()
    corsa(SP, pl, [(0.02, 6.33), (0.05, 6.35), (0.05, 6.44), (0.08, 6.46), (0.10, 6.51), (0.02, 6.54)], -0.1)
    corsa(SM, pl, [(0.02, 6.52), (0.02, 6.90)], -0.1)
    corsa(SP, pl, [(0.02, 6.88), (0.07, 6.92), (0.09, 6.98), (0.15, 7.01), (0.17, 7.07)], -0.3)
    corsa(SC, pl, [(0.17, 7.065), (0.20, 7.09), (0.20, SH + 0.03)], -0.3)
    kit.set_frame((x0, y0), (x1, y0))
    k_ = 0.52 / 1.6
    for s in (-1, 1):
        c = s * (h - 0.26)
        box(SM, c - 0.26, c + 0.26, 0.38, 6.02, -0.05, 0.055)
        box(SP, c - 0.28, c + 0.28, 5.97, 6.03, -0.05, 0.085)
        posa(SF, S_["cap_lesena"], c, 6.02, 0.03, k_, kz=0.215)
    for k in range(48):                                                       # orlo di foglioline sotto la cornice
        ball(SF, -h + 2 * h * (k + 0.5) / 48, 6.885, 0.05, 0.042, 5)
    # il corso di pietre mangiate dal vento, da una parte e dall'altra del portale
    for a, b, za, zb in ((-h + 0.03, op - 1.02, 1.12, 1.50), (op + 1.02, h - 0.55, 0.92, 1.18)):
        box(SR, a, b, za, zb, -0.05, 0.012)
    portale(h, op, sol)
    # oculo: ghiera a foglie, strombo, vetro con la croce di ferro
    tornito(SP, oc, zo, [(ro - 0.02, -0.34), (ro - 0.02, -0.02), (ro + 0.03, 0.05), (ro + 0.24, 0.06), (ro + 0.27, 0.09), (ro + 0.31, 0.08), (ro + 0.31, -0.05)], 36)
    disc(VE, oc, zo, ro, -0.36, -0.30, 24)
    for k in range(18):
        t = 2 * math.pi * k / 18
        posa(SF, S_["alloro"], oc + (ro + 0.135) * math.cos(t), zo + (ro + 0.135) * math.sin(t), 0.045, 0.80, 1, giro=t + math.pi / 2 + 0.5)
    for k in range(36):
        t = 2 * math.pi * (k + 0.5) / 36
        ball(SP, oc + (ro + 0.0) * math.cos(t), zo + (ro + 0.0) * math.sin(t), -0.01, 0.034, 6)
    box(FE, oc - 0.02, oc + 0.02, zo - ro, zo + ro, -0.31, -0.27)
    for z in (-0.16, 0.16):
        box(FE, oc - ro, oc + ro, zo + z - 0.015, zo + z + 0.015, -0.31, -0.27)
    # fioriere davanti
    for x, fio in ((op - 1.75, 0), (op + 1.75, 1), (op + 2.60, 2)):
        lathe(TC, x, 0.62, 0.0, [(0, 0.17), (0.04, 0.19), (0.36, 0.28), (0.40, 0.31), (0.44, 0.31), (0.44, 0.26), (0.38, 0.24)], seg=14)
        for k in range(9):
            t, r = 2.4 * k, 0.06 + 0.02 * k
            ball(FD, x + r * math.cos(t), 0.50 + 0.03 * (k % 3), 0.62 + r * math.sin(t), 0.12, 6)
            if fio:
                ball(FR, x + (r + 0.05) * math.cos(t + 0.8), 0.60 + 0.02 * (k % 3), 0.62 + (r + 0.05) * math.sin(t + 0.8), 0.045, 5)
    porta_laterale(x1, y0, y1)


def portale(h, op, sol):
    """portale di Giangiacomo dell'Acaya (attribuito): due mezze colonne intagliate, fregio, lunetta col leone fra due pilastrini."""
    XC = 0.86                                                                 # asse delle colonne
    # porta verde a riquadri, targa d'ottone
    box(PO, op - 0.565, op + 0.565, 0.10, 2.46, -0.36, -0.28)
    box(GR, op - 0.62, op + 0.62, 0.0, 0.11, -0.4, 0.30)
    for i in range(4):
        for j in range(6):
            c, z = op - 0.42 + 0.28 * i, 0.30 + 0.375 * j
            v = [kit.P(c + a, z + b, -0.285) for a, b in ((-0.115, -0.15), (0.115, -0.15), (0.115, 0.15), (-0.115, 0.15))] + [kit.P(c + a, z + b, -0.255) for a, b in ((-0.075, -0.105), (0.075, -0.105), (0.075, 0.105), (-0.075, 0.105))]
            kit.add(PP, v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]])
    box(PO, op - 0.012, op + 0.012, 0.10, 2.46, -0.30, -0.25)
    box(OT, op - 0.53, op - 0.13, 1.68, 2.02, -0.29, -0.235)
    # stipiti intagliati e lesene di fianco
    for s in (-1, 1):
        box(SP, op + s * 0.63 - 0.065, op + s * 0.63 + 0.065, 0.0, 2.47, -0.36, 0.05)
        box(SF, op + s * 1.10 - 0.075, op + s * 1.10 + 0.075, 1.06, 2.42, -0.05, 0.06)
        for k in range(7):
            posa(SF, S_["alloro"], op + s * 1.10, 1.18 + 0.18 * k, 0.045, 0.42, 1, giro=math.pi / 2)
        # piedistallo
        c = op + s * XC
        box(SP, c - 0.20, c + 0.20, 0.0, 1.02, -0.05, 0.36)
        box(SP, c - 0.24, c + 0.24, 0.0, 0.16, -0.05, 0.40)
        box(SP, c - 0.22, c + 0.22, 0.16, 0.22, -0.05, 0.38)
        box(SP, c - 0.26, c + 0.26, 1.00, 1.09, -0.05, 0.42)
        # colonna intagliata: due tratti con anello, coperta di foglioline
        lathe(SP, c, 0.18, 1.09, [(0, 0.155), (0.04, 0.16), (0.07, 0.13), (0.10, 0.15), (0.13, 0.12)], seg=14)
        lathe(SF, c, 0.18, 1.21, [(0, 0.122), (0.42, 0.120), (0.43, 0.145), (0.48, 0.145), (0.49, 0.116), (1.03, 0.105), (1.04, 0.122), (1.08, 0.122)], seg=14)
        for j in range(8):
            if j == 3:
                continue
            for k in range(5):
                t = math.pi * (0.10 + 0.80 * (k + 0.5 * (j % 2)) / 4.6)
                ball(SF, c + 0.115 * math.cos(t), 1.29 + 0.125 * j, 0.18 + 0.115 * math.sin(t), 0.034, 5)
        posa(SF, S_["capitello"], c, 2.29, 0.18, 0.62, kz=0.50)
    # architrave, fregio a girali e cornice con i risalti sulle colonne
    e, w = 0.24, 1.22
    pl = [(op - w, 0.0), (op - w, 0.10), (op - XC - e, 0.10), (op - XC - e, 0.30), (op - XC + e, 0.30), (op - XC + e, 0.10), (op + XC - e, 0.10), (op + XC - e, 0.30), (op + XC + e, 0.30), (op + XC + e, 0.10), (op + w, 0.10), (op + w, 0.0)]
    corsa(SP, pl, [(0.0, 2.50), (0.0, 2.60), (0.025, 2.61), (0.025, 2.70), (0.05, 2.73), (0.02, 2.76)], -0.09)
    corsa(SF, pl, [(0.0, 2.75), (0.0, 3.05)], -0.09)
    corsa(SP, pl, [(0.0, 3.04), (0.04, 3.07), (0.04, 3.13), (0.10, 3.16), (0.14, 3.24), (0.17, 3.26), (0.17, 3.33)], -0.09)
    for k in range(5):
        posa(SF, S_["girale"], op - 0.50 + 0.25 * k, 2.90, 0.09, 0.42, 1 if k % 2 else -1)
    for k in range(22):                                                       # dentelli
        x = op - w + 0.06 + (2 * w - 0.12) * k / 21
        q = 0.30 if XC - e < abs(x - op) < XC + e else 0.10
        box(SP, x - 0.028, x + 0.028, 3.065, 3.125, q, q + 0.075)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            posa(SF, S_["alloro"], op + s * XC + 0.13 * k, 2.90, 0.29, 0.55, s, giro=0.6 * k)
    # sopra: fondo, pilastrini, cornice alta
    z0, zt = 3.33, 4.40
    for s in (-1, 1):
        c = op + s * 1.05
        box(SP, c - 0.115, c + 0.115, z0, zt, -0.05, 0.085)
        box(SF, c - 0.085, c + 0.085, z0 + 0.10, zt - 0.20, 0.0, 0.105)
        for k in range(5):
            posa(SF, S_["alloro"], c, z0 + 0.19 + 0.15 * k, 0.09, 0.42, 1, giro=math.pi / 2)
        box(SP, c - 0.14, c + 0.14, zt - 0.15, zt, -0.05, 0.12)
        posa(SF, S_["girale"], op + s * 0.80, z0 + 0.14, 0.06, 0.42, s)
    corsa(SP, [(op - 1.20, 0.0), (op - 1.20, 0.08), (op + 1.20, 0.08), (op + 1.20, 0.0)], [(0.0, zt), (0.02, zt + 0.07), (0.07, zt + 0.10), (0.11, zt + 0.17), (0.11, zt + 0.23)], -0.07)
    # lunetta: archivolto a foglie, nicchia scura, il leone
    ra = 0.76
    arco(SP, op, z0, ra, ra, 0.20, -0.05, 0.10, 20)
    arco(SP, op, z0, ra - 0.18, ra - 0.18, 0.05, -0.20, 0.13, 20)
    arco(SP, op, z0, ra + 0.035, ra + 0.035, 0.045, -0.05, 0.13, 20)
    kit.half_disc(OM, op, z0, ra - 0.18, -0.26, 0.004, 14)
    for k in range(11):
        t = math.pi * (k + 0.5) / 11
        posa(SF, S_["fiore"], op + (ra - 0.10) * math.cos(t), z0 + (ra - 0.10) * math.sin(t), 0.075, 0.40)
    for k in range(22):
        t = math.pi * (k + 0.5) / 22
        ball(SF, op + (ra + 0.06) * math.cos(t), z0 + (ra + 0.06) * math.sin(t), 0.06, 0.032, 5)
    posa(SF, S_["palmetta"], op, z0 + ra + 0.02, 0.06, 0.95)
    posa(SL, S_["leone"], op, z0 + 0.0, 0.02, 0.93)
    v = 0.022                                                                 # sul libro: PAX TIBI MARCE EVANGELISTA MEVS
    for r, tx in enumerate(("PAX TIBI", "MARCE", "EVANGE", "LISTA", "MEVS")):
        box(OM, op - 0.36, op - 0.36 + 0.013 * len(tx), z0 + 0.155 - 0.032 * r, z0 + 0.155 - 0.032 * r + 0.012, 0.23, 0.264)


def porta_laterale(x1, y0, y1):
    """porta sul fianco libero (stimata: nessuna foto): cornice del Cinquecento a riquadri, fregio, epigrafe, cornice sottile."""
    kit.set_frame((x1, y0 + 2.6), (x1, y0 + 5.4))
    box(PO, -0.50, 0.50, 0.10, 2.25, -0.05, 0.02)
    for i in (-1, 1):
        for j in range(5):
            box(PP, i * 0.24 - 0.19, i * 0.24 + 0.19, 0.20 + 0.41 * j, 0.52 + 0.41 * j, 0.01, 0.045)
    box(GR, -0.72, 0.72, 0.0, 0.11, -0.05, 0.35)
    for s in (-1, 1):
        c = s * 0.64
        box(SP, c - 0.14, c + 0.14, 0.0, 2.25, -0.05, 0.11)
        box(SP, c - 0.17, c + 0.17, 0.0, 0.34, -0.05, 0.14)
        box(SF, c - 0.09, c + 0.09, 0.46, 2.02, 0.10, 0.125)
        for k in range(8):
            posa(SF, S_["alloro"], c, 0.60 + 0.18 * k, 0.11, 0.42, 1, giro=math.pi / 2)
        box(SP, c - 0.17, c + 0.17, 2.10, 2.25, -0.05, 0.14)
    corsa(SP, [(-0.80, 0.0), (-0.80, 0.10), (0.80, 0.10), (0.80, 0.0)], [(0.0, 2.25), (0.0, 2.36), (0.03, 2.38), (0.03, 2.45)], -0.08)
    box(SF, -0.80, 0.80, 2.45, 2.74, -0.05, 0.10)
    for k in range(7):
        posa(SF, S_["girale"], -0.66 + 0.22 * k, 2.595, 0.09, 0.40, 1 if k % 2 else -1)
    corsa(SP, [(-0.80, 0.0), (-0.80, 0.10), (0.80, 0.10), (0.80, 0.0)], [(0.0, 2.73), (0.05, 2.77), (0.12, 2.83), (0.12, 2.89)], -0.08)
    box(SP, -0.62, 0.62, 2.95, 3.50, -0.05, 0.05)                            # l'epigrafe di Giovanni Cristino, console dei Veneziani (1543)
    for k in range(4):
        box(OM, -0.50, 0.50 - 0.07 * (k % 2), 3.375 - 0.11 * k, 3.40 - 0.11 * k, 0.04, 0.054)
    for a, b, za, zb in ((-0.66, 0.66, 3.50, 3.56), (-0.66, 0.66, 2.92, 2.97), (-0.66, -0.60, 2.95, 3.52), (0.60, 0.66, 2.95, 3.52)):
        box(SP, a, b, za, zb, -0.05, 0.075)


# ---- insieme -------------------------------------------------------------------------------------------------------------
def vetri_solidi():
    """le lastre trasparenti fermano chi cammina, tranne la porta aperta in mezzo: solo nella mesh delle collisioni."""
    buttati = []
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: buttati.append(a)
    for i in (0, 3):
        lato(i)
        d = -R - T + 0.2
        for a, b in (((-VA, -0.88), (0.88, VA)) if i == 0 else ((-VA, VA),)):
            box(VT, a, b, PIANO if i == 0 else ZOC, 6.0, d - 0.03, d)
    scultura._COLL["add"] = vero


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    scultura.figure()
    scultura.santi()
    sculture()
    corpo(sol)
    for i in (0, 3):
        arcone(lato(i), i, sol)
    zoccoli(sol)
    interno(sol)
    gradinata(sol)
    san_marco(sol)
    sol(True)
    vetri_solidi()
    sol(False)
    ob = kit.build(ID)
    ob["lod1_min"], ob["lod1_fermi"] = 0.60, ",".join(m for m in kit.COLORS if m.startswith("lsd_") and m not in (RI, FO, SF, SL, FE, AC, FD, FR, CL, ME, SP, BI, TC))
    if not bozza:
        dentro = lambda c: abs(c.x) < A - R - T + 0.04 and abs(c.y) < B - R - T + 0.04 and PIANO - 0.02 < c.z < 9.85
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, tieni=dentro))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    conci = lambda n, k, v, f, m: ("conci", 256, n, k, v, f, m)
    img = scultura.pietre_texture("lecce_sed_", 1592, {
        MU: conci(10, 4, 0.030, 0.94, 0.06), ME: rumore(0.05, 0.001), CO: rumore(0.09, 0.003), SC: rumore(0.18, 0.006), ZO: conci(6, 3, 0.030, 0.93, 0.07), CL: rumore(0.05, 0.001), FU: rumore(0.05, 0.001),
        RI: rumore(0.09, 0.002), FO: rumore(0.10, 0.003), OM: rumore(0.10, 0.004), TE: rumore(0.09, 0.004), GR: ("conci", 128, 3, 2, 0.06, 0.86, 0.10),
        IN: conci(10, 4, 0.025, 0.95, 0.06), PV: ("conci", 128, 3, 3, 0.05, 0.86, 0.06), CA: rumore(0.10, 0.004),
        SM: conci(9, 4, 0.035, 0.92, 0.05), SP: rumore(0.12, 0.006), SF: rumore(0.18, 0.02), SR: rumore(0.30, 0.10), SL: rumore(0.09, 0.004),
        PO: rumore(0.12, 0.004), PP: rumore(0.12, 0.004), VE: rumore(0.10, 0.0), LG: rumore(0.12, 0.006), TC: rumore(0.10, 0.004), FD: rumore(0.22, 0.02), BI: rumore(0.04, 0.0)})
    img[AF] = affresco()
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def affresco():
    """volta dipinta e scolorita: fondo crema, riquadri grigio-azzurri e ocra, figure a macchie sfumate (nessun affresco copiato)."""
    import numpy as np
    n = 256
    rng = np.random.default_rng(1592)
    y, x = np.mgrid[0:n, 0:n] / n
    t = np.ones((n, n, 3)) * np.array((0.80, 0.73, 0.60))
    for i in range(3):
        for j in range(2):
            cx, cy = (i + 0.5) / 3, (j + 0.5) / 2
            m = np.clip((1 - np.maximum(np.abs(x - cx) / 0.135, np.abs(y - cy) / 0.205)) * 14, 0, 1)[..., None]
            t = t * (1 - m) + np.array(((0.60, 0.61, 0.58), (0.74, 0.65, 0.50))[(i + j) % 2]) * m
            for k in range(7):                                                # panni e volti: macchie allungate, appena più scure o rosate
                a, b = cx + rng.normal(0, 0.050), cy + rng.normal(0, 0.075)
                ra, rb = rng.uniform(0.016, 0.034), rng.uniform(0.028, 0.065)
                c = np.array(((0.62, 0.48, 0.40), (0.70, 0.58, 0.40), (0.52, 0.53, 0.46), (0.76, 0.64, 0.53))[k % 4])
                w = np.exp(-(((x - a) / ra) ** 2 + ((y - b) / rb) ** 2))[..., None] * 0.75
                t = t * (1 - w) + c * w
    m = np.kron(rng.uniform(-1, 1, (32, 32)), np.ones((8, 8)))
    for _ in range(4):
        m = (m + np.roll(m, 3, 0) + np.roll(m, -3, 0) + np.roll(m, 3, 1) + np.roll(m, -3, 1)) / 5
    t = np.clip(t * (1 + 0.40 * m + rng.uniform(-0.03, 0.03, (n, n)))[..., None], 0, 1)
    if AF in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[AF])
    im = bpy.data.images.new(AF, n, n)
    im.pixels[:] = np.concatenate([t, np.ones((n, n, 1))], 2).astype(np.float32).ravel()
    im.filepath_raw = os.path.join(kit.HERE, "textures", "lecce_sed_affresco.png")
    im.file_format = "PNG"
    im.save()
    return im


if __name__ == "__main__":
    main()
