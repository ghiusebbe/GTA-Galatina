# -*- coding: utf-8 -*-
"""Lamborghina Trattore R1 (voce 531): trattore italiano dei primi anni Sessanta, arancione e blu, col motore a vista.

Misure lette su otto foto intere dello stesso esemplare (2 R del 1962, artcurial.com, asta 3980, lotto 130) con Tools/foto_simmetria.py:
i punti segnati, con lo zoom di ogni foto, stanno in lamborghina_trattore_foto.json. Scala dal disegno quotato del libretto d'uso
(passo 1,60 m, lunghezza 2,57, cofano a 1,23, fari a 0,73 fra loro, 1300 kg). Foto e libretto non sono nel progetto.

Stimati (nelle foto non si vedono): quello che c'e' dietro il motore, il sotto della scatola del cambio.
Tolti: scritte, stemmi e targhetta della matricola. Cambiato: il portatarga e' largo quanto la targa del gioco.

  blender -b --python Modelli/officina/lamborghina_trattore.py -- <cartella>      prova
  blender -b --python Modelli/officina/lamborghina_trattore.py                    zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from kit_moto import OfficinaMoto, asta, blocco, bollo, dado, loft, molla, piastra, tornio, tubo_curvo, vite  # noqa: E402

PASSO = 1.600
YA, YD, RA, RD = -PASSO / 2, PASSO / 2, 0.345, 0.595
XA, XD = 0.620, 0.612                                # mezzeria delle gomme
off = OfficinaMoto("lamborghina_trattore")
B = off.bm
ARA, BLU, NERO, SCURO, CROMO, GOMMA = "arancio_trattore", "blu_trattore", "plastica", "interni", "cromo", "gomma"
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def tab(t, v):
    """Tabella [(v, valore), ...] letta in mezzo ai punti."""
    if v <= t[0][0]:
        return t[0][1]
    for (a, p), (b, q) in zip(t, t[1:]):
        if v <= b:
            return p + (q - p) * (v - a) / (b - a)
    return t[-1][1]


def due(fai):
    for v in (1, -1):
        fai(v)


def box(m, x0, x1, y0, y1, z0, z1, s=0.0, pezzo="Meccanica"):
    kit.scatola(B(pezzo, m), min(x0, x1), max(x0, x1), y0, y1, z0, z1, s)


def tubo(m, a, b, r, seg=8, r2=None, pezzo="Meccanica"):
    kit.tubo(B(pezzo, m), a, b, r, seg, r2)


def cavo(m, punti, r, seg=5, passi=3, pezzo="Meccanica"):
    tubo_curvo(B(pezzo, m), punti, r, seg, passi)


def giro(m, profilo, centro, asse=(0, 1, 0), lati=16, pezzo="Meccanica", tappi=True):
    tornio(B(pezzo, m), profilo, centro, asse, lati, tappi)


# ---------------------------------------------------------------- ruote
def disco_a_lobi(bm, c, v, profilo, lobi, pieno, stretto, x_fine, spesso, fase=0.0, lati=30):
    """Disco di lamiera: `profilo` [(x, raggio), ...] dal mozzo in fuori, poi l'orlo coi lobi che toccano il cerchio e fra l'uno e l'altro
    il vuoto. Chiuso anche dietro, perche' si vede da sotto."""
    def r_orlo(a):
        t = abs(((a - fase) * lobi / (2 * math.pi) + 0.5) % 1 - 0.5) * 2          # 0 in mezzo al lobo, 1 in mezzo al vuoto
        return pieno if t < 0.42 else pieno + (stretto - pieno) * math.sin(math.pi / 2 * (t - 0.42) / 0.58)
    A = [2 * math.pi * i / lati for i in range(lati)]
    giri = [[c + Vector((v * x, r * math.cos(a), r * math.sin(a))) for a in A] for x, r in profilo]
    giri.append([c + Vector((v * x_fine, r_orlo(a) * math.cos(a), r_orlo(a) * math.sin(a))) for a in A])
    dietro = [[p - Vector((v * spesso, 0, 0)) for p in g] for g in (giri[-1], giri[-3], giri[0])]
    loft(bm, giri + dietro + [giri[0]], tappi=False)


def ruota(nome, c, v, R, cerchio, orlo, mezza_c, gola):
    """Cerchio stampato: labbro, canale, labbro."""
    k, r = mezza_c, orlo
    tornio(B(nome, ARA), [(v * x, q) for x, q in ((k, cerchio), (k + 0.003, r), (k - 0.006, r), (k - 0.007, cerchio), (k - 0.028, cerchio - 0.008), (k - 0.034, cerchio - 0.016), (k - 0.062 * k / 0.132, gola),
                                                  (0.062 * k / 0.132 - k, gola), (0.030 - k, cerchio - 0.012), (0.007 - k, cerchio), (0.004 - k, r), (-k, cerchio), (k, cerchio))], c, lati=32, tappi=False)


def ruota_davanti(nome, v):
    c = Vector((v * XA, YA, RA))
    R, w = RA, 0.0775
    pr = [(0.058, 0.222), (0.066, 0.238), (w, 0.296), (0.070, 0.332), (0.046, 0.3405), (0.041, 0.331), (0.034, 0.332), (0.029, 0.3435), (0.013, 0.345), (0.007, 0.334)]
    tornio(B(nome, GOMMA), pr + [(-x, r) for x, r in reversed(pr)], c, lati=32, tappi=False)
    ruota(nome, c, v, R, 0.208, 0.226, 0.058, 0.185)
    disco_a_lobi(B(nome, ARA), c, v, [(0.046, 0.040), (0.046, 0.088), (0.050, 0.098), (0.052, 0.112), (0.046, 0.128), (0.034, 0.150)], 4, 0.196, 0.160, 0.020, 0.008, math.pi / 2)
    tornio(B(nome, BLU), [(v * x, r) for x, r in ((-0.020, 0.074), (0.047, 0.060), (0.050, 0.054), (0.062, 0.051), (0.066, 0.045), (0.082, 0.040), (0.084, 0.034))], c, lati=16)
    tornio(B(nome, BLU), [(v * 0.084, 0.026), (v * 0.092, 0.025)], c, (1, 0, 0), 8)
    for i in range(5):
        a = math.pi / 2 + 2 * math.pi * i / 5
        dado(B(nome, BLU), c + Vector((v * 0.046, 0.075 * math.cos(a), 0.075 * math.sin(a))), (v, 0, 0), 0.0105, 0.012, 0)
    for i in range(4):
        a = math.pi / 2 * i
        bollo(B(nome, SCURO), c + Vector((v * 0.0335, 0.152 * math.cos(a), 0.152 * math.sin(a))), (v, 0, 0), 0.0085, 8, 0.002)


def ruota_dietro(nome, v):
    c = Vector((v * XD, YD, RD))
    w, base = 0.148, 0.556
    pr = [(0.128, 0.366), (0.140, 0.392), (0.150, 0.470), (0.146, 0.530), (0.126, 0.549), (0.060, 0.556)]
    tornio(B(nome, GOMMA), [(v * x, r) for x, r in pr] + [(-v * x, r) for x, r in reversed(pr)], c, lati=32, tappi=False)
    n = 20
    g = B(nome, GOMMA)

    def su(x, a, r):
        return c + Vector((x, r * math.cos(a), r * math.sin(a)))
    for i in range(n * 2):                                        # costole a spina di pesce: dal centro alla spalla, sfalsate
        lato = v if i % 2 else -v
        a0 = 2 * math.pi * i / (2 * n)
        vv = []
        for t, x, r0, r1, h in ((0, -0.012, base, 0.5935, 0.021), (0.52, 0.075, base - 0.002, 0.595, 0.024), (0.90, 0.130, base - 0.012, 0.584, 0.031), (1.0, w, 0.505, 0.540, 0.026)):
            m = a0 - 0.235 * t                                    # la punta della V tocca terra per prima, visto da dietro in alto
            d = h / base
            vv.append([su(lato * x, m - d * 1.15, r0), su(lato * x, m + d * 1.15, r0), su(lato * x, m + d * 0.8, r1), su(lato * x, m - d * 0.8, r1)])
        loft(g, vv, tappi=True)
    ruota(nome, c, v, RD, 0.362, 0.384, 0.132, 0.325)
    disco_a_lobi(B(nome, ARA), c, v, [(0.058, 0.080), (0.058, 0.168), (0.066, 0.182), (0.072, 0.200), (0.068, 0.226), (0.052, 0.262), (0.040, 0.282)], 6, 0.322, 0.270, 0.034, 0.010, math.pi / 2)
    for i in range(6):
        a = math.pi / 2 + 2 * math.pi * i / 6
        rad, tan = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        for x0, x1, r0, r1, k in ((0.030, 0.040, 0.292, 0.344, 0.026),):                    # staffe saldate al canale
            loft(B(nome, ARA), [[c + Vector((v * x, 0, 0)) + rad * r + tan * t for r, t in ((r0, -k), (r0, k), (r1, k), (r1, -k))] for x in (x0 - 0.02, x1 + 0.006)])
        dado(B(nome, ARA), c + Vector((v * 0.046, 0, 0)) + rad * 0.313, (v, 0, 0), 0.0130, 0.012, 0)
        dado(B(nome, BLU), c + Vector((v * 0.058, 0, 0)) + rad * 0.140, (v, 0, 0), 0.0140, 0.016, 0)
    for i in (0, 3):
        a = math.pi / 6 + 2 * math.pi * i / 6
        bollo(B(nome, SCURO), c + Vector((v * 0.0535, 0.262 * math.cos(a), 0.262 * math.sin(a))), (v, 0, 0), 0.010, 8, 0.002)
    tornio(B(nome, BLU), [(v * x, r) for x, r in ((0.030, 0.150), (0.058, 0.107), (0.066, 0.104), (0.0665, 0.056), (0.074, 0.047), (0.105, 0.043), (0.112, 0.037), (0.113, 0.020))], c, lati=20)
    for i in range(3):
        a = math.pi / 6 + 2 * math.pi * i / 3
        vite(B(nome, BLU), c + Vector((v * 0.0665, 0.088 * math.cos(a), 0.088 * math.sin(a))), (v, 0, 0), 0.009, 0.006, 6)


