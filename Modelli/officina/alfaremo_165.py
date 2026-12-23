"""Ricetta: Alfa Remo 165, berlina sportiva italiana di fine anni '80, quattro porte (veicolo 405 del gioco), fatta da zero
coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegni: getoutlines.com, CC BY 4.0, blueprint 61 (1988) e 62 (1991), quattro viste alla stessa scala; letti con
  Tools/tavola_disegno.py (calibrazione in alfaremo_165_tavola.json): linee e misure in alfaremo_165_disegno.json.
- scheda tecnica (auto-data.net, ultimatespecs.com, encycarpedia.com, aperte e lette): lunghezza 4,555, larghezza 1,76,
  altezza 1,39, passo 2,66, carreggiate 1,515 / 1,49, gomme 195/65 R15, motore davanti di traverso, trazione davanti.
- foto della prima serie (alvolante.it, automoto.it) per quello che il disegno non dice: fascia bassa grigio scuro con le
  righe, gonna e soglie nere, scudetto col bordo chiaro, fanali da un lato all'altro, cerchi. Guardate e basta.
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in alfaremo_165_forma.py (superfici a lamina). Qui i tagli (passaruota, vetri, feritoie, targa) e i pezzi
appoggiati alla lamiera: fari, scudetto, fanali, fili delle porte, righe. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/alfaremo_165.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/alfaremo_165.py                 zip in Modelli/veicoli_esterni/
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
import alfaremo_165_forma as F               # noqa: E402
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = 1, 2                        # materiali della scocca: nero (fessure, gonna, soglie), plastica grigio scura
PORTE, LUNOTTO, CRISTALLO = 5, 6, 7          # provvisori: fianco dei vetri, vetro dietro, parabrezza (prima dei tagli)
CERCHIO = "Wheel_EuroClassicMesh"            # disco con cinque bulloni e l'anello di finestrelle sul bordo, come il vero
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.50) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
lato = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                    # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 1e-4] + [(max(x, 0.0), y, z) for x, y, z in pts]
doppio = lambda q: inviluppo(list(q) + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
VETRO_FARO = kit.rett_luce("faro_rettangolare")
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
            m = NERO if i < 2 and (i or y > -1.5) else PLASTICA if i < 5 else 0     # soglie e gonna dietro, spoiler e fascia bassa, lamiera
        elif zona == "sopra" and i < 3 and -0.80 < y < 1.27:
            m = PORTE
        elif zona == "sopra" and -1.06 < y < -0.20 and (i >= 4 or y < -0.80):
            m = CRISTALLO
        elif zona == "sopra" and 1.05 < y < 1.80 and i >= 4:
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
        print("[165] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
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


def pieghe(bm):
    """Marca vive le pieghe della lamiera: la V del cofano, che si spegne verso il parabrezza, e le due righe della fiancata."""
    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if -2.0 < y < -1.25 and z > 0.72 and abs(x - F._px(y)) < 0.004:
            return "v"
        s = F.S(x, y)
        return "bassa" if abs(z - F.z_bassa(s)) < 0.002 else "alta" if abs(z - F.z_alta(s)) < 0.002 else None
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and (a != "v" or abs(e.verts[0].co.y - e.verts[1].co.y) > 0.01):
            e.smooth = False


def finestre(off, bm):
    """Fascia nera dei finestrini (montante di mezzo compreso), bordi scuri di parabrezza e lunotto, poi i vetri."""
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(P["scuro"]), "fianco", s, lambda f: f.material_index in (0, PORTE) and c(f).x * s > 0.4 and c(f).z > 0.86
                                  and f.normal.x * s > 0.3, convesso=True):
            f.material_index = NERO
    fine = [(x, y + 0.004) for x, y, _ in L["cofano_fine"][:-1]]
    for f in kit.taglia_vista(bm, doppio(fine + [(x, y) for x, y, _ in L["parabrezza"]]), "sopra", 1, lambda f: f.material_index == CRISTALLO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in kit.taglia_vista(bm, doppio([(x, y) for x, y, _ in L["lunotto"]]), "sopra", 1, lambda f: f.material_index == LUNOTTO, convesso=True, soglia=0.08):
        f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio([(x, z) for x, _, z in L["parabrezza_vetro"]]), "fronte", 1,
              lambda f: nero(f) and -1.1 < c(f).y < -0.2 and c(f).z > 0.9 and f.normal.y < -0.1),
             ("Glass_Rear", doppio([(x, y) for x, y, _ in L["lunotto_vetro"]]), "sopra", 1,
              lambda f: nero(f) and 1.0 < c(f).y < 1.80 and f.normal.z > 0.3 and c(f).z > 1.0)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.86 and -0.72 < c(f).y < 1.24 and f.normal.x * s > 0.3
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P[k]), "fianco", s, fianco) for k in ("vetro_porta_post", "deflettore")]
    kit.apri_vetri(off, bm, prove, convesso=True)


def tagli(bm):
    """Muso: feritoie nere fra lo scudetto e i fari, presa d'aria nella gonna. Coda: vano della targa."""
    fr, di = D["fronte"], D["dietro"]
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr["feritoia"]]), "fronte", fondo=0.022, bordo=0.002,
                         scelta=lambda f: c(f).y < -1.9 and c(f).z > 0.55 and f.normal.y < -0.3, convesso=True)
    kit.incavo_vista(bm, doppio(fr["presa"]), "fronte", fondo=0.030, bordo=0.004, scelta=lambda f: c(f).y < -1.9 and c(f).z < 0.40 and f.normal.y < -0.3, convesso=True)
    kit.incavo_vista(bm, doppio(di["targa"]), "dietro", fondo=0.022, bordo=0.006, scelta=lambda f: c(f).y > 1.9 and f.normal.y > 0.25, convesso=True)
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
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, tetto."""
    return L["porta_ant"] + L["porta_giu"][1:3] + L["montante_b"][1:] + [p for p in reversed(L["tetto"]) if -0.76 < p[1] < 0.28]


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


def _sopra(ap, x, y):
    """Punto della lamiera intera visto dall'alto."""
    if not hasattr(ap, "su"):
        ap.su = BVHTree.FromBMesh(ap.src)
    return tuple(ap.su.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))[0])


