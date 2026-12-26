#!/usr/bin/env python3
"""
Gli anziani veri: la faccia e il corpo di un passante Rocketbox (che ha sempre una quarantina d'anni) portati a ottanta. Niente Blender.

    python3 Tools/invecchia.py --mpfb <mpfb.zip> --assets <makehuman_system_assets_cc0.zip> [--cartella <prove>] [id ...]

Senza id: tutte le voci della ricetta con "vecchio" (Modelli/personaggi/folla_salento.json). L'ordine è Tools/genera_folla_rocketbox.py, questo, e
per ultimo Tools/corporature.py: non lo chiama nessuno da solo, perché vuole python3 con Pillow e quello di Blender non ce l'ha.
Da MakeHuman (CC0, vedi Tools/corpo_makehuman.py per i due zip) si prende la differenza fra una testa giovane e la stessa testa vecchia: guance e
palpebre scese, labbra sottili, collo molle. Le due facce si fanno combaciare con dei punti (occhi, naso, bocca, orecchie...: PUNTI) e lo
spostamento si porta sui vertici della nostra; nello stesso modo le rughe della sua pelle anziana finiscono sulla nostra texture. Il corpo fa lo stesso
con Tools/corporature.py: spalle, seno e vita di una persona anziana. "vecchio" ha, tutto facoltativo:
    viso    quanto invecchia la faccia (1)          rughe   quanto si vedono le rughe della pelle (1)
    corpo   quanto invecchia il corpo (1)           tacco   altezza a cui abbassare i tacchi, in metri: vuoto = scarpe come sono
    gonna   quanto allungare la gonna (1 = com'è)    coda    quanto accorciare la coda di cavallo (0,4 = quasi una crocchia)
    calvo   quanto è pelato, da 0,2 (stempiato) a 1 (tutta la cima)
Un personaggio si invecchia una volta sola: la seconda si rifiuta (il segno è nella voce Creator dell'FBX).
"""
import argparse
import json
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from corpo_makehuman import Libreria                                  # noqa: E402
from fbx_corpo import PERSONAGGI, Arr, Corpo                          # noqa: E402

RICETTA = os.path.join(QUI, "..", "Modelli", "personaggi", "folla_salento.json")
SEGNO = b" + invecchia.py"
# gli stessi punti sulle due mappe del viso: la nostra su 1024 (uguale per tutte le teste Rocketbox) e quella di MakeHuman raddrizzata su 2048
# (x = v, y = u). A destra del naso; quelli fuori dal mezzo valgono anche a sinistra
MEZZO_NOSTRO, MEZZO_MH = 512.2, 989.5
PUNTI = [((512, 150), (989.5, 1570)), ((512, 252), (989.5, 1683)), ((512, 282), (989.5, 1708)), ((512, 348), (989.5, 1788)), ((512, 377), (989.5, 1811)),
         ((512, 397), (989.5, 1834)), ((512, 413), (989.5, 1855)), ((512, 422), (989.5, 1877)), ((512, 447), (989.5, 1908)), ((512, 468), (989.5, 1923)), ((512, 504), (989.5, 1960)),
         ((512, 543), (989.5, 2030)), ((553, 291), (1036, 1720)), ((611, 293), (1080, 1716)), ((582, 276), (1058, 1707)), ((585, 305), (1058, 1726)),
         ((582, 252), (1058, 1684)), ((547, 360), (1021, 1792)), ((525, 362), (1004, 1799)), ((559, 416), (1023, 1863)), ((753, 366), (1269, 1740))]
# che cosa si aggiunge al vecchio di MakeHuman (che da solo è gentile)
_OCCHI = {f"eyes/{s}-eye-{k}": v for s in "lr" for k, v in (("bag-incr", .7), ("eyefold-down", .5), ("eyefold-angle-down", .6))}
ALTRO = {"female": {"head/head-age-incr": .6, "mouth/mouth-upperlip-volume-decr": .5, "mouth/mouth-lowerlip-volume-decr": .4, "neck/neck-double-incr": .7,
                    "mouth/mouth-laugh-lines-in": .8, "chin/chin-jaw-drop-incr": .15, **_OCCHI},
         "male": {"head/head-age-incr": .7, "mouth/mouth-upperlip-volume-decr": .6, "mouth/mouth-lowerlip-volume-decr": .5, "neck/neck-double-incr": .5,
                  "nose/nose-point-down": .3, "mouth/mouth-laugh-lines-in": .7, **_OCCHI}}
CORPO = {"female": (dict(anni=1., muscoli=.35, peso=.66, seno=.62, altro={"stomach/stomach-pregnant-incr": .22, "torso/measure-waist-circ-incr": .55, "torso/torso-vshape-decr": .4}), (1.25, 1.2, 1.2)),
         "male": (dict(anni=1., muscoli=.35, peso=.58, altro={"stomach/stomach-pregnant-incr": .28, "torso/measure-waist-circ-incr": .3, "torso/torso-vshape-decr": .5}), (1.2, 1.2, 1.2))}