for nome, v in (("Wheel_FL", 1), ("Wheel_FR", -1)):
    ruota_davanti(nome, v)
for nome, v in (("Wheel_RL", 1), ("Wheel_RR", -1)):
    ruota_dietro(nome, v)

# ---------------------------------------------------------------- cofano
LARGO = [(-1.19, 0.284), (-0.90, 0.284), (-0.50, 0.275), (0.0, 0.258), (0.055, 0.267)]
ALTO = [(-1.19, 1.264), (-1.05, 1.272), (-0.60, 1.270), (0.0, 1.260), (0.030, 1.284), (0.055, 1.314)]
ORLO = [(-1.19, 0.745), (-1.0461, 0.745), (-1.045, 0.925), (-1.034, 0.985), (-1.012, 1.030), (-0.975, 1.066), (-0.92, 1.092), (-0.84, 1.107), (-0.70, 1.114), (0.0, 1.130), (0.055, 1.134)]
FIANCO = [(0.745, 0.815), (0.80, 0.845), (0.90, 0.905), (1.0, 0.950), (1.08, 0.982), (1.14, 0.985), (1.168, 0.968)]
CORONA = [(0.950, -0.085), (0.915, -0.066), (0.860, -0.047), (0.780, -0.030), (0.660, -0.016), (0.500, -0.006), (0.320, -0.001)]
TONDO = 0.070


def muso_y(z):
    return -1.262 + max(0.0, 1.20 - z) * 0.140


def mezzo_arco(y, d=0.0, cresta=1.0):
    """Mezza sezione del cofano, dal bordo basso alla mezzeria: [(x, z), ...]. `d` = rientro (per girare il muso)."""
    w, zt, zb = tab(LARGO, y), tab(ALTO, y), tab(ORLO, y)
    zs = [zb, zb + 0.020, zb + 0.025] + [zb + 0.025 + (1.166 - zb - 0.025) * q for q in (0.2, 0.4, 0.6, 0.8, 1.0)]
    p = [(w * tab(FIANCO, z) - (0.005 if i in (0, 1) and y > -1.0 else 0.0), z) for i, z in enumerate(zs)]
    p += [(w * k, zt + q) for k, q in CORONA]
    m, h = tab([(-1.19, 0.044), (0.0, 0.018)], y), cresta * tab([(-1.19, 0.024), (-0.2, 0.012), (0.0, 0.0)], y)
    p += [(m * 1.5, zt), (m, zt + h * 0.85), (m * 0.5, zt + h)]
    zc = 1.13
    return [(x * (w - d) / w, z - d * max(0.0, (z - zc) / (zt - zc))) for x, z in p] + [(0.0, zt + h - d)]


def arco(y, d=0.0, cresta=1.0, dy=0.0, su_muso=False, taglio=0.0):
    m = mezzo_arco(y, d, cresta)
    q = [(x, z) for x, z in m] + [(-x, z) for x, z in reversed(m[:-1])]
    return [Vector((x, (muso_y(z) + dy) if su_muso else y + (1.314 - z) * taglio, z)) for x, z in q]


C = B("Parafango_Cofano", ARA)
anelli = []
for gradi, scalino in ((0, 0), (18, 0), (33, 0), (33.5, 1), (52, 1), (72, 1), (90, 1)):      # il muso gira tondo; in alto c'e' il gradino a visiera
    f = math.radians(gradi)
    a = arco(-1.19, TONDO * (1 - math.sin(f)), 1.0 if scalino else 0.1, TONDO * (1 - math.cos(f)), True)
    if scalino:
        for q in a:
            k = min(1.0, max(0.0, (q.z - 1.09) / 0.07)) * 0.006
            q.y -= k * math.cos(f)
            q.z += k * min(1.0, max(0.0, (q.z - 1.18) / 0.05))
            q.x += math.copysign(k * 0.6 * math.sin(f), q.x) if abs(q.x) > 0.2 else 0
    anelli.append(a)
for y in (-1.10, -1.0461, -1.045, -1.034, -1.012, -0.975, -0.92, -0.84, -0.70, -0.50, -0.25, 0.0, 0.030, 0.055):
    anelli.append(arco(y, taglio=0.27 * tab([(-0.3, 0), (0, 1)], y)))
vv = [[C.verts.new(p) for p in a] for a in anelli]
fc = []
for a, b in zip(vv, vv[1:]):
    for i in range(len(a) - 1):
        fc.append(C.faces.new((a[i], b[i], b[i + 1], a[i + 1])))
C.normal_update()
if sum(f.normal.dot(f.calc_center_median() - Vector((0, -0.5, 1.0))) * f.calc_area() for f in fc) < 0:
    bmesh.ops.reverse_faces(C, faces=fc)
# la faccia davanti, col buco della griglia
GR = [(0.000, 0.832), (0.060, 0.833), (0.095, 0.838), (0.113, 0.848), (0.124, 0.866), (0.148, 0.960), (0.170, 1.070), (0.173, 1.095), (0.168, 1.112), (0.152, 1.121), (0.080, 1.130), (0.000, 1.134)]
giro_g = GR + [(-x, z) for x, z in reversed(GR[1:-1])]


def cornice(k, dy, m=1.0):
    q = kit.allarga(giro_g, -k) if k else giro_g
    return [Vector((x, muso_y(z) + dy, z)) for x, z in q]


g0 = [C.verts.new(p) for p in cornice(0, 0)]
bordo = [C.edges.new((a, b)) if not C.edges.get((a, b)) else C.edges.get((a, b)) for a, b in zip(g0, g0[1:] + g0[:1])]
bordo += [C.edges.get((a, b)) for a, b in zip(vv[0], vv[0][1:])]
bordo.append(C.edges.new((vv[0][0], vv[0][-1])))
nuove = [f for f in bmesh.ops.triangle_fill(C, use_beauty=True, edges=bordo, normal=(0, -1, 0))["geom"] if isinstance(f, bmesh.types.BMFace)]
C.normal_update()
bmesh.ops.reverse_faces(C, faces=[f for f in nuove if f.normal.y > 0])
loft(B("Griglia", ARA), [cornice(0, 0), cornice(0.004, 0.003), cornice(0.012, 0.012), cornice(0.012, 0.030)], tappi=False)
GF = B("Griglia", ARA)
bmesh.ops.recalc_face_normals(GF, faces=GF.faces[:])
bmesh.ops.reverse_faces(GF, faces=[f for f in GF.faces if f.normal.y > 0.01] if sum(f.normal.y for f in GF.faces) > 0 else [])
loft(GF, [[Vector((x, muso_y(z) + dy, z)) for x, z in ((-0.024, 1.135), (0.024, 1.135), (0.011, 0.831), (-0.011, 0.831))] for dy in (0.019, 0.002)])
SF = B("Griglia", SCURO)
f = SF.faces.new([SF.verts.new(p) for p in cornice(0.010, 0.034)])
SF.normal_update()
if f.normal.y > 0:
    f.normal_flip()


def dentro_x(z):
    return tab([(0.838, 0.086), (0.848, 0.104), (0.866, 0.114), (0.960, 0.138), (1.070, 0.160), (1.100, 0.163), (1.115, 0.150), (1.124, 0.060)], z)


