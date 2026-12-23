"""Ricetta: Fiet Cromo, berlina italiana del 1985 a due volumi e mezzo col portellone, cinque porte (veicolo 426 del
gioco), fatta da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegni: getoutlines.com, CC BY 4.0. Fianco e fronte dal blueprint 24978 (prima serie), pianta e coda dal 4589, altezze
  della coda dal 16177 (1985), quote dal 12687; riportati alla stessa scala in una tavola sola e letti con
  Tools/tavola_disegno.py (calibrazione in fiet_cromo_tavola.json): linee e misure in fiet_cromo_disegno.json.
- scheda tecnica (it.wikipedia.org, auto-abc.eu, autozine.org, aperte e lette): lunghezza 4,495, larghezza 1,755, altezza
  1,43, passo 2,66, motore davanti di traverso, trazione davanti. Dal disegno: 4,52 coi paraurti, 1,75, 1,43.
- due foto della prima serie (tre quarti davanti e dietro) per quello che il disegno non dice: colori dei paraurti, righe
  chiare, fanali, cerchi con l'anello di finestrelle. Guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_cromo_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, mascherina, targa) e i pezzi
appoggiati alla lamiera: fari, fanali, fili delle porte, fasce, righe chiare. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_cromo.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_cromo.py                 zip in Modelli/veicoli_esterni/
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
import fiet_cromo_forma as F                 # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, bordi dei vetri), plastica grigio scura
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_ClassicHubcaps"             # disco pieno con l'anello di finestrelle sul bordo, come il vero
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.50) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo(list(q) + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
VETRO_FARO = kit.rett_luce("faro_rettangolare")
ROSSO, CHIARO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(560, 1690, 960, 1770), LUCE(1080, 880, 1220, 980)
Y_RUOTE = (-1.333, 1.327)                    # fra i passaruota la riga di sotto è la soglia nera, fuori è il paraurti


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
            porte = Y_RUOTE[0] < y < Y_RUOTE[1]
            if (i == 0 and porte) or (i in (2, 3) and not porte):
                m = PLASTICA                                                # soglie sotto le porte, fascia alta dei paraurti
        elif zona == "sopra" and i < 3 and -0.85 < y < 1.27:
            m = PORTE
        elif zona == "sopra" and -1.12 < y < -0.29 and (i >= 4 or y < -0.85):
            m = CRISTALLO
        elif zona == "sopra" and 1.10 < y < 2.0 and i >= 4:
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
        print("[cromo] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    """Volta e fondo dei passaruota: le facce sul cilindro del taglio (guardate per centro e direzione: coi vertici di mezzo
    della piega `kit.facce_passaruota` ne salta metà)."""
    for f in bm.faces:
        for y, z, r, fondo in ARCHI:
            d = math.hypot(c(f).y - y, c(f).z - z)
            if d < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
                f.material_index = NERO


def finestre(off, bm):
    """Cornici scure dei vetri, poi i vetri: parabrezza, porte (quella dietro col vetrino fisso), lunotto."""
    for s in (1, -1):
        for k in ("scuro_ant", "scuro_post"):
            for f in kit.taglia_vista(bm, inviluppo(P[k]), "fianco", s, lambda f: f.material_index in (0, PORTE) and c(f).x * s > 0.4 and c(f).z > 0.88
                                      and f.normal.x * s > 0.3, convesso=True):
                f.material_index = NERO
    pb = [(x + (0.03 if y > -0.80 and x > 0.52 else 0.0), y) for x, y, _ in L["parabrezza"]]     # di lato il bordo è già una linea della maglia
    for f in kit.taglia_vista(bm, doppio(pb), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    lu = [(x + (0.03 if y < 1.62 and x > 0.55 else 0.0), y) for x, y, _ in L["lunotto_su"][:3] + L["lunotto"][1:9] + L["lunotto_giu"]]
    for f in kit.taglia_vista(bm, doppio(lu), "sopra", 1, lambda f: f.material_index == LUNOTTO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio([(x, z) for x, _, z in L["parabrezza_vetro"]]), "fronte", 1,
              lambda f: nero(f) and -1.2 < c(f).y < -0.2 and c(f).z > 0.9 and f.normal.y < -0.1),
             ("Glass_Rear", doppio([(x, y) for x, y, _ in L["lunotto_vetro"]]), "sopra", 1,
              lambda f: nero(f) and 1.1 < c(f).y < 1.95 and f.normal.z > 0.3 and c(f).z > 0.95)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.88 and -0.82 < c(f).y < 1.30 and f.normal.x * s > 0.3
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore")]
    kit.apri_vetri(off, bm, prove, convesso=True)


GRIGLIA = [(0.0, 0.738), (0.424, 0.738), (0.424, 0.585), (0.0, 0.585)]
PRESA = [(0.0, 0.392), (0.272, 0.392), (0.290, 0.378), (0.290, 0.290), (0.272, 0.276), (0.0, 0.276)]
FASCIA_CODA = [(0.0, 0.866), (0.752, 0.866), (0.764, 0.80), (0.768, 0.716), (0.0, 0.716)]
VANO_TARGA = [(0.0, 0.850), (0.285, 0.850), (0.285, 0.724), (0.0, 0.724)]


def tagli(bm):
    """Muso: mascherina e presa d'aria. Coda: la fascia scura da un fanale all'altro, col vano della targa."""
    davanti = lambda f: c(f).y < -1.7 and f.normal.y < -0.3
    kit.incavo_vista(bm, doppio(GRIGLIA), "fronte", fondo=0.028, bordo=0.003, scelta=davanti, convesso=True)
    kit.incavo_vista(bm, doppio(PRESA), "fronte", fondo=0.030, bordo=0.004, scelta=davanti, convesso=True)
    dietro = lambda f: c(f).y > 1.9 and f.normal.y > 0.25
    for f in kit.taglia_vista(bm, doppio(FASCIA_CODA), "dietro", 1, dietro, convesso=True):
        f.material_index = NERO
    kit.incavo_vista(bm, doppio(VANO_TARGA), "dietro", fondo=0.018, bordo=0.006, scelta=lambda f: dietro(f) and f.material_index == NERO, convesso=True)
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
    return L["porta_ant"] + L["porta_giu"][1:3] + L["montante_b"][1:] + [p for p in reversed(L["gronda"]) if -0.80 < p[1] < 0.30]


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
        self.nero, self.plastica, self.chiaro, self.vernice = (bmesh.new() for _ in range(4))

    def _posa(self, dove, *a):
        kit.unisci(dove, kit.linea_3d(self.src, *a))

    def filo(self, pts, largo=0.007, su=0.0042, chiusa=False, passo=0.055):
        self._posa(self.nero, pts, largo, su, chiusa, passo)

    def fascia(self, pts, largo, su=0.008, chiusa=False, passo=0.055):
        self._posa(self.plastica, pts, largo, su, chiusa, passo)

    def riga(self, pts, largo=0.010, su=0.010, chiusa=False, passo=0.10):
        """Le righe chiare: in mezzo ai paraurti, sopra la striscia delle porte, sotto i vetri."""
        self._posa(self.chiaro, pts, largo, su, chiusa, passo)


def fili(ap):
    """Fessure, cuciture e guarnizioni: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.007), 0.007, 0.0060, True, 0.034)     # tratti corti: quelli lunghi e stretti il taglio dello sportello li butta
        ap.filo(rada(lato([(x, y + 0.010, z) for x, y, z in L["montante_b"]], s)), passo=0.10)
        ap.filo(rada(lato([(0.832, 0.238, 0.322)] + L["porta_giu"][3:] + L["porta_post"][1:], s)), passo=0.10)
        ap.filo(rada(lato([p for p in L["gronda"] if p[1] > 0.30], s)), 0.007, passo=0.10)
        ap.filo(lato([p for p in L["gronda"] if p[1] < 0.35], s), 0.006, 0.003)
        ap.filo(rada(lato(L["gocciolatoio"][1:], s)), 0.010, 0.003, passo=0.10)               # canalino sul tetto
        ap.filo(rada(lato(L["portellone"] + L["portellone_giu"][:1], s)), 0.008, passo=0.10)
        st = P["striscia"]
        for ya, yb in st["tratti"]:
            zm = lambda y: st["z"][0] + (st["z"][1] - st["z"][0]) * (y + 0.99) / 1.96
            ys = np.linspace(ya, yb, 12 if yb - ya > 0.3 else 4)
            ap.fascia([(s * F.x_fianco(y, zm(y)), y, zm(y)) for y in ys], st["alta"], 0.009, passo=0.12)
            ap.riga([(s * F.x_fianco(y, zm(y) + 0.020), y, zm(y) + 0.020) for y in ys], 0.011, 0.0125, passo=0.12)
        for k, z in (("scuro_ant", (-0.715, 0.180)), ("scuro_post", (0.315, 1.165))):         # filo chiaro sotto i vetri
            sotto = F.morbida([(-0.72, 0.896), (-0.4, 0.899), (0.0, 0.907), (0.17, 0.914), (0.31, 0.918), (0.6, 0.929), (1.1, 0.939), (1.17, 0.944)])
            ys = np.linspace(*z, 9)
            ap.riga([(s * F.x_fianco(y, sotto(y)), y, sotto(y)) for y in ys], 0.009, 0.004, passo=0.14)
        for (y, z, r, _), k in zip(ARCHI, ("ant", "post")):                                   # labbro dei passaruota, in tinta
            a = [t for t in np.linspace(0, math.pi, 25) if z + (r + 0.012) * math.sin(t) > (0.60 if k == "ant" else 0.605)]
            giro = [(y + (r + 0.014) * math.cos(t), z + (r + 0.014) * math.sin(t)) for t in a]
            ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], 0.026, 0.007, False, 0.10)
    ap.filo(rada(tutta(L["paraurti_ant_su"])), 0.007, passo=0.10)
    ap.filo(rada(tutta(L["paraurti_post_su"])), 0.007, passo=0.10)
    ap.filo(rada(tutta(L["portellone_su"])), 0.008, passo=0.10)
    ap.filo(rada(tutta(L["portellone_giu"])), 0.008, passo=0.10)
    ap.riga(rada(tutta(L["filo_ant"])), 0.013, 0.008)
    ap.riga(rada(tutta(L["filo_post"])), 0.013, 0.008)


