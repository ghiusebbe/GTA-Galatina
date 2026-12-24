"""Ricetta: Fiet Moltiplica, monovolume a sei posti del 1998 col gradino sotto il parabrezza (veicolo 412 del gioco), fatta
da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 4616 "Fiat multipla", Creative Commons, 1000x619 px, quattro viste alla stessa scala
  (156 px/m), ingrandito 4 volte. E' la prima serie; i disegni 8674 e 8675 sono la seconda (muso normale) e non servono.
  Calibrazione in fiet_moltiplica_tavola.json, linee e misure in fiet_moltiplica_disegno.json.
- scheda tecnica (auto-data.net "Multipla (186) 1.6 16V", ultimatespecs.com, aperte e lette): lunghezza 3,994, larghezza 1,871,
  altezza 1,67-1,695, passo 2,660-2,666, carreggiate 1,515 e 1,520, gomme 185/65 R15, motore e trazione davanti, 170 km/h.
- foto per quello che il disegno non dice (colori di frecce e fanali, tappo del serbatoio, antenna, vetri): una di Wikimedia
  Commons (CC0) e sei di auto-data.net, guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_moltiplica_forma.py. Qui i tagli (passaruota, vetri, prese d'aria, targa) e i pezzi appoggiati alla
lamiera: i sei fari, i fanali, i fili delle porte, le fasce. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_moltiplica.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/fiet_moltiplica.py                 zip in Modelli/veicoli_esterni/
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
import fiet_moltiplica_forma as F            # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, guarnizioni), plastica grigio scura
PARETE = 5                                   # provvisorio: fascia dei vetri laterali, prima dei tagli
CERCHIO = "Wheel_OEM6HoleB"
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.42) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo([tuple(p) for p in q] + [(-x, z) for x, z in q])
fianco = lambda pts: [(F.x_fianco(y, z), y, z) for y, z in pts]
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
ROSSO, ARANCIO, BIANCO = LUCE(1066, 262, 1134, 330), LUCE(1095, 890, 1180, 950), LUCE(1760, 148, 2010, 192)


def lamiera():
    """La carrozzeria chiusa, prima dei tagli, con i materiali delle zone che seguono la maglia."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(float(q), 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(k)
        return vs[k]
    C, _, W, _ = F.griglia()
    ys, xs = [col[-1][1] for col in C], [col[-1][0] for col in C]
    primo, ultimo = 1 + F.Y_CINT.index(F.Y_VETRO_SU), 1 + F.Y_CINT.index(F.Y_LUNOTTO_SU)
    for pts, (zona, j, i) in F.facce():
        m = 0
        if zona == "sotto" and i < 2:
            m = PLASTICA                                                    # labbro davanti, soglie, sotto della coda
        elif zona == "sotto" and i >= F.N_GIU and ys[j] < -1.9 and xs[j + 1] < 0.352:
            m = NERO                                                        # fessura sotto il cofano
        elif zona == "tetto" and (j < primo or j >= ultimo):
            m = NERO                                                        # contorno di parabrezza e lunotto
        elif zona == "parete" and i < 3 and j >= F.N and F.Y_CINT[j - F.N] > -0.98:
            m = PARETE
        for s in (1, -1):
            q = [v((s * a if abs(a) > 1e-6 else 0.0, b, h)) for a, b, h in pts]
            q = [a for n, a in enumerate(q) if a is not q[n - 1]]
            if len(set(q)) > 2:
                bm.faces.new(q[::s]).material_index = m
    fondo = [col[0] for col in C]
    for a, b in zip(fondo, fondo[1:]):
        q = [v(a), v((-a[0] if a[0] else 0.0, a[1], a[2])), v((-b[0] if b[0] else 0.0, b[1], b[2])), v(b)]
        q = [w for n, w in enumerate(q) if w is not q[n - 1]]
        if len(q) > 2:
            bm.faces.new(q).material_index = NERO
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    aperti = sum(len(e.link_faces) != 2 for e in bm.edges)
    if aperti:
        print("[moltiplica] ATTENZIONE: spigoli aperti", aperti)
    bm.normal_update()
    return bm


