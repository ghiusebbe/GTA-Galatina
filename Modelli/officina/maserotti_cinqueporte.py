"""Ricetta: Maserotti Cinqueporte, ammiraglia sportiva italiana a quattro porte del 2008-2012 (veicolo 580 del gioco), fatta da zero dai disegni.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com 'Maserati Quattroporte 2010' (https://getoutlines.com/blueprints/16445/2010-maserati-quattroporte-sedan-blueprints,
  CC BY 4.0, 2197x1071 px, 295,7 px/m): fianco, fronte, dietro e sopra alla stessa scala.
- scheda tecnica (auto-data.net e it.wikipedia): 5,097 x 1,885-1,895 x 1,438 m, passo 3,064, carreggiate 1,582 / 1,595, gomme 245/40 e
  285/35 R19, motore davanti, trazione dietro.
Muso verso -Y, sinistra = +X, terra a z = 0.

La superficie sta in maserotti_cinqueporte_forma.py. Fili e pezzi appoggiati usano gli attrezzi di alfaremo_165.py.
Nella griglia niente tridente: ci va lo stemma del gioco (Tools/posa_stemmi.py).
Stimati: interni, sotto, disegno dei cerchi (dalla raccolta comune), dentro dei fari, profondità di griglia e prese d'aria.

Uso: blender -b --python Modelli/officina/maserotti_cinqueporte.py -- <cartella>          prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/maserotti_cinqueporte.py -- <cartella> blocco   solo la forma
     blender -b --python Modelli/officina/maserotti_cinqueporte.py                         zip per il gioco
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import maserotti_cinqueporte_forma as F         # noqa: E402
import kit                                   # noqa: E402
from alfaremo_165 import CHIARO, LUCE, NERO, PLASTICA, ROSSO, Appoggio, dentro, doppio, lato, rada, tutta  # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_Motion_m7"
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.55) for k in ("ant", "post")]
FUMO = LUCE(1212, 250, 1292, 330)            # grigio fumo quasi liscio: il fondo del faro, scuro come il vero
c = lambda f: f.calc_center_median()


def lamiera():
    """La carrozzeria chiusa, prima dei tagli, con i materiali delle zone che seguono la maglia."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(q, 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(p)
        return vs[k]
    C, _ = F.griglia()
    ys = [col[-1][1] for col in C]
    for pts, (zona, j, i) in F.facce():
        y = (ys[j] + ys[min(j + 1, len(ys) - 1)]) / 2
        m = 0
        if zona == "sopra" and 2 <= i < 5 and -0.71 < y < 1.36:
            m = PORTE
        elif zona == "sopra" and i >= 6 and -1.03 < y < -0.05:
            m = CRISTALLO
        elif zona == "sopra" and i >= 6 and 1.33 < y < 2.10:
            m = LUNOTTO
        for s in (1, -1):
            q = [v((s * a if abs(a) > 1e-6 else 0.0, b, h)) for a, b, h in pts]
            q = [a for n, a in enumerate(q) if a is not q[n - 1]]
            if len(q) > 2:
                bm.faces.new(q[::s]).material_index = m
    fondo = [col[0] for col in C]
    for a, b in zip(fondo, fondo[1:]):
        q = [v(a), v((-a[0] if a[0] else 0.0, a[1], a[2])), v((-b[0] if b[0] else 0.0, b[1], b[2])), v(b)]
        bm.faces.new([w for n, w in enumerate(q) if w is not q[n - 1]]).material_index = NERO
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    aperti = [e for e in bm.edges if len(e.link_faces) != 2]
    if aperti:
        print("[cinqueporte] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    for f in bm.faces:
        for y, z, r, fondo in ARCHI:
            if math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
                f.material_index = NERO


def pieghe(bm):
    """Marca vive le pieghe della lamiera: la spalla, la V del cofano, le due righe del paraurti dietro."""
    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if -2.15 < y < -1.05 and abs(x - F._vx(y)) < 0.004:
            return "v"
        if -1.95 < y < 2.36 and abs(x - F._sx(y)) < 0.002 and abs(z - F._sz(y)) < 0.002:
            return "spalla"
        for k in (3, 4):
            if y > 2.05 and abs(z - F.RIGHE[k](F.S(x, y))) < 0.0015:
                return k
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and (e.verts[0].co.xy - e.verts[1].co.xy).length > 0.008:
            e.smooth = False


def finestre(off, bm):
    """Fascia nera dei finestrini, bordi scuri di parabrezza e lunotto, poi i vetri."""
    fr, di = D["fronte"], D["dietro"]
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(P["scuro"]), "fianco", s, lambda f: f.material_index == PORTE and c(f).x * s > 0.4, convesso=True):    # in alto il bordo è quello della maglia
            f.material_index = NERO
    fine = [(x, y) for x, y, _ in L["fondo_parabrezza"]] + [(x, y) for x, y, _ in L["parabrezza"]] + [(0.50, -0.090), (0.30, -0.112), (0.0, -0.130)]
    for f in kit.taglia_vista(bm, doppio(fine), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in kit.taglia_vista(bm, doppio(di["lunotto_nero"]), "dietro", 1, lambda f: f.material_index == LUNOTTO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(fr["parabrezza_vetro"]), "fronte", 1, lambda f: nero(f) and -1.02 < c(f).y < -0.05 and c(f).z > 0.96 and f.normal.y < -0.1),
             ("Glass_Rear", doppio(di["lunotto_vetro"]), "dietro", 1, lambda f: nero(f) and 1.33 < c(f).y < 2.10 and c(f).z > 1.07 and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.93 and -0.72 < c(f).y < 1.34 and f.normal.x * s > 0.25
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P["vetro_porta_post"]), "fianco", s, fianco)]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for nome in ("Windshield", "Glass_Rear"):    # vetri curvi: lisci, se no il riflesso viene a strisce
        kit.liscia(bpy.data.objects[nome], 40)


