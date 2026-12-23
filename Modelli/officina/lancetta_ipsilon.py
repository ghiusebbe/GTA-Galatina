"""Ricetta: Lancetta Ipsilon, utilitaria italiana a cinque porte del 2011 con le maniglie posteriori nascoste, 1.2 da 69 CV
(veicolo 427 del gioco), fatta da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegni: nessun quattro viste libero di questa serie. Misure ricavate da dieci foto di due esemplari, con un calcolo
  unico delle posizioni di ripresa (auto simmetrica, passo 2,390, cerchi ruota): lancetta_ipsilon_disegno.json.
  Wikimedia Commons, categoria "Lancia Ypsilon (846)": "Lancia Ypsilon 1.2 8V Gold (II)" davanti, di fianco e dietro,
  auto in mostra a Essen (sette foto); "2011 Lancia Ypsilon 1.2" front, side, rear (tre foto). Servono solo per misurare.
- scheda tecnica (it.wikipedia, auto-data.net, quattroruote.it): lunghezza 3,837-3,842, larghezza 1,676, altezza
  1,518-1,520, passo 2,390, carreggiate 1,414 / 1,408, gomme 185/55 R15, 163 km/h, motore davanti di traverso, trazione
  davanti. Dalle foto escono 3,837 e 1,520.
Muso verso -Y, sinistra = +X, terra a z = 0.

La carrozzeria non ha una faccia piatta: muso e coda girano tondi. La superficie sta in lancetta_ipsilon_forma.py (colonne
attorno all'auto, a ventaglio su muso e coda; sopra la cintura sezioni fino alla mezzeria). Fari, fanali, cuciture e cromature
sono linee nello spazio appoggiate alla lamiera (kit.nastro_3d, kit.linea_3d). Nessuno stemma.

Uso: blender -b --python Modelli/officina/lancetta_ipsilon.py -- <cartella>          prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/lancetta_ipsilon.py -- <cartella> blocco   solo la forma
     blender -b --python Modelli/officina/lancetta_ipsilon.py                         zip per il gioco
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import kit                                   # noqa: E402
import lancetta_ipsilon_forma as F           # noqa: E402

D, L, P, T = F.D, F.LINEE, F.PUNTI, {k: v for k, v in F.D["dettagli"].items()}
PLASTICA = 2                                 # indice del materiale "plastica nera" nella scocca
FIANCHI = 5                                  # provvisorio: lamiera fra cintura e tetto, prima di decidere cosa è nero
CERCHIO = "Wheel_Sport2G_10SPCB"             # razze doppie, come quelli in lega della 1.2 Gold
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.50) for k in ("ant", "post")]
c = lambda f: f.calc_center_median()
s_ = lambda pts, s: [(s * x, y, z) for x, y, z in pts]                      # linea del lato sinistro (1) o destro (-1)
tutta = lambda pts: [(-x, y, z) for x, y, z in reversed(pts) if x > 0.004] + [(max(x, 0.0) if x > 0.004 else 0.0, y, z) for x, y, z in pts]
intero = lambda pts, a, b: [(-p[a], p[b]) for p in reversed(pts) if p[0] > 0.004] + [(p[a] if p[0] > 0.004 else 0.0, p[b]) for p in pts]
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
VETRO_FARO = LUCE(1085, 1500, 1440, 1590)    # faro lungo a goccia, con la parabola tonda
ROSSO = LUCE(1066, 262, 1134, 330)
CHIARO = LUCE(560, 1690, 960, 1770)


def inviluppo(pts):
    """Inviluppo convesso: i contorni dei vetri letti a mano hanno tacche di qualche millimetro, e il taglio li vuole convessi."""
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts))
    gira = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out = []
    for giro in (pts, pts[::-1]):
        h = []
        for p in giro:
            while len(h) > 1 and gira(h[-2], h[-1], p) <= 1e-7:
                h.pop()
            h.append(p)
        out += h[:-1]
    return out


def lamiera():
    """La carrozzeria chiusa, prima dei tagli, con i materiali delle zone che seguono la maglia."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(q, 5) for q in p)
        if k not in vs:
            vs[k] = bm.verts.new(p)
        return vs[k]
    ys = [col[-1][1] for col in F.griglia()[0]]
    fondo = [col[0] for col in F.griglia()[0]]
    for pts, (zona, j, i) in F.facce():
        y = (ys[j] + ys[j + 1]) / 2 if zona in ("sotto", "filo", "sopra") else None
        m = 0
        if zona == "filo_muso" or (zona == "filo" and y < -0.99):
            m = 1                                                           # fessura attorno al cofano
        elif zona in ("filo", "sopra") and -0.90 < y < 1.11 and i < 3:
            m = FIANCHI
        elif zona in ("coda", "filo_coda") or (zona == "sopra" and y > 1.19 and i >= 3):
            m = 1                                                           # il pannello di vetro nero del portellone
        for s in (1, -1):
            q = [v((s * a if abs(a) > 1e-6 else 0.0, b, h)) for a, b, h in pts]
            q = [a for n, a in enumerate(q) if a is not q[n - 1]]
            if len(q) > 2:
                try:
                    bm.faces.new(q[::s]).material_index = m
                except ValueError:
                    pass
    for a, b in zip(fondo, fondo[1:]):
        q = [v((a[0], a[1], a[2])), v((-a[0] if a[0] else 0.0, a[1], a[2])), v((-b[0] if b[0] else 0.0, b[1], b[2])), v((b[0], b[1], b[2]))]
        q = [w for n, w in enumerate(q) if w is not q[n - 1]]
        bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    aperti = [e for e in bm.edges if len(e.link_faces) != 2]
    if aperti:
        print("[ipsilon] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def finestre(off, bm):
    """Cornice nera dei vetri laterali fino alla cintura, bordo nero del parabrezza, poi i vetri."""
    cn = [(y, z) for _, y, z in T["cintura_nera"]]
    sopra = [(0.20, 1.041)] + [p for p in reversed(cn) if 0.30 < p[0] < 1.06] + [(1.078, 1.285), (1.078, 1.6), (0.20, 1.6)]
    for f in bm.faces:
        if f.material_index == FIANCHI and c(f).y < 0.24:
            f.material_index = 1
    for s in (1, -1):
        for f in kit.taglia_vista(bm, inviluppo(sopra), "fianco", s, lambda f: f.material_index == FIANCHI and c(f).x * s > 0, convesso=True):
            f.material_index = 1
    for f in bm.faces:
        if f.material_index == FIANCHI:
            f.material_index = 0
    pn = [(x, z) for x, _, z in T["parabrezza_nero"] if x > 0] + [(0.0, 1.4365), (0.664, 1.012), (0.52, 1.026), (0.26, 1.044), (0.0, 1.054)]
    davanti = lambda f: -1.20 < c(f).y < -0.30 and c(f).z > 0.95 and f.normal.y < -0.12 and f.material_index == 0
    for f in kit.taglia_vista(bm, inviluppo(pn + [(-x, z) for x, z in pn]), "fronte", 1, davanti, convesso=True, soglia=0.08):
        f.material_index = 1
    vetro = lambda k, a: inviluppo([(s * p[a], p[2]) for p in T[k] for s in ((1, -1) if a == 0 else (1,))])
    nero = lambda f: f.material_index == 1
    prove = [("Windshield", vetro("parabrezza", 0), "fronte", 1, lambda f: nero(f) and -1.2 < c(f).y < -0.25 and f.normal.y < -0.1 and c(f).z > 1.0),
             ("Glass_Rear", vetro("lunotto_vetro", 0), "dietro", 1, lambda f: nero(f) and c(f).y > 1.19 and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        lato = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.95 and -0.92 < c(f).y < 1.12
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", vetro("vetro_av", 1), "fianco", s, lato),
                  (f"Glass_Quarter_{lt}", vetro("vetro_di", 1), "fianco", s, lato)]
    kit.apri_vetri(off, bm, prove, convesso=True)


def tagli(bm):
    """Muso: alloggio della griglia e presa d'aria. Coda: vano della targa e plastica nera sotto."""
    davanti = lambda f: c(f).y < -1.6 and f.normal.y < -0.3
    dietro = lambda f: c(f).y > 1.45 and f.normal.y > 0.25
    g = [p for p in T["griglia_fuori"]]
    g = [(x, z - (0.006 if z > 0.765 else 0.0)) for x, _, z in g]
    doppio = lambda q: inviluppo(q + [(-x, z) for x, z in q])
    kit.incavo_vista(bm, doppio(g), "fronte", fondo=0.035, bordo=0.004, scelta=davanti, convesso=True)
    pr = [(x, z) for x, _, z in T["presa"] if x > 0.01]
    kit.incavo_vista(bm, doppio(pr), "fronte", fondo=0.030, bordo=0.004, scelta=davanti, convesso=True)
    vt = [(x, z) for x, _, z in T["vano_targa"] if x > 0.01]
    vt[0] = (0.462, 0.980)
    kit.incavo_vista(bm, doppio(vt), "dietro", fondo=0.040, bordo=0.022, materiale=None,
                     scelta=lambda f: dietro(f) and f.material_index == 0, convesso=True)
    pl = [(0.725, 0.20)] + [(x, z) for x, _, z in T["plastica_lato"][-1:] + T["plastica_dietro"][1:] if x > 0.01]
    for f in kit.taglia_vista(bm, doppio(pl), "dietro", 1, dietro, convesso=True):
        if f.material_index == 0:
            f.material_index = PLASTICA
    bm.normal_update()


def porta_davanti(s, dentro=0.007):
    """Il giro della porta davanti nello spazio, spinto in dentro di `dentro` (visto di fianco)."""
    pts = [(0.79, -0.772, 0.292)] + [tuple(p) for p in L["porta_ant"][::-1] if 0.31 < p[2] < 0.955][::2] + [(0.748, -0.812, 0.965), (0.72, -0.800, 1.044)] + \
        [(x, y, z + 0.005) for x, y, z in L["gronda"] if -0.79 < y < 0.22] + [(0.585, 0.262, 1.447)] + \
        [tuple(p) for p in L["montante_b"] if 0.31 < p[2] < 1.42][::2] + [(0.79, 0.212, 0.297)]
    q = np.array(pts)[:, 1:]
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - q.mean(0)) * n).sum() > 0:
        n = -n
    q = q + n * dentro
    return [(s * x, float(y), float(z)) for (x, _, _), (y, z) in zip(pts, q)]