def _giro_basso(k, tratti):
    """Una riga della fascia grigia (k = 0..3 dall'alto) come punti attorno all'auto, solo nei tratti di s dati."""
    z = F.morbida([(F.S(0.86, y), h) for y, h in zip(D["righe"]["y"], D["righe"]["z"][k])])
    out = []
    for s0, s1 in tratti:
        ss = np.linspace(s0, s1, max(3, int((s1 - s0) / 0.05)))
        out.append([F.paraurti(s, z(s)) for s in ss])
    return out


def fili(ap):
    """Fessure, righe della fascia e guarnizioni: fili neri, non solchi (i tagli sulla lamiera tonda lasciano macchie di luce)."""
    ya, za, ra, _ = ARCHI[0]
    yp, zp, rp, _ = ARCHI[1]
    corda = lambda z, h, r: math.sqrt(max(0.0, r * r - (h - z) ** 2)) + 0.010
    bordo_y = lambda nome, h: float(np.interp(h, *np.array(sorted((z, y) for _, y, z in L[nome])).T))
    # le righe si fermano ai bordi della porta davanti: un pezzo a cavallo del taglio dello sportello sparirebbe tutto intero
    porta = lambda h: [bordo_y("porta_ant", h) + d for d in (-0.009, 0.013)] + [bordo_y("montante_b", h) + d for d in (-0.013, 0.016)]
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.007), 0.007, 0.0060, True, 0.034)     # tratti corti: quelli lunghi e stretti il taglio dello sportello li butta
        ap.filo(rada(lato([(x, y + 0.010, z) for x, y, z in L["montante_b"]], s)), passo=0.10)
        ap.filo(rada(lato([(0.843, 0.213, 0.351)] + L["porta_giu"][3:], s)), passo=0.10)
        ap.filo(rada(lato(L["porta_post"], s)), passo=0.10)
        ap.filo(rada(lato([p for p in L["tetto"] if 0.28 < p[1] < 0.88], s)), 0.007, passo=0.10)
        ap.filo(rada(lato(L["baule"], s)), 0.007, passo=0.10)
        ap.filo(rada(lato(L["baule_giu"], s)), 0.007, passo=0.10)
        riga = [(x, y, z) for x, y, z in L["riga_alta"] if -1.85 < y < 2.16]                  # la righina scura sulla fiancata
        ap.filo(rada(lato(riga, s)), 0.010, 0.0035, passo=0.12)
        for k in range(4):                                                                    # le righe della fascia
            h = D["righe"]["z"][k]
            q = [F.S(0.86, y) for y in (ya - corda(za, h[0], ra), ya + corda(za, h[1], ra), *porta(h[2]), yp - corda(zp, h[3], rp), yp + corda(zp, h[4], rp))]
            for tratto in _giro_basso(k, ((0.0, q[0]), (q[1], q[2]), (q[3], q[4]), (q[5], q[6]), (q[7], F.GIRO.totale))):
                tratto = [q for q in tratto if q[1] > -2.0 or q[0] > (0.075 if k == 0 else 0.03) or k > 1]
                ap.filo(rada(lato(tratto, s), 0.0015), 0.0055, 0.0040, passo=0.12)
        ap.filo(rada(lato([p for p in L["paraurti_ant_su"] if p[0] > 0.08], s)), 0.008, passo=0.10)
        q = [-0.965, *porta(0.595), 1.065]
        for a, b in zip(q[::2], q[1::2]):                                                     # bordo fra vernice e fascia sulle porte
            ap.filo(rada(lato([F.lamiera(t, F.z_paraurti(t) + 0.001) for t in np.linspace(F.S(0.87, a), F.S(0.87, b), 7)], s)), 0.007, passo=0.12)
        sotto = F.morbida([(-0.68, 0.872), (-0.5, 0.875), (0.0, 0.894), (0.6, 0.915), (1.0, 0.929), (1.17, 0.934)])
        ap.riga([(s * F.x_fianco(y, sotto(y)), y, sotto(y)) for y in np.linspace(-0.675, 1.165, 15)], 0.009, 0.004, passo=0.14)
        for (y, z, r, _), alto in zip(ARCHI, (0.575, 0.612)):                                 # labbro dei passaruota, in tinta
            giro = [(y + (r + 0.014) * math.cos(t), z + (r + 0.014) * math.sin(t)) for t in np.linspace(0, math.pi, 29) if z + (r + 0.014) * math.sin(t) > alto]
            ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], 0.024, 0.007, False, 0.10)
    ap.filo(rada(tutta(L["paraurti_post_su"])), 0.008, passo=0.10)
    ap.filo(rada(tutta(L["cofano_fine"])), 0.008, 0.004, passo=0.10)
    ap.filo(rada(tutta(L["baule_su"])), 0.007, passo=0.10)


