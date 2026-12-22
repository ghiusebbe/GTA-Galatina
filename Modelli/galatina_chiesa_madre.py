"""
Chiesa Madre dei Santi Pietro e Paolo, Galatina. Facciata barocca (iscrizioni: 1633 l'ordine basso, 1770 quello alto).
Rifatta a dicembre 2026 col metodo di San Domenico (.claude/skills/salento-modelli-3d/monumenti-da-foto.md).

    blender -b Modelli/galatina_chiesa_madre.blend --python Modelli/galatina_chiesa_madre.py
    blender -b Modelli/galatina_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta

Misure: cinque foto incrociate con Tools/fotocamera_foto.py (Tools/sorgenti/galatina_chiesa_madre/misure.json, scarto medio
1,5-3,5 pixel); la scala viene dalla larghezza della facciata su OpenStreetMap, 29,1 m, uguale sull'ortofoto. Fonti e stime:
LEGGIMI.md nella stessa cartella. Unità: metri; x dall'asse della facciata, z dalla soglia delle porte, d sporgenza dal muro.
La soglia sta TERRA metri sopra la piazza: il sagrato ha cinque gradini.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import ball, box, disc, half_disc, lathe, prism, slab, tube, wedge  # noqa: E402
from scultura import arco, arco_muro, posa  # noqa: E402

ID = "galatina_chiesa_madre"
TERRA = 0.95
MEZZA = 14.55                                              # mezza larghezza della facciata
M, ME, CO, OM, FR, FI, ST = "gcm_muro", "gcm_membri", "gcm_cornice", "gcm_ombra", "gcm_fregio", "gcm_figure", "gcm_statua"
ZO, RU, SC, DE, GR, PO, BU, FE = "gcm_zoccolo", "gcm_ruvido", "gcm_scanalato", "gcm_dentelli", "gcm_grata", "gcm_porta", "gcm_buio", "gcm_ferro"
CA, TE, GI, CR = "gcm_calce", "gcm_tetto", "gcm_gradino", "gcm_corroso"
kit.COLORS.update({
    M: (0.87, 0.79, 0.67), ME: (0.82, 0.74, 0.61), CO: (0.60, 0.53, 0.43), OM: (0.42, 0.34, 0.26), FR: (0.88, 0.79, 0.65),
    FI: (0.80, 0.73, 0.61), ST: (0.84, 0.78, 0.67), ZO: (0.76, 0.67, 0.53), RU: (0.72, 0.62, 0.51), CR: (0.80, 0.72, 0.56), SC: (0.80, 0.73, 0.61),
    DE: (0.72, 0.62, 0.48), GR: (0.74, 0.67, 0.55), PO: (0.27, 0.20, 0.15), BU: (0.09, 0.08, 0.08), FE: (0.25, 0.25, 0.26),
    CA: (0.84, 0.79, 0.68), TE: (0.72, 0.65, 0.54), GI: (0.72, 0.69, 0.62),
})
kit.TILE.update({M: 3.6, ME: 2.4, CO: 3.0, FR: 1.1, FI: 1.5, ST: 1.5, ZO: 2.6, RU: 1.6, SC: 1.1, DE: 1.2, GR: 0.74, PO: 1.5, CR: 1.2, OM: 2.0, BU: 1.0, FE: 1.0, CA: 4.0, TE: 4.0, GI: 2.0})
A, B = (-12.9, -1.3), (16.1, 1.2)                          # lato della facciata nella pianta OSM (coordinate del .blend)


def X(s, a, b):
    """tratto da a a b a destra (s = 1) o il suo specchio a sinistra (s = -1)."""
    return (s * a, s * b) if s > 0 else (-b, -a)


def nastro(mat, punti, largo, d0, d1):
    """striscia che segue una linea spezzata (x, z), larga `largo` (numero o elenco): volute, riccioli, bordi curvi."""
    n = len(punti)
    w = largo if isinstance(largo, (list, tuple)) else [largo] * n
    v = []
    for i, (x, z) in enumerate(punti):
        (xa, za), (xb, zb) = punti[max(0, i - 1)], punti[min(n - 1, i + 1)]
        ln = math.hypot(xb - xa, zb - za)
        nx, nz = -(zb - za) / ln * w[i] / 2, (xb - xa) / ln * w[i] / 2
        v += [kit.P(x + nx, z + nz, d0), kit.P(x + nx, z + nz, d1), kit.P(x - nx, z - nz, d1), kit.P(x - nx, z - nz, d0)]
    f = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)]
    kit.add(mat, v, f + [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]])


def chiocciola(mat, x, z, r, d0, d1, s=1, giri=1.6, spesso=0.24):
    """ricciolo a spirale in un pezzo solo, che si assottiglia verso il centro; s = verso."""
    n = int(giri * 16)
    raggi = [r * (1 - 0.86 * i / n) for i in range(n + 1)]
    nastro(mat, [(x + s * q * math.cos(2 * math.pi * giri * i / n), z - q * math.sin(2 * math.pi * giri * i / n)) for i, q in enumerate(raggi)],
           [spesso * r * (1.1 - 0.7 * i / n) for i in range(n + 1)], d0, d1)


def curva(punti, n=5):
    """linea morbida (Catmull-Rom) per i punti dati."""
    out, q = [], [punti[0]] + list(punti) + [punti[-1]]
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return out + [punti[-1]]


def chiavi(x, z, d, k=1.0):
    """le chiavi di San Pietro incrociate, in rilievo sul fregio."""
    for s in (-1, 1):
        tube(FI, (x - s * 0.34 * k, z - 0.17 * k, d + 0.03), (x + s * 0.34 * k, z + 0.17 * k, d + 0.03), 0.045 * k, seg=6)
        disc(FI, x - s * 0.40 * k, z - 0.20 * k, 0.10 * k, d, d + 0.07, seg=8)
        box(FI, x + s * 0.30 * k - 0.05 * k, x + s * 0.30 * k + 0.05 * k, z + 0.10 * k, z + 0.27 * k, d, d + 0.07)


def nicchia(x, z0, zi, r, muro, x0, x1, zb, zt, fondo=-0.55):
    """nicchia con la conchiglia, aperta in un pezzo di muro (x0, x1, zb, zt); z0 = piano, zi = imposta dell'arco."""
    box(muro, x0, x - r, zb, zi, fondo, 0.0)
    box(muro, x + r, x1, zb, zi, fondo, 0.0)
    if z0 > zb:
        box(muro, x - r, x + r, zb, z0, fondo, 0.0)
    arco_muro(muro, x, zi, r, x0, x1, zt, fondo, 0.0, 10)
    n = 10                                                 # fondo curvo e spicchi della conchiglia
    pianta = [(x + r * math.cos(math.pi * i / n), fondo * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (xa, da), (xb, db) in zip(pianta, pianta[1:]):
        kit.add(ME, [kit.P(xa, z0, da), kit.P(xb, z0, db), kit.P(xb, zi, db), kit.P(xa, zi, da)], [[0, 1, 2, 3]])
    for i in range(n):
        t = math.pi * (i + 0.5) / n
        tube(FI, (x, zi + 0.02, fondo + 0.10), (x + 0.93 * r * math.cos(t), zi + 0.93 * r * math.sin(t), -0.05), 0.015, 0.155 * r, seg=5)
    half_disc(ME, x, zi, r, fondo - 0.04, fondo + 0.005, seg=10)


def fascia(mat, tratti, z0, z1, sporto, dietro=0.4, gira=1.0):
    """fascia orizzontale che segue le risalite: tratti = [(x0, x1, d)]; nei tratti più in fuori gira anche di fianco."""
    base = min(t[2] for t in tratti)
    for x0, x1, d in tratti:
        e = sporto * gira if d > base + 0.01 else 0.0
        box(mat, x0 - e, x1 + e, z0, z1, d - dietro, d + sporto)


# ---- ordine basso --------------------------------------------------------------------------------------------------------
LESENE = ((4.93, 6.60, 0.30), (11.36, 12.92, 0.33))        # le due lesene giganti di ogni metà: da, a, sporgenza
ANGOLO = (12.92, 14.55, 0.12)                              # quella rientrata che gira l'angolo


def ordine_basso(D, S, sol):
    asse, w = 8.98, 0.74                                   # campata laterale: asse e mezza luce della finestra
    sol(True)
    for s in (-1, 1):
        # muro della campata laterale coi suoi vuoti: porta, nicchia, finestra
        a, b = X(s, 6.60, 11.36)
        c = s * asse
        for q0, q1 in ((a, c - 0.83), (c + 0.83, b)):
            box(M, q0, q1, 0.0, 4.60, -1.2, 0.0)
        box(M, c - 0.83, c + 0.83, 3.57, 4.60, -1.2, 0.0)
        nicchia(c, 5.22, 7.02, 0.50, M, a, b, 4.60, 7.90)
        for q0, q1 in ((a, c - w), (c + w, b)):
            box(M, q0, q1, 7.90, 13.53, -1.2, 0.0)
        box(M, c - w, c + w, 7.90, 8.48, -1.2, 0.0)
        box(M, c - w, c + w, 11.44, 13.53, -1.2, 0.0)
        for x0, x1, d in LESENE:
            box(M, *X(s, x0, x1), 0.0, 13.53, -1.2, d)
        x0, x1, d = ANGOLO
        box(M, *X(s, x0, x1), 0.0, 13.53, -1.75, d)
        # nicchie dei santi accanto al portale: muro centrale a strisce
        nicchia(s * 3.92, 6.16, 8.02, 0.50, M, *X(s, 2.90, 4.93), 5.60, 8.90)
        box(M, *X(s, 1.23, 4.93), 0.0, 5.60, -1.2, 0.0)
        box(M, *X(s, 1.23, 2.90), 5.60, 8.05, -1.2, 0.0)
        box(M, *X(s, 1.23, 4.93), 8.90, 13.53, -1.2, 0.0)
        box(M, *X(s, 1.23, 2.90), 8.05, 8.90, -1.2, 0.0)
    box(M, -1.23, 1.23, 5.22, 8.05, -1.2, 0.0)
    nicchia(0.0, 8.13, 9.66, 0.52, M, -1.23, 1.23, 8.05, 10.60)
    box(M, -1.23, 1.23, 10.60, 13.53, -1.2, 0.0)
    box(CA, -MEZZA + 0.1, MEZZA - 0.1, 0.0, 15.4, -1.75, -1.2)          # dietro ai vuoti
    sol(False)

    # zoccolo che gira attorno a tutto, con la sua cimasa
    for s in (-1, 1):
        for x0, x1, d in [(2.75, 4.93, 0.0), (6.60, 7.55, 0.0), (10.42, 11.36, 0.0)] + list(LESENE) + [ANGOLO]:
            e = 0.10 if d > 0.2 else 0.0
            f = 0.10 if x1 > 14 else e
            box(ZO, *X(s, x0 - e, x1 + f), 0.0, 0.94, -0.2, d + 0.10)
            box(ME, *X(s, x0 - e * 0.6, x1 + f * 0.6), 0.94, 1.08, -0.2, d + 0.12)
            box(ME, *X(s, x0 - e * 0.3, x1 + f * 0.3), 1.08, 1.22, -0.2, d + 0.05)
        for x0, x1, d in LESENE:                           # conci corrosi in basso
            box(RU, *X(s, x0 + 0.02, x1 - 0.02), 1.22, 2.90, d - 0.05, d + 0.012)
        for x0, x1 in ((2.75, 4.93), (6.60, 7.55), (10.42, 11.36)):
            box(RU, *X(s, x0, x1), 1.22, 1.75, -0.05, 0.012)
        # capitelli giganti
        for x0, x1, d in LESENE + (ANGOLO,):
            k = (x1 - x0) / 1.64
            box(ME, *X(s, x0 - 0.05, x1 + 0.05), 11.86, 12.00, -0.1, d + 0.09)
            posa(FI, S["capitello_lesena"], s * (x0 + x1) / 2, 11.98, d - 0.02, k * 0.98, s, 1.04)
        fronte = kit.frame[:]
        cx, cy, ux, uy, nx, ny = fronte                    # il capitello d'angolo gira sul fianco
        kit.frame[:] = [cx + s * MEZZA * ux - 0.80 * nx, cy + s * MEZZA * uy - 0.80 * ny, -s * nx, -s * ny, s * ux, s * uy]
        box(ME, -0.95, 0.92, 11.86, 12.00, -0.1, 0.07)
        posa(FI, S["capitello_lesena"], 0.05, 11.98, -0.02, 0.92, 1, 1.04)
        kit.frame[:] = fronte

    # trabeazione: architrave a due fasce, fregio, ovoli e cornice che risaltano sopra le lesene
    tr = [(-MEZZA, MEZZA, 0.0)]
    for s in (-1, 1):
        tr += [(*X(s, *q[:2]), q[2] - 0.02) for q in LESENE]
        tr.append((*X(s, ANGOLO[0], ANGOLO[1]), ANGOLO[2]))
    sol(True)
    fascia(ME, tr, 13.53, 13.70, 0.05, 1.75)
    fascia(ME, tr, 13.70, 13.90, 0.11, 1.75)
    fascia(FR, tr, 13.90, 14.72, 0.04, 1.75)
    sol(False)
    fascia(DE, tr, 14.72, 14.88, 0.16)
    fascia(DE, tr, 14.93, 15.07, 0.30)
    fascia(ME, tr, 14.88, 14.93, 0.22)
    fascia(OM, tr, 15.07, 15.12, 0.40)
    sol(True)
    fascia(ME, tr, 15.12, 15.24, 0.50, 1.75)
    fascia(CO, tr, 15.24, 15.40, 0.60, 1.75)
    sol(False)
    for s in (-1, 1):
        for x0, x1, d in LESENE + (ANGOLO,):
            box(M, *X(s, x0 + 0.05, x1 - 0.05), 13.98, 14.66, d - 0.1, d + 0.035)      # dado liscio con le chiavi
            chiavi(s * (x0 + x1) / 2, 14.32, d + 0.035)
    for x0, x1, testo in ((-11.05, -6.95, "PRINCIPI APOSTOLORVM"), (-4.6, 4.6, "ORDO SACER ET CIVES GALATINAE VRBIS REAEDIFICAVERE"), (6.95, 11.05, "AÑO DÑI MDCXXXIII")):
        box(ME, x0 - 0.02, x1 + 0.02, 14.0, 14.64, 0.0, 0.055)
        kit.inscription(testo, x0 + 0.15, x1 - 0.15, 14.32, 0.34, 0.06, res=3)

    for s in (-1, 1):
        campata(D, S, s, s * asse, w)
    portale(D, S, sol)


def campata(D, S, s, c, w):
    """porta laterale, santo e finestra di una campata; c = asse."""
    # finestra: grata di pietra incassata, cornice scolpita, colonnine, davanzale coi peducci, cimasa
    box(GR, c - w, c + w, 8.48, 11.44, -0.34, -0.28)
    for q in (-1, 1):
        box(FR, *sorted((c + q * w, c + q * (w + 0.24))), 8.40, 11.55, -0.28, 0.09)
        box(ME, *sorted((c + q * (w + 0.24), c + q * (w + 0.38))), 8.40, 11.55, 0.0, 0.05)
        cc = c + q * 1.32
        lathe(FI, cc, 0.12, 8.40, [(0.0, 0.17), (0.10, 0.17), (0.14, 0.12), (0.75, 0.15), (0.80, 0.19), (0.92, 0.19), (0.97, 0.13), (1.60, 0.14), (1.66, 0.19),
                                  (1.78, 0.19), (1.84, 0.12), (2.45, 0.12), (2.50, 0.18), (2.62, 0.18), (2.70, 0.12), (3.00, 0.14), (3.18, 0.21), (3.30, 0.20)], seg=9)
        posa(FI, D["capitello"], cc, 11.62, 0.12, 0.62)
        for z in (9.26, 10.12, 10.96):
            ball(FI, cc, z, 0.27, 0.085, seg=8)
        posa(FI, D["stemma"], c + q * 1.22, 7.84, 0.10, 0.52)                         # peduccio del davanzale
        box(ME, *sorted((c + q * 1.02, c + q * 1.42)), 7.96, 8.10, 0.0, 0.34)
    box(FR, c - w - 0.24, c + w + 0.24, 11.44, 11.72, -0.28, 0.09)
    posa(FI, S["testina"], c, 11.66, 0.08, 0.72)
    box(FR, c - 1.46, c + 1.46, 11.90, 12.28, 0.0, 0.16)
    posa(FI, D["cherubino"], c, 12.10, 0.14, 0.55)
    box(ME, c - 1.50, c + 1.50, 11.82, 11.92, 0.0, 0.22)
    box(DE, c - 1.56, c + 1.56, 12.28, 12.38, 0.0, 0.28)
    box(ME, c - 1.70, c + 1.70, 12.38, 12.50, 0.0, 0.40)
    box(CO, c - 1.82, c + 1.82, 12.50, 12.66, 0.0, 0.50)
    box(CO, c - 1.55, c + 1.55, 12.66, 12.74, 0.0, 0.30)
    box(ME, c - 1.56, c + 1.56, 8.10, 8.24, 0.0, 0.40)
    box(CO, c - 1.62, c + 1.62, 8.24, 8.40, -0.3, 0.46)
    # santo
    arco(ME, c, 7.02, 0.60, 0.60, 0.10, -0.02, 0.06, n=12)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.50, c + q * 0.60)), 5.22, 7.02, -0.02, 0.05)
    posa(ST, S["palma" if s < 0 else "mano_alzata"], c, 5.24, -0.16, 1.0, s)
    # porta: vano profondo, stipite, colonne con l'anello, trabeazione, timpano spezzato
    porta(c, 0.83, 3.57, -0.55, 3, 4)
    for q in (-1, 1):
        box(ME, *sorted((c + q * 0.83, c + q * 0.97)), 0.0, 3.71, -0.55, 0.09)
        box(FR, *sorted((c + q * 1.00, c + q * 1.62)), 0.0, 4.09, 0.0, 0.12)
        cc = c + q * 1.29
        piedistallo(cc, 0.34, 0.31, 0.38, 0.0, 1.06)
        colonna(D, cc, 0.38, 1.06, 4.09, 0.185, 2.0, testa=False)
        box(ME, cc - 0.29, cc + 0.29, 4.09, 4.30, 0.0, 0.66)
        box(CO, cc - 0.40, cc + 0.40, 4.42, 4.56, 0.0, 0.80)
        box(ME, cc - 0.34, cc + 0.34, 4.30, 4.42, 0.0, 0.72)
        # mezzo timpano a ricciolo, con le foglie
        voluta_timpano(c, q, 4.56, 1.78, 0.80, 0.72, 0.42)
    box(ME, c - 0.97, c + 0.97, 3.57, 3.71, -0.55, 0.09)
    box(FR, c - 1.05, c + 1.05, 3.72, 4.30, 0.0, 0.34)
    box(ME, c - 1.60, c + 1.60, 4.30, 4.42, 0.0, 0.46)
    box(CO, c - 1.66, c + 1.66, 4.42, 4.56, 0.0, 0.54)
    posa(FI, S["stemma_corona"], c, 4.92, 0.26, 0.74)                                  # stemma sotto i piedi del santo
    box(ME, c - 0.55, c + 0.55, 5.10, 5.22, -0.1, 0.24)
    prism(ME, [(c - 0.60, 4.56), (c + 0.60, 4.56), (c + 0.40, 5.10), (c - 0.40, 5.10)], 0.0, 0.20)


