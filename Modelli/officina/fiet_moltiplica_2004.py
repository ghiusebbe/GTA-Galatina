"""Ricetta: Fiet Moltiplica del 2004, la seconda serie col muso normale (veicolo 429 del gioco), fatta da zero coi riferimenti
trovati online. La prima serie, col gradino sotto il parabrezza, resta la 412 (fiet_moltiplica.py): la cabina e' la stessa e da li'
vengono interni, maniglie, specchietti e modanature.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 8674 "Fiat Multipla 2007", Creative Commons, 1924x1293 px, quattro viste quotate alla
  stessa scala (274 px/m), ingrandito 2 volte. Calibrazione in fiet_moltiplica_2004_tavola.json, linee e misure in
  fiet_moltiplica_2004_disegno.json.
- scheda tecnica (auto-data.net "Multipla (186, facelift 2004) 1.6 16V", quattroruote.it; aperte e lette): lunghezza 4,090,
  larghezza 1,870, altezza 1,690, passo 2,666, sbalzi 0,837 e 0,586, carreggiate 1,515 e 1,520, gomme 195/60 R15, 171 km/h.
- sette foto di auto-data.net, guardate e basta, per quello che il disegno non dice (colori di fari, fanali e griglia, listelli in
  tinta nelle prese d'aria, griglia nera dei tergicristalli, sensori di parcheggio, lato del tappo).
Muso verso -Y, sinistra = +X, terra a z = 0.

La forma sta in fiet_moltiplica_2004_forma.py. Niente stemmi ne' scritte.

Uso: blender -b --python Modelli/officina/fiet_moltiplica_2004.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/fiet_moltiplica_2004.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import fiet_moltiplica as V                  # noqa: E402  (la prima serie: i pezzi della cabina)
import fiet_moltiplica_2004_forma as F       # noqa: E402
import kit                                   # noqa: E402
from alfaremo_165 import CHIARO, LUCE        # noqa: E402
from chia_riu import _sulla, _tonda, cerchi_argento, lucida, pulisci  # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
NERO, PLASTICA = V.NERO, V.PLASTICA
c, lato, tutta, doppio, rada = V.c, V.lato, V.tutta, V.doppio, V.rada
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.42) for k in ("ant", "post")]
V.F, V.D, V.L, V.P, V.ARCHI = F, D, L, P, ARCHI                             # le funzioni della prima serie, con le misure di questa
V.CERCHIO = "Wheel_Sport2G_10SPCB"           # razze a coppie, come quelli in lega delle foto
V.TERGI = (((0.105, 1.090), (-0.22, 1.172), [(-0.70, 1.190), (-0.55, 1.180), (-0.40, 1.166), (-0.27, 1.152)]),
           ((0.640, 1.100), (0.42, 1.165), [(-0.20, 1.152), (0.02, 1.166), (0.25, 1.172), (0.41, 1.166)]))
V.TERGILUNOTTO = [(0.445, 1.196), (0.30, 1.190), (0.16, 1.182), (0.05, 1.176)], (0.0, 1.170)
V.PANNELLO = [(-0.95, 0.34), (1.00, 0.34), (1.00, 1.095), (0.20, 1.050), (-0.70, 0.992), (-0.95, 0.970)]
V.QUARTO, V.PORTELLONE, V.SPECCHIO = 1.125, (0.55, 1.145), 0.022
AMBRA, ROSSO = LUCE(1912, 350, 1996, 450), V.ROSSO
VETRO_FARO = LUCE(1268, 872, 1505, 985)      # vetro chiaro rigato: il fondo del faro
FUMO = LUCE(1212, 250, 1292, 330)            # grigio fumo: l'anello attorno alle parabole
fr = D["fronte"]


def lamiera():
    """La carrozzeria chiusa, prima dei tagli, con i materiali delle zone che seguono la maglia."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(float(q), 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(k)
        return vs[k]
    C = F.griglia()[0]
    primo, ultimo = 1 + F.Y_CINT.index(F.Y_VETRO_SU), 1 + F.Y_CINT.index(F.Y_LUNOTTO_SU)
    for pts, (zona, j, i) in F.facce():
        m = 0
        if zona == "sotto" and i < 1:
            m = NERO                                                        # labbro davanti, filo delle soglie, sotto della coda
        elif zona == "tetto" and j < 1:
            m = PLASTICA                                                    # griglia nera dei tergicristalli
        elif zona == "tetto" and (j < primo or j >= ultimo):
            m = NERO                                                        # contorno di parabrezza e lunotto
        elif zona == "parete" and i < 3 and j > 0:
            m = NERO                                                        # fascia dei vetri laterali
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
        print("[moltiplica 2004] ATTENZIONE: spigoli aperti", aperti)
    bm.normal_update()
    return bm


