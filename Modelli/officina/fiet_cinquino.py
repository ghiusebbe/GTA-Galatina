"""Ricetta: Fiet Cinquino, la piccola due volumi degli anni '60 col mezzo tetto di tela (veicolo 401 del gioco), fatta
da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 24926 "Fiat 500 Nuova 1957", CC BY 4.0, 2054x1559 px al tratto, quattro viste,
  circa 460 px/m. A dispetto del titolo è la serie F (1965-72): porte incernierate davanti, fanali lunghi, mezzo tetto
  di tela. È stirato in altezza del 4-5%: confrontato linea per linea coi blueprint 4499, 4490 e 4494 dello stesso sito
  (stessa auto, più piccoli) e corretto nella tavola con due scale. Letto con Tools/tavola_disegno.py (calibrazione in
  fiet_cinquino_tavola.json): misure in fiet_cinquino_disegno.json.
- scheda tecnica (en.wikipedia.org/wiki/Fiat_500, conceptcarz.com, all-andorra.com, aperte e lette): lunghezza 2,970,
  larghezza 1,320, altezza 1,320-1,335, passo 1,840, motore e trazione dietro; gomme 125-12 (zeperfs.com, dal riassunto
  della ricerca: la pagina non si apre).
  Dal disegno: lunghezza 2,977 coi paraurti, larghezza 1,326, altezza 1,335, passo 1,840, gomme 0,506.
- stimati: carreggiate (1,086 / 1,082, dal disegno: nessuna fonte aperta le dà), altezza da terra, interni.
Muso verso -Y, sinistra = +X, terra a z = 0.

Carrozzeria con kit.scafo_a_maglia: due pieghe girano attorno a tutta l'auto, muso e coda compresi (la cintura a 0,70,
che davanti è il bordo del cofano, e la piega alta a 0,83 sotto i vetri), quindi la lamiera è fatta di anelli e non di
sezioni. Le colonne seguono le linee che salgono: angolo del muso, piega del cofano e montante A sono una colonna sola;
il bordo del cofano motore, del lunotto e del tetto un'altra. Le tabelle sono in "sagoma" nel JSON.
I bordi svasati dei passaruota sono pezzi aggiunti sul taglio, come nella lamiera vera (saldati sulla fiancata).

Uso: blender -b --python Modelli/officina/fiet_cinquino.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_cinquino.py                 zip in Modelli/veicoli_esterni/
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

D = kit.Disegno(os.path.join(QUI, "fiet_cinquino_disegno.json"))
M, R, F, S, G, A = (D[k] for k in ("muso", "coda", "fianco_dettagli", "sopra_dettagli", "sagoma", "archi"))
PLASTICA, GUARNIZIONE = 2, 3
C = {k: kit.curva([tuple(p) for p in v]) for k, v in G.items() if k != "nota" and len(v[0]) == 2}


def misto(a, b, t):
    t = min(1.0, max(0.0, t))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t


def riga(tabella, z):
    """Le colonne di una tabella [(z, a, b, c...)] alla quota z."""
    t = np.array(G[tabella])
    return [kit.curva([(r[0], r[i]) for r in t])(z) for i in range(1, t.shape[1])]


# ---- lamiera sotto la cintura -------------------------------------------------------------------------------
Z_CINTURA = 0.70


def z_fondo(y):
    return C["fondo_y"](y)


def x_fianco(y, z):
    """Mezza larghezza della fiancata sotto la cintura: la piega (z 0,70) in dentro, la pancia a metà, il fondo che
    rientra. Alle estremità la lamiera fa una spalla più tonda."""
    a, b = C["cintura_x"](y) , C["massima_x"](y)
    estremo = max(misto(1, 0, (y + 1.1) / 0.5), misto(0, 1, (y - 0.7) / 0.4))
    s = C["fianco_s"](z) * (1 - estremo) + C["fianco_s_estremi"](z) * estremo
    return a + (b - a) * s - C["fianco_giu"](z)


def y_muso(x, z):
    """Faccia davanti: la mascherina in mezzo sporge, ai lati la base dei fari sta più indietro."""
    centro, faro = C["muso_y"](z), C["faro_y"](z)
    b = C["muso_bordo_x"](z)
    return misto(centro, faro, (x - (b - 0.045)) / 0.075)


def y_coda(x, z):
    return C["coda_y"](z) - C["coda_arco"](x) * (1 + 0.15 * misto(0, 1, (z - 0.5) / 0.15))


# ---- colonne ------------------------------------------------------------------------------------------------
FX = (0.0, 0.17, 0.34, 0.50, 0.62, 0.74, 0.87)                 # davanti: frazioni fino all'angolo
SEAM = -0.737                                                  # colonna del bordo dietro del cofano (sulla cintura: y -0,688)
FX_DI = (0.82, 0.60, 0.40, 0.20, 0.0)                          # dietro: frazioni dal bordo del cofano motore al centro
LATI = (-1.20, -1.11, -1.02, -0.93, -0.84, SEAM, -0.66, -0.56, -0.42, -0.24, 0.0, 0.25, 0.45, 0.60, 0.72, 0.84, 0.95, 1.05, 1.12)
FISSO = (-0.15, 0.55)                                          # fra queste due posizioni le colonne salgono dritte


def y_lato(ref, y_av, y_di):
    """La colonna `ref` in un anello che sul fianco va da y_av a y_di: le estremità si stringono, il mezzo sta fermo (e
    resta sempre in ordine: due colonne scambiate ripiegano la lamiera)."""
    a, b = FISSO
    return float(np.interp(ref, [-1.25, a, b, 1.19], [y_av, max(a, y_av + 0.10), min(b, y_di - 0.10), y_di]))


def anello_basso(f):
    """`f` = 0 al fondo, 1 alla cintura. La piega sporge come un cordoncino, con l'ombra sotto: si legge anche in piano."""
    if f < BORDO:
        return lamiera_bassa(f)

    def fuori(j):                            # (di fianco, davanti e dietro)
        if j < J_SEAM:                       # davanti è il bordo del cofano: la fessura nera scende dritta
            return 0.005 if j >= N_AV else 0.0, -0.005 if j <= N_AV else 0.0
        k = 0.007 if f >= 1 else 0.001
        return (k, 0.0) if j < J_BORDO - 1 else (0.0, k)
    return [(x + fuori(j)[0], y + fuori(j)[1], z - 0.51 * (1 - f)) for j, (x, y, z) in enumerate(lamiera_bassa(1.0))]