def porta(c, w, h, d, colonne, righe):
    """portone di legno a riquadri."""
    box(PO, c - w, c + w, 0.0, h, d - 0.1, d)
    for i in range(colonne * 2):
        x0 = c - w + i * w / colonne
        for j in range(righe * 2):
            z0, z1 = 0.12 + (h - 0.12) * j / (2 * righe), 0.12 + (h - 0.12) * (j + 1) / (2 * righe)
            box(PO, x0 + 0.05, x0 + w / colonne - 0.05, z0 + 0.05, z1 - 0.05, d, d + 0.045)
            box(PO, x0 + 0.10, x0 + w / colonne - 0.10, z0 + 0.10, z1 - 0.10, d + 0.045, d + 0.075)
    box(BU, c - 0.015, c + 0.015, 0.0, h, d, d + 0.05)


def piedistallo(x, d, a, b, z0, z1):
    """dado consumato dal salnitro, con zoccolo e cimasa; a, b = mezza larghezza e mezza profondità."""
    box(ZO, x - a - 0.05, x + a + 0.05, z0, z0 + 0.14, d - b - 0.05, d + b + 0.05)
    box(CR, x - a, x + a, z0 + 0.14, z1 - 0.24, d - b, d + b)
    box(ME, x - a - 0.05, x + a + 0.05, z1 - 0.24, z1 - 0.12, d - b - 0.05, d + b + 0.05)
    box(ME, x - a - 0.09, x + a + 0.09, z1 - 0.12, z1, d - b - 0.09, d + b + 0.09)


