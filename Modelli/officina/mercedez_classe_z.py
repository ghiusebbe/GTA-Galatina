"""Ricetta: Mercedez Classe Z Limousine, ammiraglia tedesca del 2020 (veicolo 409 del gioco), fatta da zero dai disegni.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: drawingdatabase.com 'Mercedes-Benz S-Class W223 (2020)' (https://drawingdatabase.com/mercedes-benz-s-class-w223-2020/),
  8320x4976 px, quattro viste alla stessa scala con le quote stampate: 5,179 x 1,954 (2,109 con gli specchietti) x 1,503 m,
  passo 3,106, sbalzi 0,877 e 1,196, carreggiate 1,660 / 1,688.
Muso verso -Y, sinistra = +X, terra a z = 0.

La superficie sta in mercedez_classe_z_forma.py. Fili e pezzi appoggiati usano gli attrezzi di alfaremo_165.py.
Niente stella: ne' sul cofano ne' nella griglia; ci va lo stemma del gioco (Tools/posa_stemmi.py).
Stimati: interni, sotto, disegno dei cerchi (dalla raccolta comune), dentro dei fari, profondita' di griglia e prese d'aria.

Uso: blender -b --python Modelli/officina/mercedez_classe_z.py -- <cartella>          prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/mercedez_classe_z.py -- <cartella> blocco   solo la forma
     blender -b --python Modelli/officina/mercedez_classe_z.py                         zip per il gioco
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
import mercedez_classe_z_forma as F          # noqa: E402
from alfaremo_165 import CHIARO, LUCE, NERO, PLASTICA, ROSSO, Appoggio, dentro, doppio, lato, rada, tutta  # noqa: E402
from lamina import inviluppo                 # noqa: E402

D, L, P = F.D, F.L, F.D["fianco"]
PORTE = 5                                    # provvisorio: fianco dei vetri, prima dei tagli
CERCHIO = "Wheel_Sport2G_5SP"                # cinque razze doppie, come nel disegno
BLOCCO = "blocco" in kit.argomenti()
ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.56) for k in ("ant", "post")]
FUMO = LUCE(1212, 250, 1292, 330)            # grigio fumo quasi liscio: il fondo del faro, scuro come il vero
c = lambda f: f.calc_center_median()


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
        if zona == "sopra" and 3 <= i < 6 and -0.73 < y < 1.46:
            m = PORTE
        elif zona == "sopra" and i >= F.W and (-0.88 < y < -0.13 or 1.46 < y < 2.0) and not BLOCCO:
            m = NERO                         # parabrezza e lunotto: i bordi sono righe della maglia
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
        print("[classe_z] ATTENZIONE: spigoli aperti", len(aperti), [tuple(round(q, 3) for q in e.verts[0].co) for e in aperti[:4]])
    bm.normal_update()
    return bm


def passaruota_neri(bm):
    for f in bm.faces:
        for y, z, r, fondo in ARCHI:
            if math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 and (abs(f.normal.x) < 0.3 or abs(c(f).x) < fondo + 0.01):
                f.material_index = NERO


def pieghe(bm):
    """Marca vive le pieghe della lamiera: la riga del fianco, l'orlo sotto i fari, le due righe del paraurti dietro, la fascia fra i fanali."""
    def su(v):
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if -1.90 < y < 1.41 and abs(x - F._sx(y)) < 0.002 and abs(z - F._sz(y)) < 0.002:
            return "fianco"
        if y > 1.94:
            for k in (3, 4):
                if abs(z - F.RIGHE[k](F.S(x, y))) < 0.0015:
                    return k
        if y > 2.35 and abs(z - F.RIGHE[7](F.S(x, y))) < 0.0015:
            return 7
        if -2.31 < y < -1.9 and z > 0.58 and abs(z - F.RIGHE[5](F.S(x, y))) < 0.0015:
            return 5
    for e in bm.edges:
        a, b = (su(v) for v in e.verts)
        if a and a == b and (e.verts[0].co.xy - e.verts[1].co.xy).length > 0.008:
            e.smooth = False


