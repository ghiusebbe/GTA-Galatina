"""
Coste di roccia fatte come un volume pieno (nate con la Grotta della Poesia e la torre di Roca Vecchia, dicembre 2026).

Si scrive quanto un punto sta dentro la roccia (positivo = dentro) su una griglia di cubetti; `superficie` ne tira fuori la pelle, con
volte, sbalzi e canali veri che una rete di quote non sa fare. Poi `alleggerisci` toglie i triangoli inutili e `taglia_su` li divide lungo
i confini fra un materiale e l'altro, così erba, sentiero e battigia finiscono con una linea pulita.
"""
import bmesh
import bpy
import numpy as np


def distanza(poli, X, Y, chiusa=True):
    """metri dal bordo della spezzata (più spezzate: la più vicina), senza segno."""
    d = np.full(X.shape, 1e9)
    for p in (poli if isinstance(poli[0][0], (list, tuple, np.ndarray)) else [poli]):
        q = [tuple(v[:2]) for v in p]
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1] if chiusa else q[1:]):
            ux, uy = bx - ax, by - ay
            t = np.clip(((X - ax) * ux + (Y - ay) * uy) / max(ux * ux + uy * uy, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(X - ax - t * ux, Y - ay - t * uy))
    return d


def dentro(poli, X, Y):
    c = np.zeros(X.shape, bool)
    q = [tuple(v[:2]) for v in poli]
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if ay != by:
            c ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    return c


def firma(poli, X, Y):
    """metri dal bordo: positivi dentro il poligono, negativi fuori."""
    d = distanza(poli, X, Y)
    return np.where(dentro(poli, X, Y), d, -d)


def liscio(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Rumore:
    """rumore morbido a due o tre dimensioni, sempre uguale per lo stesso seme: valori fra -1 e 1."""

    def __init__(self, seme):
        self.t = np.random.default_rng(seme).uniform(-1, 1, (64, 64, 64)).astype(np.float32)

    def __call__(self, x, y, z=0.0):
        x, y, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32), np.asarray(z, np.float32))
        i, j, k = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
        s = lambda t: t * t * (3 - 2 * t)
        u, v, w = s(x - i), s(y - j), s(z - k)
        g = lambda a, b, c: self.t[(i + a) & 63, (j + b) & 63, (k + c) & 63]
        m = lambda a, b, t: a + (b - a) * t
        return m(m(m(g(0, 0, 0), g(1, 0, 0), u), m(g(0, 1, 0), g(1, 1, 0), u), v), m(m(g(0, 0, 1), g(1, 0, 1), u), m(g(0, 1, 1), g(1, 1, 1), u), v), w)


def quote(punti, X, Y, passo=6.0):
    """quote del terreno dai punti (x, y, z) della carta: media pesata sulla distanza, passa per i punti e non fa gobbe."""
    P = np.array(punti, np.float64)
    a, b = np.zeros(X.shape), np.zeros(X.shape)
    for x, y, z in P:
        w = 1.0 / ((X - x) ** 2 + (Y - y) ** 2 + 0.3) ** 1.6
        a += w * z
        b += w
    return a / b


def superficie(f, x0, y0, z0, hx, hz):
    """pelle del volume f[ix, iy, iz] > 0 ("surface nets"): vertici e quadrati con la faccia verso fuori."""
    s = f > 0
    nx, ny, nz = f.shape
    somma, quanti = np.zeros((nx - 1, ny - 1, nz - 1, 3), np.float32), np.zeros((nx - 1, ny - 1, nz - 1), np.float32)
    for asse in range(3):
        a = [slice(0, -1)] * 3
        b = [slice(0, -1)] * 3
        a[asse], b[asse] = slice(0, -1), slice(1, None)
        altri = [k for k in range(3) if k != asse]
        for p in (0, 1):
            for q in (0, 1):
                sa, sb = list(a), list(b)
                for k, o in zip(altri, (p, q)):
                    sa[k] = sb[k] = slice(o, f.shape[k] - 1 + o)
                fa, fb = f[tuple(sa)], f[tuple(sb)]
                c = (fa > 0) != (fb > 0)
                t = np.where(c, fa / np.where(c, fa - fb, 1), 0)
                quanti += c
                somma[..., asse] += t * c
                for k, o in zip(altri, (p, q)):
                    somma[..., k] += o * c
    usate = quanti > 0
    num = np.full(quanti.shape, -1, np.int64)
    num[usate] = np.arange(usate.sum())
    base = np.argwhere(usate)
    v = (base + somma[usate] / quanti[usate][:, None]) * np.array([hx, hx, hz]) + np.array([x0, y0, z0])
    facce = []
    for asse in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][asse]
        a = [slice(1, -1)] * 3
        b = [slice(1, -1)] * 3
        a[asse], b[asse] = slice(0, -1), slice(1, None)
        sa, sb = s[tuple(a)], s[tuple(b)]
        for verso, c in ((1, sa & ~sb), (-1, ~sa & sb)):
            i = np.argwhere(c)
            if not len(i):
                continue
            o = np.ones(3, int)
            o[asse] = 0
            i = i + o
            q = []
            for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                k = i.copy()
                k[:, u] += du
                k[:, w] += dw
                q.append(num[k[:, 0], k[:, 1], k[:, 2]])
            q = np.stack(q, 1)
            facce.append(q if verso > 0 else q[:, ::-1])
    return v, np.concatenate(facce)