def colonna(D, x, d, z0, z1, r, anello, testa=True):
    """colonna: terzo basso rugoso, anello scolpito (con la testina o i frutti), fusto scanalato, capitello."""
    k = 0.92 * r / 0.20
    zc = z1 - 0.44 * k - 0.06
    lathe(ME, x, d, z0, [(0.0, 1.30 * r), (0.07, 1.34 * r), (0.12, 1.12 * r), (0.17, 1.20 * r), (0.22, 1.03 * r)], seg=14)
    lathe(CR, x, d, z0 + 0.22, [(0.0, 1.03 * r), (anello - z0 - 0.22, 1.0 * r)], seg=14)
    lathe(FI, x, d, anello, [(0.0, 1.05 * r), (0.04, 1.28 * r), (0.10, 1.32 * r), (0.24, 1.28 * r), (0.30, 1.05 * r)], seg=14)
    lathe(SC, x, d, anello + 0.30, [(0.0, 0.98 * r), (zc - anello - 0.30, 0.88 * r)], seg=16)
    lathe(ME, x, d, zc - 0.07, [(0.0, 0.88 * r), (0.035, 1.0 * r), (0.07, 0.88 * r)], seg=14)
    posa(FI, D["capitello"], x, zc, d, k)
    box(ME, x - 1.32 * r, x + 1.32 * r, z1 - 0.06, z1, d - 1.32 * r, d + 1.32 * r)
    if testa:
        posa(FI, scultura.santi()["testina"], x, anello + 0.16, d + 0.85 * r, 0.62)
    else:
        for t in range(6):
            q = math.pi * (t + 0.5) / 6
            ball(FI, x + 1.28 * r * math.cos(q), anello + 0.15, d + 1.28 * r * math.sin(q), 0.065, seg=6)


def voluta_timpano(c, q, z, largo, stretto, alto, d):
    """mezzo timpano spezzato: sale curvo dal bordo esterno (largo) verso il centro (stretto) e finisce in un ricciolo."""
    linea = curva([(c + q * largo, z + 0.04), (c + q * (largo * 0.78 + stretto * 0.22), z + 0.20 * alto), (c + q * (largo * 0.45 + stretto * 0.55), z + 0.62 * alto),
                   (c + q * (stretto + 0.14 * alto), z + 0.93 * alto), (c + q * (stretto - 0.12 * alto), z + 0.90 * alto)], 4)
    nastro(CO, linea, [0.11 + 0.10 * alto] * len(linea), 0.0, d + 0.16)
    r = 0.23 * alto
    xr, zr = c + q * (stretto - 0.06 * alto), z + 0.74 * alto
    disc(ME, xr, zr, r, 0.0, d + 0.18, seg=14)
    chiocciola(ME, xr, zr, r, d + 0.18, d + 0.23, s=-q, giri=1.3, spesso=0.3)
    base = [(c + q * largo, z), (c + q * (stretto - 0.02), z)] + [(c + q * stretto, z + 0.6 * alto)] + [p for p in reversed(linea[1:-4])]
    prism(ME, base if q < 0 else base[::-1], 0.0, d)
    for k in range(5):                                     # foglie a ventaglio nel mezzo timpano
        t = 0.18 + 0.16 * k
        xa = c + q * (largo + (stretto - largo) * (t + 0.02))
        tube(FI, (c + q * (stretto + 0.06), z + 0.05 + 0.10 * alto * k / 5, d), (xa, z + alto * (0.10 + 0.72 * t), d + 0.03), 0.02, 0.05 + 0.035 * alto, seg=5)


