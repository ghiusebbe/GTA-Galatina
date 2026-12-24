"""Ricetta: Fiet Seicentu, utilitaria italiana del 1998 a tre porte (veicolo 408 del gioco), fatta da zero coi riferimenti
trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 4639 "1998 Fiat Seicento SX Hatchback", Creative Commons, 1167x733 px, quattro viste
  alla stessa scala (216,5 px/m), ingrandito 4 volte. Letto con Tools/tavola_disegno.py (calibrazione in
  fiet_seicento_tavola.json): linee e misure in fiet_seicento_disegno.json.
- scheda tecnica (de.wikipedia.org "Fiat Seicento", auto-data.net "Seicento (187) 1.1", aperte e lette): lunghezza 3,337
  (3,335), larghezza 1,508 (1,510), altezza 1,445 (1,450), passo 2,20, carreggiate 1,275, gomme 145/70 R13, motore davanti
  di traverso, trazione davanti.
- foto per quello che il disegno non dice (frecce arancio, fanali rossi, fasce nere, tappo tondo del serbatoio a destra,
  antenna): una di Wikimedia Commons (CC0) e cinque di auto-data.net, guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_seicento_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, presa d'aria, targa) e i pezzi
appoggiati alla lamiera: fari, fanali, fili delle porte, fasce. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_seicento.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_seicento.py                 zip in Modelli/veicoli_esterni/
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
import fiet_seicento_forma as F              # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, guarnizioni), plastica grigio scura
CRISTALLO = 5                                # provvisorio: zona del parabrezza, prima dei tagli
CERCHIO = "Wheel_OEM6HoleB"                   # sei finestre a mezzaluna vicino al bordo, come il copricerchio del disegno
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.42) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo(list(q) + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
VETRO_FARO = LUCE(1075, 1498, 1445, 1592)    # faro con la parabola tonda dalla parte della targa
ROSSO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(1095, 890, 1180, 950)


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
        m = 0
        if zona == "sotto" and i == 0 and ys[j] < 1.0:
            m = PLASTICA                                                    # labbro sotto il paraurti davanti e soglie
        elif zona == "sopra" and i >= 4 and -0.92 < ys[j] < -0.18:
            m = CRISTALLO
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
        print("[seicento] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def finestre(off, bm):
    """Guarnizioni scure larghe attorno ai vetri, poi i vetri: parabrezza, porte, quarto dietro la porta, lunotto."""
    for s in (1, -1):
        fianco = lambda f, s=s: f.material_index == 0 and c(f).x * s > 0.3 and c(f).z > 0.85 and f.normal.x * s > 0.4
        for k in ("guarn_porta", "guarn_quarto"):
            for f in kit.taglia_vista(bm, inviluppo(P[k]), "fianco", s, fianco, convesso=True):
                f.material_index = NERO
    pb = [(x, y) for x, y, _ in L["parabrezza"]]
    for f in kit.taglia_vista(bm, doppio(pb), "sopra", 1, lambda f: c(f).z > 0.93 and c(f).y < -0.1, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in kit.taglia_vista(bm, doppio(D["dietro"]["guarn_lunotto"]), "dietro", 1, lambda f: c(f).y > 1.28 and c(f).z > 0.75, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio([(x, z) for x, _, z in L["parabrezza_vetro"]]), "fronte", 1,
              lambda f: nero(f) and -1.0 < c(f).y < -0.1 and c(f).z > 0.9 and f.normal.y < -0.1),
             ("Glass_Rear", doppio(D["dietro"]["vetro_lunotto"]), "dietro", 1, lambda f: nero(f) and c(f).y > 1.28 and c(f).z > 0.75)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.3 and c(f).z > 0.85 and f.normal.x * s > 0.4
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta"]), "fianco", s, lambda f, g=fianco: g(f) and c(f).y < 0.45),
                  (f"Glass_Quarter_{lt}", inviluppo(P["vetro_quarto"]), "fianco", s, lambda f, g=fianco: g(f) and c(f).y > 0.45)]
    kit.apri_vetri(off, bm, prove, convesso=True)


PRESA_GIU = [(0.0, 0.303), (0.35, 0.304), (0.48, 0.314), (0.575, 0.333), (0.603, 0.352), (0.598, 0.375), (0.575, 0.398), (0.0, 0.398)]
PRESA_SU = [(0.290, 0.432), (0.300, 0.468), (0.316, 0.480), (0.580, 0.480), (0.590, 0.470), (0.590, 0.432)]
VANO_TARGA = [(0.0, 0.486), (0.262, 0.486), (0.274, 0.478), (0.281, 0.365), (0.272, 0.355), (0.0, 0.355)]


def tagli(bm):
    """Muso: la presa d'aria bassa e le due alte di fianco alla targa. Coda: vano della targa."""
    davanti = lambda f: c(f).y < -1.4 and f.normal.y < -0.3
    kit.incavo_vista(bm, doppio(PRESA_GIU), "fronte", fondo=0.045, bordo=0.004, scelta=davanti, convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in PRESA_SU]), "fronte", fondo=0.040, bordo=0.004, scelta=davanti, convesso=True)
    kit.incavo_vista(bm, doppio(VANO_TARGA), "dietro", fondo=0.022, bordo=0.010, materiale=None,
                     scelta=lambda f: c(f).y > 1.3 and f.normal.y > 0.3 and f.material_index == 0, convesso=True)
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
    """Bordo della porta (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, gronda."""
    return L["porta_ant"] + L["porta_giu"] + L["porta_post"] + [p for p in reversed(L["gronda"]) if -0.65 < p[1] < 0.42]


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
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta(), s), 0.007), 0.007, 0.0042, True, 0.034)
        ap.filo(lato(L["parafango_su"], s), 0.006)
        ap.filo(rada(lato(L["canalino"], s)), 0.012, 0.003, passo=0.10)                    # canalino sul tetto
        ap.filo(rada(lato(L["portellone"] + [(0.690, 1.391, 0.64)], s)), 0.008, passo=0.10)
        ap.filo(rada(lato(L["paraurti_ant_su"], s)), 0.007, passo=0.10)
        ap.filo(rada(lato(L["paraurti_post_su"], s)), 0.007, passo=0.10)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.008, passo=0.10)
    ap.filo(rada(tutta(L["cofano_dietro"])), 0.008, passo=0.10)
    ap.filo(rada(tutta(L["portellone_giu"])), 0.008, passo=0.10)
    ap.filo(rada(tutta(L["portellone_su"])), 0.008, passo=0.10)
    t = {"y": 0.985, "z": 0.735, "r": 0.075}                                 # sportellino del serbatoio, solo a destra (foto)
    giro = [(t["y"] + t["r"] * math.cos(a), t["z"] + t["r"] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)[:-1]]
    ap.filo([(-F.x_fianco(y, z), y, z) for y, z in giro], 0.006, 0.002, True)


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
                           ((-0.026, -0.003), (-0.010, 0.0085), (0.004, 0.0095), (0.018, -0.003))])
        for a, b in zip(anelli, anelli[1:]):
            va, vb = [ap.tinta.verts.new(v) for v in a], [ap.tinta.verts.new(v) for v in b]
            for j in range(3):
                f = ap.tinta.faces.new((va[j], va[j + 1], vb[j + 1], vb[j]))
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
    bmesh.ops.remove_doubles(ap.tinta, verts=ap.tinta.verts[:], dist=1e-6)


