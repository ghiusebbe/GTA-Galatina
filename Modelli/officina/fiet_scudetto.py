"""Ricetta: Fiet Scudetto, il furgone medio della seconda serie (2007), lamiera chiusa, passo corto (veicolo 482 del gioco), fatto da
zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 8711 "Fiat Scudo Panelled Van 2007", Creative Commons, 2892x762 px, fronte, fianco e dietro
  quotati (296 px/m). Manca la vista da sopra: la pianta del muso viene dagli stessi punti visti di fronte e di fianco (fari,
  paraurti) e dalle foto. Calibrazione in fiet_scudetto_tavola.json, linee e misure in fiet_scudetto_disegno.json.
- quote sul disegno: passo 3,000, sbalzi 0,975 e 0,830, lunghezza 4,805, larghezza 1,895, carreggiata 1,574; gomme 215/60 R16 e altezza
  1,98 da topgear.com e parkers.co.uk.
- sei foto di autoexpress.co.uk (passo lungo, stessa cabina e stessa coda), guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_scudetto_forma.py. Qui i tagli (passaruota, vetri, griglie, pannelli stampati) e i pezzi appoggiati alla
lamiera. Paraurti di plastica nera, come la versione da lavoro; porta scorrevole a destra. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_scudetto.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/fiet_scudetto.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import fiet_scudetto_forma as F              # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, P, FR, DI = F.D, F.D["fianco"], F.D["fronte"], F.D["dietro"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, guarnizioni), plastica grigio scura
CERCHIO = "Wheel_OEM6HoleB"                  # disco d'acciaio coi fori
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.46) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
specchia = lambda q, s: [(s * x, z) for x, z in q]                          # poligono visto di fronte o da dietro
doppio = lambda q: inviluppo([tuple(p) for p in q] + [(-x, z) for x, z in q])
fianco = lambda pts: [(F.x_fianco(y, z), y, z) for y, z in pts]
tondo = lambda u, v, r, n=20: [(u + r * math.cos(a), v + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
ROSSO, ARANCIO, BIANCO = LUCE(1066, 262, 1134, 330), LUCE(1095, 890, 1180, 950), LUCE(1760, 148, 2010, 192)
CHIARO = LUCE(560, 1690, 960, 1770)          # vetro chiaro del faro


def lamiera():
    """La carrozzeria chiusa, prima dei tagli, con i materiali delle zone che seguono la maglia."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(float(q), 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(k)
        return vs[k]
    W, _ = F.griglia()
    for pts, (zona, j, i) in F.facce():
        m = 0
        if zona == "parete" and i < 5 and (j < F.N - 1 or (j >= F.N and pts[0][1] > 1.55)):
            m = PLASTICA                                                    # paraurti: davanti fino all'angolo, dietro fino al passaruota
        elif zona == "tetto" and F.VETRO_GIU <= j < F.VETRO_SU:
            m = NERO                                                        # contorno del parabrezza
        for s in (1, -1):
            q = [v((s * a if abs(a) > 1e-6 else 0.0, b, h)) for a, b, h in pts]
            q = [a for n, a in enumerate(q) if a is not q[n - 1]]
            if len(set(q)) > 2:
                bm.faces.new(q[::s]).material_index = m
    fondo = [col[0] for col in W]
    for a, b in zip(fondo, fondo[1:]):
        q = [v(a), v((-a[0] if a[0] else 0.0, a[1], a[2])), v((-b[0] if b[0] else 0.0, b[1], b[2])), v(b)]
        q = [w for n, w in enumerate(q) if w is not q[n - 1]]
        if len(q) > 2:
            bm.faces.new(q).material_index = NERO
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for s in (1, -1):                                                       # l'angolo del paraurti davanti, tagliato sul fianco
        for poli in ([(-2.6, 0.605), (-2.6, 0.781), (-2.100, 0.781), (-2.148, 0.605)], [(-2.6, 0.1), (-2.6, 0.605), (-2.148, 0.605), (-1.70, 0.622), (-1.70, 0.1)]):
            for f in kit.taglia_vista(bm, poli, "fianco", s, lambda f, s=s: f.material_index == 0 and c(f).x * s > 0, convesso=True):
                f.material_index = PLASTICA
    aperti = sum(len(e.link_faces) != 2 for e in bm.edges)
    if aperti:
        print("[scudetto] ATTENZIONE: spigoli aperti", aperti)
    bm.normal_update()
    return bm