def finestre(off, bm):
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(fr["vetro"]), "fronte", 1, lambda f: nero(f) and -1.4 < c(f).y < -0.2 and c(f).z > 1.05 and f.normal.y < -0.1 and f.normal.z > 0.25),
             ("Glass_Rear", doppio(D["dietro"]["vetro"]), "dietro", 1, lambda f: nero(f) and c(f).y > 1.45 and c(f).z > 1.05 and abs(c(f).x) < 0.625 and f.normal.y > 0.3)]
    for s, lt in ((1, "L"), (-1, "R")):
        di_lato = lambda f, s=s: nero(f) and c(f).x * s > 0.6 and c(f).z > 0.95 and f.normal.x * s > 0.4
        guida = "Glass_Driver" if s > 0 else "Glass_Passanger"
        for nome, k in ((guida, "vetro_porta"), (f"Glass_Front_{lt}", "vetro_triangolo"), (f"Glass_RearDoor_{lt}", "vetro_porta2"), (f"Glass_Quarter_{lt}", "vetro_quarto")):
            prove.append((nome, inviluppo([tuple(p) for p in P[k]]), "fianco", s, di_lato))
    kit.apri_vetri(off, bm, prove, convesso=True)


def tagli(bm):
    """Muso: griglia, bocca bassa e le due prese ai lati. Coda: vano della targa."""
    davanti = lambda z0, z1: (lambda f: c(f).y < -1.7 and f.normal.y < -0.25 and z0 < c(f).z < z1)
    kit.incavo_vista(bm, doppio(fr["griglia"]), "fronte", fondo=0.030, bordo=0.004, scelta=davanti(0.50, 0.80), convesso=True)
    kit.incavo_vista(bm, doppio(fr["bocca"]), "fronte", fondo=0.050, bordo=0.004, scelta=davanti(0.25, 0.50), convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr["bocca_lato"]]), "fronte", fondo=0.045, bordo=0.004,
                         scelta=lambda f, s=s: davanti(0.25, 0.50)(f) and c(f).x * s > 0.45, convesso=True)
    kit.incavo_vista(bm, doppio(D["dietro"]["vano"]), "dietro", fondo=0.022, bordo=0.010, materiale=None,
                     scelta=lambda f: c(f).y > 1.6 and f.normal.y > 0.3 and f.material_index == 0 and c(f).z < 0.76, convesso=True)
    bm.normal_update()


def piega_cofano():
    """La piega alta del cofano, nei due lati: quella che si vede di piu'."""
    H = F.griglia()[1]
    q = [Vector(h[F.PIEGA_A]) for h in H[1:-1]]
    return [q, [Vector((-p.x, p.y, p.z)) for p in q]]


def vicino_a(linee, p):
    """Distanza di `p` dalla piu' vicina delle spezzate."""
    m = 9.0
    for q in linee:
        for a, b in zip(q, q[1:]):
            t = min(1.0, max(0.0, (p - a).dot(b - a) / (b - a).length_squared))
            m = min(m, (a.lerp(b, t) - p).length)
    return m


def giro_porta():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giu', sotto, su per il montante, arco dei vetri."""
    sotto = V.fianco(L["porta_ant"][1:] + L["porta_giu"] + L["porta_mezzo"][::-1][1:])
    cima = (F._arco_x(0.262), 0.262, F._arco_z(0.262))
    return sotto + [cima] + [p for p in reversed(L["arco"]) if -0.95 < p[1] < 0.25] + [(F._cint_x(-0.94) - 0.004, -0.940, 1.06)]