def lamiera_bassa(f):
    z_da = lambda zf, zc: zf + (zc - zf) * f
    zr = z_da(0.215, Z_CINTURA)
    cx, cy = riga("angolo_av", zr)
    x1 = cx - 0.035
    p = []
    b = min(0.34, max(0.22, C["muso_bordo_x"](zr)))       # le colonne seguono il bordo della mascherina
    colonne = [0.0, (b - 0.045) * 0.42, (b - 0.045) * 0.78, b - 0.045, b - 0.008, b + 0.030, (b + 0.030 + x1) / 2, x1]
    t = misto(0, 1, (f - 0.90) / 0.08)
    for x in [p_ + (k * x1 - p_) * t for p_, k in zip(colonne, FX + (1.0,))]:
        z = z_da(C["fondo_x"](x), Z_CINTURA)
        p.append((x, C["cintura_av"](x) if f > 0.999 else y_muso(x, z), z))
    p.append((cx - 0.005, cy, z_da(z_fondo(-1.29), Z_CINTURA)))
    y3 = cy + 0.035
    z = lambda y: z_da(z_fondo(y), C["cintura_yz"](y))
    zd = z_da(0.245, 0.669)
    r = riga("angolo_di", zd)
    y_fine = r[5]
    lato = [y3] + [y_lato(q, y3, y_fine) for q in LATI]
    p += [(x_fianco(y, z(y)), y, z(y)) for y in lato]
    p.append((r[4], r[5], z(r[5])))
    p.append((r[2], r[3], z(r[3])))
    p.append((r[0], r[1], z(r[1])))
    xl = C["bordo_cofano_mot_x"](zd)
    for k in (1.0,) + FX_DI:
        x = xl * k
        zc = 0.694 - 0.027 * k * k
        zz = z_da(0.245, zc)
        if f > 0.999:
            y = 1.343 - (1.343 - 1.283) * k ** 2.6
        else:
            y = misto(y_coda(x, zz), 1.343 - (1.343 - 1.283) * k ** 2.6, (f - 0.88) / 0.14)
        p.append((x, y, zz))
    return p


# ---- fra la cintura e la piega alta: cofano, fascia sotto i vetri, coda -----------------------------------
def z_cofano(x, y):
    zc, yy = C["cofano_z"](y), max(y, -1.185)
    xf, zf = C["alta_x"](yy), C["alta_yz"](yy)
    n = 2.4 + 1.6 * min(1.0, max(0.0, (y + 1.19) / 0.45))
    return zc - (zc - zf) * min(1.3, x / xf) ** n


def anello_fascia(k):
    """k = 0..5: anelli del cofano dal muso al parabrezza; l'ultimo è la piega alta."""
    yc, yp = G["righe_cofano"][k]
    ultimo = k == len(G["righe_cofano"]) - 1
    xp, zp = C["alta_x"](yp), C["alta_yz"](yp)
    q = (zp - 0.70) / (C["alta_yz"](-0.655) - 0.70) if not ultimo else 1.0
    p = []
    x1 = xp - 0.040
    for t in FX + (1.0,):
        x = t * x1
        y = yc + (yp - yc) * (x / xp) ** 3
        p.append((x, y, z_cofano(x, y)))
    p.append((xp - 0.004, yp, zp + 0.003))

    def lato(y):
        zc, zu = C["cintura_yz"](y), C["alta_yz"](y)
        qq = misto((zp - zc) / max(zu - zc, 0.01), q, (y - yp) / 0.35) if not ultimo else 1.0
        qq = min(1.0, qq)
        xc, xu = C["cintura_x"](y), C["alta_x"](y)
        return xc + (xu - xc) * qq + 0.010 * 4 * qq * (1 - qq), y, zc + (zu - zc) * qq
    y_fine = 1.115 + (0.942 - 1.115) * q
    y3 = yp + 0.040
    p += [lato(y) for y in [y3] + [y_lato(r, y3, y_fine) for r in LATI] + [y_fine]]
    # spigolo della coda: dalla cintura (0,669) alla piega alta (0,823)
    a, b = riga("angolo_di", 0.669), riga("colonne_di", 0.823)
    for i, j in ((2, 4), (0, 2)):
        zz = 0.672 + (0.822 - 0.672) * q
        p.append((a[i] + (b[j] - a[i]) * q, a[i + 1] + (b[j + 1] - a[i + 1]) * q, zz))
    zl = 0.667 + (0.823 - 0.667) * q
    xl, yl = C["bordo_cofano_mot_x"](zl), C["coda_alta_lato"](zl)
    zm = 0.694 + (0.863 - 0.694) * q
    ym = C["coda_alta"](zm)
    for t in (1.0,) + FX_DI:
        p.append((xl * t, ym + (yl - ym) * t ** 2.4, zm + (zl - zm) * t ** 2))
    return p


