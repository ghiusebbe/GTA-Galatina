"""
I corpi dei personaggi (FBX di Personaggi/, scheletro UAL) senza Blender: li legge, li mette in posa con le clip del gioco e li
riscrive. Usato da Tools/bagnanti.py.

    Fbx(percorso)      l'albero del file; salva() senza modifiche rifà il file identico, byte per byte
    Corpo(percorso)    pelle, pesi, coordinate texture e ossa; posa(rot, pos) dà i vertici in posa
    Clip(nome)         una animazione di Personaggi/Clip/*.anim; a(t) dà rotazioni e posizioni locali di ogni osso

Spazio di lavoro: quello di Unity (x a destra, y in alto, z avanti, metri). Nell'FBX la z è girata.
"""
import math
import os
import re
import struct
import zlib

import numpy as np

PERSONAGGI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "Personaggi")
TIPI = {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "u1", "c": "u1"}
SCALARI = {"Y": ("<h", 2), "C": ("<B", 1), "I": ("<i", 4), "F": ("<f", 4), "D": ("<d", 8), "L": ("<q", 8)}


class Arr:
    """Un array dell'FBX: tiene i byte originali finché non lo si cambia."""
    def __init__(self, tipo, raw, n, compresso):
        self.tipo, self.raw, self.n, self.compresso = tipo, raw, n, compresso

    def v(self):
        return np.frombuffer(zlib.decompress(self.raw) if self.compresso else self.raw, TIPI[self.tipo], self.n)

    @staticmethod
    def da(tipo, a):
        a = np.ascontiguousarray(a, TIPI[tipo]).ravel()
        return Arr(tipo, zlib.compress(a.tobytes(), 6), len(a), 1)


class Nodo:
    def __init__(self, nome, prop, figli, chiuso):
        self.nome, self.prop, self.figli, self.chiuso = nome, prop, figli, chiuso

    def f(self, nome):
        return next((x for x in self.figli if x.nome == nome), None)

    def p(self, i):
        """La proprietà i, già letta: numero, testo o array."""
        t, x = self.prop[i]
        return struct.unpack(SCALARI[t][0], x)[0] if t in SCALARI else x.decode("latin1") if t == "S" else x if t == "R" else x.v()

    @property
    def id(self):
        return self.p(0)

    @property
    def etichetta(self):
        return self.p(1).split("\x00")[0]


class Fbx:
    def __init__(self, percorso):
        b = open(percorso, "rb").read()
        if not b.startswith(b"Kaydara FBX Binary"):
            raise SystemExit(f"{percorso}: non è un FBX (segnaposto di Git LFS? git lfs pull --include=...)")
        self.nuovo = struct.unpack("<I", b[23:27])[0] >= 7500        # dal 7.5 le posizioni sono a 64 bit: si legge, non si riscrive
        capo, vuoto = ("<QQQB", 25) if self.nuovo else ("<IIIB", 13)

        def prop(o):
            t = chr(b[o]); o += 1
            if t in SCALARI:
                return (t, b[o:o + SCALARI[t][1]]), o + SCALARI[t][1]
            if t in "SR":
                n = struct.unpack_from("<I", b, o)[0]
                return (t, b[o + 4:o + 4 + n]), o + 4 + n
            n, e, c = struct.unpack_from("<III", b, o)
            return (t, Arr(t, b[o + 12:o + 12 + c], n, e)), o + 12 + c

        def nodo(o):
            fine, quante, _, ln = struct.unpack_from(capo, b, o)
            if fine == 0:
                return None, o + vuoto
            o += vuoto
            nome = b[o:o + ln].decode(); o += ln
            pr, fi, chiuso = [], [], False
            for _ in range(quante):
                p, o = prop(o); pr.append(p)
            while o < fine:
                n, o = nodo(o)
                if n is None:
                    chiuso = True
                    break
                fi.append(n)
            return Nodo(nome, pr, fi, chiuso), fine

        o, self.testa, self.radici = 27, b[:27], []
        while True:
            n, o = nodo(o)
            if n is None:
                break
            self.radici.append(n)
        self.coda = b[o:]
        self.oggetti = self.f("Objects").figli
        self.legami = self.f("Connections").figli

    def f(self, nome):
        return next(x for x in self.radici if x.nome == nome)

    def salva(self, percorso):
        assert not self.nuovo, "gli FBX dal 7.5 in su qui si leggono soltanto"
        o = bytearray(self.testa)

        def nodo(n):
            i, pr = len(o), bytearray()
            for t, x in n.prop:
                pr += t.encode()
                pr += x if t in SCALARI else struct.pack("<I", len(x)) + x if t in "SR" else struct.pack("<III", x.n, x.compresso, len(x.raw)) + x.raw
            o.extend(b"\0" * 13 + n.nome.encode() + pr)
            for f in n.figli:
                nodo(f)
            if n.chiuso:
                o.extend(b"\0" * 13)
            struct.pack_into("<IIIB", o, i, len(o), len(n.prop), len(pr), len(n.nome))

        for n in self.radici:
            nodo(n)
        o.extend(b"\0" * 13)
        resto = self.coda[16:].lstrip(b"\0")            # firma, zeri fino a un multiplo di 16, versione e chiusura
        o.extend(self.coda[:16] + b"\0" * 4)
        o.extend(b"\0" * (-len(o) % 16 or 16) + resto)
        open(percorso, "wb").write(o)


