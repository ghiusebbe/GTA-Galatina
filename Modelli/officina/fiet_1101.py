"""Ricetta: Fiet 1101, berlina italiana a quattro porte del 1962-66 (veicolo 467 del gioco), fatta da zero coi
riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegni: getoutlines.com, CC BY 4.0, blueprint 24873 (fianco e fronte) e 12998 (dietro e sopra), rimessi in una tavola
  sola (fiet_1101_tavola.json): linee e misure in fiet_1101_disegno.json. Nei disegni il tetto e' 3-5 cm piu' basso che
  nelle foto e nella scheda: sopra la modanatura del fianco le viste sono stirate fino a 1,45 m.
- scheda tecnica (en.wikipedia.org/wiki/Fiat_1100, aperta e letta): lunghezza 3,90, larghezza 1,46, altezza 1,47 a vuoto,
  passo 2,342, motore davanti, trazione dietro.
- foto di una vera (classic-trader.com, annuncio 473858) per quello che il disegno non dice. Guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_1101_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, griglia), i labbri dei passaruota
spinti in fuori dopo i tagli e i pezzi appoggiati alla lamiera: paraurti, fari, fanali, cromature, fili delle porte.
Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_1101.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_1101.py                 zip in Modelli/veicoli_esterni/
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
import kit                                   # noqa: E402
import fiet_1101_forma as F                  # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, fondi), plastica grigio scura
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_Fairheaven_Hubcaps"         # lamiera con le asole e la coppa liscia grande, come il vero
BLOCCO = "blocco" in kit.argomenti()
DENTRO = 0.48                                # fin dove entrano i passaruota
ARCHI = [(a["y"], a["z"], a["r"], DENTRO) for a in (D["archi"]["ant"], D["archi"]["post"])]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo([tuple(p) for p in q] + [(-x, z) for x, z in q])
sul_fianco = lambda pts: [(F.x_di(y, z), y, z) for y, z in pts]
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
FARO = kit.rett_luce("faro_tondo")
ROSSO, CHIARO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(560, 1690, 960, 1770), LUCE(1080, 880, 1220, 980)
PORTA_ANT, MONTANTE_B, PORTA_POST = (sul_fianco(D[k]) for k in ("porta_ant", "montante_b", "porta_post"))
Z_PORTA = D["porta_giu_z"]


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
        if zona == "sopra" and i < 3 and -0.70 < y < 1.02:
            m = PORTE
        elif zona == "sopra" and -0.80 < y < -0.40 and i >= 4:
            m = CRISTALLO
        elif zona == "sopra" and 1.00 < y < 1.42 and i >= 4:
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
        print("[1101] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    """Volta e fondo dei passaruota: le facce rivolte alla ruota, dentro la sagoma dell'arco."""
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = NERO
    y, z, r, fondo = ARCHI[0]
    for f in bm.faces:
        if math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
            f.material_index = NERO


def giro_arco(a, d):
    """La sagoma del passaruota allargata di `d`: cerchio sopra, dritta sotto il centro."""
    r = a["r"] + d
    return [(a["y"] + r, -0.2)] + [(a["y"] + r * math.cos(t), a["z"] + r * math.sin(t)) for t in np.linspace(0, math.pi, 19)] + [(a["y"] - r, -0.2)]


def rilievi(bm):
    """Labbri dei passaruota e brancardo: tagli attorno, poi i vertici della vernice vanno in fuori lungo la normale."""
    vern = lambda s: lambda f: f.material_index == 0 and c(f).x * s > 0.55 and f.normal.x * s > 0.2 and c(f).z < 0.80
    for s in (1, -1):
        for a in D["archi"].values():
            for d in (F.LABBRO - 0.024, F.LABBRO - 0.011, F.LABBRO):
                kit.taglia_vista(bm, giro_arco(a, d), "fianco", s, vern(s), convesso=True)
        for h in (F.BRANCARDO - 0.013, F.BRANCARDO + 0.001):
            kit.taglia_vista(bm, [(-0.86, -0.2), (0.86, -0.2), (0.86, h), (-0.86, h)], "fianco", s, lambda f, s=s: vern(s)(f) and abs(c(f).y) < 0.87, convesso=True)
    bm.normal_update()
    mosse = []
    for w in bm.verts:
        x, y, z = w.co
        d = F.rilievo(y, z) if abs(x) > 0.55 and z < 0.80 else 0.0
        n = Vector()
        for f in w.link_faces:
            if f.material_index == 0 and abs(f.normal.x) > 0.25:
                n += f.normal * f.calc_area()
        if d > 1e-5 and n.length > 0:
            mosse.append((w, n.normalized() * d))
    for w, d in mosse:
        w.co += d
    bm.normal_update()


