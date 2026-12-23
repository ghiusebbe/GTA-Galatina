"""Ricetta: Lancetta Flavio, berlina italiana a tre volumi del 1971, quattro porte (veicolo 585 del gioco), fatta da zero
coi riferimenti trovati online. E' l'ultima serie: scudo grande in mezzo alla mascherina e quattro fari tondi.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, CC BY 4.0, blueprint 26506, quattro viste alla stessa scala; letto con Tools/tavola_disegno.py
  (calibrazione in lancetta_flavio_tavola.json): linee e misure in lancetta_flavio_disegno.json.
- scheda tecnica (ultimatespecs.com, en.wikipedia.org, aperte e lette): lunghezza 4,58-4,62, larghezza 1,60, altezza
  1,46-1,51 a vuoto (nel disegno 1,40, a pieno carico), passo 2,65, carreggiate 1,32 / 1,28, gomme 165-175 R14, motore
  davanti, trazione davanti.
- foto della stessa serie (italpassion.fr) per quello che il disegno non dice: paraurti cromati con la gomma, cornici cromate
  dei vetri, listelli neri della mascherina, colori dei fanali, cerchi con la coppa. Guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in lancetta_flavio_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, mascherina, feritoie) e i
pezzi appoggiati alla lamiera: paraurti, scudo, fari, fanali, cromature, fili delle porte. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/lancetta_flavio.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/lancetta_flavio.py                 zip in Modelli/veicoli_esterni/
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
import lancetta_flavio_forma as F            # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, fondi), plastica grigio scura
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_Fairheaven_Hubcaps"         # lamiera con le asole e la coppa liscia grande, come il vero
BLOCCO = "blocco" in kit.argomenti()
DENTRO = 0.48                                # fin dove entrano i passaruota
ARCHI = [(D["archi"]["ant"]["y"], D["archi"]["ant"]["z"], D["archi"]["ant"]["r"], DENTRO),
         (D["archi"]["post"]["y"], D["archi"]["post"]["z"], D["archi"]["post"]["r"], DENTRO, D["archi"]["post"]["giro"])]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo(list(q) + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
FARO = kit.rett_luce("faro_tondo")
ROSSO, CHIARO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(560, 1690, 960, 1770), LUCE(1080, 880, 1220, 980)
_pianta = lambda nome: (lambda t: lambda x: float(np.interp(abs(x), t[0], t[1])))(tuple(np.array(sorted(D[nome])).T))
y_muso, y_coda = _pianta("muso_pianta"), _pianta("coda_pianta")             # contorno di muso e coda da sopra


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
        if zona == "sopra" and i < 3 and -0.80 < y < 1.12:
            m = PORTE
        elif zona == "sopra" and -1.0 < y < -0.46 and i >= 4:
            m = CRISTALLO
        elif zona == "sopra" and 0.96 < y < 1.50 and i >= 4:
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
        print("[flavio] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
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


def pieghe(bm):
    """Marca vive le pieghe della lamiera: lo scalino della riga sul fianco, il dosso e il labbro del cofano, il bordo della coda."""
    muso, coda = L["cofano_muso"], L["coda_su"]

    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        s = F.S(x, y)
        if -1.95 < y < 2.10 and x > 0.6:
            h = z - F.z_riga(s)
            return "giu" if abs(h + 0.002) < 0.0012 else "su" if abs(h - 0.003) < 0.0012 else None
        if -2.06 < y < -1.10 and z > 0.8 and abs(x - F._px(y)) < 0.004:
            return "dosso"
        if z > 0.8 and (y < -2.0 and abs(y - float(np.interp(x, *np.array(sorted((p[0], p[1]) for p in muso)).T))) < 0.003 or
                        y > 2.12 and abs(y - float(np.interp(x, *np.array(sorted((p[0], p[1]) for p in coda)).T))) < 0.003):
            return "labbro"
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and (a != "dosso" or abs(e.verts[0].co.y - e.verts[1].co.y) > 0.01):
            e.smooth = False


def finestre(off, bm):
    """Fondo nero dei finestrini (ci stanno sopra le cornici cromate), poi i vetri."""
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(P["cornice"]), "fianco", s, lambda f: f.material_index in (0, PORTE) and c(f).x * s > 0.4 and c(f).z > 0.86
                                  and f.normal.x * s > 0.3, convesso=True):
            f.material_index = NERO
    prove = [("Windshield", doppio([(x, z) for x, _, z in L["parabrezza_vetro"]]), "fronte", 1,
              lambda f: f.material_index == CRISTALLO and f.normal.y < -0.1),
             ("Glass_Rear", doppio([(x, z) for x, _, z in L["lunotto_vetro"]]), "dietro", 1,   # non da sopra: lì il bordo alto è concavo
              lambda f: f.material_index == LUNOTTO and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: f.material_index == NERO and c(f).x * s > 0.4 and c(f).z > 0.90 and -0.74 < c(f).y < 1.06 and f.normal.x * s > 0.3
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_ant", "deflettore")]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore_post")]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0


def tagli(bm):
    """Muso: il vano nero della mascherina, da un faro all'altro, e le due feritoie sotto."""
    fr = D["fronte"]
    kit.incavo_vista(bm, doppio(fr["cornice"]), "fronte", fondo=0.045, bordo=0.003,
                     scelta=lambda f: c(f).y < -1.95 and 0.5 < c(f).z < 0.83 and f.normal.y < -0.2, convesso=True)
    (x0, x1), (z0, z1) = fr["feritoia"]["x"], fr["feritoia"]["z"]
    for s in (1, -1):
        kit.incavo_vista(bm, kit.riquadro(min(s * x0, s * x1), z0, max(s * x0, s * x1), z1, 0.008), "fronte", fondo=0.015, bordo=0.002,
                         scelta=lambda f: c(f).y < -1.95 and 0.45 < c(f).z < 0.60 and f.normal.y < -0.3, convesso=True)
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


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, gronda."""
    return L["porta_ant"] + L["porta_giu"][1:3] + L["montante_b"][1:] + [p for p in reversed(L["gronda"]) if -0.72 < p[1] < 0.10]


class Appoggio:
    """I pezzi sottili sopra la lamiera intera, divisi per materiale."""

    def __init__(self, liscia):
        self.src = liscia
        self.nero, self.plastica, self.cromo, self.vernice = (bmesh.new() for _ in range(4))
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


def _fra(pts, a, b):
    return [p for p in pts if a < p[1] < b]


def fili(ap):
    """Fessure: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)))
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.007), 0.007, 0.0060, True, 0.034)     # tratti corti: quelli lunghi e stretti il taglio dello sportello li butta
        ap.filo(rada(lato([(x, y + 0.010, z) for x, y, z in L["montante_b"]], s)))
        ap.filo(rada(lato([(0.757, 0.140, 0.316)] + L["porta_giu"][3:], s)))
        ap.filo(rada(lato(L["porta_post"], s)))
        ap.filo(rada(lato([(x, y, z - 0.004) for x, y, z in _fra(L["gronda"], 0.15, 1.06)], s)), 0.007, 0.0035)
        ap.filo(rada(lato(L["baule"][1:], s)))
        ap.filo(rada(lato(L["baule"][-1:] + L["baule_giu"] + L["baule_basso"], s)))
        for a in (D["archi"]["ant"], D["archi"]["post"]):                                     # labbro dei passaruota, in tinta
            if "giro" in a:
                q = np.array(a["giro"][2:-2])
                t = np.gradient(q, axis=0)
                q = q + np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None] * 0.011
            else:
                q = [(a["y"] + (a["r"] + 0.012) * math.cos(t), a["z"] + (a["r"] + 0.012) * math.sin(t)) for t in np.linspace(-0.05, math.pi + 0.02, 25)]
            ap._posa(ap.vernice, [(s * F.x_fianco(float(u), float(w)), float(u), float(w)) for u, w in q], 0.022, 0.006, False, 0.10)
    ap.filo(rada(tutta([(x, y + 0.003, z - 0.008) for x, y, z in L["cofano_muso"][:-2]] + [(0.600, -2.084, 0.829), L["cofano"][0]])))
    ap.filo(rada(tutta(L["cofano_fine"])))
    ap.filo(rada(tutta(L["baule_su"])))
    for s in (1, -1):                                                                          # prese d'aria davanti ai vetri
        for y0, y1, x0, x1, n in ((-1.040, -0.965, 0.06, 0.33, 8), (1.462, 1.488, 0.13, 0.28, 5)):
            k = lambda y: [tuple(ap.sopra(s * x, y + 0.10 * x * x * (1 if y0 < 0 else -1))) for x in np.linspace(x0, x1, 5)]
            q, _ = kit.nastro_3d(ap.src, k(y0), k(y1), 4, 1, 0.0025)
            kit.unisci(ap.nero, q)
            if y0 < 0:
                for x in np.linspace(x0 + 0.02, x1 - 0.02, n):
                    d = 0.10 * x * x
                    ap._posa(ap.plastica, [tuple(ap.sopra(s * x, y0 + d + 0.004)), tuple(ap.sopra(s * x, y1 + d - 0.004))], 0.012, 0.005)


