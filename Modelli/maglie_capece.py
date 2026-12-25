"""
Monumento a Francesca Capece (Maglie, Piazza Aldo Moro, davanti al Municipio): piedistallo di marmo venato con una fascia di foglie d'acanto, festoni di
frutta e due scudi in rilievo; in cima il gruppo di marmo, una signora anziana con la cuffia seduta su una poltrona e un ragazzo in piedi che da lei
riceve un libro e una croce e tiene uno scudo; attorno una cancellata bassa di ferro coi ricci.

    blender -b Modelli/maglie_capece.blend --python Modelli/maglie_capece.py [-- bozza] [-- pietra]
    blender -b Modelli/maglie_capece.blend --python Tools/blender_landmark.py -- esporta

Misure: quattro foto con le camere risolte insieme (Tools/sorgenti/maglie_capece/misure.json). Fonti e stime: LEGGIMI.md nella stessa cartella.
Coordinate come nelle misure: origine al centro, x verso ovest (destra di chi legge la dedica), z dalla piazza, d verso nord (la dedica), in metri veri.
Scelte dell'utente: gruppo come quello vero, con visi generici (quelli dei passanti) e una tunica corta addosso al ragazzo, che nel vero ha solo un panno.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, lathe  # noqa: E402
from scultura import posa  # noqa: E402
from statue import Ricalco, alleggerisci, catena, curva, dipingi, filo, foglia, gira, ingombro, patina, testa, tronco  # noqa: E402

ID = "maglie_capece"
MA = "cap_marmo"                                                       # il gruppo
DA, BA, CO, FO, FS = "cap_dado", "cap_base", "cap_cornici", "cap_foglie", "cap_foglie_ombra"
LE, FE, RI, AC = "cap_lettere", "cap_ferro", "cap_rilievi", "cap_acanto"
kit.COLORS.update({MA: (0.800, 0.775, 0.720), DA: (0.720, 0.705, 0.680), BA: (0.725, 0.715, 0.695), CO: (0.770, 0.750, 0.705),
                   FO: (0.765, 0.745, 0.700), FS: (0.590, 0.565, 0.515), LE: (0.120, 0.115, 0.110), FE: (0.150, 0.150, 0.160), RI: (0.755, 0.735, 0.700), AC: (0.775, 0.755, 0.710)})
kit.TILE.update({MA: 1.9, DA: 1.9, BA: 2.3, CO: 2.0, FO: 1.2, FS: 1.2, LE: 0.8, FE: 0.8, RI: 1.9, AC: 1.0})
S = scultura.scolpisci
SX = (-1, 1)
# quote e mezze misure (x, d) lette sulle foto
PL, GRA, ZO, TO, D0, D1, TOP = 0.105, 0.516, 1.004, 1.315, 1.369, 2.416, 3.225


def lati(f):
    """la stessa faccia sui quattro lati: 0 = nord (la dedica), 1 = ovest (a destra di chi legge), 2 = sud, 3 = est. f(k, mezza larghezza, sporgenza)."""
    for k in range(4):
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        kit.frame[:] = [0.0, 0.0, c, s, s, -c]
        f(k)
    kit.set_origin()


MZ = lambda k, a, b: (a, b) if k % 2 == 0 else (b, a)                 # mezza larghezza e sporgenza della faccia k di un blocco a x b


def rada(pt, gradi=24, largo=0.16):
    """linea morbida con pochi punti: fitti solo dove gira."""
    q = [np.array(p) for p in curva(pt, 0.012)]
    out = [q[0]]
    for a, b in zip(q[1:-1], q[2:]):
        u, w = a - out[-1], b - a
        c = float(u @ w) / max(1e-12, np.linalg.norm(u) * np.linalg.norm(w))
        if math.degrees(math.acos(max(-1.0, min(1.0, c)))) > gradi / 2 or np.linalg.norm(u) > largo:
            out.append(a)
    return [tuple(p) for p in out + [q[-1]]]


def tubo(mat, pt, r0, r1=None, lati=4, gradi=44):
    posa(mat, filo(rada(pt, gradi), r0, r1, lati)[0][1:], 0, 0, 0)


# ---- piedistallo ---------------------------------------------------------------------------------------------------------
def pietra(sol):
    sol(True)
    tronco(BA, [(-0.15, 1.872, 1.987), (PL - 0.015, 1.872, 1.987), (PL, 1.857, 1.972)])
    tronco(BA, [(PL - 0.01, 1.222, 1.356), (GRA - 0.012, 1.222, 1.356), (GRA, 1.210, 1.344)])
    tronco(BA, [(GRA - 0.01, 0.893, 1.030), (ZO - 0.010, 0.893, 1.030), (ZO, 0.883, 1.020)])
    sol(False)
    ingombro(-0.72, 0.72, ZO, TOP, -0.86, 0.86)
    ingombro(-0.60, 0.86, TOP, 5.0, -0.72, 0.60)
    tronco(BA, [(ZO - 0.01, 0.872, 1.009), (1.030, 0.872, 1.009), (1.036, 0.862, 0.999)])
    tronco(CO, [(1.02, *GOLA(1.0))] + [(PZ(t), *GOLA(t)) for t in (0.86, 0.70, 0.52, 0.34, 0.18, 0.07, 0.0)] + [(1.285, 0.640, 0.765)])
    a, b = 0.648, 0.772                                                # toro sotto il dado
    tronco(CO, [(1.272 + 0.044 * (1 - math.cos(t)), a + 0.043 * math.sin(t), b + 0.043 * math.sin(t)) for t in (math.pi * i / 7 for i in range(8))] + [(D0, 0.638, 0.762), (D0 + 0.016, 0.632, 0.757)])
    tronco(DA, [(D0 - 0.01, 0.629, 0.754), (D1 + 0.01, 0.609, 0.734)])
    tronco(CO, [(D1 - 0.002, 0.612, 0.738)] + [(D1 + 0.006 + 0.022 * (1 - math.cos(t)), 0.612 + 0.026 * math.sin(t), 0.738 + 0.026 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))] + [(2.474, 0.612, 0.737), (2.486, 0.603, 0.728)])
    tronco(RI, [(2.48, 0.600, 0.725), (2.655, 0.600, 0.725)])          # fregio
    q = [(2.650, 0.606, 0.731), (2.655, 0.622, 0.747), (2.667, 0.622, 0.747), (2.672, 0.640, 0.770), (2.692, 0.668, 0.802), (2.717, 0.690, 0.824), (2.741, 0.700, 0.834), (2.752, 0.702, 0.836), (2.754, 0.762, 0.897)]
    q += [(2.803, 0.764, 0.899), (2.806, 0.772, 0.908), (2.818, 0.774, 0.910), (2.832, 0.776, 0.912), (2.850, 0.786, 0.923), (2.866, 0.798, 0.935), (2.876, 0.804, 0.942), (2.890, 0.804, 0.942), (2.894, 0.796, 0.934)]
    q += [(2.930, 0.734, 0.866), (2.975, 0.685, 0.812), (3.030, 0.647, 0.771), (3.085, 0.624, 0.746), (3.121, 0.616, 0.737)]
    tronco(CO, q)
    tronco(CO, [(3.112, 0.608, 0.729), (3.124, 0.613, 0.734), (TOP - 0.008, 0.615, 0.734), (TOP, 0.607, 0.726)])
    lati(faccia)


PZ = lambda t: 1.262 - 0.232 * t                                       # fascia d'acanto: t = 0 in alto, 1 in basso
GP = [(0.0, 0.0), (0.12, 0.052), (0.30, 0.092), (0.50, 0.124), (0.70, 0.160), (0.86, 0.196), (1.0, 0.232)]


def SP(t):
    """quanto sporge la fascia d'acanto alla quota t: gonfia in alto, poi si apre in basso."""
    return float(np.interp(t, *zip(*GP)))


def GOLA(t):
    return 0.632 + SP(t), 0.757 + SP(t) * 1.03


def faccia(k):
    a, s = MZ(k, 0.630, 0.755)
    foglie(k)
    festoni(k)
    if k == 0:
        for testo, x0, x1, z, h in (("A", -0.05, 0.05, 2.102, 0.076), ("FRANCESCA", -0.462, 0.072, 1.976, 0.078), ("CAPECE", 0.142, 0.473, 1.976, 0.078), ("MDCCCXCIX", -0.222, 0.225, 1.862, 0.066)):
            scritta(LE, testo, x0, x1, z, h, 0.7475, 0.012, fine=2)
    if k % 2:
        scudo(1 if k == 1 else -1, ["LUCE", "INTELLETTUAL", "PIENA", "D'AMORE"] if k == 1 else ["EGO PLANTAVI\u2026", "SED DEUS", "INCREMENTUM", "DEDIT"])


def scritta(mat, testo, x0, x1, zc, alto, d, spesso, riempi=True, fine=1):
    """lettere in rilievo vero, larghe da x0 a x1 (o centrate, alte `alto`, se riempi = False)."""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.resolution_u, cu.extrude = testo, fine, 0.5
    f = next((p for p in ("C:/Windows/Fonts/timesbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") if os.path.exists(p)), None)
    if f:
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([tuple(q.co) for q in me.vertices])
    a, b = v.min(0), v.max(0)
    kz = alto / (b[1] - a[1])
    kx = (x1 - x0) / (b[0] - a[0]) if riempi else min(kz * 0.92, (x1 - x0) / (b[0] - a[0]))
    m = (a + b) / 2
    kit.add(mat, [kit.P((x0 + x1) / 2 + (q[0] - m[0]) * kx, zc + (q[1] - m[1]) * kz, d + spesso / 2 + q[2] * spesso) for q in v], [list(p.vertices) for p in me.polygons if p.center.z > -0.49])
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def foglie(k):
    """fascia d'acanto: foglie rovesciate, ognuna un petalo gonfio col bordo ondulato in basso; i lobi e i buchi del trapano sono dipinti (acanto())."""
    a0, s0 = MZ(k, 0.632, 0.757)
    n = 8 if k % 2 == 0 else 9
    U, T = (-0.5, -0.36, -0.18, 0.0, 0.18, 0.36, 0.5), (0.0, 0.14, 0.32, 0.52, 0.72, 0.88, 0.985)
    for i in range(n):
        v = []
        for t in T:
            m = a0 + SP(t)
            for j, u in enumerate(U):
                gonfio = (0.030 * math.cos(math.pi * u) ** 0.7 + (0.008 if j == 3 else 0.0)) * min(1.0, 0.35 + t) if abs(u) < 0.5 else 0.0
                orlo = 0.018 * abs(math.sin(math.pi * (u + 0.5) * 3)) * (t > 0.95)
                v.append(kit.P((-1 + 2 * (i + 0.5 + u) / n) * (m + 0.006), PZ(t) - orlo * 0.5 - gonfio * 0.3, s0 + SP(t) * 1.02 + 0.006 + gonfio * (1.25 if t > 0.95 else 1.0)))
        c = len(U)
        f = [[c * r + j, c * r + j + 1, c * r + c + j + 1, c * r + c + j] for r in range(len(T) - 1) for j in range(c - 1)]
        k0 = len(v)
        v += [kit.P((-1 + 2 * (i + 0.5 + u) / n) * (a0 + SP(1.0)), PZ(1.0) - 0.004, s0 + SP(0.97)) for u in U]          # sotto l'orlo, fin sullo zoccolo
        f += [[c * (len(T) - 1) + j, c * (len(T) - 1) + j + 1, k0 + j + 1, k0 + j] for j in range(c - 1)]
        kit.add(AC, v, [q[::-1] for q in f])


