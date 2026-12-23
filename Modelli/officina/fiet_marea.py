"""Ricetta: Fiet Bassa Marea SW, familiare italiana di fine anni '90, cinque porte (veicolo 404 del gioco), fatta da zero
coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 4614 "1995 Fiat Marea Weekend Wagon", CC BY 4.0, 687x363 px, quattro viste alla
  stessa scala (99,7 px/m), ingrandito 4 volte. E' piccolo ma pulito, l'unico con tutte le viste. Letto con
  Tools/tavola_disegno.py (calibrazione in fiet_marea_tavola.json): linee e misure in fiet_marea_disegno.json.
- scheda tecnica (quattroruote.it "Marea 100 16V Weekend SX", ultimatespecs.com, it.wikipedia.org, aperte e lette):
  lunghezza 4,49, larghezza 1,74, altezza 1,51 con le barre, passo 2,54, gomme 185/65 R14, motore davanti di traverso,
  trazione davanti. Dal disegno: lunghezza 4,48, larghezza 1,74, altezza 1,50.
- foto per quello che il disegno non dice (fanali, portellone nero, montanti, mascherina, freccia laterale, tappo del
  serbatoio): ultimatespecs.com e auto-data.net, guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_marea_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, prese d'aria, targa) e i pezzi
appoggiati alla lamiera: fari, fanali, fili delle porte, fasce, barre sul tetto. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_marea.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_marea.py                 zip in Modelli/veicoli_esterni/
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
import fiet_marea_forma as F                 # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, bordi dei vetri), plastica grigio scura
PORTE, PANNELLO, CRISTALLO = 5, 6, 7         # provvisori: fianco dei vetri, portellone, parabrezza (prima dei tagli)
CERCHIO = "Wheel_OEMCarter1"                 # otto finestre e coppa grande: il più vicino ai copricerchi di serie
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.50) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo(list(q) + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
VETRO_FARO = LUCE(1075, 1498, 1445, 1592)    # faro con la parabola tonda dalla parte della mascherina
ROSSO, CHIARO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(560, 1690, 960, 1770), LUCE(1080, 880, 1220, 980)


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
        if zona == "sotto":
            if i == 0:
                m = PLASTICA                                                # gonna sotto i paraurti e soglie
            elif j >= F.J_CODA and i > 4:
                m = PANNELLO
        elif zona == "coda" or (zona == "sopra" and y > 1.885 and (i >= 1 or y > 2.07)):
            m = PANNELLO
        elif zona == "sopra" and i < 3 and -0.79 < y < 1.40:
            m = PORTE
        elif zona == "sopra" and -1.15 < y < -0.20 and (i >= 4 or y < -0.98):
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
        print("[marea] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def finestre(off, bm):
    """Cornici scure dei vetri, poi i vetri: parabrezza, porte col deflettore, baule, portellone tutto nero."""
    # porte: scuro dalla cintura al bordo alto, fino al montante dietro il deflettore
    giro = [(-0.85, 0.80), (1.29, 0.80)] + [(y, z) for _, y, z in L["porta_post"] if z > 0.93] + [(0.95, 1.62), (-0.85, 1.62)]
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(giro), "fianco", s, lambda f: f.material_index == PORTE and c(f).x * s > 0, convesso=True):
            f.material_index = PLASTICA
        fianco = lambda f, s=s: f.material_index in (0, PORTE) and c(f).x * s > 0.4 and c(f).z > 0.90 and 1.05 < c(f).y < 2.0 and f.normal.x * s > 0.4
        for f in kit.taglia_vista(bm, inviluppo(P["nero_baule"]), "fianco", s, fianco, convesso=True):
            f.material_index = NERO
    # parabrezza: il nero dal bordo del cofano al bordo del tetto (di lato il bordo è già una linea della maglia)
    pb = [(x + (0.04 if y > -0.94 and x > 0.5 else 0.0), y) for x, y, _ in L["parabrezza"]]
    for f in kit.taglia_vista(bm, doppio(pb), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    # portellone: tutto nero dalla riga della maniglia in su
    pn = [(x, z) for x, y, z in L["portellone"] if z > 0.80] + [(x, z - 0.004) for x, _, z in L["portellone_su"][:3]]
    for f in kit.taglia_vista(bm, doppio(pn), "dietro", 1, lambda f: f.material_index == PANNELLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index in (NERO, PLASTICA)
    prove = [("Windshield", doppio([(x, z) for x, _, z in L["parabrezza_vetro"]]), "fronte", 1,
              lambda f: f.material_index == NERO and -1.2 < c(f).y < -0.2 and c(f).z > 0.9 and f.normal.y < -0.1),
             ("Glass_Rear", doppio([(x, z) for x, _, z in L["lunotto_vetro"]]), "dietro", 1,
              lambda f: f.material_index == NERO and c(f).y > 1.8 and f.normal.y > 0.1 and c(f).z > 0.8)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.88 and -0.82 < c(f).y < 1.95 and f.normal.x * s > 0.4
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore", "vetro_baule")]
    kit.apri_vetri(off, bm, prove, convesso=True)


GRIGLIA = [(0.0, 0.638), (0.19, 0.640), (0.222, 0.634), (0.236, 0.618), (0.230, 0.598), (0.205, 0.580), (0.17, 0.573), (0.0, 0.571)]
PRESA = [(0.0, 0.418), (0.44, 0.418), (0.475, 0.408), (0.492, 0.382), (0.478, 0.345), (0.44, 0.324), (0.0, 0.318)]
VANO_TARGA = [(0.0, 0.822), (0.335, 0.822), (0.302, 0.690), (0.268, 0.668), (0.0, 0.668)]


def tagli(bm):
    """Muso: mascherina e presa d'aria. Cofano: le due conche lunghe. Coda: vano della targa."""
    davanti = lambda f: c(f).y < -1.7 and f.normal.y < -0.3
    kit.incavo_vista(bm, doppio(GRIGLIA), "fronte", fondo=0.030, bordo=0.004, scelta=davanti, convesso=True)
    kit.incavo_vista(bm, doppio(PRESA), "fronte", fondo=0.045, bordo=0.005, scelta=davanti, convesso=True)
    sopra = lambda f: f.material_index == 0 and f.normal.z > 0.5 and -1.96 < c(f).y < -1.0
    for s in (1, -1):
        conca = [(s * x, y) for x, y in ((0.442, -1.905), (0.505, -1.90), (0.618, -1.150), (0.532, -1.19))]
        kit.incavo_vista(bm, inviluppo(conca), "sopra", fondo=0.007, bordo=0.018, materiale=None, scelta=sopra, convesso=True)
    kit.incavo_vista(bm, doppio(VANO_TARGA), "dietro", fondo=0.032, bordo=0.012, materiale=None,
                     scelta=lambda f: c(f).y > 1.9 and f.normal.y > 0.3 and f.material_index == 0, convesso=True)
    bm.normal_update()