def portale(D, S, sol):
    porta(0.0, 1.23, 5.22, -0.60, 3, 4)
    sol(True)
    box(PO, -1.23, 1.23, 0.0, 5.22, -0.75, -0.65)
    for s in (-1, 1):
        box(CR, *X(s, 1.40, 2.62), 0.14, 1.12, 0.0, 0.72)
    sol(False)
    for s in (-1, 1):
        box(ME, *X(s, 1.23, 1.40), 0.0, 5.42, -0.60, 0.12)
        box(ME, *X(s, 1.27, 1.33), 0.0, 5.36, 0.12, 0.16)
        # piedistallo comune, due colonne, fondo scolpito e paraste
        box(ZO, *X(s, 1.36, 2.68), 0.0, 0.14, 0.0, 0.78)
        box(ME, *X(s, 1.36, 2.68), 1.12, 1.24, 0.0, 0.77)
        box(ME, *X(s, 1.32, 2.72), 1.24, 1.36, 0.0, 0.82)
        box(ME, *X(s, 1.42, 2.76), 1.36, 5.58, 0.0, 0.10)
        box(FR, *X(s, 1.86, 2.06), 1.42, 5.02, 0.10, 0.15)
        box(SC, *X(s, 2.52, 2.76), 1.36, 5.02, 0.10, 0.20)
        for x in (1.66, 2.27):
            colonna(D, s * x, 0.44, 1.36, 5.58, 0.215, 2.56)
        # trabeazione che risalta sopra le colonne
        box(ME, *X(s, 1.40, 2.56), 5.58, 5.74, 0.0, 0.70)
        box(ME, *X(s, 1.37, 2.60), 5.74, 5.86, 0.0, 0.74)
        box(ME, *X(s, 1.42, 2.54), 5.86, 6.26, 0.0, 0.68)
        box(DE, *X(s, 1.36, 2.62), 6.26, 6.37, 0.0, 0.75)
        box(ME, *X(s, 1.27, 2.80), 6.37, 6.50, 0.0, 0.84)
        box(ME, *X(s, 1.19, 2.92), 6.50, 6.68, 0.0, 0.92)
        box(CO, *X(s, 1.10, 3.04), 6.68, 6.86, 0.0, 1.00)
        voluta_timpano(0.0, s, 6.86, 2.95, 1.34, 1.02, 0.62)
        box(ME, *X(s, 2.10, 2.62), 6.86, 7.30, 0.10, 0.60)                             # dado su cui siede l'angelo
        posa(FI, S["putto_ala"], s * 2.36, 7.30, 0.42, 1.08, -s)
        posa(FI, D["nudo"], s * 0.68, 6.96, 0.52, 0.86, s)                             # putti che reggono lo stemma
        # santi Pietro (a sinistra) e Giuseppe (a destra), con mensola, cornice e testina alata
        c = s * 3.92
        arco(ME, c, 8.02, 0.62, 0.62, 0.12, -0.02, 0.06, n=12)
        for q in (-1, 1):
            box(ME, *sorted((c + q * 0.50, c + q * 0.62)), 6.16, 8.02, -0.02, 0.05)
        box(ME, c - 0.66, c + 0.66, 5.95, 6.06, -0.05, 0.20)
        box(ME, c - 0.72, c + 0.72, 6.06, 6.17, -0.05, 0.26)
        posa(ST, S["pietro" if s < 0 else "giuseppe"], c, 6.17, -0.14, 1.06)
        posa(FI, S["testina"], c, 8.86, 0.02, 0.88, s)
    box(ME, -1.40, 1.40, 5.22, 5.42, -0.60, 0.12)
    box(ME, -1.42, 1.42, 5.42, 5.60, 0.0, 0.20)
    box(FR, -1.42, 1.42, 5.60, 5.80, 0.0, 0.16)
    box(ME, -1.42, 1.42, 5.80, 6.26, 0.0, 0.24)
    box(DE, -1.40, 1.40, 6.26, 6.37, 0.0, 0.32)
    box(ME, -1.30, 1.30, 6.37, 6.66, 0.0, 0.44)
    box(CO, -1.22, 1.22, 6.66, 6.84, 0.0, 0.54)
    prism(ST, kit.arc_pts(0.0, 5.52, 0.36, 0.26, 0, 2 * math.pi, 20)[:-1], 0.1, 0.29)     # cartiglio ovale
    for k in range(20):
        t = 2 * math.pi * k / 20
        ball(FI, 0.37 * math.cos(t), 5.52 + 0.27 * math.sin(t), 0.25, 0.055, seg=6)
    # stemma della città sotto l'Immacolata
    box(ME, -0.60, 0.60, 6.84, 6.98, 0.0, 0.62)
    box(ME, -0.46, 0.46, 6.98, 7.72, 0.0, 0.34)
    posa(FI, S["stemma_corona"], 0.0, 7.34, 0.34, 0.92)
    box(ME, -0.52, 0.52, 7.72, 7.84, -0.45, 0.36)
    for s in (-1, 1):
        nastro(FI, curva([(s * 1.10, 7.06), (s * 0.86, 6.96), (s * 0.55, 7.00), (s * 0.35, 7.16)]), 0.12, 0.30, 0.44)
        box(ME, *X(s, 0.52, 0.64), 8.05, 9.66, -0.02, 0.06)
    arco(ME, 0.0, 9.66, 0.64, 0.64, 0.12, -0.02, 0.07, n=14)
    box(ME, -0.52, 0.52, 7.84, 8.13, -0.45, 0.10)
    posa(ST, S["immacolata"], 0.0, 7.86, 0.10, 1.10)
    posa(FI, S["testina"], 0.0, 10.62, 0.02, 1.06)


# ---- ordine alto ---------------------------------------------------------------------------------------------------------
ALA = [(6.80, 22.30), (6.88, 21.65), (7.06, 20.50), (7.24, 19.90), (7.52, 19.27), (7.98, 18.65), (8.60, 18.12), (9.40, 17.86), (10.20, 17.90), (10.75, 18.18)]
ARCO_ALTO = [(7.42, 26.46), (6.72, 27.10), (5.94, 27.98), (4.73, 28.74), (3.50, 29.10), (2.20, 29.28), (1.10, 29.35)]