ST = B("Griglia", "cerchione_nero")
for i in range(8):                                                 # listelli in piedi, piu' fitti in basso come l'apertura
    def x_a(z, i=i):
        return 0.026 + (dentro_x(min(z, 1.09)) - 0.026) * (i + 0.5) / 8
    zs = 0.842 + (0.018 if i == 7 else 0.0), 1.118 - 0.012 * (i / 7) ** 3
    for v in (1, -1):
        loft(ST, [[Vector((v * x_a(z) + s, muso_y(z) + dy, z)) for s, dy in ((-0.0028, 0.032), (-0.0028, 0.015), (0.0028, 0.015), (0.0028, 0.032))] for z in zs], tappi=False)
for i in range(13):
    z = 0.852 + 0.0205 * i
    x = dentro_x(z)
    for v in (1, -1):
        loft(ST, [[Vector((v * q, muso_y(z + s) + dy, z + s)) for s, dy in ((-0.0022, 0.033), (-0.0022, 0.021), (0.0022, 0.021), (0.0022, 0.033))] for q in (0.012, x)], tappi=False)
# targhetta sul muso, cerniera, tappo, ganci
piega = [(x, 1.188 - 0.10 * x * x / 0.11) for x in (-0.112, -0.10, -0.05, 0, 0.05, 0.10, 0.112)]
for m, k, dy in ((CROMO, 1.0, -0.0015), (NERO, 0.82, -0.0030)):
    loft(B("Targhetta", m), [[Vector((x * (1 - (1 - k) * 0.25), muso_y(z) + dy + s, z + q * 0.022 * k * (0.7 if abs(x) > 0.11 else 1))) for x, z in piega for q in (0,)][:0] or
                             [Vector((x * (1 - (1 - k) * 0.25), muso_y(z) + dy + s, z + 0.022 * k * (0.7 if abs(x) > 0.11 else 1))) for x, z in piega] +
                             [Vector((x * (1 - (1 - k) * 0.25), muso_y(z) + dy + s, z - 0.022 * k * (0.7 if abs(x) > 0.11 else 1))) for x, z in reversed(piega)] for s in (0.012, 0.0)])
kit.tubo(B("Cerniera", ARA), (-0.064, -1.206, 0.748), (0.064, -1.206, 0.748), 0.0085, 8)
giro(NERO, [(-0.004, 0.047), (0.006, 0.047), (0.010, 0.043)], (-0.128, -1.075, 1.266), (-0.13, 0.03, 1), 20)
for v in (1, -1):
    box(NERO, v * 0.252, v * 0.262, 0.018, 0.036, 1.055, 1.158, 0.003)
    box(NERO, v * 0.256, v * 0.268, 0.021, 0.033, 1.075, 1.120, 0.002)

# ---------------------------------------------------------------- davanti: supporto, assale, sterzo, fari
S = B("Meccanica", BLU)


def fetta(y, su, giu):
    """Il supporto visto di fronte alla quota y: [(x, z), ...] in basso, chiuso in alto a `su`."""
    p = [(0.216, su), (0.216, 0.690), (0.204, 0.652), (0.176, 0.622), (0.142, 0.590), (0.118, 0.552), (0.104, 0.505), (0.098, 0.470), (0.072, 0.448), (0.0, 0.440)]
    q = [(x, max(z, giu)) for x, z in p]
    return [Vector((x, y + (0.030 * max(0, (0.65 - z) / 0.21) if y < -1.15 else 0), z)) for x, z in q] + [Vector((-x, y + (0.030 * max(0, (0.65 - z) / 0.21) if y < -1.15 else 0), z)) for x, z in reversed(q[:-1])]


loft(S, [fetta(-1.200, 0.740, 0.645), fetta(-1.190, 0.744, 0.560), fetta(-1.150, 0.744, 0.525), fetta(-1.095, 0.744, 0.505), fetta(-1.062, 0.744, 0.440), fetta(-0.985, 0.744, 0.440), fetta(-0.970, 0.744, 0.560), fetta(-0.900, 0.735, 0.620), fetta(-0.840, 0.725, 0.640)])
flangia = [(-0.047, 0.650), (0.047, 0.650), (0.047, 0.738), (-0.047, 0.738)]
loft(S, [[Vector((x, y, z)) for x, z in kit.allarga(flangia, d)] for y, d in ((-1.198, 0), (-1.206, 0), (-1.208, -0.002))])
giro(SCURO, [(0, 0.032), (0.001, 0.032)], (0, -1.208, 0.694), (0, -1, 0), 18)
for x in (-0.036, 0.036):
    for z in (0.661, 0.727):
        bollo(B("Meccanica", SCURO), (x, -1.208, z), (0, -1, 0), 0.0055)
box(NERO, -0.048, 0.048, -1.196, -1.150, 0.522, 0.568)
for v in (1, -1):
    dado(S, (v * 0.034, -1.196, 0.545), (0, -1, 0), 0.0105, 0.009)
asta(B("Meccanica", NERO), [((0, -1.170, 0.545), 0.008, 0.014), ((0, -1.215, 0.548), 0.008, 0.013), ((0, -1.240, 0.560), 0.008, 0.011), ((0, -1.252, 0.580), 0.007, 0.010), ((0, -1.244, 0.602), 0.006, 0.008), ((0, -1.228, 0.612), 0.005, 0.005)], 0.4)      # gancio
giro(BLU, [(0, 0.033), (0.006, 0.033), (0.008, 0.030)], (0, -1.060, 0.468), (0, -1, 0), 20)
for z in (0.448, 0.492):
    vite(S, (0, -1.068, z), (0, -1, 0), 0.007, 0.005, 6)
# trave dell'assale a C, con le prolunghe
for a, b, d in ((-0.40, 0.40, 0.0), (-0.455, 0.455, 0.008)):
    box(BLU, a, b, -0.955 + d, -0.880 - d, 0.418 + d, 0.500 - d, 0.004)
for v in (1, -1):
    box(BLU, v * 0.11, v * 0.345, -0.968, -0.955, 0.474, 0.482)
    for x in (0.285, 0.395):
        dado(S, (v * x, -0.955, 0.450), (0, -1, 0), 0.0115, 0.009)
    # fuso: tubo in piedi, cappuccio, asse, piatto del mozzo
    kx = 0.482
    asta(S, [((v * 0.44, -0.918, 0.458), 0.036, 0.040), ((v * 0.476, -0.918, 0.458), 0.040, 0.040)], 0.2)
    giro(BLU, [(0.352, 0.034), (0.360, 0.037), (0.420, 0.037), (0.422, 0.032), (0.600, 0.030), (0.602, 0.034), (0.630, 0.034), (0.636, 0.029)], (v * kx, -0.918, 0), (0, 0, 1), 16)
    asta(S, [((v * kx, -0.918, 0.368), 0.030, 0.030), ((v * (kx + 0.03), -0.870, 0.350), 0.030, 0.034), ((v * 0.560, YA, 0.345), 0.030, 0.036)], 0.3)
    giro(BLU, [(0.515, 0.030), (0.545, 0.046), (0.575, 0.050), (0.580, 0.086), (0.596, 0.086)], (0, YA, RA), (v, 0, 0), 20)
    asta(S, [((v * 0.505, -0.955, 0.392), 0.024, 0.009), ((v * 0.545, -0.985, 0.396), 0.020, 0.009), ((v * 0.552, -1.000, 0.400), 0.014, 0.012)], 0.3)
    giro(BLU, [(-0.035, 0.012), (-0.012, 0.018), (0.014, 0.018), (0.022, 0.012)], (v * 0.548, -0.992, 0.424), (0, 0, 1), 10)
tubo(BLU, (-0.545, -0.992, 0.428), (0.545, -0.992, 0.428), 0.0125)
for v in (1, -1):
    tubo(BLU, (v * 0.40, -0.992, 0.428), (v * 0.47, -0.992, 0.428), 0.0170)
    dado(S, (v * 0.435, -1.008, 0.436), (0, -1, 0), 0.009, 0.010)