def dentro(pts, quanto):
    """Un giro chiuso [(x, y, z)] spinto in dentro di `quanto`, visto di fianco."""
    q = np.array(pts)[:, 1:]
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - q.mean(0)) * n).sum() > 0:
        n = -n
    return [(x, float(y), float(z)) for (x, _, _), (y, z) in zip(pts, q + n * quanto)]


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, gronda."""
    return L["porta_ant"][1:] + L["porta_giu"][1:3] + L["montante_b"][1:] + [p for p in reversed(L["gronda"]) if -0.75 < p[1] < 0.25]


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
        self.nero, self.plastica = bmesh.new(), bmesh.new()

    def filo(self, pts, largo=0.007, su=0.0042, chiusa=False, passo=0.055):
        kit.unisci(self.nero, kit.linea_3d(self.src, pts, largo, su, chiusa, passo))

    def fascia(self, pts, largo, su=0.008, chiusa=False, passo=0.055):
        kit.unisci(self.plastica, kit.linea_3d(self.src, pts, largo, su, chiusa, passo))


def fili(ap):
    """Fessure, cuciture e guarnizioni: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"][:-1], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.007), 0.007, 0.0042, True, 0.034)     # tratti corti: quelli lunghi e stretti il taglio dello sportello li butta
        dietro = [q for q in L["porta_post"] if q[2] < 0.95]
        ap.filo(lato([(0.828, 0.207, 0.318)] + dietro, s))
        ap.filo(lato([(x, y + 0.010, z) for x, y, z in L["montante_b"][:6]], s), 0.006)
        ap.filo(lato([L["porta_ant"][0], L["porta_ant"][1]], s), 0.006)                       # dal parabrezza alla porta
        ap.filo(lato([p for p in L["gronda"] if p[1] < 1.1], s), 0.010, 0.003)                # guarnizione in cima alle porte
        ap.filo(lato([p for p in L["porta_post"] if p[2] > 0.95], s), 0.008, 0.003)
        ap.filo(rada(lato([p for p in L["gocciolatoio"][:-2]], s)), 0.013, 0.003, passo=0.10)   # canalino sul tetto
        ap.filo(rada(lato(L["portellone"], s)), 0.008, passo=0.10)
        ap.fascia(lato([(x, y, z + 0.002) for x, y, z in L["cintura"]], s), 0.030, 0.006)     # raschiavetro sotto i vetri
        ap.fascia(rada(lato(L["striscia_ant"], s)), 0.032, 0.007, passo=0.10)
        for (ya, yb), z in zip(P["striscia_porte"]["tratti"], P["striscia_porte"]["z"]):
            ap.fascia([(s * F.x_fianco(y, z), y, z) for y in np.linspace(ya, yb, 9)], P["striscia_porte"]["alta"], 0.009)
    ap.filo(rada(tutta(L["paraurti_ant_su"])), 0.007, passo=0.10)
    ap.filo(rada(tutta(L["paraurti_post_su"])), 0.007, passo=0.10)
    ap.filo(rada(tutta(L["portellone_su"])), 0.008, passo=0.10)
    ap.fascia(rada(tutta([(x, y, 0.519) for x, y, _ in L["paraurti_post"] if y > 1.95])), 0.036, 0.007, passo=0.10)
    t = P["tappo"]                                                           # sportellino del serbatoio, solo a destra
    giro = [(t["y"] + t["r"] * math.cos(a), t["z"] + t["r"] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)[:-1]]
    ap.filo([(-F.x_fianco(y, z), y, z) for y, z in giro], 0.006, 0.002, True)


