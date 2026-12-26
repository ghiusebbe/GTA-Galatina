"""Sagome, colori e montaggi già pronti per Tools/insegne_vere.py: con questi un'insegna si scrive in poche righe.

Le sagome sono un anello solo, centrato in zero, misure in metri. `pannello` e `luminosa` le trasformano in un'insegna montata e restituiscono la quota
su cui si scrive. `ritaglio` riprende il disegno di una delle insegne di prima (sorgenti/insegne/sagome.json) e lo rifà con un'altra tecnica.
"""
import json
import math
import os
import random

import bpy
import insegne_officina as O
from insegne_blender import curva, lettere, margine, rett, sposta, striscia, tinta
from insegne_officina import LUCI, QUI, acceso, cornice, dipinto, disegnino, liscio, metallo, neon, retro, sagomato, scatola, scritta, scritta_piatta, strada, tubo, unica, vero

AMATIC, AUDIO, BANGERS, BEBAS, BERK, BLACKOPS = "AmaticSC.ttf", "Audiowide.ttf", "Bangers.ttf", "BebasNeue.ttf", "BerkshireSwash.ttf", "BlackOpsOne.ttf"
BOWLBY, CHANGO, DMSERIF, FASTER, GRAVITAS = "BowlbyOne.ttf", "Chango.ttf", "DMSerifDisplay.ttf", "FasterOne.ttf", "GravitasOne.ttf"
ITALIANA, LIMELIGHT, MARCELLUS, MONOTON, MONT = "Italiana.ttf", "Limelight.ttf", "Marcellus.ttf", "Monoton.ttf", "Montserrat.ttf"
DAFOE, PARISIENNE, POIRET, PIXEL, SANCREEK = "MrDafoe.ttf", "Parisienne.ttf", "PoiretOne.ttf", "PressStart2P.ttf", "Sancreek.ttf"
SHRIK, STAAT, GOTICO, VAST, YESEVA = "Shrikhand.ttf", "Staatliches.ttf", "UnifrakturCook.ttf", "VastShadow.ttf", "YesevaOne.ttf"
KNEWAVE, LECKERLI, MOLLE, INLINE = "Knewave.ttf", "LeckerliOne.ttf", "Molle.ttf", "BungeeInline.ttf"

COLORI = {k: tinta(v, 1.1) for k, v in dict(
    rosso="#b3201c", carminio="#8c1524", bordeaux="#5a1420", mattone="#9c4a30", arancio="#d9691e", ocra="#c98a2b", giallo="#eeb51f", limone="#f0d34a", crema="#f0e4c6", panna="#f7f0dd",
    bianco="#f3f1ea", verde="#1f6b3c", bosco="#173f2b", oliva="#66702f", salvia="#93a68a", menta="#9fd3c0", acqua="#4fb0b5", petrolio="#145560", celeste="#8cc3e0", azzurro="#2f7fc1",
    blu="#1c3f8f", notte="#121f3d", viola="#57307c", lilla="#b9a0d2", rosa="#e79aa6", fucsia="#cf2f72", cipria="#ecc9bd", salmone="#e58a6d", marrone="#5a3521", cacao="#33201a",
    sabbia="#d8c39a", tortora="#a3937d", grigio="#8b8d8c", ardesia="#3b444b", nero="#17171a", oro="#c9973a", terracotta="#bf6a43").items()}
CHIARI = {"bianco", "panna", "crema"}


def col(c):
    return COLORI[c] if isinstance(c, str) else c


def pittura(c, usura=.35, **altro):
    """Vernice su lamiera o su legno (legno=True), per nome."""
    return dipinto(col(c), usura=usura, **{"lucido": .2, "sporco": .3, **altro})


def plastica(c, ruvido=.3, lucido=.35, sporco=.1):
    return liscio(col(c), ruvido, lucido, sporco)


def luce(c, forza=.8, tubi_=0):
    return acceso(col(c), forza, tubi_)


# --- sagome
def ovale(a, b, n=120, esp=1.):
    """Semiassi. esp sotto 1: più squadrato (0,6 fra ovale e rettangolo)."""
    s = lambda v: math.copysign(abs(v) ** esp, v)
    return [(a * s(math.cos(2 * math.pi * k / n)), b * s(math.sin(2 * math.pi * k / n))) for k in range(n)]


