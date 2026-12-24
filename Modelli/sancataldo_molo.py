"""
Molo di Adriano a San Cataldo (Lecce), II secolo: il braccio di ponente del porto romano com'è oggi, settanta metri dal giardino al mare. Cortina di blocchi
squadrati a quattro filari, nucleo di conglomerato a vista coi solchi lunghi, le due catene di blocchi in fondo, i blocchi forati delle gru di carico, il resto della
bitta di marmo, i massi caduti davanti alla punta e la cortina di levante che continua sott'acqua.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/sancataldo_molo.blend --python Modelli/sancataldo_molo.py [-- bozza]
    blender -b Modelli/sancataldo_molo.blend --python Tools/blender_landmark.py -- esporta

Misure: rilievo in scala (pianta, due prospetti, tre sezioni) di uno studio del 2019, posato sulle foto aeree del 2016 e 2023. Fonti e stime: Tools/sorgenti/sancataldo_molo/LEGGIMI.md.
Unità: metri; x lungo il molo (verso il mare a destra di chi guarda la cortina di ponente), d verso chi guarda, z dal terreno nel punto del luogo.
Le forme lette sulla pianta restano nei punti della figura (u, v): X() e D() le portano in metri. Il molo segue il terreno del gioco: Tools/terreno_modello.py.
"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from casarano_casaranello import salva  # noqa: E402
from corigliano_torre_orologio import nebbia  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from kit import lathe  # noqa: E402

ID = "sancataldo_molo"
N, FILE = "scm_", "sancataldo_molo_"
CG, CB, LI, CM, ML, BO, BG, BN, PT, PS, PG, MA, SM, BU = (N + n for n in (
    "conglomerato", "conglomerato_bagnato", "malta_liscia", "cemento", "malta", "blocchi", "blocchi_grigi", "blocchi_scuri", "pietre", "pietre_grigie", "pietre_ocra", "marmo", "sommersi", "buio"))
kit.COLORS.update({
    CG: (0.725, 0.560, 0.450), CB: (0.560, 0.450, 0.335), LI: (0.785, 0.700, 0.600), CM: (0.745, 0.705, 0.635), ML: (0.690, 0.480, 0.365), BO: (0.735, 0.620, 0.455), BG: (0.735, 0.660, 0.545),
    BN: (0.500, 0.425, 0.315), PT: (0.800, 0.705, 0.575), PS: (0.700, 0.610, 0.490), PG: (0.720, 0.605, 0.460), MA: (0.850, 0.810, 0.730), SM: (0.330, 0.350, 0.265), BU: (0.130, 0.105, 0.080)})
kit.TILE.update({CG: 2.4, CB: 2.4, LI: 3.0, CM: 3.0, ML: 1.6, BO: 2.2, BG: 2.2, BN: 2.2, PT: 1.0, PS: 1.0, PG: 1.0, MA: 0.8, SM: 2.2, BU: 1.0})

K, U0, V0 = 18.73, 760.0, 300.0                            # punti al metro della figura e origine: il punto del luogo
X = lambda u: (u - U0) / K
D = lambda v: (v - V0) / K
LUOGO = (63.735, -73.766)                                  # il punto nel paese (x est, y nord) e la quota del terreno lì
QT, HEAD = 0.122, 48.7
COSTA = ((101.2, -125.6), (100.4, -111.4), (89.6, -99.2), (82.6, -75.2), (68.6, -27.3), (76.4, -1.3))      # terra a sinistra (towns/sancataldo.json)

# ---- pianta (punti della figura) --------------------------------------------------------------------------------------------------------------
EST = [(44, 292), (58, 292), (100, 285), (117, 281), (150, 277), (200, 268), (250, 260), (318, 250), (350, 244), (400, 232), (437, 225), (480, 216), (525, 208), (575, 198), (632, 187), (700, 174), (750, 165), (790, 158), (830, 152),
       (868, 145), (900, 138), (915, 133), (950, 125), (980, 122), (1010, 118), (1055, 114), (1076, 107), (1100, 113), (1121, 126), (1123, 156), (1128, 178), (1157, 197), (1166, 204), (1175, 228), (1186, 262), (1191, 294), (1206, 298),
       (1222, 291), (1242, 287), (1292, 288)]
OVEST = [(44, 452), (75, 484), (100, 481), (130, 476), (160, 473), (168, 462), (176, 445), (186, 430), (194, 422), (207, 427), (226, 430), (238, 421), (250, 428), (270, 438), (285, 452), (316, 450), (345, 447), (388, 444), (396, 461),
         (432, 457), (454, 454), (470, 453), (520, 447), (570, 442), (600, 439), (650, 434), (700, 427), (750, 420), (800, 416), (860, 411), (900, 407), (950, 403), (1000, 399), (1050, 394), (1100, 389), (1150, 386), (1180, 386),
         (1230, 387), (1292, 389)]
FILARE = 0.54                                              # altezza di un filare, misurata dallo studio
# giunti della cortina di ponente, filare per filare dal basso; None = vuoto (blocco mancante o rotto)
GIUNTI = [
    [455, 500, 545, 580, 632, 684, 716, 750, 800, 843, 866, 902, 941, 958, 1000, 1035, 1071, 1095, 1140, 1187, 1219, 1258, 1290],
    [455, 515, 560, 605, 643, 662, None, 679, 722, 760, 808, 852, 892, 930, 965, 1003, 1039, None, 1048, 1068, 1098, 1140, 1174, 1191, 1229, 1258, 1285],
    [604, None, 626, 643, 664, None, 681, 700, 722, 773, 818, 861, 880, None, 886, 897.5, 937, 972, 1019, 1039, None, 1051, 1061, 1078, None, 1086, 1093, 1136, 1181, 1217, 1253],
    [735, 795, 834, 875, 909, 943, 977, 1010, 1038, None, 1050, 1084.5, 1101, 1143, 1160, 1175.5, 1210, 1241.5]]
GIUNTI = [[u if u is None or u < 1100 else min(1290, 1100 + (u - 1100) * 1.16) for u in g] for g in GIUNTI]      # il prospetto fotografico in fondo è un poco stretto: rimesso sulla pianta
# quote del conglomerato per sezioni: u: [(0 = orlo di levante ... 1 = dietro la cortina di ponente, z)]
QUOTE = {
    460: [(0, 1.45), (.15, 1.70), (.45, 1.80), (.55, 1.74), (.9, 1.88), (1, 1.72)],
    550: [(0, 1.55), (.15, 2.00), (.4, 2.00), (.5, 1.90), (.85, 1.92), (1, 1.72)],
    690: [(0, 1.75), (.06, 1.95), (.2, 2.33), (.35, 2.15), (.52, 1.98), (.65, 1.98), (.84, 2.03), (.94, 1.72), (1, 1.52)],
    732: [(0, 1.45), (.06, 1.80), (.2, 2.20), (.35, 2.12), (.5, 1.98), (.8, 2.06), (.94, 1.90), (1, 1.80)],
    765: [(0, 0.95), (.05, 1.30), (.15, 2.00), (.3, 2.12), (.5, 1.98), (.8, 2.08), (1, 2.07)],
    820: [(0, 1.45), (.08, 1.95), (.3, 2.15), (.45, 2.02), (.7, 2.10), (1, 2.08)],
    950: [(0, 1.80), (.08, 2.10), (.3, 2.20), (.45, 2.02), (.6, 2.10), (1, 2.08)],
    1040: [(0, 2.00), (.1, 2.18), (.4, 2.17), (.5, 2.04), (.6, 2.12), (1, 2.08)],
    1115: [(0, 1.88), (.1, 2.10), (.4, 2.12), (.55, 2.02), (.7, 2.06), (1, 2.08)],
    1160: [(0, 1.92), (.3, 2.10), (.45, 2.02), (.6, 2.06), (1, 2.08)],
    1192: [(0, 2.00), (.3, 2.10), (1, 2.08)],
    1206: [(0, 2.05), (.2, 2.35), (.5, 2.45), (.85, 2.50), (1, 2.18)],
    1245: [(0, 2.15), (.15, 2.36), (.46, 2.42), (.54, 2.64), (.9, 2.68), (1, 2.35)],
    1292: [(0, 2.05), (.15, 2.28), (.46, 2.32), (.54, 2.60), (.9, 2.60), (1, 2.25)]}
# solchi e fasce di malta liscia: punti, mezza larghezza, profondità ai due capi
FASCE = [([(60, 370), (400, 303)], 6, .07, .07), ([(50, 405), (400, 338)], 6, .07, .07), ([(400, 320), (470, 318), (560, 309), (650, 301), (742, 288)], 14, .04, .04),
         ([(790, 266), (850, 258), (910, 262), (960, 262), (1000, 255), (1040, 249), (1100, 250)], 12, .05, .05), ([(612, 312), (610, 345), (597, 365), (603, 402)], 6, .14, .14),
         ([(1026, 332), (1060, 313), (1085, 292), (1105, 275), (1150, 262)], 8, .50, .10)]
SOLETTA = [(742, 288), (818, 282), (822, 380), (752, 382)]
# blocchi delle catene e del bordo di levante: quattro angoli in pianta, cima, piede
CATENE = [([(1010, 150), (1027, 146), (1033, 183), (1016, 185)], 2.16), ([(1016, 186), (1033, 184), (1040, 207), (1022, 213)], 2.16), ([(1014, 218), (1052, 208), (1055, 226), (1018, 234)], 2.14), ([(1053, 208), (1100, 195), (1106, 210), (1059, 227)], 2.10),
          ([(1102, 195), (1155, 180), (1158, 196), (1108, 210)], 2.12), ([(1024, 235), (1042, 231), (1044, 243), (1028, 245)], 2.10), ([(1029, 256), (1049, 255), (1050, 271), (1032, 272)], 2.10), ([(1026, 276), (1045, 278), (1052, 290), (1030, 293)], 2.06),
          ([(1053, 272), (1074, 268), (1086, 273), (1056, 290)], 2.02), ([(1031, 296), (1052, 293), (1054, 304), (1034, 306)], 2.04), ([(1036, 307), (1053, 305), (1052, 314), (1040, 317)], 1.96), ([(1040, 332), (1055, 331), (1059, 357), (1044, 358)], 2.14),
          ([(1042, 360), (1078, 358), (1079, 373), (1042, 376)], 2.14), ([(1080, 352), (1095, 352), (1099, 372), (1081, 374)], 2.13), ([(1121, 158), (1152, 151), (1157, 168), (1126, 176)], 1.94), ([(1155, 160), (1162, 165), (1168, 190), (1159, 192)], 1.72),
          ([(1133, 204), (1151, 201), (1156, 220), (1138, 226)], 2.10), ([(1155, 278), (1170, 266), (1181, 268), (1182, 295), (1160, 295)], 2.12), ([(1160, 297), (1194, 297), (1195, 315), (1175, 317)], 2.12), ([(1157, 302), (1174, 318), (1184, 328), (1166, 335)], 2.10),
          ([(1168, 336), (1186, 330), (1189, 345), (1176, 352)], 2.18), ([(1147, 338), (1165, 337), (1167, 366), (1150, 367)], 2.13), ([(1179, 352), (1191, 350), (1192, 366), (1180, 366)], 2.12), ([(1128, 285), (1146, 274), (1149, 280), (1135, 287)], 2.05)]
PUNTA = [([(1178, 202), (1187, 201), (1189, 213), (1181, 214)], 1.68), ([(1181, 215), (1188, 214), (1196, 248), (1186, 252)], 1.66), ([(1190, 214), (1200, 212), (1207, 240), (1197, 243)], 1.64), ([(1197, 244), (1207, 242), (1212, 258), (1201, 261)], 1.64),
         ([(1201, 262), (1212, 259), (1217, 278), (1205, 281)], 1.62), ([(1204, 282), (1216, 279), (1221, 289), (1206, 296)], 1.64), ([(1187, 256), (1197, 262), (1204, 292), (1193, 295)], 1.68), ([(1158, 170), (1172, 192), (1180, 200), (1168, 203)], 1.66)]
LEVANTE = [([(436, 212), (443, 205), (478, 199), (484, 214), (438, 224)], .92, -.3), ([(463, 200), (521, 190), (524, 200), (466, 210)], .46, -.4), ([(484, 204), (521, 199), (520, 208), (486, 214)], .95, .4), ([(631, 170), (647, 168), (650, 181), (632, 186)], .56, -.4),
           ([(649, 168), (703, 156), (706, 171), (651, 181)], .54, -.4), ([(705, 153), (723, 150), (727, 168), (708, 171)], .58, -.4), ([(725, 151), (749, 148), (751, 163), (728, 168)], .55, -.4), ([(751, 149), (773, 136), (780, 151), (752, 164)], .98, .45),
           ([(752, 150), (775, 146), (777, 160), (754, 164)], .48, -.4), ([(778, 140), (805, 138), (806, 155), (790, 158)], 1.02, .5), ([(778, 142), (806, 136), (808, 152), (782, 158)], .52, -.4), ([(789, 141), (804, 139), (805, 153), (791, 155)], 1.52, 1.0),
           ([(808, 136), (828, 134), (830, 150), (812, 153)], .56, -.4), ([(834, 130), (865, 126), (867, 142), (838, 146)], .55, -.4), ([(868, 126), (893, 120), (895, 137), (870, 142)], .57, -.4), ([(897, 122), (912, 122), (914, 131), (898, 136)], .52, -.4),
           ([(980, 116), (1001, 112), (1003, 122), (981, 127)], 1.05, .5), ([(981, 114), (1002, 110), (1004, 122), (982, 126)], .53, -.4), ([(1018, 114), (1037, 111), (1038, 122), (1020, 124)], 1.55, 1.02), ([(1017, 112), (1040, 108), (1041, 121), (1019, 124)], 1.05, .5),
           ([(1038, 112), (1057, 109), (1058, 120), (1040, 122)], 1.57, 1.04), ([(1041, 108), (1066, 104), (1067, 118), (1042, 121)], 1.07, .5), ([(1016, 111), (1066, 102), (1068, 116), (1018, 124)], .54, -.4), ([(1058, 107), (1067, 105), (1069, 118), (1060, 119)], 1.50, 1.05)]
# caduti sulla sabbia e in mare: massi di conglomerato (quanto escono dalla sabbia) e blocchi
MASSI = [([(1179, 130), (1230, 120), (1226, 165), (1206, 192)], .85), ([(1222, 192), (1230, 172), (1250, 170), (1256, 188), (1243, 218), (1226, 212)], 1.05), ([(1258, 132), (1281, 120), (1289, 136), (1285, 153)], .55),
         ([(1277, 170), (1310, 180), (1319, 197), (1302, 212), (1268, 208)], .95), ([(1216, 255), (1232, 253), (1234, 268), (1220, 275)], .50)]
SPARSI = [[(836, 78), (843, 60), (867, 71), (860, 85)], [(827, 85), (843, 85), (838, 109), (826, 102)], [(843, 97), (886, 90), (887, 99), (844, 107)], [(812, 111), (829, 113), (827, 126), (812, 125)], [(837, 117), (866, 105), (869, 117), (840, 128)],
          [(894, 53), (910, 53), (912, 89), (896, 92)], [(926, 78), (956, 74), (959, 89), (928, 95)], [(950, 36), (961, 28), (976, 43), (970, 50)], [(974, 59), (1008, 65), (1006, 84), (973, 80)], [(1028, 48), (1046, 55), (1045, 60), (1027, 54)],
          [(1016, 82), (1032, 76), (1038, 96), (1021, 99)], [(1034, 76), (1097, 61), (1103, 79), (1065, 93), (1039, 96)], [(1099, 50), (1117, 46), (1132, 100), (1114, 107)], [(1124, 54), (1172, 40), (1177, 59), (1129, 75)], [(1132, 78), (1182, 62), (1185, 82), (1138, 98)]]
_somm = [((608, 22), (631, 18), (631, 30), (609, 32)), ((633, 20), (655, 19), (655, 28), (633, 30)), ((656, 18), (680, 15), (680, 27), (657, 28)), ((683, 20), (700, 20), (700, 29), (683, 29)), ((701, 20), (718, 19), (718, 29), (701, 29)),
         ((719, 18), (729, 19), (726, 36), (718, 36)), ((731, 18), (760, 16), (760, 26), (731, 27)), ((761, 15), (793, 16), (792, 25), (761, 26)), ((796, 16), (829, 20), (829, 29), (794, 25)), ((830, 20), (854, 20), (854, 30), (830, 28)),
         ((856, 21), (886, 22), (885, 31), (856, 30)), ((888, 22), (908, 21), (908, 31), (888, 31)), ((910, 22), (935, 22), (934, 32), (910, 32)), ((936, 23), (958, 23), (957, 32), (936, 31)), ((960, 24), (990, 25), (989, 33), (960, 31)),
         ((991, 25), (1004, 25), (1003, 33), (991, 33)), ((1006, 24), (1017, 24), (1017, 33), (1006, 33)), ((1019, 24), (1046, 27), (1045, 35), (1019, 33)), ((1024, 36), (1050, 37), (1050, 46), (1025, 45)), ((1047, 26), (1076, 29), (1075, 39), (1047, 35)),
         ((1078, 29), (1118, 34), (1119, 44), (1077, 39)), ((1120, 34), (1137, 36), (1137, 48), (1121, 44)), ((1138, 36), (1167, 39), (1165, 49), (1138, 49)), ((1173, 39), (1199, 42), (1198, 53), (1171, 51)), ((1220, 43), (1246, 49), (1244, 57), (1217, 55)),
         ((1321, 66), (1345, 78), (1339, 86), (1315, 75))]
SOMMERSI = [[(1224 + (u - 632) * 1.925, 53 + (v - 30) * 1.93) for u, v in q] for q in _somm]      # dall'altra figura dello studio, in scala più piccola

# ---- terreno e sabbia del gioco ----------------------------------------------------------------------------------------------------------------
_T = json.load(open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", ID, "terreno.json"), encoding="utf-8"))


def in_paese(x, d):
    a = math.radians(HEAD)
    return x * math.cos(a) - d * math.sin(a), -x * math.sin(a) - d * math.cos(a)


def suolo(x, d):
    """quota del terreno del gioco (stessi triangoli di Rilievo.cs), in metri dal punto del luogo."""
    e, n = in_paese(x, d)
    gx, gz = _T["punto"][0] + e / _T["passo"], _T["punto"][1] + n / _T["passo"]
    i, j = max(0, min(4, int(gx))), max(0, min(4, int(gz)))
    u, v, q = min(1, max(0, gx - i)), min(1, max(0, gz - j)), _T["quote"]
    a, b, c, e = q[j][i], q[j][i + 1], q[j + 1][i], q[j + 1][i + 1]
    return a + (b - a) * u + (e - b) * v if u >= v else a + (e - c) * u + (c - a) * v


def sabbia(x, d):
    """quota della spiaggia (Spiagge.cs, dentro i paesi) o del terreno, e metri dalla linea di costa (positivi in mare)."""
    e, n = in_paese(x, d)
    p = (e + LUOGO[0], n + LUOGO[1])
    m = (1e9, 0)
    for a, b in zip(COSTA, COSTA[1:]):
        l = (b[0] - a[0], b[1] - a[1])
        t = max(0, min(1, ((p[0] - a[0]) * l[0] + (p[1] - a[1]) * l[1]) / (l[0] ** 2 + l[1] ** 2)))
        q = (p[0] - a[0] - t * l[0], p[1] - a[1] - t * l[1])
        m = min(m, (math.hypot(*q), 1 if l[0] * q[1] - l[1] * q[0] < 0 else -1))
    m = m[0] * m[1]
    if m < -9:
        return suolo(x, d), m
    giu = float(np.interp(m + 0.5, (-14, -6, -1, 3, 7, 11, 18, 28, 40, 52, 61), (.30, .24, .06, -.22, -.60, -.92, -1.2, -1.55, -2.1, -2.7, -3.35)))
    return (suolo(x, d) if m < 0 else -QT) + giu + 0.03, m


# ---- forme -------------------------------------------------------------------------------------------------------------------------------------
def onde(x, y, s):
    """rumore morbido, circa da -1 a 1."""
    return (math.sin(1.7 * x + 2.3 * y + s) + math.sin(1.1 * y - 2.9 * x + 2.1 * s) + .6 * math.sin(3.7 * x + 3.1 * y + 3.3 * s) + .4 * math.sin(6.1 * x - 5.3 * y + 1.7 * s)) / 2.4


def ritaglio(l, u):
    return float(np.interp(u, [p[0] for p in l], [p[1] for p in l]))


def chiuso(mat, v, f):
    """pezzo da lontano: solido chiuso, girato in fuori dal suo volume."""
    c = np.mean(v, axis=0)
    w = [np.array(p) - c for p in v]
    vol = sum(float(np.dot(w[q[0]], np.cross(w[q[i]], w[q[i + 1]]))) for q in f for i in range(1, len(q) - 1))
    scultura._LONTANO.append((mat, [tuple(p) for p in v], f if vol > 0 else [q[::-1] for q in f]))


SCATOLA = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]


def blocco(mat, mappa, lx, lz, ld, seme, r=0.06, g=0.016, passo=0.45, lontano=True, urto=False):
    """concio consumato: scatola con gli spigoli tondi e le facce mosse. mappa(a, b, c) porta dalle misure del blocco (centrate, b dal basso) a (x, z, d)."""
    r = min(r, lx * .3, lz * .3, ld * .3)
    assi = []
    for h in (lx, lz, ld):
        n = max(1, round((h - 2 * r) / passo))
        assi.append([-h / 2] + [-h / 2 + r + (h - 2 * r) * i / n for i in range(n + 1)] + [h / 2])
    n = [len(a) - 1 for a in assi]
    idx, v, f = {}, [], []

    def punto(*k):
        if k not in idx:
            p = [assi[i][k[i]] for i in range(3)]
            q = [max(-h / 2 + r, min(h / 2 - r, c)) for c, h in zip(p, (lx, lz, ld))]
            w = [a - b for a, b in zip(p, q)]
            m = math.sqrt(sum(c * c for c in w)) or 1
            e = r + g * onde(p[0] * 2.1 + p[2] * 1.3, p[1] * 2.6 - p[2] * 1.7, seme)
            a, b, c = (q[i] + w[i] / m * e for i in range(3))
            idx[k] = len(v)
            v.append(kit.P(*mappa(a, b + lz / 2, c)))
        return idx[k]

    for t in range(3):
        i, j = [k for k in range(3) if k != t]
        for lato in (0, n[t]):
            for a in range(n[i]):
                for b in range(n[j]):
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        k = [0, 0, 0]
                        k[t], k[i], k[j] = lato, a + da, b + db
                        q.append(punto(*k))
                    f.append(q if (lato > 0) == (t != 1) else q[::-1])
    kit.add(mat, v, f)
    w = [kit.P(*mappa(a, b, c)) for c in (-ld / 2, ld / 2) for b in (0, lz) for a in (-lx / 2, lx / 2)]
    if lontano:
        chiuso(mat, w, SCATOLA)
    if urto:
        solo_urto(lambda: kit.add(mat, w, SCATOLA))


def su_pianta(quad, z0, z1, pend=(0.0, 0.0)):
    """mappa di un blocco dato dai quattro (o più: si prende il quadrilatero più largo) angoli in pianta."""
    q = [(X(u), D(v)) for u, v in quad]
    if len(q) > 4:                                         # cinque o sei angoli: rettangolo sull'asse più lungo
        c = np.mean(q, axis=0)
        w = np.array(q) - c
        e = np.linalg.svd(w)[2]
        l = w @ e.T
        a, b = (l.max(0) + l.min(0)) / 2, (l.max(0) - l.min(0)) / 2 * .86
        q = [tuple(c + (a + b * np.array(s)) @ e) for s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lx, ld = (math.dist(q[0], q[1]) + math.dist(q[3], q[2])) / 2, (math.dist(q[1], q[2]) + math.dist(q[0], q[3])) / 2

    def mappa(a, b, c):
        s, t = a / lx + .5, c / ld + .5
        p = [(q[0][k] * (1 - s) + q[1][k] * s) * (1 - t) + (q[3][k] * (1 - s) + q[2][k] * s) * t for k in (0, 1)]
        return p[0], z0 + b + pend[0] * a + pend[1] * c, p[1]
    return mappa, lx, z1 - z0, ld


_f = (1 + math.sqrt(5)) / 2
ICO = np.array([(-1, _f, 0), (1, _f, 0), (-1, -_f, 0), (1, -_f, 0), (0, -1, _f), (0, 1, _f), (0, -1, -_f), (0, 1, -_f), (_f, 0, -1), (_f, 0, 1), (-_f, 0, -1), (-_f, 0, 1)]) / math.hypot(1, _f)
ICO_F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]


def pietra(rng, mat, x, z, d, r, piatta=0.72):
    """sasso del conglomerato, a facce vive."""
    m = np.linalg.qr(rng.normal(size=(3, 3)))[0] * rng.uniform((.85, .70, .65), (1.25, 1.05, 1.0))
    v = (ICO * rng.uniform(.90, 1.06, (12, 1))) @ m.T * r
    kit.add(mat, [kit.P(x + a, z + c * piatta, d + b) for a, b, c in v], ICO_F)


# ---- conglomerato --------------------------------------------------------------------------------------------------------------------------------
orlo_est = lambda u: ritaglio(EST, u)


def orlo_ovest(u):
    """dove finisce il conglomerato: dietro i blocchi della cortina, o a filo dove mancano."""
    fuori = 3 if u < 446 else 16 if u < 1262 else 16 - 6 * min(1, (u - 1262) / 8)
    return ritaglio(OVEST, u) - fuori * min(1, max(0, (u - 380) / 10))


def lontananza(u, v, l):
    """distanza dalla spezzata e posizione lungo di lei, 0-1."""
    m, k = (1e9, 0), len(l) - 1
    for i, (a, b) in enumerate(zip(l, l[1:])):
        e = (b[0] - a[0], b[1] - a[1])
        t = max(0, min(1, ((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e[0] ** 2 + e[1] ** 2)))
        m = min(m, (math.hypot(u - a[0] - t * e[0], v - a[1] - t * e[1]), (i + t) / k))
    return m


def in_soletta(u, v):
    return 742 + (v - 288) * .11 < u < 818 + (v - 282) * .04 and 288 - (u - 742) * .08 < v < 382 - (u - 752) * .03


def terra_di(u, v):
    """materiale e scavo di un punto della superficie."""
    if in_soletta(u, v):
        return CM, 0.0
    for l, w, a, b in FASCE:
        m, t = lontananza(u, v, l)
        if m < w * 2.2:
            return (LI if m < w * 1.05 else CG), (a + (b - a) * t) * max(0, min(1, (2.1 * w - m) / (1.3 * w)))
    return CG, 0.0


def fasce():
    """malta liscia dei solchi e soletta di cemento: strisce dall'orlo irregolare, un velo sopra il conglomerato."""
    for i, (l, w, _, _) in enumerate(FASCE):
        pl = [l[0]]
        for a, b in zip(l, l[1:]):
            n = max(1, round(math.dist(a, b) / 9))
            pl += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
        v, n = [], len(pl)
        for k, (u, q) in enumerate(pl):
            a, b = pl[max(0, k - 1)], pl[min(n - 1, k + 1)]
            e = (b[0] - a[0], b[1] - a[1])
            m = math.hypot(*e)
            fine = min(1, .25 + min(k, n - 1 - k) / 2.5)
            for j in range(-3, 4):
                o = w * j / 3 * fine * (1 + (.28 * onde(k * .8, j * .3, 3.0 + i) if abs(j) == 3 else 0))
                uu, vv = u - e[1] / m * o, q + e[0] / m * o
                v.append(kit.P(X(uu), cima(uu, vv) + (.035 if abs(j) < 3 else -.03), D(vv)))
        kit.add(LI, v, [[k * 7 + j, k * 7 + j + 1, k * 7 + 8 + j, k * 7 + 7 + j] for k in range(n - 1) for j in range(6)])
    v, m, n = [], 8, 9
    for i in range(m + 1):
        for j in range(n + 1):
            s, t = i / m, j / n
            u, q = ((SOLETTA[0][c] * (1 - s) + SOLETTA[1][c] * s) * (1 - t) + (SOLETTA[3][c] * (1 - s) + SOLETTA[2][c] * s) * t for c in (0, 1))
            bordo = i in (0, m) or j in (0, n)
            v.append(kit.P(X(u) + (.05 * onde(q * .2, 0, 2.0) if bordo else 0), cima(u, q) + (-.05 if bordo else .045), D(q) + (.05 * onde(u * .2, 0, 6.0) if bordo else 0)))
    kit.add(CM, v, [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(m) for j in range(n)])


