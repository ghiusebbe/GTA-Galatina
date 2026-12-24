"""Ricetta: Chia Riu, utilitaria coreana a cinque porte del 2011 (veicolo 428 del gioco), fatta da zero dalle foto.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- foto: Wikimedia Commons, 'Kia Rio 1.4 CVVT Edition 7 (UB)', serie del 25 ottobre 2011 a Düsseldorf: davanti, tre quarti davanti,
  fianco, tre quarti dietro, dietro (autore M 93, CC BY-SA 3.0 de). Un disegno a quattro viste abbastanza grande non c'è:
  calcolata la posizione delle cinque riprese su 40 punti comuni, ogni linea vista in due foto dà la sua posizione nello spazio.
- scheda tecnica (auto-data.net e parkers.co.uk): 4,045 x 1,720 x 1,455 m, passo 2,570, carreggiate 1,521/1,525, gomme 195/55 R16,
  motore davanti, trazione davanti, 1.2 da 85 CV, 168 km/h, 1029 kg.
Muso verso -Y, sinistra = +X, terra a z = 0.

La superficie sta in chia_riu_forma.py. Fili e pezzi appoggiati usano gli attrezzi di alfaremo_165.py.
Stimati: interni, sotto, disegno dei cerchi (dalla raccolta comune), rete di griglia e prese d'aria.

Uso: blender -b --python Modelli/officina/chia_riu.py -- <cartella>          prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/chia_riu.py -- <cartella> blocco   solo la forma
     blender -b --python Modelli/officina/chia_riu.py                         zip per il gioco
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
import chia_riu_forma as F                   # noqa: E402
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
        if zona == "sotto" and i == 0 and (y < -1.50 or y > 1.50):
            m = PLASTICA                     # labbro sotto i paraurti
        elif zona == "sopra" and i < 3 and -1.10 < y < 1.25:
            m = PORTE
        elif zona == "sopra" and i >= 5 and -1.24 < y < -0.24:
            m = CRISTALLO
        elif (zona == "sopra" and i >= 5 and y > 1.25) or (zona == "coda" and j > 0):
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
        print("[riu] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    for f in bm.faces:
        for y, z, r, fondo in ARCHI:
            if math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
                f.material_index = NERO


def pieghe(bm):
    """Marca vive le pieghe della lamiera: quella in basso sulle porte e lo scalino del paraurti dietro."""
    gradino = F.SOPRA[3]

    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if -0.46 < y < 0.70 and x > 0.80 and abs(z - F.z_piega(F.S(x, y))) < 0.002:
            return "porte"
        return "coda" if y > 1.70 and 0.60 < z < 0.70 and abs(z - gradino(F.S(x, y))) < 0.002 else None
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and (e.verts[0].co - e.verts[1].co).length > 0.008:
            e.smooth = False


def finestre(off, bm):
    """Fascia nera dei finestrini, bordi scuri di parabrezza e lunotto, poi i vetri."""
    fr, di = D["fronte"], D["dietro"]
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(P["scuro"]), "fianco", s, lambda f: f.material_index == PORTE and c(f).x * s > 0.4, convesso=True):    # sotto il bordo è quello della maglia
            f.material_index = NERO
    fine = [(x, y + 0.004) for x, y, _ in L["cofano_fine"]]
    bordo = [(x, y) for x, y, _ in L["parabrezza"]]
    for f in kit.taglia_vista(bm, doppio(fine + bordo), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    # il bordo alto è incurvato in avanti: lo spicchio di tetto che l'inviluppo ha preso in più torna in tinta
    for f in kit.taglia_vista(bm, doppio(bordo[8:]), "sopra", 1, lambda f: f.material_index == NERO and c(f).z > 1.30 and -0.40 < c(f).y < -0.24, convesso=True, soglia=0.08):
        f.material_index = 0
    for f in kit.taglia_vista(bm, doppio(di["lunotto_nero"][1:-1] + [[0, 1.400], [0, 1.059]]), "dietro", 1, lambda f: f.material_index == LUNOTTO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(fr["parabrezza_vetro"]), "fronte", 1, lambda f: nero(f) and -1.25 < c(f).y < -0.2 and c(f).z > 0.97 and f.normal.y < -0.1),
             ("Glass_Rear", doppio(di["lunotto_vetro"]), "dietro", 1, lambda f: nero(f) and c(f).y > 1.25 and c(f).z > 1.03 and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.86 and -1.12 < c(f).y < 1.30 and f.normal.x * s > 0.25
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore_ant")]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for nome in ("Windshield", "Glass_Rear"):    # vetri curvi: lisci, se no il riflesso viene a strisce
        kit.liscia(bpy.data.objects[nome], 40)


def tagli(bm):
    """Muso: griglia stretta in mezzo, bocca grande e prese ai lati. Coda: la parte bassa di plastica nera, col vano della targa."""
    fr, di = D["fronte"], D["dietro"]
    davanti = lambda f: c(f).y < -1.72 and c(f).z < 0.80 and f.normal.y < -0.2
    dietro = lambda f: c(f).y > 1.68 and c(f).z < 0.60 and f.normal.y > 0.1
    g = fr["griglia"]                        # non è convessa: tre tagli, poi un incavo solo
    su, giu = [p for p in g if p[1] > 0.70], [p for p in g if p[1] < 0.70][::-1]
    pezzi = []
    for a, b in ((0.0, 0.082), (0.082, 0.141), (0.141, 0.435)):
        zt, zb = (F.tab(v) for v in (su, giu))
        q = [(x, float(np.interp(x, *t))) for t in (zt, zb) for x in (a, b)] + [p for p in su + giu if a <= p[0] <= b]
        pezzi += [doppio(q)] if a == 0 else [inviluppo([(s * x, z) for x, z in q]) for s in (1, -1)]
    for q in pezzi:
        kit.taglia_vista(bm, q, "fronte", 1, davanti, convesso=True)
    bm.normal_update()
    f_griglia = [f for f in bm.faces if davanti(f) and any(kit._dentro((c(f).x, c(f).z), q) for q in pezzi)]
    r = bmesh.ops.inset_region(bm, faces=f_griglia, thickness=0.005, depth=-0.022, use_even_offset=True)
    for f in set(f_griglia) | set(r["faces"]):
        f.material_index = NERO
    kit.incavo_vista(bm, doppio(fr["bocca"]), "fronte", fondo=0.045, bordo=0.008, scelta=davanti, convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr["nebbia"]]), "fronte", fondo=0.035, bordo=0.010, scelta=lambda f: davanti(f) and c(f).x * s > 0.3, convesso=True)
    for s in (1, -1):                        # conchiglie delle maniglie, in tinta
        for m in P["maniglie"]:
            (y0, y1), (z0, z1) = m["y"], m["z"]
            ym, zm = y0 + (y1 - y0) * 0.44, z0 + (z1 - z0) * 0.44 - 0.002
            kit.incavo_vista(bm, [(ym + 0.064 * math.cos(a), zm + 0.051 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], "fianco", s, fondo=0.014, bordo=0.020,
                             materiale=None, scelta=lambda f: f.material_index == 0 and c(f).x * s > 0.6 and abs(c(f).y - ym) < 0.4 and abs(c(f).z - zm) < 0.3, convesso=True)
    v = [(x, z) for x, _, z in L["valance"]]
    for q in (v[:8] + [(0, 0.498), (0, 0.20), (0.76, 0.20)], [(0, 0.498)] + v[7:]):
        for f in kit.taglia_vista(bm, doppio(q), "dietro", 1, dietro, convesso=True):
            f.material_index = PLASTICA
    bm.normal_update()


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, lungo il tetto."""
    return L["porta_ant"] + L["porta_giu"][1:4] + [(x, y + 0.006, z) for x, y, z in L["montante_b"][::-1]] + [p for p in reversed(L["gronda"]) if p[1] < 0.28 and p[1] > -0.66] + \
        [(0.692, -0.672, 1.120), (0.735, -0.680, 1.000), (0.758, -0.690, 0.915)]


