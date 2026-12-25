"""
Santa Maria della Croce a Casarano, detta Casaranello (metà del V secolo): facciata a capanna di tufo col rosoncino e l'arco di scarico, navatelle
con le due sante sugli spigoli, fianco nord intonacato, transetto e coro di pietrame, campaniletto a vela, casetta attaccata a sud.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/casarano_casaranello.blend --python Modelli/casarano_casaranello.py [-- bozza]
    blender -b Modelli/casarano_casaranello.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto risolte insieme più le ortofoto (Tools/sorgenti/casarano_casaranello/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Unità: metri; x dall'asse del portale (a destra di chi guarda = sud), d sporgenza verso chi guarda (0 = muro di facciata), z dalla soglia.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import gobba, solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import ball, box, lathe, tube, wedge  # noqa: E402
from nardo_teatro import lontana, rett  # noqa: E402
from scultura import anello, corsa, lastra, nastro, posa, solido, su_faccia  # noqa: E402

ID = "casarano_casaranello"
P_ = "cacr_"
TU, TC, TS, CC, RS, IN, IA, PG, CG, PN, CO, TT, ST, LE, IB, VE, FE, BZ = (P_ + n for n in (
    "tufo", "tufo_chiaro", "tufo_scuro", "liscia", "rosone", "intonaco", "annesso", "pietrame", "blocchi", "portalino", "copertine", "lastrico", "sante", "portone", "infissi", "vetro", "ferro", "campana"))
kit.COLORS.update({
    TU: (0.735, 0.625, 0.475), TC: (0.795, 0.70, 0.555), TS: (0.645, 0.54, 0.405), CC: (0.805, 0.72, 0.58), RS: (0.735, 0.63, 0.47), IN: (0.84, 0.74, 0.595), IA: (0.70, 0.59, 0.435), PG: (0.655, 0.60, 0.515),
    CG: (0.69, 0.615, 0.505), PN: (0.60, 0.525, 0.435), CO: (0.43, 0.395, 0.345), TT: (0.70, 0.655, 0.57), ST: (0.66, 0.605, 0.51), LE: (0.235, 0.155, 0.12), IB: (0.17, 0.11, 0.09), VE: (0.15, 0.185, 0.23),
    FE: (0.115, 0.11, 0.115), BZ: (0.30, 0.25, 0.17)})
kit.TILE.update({TU: 3.0, TC: 2.8, TS: 1.6, CC: 2.0, RS: 1.5, IN: 4.0, IA: 3.0, PG: 2.6, CG: 3.4, PN: 1.6, CO: 2.0, TT: 3.0, ST: 1.5, LE: 1.0, IB: 1.0, VE: 1.0, FE: 1.0, BZ: 1.0})
A, B_ = (-6.10, -8.0), (6.10, -8.0)                        # il punto del luogo sta 8 m dietro la facciata, sull'asse del portale

FONDO = -0.60
SX, NV, DX = -6.70, 3.10, 6.08                             # spigolo nord, mezza navata centrale, spigolo sud
FN = -15.72                                                # fondo delle navate
TN, TF = -5.59, -19.10                                     # testata nord e fondo del transetto
CN, CS, CF = -2.64, 2.50, -22.95                           # coro: fianchi e fondo
VN, VS = 5.40, 5.98                                        # campaniletto a vela: facce nord e sud
AX, AD = 9.85, -1.10                                       # spigolo della casetta attaccata


# ---- attrezzi --------------------------------------------------------------------------------------------------------------
def ribassato(a, b, z0, zs, zc, n=8):
    """contorno di una finestra con l'arco ribassato: zs imposta, zc colmo."""
    c, w, f = (a + b) / 2, (b - a) / 2, zc - zs
    r = (w * w + f * f) / (2 * f)
    t = math.asin(min(1.0, w / r))
    return [(a, z0), (b, z0)] + [(c + r * math.sin(t - 2 * t * k / n), zc - r + r * math.cos(t - 2 * t * k / n)) for k in range(n + 1)]


def tondo(xc, zc, r, n=32, da=0.0):
    return [(xc + r * math.cos(da + 2 * math.pi * k / n), zc + r * math.sin(da + 2 * math.pi * k / n)) for k in range(n)]


def ghiera(mat, xc, zc, r, largo, da, a, n, d, seme, gioco=0.03, dietro=0.03):
    """cunei di un arco, ognuno lungo e sporgente a modo suo, col giunto in mezzo."""
    rnd, g = random.Random(seme), 0.10
    for i in range(n):
        t0, t1 = da + (a - da) * (i + g) / n, da + (a - da) * (i + 1 - g) / n
        q, e = r + largo + rnd.uniform(-gioco, gioco), d + rnd.uniform(0.008, 0.024)
        prisma(mat, [(xc + k * math.cos(t), zc + k * math.sin(t)) for k, t in ((r, t0), (q, t0), (q, t1), (r, t1))], d - dietro, e)


def conci_sparsi(mat, x0, x1, z0, z1, quanti, seme, d=0.0, corso=0.283, alto=0.008, lungo=(0.45, 0.95), vuoti=()):
    """pietre rifatte o consumate qua e là, sui corsi del muro; vuoti = [(x0, x1, z0, z1)] dove non vanno."""
    rnd, messe = random.Random(seme), []
    for _ in range(quanti * 12):
        if len(messe) >= quanti:
            break
        k = rnd.randrange(max(1, int((z1 - z0) / corso)))
        w = rnd.uniform(*lungo)
        a, b = rnd.uniform(x0, x1 - w), z0 + k * corso
        r = (a, a + w, b, b + corso)
        if any(r[0] < v[1] + 0.03 and r[1] > v[0] - 0.03 and r[2] < v[3] - 0.01 and r[3] > v[2] + 0.01 for v in list(vuoti) + messe):
            continue
        messe.append(r)
        box(mat, r[0], r[1], r[2] + 0.012, r[3] - 0.012, d - 0.02, d + alto * rnd.uniform(0.6, 1.4))