def acanto_uv(ob):
    """ogni foglia prende tutta la figura dipinta: u da un bordo all'altro, v dall'alto in basso."""
    me, m = ob.data, ob.data.materials.find(AC)
    uv = me.uv_layers[0].data
    for p in me.polygons:
        if p.material_index != m:
            continue
        # lato (0-3) dalla normale in pianta, poi posizione lungo il lato
        x, y = p.center.x, -p.center.y
        for li in p.loop_indices:
            q = me.vertices[me.loops[li].vertex_index].co
            z = q.z
            tt = max(0.0, min(1.0, (1.262 - z) / 0.250))
            sx, sd = abs(p.normal.x), abs(p.normal.y)
            if sd >= sx:
                m0, a, n = 0.638 + SP(min(1, (1.262 - z) / 0.232)), q.x * (1 if y > 0 else -1), 8
            else:
                m0, a, n = 0.763 + SP(min(1, (1.262 - z) / 0.232)), q.y * (1 if x > 0 else -1), 9
            uv[li].uv = ((a / m0 + 1) / 2 * n, 1.0 - tt)


def acanto(n=256):
    """una foglia d'acanto vista di fronte, con la punta in basso: quattro giri di lobi, ognuno con l'ombra sotto e i solchi verso il nervo."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    y = 1 - y                                                          # y = 0 in alto (attacco), 1 in basso (punta)
    x = np.abs(x - 0.5)
    l = 0.80 + 0.06 * y
    l = l * (1 - 0.20 * np.clip((x - 0.42) / 0.08, 0, 1))              # fra una foglia e l'altra e' buio
    for t0, t1, largo in ((0.40, 1.03, 0.54), (0.20, 0.79, 0.47), (0.06, 0.53, 0.37), (-0.06, 0.30, 0.25)):
        forma, luce = np.zeros((n, n)), np.zeros((n, n))
        for kk in range(5):                                            # lobi a ventaglio, dal nervo verso fuori
            a = kk / 4
            px, py = largo * (0.06 + 0.86 * math.sin(a * 1.45)), t1 - (t1 - t0) * 0.52 * a ** 1.6
            qx, qy = 0.0, t0
            ux, uy = px - qx, py - qy
            ln = math.hypot(ux, uy)
            s = ((x - qx) * ux + (y - qy) * uy) / ln ** 2
            e = np.abs((x - qx) * uy - (y - qy) * ux) / ln
            w = (0.030 + 0.050 * np.clip(s, 0, 1) ** 1.5) * (0.55 + largo)
            m = np.where(s < 1 - w / ln, e / np.maximum(w, 1e-6), np.hypot(x - px * (1 - 0.05 / ln), (y - py) + 0.05 * uy / ln) / 0.05)
            m = np.where(s < 0, 9.0, m)
            q = np.clip((1.0 - m) * 6, 0, 1)
            lum = 0.86 + 0.16 * np.clip(1 - m, 0, 1) ** 0.6 + 0.16 * np.clip(s - 0.55, 0, 1)
            luce, forma = np.where(q > forma, lum, luce), np.maximum(forma, q)
        ombra = np.maximum.reduce([np.roll(forma, k, 0) for k in (-3, -6, -9, -12)])       # indietro nelle righe = verso il basso
        l = l * (1 - 0.30 * np.clip(ombra - forma, 0, 1))
        l = l * (1 - forma) + luce * forma
    l = l * (1 + 0.22 * np.exp(-(x / 0.018) ** 2) - 0.14 * np.exp(-((x - 0.035) / 0.010) ** 2) * (y < 0.9))
    for g in (0.17, 0.32, 0.52, 0.72):                                 # buchi del trapano
        for dx, dy in ((0.06, 0.03), (0.13, -0.005)):
            l = l * (1 - 0.45 * np.exp(-(((x - dx * (0.5 + g)) / 0.012) ** 2 + ((y - g - dy) / 0.020) ** 2)))
    return np.clip(l, 0.3, 1.12)


def pomo(x, z, d, r, n=6):
    v = [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n), d) for i in range(n)]
    v += [(x + 0.74 * r * math.cos(2 * math.pi * (i + 0.5) / n), z + 0.74 * r * math.sin(2 * math.pi * (i + 0.5) / n), d + 0.72 * r) for i in range(n)] + [(x, z, d + 1.02 * r)]
    f = [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)]
    return v, f


def frutta(k, x0, x1, z0, s, seme):
    """festone fra due fiocchi, da x0 a x1: foglie lunghe dai capi, poi frutti sempre piu' grossi verso la pancia."""
    rng, L, m = random.Random(seme), x1 - x0, (x0 + x1) / 2
    riga = lambda t: (m + t * L * 0.47, z0 - 0.118 * (1 - abs(t) ** 2.2))
    pt = [riga(t / 6) for t in range(-5, 6)]
    posa(FO, filo([(x, z, s + 0.004) for x, z in pt], 0.020, None, 5)[0][1:], 0, 0, 0)
    for g in SX:
        for t, a, l in ((0.98, 0.0, 0.075), (0.92, 0.45, 0.070), (0.92, -0.45, 0.070), (0.80, 0.30, 0.066), (0.78, -0.35, 0.066), (0.66, 0.5, 0.060), (0.62, -0.5, 0.060)):
            x, z = riga(g * t)
            x2, z2 = riga(g * (t - 0.12))
            b = math.atan2(z2 - z, x2 - x) + a
            foglia(FO, (x, z, s + 0.018), (x + l * math.cos(b), z + l * math.sin(b), s + 0.026), 0.017, (0, 0, 1), 0.010)
    for t, w, r in [(-0.52, 0, 0.018), (0.52, 0, 0.018), (-0.40, 0.5, 0.021), (-0.40, -0.5, 0.019), (0.40, 0.5, 0.020), (0.40, -0.5, 0.021), (-0.25, 0.6, 0.022), (-0.25, -0.6, 0.026), (0.25, 0.6, 0.025), (0.25, -0.6, 0.022),
                    (-0.08, 0.8, 0.021), (-0.09, -0.5, 0.029), (0.09, -0.8, 0.022), (0.08, 0.4, 0.028), (0.0, -1.5, 0.018), (-0.17, 0.0, 0.020), (0.17, 0.0, 0.021)]:
        x, z = riga(t + rng.uniform(-0.02, 0.02))
        v, f = pomo(x, z + w * 0.022 + rng.uniform(-0.004, 0.004), s + 0.010 + 0.010 * (1 - abs(t)), r)
        kit.add(FO, [kit.P(*q) for q in v], f)


def nastri():
    """i due capi di nastro increspati che dal fiocco corrono sopra il festone."""
    q = []
    for s in SX:
        q += catena([(s * 0.44, 0.03, 0.0), (s * 0.36, -0.005, 0.014), (s * 0.30, 0.012, 0.004), (s * 0.23, -0.035, 0.014), (s * 0.17, -0.020, 0.002), (s * 0.10, -0.075, 0.012)], 0.020, 0.013)
    return S("cap_nastri", q, 0.0115, 150, 0)


def fiocco():
    """nodo con due cocche in su e una nappa che pende."""
    q = [("u", (0, 0, 0.022), (0.022, 0.022, 0.018))]
    for s in SX:
        q += catena([(0, 0, 0.016), (s * 0.030, 0.026, 0.026), (s * 0.052, 0.018, 0.018), (s * 0.034, -0.004, 0.016), (0, 0, 0.016)], 0.010, 0.010)
    q += catena([(0, -0.010, 0.020), (0.002, -0.055, 0.026), (0, -0.092, 0.020)], 0.014, 0.024) + catena([(0, -0.10, 0.018), (0.004, -0.128, 0.012)], 0.015, 0.010)
    return S("cap_fiocco", q, 0.0062, 190, 0)


def festoni(k):
    a, s = MZ(k, 0.600, 0.725)
    if k % 2 == 0:                                                     # davanti e dietro: due festoni e la tavoletta col titolo
        box(CO, -0.112, 0.118, 2.494, 2.648, s - 0.01, s + 0.020)
        for g in SX:
            box(CO, *sorted((0.003 + g * 0.112, 0.003 + g * 0.142)), 2.530, 2.612, s - 0.01, s + 0.014)
            box(CO, *sorted((0.003 + g * 0.140, 0.003 + g * 0.156)), 2.517, 2.626, s - 0.01, s + 0.018)
        scritta(RI, "LETTERE" if k == 0 else "RELIGIONE", -0.092, 0.098, 2.572, 0.040, s + 0.020, 0.005)
        campi, nodi = ((-a, -0.150), (0.156, a)), ()
    else:
        p = 2 * a / 3
        campi, nodi = tuple((-a + i * p, -a + (i + 1) * p) for i in range(3)), (-p / 2, p / 2)
    for i, (x0, x1) in enumerate(campi):
        frutta(k, x0, x1, 2.618, s, 7 * k + i)
        v, f = nastri()
        c, m = x1 - x0, (x0 + x1) / 2
        kit.add(FO, [kit.P(m + x * c, 2.628 + h * 0.40, s + max(-0.01, e) * 0.42) for x, h, e in v], f)
    for x in nodi:
        posa(FO, fiocco(), x, 2.618, s - 0.004)
    # sullo spigolo il fiocco sta di sbieco, a cavallo dei due lati
    salva = list(kit.frame)
    v, f = fiocco()
    kit.add(FO, [kit.P(a + (x * 0.7071 - (e - 0.004) * -0.7071) - 0.004, 2.622 + h, s + (e - 0.004) * 0.7071 - x * 0.7071 - 0.004) for x, h, e in v], f)
    kit.frame[:] = salva