def finestre(off, bm):
    """La fascia nera dei vetri laterali (il bordo davanti e' curvo: si taglia), poi i vetri."""
    for s in (1, -1):
        fascia = inviluppo([tuple(p) for p in P["nero_davanti"]] + [(1.8, 0.90), (1.8, 1.75), (-0.80, 1.75), (-0.80, 0.90)])
        for f in kit.taglia_vista(bm, fascia, "fianco", s, lambda f, s=s: f.material_index == PARETE and c(f).x * s > 0, convesso=True):
            f.material_index = NERO
    for f in bm.faces:
        if f.material_index == PARETE:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(D["fronte"]["vetro"]), "fronte", 1, lambda f: nero(f) and -1.4 < c(f).y < -0.2 and c(f).z > 1.05 and f.normal.y < -0.1 and f.normal.z > 0.25),
             ("Glass_Rear", doppio(D["dietro"]["vetro"]), "dietro", 1, lambda f: nero(f) and c(f).y > 1.45 and c(f).z > 1.05 and abs(c(f).x) < 0.625 and f.normal.y > 0.3)]
    for s, lt in ((1, "L"), (-1, "R")):
        di_lato = lambda f, s=s: nero(f) and c(f).x * s > 0.6 and c(f).z > 0.95 and f.normal.x * s > 0.4
        guida = "Glass_Driver" if s > 0 else "Glass_Passanger"
        for nome, k, y0, y1 in ((guida, "vetro_porta", -0.70, 0.26), (f"Glass_Front_{lt}", "vetro_triangolo", -0.96, -0.68), (f"Glass_RearDoor_{lt}", "vetro_porta2", 0.2, 1.05),
                                (f"Glass_Quarter_{lt}", "vetro_quarto", 1.0, 1.7)):
            prove.append((nome, inviluppo([tuple(p) for p in P[k]]), "fianco", s, di_lato))
    kit.apri_vetri(off, bm, prove, convesso=True)


FESSURA = [(0.0, 0.676), (0.356, 0.676), (0.350, 0.650), (0.335, 0.632), (0.305, 0.619), (0.0, 0.617)]            # la presa d'aria sotto il cofano
GRIGLIA = [(0.0, 0.345), (0.375, 0.345), (0.408, 0.362), (0.424, 0.395), (0.427, 0.440), (0.420, 0.475), (0.402, 0.495), (0.0, 0.495)]


