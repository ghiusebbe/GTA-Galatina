"""
Grotta della Poesia a Roca Vecchia (Melendugno): il promontorio con la vasca in cui ci si tuffa, il canale a nuoto verso il mare, la
scaletta tagliata nella roccia, la Poesia Piccola col suo muretto e la Madonna sul piedistallo. Modello nuovo di dicembre 2026.

    blender -b Modelli/roca_poesia.blend --python Modelli/roca_poesia.py [-- bozza]
    blender -b Modelli/roca_poesia.blend --python Tools/blender_landmark.py -- esporta

Coste, orli e quote vengono dalla Carta Tecnica della Regione Puglia (Tools/sorgenti/roca_poesia/carta.json), le volte dalle foto. La roccia è
un volume pieno scavato (Modelli/roccia.py). Fuori dai paesi la costa del gioco è in scala: il promontorio, in misure vere, sporge in mare
dalla punta che c'è lì. Così nella vasca c'è il mare vero del gioco e ci si nuota senza codice apposta. Verso terra la roccia si raccorda al
terreno del gioco, letto da rilievo.bytes: se il rilievo cambia lì attorno va rilanciata la ricetta.

Coordinate della ricetta: metri dal centro della vasca, x = est, y = nord, z = quota del gioco (il mare è a -0,6). In fondo tutto si sposta
sul punto del luogo, che sta a terra in PUNTO.
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
from kit import box  # noqa: E402
from roccia import distanza, firma, liscio  # noqa: E402

ID = "roca_poesia"
RADICE = os.path.join(kit.HERE, "..")
CARTA = json.load(open(os.path.join(RADICE, "Tools/sorgenti/roca_poesia/carta.json")))
MONDO = json.load(open(os.path.join(RADICE, "Assets/Salento/Resources/Salento/world.json"), encoding="utf-8"))
sys.path.insert(0, os.path.join(RADICE, "Tools"))
from proiezione import Proiezione  # noqa: E402

LAT, LON = 40.28586, 18.42963                                   # la vasca vera; nel gioco sta VASCA metri più in là, davanti alla punta
VASCA = (66.0, 26.0)
PUNTO = (-14.0, -55.0)                                          # il punto del luogo, sulla terra del gioco
MARE = -0.6
RO, ER, PA, FA, BA, VO, BU, FO, SC, MU, PI, ST, AU = ("poe_roccia", "poe_erba", "poe_pista", "poe_falesia", "poe_battigia", "poe_volta", "poe_buio",
                                                      "poe_fondo", "poe_scalini", "poe_muretto", "poe_piedistallo", "poe_statua", "poe_aureola")
kit.COLORS.update({
    RO: (0.86, 0.78, 0.63), ER: (0.60, 0.54, 0.34), PA: (0.76, 0.68, 0.53), FA: (0.81, 0.71, 0.53), BA: (0.36, 0.32, 0.24), VO: (0.50, 0.44, 0.33),
    BU: (0.27, 0.24, 0.19), FO: (0.70, 0.72, 0.60), SC: (0.78, 0.71, 0.57), MU: (0.68, 0.63, 0.53), PI: (0.80, 0.77, 0.70), ST: (0.84, 0.81, 0.74),
    AU: (0.35, 0.34, 0.33)})
kit.TILE.update({RO: 6.0, ER: 5.0, PA: 6.0, FA: 7.0, BA: 5.0, VO: 6.0, BU: 6.0, FO: 6.0, SC: 3.0, MU: 2.2, PI: 2.6, ST: 1.5, AU: 1.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (RO, ER, PA, FA, BA, VO, BU, FO)            # il verso delle facce lo dà già il volume

# ---- pianta ---------------------------------------------------------------------------------------------------------------
_c = CARTA["costa"]
_est = next(l for l in _c if abs(l[0][0] - 73.2) < 0.2)[::-1]
_nord = next(l for l in _c if len(l) > 70)
_isola = next(l for l in _c if abs(l[0][0] - 3.5) < 0.1)[::-1]
_k = next(i for i, p in enumerate(_nord) if p[0] < -61.5)
_e = next(i for i, p in enumerate(_est) if p[0] > 50 and p[1] < -27)
COSTA = ([(-74.0, 66.0), (-66.0, 61.0)] + [tuple(p[:2]) for p in _nord[:_k + 1][::-1]] + [tuple(p[:2]) for p in _isola] + [tuple(p[:2]) for p in _est[:_e + 1]]
         + [(57.5, -38), (56.0, -46), (56.5, -54), (53.0, -64), (51.5, -76), (47.5, -88), (47.0, -102), (43.5, -114), (43.0, -128), (38.5, -140), (37.0, -150), (30.0, -162)])
TERRA = [(18, -160), (4, -150), (-10, -142), (-26, -130), (-40, -114), (-52, -96), (-70, -86), (-92, -82), (-112, -77), (-116, -64), (-110, -46), (-104, -22), (-96, 8), (-88, 34), (-82, 54)]
PIANTA = COSTA + TERRA
# opera della marea: la vasca grande (orlo della carta; a est il filo del muro alto)
CAVA = [(-5.2, -15.7), (-6.6, -15.1), (-8.3, -14.1), (-9.3, -13.3), (-10.1, -12.2), (-11.2, -8.8), (-11.2, -3.4), (-10.8, -0.6), (-10.7, 2.2), (-10.9, 4.5),
        (-10.8, 6.3), (-10.3, 8.5), (-9.7, 9.9), (-8.4, 11.0), (-6.9, 11.8), (-3.7, 13.4), (-1.0, 15.1), (2.6, 16.1), (6.5, 16.3), (9.7, 16.6), (10.4, 12.0), (10.6, 8.0),
        (10.1, 5.0), (9.5, 1.2), (9.0, -2.0), (8.8, -5.0), (7.0, -7.8), (4.3, -11.5), (1.5, -14.2), (-1.3, -15.9), (-3.2, -16.2)]
PICCOLA = [tuple(p[:2]) for p in next(l for l in CARTA["orli"] if abs(l[0][0] + 5.6) < 0.1 and l[0][1] < -90)][:-1]
CANALE = [(-2.0, 12.0), (-3.0, 22.0), (-1.2, 32.0), (0.2, 40.0), (0.2, 47.5)]
# sopra questa linea c'è il pianoro alto (est e sud), sotto la piattaforma bassa dei bagnanti: in mezzo lo scalino di tre metri
ALTO = [(4.0, 62), (4.6, 49.6), (8.6, 45), (11.3, 43.4), (12.2, 40.6), (11.0, 37.1), (9.5, 33.2), (10.8, 28.9), (11.7, 24.6), (10.9, 21.4), (10.0, 17.5), (10.4, 11.2), (9.4, 1.2),
        (8.0, -8), (1, -15), (-5.5, -16.8), (-9.4, -18.8), (-13, -19.8), (-18, -14.5), (-20.4, -8.5), (-20.6, -3), (-22.8, 2.1), (-26.4, 4.3), (-33, 6), (-37.2, 1.3), (-38.6, -2.6),
        (-42, -9), (-60, -16), (-110, -24), (-110, -200), (110, -200), (110, 62)]
BASSI = [(8, 19, 4.4), (7.5, 24, 4.5), (6.2, 30, 4.5), (7, 38, 4.2), (6.5, 43, 3.2), (3.5, 46, 2.0), (-14, -16, 6.5), (-17, -9, 6.3), (-17.5, -3, 6.2), (-20, 4, 6.1), (-27, 7.5, 6.1),
         (-35, 8, 6.0), (-42, 1, 6.3), (-44, -6, 6.8), (-60, -14, 7.6), (0, 20, 4.0), (3, 20, 4.3), (-6, 17, 3.9), (-5, 58, 1.0), (-9, 54, 1.3), (-8, 60, 0.8), (-12, 48.6, 1.0)]
ALTI = [(20, -60, 9.6), (35, -60, 9.0), (50, -60, 7.6), (46, -80, 8.0), (42, -100, 8.2), (38, -125, 8.4), (0, -110, 9.6), (-30, -80, 9.4), (15, -30, 8.6), (30, -20, 7.6), (20, 5, 7.4), (30, 8, 7.6),
        (20, 30, 7.2), (18, 42, 6.9), (24, 22, 7.3)]

_d = open(os.path.join(RADICE, "Assets/Salento/Resources/Salento/rilievo.bytes"), "rb").read()
NX, NZ, X0, Z0, CELLA = struct.unpack("<iifff", _d[4:24])
_h = np.frombuffer(_d[24:24 + NX * NZ * 2], "<i2").reshape(NZ, NX) / 100.0
_g = Proiezione(MONDO).gioco(LAT, LON)
GIOCO = (float(_g[0]) + VASCA[0], float(_g[1]) + VASCA[1])


def terreno(x, y):
    """quota del terreno del gioco (Rilievo.Interpola) in un punto della ricetta."""
    gx, gz = (np.asarray(x) + GIOCO[0] - X0) / CELLA, (np.asarray(y) + GIOCO[1] - Z0) / CELLA
    i, j = np.floor(gx).astype(int), np.floor(gz).astype(int)
    fx, fz = gx - i, gz - j
    a, b, c, d = _h[j, i], _h[j, i + 1], _h[j + 1, i], _h[j + 1, i + 1]
    return np.maximum(0, np.where(fx >= fz, a + (b - a) * fx + (d - b) * fz, a + (d - c) * fx + (c - a) * fz))


COSTA_GIOCO = [tuple(float(v) - o for v, o in zip(Proiezione(MONDO).gioco(q["lat"], q["lon"]), GIOCO)) for q in MONDO["coastline"]]
_v = [i for i, q in enumerate(COSTA_GIOCO) if abs(q[0]) < 420 and abs(q[1]) < 420]
SUOLO = COSTA_GIOCO[_v[0]:_v[-1] + 1] + [(-600, COSTA_GIOCO[_v[-1]][1]), (-600, COSTA_GIOCO[_v[0]][1])]          # la terra del gioco qui attorno

N1, N2, N3 = roccia.Rumore(1), roccia.Rumore(2), roccia.Rumore(3)


def quota(X, Y):
    """il piano di sopra: carta, scalino fra pianoro e piattaforma, raccordo col terreno del gioco verso terra."""
    punti = [q for l in CARTA["orli"] + CARTA["viottoli"] for q in l] + [q for l in CARTA["curve"] for q in l[::2]]
    punti = [q for q in punti if not (q[1] < -30 and q[0] > 40) and not (q[0] < -86 and q[1] > 0) and not (q[1] > 12 and q[2] > 5 and 2 < q[0] < 8)]
    P = np.array(punti)
    su = firma(ALTO, P[:, 0], P[:, 1]) > -0.4
    alti = [q for q, s in zip(punti, su) if s and q[2] > 3.2 and distanza([COSTA], np.array([q[0]]), np.array([q[1]]), False)[0] > 1.5] + ALTI
    bassi = [q for q, s in zip(punti, su) if not s] + BASSI
    ha, hb = roccia.quote(alti, X, Y), roccia.quote(bassi, X, Y)
    s = firma(ALTO, X, Y) + 0.5 * N1(X / 2.3, Y / 2.3)
    h = hb + (np.maximum(ha, hb + 0.02) - hb) * liscio(-0.5, 0.5, s)
    h = np.minimum(h, 9.8)
    h += (4.55 - h) * liscio(3.4, 1.6, np.hypot(X - 7.6, Y - 18.2))              # il pianerottolo in cima alla scaletta
    # la volta del canale vicino al mare: un dorso di roccia un po' più alto
    d = distanza([CANALE], X, Y, False)
    h = np.maximum(h, np.where((Y > 30) & (Y < 45.5), 2.25 - 0.12 * np.maximum(0, d - 2.5) ** 2, -9))
    bordo = distanza([TERRA], X, Y, False)
    t = terreno(X, Y)
    w = liscio(0.0, 17.0, bordo)
    orlo = t - 0.45 + 0.80 * liscio(0.0, 3.0, bordo)                               # l'orlo entra sotto il terreno, poi la roccia gli sta sopra
    h = orlo + (h - orlo) * w
    h += np.maximum(0, orlo - h) * liscio(-12.0, -1.5, firma(SUOLO, X, Y))         # dove sotto c'è la terra del gioco non deve bucare la roccia
    return h + (0.22 * N1(X / 5.0, Y / 5.0, 3.3) + 0.30 * (0.35 - np.abs(N2(X / 2.6, Y / 2.6, 7.7))) + 0.07 * N3(X / 1.1, Y / 1.1, 5.5)) * liscio(1, 6, bordo)


def lobo(a, centro, mezzo):
    """1 al centro dell'arco di direzioni, 0 oltre `mezzo` gradi."""
    k = np.abs((np.degrees(a) - centro + 180) % 360 - 180) / mezzo
    return np.where(k < 1, np.cos(np.minimum(k, 1) * math.pi / 2).clip(0) ** 0.8, 0.0)