# comando dello sterzo, solo a sinistra
asta(S, [((0.505, -0.918, 0.622), 0.020, 0.012), ((0.440, -0.920, 0.618), 0.020, 0.010), ((0.370, -0.921, 0.606), 0.018, 0.009), ((0.328, -0.921, 0.604), 0.016, 0.010)], 0.3)
giro(BLU, [(0.575, 0.006), (0.585, 0.013), (0.596, 0.013), (0.612, 0.016), (0.618, 0.022), (0.648, 0.022), (0.656, 0.015)], (0.328, -0.921, 0), (0, 0, 1), 12)
tubo(BLU, (0.326, -0.905, 0.636), (0.232, -0.060, 0.592), 0.0125)
asta(S, [((0.226, -0.062, 0.868), 0.018, 0.020), ((0.224, -0.062, 0.800), 0.014, 0.018), ((0.224, -0.064, 0.660), 0.012, 0.014), ((0.226, -0.066, 0.592), 0.014, 0.018), ((0.226, -0.067, 0.565), 0.010, 0.010)], 0.35)
tubo(BLU, (0.10, -0.062, 0.862), (0.246, -0.062, 0.862), 0.0300, 14)
giro(BLU, [(0.0, 0.070), (0.05, 0.075), (0.06, 0.05)], (0.10, -0.062, 0.862), (1, 0, 0), 16)
# fari: tazza nera, vetro, braccio
for v in (1, -1):
    c = (v * 0.360, 0, 0.922)
    giro(NERO, [(1.092, 0.012), (1.098, 0.028), (1.112, 0.044), (1.132, 0.0565), (1.155, 0.0625), (1.166, 0.0630), (1.174, 0.0615), (1.176, 0.0545)], c, (0, -1, 0), 24, tappi=True)
    giro("fanale", [(1.1765, 0.0545), (1.183, 0.036), (1.186, 0.012)], c, (0, -1, 0), 20, "Fari")
    asta(S, [((v * 0.232, -1.098, 0.690), 0.010, 0.034), ((v * 0.240, -1.098, 0.735), 0.011, 0.030), ((v * 0.262, -1.110, 0.775), 0.016, 0.020), ((v * 0.300, -1.122, 0.830), 0.012, 0.014), ((v * 0.318, -1.126, 0.852), 0.009, 0.010)], 0.4)
    tubo(CROMO, (v * 0.316, -1.126, 0.850), (v * 0.330, -1.130, 0.872), 0.0085, 8)
    for y in (-1.136, -1.060):
        dado(B("Meccanica", CROMO), (v * 0.228, y, 0.715), (v, 0, 0), 0.0115, 0.009)
    box(BLU, v * 0.210, v * 0.230, -1.152, -1.044, 0.678, 0.740, 0.004)
    cavo(NERO, [(v * 0.352, -1.090, 0.910), (v * 0.330, -1.062, 0.880), (v * 0.290, -1.056, 0.820), (v * 0.246, -1.060, 0.768)], 0.0045, 5, 3)

# ---------------------------------------------------------------- motore
box(BLU, -0.165, 0.165, -0.860, -0.405, 0.600, 0.800, 0.012)                   # basamento
box(BLU, -0.150, 0.150, -0.860, -0.405, 0.790, 0.880, 0.012)
box(BLU, -0.175, 0.175, -0.860, -0.408, 0.590, 0.612, 0.003)                   # flangia della coppa
box(BLU, -0.140, 0.140, -0.900, -0.412, 0.436, 0.592, 0.016)
box(SCURO, -0.150, 0.150, -1.000, -0.300, 0.870, 1.105)                        # il buio sotto il cofano
box(SCURO, -0.190, 0.190, -1.030, -0.940, 0.760, 1.090)
for i in range(3):                                                             # testate alettate
    y = -0.835 + 0.150 * i
    for k in range(5):
        box(BLU, -0.172, 0.10, y - 0.056 + 0.0245 * k, y - 0.050 + 0.0245 * k, 0.985, 1.092)
    box(BLU, -0.160, 0.09, y - 0.058, y + 0.058, 0.960, 1.060)
# sinistra: ventola col convogliatore e la presa d'aria a rete
giro(BLU, [(0.460, 0.070), (0.470, 0.098), (0.560, 0.108), (0.700, 0.112), (0.860, 0.114), (0.862, 0.120), (0.884, 0.120), (0.886, 0.116), (1.030, 0.116), (1.036, 0.108), (1.030, 0.098), (0.990, 0.096)], (0.140, 0, 0.976), (0, -1, 0), 28)
giro(SCURO, [(0.984, 0.096), (0.985, 0.096)], (0.140, 0, 0.976), (0, -1, 0), 20)
giro(BLU, [(0.985, 0.034), (1.024, 0.030), (1.028, 0.022)], (0.140, 0, 0.976), (0, -1, 0), 14)
for i in range(8):
    a = 2 * math.pi * i / 8
    e, t = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
    c = Vector((0.140, -1.004, 0.976))
    loft(S, [[c + e * r + t * s + Y * d for r, s, d in ((0.028, -0.012, 0.008), (0.092, -0.022, 0.010), (0.092, 0.022, -0.010), (0.028, 0.012, -0.008))], [c + e * r + t * s + Y * (d + 0.003) for r, s, d in ((0.028, -0.012, 0.008), (0.092, -0.022, 0.010), (0.092, 0.022, -0.010), (0.028, 0.012, -0.008))]])
piastra(S, [(-0.860, 0.982), (-0.460, 0.952), (-0.455, 1.062), (-0.470, 1.092), (-0.840, 1.092), (-0.862, 1.075)], 0.12, 0.246, 0.008, 1)
box(BLU, 0.240, 0.256, -0.846, -0.542, 0.990, 1.092, 0.003)
box(NERO, 0.250, 0.2585, -0.830, -0.558, 1.000, 1.080)
for i in range(6):
    z = 1.0065 + 0.0133 * i
    box(SCURO, 0.2565, 0.2610, -0.829, -0.559, z, z + 0.0055)
for y, z in ((-0.880, 1.034), (-0.505, 1.030)):
    giro(BLU, [(0, 0.017), (0.012, 0.016), (0.013, 0.010), (0.020, 0.010)], (0.236, y, z), (1, 0, 0), 10)
box(BLU, 0.20, 0.243, -0.530, -0.482, 0.985, 1.075, 0.006)
box(BLU, 0.21, 0.236, -0.530, -0.460, 0.940, 0.985, 0.005)
tubo(BLU, (0.225, -1.020, 0.890), (0.225, -0.920, 0.890), 0.006, 6)
# dinamo e motorino d'avviamento
giro(BLU, [(0.800, 0.040), (0.804, 0.052), (0.868, 0.052), (0.870, 0.046), (0.972, 0.046), (0.978, 0.036)], (0.205, 0, 0.780), (0, -1, 0), 18)
box(BLU, 0.150, 0.235, -0.985, -0.975, 0.735, 0.900, 0.003)
giro(NERO, [(0.985, 0.038), (0.988, 0.046), (0.994, 0.038), (1.000, 0.046), (1.003, 0.038)], (0.205, 0, 0.780), (0, -1, 0), 18)
giro(BLU, [(0.335, 0.030), (0.345, 0.044), (0.420, 0.046), (0.424, 0.050), (0.466, 0.050), (0.470, 0.057), (0.640, 0.057), (0.650, 0.050)], (0.205, 0, 0.822), (0, -1, 0), 18)
giro(BLU, [(0.425, 0.018), (0.445, 0.020), (0.450, 0.029), (0.575, 0.029), (0.580, 0.020), (0.600, 0.018)], (0.195, 0, 0.918), (0, -1, 0), 14)
cavo(NERO, [(0.200, -0.600, 0.918), (0.225, -0.645, 0.895), (0.235, -0.655, 0.850), (0.205, -0.640, 0.815)], 0.0070)
cavo(NERO, [(0.215, -0.650, 0.800), (0.228, -0.720, 0.772), (0.225, -0.800, 0.762)], 0.0055)
cavo(NERO, [(0.236, -0.950, 0.815), (0.246, -1.000, 0.775), (0.244, -1.050, 0.755)], 0.0055)
# due bielle e tappi sul fianco sinistro
piastra(S, [(-0.480, 0.592), (-0.420, 0.588), (-0.412, 0.560), (-0.440, 0.556)], 0.160, 0.182, 0.004, 1)
for y in (-0.80, -0.70, -0.60, -0.50, -0.43):
    due(lambda v: vite(S, (v * 0.172, y, 0.584), (0, 0, -1), 0.007, 0.005, 6))
# destra: collettore dell'aria, filtro, marmitta
giro(BLU, [(0.820, 0.060), (0.826, 0.086), (0.905, 0.088), (0.905, 0.092), (0.915, 0.092), (0.915, 0.088), (1.062, 0.088), (1.070, 0.080), (1.072, 0.034), (1.082, 0.034)], (-0.150, -1.066, 0), (0, 0, 1), 20)
cavo(BLU, [(-0.195, -0.470, 1.078), (-0.200, -0.620, 1.082), (-0.202, -0.860, 1.082), (-0.196, -0.935, 1.070), (-0.180, -0.990, 1.045)], 0.0230, 10, 3)
giro(BLU, [(-0.008, 0.032), (0.008, 0.032)], (-0.197, -0.915, 1.075), (0.10, -1, -0.25), 12)
for i in range(3):
    cavo(BLU, [(-0.150, -0.835 + 0.150 * i, 1.020), (-0.180, -0.830 + 0.150 * i, 1.050), (-0.198, -0.815 + 0.150 * i, 1.078)], 0.0170, 8, 2)
