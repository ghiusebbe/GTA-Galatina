"""Le modifiche dell'officina di Don Mimmo, fatte su misura per ogni auto: alettoni, motori a vista, strisce, passaruota, scarichi, neon...

I modelli delle auto non hanno questi pezzi. Qui si misura la carrozzeria di ognuna coi raggi (dove finisce il tetto, dov'è il
cofano, quanto è alto il sottoporta) e ci si costruisce sopra il pezzo giusto. Quali pezzi, e per quali auto, lo dice il catalogo
Resources/Salento/modifiche.json; le forme sono qui e in Tools/modifiche_pezzi.py. Esce un file per auto, che il gioco apre solo
quando serve (Core/ModificheAuto.cs): il traffico non lo carica mai e gli FBX non si toccano.

  Assets/Salento/Resources/Salento/VeicoliModifiche/<n>.bytes      i pezzi di quell'auto
  Assets/Salento/Resources/Salento/VeicoliModifiche/cerchi.bytes   le ruote intere coi cerchi nuovi, uguali per tutti (raggio 1, larghezza 1)

Le misure sono nel sistema delle ruote, come in Tools/veicoli_lontani.py: centro delle quattro ruote, x a destra, y avanti, z su
(nel file y e z sono scambiate, come le vuole Unity). Colori nei vertici e categorie sono gli stessi di VeicoloLontano.shader.

Uso (da rilanciare quando si rifà un'auto; senza numeri fa solo quelle cambiate, "tutte" le rifà tutte):
  blender -b --python Tools/modifiche_veicoli.py -- [numeri... | tutte]
  blender -b --python Tools/modifiche_veicoli.py -- cerchi
  blender -b --python Tools/modifiche_veicoli.py -- anteprima <immagine.png> <numero> [pezzi del catalogo, senza "Mod_Opt_", con le virgole] [vista] [r,g,b]
"""
import glob
import json
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veicoli_lontani as vl  # noqa: E402

USCITA = os.path.join(vl.RISORSE, "VeicoliModifiche")
CATALOGO = os.path.join(vl.RISORSE, "modifiche.json")
MAGIA, VERSIONE = b"VMOD", 2
FISSO, LUCE, ROSSO, VETRO, VERNICE = vl.FISSO, vl.LUCE, vl.ROSSO, vl.VETRO, vl.VERNICE

# Quello che su un mezzo non ci va: tetto già occupato dalle barre, la spider del 1956,
# i passaruota larghi che l'Epsilon ha già di suo
TETTO = {"portapacchi", "mare", "box", "barra_fari", "Mod_Opt_PresaTetto"}
SENZA = {"404": TETTO, "424": TETTO, "466": {"Mod_Opt_Passaruota"}, "507": {"Mod_Opt_Spoiler", "Mod_Opt_SpoilerBiplano", "Mod_Opt_SpoilerAlto"}}

NERO, GRIGIO, BIANCO = (0.10, 0.10, 0.11), (0.42, 0.43, 0.45), (1.0, 1.0, 1.0)


PASSO = 0.0003                   # le posizioni si scrivono in interi, a passi di tre decimi di millimetro


def testata(path):
    """Impronta del modello e nomi dei pezzi, senza numpy: la usa Tools/validate_salento.py."""
    with open(path, "rb") as f:
        d = f.read()
    if d[:4] != MAGIA or d[4] != VERSIONE:
        raise ValueError("formato sconosciuto")
    impronta, d, nomi, p = d[5:37].hex(), zlib.decompress(d[37:], -15), [], 49
    for _ in range(d[48]):
        ln = d[p]
        nomi.append(d[p + 1:p + 1 + ln].decode())
        nv, ni = struct.unpack_from("<HI", d, p + 1 + ln)
        p += 7 + ln + nv * 13 + ni * 2
    if p != len(d):
        raise ValueError("file di lunghezza sbagliata")
    return impronta, nomi


def leggi(path):
    """Rilegge un .bytes: {impronta, ruote, pezzi: {nome: {pos, nor, col, tri}}}. Stesso formato di ModificheAuto.Leggi.
    Dopo l'impronta è tutto compresso (deflate); di ogni pezzo si scrivono le differenze fra un vertice e il successivo, una colonna
    alla volta e i byte bassi prima degli alti: così il file viene la metà."""
    import numpy as np
    with open(path, "rb") as f:
        d = f.read()
    if d[:4] != MAGIA or d[4] != VERSIONE:
        raise ValueError("formato sconosciuto")
    r, p = {"impronta": d[5:37].hex(), "ruote": [], "pezzi": {}}, 0
    d = zlib.decompress(d[37:], -15)

    def colonna(n):
        nonlocal p
        b = np.frombuffer(d, "u1", 2 * n, p).astype("u2")
        p += 2 * n
        return np.cumsum(b[:n] | b[n:] << 8, dtype="u2")

    def corta(n, k, tipo):
        nonlocal p
        b = np.frombuffer(d, "u1", n * k, p).reshape(k, n)
        p += n * k
        return np.cumsum(b, axis=1, dtype="u1").astype(tipo).T
    for _ in range(4):
        r["ruote"].append(struct.unpack_from("<3f", d, p))
        p += 12
    n = d[p]
    p += 1
    for _ in range(n):
        ln = d[p]
        nome = d[p + 1:p + 1 + ln].decode()
        p += 1 + ln
        nv, ni = struct.unpack_from("<HI", d, p)
        p += 6
        q = {"pos": [tuple(v) for v in (np.stack([colonna(nv).astype("i2") for _ in range(3)], 1) * PASSO).tolist()]}
        q["nor"] = [tuple(c / 127 for c in v) for v in corta(nv, 3, "i1").tolist()]
        q["col"] = [tuple(v) for v in corta(nv, 4, "u1").tolist()]
        q["tri"] = [tuple(v) for v in colonna(ni).reshape(-1, 3).tolist()]
        r["pezzi"][nome] = q
    if p != len(d):
        raise ValueError("file di lunghezza sbagliata")
    return r


def scrivi(path, impronta, ruote, pezzi):
    """pezzi: {nome: [(tre punti, tre normali, tre colori rgba 0-255)]} nel sistema x destra, y avanti, z su."""
    import numpy as np

    def colonna(v):
        v = np.array(v, "i4").astype("u2")
        b = np.diff(v, prepend=v[:1] * 0).astype("<u2").tobytes()
        return b[0::2] + b[1::2]
    corpo = b"".join(struct.pack("<3f", *r) for r in ruote) + bytes([len(pezzi)])
    for nome, tri in pezzi.items():
        vert, indici, ind = [], {}, []
        for pts, nor, col in tri:
            qui = []
            for i in (0, 2, 1):                     # y e z si scambiano: il giro dei vertici si inverte
                p, n, c = pts[i], nor[i], col[i]
                k = (round(p[0] / PASSO), round(p[2] / PASSO), round(p[1] / PASSO), round(n[0] * 127), round(n[2] * 127), round(n[1] * 127), *c)
                if k not in indici:
                    indici[k] = len(vert)
                    vert.append(k)
                qui.append(indici[k])
            if len({vert[i][:3] for i in qui}) == 3:
                ind += qui
        if len(vert) > 65000:
            raise ValueError("%s: troppi vertici" % nome)
        v = np.array(vert, "i4")
        if abs(v[:, :3]).max() > 32767:
            raise ValueError("%s: troppo grande" % nome)
        b = nome.encode()
        corpo += bytes([len(b)]) + b + struct.pack("<HI", len(vert), len(ind)) + b"".join(colonna(v[:, i]) for i in range(3))
        corpo += np.diff(v[:, 3:].T.astype("u1"), axis=1, prepend=0).astype("u1").tobytes() + colonna(ind)
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    with open(path, "wb") as f:
        f.write(MAGIA + bytes([VERSIONE]) + bytes.fromhex(impronta) + z.compress(corpo) + z.flush())
    vl.scrivi_meta(path)


# ------------------------------------------------------------------------------------------------ attrezzi