def finestre(off, bm):
    """Il triangolo nero dello specchio, le cornici nere, poi parabrezza e vetri delle porte (dietro e' tutto lamiera)."""
    for s in (1, -1):
        for k in ("triangolo", "cornice"):
            for f in kit.taglia_vista(bm, inviluppo([tuple(p) for p in P[k]]), "fianco", s, lambda f, s=s: f.material_index == 0 and c(f).x * s > 0 and f.normal.x * s > 0.4, convesso=True):
                f.material_index = NERO
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(FR["vetro"]), "fronte", 1, lambda f: nero(f) and -1.7 < c(f).y < -0.5 and f.normal.z > 0.3)]
    for s in (1, -1):
        prove.append(("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo([tuple(p) for p in P["vetro"]]), "fianco", s,
                      lambda f, s=s: nero(f) and c(f).x * s > 0.6 and f.normal.x * s > 0.4))
    kit.apri_vetri(off, bm, prove, convesso=True)


TARGA_FONDO = 0.016


def tagli(bm):
    """Le due bocche del muso, gli incavi dei fendinebbia, i pannelli stampati del cassone e delle porte dietro, la fascia bassa della targa."""
    muso = lambda f: c(f).y < -1.9 and f.normal.y < -0.2
    kit.incavo_vista(bm, doppio(FR["griglia"]), "fronte", fondo=0.035, bordo=0.004, scelta=lambda f: muso(f) and f.material_index == 0, convesso=True)
    kit.incavo_vista(bm, doppio(FR["bocca"]), "fronte", fondo=0.045, bordo=0.004, scelta=lambda f: muso(f) and f.material_index == PLASTICA, convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo(specchia(FR["nebbia"], s)), "fronte", fondo=0.016, bordo=0.012, materiale=None, scelta=lambda f, s=s: muso(f) and c(f).x * s > 0.3 and c(f).z < 0.7,
                         convesso=True)
        for poli in P["pannello"]:
            kit.incavo_vista(bm, inviluppo([tuple(p) for p in poli]), "fianco", s, fondo=0.011, bordo=0.012, materiale=None,
                             scelta=lambda f, s=s: f.material_index == 0 and c(f).x * s > 0.6 and f.normal.x * s > 0.4, convesso=True)
        kit.incavo_vista(bm, inviluppo(specchia(DI["pannello"], s)), "dietro", fondo=0.011, bordo=0.012, materiale=None,
                         scelta=lambda f, s=s: f.material_index == 0 and c(f).y > 1.9 and f.normal.y > 0.4 and c(f).x * s > 0, convesso=True)
    kit.incavo_vista(bm, doppio([(0, 0.435), (0.70, 0.435), (0.728, 0.47), (0.742, 0.735), (0, 0.735)]), "dietro", fondo=TARGA_FONDO, bordo=0.010, materiale=None,
                     scelta=lambda f: f.material_index == 0 and c(f).y > 2.2 and f.normal.y > 0.5, convesso=True)
    bm.normal_update()


def dentro(pts, quanto):
    """Un giro chiuso [(x, y, z)] spinto in dentro di `quanto`, visto di fianco."""
    q = np.array(pts)[:, 1:]
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - q.mean(0)) * n).sum() > 0:
        n = -n
    return [(x, float(y), float(z)) for (x, _, _), (y, z) in zip(pts, q + n * quanto)]


def giro_porta():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giu' davanti, sotto, su dietro, bordo del tetto."""
    sotto = [tuple(p) for p in D["porta_ant"]] + [(y, 0.327) for y in (-0.80, -0.55, -0.30)] + [tuple(p) for p in D["porta_mezzo"]]
    cima = [(y, float(F.canale_z(y)) - 0.004) for y in (-0.10, -0.20, -0.35, -0.50, -0.61, -0.69, -0.80, -0.90, -0.98, -1.03)]
    return fianco(sotto + cima)