def scudo(s, righe):
    """fianchi: scudo a mandorla in rilievo con la rosetta a spirale, un ramo d'alloro che esce in alto e una palma in basso. s = -1 specchia."""
    d = lambda z: 0.6295 - 0.0190 * (z - D0) / (D1 - D0)               # il dado è appena rastremato
    q = [(-0.286, 1.962), (-0.258, 2.062), (-0.170, 2.150), (0.0, 2.196)]
    q = q + [(-x, z) for x, z in q[-2::-1]] + [(0.276, 1.850), (0.232, 1.720), (0.150, 1.580), (0.066, 1.475), (0.0, 1.414), (-0.066, 1.475), (-0.150, 1.580), (-0.232, 1.720), (-0.276, 1.850)]
    q = scultura.curva(q + [q[0]], 2)[:-1]
    m = (0.0, 1.88)
    giro = lambda kk, e: [kit.P(m[0] + (x - m[0]) * kk, m[1] + (z - m[1]) * kk, d(z) + e) for x, z in q]
    v, n = giro(1.0, -0.004) + giro(1.0, 0.016) + giro(0.965, 0.024) + giro(0.5, 0.030), len(q)
    f = lambda i: [[n * i + j, n * i + n + j, n * i + n + (j + 1) % n, n * i + (j + 1) % n] for j in range(n)]
    kit.add(FS, giro(1.022, 0.0015) + giro(0.99, 0.0025), f(0))        # l'ombra scura che gira attorno al bordo
    kit.add(FS, v, f(0))
    kit.add(RI, v, f(1))
    kit.add(DA, v, f(2) + [list(range(3 * n, 4 * n))[::-1]])
    z = 2.040 if len(righe) == 4 else 2.0
    for r, (testo, largo, alto) in enumerate(zip(righe, (0.16, 0.42, 0.19, 0.25) if s > 0 else (0.42, 0.29, 0.38, 0.17), (0.052,) * 4)):
        scritta(RI, testo, -largo / 2, largo / 2, z - 0.093 * r, alto, d(z - 0.093 * r) + 0.0275 - 0.004 * (r in (0,)), 0.007)
    posa(RI, filo(curva([(0.0, 2.300, d(2.3) + 0.012)] + [(s * (0.010 + 0.0055 * t) * math.sin(t), 2.300 + (0.010 + 0.0055 * t) * math.cos(t), d(2.3) + 0.012 - 0.0008 * t) for t in (0.7 * i for i in range(1, 13))], 0.05), 0.016, 0.013, 5)[0][1:], 0, 0, 0)
    tubo(RI, [(0.0, 2.255, d(2.25) + 0.004), (0.004 * s, 2.215, d(2.2) + 0.006), (0.0, 2.19, d(2.2) + 0.006)], 0.016, 0.012)
    su = (0, 0, 1)
    P = lambda x, z, e=0.007: (s * x, z, d(z) + e)
    # alloro: due rametti che escono da dietro lo scudo in alto a sinistra e uno sotto
    for ramo in ([(-0.24, 2.075), (-0.35, 2.17), (-0.47, 2.225), (-0.575, 2.238)], [(-0.24, 2.10), (-0.32, 2.225), (-0.385, 2.33)]):
        tubo(RI, [P(*p) for p in ramo], 0.0065, 0.003, 4)
        for (x0, z0), (x1, z1) in zip(ramo, ramo[1:]):
            for t in (0.25, 0.8):
                x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                a = math.atan2(z1 - z0, x1 - x0)
                for g in SX:
                    b = a + g * 0.52
                    foglia(RI, P(x, z), P(x + 0.118 * math.cos(b), z + 0.118 * math.sin(b), 0.013), 0.0125, su, 0.008)
        x, z = ramo[-1]
        foglia(RI, P(x, z), P(x + 0.07 * math.cos(a), z + 0.07 * math.sin(a), 0.010), 0.011, su, 0.008)
    for a, b in (((-0.27, 2.03), (-0.465, 2.085)), ((-0.30, 1.93), (-0.45, 1.945)), ((-0.30, 1.90), (-0.40, 1.905))):
        foglia(RI, P(*a), P(*b, 0.012), 0.013, su, 0.009)
    # palma: dal gambo in basso a destra sale lungo lo scudo
    ramo = [(0.455, 1.420), (0.375, 1.530), (0.300, 1.700), (0.285, 1.900)]
    tubo(RI, [P(*p) for p in ramo], 0.011, 0.005, 4)
    for x, z, a, l in ((0.40, 1.50, 1.22, 0.23), (0.375, 1.53, 1.40, 0.30), (0.35, 1.585, 1.32, 0.33), (0.33, 1.64, 1.22, 0.36), (0.315, 1.70, 1.12, 0.30), (0.395, 1.50, 2.9, 0.14), (0.36, 1.56, 2.7, 0.14), (0.34, 1.62, 2.55, 0.13)):
        foglia(RI, P(x, z), P(x + l * math.cos(a), z + l * math.sin(a), 0.014), 0.013, su, 0.010)


# ---- cancellata ----------------------------------------------------------------------------------------------------------
def cancellata(sol):
    ax, ad = 2.014, 2.154
    for sx in SX:
        for sd in SX:
            x, d = sx * ax, sd * ad
            c = [(-0.05, 0.068), (0.060, 0.068), (0.072, 0.060)]
            lathe(FE, x, d, 0, c, seg=12)
            lathe(FE, x, d, 0, [(0.06, 0.056), (0.96, 0.052)], seg=20, folds=(10, 0.10, 99.0))
            for z in (0.250, 0.603):
                lathe(FE, x, d, z - 0.022, [(0, 0.056), (0.008, 0.068), (0.036, 0.068), (0.044, 0.056)], seg=12)
            lathe(FE, x, d, 0, [(0.945, 0.056), (0.958, 0.072), (1.030, 0.072), (1.040, 0.064), (1.080, 0.062), (1.100, 0.054), (1.135, 0.034), (1.160, 0.022), (1.178, 0.024)], seg=12)
            lathe(FE, x, d, 0, [(1.176, 0.024), (1.250, 0.078), (1.262, 0.078), (1.342, 0.004)], seg=4)
    sol(True)
    for sx in SX:
        box_urto(sx * ax, 0.0, 0.045, ad + 0.05)
    for sd in SX:
        box_urto(0.0, sd * ad, ax - 0.05, 0.045)
    sol(False)
    lati(ringhiera)


def box_urto(x, d, a, b):
    ingombro(x - a, x + a, -0.05, 1.06, d - b, d + b)


def ringhiera(k):
    a, d = MZ(k, 2.014, 2.154)
    F = lambda pt, r=0.0125: tubo(FE, [(x, z, d) for x, z in pt], r * 1.12)
    p = a - 0.045
    kit.tube(FE, (-p, 0.998, d), (p, 0.998, d), 0.0215, seg=8)
    kit.tube(FE, (-p, 0.268, d), (p, 0.268, d), 0.0195, seg=8)
    # boccioli in mezzo al corrimano
    prof = [(0.445, 0.021), (0.435, 0.034), (0.400, 0.030), (0.330, 0.042), (0.270, 0.060), (0.215, 0.068), (0.165, 0.060), (0.140, 0.040), (0.128, 0.050), (0.112, 0.050), (0.102, 0.034), (0.088, 0.034), (0.080, 0.050), (0.060, 0.080), (0.030, 0.098)]
    prof = [(-x, r) for x, r in prof] + [(x, r) for x, r in prof[::-1]]
    n = 10
    v = [kit.P(x, 0.998 + r * math.sin(t), d + r * math.cos(t)) for x, r in prof for t in (2 * math.pi * i / n for i in range(n))]
    kit.add(FE, v, [[n * i + j, n * i + (j + 1) % n, n * i + n + (j + 1) % n, n * i + n + j] for i in range(len(prof) - 1) for j in range(n)])
    # targa con tre anelli, bombata, con la punta sul corrente basso
    c = [(-0.160, 0.766), (-0.085, 0.748), (0.0, 0.743), (0.085, 0.748), (0.160, 0.766), (0.156, 0.62), (0.158, 0.42), (0.110, 0.372), (0.050, 0.352), (0.012, 0.284), (-0.012, 0.284), (-0.050, 0.352), (-0.110, 0.372), (-0.158, 0.42), (-0.156, 0.62)]
    for e, g in ((0.010, 1), (-0.010, -1)):
        v = [kit.P(x, z, d + e) for x, z in c] + [kit.P(0, 0.58, d + e + g * 0.022)]
        kit.add(FE, v, [[i, (i + 1) % len(c), len(c)] for i in range(len(c))])
    v = [kit.P(x, z, d + e) for e in (-0.010, 0.010) for x, z in c]
    kit.add(FE, v, [[i, (i + 1) % len(c), len(c) + (i + 1) % len(c), len(c) + i] for i in range(len(c))])
    for x, z in ((0.0, 0.612), (-0.052, 0.520), (0.052, 0.520)):
        tubo(FE, [(x + 0.056 * math.cos(t), z + 0.056 * math.sin(t), d + 0.026) for t in (2 * math.pi * i / 10 for i in range(11))], 0.0085, None, 3, 60)
    for s in SX:
        G = lambda pt: [(s * x, z) for x, z in pt]
        q = lambda pt: [(s * (a - 2.014 + x) if x > 0.9 else s * x, z) for x, z in pt]
        # i due ricci lunghi e quello piccolo accanto al palo
        F(q([(1.945, 0.585), (1.900, 0.690), (1.797, 0.813), (1.640, 0.916), (1.468, 0.962), (1.297, 0.970), (1.190, 0.935), (1.105, 0.905), (1.048, 0.925), (1.045, 0.962), (1.078, 0.958)]))
        F(q([(1.940, 0.975), (1.774, 0.968), (1.670, 0.923), (1.537, 0.867), (1.392, 0.800), (1.278, 0.791), (1.202, 0.840), (1.190, 0.900), (1.250, 0.905), (1.305, 0.862), (1.280, 0.826), (1.245, 0.846)]))
        F(q([(1.945, 0.900), (1.875, 0.945), (1.800, 0.940), (1.765, 0.900), (1.795, 0.862), (1.830, 0.880), (1.818, 0.905)]), 0.011)
        F(q([(1.955, 0.600), (1.905, 0.610), (1.880, 0.720), (1.822, 0.800), (1.760, 0.795), (1.752, 0.755), (1.780, 0.750)]), 0.011)
        # attorno alla targa
        F(G([(0.372, 0.880), (0.392, 0.856), (0.430, 0.872), (0.438, 0.915), (0.392, 0.955), (0.315, 0.940), (0.284, 0.852), (0.296, 0.696), (0.272, 0.545), (0.205, 0.420), (0.140, 0.300)]), 0.0135)
        F(G([(0.290, 0.800), (0.250, 0.885), (0.170, 0.938), (0.080, 0.938), (0.014, 0.890), (0.010, 0.815), (0.065, 0.758), (0.135, 0.785), (0.145, 0.850), (0.095, 0.882), (0.056, 0.845), (0.085, 0.812)]), 0.0125)
        F(G([(0.060, 0.302), (0.130, 0.345), (0.205, 0.425), (0.290, 0.440), (0.365, 0.395), (0.355, 0.305), (0.295, 0.278), (0.245, 0.318), (0.262, 0.362), (0.305, 0.350)]), 0.0125)
        # sotto il corrente
        F(G([(0.0, 0.250), (0.090, 0.236), (0.180, 0.195), (0.245, 0.110), (0.300, 0.035), (0.365, 0.010), (0.415, 0.055), (0.385, 0.100), (0.350, 0.078)]), 0.0125)
        F(G([(0.205, 0.165), (0.225, 0.080), (0.165, 0.008), (0.090, 0.040), (0.085, 0.105), (0.140, 0.125), (0.160, 0.085)]), 0.0115)


# ---- gruppo di marmo -----------------------------------------------------------------------------------------------------
E0 = 3.215                                                             # piano su cui poggiano le figure
_T, _N, _B, _O = (Ricalco(ID, n) for n in ("trequarti", "nord", "sotto", "ovest"))
U = lambda p, r, inc=0.0: ("u", p, r, inc)
C = lambda pt, r0, r1=None: catena(pt, r0, r1)
W = lambda pt, r0, r1=None, passo=0.03: filo(curva(pt, passo), r0, r1)


def terna(giro):
    """assi di un busto voltato di `giro` gradi verso ovest: L(p, a, z, b) = punto a spostato di lato e b in avanti dal centro p = (x, d)."""
    c, s = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    return lambda p, a, z, b: (p[0] + a * c + b * s, z, p[1] - a * s + b * c)


def sezioni(giri, n=40):
    """pelle chiusa per contorni in pianta: giri = [(z, [(x, d), ...])] dal basso in alto, ognuno ripassato morbido con n punti."""
    v = []
    for z, pt in giri:
        q = np.array(pt + pt[:3], float)
        L = []
        for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
            for i in range(8):
                t = i / 8
                L.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
        L = np.array(L + [L[0]])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
        w = np.linspace(0, s[-1], n, endpoint=False)
        X, D = np.interp(w, s, L[:, 0]), np.interp(w, s, L[:, 1])
        k = int(np.argmax(-D * 1000 + X))                              # si parte sempre dal punto piu' indietro: le colonne restano dritte
        v += [(X[(k + i) % n], z, D[(k + i) % n]) for i in range(n)]
    m = len(giri)
    f = [(n * i + k, n * i + (k + 1) % n, n * i + n + (k + 1) % n, n * i + n + k) for i in range(m - 1) for k in range(n)]
    return [("m", v, f + [tuple(range(n))[::-1], tuple(range(n * m - n, n * m))])]