class Pezzo:
    """Un pezzo fatto di solidi: si aggiungono, poi "finito" dà triangoli con normali morbide sotto i 40 gradi."""

    def __init__(self):
        import bmesh
        self.bm = bmesh.new()
        self.tinte = []

    def _tinta(self, col, cat):
        k = (tuple(max(0, min(255, round(c * 255))) for c in col), cat)
        if k not in self.tinte:
            self.tinte.append(k)
        return self.tinte.index(k)

    def solido(self, punti, facce, col, cat=FISSO):
        """Solido chiuso: le facce si girano in fuori da sole. col può essere una funzione dell'indice di faccia."""
        import bmesh
        vv = [self.bm.verts.new(p) for p in punti]
        ff = []
        for i, f in enumerate(facce):
            if len({vv[k] for k in f}) < 3:
                continue
            g = self.bm.faces.new([vv[k] for k in f])
            c, t = col(i) if callable(col) else (col, cat)
            g.material_index = self._tinta(c, t)
            g.smooth = True
            ff.append(g)
        bmesh.ops.recalc_face_normals(self.bm, faces=ff)

    def tubo(self, anelli, col, cat=FISSO, chiuso=False):
        """Pelle fra anelli di punti in ordine; i due capi si tappano, o si saldano se chiuso."""
        n, m = len(anelli[0]), len(anelli)
        punti = [p for a in anelli for p in a]
        facce = []
        for i in range(m if chiuso else m - 1):
            j = (i + 1) % m
            for k in range(n):
                q = (k + 1) % n
                facce.append((i * n + k, i * n + q, j * n + q, j * n + k))
        if not chiuso:
            facce += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        if callable(col):
            tinta, quanti = col, m if chiuso else m - 1
            self.solido(punti, facce, lambda f: tinta(min(f // n, quanti - 1), f % n), cat)
        else:
            self.solido(punti, facce, col, cat)

    def scatola(self, c, d, col, cat=FISSO, smusso=0.0, gira=None):
        """Parallelepipedo di centro c e misure d, coi bordi verticali smussati se serve; gira: matrice 3x3 attorno al centro."""
        from mathutils import Vector
        x, y, z = (k / 2 for k in d)
        s = min(smusso, x * 0.9, y * 0.9)
        base = [(x, y - s), (x - s, y), (-x + s, y), (-x, y - s), (-x, -y + s), (-x + s, -y), (x - s, -y), (x, -y + s)] if s \
            else [(x, y), (-x, y), (-x, -y), (x, -y)]
        strati = [(-z, 0), (z, 0)] if not s else [(-z, s * 0.5), (-z + s * 0.5, 0), (z - s * 0.5, 0), (z, s * 0.5)]
        an = []
        for q, r in strati:
            a = [Vector((bx * (x - r) / x, by * (y - r) / y, q)) for bx, by in base]
            an.append([Vector(c) + (gira @ p if gira else p) for p in a])
        self.tubo(an, col, cat)

    def asta(self, a, b, r, col, cat=FISSO, lati=8, r2=None, fasce=0):
        """Cilindro (o cono) da a a b; col può essere una lista: strisce lungo il giro, o "fasce" anelli alternati."""
        from mathutils import Vector
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        w = d.cross(u)
        passi = max(1, fasce)
        an = []
        for i in range(passi + 1):
            t = i / passi
            q = r + ((r2 if r2 is not None else r) - r) * t
            c = a.lerp(b, t)
            an.append([c + (u * math.cos(2 * math.pi * k / lati) + w * math.sin(2 * math.pi * k / lati)) * q for k in range(lati)])
        if isinstance(col, list):
            self.tubo(an, (lambda i, k: (col[i % len(col)], cat)) if fasce else (lambda i, k: (col[k % len(col)], cat)))
        else:
            self.tubo(an, col, cat)

    def ciambella(self, c, R, r, col, nr=24, ns=10, gira=None):
        from mathutils import Vector
        an = []
        for i in range(nr):
            t = 2 * math.pi * i / nr
            a = []
            for k in range(ns):
                f = 2 * math.pi * k / ns
                p = Vector(((R + r * math.cos(f)) * math.cos(t), (R + r * math.cos(f)) * math.sin(t), r * math.sin(f)))
                a.append(Vector(c) + (gira @ p if gira else p))
            an.append(a)
        self.tubo(an, lambda i, k: (col[(i * len(col) * 4 // nr) % len(col)], FISSO), chiuso=True)

    def sposta(self, matrice):
        """Porta altrove tutto quello che c'è finora."""
        self.bm.transform(matrice)

    def finito(self, angolo=40):
        import bmesh
        import bpy
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.0002)
        me = bpy.data.meshes.new("pezzo")
        self.bm.to_mesh(me)
        self.bm.free()
        me.set_sharp_from_angle(angle=math.radians(angolo))
        me.calc_loop_triangles()
        out = []
        for t in me.loop_triangles:
            c, cat = self.tinte[me.polygons[t.polygon_index].material_index]
            pts = [me.vertices[i].co.copy() for i in t.vertices]
            if (pts[1] - pts[0]).cross(pts[2] - pts[0]).length < 1e-9:
                continue
            out.append((pts, [me.corner_normals[i].vector.copy() for i in t.loops], [(*c, cat)] * 3))
        bpy.data.meshes.remove(me)
        return out


def spazio(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def mediana(v):
    v = sorted(v)
    return v[len(v) // 2]


class Auto:
    """La carrozzeria di un'auto da misurare coi raggi, nel sistema delle ruote."""

    def __init__(self, numero):
        import bpy
        from mathutils import Matrix, Vector
        from mathutils.bvhtree import BVHTree
        self.numero = numero
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(vl.VEICOLI, numero + ".fbx"))
        ob = {o.name: o for o in bpy.data.objects}
        ruote = [ob["Ruota%d" % i] for i in range(4)]
        w = [r.matrix_world.translation.copy() for r in ruote]
        centro = sum(w, Vector()) / 4
        av = (w[0] + w[1] - w[2] - w[3]) / 2
        av.z = 0
        av.normalize()
        su = Vector((0, 0, 1))
        assi = Matrix((av.cross(su), av, su))
        self.matrice = assi.to_4x4() @ Matrix.Translation(-centro)

        nomi = [m.name for o in ob.values() if o.type == "MESH" for m in o.data.materials if m]
        self.tinta = next((v for v in vl.VERNICI if any(n.startswith(v) for n in nomi)), None)
        self.tri, self.parti = [], {}
        gomme = [[] for _ in range(4)]
        for o in ob.values():
            if o.type != "MESH" or vl.re.match(r"Mod_Opt_|Mod_Spoiler|Targhe", o.name):
                continue
            me, mw = o.data, self.matrice @ o.matrix_world
            me.calc_loop_triangles()
            rov = mw.determinant() < 0
            pt = [mw @ v.co for v in me.vertices]
            nm = mw.to_3x3().inverted().transposed()
            q, r = o, None
            while q:
                if q.name[:5] == "Ruota":
                    r = int(q.name[5])
                q = q.parent
            if r is not None:
                gomme[r] += pt
                continue
            self.parti[o.name] = pt
            for t in me.loop_triangles:
                idx, lo = list(t.vertices), list(t.loops)
                if rov:
                    idx.reverse()
                    lo.reverse()
                a, b, c = (pt[i] for i in idx)
                n = (b - a).cross(c - a)
                if n.length < 1e-10:
                    continue
                m = me.materials[t.material_index].name if me.materials and me.materials[t.material_index] else ""
                self.tri.append(((a, b, c), n.normalized(), m, o.name, [(nm @ me.corner_normals[i].vector).normalized() for i in lo]))
        vv = [p for t in self.tri for p in t[0]]
        self.bvh = BVHTree.FromPolygons(vv, [(i, i + 1, i + 2) for i in range(0, len(vv), 3)])
        fuori = [t for t in self.tri if t[3] != "Interni"]
        vv = [p for t in fuori for p in t[0]]
        self.lo = Vector([min(p[i] for p in vv) for i in range(3)])
        self.hi = Vector([max(p[i] for p in vv) for i in range(3)])

        # ruote: raggio, faccia interna ed esterna rispetto al perno (0 se la ruota non ha forma, come la seconda davanti dell'Ape)
        self.perni = [self.matrice @ p for p in w]
        self.ruote = []
        for i in range(4):
            if not gomme[i]:
                self.ruote.append((0.0, 0.0, 0.0))
                continue
            c = self.perni[i]
            x = [p.x - c.x for p in gomme[i]]
            self.ruote.append((max(abs(p.z - c.z) for p in gomme[i]), min(x), max(x)))
        self.r_ant = max(self.ruote[0][0], self.ruote[1][0])
        self.r_post = max(self.ruote[2][0], self.ruote[3][0])
        self.y_ant, self.y_post = (self.perni[0].y + self.perni[1].y) / 2, (self.perni[2].y + self.perni[3].y) / 2
        self.terra = (self.perni[0].z - self.r_ant + self.perni[2].z - self.r_post) / 2
        self.mezza = mediana([abs(p.x) for n in ("Scocca",) for p in self.parti.get(n, []) if abs(p.x) > self.hi.x * 0.7] or [self.hi.x])

    def raggio(self, o, d):
        """Primo pezzo colpito: (punto, normale rivolta contro il raggio, materiale, parte) o None."""
        from mathutils import Vector
        o, d = Vector(o), Vector(d)
        p, _, i, _ = self.bvh.ray_cast(o, d)
        if p is None:
            return None
        t = self.tri[i]
        return p, (t[1] if t[1].dot(d) < 0 else -t[1]), t[2], t[3]

    def sopra(self, x, y):
        return self.raggio((x, y, self.hi.z + 1), (0, 0, -1))

    def alto(self, x, y, altrimenti=None):
        """Altezza della carrozzeria vista da sopra, senza farsi ingannare da antenne e tergicristalli (mediana di punti vicini)."""
        v = [h[0].z for h in (self.sopra(x + dx, y + dy) for dx in (-0.02, 0.0, 0.02) for dy in (-0.012, 0.012)) if h]
        return mediana(v) if v else altrimenti

    def lato(self, y, z, s):
        h = self.raggio((s * (self.hi.x + 1), y, z), (-s, 0, 0))
        return h[0].x * s if h and h[0].x * s > self.mezza * 0.6 else None

    def vetro(self, nome):
        """(y del bordo basso, y del bordo alto, z basso, z alto) di parabrezza o lunotto, vicino alla mezzeria; None se non c'è."""
        pp = [p for p in self.parti.get(nome, []) if abs(p.x) < self.mezza * 0.45]
        if len(pp) < 3:
            return None
        b, a = min(pp, key=lambda p: p.z), max(pp, key=lambda p: p.z)
        return b.y, a.y, b.z, a.z

    def lunotto(self):
        """(y del bordo basso, y del bordo alto) del vetro dietro. Dove non è un pezzo a sé si cerca coi raggi; se è in piedi vale il bordo del tetto."""
        v = self.vetro("Vetro_Lunotto")
        if v:
            return v[:2]
        yy = [self.lo.y + 0.02 * i for i in range(int((self.y_ant - self.lo.y) / 0.02))]
        hh = [self.sopra(0.06, y) for y in yy]
        vetri = [y for y, h in zip(yy, hh) if h and h[2].startswith("vetro") and y < (self.y_ant + self.y_post) / 2]
        if vetri:
            cima = vetri[0]
            for y in vetri:
                if y - cima > 0.07:
                    break
                cima = y
            if cima - vetri[0] > 0.10:
                return vetri[0], cima
        tetto = max(h[0].z for h in hh if h)
        y = next((y for y, h in zip(yy, hh) if h and h[0].z > tetto - 0.07), None)
        return (y, y) if y is not None else None


# ------------------------------------------------------------------------------------------------ i pezzi

def ponte(a):
    """Il bagagliaio, se è piano o quasi: (y poco avanti alla coda, altezza, mezza larghezza utile). None per le due volumi."""
    lun, coda = a.lunotto(), a.lo.y
    y0 = coda + 0.13
    zc = a.alto(0.06, y0)
    if zc is None:
        return None
    base = lun[0] if lun else a.y_post
    zb = a.alto(0.06, min(base - 0.04, a.y_post + 0.6))
    h = a.sopra(0.06, y0 + 0.25)
    piano = h and not h[2].startswith("vetro") and abs(h[0].z - zc) < 0.08 and a.hi.z - zc > 0.25
    if base - coda > 0.30 and zc - a.terra > 0.55 and (piano or zb is not None and abs(zb - zc) < 0.22):
        w = min(a.mezza * 0.93, 0.78)
        return y0, max(a.alto(x, y0, zc) for x in (0.06, -0.06, w * 0.5)), w
    return None


def alettone(a):
    """Alettone da gara sul bagagliaio per chi ce l'ha, spoiler in fondo al tetto per le due volumi."""
    p = Pezzo()
    q = ponte(a)
    if q:
        y, zc, w = q
        z, y = zc + 0.19, y + 0.02
        anelli = []
        for x in spazio(-w, w, 13):
            k = abs(x) / w
            dz, dy = -0.022 * k ** 3, 0.03 * k * k
            anelli.append([(x, y + dy + fy, z + dz + fz) for fy, fz in
                           ((0.125, -0.012), (0.10, 0.004), (0.02, 0.016), (-0.07, 0.030), (-0.125, 0.052), (-0.125, 0.044), (-0.05, 0.010), (0.05, -0.012), (0.11, -0.020))])
        p.tubo(anelli, BIANCO, VERNICE)
        for s in (1, -1):
            x = s * w
            prof = [(0.15, -0.055), (0.165, -0.005), (0.10, 0.045), (-0.14, 0.085), (-0.165, 0.075), (-0.155, -0.03), (-0.10, -0.06)]
            p.tubo([[(x + s * d, y + 0.03 + fy, z - 0.02 + fz) for fy, fz in prof] for d in (-0.004, 0.012)], NERO)
            xs = s * w * 0.52
            piede = a.alto(xs, y + 0.03, zc) - 0.015
            p.tubo([[(xs + dx, y + fy, piede) for dx, fy in ((-0.011, 0.10), (0.011, 0.10), (0.011, -0.05), (-0.011, -0.05))],
                    [(xs + dx, y + fy, z + 0.002) for dx, fy in ((-0.008, 0.05), (0.008, 0.05), (0.008, -0.055), (-0.008, -0.055))]], NERO)
        return p.finito()

    # spoiler sul tetto: attacca sul bordo sopra il lunotto e continua la linea del tetto
    lun = a.lunotto()
    if not lun:
        return None
    y = lun[1] + 0.015
    zr = a.alto(0.06, y + 0.03)
    if zr is None or zr - a.terra < 0.8:
        return None
    w = 0.0
    for i in range(1, 60):
        x = i * 0.015
        h = a.sopra(x, y + 0.05)
        if not h or h[0].z < zr - 0.09:
            break
        w = x
    w = max(0.36, w - 0.015)
    lunga = 0.21
    zz = {x: a.alto(x, y + 0.05, zr) for x in spazio(-w, w, 13)}
    pend = max(-0.10, min(0.02, (zr - a.alto(0.06, y + 0.30, zr)) / 0.27))     # il tetto scende verso dietro: il labbro lo segue, ma meno
    anelli = []
    for x in spazio(-w, w, 13):
        k = abs(x) / w
        l = lunga * (1 - 0.22 * k ** 4)
        z = zz[x]
        giu = pend * 0.5 * l
        anelli.append([(x, y + 0.075, z - 0.006), (x, y + 0.055, z + 0.010), (x, y - l * 0.45, z + 0.022 + giu), (x, y - l, z + 0.034 + giu),
                       (x, y - l - 0.004, z + 0.022 + giu), (x, y - l * 0.5, z - 0.014 + giu), (x, y - 0.005, z - 0.03)])
    p.tubo(anelli, BIANCO, VERNICE)
    zl = zz[min(zz, key=abs)] + 0.024 + pend * 0.5 * lunga
    p.scatola((0, y - lunga - 0.002, zl + 0.001), (0.30, 0.014, 0.013), (0.55, 0.03, 0.03), ROSSO)
    for s in (1, -1):
        z = zz[min(zz, key=lambda q: abs(q - s * w))]
        prof = [(0.07, 0.004), (0.05, 0.026), (-lunga * 0.80, 0.046 + pend * 0.1), (-lunga * 0.86, 0.02), (-lunga * 0.62, -0.055), (-0.02, -0.055)]
        p.tubo([[(s * (w + d), y + fy, z + fz) for fy, fz in prof] for d in (-0.012, 0.006)], NERO)
    return p.finito()


def minigonne(a):
    """Sottoporta sportivo fra le ruote: segue il fianco, sporge in basso e finisce con un labbro nero."""
    y0, y1 = a.y_post + a.r_post * 1.16 + 0.03, a.y_ant - a.r_ant * 1.16 - 0.03
    if y1 - y0 < 0.6:
        return None
    porte = [min(p.z for p in pp) for n, pp in a.parti.items() if n in ("Porta0", "Porta1")]
    p, fatti = Pezzo(), 0
    for s in (1, -1):
        staz = []
        for y in [y0, y0 + 0.09] + spazio(y0 + 0.22, y1 - 0.22, 9) + [y1 - 0.09, y1]:
            z = a.terra + 0.07
            while z < a.terra + 0.55 and a.lato(y, z, s) is None:
                z += 0.01
            staz.append((y, z))
        zb = mediana([z for _, z in staz])
        if zb > a.terra + 0.5:
            continue
        cima = zb + 0.095
        if porte:
            cima = max(zb + 0.035, min(cima, min(porte) + 0.012))
        sotto = max(a.terra + 0.085, zb - 0.055)
        anelli = []
        for i, (y, _) in enumerate(staz):
            xs = [a.lato(y, z, s) for z in (cima, cima - 0.02, zb + 0.03, zb + 0.015)]
            xs = [x for x in xs if x]
            if not xs:
                continue
            xc, xm = a.lato(y, cima, s) or max(xs), max(xs)
            capo = min(i, len(staz) - 1 - i)                     # ai capi si assottiglia, senza finire di netto contro la ruota
            f = (0.002, 0.040, 0.036)[min(capo, 2)]
            anelli.append([(s * (xc - 0.012), y, cima), (s * (xm + 0.008), y, cima - 0.006), (s * (xm + f * 0.55), y, (cima + sotto) / 2 + 0.01),
                           (s * (xm + f), y, sotto + 0.026), (s * (xm + f + 0.012), y, sotto + 0.022), (s * (xm + f + 0.010), y, sotto),
                           (s * (xm - 0.09), y, sotto), (s * (xm - 0.09), y, cima - 0.01)])
        if len(anelli) < 5:
            continue
        p.tubo(anelli, lambda i, k: (NERO, FISSO) if k in (3, 4, 5, 6) else (BIANCO, VERNICE))
        fatti += 1
    return p.finito(35) if fatti == 2 else None


def cofano(a):
    """La parte buona del cofano, verniciata e piana: (y dietro, y davanti). None se è troppo corto o in piedi."""
    par = a.vetro("Vetro_Parabrezza")
    if not par:
        return None
    dietro = par[0] + 0.05
    davanti = dietro
    while davanti < a.hi.y:
        h = a.sopra(0.03, davanti + 0.02)
        if not h or h[1].z < 0.88 or not h[2].startswith(a.tinta or "-"):
            if davanti - dietro > 0.10:
                break
            dietro = davanti + 0.04      # griglia dei tergicristalli: il cofano comincia più avanti
        davanti += 0.02
    return None if davanti - dietro < 0.36 or a.hi.y - davanti > 0.7 else (dietro, davanti)


def presa(a):
    """Presa d'aria in mezzo al cofano."""
    q = cofano(a)
    if not q or q[1] - q[0] < 0.42:
        return None
    lungo = q[1] - q[0]
    l = min(0.58, lungo * 0.62)
    p = Pezzo()
    una_presa(a, p, 0.0, min(0.23, a.mezza * 0.30), q[0] + (lungo - l) * 0.42, l)
    return p.finito()


def una_presa(a, p, xc, w, y0, l, k_alta=1.0):
    """Presa d'aria larga 2w e lunga l, con la bocca nera verso il muso. Segue la bombatura della lamiera."""
    zeta = {}

    def z(x, y):
        k = (round(x, 3), round(y, 3))
        if k not in zeta:
            zeta[k] = a.alto(xc + x, y, a.alto(xc + 0.03, y, 0))
        return zeta[k]
    anelli = []
    tt = [0, 0.12, 0.3, 0.55, 0.8, 0.95, 1.0]
    prof = [(-1, 0), (-0.93, 0.62), (-0.78, 0.93), (-0.4, 1.0), (0, 1.02), (0.4, 1.0), (0.78, 0.93), (0.93, 0.62), (1, 0)]
    alza = lambda t: 0.014 + k_alta * 0.054 * (t * t * (3 - 2 * t))        # parte già più alta della pellicola delle strisce
    for t in tt:
        y = y0 + l * t
        q = w * (0.80 + 0.20 * t)
        zc = max(z(x * q, y) for x in (-0.6, 0.03, 0.6))
        anelli.append([(xc + x * q, y, (z(x * q, y) - 0.008) if h == 0 else zc * h + z(x * q, y) * (1 - h) + alza(t) * h) for x, h in prof]
                      + [(xc + x * q, y, z(x * q, y) - 0.02) for x in (0.5, 0, -0.5)])
    p.tubo(anelli, BIANCO, VERNICE)
    # la bocca: un tappo nero appena rientrato dentro un labbro in tinta
    y, q = y0 + l + 0.0015, w * 0.90
    zc = max(z(x * w, y0 + l) for x in (-0.6, 0.03, 0.6))
    bocca = [(-0.96, 0.14), (-0.86, 0.60), (-0.72, 0.80), (0, 0.86), (0.72, 0.80), (0.86, 0.60), (0.96, 0.14)]
    p.tubo([[(xc + x * q, y + d, z(x * q, y0 + l) * (1 - h) + zc * h + alza(1) * h) for x, h in bocca] for d in (-0.02, 0.0)], NERO)
    for x in (-0.33, 0.33) if w > 0.12 else (0.0,):
        zb = z(x * q, y0 + l)
        p.scatola((xc + x * q, y + 0.001, (zb + zc) / 2 + alza(1) * 0.45), (0.010, 0.010, alza(1) * 0.72), GRIGIO)


def coperto(a, p, n):
    """Un vetro o un fregio appoggiato sulla lamiera: lì la pellicola spunterebbe da sopra."""
    return a.bvh.ray_cast(p + n * 0.0005, n, 0.015)[0] is not None


def tricolore(a):
    k = a.mezza / 0.80
    return strisce(a, [(-0.215 * k, -0.075 * k, (0.02, 0.42, 0.18)), (-0.070 * k, 0.070 * k, (0.95, 0.94, 0.91)), (0.075 * k, 0.215 * k, (0.76, 0.07, 0.09))])


def strisce(a, bande=None):
    """Le due strisce da corsa su cofano, tetto e bagagliaio: una pellicola a 3,5 mm dalla vernice, ritagliata sulla carrozzeria.
    bande: (x da, x a, colore) di ognuna."""
    from mathutils import Vector
    if not a.tinta:
        return None
    if not bande:
        k = a.mezza / 0.80
        bande = [(s * x0 * k, s * x1 * k, (1, 1, 1)) if s > 0 else (-x1 * k, -x0 * k, (1, 1, 1)) for x0, x1 in ((0.045, 0.235), (0.262, 0.280)) for s in (1, -1)]
    su, avanti = Vector((0, 0, 1)), Vector((0, 1, 0))
    out = []

    def taglia(poli, x, tieni_sopra, asse=0):
        r = []
        for i in range(len(poli)):
            p, q = poli[i], poli[(i + 1) % len(poli)]
            dp, dq = p[0][asse] - x, q[0][asse] - x
            if not tieni_sopra:
                dp, dq = -dp, -dq
            if dp >= 0:
                r.append(p)
            if (dp > 0) != (dq > 0) and abs(dp - dq) > 1e-9:
                t = dp / (dp - dq)
                r.append((p[0].lerp(q[0], t), p[1].lerp(q[1], t)))
        return r

    def posa(tr, n, col, giro=0):
        (p, q, r), m = (v[0] for v in tr), [v[1] for v in tr]
        if (q - p).cross(r - p).length < 1e-7:
            return
        c = (p + q + r) / 3
        cop = [coperto(a, x, n) for x in (c, c.lerp(p, 0.8), c.lerp(q, 0.8), c.lerp(r, 0.8), c.lerp((p + q) / 2, 0.8), c.lerp((q + r) / 2, 0.8), c.lerp((r + p) / 2, 0.8))]
        if any(cop) and not all(cop) and giro < 4:           # coperto a metà: si divide
            h = [((x[0] + y[0]) / 2, (x[1] + y[1]) / 2) for x, y in ((tr[0], tr[1]), (tr[1], tr[2]), (tr[2], tr[0]))]
            for t in ((tr[0], h[0], h[2]), (h[0], tr[1], h[1]), (h[2], h[1], tr[2]), (h[0], h[1], h[2])):
                posa(t, n, col, giro + 1)
        elif not any(cop):
            out.append(([v[0] + v[1].normalized() * 0.0035 for v in tr], [v.normalized() for v in m], [(*(round(255 * c) for c in col), VERNICE)] * 3))
    larga, basso = max(b[1] for b in bande), a.terra + 0.50
    for pts, n, mat, parte, nn in a.tri:
        if parte != "Scocca" and parte != "DettagliScocca" or not mat.startswith(a.tinta):
            continue
        if n.z < 0.12 and abs(n.y) < 0.55 or n.z < -0.25:
            continue
        if min(p.x for p in pts) > larga or max(p.x for p in pts) < -larga:
            continue
        if max(p.z for p in pts) < basso:
            continue
        c = (pts[0] + pts[1] + pts[2]) / 3
        o = c + n * 0.004
        dirz = [n, (n + su).normalized(), (n + avanti * (1 if n.y >= 0 else -1) * 0.8).normalized()]
        if all(a.bvh.ray_cast(o, d)[0] is not None for d in dirz if d.dot(n) > 0.1):
            continue
        nn = [m if m.dot(n) > 0.3 else n for m in nn]
        for x0, x1, col in bande:
            q = taglia(list(zip(pts, nn)), x0, True)
            q = taglia(q, x1, False) if len(q) > 2 else q
            q = taglia(q, basso, True, 2) if len(q) > 2 else q
            for i in range(1, len(q) - 1):
                posa((q[0], q[i], q[i + 1]), n, col)
    area = sum((t[0][1] - t[0][0]).cross(t[0][2] - t[0][0]).length / 2 for t in out)
    return out if area > 0.25 else None


def tetto(a):
    """Il piano del tetto dove poggia il portapacchi: (y dietro, y davanti, mezza larghezza) o None se è aperto o troppo corto."""
    par, lun = a.vetro("Vetro_Parabrezza"), a.lunotto()
    if not par:
        return None
    y1 = par[1] - 0.10
    zt = a.alto(0.05, y1 - 0.08)
    if zt is None or zt < par[3] - 0.06:
        return None
    y0 = y1
    while y0 > a.lo.y:
        h = a.sopra(0.05, y0 - 0.02)
        if not h or h[1].z < 0.90 or h[0].z < zt - 0.14 or h[2].startswith(("vetro", "interni", "fodera")) or h[3] == "Interni":
            break
        y0 -= 0.02
    if lun:
        y0 = max(y0, lun[1] + 0.06)
    if y1 - y0 < 0.42:
        return None
    ym, w = (y0 + y1) / 2, 0.0
    zc = a.alto(0.05, ym)
    for i in range(1, 80):
        h = a.sopra(i * 0.015, ym)
        if not h or h[0].z < zc - 0.075 or h[1].z < 0.75:
            break
        w = i * 0.015
    return (y0, y1, w) if w > 0.24 else None


def piano_portapacchi(a):
    """Dove sta il portapacchi: (y dietro, y davanti, mezza larghezza, altezza delle traverse, lunghezza)."""
    t = tetto(a)
    if not t:
        return None
    y0, y1, w = t
    lungo = min(1.25, (y1 - y0) * 0.86)
    ym = (y0 + y1) / 2
    ya, yb = ym - lungo / 2, ym + lungo / 2
    w = min(w * 0.90, 0.54)
    z = max(a.alto(x, y, -9) for x in (0.03, w * 0.5, w * 0.9) for y in spazio(ya, yb, 6)) + 0.048
    return ya, yb, w, z, lungo


def portapacchi(a):
    q = piano_portapacchi(a)
    if not q:
        return None
    ya, yb, w, z, lungo = q
    p = Pezzo()
    ferro = (0.52, 0.53, 0.55)
    traverse = [ya + lungo * 0.10, yb - lungo * 0.10]
    for y in traverse:                                                    # due traverse coi piedini sul bordo del tetto
        p.asta((-w, y, z), (w, y, z), 0.012, NERO)
        for s in (1, -1):
            zz = a.alto(s * w * 0.96, y, z - 0.09)
            p.scatola((s * w * 0.96, y, (zz + z) / 2), (0.035, 0.07, z - zz + 0.012), NERO, smusso=0.008)
    for i in range(7):                                                    # listelli per il lungo
        x = -w * 0.90 + w * 1.80 * i / 6
        p.asta((x, ya, z + 0.018), (x, yb, z + 0.018), 0.007, ferro, lati=6)
    zr = z + 0.085                                                        # ringhierina
    r = w * 0.94
    ang = [(-r, ya), (r, ya), (r, yb), (-r, yb)]
    for i in range(4):
        q, k = ang[i], ang[(i + 1) % 4]
        for h in (z + 0.018, zr):
            p.asta((*q, h), (*k, h), 0.009, ferro, lati=6)
        p.asta((*q, z + 0.01), (*q, zr), 0.009, ferro, lati=6)
        m = ((q[0] + k[0]) / 2, (q[1] + k[1]) / 2)
        p.asta((*m, z + 0.01), (*m, zr), 0.007, ferro, lati=6)
    return p.finito()


def mare(a):
    """Domenica al mare, da legare sul portapacchi: ombrellone chiuso, frigo, sdraio piegate, ciambella."""
    from mathutils import Matrix
    q = piano_portapacchi(a)
    if not q:
        return None
    ya, yb, w, z = q[0] + 0.03, q[1] - 0.03, q[2] * 0.86, q[3] + 0.026
    p = Pezzo()
    l, k = yb - ya, min(1.0, w / 0.46)
    rosso, crema, blu, giallo = (0.72, 0.06, 0.05), (0.90, 0.86, 0.76), (0.05, 0.24, 0.58), (0.92, 0.62, 0.05)
    verde, rosa = (0.05, 0.42, 0.24), (0.88, 0.22, 0.42)
    # ombrellone a spicchi, di traverso alla ciambella: sporge un po' dietro
    x = -w + 0.075
    lo = min(1.55, l * 1.18)
    c = (ya + yb) / 2 - 0.02
    p.asta((x, c + lo / 2 - 0.20, z + 0.07), (x, c - lo / 2 + 0.10, z + 0.07), 0.030, [rosso, crema], lati=12, r2=0.072)
    p.asta((x, c - lo / 2 + 0.10, z + 0.07), (x, c - lo / 2 + 0.02, z + 0.07), 0.072, [rosso, crema], lati=12, r2=0.045)
    p.asta((x, c + lo / 2 - 0.20, z + 0.07), (x, c + lo / 2, z + 0.07), 0.016, (0.80, 0.80, 0.78))
    p.asta((x, c - lo / 2 + 0.02, z + 0.07), (x, c - lo / 2 - 0.05, z + 0.07), 0.012, (0.80, 0.80, 0.78))
    # frigo rigido, blu col coperchio bianco
    fx, fy, fz = 0.30 * k, min(0.42, l * 0.42), 0.27
    cx, cy = w - fx / 2 - 0.02, yb - fy / 2 - 0.02
    p.scatola((cx, cy, z + fz * 0.38), (fx, fy, fz * 0.76), blu, smusso=0.02)
    p.scatola((cx, cy, z + fz * 0.86), (fx + 0.014, fy + 0.014, fz * 0.20), (0.92, 0.92, 0.90), smusso=0.024)
    for s in (1, -1):
        p.asta((cx, cy + s * (fy / 2 + 0.012), z + fz * 0.55), (cx, cy + s * (fy / 2 + 0.012), z + fz + 0.03), 0.009, (0.92, 0.92, 0.90), lati=6)
    p.asta((cx, cy - fy / 2 - 0.012, z + fz + 0.03), (cx, cy + fy / 2 + 0.012, z + fz + 0.03), 0.011, (0.92, 0.92, 0.90), lati=6)
    # due sdraio piegate, stese una sull'altra, di tela a righe
    sx, sy = min(0.42, 2 * w - 0.26), min(0.95, l * 0.92)
    dx = w - sx / 2 - 0.03
    ds = ya + sy / 2 + 0.01 if l * 0.42 + sy > l else yb - fy - sy / 2 - 0.05
    ds = max(ya + sy / 2, ds)
    sotto = ds + sy / 2 > cy - fy / 2                                     # non c'è posto dietro al frigo: la ciambella va sopra
    lung = min(sy, cy - fy / 2 - ya - 0.03)
    if lung > 0.34:
        ds = ya + lung / 2 + 0.01
        for j, (c1, c2) in enumerate(((verde, crema), (giallo, crema))):
            zz = z + 0.022 + j * 0.05
            n = 9
            for i in range(n):
                q = sx / n
                p.scatola((dx - sx / 2 + q * (i + 0.5), ds, zz), (q, lung * 0.94, 0.018), c1 if i % 2 == 0 else c2)
            for s in (1, -1):
                p.asta((dx + s * sx / 2, ds - lung / 2, zz), (dx + s * sx / 2, ds + lung / 2, zz), 0.013, (0.55, 0.34, 0.16), lati=6)
    # la ciambella appoggiata sulle sdraio, inclinata contro il frigo
    R = min(0.27, sx * 0.60, max(0.17, lung * 0.42)) if lung > 0.34 else 0.20 * k
    yy = ds if lung > 0.34 else ya + R + 0.06
    p.ciambella((dx - 0.01, yy, z + 0.155), R, 0.068, [rosa, (0.95, 0.93, 0.90)], gira=Matrix.Rotation(math.radians(9), 3, "X"))
    # due elastici sopra a tutto
    for y in (ya + l * 0.22, yb - l * 0.24):
        alt = z + (0.30 if y > cy - fy / 2 else 0.235)
        pp = [(-w - 0.02, y, z), (-w + 0.03, y, z + 0.15), (dx - sx * 0.45, y, alt), (w - 0.03, y, alt - 0.012), (w + 0.02, y, z)]
        for q, r in zip(pp, pp[1:]):
            p.asta(q, r, 0.006, (0.85, 0.45, 0.04), lati=5)
    return p.finito()


def neon(a):
    """Tubi sotto i bordi della scocca e chiarore a terra. Il rosso del vertice è la forza (la legge NeonAuto.shader), il verde 1 = tubo."""
    p = Pezzo()
    y0, y1 = a.y_post + a.r_post * 1.10, a.y_ant - a.r_ant * 1.10
    z = a.terra + 0.15
    for y in spazio(y0, y1, 5):
        for s in (1, -1):
            zz = a.terra + 0.08
            while zz < a.terra + 0.5 and a.lato(y, zz, s) is None:
                zz += 0.01
            z = max(z, min(zz + 0.004, a.terra + 0.30))
    x = a.mezza - 0.10
    acceso = (1.0, 1.0, 0.0)
    for s in (1, -1):
        p.asta((s * x, y0, z), (s * x, y1, z), 0.014, acceso, lati=6)
    ya, yb = a.lo.y + 0.30, a.hi.y - 0.30
    for y, d in ((ya, -1), (yb, 1)):
        if any(a.raggio((q * x * 0.70, y, z + 0.02), (0, d, 0)) is None for q in (-1, 0.05, 1)):
            continue                                              # niente paraurti che lo nasconda (l'Apetta)
        p.asta((-x * 0.72, y, z + 0.02), (x * 0.72, y, z + 0.02), 0.014, acceso, lati=6)
    out = p.finito()

    # chiarore: anelli attorno alla pianta dell'auto, forti sul bordo e spenti a 85 cm
    zt = a.terra + 0.015
    hx, hy, cy = a.mezza, (a.hi.y - a.lo.y) / 2, (a.hi.y + a.lo.y) / 2

    def giro(d, forza):
        r = max(0.05, 0.30 + d)
        q = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(7):
                g = math.radians(90 * i + 15 * j)
                q.append((sx * (hx - 0.30) + math.cos(g) * r, cy + sy * (hy - 0.30) + math.sin(g) * r, zt))
        return q, round(forza * 255)
    anelli = [giro(-0.55, 0.35), giro(-0.25, 0.70), giro(-0.05, 0.95), giro(0.10, 0.80), giro(0.30, 0.50), giro(0.55, 0.22), giro(0.85, 0.0)]
    su = (0.0, 0.0, 1.0)

    def tri(a_, b_, c_):
        out.append(([v[0] for v in (a_, b_, c_)], [su] * 3, [(v[1], 0, 0, 0) for v in (a_, b_, c_)]))
    primo, f0 = anelli[0]
    n = len(primo)
    for i in range(n):
        tri(((0, cy, zt), f0), (primo[i], f0), (primo[(i + 1) % n], f0))
    for (g1, f1), (g2, f2) in zip(anelli, anelli[1:]):
        for i in range(n):
            j = (i + 1) % n
            tri((g1[i], f1), (g2[i], f2), (g2[j], f2))
            tri((g1[i], f1), (g2[j], f2), (g1[j], f1))
    return out


def ruota(disegno):
    """Una ruota intera, raggio 1 e larghezza 1 (x da -0,5 dentro a +0,5 fuori): gomma ribassata, canale, disco e razze."""
    from mathutils import Matrix, Vector
    p = Pezzo()
    N = 40
    gomma, scuro, ferro = (0.115, 0.115, 0.12), (0.09, 0.09, 0.10), (0.50, 0.50, 0.52)
    disegno = disegno.replace("Mod_Opt_Cerchi", "")
    alta = disegno in ("Bianca", "Fuoristrada")
    rc = 0.655 if alta else 0.735                # raggio del cerchio: più grande di quello di serie, salvo le gomme alte

    def giro(prof, col, cat=FISSO):
        an = [[(x, math.cos(2 * math.pi * i / N) * r, math.sin(2 * math.pi * i / N) * r) for x, r in prof] for i in range(N)]
        p.tubo(an, col, cat, chiuso=True)
    if disegno == "Fuoristrada":                 # tasselli: due file di blocchi sfalsati e le spalle scolpite
        giro([(0.44, rc), (0.50, 0.76), (0.50, 0.88), (0.44, 0.945), (-0.44, 0.945), (-0.50, 0.88), (-0.50, 0.76), (-0.44, rc)], gomma)
        for i in range(22):
            for x, d, l in ((0.33, 0.0, 0.30), (0.0, 0.5, 0.26), (-0.33, 0.0, 0.30)):
                m = Matrix.Rotation(2 * math.pi * (i + d) / 22, 3, "X")
                p.scatola(m @ Vector((x, 0.968, 0)), (l, 0.075, 0.165), gomma, gira=m)
            m = Matrix.Rotation(2 * math.pi * i / 22, 3, "X")
            for s in (1, -1):
                p.scatola(m @ Vector((s * 0.485, 0.905, 0)), (0.05, 0.14, 0.11), gomma, gira=m)
    else:
        giro([(0.44, rc), (0.50, 0.80), (0.485, 0.90), (0.40, 0.985), (0.36, 1.0), (-0.36, 1.0), (-0.40, 0.985), (-0.485, 0.90), (-0.44, rc)], gomma)
    giro([(0.475, rc + 0.012), (0.485, rc - 0.012), (0.45, rc - 0.045), (0.10, rc - 0.07), (-0.44, rc - 0.06), (-0.44, rc)], BIANCO, VERNICE)   # canale e labbro
    giro([(-0.10, 0.56), (-0.10, 0.20), (-0.16, 0.20), (-0.16, 0.56)], ferro)                                                                     # disco del freno
    giro([(-0.30, rc - 0.05), (-0.30, 0.03), (-0.34, 0.03), (-0.34, rc - 0.05)], scuro)                                                          # fondo scuro

    def razza(ang, r0, r1, l0, l1, x0, x1, sp=0.12, torta=0.0):
        """Razza da r0 a r1, larga l0..l1 (mezza), con la faccia esterna da x0 a x1; torta = gradi di avvitamento."""
        an = []
        for t in (0.0, 0.35, 0.7, 1.0):
            r, l, x = r0 + (r1 - r0) * t, l0 + (l1 - l0) * t, x0 + (x1 - x0) * t
            g = ang + math.radians(torta) * t
            c, s = math.cos(g), math.sin(g)
            an.append([(q, c * r - s * d, s * r + c * d) for q, d in ((x - sp, -l), (x - 0.03, -l), (x, -l * 0.62), (x, l * 0.62), (x - 0.03, l), (x - sp, l))])
        p.tubo(an, BIANCO, VERNICE)

    def mozzo(r, x, col=(BIANCO, VERNICE)):
        an = [[(q, math.cos(2 * math.pi * i / 20) * k, math.sin(2 * math.pi * i / 20) * k) for i in range(20)] for q, k in ((x - 0.16, r), (x - 0.02, r), (x, r * 0.86))]
        p.tubo(an, col[0], col[1])
        an = [[(q, math.cos(2 * math.pi * i / 16) * r * 0.42, math.sin(2 * math.pi * i / 16) * r * 0.42) for i in range(16)] for q in (x - 0.01, x + 0.012)]
        p.tubo(an, scuro)
        for i in range(5):
            g = 2 * math.pi * (i + 0.5) / 5
            c = (math.cos(g) * r * 0.66, math.sin(g) * r * 0.66)
            p.asta((x - 0.01, *c), (x + 0.012, *c), r * 0.09, ferro, lati=6)

    def forato(n, rh, q, x0, x1, r0=0.10):
        """Disco con n fori tondi di raggio q messi a rh dal centro; la faccia va da x0 (mozzo) a x1 (bordo)."""
        r1, m, mezzo = rc - 0.03, 20, math.pi / n
        faccia = lambda r: x0 + (x1 - x0) * max(0, min(1, (r - r0) / (r1 - r0))) ** 1.3
        for i in range(n):
            ang, foro, fuori = 2 * math.pi * i / n, [], []
            for k in range(m):
                t = 2 * math.pi * k / m
                d = (math.cos(t), math.sin(t))
                foro.append((rh + d[0] * q, d[1] * q))
                e = q
                while e < 1:                      # fino al bordo dello spicchio di questo foro
                    u, v = rh + d[0] * e, d[1] * e
                    if not (r0 < math.hypot(u, v) < r1 and abs(math.atan2(v, u)) < mezzo):
                        break
                    e += 0.004
                fuori.append((rh + d[0] * e, d[1] * e))
            for r, lato in ((r1, 1), (r1, -1), (r0, 1), (r0, -1)):      # gli angoli dello spicchio, che i raggi saltano: se no restano tagli
                u, v = r * math.cos(mezzo), lato * r * math.sin(mezzo)
                fuori[min(range(m), key=lambda k: math.hypot(fuori[k][0] - u, fuori[k][1] - v))] = (u, v)
            c, s = math.cos(ang), math.sin(ang)
            an = [[(faccia(math.hypot(u, v)) - giu, c * u - s * v, s * u + c * v) for u, v in giro_] for giro_, giu in ((foro, 0.02), ([(rh + (u - rh) * 1.10, v * 1.10) for u, v in foro], 0.0), (fuori, 0.0), (fuori, 0.09), (foro, 0.09))]
            p.tubo(an, BIANCO, VERNICE, chiuso=True)
    if disegno == "Doppi":                        # sette razze doppie e sottili
        for i in range(7):
            for d in (-1, 1):
                razza(2 * math.pi * i / 7 + d * 0.055, 0.15, rc - 0.03, 0.026, 0.024, 0.30, 0.44, 0.10, d * 4.5)
        mozzo(0.19, 0.31)
    elif disegno == "Fori":                       # cinque fori tondi
        forato(5, 0.455, 0.172, 0.33, 0.40)
        mozzo(0.185, 0.345)
    elif disegno == "Fuoristrada":                # ferro stampato con otto fori
        forato(8, 0.485, 0.088, 0.16, 0.34)
        mozzo(0.215, 0.24)
    elif disegno == "Bianca":                     # ferro in tinta, coppa cromata bombata, fascia bianca sulla gomma
        giro([(0.503, 0.735), (0.512, 0.745), (0.507, 0.865), (0.492, 0.885), (0.47, 0.80)], (0.93, 0.92, 0.88))
        forato(10, 0.535, 0.045, 0.26, 0.38, 0.30)
        an = [[(q, math.cos(2 * math.pi * i / 28) * k, math.sin(2 * math.pi * i / 28) * k) for i in range(28)] for q, k in ((0.24, 0.445), (0.345, 0.45), (0.385, 0.415), (0.40, 0.34), (0.375, 0.30), (0.425, 0.20), (0.455, 0.10), (0.462, 0.02))]
        p.tubo(an, (0.82, 0.84, 0.87), VETRO)
    elif disegno == "Stella":                     # cinque razze larghe
        for i in range(5):
            razza(2 * math.pi * i / 5, 0.12, rc - 0.03, 0.105, 0.075, 0.30, 0.43)
        mozzo(0.20, 0.31)
    elif disegno == "Raggi":        # rete di raggi incrociati, da rally
        for i in range(12):
            g = 2 * math.pi * i / 12
            razza(g, 0.15, rc - 0.03, 0.026, 0.020, 0.28, 0.42, 0.07, 15)
            razza(g, 0.15, rc - 0.03, 0.026, 0.020, 0.275, 0.415, 0.07, -15)
        mozzo(0.21, 0.30)
    elif disegno == "Forcella":                   # cinque razze che si aprono a Y verso il bordo
        for i in range(5):
            g = 2 * math.pi * i / 5
            razza(g, 0.12, 0.40, 0.062, 0.058, 0.30, 0.355)
            for d in (-1, 1):
                razza(g + d * 0.045, 0.36, rc - 0.03, 0.036, 0.034, 0.35, 0.44, 0.10, d * 14)
        mozzo(0.19, 0.31)
    elif disegno == "Quattro":                    # quattro razze tozze e piatte, anni '80
        for i in range(4):
            razza(2 * math.pi * (i + 0.5) / 4, 0.10, rc - 0.03, 0.150, 0.215, 0.34, 0.40, 0.09)
        giro([(0.42, rc - 0.02), (0.425, rc - 0.10), (0.36, rc - 0.115), (0.34, rc - 0.03)], BIANCO, VERNICE)
        mozzo(0.21, 0.35)
    elif disegno == "Lenticolari":                # disco quasi pieno, con dieci feritoie vicino al bordo
        forato(10, 0.565, 0.062, 0.40, 0.45, 0.16)
        giro([(0.405, 0.17), (0.435, 0.20), (0.44, 0.33), (0.425, 0.36), (0.40, 0.36), (0.40, 0.17)], BIANCO, VERNICE)
        mozzo(0.17, 0.41)
    else:                                         # turbina: dieci pale avvitate
        for i in range(10):
            razza(2 * math.pi * i / 10, 0.14, rc - 0.03, 0.045, 0.066, 0.31, 0.42, 0.10, 24)
        mozzo(0.18, 0.33)
    return p.finito(34)


def fresco(fuori, fbx):
    """Il file c'è, è nel formato di adesso ed è stato misurato su questo modello."""
    try:
        return testata(fuori)[0] == vl.impronta(fbx)
    except (OSError, ValueError, zlib.error):
        return False


def catalogo():
    """{id: voce} di modifiche.json, con "forme" sempre piena."""
    with open(CATALOGO, encoding="utf-8") as f:
        d = json.load(f)
    return {v["id"]: dict(v, forme=v.get("forme") or [v["id"]]) for v in d["pezzi"]}


def forme():
    """Come si fa ogni forma del catalogo. Quelle di serie nei modelli (Mod_Spoiler, Mod_Fascia...) non ci sono: le ha già l'auto."""
    import modifiche_pezzi
    return {"Mod_Opt_Spoiler": alettone, "Mod_Opt_Minigonne": minigonne, "Mod_Opt_PresaAria": presa, "strisce": strisce, "strisce_tricolore": tricolore,
            "neon": neon, "portapacchi": portapacchi, "mare": mare, **modifiche_pezzi.FORME}


def cerchi():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pezzi = {n: ruota(n) for n, v in catalogo().items() if v.get("ruota")}
    scrivi(os.path.join(USCITA, "cerchi.bytes"), "00" * 32, [(1.0, -0.5, 0.5)] * 4, pezzi)
    print("CERCHI", ", ".join("%s %d triangoli" % (n[8:], len(t)) for n, t in pezzi.items()))


def fai(numero):
    a, come = Auto(numero), forme()
    voglio = []
    for v in catalogo().values():
        if not v.get("ruota") and (not v.get("modelli") or int(numero) in v["modelli"]):
            voglio += [f for f in v["forme"] if f in come and f not in voglio and f not in SENZA.get(numero, ())]
    pezzi, manca = {}, []
    for f in voglio:
        r = come[f](a)
        if not r:
            manca.append(f.replace("Mod_Opt_", "").replace("Mod_", ""))
        elif isinstance(r, dict):                 # adesivo che passa sugli sportelli: un pezzo per ognuno, che si apre con lui
            pezzi.update({f + ("@" + k if k else ""): t for k, t in sorted(r.items()) if t})
        else:
            pezzi[f] = r
    fuori = os.path.join(USCITA, numero + ".bytes")
    scrivi(fuori, vl.impronta(os.path.join(vl.VEICOLI, numero + ".fbx")), a.ruote, pezzi)
    leggi(fuori)
    print("MODIFICHE", numero, "%d pezzi, %d triangoli, %d KB" % (len(pezzi), sum(map(len, pezzi.values())), os.path.getsize(fuori) // 1024),
          "| non ci stanno: " + ", ".join(manca) if manca else "")


def elenco():
    """I mezzi che si possono modificare: le auto e l'Apetta, tranne quelle di servizio ("vietate" nel catalogo)."""
    with open(CATALOGO, encoding="utf-8") as f:
        vietate = json.load(f)["vietate"]
    with open(os.path.join(vl.RISORSE, "veicoli.json"), encoding="utf-8") as f:
        d = json.load(f)
    tipi = {c["id"]: c["tipo"] for c in d["classi"]}
    return sorted(str(v["model"]) for v in d["veicoli"] if (v.get("tipo") or tipi.get(v.get("classe"))) in ("auto", "ape") and v["model"] not in vietate)


# ------------------------------------------------------------------------------------------------ anteprima

VISTE = {"dietro": (215, 14, 1.0), "davanti": (-38, 14, 1.0), "alto": (-32, 38, 1.05), "fianco": (-88, 6, 1.0), "coda": (200, 24, 0.85), "ruota": (-62, 4, 0.5)}


def anteprima(png, numero, scelti, vista="davanti", vernice=(0.72, 0.05, 0.05), notte=False, tinta_cerchi=(0.80, 0.82, 0.84),
              misura=(1100, 700), campioni=24):
    """scelti: gli id del catalogo da montare."""
    import bpy
    from mathutils import Matrix, Vector
    a = Auto(numero)
    d = leggi(os.path.join(USCITA, numero + ".bytes"))
    c = leggi(os.path.join(USCITA, "cerchi.bytes"))
    cat = catalogo()
    sc = bpy.context.scene
    lin = lambda q: tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in q)
    LISCIO = {VERNICE: (0.28, 0.72), VETRO: (0.16, 0.9)}

    def mat(col, met, lis, forza=0.0, lineare=False):
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        col = (*(col if lineare else lin(col)), 1)
        b.inputs["Base Color"].default_value = col
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = met, 1 - lis
        if forza:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = col, forza
        return m
    if a.tinta:                                                 # livrea dipinta o colore fisso: i pezzi prendono la tinta che dà il gioco
        m = next(m for m in bpy.data.materials if m.name.startswith(a.tinta))
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
        if b.links:
            vernice = (1, 1, 1)
        elif a.tinta != "vernice":
            vernice = tuple(12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in b.default_value[:3])
    ruota_nuova = next((s for s in scelti if cat[s].get("ruota")), None)
    fatti = set()
    for o in list(bpy.data.objects):
        if o.parent is None:
            o.matrix_world = a.matrice @ o.matrix_world
        if o.type != "MESH":
            continue
        if o.name.startswith("Mod_Opt_") or ruota_nuova and o.name.startswith("Ruota") or o.name == "Mod_Spoiler" and any(cat[s].get("gruppo") == "alettone" for s in scelti):
            o.hide_render = True
        for m in o.data.materials:
            if m and m.name not in fatti:
                fatti.add(m.name)
                b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if m.name.startswith("vernice") and b and not b.inputs["Base Color"].links:
                    b.inputs["Base Color"].default_value = (*lin(vernice), 1)
                met, lis = LISCIO[VERNICE] if m.name.startswith(vl.VERNICI) else LISCIO[VETRO] if m.name.startswith("vetro") else (0, 0.2)
                b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = met, 1 - lis

    def posa(q, nome, tinta, mw=Matrix()):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([(p[0], p[2], p[1]) for p in q["pos"]], [], [(i, k, j) for i, j, k in q["tri"]])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices([(n[0], n[2], n[1]) for n in q["nor"]])
        o = bpy.data.objects.new(nome, me)
        sc.collection.objects.link(o)
        o.matrix_world = mw
        slot = {}
        for p in me.polygons:
            k = q["col"][p.vertices[0]]
            if k not in slot:
                slot[k] = len(me.materials)
                col = tuple(x / 255 for x in k[:3])
                if k[3] == VERNICE:
                    col = tuple(x * y for x, y in zip(col, tinta))
                me.materials.append(mat(col, *LISCIO.get(k[3], (0, 0.2))))
            p.material_index = slot[k]
        return o
    for nome in scelti:
        voce = cat[nome]
        if voce.get("ruota"):
            for i, (r, x0, x1) in enumerate(d["ruote"]):
                if r > 0:
                    s = 1 if a.perni[i].x >= 0 else -1
                    mw = Matrix.Translation(a.perni[i] + Vector(((x0 + x1) / 2, 0, 0))) @ (Matrix.Rotation(math.pi, 4, "Z") if s < 0 else Matrix()) \
                        @ Matrix.Diagonal((x1 - x0, r, r, 1))
                    posa(c["pezzi"][nome], nome, tinta_cerchi, mw)
        elif voce["forme"] == ["neon"]:
            q = d["pezzi"]["neon"]
            me = bpy.data.meshes.new("neon")
            me.from_pydata([(p[0], p[2], p[1]) for p in q["pos"]], [], [(i, k, j) for i, j, k in q["tri"]])
            at = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
            for i, k in enumerate(q["col"]):
                at.data[i].color = (k[0] / 255, k[1] / 255, 0, 1)
            m = bpy.data.materials.new("neon")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            att, sep = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeSeparateColor")
            att.attribute_name = "c"
            nt.links.new(att.outputs[0], sep.inputs[0])
            emi, tra, som, usc = (nt.nodes.new("ShaderNode" + n) for n in ("Emission", "BsdfTransparent", "AddShader", "OutputMaterial"))
            emi.inputs[0].default_value = (*lin(voce["tinta"]), 1)
            pot, mol, agg = (nt.nodes.new("ShaderNodeMath") for _ in range(3))
            pot.operation, mol.operation, agg.operation = "POWER", "MULTIPLY", "ADD"
            pot.inputs[1].default_value, mol.inputs[1].default_value = 2, 1.1
            nt.links.new(sep.outputs[0], pot.inputs[0])
            nt.links.new(pot.outputs[0], mol.inputs[0])
            nt.links.new(mol.outputs[0], agg.inputs[0])
            nt.links.new(sep.outputs[1], agg.inputs[1])
            nt.links.new(agg.outputs[0], emi.inputs[1])
            nt.links.new(emi.outputs[0], som.inputs[0])
            nt.links.new(tra.outputs[0], som.inputs[1])
            nt.links.new(som.outputs[0], usc.inputs[0])
            me.materials.append(m)
            sc.collection.objects.link(bpy.data.objects.new("neon", me))
        else:
            for k, q in d["pezzi"].items():
                if k.split("@")[0] in voce["forme"]:
                    posa(q, k, voce.get("tinta") or vernice)

    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, a.terra))
    bpy.context.object.data.materials.append(mat((0.42, 0.41, 0.40), 0, 0.12))
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy, sole.data.angle, sole.rotation_euler = (0.25 if notte else 3.6), 0.05, (math.radians(46), 0, math.radians(-150 if VISTE[vista][0] > 90 else 28))
    sc.collection.objects.link(sole)
    sc.world = bpy.data.worlds.new("cielo")
    sc.world.use_nodes = True
    sf = sc.world.node_tree.nodes["Background"]
    sf.inputs[0].default_value = (0.05, 0.07, 0.14, 1) if notte else (0.55, 0.68, 0.88, 1)
    sf.inputs[1].default_value = 0.8
    gira, alza, k = VISTE[vista]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.angle = math.radians(34)
    lunga = a.hi.y - a.lo.y
    mira = Vector((0, (a.hi.y + a.lo.y) / 2, a.terra + 0.60 + (0.12 if "Mod_Bagagli" in scelti else 0)))
    if vista == "ruota":
        mira = Vector((a.mezza, a.y_ant, a.perni[0].z + 0.08))
    g, e = math.radians(gira), math.radians(alza)
    cam.location = mira + Vector((-math.sin(g) * math.cos(e), math.cos(g) * math.cos(e), math.sin(e))) * lunga * 1.95 * k
    cam.rotation_euler = (mira - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = campioni, True, 4
    sc.cycles.transparent_max_bounces = 8
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = misura
    sc.render.filepath = os.path.abspath(png)
    bpy.ops.render.render(write_still=True)


def main():
    chiesti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(USCITA, exist_ok=True)
    vl.scrivi_meta(USCITA)
    if chiesti and chiesti[0] == "anteprima":
        cat = catalogo()
        scelti = [next(k for k in (n, "Mod_Opt_" + n, "Mod_" + n) if k in cat) for n in (chiesti[3] if len(chiesti) > 3 else "").split(",") if n] \
            or ["Mod_Opt_Spoiler", "Mod_Opt_Minigonne", "Mod_Opt_PresaAria", "Mod_Opt_StrisceBianche", "Mod_Opt_CerchiStella"]
        altro = {}
        if os.environ.get("BOZZA"):               # piccola e svelta, per guardarne tante
            altro.update(misura=(480, 300), campioni=8)
        if len(chiesti) > 5:
            altro["vernice"] = tuple(float(x) for x in chiesti[5].split(","))
        anteprima(chiesti[1], chiesti[2], scelti, (chiesti[4] if len(chiesti) > 4 else "davanti").replace("notte_", ""),
                  notte=len(chiesti) > 4 and chiesti[4].startswith("notte_"), **altro)
        return
    if not chiesti or "cerchi" in chiesti or "tutte" in chiesti:
        cerchi()
    for n in elenco():
        if chiesti and n not in chiesti and "tutte" not in chiesti:
            continue
        fbx, fuori = os.path.join(vl.VEICOLI, n + ".fbx"), os.path.join(USCITA, n + ".bytes")
        if not os.path.exists(fbx) or not chiesti and fresco(fuori, fbx):
            continue
        if os.path.getsize(fbx) < 1000:
            print("SALTO", n, "è un segnaposto: git lfs pull --include=%s" % os.path.relpath(fbx, vl.ROOT))
            continue
        fai(n)


if __name__ == "__main__":
    main()