def fari(ap, luci):
    su, giu = [p for p in L["faro_su"]], [(x, y, z + 0.010) for x, y, z in L["paraurti_ant_su"] if 0.28 < x < 0.70]
    giu = [(0.290, -2.096, 0.562)] + giu[1:] + [(0.690, -1.884, 0.576)]
    fr = P["freccia_lato"]
    al = BVHTree.FromBMesh(ap.src)
    f0, fn, _, _ = al.find_nearest(Vector((0.615, -2.072, 0.392)))
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(giu, s), lato(su, s), 14, 5, 0.008, VETRO_FARO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(lato(giu + su[::-1][1:-1], s), 0.015, 0.009, True)
        n_ = Vector((s * fn.x, fn.y, fn.z)).normalized()                     # fendinebbia
        kit.luce_tonda(luci["Headlights"], Vector((s * f0.x, f0.y, f0.z)) - n_ * 0.004, n_, 0.046, kit.rett_luce("fendinebbia"), seg=14, spessore=0.014,
                       bombatura=0.008, anelli=2)
        u, w = Vector((-n_.y, n_.x, 0)).normalized(), Vector((0, 0, 1))
        g = [Vector((s * f0.x, f0.y, f0.z)) + (u * math.cos(a) + w * math.sin(a)) * 0.053 for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
        ap.filo(g, 0.012, 0.005, True)
        ovale = lambda k: [(s * F.x_fianco(fr["y"] + 0.036 * t, fr["z"] + k * 0.016 * math.sqrt(max(0.0, 1 - t * t))), fr["y"] + 0.036 * t,
                            fr["z"] + k * 0.016 * math.sqrt(max(0.0, 1 - t * t))) for t in (-1, -0.8, -0.4, 0, 0.4, 0.8, 1)]
        n, _ = kit.nastro_3d(ap.src, ovale(-1), ovale(1), 6, 1, 0.006, ARANCIO)                # freccia laterale
        kit.unisci(luci["Headlights"], n)


def fanali(ap, luci):
    """Fanali alti nel montante: fondo scuro, poi rosso, arancio e retromarcia uno sotto l'altro; catarifrangenti bassi."""
    av = [Vector(p) for p in L["fanale_av"]]
    di = [Vector(p) for p in L["portellone"][:9]]

    def a_quota(linea, z):
        for p, q in zip(linea, linea[1:]):
            if q.z <= z <= p.z:
                return p.lerp(q, (p.z - z) / max(p.z - q.z, 1e-6))
        return (linea[0] if z > linea[0].z else linea[-1]).copy()

    def riga(t, zs, stretto=0.0):
        """Linea fra il bordo davanti (t = 0) e quello del portellone (t = 1), alle quote zs."""
        return [tuple(a_quota(av, z).lerp(a_quota(di, z), t)) for z in zs]
    for s in (1, -1):
        zs = [1.315, 1.26, 1.20, 1.13, 1.06, 0.99, 0.93, 0.89, 0.86, 0.842]
        n, _ = kit.nastro_3d(ap.src, lato(riga(0.03, zs), s), lato(riga(0.93, zs), s), 16, 4, 0.004)
        kit.unisci(ap.plastica, n)
        for z1, z0, rett in ((1.262, 1.095, ROSSO), (1.082, 0.985, ARANCIO), (0.970, 0.866, CHIARO)):
            q = np.linspace(z1, z0, 6)
            tondo = lambda z: 0.10 * abs((z - (z0 + z1) / 2) / ((z1 - z0) / 2)) ** 3           # angoli smussati
            a = [riga(0.20 + tondo(z), [z])[0] for z in q]
            b = [riga(0.82 - tondo(z), [z])[0] for z in q]
            n, _ = kit.nastro_3d(ap.src, lato(a, s), lato(b, s), 6, 3, 0.011, rett)
            kit.unisci(luci["Taillights"], n)
        cat = lambda z: [(s * x, y, z) for x, y in ((0.757, 2.112), (0.732, 2.150), (0.70, 2.182), (0.645, 2.225))]
        n, _ = kit.nastro_3d(ap.src, cat(0.437), cat(0.474), 6, 1, 0.006, ROSSO)
        kit.unisci(luci["Taillights"], n)
    al = BVHTree.FromBMesh(ap.src)                                           # terza luce stop, in cima al lunotto
    st = []
    for z in (1.303, 1.321):
        st.append([tuple(al.ray_cast(Vector((float(x), 4, z)), Vector((0, -1, 0)))[0]) for x in np.linspace(-0.27, 0.27, 7)])
    n, _ = kit.nastro_3d(ap.src, st[0], st[1], 6, 1, 0.008, ROSSO)
    kit.unisci(luci["Taillights"], n)


def mascherina(ap):
    """Cornice ovale scura, traversa in mezzo e montante centrale liscio (senza stemma)."""
    al = BVHTree.FromBMesh(ap.src)
    su = lambda x, z: tuple(al.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0])
    giro = [su(x, z) for x, z in GRIGLIA[1:-1]] + [su(-x, z) for x, z in reversed(GRIGLIA[1:-1])]
    ap.fascia(giro, 0.022, 0.006, True)
    y = giro[0][1]
    kit.scatola(ap.plastica, -0.032, 0.032, y - 0.006, y + 0.04, 0.572, 0.640, smusso=0.005)
    kit.scatola(ap.plastica, -0.215, 0.215, y + 0.004, y + 0.03, 0.600, 0.612)
    for s in (1, -1):                                                        # traverse della presa d'aria
        kit.scatola(ap.plastica, *sorted((s * 0.05, s * 0.46)), -2.120, -2.100, 0.362, 0.374)


