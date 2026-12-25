"""Sportelli apribili dei veicoli scaricati (e di quelli dell'officina): tagliati sulla fessura vera, con lo spessore.

Lo chiama `veicoli_esterni.py` per ogni voce che ha una linea in `Modelli/sportelli.json`. Un modello della serie ha
la carrozzeria in un pezzo solo e fatta di sola pelle, senza spessore. Per ogni lato qui si fa:

- il taglio lungo la `linea`: il giro dello sportello visto di fianco, punti (y, z) in metri nel modello finito, letti
  sulla fessura vera del modello (`Tools/linea_sportelli.py`). Si taglia solo la pelle, mai oltre 10 cm in dentro;
- lo sportello: pelle, bordo spesso tutto attorno, pannello interno con bracciolo e tasca, cornice del finestrino
  doppia, specchietto e maniglia che lo seguono interi;
- la scocca: la battuta (le pareti del vano), la guarnizione nera, e dentro la fodera dell'abitacolo, il pavimento e
  la paratia dove il modello non li ha: Unity non disegna il retro delle facce, e senza si vede attraverso;
- la cerniera: sullo spigolo davanti, 2 cm sotto la lamiera e 2 cm dietro la fessura. Aprendosi il bordo entra appena
  dietro al parafango, come nelle auto vere, e non resta il buco a cuneo.

Coordinate: muso verso -Y, sinistra = +X. Qui dentro si lavora con x = distanza dal centro (sempre positiva) e la si
rimette sul lato giusto alla fine.
"""
import json
import math
import os
import re

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

QUI = os.path.dirname(os.path.abspath(__file__))
PROFONDO = 0.10          # quanto in dentro, dalla pelle, una faccia è ancora dello sportello
PROFONDO_SU = 0.055      # lo stesso accanto al finestrino: più in dentro ci sono rollbar, parasole, maniglie
SPESSO_SU = 0.030        # spessore della cornice del finestrino
SPESSO_GIU = 0.055       # spessore minimo sotto il vetro
PELLE = ("Scocca", "DettagliScocca")


def carica():
    with open(os.path.join(QUI, "sportelli.json"), encoding="utf-8") as f:
        return json.load(f)["veicoli"]


# ---------------------------------------------------------------- piano del fianco (y, z)

def _dentro(p, poli):
    y, z, s = p[0], p[1], False
    j = len(poli) - 1
    for i in range(len(poli)):
        (yi, zi), (yj, zj) = poli[i], poli[j]
        if (zi > z) != (zj > z) and y < (yj - yi) * (z - zi) / (zj - zi) + yi:
            s = not s
        j = i
    return s