def liscia_(pezzo, giri):
    """media coi vicini, a passi avanti e indietro: toglie i denti senza sgonfiare."""
    v, f = np.array(pezzo[0], float), pezzo[1]
    e = np.array([(q[i], q[(i + 1) % len(q)]) for q in f for i in range(len(q))])
    e = np.unique(np.sort(e, 1), axis=0)
    n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for i in range(2 * giri):
        s = np.zeros_like(v)
        for j in range(3):
            s[:, j] = np.bincount(e[:, 0], v[e[:, 1], j], len(v)) + np.bincount(e[:, 1], v[e[:, 0], j], len(v))
        v = v + (0.55 if i % 2 == 0 else -0.50) * (s / np.maximum(n, 1) - v)
    return [tuple(q) for q in v], f


def gruppo():
    corpi = {}

    def corpo(nome, q, voxel, tris, liscia=2, forza=0.25, passo=1.0, t=(), n=(), dopo=6):
        """t, n = pieghe lette sulla foto di tre quarti e su quella da nord: (larga in pixel, alta in centimetri, (px, py), ...)"""
        p = S("cap_" + nome, q, voxel, 10 ** 6 if t or n else tris, liscia)
        for foto, righe in ((_T, t), (_N, n)):
            if righe:
                p = foto.scolpisci_pieghe(p, [(pt, w, h / 100) for w, h, *pt in righe], 6 if foto is _T else 2.2)
        if t or n:
            p = alleggerisci(liscia_(p, dopo), int(tris * 0.9))
        corpi[nome] = grezza(p, forza, passo)
        posa(MA, corpi[nome], 0, 0, 0)

    poltrona(corpo)
    signora(corpo)
    ragazzo(corpo)
    scudo_grande(corpo)


def poltrona(corpo):
    """poltrona stile impero: due erme alate con la mensola fanno i braccioli, lo schienale alto si apre in fuori coi capi arrotolati."""
    for s, x, d in ((1, 0.420, 0.055), (-1, -0.570, 0.130)):
        box(MA, x - 0.060, x + 0.060, E0 - 0.02, 3.290, d - 0.52, d + 0.055)
        lathe(MA, x, d, 0, [(3.28, 0.050), (3.40, 0.040), (3.56, 0.047), (3.60, 0.058)], seg=8)
        for z0, z1, a in ((3.595, 3.625, 0.062), (3.625, 3.700, 0.050), (3.700, 3.735, 0.066)):
            box(MA, x - a, x + a, z0, z1, d - 0.30, d + a)
        for z0, z1, a in ((4.000, 4.022, 0.052), (4.022, 4.060, 0.060), (4.060, 4.085, 0.068)):
            box(MA, x - a, x + a, z0, z1, d - 0.50, d + a + 0.01)
        kit.tube(MA, (x, 4.082, d - 0.50), (x, 4.082, d + 0.072), 0.056, seg=10)
        y = d + 0.020                                                  # testa di satiro barbuto col ciuffo, busto a vaso, un'ala per fianco
        q = [U((x, 3.940, y), (0.043, 0.056, 0.046)), U((x, 3.912, y + 0.020), (0.033, 0.032, 0.032)), U((x, 3.978, y + 0.012), (0.046, 0.020, 0.044))]
        q += C([(x, 3.950, y + 0.042), (x, 3.928, y + 0.050)], 0.0070, 0.0095) + C([(x - 0.032, 3.957, y + 0.036), (x - 0.010, 3.951, y + 0.050), (x + 0.010, 3.951, y + 0.050), (x + 0.032, 3.957, y + 0.036)], 0.0085)
        q += C([(x - 0.022, 3.906, y + 0.044), (x, 3.912, y + 0.052), (x + 0.022, 3.906, y + 0.044)], 0.0080) + [U((x, 3.884, y + 0.022), (0.037, 0.034, 0.030))] + C([(x, 3.872, y + 0.026), (x, 3.842, y + 0.034)], 0.0240, 0.0130)
        q += [U((x + g * 0.024, 3.927, y + 0.034), (0.013, 0.012, 0.012)) for g in SX] + [U((x, 3.800, d + 0.012), (0.049, 0.050, 0.042)), U((x, 3.848, d + 0.000), (0.052, 0.022, 0.036))]
        q += C([(x, 3.770, d + 0.010), (x, 3.728, d)], 0.030, 0.040)
        for g in SX:
            q += C([(x + g * 0.040, 3.942, y - 0.004), (x + g * 0.062, 3.962, y - 0.016)], 0.0130, 0.0060)                                      # orecchie a punta
            q += C([(x + g * 0.046, 3.840, d - 0.020), (x + g * 0.062, 3.900, d - 0.045), (x + g * 0.056, 3.975, d - 0.075)], 0.017, 0.012)      # ala: osso e penne
            for i in range(5):
                q += C([(x + g * 0.050, 3.830 + 0.026 * i, d - 0.035 - 0.006 * i), (x + g * 0.056, 3.780 + 0.030 * i, d - 0.110), (x + g * 0.050, 3.755 + 0.036 * i, d - 0.190)], 0.0140, 0.0085)
        corpo("erma" + str(s), q, 0.0062, 1500, 1, 0.05)
        box(MA, x - 0.042, x + 0.042, 3.72, 4.02, d - 0.48, d - 0.04)
    # sedile e schienale
    box(MA, -0.55, 0.40, 3.62, 3.80, -0.455, 0.02)
    for x in (-0.55, 0.34):
        box(MA, x, x + 0.08, E0 - 0.02, 3.64, -0.54, -0.44)
    prof = [(-0.485, 3.60), (-0.500, 3.75), (-0.520, 3.95), (-0.535, 4.20), (-0.565, 4.45), (-0.610, 4.66), (-0.665, 4.82)]
    v, m = [], len(prof)
    for dd in (0.030, -0.030):
        for i, (d, z) in enumerate(prof):
            sx, dx = np.interp(z, (3.6, 4.2, 4.53, 4.71, 4.86), (0.470, 0.520, 0.590, 0.640, 0.715)), np.interp(z, (3.6, 4.2, 4.86), (0.455, 0.480, 0.530))
            for j in range(7):
                u = -1 + j / 3
                v.append(kit.P(-0.115 + (u * dx if u > 0 else u * sx), z, d + dd + 0.070 * u * u))
    f = []
    for lato in (0, 1):
        o = lato * m * 7
        for i in range(m - 1):
            for j in range(6):
                q = [o + 7 * i + j, o + 7 * i + j + 1, o + 7 * i + 8 + j, o + 7 * i + 7 + j]
                f.append(q if lato else q[::-1])
    for i in range(m - 1):
        for j, g in ((0, 1), (6, -1)):
            f.append([7 * i + j, 7 * i + 7 + j, m * 7 + 7 * i + 7 + j, m * 7 + 7 * i + j][::g])
    for i, g in ((0, 1), (m - 1, -1)):                                 # chiuso sopra e sotto, se no le facce si girano in dentro
        f += [[7 * i + j, m * 7 + 7 * i + j, m * 7 + 7 * i + j + 1, 7 * i + j + 1][::g] for j in range(6)]
    kit.add(MA, v, [q[::-1] for q in f])
    bordo = lambda u, z: (-0.115 + (u * np.interp(z, (3.6, 4.2, 4.86), (0.455, 0.480, 0.530)) if u > 0 else u * np.interp(z, (3.6, 4.2, 4.53, 4.71, 4.86), (0.470, 0.520, 0.590, 0.640, 0.715))), z, float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof])) - 0.034 + 0.070 * u * u)
    for u in (-0.94, 0.94):                                            # il dietro non si vede in nessuna foto: solo una cornice
        tubo(MA, [bordo(u, z) for z in (3.66, 3.95, 4.20, 4.45, 4.66, 4.80)], 0.026)
    for z in (3.68, 4.62):
        tubo(MA, [bordo(u, z) for u in (-0.94, -0.5, 0.0, 0.5, 0.94)], 0.022)
    d, z = prof[-1][0], prof[-1][1] + 0.02
    a = lambda u: u * (0.555 if u > 0 else 0.720)
    for j in range(6):
        u0, u1 = -1 + j / 3, -1 + (j + 1) / 3
        kit.tube(MA, (-0.115 + a(u0), z, d + 0.070 * u0 * u0), (-0.115 + a(u1), z, d + 0.070 * u1 * u1), 0.052, seg=8)


def viso(file, alto, giro, giu, centro, tris, nuca=-0.070, piega=0.0):
    """viso dei passanti senza nuca (e senza la coda di cavallo), piu' la funzione che mette al suo posto quello che gli si scolpisce attorno."""
    k, ce = alto / 0.225, centro
    v, f = testa(file, alto, 0, 0, 0, tris)
    via = {i for i, (x, z, d) in enumerate(v) if d < nuca * k or (z < -0.062 * k and d < (-0.020 + 0.055 * min(1.0, (-0.062 - z / k) / 0.035)) * k) or z < -0.118 * k}
    posa(MA, grezza(gira((v, [q for q in f if not via & set(q)]), giro, giu, piega), 0.04), *ce)
    return k, lambda pezzo: posa(MA, gira(pezzo, giro, giu, piega), *ce)