def maniglie(ap):
    """Maniglie scure delle quattro porte: la conca (un tondo nero) e la barra staccata."""
    for m in P["maniglie"]:
        (y0, y1), (z0, z1), (yc, zc, r) = m["y"], m["z"], m["conca"]
        for s in (1, -1):
            d = kit.decalco(ap.src, kit.cerchio(yc, zc, r * 0.86, 12), "fianco", s, scostamento=0.002, anelli=1)
            if d:
                kit.unisci(ap.nero, d[0])
            anelli = []
            for t, k in ((0.0, 0.45), (0.06, 0.9), (0.2, 1.0), (0.8, 1.0), (0.95, 0.85), (1.0, 0.45)):
                y = y0 + (y1 - y0) * t
                x, h, zm = F.x_fianco(y, zc), (z1 - z0) / 2 * k, (z0 + z1) / 2
                anelli.append([(s * (x + a), y, zm + b * h) for a, b in ((0.004, -0.9), (0.022, -1.0), (0.030, -0.3), (0.028, 0.6), (0.018, 1.0), (0.004, 0.9))])
            kit.unisci(ap.plastica, kit.loft(anelli))


def barre(ap):
    """Barre sul tetto: due lame scure inclinate, col piede davanti e quello dietro che scende sul montante."""
    sopra = F.morbida([(0.19, 1.405), (0.30, 1.448), (0.40, 1.472), (0.50, 1.486), (0.80, 1.496), (1.2, 1.488), (1.6, 1.470), (1.7, 1.456), (1.78, 1.420), (1.84, 1.365)])
    sotto = F.morbida([(0.19, 1.392), (0.38, 1.400), (0.44, 1.436), (0.60, 1.447), (1.0, 1.450), (1.6, 1.424), (1.66, 1.412), (1.70, 1.380), (1.78, 1.345), (1.84, 1.300)])
    x_c = F.morbida([(0.19, 0.500), (0.44, 0.482), (0.8, 0.474), (1.55, 0.474), (1.70, 0.492), (1.78, 0.525), (1.84, 0.555)])
    for s in (1, -1):
        anelli = []
        for y in (0.19, 0.24, 0.30, 0.38, 0.44, 0.52, 0.70, 0.95, 1.25, 1.50, 1.62, 1.68, 1.73, 1.78, 1.84):
            a, b, x = sopra(y), sotto(y), x_c(y)
            pende = 0.55 * (a - b)                                           # la lama pende verso il centro del tetto
            anelli.append([(s * (x + dx - pende * (k - 0.35)), y, b + (a - b) * k) for dx, k in
                           ((-0.014, 0.0), (0.016, 0.0), (0.018, 0.5), (0.010, 0.92), (0.0, 1.0), (-0.010, 0.90), (-0.016, 0.5))])
        kit.unisci(ap.plastica, kit.loft(anelli))