def sasso(X, Y, Z, x, y, z, rx, ry, rz, seme):
    """masso squadrato: un blocco di banco caduto, spaccato da una dozzina di piani."""
    u, v, w = (X - x) / rx, (Y - y) / ry, (Z - z) / rz
    d = np.full(X.shape, 9.0)
    rng = np.random.default_rng(int(seme) + 40)
    piani = [(0, 0, 1.0), (0.25, 0.1, 0.95), (0, 0, -1.0)] + [(math.cos(a), math.sin(a), rng.uniform(-0.45, 0.55)) for a in (2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / 9 for k in range(9))]
    for a, b, c in piani:
        l = math.sqrt(a * a + b * b + c * c)
        d = np.minimum(d, rng.uniform(0.80, 1.0) - (a * u + b * v + c * w) / l)
    return d * min(rx, ry, rz) + 0.16 * N3(X / 1.5 + seme, Y / 1.5, Z / 1.2) + 0.08 * N2(X / 0.7, Y / 0.7 + seme, Z / 0.6)


# massi: x, y, quota del centro, mezze misure. Prima i due grandi della vasca e quelli bassi a pelo d'acqua, poi i crolli lungo lo scalino
MASSI = [(2.6, 9.4, 0.1, 2.9, 2.3, 2.3), (4.7, 3.4, 0.0, 2.0, 2.7, 1.9), (6.6, -5.4, -0.9, 1.5, 1.1, 1.0), (3.6, -9.0, -1.3, 1.6, 1.1, 1.3), (-1.2, -8.2, -1.5, 1.3, 2.0, 1.75), (6.9, -0.9, -0.9, 1.0, 1.3, 0.9),
         (5.0, 21.8, 5.0, 2.5, 1.9, 2.0), (4.6, 26.6, 5.1, 2.0, 2.4, 2.1), (6.6, 31.4, 5.3, 2.6, 2.2, 2.4), (6.4, 37.4, 5.2, 2.8, 2.5, 2.5), (3.2, 34.0, 3.9, 1.5, 1.8, 1.5), (4.0, 42.0, 2.6, 1.9, 1.8, 1.7),
         (-9.5, -83.0, 0.9, 1.5, 1.2, 1.1), (-6.0, -83.5, 0.8, 1.1, 1.4, 0.9), (-11.0, -80.0, 3.3, 1.3, 1.0, 1.0), (-7.0, -79.6, 4.0, 1.2, 1.3, 0.9), (-9.6, -77.6, 5.9, 1.0, 0.9, 0.8),
         (33.0, 41.0, -0.8, 2.6, 2.0, 1.6), (47.5, 9.0, -1.0, 2.4, 3.0, 1.7), (58.0, -16.0, -1.0, 2.0, 2.6, 1.6), (-40.0, 54.0, -1.0, 2.2, 1.6, 1.3)]