def gradino(x, da, a):
    u = np.clip((x - da) / (a - da), 0, 1)
    return u * u * (3 - 2 * u)


def sfoca(m, r):
    """Tre medie mobili, r in pixel (come in personaggi_trucco.py)."""
    r = max(1, int(round(r)))
    m = m.astype(np.float64)
    for _ in range(3):
        for asse in (0, 1):
            c = np.cumsum(np.pad(m, [(r + 1, r) if i == asse else (0, 0) for i in range(m.ndim)], mode="edge"), axis=asse)
            n = m.shape[asse]
            m = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), asse) - np.take(c, range(0, n), asse)) / (2 * r + 1)
    return m


# ---------- MakeHuman: la testa giovane e la stessa vecchia ----------
class Modello:
    def __init__(self, L, sesso):
        vt, facce, g = [], [], ""
        for r in L.m.read("data/3dobjs/base.obj").decode().splitlines():
            if r.startswith("vt "):
                vt.append([float(x) for x in r.split()[1:3]])
            elif r.startswith("g "):
                g = r[2:].strip()
            elif r.startswith("f ") and g == "body":
                q = [[int(y) - 1 for y in x.split("/")[:2]] for x in r.split()[1:]]
                facce += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        F = np.array(facce)
        self.uv = np.array(vt)[:, ::-1] * 2048                          # raddrizzata: x = v, y = u
        a, b = L.umano(sesso, anni=.55), L.umano(sesso, anni=1., altro=ALTRO[sesso])
        F = F[a[F[:, :, 0], 1].mean(1) > a[F[:, :, 0], 1].max() - 3.0]
        # via l'interno di occhi e bocca: sono isole piccole
        p = np.arange(len(self.uv))

        def capo(i):
            while p[i] != i:
                p[i] = p[p[i]]
                i = p[i]
            return i
        for x, y, z in F[:, :, 1]:
            p[capo(y)] = p[capo(z)] = capo(x)
        isola = np.array([capo(i) for i in F[:, 0, 1]])
        F = F[np.isin(isola, [i for i in set(isola) if np.ptp(a[F[isola == i][:, :, 0].ravel()], 0).max() > 1.2])]
        self.t, self.tuv = F[:, :, 0], F[:, :, 1]
        self.usati = np.unique(self.t)
        # il cranio del vecchio torna su quello del giovane: resta solo quello che è sceso
        occhi = self.punti([(1036, 1720)], a)[0]
        k = self.usati[(a[self.usati, 1] > occhi[1] + .25) & (a[self.usati, 1] > occhi[1] + .6 * (a[self.usati, 2] - .5))]
        ca, cb = a[k].mean(0), b[k].mean(0)
        U, _, Vt = np.linalg.svd((b[k] - cb).T @ (a[k] - ca))
        R = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt).T
        self.giovane, self.vecchio = a, (b - cb) @ R.T + ca

    def punti(self, xy, v):
        return su_mappa(self.uv[self.tuv], v[self.t], xy)


def su_mappa(U, V, xy):
    """I punti nello spazio che stanno sotto le coordinate xy della texture. U, V: [triangolo, angolo, ...]."""
    A, B, C = U[:, 0], U[:, 1], U[:, 2]
    d = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    fuori = []
    for x, y in xy:
        s = ((x - A[:, 0]) * (C[:, 1] - A[:, 1]) - (y - A[:, 1]) * (C[:, 0] - A[:, 0])) / d
        t = ((B[:, 0] - A[:, 0]) * (y - A[:, 1]) - (B[:, 1] - A[:, 1]) * (x - A[:, 0])) / d
        k = int(np.argmax(np.minimum(np.minimum(s, t), 1 - s - t)))      # dentro, o il più vicino
        fuori.append(V[k, 0] * (1 - s[k] - t[k]) + V[k, 1] * s[k] + V[k, 2] * t[k])
    return np.array(fuori)


def piega(da, a):
    """La deformazione morbida che porta i punti "da" sui punti "a" (spline di lamina sottile nello spazio)."""
    n = len(da)
    K = np.linalg.norm(da[:, None] - da[None], axis=2) + np.eye(n) * 1e-3
    P = np.c_[np.ones(n), da]
    w = np.linalg.solve(np.block([[K, P], [P.T, np.zeros((4, 4))]]), np.r_[a, np.zeros((4, 3))])
    return lambda q: np.linalg.norm(q[:, None] - da[None], axis=2) @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]