_us = sorted(QUOTE)


def quota(u, w, mosso=True):
    """cima del conglomerato: u lungo il molo, w da 0 (levante) a 1 (ponente)."""
    p = lambda k: float(np.interp(w, [a for a, _ in QUOTE[k]], [b for _, b in QUOTE[k]]))
    i = max(0, min(len(_us) - 2, int(np.searchsorted(_us, u)) - 1))
    t = max(0, min(1, (u - _us[i]) / (_us[i + 1] - _us[i])))
    h = p(_us[i]) * (1 - t) + p(_us[i + 1]) * t
    a, b = orlo_est(u), orlo_ovest(u)
    v = a + (b - a) * w
    if u < 460:                                            # verso il giardino il molo affonda nel terreno: da lì si sale a piedi
        k = max(0, min(1, (u - 140) / 320))
        h = (suolo(X(u), D(v)) + .09) * (1 - k) + h * k
        if u < 235:
            h -= .16 * max(0, 1 - min(w, 1 - w) / .10)
    g, giu = terra_di(u, v)
    return h - giu + (.35 if g != CG else 1) * (0.055 * onde(X(u) * 1.6, D(v) * 1.6, 2.0) + .025 * onde(X(u) * 4.3, D(v) * 4.3, 5.0) if mosso else 0)