def _griglia_luce(ap, luci, giu, su, s, nt, rett, sporge=0.008, nw=3):
    n, _ = kit.nastro_3d(ap.src, lato(giu, s), lato(su, s), nt, nw, sporge, rett)
    kit.unisci(luci, n)


def fari(ap, luci):
    """Fari a trapezio con l'indicatore chiaro all'angolo, ripetitore ambra nella fascia, fendinebbia nella gonna."""
    fr = P["freccia_lato"]
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        _griglia_luce(ap, luci["Headlights"], L["faro_giu"], L["faro_su"], s, 8, VETRO_FARO, 0.008, 4)
        _griglia_luce(ap, luci["Headlights"], L["freccia_giu"], L["freccia_su"], s, 5, CHIARO, 0.008, 3)
        giro = L["faro_giu"] + L["freccia_giu"][1:] + (L["faro_su"] + L["freccia_su"][1:])[::-1]
        ap.filo(lato(giro, s), 0.010, 0.0110, True)
        ap.filo(lato([L["faro_giu"][-1], L["faro_su"][-1]], s), 0.008, 0.0115)
        q = lambda z: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(*fr["y"], 6)]
        n, _ = kit.nastro_3d(ap.src, q(fr["z"][0]), q(fr["z"][1]), 5, 1, 0.006, CHIARO)
        kit.unisci(luci["Headlights"], n)
        q = lambda z: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(-1.0, -0.955, 3)]
        n, _ = kit.nastro_3d(ap.src, q(fr["z"][0]), q(fr["z"][1]), 2, 1, 0.008, ARANCIO)
        kit.unisci(luci["Headlights"], n)
        su = lambda x, z: tuple(al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))[0])
        n, _ = kit.nastro_3d(ap.src, [su(x, 0.264) for x in np.linspace(0.492, 0.675, 5)], [su(x, 0.332) for x in np.linspace(0.492, 0.680, 5)], 4, 2, 0.006, VETRO_FARO)
        kit.unisci(luci["Headlights"], n)