# ---------- il nostro personaggio ----------
class Persona:
    def __init__(self, percorso):
        self.c = c = Corpo(percorso)
        self.V = c.posa()
        self.pelle = np.array(["head" in c.mat[m] for m in c.m])
        self.U = c.uvc * [1024, -1024] + [0, 1024]
        ut = self.U[c.c]
        # i bulbi degli occhi stanno in un angolo della texture (269, 955)
        k = self.pelle & (np.hypot(ut[:, :, 0].mean(1) - 269, ut[:, :, 1].mean(1) - 955) < 60)
        self.bulbi = np.zeros(len(self.V), bool)
        self.bulbi[c.t[k]] = True
        self.viso = self.pelle & ~k & (ut[:, :, 1].max(1) < 730)        # le facce della mappa del viso e del collo
        self.pelle_sola = np.zeros(len(self.V), bool)                    # vertici della testa e non del vestito
        self.pelle_sola[c.t[self.pelle]] = True
        self.pelle_sola[c.t[~self.pelle]] = False
        self.occhio = self.punti([(553, 291), (611, 293)]).mean(0)

    def punti(self, xy):
        return su_mappa(self.U[self.c.c[self.viso]], self.V[self.c.t[self.viso]], xy)


def coppie(M, P):
    """I punti che si corrispondono: del viso, dalle due mappe; del collo, presi alla stessa altezza."""
    nostri = [(MEZZO_NOSTRO + s * (x - 512), y) for (x, y), _ in PUNTI for s in ((1, -1) if x != 512 else (1,))]
    loro = [(MEZZO_MH + s * (x - 989.5), y) for _, (x, y) in PUNTI for s in ((1, -1) if x != 989.5 else (1,))]
    a, b = M.punti(loro, M.giovane), P.punti(nostri)
    scala = abs(b[1:, None] - b[None, 1:]).max() / abs(a[1:, None] - a[None, 1:]).max()
    oa, ob = M.punti([(1036, 1720), (1080, 1716)], M.giovane).mean(0), P.occhio

    def taglio(v, y, largo):                                            # davanti e ai lati, a quell'altezza
        k = v[np.abs(v[:, 1] - y) < largo]
        k = k[np.abs(k[:, 0]) < np.percentile(np.abs(k[:, 0]), 98) + 1e-9]
        davanti, lato = k[np.argmax(k[:, 2] - 3 * np.abs(k[:, 0]))], k[np.argmax(np.abs(k[:, 0]))]
        return [[0, y, davanti[2]], [abs(lato[0]), y, lato[2]], [-abs(lato[0]), y, lato[2]]]
    va, vb = M.giovane[M.usati], P.V[np.unique(P.c.t[P.viso])]
    for h in (.150, .175):
        a = np.r_[a, taglio(va, oa[1] - h / scala, .01 / scala)[:1]]
        b = np.r_[b, taglio(vb, ob[1] - h, .01)[:1]]
    return a, b


def vicino(q, W, dV, largo):
    """Lo spostamento dV dei punti W portato sui punti q: media pesata attorno al più vicino, larga "largo" metri."""
    fuori = np.zeros((len(q), dV.shape[1]))
    for a in range(0, len(q), 512):
        d = np.sqrt(((q[a:a + 512, None] - W[None]) ** 2).sum(2))
        w = np.exp(-(d - d.min(1)[:, None]) ** 2 / (2 * largo ** 2))
        fuori[a:a + 512] = w @ dV / w.sum(1)[:, None]
    return fuori


def viso(M, P, quanto):
    a, b = coppie(M, P)
    f = piega(a, b)
    W, D = f(M.giovane[M.usati]), f(M.vecchio[M.usati])
    V = P.V
    alto = V[:, 1] - P.occhio[1]
    dove = np.where((alto > -.20) & (np.abs(V[:, 0]) < .13) & ~P.bulbi)[0]
    d = np.zeros_like(V)
    d[dove] = vicino(V[dove], W, D - W, .004) * (quanto * gradino(alto[dove], -.195, -.135))[:, None]
    # il naso cresce appena; le sopracciglia non scendono verso il naso (sembrerebbe arrabbiato)
    x, y = np.abs(V[:, 0]), V[:, 1] - P.occhio[1]
    naso = (1 - gradino(np.hypot(x / .022, (y + .028) / .032), .6, 1.3)) * gradino(V[:, 2] - P.occhio[2], .0, .015)
    d *= (1 - .65 * naso)[:, None]
    ciglio = (1 - gradino(x, .018, .036)) * gradino(y, .002, .016) * (1 - gradino(y, .040, .060))
    d[:, 1] = np.where(d[:, 1] < 0, d[:, 1] * (1 - .85 * ciglio), d[:, 1])
    # le palpebre restano davanti al bulbo
    i = np.where(P.bulbi)[0]
    for s in (1, -1):
        o = V[i[V[i, 0] * s > 0]]
        A = np.linalg.lstsq(np.c_[2 * o, np.ones(len(o))], (o ** 2).sum(1), rcond=None)[0]        # la sfera che passa per i suoi punti
        centro, r = A[:3], np.sqrt(A[3] + (A[:3] ** 2).sum())
        q = V + d - centro
        l0, l = np.linalg.norm(V - centro, axis=1), np.linalg.norm(q, axis=1)
        k = (l0 < r + .012) & ~P.bulbi & (V[:, 2] > centro[2]) & (l < np.minimum(l0, r + .0012))
        d[k] = (q * (np.minimum(l0, r + .0012) / np.maximum(l, 1e-9))[:, None] + centro - V)[k]
    return d, f