def tagli(bm):
    """Muso: la bocca bassa. Coda: vano della targa."""
    kit.incavo_vista(bm, doppio(GRIGLIA), "fronte", fondo=0.050, bordo=0.004, scelta=lambda f: c(f).y < -1.7 and f.normal.y < -0.3 and c(f).z < 0.6, convesso=True)
    kit.incavo_vista(bm, doppio(FESSURA), "fronte", fondo=0, scelta=lambda f: c(f).y < -1.9 and 0.55 < c(f).z < 0.675 and f.normal.y < -0.05, convesso=True, locale=False)
    kit.incavo_vista(bm, doppio(D["dietro"]["vano"]), "dietro", fondo=0.022, bordo=0.010, materiale=None,
                     scelta=lambda f: c(f).y > 1.6 and f.normal.y > 0.3 and f.material_index == 0 and c(f).z < 0.76, convesso=True)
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
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giu', sotto, su, arco dei vetri."""
    sotto = fianco(L["porta_ant"][1:] + L["porta_giu"] + L["porta_mezzo"][::-1][1:])
    return sotto + [p for p in reversed(L["arco"]) if -0.95 < p[1] < 0.21] + [(F._cint_x(-0.94) - 0.004, -0.940, 1.06)]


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
    """Fessure e cuciture: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), 0.008, passo=0.10)
        ap.filo(dentro(lato(giro_porta(), s), 0.007), 0.007, 0.0042, True, 0.034)
        ap.filo(lato(fianco(L["porta2_giu"]), s), 0.007, passo=0.10)
        ap.filo(lato(fianco(L["porta2_post"]), s), 0.008, passo=0.10)
        ap.filo(rada(lato([p for p in L["cintura"] if p[1] < -0.94], s)), 0.007, passo=0.10)
        ap.filo(rada(lato(L["portellone"], s)), 0.009, passo=0.10)
        ap.filo(rada(lato(L["paraurti_ant_su"][4:], s)), 0.007, passo=0.10)
        ap.filo(rada(lato([p for p in L["paraurti_post_su"] if p[0] > 0.605], s)), 0.007, passo=0.10)
        q = [p for p in L["canale"] if p[1] > -0.345]                         # canalino scuro sul tetto
        q = [p for p in q if p[1] < 1.53]
        n, _ = kit.nastro_3d(ap.src, lato([(x - 0.036, y + 0.006, z + 0.002) for x, y, z in q], s), lato([(x - 0.002, y, z) for x, y, z in q], s), 26, 2, 0.0035)
        kit.unisci(ap.nero, n)
    ap.filo(rada(tutta(L["gradino"])), 0.009, passo=0.08)
    y, z, r = P["tappo"]                                                     # sportellino del serbatoio, solo a destra (foto)
    giro = [(y + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    ap.filo([(-x, y, z) for x, y, z in fianco(giro)], 0.006, 0.002, True)


def nervature(ap):
    """Le due nervature del cofano, in tinta: un labbro basso e tondo, che nasce e muore a filo della lamiera."""
    xy = np.array([p[:2] for p in L["cofano_riga"]])
    for s in (1, -1):
        q = [Vector((s * float(np.interp(y, xy[:, 1], xy[:, 0])), float(y), 0)) for y in np.linspace(xy[0, 1], xy[-1, 1], 13)]
        anelli = []
        for i, p in enumerate(q):
            t = (q[min(i + 1, 12)] - q[max(i - 1, 0)]).normalized()
            n = Vector((-t.y, t.x, 0))
            k = min(1.0, 0.1 + min(i, 12 - i) / 2.2)
            anelli.append([ap.sopra(*(p + n * w * (0.35 + 0.65 * k)).xy, h * k - 0.0005) for w, h in
                           ((-0.045, -0.0025), (-0.012, 0.0050), (0.004, 0.0052), (0.030, -0.0025))])
        for a, b in zip(anelli, anelli[1:]):
            va, vb = [ap.tinta.verts.new(v) for v in a], [ap.tinta.verts.new(v) for v in b]
            for j in range(3):
                f = ap.tinta.faces.new((va[j], va[j + 1], vb[j + 1], vb[j]))
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
    bmesh.ops.remove_doubles(ap.tinta, verts=ap.tinta.verts[:], dist=1e-6)


def nastro_z(ap, colpo, xs, zm, h, su, punta):
    """Fascia orizzontale con le punte tonde: `h` mezza altezza, `punta` quanto e' lunga la parte che si stringe."""
    k = lambda x: h * (1 - max(0.0, 1 - min(x - xs[0], xs[-1] - x) / punta) ** 2.4 * 0.75)
    q = zm if callable(zm) else (lambda x: zm)
    n, _ = kit.nastro_3d(ap.src, [colpo(x, q(x) - k(x)) for x in xs], [colpo(x, q(x) + k(x)) for x in xs], 26, 2, su)
    kit.unisci(ap.plastica, n)


infittita = lambda a, b, n: [float(a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))) for i in range(n)]


def modanature(ap, dove):
    """Le due fasce in rilievo sulle porte, che si alzano verso dietro e finiscono a punta tonda."""
    for s in (1, -1):
        for y0, y1 in ((-0.834, 0.205), (0.224, 0.975)):
            a = lambda y: (float(np.interp(y, [-0.834, 0.224, 0.975], [0.538, 0.588, 0.624])), float(np.interp(y, [-0.834, 0.224, 0.975], [0.575, 0.652, 0.668])))
            ys = infittita(y0, y1, 19)
            punta = lambda y: max(0.0, 1 - ((y + 0.834) if y0 < 0 else (0.975 - y)) / 0.05) ** 2.4 * 0.75
            righe = []
            for m in (-1, 1):
                r = []
                for y in ys:
                    z0, z1 = a(y)
                    z = (z0 + z1) / 2 + m * (z1 - z0) / 2 * (1 - punta(y))
                    r.append((s * F.x_fianco(y, z), y, z))
                righe.append(r)
            n, _ = kit.nastro_3d(ap.src, righe[0], righe[1], 24, 2, 0.013)
            kit.unisci(dove, n)