def fanali(ap, luci):
    """La fascia dei fanali da un lato all'altro, che gira sugli angoli: ambra all'angolo, rosso, retromarcia, rosso in mezzo."""
    s0 = F.S(0.798, 2.17)
    pt = lambda s, k: F.lamiera(s, F.z_bassa(s) + 0.004 if k == 0 else F.z_alta(s) - 0.003)
    sx = lambda x: F.S(x, float(np.interp(-x, [-0.795, -0.762, -0.715, -0.63, -0.5, -0.3, 0], [2.165, 2.2, 2.225, 2.248, 2.27, 2.285, 2.29])))
    for s in (1, -1):
        for a, b, n, rett in ((s0, sx(0.672), 6, ARANCIO), (sx(0.668), sx(0.509), 3, ROSSO), (sx(0.501), sx(0.330), 3, ROSSO), (sx(0.327), sx(0.243), 2, CHIARO),
                              (sx(0.240), sx(0.0), 4, ROSSO)):
            r = lambda k: [pt(t, k) for t in np.linspace(a, b, n + 1)]
            q, _ = kit.nastro_3d(ap.src, lato(r(0), s), lato(r(1), s), n, 2, 0.006, rett)
            kit.unisci(luci["Taillights"], q)
        for k in (0, 1):
            ap.filo(rada(lato([pt(t, k) for t in np.linspace(s0, F.GIRO.totale, 24)], s)), 0.007, 0.0075, passo=0.10)
        ap.filo(lato([pt(sx(0.505), 0), pt(sx(0.505), 1)], s), 0.006, 0.0085)
        ap.filo(lato([pt(s0, 0), pt(s0, 1)], s), 0.007, 0.0085)


