# -*- coding: utf-8 -*-
"""Attrezzi per fare da zero moto, motorini, biciclette: quello che a kit.py (nato per le auto) mancava.

Una moto non ha una carrozzeria da cui ritagliare: è una somma di pezzi attorno a due ruote. Ogni pezzo si fa con uno di questi:
  piastra / blocco     profilo letto di fianco (y, z) con uno spessore e gli spigoli tondi: carter, forcelle, serbatoi, faro
  sezioni              pezzo che cambia larghezza lungo la strada: telaio stampato
  asta                 barra piatta o scatolata lungo un percorso: montanti, leve, pedivelle, forcelle
  tubo_curvo           manubrio, scarico, cavi, portapacchi
  tornio               mozzi, marmitta, fari tondi, manopole
  parafango            lamiera a U fra il bordo di fuori e quello di dentro letti di fianco
  sella                fette lungo y con mezza larghezza, sopra e sotto
  serbatoio            fette lungo y con sopra, sotto e mezza larghezza, più l'incavo per le ginocchia
Per un motore a vista:
  alette               pacco di dischi sottili: cilindro e testa raffreddati ad aria
  coperchio            contorno di fianco che si gonfia verso il centro: carter della primaria, della distribuzione, del cambio
  vite, dado, bollo    teste tonde, esagonali e fori visti da fuori, con pochi triangoli; `fila` le mette su un elenco di punti
  catena               maglia alta e maglia bassa lungo una linea chiusa o aperta
  molla                elica di filo tondo
  ruota_a_raggi        gomma tonda, cerchio, raggi incrociati e mozzo, coi nomi che il convertitore riconosce

Misure in metri, assi come le altre ricette: muso verso -Y, sinistra +X, terra a z = 0. I materiali hanno già il nome del gioco
(vernice, plastica, cromo, gomma...: gli stessi colori di Modelli/moto.py) e non ci sono texture: con "nostra": true nella voce
"moto" di veicoli_esterni.json il convertitore li tiene come sono. Le ruote si chiamano Wheel_F_... e Wheel_R_...: quello che ha
quel nome gira, il resto sta fermo (piastra del freno e leva NON sono della ruota).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
from moto import COLORI  # noqa: E402


class OfficinaMoto(kit.Officina):
    """Come kit.Officina, ma coi materiali delle moto e un secchio (bmesh) per ogni coppia pezzo-materiale."""
    def __init__(self, nome, colore_prova=(0.05, 0.12, 0.45)):
        self.nome, self.pezzi, self._raccolta, self.secchi = nome, [], [], {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.mat = {}
        for k, c in COLORI.items():
            m = bpy.data.materials.new(k)
            c = colore_prova if k == "vernice" else c              # solo per le immagini di prova: nel gioco la colora il traffico
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*[x ** 2.2 for x in c], 1)
            b.inputs["Roughness"].default_value = 0.3 if k in ("vernice", "cromo", "fanale", "fanale_rosso") else 0.6
            b.inputs["Metallic"].default_value = 0.8 if k in ("cromo", "alluminio", "cerchione") else 0.0
            m.diffuse_color = (*c, 1)
            self.mat[k] = m

    def m(self, chiave):
        return self.mat[chiave]

    def bm(self, pezzo, materiale):
        """Il bmesh dove mettere quel pezzo: stesso nome e materiale = stesso oggetto."""
        return self.secchi.setdefault((pezzo, materiale), bmesh.new())

    def consegna(self, cartella=None, angolo=38):
        for (pezzo, materiale), bm in self.secchi.items():
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            o = self.oggetto(f"{pezzo}_{materiale}", bm, self.mat[materiale])
            kit.liscia(o, angolo)
        self.secchi = {}
        super().consegna(cartella)


# ---------------------------------------------------------------- linee
def curva(punti, passi=5):
    """Linea morbida che passa per i punti (Catmull-Rom), con `passi` tratti fra uno e l'altro."""
    P = [Vector(p) for p in punti]
    if len(P) < 3 or passi < 2:
        return P
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(passi):
            t = i / passi
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def cammina(punti, n):
    """La spezzata ridivisa in n punti a passo uguale."""
    P = [Vector(p) for p in punti]
    s = [0.0]
    for a, b in zip(P, P[1:]):
        s.append(s[-1] + (b - a).length)
    out, k = [], 0
    for i in range(n):
        q = s[-1] * i / (n - 1)
        while k < len(P) - 2 and s[k + 1] < q:
            k += 1
        out.append(P[k].lerp(P[k + 1], (q - s[k]) / max(1e-9, s[k + 1] - s[k])))
    return out


