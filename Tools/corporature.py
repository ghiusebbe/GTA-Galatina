#!/usr/bin/env python3
"""
Le corporature dei passanti: la pancia, il grosso, il magro, il muscoloso. Niente Blender.

    git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/*.fbx"
    python3 Tools/corporature.py --mpfb <mpfb.zip> --assets <makehuman_system_assets_cc0.zip> [id ...]       (senza id: tutti i passanti)

Le persone restano quelle di Microsoft Rocketbox (testa, vestiti, texture): da MakeHuman (CC0, vedi Tools/corpo_makehuman.py per i due zip)
si prende solo la differenza fra un corpo medio e uno di un'altra corporatura, tutti e due messi sulle ossa del personaggio. Quello
spostamento, portato sui vestiti, entra nell'FBX come forma "Corpo_*" accanto alle espressioni del viso, e il gioco la dosa da 0 a 100 persona
per persona (campo "corporature" di personaggi.json, CharacterRandomizer). Rilanciarlo riscrive le forme, non le somma.

La pancia e il grosso sono tarati su persone misurate davvero (VERE, qui sotto): da MakeHuman viene il disegno, dalle misure quanto cresce ogni
parte. Prima il grasso stava solo su pancia e fianchi, con spalle, braccia, polpacci e collo da magro.

Fermi: occhi, fronte, capelli, mani e scarpe. Le guance, la mascella e il collo seguono il corpo.
"""
import argparse
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from bagnanti import sulle_ossa                               # noqa: E402
from corpo_makehuman import OSSA, Libreria                    # noqa: E402
from fbx_corpo import PERSONAGGI, SCALARI, Arr, Corpo, Nodo   # noqa: E402

MEDIO = dict(anni=.5, muscoli=.5, peso=.5)
# nome della forma: per uomo e donna, il corpo (vedi Libreria.umano) e quanto calcare la differenza dal corpo medio (busto, braccia, gambe).
# L'ultimo numero sono i centimetri di guancia in più o in meno
FORME = {
    "Corpo_Pancia": ((dict(anni=.6, muscoli=.45, peso=.80, altro={"stomach/stomach-pregnant-incr": .30, "torso/measure-waist-circ-incr": .45}), (1, 1, 1), .5),
                     (dict(anni=.6, muscoli=.45, peso=.80, altro={"stomach/stomach-pregnant-incr": .18, "torso/measure-waist-circ-incr": .45}), (1, 1, 1), .4)),
    "Corpo_Grosso": ((dict(anni=.55, muscoli=.55, peso=1.0, altro={"stomach/stomach-pregnant-incr": .12, "torso/measure-waist-circ-incr": .5,
                                                                   "neck/neck-double-incr": 1}), (1, 1, 1), 1.15),
                     (dict(anni=.55, muscoli=.5, peso=1.0, seno=.62, altro={"stomach/stomach-pregnant-incr": .06, "torso/measure-waist-circ-incr": .5,
                                                                            "neck/neck-double-incr": 1}), (1, 1, 1), 1.0)),
    "Corpo_Magro": ((dict(muscoli=.35, peso=.0), (1.3, 1.3, 1.5), -.6), (dict(muscoli=.35, peso=.0, seno=.4), (1.2, 1.2, 1.4), -.45)),
    "Corpo_Muscoli": ((dict(muscoli=1.0, peso=.62, altro={"torso/torso-vshape-incr": .5}), (1.6, 1.7, 1.5), .2), (dict(muscoli=.9, peso=.52), (1.4, 1.6, 1.5), 0)),
}
# Quanto cresce una persona vera, in centimetri: uomo e donna. Busto: larghezza e profondità; il resto: circonferenza. Dalle 6.068 persone di
# ANSUR II (misure dell'esercito americano, 2012) e, per vita, fianchi e braccia, dalle 6.558 di NHANES 2017-2020, che danno gli stessi numeri.
# Grosso: da un indice di massa corporea di 24 a uno di 36. Pancia: chi ha solo la pancia (indice attorno a 28 e vita molto più profonda di chi pesa uguale).
VERE = {
    "Corpo_Grosso": (dict(petto=(7.5, 6.4), vita=(8.9, 9.1), fianchi=(5.6, 6.8), collo=6.0, spalla=10., braccio=8.0, avambraccio=4.7, polso=1.5,
                          coscia=14.7, coscia_bassa=7.6, polpaccio=6.8, caviglia=2.7),
                     dict(petto=(7.0, 7.4), vita=(8.4, 9.4), fianchi=(6.9, 7.6), collo=4.7, spalla=9.0, braccio=8.7, avambraccio=4.4, polso=1.2,
                          coscia=15.0, coscia_bassa=9.0, polpaccio=6.5, caviglia=1.9)),
    "Corpo_Pancia": (dict(petto=(2.9, 3.1), vita=(5.0, 6.8), fianchi=(1.8, 2.8), collo=2.2, spalla=2.2, braccio=1.5, avambraccio=.8, polso=.3,
                          coscia=4.1, coscia_bassa=2.1, polpaccio=1.4, caviglia=.3),
                     dict(petto=(3.3, 3.2), vita=(5.8, 6.8), fianchi=(2.5, 3.1), collo=1.7, spalla=3.0, braccio=2.7, avambraccio=1.1, polso=.2,
                          coscia=4.8, coscia_bassa=1.5, polpaccio=.6, caviglia=0)),
}
GRUPPI = [("spine", "hips", "neck", "head", "shoulder"), ("arm.L", "hand.L"), ("arm.R", "hand.R"), ("thigh.L", "shin.L", "foot.L", "toe.L"),
          ("thigh.R", "shin.R", "foot.R", "toe.R")]
