"""Ricetta: OMM Gattino, l'autocarro leggero col muso tondo degli anni '50 (veicolo 499 del gioco), cabina arretrata sul motore,
passo corto, cassone a sponde: fatto da zero coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- depliant d'epoca dell'"autocarro portata 25 q.li" con fianco e pianta quotati (281 px/m): passo 2,600, lunghezza 4,89, larghezza 2,00.
  Da li' vengono cassone, telaio, tetto e sbalzi.
- cinque foto dello stesso esemplare (un'autobotte della prima serie, asta di benzin.fr): fronte, i due fianchi, i due tre quarti
  davanti. Da 20 punti riconosciuti in piu' foto, e dalla simmetria della cabina, si ricava dov'era la macchina fotografica e poi la
  posizione vera di ogni linea (Tools/foto_simmetria.py, letture in omm_gattino_foto.json: errore medio 1-3 pixel, cioe' 3-8 mm).
  La botte non c'entra: qui c'e' il cassone di serie.
Muso verso -Y, sinistra = +X, terra a z = 0. Niente stemmi ne' scritte. Gli sportelli hanno le cerniere dietro ("controvento").

Uso: blender -b --python Modelli/officina/omm_gattino.py -- <cartella>   prova: .blend, triangoli e zip li'
     blender -b --python Modelli/officina/omm_gattino.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import kit                                   # noqa: E402
from lamina import inviluppo                 # noqa: E402

NERO = 1
c = lambda f: f.calc_center_median()
tab = lambda t: (lambda z: float(np.interp(z, [p[0] for p in t], [p[1] for p in t])))
tondo = lambda u, v, r, n=20: [(u + r * math.cos(a), v + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
doppio = lambda q: inviluppo([tuple(p) for p in q] + [(-x, z) for x, z in q])
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
ROSSO, ARANCIO = LUCE(1066, 262, 1134, 330), LUCE(1095, 890, 1180, 950)

# ---- cabina: una pianta per ogni quota --------------------------------------------------------------------------------------------
QUOTE = [0.685, 0.80, 0.95, 1.08, 1.20, 1.29, 1.36, 1.42, 1.47, 1.515, 1.56, 1.65, 1.78, 1.90, 1.955, 1.985]
MUSO = tab([(0.685, -2.150), (0.75, -2.158), (0.95, -2.165), (1.10, -2.163), (1.20, -2.155), (1.30, -2.128), (1.37, -2.103), (1.42, -2.080),
            (1.47, -2.045), (1.515, -2.003), (1.56, -1.974), (1.70, -1.908), (1.80, -1.861), (1.90, -1.814), (1.985, -1.775)])      # mezzeria
SMUSSO = tab([(0.685, 0.200), (1.20, 0.203), (1.34, 0.165), (1.44, 0.130), (1.585, 0.072), (1.985, 0.072)])       # quanto arretra al filo della porta
PIEGA = tab([(1.10, 5.2), (1.55, 3.3)])                                                                          # quanto e' chiusa la curva
FILO_X = tab([(0.685, 0.785), (0.90, 0.792), (1.20, 0.792), (1.34, 0.798), (1.44, 0.808), (1.585, 0.817), (1.757, 0.820), (1.863, 0.815), (1.985, 0.800)])
LARGA = tab([(0.685, 0.966), (1.046, 0.968), (1.264, 0.957), (1.507, 0.944), (1.753, 0.928), (1.963, 0.917), (1.985, 0.914)])   # filo dietro della porta
Y_PORTA, Y_CURVA, Y_FONDO, X_CURVA = -1.04, -0.85, -0.632, 0.10
TETTO = [(0.993, 0.020), (0.970, 0.044), (0.925, 0.064), (0.83, 0.083), (0.66, 0.101), (0.38, 0.111)]               # scala della pianta, salita
TETTO_Y = lambda y: float(np.interp(y, [-1.78, -1.45, -1.05], [0.55, 0.90, 1.0]))                                 # davanti il tetto scende verso il parabrezza


def pianta(z):
    """Mezza pianta della cabina alla quota z, da davanti (x = 0) a dietro (x = 0): sempre le stesse 23 colonne."""
    y0, d, p, xd, w = MUSO(z), SMUSSO(z), PIEGA(z), FILO_X(z), LARGA(z)
    front = [0, 0.22, 0.42, 0.58, 0.71, 0.82, 0.92, 1.0]
    q = np.interp(z, [1.2, 1.6], [2.0, 1.6])
    lato = lambda y: xd + (w - xd) * (1 - max(0.0, 1 - (y - y0 - d) / (Y_PORTA - y0 - d)) ** q)
    tratti = [[(xd * u, y0 + d * u ** p) for u in np.linspace(a, b, 13)] for a, b in zip(front, front[1:])]
    ys = [y0 + d + (Y_PORTA - y0 - d) * t for t in (0, 0.10, 0.25, 0.42, 0.60, 0.80, 1.0)]
    tratti += [[(lato(y), y) for y in np.linspace(a, b, 13)] for a, b in zip(ys, ys[1:])]
    tratti += [[(w, y) for y in np.linspace(Y_PORTA, Y_CURVA, 13)]]
    an = [0, 25, 48, 70, 90]
    tratti += [[(w - X_CURVA * (1 - math.cos(math.radians(a))), Y_CURVA + (Y_FONDO - Y_CURVA) * math.sin(math.radians(a))) for a in np.linspace(i, j, 13)] for i, j in zip(an, an[1:])]
    xr = [w - X_CURVA, 0.40, 0.0]
    tratti += [[(x, Y_FONDO) for x in np.linspace(a, b, 13)] for a, b in zip(xr, xr[1:])]
    P = np.array([p for t in tratti for p in t[:-1]] + [tratti[-1][-1]])
    specchio = np.array([-1.0, 1.0])
    k = 40                                                                  # il montante e' tondo: media lungo la linea, raggio 3 cm
    Q = np.vstack([P[1:k + 1][::-1] * specchio, P, P[-k - 1:-1][::-1] * specchio])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    ds = np.gradient(s)
    out = []
    for i in range(k, k + len(P), 12):
        g = np.exp(-0.5 * ((s - s[i]) / 0.026) ** 2) * ds
        out.append(tuple((Q * g[:, None]).sum(0) / g.sum()))
    return [(max(0.0, x) if 0 < n < len(out) - 1 else 0.0, y) for n, (x, y) in enumerate(out)]


def lamiera():
    """La cabina chiusa, prima dei tagli."""
    anelli = [[(x, y, z) for x, y in pianta(z)] for z in QUOTE]
    base = anelli[-1]
    anelli += [[(x * s, -1.20 + (y + 1.20) * s, QUOTE[-1] + h * TETTO_Y(-1.20 + (y + 1.20) * s)) for x, y, _ in base] for s, h in TETTO]
    bm, vs = bmesh.new(), {}

    def v(p, s=1):
        k = (round(p[0] * s, 5) + 0.0, round(p[1], 5), round(p[2], 5))
        if k not in vs:
            vs[k] = bm.verts.new(k)
        return vs[k]
    for a, b in zip(anelli, anelli[1:]):
        for i in range(len(a) - 1):
            for s in (1, -1):
                bm.faces.new([v(p, s) for p in (a[i], a[i + 1], b[i + 1], b[i])][::s])
    for a in (anelli[0], anelli[-1]):
        for p, q in zip(a, a[1:]):
            giro = []
            for w in (v(p), v(q), v(q, -1), v(p, -1)):
                if w not in giro:
                    giro.append(w)
            if len(giro) > 2:
                bm.faces.new(giro)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    aperti = sum(len(e.link_faces) != 2 for e in bm.edges)
    if aperti:
        print("[gattino] ATTENZIONE: spigoli aperti", aperti)
    return bm


# ---- linee lette sulle foto -------------------------------------------------------------------------------------------------------
PARABREZZA = [(0, 1.508), (0.35, 1.500), (0.643, 1.492), (0.700, 1.512), (0.737, 1.550), (0.757, 1.620), (0.758, 1.758), (0.746, 1.896), (0.727, 1.927),
              (0.695, 1.945), (0.623, 1.955), (0.494, 1.960), (0, 1.966)]
VETRO_PORTA = [(-1.779, 1.528), (-1.768, 1.576), (-1.711, 1.721), (-1.659, 1.849), (-1.640, 1.875), (-1.608, 1.895), (-1.516, 1.913), (-1.307, 1.925), (-1.142, 1.930),
               (-1.109, 1.918), (-1.092, 1.885), (-1.092, 1.560), (-1.107, 1.530), (-1.142, 1.512), (-1.424, 1.500), (-1.734, 1.489), (-1.768, 1.500)]
LUNOTTO = [(0.39 + 0.235 * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)), 1.812 + 0.118 * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
PORTA = [(-1.957, 0.832), (-1.957, 1.00), (-1.957, 1.206), (-1.953, 1.341), (-1.941, 1.438), (-1.886, 1.585), (-1.811, 1.757), (-1.756, 1.863), (-1.708, 1.930), (-1.630, 1.958),
         (-1.500, 1.968), (-1.300, 1.973), (-1.042, 1.975), (-1.042, 1.75), (-1.042, 1.50), (-1.042, 1.25), (-1.042, 1.022), (-1.175, 1.020), (-1.291, 1.015), (-1.382, 0.990),
         (-1.462, 0.949), (-1.541, 0.897), (-1.620, 0.834)]
GRIGLIA = [(0.408, 0.690), (0.418, 0.868), (0.420, 1.082), (0.409, 1.199), (0.390, 1.240), (0.355, 1.270), (0.291, 1.297), (0.166, 1.318), (0, 1.326)]
FERITOIE = [(0.740, 0.809), (0.839, 0.914), (0.940, 1.013), (1.041, 1.110), (1.139, 1.207)]
FARO, FRECCIA = (0.612, 0.860, 0.112, -2.190), (0.780, 1.033)
# parafango: attacco alla cabina e labbro, da davanti a dietro
ATTACCO = [(0.852, -1.744, 0.537), (0.867, -1.711, 0.660), (0.882, -1.668, 0.740), (0.895, -1.621, 0.806), (0.923, -1.509, 0.904), (0.945, -1.384, 0.971), (0.955, -1.262, 0.995), (0.960, -1.135, 0.976),
           (0.962, -1.019, 0.921), (0.962, -0.902, 0.829), (0.960, -0.808, 0.731), (0.960, -0.745, 0.615), (0.962, -0.708, 0.487)]
LABBRO = [(0.919, -1.675, 0.535), (0.935, -1.658, 0.621), (0.944, -1.628, 0.677), (0.953, -1.590, 0.729), (0.969, -1.494, 0.818), (0.985, -1.375, 0.878), (0.995, -1.248, 0.897), (0.998, -1.122, 0.875),
          (0.996, -1.006, 0.808), (0.990, -0.905, 0.710), (0.985, -0.850, 0.620), (0.980, -0.820, 0.550), (0.976, -0.801, 0.486)]
ARCO = [(-1.243, 0.452, 0.447, 0.60)]
PARAURTI = [(0, -2.278), (0.20, -2.274), (0.40, -2.258), (0.58, -2.224), (0.70, -2.183), (0.79, -2.134), (0.86, -2.074), (0.895, -2.020), (0.905, -1.975)]
# cassone e telaio, dal fianco del depliant
CASS_Y, CASS_X, CASS_Z = (-0.570, 2.585), 0.995, (0.965, 1.085, 1.530)
MONTANTI = ((0.295, 0.384), (1.684, 1.755))
R, Y_ANT, Y_POST = 0.405, -1.30, 1.30
GIU = 0.025                                  # le foto hanno il mozzo a 0,43: qui si misura cosi', poi tutto il camion scende sulle gomme vere
MOZZO = R + GIU


class Appoggio:
    """I pezzi sottili sopra la lamiera intera, divisi per materiale."""

    def __init__(self, liscia):
        self.src, self.al = liscia, BVHTree.FromBMesh(liscia)
        self.nero, self.plastica, self.tinta, self.cromo = (bmesh.new() for _ in range(4))

    def tocca(self, da, verso):
        return self.al.ray_cast(Vector(da), Vector(verso))[:2]

    def davanti(self, x, z, h=0.0):
        p, n = self.tocca((x, -4, z), (0, 1, 0))
        return p + n * h

    def fianco(self, y, z, s=1, h=0.0):
        p, n = self.tocca((4 * s, y, z), (-s, 0, 0))
        return p + n * h

    def filo(self, pts, largo=0.007, su=0.0042, chiusa=False, passo=0.055, dove=None):
        kit.unisci(dove or self.nero, kit.linea_3d(self.src, [tuple(p) for p in pts], largo, su, chiusa, passo))


def stringi(poli, d):
    """Poligono convesso rientrato di d (scala per direzioni, basta per cornici sottili)."""
    q = np.array(inviluppo([tuple(p) for p in poli]))
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if ((q - q.mean(0)) * n).sum() > 0:
        n = -n
    return inviluppo([tuple(p) for p in q + n * d])


def finestre(off, bm):
    """Guarnizioni nere larghe, poi i vetri: parabrezza, porte, i due lunotti dietro."""
    zone = [("Windshield", doppio(PARABREZZA), "fronte", 1, 0.022, lambda f: c(f).y < -1.6 and f.normal.y < -0.3)]
    for s in (1, -1):
        zone.append(("Glass_Driver" if s > 0 else "Glass_Passanger", inviluppo(VETRO_PORTA), "fianco", s, 0.014, lambda f, s=s: c(f).x * s > 0.6 and f.normal.x * s > 0.4))
        zone.append(("Glass_Rear" if s > 0 else "Glass_Rear_2", inviluppo([(s * x, z) for x, z in LUNOTTO]), "dietro", 1, 0.022, lambda f, s=s: c(f).y > -0.75 and f.normal.y > 0.5 and c(f).x * s > 0))
    for nome, poli, vista, s, d, dove in zone:
        for f in kit.taglia_vista(bm, poli, vista, s, dove, convesso=True, soglia=0.08):
            f.material_index = NERO
    kit.apri_vetri(off, bm, [(nome, stringi(poli, d), vista, s, lambda f, dove=dove: f.material_index == NERO and dove(f)) for nome, poli, vista, s, d, dove in zone], convesso=True)


def fili(ap):
    """Fessure delle porte, gocciolatoio, cornice della griglia, montante del parabrezza."""
    for s in (1, -1):
        ap.filo([ap.fianco(y, z, s) for y, z in PORTA], chiusa=True, passo=0.026)
        ap.filo([ap.fianco(-1.957, z, s) for z in (0.822, 0.76, 0.695)], passo=0.07)
        for z in (1.86, 1.155):                                             # cerniere, dietro: gli sportelli si aprono controvento
            p = ap.fianco(-1.042, z, s)
            kit.scatola(ap.tinta, *sorted((p.x - 0.006 * s, p.x + 0.014 * s)), -1.056, -1.020, z - 0.045, z + 0.045, smusso=0.004)
    giro = [(x, y, 1.985) for x, y in pianta(1.985)]
    giro = giro + [(-x, y, z) for x, y, z in giro[-2:0:-1]]
    ap.filo(giro, 0.018, 0.013, True, 0.12, ap.tinta)                         # gocciolatoio: gira tutt'attorno e sul parabrezza fa da visiera
    cornice = [(-x, z) for x, z in GRIGLIA] + GRIGLIA[-2::-1]
    ap.filo([ap.davanti(x, z) for x, z in cornice], 0.022, 0.010, passo=0.09, dove=ap.cromo)
    ap.filo([ap.davanti(x * 1.045, 0.69 + (z - 0.69) * 1.030) for x, z in cornice], 0.006, 0.004, passo=0.09)
    ap.filo([ap.davanti(0, z) for z in (1.512, 1.60, 1.75, 1.90, 1.962)], 0.034, 0.006, passo=0.2)
    for s in (1, -1):
        for x in (0.10, 0.22, 0.34, 0.46, 0.58):                             # nervature del fondo della cabina
            kit.scatola(ap.tinta, *sorted((s * (x - 0.007), s * (x + 0.007))), Y_FONDO - 0.004, Y_FONDO + 0.007, 1.25, 1.62)
    kit.scatola(ap.tinta, -0.72, 0.72, Y_FONDO - 0.004, Y_FONDO + 0.012, 1.195, 1.225, smusso=0.004)


def griglia(bm, ap):
    """Cinque feritoie scure con la barretta cromata; sopra, il piattello ovale dove il gioco mette lo stemma."""
    for z0, z1 in FERITOIE:
        kit.incavo_vista(bm, kit.riquadro(-0.340, z0, 0.340, z1, 0.014, 2), "fronte", fondo=0.030, bordo=0.0, scelta=lambda f: c(f).y < -1.9 and f.normal.y < -0.3 and f.material_index == 0, convesso=True)
        zm = (z0 + z1) / 2
        anelli = []
        for x in np.linspace(-0.336, 0.336, 7):
            y = ap.davanti(float(x), zm).y - 0.002
            anelli.append([(float(x), y + a, zm + b) for a, b in ((0.022, 0.006), (0.004, 0.0075), (0.0, 0.0), (0.004, -0.0075), (0.022, -0.006))])
        kit.unisci(ap.cromo, kit.loft(anelli))
    p, n = ap.tocca((0, -4, 1.412), (0, 1, 0))
    u, w = Vector((1, 0, 0)), Vector((1, 0, 0)).cross(n) * -1
    for dove, k, h in ((ap.cromo, 1.0, 0.014), (ap.nero, 0.84, 0.017)):
        kit.unisci(dove, kit.loft([[tuple(p + u * a * k + w * b * k + n * t) for a, b in ((0.087 * math.cos(q), 0.060 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 23)[:-1])] for t in (-0.012, h)]))
    for s in (1, -1):
        kit.disco(ap.cromo, tuple(ap.davanti(s * 0.370, 1.139, 0.004)), (0, -1, 0), 0.009, seg=8, spessore=0.012)


def giro(centro, asse, r, n=20, schiaccia=1.0):
    """Cerchio di punti attorno a un asse; schiaccia = altezza / larghezza."""
    asse = Vector(asse).normalized()
    u = Vector((0, 0, 1)).cross(asse).normalized()
    w = asse.cross(u)
    return [tuple(Vector(centro) + u * r * math.cos(a) + w * r * schiaccia * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def fari(ap, luci):
    x, z, r, y = FARO
    for s in (1, -1):
        su = (0.0, -1.0, 0.0)
        kit.unisci(ap.tinta, kit.loft([giro((s * x, yy, z), su, rr, 24) for yy, rr in ((-1.985, r + 0.016), (-2.060, r + 0.006), (-2.110, r + 0.001), (-2.150, r - 0.002))]))
        kit.unisci(ap.cromo, kit.loft([giro((s * x, yy, z), su, rr, 24) for yy, rr in ((-2.140, r + 0.003), (-2.160, r + 0.004), (-2.178, r - 0.002), (-2.184, r - 0.014), (-2.172, r - 0.020))]))
        kit.luce_tonda(luci["Headlights"], (s * x, y + 0.014, z), su, r - 0.017, kit.rett_luce("faro_tondo"), seg=24, spessore=0.015, bombatura=0.016)
        # freccia a goccia sullo spigolo: vetro chiaro davanti, arancione di lato
        fx, fz = FRECCIA
        asse = Vector((s * 0.42, 0.9075, 0))
        p0 = Vector((s * 0.733, -2.115, fz))
        passi = ((0.0, 0.033), (0.012, 0.038), (0.045, 0.040), (0.095, 0.035), (0.145, 0.022), (0.172, 0.008))
        kit.unisci(ap.cromo, kit.loft([giro(p0 + asse * t, asse, q, 14, 1.05) for t, q in passi]))
        kit.luce_tonda(luci["Headlights"], tuple(p0 + asse * 0.004), tuple(-asse), 0.031, kit.rett_luce("faro_tondo"), seg=14, spessore=0.012, bombatura=0.012)
        n = Vector((s * 0.9075, -0.42, 0))
        b = bmesh.new()                                                     # l'arancione e' un ovale sul fianco della goccia
        kit.luce_tonda(b, (0, 0, 0), tuple(n), 0.024, ARANCIO, seg=14, spessore=0.014, bombatura=0.006)
        for v in b.verts:
            lungo = v.co.dot(asse)
            v.co = v.co + asse * lungo * 0.75 + p0 + asse * 0.082 + n * 0.0385
        kit.unisci(luci["Headlights"], b)


def parafanghi(ap):
    """I parafanghi tondi davanti: corda bombata dall'attacco sulla cabina al labbro, che rientra scuro sopra la ruota."""
    for s in (1, -1):
        tinta, scuro = [], []
        for a, b in zip(ATTACCO, LABBRO):
            a, b = Vector(a), Vector(b)
            f = Vector((0, a.y - b.y, a.z - b.z)).normalized()              # verso fuori, nel piano del fianco
            p = [a + Vector((-0.030, 0, 0)) - f * 0.004, a + (b - a) * 0.28 + f * 0.004 + Vector((0.018, 0, 0)), a + (b - a) * 0.58 + Vector((0.018, 0, 0)), a + (b - a) * 0.86 + Vector((0.009, 0, 0)), b, b + Vector((-0.012, 0, 0)) - f * 0.004]
            tinta.append([ap.tinta.verts.new((q.x * s, q.y, q.z)) for q in p])
            q = [b + Vector((-0.010, 0, 0)) - f * 0.002, Vector((0.60, b.y, b.z)) - f * 0.002]
            scuro.append([ap.nero.verts.new((v.x * s, v.y, v.z)) for v in q])
        for bm, g in ((ap.tinta, tinta), (ap.nero, scuro)):
            for a, b in zip(g, g[1:]):
                for i in range(len(a) - 1):
                    f = bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
                    f.normal_update()
                    m = f.calc_center_median()
                    fuori = Vector((s, 0, 0)) + Vector((0, m.y + 1.243, m.z - 0.45)) * (1.5 if bm is ap.tinta else -9)
                    if i == len(a) - 2 and bm is ap.tinta:
                        fuori = Vector((s * 0.2, -(m.y + 1.243), -(m.z - 0.45)))
                    if f.normal.dot(fuori) < 0:
                        f.normal_flip()
        # paraschizzi dietro la ruota e pannello con la pedana davanti
        kit.prisma(ap.nero, [(-0.775, 0.70), (-0.735, 0.70), (-0.645, 0.345), (-0.665, 0.345)], 0, *sorted((s * 0.56, s * 0.950)))
        kit.prisma(ap.tinta, [(-1.935, 0.70), (-1.700, 0.70), (-1.690, 0.555), (-1.935, 0.555)], 0, *sorted((s * 0.66, s * 0.70)))
        kit.unisci(ap.plastica, kit.loft([[(s * xx, y, zz) for y, zz in ((-1.945, 0.545), (-1.945, 0.568), (-1.690, 0.560), (-1.690, 0.537))] for xx in (0.60, 0.90)]))