def rada(pts, tolto=0.0010):
    """La linea coi soli punti che servono: via quelli a meno di `tolto` dalla corda (Douglas-Peucker)."""
    q = np.array([tuple(p) for p in pts], float)
    if len(q) < 3:
        return [tuple(p) for p in q]
    d = q[-1] - q[0]
    d = d / max(np.linalg.norm(d), 1e-9)
    fuori = np.linalg.norm((q - q[0]) - np.outer((q - q[0]) @ d, d), axis=1)
    k = int(fuori.argmax())
    if fuori[k] < tolto:
        return [tuple(q[0]), tuple(q[-1])]
    return rada(q[:k + 1], tolto)[:-1] + rada(q[k:], tolto)


class Appoggio:
    """I pezzi sottili sopra la lamiera intera, divisi per materiale."""

    def __init__(self, liscia):
        self.src = liscia
        self.al = BVHTree.FromBMesh(liscia)
        self.nero, self.plastica, self.tinta = bmesh.new(), bmesh.new(), bmesh.new()

    def filo(self, pts, largo=0.007, su=0.0042, chiusa=False, passo=0.055):
        kit.unisci(self.nero, kit.linea_3d(self.src, pts, largo, su, chiusa, passo))

    def davanti(self, x, z):
        return tuple(self.al.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0])

    def dietro(self, x, z, h=0.0):
        p, n, _, _ = self.al.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))
        return tuple(p + n * h)

    def sopra(self, x, y, h=0.0):
        p, n, _, _ = self.al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return p + n * h