# ---- dalla piega alta alla gronda, e il tetto ---------------------------------------------------------------
def anello_vetri(i):
    av, di, zf = G["colonne_av"][i], G["colonne_di"][i], G["fianco_vetri"][i][0]
    zc, yc = G["vetro_av"][i]
    x1, y1, z1 = av[1:4]
    p = []
    for t in FX:
        p.append((x1 * t, yc + (y1 - yc) * t ** 2.4, zc + (z1 - zc) * t ** 2.4))
    p += [tuple(av[1:4]), tuple(av[4:7])]
    x3, y3, z3 = av[7:10]
    xl, yl, xa, ya, xb, yb, xd, yd = di[1:]
    X = G["fianco_vetri"][i][1]
    zl = di[0]
    largo = kit.curva([(y3, x3), (min(-0.05, y3 + 0.3), X - 0.003), (0.15, X), (0.40, X - 0.003), (yd, xd)])
    quota = kit.curva([(y3, z3), (y3 + 0.35, zf + 0.001), (0.3, zf), (yd, zl)])
    p += [(largo(y), y, quota(y)) for y in [y3] + [y_lato(r, y3, yd) for r in LATI] + [yd]]
    p += [(xb, yb, zl), (xa, ya, zl)]
    zm, ym = G["vetro_di"][i]
    for t in (1.0,) + FX_DI:
        p.append((xl * t, ym + (yl - ym) * t ** 2.4, zm + (zl - zm) * t ** 2))
    return p


# il tetto: (centro davanti y z), tre punti dell'angolo, mezza larghezza a metà, tre punti dietro, lato, centro dietro
TETTO = [
    dict(c=(-0.335, 1.276), av=((0.395, -0.312, 1.268), (0.425, -0.255, 1.266), (0.442, -0.165, 1.266)), x=0.450, z=1.268,
         di=((0.430, 0.470, 1.264), (0.413, 0.555, 1.262), (0.390, 0.625, 1.261)), lato=(0.362, 0.680, 1.262), f=(0.805, 1.268)),
    dict(c=(-0.290, 1.299), av=((0.320, -0.265, 1.290), (0.348, -0.205, 1.290), (0.362, -0.115, 1.291)), x=0.372, z=1.294,
         di=((0.350, 0.400, 1.289), (0.335, 0.475, 1.286), (0.314, 0.535, 1.285)), lato=(0.290, 0.585, 1.285), f=(0.715, 1.300)),
    dict(c=(-0.215, 1.312), av=((0.180, -0.195, 1.309), (0.198, -0.140, 1.313), (0.207, -0.060, 1.318)), x=0.212, z=1.322,
         di=((0.200, 0.330, 1.319), (0.190, 0.395, 1.316), (0.177, 0.450, 1.313)), lato=(0.160, 0.500, 1.311), f=(0.610, 1.318))]


def anello_tetto(t):
    (yc, zc), av, di, (xl, yl, zl), (yd, zd) = t["c"], t["av"], t["di"], t["lato"], t["f"]
    p = [(av[0][0] * k, yc + (av[0][1] - yc) * k ** 2.4, zc + (av[0][2] - zc) * k ** 2) for k in FX] + [av[0], av[1]]
    y3, y4 = av[2][1], di[0][1]
    largo = kit.curva([(y3, av[2][0]), (0.10, t["x"]), (0.25, t["x"]), (y4, di[0][0])])
    quota = kit.curva([(y3, av[2][2]), (0.10, t["z"]), (0.25, t["z"]), (y4, di[0][2])])
    p += [(largo(y), y, quota(y)) for y in [y3] + [y_lato(r, y3, y4) for r in LATI] + [y4]]
    p += [di[1], di[2]]
    p += [(xl * k, yd + (yl - yd) * k ** 2.4, zd + (zl - zd) * k ** 2) for k in (1.0,) + FX_DI]
    return p


_colmo = kit.curva([(-0.30, 1.297), (-0.215, 1.312), (-0.10, 1.320), (0.06, 1.328), (0.25, 1.331), (0.45, 1.329), (0.61, 1.318)])
BORDO = 0.984                                # l'ultimo anello prima della cintura: la striscia fra i due è alta 8 mm
ALTEZZE = (0.0, 0.05, 0.14, 0.26, 0.38, 0.50, 0.62, 0.74, 0.84, 0.92, 0.96, BORDO, 1.0)
I_CINTURA = len(ALTEZZE) - 1
I_ALTA = I_CINTURA + len(G["righe_cofano"])
N_AV, N_LATI = len(FX) + 1, len(LATI)        # colonne: davanti, angolo (2), fianco, spigolo della coda (2), dietro
J_SEAM = N_AV + 1 + 1 + LATI.index(SEAM)     # colonna del bordo dietro del cofano
J_BORDO = N_AV + 1 + 1 + N_LATI + 1 + 2      # colonna del bordo del cofano motore e del lunotto


def maglia():
    righe = [anello_basso(f) for f in ALTEZZE]
    righe += [anello_fascia(k) for k in range(len(G["righe_cofano"]))]
    dentro = []                              # sui fianchi il giro dei vetri sta 6 mm dentro la piega alta: si legge
    for j, (x, y, z) in enumerate(righe[-1]):
        dentro.append((x - 0.006, y, z + 0.004) if N_AV < j < J_BORDO - 1 else (x, y + (0.004 if y < 0 else -0.004), z + 0.004))
    righe.append(dentro)
    righe += [anello_vetri(i) for i in range(1, len(G["colonne_av"]))]
    righe += [anello_tetto(t) for t in TETTO]
    return righe


