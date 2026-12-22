"""Ricetta: Lancetta Stratosfera, coupé a cuneo da strada degli anni '70 (veicolo 541 del gioco), fatta da zero coi
riferimenti trovati online. Tinta unita, senza livrea.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com/blueprints/9621 "1972 Lancia Stratos HF Coupe", Creative Commons, 1898x1062 px al tratto,
  quotato (3710, 1750, 1110, 2180, 1430, 1460), 328,5 px/m. Letto con Tools/tavola_disegno.py (calibrazione in
  lancetta_stratosfera_tavola.json, misure in lancetta_stratosfera_disegno.json). Le quattro viste tornano fra loro
  entro lo 0,9%.
- accessori della versione da strada (barra dietro il tetto e spoiler in coda neri, specchietto solo a sinistra,
  scarico di traverso sotto la coda, tappi sui fianchi): getoutlines.com/blueprints/2352 "Lancia Stratos HF Stradale",
  troppo piccolo (792 px) per le misure. Sezioni di controllo: getoutlines.com/blueprints/9622 (disegno di Roger Taylor).
- scheda tecnica (it.wikipedia.org/wiki/Lancia_Stratos_HF, en.wikipedia.org/wiki/Lancia_Stratos, aperte e lette):
  lunghezza 3,71, larghezza 1,75, altezza 1,08-1,11, passo 2,18, carreggiate 1,43 / 1,46, gomme 205/70 VR14, motore
  centrale di traverso, trazione dietro.
Stimati (il disegno non li dice): interni, scarico, specchietto, disegno dei cerchi (il più vicino della raccolta).
Muso verso -Y, sinistra = +X, terra a z = 0.

Com'è fatta: corpo basso con kit.scafo_a_binari (il cuneo del muso si ottiene dritto e poi si piega ad arco in
pianta), abitacolo a parte appoggiato sopra (il parabrezza avvolge: la sua base è un arco, quindi superfici rigate fra
la base e la cima, non sezioni), parafanghi davanti e dietro come superfici loro fra la linea sul cofano e il labbro.

Uso: blender -b --python Modelli/officina/lancetta_stratosfera.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/lancetta_stratosfera.py                 zip in Modelli/veicoli_esterni/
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

D = kit.Disegno(os.path.join(QUI, "lancetta_stratosfera_disegno.json"))
M, R, F, C, AC = D["muso"], D["coda"], D["fianco_dettagli"], D["cabina"], D["accessori"]
RU = D["ruote"]
Y0, Y1 = M["punta"][0] - 0.003, R["faccia_y"]
YP = M["piega"][0]                           # piega fra il cofano e il labbro del muso


def f_tab(pts):
    a, b = kit.tab(pts)
    return lambda t: float(np.interp(t, a, b))


# ---- il muso è ad arco in pianta: si costruisce dritto e poi si piega --------------------------------------
def freccia(x):
    return M["arco_pianta"] * x * x


def peso_muso(y):
    return min(1.0, max(0.0, (-1.55 - y) / 0.33))


def raddrizza(y, x):
    """La y prima della piega ad arco, di un punto letto sul disegno a (x, y)."""
    a = y
    for _ in range(12):
        a = y - freccia(x) * peso_muso(a)
    return a


# ---- linee di stile del corpo basso, lette sul fianco e da sopra --------------------------------------------
_top = [(y, z) for y, z in D["contorni"]["fianco_sopra"]]
_alto = f_tab([(Y0, 0.434), (YP - 0.028, 0.462), (YP, M["piega"][1])] +
              kit.liscia_linea([p for p in _top if YP + 0.02 < p[0] < -0.96], 0.04, 3, a=-0.97) +
              [(-0.94, 0.752), (-0.495, 0.772), (0.04, 0.812), (0.40, 0.832), (0.60, 0.840), (0.925, 0.852)] +
              kit.liscia_linea([p for p in _top if 1.14 < p[0] < Y1 - 0.02], 0.05, 3) + [(Y1, 0.789)])
_pz = f_tab([(Y0, 0.4335), (YP - 0.002, 0.501)] +
            [(raddrizza(y, 0.695), z) for y, z in D.linea("piega_av", passo=0.05, finestra=3)] +
            D.linea("piega_di", passo=0.08, finestra=3) + [(Y1, 0.776)])
_px = f_tab([(Y0, 0.716), (YP, 0.693), (-1.30, 0.699)] +
            [(y, x) for y, x in D.linea("piega_pianta_di", passo=0.12, finestra=3)] + [(Y1, 0.733)])
_fz = f_tab([(Y0, 0.4295)] + [(raddrizza(y, 0.74), z) for y, z in D.linea("fianco_av", passo=0.06, finestra=3)] +
            D.linea("fianco_mezzo", passo=0.12, finestra=3) + D.linea("fianco_di", passo=0.10, finestra=3) + [(Y1, 0.583)])
_fx = f_tab([(Y0, 0.7215)] +
            [(raddrizza(y, x), x) for y, x in D["contorni"]["mezza"] if -1.88 < y < -1.43][::4] +
            [(-0.75, 0.826), (0.0, 0.829), (0.77, 0.831), (1.38, 0.820), (Y1, 0.790)])
_sotto = f_tab([(Y0, 0.4255)] +
               kit.liscia_linea([p for p in D["contorni"]["fianco_sotto"] if Y0 + 0.012 < p[0] < -1.50], 0.02, 3) +
               [(-1.48, 0.222), (-0.69, F["soglia"]["basso"][1]), (0.69, F["soglia"]["basso"][1]),
                (R["gonna"][0], R["gonna"][1]), (Y1, R["basso"]["centro"])])
# spigoli bassi: soglia fra le ruote, bordo sotto i fari davanti, gonna che rientra dietro
S_ALTO, S_BASSO = F["soglia"]["alto"], F["soglia"]["basso"]
B_ALTO = [(Y0, 0.717, 0.4285), (-1.955, 0.717, 0.415), (-1.91, 0.722, 0.377), (-1.80, 0.735, 0.350), (-1.49, 0.752, 0.307),
          (-0.72, S_ALTO[0], S_ALTO[1]), (0.70, S_ALTO[0], S_ALTO[1]), (1.45, 0.752, 0.405), (Y1, 0.777, 0.530)]
B_BASSO = [(Y0, 0.708, 0.4265), (-1.955, 0.704, 0.395), (-1.91, 0.693, 0.330), (-1.68, 0.675, 0.274), (-1.49, 0.645, 0.240),
           (-0.72, S_BASSO[0], S_BASSO[1]), (0.70, S_BASSO[0], S_BASSO[1]), (1.50, 0.690, 0.318), (Y1, 0.762, R["basso"]["angolo"])]


def da3(tab_, y):
    ys = [p[0] for p in tab_]
    return (float(np.interp(y, ys, [p[1] for p in tab_])), y, float(np.interp(y, ys, [p[2] for p in tab_])))


_cab = f_tab([(y, x) for y, x in D.linea("cabina_pianta", passo=0.08, finestra=3)] + [(C["piede"][1], C["piede"][0])])
_base = f_tab(C["base_z"])


def x_corona(y):
    """Punto a metà della bombatura: sul cofano a 0,45, attorno all'abitacolo lungo la sua base."""
    return float(np.interp(y, [Y0, YP, -1.0, -0.495, -0.30, 1.05, 1.20, Y1],
                           [0.45, 0.45, 0.45, 0.560, _cab(-0.30), _cab(1.05), 0.45, 0.45]))


def z_corona(y):
    zc, zp = _alto(y), _pz(y)
    if y < -0.60:
        return zc - 0.16 * (zc - zp)
    if y < 1.05:
        t = min(1.0, (y + 0.60) / 0.105)
        return (1 - t) * (zc - 0.16 * (zc - zp)) + t * _base(y)
    t = min(1.0, (y - 1.05) / 0.15)
    return (1 - t) * _base(y) + t * (zc - 0.14 * (zc - zp))