def _griglia_luce(ap, luci, giu, su, s, nt, rett, sporge=0.008, nw=3):
    n, _ = kit.nastro_3d(ap.src, lato(giu, s), lato(su, s), nt, nw, sporge, rett)
    kit.unisci(luci, n)


def fari(ap, luci):
    fr = P["freccia_lato"]
    for s in (1, -1):
        _griglia_luce(ap, luci["Headlights"], L["faro_giu"], L["faro_su"], s, 8, VETRO_FARO, 0.008, 4)
        _griglia_luce(ap, luci["Headlights"], L["freccia_giu"], L["freccia_su"], s, 6, CHIARO, 0.008, 3)
        giro = L["faro_giu"] + L["freccia_giu"][1:] + (L["faro_su"] + L["freccia_su"][1:])[::-1]
        ap.filo(lato(giro, s), 0.012, 0.0110, True)
        ap.filo(lato([L["faro_giu"][-1], L["faro_su"][-1]], s), 0.010, 0.0115)                # fra il faro e la freccia
        q = lambda z: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(*fr["y"], 5)]
        n, _ = kit.nastro_3d(ap.src, q(fr["z"][0]), q(fr["z"][1]), 4, 1, 0.007, ARANCIO)       # freccia laterale
        kit.unisci(luci["Headlights"], n)