def nello_spazio(P, quali, n):
    """Dove sta nello spazio (posa a T) ogni pixel della texture, larga n, per i triangoli scelti; il resto è nan."""
    dove = np.full((n, n, 3), np.nan)
    for q, v in zip(P.U[P.c.c[quali]] * n / 1024, P.V[P.c.t[quali]]):
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, n)
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])
        if abs(d) < 1e-9:
            continue
        s = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (Y - q[0, 1]) * (q[2, 0] - q[0, 0])) / d
        t = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (q[1, 1] - q[0, 1]) * (X - q[0, 0])) / d
        k = (s > -.05) & (t > -.05) & (s + t < 1.05)
        dove[y0:y1, x0:x1][k] = (v[0] * (1 - s - t)[..., None] + v[1] * s[..., None] + v[2] * t[..., None])[k]
    return dove


def pelato(P, cartella, quanto):
    """Capelli che se ne vanno dalla fronte (0,4 = stempiato) e da tutta la cima della testa (1): sotto c'è la pelle, con qualche macchia."""
    from PIL import Image
    nome = next(n for n in P.c.mat if "head" in n).split(".")[0]
    file = os.path.join(cartella, nome + "_color.png")
    im = Image.open(file)
    n = im.size[0]
    px = np.asarray(im.convert("RGBA")).astype(np.float64) / 255
    rgb = px[..., :3]
    p = nello_spazio(P, P.pelle & ~P.bulbi[P.c.t[:, 0]], n)
    alto, x, fronte = p[..., 1] - P.occhio[1], np.abs(p[..., 0]), P.occhio[2] - p[..., 2]          # sopra gli occhi, di lato, indietro
    caso = np.random.default_rng(sum(map(ord, P.c.nome)))
    mosso = sfoca(caso.random((n, n)), 5 * n / 512)
    mosso = (mosso - mosso.mean()) / mosso.std() * .0018
    fino = .02 + .17 * quanto                                               # fin dove arriva all'indietro
    soglia = .047 + .16 * np.clip(fronte, 0, None) + .9 * np.clip(x - .045, 0, None) + mosso
    dentro = gradino(alto - soglia, -.009, .011) * (1 - gradino(fronte + mosso * 2, fino - .035, fino + .01))
    dentro = np.nan_to_num(dentro)
    for _ in range(3):                                                       # oltre il bordo dei pezzi di texture
        dentro = np.maximum.reduce([dentro] + [np.roll(dentro, d, a) for d in (1, -1) for a in (0, 1)])
    Y, X = (np.mgrid[0:n, 0:n] + .5) * 1024 / n
    base = np.median(rgb[(np.abs(X - 512) < 130) & (Y > 180) & (Y < 215)], 0)
    fine, larga = (g / g.std() for g in (sfoca(caso.random((n, n)) - .5, r) for r in (1, 11 * n / 512)))
    pelle = base * (1.03 + .022 * fine + .028 * larga)[..., None]
    macchie = gradino(sfoca(caso.random((n, n)), 3 * n / 512), .565, .60)[..., None] * np.array([.12, .20, .26])
    a = sfoca(dentro, 1.2 * n / 512)[..., None]
    rgb = rgb * (1 - a) + pelle * (1 - macchie) * a
    Image.fromarray((np.clip(np.dstack([rgb, px[..., 3:]]), 0, 1) * 255 + .5).astype(np.uint8)).convert(im.mode).save(file, optimize=True)
    for tipo, piatto in (("_normal", (128, 128, 255)), ("_specular", None)):                        # via anche il rilievo dei capelli
        fn = os.path.join(cartella, nome + tipo + ".png")
        if os.path.exists(fn):
            im = Image.open(fn)
            N = np.asarray(im.convert("RGB")).astype(np.float64)
            m = im.size[0]
            w = np.asarray(Image.fromarray(a[..., 0].astype(np.float32)).resize((m, m), Image.BOX))[..., None]
            colore = np.array(piatto) if piatto else np.median(N[int(.20 * m):int(.23 * m), int(.45 * m):int(.55 * m)].reshape(-1, 3), 0)
            Image.fromarray(np.clip(N * (1 - w) + colore * w + .5, 0, 255).astype(np.uint8)).convert(im.mode).save(fn, optimize=True)