def poligono(n, r, giro=0., sx=1.):
    return [(r * sx * math.cos(math.radians(giro + 360 * k / n)), r * math.sin(math.radians(giro + 360 * k / n))) for k in range(n)]


def arcata(w, h, su=.2, n=40):
    """Rettangolo col bordo di sopra ad arco: h è l'altezza ai lati, su quanto sale in mezzo."""
    return [(-w / 2, -h / 2), (w / 2, -h / 2)] + [(w / 2 * math.cos(math.pi * k / n), h / 2 + su * math.sin(math.pi * k / n)) for k in range(n + 1)]


def lunetta(w, h, n=50):
    """Mezzo ovale con la base dritta, centrato in altezza."""
    return [(w / 2 * math.cos(math.pi * k / n), -h / 2 + h * math.sin(math.pi * k / n)) for k in range(n + 1)]


def scavata(w, h, q=.14, n=10):
    """Gli angoli sono morsi tondi, come le etichette del vino."""
    p = []
    for cx, cy, da in ((w / 2, h / 2, 270), (-w / 2, h / 2, 0), (-w / 2, -h / 2, 90), (w / 2, -h / 2, 180)):
        p += [(cx + q * math.cos(math.radians(da - 90 * k / n)), cy + q * math.sin(math.radians(da - 90 * k / n))) for k in range(n + 1)]
    return p


def smussata(w, h, q=.14):
    a, b = w / 2, h / 2
    return [(-a + q, -b), (a - q, -b), (a, -b + q), (a, b - q), (a - q, b), (-a + q, b), (-a, b - q), (-a, -b + q)]


def cartiglio(w, h, n=8):
    """Targa antica: angoli scavati e una punta morbida in mezzo a ogni lato."""
    a, b = w / 2, h / 2
    q = [(a - .16, b), (a - .05, b - .05), (a - .02, b - .16), (a - .06, b * .42), (a, .0)]
    p = [(0, b + .05), (.10, b + .03), (.22, b)] + q
    meta = p + [(x, -y) for x, y in p[-2::-1]]
    return curva(meta + [(-x, y) for x, y in meta[-2:0:-1]], n=n)


def scudo(w, h, n=8):
    a, b = w / 2, h / 2
    return [(-a, b), (0, b + .03), (a, b)][::-1] + curva([(-a, b * .3), (-a * .92, -b * .25), (-a * .55, -b * .72), (0, -b), (a * .55, -b * .72), (a * .92, -b * .25), (a, b * .3)], False, n)


def nastro(w, h, coda=.16, curvo=0., n=40):
    """Nastro coi capi a coda di rondine; curvo: quanto si alza in mezzo."""
    f = lambda x: curvo * (1 - (2 * x / w) ** 2)
    xs = [-w / 2 + w * k / n for k in range(n + 1)]
    return [(x, f(x) - h / 2) for x in xs] + [(w / 2 - coda, f(w / 2 - coda))] + [(x, f(x) + h / 2) for x in xs[::-1]] + [(-w / 2 + coda, f(w / 2 - coda))]


def etichetta(w, h, q=.26):
    """Il cartellino col capo a punta, a sinistra."""
    a, b = w / 2, h / 2
    return [(-a, -b * .55), (-a + q, -b), (a, -b), (a, b), (-a + q, b), (-a, b * .55)]


def freccia(w, h, punta=.5, corpo=.6):
    """Verso destra. corpo: quanto è alto il fusto rispetto alla punta."""
    a, b = w / 2, h / 2
    return [(-a, -b * corpo), (a - punta, -b * corpo), (a - punta, -b), (a, 0), (a - punta, b), (a - punta, b * corpo), (-a, b * corpo)]


def onda(w, h, alta=.04, volte=3, n=90, fase=0.):
    """Rettangolo che sventola: sopra e sotto vanno insieme."""
    f = lambda x: alta * math.sin(2 * math.pi * volte * x / w + fase)
    xs = [-w / 2 + w * k / n for k in range(n + 1)]
    return [(x, -h / 2 + f(x)) for x in xs] + [(x, h / 2 + f(x)) for x in xs[::-1]]