def luci_e_linee(off, liscia_, luci):
    """Fari, fanali, catarifrangenti (sull'atlante della serie) e le linee nere che girano sugli angoli."""
    nero, cromo = bmesh.new(), bmesh.new()
    filo = lambda pts, largo=0.007, su=0.0022, chiusa=False: kit.unisci(nero, kit.linea_3d(liscia_, pts, largo, su, chiusa))
    lucido = lambda pts, largo, su=0.006, chiusa=False: kit.unisci(cromo, kit.linea_3d(liscia_, pts, largo, su, chiusa))
    for s in (1, -1):
        su, giu = s_(L["faro_su"], s), s_(L["faro_giu"], s)                  # faro: dalla punta interna a quella dietro
        n, _ = kit.nastro_3d(liscia_, giu, su, 14, 5, 0.011, (VETRO_FARO[0], VETRO_FARO[1], VETRO_FARO[2], VETRO_FARO[3]))
        kit.unisci(luci["Headlights"], n)
        filo(list(giu) + list(su)[-2:0:-1], 0.016, 0.003, True)
        a, b = s_(L["fanale_su"], s), s_(L["fanale_av"][::-1], s)            # fanale: dalla punta in alto alla base
        n, celle = kit.nastro_3d(liscia_, a, b, 16, 5, 0.009, CHIARO)
        rosse = [f for i, r in enumerate(celle) for k, f in enumerate(r) if i < 11 and (i < 6 or k < 3)]
        kit.uv_piano(n, rosse, (0, -s, 0), (0, 0, 1), ROSSO)
        kit.unisci(luci["Taillights"], n)
        filo(list(a) + list(s_(L["fanale_giu"][1:], s)) + list(b)[-2:0:-1], 0.014, 0.003, True)
        rp = s_(T["rosso_piccolo"], s)
        n, _ = kit.nastro_3d(liscia_, [rp[0], rp[1]], [rp[3], rp[2]], 2, 1, 0.013, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ca = T["catarifrangente"]                                            # in basso: retronebbia e retromarcia
        alto, basso = ca[:6], [ca[0], ca[6], (0.434, 1.750, 0.397), (0.36, 1.760, 0.398), ca[5]]
        n, celle = kit.nastro_3d(liscia_, s_(alto, s), s_(basso, s), 8, 1, 0.005, ROSSO)
        if s < 0:                                                            # a destra la metà di fuori è la retromarcia
            kit.uv_piano(n, [r[0] for r in celle[:4]], (1, 0, 0), (0, 0, 1), CHIARO)
        kit.unisci(luci["Taillights"], n)
        # le porte: un filo nero, non un solco (i tagli sulla fiancata tonda lasciavano macchie di luce). Quello davanti è un
        # anello chiuso 7 mm dentro la linea di Modelli/sportelli.json: così si apre con lo sportello
        filo(porta_davanti(s), 0.007, 0.002, True)
        filo([(s * 0.79, 0.232, 0.297)] + [(s * x, y, z) for x, y, z in L["porta_post"] if y > 0.27], 0.007, 0.002)
        filo(s_(L["montante_c"], s), 0.008, 0.0035)                                  # portellone: montante, e la gronda
        filo([(s * x, y, z) for x, y, z in L["gronda"] if y > 0.96] + [tuple(p) for p in s_(L["montante_c"][:1], s)], 0.010)
        filo([(s * x, y, z) for x, y, z in T["cintura_nera"] if y > 0.95][::-1] + s_([L["gronda"][-3]], s), 0.012)
        filo(s_([(0.717, -1.00, 0.952), (0.697, -1.00, 1.000), (0.672, -0.985, 1.040)], s), 0.007)     # dal cofano al parabrezza
        filo(s_(L["costola"][1:], s), 0.005, 0.0015)                         # cucitura del tetto
        b_ = [T["baffo_su"], T["baffo_giu"]]                                 # baffi cromati della presa d'aria
        lucido(s_(b_[0] + b_[1][1:], s), 0.013, 0.008)
        fx, fy, fz = T["fendi"][0]
        n_ = Vector((s * 0.45, -1.0, 0)).normalized()
        kit.luce_tonda(luci["Headlights"], Vector((s * fx, fy, fz)) - n_ * 0.022, n_, 0.024, kit.rett_luce("fendinebbia"), seg=12, spessore=0.02,
                       bombatura=0.006, anelli=2)
        m0, m1 = P["mk_a"], P["mk_b"]                                        # freccia laterale sul parafango
        su_, giu_ = [(s * (m0 + (m1 - m0) * t + [0, 0, h]) [0], *(m0 + (m1 - m0) * t + [0, 0, h])[1:]) for h in (0.010,) for t in (0.1, 0.5, 1)], \
                    [(s * (m0 + (m1 - m0) * t + [0, 0, h]) [0], *(m0 + (m1 - m0) * t + [0, 0, h])[1:]) for h in (-0.008,) for t in (0, 0.5, 0.92)]
        n, _ = kit.nastro_3d(liscia_, giu_, su_, 2, 1, 0.006, CHIARO)
        kit.unisci(luci["Headlights"], n)
    filo(tutta(T["portellone_giu"][::-1]), 0.009)
    yt, zt = 1.305, 0.861                                                    # sportellino del serbatoio, solo a destra
    filo([(-F.x_fianco(yt + 0.092 * math.cos(a), zt + 0.092 * math.sin(a)), yt + 0.092 * math.cos(a), zt + 0.092 * math.sin(a))
          for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.006, 0.002, True)
    griglia(liscia_, cromo)
    kit.uv_punto(nero, nero.faces)
    kit.uv_scatola(cromo, cromo.faces)
    maniglie(cromo)
    return nero, cromo


def griglia(liscia_, cromo):
    """Scudo cromato: cornice, traversa alta con lo scudetto liscio (senza stemma) e cinque stecche a V."""
    g = T["griglia_fuori"]
    dentro = T["griglia_dentro"]
    lato = [p for p in g[4:]]
    kit.unisci(cromo, kit.linea_3d(liscia_, tutta([(x * 0.975, y, z + 0.007 * (z < 0.5)) for x, y, z in reversed(lato)]), 0.017, 0.010))
    alto = [p for p in g[:5]]
    alto = [(x, y, z + 0.002) for x, y, z in alto]
    basso = [q for q in dentro if q[2] > 0.66][:8]
    for s in (1, -1):
        n, _ = kit.nastro_3d(liscia_, s_(alto, s), s_(basso, s), 9, 2, 0.011)
        kit.unisci(cromo, n)
    for st in T["stecche"]:
        if st[0][0] > 0.02:
            for s in (1, -1):
                kit.unisci(cromo, kit.linea_3d(liscia_, s_(st, s), 0.010, 0.004))
        else:
            kit.unisci(cromo, kit.linea_3d(liscia_, tutta(st), 0.011, 0.004))


def maniglie(cromo):
    """Maniglie cromate delle porte davanti: un fuso staccato dalla lamiera. Quelle dietro sono nascoste nel nero."""
    a, b = P["hd_a"], P["hd_b"]
    for s in (1, -1):
        anelli = []
        for t in np.linspace(0, 1, 9):
            p = a + (b - a) * t
            r = max(0.18, math.sin(math.pi * min(max(t, 0.03), 0.97)) ** 0.45)
            anelli.append([(s * (F.x_fianco(p[1], p[2]) + 0.006 + dx * r), p[1], p[2] + dz * r)
                           for dx, dz in ((-0.010, -0.014), (0.012, -0.016), (0.022, -0.004), (0.020, 0.010), (0.008, 0.017), (-0.010, 0.012))])
        kit.unisci(cromo, kit.loft(anelli))


def spoiler(off):
    """Lo spoiler in cima al portellone, in tinta, con la terza luce stop."""
    su, giu = T["spoiler_su"], T["spoiler_giu"]
    radice = [(0.0, 1.150), (0.16, 1.152), (0.306, 1.140), (0.40, 1.140), (0.47, 1.142), (0.52, 1.145), (0.55, 1.155), (0.59, 1.185)]
    x_, ry = kit.tab(radice)
    sez = F.griglia()[1]
    righe = [s for s in sez if s]

    def quota(x, y):                         # quota della lamiera a (x, y), dalle sezioni della maglia
        k = max(i for i in range(len(righe)) if righe[i][0][1] <= y)
        z = []
        for r in (righe[k], righe[k + 1]):
            q = sorted((p[0], p[2]) for p in r)
            z.append(float(np.interp(x, [p[0] for p in q], [p[1] for p in q])))
        t = (y - righe[k][0][1]) / (righe[k + 1][0][1] - righe[k][0][1])
        return z[0] + (z[1] - z[0]) * t
    anelli = []
    for (x, y, z), (_, _, zb) in list(zip([(-a, b, h) for a, b, h in su[:0:-1]], giu[:0:-1])) + list(zip(su, giu)):
        a = abs(x)
        y0 = float(np.interp(a, x_, ry))
        z0 = quota(min(a, 0.585), y0)
        ys_ = y0 + max(0.02, (y - y0) * 0.55)
        z_s = max(z0 + (z - z0) * 0.55 + 0.006 * (1 - a / 0.6), quota(min(a, 0.57), ys_) + 0.002)
        sotto = y - max(0.012, (y - y0) * 0.30)
        anelli.append([(x, y0, z0 - 0.004), (x, y0 + 0.004, z0 + 0.0025), (x, ys_, z_s), (x, y - 0.010, z + 0.001), (x, y, z - 0.008), (x, y - 0.002, zb),
                       (x, sotto, min(zb - 0.002, quota(min(a, 0.57), sotto) - 0.006))])
    bm = kit.loft(anelli)
    kit.uv_scatola(bm, bm.faces)
    o = off.oggetto("Body_Spoiler", bm, off.m("corpo"))
    kit.liscia(o, 40)
    st = bmesh.new()
    xs = np.linspace(-0.165, 0.165, 7)
    tip = lambda x: 1.335 - 0.4 * x * x + 0.0035
    p = [[st.verts.new((float(x), tip(x), z)) for z in (1.404, 1.420)] for x in xs]
    for u, w in zip(p, p[1:]):
        f = st.faces.new((u[0], u[1], w[1], w[0]))
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    kit.uv_piano(st, st.faces, (-1, 0, 0), (0, 0, 1), ROSSO)
    return st


def accessori(off, bm_l):
    """Specchietti neri, tergicristalli davanti e dietro, antenna sul tetto."""
    bm, specchi = bmesh.new(), bmesh.new()
    for s in (1, -1):
        faccia = [(0.752, 1.050), (0.80, 1.030), (0.862, 1.030), (0.912, 1.052), (0.934, 1.092), (0.924, 1.138), (0.88, 1.163), (0.80, 1.168), (0.760, 1.160), (0.748, 1.11)]
        cx, cz = 0.842, 1.100
        fette = [(-0.532, 0.0, 0.97), (-0.550, 0.0, 1.0), (-0.590, 0.0, 0.97), (-0.618, -0.004, 0.84), (-0.636, -0.010, 0.62), (-0.643, -0.014, 0.32)]
        kit.unisci(bm, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.80), -0.5305, cz + (z - cz) * 0.78)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        base = [(-0.72, 0.990), (-0.60, 0.992), (-0.585, 1.030), (-0.63, 1.062), (-0.70, 1.045)]                      # braccio
        fuori = [(-0.632, 1.036), (-0.565, 1.036), (-0.560, 1.060), (-0.590, 1.082), (-0.625, 1.075)]
        kit.unisci(bm, kit.loft([[(s * 0.715, y, z) for y, z in base], [(s * 0.80, y, z) for y, z in fuori]]))
    from mathutils.bvhtree import BVHTree
    al = BVHTree.FromBMesh(bm_l)

    def su(x, z, h, verso=-1):               # punto sul vetro visto da davanti (o da dietro)
        hit, no, _, _ = al.ray_cast(Vector((x, 4 * verso, z)), Vector((0, -verso, 0)))
        return hit + no * h
    for perno, pts in (((0.36, 1.042), [(x, 1.066 - 0.05 * x * x + 0.012 * (x > 0.3)) for x in np.linspace(-0.05, 0.56, 6)]),
                       ((-0.26, 1.045), [(x, 1.064 + 0.045 * max(0, -x) ** 1.2) for x in np.linspace(-0.12, -0.60, 6)])):
        q = [su(x, z, 0.012) for x, z in pts]
        for a, b in zip(q, q[1:]):
            kit.tubo(bm, a, b, 0.006, seg=4)
        kit.tubo(bm, su(*perno, 0.012), q[2] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
        kit.tubo(bm, su(*perno, -0.01), su(*perno, 0.022), 0.015, seg=6)
    q = [su(x, 1.145 + 0.02 * (0.36 - x) * (x > 0.1), 0.012, 1) for x in (0.36, 0.24, 0.12, 0.02)]                      # dietro
    for a, b in zip(q, q[1:]):
        kit.tubo(bm, a, b, 0.008, seg=4)
    kit.tubo(bm, su(0.0, 1.158, 0.012, 1), su(0.17, 1.163, 0.020, 1), 0.012, seg=5, r2=0.008)
    kit.disco(bm, su(0.0, 1.158, 0.014, 1), (0, 0.65, 0.75), 0.022, seg=10, spessore=0.03)
    kit.prisma(bm, [(0.93, 1.483), (1.03, 1.472), (1.022, 1.492), (1.012, 1.530), (0.995, 1.530), (0.955, 1.497)], 0, -0.020, 0.020)  # antenna
    kit.tubo(bm, (0, 1.003, 1.525), (0, 1.27, 1.758), 0.005, seg=5, r2=0.003)
    bm.normal_update()
    kit.uv_punto(bm, bm.faces)
    kit.uv_scatola(specchi, specchi.faces)
    kit.unisci(bm, specchi, 1)
    kit.liscia(off.oggetto("Body_Mirrors", bm, off.m("fessura"), off.m("cromo")), 45)


def interni(off):
    """Sedili alti coi poggiatesta, divano, plancia con gli strumenti al centro, volante a sinistra, cappelliera, pannelli."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.58))
        kit.prisma(bm, [(-0.36, 0.30), (0.10, 0.30), (0.14, 0.50), (-0.36, 0.53)], 0, *xs)
        kit.prisma(bm, [(0.06, 0.48), (0.20, 0.48), (0.36, 1.06), (0.24, 1.08)], 0, *xs)
        kit.prisma(bm, [(0.29, 1.10), (0.38, 1.09), (0.41, 1.25), (0.33, 1.26)], 0, *sorted((s * 0.23, s * 0.45)))
        kit.scatola(bm, *sorted((s * 0.70, s * 0.72)), -0.80, 0.80, 0.27, 0.86)
        kit.prisma(bm, [(1.04, 1.03), (1.11, 1.02), (1.13, 1.13), (1.07, 1.14)], 0, *sorted((s * 0.22, s * 0.44)))
    kit.prisma(bm, [(0.52, 0.30), (0.98, 0.30), (0.98, 0.50), (0.50, 0.53)], 0, -0.62, 0.62)
    kit.prisma(bm, [(0.90, 0.48), (1.04, 0.48), (1.14, 1.00), (1.03, 1.02)], 0, -0.60, 0.60)
    kit.prisma(bm, [(-0.98, 0.62), (-0.62, 0.62), (-0.58, 0.86), (-0.68, 0.96), (-0.98, 0.99)], 0, -0.64, 0.64)
    kit.prisma(bm, [(-0.72, 0.95), (-0.62, 0.93), (-0.68, 1.02), (-0.80, 1.02)], 0, -0.20, 0.20)
    kit.scatola(bm, -0.56, 0.56, 1.15, 1.50, 0.955, 0.985)
    kit.scatola(bm, -0.08, 0.08, -0.66, 0.45, 0.26, 0.36, smusso=0.02)
    kit.prisma(bm, [(-0.66, 0.36), (-0.50, 0.36), (-0.60, 0.78), (-0.66, 0.78)], 0, -0.12, 0.12)
    kit.scatola(bm, -0.70, 0.70, -0.86, 0.80, 0.264, 0.276)
    kit.scatola(bm, -0.68, 0.68, -0.875, -0.855, 0.264, 0.70)
    kit.scatola(bm, -0.46, 0.46, 0.80, 1.16, 0.264, 0.276)
    kit.tubo(bm, (0.0, -0.52, 0.66), (0.0, -0.44, 0.78), 0.012, seg=6)
    ce = Vector((0.34, -0.46, 0.93))
    n = Vector((0.0, 0.90, 0.43)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.185 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, ce, ce + (u * math.cos(t) + w * math.sin(t)) * 0.185, 0.013, seg=4)
    kit.disco(bm, ce, n, 0.06, seg=8, spessore=0.04)
    kit.tubo(bm, ce, ce - n * 0.28, 0.03, seg=6)
    kit.scatola(bm, -0.12, 0.12, -0.40, -0.375, 1.30, 1.365, smusso=0.01)
    kit.tubo(bm, (0.0, -0.39, 1.36), (0.0, -0.40, 1.42), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("lancetta_ipsilon")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    intera = bm.copy()                       # la lamiera senza tagli: ci si appoggiano fari, linee e cromature
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.76)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    finestre(off, bm)
    if not BLOCCO:
        tagli(bm)
        kit.scurisci_fondo(bm, lambda v: F.x_fianco(v.co.y, 0.3) - abs(v.co.x) if abs(v.co.y) < 1.5 else 0.6 - abs(v.co.x), -1.85, 1.68, z_max=0.35)
    bm.normal_update()
    print("[ipsilon] scocca:", sum(len(f.verts) - 2 for f in bm.faces), "triangoli prima di alleggerire")
    kit.alleggerisci(bm, 1.2)
    print("[ipsilon] scocca:", sum(len(f.verts) - 2 for f in bm.faces), "triangoli")
    bm.normal_update()
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto")), 32, pesata=True)
    ruote(off)
    stop = spoiler(off)
    if not BLOCCO:
        kit.unisci(luci["Taillights"], stop)
        nero, cromo = luci_e_linee(off, intera, luci)
        kit.liscia(off.oggetto("Body_Seams", nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Chrome", cromo, off.m("cromo")), 40)
        accessori(off, intera)
        interni(off)
        kit.prisma(luci["Numberplate_Rear"], [(1.708, 0.862), (1.714, 0.864), (1.678, 0.973), (1.672, 0.971)], 0, -0.26, 0.26)
        kit.prisma(luci["Numberplate_Front"], [(-1.989, 0.215), (-1.979, 0.215), (-1.979, 0.325), (-1.989, 0.325)], 0, -0.18, 0.18)
        r = D["ruote"]
        kit.sottoscocca(off, -1.55, 1.50, lambda y: 0.60, lambda y: F._fondo(F.in_giro((0.76, y, 0))[0]) - 0.006,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.17)
        for nome, bl in luci.items():
            if nome.startswith("Number"):
                bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