def cima(u, v):
    a, b = orlo_est(u), orlo_ovest(u)
    return quota(u, max(0, min(1, (v - a) / (b - a))))


def massa(us, m, mosso, mat=None, giu=(-.9, 4)):
    """il nucleo: superficie, orli verticali e fondo, tutto chiuso. mat = un materiale solo (collisioni)."""
    v, f, dove = [], [], []
    righe = []
    for u in us:
        a, b = orlo_est(u), orlo_ovest(u)
        if mosso:
            a += 2.2 * onde(X(u) * 2.6, 0, 3.0)
            b += (2.2 if u < 446 or u > 1246 else .6) * onde(X(u) * 2.9, 9, 4.0)
        r = []
        n = giu[1]
        for k in range(n):                                 # orlo di levante, dal basso
            t = k / n
            h = quota(u, 0, mosso)
            s = (.10 * onde(X(u) * 2.4, t * 5, 7.0) + .10 * math.sin(math.pi * t) - (.22 if u > 1195 else .05) * (1 - t)) if mosso else 0
            r.append((X(u), giu[0] + (h - .10 - giu[0]) * t, D(a) - s))
        for k in range(m + 1):
            w = k / m
            r.append((X(u), quota(u, w, mosso) - (.09 if mosso and k in (0, m) and (k == 0 or u < 735 or u > 1238) else 0), D(a + (b - a) * w)))
        for k in range(n - 1, -1, -1):
            t = k / n
            h = quota(u, 1, mosso)
            s = (.08 * onde(X(u) * 2.2, t * 5, 9.0) - .05) if mosso and (u < 446 or u > 1246) else 0
            r.append((X(u), giu[0] + (h - .10 - giu[0]) * t, D(b) + s))
        righe.append(r)
    c = len(righe[0])
    if mosso:                                              # la testa verso il mare: frastagliata
        for k, p in enumerate(righe[-1]):
            righe[-1][k] = (p[0] + .13 * onde(p[2] * 2.7, p[1] * 2.9, 1.0) - .22 * max(0, 1 - max(0, p[1]) / .8), p[1], p[2])
    for r in righe:
        v += [kit.P(*p) for p in r]
    for i in range(len(us) - 1):
        for k in range(c):
            j = (k + 1) % c
            q = [i * c + k, (i + 1) * c + k, (i + 1) * c + j, i * c + j]
            um, su = (us[i] + us[i + 1]) / 2, giu[1] <= k < giu[1] + m
            if mat:
                g = mat
            elif su:
                g = CG
            else:
                g = CB if um > 950 and (k < 1 or k >= c - 2) else CG
            f.append(q)
            dove.append(g)
    f += [list(range(c))[::-1], [(len(us) - 1) * c + k for k in range(c)]]
    dove += [mat or CG, mat or CG]
    return v, f, dove