def binari():
    ys = sorted({round(float(y), 4) for y in np.arange(Y0, Y1, 0.01)} | {Y0, Y1})
    lin = lambda f: [f(y) for y in ys]
    gonfia = lambda y: float(np.interp(y, [Y0, -1.5, 0.3, 1.0, 1.5, Y1], [0.0, 0.012, 0.012, 0.028, 0.024, 0.014]))
    spalla = lambda y: (0.5 * (_px(y) + _fx(y)) + gonfia(y), y, 0.5 * (_pz(y) + _fz(y)))
    gonna = lambda y: (0.489 if y > -1.2 else 0.44, y, min(da3(B_BASSO, y)[2] - 0.0005,
                       _sotto(y) + float(np.interp(y, [Y0, -1.5, -0.7, 0.7, 1.5, Y1], [0.0003, 0.007, 0.0, 0.0, 0.008, 0.01]))))
    return [lin(lambda y: (0.0, y, _alto(y))), lin(lambda y: (x_corona(y), y, z_corona(y))),
            lin(lambda y: (_px(y), y, _pz(y))), lin(spalla), lin(lambda y: (_fx(y), y, _fz(y))),
            lin(lambda y: da3(B_ALTO, y)), lin(lambda y: da3(B_BASSO, y)), lin(gonna), lin(lambda y: (0.0, y, _sotto(y)))]


def stazioni():
    s = {Y0, Y1, YP, -0.495}
    for a, b, passo in ((Y0 + 0.010, YP, 0.013), (YP, -1.80, 0.03), (-1.80, -0.98, 0.11), (-0.98, -0.50, 0.08), (-0.40, 1.05, 0.16),
                        (1.05, 1.30, 0.08), (1.30, Y1 - 0.02, 0.09)):
        s |= {round(float(y), 4) for y in np.arange(a, b, passo)}
    return sorted(s)


TRA = [2, 1, 1, 1, 1, 1, 0, 0]
SPIGOLI = (2, 4, 5, 6, 8)