def pieghe(bm):
    """Vivi il bordo davanti del cofano e quello dietro del baule."""
    muso, coda = (np.array(sorted((p[0], p[1]) for p in L[k])).T for k in ("cofano_muso", "coda_su"))

    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        return z > 0.74 and x < 0.47 and (y < -1.6 and abs(y - float(np.interp(x, *muso))) < 0.003 or y > 1.9 and abs(y - float(np.interp(x, *coda))) < 0.003)
    for e in bm.edges:
        if su(e.verts[0]) and su(e.verts[1]):
            e.smooth = False


def fette(q):
    """Un vetro (x, z) diviso in quattro parti convesse: il bordo di sotto fa un arco in su, `doppio` lo farebbe dritto."""
    (_, za), (xm, zm) = q[0], q[1]
    sopra = sorted((x, z) for x, z in q if z > (q[0][1] + q[-1][1]) / 2)
    zs = float(np.interp(xm, *np.array(sopra).T))
    centro = [(0.0, za), (xm, zm), (xm, zs)] + [p for p in sopra if p[0] < xm]
    angolo = [(xm, zm), (xm, zs)] + [p for p in q if p[0] > xm]
    return [inviluppo([(s * x, z) for x, z in f]) for f in (centro, angolo) for s in (1, -1)]


def finestre(off, bm):
    for nome, k, vista, mat, verso in (("Windshield", "parabrezza_vetro", "fronte", CRISTALLO, -1), ("Glass_Rear", "lunotto_vetro", "dietro", LUNOTTO, 1)):
        parti = fette([tuple(p) for p in L[k]])
        giro = [(-x, z) for x, z in L[k][-2:0:-1]] + [(x, z) for x, z in L[k]]
        for p in parti:
            kit.taglia_vista(bm, p, vista, 1, lambda f: f.material_index == mat and f.normal.y * verso > 0.1, soglia=0.08, convesso=True)
        bmesh.ops.remove_doubles(bm, verts=list({v for f in bm.faces if f.material_index == mat for v in f.verts}), dist=2e-4)      # le schegge fra un taglio e l'altro
        bm.normal_update()
        dentro_ = {f for f in bm.faces if f.material_index == mat and f.normal.y * verso > 0.08 and kit._dentro((c(f).x, c(f).z), giro)}
        vetro, guarn = kit.apri_finestra(bm, lambda f: f in dentro_, fianchi=True)
        kit.liscia(off.oggetto(nome, vetro, off.m("vetro")), 60)
        kit.unisci(bm, guarn, 1)
        bm.normal_update()
    prove = []
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: f.material_index == PORTE and c(f).x * s > 0.4 and c(f).z > 0.90 and f.normal.x * s > 0.3
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_ant", "deflettore")]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P["vetro_porta_post"]), "fianco", s, fianco)]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0


def tagli(bm):
    """Il vano nero della griglia."""
    kit.incavo_vista(bm, doppio(D["fronte"]["griglia"]), "fronte", fondo=0.032, bordo=0.003,
                     scelta=lambda f: c(f).y < -1.55 and 0.45 < c(f).z < 0.768 and f.normal.y < -0.2, convesso=True)
    bm.normal_update()


def dentro(pts, quanto):
    """Un giro chiuso [(x, y, z)] spinto in dentro di `quanto`, visto di fianco."""
    q = np.array(pts)[:, 1:]
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - q.mean(0)) * n).sum() > 0:
        n = -n
    return [(x, float(y), float(z)) for (x, _, _), (y, z) in zip(pts, q + n * quanto)]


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


def gronda(a, b):
    return [p for p in L["gronda"] if a < p[1] < b]


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, gronda."""
    return PORTA_ANT + sul_fianco([(y, Z_PORTA) for y in (-0.3, 0.0)]) + MONTANTE_B + gronda(-0.61, 0.10)[::-1]


class Appoggio:
    """I pezzi sottili sopra la lamiera intera, divisi per materiale."""

    def __init__(self, liscia):
        self.src = liscia
        self.nero, self.plastica, self.cromo, self.vernice, self.grata = (bmesh.new() for _ in range(5))
        self.al = BVHTree.FromBMesh(liscia)

    def _posa(self, dove, *a):
        kit.unisci(dove, kit.linea_3d(self.src, *a))

    def filo(self, pts, largo=0.007, su=0.0042, chiusa=False, passo=0.10):
        self._posa(self.nero, pts, largo, su, chiusa, passo)

    def lista(self, pts, largo=0.010, su=0.006, chiusa=False, passo=0.10):
        """I listelli cromati."""
        self._posa(self.cromo, pts, largo, su, chiusa, passo)

    def sopra(self, x, y, h=0.0):
        """Punto sopra la lamiera intera, visto dall'alto."""
        p, n, _, _ = self.al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return p + n * h

    def fianco(self, y, z):
        """Mezza larghezza della lamiera intera a (y, z)."""
        return self.al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x

    def fronte(self, x, z, verso=1):
        """La y della lamiera a (x, z) vista da davanti (`verso` = 1) o da dietro (-1)."""
        return self.al.ray_cast(Vector((x, -4 * verso, z)), Vector((0, verso, 0)))[0].y