def nucleo():
    us = [44 + 6.5 * i for i in range(192)] + [1292]
    v, f, dove = massa(us, 44, True)
    kit.parts.setdefault(CG, ([], []))
    for g in dict.fromkeys(dove):                          # punti doppi fra un materiale e l'altro: si risaldano in kit.build
        qui = [q for q, k in zip(f, dove) if k == g]
        usati = sorted({i for q in qui for i in q})
        nuovo = {i: n for n, i in enumerate(usati)}
        kit.add(g, [v[i] for i in usati], [[nuovo[i] for i in q] for q in qui])
    w, h, dove = massa([44, 100, 140] + [180 + 40 * i for i in range(27)] + [1250, 1264, 1272, 1292], 6, False, CG, (-.9, 1))
    solo_urto(lambda: kit.add(CG, w, h))


def pietre():
    """i sassi che escono dalla malta: sparsi sopra, fitti e più grossi sugli orli rotti."""
    rng = np.random.default_rng(1932)
    scegli = lambda: (PT, PT, PT, PS, PS, PG)[int(rng.integers(6))]
    n = 0
    while n < 1250:
        u, w = float(rng.uniform(150, 1285)), float(rng.uniform(.02, .98))
        a, b = orlo_est(u), orlo_ovest(u)
        v = a + (b - a) * w
        if rng.uniform() > (b - a) / 290 or terra_di(u, v)[0] != CG or any(scultura._dentro((u, v), q) for q, *_ in CATENE):
            continue
        r = min(.24, .065 * math.exp(abs(float(rng.normal(0, .55)))))
        pietra(rng, scegli(), X(u), quota(u, w) - r * .22, D(v), r, .62)
        n += 1

    def parete(n, dove, r0, r1):
        for _ in range(n):
            x, z, d = dove()
            r = float(rng.uniform(r0, r1)) * (.70 + .65 * float(rng.uniform()) ** 2)
            pietra(rng, CB if z < .55 and x > 12 and rng.uniform() < .7 else scegli(), x, z, d, r, .9)      # in basso, verso il mare, sono bagnate

    def orlo(lato, u0, u1, z0=lambda u: 0.0):
        def f():
            u = float(rng.uniform(u0, u1))
            alto = quota(u, 0 if lato < 0 else 1)
            t = float(rng.uniform(0, 1))
            basso = max(z0(u), suolo(X(u), D(300)) - .1)
            return X(u), basso + max(0, alto - basso - .02) * t, D(orlo_est(u) if lato < 0 else orlo_ovest(u)) - lato * -.02
        return f
    parete(780, orlo(-1, 250, 1121), .08, .17)
    parete(110, orlo(1, 200, 452), .07, .16)
    parete(110, orlo(1, 452, 604, lambda u: 1.06), .07, .15)
    parete(50, orlo(1, 604, 735, lambda u: 1.56), .06, .12)
    parete(90, orlo(1, 1264, 1290, lambda u: 1.10), .10, .22)
    parete(60, orlo(1, 1200, 1264, lambda u: 2.12), .09, .18)
    parete(170, orlo(-1, 1198, 1292), .11, .24)

    def testa():
        v = float(rng.uniform(288, 386))
        z = float(rng.uniform(-.2, quota(1290, max(0, min(1, (v - 288) / 91))) - .06))
        return X(1291) + .02 - .22 * max(0, 1 - max(0, z) / .8), z, D(v)
    parete(340, testa, .11, .25)