def fili(ap):
    """Fessure e guarnizioni: fili neri, non solchi."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), passo=0.08)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.0095), 0.007, 0.0050, True, 0.034)
        ap.filo(rada(lato([(0.815, 0.272, 0.292)] + L["porta_giu"][5:] + L["porta_post"][-2::-1], s)), passo=0.08)
        ap.filo(rada(lato(L["portellone"], s)), 0.008, passo=0.08)
        ap.filo(rada(lato(L["portellone_giu"], s)), 0.007, passo=0.08)
        ap.filo(rada(lato(L["paraurti_ant"], s)), 0.006, passo=0.08)
        ap.filo(rada(lato(L["paraurti_post"], s)), 0.006, passo=0.08)
        ap.filo(lato([(0.640, -0.985, 1.028), (0.690, -0.955, 1.000), (0.727, -0.950, 0.978)], s), 0.004, 0.002)      # giunta fra montante e parafango
        ap._posa(ap.nero, rada(lato(L["costola"], s)), 0.014, 0.0030, False, 0.12)                                  # canalina del tetto
        for tratto in ([(0.760, -0.985, 0.8735)] + [p for p in L["cintura"] if -1 < p[1] < 0.24] + [(0.750, 0.245, 1.000)], [(0.749, 0.272, 1.002)] + [p for p in L["cintura"] if p[1] > 0.3]):
            ap.fascia(lato(tratto, s), 0.013, 0.006, passo=0.08)                                                      # raschiavetro nero sotto i finestrini
        for y, z, r, _ in ARCHI:                                                                                      # fascia piatta attorno ai passaruota, in tinta
            for d, largo, su in ((0.026, 0.050, 0.0045), (0.006, 0.012, 0.0060)):
                giro = [(y + (r + d) * math.cos(t), z + (r + d) * math.sin(t)) for t in np.linspace(0.06, math.pi - 0.06, 33)]
                ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], largo, su, False, 0.10)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.007, passo=0.08)
    ap.filo(rada(tutta(L["portellone_giu"][4:][::-1])), 0.007, passo=0.08)
    y, z, ry, rz = P["tappo"]                                                                 # sportellino del serbatoio, a sinistra
    ap.filo([(F.x_fianco(y + ry * math.cos(a), z + rz * math.sin(a)), y + ry * math.cos(a), z + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]],
            0.005, 0.002, True)


def _sulla(ap, verso):
    """Punto sulla lamiera visto da davanti (-1) o da dietro (1): (x, z, quanto in fuori)."""
    al = BVHTree.FromBMesh(ap.src)

    def su(x, z, h=0.0):
        p, n, _, _ = al.ray_cast(Vector((float(x), 4 * verso, float(z))), Vector((0, -verso, 0)))
        return p + n * h if h else p
    su.colpo = lambda x, z: al.ray_cast(Vector((float(x), 4 * verso, float(z))), Vector((0, -verso, 0)))[:2]
    return su


def _tonda(ap, dest, colpo, r, rett, fuori, seg=20):
    """Parabola tonda vista attraverso il vetro del faro: un cerchio di traverso (mezzo fra la normale e il davanti) posato sulla superficie."""
    p, no = colpo
    d = (no + Vector((0, -0.6, 0))).normalized()
    u = d.cross(Vector((0, 0, 1))).normalized()
    w = u.cross(d)
    al = BVHTree.FromBMesh(ap.src)
    b = bmesh.new()
    uv = b.loops.layers.uv.verify()

    def v(k, t):
        q, n, _, _ = al.ray_cast(p + (u * math.cos(t) + w * math.sin(t)) * r * k + d * 0.2, -d)
        x = b.verts.new(q + n * fuori)
        return x, (rett[0] + (rett[2] - rett[0]) * (0.5 + 0.5 * k * math.cos(t)), rett[1] + (rett[3] - rett[1]) * (0.5 + 0.5 * k * math.sin(t)))
    ce = v(0, 0)
    giri = [[v(k, 2 * math.pi * i / seg) for i in range(seg)] for k in (0.5, 1.0)]
    for i in range(seg):
        j = (i + 1) % seg
        for q in ((ce, giri[0][i], giri[0][j]), (giri[0][i], giri[1][i], giri[1][j], giri[0][j])):
            f = b.faces.new([a for a, _ in q])
            f.normal_update()
            for l, (_, t) in zip(f.loops, q):
                l[uv].uv = t
            if f.normal.dot(d) < 0:
                f.normal_flip()
    kit.unisci(dest, b)


def fari(ap, luci):
    """Fari a goccia: due parabole tonde, triangolo della freccia verso la griglia, luce di posizione in basso. Frecce sul parafango."""
    su = _sulla(ap, -1)
    fr = D["fronte"]
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["faro_giu"], s), lato(L["faro_su"], s), 18, 6, 0.010, FUMO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(lato(L["faro_giu"] + L["faro_su"][-2:0:-1], s), 0.013, 0.004, True)
        for x, z, r in fr["parabole"]:
            _tonda(ap, luci["Headlights"], su.colpo(s * x, z), r * 1.22, CHIARO, 0.0125)
            _tonda(ap, luci["Headlights"], su.colpo(s * x, z), r, kit.rett_luce("faro_tondo"), 0.0150)
        q = [su(s * x, z) for x, z in fr["indicatore"]]
        n, _ = kit.nastro_3d(ap.src, [q[0], q[2]], [q[0].lerp(q[1], 0.5), q[1]], 3, 1, 0.014, kit.rett_luce("freccia_ambra"))
        kit.unisci(luci["Headlights"], n)
        a, b, g, h = [su(s * x, z) for x, z in fr["barra"]]
        n, _ = kit.nastro_3d(ap.src, [b, g, h], [a, a.lerp(h, 0.45), h.lerp(g, 0.05) + Vector((0, 0, 0.010))], 8, 1, 0.013, CHIARO)
        kit.unisci(luci["Headlights"], n)
        y, z = P["ripetitore"]                                                                 # ripetitore sul parafango
        q = lambda dz: [(s * F.x_fianco(y + d, z + dz), y + d, z + dz) for d in (-0.036, 0.0, 0.036)]
        n, _ = kit.nastro_3d(ap.src, q(-0.011), q(0.011), 3, 1, 0.006, CHIARO)
        kit.unisci(luci["Headlights"], n)
        ap.filo([(s * F.x_fianco(y + u, z + w), y + u, z + w) for u, w in ((-0.040, -0.013), (0.040, -0.013), (0.040, 0.013), (-0.040, 0.013))], 0.005, 0.004, True)


def fanali(ap, luci):
    """Fanali rossi dal portellone alla fiancata con la fascia chiara, tagliati dal portellone; catarifrangenti nella plastica bassa."""
    su = _sulla(ap, 1)
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["fanale_giu"], s), lato(L["fanale_su"], s), 20, 5, 0.010, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.filo(lato(L["fanale_giu"] + L["fanale_su"][-2:0:-1], s), 0.009, 0.0035, True)
        for giu, sopra in (([(0.698, 1.570, 0.985), (0.625, 1.655, 0.990), (0.566, 1.718, 0.993)], [(0.672, 1.585, 1.018), (0.620, 1.640, 1.039), (0.564, 1.694, 1.044)]),
                           ([(0.530, 1.750, 0.994), (0.475, 1.780, 0.995), (0.417, 1.806, 0.997)], [(0.522, 1.724, 1.037), (0.470, 1.756, 1.034), (0.412, 1.800, 1.012)])):
            n, _ = kit.nastro_3d(ap.src, lato(giu, s), lato(sopra, s), 4, 1, 0.013, CHIARO)
            kit.unisci(luci["Taillights"], n)
        ap.filo(lato([(0.560, 1.683, 1.074), (0.547, 1.713, 1.035), (0.548, 1.749, 0.976), (0.552, 1.799, 0.884)], s), 0.006, 0.0135)   # taglio del portellone sul fanale
        q = D["dietro"]["riflettore"]
        n, _ = kit.nastro_3d(ap.src, [su(s * x, z) for x, z in (q[4], q[5], q[6], q[0])], [su(s * x, z) for x, z in (q[3], q[2], (0.56, 0.387), q[1])], 6, 1, 0.006, ROSSO)
        kit.unisci(luci["Taillights"], n)


def reti(ap):
    """Rete a nido d'ape semplificata: listelli orizzontali e montanti sottili dentro griglia, bocca e prese ai lati."""
    su = _sulla(ap, -1)
    fr = D["fronte"]

    def larghezza(q, z):
        t = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[1] - z) * (b[1] - z) < 0)
        return t[0], t[-1]

    def listello(x0, x1, z, dietro, alto, n=5):
        kit.unisci(ap.plastica, kit.loft([[(x, su(x, z).y + dietro, z - alto), (x, su(x, z).y + dietro, z + alto), (x, su(x, z).y + dietro + 0.010, z + alto),
                                           (x, su(x, z).y + dietro + 0.010, z - alto)] for x in np.linspace(x0, x1, n)]))

    def montante(x, z0, z1, dietro):
        kit.unisci(ap.plastica, kit.loft([[(x - 0.002, su(x, z).y + dietro, z), (x + 0.002, su(x, z).y + dietro, z), (x + 0.002, su(x, z).y + dietro + 0.008, z),
                                           (x - 0.002, su(x, z).y + dietro + 0.008, z)] for z in (z0, z1)]))
    for s in (1, -1):                                                                          # griglia: due listelli e i montanti, stretti in mezzo
        for z in (0.674, 0.692, 0.710):
            listello(0.0, s * (0.395 + (z - 0.674) * 0.6), z, 0.010, 0.0022)
        listello(s * 0.150, s * 0.418, 0.727, 0.010, 0.0022, 4)
        for x in np.arange(0.03, 0.40, 0.045):
            montante(s * x, 0.660 if x < 0.1 else 0.650, 0.722 if x < 0.1 else 0.738, 0.012)
    b = doppio(fr["bocca"])
    for z in (0.288, 0.308, 0.328, 0.348, 0.368, 0.388):                                       # bocca: la rete sotto la targa
        x0, x1 = larghezza(b, z)
        listello(x0 + 0.012, x1 - 0.012, z, 0.022, 0.0025, 7)
    kit.unisci(ap.plastica, kit.loft([[(x, su(x, 0.45).y + 0.012 + d, z) for d, z in ((0.0, 0.404), (0.0, 0.512), (0.02, 0.512), (0.02, 0.404))] for x in np.linspace(-0.41, 0.41, 7)]))    # fascia piena dietro la targa
    for s in (1, -1):
        q = inviluppo([(s * x, z) for x, z in fr["nebbia"]])
        for z in (0.330, 0.355, 0.380, 0.405, 0.430, 0.455):
            x0, x1 = sorted(larghezza(q, z), key=abs)
            listello(x0 + s * 0.012, x0 + (x1 - x0) * 0.72, z, 0.018, 0.0025, 4)