LARGO = .030                                                   # quanto si media lo spostamento attorno a un punto, in metri


def gradino(x, da, a):
    u = np.clip((x - da) / (a - da), 0, 1)
    return u * u * (3 - 2 * u)


def donna(nome):
    return any(k in nome for k in ("donna", "anziana"))


def fetta(v, t, y):
    """I punti dove il piano orizzontale y taglia i triangoli t."""
    d, r = v[:, 1] - y, []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = d[t[:, a]] * d[t[:, b]] < 0
        i, j = t[k, a], t[k, b]
        r.append(v[i] + (v[j] - v[i]) * (d[i] / (d[i] - d[j]))[:, None])
    return np.concatenate(r)


def misura(v, t, y):
    """Larghezza e profondità del busto all'altezza y."""
    return np.ptp(fetta(v, t, y)[:, [0, 2]], axis=0)


def tara(c, p, g, collo, d, vere):
    """Lo spostamento d del corpo nudo p corretto perché ogni parte cresca quanto in "vere". Il disegno (dove cade la pancia, le pieghe) resta
    quello di MakeHuman; g sono i suoi gruppi di ossa, collo il peso dell'osso del collo."""
    c.posa()
    v, d = p.v, d.copy()
    # passando sui vestiti lo spostamento si media coi punti vicini, e un braccio, che è sottile, ne perde quasi metà: si misura già passato
    K = np.concatenate([w for _, w in medie(v, g, v, g)])
    o = lambda n: np.array(c.osso("DEF-" + n))
    # braccia, gambe e collo: attorno all'osso, tanto raggio in più quanto ne chiede la circonferenza (s: 0 all'attaccatura, 1 al gomito, 2 al polso)
    arti = [(g[:, 1 + k], ("upper_arm" + S, "forearm" + S, "hand" + S), [(0, "spalla"), (.12, "spalla"), (.5, "braccio"), (1.28, "avambraccio"), (1.9, "polso")])
            for k, S in enumerate((".L", ".R"))]
    arti += [(g[:, 3 + k], ("thigh" + S, "shin" + S, "foot" + S), [(0, "coscia"), (.35, "coscia"), (.8, "coscia_bassa"), (1.3, "polpaccio"), (1.9, "caviglia")])
             for k, S in enumerate((".L", ".R"))]
    arti.append((collo, ("neck", "head"), [(0, "collo"), (1, "collo")]))
    anca, ascella = o("thigh.L")[1], o("upper_arm.L")[1] - .10
    alto = gradino(v[:, 1], anca - .17, anca - .05)               # quassù la coscia è già fianco
    for peso, ossa, stazioni in arti:
        nodi = [o(n) for n in ossa]
        s, fuori = np.zeros(len(v)), np.zeros_like(v)
        for k, (a, b) in enumerate(zip(nodi, nodi[1:])):
            asse = (b - a) / np.linalg.norm(b - a)
            u = (v - a) @ asse / np.linalg.norm(b - a)
            qui = (u > 0) | (k == 0)                             # l'ultimo osso che lo contiene
            r = v - a - ((v - a) @ asse)[:, None] * asse
            s[qui], fuori[qui] = (k + np.clip(u, 0, 1))[qui], (r / np.maximum(np.linalg.norm(r, axis=1), 1e-6)[:, None])[qui]
        dove = np.linspace(0, len(nodi) - 1, 7 * (len(nodi) - 1))
        w = np.exp(-(s[None] - dove[:, None]) ** 2 / (2 * .10 ** 2)) * np.where(peso > .6, peso, 0)
        vuole = np.interp(s, [x[0] for x in stazioni], [vere[x[1]] / 200 / np.pi for x in stazioni])
        for _ in range(5):
            media = (w @ ((K @ d) * fuori).sum(1)) / np.maximum(w.sum(1), 1e-6)
            d += fuori * ((vuole - np.interp(s, dove, media)) * peso * ((1 - alto) if ossa[0].startswith("thigh") else 1))[:, None]
    # il busto: larghezza e profondità a tre altezze, e fra l'una e l'altra si passa piano
    y = np.array([anca - .03, anca + .16, ascella - .03])
    t = p.t[((g[:, 1] + g[:, 2]) < .35)[p.t].all(1)]
    prima = np.array([misura(v, t, k) for k in y])
    centro = np.array([np.ptp(fetta(v, t, k)[:, 2]) / 2 + fetta(v, t, k)[:, 2].min() for k in y])
    cerca = np.array([vere[k] for k in ("fianchi", "vita", "petto")]) / 100
    busto = np.clip(g[:, 0] - collo + (g[:, 3] + g[:, 4]) * alto, 0, 1)
    spalle, cima = o("upper_arm.L")[1], o("neck")[1]
    nodi_y = np.r_[y[0] - .16, y, spalle, cima + .02]
    lungo = lambda x: np.stack([liscio(v[:, 1], nodi_y, np.r_[x[0, j], x[:, j], .55 * x[2, j], .15 * x[2, j]]) for j in (0, 1)], 1)
    ora = np.array([misura(v + K @ d, t, k) for k in y]) - prima
    molt = np.clip(cerca / np.maximum(ora, 1e-3), .35, 1.6)
    d0 = d.copy()
    resto = np.zeros((3, 2))
    mezza = np.stack([np.interp(v[:, 1], y, prima[:, j]) / 2 for j in (0, 1)], 1)
    q = np.clip(np.stack([v[:, 0], v[:, 2] - np.interp(v[:, 1], y, centro)], 1) / mezza, -1, 1)
    for _ in range(12):
        x = d0.copy()
        x[:, [0, 2]] = d0[:, [0, 2]] * (1 + (lungo(molt) - 1) * busto[:, None]) + q * lungo(resto) / 2 * busto[:, None]
        resto += (cerca - (np.array([misura(v + K @ x, t, k) for k in y]) - prima)) * .8
    return x