# ---- blocchi -----------------------------------------------------------------------------------------------------------------------------------
def rientro(filare, u):
    """quanto sta indietro la faccia di un filare rispetto al più basso."""
    return (0.0, .30 if u < 604 else .13, .20, .26)[filare]


def cortina():
    rnd = random.Random(54)
    linea = lambda u: D(ritaglio(OVEST, u))
    for c, giunti in enumerate(GIUNTI):
        for a, b in zip(giunti, giunti[1:]):
            if a is None or b is None:
                continue
            um, prof = (a + b) / 2, .86 if (c == 3 or (c == 2 and a < 735) or (c == 1 and a < 604)) else .70
            off = -rientro(c, um) + rnd.uniform(-.035, .025)
            z0 = c * FILARE + rnd.uniform(-.006, .006) - (.35 if c == 0 else 0)
            lz = FILARE - .022 + (.35 if c == 0 else 0)
            lx = (b - a) / K - rnd.uniform(.018, .045)
            mat = rnd.choice((BN, BN, BO)) if c == 0 else rnd.choice((BO, BO, BG)) if c < 3 else rnd.choice((BO, BG, BG))
            r = rnd.uniform(.05, .10)
            gira = rnd.uniform(-.012, .012)
            blocco(mat, lambda s, z, k, um=um, off=off, z0=z0, prof=prof, gira=gira: (X(um) + s, z0 + z, linea(um + s * K) + off - prof / 2 + k + gira * s), lx, lz, prof, rnd.uniform(0, 99), r, rnd.uniform(.018, .036), .36)
    # la malta rosata nei giunti, un poco dietro le facce
    for c, a, b in ((0, 462, 1286), (1, 464, 660), (1, 683, 1036), (1, 1052, 1286), (2, 632, 661), (2, 686, 876), (2, 891, 1035), (2, 1056, 1074), (2, 1089, 1268), (3, 744, 1033), (3, 1055, 1256)):
        us = np.linspace(a, b, max(2, round((b - a) / 14)))
        sezione(ML, us, lambda u, c=c: linea(u) - rientro(c, u) - .075, .45, c * FILARE - (.4 if c == 0 else .06), (c + 1) * FILARE - .035)
    for c, (a, b) in enumerate(((456, 1290), (456, 1290), (606, 1276), (737, 1262))):
        solo_urto(lambda a=a, b=b, c=c: sezione(ML, np.linspace(a, b, max(2, round((b - a) / 90))), lambda u: linea(u) - rientro(c, u), .8, c * FILARE - (.4 if c == 0 else .05), (c + 1) * FILARE))
    m, lx, lz, ld = su_pianta([(1036, 379), (1052, 378), (1052, 391), (1036, 392)], 3 * FILARE - .05, 2.10)      # la toppa di conglomerato nel filare alto
    blocco(CG, m, lx, lz, ld, 4.0, .08, .05, .3)