def maniglie(ap):
    """Maniglie in tinta su tutte e quattro le porte (la conchiglia sotto è scavata in `tagli`)."""
    for s in (1, -1):
        for m in P["maniglie"]:
            (y0, y1), (z0, z1) = m["y"], m["z"]
            q = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0)
            anelli = []
            for t in np.linspace(0, 1, 9):
                y = y0 + (y1 - y0) * t
                r = max(0.50, math.sin(math.pi * min(max(t, 0.03), 0.97)) ** 0.30)
                fuori = 0.012 + 0.018 * math.sin(math.pi * t) ** 0.6
                anelli.append([(s * (F.x_fianco(y, q(y)) + dx), y, q(y) + dz * r)
                               for dx, dz in ((fuori - 0.018, -0.016), (fuori, -0.017), (fuori + 0.009, -0.005), (fuori + 0.008, 0.008), (fuori - 0.002, 0.017), (fuori - 0.018, 0.015))])
            kit.unisci(ap.vernice, kit.loft(anelli))


def spoiler(ap, luci):
    """Lo spoiler in cima al portellone, in tinta, con la terza luce stop nel bordo."""
    al = BVHTree.FromBMesh(ap.src)
    xs = (0.0, 0.10, 0.20, 0.30, 0.38, 0.44, 0.49, 0.525, 0.548)
    ry = kit.tab([(0.0, 1.215), (0.20, 1.225), (0.35, 1.248), (0.43, 1.278), (0.50, 1.288), (0.533, 1.306), (0.548, 1.340)])
    fy = kit.tab([(0.0, 1.444), (0.20, 1.443), (0.30, 1.438), (0.38, 1.428), (0.44, 1.416), (0.49, 1.402), (0.525, 1.388), (0.548, 1.374)])
    fz = kit.tab([(0.0, 1.361), (0.20, 1.357), (0.30, 1.350), (0.38, 1.339), (0.44, 1.325), (0.49, 1.305), (0.525, 1.281), (0.548, 1.262)])
    fh = kit.tab([(0.0, 0.044), (0.17, 0.044), (0.30, 0.040), (0.44, 0.030), (0.525, 0.014), (0.548, 0.006)])
    quota = lambda x, y: al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))[0].z
    I = lambda t, a: float(np.interp(a, *t))
    anelli = []
    for x in [-a for a in xs[:0:-1]] + list(xs):
        a = abs(x)
        y0, y1, z1, h = I(ry, a), I(fy, a), I(fz, a), I(fh, a)
        z0 = quota(x, y0)
        ym = (y0 + y1) / 2
        anelli.append([(x, y0, z0 - 0.006), (x, y0 + 0.002, z0 + 0.0015), (x, ym, max((z0 + z1) / 2 + 0.006, quota(x, ym) + 0.002)), (x, y1 - 0.010, z1 + 0.001), (x, y1, z1 - 0.007),
                       (x, y1 - 0.003, z1 - h), (x, y1 - 0.045 * (1 - a / 0.65), z1 - h - 0.006), (x, y0 + (y1 - y0) * 0.45, quota(x, y0 + (y1 - y0) * 0.45) - 0.010)])
    kit.unisci(ap.vernice, kit.loft(anelli))
    st = bmesh.new()
    p = [[st.verts.new((x, I(fy, abs(x)) - 0.0005 + d, I(fz, abs(x)) - q)) for q, d in ((0.041, 0.000), (0.011, 0.004))] for x in np.linspace(-0.174, 0.174, 7)]
    for u, w in zip(p, p[1:]):
        f = st.faces.new((u[0], u[1], w[1], w[0]))
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    kit.uv_piano(st, st.faces, (-1, 0, 0), (0, 0, 1), ROSSO)
    kit.unisci(luci["Taillights"], st)