def loft(bm, anelli, tappi=True, chiuso=True):
    """Unisce anelli con lo stesso numero di punti. chiuso=False: strisce aperte (lamiere). tappi="fine": solo il tappo in fondo, per i
    pezzi appoggiati a un altro (viti, dadi, bolli): gli anelli devono girare in senso antiorario visti da lì, come fa `tornio`."""
    vv = [[bm.verts.new(p) for p in a] for a in anelli]
    n = len(vv[0])
    f = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(vv, vv[1:]) for i in range(n if chiuso else n - 1)]
    if tappi == "fine":
        return f + [bm.faces.new(vv[-1])]
    if tappi and chiuso:
        f += [bm.faces.new(list(reversed(vv[0]))), bm.faces.new(vv[-1])]
    if chiuso:
        bmesh.ops.recalc_face_normals(bm, faces=f)
    return f


# ---------------------------------------------------------------- pezzi
def tubo_curvo(bm, punti, r, seg=8, passi=5):
    """Tubo lungo una linea morbida. `r`: un raggio, o uno per punto."""
    P = curva(punti, passi)
    raggi = [r] * len(P) if not isinstance(r, (list, tuple)) else [r[min(len(r) - 1, int(i / passi))] + (r[min(len(r) - 1, int(i / passi) + 1)] - r[min(len(r) - 1, int(i / passi))]) * (i / passi % 1) for i in range(len(P))]
    T = [((P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])).normalized() for i in range(len(P))]
    u = T[0].orthogonal().normalized()
    anelli = []
    for p, t, ra in zip(P, T, raggi):
        u = (u - t * u.dot(t)).normalized()                        # la sezione non si torce lungo la curva
        w = t.cross(u)
        anelli.append([p + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * ra for i in range(seg)])
    return loft(bm, anelli)


def tornio(bm, profilo, centro, asse=(1, 0, 0), lati=20, tappi=True):
    """Solido di rotazione: profilo [(lungo l'asse, raggio), ...] attorno all'asse che passa per `centro`."""
    a, c = Vector(asse).normalized(), Vector(centro)
    u = a.orthogonal().normalized()
    w = a.cross(u)
    anelli = [[c + a * s + (u * math.cos(2 * math.pi * i / lati) + w * math.sin(2 * math.pi * i / lati)) * r for i in range(lati)] for s, r in profilo]
    return loft(bm, anelli, tappi)


def piastra(bm, poli, x0, x1, smusso=0.008, passi=2):
    """Profilo di fianco [(y, z), ...] tirato da x0 a x1, con lo spigolo dal lato di x1 arrotondato."""
    v = 1 if x1 > x0 else -1
    anelli = [[(x0, y, z) for y, z in poli]]
    for i in range(passi + 1):
        a = math.pi / 2 * i / passi
        d = smusso * (1 - math.cos(a))
        q = kit.allarga(poli, -d) if d > 1e-6 else poli
        anelli.append([(x1 - v * smusso * (1 - math.sin(a)), y, z) for y, z in q])
    if len({len(a) for a in anelli}) > 1:
        raise RuntimeError("piastra: punti doppi nel profilo")
    return loft(bm, anelli)


def blocco(bm, poli, mezza, smusso=0.008, passi=2, x=0.0):
    """Come `piastra`, ma dalle due parti della mezzeria."""
    anelli = []
    for v in (-1, 1):
        giro = []
        for i in range(passi + 1):
            a = math.pi / 2 * i / passi
            d = smusso * (1 - math.cos(a))
            q = kit.allarga(poli, -d) if d > 1e-6 else poli
            giro.append([(x + v * (mezza - smusso * (1 - math.sin(a))), y, z) for y, z in q])
        anelli += giro[::-1] if v < 0 else giro
    return loft(bm, anelli)


def sezioni(bm, stazioni):
    """Pezzo stampato: stazioni [(punto dietro (y, z), punto davanti (y, z), mezza dietro, mezza davanti, tondo), ...]."""
    anelli = []
    for (y0, z0), (y1, z1), w0, w1, r in stazioni:
        a, b = Vector((0, y0, z0)), Vector((0, y1, z1))
        d = (b - a).normalized()
        L = (b - a).length
        lato = [(w0 - r, 0), (w0 - r * 0.3, r * 0.3), (w0, r), (w0 + (w1 - w0) * 0.5, L / 2), (w1, L - r), (w1 - r * 0.3, L - r * 0.3), (w1 - r, L)]
        anelli.append([a + d * s + Vector((x, 0, 0)) for x, s in lato] + [a + d * s - Vector((x, 0, 0)) for x, s in reversed(lato)])
    return loft(bm, anelli)