def fili(ap):
    """Fessure e cuciture: fili neri appoggiati alla lamiera."""
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), 0.008, passo=0.10)
        ap.filo(V.dentro(lato(giro_porta(), s), 0.007), 0.007, 0.0042, True, 0.034)
        ap.filo(lato(V.fianco(L["porta2_giu"]), s), 0.007, passo=0.10)
        ap.filo(lato(V.fianco(L["porta2_post"]), s), 0.008, passo=0.10)
        ap.filo(rada(lato([p for p in L["cintura"] if p[1] < -0.94], s)), 0.007, passo=0.10)
        ap.filo(rada(lato(L["portellone"], s)), 0.009, passo=0.10)
        ap.filo(lato(V.fianco(L["riga_paraurti"]), s), 0.006, passo=0.10)
        ap.filo(rada(lato([p for p in L["paraurti_post_su"] if p[0] > 0.61], s)), 0.007, passo=0.10)
        q = [p for p in L["canale"] if -0.345 < p[1] < 1.53]                  # canalino scuro sul tetto
        n, _ = kit.nastro_3d(ap.src, lato([(x - 0.036, y + 0.006, z + 0.002) for x, y, z in q], s), lato([(x - 0.002, y, z) for x, y, z in q], s), 26, 2, 0.0035)
        kit.unisci(ap.nero, n)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.008, passo=0.08)
    ap.filo(rada(tutta(L["gradino"])), 0.007, passo=0.08)
    ap.filo([ap.sopra(x, 1.478 - 0.023 * (1 - (x / 0.62) ** 2), 0.0) for x in np.linspace(-0.62, 0.62, 13)], 0.008, passo=0.10)     # il portellone comincia sul tetto
    for z0, z1 in ((0.28, 0.72), (0.62, 0.66)):                                # due nervature della griglia nera
        a, b = V.F.L["gradino"], V.F.L["parabrezza_giu"]
        k = (z0 + z1) / 2 if z0 > 0.5 else 0.36
        q = [tuple(np.array(p) * (1 - k) + np.array([float(np.interp(p[0], [t[0] for t in b], [t[i] for t in b])) for i in range(3)]) * k) for p in a[:-1]]
        ap.filo(rada(tutta(q)), 0.005, 0.003, passo=0.10)
    giro = [tuple(p) for p in P["tappo"]]                                     # sportellino del serbatoio, solo a destra (foto)
    ap.filo([(-x, y, z) for x, y, z in V.fianco(giro)], 0.006, 0.002, True)
    ap.filo([ap.davanti(-0.474 + 0.024 * math.cos(a), 0.513 + 0.024 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 0.004, 0.0015, True)     # tappo del gancio di traino


def parafanghi(ap):
    """Il labbro dei passaruota: un rilievo basso in tinta attorno all'arco, che muore sulla fiancata."""
    for (yc, zc, r, _), (a0, a1) in zip(ARCHI, ((20, 172), (6, 146))):
        for s in (1, -1):
            anelli = []
            for t in np.radians(np.linspace(a0, a1, 25)):
                k = min(1.0, min(t - math.radians(a0), math.radians(a1) - t) / 0.30)
                riga = []
                for d, h in ((0.003, 0.0045), (0.024, 0.0050), (0.040, 0.0035), (0.058, -0.0015)):
                    y, z = yc + (r + d) * math.cos(t), zc + (r + d) * math.sin(t)
                    p, n, _, _ = ap.al.find_nearest(Vector((s * F.x_fianco(y, z), y, z)))
                    riga.append(ap.tinta.verts.new(p + n * (h * k - 0.0008 * (1 - k))))
                anelli.append(riga)
            for a, b in zip(anelli, anelli[1:]):
                for j in range(3):
                    f = ap.tinta.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
                    f.normal_update()
                    if f.normal.x * s < 0:
                        f.normal_flip()


def sezioni(poli, n):
    """Un contorno convesso [(x, z)] tagliato in `n` colonne: linea di sotto e linea di sopra, per nastro_3d."""
    xs = [p[0] for p in poli]
    a, b = min(xs), max(xs)
    giu, su = [], []
    for t in np.linspace(0, 1, n):
        x = a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * (0.03 + 0.94 * t)))
        zs = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(poli, poli[1:] + poli[:1]) if (p[0] - x) * (q[0] - x) <= 0 and p[0] != q[0]]
        giu.append((x, min(zs)))
        su.append((x, max(zs)))
    return giu, su