SCALA = (7.75, 9.35, 16.4, 6.8, 4.45, 0.10)                   # x0, x1, y in cima, y in fondo, quote
PASSI = 16


def rampa(Y):
    x0, x1, ya, yb, za, zb = SCALA
    return zb + (za - zb) * np.clip((Y - yb) / (ya - yb), 0, 1)


def volume():
    hx, hz = 0.5, 0.4
    x, y, z = np.arange(-119, 63, hx), np.arange(-164, 67, hx), np.arange(-3.8, 10.8, hz)
    X2, Y2 = np.meshgrid(x, y, indexing="ij")
    H = quota(X2, Y2)
    dc = np.where(roccia.dentro(PIANTA, X2, Y2), 1, -1) * distanza([COSTA], X2, Y2, False)
    do, dp = firma(CAVA, X2, Y2), firma(PICCOLA, X2, Y2)
    dt = distanza([CANALE], X2, Y2, False)
    a = np.arctan2(Y2 + 1.0, X2)
    R_n, R_s, R_e, R_o = 8.0 * lobo(a, 108, 62), 9.0 * lobo(a, -72, 52), 5.5 * lobo(a, -8, 48), 2.6 * lobo(a, 185, 60)
    mensola = 2.3 * lobo(a, -12, 42)
    # la ghiaia in fondo alla scaletta scende dolce nell'acqua verso ponente
    xe = 9.0
    spiaggia = 0.10 - 0.075 * np.clip(6.0 - Y2, 0, 30) - 0.50 * np.maximum(0, xe - 2.0 - X2)
    spiaggia = np.where((Y2 < 9.5) & (Y2 > -11), spiaggia, -9)
    fondo = np.maximum(-2.75 + 0.35 * N1(X2 / 4, Y2 / 4, 1.5), spiaggia + 0.12 * N2(X2 / 1.2, Y2 / 1.2, 2.2))
    # la Poesia Piccola: acqua a sud-est, una frana di sassi che risale fino all'orlo a nord-ovest
    t = (X2 + 7.7) * -0.45 + (Y2 + 84.3) * 0.89
    frana = -1.5 + np.maximum(0, t + 6.4) * 0.80 + 0.55 * N1(X2 / 1.8, Y2 / 1.8, 4.4) + 0.25 * N2(X2 / 0.8, Y2 / 0.8, 4.4)
    f = np.empty((len(x), len(y), len(z)), np.float32)
    for k, q in enumerate(z):
        strati = np.sign(q0 := N2(X2 / 11, Y2 / 11, q / 0.8 + 0.6 * N1(X2 / 14, Y2 / 14, 9.0))) * np.abs(q0) ** 0.6
        grana = N3(X2 / 2.4, Y2 / 2.4, q / 1.7)
        sopra = H - q
        # la parete a mare: pende appena, la battigia la scava alla base, sott'acqua si allarga
        filo = 0.35 + 0.10 * max(0.0, q) + (1.1 * math.exp(-((q + 0.15) / 0.55) ** 2)) - 0.45 * max(0.0, -1.0 - q)
        muro = dc - filo + 0.75 * strati + 0.55 * grana
        v = np.minimum(sopra, muro)
        su = max(q - MARE, 0.0)
        arco = lambda r, za: r * math.sqrt(max(0.0, 1 - (su / (za - MARE)) ** 2)) if su < za - MARE else 0 * r
        e = np.maximum.reduce([arco(R_n, 3.0), arco(R_s, 4.2), arco(R_e, 3.2), arco(R_o, 3.0)])
        e = e - mensola * math.exp(-((q - 3.9) / 0.75) ** 2)
        vuoto = do + e + (0.42 * strati + 0.40 * grana)
        volta = 1.45 - 0.35 * liscio(26, 42, Y2)                                   # quota del soffitto del canale
        rr = np.sqrt((dt / 2.7) ** 2 + (su / (volta - MARE)) ** 2) if su > 0 else dt / 2.7
        vuoto = np.maximum(vuoto, (1 - rr) * 2.0 + 0.10 * grana)
        solido = fondo - q
        x0, x1, ya, yb, za, zb = SCALA
        scala = np.minimum.reduce([rampa(Y2) - 0.20 - q, X2 - x0 + 0.25, ya + 1.0 - Y2, Y2 - yb + 0.6])
        dentro_ = np.maximum(solido, scala)
        v = np.where(vuoto > 0, np.maximum(-vuoto, dentro_), np.minimum(v, np.maximum(-(-vuoto), -vuoto)))
        # libera chi scende la scaletta: due metri di vuoto sopra i gradini
        testa = np.minimum.reduce([q - rampa(Y2) + 0.2, X2 - x0 + 0.1, x1 + 0.15 - X2, ya + 2.2 - Y2, Y2 - yb + 1.2])
        v = np.where(do > -3, np.minimum(v, -testa), v)
        p2 = dp + 0.9 * math.sqrt(max(0.0, 1 - (su / 7.0) ** 2)) + 0.3 * strati + 0.3 * grana
        v = np.minimum(v, np.maximum(-p2, frana - q))
        f[:, :, k] = v
    X, Y, Z = None, None, None
    for s, (mx, my, mz, rx, ry, rz) in enumerate(MASSI):
        i = slice(*np.searchsorted(x, (mx - rx - 1.5, mx + rx + 1.5)))
        j = slice(*np.searchsorted(y, (my - ry - 1.5, my + ry + 1.5)))
        X, Y, Z = np.meshgrid(x[i], y[j], z, indexing="ij")
        f[i, j] = np.maximum(f[i, j], sasso(X, Y, Z, mx, my, mz, rx, ry, rz, 5.0 * s))
    v, q = roccia.superficie(f, x[0], y[0], z[0], hx, hz)
    return v, q