def asta(bm, stazioni, tondo=0.35):
    """Barra lungo un percorso: stazioni [((x, y, z), mezza lungo x, mezza di traverso nel fianco), ...], angoli smussati."""
    P = [Vector(s[0]) for s in stazioni]
    anelli = []
    for i, (p, a, b) in enumerate(stazioni):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = t.cross(Vector((1, 0, 0))).normalized()                # di traverso, dentro il piano del fianco
        u = n.cross(t).normalized()
        k = min(a, b) * tondo
        anelli.append([P[i] + u * x + n * y for x, y in ((a, b - k), (a - k, b), (k - a, b), (-a, b - k), (-a, k - b), (k - a, -b), (a - k, -b), (a, k - b))])
    return loft(bm, anelli)


def parafango(bm, fuori, dentro, mezza, n=20, sezione=None):
    """Lamiera a U: `fuori` = linea di mezzo (la cresta), `dentro` = bordo basso dei fianchi, lette di fianco dalla stessa parte.
    `mezza`: un numero, o uno per punto di `fuori`. `sezione` = [(quota della mezza larghezza, quota dal bordo basso alla cresta), ...]
    dal bordo alla cresta, per una lamiera col gradino. Una faccia sola: il dietro lo aggiunge il convertitore, nero."""
    A, B = cammina([(0, *p) for p in fuori], n), cammina([(0, *p) for p in dentro], n)
    sez = list(sezione or [(1, 0), (1, 0.45), (0.93, 0.74), (0.70, 0.92), (0.36, 0.985), (0, 1)])
    W = [mezza] * n
    if isinstance(mezza, (list, tuple)):
        W = [p.x for p in cammina([(m, *p) for m, p in zip(mezza, fuori, strict=True)], n)]
    sez += [(-x, h) for x, h in reversed(sez[:-1])]
    prima = len(bm.faces)
    f = loft(bm, [[b.lerp(a, h) + Vector((x * w, 0, 0)) for x, h in sez] for a, b, w in zip(A, B, W)], tappi=False, chiuso=False)
    centro = sum((b for b in B), Vector()) / n
    bm.normal_update()
    if sum((g.calc_center_median() - centro).dot(g.normal) for g in f) < 0:
        bmesh.ops.reverse_faces(bm, faces=f)
    return f if len(bm.faces) > prima else []


def sella(bm, fette):
    """Fette [(y, sopra, sotto, mezza larghezza), ...]: sopra bombato, fianchi tondi, sotto piatto."""
    anelli = []
    for y, su, giu, w in fette:
        h = su - giu
        m = [(0.86, 0), (0.97, 0.12), (1.0, 0.42), (0.95, 0.72), (0.78, 0.92), (0.42, 0.99), (0, 1)]
        anelli.append([(w * a, y, giu + h * b) for a, b in m] + [(-w * a, y, giu + h * b) for a, b in reversed(m[:-1])])
    return loft(bm, anelli)


def serbatoio(bm, fette, lati=28, sotto=0.62, incavo=None):
    """Serbatoio: fette [(y, sopra, sotto, mezza larghezza), ...] dal dietro al davanti. La sezione è una goccia: tonda in alto, larga a
    `sotto` dell'altezza (0 = in cima, 1 = in fondo), più piena in basso. `incavo`: (y, z, mezzo lungo, mezzo alto, profondo), le ginocchia."""
    anelli = []
    for y, su, giu, w in fette:
        largo = su - (su - giu) * sotto
        a = []
        for i in range(lati):
            t = 2 * math.pi * i / lati
            c, s = math.cos(t), math.sin(t)
            e = 2 / 2.2 if s > 0 else 2 / 3.6                       # sopra quasi un'ellisse, sotto quasi una cassa
            x = w * math.copysign(abs(c) ** e, c)
            z = largo + (su - largo if s > 0 else largo - giu) * math.copysign(abs(s) ** e, s)
            if incavo:
                y0, z0, ly, lz, fondo = incavo
                d = math.sqrt(((y - y0) / ly) ** 2 + ((z - z0) / lz) ** 2)
                if d < 1:
                    x -= math.copysign(fondo * min(1.0, (1 - d) * 2.2), x)   # bordo netto e fondo piano, come la lamiera battuta
            a.append((x, y, z))
        anelli.append(a)
    return loft(bm, anelli)