def fasce(ap):
    """Fasce nere: due davanti e tre dietro sui paraurti, modanature sulle porte."""
    for s in (1, -1):
        nastro_z(ap, lambda x, z: ap.davanti(s * x, z), infittita(0.410, 0.800, 17), lambda x: 0.545 + 0.004 * (x - 0.4), 0.024, 0.008, 0.06)
        nastro_z(ap, lambda x, z: ap.dietro(s * x, z), infittita(0.632, 0.868, 13), 0.612, 0.022, 0.008, 0.05)
    modanature(ap, ap.plastica)
    nastro_z(ap, ap.dietro, infittita(-0.525, 0.525, 21), lambda x: 0.482 + 0.05 * x * x, 0.021, 0.008, 0.07)


def cornice(ap, centro, normale, r, largo, su=0.004, seg=20):
    """Anello scuro attorno a un faro tondo, inclinato come lui."""
    n = Vector(normale).normalized()
    u = n.cross(Vector((0, 0, 1))).normalized()
    w = u.cross(n)
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        p = [Vector(centro) + (u * math.cos(t) + w * math.sin(t)) * q + n * h for t, q, h in ((a, r, su), (b, r, su), (b, r + largo, su - 0.012), (a, r + largo, su - 0.012))]
        f = ap.nero.faces.new([ap.nero.verts.new(q) for q in p])
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()


FARO = kit.rett_luce("faro_tondo")


def fari(ap, luci):
    """Tre paia di fari tondi (anabbaglianti nel muso, abbaglianti sotto il parabrezza, fendinebbia nel paraurti) e le frecce."""
    for s in (1, -1):
        for cx, cz, n, r, dentro, bomba in ((0.580, 0.700, (0.42, -0.90, 0.10), 0.078, -0.020, 0.034), (0.690, 1.040, (0.66, -0.75, 0.06), 0.046, 0.002, 0.012),
                                            (0.585, 0.405, (0.34, -0.94, 0.0), 0.046, 0.002, 0.012)):
            p = Vector(ap.davanti(s * cx, cz))
            q = Vector((s * n[0], n[1], n[2])).normalized()
            p = p + q * dentro if cz != 0.700 else Vector((s * 0.572, -1.945, 0.700))
            kit.luce_tonda(luci["Headlights"], tuple(p), tuple(q), r, FARO, seg=18, spessore=0.05, bombatura=bomba)
            cornice(ap, p, q, r - 0.001, 0.010, 0.002)
        for (y0, z0, ry, rz), su in ((tuple(P["freccia"]), 0.008), ((*P["ripetitore"][:2], P["ripetitore"][2], P["ripetitore"][2]), 0.007)):
            ovale = lambda k: [(s * F.x_fianco(y0 + ry * t, z0), y0 + ry * t, z0 + k * rz * math.sqrt(max(0.0, 1 - abs(t) ** 2.3))) for t in (-1, -0.92, -0.7, -0.4, 0, 0.4, 0.7, 0.92, 1)]
            n, _ = kit.nastro_3d(ap.src, ovale(-1), ovale(1), 10, 3, su, ARANCIO)
            kit.unisci(luci["Headlights"], n)
            if ry > 0.04:
                ap.filo(ovale(-1) + ovale(1)[::-1][1:-1], 0.008, 0.007, True, 0.03)