def fasce(ap):
    """Fasce nere: paraurti davanti e dietro, modanature sulle porte."""
    f0, f1 = D["fronte"]["fascia"], D["dietro"]["fascia"]
    for fa, colpo in ((f0, ap.davanti), (f1, ap.dietro)):
        z0, z1, xm = fa["z"][0], fa["z"][1], fa["x"] - 0.022
        xs = xm * np.sin(np.linspace(-1, 1, 23) * math.pi / 2)
        stretta = lambda x: 0.5 * (z1 - z0) * (1 - max(0.0, (abs(x) / xm - 0.80) / 0.20) ** 2.5 * 0.62)       # le punte si chiudono tonde
        zm = (z0 + z1) / 2
        n, _ = kit.nastro_3d(ap.src, [colpo(float(x), zm - stretta(x)) for x in xs], [colpo(float(x), zm + stretta(x)) for x in xs], 30, 2, 0.007)
        kit.unisci(ap.plastica, n)
    (ya, yb), (z0, z1) = P["modanatura"]["y"], P["modanatura"]["z"]
    ys = [ya, ya + 0.012, ya + 0.04, ya + 0.09] + list(np.linspace(-0.45, 0.45, 13)) + [yb - 0.09, yb - 0.04, yb - 0.012, yb]
    mezzo = lambda y: 0.5 * (z1 - z0) * (1 - max(0.0, 1 - min(y - ya, yb - y) / 0.075) ** 2.6 * 0.80)
    for s in (1, -1):
        righe = [[(s * F.x_fianco(y, (z0 + z1) / 2 + k * mezzo(y)), y, (z0 + z1) / 2 + k * mezzo(y)) for y in ys] for k in (-1, 1)]
        n, _ = kit.nastro_3d(ap.src, righe[0], righe[1], 30, 2, 0.010)
        kit.unisci(ap.plastica, n)