def accessori(ap):
    """Specchietti (guscio in tinta, sotto e braccio neri) attaccati alla porta, tergicristalli davanti e dietro, antenna, vano del portellone."""
    specchi = bmesh.new()
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        cx, cz = 0.855, 1.022
        # faccia vista da davanti, divisa in due dalla riga fra la tinta e il nero
        sopra = [(0.762, 0.984), (0.758, 1.010), (0.764, 1.042), (0.784, 1.063), (0.822, 1.070), (0.872, 1.062), (0.912, 1.042), (0.938, 1.012), (0.944, 0.984)]
        sotto = [(0.944, 0.984), (0.936, 0.966), (0.905, 0.952), (0.850, 0.944), (0.800, 0.950), (0.772, 0.966), (0.762, 0.984)]
        fette = [(-0.612, 0.96), (-0.622, 1.0), (-0.670, 0.98), (-0.715, 0.90), (-0.750, 0.72), (-0.772, 0.42)]
        for dove, giro in ((ap.vernice, sopra), (ap.nero, sotto)):
            kit.unisci(dove, kit.loft([[(s * (cx + (x - cx) * k), y, 0.984 + (z - 0.984) * k) for x, z in giro] for y, k in fette]))
        tutto = sopra + sotto[1:-1]
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.88), -0.6105, cz + (z - cz) * 0.86)) for x, z in tutto])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        x_ = lambda y, z: al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x
        piede = [(-0.778, 0.905), (-0.682, 0.905), (-0.676, 0.862), (-0.690, 0.826), (-0.722, 0.808), (-0.754, 0.816), (-0.776, 0.850)]
        collo = [(-0.768, 0.965), (-0.690, 0.965), (-0.672, 0.950), (-0.674, 0.935), (-0.700, 0.928), (-0.740, 0.930), (-0.766, 0.944)]
        kit.unisci(ap.nero, kit.loft([[(s * (x_(y, z) - 0.006), y, z) for y, z in piede], [(s * (x_(y, z) + 0.012), y, z) for y, z in piede],
                                      [(s * (0.822 + 0.6 * (z - 0.94)), y, z) for y, z in collo], [(s * 0.850, y * 0.97, z + 0.008) for y, z in collo]]))

    su, di = _sulla(ap, -1), _sulla(ap, 1)
    for perno, lama in (((0.50, 1.003), [(0.40, 1.012), (0.24, 1.020), (0.05, 1.020), (-0.12, 1.012)]), ((-0.05, 0.998), [(-0.12, 1.008), (-0.28, 1.017), (-0.44, 1.018), (-0.56, 1.012)])):
        q = [su(x, z, 0.012) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.014), q[1] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
    q = [di(-x, z, 0.014) for x, z in ((0.10, 1.094), (0.22, 1.100), (0.34, 1.103))]                                     # tergilunotto, dal centro verso destra
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.010, seg=4)
    kit.tubo(ap.nero, di(0.0, 1.082, 0.014), di(-0.16, 1.098, 0.024), 0.016, seg=5, r2=0.010)
    kit.disco(ap.nero, di(0.0, 1.080, 0.016), (0, 0.65, 0.75), 0.028, seg=10, spessore=0.03)
    b = al.ray_cast(Vector((0, 1.11, 4)), Vector((0, 0, -1)))[0]                                                          # antenna corta in fondo al tetto
    kit.tubo(ap.nero, b, b + Vector((0, 0.012, 0.026)), 0.017, seg=8, r2=0.010)
    kit.tubo(ap.nero, b + Vector((0, 0.010, 0.024)), b + Vector((0, 0.075, 0.150)), 0.005, seg=5, r2=0.0035)
    m = [(x, z) for x, z in D["dietro"]["maniglia"]]                                                                      # placca col vano per aprire il portellone
    giro = [(x, z) for x, z in m if x > 0] + [(-x, z) for x, z in reversed(m) if x > 0]
    ap.filo([di(x, z) for x, z in giro], 0.005, 0.002, True)
    x, z1, z0 = D["dietro"]["maniglia_vano"]
    n, _ = kit.nastro_3d(ap.src, [di(-x * 0.8, z0), di(x * 0.8, z0)], [di(-x, z1), di(x, z1)], 4, 1, 0.003)
    kit.unisci(ap.nero, n)
    return specchi


