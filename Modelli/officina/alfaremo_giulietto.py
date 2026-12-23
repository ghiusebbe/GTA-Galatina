"""Ricetta: Alfa Remo Giulietto, compatta italiana a cinque porte del 2010 (veicolo 540 del gioco), fatta da zero dai disegni.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com 'Alfa Romeo Giulietta 2011' (https://getoutlines.com/blueprints/22398/2011-alfa-romeo-giulietta-tag-blueprints,
  CC BY 4.0, 1128x970 px, 254 px/m): fianco, fronte e dietro alla stessa scala. Manca la vista da sopra.
- foto: Wikimedia Commons, '2011 Alfa Romeo Giulietta Veloce JTDm-2 2.0' Front e Rear. Calcolata la posizione delle due riprese,
  danno la larghezza di ogni punto della fiancata (le due foto vanno d'accordo entro 1 cm), i colori e i dettagli.
- scheda tecnica (auto-data.net e it.wikipedia): 4,351 x 1,798 x 1,465 m, passo 2,634, carreggiate 1,554, gomme 205/55 R16 o
  225/45 R17, motore davanti, trazione davanti.
Muso verso -Y, sinistra = +X, terra a z = 0.

La superficie sta in alfaremo_giulietto_forma.py. Fili, scudetto e pezzi appoggiati usano gli attrezzi di alfaremo_165.py.
Stimati: interni, sotto, disegno dei cerchi (dalla raccolta comune), rete delle prese d'aria.

Uso: blender -b --python Modelli/officina/alfaremo_giulietto.py -- <cartella>          prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/alfaremo_giulietto.py -- <cartella> blocco   solo la forma
     blender -b --python Modelli/officina/alfaremo_giulietto.py                         zip per il gioco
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
import alfaremo_giulietto_forma as F         # noqa: E402
import kit                                   # noqa: E402
from alfaremo_165 import CHIARO, LUCE, NERO, PLASTICA, ROSSO, Appoggio, dentro, doppio, lato, rada, tutta  # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_Sport2G_10Slot"
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.52) for k in ("ant", "post")]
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
        if zona == "sopra" and i < 3 and -0.90 < y < 1.38:
            m = PORTE
        elif zona == "sopra" and i >= 4 and -1.10 < y < -0.22:
            m = CRISTALLO
        elif (zona == "sopra" and i >= 4 and y > 1.30) or (zona == "coda" and j > 0):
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
        print("[giulietto] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    for f in bm.faces:
        for y, z, r, fondo in ARCHI:
            if math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
                f.material_index = NERO


def pieghe(bm):
    """Marca vive le pieghe della lamiera: la spalla sulla fiancata e la V del cofano."""
    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if -2.12 < y < -1.25 and z > 0.76 and abs(x - F._kx(y)) < 0.006:
            return "v"
        return "spalla" if -1.80 < y < 1.66 and abs(z - F.z_piega(F.S(x, y))) < 0.002 else None
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and abs(e.verts[0].co.y - e.verts[1].co.y) > 0.008:
            e.smooth = False


def finestre(off, bm):
    """Fascia nera dei finestrini, bordi scuri di parabrezza e lunotto, poi i vetri."""
    fr, di = D["fronte"], D["dietro"]
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(P["scuro"]), "fianco", s, lambda f: f.material_index == PORTE and c(f).x * s > 0.4, convesso=True):    # in alto il bordo è quello della maglia
            f.material_index = NERO
    fine = [(x, y + 0.004) for x, y, _ in L["cofano_fine"]]
    for f in kit.taglia_vista(bm, doppio(fine + [(x, y) for x, y, _ in L["parabrezza"]]), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in kit.taglia_vista(bm, doppio(di["lunotto_nero"][1:-1] + [[0, 1.40], [0, 1.044]]), "dietro", 1, lambda f: f.material_index == LUNOTTO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(fr["parabrezza_vetro"]), "fronte", 1, lambda f: nero(f) and -1.15 < c(f).y < -0.2 and c(f).z > 0.97 and f.normal.y < -0.1),
             ("Glass_Rear", doppio(di["lunotto_vetro"]), "dietro", 1, lambda f: nero(f) and c(f).y > 1.25 and c(f).z > 1.03 and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.90 and -0.88 < c(f).y < 1.30 and f.normal.x * s > 0.25
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore")]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for nome in ("Windshield", "Glass_Rear"):    # vetri curvi: lisci, se no il riflesso viene a strisce
        kit.liscia(bpy.data.objects[nome], 40)


def tagli(bm):
    """Muso: le quattro bocche con la rete. Coda: vano della targa ed estrattore di plastica nera."""
    fr, di = D["fronte"], D["dietro"]
    davanti = lambda f: c(f).y < -1.75 and c(f).z < 0.60 and f.normal.y < -0.2
    dietro = lambda f: c(f).y > 1.72 and c(f).z < 0.75 and f.normal.y > 0.2
    for s in (1, -1):
        for k in ("rete", "rete_nebbia"):
            kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr[k]]), "fronte", fondo=0.035, bordo=0.006,
                             scelta=lambda f: davanti(f) and c(f).x * s > -0.02, convesso=True)
    kit.incavo_vista(bm, doppio(di["targa"]), "dietro", fondo=0.020, bordo=0.014, materiale=None, scelta=dietro, convesso=True)
    for f in kit.taglia_vista(bm, doppio([(x, z) for x, _, z in L["estrattore"]] + [(0.70, 0.20)]), "dietro", 1, dietro, convesso=True):
        f.material_index = PLASTICA
    bm.normal_update()


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, lungo il tetto."""
    return L["porta_ant"] + L["porta_giu"][1:3] + L["montante_b"][::-1][1:] + [p for p in reversed(L["gronda"]) if p[1] < 0.35]