def fili(ap):
    """Fessure e cuciture: fili neri, non solchi."""
    for s in (1, -1):
        ap.filo(dentro(lato(giro_porta(), s), 0.007), 0.007, 0.0042, True, 0.026)     # corti: oltre 3 cm il convertitore li prende per schegge
        ap.filo(rada(lato(fianco(D["fiancata_post"]), s)), 0.007, passo=0.10)
        ap.filo(lato(fianco([(y, 0.327 + 0.012 * (y + 1.09)) for y in (0.02, 0.35, 0.7, 1.03)]), s), 0.007, passo=0.10)
        ap.filo(rada(lato([(F.canale_x(y), y, F.canale_z(y)) for y in np.linspace(0.0, 2.09, 14)], s)), 0.007, passo=0.12)     # gocciolatoio
        ap.filo(rada(lato([p for p in D["alto"] if p[1] < -1.30], s)), 0.008, passo=0.08)                                 # fianchi del cofano
        ap.filo(lato(fianco([(-2.136, 0.612), (-2.092, 0.765), (-2.045, 0.840), (-1.990, 0.870), (-1.935, 0.900)]), s), 0.007, passo=0.08)
        ap.filo(lato(fianco([(-1.290, 1.300), (-1.262, 1.265), (-1.235, 1.232)]), s), 0.006)
        ap.filo([ap.davanti(s * x, z) for x, z in ((0.546, 0.826), (0.536, 0.800), (0.528, 0.775))], 0.007)
        ap.filo([ap.davanti(s * x, z) for x, z in ((0.500, 0.755), (0.515, 0.705), (0.502, 0.610), (0.480, 0.490), (0.448, 0.395), (0.385, 0.352), (0.25, 0.345))], 0.007, passo=0.08)
        ap.filo(rada([ap.dietro(s * x, z) for x, z in DI["porta"][2:-2]]), 0.008, passo=0.10)
        kit.unisci(ap.tinta, arco(ap, s, -1.50, 0.545, 8, 143))
        kit.unisci(ap.tinta, arco(ap, s, 1.50, 0.540, 51, 134))
    ap.filo([ap.davanti(x, 1.036 - 0.070 * abs(x) ** 2) for x in np.linspace(-0.575, 0.575, 13)], 0.008, passo=0.10)                   # bocca del cofano
    ap.filo([ap.dietro(x, 1.862 - 0.045 * abs(x / 0.62) ** 3) for x in np.linspace(-0.62, 0.62, 9)], 0.008, passo=0.12)
    ap.filo([ap.dietro(0.0, z) for z in (0.742, 1.0, 1.3, 1.6, 1.86)], 0.008, passo=0.12)
    kit.unisci(ap.nero, kit.linea_3d(ap.src, [ap.dietro(0.0, z) for z in (0.43, 0.58, 0.735)], 0.008, 0.0042 - TARGA_FONDO, False, 0.12))
    y, z, a, b = P["tappo"]                                                  # sportellino del serbatoio, solo a sinistra
    ap.filo(fianco([(y + a * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), z + b * math.copysign(abs(math.sin(t)) ** 0.8, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]),
            0.006, 0.002, True)


def arco(ap, s, yc, r, da, a):
    """Il bordo bombato sopra il passaruota: un labbro basso in tinta, che nasce e muore a filo della lamiera."""
    out, anelli = bmesh.new(), []
    ts = np.linspace(math.radians(da), math.radians(a), 19)
    for n, t in enumerate(ts):
        k = min(1.0, 0.1 + min(n, 18 - n) / 3.0)
        q = []
        for dr, h in ((0.030, -0.003), (0.006, 0.0055), (-0.012, 0.0060), (-0.075, -0.003)):
            y, z = yc + (r + dr) * math.cos(t), 0.332 + (r + dr) * math.sin(t)
            q.append((s * (F.x_fianco(y, z) + h * k - 0.0004), y, z))
        anelli.append([out.verts.new(p) for p in q])
    for p, q in zip(anelli, anelli[1:]):
        for j in range(3):
            f = out.faces.new((p[j], q[j], q[j + 1], p[j + 1]))
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
    return out


def fasce(ap):
    """Le fasce di plastica sulle porte e, a destra, la guida della porta scorrevole."""
    poli = [tuple(p) for p in P["fascia"]]
    sotto, sopra = poli[:9], poli[8:] + [poli[0]]
    zg = lambda y: float(np.interp(y, *zip(*[p for p in sorted(sotto[1:7])])))
    zs = lambda y: float(np.interp(y, *zip(*sorted([(-1.029, 0.632), (0.0, 0.680), (1.036, 0.706)]))))
    pezzi = [[p for p in sotto if p[0] < -0.02] + [(-0.019, zg(-0.019)), (-0.019, zs(-0.019)), (-0.5, zs(-0.5)), (-1.0, zs(-1.0))],
             [(-0.006, zg(-0.006))] + [p for p in poli if p[0] > 0.02] + [(0.5, zs(0.5)), (-0.006, zs(-0.006))]]
    for s in (1, -1):
        for q in pezzi:
            d = kit.decalco(ap.src, q, "fianco", s, scostamento=0.016, anelli=2)
            kit.unisci(ap.plastica, d[0])
    y0, y1, z = P["guida"]
    d = kit.decalco(ap.src, [(y0, z - 0.020), (y1, z - 0.020), (y1, z + 0.020), (y0, z + 0.020)], "fianco", -1, scostamento=0.004, anelli=1)
    kit.unisci(ap.nero, d[0])


def fari(ap, luci):
    """Fari a goccia con le tre parabole, freccia sul parafango, fendinebbia nel paraurti."""
    fr = [tuple(p) for p in FR["faro"]]
    for s in (1, -1):
        kit.luce(luci["Headlights"], ap.src, specchia(fr, s), "fronte", CHIARO, scostamento=0.015, anelli=5)
        ap.filo([ap.davanti(s * x, z) for x, z in fr], 0.013, 0.016, True, 0.040)
        for x, z, r in ((0.712, 0.963, 0.072), (0.768, 1.040, 0.038), (0.602, 0.888, 0.032)):
            kit.luce(luci["Headlights"], ap.src, tondo(s * x, z, r, 18), "fronte", kit.rett_luce("faro_tondo"), scostamento=0.020, anelli=3)
        y, z, a, b = P["ripetitore"]
        ov = lambda k: [(s * F.x_fianco(y + a * t, z), y + a * t, z + 0.12 * a * t + k * b * math.sqrt(max(0.0, 1 - t * t))) for t in (-1, -0.92, -0.7, -0.35, 0, 0.35, 0.7, 0.92, 1)]
        n, _ = kit.nastro_3d(ap.src, ov(-1), ov(1), 8, 2, 0.008, ARANCIO)
        kit.unisci(luci["Headlights"], n)
        x, z, r = FR["faretto"]
        p, n, _, _ = ap.al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))
        n = Vector((n.x * 0.45, n.y, 0)).normalized()
        kit.disco(ap.nero, tuple(p + n * 0.000), tuple(n), r + 0.016, seg=18, spessore=0.03)
        kit.luce_tonda(luci["Headlights"], tuple(p + n * 0.004), tuple(n), r, kit.rett_luce("faro_tondo"), seg=18, spessore=0.02, bombatura=0.008)