def interni(off):
    """Sedili coi poggiatesta, divano, plancia con la palpebra, volante a sinistra, leva, cappelliera, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.59))
        kit.prisma(bm, [(-0.33, 0.30), (0.13, 0.30), (0.17, 0.50), (-0.33, 0.54)], 0, *xs)
        kit.prisma(bm, [(0.09, 0.48), (0.24, 0.48), (0.39, 1.04), (0.27, 1.06)], 0, *xs)
        kit.prisma(bm, [(0.31, 1.08), (0.40, 1.07), (0.43, 1.21), (0.35, 1.22)], 0, *sorted((s * 0.23, s * 0.46)))
        kit.scatola(bm, *sorted((s * 0.715, s * 0.732)), -0.80, 0.98, 0.29, 0.88)
        kit.prisma(bm, [(1.04, 1.03), (1.11, 1.02), (1.13, 1.12), (1.07, 1.13)], 0, *sorted((s * 0.23, s * 0.44)))
    kit.prisma(bm, [(0.55, 0.30), (0.95, 0.30), (0.95, 0.49), (0.53, 0.52)], 0, -0.50, 0.50)
    kit.prisma(bm, [(0.91, 0.47), (1.03, 0.47), (1.13, 1.00), (1.02, 1.02)], 0, -0.52, 0.52)
    kit.prisma(bm, [(-1.00, 0.60), (-0.62, 0.60), (-0.58, 0.84), (-0.68, 0.930), (-1.00, 0.940)], 0, -0.68, 0.68)
    kit.prisma(bm, [(-0.70, 0.92), (-0.58, 0.90), (-0.62, 0.995), (-0.76, 0.990)], 0, 0.16, 0.56)                      # palpebra
    kit.scatola(bm, -0.56, 0.56, 1.13, 1.52, 0.985, 1.005)                                    # cappelliera
    kit.scatola(bm, -0.09, 0.09, -0.66, 0.48, 0.27, 0.39, smusso=0.02)
    kit.prisma(bm, [(-0.66, 0.37), (-0.48, 0.37), (-0.60, 0.78), (-0.66, 0.78)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.715, 0.715, -0.84, 0.92, 0.268, 0.280)
    kit.scatola(bm, -0.70, 0.70, -0.86, -0.84, 0.268, 0.70)
    kit.scatola(bm, -0.50, 0.50, 0.92, 1.06, 0.268, 0.49)
    kit.tubo(bm, (0.0, -0.44, 0.37), (0.0, -0.37, 0.63), 0.012, seg=6)
    ce = Vector((0.35, -0.44, 0.90))
    n = Vector((0.0, 0.90, 0.43)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.185 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.185, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.06, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.24, 0.03, seg=6)
    kit.scatola(bm, -0.11, 0.11, -0.43, -0.405, 1.225, 1.285, smusso=0.01)
    kit.tubo(bm, (0.0, -0.415, 1.28), (0.0, -0.395, 1.325), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def pulisci(bm):
    """I tagli che passano a un soffio da uno spigolo lasciano triangoli senza area e facce doppie: via."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0006)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0003)
    bm.verts.index_update()
    viste, doppie = set(), []
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        if k in viste or f.calc_area() < 1e-8:
            doppie.append(f)
        viste.add(k)
    bmesh.ops.delete(bm, geom=doppie, context="FACES")
    bm.normal_update()
    return len(doppie)