def fili(ap):
    """Fessure: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    dietro = lambda x, z: (x, ap.fronte(x, z, -1), z)
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)))
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.007), 0.007, 0.0060, True, 0.034)     # tratti corti: quelli lunghi e stretti il taglio dello sportello li butta
        ap.filo(rada(lato(sul_fianco([(y + 0.010, z) for _, y, z in MONTANTE_B]), s)))
        ap.filo(rada(lato(sul_fianco([(y, Z_PORTA) for y in (0.228, 0.42, 0.627)]), s)))
        ap.filo(rada(lato(PORTA_POST + sul_fianco([(0.945, 0.985)]), s)))
        ap.filo(rada(lato([(x, y, z - 0.004) for x, y, z in gronda(0.22, 0.96)], s)), 0.006, 0.0035)
        ap.filo(rada(lato(L["baule"], s)))
        ap.filo(rada([dietro(s * x, z) for x, _, z in L["baule_giu"]]))
        for k in ("vetro_porta_ant", "deflettore", "vetro_porta_post"):                        # guarnizioni dei vetri
            q = np.array(inviluppo(P[k]))
            m = q.mean(0)
            q = m + (q - m) * (1 + 0.010 / np.abs(q - m).max(0))
            ap.filo([(s * F.x_di(y, z), y, z) for y, z in q], 0.012, 0.0032, True, 0.12)
        z0, z1 = P["sfogo"][2][1], P["sfogo"][0][1]                                            # feritoie sul montante di coda
        (a0, _), (b0, _), (b1, _), (a1, _) = P["sfogo"]
        for z in np.linspace(z0 + 0.014, z1 - 0.008, 14):
            t = (z1 - z) / (z1 - z0)
            ya, yb = a0 + (a1 - a0) * t + 0.026, b0 + (b1 - b0) * t - 0.012
            ap.filo([(s * F.x_di(y, z), y, z) for y in (ya, (ya + yb) / 2, yb)], 0.006, 0.0030)
    ap.filo(rada(tutta([(x, y + 0.003, z) for x, y, z in L["cofano_muso"] if x < 0.38])))
    ap.filo(rada(tutta(L["cofano_fine"])))
    ap.filo(rada(tutta(L["baule_su"])))
    zb = L["baule_giu"][-1][2]
    ap.filo([dietro(x, zb) for x in np.linspace(-0.46, 0.46, 9)])
    (y0, z1), (y1, z0) = P["sportellino"]
    ap.filo([(F.x_fianco(y, z), y, z) for y, z in kit.riquadro(y0, z0, y1, z1, 0.022)], 0.006, 0.0040, True)
    y = y1 - 0.030
    kit.disco(ap.cromo, (F.x_fianco(y, 0.592) + 0.003, y, 0.592), (1, 0, 0), 0.010, seg=8, spessore=0.006)


def cromature(ap):
    """Gronda, cintura dei vetri, montantini, cornici dei vetri davanti e dietro, modanatura del fianco. I pezzi si fermano al
    bordo delle porte: uno a cavallo del taglio dello sportello sparirebbe tutto intero."""
    mo = np.array(P["modanatura"])
    z_mo = lambda y: float(np.interp(y, mo[:, 0], mo[:, 1]))
    for s in (1, -1):
        for a, b, n in ((-1.585, -0.690, 7), (-0.662, 0.211, 6), (0.243, 0.990, 6), (1.022, 1.900, 8)):
            yy = np.linspace(a, b, n)
            ap.lista([(s * F.x_fianco(y, z_mo(y)), y, z_mo(y)) for y in yy], 0.019, 0.009, False, 0.4)
        for a, b in ((-0.600, 0.200), (0.232, 0.935)):
            ap.lista([(s * F.x_di(y, 0.9475), y, 0.9475) for y in np.linspace(a, b, 5)], 0.012, 0.007, False, 0.4)
        ap.lista([(s * F.x_di(y, z), y, z) for y, z in ((-0.289, 0.956), (-0.289, 1.12), (-0.289, 1.290))], 0.017, 0.008)
        q = np.array(gronda(-0.64, 0.97))
        t = np.gradient(q[:, 1:], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        gr = [(x - 0.003, y - 0.013 * tz, z + 0.013 * ty) for (x, y, z), (ty, tz) in zip(q, t)]
        ap.lista(rada(lato(gr, s), 0.0015), 0.013, 0.010)
    for nome, segno in (("parabrezza_vetro", 1), ("lunotto_vetro", -1)):
        q = np.array(L[nome])
        zc = (q[:, 1].min() + q[:, 1].max()) / 2
        for k, largo, dove in ((1.004, 0.012, ap.filo), (1.026, 0.019, ap.lista)):              # guarnizione, poi la cornice cromata
            g = [(x * k, ap.fronte(x * k, zc + (z - zc) * (1 + (k - 1) * 2.6), segno), zc + (z - zc) * (1 + (k - 1) * 2.6)) for x, z in q]
            giro = rada([(-x, y, z) for x, y, z in g[-2:0:-1]] + g, 0.0015)
            if segno > 0:
                dove(giro, largo, 0.004 if dove == ap.filo else 0.008, True, 0.10)
                continue
            fitto = []                                                                         # nel lunotto sono due tondini: appoggiati alla lamiera, sul baule ondeggiavano
            for a, b in zip(giro, giro[1:] + giro[:1]):
                for t in np.linspace(0, 1, max(1, round(math.dist(a, b) / 0.09)), endpoint=False):
                    x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
                    su = 0.03 if z < 1.0 else 0.0                                              # la y si legge sul vetro, non sul baule
                    fitto.append((x, ap.fronte(x, z + su, -1) + su * 0.7, z + su * 0.2))
            anelli = []
            for i, p in enumerate(fitto):
                t = (Vector(fitto[(i + 1) % len(fitto)]) - Vector(fitto[i - 1])).normalized()
                n = Vector((0.0, 1.0, 0.45)).cross(t).normalized()
                m = t.cross(n)
                anelli.append([tuple(Vector(p) + (n * math.cos(j * math.pi / 3) + m * math.sin(j * math.pi / 3)) * (0.0105 if dove == ap.lista else 0.0095)) for j in range(6)])
            b = kit.loft(anelli + anelli[:1], tappo_primo=False, tappo_ultimo=False)
            bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            kit.unisci(ap.cromo if dove == ap.lista else ap.nero, b)


def _tinta(bm, rett):
    """Tutto il pezzo sul centro del ritaglio della texture delle luci."""
    kit.uv_punto(bm, bm.faces, ((rett[0] + rett[2]) / 2, (rett[1] + rett[3]) / 2))
    return bm


def muso(ap, luci):
    """Fari tondi in punta ai parafanghi con la ghiera grossa, lampade sotto, griglia a rete, ripetitori sul fianco."""
    fr = D["fronte"]
    q = fr["faro"]
    n = Vector((0.0, -1.0, 0.10)).normalized()                                                 # guardano appena in su
    for s in (1, -1):
        ce = Vector((s * q["x"], -1.726, q["z"]))
        u = Vector((1, 0, 0))
        w = u.cross(n) * -1
        tondo = lambda r, d, seg=20: [tuple(ce + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * r + n * d) for i in range(seg)]
        largo = lambda r, d, k: [(x + s * k, y, z + k * 0.9) for x, y, z in tondo(r, d)]          # la punta del parafango si allarga verso la lamiera
        kit.unisci(ap.vernice, kit.loft([largo(q["R"], -0.24, 0.022), largo(q["R"], -0.17, 0.016), largo(q["R"] - 0.001, -0.10, 0.009), largo(q["R"] - 0.003, -0.04, 0.002), tondo(q["R"] - 0.003, 0.0)]))
        g = kit.loft([tondo(q["R"], -0.006), tondo(q["R"] + 0.001, 0.010), tondo(q["R"] - 0.007, 0.022), tondo(q["r"] + 0.001, 0.016), tondo(q["r"], 0.002)], tappo_primo=False, tappo_ultimo=False)
        g.normal_update()
        if sum(f.normal.dot(n) * f.calc_area() for f in g.faces) < 0:
            bmesh.ops.reverse_faces(g, faces=g.faces)
        kit.unisci(ap.cromo, g)
        kit.luce_tonda(luci["Headlights"], tuple(ce + n * 0.004), tuple(n), q["r"], FARO, seg=20, spessore=0.02, bombatura=0.018, anelli=2)
        f = fr["freccia"]                                                                      # lampade tonde agli angoli, con la cornice
        cx, cz, mx, mz = s * f["x"], f["z"], f["mx"], f["mz"]
        giro = kit.riquadro(-1, -1, 1, 1, 0.62, 3)
        y_di = lambda x, z: ap.fronte(max(-0.60, min(0.60, x)), z)
        an = lambda k, d: [(cx + a * mx * k, y_di(cx + a * mx * k, cz) + d, cz + b * mz * (k if k < 1 else 1)) for a, b in giro]
        base = kit.loft([an(1.0, 0.020), an(1.0, -0.014), an(0.90, -0.020), an(0.84, -0.012)])
        kit.unisci(ap.cromo, base)
        kit.unisci(luci["Headlights"], _tinta(kit.loft([an(0.84, -0.008), an(0.80, -0.019), an(0.40, -0.023)]), CHIARO))
        y, z, r = P["ripetitore"]
        x = F.x_fianco(y, z)
        kit.disco(ap.cromo, (s * (x + 0.004), y, z), (s, 0, 0), r + 0.003, seg=10, spessore=0.010)
        kit.luce_tonda(luci["Headlights"], (s * (x + 0.003), y, z), (s, 0, 0), r, ARANCIO, seg=10, spessore=0.006, bombatura=0.011, anelli=2)
    cor = np.array(doppio(fr["griglia"]))
    m = cor.mean(0)

    def corda(asse, v):                                                                        # estremi della sagoma sulla riga a quota (o a x) `v`
        out = []
        for p, r in zip(cor, np.roll(cor, -1, 0)):
            a, b = p[asse] - v, r[asse] - v
            if a * b < 0:
                out.append(float(p[1 - asse] + (r[1 - asse] - p[1 - asse]) * a / (a - b)))
        return min(out), max(out)

    def barra(pts, mezza, asse):                                                               # striscia che guarda avanti, con un fianco
        for a, b in zip(pts, pts[1:]):
            d = Vector((0, 0, mezza)) if asse else Vector((mezza, 0, 0))
            dietro_ = Vector((0, 0.010, 0))
            for r in ((a - d, b - d, b + d, a + d), (a + d, b + d, b + d + dietro_, a + d + dietro_)):
                f_ = ap.grata.faces.new([ap.grata.verts.new(k) for k in r])
                f_.normal_update()
                if f_.normal.y > 0 or (abs(f_.normal.y) < 0.5 and (f_.normal.z < 0 if asse else f_.normal.x < 0)):
                    f_.normal_flip()
    faccia = lambda x, z, d: Vector((x, ap.fronte(x, z) + d, z))
    for z in np.linspace(cor[:, 1].min(), cor[:, 1].max(), 15)[1:-1]:
        a, b = corda(1, z)
        barra([faccia(x, z, 0.001) for x in np.linspace(a, b, 7)], 0.0026, 1)
    for x in np.linspace(-0.418, 0.418, 19)[1:-1]:
        a, b = corda(0, x)
        barra([faccia(x, z, 0.0035) for z in (a, (a + b) / 2, b)], 0.0024, 0)
    g = m + (cor - m) * 1.008
    ap.lista([(x, ap.fronte(x, z), z) for x, z in g], 0.010, 0.006, True, 0.12)
    kit.disco(ap.cromo, (0, ap.fronte(0, 0.665) - 0.007, 0.665), (0, -1, 0.05), 0.068, seg=20, spessore=0.012)      # ci va lo stemma del gioco


def paraurti(ap, off):
    """Lame cromate tonde che girano sugli angoli, coi rostri e il tampone di gomma."""
    for k, segno in (("ant", -1), ("post", 1)):
        q = D["paraurti"][k]
        z0, z1 = q["z"]
        pi = np.array([(-x, y) for x, y in reversed(q["pianta"][1:])] + [(x, y) for x, y in q["pianta"]])
        t = np.gradient(pi, axis=0)
        n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
        if (n[:, 1] * segno).sum() < 0:
            n = -n
        h = z1 - z0
        lama = [(-0.050, z1 - 0.010), (-0.028, z1 - 0.001), (-0.010, z1 - h * 0.14), (-0.001, z1 - h * 0.36), (-0.001, z0 + h * 0.36), (-0.010, z0 + h * 0.14), (-0.028, z0 + 0.001), (-0.050, z0 + 0.010)]
        zm = (z0 + z1) / 2
        fetta = lambda i, kz=1.0, d0=0.0: [(pi[i][0] + n[i][0] * (d + d0), pi[i][1] + n[i][1] * (d + d0), zm + (z - zm) * kz) for d, z in lama]
        punta = lambda i, j: [tuple(np.array(p) + np.array([*(pi[i] - pi[j]) / np.linalg.norm(pi[i] - pi[j]) * 0.018, 0.0])) for p in fetta(i, 0.72, -0.008)]
        fine = len(pi) - 1
        bm = kit.loft([punta(0, 1)] + [fetta(i) for i in range(len(pi))] + [punta(fine, fine - 1)])
        g = bmesh.new()
        ro = q["rostro"]
        (r0, r1), yb = ro["z"], ro["y"] - segno * 0.010
        for s in (1, -1):
            x = s * ro["x"]
            ys = float(np.interp(ro["x"], [p[0] for p in q["pianta"][:5]], [p[1] for p in q["pianta"][:5]]))
            ov = lambda mx, a, b, y, tondo=0.55: [(x + u * mx, y, (a + b) / 2 + v * (b - a) / 2) for u, v in kit.riquadro(-1, -1, 1, 1, tondo, 3)]
            r = kit.loft([ov(0.036, r0 + 0.006, r1 - 0.006, ys - segno * 0.030), ov(0.036, r0, r1, ys + (yb - ys) * 0.55), ov(0.028, r0 + 0.010, r1 - 0.010, yb)])
            kit.unisci(bm, r)
            kit.unisci(g, kit.loft([ov(0.021, r0 + 0.022, r1 - 0.022, yb - segno * 0.004), ov(0.021, r0 + 0.022, r1 - 0.022, yb + segno * 0.006), ov(0.013, r0 + 0.034, r1 - 0.034, yb + segno * 0.010)]))
            kit.scatola(g, *sorted((x - 0.02, x + 0.02)), *sorted((ys - segno * 0.03, ys - segno * 0.17)), z0 + 0.02, z1 - 0.03)     # staffe
        for b in (bm, g):
            b.normal_update()
        kit.uv_scatola(bm, bm.faces)
        kit.uv_punto(g, g.faces)
        kit.unisci(bm, g, 1)
        kit.liscia(off.oggetto("Bumper_Front" if segno < 0 else "Bumper_Rear", bm, off.m("cromo"), off.m("fessura")), 40)


def coda(ap, luci):
    """Fanali alti a goccia in punta alle codine (ambra, catarifrangente, rosso), visiera sul lunotto, maniglie e serratura del
    baule, scarico."""
    di = D["dietro"]
    q = di["fanale"]
    z0, zt, z1 = q["z"]
    zz = [z0, z0 + 0.018, z0 + 0.055, zt - 0.035, zt, zt + 0.035, z1 - 0.045, z1 - 0.016, z1]
    mezza = np.array([0.10, 0.50, 0.86, 1.0, 1.0, 0.98, 0.76, 0.46, 0.08]) * q["mx"]
    for s in (1, -1):
        y_di = lambda x, z: ap.fronte(s * max(0.50, min(0.600, x)), min(z, 0.80), -1)
        piano = [min(y_di(q["x"] + m_ * k, z) for k in (-1, 1)) for z, m_ in zip(zz, mezza)]
        colmo = [max(y_di(q["x"], z), p) for z, p in zip(zz, piano)]

        def goccia(allarga, prof, a=0, b=len(zz)):
            """Righe orizzontali di 5 punti dal fondo alla cima: `prof` = quanto sporgono bordo, mezzo e centro."""
            return [[(s * (q["x"] + k * (mezza[i] + allarga)), colmo[i] + prof[abs(j)] , zz[i] + (allarga if i == len(zz) - 1 else -allarga if i == 0 else 0)) for j, k in ((2, -1), (1, -0.6), (0, 0), (-1, 0.6), (-2, 1))] for i in range(a, b)]

        def pelle(righe, dest, fondo):
            bm = bmesh.new()
            vv = [[bm.verts.new(p) for p in r] for r in righe]
            for r, t in zip(vv, vv[1:]):
                for i in range(4):
                    bm.faces.new((r[i], r[i + 1], t[i + 1], t[i]))
            giro = [r[0] for r in vv] + vv[-1][1:-1] + [r[-1] for r in reversed(vv)] + vv[0][-2:0:-1]
            dd = [bm.verts.new((v.co.x, fondo, v.co.z)) for v in giro]
            for i in range(len(giro)):
                bm.faces.new((giro[i - 1], giro[i], dd[i], dd[i - 1]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if sum(f.normal.y * f.calc_area() for f in bm.faces if abs(f.normal.y) > 0.5) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            kit.unisci(dest, bm)
        pelle(goccia(0.010, (0.018, 0.017, 0.014)), ap.cromo, 1.90)
        for a, b, rett in ((0, 5, ROSSO), (4, len(zz), ARANCIO)):
            tmp = bmesh.new()
            pelle(goccia(0.0, (0.044, 0.038, 0.016), a, b), tmp, 1.93)
            kit.unisci(luci["Taillights"], _tinta(tmp, rett))
        tmp = bmesh.new()
        kit.scatola(tmp, *sorted((s * (q["x"] - 0.020), s * (q["x"] + 0.020))), 1.99, max(colmo) + 0.052, zt - 0.024, zt + 0.018, smusso=0.004)
        kit.unisci(luci["Taillights"], _tinta(tmp, ROSSO))
        x0, x1, z = di["maniglie"]                                                             # ali cromate accanto alla targa
        fette = []
        for t, h, e in ((0.0, 0.017, 0.030), (0.35, 0.016, 0.034), (0.75, 0.010, 0.024), (1.0, 0.003, 0.008)):
            x = s * (x0 + (x1 - x0) * t)
            y = ap.fronte(x, z, -1)
            fette.append([(x, y - 0.004, z - h * 0.6), (x, y + e, z - h * 0.45), (x, y + e, z + h * 0.35), (x, y + e * 0.5, z + h), (x, y - 0.004, z + h)])
        kit.unisci(ap.cromo, kit.loft(fette))
    x, z, r = di["serratura"]
    kit.disco(ap.cromo, (x, ap.fronte(x, z, -1) + 0.006, z), (0, 1, 0), r, seg=10, spessore=0.010)
    q = np.array([(x * 1.026, 1.1175 + (z - 1.1175) * 1.068 + 0.014) for x, z in L["lunotto_vetro"][::-1] if z > 1.2]).T        # appena sopra la cornice
    xx = [0.0, 0.13, 0.26, 0.36, 0.43, 0.48, 0.515, 0.535]
    fette = []
    for x in [-x for x in xx[:0:-1]] + xx:                                                     # il tetto sporge sopra il lunotto
        z = float(np.interp(abs(x), q[0], q[1]))
        y = ap.fronte(x, z, -1)
        k = {0.535: 0.15, 0.515: 0.6}.get(abs(x), 1.0)
        tetto = lambda d, h: tuple(ap.sopra(x, y - d, h))
        fette.append([tetto(0.030, -0.010), (x, y + 0.004, z + 0.0105 * k), (x, y + 0.030 * k, z + 0.003), (x, y + 0.030 * k, z - 0.006), (x, y - 0.010, z - 0.007), (x, y - 0.055, z - 0.007)])
    kit.unisci(ap.vernice, kit.loft(fette))
    kit.tubo(ap.plastica, (-0.27, 1.72, 0.245), (-0.27, 2.055, 0.225), 0.018, seg=10)
    kit.disco(ap.nero, (-0.27, 2.056, 0.225), (0, 1, 0), 0.014, seg=10, spessore=0.002)


def accessori(ap):
    """Maniglie cromate, specchietto quadro sulla porta di guida, tergicristalli."""
    for m in P["maniglie"]:
        (y0, y1), (z0, z1) = m["y"], m["z"]
        zm = (z0 + z1) / 2
        for s in (1, -1):
            fette = []
            for t, k, su in ((0.0, 0.45, 0.008), (0.12, 0.7, 0.020), (0.40, 0.8, 0.028), (0.62, 1.25, 0.026), (0.82, 1.25, 0.022), (1.0, 0.45, 0.008)):
                y = y0 + (y1 - y0) * t
                h = (z1 - z0) / 2 * k
                fette.append([(s * (F.x_di(y, zm + dz * h) + d), y, zm + dz * h) for dz, d in ((-1, -0.004), (-1, su * 0.6), (-0.4, su), (0.4, su), (1, su * 0.6), (1, -0.004))])
            kit.unisci(ap.cromo, kit.loft(fette))
    cx, y, cz = 0.735, -0.535, 1.015
    quadro = lambda k: [(cx + a * 0.068 * k, cz + b * 0.046 * k) for a, b in kit.riquadro(-1, -1, 1, 1, 0.38, 3)]
    kit.unisci(ap.cromo, kit.loft([[(x, y + d, z) for x, z in quadro(k)] for d, k in ((0.004, 0.94), (0.0, 1.0), (-0.012, 1.0), (-0.026, 0.80), (-0.034, 0.40))]))
    f = ap.plastica.faces.new([ap.plastica.verts.new((x, y + 0.0055, z)) for x, z in quadro(0.90)])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    base = (F.x_di(-0.565, 0.915) - 0.004, -0.565, 0.915)
    kit.tubo(ap.cromo, base, (base[0] + 0.014, base[1], base[2] + 0.010), 0.018, seg=8, r2=0.012)
    kit.tubo(ap.cromo, (base[0] + 0.008, base[1], base[2] + 0.004), (cx - 0.005, y - 0.022, cz - 0.010), 0.007, seg=6)
    for perno, lama in (((0.27, -0.765), [(0.02, -0.660), (0.14, -0.655), (0.27, -0.645)]), ((-0.13, -0.765), [(-0.38, -0.630), (-0.26, -0.645), (-0.13, -0.655)])):
        q = [ap.sopra(x, yy, 0.014) for x, yy in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.006, seg=4)
        kit.tubo(ap.cromo, ap.sopra(*perno, 0.016), q[1] + Vector((0, 0, 0.004)), 0.007, seg=5, r2=0.005)
        kit.tubo(ap.cromo, ap.sopra(*perno, -0.01), ap.sopra(*perno, 0.022), 0.012, seg=6)


def interni(off):
    """Sedili bassi senza poggiatesta, divano, plancia, volante grande e sottile, leva, ripiano dietro, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.06, s * 0.54))
        kit.prisma(bm, [(-0.27, 0.30), (0.20, 0.30), (0.24, 0.45), (-0.27, 0.50)], 0, *xs)
        kit.prisma(bm, [(0.17, 0.43), (0.29, 0.43), (0.40, 0.93), (0.30, 0.95)], 0, *xs)
        kit.scatola(bm, *sorted((s * 0.640, s * 0.652)), -0.62, 0.74, 0.29, 0.90)
    kit.prisma(bm, [(0.50, 0.29), (0.90, 0.29), (0.90, 0.46), (0.48, 0.49)], 0, -0.47, 0.47)                          # fra i passaruota
    kit.prisma(bm, [(0.84, 0.44), (0.97, 0.44), (1.02, 0.69), (0.89, 0.69)], 0, -0.47, 0.47)
    kit.prisma(bm, [(0.89, 0.69), (1.02, 0.69), (1.08, 0.93), (0.96, 0.95)], 0, -0.56, 0.56)
    kit.prisma(bm, [(-0.72, 0.66), (-0.52, 0.66), (-0.49, 0.80), (-0.53, 0.92), (-0.68, 0.94)], 0, -0.58, 0.58)
    kit.prisma(bm, [(-0.56, 0.90), (-0.47, 0.88), (-0.49, 0.96), (-0.58, 0.965)], 0, 0.19, 0.49)                      # palpebra
    kit.scatola(bm, -0.54, 0.54, 1.03, 1.25, 0.920, 0.932)                                    # ripiano
    kit.scatola(bm, -0.62, 0.62, -0.64, 0.80, 0.270, 0.282)
    kit.scatola(bm, -0.61, 0.61, -0.66, -0.64, 0.270, 0.74)
    kit.tubo(bm, (0.0, -0.42, 0.28), (0.0, -0.22, 0.60), 0.010, seg=6)
    ce = Vector((0.33, -0.30, 0.870))
    n = Vector((0.0, 0.88, 0.47)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.200 for t in np.linspace(0, 2 * math.pi, 15)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.011, seg=5)
    for t in (0.15, math.pi - 0.15):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.200, 0.011, seg=4)
    kit.disco(bm, ce, n, 0.045, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.26, 0.026, seg=6)
    kit.scatola(bm, -0.10, 0.10, -0.375, -0.355, 1.265, 1.320, smusso=0.01)
    kit.tubo(bm, (0.0, -0.365, 1.315), (0.0, -0.355, 1.385), 0.007, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_1101")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano luci, fili e cromature
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.70)
    vasche.free()
    passaruota_neri(bm)
    rilievi(bm)
    if BLOCCO:
        for f in bm.faces:
            f.material_index = 0 if f.material_index > PLASTICA else f.material_index
    else:
        finestre(off, bm)
        tagli(bm)
    bm.normal_update()
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")    # se no l'FBX fa schegge
    print("[1101] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    pieghe(bm)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 32, pesata=True, vivi=True)
    ruote(off)
    paraurti(ap, off)
    if not BLOCCO:
        fili(ap)
        cromature(ap)
        muso(ap, luci)
        coda(ap, luci)
        accessori(ap)
        for b in (ap.nero, ap.plastica, ap.cromo, ap.vernice, ap.grata):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.uv_scatola(ap.cromo, ap.cromo.faces)
        kit.uv_scatola(ap.vernice, ap.vernice.faces)
        kit.uv_scatola(ap.grata, ap.grata.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto")), 40)
        kit.liscia(off.oggetto("Body_Chrome", ap.cromo, off.m("cromo")), 40)
        kit.liscia(off.oggetto("Grille", ap.grata, off.m("cromo")), 40)
        kit.liscia(off.oggetto("Body_Arches", ap.vernice, off.m("corpo")), 40)
        interni(off)
        x0, x1, z0, z1 = D["dietro"]["targa"]
        y = ap.fronte(0, (z0 + z1) / 2, -1)
        kit.scatola(luci["Numberplate_Rear"], x0, x1, y - 0.004, y + 0.008, z0, z1)
        x0, x1, z0, z1 = D["fronte"]["targa"]
        kit.scatola(luci["Numberplate_Front"], x0, x1, -1.752, -1.744, z0, z1)
        r = D["ruote"]
        kit.sottoscocca(off, -1.50, 1.80, lambda y: 0.58, lambda y: F.fondo(F.S(0.8, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.185)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