def ordine_alto(D, S, sol):
    # attico: fascia continua con le risalite sotto le lesene e sotto le volute
    tr = [(-14.40, 14.40, 0.0)]
    for s in (-1, 1):
        tr += [(*X(s, 4.98, 6.50), 0.20), (*X(s, 10.95, 12.95), 0.12)]
    sol(True)
    fascia(M, [(-14.40, -1.07, 0.0), (1.07, 14.40, 0.0)] + tr[1:], 15.40, 16.72, 0.0, 1.0)
    sol(False)
    for z0, z1, sp, mat in ((15.40, 15.62, 0.10, ME), (15.62, 15.72, 0.05, ME), (16.62, 16.74, 0.10, ME), (16.74, 16.92, 0.20, CO)):
        fascia(mat, [(-14.40, -1.55, 0.0), (1.55, 14.40, 0.0)] + tr[1:], z0, z1, sp, 1.0)
        for s in (-1, 1):
            box(mat, *sorted((s * 14.40, s * (14.40 + sp))), z0, z1, -1.0, sp)
    # muro del secondo ordine coi suoi vuoti: finestrone, tondo, nicchie
    sol(True)
    for s in (-1, 1):
        box(M, *X(s, 1.07, 2.62), 16.92, 18.91, -1.0, 0.0)
        box(M, *X(s, 1.07, 2.62), 18.91, 21.70, -1.0, 0.0)
        nicchia(s * 3.57, 18.03, 19.82, 0.50, M, *X(s, 2.62, 4.60), 16.92, 20.70)
        box(M, *X(s, 1.07, 4.60), 21.70, 23.86, -1.0, 0.0)
        box(M, *X(s, 2.62, 4.60), 20.70, 21.70, -1.0, 0.0)
        box(M, *X(s, 4.60, 6.80), 16.92, 23.86, -1.0, 0.0)
    sol(False)
    arco_muro(M, 0.0, 18.91, 1.07, -1.07, 1.07, 21.62, -1.0, 0.0, 14)
    for g in (0, 1):                                       # il tondo: mezzo arco sopra e mezzo sotto
        pts = kit.arc_pts(0.0, 22.69, 0.68, 0.68, math.pi * g, math.pi * (g + 1), 10)
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            prism(M, [(xa, za), (xb, zb), (xb, 23.86 if not g else 21.62), (xa, 23.86 if not g else 21.62)], -1.0, 0.0)
        for s in (-1, 1):
            box(M, *X(s, 0.68, 1.07), *((22.69, 23.86) if not g else (21.62, 22.69)), -1.0, 0.0)
    sol(True)
    box(CA, -6.75, 6.75, 15.4, 23.7, -1.25, -1.0)
    sol(False)
    arco(ME, 0.0, 22.69, 0.98, 0.98, 0.30, -0.02, 0.10, t1=2 * math.pi, n=24)
    arco(ME, 0.0, 22.69, 0.74, 0.74, 0.08, -0.30, 0.13, t1=2 * math.pi, n=24)
    disc(GR, 0.0, 22.69, 0.70, -0.42, -0.38, seg=20)
    for k in range(8):                                     # traforo a petali
        t = math.pi * k / 4
        arco(GR, 0.40 * math.cos(t), 22.69 + 0.40 * math.sin(t), 0.20, 0.20, 0.05, -0.38, -0.30, t1=2 * math.pi, n=8)
        tube(GR, (0.0, 22.69, -0.33), (0.68 * math.cos(t + math.pi / 8), 22.69 + 0.68 * math.sin(t + math.pi / 8), -0.33), 0.03, seg=4)
    disc(GR, 0.0, 22.69, 0.15, -0.38, -0.28, seg=10)

    # finestrone: grata fino al cornicione, arco scolpito, colonnine sui dadi, trabeazione, vasi
    box(GR, -1.07, 1.07, 15.40, 18.91, -0.42, -0.36)
    half_disc(GR, 0.0, 18.91, 1.07, -0.42, -0.36, seg=16)
    posa(FI, S["stemma_corona"], 0.0, 18.20, -0.36, 1.05)
    arco(FR, 0.0, 18.91, 1.42, 1.44, 0.24, -0.05, 0.14, n=18)
    arco(ME, 0.0, 18.91, 1.20, 1.21, 0.13, -0.36, 0.08, n=18)
    box(FR, -1.55, 1.55, 20.30, 20.62, 0.0, 0.05)
    for s in (-1, 1):
        box(ME, *X(s, 1.07, 1.20), 15.40, 18.91, -0.36, 0.08)
        box(FR, *X(s, 1.20, 1.50), 15.72, 18.91, 0.0, 0.06)
        box(FR, *X(s, 1.30, 1.55), 18.91, 20.30, 0.0, 0.05)
        posa(FI, D["angelo"], s * 1.12, 19.72, 0.14, 0.62, s)
        c = s * 1.87
        box(FR, c - 0.27, c + 0.27, 15.66, 16.60, 0.0, 0.42)
        box(ME, c - 0.31, c + 0.31, 15.40, 15.66, 0.0, 0.47)
        box(ME, c - 0.34, c + 0.34, 16.60, 16.80, 0.0, 0.52)
        box(FR, *X(s, 1.56, 2.34), 16.80, 20.62, 0.0, 0.10)
        lathe(FI, c, 0.28, 16.80, [(0.0, 0.24), (0.08, 0.25), (0.14, 0.18), (0.20, 0.17), (1.05, 0.19), (1.12, 0.25), (1.30, 0.27), (1.42, 0.20), (1.52, 0.165),
                                  (2.4, 0.16), (2.46, 0.20), (2.54, 0.16), (3.22, 0.15)], seg=12)
        for k in range(8):                                 # tralci sulla colonnina
            t = 0.4 + 0.8 * k
            ball(FI, c + 0.17 * math.cos(t), 17.05 + 0.36 * k, 0.28 + 0.17 * abs(math.sin(t)), 0.075, seg=6)
        posa(FI, S["testina"], c, 18.02, 0.46, 0.42)
        posa(FI, D["capitello"], c, 19.98, 0.28, 0.92)
        box(ME, c - 0.32, c + 0.32, 20.38, 20.62, 0.0, 0.54)
        box(FR, c - 0.28, c + 0.28, 20.62, 21.06, 0.0, 0.48)
        box(ME, c - 0.38, c + 0.38, 21.06, 21.30, 0.0, 0.58)
        box(CO, c - 0.52, c + 0.52, 21.30, 21.52, 0.0, 0.70)
        box(CO, c - 0.42, c + 0.42, 21.52, 21.66, 0.0, 0.58)
        lathe(ST, s * 1.63, 0.26, 21.66, [(0.0, 0.20), (0.08, 0.20), (0.14, 0.10), (0.26, 0.14), (0.42, 0.26), (0.60, 0.29), (0.78, 0.24), (0.98, 0.12), (1.10, 0.10),
                                         (1.18, 0.15), (1.26, 0.13), (1.42, 0.14), (1.62, 0.09), (1.80, 0.02)], seg=12)
    box(ME, -1.55, 1.55, 20.62, 20.72, 0.0, 0.18)
    box(FR, -1.55, 1.55, 20.72, 21.12, 0.0, 0.14)
    posa(FI, S["testina"], 0.0, 20.92, 0.14, 0.72)
    box(ME, -1.55, 1.55, 21.12, 21.28, 0.0, 0.28)
    box(CO, -1.45, 1.45, 21.28, 21.46, 0.0, 0.38)
    posa(FI, D["cherubino"], 0.0, 20.26, 0.12, 0.62)

    for s in (-1, 1):                                      # nicchie dell'ordine alto
        c = s * 3.57
        box(ME, c - 0.80, c + 0.80, 17.72, 17.92, 0.0, 0.16)
        for q in (-1, 1):
            box(ME, *sorted((c + q * 0.60, c + q * 0.80)), 17.92, 20.66, 0.0, 0.12)
            box(ME, *sorted((c + q * 0.50, c + q * 0.57)), 18.03, 19.82, 0.0, 0.07)
        arco(ME, c, 19.82, 0.57, 0.57, 0.07, 0.0, 0.07, n=12)
        box(ME, c - 0.80, c + 0.80, 20.50, 20.70, 0.0, 0.12)
        cima = [(c - 1.08, 20.76), (c - 0.72, 20.78), (c - 0.42, 20.90), (c, 21.02), (c + 0.42, 20.90), (c + 0.72, 20.78), (c + 1.08, 20.76)]
        nastro(ME, curva(cima, 3), 0.12, 0.0, 0.24)
        nastro(CO, curva([(x, z + 0.11) for x, z in cima], 3), 0.10, 0.0, 0.32)
        prism(ME, [(c - 0.7, 20.68), (c + 0.7, 20.68), (c + 0.35, 20.90), (c - 0.35, 20.90)], 0.0, 0.14)
        for q, h in ((-0.88, 0.62), (0.0, 0.95), (0.88, 0.62)):                        # vasetti sulla cimasa
            z = 21.08 if q == 0 else 20.90
            lathe(FI, c + q, 0.16, z, [(0.0, 0.10 * h), (0.10 * h, 0.09 * h), (0.24 * h, 0.22 * h), (0.42 * h, 0.27 * h), (0.55 * h, 0.16 * h), (0.68 * h, 0.17 * h), (0.86 * h, 0.05 * h)], seg=8)
            for e in (-1, 1):
                ball(FI, c + q + e * 0.24 * h, z + 0.50 * h, 0.16, 0.10 * h, seg=6)
        prism(FR, [(c - 0.70, 17.72), (c - 0.62, 17.30), (c - 0.25, 17.06), (c + 0.25, 17.06), (c + 0.62, 17.30), (c + 0.70, 17.72)], 0.0, 0.10)
        for q in (-1, 1):
            chiocciola(FI, c + q * 0.40, 17.46, 0.20, 0.10, 0.18, s=q, giri=1.2, spesso=0.35)
        posa(FI, S["testina"], c, 17.42, 0.12, 0.60)
        posa(ST, S["orante" if s < 0 else "soldato"], c, 18.03, -0.16, 1.05, s)
        # lesena scanalata: base, terzo basso rudentato, fusto, capitello
        a, b = 5.02, 6.30
        sol(True)
        box(M, *X(s, a, b), 17.39, 22.33, 0.0, 0.24)
        sol(False)
        box(ME, *X(s, a - 0.12, b + 0.12), 16.92, 17.16, 0.0, 0.40)
        box(ME, *X(s, a - 0.07, b + 0.07), 17.16, 17.30, 0.0, 0.34)
        box(ME, *X(s, a - 0.03, b + 0.03), 17.30, 17.40, 0.0, 0.28)
        w = (b - a - 0.20) / 6
        for k in range(6):                                 # sei scanalature vere fra i listelli
            x = a + 0.10 + w * (k + 0.5)
            box(CO, *X(s, x - w * 0.34, x + w * 0.34), 19.10, 22.05, 0.24, 0.245)
            half_disc(CO, s * x, 22.05, w * 0.34, 0.24, 0.245, seg=6)
            tube(M, (s * x, 17.55, 0.22), (s * x, 19.10, 0.22), w * 0.36, seg=8)
            box(M, *X(s, x + w * 0.34, x + w * 0.66), 17.5, 22.18, 0.24, 0.29)
        box(M, *X(s, a, a + 0.10 + w * 0.16), 17.5, 22.18, 0.24, 0.29)
        box(ME, *X(s, a - 0.04, b + 0.04), 22.24, 22.36, 0.0, 0.31)
        posa(FI, S["capitello_lesena"], s * (a + b) / 2, 22.33, 0.22, 0.76, s, 0.90)

        # ali: muro curvo col bordo, foglie rampanti, voluta grande, ricciolo, conchiglia, pigna
        linea = curva([(s * x, z) for x, z in ALA], 4)
        sol(True)
        for (xa, za), (xb, zb) in zip(linea, linea[1:]):
            q = [(xa, 16.92), (xb, 16.92), (xb, zb), (xa, za)]
            prism(M, q if s > 0 else q[::-1], -0.90, -0.06)
        sol(False)
        nastro(ME, linea, 0.22, -0.96, 0.04)
        nastro(CO, [(x + s * 0.10, z + 0.08) for x, z in linea], 0.07, -0.98, 0.07)
        for x, z, r in ((7.02, 23.35, 0.24), (7.02, 22.72, 0.17), (7.10, 21.55, 0.15), (7.30, 20.50, 0.15), (7.75, 19.36, 0.15)):
            disc(FI, s * x, z, r, -0.55, -0.15, seg=9)
            ball(FI, s * (x + 0.10), z - 0.02, -0.12, r * 0.75, seg=7)
        box(M, *X(s, 6.70, 6.95), 22.20, 23.86, -0.95, -0.10)
        c, z = s * 11.98, 17.97
        corpo = curva([(s * 10.72, 16.92), (s * 10.80, 17.75), (s * 11.10, 18.65), (s * 11.28, 19.30), (s * 12.62, 19.30), (s * 12.98, 18.75), (s * 13.12, 18.0), (s * 13.00, 16.92)], 3)
        sol(True)
        prism(M, corpo if s < 0 else corpo[::-1], -0.92, 0.02)
        sol(False)
        chiocciola(ME, c - s * 0.10, z, 1.02, 0.02, 0.26, s=-s, giri=2.1, spesso=0.27)
        ball(ME, c - s * 0.10, z, 0.10, 0.18, seg=10)
        nastro(ME, curva([(s * 12.95, 17.60), (s * 13.10, 18.30), (s * 12.86, 18.92), (s * 12.40, 19.16), (s * 11.95, 18.98), (s * 12.02, 18.72)]), 0.17, -0.92, 0.20)
        chiocciola(FI, s * 12.55, 18.62, 0.24, 0.02, 0.20, s=s, giri=1.2, spesso=0.4)
        uncino = curva([(s * 12.10, 18.98), (s * 11.62, 18.62), (s * 11.05, 18.42), (s * 10.55, 18.48), (s * 10.16, 18.86), (s * 9.98, 19.46), (s * 10.10, 20.02), (s * 10.42, 20.26), (s * 10.74, 20.06), (s * 10.74, 19.70), (s * 10.50, 19.52)], 4)
        nastro(ME, uncino, [0.22 + 0.30 * math.sin(math.pi * i / (len(uncino) - 1)) for i in range(len(uncino))], -0.80, 0.12)
        nastro(CO, uncino[4:-6], 0.08, 0.12, 0.17)
        ball(ME, s * 10.52, 19.62, -0.30, 0.20, seg=8)
        prism(M, [(s * 10.2, 17.90), (s * 11.1, 17.90), (s * 11.1, 18.45), (s * 10.35, 18.50)][::s], -0.70, -0.05)
        disc(FI, s * 10.02, 18.30, 0.17, -0.55, 0.02, seg=8)
        cc, zc = s * 13.66, 17.55                           # conchiglia d'angolo
        disc(M, cc, zc, 0.60, -0.92, 0.02, seg=18)
        chiocciola(ME, cc, zc, 0.52, 0.02, 0.18, s=-s, giri=1.7, spesso=0.28)
        for k in range(11):
            t = math.pi * (0.10 + 0.95 * k / 10)
            tube(FI, (cc + s * 0.40 * math.cos(math.pi - t), zc + 0.40 * math.sin(t), -0.12), (cc + s * 0.68 * math.cos(math.pi - t), zc + 0.68 * math.sin(t), -0.14), 0.05, 0.10, seg=6)
        prism(ME, [(s * 12.95, 16.92), (s * 14.36, 16.92), (s * 14.30, 17.10), (s * 13.02, 17.10)][::s], -0.92, 0.06)
        box(M, *X(s, 11.32, 12.60), 18.95, 19.26, -0.95, 0.06)
        box(ME, *X(s, 11.16, 12.76), 19.26, 19.36, -1.05, 0.18)
        box(CO, *X(s, 11.10, 12.82), 19.36, 19.46, -1.10, 0.24)
        box(M, *X(s, 11.38, 12.54), 19.46, 19.66, -0.95, 0.06)
        posa(FI, S["pigna"], s * 11.96, 19.64, -0.42, 1.10, 1, 1.02)
        # dadi con le pigne dietro il frontone
        sol(True)
        box(M, *X(s, 5.02, 6.82), 26.20, 28.80, -1.45, -0.30)
        sol(False)
        box(ME, *X(s, 4.94, 6.92), 28.80, 28.97, -1.53, -0.22)
        box(CO, *X(s, 4.86, 7.00), 28.97, 29.12, -1.60, -0.15)
        posa(FI, S["pigna"], s * 5.64, 29.10, -0.86, 1.18, 1, 1.05)

    trabeazione_e_frontone(D, S, sol)