def maglia(nome, v, f):
    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    f = np.asarray(f)
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32))
    me.update(calc_edges=True)
    return me


def leggi(me):
    me.calc_loop_triangles()
    v, t = np.zeros(len(me.vertices) * 3, np.float32), np.zeros(len(me.loop_triangles) * 3, np.int32)
    me.vertices.foreach_get("co", v)
    me.loop_triangles.foreach_get("vertices", t)
    return v.reshape(-1, 3).astype(np.float64), t.reshape(-1, 3)


def alleggerisci(v, f, tris, pesi=None):
    """riduce la mesh a circa `tris` triangoli; pesi = 0-1 per vertice, dove tenere più dettaglio (mai 1 pieno: Blender non lo toccherebbe più)."""
    me = maglia("tmp", v, f)
    ob = bpy.data.objects.new("tmp", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, tris / (len(f) * (f.shape[1] - 2)))
    if pesi is not None:
        g = ob.vertex_groups.new(name="p")
        livelli = np.round(np.clip(pesi, 0, 0.9) * 10).astype(int)
        for k in range(11):
            i = np.nonzero(livelli == k)[0]
            if len(i):
                g.add(i.tolist(), k / 10, "REPLACE")
        m.vertex_group, m.invert_vertex_group, m.vertex_group_factor = "p", True, 0.6
    for _ in range(6):                                                             # coi pesi il conto non torna al primo colpo
        fatto = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        out = leggi(fatto)
        bpy.data.meshes.remove(fatto)
        if len(out[1]) < tris * 1.08:
            break
        m.ratio *= tris / len(out[1]) * 0.98
        ob.update_tag()
        bpy.context.view_layer.update()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def normali(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def taglia_su(v, t, s, vale=None, minimo=0.12):
    """divide i triangoli lungo la linea s = 0 (s = un valore per vertice). vale = quali triangoli si possono dividere."""
    s = np.where(np.abs(s) < 1e-6, 1e-6, s)
    v, nuovi, tri, su = list(map(tuple, v)), {}, [], list(s)
    ok = np.ones(len(t), bool) if vale is None else vale
    # i lati dei triangoli vietati non si toccano, se no restano fessure
    vietati = set()
    for a, b, c in t[~ok]:
        vietati |= {frozenset((a, b)), frozenset((b, c)), frozenset((c, a))}

    def mezzo(a, b):
        k = frozenset((a, b))
        if k in vietati or (su[a] > 0) == (su[b] > 0):
            return None
        if k not in nuovi:
            q = su[a] / (su[a] - su[b])
            q = min(max(q, minimo), 1 - minimo)
            nuovi[k] = len(v)
            v.append(tuple(v[a][i] + (v[b][i] - v[a][i]) * q for i in range(3)))
            su.append(0.0)
        return nuovi[k]
    for x in t:
        x = [int(i) for i in x]
        m = [mezzo(x[i], x[(i + 1) % 3]) for i in range(3)]
        n = sum(q is not None for q in m)
        if n == 0:
            tri.append(x)
        elif n == 1:
            i = next(i for i in range(3) if m[i] is not None)
            a, b, c = x[i], x[(i + 1) % 3], x[(i + 2) % 3]
            tri += [[a, m[i], c], [m[i], b, c]]
        else:
            i = next(i for i in range(3) if m[i] is None)                       # il lato intero: di fronte c'è la punta
            a, b, c = x[i], x[(i + 1) % 3], x[(i + 2) % 3]
            p, q = m[(i + 1) % 3], m[(i + 2) % 3]
            tri += [[c, q, p], [a, b, p], [a, p, q]]
    return np.array(v), np.array(tri)


def nuvole(rng, n, k):
    """macchie senza giunte, media 0 e scarto 1: k grande = macchie larghe."""
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2
    a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-f * k)).real
    return (a - a.mean()) / a.std()


def immagine(nome, t, cartella):
    import os
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    h, w = t.shape[:2]
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(cartella, nome + ".png")
    img.file_format = "PNG"
    img.save()
    return img