def sezione(mat, us, filo, prof, z0, z1):
    """muro basso che segue la linea della cortina."""
    v = [kit.P(X(u), z, filo(u) - k) for u in us for z, k in ((z0, 0), (z1, 0), (z1, prof), (z0, prof))]
    n = len(us)
    kit.add(mat, v, [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(n - 1) for k in range(4)] + [[3, 2, 1, 0], [n * 4 - 4 + k for k in range(4)]])


def forato(u, v, giro, lx, ld, z0, z1, r=.165, rotto=()):
    """blocco sporgente col foro verticale per l'ormeggio; rotto = spicchi caduti."""
    n, c, s = 20, math.cos(giro), math.sin(giro)
    P = lambda a, z, b: kit.P(X(u) + a * c - b * s, z, D(v) + a * s + b * c)
    fuori = []
    for k in range(n):
        t = 2 * math.pi * (k + .5) / n
        q = min(lx / 2 / max(1e-6, abs(math.cos(t))), ld / 2 / max(1e-6, abs(math.sin(t))), math.hypot(lx, ld) / 2 * .90)
        fuori.append((q * math.cos(t), q * math.sin(t)))
    dentro = [(r * math.cos(2 * math.pi * (k + .5) / n), r * math.sin(2 * math.pi * (k + .5) / n)) for k in range(n)]
    f = []
    vv = [P(a * .955, z1, b * .955) for a, b in fuori] + [P(a, z1 - .04, b) for a, b in fuori] + [P(a, z0, b) for a, b in fuori] + [P(a, z1 - .015, b) for a, b in dentro] + [P(a, z0, b) for a, b in dentro]
    for k in range(n):
        j = (k + 1) % n
        if k in rotto:
            continue
        f += [[k, j, n + j, n + k], [n + k, n + j, 2 * n + j, 2 * n + k], [3 * n + k, 3 * n + j, j, k], [4 * n + k, 4 * n + j, 3 * n + j, 3 * n + k], [2 * n + k, 2 * n + j, 4 * n + j, 4 * n + k]]
        for q, w in ((k, (k - 1) % n), (j, j)):            # dove lo spicchio vicino è caduto si chiude la rottura
            if w in rotto:
                f.append([3 * n + q, q, n + q, 2 * n + q, 4 * n + q])
    kit.add(BO, vv, f)
    if not rotto:
        kit.add(BU, [P(a, z1 - .30, b) for a, b in dentro], [list(range(n))])
    chiuso(BO, [P(a, z, b) for b in (-ld / 2, ld / 2) for z in (z0, z1) for a in (-lx / 2, lx / 2)], SCATOLA)