def fili(ap):
    """Fessure e guarnizioni: fili neri, non solchi. Cromature attorno ai finestrini."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.0095), 0.007, 0.0050, True, 0.034)
        ap.filo(rada(lato([(x, y + 0.010, z) for x, y, z in L["montante_b"]], s)), passo=0.10)
        ap.filo(rada(lato([(0.840, 0.217, 0.262)] + L["porta_giu"][3:5] + L["porta_post"][::-1], s)), passo=0.10)
        ap.filo(rada(lato(L["portellone"], s)), 0.008, passo=0.08)
        ap.filo(rada(lato(L["portellone_giu"], s)), 0.007, passo=0.08)
        ap.filo(rada(lato(L["costola"][1:], s)), 0.005, 0.0015, passo=0.12)
        ap.filo(rada(lato(L["diag_ant"], s)), 0.006, passo=0.08)
        ap.filo(rada(lato(L["diag_post"], s)), 0.006, passo=0.08)
        su, giu = [p for p in L["gronda"] if p[1] > -0.78], L["cintura"]
        g = lambda y: (F._gx(y), y, F._gz(y))
        for tratto in ([p for p in su if p[1] < 0.35] + [g(0.378)], [g(0.408)] + [p for p in su if p[1] > 0.45] + [(0.690, 1.250, 1.170)] + [(0.717, 1.196, 1.093)],
                       [p for p in giu if p[1] < 0.26] + [(0.787, 0.270, 1.002)], [(0.785, 0.300, 1.004)] + [p for p in giu if p[1] > 0.3]):
            ap.riga(lato(tratto, s), 0.012, 0.006, passo=0.07)
        for y, z, r, _ in ARCHI:                                                              # labbro dei passaruota, in tinta
            giro = [(y + (r + 0.010) * math.cos(t), z + (r + 0.010) * math.sin(t)) for t in np.linspace(-0.12, math.pi + 0.12, 33)]
            ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], 0.018, 0.005, False, 0.10)
        f = P["fregio"]                                                                       # fregio sul parafango
        q = lambda z, a: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(f["y"][0] + a, f["y"][1] - a, 4)]
        n, _ = kit.nastro_3d(ap.src, q(f["z"][0], 0.004), q(f["z"][1], 0.0), 3, 1, 0.005)
        kit.unisci(ap.chiaro, n)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.007, passo=0.08)
    ap.filo(rada(tutta(L["coperchio_giu"][::-1])), 0.007, passo=0.08)
    y, z, ry, rz = P["tappo"]                                                                 # sportellino del serbatoio, solo a destra
    ap.filo([(-F.x_fianco(y + ry * math.cos(a), z + rz * math.sin(a)), y + ry * math.cos(a), z + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]],
            0.005, 0.002, True)


def fari(ap, luci):
    """Fari a goccia col proiettore tondo, fendinebbia nelle bocche ai lati."""
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["faro_giu"], s), lato(L["faro_su"], s), 16, 5, 0.010, FUMO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(lato(L["faro_giu"] + L["faro_su"][-2:0:-1], s), 0.014, 0.004, True)
        for x, z, r in D["fronte"]["parabole"]:                                                # proiettore, abbagliante, fila di led
            p, no, _, _ = al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))
            kit.luce_tonda(luci["Headlights"], p + no * 0.006, no, r, kit.rett_luce("faro_tondo") if r > 0.02 else CHIARO, seg=16 if r > 0.02 else 6,
                           spessore=0.012, bombatura=0.10 * r + 0.004, anelli=2)
        x, z, r = D["fronte"]["nebbia"]
        y = al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))[0].y
        kit.luce_tonda(luci["Headlights"], Vector((s * x, y + 0.006, z)), Vector((s * 0.25, -1, 0)).normalized(), r, kit.rett_luce("faro_tondo"), seg=14,
                       spessore=0.03, bombatura=0.006, anelli=2)


def fanali(ap, luci):
    """Fanali rossi che girano dal portellone alla fiancata, retromarcia chiara, catarifrangenti nel paraurti."""
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["fanale_giu"], s), lato(L["fanale_su"], s), 18, 4, 0.009, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.filo(lato(L["fanale_giu"] + L["fanale_su"][-2:0:-1], s), 0.009, 0.0035, True)
        al = BVHTree.FromBMesh(ap.src)
        su = lambda x, z: tuple(al.ray_cast(Vector((s * x, 4, z)), Vector((0, -1, 0)))[0])
        q = D["dietro"]["retromarcia"]
        n, _ = kit.nastro_3d(ap.src, [su(*q[3]), su(*q[2])], [su(*q[0]), su(*q[1])], 3, 1, 0.012, CHIARO)
        kit.unisci(luci["Taillights"], n)
        ap.filo([su(0.652, 0.985), su(0.634, 0.93), su(0.612, 0.882)], 0.005, 0.0115)                     # taglio del portellone sul fanale
        q = D["dietro"]["catarifrangente"]
        n, _ = kit.nastro_3d(ap.src, [su(*p) for p in (q[4], q[5], q[0])], [su(*p) for p in (q[3], q[2], q[1])], 5, 1, 0.005, ROSSO)
        kit.unisci(luci["Taillights"], n)


def scudetto(ap):
    """Lo scudetto: cornice cromata a triangolo, fondo nero e barre."""
    y_di = F.morbida([(z, y) for y, z in D["profilo_muso"] if 0.31 < z < 0.76])
    fr = D["fronte"]["scudo"]
    bordo = [(-x, z) for x, z in fr[::-1] if x > 0] + [(x, z) for x, z in fr if x > 0]
    cz = 0.60
    prof = lambda x, z: y_di(z) + 0.030 * (x / 0.19) ** 2
    giro = lambda k, su: [(x * k, prof(x * k, cz + (z - cz) * k) - su, cz + (z - cz) * k) for x, z in bordo]

    def anello(dove, strati):
        bm = bmesh.new()
        a_ = [[bm.verts.new(p) for p in giro(k, h)] for k, h in strati]
        n = len(bordo)
        for a, b in zip(a_, a_[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.normal_update()
        if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        kit.unisci(dove, bm)
    anello(ap.vernice, ((1.10, -0.060), (1.045, -0.012), (1.02, 0.000), (0.985, 0.001)))       # il colletto in tinta che lo raccorda al muso
    anello(ap.nero, ((0.995, 0.000), (0.99, 0.002), (0.95, 0.002)))                            # guarnizione scura
    anello(ap.chiaro, ((0.965, -0.010), (0.955, 0.009), (0.90, 0.013), (0.835, 0.011), (0.80, -0.006)))
    largo = lambda k: (lambda t: (lambda z: float(np.interp(z, t[0], t[1]))))(tuple(np.array(sorted((cz + (z - cz) * k, x * k) for x, z in fr[:4])).T))
    w = largo(0.83)
    zs = (0.393, 0.42, 0.47, 0.52, 0.57, 0.62, 0.67, 0.695, 0.712)
    bm = bmesh.new()
    vv = [[bm.verts.new((k * w(z), prof(0, z) + 0.006, z)) for k in (-1, 1)] for z in zs]
    for a, b in zip(vv, vv[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(ap.nero, bm)
    for z in (0.455, 0.505, 0.555, 0.605, 0.655):                                              # barre
        kit.unisci(ap.plastica, kit.loft([[(x, prof(x, z) - 0.004, z - 0.006), (x, prof(x, z) - 0.006, z + 0.006), (x, prof(0, z) + 0.008, z + 0.006),
                                           (x, prof(0, z) + 0.008, z - 0.006)] for x in (-w(z), 0.0, w(z))]))


def reti(ap):
    """Rete delle bocche: listelli sottili orizzontali e qualche montante, un filo dentro la lamiera."""
    al = BVHTree.FromBMesh(ap.src)
    y = lambda x, z: al.ray_cast(Vector((float(x), -4, z)), Vector((0, 1, 0)))[0].y
    for nome, zs, xs in (("rete", (0.306, 0.334, 0.362, 0.390, 0.418), (0.14, 0.21, 0.28, 0.35)), ("rete_nebbia", (0.306, 0.334, 0.396, 0.424), (0.52, 0.65))):
        q = inviluppo(D["fronte"][nome])
        for s in (1, -1):
            for z in zs:
                t = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[1] - z) * (b[1] - z) < 0)
                kit.unisci(ap.plastica, kit.loft([[(s * x, y(s * x, z) + 0.012, z - 0.003), (s * x, y(s * x, z) + 0.012, z + 0.003), (s * x, y(s * x, z) + 0.024, z + 0.003),
                                                   (s * x, y(s * x, z) + 0.024, z - 0.003)] for x in np.linspace(t[0], t[-1], 4)]))
            for x in xs:
                t = sorted(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(q, q[1:] + q[:1]) if (a[0] - x) * (b[0] - x) < 0)
                kit.scatola(ap.plastica, s * x - 0.003, s * x + 0.003, y(s * x, 0.36) + 0.014, y(s * x, 0.36) + 0.026, t[0], t[-1])


def maniglie(ap):
    """Maniglie cromate delle porte davanti; quelle dietro sono nascoste nel montante nero."""
    (y0, y1), (z0, z1) = P["maniglia"]["y"], P["maniglia"]["z"]
    zm = (z0 + z1) / 2
    for s in (1, -1):
        anelli = []
        for t in np.linspace(0, 1, 9):
            y = y0 + (y1 - y0) * t
            r = max(0.30, math.sin(math.pi * min(max(t, 0.03), 0.97)) ** 0.40)
            anelli.append([(s * (F.x_fianco(y, zm) + 0.004 + dx * r), y, zm + 0.004 * t + dz * r)
                           for dx, dz in ((-0.010, -0.014), (0.012, -0.016), (0.022, -0.004), (0.020, 0.010), (0.008, 0.016), (-0.010, 0.012))])
        kit.unisci(ap.chiaro, kit.loft(anelli))


def spoiler(ap, luci):
    """Lo spoiler in cima al portellone, in tinta, con la terza luce stop nel bordo."""
    al = BVHTree.FromBMesh(ap.src)
    xs = (0.0, 0.12, 0.24, 0.35, 0.44, 0.51, 0.555, 0.582)
    ry = kit.tab([(0.0, 1.300), (0.35, 1.300), (0.45, 1.303), (0.525, 1.320), (0.555, 1.348), (0.582, 1.386)])
    fy = kit.tab([(0.0, 1.546), (0.20, 1.540), (0.35, 1.522), (0.44, 1.495), (0.51, 1.462), (0.555, 1.428), (0.582, 1.404)])
    fz = kit.tab([(0.0, 1.382), (0.20, 1.379), (0.35, 1.368), (0.44, 1.350), (0.51, 1.324), (0.555, 1.296), (0.582, 1.272)])
    fh = kit.tab([(0.0, 0.034), (0.30, 0.032), (0.44, 0.026), (0.582, 0.006)])
    quota = lambda x, y: al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))[0].z
    I = lambda t, a: float(np.interp(a, *t))
    anelli = []
    for x in [-a for a in xs[:0:-1]] + list(xs):
        a = abs(x)
        y0, y1, z1, h = I(ry, a), I(fy, a), I(fz, a), I(fh, a)
        z0 = quota(x, y0)
        ym = (y0 + y1) / 2
        anelli.append([(x, y0, z0 - 0.006), (x, y0 + 0.002, z0 + 0.0015), (x, ym, max((z0 + z1) / 2 + 0.006, quota(x, ym) + 0.002)), (x, y1 - 0.010, z1 + 0.001), (x, y1, z1 - 0.007),
                       (x, y1 - 0.004, z1 - h), (x, y1 - 0.030 * (1 - a / 0.65), z1 - h - 0.002), (x, y0 + (y1 - y0) * 0.45, quota(x, y0 + (y1 - y0) * 0.45) - 0.010)])
    kit.unisci(ap.vernice, kit.loft(anelli))
    st = bmesh.new()
    p = [[st.verts.new((x, I(fy, abs(x)) - 0.0005 + d, I(fz, abs(x)) - q)) for q, d in ((0.030, -0.001), (0.009, 0.003))] for x in np.linspace(-0.155, 0.155, 7)]
    for u, w in zip(p, p[1:]):
        f = st.faces.new((u[0], u[1], w[1], w[0]))
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    kit.uv_piano(st, st.faces, (-1, 0, 0), (0, 0, 1), ROSSO)
    kit.unisci(luci["Taillights"], st)


def accessori(ap):
    """Specchietti in tinta col braccio nero, tergicristalli davanti e dietro, antenna, scarico."""
    specchi = bmesh.new()
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        faccia = [(0.815, 1.030), (0.830, 0.998), (0.880, 0.992), (0.955, 0.996), (0.995, 1.012), (1.010, 1.038), (0.990, 1.066), (0.940, 1.098), (0.875, 1.118), (0.838, 1.108),
                  (0.818, 1.075)]
        cx, cz = 0.905, 1.050
        fette = [(-0.470, 0.0, 0.97), (-0.480, 0.0, 1.0), (-0.530, 0.0, 0.98), (-0.580, -0.004, 0.88), (-0.620, -0.012, 0.68), (-0.643, -0.020, 0.38)]
        kit.unisci(ap.vernice, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.86), -0.4685, cz + (z - cz) * 0.84)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        x_ = lambda y, z: al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x
        base = [(-0.825, 0.962), (-0.610, 0.972), (-0.625, 1.080), (-0.700, 1.035)]                                    # triangolo nell'angolo del vetro
        kit.unisci(ap.nero, kit.loft([[(s * (x_(y, z) - 0.010), y, z) for y, z in base], [(s * (x_(y, z) + 0.006), y, z) for y, z in base]]))
        a = [(-0.690, 0.975), (-0.560, 0.975), (-0.560, 1.005), (-0.660, 1.010)]                                        # braccio
        kit.unisci(ap.nero, kit.loft([[(s * 0.775, y, z) for y, z in a], [(s * 0.890, y + 0.030, z + 0.012) for y, z in a]]))

    def su(x, z, h, verso=-1):               # punto sul vetro visto da davanti (o da dietro)
        hit, no, _, _ = al.ray_cast(Vector((x, 4 * verso, z)), Vector((0, -verso, 0)))
        return hit + no * h
    for perno, lama in (((0.44, 1.012), [(0.33, 1.040), (0.20, 1.050), (0.0, 1.046), (-0.18, 1.036)]), ((-0.16, 1.012), [(-0.22, 1.032), (-0.36, 1.044), (-0.50, 1.046), (-0.62, 1.040)])):
        q = [su(x, z, 0.012) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.014), q[1] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
    q = [su(x, z, 0.014, 1) for x, z in ((0.42, 1.110), (0.28, 1.114), (0.14, 1.116), (0.05, 1.112))]                   # dietro
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.008, seg=4)
    kit.tubo(ap.nero, su(0.0, 1.082, 0.012, 1), su(0.20, 1.118, 0.022, 1), 0.013, seg=5, r2=0.008)
    kit.disco(ap.nero, su(0.0, 1.080, 0.016, 1), (0, 0.65, 0.75), 0.024, seg=10, spessore=0.03)
    b = al.ray_cast(Vector((0, 1.16, 4)), Vector((0, 0, -1)))[0]                                                        # antenna in fondo al tetto
    kit.tubo(ap.nero, b, b + Vector((0, 0.014, 0.024)), 0.016, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.012, 0.022)), b + Vector((0, 0.17, 0.17)), 0.005, seg=5, r2=0.003)
    x, z, r = D["dietro"]["scarico"]
    kit.tubo(ap.chiaro, (x, 1.80, z), (x, 2.010, z), r, seg=14)
    kit.disco(ap.nero, (x, 2.011, z), (0, 1, 0), r * 0.86, seg=14, spessore=0.002)
    return specchi


def interni(off):
    """Sedili coi poggiatesta, divano, plancia con la palpebra, volante a sinistra, leva, cappelliera, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.11, s * 0.61))
        kit.prisma(bm, [(-0.33, 0.29), (0.14, 0.29), (0.18, 0.48), (-0.33, 0.52)], 0, *xs)
        kit.prisma(bm, [(0.10, 0.46), (0.25, 0.46), (0.41, 1.03), (0.28, 1.05)], 0, *xs)
        kit.prisma(bm, [(0.33, 1.07), (0.42, 1.06), (0.45, 1.21), (0.37, 1.22)], 0, *sorted((s * 0.24, s * 0.47)))
        kit.scatola(bm, *sorted((s * 0.745, s * 0.762)), -0.80, 0.98, 0.27, 0.90)
        kit.prisma(bm, [(1.09, 1.01), (1.16, 1.00), (1.18, 1.11), (1.12, 1.12)], 0, *sorted((s * 0.24, s * 0.45)))
    kit.prisma(bm, [(0.58, 0.29), (0.99, 0.29), (0.99, 0.48), (0.56, 0.51)], 0, -0.50, 0.50)
    kit.prisma(bm, [(0.95, 0.46), (1.08, 0.46), (1.18, 0.99), (1.07, 1.01)], 0, -0.52, 0.52)
    kit.prisma(bm, [(-0.92, 0.60), (-0.58, 0.60), (-0.54, 0.84), (-0.64, 0.945), (-0.92, 0.965)], 0, -0.70, 0.70)
    kit.prisma(bm, [(-0.66, 0.93), (-0.54, 0.91), (-0.58, 1.005), (-0.72, 1.000)], 0, 0.16, 0.56)                      # palpebra
    kit.scatola(bm, -0.58, 0.58, 1.18, 1.62, 0.975, 0.995)                                    # cappelliera
    kit.scatola(bm, -0.09, 0.09, -0.62, 0.52, 0.26, 0.38, smusso=0.02)
    kit.prisma(bm, [(-0.62, 0.36), (-0.44, 0.36), (-0.56, 0.78), (-0.62, 0.78)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.745, 0.745, -0.84, 0.96, 0.262, 0.274)
    kit.scatola(bm, -0.73, 0.73, -0.86, -0.84, 0.262, 0.70)
    kit.scatola(bm, -0.50, 0.50, 0.96, 1.10, 0.262, 0.48)
    kit.tubo(bm, (0.0, -0.40, 0.36), (0.0, -0.33, 0.62), 0.012, seg=6)
    ce = Vector((0.36, -0.40, 0.90))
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
    kit.scatola(bm, -0.11, 0.11, -0.40, -0.375, 1.235, 1.295, smusso=0.01)
    kit.tubo(bm, (0.0, -0.385, 1.29), (0.0, -0.36, 1.345), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("alfaremo_giulietto")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.80)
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
    print("[giulietto] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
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
        scudetto(ap)
        reti(ap)
        maniglie(ap)
        spoiler(ap, luci)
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
        kit.prisma(luci["Numberplate_Rear"], [(2.052, 0.488), (2.060, 0.488), (2.060, 0.598), (2.052, 0.598)], 0, -0.26, 0.26)
        kit.unisci(luci["Numberplate_Front"], kit.loft([[(x, y + d, z) for d, z in ((0.0, 0.525), (0.008, 0.525), (0.028, 0.635), (0.020, 0.635))]
                                                        for x, y in ((0.170, -2.262), (0.530, -2.205))]))    # di lato allo scudetto, un po' girata col muso
        r = D["ruote"]
        kit.sottoscocca(off, -1.90, 1.80, lambda y: 0.62, lambda y: F.RIGHE[0](F.S(0.80, y)) - 0.006,
                        [(r[k]["y"], r[k]["z"], r["carreggiata"][0]) for k in ("ant", "post")], motore="davanti", trazione="davanti", scarico=1, luce=0.15)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