def fanali(ap, luci):
    """Fanali a goccia: rosso sopra, arancio nella gobba di fuori, bianco in basso dentro. Sotto, i retronebbia tondi."""
    poli = [tuple(p) for p in D["dietro"]["fanale"]]

    def bordi(z):
        xs = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(poli, poli[1:] + poli[:1]) if (a[1] - z) * (b[1] - z) <= 0 and a[1] != b[1]]
        return min(xs), max(xs)
    for s in (1, -1):
        def pezzo(z0, z1, x0, x1, rett, n=9):
            zs = np.linspace(z0, z1, n)
            a, b = [], []
            for z in zs:
                m, t = bordi(float(z))
                a.append(ap.dietro(s * max(m, x0), float(z)))
                b.append(ap.dietro(s * min(t, x1), float(z)))
            q, _ = kit.nastro_3d(ap.src, a, b, 12, 4, 0.009, rett)
            kit.unisci(luci["Taillights"], q)
        pezzo(0.968, 1.041, 0.0, 1.0, ROSSO, 5)
        pezzo(0.853, 0.970, 0.0, 0.748, ROSSO, 6)
        pezzo(0.776, 0.850, 0.0, 0.748, BIANCO, 5)
        pezzo(0.776, 0.968, 0.751, 1.0, ARANCIO)
        ap.filo([ap.dietro(s * x, z) for x, z in poli], 0.010, 0.009, True, 0.035)
        p, n, _, _ = ap.al.ray_cast(Vector((s * 0.66, 4, 0.455)), Vector((0, -1, 0)))
        kit.luce_tonda(luci["Taillights"], tuple(p + n * 0.003), tuple(n), 0.043, kit.rett_luce("fanale_rosso_tondo"), seg=14, spessore=0.03, bombatura=0.008)
        cornice(ap, p + n * 0.003, n, 0.042, 0.008, 0.002, 14)
    n, _ = kit.nastro_3d(ap.src, [ap.dietro(x, 1.578) for x in np.linspace(-0.14, 0.14, 7)], [ap.dietro(x, 1.594) for x in np.linspace(-0.14, 0.14, 7)], 6, 1, 0.010, ROSSO)
    kit.unisci(luci["Taillights"], n)                                        # terza luce di stop


def griglia(ap):
    """Due traverse in tinta nella bocca, montantini scuri, e quelli della fessura sotto il cofano."""
    for zc in (0.388, 0.440):
        xs = np.linspace(-0.420, 0.420, 19)
        anelli = []
        for x in xs:
            yb = ap.davanti(float(x), zc)[1]
            h = 0.009 * (1.0 if abs(x) < 0.41 else 0.6)
            anelli.append([(float(x), yb + a, zc + b * h) for a, b in ((0.040, 1.0), (0.008, 1.0), (0.002, 0.3), (0.002, -0.3), (0.008, -1.0), (0.040, -1.0))])
        kit.unisci(ap.tinta, kit.loft(anelli))
    for x in (0.092, 0.278):
        for s in (1, -1):
            y = ap.davanti(s * x, 0.42)[1]
            kit.scatola(ap.plastica, s * x - 0.007, s * x + 0.007, y + 0.016, y + 0.046, 0.348, 0.492)