def paraurti(ap, bm):
    """Lama a canale coi due bordi arrotolati, che gira sugli spigoli."""
    P = np.array(PARAURTI)
    P = np.vstack([P[:0:-1] * [-1, 1], P])
    t = np.gradient(P, axis=0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]       # verso fuori (davanti)
    prof = [(-0.045, 0.700), (-0.022, 0.711), (-0.004, 0.706), (0.004, 0.690), (0.002, 0.668), (-0.012, 0.656), (-0.012, 0.572), (0.002, 0.560), (0.004, 0.538), (-0.006, 0.524), (-0.024, 0.521), (-0.045, 0.530)]
    kit.unisci(bm, kit.loft([[(x + a * o, y + b * o, z) for o, z in prof] for (x, y), (a, b) in zip(P, n)]))
    for s in (1, -1):
        kit.scatola(ap.nero, s * 0.40 - 0.03, s * 0.40 + 0.03, -2.215, -1.95, 0.57, 0.65)          # mensole


def accessori(ap):
    """Maniglie, maniglioni, specchi, tergicristalli appesi in alto."""
    specchi = bmesh.new()
    for s in (1, -1):
        q = [ap.fianco(y, z, s, h) for y, z, h in ((-1.872, 1.441, 0.020), (-1.840, 1.434, 0.032), (-1.790, 1.418, 0.032), (-1.752, 1.404, 0.026))]
        for a, b, r0, r1 in zip(q, q[1:], (0.010, 0.012, 0.010), (0.012, 0.010, 0.006)):
            kit.tubo(ap.cromo, a, b, r0, seg=6, r2=r1)
        p, n = ap.tocca((4 * s, -1.858, 1.438), (-s, 0, 0))
        kit.disco(ap.cromo, tuple(p + n * 0.004), tuple(n), 0.026, seg=12, spessore=0.012)
        kit.tubo(ap.cromo, p, p + n * 0.024, 0.012, seg=6)
        a, b = (Vector((s * 0.792, y, z)) for y, z in ((-1.838, 1.765), (-1.893, 1.640)))
        f = Vector((s * 0.80, -0.50, 0.05)).normalized() * 0.062                                       # maniglione sul montante
        for i, j in ((a - f * 0.4, a + f), (a + f, b + f), (b + f, b - f * 0.4)):
            kit.tubo(ap.cromo, i, j, 0.0095, seg=6)
        base, m = ap.fianco(-1.690, 1.850, s), Vector((s * 0.975, -1.655, 1.795))
        kit.tubo(ap.nero, base, m, 0.008, seg=6)
        kit.scatola(ap.nero, base.x - 0.010, base.x + 0.010, -1.705, -1.675, 1.825, 1.875)
        sag = [(0.085 * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), 0.118 * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
        kit.unisci(ap.nero, kit.loft([[(m.x + u * k, m.y + yy, m.z + v * k) for u, v in sag] for yy, k in ((0.018, 0.96), (0.008, 1.0), (-0.012, 0.92), (-0.028, 0.60))]))
        f = specchi.faces.new([specchi.verts.new((m.x + u * 0.90, m.y + 0.0195, m.z + v * 0.92)) for u, v in sag])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    for x0, x1, z1 in ((0.345, 0.375, 1.605), (-0.345, -0.150, 1.665)):
        a, b = ap.davanti(x0, 1.972, 0.026), ap.davanti(x1, z1, 0.022)
        kit.scatola(ap.nero, a.x - 0.018, a.x + 0.018, a.y - 0.008, a.y + 0.030, a.z - 0.014, a.z + 0.020)
        m = a.lerp(b, 0.55) + Vector((0, -0.010, 0.004))
        kit.tubo(ap.cromo, a, m, 0.007, seg=5, r2=0.005)
        kit.tubo(ap.nero, a.lerp(b, 0.34) + Vector((0, 0.004, 0)), b, 0.0065, seg=4)
    return specchi


def cassone(off, luci):
    """Cassone a sponde: pianale su traverse, tre pannelli per fianco con tre assi stampate, montanti con le chiusure, sponda dietro."""
    bm, nero = bmesh.new(), bmesh.new()
    y0, y1 = CASS_Y
    zf, zp, zb = CASS_Z
    x, t = CASS_X, 0.028
    kit.scatola(bm, -x + 0.004, x - 0.004, y0, y1, zf + 0.012, zp, smusso=0.008)
    piano = bmesh.new()
    kit.scatola(piano, -x + t, x - t, y0 + t, y1 - t, zp - 0.01, zp + 0.004)
    for k in range(1, 8):                                                                      # giunte fra le tavole
        xx = -x + t + (2 * (x - t)) * k / 8
        kit.scatola(nero, xx - 0.005, xx + 0.005, y0 + t, y1 - t, zp, zp + 0.0055)
    assi = [(zp + 0.030 + i * 0.137, zp + 0.030 + i * 0.137 + 0.112) for i in range(3)]

    def pannello(a, b, fisso, segno, lungo_y):
        """Una sponda fra le quote a e b lungo il bordo; `fisso` = coordinata della faccia fuori, `segno` = verso fuori."""
        def box(u0, u1, v0, v1, z0, z1, sm):
            v0, v1 = sorted((fisso + segno * v0, fisso + segno * v1))
            return kit.scatola(bm, *((v0, v1, u0, u1) if lungo_y else (u0, u1, v0, v1)), z0, z1, smusso=sm)
        box(a, b, -t, -0.008, zp + 0.004, zb, 0.0)
        for z0, z1 in assi:
            box(a + 0.035, b - 0.035, -0.010, 0.0, z0, z1, 0.006)
        for u0, u1, z0, z1 in ((a, b, zp + 0.004, zp + 0.018), (a, b, zb - 0.020, zb), (a, a + 0.024, zp + 0.018, zb - 0.020), (b - 0.024, b, zp + 0.018, zb - 0.020)):
            box(u0, u1, -0.010, 0.004, z0, z1, 0.0)
    tagli = [y0 + 0.055] + [v for p in MONTANTI for v in p] + [y1 - 0.052]
    for s in (1, -1):
        for a, b in zip(tagli[0::2], tagli[1::2]):
            pannello(a + 0.004, b - 0.004, s * x, s, True)
        for a, b in [(y0, y0 + 0.055)] + list(MONTANTI) + [(y1 - 0.052, y1)]:
            kit.scatola(bm, *sorted((s * (x - t - 0.006), s * (x + 0.004))), a, b, zf, zb + 0.004, smusso=0.004)
            m = (a + b) / 2
            kit.scatola(nero, *sorted((s * x, s * (x + 0.018))), m - 0.014, m + 0.014, zb - 0.110, zb - 0.030, smusso=0.004)       # chiusure
            kit.scatola(nero, *sorted((s * x, s * (x + 0.014))), m - 0.022, m + 0.022, zp - 0.055, zp + 0.010, smusso=0.004)       # cerniere
        for p, q in zip(tagli[0::2], tagli[1::2]):
            for u in (p + 0.16, q - 0.16):
                kit.scatola(nero, *sorted((s * (x - 0.004), s * (x + 0.010))), u - 0.018, u + 0.018, zp - 0.045, zp + 0.022, smusso=0.003)
    pannello(-x + 0.034, x - 0.034, y1, 1, False)
    pannello(-x + 0.034, x - 0.034, y0 + 0.030, -1, False)
    for u in (-0.62, 0.0, 0.62):
        kit.scatola(nero, u - 0.022, u + 0.022, y1 - 0.004, y1 + 0.022, zp - 0.050, zp + 0.030, smusso=0.005)
    # sotto: traverse, fanali e portatarga
    for y in (-0.52, 0.17, 0.62, 1.95, 2.42):
        kit.scatola(nero, -x + 0.05, x - 0.05, y - 0.030, y + 0.030, zf - 0.050, zf + 0.014)
    for s in (1, -1):
        for y in (-0.52, 0.17, 0.62, 1.95, 2.42):
            kit.scatola(nero, s * 0.40 - 0.035, s * 0.40 + 0.035, y - 0.035, y + 0.035, 0.695, zf - 0.045)
        kit.scatola(nero, *sorted((s * 0.62, s * 0.92)), 2.475, 2.500, 0.745, zf, smusso=0.004)
        kit.luce_tonda(luci["Taillights"], (s * 0.845, 2.522, 0.815), (0, 1, 0), 0.046, kit.rett_luce("fanale_rosso_tondo"), seg=18, spessore=0.035, bombatura=0.010)
        kit.luce_tonda(luci["Taillights"], (s * 0.725, 2.516, 0.815), (0, 1, 0), 0.036, ARANCIO, seg=16, spessore=0.030, bombatura=0.008)
        # parafanghi dietro: lamierino ad arco sotto il pianale
        g = []
        for a in np.linspace(math.radians(12), math.radians(168), 15):
            g.append([nero.verts.new((s * xx, Y_POST + rr * math.cos(a), MOZZO + rr * math.sin(a))) for xx, rr in ((0.50, 0.485), (0.50, 0.497), (0.965, 0.497), (0.978, 0.484), (0.965, 0.478), (0.955, 0.485))])
        n0 = len(nero.faces)
        for a, b in zip(g, g[1:]):
            for i in range(6):
                nero.faces.new((a[i], b[i], b[(i + 1) % 6], a[(i + 1) % 6]))
        nero.faces.new(g[0])
        nero.faces.new(g[-1][::-1])
        nero.faces.ensure_lookup_table()
        bmesh.ops.recalc_face_normals(nero, faces=nero.faces[n0:])
    kit.scatola(nero, -0.27, 0.27, 2.486, 2.500, 0.700, 0.90)
    bm.normal_update()
    kit.uv_scatola(bm, bm.faces)
    kit.liscia(off.oggetto("Body_Bed", bm, off.m("corpo")), 30)
    kit.uv_punto(nero, nero.faces)
    kit.liscia(off.oggetto("Body_Bed_Trim", nero, off.m("fessura")), 40)
    kit.uv_punto(piano, piano.faces, kit.UV_PLASTICA)
    off.oggetto("Body_Bed_Floor", piano, off.m("sotto"))


def telaio(off):
    """Longheroni, assali, balestre, motore, trasmissione, marmitta, serbatoio e cassetta degli attrezzi."""
    bm = bmesh.new()
    for s in (1, -1):
        kit.scatola(bm, s * 0.40 - 0.032, s * 0.40 + 0.032, -2.08, 2.46, 0.560, 0.700)
        for y, zz in ((Y_ANT, 0.40), (Y_POST, 0.44)):                             # balestre: tre foglie, i capi salgono al telaio
            for k, l in enumerate((0.52, 0.36, 0.20)):
                pts = [(y - l, zz + 0.10 * (l / 0.52) ** 2 - 0.016 * k), (y, zz - 0.016 * k), (y + l, zz + 0.10 * (l / 0.52) ** 2 - 0.016 * k)]
                for a, b in zip(pts, pts[1:]):
                    kit.tubo(bm, (s * 0.40, *a), (s * 0.40, *b), 0.016, seg=4)
            for e in (-0.52, 0.52):
                kit.tubo(bm, (s * 0.40, y + e, zz + 0.09), (s * 0.40, y + e, 0.58), 0.018, seg=5)
    for y in (-1.95, -0.60, 0.30, 0.95, 1.70, 2.40):
        kit.scatola(bm, -0.38, 0.38, y - 0.035, y + 0.035, 0.575, 0.685)
    kit.tubo(bm, (-0.70, Y_ANT, 0.36), (0.70, Y_ANT, 0.36), 0.042, seg=8)
    kit.tubo(bm, (-0.60, Y_POST, MOZZO), (0.60, Y_POST, MOZZO), 0.062, seg=8)
    kit.unisci(bm, kit.loft([giro((0.0, Y_POST + a, MOZZO), (0, 1, 0), r, 12) for a, r in ((-0.20, 0.05), (-0.13, 0.12), (0.0, 0.155), (0.11, 0.13), (0.16, 0.06))]))
    kit.scatola(bm, -0.24, 0.24, -1.95, -1.05, 0.40, 0.72, smusso=0.05)                 # coppa del motore
    kit.scatola(bm, -0.14, 0.14, -1.05, -0.62, 0.45, 0.72, smusso=0.04)
    kit.tubo(bm, (0, -0.62, 0.56), (0, Y_POST - 0.20, MOZZO), 0.036, seg=8)
    kit.tubo(bm, (-0.20, -1.10, 0.48), (-0.24, -0.45, 0.47), 0.026, seg=7)              # scarico
    kit.tubo(bm, (-0.24, -0.45, 0.47), (-0.24, 0.35, 0.47), 0.075, seg=10)
    kit.tubo(bm, (-0.24, 0.35, 0.47), (-0.58, 0.78, 0.40), 0.026, seg=7)
    kit.tubo(bm, (-0.58, 0.78, 0.40), (-0.93, 0.80, 0.37), 0.026, seg=7)
    # serbatoio a sinistra (fianco del depliant), cassetta a destra
    se = [(0.60, 0.50), (0.63, 0.475), (0.89, 0.475), (0.925, 0.51), (0.925, 0.675), (0.89, 0.71), (0.63, 0.71), (0.60, 0.685)]
    kit.unisci(bm, kit.loft([[(x, y, z) for x, z in se] for y in (-0.275, 0.560)]))
    for y in (-0.10, 0.385):
        kit.unisci(bm, kit.loft([[(0.762 + (x - 0.762) * 1.03, yy, 0.592 + (z - 0.592) * 1.04) for x, z in se] for yy in (y - 0.022, y + 0.022)]))
        for s in (1, -1):
            kit.scatola(bm, *sorted((s * 0.42, s * 0.64)), y - 0.025, y + 0.025, 0.60, 0.66)
    kit.tubo(bm, (0.80, -0.19, 0.70), (0.80, -0.19, 0.745), 0.040, seg=10)
    kit.scatola(bm, -0.925, -0.60, -0.275, 0.420, 0.475, 0.700, smusso=0.012)
    kit.scatola(bm, -0.932, -0.92, -0.245, 0.390, 0.500, 0.675)
    kit.scatola(bm, -0.62, 0.62, -2.06, -0.66, 0.672, 0.690)                              # fondo della cabina
    kit.tubo(bm, (0, 2.46, 0.63), (0, 2.56, 0.63), 0.026, seg=8)                         # gancio
    kit.scatola(bm, -0.38, 0.38, 2.42, 2.48, 0.570, 0.690)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit.uv_punto(bm, bm.faces, kit.UV_SOTTO)
    kit.liscia(off.oggetto("Bottom", bm, off.m("sotto")), 40)


def interni(off):
    """Cofano del motore in mezzo, due sedili, plancia sotto il parabrezza, volante grande quasi piatto, leva."""
    bm = bmesh.new()
    kit.scatola(bm, -0.585, 0.585, -2.02, -0.665, 0.703, 0.715)
    for s in (1, -1):                                                                      # accanto alle ruote il pavimento si ferma
        kit.prisma(bm, [(s * 0.585, -1.99), (s * 0.72, -1.95), (s * 0.79, -1.80), (s * 0.79, -1.71), (s * 0.585, -1.71)], 2, 0.703, 0.715)
        kit.scatola(bm, *sorted((s * 0.585, s * 0.90)), -0.775, -0.665, 0.703, 0.715)
    co = [(-0.34, 0.71), (-0.32, 1.02), (-0.25, 1.10), (0.25, 1.10), (0.32, 1.02), (0.34, 0.71)]
    kit.unisci(bm, kit.loft([[(x * k, y, 0.71 + (z - 0.71) * k2) for x, z in co] for y, k, k2 in ((-2.05, 1.0, 1.12), (-1.40, 1.0, 1.05), (-1.02, 0.95, 0.96), (-0.94, 0.80, 0.80))]))
    for s in (1, -1):
        a, b = sorted((s * 0.385, s * 0.850))
        kit.prisma(bm, [(-1.27, 0.985), (-0.82, 0.955), (-0.80, 1.06), (-1.27, 1.115)], 0, a, b)
        kit.prisma(bm, [(-1.20, 0.71), (-0.84, 0.71), (-0.84, 0.96), (-1.20, 0.98)], 0, a + 0.04, b - 0.04)
        kit.prisma(bm, [(-0.87, 1.05), (-0.76, 1.05), (-0.69, 1.545), (-0.765, 1.560)], 0, a, b)
    kit.prisma(bm, [(-1.97, 1.24), (-1.86, 1.20), (-1.84, 1.41), (-1.89, 1.455), (-1.97, 1.465)], 0, -0.66, 0.66)
    kit.prisma(bm, [(-1.93, 1.10), (-1.74, 1.13), (-1.80, 1.41), (-1.93, 1.45)], 0, 0.24, 0.65)          # strumenti
    ce, n = Vector((0.50, -1.545, 1.375)), Vector((0.0, 0.42, 0.91)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    g = [ce + (u * math.cos(t) + w * math.sin(t)) * 0.225 for t in np.linspace(0, 2 * math.pi, 19)]
    for p, q in zip(g, g[1:]):
        kit.tubo(bm, p, q, 0.0125, seg=5)
    for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        kit.tubo(bm, ce - n * 0.03, ce + (u * math.cos(t) + w * math.sin(t)) * 0.225, 0.012, seg=5)
    kit.disco(bm, ce - n * 0.01, n, 0.050, seg=12, spessore=0.05)
    kit.tubo(bm, ce, (0.50, -1.86, 0.72), 0.024, seg=7)
    kit.tubo(bm, (0.30, -1.55, 1.00), (0.33, -1.42, 1.30), 0.011, seg=6)
    kit.disco(bm, (0.33, -1.42, 1.31), (0, 0.4, 0.9), 0.022, seg=8, spessore=0.03)
    kit.scatola(bm, -0.86, 0.86, -0.665, -0.650, 0.71, 1.66)                                # parete dietro, sotto i lunotti
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def ruote(off):
    for nome, x, y, cerchio, larga in (("Wheel_FL", 0.835, Y_ANT, "Wheel_Heavy_Dually_Front", 0.21), ("Wheel_FR", -0.835, Y_ANT, "Wheel_Heavy_Dually_Front", 0.21),
                                       ("Wheel_RL", 0.740, Y_POST, "Wheel_Heavy_Dually_Rear", 0.44), ("Wheel_RR", -0.740, Y_POST, "Wheel_Heavy_Dually_Rear", 0.44)):
        off.ruota(nome, (x, y, R), R, larga, cerchio=cerchio, fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("omm_gattino")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = lamiera()
    ap = Appoggio(bm.copy())                 # la lamiera senza tagli: ci si appoggiano fari, fili e cornici
    bm, vasche = kit.passaruota(bm, ARCO, x_fuori=0.94)
    vasche.free()
    bm.normal_update()
    dentro = [f for f in bm.faces if abs(f.normal.x) < 0.5 and any(math.hypot(c(f).y - y, c(f).z - z) < r + 0.002 for y, z, r, _ in ARCO)]
    for f in list(kit.facce_passaruota(bm, ARCO)) + dentro + [f for f in bm.faces if f.normal.z < -0.9 and c(f).z < 0.70]:
        f.material_index = NERO
    finestre(off, bm)
    griglia(bm, ap)
    prima = sum(len(f.verts) - 2 for f in bm.faces)
    # il montante dietro la porta resta fitto: se si appiattisce, dallo sportello affiora la cornice che ci sta dietro
    fitte = {e for f in bm.faces if abs(f.normal.x) > 0.5 and c(f).z > 0.95 and -1.16 < c(f).y < -0.98 for e in f.edges}
    vv = {v for e in fitte for v in e.verts}
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=[v for v in bm.verts if v not in vv],
                             edges=[e for e in bm.edges if e not in fitte], delimit={"MATERIAL"})
    print("[gattino] cabina:", prima, "triangoli, alleggerita", sum(len(f.verts) - 2 for f in bm.faces))
    fili(ap)
    fari(ap, luci)
    parafanghi(ap)
    para = bmesh.new()
    paraurti(ap, para)
    specchi = accessori(ap)
    cassone(off, luci)
    ap.tinta.normal_update()
    kit.unisci(bm, ap.tinta, 0)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura")), 34, pesata=True)
    for nome, b, m, uv in (("Body_Seams", ap.nero, "fessura", None), ("Body_Plastics", ap.plastica, "sotto", kit.UV_PLASTICA), ("Bumper_Front", para, "sotto", kit.UV_PLASTICA), ("Body_Chrome", ap.cromo, "cromo", None)):
        b.normal_update()
        if m == "cromo":
            kit.unisci(b, specchi, 0)
            kit.uv_scatola(b, b.faces)
        else:
            kit.uv_punto(b, b.faces, *([uv] if uv else []))
        kit.liscia(off.oggetto(nome, b, off.m(m)), 40)
    ruote(off)
    interni(off)
    telaio(off)
    yp = PARAURTI[0][1] + 0.012
    kit.prisma(luci["Numberplate_Front"], [(yp - 0.006, 0.566), (yp + 0.006, 0.566), (yp + 0.006, 0.662), (yp - 0.006, 0.662)], 0, -0.23, 0.23)
    kit.prisma(luci["Numberplate_Rear"], [(2.498, 0.745), (2.508, 0.745), (2.508, 0.865), (2.498, 0.865)], 0, -0.26, 0.26)
    for nome, bl in luci.items():
        bl.normal_update()
        off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    for o in off.pezzi:
        if not o.name.startswith("Wheel"):
            o.data.transform(Matrix.Translation((0, 0, -GIU)))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
