"""Ricetta: Lancetta Aurelio, la scoperta italiana a due posti del 1956 (veicolo 507 del gioco), fatta da zero coi riferimenti
trovati online. Niente tetto, capote ne' finestrini: il parabrezza avvolgente e basta, come l'auto vera.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, CC BY 4.0, blueprint 26464, quattro viste a colori alla stessa scala; letto a mano sulla griglia e
  con Tools/tavola_disegno.py (calibrazione in lancetta_aurelio_tavola.json, misure in lancetta_aurelio_disegno.json).
- scheda tecnica (automotivemasterpieces.com, aperta e letta): 4200 x 1555 x 1305 mm, passo 2450, carreggiate 1288 / 1300, gomme
  165x400, 185 km/h; motore davanti, trazione dietro. Nel disegno il vetro arriva a 1,19 m.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in lancetta_aurelio_forma.py (superfici a lamina). Qui i tagli (passaruota, abitacolo) e i pezzi: scudo, fari,
paraurti spezzati, presa d'aria, cromature, parabrezza, abitacolo. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/lancetta_aurelio.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/lancetta_aurelio.py                 zip in Modelli/veicoli_esterni/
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
import kit                                   # noqa: E402
import lancetta_aurelio_forma as F           # noqa: E402

D, Y = F.D, F.Y
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, fondi), plastica grigio scura
CERCHIO = "Wheel_Wirespoke_c1"
FIANCO = 0.655                               # mezza larghezza dell'abitacolo sotto il filo delle porte
DENTRO = 0.50                                # fin dove entrano i passaruota
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["ruote"][k]["y"], D["ruote"][k]["z"], 0.36, DENTRO, [(D["archi"][k][0][0], 0.10)] + [tuple(p) for p in D["archi"][k]] + [(D["archi"][k][-1][0], 0.10)]) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * p[0], *p[1:]) for p in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-p[0], *p[1:]) for p in reversed(pts) if p[0] > 1e-4] + [tuple(p) for p in pts]      # da destra a sinistra
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
FARO, ROSSO, CHIARO = kit.rett_luce("faro_tondo"), LUCE(1066, 262, 1134, 330), LUCE(560, 1690, 960, 1770)
in_ = lambda pts: (lambda t: lambda a: float(np.interp(a, t[0], t[1])))(tuple(np.array(sorted(pts), float).T))
# l'abitacolo si vede tutto: texture sua, disegnata qui (cuoio, cuoio a cannelloni, moquette, legno, strumento, grigio)
PELLE, CANNE, TAPPETO, LEGNO, OROLOGIO, GRIGIO = (0.02, 0.52, 0.48, 0.98), (0.52, 0.52, 0.98, 0.98), (0.02, 0.02, 0.48, 0.48), (0.52, 0.27, 0.73, 0.48), (0.75, 0.25, 1.0, 0.5), (0.52, 0.02, 0.98, 0.23)


# ---- carrozzeria ---------------------------------------------------------------------------------------------
def lamiera():
    """La carrozzeria chiusa, coi rilievi (parafanghi dietro, mensola del baule) spinti lungo la normale."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(q, 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(p)
        return vs[k]
    C, _ = F.griglia()
    for pts, _zona in F.facce():
        for s in (1, -1):
            q = [v((s * a if abs(a) > 1e-6 else 0.0, b, h)) for a, b, h in pts]
            q = [a for n, a in enumerate(q) if a is not q[n - 1]]
            if len(q) > 2:
                bm.faces.new(q[::s])
    fondo = [col[0] for col in C]
    for a, b in zip(fondo, fondo[1:]):
        q = [v(a), v((-a[0] if a[0] else 0.0, a[1], a[2])), v((-b[0] if b[0] else 0.0, b[1], b[2])), v(b)]
        bm.faces.new([w for n, w in enumerate(q) if w is not q[n - 1]]).material_index = NERO
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    aperti = [e for e in bm.edges if len(e.link_faces) != 2]
    if aperti:
        print("[aurelio] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    spingi(bm, lambda x, y, z: F.rilievo((x, y, z)))
    return bm


def spingi(bm, quanto, serve=lambda v: True):
    """Sposta i vertici della vernice lungo la normale di `quanto(|x|, y, z)`."""
    bm.normal_update()
    mosse = []
    for w in bm.verts:
        if not serve(w):
            continue
        n = Vector()
        for f in w.link_faces:
            if f.material_index == 0:
                n += f.normal * f.calc_area()
        d = quanto(abs(w.co.x), w.co.y, w.co.z)
        if n.length > 0 and d:
            mosse.append((w, n.normalized() * d))
    for w, d in mosse:
        w.co += d
    bm.normal_update()


def allargato(giro, d):
    """La sagoma aperta di un arco allargata di `d` verso fuori."""
    q = np.array(giro, float)
    t = np.gradient(q, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return [tuple(p) for p in q + np.stack([-t[:, 1], t[:, 0]], 1) * d]


def passaruota(bm):
    """Taglia gli archi, li fa neri dentro e ne tira in fuori il labbro."""
    for a in ARCHI:
        for d in (0.022, 0.052):
            for s in (1, -1):
                kit.taglia_vista(bm, allargato(a[4], d), "fianco", s, lambda f: c(f).x * s > 0.5 and f.material_index == 0 and f.normal.x * s > 0.25, locale=True)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.70)
    vasche.free()
    bm.normal_update()
    for f in bm.faces:                                                                       # volta e fondo: tutto quello che sta dentro la sagoma
        y, z = c(f).y, c(f).z
        for a in ARCHI:
            if kit._dentro((y, z), allargato(a[4], 0.003)) and (abs(f.normal.x) < 0.25 or abs(abs(c(f).x) - DENTRO) < 0.01):
                f.material_index = NERO
    spingi(bm, lambda x, y, z: F.labbro(y, z), lambda v: abs(v.co.x) > 0.6 and v.co.z > 0.20 and any(f.material_index == 0 for f in v.link_faces))
    return bm


def apri_abitacolo(bm):
    """Toglie la lamiera sopra l'abitacolo. Ritorna il giro del bordo [(x, y, z)], in ordine."""
    dietro = D["sopra"]["vano"]
    poli = [tuple(p) for p in dietro] + [(-x, y) for x, y in reversed(dietro) if x > 1e-4]
    via = kit.taglia_vista(bm, poli, "sopra", 1, lambda f: c(f).z > 0.70 and -0.6 < c(f).y < 1.0, soglia=0.1, locale=True)
    bmesh.ops.delete(bm, geom=via, context="FACES")
    orlo = [e for e in bm.edges if len(e.link_faces) == 1 and e.verts[0].co.z > 0.6]
    vicini = {}
    for e in orlo:
        for a, b in (tuple(e.verts), tuple(e.verts)[::-1]):
            vicini.setdefault(a, []).append(b)
    v = max(vicini, key=lambda w: (w.co.x, w.co.y))
    out, prima = [v], None
    while True:
        dopo = [w for w in vicini[out[-1]] if w is not prima]
        prima = out[-1]
        if not dopo or dopo[0] is out[0] or len(out) > 600:
            break
        out.append(dopo[0])
    if len(out) != len(vicini):
        print("[aurelio] ATTENZIONE: bordo dell'abitacolo spezzato", len(out), len(vicini))
    return [tuple(w.co) for w in out]


class Appoggio:
    """I pezzi sopra la lamiera intera, divisi per materiale."""

    def __init__(self, liscia):
        self.src = liscia
        self.nero, self.plastica, self.cromo, self.vernice = (bmesh.new() for _ in range(4))
        self.al = BVHTree.FromBMesh(liscia)

    def _posa(self, dove, *a):
        kit.unisci(dove, kit.linea_3d(self.src, *a))

    def filo(self, pts, largo=0.007, su=0.0035, chiusa=False, passo=0.06):
        self._posa(self.nero, pts, largo, su, chiusa, passo)

    def lista(self, pts, largo=0.010, su=0.006, chiusa=False, passo=0.08):
        self._posa(self.cromo, pts, largo, su, chiusa, passo)

    def sopra(self, x, y, h=0.0):
        p, n, _, _ = self.al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return p + n * h

    def fianco(self, y, z):
        return self.al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x

    def fronte(self, x, z, verso=1):
        """La y della lamiera a (x, z) vista da davanti (`verso` = 1) o da dietro (-1)."""
        return self.al.ray_cast(Vector((x, -4 * verso, z)), Vector((0, verso, 0)))[0].y


def volta(bm, verso):
    """Facce nel verso giusto: `verso` = direzione da cui il pezzo si guarda."""
    bm.normal_update()
    if sum(f.normal.dot(Vector(verso)) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.normal_update()
    return bm


def anelli(giri, chiudi=False):
    """Superficie fra giri chiusi di punti, uno dentro l'altro."""
    bm = bmesh.new()
    vv = [[bm.verts.new(p) for p in g] for g in giri]
    n = len(vv[0])
    for a, b in zip(vv, vv[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if chiudi:
        bm.faces.new(vv[-1])
    return bm


# ---- linee e cromature ---------------------------------------------------------------------------------------
def fili(ap):
    so, fi = D["sopra"], D["fianco"]
    cof = [tuple(ap.sopra(x, y)) for x, y in so["cofano"]]
    ap.filo(tutta(cof)[:-1], chiusa=True)
    bau = [tuple(ap.sopra(x, y)) for x, y in so["baule"]]
    giu = [(x, ap.fronte(x, z, -1), z) for x, z in D["dietro"]["baule"] if z < 0.70]
    ap.filo(tutta(bau))
    for s in (1, -1):
        ap.filo(lato([bau[-1]] + giu, s))
        ap.filo(lato([(ap.fianco(y, z), y, z) for y, z in fi["porta"]], s), 0.007, 0.0045, False, 0.034)


def striscia(ap):
    """La doppia lista cromata sotto le porte, tagliata di sbieco ai capi; i tappi del cric."""
    q = D["fianco"]["striscia"]
    z0, z1 = q["z"]
    for s in (1, -1):
        for k, h in ((0.24, 0.022), (0.77, 0.020)):
            z = z0 + (z1 - z0) * k
            a, b = q["y0"][1] + (q["y0"][0] - q["y0"][1]) * k, q["y1"][1] + (q["y1"][0] - q["y1"][1]) * k
            ap.lista([(s * ap.fianco(y, z), y, z) for y in np.linspace(a, b, 9)], h, 0.011, False, 0.4)
        zm = (z0 + z1) / 2
        ap.filo([(s * ap.fianco(y, zm), y, zm) for y in np.linspace(q["y0"][1], q["y1"][0], 9)], 0.012, 0.004, False, 0.4)
        y, z, r = D["fianco"]["tappo"]
        kit.disco(ap.cromo, (s * (ap.fianco(y, z) + 0.004), y, z), (s, 0, 0), r, seg=10, spessore=0.010)
        x, (y0, y1) = D["sopra"]["cerniere"]["x"], D["sopra"]["cerniere"]["y"]             # cerniere del baule
        ap.lista([tuple(ap.sopra(s * x, y)) for y in np.linspace(y0, y1, 5)], 0.013, 0.010)


def presa(ap):
    """La presa d'aria sul cofano: gobba in tinta con la bocca nera davanti."""
    z_su, z_giu = in_(D["fianco"]["presa"]), in_(D["fianco"]["mezzeria"])
    y0, y1 = D["sopra"]["presa"]["y"]
    w = D["sopra"]["presa"]["x"][0]
    prof = [(1.04, 0.0), (1.0, 0.72), (0.93, 0.97), (0.62, 1.0), (0.30, 1.0), (0.0, 1.0)]

    def sez(y, h, k=1.0, giu=0.0):
        m = [(x * w * k, ap.sopra(x * w * k, y).z + max(h, 0.0) * f * k + giu) for x, f in prof]
        return [(-x, y, z) for x, z in m[:-1]] + [(x, y, z) for x, z in reversed(m)]
    ys = np.linspace(y0, y1, 9)
    h = lambda y: max(z_su(y) - z_giu(y), 0.0) if y < Y(340) else 0.0
    giri = [sez(y, h(y) - (0.004 if y == ys[-1] else 0.0)) for y in ys]
    bm = bmesh.new()
    vv = [[bm.verts.new(p) for p in g] for g in giri]
    boc = [[bm.verts.new(p) for p in sez(y0 + dy, h(y0), k, 0.002)] for dy, k in ((-0.003, 0.96), (0.0, 0.86), (0.05, 0.84))]
    for a, b in list(zip(vv, vv[1:])) + [(boc[0], vv[0]), (boc[1], boc[0])]:
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    volta(bm, (0, -0.3, 1))
    kit.unisci(ap.vernice, bm)
    nb = bmesh.new()
    g1, g2 = [[nb.verts.new(p) for p in sez(y0 + dy, h(y0), k, 0.002)] for dy, k in ((0.001, 0.86), (0.05, 0.84))]
    for i in range(len(g1) - 1):
        nb.faces.new((g1[i], g1[i + 1], g2[i + 1], g2[i]))
    nb.faces.new(g2)
    nb.normal_update()
    for f in nb.faces:
        if f.normal.dot(Vector((0, y0, z_giu(y0) + 0.02)) - f.calc_center_median()) < 0:
            f.normal_flip()
    kit.unisci(ap.nero, nb)


def scudo(ap):
    """Lo scudo: cornice cromata che sporge dal muso, fascia di sopra a due gobbe, rete, barra in mezzo."""
    pts = D["fronte"]["scudo"]
    bordo = [(-x, z) for x, z in reversed(pts[1:-1])] + [(x, z) for x, z in pts]
    y_di = in_([(0.27, Y(33)), (0.32, Y(27)), (0.38, Y(23.5)), (0.46, Y(22)), (0.58, Y(22)), (0.66, Y(23.5)), (0.72, Y(27)), (0.76, Y(32)), (0.785, Y(38))])
    cz = 0.53
    k_ = lambda k, d: [(x * k, y_di(z) + d, cz + (z - cz) * (1 - (1 - k) * 0.55)) for x, z in bordo]
    muro = [(x * 1.0, Y(52) if z < 0.72 else y_di(z) + 0.035, z) for x, z in bordo]
    kit.unisci(ap.cromo, volta(anelli([muro, k_(1.0, 0.006), k_(0.985, -0.003), k_(0.93, -0.005), k_(0.90, 0.002), k_(0.89, 0.016)]), (0, -1, 0)))
    t = np.array(sorted((cz + (z - cz) * 0.955, x * 0.915) for x, z in pts[2:])).T
    largo = lambda z: float(np.interp(z, *t))
    zz = np.linspace(t[0][0], 0.738, 13)
    bm = bmesh.new()
    vv = [[bm.verts.new((k * max(largo(z), 0.004), y_di(z) + 0.013, z)) for k in (-1, 0, 1)] for z in zz]
    for a, b in zip(vv, vv[1:]):
        for i in (0, 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    kit.unisci(ap.nero, volta(bm, (0, -1, 0)))
    for z in np.arange(0.305, 0.715, 0.0225):                                                 # rete
        if largo(z) > 0.02:
            kit.scatola(ap.plastica, -largo(z), largo(z), y_di(z) + 0.0075, y_di(z) + 0.012, z - 0.0028, z + 0.0028)
    for x in np.arange(0.022, 0.18, 0.0225):
        zb = next((float(z) for z in np.arange(0.28, 0.75, 0.005) if largo(z) > x), None)
        if zb is None or zb > 0.70:
            continue
        for s in (1, -1):
            fette = [[(s * x + dx, y_di(z) + d, z) for dx, d in ((-0.0028, 0.012), (0.0028, 0.012), (0.0028, 0.007), (-0.0028, 0.007))] for z in np.linspace(zb, 0.722, 5)]
            kit.unisci(ap.plastica, kit.loft(fette))
    fette = [[(dx, y_di(z) + d, z) for dx, d in ((-0.008, 0.012), (0.008, 0.012), (0.006, -0.006), (-0.006, -0.006))] for z in np.linspace(t[0][0] + 0.002, 0.700, 8)]
    kit.unisci(ap.cromo, kit.loft(fette))
    bm = bmesh.new()                                                                          # fascia di sopra: scende in mezzo
    xs = np.linspace(-0.176, 0.176, 13)
    su = in_([(x * 0.96, z - 0.006) for x, z in pts[:5]] + [(-x * 0.96, z - 0.006) for x, z in pts[1:5]])
    giu = in_([(-0.176, 0.690), (-0.150, 0.716), (-0.10, 0.723), (-0.04, 0.721), (0, 0.690), (0.04, 0.721), (0.10, 0.723), (0.150, 0.716), (0.176, 0.690)])
    vv = [[bm.verts.new((x, y_di(z) + d, z)) for z, d in ((giu(x), 0.010), (giu(x) + 0.003, 0.001), ((giu(x) + su(x)) / 2, -0.004), (su(x), 0.0))] for x in xs]
    for a, b in zip(vv, vv[1:]):
        for i in range(3):
            bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    kit.unisci(ap.cromo, volta(bm, (0, -1, 0)))


def ghiera(x, y, z, r0, r1, sporge, dietro, seg=20):
    giri = [[(x + r * math.cos(2 * math.pi * i / seg), y + d, z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
            for r, d in ((r1 * 0.97, dietro), (r1, 0.0), (r1 * 0.985, -sporge * 0.6), ((r0 + r1) / 2, -sporge), (r0, -sporge * 0.25), (r0 * 0.99, 0.004))]
    return volta(anelli(giri), (0, -1, 0))


def luci_davanti(ap, luci):
    f, l = D["fronte"]["faro"], D["fronte"]["lucina"]
    for s in (1, -1):
        y = Y(40.5)
        kit.unisci(ap.cromo, ghiera(s * f["x"], y, f["z"], f["r"], f["ghiera"], 0.026, 0.045))
        kit.luce_tonda(luci["Headlights"], (s * f["x"], y - 0.004, f["z"]), (0, -1, 0), f["r"], FARO, seg=20, spessore=0.01, bombatura=0.024, anelli=3)
        y = ap.fronte(l["x"], l["z"]) - 0.001
        kit.unisci(ap.cromo, ghiera(s * l["x"], y, l["z"], l["r"] * 0.72, l["r"], 0.012, 0.015, 12))
        kit.luce_tonda(luci["Headlights"], (s * l["x"], y - 0.002, l["z"]), (0, -1, 0), l["r"] * 0.74, CHIARO, seg=12, spessore=0.006, bombatura=0.014, anelli=2)


def coda(ap, luci):
    """Fanalini ovali che sporgono, cornice della targa, due scarichi."""
    q = D["dietro"]["fanale"]
    for s in (1, -1):
        p, n, _, _ = ap.al.ray_cast(Vector((s * q["x"], 4, q["z"])), Vector((0, -1, 0)))
        n = Vector((s * 0.22, 0.93, 0.30)).normalized()
        u = Vector((0, 0, 1)).cross(n).normalized()
        w = n.cross(u)
        for dest, giri in ((ap.cromo, ((1.10, -0.02), (1.12, 0.006), (1.0, 0.011), (0.93, 0.006))), (luci["Taillights"], ((0.97, 0.004), (0.90, 0.016), (0.66, 0.027), (0.33, 0.032)))):
            giro = [[tuple(p + n * d + (u * math.cos(t) * q["rx"] + w * math.sin(t) * q["rz"]) * k) for t in np.linspace(0, 2 * math.pi, 15)[:-1]] for k, d in giri]
            b = volta(anelli(giro, dest is not ap.cromo), n)
            if dest is not ap.cromo:
                kit.uv_piano(b, b.faces, u, (0, 0, 1), ROSSO)
            kit.unisci(dest, b)
        x, z, r = (D["dietro"]["scarichi"][k] for k in "xzr")
        (y0, y1), zl = D["fianco"]["scarico"]["y"], D["fianco"]["scarico"]["z"]
        kit.tubo(ap.plastica, (s * x, 0.55, 0.205), (s * x, y0, zl), 0.024, seg=8)
        kit.tubo(ap.cromo, (s * x, y0, zl), (s * x, y1, zl), r - 0.004, seg=12)
        kit.disco(ap.nero, (s * x, y1 + 0.001, zl), (0, 1, 0), r - 0.009, seg=12, spessore=0.002)
    t = D["dietro"]["targa"]
    x, (z0, z1), y = t["x"], t["z"], max(ap.fronte(0.0, z, -1) for z in t["z"]) + 0.012
    g = lambda k, d: [(a * (x - k), y + d, (z0 + z1) / 2 + b * ((z1 - z0) / 2 - k)) for a, b in ((-1, -0.84), (-0.94, -1), (0.94, -1), (1, -0.84), (1, 0.84), (0.94, 1), (-0.94, 1), (-1, 0.84))]
    kit.unisci(ap.cromo, volta(anelli([g(0.002, -0.04), g(0.0, 0.0), g(0.006, 0.008), g(0.014, 0.006), g(0.016, -0.004)]), (0, 1, 0)))
    kit.scatola(ap.nero, -x + 0.012, x - 0.012, y - 0.040, y - 0.002, z0 + 0.012, z1 - 0.012)
    kit.scatola(luci["Numberplate_Rear"], -0.155, 0.155, y - 0.001, y + 0.004, z0 + 0.018, z1 - 0.018)
    kit.scatola(luci["Numberplate_Front"], -0.130, 0.130, Y(33.5), Y(35), 0.196, 0.262)
    kit.scatola(ap.nero, -0.10, 0.10, Y(34.9), Y(50), 0.215, 0.250)


def paraurti(off):
    """Quattro mezzi paraurti cromati: girano sull'angolo e finiscono con una punta piegata in su accanto allo scudo e alla targa."""
    prof = [(-0.030, 0.42), (-0.014, 0.50), (0.004, 0.40), (0.013, 0.16), (0.012, 0.02), (0.006, -0.03), (0.012, -0.08), (0.011, -0.26), (0.002, -0.45), (-0.014, -0.50), (-0.030, -0.42)]
    for k, segno in (("ant", -1), ("post", 1)):
        q = D["paraurti"][k]
        P = np.array(q["via"] + q["punta"], float)
        fine = P[-2] + (P[-1] - P[-2]) * np.array([[0.10], [0.45], [0.86], [1.0]])
        P = np.vstack([P[:-2], P[-2:-1] - (P[-2] - P[-3]) * 0.12, fine])
        n = len(P)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        alto = [0.22, 0.62, 0.88] + [1.0] * (n - 3)
        alto[-4:] = [0.90, 0.72, 0.62, 0.30]
        cromo, nero = bmesh.new(), bmesh.new()
        for s in (1, -1):
            fette = []
            for i, (p, t) in enumerate(zip(P, T)):
                o = np.array((-t[1], t[0], 0.0))
                if i > n - 5:
                    o = np.array((0.15, segno, 0.0))
                o /= np.linalg.norm(o)
                if o[1] * segno + o[0] * 0.5 < 0:
                    o = -o
                u = np.cross(o, t)
                u *= math.copysign(1, u[2]) / np.linalg.norm(u)
                fette.append([(s * w[0], w[1], w[2]) for w in (p + o * (d * min(1.0, alto[i] + 0.15) + (0.021 if segno < 0 else 0.028)) + u * h * q["alto"] * alto[i] for d, h in prof)])
            b = kit.loft(fette)
            b.normal_update()
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            kit.unisci(cromo, b)
            y = sorted((P[-6][1] - segno * 0.02, Y(60) if segno < 0 else Y(1140)))
            kit.scatola(nero, *sorted((s * 0.42, s * 0.46)), *y, P[-6][2] - 0.034, P[-6][2] - 0.014)
        cromo.normal_update()
        kit.uv_scatola(cromo, cromo.faces)
        kit.uv_punto(nero, nero.faces)
        kit.unisci(cromo, nero, 1)
        kit.liscia(off.oggetto("Bumper_Front" if segno < 0 else "Bumper_Rear", cromo, off.m("cromo"), off.m("fessura")), 50)


def parabrezza(off, ap):
    """Vetro avvolgente (dai due lati: l'auto è scoperta), cornice cromata, tergicristalli."""
    base, alto = D["parabrezza"]["base"], D["parabrezza"]["alto"]

    def a_passi(pts, n):
        q = np.array(pts, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        u = np.linspace(0, d[-1], n)
        return np.stack([np.interp(u, d, q[:, k]) for k in range(3)], 1)
    A, B = a_passi(base, 12), a_passi(alto, 12)
    for i, p in enumerate(A):                                                                 # la base sta sulla lamiera
        A[i][2] = ap.sopra(p[0], p[1]).z + 0.004
    B[-1] = A[-1] + np.array((0, 0.004, 0.006))
    bm = bmesh.new()
    righe = []
    for t in (0.0, 0.33, 0.67, 1.0):
        r = A + (B - A) * t
        r[:, 1] -= 0.045 * t * (1 - t) * np.linspace(1, 0, 12)
        righe.append([tuple(p) for p in r])
    vetro = lambda su: [[bm.verts.new((x, y + su, z)) for x, y, z in tutta(r)] for r in righe]
    for verso, su in ((1, 0.0), (-1, 0.003)):
        vv = vetro(su)
        for a, b in zip(vv, vv[1:]):
            for i in range(len(a) - 1):
                f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
                f.normal_update()
                if f.normal.y * verso > 0 or (abs(f.normal.y) < 1e-3 and f.normal.x * f.calc_center_median().x * verso < 0):
                    f.normal_flip()
    bm.normal_update()
    kit.uv_punto(bm, bm.faces, (0.5, 0.5))
    off.oggetto("Windshield", bm, off.m("vetro"))
    giro = [Vector(p) for p in tutta([tuple(p) for p in B])]
    for r, linea in ((0.0085, giro), (0.0075, [Vector(p) for p in tutta([tuple(p) for p in A])])):
        fette = []
        for i, p in enumerate(linea):
            t = (linea[min(i + 1, len(linea) - 1)] - linea[max(i - 1, 0)]).normalized()
            u = t.cross(Vector((0, 1, 0))).normalized()
            w = t.cross(u)
            fette.append([tuple(p + u * math.cos(a) * r + w * math.sin(a) * r * 1.3) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
        b = kit.loft(fette)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        kit.unisci(ap.cromo, b)
    q = lambda x, t, d: Vector([float(np.interp(abs(x), A[:, 0] + (B[:, 0] - A[:, 0]) * t, (A + (B - A) * t)[:, k])) for k in range(3)]) * 1 + Vector((0, -d, 0))
    for perno, capo in ((0.31, 0.03), (-0.20, -0.47)):                                        # tergicristalli
        P0 = ap.sopra(perno, Y(389 if abs(perno) > 0.25 else 387), 0.006)
        punti = []
        for x, t in ((perno, 0.13), ((perno + capo) / 2, 0.15), (capo, 0.14)):
            p = q(x, t, 0.014)
            p.x = x
            punti.append(p)
        kit.tubo(ap.cromo, P0 - Vector((0, 0, 0.012)), P0 + Vector((0, 0, 0.012)), 0.011, seg=8)
        kit.tubo(ap.cromo, P0 + Vector((0, 0, 0.010)), punti[1], 0.005, seg=5)
        for a, b in zip(punti, punti[1:]):
            kit.tubo(ap.nero, a, b, 0.005, seg=4)


def specchio(ap):
    q = D["specchio"]
    x, y, z, r = q["x"], q["y"], q["z"], q["r"]
    b = ap.sopra(*q["base"])
    kit.disco(ap.cromo, tuple(b + Vector((0, 0, 0.010))), (0, 0, 1), 0.020, seg=10, spessore=0.016)
    kit.tubo(ap.cromo, tuple(b), (x - 0.006, y - 0.010, z - r * 0.8), 0.0075, seg=6)
    giri = [[(x + k * r * math.cos(t), y + d, z + k * r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]] for k, d in ((0.88, 0.006), (1.0, 0.004), (1.0, -0.004), (0.80, -0.018), (0.40, -0.026))]
    bm = kit.loft(giri)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit.unisci(ap.cromo, bm)
    f = ap.plastica.faces.new([ap.plastica.verts.new((x + 0.84 * r * math.cos(t), y + 0.0075, z + 0.84 * r * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 15)[:-1]])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()


# ---- abitacolo -----------------------------------------------------------------------------------------------
def texture_abitacolo():
    """128 px disegnati qui: cuoio liscio, cuoio a cannelloni, moquette, legno, strumento, grigio."""
    n = 128
    rnd = np.random.default_rng(507)
    a = np.zeros((n, n, 3))
    h = n // 2
    g = lambda r, k, q: rnd.normal(0, q, (r, k, 1))
    pelle = np.array((0.62, 0.37, 0.20))
    a[h:, :h] = pelle * (1 + g(h, h, 0.035))
    canne = 0.5 + 0.5 * np.abs(np.sin(np.arange(h) / h * math.pi * 8)) ** 0.5
    a[h:, h:] = pelle * (0.50 + 0.52 * canne)[None, :, None] * (1 + g(h, h, 0.03))
    a[:h, :h] = np.array((0.115, 0.105, 0.10)) * (1 + g(h, h, 0.16))
    vena = 1 + 0.16 * np.sin(np.arange(h // 2) * 0.9)[:, None, None]
    a[h // 2:h, h:h + h // 2] = np.array((0.50, 0.24, 0.10)) * vena * (1 + g(h // 2, h // 2, 0.04))
    yy, xx = np.mgrid[0:h // 2, 0:h // 2] - (h // 4 - 0.5)
    r, t = np.hypot(xx, yy), np.arctan2(yy, xx)
    q = np.full((h // 2, h // 2, 3), 0.035)
    q[(r > 13.6)] = 0.72
    q[(r > 9.8) & (r < 12.6) & (np.abs(((t / math.pi * 6) + 0.5) % 1 - 0.5) < 0.16) & ~((yy < 0) & (np.abs(xx) < 7))] = 0.88
    q[(np.abs(xx * 0.8 - yy * 0.6) < 0.9) & (r < 10) & (xx * 0.6 + yy * 0.8 > -2)] = (0.85, 0.20, 0.10)
    a[h // 2:h, h + h // 2:] = q
    a[:h // 2, h:] = 0.20 * (1 + g(h // 2, h, 0.05))
    im = bpy.data.images.new("aurelio_abitacolo", n, n)
    im.pixels = np.concatenate([np.clip(a, 0, 1), np.ones((n, n, 1))], 2).astype(np.float32).ravel().tolist()
    im.pack()
    m = bpy.data.materials.new("lancetta_aurelio_Interior")
    m.use_nodes = True
    nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.image = im
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.7
    m.node_tree.links.new(nodo.outputs["Color"], b.inputs["Base Color"])
    return m


def uv_zona(bm, facce, rett, metro=0.9):
    """UV a scatola dentro un ritaglio della texture dell'abitacolo (ripiegate: la zona non si ripete da sola)."""
    uv = bm.loops.layers.uv.verify()
    x0, y0, x1, y1 = rett
    for f in facce:
        n = f.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        a, b = [k for k in range(3) if k != ax]
        m = f.calc_center_median()
        for l in f.loops:
            p = l.vert.co
            u, v = ((p[k] - m[k]) * metro + 0.5 for k in (a, b))
            l[uv].uv = (x0 + (x1 - x0) * min(1.0, max(0.0, u)), y0 + (y1 - y0) * min(1.0, max(0.0, v)))


def cuscino(profilo, x0, x1, r=0.035):
    """Imbottitura: profilo (y, z) steso da x0 a x1, coi capi arrotondati."""
    q = np.array(profilo, float)
    m = q.mean(0)
    mis = np.abs(q - m).max(0)
    fette = []
    for x, d in ((x0, r), (x0 + r * 0.35, r * 0.35), (x0 + r, 0.0), (x1 - r, 0.0), (x1 - r * 0.35, r * 0.35), (x1, r)):
        fette.append([(x, *(m + (p - m) * (1 - d / mis))) for p in q])
    bm = kit.loft(fette)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    return bm


def abitacolo(off, ap, orlo):
    """Vasca, sedili, plancia in tinta con gli strumenti, volante di legno, leva, tunnel."""
    mat = texture_abitacolo()
    parti = {k: bmesh.new() for k in ("pelle", "canne", "tappeto", "legno", "orologio", "grigio")}
    # vasca: dal bordo in giù, coi fianchi verso il centro; davanti la chiude la plancia
    giro = [Vector(p) for p in orlo]
    cy = 0.22

    def giu(p, z, dentro, y1=1.0, k=1.0):
        x = math.copysign(max(abs(p.x) - dentro, 0.0), p.x) * k if abs(p.x) > 1e-6 else 0.0
        return Vector((x, min(y1, p.y + dentro * max(-1.0, min(1.0, (cy - p.y) / 0.3))), z))
    livelli = [list(giro), [giu(p, p.z - 0.016, 0.010) for p in giro], [giu(p, p.z - 0.05, 0.030) for p in giro],
               [giu(p, 0.27, 0.030, 0.640, FIANCO / 0.6073) for p in giro]]                   # sotto si allarga: lì il pannello è della porta
    b = anelli(livelli)
    b.faces.ensure_lookup_table()
    b.normal_update()
    centro = Vector((0, cy, 0.7))
    for f in b.faces:
        if f.normal.dot(centro - f.calc_center_median()) < 0:
            f.normal_flip()
    n = len(giro)
    via = [f for i, f in enumerate(b.faces) if max(giro[i % n].y, giro[(i + 1) % n].y) < Y(500)]      # lì c'è la plancia
    bmesh.ops.delete(b, geom=via, context="FACES")
    kit.unisci(parti["pelle"], b)
    b = bmesh.new()                                                                           # pavimento, vano dei piedi, tunnel
    y0, y1, w = -0.69, 0.645, FIANCO
    quad = lambda *p: b.faces.new([b.verts.new(q) for q in p])
    quad((-w, y0, 0.272), (w, y0, 0.272), (w, y1, 0.272), (-w, y1, 0.272))
    quad((-w, y0, 0.27), (w, y0, 0.27), (w, y0, 0.68), (-w, y0, 0.68))
    for s in (1, -1):
        quad((s * w, y0, 0.27), (s * w, Y(525), 0.27), (s * w, Y(525), 0.76), (s * w, Y(470), 0.76), (s * w, y0, 0.68))
    quad((-w, y0, 0.68), (w, y0, 0.68), (w, Y(470), 0.70), (-w, Y(470), 0.70))
    b.normal_update()
    for f in b.faces:
        if f.normal.dot(Vector((0, -0.1, 0.5)) - f.calc_center_median()) < 0:
            f.normal_flip()
    kit.scatola(b, -0.036, 0.036, y0, y1 - 0.01, 0.27, 0.355, smusso=0.012)
    for s in (1, -1):
        kit.scatola(b, *sorted((s * 0.10, s * 0.50)), -0.60, -0.10, 0.273, 0.281)
    kit.unisci(parti["tappeto"], b)
    # sedili
    q = D["sedili"]
    (x0, x1), (sy0, sy1), top = q["x"], q["y"], q["alto"]
    for s in (1, -1):
        a, z = sorted((s * x0, s * x1))
        kit.unisci(parti["pelle"], cuscino([(sy0, 0.35), (sy0 + 0.02, 0.455), (sy0 + 0.09, 0.485), (0.33, 0.455), (0.42, 0.44), (0.42, 0.29), (sy0 + 0.03, 0.29)], a, z))
        kit.unisci(parti["pelle"], cuscino([(0.36, 0.40), (0.375, 0.56), (0.462, 0.80), (0.50, 0.895), (0.535, top), (0.60, top - 0.004), (0.622, top - 0.03), (0.61, 0.75), (0.56, 0.45), (0.53, 0.33), (0.42, 0.33)], a, z))
        c0, c1 = a + 0.10, z - 0.10
        for pr in ([(sy0 + 0.11, 0.488), (0.33, 0.462)], [(0.379, 0.55), (0.452, 0.752)]):   # i cannelloni in mezzo
            b = bmesh.new()
            d = (0, 0.007) if pr[0][1] < 0.5 else (-0.008, 0.003)
            m = [[(x, y + d[0] * k, h + d[1] * k) for x, k in ((c0, -0.3), (c0 + 0.008, 1), (c1 - 0.008, 1), (c1, -0.3))] for y, h in pr]
            vv = [[b.verts.new(p) for p in r] for r in m]
            fs = [b.faces.new((vv[0][i], vv[0][i + 1], vv[1][i + 1], vv[1][i])) for i in range(3)]
            volta(b, (0, -0.4, 1))
            uv = b.loops.layers.uv.verify()
            for f in fs:
                for l in f.loops:
                    t = (l.vert.co.x - c0) / (c1 - c0)
                    k = 0.0 if abs(l.vert.co.y - m[0][0][1]) < abs(l.vert.co.y - m[1][0][1]) else 1.0
                    l[uv].uv = (CANNE[0] + (CANNE[2] - CANNE[0]) * t, CANNE[1] + (CANNE[3] - CANNE[1]) * k)
            kit.unisci(parti["canne"], b)
    # plancia in tinta: scende dal bordo, con la gobba degli strumenti
    fronte = sorted([p for p in giro if p.y < Y(500)], key=lambda p: p.x)
    n = len(fronte)
    file_ = [[(p.x * 0.999, p.y - 0.001, p.z - 0.0006) for p in fronte], [(p.x, p.y + 0.012, p.z - 0.010) for p in fronte], [(p.x * 0.995, p.y + 0.016, p.z - 0.035) for p in fronte],
             [(p.x * 0.97, p.y - 0.010, 0.735) for p in fronte], [(p.x * 0.96, p.y - 0.030, 0.700) for p in fronte], [(p.x * 0.95, p.y - 0.07, 0.700) for p in fronte]]
    b = bmesh.new()
    vv = [[b.verts.new(p) for p in r] for r in file_]
    for r0, r1 in zip(vv, vv[1:]):
        for i in range(n - 1):
            b.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    kit.unisci(ap.vernice, volta(b, (0, 1, 0)))
    vol = D["volante"]
    fette = []
    for py, k in ((424, 0.06), (434, 0.55), (446, 0.82), (460, 0.96), (481, 1.0)):
        base = ap.sopra(vol["x"], Y(py)).z
        fette.append([(vol["x"] + 0.108 * k ** 0.6 * math.cos(t), Y(py), ap.sopra(vol["x"] + 0.108 * k ** 0.6 * math.cos(t), Y(py)).z - 0.004 + (0.952 - base) * k * math.sin(t)) for t in np.linspace(0, math.pi, 9)])
    b = bmesh.new()
    vv = [[b.verts.new(p) for p in r] for r in fette]
    for r0, r1 in zip(vv, vv[1:]):
        for i in range(8):
            b.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    kit.unisci(ap.vernice, volta(b, (0, 0, 1)))
    b = bmesh.new()                                                                           # la faccia della gobba: strumenti
    b.faces.new([b.verts.new((x, y - 0.006, z)) for x, y, z in fette[-1]])
    kit.unisci(ap.plastica, volta(b, (0, 1, 0)))

    def quadrante(x, y, z, r, inc=0.12):
        v_ = Vector((0, 1, inc)).normalized()
        b = bmesh.new()
        kit.disco(b, (x, y, z), v_, r, seg=14, spessore=0.014)
        b.normal_update()
        kit.uv_punto(b, b.faces, (0.60, 0.12))
        kit.uv_piano(b, [f for f in b.faces if f.normal.dot(v_) > 0.9], (-1, 0, 0), (0, 0, 1), OROLOGIO)
        kit.unisci(parti["orologio"], b)
    yq = min(p.y for p in fronte)
    quadrante(vol["x"] - 0.052, yq + 0.022, 0.850, 0.046)
    quadrante(vol["x"] + 0.052, yq + 0.024, 0.850, 0.046)
    quadrante(0.10, yq + 0.016, 0.830, 0.028)
    for x in (0.02, -0.03, -0.08):
        kit.tubo(ap.cromo, (x, yq, 0.80), (x, yq + 0.030, 0.80), 0.009, seg=8)
    # volante: corona di legno, tre razze cromate
    ce = Vector((vol["x"], vol["y"], vol["z"]))
    u = Vector((1, 0, 0))
    w = Vector((0, -vol["dy"], math.sqrt(vol["r"] ** 2 - vol["dy"] ** 2))).normalized()
    asse = u.cross(w)
    if asse.y < 0:
        asse = -asse
    giri = []
    for t in np.linspace(0, 2 * math.pi, 25)[:-1]:
        r = u * math.cos(t) + w * math.sin(t)
        giri.append([ce + r * (vol["r"] - 0.010 + 0.011 * math.cos(a)) + asse * 0.011 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
    b = bmesh.new()
    vv = [[b.verts.new(p) for p in g] for g in giri]
    for i in range(24):
        for k in range(6):
            b.faces.new((vv[i][k], vv[(i + 1) % 24][k], vv[(i + 1) % 24][(k + 1) % 6], vv[i][(k + 1) % 6]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    kit.unisci(parti["legno"], b)
    for t in (0.0, math.pi, -math.pi / 2):
        r = u * math.cos(t) + w * math.sin(t)
        kit.tubo(ap.cromo, ce + r * 0.03 - asse * 0.012, ce + r * (vol["r"] - 0.012), 0.0075, seg=5, r2=0.006)
    kit.disco(ap.cromo, ce + asse * 0.004, asse, 0.036, seg=12, spessore=0.030)
    kit.tubo(parti["grigio"], ce - asse * 0.01, ce - asse * 0.30, 0.020, seg=8)
    kit.tubo(ap.cromo, (0.012, Y(518), 0.35), (0.040, Y(508), 0.53), 0.008, seg=6)           # leva del cambio
    kit.tubo(ap.cromo, (0.040, Y(508), 0.53), (0.082, Y(498), 0.63), 0.007, seg=6)
    kit.unisci(parti["grigio"], kit.loft([[(0.084 + r * math.cos(t), Y(497.5) + r * math.sin(t), 0.63 + h) for t in np.linspace(0, 2 * math.pi, 9)[:-1]] for r, h in ((0.010, -0.012), (0.021, 0.004), (0.020, 0.018), (0.009, 0.029))]))
    x, y, z = 0.0, Y(441), 1.010                                                              # specchietto interno, sul piantone
    kit.scatola(ap.cromo, x - 0.060, x + 0.060, y - 0.010, y, z - 0.021, z + 0.021, smusso=0.006)
    kit.tubo(ap.cromo, tuple(ap.sopra(x, y - 0.012)), (x, y - 0.006, z - 0.015), 0.005, seg=5)
    tutto = bmesh.new()
    for k, rett in (("pelle", PELLE), ("tappeto", TAPPETO), ("legno", LEGNO), ("grigio", GRIGIO), ("canne", None), ("orologio", None)):
        b = parti[k]
        b.normal_update()
        if rett:
            uv_zona(b, b.faces, rett)
        kit.unisci(tutto, b)
    kit.liscia(off.oggetto("Interior", tutto, mat), 40)


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("lancetta_aurelio")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano luci, fili e cromature
    bm = passaruota(bm)
    orlo = apri_abitacolo(bm)
    bm.normal_update()
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.2)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    print("[aurelio] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 40, pesata=True)
    if "orlo" in kit.argomenti():
        print("[aurelio] filo della porta:", [tuple(round(q, 3) for q in p) for p in sorted((p for p in orlo if p[0] > 0.5), key=lambda p: p[1])])
    ruote(off)
    if not BLOCCO:
        paraurti(off)
        fili(ap)
        striscia(ap)
        presa(ap)
        scudo(ap)
        luci_davanti(ap, luci)
        coda(ap, luci)
        parabrezza(off, ap)
        specchio(ap)
        abitacolo(off, ap, orlo)
        for b in (ap.nero, ap.plastica, ap.cromo, ap.vernice):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.uv_scatola(ap.cromo, ap.cromo.faces)
        kit.uv_scatola(ap.vernice, ap.vernice.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto")), 40)
        kit.liscia(off.oggetto("Body_Chrome", ap.cromo, off.m("cromo")), 50)
        kit.liscia(off.oggetto("Body_Scoop", ap.vernice, off.m("corpo")), 40)
        r = D["ruote"]
        kit.sottoscocca(off, Y(80), Y(1120), lambda y: 0.55, lambda y: 0.225 if y < 0.9 else 0.258,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="dietro", scarico=1, luce=0.165)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