# ---------------------------------------------------------------- motore a vista
def alette(bm, centro, quote, spesso=0.0022, lati=28, dentro=0.05, asse=(0, 0, 1)):
    """Dischi sottili uno sopra l'altro. `quote`: [(quota lungo l'asse, raggio), ...]; il raggio può essere (mezza x, mezza y) se
    l'aletta è ovale. Il fusto in mezzo si fa a parte, con `tornio`."""
    c, a = Vector(centro), Vector(asse).normalized()
    ux, uy = (Vector((1, 0, 0)), Vector((0, 1, 0))) if abs(a.z) > 0.7 else (a.orthogonal().normalized(), a.cross(a.orthogonal().normalized()))
    for q, r in quote:
        rx, ry = r if isinstance(r, (tuple, list)) else (r, r)
        giri = []
        for s, k in ((-spesso / 2, 0.0), (-spesso / 5, 1.0), (spesso / 5, 1.0), (spesso / 2, 0.0)):
            giri.append([c + a * (q + s) + ux * (dentro + (rx - dentro) * k) * math.cos(2 * math.pi * i / lati) + uy * (dentro + (ry - dentro) * k) * math.sin(2 * math.pi * i / lati)
                         for i in range(lati)])
        loft(bm, giri, tappi=False)


def coperchio(bm, poli, stazioni, centro=None):
    """Contorno di fianco [(y, z), ...] che si gonfia: stazioni [(x, scala verso il centro), ...]. Con scala 1 è la flangia, poi si stringe
    e si alza. Regge anche contorni a goccia dove rientrare di una misura fissa farebbe incrociare i lati."""
    P = [Vector((0, y, z)) for y, z in poli]
    c = Vector((0, *centro)) if centro else sum(P, Vector()) / len(P)
    return loft(bm, [[c + (p - c) * k + Vector((x, 0, 0)) for p in P] for x, k in stazioni])


def vite(bm, punto, verso=(1, 0, 0), r=0.0045, alta=0.003, lati=7):
    """Testa di vite tonda (19 triangoli: su un motore ce ne sono decine). Con lati=6 è un dado."""
    return tornio(bm, [(0, r), (alta, r * 0.86)], punto, verso, lati, "fine")


def bollo(bm, punto, verso=(1, 0, 0), r=0.004, lati=6, alto=0.0006):
    """Tondo piatto appoggiato alla superficie: un foro visto da fuori, col materiale "interni"."""
    return tornio(bm, [(alto, r)], punto, verso, lati, "fine")


def dado(bm, punto, verso=(1, 0, 0), r=0.009, alto=0.007, rondella=1.35):
    """Dado esagonale con la rondella sotto e la punta del perno."""
    if rondella:
        tornio(bm, [(0, r * rondella), (alto * 0.2, r * rondella)], punto, verso, 9, "fine")
    tornio(bm, [(alto * 0.2, r), (alto, r * 0.96)], punto, verso, 6, "fine")
    tornio(bm, [(alto, r * 0.5), (alto * 1.35, r * 0.45)], punto, verso, 5, "fine")


def fila(fai, bm, punti, *a, **k):
    """La stessa vite (o dado) su tutti i punti."""
    for p in punti:
        fai(bm, p, *a, **k)


def catena(bm, punti, passo=0.0125, mezza=0.005, alta=0.0058, chiusa=True):
    """Catena lungo la linea `punti` (x, y, z): una maglia alta e una bassa, così il bordo è seghettato come quello vero."""
    P = [Vector(p) for p in punti]
    if chiusa:
        P.append(P[0])
    lunga = sum((b - a).length for a, b in zip(P, P[1:]))
    n = max(4, int(round(lunga / passo)))
    n += n % 2
    Q = cammina(P, n + 1)
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        t = (b - a).normalized()
        u = t.cross(Vector((1, 0, 0))).normalized() * (alta if i % 2 else alta * 0.68)
        w = Vector((mezza if i % 2 else mezza * 0.7, 0, 0))
        loft(bm, [[p + u + w, p - u + w, p - u - w, p + u - w] for p in (a, b)], tappi=bool(i % 2))