def x_a(y, z):
    """Mezza larghezza della fiancata a (y, z), sotto e sopra la cintura (per appoggiarci i pezzi)."""
    if z <= C["cintura_yz"](y):
        return x_fianco(y, z)
    zc, zu = C["cintura_yz"](y), C["alta_yz"](y)
    return C["cintura_x"](y) + (C["alta_x"](y) - C["cintura_x"](y)) * min(1.0, (z - zc) / (zu - zc))


# ---- tagli ----------------------------------------------------------------------------------------------------
X_VASCA = 0.45
ARCHI = [(A[k]["y"], A[k]["z"], A[k]["r"], X_VASCA) for k in ("ant", "post")]


def centro(f):
    return f.calc_center_median()


def lato(s, x_min=0.40):
    """Solo le facce del fianco sinistro (s = 1) o destro (s = -1)."""
    return lambda f: centro(f).x * s > x_min and f.normal.x * s > 0.3


def specchio(poli, s):
    return [(s * x, z) for x, z in poli]


def pulito(poli, minimo=0.012):
    """Il contorno di un vetro senza i punti troppo vicini (gradini di pixel): i lati cortissimi fanno punte."""
    out = [poli[0]]
    for p in poli[1:]:
        if math.dist(p, out[-1]) > minimo:
            out.append(p)
    return out if math.dist(out[0], out[-1]) > minimo else out[:-1]


def finestre(off, bm):
    """Apre i vetri disegnati, ognuno con la guarnizione di gomma attorno."""
    pb, lu = pulito(D.vetro("parabrezza")), pulito(D.vetro("lunotto"))
    prove = [("Windshield", pb, "fronte", 1, lambda f: -0.70 < centro(f).y < -0.30 and centro(f).z > 0.905 and f.normal.y < -0.2 and abs(centro(f).x) < 0.50, 0.016),
             ("Glass_Rear", lu, "dietro", 1, lambda f: 0.80 < centro(f).y < 1.18 and centro(f).z > 0.86 and f.normal.y > 0.2 and abs(centro(f).x) < 0.42, 0.018)]
    alto = lambda y0, y1: lambda f: centro(f).z > 0.84 and abs(f.normal.z) < 0.8 and y0 < centro(f).y < y1
    for s, lt in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", pulito(D.vetro("porta")), "fianco", s, alto(-0.55, 0.42), 0.014),
                  (f"Glass_Quarter_{lt}", pulito(D.vetro("quarto")), "fianco", s, alto(0.20, 1.0), 0.014)]
    for nome, poli, vista, s, scelta, largo in prove:
        for f in kit.taglia_vista(bm, kit.allarga(poli, largo), vista, s, scelta, convesso=True,
                                  soglia=0.25 if vista == "fianco" else 0.08):
            f.material_index = GUARNIZIONE
    kit.apri_vetri(off, bm, [p[:5] for p in prove], convesso=True)


def fessure(bm):
    """Porte (col giro attorno al vetro), bordo dietro del cofano, cofano motore. Il bordo davanti e di lato del cofano
    è la striscia nera sotto la cintura, fatta con la maglia."""
    solco = lambda *a, **k: kit.solco_vista(bm, *a, materiale=GUARNIZIONE, fondo=0, **k)     # senza scavo: passano sulle pieghe
    for s in (1, -1):
        solco(F["porta"], "fianco", s, largo=0.006, locale=False, scelta=lambda f, s=s: lato(s)(f) and -0.75 < centro(f).y < 0.5 and 0.2 < centro(f).z < 0.86)
        solco(F["giro_porta"], "fianco", s, largo=0.006, locale=False, scelta=lambda f, s=s: lato(s, 0.35)(f) and -0.70 < centro(f).y < 0.45 and centro(f).z > 0.80)
        solco([(-0.6595, 0.831), (-0.6615, 0.818)] + [q for q in F["cofano_lato"] if q[1] < 0.81], "fianco", s, largo=0.006, locale=False,
              scelta=lambda f, s=s: centro(f).x * s > 0.40 and -0.80 < centro(f).y < -0.55 and 0.695 < centro(f).z < 0.90 and f.normal.x * s > 0.15)
        x = [(s * C["bordo_cofano_mot_x"](z), z) for z in np.linspace(0.36, 0.815, 7)]
        solco(x, "dietro", largo=0.006, locale=False, scelta=lambda f, s=s: centro(f).y > 1.05 and f.normal.y > 0.2 and 0.25 < centro(f).z < 0.90)
    cd = [(x, y) for y, x in S["cofano_di"]]
    solco([(-x, y) for x, y in reversed(cd[1:])] + cd, "sopra", largo=0.007, locale=False,
          scelta=lambda f: f.normal.z > 0.5 and -0.80 < centro(f).y < -0.60 and 0.80 < centro(f).z < 0.93)
    arco = kit.liscia_linea([(abs(x), z) for x, z in D.punti("sfiati_basso")], passo=0.05, finestra=3, da=0.0, a=0.395)
    solco([(-x, z) for x, z in reversed(arco[1:])] + arco, "dietro", largo=0.006, locale=False,
          scelta=lambda f: centro(f).y > 1.05 and f.normal.y > 0.2 and 0.78 < centro(f).z < 0.92)
    bm.normal_update()