def finestre(off, bm):
    """Fascia nera dei finestrini, poi i vetri."""
    fr, di = D["fronte"], D["dietro"]
    scuro = inviluppo(P_ALTO + [(y, z + 0.006) for _, y, z in L["cintura"] if -0.71 < y < 1.42] + [(1.425, 1.034)])
    for s in (1, -1):
        for f in kit.taglia_vista(bm, scuro, "fianco", s, lambda f: f.material_index == PORTE and c(f).x * s > 0.4, convesso=True):
            f.material_index = NERO
    for f in bm.faces:
        if f.material_index > PLASTICA:
            f.material_index = 0
    nero = lambda f: f.material_index == NERO
    prove = [("Windshield", doppio(fr["parabrezza_vetro"]), "fronte", 1, lambda f: nero(f) and -1.0 < c(f).y < -0.12 and c(f).z > 0.98 and f.normal.y < -0.1),
             ("Glass_Rear", doppio(di["lunotto_vetro"]), "dietro", 1, lambda f: nero(f) and 1.44 < c(f).y < 2.13 and c(f).z > 1.07 and f.normal.y > 0.1)]
    for s, lt in ((1, "L"), (-1, "R")):
        fianco = lambda f, s=s: nero(f) and c(f).x * s > 0.4 and c(f).z > 0.98 and -0.74 < c(f).y < 1.45 and f.normal.x * s > 0.25
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(P["vetro_porta_ant"]), "fianco", s, fianco)]
        prove += [(f"Glass_Quarter_{lt}", inviluppo(P["vetro_porta_post"]), "fianco", s, fianco), (f"Glass_Quarter_Back_{lt}", inviluppo(P["deflettore"]), "fianco", s, fianco)]
    kit.apri_vetri(off, bm, prove, convesso=True)
    for nome in ("Windshield", "Glass_Rear"):    # vetri curvi: lisci, se no il riflesso viene a strisce
        kit.liscia(bpy.data.objects[nome], 40)


P_ALTO = [tuple(p) for p in L["vetri_alto"]]


def tagli(bm):
    """Muso: griglia, presa d'aria larga e presa bassa. Coda: vano della targa, scarichi, estrattore."""
    fr, di = D["fronte"], D["dietro"]
    davanti = lambda f: c(f).y < -1.98 and c(f).z < 0.82 and f.normal.y < -0.15
    dietro = lambda f: c(f).y > 2.30 and c(f).z < 0.95 and f.normal.y > 0.2
    kit.incavo_vista(bm, doppio(fr["griglia"]), "fronte", fondo=0.060, bordo=0.004, scelta=davanti, convesso=True)
    kit.incavo_vista(bm, doppio([(0, 0.4215), (0.35, 0.4285), (0.42, 0.4465), (0.42, 0.327), (0, 0.328)]), "fronte", fondo=0.045, bordo=0.004, scelta=davanti, convesso=True)
    for s in (1, -1):
        kit.incavo_vista(bm, inviluppo([(s * x, z) for x, z in fr["bocca"] if x > 0.42] + [(s * 0.424, 0.448), (s * 0.424, 0.327)]), "fronte", fondo=0.045, bordo=0.004,
                         scelta=lambda f: davanti(f) and c(f).x * s > 0.3, convesso=True)
        kit.incavo_vista(bm, inviluppo(scarico(s, 0.004)), "dietro", fondo=0.050, bordo=0.004, scelta=lambda f: dietro(f) and c(f).x * s > 0.3, convesso=True)
    kit.incavo_vista(bm, doppio(fr["sotto"]), "fronte", fondo=0.030, bordo=0.003, scelta=lambda f: c(f).y < -1.98 and c(f).z < 0.30, convesso=True)
    kit.incavo_vista(bm, doppio(di["vano"]), "dietro", fondo=0.014, bordo=0.012, materiale=None, scelta=dietro, convesso=True)
    for f in kit.taglia_vista(bm, doppio([(0, 0.372), (0.41, 0.372), (0.45, 0.335), (0.40, 0.30), (0, 0.29)]), "dietro", 1, lambda f: c(f).y > 2.30 and c(f).z < 0.45, convesso=True):
        f.material_index = PLASTICA
    bm.normal_update()