cavo(NERO, [(-0.150, -0.560, 1.010), (-0.210, -0.600, 1.012), (-0.215, -0.700, 1.012), (-0.200, -0.780, 1.012), (-0.150, -0.820, 1.010)], 0.0260, 10, 3)
cavo(NERO, [(-0.215, -0.640, 1.015), (-0.260, -0.640, 1.020), (-0.320, -0.640, 1.030)], 0.0300, 10, 3)
giro(NERO, [(-0.006, 0.046), (0.006, 0.046)], (-0.268, -0.640, 1.021), (1, 0, -0.1), 14)


def ovale(cx, cy, z, a, b, n=20, k=0.0):
    return [Vector((cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n), z + k * math.cos(2 * math.pi * i / n))) for i in range(n)]


M = B("Meccanica", NERO)
loft(M, [ovale(-0.338, -0.632, 0.902, 0.036, 0.072), ovale(-0.338, -0.632, 0.906, 0.043, 0.081), ovale(-0.368, -0.638, 1.262, 0.043, 0.081), ovale(-0.3683, -0.638, 1.267, 0.036, 0.072)])
for y in (-0.553, -0.719):                                                     # cucitura della marmitta
    loft(M, [[Vector((x + s, y + d, z)) for s, d in ((-0.002, -0.004), (0.002, -0.004), (0.002, 0.004), (-0.002, 0.004))] for x, z in ((-0.3385, 0.915), (-0.3675, 1.255))])
bocca = [((-0.368, -0.638, 1.262), 0.027, 0.027), ((-0.370, -0.638, 1.305), 0.026, 0.026), ((-0.380, -0.638, 1.345), 0.024, 0.030), ((-0.402, -0.638, 1.378), 0.017, 0.040), ((-0.428, -0.638, 1.395), 0.010, 0.049)]
anelli = []
for i, (p, a, b) in enumerate(bocca):
    q0, q1 = Vector(bocca[max(0, i - 1)][0]), Vector(bocca[min(len(bocca) - 1, i + 1)][0])
    t = (q1 - q0).normalized()
    n = t.cross(Y).normalized()
    anelli.append([Vector(p) + n * a * math.cos(2 * math.pi * j / 14) + Y * b * math.sin(2 * math.pi * j / 14) for j in range(14)])
loft(M, anelli)
fine = Vector(bocca[-1][0])
bollo_n = (fine - Vector(bocca[-2][0])).normalized()
SB = B("Meccanica", SCURO)
SB.faces.new([SB.verts.new(p * 1.0 + bollo_n * 0.0006 + (fine - p) * 0.14) for p in anelli[-1]])
SB.normal_update()
SB.faces.ensure_lookup_table()
if SB.faces[-1].normal.dot(bollo_n) < 0:
    SB.faces[-1].normal_flip()
# pompa d'iniezione, regolatore, tubetti, coperchio della distribuzione
box(BLU, -0.255, -0.160, -0.905, -0.755, 0.850, 0.960, 0.006)
box(BLU, -0.262, -0.180, -0.900, -0.760, 0.905, 0.955, 0.004)
box(BLU, -0.250, -0.160, -0.755, -0.655, 0.835, 0.985, 0.012)
giro(BLU, [(0, 0.030), (0.020, 0.028), (0.024, 0.018), (0.034, 0.016)], (-0.246, -0.690, 0.895), (-1, 0, 0), 12)
giro(BLU, [(0.980, 0.014), (1.000, 0.014), (1.004, 0.019), (1.016, 0.019)], (-0.205, -0.735, 0), (0, 0, 1), 8)
for i in range(3):
    y = -0.865 + 0.036 * i
    giro(BLU, [(0.955, 0.013), (0.975, 0.012), (0.976, 0.009), (0.992, 0.008)], (-0.225, y, 0), (0, 0, 1), 8)
    cavo(BLU, [(-0.225, y, 0.988), (-0.228, y - 0.006, 1.015), (-0.205, y + 0.03 + 0.02 * i, 1.040), (-0.150, y + 0.06 + 0.03 * i, 1.058)], 0.0042, 5, 3)
giro(BLU, [(0, 0.036), (0.030, 0.034), (0.034, 0.018), (0.046, 0.017)], (-0.240, -0.820, 0.810), (-1, 0, 0), 12)
blocco(S, [(-1.000, 0.760), (-0.880, 0.735), (-0.862, 0.780), (-0.864, 0.860), (-0.895, 0.885), (-0.975, 0.872), (-1.004, 0.835)], 0.215, 0.010, 1)
for y, z in ((-0.985, 0.780), (-0.985, 0.850), (-0.890, 0.755), (-0.880, 0.862)):
    due(lambda v: vite(S, (v * 0.215, y, z), (v, 0, 0), 0.008, 0.007, 6))
tubo(BLU, (-0.200, -0.925, 0.812), (-0.200, -1.030, 0.812), 0.0140, 8)
cavo(NERO, [(-0.200, -0.905, 1.060), (-0.215, -0.940, 1.000), (-0.215, -0.955, 0.930), (-0.200, -0.955, 0.880)], 0.0130, 7, 3)
giro(BLU, [(0, 0.024), (0.012, 0.024), (0.013, 0.017), (0.026, 0.020), (0.030, 0.014)], (-0.170, -0.462, 0.832), (-1, 0, 0), 10)
giro(BLU, [(0, 0.034), (0.010, 0.032), (0.012, 0.018), (0.022, 0.018)], (-0.165, -0.482, 0.676), (-1, 0, 0), 12)
piastra(S, [(-0.545, 0.640), (-0.420, 0.640), (-0.420, 0.740), (-0.540, 0.742)], -0.160, -0.178, 0.004, 1)
for y, z in ((-0.532, 0.652), (-0.434, 0.652), (-0.434, 0.728), (-0.530, 0.728), (-0.72, 0.716), (-0.60, 0.700)):
    vite(S, (-0.178 if y > -0.55 else -0.165, y, z), (-1, 0, 0), 0.007, 0.006, 6)
piastra(S, [(-0.470, 0.560), (-0.410, 0.575), (-0.410, 0.630), (-0.468, 0.632)], -0.165, -0.180, 0.004, 1)
# tubi lungo il fianco destro
cavo(BLU, [(-0.268, -0.395, 0.896), (-0.262, -0.520, 0.888), (-0.250, -0.640, 0.850), (-0.240, -0.780, 0.842)], 0.0055, 6, 3)
cavo(NERO, [(-0.262, -0.395, 0.880), (-0.262, -0.540, 0.872), (-0.262, -0.620, 0.820), (-0.262, -0.690, 0.785), (-0.262, -0.770, 0.770)], 0.0085, 7, 3)
cavo(BLU, [(-0.150, -0.420, 0.880), (-0.182, -0.425, 0.780), (-0.182, -0.425, 0.690), (-0.170, -0.450, 0.670)], 0.0075, 6, 3)
# filtri del gasolio
for y in (-0.262, -0.350):
    giro(BLU, [(0.802, 0.026), (0.806, 0.036), (0.912, 0.037), (0.915, 0.041), (0.930, 0.041), (0.936, 0.030), (0.950, 0.030)], (-0.262, y, 0), (0, 0, 1), 16)
    giro(CROMO, [(0.950, 0.010), (0.962, 0.009)], (-0.262, y, 0), (0, 0, 1), 6)
box(BLU, -0.290, -0.232, -0.392, -0.222, 0.928, 0.946, 0.004)
box(BLU, -0.240, -0.200, -0.360, -0.250, 0.935, 0.985, 0.003)
cavo(BLU, [(-0.258, -0.400, 0.938), (-0.262, -0.480, 0.948), (-0.260, -0.600, 0.952)], 0.0050, 5, 2)
cavo(BLU, [(-0.262, -0.560, 0.972), (-0.262, -0.400, 0.974), (-0.255, -0.300, 0.994), (-0.250, -0.262, 1.040), (-0.250, -0.258, 1.110)], 0.0050, 5, 3)
cavo(NERO, [(-0.250, -0.225, 0.890), (-0.262, -0.170, 0.878), (-0.255, -0.080, 0.886), (-0.240, -0.010, 0.920)], 0.0080, 6, 3)
cavo(NERO, [(-0.262, -0.105, 0.900), (-0.264, -0.112, 0.850), (-0.262, -0.150, 0.812), (-0.250, -0.220, 0.812)], 0.0080, 6, 3)
# batteria col vassoio, serbatoio
box(NERO, -0.205, 0.205, -0.440, -0.272, 0.980, 1.118, 0.006)
box(SCURO, -0.206, 0.206, -0.358, -0.354, 0.985, 1.112)
box(BLU, -0.225, 0.225, -0.448, -0.262, 0.945, 0.980, 0.003)
due(lambda v: box(BLU, v * 0.150, v * 0.225, -0.415, -0.375, 0.900, 0.950, 0.003))
box(SCURO, -0.190, 0.190, -0.46, -0.10, 1.090, 1.140)
blocco(S, [(-0.262, 0.905), (-0.020, 0.900), (-0.012, 1.150), (-0.262, 1.140)], 0.240, 0.030, 3)
for y in (-0.205, -0.055):                                                     # cordoni della lamiera del serbatoio
    due(lambda v: tubo(BLU, (v * 0.2385, y, 0.935), (v * 0.2385, y, 1.125), 0.0045, 6))