def molla(bm, a, b, r=0.02, filo=0.0035, giri=10, passi=9, seg=5):
    """Molla a vista da a a b."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    u = t.orthogonal().normalized()
    w = t.cross(u)
    n = int(giri * passi)
    P = [a.lerp(b, i / n) + (u * math.cos(2 * math.pi * i / passi) + w * math.sin(2 * math.pi * i / passi)) * r for i in range(n + 1)]
    return tubo_curvo(bm, P, filo, seg, 1)


def ruota_a_raggi(off, nome, centro, r, mezza, bordo, mezzo_cerchio, mozzo, mezzo_mozzo, raggi=36, lati=36, spesso=0.0014,
                  incrocio=3, m_cerchio="cromo", m_mozzo="alluminio", gola=0.019, profilo_mozzo=None):
    """Ruota di ciclomotore o moto classica. `r` gomma, `mezza` gomma, `bordo` = dove finisce la gomma e comincia il cerchio,
    il cerchio parte dallo stesso bordo, senza sovrapporsi; `mozzo` = raggio della flangia coi raggi. `nome`: Wheel_F o Wheel_R.
    `gola` = quanto è alto il cerchio; `profilo_mozzo` = [(lungo x, raggio), ...] per un tamburo fatto a modo suo."""
    c = Vector(centro)
    k, h = mezzo_cerchio, r - bordo
    tornio(off.bm(nome, "gomma"), [(-k, bordo), (-k * 1.02, bordo + h * 0.12), (-mezza * 0.96, bordo + h * 0.38), (-mezza, bordo + h * 0.58), (-mezza * 0.84, bordo + h * 0.84),
                                   (-mezza * 0.45, bordo + h * 0.97), (0, r), (mezza * 0.45, bordo + h * 0.97), (mezza * 0.84, bordo + h * 0.84), (mezza, bordo + h * 0.58),
                                   (mezza * 0.96, bordo + h * 0.38), (k * 1.02, bordo + h * 0.12), (k, bordo)], c, lati=lati, tappi=False)
    dentro = bordo - gola
    tornio(off.bm(nome, m_cerchio), [(-k, bordo), (-k, bordo - gola * 0.42), (-k * 0.62, bordo - gola * 0.68), (-k * 0.35, dentro), (k * 0.35, dentro), (k * 0.62, bordo - gola * 0.68),
                                     (k, bordo - gola * 0.42), (k, bordo)], c, lati=lati, tappi=False)
    q = mezzo_mozzo
    tornio(off.bm(nome, m_mozzo), profilo_mozzo or [(-q, mozzo * 0.45), (-q, mozzo * 0.93), (-q * 0.94, mozzo), (-q * 0.72, mozzo), (-q * 0.68, mozzo * 0.9), (q * 0.68, mozzo * 0.9), (q * 0.72, mozzo), (q * 0.94, mozzo),
                                   (q, mozzo * 0.93), (q, mozzo * 0.45)], c, lati=28 if profilo_mozzo else 20)
    b = off.bm(nome, "ferro")
    passo = 2 * math.pi / raggi
    for i in range(raggi):                                         # metà per flangia; in ogni flangia uno avanti e uno indietro
        lato = 1 if i % 2 else -1
        verso = 1 if (i // 2) % 2 else -1
        a1 = i * passo
        a0 = a1 + verso * passo * incrocio * 2
        A = c + Vector((lato * q * 0.83, math.cos(a0) * mozzo * 0.95, math.sin(a0) * mozzo * 0.95))
        B = c + Vector((lato * k * 0.18, math.cos(a1) * (dentro + 0.002), math.sin(a1) * (dentro + 0.002)))
        t = (B - A).normalized()
        u = t.orthogonal().normalized()
        w = t.cross(u)
        loft(b, [[p + (u * math.cos(2 * math.pi * j / 3) + w * math.sin(2 * math.pi * j / 3)) * spesso for j in range(3)] for p in (A, B)], tappi=False)


def profili(nome):
    """I profili letti sulle foto (Tools/foto_veicolo.py profili): Modelli/officina/<nome>_profili.json."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), nome + "_profili.json"), encoding="utf-8") as f:
        return {k: [tuple(p) for p in v] for k, v in json.load(f).items()}


def specchia(punti):
    """Gli stessi punti (x, y, z) dall'altra parte."""
    return [(-x, y, z) for x, y, z in punti]
