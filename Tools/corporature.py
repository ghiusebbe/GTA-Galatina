#!/usr/bin/env python3
"""
Le corporature dei passanti: la pancia, il grosso, il magro, il muscoloso. Niente Blender.

    git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/*.fbx"
    python3 Tools/corporature.py --mpfb <mpfb.zip> --assets <makehuman_system_assets_cc0.zip> [id ...]       (senza id: tutti i passanti)

Le persone restano quelle di Microsoft Rocketbox (testa, vestiti, texture): da MakeHuman (CC0, vedi Tools/corpo_makehuman.py per i due zip)
si prende solo la differenza fra un corpo medio e uno di un'altra corporatura, tutti e due messi sulle ossa del personaggio. Quello
spostamento, portato sui vestiti, entra nell'FBX come forma "Corpo_*" accanto alle espressioni del viso, e il gioco la dosa da 0 a 100 persona
per persona (campo "corporature" di personaggi.json, CharacterRandomizer). Rilanciarlo riscrive le forme, non le somma.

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
    "Corpo_Pancia": ((dict(anni=.6, muscoli=.45, peso=.80, altro={"stomach/stomach-pregnant-incr": .30, "torso/measure-waist-circ-incr": .45,
                                                                  "torso/measure-hips-circ-incr": .2}), (1.15, 1.5, 1.4), .5),
                     (dict(anni=.6, muscoli=.45, peso=.80, altro={"stomach/stomach-pregnant-incr": .18, "torso/measure-waist-circ-incr": .45,
                                                                  "torso/measure-hips-circ-incr": .15}), (1.15, 1.5, 1.4), .4)),
    "Corpo_Grosso": ((dict(anni=.55, muscoli=.55, peso=1.0, altro={"stomach/stomach-pregnant-incr": .12, "torso/measure-waist-circ-incr": .8,
                                                                   "torso/measure-hips-circ-incr": .4, "neck/neck-double-incr": 1}), (1.4, 2.6, 2.6), 1.15),
                     (dict(anni=.55, muscoli=.5, peso=1.0, seno=.62, altro={"stomach/stomach-pregnant-incr": .06, "torso/measure-waist-circ-incr": .8,
                                                                            "torso/measure-hips-circ-incr": .2, "buttocks/buttocks-volume-decr": .5,
                                                                            "neck/neck-double-incr": 1}), (1.35, 2.2, 1.8), .75)),
    "Corpo_Magro": ((dict(muscoli=.35, peso=.0), (1.3, 1.3, 1.5), -.6), (dict(muscoli=.35, peso=.0, seno=.4), (1.2, 1.2, 1.4), -.45)),
    "Corpo_Muscoli": ((dict(muscoli=1.0, peso=.62, altro={"torso/torso-vshape-incr": .5}), (1.6, 1.7, 1.5), .2), (dict(muscoli=.9, peso=.52), (1.4, 1.6, 1.5), 0)),
}
GRUPPI = [("spine", "hips", "neck", "head", "shoulder"), ("arm.L", "hand.L"), ("arm.R", "hand.R"), ("thigh.L", "shin.L", "foot.L", "toe.L"),
          ("thigh.R", "shin.R", "foot.R", "toe.R")]
LARGO = .030                                                   # quanto si media lo spostamento attorno a un punto, in metri


def gradino(x, da, a):
    u = np.clip((x - da) / (a - da), 0, 1)
    return u * u * (3 - 2 * u)


def donna(nome):
    return any(k in nome for k in ("donna", "anziana"))


def campo(L, c, nome):
    """Il corpo medio sulle ossa di c: punti, gruppi di ossa e, per ogni forma, lo spostamento di ogni punto (posa a T, spazio Unity)."""
    sesso, i = ("female", 1) if donna(nome) else ("male", 0)
    p, nomi = sulle_ossa(L, c, sesso, MEDIO)[:2]
    g = np.array([p.w[:, [k for k, n in enumerate(nomi) if any(x in OSSA[n] for x in G)]].sum(1) for G in GRUPPI]).T
    return p.v, g, {f: (sulle_ossa(L, c, sesso, v[i][0])[0].v - p.v, *v[i][1:]) for f, v in FORME.items()}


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
    fuori = {f: np.zeros_like(V) for f in D}
    for a in range(0, len(V), 512):
        q = V[a:a + 512]
        d2 = ((q[:, None] - P[None]) ** 2).sum(2)
        vicino = np.sqrt(d2.min(1))[:, None]
        w = np.exp(-(np.sqrt(d2) - vicino) ** 2 / (2 * LARGO ** 2)) * (g[a:a + 512] @ G.T + 1e-4) ** 2
        w /= w.sum(1)[:, None]
        for f in D:
            fuori[f][a:a + 512] = w @ D[f][0]
    for f in fuori:
        busto, br, ga = D[f][1]
        x = fuori[f] * ((busto + (br - busto) * braccia + (ga - busto) * gambe) * (1 - fermo))[:, None] + pieno * D[f][2] * .01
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