def fanali(ap, luci):
    """Fanali larghi ai lati della fascia scura: sopra freccia e retromarcia, sotto il rosso."""
    al = BVHTree.FromBMesh(ap.src)
    su = lambda x, z: tuple(al.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))[0])
    for s in (1, -1):
        for x0, x1, z0, z1, rett in ((0.742, 0.500, 0.722, 0.778, ROSSO), (0.740, 0.592, 0.788, 0.856, ARANCIO), (0.582, 0.500, 0.788, 0.856, CHIARO)):
            r = lambda z: [su(s * x, z) for x in np.linspace(x0, x1, 7)]
            n, _ = kit.nastro_3d(ap.src, r(z0), r(z1), 6 if x0 - x1 > 0.1 else 2, 2, 0.007, rett)
            kit.unisci(luci["Taillights"], n)


def mascherina(ap):
    """Listelli orizzontali fra i fari e cornice sottile (senza stemma e senza barre)."""
    al = BVHTree.FromBMesh(ap.src)
    for k in range(7):
        z = 0.602 + k * 0.0205
        xs = np.linspace(-0.420, 0.420, 7)
        ys = [al.ray_cast(Vector((float(x), -4, z)), Vector((0, 1, 0)))[0].y for x in xs]
        kit.unisci(ap.plastica, kit.loft([[(float(x), y + 0.006, z - 0.0055), (float(x), y + 0.004, z + 0.0055), (float(x), y + 0.026, z + 0.0055),
                                           (float(x), y + 0.026, z - 0.0055)] for x, y in zip(xs, ys)]))
    for z in (0.305, 0.334, 0.363):                                          # listelli della presa d'aria
        y = al.ray_cast(Vector((0, -4, z)), Vector((0, 1, 0)))[0].y
        kit.scatola(ap.plastica, -0.288, 0.288, y + 0.008, y + 0.03, z - 0.006, z + 0.006)
    su = lambda x, z: tuple(al.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0])
    for s in (1, -1):                                                        # prese piccole ai lati
        n, _ = kit.nastro_3d(ap.src, [su(s * x, 0.318) for x in np.linspace(0.325, 0.490, 5)], [su(s * x, 0.385) for x in np.linspace(0.315, 0.505, 5)], 4, 2, 0.003)
        kit.unisci(ap.nero, n)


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