def trabeazione_e_frontone(D, S, sol):
    tr = [(-6.80, 6.80, 0.0), (-1.15, 1.15, 0.10)] + [(*X(s, 4.98, 6.80), 0.24) for s in (-1, 1)]
    sol(True)
    fascia(M, tr, 23.60, 25.32, 0.02, 1.0)
    sol(False)
    fascia(ME, tr, 23.84, 24.06, 0.06)
    fascia(ME, tr, 24.06, 24.26, 0.11)
    fascia(CO, tr, 24.26, 24.38, 0.20)
    fascia(ME, tr, 25.32, 25.44, 0.10)
    fascia(DE, tr, 25.44, 25.62, 0.22)
    fascia(ME, tr, 25.62, 25.74, 0.30)
    fascia(OM, tr, 25.74, 25.79, 0.42)
    sol(True)
    fascia(ME, tr, 25.79, 26.06, 0.50, 1.6)
    fascia(CO, tr, 26.06, 26.46, 0.60, 1.6)
    sol(False)
    for x0, x1, d, testo in ((-6.70, -5.06, 0.27, "INCHOATVM"), (-4.90, -1.25, 0.03, "OLIM OPVS TANDEM PIETATE"), (-0.9, 0.9, 0.13, "CIVIVM"),
                             (1.25, 4.90, 0.03, "PERFECTVM A·D·1770 D·ANGELO"), (5.06, 6.70, 0.27, "VERNALEONE SYN")):
        kit.inscription(testo, x0, x1, 24.86, 0.25, d, res=3)

    # timpano ad arco ribassato, con le due finestrelle che bucano la facciata
    linea = curva([(-x, z) for x, z in ARCO_ALTO], 4) + curva([(x, z) for x, z in ARCO_ALTO[::-1]], 4)

    def tetto(x):
        for (xa, za), (xb, zb) in zip(linea, linea[1:]):
            if xa <= x <= xb and xb > xa:
                return za + (zb - za) * (x - xa) / (xb - xa)
        return 26.46

    def muro(x0, x1, base=26.40):
        n = max(1, round((x1 - x0) / 0.5))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            prism(M, [(a, base), (b, base), (b, max(base + 0.02, tetto(b) - 0.05)), (a, max(base + 0.02, tetto(a) - 0.05))], -0.95, 0.0)

    sol(True)
    muro(-3.40, 3.40)
    for s in (-1, 1):
        muro(*X(s, 4.14, 7.05))
    sol(False)
    for s in (-1, 1):
        c, r = s * 3.77, 0.37
        n = 6
        pts = kit.arc_pts(c, 27.20, r, r, 0, math.pi, n)
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            prism(M, [(xa, za), (xb, zb), (xb, tetto(xb) - 0.05), (xa, tetto(xa) - 0.05)], -0.95, 0.0)
        arco(ME, c, 27.20, r + 0.12, r + 0.12, 0.12, -0.02, 0.07, n=8)
        for q in (-1, 1):
            box(ME, *sorted((c + q * r, c + q * (r + 0.12))), 26.46, 27.20, -0.02, 0.06)
        # mazzo di frutta e girali verso lo stemma
        posa(FI, S["grappolo"], s * 2.45, 27.36, 0.04, 1.06, s, 1.10)
        nastro(FI, curva([(s * 2.70, 26.62), (s * 2.05, 26.62), (s * 1.62, 26.90), (s * 1.42, 27.35)]), [0.10] * 5 + [0.16] * 5 + [0.20] * 6, 0.0, 0.17)
        chiocciola(FI, s * 1.36, 27.82, 0.30, 0.0, 0.22, s=-s, giri=1.4, spesso=0.36)
        chiocciola(FI, s * 1.30, 26.98, 0.24, 0.0, 0.20, s=s, giri=1.3, spesso=0.36)
    # cornice curva a gradini: ovoli, ombra, lastra
    for giu, alto, sp, mat in ((0.94, 0.12, 0.10, ME), (0.80, 0.17, 0.22, DE), (0.67, 0.10, 0.32, ME), (0.52, 0.20, 0.42, ME), (0.31, 0.22, 0.54, ME), (0.10, 0.22, 0.66, CO)):
        nastro(mat, [(x * (1 - 0.055 * giu), z - giu) for x, z in linea], alto, -0.98, sp)
    # stemma coronato fra i frutti, più in fuori con la cornice che gli sale sopra
    posa(FI, S["stemma_corona"], 0.0, 27.36, 0.04, 2.20)
    for sp, z0, z1, mat, w in ((0.40, 28.56, 28.74, DE, 0.92), (0.56, 28.74, 28.98, ME, 1.00), (0.68, 28.98, 29.20, ME, 1.06), (0.80, 29.20, 29.44, CO, 1.14)):
        box(mat, -w, w, z0, z1, -0.98, sp)
    for z0, z1, w0, w1, sp in ((28.36, 28.44, 0.38, 0.40, 0.62), (28.44, 28.68, 0.34, 0.46, 0.68), (28.68, 28.76, 0.50, 0.50, 0.76)):     # corona che esce da sotto la cornice
        prism(FI, [(-w0, z0), (w0, z0), (w1, z1), (-w1, z1)], 0.0, sp)
    for k in range(7):
        ball(FI, (k - 3) * 0.145, 28.81, 0.72, 0.075, seg=6)

    # coronamento: foglie d'acanto che salgono dai lati, due rosoni, un dado; dietro, la conchiglia a tre lobi e la croce
    for s in (-1, 1):
        dorso = curva([(s * x, z) for x, z in ((3.50, 29.16), (3.22, 29.10), (2.92, 29.30), (2.66, 29.66), (2.36, 30.02), (1.98, 30.28), (1.60, 30.26), (1.42, 30.02))], 4)
        n = len(dorso)
        nastro(ME, dorso, [0.16 + 0.32 * math.sin(math.pi * min(1, 1.25 * i / n)) for i in range(n)], -0.70, 0.10)
        prism(M, [(s * 0.4, 29.2), (s * 3.0, 29.1), (s * 2.55, 29.66), (s * 2.0, 30.05), (s * 0.4, 30.15)][::s], -0.65, -0.05)
        for x, z, q in ((1.72, 29.98, 0.40), (2.32, 29.74, 0.36), (2.86, 29.42, 0.27)):      # foglie arrotolate, a scalare
            disc(ME, s * x, z, 0.94 * q, -0.45, 0.10, seg=14)
            chiocciola(FI, s * x, z, q, 0.08, 0.24, s=s, giri=1.4, spesso=0.42)
            for t in (0.5, 1.1, 1.7, 2.3):                 # punte della foglia sul dorso
                tube(FI, (s * x + 0.7 * q * math.cos(t), z + 0.7 * q * math.sin(t), -0.10), (s * x + 1.32 * q * math.cos(t), z + 1.32 * q * math.sin(t), 0.02), 0.11, 0.05, seg=6)
        chiocciola(FI, s * 3.36, 29.24, 0.17, -0.3, 0.16, s=s, giri=1.1, spesso=0.5)
        disc(ME, s * 1.02, 30.02, 0.44, -0.55, 0.04, seg=16)
        chiocciola(FI, s * 1.02, 30.02, 0.44, 0.04, 0.20, s=-s, giri=1.8, spesso=0.36)
        for k in range(9):
            t = math.pi * (k / 8 * 1.3 - 0.15)
            ball(FI, s * 1.02 + 0.46 * math.cos(t), 30.02 + 0.46 * math.sin(t), 0.02, 0.12, seg=6)
    sol(True)
    box(M, -0.62, 0.62, 29.0, 30.15, -1.15, 0.08)
    sol(False)
    box(ME, -0.70, 0.70, 30.05, 30.18, -0.3, 0.16)
    prism(ME, [(-0.62, 30.18), (0.62, 30.18), (0.30, 30.55), (-0.30, 30.55)], -0.3, 0.10)
    posa(FI, S["testina"], 0.0, 29.80, 0.10, 1.10)
    ball(FI, 0.0, 30.62, -0.05, 0.17, seg=8)
    for s in (-1, 1):
        lathe(ME, s * 0.64, -0.55, 30.0, [(0.0, 0.60), (0.5, 0.70), (1.05, 0.72), (1.45, 0.60), (1.72, 0.36), (1.82, 0.05)], seg=16)
    lathe(ME, 0.0, -0.62, 30.2, [(0.0, 0.74), (1.30, 0.80), (1.62, 0.76), (2.05, 0.56), (2.45, 0.32), (2.80, 0.15), (2.95, 0.06), (2.98, 0.01)], seg=18)
    tube(FE, (0.0, 33.1, -0.55), (0.0, 35.4, -0.55), 0.045, 0.03, seg=6)
    tube(FE, (-0.62, 34.05, -0.55), (0.62, 34.05, -0.55), 0.035, seg=6)
    for q in (-1, 1):
        ball(FE, q * 0.62, 34.05, -0.55, 0.08, seg=6)
        tube(FE, (0.0, 34.05, -0.55), (q * 0.26, 34.31, -0.55), 0.02, seg=4)
        tube(FE, (0.0, 34.05, -0.55), (q * 0.26, 33.79, -0.55), 0.02, seg=4)
    prism(FE, [(0.04, 34.85), (0.62, 34.98), (0.48, 35.12), (0.62, 35.26), (0.04, 35.28)], -0.56, -0.54)