# ---------------------------------------------------------------- frizione, cambio, ponte
giro(BLU, [(0.405, 0.205), (0.398, 0.208), (0.390, 0.208), (0.388, 0.198), (0.310, 0.196), (0.308, 0.206), (0.288, 0.206), (0.286, 0.192), (0.200, 0.180), (0.180, 0.160)], (0, 0, 0.690), (0, -1, 0), 28)
box(BLU, -0.150, 0.150, -0.400, -0.300, 0.490, 0.560, 0.01)
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12
    if abs(math.sin(a)) < 0.95:
        vite(S, (0.198 * math.cos(a), -0.286, 0.690 + 0.198 * math.sin(a)), (0, 1, 0), 0.007, 0.007, 6)
for y0, y1 in ((-0.385, -0.330),):
    for z in (0.640, 0.750):
        due(lambda v: box(BLU, v * 0.180, v * 0.206, y0, y1, z - 0.016, z + 0.016, 0.004))
blocco(S, [(-0.240, 0.540), (0.140, 0.532), (0.140, 0.782), (-0.240, 0.786)], 0.142, 0.010, 1)
blocco(S, [(0.120, 0.505), (1.080, 0.500), (1.085, 0.560), (1.085, 0.800), (0.130, 0.795)], 0.128, 0.012, 1)
for y0, y1 in ((0.112, 0.138), (0.150, 0.166)):
    box(BLU, -0.160, 0.160, y0, y1, 0.500, 0.800, 0.006)
due(lambda v: box(BLU, v * 0.13, v * 0.175, 0.095, 0.165, 0.475, 0.610, 0.008))
for v in (1, -1):                                                              # coperchio a croce sui due fianchi
    for a, b in (((-0.085, 0.752), (0.055, 0.590)), ((-0.085, 0.590), (0.055, 0.752))):
        tubo(BLU, (v * 0.142, *a), (v * 0.142, *b), 0.0075, 6)
    giro(BLU, [(0, 0.026), (0.008, 0.024)], (v * 0.142, -0.015, 0.671), (v, 0, 0), 12)
    for y in (-0.095, -0.015, 0.065):
        for z in (0.580, 0.762):
            giro(BLU, [(0, 0.017), (0.008, 0.016), (0.009, 0.010), (0.015, 0.010)], (v * 0.142, y, z), (v, 0, 0), 8)
giro(BLU, [(0, 0.028), (0.03, 0.026), (0.032, 0.014), (0.045, 0.014)], (0.140, 0.300, 0.560), (1, 0, 0), 12)
box(BLU, 0.120, 0.190, 0.02, 0.13, 0.555, 0.600, 0.006)
# leve della frizione sul fianco destro
for (y0, z0), (y1, z1) in (((-0.180, 0.778), (-0.140, 0.752)), ((-0.180, 0.640), (-0.178, 0.735))):
    asta(S, [((-0.178, y0, z0), 0.010, 0.020), ((-0.180, (y0 + y1) / 2, (z0 + z1) / 2), 0.008, 0.012), ((-0.180, y1, z1), 0.009, 0.015)], 0.35)
    giro(BLU, [(-0.05, 0.020), (0.006, 0.020), (0.008, 0.012)], (-0.182, y0, z0), (-1, 0, 0), 12)
box(BLU, -0.200, -0.150, -0.255, -0.180, 0.560, 0.596, 0.006)
asta(S, [((-0.160, 0.095, 0.725), 0.010, 0.012), ((-0.190, 0.115, 0.735), 0.010, 0.012), ((-0.205, 0.130, 0.700), 0.008, 0.012), ((-0.205, 0.130, 0.630), 0.008, 0.012), ((-0.200, 0.160, 0.585), 0.008, 0.010), ((-0.195, 0.230, 0.570), 0.008, 0.010)], 0.35)
# coperchio del cambio, leva, due leve corte
box(BLU, -0.118, 0.118, 0.080, 1.070, 0.792, 0.812, 0.004)
for y in (0.12, 0.33, 0.55, 0.80, 1.03):
    due(lambda v: vite(S, (v * 0.106, y, 0.812), (0, 0, 1), 0.0085, 0.007, 6))
giro(BLU, [(0.808, 0.072), (0.822, 0.068), (0.840, 0.048), (0.895, 0.040), (0.897, 0.046)], (0, 0.185, 0), (0, 0, 1), 18)
giro(GOMMA, [(0.893, 0.044), (0.900, 0.050), (0.912, 0.050), (0.916, 0.043), (0.924, 0.049), (0.930, 0.044), (0.934, 0.020)], (0, 0.185, 0), (0, 0, 1), 18)
tubo(BLU, (0, 0.186, 0.930), (0, 0.276, 1.112), 0.0085, 8)
giro(CROMO, [(0, 0.012), (0.004, 0.021), (0.012, 0.023), (0.018, 0.018), (0.020, 0.008)], (0, 0.274, 1.108), (0, 0.44, 0.9), 14)
for v in (1, -1):
    giro(GOMMA, [(0.812, 0.026), (0.826, 0.022), (0.832, 0.014)], (v * 0.062, 0.385, 0), (0, 0, 1), 12)
    tubo(BLU, (v * 0.062, 0.385, 0.826), (v * 0.100, 0.400, 0.912), 0.0070, 7)
    giro(CROMO, [(0, 0.008), (0.030, 0.012), (0.055, 0.012), (0.060, 0.008)], (v * 0.098, 0.399, 0.905), (v * 0.40, 0.16, 0.9), 10)
# ponte: due trombe, i riduttori delle ruote
for v in (1, -1):
    giro(BLU, [(0.120, 0.105), (0.135, 0.108), (0.150, 0.108), (0.152, 0.088), (0.240, 0.078), (0.380, 0.070), (0.392, 0.092), (0.410, 0.095), (0.425, 0.092)], (0, YD, 0.640), (v, 0, 0), 20)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        vite(S, (v * 0.150, YD + 0.097 * math.cos(a), 0.640 + 0.097 * math.sin(a)), (v, 0, 0), 0.008, 0.008, 6)
    giro(BLU, [(0.428, 0.146), (0.434, 0.157), (0.466, 0.157), (0.478, 0.142), (0.520, 0.110), (0.640, 0.075)], (0, YD, RD), (v, 0, 0), 24)
    for i in range(8):
        a = 2 * math.pi * i / 8
        vite(S, (v * 0.430, YD + 0.144 * math.cos(a), RD + 0.144 * math.sin(a)), (-v, 0, 0), 0.009, 0.008, 6)
    # mensola del parafango: piastra con due fazzoletti
    piastra(S, [(0.670, 0.700), (0.930, 0.700), (1.020, 0.798), (0.660, 0.798)], v * 0.398, v * 0.408, 0.001, 1)
    for y in (0.700, 0.850, 0.985):
        loft(S, [[Vector((v * 0.400, y + d, 0.796)), Vector((v * 0.372, y + d, 0.796)), Vector((v * 0.400, y + d, 0.712))] for d in (-0.004, 0.004)])
    box(BLU, v * 0.370, v * 0.420, 0.660, 1.030, 0.792, 0.802)

# ---------------------------------------------------------------- dietro: prese di forza, telaio del traino
box(BLU, -0.112, 0.112, 1.080, 1.092, 0.515, 0.790, 0.004)
for z in (0.709, 0.612):
    box(BLU, -0.052, 0.052, 1.090, 1.100, z - 0.046, z + 0.046, 0.006)
    giro(BLU, [(1.098, 0.046), (1.106, 0.044), (1.107, 0.030), (1.112, 0.028)], (0, 0, z), (0, 1, 0), 20)
    giro(SCURO, [(1.111, 0.022), (1.1125, 0.022)], (0, 0, z), (0, 1, 0), 16)
    giro("cerchione_nero", [(1.110, 0.0155), (1.165, 0.0155), (1.168, 0.013)], (0, 0, z), (0, 1, 0), 12)
    for i in range(6):
        a = 2 * math.pi * i / 6
        c = Vector((0.0160 * math.cos(a), 0, z + 0.0160 * math.sin(a)))
        loft(B("Meccanica", "cerchione_nero"), [[c + Vector((d, y, e)) for d, e in ((-0.003, -0.003), (0.003, -0.003), (0.003, 0.003), (-0.003, 0.003))] for y in (1.112, 1.163)])
    for x in (-0.043, 0.043):
        for q in (-0.037, 0.037):
            vite(S, (x, 1.100, z + q), (0, 1, 0), 0.007, 0.006, 6)