def lucida(o, intera, salta=None):
    """L'ombreggiatura della vernice presa dalla lamiera `intera`, com'era prima dei tagli: attorno a griglia, prese d'aria e
    fessure i triangoli rimasti fanno ondeggiare le normali di qualche grado, e sul lucido si vede un riflesso quadrato.
    Dove le due non vanno d'accordo (pieghe, bordi, incavi: oltre 8-16 gradi) resta quella del pezzo. `salta(punto)`: vero sulle pieghe basse da lasciare stare."""
    intera.normal_update()
    intera.faces.ensure_lookup_table()
    albero, me = BVHTree.FromBMesh(intera), o.data
    nn = [Vector(n.vector) for n in me.corner_normals]
    for p in me.polygons:
        if p.material_index:
            continue
        for i in p.loop_indices:
            q = me.vertices[me.loops[i].vertex_index].co
            if salta and salta(q):
                continue
            su, _, k, dist = albero.find_nearest(q)
            if su is None or dist > 0.004:
                continue
            vv = intera.faces[k].verts
            pesi = [1 / max((v.co - su).length, 1e-5) ** 2 for v in vv]
            n = sum((v.normal * w for v, w in zip(vv, pesi)), Vector()).normalized()
            t = min(1.0, max(0.0, (16 - math.degrees(n.angle(nn[i], 3.0))) / 8))
            nn[i] = (nn[i] * (1 - t) + n * t).normalized()
    me.normals_split_custom_set(nn)