def signora(corpo):
    # ---- gonna: contorni in pianta dal basso in alto (est, davanti, ovest); in basso si apre e l'orlo davanti pende oltre il bordo del marmo
    dietro = [(0.20, -0.32), (-0.44, -0.34)]
    g = [(3.215, [(-0.66, 0.02), (-0.68, 0.36), (-0.62, 0.545), (-0.47, 0.500), (-0.36, 0.545), (-0.24, 0.525), (-0.14, 0.590), (0.02, 0.690), (0.12, 0.665), (0.20, 0.600), (0.33, 0.520), (0.34, 0.350), (0.375, 0.210), (0.33, 0.05)]),
         (3.330, [(-0.62, 0.02), (-0.64, 0.36), (-0.585, 0.550), (-0.45, 0.505), (-0.36, 0.560), (-0.25, 0.545), (-0.14, 0.640), (0.03, 0.725), (0.18, 0.720), (0.30, 0.670), (0.385, 0.530), (0.350, 0.350), (0.385, 0.200), (0.335, 0.05)]),
         (3.460, [(-0.56, 0.00), (-0.57, 0.36), (-0.520, 0.545), (-0.41, 0.530), (-0.33, 0.590), (-0.22, 0.600), (-0.10, 0.675), (0.05, 0.700), (0.21, 0.690), (0.33, 0.610), (0.395, 0.460), (0.360, 0.300), (0.385, 0.180), (0.340, 0.05)]),
         (3.660, [(-0.49, 0.00), (-0.49, 0.32), (-0.435, 0.510), (-0.35, 0.545), (-0.28, 0.620), (-0.18, 0.650), (-0.06, 0.678), (0.07, 0.675), (0.22, 0.610), (0.33, 0.480), (0.390, 0.330), (0.375, 0.230), (0.385, 0.140), (0.345, 0.03)]),
         (3.900, [(-0.42, 0.00), (-0.425, 0.28), (-0.390, 0.460), (-0.32, 0.565), (-0.24, 0.640), (-0.15, 0.675), (-0.04, 0.668), (0.08, 0.630), (0.21, 0.540), (0.32, 0.410), (0.395, 0.250), (0.390, 0.160), (0.375, 0.090), (0.345, 0.02)]),
         (4.020, [(-0.39, -0.02), (-0.395, 0.26), (-0.370, 0.430), (-0.31, 0.540), (-0.23, 0.620), (-0.15, 0.645), (-0.04, 0.620), (0.08, 0.575), (0.20, 0.490), (0.31, 0.375), (0.385, 0.235), (0.380, 0.150), (0.365, 0.080), (0.335, 0.00)]),
         (4.078, [(-0.35, -0.04), (-0.355, 0.24), (-0.330, 0.400), (-0.28, 0.490), (-0.21, 0.565), (-0.14, 0.570), (-0.04, 0.520), (0.08, 0.475), (0.18, 0.420), (0.28, 0.330), (0.345, 0.225), (0.340, 0.150), (0.325, 0.080), (0.300, 0.00)])]
    q = sezioni([(z, pt + dietro) for z, pt in g], 72)
    q += C([(-0.25, 4.14, -0.20), (0.10, 4.15, 0.05), (0.27, 4.055, 0.26)], 0.150, 0.075) + C([(-0.30, 4.12, -0.18), (-0.26, 4.06, 0.20), (-0.215, 4.010, 0.50)], 0.150, 0.100)
    q += W([(-0.62, 3.225, 0.535), (-0.47, 3.220, 0.500), (-0.35, 3.225, 0.550), (-0.24, 3.235, 0.540), (-0.13, 3.255, 0.640), (0.045, 3.190, 0.752), (0.18, 3.262, 0.690), (0.300, 3.318, 0.655), (0.380, 3.345, 0.525)], 0.026)
    q += W([(-0.22, 3.62, 0.600), (-0.12, 3.42, 0.648), (0.035, 3.235, 0.715)], 0.030, 0.045)
    q += W([(-0.60, 3.23, 0.53), (-0.485, 3.55, 0.475), (-0.400, 3.82, 0.405), (-0.35, 4.02, 0.34)], 0.032, 0.026)
    for a, b, c_, r in (((0.352, 3.900, 0.270), (0.375, 3.640, 0.300), (0.392, 3.375, 0.375), 0.034), ((0.362, 3.880, 0.195), (0.392, 3.620, 0.215), (0.420, 3.345, 0.265), 0.032), ((0.350, 3.860, 0.150), (0.380, 3.600, 0.150), (0.395, 3.320, 0.165), 0.028)):
        q += W([a, b, c_], 0.018, r)
    # il panno raccolto in grembo
    for pt, r in (([(-0.36, 4.170, 0.20), (-0.22, 4.165, 0.36), (-0.04, 4.150, 0.36), (0.10, 4.185, 0.24)], 0.030), ([(-0.34, 4.205, 0.12), (-0.16, 4.200, 0.27), (0.02, 4.195, 0.27), (0.16, 4.200, 0.15)], 0.034),
                  ([(-0.28, 4.130, 0.42), (-0.12, 4.120, 0.42), (0.02, 4.120, 0.38)], 0.022), ([(0.08, 4.225, 0.200), (0.13, 4.200, 0.270), (0.10, 4.150, 0.330)], 0.026)):
        q += W(pt, r, r * 0.7)
    corpo("gonna", q, 0.0120, 7600, 3, 0.22, t=[
        (15, 3.8, (1003, 868), (992, 905), (972, 950), (945, 985), (905, 1015), (868, 1036)), (10, -3.2, (985, 880), (972, 920), (945, 962), (905, 995), (862, 1022)), (13, 3.2, (948, 850), (930, 905), (900, 955), (866, 1000)),
        (9, 2.6, (790, 870), (795, 930), (806, 990), (815, 1050)), (8, -2.0, (782, 890), (784, 950), (792, 1010), (800, 1070)), (13, 1.7, (828, 866), (835, 930), (838, 1000)), (8, 2.3, (978, 965), (968, 1005), (952, 1045)), (7, -2.3, (986, 960), (979, 1010), (965, 1052)),
        (8, 2.6, (1003, 905), (1008, 950), (1018, 1000)), (7, -2.0, (996, 920), (997, 970), (1003, 1015)), (8, 1.9, (930, 1010), (900, 1035), (880, 1060)), (10, -1.4, (905, 860), (890, 905), (868, 950)), (6, 1.3, (800, 853), (850, 860), (905, 853), (950, 838))], n=[
        (4.6, 2.9, (572, 250), (580, 290), (589, 330), (603, 368)), (3.5, -2.0, (567, 262), (571, 305), (579, 345)), (4.1, 2.2, (557, 256), (561, 300), (567, 345)), (3.5, -2.0, (552, 262), (554, 305), (556, 345)), (4.1, 1.8, (545, 275), (541, 315), (533, 350)),
        (3.5, -1.5, (538, 285), (533, 325), (524, 358)), (4.7, 1.6, (668, 320), (650, 345), (625, 368)), (4.1, -1.4, (672, 290), (662, 325), (642, 350))], dopo=12)
    # sottogonna e scarpa che spuntano dall'orlo alzato
    q = C([(0.285, 3.300, 0.62), (0.305, 3.288, 0.73), (0.325, 3.262, 0.850)], 0.072, 0.031) + [U((0.309, 3.240, 0.735), (0.050, 0.018, 0.165))]
    corpo("scarpa", q, 0.0100, 560, 1, 0.1)
    # panno che scavalca il bracciolo dietro di lei e pende
    q = C([(-0.42, 4.24, -0.16), (-0.66, 4.17, -0.14), (-0.86, 4.035, -0.10)], 0.070, 0.032) + C([(-0.44, 4.14, -0.05), (-0.68, 4.08, -0.08), (-0.87, 4.015, -0.10)], 0.070, 0.030) + C([(-0.46, 4.05, 0.02), (-0.66, 4.00, -0.02), (-0.80, 3.960, -0.08)], 0.060, 0.028)
    q += C([(-0.62, 4.02, -0.20), (-0.70, 3.98, -0.22), (-0.78, 3.95, -0.20)], 0.060, 0.030) + W([(-0.45, 4.31, -0.12), (-0.68, 4.215, -0.12), (-0.875, 4.045, -0.09)], 0.020, 0.012) + W([(-0.50, 4.20, 0.02), (-0.70, 4.12, -0.02), (-0.875, 4.020, -0.08)], 0.018, 0.012)
    corpo("manto", q, 0.0115, 1100, 1, 0.2)
    # ---- busto
    L, c = terna(39), (-0.259, -0.325)
    anelli = [(4.18, 0.0, 0.245, 0.200), (4.40, 0.0, 0.232, 0.170), (4.515, 0.004, 0.228, 0.163), (4.60, 0.012, 0.240, 0.172), (4.72, 0.036, 0.256, 0.186), (4.83, 0.058, 0.262, 0.182), (4.92, 0.072, 0.252, 0.166), (4.99, 0.080, 0.205, 0.146), (5.045, 0.090, 0.140, 0.124), (5.10, 0.105, 0.105, 0.100)]
    giro_ = lambda z, e, a, b, da=0.0, n=16: [L(c, (a + da) * math.sin(2 * math.pi * i / n), z, e + (b + da) * math.cos(2 * math.pi * i / n)) for i in range(n)]
    q = sezioni([(z, [(x, d) for x, _, d in giro_(z, e, a, b)]) for z, e, a, b in anelli], 40)
    q += [U(L(c, s * 0.095, 4.745, 0.150), (0.090, 0.085, 0.060)) for s in SX]
    q += C([L(c, 0.0, 5.02, 0.085), L(c, -0.020, 5.15, 0.170), L(c, -0.035, 5.29, 0.235)], 0.090, 0.078)
    for s in SX:
        q += C([L(c, s * 0.050 - 0.02, 5.110, 0.070), L(c, s * 0.150, 5.040, 0.040), L(c, s * 0.250, 4.965, 0.010)], 0.085, 0.088)
    q += C([(-0.425, 4.955, -0.075), (-0.440, 4.880, -0.030), (-0.385, 4.670, 0.060), (-0.355, 4.480, 0.150)], 0.088, 0.104)
    for i, a in enumerate((-1.25, -0.98, -0.66, -0.40, -0.10, 0.16, 0.50, 0.78, 1.12)):      # grinze sotto la cintura
        b = a + 0.04 * (-1) ** i
        q += C([L(c, 0.226 * math.sin(a), 4.500, 0.150 * math.cos(a)), L(c, 0.238 * math.sin(b), 4.400, 0.166 * math.cos(b)), L(c, 0.250 * math.sin(b), 4.250, 0.192 * math.cos(b))], 0.011, 0.024 + 0.006 * (i % 3))
    corpo("busto", q, 0.0105, 6600, 3, 0.15, t=[
        (9, 1.6, (858, 660), (870, 690), (892, 715)), (9, 1.5, (850, 690), (868, 712), (886, 738)), (8, -1.3, (862, 680), (880, 705), (890, 720)), (9, 1.3, (856, 735), (872, 745), (888, 752)), (9, 1.2, (850, 715), (850, 745), (856, 768)),
        (9, 1.5, (905, 625), (893, 655), (890, 690), (897, 725)), (7, -1.8, (898, 660), (893, 695), (895, 730)),
        (4, -1.0, (955, 686), (962, 725), (963, 770), (958, 806)), (9, 1.0, (893, 640), (897, 670), (908, 705)), (8, -0.8, (904, 640), (910, 675), (922, 710)), (9, 1.1, (1005, 660), (998, 700), (985, 738)), (10, 1.0, (885, 752), (915, 742), (950, 738), (985, 728)),
        (8, 1.0, (890, 725), (905, 748), (925, 768)), (8, -0.8, (1000, 705), (985, 740), (972, 762)), (9, 0.8, (925, 690), (930, 725), (938, 755))])
    # cintura con le grinze sotto, bottoni, colletto increspato col fiocco
    q = []
    for z, da, r in ((4.530, 0.000, 0.0125), (4.514, 0.001, 0.0125), (4.498, 0.001, 0.0125), (4.482, 0.000, 0.0125)):
        pt = [L(c, (0.229 + da) * math.sin(a), z + 0.030 * (1 - math.cos(a)) * 0.9, 0.004 + (0.166 + da) * math.cos(a)) for a in (2 * math.pi * i / 22 for i in range(23))]
        q += filo(pt, r, None, 6)
    corpo("cintura", q, 0.0085, 1300, 1, 0.05)
    # colletto: due bande increspate dalla nuca al petto
    pelle = BVHTree.FromPolygons([Vector(p) for p in corpi_(corpo)["busto"][0]], corpi_(corpo)["busto"][1])
    q = []
    for s in SX:
        linea = curva([L(c, a, z, b) for a, z, b in (((-0.030, 5.262, 0.085), (-0.115, 5.250, 0.120), (-0.140, 5.170, 0.175), (-0.100, 5.070, 0.225), (-0.050, 4.980, 0.245), (0.0, 4.890, 0.240)) if s < 0 else
                                                     ((-0.030, 5.262, 0.085), (0.060, 5.235, 0.095), (0.098, 5.155, 0.150), (0.082, 5.060, 0.210), (0.045, 4.975, 0.240), (0.004, 4.890, 0.240)))], 0.016)
        for i, p in enumerate(linea):
            w = pelle.find_nearest(Vector(p))
            su = w[1] if w[1].dot(w[0] - Vector((c[0], w[0].y, c[1]))) > 0 else -w[1]
            o = w[0] + su * max(0.012, min(0.050, (Vector(p) - w[0]).dot(su)))       # verso la nuca sta ritto, staccato dal collo
            u = Vector(linea[min(i + 1, len(linea) - 1)]) - Vector(linea[max(i - 1, 0)])
            fuori = u.cross(su).normalized()
            fuori = fuori if (o + fuori - Vector(L(c, 0, o.y, 0.1))).length > (o - fuori - Vector(L(c, 0, o.y, 0.1))).length else -fuori
            q += C([tuple(o - fuori * 0.022), tuple(o + fuori * 0.034 + su * (0.014 if i % 2 else 0.002))], 0.0085, 0.0105)
    corpo("colletto", q, 0.0066, 1500, 0, 0.03)
    q = [U((-0.075, 5.160, -0.262), (0.020, 0.018, 0.018))]
    for g in SX:
        q += C([(-0.075, 5.160, -0.262), (-0.075 + g * 0.034, 5.176, -0.262 - g * 0.022), (-0.075 + g * 0.042, 5.150, -0.258 - g * 0.026), (-0.075, 5.155, -0.258)], 0.010, 0.011)
    q += W([(-0.080, 5.165, -0.250), (-0.120, 5.185, -0.190), (-0.170, 5.230, -0.150)], 0.012)
    corpo("fiocco_c", q, 0.0075, 320, 0, 0.03)
    # ---- braccio destro: manica larga rimboccata al gomito, avambraccio, polsino increspato
    q = [U((-0.350, 4.395, 0.185), (0.125, 0.120, 0.125))] + C([(-0.340, 4.390, 0.190), (-0.250, 4.365, 0.200), (-0.175, 4.350, 0.180)], 0.122, 0.092)
    for a0, a1, r in ((0.3, 3.2, 0.024), (2.6, 5.6, 0.022), (4.9, 7.4, 0.020)):
        q += W([(-0.150 - 0.012 * math.sin(a * 2), 4.350 + 0.090 * math.sin(a), 0.180 + 0.090 * math.cos(a)) for a in (a0 + (a1 - a0) * i / 6 for i in range(7))], r)
    corpo("sbuffo", q, 0.0095, 2200, 1, 0.2, t=[(8, 1.8, (812, 790), (835, 775), (865, 770), (892, 780)), (7, -1.4, (815, 805), (840, 795), (868, 790)), (8, 1.6, (812, 825), (835, 815), (862, 815)), (7, -1.3, (815, 838), (840, 832), (862, 832)), (8, 1.5, (850, 775), (862, 800), (860, 830)), (7, 1.4, (825, 845), (850, 838), (875, 838))])
    q = C([(-0.20, 4.350, 0.185), (-0.05, 4.320, 0.205), (0.09, 4.295, 0.218)], 0.070, 0.052)
    for i in range(14):                                                # polsino a crespe
        a = 2 * math.pi * i / 14
        o = lambda x, r: (x, 4.290 + r * math.sin(a), 0.222 + r * math.cos(a))
        q += C([o(0.075, 0.048), o(0.142, 0.062)], 0.011, 0.012)
    corpo("avambraccio", q, 0.0072, 1500, 0, 0.08)
    # mano destra sul libro
    q = [U((0.205, 4.285, 0.205), (0.058, 0.040, 0.026))] + C([(0.13, 4.290, 0.222), (0.19, 4.286, 0.208)], 0.036, 0.040)
    for a, b, c_ in (((0.240, 4.316, 0.200), (0.305, 4.322, 0.190), (0.375, 4.290, 0.176)), ((0.245, 4.294, 0.208), (0.318, 4.292, 0.200), (0.392, 4.252, 0.178)), ((0.240, 4.270, 0.208), (0.310, 4.262, 0.202), (0.384, 4.218, 0.178)), ((0.228, 4.250, 0.204), (0.292, 4.236, 0.200), (0.350, 4.192, 0.176))):
        q += C([a, b, c_], 0.0165, 0.0120)
    q += C([(0.17, 4.315, 0.185), (0.235, 4.350, 0.165), (0.295, 4.348, 0.145)], 0.018, 0.012)
    corpo("mano_dx", q, 0.0058, 1300, 1, 0.03)
    # ---- braccio sinistro: passa dietro il ragazzo e la mano gli stringe il braccio
    q = C([(0.010, 4.960, -0.470), (0.17, 4.900, -0.680), (0.330, 4.865, -0.830)], 0.098, 0.090) + C([(0.330, 4.865, -0.830), (0.430, 4.855, -0.850), (0.490, 4.850, -0.830)], 0.088, 0.062)
    corpo("braccio_sx", q, 0.0110, 1300, 2, 0.2)
    q = [U((0.555, 4.835, -0.780), (0.030, 0.050, 0.052)), U((0.515, 4.845, -0.820), (0.040, 0.042, 0.040))]
    for z, a in ((4.888, -0.004), (4.858, 0.006), (4.826, 0.006), (4.796, -0.004)):
        q += C([(0.572, z - 0.006, -0.765), (0.610 + a, z, -0.705), (0.606 + a, z - 0.004, -0.635), (0.572 + a, z - 0.014, -0.580)], 0.0170, 0.0125)
    corpo("mano_sx", q, 0.0062, 1000, 1, 0.03)
    # ---- testa: viso generico, cuffia a pieghe col bordo di pizzo
    k, metti = viso("folla_anziana_01", 0.370, 129, 2, (-0.112, 5.352, -0.088), 2000, -0.045)
    q = [U((0, 0.012 * k, -0.034 * k), (0.093 * k, 0.110 * k, 0.095 * k)), U((0, -0.022 * k, -0.070 * k), (0.078 * k, 0.076 * k, 0.062 * k)), U((0, -0.075 * k, -0.045 * k), (0.055 * k, 0.045 * k, 0.045 * k)), U((0, -0.060 * k, -0.004 * k), (0.066 * k, 0.040 * k, 0.050 * k)), U((0, -0.086 * k, 0.028 * k), (0.036 * k, 0.018 * k, 0.040 * k))]
    for d, r in ((-0.004, 0.108), (-0.034, 0.112), (-0.062, 0.104), (-0.088, 0.086), (-0.110, 0.060)):   # le crespe girano dalla cima alla nuca
        q += filo([(0.90 * r * k * math.sin(a), 0.008 * k + r * k * math.cos(a) * (1.0 if math.cos(a) > 0 else 0.92), d * k - 0.012 * k * math.cos(a)) for a in (-2.5 + 5.0 * i / 20 for i in range(21))], 0.0125 * k, None, 6)
    metti(grezza(S("cap_cuffia", q, 0.0098, 2400, 1), 0.10))
    metti(pizzo(k))
    metti(pizzo(k, 60, -0.030, 1.06))