def fari(ap, luci):
    """Faro tondeggiante con la freccia arancio nell'angolo esterno, e la frecciatina sul parafango."""
    fr = P["freccia_lato"]
    su, giu = [Vector(p) for p in L["faro_su"]], [Vector(p) for p in L["faro_giu"]]
    div = [Vector(p) for p in L["faro_freccia"]]                             # riga fra vetro e freccia, dall'alto in basso
    taglia_su = lambda x: su[0].lerp(su[0], 0) if x <= su[0].x else next((a.lerp(b, (x - a.x) / (b.x - a.x)) for a, b in zip(su, su[1:]) if a.x <= x <= b.x), su[8])
    taglia_giu = lambda x: next((a.lerp(b, (x - a.x) / (b.x - a.x)) for a, b in zip(giu, giu[1:]) if a.x <= x <= b.x), giu[-1])
    for s in (1, -1):
        ts = np.linspace(0, 1, 15) ** 1.25
        a = [tuple(taglia_giu(0.3255 + (0.549 - 0.3255) * t)) for t in ts]
        b = [tuple(taglia_su(0.3255 + (0.594 - 0.3255) * t)) for t in ts]
        n, _ = kit.nastro_3d(ap.src, lato(a, s), lato(b, s), 16, 6, 0.007, VETRO_FARO)
        kit.unisci(luci["Headlights"], n)
        esterno = [tuple(p) for p in su[8:]][::-1]                           # dal basso (0.645, 0.655) in su fino al cofano
        basso = [tuple(taglia_giu(x)) for x in (0.552, 0.575, 0.60, 0.625)]
        fuori = basso + esterno[:-1] + [(0.600, -1.4955, 0.742)]
        interno = [tuple(p) for p in div[::-1]]
        interno[0] = (0.551, -1.598, 0.607)
        n, _ = kit.nastro_3d(ap.src, lato(interno, s), lato(fuori, s), 14, 4, 0.007, ARANCIO)
        kit.unisci(luci["Headlights"], n)
        giro = [tuple(p) for p in giu] + [tuple(p) for p in su[::-1][1:-1]]
        ap.filo(lato(giro, s), 0.013, 0.008, True, 0.035)
        ap.filo(lato([tuple(p) for p in div], s), 0.009, 0.0105)
        r, y0, z0 = fr["r"], fr["y"], fr["z"]
        ovale = lambda k: [(s * F.x_fianco(y0 + r * t, z0 + k * r * math.sqrt(max(0.0, 1 - t * t))), y0 + r * t, z0 + k * r * math.sqrt(max(0.0, 1 - t * t)))
                           for t in (-1, -0.8, -0.4, 0, 0.4, 0.8, 1)]
        n, _ = kit.nastro_3d(ap.src, ovale(-1), ovale(1), 6, 2, 0.007, ARANCIO)
        kit.unisci(luci["Headlights"], n)