def tieni(v, t):
    """via quello che non si vede: sotto il terreno del gioco, sotto il fondale, il taglio verso terra."""
    c = v[t].mean(1)
    n = roccia.normali(v, t)
    x, y, z = c.T
    pozzo = firma(PICCOLA, x, y) > -2.6
    suolo = firma(SUOLO, x, y)
    sotto = (z < terreno(x, y) - 0.7) & (suolo > 3.0) & ~pozzo
    bordo = distanza([TERRA], x, y, False) < 1.2
    via = sotto | (v[t][:, :, 2].max(1) < -3.05) | (z < -3.35) | (bordo & (n[:, 2] < 0.5)) | (n[:, 2] < -0.97) & (z < -3.0)
    return t[~via]


def erba(x, y):
    """positivo dove cresce l'erba secca: il pianoro verso terra e le conche a ponente."""
    s = -25.0 - y - 7.0 * liscio(-40, -10, x)
    s = np.minimum(s, distanza([COSTA], x, y, False) - 15.0)
    s = np.minimum(s, 6.0 - 0 * x)
    for p in ([(-63, 9), (-51, 13), (-49, 2), (-49.5, -13), (-64, -13)], [(-46.5, 9), (-41, 8), (-41.5, -8), (-46.5, -12)], [(-25, -24), (-17, -21.5), (-13, -25), (-20, -31), (-28, -30)], [(3, -20), (12, -18), (14, -24), (5, -27)]):
        s = np.maximum(s, np.minimum(firma(p, x, y), 3.0))
    s = s + 2.4 * N1(x / 7, y / 7, 11.0) + 0.9 * N2(x / 2.2, y / 2.2, 12.0)
    return np.minimum(s, -firma(PICCOLA, x, y) - 1.3 + 0.7 * N2(x / 1.7, y / 1.7, 13.0))      # attorno al pozzo resta la roccia nuda