def svasi(bm):
    """I bordi svasati dei passaruota: dalla riga sulla fiancata (raggio `r`) escono fino al filo della gomma e girano
    dentro (`r_foro`). Chiudono il taglio, che è più largo della ruota."""
    for k in ("ant", "post"):
        a = A[k]
        giu = lambda y: C["fondo_y"](y)
        ang = [t for t in np.linspace(-0.30, math.pi + 0.30, 31)
               if a["z"] + a["r"] * math.sin(t) > giu(a["y"] - a["r"] * math.cos(t)) - 0.004]
        for s in (1, -1):
            righe = []
            for t in ang:
                cy, cz = -math.cos(t), math.sin(t)
                y, z = a["y"] + a["r"] * cy, a["z"] + a["r"] * cz
                xb = x_fianco(y, max(z, 0.20))
                xl = max(C["svaso_x"](y), xb + 0.010)
                q = [(a["r"] + 0.004, xb - 0.004), (a["r"] - 0.004, xb + 0.004), (a["r"] - 0.018, xb + (xl - xb) * 0.55),
                     (a["r_foro"] + 0.012, xl - 0.002), (a["r_foro"] + 0.002, xl), (a["r_foro"], xl - 0.008), (a["r_foro"] + 0.004, X_VASCA + 0.02)]
                righe.append([bm.verts.new((s * x, a["y"] + r * cy, a["z"] + r * cz)) for r, x in q])
            for p, q in zip(righe, righe[1:]):
                for i in range(len(p) - 1):
                    f = bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
                    f.normal_update()
                    c = f.calc_center_median()
                    fuori = Vector((s, 0, 0)) if i < 4 else Vector((0, a["y"] - c.y, a["z"] - c.z))
                    if f.normal.dot(fuori) < 0:
                        f.normal_flip()
                    f.material_index = 1 if i == len(p) - 2 else 0


def luci_e_targhe(bm, luci):
    f, l = M["fari"], M["luci_basse"]
    ambra = kit.rett_luce("freccia_tonda")
    mezzo = ((ambra[0] + ambra[2]) / 2, (ambra[1] + ambra[3]) / 2)
    for s in (1, -1):
        kit.luce_tonda(luci["Headlights"], (s * f["x"], f["y"] - 0.018, f["z"]), (0, -1, 0.02), f["r_vetro"], kit.rett_luce("faro_tondo"),
                       seg=20, bombatura=0.024, anelli=3)
        kit.luce_tonda(luci["Headlights"], (s * l["x"], l["y"] - 0.012, l["z"]), (0, -1, 0), l["r"], ambra, seg=14, bombatura=0.020, anelli=3,
                       fianchi=mezzo)
        d = F["luce_lato"]
        kit.luce_tonda(luci["Headlights"], (s * (x_fianco(d["y"], d["z"]) - 0.002), d["y"], d["z"]), (s, -0.35, 0.25), d["r"], ambra, seg=10,
                       bombatura=0.018, anelli=2, fianchi=mezzo)
        r = R["fanale"]
        poli = kit.riquadro(*sorted((s * r["x"][0], s * r["x"][1]))[:1], r["z"][0], max(s * r["x"][0], s * r["x"][1]), r["z"][1], 0.018)
        if not kit.luce(luci["Taillights"], bm, poli, "dietro", kit.rett_luce("fanale_quadro"), scostamento=0.022, anelli=2):
            print("[cinquino] fanale fuori dalla carrozzeria")
    t = R["targa"]
    r = kit.decalco(bm, kit.riquadro(t["x"][0], t["z"][0], t["x"][1], t["z"][1]), "dietro", scostamento=0.010, anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])
    t = M["targa"]
    kit.scatola(luci["Numberplate_Front"], t["x"][0], t["x"][1], t["y"] - 0.004, t["y"] + 0.006, t["z"][0], t["z"][1])


def scocca(off, luci):
    seam = lambda k, j: GUARNIZIONE if k == I_CINTURA - 1 and j < J_SEAM else 0
    bm = kit.scafo_a_maglia(maglia(), _colmo, vivi=(I_CINTURA - 1, I_CINTURA, I_ALTA, I_ALTA + 1), materiale=seam)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.60)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    piena = bm.copy()                        # la lamiera senza buchi: per la tela, i montantini e i listelli
    finestre(off, bm)
    if not BLOCCO:                           # niente `guscio_interno`: la fodera dell'abitacolo la fa già il convertitore
        luci_e_targhe(piena, luci)
        fessure(bm)
        kit.scurisci_fondo(bm, lambda v: x_fianco(v.co.y, 0.25) - abs(v.co.x), -1.15, 1.30, z_max=0.33)
    bm.normal_update()
    kit.alleggerisci(bm)
    bm.normal_update()
    svasi(bm)
    bm.normal_update()
    for f in bm.faces:
        if f.material_index == GUARNIZIONE:
            f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm, piena


# ---- pezzi a parte ----------------------------------------------------------------------------------------------
def appoggia(albero, x, y, su):
    """Punto della lamiera vista da sopra a (x, y), alzato di `su`."""
    p, n, _, _ = albero.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
    return p + n * su