def sfogo(y0, y1, z0, z1, k=0.0):
    """Contorno (y, z) di una delle tre prese sul parafango: un rettangolo coi capi tondi, sghembo; `k` lo stringe."""
    r, m, sg = (z1 - z0) / 2 - k, (z0 + z1) / 2, 0.012
    out = []
    for cy, a0 in ((y1 - k - r, -math.pi / 2), (y0 + k + r, math.pi / 2)):
        out += [(cy + r * math.cos(a0 + t) - sg * math.sin(a0 + t), m + r * math.sin(a0 + t)) for t in np.linspace(0, math.pi, 7)]
    return out


def tagli(bm):
    """Muso: griglia, bocca e nicchie dei fendinebbia. Parafanghi: tre prese per lato. Coda: vano della targa, pannello scuro, scarichi."""
    fr, di = D["fronte"], D["dietro"]
    davanti = lambda f: c(f).y < -1.95 and c(f).z < 0.70 and f.normal.y < -0.15
    dietro = lambda f: c(f).y > 2.35 and c(f).z < 0.92 and f.normal.y > 0.2
    kit.incavo_vista(bm, doppio(fr["griglia"]), "fronte", fondo=0.055, bordo=0.004, scelta=davanti, convesso=True)
    kit.incavo_vista(bm, doppio(fr["bocca"]), "fronte", fondo=0.045, bordo=0.008, scelta=davanti, convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr["nebbia"]]), "fronte", fondo=0.035, bordo=0.006, scelta=lambda f: davanti(f) and c(f).x * s > 0.3, convesso=True)
        for q in P["sfoghi"]:
            kit.incavo_vista(bm, inviluppo(sfogo(*q)), "fianco", s, fondo=0.020, bordo=0.003, scelta=lambda f: -1.25 < c(f).y < -0.7 and c(f).z > 0.6, convesso=True)
        x, z, a, b = di["scarico"]
        kit.incavo_vista(bm, inviluppo([(s * x + a * _sg(math.cos(t), 0.6), z + b * _sg(math.sin(t), 0.7)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]), "dietro",
                         fondo=0.045, bordo=0.006, scelta=lambda f: dietro(f) and c(f).x * s > 0.3, convesso=True)
    kit.incavo_vista(bm, doppio(di["targa"]), "dietro", fondo=0.022, bordo=0.012, materiale=None, scelta=dietro, convesso=True)
    for f in kit.taglia_vista(bm, doppio(di["pannello"]), "dietro", 1, dietro, convesso=True):
        f.material_index = PLASTICA
    bm.normal_update()


_sg = lambda a, e: math.copysign(abs(a) ** e, a)


def su_fianco(nome):
    """Una linea della porta [(y, z)] con la sua x."""
    return [(F.x_di(y, z), y, z) for y, z in D["porta"][nome]]


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, lungo il tetto."""
    giu = D["porta"]["giu"]
    sotto = [(F.x_fianco(y, giu), y, giu) for y in (-0.5, -0.2, 0.1)]
    return su_fianco("ant")[::-1] + sotto + su_fianco("b") + su_fianco("montante_b")[1:] + [p for p in reversed(L["gronda"]) if -0.70 < p[1] < 0.46]


def fili(ap):
    """Fessure e guarnizioni: fili neri, non solchi. Cromature attorno ai finestrini e alle prese dei parafanghi."""
    giu = D["porta"]["giu"]
    for s in (1, -1):
        ap.filo(rada(lato(L["muso_faro"][:-1] + [], s)), 0.007, passo=0.08)
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.0095), 0.007, 0.0050, True, 0.034)
        ap.filo(rada(lato([(F.x_fianco(y, giu), y, giu) for y in (0.345, 0.7, 1.05)] + su_fianco("post"), s)), passo=0.10)
        ap.filo(rada(lato([(x, y + 0.010, z) for x, y, z in su_fianco("montante_b")], s)), passo=0.10)
        ap.filo(rada(lato(L["costola"][1:], s)), 0.005, 0.0015, passo=0.12)
        ap.filo(rada(lato(L["baule"] + [(0.583, 2.468, 0.982), (0.580, 2.482, 0.970)] + L["baule_giu"][1:], s), 0.0005), 0.007, 0.005, passo=0.03)
        ap.filo(rada(lato(L["diag_ant"], s)), 0.006, passo=0.08)
        su, sotto = [p for p in L["gronda"] if p[1] > -0.70], [p for p in L["cintura"] if p[1] < 1.05]
        fine = [(F.x_di(y, z), y, z) for y, z in ((1.318, 1.17), (1.300, 1.105), (1.275, 1.065), (1.235, 1.040), (1.18, 1.022), (1.10, 1.008))]
        g = lambda y: (F._gx(y), y, F._gz(y))
        e = lambda y: (F._ex(y), y, F._ez(y))
        for tratto in ([e(-0.690)] + [p for p in su if p[1] < 0.45] + [g(0.485)], [g(0.522)] + [p for p in su if p[1] > 0.55] + fine[:3],
                       [e(-0.680)] + [p for p in sotto if -0.68 < p[1] < 0.35] + [e(0.362)], [e(0.402)] + [p for p in sotto if p[1] > 0.45] + fine[:1:-1]):
            ap.riga(lato(tratto, s), 0.012, 0.006, passo=0.08)
        for y, z, r, _ in ARCHI:                                                              # labbro dei passaruota, in tinta
            giro = [(y + (r + 0.010) * math.cos(t), z + (r + 0.010) * math.sin(t)) for t in np.linspace(-0.25, math.pi + 0.25, 35)]
            ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], 0.018, 0.005, False, 0.10)
        for q in P["sfoghi"]:                                                                 # cornici cromate delle prese
            ap.riga([(s * F.x_fianco(y, z), y, z) for y, z in sfogo(*q, -0.001)], 0.007, 0.004, True, 0.03)
        y, z = P["ripetitore"]
        kit.disco(ap.chiaro, (s * (F.x_fianco(y, z) + 0.002), y, z), (s, 0, 0), 0.013, seg=10, spessore=0.006)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.007, passo=0.08)
    ap.filo(rada(tutta(L["coda_su"][:-1])), 0.008, passo=0.08)
    y, z, ry, rz = P["tappo"]                                                                 # sportellino del serbatoio, solo a sinistra
    ap.filo([(F.x_di(y + ry * math.cos(a), z + rz * math.sin(a)), y + ry * math.cos(a), z + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]],
            0.005, 0.002, True)


def fari(ap, luci):
    """Fari a mandorla: due proiettori e la fila di led in basso; fendinebbia nelle nicchie."""
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["faro_giu"], s), lato(L["faro_su"], s), 16, 5, 0.010, FUMO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(lato(L["faro_giu"] + L["faro_su"][-2:0:-1], s), 0.012, 0.004, True)
        led = [(x, 0.578 + 0.010 * ((x - 0.55) / 0.22) ** 2, 0.008) for x in np.linspace(0.545, 0.785, 9)]
        for x, z, r in [(0.742, 0.650, 0.042), (0.628, 0.644, 0.033)] + led:
            p, no, _, _ = al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))
            kit.luce_tonda(luci["Headlights"], p + no * (0.006 if r > 0.02 else 0.011), no, r, kit.rett_luce("faro_tondo") if r > 0.02 else CHIARO, seg=16 if r > 0.02 else 6,
                           spessore=0.012, bombatura=0.10 * r + 0.004, anelli=2)
        x, z, r = D["fronte"]["luce_nebbia"]
        p, no, _, _ = al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))
        kit.luce_tonda(luci["Headlights"], p - no * 0.006, (no + Vector((0, -1, 0))).normalized(), r, kit.rett_luce("faro_tondo"), seg=14, spessore=0.03, bombatura=0.006, anelli=2)


def fanali(ap, luci):
    """Fanali a triangolo rossi con la striscia chiara della retromarcia in basso."""
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["fanale_est"], s), lato(L["fanale_int"], s), 12, 6, 0.009, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.filo(lato(L["fanale_est"] + L["fanale_int"][::-1], s), 0.009, 0.0035, True)
        al = BVHTree.FromBMesh(ap.src)
        su = lambda x, z: tuple(al.ray_cast(Vector((s * x, 4, z)), Vector((0, -1, 0)))[0])
        n, _ = kit.nastro_3d(ap.src, [su(x, 0.694) for x in (0.762, 0.70, 0.64, 0.585)], [su(x, 0.727) for x in (0.766, 0.70, 0.64, 0.598)], 6, 1, 0.012, CHIARO)
        kit.unisci(luci["Taillights"], n)
        ap.filo([su(*q) for q in D["dietro"]["lente"]], 0.004, 0.0115, True)


def griglia(ap):
    """La griglia ovale: anello cromato con la V in alto, stecche verticali incavate; rete nella bocca e nelle nicchie."""
    fr = D["fronte"]
    y_di = F.tab([(0.0, -2.419)] + [(x, y) for x, y in D["muso_cilindro"]["pianta"]])
    prof = lambda x: float(np.interp(abs(x), *y_di))
    met = fr["griglia"]
    bordo = [(x, z) for x, z in met] + [(-x, z) for x, z in met[-2:0:-1]]
    cz = 0.520
    al = lambda x, z, d: (math.copysign(max(0.0, abs(x) - d * 1.1), x), cz + (z - cz) * (1 - d / 0.125))
    giro = lambda d, su: [(al(x, z, d)[0], prof(x) - su, al(x, z, d)[1]) for x, z in bordo]

    def anello(dove, strati):
        bm = bmesh.new()
        a_ = [[bm.verts.new(p) for p in giro(d, h)] for d, h in strati]
        n = len(bordo)
        for a, b in zip(a_, a_[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.normal_update()
        if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        kit.unisci(dove, bm)
    anello(ap.chiaro, ((-0.004, -0.006), (-0.001, 0.007), (0.006, 0.010), (0.013, 0.004), (0.016, -0.020)))
    kit.unisci(ap.vernice, kit.loft([[(x, -2.419 + d, z) for x, z in ((-0.056, 0.6530), (0.0, 0.603), (0.056, 0.6530))] for d in (-0.003, 0.060)]))    # la V in tinta
    alto = F.tab([(x, z - 0.010) for x, z in met[:9]])
    basso = F.tab([(x, z + 0.010) for x, z in met[9:]])
    for k in range(-7, 8):                                                                     # stecche
        x = 0.0525 * k
        z0, z1 = float(np.interp(abs(x), *basso)), float(np.interp(abs(x), *alto))
        yy = lambda z: prof(x) + 0.020 + 0.012 * abs((z - cz) / 0.12) ** 2
        kit.unisci(ap.plastica, kit.loft([[(x - 0.0045, yy(z), z), (x + 0.0045, yy(z), z), (x + 0.0035, yy(z) + 0.026, z), (x - 0.0035, yy(z) + 0.026, z)] for z in np.linspace(z0, z1, 4)]))
    kit.scatola(ap.nero, -0.265, 0.265, -2.428, -2.395, 0.262, 0.378)                           # portatarga
    alb = BVHTree.FromBMesh(ap.src)
    y = lambda x, z: alb.ray_cast(Vector((float(x), -4, z)), Vector((0, 1, 0)))[0].y
    for q, zs, xs, segni in ((doppio(fr["bocca"]), (0.272, 0.292, 0.312, 0.332), (-0.30, -0.18, -0.06, 0.06, 0.18, 0.30), (1,)),
                             (inviluppo(fr["nebbia"]), (0.318, 0.338, 0.358), (0.55, 0.62), (1, -1))):
        for s in segni:
            for z in zs:
                t = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[1] - z) * (b[1] - z) < 0)
                n = 4 if len(segni) > 1 else 7
                kit.unisci(ap.plastica, kit.loft([[(s * x, y(s * x, z) + a, z + b) for a, b in ((0.014, -0.0025), (0.014, 0.0025), (0.026, 0.0025), (0.026, -0.0025))]
                                                  for x in np.linspace(t[0], t[-1], n)]))
            for x in xs:
                t = sorted(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(q, q[1:] + q[:1]) if (a[0] - x) * (b[0] - x) < 0)
                ym = y(s * x, (t[0] + t[-1]) / 2)
                kit.scatola(ap.plastica, s * x - 0.003, s * x + 0.003, ym + 0.016, ym + 0.030, t[0], t[-1])


def maniglie(ap):
    """Le quattro maniglie cromate, a mandorla."""
    for s in (1, -1):
        for y0, y1, zm in P["maniglie"]:
            anelli = []
            for t in np.linspace(0, 1, 9):
                y = y0 + (y1 - y0) * t
                z = zm - 0.004 + 0.006 * t
                r = max(0.25, math.sin(math.pi * min(max(t, 0.03), 0.97)) ** 0.55)
                x = min(F.x_di(y, z + 0.012), F.x_di(y, z))
                anelli.append([(s * (x + 0.004 + dx * r), y, z + dz * r) for dx, dz in ((-0.012, -0.013), (0.013, -0.013), (0.022, -0.002), (0.018, 0.010), (0.006, 0.014), (-0.014, 0.012))])
            kit.unisci(ap.chiaro, kit.loft(anelli))


def coda(ap):
    """La modanatura sopra la targa e i quattro terminali di scarico."""
    bm = []
    for x in np.linspace(-0.378, 0.378, 9):
        k = 1 - (abs(x) / 0.378) ** 6 * 0.6
        y = 2.590 - 0.075 * (x / 0.378) ** 2
        z = 0.908 - 0.006 * (x / 0.378) ** 2
        bm.append([(x, y - 0.075, z + 0.022 * k), (x, y - 0.012, z + 0.018 * k), (x, y, z + 0.006 * k), (x, y - 0.004, z - 0.010 * k), (x, y - 0.018, z - 0.020 * k), (x, y - 0.075, z - 0.020 * k)])
    kit.unisci(ap.vernice, kit.loft(bm))
    x, z, _, _ = D["dietro"]["scarico"]
    for s in (1, -1):
        for d in (-0.050, 0.050):
            kit.tubo(ap.chiaro, (s * x + d, 2.42, z), (s * x + d, 2.585 - 0.12 * d * s, z), 0.041, seg=14)
            kit.disco(ap.nero, (s * x + d, 2.586 - 0.12 * d * s, z), (0, 1, 0), 0.034, seg=14, spessore=0.002)


def accessori(ap):
    """Specchietti in tinta, tergicristalli, antenna."""
    specchi = bmesh.new()
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        faccia = [(0.815, 1.030), (0.822, 1.004), (0.865, 0.990), (0.940, 0.992), (1.005, 1.000), (1.022, 1.030), (1.018, 1.070), (0.990, 1.100), (0.930, 1.120), (0.875, 1.122), (0.842, 1.096)]
        cx, cz = 0.920, 1.055
        fette = [(-0.424, 0.0, 0.97), (-0.434, 0.0, 1.0), (-0.480, 0.0, 0.98), (-0.525, -0.004, 0.86), (-0.556, -0.012, 0.64), (-0.572, -0.020, 0.34)]
        kit.unisci(ap.vernice, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.86), -0.4225, cz + (z - cz) * 0.84)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        x_ = lambda y, z: al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x
        base = [(-0.660, 0.960), (-0.490, 0.962), (-0.490, 1.060), (-0.560, 1.020)]                                    # triangolo nell'angolo del vetro
        kit.unisci(ap.nero, kit.loft([[(s * (x_(y, z) - 0.010), y, z) for y, z in base], [(s * (x_(y, z) + 0.006), y, z) for y, z in base]]))
        a = [(-0.600, 0.966), (-0.470, 0.966), (-0.470, 0.996), (-0.570, 1.000)]                                        # braccio
        kit.unisci(ap.vernice, kit.loft([[(s * 0.775, y, z) for y, z in a], [(s * 0.900, y + 0.030, z + 0.016) for y, z in a]]))

    def su(x, z, h, verso=-1):               # punto sul vetro visto da davanti (o da dietro)
        hit, no, _, _ = al.ray_cast(Vector((x, 4 * verso, z)), Vector((0, -verso, 0)))
        return hit + no * h
    for perno, lama in (((0.52, 0.985), [(0.40, 1.010), (0.22, 1.024), (0.0, 1.022), (-0.16, 1.012)]), ((-0.10, 0.990), [(-0.18, 1.006), (-0.34, 1.018), (-0.50, 1.018), (-0.63, 1.010)])):
        q = [su(x, z, 0.012) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.014), q[1] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
    b = al.ray_cast(Vector((0, 1.28, 4)), Vector((0, 0, -1)))[0]                                                        # antenna in fondo al tetto
    kit.tubo(ap.nero, b, b + Vector((0, 0.010, 0.016)), 0.014, seg=8, r2=0.008)
    kit.tubo(ap.nero, b + Vector((0, 0.008, 0.014)), b + Vector((0, 0.045, 0.055)), 0.004, seg=5, r2=0.003)
    return specchi


def interni(off):
    """Quattro poltrone coi poggiatesta, plancia con la palpebra e l'orologio, volante a sinistra, tunnel lungo, ripiano dietro, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.14, s * 0.67))
        kit.prisma(bm, [(-0.27, 0.27), (0.22, 0.27), (0.26, 0.45), (-0.27, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.17, 0.43), (0.33, 0.43), (0.50, 1.00), (0.36, 1.02)], 0, *xs)
        kit.prisma(bm, [(0.42, 1.03), (0.51, 1.02), (0.54, 1.18), (0.46, 1.19)], 0, *sorted((s * 0.28, s * 0.53)))
        kit.scatola(bm, *sorted((s * 0.785, s * 0.800)), -0.68, 1.25, 0.27, 0.90)
        kit.prisma(bm, [(0.78, 0.27), (1.24, 0.27), (1.24, 0.45), (0.76, 0.48)], 0, *sorted((s * 0.08, s * 0.64)))
        kit.prisma(bm, [(1.20, 0.43), (1.34, 0.43), (1.48, 0.98), (1.35, 1.00)], 0, *sorted((s * 0.06, s * 0.64)))
        kit.prisma(bm, [(1.40, 0.99), (1.48, 0.98), (1.51, 1.12), (1.44, 1.13)], 0, *sorted((s * 0.24, s * 0.48)))
    kit.prisma(bm, [(-0.86, 0.58), (-0.52, 0.58), (-0.48, 0.80), (-0.58, 0.905), (-0.86, 0.925)], 0, -0.74, 0.74)
    kit.prisma(bm, [(-0.60, 0.89), (-0.48, 0.87), (-0.52, 0.965), (-0.66, 0.955)], 0, 0.20, 0.60)                      # palpebra
    kit.scatola(bm, -0.56, 0.56, 1.46, 1.90, 1.010, 1.030)                                    # ripiano dietro
    kit.scatola(bm, -0.11, 0.11, -0.56, 1.10, 0.26, 0.42, smusso=0.02)
    kit.prisma(bm, [(-0.56, 0.36), (-0.38, 0.40), (-0.50, 0.76), (-0.56, 0.76)], 0, -0.14, 0.14)
    kit.scatola(bm, -0.785, 0.785, -0.72, 1.24, 0.250, 0.262)
    kit.scatola(bm, -0.76, 0.76, -0.74, -0.72, 0.250, 0.68)
    kit.scatola(bm, -0.60, 0.60, 1.24, 1.38, 0.250, 0.45)
    kit.tubo(bm, (0.0, -0.30, 0.40), (0.0, -0.27, 0.53), 0.013, seg=6)
    ce = Vector((0.40, -0.33, 0.86))
    n = Vector((0.0, 0.90, 0.43)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.185 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.185, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.06, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.26, 0.03, seg=6)
    kit.scatola(bm, -0.11, 0.11, -0.30, -0.275, 1.225, 1.285, smusso=0.01)
    kit.tubo(bm, (0.0, -0.285, 1.28), (0.0, -0.26, 1.315), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"][k == "post"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("maserotti_cinqueporte")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.82)
    vasche.free()
    passaruota_neri(bm)
    if BLOCCO:
        for f in bm.faces:
            f.material_index = 0 if f.material_index > PLASTICA else f.material_index
    else:
        finestre(off, bm)
        tagli(bm)
    bm.normal_update()
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    passaruota_neri(bm)
    print("[cinqueporte] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    pieghe(bm)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 32, pesata=True, vivi=True)
    ruote(off)
    if not BLOCCO:
        fili(ap)
        fari(ap, luci)
        fanali(ap, luci)
        griglia(ap)
        maniglie(ap)
        coda(ap)
        specchi = accessori(ap)
        for b in (ap.nero, ap.plastica, ap.chiaro, ap.vernice, specchi):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        for b in (ap.chiaro, ap.vernice, specchi):
            kit.uv_scatola(b, b.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Plastic", ap.plastica, off.m("sotto")), 40)
        kit.unisci(ap.chiaro, specchi)
        kit.liscia(off.oggetto("Body_Chrome", ap.chiaro, off.m("cromo")), 40)
        kit.liscia(off.oggetto("Body_Trim", ap.vernice, off.m("corpo")), 40)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(2.572, 0.728), (2.580, 0.728), (2.560, 0.838), (2.552, 0.838)], 0, -0.26, 0.26)
        kit.scatola(luci["Numberplate_Front"], -0.26, 0.26, -2.436, -2.428, 0.265, 0.375)
        r = D["ruote"]
        kit.sottoscocca(off, -2.20, 1.98, lambda y: 0.66, lambda y: F.RIGHE[0](F.S(0.80, y)) + 0.006,
                        [(r[k]["y"], r[k]["z"], r["carreggiata"][k == "post"]) for k in ("ant", "post")], motore="davanti", trazione="dietro", scarico=1, luce=0.14)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