PISTA = [(-104, -24), (-78, -19), (-62, -19), (-48, -21), (-37, -23), (-30, -29), (-24, -37), (-13, -42), (-3, -43), (7, -43), (16, -48), (24, -60), (30, -76), (35, -94), (35, -112), (30, -132), (22, -160)]
RAMI = [[(-13, -42), (-15.5, -50)], [(-37, -23), (-30, -16), (-16, -13)], [(-3, -43), (0, -30), (2, -20)], [(-48, -21), (-44, 2), (-34, 14), (-10, 20)]]


def pista(x, y):
    s = 2.7 - distanza([scultura.curva(PISTA, 5)], x, y, False)
    for r in RAMI:
        s = np.maximum(s, 1.3 - distanza([r], x, y, False))
    return s + 0.8 * N1(x / 3, y / 3, 21.0)


def pelle():
    """la roccia: volume, alleggerimento, materiali."""
    v, q = volume()
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    print("   volume: %d vertici" % len(v))
    x, y = v[:, 0], v[:, 1]
    vicino = np.clip(1.25 - np.maximum(0, np.hypot(x - 1, (y - 6) * 0.8) - 14) / 45.0, 0.62, 1.0)
    vicino = np.where(firma(PICCOLA, x, y) > -3, 0.8, vicino)
    vf, tf = roccia.alleggerisci(v, q, 76000, vicino)
    tf = tieni(vf, tf)
    print("   roccia visibile: %d triangoli" % len(tf))
    vic = lambda q: np.where(firma(PICCOLA, q[:, 0], q[:, 1]) > -3, 1.0, np.clip(1.3 - np.hypot(q[:, 0] - 1, (q[:, 1] - 6) * 0.8) / 40.0, 0.5, 1.0))
    vu, tu = roccia.alleggerisci(vf, tf, 9000, vic(vf))                                     # la stessa pelle, più grossa, per le collisioni
    tr = min(40000, len(tf))
    vf, tf = roccia.alleggerisci(vf, tf, tr, vic(vf) * 0.5 + 0.3)
    n = roccia.normali(vf, tf)
    piano = n[:, 2] > 0.66
    alto_ = vf[tf][:, :, 2].min(1) > 0.4
    for s in (erba, pista):
        sv = s(vf[:, 0], vf[:, 1])
        vf, tf = roccia.taglia_su(vf, tf, sv, piano & alto_)
        n = roccia.normali(vf, tf)
        piano, alto_ = n[:, 2] > 0.66, vf[tf][:, :, 2].min(1) > 0.4
    acqua = vf[:, 2] - (0.05 + 0.35 * N1(vf[:, 0] / 4, vf[:, 1] / 4, 31.0))
    vf, tf = roccia.taglia_su(vf, tf, acqua)
    for soglia in (1.0, 3.5, 4.6):                                                 # le fasce d'ombra dentro le volte finiscono con una linea pulita
        c = vf[tf].mean(1)
        sv = firma(CAVA, vf[:, 0], vf[:, 1]) + soglia
        vf, tf = roccia.taglia_su(vf, tf, sv, (quota(c[:, 0], c[:, 1]) - c[:, 2] > 0.7) & (c[:, 1] < 26) & (np.abs(firma(CAVA, c[:, 0], c[:, 1])) < 12))
    n, c = roccia.normali(vf, tf), vf[tf].mean(1)
    x, y, z = c.T
    m = np.full(len(tf), FA, object)
    piano = n[:, 2] > 0.66
    m[piano] = RO
    m[piano & (z > 0.4) & (erba(x, y) > 0)] = ER
    m[piano & (z > 0.4) & (pista(x, y) > 0) & (y < 14)] = PA
    bagnato = z < 0.05 + 0.35 * N1(x / 4, y / 4, 31.0)
    m[bagnato] = BA
    # sotto le volte: quanto si sta dentro la roccia, tanto è più buio
    d = -firma(CAVA, x, y)
    canale = (distanza([CANALE], x, y, False) < 3.6) & (y > 13) & (y < 44)
    sotto = quota(x, y) - z > 0.9
    m[sotto & (d > 1.0) & (d < 11) & (firma(PIANTA, x, y) > 6) & (y < 26) & (z > MARE - 0.2)] = VO
    m[sotto & (d > 4.6) & (d < 11) & (y < 26) & (firma(PIANTA, x, y) > 6)] = BU
    m[sotto & canale] = VO
    m[sotto & canale & (d > 3) & (y < 38)] = BU
    dentro = (d < 3.5) & (y < 24) & (z < MARE - 0.25) & (n[:, 2] > 0.35)
    m[dentro] = FO
    pozzo = firma(PICCOLA, x, y) > -1.6
    m[pozzo & (z < 7.5) & (n[:, 2] > 0.5) & (z > 0)] = RO
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(tf[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in vf[usati]], nuovi.reshape(-1, 3).tolist())
    scultura._COLL["v"].extend(map(tuple, vu.tolist()))
    scultura._COLL["f"].extend(tu.tolist())