def fanali(ap, luci):
    """Fanali bassi rossi a mandorla, con tre gemme più chiare dentro, che girano sul fianco."""
    su, giu = L["fanale_su"], L["fanale_giu"]
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(giu, s), lato(su, s), 18, 4, 0.007, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.filo(lato(giu + su[::-1], s), 0.010, 0.008, True, 0.04)
        for x0, z0, x1, z1, rett in ((0.31, 0.606, 0.415, 0.668, kit.rett_luce("fanale_rosso_tondo")), (0.43, 0.600, 0.545, 0.668, kit.rett_luce("fanale_rosso_tondo")),
                                     (0.555, 0.604, 0.655, 0.670, kit.rett_luce("fanale_rosso_tondo"))):
            cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
            gr = [(cx + rx * t, cz + rz * 0.35 * t, rz * 0.86 * math.sqrt(max(0.0, 1 - t * t))) for t in (-0.98, -0.8, -0.5, 0, 0.5, 0.8, 0.98)]
            n, _ = kit.nastro_3d(ap.src, [ap.dietro(s * x, z - h) for x, z, h in gr], [ap.dietro(s * x, z + h) for x, z, h in gr], 8, 2, 0.0115, rett)
            kit.unisci(luci["Taillights"], n)


def griglia(ap):
    """Traverse in tinta e montantini scuri delle prese d'aria."""
    for z0, z1, xm, y in ((0.340, 0.361, 0.590, None),):
        xs = np.linspace(-xm, xm, 21)
        anelli = []
        for x in xs:
            yb = ap.davanti(float(x), (z0 + z1) / 2)[1]
            k = 1.0 if abs(x) < xm * 0.97 else 0.55
            zc, h = (z0 + z1) / 2, (z1 - z0) / 2 * k
            anelli.append([(float(x), yb + a, zc + b * h) for a, b in ((0.035, 1.0), (0.004, 1.0), (-0.002, 0.3), (-0.002, -0.3), (0.004, -1.0), (0.035, -1.0))])
        kit.unisci(ap.tinta, kit.loft(anelli))
    for x in (0.068, 0.255, 0.472):
        for s in (1, -1):
            for z0, z1 in ((0.305, 0.396),) + (((0.434, 0.478),) if x > 0.3 else ()):
                y = ap.davanti(s * x, (z0 + z1) / 2)[1]
                kit.scatola(ap.plastica, s * x - 0.008, s * x + 0.008, y + 0.014, y + 0.040, z0, z1)


def maniglie(ap):
    """Conca scura della maniglia, barra e serratura."""
    m = P["maniglia"]
    (y0, y1), (z0, z1) = m["y"], m["z"]
    for s in (1, -1):
        d = kit.decalco(ap.src, kit.riquadro(y0 + 0.006, z0 + 0.004, y1 - 0.006, z1 - 0.004, 0.034, 4), "fianco", s, scostamento=0.002, anelli=1)
        if d:
            kit.unisci(ap.nero, d[0])
        anelli = []
        for t, k in ((0.0, 0.40), (0.05, 0.85), (0.16, 1.0), (0.84, 1.0), (0.95, 0.85), (1.0, 0.40)):
            y, zm, h = y0 + (y1 - y0) * t, 0.837, 0.025 * k
            x = F.x_fianco(y, zm)
            anelli.append([(s * (x + a), y, zm + b * h) for a, b in ((0.002, -0.9), (0.016, -1.0), (0.022, -0.3), (0.019, 0.6), (0.010, 1.0), (0.002, 0.9))])
        kit.unisci(ap.plastica, kit.loft(anelli))
        y, z, r = m["serratura"]
        x = F.x_fianco(y, z)
        kit.disco(ap.nero, (s * (x + 0.004), y, z), (s, 0, 0.1), r * 0.8, seg=10, spessore=0.012)