def maniglie(ap):
    """Conca scura ovale, barra di plastica e serratura (solo davanti)."""
    for s in (1, -1):
        for m in P["maniglie"]:
            (y0, y1), (z0, z1) = m["y"], m["z"]
            ym, zm, ry, rz = (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2
            q = lambda k: [(s * F.x_fianco(ym + ry * t, zm + k * rz * 0.5), ym + ry * t, zm + k * rz * max(0.0, 1 - abs(t) ** 2.6) ** 0.5) for t in (-0.99, -0.9, -0.7, -0.35, 0, 0.35, 0.7, 0.9, 0.99)]
            n, _ = kit.nastro_3d(ap.src, q(-1), q(1), 10, 3, 0.005)
            kit.unisci(ap.nero, n)
            anelli = []
            for t, k in ((0.10, 0.40), (0.14, 0.85), (0.24, 1.0), (0.72, 1.0), (0.80, 0.85), (0.84, 0.40)):
                y, h = y0 + (y1 - y0) * t, 0.020 * k
                x = F.x_fianco(y, zm)
                anelli.append([(s * (x + a), y, zm + b * h) for a, b in ((0.002, -0.9), (0.018, -1.0), (0.025, -0.3), (0.022, 0.6), (0.012, 1.0), (0.002, 0.9))])
            kit.unisci(ap.plastica, kit.loft(anelli))
        y, z, r = P["serratura"]
        kit.disco(ap.nero, (s * (F.x_fianco(y, z) + 0.003), y, z), (s, 0, 0.05), r * 0.75, seg=10, spessore=0.012)


# tergicristalli visti da davanti (x, z): perno, attacco della spazzola, spazzola; quello dietro: spazzola e perno
TERGI = (((0.08, 1.112), (-0.27, 1.140), [(-0.69, 1.178), (-0.52, 1.166), (-0.38, 1.155), (-0.25, 1.148)]),
         ((0.665, 1.150), (0.52, 1.150), [(-0.17, 1.148), (0.08, 1.160), (0.30, 1.166), (0.46, 1.158)]))
TERGILUNOTTO = [(0.43, 1.138), (0.30, 1.138), (0.16, 1.138), (0.05, 1.140)], (0.0, 1.140)


SPECCHIO = 0.0                               # quanto stanno piu' in fuori gli specchietti


def accessori(ap):
    """Specchietti a orecchia, tergicristalli, tergilunotto, antenna."""
    specchi = bmesh.new()
    bm = ap.plastica
    faccia = [(0.880, 1.085), (0.905, 1.020), (0.940, 1.000), (0.980, 1.008), (1.012, 1.040), (1.028, 1.090), (1.030, 1.145), (1.015, 1.200), (0.985, 1.235), (0.940, 1.250),
              (0.900, 1.243), (0.882, 1.205)]
    faccia = [(x + SPECCHIO, z) for x, z in faccia]
    cx, cz = 0.955 + SPECCHIO, 1.125
    for s in (1, -1):
        fette = [(-0.672, 0.93, 0.0), (-0.682, 1.0, 0.0), (-0.715, 1.0, 0.0), (-0.750, 0.90, -0.004), (-0.778, 0.70, -0.010), (-0.792, 0.42, -0.018)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y - 0.10 * (x - cx) * -1.0, cz + (z - cz) * k) for x, z in faccia] for y, k, dx in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.80), -0.6705 + 0.10 * (x - cx), cz + (z - cz) * 0.84)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.850, 1.030), (-0.745, 1.025), (-0.735, 1.075), (-0.765, 1.115), (-0.835, 1.105)]                      # braccio, nell'angolo del vetro
        fuori = [(-0.775, 1.030), (-0.705, 1.030), (-0.700, 1.070), (-0.715, 1.105), (-0.765, 1.095)]
        kit.unisci(bm, kit.loft([[(s * 0.800, y, z) for y, z in base], [(s * (0.915 + SPECCHIO), y, z) for y, z in fuori]]))
    vicino = lambda x, z, h=0.010: Vector(ap.davanti(x, z)) + Vector((0, -0.4, 0.9)) * h
    for perno, attacco, lama in TERGI:
        q = [vicino(x, z, 0.012) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        a, m = vicino(*perno, 0.016), vicino(*attacco, 0.022)
        kit.tubo(ap.nero, a, m, 0.010, seg=5, r2=0.007)
        kit.tubo(ap.nero, m, q[2], 0.007, seg=5, r2=0.005)
        kit.tubo(ap.nero, vicino(*perno, -0.01), vicino(*perno, 0.026), 0.016, seg=6)
    q = [Vector(ap.dietro(x, z, 0.012)) for x, z in TERGILUNOTTO[0]]
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.008, seg=4)
    kit.disco(ap.nero, ap.dietro(*TERGILUNOTTO[1], 0.012), (0, 1, 0.05), 0.024, seg=10, spessore=0.04)
    kit.tubo(ap.nero, ap.dietro(*TERGILUNOTTO[1], 0.020), q[2] + Vector((0, 0.004, 0)), 0.011, seg=5, r2=0.007)
    b = ap.sopra(0.0, -0.36, 0.0)                                            # antenna
    kit.tubo(ap.nero, b, b + Vector((0, 0.022, 0.020)), 0.016, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.020, 0.018)), b + Vector((0, 0.27, 0.23)), 0.004, seg=5, r2=0.0025)
    return specchi


PANNELLO = [(-0.90, 0.34), (0.98, 0.34), (0.98, 1.050), (0.20, 1.012), (-0.90, 0.945)]                    # pannelli delle porte (y, z)
QUARTO, PORTELLONE = 1.068, (0.60, 1.070)    # fin dove arrivano i rivestimenti dietro: fianchi (z), portellone (mezza larghezza, z)