def catene():
    rnd = random.Random(33)
    for q, z in CATENE:
        m, lx, lz, ld = su_pianta(q, z - .62, z, (rnd.uniform(-.012, .012), rnd.uniform(-.012, .012)))
        blocco(rnd.choice((BO, BO, BG)), m, lx, lz, ld, rnd.uniform(0, 99), .045, .018)
    for q, z in PUNTA:                                     # la testata arretrata: due filari a vista e il piede
        for k in range(3):
            m, lx, lz, ld = su_pianta(q, z - .54 * (k + 1) + .012 - (.3 if k == 2 else 0), z - .54 * k)
            blocco((BO, BN, BN)[k], (lambda a, b, c, m=m, s=(0, -.12, .05)[k]: (m(a, b, c)[0] + s, *m(a, b, c)[1:])), lx, lz, ld, rnd.uniform(0, 99), .06, .024, urto=k == 0)
    for q, z1, z0 in LEVANTE:
        m, lx, lz, ld = su_pianta(q, z0, z1)
        blocco(BN if z0 < 0 else rnd.choice((BO, BG)), m, lx - .02, lz, ld, rnd.uniform(0, 99), .065, .024, urto=True)


def dettagli():
    forato(445.5, 462.5, math.radians(-6), .95, .58, -.35, .47, rotto=(2, 3, 4, 5, 6))       # il primo, spostato e rotto
    forato(694, 432, math.radians(-7), .98, .74, -.35, .46)
    for u in (922, 1090):                                  # degli altri due resta la radice
        m, lx, lz, ld = su_pianta([(u - 10, ritaglio(OVEST, u) - 6), (u + 10, ritaglio(OVEST, u) - 7), (u + 9, ritaglio(OVEST, u) + 2), (u - 10, ritaglio(OVEST, u) + 3)], -.35, .44)
        blocco(BN, m, lx, lz, ld, u, .09, .05)
    solo_urto(lambda: [kit.box(BO, X(u) - .45, X(u) + .45, -.35, .46, D(v) - .30, D(v) + .30) for u, v in ((445.5, 462.5), (694, 432))])
    lathe(MA, X(1173), D(354), 2.02, [(0, .24), (.10, .235), (.16, .205), (.30, .19), (.37, .20), (.40, .15), (.385, .04), (.385, 0)], seg=14)       # bitta di marmo, rotta in cima
    for u, v, r, z in ((1163, 241, .70, 2.05), (742, 253, .52, 2.13)):      # due impronte tonde
        n = 24
        w = [kit.P(X(u) + q * math.cos(2 * math.pi * k / n), zz, D(v) + q * math.sin(2 * math.pi * k / n)) for q, zz in ((r, z - .4), (r, z), (r - .05, z + .025)) for k in range(n)]
        kit.add(LI, w, [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in (0, 1) for k in range(n)] + [[2 * n + k for k in range(n)], [k for k in range(n)][::-1]])


def caduti():
    rnd, rng = random.Random(7), np.random.default_rng(77)
    for i, (q, h) in enumerate(MASSI):
        u, v = np.mean(q, axis=0)
        q = [(u + (a - u) * 1.2, v + (b - v) * 1.2) for a, b in q]      # sulle foto aeree sono un poco più grossi
        z = sabbia(X(u), D(v))[0]
        m, lx, lz, ld = su_pianta(q, z - .6, z + h, (rnd.uniform(-.15, .10), rnd.uniform(-.12, .12)))
        blocco(CB, m, lx, lz, ld, 11 * i + 3, .42, .13, .38, urto=True)
        for _ in range(int(lx * ld * 16)):                 # i sassi che sporgono
            a, c = float(rng.uniform(-.44, .44)), float(rng.uniform(-.44, .44))
            t = max(abs(a), abs(c)) / .44
            r = float(rng.uniform(.08, .17))
            p = m(a * lx, lz - .06 - .55 * max(0, t - .62) / .38 * h, c * ld)
            pietra(rng, (PS, PG, PT)[int(rng.integers(3))], *p, r)
    # la lastra inclinata davanti alla testata, col moncone in piedi
    z = sabbia(X(1212), D(224))[0]
    m, lx, lz, ld = su_pianta([(1201, 208), (1222, 203), (1223, 240), (1202, 236)], z - .18, z + .30, (-.12, .16))
    blocco(BN, m, lx, lz, ld, 5.0, .05, .03, urto=True)
    x, zz, d = m(.12, lz - .04, .25)
    blocco(BG, lambda a, b, c: (x + a + .05 * b, zz + b, d + c), .15, .62, .15, 8.0, .03, .012)
    for i, q in enumerate(SPARSI):
        u, v = np.mean(q, axis=0)
        z, _ = sabbia(X(u), D(v))
        m, lx, lz, ld = su_pianta(q, z - .34, z + rnd.uniform(.12, .30), (rnd.uniform(-.05, .05), rnd.uniform(-.06, .06)))
        blocco(BN, m, lx, lz, ld, 13 * i + 1, .07, .03, urto=True)
    for i, q in enumerate(SOMMERSI):                       # la cortina di levante, sott'acqua: due o tre filari fino al fondo
        u, v = np.mean(q, axis=0)
        z, _ = sabbia(X(u), D(v))
        cima = min(z + .42, -1.02 + rnd.uniform(-.10, .06)) if z < -.55 else z + .25
        m, lx, lz, ld = su_pianta(q, min(z - 1.0, -2.2), cima, (rnd.uniform(-.02, .02), rnd.uniform(-.03, .03)))
        blocco(SM, m, lx, lz, ld, 17 * i + 2, .08, .03, .6)