def fanali(ap, luci):
    """Fanali alti sugli spigoli: rossi, con dentro la freccia bianca e la retromarcia tonda; sopra e sotto le cerniere delle porte."""
    zs = [0.848, 0.93, 1.02, 1.12, 1.22, 1.32, 1.422]
    dentro_x = lambda z: float(np.interp(z, [p[1] for p in DI["fanale_dentro"]], [p[0] for p in DI["fanale_dentro"]]))
    fuori_y = lambda z: float(np.interp(z, [p[1] for p in DI["fanale_fuori"]], [p[0] for p in DI["fanale_fuori"]]))
    lat = lambda z: (F.x_fianco(fuori_y(z), z), fuori_y(z), z)

    def giro(s, z):
        """Punti attorno allo spigolo alla quota z, dalla porta al fianco."""
        x0 = dentro_x(z)
        x1 = lat(z)[0]
        q = [ap.dietro(s * (x0 + (x1 - 0.006 - x0) * t), z) for t in (0, 0.35, 0.65, 0.85, 1.0)]
        return q + [(s * (lat(z)[0]), lat(z)[1], z)]
    def pelle(righe, su, dest, rett=None):
        """Pelle spessa `su` sopra una griglia di punti, coi bordi che scendono alla lamiera."""
        b = bmesh.new()
        R = []
        for q in righe:
            r = []
            for p in q:
                loc, n, _, _ = ap.al.find_nearest(Vector(p))
                r.append((loc + n * su, loc - n * 0.004))
            R.append(r)
        su_v = [[b.verts.new(p[0]) for p in r] for r in R]
        davanti = [b.faces.new((su_v[i][j], su_v[i][j + 1], su_v[i + 1][j + 1], su_v[i + 1][j])) for i in range(len(R) - 1) for j in range(len(R[0]) - 1)]
        giro_v = [(i, 0) for i in range(len(R))] + [(len(R) - 1, j) for j in range(1, len(R[0]))] + [(i, len(R[0]) - 1) for i in range(len(R) - 2, -1, -1)] + [(0, j) for j in range(len(R[0]) - 2, 0, -1)]
        giu = {k: b.verts.new(R[k[0]][k[1]][1]) for k in giro_v}
        for p, q in zip(giro_v, giro_v[1:] + giro_v[:1]):
            b.faces.new((su_v[p[0]][p[1]], su_v[q[0]][q[1]], giu[q], giu[p]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        m = ap.al.find_nearest(davanti[0].calc_center_median())[1]
        davanti[0].normal_update()
        if davanti[0].normal.dot(m) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces)
        if rett:
            kit.uv_piano(b, davanti, (-1, 0, 0), (0, 0, 1), rett)
            kit.uv_punto(b, [f for f in b.faces if f not in davanti], kit.UV_NERO_LUCI)
        kit.unisci(dest, b)
    for s in (1, -1):
        pelle([giro(s, z) for z in zs], 0.010, luci["Taillights"], ROSSO)
        kit.luce(luci["Taillights"], ap.src, specchia([(0.808, 1.100), (0.806, 1.225), (0.862, 1.318), (0.872, 1.300), (0.888, 1.130), (0.872, 1.092)], s), "dietro", BIANCO, scostamento=0.014, anelli=2)
        kit.luce(luci["Taillights"], ap.src, tondo(s * 0.853, 1.010, 0.042, 14), "dietro", kit.rett_luce("retromarcia"), scostamento=0.014, anelli=1)
        for z0, z1 in ((0.765, 0.835), (1.436, 1.528)):
            righe = [giro(s, z) for z in (z0, (z0 + z1) / 2, z1)]
            pelle(righe, 0.014, ap.tinta)
            bordo = righe[0] + righe[-1][::-1]
            ap.filo(bordo, 0.006, 0.0045, True, 0.05)
        x0, x1, z0, z1 = DI["catarifrangente"]
        kit.luce(luci["Taillights"], ap.src, specchia([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], s), "dietro", ROSSO, scostamento=0.006, anelli=1)
    x0, x1, z0, z1 = DI["terza"]
    kit.prisma(ap.nero, [(2.08, 1.880), (2.203, z0 - 0.007), (2.205, z1 + 0.004), (2.150, z1 + 0.012), (2.08, z1 + 0.006)], 0, x0 - 0.008, x1 + 0.008)
    b = bmesh.new()                                                          # terzo stop: una palpebra sul bordo del tetto
    kit.prisma(b, [(2.190, z0), (2.209, z0), (2.209, z1), (2.190, z1)], 0, x0, x1)
    b.normal_update()
    kit.uv_piano(b, [f for f in b.faces if f.normal.y > 0.9], (-1, 0, 0), (0, 0, 1), ROSSO)
    kit.uv_punto(b, [f for f in b.faces if f.normal.y <= 0.9], kit.UV_NERO_LUCI)
    kit.unisci(luci["Taillights"], b)


def griglia(ap):
    """Traverse scure nella mascherina e nella bocca bassa, presa d'aria sul cofano."""
    for zs, xm, spinta in (((0.822, 0.868, 0.914, 0.960), 0.474, 0.004), ((0.434, 0.494), 0.428, 0.010)):
        for z in zs:
            anelli = []
            for x in np.linspace(-xm, xm, 13):
                y = ap.davanti(float(x), z)[1] + spinta
                anelli.append([(float(x), y + a, z + b) for a, b in ((0.030, 0.007), (0.004, 0.009), (0.000, 0.0), (0.004, -0.009), (0.030, -0.007))])
            kit.unisci(ap.plastica, kit.loft(anelli))
    p = Vector(ap.davanti(0.0, 0.891))                                       # piattello al centro della mascherina, dove il gioco mette lo stemma
    n = ap.al.find_nearest(p)[1]
    kit.disco(ap.nero, tuple(p + n * 0.006), tuple(n), 0.066, seg=20, spessore=0.045)
    d = kit.decalco(ap.src, [(-0.505, 1.142), (0.505, 1.142), (0.520, 1.178), (0.30, 1.184), (0, 1.187), (-0.30, 1.184), (-0.520, 1.178)], "fronte", scostamento=0.003, anelli=2)
    kit.unisci(ap.nero, d[0])


def maniglie(ap):
    """Maniglie: conca tonda e leva scura. A destra c'e' anche quella della porta scorrevole; dietro sulla porta di destra."""
    def leva(punti, fuori, h=0.013):
        anelli = []
        for (p, t) in zip(punti, (0.5, 1, 1, 1, 0.5)):
            p = Vector(p)
            q = [(0.004, -h), (0.030 * t + 0.004, -h), (0.036 * t + 0.004, 0), (0.030 * t + 0.004, h), (0.004, h)]
            anelli.append([tuple(p + Vector(fuori) * a + Vector((0, 0, b * (0.6 + 0.4 * t)))) for a, b in q])
        kit.unisci(ap.nero, kit.loft(anelli))
    for s in (1, -1):
        for m in ((1,) if s > 0 else (1, -1)):                               # -1: la scorrevole, a specchio oltre la fessura
            y, z, r = P["maniglia"]
            y0, y1, zl = P["leva"]
            sp = lambda v: v if m > 0 else -0.026 - v
            d = kit.decalco(ap.src, tondo(sp(y), z, r * 0.92, 18), "fianco", s, scostamento=0.002, anelli=1)
            kit.unisci(ap.plastica, d[0])
            ys = [sp(y0 + (y1 - y0) * t) for t in (0, 0.12, 0.5, 0.88, 1)]
            leva([(s * F.x_fianco(v, zl), v, zl) for v in ys], (s, 0, 0))
    x, z, r, x0, x1 = DI["maniglia"]
    d = kit.decalco(ap.src, tondo(x, z, r, 16), "dietro", scostamento=0.002, anelli=1)
    kit.unisci(ap.plastica, d[0])
    leva([ap.dietro(x0 + (x1 - x0) * t, z) for t in (0, 0.12, 0.5, 0.88, 1)], (0, 1, 0))
    for x0, x1 in DI["luci_targa"]:
        d = kit.decalco(ap.src, [(x0, 0.700), (x1, 0.700), (x1, 0.738), (x0, 0.738)], "dietro", scostamento=0.003, anelli=1)
        kit.unisci(ap.plastica, d[0])


def accessori(ap):
    """Specchi, tergicristalli, antenna."""
    specchi = bmesh.new()
    bm = ap.plastica
    faccia = [tuple(p) for p in D["specchio"]["fronte"]]
    cx, cz = 0.965, 1.265
    for s in (1, -1):
        fette = [(-0.868, 0.95), (-0.880, 1.0), (-0.930, 1.0), (-0.985, 0.92), (-1.030, 0.74), (-1.052, 0.46)]
        kit.unisci(bm, kit.loft([[(s * (cx + (x - cx) * k), y + 0.12 * (x - cx), cz + (z - cz) * k) for x, z in faccia] for y, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.80), -0.8665 + 0.12 * (x - cx), cz + (z - cz) * 0.86)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        a = [(-1.030, 1.135), (-0.905, 1.140), (-0.905, 1.215), (-1.010, 1.225)]
        kit.unisci(bm, kit.loft([[(s * (F.x_fianco(y, z) - 0.02), y, z) for y, z in a], [(s * 0.955, y * 0.94 - 0.058, z + 0.02) for y, z in a]]))
    vicino = lambda x, z, h=0.012: Vector(ap.davanti(x, z)) + Vector((0, -0.5, 0.85)) * h
    for perno, attacco, lama in (((0.06, 1.262), (-0.20, 1.282), [(-0.66, 1.312), (-0.48, 1.302), (-0.30, 1.294), (-0.10, 1.288)]),
                                 ((0.655, 1.280), (0.44, 1.288), [(-0.04, 1.290), (0.16, 1.300), (0.36, 1.306), (0.56, 1.310)])):
        q = [vicino(x, z, 0.014) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.008, seg=4)
        a, m = vicino(*perno, 0.018), vicino(*attacco, 0.026)
        kit.tubo(ap.nero, a, m, 0.012, seg=5, r2=0.008)
        kit.tubo(ap.nero, m, q[2], 0.008, seg=5, r2=0.006)
        kit.tubo(ap.nero, vicino(*perno, -0.01), vicino(*perno, 0.028), 0.018, seg=6)
    b = ap.sopra(0.0, -0.57, 0.0)                                            # antenna
    kit.tubo(ap.nero, b, b + Vector((0, 0.030, 0.026)), 0.020, seg=8, r2=0.010)
    kit.tubo(ap.nero, b + Vector((0, 0.028, 0.024)), b + Vector((0, 0.26, 0.20)), 0.004, seg=5, r2=0.0025)
    return specchi


def interni(off):
    """Cabina da furgone: sedile guida, panca a due posti, plancia alta, volante, leva; dietro la paratia chiude il cassone."""
    bm = bmesh.new()

    def sedile(xm, larga, teste):
        a, b = xm - larga / 2, xm + larga / 2
        y = -0.30
        kit.prisma(bm, [(y - 0.42, 0.62), (y + 0.02, 0.60), (y + 0.04, 0.80), (y - 0.44, 0.85)], 0, a, b)
        kit.prisma(bm, [(y - 0.40, 0.36), (y, 0.36), (y, 0.62), (y - 0.40, 0.62)], 0, a + 0.03, b - 0.03)
        kit.prisma(bm, [(y - 0.03, 0.78), (y + 0.11, 0.78), (y + 0.24, 1.40), (y + 0.13, 1.42)], 0, a, b)
        for x in teste:
            kit.prisma(bm, [(y + 0.155, 1.43), (y + 0.245, 1.42), (y + 0.275, 1.62), (y + 0.195, 1.63)], 0, x - 0.12, x + 0.12)
    sedile(0.50, 0.50, (0.50,))
    sedile(-0.33, 0.88, (-0.12, -0.55))
    for s in (1, -1):
        kit.prisma(bm, [(-1.08, 0.36), (-0.03, 0.36), (-0.03, 1.165), (-0.90, 1.085), (-1.08, 1.060)], 0, *sorted((s * 0.835, s * 0.850)))     # pannelli delle porte
    kit.prisma(bm, [(-1.52, 0.70), (-1.00, 0.70), (-0.93, 0.95), (-1.00, 1.16), (-1.18, 1.215), (-1.52, 1.205)], 0, -0.76, 0.76)
    kit.prisma(bm, [(-1.10, 0.72), (-0.86, 0.72), (-0.84, 0.98), (-0.95, 1.17), (-1.10, 1.20)], 0, -0.16, 0.16)                         # consolle col cambio
    kit.prisma(bm, [(-1.12, 1.18), (-0.98, 1.15), (-0.97, 1.215), (-1.08, 1.255)], 0, 0.32, 0.68)                                      # strumenti
    kit.tubo(bm, (0.08, -0.86, 0.98), (0.08, -0.74, 1.08), 0.013, seg=6)
    kit.scatola(bm, -0.82, 0.82, -1.10, 0.10, 0.345, 0.360)                                       # pavimento
    kit.scatola(bm, -0.80, 0.80, -1.54, -1.10, 0.345, 0.98)
    zb = [(0.36, 0.84), (1.05, 0.86), (1.24, 0.85), (1.50, 0.82), (1.70, 0.77), (1.80, 0.70)]
    kit.prisma(bm, [(x, z) for z, x in zb] + [(-x, z) for z, x in zb[::-1]], 1, 0.075, 0.090)                                          # paratia
    ce = Vector((0.50, -0.815, 1.150))
    n = Vector((0.0, 0.72, 0.69)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.195 for t in np.linspace(0, 2 * math.pi, 15)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.015, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.195, 0.014, seg=4)
    kit.disco(bm, ce, n, 0.060, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.22, 0.03, seg=6)
    kit.scatola(bm, -0.12, 0.12, -0.82, -0.79, 1.600, 1.665, smusso=0.01)                         # specchietto interno
    kit.tubo(bm, (0.0, -0.815, 1.66), (0.0, -0.80, 1.71), 0.009, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_scudetto")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    liscia = bm.copy()                       # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    ap = Appoggio(liscia)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.965)
    vasche.free()
    bm.normal_update()
    dentro_arco = [f for f in bm.faces if abs(f.normal.x) < 0.5 and any(math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 for y, z, r, _ in ARCHI)]
    for f in list(kit.facce_passaruota(bm, ARCHI)) + dentro_arco:
        f.material_index = NERO
    finestre(off, bm)
    tagli(bm)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 2.0)
    print("[scudetto] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    fili(ap)
    fasce(ap)
    fari(ap, luci)
    fanali(ap, luci)
    griglia(ap)
    maniglie(ap)
    specchi = accessori(ap)
    ap.tinta.normal_update()
    kit.unisci(bm, ap.tinta, 0)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 32, pesata=True)
    ruote(off)
    for b in (ap.nero, ap.plastica):
        b.normal_update()
    kit.uv_punto(ap.nero, ap.nero.faces)
    kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
    kit.uv_scatola(specchi, specchi.faces)
    kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
    kit.unisci(ap.plastica, specchi, 1)
    kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto"), off.m("cromo")), 40)
    interni(off)
    x0, x1, z0, z1 = DI["targa"]
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    yt, yp = ap.dietro(xm, zm)[1] - TARGA_FONDO + 0.012, ap.davanti(0, 0.61)[1]
    kit.prisma(luci["Numberplate_Rear"], [(yt - 0.012, zm - 0.055), (yt, zm - 0.055), (yt, zm + 0.055), (yt - 0.012, zm + 0.055)], 0, xm - 0.26, xm + 0.26)
    kit.prisma(luci["Numberplate_Front"], [(yp - 0.014, 0.556), (yp, 0.556), (yp, 0.666), (yp - 0.014, 0.666)], 0, -0.26, 0.26)
    r = D["ruote"]
    kit.sottoscocca(off, -2.10, 2.16, lambda y: 0.66, lambda y: float(np.interp(y, [-2.1, -1.9, -1.0, 1.0, 1.9, 2.16], [0.300, 0.290, 0.215, 0.215, 0.285, 0.300])),
                    [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                    motore="davanti", trazione="davanti", scarico=1, luce=0.15)
    for nome, bl in luci.items():
        bl.normal_update()
        off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