def dove(x, y):
    """quota della roccia in un punto."""
    return float(quota(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])


def solo_urto(v, f):
    o = len(scultura._COLL["v"])
    scultura._COLL["v"].extend(v)
    scultura._COLL["f"].extend([[i + o for i in q] for q in f])


def scatola(mat, x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    kit.add(mat, v, f)
    return v, f


def scaletta():
    """sedici gradini tagliati nella roccia, consumati e un po' storti."""
    x0, x1, ya, yb, za, zb = SCALA
    rng = np.random.default_rng(16)
    a, h = (ya - yb) / PASSI, (za - zb) / PASSI
    for k in range(PASSI):
        z = zb + h * (k + 1)
        s, e = rng.uniform(-0.10, 0.06), rng.uniform(-0.05, 0.12)
        scatola(SC, x0 + s, x1 + e, yb + a * k, yb + a * (k + 1) + 0.12, z - h - 0.35, z)
    solo_urto([(x0 - 0.1, yb - a, zb), (x1 + 0.3, yb - a, zb), (x1 + 0.3, ya, za), (x0 - 0.1, ya, za), (x1 + 0.3, ya + 0.8, za), (x0 - 0.1, ya + 0.8, za)], [[0, 1, 2, 3], [3, 2, 4, 5]])


def muretto():
    """il muro a secco ovale attorno alla Poesia Piccola (dall'ortofoto)."""
    rng = np.random.default_rng(5)
    n = 46
    p = [(-8.3 + 13.6 * math.cos(t) - 3.0 * math.sin(t), -88.0 + 18.6 * math.sin(t) + 2.0 * math.cos(t)) for t in (2 * math.pi * k / n for k in range(n))]
    fuori, dentro = scultura.allarga(p, 0.22), scultura.allarga(p, -0.22)
    v, f = [], []
    for k in range(n):
        z = dove(*p[k])
        h = 0.95 + rng.uniform(-0.10, 0.08)
        v += [(*fuori[k], z - 0.4), (*fuori[k], z + h), (*dentro[k], z + h + rng.uniform(-0.05, 0.05)), (*dentro[k], z - 0.4)]
    for k in range(n):
        a, b = 4 * k, 4 * ((k + 1) % n)
        f += [[a, b, b + 1, a + 1], [a + 1, b + 1, b + 2, a + 2], [a + 2, b + 2, b + 3, a + 3]]
    kit.add(MU, v, f)
    solo_urto(v, f)


def madonna():
    """la Madonna di Roca: piedistallo di conci sul basamento a croce, statua a mani giunte con l'aureola di ferro; guarda il mare."""
    cx, cy = -21.6, -55.5
    z = dove(cx, cy) - 0.10
    a = math.radians(17)
    kit.set_frame((cx + math.cos(a), cy + math.sin(a)), (cx - math.cos(a), cy - math.sin(a)))
    kit.frame[0], kit.frame[1] = cx, cy
    if kit.frame[5] < 0:
        kit.frame[4], kit.frame[5] = -kit.frame[4], -kit.frame[5]
        kit.frame[2], kit.frame[3] = -kit.frame[2], -kit.frame[3]
    pezzi = [(-2.3, 2.3, z - 0.5, z + 0.32, -2.0, 2.0), (-1.75, 1.75, z + 0.32, z + 0.62, -1.0, 1.0), (-1.0, 1.0, z + 0.32, z + 0.62, -1.5, 1.5),
             (-0.78, 0.78, z + 0.62, z + 3.1, -0.70, 0.70)]
    for p in pezzi:
        box(PI, *p)
    for s in (-1, 1):                                                               # i due cippi ai lati
        box(PI, s * 3.3 - 0.35, s * 3.3 + 0.35, z - 0.4, z + 0.55, 1.2, 1.9)
    scultura._COLL["on"] = False
    vis = scultura.viso(0.02, 1.535, 0.045, 0.120)
    velo = [("u", (0.02, 1.57, -0.03), (0.135, 0.155, 0.115))] + [("c", (0.02 + l * 0.115, 1.54, -0.02), (0.02 + l * 0.165, 1.20, 0.02), 0.045, 0.055) for l in (-1, 1)]
    mani = [("u", (0.02, 1.27, 0.235), (0.034, 0.075, 0.034))]
    q = scultura._ritto(((-0.27, 1.02, 0.08), (0.31, 1.02, 0.08)), ((-0.01, 1.20, 0.22), (0.05, 1.20, 0.22)), vis, velo + mani, manto=1)
    st = scultura.scolpisci("roca_madonna", q, 0.014, 2600, 2)
    scultura.posa(ST, st, 0, z + 3.1, 0, k=1.62)
    p = [(0.02 * 1.62 + 0.40 * math.cos(t), z + 3.1 + 2.58 + 0.40 * math.sin(t), -0.02) for t in (2 * math.pi * k / 16 for k in range(17))]
    for i, j in zip(p, p[1:]):
        kit.tube(AU, i, j, 0.018, seg=4)
    kit.set_origin()


def texture():
    rng = np.random.default_rng(1983)
    N = roccia.nuvole
    col = lambda m: np.ones((256, 256, 3)) * np.array(kit.COLORS[m])
    out = {}

    def salva(m, t):
        out[m] = roccia.immagine(m, t, os.path.join(kit.HERE, "textures"))
    y, x = np.mgrid[0:256, 0:256]
    # calcare chiaro bucherellato dal mare, con chiazze grigie di licheni e pozzette
    t = col(RO) * (1 + 0.035 * N(rng, 256, 900) + 0.045 * N(rng, 256, 60) + rng.uniform(-0.05, 0.05, (256, 256)))[..., None]
    g = N(rng, 256, 260)
    t = np.where((g > 1.0)[..., None], t * np.array((0.90, 0.90, 0.91)), t)
    b = N(rng, 256, 12)
    t[b > 1.75] *= 0.80
    t[np.roll(b, 2, 0) > 1.9] *= 1.05
    salva(RO, t)
    # falesia: banchi orizzontali di calcarenite, fughe d'erosione scure, colature
    banco = np.interp(np.arange(257), np.linspace(0, 256, 15), np.r_[(lambda q: np.r_[q, q[:1]])(rng.uniform(-1, 1, 14))])[:256]
    onda = (y + 4 * N(rng, 256, 2600)).astype(int) % 256
    t = col(FA) * (1 + 0.13 * banco[onda] + 0.03 * N(rng, 256, 80) + rng.uniform(-0.045, 0.045, (256, 256)))[..., None]
    for q in (22, 61, 97, 140, 171, 214, 243):                                    # le fughe fra i banchi: ombra morbida e filo chiaro sotto
        d = np.abs((onda - q + 128) % 256 - 128)
        forza = np.clip(0.6 + 0.5 * N(rng, 256, 500), 0, 1)
        t *= (1 - 0.34 * forza * np.exp(-(d / 1.6) ** 2) + 0.05 * forza * np.exp(-((d - 5) / 2.0) ** 2))[..., None]
    t *= (1 - 0.10 * np.clip(N(rng, 256, 320) - 0.5, 0, 1.5))[..., None]            # chiazze d'umido
    t *= (1 - 0.22 * np.clip(N(rng, 256, 9) - 1.5, 0, 1))[..., None]                 # buchi del mare
    salva(FA, t)
    volta = t.mean(2, keepdims=True) / t.mean()
    salva(VO, col(VO) * (0.4 + 0.6 * volta))
    salva(BU, col(BU) * (0.6 + 0.4 * volta))
    # battigia: roccia bruna d'alghe, con l'ocra che affiora
    t = col(BA) * (1 + 0.10 * N(rng, 256, 120) + 0.08 * N(rng, 256, 16) + rng.uniform(-0.08, 0.08, (256, 256)))[..., None]
    t = np.where((N(rng, 256, 90) > 1.15)[..., None], t * 0.4 + 0.6 * np.array((0.56, 0.45, 0.24)), t)
    salva(BA, t)
    t = col(FO) * (1 + 0.05 * N(rng, 256, 500) + 0.05 * N(rng, 256, 30))[..., None]
    t = np.where((N(rng, 256, 160) > 1.0)[..., None], t * np.array((0.66, 0.66, 0.55)), t)
    salva(FO, t)
    # erba secca di fine estate, coi ciuffi verdi e la roccia che affiora
    t = col(ER) * (1 + 0.07 * N(rng, 256, 700) + 0.09 * N(rng, 256, 5) + rng.uniform(-0.07, 0.07, (256, 256)))[..., None]
    t = np.where((N(rng, 256, 300) > 0.7)[..., None], t * np.array((0.86, 0.92, 0.80)), t)
    t = np.where((N(rng, 256, 110) > 1.7)[..., None], np.array((0.74, 0.69, 0.57)) * (1 + 0.05 * N(rng, 256, 10))[..., None], t)
    salva(ER, t)
    t = col(PA) * (1 + 0.04 * N(rng, 256, 900) + 0.035 * N(rng, 256, 20) + rng.uniform(-0.04, 0.04, (256, 256)))[..., None]
    t[N(rng, 256, 5) > 2.1] *= 0.80
    salva(PA, t)
    salva(SC, col(SC) * (1 + 0.05 * N(rng, 256, 300) + 0.05 * N(rng, 256, 12) + rng.uniform(-0.05, 0.05, (256, 256)))[..., None])
    return out


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    pelle()
    scaletta()
    muretto()
    sol(True)
    madonna()
    sol(False)
    zp = float(terreno(*PUNTO))
    sposta = lambda v: [(x - PUNTO[0], y - PUNTO[1], z - zp) for x, y, z in v]
    for m in kit.parts:
        kit.parts[m][0][:] = sposta(kit.parts[m][0])
    scultura._COLL["v"][:] = sposta(scultura._COLL["v"])
    for m in sorted(kit.parts, key=lambda m: -len(kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("roca_", 1690, {MU: ("conci", 256, 9, 6, 0.12, 0.62, 0.10), PI: ("conci", 256, 7, 3, 0.05, 0.80, 0.05), ST: ("rumore", 128, 0.05, 0.006), AU: ("rumore", 64, 0.05, 0.0)})
    img.update(texture())
    scultura.vesti(ob, img)
    ob["lod1_min"] = 0.5
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}; il punto sta a quota {zp:.2f} m")
    g = [(x, y) for x, y in PIANTA]
    rel = lambda p: ";".join(f"{x - PUNTO[0]:.1f},{y - PUNTO[1]:.1f}" for x, y in p)
    if "sagome" in sys.argv:
        print("CLEAR", rel(g[::3]))
        print("SCAVO", rel(scultura.allarga(PICCOLA if roccia_area(PICCOLA) > 0 else PICCOLA[::-1], 1.4)))
    kit.save()


def roccia_area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))


if __name__ == "__main__":
    main()