# ---- sagrato e corpo della chiesa ----------------------------------------------------------------------------------------
def sagrato(sol):
    """piano rialzato davanti alle porte e cinque gradini che girano a destra; più indietro il ripiano con la ringhiera."""
    sol(True)
    n, alz, ped = 6, TERRA / 6, 0.34
    for i in range(n):                                     # dal piano in giù, ogni gradino più largo
        box(GI, -15.0, 13.0 + ped * i, -TERRA, -alz * i, -0.4, 4.70 + ped * i)
    box(GI, 13.0, 18.6, -TERRA, -0.02, -3.0, 2.55)
    sol(False)
    box(GI, 12.95, 18.75, -0.14, 0.02, -3.0, 2.70)
    for x in (13.6, 15.2, 16.8, 18.4):
        tube(FE, (x, 0.0, 2.45), (x, 0.95, 2.45), 0.025, seg=5)
    for z in (0.5, 0.95):
        tube(FE, (13.6, z, 2.45), (18.4, z, 2.45), 0.022, seg=5)


def corpo(sol, pianta):
    """navate, transetto e coro: pianta OSM e ortofoto; altezze stimate (dalle foto si vede solo l'inizio del fianco destro)."""
    ZF = 13.55
    sol(True)
    slab(CA, [p for p in pianta], 0.0, ZF)
    # navata centrale con tetto a due falde, transetto a testate curve, coro
    box(CA, -6.95, 6.95, ZF, 18.7, -32.5, -1.2)
    wedge(TE, -7.15, 7.15, [(-32.5, 18.7), (-1.2, 18.7), (-1.2, 18.9), (-32.5, 18.9)])
    prism(TE, [(-7.15, 18.9), (7.15, 18.9), (0.0, 20.4)], -32.5, -1.2)
    volta = [(-41.8, ZF), (-32.4, ZF), (-32.4, 18.6)] + [(-37.1 + 4.7 * math.cos(math.pi * k / 10), 18.6 + 2.6 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(-41.8, 18.6)]
    wedge(CA, -13.2, 13.2, volta)
    box(CA, -5.6, 5.6, ZF, 18.0, -47.0, -41.8)
    prism(TE, [(-5.8, 18.0), (5.8, 18.0), (0.0, 19.2)], -47.2, -41.8)
    sol(False)
    box(ME, -7.2, 7.2, 18.45, 18.72, -32.4, -1.2)
    base = kit.frame[:]
    cx, cy, ux, uy, nx, ny = base
    for s in (-1, 1):                                      # finestre alte della navata e contrafforti
        kit.frame[:] = [cx + s * 6.95 * ux - 17 * nx, cy + s * 6.95 * uy - 17 * ny, -s * nx, -s * ny, s * ux, s * uy]
        for k in range(5):
            c = -12.0 + 6.0 * k
            box(BU, c - 0.75, c + 0.75, 14.9, 16.6, 0.0, 0.03)
            half_disc(BU, c, 16.6, 0.75, 0.0, 0.03, seg=10)
            arco(ME, c, 16.6, 0.95, 0.95, 0.20, 0.0, 0.12, n=10)
            for q in (-1, 1):
                box(ME, *sorted((c + q * 0.75, c + q * 0.95)), 14.8, 16.6, 0.0, 0.12)
            wedge(CA, c + 2.75, c + 3.25, [(0.0, ZF), (1.6, ZF), (1.6, 14.3), (0.0, 17.4)])
    # lati della pianta: zoccolo, cornice, parapetto; sul fianco destro gli ovali e il pluviale
    kit.frame[:] = base
    for i, (p, q) in enumerate(zip(pianta, pianta[1:] + pianta[:1])):
        ln = math.dist(p, q)
        mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
        if ln < 1.0 or mx * nx + my * ny > -1.4:            # la parete contro la facciata non si vede
            continue
        h = kit.set_frame(p, q)
        box(ZO, -h, h, 0.0, 1.0, -0.2, 0.10)
        box(ME, -h, h, 1.0, 1.16, -0.2, 0.12)
        box(ME, -h, h, ZF - 0.30, ZF - 0.12, -0.2, 0.16)
        box(CO, -h, h, ZF - 0.12, ZF + 0.10, -0.35, 0.30)
        box(CA, -h, h, ZF + 0.10, ZF + 0.55, -0.45, -0.05)
        box(CO, -h, h, ZF + 0.55, ZF + 0.65, -0.50, 0.0)
        destro = mx * ux + my * uy > 12 and ln > 15 and mx * nx + my * ny > -20
        if destro:
            for k in range(4):
                c = -h + 2.6 + 5.2 * k
                prism(BU, kit.arc_pts(c, 9.6, 0.52, 0.95, 0, 2 * math.pi, 20)[:-1], -0.1, 0.02)
                giro = [(c + 0.62 * math.cos(math.pi * j / 10), 9.6 + 1.05 * math.sin(math.pi * j / 10)) for j in range(21)]
                nastro(ME, giro, 0.20, 0.0, 0.14)
            tube(RU, (-h + 5.2, 0.4, 0.09), (-h + 5.2, ZF - 0.2, 0.09), 0.05, seg=6)
    kit.frame[:] = base


def main():
    origine = bpy.data.objects.get(ID)                     # la pianta OSM: la prima volta sta nel prisma creato da "crea", poi qui
    if origine is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    if "pianta" not in bpy.context.scene:
        me = origine.data
        f = next(p for p in me.polygons if all(me.vertices[i].co.z < 0.01 for i in p.vertices))
        bpy.context.scene["pianta"] = [c for i in f.vertices for c in me.vertices[i].co[:2]]
    p = list(bpy.context.scene["pianta"])
    pianta = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pianta, pianta[1:] + pianta[:1])) < 0:
        pianta.reverse()                                   # antiorario: l'esterno resta a destra di ogni lato

    kit.start()
    kit.set_frame(A, B)
    cx, cy, ux, uy, nx, ny = kit.frame

    def sposta(q):
        """fianchi: da filo di facciata a 55 cm più in fuori a destra, e l'attacco spostato dietro la lesena d'angolo."""
        x, d = (q[0] - cx) * ux + (q[1] - cy) * uy, (q[0] - cx) * nx + (q[1] - cy) * ny
        if d > -1.0:
            d = -1.70
        if x > 13.5 and d > -24:
            x += 0.60
        return (cx + ux * x + nx * d, cy + uy * x + ny * d)

    pianta = [sposta(q) for q in pianta]
    sol = scultura.collisioni_inizio()
    diretto = kit.add
    kit.add = lambda mat, v, f: diretto(mat, [(x, y, z + TERRA) for x, y, z in v], f)
    sol(False)
    D, S = scultura.figure(), scultura.santi()
    ordine_basso(D, S, sol)
    ordine_alto(D, S, sol)
    sagrato(sol)
    corpo(sol, pianta)
    kit.add = diretto

    ob = kit.build(ID)
    if "bozza" not in sys.argv:                            # "-- bozza": salta la pulizia (un minuto) nei giri di prova
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("galatina_cm_", 1633, {
        M: ("conci", 256, 11, 5, 0.030, 0.94, 0.07), ZO: ("conci", 256, 7, 3, 0.05, 0.88, 0.16), RU: ("conci", 128, 6, 3, 0.07, 1.16, 0.16), CR: ("rumore", 128, 0.16, 0.14),
        OM: ("rumore", 64, 0.10, 0.0), BU: ("rumore", 64, 0.05, 0.0), FE: ("rumore", 64, 0.05, 0.0),
        ME: ("rumore", 128, 0.10, 0.004), CO: ("rumore", 128, 0.18, 0.006), FI: ("rumore", 128, 0.10, 0.004), ST: ("rumore", 128, 0.06, 0.002),
        SC: ("rumore", 128, 0.06, 0.004), DE: ("rumore", 128, 0.05, 0.004), PO: ("rumore", 128, 0.10, 0.010), CA: ("conci", 256, 11, 4, 0.03, 0.96, 0.06),
        TE: ("rumore", 128, 0.14, 0.006), GI: ("conci", 128, 4, 2, 0.05, 0.88, 0.06)})
    scultura.righe(img[SC], 8, 0.70)
    scultura.righe(img[DE], 8, 0.58)
    img[FR] = scultura.girali(FR, "galatina_cm_fregio.png", forza=0.6)
    img[GR] = grata()
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


def grata():
    """lastra di pietra forata a tondi sfalsati: quattro fori per lato ogni 74 cm, con lo spessore del foro in luce."""
    import numpy as np
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    p = n // 4
    r = np.hypot(x % p - p / 2 + 0.5, y % p - p / 2 + 0.5)
    t = np.ones((n, n, 3)) * np.array(kit.COLORS[GR]) * (1 + np.random.default_rng(3).uniform(-0.05, 0.05, (n, n)))[..., None]
    spessore = (r < p * 0.40)
    t[spessore] *= np.where((y % p)[spessore] > p / 2, 0.45, 0.85)[..., None]
    t[np.hypot(x % p - p / 2 + 0.5, (y % p) - p / 2 - 2.5) < p * 0.345] = kit.COLORS[BU]
    if GR in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[GR])
    img = bpy.data.images.new(GR, n, n)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "galatina_cm_grata.png")
    img.file_format = "PNG"
    img.save()
    return img


main()