def pizzo(k, n=72, d0=0.0, largo=1.0):
    """bordo della cuffia: un nastro arricciato attorno al viso, dalla cima fino alla mascella."""
    rng, v = random.Random(5), []
    for i in range(n + 1):
        a = -2.42 + 4.84 * i / n
        su, onda = 1.0 + 0.13 * max(0.0, math.cos(a)) ** 6, (-1) ** i * rng.uniform(0.5, 1.3)
        a += rng.uniform(-0.016, 0.016)
        for r, d in ((0.080, 0.000), (0.094, 0.034 + 0.004 * onda), (0.108 + 0.004 * onda, 0.030 + 0.007 * onda), (0.122 + rng.uniform(-0.003, 0.006), 0.014 + 0.009 * onda), (0.112, 0.000 + 0.007 * onda), (0.096, -0.014)):
            r *= largo
            v.append((0.90 * r * k * math.sin(a), 0.002 * k + r * k * math.cos(a) * su, (d + d0 - 0.014 * (1 - math.cos(a))) * k))
    m = 6
    f = [[m * i + j, m * i + (j + 1) % m, m * i + m + (j + 1) % m, m * i + m + j] for i in range(n) for j in range(m)]
    return v, f + [list(range(m))[::-1], list(range(m * n, m * n + m))]


def corpi_(corpo):
    """le pelli gia' fatte, per appoggiarci sopra altri pezzi."""
    return corpo.__closure__[[c for c in corpo.__code__.co_freevars].index("corpi")].cell_contents