def accessori(ap):
    """Specchietti, tergicristalli, antenna, scarico, serratura del portellone."""
    specchi = bmesh.new()
    bm = ap.plastica
    for s in (1, -1):
        faccia = [(0.858, 0.948), (0.872, 0.936), (0.93, 0.930), (0.995, 0.936), (1.012, 0.950), (1.017, 0.985), (1.013, 1.015), (0.998, 1.030), (0.94, 1.035),
                  (0.876, 1.030), (0.858, 1.015)]
        cx, cz = 0.937, 0.984
        fette = [(-0.560, 0.0, 0.97), (-0.568, 0.0, 1.0), (-0.625, -0.002, 0.97), (-0.680, -0.008, 0.84), (-0.712, -0.016, 0.64), (-0.724, -0.022, 0.42)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.86), -0.5585, cz + (z - cz) * 0.80)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.700, 0.925), (-0.558, 0.925), (-0.566, 1.028), (-0.590, 1.045), (-0.640, 1.035)]                   # triangolo nell'angolo del vetro
        x = lambda y, z: _x_vetro(ap, y, z)
        kit.unisci(bm, kit.loft([[(s * (x(y, z) - 0.010), y, z) for y, z in base], [(s * (x(y, z) + 0.010), y, z) for y, z in base]]))
        a = [(-0.690, 0.932), (-0.605, 0.930), (-0.605, 0.962), (-0.680, 0.968)]                                        # braccio
        kit.unisci(bm, kit.loft([[(s * 0.790, y, z) for y, z in a], [(s * 0.880, y + 0.008, z + 0.004) for y, z in a]]))
    al = BVHTree.FromBMesh(ap.src)

    def su(x, y, h):                         # punto sopra la lamiera intera, visto dall'alto
        hit, no, _, _ = al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return hit + no * h
    for perno, lama in (((0.02, -1.010), [(0.10, -0.960), (0.26, -0.945), (0.44, -0.918), (0.60, -0.872)]),
                        ((-0.56, -0.965), [(-0.62, -0.868), (-0.44, -0.918), (-0.24, -0.946), (-0.03, -0.955)])):
        q = [su(x, y, 0.014) for x, y in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.008, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.016), q[1] + Vector((0, 0, 0.004)), 0.010, seg=5, r2=0.007)
        kit.tubo(ap.nero, su(*perno, -0.01), su(*perno, 0.024), 0.015, seg=6)
    q = [su(x, y, 0.014) for x, y in ((-0.60, 1.665), (-0.45, 1.745), (-0.30, 1.795), (-0.12, 1.825))]          # tergilunotto
    for a, b in zip(q, q[1:]):
        kit.tubo(ap.nero, a, b, 0.008, seg=4)
    kit.tubo(ap.nero, su(0.0, 1.925, 0.018), q[2] + Vector((0, 0, 0.005)), 0.011, seg=5, r2=0.007)
    kit.tubo(ap.nero, su(0.0, 1.925, -0.01), su(0.0, 1.925, 0.028), 0.018, seg=8)
    hit = al.ray_cast(Vector((0, 4, 0.905)), Vector((0, -1, 0)))[0]
    kit.disco(ap.nero, hit + Vector((0, 0.003, 0)), (0, 1, 0), 0.014, seg=10, spessore=0.010)
    b = su(0.0, -0.215, 0.0)                                                 # antenna
    kit.tubo(ap.nero, b, b + Vector((0, 0.026, 0.024)), 0.016, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.024, 0.022)), b + Vector((0, 0.30, 0.24)), 0.005, seg=5, r2=0.003)
    return specchi