# ---- texture -----------------------------------------------------------------------------------------------------------------------------------
def ciottoli(nome, seme, quanti, grosse, chiaro, bagnato=0.0, n=256):
    """pietre irregolari affogate nella malta: si ripete senza giunte."""
    rng = np.random.default_rng(seme)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    x, y = x + 5 * (nebbia(rng, n, 1.8) - .5), y + 5 * (nebbia(rng, n, 1.8) - .5)
    vicino, chi, secondo = np.full((n, n), 9.0), np.zeros((n, n), int), np.full((n, n), 9.0)
    r = np.clip(grosse[0] * np.exp(np.abs(rng.normal(0, .62, quanti))), 0, grosse[1])
    c, k, a = rng.uniform(0, n, (quanti, 2)), rng.uniform(.62, 1.0, quanti), rng.uniform(0, math.pi, quanti)
    for i in range(quanti):
        dx, dy = (x - c[i, 0] + n / 2) % n - n / 2, (y - c[i, 1] + n / 2) % n - n / 2
        p, q = dx * math.cos(a[i]) + dy * math.sin(a[i]), dy * math.cos(a[i]) - dx * math.sin(a[i])
        d = (np.abs(p / r[i]) ** 3.4 + np.abs(q / r[i] / k[i]) ** 3.4) ** (1 / 3.4)
        prima = d < vicino
        secondo = np.where(prima, vicino, np.minimum(secondo, d))
        vicino, chi = np.where(prima, d, vicino), np.where(prima, i, chi)
    sasso = np.clip((1.12 - vicino) * 6, 0, 1) * np.clip((secondo - vicino - .10) * 9, 0, 1)
    tinte = np.array(chiaro)[rng.integers(len(chiaro), size=quanti)] * rng.uniform(.80, 1.10, (quanti, 1))
    malta = np.array(kit.COLORS[nome]) * (.80 + .34 * nebbia(rng, n, 1.2))[..., None]
    ombra = 1 - .20 * np.clip((1.35 - vicino) * 4, 0, 1)  # attorno ai sassi la malta rientra: un poco più scura
    t = malta * ombra[..., None] * (1 - sasso[..., None]) + tinte[chi] * (.88 + .16 * np.clip(1.1 - vicino, 0, 1))[..., None] * sasso[..., None]
    t *= (1 + rng.normal(0, .035, (n, n)))[..., None] * (.88 + .22 * nebbia(rng, n, 2.0))[..., None]
    if bagnato:                                            # alghe e umido
        t = t * (1 - bagnato * np.clip(nebbia(rng, n, 1.7) * 1.6 - .3, 0, 1)[..., None] * np.array((.55, .45, .55)))
    return salva(nome, np.clip(t, 0, 1), FILE)


def calcarenite(nome, seme, macchie, scuro, n=256):
    """tufo di mare consumato: strati, buchi della salsedine, patina scura a chiazze."""
    rng = np.random.default_rng(seme)
    f = np.fft.fftfreq(n)
    lungo = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-2 * math.pi ** 2 * ((f[:, None] * 1.6) ** 2 + (f[None] * 16) ** 2))))
    lungo /= np.abs(lungo).max()
    k = .93 + .22 * (nebbia(rng, n, 1.6) - .5) + .14 * lungo + rng.normal(0, .03, (n, n))
    buchi = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-2 * math.pi ** 2 * 1.5 ** 2 * (f[:, None] ** 2 + f[None] ** 2))))
    buchi = np.argsort(np.argsort(buchi.ravel())).reshape(n, n) / n ** 2
    k *= 1 - .42 * np.clip((buchi - .94) / .05, 0, 1) * np.clip(nebbia(rng, n, 1.9) * 2 - .5, 0, 1)
    t = np.array(kit.COLORS[nome])[None, None] * k[..., None]
    m = (np.clip((nebbia(rng, n, 1.7) - 1 + macchie) / .16, 0, 1) * .55)[..., None]
    t = t * (1 - m) + t.mean(axis=2, keepdims=True) * np.array(scuro) * m
    g = np.clip((nebbia(rng, n, 2.0) - .62) / .2, 0, 1)[..., None] * .30      # velo di malta rosata
    t = t * (1 - g) + np.array(kit.COLORS[ML]) * 1.08 * g * (.9 + .2 * nebbia(rng, n, 1.0))[..., None]
    return salva(nome, np.clip(t, 0, 1), FILE)


def malta(nome, seme, sassi=0.0, n=256):
    rng = np.random.default_rng(seme)
    k = .84 + .26 * nebbia(rng, n, 1.5) + rng.normal(0, .035, (n, n))
    t = np.array(kit.COLORS[nome]) * k[..., None]
    if sassi:
        s = nebbia(rng, n, .9) > 1 - sassi
        t = np.where(s[..., None], t * .82 + .10, t)
    return salva(nome, np.clip(t, 0, 1), FILE)


def main():
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame((-1.0, 0.0), (1.0, 0.0))
    sol = scultura.collisioni_inizio()
    sol(False)
    nucleo()
    fasce()
    pietre()
    cortina()
    catene()
    dettagli()
    caduti()
    ob = kit.build(ID)
    ob["lod1_min"] = 0.30
    ob["lod1_fermi"] = ",".join((ML, CM, SM))
    ob["lod1_via"] = ",".join((BO, BG, BN, PT, PS, PG, MA, BU))
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob, suolo=-9))
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.lontano_fine(ob, ID + "_lontano")
    r = lambda v, p=0.004: ("rumore", 128, v, p)
    img = scultura.pietre_texture(FILE, 1932, {PT: r(.12, .01), PS: r(.14, .02), PG: r(.14, .02), MA: r(.05, .002), SM: r(.24, .03), BU: r(.06, 0.0)})
    chiare = ((.80, .72, .605), (.76, .675, .56), (.70, .625, .52), (.75, .62, .47))
    img[CG] = ciottoli(CG, 3, 430, (4.6, 15), chiare)
    img[CB] = ciottoli(CB, 5, 400, (5.0, 17), ((.64, .56, .44), (.54, .48, .385), (.67, .56, .41)), .42)
    img[LI] = malta(LI, 8, .10)
    img[CM] = malta(CM, 9)
    img[ML] = malta(ML, 10, .06)
    img[BO] = calcarenite(BO, 12, .16, (.62, .56, .48))
    img[BG] = calcarenite(BG, 13, .30, (.80, .74, .66))
    img[BN] = calcarenite(BN, 14, .42, (.62, .56, .46))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