def liscio(x, nodi, valori):
    """Da un valore all'altro senza spigoli."""
    i = np.clip(np.searchsorted(nodi, x) - 1, 0, len(nodi) - 2)
    u = np.clip((x - nodi[i]) / (nodi[i + 1] - nodi[i]), 0, 1)
    u = u * u * (3 - 2 * u)
    return valori[i] * (1 - u) + valori[i + 1] * u


def campo(L, c, nome):
    """Il corpo medio sulle ossa di c: punti, gruppi di ossa e, per ogni forma, lo spostamento di ogni punto (posa a T, spazio Unity)."""
    sesso, i = ("female", 1) if donna(nome) else ("male", 0)
    p, nomi = sulle_ossa(L, c, sesso, MEDIO)[:2]
    g = np.array([p.w[:, [k for k, n in enumerate(nomi) if any(x in OSSA[n] for x in G)]].sum(1) for G in GRUPPI]).T
    D = {f: (sulle_ossa(L, c, sesso, v[i][0])[0].v - p.v, *v[i][1:]) for f, v in FORME.items()}
    collo = p.w[:, nomi.index("neck_01")]
    return p.v, g, {f: (tara(c, p, g, collo, x[0], VERE[f][i]), *x[1:], VERE[f][i]["collo"]) if f in VERE else x for f, x in D.items()}