def _x_vetro(ap, y, z):
    """Mezza larghezza della lamiera intera a (y, z), sopra la cintura."""
    if not hasattr(ap, "al"):
        ap.al = BVHTree.FromBMesh(ap.src)
    return ap.al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x


def interni(off):
    """Sedili coi poggiatesta, divano, plancia, volante a sinistra, leva, cappelliera, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.11, s * 0.62))
        kit.prisma(bm, [(-0.30, 0.28), (0.19, 0.28), (0.23, 0.46), (-0.30, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.15, 0.44), (0.30, 0.44), (0.46, 0.96), (0.33, 0.98)], 0, *xs)
        kit.prisma(bm, [(0.39, 1.00), (0.48, 0.99), (0.51, 1.13), (0.43, 1.14)], 0, *sorted((s * 0.25, s * 0.48)))
        kit.scatola(bm, *sorted((s * 0.755, s * 0.772)), -0.80, 0.94, 0.26, 0.86)
        kit.prisma(bm, [(1.20, 0.97), (1.27, 0.96), (1.29, 1.06), (1.23, 1.07)], 0, *sorted((s * 0.24, s * 0.46)))
    kit.prisma(bm, [(0.68, 0.28), (1.10, 0.28), (1.10, 0.47), (0.66, 0.50)], 0, -0.49, 0.49)                            # fra i passaruota
    kit.prisma(bm, [(1.05, 0.45), (1.18, 0.45), (1.24, 0.69), (1.11, 0.69)], 0, -0.49, 0.49)
    kit.prisma(bm, [(1.11, 0.69), (1.24, 0.69), (1.30, 0.94), (1.18, 0.96)], 0, -0.62, 0.62)
    kit.prisma(bm, [(-0.92, 0.60), (-0.56, 0.60), (-0.52, 0.82), (-0.62, 0.91), (-0.90, 0.92)], 0, -0.69, 0.69)
    kit.prisma(bm, [(-0.64, 0.90), (-0.52, 0.88), (-0.56, 0.955), (-0.68, 0.96)], 0, 0.15, 0.58)                      # palpebra
    kit.scatola(bm, -0.63, 0.63, 1.27, 1.78, 0.905, 0.925)                                    # cappelliera
    kit.scatola(bm, -0.09, 0.09, -0.58, 0.58, 0.25, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.58, 0.35), (-0.40, 0.35), (-0.52, 0.72), (-0.58, 0.72)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.75, 0.75, -0.84, 0.92, 0.250, 0.262)
    kit.scatola(bm, -0.73, 0.73, -0.86, -0.84, 0.250, 0.70)
    kit.tubo(bm, (0.0, -0.32, 0.34), (0.0, -0.24, 0.58), 0.012, seg=6)
    ce = Vector((0.36, -0.36, 0.86))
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
    kit.scatola(bm, -0.12, 0.12, -0.46, -0.435, 1.225, 1.290, smusso=0.01)
    kit.tubo(bm, (0.0, -0.45, 1.285), (0.0, -0.44, 1.345), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("fiet_cromo")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.78)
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
    kit.alleggerisci(bm, 2.0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")    # se no l'FBX fa schegge
    passaruota_neri(bm)
    print("[cromo] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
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
        specchi = accessori(ap)
        for b in (ap.nero, ap.plastica, ap.chiaro, ap.vernice):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        kit.unisci(specchi, ap.chiaro)
        kit.uv_scatola(specchi, specchi.faces)
        kit.uv_scatola(ap.vernice, ap.vernice.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.unisci(ap.plastica, specchi, 1)
        kit.liscia(off.oggetto("Body_Plastics", ap.plastica, off.m("sotto"), off.m("cromo")), 40)
        kit.liscia(off.oggetto("Body_Arches", ap.vernice, off.m("corpo")), 40)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(2.166, 0.731), (2.172, 0.731), (2.172, 0.841), (2.166, 0.841)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-2.262, 0.428), (-2.253, 0.428), (-2.253, 0.538), (-2.262, 0.538)], 0, -0.18, 0.18)
        r = D["ruote"]
        kit.sottoscocca(off, -1.80, 1.95, lambda y: 0.67, lambda y: F.RIGHE[0](F.S(0.8, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.195)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