def accessori(ap):
    """Specchietti, tergicristalli, sfoghi sotto il parabrezza, spruzzino, antenna."""
    specchi = bmesh.new()
    bm = ap.plastica
    for s in (1, -1):
        faccia = [(0.722, 0.930), (0.76, 0.920), (0.81, 0.918), (0.85, 0.928), (0.873, 0.948), (0.876, 0.970), (0.862, 0.995), (0.83, 1.010), (0.79, 1.013), (0.75, 1.005), (0.722, 0.985)]
        cx, cz = 0.795, 0.966
        fette = [(-0.488, 0.0, 0.95), (-0.496, 0.0, 1.0), (-0.530, 0.0, 0.98), (-0.565, -0.005, 0.86), (-0.592, -0.014, 0.64), (-0.606, -0.024, 0.36)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.84), -0.4865, cz + (z - cz) * 0.80)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.575, 0.925), (-0.480, 0.922), (-0.470, 0.955), (-0.485, 0.995), (-0.535, 0.985)]                      # braccio, nell'angolo del vetro
        fuori = [(-0.570, 0.935), (-0.500, 0.933), (-0.496, 0.958), (-0.510, 0.980), (-0.555, 0.975)]
        kit.unisci(bm, kit.loft([[(s * 0.655, y, z) for y, z in base], [(s * 0.745, y, z) for y, z in fuori]]))
    for perno, lama in (((-0.03, -0.930), [(0.02, -0.845), (0.18, -0.835), (0.38, -0.800), (0.53, -0.745)]),
                        ((-0.49, -0.862), [(-0.50, -0.765), (-0.34, -0.805), (-0.16, -0.835), (0.0, -0.850)])):
        q = [ap.sopra(x, y, 0.012) for x, y in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.nero, ap.sopra(*perno, 0.016), q[1] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
        kit.tubo(ap.nero, ap.sopra(*perno, -0.01), ap.sopra(*perno, 0.024), 0.015, seg=6)
    ys_dietro = lambda x: float(np.interp(abs(x), [0, 0.1, 0.2, 0.3], [-0.963, -0.960, -0.951, -0.934]))
    for k in range(-11, 12):                                                 # sfoghi dell'aria sotto il parabrezza
        x = k * 0.026
        if abs(x + 0.03) < 0.03:
            continue
        a, b = ap.sopra(x, ys_dietro(x), 0.0015), ap.sopra(x, ys_dietro(x) + 0.036, 0.0015)
        kit.unisci(ap.nero, kit.linea_3d(ap.src, [a, b], 0.011, 0.0015, passo=0.05))
    q = [Vector(ap.dietro(x, z, 0.012)) for x, z in ((-0.40, 0.955), (-0.27, 0.948), (-0.13, 0.930), (-0.05, 0.915))]          # tergilunotto, a riposo a destra
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.007, seg=4)
    kit.tubo(ap.nero, ap.dietro(0.0, 0.892, 0.016), q[2] + Vector((0, 0.004, 0)), 0.011, seg=5, r2=0.007)
    kit.disco(ap.nero, ap.dietro(0.0, 0.892, 0.014), (0, 1, 0.12), 0.024, seg=10, spessore=0.03)
    kit.disco(ap.nero, ap.sopra(0.0, -1.09, 0.004), (0, -0.2, 1), 0.012, seg=8, spessore=0.012)
    kit.prisma(ap.nero, [(1.28, 0.235), (1.38, 0.215), (1.45, 0.225), (1.475, 0.286), (1.28, 0.286)], 0, -0.50, 0.50)      # fondo che si vede sotto il paraurti dietro
    b = ap.sopra(0.0, -0.17, 0.0)                                            # antenna
    kit.tubo(ap.nero, b, b + Vector((0, 0.02, 0.022)), 0.015, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.018, 0.020)), b + Vector((0, 0.20, 0.30)), 0.004, seg=5, r2=0.0025)
    return specchi