def rotta(w, h, q=.012, passo=.05, seme=1):
    """Bordo irregolare: intonaco, pietra spaccata, carta strappata."""
    r = random.Random(seme)
    a, b, p = w / 2, h / 2, []
    for (x0, y0), (x1, y1) in zip([(-a, -b), (a, -b), (a, b), (-a, b)], [(a, -b), (a, b), (-a, b), (-a, -b)]):
        k = max(2, int(math.dist((x0, y0), (x1, y1)) / passo))
        p += [(x0 + (x1 - x0) * i / k + r.uniform(-q, q), y0 + (y1 - y0) * i / k + r.uniform(-q, q)) for i in range(k)]
    return p


def scoppio(a, b, n=26, q=.14):
    return [((a if k % 2 else a - q) * math.cos(math.pi * k / n), (b if k % 2 else b - q) * math.sin(math.pi * k / n)) for k in range(2 * n)]


def smerlata(w, h, r=.045, tondo=.004):
    """Rettangolo coi bordi a mezze lune, come i biscotti e i francobolli."""
    nx, ny = max(2, round(w / (2 * r))), max(2, round(h / (2 * r)))
    c = [((i - (nx - 1) / 2) * w / nx, s * h / 2) for i in range(nx) for s in (-1, 1)] + [(s * w / 2, (j - (ny - 1) / 2) * h / ny) for j in range(ny) for s in (-1, 1)]
    return max(margine([rett(w, h, .01)] + [sposta([poligono(18, r)], x, y)[0] for x, y in c], 0, tondo, unione=True), key=len)


def fusa(*anelli, allarga=0., tondo=.012):
    """Più sagome insieme, coi punti d'incontro ammorbiditi."""
    return max(margine([list(a) for a in anelli], allarga, tondo, unione=True), key=lambda a: abs(area(a)))


def area(a):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(a, a[1:] + a[:1])) / 2


def spostata(anello, x, y, gradi=0.):
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in anello]


# --- montaggi
def pannello(anello, mat, d=.03, z=.010, orlo=None, largo=.045, alto=.014, filo=None, dentro=.075, spesso=.010, smusso=.004, x=0., y=0., gradi=0.):
    """Una lastra di qualsiasi forma. orlo: materiale di un bordo rialzato; filo: materiale di un filetto dipinto a `dentro` dal bordo. Restituisce la quota della faccia."""
    a = spostata(anello, x, y, gradi)
    sagomato([a], d, mat, z, smusso)
    z += d + .0004
    if orlo:
        sagomato([a, max(margine([a], -largo, .002), key=len)], alto, orlo, z - .002, .004)
    if filo:
        f = dentro + (largo if orlo else 0)
        sagomato([max(margine([a], -f, .002), key=len), max(margine([a], -f - spesso, .002), key=len)], .0008, filo, z, .0001)
    return z + .0004


def luminosa(anello, colore="panna", telaio=None, d=.11, forza=.8, bordo=.026, tubi_=0, x=0., y=0., gradi=0.):
    """Cassonetto acceso tagliato sulla sagoma. Restituisce la quota della faccia."""
    a = spostata(anello, x, y, gradi)
    sagomato([max(margine([a], bordo, .004), key=len)], d, telaio or metallo("alluminio"), .010, .005)
    LUCI.append(sagomato([a], .006, luce(colore, forza, tubi_), .010 + d - .0035, .001))
    return d + .0135


def scritta_neon(t, font, x, y, z, larg, colore, r=.0085, forza=2.6, gradi=0.):
    a = lettere(testo=t, font=font, larg=larg, neon=True)
    neon([spostata(b, x, y, gradi) for b in a], col(colore), z, r, forza=forza)


def viti(w, h, z, mat, r=.011, x=0., y=0.):
    for sx in (-1, 1):
        for sy in (-1, 1):
            O.borchia(x + sx * w / 2, y + sy * h / 2, z, r, mat)


def bandiera_(w, h, **altro):
    """Quelle che sporgono dalla facciata: si vede solo il pannello, senza muro e senza staffa (le mette il gioco)."""
    strada((w, h), px=800, **altro)
    bpy.data.objects.remove(bpy.data.objects["muro"])


# --- i disegni di prima, rifatti con un'altra tecnica
@unica
def _disegni():
    with open(os.path.join(QUI, "sorgenti", "insegne", "sagome.json"), encoding="utf-8") as f:
        return json.load(f)