def medie(V, g, P, G):
    """Quanto conta ogni punto P del corpo nudo per ogni punto V dei vestiti: i vicini, e solo quelli dello stesso arto. A pezzi di 512."""
    for a in range(0, len(V), 512):
        d2 = ((V[a:a + 512, None] - P[None]) ** 2).sum(2)
        vicino = np.sqrt(d2.min(1))[:, None]
        w = np.exp(-(np.sqrt(d2) - vicino) ** 2 / (2 * LARGO ** 2)) * (g[a:a + 512] @ G.T + 1e-4) ** 2
        yield a, w / w.sum(1)[:, None]


def forme(c, P, G, D):
    """Gli spostamenti portati sulla mesh vestita di c. Dipendono solo dal punto e dalle sue ossa: due vertici nello stesso posto, o la camicia
    sotto la giacca, si muovono insieme."""
    c.posa()
    V = c.posa()
    g = np.array([c.pesi(*k) for k in GRUPPI]).T
    testa = c.osso("DEF-head")
    occhi = testa + [0, .075, .085]
    fermo = np.clip(c.pesi("hand", "f_", "thumb") * 1.4, 0, 1)
    fermo = np.maximum(fermo, np.clip(c.pesi("foot", "toe") * 1.6, 0, 1))
    viso = c.pesi("head")
    fermo = np.maximum(fermo, gradino(viso, .15, .7))
    braccia, gambe = np.clip(g[:, 1] + g[:, 2] + .5 * c.pesi("shoulder"), 0, 1), np.clip(g[:, 3] + g[:, 4], 0, 1)
    # il viso non viene da MakeHuman (le teste sono diverse): si gonfiano o si scavano le guance e la mascella, e il sottogola scende. Fermi
    # occhi, naso, bocca e mento, che servono alle espressioni
    alto, avanti = V[:, 1] - occhi[1], V[:, 2] - testa[2]
    gote = gradino(viso, .3, .8) * gradino(alto, -.142, -.070) * (1 - gradino(alto, -.055, -.008)) * gradino(np.abs(V[:, 0]), .020, .046) * gradino(avanti, -.025, .030)
    gola = gradino(viso, .1, .5) * (1 - gradino(alto, -.122, -.104)) * gradino(alto, -.19, -.15) * gradino(avanti, -.01, .04) * (1 - gradino(avanti, .095, .115))
    pieno = np.c_[gote * np.sign(V[:, 0]), -.75 * gola, .25 * gote]
    # il collo sta fra una testa ferma e un busto che cresce: si ingrossa da sé, sotto la mascella, fino alla misura
    nuca = c.osso("DEF-neck")
    asse = (testa - nuca) / np.linalg.norm(testa - nuca)
    raggio = V - nuca - ((V - nuca) @ asse)[:, None] * asse
    raggio /= np.maximum(np.linalg.norm(raggio, axis=1), 1e-6)[:, None]
    collo = gradino(c.pesi("neck", "head"), .25, .75) * (1 - gradino(alto, -.120, -.060)) * (1 - gradino(avanti, .060, .095))
    fuori = {f: np.zeros_like(V) for f in D}
    for a, w in medie(V, g, P, G):
        for f in D:
            fuori[f][a:a + 512] = w @ D[f][0]
    for f in fuori:
        busto, br, ga = D[f][1]
        x = fuori[f] * ((busto + (br - busto) * braccia + (ga - busto) * gambe) * (1 - fermo))[:, None] + pieno * D[f][2] * .01
        if len(D[f]) > 3:
            x += raggio * (collo * np.maximum(D[f][3] / 200 / np.pi - (x * raggio).sum(1), 0))[:, None]
        gamba = np.maximum(g[:, 3], g[:, 4]) > .6              # le cosce non passano dall'altra parte
        lato = np.sign(V[:, 0])
        x[gamba, 0] = np.where((V[gamba, 0] + x[gamba, 0]) * lato[gamba] < np.minimum(np.abs(V[gamba, 0]), .006),
                               lato[gamba] * np.minimum(np.abs(V[gamba, 0]), .006) - V[gamba, 0], x[gamba, 0])
        fuori[f] = x
    return V, fuori


def nuovo_id(c, da=[0]):
    usati = {o.id for o in c.fbx.oggetti if o.prop}
    da[0] = max(da[0], 700000000)
    while da[0] in usati:
        da[0] += 1
    da[0] += 1
    return da[0] - 1


def sc(tipo, x):
    """Una proprietà semplice: i numeri nell'FBX stanno già in byte."""
    return tipo, struct.pack(SCALARI[tipo][0], x)


def nodo(nome, prop=(), figli=()):
    return Nodo(nome, list(prop), list(figli), bool(figli))