def rughe(M, P, f, pelle, cartella, quanto):
    """La pelle anziana di MakeHuman sulla nostra: la grana e le rughe sono le sue, il colore di fondo resta il nostro."""
    from PIL import Image
    nome = next(n for n in P.c.mat if "head" in n).split(".")[0]
    file = os.path.join(cartella, nome + "_color.png")
    im = Image.open(file)
    n = im.size[0]
    px = np.asarray(im.convert("RGBA")).astype(np.float64) / 255
    dove = nello_spazio(P, P.viso, n)
    Y, X = (np.mgrid[0:n, 0:n] + .5) * 1024 / n
    k = ~np.isnan(dove[..., 0]) & (Y < 620) & (np.abs(X - 512) < 300)
    p = dove[k]
    # il punto più vicino sulla faccia di MakeHuman, e di lì il suo pixel
    W = f(M.giovane)
    attorno = {}
    for i, t in enumerate(M.t):
        for v in t:
            attorno.setdefault(v, []).append(i)
    larghe = max(len(attorno[v]) for v in M.usati)
    T = np.array([(attorno[v] * larghe)[:larghe] for v in M.usati])
    u = np.zeros((len(p), 2))
    for a in range(0, len(p), 1024):
        q = p[a:a + 1024]
        v = T[np.argmin(((q[:, None] - W[M.usati][None]) ** 2).sum(2), 1)]            # [pixel, triangolo]
        A, B, C = (W[M.t[v][..., j]] for j in range(3))
        e, g, h = B - A, C - A, q[:, None] - A
        ee, eg, gg, he, hg = (e * e).sum(2), (e * g).sum(2), (g * g).sum(2), (h * e).sum(2), (h * g).sum(2)
        den = np.maximum(ee * gg - eg * eg, 1e-18)
        s, t = np.clip((gg * he - eg * hg) / den, 0, 1), np.clip((ee * hg - eg * he) / den, 0, 1)
        z = np.maximum(s + t, 1)
        s, t = s / z, t / z
        dist = ((h - e * s[..., None] - g * t[..., None]) ** 2).sum(2)
        j = np.argmin(dist, 1)
        r = np.arange(len(q))
        uv = M.uv[M.tuv[v[r, j]]]
        u[a:a + 1024] = uv[:, 0] * (1 - s[r, j] - t[r, j])[:, None] + uv[:, 1] * s[r, j][:, None] + uv[:, 2] * t[r, j][:, None]
    # pelle: immagine diritta com'è nello zip (u orizzontale, v dal basso)
    S = np.asarray(pelle).astype(np.float64) / 255
    x, y = np.clip(u[:, 1], 0, 2046.9), np.clip(2048 - u[:, 0], 0, 2046.9)
    i, j = x.astype(int), y.astype(int)
    a, b = (x - i)[:, None], (y - j)[:, None]
    colore = (S[j, i] * (1 - a) + S[j, i + 1] * a) * (1 - b) + (S[j + 1, i] * (1 - a) + S[j + 1, i + 1] * a) * b
    vecchia, peso = np.zeros((n, n, 3)), k.astype(np.float64)
    vecchia[k] = colore
    vecchia[~k] = colore.mean(0)
    rgb = px[..., :3]

    def ovale(cx, cy, rx, ry, bordo):
        return 1 - gradino(np.hypot((X - cx) / rx, (Y - cy) / ry), 1 - bordo, 1 + bordo)
    # dove la nostra è pelle: capelli e sopracciglia (grigi) restano i nostri, e così il buco degli occhi, le narici e il taglio della bocca
    largo = 44 * n / 1024
    rosa = sfoca(rgb[..., 0] - rgb[..., 2], 1.5 * n / 512)                    # la pelle è rosa, i capelli grigi no
    tipico = np.median(rosa[(Y > 330) & (Y < 400) & (np.abs(np.abs(X - 512) - 85) < 25)])
    carne = sfoca(gradino(rosa, .42 * tipico, .70 * tipico), 2 * n / 512)
    peso = sfoca(peso, 3 * n / 512) * carne * (1 - gradino(np.abs(X - 512), 180, 235)) * (1 - gradino(Y, 500, 585))
    for s in (1, -1):
        peso *= 1 - np.clip(ovale(512 + s * 71, 290, 35, 17, .22) + ovale(512 + s * 13, 362, 13, 9, .3), 0, 1)
        peso *= 1 - .9 * ovale(512 + s * 76, 250, 66, 21, .45)                 # le sue sopracciglia scure
    peso *= 1 - ovale(512, 414, 60, 7, .5)
    peso *= gradino(Y, 165, 200)                                            # l'ombra dei suoi capelli in cima alla fronte
    # all'attaccatura i capelli di prima avevano lasciato un'ombra colorata: prende il colore della guancia
    guancia = np.median(rgb[(peso > .8) & (Y > 330) & (Y < 400)], 0)
    a = (carne * (1 - gradino(Y, 170, 235)) * (np.abs(X - 512) < 260) * .85)[..., None]
    rgb = rgb * (1 - a) + a * (.72 * guancia / guancia.mean() + .28) * rgb.mean(2)[..., None]
    # il fondo (colore largo) resta il nostro; la grana e le rughe sono le sue. Le medie contano solo la pelle
    fondo = lambda c: sfoca(c * peso[..., None], largo) / np.maximum(sfoca(peso, largo), 1e-3)[..., None]
    medio = sfoca(vecchia, 5 * n / 1024)
    ombre = np.clip(medio / np.maximum(fondo(vecchia), 1e-3), .5, 1.25) ** (1.5 * quanto)      # occhiaie, solchi, pieghe
    grana = np.clip(vecchia / np.maximum(medio, 1e-3), .7, 1.25) ** (2.5 * quanto)             # le grinze sottili
    segno = ombre * grana
    nuovo = fondo(rgb) * segno
    # le ombre grandi del vecchio (occhiaie, solchi) stanno anche nel colore largo: se ne porta una parte
    p = (peso * .85)[..., None]
    rgb = rgb * (1 - p) + nuovo * p
    fuori = np.dstack([rgb, px[..., 3:]])
    Image.fromarray((np.clip(fuori, 0, 1) * 255 + .5).astype(np.uint8)).convert(im.mode).save(file, optimize=True)
    # le stesse rughe come rilievo
    fn = os.path.join(cartella, nome + "_normal.png")
    if os.path.exists(fn):
        im = Image.open(fn)
        m = im.size[0]
        luce = np.asarray(Image.fromarray((segno.mean(2) * peso + 1 - peso).astype(np.float32)).resize((m, m), Image.BOX)).astype(np.float64)
        gy, gx = np.gradient(luce)
        N = np.asarray(im.convert("RGBA")).astype(np.float64)
        N[..., 0] -= gx * 255 * 1.1 * quanto
        N[..., 1] += gy * 255 * 1.1 * quanto
        Image.fromarray(np.clip(N + .5, 0, 255).astype(np.uint8)).convert(im.mode).save(fn, optimize=True)