for x in (-0.078, 0.078):
    for z in (0.748, 0.670, 0.612, 0.545):
        bollo(B("Meccanica", SCURO), (x, 1.092, z), (0, 1, 0), 0.0055)
for v in (1, -1):
    piastra(S, [(0.985, 0.505), (1.095, 0.500), (1.100, 0.620), (1.100, 0.790), (0.985, 0.795)], v * 0.122, v * 0.140, 0.002, 1)
    for z in (0.52, 0.585, 0.665, 0.745):
        vite(S, (v * 0.140, 1.080, z), (v, 0, 0), 0.0095, 0.008, 6)
    # braccio in lamiera che scende al telaio, largo in alto e stretto dietro
    loft(S, [[Vector((v * x, y, z)) for z in (q0, q1) for x in ((a, a + 0.008) if z == q0 else (a + 0.008, a))] for a, y, q0, q1 in ((0.140, 1.000, 0.505, 0.790), (0.140, 1.110, 0.505, 0.700), (0.190, 1.260, 0.505, 0.640), (0.236, 1.405, 0.505, 0.592))])
    # riquadri del telaio: due lunghi e i montanti
    for z in (0.512, 0.578):
        box(BLU, v * 0.236, v * 0.424, 1.405, 1.427, z - 0.004, z + 0.004)
    box(BLU, v * 0.416, v * 0.424, 1.395, 1.427, 0.508, 0.582)
    box(BLU, v * 0.236, v * 0.245, 1.395, 1.427, 0.508, 0.582)
box(BLU, -0.240, 0.240, 1.405, 1.427, 0.574, 0.582)
box(BLU, -0.240, 0.240, 1.395, 1.427, 0.506, 0.516)
for z0, z1 in ((0.532, 0.542), (0.548, 0.556)):                               # barra di traino piegata, col vuoto in mezzo
    loft(S, [[Vector((x, y + d, z)) for d, z in ((0, z0), (0.040, z0), (0.040, z1), (0, z1))] for x, y in ((-0.236, 1.385), (-0.200, 1.372), (0.200, 1.372), (0.236, 1.385))])
due(lambda v: tubo(BLU, (v * 0.330, 1.415, 0.512), (v * 0.330, 1.415, 0.578), 0.013, 8))

# ---------------------------------------------------------------- posto di guida
# lamiera del cruscotto: scudo inclinato, due gambe che scendono al cambio
scudo = [(0.000, 1.262), (0.090, 1.258), (0.160, 1.244), (0.212, 1.214), (0.236, 1.170), (0.244, 1.120), (0.238, 1.040), (0.205, 0.950), (0.160, 0.880), (0.120, 0.800), (0.052, 0.800), (0.052, 0.960), (0.0, 0.990)]
giro_s = scudo + [(-x, z) for x, z in reversed(scudo[1:-1])]


def y_scudo(z):
    return 0.062 + 0.26 * max(0, 1.262 - z) if z > 1.09 else 0.107 - 0.30 * (1.09 - z)


loft(S, [[Vector((x * k, y_scudo(z) + d, z)) for x, z in giro_s] for d, k in ((-0.004, 1.0), (0.004, 1.0))])
due(lambda v: piastra(S, [(-0.010, 0.900), (0.030, 0.790), (0.040, 0.900), (0.085, 1.040), (0.100, 1.130), (-0.010, 1.130)], v * 0.238, v * 0.244, 0.001, 1))
n_s = Vector((0, 1, 0.26)).normalized()
for x, z, r, alto in ((0.0, 1.196, 0.050, 0.022), (0.150, 1.172, 0.033, 0.006)):
    p = Vector((x, y_scudo(z) + 0.004, z))
    giro(CROMO, [(0, r), (alto, r), (alto + 0.003, r * 0.94), (alto + 0.001, r * 0.86)], p, n_s, 22)
    giro("fanale", [(alto + 0.001, r * 0.86), (alto + 0.0015, r * 0.86)], p, n_s, 20, "Strumenti")
    a = Vector((0.45, 0, 0.9)).normalized()
    b = a.cross(n_s).normalized()
    c = p + n_s * (alto + 0.0022)
    LA = B("Meccanica", SCURO)
    f = LA.faces.new([LA.verts.new(c + a * i * r + b * j * r) for i, j in ((-0.25, -0.05), (-0.25, 0.05), (0.65, 0.02), (0.65, -0.02))])
    f.normal_update()
    if f.normal.dot(n_s) < 0:
        f.normal_flip()
for x, z, r, m in ((-0.088, 1.168, 0.013, NERO), (-0.158, 1.165, 0.014, NERO), (-0.125, 1.205, 0.011, "fanale_rosso")):
    p = Vector((x, y_scudo(z) + 0.004, z))
    giro(CROMO, [(0, r * 1.25), (0.004, r * 1.2)], p, n_s, 12)
    giro(m if m == NERO else "gomma", [(0.004, r * 0.75), (0.014, r * 0.65)], p, n_s, 10)
box(NERO, 0.095, 0.150, 0.075, 0.110, 0.955, 1.020, 0.004)
# piantone e volante
A_V = Vector((0, 0.68, 0.733)).normalized()
hub = Vector((0, 0.232, 1.246))
tubo(BLU, hub - A_V * 0.330, hub - A_V * 0.020, 0.0190, 12)
giro(BLU, [(-0.045, 0.021), (-0.030, 0.030), (0.004, 0.034), (0.010, 0.030)], hub, A_V, 16)
giro(CROMO, [(0.008, 0.034), (0.012, 0.036), (0.022, 0.034), (0.026, 0.024)], hub, A_V, 18)
cv, RV = hub + A_V * 0.058, 0.204
u, w = X, A_V.cross(X)                                                          # w: verso l'alto e in avanti
giri = []
for i in range(28):
    a = 2 * math.pi * i / 28
    e = u * math.cos(a) + w * math.sin(a)
    giri.append([cv + e * (RV + 0.0125 * math.cos(2 * math.pi * j / 6)) + A_V * 0.0125 * math.sin(2 * math.pi * j / 6) for j in range(6)])
loft(B("Volante", NERO), giri + [giri[0]], tappi=False)
su_w = w if w.z > 0 else -w
for ang in (32, 158, 278):
    e = u * math.cos(math.radians(ang)) * -1 + su_w * math.sin(math.radians(ang))
    tubo(BLU, hub + e * 0.026 - A_V * 0.006, hub + e * 0.062 + A_V * 0.004, 0.0120, 8, 0.0095)
    tubo(BLU, hub + e * 0.055 + A_V * 0.002, cv + e * (RV - 0.006), 0.0062, 7)
    tubo(NERO, cv + e * (RV - 0.034) - A_V * 0.010, cv + e * (RV - 0.002), 0.0085, 7, 0.0120)
# leva dell'acceleratore a mano, col settore, a destra
piastra(S, [(0.040, 0.990), (0.085, 0.962), (0.130, 0.985), (0.150, 1.040), (0.100, 1.070), (0.055, 1.040)], -0.246, -0.256, 0.002, 1)
asta(S, [((-0.264, 0.085, 1.000), 0.006, 0.026), ((-0.264, 0.110, 1.048), 0.006, 0.016), ((-0.262, 0.165, 1.118), 0.006, 0.010), ((-0.258, 0.222, 1.190), 0.006, 0.007)], 0.3)
giro(BLU, [(-0.018, 0.006), (-0.013, 0.013), (0, 0.018), (0.013, 0.013), (0.018, 0.006)], (-0.257, 0.230, 1.202), (0, 0.65, 0.75), 12)
tubo(BLU, (-0.262, 0.108, 0.944), (-0.262, -0.215, 0.950), 0.0048, 6)
tubo(BLU, (-0.262, 0.085, 1.000), (-0.262, 0.108, 0.944), 0.0065, 6)