def togli(c):
    """Via le forme "Corpo_*" già scritte."""
    F = c.fbx
    via = {o.id for o in F.oggetti if o.prop and o.nome in ("Geometry", "Deformer") and str(o.etichetta).startswith("Corpo_")}
    F.oggetti[:] = [o for o in F.oggetti if not (o.prop and o.id in via)]
    F.legami[:] = [l for l in F.legami if l.p(1) not in via and l.p(2) not in via]
    conta(F)
    return len(via)


def conta(F):
    """I totali in Definitions, solo delle voci che qui cambiano."""
    n = {}
    for o in F.oggetti:
        n[o.nome] = n.get(o.nome, 0) + 1
    d = F.f("Definitions")
    for o in d.figli:
        if o.nome == "ObjectType" and o.p(0) in ("Geometry", "Deformer"):
            o.f("Count").prop[0] = sc("I", n[o.p(0)])
    d.f("Count").prop[0] = sc("I", sum(o.f("Count").p(0) for o in d.figli if o.nome == "ObjectType"))


def scrivi(c, V, F_):
    F = c.fbx
    togli(c)
    canale = next(o for o in F.oggetti if o.nome == "Deformer" and o.p(2) == "BlendShapeChannel")
    padre = next(l.p(2) for l in F.legami if l.p(0) == "OO" and l.p(1) == canale.id)
    R = c.a_riposo(V)
    for f, d in F_.items():
        q = c.a_riposo(V + d) - R
        i = np.where(np.linalg.norm(d, axis=1) > 7e-4)[0]
        a, b = nuovo_id(c), None
        F.oggetti.append(nodo("Geometry", [sc("L", a), ("S", f.encode() + b"\0\1Geometry"), ("S", b"Shape")], [
            nodo("Properties70"), nodo("Version", [sc("I", 100)]), nodo("Indexes", [("i", Arr.da("i", i))]),
            nodo("Vertices", [("d", Arr.da("d", q[i]))]), nodo("Normals", [("d", Arr.da("d", np.zeros_like(q[i])))])]))
        b = nuovo_id(c)
        F.oggetti.append(nodo("Deformer", [sc("L", b), ("S", f.encode() + b"\0\1SubDeformer"), ("S", b"BlendShapeChannel")], [
            nodo("Version", [sc("I", 100)]), nodo("DeformPercent", [sc("D", 0.0)]), nodo("FullWeights", [("d", Arr.da("d", np.full(len(i), 100.)))])]))
        F.legami += [nodo("C", [("S", b"OO"), sc("L", a), sc("L", b)]), nodo("C", [("S", b"OO"), sc("L", b), sc("L", padre)])]
    conta(F)


def uno(dati):
    nome, cartella, P, G, D = dati
    f = os.path.join(cartella, nome + ".fbx")
    c = Corpo(f)
    V, F_ = forme(c, P, G, D)
    scrivi(c, V, F_)
    c.fbx.salva(f)
    m = {k: round(float(np.linalg.norm(d, axis=1).max()) * 100, 1) for k, d in F_.items()}
    return f"{nome}: {len(V)} vertici, {os.path.getsize(f) // 1024} KB, spostamento massimo in cm {m}"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--mpfb", required=True)
    a.add_argument("--assets", required=True)
    a.add_argument("--cartella", default=PERSONAGGI, help="dove stanno gli FBX (per le prove)")
    a.add_argument("id", nargs="*")
    a = a.parse_args()
    ids = a.id or sorted(f[:-4] for f in os.listdir(a.cartella) if f.endswith(".fbx") and f.startswith(("folla_", "pescatore_", "scagnozzo_", "carabiniere_")))
    L, campi, lavori = Libreria(a.mpfb, a.assets), [], []
    for n in ids:
        c = Corpo(os.path.join(a.cartella, n + ".fbx"))
        ossa = np.array([c.osso(o) for o in OSSA.values()])
        # tutti gli uomini hanno lo stesso scheletro, e così le donne: il conto lungo si fa una volta per scheletro
        x = next((x for x in campi if x[0] == donna(n) and np.abs(x[1] - ossa).max() < .002), None)
        if x is None:
            campi.append(x := (donna(n), ossa, campo(L, c, n)))
        lavori.append((n, a.cartella, *x[2]))
    print(len(campi), "scheletri diversi")
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as e:
        for r in e.map(uno, lavori):
            print(r)


if __name__ == "__main__":
    main()