def capote(off, piena):
    """Il mezzo tetto di tela, chiuso: un telo nero teso sulle centine (tre costole appena in rilievo)."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(piena)
    c = S["capote"]
    (y0, y1), xm = c["y"], c["x"]
    xs = [xm * k for k in (-1.0, -0.94, -0.72, -0.46, -0.2, 0.0, 0.2, 0.46, 0.72, 0.94, 1.0)]
    ys = [y0, y0 + 0.02] + [y0 + 0.02 + (y1 - y0 - 0.035) * k / 9 for k in range(1, 10)] + [y1]
    bm = bmesh.new()
    griglia = []
    for i, y in enumerate(ys):
        fila = []
        for k, x in enumerate(xs):
            bordo = i in (0, len(ys) - 1) or k in (0, len(xs) - 1)
            if i in (0, len(ys) - 1) and k in (0, len(xs) - 1):              # angoli tagliati: a punta sporgono dal tetto tondo
                x, yy = x * 0.955, y + (0.012 if i == 0 else -0.012)
            else:
                yy = y
            su = 0.003 if bordo else 0.014 if i in (3, 6, 9) else 0.009
            fila.append(bm.verts.new(appoggia(albero, x, yy, su)))
        griglia.append(fila)
    for a, b in zip(griglia, griglia[1:]):
        for k in range(len(xs) - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bm.normal_update()
    kit.uv_punto(bm, bm.faces, kit.UV_PLASTICA)
    o = off.oggetto("Roof_Canvas", bm, off.m("sotto"))
    kit.liscia(o, 60)


def lamina(pianta, z0, z1, spesso, davanti=True):
    """Paraurti cromato: una lama bombata che segue `pianta` [(x, y)] (il filo di fuori, dal centro alla punta) e gira
    sugli angoli."""
    zm, h = (z0 + z1) / 2, (z1 - z0) / 2
    f = kit.curva(pianta)
    x_max = pianta[-1][0]
    xs = [x_max * k for k in (0.0, 0.25, 0.5, 0.68, 0.8, 0.88, 0.94, 0.98, 1.0)]
    v = 1 if davanti else -1
    profilo = [(1.0, -0.72), (0.45, -1.0), (0.12, -0.72), (0.0, -0.30), (0.0, 0.30), (0.12, 0.72), (0.45, 1.0), (1.0, 0.72)]
    mezza = []
    for i, x in enumerate(xs):
        e = 1e-3
        dy = (f(min(x_max, x + e)) - f(max(0.0, x - e))) / (min(x_max, x + e) - max(0.0, x - e))
        n = math.hypot(1.0, dy)
        nx, ny = -dy / n * v, 1 / n * v                 # verso l'auto
        k = 1.0 if i < len(xs) - 1 else 0.55            # punta stondata
        mezza.append([(x + nx * d * spesso, f(x) + ny * d * spesso, zm + h * q * k) for d, q in profilo])
    anelli = [[(-x, y, z) for x, y, z in a] for a in reversed(mezza[1:])] + mezza
    return kit.loft(anelli)


def paraurti(off):
    for nome, P, davanti in (("Bumper_Front", M["paraurti"], True), ("Bumper_Rear", R["paraurti"], False)):
        bm = lamina([tuple(p) for p in P["fuori"]], P["z"][0], P["z"][1], P["spesso"], davanti)
        kit.uv_scatola(bm, bm.faces)
        o = off.oggetto(nome, bm, off.m("cromo"))
        kit.liscia(o, 50)


def rilievi(off, piena):
    """In tinta: nervatura del cofano, gocciolatoio, soglia. Di gomma o neri: montantino del deflettore, sfiati, feritoie,
    cappuccio della luce targa."""
    tinta, nera, buia = bmesh.new(), bmesh.new(), bmesh.new()
    nv = M["nervatura"]
    y0, y1 = nv["y"]
    file = []
    for y in np.linspace(y0, y1, 12):
        k = (y - y0) / (y1 - y0)
        w = nv["x"][0] + (nv["x"][1] - nv["x"][0]) * k
        su = 0.007 * min(1.0, k * 8, (1 - k) * 8 + 0.4)
        file.append([tinta.verts.new((x, y, z_cofano(abs(x), y) + dz)) for x, dz in ((-w, -0.003), (-w + 0.007, su), (0, su + 0.002), (w - 0.007, su), (w, -0.003))])
    for a, b in zip(file, file[1:]):
        for i in range(4):
            tinta.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    so = F["soglia"]
    for s in (1, -1):
        kit.unisci(tinta, kit.fascia(piena, F["gocciolatoio"], 0.013, "fianco", s, scostamento=0.018, tondo=0.35))
        zm, h = sum(so["z"]) / 2, so["z"][1] - so["z"][0]
        kit.unisci(tinta, kit.fascia(piena, [(float(y), zm) for y in np.linspace(*so["y"], 5)], h, "fianco", s, scostamento=0.007, tondo=0.9))
        for lin in ([(-0.172, 0.872), (-0.172, 1.0), (-0.172, 1.10), (-0.172, 1.19)],):
            kit.unisci(nera, kit.fascia(piena, lin, 0.020, "fianco", s, scostamento=0.006, tondo=0.3))
    v = R["sfiati"]
    passo = 2 * v["x"] / (v["n"] - 1)
    for i in range(v["n"]):
        x = -v["x"] + passo * i
        z = v["z0"] + 0.030 - v["scende"] * (x / v["x"]) ** 2 - 0.013
        r = kit.decalco(piena, kit.riquadro(x - v["largo"] / 2, z - v["alto"] / 2, x + v["largo"] / 2, z + v["alto"] / 2), "dietro", scostamento=0.002, anelli=1)
        if r:
            kit.unisci(buia, r[0])
    fe = R["feritoie"]
    for s in (1, -1):
        for i in range(fe["n"]):
            za, h = fe["z0"] - fe["passo"] * i, 0.0045
            x0, x1 = fe["x"]
            giu = (x1 - x0) * fe["pende"]
            q = [(s * x0, za - h / 2), (s * x1, za - giu - h / 2), (s * x1, za - giu + h / 2), (s * x0, za + h / 2)]
            r = kit.decalco(piena, q if s > 0 else q[::-1], "dietro", scostamento=0.002, anelli=1)
            if r:
                kit.unisci(buia, r[0])
    lt = R["luce_targa"]                     # cappuccio a mezzaluna sopra la targa
    z0, z1 = lt["z"]
    luna = [(lt["x"] * math.cos(t), z0 + (z1 - z0) * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
    anelli = [[(x * k, y, z0 + (z - z0) * k) for x, z in luna] for y, k in ((1.36, 1.0), (lt["y"] - 0.030, 1.0), (lt["y"] - 0.008, 0.93), (lt["y"], 0.75))]
    kit.unisci(nera, kit.loft(anelli))
    tinta.normal_update()
    kit.uv_scatola(tinta, tinta.faces)
    kit.uv_punto(nera, nera.faces, kit.UV_PLASTICA)
    kit.uv_punto(buia, buia.faces)
    kit.unisci(tinta, buia, 1)
    kit.unisci(tinta, nera, 2)
    o = off.oggetto("Body_Seams", tinta, off.m("corpo"), off.m("fessura"), off.m("sotto"))
    kit.liscia(o, 45)


def anello_cromato(bm, centro_, normale, r, r_tubo, seg=22):
    """Cornice tonda di un faro: un toro schiacciato."""
    c, n = Vector(centro_), Vector(normale).normalized()
    u = Vector((0, 0, 1)).cross(n).normalized()
    w = n.cross(u)
    giri = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        d = u * math.cos(a) + w * math.sin(a)
        giri.append([bm.verts.new(c + d * (r + r_tubo * p) + n * q) for p, q in ((-1.0, 0.010), (-0.45, 0.020), (0.35, 0.016), (1.0, 0.0), (1.0, -0.016))])
    for i in range(seg):
        a, b = giri[i], giri[(i + 1) % seg]
        for k in range(4):
            f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
            f.normal_update()
            if f.normal.dot(n) < -0.05 or (k == 3 and f.normal.dot(f.calc_center_median() - c) < 0):
                f.normal_flip()


def cromature(off, piena):
    """Cromo: cornici dei fari, baffi del muso col disco liscio, maniglie, maniglia del cofano motore."""
    out = bmesh.new()
    f, l, b = M["fari"], M["luci_basse"], M["baffo"]
    for s in (1, -1):
        anello_cromato(out, (s * f["x"], f["y"], f["z"]), (0, -1, 0.02), (f["r_vetro"] + f["r_cornice"]) / 2 - 0.001, (f["r_cornice"] - f["r_vetro"]) / 2 + 0.002)
        anello_cromato(out, (s * l["x"], l["y"], l["z"]), (0, -1, 0), (l["r"] + l["r_cornice"]) / 2 - 0.001, (l["r_cornice"] - l["r"]) / 2 + 0.002, seg=16)
        kit.unisci(out, kit.fascia(piena, [(s * x, b["z"]) for x in np.linspace(b["r"] * 0.8, b["x"], 6)], b["alto"], "fronte", scostamento=0.010, tondo=0.7))
        m = F["maniglia"]
        ym, zm = sum(m["y"]) / 2, sum(m["z"]) / 2 + 0.006
        ly = (m["y"][1] - m["y"][0]) / 2
        anelli = []
        for t in np.linspace(-1, 1, 7):      # impugnatura a goccia, staccata dalla porta
            y = ym + ly * t
            esce = 0.032 * (1 - abs(t) ** 3) + 0.006
            rz, rx = 0.012 * (1 - 0.55 * t ** 4), 0.008 * (1 - 0.4 * t ** 4)
            x = x_a(y, zm) + esce
            anelli.append([(s * (x + rx * math.cos(a)), y, zm + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
        kit.unisci(out, kit.loft(anelli))
        y = m["y"][1] - 0.012                # la piastrina col pulsante, sul lato della serratura
        kit.tubo(out, (s * (x_a(y, zm) - 0.005), y, zm), (s * (x_a(y, zm) + 0.022), y, zm), 0.015, seg=8)
    y = C["muso_y"](b["z"])
    kit.disco(out, (0, y - 0.012, b["z"]), (0, -1, 0), b["r"], seg=20, spessore=0.024)
    kit.disco(out, (0, y - 0.020, b["z"]), (0, -1, 0), b["r"] * 0.72, seg=20, spessore=0.022)
    h = R["maniglia"]
    pt = lambda z: 1.192 - (z - 0.863) * (1.343 - 1.192) / (0.863 - 0.694)                    # sul cofano motore
    kit.tubo(out, (0, pt(0.842) - 0.004, 0.842), (0, pt(0.842) + 0.024, 0.854), 0.010, seg=6)
    kit.tubo(out, (0, pt(0.842) + 0.020, 0.852), (0, pt(0.780) + 0.012, 0.784), 0.009, seg=6, r2=0.006)
    out.normal_update()
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Chrome", out, off.m("cromo"))
    kit.liscia(o, 40)


def tergicristalli(off, piena):
    """Due spazzole a riposo sul vetro coi bracci, grigio scuro."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(piena)

    def sul_vetro(x, z, su):
        p, n, _, _ = albero.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
        return p + n * su
    bm = bmesh.new()
    t = S["tergi"]
    for (x0, x1, z), (px, pz) in zip(t["lame"], t["perni"]):
        pts = [sul_vetro(x, z, 0.012) for x in np.linspace(x0, x1, 4)]
        for a, b in zip(pts, pts[1:]):
            kit.tubo(bm, a, b, 0.0055, seg=4)
        p = sul_vetro(px, pz, 0.010)
        q = sul_vetro((x0 + x1) / 2 + 0.02, z, 0.020)
        kit.tubo(bm, p, q, 0.007, seg=5, r2=0.004)
        kit.tubo(bm, p - Vector((0, -0.02, 0.01)), p + Vector((0, -0.012, 0.008)), 0.012, seg=8)
    bm.normal_update()
    kit.uv_punto(bm, bm.faces, kit.UV_PLASTICA)
    o = off.oggetto("Wipers", bm, off.m("sotto"))
    kit.liscia(o, 40)