def interni(off):
    """Sei sedili coi poggiatesta (quelli in mezzo piu' indietro), plancia alta al centro, volante a sinistra, leva, pannelli."""
    bm = bmesh.new()

    def sedile(xm, y, larga):
        a, b = xm - larga / 2, xm + larga / 2
        kit.prisma(bm, [(y - 0.44, 0.36), (y + 0.02, 0.36), (y + 0.04, 0.55), (y - 0.44, 0.60)], 0, a, b)
        kit.prisma(bm, [(y - 0.03, 0.54), (y + 0.10, 0.54), (y + 0.24, 1.17), (y + 0.13, 1.19)], 0, a, b)
        kit.prisma(bm, [(y + 0.155, 1.20), (y + 0.245, 1.19), (y + 0.285, 1.43), (y + 0.205, 1.44)], 0, xm - 0.115, xm + 0.115)
    for y in (0.02, 0.92):
        for xm, dy in ((-0.50, 0.0), (0.0, 0.10), (0.50, 0.0)):
            sedile(xm, y + dy, 0.42 if y < 0.5 else 0.40)
    for s in (1, -1):
        kit.prisma(bm, PANNELLO, 0, *sorted((s * 0.800, s * 0.815)))
        kit.prisma(bm, [(s * x, y) for x, y in ((0.800, 0.98), (0.775, 1.28), (0.738, 1.43), (0.660, 1.59), (0.645, 1.575), (0.720, 1.42), (0.757, 1.27), (0.782, 0.98))], 2, 0.72, QUARTO)
    kit.prisma(bm, [(-1.02, 0.62), (-0.66, 0.62), (-0.60, 0.88), (-0.70, 1.06), (-1.02, 1.09)], 0, -0.76, 0.76)
    kit.prisma(bm, [(-0.80, 0.70), (-0.52, 0.72), (-0.50, 0.90), (-0.60, 1.10), (-0.84, 1.11)], 0, -0.20, 0.28)              # gobba al centro con gli strumenti
    kit.scatola(bm, -0.80, 0.80, -1.04, 1.02, 0.325, 0.340)                                       # pavimento
    kit.scatola(bm, -0.42, 0.42, 1.00, 1.70, 0.400, 0.415)
    kit.scatola(bm, -0.78, 0.78, -1.04, -1.02, 0.325, 0.85)
    kit.scatola(bm, -0.58, 0.58, 1.17, 1.20, 0.33, 1.02)                                         # paratia e tendalino del baule
    kit.scatola(bm, -0.56, 0.56, 1.18, 1.66, 1.030, 1.045)
    kit.scatola(bm, -PORTELLONE[0], PORTELLONE[0], 1.665, 1.680, 0.42, PORTELLONE[1])                                       # portellone da dentro
    kit.tubo(bm, (0.12, -0.56, 0.86), (0.12, -0.43, 0.97), 0.012, seg=6)                         # leva del cambio in plancia
    ce = Vector((0.49, -0.500, 1.085))
    n = Vector((0.0, 0.84, 0.54)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.185 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.185, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.055, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.24, 0.03, seg=6)
    kit.scatola(bm, 0.0, 0.21, -0.47, -0.445, 1.495, 1.555, smusso=0.01)                          # specchietto interno
    kit.tubo(bm, (0.105, -0.46, 1.55), (0.105, -0.445, 1.572), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_moltiplica")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    liscia = bm.copy()                       # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    ap = Appoggio(liscia)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.95)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = NERO
    finestre(off, bm)
    tagli(bm)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 2.0)
    print("[moltiplica] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    fili(ap)
    nervature(ap)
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
    yt, yp = ap.dietro(0, 0.60)[1] - 0.012, ap.davanti(0, 0.575)[1]
    kit.prisma(luci["Numberplate_Rear"], [(yt - 0.006, 0.546), (yt, 0.546), (yt, 0.656), (yt - 0.006, 0.656)], 0, -0.26, 0.26)
    kit.prisma(luci["Numberplate_Front"], [(yp - 0.012, 0.502), (yp, 0.502), (yp, 0.612), (yp - 0.012, 0.612)], 0, -0.18, 0.18)
    r = D["ruote"]
    kit.sottoscocca(off, -1.66, 1.64, lambda y: 0.62, lambda y: F.RIGHE[0](F.S(0.80, y)) - 0.006,
                    [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                    motore="davanti", trazione="davanti", scarico=1, luce=0.15)
    for nome, bl in luci.items():
        bl.normal_update()
        off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