def contorno(nome, bordo=.02, tondo=.010, senza=(), sotto=.004):
    """Il profilo di fuori di tutto il disegno: uno o più anelli."""
    pezzi = []
    for i, p in enumerate(_disegni()[nome]):
        if i not in senza:
            pezzi += [max(p["r"], key=lambda a: abs(area(a)))] if p["t"] == "f" else [_nastrino(a, p) for a in p["r"] if len(a) > 1]
    pezzi = [a if area(a) > 0 else a[::-1] for a in pezzi if abs(area(a)) > 1e-5]
    fuori = margine(pezzi, bordo, tondo, unione=True)
    return [a for a in fuori if area(a) * area(max(fuori, key=lambda q: abs(area(q)))) > 0 and abs(area(a)) > sotto]


def _nastrino(a, p):
    return striscia(a, 2.2 * p["g"])[0] if len(a) > 2 else striscia([a[0], ((a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2), a[1]], 2.2 * p["g"])[0]


def ritaglio(nome, tecnica="stampa", fondo="panna", bordo=.020, d=.026, usura=.25, tinte=None, senza=(), base=True, x=0., y=0., scala=1., legno=False, forza=.8, telaio=None):
    """Il disegno a colori piatti su una lastra tagliata attorno. tecnica: "stampa" (lamiera o tavola dipinta), "luce" (cassonetto), "intarsio" (legni diversi).
    tinte: i colori da usare, dal più scuro al più chiaro; senza, restano i suoi. Restituisce la quota per scriverci sopra."""
    parti = sorted(enumerate(_disegni()[nome]), key=lambda q: q[1]["z"])
    porta = lambda a: [(x + px * scala, y + py * scala) for px, py in a]
    z = .010
    if base:
        for a in contorno(nome, bordo, senza=senza):
            if tecnica == "luce":
                z_ = luminosa(porta(a), fondo, telaio, forza=forza)
            else:
                z_ = pannello(porta(a), vero("dark_wood", 2.2, luce=.8) if tecnica == "intarsio" else pittura(fondo, usura, legno=legno), d)
        z = z_
    legni = [vero("dark_wood", 1.9, 0, luce=.7), vero("lacquered_cherry_wood", 1.7, 90, luce=.8), vero("wood_table_worn", 1.8, 0), vero("oak_veneer_01", 1.6, 90, luce=1.1), vero("oak_veneer_01", 1.3, 0, tinge=(.86, .74, .52), luce=1.5)] if tecnica == "intarsio" else None

    def mat(c):
        lum = .3 * c[0] + .6 * c[1] + .1 * c[2]
        scala_ = legni or tinte
        if scala_:
            q = scala_[min(len(scala_) - 1, int(min(.999, lum ** .45) * len(scala_)))]
            return q if legni else (luce(q, forza) if tecnica == "luce" else pittura(q, usura, legno=legno))
        return acceso(tuple(c), forza) if tecnica == "luce" else dipinto(tuple(c), usura=usura, legno=legno, lucido=.2, sporco=.25)
    for i, p in parti:
        if i in senza:
            continue
        for r in ([p["r"]] if p["t"] == "f" else [[_nastrino(a, p)] for a in p["r"] if len(a) > 1]):
            o = sagomato([porta(a) for a in r], .0010 if tecnica != "intarsio" else .0030, mat(p["c"]), z, .0001)
            if tecnica == "luce":
                LUCI.append(o)
            z += .0004
    return z + .0012


piatta = scritta_piatta


def figura_(nome, x, y, z, larg, mat, gradi=0., d=.0009, alt=None):
    """Una figura di Tools/sorgenti/insegne a tinta piena, dipinta (d piccolo) o ritagliata (d da un millimetro in su)."""
    a = lettere(figura=nome, larg=larg, alt=alt, tondo=.0008)
    sagomato([spostata(b, x, y, gradi) for b in a], d, mat, z, min(.002, d / 5))


def strisce(w, h, colori, z, x=0., y=0., gradi=0.):
    """Fasce orizzontali dipinte, dall'alto in basso."""
    a = h / len(colori)
    for i, c in enumerate(colori):
        scatola(w, a, .0008, c, x, y + h / 2 - a * (i + .5), z + .0001 * i, 0, gradi)
    return z + .0014


def corona(t, r, k=1.):
    """Per `piega`: il testo segue un cerchio di raggio r (positivo: ad arco verso l'alto; negativo: verso il basso)."""
    def f(x, y):
        a = x / r * k
        return (r + y) * math.sin(a), (r + y) * math.cos(a) - r
    return f
