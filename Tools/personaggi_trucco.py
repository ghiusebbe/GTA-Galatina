# "Trucco" dei personaggi della storia fatti con Rocketbox: età, capelli, colori dei vestiti e cappello, per non avere in
# scena la faccia o il vestito di un passante. Tutto generato qui (nessuna foto): si dipinge sulle texture Rocketbox (MIT).
# Uso: blender -b <testa+corpo.blend> --python Tools/personaggi_trucco.py -- <don_toto|mamma_nzina|commissaria|nonna_tetta|scagnozzo_03|scarpone> [out.blend]
# (lo chiama Tools/genera_folla_rocketbox.py per le voci con "trucco"; prima di rig_ual.py).
# Senza Rocketbox, per chi cambia solo le texture: blender -b --python Tools/personaggi_trucco.py -- nonna_tetta --gioco [cartella di uscita]
# ridipinge i PNG del personaggio già nel gioco. Parte da quelli puliti: se sono già truccati, prima vanno ripresi da git.
# Le teste Rocketbox hanno tutte lo stesso disegno UV: le coordinate del viso qui sotto (su 1024, dall'alto a sinistra)
# valgono per tutte: occhi (440,290) e (584,290), naso (512,365), bocca (512,413).
# Un passante non ha bisogno di codice: la sua voce in Modelli/personaggi/folla_salento.json ha "aspetto" (vedi passante() qui sotto).
import bpy, bmesh, json, sys, math, os
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
chi = a[0]
RICETTA = os.environ.get("SALENTO_RICETTA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Modelli", "personaggi", "folla_salento.json")
VOCE = next((p for p in json.load(open(RICETTA, encoding="utf-8"))["personaggi"] if p["id"] == chi), {})
GIOCO = "--gioco" in a[1:]
if GIOCO:
    qui = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento", "Personaggi")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(qui, chi + ".fbx"), use_anim=False)
    FUORI = a[2] if len(a) > 2 else os.path.join(qui, chi + "_tex")
C = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
MW = C.matrix_world.copy()
rng = np.random.default_rng(sum(map(ord, chi)))


# ---------- texture ----------
class Tex:
    """Una texture come matrice (righe dall'alto); salva() la riscrive nell'immagine."""
    def __init__(self, mat, tipo):
        m = next(m for m in C.data.materials if mat in m.name.lower())
        self.im = next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and tipo in n.image.filepath_raw.lower())
        if VOCE.get("aspetto") and self.im.size[0] > 1024: self.im.scale(1024, 1024)   # un passante finisce comunque a 512
        w, h = self.im.size
        px = np.empty(w * h * 4, np.float32); self.im.pixels.foreach_get(px); self.px = px.reshape(h, w, 4)[::-1].copy()
        self.n = w; self.k = w / 1024
        self.rgb = self.px[..., :3]

    def salva(self):
        self.im.pixels.foreach_set(np.ascontiguousarray(np.clip(self.px, 0, 1)[::-1], np.float32).ravel()); self.im.update()
        if GIOCO:
            self.im.filepath_raw = os.path.join(FUORI, bpy.path.basename(self.im.filepath_raw)); self.im.file_format = "PNG"; self.im.save(); return
        self.im.pack()
        # colore e trasparenza sono due copie dello stesso file: se resta quella vecchia, all'esportazione può vincere lei
        for m in C.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and n.image != self.im and n.image.filepath_raw == self.im.filepath_raw: n.image = self.im


def sfoca(m, r):
    """Sfocatura veloce (tre medie mobili), r in pixel."""
    r = max(1, int(r)); m = m.astype(np.float32)
    for _ in range(3):
        for asse in (0, 1):
            c = np.cumsum(np.pad(m, [(r + 1, r) if i == asse else (0, 0) for i in range(m.ndim)], mode="edge"), axis=asse, dtype=np.float64)
            n = m.shape[asse]
            m = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), asse) - np.take(c, range(0, n), asse)) / (2 * r + 1)).astype(np.float32)
    return m


def rumore(n, passo):
    """Rumore morbido 0..1 con macchie larghe circa "passo" pixel."""
    m = sfoca(rng.random((n, n), np.float32), passo)
    return np.clip((m - m.mean()) / (m.std() * 4) + 0.5, 0, 1)


def gradino(x, da, a_): return np.clip((x - da) / (a_ - da), 0, 1) ** 2 * (3 - 2 * np.clip((x - da) / (a_ - da), 0, 1))
def lum(rgb): return rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
def mescola(rgb, col, peso): rgb[:] = rgb * (1 - peso[..., None]) + np.asarray(col, np.float32) * peso[..., None]


def griglia(t):
    y, x = np.mgrid[0:t.n, 0:t.n].astype(np.float32)
    return x / t.k, y / t.k


def ellisse(t, cx, cy, rx, ry, bordo=0.35):
    x, y = griglia(t); d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return 1 - gradino(d, 1 - bordo, 1 + bordo)