# ---- passaruota: le aperture non sono tonde, si legge il contorno ------------------------------------------
def giro_arco(nome, fino=0.05):
    p = kit.liscia_linea(D.punti(nome), passo=0.012, finestra=3)
    # ai lati la linea è quasi verticale: i punti letti, non la media per colonna
    a = sorted(D.punti(nome), key=lambda q: q[0])
    alto = [q for q in p if q[1] > 0.50]
    av = sorted([q for q in a if q[1] <= 0.50 and q[0] < p[len(p) // 2][0]], key=lambda q: q[1])
    di = sorted([q for q in a if q[1] <= 0.50 and q[0] > p[len(p) // 2][0]], key=lambda q: -q[1])
    tutti = [(av[0][0] - 0.012, fino)] + av[::2] + alto[::4] + di[::2] + [(di[-1][0] + 0.012, fino)]
    return kit_rdp(tutti, 0.003)


def kit_rdp(p, eps):
    """Meno punti sulla stessa linea."""
    if len(p) < 3:
        return p
    a, b = np.array(p[0]), np.array(p[-1])
    d = b - a
    n = np.linalg.norm(d) or 1.0
    dist = [abs(d[0] * (q[1] - a[1]) - d[1] * (q[0] - a[0])) / n for q in p]
    i = int(np.argmax(dist))
    if dist[i] <= eps:
        return [p[0], p[-1]]
    return kit_rdp(p[:i + 1], eps)[:-1] + kit_rdp(p[i:], eps)


GIRO_AV, GIRO_DI = giro_arco("arco_av"), giro_arco("arco_di")
ARCHI = [(RU["ant"]["y"], RU["ant"]["z"], 0.40, 0.50, GIRO_AV), (RU["post"]["y"], RU["post"]["z"], 0.40, 0.48, GIRO_DI)]


def su_raggio(nome, centro, angoli):
    """Punti della linea `nome` agli angoli dati, visti dal centro della ruota."""
    q = [(math.atan2(z - centro[1], y - centro[0]), math.hypot(y - centro[0], z - centro[1])) for y, z in D.punti(nome)]
    q = [(a + 2 * math.pi if a < -math.pi / 2 else a, r) for a, r in q]
    a, r = kit.tab(q)
    r = np.convolve(np.pad(r, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    return [(centro[0] + float(np.interp(t, a, r)) * math.cos(t), centro[1] + float(np.interp(t, a, r)) * math.sin(t)) for t in angoli]


def parafango_av(bm):
    """Bombatura davanti: dalla linea sul cofano (che arriva a 0,55 dalla mezzeria) al labbro dell'arco."""
    cc = (-1.087, 0.309)                                       # centro della ruota nel disegno
    est = [math.atan2(z - cc[1], y - cc[0]) for y, z in (D.punti("bolla_av")[0], D.punti("bolla_av")[-1])]
    est = sorted(est)
    ang = [float(a) for a in np.linspace(est[0], est[1], 21)]
    b, o, i = (su_raggio(n, cc, ang) for n in ("bolla_av", "arco_av_fuori", "arco_av"))
    xb = f_tab(D.linea("bolla_pianta", passo=0.03, finestra=3))
    xo = f_tab([(y, x) for y, x in D["contorni"]["mezza"] if -1.45 < y < -0.72][::3])
    righe = []
    for k, ((yb, zb), (yo, zo), (yi, zi)) in enumerate(zip(b, o, i)):
        x0, x1 = xb(yb), xo(yo)
        x0 = min(x0, x1 - 0.004)
        r = []
        for t in (0.0, 0.3, 0.58, 0.82, 1.0):
            r.append((x0 + (x1 - x0) * t, yb + (yo - yb) * t ** 1.3, zb + (zo - zb) * t ** 2.2))
        r[0] = (r[0][0], r[0][1], r[0][2] - 0.004)
        righe.append(r + [(x1 - 0.004, yi, zi), (x1 - 0.09, yi, zi - 0.002)])
    return rete(bm, righe)


def x_scocca(albero, y, z, altrimenti):
    h = albero.ray_cast(Vector((3.0, y, z)), Vector((-1.0, 0.0, 0.0)), 5.0)[0]
    return h.x if h is not None and h.x > 0.4 else altrimenti


def parafango_di(bm, albero):
    """Codolino dietro: anello largo 4 cm fra la linea esterna, a filo della fiancata, e il labbro che sporge."""
    cc = (1.087, 0.306)
    ang = [float(a) for a in np.linspace(-0.02, math.pi + 0.31, 27)]
    b, o, i = (su_raggio(n, cc, ang) for n in ("arco_di_fuori", "arco_di_mezzo", "arco_di"))
    prof = f_tab([(0.18, 0.690), (0.31, 0.762), (0.475, 0.822), (0.56, 0.846), (0.655, 0.866), (0.72, 0.866)])
    righe = []
    for (yb, zb), (yo, zo), (yi, zi) in zip(b, o, i):
        x0 = x_scocca(albero, yb, zb, 0.70)
        x1 = max(x_scocca(albero, yo, zo, 0.70) + 0.012, min(prof(zo), D.mezza(yo) + 0.002 if zo > 0.5 else 9))
        m = (x0 + (x1 - x0) * 0.62, yb + (yo - yb) * 0.40, zb + (zo - zb) * 0.40)
        righe.append([(x0 - 0.004, yb, zb), m, (x1, yo, zo), (x1 - 0.004, yi, zi), (x1 - 0.10, yi, zi - 0.002)])
    return rete(bm, righe)


def rete(bm, righe):
    """Superficie fra righe di punti, a sinistra e specchiata a destra, con le facce verso fuori."""
    for s in (1, -1):
        vv = [[bm.verts.new((s * p[0], p[1], p[2])) for p in r] for r in righe]
        nuove = []
        for a, b in zip(vv, vv[1:]):
            for k in range(len(a) - 1):
                nuove.append(bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])))
        bm.normal_update()
        if sum(f.normal.x * s for f in nuove) < 0:
            for f in nuove:
                f.normal_flip()
    bm.normal_update()


# ---- abitacolo ----------------------------------------------------------------------------------------------
PIEDE, CIMA = Vector(C["piede"]), Vector(C["cima"])
_bpx, _bpy = kit.tab([(x, y) for y, x in D.linea("parabrezza_base", passo=0.012, finestra=1)] + [(PIEDE.x, PIEDE.y)])
_tpx, _tpy = kit.tab([(x, y) for y, x in D.linea("parabrezza_cima", passo=0.004, finestra=1)] + [(CIMA.x, CIMA.y)])
_bpy = _bpy - 0.018 * (1 - _bpx / PIEDE.x)            # nel fianco il vetro comincia 3 cm più avanti che da sopra
S_V = [0.0, 0.16, 0.32, 0.48, 0.64, 0.80, 0.955, 1.0]
T_V = [0.0, 0.0001, 0.02, 0.36, 0.68, 0.955, 1.0]      # il primo tratto è il listello nero sotto il vetro
_gz = f_tab([(CIMA.y, 1.058)] + D.linea("gronda", passo=0.06, finestra=3)[1:])
_gx = f_tab([(CIMA.y, CIMA.x - 0.030)] + [(y, x - 0.033) for y, x in D.linea("gronda_pianta", passo=0.08, finestra=3)] +
            [(y, x) for y, x in D.linea("pendio_pianta", passo=0.08, finestra=3)])
_ctz = f_tab([(C["base_z"][0][0], C["base_z"][0][1])] + kit.liscia_linea([p for p in _top if -0.86 < p[0] < 1.10], 0.03, 1))
Y_T, Y_FINE = C["tetto_y"][0], 1.055


def parabrezza(s, t):
    """Superficie rigata: dalla base ad arco (s = 0 mezzeria, 1 piede del montante) alla cima del vetro."""
    xb, xt = PIEDE.x * s, CIMA.x * s
    b = Vector((xb, float(np.interp(xb, _bpx, _bpy)), 0.742 + (PIEDE.z - 0.752) * s * s))
    yt = float(np.interp(xt, _tpx, _tpy))
    c = Vector((xt, yt, 1.047 - (1.047 - CIMA.z) * s ** 3))
    if t > 0:
        b.z += 0.028 - 0.018 * s
    p = b.lerp(c, t)
    p.z += 0.008 * math.sin(math.pi * t) * s            # ai lati il vetro è appena bombato
    return p


def tetto(y, q):
    """Punto del tetto e del pendio dietro: q = 0 mezzeria, 0,955 gronda, 1 bordo alto della fiancata."""
    xe, ze, zc = _gx(y), _gz(y), max(_ctz(y), _gz(y) + 0.004)
    if q <= 0.955:
        k = q / 0.955
        return Vector((xe * k, y, zc - (zc - ze) * k ** 2.8))
    if y >= Y_T:                                        # sul pendio lo spigolo è uno solo, netto
        return Vector((xe, y, ze)).lerp(Vector((_cab(y), y, _base(y) - 0.012)), 0.08)
    return Vector((xe + 0.032, y, ze - 0.024))


def fianco_cab(y, k):
    """Punto della fiancata dell'abitacolo: k = 0 bordo alto (montante A, gronda), 1 base sulla scocca."""
    if y < CIMA.y:
        a = PIEDE.lerp(CIMA, (y - PIEDE.y) / (CIMA.y - PIEDE.y))
    else:
        a = tetto(y, 1.0)
    b = Vector((_cab(y), y, _base(y) - 0.012))
    p = a.lerp(b, k)
    p.x += 0.010 * math.sin(math.pi * k) * min(1.0, (a - b).length / 0.2)
    return p


def abitacolo(bm):
    """Tutto l'abitacolo in un bmesh; ritorna (facce del vetro davanti, facce della cornice scura)."""
    vetro, cornice = [], []
    q_s = S_V
    def griglia(punti, segna=None):
        vv = [[bm.verts.new(p) for p in r] for r in punti]
        for i, (a, b) in enumerate(zip(vv, vv[1:])):
            for j in range(len(a) - 1):
                vs = []
                for v in (a[j], a[j + 1], b[j + 1], b[j]):
                    if all((v.co - w.co).length > 1e-6 for w in vs):
                        vs.append(v)
                if len(vs) < 3:
                    continue
                f = bm.faces.new(vs)
                f.normal_update()
                if segna:
                    segna(f, i, j)
    for s in (1, -1):
        sp = lambda p: (p.x * s, p.y, p.z)
        def segna(f, i, j):
            if 1 < i < len(T_V) - 2 and j < len(S_V) - 2:
                vetro.append(f)
            elif j < len(S_V) - 2:
                cornice.append(f)
        griglia([[sp(parabrezza(q, t)) for q in S_V] for t in T_V], segna)
        # orlo del tetto: dalla cima del vetro alla prima sezione dritta
        y_a = CIMA.y
        righe = []
        for t in (0.0, 0.35, 1.0):
            r = []
            for q in q_s:
                a, b = parabrezza(q, 1.0), tetto(y_a, q)
                p = a.lerp(b, t)
                p.z = a.z + (b.z - a.z) * (1 - (1 - t) ** 2)
                r.append(sp(p))
            righe.append(r)
        griglia(righe)
        ys = [y_a, 0.05, 0.28, Y_T - 0.03, Y_T, 0.62, 0.78, 0.94, Y_FINE]
        righe = [[sp(tetto(y, q)) for q in q_s] for y in ys]
        ax, ay = C["angolo_coda"]
        righe.append([(s * ax * min(1.0, q / 0.955), ay, 0.838) for q in q_s])
        griglia(righe)
        # fiancata: triangolo dietro il montante, poi fino all'angolo del pendio
        ys = [PIEDE.y + (CIMA.y - PIEDE.y) * t for t in T_V] + ys[1:]
        ks = (0.0, 0.33, 0.66, 1.0)
        righe = [[sp(fianco_cab(y, k)) for k in ks] for y in ys]
        righe.append([(s * ax, ay, 0.838 - 0.006 * k) for k in ks])
        griglia(righe)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bm.normal_update()
    centro = Vector((0.0, 0.2, 0.6))
    for f in bm.faces:
        if (f.calc_center_median() - centro).dot(f.normal) < 0:
            f.normal_flip()
    bm.normal_update()
    return [f for f in vetro if f.is_valid], [f for f in cornice if f.is_valid]


def pianta_cabina(dentro=0.016):
    """Contorno della base dell'abitacolo visto da sopra, rientrato di `dentro`: il buco nel corpo basso."""
    mezzo = [parabrezza(q, 0.0) for q in S_V] + [fianco_cab(y, 1.0) for y in (-0.40, -0.28, -0.12, 0.05, 0.28, 0.47)]
    mezzo = [(p.x, p.y) for p in mezzo] + [(0.585, 0.56)]
    c = Vector((0.0, -0.2))
    out = []
    for x, y in mezzo:
        d = Vector((x, y)) - c
        q = c + d * (1 - dentro / d.length)
        out.append((max(0.0, q.x), q.y))
    return out + [(-x, y) for x, y in reversed(out) if x > 1e-6]


SOLO_BLOCCO = "--blocco" in sys.argv                    # solo il volume, per il primo confronto col disegno
c_ = lambda f: f.calc_center_median()


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti, dietro o sopra) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def asola(dest, bm, poli, vista, segno=1, scostamento=0.003):
    """Macchia scura appoggiata alla lamiera (feritoie, prese d'aria piccole): solo la faccia, senza bordo."""
    r_ = kit.decalco(bm, poli, vista, segno, scostamento, anelli=1)
    if r_ is None:
        print("[strat] asola fuori dalla carrozzeria", vista, [round(float(v), 3) for v in poli[0]])
        return
    out, davanti = r_
    bmesh.ops.delete(out, geom=[f for f in out.faces if f not in davanti], context="FACES")
    kit.uv_punto(out, out.faces)
    kit.unisci(dest, out)


def buco_abitacolo(bm):
    """Toglie il pezzo di corpo basso che sta sotto l'abitacolo (se no dai vetri si vede in tinta)."""
    facce = kit.taglia_vista(bm, pianta_cabina(), "sopra", 1, lambda f: f.normal.z > 0.5 and c_(f).z > 0.70, locale=False)
    if not facce:
        raise RuntimeError("buco dell'abitacolo vuoto")
    bmesh.ops.delete(bm, geom=facce, context="FACES")


def finestre(off, cab, vetro_av, cornice):
    """Parabrezza avvolgente (facce già pronte), vetri delle porte dal disegno, vetro sotto le lamelle."""
    for f in cornice:
        f.material_index = 1
    vetro, guarn = kit.apri_finestra(cab, lambda f, v=set(vetro_av): f in v, cornice=0.012)
    off.oggetto("Windshield", vetro, off.m("vetro"))
    lun = f_tab([(y, x) for y, x in D.linea("lunotto_pianta", passo=0.1, finestra=1)])
    y0, y1 = 0.622, 1.108
    poli = [(lun(y0) - 0.02, y0), (lun(y0), y0 + 0.02), (lun(y1), y1)]
    poli = poli + [(-x, y) for x, y in reversed(poli)]
    alto = lambda f: abs(f.normal.x) > 0.5
    prove = [("Glass_Rear", poli, "sopra", 1, lambda f: c_(f).y > 0.56 and f.normal.z > 0.3)]
    for s in (1, -1):
        prove.append(("Glass_Driver" if s > 0 else "Glass_Passanger", D.vetro("porta"), "fianco", s, alto))
    kit.apri_vetri(off, cab, prove)
    kit.unisci(cab, guarn, 1)


def fessure(bm):
    """Fessure del corpo basso: porte, cofano davanti, coperchi dei fari, presa sotto il parabrezza, cofano dietro."""
    for s in (1, -1):
        fianco = lambda f: c_(f).x * s > 0.4 and f.normal.x * s > 0.35
        spalla = lambda f: c_(f).x * s > 0.4 and f.normal.z > 0.5
        kit.solco_vista(bm, F["porta"], "fianco", s, largo=0.007, scelta=fianco, locale=False)
        kit.solco_vista(bm, F["cofano_di"], "fianco", s, largo=0.007, scelta=fianco, locale=False)
        for k in ("porta_spalla_av", "porta_spalla_di", "cofano_di_spalla"):
            kit.solco_vista(bm, [(s * x, y) for y, x in F[k]], "sopra", largo=0.007, scelta=spalla)
        davanti = lambda f: f.normal.z > 0.5 and c_(f).y < -0.70 and c_(f).x * s > -0.02
        kit.solco_vista(bm, [(s * M["cofano_x"], M["cofano_y"][0]), (s * M["cofano_x"], M["cofano_y"][1] - 0.030)], "sopra",
                        largo=0.007, scelta=davanti)
        kit.solco_vista(bm, [(s * R["cofano"]["x"], R["cofano"]["y"] + 0.012), (s * R["cofano"]["x"], Y1 + 0.02)], "sopra",
                        largo=0.007, scelta=lambda f: f.normal.z > 0.5 and c_(f).y > 1.0)
    p = [(x, y) for y, x in M["presa_parabrezza"]]
    kit.solco_vista(bm, p + [(-x, y) for x, y in reversed(p[:-1])], "sopra", largo=0.007,
                    scelta=lambda f: f.normal.z > 0.5 and -1.1 < c_(f).y < -0.70)
    xc, zc = R["cofano"]["x"], R["cofano"]["z"]
    for lin in ([(xc, 0.81), (xc, zc)], [(xc, zc), (-xc, zc)], [(-xc, zc), (-xc, 0.81)]):
        kit.solco_vista(bm, lin, "dietro", largo=0.007, scelta=coda, locale=False)
    bm.normal_update()


def coda(f):
    return f.normal.y > 0.6 and c_(f).y > Y1 - 0.03


def fessure_abitacolo(cab):
    """Sull'abitacolo: bordo dietro della porta, taglio del cofano posteriore, prese d'aria triangolari."""
    for s in (1, -1):
        lato = lambda f: f.normal.x * s > 0.4
        kit.solco_vista(cab, F["porta_montante"][:2], "fianco", s, largo=0.007, scelta=lato)
        kit.solco_vista(cab, F["cofano_di_montante"], "fianco", s, largo=0.007, scelta=lato)
        kit.uv_punto(cab, kit.incavo_vista(cab, F["presa_aria"], "fianco", s, fondo=0.03, scelta=lato, bordo=0.003, locale=False))
    y = C["tetto_y"][0]
    kit.solco_vista(cab, [(-0.49, y), (0.49, y)], "sopra", largo=0.008, scelta=lambda f: f.normal.z > 0.6 and f.material_index == 0,
                    locale=False)
    cab.normal_update()


def stacca(bm, facce, dest):
    """Sposta `facce` da `bm` a `dest`. Ritorna gli orli rimasti aperti in `bm` lungo il taglio."""
    facce = set(facce)
    orlo = [e for e in {e for f in facce for e in f.edges} if any(f not in facce for f in e.link_faces)]
    mappa = {}
    for f in facce:
        for v in f.verts:
            if v not in mappa:
                mappa[v] = dest.verts.new(v.co)
        dest.faces.new([mappa[v] for v in f.verts]).material_index = f.material_index
    bmesh.ops.delete(bm, geom=list(facce), context="FACES")
    return [e for e in orlo if e.is_valid]


def risvolto(bm, orlo, dx, materiale=1):
    """Tira verso l'interno (di `dx`) un orlo aperto: lo spessore della lamiera, scuro."""
    g = bmesh.ops.extrude_edge_only(bm, edges=orlo)["geom"]
    for v in g:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x += dx
    for f in g:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = materiale


def porte(bm, cab):
    """Gli sportelli veri, tagliati sulle linee del disegno: fianco, spalla fino alla base del vetro e telaio del
    finestrino. Ritorna {lato: bmesh della pelle}. Sul corpo e sullo sportello resta il risvolto scuro."""
    out = {}
    for s in (1, -1):
        d = bmesh.new()
        lato = lambda f: c_(f).x * s > 0.35
        giu = [tuple(p) for p in F["porta"]]
        giu = giu + [(giu[-1][0], 0.95), (giu[0][0], 0.95)]
        orlo = stacca(bm, kit.taglia_vista(bm, giu, "fianco", s, lambda f: lato(f) and f.normal.z <= 0.5, soglia=0.05), d)
        av = [(x, y) for y, x in F["porta_spalla_av"]]           # da dentro verso fuori
        y_di = F["porta_spalla_di"][0][0]
        sopra = [(0.95, giu[0][0]), (0.73, giu[0][0])] + av[::-1] + [(0.50, -0.39), (0.42, -0.39), (0.42, y_di), (0.95, y_di)]
        orlo += stacca(bm, kit.taglia_vista(bm, [(s * x, y) for x, y in sopra], "sopra", 1,
                                            lambda f: lato(f) and f.normal.z > 0.5 and -0.8 < c_(f).y < 0.6), d)
        telaio = [(y_di, 0.74)] + [tuple(p) for p in F["porta_montante"]] + [
            (0.372, 1.0055), (0.3592, 1.0063), (-0.1248, 1.0335), (-0.137, 1.030), (-0.4475, 0.797), (-0.452, 0.74)]
        orlo_c = stacca(cab, kit.taglia_vista(cab, telaio, "fianco", s, lato, soglia=-2.0), d)
        risvolto(bm, [e for e in orlo if e.is_valid and len(e.link_faces) == 1], -0.045 * s)
        risvolto(cab, [e for e in orlo_c if e.is_valid and len(e.link_faces) == 1], -0.035 * s)
        bmesh.ops.remove_doubles(d, verts=d.verts[:], dist=0.0012)
        d.normal_update()
        out[s] = d
    bm.normal_update()
    cab.normal_update()
    return out


def sportello(off, d, s):
    """Dalla pelle allo sportello intero: maniglia, spessore, pannello interno con bracciolo e tasca, specchietto."""
    m = F["maniglia"]
    fuori = bmesh.new()
    asola(fuori, d, kit.riquadro(m["y"][0], m["z"][0], m["y"][1], m["z"][1], 0.010, 2), "fianco", s)
    leva = kit.decalco(d, kit.riquadro(m["y"][0] + 0.010, m["z"][0] + 0.010, m["y"][0] + 0.090, m["z"][1] - 0.010), "fianco", s,
                       scostamento=0.012, anelli=1)
    kit.alleggerisci(d, 1.0)
    pelle = list(d.faces)
    kit.uv_scatola(d, [f for f in pelle if f.material_index == 0])
    kit.uv_punto(d, [f for f in pelle if f.material_index == 1])
    interno = bmesh.new()                                          # il pannello: la pelle girata, 4,5 cm più dentro
    mappa = {}
    for f in pelle:
        if f.material_index == 1 and f.calc_area() < 0.002:
            continue
        for v in f.verts:
            if v not in mappa:
                mappa[v] = interno.verts.new((v.co.x - 0.045 * s, v.co.y, v.co.z))
        interno.faces.new([mappa[v] for v in reversed(f.verts)])
    interno.normal_update()
    kit.alleggerisci(interno, 4.0)
    xi = lambda y, z: x_pelle(albero, s, y, z) - 0.045 * s         # il pannello a quella quota
    albero = BVHTree.FromBMesh(d)
    risvolto(d, [e for e in d.edges if len(e.link_faces) == 1], -0.046 * s)
    d.normal_update()
    kit.uv_punto(d, [f for f in d.faces if f.material_index == 1])
    a = xi(0.0, 0.62)
    kit.scatola(interno, *sorted((a + 0.01 * s, a - 0.055 * s)), -0.30, 0.10, 0.595, 0.640, smusso=0.012)      # bracciolo
    a = xi(-0.15, 0.42)
    kit.scatola(interno, *sorted((a + 0.01 * s, a - 0.060 * s)), -0.52, 0.06, 0.345, 0.470, smusso=0.015)      # tasca
    kit.uv_interni(interno, interno.faces)
    kit.unisci(d, interno, 2)
    kit.unisci(d, fuori, 1)
    if leva:
        kit.uv_scatola(leva[0], leva[0].faces)
        kit.unisci(d, leva[0], 3)
    nome = "Door_L" if s > 0 else "Door_R"
    o = off.oggetto(nome, d, off.m("corpo"), off.m("fessura"), off.m("interni"), off.m("cromo"))
    kit.liscia(o, 20)
    for p in o.data.polygons:                                      # la spalla è quasi piana e tagliata a pezzi: con
        if p.material_index == 0 and p.normal.z > 0.85:            # l'ombra morbida i vertici a T facevano ammaccature
            p.use_smooth = False
    if s < 0:
        return
    sp = AC["specchietto"]                                         # solo a sinistra, sull'angolo del finestrino
    (x0, x1), (y0, y1), (z0, z1) = sp["x"], sp["y"], sp["z"]
    b = bmesh.new()
    kit.scatola(b, x0, x1, y0, y1, z0, z1, smusso=0.016)
    kit.tubo(b, sp["piede"], ((x0 + x1) / 2 - 0.02, (y0 + y1) / 2, z0 + 0.012), 0.012, seg=6)
    kit.uv_punto(b, b.faces)
    lente = bmesh.new()
    kit.uv_scatola(lente, kit.scatola(lente, x0 + 0.014, x1 - 0.014, y1 - 0.002, y1 + 0.003, z0 + 0.014, z1 - 0.014))
    kit.unisci(b, lente, 1)
    kit.liscia(off.oggetto("Door_L_Mirror", b, off.m("fessura"), off.m("cromo")), 40)


def x_pelle(albero, s, y, z):
    h = albero.ray_cast(Vector((s * 2, y, z)), Vector((-s, 0, 0)))[0]
    return h.x if h else s * 0.74


FARO_ALZATO = 38                                       # gradi: come LampAngle in CarParts.cs


def fari_a_scomparsa(off, bm):
    """Due fari veri che si alzano: il coperchio è la lamiera del cofano, tagliata sul giro del disegno; sotto c'è la
    cassetta nera col faro tondo, inclinata in modo che guardi dritto avanti quando il coperchio è su di FARO_ALZATO
    gradi. Il perno (bordo dietro del coperchio) lo mette il convertitore."""
    sn, cs = math.sin(math.radians(FARO_ALZATO)), math.cos(math.radians(FARO_ALZATO))
    pianta = [(x, y) for y, x in M["coperchi_fari"]["pianta"]]
    xs, ys = [p[0] for p in pianta], [p[1] for p in pianta]
    cx, cy, lx, ly = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    for s, nome in ((1, "Popup_L"), (-1, "Popup_R")):
        facce = kit.taglia_vista(bm, [(s * x, y) for x, y in pianta], "sopra", 1,
                                 lambda f: f.normal.z > 0.5 and c_(f).y < -1.5 and c_(f).x * s > 0.3)
        cop = bmesh.new()
        mappa = {}
        for f in facce:
            for v in f.verts:
                if v not in mappa:
                    mappa[v] = cop.verts.new(v.co)
            cop.faces.new([mappa[v] for v in f.verts])
        cop.normal_update()
        # il vano nel cofano: bordo che scende di 4 cm e fondo, tutto nero
        bmesh.ops.delete(bm, geom=facce, context="FACES")
        orlo = [e for e in bm.edges if len(e.link_faces) == 1 and all(
            min(ys) - 0.02 < v.co.y < max(ys) + 0.02 and min(xs) - 0.01 < v.co.x * s < max(xs) + 0.01 and v.co.z > 0.38
            for v in e.verts)]
        giu = bmesh.ops.extrude_edge_only(bm, edges=orlo)["geom"]
        for v in giu:
            if isinstance(v, bmesh.types.BMVert):
                v.co.z -= 0.04
        fondo = bmesh.ops.contextual_create(bm, geom=[e for e in giu if isinstance(e, bmesh.types.BMEdge)])["faces"]
        for f in [f for f in giu if isinstance(f, bmesh.types.BMFace)] + fondo:
            f.material_index = 1
        bm.normal_update()
        for f in fondo:
            if f.normal.z < 0:
                f.normal_flip()
        # il coperchio, 6 mm più piccolo del vano: la fessura attorno viene da sola
        k = lambda x, y: (s * (cx + (x - cx) * (1 - 0.012 / lx)), cy + (y - cy) * (1 - 0.012 / ly))
        dentro = set(kit.taglia_vista(cop, [k(x, y) for x, y in pianta], "sopra", 1))
        bmesh.ops.delete(cop, geom=[f for f in cop.faces if f not in dentro], context="FACES")
        kit.alleggerisci(cop, 1.5)
        z_av = min(v.co.z for v in cop.verts if v.co.y < min(ys) + 0.03)
        z_di = max(v.co.z for v in cop.verts if v.co.y > max(ys) - 0.02)
        lati = bmesh.ops.extrude_edge_only(cop, edges=[e for e in cop.edges if len(e.link_faces) == 1])["geom"]
        for v in lati:
            if isinstance(v, bmesh.types.BMVert):
                v.co.z -= 0.010
        kit.uv_scatola(cop, cop.faces)
        # la cassetta: faccia davanti alta 15 cm, che a coperchio alzato è verticale
        p0 = (min(ys) + 0.026, z_av - 0.004)
        p1 = (p0[0] + 0.150 * sn, p0[1] - 0.150 * cs)
        cas = bmesh.new()
        kit.prisma(cas, [p0, p1, (max(ys) - 0.012, z_di - 0.055), (max(ys) - 0.012, z_di - 0.012)], 0,
                   *sorted((s * (min(xs) + 0.014), s * (max(xs) - 0.014))))
        sotto = BVHTree.FromBMesh(cop)                             # il cofano scende verso il parafango: la cassetta
        for v in cas.verts:                                        # resta sempre 8 mm sotto la lamiera
            h = sotto.ray_cast(Vector((v.co.x, v.co.y, 3.0)), Vector((0, 0, -1)))[0]
            if h is not None:
                v.co.z = min(v.co.z, h.z - 0.008)
        kit.uv_punto(cas, cas.faces)
        kit.unisci(cop, cas, 1)
        lampada = bmesh.new()
        n = Vector((0, -cs, -sn))
        c = Vector((s * cx, p0[0] + 0.076 * sn, p0[1] - 0.076 * cs))
        kit.luce_tonda(lampada, c + n * 0.004, n, 0.068, kit.rett_luce("faro_tondo"), seg=18, spessore=0.004, bombatura=0.014, anelli=2)
        cromo = bmesh.new()
        kit.disco(cromo, c + n * 0.002, n, 0.075, seg=18, spessore=0.008)
        kit.uv_scatola(cromo, cromo.faces)
        kit.unisci(cop, cromo, 2)
        kit.unisci(cop, lampada, 3)
        kit.liscia(off.oggetto(nome, cop, off.m("corpo"), off.m("fessura"), off.m("cromo"), off.m("luci")), 30)


def muso(bm, luci, scuri):
    """Labbro che rientra: griglia, coppie di fari supplementari, targa; sul cofano gli sfoghi a feritoie."""
    sotto = lambda f: f.normal.y < -0.35 and c_(f).y < -1.60 and c_(f).z < 0.44
    g = M["griglia"]
    kit.uv_punto(bm, kit.incavo_vista(bm, kit.riquadro(-g["x"], g["z"][0], g["x"], g["z"][1], 0.022), "fronte", fondo=0.035,
                                      scelta=sotto, bordo=0.004, locale=False))
    bm.normal_update()
    fa = M["fari_supplementari"]
    k = fa["cornice"]
    x1 = k["x"][1]
    cornice = [(k["x"][0], k["z"][0]), (x1 - 0.045, k["z"][0]), (x1 - 0.022, k["z"][0] + 0.025), (x1, k["z"][1]), (k["x"][0], k["z"][1])]
    for p in coppia(cornice):
        r_ = kit.decalco(bm, p, "fronte", scostamento=0.004, anelli=2)
        if r_:
            kit.unisci(scuri, r_[0])
        else:
            print("[strat] cornice dei fari fuori dalla carrozzeria")
    for nome, rett in (("fuori", "freccia_arancio"), ("dentro", "fendinebbia")):
        q = fa[nome]
        a, b = q["x"]
        poli = [(a, q["z"][0]), (b - (0.018 if nome == "fuori" else 0.0), q["z"][0]), (b, q["z"][1]), (a, q["z"][1])]
        for p in coppia(poli):
            if not kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce(rett), scostamento=0.012, anelli=2):
                print("[strat] faro fuori dalla carrozzeria")
    sf = M["sfoghi"]
    ys = np.linspace(sf["y"][0], sf["y"][1], sf["n"])
    for y in ys:
        for a, b in sf["celle_x"]:
            for x0, x1 in ((a, b), (-b, -a)):
                asola(scuri, bm, kit.riquadro(x0, y - 0.009, x1, y + 0.009), "sopra")
    fr = F["freccia_lato"]
    for s in (1, -1):
        kit.luce(luci["Headlights"], bm, kit.riquadro(fr["y"][0], fr["z"][0], fr["y"][1], fr["z"][1], 0.008, 2), "fianco",
                 kit.rett_luce("freccia_arancio"), s, scostamento=0.010)


def posteriore(bm, luci, scuri):
    """Coda dritta: fanali tondi nel loro anello, griglie, incavo della targa; sotto, la gonna aperta in mezzo."""
    v = R["vano_targa"]
    poli = [tuple(p) for p in v] + [(-x, z) for x, z in reversed(v)]
    kit.incavo_vista(bm, poli, "dietro", fondo=0.030, materiale=None, scelta=coda, bordo=0.012, locale=False)
    a = R["apertura_sotto"]
    poli = [(a[0][0], 0.20)] + [tuple(p) for p in a] + [(-x, z) for x, z in reversed(a)] + [(-a[0][0], 0.20)]
    kit.uv_punto(bm, kit.incavo_vista(bm, poli, "dietro", fondo=0.05, scelta=lambda f: f.normal.y > 0.25 and 1.40 < c_(f).y < Y1 - 0.01,
                                      bordo=0.004, locale=False))
    for s in (1, -1):
        kit.solco_vista(bm, [(s * 0.340, 0.462), (s * 0.415, 0.375), (s * 0.480, 0.292)], "dietro", largo=0.007, locale=False,
                        scelta=lambda f: f.normal.y > 0.25 and 1.40 < c_(f).y < Y1 - 0.01 and f.material_index == 0)
    bm.normal_update()
    f = R["fanale"]
    g = R["griglie"]
    for s in (1, -1):
        n0 = len(scuri.verts)
        kit.disco(scuri, (s * f["x"], Y1 + 0.010, f["z"]), (0, 1, 0), f["anello"], seg=24, spessore=0.022)
        kit.luce_tonda(luci["Taillights"], (s * f["x"], Y1 + 0.012, f["z"]), (0, 1, 0), f["r"], kit.rett_luce("fanale_rosso_tondo"),
                       seg=20, spessore=0.004, bombatura=0.018, anelli=2)
        xs = sorted((s * g["x"][0], s * g["x"][1]))
        asola(scuri, bm, kit.riquadro(xs[0], g["z"][0], xs[1], g["z"][1], 0.010, 2), "dietro", scostamento=0.004)
    t = R["targa"]
    r_ = kit.decalco(bm, kit.riquadro(-t["x"], t["z"][0], t["x"], t["z"][1]), "dietro", scostamento=0.006, anelli=1)
    if r_:
        kit.unisci(luci["Numberplate_Rear"], r_[0])
    t = M["targa"]
    z0, z1 = t["z"]
    y_l = lambda z: float(np.interp(z, [0.265, 0.345, 0.43], [-1.834, -1.920, Y0]))   # labbro del muso in mezzeria
    b = bmesh.new()
    kit.prisma(b, [(y_l(z0) - 0.002, z0), (y_l(z1) - 0.002, z1), (y_l(z1) + 0.008, z1), (y_l(z0) + 0.008, z0)], 0, -t["x"], t["x"])
    kit.unisci(luci["Numberplate_Front"], b)


def scocca(off, luci, scuri):
    bm, _ = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    kit.tappi_in_triangoli(bm)
    for v in bm.verts:
        v.co.y += freccia(v.co.x) * peso_muso(v.co.y)
    bm.normal_update()
    albero = BVHTree.FromBMesh(bm)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.73)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    par = bmesh.new()
    parafango_av(par)
    parafango_di(par, albero)
    cab = bmesh.new()
    vetro_av, cornice = abitacolo(cab)
    if not SOLO_BLOCCO:
        buco_abitacolo(bm)
        fari_a_scomparsa(off, bm)
        fessure(bm)
        muso(bm, luci, scuri)
        posteriore(bm, luci, scuri)
        finestre(off, cab, vetro_av, cornice)
        fessure_abitacolo(cab)
        for s, d in porte(bm, cab).items():
            sportello(off, d, s)
        kit.scurisci_fondo(bm, lambda v: _fx(v.co.y) - abs(v.co.x), -1.60, 1.45, z_max=0.30, soglia=0.22)
        kit.alleggerisci(bm, 1.5)
        kit.alleggerisci(cab, 1.0)
    kit.unisci(bm, par)
    kit.unisci(bm, cab)
    bm.normal_update()
    if not SOLO_BLOCCO:
        dentro = lambda f: any(-0.90 < v.co.y < 0.60 for v in f.verts) and c_(f).y > -1.2
        kit.guscio_interno(off, bm, ARCHI, z_min=0.20, serve=dentro)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm


# ---- pezzi a parte -------------------------------------------------------------------------------------------
def quota(albero, x, y):
    h, n, _, _ = albero.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
    return h, n


def lamelle(off):
    """Le quattro lamelle nere sopra il vetro dietro, a gradini come nel disegno."""
    bm = bmesh.new()
    lun = f_tab([(y, x) for y, x in D.linea("lunotto_pianta", passo=0.1, finestra=1)])
    for a, b, c in C["lamelle"]:
        w = lun((a[0] + c[0]) / 2) - 0.004
        kit.prisma(bm, [(a[0], a[1] - 0.002), (b[0], b[1]), (b[0] - 0.004, b[1] - 0.014), (a[0] + 0.03, a[1] - 0.020)], 0, -w, w)
    kit.uv_punto(bm, bm.faces)
    off.oggetto("Trim_Louvres", bm, off.m("fessura"))


def accessori(off, bm, scuri):
    """Tergicristallo singolo, tiranti di gomma dei cofani, levette, tappi cromati."""
    albero = BVHTree.FromBMesh(bm)
    out = bmesh.new()
    le = F["levetta"]
    for s in (1, -1):
        ly, lz = [p[0] for p in le], [p[1] for p in le]           # levetta del cofano dietro: gambo e base
        asola(scuri, bm, kit.riquadro(min(ly), min(lz) + 0.045, min(ly) + 0.020, max(lz)), "fianco", s, 0.005)
        asola(scuri, bm, kit.riquadro(min(ly) + 0.006, min(lz), max(ly), min(lz) + 0.045), "fianco", s, 0.005)
        for lin in ([(-0.727, 0.488), (-0.722, 0.506)], [(-0.722, 0.514), (-0.716, 0.545)], [(0.690, 0.545), (0.722, 0.480)]):
            kit.unisci(scuri, kit.fascia(bm, lin, 0.016, "fianco", s, scostamento=0.010))
        t = AC["tappi"]
        h, n = quota(albero, s * t["x"], t["y"])
        kit.disco(out, h + n * 0.008, n, t["r"], seg=14, spessore=0.014)
    kit.uv_scatola(out, out.faces)
    nero = bmesh.new()
    (xa, ya), (xb, yb) = C["tergicristallo"]
    pts = []
    for t in np.linspace(0, 1, 6):
        s_ = (xa + (xb - xa) * t) / PIEDE.x
        y = ya + (yb - ya) * t
        ts = np.linspace(0.0001, 1, 200)
        k = int(np.argmin([abs(parabrezza(s_, q).y - y) for q in ts]))
        p = parabrezza(s_, max(0.02, float(ts[k])))
        pts.append(p + Vector((0, -0.006, 0.014)))
    for a, b in zip(pts, pts[1:]):
        kit.tubo(nero, a, b, 0.0075, seg=5)
    kit.unisci(scuri, nero)
    kit.unisci(out, scuri, 1)
    kit.uv_punto(out, [f for f in out.faces if f.material_index == 1])
    o = off.oggetto("Body_Mirrors", out, off.m("cromo"), off.m("fessura"))
    kit.liscia(o, 40)


def spoiler(off, bm_scocca):
    """Barra dietro il tetto e spoiler in coda, neri, come sulla versione da strada: pezzo a sé (Mod_Spoiler in gioco)."""
    bm = bmesh.new()
    b = AC["barra_tetto"]
    (x_b, z_b), (x_a, z_a) = b["giro"]
    y0, y1 = b["y"]
    mezzo = [(x_b, z_b, 0.045), (x_a + 0.012, z_a - 0.012, 0.004), (x_a - 0.018, z_a + 0.008, 0.0), (0.25, b["cima_z"] - 0.005, 0.0), (0.0, b["cima_z"], 0.0)]
    giro = mezzo + [(-x, z, d) for x, z, d in reversed(mezzo[:-1])]
    sez = []
    for i, (x, z, d) in enumerate(giro):
        p, q = giro[max(i - 1, 0)], giro[min(i + 1, len(giro) - 1)]
        t = np.array((q[0] - p[0], q[1] - p[1]))
        no = np.array((t[1], -t[0])) / np.linalg.norm(t)          # verso l'interno
        if no @ np.array((-x, 0.6 - z)) < 0:
            no = -no
        a, c = np.array((x, z)), np.array((x, z)) + no * 0.020
        m_ = (a + c) / 2
        prof = [(m_, y0 + d), (a, y0 + d + 0.03), (a, y1 + d - 0.012), (m_, y1 + d), (c, y1 + d - 0.02), (c, y0 + d + 0.03)]
        sez.append([bm.verts.new((float(u[0]), y, float(u[1]))) for u, y in prof])
    for a, c in zip(sez, sez[1:]):
        for k in range(6):
            bm.faces.new((a[k], a[(k + 1) % 6], c[(k + 1) % 6], c[k]))
    bm.faces.new(sez[0])
    bm.faces.new(sez[-1])
    for s in (1, -1):                                             # i due sostegni sul bordo del tetto
        kit.scatola(bm, *sorted((s * 0.435, s * 0.455)), y0 + 0.02, y1 - 0.03, 1.015, 1.075)
    # coda: lama fra il bordo del cofano e il labbro, che gira attorno ai fanali
    q = AC["spoiler"]
    f = R["fanale"]
    r = f["anello"] + 0.004
    xs = [0.0, 0.25, 0.44, 0.488] + [f["x"] + r * math.cos(t) for t in np.radians([165, 140, 115, 90, 65, 40, 15])] + [0.775, 0.800]
    def z_basso(x):
        d = r * r - (x - f["x"]) ** 2
        return max(q["z_basso"], f["z"] + math.sqrt(d)) if d > 0 else (q["z_basso"] if x < f["x"] else 0.62)
    def sezione(x):
        z0 = z_basso(x)
        cima = q["z_alto"] - 0.030 * max(0.0, (x - 0.60) / 0.20) ** 2
        z_c = float(np.interp(x, [0.0, 0.70, 0.735, 0.80], [0.800, 0.788, 0.775, 0.650]))
        return [(1.700, z_c + 0.004 if x < 0.74 else z_c), (1.780, max(z_c, 0.70) + 0.036), (1.834, cima), (1.838, cima - 0.006), (1.795, max(z0 + 0.02, z_c - 0.06)),
                (1.762, z0), (Y1 - 0.004, z0)]
    lin = [-x for x in reversed(xs[1:])] + xs
    vv = [[bm.verts.new((x, y, z)) for y, z in sezione(abs(x))] for x in lin]
    for a, c in zip(vv, vv[1:]):
        n = len(a)
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]))
    bm.faces.new(vv[0])
    bm.faces.new(vv[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    pinna = [tuple(p) for p in (q["fianco"][0], (1.10 * 0 + 1.60, 0.690), (1.700, 0.755), (1.728, 0.760), (1.728, q["fianco"][-1][1]))]
    for s in (1, -1):                                             # le pinne sui fianchi
        r_ = kit.decalco(bm_scocca, pinna, "fianco", s, scostamento=0.014, anelli=1)
        if r_:
            kit.unisci(bm, r_[0])
        else:
            print("[strat] pinna dello spoiler fuori dalla carrozzeria")
    kit.uv_punto(bm, bm.faces)
    o = off.oggetto("Spoiler", bm, off.m("fessura"))
    kit.liscia(o, 40)


def interni(off):
    """Due sedili a guscio bassi, cruscotto, volante a sinistra, tunnel, paratia davanti al motore, pavimento."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.50))
        kit.prisma(bm, [(-0.38, 0.20), (0.02, 0.20), (0.06, 0.33), (-0.34, 0.37)], 0, *xs)
        kit.prisma(bm, [(-0.02, 0.31), (0.10, 0.27), (0.40, 0.80), (0.28, 0.83)], 0, *xs)
        xt = sorted((s * 0.19, s * 0.41))
        kit.prisma(bm, [(0.28, 0.80), (0.38, 0.79), (0.42, 0.945), (0.35, 0.955)], 0, *xt)           # poggiatesta
        kit.prisma(bm, [(-0.36, 0.30), (0.04, 0.32), (0.30, 0.74), (0.24, 0.76), (-0.02, 0.44), (-0.34, 0.42)], 0,
                   *sorted((s * 0.465, s * 0.515)))                                                  # fianchetto
    kit.prisma(bm, [(-0.90, 0.55), (-0.60, 0.55), (-0.50, 0.62), (-0.50, 0.735), (-0.60, 0.755), (-0.86, 0.735)], 0, -0.50, 0.50)
    kit.prisma(bm, [(-0.62, 0.735), (-0.48, 0.735), (-0.47, 0.775), (-0.58, 0.785)], 0, 0.10, 0.46)  # palpebra strumenti
    kit.scatola(bm, -0.075, 0.075, -0.60, 0.46, 0.19, 0.33, smusso=0.02)                             # tunnel
    kit.scatola(bm, -0.66, 0.66, -0.68, 0.60, 0.182, 0.195)                                          # pavimento
    kit.scatola(bm, -0.60, 0.60, 0.46, 0.49, 0.18, 0.86)                                             # paratia
    for s in (1, -1):                                                                                # vano porta
        kit.prisma(bm, [(s * 0.58, 0.190), (s * 0.650, 0.190), (s * 0.715, 0.303), (s * 0.58, 0.303)], 1, -0.69, 0.44)  # longherone
        kit.prisma(bm, [(s * 0.56, 0.19), (s * 0.640, 0.19), (s * 0.710, 0.31), (s * 0.725, 0.735), (s * 0.56, 0.735)],
                   1, 0.43, 0.47)                                                                    # dietro il sedile
        kit.prisma(bm, [(s * 0.40, 0.20), (s * 0.630, 0.20), (s * 0.695, 0.31), (s * 0.700, 0.690), (s * 0.40, 0.690)],
                   1, -0.700, -0.675)                                                                # davanti ai piedi
    kit.prisma(bm, [(0.46, 0.80), (1.06, 0.80), (1.06, 0.825), (0.46, 0.93)], 0, -0.44, 0.44)        # coperchio del motore
    kit.tubo(bm, (0.0, -0.12, 0.32), (0.0, -0.08, 0.47), 0.010, seg=6)
    kit.scatola(bm, -0.018, 0.018, -0.10, -0.06, 0.46, 0.495, smusso=0.008)
    c = Vector((0.27, -0.37, 0.675))
    n = Vector((0.0, 0.93, 0.36)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.165 for t in np.linspace(0, 2 * math.pi, 15)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.012, seg=5)
    for t in (math.radians(20), math.radians(160), math.radians(270)):
        kit.tubo(bm, c - n * 0.02, c + (u * math.cos(t) + w * math.sin(t)) * 0.165, 0.008, seg=4)
    kit.tubo(bm, c, c - n * 0.25, 0.022, seg=6)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def scarico(off):
    """Silenziatore di traverso sotto la coda e due coppie di terminali (dalla tavola della versione da strada)."""
    bm = bmesh.new()
    kit.tubo(bm, (-0.29, 1.475, 0.245), (0.29, 1.475, 0.245), 0.068, seg=12)
    corpo = set(bm.faces)
    for s in (1, -1):
        kit.tubo(bm, (s * 0.28, 1.475, 0.245), (s * 0.37, 1.53, 0.245), 0.026, seg=8)
        for dz in (0.030, -0.030):
            kit.tubo(bm, (s * 0.355, 1.51, 0.245 + dz * 0.6), (s * 0.375, 1.70, 0.250 + dz), 0.024, seg=10, r2=0.027)
    for f in bm.faces:
        if f in corpo or (f.normal.y > 0.95 and c_(f).y > 1.68):
            f.material_index = 1
    kit.uv_scatola(bm, bm.faces)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Bottom_Exhaust", bm, off.m("cromo"), off.m("fessura"))
    kit.liscia(o, 45)


def mozzo_grigio(o, y, z, r):
    """Il cerchio della raccolta ha il coprimozzo rosso: prende il grigio delle razze (stessa texture)."""
    uv = o.data.uv_layers.active.data
    dist = lambda p: math.hypot(p.center.y - y, p.center.z - z) / r
    razza = max((p for p in o.data.polygons if 0.30 < dist(p) < 0.50 and abs(p.normal.x) > 0.9), key=lambda p: p.area)
    u = [uv[l].uv[:] for l in razza.loop_indices]
    u = (sum(a[0] for a in u) / len(u), sum(a[1] for a in u) / len(u))
    for p in o.data.polygons:
        if max(math.hypot(o.data.vertices[v].co.y - y, o.data.vertices[v].co.z - z) for v in p.vertices) < 0.105 * r:
            for l in p.loop_indices:
                uv[l].uv = u


def ruote(off):
    ca, cp = RU["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2),
                       ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        o = off.ruota(nome, (x, RU[k]["y"], RU[k]["z"]), RU[k]["r"], RU["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)
        mozzo_grigio(o, RU[k]["y"], RU[k]["z"], RU[k]["r"])


CERCHIO = "Wheel_Mag5"


def main():
    off = kit.Officina("lancetta_stratosfera")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    scuri = bmesh.new()
    bm = scocca(off, luci, scuri)
    if not SOLO_BLOCCO:
        spoiler(off, bm)
        accessori(off, bm, scuri)
        lamelle(off)
        interni(off)
        scarico(off)
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 20)
    for p in o.data.polygons:                # il bordo tondo del muso, tagliato attorno ai fari: come la spalla degli sportelli
        if p.material_index == 0 and p.normal.z > 0.6 and -1.92 < p.center.y < -1.80 and 0.50 < p.center.z < 0.54:
            p.use_smooth = False
    ruote(off)
    if not SOLO_BLOCCO:
        ca, cp = RU["carreggiata"]
        kit.sottoscocca(off, -1.45, 1.42, lambda y: 0.50 if abs(y) > 0.70 else 0.655, lambda y: _sotto(y) - 0.004,
                        [(RU["ant"]["y"], RU["ant"]["z"], ca), (RU["post"]["y"], RU["post"]["z"], cp)],
                        motore="dietro", trazione="dietro", scarico=1, luce=0.158)
        for k, m in (("Headlights", "luci"), ("Taillights", "luci"), ("Numberplate_Rear", "targa"), ("Numberplate_Front", "targa")):
            off.oggetto(k, luci[k], off.m(m))
    off.consegna()                           # con `-- <cartella>`: .blend, triangoli e zip di prova lì dentro


if __name__ == "__main__":
    main()