def cerchi_argento(off):
    """La lega dei cerchi è grigio scuro: la sposto sulla scala di grigi della stessa texture, nel tratto color argento."""
    for o in [o for o in off.pezzi if o.name.startswith("Wheel_")]:
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            q = [uv[i].uv for i in p.loop_indices]
            if all(t.x < 0.116 and 0.70 < t.y < 0.795 for t in q):
                for t in q:
                    t.x, t.y = 0.86 + t.x, 0.725 - (t.y - 0.71) * 3.6


def main():
    off = kit.Officina("chia_riu")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    intera = bm.copy()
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
    pulisci(bm)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    pulisci(bm)
    passaruota_neri(bm)
    print("[riu] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    pieghe(bm)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    corpo = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto"))
    kit.liscia(corpo, 32, pesata=True, vivi=True)
    lucida(corpo, intera)
    ruote(off)
    cerchi_argento(off)
    if not BLOCCO:
        fili(ap)
        fari(ap, luci)
        fanali(ap, luci)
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
        kit.liscia(off.oggetto("Body_Details", ap.vernice, off.m("corpo")), 40)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(1.918, 0.374), (1.926, 0.374), (1.924, 0.478), (1.916, 0.478)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-2.102, 0.413), (-2.094, 0.413), (-2.092, 0.523), (-2.100, 0.523)], 0, -0.26, 0.26)
        r = D["ruote"]
        kit.sottoscocca(off, -1.75, 1.66, lambda y: 0.60, lambda y: F.SOTTO[0](F.S(0.80, y)) - 0.006,
                        [(r[k]["y"], r[k]["z"], r["carreggiata"][0]) for k in ("ant", "post")], motore="davanti", trazione="davanti", scarico=1, luce=0.19)
        for nome, bl in luci.items():
            bl.normal_update()
            o = off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
            if not nome.startswith("Number"):
                kit.liscia(o, 35)            # se no ogni quadratino del faro prende il sole per conto suo
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