def maschera(t, scegli, mat, margine=3):
    """Le facce scelte (funzione di centro e normale nel mondo e dell'indice), disegnate nello spazio UV."""
    uv = C.data.uv_layers.active.data; M = np.zeros((t.n, t.n), np.float32); r3 = MW.to_3x3()
    for f in C.data.polygons:
        if mat not in C.data.materials[f.material_index].name.lower(): continue
        if not scegli(MW @ f.center, (r3 @ f.normal).normalized(), f.index): continue
        P = [np.array((uv[l].uv.x % 1 * t.n, (1 - uv[l].uv.y % 1) * t.n)) for l in f.loop_indices]
        for i in range(1, len(P) - 1):
            A, B, D = P[0], P[i], P[i + 1]
            x0, y0 = np.maximum(np.floor(np.min((A, B, D), 0)).astype(int) - 1, 0)
            x1, y1 = np.minimum(np.ceil(np.max((A, B, D), 0)).astype(int) + 2, t.n)
            Y, X = np.mgrid[y0:y1, x0:x1]; X = X + .5; Y = Y + .5
            d = (B[0] - A[0]) * (D[1] - A[1]) - (B[1] - A[1]) * (D[0] - A[0])
            if abs(d) < 1e-9: continue
            u = ((X - A[0]) * (D[1] - A[1]) - (Y - A[1]) * (D[0] - A[0])) / d
            v = ((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / d
            M[y0:y1, x0:x1][(u >= -.02) & (v >= -.02) & (u + v <= 1.02)] = 1
    for _ in range(margine):   # oltre il bordo dell'isola, se no la cucitura mostra il colore vecchio
        M = np.maximum.reduce([M, np.roll(M, 1, 0), np.roll(M, -1, 0), np.roll(M, 1, 1), np.roll(M, -1, 1)])
    return M


def isole(mat):
    """I pezzi della texture (isole UV) di un materiale, dal più grande: (facce, centro nel mondo, ingombro nel mondo, centro nella texture su 1024)."""
    uv = C.data.uv_layers.active.data; padre = {}
    def capo(i):
        while padre.setdefault(i, i) != i: padre[i] = padre[padre[i]]; i = padre[i]
        return i
    facce = [f for f in C.data.polygons if mat in C.data.materials[f.material_index].name.lower()]
    punto = lambda l, v: (v, round(uv[l].uv.x, 4), round(uv[l].uv.y, 4))
    for f in facce:
        k = [punto(l, v) for l, v in zip(f.loop_indices, f.vertices)]
        for q in k[1:]: padre[capo(q)] = capo(k[0])
    gruppi = {}
    for f in facce: gruppi.setdefault(capo(punto(f.loop_indices[0], f.vertices[0])), []).append(f)
    R = []
    for g in gruppi.values():
        P = np.array([MW @ C.data.vertices[v].co for f in g for v in f.vertices]); a_ = np.array([max(f.area, 1e-12) for f in g])
        U = np.array([(uv[l].uv.x % 1 * 1024, (1 - uv[l].uv.y % 1) * 1024) for f in g for l in f.loop_indices])
        R.append(({f.index for f in g}, (np.array([MW @ f.center for f in g]) * a_[:, None]).sum(0) / a_.sum(), np.ptp(P, 0), U.mean(0)))
    return sorted(R, key=lambda r: -len(r[0]))


def attaccatura(t, mat, alto):
    """1 dove una ciocca (isola di facce) comincia, 0 da "alto" metri più giù: serve a sfumarne l'inizio."""
    uv = C.data.uv_layers.active.data; facce = [f for f in C.data.polygons if mat in C.data.materials[f.material_index].name.lower()]
    padre = {}
    def capo(i):
        while padre.setdefault(i, i) != i: i = padre[i]
        return i
    for f in facce:
        for i in f.vertices[1:]: padre[capo(i)] = capo(f.vertices[0])
    z = {i: (MW @ C.data.vertices[i].co).z for f in facce for i in f.vertices}; cima = {}
    for i in z: cima[capo(i)] = max(cima.get(capo(i), -9), z[i])
    M = np.zeros((t.n, t.n), np.float32)
    for f in facce:
        P = [(uv[l].uv.x % 1 * t.n, (1 - uv[l].uv.y % 1) * t.n, 1 - (cima[capo(i)] - z[i]) / alto) for l, i in zip(f.loop_indices, f.vertices)]
        for n in range(1, len(P) - 1):
            q = np.array((P[0], P[n], P[n + 1])); g = int(np.ptp(q[:, :2], 0).max()) + 2
            u, v = np.meshgrid(np.linspace(0, 1, g), np.linspace(0, 1, g)); ok = u + v <= 1; u, v = u[ok], v[ok]
            r = q[0] + u[:, None] * (q[1] - q[0]) + v[:, None] * (q[2] - q[0]); i = np.clip(r[:, :2].astype(int), 0, t.n - 1)
            np.maximum.at(M, (i[:, 1], i[:, 0]), np.clip(r[:, 2], 0, 1))
    return M


# ---------- viso ----------
class Rughe:
    """Solchi disegnati come rilievo: scuriscono il colore e piegano la mappa delle normali."""
    def __init__(self, t): self.t = t; self.h = np.zeros((t.n, t.n), np.float32)

    def solco(self, punti, largo, fondo, specchio=True):
        """Curva morbida per i punti (coordinate su 1024): larga "largo" in mezzo, sfumata alle punte."""
        for lato in ((1, -1) if specchio else (1,)):
            P = np.array([(512 + lato * (x - 512), y) for x, y in punti], np.float32) * self.t.k
            s = np.linspace(0, len(P) - 1, 90); i = np.minimum(s.astype(int), len(P) - 2); f = (s - i)[:, None]
            p0, p1, p2, p3 = P[np.maximum(i - 1, 0)], P[i], P[i + 1], P[np.minimum(i + 2, len(P) - 1)]
            Q = 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
            Q += rng.normal(0, 0.25 * self.t.k, Q.shape)
            r = largo * self.t.k; b = int(3 * r + 2)
            x0, y0 = np.maximum(Q.min(0).astype(int) - b, 0); x1, y1 = np.minimum(Q.max(0).astype(int) + b, self.t.n)
            Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); m = np.zeros(X.shape, np.float32)
            for (qx, qy), u in zip(Q, np.linspace(0, 1, 90)):
                w = max(0.12, math.sin(math.pi * min(1, max(0, 0.08 + u * 0.88)))) ** 0.7
                m = np.maximum(m, w * np.exp(-((X - qx) ** 2 + (Y - qy) ** 2) / (r * r * (0.4 + 0.6 * w))))
            self.h[y0:y1, x0:x1] = np.maximum(self.h[y0:y1, x0:x1], m * fondo)

    def applica(self, normali):
        t = self.t
        t.rgb[:] *= 1 - self.h[..., None] * np.array([0.42, 0.55, 0.62], np.float32)
        orlo = np.clip(np.roll(self.h, int(3 * t.k), 0) - self.h, 0, 1); t.rgb[:] *= 1 + 0.10 * orlo[..., None]
        gy, gx = np.gradient(sfoca(self.h, 1)); N = normali.rgb
        N[..., 0] += gx * 1.6; N[..., 1] -= gy * 1.6


def eta(t, normali, quanto):
    """Rughe del viso, da 0 (niente) a 1 (vecchio contadino)."""
    r = Rughe(t); q = quanto
    r.solco([(478, 362), (463, 385), (450, 412), (446, 432)], 3.6, 0.62 * q)            # dal naso alla bocca
    r.solco([(446, 425), (441, 445), (444, 466)], 3.0, 0.45 * q)                        # angoli della bocca in giù
    r.solco([(416, 306), (436, 318), (462, 312)], 3.2, 0.42 * q)                        # borse sotto gli occhi
    r.solco([(408, 318), (432, 332), (458, 326)], 3.4, 0.26 * q)
    for y0, y1 in ((283, 268), (291, 288), (299, 308), (306, 326)):                      # zampe di gallina
        r.solco([(402, y0), (386, (y0 + y1) / 2 - 1), (370, y1)], 1.7, 0.46 * q)
    r.solco([(502, 262), (500, 250), (503, 238)], 2.0, 0.42 * q)                        # fra le sopracciglia
    for y in (208, 224, 190):                                                            # fronte
        r.solco([(430, y + 5), (465, y - 2), (512, y + 2), (560, y - 3), (596, y + 5)], 1.9, 0.34 * q, specchio=False)
    for x in (478, 492, 506):                                                            # labbro di sopra
        r.solco([(x, 392), (x + 1, 404)], 1.1, 0.26 * q)
    r.solco([(400, 370), (392, 400), (400, 432)], 3.2, 0.24 * q)                        # guance
    r.solco([(430, 500), (470, 512), (512, 515), (554, 512), (594, 500)], 3.0, 0.32 * q, specchio=False)   # collo
    r.solco([(420, 540), (470, 552), (512, 554), (554, 552), (604, 540)], 2.6, 0.28 * q, specchio=False)
    r.applica(normali)


def macchie(t, zona, quante, forza):
    """Macchie del sole e dell'età, piccole e irregolari, dentro la zona (x0, y0, x1, y1)."""
    m = np.zeros((t.n, t.n), np.float32); x, y = griglia(t); storta = rumore(t.n, 6) - 0.5
    for _ in range(quante):
        cx, cy = rng.uniform(zona[0], zona[2]), rng.uniform(zona[1], zona[3]); r = rng.uniform(1.6, 4.5)
        s = (slice(int(max(0, (cy - 12) * t.k)), int((cy + 12) * t.k)), slice(int(max(0, (cx - 12) * t.k)), int((cx + 12) * t.k)))
        d = np.hypot(x[s] - cx, y[s] - cy) / r + storta[s]
        m[s] = np.maximum(m[s], (1 - gradino(d, 0.6, 1.1)) * rng.uniform(0.4, 1))
    t.rgb[:] *= 1 - m[..., None] * forza * np.array([0.7, 1.0, 1.15], np.float32)


def peli(t, zona, quanti, lungo, colore, piega, largo=0.6):
    """Peli uno a uno: zona = funzione (rng) -> (x, y), piega = funzione (x, y) -> angolo in radianti (0 = destra)."""
    alfa = np.zeros((t.n, t.n), np.float32); tono = np.ones((t.n, t.n), np.float32)
    for _ in range(quanti):
        x, y = zona(rng); an = piega(x, y) + rng.normal(0, 0.16); l = lungo * rng.uniform(0.6, 1.25); g = rng.uniform(0.62, 1.12)
        for s in np.linspace(0, 1, int(l * t.k * 1.4) + 2):
            px, py = (x + math.cos(an) * l * s) * t.k, (y + (math.sin(an) + 0.25 * s) * l * s) * t.k
            i, j = int(py), int(px)
            for di in range(int(largo * t.k) + 1):
                if 0 <= i + di < t.n and 0 <= j < t.n:
                    al = 0.9 * (1 - 0.6 * s)
                    if al > alfa[i + di, j]: alfa[i + di, j] = al; tono[i + di, j] = g
    t.rgb[:] = t.rgb * (1 - alfa[..., None]) + np.clip(np.asarray(colore, np.float32) * tono[..., None], 0, 1) * alfa[..., None]


def tinta(rgb, colore, peso, contrasto=1.0, luce=None):
    """Stoffa di un altro colore: tiene trama e pieghe (la luminosità), cambia il colore medio."""
    L = lum(rgb); w = peso > 0.5
    if not w.any() and luce is None: return
    media = float(L[w].mean()) if luce is None else luce
    nuovo = np.clip((L / max(media, 1e-3)) ** contrasto, 0, 2.2)[..., None] * np.asarray(colore, np.float32)
    rgb[:] = rgb * (1 - peso[..., None]) + np.clip(nuovo, 0, 1) * peso[..., None]


# ---------- cappello di paglia ----------
def cappello_paglia(colore, normali, riflessi):
    """Cappello da campagna sulla testa: geometria unita alla mesh, paglia dipinta nell'angolo vuoto della texture della testa."""
    # misura della testa dove poggia la fascia
    teste = {i for f in C.data.polygons if "head" in C.data.materials[f.material_index].name.lower() for i in f.vertices}
    P = np.array([MW @ C.data.vertices[i].co for i in teste]); zt = P[:, 2].max(); zf = zt - 0.066
    Q = P[(P[:, 2] > zf - 0.012) & (P[:, 2] < zf + 0.015)]
    cx, cy = (Q[:, 0].min() + Q[:, 0].max()) / 2, (Q[:, 1].min() + Q[:, 1].max()) / 2
    rx, ry = np.ptp(Q[:, 0]) / 2 + 0.006, np.ptp(Q[:, 1]) / 2 + 0.006
    print("testa alla fascia: %.1f x %.1f cm" % (200 * rx, 200 * ry))
    N = 32; TAU = 2 * math.pi
    # texture su 1024: disco (falda e cima) e striscia (fianco)
    DX, DY, DR = 520, 882, 132; SX0, SX1, SY0, SY1 = 672, 1012, 762, 842; k = colore.k

    # profilo: (raggio in più, z, dove) dalla falda sotto alla cima
    def falda(an, u):   # la falda scende davanti e dietro e si alza un poco ai lati, con qualche onda
        return u * (0.018 * abs(math.cos(an)) - 0.026 * abs(math.sin(an)) + 0.005 * math.sin(3 * an + 1) + 0.003 * math.sin(7 * an))
    LARGA = 0.078; ALTO = 0.108
    bm = bmesh.new(); luv = bm.loops.layers.uv.new(C.data.uv_layers.active.name)

    def anello(dr, z, onda=0.0, stretto=1.0):
        out = []
        for i in range(N):
            an = TAU * i / N
            x = math.cos(an) * (rx * stretto + dr); y = math.sin(an) * (ry * stretto + dr)
            out.append(bm.verts.new((cx + x, cy + y, z - 0.12 * y + (falda(an, onda) if onda else 0))))   # un filo all'indietro
        return out

    def disco(an, r): return (DX + DR * r * math.cos(an), DY + DR * r * math.sin(an))
    def fianco(i, v): return (SX0 + (SX1 - SX0) * i / N, SY1 + (SY0 - SY1) * v)

    def fascia(A, B, ua, ub):
        for i in range(N):
            j = (i + 1) % N
            f = bm.faces.new((A[i], A[j], B[j], B[i])); f.smooth = True
            for l, q in zip(f.loops, (ua(i), ua(i + 1), ub(i + 1), ub(i))): l[luv].uv = (q[0] / 1024, 1 - q[1] / 1024)

    raggi = [(0.0, 0.0), (0.4, 0.4), (0.75, 0.75), (1.0, 1.0)]; fr = lambda u: 0.55 + 0.44 * u
    sopra = [anello(LARGA * u, zf + 0.004, o) for u, o in raggi]
    sotto = [anello(LARGA * u - (0.006 if u == 0 else 0), zf, o) for u, o in raggi]
    for n in range(3):
        g0, g1 = fr(raggi[n][0]), fr(raggi[n + 1][0])
        ua, ub = (lambda i, g=g0: disco(TAU * i / N, g)), (lambda i, g=g1: disco(TAU * i / N, g))
        fascia(sopra[n + 1], sopra[n], ub, ua); fascia(sotto[n], sotto[n + 1], ua, ub)
    fascia(sotto[3], sopra[3], lambda i: disco(TAU * i / N, 0.97), lambda i: disco(TAU * i / N, 1.0))
    # calotta: fianco quasi dritto, spigolo tondo, cima con la piega nel mezzo
    c1 = anello(-0.002, zf + ALTO * 0.45, 0, 0.99); c2 = anello(-0.007, zf + ALTO * 0.82, 0, 0.955); c3 = anello(-0.016, zf + ALTO * 0.98, 0, 0.90)
    fascia(sopra[0], c1, lambda i: fianco(i, 0), lambda i: fianco(i, 0.45)); fascia(c1, c2, lambda i: fianco(i, 0.45), lambda i: fianco(i, 0.85))
    fascia(c2, c3, lambda i: fianco(i, 0.85), lambda i: fianco(i, 1))
    c4 = anello(-0.018, zf + ALTO * 0.97, 0, 0.52)
    for i, v in enumerate(c4): v.co.z -= 0.010 * (1 - 0.5 * abs(math.sin(TAU * i / N)))
    fascia(c3, c4, lambda i: disco(TAU * i / N, 0.50), lambda i: disco(TAU * i / N, 0.27))
    m = bm.verts.new((cx, cy, zf + ALTO * 0.97 - 0.015))
    for i in range(N):
        f = bm.faces.new((c4[i], c4[(i + 1) % N], m)); f.smooth = True
        for l, q in zip(f.loops, (disco(TAU * i / N, 0.27), disco(TAU * (i + 1) / N, 0.27), (DX, DY))): l[luv].uv = (q[0] / 1024, 1 - q[1] / 1024)
    bm.transform(MW.inverted()); bm.normal_update()
    me = bpy.data.meshes.new("cappello"); bm.to_mesh(me); tri = sum(len(f.verts) - 2 for f in bm.faces); bm.free()
    H = bpy.data.objects.new("cappello", me); bpy.context.scene.collection.objects.link(H); H.matrix_world = MW
    me.materials.append(next(m for m in C.data.materials if "head" in m.name.lower()))
    H.vertex_groups.new(name="Bip01 Head").add(range(len(me.vertices)), 1.0, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); H.select_set(True); C.select_set(True)
    bpy.context.view_layer.objects.active = C; bpy.ops.object.join()
    print("cappello:", tri, "triangoli")

    # paglia: trecce affiancate (righe larghe 7 px su 1024), ognuna con i fili incrociati a spina di pesce
    x, y = griglia(colore); chiazze = rumore(colore.n, 14 * k); fili = rng.random((colore.n, colore.n), np.float32)
    def paglia(riga, lungo):
        fra = np.abs((riga / 7) % 1 - 0.5) * 2                               # 0 in mezzo alla treccia, 1 nel solco
        spina = 0.5 + 0.5 * np.sin((lungo + np.abs((riga / 7) % 1 - 0.5) * 9) * TAU / 5.5)
        l = 0.80 + 0.20 * spina - 0.42 * gradino(fra, 0.72, 1.0) + 0.20 * (chiazze - 0.5) + 0.10 * (fili - 0.5)
        return np.clip(l, 0, 1.2)[..., None] * np.array([0.83, 0.68, 0.42], np.float32)
    d = np.hypot(x - DX, y - DY); an = np.arctan2(y - DY, x - DX)
    dentro = d < DR + 5; colore.rgb[dentro] = paglia(d, an * 90)[dentro]
    orlo = (np.abs(d - DR * 0.985) < 3); colore.rgb[orlo] *= 0.72
    st = (x > SX0 - 4) & (x < SX1 + 4) & (y > SY0 - 4) & (y < SY1 + 4); colore.rgb[st] = paglia(y - SY0, x)[st]
    nastro = st & (y > SY1 - 23)                                             # nastro scuro, scolorito dal sudore
    colore.rgb[nastro] = (np.array([0.20, 0.15, 0.12], np.float32) * (0.85 + 0.35 * chiazze[..., None] + 0.12 * (fili[..., None] - .5)))[nastro]
    ombra = st & (np.abs(y - (SY1 - 24)) < 1.5); colore.rgb[ombra] *= 0.6
    zona = dentro | st
    normali.rgb[zona] = (0.5, 0.5, 1.0); riflessi.rgb[zona] = 0.03


# ---------- i personaggi ----------
testa, testa_n, testa_s = Tex("head", "color"), Tex("head", "normal"), Tex("head", "specular")
corpo = Tex("body", "color")
X, Y = griglia(testa)


def pelle_viso(t):
    """Pelle nella texture della testa: tutto quello che sta sopra i denti e l'occhio (che sono in basso) e non è capelli."""
    c = t.rgb; mx, mn = c.max(2), c.min(2)
    calda = gradino(mx - mn, 0.10, 0.20) * gradino(lum(c), 0.18, 0.32)
    return sfoca(calda, 2 * t.k) * (Y < 715) * (1 - ((X < 175) & (Y > 600)))


def pelle_mani(t):
    """Le mani nella texture del corpo: facce sotto i polsi, trovate dai pesi delle ossa."""
    g = {v.index for v in C.vertex_groups if any(s in v.name for s in ("Hand", "Finger"))}
    mani = {v.index for v in C.data.vertices if sum(x.weight for x in v.groups if x.group in g) > 0.5}
    m = maschera(t, lambda c, n, i: all(v in mani for v in C.data.polygons[i].vertices), "body")
    c = t.rgb; return m * gradino(c[..., 0] - c[..., 2], 0.08, 0.16)


def grigi(t, m, quanto, tono):
    """Capelli brizzolati: diventano grigi prima i fili chiari e le tempie, non una mano di vernice uguale."""
    L = lum(t.rgb); ciocche = (L - sfoca(L, 5 * t.k)) / (np.std(L[m > 0.5]) + 1e-3)
    w = np.clip(quanto + 0.30 * np.clip(ciocche, -1.5, 1.5) + 0.9 * (rumore(t.n, 22 * t.k) - 0.5), 0, 1) * m
    nuovo = np.clip(0.21 + 1.7 * L + 0.045 * np.clip(ciocche, -1, 2), 0, 0.7)[..., None] * np.asarray(tono, np.float32)
    t.rgb[:] = t.rgb * (1 - w[..., None]) + nuovo * w[..., None]


def bianchi(t, m, luce):
    """Capelli bianchi: resta la trama dei fili, col fondo quasi pari (se no chioma e ciocche si staccano con una riga)."""
    dove = np.clip(m, 1e-3, 1); L = lum(t.rgb); fondo = sfoca(L * dove, 6 * t.k) / sfoca(dove, 6 * t.k); fili = L / np.maximum(fondo, 0.03) - 1
    g = np.clip(luce + 0.12 * (fondo - 0.2) + 0.20 * np.clip(fili, -1, 1.6) + 0.10 * (rumore(t.n, 26 * t.k) - 0.5), 0.25, 0.92)
    mescola(t.rgb, g[..., None] * np.array([1.0, 0.972, 0.925], np.float32), m * 0.97)


def rientra(vicino=0.02, sotto=0.008):
    """Testa e corpo di due modelli diversi: il petto che viene con la testa può bucare il vestito dell'altro. Dove sta a filo della stoffa va sotto di qualche millimetro."""
    from mathutils.bvhtree import BVHTree
    me = C.data; quale = [("body" in m.name.lower(), "head" in m.name.lower()) for m in me.materials]
    P = [MW @ v.co for v in me.vertices]; alto = max(p.z for p in P)
    del_corpo = [p for p in me.polygons if quale[p.material_index][0]]; suoi = {i for p in del_corpo for i in p.vertices}
    albero = BVHTree.FromPolygons(P, [tuple(p.vertices) for p in del_corpo]); giro = MW.to_3x3(); indietro = giro.inverted(); mossi = {}
    for i in {i for p in me.polygons if quale[p.material_index][1] for i in p.vertices} - suoi:
        if P[i].z > alto - 0.28: continue                                        # dal collo in su non si tocca niente
        dove, n, _, d = albero.find_nearest(P[i], vicino)
        if dove is None or n.dot((giro @ me.vertices[i].normal).normalized()) < 0.5: continue      # l'interno del colletto guarda dall'altra parte
        esce = (P[i] - dove).dot(n)
        if esce > -sotto: mossi[i] = indietro @ (n * -(esce + sotto))
    forme = [k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []
    for i, s in mossi.items():
        me.vertices[i].co += s
        for f in forme: f[i].co += s
    print("rientrati:", len(mossi), "vertici")


def passante(A):
    """Un passante dai soli dati della ricetta ("aspetto"), tutto facoltativo:
        eta       da 0 a 1: rughe, macchie, occhiaie
        capelli   {"bianchi": luce 0,4-0,7} oppure {"colore": [r, g, b]}; con "contorno" (punti su 1024) per chi li ha chiari quasi come la pelle;
                  "ciuffi": 0 toglie le ciocche trasparenti sciolte (una crocchia in ordine)
        barba     quanto è bianca, da 0 a 1 (per chi l'ha già)
        pelle     quanto scurirla (abbronzatura), da 0 a 0,3;  spenta: quanto toglierle colore, da 0 a 0,5
        rientra   da quanti metri il petto della testa va spinto sotto i vestiti (0,02): di meno, se il collo resta con una fossetta
        liscia    riquadri [x0, y0, x1, y1] della texture della testa (su 1024) da riempire coi colori sopra e sotto: una collana, un'ombra
        occhi     [r, g, b]
        vestiti   una lista di pezzi. "z": [da, a] = i pezzi di stoffa col centro a quell'altezza da terra, in metri; fra questi "da": [r, g, b] prende
                  solo le parti di quel colore ("raggio" = quanto simili, 0,25), "chiaro"/"scuro" solo quelle più chiare o più scure di così, "nudo": true anche la pelle (calze).
                  Che cosa farne: "colore": [r, g, b] (con "contrasto"), "canali": [2, 1, 0] (scambia i colori: un quadro rosso diventa blu),
                  "satura": 0-1 (spegne), "fiori": [r, g, b]
    Le mani e le altre parti nude prendono da sole il colore del collo, se testa e corpo sono di due modelli diversi."""
    guancia = np.median(testa.rgb[int(350 * testa.k):int(400 * testa.k), int(400 * testa.k):int(430 * testa.k)].reshape(-1, 3), 0); chiara = float(lum(guancia))
    L = lum(testa.rgb); crocchia = np.zeros(X.shape, np.float32)
    orecchie = np.maximum(ellisse(testa, 250, 360, 50, 66, .1), ellisse(testa, 774, 360, 50, 66, .1)) * (1 - (L < 0.42 * chiara) * (Y < 346))      # sopra l'orecchio può esserci una ciocca
    viso = np.maximum(ellisse(testa, 512, 350, 150, 135, .1), orecchie)
    dietro = [i for i in isole("head")[1:] if i[3][0] > 520 and i[3][1] > 640]                            # crocchia o coda: isole a parte, in basso a destra
    if dietro: insieme = set().union(*(i[0] for i in dietro)); crocchia = maschera(testa, lambda c, n, i: i in insieme, "head")
    C_ = A.get("capelli", {})
    if "contorno" in C_:
        dentro = np.zeros(X.shape, bool); K = C_["contorno"]
        for (x0, y0), (x1, y1) in zip(K, K[1:] + K[:1]):
            if y0 != y1: dentro ^= ((Y > min(y0, y1)) & (Y <= max(y0, y1))) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
        capelli = (Y < K[0][1]) & ~dentro; largo = 5
    else: capelli = ((L < 0.62 * chiara) & (viso < .5) & (Y < 500)) | ((Y < 120) & (VOCE.get("vecchio") is not None)); largo = 3      # la riga in mezzo ai capelli sembra pelle
    capelli = np.maximum(sfoca(capelli.astype(np.float32), largo * testa.k), crocchia)
    ciocche = None
    if C_ and any("opacity" in m.name.lower() for m in C.data.materials):
        ciocche = Tex("opacity", "color"); ciglia = [i for i in isole("opacity") if max(i[2]) < 0.045]
        insieme = set().union(*(i[0] for i in ciglia)) if ciglia else set(); vere = 1 - maschera(ciocche, lambda c, n, i: i in insieme, "opacity", 5)
    for t, m in [(testa, capelli)] + ([(ciocche, vere)] if ciocche else []):
        if "bianchi" in C_: bianchi(t, m, C_["bianchi"])
        if "colore" in C_: tinta(t.rgb, C_["colore"], m * 0.92, 1.0)
    if ciocche:
        if "bianchi" in C_: ciocche.px[..., 3] *= sfoca(1 - 0.75 * attaccatura(ciocche, "opacity", 0.018) * vere, 3 * ciocche.k)
        ciocche.px[..., 3] *= 1 - vere * (1 - C_.get("ciuffi", 1))
        ciocche.salva()
    p = pelle_viso(testa) * (1 - capelli)
    if A.get("barba"):
        dove = np.clip(ellisse(testa, 512, 430, 200, 110, .25) - ellisse(testa, 512, 325, 125, 70, .24), 0, 1) * gradino(Y, 350, 385) * (1 - ellisse(testa, 512, 415, 52, 11, .3))
        peli_ = dove * gradino(-L, -0.75 * chiara, -0.45 * chiara)
        g = np.clip(0.42 + 1.1 * (L - sfoca(L, 5 * testa.k)) + 0.55 * (L - 0.2), 0.2, 0.85)[..., None] * np.array([1.0, 0.97, 0.92], np.float32)
        mescola(testa.rgb, g, np.clip(peli_ * 1.3, 0, 1) * A["barba"])
        mescola(testa.rgb, (0.74, 0.71, 0.67), np.clip(sfoca((rng.random((testa.n, testa.n)) > 0.90).astype(np.float32), 1) * 4.2, 0, 1) * dove * 0.40 * A["barba"])
    if VOCE.get("vecchio") is not None: p = np.maximum(p, gradino(Y, 560, 600) * (1 - gradino(Y, 752, 760)) * (np.abs(X - 512) < 330) * (1 - capelli))       # fino in fondo al collo
    if A.get("spenta"): mescola(testa.rgb, lum(testa.rgb)[..., None] * np.array([1.05, 1.0, 0.94], np.float32), p * A["spenta"])
    if A.get("pelle"): testa.rgb[:] *= 1 - p[..., None] * A["pelle"] * np.array([0.78, 1.0, 1.14], np.float32)
    for x0, y0, x1, y1 in A.get("liscia", []):                                   # una collana dipinta, una macchia: si riempie da sopra a sotto
        m = ((X > x0) & (X < x1) & (Y > y0) & (Y < y1)).astype(np.float32); i, j = int(y0 * testa.k) - 2, int(y1 * testa.k) + 2; u = np.clip((Y - y0) / (y1 - y0), 0, 1)[..., None]
        sopra, sotto = (np.repeat(sfoca(testa.rgb, 3)[w:w + 1], testa.n, 0) for w in (i, j)); m = sfoca(m, 3 * testa.k)[..., None]; testa.rgb[:] = testa.rgb * (1 - m) + (sopra * (1 - u) + sotto * u) * m
    collo = np.median(testa.rgb[(Y > 545) & (Y < 610) & (X > 400) & (X < 624)], 0)
    q = A.get("eta", 0)
    if q:
        vero = VOCE.get("vecchio") is not None                                     # le rughe vere le mette dopo Tools/invecchia.py: qui solo colore
        if not vero: eta(testa, testa_n, q)
        else:
            r = Rughe(testa)                                                     # del collo la pelle di MakeHuman non ha pieghe
            r.solco([(430, 502), (470, 514), (512, 517), (554, 514), (594, 502)], 3.0, 0.34 * q, specchio=False); r.solco([(410, 536), (470, 551), (512, 554), (554, 551), (614, 536)], 2.8, 0.34 * q, specchio=False)
            r.solco([(425, 578), (470, 590), (512, 592), (554, 590), (599, 578)], 2.4, 0.22 * q, specchio=False); r.solco([(488, 540), (482, 590), (490, 640)], 5.0, 0.20 * q); r.applica(testa_n)
        macchie(testa, (340, 200, 690, 480), int(26 * q), 0.13 * q)
        fondi = np.maximum(ellisse(testa, 440, 314, 36, 15, .7), ellisse(testa, 584, 314, 36, 15, .7)) + .5 * np.maximum(ellisse(testa, 418, 392, 34, 44, .9), ellisse(testa, 606, 392, 34, 44, .9))
        testa.rgb[:] *= 1 - q * fondi[..., None] * np.array([0.10, 0.15, 0.12], np.float32)
        if q > .6:
            r = Rughe(testa)
            if not vero: r.solco([(410, 268), (436, 258), (466, 266)], 2.6, 0.30 * q); r.solco([(428, 378), (418, 404), (420, 440)], 5.5, 0.17 * q); r.solco([(470, 452), (490, 459), (512, 461), (534, 459), (554, 452)], 2.6, 0.30 * q, specchio=False)
            r.solco([(462, 520), (458, 580), (466, 640)], 7.0, 0.17 * q); r.applica(testa_n)
            g = rng.random((testa.n, testa.n), np.float32) - 0.5; fine = np.stack([sfoca(g, 1), sfoca(np.roll(g, 7, 0), 2)], -1); fine = fine / (fine.std((0, 1)) + 1e-6)
            testa.rgb[:] *= 1 - (p * 0.016 * q)[..., None] * (fine[..., :1] + fine[..., 1:]) * np.array([1.0, 1.25, 1.35], np.float32); testa_n.rgb[..., :2] += p[..., None] * 0.010 * q * fine
            labbra = ellisse(testa, 512, 415, 54, 22, .25) * gradino(testa.rgb[..., 0] - testa.rgb[..., 1], 0.18, 0.30); tinta(testa.rgb, (0.62, 0.40, 0.33), labbra * 0.7, 0.8)
            for s in (1, -1):                                                    # sopracciglia che si spengono
                arco = ellisse(testa, 512 + s * 72, 254, 60, 14, .5) * gradino(-lum(testa.rgb), -0.52, -0.28); mescola(testa.rgb, (0.60, 0.53, 0.46), np.clip(arco, 0, 1) * 0.72 * q)
    if A.get("occhi"):
        d = np.hypot(X - 269, Y - 954); tinta(testa.rgb, A["occhi"], (1 - gradino(d, 13, 18)) * (lum(testa.rgb) > 0.06), 0.8)
    mani = pelle_mani(corpo); BX, BY = griglia(corpo); prima = corpo.rgb.copy(); Lc = lum(prima); tocca = np.zeros(Lc.shape, np.float32)
    si = lambda m: (sfoca(m.astype(np.float32), 2) > .5).astype(np.float32)
    nudo = si((prima[..., 0] - prima[..., 2] > 0.13) & (Lc > 0.40) & (prima[..., 0] > 1.12 * prima[..., 1])); pezzi = isole("body") if A.get("vestiti") else []
    for v in A.get("vestiti", []):
        scelti = set().union(set(), *(i[0] for i in pezzi if v["z"][0] < i[1][2] < v["z"][1]))
        # il colore esce un bel po' dai bordi del pezzo (da lontano la texture si rimpicciolisce e ai bordi si vedrebbe quello vecchio), ma non sui pezzi vicini
        m = maschera(corpo, lambda c, n, i: i in scelti, "body", 14) * (1 - maschera(corpo, lambda c, n, i: i not in scelti, "body", 1)) * (1 - np.clip(mani * 1.5, 0, 1))
        if "chiaro" in v: m = m * si(Lc > v["chiaro"])
        if "scuro" in v: m = m * si(Lc < v["scuro"])
        if "da" in v:
            da = np.asarray(v["da"], np.float32); m = m * si((np.abs(prima / np.maximum(prima.sum(2, keepdims=True), 1e-3) - da / da.sum()).sum(2) < v.get("raggio", 0.25)) & (Lc > 0.02))
        elif not v.get("nudo"): m = m * (1 - nudo)
        tocca = np.maximum(tocca, m)
        if "canali" in v: corpo.rgb[:] = corpo.rgb * (1 - m[..., None]) + corpo.rgb[..., v["canali"]] * m[..., None]
        if "colore" in v: tinta(corpo.rgb, v["colore"], m, v.get("contrasto", 1.0))
        if "satura" in v: mescola(corpo.rgb, lum(corpo.rgb)[..., None] * np.array([1.02, 1.0, 0.96], np.float32), m * (1 - v["satura"]))
        if "fiori" in v:
            for r_, dx in ((0, 0.0), (1, 0.5)):
                gx, gy = (BX / 13.0 + dx) % 1 - .5, (BY / 13.0 + r_ * 0.5) % 1 - .5; d = np.hypot(gx, gy) * 13.0
                mescola(corpo.rgb, v["fiori"], ((d < 1.9 + 0.55 * np.cos(5 * np.arctan2(gy, gx))) * m).astype(np.float32) * (0.75 if r_ == 0 else 0.45))
    m = np.maximum(mani, nudo) * (1 - tocca)
    if VOCE.get("testa") != VOCE.get("corpo"): tinta(corpo.rgb, collo * 0.97, m, 0.9)
    elif A.get("pelle"): corpo.rgb[:] *= 1 - m[..., None] * A["pelle"] * np.array([0.78, 1.0, 1.14], np.float32)
    corpo.salva()


if VOCE.get("aspetto"):
    passante(VOCE["aspetto"])
    if VOCE["testa"] != VOCE["corpo"]: rientra(VOCE["aspetto"].get("rientra", 0.02))

elif chi == "don_toto":
    # contadino dell'Arneo, oltre i settanta: cotto dal sole, baffi e barba bianchi, gilet di lana sulla camicia, cappello di paglia
    p = pelle_viso(testa)
    testa.rgb[:] *= 1 - p[..., None] * np.array([0.20, 0.255, 0.29], np.float32)
    rosso = np.maximum.reduce([ellisse(testa, 512, 350, 34, 40, .8), ellisse(testa, 405, 365, 45, 45, .9), ellisse(testa, 619, 365, 45, 45, .9)])
    testa.rgb[:] *= 1 - rosso[..., None] * p[..., None] * np.array([0.0, 0.045, 0.04], np.float32)
    eta(testa, testa_n, 1.0); macchie(testa, (350, 200, 680, 480), 34, 0.20)
    # capelli corti bianchi ai lati e dietro
    cap = np.maximum(ellisse(testa, 175, 190, 175, 150, .25), ellisse(testa, 849, 190, 175, 150, .25)) * (Y < 330)
    orecchie = np.maximum(ellisse(testa, 243, 360, 48, 74, .1), ellisse(testa, 781, 360, 48, 74, .1)); cap = cap * (1 - orecchie)
    L = lum(testa.rgb); det = L - sfoca(L, 6 * testa.k)
    mescola(testa.rgb, np.clip(0.66 + 1.9 * det, 0.25, 0.95)[..., None] * np.array([1.0, 0.98, 0.94], np.float32), cap * 0.80)
    # sopracciglia grigie e folte
    for s in (1, -1):
        def zona(r, s=s):
            u = r.random(); return 512 + s * (32 + 92 * u), 262 - 17 * math.sin(math.pi * (0.15 + 0.62 * u)) + r.uniform(-5, 5)
        peli(testa, zona, 330, 10, (0.70, 0.68, 0.64), lambda x, y, s=s: (0.0 if s > 0 else math.pi) - s * 0.30, 0.4)
    # barba di tre giorni, bianca
    barba = np.clip(ellisse(testa, 512, 440, 150, 78, .3) - ellisse(testa, 512, 340, 95, 48, .3), 0, 1) * (Y > 385)
    punti = sfoca((rng.random((testa.n, testa.n)) > 0.90).astype(np.float32), 1) * 4.2
    labbra = ellisse(testa, 512, 415, 64, 10, .3)
    mescola(testa.rgb, (0.80, 0.78, 0.74), np.clip(punti, 0, 1) * barba * (1 - labbra) * 0.50)
    # baffi: pelo per pelo, dal centro verso l'angolo della bocca
    def baffi(r):
        u = r.random() ** 0.85; s = r.choice((-1, 1)); alto = 384 + 12 * u ** 1.5; basso = 404 + 15 * u ** 1.6
        return 512 + s * (2 + 66 * u), r.uniform(alto, basso)
    mescola(testa.rgb, (0.44, 0.39, 0.34), np.maximum(ellisse(testa, 484, 397, 34, 11, .4), ellisse(testa, 540, 397, 34, 11, .4)) * 0.8)
    peli(testa, baffi, 1500, 14, (0.74, 0.71, 0.655), lambda x, y: (math.pi if x < 512 else 0) + (1 if x > 512 else -1) * (1.05 - 0.55 * min(1, abs(x - 512) / 60)), 0.4)
    # occhi castani (quelli di partenza sono grigi)
    d = np.hypot(X - 269, Y - 954); iride = (1 - gradino(d, 13, 18)) * (lum(testa.rgb) > 0.06)
    tinta(testa.rgb, (0.27, 0.17, 0.10), iride, 0.8)

    # vestiti: la texture del corpo ha busto, maniche, gambe e mani in isole separate
    BX, BY = griglia(corpo); m = pelle_mani(corpo)
    corpo.rgb[:] *= 1 - m[..., None] * np.array([0.20, 0.30, 0.36], np.float32)
    def osso(*nomi):
        g = {v.index for v in C.vertex_groups if any(n in v.name for n in nomi)}
        return {v.index for v in C.data.vertices if sum(q.weight for q in v.groups if q.group in g) > 0.5}
    grigia = lambda t: (np.ptp(t.rgb, axis=2) < 0.10) * (lum(t.rgb) > 0.10)          # la camicia è l'unica cosa grigia
    stoffa = maschera(corpo, lambda c, n, i: c.z > 0.90, "body") * (1 - m) * grigia(corpo)
    stoffa = (sfoca(stoffa, 2) > 0.4).astype(np.float32)
    tinta(corpo.rgb, (0.74, 0.70, 0.62), stoffa, 1.15)
    riga = (np.abs((BX % 9.0) - 4.5) < 0.9) * stoffa; corpo.rgb[:] *= 1 - 0.30 * riga[..., None] * np.array([1.0, 0.85, 0.65], np.float32)
    busto = stoffa * (BX > 337) * (BX < 688) * (BY > 150) * (BY < 912)
    busto *= ~((np.abs(BX - 512) > 141) & (BY > 400) & (BY < 640))      # lì accanto ci sono le isole del colletto
    # gilet: davanti si apre a V sotto il colletto e lascia vedere la camicia; ai lati si ferma al giro manica
    scollo = (np.abs(BX - 512) < np.clip((715 - BY) / 165, 0, 1) * 66) & (BY > 566)
    # l'interno del colletto (facce che guardano il collo) resta camicia
    K = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and "Bip01 Neck" in o.data.bones); collo = K.matrix_world @ K.data.bones["Bip01 Neck"].head_local
    colletto = maschera(corpo, lambda c, n, i: c.z > 1.47 and math.hypot(c.x, c.y - collo[1]) < 0.12 and n.x * c.x + n.y * (c.y - collo[1]) < 0, "body") > 0.5
    gilet = sfoca((busto > 0.5) & ~scollo & ~colletto, 1.5)
    orlo = sfoca((busto > 0.5) & (scollo | colletto), 5) * (gilet > 0.5)
    lana = 0.82 + 0.36 * rng.random((corpo.n, corpo.n), np.float32)
    tinta(corpo.rgb, (0.235, 0.175, 0.13), gilet, 0.9); corpo.rgb[:] *= 1 - gilet[..., None] * (1 - lana[..., None]) - 0.75 * np.clip(orlo * 1.6, 0, 0.6)[..., None]
    for y in range(735, 900, 38):   # bottoni
        b = np.hypot(BX - 520, BY - y); corpo.rgb[b < 5.2] = (0.09, 0.07, 0.055); corpo.rgb[(b < 3.4) & (BY < y)] = (0.24, 0.19, 0.15)
    # pantaloni di fustagno marrone, con la terra sulle ginocchia e in fondo
    pant = maschera(corpo, lambda c, n, i: 0.10 < c.z < 0.97, "body") * (1 - m) * (1 - stoffa) * (BY > 34) * (BY < 480) * ((BX < 312) | (BX > 712))
    tinta(corpo.rgb, (0.37, 0.30, 0.225), pant, 1.1)
    terra = (rumore(corpo.n, 16 * corpo.k) * 0.7 + rumore(corpo.n, 4 * corpo.k) * 0.5)
    bassi = maschera(corpo, lambda c, n, i: c.z < 0.62, "body")
    mescola(corpo.rgb, (0.50, 0.32, 0.20), np.clip(sfoca(bassi, 20 * corpo.k) * gradino(terra, 0.5, 0.95), 0, 1) * 0.40 * (1 - m))
    corpo.salva()
    cappello_paglia(testa, testa_n, testa_s)

elif chi == "mamma_nzina":
    # sessant'anni passati dietro il bancone: capelli scuri che ingrigiscono, camicetta a fiorellini, grembiule del bar
    capelli = sfoca(((lum(testa.rgb) < 0.27) & (Y < 600)).astype(np.float32), 3 * testa.k)
    viso = np.maximum(ellisse(testa, 512, 350, 150, 115, .12), 0); capelli *= 1 - viso * (Y > 262)
    grigi(testa, capelli, 0.85, (1.0, 0.965, 0.92))
    ciocche = Tex("opacity", "color"); grigi(ciocche, np.ones((ciocche.n, ciocche.n), np.float32), 0.85, (1.0, 0.965, 0.92))
    chioma = (capelli > 0.9) & (Y < 200); vive = ciocche.px[..., 3] > 0.5                # stessa luce della chioma, se no si vede il taglio
    ciocche.rgb[:] *= float(lum(testa.rgb)[chioma].mean() / lum(ciocche.rgb)[vive].mean())
    # ogni ciocca parte sfumata: sul nero non si vedeva, sul grigio l'attaccatura faceva una riga dritta sulla fronte
    ciocche.px[..., 3] *= sfoca(1 - 0.9 * attaccatura(ciocche, "opacity", 0.022), 3 * ciocche.k); ciocche.salva()
    p = pelle_viso(testa); testa.rgb[:] *= 1 - p[..., None] * np.array([0.03, 0.05, 0.06], np.float32)
    eta(testa, testa_n, 1.0); macchie(testa, (400, 320, 620, 470), 12, 0.16)
    labbra = ellisse(testa, 512, 415, 52, 21, .25) * gradino(testa.rgb[..., 0] - testa.rgb[..., 1], 0.16, 0.26)
    tinta(testa.rgb, (0.60, 0.33, 0.27), labbra * 0.8, 0.9)
    # vestiti
    L = lum(corpo.rgb); bianca = (sfoca(((L > 0.30) & (np.ptp(corpo.rgb, axis=2) < 0.12)).astype(np.float32), 3) > 0.45).astype(np.float32)
    # il collo Rocketbox di questa testa è più indietro del colletto: la parte bassa rientra di 3 cm e scende dentro
    chiavi = list(C.data.shape_keys.key_blocks) if C.data.shape_keys else []; inv = MW.inverted()
    for i in {i for f in C.data.polygons if "head" in C.data.materials[f.material_index].name.lower() for i in f.vertices}:
        q = MW @ C.data.vertices[i].co; w = (1 - float(gradino(q.z, 1.500, 1.575))) * float(gradino(q.y, 0.03, 0.12))
        if w <= 0 or q.z < 1.44: continue
        d = inv.to_3x3() @ Vector((0, -0.034 * w, -0.020 * w))
        C.data.vertices[i].co += d
        for kb in chiavi: kb.data[i].co += d
    # il grembiule: pannello davanti e fianchi dalla vita in giù (z < 1,115 m), più il cordone
    grembiule = maschera(corpo, lambda c, n, i: c.z < 1.115 and abs(c.x) < 0.30, "body") * bianca
    camicia = maschera(corpo, lambda c, n, i: c.z >= 1.115 or abs(c.x) >= 0.30, "body") * bianca * (1 - grembiule)
    tinta(corpo.rgb, (0.45, 0.50, 0.55), camicia, 1.5)
    CX, CY = griglia(corpo); passo = 11.0                                        # fiorellini sfalsati, cinque petali
    for r_, dx in ((0, 0.0), (1, 0.5)):
        gx, gy = (CX / passo + dx) % 1 - .5, (CY / passo + r_ * 0.5) % 1 - .5
        d = np.hypot(gx, gy) * passo; an = np.arctan2(gy, gx)
        fiore = (d < 1.55 + 0.45 * np.cos(5 * an)) * camicia
        mescola(corpo.rgb, (0.93, 0.92, 0.88) if r_ == 0 else (0.47, 0.27, 0.32), fiore * 0.62)
    tinta(corpo.rgb, (0.27, 0.065, 0.08), grembiule, 1.25)
    m = pelle_mani(corpo); corpo.rgb[:] *= 1 - m[..., None] * np.array([0.03, 0.06, 0.07], np.float32)
    corpo.salva()

elif chi == "commissaria":
    # mandata da Roma: tailleur blu scuro, camicia bianca, caschetto cenere, occhiali, occhiaie di chi non dorme
    # pelle: contorno del viso, orecchie e collo su questa testa; il resto è caschetto (i riccioli in basso a destra compresi)
    contorno = [(170, 540), (208, 432), (216, 312), (280, 300), (328, 300), (350, 240), (375, 165), (480, 134), (630, 160), (684, 290),
                (737, 372), (752, 312), (806, 316), (806, 430), (838, 540)]
    dentro = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(contorno, contorno[1:] + contorno[:1]):
        if y0 != y1: dentro ^= ((Y > min(y0, y1)) & (Y <= max(y0, y1))) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    capelli = (Y < 524) & ~dentro | (Y > np.maximum(600, 606 + 122 * (1 - ((X - 512) / 360) ** 2))) & (X > 135) & (np.hypot(X - 269, Y - 954) > 62)
    capelli = sfoca(capelli.astype(np.float32), 2.5 * testa.k)
    cenere = lambda t: np.clip(lum(t.rgb) * 1.02, 0, 1)[..., None] * np.array([1.0, 0.965, 0.915], np.float32)
    mescola(testa.rgb, cenere(testa), capelli * 0.80)
    ciocche = Tex("f015_opacity", "color"); mescola(ciocche.rgb, cenere(ciocche), np.full((ciocche.n, ciocche.n), 0.80, np.float32)); ciocche.salva()
    # occhiali: lenti chiare (di loro sono brune e coprono gli occhi), montatura com'è
    occhiali = Tex("glasses", "color"); lente = occhiali.px[..., 3] < 0.2
    occhiali.rgb[lente] = (0.80, 0.86, 0.90); occhiali.px[..., 3][lente] = 0.06; occhiali.salva()
    eta(testa, testa_n, 0.52)
    occhiaie = np.maximum(ellisse(testa, 440, 316, 34, 14, .7), ellisse(testa, 584, 316, 34, 14, .7))
    testa.rgb[:] *= 1 - occhiaie[..., None] * np.array([0.12, 0.17, 0.12], np.float32)
    labbra = ellisse(testa, 512, 415, 54, 22, .25) * gradino(testa.rgb[..., 0] - testa.rgb[..., 1], 0.20, 0.32)
    tinta(testa.rgb, (0.66, 0.34, 0.30), labbra * 0.75, 0.9)
    L = lum(corpo.rgb); scuro = maschera(corpo, lambda c, n, i: c.z > 0.09, "body") * (sfoca((L < 0.22).astype(np.float32), 2) > 0.6) * (1 - pelle_mani(corpo))
    tinta(corpo.rgb, (0.085, 0.10, 0.145), scuro, 1.0)
    # mani e piedi del corpo di partenza sono più arancioni: prendono il colore del collo di questa testa
    c = corpo.rgb; nuda = sfoca((c[..., 0] - c[..., 2] > 0.13).astype(np.float32), 1.5) * (lum(c) > 0.16)
    tinta(corpo.rgb, (0.66, 0.475, 0.37), nuda, 0.85)
    bianca = ((corpo.rgb[..., 2] >= corpo.rgb[..., 0]) & (L > 0.45)).astype(np.float32); mescola(corpo.rgb, L[..., None] * np.array([1.0, 0.99, 0.965], np.float32), bianca)
    corpo.salva()

elif chi == "nonna_tetta":
    # ottant'anni: capelli bianchi, il viso segnato di chi ha raccolto olive, sopracciglia rade e grigie
    # contorno della pelle su questa testa: fuori, sopra il collo, è tutto capelli
    contorno = [(190, 490), (236, 440), (256, 392), (288, 332), (318, 300), (334, 250), (358, 196), (382, 162), (430, 140), (512, 134),
                (560, 147), (600, 164), (636, 168), (652, 184), (674, 228), (702, 266), (736, 306), (768, 338), (802, 362), (812, 400), (814, 440), (834, 490)]
    dentro = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(contorno, contorno[1:] + contorno[:1]):
        if y0 != y1: dentro ^= ((Y > min(y0, y1)) & (Y <= max(y0, y1))) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    capelli = (Y < 474) & ~dentro | (Y > 820) & (X > 590)                       # in basso a destra: l'interno del caschetto
    capelli = sfoca(capelli.astype(np.float32), 2.5 * testa.k)
    if lum(testa.rgb)[capelli > 0.9].mean() > 0.4: raise SystemExit("è già truccata: prima riprendi da git le texture di partenza")
    p = pelle_viso(testa) * (1 - capelli)

    bianchi(testa, capelli, 0.66)
    ciocche = Tex("opacity", "color"); cx_, cy_ = griglia(ciocche)
    ciglia = ((cx_ < 290) & (cy_ > 750)).astype(np.float32)                      # in basso a sinistra ci sono le ciglia: restano scure
    bianchi(ciocche, (1 - ciglia) * (ciocche.px[..., 3] > 0.02), 0.66)
    # le ciocche che pendono sotto la chioma prendono meno luce: più chiare e coi fili più morbidi, se no all'orecchio c'è uno scalino
    zt = max((MW @ v.co).z for v in C.data.vertices); sotto = sfoca(maschera(ciocche, lambda c, n, i: c.z < zt - 0.135, "opacity", 2), 4 * ciocche.k) * (1 - ciglia)
    piu = np.clip(0.76 + 0.8 * (ciocche.rgb - 0.66), 0.45, 0.95); ciocche.rgb[:] = ciocche.rgb * (1 - sotto[..., None]) + piu * sotto[..., None]
    ciocche.px[..., 3] *= sfoca(1 - 0.75 * attaccatura(ciocche, "opacity", 0.018) * (1 - ciglia), 3 * ciocche.k); ciocche.salva()

    # pelle: meno rosa e più spenta, qualche macchia, rughe piene
    testa.rgb[:] *= 1 - p[..., None] * np.array([0.05, 0.075, 0.075], np.float32)
    eta(testa, testa_n, 1.0); macchie(testa, (330, 200, 700, 480), 26, 0.12)
    r = Rughe(testa)                                                             # oltre a quelle di eta(): palpebre, guance e mento di una faccia magra
    r.solco([(410, 268), (436, 258), (466, 266)], 2.6, 0.30)
    r.solco([(404, 332), (426, 348), (452, 346)], 3.6, 0.17)
    r.solco([(428, 378), (418, 404), (420, 440)], 5.5, 0.15); r.solco([(386, 356), (374, 392), (384, 436)], 6.0, 0.12)
    for x in (470, 484, 498): r.solco([(x, 428), (x + 1, 440)], 1.1, 0.24)
    r.solco([(470, 452), (490, 459), (512, 461), (534, 459), (554, 452)], 2.6, 0.30, specchio=False)
    r.solco([(462, 520), (458, 580), (466, 640)], 7.0, 0.16)
    r.applica(testa_n)
    # grana fine: le grinze sottili che a ottant'anni prendono tutta la faccia (rade di traverso, fitte in su e in giù)
    g = rng.random((testa.n, testa.n), np.float32) - 0.5
    fine = np.stack([sfoca(g, 1), sfoca(np.roll(g, 7, 0), 2)], -1); fine = fine / (fine.std((0, 1)) + 1e-6)
    testa.rgb[:] *= 1 - (p * 0.018)[..., None] * (fine[..., :1] + fine[..., 1:]) * np.array([1.0, 1.25, 1.35], np.float32)
    testa_n.rgb[..., :2] += p[..., None] * 0.012 * fine
    incavo = np.maximum(ellisse(testa, 418, 392, 34, 44, .9), ellisse(testa, 606, 392, 34, 44, .9))    # guance scavate
    occhiaie = np.maximum(ellisse(testa, 440, 314, 36, 15, .7), ellisse(testa, 584, 314, 36, 15, .7))
    testa.rgb[:] *= 1 - (incavo * 0.55 + occhiaie)[..., None] * np.array([0.10, 0.15, 0.12], np.float32)
    labbra = ellisse(testa, 512, 415, 54, 22, .25) * gradino(testa.rgb[..., 0] - testa.rgb[..., 1], 0.18, 0.30)
    tinta(testa.rgb, (0.62, 0.40, 0.33), labbra * 0.8, 0.8)
    # sopracciglia: quelle scure si spengono, sopra pochi peli grigi
    for s in (1, -1):
        arco = ellisse(testa, 512 + s * 72, 254, 56, 11, .5) * gradino(-lum(testa.rgb), -0.52, -0.30)
        mescola(testa.rgb, (0.60, 0.46, 0.37), np.clip(arco, 0, 1) * 0.70)
        def zona(r, s=s):
            u = r.random(); return 512 + s * (30 + 84 * u), 256 - 9 * math.sin(math.pi * (0.15 + 0.7 * u)) + r.uniform(-3, 3)
        peli(testa, zona, 60, 7, (0.62, 0.58, 0.53), lambda x, y, s=s: (0.0 if s > 0 else math.pi) - s * 0.25, 0.4)

elif chi == "scagnozzo_03":
    # guardia de Li Fiacchi: il più grosso e il più vecchio dei tre, rasato, barba corta che ingrigisce, cicatrice, taranta tatuata sul collo
    # corpo più pesante: pancia, schiena, spalle e braccia crescono lungo la normale (senza toccare mani, collo e cucitura)
    corpo_v = {i for f in C.data.polygons if "body" in C.data.materials[f.material_index].name.lower() for i in f.vertices}
    testa_v = {i for f in C.data.polygons if "body" not in C.data.materials[f.material_index].name.lower() for i in f.vertices}
    chiavi = list(C.data.shape_keys.key_blocks) if C.data.shape_keys else []; r3 = MW.to_3x3(); inv = r3.inverted(); nome = {g.index: g.name for g in C.vertex_groups}
    qui = lambda v, *n: sum(x.weight for x in v.groups if any(k in nome[x.group] for k in n))
    # vertici doppi sulle cuciture UV: la stessa normale per tutti quelli nello stesso punto, se no la stoffa si apre
    norm = {}
    for v in C.data.vertices: norm.setdefault(tuple(round(c, 4) for c in v.co), Vector()).__iadd__(v.normal)
    mosse = {}
    for i in corpo_v - testa_v:
        v = C.data.vertices[i]; q = MW @ v.co; n = (r3 @ norm[tuple(round(c, 4) for c in v.co)]).normalized(); n.z *= 0.3
        tronco = qui(v, "Spine", "Pelvis"); braccio = qui(v, "UpperArm", "Clavicle"); avam = qui(v, "Forearm"); coscia = qui(v, "Thigh")
        pancia = math.exp(-((q.z - 1.10) / 0.13) ** 2) * max(0.0, -n.y)
        largo = tronco * (0.014 + 0.050 * pancia) + braccio * 0.013 + avam * 0.006 + coscia * 0.010
        mosse[i] = inv @ (n * largo * (1 - float(gradino(q.z, 1.44, 1.52)) * (1 - braccio)))
    for i, d in mosse.items():
        C.data.vertices[i].co += d
        for kb in chiavi: kb.data[i].co += d
    # capelli rasati: scuri, senza ciocche, con le tempie grigie
    L = lum(testa.rgb); capelli = sfoca(((L < 0.33) & (Y < 500) & (ellisse(testa, 512, 330, 165, 175, .05) < .5) & (ellisse(testa, 250, 360, 50, 66, .05) < .5) & (ellisse(testa, 774, 360, 50, 66, .05) < .5)).astype(np.float32), 5 * testa.k)
    grana = sfoca(rng.random((testa.n, testa.n), np.float32), 1); grana = (grana - grana.mean()) / grana.std()
    corti = np.clip(0.155 + 0.030 * grana + 0.10 * (sfoca(L, 5 * testa.k) - 0.2), 0.03, 0.5)[..., None] * np.array([1.0, 0.92, 0.85], np.float32)
    tempie = np.maximum(ellisse(testa, 300, 300, 75, 105, .6), ellisse(testa, 724, 300, 75, 105, .6))
    corti += (tempie * np.clip(grana, 0, 2) * 0.045 + tempie * 0.035)[..., None]
    mescola(testa.rgb, corti, capelli * 0.93)
    p = pelle_viso(testa) * (1 - capelli); testa.rgb[:] *= 1 - p[..., None] * np.array([0.11, 0.135, 0.16], np.float32)
    eta(testa, testa_n, 0.72)
    # barba corta: fondo scuro e peli fitti, grigi sul mento
    barba = np.clip(ellisse(testa, 512, 425, 190, 100, .25) - ellisse(testa, 512, 330, 128, 88, .24), 0, 1) * gradino(Y, 362, 412)
    barba = np.maximum(barba, ellisse(testa, 512, 391, 62, 10, .5)) * (1 - ellisse(testa, 512, 415, 56, 14, .3))
    mescola(testa.rgb, (0.20, 0.155, 0.13), barba * 0.52)
    def zona(r):
        while True:
            x, y = r.uniform(315, 709), r.uniform(375, 530)
            if barba[int(y * testa.k), int(x * testa.k)] > r.uniform(0.25, 0.8): return x, y
    giu = lambda x, y: math.pi / 2 + (512 - x) / 330
    peli(testa, zona, 5200, 5.5, (0.15, 0.115, 0.095), giu, 0.4)
    def mento(r):
        while True:
            x, y = r.normal(512, 42), r.normal(468, 24)
            if 0 <= y < 540 and barba[int(y * testa.k), int(x * testa.k)] > 0.4: return x, y
    peli(testa, mento, 900, 6, (0.66, 0.63, 0.59), giu, 0.4)
    # cicatrice: taglia il sopracciglio e riprende sullo zigomo
    for punti in ([(600, 226), (594, 246), (591, 268)], [(588, 318), (584, 338), (577, 362)]):
        r = Rughe(testa); r.solco(punti, 2.4, 0.9, specchio=False); mescola(testa.rgb, (0.74, 0.50, 0.43), np.clip(r.h * 1.1, 0, 1) * 0.85)
        gy, gx = np.gradient(sfoca(r.h, 1)); testa_n.rgb[..., 0] += gx * 1.4; testa_n.rgb[..., 1] -= gy * 1.4
    # la taranta sul collo, sotto l'orecchio
    tx, ty = 330, 545; ink = np.maximum(ellisse(testa, tx, ty + 7, 5.5, 8, .15), ellisse(testa, tx, ty - 4, 4, 4.5, .15))
    for lato in (1, -1):
        for ang, l in ((-62, 23), (-24, 20), (18, 20), (56, 25)):
            an = math.radians(ang); g = (tx + lato * math.cos(an) * l * .55, ty - 2 + math.sin(an) * l * .55 - 5); f = (tx + lato * math.cos(an) * l, ty - 2 + math.sin(an) * l + 3)
            for A, B in (((tx + lato * 2, ty - 2), g), (g, f)):
                vx, vy = B[0] - A[0], B[1] - A[1]; u = np.clip(((X - A[0]) * vx + (Y - A[1]) * vy) / (vx * vx + vy * vy), 0, 1)
                ink = np.maximum(ink, 1 - gradino(np.hypot(X - A[0] - u * vx, Y - A[1] - u * vy), 0.6, 1.5))
    mescola(testa.rgb, (0.10, 0.125, 0.14), ink * 0.80)
    # occhi castani
    d = np.hypot(X - 269, Y - 954); tinta(testa.rgb, (0.25, 0.16, 0.10), (1 - gradino(d, 13, 18)) * (lum(testa.rgb) > 0.06), 0.8)
    # vestiti: felpa antracite scolorita, jeans quasi neri, braccia abbronzate come il viso
    c = corpo.rgb; nuda = (sfoca(((c[..., 0] - c[..., 2] > 0.17) & (lum(c) > 0.3)).astype(np.float32), 2) > .5).astype(np.float32)
    felpa = (sfoca(((c[..., 0] - c[..., 2] > 0.025) & (nuda < .5)).astype(np.float32), 3) > .4).astype(np.float32) * (1 - nuda)
    jeans = maschera(corpo, lambda c, n, i: 0.12 < c.z < 1.05, "body") * (1 - felpa) * (1 - nuda)
    tinta(corpo.rgb, (0.150, 0.158, 0.168), felpa, 1.15); corpo.rgb[:] *= 1 + (0.30 * (rumore(corpo.n, 30 * corpo.k) - 0.5) * felpa)[..., None]
    corpo.rgb[:] *= 1 - jeans[..., None] * np.array([0.30, 0.28, 0.24], np.float32)
    collo = np.median(testa.rgb[(Y > 560) & (Y < 640) & (X > 380) & (X < 640)], 0); tinta(corpo.rgb, collo * 0.94, nuda, 0.9)   # braccia come il collo
    corpo.salva()

elif chi == "scarpone":
    # vestito nero dipinto: con la tinta di personaggi.json (che prende tutta la texture del corpo) diventavano nere anche le mani
    # le mani sono le due isole color pelle in basso ai lati, col loro margine: ritagliate giuste, da lontano il nero entrerebbe nelle dita
    BX, BY = griglia(corpo); m = sfoca((BY > 848) & (np.abs(BX - 512) > 258) & (lum(corpo.rgb) > 0.36), 2)
    corpo.rgb[:] *= 1 - (1 - m[..., None]) * (1 - np.array([46, 47, 54], np.float32) / 255)
    corpo.salva()
else:
    raise SystemExit("personaggio senza trucco: " + chi)

testa.salva(); testa_n.salva()
if not GIOCO:
    testa_s.salva()
    if len(a) > 1: bpy.ops.wm.save_as_mainfile(filepath=a[1])
    else: bpy.ops.wm.save_mainfile()
print("trucco fatto:", chi)