def accessori(ap):
    """Specchietti, tergicristalli, spruzzini, antenna, maniglia del portellone."""
    specchi = bmesh.new()
    bm = ap.plastica
    for s in (1, -1):
        faccia = [(0.803, 0.945), (0.84, 0.930), (0.90, 0.926), (0.965, 0.933), (0.992, 0.955), (0.995, 0.985), (0.975, 1.022), (0.94, 1.041), (0.87, 1.044), (0.82, 1.034), (0.803, 1.0)]
        cx, cz = 0.900, 0.985
        fette = [(-0.592, 0.0, 0.96), (-0.600, 0.0, 1.0), (-0.640, 0.0, 0.98), (-0.680, -0.006, 0.86), (-0.708, -0.018, 0.64), (-0.722, -0.030, 0.36)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.84), -0.5905, cz + (z - cz) * 0.80)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.745, 0.925), (-0.63, 0.922), (-0.62, 0.960), (-0.66, 0.985), (-0.72, 0.972)]                      # braccio
        fuori = [(-0.690, 0.940), (-0.628, 0.938), (-0.622, 0.960), (-0.650, 0.975), (-0.685, 0.968)]
        kit.unisci(bm, kit.loft([[(s * 0.770, y, z) for y, z in base], [(s * 0.845, y, z) for y, z in fuori]]))
    al = BVHTree.FromBMesh(ap.src)

    def su(x, y, h):                         # punto sopra la lamiera intera, visto dall'alto
        hit, no, _, _ = al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return hit + no * h
    for perno, lama in (((-0.05, -1.055), [(0.06, -1.012), (0.22, -0.990), (0.42, -0.948), (0.61, -0.892)]),
                        ((-0.52, -1.010), [(-0.60, -0.925), (-0.42, -0.957), (-0.22, -0.972), (0.0, -0.975)])):
        q = [su(x, y, 0.014) for x, y in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.008, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.018), q[1] + Vector((0, 0, 0.004)), 0.010, seg=5, r2=0.007)
        kit.tubo(ap.nero, su(*perno, -0.01), su(*perno, 0.026), 0.016, seg=6)
    dietro = lambda x, z, h: (lambda r: r[0] + r[1] * h)(al.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0))))
    q = [dietro(x, z, 0.014) for x, z in ((0.43, 0.988), (0.28, 0.992), (0.14, 0.990), (0.05, 0.982))]
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.008, seg=4)
    kit.tubo(ap.nero, dietro(0.06, 0.925, 0.016), q[2] + Vector((0, 0.004, 0)), 0.013, seg=5, r2=0.008)
    kit.disco(ap.nero, dietro(0.06, 0.925, 0.012), (0, 1, 0.05), 0.024, seg=10, spessore=0.03)
    xs = np.linspace(-0.34, 0.34, 11)                                        # maniglia sopra la targa: un rigonfio ad arco
    arco = lambda x: 0.842 + 0.062 * (1 - abs(x / 0.345) ** 3)
    n, _ = kit.nastro_3d(ap.src, [tuple(dietro(float(x), 0.836, 0)) for x in xs], [tuple(dietro(float(x), arco(x), 0)) for x in xs], 10, 2, 0.013)
    kit.unisci(bm, n)
    for x in (-0.25, 0.25):                                                  # spruzzini sul cofano
        kit.disco(ap.nero, su(x, -1.265, 0.002), (0, -0.2, 1), 0.012, seg=8, spessore=0.010)
    b = su(0.0, -0.215, 0.0)                                                 # antenna
    kit.tubo(ap.nero, b, b + Vector((0, 0.03, 0.028)), 0.017, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.028, 0.026)), b + Vector((0, 0.27, 0.26)), 0.005, seg=5, r2=0.003)
    return specchi