def fari(ap, luci):
    """Fari chiari a mandorla: due parabole dietro il vetro, striscia della freccia in basso, cornice scura. Ripetitori sui parafanghi."""
    su = _sulla(ap, -1)
    giu, sopra = sezioni([tuple(p) for p in fr["faro"]], 15)
    riga = lambda k0, k1: [(x0, z0 + (z1 - z0) * k0, z0 + (z1 - z0) * k1) for (x0, z0), (_, z1) in zip(giu, sopra)]
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, [su(s * x, z) for x, z in giu], [su(s * x, z) for x, z in sopra], 18, 7, 0.010, VETRO_FARO)
        kit.unisci(luci["Headlights"], n)
        ap.filo([su(s * x, z) for x, z in fr["faro"]], 0.011, 0.0055, True, 0.03)
        for x, z, r in ((0.700, 0.690, 0.054), (0.553, 0.673, 0.045)):
            _tonda(ap, luci["Headlights"], su.colpo(s * x, z), r * 1.14, FUMO, 0.0125)
            _tonda(ap, luci["Headlights"], su.colpo(s * x, z), r, kit.rett_luce("faro_tondo"), 0.0150)
        q = [(x, a + 0.004, min(b, a + 0.036)) for x, a, b in riga(0, 1)[1:-1]]
        n, _ = kit.nastro_3d(ap.src, [su(s * x, z) for x, z, _ in q], [su(s * x, z) for x, _, z in q], 16, 1, 0.0135, AMBRA)
        kit.unisci(luci["Headlights"], n)
        y0, z0, ry, rz = P["ripetitore"]
        ovale = lambda k: [(s * F.x_fianco(y0 + ry * t, z0), y0 + ry * t, z0 + k * rz * math.sqrt(max(0.0, 1 - abs(t) ** 4))) for t in (-1, -0.9, -0.6, 0, 0.6, 0.9, 1)]
        n, _ = kit.nastro_3d(ap.src, ovale(-1), ovale(1), 8, 2, 0.006, CHIARO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(ovale(-1) + ovale(1)[::-1][1:-1], 0.005, 0.0045, True, 0.03)


def fanali(ap, luci):
    """Fanali rossi quasi quadrati col riquadro chiaro in mezzo; terza luce sul lunotto; sensori di parcheggio."""
    su = _sulla(ap, 1)
    giu, sopra = sezioni([tuple(p) for p in D["dietro"]["fanale"]], 13)
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, [su(s * x, z) for x, z in giu], [su(s * x, z) for x, z in sopra], 14, 7, 0.009, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.filo([su(s * x, z) for x, z in D["dietro"]["fanale"]], 0.009, 0.0045, True, 0.035)
        for z0, z1 in ((0.845, 0.901), (0.909, 0.965)):                       # freccia e retromarcia
            xs = np.linspace(0.676, 0.806 if z0 < 0.9 else 0.800, 7)
            n, _ = kit.nastro_3d(ap.src, [su(s * x, z0) for x in xs], [su(s * x, z1) for x in xs], 7, 2, 0.0125, CHIARO)
            kit.unisci(luci["Taillights"], n)
        for x, z in D["dietro"]["sensori"]:
            p, no = su.colpo(s * x, z)
            kit.disco(ap.plastica, tuple(p + no * 0.002), tuple(no), 0.012, seg=10, spessore=0.006)
    xs = np.linspace(-0.15, 0.15, 7)
    n, _ = kit.nastro_3d(ap.src, [su(x, 1.545) for x in xs], [su(x, 1.565) for x in xs], 6, 1, 0.006, ROSSO)
    kit.unisci(luci["Taillights"], n)


def griglia(ap, argento):
    """Mascherina: rete scura, due listelli argento per parte, filo argento sotto e ai lati. Prese d'aria: listelli in tinta."""
    su = _sulla(ap, -1)
    barra = lambda dove, xs, z, dy, h, prof, giu=0.0: kit.unisci(dove, kit.loft(
        [[(x, su(x, z).y + dy + a, z + b * h - giu * a) for a, b in ((prof, 1.0), (0.004, 1.0), (0.0, 0.4), (0.0, -0.4), (0.004, -1.0), (prof, -1.0))] for x in map(float, xs)]))
    bordo = inviluppo([tuple(p) for p in fr["griglia"]])

    def mezza(z):
        return max(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(bordo, bordo[1:] + bordo[:1]) if (p[1] - z) * (q[1] - z) <= 0 and p[1] != q[1])
    anelli = []                                                               # la rete: un pannello scuro a filo, sopra la fessura nera
    for x in np.linspace(-0.995, 0.995, 15):
        z0, z1 = 0.628, float(np.interp(abs(x) * 0.40, *zip(*[p for p in fr["griglia"][:4]]))) - 0.005
        a, b = x * (mezza(z0) - 0.006), x * (mezza(0.705) - 0.006)
        anelli.append([(a, su(a, z0).y + d, z0) for d in (0.022, 0.009)] + [(b, su(b, z1).y + d, z1) for d in (0.009, 0.022)])
    kit.unisci(ap.plastica, kit.loft(anelli))
    for s in (1, -1):
        for z, x1 in ((0.700, 0.345), (0.657, 0.325)):
            barra(argento, np.linspace(s * 0.072, s * x1, 7), z, 0.002, 0.0075, 0.012)
    q = [p for p in fr["griglia"] if p[1] < 0.730]
    ap_filo = kit.linea_3d(ap.src, [su(x, z) for x, z in [(-x, z) for x, z in q[:-1]] + q[::-1]], 0.007, 0.004, False, 0.05)
    kit.unisci(argento, ap_filo)
    for zc, x1 in ((0.4045, 0.428), (0.364, 0.418)):                          # bocca
        barra(ap.tinta, np.linspace(-x1, x1, 19), zc, 0.003, 0.0105, 0.042)
    for x in (0.100, 0.262):
        for s in (1, -1):
            y = su(s * x, 0.375).y
            kit.scatola(ap.tinta, s * x - 0.006, s * x + 0.006, y + 0.018, y + 0.046, 0.306, 0.446)
    for s in (1, -1):                                                         # prese ai lati: i listelli finiscono a punta verso il centro
        for zc, x0, x1 in ((0.4165, 0.545, 0.762), (0.370, 0.542, 0.728)):
            barra(ap.tinta, s * np.linspace(x0, x1, 9), zc, 0.003, 0.0095, 0.038)


def main():
    off = kit.Officina("fiet_moltiplica_2004")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    argento = bmesh.new()
    bm = lamiera()
    intera = bm.copy()
    ap = V.Appoggio(bm.copy())               # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.96)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = NERO
    finestre(off, bm)
    tagli(bm)
    pulisci(bm)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    kit.alleggerisci(bm, 1.5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    pulisci(bm)
    print("[moltiplica 2004] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    pieghe = piega_cofano()
    for e in bm.edges:
        if e.verts[0].co.y < -1.1 and all(vicino_a(pieghe, v.co) < 0.002 for v in e.verts):
            e.smooth = False
    kit.guscio_interno(off, bm, [], serve=lambda f: min(v.co.z for v in f.verts) > 1.055 and c(f).z > 1.09)       # cielo e montanti da dentro (le porte no: si aprono)
    corpo = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto"))
    montante = [[Vector((s * x, y, z)) for x, y, z in (L["gradino"][-1], L["cintura"][0])] for s in (1, -1)]
    kit.liscia(corpo, 32, pesata=True, vivi=True, morbidi=lambda a, b: a.y < -1.10 and all(vicino_a(montante, p) < 0.012 for p in (a, b)))      # il montante nasce tondo dal parafango
    lucida(corpo, intera, lambda p: p.y < -1.1 and vicino_a(pieghe, p) < 0.004)
    V.ruote(off)
    cerchi_argento(off)
    fili(ap)
    parafanghi(ap)
    V.modanature(ap, ap.tinta)
    fari(ap, luci)
    fanali(ap, luci)
    griglia(ap, argento)
    V.maniglie(ap)
    specchi = V.accessori(ap)
    for b in (ap.nero, ap.plastica, ap.tinta, argento, specchi):
        b.normal_update()
    kit.uv_punto(ap.nero, ap.nero.faces)
    kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
    kit.unisci(argento, specchi)
    for b in (ap.tinta, argento):
        kit.uv_scatola(b, b.faces)
    kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
    kit.liscia(off.oggetto("Body_Plastic", ap.plastica, off.m("sotto")), 40)
    kit.liscia(off.oggetto("Body_Chrome", argento, off.m("cromo")), 40)
    kit.liscia(off.oggetto("Body_Details", ap.tinta, off.m("corpo")), 40)
    V.interni(off)
    yt, yp = ap.dietro(0, 0.60)[1] - 0.012, ap.davanti(0, 0.51)[1]
    kit.prisma(luci["Numberplate_Rear"], [(yt - 0.006, 0.543), (yt, 0.543), (yt, 0.653), (yt - 0.006, 0.653)], 0, -0.26, 0.26)
    kit.prisma(luci["Numberplate_Front"], [(yp - 0.012, 0.455), (yp - 0.002, 0.455), (yp - 0.002, 0.565), (yp - 0.012, 0.565)], 0, -0.26, 0.26)
    r = D["ruote"]
    kit.sottoscocca(off, -1.72, 1.66, lambda y: 0.62, lambda y: F.RIGHE[0](F.S(0.80, y)) - 0.006,
                    [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                    motore="davanti", trazione="davanti", scarico=1, luce=0.15)
    for nome, bl in luci.items():
        bl.normal_update()
        o = off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
        if not nome.startswith("Number"):
            kit.liscia(o, 35)                # se no ogni quadratino del faro prende il sole per conto suo
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