def cantonale(mat, w, z0, z1, seme, s, d=0.0, corso=0.36):
    """conci grossi allo spigolo di una faccia (x = s * w), uno lungo e uno corto."""
    rnd, n = random.Random(seme), max(1, round((z1 - z0) / corso))
    for i in range(n):
        ln = (0.62 if (i + seme) % 2 else 0.34) + rnd.uniform(-0.05, 0.05)
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        box(mat, *sorted((s * w, s * (w - ln))), a + 0.008, b - 0.008, d - 0.03, d + 0.014)


def salva(nome, t, prefisso="casarano_ca_"):
    """scrive la texture del materiale in Modelli/textures."""
    n = t.shape[0]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", prefisso + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def nuvole(rng, n, celle):
    """macchie sfumate che si ripetono senza giunte, fra -1 e 1 circa."""
    t = np.kron(rng.uniform(-1, 1, (celle, celle)), np.ones((n // celle, n // celle)))
    k = max(1, n // celle // 3)
    for _ in range(4):
        t = (t + np.roll(t, k, 0) + np.roll(t, -k, 0) + np.roll(t, k, 1) + np.roll(t, -k, 1)) / 5
    return t


def tufo(nome, corsi, lungo, var, buchi, giunto, seme, n=256, prefisso="casarano_ca_"):
    """muro di conci veri: corsi di altezza diversa, conci lunghi a caso, pietra bucherellata dal tempo. lungo = in quadretti, buchi = quanti."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n]
    tagli = np.round(np.arange(corsi + 1) * n / corsi + np.r_[0, rng.uniform(-0.16, 0.16, corsi - 1), 0] * n / corsi).astype(int)
    t, caldo = np.ones((n, n)), np.zeros((n, n))
    for z0, z1 in zip(tagli, tagli[1:]):
        k = max(2, round(n / lungo + rng.uniform(-0.6, 0.6)))
        xs = np.sort((np.arange(k) + rng.uniform(-0.30, 0.30, k) + rng.random()) * n / k % n).astype(int)
        for a, b in zip(xs, np.r_[xs[1:], xs[0] + n]):
            q = np.arange(a, b) % n
            t[z0:z1, q] = 1 + rng.normal(0, var)
            caldo[z0:z1, q] = rng.normal(0, 0.012)
            t[z0:z1, a % n] *= giunto
        t[z0, :] *= giunto
    t = t * (1 + nuvole(rng, n, 8) * 0.055 + nuvole(rng, n, 32) * 0.09 + rng.uniform(-0.05, 0.05, (n, n)))
    ruvido = nuvole(rng, n, 8) > 0.02                      # le parti consumate hanno i buchi, le altre sono lisce
    for _ in range(buchi):
        a, b, w = rng.integers(n), rng.integers(n), rng.integers(1, 5)
        if ruvido[b, a]:
            t[b, np.arange(a, a + w) % n] *= rng.uniform(0.66, 0.86)
            t[(b + 1) % n, np.arange(a, a + w) % n] *= 1.05
    c = np.array(kit.COLORS[nome]) * t[..., None]
    c[..., 0] += caldo
    c[..., 2] -= caldo
    return salva(nome, c, prefisso)


def pietrame(nome, celle, seme, n=256, prefisso="casarano_ca_"):
    """pietre basse e larghe messe quasi in fila, con la malta fra l'una e l'altra."""
    rng = np.random.default_rng(seme)
    righe = int(celle * 2.7)
    p = np.array([((i + 0.5 * (j % 2) + rng.uniform(-0.40, 0.40)) * n / celle, (j + 0.5 + rng.uniform(-0.30, 0.30)) * n / righe) for j in range(righe) for i in range(celle)])
    y, x = np.mgrid[0:n, 0:n]
    x = x + nuvole(rng, n, 32) * 6
    d1, d2, chi = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int)
    for i, (a, b) in enumerate(p):
        dx, dy = np.abs(x - a) % n, np.abs(y - b) % n
        d = np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy) * 2.6)
        meno = d < d1
        d2 = np.where(meno, d1, np.minimum(d2, d))
        chi, d1 = np.where(meno, i, chi), np.where(meno, d, d1)
    tono, caldo = rng.normal(1.0, 0.065, len(p))[chi], (rng.random(len(p)) < 0.08)[chi] * 0.045
    t = np.array(kit.COLORS[nome]) * (tono * (1 + nuvole(rng, n, 8) * 0.10) + rng.uniform(-0.06, 0.06, (n, n)))[..., None]
    t[..., 0] += caldo
    t[..., 2] -= caldo * 0.8
    giunto = d2 - d1
    t[giunto < 3.0] = t[giunto < 3.0] * 0.5 + np.array(kit.COLORS[nome]) * 0.50
    t[giunto < 1.6] *= 0.84
    return salva(nome, t, prefisso)


# ---- facciata -----------------------------------------------------------------------------------------------------------------
FIN_SX, FIN_DX = (-4.52, -3.67, 3.16, 4.02, 4.24), (3.77, 4.56, 3.21, 4.00, 4.21)
PORTA, ZP, ZL, RL = 0.78, 2.38, 2.57, 0.83                 # mezza luce e alto della porta, imposta e raggio della lunetta
ZR, LR = 5.50, 0.475                                       # centro e mezzo lato del rosoncino
G2, G1 = (5.15, 1.53, 0.32), (4.86, 2.35, 0.28)            # arco di scarico: centro, raggio e largo delle due ghiere


def facciata(S):
    lun = [(RL * math.cos(math.pi * k / 14), ZL + RL * math.sin(math.pi * k / 14)) for k in range(15)]
    bordo = [(SX + 0.01, FONDO), (DX, FONDO), (DX, 5.27), (NV, 5.28), (NV, 7.10), (0.0, 8.24), (-NV, 7.10), (-NV, 5.27), (SX + 0.01, 5.06)]
    solido(TU, bordo, [(ribassato(*FIN_SX), None), (ribassato(*FIN_DX), None), (rett(-PORTA, PORTA, 0.02, ZP), None), (lun, None), (rett(-LR, LR, ZR - LR, ZR + LR), None)], -0.42, 0.0)
    # fascia di conci rifatti in mezzo, dentro l'arco di scarico
    rnd, passo = random.Random(450), 0.28
    for i in range(23):
        z0, z1 = 0.0 + i * passo, 0.0 + (i + 1) * passo
        w = 1.36 + rnd.uniform(-0.16, 0.10) + (0.10 if i % 2 else 0.0)
        zc, r, _ = G2
        if z1 > zc:
            w = min(w, math.sqrt(max(0.0, (r - 0.02) ** 2 - (z1 - zc) ** 2)))
        dentro, e = 0.0, 0.008 + rnd.uniform(0, 0.004)      # i pezzi si fermano al vano: archivolto e stipiti ci passano sopra
        if z0 < ZL + RL:
            dentro = 0.90 if z0 <= ZL else math.sqrt(RL ** 2 - (z0 - ZL) ** 2) + 0.03
        if z1 > ZR - LR and z0 < ZR + LR:
            dentro = LR + 0.003
            for c0, c1 in ((z0, ZR - LR - 0.003), (ZR + LR + 0.003, z1)):
                if c1 - c0 > 0.02:
                    box(TC, -dentro, dentro, c0, c1, -0.02, e)
        for s in (-1, 1):
            if w - dentro > 0.06:
                box(TC, *sorted((s * dentro, s * w)), z0, z1, -0.02, e)
    da_lontano = [(1.36, 3.70), (1.36, 6.05), (1.12, 6.20), (0.60, 6.56), (0.0, 6.68), (-0.60, 6.56), (-1.12, 6.20), (-1.36, 6.05), (-1.36, 3.70)]
    lontana(TC, da_lontano, 0.0, 0.010, False)
    for (zc, r, l), gr in ((G2, 27), (G1, 41)):
        t = [math.radians(gr + (180 - 2 * gr) * k / 7) for k in range(8)]
        for a, b in zip(t, t[1:]):
            lontana(CC, [(q * math.cos(u), zc + q * math.sin(u)) for q, u in ((r, a), (r + l, a), (r + l, b), (r, b))], 0.0, 0.016, False)
    lontana(RS, rett(-LR, LR, ZR - LR, ZR + LR), 0.0, 0.012, False)
    vuoti = [(-1.55, 1.55, 0, 6.3), (-2.2, 2.2, 5.7, 7.6), (-4.65, -3.55, 3.0, 4.4), (3.65, 4.7, 3.0, 4.4), (-1.85, -1.5, 3.7, 4.1), (1.8, 2.2, 2.4, 2.7)]
    conci_sparsi(TS, -6.6, 6.0, 0.32, 5.0, 15, 7, vuoti=vuoti)
    conci_sparsi(TS, -3.0, 3.0, 5.12, 7.0, 8, 11, vuoti=vuoti)
    conci_sparsi(TS, -1.9, 1.9, 7.56, 7.85, 2, 3, vuoti=[(-0.5, 0.4, 7.4, 8.0)])
    conci_sparsi(TU, -6.6, 6.0, 0.32, 5.0, 34, 21, alto=0.014, vuoti=vuoti)
    for x, z in ((-1.70, 3.88), (2.02, 2.55)):              # buchi delle impalcature
        box(VE, x - 0.05, x + 0.05, z - 0.04, z + 0.05, -0.02, 0.004)
    # arco di scarico a due ghiere, coi filari sottili in mezzo
    zc, r, l = G2
    ghiera(CC, 0.0, zc, r, l, math.radians(27), math.radians(153), 34, 0.0, 5)
    zc1, r1, l1 = G1
    ghiera(CC, 0.0, zc1, r1, l1, math.radians(41), math.radians(139), 26, 0.0, 6)
    for z0, r0, a in ((5.13, 1.915, 58), (4.98, 2.13, 60), (4.90, 2.255, 62)):
        t = [math.radians(a + (180 - 2 * a) * k / 8) for k in range(9)]
        nastro(TC, [(r0 * math.cos(q), z0 + r0 * math.sin(q)) for q in t], 0.05, -0.02, 0.012)
    portale(lun)
    rosoncino()
    for f in (FIN_SX, FIN_DX):
        finestra(*f)
    cornice()
    for s, x0, x1, z0, z1 in ((-1, SX - 0.03, -NV, 5.06, 5.27), (1, NV, DX + 0.03, 5.28, 5.27)):     # copertina delle navatelle
        v = [kit.P(x, z + h, d) for x, z in ((x0, z0), (x1, z1)) for h, d in ((0, 0.055), (0.07, 0.04), (0.09, -0.46), (0, -0.46))]
        kit.add(CO, v, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)])
    for x, z, nome, giro in ((-6.42, 5.14, "palma", -0.25), (5.80, 5.35, "orante", 0.55)):
        santa(S[nome], x, z, giro)


def portale(lun):
    box(CC, -PORTA - 0.30, PORTA + 0.30, -0.35, 0.03, -0.40, 0.10)
    for s in (-1, 1):                                      # stipiti a conci lisci
        for k, (z0, z1) in enumerate(((0.03, 0.62), (0.62, 1.16), (1.16, 1.80), (1.80, ZL))):
            box(CC, *sorted((s * (PORTA - 0.001), s * (1.10 + 0.07 * (k % 2)))), z0 + 0.004, z1 - 0.004, -0.34, 0.016)
    box(CC, -PORTA + 0.002, PORTA - 0.002, ZP, ZL, -0.34, 0.012)
    n = 9                                                  # archivolto: nove conci lisci
    for k in range(n):
        t = [math.pi * (k + 0.012 + 0.976 * j / 2) / n for j in range(3)]
        prisma(CC, [(RL * math.cos(q), ZL + RL * math.sin(q)) for q in t] + [(1.18 * math.cos(q), ZL + 1.18 * math.sin(q)) for q in t[::-1]], -0.20, 0.018)
    prisma(TC, lun, -0.30, -0.13)
    lontana(CC, [(1.18, 0), (1.18, ZL)] + [(1.18 * math.cos(math.pi * k / 6), ZL + 1.18 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-1.18, ZL), (-1.18, 0), (-RL, 0), (-RL, ZL)] + [(RL * math.cos(math.pi * k / 6), ZL + RL * math.sin(math.pi * k / 6)) for k in range(5, 0, -1)] + [(RL, ZL), (RL, 0)], 0.0, 0.016, False)
    # portone a due battenti di doghe
    box(LE, -PORTA - 0.02, PORTA + 0.02, 0.0, ZP + 0.02, -0.40, -0.265)
    rnd, m = random.Random(9), 12
    for k in range(m):
        a, b = -PORTA + 2 * PORTA * k / m, -PORTA + 2 * PORTA * (k + 1) / m
        box(LE, a + 0.006, b - 0.006, 0.035, ZP - 0.012, -0.27, -0.235 + rnd.uniform(-0.004, 0.004) + (0.012 if k in (m // 2 - 1, m // 2) else 0))
    box(FE, 0.05, 0.09, 1.02, 1.16, -0.24, -0.205)


def rosoncino():
    """traforo a otto petali con l'anello in mezzo, ghiera di foglie, angoli intagliati."""
    c, L = (0.0, ZR), LR
    solido(RS, rett(-L + 0.004, L - 0.004, ZR - L + 0.004, ZR + L - 0.004), [(tondo(*c, 0.375), None)], -0.20, -0.045)
    n = 32
    anello(RS, tondo(*c, 0.375, n), tondo(*c, 0.462, n), [(0, -0.18), (0, -0.030), (0.35, 0.004), (0.8, 0.010), (1, -0.05)])
    for k in range(26):                                    # foglioline della ghiera
        t = 2 * math.pi * (k + 0.5) / 26
        u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        p = [(0.385, -0.022), (0.385, 0.022), (0.425, 0.040), (0.470, 0.0), (0.425, -0.040)]
        q = [(a * u[0] + b * v[0], ZR + a * u[1] + b * v[1]) for a, b in p]
        m = (0.424 * u[0], ZR + 0.424 * u[1])
        w = [kit.P(x, z, 0.004) for x, z in q] + [kit.P(*m, 0.036)]
        kit.add(RS, w, [[i, (i + 1) % 5, 5] for i in range(5)])
    for sx in (-1, 1):                                     # foglie negli angoli
        for sz in (-1, 1):
            for a, b, r in ((0.415, 0.415, 0.050), (0.360, 0.430, 0.036), (0.430, 0.360, 0.036)):
                kit.add(RS, [kit.P(sx * a + i * r, ZR + sz * b + j * r, -0.047) for i, j in ((-1, 0), (0, -1), (1, 0), (0, 1))] + [kit.P(sx * a, ZR + sz * b, -0.010)], [[i, (i + 1) % 4, 4] for i in range(4)])
    fori = [(tondo(*c, 0.062, 10), None)]
    for k in range(8):                                     # petali: stretti verso l'anello, tondi in fuori
        t = math.pi / 8 + math.pi * k / 4
        u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        p = [(0.125, -0.020), (0.25, -0.074), (0.305, -0.084), (0.338, -0.055), (0.350, 0.0), (0.338, 0.055), (0.305, 0.084), (0.25, 0.074), (0.125, 0.020)]
        fori.append(([(a * u[0] + b * v[0], ZR + a * u[1] + b * v[1]) for a, b in p], None))
    solido(RS, tondo(*c, 0.385, 32), fori, -0.17, -0.105)
    anello(RS, tondo(*c, 0.062, 12), tondo(*c, 0.112, 12), [(0, -0.12), (0, -0.085), (0.5, -0.070), (1, -0.085), (1, -0.12)])
    for k in range(8):                                     # costolina di ogni raggio
        t = math.pi * k / 4
        nastro(RS, [(q * math.cos(t), ZR + q * math.sin(t)) for q in (0.105, 0.37)], 0.026, -0.11, -0.080)
    prisma(VE, tondo(*c, 0.40, 16), -0.30, -0.21)
    for k in range(8):                                     # da lontano: gli otto petali scuri e basta
        t = math.pi / 8 + math.pi * k / 4
        lontana(VE, [(math.cos(t + q) * a, ZR + math.sin(t + q) * a) for a, q in ((0.12, -0.12), (0.30, -0.28), (0.35, 0.0), (0.30, 0.28), (0.12, 0.12))], 0.0, 0.020, False)


def finestra(a, b, z0, zs, zc):
    g = 0.0
    for s0, s1 in ((-0.30, -0.24),):
        vetro = ribassato(a - 0.01, b + 0.01, z0 - 0.01, zs, zc + 0.01)
        prisma(VE, vetro, s0 - 0.05, s0)
        anello(IB, ribassato(a + 0.055, b - 0.055, z0 + 0.055, zs - 0.02, zc - 0.055), ribassato(a, b, z0, zs, zc), [(0, s0 - 0.02), (0, s1), (1, s1), (1, s0 - 0.02)])
        m = (a + b) / 2
        box(IB, m - 0.045, m + 0.045, z0 + 0.03, zc - 0.03, s0 - 0.02, s1 + 0.012)
    lastra(CC, [(a, -0.30), (b, -0.30), (b, 0.0), (a, 0.0)][::-1], z0 - 0.015, z0 + 0.012 + g)


def cornice():
    """cornice della capanna in due filari, e la croce sul colmo."""
    pend = (8.50 - 7.34) / 3.38
    z = lambda x: 8.50 - pend * abs(x)
    for w, a, b, d0, d1 in ((3.38, 0.0, 0.16, -0.55, 0.23), (3.24, 0.155, 0.30, -0.50, 0.12)):
        prisma(CO, [(-w, z(w) - b), (0, z(0) - b), (w, z(w) - b), (w, z(w) - a), (0, z(0) - a), (-w, z(w) - a)], d0, d1)
    for s in (-1, 1):                                      # giunti fra le lastre della cornice
        for k in range(1, 6):
            x = s * 3.38 * k / 6
            box(TS, x - 0.006, x + 0.006, z(x) - 0.15, z(x) - 0.02, 0.20, 0.233)
    prisma(CO, [(-0.24, 8.42), (0.24, 8.42), (0.20, 8.54), (0.11, 8.63), (0.075, 8.74), (0.075, 8.84), (-0.075, 8.84), (-0.075, 8.74), (-0.11, 8.63), (-0.20, 8.54)], -0.12, 0.10)
    croce(0.0, 8.82, 0.0, 0.47)


def croce(x, z, d, h):
    k = h / 0.46
    box(CO, x - 0.028 * k, x + 0.028 * k, z, z + h, d - 0.028, d + 0.028)
    box(CO, x - 0.165 * k, x + 0.165 * k, z + 0.25 * k, z + 0.315 * k, d - 0.026, d + 0.026)


def santa(figura, x, z, giro):
    """statuetta sul suo piedistallo a gradini, girata di sbieco."""
    h = 0.36 if x < 0 else 0.25
    for w, z0, z1 in ((0.25, -0.05, 0.08), (0.20, 0.08, h - 0.07), (0.235, h - 0.07, h)):
        box(ST, x - w, x + w, z + z0, z + z1, -0.21 - w, -0.21 + w)
    z += h - 0.22
    prima = kit.frame[:]
    cx, cy, ux, uy, nx, ny = prima
    c, s = math.cos(giro), math.sin(giro)
    kit.frame[:] = [cx + ux * x + nx * -0.21, cy + uy * x + ny * -0.21, ux * c + nx * s, uy * c + ny * s, nx * c - ux * s, ny * c - uy * s]
    posa(ST, figura, 0.0, z + 0.215, 0.0, 0.455 if x < 0 else 0.42)
    gobba(ST, [(-0.11, z + 0.22), (0.11, z + 0.22), (0.13, z + 0.70), (0.05, z + 0.98), (-0.05, z + 0.98), (-0.13, z + 0.70)], -0.09, 0.10, 0.6)
    kit.frame[:] = prima


# ---- navate --------------------------------------------------------------------------------------------------------------------
def fianco_nord():
    w, base = su_faccia((SX, FN), (SX, 0.0))
    X_ = lambda d: d - FN / 2                              # dalla sporgenza di facciata alla x di questa faccia
    z0, z1, fin = 3.13, 4.48, [(X_(a), X_(b)) for a, b in ((-5.80, -5.06), (-8.16, -7.43), (-10.55, -9.81))]
    pa, pb, pz0, pz1 = X_(-13.87), X_(-13.04), 0.20, 2.23
    solido(IN, rett(-w, w - 0.02, FONDO, 4.90), [(rett(a, b, z0, z1), None) for a, b in fin] + [(rett(pa - 0.03, pb + 0.03, pz0 - 0.03, pz1 + 0.03), None)], -0.60, 0.0)
    box(IN, w - 0.42, w - 0.02, 4.86, 5.07, -0.4, 0.0)
    box(CO, -w - 0.05, w - 0.40, 4.89, 4.965, -0.60, 0.05)
    for a, b in fin:                                       # strombo: il vano si stringe verso il vetro
        fuori = [(a, z0), (b, z0), (b, z1), (a, z1)]
        m = (a + b) / 2
        dentro = [(m - 0.21, 3.17), (m + 0.21, 3.17), (m + 0.21, 4.05), (m - 0.21, 4.05)]
        v = [kit.P(x, z, 0.0) for x, z in fuori] + [kit.P(x, z, -0.45) for x, z in dentro]
        kit.add(IN, v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
        box(VE, m - 0.22, m + 0.22, 3.16, 4.06, -0.52, -0.475)
        anello(IB, rett(m - 0.16, m + 0.16, 3.22, 4.00), rett(m - 0.212, m + 0.212, 3.168, 4.052), [(0, -0.48), (0, -0.440), (1, -0.440), (1, -0.48)])
    # portalino: mostra con le orecchie, fregio e cappello
    m = (pa + pb) / 2
    box(LE, pa - 0.02, pb + 0.02, pz0, pz1 + 0.02, -0.36, -0.25)
    for k in range(6):
        x = pa + (pb - pa) * k / 6
        box(LE, x + 0.006, x + (pb - pa) / 6 - 0.006, pz0 + 0.02, pz1 - 0.01, -0.26, -0.225)
    box(PN, pa - 0.42, pb + 0.42, -0.45, 0.06, -0.3, 0.32)
    box(PN, pa - 0.33, pb + 0.33, 0.05, pz0, -0.32, 0.20)
    for s, q in ((-1, pa), (1, pb)):
        x = lambda *t: sorted(q + s * k for k in t)
        box(PN, *x(0.0, 0.10), pz0, pz1 + 0.10, -0.30, 0.035)
        box(PN, *x(0.10, 0.27), pz0 - 0.02, 2.47, -0.05, 0.070)
        box(PN, *x(0.10, 0.34), 1.98, 2.47, -0.05, 0.085)
    box(PN, pa - 0.10, pb + 0.10, pz1, pz1 + 0.10, -0.30, 0.037)
    box(PN, pa - 0.12, pb + 0.12, pz1 + 0.10, 2.47, -0.05, 0.068)
    corsa(PN, [(pa - 0.30, -0.02), (pa - 0.30, 0.07), (pb + 0.30, 0.07), (pb + 0.30, -0.02)], [(0.0, 2.44), (0.045, 2.46), (0.045, 2.52), (0.0, 2.54)], -0.1)
    box(PN, pa - 0.24, pb + 0.24, 2.52, 2.82, -0.05, 0.055)
    corsa(PN, [(pa - 0.26, -0.02), (pa - 0.26, 0.05), (pb + 0.26, 0.05), (pb + 0.26, -0.02)], [(0.0, 2.79), (0.03, 2.80), (0.06, 2.85), (0.15, 2.88), (0.19, 2.93), (0.21, 2.94), (0.21, 3.00), (0.0, 3.05)], -0.1)
    kit.frame[:] = base


def navate():
    fianco_nord()
    # navatella sud: muro verso il cortile, coperto in gran parte dalla casetta
    box(TU, DX - 0.55, DX, FONDO, 4.95, FN, -0.41)
    box(CO, DX - 0.55, DX + 0.05, 4.94, 5.01, FN - 0.05, -0.41)
    for a, b, z in ((SX + 0.55, -NV, 4.70), (NV, DX - 0.55, 4.74)):         # lastrici delle navatelle, in pendenza verso fuori
        z0, z1 = (z, z + 0.22) if a < 0 else (z + 0.22, z)
        v = [kit.P(x, h, d) for d in (FN + 0.3, -0.35) for x, h in ((a, 4.3), (b, 4.3), (b, z1), (a, z0))]
        kit.add(TT, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
    box(IN, SX + 0.002, -NV, FONDO, 4.90, FN, FN + 0.5)
    box(PG, NV, DX, FONDO, 4.94, FN, FN + 0.5)
    box(CO, SX - 0.04, TN, 4.89, 4.963, FN - 0.05, FN + 0.52)
    # navata centrale: muri alti intonacati con la copertina, tetto a due spioventi dietro il timpano
    for s in (-1, 1):
        box(IN, *sorted((s * NV, s * (NV - 0.5))), 4.3, 7.38, FN, -0.41)
        box(CO, *sorted((s * (NV + 0.05), s * (NV - 0.5))), 7.375, 7.445, FN - 0.05, -0.50)
    prisma(TT, [(-2.62, 6.9), (2.62, 6.9), (2.62, 7.24), (0.0, 8.06), (-2.62, 7.24)], FN + 0.3, -0.40)
    prisma(IN, [(-NV, 4.3), (NV, 4.3), (NV, 7.37), (2.62, 7.37), (0.0, 8.16), (-2.62, 7.37), (-NV, 7.37)], FN, FN + 0.32)


# ---- transetto, crociera, coro ----------------------------------------------------------------------------------------------------
ZB = 3.30                                                  # sotto: blocchi grandi squadrati; sopra: pietrame


def grata(xc, r, z0, zs, d):
    """finestra ad arco con la grata di ferro a riquadri."""
    n = 10
    arco = [(xc + r * math.cos(t), zs + r * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]
    prisma(VE, [(xc - r - 0.01, z0 - 0.01), (xc + r + 0.01, z0 - 0.01)] + arco, d - 0.10, d - 0.05)
    for k in range(1, 4):
        x = xc - r + 2 * r * k / 4
        box(IB, x - 0.018, x + 0.018, z0, zs + math.sqrt(max(0.0, r * r - (x - xc) ** 2)), d - 0.02, d + 0.02)
    for k in range(1, 8):
        z = z0 + (zs + r - z0) * k / 8
        w = r if z < zs else math.sqrt(max(0.0, r * r - (z - zs) ** 2))
        box(IB, xc - w, xc + w, z - 0.018, z + 0.018, d - 0.018, d + 0.018)
    nastro(IB, [(xc + r - 0.02, z0), *[(xc + (r - 0.02) * math.cos(t), zs + (r - 0.02) * math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))], (xc - r + 0.02, z0)], 0.045, d - 0.02, d + 0.025)


def muro_pietra(p, q, zt, fori=(), seme=1, spigoli=(1, 1), corona=0.0, grosso=0.55):
    """parete p -> q (vista da fuori): blocchi grandi in basso, pietrame sopra, cantonali agli spigoli. fori = [(xc, r, z0, zs)] finestre ad arco."""
    w, base = su_faccia(p, q)
    sotto, sopra = [(-w, FONDO), (w, FONDO), (w, ZB)], [(-w, ZB)]              # la finestra è un'intaccatura nel bordo comune dei due pezzi
    for xc, r, z0, zs in fori:
        sotto += [(xc + r, ZB), (xc + r, z0), (xc - r, z0), (xc - r, ZB)]
        sopra += [(xc - r, ZB)] + [(xc - r * math.cos(t), zs + r * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))] + [(xc + r, ZB)]
    solido(CG, sotto + [(-w, ZB)], [], -grosso, 0.0)
    solido(PG, sopra + [(w, ZB), (w, zt), (-w, zt)], [], -grosso, 0.0)
    for xc, r, z0, zs in fori:
        ghiera(CG, xc, zs, r, 0.40, math.radians(-2), math.radians(182), 19, 0.0, seme + 3, 0.05)
        for s in (-1, 1):
            for k in range(3):
                a, b = z0 + (zs - z0) * k / 3, z0 + (zs - z0) * (k + 1) / 3
                box(CG, *sorted((xc + s * r, xc + s * (r + (0.42 if k % 2 else 0.30)))), a + 0.008, b - 0.008, -0.03, 0.016)
        box(CG, xc - r - 0.22, xc + r + 0.22, z0 - 0.24, z0, -0.40, 0.02)
        grata(xc, r, z0, zs, -0.30)
    alto = zt - corona
    if corona:                                             # filari squadrati in cima
        rnd, n = random.Random(seme), max(1, round(corona / 0.32))
        for i in range(n):
            a, b, x = alto + corona * i / n, alto + corona * (i + 1) / n, -w
            while x < w - 0.05:
                y = min(w, x + rnd.uniform(0.42, 0.70))
                y = w if w - y < 0.25 else y
                box(CG, x + 0.006, y - 0.006, a + 0.006, b - 0.006, -0.03, 0.010 + rnd.uniform(0, 0.008))
                x = y
    for s, si in ((-1, spigoli[0]), (1, spigoli[1])):
        if si:
            cantonale(CG, w, ZB, alto, seme + s, s)
    rnd = random.Random(seme * 7)                          # qualche pietra che sporge dal pietrame
    for _ in range(int(2 * w * (alto - ZB) * 1.1)):
        x, z, a, b = rnd.uniform(-w + 0.75, w - 0.75) if w > 0.9 else 0.0, rnd.uniform(ZB + 0.1, alto - 0.2), rnd.uniform(0.07, 0.17), rnd.uniform(0.035, 0.075)
        if any(abs(x - xc) < r + 0.62 and z < zs + r + 0.6 for xc, r, _, zs in fori):
            continue
        g = [(x + a * math.cos(t) * rnd.uniform(0.8, 1.1), z + b * math.sin(t)) for t in (math.pi * k / 3 + 0.3 for k in range(6))]
        kit.add(PG, [kit.P(*k, -0.005) for k in g] + [kit.P(x + (k[0] - x) * 0.6, z + (k[1] - z) * 0.6, 0.026) for k in g], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [list(range(6, 12))])
    kit.frame[:] = base


def transetto():
    zt, g = 6.93, 0.55
    muro_pietra((TN, TF), (TN, -15.20), zt, [(0.12, 0.395, 2.15, 3.42)], 3, (1, 1))
    muro_pietra((CN, TF), (TN, TF), zt, (), 5, (0, 1))
    box(CO, TN - 0.07, TN + g, zt, zt + 0.075, TF - 0.07, -15.13)
    box(CO, TN, CN, zt, zt + 0.075, TF - 0.07, TF + g)
    box(PG, TN + g, CN, FONDO, 6.0, TF + 0.3, -15.2)                        # muro basso a ponente, con la copertina
    box(PG, TN + g - 0.02, -NV, 5.9, 6.13, -15.55, -15.2)
    box(CO, TN + g - 0.02, -NV, 6.12, 6.19, -15.58, -15.14)
    box(TT, TN + 0.4, CN, 5.8, 6.02, TF + 0.3, -15.3)
    # porta murata nella parete a levante: architrave, archetto e tamponatura
    w, base = su_faccia((CN, TF), (TN, TF))
    x = lambda a: -(a - (TN + CN) / 2)
    m = x(-3.80)
    box(IA, m - 0.52, m + 0.52, FONDO, 1.62, -0.03, -0.0 + 0.006)
    box(CG, m - 0.75, m + 0.75, 1.62, 1.90, -0.03, 0.018)
    ghiera(CG, m, 1.92, 0.26, 0.42, math.radians(4), math.radians(176), 13, 0.0, 17, 0.06)
    prisma(PG, [(m + 0.25 * math.cos(math.pi * k / 8), 1.92 + 0.25 * math.sin(math.pi * k / 8)) for k in range(9)], -0.03, 0.006)
    corsa(CG, [(-w + 0.02, 0.0), (w - 0.45, 0.0)], [(0.0, 2.58), (0.045, 2.61), (0.045, 2.68), (0.0, 2.73)], -0.03)
    kit.frame[:] = base
    # crociera: dado intonacato col frontoncino sulle quattro facce, che nasconde la cupoletta dei mosaici
    a, c = 2.30, (FN + TF) / 2
    h = FN - TF
    box(IN, -a, a, 5.0, 7.33, TF, FN)
    prof = [(0.0, 7.72), (0.22, 7.665), (0.42, 7.58), (0.62, 7.46), (0.78, 7.38), (0.95, 7.33)]
    giro = [(c - u, z) for u, z in prof[::-1]] + [(c + u, z) for u, z in prof[1:]]
    wedge(TT, -a, a, [(c - 0.95, 7.25)] + giro + [(c + 0.95, 7.25)])
    for s in (-1, 1):
        w, base = su_faccia((s * a, TF if s < 0 else FN), (s * a, FN if s < 0 else TF))
        prisma(IN, [(-0.95, 7.2), (0.95, 7.2)] + [(u, z) for u, z in prof[::-1]] + [(-u, z) for u, z in prof[1:]], -0.1, 0.004)
        nastro(CO, [(-w, 7.36), (-0.95, 7.36)] + [(-u, z + 0.03) for u, z in prof[-2::-1]] + [(u, z + 0.03) for u, z in prof[1:-1]] + [(0.95, 7.36), (w, 7.36)], 0.06, -0.30, 0.05)
        kit.frame[:] = base
    box(TT, -a, a, 7.30, 7.36, TF + 0.02, FN - 0.02)


def coro():
    zt, g = 6.93, 0.5
    muro_pietra((CN, CF), (CN, TF), zt, (), 8, (1, 0), 0.98)
    muro_pietra((CS, CF), (CN, CF), zt, [(0.0, 0.40, 2.25, 3.55)], 9, (1, 1), 0.98)
    muro_pietra((CS, TF), (CS, CF), zt, (), 10, (0, 1), 0.98)
    for x0, x1, d0, d1 in ((CN - 0.07, CN + g, CF - 0.07, TF), (CS - g, CS + 0.07, CF - 0.07, TF), (CN, CS, CF - 0.07, CF + g)):
        box(CO, x0, x1, zt, zt + 0.075, d0, d1)
    prisma(TT, [(CN + 0.4, 6.3), (CS - 0.4, 6.3), (CS - 0.4, 6.62), ((CN + CS) / 2, 6.86), (CN + 0.4, 6.62)], CF + 0.3, TF + 0.1)


def braccio_sud():
    """braccio sud del transetto col campaniletto a vela. Dalle foto si vede solo la cima: sotto è ricostruito."""
    zt = 6.60
    box(PG, CS, VS, FONDO, zt, TF, FN + 0.4)
    box(CO, CS, VS + 0.05, zt, zt + 0.07, TF - 0.05, FN + 0.45)
    m = -17.62                                             # asse della vela
    w, base = su_faccia((VN, TF), (VN, FN))
    c, sp = m - (TF + FN) / 2, VS - VN
    r, zi, zb = 0.42, 8.75, 7.55
    arco = [(c + r * math.cos(t), zi + r * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))]
    prof = [(c - 1.17, 6.5), (c + 1.17, 6.5), (c + 1.17, 10.40), (c + 0.78, 10.40), (c + 0.44, 10.68), (c + 0.16, 10.90), (c, 10.97), (c - 0.16, 10.90), (c - 0.44, 10.68), (c - 0.78, 10.40), (c - 1.17, 10.40)]
    solido(TC, prof, [([(c - r, zb), (c + r, zb)] + arco, None)], -sp, 0.0)
    for d in (0.0, -sp):                                   # paraste, davanzale e mostra dell'arco sulle due facce
        d0, d1 = (d - 0.03, d + 0.045) if d == 0 else (d - 0.045, d + 0.03)
        for s in (-1, 1):
            box(CC, *sorted((c + s * 1.17, c + s * 0.80)), 6.7, 10.02, d0, d1)
        box(CC, c - 1.22, c + 1.22, 7.38, 7.55, d0 - 0.02, d1 + 0.02)
        n = 10
        for k in range(n):
            t = [math.pi * (k + e) / n for e in (0.03, 0.97)]
            prisma(CC, [(c + q * math.cos(a), zi + q * math.sin(a)) for q, a in ((r, t[0]), (r + 0.2, t[0]), (r + 0.2, t[1]), (r, t[1]))], d0, d1 - 0.015)
    kit.frame[:] = base
    # cornice che gira attorno, spezzata dal frontoncino
    a, b = m - 1.17, m + 1.17
    pl = [((VN + VS) / 2, b), (VN, b), (VN, a), (VS, a), (VS, b), ((VN + VS) / 2, b)]
    corsa(CO, pl[::-1], [(0.0, 10.18), (0.05, 10.20), (0.09, 10.27), (0.17, 10.32), (0.19, 10.36), (0.19, 10.42), (0.0, 10.46)], -0.1)
    w, base = su_faccia((VN, TF), (VN, FN))
    giro = [(-1.02, 10.44), (-0.78, 10.46), (-0.44, 10.73), (-0.16, 10.95), (0.0, 11.01), (0.16, 10.95), (0.44, 10.73), (0.78, 10.46), (1.02, 10.44)]
    nastro(CO, [(c + x, z) for x, z in giro], 0.09, -sp - 0.09, 0.09)
    box(CO, c - 0.19, c + 0.19, 10.98, 11.09, -sp / 2 - 0.17, -sp / 2 + 0.17)
    box(CO, c - 0.12, c + 0.12, 11.09, 11.20, -sp / 2 - 0.12, -sp / 2 + 0.12)
    croce(c, 11.19, -sp / 2, 0.45)
    prima = kit.frame[:]
    tube(FE, (c - r - 0.02, 8.80, -sp / 2), (c + r + 0.02, 8.80, -sp / 2), 0.025, seg=6)
    lathe(BZ, c, -sp / 2, 8.12, [(0.0, 0.25), (0.03, 0.255), (0.09, 0.20), (0.24, 0.155), (0.42, 0.13), (0.52, 0.10), (0.58, 0.035)], seg=12)
    box(FE, c - 0.02, c + 0.02, 8.66, 8.80, -sp / 2 - 0.02, -sp / 2 + 0.02)
    kit.frame[:] = prima
    kit.frame[:] = base


# ---- casetta attaccata a sud ----------------------------------------------------------------------------------------------------
def casetta():
    p, q, zt, zc = (DX, -0.05), (AX, AD), 4.60, 2.70
    lastra(TU, [p, q, (AX, FN + 0.1), (DX, FN + 0.1)][::-1], FONDO, zc)
    lastra(IA, [p, q, (AX, FN + 0.1), (DX, FN + 0.1)][::-1], zc - 0.01, zt)
    w, base = su_faccia(p, q)
    x = lambda a: (a - (DX + AX) / 2) * 2 * w / (AX - DX)
    corsa(CO, [(-w, 0.0), (w, 0.0)], [(0.0, zt - 0.02), (0.05, zt), (0.05, zt + 0.06), (0.0, zt + 0.08)], -0.5)
    a, b, z0, z1 = x(7.54), x(8.04), 2.90, 3.60
    box(VE, a, b, z0, z1, -0.02, 0.006)
    anello(CC, rett(a, b, z0, z1), rett(a - 0.045, b + 0.045, z0 - 0.045, z1 + 0.045), [(0, 0.0), (0, 0.03), (1, 0.03), (1, 0.0)])
    box(IB, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, z0, z1, -0.01, 0.018)
    prisma(PN, [(x(6.70), zc - 0.05), (x(6.98), zc - 0.05), (x(6.92), 3.5), (x(6.86), 4.42), (x(6.74), 4.46), (x(6.70), 3.6)], -0.02, 0.006)     # muffa sotto la gronda
    tube(CC, (x(6.75), 4.40, 0.06), (w + 0.07, 4.22, 0.06), 0.05, seg=6)    # tubo della grondaia
    tube(CC, (w + 0.07, 4.22, 0.06), (w + 0.07, 0.1, 0.06), 0.05, seg=6)
    box(IA, w - 0.27, w, zt, zt + 0.30, -0.27, 0.0)
    box(CO, w - 0.30, w + 0.03, zt + 0.30, zt + 0.36, -0.30, 0.03)
    kit.frame[:] = base
    box(CO, AX - 0.35, AX + 0.05, zt, zt + 0.07, FN + 0.05, AD - 0.25)
    box(TT, DX, AX - 0.2, zt - 0.12, zt + 0.02, FN + 0.3, AD - 0.3)
    box(CO, DX, AX + 0.05, zt, zt + 0.07, FN + 0.05, FN + 0.4)


# ---- collisioni ------------------------------------------------------------------------------------------------------------------
def masse():
    def f():
        box(TU, SX, DX, FONDO, 5.1, FN, 0.0)
        box(TU, -NV, NV, 5.1, 7.4, FN, 0.0)
        prisma(TT, [(-3.3, 7.4), (3.3, 7.4), (0.0, 8.5)], FN, 0.1)
        box(PG, TN, VS, FONDO, 6.95, TF, -15.2)
        box(PG, CN, CS, FONDO, 6.95, CF, TF)
        box(TC, VN, VS, 6.9, 10.6, -18.79, -16.45)
        lastra(TU, [(DX, -0.05), (AX, AD), (AX, FN + 0.1), (DX, FN + 0.1)][::-1], FONDO, 4.65)
    solo_urto(f)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    S = scultura.santi()
    facciata(S)
    navate()
    transetto()
    coro()
    braccio_sud()
    casetta()
    masse()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.60
    ob["lod1_fermi"] = ",".join((TU, IN, IA, CO, TT, PG))
    ob["lod1_via"] = ",".join((ST, FE, RS, BZ))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    rumore = lambda v, r=0.006: ("rumore", 128, v, r)
    img = scultura.pietre_texture("casarano_ca_", 450, {
        TS: rumore(0.13, 0.05), CC: rumore(0.06, 0.004), RS: rumore(0.08, 0.02), IN: rumore(0.028, 0.0), IA: rumore(0.12, 0.015),
        PN: rumore(0.10, 0.02), CO: rumore(0.14, 0.03), TT: ("conci", 128, 6, 5, 0.06, 0.88, 0.07), ST: rumore(0.10, 0.02), LE: rumore(0.14, 0.0), IB: rumore(0.08, 0.0),
        VE: rumore(0.08, 0.0), FE: rumore(0.06, 0.0), BZ: rumore(0.10, 0.0)})
    img[TU] = tufo(TU, 12, 50, 0.055, 2600, 0.86, 41)
    img[TC] = tufo(TC, 11, 40, 0.035, 500, 0.90, 42)
    img[CG] = tufo(CG, 9, 60, 0.065, 1500, 0.82, 43)
    img[PG] = pietrame(PG, 10, 450)
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