def interni(off):
    """Sedili coi poggiatesta, divano, plancia, volante a sinistra, leva, tendalino del baule, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.11, s * 0.62))
        kit.prisma(bm, [(-0.33, 0.28), (0.16, 0.28), (0.20, 0.46), (-0.33, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.12, 0.44), (0.27, 0.44), (0.44, 0.98), (0.31, 1.00)], 0, *xs)
        kit.prisma(bm, [(0.37, 1.02), (0.46, 1.01), (0.49, 1.16), (0.41, 1.17)], 0, *sorted((s * 0.25, s * 0.48)))
        kit.scatola(bm, *sorted((s * 0.735, s * 0.752)), -0.80, 1.05, 0.26, 0.86)
        kit.prisma(bm, [(1.22, 0.99), (1.30, 0.98), (1.32, 1.08), (1.25, 1.09)], 0, *sorted((s * 0.24, s * 0.46)))
        kit.scatola(bm, *sorted((s * 0.60, s * 0.70)), 1.62, 2.05, 0.30, 0.88)                  # fianchi del baule
    kit.prisma(bm, [(0.66, 0.28), (1.10, 0.28), (1.10, 0.47), (0.64, 0.50)], 0, -0.66, 0.66)
    kit.prisma(bm, [(1.05, 0.45), (1.19, 0.45), (1.32, 0.96), (1.20, 0.98)], 0, -0.62, 0.62)
    kit.prisma(bm, [(-0.96, 0.60), (-0.60, 0.60), (-0.56, 0.82), (-0.66, 0.91), (-0.96, 0.92)], 0, -0.67, 0.67)
    kit.prisma(bm, [(-0.68, 0.90), (-0.56, 0.88), (-0.60, 0.96), (-0.72, 0.965)], 0, 0.15, 0.56)                      # palpebra
    kit.scatola(bm, -0.60, 0.60, 1.30, 2.06, 0.905, 0.930)                                    # tendalino
    kit.scatola(bm, -0.60, 0.60, 1.10, 2.08, 0.30, 0.315)                                     # piano del baule
    kit.scatola(bm, -0.09, 0.09, -0.62, 0.55, 0.25, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.62, 0.35), (-0.44, 0.35), (-0.56, 0.72), (-0.62, 0.72)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.74, 0.74, -0.88, 0.90, 0.244, 0.256)
    kit.scatola(bm, -0.72, 0.72, -0.90, -0.88, 0.244, 0.70)
    kit.scatola(bm, -0.48, 0.48, 0.90, 1.70, 0.244, 0.256)
    kit.tubo(bm, (0.0, -0.36, 0.34), (0.0, -0.28, 0.58), 0.012, seg=6)
    ce = Vector((0.36, -0.40, 0.88))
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
    kit.scatola(bm, -0.12, 0.12, -0.42, -0.395, 1.215, 1.285, smusso=0.01)
    kit.tubo(bm, (0.0, -0.41, 1.28), (0.0, -0.40, 1.31), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_marea")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.76)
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
    print("[marea] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    bm.normal_update()
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 32, pesata=True)
    ruote(off)
    if not BLOCCO:
        fili(ap)
        fari(ap, luci)
        fanali(ap, luci)
        mascherina(ap)
        maniglie(ap)
        barre(ap)
        specchi = accessori(ap)
        for b in (ap.nero, ap.plastica):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.uv_scatola(specchi, specchi.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.unisci(ap.plastica, specchi, 1)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto"), off.m("cromo")), 40)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(2.222, 0.690), (2.228, 0.690), (2.228, 0.800), (2.222, 0.800)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-2.176, 0.405), (-2.166, 0.405), (-2.166, 0.515), (-2.176, 0.515)], 0, -0.18, 0.18)
        r = D["ruote"]
        kit.sottoscocca(off, -1.75, 1.95, lambda y: 0.66, lambda y: F.RIGHE[0](F.S(0.8, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.16)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