def scarico(s, k=0.0):
    """Contorno (x, z) di un terminale: un ovale schiacciato, `k` lo stringe."""
    x, z, a, b = D["dietro"]["scarico"]
    return [(s * x + (a - k) * _sg(math.cos(t), 0.55), z + (b - k) * _sg(math.sin(t), 0.75)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]


def su_fianco(nome):
    """Una linea della porta [(y, z)] con la sua x."""
    return [(F.x_di(y, z), y, z) for y, z in D["porta"][nome]]


def giro_porta_davanti():
    """Bordo della porta davanti (la linea dello sportello in Modelli/sportelli.json): giù davanti, sotto, su dietro, lungo il tetto."""
    giu = D["porta"]["giu"]
    sotto = [(F.x_fianco(y, giu), y, giu) for y in (-0.5, -0.2, 0.1)]
    return su_fianco("ant")[::-1] + sotto + su_fianco("b") + su_fianco("montante_b")[1:] + [p for p in reversed(L["gronda"]) if -0.70 < p[1] < 0.37]


def fili(ap):
    """Fessure e guarnizioni: fili neri, non solchi. Cromature attorno ai finestrini, in fondo alle porte e fra i fanali."""
    giu = D["porta"]["giu"]
    for s in (1, -1):
        ap.filo(rada(lato(L["cofano"], s)), passo=0.10)
        ap.filo(rada(lato(L["muso_faro"][:3], s)), 0.006, passo=0.05)
        ap.filo(dentro(lato(giro_porta_davanti(), s), 0.0095), 0.007, 0.0050, True, 0.055)
        ap.filo(rada(lato([(F.x_fianco(y, giu), y, giu) for y in (0.330, 0.7, 1.05)] + su_fianco("post") + [(F.x_di(y, z), y, z) for y, z in L["gronda_dietro"][::-1]], s)), passo=0.08)
        ap.filo(rada(lato([(F.x_di(y, z), y + 0.010, z) for y, z in D["porta"]["montante_b"]], s)), passo=0.10)
        ap.filo(rada(lato(L["costola"][8:20], s)), 0.005, 0.0015, passo=0.12)
        ap.filo(rada(lato(L["baule"], s), 0.0005), 0.006, passo=0.08)
        ap.filo(rada(lato(L["baule_giu"][:3], s), 0.0005), 0.006, passo=0.03)
        ap.filo(rada(lato(L["paraurti_dietro"], s)), 0.006, passo=0.08)
        ap.filo(rada(lato([(0.890, -1.86, 0.797), (0.915, -1.81, 0.783), (0.935, -1.765, 0.765)], s)), 0.006, passo=0.05)
        ap.filo(rada(lato(L["piega_griglia"], s)), 0.005, 0.003, passo=0.05)
        # cornice cromata dei finestrini: fra la guarnizione e il bordo della porta
        alto = [((F.x_di(y, z + 0.013)), y, z + 0.013) for y, z in P_ALTO if y < 1.40]
        basso = [(F.x_di(y, z - 0.010), y, z - 0.010) for _, y, z in L["cintura"] if -0.70 < y < 1.42]
        for tratto in ([p for p in alto if p[1] < 0.36], [p for p in alto if p[1] > 0.39] + [(F.x_di(1.436, 1.075), 1.436, 1.075), (F.x_di(1.452, 1.035), 1.452, 1.035)],
                       [p for p in basso if p[1] < 0.31], [p for p in basso if p[1] > 0.34] + [(F.x_di(1.45, 1.020), 1.45, 1.020)]):
            ap.riga(lato(tratto, s), 0.017, 0.006, passo=0.08)
        su, sotto = P["listello_su"], P["listello_giu"]                                          # listello cromato in fondo alle porte
        zz = lambda y: ((float(np.interp(y, *F.tab(su))) + float(np.interp(y, *F.tab(sotto)))) / 2)
        for a, b in ((-1.045, -0.810), (-0.795, 0.305), (0.318, 1.050)):
            ap.riga(lato([(F.x_fianco(y, zz(y)), y, zz(y)) for y in np.linspace(a, b, max(3, int((b - a) / 0.18)))], s), 0.024, 0.008, passo=0.20)
        for y, z, r, _ in ARCHI:                                                                 # labbro dei passaruota, in tinta
            giro = [(y + (r + 0.021) * math.cos(t), z + (r + 0.021) * math.sin(t)) for t in np.linspace(-0.22, math.pi + 0.22, 27)]
            ap._posa(ap.vernice, [(s * F.x_fianco(u, w), u, w) for u, w in giro], 0.040, 0.0045, False, 0.20)
    ap.filo(rada(tutta(L["cofano_muso"])), 0.007, passo=0.08)
    al = BVHTree.FromBMesh(ap.src)
    q = [(x, z) for x, _, z in reversed(L["baule_giu"][2:])]                                       # fondo del baule: letto da dietro
    q = [(x, float(np.interp(x, *F.tab(q)))) for x in np.linspace(0, q[-1][0], 13)]
    ap.filo(tutta([(x, al.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))[0].y, z) for x, z in q]), 0.007, passo=0.08)
    ap.riga(tutta([(x, y, (z + w) / 2) for (x, y, z), (_, _, w) in zip(L["fascia_su"], L["fascia_giu"])]), 0.026, 0.007, passo=0.08)       # fascia cromata fra i fanali
    y0, z0 = 1.815, 0.935                                                                        # sportellino del serbatoio, solo a destra
    q = [(y0 + 0.112 * _sg(math.cos(a), 0.55), z0 + 0.042 * _sg(math.sin(a), 0.55)) for a in np.linspace(0, 2 * math.pi, 29)[:-1]]
    ap.filo([(-F.x_di(y, z), y, z) for y, z in q], 0.005, 0.002, True)