# ---------- il corpo ----------
def corpo(L, P, nome, quanto):
    """Vita, seno, spalle e braccia di una persona anziana: la differenza fra due corpi di MakeHuman, con le regole di Tools/corporature.py."""
    from bagnanti import sulle_ossa
    from corporature import GRUPPI, MEDIO, OSSA, donna, forme
    sesso = "female" if donna(nome) else "male"
    p, nomi = sulle_ossa(L, P.c, sesso, MEDIO)[:2]
    g = np.array([p.w[:, [k for k, n in enumerate(nomi) if any(x in OSSA[n] for x in G)]].sum(1) for G in GRUPPI]).T
    dati, calca = CORPO[sesso]
    D = {"vecchio": (sulle_ossa(L, P.c, sesso, dati)[0].v - p.v, tuple(quanto * x for x in calca), 0)}
    return forme(P.c, p.v, g, D)[1]["vecchio"]


def piedi(P, V, tacco):
    """Le scarpe col tacco diventano basse: la suola del calcagno scende a "tacco" metri e lo spillo si accorcia e si allarga."""
    c, V = P.c, V.copy()
    for s in ("L", "R"):
        k = np.where((c.pesi("foot." + s, "toe." + s) > .35) & (V[:, 1] < .16))[0]
        q = V[k]
        punta = q[(q[:, 1] < .006) & (q[:, 2] < -.04)]                       # dove lo spillo tocca terra
        if not len(punta):
            continue
        centro = punta[:, [0, 2]].mean(0)
        r = np.hypot(q[:, 0] - centro[0], q[:, 2] - centro[1])
        dietro = q[:, 2] < -.035
        suola = q[dietro & (r > .0195), 1].min()                             # la suola del calcagno, senza lo spillo
        spillo = dietro & (r <= .0195) & (q[:, 1] < suola + .008)
        pianta = c.osso("DEF-toe." + s)[2] - .060
        giu = (suola - tacco) * (1 - gradino(q[:, 2], -.060, pianta))
        n = q.copy()
        n[:, 1] -= giu * (1 - np.clip((q[:, 1] - suola - .004) / (.135 - suola), 0, 1))
        n[spillo, 1] = np.clip(q[spillo, 1], 0, None) * tacco / suola
        for y in np.unique(np.round(q[spillo, 1], 2)):                       # anello per anello, fino alla larghezza del calcagno
            i = spillo & (np.abs(q[:, 1] - y) < .006)
            o = q[i][:, [0, 2]] - centro
            n[np.ix_(np.where(i)[0], [0, 2])] = centro + o * max(1, .021 / max(np.hypot(*o.T).max(), 1e-4))
        V[k] = n
    return V