# pedali e pedane
def pedale(v, x, y, z, larga, lunga):
    """Pianta rigata su un braccio che gira sul fianco del cambio."""
    loft(S, [[Vector((v * q, y + a * lunga / 2, z + a * 0.022 + s)) for a, s in ((-1, -0.006), (1, -0.006), (1, 0.003), (-1, 0.003))] for q in (x - larga / 2, x + larga / 2)])
    for i in range(5):
        a = -0.8 + 0.4 * i
        p = y + a * lunga / 2
        loft(S, [[Vector((v * q, p + s, z + a * 0.022 + h)) for s, h in ((-0.004, 0.002), (0.004, 0.002), (0.002, 0.007), (-0.002, 0.007))] for q in (x - larga / 2 + 0.004, x + larga / 2 - 0.004)])


pedale(1, 0.250, 0.115, 0.770, 0.082, 0.070)
asta(S, [((0.250, 0.110, 0.764), 0.012, 0.008), ((0.232, 0.080, 0.742), 0.010, 0.010), ((0.205, -0.060, 0.752), 0.009, 0.012), ((0.185, -0.165, 0.765), 0.010, 0.016), ((0.150, -0.180, 0.765), 0.014, 0.014)], 0.35)
for x in (0.205, 0.292):
    pedale(-1, x, 0.150, 0.730, 0.078, 0.068)
    asta(S, [((-x, 0.150, 0.724), 0.010, 0.008), ((-x + 0.010, 0.170, 0.690), 0.008, 0.010), ((-x + 0.020, 0.200, 0.600), 0.008, 0.012), ((-x + 0.030, 0.230, 0.545), 0.010, 0.012)], 0.35)
tubo(BLU, (-0.120, 0.230, 0.545), (-0.285, 0.230, 0.545), 0.0130, 10)
for v in (1, -1):                                                              # pedane a costole, attaccate sotto il cambio
    loft(S, [[Vector((v * x, y, z)) for y, z in ((0.205, 0.478), (0.330, 0.478), (0.345, 0.496), (0.330, 0.502), (0.205, 0.502), (0.190, 0.496))] for x in (0.165, 0.345)])
    for i in range(6):
        y = 0.214 + 0.0215 * i
        box(BLU, v * 0.172, v * 0.340, y, y + 0.009, 0.500, 0.508)
    asta(S, [((v * 0.120, 0.268, 0.515), 0.020, 0.034), ((v * 0.170, 0.268, 0.488), 0.020, 0.040)], 0.2)

# sedile di lamiera sulla molla
giro(BLU, [(0.812, 0.044), (0.822, 0.040), (0.824, 0.020), (0.850, 0.018)], (0, 0.673, 0), (0, 0, 1), 16)
molla(S, (0, 0.673, 0.822), (0, 0.673, 0.968), 0.033, 0.0062, 6.5, 10, 5)
asta(S, [((0, 0.470, 0.818), 0.020, 0.010), ((0, 0.520, 0.880), 0.020, 0.007), ((0, 0.600, 0.950), 0.022, 0.006), ((0, 0.680, 0.976), 0.026, 0.006), ((0, 0.890, 0.985), 0.026, 0.005)], 0.2)
SE = B("Parafango_Sedile", ARA)
righe = []
for k, (y, z, wx, labbro) in enumerate(((0.560, 1.012, 0.160, 0.0), (0.575, 1.000, 0.185, 0.010), (0.640, 0.985, 0.218, 0.035), (0.730, 0.980, 0.240, 0.060), (0.810, 0.984, 0.246, 0.082), (0.865, 1.004, 0.246, 0.082), (0.900, 1.045, 0.240, 0.060), (0.922, 1.095, 0.220, 0.040), (0.936, 1.140, 0.175, 0.026), (0.944, 1.168, 0.105, 0.010), (0.946, 1.178, 0.055, 0.002))):
    r = []
    for i in range(13):
        t = -1 + 2 * i / 12
        q = abs(t)
        r.append(SE.verts.new((wx * math.copysign(1 - (1 - q) ** 1.15, t), y - (0.035 * q ** 3 if y > 0.86 else 0), z + labbro * max(0, (q - 0.35) / 0.65) ** 2.2)))
    righe.append(r)
fs = [SE.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(righe, righe[1:]) for i in range(12)]
SE.normal_update()
if sum(f.normal.z for f in fs) < 0:
    bmesh.ops.reverse_faces(SE, faces=fs)
orlo = [r[0].co.copy() for r in righe] + [v.co.copy() for v in righe[-1][1:-1]] + [r[-1].co.copy() for r in reversed(righe)]
tubo_curvo(B("Meccanica", ARA), orlo + [v.co.copy() for v in reversed(righe[0][1:-1])] + [orlo[0]], 0.0045, 5, 1)

# ---------------------------------------------------------------- parafanghi dietro
ESTERNO = [(0.242, 0.935), (0.262, 0.985), (0.325, 1.072), (0.410, 1.148), (0.520, 1.212), (0.640, 1.250), (0.780, 1.266), (0.900, 1.258), (1.010, 1.230), (1.110, 1.178), (1.200, 1.106), (1.265, 1.025), (1.290, 0.940)]
CORDA = [(0.262, 0.915), (0.305, 0.905), (0.345, 0.899), (0.425, 0.873), (0.540, 0.837), (0.660, 0.798), (0.780, 0.796), (0.900, 0.796), (1.030, 0.797), (1.110, 0.834), (1.180, 0.868), (1.245, 0.902), (1.275, 0.922)]
for v in (1, -1):
    P = B("Parafango_Dietro", BLU)
    griglia = []
    c = Vector((0, 0.78, 0.93))
    for j, ((y, z), (yb, zb)) in enumerate(zip(ESTERNO, CORDA)):
        stretto = tab([(0, 0.30), (1, 0.72), (2, 0.93), (3, 1), (9, 1), (10, 0.93), (11, 0.72), (12, 0.30)], j)
        q, b = Vector((0, y, z)), Vector((0, yb, zb))
        d = (q - c).normalized() * min(1.0, (q - b).length / 0.10)            # in punta la lamiera si chiude su se stessa
        riga = [Vector((v * 0.572, 0, 0)) + q - d * 0.030, Vector((v * 0.570, 0, 0)) + q - d * 0.012, Vector((v * 0.545, 0, 0)) + q - d * 0.001, Vector((v * 0.505, 0, 0)) + q, Vector((v * 0.465, 0, 0)) + q - d * 0.010, Vector((v * 0.436, 0, 0)) + q - d * 0.032]
        riga = [Vector((v * (0.420 + (abs(p.x) - 0.420) * stretto), p.y, p.z)) for p in riga]
        g = q - d * 0.066
        riga += [Vector((v * 0.424, 0, 0)) + g] + [Vector((v * (0.420 - 0.004 * t), 0, 0)) + g.lerp(b, t) for t in (0.35, 0.7, 1.0)]
        griglia.append([P.verts.new(p) for p in riga])
    fs = [P.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(griglia, griglia[1:]) for i in range(len(a) - 1)]
    P.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - Vector((v * 0.56, 0.78, 0.92))) * f.calc_area() for f in fs) < 0:
        bmesh.ops.reverse_faces(P, faces=fs)
    # fanale: scatola nera con catarifrangente grande fuori e piccolo dentro
    zf, xf = (1.047, 0.521) if v > 0 else (1.073, 0.515)
    pr = [(0.030, 0.062), (0.052, 0.030), (0.056, 0.0), (0.052, -0.030), (0.030, -0.062), (0.008, -0.066), (-0.030, -0.052), (-0.060, -0.028), (-0.066, 0.0), (-0.060, 0.028), (-0.030, 0.052), (0.008, 0.066)]
    cx = xf - 0.018
    loft(B("Meccanica", NERO), [[Vector((v * (cx - x * k), y, zf + z * k)) for x, z in pr] for y, k in ((1.355, 0.70), (1.365, 0.92), (1.420, 0.96), (1.424, 0.93))])
    giro("fanale_rosso", [(1.422, 0.027), (1.429, 0.026), (1.432, 0.018)], (v * (cx + 0.024), 0, zf), (0, 1, 0), 16, "Fanali")
    giro("fanale_rosso", [(1.422, 0.017), (1.436, 0.017), (1.440, 0.012)], (v * (cx - 0.031), 0, zf), (0, 1, 0), 14, "Fanali")
    for z in (0.040, -0.040):
        vite(B("Meccanica", CROMO), (v * (cx + 0.002), 1.423, zf + z), (0, 1, 0), 0.004, 0.003)
    asta(S, [((v * 0.500, 1.220, zf - 0.010), 0.022, 0.003), ((v * 0.500, 1.300, zf), 0.022, 0.003), ((v * 0.500, 1.360, zf), 0.022, 0.003)], 0.2)
# portatarga a sinistra
box(BLU, 0.225, 0.462, 1.372, 1.378, 0.985, 1.145, 0.002)

off.consegna(angolo=40)