def scudetto(ap):
    """Lo scudetto: la punta del cofano che scende sul paraurti (in vernice), il fondo nero, le barre, il bordo chiaro."""
    fr = D["fronte"]
    y_di = F.morbida([(-0.725, -2.092), (-0.70, -2.111), (-0.60, -2.157), (-0.555, -2.187), (-0.530, -2.213), (-0.500, -2.216)])
    largo = lambda pts: (lambda t: (lambda z: float(np.interp(z, t[0], t[1]))))(tuple(np.array(sorted((z, x) for x, z in pts)).T))
    fuori = largo(fr["scudo_vernice"])
    righe = []
    for z in (0.503, 0.512, 0.523, 0.545, 0.562, 0.60, 0.64, 0.68, 0.70, 0.722):
        w, y = max(fuori(z), 0.012), y_di(-z) + 0.001
        righe.append([(-w, y + 0.034, z), (-w + 0.006, y + 0.004, z), (-w * 0.5, y, z), (0.0, y, z), (w * 0.5, y, z), (w - 0.006, y + 0.004, z), (w, y + 0.034, z), (0.0, y + 0.05, z)])
    kit.unisci(ap.vernice, kit.loft(righe))
    bordo = [(-x, z) for x, z in reversed(fr["scudo"][1:-1])] + [(x, z) for x, z in fr["scudo"]]
    cz = 0.635
    giro = lambda k, su: [(x * k, y_di(-(cz + (z - cz) * k)) - su, cz + (z - cz) * k) for x, z in bordo]
    fondo_x = largo([(x * 0.93, cz + (z - cz) * 0.93) for x, z in fr["scudo"]])
    bm = bmesh.new()                                                                           # fondo nero, appena sopra la vernice
    vv = [[bm.verts.new((k * max(fondo_x(z), 0.004), y_di(-z) - 0.0025, z)) for k in (-1, 0, 1)] for z in (0.524, 0.532, 0.545, 0.560, 0.60, 0.64, 0.675, 0.70, 0.7155)]
    for a, b in zip(vv, vv[1:]):
        for i in (0, 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(ap.nero, bm)
    bm = bmesh.new()                                                                           # cornice chiara: un anello bombato
    anelli = [[bm.verts.new(p) for p in giro(k, h)] for k, h in ((1.0, 0.0), (0.985, 0.0075), (0.90, 0.0085), (0.875, 0.002))]
    n = len(bordo)
    for a, b in zip(anelli, anelli[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(ap.chiaro, bm)
    dentro_x = largo([(x * 0.88, cz + (z - cz) * 0.88) for x, z in fr["scudo"]])
    for z in (0.575, 0.598, 0.621, 0.644, 0.667, 0.690):                                        # barrette
        w, y = dentro_x(z), y_di(-z)
        kit.scatola(ap.plastica, -w, w, y - 0.0065, y + 0.004, z - 0.0045, z + 0.0045)


def mascherina(ap):
    """Listelli delle feritoie e della presa d'aria, labbro della gonna."""
    al = BVHTree.FromBMesh(ap.src)
    y = lambda x, z: al.ray_cast(Vector((float(x), -4, z)), Vector((0, 1, 0)))[0].y
    listello = lambda xs, z, h, d: kit.unisci(ap.plastica, kit.loft([[(float(x), y(x, z) + d, z - h), (float(x), y(x, z) + d - 0.002, z + h), (float(x), y(x, z) + d + 0.02, z + h),
                                                                      (float(x), y(x, z) + d + 0.02, z - h)] for x in xs]))
    for s in (1, -1):
        for z in (0.574, 0.589, 0.604):
            listello(sorted(s * x for x in np.linspace(0.125, 0.402, 5)), z, 0.0035, 0.004)
    for z, w in ((0.290, 0.315), (0.315, 0.335), (0.340, 0.350)):
        listello(np.linspace(-w, w, 5), z, 0.006, 0.008)
    for x in (-0.21, -0.105, 0.0, 0.105, 0.21):
        kit.scatola(ap.plastica, x - 0.004, x + 0.004, y(x, 0.315) + 0.010, y(x, 0.315) + 0.03, 0.267, 0.362)
    giro = [q for q in L["paraurti_ant_giu"] if q[1] < -1.80]                                    # labbro della gonna: sporge, più basso ai lati
    fila = []
    for x, yy, _ in tutta(giro):
        v = Vector((x / 2.2, (yy + 1.62) if yy < -1.62 else 0, 0)).normalized()
        a = Vector((x, yy, 0)) - v * 0.012
        fila.append([(a.x - v.x * 0.03, a.y - v.y * 0.03, 0.288), (a.x + v.x * 0.012, a.y + v.y * 0.012, 0.286), (a.x + v.x * 0.013, a.y + v.y * 0.013, 0.268),
                     (a.x - v.x * 0.02, a.y - v.y * 0.02, 0.238), (a.x - v.x * 0.05, a.y - v.y * 0.05, 0.238)])
    kit.unisci(ap.plastica, kit.loft(fila))


def maniglie(ap):
    """Maniglie in tinta incassate: un'ombra scura e la palpebra sopra; la serratura è un puntino."""
    for m in P["maniglie"]:
        (y0, y1), (z0, z1) = m["y"], m["z"]
        for s in (1, -1):
            r = lambda z, a=0.0: [(s * F.x_fianco(y, z), y, z) for y in np.linspace(y0 + a, y1 - a, 6)]
            n, _ = kit.nastro_3d(ap.src, r(z0 + 0.004, 0.012), r(z0 + 0.022), 5, 1, 0.0045)
            kit.unisci(ap.nero, n)
            fette = []
            for t in np.linspace(0, 1, 7):
                k = 0.72 if t in (0.0, 1.0) else 1.0
                y = y0 + (y1 - y0) * t
                q = [(z0 + 0.016, 0.0), (z0 + 0.018, 0.012), (z1 - 0.016, 0.013), (z1, 0.004), (z1, -0.006)]
                zm = (z0 + z1) / 2
                fette.append([(s * (F.x_fianco(y, zm + (z - zm) * k) + d), y, zm + (z - zm) * k) for z, d in q])
            kit.unisci(ap.vernice, kit.loft(fette))
    y, z, r = P["serratura"]
    for s in (1, -1):
        d = kit.decalco(ap.src, kit.cerchio(y, z, r * 0.8, 10), "fianco", s, scostamento=0.003, anelli=1)
        if d:
            kit.unisci(ap.nero, d[0])


def accessori(ap):
    """Specchietti neri, tergicristalli, serratura del baule, antenna, scarico."""
    specchi = bmesh.new()
    bm = ap.plastica
    for s in (1, -1):
        faccia = [(0.858, 0.925), (0.875, 0.915), (0.93, 0.908), (0.995, 0.905), (1.015, 0.915), (1.022, 0.955), (1.018, 1.015), (1.000, 1.034), (0.94, 1.038),
                  (0.876, 1.034), (0.858, 1.015)]
        cx, cz = 0.940, 0.972
        fette = [(-0.530, 0.0, 0.97), (-0.538, 0.0, 1.0), (-0.595, -0.002, 0.97), (-0.650, -0.008, 0.84), (-0.682, -0.016, 0.64), (-0.694, -0.022, 0.42)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.86), -0.5285, cz + (z - cz) * 0.80)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.685, 0.888), (-0.510, 0.892), (-0.510, 1.052), (-0.600, 0.985), (-0.675, 0.925)]                   # triangolo nell'angolo del vetro
        x = lambda y, z: _x_vetro(ap, y, z)
        kit.unisci(bm, kit.loft([[(s * (x(y, z) - 0.010), y, z) for y, z in base], [(s * (x(y, z) + 0.010), y, z) for y, z in base]]))
        a = [(-0.660, 0.905), (-0.575, 0.903), (-0.575, 0.945), (-0.650, 0.950)]                                        # braccio
        kit.unisci(bm, kit.loft([[(s * 0.785, y, z) for y, z in a], [(s * 0.880, y + 0.008, z + 0.010) for y, z in a]]))
    al = BVHTree.FromBMesh(ap.src)

    def su(x, y, h):                         # punto sopra la lamiera intera, visto dall'alto
        hit, no, _, _ = al.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))
        return hit + no * h
    for perno, lama in (((0.04, -0.995), [(0.10, -0.935), (0.28, -0.918), (0.46, -0.886), (0.60, -0.835)]),
                        ((-0.52, -0.930), [(-0.62, -0.822), (-0.44, -0.890), (-0.24, -0.922), (-0.03, -0.935)])):
        q = [su(x, y, 0.014) for x, y in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.008, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.016), q[1] + Vector((0, 0, 0.004)), 0.010, seg=5, r2=0.007)
        kit.tubo(ap.nero, su(*perno, -0.01), su(*perno, 0.024), 0.015, seg=6)
    b = su(0.0, 0.93, 0.0)                                                   # antenna in fondo al tetto
    kit.tubo(ap.nero, b, b + Vector((0, 0.014, 0.024)), 0.016, seg=8, r2=0.009)
    kit.tubo(ap.nero, b + Vector((0, 0.012, 0.022)), b + Vector((0, 0.27, 0.20)), 0.005, seg=5, r2=0.003)
    x, z, r = D["dietro"]["scarico"]
    kit.tubo(ap.chiaro, (x, 1.95, z), (x, 2.305, z), r, seg=12)
    kit.disco(ap.nero, (x, 2.306, z), (0, 1, 0), r * 0.84, seg=12, spessore=0.002)
    return specchi