_sg = lambda a, e: math.copysign(abs(a) ** e, a)


def fari(ap, luci):
    """Fari affusolati: fondo fumo, la riga di luce lungo l'orlo di sopra, il proiettore tondo in mezzo a due quadrati."""
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["faro_giu"], s), lato(L["faro_su"], s), 18, 5, 0.010, FUMO)
        kit.unisci(luci["Headlights"], n)
        ap.filo(lato(L["faro_giu"] + L["faro_su"][-2:0:-1], s), 0.011, 0.004, True)

        def punto(x, z):
            p, no, _, _ = al.ray_cast(Vector((s * x, -4, z)), Vector((0, 1, 0)))
            return p, no
        su = [(x, z - 0.013) for x, _, z in L["faro_su"][1:-1]]
        giu = [(x, z - 0.011) for x, z in su]
        n, _ = kit.nastro_3d(ap.src, [tuple(punto(x, z)[0]) for x, z in giu], [tuple(punto(x, z)[0]) for x, z in su], 14, 1, 0.0135, CHIARO)
        kit.unisci(luci["Headlights"], n)
        p, no = punto(0.712, 0.712)
        kit.luce_tonda(luci["Headlights"], p + no * 0.008, no, 0.040, kit.rett_luce("faro_tondo"), seg=16, spessore=0.012, bombatura=0.008, anelli=2)
        for q in (((0.572, 0.690), (0.580, 0.728), (0.633, 0.742), (0.640, 0.704)), ((0.788, 0.742), (0.792, 0.775), (0.852, 0.787), (0.858, 0.752))):
            a, b, e, d = (tuple(punto(*u)[0]) for u in q)
            n, _ = kit.nastro_3d(ap.src, [a, d], [b, e], 3, 1, 0.0135, CHIARO)
            kit.unisci(luci["Headlights"], n)
            ap.filo([a, b, e, d], 0.005, 0.014, True)


def fanali(ap, luci):
    """Fanali a goccia rossi, con la riga chiara della retromarcia; catarifrangenti nel paraurti."""
    for s in (1, -1):
        n, _ = kit.nastro_3d(ap.src, lato(L["fanale_giu"], s), lato(L["fanale_su"], s), 18, 5, 0.009, ROSSO)
        kit.unisci(luci["Taillights"], n)
        ap.riga(lato(L["fanale_su"], s), 0.009, 0.0110, passo=0.06)
        ap.filo(lato(L["fanale_giu"], s), 0.009, 0.0035)
        al = BVHTree.FromBMesh(ap.src)
        su = lambda x, z: tuple(al.ray_cast(Vector((s * x, 4, z)), Vector((0, -1, 0)))[0])
        n, _ = kit.nastro_3d(ap.src, [su(x, 0.884) for x in (0.79, 0.70, 0.60, 0.50, 0.44)], [su(x, 0.897) for x in (0.79, 0.70, 0.60, 0.50, 0.44)], 8, 1, 0.012, CHIARO)
        kit.unisci(luci["Taillights"], n)
        q = D["dietro"]["catarifrangente"]
        n, _ = kit.nastro_3d(ap.src, [su(x, 0.597) for x in (0.755, 0.70, 0.62, 0.52)], [su(x, 0.617) for x in (0.752, 0.70, 0.62, 0.515)], 6, 1, 0.006, ROSSO)
        kit.unisci(luci["Taillights"], n)