def isole(P, mat):
    """I triangoli di un materiale e, per ognuno, il suo pezzo di texture."""
    c = P.c
    k = np.array([mat in c.mat[m] for m in c.m])
    _, inv = np.unique(np.c_[P.V[c.vc].round(4), c.uvc.round(4)], axis=0, return_inverse=True)
    ang, p = inv.ravel()[c.c[k]], np.arange(inv.max() + 1)

    def capo(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    for x, y, z in ang:
        p[capo(y)] = p[capo(z)] = capo(x)
    return c.t[k], np.array([capo(i) for i in ang[:, 0]])


def gonna(P, V, quanto):
    """La gonna più lunga: i suoi pezzi di texture (larghi, con l'orlo attorno al ginocchio) si stirano dalla vita in giù, e l'orlo segue lo stinco."""
    c = P.c
    t, isola = isole(P, "body")
    suoi = np.zeros(len(V), bool)
    for x in set(isola):
        i = np.unique(t[isola == x])
        if .38 < P.V[i, 1].min() < .62 and np.ptp(P.V[i, 0]) > .15:
            suoi[i] = True
    if not suoi.any():
        raise SystemExit(P.c.nome + ": gonna non trovata")
    # anche i vertici doppi delle cuciture, che stanno nello stesso posto
    posti = {tuple(x) for x in P.V[suoi].round(4)}
    suoi = np.array([tuple(x) in posti for x in P.V.round(4)])
    V, vita = V.copy(), P.V[suoi, 1].max()
    V[suoi, 1] = vita - (vita - V[suoi, 1]) * (1 + (quanto - 1) * gradino(vita - V[suoi, 1], 0, .15))
    stinco = .95 * (1 - gradino(V[:, 1], .38, .55))
    pesi = {}
    for s in ("L", "R"):
        a, b = c.pesi("thigh." + s), c.pesi("shin." + s)
        tot = a + b
        pesi["DEF-shin." + s] = np.where(suoi, np.maximum(b, tot * stinco), b)
        pesi["DEF-thigh." + s] = tot - pesi["DEF-shin." + s]
    for o in c.fbx.oggetti:
        if o.nome == "Deformer" and o.p(2) == "Cluster" and c._cluster.get(o.id) in pesi:
            x = pesi[c._cluster[o.id]]
            i = np.where(x > 1e-4)[0]
            o.f("Indexes").prop[0], o.f("Weights").prop[0] = ("i", Arr.da("i", i)), ("d", Arr.da("d", x[i]))
    return V


def coda(P, V, quanto):
    """Una coda di cavallo raccolta in una crocchia bassa: i suoi punti si stringono verso il laccio."""
    c, V = P.c, V.copy()
    t, isola = isole(P, "head")
    # la coda: pezzi di texture a parte, dietro il collo
    i = np.unique(np.concatenate([t[isola == x].ravel() for x in set(isola) if P.V[t[isola == x].ravel(), 2].max() < P.occhio[2] - .10 and (isola == x).sum() < 400]))
    q = V[i]
    laccio = q[q[:, 1] > q[:, 1].max() - .02].mean(0)
    capelli = np.zeros(len(V), bool)
    capelli[i] = True
    for m, n in enumerate(c.mat):                                              # e le ciocche trasparenti attorno
        if "opacity" in n:
            j = np.unique(c.t[c.m == m])
            capelli[j[(V[j, 1] < laccio[1] + .01) & (V[j, 2] < laccio[2] + .02)]] = True
    d = V[capelli] - laccio
    giu = gradino(-d[:, 1], 0, .03)
    d[:, 1] = np.where(d[:, 1] < 0, d[:, 1] * quanto, d[:, 1])
    d[:, 2] = d[:, 2] * (1 - giu * (1 - max(quanto, .6)))
    d[:, 0] *= 1 + .25 * giu
    V[capelli] = laccio + d
    return V


def normali_di(v, t):
    """Le normali della superficie saldata: i vertici nello stesso posto hanno la stessa."""
    _, i = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    i = i.ravel()
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n = np.zeros((i.max() + 1, 3))
    for k in range(3):
        np.add.at(n, i[t[:, k]], f)
    n = n[i]
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def scrivi(P, V):
    """I vertici nuovi nell'FBX. Le normali girano quanto è girata la superficie sotto."""
    c = P.c
    ln = c.geo.f("LayerElementNormal")
    n = ln.f("Normals").p(0).reshape(-1, 3)
    if ln.f("NormalsIndex"):
        n = n[ln.f("NormalsIndex").p(0)]
    R = c._riposo[:3, :3] / np.cbrt(abs(np.linalg.det(c._riposo[:3, :3])))
    n = n @ R.T * [1, 1, -1]
    a, b = normali_di(P.V, c.t)[c.vc], normali_di(V, c.t)[c.vc]
    x, cos = np.cross(a, b), (a * b).sum(1)[:, None]                     # la rotazione più corta da a a b (Rodrigues)
    m = n * cos + np.cross(x, n) + x * (x * n).sum(1)[:, None] / np.maximum(1 + cos, 1e-3)
    m = np.where(cos > -.5, m, n)
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    # in fondo al collo certe teste hanno la normale che guarda in giù (era il bordo sotto i vestiti): farebbe una macchia scura
    v = V[c.t]
    faccia = np.cross(v[:, 2] - v[:, 0], v[:, 1] - v[:, 0])
    faccia /= np.maximum(np.linalg.norm(faccia, axis=1), 1e-12)[:, None]
    basso = P.pelle & (v[:, :, 1].min(1) < P.occhio[1] - .12) & (faccia[:, 1] > -.5)
    for j in range(3):
        k = basso & ((m[c.c[:, j]] * faccia).sum(1) < .35)
        m[c.c[k, j]] = faccia[k]
    m = np.round((m * [1, 1, -1]) @ R, 5)
    u, i = np.unique(m, axis=0, return_inverse=True)
    if ln.f("NormalsIndex"):
        ln.f("Normals").prop[0], ln.f("NormalsIndex").prop[0] = ("d", Arr.da("d", u)), ("i", Arr.da("i", i.ravel()))
    else:
        ln.f("Normals").prop[0] = ("d", Arr.da("d", m))
    c.geo.f("Vertices").prop[0] = ("d", Arr.da("d", c.a_riposo(V)))
    crea = c.fbx.f("Creator") if any(r.nome == "Creator" for r in c.fbx.radici) else c.fbx.f("FBXHeaderExtension").f("Creator")
    crea.prop[0] = ("S", crea.prop[0][1] + SEGNO)


def uno(L, nome, cartella, A):
    file = os.path.join(cartella, nome + ".fbx")
    if SEGNO in open(file, "rb").read():
        raise SystemExit(f"{nome}: è già invecchiato; prima va rifatto con genera_folla_rocketbox.py")
    from corporature import donna, togli
    sesso = "female" if donna(nome) else "male"
    P = Persona(file)
    togli(P.c)
    M = Modello(L, sesso)
    d, f = viso(M, P, A.get("viso", 1))
    rughe(M, P, f, L.pelle(f"old_caucasian_{sesso}"), os.path.join(cartella, nome + "_tex"), A.get("rughe", 1))
    if A.get("calvo"):
        pelato(P, os.path.join(cartella, nome + "_tex"), A["calvo"])
    if A.get("corpo", 1):
        P.c.posa()
        d = d + corpo(L, P, nome, A.get("corpo", 1))
    V = P.V + d
    # il petto che viene con la testa resta sotto la giacca, che adesso ha un'altra forma
    solo = P.pelle_sola & (P.V[:, 1] < P.occhio[1] - .16)
    n = normali_di(V, P.c.t)
    V[solo] += (n * (.012 * gradino(np.abs(P.V[:, 0]), .068, .088) * gradino(P.occhio[1] - P.V[:, 1], .16, .18))[:, None])[solo]
    if A.get("gonna"):
        V = gonna(P, V, A["gonna"])
    if A.get("coda"):
        V = coda(P, V, A["coda"])
    if A.get("tacco") is not None:
        V = piedi(P, V, A["tacco"])
    P.c.posa()
    scrivi(P, V)
    P.c.fbx.salva(file)
    return f"[INVECCHIATO] {nome}: spostamento massimo {np.linalg.norm(V - P.V, axis=1).max() * 100:.1f} cm"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--mpfb", required=True)
    a.add_argument("--assets", required=True)
    a.add_argument("--ricetta", default=RICETTA)
    a.add_argument("--cartella", default=PERSONAGGI, help="dove stanno gli FBX (per le prove)")
    a.add_argument("id", nargs="*")
    a = a.parse_args()
    voci = {p["id"]: p["vecchio"] for p in json.load(open(a.ricetta, encoding="utf-8"))["personaggi"] if p.get("vecchio") is not None}
    L = Libreria(a.mpfb, a.assets)
    for n in a.id or voci:
        print(uno(L, n, a.cartella, voci[n]))


if __name__ == "__main__":
    main()