def _x_vetro(ap, y, z):
    """Mezza larghezza della lamiera intera a (y, z), sopra la cintura."""
    if not hasattr(ap, "al"):
        ap.al = BVHTree.FromBMesh(ap.src)
    return ap.al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x


def interni(off):
    """Sedili coi poggiatesta, divano, plancia, volante a sinistra, leva, ripiano dietro, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.11, s * 0.62))
        kit.prisma(bm, [(-0.30, 0.28), (0.19, 0.28), (0.23, 0.46), (-0.30, 0.49)], 0, *xs)
        kit.prisma(bm, [(0.15, 0.44), (0.30, 0.44), (0.46, 0.96), (0.33, 0.98)], 0, *xs)
        kit.prisma(bm, [(0.39, 1.00), (0.48, 0.99), (0.51, 1.13), (0.43, 1.14)], 0, *sorted((s * 0.25, s * 0.48)))
        kit.scatola(bm, *sorted((s * 0.750, s * 0.767)), -0.76, 0.93, 0.26, 0.84)
        kit.prisma(bm, [(1.13, 0.95), (1.20, 0.94), (1.22, 1.04), (1.16, 1.05)], 0, *sorted((s * 0.24, s * 0.46)))
    kit.prisma(bm, [(0.64, 0.28), (1.06, 0.28), (1.06, 0.46), (0.62, 0.49)], 0, -0.49, 0.49)                            # fra i passaruota
    kit.prisma(bm, [(1.00, 0.44), (1.13, 0.44), (1.18, 0.69), (1.05, 0.69)], 0, -0.49, 0.49)
    kit.prisma(bm, [(1.05, 0.69), (1.18, 0.69), (1.23, 0.92), (1.11, 0.94)], 0, -0.62, 0.62)
    kit.prisma(bm, [(-0.88, 0.60), (-0.54, 0.60), (-0.50, 0.80), (-0.60, 0.89), (-0.86, 0.90)], 0, -0.69, 0.69)
    kit.prisma(bm, [(-0.62, 0.88), (-0.50, 0.86), (-0.54, 0.935), (-0.66, 0.94)], 0, 0.15, 0.58)                      # palpebra
    kit.scatola(bm, -0.62, 0.62, 1.20, 1.66, 0.915, 0.935)                                    # ripiano
    kit.scatola(bm, -0.09, 0.09, -0.58, 0.58, 0.25, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.58, 0.35), (-0.40, 0.35), (-0.52, 0.72), (-0.58, 0.72)], 0, -0.13, 0.13)
    kit.scatola(bm, -0.75, 0.75, -0.80, 0.92, 0.250, 0.262)
    kit.scatola(bm, -0.73, 0.73, -0.82, -0.80, 0.250, 0.70)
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
    off = kit.Officina("alfaremo_165")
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
    kit.alleggerisci(bm, 3.0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")    # se no l'FBX fa schegge
    passaruota_neri(bm)
    print("[165] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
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
        kit.prisma(luci["Numberplate_Rear"], [(2.279, 0.662), (2.285, 0.662), (2.285, 0.772), (2.279, 0.772)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-2.200, 0.365), (-2.190, 0.365), (-2.205, 0.452), (-2.216, 0.452)], 0, -0.18, 0.18)
        r = D["ruote"]
        kit.sottoscocca(off, -1.80, 1.95, lambda y: 0.67, lambda y: F.RIGHE[0](F.S(0.8, y)) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.185)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