def ragazzo(corpo):
    # gambe e piedi
    q = C([(0.425, 4.22, -0.30), (0.500, 3.90, -0.135)], 0.100, 0.070) + [U((0.515, 3.875, -0.118), (0.060, 0.068, 0.060))] + C([(0.505, 3.83, -0.150), (0.500, 3.66, -0.165), (0.500, 3.36, -0.135)], 0.062, 0.041)
    q += C([(0.500, 3.70, -0.185), (0.500, 3.54, -0.172)], 0.058, 0.044) + C([(0.500, 3.36, -0.135), (0.500, 3.285, -0.135)], 0.041, 0.043) + C([(0.500, 3.262, -0.165), (0.522, 3.272, -0.050), (0.548, 3.246, 0.060)], 0.040, 0.026) + [U((0.542, 3.243, 0.055), (0.048, 0.022, 0.052))]
    q += C([(0.535, 4.24, -0.46), (0.590, 3.97, -0.415)], 0.100, 0.068) + [U((0.598, 3.95, -0.405), (0.058, 0.066, 0.058))] + C([(0.590, 3.90, -0.440), (0.580, 3.72, -0.490), (0.575, 3.38, -0.500)], 0.061, 0.041)
    q += C([(0.582, 3.78, -0.508), (0.580, 3.60, -0.512)], 0.057, 0.044) + C([(0.575, 3.38, -0.500), (0.575, 3.285, -0.500)], 0.041, 0.043) + C([(0.575, 3.262, -0.530), (0.605, 3.270, -0.425), (0.640, 3.246, -0.325)], 0.040, 0.026) + [U((0.636, 3.243, -0.330), (0.046, 0.022, 0.050))]
    for b in ((0.550, 0.058), (0.640, -0.328)):
        for i in range(5):
            u = (i - 1.8) * 0.0180
            q += C([(b[0] - u, 3.242, b[1] + 0.012), (b[0] - u + 0.012, 3.237, b[1] + 0.060 - 0.007 * i)], 0.0125 if i else 0.016, 0.0105)
    corpo("gambe", q, 0.0082, 3600, 2, 0.08)
    # ---- tunica corta: dalle spalle a sopra il ginocchio, sciolta sui fianchi
    L = terna(24)
    pianta = lambda p, a, b, n=0.0, m=0: [L(p, (a + n * math.cos(m * t)) * math.sin(t), 0, (b + n * math.cos(m * t)) * math.cos(t))[::2] for t in (2 * math.pi * i / 26 for i in range(26))]
    q = sezioni([(4.040, pianta((0.515, -0.300), 0.198, 0.160, 0.011, 9)), (4.160, pianta((0.492, -0.325), 0.190, 0.156, 0.009, 9)), (4.300, pianta((0.462, -0.365), 0.180, 0.146, 0.006, 9)), (4.430, pianta((0.430, -0.410), 0.166, 0.130)), (4.500, pianta((0.412, -0.428), 0.156, 0.120)),
                   (4.580, pianta((0.390, -0.440), 0.160, 0.124)), (4.700, pianta((0.360, -0.455), 0.172, 0.130)), (4.820, pianta((0.335, -0.465), 0.182, 0.130)), (4.905, pianta((0.318, -0.470), 0.172, 0.108)), (4.965, pianta((0.308, -0.470), 0.120, 0.080))], 64)
    q += C([(0.135, 4.925, -0.385), (0.300, 4.965, -0.468), (0.490, 4.940, -0.555)], 0.066, 0.066)
    q += C([(0.128, 4.925, -0.382), (0.095, 4.840, -0.360)], 0.072, 0.076) + C([(0.495, 4.935, -0.562), (0.535, 4.850, -0.622)], 0.072, 0.076)
    corpo("tunica", q, 0.0098, 5200, 1, 0.12, t=[
        (8, 1.9, (1085, 655), (1090, 690), (1100, 725), (1112, 755)), (8, 1.8, (1135, 655), (1132, 690), (1130, 725), (1135, 755)), (9, -1.6, (1110, 665), (1112, 700), (1120, 735)), (8, 1.9, (1060, 690), (1072, 725), (1090, 755)), (8, 1.8, (1152, 690), (1150, 725), (1152, 750)),
        (7, 1.8, (1060, 740), (1080, 758), (1105, 768)), (7, -1.4, (1062, 757), (1082, 772), (1105, 780)),
        (8, 3.1, (1072, 815), (1066, 840), (1062, 868)), (8, 3.0, (1158, 795), (1168, 830), (1175, 868)), (7, -2.6, (1150, 800), (1156, 835), (1160, 868)), (8, 3.1, (1088, 825), (1086, 850), (1085, 872)), (7, -2.6, (1078, 825), (1075, 850), (1074, 872))])
    pelle = _T.sopra(corpi_(corpo)["tunica"], 0.09, filo, 0.12)
    su = lambda pt, r0, r1=None: pelle([(x, y, d) for x, y, d in curva(pt, 7)], r0, r1)
    # fascia di traverso annodata sul fianco, col capo che pende davanti, e gli orli
    q = []
    for e, r in ((0, 0.022), (11, 0.024), (22, 0.023), (32, 0.018)):
        q += su([(1171, 764 + e * 0.55, -0.35), (1140, 776 + e * 0.8, -0.28), (1105, 797 + e, -0.24), (1075, 818 + e, -0.22), (1062, 829 + e, -0.22)], r)
    for x, r in ((1113, 0.018), (1122, 0.021), (1132, 0.021), (1141, 0.017)):
        q += su([(x - 4, 805 - 0.3 * (x - 1113), -0.25), (x - 1, 835, -0.24), (x + 1, 868, -0.23)], r, r * 0.9)
    q += [U(_T.punto(1171, 768, -0.35), (0.034, 0.030, 0.034))] + C([_T.punto(1171, 768, -0.35), _T.punto(1182, 776, -0.37), _T.punto(1184, 792, -0.38)], 0.020, 0.012)
    corpo("fascia", q, 0.0078, 1500, 1, 0.08)
    sotto, q = BVHTree.FromPolygons([Vector(p) for p in corpi_(corpo)["tunica"][0]], corpi_(corpo)["tunica"][1]), []      # orlo dello scollo, appoggiato sulla stoffa
    for i in range(25):
        a = 2 * math.pi * i / 24
        x, _, d = L((0.306, -0.468), 0.122 * math.sin(a), 0.0, 0.014 + 0.100 * math.cos(a))
        w = sotto.ray_cast(Vector((x, 5.4, d)), Vector((0, -1, 0)))
        q.append((x, (w[0].y if w[0] else 4.95) - 0.005, d))
    for _ in range(3):
        q = [(q[i][0], (q[i - 1 if i else 23][1] + 2 * q[i][1] + q[i + 1 if i < 24 else 1][1]) / 4, q[i][2]) for i in range(25)]
    corpo("scollo", filo(q, 0.0135, None, 6), 0.0062, 520, 1, 0.03)
    # ---- collo e braccia
    q = C([(0.302, 4.945, -0.472), (0.312, 5.02, -0.465), (0.328, 5.17, -0.452)], 0.092, 0.069) + [U((0.306, 5.152, -0.428), (0.052, 0.034, 0.056))] + C([(0.232, 4.955, -0.436), (0.306, 5.010, -0.468), (0.385, 4.960, -0.512)], 0.040, 0.040)
    q += C([(0.120, 4.920, -0.385), (0.090, 4.76, -0.340), (0.100, 4.60, -0.285)], 0.062, 0.049) + C([(0.100, 4.60, -0.285), (0.210, 4.48, -0.110), (0.300, 4.40, 0.045)], 0.050, 0.031)
    q += C([(0.505, 4.930, -0.580), (0.550, 4.78, -0.680), (0.560, 4.63, -0.750)], 0.062, 0.048) + C([(0.560, 4.63, -0.750), (0.700, 4.48, -0.700), (0.850, 4.350, -0.610)], 0.048, 0.029)
    corpo("carne", q, 0.0088, 2600, 2, 0.06)
    q = [U((0.330, 4.388, 0.085), (0.038, 0.020, 0.040))]
    for i, (x, d) in enumerate(((0.300, 0.115), (0.322, 0.125), (0.345, 0.128), (0.368, 0.122))):
        q += C([(x - 0.003, 4.394, d - 0.030), (x + 0.006, 4.396, d + 0.012), (x + 0.010, 4.362, d + 0.040), (x + 0.010, 4.330, d + 0.042)], 0.0125, 0.0100)
    q += [U((0.880, 4.338, -0.605), (0.046, 0.021, 0.036))]
    for i in range(4):
        q += C([(0.876 + 0.006 * i, 4.342, -0.634 + 0.019 * i), (0.930 - 0.006 * i, 4.330, -0.612 + 0.020 * i), (0.958 - 0.010 * i, 4.290, -0.594 + 0.020 * i), (0.960 - 0.012 * i, 4.243 + 0.006 * abs(i - 1), -0.588 + 0.019 * i)], 0.0130, 0.0100)
    q += C([(0.850, 4.340, -0.578), (0.872, 4.318, -0.546), (0.900, 4.282, -0.540)], 0.0140, 0.0110)
    corpo("mani", q, 0.0060, 1500, 1, 0.03)
    # ---- panno che gli scende dietro le gambe e si posa oltre il bordo
    q = []
    for x0, x1, x2, d0, d1, d2 in ((0.40, 0.375, 0.350, -0.42, -0.44, -0.34), (0.44, 0.415, 0.400, -0.43, -0.40, -0.27), (0.47, 0.455, 0.455, -0.45, -0.43, -0.31), (0.50, 0.495, 0.510, -0.46, -0.40, -0.26), (0.53, 0.530, 0.565, -0.48, -0.44, -0.32), (0.56, 0.560, 0.610, -0.50, -0.42, -0.29)):
        q += W([(x0, 4.05, d0), (x1, 3.70, d1), (x2, 3.27, d2)], 0.036, 0.050, 0.08)
    q += W([(0.40, 3.245, -0.24), (0.53, 3.250, -0.19), (0.625, 3.245, -0.15), (0.660, 3.215, -0.13)], 0.030, 0.020) + W([(0.44, 3.24, -0.30), (0.58, 3.255, -0.24), (0.655, 3.235, -0.20), (0.672, 3.175, -0.17)], 0.032, 0.020)
    corpo("panno", q, 0.0120, 1700, 1, 0.25)
    # ---- libro e croce, fra la mano di lei e quella di lui
    a, u, w = Vector((0.336, 4.165, 0.122)), Vector((0.150, -0.058, -0.025)), Vector((0.070, 0.130, 0.030))
    n = u.cross(w).normalized() * 0.036
    n = n if n.z > 0 else -n
    v = [kit.P(*(a + i * u + j * w + (s - 0.5) * n)) for s in (0, 1) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
    f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
    kit.add(MA, v, f)
    for p0, p1 in (((0.498, 4.470, 0.012), (0.518, 4.262, 0.180)), ((0.466, 4.382, 0.170), (0.548, 4.340, 0.036))):
        barra(p0, p1, 0.020, 0.012)
    # ---- testa coi capelli corti mossi
    k, metti = viso("folla_donna_03", 0.340, -40, -4, (0.345, 5.262, -0.440), 1800, -0.050)
    metti(capelli(k))
    metti(S("cap_nuca", [U((0, -0.044 * k, -0.026 * k), (0.068 * k, 0.044 * k, 0.046 * k)), U((0, -0.062 * k, 0.010 * k), (0.052 * k, 0.026 * k, 0.048 * k))], 0.0090, 260, 1))


def barra(p0, p1, a, b):
    """braccio della croce: asta piatta larga 2a e spessa 2b."""
    p0, p1 = Vector(p0), Vector(p1)
    t = (p1 - p0).normalized()
    n = t.cross(Vector((0.6, 0.2, 0.75))).normalized()
    m = t.cross(n)
    v = [kit.P(*(p + n * i * a + m * j * b)) for p in (p0, p1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    kit.add(MA, v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])


def capelli(k):
    """capelli corti a ciocche: dall'attaccatura (frastagliata) salgono al vortice, coi solchi che girano a esse."""
    orlo = [(0, 0.070, 0.0740), (22, 0.071, 0.0700), (42, 0.062, 0.0580), (60, 0.040, 0.0430), (78, 0.022, 0.0240), (92, 0.026, 0.0080), (108, 0.004, -0.018), (128, -0.034, -0.046), (150, -0.066, -0.070), (180, -0.074, -0.082)]
    larg = [(0, 0.0), (22, 0.030), (42, 0.054), (60, 0.069), (78, 0.078), (92, 0.083), (108, 0.081), (128, 0.066), (150, 0.036), (180, 0.0)]
    nt, ns, v, cima, c = 112, 12, [], np.array((0.006, 0.113, -0.028)), np.array((0, 0.020, -0.015))
    leggi = lambda g, tab, j: np.interp(g, [q[0] for q in tab], [q[j] for q in tab])
    for i in range(nt):
        a = -180 + 360 * i / nt
        g, t = abs(a), math.radians(a)
        p = np.array((leggi(g, larg, 1) * (1 if a > 0 else -1), leggi(g, orlo, 1), leggi(g, orlo, 2)))
        for j in range(ns + 1):
            u = (j / ns) ** 1.25
            fase = 8.0 * t + 2.6 * math.sin(5.0 * u + 2.0 * math.sin(2 * t + 0.6)) + 0.7 * math.sin(5 * t)
            ciocca = abs(math.sin(fase)) ** 0.65
            w = u * math.pi / 2
            q = (p + np.array((0, -0.0085 * ciocca if g < 100 else 0.0, 0))) * math.cos(w) + cima * math.sin(w)
            e = q - c
            e = e / np.linalg.norm(e)
            cranio = 1 / math.sqrt((e[0] / 0.083) ** 2 + (e[1] / 0.090) ** 2 + (e[2] / 0.091) ** 2)
            r = max(cranio, np.linalg.norm(q - c) * (1.0 if j == 0 else 0.94))
            n1 = noise.noise(Vector((3.1 * math.sin(t), 3.1 * math.cos(t), 4.0 * u + 3)))
            h = -0.004 if j == 0 else 0.0015 + 0.0125 * ciocca * (0.40 + 0.60 * min(1.0, 3 * u)) * (1 - 0.35 * u) + 0.009 * n1
            h = h * min(1.0, 5 * (1 - u)) + 0.004 * max(0.0, 1 - 5 * (1 - u))      # sulla cima si richiude in un punto
            v.append(tuple(k * (c + e * (r + h))))
    n = ns + 1
    f = [[n * i + j, n * ((i + 1) % nt) + j, n * ((i + 1) % nt) + j + 1, n * i + j + 1] for i in range(nt) for j in range(ns)]
    return v, f


def scudo_grande(corpo):
    """scudo a punta appoggiato a terra, coi tre anelli intrecciati dello stemma. Sta in piedi quasi di piatto verso nord."""
    c = [(0.330, 4.300), (0.590, 4.420), (0.730, 4.400), (0.930, 4.265), (0.920, 4.150), (0.905, 3.930), (0.760, 3.690), (0.620, 3.440), (0.530, 3.225), (0.430, 3.330), (0.330, 3.560), (0.300, 3.940)]
    n, m = len(c), (0.60, 3.95)
    dd = lambda x, z, e: -0.615 + 0.075 * max(0.0, 3.95 - z) + e - 0.05 * (x - 0.6)
    G = lambda k, e: [kit.P(m[0] + (x - m[0]) * k, m[1] + (z - m[1]) * k, dd(m[0] + (x - m[0]) * k, m[1] + (z - m[1]) * k, e)) for x, z in c]
    v = G(0.90, -0.030) + G(1.0, -0.022) + G(1.0, 0.022) + G(0.93, 0.026) + G(0.905, 0.012) + G(0.45, 0.026)
    f = [[n * i + j, n * i + n + j, n * i + n + (j + 1) % n, n * i + (j + 1) % n] for i in range(5) for j in range(n)] + [list(range(n)), list(range(5 * n, 6 * n))[::-1]]
    kit.add(MA, v, f)
    for x, z in ((0.648, 4.078), (0.690, 3.938), (0.575, 3.950)):
        posa(MA, filo([(x + 0.083 * math.cos(t), z + 0.083 * math.sin(t), dd(x + 0.083 * math.cos(t), z + 0.083 * math.sin(t), 0.029)) for t in (2 * math.pi * i / 18 for i in range(19))], 0.0095, None, 5)[0][1:], 0, 0, 0)


# ---- finiture ------------------------------------------------------------------------------------------------------------
def grezza(pezzo, forza=1.0, passo=1.0):
    """la mano dello scalpello: gobbe di pochi millimetri."""
    v, f = pezzo
    out = []
    for p in v:
        n, m = noise.noise_vector(Vector(p) * 7.0 * passo), noise.noise_vector(Vector(p) * 27.0 * passo)
        out.append(tuple(c + forza * (0.012 * n[i] + 0.005 * m[i]) for i, c in enumerate(p)))
    return out, f


def tinte(ob, chiaro, scuro, grigio, soglia=0.34, raggio=0.22):
    """marmo a più tinte: sporco dove è incassato, grigio dove la pioggia ci batte da sopra."""
    me = ob.data
    m = {n: me.materials.find(n) for n in (chiaro, scuro, grigio)}
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    giro = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b, n in ((0.45, 5), (1.0, 8), (1.6, 8), (2.2, 5)) for a in (2 * math.pi * i / n for i in range(n))]
    luce = {}
    for p in me.polygons:
        if p.material_index == m[chiaro]:
            o = p.center + p.normal * 0.004
            v = [g for g in giro if g.dot(p.normal) > 0.1]
            luce[p.index] = sum(bvh.ray_cast(o, g, raggio)[0] is None for g in v) / max(1, len(v))
    vicini = {}
    for i in luce:
        for v in me.polygons[i].vertices:
            vicini.setdefault(v, []).append(i)
    for i in luce:
        q = [j for v in me.polygons[i].vertices for j in vicini[v]]
        p, k, su = me.polygons[i], sum(luce[j] for j in q) / len(q), sum(me.polygons[j].normal.z for j in q) / len(q)
        p.material_index = m[scuro] if k < soglia else m[grigio] if grigio != chiaro and su > 0.80 and k > 0.80 else m[chiaro]


def sfuma(ob, mat, raggio=0.30):
    """marmo che si sporca piano nelle pieghe e ingrigisce dove ci piove: sulla texture di sfumato() la u dice quanto (0 incassato, 0,7 pulito, 1 lavato dalla pioggia), la v e' la quota."""
    me, k = ob.data, ob.data.materials.find(mat)
    mio = [p for p in me.polygons if p.material_index == k]
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    giro = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b, n in ((0.40, 5), (0.95, 9), (1.45, 10), (1.95, 8), (2.5, 4)) for a in (2 * math.pi * (i + 0.5 * (n % 2)) / n for i in range(n))]
    uv, fatti = me.uv_layers[0].data, {}
    for p in mio:
        for li, vi in zip(p.loop_indices, p.vertices):
            v = me.vertices[vi]
            n = v.normal if v.normal.dot(p.normal) > 0.75 else p.normal    # sugli spigoli vivi ogni faccia ha il suo
            c = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if c not in fatti:
                somma, peso, o = 0.0, 0.0, v.co + n * 0.005
                for g in giro:
                    w = g.dot(n)
                    if w > 0.05:
                        h = bvh.ray_cast(o, g, raggio)[3]
                        somma, peso = somma + w * (1.0 if h is None else (h / raggio) ** 0.8 * 0.9), peso + w
                a = somma / max(peso, 1e-6)
                su = max(0.0, min(1.0, (n.z - 0.55) / 0.4)) * max(0.0, min(1.0, (a - 0.75) / 0.2))
                fatti[c] = 0.04 + 0.66 * max(0.0, min(1.0, (a - 0.22) / 0.62)) + 0.26 * su
            uv[li].uv = (fatti[c], (v.co.z + 0.15 * v.co.x) / kit.TILE[mat])