def _distanza(p, poli):
    P, A = np.array(p, float), np.array(poli, float)
    B = np.roll(A, -1, axis=0)
    d = B - A
    t = np.clip(((P - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    return float(np.hypot(*(A + d * t[:, None] - P).T).min())


def _antiorario(L):
    a = sum(L[i - 1][0] * L[i][1] - L[i][0] * L[i - 1][1] for i in range(len(L)))
    return L if a > 0 else L[::-1]


def _verso_dentro(L):
    """Per ogni punto della linea (antioraria) lo spostamento unitario verso l'interno, allungato negli spigoli."""
    out = []
    n = len(L)
    for i in range(n):
        k = 1
        a = np.array(L[i]) - np.array(L[i - k])
        while np.hypot(*a) < 1e-6 and k < n:
            k += 1
            a = np.array(L[i]) - np.array(L[i - k])
        k = 1
        b = np.array(L[(i + k) % n]) - np.array(L[i])
        while np.hypot(*b) < 1e-6 and k < n:
            k += 1
            b = np.array(L[(i + k) % n]) - np.array(L[i])
        a, b = a / np.hypot(*a), b / np.hypot(*b)
        na, nb = np.array((-a[1], a[0])), np.array((-b[1], b[0]))
        m = na + nb
        m = m / max(np.hypot(*m), 1e-6)
        out.append(m / max(float(m @ na), 0.55))
    return out


def _ritaglia_segmento(a, b, tri):
    """Il tratto di segmento a-b dentro al triangolo antiorario `tri` (None se resta fuori)."""
    t0, t1 = 0.0, 1.0
    d = b - a
    for i in range(3):
        p, q = tri[i], tri[(i + 1) % 3]
        e = q - p
        num = e[0] * (a[1] - p[1]) - e[1] * (a[0] - p[0])
        den = e[0] * d[1] - e[1] * d[0]
        if abs(den) < 1e-14:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    return None if t1 - t0 < 1e-7 else (a + d * t0, a + d * t1)


# ---------------------------------------------------------------- pelle: lettura, taglio, scrittura

def normale_buona(n, faccia):
    """La normale di un angolo, o quella della faccia se è rotta: sulle facce larghe un capello Blender ogni tanto
    ne restituisce una a caso (numeri enormi, NaN), e la fodera che ci si appoggia finirebbe a chilometri."""
    return n.copy() if 0.5 < n.length < 1.5 else faccia.copy()


class Pezzo:
    """Le facce di un oggetto come liste: punti, uv, normali, materiale. Il taglio aggiunge e toglie facce."""

    def __init__(self, o):
        self.o = o
        me = o.data
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix()
        co = [v.co.copy() for v in me.vertices]
        uvl = me.uv_layers.active
        nor = me.corner_normals
        self.mats = list(me.materials)
        self.facce = []
        for p in me.polygons:
            li = list(p.loop_indices)
            self.facce.append(([co[i] for i in p.vertices],
                               [uvl.data[i].uv.copy() for i in li] if uvl else [Vector((0, 0))] * len(li),
                               [normale_buona(nor[i].vector, p.normal) for i in li], p.material_index, p.normal.copy(), p.use_smooth))
        self._isole()

    def _isole(self):
        padre = {}

        def capo(a):
            while padre[a] != a:
                padre[a] = padre[padre[a]]
                a = padre[a]
            return a
        chiavi = []
        for f in self.facce:
            k = [tuple(round(c, 4) for c in v) for v in f[0]]
            for a in k:
                padre.setdefault(a, a)
            for a in k[1:]:
                ra, rb = capo(k[0]), capo(a)
                if ra != rb:
                    padre[rb] = ra
            chiavi.append(k[0])
        nomi = {}
        self.isola = [nomi.setdefault(capo(k), len(nomi)) for k in chiavi]
        self.box = np.zeros((len(nomi), 2, 3))
        self.box[:, 0] = 9
        self.box[:, 1] = -9
        for f, i in zip(self.facce, self.isola):
            for v in f[0]:
                self.box[i, 0] = np.minimum(self.box[i, 0], v)
                self.box[i, 1] = np.maximum(self.box[i, 1], v)

    def scrivi(self):
        _maglia(self.o.data, self.facce, self.mats)


def _filo(co):
    """Faccia larga meno di 0,05 mm: resto di arrotondamento del taglio. Ha la normale a caso e macchia le vicine."""
    lung = max((co[i - 1] - co[i]).length for i in range(len(co)))
    area = sum(((co[i] - co[0]).cross(co[i + 1] - co[0]) for i in range(1, len(co) - 1)), Vector()).length
    return area < 5e-5 * lung


def _maglia(me, facce, mats):
    """Riscrive la mesh `me` con queste facce, tenendo normali e uv (le facce nuove hanno la normale piatta).
    I materiali restano solo quelli usati e uno per tipo: con i doppioni l'FBX sbaglia gli indici."""
    usati, posto = [], {}
    for f in facce:
        if f[3] not in posto:
            if mats[f[3]] not in usati:
                usati.append(mats[f[3]])
            posto[f[3]] = usati.index(mats[f[3]])
    facce = [(*f[:3], posto[f[3]], *f[4:]) for f in facce if not _filo(f[0])]
    mats = usati
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    nor, vv = [], {}
    for co, uv, nn, mi, n, liscia in facce:
        vs = []
        for v in co:
            k = (round(v.x, 5), round(v.y, 5), round(v.z, 5))
            if k not in vv:
                vv[k] = bm.verts.new(v)
            vs.append(vv[k])
        if len(set(vs)) < 3:
            continue
        try:
            f = bm.faces.new(vs)
        except ValueError:                              # due facce sugli stessi punti (fronte e retro): vertici nuovi
            f = bm.faces.new([bm.verts.new(v) for v in co]) if len(set(vs)) == len(vs) else None
            if f is None:
                continue
        f.material_index, f.smooth = mi, True
        for l, u in zip(f.loops, uv):
            l[uvl].uv = u
        nor += [Vector(x) for x in (nn or [n] * len(co))]
    nomi_uv = [u.name for u in me.uv_layers]
    me.materials.clear()                                # prima della geometria: clear azzera gli indici delle facce
    for m in mats:
        me.materials.append(m)
    bm.to_mesh(me)
    bm.free()
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(next(u for u in me.uv_layers if u.name != "UVMap"))
    if nomi_uv:
        me.uv_layers[0].name = nomi_uv[0]
    me.normals_split_custom_set([n.normalized() if n.length > 1e-6 else Vector((0, 0, 1)) for n in nor])
    me.update()


def _taglia_faccia(f, linea, lati):
    """Divide una faccia lungo i `lati` della linea che la attraversano: ritorna i pezzi (triangoli)."""
    co, uv, nn, mi, n, liscia = f
    pezzi = []
    for k in range(1, len(co) - 1):
        T = (0, k, k + 1)
        P3, U, N = [co[i] for i in T], [uv[i] for i in T], [nn[i] for i in T]
        P = [np.array((p.y, p.z)) for p in P3]
        area = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0])
        a3 = (P3[1] - P3[0]).cross(P3[2] - P3[0]).length
        if a3 < 1e-10:
            continue
        if abs(area) > 0.03 * a3:                       # si vede di fianco: taglio disegnato nel piano (y, z)
            giro = P if area > 0 else [P[0], P[2], P[1]]
            punti, spigoli = [Vector(p) for p in P], [(0, 1), (1, 2), (2, 0)]
            for a, b in lati:
                s = _ritaglia_segmento(a, b, giro)
                if s is not None:
                    spigoli.append((len(punti), len(punti) + 1))
                    punti += [Vector(s[0]), Vector(s[1])]
            if len(punti) == 3:
                pezzi.append((P3, U, N, mi, n, liscia))
                continue
            v2, _, tri = delaunay_2d_cdt(punti, spigoli, [], 0, 1e-6)[:3]
            bar = []
            for q in v2:
                w1 = ((q[0] - P[0][0]) * (P[2][1] - P[0][1]) - (q[1] - P[0][1]) * (P[2][0] - P[0][0])) / area
                w2 = ((P[1][0] - P[0][0]) * (q[1] - P[0][1]) - (P[1][1] - P[0][1]) * (q[0] - P[0][0])) / area
                bar.append((1 - w1 - w2, w1, w2))
            for t in tri:
                q = [v2[i] for i in t]
                a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
                if abs(a) < 1e-9:
                    continue
                t = list(t) if (a > 0) == (area > 0) else [t[0], t[2], t[1]]
                mescola = lambda V: [V[0] * bar[i][0] + V[1] * bar[i][1] + V[2] * bar[i][2] for i in t]
                pezzi.append((mescola(P3), mescola(U), mescola(N), mi, n, liscia))
        else:                                           # di taglio (sopra dei listelli, solchi): piani uno alla volta
            resto = [(P3, U, N)]
            c = np.mean(P, axis=0)
            for a, b in lati:
                no = np.array((-(b - a)[1], (b - a)[0]))
                lung = np.hypot(*no)
                if lung < 1e-6:
                    continue
                no = no / lung
                d = [float((p - a) @ no) for p in P]
                if min(d) > -1e-5 or max(d) < 1e-5:
                    continue
                i0, i1 = int(np.argmin(d)), int(np.argmax(d))
                q = P[i0] + (P[i1] - P[i0]) * (-d[i0] / (d[i1] - d[i0]))
                if not -0.002 < float((q - a) @ (b - a)) / lung < lung + 0.002:
                    continue
                nuovi = []
                for g in resto:
                    nuovi += _dividi(g, a, no)
                resto = nuovi
            pezzi += [(g[0], g[1], g[2], mi, n, liscia) for g in resto]
    return pezzi


def _dividi(g, a, no):
    P3, U, N = g
    d = [float((np.array((p.y, p.z)) - a) @ no) for p in P3]
    out = []
    for s in (1, -1):
        A = []
        for i in range(len(P3)):
            j = (i + 1) % len(P3)
            if d[i] * s >= -1e-7:
                A.append((P3[i], U[i], N[i]))
            if (d[i] * s > 1e-7 and d[j] * s < -1e-7) or (d[i] * s < -1e-7 and d[j] * s > 1e-7):
                t = d[i] / (d[i] - d[j])
                A.append(tuple(V[i] + (V[j] - V[i]) * t for V in (P3, U, N)))
        if len(A) >= 3:
            out.append(tuple(list(x) for x in zip(*A)))
    return out


def _bvh(facce):
    vs, fs = [], []
    for f in facce:
        fs.append(list(range(len(vs), len(vs) + len(f[0]))))
        vs += f[0]
    return BVHTree.FromPolygons(vs, fs) if fs else None


# ---------------------------------------------------------------- uno sportello

class Sportello:
    def __init__(self, i, voce, dati, finali, pezzi, materiale):
        self.i, self.lato = i, (1 if i == 0 else -1)
        self.L = _antiorario([tuple(p) for p in dati["linea"]])
        self.dati, self.voce, self.finali, self.pezzi = dati, voce, finali, pezzi
        self.materiale = materiale
        self.nuove, self.battuta = [], []                # facce generate: sportello e scocca
        self.mats = []

    # -- misure
    def prepara(self):
        L = self.L
        ys, zs = [p[0] for p in L], [p[1] for p in L]
        self.y0, self.y1, self.z0, self.z1 = min(ys), max(ys), min(zs), max(zs)
        self._vetro()
        lato = self.lato
        pelle = [f for p in self.pezzi.values() for f in p.facce]
        t = _bvh(pelle + self.vetro_facce)
        righe, mezze = [], []
        for z in np.arange(self.z0 + 0.01, self.z1, 0.02):
            xs = []
            for y in np.arange(self.y0 + 0.02, self.y1, 0.03):
                if _dentro((y, z), L):
                    h = t.ray_cast(Vector((lato * 3, y, z)), Vector((-lato, 0, 0)))[0]
                    if h is not None and h.x * lato > 0.3:
                        xs.append(h.x * lato)
            if len(xs) > 2:
                righe.append(z)
                mezze.append(float(np.median(xs)))
        self.riga = lambda z: float(np.interp(z, righe, mezze))
        # accessori: isole piccole che sporgono dalla pelle (specchietto, maniglie, cerniere dei furgoni): mai a metà
        self.accessori = {}
        scatola = self.dati.get("specchietto")                # specchietto fuso con la pelle: si stacca con una scatola
        if scatola:
            for nome, p in self.pezzi.items():
                nuova = len(p.box)
                presi = [j for j, f in enumerate(p.facce) if self._in_scatola(f, scatola)]
                if presi:
                    V = np.array([v[:] for j in presi for v in p.facce[j][0]])
                    p.box = np.concatenate([p.box, [[V.min(0), V.max(0)]]])
                    for j in presi:
                        p.isola[j] = nuova
                    self.accessori[(nome, nuova)] = None
        for nome, p in self.pezzi.items():
            sporge = [-9.0] * len(p.box)                      # quanto ogni isola esce dalla pelle, alla sua quota
            for f, k in zip(p.facce, p.isola):
                if max(p.box[k][1] - p.box[k][0]) < 0.85:
                    sporge[k] = max(sporge[k], max(v.x * lato - self.riga(v.z) for v in f[0]))
            for k in range(len(p.box)):
                (a, b), (dx, dy, dz) = p.box[k], p.box[k][1] - p.box[k][0]
                c = (a + b) / 2
                if c[0] * lato < 0.3 or dy > 0.5 or dz > 0.85 or c[1] < self.y0 - 0.4 or c[1] > self.y1 + 0.3:
                    continue
                if sporge[k] > 0.035 and max(dy, dz) > 0.02 and a[2] > self.z0:
                    self.accessori[(nome, k)] = None
        voti = {}
        largo = self.dati.get("raccogli", 0.03)
        for nome, p in self.pezzi.items():
            for f, k in zip(p.facce, p.isola):
                if (nome, k) in self.accessori:
                    c = sum(f[0], Vector()) / len(f[0])
                    s = _dentro((c.y, c.z), L) or _distanza((c.y, c.z), L) < largo
                    v = voti.setdefault((nome, k), [0, 0])
                    v[0 if s else 1] += 1
        # i pezzi dello stesso specchietto (guscio, vetrino, braccio) si toccano: decidono insieme
        gruppi = [[k] for k in voti]
        unito = True
        while unito:
            unito = False
            for a in range(len(gruppi)):
                for b in range(a + 1, len(gruppi)):
                    if any(self._vicini(x, y) for x in gruppi[a] for y in gruppi[b]):
                        gruppi[a] += gruppi.pop(b)
                        unito = True
                        break
                if unito:
                    break
        for g in gruppi:
            si, no = sum(voti[k][0] for k in g), sum(voti[k][1] for k in g)
            for k in g:
                self.accessori[k] = si >= no or bool(scatola and k[1] == len(self.pezzi[k[0]].box) - 1)
                a, b = self.pezzi[k[0]].box[k[1]]
                if b[1] > self.y1 - 0.08 and b[2] - a[2] > 3 * (b[1] - a[1]):       # listello del montante posteriore
                    self.accessori[k] = False
        if self.dati.get("traverse") == "scocca":             # pezzi da un fianco all'altro (cornice del parabrezza): interi sulla scocca
            for nome, p in self.pezzi.items():
                for k, (a, b) in enumerate(p.box):
                    if a[0] < -0.3 and b[0] > 0.3 and max(b - a) < 1.7:
                        self.accessori[(nome, k)] = False
        self.skin = _bvh([f for n, p in self.pezzi.items() for f, k in zip(p.facce, p.isola)
                          if (n, k) not in self.accessori] + self.vetro_facce)
        # piano del pannello interno: dentro alla pelle di almeno 5,5 cm a ogni quota
        z_a, z_b = self.z0 + 0.03, max(self.cintura(self.y0), self.cintura(self.y1), self.z0 + 0.2)
        quote, xm, ym = [], [], (self.y0 + self.y1) / 2
        fasce = [[(y, z, self.pelle_x(self.skin, y, z)[0]) for y in np.arange(self.y0 + 0.03, self.y1, 0.05)
                  if _dentro((y, z), L)] for z in np.linspace(z_a, z_b, 12)]
        fasce = [[p for p in r if p[2] is not None] for r in fasce]
        pend = [np.polyfit([p[0] for p in r], [p[2] for p in r], 1)[0] for r in fasce if len(r) > 5]
        k = float(np.median(pend)) if pend else 0.0           # muso che si stringe (furgone 588): il pannello lo segue
        self.obliquo = k if abs(k) > 0.1 else 0.0
        for r in fasce:
            if r:
                z, xs = r[0][1], [x - self.obliquo * (y - ym) for y, _, x in r]
                quote.append(z)
                xm.append(float(np.percentile(xs, 12)))
        quote, xm = np.array(quote), np.array(xm) - SPESSO_GIU
        a = (xm[-1] - xm[0]) / max(quote[-1] - quote[0], 1e-3)
        a = max(min(a, 0.35), -0.35)
        b = float((xm - a * quote).min())
        self.piano = lambda z, y=ym: a * z + b + self.obliquo * (y - ym)

    def _in_scatola(self, f, s):
        c = sum(f[0], Vector()) / len(f[0])
        return c.x * self.lato > s["x"] and s["y"][0] < c.y < s["y"][1] and s["z"][0] < c.z < s["z"][1]

    def _vicini(self, a, b, m=0.015):
        A, B = self.pezzi[a[0]].box[a[1]], self.pezzi[b[0]].box[b[1]]
        return bool(np.all(A[0] - m < B[1]) and np.all(B[0] - m < A[1]))

    def _vetro(self):
        """Il vetro dello sportello: le lastre dentro alla linea, da questo lato (anche il deflettore, che in certi
        modelli è finito nel pezzo dei fari)."""
        self.vetro_facce, self.vetro_mats = [], []
        if self.dati.get("scoperta"):                         # auto aperta: niente finestrino, la cintura sta appena sotto il filo della porta
            (ya, za), (yb, zb) = self.dati["cintura"]
            m = (zb - za) / (yb - ya)
            self.cintura = lambda y: za + m * (y - ya)
            self.VG = np.array([(y, self.cintura(y), self._x_filo(y)) for y in np.linspace(self.y0, self.y1, 9)])
            self.x_vetro = lambda y, z: self._x_filo(y) - 0.030
            return
        for o in [o for o in self.finali if o.type == "MESH" and o.parent is None and o.name not in PELLE
                  and not re.match("Interni|Porta|Ruota|Targhe", o.name)
                  and any(m and m.name.startswith("vetro") for m in o.data.materials)]:
            p = Pezzo(o)
            resta, mio = [], []
            altrove = not o.name.startswith("Vetro_Lato")     # lì si guarda faccia per faccia
            for f, k in zip(p.facce, p.isola):
                c = sum(f[0], Vector()) / len(f[0]) if altrove else p.box[k].mean(axis=0)
                si = c[0] * self.lato > 0.2 and _dentro((c[1], c[2]), self.L) and (
                    not altrove or abs(f[4].x) > 0.6 and p.mats[f[3]].name.startswith("vetro"))
                (mio if si else resta).append(f)
            if not mio:
                continue
            base = len(self.vetro_mats)
            self.vetro_mats += p.mats
            self.vetro_facce += [(*f[:3], f[3] + base, *f[4:]) for f in mio]
            if resta:
                _maglia(o.data, resta, p.mats)
            else:
                self.finali.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)
        V = [v for f in self.vetro_facce for v in f[0]]
        if not V:
            raise RuntimeError(f"{self.voce['id']}: nessun vetro nella linea dello sportello {self.i}")
        P = np.array([(v.y, v.z, v.x * self.lato) for v in V])
        self.VG = P
        # linea di cintura: la retta sotto il vetro (per tutto il finestrino il vetro le sta sopra), 6 mm più su
        lo = []
        for a in np.linspace(P[:, 0].min(), P[:, 0].max(), 12)[:-1]:
            b = a + (P[:, 0].max() - P[:, 0].min()) / 11
            s = P[(P[:, 0] >= a - 1e-6) & (P[:, 0] <= b + 1e-6)]
            if len(s):
                lo.append(s[s[:, 1].argmin()][:2])
        lo = np.array(lo)
        basso = lo[lo[:, 1] < P[:, 1].min() + 0.35 * (P[:, 1].max() - P[:, 1].min())]
        m = np.polyfit(basso[:, 0], basso[:, 1], 1)[0] if len(basso) > 1 and np.ptp(basso[:, 0]) > 0.2 else 0.0
        q = float((P[:, 1] - m * P[:, 0]).min()) + 0.006
        q = min(q + 0.03, max(q, float(np.percentile(lo[:, 1] - m * lo[:, 0], 75)) + 0.004))   # filo basso un po' curvo
        if self.dati.get("cintura"):
            m, q = 0.0, self.dati["cintura"]
        self.cintura = lambda y: m * y + q
        lastra = _bvh(self.vetro_facce)

        def x_vetro(y, z):
            for dz in (0.004, 0.012, 0.02, 0.03, 0.045, 0.07):
                h = lastra.ray_cast(Vector((self.lato * 3, y, z + dz)), Vector((-self.lato, 0, 0)))[0]
                if h is not None:
                    return h.x * self.lato
            return float(P[np.argsort(np.hypot(P[:, 0] - y, P[:, 1] - z))[:2], 2].mean())
        self.x_vetro = x_vetro

    def _x_filo(self, y):
        """Auto scoperta: la x della pelle sul filo alto della porta."""
        self._tutto = getattr(self, "_tutto", None) or _bvh([f for p in self.pezzi.values() for f in p.facce])
        h = self._tutto.ray_cast(Vector((self.lato * 3, y, self.cintura(y))), Vector((-self.lato, 0, 0)))[0]
        return h.x * self.lato if h is not None else 0.6

    def pelle_x(self, albero, y, z):
        h, n, j, _ = albero.ray_cast(Vector((self.lato * 3, y, z)), Vector((-self.lato, 0, 0)))
        while h is not None and h.x * self.lato > self.riga(z) + 0.2:
            h, n, j, _ = albero.ray_cast(h - Vector((self.lato * 1e-4, 0, 0)), Vector((-self.lato, 0, 0)))
        if h is None or h.x * self.lato < self.riga(z) - 0.22:
            return None, None
        return h.x * self.lato, j

    def rivestimento(self, f, c):
        """Auto scoperta: la fodera della vasca davanti alla porta (guarda verso il centro), fino al filo, la toglie il pannello."""
        ap = self.dati.get("scoperta")
        if not ap or f[4].x * self.lato > -0.2 or c.x * self.lato < self.piano(c.z, c.y) - 0.13:
            return False
        return _dentro((c.y, c.z), self.L) or ap[0] < c.y < ap[1] and self.cintura(c.y) < c.z < self.z1 + 0.02

    # -- taglio
    def _mia(self, f):
        """Di chi è una faccia: 1 sportello, 0 scocca, -1 da togliere (nel vano, dove ora c'è lo spessore)."""
        c = sum(f[0], Vector()) / len(f[0])
        if not _dentro((c.y, c.z), self.L):
            ap = self.dati.get("scoperta")                    # il filo della porta è curvo: le schegge rimaste sopra la linea vanno con lei
            su = ap and ap[0] < c.y < ap[1] and self.cintura(c.y) < c.z < self.z1 + 0.02 and c.x * self.lato > self._x_filo(c.y) - 0.08
            return 1 if su else 0
        x = self.pelle_x(self.skin, c.y, c.z)[0]
        sotto = c.z < self.cintura(c.y)
        su = self.dati.get("profondo_su")                     # montante sottile: più in dentro di così è già la cornice del parabrezza
        if su and x is not None and not sotto and c.x * self.lato < x - su:
            return 0
        if x is not None and c.x * self.lato < x - (0.035 if sotto else 0.022) and _distanza((c.y, c.z), self.L) < 0.07:
            return -1 if c.x * self.lato > x - PROFONDO else 0       # pareti del solco: ora lì c'è lo spessore
        if c.x * self.lato > (x if x is not None else self.riga(c.z)) - (PROFONDO if sotto else PROFONDO_SU):
            return 1
        return -1 if sotto and c.x * self.lato > self.piano(c.z, c.y) - 0.045 else 0

    def taglia(self):
        lati = [(np.array(self.L[i - 1], float), np.array(self.L[i], float)) for i in range(len(self.L))]
        mie = []
        self.porta_acc, self.scocca_pelle, self.porta_pelle = [], [], []
        for nome, p in self.pezzi.items():
            base = len(self.mats)
            self.mats += p.mats
            resta, isole = [], []
            for f, k in zip(p.facce, p.isola):
                acc = self.accessori.get((nome, k))
                if acc is not None:
                    if acc:
                        self.porta_acc.append((*f[:3], f[3] + base, *f[4:]))
                    else:
                        resta.append(f)
                        isole.append(k)
                    continue
                ys, zs = [v.y for v in f[0]], [v.z for v in f[0]]
                if (max(v.x * self.lato for v in f[0]) < 0.3 or max(ys) < self.y0 or min(ys) > self.y1
                        or max(zs) < self.z0 or min(zs) > self.z1):
                    resta.append(f)
                    isole.append(k)
                    continue
                vicini = [(a, b) for a, b in lati if min(a[0], b[0]) <= max(ys) and max(a[0], b[0]) >= min(ys)
                          and min(a[1], b[1]) <= max(zs) and max(a[1], b[1]) >= min(zs)]
                pp = _taglia_faccia(f, self.L, vicini) if vicini else [f]
                si = [self._mia(g) for g in pp]
                if not any(si):                         # non serviva: resta com'era
                    resta.append(f)
                    isole.append(k)
                elif all(s == 1 for s in si):
                    mie.append((*f[:3], f[3] + base, *f[4:]))
                    self.porta_pelle.append(f)
                else:
                    for g, s in zip(pp, si):
                        if s == 1:
                            mie.append((*g[:3], g[3] + base, *g[4:]))
                            self.porta_pelle.append(g)
                        elif s == 0:
                            resta.append(g)
                            isole.append(k)
            p.facce, p.isola = resta, isole
            self.scocca_pelle += [(*f[:3], f[3] + base, *f[4:]) for f, k in zip(resta, isole)
                                  if (nome, k) not in self.accessori]
        self.mie = mie = [f for f in mie if self.dati.get("schegge") == "tieni" or not self._scheggia(f)]
        if not mie:
            raise RuntimeError(f"{self.voce['id']}: nessuna faccia per lo sportello {self.i}")

    def _scheggia(self, f):
        """Punte lunghe e sottili accanto alla fessura (listelli semplificati): sullo sportello aperto sembrano spine."""
        lung = max((f[0][i - 1] - f[0][i]).length for i in range(len(f[0])))
        area = sum((f[0][i] - f[0][0]).cross(f[0][i + 1] - f[0][0]).length for i in range(1, len(f[0]) - 1)) / 2
        c = sum(f[0], Vector()) / len(f[0])
        if self.mats[f[3]].name.startswith("vernice") or _distanza((c.y, c.z), self.L) > 0.06:
            return False
        fuori = max(v.x * self.lato - self.riga(v.z) for v in f[0]) > 0.03        # listello che esce dalla pelle
        return lung > 0.03 and (area < 3e-4 and lung * lung > 14 * area or fuori and lung * lung > 6 * area)

    # -- giro del bordo
    def bordo(self):
        L = self.L
        passo = []
        for i in range(len(L)):
            a, b = np.array(L[i], float), np.array(L[(i + 1) % len(L)], float)
            n = max(1, int(np.ceil(np.hypot(*(b - a)) / 0.045)))
            t = set(np.linspace(0, 1, n + 1)[:-1])
            da, db = a[1] - self.cintura(a[0]), b[1] - self.cintura(b[0])
            if da * db < 0:
                t.add(da / (da - db))
            passo += [tuple(a + (b - a) * k) for k in sorted(t)]
        G = passo
        D = _verso_dentro(G)
        porta, scocca = _bvh(self.mie), _bvh(self.scocca_pelle)

        def leggi(albero, facce, segno):
            xs, uvs = [], []
            for p, d in zip(G, D):
                letti = []
                for m in (0.001, 0.003, 0.006, 0.010, 0.015, 0.022):
                    x, j = self.pelle_x(albero, p[0] + d[0] * m * segno, p[1] + d[1] * m * segno)
                    if x is not None and x > self.riga(p[1]) - 0.16 and (m < 0.02 or not letti):
                        letti.append((x, j))
                # la più vicina alla linea; con "bordo": "lamiera" non il fondo del solco, se accanto c'è la lamiera più in fuori
                fuori = 0.006 if self.dati.get("bordo") == "lamiera" else 1.0
                x, j = next((t for t in letti if t[0] > max(letti)[0] - fuori), (None, None))
                xs.append(x)
                m = self.mats[facce[j][3]] if x is not None else None
                uvs.append(facce[j][1][0] if m is not None and m.name.startswith("vernice") else None)
            buoni = [i for i, x in enumerate(xs) if x is not None]
            n = len(xs)
            if not buoni:
                xs = [self.riga(p[1]) for p in G]
            else:
                ii = np.array([i - n for i in buoni] + buoni + [i + n for i in buoni])
                xs = list(np.interp(range(n), ii, [xs[i % n] for i in ii]))
            ultimo = next((u for u in uvs if u is not None), None)
            if ultimo is None:
                ultimo = next((f[1][0] for f in facce if self.mats[f[3]].name.startswith("vernice")), Vector((0, 0)))
            for i in range(n):
                ultimo = uvs[i] = uvs[i] if uvs[i] is not None else ultimo
            return xs, uvs
        xd, ud = leggi(porta, self.mie, 1)
        xb, ub = leggi(scocca, self.scocca_pelle, -1)
        # via i punti aggiunti che stanno già sulla retta fra i vicini
        spigolo = {tuple(np.round(p, 6)) for p in L}
        tieni = [True] * len(G)
        for i in range(len(G)):
            if tuple(np.round(G[i], 6)) in spigolo or abs(G[i][1] - self.cintura(G[i][0])) < 1e-6:
                continue
            a, b = i - 1, (i + 1) % len(G)
            while not tieni[a]:
                a -= 1
            s, r = np.hypot(G[i][0] - G[a][0], G[i][1] - G[a][1]), np.hypot(G[b][0] - G[i][0], G[b][1] - G[i][1])
            if s > 0.16:
                continue
            t = s / max(s + r, 1e-9)
            if abs(xd[a] + (xd[b] - xd[a]) * t - xd[i]) < 0.0025 and abs(xb[a] + (xb[b] - xb[a]) * t - xb[i]) < 0.0025:
                tieni[i] = False
        sel = [i for i in range(len(G)) if tieni[i]]
        self.G, self.D = [G[i] for i in sel], [D[i] for i in sel]
        self.xd, self.xb = [xd[i] for i in sel], [xb[i] for i in sel]
        self.ud, self.ub = [ud[i] for i in sel], [ub[i] for i in sel]

    # -- facce generate
    def _f(self, dove, punti, verso, mat, uv=None):
        """Aggiunge una faccia; `punti` = (x, y, z) con x dal centro, `verso` = da che parte deve guardare."""
        P = []
        for x, y, z in punti:
            v = Vector((x, y, z))
            if not P or (v - P[-1]).length > 1e-5:
                P.append(v)
        if len(P) > 2 and (P[0] - P[-1]).length < 1e-5:
            P.pop()
        if len(P) < 3:
            return
        n = Vector()
        for i in range(len(P)):
            n += P[i - 1].cross(P[i])
        if n.length < 1e-9:
            return
        if n.dot(Vector(verso)) < 0:
            P.reverse()
        if self.lato < 0:
            P = [Vector((-p.x, p.y, p.z)) for p in reversed(P)]
        n = Vector()
        for i in range(len(P)):
            n += P[i - 1].cross(P[i])
        dove.append((P, [uv if uv is not None else Vector((0, 0))] * len(P), None, mat, n.normalized(), False))

    def _scatola(self, dove, y0, y1, z0, z1, x_di, x_da, mat, rastrema=0.0):
        """Bracciolo, tasca, maniglia: scatola appoggiata al pannello (x_di), che sporge in dentro fino a x_da."""
        r = rastrema
        o = lambda x, y: x + self.obliquo * (y - (self.y0 + self.y1) / 2)
        a = [(o(x_di, y), y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
        b = [(o(x_da, y), y, z) for y, z in ((y0 + r, z0 + r), (y1 - r, z0 + r), (y1 - r, z1), (y0 + r, z1))]
        c = Vector(((x_di + x_da) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        for i in range(4):
            j = (i + 1) % 4
            q = [a[i], a[j], b[j], b[i]]
            self._f(dove, q, Vector(np.mean(q, axis=0)) - c, mat)
        self._f(dove, b, (-1, 0, 0), mat)

    def costruisci(self):
        m = self.materiale
        G, D, n = self.G, self.D, len(self.G)
        aperta = self.dati.get("scoperta")                    # [y0, y1]: qui sopra la porta c'è il cielo, niente battuta
        self.mats += [m("interni_porta", tuple(self.dati.get("pannello", (0.15, 0.15, 0.16)))), m("plastica_porta", (0.055, 0.055, 0.06)),
                      m("cromo_porta", (0.45, 0.45, 0.47))]
        pannello, nero, cromo = len(self.mats) - 3, len(self.mats) - 2, len(self.mats) - 1
        vern = next((i for i, x in enumerate(self.mats) if x and x.name.startswith("vernice")), pannello)
        self.pannello, self.nero = pannello, nero
        alto = [p[1] - self.cintura(p[0]) for p in G]
        pt, bt = self.nuove, self.battuta
        bordo_in = 0.016

        def quote(i, sopra):
            """(spessore interno dello sportello, fondo della battuta) nel punto i, sopra o sotto la cintura."""
            if sopra:
                xi = self.xd[i] - SPESSO_SU
                return xi, min(xi, self.xb[i] - 0.015) - 0.014
            xi = min(self.piano(G[i][1], G[i][0]), self.xd[i] - 0.03)
            return xi, min(xi, self.xb[i] - 0.02) - 0.016

        def su(i, q):
            return (G[i][0] + D[i][0] * q, G[i][1] + D[i][1] * q)
        for i in range(n):
            j = (i + 1) % n
            sopra = (alto[i] + alto[j]) / 2 > 0
            med = ((D[i][0] + D[j][0]) / 2, (D[i][1] + D[j][1]) / 2)
            (ai, bi), (aj, bj) = quote(i, sopra), quote(j, sopra)
            # sportello: il bordo spesso, e dietro la cornice in tinta attorno al pannello
            self._f(pt, [(self.xd[i], *G[i]), (self.xd[j], *G[j]), (aj, *G[j]), (ai, *G[i])], (0, -med[0], -med[1]),
                    vern, self.ud[i])
            q = bordo_in if not sopra else 0.012
            self._f(pt, [(ai, *G[i]), (aj, *G[j]), (aj, *su(j, q)), (ai, *su(i, q))], (-1, 0, 0), vern, self.ud[i])
            if aperta and sopra and med[1] < -0.5 and aperta[0] < (G[i][0] + G[j][0]) / 2 < aperta[1]:
                continue
            # scocca: parete del vano, poi la guarnizione nera con il suo risvolto
            self._f(bt, [(self.xb[i], *G[i]), (self.xb[j], *G[j]), (bj, *G[j]), (bi, *G[i])], (0, *med), vern, self.ub[i])
            q = 0.022 if not sopra else 0.011
            self._f(bt, [(bi, *G[i]), (bj, *G[j]), (bj, *su(j, q)), (bi, *su(i, q))], (1, 0, 0), nero)
            fondo = 0.14 if not sopra and max(med) > 0.5 else 0.03   # il battitacco, fino al pavimento, e davanti i piedi
            (yi, zi), (yj, zj) = su(i, q), su(j, q)
            giu = 0.01 if fondo > 0.1 and med[1] > 0.5 else 0.0
            self._f(bt, [(bi, yi, zi), (bj, yj, zj), (bj - fondo, yj, zj - giu), (bi - fondo, yi, zi - giu)], (0, *med), nero)
            if sopra:                                       # cornice nera dietro alla pelle, dove la pelle non arriva al vetro
                self._f(pt, [(self.xd[i] - 0.006, *G[i]), (self.xd[j] - 0.006, *G[j]), (self.xd[j] - 0.006, *su(j, 0.026)),
                             (self.xd[i] - 0.006, *su(i, 0.026))], (1, 0, 0), nero)
        # il gradino della guarnizione alla cintura, dove il bordo passa da spesso a sottile
        ends = [i for i in range(n) if abs(alto[i]) < 1e-5]
        for i in ends:
            (_, b0), (_, b1) = quote(i, False), quote(i, True)
            lo, hi = min(b0, b1) - 0.03, max(b0, b1)
            self._f(bt, [(lo, *G[i]), (hi, *G[i]), (hi, *su(i, 0.022)), (lo, *su(i, 0.022))], (0, 0, 1), nero)
            self._f(bt, [(lo, *su(i, 0.022)), (hi, *su(i, 0.022)), (hi, su(i, 0.022)[0], su(i, 0.022)[1] - 0.01),
                         (lo, su(i, 0.022)[0], su(i, 0.022)[1] - 0.01)], (0, *D[i]), nero)
            (a0, _), (a1, _) = quote(i, False), quote(i, True)   # e quello dello sportello, visto da sopra
            y, z = G[i]
            y2 = su(i, bordo_in * 1.5)[0]
            self._f(pt, [(a0, y, z), (a1, y, z), (a1, y2, z), (a0, y2, z)], (0, 0, 1), vern, self.ud[i])
        self._pannello(quote, su, alto, ends, bordo_in, pannello, nero, cromo)
        self._cornice(pannello)
        self._gomma()
        if self.dati.get("fessura"):
            self._fessura()

    def _pannello(self, quote, su, alto, ends, bordo_in, pannello, nero, cromo):
        G, n, pt = self.G, len(self.G), self.nuove
        self._porta = _bvh(self.mie)
        if len(ends) < 2:
            raise RuntimeError(f"{self.voce['id']}: la cintura non attraversa la linea dello sportello")
        basso = int(np.argmin([p[1] for p in G]))
        k, giro = basso, []
        while k not in ends:                                 # indietro fino alla cintura, poi avanti fino all'altra
            k = (k - 1) % n
        while True:
            giro.append(k)
            k = (k + 1) % n
            if k in ends:
                giro.append(k)
                break
        P = []
        for i in giro:
            y, z = su(i, bordo_in)
            P.append((quote(i, False)[0], y, self.cintura(y) if i in ends else min(z, self.cintura(y))))
        a, b = P[-1], P[0]                                   # il filo alto a tratti, uguale al davanzale
        alto_p = [tuple(a[k] + (b[k] - a[k]) * t for k in range(3)) for t in (0.25, 0.5, 0.75)]
        # rialzo del pannello e pannello
        rialzo = 0.010
        c = np.mean([p[1:] for p in P], axis=0)
        for a, b in zip(P[:-1], P[1:]):
            v = (0, (a[1] + b[1]) / 2 - c[0], (a[2] + b[2]) / 2 - c[1])
            self._f(pt, [a, b, (b[0] - rialzo, *b[1:]), (a[0] - rialzo, *a[1:])], v, pannello)
        Q = [Vector((p[0] - rialzo, p[1], p[2])) for p in P + alto_p]
        for t in tessellate_polygon([[Vector((q.y, q.z, 0)) for q in Q]]):
            self._f(pt, [tuple(Q[i]) for i in t], (-1, 0, 0), pannello)
            # il fondo dietro alla pelle: si vede scuro dai buchi che la pelle ha (listelli, prese d'aria)
            self._f(pt, [(Q[i].x + rialzo + 0.004, Q[i].y, Q[i].z) for i in t], (1, 0, 0), nero)
        # davanzale: dal pannello al vetro
        ya, yb = P[0], P[-1]
        v0, v1 = self.VG[:, 0].min(), self.VG[:, 0].max()    # davanti e dietro al vetro il davanzale resta sotto la pelle
        tt = sorted({0.0, 0.25, 0.5, 0.75, 1.0} | {t for y in (v0, v0 + 0.03, v1 - 0.03, v1)
                                                   for t in [float((y - ya[1]) / (yb[1] - ya[1]))] if 0.02 < t < 0.98})
        for a, b in zip(tt[:-1], tt[1:]):
            q = []
            for t in (a, b):
                y = ya[1] + (yb[1] - ya[1]) * t
                z = self.cintura(y)
                q.append(((ya[0] + (yb[0] - ya[0]) * t) - rialzo, y, z))
            for t in (b, a):
                y = ya[1] + (yb[1] - ya[1]) * t
                z = self.cintura(y)
                x, xv = self.pelle_x(self._porta, y, z - 0.014)[0] or 0.0, self.x_vetro(y, z)
                fuori = min(x - 0.003, xv + 0.022) if x > xv + 0.005 or not v0 + 0.01 < y < v1 - 0.01 else xv + 0.012
                q.append((max(fuori, ya[0] + 0.01), y, z))
            self._f(pt, q, (0, 0, 1), pannello)
        # bracciolo, maniglia e tasca, dove il pannello è largo
        poli = [p[1:] for p in P]
        z_lo, z_hi = min(p[1] for p in poli), min(self.cintura(ya[1]), self.cintura(yb[1]))

        def largo(z):
            y = [q for q in np.arange(self.y0, self.y1, 0.01) if _dentro((q, z), poli)]
            return (min(y), max(y)) if y else None
        h = z_hi - z_lo
        for f0, f1, za, alto_s, sporge, mat in ((0.30, 0.86, 0.58, 0.055, 0.050, nero), (0.14, 0.72, 0.12, 0.10, 0.030, nero),
                                                (0.16, 0.27, 0.66, 0.020, 0.018, cromo)):
            z = z_lo + h * za
            r, s = largo(z), largo(z + alto_s)
            if not r or not s:
                continue
            a, b = max(r[0], s[0]), min(r[1], s[1])
            if b - a < 0.35:
                continue
            x = self._x_pannello(P, z + alto_s / 2) - rialzo
            self._scatola(pt, a + (b - a) * f0, a + (b - a) * f1, z, z + alto_s, x + 0.004, x - sporge, mat, 0.008)

    def _x_pannello(self, P, z):
        d = sorted(P, key=lambda p: abs(p[2] - z))[:4]
        return min(p[0] - self.obliquo * (p[1] - (self.y0 + self.y1) / 2) for p in d)

    def _cornice(self, pannello):
        """Il retro della cornice del finestrino: le facce sopra la cintura, girate e portate in dentro di 3 cm, più le
        pareti del foro del vetro."""
        m = self.lato
        facce = []
        for f in self.mie:
            if max(v.z - self.cintura(v.y) for v in f[0]) <= 0.035 or f[4].x * m < -0.2:   # non i listelli raso cintura
                continue
            P = [(v, v.z - self.cintura(v.y)) for v in f[0]]
            Q = []
            for i in range(len(P)):
                (a, da), (b, db) = P[i], P[(i + 1) % len(P)]
                if da >= 0:
                    Q.append(a)
                if da * db < 0:
                    Q.append(a + (b - a) * (da / (da - db)))
            if len(Q) >= 3:
                facce.append(Q)
        dx = Vector((-m * SPESSO_SU, 0, 0))
        conta = {}
        for Q in facce:
            R = [q + dx for q in reversed(Q)]
            n = Vector()
            for i in range(len(R)):
                n += R[i - 1].cross(R[i])
            if n.length < 1e-10:
                continue
            self.nuove.append((R, [Vector((0, 0))] * len(R), None, pannello, n.normalized(), False))
            c = sum(Q, Vector()) / len(Q)
            for i in range(len(Q)):
                a, b = Q[i], Q[(i + 1) % len(Q)]
                k = frozenset(tuple(round(t, 4) for t in v) for v in (a, b))
                conta.setdefault(k, []).append((a, b, c))
        for k, l in conta.items():
            if len(l) != 1 or len(k) < 2:
                continue
            a, b, c = l[0]
            md = (a + b) / 2
            # schegge di pelle che il taglio lascia fuori dalla linea: non si vedono, ma la loro paretina sì
            if any(not _dentro((v.y, v.z), self.L) and _distanza((v.y, v.z), self.L) > 0.003 for v in (a, b)):
                continue
            if (a - b).length < 0.004 or _distanza((md.y, md.z), self.L) < 0.004 or md.z - self.cintura(md.y) < 0.004:
                continue
            f = Vector((0, md.y - c.y, md.z - c.z))
            R = [a, b, b + dx, a + dx]
            n = (b - a).cross(dx)
            if n.dot(f) < 0:
                R.reverse()
                n = -n
            if n.length > 1e-9:
                self.nuove.append((R, [Vector((0, 0))] * 4, None, pannello, n.normalized(), False))

    def _gomma(self, larga=0.045):
        """La gomma attorno al vetro: una striscia nera, dai due lati, dal bordo della lastra fin dietro alla cornice.
        Senza, dallo sportello aperto si vede un filo di vuoto fra vetro e cornice."""
        conta = {}
        for f in self.vetro_facce:
            if abs(f[4].x) < 0.3:
                continue
            c = sum(f[0], Vector()) / len(f[0])
            for i in range(len(f[0])):
                a, b = f[0][i], f[0][(i + 1) % len(f[0])]
                if (a - b).length > 0.003:
                    k = frozenset(tuple(round(t, 3) for t in v) for v in (a, b))
                    conta.setdefault(k, []).append((a, b, c))
        orli = [l[0] for l in conta.values() if len(l) == 1]
        fuori = {}                                            # nei vertici la direzione è la media dei due orli
        for a, b, c in orli:
            d = Vector((0, -(b.z - a.z), b.y - a.y))
            if d.dot((a + b) / 2 - c) < 0:
                d = -d
            for v in (a, b):
                k = tuple(round(t, 3) for t in v)
                fuori[k] = fuori.get(k, Vector()) + d.normalized()
        for a, b, _ in orli:
            q = []
            for v in (a, b):
                d = fuori[tuple(round(t, 3) for t in v)]
                if d.length < 0.2:
                    break
                d = d.normalized()
                l = larga
                while l > 0.004 and not (_dentro((v.y + d.y * l, v.z + d.z * l), self.L)
                                         and _distanza((v.y + d.y * l, v.z + d.z * l), self.L) > 0.004):
                    l -= 0.004
                x = v.x * self.lato - 0.002
                pelle = [self.pelle_x(self._porta, v.y + d.y * l * t, v.z + d.z * l * t)[0] for t in (0.5, 1.0)]
                x2 = min([x] + [h - 0.004 for h in pelle if h is not None])
                q.append(((x, v.y - d.y * 0.006, v.z - d.z * 0.006), (x2, v.y + d.y * l, v.z + d.z * l)))
            if len(q) == 2:
                P = [q[0][0], q[1][0], q[1][1], q[0][1]]
                self._f(self.nuove, P, (1, 0, 0), self.nero)
                self._f(self.nuove, [(p[0] - 0.003, *p[1:]) for p in P], (-1, 0, 0), self.nero)

    def _fessura(self, larga=0.007):
        """Per i modelli senza il solco: una riga scura sul bordo della pelle, che segue lo sportello."""
        porta, n = _bvh(self.mie), len(self.G)
        righe = []
        for p, d, xd in zip(self.G, self.D, self.xd):
            for quota in (1, 0.6, 0.35, 0.2, 0.1):          # dove la pelle è quasi piana (spalla) la riga non si allarga
                q = (p[0] + d[0] * larga * quota, p[1] + d[1] * larga * quota)
                x = self.pelle_x(porta, *q)[0]
                if x is not None and abs(x - xd) < 0.012:
                    break
            righe.append((q, x))
        for i in range(n):
            j = (i + 1) % n
            if righe[i][1] is None or righe[j][1] is None:
                continue
            self._f(self.nuove, [(self.xd[i] + 0.005, *self.G[i]), (self.xd[j] + 0.005, *self.G[j]),
                                 (righe[j][1] + 0.005, *righe[j][0]), (righe[i][1] + 0.005, *righe[i][0])], (1, 0, 0), self.nero)

    def oggetto(self):
        """Mette insieme lo sportello col perno sulla cerniera e il vetro figlio."""
        nome = f"Porta{self.i}"
        me = bpy.data.meshes.new(nome)
        _maglia(me, self.mie + self.porta_acc + self.nuove, self.mats)
        porta = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(porta)
        # cerniera: sul bordo davanti fra il fondo e la cintura
        zc = self.cintura(self.y0)
        mezzo = [(p[0], x) for p, x in zip(self.G, self.xd)
                 if self.z0 + 0.15 * (zc - self.z0) < p[1] < zc and p[0] < self.y0 + 0.35 * (self.y1 - self.y0)]
        y = self.dati.get("cerniera_y") or float(np.median([q[0] for q in mezzo])) + 0.02
        x = float(np.median([q[1] for q in mezzo if q[0] < y + 0.03] or [q[1] for q in mezzo])) - 0.02
        if self.dati.get("verso") == "dietro":               # controvento: la cerniera sta sul bordo dietro
            mezzo = [(p[0], x) for p, x in zip(self.G, self.xd)
                     if self.z0 + 0.15 * (zc - self.z0) < p[1] < zc and p[0] > self.y1 - 0.35 * (self.y1 - self.y0)]
            y = float(np.median([q[0] for q in mezzo])) - 0.02
            x = float(np.median([q[1] for q in mezzo])) - 0.02
        perno = Vector((self.lato * x, y, (self.z0 + zc) / 2))
        me.transform(Matrix.Translation(-perno))
        porta.location = perno
        self.finali.append(porta)
        if self.vetro_facce:
            self._lastra(porta, perno)
        if self.dati.get("verso") in ("su", "dietro"):       # segno per CarParts: lo sportello si alza, o gira controvento
            segno = bpy.data.objects.new(f"Verso_{self.dati['verso'].capitalize()}{self.i}", None)
            bpy.context.scene.collection.objects.link(segno)
            segno.parent = porta
        bpy.context.view_layer.update()
        return porta, perno

    def _lastra(self, porta, perno):
        """Il vetro, figlio dello sportello."""
        vm = bpy.data.meshes.new(f"Vetro_Lato{self.i}")
        dietro = Vector((-self.lato * 0.003, 0, 0))          # da dentro il vetro sparirebbe: anche il retro
        _maglia(vm, self.vetro_facce + [([v + dietro for v in f[0][::-1]], f[1][::-1], [-n for n in f[2][::-1]],
                                         f[3], -f[4], f[5]) for f in self.vetro_facce], self.vetro_mats)
        vm.transform(Matrix.Translation(-perno))
        vetro = bpy.data.objects.new(f"Vetro_Lato{self.i}", vm)
        bpy.context.scene.collection.objects.link(vetro)
        vetro.parent = porta
        self.finali.insert(self.finali.index(porta), vetro)


# ---------------------------------------------------------------- abitacolo

def _abitacolo(finali, pezzi, porte, materiale):
    """Dentro: via il pannello dello sportello dagli interni (ora ce l'ha lo sportello), e chiuso quello che la serie
    lascia aperto: il retro della carrozzeria (la fodera), il pavimento, la paratia davanti e dietro."""
    p0 = porte[0]
    fodera = materiale("fodera", (0.075, 0.075, 0.08))
    interni = next((o for o in finali if o.name == "Interni"), None)
    if interni is None:
        me = bpy.data.meshes.new("Interni")
        interni = bpy.data.objects.new("Interni", me)
        bpy.context.scene.collection.objects.link(interni)
        finali.append(interni)
        pz = Pezzo(interni)
        y_fine = p0.y1 + 0.05
    else:
        pz = Pezzo(interni)
        y_fine = max(v.y for f in pz.facce for v in f[0])
    y_fine = min(y_fine, p0.y1 + 1.15)
    pz.mats.append(fodera)
    F = len(pz.mats) - 1
    for p in porte:
        via = set()
        for k in range(len(pz.box)):
            a, b = pz.box[k]
            c = (a + b) / 2
            xa, xb = sorted((a[0] * p.lato, b[0] * p.lato))
            if xb > p.piano(c[2], c[1]) - 0.08 and xa > p.piano(c[2], c[1]) - 0.16 and _dentro((c[1], c[2]), p.L) \
                    and a[1] > p.y0 - 0.05 and b[1] < p.y1 + 0.05:
                via.add(k)
        resta, isole = [], []
        lati = [(np.array(p.L[i - 1], float), np.array(p.L[i], float)) for i in range(len(p.L))]
        for f, k in zip(pz.facce, pz.isola):
            if k in via:
                continue
            xs = [v.x * p.lato for v in f[0]]
            lim = p.piano(*(sum(v[k] for v in f[0]) / len(f[0]) for k in (2, 1))) - (0.13 if p.dati.get("scoperta") else 0.045)
            if max(xs) < lim:
                resta.append(f)
                isole.append(k)
                continue
            ys, zs = [v.y for v in f[0]], [v.z for v in f[0]]
            vicini = [(a, b) for a, b in lati if min(a[0], b[0]) <= max(ys) and max(a[0], b[0]) >= min(ys)
                      and min(a[1], b[1]) <= max(zs) and max(a[1], b[1]) >= min(zs)]
            pp = _taglia_faccia(f, p.L, vicini) if vicini else [f]
            tolte = 0
            buone = []
            for g in pp:
                c = sum(g[0], Vector()) / len(g[0])
                if _dentro((c.y, c.z), p.L) and c.x * p.lato > p.piano(c.z, c.y) - (0.0 if p.dati.get("scoperta") else 0.045) or p.rivestimento(g, c):
                    tolte += 1
                else:
                    buone.append(g)
            for g in (buone if tolte else [f]):
                resta.append(g)
                isole.append(k)
        pz.facce, pz.isola = resta, isole
    y_av, z_giu = p0.dati.get("paratia", p0.y0 - 0.12), p0.z0      # "paratia": cabina senza cofano, davanti alla porta c'è subito il muso
    prima = len(pz.facce)
    acc = {k for p in porte for k in p.accessori}
    for nome, p in pezzi.items():
        for f, k in zip(p.facce, p.isola):
            if (nome, k) in acc:
                continue
            c = sum(f[0], Vector()) / len(f[0])
            if max(v.y for v in f[0]) < y_av or min(v.y for v in f[0]) > y_fine or c.y > y_fine + 0.3 \
                    or c.z < z_giu - 0.06 or f[4].length < 0.5:
                continue
            # solo la pelle che guarda fuori: girando una faccia che guarda già dentro (sotto il cofano, dentro ai
            # parafanghi) la fodera scura spunterebbe all'esterno
            asse = Vector((0, min(max(c.y, y_av + 0.3), y_fine - 0.3), z_giu + 0.45))
            if f[4].dot(c - asse) <= 0.02:
                continue
            if abs(f[4].x) < 0.7 and any(c.x * q.lato > 0 and _distanza((c.y, c.z), q.L) < 0.06 for q in porte):
                continue                                   # le pareti del solco: davanti c'è già la battuta
            if (f[0][1] - f[0][0]).cross(f[0][2] - f[0][0]).length < 1.5e-4 and max(p.box[k][1] - p.box[k][0]) < 0.12:
                continue                                   # viti, stemmi, maniglie
            q = [v - n * 0.004 for v, n in zip(f[0], f[2])]
            pz.facce.append((q[::-1], [Vector((0, 0))] * len(q), [-n for n in f[2][::-1]], F, -f[4], False))
            pz.isola.append(-1)
    fod = sum(len(f[0]) - 2 for f in pz.facce[prima:])
    # pavimento e paratie, dove un raggio dall'abitacolo esce
    tutto = _bvh(pz.facce)
    larga = min(p0.piano(z_giu + 0.05), porte[-1].piano(z_giu + 0.05)) - 0.02
    zc = p0.cintura((p0.y0 + p0.y1) / 2)
    aggiunte = []

    def buchi(raggi, d, oltre):
        b = 0
        for o in raggi:
            h, n, _, dist = tutto.ray_cast(Vector(o), Vector(d))
            b += h is None or dist > oltre or n.dot(Vector(d)) > 0
        return b / len(raggi)

    def quadro(P, verso):
        a = [Vector(p) for p in P]
        n = (a[1] - a[0]).cross(a[2] - a[0]).normalized()
        if n.dot(Vector(verso)) < 0:
            a.reverse()
            n = -n
        aggiunte.append((a, [Vector((0, 0))] * 4, None, F, n, False))
    ys = np.linspace(p0.y0 + 0.06, p0.y1 - 0.06, 7)
    z_pav = z_giu + 0.012
    basso = [v.z for f in pz.facce[:prima] for v in f[0] if p0.y0 < v.y < p0.y1 and abs(v.x) < larga]
    if basso:
        z_pav = min(z_pav, max(float(np.percentile(basso, 4)), z_giu - 0.10))
    if buchi([(x, y, zc) for x in np.linspace(-larga * 0.85, larga * 0.85, 7) for y in ys], (0, 0, -1), zc - z_giu + 0.12) > 0.08:
        quadro([(-larga, p0.y0 - 0.12, z_pav), (larga, p0.y0 - 0.12, z_pav), (larga, y_fine, z_pav), (-larga, y_fine, z_pav)], (0, 0, 1))
    zs = np.linspace(z_pav + 0.05, zc, 6)
    ym = (p0.y0 + p0.y1) / 2
    for y, d in ((y_av + 0.02, -1), (y_fine - 0.01, 1)):
        if buchi([(x, ym, z) for x in np.linspace(-larga * 0.8, larga * 0.8, 6) for z in zs], (0, d, 0), abs(y - ym) + 0.25) > 0.08:
            xq = larga if d > 0 else min(p.riga(z) for p in porte for z in (z_giu + 0.05, zc)) - 0.03
            pelle = [p0.pelle_x(p0.skin, y, z)[0] for z in np.linspace(z_pav - 0.03, zc, 7)]
            xq = min([xq] + [x - 0.02 for x in pelle if x is not None])      # il muso può essere più stretto
            alto = {}                                         # davanti il cofano può essere più basso della cintura: a strisce, sotto la pelle
            xs = np.linspace(-xq, xq, 7) if d < 0 else (-xq, xq)
            for x in xs:
                h = tutto.ray_cast(Vector((x * 0.995, y, 5.0)), Vector((0, 0, -1)))[0] if d < 0 else None
                alto[x] = zc if h is None or h.z < z_pav + 0.2 else min(zc, h.z - 0.008)
            if max(alto.values()) - min(alto.values()) < 0.002:
                xs = (-xq, xq)
            for x0, x1 in zip(xs, xs[1:]):
                quadro([(x0, y, z_pav - 0.03), (x1, y, z_pav - 0.03), (x1, y, alto[x1]), (x0, y, alto[x0])], (0, -d, 0))
    if not p0.dati.get("scoperta"):                           # l'auto aperta ha già il suo pavimento
        pz.facce += aggiunte
    pz.scrivi()
    return fod, len(aggiunte)


def taglia(finali, voce, dati, materiale):
    """Taglia Porta0 (sinistra, guidatore) e Porta1 (destra) lungo dati["linea"]. Cambia `finali` sul posto."""
    pezzi = {o.name: Pezzo(o) for o in finali if o.name in PELLE}
    porte, fatti, crea = [], {}, materiale

    def materiale(nome, colore):                              # uno solo per i due sportelli
        if nome not in fatti:
            fatti[nome] = crea(nome, colore)
        return fatti[nome]
    for i in (0, 1):
        p = Sportello(i, voce, dati, finali, pezzi, materiale)
        p.prepara()
        p.taglia()
        p.bordo()
        p.costruisci()
        porte.append(p)
    fod, agg = _abitacolo(finali, pezzi, porte, materiale)
    scocca = pezzi["Scocca"]
    for p in porte:
        # la battuta sta nella scocca: materiali per nome
        ind = {}
        for f in p.battuta:
            m = p.mats[f[3]]
            if m not in scocca.mats:
                scocca.mats.append(m)
            ind[f[3]] = scocca.mats.index(m)
        scocca.facce += [(*f[:3], ind[f[3]], *f[4:]) for f in p.battuta]
    for p in pezzi.values():
        p.scrivi()
    for p in porte:
        o, perno = p.oggetto()
        o.data.calc_loop_triangles()
        print(f"[esterno] {o.name}: {len(o.data.loop_triangles)} triangoli, cerniera y {perno.y:.2f} x {perno.x:.2f}, "
              f"accessori {sum(1 for v in p.accessori.values() if v)}/{len(p.accessori)}, fodera {fod}, aggiunte {agg}")