def da_quat(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def a_quat(m):
    """(x, y, z, w) di una matrice di rotazione."""
    t = [1 + m[0, 0] - m[1, 1] - m[2, 2], 1 - m[0, 0] + m[1, 1] - m[2, 2], 1 - m[0, 0] - m[1, 1] + m[2, 2], 1 + m[0, 0] + m[1, 1] + m[2, 2]]
    i = int(np.argmax(t)); s = math.sqrt(max(t[i], 1e-12)) * 2
    q = [[s / 4, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s],
         [(m[0, 1] + m[1, 0]) / s, s / 4, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s],
         [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, s / 4, (m[1, 0] - m[0, 1]) / s],
         [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]][i]
    q = np.array(q)
    return q / np.linalg.norm(q)


def eulero(e):
    a, b, c = (math.radians(float(k)) for k in e)
    x = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return z @ y @ x


def m4(r, t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, t
    return m


class Clip:
    def __init__(self, nome, cartella="Clip"):
        self.rot, self.pos, self.percorsi = {}, {}, {}
        dove, cur, t = None, [], 0.0
        for riga in open(os.path.join(PERSONAGGI, cartella, nome + ".anim"), encoding="utf-8"):
            if riga.startswith("  m_"):
                k = riga.strip().split(":")[0]
                dove, cur = {"m_RotationCurves": self.rot, "m_PositionCurves": self.pos}.get(k), []
                if k == "m_FloatCurves":
                    break
                continue
            if dove is None:
                continue
            s = riga.strip()
            if s.startswith("time:"):
                t = float(s[5:])
            elif s.startswith("value:"):
                cur.append((t, np.array([float(x) for x in re.findall(r"[xyzw]: ([-\d.e]+)", s)])))
            elif s.startswith("path:"):
                osso = s[5:].strip().split("/")[-1]
                dove[osso], self.percorsi[osso], cur = cur, s[5:].strip(), []
        self.fine = max(c[-1][0] for c in self.rot.values())

    @staticmethod
    def _fra(c, t, quat):
        if len(c) == 1:
            return c[0][1]
        i = max(1, min(len(c) - 1, int(np.searchsorted([k[0] for k in c], t))))
        (ta, a), (tb, b) = c[i - 1], c[i]
        u = min(1, max(0, (t - ta) / max(1e-9, tb - ta)))
        r = a * (1 - u) + (-b if quat and a @ b < 0 else b) * u
        return r / np.linalg.norm(r) if quat else r

    def a(self, t):
        return {k: self._fra(c, t, True) for k, c in self.rot.items() if c}, {k: self._fra(c, t, False) for k, c in self.pos.items() if c}


class Corpo:
    def __init__(self, percorso):
        self.fbx = F = Fbx(percorso)
        self.nome = os.path.splitext(os.path.basename(percorso))[0]
        ogg = {o.id: o for o in F.oggetti if o.prop}
        padre, figli = {}, {}
        for c in F.legami:
            if c.p(0) == "OO":
                figli.setdefault(c.p(2), []).append(c.p(1))
                padre.setdefault(c.p(1), []).append(c.p(2))
        self.ossa, self.ordine = {}, []

        def scendi(i, su):
            o = ogg[i]
            if o.nome != "Model" or o.p(2) == "Mesh":
                return
            q = {x.p(0): [x.p(k) for k in range(4, len(x.prop))] for x in o.f("Properties70").figli}
            n = o.etichetta
            self.ossa[n] = (su, np.array(q.get("Lcl Translation", (0, 0, 0)), float), eulero(q.get("Lcl Rotation", (0, 0, 0))))
            self.ordine.append(n)
            for f in figli.get(i, []):
                if f in ogg:
                    scendi(f, n)

        for i, o in ogg.items():
            if o.nome == "Model" and o.etichetta == "Armature":
                scendi(i, None)
        self.geo = g = next(o for o in F.oggetti if o.nome == "Geometry" and o.p(2) == "Mesh")
        self.v = g.f("Vertices").p(0).reshape(-1, 3).copy()
        pvi = g.f("PolygonVertexIndex").p(0)
        fine, self.vc = np.where(pvi < 0)[0], np.where(pvi < 0, -pvi - 1, pvi)      # vc: il vertice di ogni angolo
        luv = g.f("LayerElementUV")
        uv = luv.f("UV").p(0).reshape(-1, 2)
        self.uvc = uv[luv.f("UVIndex").p(0)] if luv.f("UVIndex") else uv
        mat = g.f("LayerElementMaterial").f("Materials").p(0)
        mat = np.broadcast_to(mat, len(fine)) if len(mat) == 1 else mat
        c, m, a = [], [], 0
        for k, b in enumerate(fine):
            for j in range(a + 1, b):
                c.append((a, j, j + 1)); m.append(mat[k])
            a = b + 1
        self.c, self.m = np.array(c), np.array(m)                 # triangoli: angoli, e materiale
        self.t = self.vc[self.c]
        mod = padre[g.id][0]
        self.mat = [ogg[f].etichetta for f in figli[mod] if f in ogg and ogg[f].nome == "Material"]
        self.id_mat = [f for f in figli[mod] if f in ogg and ogg[f].nome == "Material"]
        skin = next(f for f in figli[g.id] if ogg[f].nome == "Deformer" and ogg[f].p(2) == "Skin")
        self.w, self._cluster = {}, {}
        for k in figli[skin]:
            o = ogg[k]
            if o.f("Indexes") is None:
                continue
            osso = next(ogg[f].etichetta for f in figli[k] if ogg[f].nome == "Model")
            self._cluster[k] = osso
            self.w[osso] = (o.f("Indexes").p(0), o.f("Weights").p(0), o.f("Transform").p(0).reshape(4, 4).T)
        self.posa()
        o, (_, _, tr) = next(iter(self.w.items()))
        self._riposo = self.M[o] @ tr                             # dalla pelle a riposo allo spazio della scena: uguale per ogni osso

    def pose(self, rot={}, pos={}):
        """Le matrici delle ossa (spazio FBX). rot e pos: locali di Unity, le altre ossa restano a riposo."""
        M = {}
        for o in self.ordine:
            su, t, r = self.ossa[o]
            if o in rot:
                q = rot[o]; r = da_quat((-q[0], -q[1], q[2], q[3]))
            if o in pos:
                t = np.array([pos[o][0], pos[o][1], -pos[o][2]])
            M[o] = (M[su] if su else np.eye(4)) @ m4(r, t)
        return M

    def posa(self, rot={}, pos={}, v=None, quali=None):
        """I vertici in posa, spazio Unity. v: vertici a riposo da usare al posto dei suoi; quali: solo questi indici."""
        self.M = self.pose(rot, pos)
        v = self.v if v is None else v
        h = np.c_[v, np.ones(len(v))]
        out, tot = np.zeros((len(v), 3)), np.zeros(len(v))
        for o, (i, w, tr) in self.w.items():
            out[i] += w[:, None] * (h[i] @ (self.M[o] @ tr).T)[:, :3]
            tot[i] += w
        out /= np.maximum(tot, 1e-9)[:, None]
        out[:, 2] *= -1
        return out if quali is None else out[quali]

    def posa_normali(self, n):
        """Le normali (posa a T, spazio Unity) girate come nell'ultima posa."""
        h, out, inv = n * [1, 1, -1], np.zeros_like(n), np.linalg.inv(self._riposo)
        for o, (i, w, tr) in self.w.items():
            out[i] += w[:, None] * (h[i] @ (self.M[o] @ tr @ inv)[:3, :3].T)
        out[:, 2] *= -1
        return out / np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]

    def osso(self, nome):
        """Dove sta un osso nell'ultima posa, spazio Unity."""
        return self.M[nome][:3, 3] * [1, 1, -1]

    def a_riposo(self, v):
        """Da posa a T in spazio Unity ai vertici come stanno nell'FBX."""
        w = np.c_[v * [1, 1, -1], np.ones(len(v))]
        return (w @ np.linalg.inv(self._riposo).T)[:, :3]

    def pesi(self, *chiavi):
        """Quanto ogni vertice segue le ossa col nome che contiene una delle chiavi."""
        p = np.zeros(len(self.v))
        for o, (i, w, _) in self.w.items():
            if any(k in o for k in chiavi):
                p[i] += w
        return p

    def normali_angoli(self):
        """Le normali scritte nell'FBX, per angolo dei triangoli, posa a T, spazio Unity."""
        ln = self.geo.f("LayerElementNormal")
        n = ln.f("Normals").p(0).reshape(-1, 3)
        n = (n[ln.f("NormalsIndex").p(0)] if ln.f("NormalsIndex") else n) @ self._riposo[:3, :3].T * [1, 1, -1]
        return (n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])[self.c]

    def cambia_mesh(self, v, w, nomi, t, uv, n, mat):
        """Mette nell'FBX un'altra mesh con lo stesso scheletro e gli stessi materiali. Posa a T, spazio Unity.
        v: vertici; w: pesi [vertice, osso di nomi]; t: triangoli; uv, n: coordinate texture e normali per angolo; mat: materiale di
        ogni triangolo. I primi vertici devono restare quelli di prima: le espressioni del viso li chiamano per numero."""
        g = self.geo
        g.figli = [f for f in g.figli if f.nome not in ("Edges", "LayerElementSmoothing")]
        q = self.a_riposo(v)
        g.f("Vertices").prop[0] = ("d", Arr.da("d", q))
        pvi = np.array(t).copy()
        pvi[:, 2] = -pvi[:, 2] - 1
        g.f("PolygonVertexIndex").prop[0] = ("i", Arr.da("i", pvi))
        n = (n.reshape(-1, 3) * [1, 1, -1]) @ np.linalg.inv(self._riposo[:3, :3]).T
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        for strato, a, b, x in (("LayerElementNormal", "Normals", "NormalsIndex", np.round(n, 5)), ("LayerElementUV", "UV", "UVIndex", np.round(uv.reshape(-1, 2), 6))):
            x, i = np.unique(x, axis=0, return_inverse=True)
            g.f(strato).f(a).prop[0] = ("d", Arr.da("d", x))
            g.f(strato).f(b).prop[0] = ("i", Arr.da("i", i.ravel()))
        for strato in g.figli:                                  # certi corpi Rocketbox ne hanno due
            if strato.nome == "LayerElementColor":
                strato.f("ColorIndex").prop[0] = ("i", Arr.da("i", np.zeros(len(t) * 3)))
        g.f("LayerElementMaterial").f("Materials").prop[0] = ("i", Arr.da("i", mat))
        for o in self.fbx.oggetti:
            if o.nome == "Deformer" and o.p(2) == "Cluster" and o.f("Indexes") is not None:
                osso = self._cluster[o.id]
                k = nomi.index(osso) if osso in nomi else -1
                i = np.where(w[:, k] > 1e-4)[0] if k >= 0 else np.zeros(0, int)
                p = w[i, k] if k >= 0 else np.zeros(0)
                if len(i) == 0:                             # Unity vuole almeno una voce
                    i, p = np.array([0]), np.array([0.0])
                o.f("Indexes").prop[0], o.f("Weights").prop[0] = ("i", Arr.da("i", i)), ("d", Arr.da("d", p))


def normali(v, t, vicine=0.0, solo=None):
    """Normali per vertice; con 'vicine' si mediano anche coi vertici entro quei metri che guardano dalla stessa parte."""
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, t[:, k], -f)
    if vicine > 0:
        i = np.where(solo)[0] if solo is not None else np.arange(len(v))
        q, a = v[i], n[i]
        u = a / np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]
        for k in range(0, len(i), 512):
            d = np.linalg.norm(q[k:k + 512, None] - q[None], axis=2)
            peso = np.clip(1 - d / vicine, 0, 1) * np.clip(u[k:k + 512] @ u.T, 0, 1) ** 2
            n[i[k:k + 512]] = peso @ a
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