def interni(off):
    """Sedili coi poggiatesta, divano, plancia, volante a sinistra, leva, tendalino, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.55))
        kit.prisma(bm, [(-0.28, 0.30), (0.17, 0.30), (0.20, 0.45), (-0.28, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.12, 0.43), (0.26, 0.43), (0.42, 0.98), (0.31, 1.00)], 0, *xs)
        kit.prisma(bm, [(0.345, 1.00), (0.44, 0.99), (0.475, 1.215), (0.40, 1.22)], 0, *sorted((s * 0.20, s * 0.43)))
        kit.scatola(bm, *sorted((s * 0.640, s * 0.655)), -0.66, 0.78, 0.27, 0.85)                # pannelli
    kit.prisma(bm, [(0.62, 0.30), (0.98, 0.30), (0.98, 0.46), (0.60, 0.50)], 0, -0.31, 0.31)     # divano, stretto fra i passaruota
    kit.prisma(bm, [(0.62, 0.46), (0.80, 0.46), (0.80, 0.50), (0.60, 0.50)], 0, -0.60, 0.60)
    kit.prisma(bm, [(0.93, 0.46), (1.05, 0.46), (1.17, 0.94), (1.08, 0.955)], 0, -0.55, 0.55)
    kit.scatola(bm, -0.52, 0.52, 1.14, 1.43, 0.860, 0.880)                                       # tendalino
    kit.scatola(bm, -0.52, 0.52, 1.05, 1.10, 0.27, 0.90)                                         # paratia del baule
    kit.prisma(bm, [(-0.76, 0.58), (-0.46, 0.58), (-0.43, 0.80), (-0.52, 0.89), (-0.76, 0.90)], 0, -0.62, 0.62)
    kit.prisma(bm, [(-0.55, 0.88), (-0.43, 0.86), (-0.46, 0.94), (-0.58, 0.945)], 0, 0.13, 0.50)                      # palpebra
    kit.scatola(bm, -0.08, 0.08, -0.48, 0.42, 0.27, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.50, 0.35), (-0.34, 0.35), (-0.44, 0.70), (-0.50, 0.70)], 0, -0.12, 0.12)
    kit.scatola(bm, -0.655, 0.655, -0.76, 0.76, 0.262, 0.274)
    kit.scatola(bm, -0.31, 0.31, 0.76, 1.40, 0.292, 0.304)
    kit.scatola(bm, -0.64, 0.64, -0.78, -0.76, 0.262, 0.70)
    kit.tubo(bm, (0.0, -0.26, 0.34), (0.0, -0.18, 0.57), 0.012, seg=6)
    ce = Vector((0.31, -0.275, 0.915))
    n = Vector((0.0, 0.88, 0.47)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.180 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.180, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.055, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.24, 0.03, seg=6)
    kit.scatola(bm, -0.105, 0.105, -0.335, -0.31, 1.235, 1.300, smusso=0.01)
    kit.tubo(bm, (0.0, -0.325, 1.295), (0.0, -0.315, 1.325), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_seicento")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.72)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = NERO
    if BLOCCO:
        for f in bm.faces:
            f.material_index = 0 if f.material_index > PLASTICA else f.material_index
    else:
        finestre(off, bm)
        tagli(bm)
    bm.normal_update()
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 2.0)
    print("[seicento] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    if not BLOCCO:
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
    if not BLOCCO:
        for b in (ap.nero, ap.plastica):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.uv_scatola(specchi, specchi.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.unisci(ap.plastica, specchi, 1)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto"), off.m("cromo")), 40)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(1.566, 0.366), (1.572, 0.366), (1.590, 0.476), (1.584, 0.476)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-1.752, 0.418), (-1.740, 0.418), (-1.740, 0.528), (-1.752, 0.528)], 0, -0.18, 0.18)
        r = D["ruote"]
        kit.sottoscocca(off, -1.40, 1.36, lambda y: 0.56, lambda y: F.RIGHE[0](F.S(0.68, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.14)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