def cromature(ap):
    """Cornici dei finestrini, dei vetri davanti e dietro, gronda, listello sotto le porte. I pezzi si fermano al bordo della
    porta davanti: uno a cavallo del taglio dello sportello sparirebbe tutto intero."""
    cor = np.array(P["cornice"])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cor, axis=0), axis=1))]
    fitta = [(float(np.interp(t, d, cor[:, 0])), float(np.interp(t, d, cor[:, 1]))) for t in np.linspace(0, d[-1], 90)]
    t = np.gradient(np.array(fitta), axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    fitta = [(y + 0.009 * tz, z - 0.009 * ty) for (y, z), (ty, tz) in zip(fitta, t)]           # un filo in dentro: il taglio della porta passa accanto
    metti = lambda q, s, largo=0.015, su=0.006: ap.lista(rada([(s * ap.fianco(y, z), y, z) for y, z in q], 0.0015), largo, su)
    for s in (1, -1):
        for y0, y1 in ((-0.712, 0.116), (0.150, 1.05)):
            metti([(y, z) for y, z in fitta if y0 < y < y1 and z > 0.914], s, 0.013)
            metti([(y, 0.9130) for y in np.linspace(max(y0, -0.700), min(y1, 1.018), 6)], s, 0.018, 0.007)
        metti([(-0.448, 0.925), (-0.4100, 1.300)], s, 0.022)                                   # montantini dei deflettori
        metti([(0.742, 0.925), (0.700, 1.285)], s, 0.022)
        metti([(0.1125, 0.925), (0.1125, 1.312)], s, 0.012)
        metti([(0.157, 0.925), (0.157, 1.312)], s, 0.014)
        q = np.array([p for p in L["gronda"] if p[1] > -0.52 and p[2] > 0.92])                  # non sul montante davanti: lì passa il taglio della porta
        t = np.gradient(q[:, 1:], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        gr = [(x - 0.004, y - 0.014 * tz, z + 0.014 * ty) for (x, y, z), (ty, tz) in zip(q, t)]
        ap.lista(rada(lato(gr, s), 0.0015), 0.011, 0.010)
        zl = P["listello"]
        ap.lista([(s * F.x_fianco(y, sum(zl["z"]) / 2), y, sum(zl["z"]) / 2) for y in np.linspace(*zl["y"], 7)], zl["z"][1] - zl["z"][0], 0.008, False, 0.4)
    for nome in ("parabrezza_vetro", "lunotto_vetro"):                                         # il punto si cerca nella vista in cui è tagliato il vetro
        q = L[nome]
        g = []
        for x, y, z in q:
            x, z = x * 1.012, 1.135 + (z - 1.135) * 1.015
            g.append((x, ap.fronte(x, z, 1 if nome[0] == "p" else -1), z))
        ap.lista(rada([(-x, y, z) for x, y, z in g[-2:0:-1]] + g, 0.0015), 0.016, 0.006, True, 0.06)


def _anello(y, x, z, r0, r1, sporge, seg=16):
    """Ghiera tonda del faro: dal fondo al bordo che sporge e di nuovo dentro."""
    bm = bmesh.new()
    giri = [[bm.verts.new((x + r * math.cos(2 * math.pi * i / seg), y + d, z + r * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
            for r, d in ((r1, 0.008), (r1, -sporge * 0.6), ((r0 + r1) / 2, -sporge), (r0, 0.004))]
    for a, b in zip(giri, giri[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.normal_update()
    if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def mascherina(ap, luci):
    """Listelli neri della mascherina, cornice cromata, quattro fari tondi, frecce, ripetitori."""
    fr = D["fronte"]
    cor = fr["cornice"]
    fine = [p for p in cor if p[0] > 0.60]                                                     # estremità tonda: x massima a ogni quota
    x_max = lambda z: float(np.interp(z, *np.array(sorted((h, x) for x, h in fine)).T))
    for s in (1, -1):
        for z in np.linspace(0.624, 0.784, 8):
            corda = 0.088 ** 2 - (z - fr["fari"][1]["z"]) ** 2                                # dove c'è il faro il listello si ferma alla ghiera
            xs = [0.10, 0.22, fr["fari"][1]["x"] - math.sqrt(corda)] if corda > 0 else [0.10, 0.25, 0.40, 0.52, x_max(z) - 0.008]
            fette = [[(s * x, y_muso(x) + d, z + h) for d, h in ((0.013, -0.0035), (0.011, 0.0035), (0.030, 0.0035), (0.030, -0.0035))] for x in xs]
            kit.unisci(ap.plastica, kit.loft(fette))
        giro = [(s * x, ap.fronte(s * x, z), z) for x, z in cor if x > 0.12]
        ap.lista(giro, 0.013, 0.007, False, 0.12)
        for f in fr["fari"]:
            y = y_muso(f["x"] + 0.03) + 0.004
            kit.unisci(ap.cromo, _anello(y, s * f["x"], f["z"], f["r"] - 0.001, f["r"] + 0.011, 0.008))
            kit.luce_tonda(luci["Headlights"], (s * f["x"], y + 0.002, f["z"]), (0, -1, 0), f["r"], FARO, seg=16, spessore=0.02, bombatura=0.012, anelli=2)
        (x0, x1), (z0, z1) = fr["freccia"]["x"], fr["freccia"]["z"]                            # indicatori, girano sull'angolo
        s0, sm, s1 = F.S(x0, y_muso(x0)), F.S(0.690, -2.070), F.S(0.746, -1.985)
        for a, b, n, rett in ((s0, sm, 4, CHIARO), (sm, s1, 4, ARANCIO)):
            r = lambda z: [F.sotto(t, z) for t in np.linspace(a, b, n + 1)]
            q, _ = kit.nastro_3d(ap.src, lato(r(z0), s), lato(r(z1), s), n, 2, 0.013, rett)
            kit.unisci(luci["Headlights"], q)
        g = [F.sotto(t, z0) for t in np.linspace(s0, s1, 8)] + [F.sotto(t, z1) for t in np.linspace(s1, s0, 8)]
        ap.lista(lato(g, s), 0.007, 0.012, True)
        q = P["freccia_lato"]
        r = lambda z, k=0.0: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(q["y"][0] + k, q["y"][1] - k, 5)]
        n, _ = kit.nastro_3d(ap.src, r(q["z"][0], 0.012), r(q["z"][1], 0.012), 4, 1, 0.010, ARANCIO)
        kit.unisci(luci["Headlights"], n)
        ap.lista(r(q["z"][0]) + r(q["z"][1])[::-1], 0.006, 0.007, True)


def scudo(ap):
    """Lo scudo grande in mezzo: cornice cromata che sporge dal muso, fondo nero, rete di barrette."""
    pts = D["fronte"]["scudo"]
    bordo = [(-x, z) for x, z in reversed(pts[1:-1])] + [(x, z) for x, z in pts]
    y_di = lambda z: float(np.interp(z, (0.54, 0.60, 0.70, 0.80, 0.852), (-2.137, -2.146, -2.153, -2.157, -2.157)))
    cz = 0.72
    n = len(bordo)
    bm = bmesh.new()
    anelli = []
    for k, d in ((1.0, 0.027), (1.0, 0.002), (0.975, -0.005), (0.905, -0.005), (0.885, 0.006)):
        anelli.append([bm.verts.new((x * k, y_di(z) + d, cz + (z - cz) * (1 - (1 - k) * 0.9))) for x, z in bordo])
    for a, b in zip(anelli, anelli[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.normal_update()
    if sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(ap.cromo, bm)
    t = np.array(sorted((cz + (z - cz) * 0.93, x * 0.93) for x, z in pts[2:])).T      # senza il bordo di sopra, che è quasi piano
    largo = lambda z: float(np.interp(z, *t))
    zz = [float(q) for q in np.linspace(t[0][0], t[0][-1], 9)]
    bm = bmesh.new()
    vv = [[bm.verts.new((k * max(largo(z), 0.004), y_di(z) + 0.006, z)) for k in (-1, 0, 1)] for z in zz]
    for a, b in zip(vv, vv[1:]):
        for i in (0, 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(ap.nero, bm)
    for z in np.arange(0.585, 0.825, 0.021):
        kit.scatola(ap.plastica, -largo(z), largo(z), y_di(z) + 0.0015, y_di(z) + 0.007, z - 0.003, z + 0.003)
    for x in (-0.105, -0.07, -0.035, 0.0, 0.035, 0.07, 0.105):
        zb = next((float(z) for z in np.arange(0.565, 0.8, 0.005) if largo(z) > abs(x)), 0.6)
        q = [(-0.0025, zb), (0.0025, zb), (0.0025, 0.832), (-0.0025, 0.832)]
        kit.unisci(ap.plastica, kit.loft([[(x + dx, y_di(z) + d, z) for dx, z in q] for d in (0.0025, 0.007)]))


def paraurti(ap, off):
    """Lame cromate che girano sugli angoli, col gradino sotto e la striscia di gomma."""
    for k, segno in (("ant", -1), ("post", 1)):
        q = D["paraurti"][k]
        (a0, a1), (b0, b1) = q["su"], q["giu"]
        pi = np.array([(-x, y) for x, y in reversed(q["pianta"][1:])] + [(x, y) for x, y in q["pianta"]])
        t = np.gradient(pi, axis=0)
        n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
        if (n[:, 1] * segno).sum() < 0:
            n = -n
        zm = a0 + (a1 - a0) * 0.5
        lama = [(-0.045, a1 - 0.006), (-0.020, a1), (-0.005, a1 - 0.007), (0.0, zm + 0.010), (0.0, zm - 0.012), (-0.006, a0 + 0.003), (-0.016, a0 - 0.002),
                (-0.018, b0 + 0.012), (-0.030, b0), (-0.050, b0 + 0.004)]
        fetta = lambda prof, i: [(pi[i][0] + n[i][0] * d, pi[i][1] + n[i][1] * d, z) for d, z in prof]
        bm = kit.loft([fetta(lama, i) for i in range(len(pi))])
        gomma = [(-0.004, zm - 0.010), (0.006, zm - 0.008), (0.006, zm + 0.008), (-0.004, zm + 0.010)]
        g = kit.loft([fetta(gomma, i) for i in range(1, len(pi) - 1)])
        for s in (1, -1):                                                                     # staffe
            y0, y1 = (-2.145, -2.05) if segno < 0 else (2.05, 2.300)
            kit.scatola(g, *sorted((s * 0.40, s * 0.45)), y0, y1, b0 + 0.020, a0)
        for b in (bm, g):
            b.normal_update()
        kit.uv_scatola(bm, bm.faces)
        kit.uv_punto(g, g.faces)
        kit.unisci(bm, g, 1)
        kit.liscia(off.oggetto("Bumper_Front" if segno < 0 else "Bumper_Rear", bm, off.m("cromo"), off.m("fessura")), 40)


def coda(ap, luci):
    """Fanali che sporgono (ambra e bianco sopra, rosso sotto) con la cornice, serratura, luci della targa, dosso del baule."""
    di = D["dietro"]
    (x0, x1), (z0, zm, z1), xt = di["fanale"]["x"], di["fanale"]["z"], di["fanale"]["taglio"]
    sx = lambda x: F.S(x, y_coda(x))
    for s in (1, -1):
        for a, b, za, zb, rett, n in ((x0, xt, zm + 0.002, z1, CHIARO, 2), (xt, x1, zm + 0.002, z1, ARANCIO, 5), (x0, x1, z0, zm - 0.002, ROSSO, 7)):
            r = lambda z: [(F.sopra if z > F.z_riga(t) else F.sotto)(t, z) for t in np.linspace(sx(a), sx(b), n + 1)]
            q, _ = kit.nastro_3d(ap.src, lato(r(za), s), lato(r(zb), s), n, 1, 0.022, rett)
            kit.unisci(luci["Taillights"], q)
        r = lambda z: [(F.sopra if z > F.z_riga(t) else F.sotto)(t, z) for t in np.linspace(sx(x0 - 0.004), sx(x1 + 0.002), 9)]
        ap.lista(lato(r(z0 - 0.004) + r(z1 + 0.004)[::-1], s), 0.011, 0.018, True)
        a, b, za, zb = di["luce_targa"]
        kit.scatola(ap.cromo, *sorted((s * a, s * b)), 2.240, 2.275, za - 0.002, zb, smusso=0.004)
    x, z, r = di["serratura"]
    kit.disco(ap.cromo, (x, 2.264, z), (0, 1, 0), r, seg=10, spessore=0.010)
    riga = lambda k: [tuple(ap.sopra(k * w, y)) for y, w in ((1.63, 0.180), (1.75, 0.177), (1.90, 0.173), (2.05, 0.168), (2.17, 0.163), (2.245, 0.160))]
    q, _ = kit.nastro_3d(ap.src, riga(-1), riga(1), 6, 4, 0.0045)
    kit.unisci(ap.vernice, q)
    q = P["scarico"]
    kit.tubo(ap.cromo, (q["x"], q["y"][0], q["z"]), (q["x"], q["y"][1] + 0.03, q["z"]), q["r"] + 0.004, seg=10)
    kit.disco(ap.nero, (q["x"], q["y"][1] + 0.031, q["z"]), (0, 1, 0), q["r"], seg=10, spessore=0.002)


def accessori(ap):
    """Maniglie cromate col pulsante, specchietto tondo sulla porta di guida, tergicristalli."""
    for m in P["maniglie"]:
        (y0, y1), (z0, z1) = m["y"], m["z"]
        zm = (z0 + z1) / 2
        for s in (1, -1):
            fette = []
            for t, k, su in ((0.0, 0.7, 0.010), (0.10, 1.0, 0.020), (0.35, 0.9, 0.024), (0.70, 0.9, 0.024), (0.80, 1.05, 0.024), (0.97, 1.05, 0.020), (1.0, 0.7, 0.010)):
                y = y0 + (y1 - y0) * t
                h = (z1 - z0) / 2 * k
                fette.append([(s * (F.x_fianco(y, zm + dz * h) + d), y, zm + dz * h) for dz, d in ((-1, -0.004), (-1, su * 0.6), (-0.4, su), (0.4, su), (1, su * 0.6), (1, -0.004))])
            kit.unisci(ap.cromo, kit.loft(fette))
    q = P["specchio"]
    (x0, x1), (z0, z1), y = q["x"], q["z"], q["y"]
    cx, cz, rx, rz = (x0 + x1) / 2 + 0.008, (z0 + z1) / 2, (x1 - x0) / 2 - 0.008, (z1 - z0) / 2
    ovale = lambda k: [(cx + rx * k * math.copysign(abs(math.cos(t)) ** 0.75, math.cos(t)), cz + rz * k * math.copysign(abs(math.sin(t)) ** 0.75, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
    kit.unisci(ap.cromo, kit.loft([[(x, y + d, z) for x, z in ovale(k)] for d, k in ((0.004, 0.94), (0.0, 1.0), (-0.012, 1.0), (-0.030, 0.82), (-0.042, 0.45))]))
    f = [ap.plastica.verts.new((x, y + 0.0055, z)) for x, z in ovale(0.88)]
    f = ap.plastica.faces.new(f)
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    base = (ap.fianco(-0.50, 0.905) - 0.004, -0.500, 0.900)
    kit.tubo(ap.cromo, base, (base[0] + 0.012, base[1], base[2] + 0.010), 0.020, seg=8, r2=0.012)
    kit.tubo(ap.cromo, (base[0] + 0.006, base[1], base[2] + 0.004), (cx - 0.02, y - 0.022, cz - 0.010), 0.008, seg=6)
    for perno, lama in (((0.14, -0.975), [(0.17, -0.905), (0.32, -0.885), (0.46, -0.850), (0.585, -0.795)]),
                        ((-0.42, -0.935), [(-0.40, -0.870), (-0.27, -0.893), (-0.12, -0.908), (0.05, -0.912)])):
        q = [ap.sopra(x, y, 0.014) for x, y in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.cromo, ap.sopra(*perno, 0.016), q[1] + Vector((0, 0, 0.004)), 0.008, seg=5, r2=0.006)
        kit.tubo(ap.cromo, ap.sopra(*perno, -0.01), ap.sopra(*perno, 0.022), 0.013, seg=6)


def interni(off):
    """Sedili coi poggiatesta davanti, divano, plancia, volante a sinistra, leva, ripiano dietro, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.58))
        kit.prisma(bm, [(-0.30, 0.28), (0.19, 0.28), (0.23, 0.46), (-0.30, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.15, 0.44), (0.30, 0.44), (0.46, 0.96), (0.33, 0.98)], 0, *xs)
        kit.prisma(bm, [(0.39, 1.00), (0.48, 0.99), (0.51, 1.13), (0.43, 1.14)], 0, *sorted((s * 0.25, s * 0.48)))
        kit.scatola(bm, *sorted((s * 0.700, s * 0.715)), -0.74, 0.90, 0.26, 0.86)
    kit.prisma(bm, [(0.64, 0.28), (1.06, 0.28), (1.06, 0.46), (0.62, 0.49)], 0, -0.46, 0.46)                            # fra i passaruota
    kit.prisma(bm, [(1.00, 0.44), (1.13, 0.44), (1.18, 0.69), (1.05, 0.69)], 0, -0.46, 0.46)
    kit.prisma(bm, [(1.05, 0.69), (1.18, 0.69), (1.23, 0.92), (1.11, 0.94)], 0, -0.60, 0.60)
    kit.prisma(bm, [(-0.88, 0.60), (-0.54, 0.60), (-0.50, 0.80), (-0.60, 0.89), (-0.86, 0.90)], 0, -0.64, 0.64)
    kit.prisma(bm, [(-0.62, 0.88), (-0.50, 0.86), (-0.54, 0.935), (-0.66, 0.94)], 0, 0.15, 0.58)                      # palpebra
    kit.scatola(bm, -0.58, 0.58, 1.18, 1.38, 0.890, 0.905)                                    # ripiano
    kit.scatola(bm, -0.09, 0.09, -0.58, 0.58, 0.25, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.58, 0.35), (-0.40, 0.35), (-0.52, 0.72), (-0.58, 0.72)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.70, 0.70, -0.80, 0.90, 0.250, 0.262)
    kit.scatola(bm, -0.69, 0.69, -0.82, -0.80, 0.250, 0.70)
    kit.tubo(bm, (0.0, -0.32, 0.34), (0.0, -0.24, 0.58), 0.012, seg=6)
    ce = Vector((0.36, -0.34, 0.84))
    n = Vector((0.0, 0.90, 0.43)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.188 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.188, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.06, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.26, 0.03, seg=6)
    kit.scatola(bm, -0.12, 0.12, -0.40, -0.375, 1.185, 1.245, smusso=0.01)
    kit.tubo(bm, (0.0, -0.39, 1.240), (0.0, -0.375, 1.285), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("lancetta_flavio")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano luci, fili e cromature
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.70)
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
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")    # se no l'FBX fa schegge
    print("[flavio] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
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
        mascherina(ap, luci)
        scudo(ap)
        coda(ap, luci)
        accessori(ap)
        for b in (ap.nero, ap.plastica, ap.cromo, ap.vernice):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.uv_scatola(ap.cromo, ap.cromo.faces)
        kit.uv_scatola(ap.vernice, ap.vernice.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto")), 40)
        kit.liscia(off.oggetto("Body_Chrome", ap.cromo, off.m("cromo")), 40)
        kit.liscia(off.oggetto("Body_Arches", ap.vernice, off.m("corpo")), 40)
        interni(off)
        x0, x1, z0, z1 = D["dietro"]["targa"]
        kit.scatola(luci["Numberplate_Rear"], x0, x1, 2.264, 2.270, z0, z1)
        x0, x1, z0, z1 = D["fronte"]["targa"]
        kit.scatola(luci["Numberplate_Front"], x0, x1, -2.214, -2.206, z0, z1)
        r = D["ruote"]
        kit.sottoscocca(off, -1.72, 1.95, lambda y: 0.62, lambda y: F.fondo(F.S(0.8, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.185)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