def _anello(dove, bordo, strati, posto):
    """Una cornice chiusa attorno a un bordo [(x, z)]: ogni strato (verso l'interno, quanto sporge) è un giro."""
    n = len(bordo)
    cx, cz = np.mean(bordo, 0)
    q = np.array(bordo, float)
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    no = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - (cx, cz)) * no).sum() > 0:
        no = -no
    bm = bmesh.new()
    giri = [[bm.verts.new(posto(x, z, h)) for x, z in q + no * d] for d, h in strati]
    for a, b in zip(giri, giri[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.normal_update()
    if sum(f.normal.y * f.calc_area() for f in bm.faces) * (1 if posto(0, 0.5, 0)[1] > 0 else -1) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    kit.unisci(dove, bm)


def griglia(ap):
    """La griglia grande cromata con le lamelle doppie, le lamelle della presa larga, il listello cromato in basso e il portatarga."""
    fr = D["fronte"]
    pr = F.morbida([(z, y) for y, z in D["profilo_muso"][5:14]])
    pi = F.morbida([tuple(p) for p in D["muso_pianta"]] + [(0.51, 0.068)])
    yy = lambda x, z: pr(z) + pi(abs(x))
    posto = lambda x, z, h: (float(x), yy(x, z) - h, float(z))
    meta = [tuple(p) for p in fr["cornice"]]
    giro = meta + [(-x, z) for x, z in meta[-2:0:-1]]
    _anello(ap.chiaro, giro, ((-0.001, -0.012), (0.001, 0.016), (0.008, 0.026), (0.017, 0.024), (0.023, 0.012), (0.024, -0.030)), posto)
    dentro_ = [tuple(p) for p in fr["griglia"]]
    dx = np.array([p[0] for p in dentro_])
    k = int(dx.argmax())
    alto, basso = F.tab(dentro_[:k + 1]), F.tab(dentro_[k:])
    largo = lambda z: float(np.interp(z, *F.tab([(p[1], p[0]) for p in dentro_[k:]]))) if z < dentro_[k][1] else float(np.interp(z, *F.tab([(p[1], p[0]) for p in dentro_[:k + 1]])))
    for z, h in ((0.688, 0.0085), (0.618, 0.0075), (0.552, 0.0075)):                             # tre lamelle cromate larghe
        xs = largo(z) - 0.004
        kit.unisci(ap.chiaro, kit.loft([[posto(x, z - h, -0.012), posto(x, z - h * 0.3, 0.012), posto(x, z + h, 0.004), posto(x, z + h, -0.014)] for x in np.linspace(-xs, xs, 11)]))
    for z in (0.744, 0.725, 0.706, 0.665, 0.642, 0.596, 0.575, 0.531, 0.511, 0.490):             # lamelle nere in mezzo
        xs = largo(z) - 0.006
        kit.unisci(ap.plastica, kit.loft([[posto(x, z - 0.0035, -0.022), posto(x, z - 0.0035, -0.008), posto(x, z + 0.0035, -0.012), posto(x, z + 0.0035, -0.024)] for x in np.linspace(-xs, xs, 7)]))
    for x in (-0.405, -0.27, -0.135, 0.135, 0.27, 0.405):                                        # costole verticali sottili
        z0, z1 = float(np.interp(abs(x), *basso)) + 0.004, float(np.interp(abs(x), *alto)) - 0.004
        kit.unisci(ap.plastica, kit.loft([[posto(x - 0.002, z, -0.004), posto(x + 0.002, z, -0.004), posto(x + 0.002, z, -0.022), posto(x - 0.002, z, -0.022)] for z in np.linspace(z0, z1, 3)]))
    kit.unisci(ap.chiaro, kit.loft([[posto(x, z, 0.014) for x in (-0.004, 0.004)] + [posto(x, z, -0.010) for x in (0.004, -0.004)] for z in np.linspace(0.477, 0.688, 5)]))
    al = BVHTree.FromBMesh(ap.src)

    def y(x, z):
        return al.ray_cast(Vector((float(x), -4, z)), Vector((0, 1, 0)))[0].y
    boc = [tuple(p) for p in fr["bocca"]]
    fuori = max(boc)[0]
    for z in (0.345, 0.366, 0.387, 0.408, 0.430):                                                 # lamelle della presa larga
        q = boc + boc[:1]
        t = max(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(q, q[1:]) if (a[1] - z) * (b[1] - z) < 0)
        x0 = 0.02 if z < 0.42 else 0.42
        for s in (1, -1):
            kit.unisci(ap.plastica if z in (0.366, 0.408) else ap.chiaro, kit.loft([[(s * x, y(s * x, z) + a, z + b) for a, b in ((0.012, -0.003), (0.008, 0.003), (0.028, 0.003), (0.028, -0.003))]
                                                                                 for x in np.linspace(x0, min(t, fuori) - 0.003, 8)]))
    for s in (1, -1):                                                                            # i due montantini neri fra presa di mezzo e prese di lato
        kit.unisci(ap.plastica, kit.loft([[(s * x, y(s * x, z) + a, z) for x, a in ((0.408, 0.004), (0.410, -0.003), (0.434, -0.003), (0.436, 0.004))] for z in (0.324, 0.36, 0.40, 0.45)]))
    for s in (1, -1):                                                                            # orlo cromato attorno alla presa
        giro = [(s * x, y(s * x, z), z) for x, z in boc[3:-1]]
        ap.riga(giro, 0.008, 0.007, passo=0.05)
    lab = [tuple(p) for p in fr["labbro_cromo"]]
    ap.riga(tutta([(x, y(x, z), z) for x, z in ((0, 0.281), (0.2, 0.281), (0.38, 0.279), (0.46, 0.270), (0.50, 0.262))]), 0.034, 0.008, passo=0.06)
    kit.scatola(ap.nero, -0.268, 0.268, -2.420, -2.380, 0.335, 0.450)                              # portatarga
    del lab


def maniglie(ap):
    """Le quattro maniglie a filo, a pastiglia: cornice scura e corpo in tinta con la riga cromata."""
    for s in (1, -1):
        for y0, y1, z0, z1 in P["maniglie"]:
            ym, zm, a, b = (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2
            giro = [(ym + a * _sg(math.cos(t), 0.6), zm + b * _sg(math.sin(t), 0.75)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
            ap.filo([(s * F.x_di(y, z), y, z) for y, z in giro], 0.005, 0.003, True, 0.05)
            strati = []
            for k, h in ((0.90, -0.004), (0.88, 0.006), (0.70, 0.012), (0.35, 0.014)):
                strati.append([(s * (F.x_di(ym + (y - ym) * k, zm + (z - zm) * k) + h), ym + (y - ym) * k, zm + (z - zm) * k) for y, z in giro])
            kit.unisci(ap.vernice, kit.loft(strati))
            ap.riga([(s * (F.x_di(y, zm) + 0.010), y, zm) for y in np.linspace(y0 + 0.025, y1 - 0.025, 5)], 0.009, 0.006, passo=0.08)


def coda(ap):
    """Le cornici cromate degli scarichi, il listello che le unisce, le lame dell'estrattore."""
    al = BVHTree.FromBMesh(ap.src)
    y = lambda x, z: al.ray_cast(Vector((float(x), 4, float(z))), Vector((0, -1, 0)))[0].y
    for s in (1, -1):
        giro = scarico(s)
        _anello(ap.chiaro, giro, ((-0.004, -0.010), (-0.002, 0.008), (0.006, 0.013), (0.015, 0.008), (0.018, -0.030)), lambda x, z, h: (float(x), y(x, 0.385) - 0.10 * max(0.0, 0.35 - z) + h, float(z)))
        x, z, _, _ = D["dietro"]["scarico"]
        for d in (-0.066, 0.066):                                                                 # i due tubi dentro ogni cornice
            kit.tubo(ap.chiaro, (s * (x + d), 2.50, z), (s * (x + d), y(x + d, 0.385) - 0.022, z), 0.032, seg=10)
            kit.disco(ap.nero, (s * (x + d), y(x + d, 0.385) - 0.021, z), (0, 1, 0), 0.027, seg=10, spessore=0.002)
    ap.riga([(x, y(x, 0.392), 0.392) for x in np.linspace(-0.445, 0.445, 9)], 0.014, 0.007, passo=0.12)
    for x in np.linspace(-0.30, 0.30, 7):
        ym = y(x, 0.345)
        kit.prisma(ap.plastica, [(ym - 0.05, 0.302), (ym - 0.006, 0.312), (ym + 0.007, 0.362), (ym - 0.03, 0.362)], 0, x - 0.004, x + 0.004)


def accessori(ap):
    """Specchietti in tinta, tergicristalli, pinna dell'antenna."""
    specchi = bmesh.new()
    al = BVHTree.FromBMesh(ap.src)
    for s in (1, -1):
        faccia = [(0.858, 1.036), (0.868, 1.014), (0.900, 1.006), (0.960, 1.008), (1.015, 1.018), (1.044, 1.040), (1.050, 1.068), (1.030, 1.105), (0.990, 1.135), (0.940, 1.152), (0.890, 1.155), (0.864, 1.138)]
        cx, cz = 0.950, 1.080
        fette = [(-0.402, 0.002, 0.97), (-0.412, 0.002, 1.0), (-0.470, 0.0, 0.99), (-0.530, -0.008, 0.90), (-0.580, -0.018, 0.72), (-0.612, -0.030, 0.46), (-0.622, -0.036, 0.22)]
        kit.unisci(ap.vernice, kit.loft([[(s * (cx + dx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, dx, k in fette]))
        f = specchi.faces.new([specchi.verts.new((s * (cx + (x - cx) * 0.88), -0.4005, cz + (z - cz) * 0.86)) for x, z in faccia])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        riga = [(s * (cx + dx + (1.046 - cx) * k), y - 0.004, 1.052) for y, dx, k in ((-0.44, 0.0, 1.0), (-0.50, -0.003, 0.96), (-0.55, -0.012, 0.84), (-0.59, -0.022, 0.62))]      # freccia nello specchietto
        for a, b in zip(riga, riga[1:]):
            kit.tubo(ap.chiaro, a, b, 0.006, seg=4)
        x_ = lambda y, z: al.ray_cast(Vector((4, y, z)), Vector((-1, 0, 0)))[0].x
        base = [(-0.715, 1.000), (-0.560, 1.008), (-0.560, 1.095), (-0.600, 1.072)]                                    # triangolo nell'angolo del vetro
        kit.unisci(ap.nero, kit.loft([[(s * (x_(y, z) - 0.010), y, z) for y, z in base], [(s * (x_(y, z) + 0.006), y, z) for y, z in base]]))
        a = [(-0.610, 0.985), (-0.450, 0.985), (-0.450, 1.012), (-0.580, 1.016)]                                        # braccio
        kit.unisci(ap.vernice, kit.loft([[(s * 0.835, y, z) for y, z in a], [(s * 0.940, y + 0.010, z + 0.018) for y, z in a]]))

    def su(x, z, h, verso=-1):               # punto sul vetro visto da davanti (o da dietro)
        hit, no, _, _ = al.ray_cast(Vector((x, 4 * verso, z)), Vector((0, -verso, 0)))
        return hit + no * h
    for perno, lama in (((0.55, 1.022), [(0.42, 1.040), (0.22, 1.048), (0.0, 1.046), (-0.14, 1.038)]), ((-0.60, 1.022), [(-0.50, 1.038), (-0.36, 1.046), (-0.24, 1.048), (-0.10, 1.060)])):
        q = [su(x, z, 0.012) for x, z in lama]
        for a, b in zip(q, q[1:]):
            kit.tubo(ap.nero, a, b, 0.007, seg=4)
        kit.tubo(ap.nero, su(*perno, 0.014), q[1] + Vector((0, 0, 0.004)), 0.009, seg=5, r2=0.006)
    b = al.ray_cast(Vector((0, 1.33, 4)), Vector((0, 0, -1)))[0]                                                        # pinna in fondo al tetto
    kit.unisci(ap.vernice, kit.loft([[(x * 0.026 * k, b.y + dy, b.z - 0.012 + h * hz) for x, hz in ((-1, 0), (-0.5, 0.8), (0, 1), (0.5, 0.8), (1, 0))]
                                     for dy, k, h in ((-0.060, 0.35, 0.018), (-0.02, 0.9, 0.040), (0.03, 1.0, 0.062), (0.070, 0.6, 0.066), (0.082, 0.3, 0.020))]))
    return specchi


def interni(off):
    """Quattro poltrone coi poggiatesta, plancia liscia con lo schermo grande in mezzo, volante a sinistra, tunnel lungo, ripiano dietro, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.13, s * 0.69))
        kit.prisma(bm, [(-0.30, 0.28), (0.20, 0.28), (0.24, 0.48), (-0.30, 0.52)], 0, *xs)
        kit.prisma(bm, [(0.15, 0.46), (0.31, 0.46), (0.48, 1.05), (0.34, 1.07)], 0, *xs)
        kit.prisma(bm, [(0.40, 1.08), (0.49, 1.07), (0.52, 1.25), (0.44, 1.26)], 0, *sorted((s * 0.27, s * 0.55)))
        kit.scatola(bm, *sorted((s * 0.835, s * 0.850)), -0.72, 1.35, 0.29, 0.96)
        kit.prisma(bm, [(0.86, 0.28), (1.36, 0.28), (1.36, 0.48), (0.84, 0.51)], 0, *sorted((s * 0.08, s * 0.68)))
        kit.prisma(bm, [(1.32, 0.46), (1.46, 0.46), (1.62, 1.03), (1.49, 1.05)], 0, *sorted((s * 0.06, s * 0.68)))
        kit.prisma(bm, [(1.54, 1.04), (1.62, 1.03), (1.64, 1.17), (1.57, 1.18)], 0, *sorted((s * 0.24, s * 0.50)))
    kit.prisma(bm, [(-0.90, 0.60), (-0.56, 0.60), (-0.52, 0.84), (-0.62, 0.950), (-0.86, 0.965)], 0, -0.78, 0.78)
    kit.prisma(bm, [(-0.62, 0.94), (-0.55, 0.92), (-0.57, 1.030), (-0.66, 1.020)], 0, 0.24, 0.58)                       # quadro strumenti
    kit.prisma(bm, [(-0.56, 0.62), (-0.44, 0.62), (-0.53, 0.94), (-0.58, 0.94)], 0, -0.16, 0.16)                       # schermo grande
    kit.scatola(bm, -0.58, 0.58, 1.58, 2.02, 1.060, 1.080)                                    # ripiano dietro
    kit.scatola(bm, -0.11, 0.11, -0.56, 1.20, 0.28, 0.46, smusso=0.02)
    kit.scatola(bm, -0.830, 0.830, -0.76, 1.34, 0.262, 0.274)
    kit.scatola(bm, -0.80, 0.80, -0.78, -0.76, 0.262, 0.72)
    kit.scatola(bm, -0.62, 0.62, 1.34, 1.48, 0.262, 0.48)
    ce = Vector((0.41, -0.38, 0.90))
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
    kit.scatola(bm, -0.13, 0.13, -0.38, -0.355, 1.275, 1.330, smusso=0.01)
    kit.tubo(bm, (0.0, -0.365, 1.32), (0.0, -0.35, 1.350), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2), ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"][k == "post"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("mercedez_classe_z")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e fasce
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.84)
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
    kit.alleggerisci(bm, 2.6)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    passaruota_neri(bm)
    print("[classe_z] scocca:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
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
        griglia(ap)
        maniglie(ap)
        coda(ap)
        specchi = accessori(ap)
        for b in (ap.nero, ap.plastica, ap.chiaro, ap.vernice, specchi):
            b.normal_update()
        kit.uv_punto(ap.nero, ap.nero.faces)
        kit.uv_punto(ap.plastica, ap.plastica.faces, kit.UV_PLASTICA)
        for b in (ap.chiaro, ap.vernice, specchi):
            kit.uv_scatola(b, b.faces)
        kit.liscia(off.oggetto("Body_Seams", ap.nero, off.m("fessura")), 40)
        kit.liscia(off.oggetto("Body_Plastic", ap.plastica, off.m("sotto")), 40)
        kit.unisci(ap.chiaro, specchi)
        kit.liscia(off.oggetto("Body_Chrome", ap.chiaro, off.m("cromo")), 40)
        kit.liscia(off.oggetto("Body_Trim", ap.vernice, off.m("corpo")), 40)
        interni(off)
        al = BVHTree.FromBMesh(ap.src)
        ya, yb = (al.ray_cast(Vector((0.1, 4, z)), Vector((0, -1, 0)))[0].y - 0.008 for z in (0.775, 0.885))
        kit.prisma(luci["Numberplate_Rear"], [(ya - 0.010, 0.775), (ya, 0.775), (yb, 0.885), (yb - 0.010, 0.885)], 0, -0.26, 0.26)
        kit.scatola(luci["Numberplate_Front"], -0.26, 0.26, -2.427, -2.420, 0.337, 0.448)
        r = D["ruote"]
        kit.sottoscocca(off, -2.20, 2.05, lambda y: 0.68, lambda y: F.RIGHE[0](F.S(0.82, y)) + 0.006,
                        [(r[k]["y"], r[k]["z"], r["carreggiata"][k == "post"]) for k in ("ant", "post")], motore="davanti", trazione="dietro", scarico=1, luce=0.14)
        for nome, bl in luci.items():
            bl.normal_update()
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