def interni(off):
    """Sedili bassi senza poggiatesta, panchetta, mensola del cruscotto con lo strumento tondo, volante grande e
    sottile a sinistra, leva, pavimento."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.07, s * 0.49))
        kit.prisma(bm, [(-0.20, 0.30), (0.20, 0.27), (0.24, 0.42), (0.18, 0.45), (-0.20, 0.47), (-0.23, 0.42)], 0, *xs)   # seduta
        kit.prisma(bm, [(0.15, 0.42), (0.26, 0.40), (0.42, 0.88), (0.38, 0.91), (0.31, 0.90)], 0, *xs)                    # schienale
        kit.scatola(bm, *sorted((s * 0.535, s * 0.548)), -0.52, 0.55, 0.24, 0.80)                                          # pannello
    kit.prisma(bm, [(-0.44, 0.23), (0.44, 0.23), (0.44, 0.42), (0.55, 0.52), (0.545, 0.68), (0.50, 0.81), (-0.50, 0.81), (-0.545, 0.68), (-0.55, 0.52), (-0.44, 0.42)],
               1, -0.672, -0.664)                                                                                          # paratia
    kit.prisma(bm, [(0.50, 0.236), (0.86, 0.236), (0.86, 0.46), (0.49, 0.48)], 0, -0.44, 0.44)                             # panchetta
    kit.prisma(bm, [(0.80, 0.44), (0.93, 0.44), (1.00, 0.84), (0.92, 0.86)], 0, -0.44, 0.44)
    kit.prisma(bm, [(-0.49, 0.90), (0.49, 0.90), (0.455, 1.04), (0.36, 1.09), (-0.36, 1.09), (-0.455, 1.04)], 2, 0.835, 0.850)  # ripiano
    kit.prisma(bm, [(-0.66, 0.74), (-0.50, 0.74), (-0.47, 0.80), (-0.50, 0.86), (-0.62, 0.88), (-0.64, 0.80)], 0, -0.48, 0.48)          # cruscotto
    kit.scatola(bm, -0.48, 0.48, -0.62, -0.44, 0.64, 0.66)                                                                # mensola
    kit.tubo(bm, (0.26, -0.56, 0.885), (0.26, -0.455, 0.868), 0.075, seg=12)                                              # strumento
    kit.scatola(bm, -0.07, 0.07, -0.55, 0.45, 0.24, 0.31, smusso=0.02)                                                    # tunnel
    kit.scatola(bm, -0.53, 0.53, -0.58, 0.58, 0.228, 0.242)                                                               # pavimento
    kit.scatola(bm, -0.44, 0.44, -0.665, -0.58, 0.228, 0.242)                                                             # e fino alla paratia
    kit.scatola(bm, -0.44, 0.44, 0.62, 0.96, 0.228, 0.242)
    kit.tubo(bm, (0.0, -0.24, 0.30), (0.0, -0.17, 0.52), 0.008, seg=6)                                                    # leva
    kit.tubo(bm, (0.0, -0.174, 0.51), (0.0, -0.163, 0.545), 0.016, seg=6)
    c = Vector((0.26, -0.33, 0.80))                                                                                        # volante
    n = Vector((0.0, 0.84, 0.54)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.195 for t in np.linspace(0, 2 * math.pi, 15)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.010, seg=5)
    for t in (0.0, math.pi):
        kit.tubo(bm, c, c + (u * math.cos(t) + w * math.sin(t)) * 0.195, 0.009, seg=4)
    kit.tubo(bm, c - n * 0.01, c + n * 0.012, 0.035, seg=8)
    kit.tubo(bm, c, c - n * 0.30, 0.018, seg=6)
    kit.scatola(bm, -0.073, 0.073, -0.375, -0.355, 1.165, 1.215, smusso=0.008)                                            # specchietto
    kit.tubo(bm, (0.0, -0.36, 1.21), (0.0, -0.345, 1.25), 0.007, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    r = D["ruote"]
    for nome, k, x in (("Wheel_FL", "ant", r["car_ant"] / 2), ("Wheel_FR", "ant", -r["car_ant"] / 2),
                       ("Wheel_RL", "post", r["car_post"] / 2), ("Wheel_RR", "post", -r["car_post"] / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


CERCHIO = "Wheel_Stamped_Classic"             # disco liscio e coppetta coi tre fermi, come il vero
BLOCCO = "blocco" in kit.argomenti()         # solo la forma, senza dettagli: per il primo controllo sul disegno


def main():
    off = kit.Officina("fiet_cinquino")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm, piena = scocca(off, luci)
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 42, pesata=True, vivi=True)
    paraurti(off)
    ruote(off)
    if not BLOCCO:
        capote(off, piena)
        rilievi(off, piena)
        cromature(off, piena)
        tergicristalli(off, piena)
        interni(off)
        r = D["ruote"]
        kit.sottoscocca(off, -1.18, 1.36, lambda y: x_fianco(y, 0.22) - 0.10 if -0.60 < y < 0.60 else 0.40, lambda y: z_fondo(y) - 0.004,
                        [(r["ant"]["y"], r["ant"]["z"], r["car_ant"]), (r["post"]["y"], r["post"]["z"], r["car_post"])],
                        motore="dietro", trazione="dietro", scarico=1, luce=0.13)
        for nome, bl in luci.items():
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