def texture():
    rng = np.random.default_rng(1899)

    def morbido(n, cx, cy):
        """rumore a macchie larghe, che si ripete senza giunte."""
        a = rng.uniform(-1, 1, (cy, cx))
        y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
        gx, gy = x * cx - 0.5, y * cy - 0.5
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        fx, fy = s(gx - ix), s(gy - iy)
        B = lambda i, j: a[(iy + j) % cy, (ix + i) % cx]
        return (B(0, 0) * (1 - fx) + B(1, 0) * fx) * (1 - fy) + (B(0, 1) * (1 - fx) + B(1, 1) * fx) * fy

    def liscio(nome, a, macchie=0.0, grigio=0.0, n=256):
        def f(u, v):
            t = np.array(kit.COLORS[nome]) * (1 + morbido(n, 5, 4) * a + morbido(n, 26, 6) * a * 0.8 + morbido(n, 50, 50) * a * 0.6 + rng.uniform(-0.02, 0.02, (n, n)))[..., None]
            m = np.clip(morbido(n, 70, 60) + 0.5 * morbido(n, 7, 6) - 0.75, 0, 1)[..., None] * macchie
            g = np.clip(morbido(n, 9, 4) + morbido(n, 22, 12) * 0.6 - 0.35, 0, 0.6)[..., None] * grigio
            return (t * (1 - g) + np.array((0.480, 0.475, 0.455)) * g) * (1 - m)
        return f

    def venato(nome, n, forza, calde):
        """marmo con le vene grigio-azzurre di sbieco (scendono verso destra) e qualche macchia color ruggine."""
        def f(u, v):
            y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
            storto = morbido(n, 5, 5) * 0.050 + morbido(n, 13, 13) * 0.030 + morbido(n, 34, 34) * 0.014 + morbido(n, 80, 80) * 0.006
            w = x + y + storto                                         # y cresce in su: vene da in alto a sinistra a in basso a destra
            onda = lambda k, fase: 0.5 + 0.5 * np.cos(2 * np.pi * (w * k + fase + morbido(n, 6, 6) * 0.5))
            strisce = onda(5, 0.1) * np.clip(0.5 + morbido(n, 6, 6), 0, 1) + onda(13, 0.4) * np.clip(0.35 + morbido(n, 9, 9), 0, 1) * 0.8 + onda(29, 0.2) * np.clip(0.25 + morbido(n, 14, 14), 0, 1) * 0.6
            fini = np.maximum(onda(9, 0.33) ** 26, onda(17, 0.7) ** 20 * 0.8) * np.clip(0.15 + morbido(n, 10, 10) * 1.4, 0, 1)
            t = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + morbido(n, 6, 6) * 0.035 + morbido(n, 60, 60) * 0.02 + rng.uniform(-0.016, 0.016, (n, n)))[..., None]
            g = np.clip(strisce * 0.42 + fini * 0.45, 0, 0.9)[..., None] * forza
            t = t * (1 - g) + np.array((0.455, 0.475, 0.500)) * g
            r = np.clip(morbido(n, 7, 6) + morbido(n, 18, 18) * 0.5 - 0.55, 0, 0.35)[..., None] * calde
            return t * (1 - r) + np.array((0.640, 0.530, 0.400)) * r
        return f

    fai = lambda nome, f, n=256: dipingi(nome, n, f, ID + "_" + nome.split("_", 1)[1])
    def sfumato(nome, n=256):
        def f(u, v):
            x = np.linspace(0, 1, n)
            passi = (0.0, 0.22, 0.45, 0.70, 0.84, 1.0)
            c = np.stack([np.interp(x, passi, [q[j] for q in ((0.415, 0.375, 0.315), (0.545, 0.505, 0.440), (0.690, 0.655, 0.592), kit.COLORS[nome], (0.765, 0.745, 0.700), (0.660, 0.645, 0.610))]) for j in range(3)], -1)
            return c[None, :, :] * (1 + morbido(n, 3, 30) * 0.012 + morbido(n, 24, 48) * 0.024 + rng.uniform(-0.012, 0.012, (n, n)))[..., None]
        return f

    piccola = lambda m, a=0.07: fai(m, lambda u, v: np.array(kit.COLORS[m]) * (1 + rng.uniform(-a, a, (32, 32)))[..., None], 32)
    return {DA: fai(DA, venato(DA, 512, 0.80, 0.75), 512), BA: fai(BA, venato(BA, 512, 0.50, 0.40), 512), CO: fai(CO, liscio(CO, 0.045, 0.10, 0.40)), RI: fai(RI, liscio(RI, 0.045, 0.06, 0.25)),
            FO: fai(FO, liscio(FO, 0.050, 0.10, 0.30)), FS: fai(FS, liscio(FS, 0.06, 0.10, 0.30)), MA: fai(MA, sfumato(MA)),
            LE: piccola(LE),
            AC: fai(AC, lambda u, v: np.array(kit.COLORS[AC]) * (acanto() * (1 + morbido(256, 9, 9) * 0.05 + rng.uniform(-0.03, 0.03, (256, 256))))[..., None]), FE: piccola(FE, 0.10)}


def gemelli(ob, base, altri):
    """le altre tinte dello stesso materiale: stesso aspetto, altra texture."""
    for m in altri:
        if m in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[m])
        c = ob.data.materials[ob.data.materials.find(base)].copy()
        c.name = m
        ob.data.materials.append(c)


def main():
    bozza, solo_pietra = "bozza" in sys.argv, "pietra" in sys.argv
    kit.start()
    sol = scultura.collisioni_inizio()
    pietra(sol)
    cancellata(sol)
    if not solo_pietra:
        gruppo()
    ob = kit.build(ID)
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    gemelli(ob, FO, ())
    patina(ob, FO)
    acanto_uv(ob)
    tinte(ob, FO, FS, FO, 0.50, 0.05)
    if not solo_pietra:
        patina(ob, MA)
        sfuma(ob, MA)
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.03
    ob["lod1_fermi"] = ",".join((LE, DA, BA))
    for m in ob.data.materials:
        print(m.name, sum(len(p.vertices) - 2 for p in ob.data.polygons if ob.data.materials[p.material_index] == m))
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
