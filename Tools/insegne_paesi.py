"""Le insegne dei locali più in vista negli altri paesi (quelli vicini ai punti delle missioni), una funzione per insegna.
Quali sono fatte e quali conviene fare dopo: python3 Tools/insegne_elenco.py (Docs/Salento/INSEGNE.md).
Le altre 2.500 le compone il gioco da sole: pannello colorato, nome e icona. Se qui c'è un'immagine, vince lei.

Uso:  blender -b -t 1 --python Tools/insegne_paesi.py -- <cartella> [--prova] [id...]
      python3 Tools/insegne_installa.py <cartella>
Come si fa: skill salento-grafiche. Nomi e motti sono quelli di Tools/negozi_<paese>.json: niente loghi veri.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_blender import *  # noqa: E402,F403


def pesciolino(x, y, lungo, gradi, mat, z, pancia_=None, specchio=False):
    """Un pesce di fianco, il muso a destra: corpo, coda, occhio, branchia."""
    u = lungo
    corpo = curva([(.50 * u, .0), (.34 * u, .100 * u), (.06 * u, .135 * u), (-.24 * u, .070 * u), (-.40 * u, .022 * u), (-.40 * u, -.022 * u), (-.24 * u, -.070 * u), (.06 * u, -.125 * u), (.34 * u, -.085 * u)])
    coda = [(-.36 * u, .018 * u), (-.52 * u, .125 * u), (-.47 * u, 0), (-.52 * u, -.125 * u), (-.36 * u, -.018 * u)]
    messo = lambda a: sposta(gira(a, gradi, specchio), x, y)
    forma(margine(messo([coda]), 0, .004), mat, z, .006, .004)
    forma(margine(messo([corpo]), 0, .004), mat, z + .003, .012, .012)
    if pancia_:
        pezzo(margine(messo([curva([(.36 * u, -.045 * u), (.06 * u, -.090 * u), (-.24 * u, -.045 * u), (.06 * u, -.035 * u)])]), 0, .002), pancia_, z + .0395)
    pezzo(messo(disco(.355 * u, .030 * u, .026 * u)), vernice((.95, .95, .92), 0), z + .0395)
    pezzo(messo(disco(.360 * u, .030 * u, .013 * u)), vernice(NERO, 0), z + .0412)
    pezzo(messo(striscia([(.24 * u + .035 * u * math.sin(math.radians(a)) * -1, .075 * u * math.cos(math.radians(a))) for a in range(20, 161, 20)], .010 * u)), vernice(tinta("#3a4a54"), 0), z + .0395)


def da_a(anello, x):
    """Dove comincia e dove finisce una sagoma sulla verticale x: (sotto, sopra). Per strisce, macchie e scaglie che seguono il corpo."""
    y = [y1 + (y2 - y1) * (x - x1) / (x2 - x1) for (x1, y1), (x2, y2) in zip(anello, list(anello[1:]) + [anello[0]]) if x1 != x2 and min(x1, x2) <= x <= max(x1, x2)]
    return (min(y), max(y)) if y else (0., 0.)


def fiamma(punte, base, largo=.20):
    """Un muro di fuoco: punte = [(x, altezza)]. Ogni lingua è larga alla base e pende un poco, e tutte insieme fanno un pezzo solo."""
    lingue = []
    for k, (x, y) in enumerate(punte):
        h, s = y - base, 1 if k % 2 else -1
        lingue.append(curva([(x - largo, base), (x - largo * 1.02, base + h * .22), (x - largo * .62 - s * .010, base + h * .50), (x - s * largo * .10, base + h * .74), (x + s * largo * .45, base + h),
                             (x + largo * .42 + s * .015, base + h * .66), (x + largo * .72, base + h * .46), (x + largo * 1.02, base + h * .20), (x + largo, base)]))
    return margine(lingue, 0, .006, unione=True)


def formica(x, y, q, nero, z, passo=0.):
    """Una formica vista di fianco che cammina verso destra; q è la sua lunghezza."""
    forma(disco(x - .30 * q, y + .02 * q, .21 * q, .15 * q), nero, z, .010, .018)
    forma(disco(x, y, .115 * q, .085 * q), nero, z + .003, .010, .014)
    forma(disco(x + .235 * q, y + .055 * q, .125 * q, .110 * q), nero, z + .006, .010, .016)
    gambe = [[(x + d * q, y - .04 * q), (x + (d + s) * q, y + .02 * q), (x + (d + s * 1.7) * q, y - .33 * q)] for d, s in ((-.07, -.13 - passo), (0, .03 + passo), (.07, .14 - passo))]
    tubi(gambe, nero, z + .024, .016 * q + .003)
    tubi([curva([(x + .28 * q, y + .13 * q), (x + .34 * q, y + .24 * q), (x + .43 * q, y + .24 * q)], False)], nero, z + .024, .012 * q + .002)
    lampadine([(x + .275 * q, y + .075 * q)], vernice((1, 1, 1), 0), z + .050, .022 * q)


def chicco(x, y, q, g, mat, buio, z):
    """Un chicco di caffè."""
    forma(sposta(gira(disco(0, 0, q, q * .68), g), x, y), mat, z, .008, .014)
    pezzo(sposta(gira(striscia([(-q * .92 + q * 1.84 * t / 8, q * .12 * math.sin(2 * math.pi * t / 8)) for t in range(9)], q * .16), g), x, y), buio, z + .0365)


def finestre(x, y, nx, ny, px, py, mat, z, w=.040, h=.052):
    """File di finestrelle: x, y il centro, px e py i passi."""
    pezzo([a for i in range(nx) for j in range(ny) for a in sposta([rett(w, h, .003)], x + (i - (nx - 1) / 2) * px, y + (j - (ny - 1) / 2) * py)], mat, z)


# ---------------------------------------------------------------- Lecce
@insegna("lecce_vecchia_edicola_cremonesini")
def f():
    """La prima pagina di un giornale."""
    scena(tela=(3.2, 1.46))
    carta, nero = materiale(tinta("#efe6cf"), 0, .8, tinta("#dccfae"), (2.4, 2.4, 2.4), .24, .15), vernice(tinta("#1d1a18"), .10)
    for k, g in enumerate((-1.6, .9)):                                                # le copie sotto, un po' storte
        forma(gira([[(x, y + .08) for x, y in rett(2.98, 1.24, .008)]], g), carta, .012 * k, .006, .002)
    forma([[(x, y + .08) for x, y in rett(2.98, 1.24, .008)]], carta, .026, .008, .003)
    z = .0405
    testo("Vecchia Edicola", META, 0, .600, z, 1.45, nero, alt=.115, grasso=.002)
    testo("CREMONESINI", ABRIL, 0, .345, z, 2.76, nero, "rilievo", .33)
    for y, h in ((.500, .006), (.140, .012), (.118, .004), (-.012, .004)):
        pezzo([rett(2.80, h, .001)], nero, z, y=y)
    testo("GIORNALI · RIVISTE", OSWALD, 0, .054, z, 1.75, vernice(tinta("#a3201a"), .06), alt=.098, spazio=.10, peso=600)
    r, grigio = random.Random(5), vernice(tinta("#6d675c"), .05)
    pezzo([rett(.80, .43, .003)], grigio, z, y=-.255)                                  # la fotografia: il mare e il sole
    pezzo([rett(.78, .20, .002)], vernice(tinta("#b9b3a4"), .05), z + .0018, y=-.150)
    pezzo(disco(.18, -.17, .060), carta, z + .0036)
    fig("sailboat", -.12, -.235, z + .0036, .20, nero, alt=.22)
    for x0 in (-1.40, -.90, .45, .95):
        pezzo([rett(.42, .040, .001)], nero, z, x=x0 + .225, y=-.060)
        for k in range(11):
            w = .45 if k % 5 != 4 else r.uniform(.15, .35)
            pezzo([rett(w, .013, .001)], grigio, z, x=x0 + w / 2, y=-.115 - .034 * k)


@insegna("lecce_arvino")
def f():
    """La botte, coricata."""
    scena(tela=(3.2, 1.1))
    r = lambda x: .335 + .165 * (1 - (x / 1.5)**2)
    n, ferro_ = 7, materiale((.10, .10, .11), .9, .45, (.22, .12, .07), (5, 5, 5), .30)
    xs = [-1.5 + 3.0 * k / 30 for k in range(31)]
    for i in range(n):                                                                 # le doghe
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        fa, fb = math.sin(a * math.pi / 2 * .92) / math.sin(math.pi / 2 * .92), math.sin(b * math.pi / 2 * .92) / math.sin(math.pi / 2 * .92)
        doga = [(x, r(x) * fa + .002) for x in xs] + [(x, r(x) * fb - .002) for x in xs[::-1]]
        forma([doga], legno(tinta(("#8a5230", "#7c4726", "#91592f")[i % 3]), tinta("#4f2a12"), .24), -.03 + .06 * math.cos((a + b) / 2 * 1.3), .03, .005)
    for x, w in ((-1.42, .10), (-1.02, .08), (1.02, .08), (1.42, .10)):                 # i cerchi
        h = r(x) + .012
        forma([[(x - w / 2, -r(x - w / 2) - .012), (x + w / 2, -r(x + w / 2) - .012), (x + w / 2, r(x + w / 2) + .012), (x - w / 2, r(x - w / 2) + .012)]], ferro_, .062, .008, .003)
        lampadine([(x, h * q) for q in (-.55, .55)], ferro_, .078, .014)
    z, crema = .0745, vernice(CREMA, .06)
    testo("Arvino", LOBSTER, 0, .045, z, 1.66, crema, "rilievo", .50)
    sotto("caffè · aperitivi", 0, -.315, z, 1.10, vernice(tinta("#f0c766"), .05), alt=.105)


@insegna("lecce_madis")
def f():
    """Una gruccia, col nome appeso."""
    scena(tela=(3.2, 1.5))
    acciaio, nero = materiale((.62, .63, .66), 1, .22, sporco=.12), materiale((.020, .020, .024), 0, .28, sporco=.10, lucido=.4)
    gancio = [(.0, .30), (.0, .41)] + [(.095 - .095 * math.cos(math.radians(a)) - .0, .47 + .115 * math.sin(math.radians(a))) for a in range(-20, 216, 12)]
    tubi([gancio], acciaio, .045, .019)
    spalla = curva([(0, .345), (.30, .285), (.95, .115), (1.45, .015), (1.55, -.050), (1.50, -.115), (1.38, -.085), (.92, .030), (.28, .190), (0, .225), (-.28, .190), (-.92, .030), (-1.38, -.085), (-1.50, -.115), (-1.55, -.050), (-1.45, .015), (-.95, .115), (-.30, .285)])
    forma([spalla], legno(tinta("#c99a62"), tinta("#9c6c38"), .14, lucido=.4), 0, .05, .018)
    testo("MADIS", JOSEFINO, 0, -.205, .0, 1.95, nero, "scatola", .34, .26)
    for x in (-.86, .86):                                                               # i fili che tengono le lettere
        tubi([[(x, .07), (x, -.06)]], acciaio, .03, .006)
    forma([[(p, q - .485) for p, q in rett(1.62, .135, .067)]], nero, 0, .014, .004)
    sotto("moda donna · uomo", 0, -.487, .0225, 1.36, vernice(BIANCO, .05), JOSEFINO, .080, .14)


@insegna("lecce_loiagono")
def f():
    scena()
    z, m = lastra((.018, .021, .028), (.115, .095, .06), 2.95), ottone()
    fig("diamond-ring", -1.08, .01, z, .38, m, stile="rilievo", grasso=.003)
    testo("LOIAGONO", CINZEL, .26, .06, z, 1.95, m, "rilievo", .28, .08, 800)
    testo("ORO · ARGENTO", CINZEL, .26, -.24, z, .95, vernice(tinta("#d9b36a")), spazio=.12, peso=700, grasso=.0024)


@insegna("lecce_tobacco_bottega")
def f():
    """Un sigaro di tre metri, con la fascetta."""
    scena(tela=(3.2, 1.0))
    foglia = materiale(tinta("#6b3f20"), 0, .7, tinta("#48270f"), (3, 9, 4), .22, .5)
    corpo = curva([(-1.32, .235), (-.6, .27), (.4, .27), (1.05, .235), (1.38, .150), (1.54, .040), (1.54, -.040), (1.38, -.150), (1.05, -.235), (.4, -.27), (-.6, -.27), (-1.32, -.235)])
    forma([corpo], foglia, 0, .07, .035)
    for x in (-1.12, -.92, .98, 1.18, 1.34):                                             # la foglia arrotolata
        h = .25 if abs(x) < 1.2 else .16
        tubi([[(x - .07, -h), (x + .02, -.0), (x + .07, h)]], vernice(tinta("#3f220d"), .1), .137, .0035)
    r = random.Random(3)
    cenere = [(-1.30, .225), (-1.44 + r.uniform(-.02, .02), .205), (-1.52, .12), (-1.50, .03), (-1.54, -.06), (-1.49, -.15), (-1.42, -.21), (-1.30, -.225)]
    forma([curva(cenere)], materiale(tinta("#9a958c"), 0, .95, tinta("#5c5852"), (14, 14, 14), .3, .8), .01, .06, .030)
    lampadine([(-1.30, y) for y in (-.19, -.13, -.06, .01, .08, .14, .19)], materiale((1, .18, .02), 0, .4, sporco=0, acceso=1.4), .085, .030)
    rosso, oro = materiale(tinta("#8c1a1c"), 0, .35, tinta("#6f1114"), (2, 2, 2), .16, lucido=.5), oro_dipinto()
    fascetta = margine([rett(1.70, .60, .02), cerchio(0, 0, .62, .42, 60)[:-1]], 0, .02, True)
    z = sagoma(fascetta, rosso, oro, largo=.026, alto=.130)
    crema = vernice(CREMA, .04)
    testo("Tobacco", RYE, 0, .125, z, 1.30, crema, "rilievo", .22)
    testo("Bottega", RYE, 0, -.095, z, 1.02, vernice(tinta("#f0c766"), .04), "rilievo", .17)
    sotto("sali e tabacchi", 0, -.262, z, .72, crema, alt=.066)


@insegna("lecce_giuli_ss")
def f():
    """Un pasticciotto gigante, appena sfornato."""
    scena(tela=(3.2, 1.2))
    crosta = materiale(tinta("#e8a548"), 0, .34, tinta("#a85a18"), (2.2, 2.2, 2.2), .46, .22, lucido=.7)
    base = [((1.50 + .022 * math.cos(math.radians(a * 26)) * .6) * math.copysign(abs(math.cos(math.radians(a)))**.82, math.cos(math.radians(a))), (.535 + .012 * math.cos(math.radians(a * 26))) * math.copysign(abs(math.sin(math.radians(a)))**.82, math.sin(math.radians(a)))) for a in range(0, 360, 2)]
    forma([base], materiale(tinta("#d08a34"), 0, .45, tinta("#8f4a14"), (3, 3, 3), .4, .3), 0, .04, .014)
    liscio = [(1.50 * math.copysign(abs(math.cos(t))**.82, math.cos(t)), .53 * math.copysign(abs(math.sin(t))**.82, math.sin(t))) for t in (math.radians(2 * a) for a in range(180))]
    for q, h, zz in ((.950, .890, .045), (.915, .800, .070), (.870, .690, .088)):             # la cupola
        forma([[(x * q, y * h) for x, y in liscio]], crosta, zz, .014, .022)
    z = .1465
    bruno, crema = materiale(tinta("#4a1d0c"), 0, .2, tinta("#341206"), (3, 3, 3), .05, lucido=.8), materiale(tinta("#ffe9a8", 1.1), 0, .3, tinta("#f5d37a"), (3, 3, 3), .04, lucido=.6)
    testo("Giuli'ss", PACIFICO, 0, .085, z, 1.90, bruno, "gonfia", .58, contorno=(crema, .026))
    sotto("caffè · cornetti · pasticciotti", 0, -.305, z, 1.55, bruno, alt=.100)


@insegna("lecce_palmieli")
def f():
    """Lettere sole fra due palme, col sole dietro."""
    scena(tela=(3.2, 1.46))
    verde, tronco, rosso = materiale(tinta("#1f7a4c"), 0, .4, tinta("#17603a"), (3, 3, 3), .18), legno(tinta("#a0713f"), tinta("#6d4622"), .2), materiale(tinta("#c22f2a"), 0, .28, tinta("#a5231f"), (3, 3, 3), .14, lucido=.5)
    forma([cerchio(0, -.08, .74, .74, 60, 0, 180)], materiale(tinta("#ffcf4a"), 0, .4, tinta("#f7a92c"), (1.4, 1.4, 1.4), .14, acceso=.2), -.06, .02, .006)
    for s in (-1, 1):
        base, cima = (s * 1.02, -.36), (s * 1.24, .34)
        tubi([curva([base, (s * 1.06, -.10), (s * 1.14, .14), cima], False)], tronco, .015, .036)
        for i, (a, l) in enumerate(((172, .36), (140, .38), (108, .30), (72, .30), (40, .38), (8, .36), (-28, .30), (208, .30))):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            su = [(cima[0] + l * t / 8 * c, cima[1] + l * t / 8 * d - .22 * (t / 8)**2 * (.5 + abs(c))) for t in range(9)]
            forma(margine(striscia(su, .105), 0, .004), verde, .045 + .0025 * i, .008, .006)
        lampadine([(cima[0] - .035, cima[1] - .02), (cima[0] + .035, cima[1] - .03), (cima[0], cima[1] - .055)], vernice(tinta("#6b3a18"), .1), .085, .030)
    forma([[(p, q - .425) for p, q in rett(2.94, .235, .117)]], verde, 0, .022, .008)
    testo("Palmieli", LILITA, 0, -.075, .0, 1.76, rosso, "scatola", .44, contorno=(vernice(CREMA, .05), .026))
    sotto("caffè · cornetti · pasticciotti", 0, -.428, .0385, 2.35, vernice(CREMA, .05), alt=.115)


@insegna("lecce_saromi")
def f():
    """Lettere sole: la O è un occhio."""
    scena(tela=(3.2, 1.1))
    blu, y = materiale(tinta("#1f54a8"), 0, .28, tinta("#194790"), (3, 3, 3), .14, lucido=.5), .10
    testo("SAR", ARCHIVO, -.90, y, 0, 1.22, blu, "scatola", .44)
    testo("MI", ARCHIVO, 1.18, y, 0, .74, blu, "scatola", .44)
    su = [(.26 + .46 * math.cos(math.radians(a)), y + .27 * math.sin(math.radians(a))**1.0 * (1 - .10 * abs(math.cos(math.radians(a))))) for a in range(0, 181, 6)]
    mandorla = [(-.25, y)] + [(.26 - .51 * math.cos(math.pi * t / 24), y + .275 * math.sin(math.pi * t / 24)**1.25) for t in range(1, 24)] + [(.77, y)] + [(.26 + .51 * math.cos(math.pi * t / 24), y - .235 * math.sin(math.pi * t / 24)**1.25) for t in range(1, 24)]
    forma([mandorla], blu, 0, .034, .006)
    forma(margine([mandorla], -.030, .004), materiale(BIANCO, 0, .15, sporco=.04, lucido=1), .044, .006, .004)
    forma(disco(.26, y + .015, .185), materiale(tinta("#2f9f8f"), 0, .15, tinta("#1c6f74"), (18, 18, 18), .05, lucido=1), .058, .006, .005)
    for k in range(26):
        t = 2 * math.pi * k / 26
        pezzo(striscia([(.26 + r_ * math.cos(t), y + .015 + r_ * math.sin(t)) for r_ in (.09, .13, .172)], .012), vernice(tinta("#c9ecd8"), 0), .0755)
    forma(disco(.26, y + .015, .090), vernice((.004, .004, .006), 0), .0755, .003, .002)
    forma(disco(.20, y + .085, .036), vernice((1, 1, 1), 0), .082, .002, .001)
    for k in range(7):                                                                   # le ciglia
        t = math.radians(38 + 104 * k / 6)
        a = (.26 + .44 * math.cos(t), y + .225 * math.sin(t) + .045)
        tubi([[a, (a[0] + .13 * math.cos(t) * .9, a[1] + .115 * math.sin(t) + .01)]], blu, .03, .013)
    forma([[(p, q - .385) for p, q in rett(1.85, .20, .10)]], blu, 0, .020, .006)
    sotto("occhiali · lenti", 0, -.387, .0325, 1.30, vernice(BIANCO, .05), alt=.105)


@insegna("lecce_la_tipoglafia")
def f():
    """Caratteri da stampa di legno, uno per lettera."""
    scena()
    z = tavola((.13, .055, .028), (.05, .020, .010), 3.05, .94, 2, 0, .2)
    chiaro, nero = materiale(tinta("#c99a5c"), 0, .5, tinta("#a4743a"), (2, 26, 6), .25, .4), vernice((.03, .025, .022), .02)
    r, nome, passo = random.Random(5), "LA STAMPERIA", .238
    for i, c in enumerate(nome):
        if c == " ":
            continue
        x, y, g = (i - (len(nome) - 1) / 2) * passo, .085 + r.uniform(-.015, .015), r.uniform(-3, 3)
        forma(gira([rett(.216, .44, .010)], g), chiaro, z, .030, .005, x, y)
        a = lettere(testo=c, font=ALFA if i % 3 else ABRIL, larg=.170, alt=.31, spazio=0, peso=None, tondo=.0008, allarga=.001)
        pezzo(gira(a, g), nero, z + .0405, "dipinta", x, y)
    sotto("cucina salentina", 0, -.325, z, 1.15, vernice(CREMA), alt=.10)


@insegna("lecce_il_panettiere")
def f():
    """La pala del forno, col pane sopra."""
    scena(tela=(3.2, 1.1))
    pala = curva([(-1.52, 0), (-1.50, .30), (-1.40, .445), (-1.10, .485), (.40, .485), (.72, .40), (.92, .18), (1.02, .060), (1.02, -.060), (.92, -.18), (.72, -.40), (.40, -.485), (-1.10, -.485), (-1.40, -.445), (-1.50, -.30)])
    chiaro = legno(tinta("#d9a868"), tinta("#a87238"), .34)
    forma(margine([pala, rett(.70, .10, .045) and [(p + 1.22, q) for p, q in rett(.70, .105, .05)]], 0, .02, True), chiaro, 0, .032, .012)
    forma([cerchio(1.49, 0, .026, n=20)[:-1]], ferro(), .056, .001, .0004)
    z = .0565
    farina, r = vernice(tinta("#fbf4e4", 1.1), 0), random.Random(8)
    for i in range(24):
        x, y = r.uniform(-1.42, .60), r.uniform(-.42, .42)
        if y > .22 or y < -.33 or x < -1.2:
            pezzo(disco(x, y, r.uniform(.003, .010)), farina, z)
    fuoco = vernice(tinta("#4a210c"), .10)                                                # scritto a fuoco nel legno
    testo("Il Panettiere", LOBSTER, -.40, -.095, z, 1.82, fuoco, "dipinta", .34)
    sotto("pane · friselle · pizzi", -.40, -.365, z, 1.30, fuoco, alt=.100)
    crosta, taglio = materiale(tinta("#c9802f"), 0, .5, tinta("#7f420f"), (5, 5, 5), .4, .3), vernice(tinta("#f3dcae"), .1)
    for x, l in ((-1.02, .25), (-.42, .31), (.20, .25)):
        forma([[(x + l * math.copysign(abs(math.cos(t))**.8, math.cos(t)), .275 + .125 * math.sin(t)) for t in (math.radians(6 * k) for k in range(60))]], crosta, z - .003, .05, .040)
        for k in (-1, 0, 1):
            pezzo(striscia([(x + k * l * .5 - .035, .215), (x + k * l * .5, .28), (x + k * l * .5 + .04, .345)], .030), taglio, z + .1275)


@insegna("lecce_citta_del_luna")
def f():
    """Una via di casette giocattolo, una lettera per casa, sotto la luna."""
    scena(tela=(3.2, 1.5))
    giallo = materiale(tinta("#ffe066"), 0, .3, tinta("#ffcf3a"), (2, 2, 2), .05, acceso=.35, lucido=.4)
    forma([cerchio(1.10, .42, .27, n=50, da=40, a=320) + cerchio(1.215, .42, .205, n=40, da=302, a=58)], giallo, -.02, .02, .008)
    for x, y, r in ((-1.30, .56, .070), (-.62, .50, .050), (.10, .60, .065), (.62, .47, .045)):
        forma(margine(stella(x, y, r), 0, .005), giallo, -.02, .012, .003)
    colori = ["#e8493f", "#2f8fd6", "#f5b82e", "#4bb05a", "#8f5bc4", "#f07f2c", "#2fb3a8", "#e55a92", "#3f66c9", "#d8432f", "#5aa845"]
    x, parola, r = -1.545, "CITTÀDELLALUNA", random.Random(9)
    vuoti = {5: .10, 10: .10}                                      # fra una parola e l'altra, un alberello
    w = (3.09 - .20) / 14
    for i, c in enumerate(parola):
        if i in vuoti:
            tubi([[(x + .05, -.37), (x + .05, -.18)]], legno(tinta("#7c5230"), tinta("#54331a")), .03, .013)
            lampadine([(x + .05, -.14)], vernice(tinta("#3f9a48"), .1), .04, .052)
            x += vuoti[i]
        cx, h = x + w / 2, (.52, .62, .55, .66, .60)[i % 5]
        m, t = [materiale(tinta(colori[(i + k) % 11]), 0, .25, scuro(tinta(colori[(i + k) % 11]), .88), (3, 3, 3), .10, lucido=.6) for k in (0, 4)]
        forma([[(cx + p, -.36 + h / 2 + q) for p, q in rett(w - .010, h, .012)]], m, 0, .05, .010)
        y = -.36 + h
        if i % 3 == 0:
            tetto = [(cx - w / 2 - .005, y), (cx + w / 2 + .005, y), (cx, y + .17)]
        elif i % 3 == 1:
            tetto = cerchio(cx, y, w / 2 - .002, .13, 24, 0, 180)
        else:
            tetto = [(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2, y + .09), (cx + .045, y + .09), (cx + .045, y + .05), (cx - .045, y + .05), (cx - .045, y + .09), (cx - w / 2, y + .09)]
        forma(margine([tetto], 0, .010), t, 0, .058, .005)
        a = lettere(testo=c, font=TITAN, larg=.166, alt=.275 if c == "À" else .215, spazio=0, peso=None, tondo=.0015, allarga=.002)
        pezzo(a, vernice(BIANCO, .03), .0705, "rilievo", cx, -.36 + .30 + (.030 if c == "À" else 0))
        pezzo([[(cx + p, -.265 + q) for p, q in rett(.055, .13, .008)]], vernice(scuro(tinta(colori[i % 11]), .35), 0), .0705) if i % 2 else pezzo([[(cx + p + d, -.265 + q) for p, q in rett(.045, .055, .004)] for d in (-.045, .045)], giallo, .0705)
        x += w
    forma([[(p, q - .445) for p, q in rett(3.12, .17, .02)]], vernice(tinta("#3a3f4c"), .15), 0, .06, .010)
    sotto("giochi · giocattoli", 0, -.447, .0805, 1.60, vernice(tinta("#ffe066"), .02), FREDOKA, .105, .06)


@insegna("lecce_mardinucci_laboratory")
def f():
    """Un cono gigante, coricato."""
    scena(tela=(3.2, 1.2))
    cialda = materiale(tinta("#e0a050"), 0, .6, tinta("#c07c30"), (3, 3, 3), .28, .2)
    for i, (x, y, r, c, d) in enumerate(((-1.20, .235, .27, "#f58fa8", "#e87694"), (-1.20, -.235, .27, "#8fd8c2", "#74c4ac"), (-1.30, 0, .27, "#fff1d6", "#f0dcb4"), (-.98, .0, .33, "#6b3a22", "#54290f"))):
        g = random.Random(int(100 * (x + y + 3)))
        palla = [(x + (r + .012 * math.sin(7 * t) + g.uniform(-.004, .004)) * math.cos(t), y + (r + .012 * math.sin(7 * t + 1)) * math.sin(t)) for t in (2 * math.pi * k / 60 for k in range(60))]
        forma(margine([palla], -.05, .01), materiale(tinta(c), 0, .45, tinta(d), (6, 6, 6), .06, .25, lucido=.4), (-.01, -.014, -.035, .012)[i], .03, .048)
    cono = [(-.98, .46), (-.90, .47), (1.48, .075), (1.54, 0), (1.48, -.075), (-.90, -.47), (-.98, -.46)]
    forma(margine([cono], 0, .015), cialda, .035, .05, .014)
    z, solco = .1135, vernice(tinta("#a8661f"), .10)
    alt_ = lambda x: .455 - .395 * (x + .90) / 2.38
    righe = []
    for k in range(-14, 26):                                                               # i quadretti della cialda
        for s in (-1, 1):
            p = [(x_, s * ((x_ + .9) * .75 - .19 * k)) for x_ in [(-.86 + 2.32 * j / 120) for j in range(121)]]
            p = [q for q in p if abs(q[1]) < alt_(q[0]) - .012]
            if len(p) > 3:
                righe.append([p[0], p[-1]])
    tubi(righe, solco, z - .002, .0045)
    forma([[(-.92, -.50), (-.80, -.49), (-.80, .49), (-.92, .50)]], cialda, .055, .06, .012)
    banda = margine([[(-.70, .30), (.86, .165), (.86, -.165), (-.70, -.30)]], 0, .03)
    forma(banda, vernice(tinta("#fff6e6", 1.1), .08), z, .008, .003)
    forma(margine(banda, -.018) + margine(banda, -.026), vernice(tinta("#d8433a"), .05), z + .0145, .0006, .0003)
    rosso = vernice(tinta("#d8433a"), .05)
    testo("Mardinucci", LILITA, .06, .035, z + .0145, 1.36, rosso, "rilievo", .27)
    testo("LABORATORY", JOSEFINO, .0, -.150, z + .0145, 1.02, vernice(tinta("#2f8f9c"), .04), alt=.078, spazio=.12)
    forma([[(p + .62, q - .455) for p, q in rett(1.60, .17, .085)]], vernice(tinta("#2f8f9c"), .10), 0, .018, .005)
    sotto("gelati · spumoni", .62, -.457, .0290, 1.22, vernice(BIANCO, .04), alt=.092)


@insegna("lecce_da_michere")
def f():
    """La campana d'argento del cameriere, sul vassoio."""
    scena(tela=(3.2, 1.46))
    argento, oro = materiale((.76, .76, .79), .70, .22, (.62, .62, .66), (2, 2, 2), .05), ottone(.05)
    forma(margine([cerchio(0, -.36, 1.30, .92, 70, 0, 180)], -.05, .02), argento, .02, .03, .050)
    z = .1525
    riflesso = [(-1.12 * math.cos(math.radians(a)), -.36 + .815 * math.sin(math.radians(a))) for a in range(44, 74, 2)]
    pezzo(margine(striscia(riflesso, .050), 0, .012), vernice((.97, .97, 1), 0), z)
    forma([rett(2.72, .075, .036)], oro, .05, .10, .012, 0, -.350)
    forma([rett(.17, .055, .02)], oro, .05, .05, .012, 0, .560)
    lampadine([(0, .640)], oro, .09, .068)
    forma([rett(3.12, .160, .078)], argento, .0, .06, .018, 0, -.460)
    rosso, crema = vernice(tinta("#8c1424"), .02), vernice(tinta("#fff6e2", 1.1), .02)
    testo("Da Michere", LOBSTER, 0, -.005, z, 1.86, rosso, "rilievo", .40, contorno=(crema, .026))
    sotto("cucina salentina", 0, -.462, .0965, 1.25, vernice(tinta("#3a1016"), 0), alt=.095)


@insegna("lecce_cittatino")
def f():
    """Il filobus, attaccato ai suoi fili."""
    scena(tela=(3.2, 1.46))
    verde, crema = materiale(tinta("#1f6b45"), 0, .25, tinta("#195a39"), (2, 2, 2), .12, lucido=.6), materiale(tinta("#f3e7c4", 1.1), 0, .3, tinta("#e6d6aa"), (2, 2, 2), .14, lucido=.5)
    nero, acciaio = ferro(), materiale((.66, .66, .68), .7, .3, sporco=.10)
    vetro = materiale(tinta("#8fb8c8"), 0, .05, tinta("#5f8fa6"), (1.6, 3, 2), 0, lucido=1)
    tubi([[(-1.59, y), (1.59, y)] for y in (.655, .700)], nero, -.02, .006)                     # i fili e le aste
    tubi([[(-.42, .41), (-1.36, .655)], [(-.28, .41), (-1.22, .700)]], nero, .0, .011)
    fianco = [(-1.52, -.40), (1.46, -.40), (1.53, -.10), (1.47, .33), (1.36, .40), (-1.45, .40), (-1.52, .32)]
    forma(margine([fianco], 0, .05), crema, 0, .050, .015)
    forma(margine([[(-1.522, -.402), (1.462, -.402), (1.532, -.10), (1.525, -.020), (-1.522, -.020)]], 0, .012), verde, .008, .055, .013)
    tubi([[(-1.52, -.018), (1.52, -.018)]], acciaio, .086, .009)
    for i in range(7):
        x, w = -1.255 + .412 * i, .345
        if i == 6:
            x, w = 1.275, .30
        forma([rett(w + .030, .275, .045)], nero, .076, .004, .002, x, .180)
        forma([rett(w, .245, .034)], vetro, .081, .004, .002, x, .180)
        pezzo([[(x - w * .30, .085), (x - w * .16, .085), (x + w * .10, .275), (x - w * .04, .275)]], vernice((.80, .90, .95), 0), .0895)
    for x in (-1.215, 1.170):                                                               # le ruote
        forma([cerchio(x, -.402, .185, .185, 30, 0, 180)], nero, .0885, .002, .001)
        forma(disco(x, -.410, .135), materiale((.03, .03, .033), 0, .7, sporco=.15), .06, .050, .012)
        forma(disco(x, -.410, .072), acciaio, .134, .006, .006)
        lampadine([(x + .042 * math.cos(k * math.pi / 3), -.410 + .042 * math.sin(k * math.pi / 3)) for k in range(6)], nero, .152, .009)
    lampadine([(1.470, -.225)], materiale(tinta("#ffe9a0"), 0, .1, sporco=0, acceso=1.2), .080, .042)
    testo("CITTADINO", RIGHTEOUS, -.02, -.205, .0895, 1.94, vernice(tinta("#fff3cf", 1.15), .02), "rilievo", .270, .02)
    forma([rett(1.72, .150, .025)], nero, .0, .050, .008, .530, .485)
    sotto("caffè · cornetti · pasticciotti", .530, .483, .0665, 1.60, materiale(tinta("#ffb42e"), 0, .4, sporco=0, acceso=.5), alt=.088)


@insegna("lecce_felice_shop")
def f():
    """Una molletta da bucato, col sorriso sulla molla."""
    scena(tela=(3.2, 1.1))
    faggio, acciaio = legno(tinta("#e8c288"), tinta("#c99a56"), .10), materiale((.62, .62, .65), .8, .28, sporco=.08)
    su = [(-1.50, .015), (-1.54, .06), (-1.52, .20), (-1.38, .300), (-.6, .345), (.95, .420), (1.48, .470), (1.54, .430), (1.54, .330), (1.02, .110), (.70, .015)]
    giu = [(-1.50, -.015), (-1.54, -.06), (-1.52, -.17), (-1.38, -.260), (-.6, -.305), (.95, -.385), (1.48, -.440), (1.54, -.400), (1.54, -.300), (1.02, -.090), (.70, -.015)]
    for a in (su, giu):
        forma(margine([a], 0, .020), faggio, .0, .050, .018)
    z, r = .0865, .185
    for x in (-1.415,):                                                               # il morso
        forma(disco(x, 0, .028, .036), vernice(tinta("#8a5c28"), 0), z - .002, .001, .0005)
    tubi([curva([(.92, .445), (.78, .30), (.86, .10), (.92, 0)], False), curva([(1.06, 0), (1.12, -.12), (1.06, -.30), (.92, -.415)], False)], acciaio, z + .010, .016)
    for k, q in enumerate((r + .035, r + .012)):
        forma([cerchio(.98, .010, q, n=50)[:-1], cerchio(.98, .010, q - .030, n=50)[:-1]], acciaio, z + .004 + .010 * k, .012, .006)
    forma(disco(.98, .010, r - .010), materiale(tinta("#ffd01e"), 0, .15, tinta("#f8bc08"), (3, 3, 3), 0, lucido=1), z, .030, .010)
    zz, nero = z + .0505, vernice(NERO, 0)
    for s in (-1, 1):
        pezzo(disco(.98 + s * .058, .058, .018, .030), nero, zz)
    pezzo([striscia([(.98 + .100 * math.cos(math.radians(a)), .010 + .100 * math.sin(math.radians(a))) for a in range(200, 341, 10)], .020)[0]], nero, zz)
    colori = [materiale(tinta(c), 0, .3, sporco=.03, lucido=.5) for c in ("#d8281e", "#1f6fb8", "#2f8f3e", "#e06a10")]
    for i, (c, x, h, _) in enumerate(in_fila("FELICE SHOP", LILITA, 1.94, .245, .026)):
        if c != " ":
            lettera(c, LILITA, x - .285, .168 + .046 * (x - .285), z, h, colori[i % 4], gradi=2.6)
    testo("casalinghi · regali", POPPINS, -.30, -.150, z, 1.70, vernice(tinta("#5a3410"), 0), alt=.125, spazio=.04, gradi=-2.4, grasso=.0014)


@insegna("lecce_molo")
def f():
    """Un pontile di legno, con le lettere in fila ad aspettare la barca."""
    scena(tela=(3.2, 1.46))
    asse, palo = legno(tinta("#b98a56"), tinta("#8a6034"), .25), legno(tinta("#7a5632"), tinta("#523618"), .3)
    mare, spuma = materiale(tinta("#1f6f9c"), 0, .12, tinta("#165a84"), (2, 5, 2), .03, lucido=1), vernice(tinta("#e6f4f8", 1.1), 0)
    for x in (-1.30, -.65, 0, .65, 1.30):
        forma([rett(.085, .40, .02)], palo, -.03, .05, .015, x, -.295)
    forma([[(-1.60, -.54), (1.60, -.54)] + [(1.60 - 3.20 * k / 80, -.345 + .022 * math.sin(k * .82)) for k in range(81)]], mare, .040, .030, .008)
    onde(-1.52, 1.52, -.392, spuma, .0865, .010, .010, .10)
    forma([rett(3.10, .062, .010)], palo, .020, .080, .008, 0, -.165)
    for i in range(16):
        forma([rett(.186, .060, .008)], asse, .0 + .002 * (i % 2), .140, .008, -1.4535 + .1938 * i, -.105)
    blu, crema = materiale(tinta("#1b3a5c"), 0, .3, tinta("#163049"), (3, 3, 3), .10, lucido=.4), vernice(tinta("#fbf2dc", 1.1), .03)
    for c, x, h, _ in in_fila("MOLO", TITAN, 1.96, .56, .070):
        lettera(c, TITAN, x + .06, -.070 + h / 2, .010, h, blu, "scatola", contorno=(crema, .026))
    bitta = materiale(tinta("#a8281c"), .2, .4, tinta("#861c12"), (4, 4, 4), .25, lucido=.3)                      # la bitta con la cima
    forma(margine([[(-1.30, -.075), (-1.10, -.075), (-1.125, .10), (-1.275, .10)]], 0, .012), bitta, .03, .06, .020)
    forma([rett(.29, .075, .035)], bitta, .02, .08, .020, -1.20, .125)
    corda = materiale(tinta("#e2cc98"), 0, .9, tinta("#c0a468"), (40, 40, 6), .08, .6)
    tubi([[(-1.305, y), (-1.20, y - .012), (-1.095, y)] for y in (-.035, .000, .035)], corda, .130, .018)
    tubi([curva([(-1.305, -.035), (-1.42, -.10), (-1.50, -.24), (-1.585, -.30)], False)], corda, .130, .016)
    fig("seagull", 1.27, .055, .03, .42, vernice(tinta("#f8f6ee", 1.1), .02), alt=.30, stile="rilievo", fondo=vernice(tinta("#4a5560"), 0))
    sotto("caffè · aperitivi", 0, -.462, .0865, 1.45, spuma, alt=.100)


@insegna("lecce_mario_mossa_gioierriere")
def f():
    """Il cofanetto aperto, con l'anello dentro."""
    scena(tela=(3.2, 1.3))
    pelle, oro = materiale(tinta("#6e1626"), 0, .35, tinta("#58101c"), (6, 6, 6), .10, .2, lucido=.3), materiale((.93, .64, .22), .75, .18, sporco=0)
    raso, velluto = materiale(tinta("#f8efdc", 1.1), 0, .35, tinta("#ecdcba"), (1.2, 5, 2), .02, .15), materiale(tinta("#2a1030"), 0, .95, tinta("#3a1a42"), (30, 30, 30), 0, .4)
    coperchio = margine([[(-1.36, -.12), (1.36, -.12), (1.30, .54), (1.20, .62), (-1.20, .62), (-1.30, .54)]], 0, .03)
    forma(coperchio, pelle, 0, .050, .015)
    forma(margine(coperchio, -.055), oro, .076, .004, .003)
    forma(margine(coperchio, -.072), raso, .080, .006, .004)
    forma(margine([[(-1.42, -.10), (1.42, -.10), (1.47, -.22), (-1.47, -.22)]], 0, .02), velluto, .060, .060, .020)
    forma(margine([[(-1.50, -.20), (1.50, -.20), (1.46, -.53), (-1.46, -.53)]], 0, .03), pelle, .080, .080, .018)
    z = .1965
    pezzo(margine(margine([[(-1.50, -.20), (1.50, -.20), (1.46, -.53), (-1.46, -.53)]], 0, .03), -.030) + margine(margine([[(-1.50, -.20), (1.50, -.20), (1.46, -.53), (-1.46, -.53)]], 0, .03), -.038), oro, z)
    rosso = vernice(tinta("#6e1626"), 0)
    testo("Mario Mosca", PLAYFAIR, 0, .425, .0945, 2.10, rosso, "rilievo", .235)
    testo("Gioielliere", CINZEL, 0, -.305, z, 1.55, oro, "rilievo", .125, .10, 800)
    sotto("oro · argento", 0, -.452, z, .95, oro, alt=.075)
    tubi([cerchio(0, -.050, .150, n=48)], oro, .160, .023)                                      # l'anello
    for s in (-1, 1):
        tubi([curva([(s * .035, .095), (s * .065, .130), (s * .085, .165)], False)], oro, .165, .010)
    gemma = [(-.115, .175), (-.070, .232), (.070, .232), (.115, .175), (0, .062)]
    brillante = lambda c: materiale(tinta(c, 1.25), .1, .03, sporco=0, lucido=1, acceso=.25)
    chiaro, medio, scuro_ = brillante("#f2fbff"), brillante("#bfe0f2"), brillante("#8fc4e2")
    forma([gemma], medio, .160, .020, .003)
    for t, m in (([(-.070, .232), (.070, .232), (.030, .175), (-.030, .175)], chiaro), ([(-.115, .175), (-.030, .175), (0, .062)], scuro_), ([(-.030, .175), (.030, .175), (0, .062)], chiaro), ([(-.115, .175), (-.070, .232), (-.030, .175)], medio), ([(.115, .175), (.070, .232), (.030, .175)], scuro_)):
        pezzo(margine([t], -.003), m, .1865)
    for x, y, q in ((-.20, .235, .030), (.185, .265, .022), (.20, .06, .018)):
        pezzo(stella(x, y, q, 4, .22), oro, .0945)


@insegna("lecce_tarallucci_e_mosto")
def f():
    """Un tarallo col mosto nel buco."""
    scena(tela=(3.2, 1.46))
    cotto = materiale(tinta("#d9a254"), 0, .55, tinta("#b5762c"), (5, 5, 5), .05, .4, lucido=.25)
    mosto = materiale(tinta("#5a0f3a"), 0, .06, tinta("#440828"), (2, 3, 2), 0, lucido=1)
    cy, rx, ry, q = .090, 1.375, .510, .105
    forma([cerchio(0, cy, rx - .02, ry - .02, 90)[:-1]], mosto, 0, .016, .004)
    r = random.Random(8)
    giro = [((rx + .010 * math.sin(math.radians(12 * a))) * math.cos(math.radians(a)), cy + (ry + .008 * math.sin(math.radians(10 * a) + 1)) * math.sin(math.radians(a))) for a in range(0, 361, 3)]
    tubi([giro], cotto, .050, q)
    ell = lambda x: cy - ry * math.sqrt(1 - (x / rx)**2)                                       # i due capi schiacciati uno sull'altro
    capo = [(x, ell(x) + .035 * (x + .55)) for x in (-.55, -.40, -.25, -.10, .05, .16)]
    tubi([curva(capo, False)], cotto, .105, q * .92)
    lampadine([capo[-1], capo[0]], cotto, .105, q * .92)
    seme = vernice(tinta("#6e7a34"), 0)
    for i in range(80):
        a, d = r.uniform(0, 360), r.uniform(-.055, .055)
        x, y = (rx + d) * math.cos(math.radians(a)), cy + (ry + d) * math.sin(math.radians(a))
        pezzo(sposta(gira(disco(0, 0, .016, .005), r.uniform(0, 180)), x, y), seme, .050 + math.sqrt(max(0, q * q - d * d)) + .002)
    z, crema = .0245, vernice(tinta("#ffe9bc", 1.15), .02)
    testo("Tarallucci", SANSITA, 0, cy + .150, z, 1.78, crema, "rilievo", .300)
    testo("e mosto", SANSITA, 0, cy - .115, z, 1.15, crema, "rilievo", .185)
    sotto("idee regalo", 0, cy - .305, z, .72, vernice(tinta("#ffc46a", 1.1), 0), alt=.080)


@insegna("lecce_rivendita_tabacchi_22")
def f():
    """Una scatola di fiammiferi mezza aperta."""
    scena(tela=(3.2, 1.3))
    giallo, rosso, blu = materiale(tinta("#f2bc2a"), 0, .6, tinta("#e0a416"), (3, 3, 3), .14, .1), materiale(tinta("#c4241c"), 0, .5, sporco=.08), vernice(tinta("#1d2f6e"), .04)
    cartone, legnetto = materiale(tinta("#d8c49a"), 0, .8, tinta("#c2aa78"), (6, 6, 6), .10, .2), legno(tinta("#f2dcae"), tinta("#dcbd82"), .02)
    forma(margine([[(.55, -.385), (1.55, -.385), (1.55, .385), (.55, .385)]], 0, .012), cartone, 0, .030, .006)                # il cassettino
    forma([rett(.92, .665, .008)], materiale(tinta("#8a7448"), 0, .9, sporco=.05), .040, .002, .001, 1.055, 0)
    r = random.Random(22)
    zolfo = materiale(tinta("#a8181c"), 0, .7, tinta("#8a0f14"), (20, 20, 20), 0, .5)
    for i in range(10):
        y, x1 = -.292 + .065 * i, 1.40 + r.uniform(-.045, .045)
        g = r.uniform(-1.2, 1.2)
        forma(sposta(gira([rett(.95, .034, .004)], g), x1 - .475, y), legnetto, .044 + .003 * (i % 2), .020, .003)
        forma(sposta(gira(disco(0, 0, .050, .029), g), x1 + .010, y), zolfo, .046 + .003 * (i % 2), .012, .014)
    forma([rett(2.22, .92, .012)], giallo, .0, .095, .012, -.44, 0)
    z = .1195
    pezzo(sposta(telaio(2.12, .82, .03, .020), -.44, 0), rosso, z)
    pezzo(sposta(telaio(2.05, .75, .02, .008), -.44, 0), blu, z)
    forma(disco(.155, .030, .315), rosso, z, .008, .004)
    testo("22", ALFA, .155, .030, z + .0165, .46, vernice(tinta("#fff3d0", 1.15), .02), "rilievo", .32)
    testo("Rivendita", OLEO, -.825, .215, z, .92, blu, alt=.190)
    testo("Tabacchi", ALFA, -.825, -.030, z, 1.16, rosso, "rilievo", .250)
    sotto("sali e tabacchi", -.825, -.245, z, 1.02, blu, alt=.090)


@insegna("lecce_sartolia")
def f():
    """Un rocchetto di filo rosso, lungo tre metri."""
    scena(tela=(3.2, 1.1))
    acero, r = legno(tinta("#e6bf86"), tinta("#c39252"), .12), random.Random(5)
    fili = [materiale(tinta(a), 0, .55, tinta(b), (2, 40, 2), 0, .5) for a, b in (("#c41f2a", "#a81722"), ("#b81a26", "#98121d"), ("#d02c36", "#b41e28"))]
    forma([rett(2.60, .78, .03)], fili[1], .0, .03, .055, 0, 0)
    n = 96
    for i in range(n):                                                                    # le spire, un po' storte
        x, d = -1.27 + 2.54 * i / (n - 1), r.uniform(.010, .030)
        tubi([[(x - d, -.415 + r.uniform(0, .010)), (x, 0), (x + d, .415 - r.uniform(0, .010))]], fili[i % 3], .132 + .003 * (i % 2), .0150)
    for s in (-1, 1):
        forma(margine([[(s * 1.28, -.40), (s * 1.38, -.52), (s * 1.54, -.52), (s * 1.54, .52), (s * 1.38, .52), (s * 1.28, .40)]], 0, .025), acero, .02, .13, .020)
        for y in (-.44, .44):
            pezzo([rett(.13, .010, .003)], vernice(tinta("#9a6a30"), 0), .1905, x=s * 1.455, y=y)
    z, crema = .1525, vernice(tinta("#fff2d6", 1.15), .02)
    testo("Sartoria", LOBSTER, 0, .075, z, 2.05, crema, "rilievo", .48, contorno=(vernice(tinta("#5e0a14"), 0), .024))
    sotto("moda donna · uomo", 0, -.285, z, 1.40, crema, alt=.105, contorno=(vernice(tinta("#5e0a14"), 0), .014))


@insegna("lecce_carmelo_tigre")
def f():
    """Una tigre sdraiata, con la collana d'oro."""
    scena(tela=(3.2, 1.36))
    pelo, chiaro, nero = materiale(tinta("#f08a1c"), 0, .6, tinta("#e07410"), (5, 5, 5), .04, .25), materiale(tinta("#fff2dc", 1.1), 0, .7, sporco=.03), vernice(tinta("#22160e"), 0)
    tubi([curva([(-1.22, -.30), (-1.46, -.18), (-1.50, .12), (-1.36, .32), (-1.42, .50)], False)], pelo, .02, .050)
    tubi([curva([(-1.36, .32), (-1.38, .41), (-1.42, .50)], False)], nero, .025, .053)
    corpo = curva([(-1.26, .02), (-1.12, .24), (-.72, .335), (-.10, .300), (.50, .345), (.95, .30), (1.12, .02), (1.05, -.30), (.80, -.44), (-.20, -.455), (-1.02, -.46), (-1.27, -.30)])
    forma(margine([corpo], 0, .02), pelo, .0, .060, .045)
    for x, w in ((-.95, .50), (.92, .58)):                                                    # le zampe
        forma([rett(w, .150, .07)], pelo, .070, .040, .035, x + .10, -.465)
        for k in (0, 1):
            pezzo([rett(.010, .060, .004)], nero, .1815, x=x + .10 + w / 2 - .075 - .055 * k, y=-.470)
    z = .1505
    for k, x in enumerate((-1.08, -.90, -.72, -.54, -.36, -.18, .0, .18, .36, .54, .72)):     # le strisce, dal dorso e dalla pancia
        giu, su = da_a(corpo, x)
        h = .095 + .030 * (k % 2)
        pezzo(margine([[(x - .032, su - .004), (x + .034, su - .004), (x + .016 + .03 * (k % 2), su - h)]], 0, .003), nero, z)
        if -.6 < x < .6:
            pezzo(margine([[(x + .058, giu + .004), (x + .118, giu + .004), (x + .095, giu + .070 + .02 * (k % 2))]], 0, .003), nero, z)
    cx, cy = 1.13, .145
    for s in (-1, 1):                                                                         # la testa
        forma(disco(cx + s * .245, cy + .285, .105), pelo, .10, .030, .020)
        pezzo(disco(cx + s * .245, cy + .285, .060), nero, .1705)
    testa = curva([(cx, cy + .325), (cx + .22, cy + .285), (cx + .345, cy + .08), (cx + .335, cy - .13), (cx + .18, cy - .295), (cx, cy - .335), (cx - .18, cy - .295), (cx - .335, cy - .13), (cx - .345, cy + .08), (cx - .22, cy + .285)])
    forma([testa], pelo, .130, .040, .045)
    zt = .2605
    for s in (-1, 1):
        for y, w in ((.12, .11), (.02, .13), (-.08, .10)):
            pezzo(margine([[(cx + s * .335, cy + y + .022), (cx + s * .335, cy + y - .022), (cx + s * (.335 - w), cy + y + .004)]], 0, .003), nero, zt)
        pezzo(disco(cx + s * .135, cy + .075, .062, .056), chiaro, zt)
        pezzo(disco(cx + s * .130, cy + .070, .030, .038), nero, zt + .0018)
        lampadine([(cx + s * .130 + .012, cy + .086)], vernice((1, 1, 1), 0), zt + .001, .010)
        forma(disco(cx + s * .080, cy - .130, .100, .080), chiaro, zt - .006, .010, .012)
        tubi([[(cx + s * .12, cy - .12 - .02 * k), (cx + s * .33, cy - .10 - .05 * k)] for k in range(2)], vernice((.95, .95, .92), 0), zt + .034, .0045)
    for x, h in ((-.075, .10), (0, .14), (.075, .10)):
        pezzo(margine([[(cx + x - .020, cy + .318), (cx + x + .020, cy + .318), (cx + x, cy + .318 - h)]], 0, .003), nero, zt)
    forma(margine([[(cx - .055, cy - .045), (cx + .055, cy - .045), (cx, cy - .110)]], 0, .012), vernice(tinta("#a03a3a"), 0), zt + .024, .008, .006)
    tubi([curva([(cx - .075, cy - .185), (cx - .035, cy - .205), (cx, cy - .165), (cx + .035, cy - .205), (cx + .075, cy - .185)], False)], nero, zt + .024, .007)
    oro = ottone(.03)
    lampadine([(cx + .30 * math.sin(math.radians(a)), cy - .06 - .30 * math.cos(math.radians(a))) for a in range(-54, 55, 12)], oro, .275, .024)
    fig("diamond-ring", cx, cy - .400, .285, .10, oro, stile="rilievo")
    crema = vernice(tinta("#fff6e2", 1.1), .02)
    testo("CARMELO TIGRE", LILITA, -.22, .020, z + .001, 1.80, nero, "rilievo", .250, .02, contorno=(crema, .026))
    sotto("oro · argento", -.20, -.205, z + .001, 1.0, nero, alt=.095)


@insegna("lecce_benalte")
def f():
    """La tavolozza del pittore, coi pennelli infilati."""
    scena(tela=(3.2, 1.40))
    faggio = legno(tinta("#d9a869"), tinta("#c08a48"), .10)
    bordo = curva([(-1.50, -.02), (-1.36, .33), (-.95, .53), (-.35, .60), (.35, .59), (.95, .50), (1.40, .26), (1.52, -.06), (1.36, -.36), (1.02, -.48), (.74, -.40), (.52, -.40), (.25, -.51), (-.40, -.54), (-1.05, -.48), (-1.40, -.30)])
    buco = curva([(1.02, -.10), (1.16, -.03), (1.28, -.10), (1.25, -.23), (1.10, -.27), (1.00, -.20)])
    legnetti = (("#c8281e", 92, .98), ("#1d5f9e", 104, 1.04), ("#e0a010", 78, 1.02))
    for k, (c, g, lun) in enumerate(legnetti):                                                 # i pennelli, dietro
        a, b = math.cos(math.radians(g)), math.sin(math.radians(g))
        p = lambda q: (1.12 + .02 * k + a * q, -.15 + b * q)
        tubi([[p(.26), p(.56)]], vernice(tinta(c), .03, lucido=.6), -.060 - .012 * k, .024)
        tubi([[p(.56), p(.68)]], materiale((.7, .7, .72), .7, .25, sporco=.05), -.060 - .012 * k, .027)
        forma(sposta(gira([curva([(0, -.026), (.08, -.034), (.15, 0), (.08, .034), (0, .026)])], g), *p(.67)), vernice(tinta(c), 0), -.080 - .012 * k, .024, .010)
    forma(margine([bordo, buco[::-1]], 0, .004), faggio, .0, .030, .012)
    z, r = .0545, random.Random(4)
    for k, (c, x, y) in enumerate((("#c8281e", -1.16, .235), ("#e8761a", -.83, .385), ("#f2c21e", -.45, .455), ("#3f9a3a", -.05, .470), ("#1d7fb8", .36, .455), ("#3a3a9e", .74, .390), ("#a02a78", 1.07, .260))):
        m = materiale(tinta(c), 0, .12, sporco=.02, lucido=1)
        macchia = curva([(x + (.128 + r.uniform(-.022, .022)) * math.cos(math.radians(a)), y + (.092 + r.uniform(-.014, .014)) * math.sin(math.radians(a))) for a in range(0, 360, 30)])
        forma(margine([macchia], 0, .006), m, z - .002, .004, .012)
        forma([curva([(x - .070, y - .010), (x - .020, y + .040), (x + .055, y + .020), (x + .060, y - .025), (x, y - .045)])], m, z + .024, .002, .012)
    testo("Bell'arte", KAUSHAN, -.22, -.040, z + .001, 2.10, vernice(tinta("#3a1c5e"), .02), "rilievo", .440, .01, contorno=(vernice(tinta("#fff4dc", 1.1), .02), .024))
    sotto("caffè · aperitivi", -.20, -.390, z + .001, 1.10, vernice(tinta("#4a2410"), 0), alt=.100)


@insegna("lecce_montbranc")
def f():
    """Una penna stilografica, che ha appena firmato."""
    scena(tela=(3.2, 1.1))
    lacca, oro = materiale(tinta("#1a2440"), 0, .10, tinta("#141c34"), (2, 2, 2), .02, lucido=1), ottone(.03)
    fusto = [(-1.50, .28), (-1.50, -.06), (-1.44, -.115), (.86, -.115), (.86, .335), (-1.44, .335)]
    forma(margine([fusto], 0, .030), lacca, .0, .060, .050)
    forma(margine([[(.88, .285), (1.16, .235), (1.16, -.015), (.88, -.065)]], 0, .010), lacca, .0, .050, .040)
    for x, w, h in ((-1.42, .030, .470), (.60, .022, .470), (.66, .050, .474), (.72, .022, .470), (.875, .036, .474)):
        forma([rett(w, h, .006)], oro, .0, .152, .006, x, .110)
    pennino = curva([(1.15, .225), (1.30, .225), (1.42, .170), (1.555, .105), (1.42, .050), (1.30, -.005), (1.15, -.005)])
    forma(margine([pennino], 0, .006), oro, .030, .040, .020)
    pezzo(disco(1.285, .110, .024), vernice((.04, .03, .02), 0), .1115)
    pezzo([[(1.295, .114), (1.545, .108), (1.545, .104), (1.295, .106)]], vernice((.04, .03, .02), 0), .1115)
    forma(margine([[(-1.36, .392), (-.56, .392), (-.52, .360), (-.56, .325), (-1.36, .345)]], 0, .012), oro, .10, .030, .012)          # la clip
    lampadine([(-.555, .355)], oro, .140, .040)
    pezzo(margine([[(-1.40, .290), (.52, .290), (.52, .268), (-1.40, .275)]], 0, .004), vernice((.55, .62, .78), 0), .1612)
    z = .1615
    testo("Montbranc", PLAYBALL, -.42, .085, z, 1.80, oro_dipinto(), "rilievo", .350, .01, grasso=.004)
    blu, crema = vernice(tinta("#1d3f94"), .02), vernice(tinta("#fff8ea", 1.1), .02)
    testo("accessori moda", KAUSHAN, -.34, -.370, .0, 1.60, blu, "rilievo", .200, .02, contorno=(crema, .024))
    ghirigoro = curva([(1.545, .095), (1.50, -.12), (1.26, -.34), (.98, -.40), (.90, -.30), (1.05, -.25), (1.10, -.38), (.86, -.45), (.60, -.44)], False)
    tubi([ghirigoro], crema, .006, .022)
    tubi([ghirigoro], blu, .024, .013)


@insegna("lecce_doppiozelo")
def f():
    """La bicicletta: le ruote sono i due zeri."""
    scena(tela=(3.2, 1.46))
    verde, nero, acciaio = materiale(tinta("#1f7a5c"), 0, .2, tinta("#18654b"), (3, 3, 3), .05, lucido=1), materiale((.03, .03, .033), 0, .6, sporco=.05), materiale((.72, .72, .75), .6, .22, sporco=.04)
    crema, cuoio = materiale(tinta("#f6ead0", 1.1), 0, .5, sporco=.06), materiale(tinta("#8a4a1e"), 0, .5, tinta("#733a14"), (6, 6, 6), .08)
    d, y = 1.085, -.125
    for x in (-d, d):                                                                          # le ruote
        tubi([[(x + .022 * math.cos(k * math.pi / 10), y + .022 * math.sin(k * math.pi / 10)), (x + .375 * math.cos(k * math.pi / 10 + .45 * (-1)**k), y + .375 * math.sin(k * math.pi / 10 + .45 * (-1)**k))] for k in range(20)], acciaio, .0, .0065)
        tubi([cerchio(x, y, .368, n=60)], acciaio, .0, .018)
        tubi([cerchio(x, y, .408, n=60)], crema, .0, .042)
        tubi([cerchio(x, y, .440, n=60)], nero, .0, .018)
        lampadine([(x, y)], acciaio, .015, .045)
    sella, sterzo, giro = (-.560, .420), (.760, .470), (-.02, -.440)
    t = .034
    tubi([[(-d, y), (-.500, .300)], [(-d, y), giro]], verde, .055, .022)
    tubi([[(-.430, .305), (.735, .355)], [giro, (-.545, .390)], [giro, (.755, .280)]], verde, .040, t)
    tubi([curva([(.700, .60), (.765, .30), (.890, .08), (d, y)], False)], verde, .055, .030)
    tubi([[(-.545, .390), (-.570, .500)]], acciaio, .040, .022)
    forma([curva([(-.82, .555), (-.72, .600), (-.50, .575), (-.32, .545), (-.34, .505), (-.52, .500), (-.66, .470), (-.80, .490)])], cuoio, .010, .050, .025)
    tubi([curva([(.700, .60), (.62, .665), (.48, .655), (.40, .600)], False)], acciaio, .090, .020)
    tubi([[(.47, .650), (.395, .592)]], cuoio, .090, .030)
    tubi([cerchio(*giro, .080, n=30)], acciaio, .080, .014)
    tubi([[giro, (.115, -.530)]], acciaio, .100, .016)
    forma([rett(.150, .036, .012)], nero, .100, .030, .008, .125, -.532)
    tubi([curva([(-d - .32, y + .37), (-d, y + .490), (-d + .32, y + .37)], False), curva([(d - .28, y + .40), (d, y + .490), (d + .34, y + .35)], False)], verde, .03, .022)
    forma([rett(1.22, .560, .035)], materiale(tinta("#f6ead0", 1.1), 0, .4, tinta("#ecdcb8"), (2, 2, 2), .10), .085, .020, .008, 0, -.040)      # il cartello nel telaio
    forma([[(px, py - .040) for px, py in a] for a in telaio(1.22, .560, .035, .024)], verde, .1205, .006, .003)
    z, rosso = .1212, vernice(tinta("#b8261c"), .02)
    testo("DOPPIO", ALFA, 0, .130, z, 1.08, rosso, "rilievo", .172, .02)
    testo("ZERO", ALFA, 0, -.070, z, 1.08, rosso, "rilievo", .172, .05)
    sotto("cucina salentina", 0, -.236, z, 1.02, vernice(tinta("#2c2018"), 0), alt=.080)


@insegna("lecce_cone_vuoi")
def f():
    """Le lettere ritagliate dai giornali, ognuna diversa: come vuoi tu."""
    scena(tela=(3.2, 1.30))
    r = random.Random(11)
    carta = lambda c: materiale(tinta(c), 0, .75, scuro(tinta(c), .90), (4, 4, 4), .10, .06)
    pezzi = [("C", ALFA, "#f2ead6", "#1d1a18", -1.355, 5), ("O", LILITA, "#e3342a", "#fff6e2", -.975, -6), ("m", PLAYFAIR, "#f6d23c", "#1d1a18", -.565, 3), ("E", ANTON, "#1d1a18", "#f6f0e2", -.195, -4),
             ("V", ABRIL, "#3aa0d8", "#fff6e2", .290, -5), ("u", COMFORTAA, "#f7f3ea", "#d8281e", .665, 6), ("O", BUNGEE, "#2f8f4e", "#f6e23c", 1.040, -3), ("I", RYE, "#f3b8c8", "#5a1030", 1.375, 5)]
    for k, (c, font, fondo, col, x, g) in enumerate(pezzi):
        w, h = (.300 if c == "I" else .375), .560 + r.uniform(-.03, .05)
        p = [(-w / 2, -h / 2), (-w / 6, -h / 2 + r.uniform(-.015, .015)), (w / 2, -h / 2 + r.uniform(-.02, .02)), (w / 2 + r.uniform(-.015, .015), 0), (w / 2, h / 2), (w / 8, h / 2 + r.uniform(-.02, .02)), (-w / 2, h / 2 + r.uniform(-.02, .02)), (-w / 2 + r.uniform(-.012, .012), .05)]
        y = .150 + .045 * (-1)**k
        zz = .004 + .0075 * (k % 2)
        forma(sposta(gira([p], g), x, y), carta(fondo), zz, .003, .0012)
        lettera(c, font, x, y, zz + .0058, .400, vernice(tinta(col), 0), "dipinta", w - .070, g)
    for k, (t, x, y, w, g) in enumerate((("pizze", -1.02, -.360, .72, 3), ("rustici", -.10, -.345, .80, -3), ("panzerotti", .92, -.355, 1.02, 2))):
        forma(sposta(gira([rett(w, .190, .002)], g), x, y), carta("#f2ead6" if k != 1 else "#1d1a18"), .004, .003, .0012)
        testo(t, (OSWALD, POPPINS, META)[k], x, y, .0098, w - .10, vernice(tinta("#1d1a18" if k != 1 else "#f6f0e2"), 0), alt=.135, gradi=g, grasso=.001)


@insegna("lecce_de_lucie")
def f():
    """Una borsetta, col manico e la fibbia d'oro."""
    scena(tela=(3.2, 1.46))
    pelle, scura, oro = materiale(tinta("#b8324a"), 0, .35, tinta("#a02840"), (14, 14, 14), .05, .35, lucido=.4), materiale(tinta("#8e1f36"), 0, .4, tinta("#7c1a2e"), (14, 14, 14), .05, .35, lucido=.4), ottone(.03)
    tubi([curva([(-.62, .24), (-.56, .50), (-.30, .655), (0, .685), (.30, .655), (.56, .50), (.62, .24)], False)], scura, -.01, .038)
    tubi([curva([(-.74, .22), (-.68, .44), (-.42, .56), (0, .590), (.42, .56), (.68, .44), (.74, .22)], False)], pelle, .055, .038)
    corpo = [(-1.24, .27), (1.24, .27), (1.48, -.44), (1.40, -.54), (-1.40, -.54), (-1.48, -.44)]
    forma(margine([corpo], 0, .060), scura, .0, .060, .030)
    pala = curva([(-1.22, .255), (-.6, .262), (0, .264), (.6, .262), (1.22, .255), (1.30, .06), (1.24, -.16), (.80, -.285), (0, -.330), (-.80, -.285), (-1.24, -.16), (-1.30, .06)])
    forma(margine([pala], 0, .02), pelle, .115, .020, .018)
    z = .1715
    cuciture(margine([pala], -.045, .02)[0], vernice(tinta("#f6d8b0"), 0), z, .055, .009)
    for s in (-1, 1):
        tubi([cerchio(s * .68, .265, .065, n=24)], oro, .125, .014)
        forma([rett(.150, .085, .02)], scura, .165, .010, .006, s * .68, .195)
        lampadine([(s * .68, .195)], oro, .187, .015)
    testo("De Lucie", OLEO, 0, .010, z + .001, 1.90, vernice(tinta("#fff2dc", 1.1), .02), "rilievo", .360, .01)
    forma([rett(.200, .150, .03)], oro, .160, .030, .012, 0, -.330)
    forma([rett(.105, .030, .012)], vernice(tinta("#5a1020"), 0), .2145, .004, .002, 0, -.330)
    sotto("borse · accessori", 0, -.470, .1215, 1.36, vernice(tinta("#ffe2c0", 1.05), 0), alt=.086)


@insegna("lecce_du_paleil_au_meme")
def f():
    """Una catena di omini di carta, tutti uguali."""
    scena(tela=(3.2, 1.46))
    carte = [materiale(tinta(c), 0, .8, sporco=.03) for c in ("#f47a6a", "#ffb45a")]
    for k in range(7):
        x, m = -1.32 + .44 * k, carte[k % 2]
        testa = cerchio(x, .575, .098, n=28)[:-1]
        busto = [(x - .045, .50), (x + .045, .50), (x + .075, .440), (x + .222, .330), (x + .222, .235), (x + .090, .310), (x + .175, .02), (x - .175, .02), (x - .090, .310), (x - .222, .235), (x - .222, .330), (x - .075, .440)]
        gambe = [[(x + s * .100 - .036, .02), (x + s * .100 + .036, .02), (x + s * .100 + .036, -.24), (x + s * .100 - .036, -.24)] for s in (-1, 1)]
        forma(margine([testa, busto] + gambe, 0, .006, unione=True), m, .004 + .006 * (k % 2), .004, .0015)
        zz = .0118 + .006 * (k % 2)
        scura = vernice(tinta("#7a2a24" if k % 2 == 0 else "#8a4a10"), 0)
        for s in (-1, 1):
            pezzo(disco(x + s * .032, .590, .011), scura, zz)
        pezzo([striscia([(x + .042 * math.cos(math.radians(a)), .575 + .042 * math.sin(math.radians(a))) for a in range(210, 331, 15)], .012)[0]], scura, zz)
        pezzo(margine([[(x, .345 + .0), (x + .038, .380), (x + .055, .345), (x, .285), (x - .055, .345), (x - .038, .380)]], 0, .010), vernice(tinta("#fff6e8", 1.1), 0), zz)
        pezzo([[(x + .0015, .50), (x + .0015, .39), (x - .0015, .39), (x - .0015, .50)]], scura, zz)
    blu = materiale(tinta("#24466e"), 0, .5, tinta("#1e3b5e"), (2, 2, 2), .10)
    forma([rett(3.12, .420, .03)], blu, .030, .024, .008, 0, -.330)
    z = .0705
    testo("Du Paleil au Même", OLEO, 0, -.262, z, 2.92, vernice(tinta("#fff2d8", 1.1), .02), "rilievo", .235, .01)
    sotto("moda donna · uomo", 0, -.470, z, 1.42, vernice(tinta("#ffb45a", 1.1), 0), alt=.080)


@insegna("lecce_conat_city")
def f():
    """La città fatta con la spesa: cartoni del latte, barattoli e bottiglie con le finestre accese."""
    scena(tela=(3.2, 1.46))
    m = lambda c, l=.3: materiale(tinta(c), 0, .35, sporco=.05, lucido=l)
    luce, y0 = materiale(tinta("#ffe58a", 1.15), 0, .4, sporco=0, acceso=.5), -.150
    def su(anello, mat, z, a=.050, s=.012):
        forma(margine([anello], 0, .006), mat, z, a, s)
        return z + a + 2 * s + .001
    def scatola(x, w, h, mat, z, nx, ny, fascia_=None):
        zz = su([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h), (x - w / 2, y0 + h)], mat, z)
        if fascia_:
            pezzo([[(x - w / 2 + .008, y0 + h * .80), (x + w / 2 - .008, y0 + h * .80), (x + w / 2 - .008, y0 + h * .92), (x - w / 2 + .008, y0 + h * .92)]], fascia_, zz)
        finestre(x, y0 + h * .42, nx, ny, w / (nx + .35), h * .72 / ny, luce, zz + .001)
        return zz
    scatola(-1.36, .30, .46, m("#c8402a"), .0, 3, 4, vernice(tinta("#ffe9c0"), 0))                 # la scatola di pasta
    zz = scatola(-1.04, .30, .60, m("#f6f2e6"), .03, 3, 5)                                          # il cartone del latte
    su([(-1.19, y0 + .60), (-.89, y0 + .60), (-.98, y0 + .755), (-1.10, y0 + .755)], m("#3a86c8"), .03)
    su([(-1.10, y0 + .74), (-.98, y0 + .74), (-.98, y0 + .82), (-1.10, y0 + .82)], m("#f6f2e6"), .034)
    vetro = curva([(-.80, y0), (-.80, y0 + .42), (-.74, y0 + .56), (-.705, y0 + .66), (-.705, y0 + .80), (-.615, y0 + .80), (-.615, y0 + .66), (-.58, y0 + .56), (-.52, y0 + .42), (-.52, y0)])   # la bottiglia
    zz = su(vetro, m("#2f7a48", 1), .0)
    su([(-.715, y0 + .77), (-.605, y0 + .77), (-.605, y0 + .85), (-.715, y0 + .85)], m("#d8b04a"), .01)
    finestre(-.66, y0 + .24, 3, 4, .085, .095, luce, zz)
    for x, w, h, c, z in ((-.30, .34, .44, "#d8a020", .03), (.98, .34, .50, "#b8302a", .03)):        # i barattoli
        zz = scatola(x, w, h, m(c), z, 3, 4)
        for y in (y0 + h - .01, y0 + .015):
            forma([rett(w + .030, .040, .012)], materiale((.72, .72, .75), .7, .25, sporco=.03), z, .062, .012, x, y)
    zz = scatola(.08, .34, .72, m("#6a3a8a"), .0, 3, 6, vernice(tinta("#ffd0e8"), 0))                # i cereali
    su(curva([(.30, y0), (.29, y0 + .30), (.36, y0 + .42), (.38, y0 + .54), (.50, y0 + .54), (.52, y0 + .42), (.59, y0 + .30), (.58, y0)]), m("#f0c83a", 1), .03)      # l'olio
    finestre(.44, y0 + .18, 2, 3, .10, .09, luce, .106)
    su([(.385, y0 + .53), (.495, y0 + .53), (.495, y0 + .60), (.385, y0 + .60)], m("#2a5a2a"), .032)
    scatola(.71, .20, .62, m("#2f9ab0"), .0, 2, 5, vernice(tinta("#ffffff"), 0))
    scatola(1.36, .32, .64, m("#f0862a"), .0, 3, 5, vernice(tinta("#fff2d0"), 0))
    lampadine([(1.36, y0 + .70)], m("#d8281e"), .04, .035)
    tubi([[(1.36, y0 + .60), (1.36, y0 + .70)]], ferro(), .04, .010)
    forma([rett(3.10, .400, .03)], materiale(tinta("#16335e"), 0, .4, tinta("#122a4e"), (2, 2, 2), .06), .070, .040, .010, 0, -.345)
    z, crema = .1310, vernice(tinta("#fff6e2", 1.12), .02)
    testo("CONAT CITY", BUNGEE, 0, -.295, z, 2.56, crema, "rilievo", .225, .02)
    sotto("spesa di tutti i giorni", 0, -.485, z, 1.56, vernice(tinta("#ffd97a", 1.1), 0), alt=.085)


@insegna("lecce_vodafon")
def f():
    """Il pappagallo al telefono: ripete tutto."""
    scena(tela=(3.2, 1.46))
    verde, giallo, rosso, blu = [materiale(tinta(c), 0, .6, tinta(c2), (8, 8, 8), .03, .3) for c, c2 in (("#2fa04a", "#1f8038"), ("#f6c42a", "#e8a818"), ("#e0382a", "#c02a1e"), ("#2a6fc8", "#1c55a4"))]
    nero, bianco_ = materiale((.03, .03, .035), 0, .15, sporco=0, lucido=1), vernice(tinta("#fffaf0", 1.12), .02)
    corpo = curva([(-1.42, .30), (-1.36, .53), (-1.12, .625), (-.90, .55), (-.80, .36), (-.80, .02), (-.92, -.28), (-1.10, -.42), (-1.24, -.36), (-1.36, -.10), (-1.44, .10)])
    for k, (g, q, c) in enumerate(((246, .34, blu), (258, .36, rosso), (270, .32, giallo))):
        forma(margine(sposta(gira([curva([(0, -.05), (q * .5, -.06), (q, -.015), (q * .97, .035), (q * .5, .06), (0, .05)])], g), -1.12, -.24), 0, .004), c, .0 + .014 * k, .016, .010)
    forma([corpo], verde, .040, .050, .045)
    z = .1805
    forma([curva([(-1.40, .16), (-1.22, .20), (-1.10, .04), (-1.12, -.20), (-1.24, -.40), (-1.34, -.20), (-1.42, .02)])], blu, .150, .030, .020)      # l'ala
    for k in range(3):
        tubi([curva([(-1.36 + .05 * k, .06 - .05 * k), (-1.29 + .04 * k, -.08 - .04 * k), (-1.25 + .02 * k, -.24)], False)], giallo, .222, .008)
    forma([curva([(-1.02, .50), (-.86, .48), (-.80, .34), (-.88, .20), (-1.04, .24), (-1.10, .38)])], bianco_, z - .004, .006, .006)                   # la guancia
    lampadine([(-.985, .400)], nero, z + .010, .036)
    lampadine([(-.975, .414)], bianco_, z + .042, .010)
    forma([curva([(-.86, .46), (-.72, .42), (-.63, .28), (-.655, .14), (-.72, .20), (-.80, .24), (-.87, .28)])], nero, .150, .050, .030)               # il becco
    forma([curva([(-1.32, .54), (-1.42, .645), (-1.27, .635), (-1.22, .690), (-1.08, .64), (-1.16, .56)])], giallo, .030, .030, .015)
    osso_ = materiale(tinta("#e03a2a"), 0, .15, sporco=.03, lucido=1)                              # la cornetta
    tubi([curva([(-.74, .075), (-.60, .0), (-.575, -.15), (-.60, -.30), (-.74, -.375)], False)], osso_, .235, .048)
    for y, g in ((.070, -28), (-.370, 28)):
        forma(margine(sposta(gira([rett(.150, .185, .05)], g), -.765, y), 0, .004), osso_, .190, .050, .025)
        for k in range(5):
            p = sposta(gira([[(-.02 * (k % 2), .054 - .027 * k)]], g), -.765, y)[0][0]
            pezzo(disco(p[0], p[1], .010), nero, .2905)
    tubi([curva([(-.88, -.10), (-.76, -.105), (-.60, -.075)], False), curva([(-.88, -.19), (-.76, -.20), (-.60, -.175)], False)], materiale(tinta("#e8a030"), 0, .4, sporco=0), .300, .022)
    fumo = margine([[(x + .52, y + .16) for x, y in rett(2.02, .92, .16)], [(-.52, .32), (-.40, .14), (-.62, .20)]], 0, .010, unione=True)
    forma(margine(fumo, .022, .012), nero, .0, .030, .006)
    forma(fumo, bianco_, .030, .024, .006)
    zf = .0675
    viola = vernice(tinta("#6a1f8a"), .02)
    testo("VODAFON", TITAN, .53, .235, zf, 1.82, viola, "rilievo", .400, .02)
    sotto("telefonia · internet", .53, -.120, zf, 1.60, vernice(tinta("#2a2430"), 0), alt=.115)
    tubi([curva([(-.72, -.42), (-.66, -.505), (-.40, -.47), (-.10, -.51), (.4, -.46), (.9, -.51), (1.30, -.46), (1.50, -.50)], False)], nero, .02, .013)


@insegna("lecce_united_colors_of_benettone")
def f():
    """Un panettone con la sciarpa."""
    scena(tela=(3.2, 1.46))
    r = random.Random(8)
    pasta, carta, uva, candito = materiale(tinta("#c07a30"), 0, .6, tinta("#8a4a18"), (3, 3, 3), .06, .35, lucido=.2), [materiale(tinta(c), 0, .8, sporco=.04) for c in ("#6a3a1a", "#7a4722")], materiale(tinta("#2a1420"), 0, .3, sporco=0, lucido=.6), materiale(tinta("#f29a2a"), 0, .3, sporco=0, lucido=.6)
    cupola = curva([(-1.42, -.02), (-1.46, .20), (-1.32, .44), (-.95, .590), (-.40, .650), (.10, .640), (.60, .640), (1.05, .560), (1.36, .40), (1.46, .18), (1.42, -.02)], False)
    forma(margine([[(x * .955, y) for x, y in cupola + [(1.40, -.02), (-1.40, -.02)]]], 0, .010), pasta, .030, .060, .055)
    messi = []
    for _ in range(90):
        x, y = r.uniform(-1.30, 1.30), r.uniform(.22, .56)
        if y < .575 - .20 * x * x and all(math.hypot(x - a, y - b) > .13 for a, b in messi):
            messi.append((x, y))
            forma(sposta(gira(disco(0, 0, .042, .028), r.uniform(0, 180)), x, y), uva if len(messi) % 5 < 3 else candito, .190, .006, .008)
    n = 34
    for k in range(n):                                                                         # il pirottino a pieghe
        a, b = -1.40 + 2.80 * k / n, -1.40 + 2.80 * (k + 1) / n
        forma([[(a + .004, -.535 - (.018 if k % 2 else 0)), (b - .004, -.535 - (.018 if k % 2 else 0)), (b - .004, .075 + (.022 if k % 2 else 0)), (a + .004, .075 + (.022 if k % 2 else 0))]], carta[k % 2], .040 + .010 * (k % 2), .060, .004)
    oro = oro_dipinto()
    forma([rett(2.10, .440, .22)], vernice(tinta("#fff0d2", 1.1), .03), .150, .070, .006, .12, -.285)
    pezzo(telaio(2.02, .360, .18, .010), oro, .2330, x=.12, y=-.285)
    testo("BENETTONE", LILITA, .12, -.235, .2335, 1.76, vernice(tinta("#b01e2a"), .02), "rilievo", .225, .02)
    sotto("moda donna · uomo", .12, -.417, .2335, 1.16, vernice(tinta("#5a2c14"), 0), alt=.078)
    lana = [materiale(tinta(c), 0, .95, scuro(tinta(c), .82), (50, 50, 50), .02, .6) for c in ("#d8322a", "#f2b82a", "#2f9a5a", "#2a6fc0", "#e86aa0")]     # la sciarpa a righe
    linea = lambda x: .115 - .035 * math.cos(x * 1.1)
    for k in range(26):
        a, b = -1.44 + 2.88 * k / 26, -1.44 + 2.88 * (k + 1) / 26
        forma([[(a + .002, linea(a) - .085), (b - .002, linea(b) - .085), (b - .002, linea(b) + .085), (a + .002, linea(a) + .085)]], lana[k % 5], .165, .030, .012)
    for j, (x, g, lun) in enumerate(((-1.20, 262, .50), (-1.10, 278, .42))):                       # i capi
        for k in range(5):
            q = lun / 5
            forma(sposta(gira([[(q * k + .002, -.085), (q * (k + 1) - .002, -.085), (q * (k + 1) - .002, .085), (q * k + .002, .085)]], g), x, .08), lana[(k + 2 * j) % 5], .205 + .030 * j, .030, .012)
        for d in (-.06, -.02, .02, .06):
            p = sposta(gira([[(lun, d), (lun + .07, d * 1.2)]], g), x, .08)
            tubi(p, lana[(4 + 2 * j) % 5], .225 + .030 * j, .011)
    forma(sposta(gira([rett(.22, .24, .05)], 8), -1.14, .085), lana[0], .250, .030, .020)


@insegna("lecce_mondadoro_bookstore")
def f():
    """Un mondo tutto d'oro, con l'anello."""
    scena(tela=(3.2, 1.46))
    oro, vecchio, anello = materiale(tinta("#e8b02a"), .55, .28, tinta("#c88a14"), (3, 3, 3), .05), materiale(tinta("#a86a10"), .5, .4, sporco=.05), materiale(tinta("#5a1f6a"), 0, .3, tinta("#4a1858"), (2, 2, 2), .04, lucido=.6)
    cy, ya = .085, .020
    dietro = [cerchio(0, ya, 1.52, .520, 80)[:-1], cerchio(0, ya, 1.13, .205, 80)[:-1][::-1]]
    forma(dietro, anello, -.040, .020, .008)
    forma(disco(0, cy, .545), oro, .0, .060, .060)
    z = .1805
    terre = ([(-.42, .30), (-.20, .40), (.02, .36), (-.04, .22), (-.16, .14), (-.20, .0), (-.32, .06), (-.44, .16)], [(.14, .36), (.32, .34), (.44, .20), (.42, .02), (.28, -.04), (.20, .10), (.10, .20)], [(-.26, -.06), (-.10, -.04), (-.06, -.16), (-.18, -.24), (-.30, -.18)])
    for t_ in terre:
        forma([curva([(x * .92, y * .92 + cy) for x, y in t_])], vecchio, z - .006, .006, .006)
    davanti = [(1.52 * math.cos(math.radians(a)), ya + .520 * math.sin(math.radians(a))) for a in range(180, 361, 3)] + [(1.13 * math.cos(math.radians(a)), ya + .205 * math.sin(math.radians(a))) for a in range(360, 179, -3)]
    forma([davanti], anello, .170, .030, .010)
    zz = .2205
    for q, w in (((1.485, .492), (1.470, .480)), ((1.170, .238), (1.155, .226))):
        pezzo([[(q[0] * math.cos(math.radians(a)), ya + q[1] * math.sin(math.radians(a))) for a in range(184, 357, 3)] + [(w[0] * math.cos(math.radians(a)), ya + w[1] * math.sin(math.radians(a))) for a in range(356, 183, -3)]], oro_dipinto(), zz)
    segue = lambda x, y: (x * .985, y * (1 - .16 * (x / 1.3)**2) - .3625 * math.sqrt(max(0, 1 - (x / 1.34)**2)) + .3625)
    testo("MONDADORO", CINZEL, 0, ya - .3625, zz, 2.02, vernice(tinta("#ffe9b0", 1.15), .02), "rilievo", .205, .02, peso=900, piega=segue)
    for x, y, q in ((-1.32, .52, .070), (-.98, .62, .040), (1.24, .56, .060), (1.42, .36, .036), (.88, .64, .040), (-1.48, .30, .032)):
        forma(margine(stella(x, y, q, 5, .45), 0, .003), oro, .0, .010, .005)
    for s, t_ in ((-1, "libri"), (1, "eventi")):
        testo(t_, POPPINS, s * 1.26, -.510, .002, .60, vernice(tinta("#5a1f6a"), 0), "rilievo", .125, .03, grasso=.002, contorno=(vernice(tinta("#fff6e2", 1.1), 0), .018))


@insegna("lecce_max_go")
def f():
    """Un razzo in partenza."""
    scena(tela=(3.2, 1.36))
    bianco_, rosso, ferro_ = materiale(tinta("#f4f1ea", 1.1), 0, .2, tinta("#e2ddd2"), (2, 2, 2), .05, lucido=.8), materiale(tinta("#e03a24"), 0, .25, sporco=.03, lucido=.7), materiale((.55, .56, .60), .7, .25, sporco=.05)
    y0 = .060
    for k, (q, c) in enumerate(((1., "#ff5a1e"), (.72, "#ffa62a"), (.44, "#fff08a"))):               # la fiammata
        forma([curva([(-1.02, y0 + .20 * q), (-1.20, y0 + .23 * q), (-1.30 - .10 * q, y0 + .12 * q), (-1.26, y0 + .06 * q), (-1.24 - .32 * q, y0), (-1.26, y0 - .06 * q), (-1.30 - .10 * q, y0 - .12 * q), (-1.20, y0 - .23 * q), (-1.02, y0 - .20 * q)])], materiale(tinta(c, 1.15), 0, .5, sporco=0, acceso=.7), .0 + .024 * k, .012, .006)
    for s in (-1, 1):                                                                         # gli alettoni
        forma(margine([[(-.98, y0 + s * .22), (-.46, y0 + s * .30), (-.86, y0 + s * .585), (-1.16, y0 + s * .600), (-1.06, y0 + s * .34)][::-s]], 0, .015), rosso, .020, .040, .016)
    forma(margine([[(-1.10, y0 - .17), (-.94, y0 - .22), (-.94, y0 + .22), (-1.10, y0 + .17)]], 0, .008), ferro_, .030, .060, .014)
    corpo = curva([(-.98, y0 + .235), (-.40, y0 + .330), (.30, y0 + .335), (.86, y0 + .260), (1.24, y0 + .130), (1.52, y0 + .0), (1.24, y0 - .130), (.86, y0 - .260), (.30, y0 - .335), (-.40, y0 - .330), (-.98, y0 - .235)], False)
    forma(margine([corpo], 0, .008), bianco_, .040, .060, .050)
    z = .2005
    forma(margine([corpo], 0, .008, meno=[[(-2, -1), (.98, -1), (.98, 1), (-2, 1)]]), rosso, .046, .058, .052)
    forma(disco(.735, y0 + .010, .150), ferro_, z - .002, .012, .010)
    forma(disco(.735, y0 + .010, .112), materiale(tinta("#4ab0d8"), 0, .04, tinta("#2a7fb0"), (3, 3, 3), 0, lucido=1), z + .0305, .002, .002)
    pezzo(margine(striscia([(.735 + .078 * math.cos(math.radians(a)), y0 + .010 + .078 * math.sin(math.radians(a))) for a in range(110, 171, 10)], .022), 0, .003), vernice((1, 1, 1), 0), z + .0370)
    testo("MAX&GO.", RACING, -.205, y0 + .075, z + .001, 1.42, vernice(tinta("#1c3a7a"), .02), "rilievo", .320, .01)
    sotto("moda donna · uomo", -.20, y0 - .185, z + .001, 1.20, vernice(tinta("#c02a18"), 0), alt=.088)
    for x in (-.90, .575):
        su, giu = da_a(corpo, x)[1], da_a(corpo, x)[0]
        for k in range(9):
            lampadine([(x, giu + .06 + (su - giu - .12) * k / 8)], ferro_, z - .004, .009)
    for x, y, q in ((-.10, .54, .045), (.62, .50, .032), (1.20, .44, .050), (.25, -.44, .036), (.95, -.42, .045), (1.40, -.30, .030)):
        forma(margine(stella(x, y, q, 5, .45), 0, .002), materiale(tinta("#ffcf3a"), 0, .4, sporco=0), .0, .008, .004)


@insegna("lecce_tum")
def f():
    """Il tamburo: tum, tum, tum."""
    scena(tela=(3.2, 1.46))
    rosso, crema, faggio, ott = materiale(tinta("#c8241e"), 0, .15, tinta("#a81a16"), (2, 2, 2), .04, lucido=1), materiale(tinta("#fbf2dc", 1.1), 0, .6, tinta("#eee0c0"), (2, 2, 2), .05), legno(tinta("#e2b070"), tinta("#c88c48"), .06), ottone(.04)
    w, y0, y1 = .80, -.330, .270
    fianco = [(-w, y1)] + [(w * math.cos(math.radians(a)), y0 - .100 + .16 * (math.sin(math.radians(a)) + 0)) for a in range(180, 361, 6)] + [(w, y1)]
    forma([fianco], rosso, .0, .080, .030)
    for a, b in ((y1 + .02, .040), ):
        forma([cerchio(0, a, w + .050, .175, 70)[:-1]], ott, .060, .080, .014)
        forma([cerchio(0, a + .010, w - .010, .135, 70)[:-1]], crema, .1485, .020, .010)
    giu = lambda x: y0 - .100 - .16 * math.sqrt(max(0, 1 - (x / w)**2))
    bordo = [(x, giu(x) + .035) for x in [w * math.cos(math.radians(a)) * 1.02 for a in range(180, 361, 6)]]
    tubi([bordo], ott, .130, .034)
    sotto_ = lambda x: y1 + .02 - .175 * math.sqrt(max(0, 1 - (x / (w + .05))**2))
    n = 8                                                                                      # le corde a zig zag, solo ai lati del nome
    pts = [(-w * .97 + 2 * w * .97 * k / (2 * n), 0) for k in range(2 * n + 1)]
    zig = [(x, (sotto_(x) - .01) if k % 2 else giu(x) + .05) for k, (x, _) in enumerate(pts)]
    tubi([zig], crema, .148, .011)
    zf = .1600
    forma([rett(1.16, .390, .06)], crema, zf, .012, .008, 0, -.120)
    testo("TUM", TITAN, 0, -.118, zf + .0290, 1.00, vernice(tinta("#1f3f8a"), .02), "rilievo", .310, .04)
    for s in (-1, 1):                                                                         # le bacchette
        a, b = (s * .62, .690), (s * -.10, .330)
        tubi([[a, b]], faggio, .200 + .02 * (s + 1), .026, fine=.7)
        lampadine([b], faggio, .205 + .02 * (s + 1), .046)
        for x, al, y in ((s * 1.10, .200, .0), (s * 1.40, .130, .16)):                          # il suono che si allontana
            testo("tum", TITAN, x, y, .002, .50, vernice(tinta("#1f3f8a"), .02), "rilievo", al, .03, contorno=(vernice(tinta("#fff6e2", 1.1), 0), .016), gradi=-s * 12)
        for q in (.20, .27):
            tubi([[(s * .98 + s * q * math.cos(math.radians(a_)), .36 + q * math.sin(math.radians(a_))) for a_ in range(-30, 41, 10)]], ott, .02, .010)
    for s_, t_ in ((-1, "telefonia"), (1, "internet")):
        testo(t_, POPPINS, s_ * 1.22, -.440, .002, .58, vernice(tinta("#a81a16"), 0), "rilievo", .095 if t_ == "telefonia" else .083, .03, grasso=.002, contorno=(vernice(tinta("#fff6e2", 1.1), 0), .016))


@insegna("lecce_sommy_bono")
def f():
    """Il microfono di un cantante degli anni Sessanta."""
    scena(tela=(3.2, 1.30))
    cromo, nero, rete = materiale((.74, .74, .78), .75, .16, (.60, .60, .64), (2, 2, 2), .03), materiale((.05, .05, .06), 0, .25, sporco=.04, lucido=.7), materiale((.40, .41, .45), .5, .35, sporco=.04)
    y0, cx = .080, -1.10
    forma(disco(cx, y0, .420), rete, .0, .060, .070)
    z = .2005
    griglia = []                                                                              # la retina
    for k in range(-6, 7):
        d = .062 * k
        h = math.sqrt(max(0, .350**2 - d * d))
        for g in (45, 135):
            griglia.append(sposta(gira([[(-h, d), (h, d)]], g), cx, y0)[0])
    tubi(griglia, cromo, z, .010)
    tubi([cerchio(cx, y0, .372, n=60)], cromo, z - .020, .026)
    forma(margine([[(-.80, y0 - .335), (-.66, y0 - .345), (-.66, y0 + .345), (-.80, y0 + .335)]], 0, .012), cromo, .050, .110, .025)
    corpo = margine([[(-.67, y0 - .300), (1.24, y0 - .215), (1.30, y0 - .15), (1.30, y0 + .15), (1.24, y0 + .215), (-.67, y0 + .300)]], 0, .020)
    forma(corpo, nero, .040, .060, .050)
    zc = .2005
    testo("SOMMY BONO", RIGHTEOUS, .285, y0 + .055, zc + .001, 1.72, vernice(tinta("#ffd23a", 1.12), .02), "rilievo", .270, .02, piega=lambda x, y: (x, y * (1 - .13 * x)))
    sotto("moda donna · uomo", .285, y0 - .150, zc + .001, 1.20, vernice(tinta("#f2f0ea", 1.1), 0), alt=.084)
    forma([rett(.090, .250, .02)], cromo, .040, .080, .020, 1.33, y0)
    tubi([curva([(1.36, y0), (1.48, y0 - .02), (1.545, y0 - .16), (1.44, y0 - .36), (1.10, y0 - .465), (.60, y0 - .43), (.20, y0 - .49), (-.30, y0 - .44), (-.70, y0 - .53), (-1.10, y0 - .50), (-1.44, y0 - .56)], False)], nero, .020, .022)
    nota = [vernice(tinta(c), .02) for c in ("#d8322a", "#1f6fa8", "#d8322a")]
    for k, (x, y, g, q) in enumerate(((-.42, .520, 8, 1.), (.40, .520, -10, .85), (1.16, .485, 10, .9))):       # le note
        m_ = lambda a: sposta(gira([[(px * q, py * q) for px, py in b] for b in a], g), x, y)
        forma(margine(m_([cerchio(-.075, -.075, .040, .030, 16)[:-1], cerchio(.055, -.055, .040, .030, 16)[:-1], [(-.047, -.075), (-.035, -.075), (-.035, .075), (-.047, .075)], [(.083, -.055), (.095, -.055), (.095, .095), (.083, .095)], [(-.047, .045), (.095, .065), (.095, .105), (-.047, .085)]]), 0, .003, unione=True), nota[k], .0, .014, .005)


@insegna("lecce_clai")
def f():
    """Il cartone del latte, coricato."""
    scena(tela=(3.2, 1.36))
    bianco_, blu, nero, latte = materiale(tinta("#fbf9f2", 1.12), 0, .35, tinta("#eeeadc"), (2, 2, 2), .05, lucido=.4), materiale(tinta("#1f6fc0"), 0, .35, sporco=.04, lucido=.4), vernice(tinta("#26262c"), .02), materiale(tinta("#ffffff", 1.2), 0, .15, sporco=0, lucido=1)
    y0, h = .110, .420
    corpo = [(-1.50, y0 - h), (.72, y0 - h), (.72, y0 + h), (-1.50, y0 + h)]
    forma(margine([[(-1.50, y0 + h - .01), (.72, y0 + h - .01), (.78, y0 + h + .085), (-1.42, y0 + h + .085)]], 0, .006), blu, .0, .050, .008)      # il fianco di sopra
    forma(margine([corpo], 0, .010), bianco_, .040, .060, .014)
    z = .1285
    tetto = [(.72, y0 - h), (1.16, y0 - .23), (1.16, y0 + .23), (.72, y0 + h)]
    forma(margine([tetto], 0, .010), blu, .036, .060, .014)
    forma(margine([[(1.13, y0 - .25), (1.34, y0 - .25), (1.34, y0 + .25), (1.13, y0 + .25)]], 0, .010), bianco_, .050, .060, .012)
    pezzo([[(1.20, y0 - .24), (1.212, y0 - .24), (1.212, y0 + .24), (1.20, y0 + .24)]], vernice(tinta("#a8b4c0"), 0), .1345)
    forma(disco(.93, y0 + .015, .130), materiale(tinta("#d8281e"), 0, .2, sporco=.02, lucido=.8), .1250, .050, .016)
    tubi([[(.93 + .118 * math.cos(math.radians(a)), y0 + .015 + .118 * math.sin(math.radians(a))), (.93 + .128 * math.cos(math.radians(a)), y0 + .015 + .128 * math.sin(math.radians(a)))] for a in range(0, 360, 24)], materiale(tinta("#a81a14"), 0, .3, sporco=0), .190, .008)
    dentro_ = lambda a: margine(a, 0, .010, meno=margine(a, 0, .001, meno=margine([corpo], -.012, .006)))
    for m_ in ([(-1.50, .42), (-1.30, .53), (-1.10, .56), (-1.06, .42), (-1.22, .36), (-1.36, .26), (-1.52, .28)], [(.42, .58), (.58, .56), (.74, .50), (.74, .30), (.60, .34), (.46, .44)], [(-1.52, -.22), (-1.36, -.12), (-1.24, -.18), (-1.26, -.32), (-1.52, -.36)], [(.44, -.32), (.52, -.16), (.66, -.12), (.76, -.18), (.76, -.34)]):
        pezzo(dentro_([curva(m_)]), nero, z)                                                   # le macchie della mucca
    testo("CLAI", TITAN, -.38, y0 + .055, z + .001, 1.54, blu, "gonfia", .450, .05)
    sotto("spesa di tutti i giorni", -.38, y0 - .290, z + .001, 1.50, nero, alt=.095)
    forma([curva([(-1.40, -.450), (-.80, -.420), (-.10, -.440), (.60, -.405), (1.20, -.425), (1.48, -.470), (1.30, -.535), (.50, -.520), (-.40, -.540), (-1.20, -.530)])], latte, -.02, .020, .025)
    for x, y, q in ((1.50, -.30, .036), (1.42, -.38, .024), (-1.50, -.42, .030)):
        lampadine([(x, y)], latte, .02, q)


@insegna("lecce_rucgo")
def f():
    """Il bruco con gli occhiali: una lettera per anello."""
    scena(tela=(3.2, 1.40))
    verdi = [materiale(tinta(c), 0, .45, tinta(c2), (5, 5, 5), .03, .1, lucido=.3) for c, c2 in (("#7ac03a", "#68ae2c"), ("#5aa62e", "#4c9626"))]
    scuro_, giallo, nero, bianco_ = materiale(tinta("#2f6a24"), 0, .5, sporco=.03), materiale(tinta("#ffd23a"), 0, .4, sporco=.02), materiale((.03, .03, .035), 0, .15, sporco=0, lucido=1), vernice((1, 1, .97), 0)
    foglia = curva([(-1.52, -.505), (-1.10, -.375), (-.30, -.345), (.60, -.350), (1.20, -.390), (1.54, -.470), (1.20, -.545), (.40, -.565), (-.50, -.565), (-1.20, -.555)])
    forma([foglia], scuro_, .0, .024, .012)
    sotto("occhiali · lenti", .05, -.455, .0495, 1.30, vernice(tinta("#fff6c8", 1.1), 0), alt=.095)
    for i, c in enumerate("RUCGO"):
        x, y = -.500 + .425 * i, .050 + (.105 if i % 2 == 0 else .0)
        for d in (-.10, .10):                                                                   # le zampette
            forma(disco(x + d, y - .315, .058, .075), giallo, .060, .020, .020)
        forma(disco(x, y, .310 - .006 * i), verdi[i % 2], .075 + .020 * (i % 2), .050, .055)
        z = .2360 + .020 * (i % 2)
        lettera(c, TITAN, x, y, z, .330, bianco_, "rilievo", .36, (-5, 4, -3, 5, -4)[i], contorno=(scuro_, .018))
    forma(margine([[(1.44, .10), (1.545, .29), (1.36, .22)]], 0, .012), giallo, .060, .020, .010)      # la codina
    hx, hy = -1.15, .165
    for s in (-1, 1):
        tubi([curva([(hx + s * .10, hy + .30), (hx + s * .16, hy + .42), (hx + s * .26, hy + .46)], False)], scuro_, .10, .016)
        lampadine([(hx + s * .27, hy + .465)], giallo, .10, .040)
    forma(disco(hx, hy, .385, .365), verdi[0], .120, .060, .060)
    z = .3010
    for s in (-1, 1):                                                                         # gli occhiali
        forma([cerchio(hx + s * .175, hy + .055, .165, n=40)[:-1], cerchio(hx + s * .175, hy + .055, .122, n=40)[:-1][::-1]], materiale(tinta("#d8281e"), 0, .2, sporco=0, lucido=.8), z, .024, .008)
        pezzo(disco(hx + s * .175, hy + .055, .124), bianco_, z + .002)
        lampadine([(hx + s * .175 + .030, hy + .045)], nero, z + .006, .048)
        lampadine([(hx + s * .175 + .046, hy + .066)], bianco_, z + .050, .013)
    tubi([curva([(hx - .025, hy + .075), (hx, hy + .090), (hx + .025, hy + .075)], False)], materiale(tinta("#d8281e"), 0, .2, sporco=0), z + .020, .014)
    tubi([curva([(hx - .13, hy - .165), (hx, hy - .225), (hx + .13, hy - .165)], False)], scuro_, z, .013)
    for s in (-1, 1):
        pezzo(disco(hx + s * .235, hy - .150, .045, .032), vernice(tinta("#ff9a8a"), 0), z)


@insegna("lecce_golosita_del_salentu")
def f():
    """Il tagliere, con tutto quello che ci va sopra."""
    scena(tela=(3.2, 1.40))
    olivo, scuro_ = legno(tinta("#d8a262"), tinta("#b47a3a"), .06), legno(tinta("#8a5626"), tinta("#6e4018"), .05)
    y0 = .02
    asse = curva([(-1.46, y0 - .42), (-1.52, y0), (-1.46, y0 + .42), (-1.20, y0 + .53), (-.3, y0 + .55), (.6, y0 + .53), (.94, y0 + .44), (1.06, y0 + .19), (1.20, y0 + .125), (1.42, y0 + .145), (1.55, y0 + .05), (1.55, y0 - .05), (1.42, y0 - .145), (1.20, y0 - .125), (1.06, y0 - .19), (.94, y0 - .44), (.6, y0 - .53), (-.3, y0 - .55), (-1.20, y0 - .53)])
    foro = cerchio(1.42, y0, .060, n=28)[:-1][::-1]
    forma([asse, foro], scuro_, .0, .030, .010)
    forma(margine([asse], -.022, .010, meno=[cerchio(1.42, y0, .080, n=28)[:-1]]), olivo, .040, .024, .012)
    z = .0885
    tubi([curva([(1.44, y0 + .02), (1.50, y0 + .16), (1.42, y0 + .30), (1.36, y0 + .16), (1.40, y0 + .02)])], materiale(tinta("#d8c8a0"), 0, .9, sporco=.03), .070, .012)
    testo("Golosità", LOBSTER, -.26, y0 + .115, z, 1.60, vernice(tinta("#7a1e14"), .02), "rilievo", .400, .01, contorno=(vernice(tinta("#fff2cc", 1.1), 0), .018))
    testo("del Salentu", LOBSTER, -.26, y0 - .205, z, 1.06, vernice(tinta("#7a1e14"), .02), "rilievo", .215, .02, contorno=(vernice(tinta("#fff2cc", 1.1), 0), .014))
    salame, grasso_, pelle = materiale(tinta("#b8362c"), 0, .5, tinta("#a02a22"), (6, 6, 6), .02, lucido=.3), vernice(tinta("#f6d8c8"), 0), materiale(tinta("#7a2018"), 0, .5, sporco=.02)
    r = random.Random(12)
    for k, (x, y) in enumerate(((-1.28, .26), (-1.21, .06), (-1.29, -.14), (-1.20, -.33))):         # il salame a fette
        x, y, zz = x, y + y0, z - .004 + .016 * k
        forma(disco(x, y, .150), pelle, zz, .008, .004)
        forma(disco(x, y, .134), salame, zz + .0165, .002, .002)
        for _ in range(9):
            a, q = r.uniform(0, 2 * math.pi), .105 * math.sqrt(r.random())
            pezzo(disco(x + q * math.cos(a), y + q * math.sin(a), r.uniform(.010, .018)), grasso_, zz + .0230)
    cacio = materiale(tinta("#ffdf8a", 1.08), 0, .5, tinta("#f8cf6a"), (3, 3, 3), .02, lucido=.2)
    forma(margine([[(.62, y0 + .16), (1.00, y0 + .17), (.84, y0 + .47)]], 0, .012), cacio, z - .004, .060, .014)     # il formaggio
    for x, y, q in ((.78, .25, .022), (.87, .33, .028), (.89, .22, .016)):
        pezzo(disco(x, y + y0, q), materiale(tinta("#e0a83a"), 0, .6, sporco=0), z + .0850)
    oliva, nocciolo = materiale(tinta("#6a8a2a"), 0, .15, tinta("#56761e"), (5, 5, 5), .0, lucido=1), materiale(tinta("#4a1e3a"), 0, .15, sporco=0, lucido=1)
    for k, (x, y) in enumerate(((.64, -.30), (.74, -.21), (.80, -.35), (.90, -.26), (.70, -.42), (.55, -.40))):
        forma(sposta(gira(disco(0, 0, .058, .045), 40 * k), x, y + y0), nocciolo if k % 3 == 1 else oliva, z - .004 + .003 * (k % 3), .022, .024)
    for x, y, g in ((-.80, .42, 20), (-.58, .44, -15), (.22, .42, 30), (.42, .40, -20)):             # i taralli
        anello = sposta(gira([curva([(.0, .062), (.075, .035), (.085, -.02), (.03, -.055), (-.03, -.055), (-.085, -.02), (-.075, .035)])], g), x, y + y0)[0]
        tubi([anello + [anello[0]]], materiale(tinta("#e0a050"), 0, .5, tinta("#c8843a"), (9, 9, 9), .02, .2), z + .014, .024)


@insegna("lecce_rebirth34")
def f():
    """La farfalla appena uscita dal bozzolo."""
    scena(tela=(3.2, 1.46))
    nero, arancio, luce_, punti = materiale(tinta("#2a1a2e"), 0, .4, sporco=.03, lucido=.3), materiale(tinta("#f2762a"), 0, .4, tinta("#e85a24"), (3, 3, 3), .03, lucido=.3), materiale(tinta("#ffc23a"), 0, .4, sporco=.02), vernice(tinta("#fff6e2", 1.12), 0)
    su = curva([(.04, .10), (.30, .42), (.72, .655), (1.20, .690), (1.50, .56), (1.53, .32), (1.36, .08), (1.00, -.06), (.50, -.06), (.04, .02)])
    giu = curva([(.04, .04), (.45, -.02), (.92, -.10), (1.16, -.26), (1.12, -.48), (.86, -.60), (.52, -.52), (.24, -.30), (.05, -.08)])
    for s in (-1, 1):
        m_ = lambda a: gira([a], 0, s < 0)
        for a, z, col in ((giu, .0, arancio), (su, .040, arancio)):
            forma(margine(m_(a), 0, .006), nero, z, .024, .010)
            zz = z + .0450
            dentro_ = margine(m_(a), -.070, .012)
            forma(dentro_, col, zz, .004, .004)
        for t_ in ([(.22, .16), (.62, .44), (.98, .54), (.70, .22)], [(.80, .14), (1.12, .50), (1.36, .42), (1.18, .12)]):         # le macchie chiare
            pezzo(margine(m_(curva(t_)), 0, .006), luce_, .0975)
        for t_ in ([(.24, -.16), (.56, -.42), (.70, -.40), (.52, -.14)], [(.64, -.18), (.80, -.46), (.98, -.42), (.92, -.22)]):
            pezzo(margine(m_(curva(t_)), 0, .006), luce_, .0575)
        for a, z, passo in ((su, .0650, .115), (giu, .0250, .105)):                              # i puntini bianchi sul bordo
            for x, y in lungo(margine(m_(a), -.036, .010)[0], passo):
                if abs(x) > .75 or (z < .05 and abs(x) > .45 and y < -.35):
                    pezzo(disco(x, y, .017), punti, z + .0205)
        tubi([curva([(s * .03, .36), (s * .10, .56), (s * .26, .690)], False)], nero, .11, .011)
        lampadine([(s * .265, .692)], nero, .11, .024)
    forma([curva([(0, .42), (.060, .34), (.055, .12), (.050, -.20), (0, -.50), (-.050, -.20), (-.055, .12), (-.060, .34)])], nero, .110, .030, .025)
    testo("REBIRTH34", RIGHTEOUS, 0, .115, .1915, 2.36, vernice(tinta("#fffaf0", 1.15), .02), "rilievo", .330, .02, contorno=(vernice(tinta("#2a1a2e"), 0), .034))
    forma([rett(1.36, .165, .082)], nero, .172, .024, .008, 0, -.250)
    sotto("moda · accessori", 0, -.250, .2125, 1.16, vernice(tinta("#ffd87a", 1.12), 0), alt=.098)


@insegna("lecce_san_carrino")
def f():
    """San Carlino: il carlino, con l'aureola e le ali."""
    scena(tela=(3.2, 1.46))
    pelo, muso, nero, oro, piuma = materiale(tinta("#ecc890", 1.05), 0, .8, tinta("#e0b878"), (30, 30, 30), .03, .3), materiale(tinta("#4a3a34"), 0, .8, sporco=.02, rilievo=.2), materiale((.02, .02, .022), 0, .12, sporco=0, lucido=1), materiale(tinta("#ffc83a"), .4, .25, sporco=0, acceso=.1), [materiale(tinta(c, 1.12), 0, .8, sporco=.02) for c in ("#ffffff", "#f0eef4")]
    piega_ = vernice(tinta("#b88a50"), .02)
    tubi([curva([(1.34, .16), (1.50, .28), (1.46, .44), (1.32, .44), (1.32, .32), (1.41, .32)], False)], pelo, .080, .060, fine=.7)
    for x, z in ((1.16, .0), (.72, .0), (-.62, .0)):
        forma([curva([(x - .13, -.10), (x + .13, -.10), (x + .11, -.40), (x + .13, -.545), (x - .17, -.545), (x - .11, -.40)])], materiale(tinta("#d8ae70"), 0, .8, sporco=.03), z, .040, .025)
    corpo = curva([(-.98, .30), (-.40, .345), (.30, .325), (.90, .345), (1.30, .27), (1.42, .02), (1.32, -.24), (.90, -.335), (.20, -.325), (-.50, -.335), (-.96, -.26)])
    forma([corpo], pelo, .050, .060, .065)
    z = .2405
    for k, (g, q) in enumerate(((62, .40), (44, .46), (26, .46))):                                # le ali
        for s, dx in ((1, .44), (-1, -.02)):
            forma(margine(sposta(gira([curva([(0, -.045), (q * .5, -.075), (q * .95, -.03), (q, .02), (q * .6, .06), (0, .045)])], g if s > 0 else 180 - g), dx + .02, .27), 0, .004), piuma[k % 2], .010 + .014 * k, .014, .010)
    testo("San Carlino", LOBSTER, .24, .055, z + .001, 1.62, vernice(tinta("#8a2a1a"), .02), "rilievo", .370, .01, contorno=(vernice(tinta("#fff4d8", 1.12), 0), .016))
    sotto("pizze · rustici · cucina", .24, -.205, z + .001, 1.36, vernice(tinta("#5a3216"), 0), alt=.082)
    hx, hy = -1.08, .085
    for s in (-1, 1):                                                                         # la testa
        forma([curva([(hx + s * .20, hy + .30), (hx + s * .36, hy + .31), (hx + s * .455, hy + .16), (hx + s * .42, hy + .02), (hx + s * .33, hy + .13)][::s])], muso, .245, .020, .016)
    forma([curva([(hx, hy + .37), (hx + .24, hy + .33), (hx + .38, hy + .13), (hx + .37, hy - .15), (hx + .22, hy - .33), (hx, hy - .37), (hx - .22, hy - .33), (hx - .37, hy - .15), (hx - .38, hy + .13), (hx - .24, hy + .33)])], pelo, .140, .060, .050)
    zt = .3010
    forma([curva([(hx, hy + .06), (hx + .12, hy + .02), (hx + .23, hy - .09), (hx + .20, hy - .24), (hx, hy - .29), (hx - .20, hy - .24), (hx - .23, hy - .09), (hx - .12, hy + .02)])], muso, zt - .004, .014, .022)
    for s in (-1, 1):
        lampadine([(hx + s * .185, hy + .085)], vernice((1, 1, .97), 0), zt - .012, .075)
        lampadine([(hx + s * .180, hy + .085)], nero, zt + .010, .062)
        lampadine([(hx + s * .160, hy + .110)], vernice((1, 1, 1), 0), zt + .068, .013)
        tubi([curva([(hx, hy - .085), (hx + s * .03, hy - .15), (hx + s * .12, hy - .155)], False)], nero, zt + .054, .010)
        tubi([curva([(hx + s * .02, hy + .235), (hx + s * .10, hy + .265), (hx + s * .20, hy + .225)], False)], piega_, zt, .010)
    tubi([curva([(hx - .09, hy + .165), (hx, hy + .190), (hx + .09, hy + .165)], False)], piega_, zt, .010)
    forma(disco(hx, hy - .055, .058, .040), nero, zt + .050, .010, .012)
    forma([curva([(hx - .045, hy - .175), (hx + .045, hy - .175), (hx + .040, hy - .285), (hx, hy - .315), (hx - .040, hy - .285)])], materiale(tinta("#f0808a"), 0, .3, sporco=0, lucido=.6), zt + .046, .008, .008)
    tubi([[(hx + .250 * math.cos(math.radians(a)), .600 + .070 * math.sin(math.radians(a))) for a in range(0, 361, 12)]], oro, .260, .024)
    for k, x in enumerate((-1.26, -.93)):                                                       # le zampe davanti
        forma([curva([(x - .10, -.30), (x + .10, -.30), (x + .115, -.44), (x + .150, -.545), (x - .150, -.545), (x - .115, -.44)])], pelo, .110, .050, .035)
        for d in (-.05, .05):
            tubi([[(x + d, -.475), (x + d, -.545)]], piega_, .228, .008)


@insegna("lecce_fuscinoi")
def f():
    """«Fusci fusci», corri corri: la lepre."""
    scena(tela=(3.2, 1.36))
    pelo, chiaro, scuro_, nero = materiale(tinta("#b07a44"), 0, .85, tinta("#9a6632"), (24, 24, 24), .04, .4), materiale(tinta("#f4e4c8", 1.1), 0, .9, sporco=.02), materiale(tinta("#7e5026"), 0, .85, sporco=.03, rilievo=.3), materiale((.02, .02, .02), 0, .12, sporco=0, lucido=1)
    for k, (g, dy) in enumerate(((206, -.10), (196, -.02))):                                       # le zampe di dietro, tese
        forma(margine(sposta(gira([curva([(0, -.09), (.22, -.085), (.48, -.045), (.60, -.055), (.62, .015), (.46, .035), (.22, .09), (0, .11)])], g), -.86, -.06 + dy), 0, .006), (scuro_, pelo)[k], .0 + .030 * k, .030, .020)
    for k, (g, x) in enumerate(((-34, .66), (-18, .74))):                                         # quelle davanti
        forma(margine(sposta(gira([curva([(0, -.075), (.28, -.050), (.56, -.045), (.66, -.03), (.65, .03), (.54, .035), (.28, .05), (0, .08)])], g), x, -.16), 0, .006), (scuro_, pelo)[k], .0 + .030 * k, .030, .020)
    lampadine([(-1.17, .15)], chiaro, .06, .085)
    corpo = curva([(-1.14, .02), (-1.02, .24), (-.70, .330), (-.20, .300), (.30, .300), (.74, .360), (.98, .32), (1.02, .06), (.86, -.18), (.40, -.300), (-.20, -.310), (-.74, -.300), (-1.04, -.20)])
    forma([corpo], pelo, .060, .060, .060)
    z = .2405
    for k, (g, m) in enumerate(((166, scuro_), (172, pelo))):                                      # le orecchie, all'indietro
        a = curva([(0, -.055), (.30, -.085), (.56, -.035), (.62, .01), (.52, .05), (.28, .075), (0, .055)])
        forma(margine(sposta(gira([a], g), 1.10, .46 - .02 * k), 0, .006), m, .100 + .040 * k, .020, .014)
        if k:
            forma(margine(sposta(gira([[(x * .78 + .06, y * .5) for x, y in a]], g), 1.10, .44), 0, .006), vernice(tinta("#f0b8a0"), 0), .190, .002, .002)
    forma([curva([(.90, .30), (1.02, .48), (1.24, .520), (1.44, .40), (1.545, .26), (1.50, .165), (1.32, .115), (1.08, .10)])], pelo, .130, .060, .045)
    zt = .2805
    lampadine([(1.255, .375)], vernice((1, 1, .97), 0), zt - .010, .050)
    lampadine([(1.272, .377)], nero, zt + .014, .034)
    pezzo(disco(1.520, .262, .020, .024), nero, zt - .020)
    lampadine([(1.525, .262)], nero, zt - .050, .034)
    tubi([curva([(1.49, .200), (1.42, .180), (1.36, .195)], False)], scuro_, zt - .004, .008)
    for dy in (-.05, .0, .05):
        tubi([[(1.44, .255 + dy * .3), (1.26, .235 + dy * 1.3)]], chiaro, zt + .006, .005)
    testo("Fusci Fusci", RACING, -.09, .045, z + .001, 1.62, vernice(tinta("#fff6e0", 1.12), .02), "rilievo", .300, .02, contorno=(vernice(tinta("#4a2a10"), 0), .016))
    sotto("pizze · rustici · cucina", -.10, -.180, z + .001, 1.30, vernice(tinta("#ffe2a0", 1.1), 0), alt=.080)
    polvere = materiale(tinta("#f2ead6", 1.1), 0, .95, tinta("#e2d6bc"), (6, 6, 6), .02, .3)
    for x, y, q in ((-1.46, -.46, .070), (-1.32, -.49, .085), (-1.17, -.47, .060), (-1.50, -.34, .036)):
        forma(disco(x, y, q), polvere, .080 + .01 * (q > .08), .020, .030)
    for y, a, b in ((.40, -1.50, -1.02), (.52, -1.36, -.72), (.26, -1.56, -1.26)):
        forma(striscia([(a + (b - a) * t / 8, y) for t in range(9)], .026), vernice(tinta("#d8502a"), 0), .0, .008, .003)
    forma([curva([(-1.54, -.560), (-.6, -.545), (.4, -.548), (1.54, -.560), (1.50, -.600), (0, -.606), (-1.50, -.600)])], materiale(tinta("#8a9a3a"), 0, .9, sporco=.05, rilievo=.4), .0, .020, .010)


@insegna("lecce_branc_du_nil")
def f():
    """Un sarcofago del Nilo, coricato."""
    scena(tela=(3.2, 1.30))
    oro, blu, pelle, nero, rosso = materiale(tinta("#eab03a"), .5, .3, tinta("#d29626"), (3, 3, 3), .05), materiale(tinta("#1f4f9a"), 0, .3, sporco=.04, lucido=.4), materiale(tinta("#f0c060"), .3, .35, sporco=.03), vernice((.03, .03, .03), 0), materiale(tinta("#b8321e"), 0, .35, sporco=.04)
    y0 = .02
    cassa_ = curva([(-1.52, y0), (-1.46, y0 + .28), (-1.18, y0 + .40), (-.92, y0 + .43), (-.62, y0 + .56), (-.20, y0 + .555), (.50, y0 + .44), (1.10, y0 + .32), (1.24, y0 + .40), (1.42, y0 + .42), (1.51, y0 + .25), (1.51, y0 - .25), (1.42, y0 - .42), (1.24, y0 - .40), (1.10, y0 - .32), (.50, y0 - .44), (-.20, y0 - .555), (-.62, y0 - .56), (-.92, y0 - .43), (-1.18, y0 - .40), (-1.46, y0 - .28)])
    forma([cassa_], oro, .0, .060, .050)
    z = .1605
    dentro = margine([cassa_], -.045, .010)
    def fetta(a, b, m, zz=z):
        resto = margine(dentro, 0, .001, meno=[[(a, -2), (b, -2), (b, 2), (a, 2)]])
        pezzo(margine(dentro, 0, .002, meno=resto), m, zz)
    for k in range(4):                                                                        # le fasce sul petto e ai piedi
        fetta(-.545 + .062 * k, -.505 + .062 * k, (blu, rosso)[k % 2])
        fetta(1.05 + .062 * k, 1.09 + .062 * k, (blu, rosso)[k % 2])
    m_ = lambda a: [[(-1.02 - y, y0 + x) for x, y in r] for r in a]                                # la testa e disegnata dritta e poi coricata a sinistra
    nemes = m_([curva([(0, .43), (.22, .39), (.335, .22), (.36, -.02), (.40, -.36), (.19, -.38), (.17, -.20), (-.17, -.20), (-.19, -.38), (-.40, -.36), (-.36, -.02), (-.335, .22), (-.22, .39)])])
    forma(margine(nemes, 0, .006), blu, .150, .024, .014)
    zn = .2025
    for k in range(-5, 7):
        riga = m_([[(-.5, .055 * k * 1.15), (.5, .055 * k * 1.15), (.5, .055 * k * 1.15 + .026), (-.5, .055 * k * 1.15 + .026)]])[0]
        resto = margine(nemes, -.012, .001, meno=[riga])
        pezzo(margine(nemes, -.012, .002, meno=resto), oro, zn)
    forma(m_([curva([(0, .26), (.15, .235), (.215, .08), (.185, -.10), (.08, -.215), (0, -.235), (-.08, -.215), (-.185, -.10), (-.215, .08), (-.15, .235)])]), pelle, .206, .024, .030)
    zf = .2905
    for s in (-1, 1):
        pezzo(m_([curva([(s * .035, .055), (s * .095, .090), (s * .165, .055), (s * .095, .030)][::s])]), vernice((1, 1, .97), 0), zf)
        pezzo(m_(disco(s * .095, .058, .024)), nero, zf + .0008)
        tubi(m_([curva([(s * .030, .052), (s * .095, .096), (s * .170, .056), (s * .225, .062)], False)]), nero, zf, .009)
        tubi(m_([curva([(s * .030, .052), (s * .095, .026), (s * .170, .056)], False)]), nero, zf, .007)
        tubi(m_([curva([(s * .030, .135), (s * .095, .160), (s * .175, .130)], False)]), nero, zf, .010)
    tubi(m_([curva([(-.030, -.045), (0, -.065), (.030, -.045)], False)]), vernice(tinta("#b8842a"), 0), zf, .009)
    forma(m_([curva([(-.060, -.125), (0, -.110), (.060, -.125), (0, -.160)])]), rosso, zf - .002, .003, .003)
    forma(margine(m_([[(-.030, -.225), (.030, -.225), (.042, -.40), (-.042, -.40)]]), 0, .010), blu, .240, .030, .014)          # la barba
    testo("BRANC DU NIL", CINZEL, .385, y0 + .070, z, 1.28, vernice(tinta("#173a78"), .02), "rilievo", .230, .02, peso=900, grasso=.003)
    sotto("moda donna · uomo", .385, y0 - .130, z, 1.12, vernice(tinta("#8a1e10"), 0), alt=.080)
    for x in (-.04, .20, .44, .68):                                                            # i segni: onda, sole, foglia
        k = round((x + .04) / .24)
        yy = y0 + (.330 - .11 * max(0, x))
        if k % 2:
            pezzo(disco(x, yy, .036), rosso, z)
        else:
            tubi([[(x - .07 + .0233 * j, yy + (.018 if j % 2 else -.018)) for j in range(7)]], blu, z + .002, .008)
        yy = y0 - (.330 - .11 * max(0, x))
        if k % 2 == 0:
            pezzo(disco(x, yy, .036), rosso, z)
        else:
            tubi([[(x - .07 + .0233 * j, yy + (.018 if j % 2 else -.018)) for j in range(7)]], blu, z + .002, .008)


@insegna("lecce_wycon_cosmedics")
def f():
    """Il mascara, col suo scovolino."""
    scena(tela=(3.2, 1.30))
    fucsia, oro, nero, seta = materiale(tinta("#c81e6a"), 0, .15, tinta("#b0185c"), (2, 2, 2), .03, lucido=1), materiale(tinta("#f0c060"), .55, .22, sporco=.03), materiale((.035, .03, .04), 0, .45, sporco=.02), vernice(tinta("#fff4ea", 1.12), .02)
    y0 = .190
    forma([[(x - .48, y + y0) for x, y in rett(1.94, .620, .10)]], fucsia, .0, .070, .070)
    z = .2105
    forma([[(x + .565, y + y0) for x, y in rett(.150, .650, .03)]], oro, .0, .080, .070)
    for x in (.655, .700):
        tubi([[(x, y0 - .19), (x, y0 + .19)]], oro, .100, .022)
    forma([[(x + .67, y + y0) for x, y in rett(.12, .380, .02)]], oro, .020, .060, .030)
    tubi([[(.70, y0), (1.02, y0)]], nero, .100, .030)
    r = random.Random(4)
    setole = []
    for k in range(100):                                                                      # lo scovolino
        x = .99 + .540 * k / 99
        q = .215 * min(1, .45 + k / 22, 1.18 - (k / 99)**4 * .75)
        for s in (-1, 1):
            setole.append([(x, y0), (x + s * .012, y0 + s * q * r.uniform(.96, 1.04))])
    tubi(setole, nero, .100, .006, fine=.7)
    testo("WICOM", RIGHTEOUS, -.48, y0 + .065, z, 1.68, seta, "rilievo", .300, .06)
    testo("COSMETICS", POPPINS, -.48, y0 - .180, z, 1.24, vernice(tinta("#ffd890", 1.1), .02), "rilievo", .100, .16, grasso=.003)
    for c0 in (-1.12, 1.12):                                                                  # due occhi chiusi, tutti ciglia
        arco_ = [(c0 + .34 * math.cos(math.radians(a)), -.285 + .150 * math.sin(math.radians(a))) for a in range(200, 341, 10)]
        tubi([arco_], nero, .010, .017)
        for a in range(205, 340, 19):
            p = (c0 + .34 * math.cos(math.radians(a)), -.285 + .150 * math.sin(math.radians(a)))
            tubi([curva([p, (p[0] + .055 * math.cos(math.radians(a)), p[1] - .055), (p[0] + .16 * math.cos(math.radians(a)), p[1] - .085)], False)], nero, .010, .012, fine=.3)
    testo("cosmesi · profumi", POPPINS, 0, -.405, .002, 1.34, vernice(tinta("#a0165a"), 0), "rilievo", .115, .03, grasso=.002, contorno=(vernice(tinta("#fff6e8", 1.1), 0), .016))


@insegna("lecce_301mila")
def f():
    """Il contachilometri di un'auto che ne ha viste tante."""
    scena(tela=(3.2, 1.36))
    cromo, nero, vetro, bianco_, rosso = materiale((.74, .74, .78), .75, .16, sporco=.04), materiale(tinta("#24262c"), 0, .5, sporco=.03), materiale(tinta("#1a1c22"), 0, .3, sporco=.02), vernice(tinta("#fff8e8", 1.12), .02), materiale(tinta("#f0402a"), 0, .3, sporco=0, acceso=.2)
    y0 = .080
    quadro = curva([(-1.54, y0), (-1.46, y0 + .40), (-1.10, y0 + .555), (-.5, y0 + .54), (0, y0 + .52), (.5, y0 + .54), (1.10, y0 + .555), (1.46, y0 + .40), (1.54, y0), (1.46, y0 - .40), (1.10, y0 - .555), (.5, y0 - .54), (0, y0 - .52), (-.5, y0 - .54), (-1.10, y0 - .555), (-1.46, y0 - .40)])
    forma([quadro], cromo, .0, .040, .020)
    forma(margine([quadro], -.035, .010), nero, .060, .020, .008)
    z = .0965
    for s, scritte in ((-1, ("0", "5", "10")), (1, ("vuoto", "", "pieno"))):                       # i due orologi: giri e fame
        cx, cy = s * 1.10, y0 + .015
        forma([cerchio(cx, cy, .375, n=60)[:-1], cerchio(cx, cy, .335, n=60)[:-1][::-1]], cromo, z - .004, .024, .010)
        forma(disco(cx, cy, .338), vetro, z - .004, .004, .002)
        for k in range(11):
            a = math.radians(210 - 24 * k)
            pezzo(margine([[(cx + q * math.cos(a) - w * math.sin(a), cy + q * math.sin(a) + w * math.cos(a)) for q, w in ((.255, .008), (.255, -.008), (.312, -.008), (.312, .008))]], 0, .001), rosso if (k > 8 and s < 0) or (k < 2 and s > 0) else bianco_, z + .0045)
        if s < 0:
            for t_, a in zip(scritte, (210, 90, -30)):
                testo(t_, OSWALD, cx + .190 * math.cos(math.radians(a)), cy + .190 * math.sin(math.radians(a)), z + .0045, .12, bianco_, alt=.066)
        else:
            testo("fame", POPPINS, cx + .02, cy - .225, z + .0045, .30, bianco_, alt=.060)
            sotto("0", cx - .130, cy - .150, z + .0045, .1, rosso, alt=.066)
            sotto("1", cx + .170, cy - .10, z + .0045, .1, bianco_, alt=.066)
        g = 150 if s < 0 else 188                                                              # la lancetta; quella della fame e una forchetta
        if s < 0:
            forma(margine(sposta(gira([[(-.07, -.016), (.265, -.004), (.265, .004), (-.07, .016)]], g - 60), cx, cy), 0, .002), rosso, z + .030, .008, .003)
        else:
            fo = [(-.08, -.012), (.12, -.012), (.15, -.045), (.27, -.045), (.27, -.027), (.18, -.022), (.18, -.010), (.27, -.009), (.27, .009), (.18, .010), (.18, .022), (.27, .027), (.27, .045), (.15, .045), (.12, .012), (-.08, .012)]
            forma(margine(sposta(gira([fo], g), cx, cy), 0, .002), rosso, z + .030, .008, .003)
        forma(disco(cx, cy, .048), cromo, z + .046, .010, .010)
    forma([rett(1.300, .560, .05), rett(1.215, .475, .03)[::-1]], cromo, z - .004, .040, .012, 0, y0 + .075)
    forma([rett(1.225, .485, .03)], vetro, z - .004, .004, .002, 0, y0 + .075)
    rullo = [materiale(tinta(c), 0, .4, sporco=.03) for c in ("#f6f1e2", "#ece6d4")]
    inchiostro = vernice(tinta("#1c1c20"), .02)
    zr = z + .0045
    larghi = [(-.455, .270, "3"), (-.165, .270, "0"), (.125, .270, "1")]
    for k, (x, w, c) in enumerate(larghi):                                                       # i rulli coi numeri
        forma([rett(w, .455, .012)], rullo[0], zr, .012, .006, x, y0 + .075)
        testo(c, OSWALD, x, y0 + .075, zr + .0245, .20, inchiostro, alt=.330, grasso=.006)
        for y in (y0 + .280, y0 - .130):
            pezzo([[(x - w / 2 + .01, y - .010), (x + w / 2 - .01, y - .010), (x + w / 2 - .01, y + .010), (x - w / 2 + .01, y + .010)]], vernice(tinta("#b8b2a0"), 0), zr + .0243)
    forma([rett(.330, .455, .012)], rosso, zr, .012, .006, .435, y0 + .075)
    testo("mila", FREDOKA, .435, y0 + .080, zr + .0245, .285, bianco_, "dipinta", alt=.150)
    sotto("cucina salentina", 0, y0 - .345, z, 1.06, vernice(tinta("#ffd86a", 1.12), 0), alt=.095)
    lampadine([(-.60, y0 + .430), (.60, y0 + .430)], materiale(tinta("#4ad86a"), 0, .2, sporco=0, acceso=.5), z, .026)
    sotto("km", 0, y0 + .430, z, .2, bianco_, alt=.066)


@insegna("lecce_tezenys")
def f():
    """La racchetta da tennis."""
    scena(tela=(3.2, 1.40))
    telaio_, bianco_, corda, cuoio, palla = materiale(tinta("#d8384a"), 0, .2, tinta("#c42a3c"), (2, 2, 2), .03, lucido=.9), materiale(tinta("#fbf6ec", 1.12), 0, .3, sporco=.02), vernice(tinta("#efe9da", 1.1), 0), [materiale(tinta(c), 0, .8, sporco=.04) for c in ("#2a3a5a", "#223050")], materiale(tinta("#d8f03a", 1.05), 0, .9, tinta("#c4de2a"), (30, 30, 30), .0, .5)
    cx, cy, rx, ry = -.58, .090, .960, .585
    corde = []
    for k in range(-13, 14):
        x = cx + .066 * k
        h = (ry - .03) * math.sqrt(max(0, 1 - ((x - cx) / (rx - .03))**2))
        corde.append([(x, cy - h), (x, cy + h)])
    for k in range(-8, 9):
        y = cy + .066 * k
        h = (rx - .03) * math.sqrt(max(0, 1 - ((y - cy) / (ry - .03))**2))
        corde.append([(cx - h, y), (cx + h, y)])
    tubi(corde, corda, .040, .007)
    for s in (-1, 1):                                                                         # il cuore della racchetta
        tubi([curva([(cx + rx * .86, cy + s * ry * .50), (.46, cy + s * .160), (.72, cy + s * .035)], False)], telaio_, .050, .042)
    forma([cerchio(cx, cy, rx, ry, 90)[:-1], cerchio(cx, cy, rx - .075, ry - .075, 90)[:-1][::-1]], telaio_, .010, .050, .022)
    pezzo([cerchio(cx, cy, rx - .028, ry - .028, 90)[:-1], cerchio(cx, cy, rx - .046, ry - .046, 90)[:-1][::-1]], bianco_, .1045)
    forma([[(x + .80, y + cy) for x, y in rett(.24, .120, .03)]], telaio_, .020, .050, .020)
    n = 11
    for k in range(n):                                                                        # il manico, con la fascetta girata
        x = .90 + .60 * k / n
        forma([[(x, cy - .078), (x + .60 / n + .016, cy - .078), (x + .60 / n + .040, cy + .078), (x + .024, cy + .078)]], cuoio[k % 2], .010 + .004 * (k % 2), .060, .016)
    forma([[(x + 1.545, y + cy) for x, y in rett(.050, .190, .02)]], cuoio[1], .000, .070, .016)
    testo("TEZENYS", TITAN, cx, cy + .010, .0800, 1.60, vernice(tinta("#1f3a7a"), .02), "scatola", .340, .02, contorno=(bianco_, .036))
    bx, by = 1.12, .440
    forma(disco(bx, by, .175), palla, .020, .040, .060)
    for s in (-1, 1):
        tubi([[(bx + s * .29 + .20 * math.cos(math.radians(a)) * -s, by + .20 * math.sin(math.radians(a))) for a in range(-44, 45, 8)]], bianco_, .172, .011)
    for k, y in enumerate((.60, .50, .40)):
        forma(striscia([(.50 + .05 * abs(k - 1) + .30 * t / 8, y) for t in range(9)], .022), vernice(tinta("#d8384a"), 0), .0, .008, .003)
    forma([rett(1.16, .175, .087)], cuoio[0], .010, .024, .008, .94, -.350)
    sotto("moda donna · uomo", .94, -.350, .0505, 1.00, vernice(tinta("#fff6e2", 1.1), 0), alt=.092)


@insegna("lecce_habaianas")
def f():
    """L'ananas, sdraiato a prendere il sole."""
    scena(tela=(3.2, 1.40))
    buccia, riga, verdi = materiale(tinta("#f2a82a"), 0, .5, tinta("#e2901a"), (4, 4, 4), .04, .3, lucido=.2), materiale(tinta("#a8621a"), 0, .6, sporco=.03), [materiale(tinta(c), 0, .45, tinta(c2), (4, 4, 4), .03, lucido=.2) for c, c2 in (("#3a8f3a", "#2f7e30"), ("#5aaa42", "#4c9a36"))]
    cx, cy, rx, ry = .36, .070, 1.16, .530
    for k, (g, q) in enumerate(((128, .62), (232, .62), (146, .80), (214, .80), (163, .90), (197, .90), (180, .82))):       # il ciuffo
        a = curva([(0, -.075), (q * .35, -.095), (q * .75, -.045), (q, 0), (q * .75, .045), (q * .35, .095), (0, .075)])
        forma(margine(sposta(gira([a], g), -.66, cy), 0, .008), verdi[k % 2], .010 + .013 * k, .016, .010)
    corpo = [(cx + rx * math.copysign(abs(math.cos(t))**.86, math.cos(t)), cy + ry * math.copysign(abs(math.sin(t))**.92, math.sin(t))) for t in (2 * math.pi * k / 90 for k in range(90))]
    forma(margine([corpo], 0, .004), buccia, .060, .060, .070)
    z = .2605
    linee = []
    for s in (-1, 1):                                                                         # la buccia a rombi
        for k in range(-13, 14):
            pts = [(cx + .175 * k + s * .30 * t / 20, cy + ry * t / 20) for t in range(-20, 21)]
            pts = [(x, y) for x, y in pts if ((x - cx) / (rx - .070))**2 + ((y - cy) / (ry - .065))**2 < 1]
            if len(pts) > 3:
                linee.append(pts)
    tubi(linee, riga, z - .004, .010)
    testo("Habaianas", PACIFICO, cx - .02, cy + .055, z + .012, 1.80, vernice(tinta("#fffaf0", 1.15), .02), "rilievo", .420, .01, contorno=(vernice(tinta("#6a3410"), 0), .034))
    forma([rett(.96, .150, .075)], materiale(tinta("#6a3410"), 0, .5, sporco=.02), z - .002, .014, .006, cx, cy - .285)
    sotto("scarpe · borse", cx, cy - .285, z + .0250, .80, vernice(tinta("#ffe2a0", 1.1), 0), alt=.086)


@insegna("lecce_64_osteria_contemporanea")
def f():
    """Sessantaquattro, come le caselle della scacchiera: e i pezzi sono apparecchiati."""
    scena(tela=(3.2, 1.46))
    noce, avorio, ebano, bordo_ = legno(tinta("#6e3a1a"), tinta("#54290e"), .06), materiale(tinta("#f4e8cc", 1.08), 0, .3, tinta("#e8d8b4"), (3, 3, 3), .04, lucido=.5), materiale(tinta("#2c2420"), 0, .25, sporco=.04, lucido=.5), legno(tinta("#a8662e"), tinta("#8a4e1e"), .05)
    def persp(u, v):
        """u 0-16 lungo la scacchiera, v 0-2 in profondità."""
        y = -.115 + .170 * (v / 2)**.85
        return ((u - 8) * (.186 - .017 * v / 2), y)
    forma(margine([[(-1.555, -.135), (1.555, -.135), (1.435, .080), (-1.435, .080)]], 0, .006), bordo_, .0, .030, .010)
    for i in range(16):
        for j in range(2):
            a, b, c, d = persp(i, j), persp(i + 1, j), persp(i + 1, j + 1), persp(i, j + 1)
            pezzo([[a, b, c, d]], (avorio, ebano)[(i + j) % 2], .0505)
    forma([rett(3.10, .440, .03)], noce, .040, .050, .012, 0, -.345)
    z = .1150
    testo("OSTERIA CONTEMPORANEA", RIGHTEOUS, 0, -.290, z, 2.76, vernice(tinta("#ffe6b0", 1.12), .02), "rilievo", .190, .02)
    sotto("cucina salentina", 0, -.480, z, 1.20, vernice(tinta("#f0b85a", 1.1), 0), alt=.084)
    testo("64", ALFA, 0, .345, .060, 1.10, materiale(tinta("#d8402a"), 0, .25, tinta("#c03020"), (2, 2, 2), .02, lucido=.6), "scatola", .600, .02, contorno=(ebano, .024))
    def pezzo_(x, y, meta, m, zz):
        forma(margine([[(x + a, y + b) for a, b in meta] + [(x - a, y + b) for a, b in reversed(meta)]], 0, .005), m, zz, .040, .022)
    torre = [(.125, 0), (.125, .045), (.080, .080), (.070, .290), (.105, .320), (.105, .420), (.060, .420), (.060, .385), (.028, .385), (.028, .420)]
    re = [(.135, 0), (.135, .045), (.080, .090), (.052, .330), (.095, .355), (.055, .385), (.090, .520), (.018, .545), (.018, .575), (.050, .575), (.050, .605), (.018, .605), (.018, .645)]
    donna = [(.130, 0), (.130, .045), (.078, .090), (.050, .310), (.090, .335), (.052, .360), (.100, .500), (.052, .470), (.022, .525)]
    pedone = [(.105, 0), (.105, .040), (.060, .075), (.034, .190), (.070, .215), (.040, .235), (.075, .290), (.050, .350), (.0, .372)]
    bott = [(.095, 0), (.100, .02), (.100, .30), (.075, .375), (.036, .420), (.034, .560), (.042, .565), (.042, .600)]
    y1 = -.045
    pezzo_(-1.36, y1, torre, avorio, .060)
    pezzo_(-.725, y1, re, avorio, .060)
    pezzo_(-1.075, y1 - .015, bott, materiale(tinta("#2f6a3a"), 0, .06, sporco=.02, lucido=1), .066)
    forma([rett(.170, .150, .004)], avorio, .148, .004, .002, -1.075, y1 + .155)
    pezzo_(.725, y1, donna, ebano, .060)
    pezzo_(1.37, y1, torre, ebano, .060)
    cavallo = curva([(-.11, 0), (.12, 0), (.105, .09), (.085, .22), (.075, .36), (.01, .455), (-.05, .470), (-.045, .43), (-.11, .37), (-.165, .29), (-.150, .235), (-.10, .235), (-.045, .275), (-.03, .22), (-.085, .11)])
    forma(margine(sposta([cavallo], 1.055, y1 - .008), 0, .006), ebano, .066, .040, .022)
    lampadine([(1.030, y1 + .345)], avorio, .146, .014)
    for x, m in ((-.47, avorio), (.47, ebano)):
        pezzo_(x, y1 - .045, pedone, m, .100)


@insegna("lecce_fasdweb")
def f():
    """La ragnatela più veloce del Salento, col ragno in scarpe da ginnastica."""
    scena(tela=(3.2, 1.46))
    filo, corpo_, scarpa, bianco_, nero = materiale(tinta("#5a6478"), .2, .4, sporco=.02), materiale(tinta("#3a2a4a"), 0, .8, tinta("#2e203c"), (20, 20, 20), .02, .5), materiale(tinta("#e8382a"), 0, .3, sporco=.02, lucido=.5), vernice(tinta("#fffaf0", 1.15), .02), materiale((.02, .02, .02), 0, .12, sporco=0, lucido=1)
    cx, cy = -.24, .085
    angoli = [8, 32, 58, 90, 122, 148, 172, 196, 222, 250, 280, 312, 340]
    q = lambda a: min(1.34 / max(1e-6, abs(math.cos(math.radians(a)))), .62 / max(1e-6, abs(math.sin(math.radians(a)))), 1.32)
    tubi([[(cx, cy), (cx + q(a) * math.cos(math.radians(a)), cy + q(a) * math.sin(math.radians(a)))] for a in angoli], filo, .020, .012)
    giri = []
    for k in range(1, 7):
        f_ = k / 6.6
        pts = []
        for i, a in enumerate(angoli + [angoli[0] + 360]):
            b = a % 360
            p = (cx + q(b) * f_ * math.cos(math.radians(b)), cy + q(b) * f_ * math.sin(math.radians(b)))
            if pts:
                m = ((pts[-1][0] + p[0]) / 2, (pts[-1][1] + p[1]) / 2)
                pts.append((m[0] + (cx - m[0]) * .07, m[1] + (cy - m[1]) * .07))
            pts.append(p)
        giri.append(pts)
    tubi(giri, filo, .024, .008)
    testo("FASDWEB", BUNGEE, cx - .02, cy + .030, .060, 2.06, materiale(tinta("#ffb81e"), 0, .3, tinta("#f2a010"), (2, 2, 2), .02, lucido=.4), "scatola", .350, .02, contorno=(vernice(tinta("#2a1e38"), 0), .036))
    rx, ry = 1.20, .070                                                                       # il ragno, a cavallo dell'ultima lettera
    for s in (-1, 1):
        for k, (a1, a2) in enumerate(((60, 20), (28, -28), (-6, -58), (-34, -84))):
            g = (rx + s * (.17 + .15 * math.cos(math.radians(a1))), ry + .20 * math.sin(math.radians(a1)) + .13)
            p = (max(-9, min(1.52, rx + s * (.29 + .02 * k * (1 if k < 3 else -2)))), ry - .10 - .135 * k + .10)
            if s > 0:
                g, p = (min(1.50, g[0]), g[1]), (min(1.50, p[0]), p[1])
            tubi([curva([(rx + s * .10, ry + .03 - .03 * k), g, p], False)], corpo_, .190, .020)
            forma(margine([curva([(p[0] - .045, p[1] + .035), (p[0] + .02, p[1] + .040), (p[0] + s * .065, p[1] - .005), (p[0] + s * .060, p[1] - .040), (p[0] - s * .050, p[1] - .040)])], 0, .004), scarpa, .200 + .004 * k, .024, .012)
    forma(disco(rx, ry + .05, .215, .230), corpo_, .200, .050, .055)
    zt = .3605
    for s in (-1, 1):
        lampadine([(rx + s * .080, ry + .125)], vernice((1, 1, .98), 0), zt - .010, .062)
        lampadine([(rx + s * .066, ry + .120)], nero, zt + .034, .030)
    tubi([curva([(rx - .085, ry + .005), (rx, ry - .045), (rx + .085, ry + .005)], False)], bianco_, zt, .012)
    tubi([[(rx, ry + .27), (rx, .715)]], filo, .20, .008)
    forma([rett(1.66, .180, .09)], vernice(tinta("#2a1e38"), .03), .060, .024, .008, cx, -.300)
    sotto("telefonia · internet", cx, -.300, .1005, 1.42, vernice(tinta("#ffe6b0", 1.12), 0), alt=.105)


@insegna("lecce_a_rona_l_osteria")
def f():
    """Il naso che segue il profumo fino alla pentola."""
    scena(tela=(3.2, 1.40))
    pelle, baffo, rame, fumo = materiale(tinta("#eaa884", 1.05), 0, .55, tinta("#e09470"), (4, 4, 4), .02, lucido=.2), materiale(tinta("#3a2418"), 0, .7, tinta("#2c1a10"), (3, 14, 3), .02, .5), materiale(tinta("#d8804a"), .5, .28, tinta("#c06a38"), (3, 3, 3), .05), materiale(tinta("#fff8e6", 1.12), 0, .8, tinta("#f0e6cc"), (3, 3, 3), .03)
    sbuffi = [(-.97, -.095, .055), (-.88, -.02, .105), (-.72, .10, .170), (-.70, -.06, .160), (-.45, .150, .200), (-.42, -.09, .180), (-.15, .165, .215), (-.12, -.11, .190), (.16, .160, .215), (.18, -.11, .190),
              (.46, .165, .210), (.48, -.09, .180), (.74, .150, .200), (.78, -.05, .170), (1.00, .06, .190), (1.10, -.12, .160), (1.18, .22, .150), (1.32, .36, .105), (1.42, .475, .072), (1.48, .565, .045)]
    scia = margine([disco(x, y, q)[0] for x, y, q in sbuffi], 0, .012, unione=True)               # il vapore, a sbuffi
    forma(margine(scia, .016, .010), materiale(tinta("#d8c8a8"), 0, .8, sporco=.03), .0, .020, .010)
    forma(scia, fumo, .030, .020, .010)
    z = .0725
    testo("Aroma d'Osteria", LOBSTER, .06, .085, z, 1.76, vernice(tinta("#9a2a14"), .02), "rilievo", .290, .01)
    sotto("cucina salentina", .06, -.135, z, 1.02, vernice(tinta("#7a4a1a"), 0), alt=.080)
    naso = curva([(-1.40, .620), (-1.24, .600), (-1.17, .40), (-1.07, .18), (-.93, -.02), (-.88, -.16), (-.95, -.285), (-1.08, -.305), (-1.18, -.27), (-1.26, -.325), (-1.42, -.325), (-1.52, -.21), (-1.51, .0), (-1.49, .30), (-1.47, .52)])
    forma([naso], pelle, .080, .070, .060)
    zn = .2705
    forma([curva([(-1.14, -.215), (-1.06, -.175), (-.98, -.205), (-1.03, -.260), (-1.11, -.265)])], vernice(tinta("#7a3422"), 0), zn - .004, .002, .002)
    tubi([curva([(-1.28, -.05), (-1.375, -.09), (-1.40, -.19), (-1.33, -.27)], False)], materiale(tinta("#c47a58"), 0, .6, sporco=0), zn - .006, .016)
    for k, (g, q) in enumerate(((8, .52), (-172, .30))):
        m_ = curva([(0, -.05), (q * .45, -.095), (q * .85, -.045), (q, .055), (q * .78, .030), (q * .40, .045), (0, .06)]) if k == 0 else gira([curva([(0, -.05), (q * .45, -.095), (q * .85, -.045), (q, .055), (q * .78, .030), (q * .40, .045), (0, .06)])], 0, True)[0]
        forma(margine(sposta([m_], -1.21, -.430), 0, .006), baffo, .180 + .006 * k, .040, .030)
    px, py = 1.12, -.385                                                                      # la pentola
    forma(margine([curva([(px - .33, py + .16), (px - .34, py - .06), (px - .25, py - .20), (px, py - .225), (px + .25, py - .20), (px + .34, py - .06), (px + .33, py + .16)], False)], 0, .012), rame, .090, .060, .040)
    forma([[(px + a, py + .165 + b) for a, b in rett(.760, .070, .03)]], rame, .100, .080, .020)
    for s in (-1, 1):
        tubi([curva([(px + s * .33, py + .06), (px + s * .43, py + .075), (px + s * .43, py - .035), (px + s * .32, py - .03)], False)], ferro(), .13, .022)


@insegna("lecce_vestobazzo")
def f():
    """Il cappello da giullare, coi campanelli d'oro."""
    scena(tela=(3.2, 1.46))
    viola, giallo, verde, rosso = [materiale(tinta(c), 0, .75, tinta(c2), (5, 5, 5), .04, .15) for c, c2 in (("#7a2a9a", "#6a2088"), ("#ffc22a", "#f2b01a"), ("#1f9a6a", "#18865a"), ("#e0344a", "#cc283c"))]
    oro = materiale(tinta("#f2b832"), .55, .22, tinta("#dca020"), (3, 3, 3), .03)
    corni = [([(-.20, -.10), (-.52, .30), (-.90, .46), (-1.26, .38), (-1.45, .10), (-1.30, .08), (-1.12, .14), (-1.02, .04), (-1.10, -.10)], viola, .0, (-1.42, .015)),
             ([(.20, -.10), (.52, .30), (.90, .46), (1.26, .38), (1.45, .10), (1.30, .08), (1.12, .14), (1.02, .04), (1.10, -.10)][::-1], rosso, .012, (1.42, .015)),
             ([(-.98, -.10), (-.86, .20), (-.66, .46), (-.36, .620), (-.04, .600), (-.16, .46), (-.10, .20), (.10, -.10)], giallo, .030, (.020, .560)),
             ([(.98, -.10), (.86, .16), (.72, .36), (.60, .52), (.66, .640), (.40, .54), (.16, .34), (.0, .12), (-.10, -.10)], verde, .058, (.690, .620))]
    for a, m, z, (bx, by) in corni:
        forma(margine([curva(a, False)], 0, .010), m, z, .050, .040)
        lampadine([(bx, by)], oro, z + .100, .078)
        tubi([[(bx - .045, by - .030), (bx + .045, by - .030)]], vernice(tinta("#6a4408"), 0), z + .168, .009)
    n = 13                                                                                   # il colletto a punte
    for k in range(n):
        x = -1.38 + 2.76 * k / (n - 1)
        m = (viola, giallo, rosso, verde)[k % 4]
        forma(margine([[(x - .125, -.44), (x, -.625), (x + .125, -.44)]], 0, .010), m, .090 + .010 * (k % 2), .024, .012)
        lampadine([(x, -.640)], oro, .125, .030)
    onda = lambda x: -.265 + .030 * math.cos(x * 1.05)
    passi = [-1.46 + 2.92 * k / 30 for k in range(31)]
    fascia_ = [(x, onda(x) - .215) for x in passi] + [(x, onda(x) + .215) for x in reversed(passi)]
    forma(margine([fascia_], 0, .030), oro, .150, .030, .016)
    forma(margine([fascia_], -.026, .020), materiale(tinta("#4a1470"), 0, .5, sporco=.03), .214, .004, .003)
    z = .2245
    arco_ = lambda x, y: (x, y + .030 * math.cos(x * 1.05) - .030)
    testo("VESTOBAZZO", BUNGEE, 0, -.190, z, 2.50, vernice(tinta("#ffd84a", 1.12), .02), "rilievo", .215, .02, piega=arco_)
    sotto("oro · argento", 0, -.370, z, 1.00, vernice(tinta("#ffeec8", 1.1), 0), alt=.082)


@insegna("lecce_primatonna")
def f():
    """La scarpetta da ballo, coi nastri al vento."""
    scena(tela=(3.2, 1.40))
    raso, dentro_, nastro, suola = materiale(tinta("#f2a8b8", 1.05), 0, .28, tinta("#ea98aa"), (2, 6, 2), .02, lucido=.6), materiale(tinta("#c86a80"), 0, .7, sporco=.03), [materiale(tinta(c), 0, .3, sporco=.02, lucido=.5) for c in ("#f7c0cc", "#e88ca2")], materiale(tinta("#d8b48a"), 0, .8, sporco=.05)
    for k, (pts, w) in enumerate((([(-1.05, .02), (-1.20, .34), (-.98, .600), (-.60, .520), (-.62, .30), (-.90, .30), (-.80, .500), (-.30, .610), (.20, .460), (.62, .400), (1.00, .540), (1.46, .560)], .095), ([(-.92, .02), (-1.10, .20), (-1.38, .32), (-1.46, .54), (-1.26, .640), (-1.16, .46), (-1.40, .22), (-1.54, .04)], .085))):
        linea = curva(pts, False)
        bordo = []
        for s in (1, -1):
            lato = []
            for i, (x, y) in enumerate(linea):
                a, b = linea[max(0, i - 1)], linea[min(len(linea) - 1, i + 1)]
                q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
                lato.append((x - s * (b[1] - a[1]) / q * w / 2, y + s * (b[0] - a[0]) / q * w / 2))
            bordo.append(lato)
        for i in range(len(linea) - 1):                                                       # a pezzetti: il nastro passa sopra se stesso
            pezzo([[bordo[0][i], bordo[1][i], bordo[1][i + 1], bordo[0][i + 1]]], nastro[(k + (1 if 9 < i % 28 < 19 else 0)) % 2], .010 + .0012 * i + .002 * k)
    forma([curva([(-1.30, .10), (-.90, .13), (-.40, .15), (.10, .25), (-.10, .02), (-.80, -.04), (-1.22, .0)])], dentro_, .060, .020, .010)
    scarpa = curva([(-1.36, .12), (-1.44, -.10), (-1.40, -.32), (-1.14, -.42), (-.40, -.41), (.40, -.43), (1.06, -.43), (1.44, -.35), (1.535, -.20), (1.48, -.04), (1.22, .10), (.84, .19), (.42, .245), (.14, .275), (-.10, .15), (-.50, .055), (-.92, .035), (-1.20, .08)])
    forma([scarpa], raso, .080, .060, .060)
    z = .2605
    forma(margine([curva([(-1.32, -.40), (-.80, -.445), (.20, -.460), (1.02, -.465), (1.38, -.41), (1.02, -.440), (.20, -.432), (-.80, -.415)])], 0, .005), suola, .070, .050, .004)
    punta = [(1.02, -.6), (1.10, -.30), (1.04, .0), (1.16, .5), (2, .5), (2, -.6)]
    resto = margine([scarpa], -.012, .001, meno=[punta])
    pezzo(margine([scarpa], -.012, .003, meno=resto), materiale(tinta("#e88ca2"), 0, .3, sporco=.02, lucido=.5), z)
    testo("Prima Ballerina", PLAYBALL, -.13, -.120, z + .001, 2.10, vernice(tinta("#8a1e40"), .02), "rilievo", .350, .02, grasso=.005)
    sotto("scarpe · borse", -.13, -.320, z + .001, .96, vernice(tinta("#6a2a40"), 0), alt=.080)
    forma([curva([(.14, .215), (.24, .270), (.34, .230), (.24, .180)])], nastro[1], .272, .012, .010)      # il fiocchetto
    for s in (-1, 1):
        forma(margine(sposta(gira([curva([(0, 0), (.09, .050), (.13, .0), (.09, -.045)])], 90 - 82 * s), .24, .225), 0, .003), nastro[0], .262, .012, .008)


@insegna("lecce_alcot")
def f():
    """Un ramo di cotone: una lettera per batuffolo."""
    scena(tela=(3.2, 1.36))
    ramo, cotone, guscio, foglia = legno(tinta("#7a5230"), tinta("#5e3c20"), .08), materiale(tinta("#fffdf6", 1.18), 0, 1., tinta("#f2eee2"), (14, 14, 14), .0, .7), materiale(tinta("#8a5e34"), 0, .8, sporco=.05, rilievo=.3), [materiale(tinta(c), 0, .5, tinta(c2), (5, 5, 5), .03) for c, c2 in (("#4f8f3e", "#407c32"), ("#6aaa4a", "#5a983e"))]
    fusto = curva([(-1.54, -.30), (-1.10, -.235), (-.50, -.270), (.10, -.225), (.70, -.265), (1.20, -.215), (1.54, -.260)], False)
    tubi([fusto], ramo, .030, .034, fine=.6)
    posti = [(-1.20, .14), (-.60, .19), (.0, .12), (.60, .20), (1.20, .15)]
    for x, g, k in ((-.90, 60, 0), (-.30, 118, 1), (.30, 62, 0), (.92, 115, 1), (-1.40, 215, 1), (1.24, -28, 0), (-.62, 250, 0), (.62, 288, 1)):
        a = curva([(0, -.02), (.12, -.085), (.26, -.055), (.36, 0), (.26, .055), (.12, .085), (0, .02)])
        q = .62 if 180 < g < 300 else .95
        yy = -.250
        forma(margine(sposta(gira([[(px * q, py * q) for px, py in a]], g), x, yy), 0, .004), foglia[k], .008 + .004 * k, .010, .010)
        tubi(sposta(gira([[(.03, 0), (.30 * q, 0)]], g), x, yy), vernice(tinta("#a8d08a"), 0), .044, .006)
    for i, (c, (x, y)) in enumerate(zip("ALCOT", posti)):
        tubi([[(x, -.24), (x, y - .20)]], ramo, .040, .024)
        for g in (200, 235, 270, 305, 340):                                                    # il guscio aperto
            forma(margine(sposta(gira([curva([(0, -.05), (.20, -.075), (.38, 0), (.20, .075), (0, .05)])], g), x, y), 0, .006), guscio, .050 + .002 * (g % 3), .020, .014)
        for k, (dx, dy, q) in enumerate(((-.13, .11, .175), (.14, .12, .170), (-.14, -.09, .170), (.14, -.08, .175), (0, .02, .205))):
            forma(disco(x + dx, y + dy, q), cotone, .078 + .006 * k, .030, .060)
        lettera(c, TITAN, x, y + .012, .2560, .300, vernice(tinta("#2a5a9a"), .02), "rilievo", .32, (-5, 4, -3, 5, -4)[i])
    forma([rett(1.50, .175, .087)], vernice(tinta("#2a5a9a"), .03), .060, .024, .008, 0, -.470)
    sotto("moda donna · uomo", 0, -.470, .1005, 1.26, vernice(tinta("#fffaf0", 1.12), 0), alt=.100)


@insegna("lecce_yamamai")
def f():
    """La montagna con la neve in cima e il sole rosso dietro."""
    scena(tela=(3.2, 1.10))
    blu, neve, rosso, nuvole = materiale(tinta("#2a5a8a"), 0, .5, tinta("#20486f"), (3, 3, 3), .04), materiale(tinta("#fffdf8", 1.15), 0, .6, sporco=.02), materiale(tinta("#e03a2a"), 0, .4, sporco=.02, lucido=.3), [materiale(tinta(c), 0, .5, sporco=.03) for c in ("#fff4e0", "#f6c8b0")]
    forma(disco(.98, .100, .345), rosso, .0, .030, .020)
    meta = [(.20, .440), (.26, .400), (.44, .260), (.70, .080), (1.02, -.100), (1.34, -.230), (1.56, -.300)]
    fianco = curva(meta, False)
    monte = [(-x, y) for x, y in reversed(fianco)] + [(-.08, .415), (.02, .440), (.10, .418)] + fianco + [(1.56, -.410), (-1.56, -.410)]
    monte = margine([monte[::-1]], 0, .008)
    forma(monte, blu, .050, .040, .024)
    z = .1405
    dente = [(-2, 1), (-2, .200)] + [(-1.0 + .125 * k, (.205 if k % 2 else .285)) for k in range(17)] + [(2, .200), (2, 1)]
    resto = margine(monte, 0, .001, meno=[dente[::-1]])
    forma(margine(monte, -.004, .004, meno=resto), neve, z - .003, .010, .006)
    testo("YAMAMAI", RIGHTEOUS, 0, .015, z + .001, 1.46, vernice(tinta("#fff6e2", 1.12), .02), "rilievo", .270, .02, contorno=(vernice(tinta("#14304e"), 0), .016))
    sotto("moda donna · uomo", 0, -.215, z + .001, 1.30, vernice(tinta("#ffd8a0", 1.1), 0), alt=.088)
    for k, (x, y, w) in enumerate(((-1.10, .200, .72), (-1.26, .115, .50), (1.28, .330, .46), (1.16, .245, .62), (-1.16, -.370, .72), (.90, -.375, 1.10), (-.10, -.440, 1.30))):       # le nuvole a nastro
        forma([[(a + x, b + y) for a, b in rett(w, .072, .036)]], nuvole[k % 2], (.0 if k < 2 else .062 if k < 4 else .150) + .006 * (k % 2), .016, .008)


@insegna("lecce_salmoilaghi_vigano")
def f():
    """Due laghi con la montatura, e il salmone che salta dall'uno all'altro."""
    scena(tela=(3.2, 1.46))
    monta, cielo_, acqua, monte, rosa, pancia, verde = materiale(tinta("#5a2a1a"), 0, .2, tinta("#8a4a24"), (6, 6, 6), .03, lucido=1), vernice(tinta("#bfe6f4", 1.08), 0), [materiale(tinta(c), 0, .15, sporco=0, lucido=.8) for c in ("#2a8ab8", "#1f6f9e")], vernice(tinta("#5a9a7a"), 0), materiale(tinta("#f2805a"), 0, .3, tinta("#e06a48"), (6, 6, 6), .02, lucido=.6), vernice(tinta("#ffe2d0"), 0), materiale(tinta("#4a8a3a"), 0, .6, sporco=.02)
    cy, rx, ry = .165, .655, .385
    for s in (-1, 1):
        cx = s * .800
        lente = [(cx + rx * math.copysign(abs(math.cos(t))**.75, math.cos(t)), cy + ry * math.copysign(abs(math.sin(t))**.75, math.sin(t))) for t in (2 * math.pi * k / 72 for k in range(72))]
        lente = margine([lente], 0, .004)
        forma(margine(lente, .055, .010) + [[p for p in lente[0]][::-1]], monta, .030, .050, .024)
        forma(margine(lente, .010, .004), cielo_, .010, .010, .002)
        def dentro_(a, m, z, alto=.004):
            resto = margine(lente, .006, .001, meno=[a])
            forma(margine(lente, .006, .002, meno=resto) if resto else [a], m, z, alto, .001)
        dentro_([(cx - .8, cy - .02), (cx - .42, cy + .16), (cx - .26, cy + .08), (cx + .02, cy + .24), (cx + .30, cy + .06), (cx + .46, cy + .14), (cx + .8, cy - .02)][::-1], monte, .025)
        for k in range(2):
            riva = [(cx - .8 + 1.6 * t / 40, cy + .02 - .19 * k + .018 * math.sin(t * 1.1 + 2 * k + s)) for t in range(41)]
            dentro_(riva[::-1] + [(cx - .8, -1), (cx + .8, -1)], acqua[k], .032 + .008 * k)
        for t in (-.36, -.02, .28):
            tubi([[(cx + t + .024 * k, cy - .075 + .010 * math.sin(k * 1.3)) for k in range(7)]], vernice((1, 1, 1), 0), .040, .006)
        for x, h in ((s * 1.33, .20), (s * 1.27, .27), (s * 1.21, .17)):                          # le canne sulla riva
            tubi([curva([(x, cy - .25), (x - s * .01, cy - .25 + h * .5), (x + s * .012, cy - .25 + h)], False)], verde, .056, .010)
            forma(sposta(gira(disco(0, 0, .036, .014), 88), x + s * .012, cy - .24 + h), monta, .052, .012, .006)
        tubi([curva([(s * 1.49, cy + .24), (s * 1.545, cy + .22), (s * 1.555, cy + .10)], False)], monta, .050, .036)
    tubi([curva([(-.17, cy + .12), (0, cy + .19), (.17, cy + .12)], False)], monta, .070, .042)
    pesciolino(.02, .565, .70, 4, rosa, .130, pancia)
    for x, y, q in ((-.44, .60, .022), (-.50, .52, .016), (-.40, .50, .014), (.46, .53, .020), (.52, .60, .015)):
        lampadine([(x, y)], materiale(tinta("#8ad0f0", 1.1), 0, .05, sporco=0, lucido=1), .150, q)
    forma([rett(3.06, .400, .06)], monta, .0, .040, .012, 0, -.475)
    z = .0650
    testo("Salmoilaghi & Viganò", OLEO, 0, -.425, z, 2.80, vernice(tinta("#fff2dc", 1.12), .02), "rilievo", .230, .01)
    sotto("occhiali · lenti", 0, -.612, z, 1.10, vernice(tinta("#ffb88a", 1.1), 0), alt=.080)


@insegna("lecce_aw_officina")
def f():
    """La chiave inglese, con gli ingranaggi dietro."""
    scena(tela=(3.2, 1.40))
    acciaio, colori, perno = materiale((.70, .71, .74), .7, .24, (.58, .59, .62), (3, 3, 3), .05), [materiale(tinta(c), 0, .3, tinta(c2), (3, 3, 3), .04, lucido=.4) for c, c2 in (("#f2a81e", "#e2981a"), ("#d8382a", "#c42c20"), ("#1f7ab0", "#186a9a"))], materiale((.09, .09, .10), .3, .4, sporco=.04)
    def ingranaggio(cx, cy, r, n, m, z, g=0):
        pts = []
        for k in range(n):
            for d, q in ((-.30, .86), (-.17, 1.0), (.17, 1.0), (.30, .86)):
                a = math.radians(g + 360 * (k + d) / n)
                pts.append((cx + r * q * math.cos(a), cy + r * q * math.sin(a)))
        forma(margine([pts], 0, .006) + [cerchio(cx, cy, r * .20, n=30)[:-1][::-1]], m, z, .030, .010)
        for k in range(6):
            a = math.radians(60 * k + 30 + g)
            pezzo(disco(cx + r * .54 * math.cos(a), cy + r * .54 * math.sin(a), r * .12), perno, z + .0505)
    ingranaggio(-.62, .260, .400, 14, colori[0], .0)
    ingranaggio(.055, .335, .325, 11, colori[1], .0, 10)
    ingranaggio(.745, .225, .350, 13, colori[2], .0, 4)
    y0 = -.110
    corpo = [(-.92, y0 + .215), (.90, y0 + .215), (.90, y0 - .215), (-.92, y0 - .215)]
    testa = disco(-1.16, y0 + .02, .380)
    bocca = [sposta(gira([[(-.70, -.150), (.06, -.150), (.13, -.075), (.13, .075), (.06, .150), (-.70, .150)]], -18), -1.16, y0 + .02)[0]]
    anello = disco(1.16, y0, .360)
    foro = [(1.16 + .215 * math.cos(math.radians(60 * k + 30)), y0 + .215 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    chiave = margine([corpo, *testa, *anello], 0, .060, unione=True)
    chiave = margine(chiave, 0, .016, meno=[*bocca, foro])
    forma(chiave, acciaio, .070, .050, .030)
    z = .1805
    pezzo(telaio(1.700, .330, .05, .012), perno, z, x=-.01, y=y0)
    testo("AW OFFICINA", BUNGEE, -.01, y0 + .045, z, 1.52, vernice(tinta("#1c1e24"), .02), "rilievo", .180, .02)
    sotto("moda · scarpe", -.01, y0 - .105, z, .84, vernice(tinta("#a81e14"), 0), alt=.072)
    for x, y, q, g in ((-.62, -.520, .110, 0), (.0, -.510, .085, 20), (.62, -.525, .100, 10)):       # i dadi caduti
        esa = [(x + q * math.cos(math.radians(60 * k + g)), y + q * math.sin(math.radians(60 * k + g))) for k in range(6)]
        forma(margine([esa], 0, .006) + [cerchio(x, y, q * .50, n=24)[:-1][::-1]], ottone(.04) if g == 20 else acciaio, .0, .030, .012)


@insegna("lecce_robe_di_kabba")
def f():
    """L'armadio aperto."""
    scena(tela=(3.2, 1.46))
    noce, chiaro, buio, ott = legno(tinta("#9a5a2a"), tinta("#7e451c"), .07), legno(tinta("#c08444"), tinta("#a86e34"), .06), vernice(tinta("#3a2416"), .03), ottone(.04)
    ya, yb = -.160, .610
    forma([[(-1.10, ya), (1.10, ya), (1.10, yb), (-1.10, yb)]], buio, .0, .010, .004)
    for s in (-1, 1):                                                                         # le ante spalancate
        anta = [(s * 1.10, ya), (s * 1.52, ya - .045), (s * 1.52, yb + .060), (s * 1.10, yb)][::s]
        forma(margine([anta], 0, .008), noce, .020, .040, .012)
        forma(margine([[(s * 1.17, ya + .07), (s * 1.455, ya + .05), (s * 1.455, yb - .02), (s * 1.17, yb - .06)][::s]], 0, .008), chiaro, .080, .008, .006)
        lampadine([(s * 1.488, .20)], ott, .085, .026)
    forma([rett(2.40, .110, .03)], noce, .030, .080, .020, 0, .650)
    tubi([[(-1.08, .530), (1.08, .530)]], ott, .060, .016)
    T = lambda c, c2: materiale(tinta(c), 0, .85, tinta(c2), (5, 5, 5), .03, .25)
    maglia = [(.06, .0), (.20, -.045), (.255, -.26), (.175, -.285), (.140, -.15), (.150, -.52), (-.150, -.52), (-.140, -.15), (-.175, -.285), (-.255, -.26), (-.20, -.045), (-.06, .0)]
    vestito = [(.07, .0), (.13, -.03), (.10, -.20), (.215, -.60), (-.215, -.60), (-.10, -.20), (-.13, -.03), (-.07, .0)]
    calzoni = [(.13, -.04), (.155, -.62), (.030, -.62), (.0, -.22), (-.030, -.62), (-.155, -.62), (-.13, -.04)]
    capi = [(-.86, maglia, T("#d8382a", "#c42c20"), .90), (-.44, vestito, T("#2a8a9a", "#227888"), 1.), (-.06, calzoni, T("#33507a", "#2a4468"), 1.), (.30, maglia, T("#f2b82a", "#e2a81e"), .95), (.70, vestito, T("#d85a8a", "#c44c7a"), .97), (.98, calzoni, T("#7a6a4a", "#6a5a3e"), .62)]
    for k, (x, a, m, q) in enumerate(capi):
        yy = .455
        tubi([curva([(x + .025, .575), (x - .005, .590), (x - .022, .565), (x + .004, .530), (x, yy)], False)], ott, .085, .009)
        tubi([[(x - .11 * q, yy - .035), (x, yy), (x + .11 * q, yy - .035)]], chiaro, .066, .014)
        forma(margine([[(x + px * q, yy + py) for px, py in a][::-1]], 0, .010), m, .050 + .016 * (k % 2), .016, .014)
    for y in (.05, -.03, -.11):                                                                # le righe della maglia
        pezzo([[(-.86 - .118, y + .10), (-.86 + .118, y + .10), (-.86 + .120, y + .135), (-.86 - .120, y + .135)]], vernice(tinta("#fff2dc"), 0), .0945)
    for x, y in ((-.44, .14), (-.50, .02), (-.38, .0), (-.46, -.08), (-.33, -.09), (.70, .14), (.63, .02), (.77, .03), (.68, -.08), (.80, -.09)):
        pezzo(disco(x, y, .020), vernice(tinta("#fff2dc"), 0), .0945 + (.0 if x > 0 else .016))
    forma([rett(2.86, .500, .03)], noce, .060, .080, .016, 0, -.435)                              # il cassetto col nome
    z = .1725
    forma([rett(2.66, .400, .03)], chiaro, z - .004, .010, .010, 0, -.435)
    z = .2005
    testo("Robe di Kabba", OLEO, 0, -.375, z, 2.10, vernice(tinta("#6a1a10"), .02), "rilievo", .235, .02)
    sotto("moda donna · uomo", 0, -.572, z, 1.16, vernice(tinta("#3a2010"), 0), alt=.076)
    for s in (-1, 1):
        lampadine([(s * 1.22, -.420)], ott, z + .010, .042)
        forma([[(x + s * 1.30, y - .695) for x, y in rett(.12, .07, .01)]], noce, .040, .060, .012)


@insegna("lecce_rinascinento")
def f():
    """La macchina per volare, come nei codici del Rinascimento."""
    scena(tela=(3.2, 1.46))
    tela_, asta, corda, pergamena, inchiostro = materiale(tinta("#ecd4a0", 1.06), 0, .8, tinta("#dcc088"), (3, 3, 3), .06, .15), legno(tinta("#8a5628"), tinta("#6e4018"), .06), vernice(tinta("#5a3a1a"), 0), materiale(tinta("#fbecc6", 1.08), 0, .8, tinta("#eed8a4"), (2, 2, 2), .08), vernice(tinta("#5a2412"), .02)
    spalla = (.16, .270)
    punte = [(.62, .690), (1.12, .660), (1.50, .430), (1.53, .130), (1.16, -.020), (.72, -.060), (.30, -.020)]
    for s in (-1, 1):
        m_ = lambda p: (s * p[0], p[1])
        orlo = [m_((.10, .420))]
        for i, p in enumerate(punte):                                                          # l'orlo a festoni fra una stecca e l'altra
            orlo.append(m_(p))
            if i < len(punte) - 1:
                q = punte[i + 1]
                k = .10 if i < 2 else .16
                c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                for t in (.25, .5, .75):
                    e = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                    w = 4 * t * (1 - t) * k
                    orlo.append(m_((e[0] + (spalla[0] - c[0]) * w, e[1] + (spalla[1] - c[1]) * w)))
        orlo.append(m_((.06, .060)))
        ala = [orlo[::s] if s < 0 else orlo[::-1]]
        forma(margine(ala, 0, .006), tela_, .0, .016, .010)
        for i, p in enumerate(punte):
            mezzo_ = ((spalla[0] + p[0]) / 2, (spalla[1] + p[1]) / 2 + .035)
            tubi([curva([m_(spalla), m_(mezzo_), m_(p)], False)], asta, .044, .020, fine=.5)
        for q in (.42, .70):
            tubi([[m_((spalla[0] + (p[0] - spalla[0]) * q, spalla[1] + (p[1] - spalla[1]) * q + .035 * 4 * q * (1 - q))) for p in punte]], corda, .060, .006)
        lampadine([m_(spalla)], asta, .060, .046)
    pelle, verde, rosso = materiale(tinta("#eab48c"), 0, .5, sporco=.02), materiale(tinta("#2f6a4a"), 0, .8, tinta("#26583e"), (5, 5, 5), .03, .2), materiale(tinta("#b8281e"), 0, .7, sporco=.03)
    for s in (-1, 1):                                                                         # l'inventore, che pedala
        tubi([[(s * .175, .52), (s * .150, -.12)]], asta, .070, .022)
        tubi([curva([(s * .045, .06), (s * .115, -.02), (s * .050, -.12)], False)], rosso, .110, .034)
        tubi([curva([(s * .070, .32), (s * .150, .20), (s * .165, .32)], False)], verde, .135, .030)
        lampadine([(s * .165, .335)], pelle, .150, .032)
    tubi([[(-.17, .52), (.17, .52)], [(-.15, -.115), (.15, -.115)]], asta, .075, .018)
    forma(margine([[(-.095, .355), (.095, .355), (.075, .18), (.105, .03), (-.105, .03), (-.075, .18)][::-1]], 0, .016), verde, .100, .040, .024)
    pezzo([[(-.074, .165), (.074, .165), (.076, .195), (-.076, .195)]], ottone(.05), .1890)
    forma(disco(0, .440, .078, .088), pelle, .130, .040, .034)
    forma([curva([(-.050, .400), (.050, .400), (.030, .310), (0, .280), (-.030, .310)])], materiale(tinta("#e8dcc8"), 0, .9, sporco=.02), .200, .010, .012)      # la barba
    for s in (-1, 1):
        lampadine([(s * .030, .452)], vernice((.02, .02, .02), 0), .236, .010)
    forma([curva([(-.105, .505), (-.120, .560), (0, .610), (.130, .580), (.105, .505), (0, .490)])], rosso, .180, .030, .024)
    tubi([curva([(.08, .575), (.18, .640), (.29, .650)], False)], materiale(tinta("#fff6e2", 1.1), 0, .9, sporco=0), .230, .020, fine=.3)
    cart = [(-1.24, -.150), (1.24, -.150), (1.24, -.590), (-1.24, -.590)]                         # il cartiglio
    for s in (-1, 1):
        forma(margine([[(s * 1.10, -.235), (s * 1.54, -.235), (s * 1.44, -.430), (s * 1.54, -.640), (s * 1.10, -.640)][::-s]], 0, .008), materiale(tinta("#d8bc80"), 0, .8, sporco=.08), .080, .016, .008)
        tubi([[(s * 1.24, -.165), (s * 1.24, -.575)]], pergamena, .150, .050)
    forma(margine([cart], 0, .010), pergamena, .120, .024, .010)
    z = .1645
    testo("Il Rinascimento", META, 0, -.310, z, 2.16, inchiostro, "rilievo", .215, .02, grasso=.005)
    sotto("moda donna · uomo", 0, -.500, z, 1.24, vernice(tinta("#7a5a2a"), 0), alt=.084)


@insegna("lecce_la_dimora_del_tarallino")
def f():
    """La casa col tetto di taralli."""
    scena(tela=(3.2, 1.46))
    r = random.Random(5)
    cotti = [materiale(tinta(c), 0, .5, tinta(c2), (9, 9, 9), .03, .25, lucido=.2) for c, c2 in (("#e2a452", "#c98a3c"), ("#d8943e", "#bc7a2c"), ("#eab868", "#d49c4c"))]
    muro_, zoccolo, legno_, buio = materiale(tinta("#fff2d6", 1.08), 0, .9, tinta("#f2e0bc"), (4, 4, 4), .07, .2), materiale(tinta("#c89a62"), 0, .9, sporco=.06, rilievo=.3), legno(tinta("#3f7a5a"), tinta("#32684a"), .05), vernice(tinta("#5a3214"), .02)
    forma([[(-1.36, -.600), (1.36, -.600), (1.36, .160), (-1.36, .160)]], muro_, .0, .050, .010)
    forma([[(-1.40, -.660), (1.40, -.660), (1.40, -.585), (-1.40, -.585)]], zoccolo, .010, .060, .012)
    forma([[(.76, .390), (.98, .390), (.98, .630), (.76, .630)]], muro_, .130, .040, .008)              # il camino
    forma([[(.73, .615), (1.01, .615), (1.01, .665), (.73, .665)]], zoccolo, .130, .055, .008)
    tetto = [(-1.52, .110), (1.52, .110), (1.18, .585), (-1.18, .585)]
    forma(margine([tetto], 0, .010), buio, .040, .030, .010)
    for j in range(5):                                                                        # le file di taralli, dal basso
        y, largo = .125 + .100 * j, 1.475 - .071 * j * 1.0
        n = 18 - (j % 2)
        for k in range(n):
            x = (k - (n - 1) / 2) * (2 * largo / 17.6)
            if abs(x) > largo:
                continue
            g, q = r.uniform(-14, 14), 1.0
            a = sposta(gira([curva([(0, .056), (.062, .034), (.074, -.018), (.032, -.052), (-.032, -.052), (-.074, -.018), (-.062, .034)], n=4)], g), x, y)[0]
            tubi([a + [a[0]]], cotti[r.randrange(3)], .100 - .004 * j + .002 * (k % 2), .024)
    z = .0805
    testo("La Dimora", LOBSTER, -.18, -.105, z, 1.16, vernice(tinta("#9a3a14"), .02), "rilievo", .235, .02)
    testo("del Tarallino", LOBSTER, -.18, -.330, z, 1.40, vernice(tinta("#9a3a14"), .02), "rilievo", .215, .02)
    sotto("prodotti tipici", -.18, -.525, z, .96, vernice(tinta("#6a4a1e"), 0), alt=.080)
    porta = [(.80, -.585), (1.20, -.585)] + [(1.00 + .20 * math.cos(math.radians(a)), -.220 + .20 * math.sin(math.radians(a))) for a in range(0, 181, 12)]
    forma(margine([porta], .035, .006), zoccolo, .065, .024, .008)
    forma(margine([porta], 0, .004), legno_, .100, .016, .006)
    pezzo([[(.997, -.585), (1.003, -.585), (1.003, -.03), (.997, -.03)]], buio, .1285)
    a = curva([(1.00, -.235), (1.075, -.27), (1.085, -.335), (1.03, -.375), (.97, -.375), (.915, -.335), (.925, -.27)])
    tubi([a + [a[0]]], cotti[0], .140, .024)
    for y in (-.080, -.400):                                                                  # le finestre tonde
        forma(disco(-1.13, y, .100), materiale(tinta("#8ac8dc", 1.05), 0, .05, sporco=0, lucido=1), .062, .012, .004)
        tubi([[(-1.23, y), (-1.03, y)], [(-1.13, y - .10), (-1.13, y + .10)]], muro_, .084, .010)
        tubi([cerchio(-1.13, y, .118, n=30)], cotti[1], .090, .032)
    for k, (x, y, q) in enumerate(((1.08, .680, .028), (1.20, .670, .040), (1.36, .640, .054))):
        lampadine([(x, y)], materiale(tinta("#fffaf0", 1.12), 0, .95, sporco=0), .02, q)


# ---------------------------------------------------------------- Gallipoli
@insegna("gallipoli_cannedo")
def f():
    """Una stuoia di canne legate, piegata dal vento insieme alle lettere."""
    scena(tela=(3.2, 1.36))
    r, corda = random.Random(23), vernice(tinta("#8a6a3c"), .2)
    canne = [materiale(tinta(a), 0, .45, tinta(b), (1.2, 30, 8), .24, .2, lucido=.3) for a, b in (("#d9b45e", "#b98e3a"), ("#cda74e", "#a97f30"), ("#e2c274", "#c19a48"))]
    foglia = [vernice(tinta(c), .1) for c in ("#6f8f3a", "#87a648", "#567a2e")]
    for i in range(9):                                                             # i ciuffi, tutti da una parte
        x, h = .72 + .050 * i, r.uniform(.20, .34)
        su = [(x + .18 * (t / 8)**2, .28 + h * t / 8) for t in range(9)]
        tubi([su[:6]], foglia[i % 3], -.01 - .003 * i, .008)
        forma(margine(striscia([(su[4][0] + .20 * t / 6, su[4][1] + .08 * math.sin(t / 6 * 2.4)) for t in range(7)], .035), 0, .003), foglia[(i + 1) % 3], -.012 + .003 * i, .003, .003)
        if i % 2 == 0:
            tubi([curva([su[6], su[7], su[8], (su[8][0] + .06, su[8][1] + .02)], False, 4)], materiale(tinta("#a8743c"), 0, .9, sporco=.2), .012 + .003 * i, .024)
    for i in range(9):
        y, a, b = .325 - .092 * i, -1.50 + r.uniform(-.05, .05), 1.48 + r.uniform(-.06, .06)
        tubi([[(a, y), (b, y)]], canne[i % 3], .035, .044)
        for k in range(r.randint(4, 6)):                                             # i nodi della canna
            x = r.uniform(a + .1, b - .1)
            tubi([[(x - .006, y), (x + .006, y)]], vernice(tinta("#94702c"), .1), .035, .0475)
    for x in (-1.28, 1.28):
        for d in (-.022, .022):
            tubi([[(x + d + .012 * (-1)**k, .375 - .046 * k) for k in range(20)]], corda, .083, .012)
    z, crema = .083, vernice(tinta("#fff8e6", 1.1), .05)
    vento = lambda x, y: (x + .16 * y, y + .020 * math.sin(3.4 * x))
    testo("Cannedo", PACIFICO, 0, .050, z, 1.72, vernice(tinta("#7a2418"), .06), "rilievo", .46, contorno=(crema, .026), piega=vento, grasso=.003)
    forma([[(p, q - .375) for p, q in rett(1.86, .185, .02)]], legno(tinta("#7c5230"), tinta("#4f3019"), .2), .070, .014, .005)
    sotto("caffè · cornetti · pasticciotti", 0, -.377, .0955, 1.62, crema, alt=.095)


@insegna("gallipoli_la_penisora")
def f():
    """La carta nautica col tacco d'Italia."""
    scena(tela=(3.2, 1.46))
    r = random.Random(21)
    frastaglia = lambda a, b, n: [(a[0] + (b[0] - a[0]) * t / n + r.uniform(-.012, .012), a[1] + (b[1] - a[1]) * t / n + r.uniform(-.012, .012)) for t in range(n)]
    A, B, C, D = (-1.50, -.52), (1.50, -.50), (1.52, .66), (-1.51, .68)
    foglio = frastaglia(A, B, 50) + frastaglia(B, C, 22) + frastaglia(C, D, 50) + frastaglia(D, A, 22)
    forma([foglio], materiale(tinta("#ecd6a0"), 0, .85, tinta("#d2b070"), (1.8, 1.8, 1.8), .42, .25), 0, .010, .004)
    z, inch, mare = .0185, vernice(tinta("#4a2a16"), .06), vernice(tinta("#9cc4bf"), .12)
    pezzo(telaio(2.84, 1.02, .01, .006)[:1] + telaio(2.84, 1.02, .01, .006)[1:], inch, z, y=.08)
    # l'Italia, da longitudine e latitudine
    coste = ((7.6, 43.8), (8.9, 44.4), (9.8, 44.1), (10.3, 43.5), (10.5, 42.95), (11.1, 42.4), (11.8, 42.1), (12.3, 41.75), (13., 41.23), (13.6, 41.2), (14.2, 40.8), (14.35, 40.57), (14.75, 40.65), (15.28, 40.03),
             (15.65, 40.05), (16., 39.35), (15.85, 38.68), (15.65, 38.2), (15.8, 37.92), (16.05, 37.93), (16.55, 38.65), (17.15, 39.05), (17.15, 39.4), (16.5, 39.7), (16.85, 40.35), (17.2, 40.45), (17.98, 40.05),
             (18.36, 39.8), (18.5, 40.15), (18., 40.65), (16.87, 41.13), (16.3, 41.32), (15.9, 41.6), (16.18, 41.88), (15.9, 41.93), (15., 42.), (14.2, 42.47), (13.5, 43.62), (12.57, 44.07), (12.3, 44.5), (12.5, 45.),
             (12.3, 45.4), (13.75, 45.65), (13.6, 46.5), (11.5, 47.), (10.4, 46.5), (9., 45.85), (8.4, 46.4), (7.85, 45.95), (6.9, 45.85), (6.65, 45.1), (7.05, 44.65), (7.6, 44.15))
    dove = lambda x, y: ((x - 12.6) * .737 * .103 - .92, (y - 42.45) * .103 + .08)
    terra = curva([dove(*q) for q in coste], n=4)
    for k, m in ((.050, mare), (.024, vernice(tinta("#bcd8cf"), .12))):
        pezzo(margine([terra], k, .02), m, z + .0008 * (k < .04))
    forma([terra], materiale(tinta("#b9a25a"), 0, .8, tinta("#8f8a48"), (5, 5, 5), .25, .3), z + .002, .008, .004)
    pezzo(margine([terra], .004) + margine([terra], -.004), inch, z + .0185)
    for a in range(8):                                                                    # la rosa dei venti
        l = .15 if a % 2 == 0 else .095
        t = math.radians(45 * a)
        p = [(1.18 + l * math.cos(t), .37 + l * math.sin(t)), (1.18 + .030 * math.cos(t + .8), .37 + .030 * math.sin(t + .8)), (1.18, .37), (1.18 + .030 * math.cos(t - .8), .37 + .030 * math.sin(t - .8))]
        pezzo([p], vernice(tinta("#a3281c"), .05) if a % 2 == 0 else inch, z + .0004 * a)
    rotta = [(-.42 + .035 * k, -.33 - .045 * math.sin(k / 9)) for k in range(0, 44)]
    tubi([[rotta[k], rotta[k + 1]] for k in range(0, 42, 2)], vernice(tinta("#a3281c"), .05), z + .002, .006)
    testo("×", ARCHIVO, *dove(17.98, 40.1), z + .0185, .11, vernice(tinta("#c42a1c"), .02), alt=.11)
    testo("La Penisola", KAUSHAN, .42, .100, z, 1.68, vernice(tinta("#a3281c"), .06), "rilievo", .36)
    sotto("cucina salentina", .46, -.175, z, 1.15, inch, alt=.105)
    fig("caravel", 1.24, -.335, z, .28, inch, alt=.26)


@insegna("gallipoli_la_lampala_bandiera")
def f():
    bandiera(.8, .8)
    nero, luce = ferro(), materiale(tinta("#ffc85a"), sporco=0, acceso=2.2)
    tubi([[(-.36, .385), (.36, .385)], [(-.36, .385), (-.36, -.13)], [(.36, .385), (.36, -.13)]], nero, .012, .010)
    for s in (-1, 1):
        for y, q in ((.317, .065), (-.077, .055)):
            tubi([[(s * (.292 + q * k / 40 * math.cos(k * .30)), y + q * k / 40 * math.sin(k * .30)) for k in range(41)]], nero, .012, .007)
    pezzo([rett(.150, .205, .02)], luce, .010, y=.135)                                                             # la fiamma dietro il vetro
    fig("old-lantern", 0, .125, .014, .36, nero, alt=.47, stile="rilievo", grasso=.002)
    forma([rett(.77, .25, .02)], vernice(tinta("#17395e")), .014, .012, .005, 0, -.262)
    crema = vernice(CREMA)
    pezzo(telaio(.735, .215, .012, .005), crema, .0365, y=-.262)
    testo("La Lampara", KAUSHAN, 0, -.232, .0365, .58, crema, alt=.125)
    sotto("cucina salentina", 0, -.335, .0365, .36, crema, alt=.040)


@insegna("gallipoli_scanijadu")
def f():
    scena()
    z, blu, celeste = maiolica(), vernice(BLU, .03), vernice(tinta("#6f95cf"), .03)
    pezzo(telaio(2.66, .84, .02, .020), blu, z)
    pezzo(telaio(2.58, .76, .02, .008), celeste, z)
    fig("double-fish", -.92, .0, z, .54, blu)
    testo("SCANIJADU", SANSITA, .33, .06, z, 1.60, blu, alt=.32, grasso=.002)
    sotto("cucina salentina", .33, -.205, z, .95, blu, alt=.09)
    onde(-.20, .86, -.318, celeste, z, .010, .014)


@insegna("gallipoli_pesce_flesco_da_amleto")
def f():
    """Essere o non essere: del pesce è rimasta la lisca, con la corona."""
    scena(tela=(3.2, 1.1))
    osso, blu = materiale(tinta("#f6f0e0", 1.1), 0, .35, tinta("#e2d6b8"), (4, 4, 4), .20, .1, lucido=.3), materiale(tinta("#155d8c"), 0, .35, tinta("#104a72"), (2, 2, 2), .22)
    acqua = margine([curva([(-1.55, -.02), (-1.36, .33), (-.90, .47), (0, .49), (.85, .43), (1.30, .37), (1.55, .43), (1.56, 0), (1.55, -.43), (1.30, -.40), (.85, -.45), (0, -.51), (-.90, -.49), (-1.36, -.34)])], 0, .02)
    forma(acqua, blu, 0, .022, .008)
    z = .0385
    testa = curva([(-1.44, -.03), (-1.28, .21), (-1.02, .30), (-.90, .20), (-.93, .06), (-.89, -.06), (-.94, -.22), (-1.06, -.31), (-1.26, -.22), (-1.35, -.12), (-1.25, -.085)])
    forma([testa], osso, z, .022, .010)
    forma(disco(-1.12, .08, .062), vernice((.01, .015, .03), 0), z + .0425, .001, .0005)
    testo("×", ARCHIVO, -1.12, .08, z + .045, .075, osso, alt=.075)
    fig("crown", -1.08, .365, z, .26, oro_dipinto(), alt=.17, stile="rilievo", gradi=6)
    tubi([[(-.92, -.02), (1.16, -.02)]], osso, z + .010, .016)
    for k in range(13):                                                                    # le lische
        x = -.74 + .145 * k
        h = .40 - .19 * (k / 12)**1.3 - (.06 if k == 0 else 0)
        for s in (-1, 1):
            h_ = h if s > 0 else min(h, .27)
            tubi([curva([(x, -.02), (x + .025, -.02 + s * h_ * .55), (x + .075, -.02 + s * h_)], False)], osso, z + .004, .0105)
    forma([curva([(1.10, .02), (1.30, .21), (1.45, .30), (1.40, .12), (1.36, -.02), (1.40, -.16), (1.45, -.33), (1.30, -.25), (1.10, -.06)])], osso, z, .018, .008)
    cartello = lambda w, h, y, c: forma([[(p + .12, q + y) for p, q in rett(w, h, .02)]], vernice(c, .14), z + .024, .008, .003)
    cartello(1.98, .27, .115, tinta("#f7f2e2", 1.1))
    testo("Pesce Fresco", LILITA, .12, .118, z + .0385, 1.80, vernice(tinta("#155d8c"), .05), "rilievo", .20)
    cartello(1.30, .20, -.150, tinta("#f3c63a"))
    testo("da Amletu", LOBSTER, .12, -.148, z + .0385, 1.02, vernice(tinta("#3a1c10"), .04), alt=.155)
    sotto("cucina salentina", .12, -.385, z, 1.16, vernice(BIANCO, .05), alt=.092)


@insegna("gallipoli_la_palanza")
def f():
    """La rete stesa ad asciugare, coi sugheri e il pesce rimasto dentro."""
    scena(tela=(3.2, 1.46))
    corda, spago = vernice(tinta("#c2a468"), .15), vernice(tinta("#4f7f86"), .10)
    su = lambda x: .52 - .10 * math.cos(x / 1.5 * math.pi / 2)**2 * 1.2
    giu = lambda x: -.42 - .06 * math.sin(3.1 * x + .6)
    tubi([[(x / 20 * 1.50, su(x / 20 * 1.50)) for x in range(-20, 21)]], corda, .03, .017)
    tubi([[(x / 20 * 1.44, giu(x / 20 * 1.44)) for x in range(-20, 21)]], corda, .03, .013)
    maglie = []
    n, m = 30, 9
    nodo = lambda i, j: ((lambda x: (x, su(x) + (giu(x) - su(x)) * j / m + .010 * math.sin(i * 1.7 + j)))(-1.46 + 2.92 * i / n))
    for i in range(n):
        for j in range(m):
            if (i + j) % 2 == 0:
                maglie.append([nodo(i, j), nodo(i + 1, j + 1)])
            else:
                maglie.append([nodo(i + 1, j), nodo(i, j + 1)])
    tubi(maglie, spago, .018, .0050)
    sughero = materiale(tinta("#c98f56"), 0, .85, tinta("#8f5c30"), (24, 24, 24), .10, .5)
    for k in range(11):
        x = -1.38 + .276 * k
        forma(gira([rett(.13, .085, .035)], -8 * math.sin(x)), sughero, .0, .045, .012, x, su(x))
    legno_ = legno(tinta("#8a6a48"), tinta("#5b4128"), .3)
    for s in (-1, 1):
        tubi([[(s * 1.52, -.52), (s * 1.50, .68)]], legno_, .02, .038)
    rosso, argento, blu = materiale(tinta("#e2583c"), 0, .3, tinta("#cc4328"), (5, 5, 5), .08, lucido=.5), materiale(tinta("#a9bcc4"), .5, .3, tinta("#7f98a4"), (6, 6, 6), .08, lucido=.5), materiale(tinta("#1c4f7c"), 0, .3, tinta("#163f66"), (3, 3, 3), .15, lucido=.4)
    fig("shrimp", 1.17, .225, .030, .30, rosso, alt=.30, stile="gonfia")
    fig("shrimp", -1.24, -.285, .030, .24, rosso, alt=.24, stile="gonfia", specchio=True, gradi=-30)
    for x, y, g, q in ((-1.12, .255, -18, .34), (1.12, -.285, 14, .32), (.30, .270, 8, .26), (-.34, .275, -10, .24)):
        c = [(q * .5 * math.cos(math.radians(a)), q * .17 * math.sin(math.radians(a))) for a in range(20, 341, 10)] + [(q * .68, -q * .16), (q * .62, 0), (q * .68, q * .16)]
        forma(gira(margine([c], 0, .010), g), argento, .030, .012, .006, x, y)
        lampadine([(x - q * .34 * math.cos(math.radians(g)), y - q * .34 * math.sin(math.radians(g)) + .012)], vernice((.01, .01, .012), 0), .058, .009)
    crema = vernice(tinta("#fbf3de", 1.1), .06)
    testo("La Paranza", OLEO, 0, .005, .045, 2.20, blu, "rilievo", .42, contorno=(crema, .034))
    forma([[(p, q - .345) for p, q in rett(1.36, .17, .02)]], legno_, .03, .014, .004)
    sotto("cucina salentina", 0, -.347, .0545, 1.12, crema, alt=.092)


@insegna("gallipoli_pozzo_greca_caffe")
def f():
    """Il frontone di un tempio."""
    scena(tela=(3.2, 1.5))
    sasso = lambda k=1.: materiale(tinta("#ead7ae", k), 0, .8, tinta("#d2b984", k), (3, 3, 3), .30, .4)
    blu = vernice(tinta("#1f4f8f"), .14)
    forma(margine([[(-1.40, .335), (1.40, .335), (0, .665)]], 0, .006), sasso(.86), 0, .02, .004)                     # il fondo del timpano
    for s in (-1, 1):
        forma(margine([[(s * 1.58, .30), (s * 1.58, .355), (0, .735), (0, .655), (s * 1.36, .335), (s * 1.36, .30)]], 0, .006), sasso(), 0, .055, .005)
    forma([rett(3.16, .075, .004)], sasso(), 0, .065, .008, 0, .295)
    fig("amphora", 0, .465, .032, .20, blu, alt=.25)
    for s in (-1, 1):
        tubi([[(s * (.22 + .10 * k / 3), .40) for k in range(3)]], blu, .032, .006)
        fig("curled-leaf", s * .42, .425, .032, .19, blu, specchio=s < 0)
    forma([rett(3.00, .50, .004)], sasso(1.05), 0, .040, .006, 0, .005)
    z = .0525
    testo("Pozzo Greco", CINZEL, 0, .060, z, 2.40, blu, "rilievo", .27, peso=900)
    forma([rett(3.08, .055, .004)], sasso(), 0, .060, .008, 0, -.280)
    for s in (-1, 1):                                                                      # i capitelli e l'inizio delle colonne
        forma([[(s * 1.30 + p, -.335 + q) for p, q in rett(.50, .050, .004)]], sasso(), 0, .055, .006)
        forma(margine([[(s * 1.30 - .225, -.362), (s * 1.30 + .225, -.362), (s * 1.30 + .165, -.420), (s * 1.30 - .165, -.420)]], 0, .008), sasso(), 0, .045, .005)
        for k in range(5):
            forma([[(s * 1.30 - .150 + .062 * k + p, -.485 + q) for p, q in rett(.052, .125, .004)]], sasso(), 0, .035, .012)
    testo("CAFFÈ", CINZEL, 0, -.415, .0, .78, blu, "scatola", .165, .16, 900)
    sotto("cornetti · pasticciotti", 0, -.170, z, 1.45, blu, alt=.090)


@insegna("gallipoli_bijonto")
def f():
    """Una collana: sette ciondoli, uno per lettera."""
    scena(tela=(3.2, 1.3))
    oro = materiale((.90, .56, .14), 1, .20, sporco=.08)
    filo = lambda x: .50 - .26 * math.cos(x / 1.52 * math.pi / 2)**1.1
    xs = [-1.52 + 3.04 * k / 76 for k in range(77)]
    lampadine([(x, filo(x)) for x in xs], materiale(tinta("#fbf4e6", 1.1), .15, .12, tinta("#e8dcd4"), (9, 9, 9), .02, lucido=1), .035, .024)
    colori = ["#0f6b4f", "#8c1430", "#1b3f94", "#5a2a8c", "#0d6f86", "#a8541a", "#0f6b4f"]
    for i, c in enumerate("BIJONTO"):
        x = -1.20 + .40 * i
        y = filo(x) - .315
        tubi([cerchio(x, filo(x) - .045, .030, .042, 16)], oro, .035, .008)
        forma([cerchio(x, y, .185, .225, 48)[:-1]], oro, 0, .030, .012)
        forma([cerchio(x, y, .155, .195, 48)[:-1]], materiale(tinta(colori[i]), 0, .08, scuro(tinta(colori[i]), .55), (2.6, 2.6, 2.6), .02, lucido=1), .040, .010, .012)
        lampadine([(x + .170 * math.cos(math.radians(a)), y + .210 * math.sin(math.radians(a))) for a in range(0, 360, 30)], materiale((.95, .96, 1), .2, .03, sporco=0, lucido=1), .054, .0085)
        a = lettere(testo=c, font=ABRIL, larg=.20, alt=.225, spazio=0, peso=None, tondo=.0015, allarga=.0035)
        pezzo(a, vernice(tinta("#fff3d0", 1.1), 0), .0745, "rilievo", x, y)
    forma([[(p, q - .475) for p, q in rett(1.26, .17, .085)]], vernice(tinta("#173d3c"), .10), 0, .018, .006)
    pezzo(margine([[(p, q - .475) for p, q in rett(1.22, .13, .065)]], 0) + margine([[(p, q - .475) for p, q in rett(1.22, .13, .065)]], -.006), oro, .0305)
    sotto("ORO · ARGENTO", 0, -.477, .0305, .88, vernice(tinta("#f0cf86"), .03), JOSEFINO, .070, .14)


@insegna("gallipoli_da_erio")
def f():
    """La stadera col piatto pieno di pesce."""
    scena(tela=(3.2, 1.14))
    m, nero = ottone(.10), ferro()
    y0 = lambda x: .425 - .030 * (x - .2)
    tubi([[(-1.50, y0(-1.50)), (1.56, y0(1.56))]], m, .03, .022)                              # l'asta con le tacche
    for i in range(20):
        x = .16 + .065 * i
        tubi([[(x, y0(x)), (x, y0(x) + (.045 if i % 5 == 0 else .030))]], nero, .045, .005)
    tubi([curva([(-.42, .545), (-.36, .50), (-.42, .45)], False), [(-.42, .545), (-.42, .44)]], nero, .05, .012)
    tubi([[(1.12, y0(1.12)), (1.12, .23)]], nero, .05, .010)
    forma(margine([[(x + 1.12, y) for x, y in specchia([(.040, .235), (.070, .205), (.100, .080), (.080, .015)])[0]]], 0, .015), materiale((.20, .20, .22), .5, .45, sporco=.2), .03, .05, .025)
    for x in (-1.22, -.42, .38):
        tubi([[(-.42, y0(-.42)), (x, .045)]], m, .02, .009)
    argento = [(materiale(tinta(a), .15, .20, tinta(b), (8, 3, 3), .02, .2, lucido=.8), vernice(tinta("#eef2f2"), 0)) for a, b in (("#7f9fb4", "#5c7e96"), ("#d8705c", "#b8503e"), ("#8fa8a8", "#6a8686"))]
    for i, (x, y, l, g) in enumerate(((-1.13, .105, .62, 152), (-.80, .125, .66, 28), (-.46, .110, .60, 158), (-.10, .135, .68, 24), (.20, .100, .58, 150))):
        a, b = argento[i % 3]
        pesciolino(x, y, l, g if g < 90 else g - 180, a, .040 + .012 * i, b, specchio=g > 90)
    piatto = [(-1.50, .040), (.66, .040), (.60, -.10), (.40, -.30), (.05, -.435), (-.42, -.480), (-.89, -.435), (-1.24, -.30), (-1.44, -.10)]
    forma(margine([curva(piatto[1:], False) + [piatto[0]]], 0, .015), m, .110, .030, .035)
    tubi([[(-1.515, .042), (.675, .042)]], m, .185, .028)
    z, blu = .2115, vernice(tinta("#12355a"), .02)
    testo("Da Erio", LOBSTER, -.42, -.140, z, 1.40, blu, "rilievo", .300, contorno=(vernice(tinta("#fff3d6", 1.15), .02), .018))
    sotto("cucina salentina", -.42, -.375, z, .92, blu, alt=.080)
    forma([rett(.66, .205, .03)], blu, .0, .016, .005, 1.12, -.150)
    testo("Pescheria", OLEO, 1.12, -.150, .0265, .56, vernice(tinta("#fff3d6", 1.15), .02), alt=.140)


@insegna("gallipoli_aperitivi_di_frutti_di_ocean")
def f():
    """Una conchiglia di San Giacomo."""
    scena(tela=(3.2, 1.42))
    toni = [materiale(tinta(a), 0, .4, tinta(b), (3, 3, 3), .08, .1, lucido=.4) for a, b in (("#f09a86", "#e27e68"), ("#f8c4b0", "#efac96"))]
    cx, cy, n = 0, -.40, 13
    p = lambda a, k=1.: (cx + 1.50 * k * math.cos(math.radians(a)), cy + 1.03 * k * math.sin(math.radians(a)))
    forma(margine([[(-.44, -.545), (.44, -.545), (.36, -.33), (-.36, -.33)]], 0, .02), toni[0], .0, .030, .012)
    for i in range(n):                                                                    # le coste, a ventaglio
        a0, a1 = 4 + 172 * i / n, 4 + 172 * (i + 1) / n
        d = (a1 - a0) / 2
        bordo = [p(a0 + (a1 - a0) * k / 10, 1. + .045 * math.sin(math.pi * k / 10)) for k in range(11)]
        forma(margine([[p(a0 + .2, .10)] + bordo + [p(a1 - .2, .10)]], -.003, .010), toni[i % 2], .010 + .0025 * (i % 2), .020, .022)
    z = .0790
    for k in (.60, .82):
        for i in range(n):
            a0, a1 = 4 + 172 * i / n + 2, 4 + 172 * (i + 1) / n - 2
            tubi([[p(a0 + (a1 - a0) * j / 6, k + .020 * math.sin(math.pi * j / 6)) for j in range(7)]], vernice(tinta("#d2664e"), 0), z - .006, .006)
    crema, rosso = vernice(tinta("#fff8ea", 1.15), .02), vernice(tinta("#8c1c1c"), .02)
    testo("Aperitivi di", OLEO, 0, .270, z, 1.20, rosso, "rilievo", .205, contorno=(crema, .034))
    testo("Frutti di Mare", OLEO, 0, .000, z + .003, 2.02, rosso, "rilievo", .285, contorno=(crema, .038))
    testo("cucina salentina", POPPINS, 0, -.245, z + .006, 1.05, rosso, alt=.095, spazio=.04, contorno=(crema, .030), grasso=.0012)
    lampadine([(0, -.455)], materiale(tinta("#fbf6f0", 1.1), .1, .08, tinta("#e8dcec"), (4, 4, 4), 0, lucido=1), .075, .062)


@insegna("gallipoli_gran_caffe_derro_sport")
def f():
    """La porta di calcio, col pallone nel sette."""
    scena(tela=(3.2, 1.46))
    bianco, rete = materiale(tinta("#fbfaf4", 1.1), 0, .25, tinta("#e8e6dc"), (3, 3, 3), .14, lucido=.5), vernice(tinta("#dfe3e2"), 0)
    gx, gy = 1.12, .400                                                                    # dove il pallone tira la rete
    tira = lambda x, y: (x + .10 * math.exp(-((x - gx)**2 + (y - gy)**2) / .05), y + .06 * math.exp(-((x - gx)**2 + (y - gy)**2) / .05))
    linee = []
    for i in range(-10, 26):
        for s in (-1, 1):
            punti = [tira(x, y) for x, y in ((-1.48 + .135 * i + (s * t if s > 0 else 1.05 - t), -.42 + t) for t in (k * .035 for k in range(31))) if -1.48 <= x <= 1.48 and y <= .62]
            if len(punti) > 2:
                linee.append(punti)
    tubi(linee, rete, -.02, .0055)
    tubi([[(-1.52, -.44), (-1.52, .655), (1.52, .655), (1.52, -.44)]], bianco, .04, .046)
    lampadine([(-1.52, .655), (1.52, .655)], bianco, .04, .046)
    prato, r = materiale(tinta("#3f9a3a"), 0, .8, tinta("#2f7e2c"), (30, 8, 8), .05, .5), random.Random(9)
    forma([rett(3.16, .195, .015)], prato, .0, .050, .010, 0, -.452)
    for i in range(110):
        x = r.uniform(-1.55, 1.55)
        forma([[(x - .010, -.375), (x + .010, -.375), (x + r.uniform(-.02, .02), -.375 + r.uniform(.035, .075))]], prato, .010 + .0003 * i, .002, .0008)
    lampadine([(gx, gy)], bianco, .07, .185)                                                   # il pallone
    nero = vernice((.02, .02, .025), 0)
    penta = lambda x, y, q, g, sx=1., sy=1.: [[(x + sx * q * math.cos(math.radians(g + 72 * k)), y + sy * q * math.sin(math.radians(g + 72 * k))) for k in range(5)]]
    forma(margine(penta(gx, gy, .064, 90), 0, .008), nero, .2515, .001, .0005)
    for k in range(5):
        a = math.radians(-90 + 72 * k + 180)
        x, y = gx + .064 * math.cos(math.radians(90 + 72 * k)), gy + .064 * math.sin(math.radians(90 + 72 * k))
        x1, y1 = gx + .118 * math.cos(math.radians(90 + 72 * k)), gy + .118 * math.sin(math.radians(90 + 72 * k))
        pezzo(striscia([(x, y), (x1, y1)], .008), nero, .2475)
        pezzo(margine([[(gx + q * math.cos(math.radians(90 + 72 * k + d)), gy + q * math.sin(math.radians(90 + 72 * k + d))) for q, d in ((.120, 0), (.150, 20), (.176, 13), (.176, -13), (.150, -20))]], 0, .004), nero, .205)
    rosso, crema = materiale(tinta("#c4241c"), 0, .3, tinta("#a81a14"), (2, 2, 2), .08, lucido=.4), vernice(tinta("#fff8e8", 1.15), .02)
    testo("Gran Caffè", OLEO, -.42, .385, .02, 1.45, rosso, "scatola", .235, contorno=(crema, .028))
    testo("dello Sport", LOBSTER, -.02, .000, .02, 2.30, rosso, "scatola", .420, contorno=(crema, .034))
    sotto("caffè · cornetti · pasticciotti", 0, -.462, .0705, 1.95, crema, alt=.100)


@insegna("gallipoli_il_gilone_dei_golosi")
def f():
    """L'inferno dei golosi: fiamme, corna e un cornetto infilato nel forcone."""
    scena(tela=(3.2, 1.46))
    r = random.Random(7)
    rosso, arancio, giallo = (materiale(tinta(c), 0, .35, tinta(c2), (2, 3, 2), .02, acceso=a) for c, c2, a in (("#b81414", "#8e0c10", .10), ("#ee6a10", "#d84c0a", .15), ("#ffc21e", "#ffa010", .25)))
    alte = [.30, .62, .40, .66, .46, .60, .42, .66, .38, .58, .28]
    forma(margine(fiamma([(-1.32 + .264 * k, a) for k, a in enumerate(alte)], -.14, .21) + [[(-1.50, -.52), (1.50, -.52), (1.50, -.10), (-1.50, -.10)]], 0, .006, unione=True), rosso, .0, .020, .008)
    forma(fiamma([(-1.33 + .222 * k, -.16 + .16 * (k % 2) + r.uniform(-.04, .05)) for k in range(13)], -.53, .165), arancio, .040, .010, .006)
    forma(fiamma([(-1.32 + .220 * k, -.34 + .10 * (k % 2) + r.uniform(-.03, .03)) for k in range(13)], -.54, .140), giallo, .064, .008, .005)
    crema, bruno = vernice(tinta("#fff2d0", 1.15), .02), vernice(tinta("#3a0808"), .02)
    testo("Il Girone", LOBSTER, -.26, .180, .037, 1.90, crema, "scatola", .300, contorno=(bruno, .030))
    testo("dei Golosi", LOBSTER, -.26, -.115, .066, 2.00, crema, "scatola", .310, contorno=(bruno, .030))
    nero = materiale((.05, .045, .05), .5, .35, sporco=.05)
    gambo = lambda t: (1.06 + .22 * t, -.50 + .86 * t)
    tubi([[gambo(0), gambo(1)]], nero, .130, .024)
    a = math.degrees(math.atan2(.86, .22))
    tubi([[(gambo(1)[0] + px, gambo(1)[1] + py) for px, py in q] for q in gira([curva([(.26, .150), (.10, .140), (.0, .0), (.10, -.140), (.26, -.150)], False), [(0, 0), (.30, 0)]], a)], nero, .130, .022)
    for q in gira([[(.24, .15 + d), (.33, .15), (.24, .15 - d)] for d in (.045,)] + [[(.29, d), (.38, 0), (.29, -d)] for d in (.045,)] + [[(.24, -.15 + d), (.33, -.15), (.24, -.15 - d)] for d in (.045,)], a):
        forma(margine([[(gambo(1)[0] + px, gambo(1)[1] + py) for px, py in q]], 0, .004), nero, .112, .020, .006)
    cx, cy = gambo(.72)                                                                        # il cornetto
    pasta = [materiale(tinta(c), 0, .4, tinta("#a8601c"), (5, 5, 5), .05, .2, lucido=.4) for c in ("#dc9a44", "#d08c38")]
    for k, (t, w) in enumerate(((-52, .075), (52, .075), (-28, .115), (28, .115), (0, .140))):
        px, py = cx + .28 * math.sin(math.radians(t)), cy + .28 * math.cos(math.radians(t)) - .24
        forma(sposta(gira([curva([(-.070, -w), (.070, -w), (.085, 0), (.070, w), (-.070, w), (-.085, 0)])], -t), px, py), pasta[k % 2], .140 + .010 * k, .020, .025)
    forma([rett(1.94, .150, .070)], bruno, .085, .014, .006, -.30, -.440)
    sotto("caffè · cornetti · pasticciotti", -.30, -.440, .1118, 1.80, vernice(tinta("#ffd04a", 1.1), 0), alt=.088)


@insegna("gallipoli_largo_castello")
def f():
    """Un castello di sabbia, col secchiello e la paletta."""
    scena(tela=(3.2, 1.46))
    sabbia, ombra = materiale(tinta("#e6c07c"), 0, .95, tinta("#d2a45c"), (26, 26, 26), .06, .75), vernice(tinta("#8a5c24"), 0)
    r = random.Random(3)
    def torre(x, y0, y1, w, z, n=4):
        w1, h = w * .86, .070
        p = [(x - w / 2, y0), (x + w / 2, y0), (x + w1 / 2, y1)]
        passo = w1 / (2 * n - 1)
        for k in range(2 * n - 1):
            a, b = x + w1 / 2 - passo * k, x + w1 / 2 - passo * (k + 1)
            p += [(a, y1 + h), (b, y1 + h)] if k % 2 == 0 else [(a, y1), (b, y1)]
        forma(margine([p + [(x - w1 / 2, y1)]], 0, .010), sabbia, z, .040, .016)
        return z + .0725
    for x, y1 in ((-.52, .40), (.52, .40)):
        zz = torre(x, .0, y1, .42, -.05)
    zz = torre(0, .0, .50, .52, -.03, 4)
    forma(margine([[(-.060, .28), (.060, .28), (.060, .40)] + cerchio(0, .40, .060, .060, 10, 0, 180)[1:]], 0, .003), ombra, zz + .0003, .001, .0005)
    tubi([[(0, .55), (0, .715)]], legno(tinta("#c89a5c"), tinta("#a87a3c"), 0), .0, .010)
    forma(margine([[(.006, .710), (.180, .665), (.006, .615)]], 0, .006), vernice(tinta("#d8281e"), 0), .0, .006, .003)
    muro = [(-1.22, -.42), (1.22, -.42)] + [q for k in range(9) for q in (((1.17 - .26 * k, .135), (1.04 - .26 * k, .135), (1.04 - .26 * k, .075), (.91 - .26 * k, .075)) if k < 8 else ((-.91, .135), (-1.17, .135)))]
    forma(margine([muro], 0, .010), sabbia, .030, .040, .016)
    for x in (-1.16, 1.16):
        zt = torre(x, -.44, .300, .50, .060)
        forma(margine([[(x - .040, .045), (x + .040, .045), (x + .040, .16)] + cerchio(x, .16, .040, .040, 10, 0, 180)[1:]], 0, .003), ombra, zt + .0003, .001, .0005)
    duna = curva([(-1.52, -.545), (1.52, -.545), (1.46, -.45), (1.20, -.395), (.70, -.360), (0, -.375), (-.70, -.355), (-1.20, -.400), (-1.46, -.455)])
    forma(margine([duna], 0, .01), sabbia, .115, .030, .020)
    blu, crema = vernice(tinta("#14538a"), .02), vernice(tinta("#fff6e2", 1.1), .02)
    testo("Largo Castello", LILITA, 0, -.095, .1035, 1.76, blu, "rilievo", .270, .01, contorno=(crema, .020))
    sotto("idee regalo", -.05, -.462, .1865, 1.10, vernice(tinta("#4a2408"), 0), alt=.108)
    rosso = materiale(tinta("#e0342a"), 0, .25, sporco=.03, lucido=.8)
    forma(margine([[(.98, -.10), (1.40, -.10), (1.34, -.50), (1.04, -.50)]], 0, .012), rosso, .200, .040, .015)               # il secchiello
    forma([rett(.47, .055, .02)], materiale(tinta("#f8d02a"), 0, .25, sporco=.02, lucido=.8), .205, .045, .015, 1.19, -.100)
    tubi([curva([(.985, -.09), (1.06, .080), (1.19, .125), (1.32, .080), (1.395, -.09)], False)], materiale(tinta("#f8d02a"), 0, .3, sporco=0), .235, .013)
    pezzo(stella(1.19, -.310, .085, 5, .5), crema, .2705)
    forma(sposta(gira([curva([(-.085, -.12), (.085, -.12), (.105, .02), (.06, .10), (-.06, .10), (-.105, .02)])], 28), -1.36, -.34), materiale(tinta("#2a8fd0"), 0, .3, sporco=0, lucido=.8), .200, .012, .010)
    tubi([[(-1.40, -.27), (-1.505, -.07)]], materiale(tinta("#2a8fd0"), 0, .3, sporco=0, lucido=.8), .215, .018)


@insegna("gallipoli_pizzeria_la_briciora")
def f():
    """Le formiche si portano via una fetta di pizza."""
    scena(tela=(3.2, 1.46))
    crosta, formaggio, rosso = materiale(tinta("#d99a4a"), 0, .7, tinta("#a8642a"), (4, 4, 4), .08, .4), materiale(tinta("#ffcf5a"), 0, .4, tinta("#f2a838"), (5, 5, 5), .06, .25, lucido=.4), materiale(tinta("#c8301c"), 0, .4, tinta("#a82414"), (6, 6, 6), .04, lucido=.4)
    nero = materiale(tinta("#2a1812"), 0, .25, sporco=0, lucido=1)
    cy = .180
    spicchio = lambda a, b, k: [(a, cy + .50 * k), (a + .3, cy + .470 * k), (b, cy + .035 * k), (b, cy - .035 * k), (a + .3, cy - .470 * k), (a, cy - .50 * k)]
    fetta = margine([[(-1.36, cy + .490), (1.52, cy + .045), (1.545, cy), (1.52, cy - .045), (-1.36, cy - .490)]], 0, .02)
    forma(fetta, crosta, .0, .020, .012)
    forma(margine([[(-1.34, cy + .455), (1.46, cy + .030), (1.47, cy - .030), (-1.34, cy - .455)]], 0, .015), formaggio, .040, .008, .008)
    for x, w, h in ((-.92, .070, .20), (-.30, .055, .15), (.34, .060, .17), (.86, .045, .12)):     # il formaggio che cola
        sotto_ = cy - .455 + (x + 1.34) * .152
        forma([curva([(x - w, sotto_ + .05), (x + w, sotto_ + .05), (x + w * .62, sotto_ - h * .5), (x + w * .5, sotto_ - h), (x - w * .5, sotto_ - h), (x - w * .62, sotto_ - h * .5)])], formaggio, .034, .006, .010)
    forma([curva([(-1.54, cy), (-1.52, cy + .35), (-1.44, cy + .505), (-1.30, cy + .495), (-1.24, cy + .30), (-1.25, cy), (-1.24, cy - .30), (-1.30, cy - .495), (-1.44, cy - .505), (-1.52, cy - .35)])], crosta, .030, .040, .040)
    z = .0645
    verde = materiale(tinta("#3f8f34"), 0, .5, sporco=.03)
    for x, y, q in ((-1.02, .335, .080), (-.52, .300, .070), (.02, .235, .062)):
        forma(disco(x, cy + y, q), rosso, z - .003, .004, .003)
    for x, y, g in ((-.78, .330, 20), (-.24, .275, -30)):
        forma(margine(sposta(gira([curva([(0, 0), (.055, .038), (.125, 0), (.055, -.038)])], g), x, cy + y), 0, .003), verde, z - .002, .003, .003)
    bruno, crema = vernice(tinta("#6a1410"), .02), vernice(tinta("#fff6e2", 1.12), .02)
    assottiglia = lambda x, y: (x, y * (1.10 - .27 * x))
    testo("La Briciola", LOBSTER, -.20, cy + .010, z + .001, 2.10, bruno, "rilievo", .380, .01, contorno=(crema, .026), piega=assottiglia)
    testo("Pizzeria", LOBSTER, 1.02, cy + .002, z + .001, .56, bruno, alt=.098, piega=lambda x, y: (x, y * (1 - .35 * x)))
    for k, x in enumerate((-1.14, -.56, .02, .60, 1.18)):
        formica(x + .03, -.405 + .022 * max(0, x), .44 - .02 * k, nero, .165, .05 * (-1)**k)
    sotto("cucina salentina", -.68, cy - .262, z + .001, .80, bruno, alt=.085)


# ---------------------------------------------------------------- Otranto
@insegna("otranto_radici_del_salentu")
def f():
    """Una vite: le radici da una parte, l'uva dall'altra."""
    scena(tela=(3.2, 1.5))
    corteccia = legno(tinta("#7a5232"), tinta("#4a2c16"), .25)
    tronco = [(-1.10, .30), (-.80, .40), (-.40, .43), (.10, .38), (.60, .44), (1.05, .40), (1.40, .47)]
    c = curva(tronco, False)
    for k in range(len(c) - 1):                                                            # si assottiglia verso la punta
        g = .066 - .046 * k / len(c)
        tubi([[c[k], c[k + 1]]], corteccia, .03, g)
        lampadine([c[k]], corteccia, .03, g)
    rami = [[(-1.10, .30), (-1.24, .16), (-1.26, -.02), (-1.38, -.16), (-1.36, -.34)], [(-1.10, .30), (-1.13, .10), (-1.05, -.08), (-1.12, -.26), (-1.02, -.44)], [(-1.10, .30), (-1.36, .24), (-1.50, .10), (-1.52, -.06)], [(-1.25, .06), (-1.16, -.10), (-1.24, -.30), (-1.20, -.48)], [(-1.06, -.04), (-.94, -.16), (-.92, -.32)]]
    for r_ in rami:
        q = curva(r_, False)
        for k in range(len(q) - 1):
            g = .042 - .034 * k / len(q)
            tubi([[q[k], q[k + 1]]], corteccia, .025, g)
            lampadine([q[k]], corteccia, .025, g)
    verde, scura, uva = vernice(tinta("#5d9440"), .08), vernice(tinta("#3f7433"), .08), materiale(tinta("#5b1f56"), 0, .18, tinta("#3a1240"), (7, 7, 7), .10, lucido=.7)
    for i, (x, y, d, g) in enumerate(((-.62, .56, .30, 20), (-.20, .58, .26, -30), (.32, .57, .30, 10), (.82, .60, .28, -15), (1.24, .60, .26, 40), (1.46, .32, .24, -60), (.64, .24, .22, 170))):
        fig("linden-leaf", x, y, .05 + .003 * (i % 2), d, verde if i % 2 else scura, stile="rilievo", gradi=g)
    acini = [(1.20 + .066 * (i - (5 - j) / 2) + .008 * (j % 2), .285 - .060 * j) for j in range(6) for i in range(6 - j)]
    lampadine(acini, uva, .075, .044)
    tubi([curva([(1.05, .40), (1.10, .36), (1.17, .33)], False)], corteccia, .05, .011)
    tubi([curva([(.30, .39), (.38, .28), (.48, .31), (.45, .37), (.40, .33)], False)], verde, .05, .008)
    bordeaux, crema = materiale(tinta("#7c1a30"), 0, .3, tinta("#611225"), (3, 3, 3), .14, lucido=.4), vernice(tinta("#f8edd2", 1.1), .06)
    testo("Radici", OLEO, -.12, .105, .035, 1.20, bordeaux, "rilievo", .30, contorno=(crema, .034))
    testo("del Salentu", OLEO, .10, -.215, .038, 1.78, bordeaux, "rilievo", .32, contorno=(crema, .034))
    forma([[(p + .16, q - .490) for p, q in rett(1.14, .150, .02)]], corteccia, .0, .016, .005)
    sotto("vini · liquori", .16, -.492, .0265, .90, crema, alt=.088)


@insegna("otranto_la_duchesga_bandiera")
def f():
    bandiera(.8, .8)
    oro = materiale((.86, .55, .14), .9, .28, (.62, .34, .07), (16, 16, 16), .05, .3)
    bordo = [((.375 + .018 * math.cos(math.radians(8 * a))) * math.cos(math.radians(a)), (.375 + .018 * math.cos(math.radians(8 * a))) * math.sin(math.radians(a))) for a in range(0, 360, 3)]
    forma([bordo], oro, 0, .022, .007)
    forma([[(x * .93, y * .93) for x, y in bordo]], materiale(tinta("#5e1530"), 0, .4, scuro(tinta("#5e1530"), .8), sporco=.15), .036, .006, .003)
    z, crema = .0485, vernice(CREMA)
    fig("queen-crown", 0, .185, z, .24, oro, stile="rilievo")
    testo("La Duchessa", PLAYBALL, 0, .0, z, .60, crema, alt=.17, grasso=.0022)
    for s in (-1, 1):
        fig("curled-leaf", s * .10, -.262, z, .115, oro, gradi=-25 * s, specchio=s < 0)
    sotto("cucina salentina", 0, -.118, z, .42, crema, alt=.048)


@insegna("otranto_maniero")
def f():
    """Un castello, coi merli e le torri."""
    scena(tela=(3.2, 1.5))
    muro = lambda k=1.: materiale(tinta("#e3cb98", k), 0, .85, tinta("#c4a468", k), (3, 3, 3), .34, .5)
    n = 11
    cortina = [(-1.05, -.52), (1.05, -.52)]
    for i in range(n)[::-1]:
        x0, x1 = -1.05 + 2.10 * i / n, -1.05 + 2.10 * (i + 1) / n
        cortina += [(x1, .42 if i % 2 == 0 else .30), (x0, .42 if i % 2 == 0 else .30)]
    forma([cortina], muro(), 0, .04, .008)
    scuro_, buio = muro(.88), vernice(tinta("#4a3524"), .05)
    for s in (-1, 1):                                                                        # le torri
        t = [(-.27, -.54), (.27, -.54), (.25, .46), (.30, .50)]
        for k in range(5)[::-1]:
            t += [(-.30 + .12 * (k + 1), .64 if k % 2 == 0 else .55), (-.30 + .12 * k, .64 if k % 2 == 0 else .55)]
        t += [(-.30, .50), (-.25, .46)]
        forma([[(s * 1.27 + x, y) for x, y in t]], muro(1.04), 0, .075, .010)
        for y in (.22, -.22):
            pezzo([[(s * 1.27 + x, y + q) for x, q in rett(.045, .20, .020)]], buio, .0955)
        forma([[(s * 1.27 + x, .455 + q) for x, q in rett(.56, .030, .004)]], scuro_, .075, .024, .006)
        tubi([[(s * 1.27, .60), (s * 1.27, .735)]], ferro(), .05, .008)
        forma(margine([[(s * 1.27, .73), (s * 1.27 + .15, .695), (s * 1.27, .655)]], 0, .004), vernice(tinta("#a3281c"), .06), .045, .006, .002)
    for i, y in enumerate((.20, .06, -.08, -.22, -.36)):                                      # i conci
        for k in range(7):
            x = -.90 + .30 * k + (.15 if i % 2 else 0)
            if x < .95:
                tubi([[(x - .13, y + .07), (x + .13, y + .07)]] if k % 2 == i % 2 else [[(x, y + .065), (x, y - .065)]], muro(.70), .0562, .0022)
    nero = materiale((.030, .028, .028), .6, .45, (.10, .06, .04), (5, 5, 5), .2)
    testo("Maniero", META, 0, .105, .0565, 1.78, nero, "rilievo", .34, grasso=.006)
    porta = [(-.24, -.52), (.24, -.52), (.24, -.33)] + [(.24 * math.cos(math.radians(a)), -.33 + .17 * math.sin(math.radians(a))) for a in range(10, 171, 10)] + [(-.24, -.33)]
    forma(margine([porta], .035, .004), muro(.92), .04, .020, .006)
    pezzo([porta], vernice((.02, .014, .010), 0), .0725)
    tubi([[(x, -.52), (x, -.33 + .17 * math.sqrt(max(0, 1 - (x / .24)**2)))] for x in (-.16, -.08, 0, .08, .16)] + [[(-.235, y), (.235, y)] for y in (-.44, -.34)], nero, .079, .009)
    for s, t in ((-1, "caffè"), (1, "aperitivi")):
        sotto(t, s * .635, -.295, .0565, .56, vernice(tinta("#6b2418"), .05), alt=.105)


@insegna("otranto_posidano")
def f():
    """Il filo del bucato: un vestito per lettera."""
    scena(tela=(3.2, 1.3))
    corda = vernice(tinta("#d8c8a0"), .1)
    filo = lambda x: .515 - .10 * math.cos(x / 1.5 * math.pi / 2)
    tubi([[(-1.55 + 3.10 * k / 40, filo(-1.55 + 3.10 * k / 40)) for k in range(41)]], corda, .02, .010)
    for s in (-1, 1):
        forma(disco(s * 1.55, filo(1.55), .040), ferro(), 0, .03, .008)
    maglia = [(-.10, 0), (-.045, -.035), (.045, -.035), (.10, 0), (.195, -.115), (.140, -.185), (.115, -.160), (.120, -.50), (-.120, -.50), (-.115, -.160), (-.140, -.185), (-.195, -.115)]
    abito = [(-.075, 0), (-.050, -.09), (.050, -.09), (.075, 0), (.110, -.01), (.095, -.20), (.185, -.60), (-.185, -.60), (-.095, -.20), (-.110, -.01)]
    calzoni = [(-.130, 0), (.130, 0), (.150, -.58), (.030, -.58), (.0, -.30), (-.030, -.58), (-.150, -.58)]
    telo = [(-.155, 0), (.155, 0), (.160, -.52), (-.160, -.52)]
    pezzi = [(maglia, "#1f5fb0", "#f6f1e2"), (abito, "#f3c33a", "#1d4f8c"), (telo, "#f4efe2", "#d8433a"), (maglia, "#d8433a", "#f6f1e2"), (abito, "#2f9f97", "#f6f1e2"), (maglia, "#f4efe2", "#1f5fb0"), (telo, "#f08a3a", "#f6f1e2"), (abito, "#24407c", "#f3c33a")]
    r, legno_ = random.Random(4), legno(tinta("#d9ab6c"), tinta("#b07c3e"), .1)
    for i, (c, (s, col, col2)) in enumerate(zip("POSITANO", pezzi)):
        x, g = -1.33 + .38 * i, (-2.5, 1.8, -1., 2.6, -2., 1.4, -1.6, 2.2)[i]
        y = filo(x) - .004
        stoffa = materiale(tinta(col), 0, .9, scuro(tinta(col), .86), (7, 2, 4), .10, .45)
        g_ = lambda aa: [[(p * .985 + x, q + y) for p, q in b] for b in gira(aa, g)]
        forma(g_(margine([s], 0, .012)), stoffa, .002 * (i % 2), .010, .005)
        if s is telo:
            for q in (-.055, -.455):
                pezzo(g_([[(p, v + q) for p, v in rett(.285, .035, .002)]]), vernice(tinta(col2), .05), .0225)
        if s is abito:
            pezzo(g_([[(p, v - .205) for p, v in rett(.185, .026, .003)]]), vernice(tinta(col2), .05), .0225)
        dove = -.275 if s is not abito else -.390
        a = lettere(testo=c, font=LILITA, larg=.21, alt=.225, spazio=0, peso=None, tondo=.0015, allarga=0.)
        pezzo(g_([[(p, q + dove) for p, q in b] for b in a]), vernice(tinta(col2), .04), .0225)
        for p in ((-.075, .075) if s is not telo else (-.13, .13)):
            forma([[(x + p + u, y - .008 + v) for u, v in rett(.020, .085, .006)]], legno_, .020, .012, .003)
    forma([[(p, q - .455) for p, q in rett(1.72, .17, .085)]], vernice(tinta("#1f5fb0"), .12), 0, .018, .006)
    sotto("moda donna · uomo", 0, -.457, .0305, 1.38, vernice(BIANCO, .04), alt=.092)


@insegna("otranto_natare_pasticceria")
def f():
    """Natale tutto l'anno: ghirlanda, lucine e sei palle di vetro."""
    scena(tela=(3.2, 1.4))
    r, verdi = random.Random(17), [materiale(tinta(c), 0, .7, scuro(tinta(c), .8), (9, 9, 9), .06) for c in ("#1f6b3a", "#2f8048", "#174f2c")]
    arco_ = lambda x: .50 - .15 * abs(math.sin((x + 1.5) / 1.0 * math.pi))
    for m in range(3):
        aghi = []
        for k in range(260):
            x = r.uniform(-1.48, 1.48)
            t, l = r.uniform(0, 2 * math.pi), r.uniform(.055, .105)
            aghi.append([(x, arco_(x)), (x + l * math.cos(t), arco_(x) + l * .85 * math.sin(t))])
        tubi(aghi, verdi[m], .018 + .014 * m, .0065)
    luci = [materiale(tinta(c), 0, .2, sporco=0, acceso=1.) for c in ("#ffdf6a", "#ff5a48", "#6fd0ff")]
    lampadine([(x, arco_(x) + .035 * (-1)**k) for k, x in enumerate([-1.42 + 2.84 * j / 24 for j in range(25)])], luci, .070, .019)
    rosso = materiale(tinta("#c81f2a"), 0, .35, tinta("#a5141e"), (4, 4, 4), .06, lucido=.4)
    for s in (-1, 1):                                                                         # i fiocchi in cima
        for g in (-1, 1):
            forma(margine([curva([(0, 0), (g * .13, .085), (g * .19, .02), (g * .13, -.06)])], 0, .020), rosso, .06, .014, .012, s * .5, .52)
            forma(margine([[(0, 0), (g * .10, -.20), (g * .045, -.175), (g * .02, -.21)]], 0, .006), rosso, .055, .010, .005, s * .5, .52)
        lampadine([(s * .5, .52)], rosso, .10, .036)
    oro = materiale((.90, .58, .16), 1, .22, sporco=.05)
    for i, c in enumerate("NATARE"):
        x = -1.27 + .508 * i
        col = ("#b8202c", "#176a45", "#c9982a")[i % 3]
        y = -.045 + .035 * (-1)**i
        tubi([[(x, y + .27), (x, arco_(x))]], oro, .02, .005)
        forma([[(x + p, y + .245 + q) for p, q in rett(.085, .060, .008)]], oro, .01, .04, .008)
        forma(disco(x, y, .172), materiale(tinta(col), .55, .14, scuro(tinta(col), .75), (2, 2, 2), .04, lucido=1), 0, .05, .055)
        a = lettere(testo=c, font=OLEO, larg=.29, alt=.27, spazio=0, peso=None, tondo=.0015, allarga=.004)
        pezzo(a, vernice(tinta("#fff6e0", 1.1), .02), .1625, "rilievo", x, y)
    bianco = vernice(tinta("#fffaf0", 1.1), .06)
    forma([[(p, q - .435) for p, q in rett(2.76, .235, .03)]], rosso, 0, .020, .006)
    pezzo(telaio(2.70, .180, .02, .006), bianco, .0325, y=-.435)
    testo("PASTICCERIA", JOSEFINO, -.60, -.435, .0325, 1.20, bianco, alt=.105, spazio=.12)
    sotto("pane · friselle · pizzi", .68, -.437, .0325, 1.14, bianco, alt=.080)


@insegna("otranto_alla_risacga")
def f():
    """Legni portati dal mare, legati con la cima."""
    scena(tela=(3.2, 1.36))
    r = random.Random(12)
    grigi = [legno(tinta(a), tinta(b), .25) for a, b in (("#c9b99c", "#9a8a70"), ("#b8aa92", "#8a7c66"), ("#d2c2a2", "#a69474"))]

    def tronco(x0, x1, y, h, g, m, z):
        """Un'asse consumata: bordi mossi e punte irregolari."""
        n = 26
        su = [(x0 + (x1 - x0) * k / n, y + h / 2 + r.uniform(-.014, .014)) for k in range(n + 1)]
        giu = [(x0 + (x1 - x0) * k / n, y - h / 2 + r.uniform(-.014, .014)) for k in range(n + 1)]
        punta = lambda x, s: [(x + s * r.uniform(.01, .06), y + h * t) for t in ((.30, .10, -.12, -.32) if s > 0 else (-.32, -.12, .10, .30))]
        a = gira([[(px, py - y) for px, py in curva(su + punta(x1, 1) + giu[::-1] + punta(x0, -1), True, 3)]], g)
        forma(margine([[(px, py + y) for px, py in a[0]]], 0, .012), m, z, .040, .018)

    tronco(-1.30, .62, .430, .270, 2.2, grigi[0], .0)
    tronco(-1.44, 1.42, .060, .455, -1.0, grigi[1], .012)
    tronco(-.95, 1.22, -.335, .235, 1.4, grigi[2], .004)
    for x in (-1.14, 1.02):                                                                # la cima, tre giri per parte
        for k in range(3):
            dx = .042 * (k - 1)
            tubi([curva([(x + dx, .56 if x < 0 else .285), (x + dx + .012, .20), (x + dx - .010, -.10), (x + dx, -.44)], False)], materiale(tinta("#e8d6a8"), 0, .9, tinta("#c4aa70"), (40, 40, 6), .08, .6), .100 + .003 * k, .018)
        forma(gira([rett(.17, .058, .026)], 18), materiale(tinta("#e8d6a8"), 0, .9, tinta("#c4aa70"), (40, 40, 6), .08, .6), .115, .012, .010, x, -.135)
    z, blu = .0930, vernice(tinta("#173a54"), .03)
    testo("Alla", KAUSHAN, -.32, .420, z - .012, .80, blu, "rilievo", .220, gradi=2.2)
    testo("Risacca", KAUSHAN, -.06, .050, z, 1.90, blu, "rilievo", .400, contorno=(vernice(tinta("#f2ead6", 1.1), .02), .018), gradi=-1.)
    testo("cucina salentina", POPPINS, .10, -.335, z - .008, 1.42, blu, alt=.115, spazio=.04, gradi=1.4, grasso=.0014)
    stella_ = materiale(tinta("#e8762c"), 0, .7, tinta("#c85414"), (14, 14, 14), 0, .7)                          # la stella marina e le conchiglie
    forma(margine(stella(1.18, .420, .225, 5, .40, 78), 0, .030), stella_, .015, .020, .022)
    lampadine([(1.18 + q * math.cos(math.radians(78 + 72 * k)), .420 + q * math.sin(math.radians(78 + 72 * k))) for k in range(5) for q in (.05, .09, .13, .165)], vernice(tinta("#ffc896"), 0), .080, .010)
    for x, y, g, q in ((.80, .345, -20, .095), (-1.20, -.420, 25, .085)):
        madre = materiale(tinta("#f8ddc8"), 0, .4, tinta("#eec0a4"), (6, 6, 6), 0, lucido=.4)
        for k in range(7):
            forma(sposta(gira([[(0, -.004), (q, -.016), (q + .010, 0), (q, .016), (0, .004)]], g + 30 + 20 * k), x, y), madre, .045 + .002 * (k % 2), .006, .004)


@insegna("otranto_alomisia")
def f():
    """La boccetta di profumo con la pompetta."""
    scena(tela=(3.2, 1.36))
    vetro = materiale(tinta("#f2a6bc"), 0, .06, tinta("#e484a2"), (2, 2, 2), 0, lucido=1)
    chiaro, oro = materiale(tinta("#fbd4de"), 0, .06, sporco=0, lucido=1), materiale((.93, .64, .24), .75, .20, sporco=.03)
    corpo = [(-1.10, -.50), (.60, -.50), (.80, -.32), (.80, .04), (.56, .24), (-1.06, .24), (-1.30, .04), (-1.30, -.32)]
    forma(margine([corpo], 0, .02), vetro, .0, .040, .040)
    for t in ([(-1.10, -.50), (-1.30, -.32), (-1.22, -.29), (-1.05, -.44)], [(-1.30, .04), (-1.06, .24), (-1.01, .18), (-1.22, .01)], [(.60, -.50), (.80, -.32), (.72, -.29), (.55, -.44)], [(.80, .04), (.56, .24), (.51, .18), (.72, .01)]):
        forma(margine([t], -.012, .004), chiaro, .118, .003, .002)
    z = .1215
    pezzo(margine([corpo], -.095, .02) + margine([corpo], -.103, .02), oro, z)
    x0 = -.25
    forma([rett(.34, .075, .02)], oro, .03, .05, .012, x0, .275)
    forma([rett(.21, .100, .02)], oro, .03, .05, .012, x0, .355)
    forma(margine([[(x0 - .36, .455), (x0 - .12, .400), (x0 + .20, .400), (x0 + .20, .545), (x0 - .12, .545), (x0 - .36, .490)]], 0, .02), oro, .03, .05, .014)
    rosso = materiale(tinta("#8c1c4a"), 0, .6, tinta("#70143a"), (12, 12, 12), .03, .4)
    tubi([curva([(x0 + .20, .475), (.35, .56), (.82, .53), (1.16, .40)], False)], rosso, .06, .028)
    forma([cerchio(1.24, .185, .235, .215, 50)[:-1]], rosso, .020, .030, .075)                                    # la pompetta con la sua rete
    for k in range(-3, 4):
        for s in (-1, 1):
            punti = [(1.24 + .062 * k + s * t, .185 + t) for t in (j * .02 - .20 for j in range(21)) if ((.062 * k + s * t) / .225)**2 + (t / .205)**2 < 1]
            if len(punti) > 2:
                tubi([punti], oro, .1985, .0045)
    forma([rett(.10, .055, .015)], oro, .05, .05, .010, 1.21, .405)
    forma([rett(.085, .045, .015)], oro, .05, .05, .010, 1.25, -.050)
    for i in range(9):                                                                    # il fiocco
        tubi([curva([(1.25 + .006 * (i - 4), -.07), (1.25 + .014 * (i - 4), -.22), (1.25 + .021 * (i - 4), -.42 - .01 * (i % 3))], False)], rosso if i % 2 else oro, .06 + .004 * (i % 2), .010)
    r = random.Random(3)
    for i in range(70):                                                                   # lo spruzzo
        t = r.random()**.7
        x = x0 - .40 - .90 * t
        lampadine([(x, .472 + r.uniform(-.17, .17) * t)], vernice(tinta("#ffe6ee", 1.1), 0), .06, r.uniform(.006, .017))
    viola = vernice(tinta("#6e1238"), .02)
    testo("Alomisia", PLAYBALL, x0, -.080, z, 1.66, viola, "rilievo", .380, grasso=.006, contorno=(vernice(tinta("#fff0f4", 1.1), 0), .016))
    sotto("cosmesi · profumi", x0, -.350, z, 1.22, viola, alt=.095)


@insegna("otranto_crema_cioccorato")
def f():
    """Una coppa di gelato lunga tre metri."""
    scena(tela=(3.2, 1.46))
    vetro = materiale(tinta("#cfe6ea", 1.1), 0, .05, tinta("#a9cfd8"), (2, 4, 2), 0, lucido=1)
    crema, cacao, r = materiale(tinta("#fdeec6", 1.1), 0, .55, tinta("#f3d998"), (7, 7, 7), .02, .45), materiale(tinta("#5e2c14"), 0, .5, tinta("#48200c"), (7, 7, 7), .02, .45), random.Random(4)
    for x, g in ((-1.02, 24), (1.05, -26)):                                                      # le cialde
        cialda = materiale(tinta("#dca052"), 0, .7, tinta("#c07e30"), (6, 6, 6), .05, .3)
        forma(sposta(gira([rett(.125, .62, .02)], g), x, .345), cialda, -.05, .030, .008)
        for k in range(7):
            pezzo(sposta(gira([rett(.105, .010, .002)], g), x - (.24 - .08 * k) * math.sin(math.radians(g)), .345 + (.24 - .08 * k) * math.cos(math.radians(g))), vernice(tinta("#9c6220"), 0), .0)
    for i in range(6):                                                                    # le palline
        x, m = -1.075 + .43 * i, (crema, cacao)[i % 2]
        lampadine([(x, .185)], m, .04 + .03 * (i % 2), .245)
        for k in range(9):
            a = math.radians(200 + 17.5 * k)
            lampadine([(x + .205 * math.cos(a), .150 + .150 * math.sin(a))], m, .13, .056)
    salsa = materiale(tinta("#8c1420"), 0, .08, sporco=0, lucido=1)
    for i in (0, 2, 4):
        x = -1.075 + .43 * i
        goccia = curva([(x - .16, .375), (x, .455), (x + .16, .375), (x + .150, .27), (x + .11, .315), (x + .05, .20), (x - .01, .30), (x - .08, .235), (x - .13, .29)])
        forma(margine([goccia], 0, .006), salsa, .256, .008, .012)
    for x in (-.645, .215, 1.075):
        lampadine([(x, .470)], materiale(tinta("#d0182a"), 0, .1, tinta("#a00c1c"), (5, 5, 5), 0, lucido=1), .12, .062)
        tubi([curva([(x, .53), (x + .02, .60), (x + .07, .65)], False)], vernice(tinta("#4a6b2c"), 0), .13, .007)
    coppa = [(-1.50, .080), (1.50, .080), (1.42, -.12), (1.20, -.28), (.80, -.370), (-.80, -.370), (-1.20, -.28), (-1.42, -.12)]
    forma(margine([coppa], 0, .04), vetro, .230, .030, .030)
    tubi([[(-1.50, .078), (1.50, .078)]], vetro, .315, .030)
    for x in range(14):                                                                   # le scanalature del vetro
        a = -1.24 + 2.48 * x / 13
        pezzo(striscia([(a, -.335 if abs(a) < .9 else -.25), (a * 1.02, -.300 if abs(a) < .9 else -.215)], .030), vernice(tinta("#f4fbfc", 1.1), 0), .3225)
    forma(margine([[(-.35, -.36), (.35, -.36), (.62, -.40), (-.62, -.40)]], 0, .01), vetro, .10, .06, .010)
    forma([rett(1.62, .135, .065)], vetro, .10, .05, .012, 0, -.470)
    z, bruno = .3225, vernice(tinta("#4a1c0a"), .02)
    testo("Crema & Cioccolato", LOBSTER, 0, -.110, z, 2.40, bruno, "rilievo", .290, contorno=(vernice((1, 1, 1), 0), .016))
    sotto("gelati · spumoni", 0, -.472, .1745, 1.20, bruno, alt=.092)


@insegna("otranto_igon")
def f():
    """Un'icona a quadretti, in una finestra da computer dei primi tempi."""
    scena(tela=(3.2, 1.36))
    QUADRETTI = {"I": ("###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"), "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."), "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."), "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#")}
    grigio, chiaro, buio = vernice(tinta("#c4c0b4"), .03), vernice(tinta("#f4f0e4", 1.1), 0), vernice(tinta("#5c5a54"), 0)
    y0 = .020
    forma([rett(3.06, 1.16, .006)], grigio, .0, .040, .008, 0, y0)
    forma([rett(2.92, .150, .003)], materiale(tinta("#16307e"), 0, .3, tinta("#2f7ab8"), (.5, .5, .5), 0), .0565, .002, .001, 0, y0 + .480)
    z = .0612
    sotto("cucina salentina", -.90, y0 + .480, z, .96, chiaro, alt=.080)
    for k, t in enumerate(("_", "□", "×")):
        x = 1.05 + .155 * k
        forma([rett(.120, .105, .002)], grigio, z, .006, .003, x, y0 + .480)
        if k == 0:
            pezzo([rett(.055, .014, .001)], buio, z + .0125, x=x, y=y0 + .452)
        elif k == 1:
            pezzo(telaio(.062, .058, .002, .012), buio, z + .0125, x=x, y=y0 + .480)
        else:
            pezzo(margine([gira([rett(.075, .014, .001)], a)[0] for a in (45, -45)], 0, .001, unione=True), buio, z + .0125, x=x, y=y0 + .480)
    forma([rett(2.92, .940, .003)], materiale(tinta("#0e6a70"), 0, .5, tinta("#0b5c62"), (2, 2, 2), .03), .0565, .002, .001, 0, y0 - .085)
    q = .082
    colori = [materiale(tinta(c), 0, .25, sporco=0, lucido=.6) for c in ("#ffd23a", "#ffb01e", "#f4821a", "#e8502a")]
    def disegna_q(righe, x, y, mat, lato, dz=0.):
        for j, riga_ in enumerate(righe):
            for i, c in enumerate(riga_):
                if c != "." and c != " ":
                    m = mat(j, c)
                    forma([rett(lato * .94, lato * .94, lato * .06)], m, z + dz, lato * .20, lato * .05, x + lato * (i + .5), y - lato * (j + .5))
    x = -q * 21 / 2 - .08
    for c in "ICON":
        disegna_q(QUADRETTI[c], x, y0 + .205, lambda j, c: colori[min(3, j // 2)], q)
        x += q * (len(QUADRETTI[c][0]) + 1)
    lama = {"b": chiaro, "g": grigio, "m": materiale(tinta("#8a4a1e"), 0, .5, sporco=0)}
    s = .058
    disegna_q(("b.b.b", "b.b.b", "b.b.b", "bbbbb", ".bbb.", "..b..", "..m..", "..m..", "..m..", "..m.."), -1.36, y0 + .210, lambda j, c: lama[c], s)
    disegna_q((".b.", "bb.", "bb.", "bb.", "bbg", "bbg", ".m.", ".m.", ".m.", ".m."), 1.135, y0 + .210, lambda j, c: lama[c], s)
    punta = ("n.........", "nn........", "nbn.......", "nbbn......", "nbbbn.....", "nbbbbn....", "nbbbbbn...", "nbbbbnnn..", "nbnbbn....", "nn.nbbn...", "n..nbbn...", "....nn....")
    nero = vernice((.02, .02, .02), 0)
    disegna_q(punta, .90, y0 - .230, lambda j, c: nero if c == "n" else chiaro, .034, .026)


@insegna("otranto_aque")
def f():
    """Il rubinetto aperto, e il nome fatto d'acqua."""
    scena(tela=(3.2, 1.46))
    cromo, ott = materiale((.78, .79, .82), .75, .14, (.58, .60, .64), (3, 3, 3), .03, lucido=.5), ottone(.04)
    acqua = materiale(tinta("#2aa8e0"), 0, .04, tinta("#1486c8"), (2.4, 2.4, 2.4), 0, lucido=1)
    y = .430
    forma([rett(.090, .420, .03)], cromo, .0, .110, .020, -1.48, y)
    tubi([[(-1.46, y), (.90, y)] + curva([(.96, y), (1.12, y - .02), (1.21, y - .10), (1.23, y - .22)], False)], cromo, .06, .072)
    forma([rett(.200, .070, .02)], cromo, .0, .110, .015, 1.23, y - .245)
    for x in (-1.36, .62, -.30):
        forma([rett(.075, .200, .02)], cromo, .0, .115, .018, x, y)
    tubi([[(.16, y), (.16, .600)]], cromo, .06, .045)                                          # la manopola
    forma(margine([rett(.62, .075, .037)], 0, .004) , cromo, .040, .040, .018, .16, .640)
    for s in (-1, 1):
        lampadine([(.16 + s * .30, .640)], ott, .080, .058)
    lampadine([(.16, .660)], materiale(tinta("#1d6fc0"), 0, .2, sporco=0, lucido=1), .085, .050)
    bianco = vernice(tinta("#f4fbff", 1.12), .02)
    for i, (c, x, h, m) in enumerate(in_fila("AQUA", FREDOKA, 2.20, .560, .070)):
        lettera(c, FREDOKA, x - .30, -.080, .0, h, acqua, "gonfia", contorno=(bianco, .034))
    goccia = lambda x, y, q: curva([(x, y + q * 1.35), (x + q * .42, y + q * .45), (x + q * .62, y - q * .20), (x + q * .40, y - q * .62), (x, y - q * .78), (x - q * .40, y - q * .62), (x - q * .62, y - q * .20), (x - q * .42, y + q * .45)])
    for x, y1, q in ((1.23, -.035, .125), (1.23, -.300, .105)):
        forma(margine([goccia(x, y1, q)], .020, .004), bianco, .0, .0008, .0004)
        forma([goccia(x, y1, q)], acqua, .002, .015, .020)
        forma(disco(x - q * .22, y1 - q * .10, q * .10, q * .22), vernice((1, 1, 1), 0), .0572, .001, .0005)
    forma([rett(1.40, .170, .085)], materiale(tinta("#0f4f86"), 0, .4, sporco=.04), .0, .020, .006, -.30, -.462)
    sotto("caffè · aperitivi", -.30, -.462, .0325, 1.16, bianco, alt=.095)
    for k, w in enumerate((.30, .20)):
        tubi([[(1.23 + w * math.cos(math.radians(a)), -.470 + w * .20 * math.sin(math.radians(a))) for a in range(0, 361, 10)]], acqua, .0, .012)


@insegna("otranto_posdo_fisso")
def f():
    """Il timbro sulla domanda: approvato, posto fisso."""
    scena(tela=(3.2, 1.40))
    carta, riga_ = materiale(tinta("#f6eed8", 1.08), 0, .8, tinta("#e6d8b4"), (3, 3, 3), .10, .06), vernice(tinta("#a8a08c"), 0)
    for k, g in enumerate((1.6, -1.2)):
        forma(gira([[(x, y - .015) for x, y in rett(2.98, 1.02, .006)]], g), carta, .010 * k, .005, .002)
    forma([[(x, y - .015) for x, y in rett(2.98, 1.02, .006)]], carta, .022, .005, .002)
    z = .0322
    nero = vernice(tinta("#3a342c"), 0)
    testo("RICHIESTA DI ASSUNZIONE A TEMPO INDETERMINATO", OSWALD, -.36, .420, z, 1.90, nero, alt=.060, spazio=.08)
    for y, x1 in ((.330, .62), (.265, .55), (.200, .60), (-.235, .48), (-.300, .36)):
        pezzo([rett(x1 + 1.36, .008, .001)], riga_, z, x=(x1 - 1.36) / 2, y=y)
    rosso = materiale(tinta("#c01c28"), 0, .6, tinta("#d84450"), (16, 16, 16), 0)
    g, cx, cy = 4, -.33, -.015
    metti = lambda a: sposta(gira(a, g), cx, cy)
    pezzo(metti(telaio(2.12, .520, .05, .026)), rosso, z + .0018)
    pezzo(metti(telaio(2.03, .430, .035, .010)), rosso, z + .0018)
    testo("POSTO FISSO", ANTON, cx, cy, z + .0018, 1.86, rosso, "dipinta", .320, .04, gradi=g)
    sotto("pizze · rustici · panzerotti", -.46, -.412, z, 1.72, nero, alt=.090)
    noce, gomma = legno(tinta("#a04a20"), tinta("#7e3414"), .05, lucido=1), materiale((.05, .045, .045), 0, .6, sporco=.05)      # il timbro
    q = lambda p: sposta(gira([p], -16), 1.08, -.10)
    forma(margine(q([(-.33, -.30), (.33, -.30), (.33, -.235), (-.33, -.235)]), 0, .004), rosso, .070, .060, .008)
    forma(margine(q([(-.34, -.232), (.34, -.232), (.34, -.120), (-.34, -.120)]), 0, .015), noce, .060, .090, .018)
    manico = curva([(-.10, -.115), (-.075, .02), (-.085, .14), (-.165, .26), (-.150, .42), (0, .500), (.150, .42), (.165, .26), (.085, .14), (.075, .02), (.10, -.115)], False)
    forma(margine(q(manico), 0, .008), noce, .070, .060, .050)
    forma(margine(q([(-.125, -.120), (.125, -.120), (.125, -.075), (-.125, -.075)]), 0, .01), ottone(.04), .060, .110, .014)
    forma(q(curva([(-.095, .30), (-.080, .40), (-.030, .44), (-.050, .36)])), vernice((.98, .86, .74), 0), .2305, .001, .0005)


@insegna("otranto_cometa_d_otranto")
def f():
    """La cometa, con la coda che fa da insegna."""
    scena(tela=(3.2, 1.40))
    oro, chiaro = materiale(tinta("#ffc02a"), .35, .28, tinta("#f2a01a"), (3, 3, 3), .03, acceso=.08), vernice(tinta("#fff6da", 1.15), .02)
    blu = [materiale(tinta(c), 0, .4, tinta(c2), (3, 3, 3), .03, lucido=.3) for c, c2 in (("#1f3f8a", "#1a3474"), ("#2f6ab8", "#285ca4"), ("#4a9ad8", "#3e8ac8"))]
    sx, sy = 1.03, .140
    code = (([(1.02, .47), (.40, .56), (-.40, .53), (-1.10, .60), (-1.54, .690)], [(-1.42, .46), (-.8, .34), (0, .30), (.6, .20), (1.0, .0)], 2, .0),
            ([(1.02, -.12), (.50, -.36), (-.20, -.45), (-.90, -.46), (-1.50, -.60)], [(-1.30, -.40), (-1.0, -.24), (-.2, -.14), (.5, -.02), (1.0, .2)], 1, .012),
            ([(1.04, .40), (.5, .410), (-.30, .375), (-1.0, .36), (-1.56, .24)], [(-1.36, .06), (-1.46, -.14), (-.9, -.225), (-.2, -.225), (.5, -.175), (1.04, -.05)], 0, .040))
    for su, giu, c, z in code:
        forma(margine([curva(su, False) + curva(giu, False)], 0, .012), blu[c], z, .024, .014)
    z = .0925
    testo("Cometa d'Otranto", PACIFICO, -.47, .100, z, 1.82, chiaro, "rilievo", .330, .01, piega=lambda x, y: (x, y + .020 * x))
    sotto("idee regalo", -.42, -.150, z, .86, vernice(tinta("#ffd86a", 1.12), 0), alt=.088)
    forma(margine(stella(sx, sy, .590, 5, .50, 98), 0, .050), oro, .100, .040, .030)
    zt = .2010
    for s in (-1, 1):
        lampadine([(sx + s * .085, sy + .045)], materiale(tinta("#3a2408"), 0, .15, sporco=0, lucido=1), zt, .030)
        pezzo(disco(sx + s * .150, sy - .040, .035, .025), vernice(tinta("#ff9a5a"), 0), zt)
    tubi([curva([(sx - .075, sy - .045), (sx, sy - .090), (sx + .075, sy - .045)], False)], vernice(tinta("#5a3408"), 0), zt, .011)
    for x, y, q, g in ((-1.10, .47, .042, 10), (.30, .47, .040, 5), (-.10, -.34, .042, 0), (.46, -.25, .034, 12), (-.86, -.36, .032, 0)):
        forma(margine(stella(x, y, q, 5, .42, 90 + g), 0, .002), oro, z - (0 if abs(y) < .3 else .018), .006, .004)


# ---------------------------------------------------------------- Maglie
@insegna("maglie_blums")
def f():
    """Un nastro di raso, chiuso da una rosa."""
    scena(tela=(3.2, 1.3))
    raso, dietro = materiale(tinta("#d95d86"), 0, .22, tinta("#c24470"), (1.2, 4, 2), .10, .08, lucido=.7), materiale(tinta("#8f2a50"), 0, .3, tinta("#7a2042"), (1.2, 4, 2), .10)
    onda = lambda x: .055 * math.sin(x * 2.1 + .5)
    centro = [(x / 40 * 1.16, onda(x / 40 * 1.16)) for x in range(-40, 41)]
    for s in (-1, 1):                                                                          # le code
        y0 = onda(s * 1.16)
        coda = [(s * .92, y0 - .12), (s * 1.57, y0 - .20), (s * 1.42, y0 - .385), (s * 1.57, y0 - .56), (s * .92, y0 - .46)]
        forma(margine([coda], 0, .004), raso, -.03, .012, .005)
        forma(margine([[(s * .92, y0 - .29), (s * 1.165, y0 - .30), (s * .92, y0 - .46)]], 0, .006), dietro, -.012, .012, .003)
    forma([[(x, y + .30) for x, y in centro] + [(x, y - .30) for x, y in centro[::-1]]], raso, 0, .022, .007)
    z, crema = .0365, vernice(tinta("#fff4ea", 1.1), .04)
    for d in (.262, -.262):
        tubi([[(x, y + d) for x, y in centro]], crema, z - .001, .0045)
    testo("BLUMS", ABRIL, .17, .035, z, 1.62, crema, "rilievo", .36, .06, piega=lambda x, y: (x, y + onda(x + .17)))
    testo("moda donna · uomo", JOSEFINO, .17, -.182, z, 1.40, crema, alt=.085, spazio=.10, piega=lambda x, y: (x, y + onda(x + .17)), grasso=.0012)
    verde = vernice(tinta("#4f8a4c"), .06)
    for g, x, y in ((35, -1.26, .34), (150, -1.36, .02), (-60, -1.04, .40)):
        fig("linden-leaf", x, y, .036, .26, verde, stile="rilievo", gradi=g)
    r = random.Random(2)                                                                       # la rosa, petalo su petalo
    for k, (raggio, n, c) in enumerate(((.235, 7, "#7c1430"), (.180, 6, "#951b3c"), (.125, 5, "#ad2549"), (.070, 4, "#c43459"))):
        for i in range(n):
            t = 2 * math.pi * i / n + k * .5
            forma([cerchio(-1.13 + raggio * .60 * math.cos(t), .22 + raggio * .60 * math.sin(t), raggio * .58, n=24)[:-1]], materiale(tinta(c), 0, .5, scuro(tinta(c), .8), (4, 4, 4), .04), .040 + .016 * k + .0016 * i, .006, .008)
    lampadine([(-1.13, .22)], vernice(tinta("#d8486c"), .03), .115, .034)


@insegna("maglie_nirs")
def f():
    """Una scarpa da ginnastica."""
    scena(tela=(3.2, 1.46))
    rosso, bianco, gomma = materiale(tinta("#d0242a"), 0, .5, tinta("#b51b20"), (12, 12, 12), .12, .2), materiale(BIANCO, 0, .45, tinta("#e4dfd2"), (4, 4, 4), .18), materiale(tinta("#efe9da"), 0, .6, tinta("#d9d0bb"), (5, 5, 5), .28)
    sopra = curva([(-1.40, -.32), (-1.46, -.20), (-1.45, .02), (-1.40, .34), (-1.33, .60), (-1.10, .67), (-.92, .56), (-.72, .47), (-.48, .50), (-.28, .58), (-.10, .53), (.30, .30), (.72, .12), (1.14, .02), (1.42, -.10), (1.48, -.24), (1.44, -.32), (.70, -.33), (-.70, -.33)])
    forma(margine([sopra], 0, .030), rosso, 0, .055, .018)
    suola = curva([(-1.52, -.30), (-1.50, -.225), (-1.36, -.265), (0, -.265), (1.10, -.265), (1.40, -.215), (1.56, -.27), (1.56, -.40), (1.46, -.505), (1.10, -.53), (.30, -.515), (-.30, -.53), (-1.30, -.535), (-1.50, -.47)])
    forma(margine([suola], 0, .025), gomma, .0, .085, .018)
    tubi([[(x / 20 * 1.47, -.385 - .008 * math.cos(x / 3)) for x in range(-20, 21)]], vernice(tinta("#d0242a"), .1), .121, .012)
    z = .0915
    punta = margine([curva([(.93, -.255), (.98, -.10), (1.12, .015), (1.44, -.105), (1.50, -.255)])], 0, .004)
    forma(punta, bianco, z - .004, .006, .004)
    tallone = curva([(-1.40, -.24), (-1.44, -.02), (-1.375, .30), (-1.22, .20), (-1.17, -.24)])
    forma([tallone], bianco, z - .004, .006, .004)
    linguetta = [(-.43, .43), (-.30, .52), (-.10, .475), (.30, .245), (.66, .095), (.58, -.015), (.22, .125), (-.20, .335)]
    forma(margine([linguetta], 0, .02), bianco, z - .004, .006, .004)
    for k in range(6):                                                                           # i lacci
        x, y = -.22 + .145 * k, .440 - .068 * k
        tubi([[(x - .075, y - .125), (x + .060, y + .035)]], vernice(tinta("#2a2a30"), .05), z + .020, .017)
        lampadine([(x - .075, y - .125), (x + .060, y + .035)], materiale((.6, .6, .62), 1, .3), z + .012, .016)
    cuc = vernice(tinta("#ffd9d0"), .05)
    for riga in ([(-1.30, .55), (-1.12, .61), (-.94, .50), (-.72, .405), (-.50, .43)],):
        q = curva(riga, False, 10)
        tubi([[q[i], q[i + 1]] for i in range(0, len(q) - 1, 2)], cuc, z, .0045)
    testo("NIRS", ARCHIVO, -.31, -.070, z, 1.22, bianco, "rilievo", .30, .03, gradi=0)
    sotto("scarpe · borse", 0, -.460, .1215, .98, vernice(tinta("#2a2a30"), .04), alt=.085)


@insegna("maglie_candido_1860")
def f():
    scena()
    z, nero = lastra((.88, .87, .84), (.30, .30, .32), 2.95), materiale((.015, .015, .017), 0, .3, sporco=.03, lucido=.3)
    fig("laurels", -1.06, .01, z, .52, vernice(tinta("#8a6420")))
    testo("1860", PLAYFAIR, -1.06, .0, z + .002, .25, nero, alt=.12)
    testo("CANDIDO", PLAYFAIR, .32, .06, z, 1.80, nero, "rilievo", .32, .08)
    sotto("moda donna · uomo", .32, -.24, z, 1.10, nero, JOSEFINO, .075, .12)


@insegna("maglie_della_libelta")
def f():
    """Una bandiera al vento, col nome che va su e giù con lei."""
    scena(tela=(3.2, 1.46))
    asta = legno(tinta("#7c5230"), tinta("#54331a"), .2)
    tubi([[(-1.50, -.56), (-1.50, .66)]], asta, .03, .030)
    lampadine([(-1.50, .685)], ottone(), .03, .045)
    onda = lambda x: .075 * math.sin(x * 2.7 + 1.2) * min(1, (x + 1.5) / .6 + .25)
    fette = [(-1.46, -.47, "#1f7a43"), (-.47, .55, "#f4efe0"), (.55, 1.55, "#c02b28")]
    for a, b, c in fette:
        xs = [a + (b - a) * k / 24 for k in range(25)]
        forma([[(x, .52 + onda(x)) for x in xs] + [(x, -.42 + onda(x)) for x in xs[::-1]]], materiale(tinta(c), 0, .8, scuro(tinta(c), .80), (3.2, .5, 2), .16, .3), 0, .014, .003)
    z, verde = .0215, vernice(tinta("#14532c"), .04)
    segui = lambda cx: (lambda x, y: (x, y + onda(x + cx)))
    crema = vernice(tinta("#fff6e0", 1.1), .04)
    testo("Caffè", OLEO, 0, .345, z, .70, vernice(tinta("#a3201c"), .04), alt=.20, piega=segui(0))
    testo("della Libertà", LOBSTER, .03, .040, z, 2.62, verde, "rilievo", .40, contorno=(crema, .030), piega=segui(.03))
    for x, t, c in ((-.93, "caffè", crema), (.04, "cornetti", verde), (1.05, "pasticciotti", crema)):
        testo(t, POPPINS, x, -.285, z, .76, c, alt=.115, spazio=.03, piega=segui(x), grasso=.0012)
    for y in (.42, -.33):
        tubi([[(-1.50, y + onda(-1.46)), (-1.44, y + onda(-1.44))]], vernice(tinta("#e8dcc0"), .1), .05, .012)


@insegna("maglie_magrio")
def f():
    """Il gelato magro: lettere strette strette, col metro da sarta attorno."""
    scena(tela=(3.2, 1.46))
    menta, rosa = materiale(tinta("#5cc9b0"), 0, .28, tinta("#45b39a"), (3, 3, 3), .12, lucido=.5), materiale(tinta("#f0648c"), 0, .28, tinta("#dc4f78"), (3, 3, 3), .12, lucido=.5)
    crema = vernice(tinta("#fff8e8", 1.1), .05)
    pezzi = [lettere(testo=c, font=ANTON, larg=.60, alt=.92, spazio=0, peso=700, tondo=.0015, allarga=0.) for c in "MAGRIO"]
    larghe = [2 * max(q[0] for b in a for q in b) for a in pezzi]
    x, messe = -(sum(larghe) + .055 * 5) / 2, []
    for a, l in zip(pezzi, larghe):
        messe.append([[(p + x + l / 2, q + .13) for p, q in b] for b in a])
        x += l + .055
    fondo = margine([max(a, key=len) if len(a) < 2 else max(a, key=lambda b: max(q[0] for q in b) - min(q[0] for q in b)) for a in messe], .030, .004, True)
    forma(fondo, crema, 0, .014, .004)
    for i, a in enumerate(messe):
        pezzo(a, menta if i % 2 else rosa, .008, "scatola")
    giallo, nero = materiale(tinta("#f7cf3a"), 0, .5, tinta("#e8b82a"), (3, 3, 3), .10), vernice(tinta("#2a2018"), .03)
    metro = [(-1.55 + 3.10 * k / 90, .02 + .055 * math.sin(k / 90 * 2 * math.pi * 1.5 + .4)) for k in range(91)]
    forma([[(x, y + .070) for x, y in metro] + [(x, y - .070) for x, y in metro[::-1]]], giallo, .072, .006, .002)
    for k in range(1, 90):
        (x, y), h = metro[k], .055 if k % 5 == 0 else .030
        pezzo([[(x - .0035, y + .066), (x + .0035, y + .066), (x + .0035, y + .066 - h), (x - .0035, y + .066 - h)]], nero, .0825)
    for j in range(17):
        x, y = metro[5 * (j + 1)]
        testo(str((j + 1) * 5), OSWALD, x, y - .030, .0825, .10, nero, alt=.048, peso=600)
    for s in (0, 90):
        forma([[(metro[s][0] + p, metro[s][1] + q) for p, q in rett(.045, .155, .004)]], ottone(), .070, .012, .003)
    forma([[(p, q - .455) for p, q in rett(1.55, .19, .095)]], menta, 0, .018, .006)
    sotto("gelati · spumoni", 0, -.457, .0305, 1.18, vernice(tinta("#fff8e8", 1.1), .03), alt=.098)


@insegna("maglie_vittoria_1964")
def f():
    """Il televisore di casa, anno 1964."""
    scena(tela=(3.2, 1.46))
    noce, oro = legno(tinta("#8a5428"), tinta("#5a3214"), .12), ottone(.05)
    tubi([[(.02, .46), (-.52, .715)], [(.10, .46), (.66, .715)]], oro, .0, .009)
    lampadine([(-.52, .710), (.66, .710)], oro, .0, .017)
    forma([cerchio(.06, .455, .13, .075, 24, 0, 180)], noce, .0, .05, .010)
    for s in (-1, 1):
        forma(margine([[(s * 1.02, -.40), (s * 1.12, -.40), (s * 1.24, -.550), (s * 1.19, -.550)]], 0, .008), noce, .0, .04, .010)
    forma([sposta([rett(3.06, .900, .075)], 0, .025)[0]], noce, .010, .080, .020)
    z = .1305
    vetro = margine([curva([(-1.40, .32), (-.45, .375), (.62, .32), (.70, .02), (.62, -.28), (-.45, -.335), (-1.40, -.28), (-1.47, .02)], True, 10)], 0, .02)
    forma(margine(vetro, .036), oro, z - .004, .006, .006)
    forma(margine(vetro, .012), materiale((.02, .02, .022), 0, .3, sporco=0), z + .008, .006, .003)
    fosforo = materiale(tinta("#b9d4cc"), 0, .06, tinta("#8fb4ac"), (1.4, 1.8, 2), 0, lucido=1, acceso=.45)
    forma(vetro, fosforo, z + .014, .006, .010)
    zz = z + .0405
    righe = vernice(tinta("#9dbfb6"), 0)
    for k in range(15):
        y = -.26 + .040 * k
        pezzo([rett(1.96 - .20 * abs(y / .3)**3, .006, .001)], righe, zz, x=-.385, y=y)
    nero = vernice(tinta("#14201e"), 0)
    testo("Vittoria", OLEO, -.385, .125, zz + .0018, 1.62, nero, "rilievo", .330)
    testo("1964", OSWALD, -.80, -.155, zz + .0018, .56, nero, "rilievo", .180, .06, 700)
    sotto("moda donna · uomo", .08, -.165, zz + .0018, .98, nero, alt=.082)
    forma([sposta([rett(.60, .74, .03)], 1.13, .025)[0]], materiale(tinta("#e8d6b0"), 0, .5, tinta("#d8c294"), (3, 3, 3), .08), z - .002, .006, .003)
    zt = z + .0105
    for y in (.265, .055):                                                                 # le due manopole
        forma(disco(1.13, y, .098), oro, zt, .010, .008)
        forma(disco(1.13, y, .070), noce, zt + .026, .020, .012)
        pezzo([rett(.010, .060, .002)], vernice(CREMA, 0), zt + .0705, x=1.13, y=y + .030)
    for k in range(6):
        forma([rett(.46, .016, .006)], materiale(tinta("#5a3214"), 0, .6, sporco=0), zt, .004, .002, 1.13, -.110 - .036 * k)


@insegna("maglie_mardinucci")
def f():
    """Un cornetto appena sfornato."""
    scena(tela=(3.2, 1.36))
    r = random.Random(6)
    sfoglia = [materiale(tinta(a), 0, .45, tinta(b), (3, 9, 3), .03, .5, lucido=.5) for a, b in (("#e2a04a", "#b8691f"), ("#d8923c", "#a85c18"))]
    linea = lambda t: (1.34 * t, .130 - .40 * t * t)
    grosso = lambda t: .420 * (1 - .70 * abs(t)**2.3)

    def taglio(t, d=0.):
        """I due bordi del cornetto al punto t (da -1 a 1), di traverso alla linea."""
        x, y = linea(t)
        a = math.atan2(-.80 * t, 1.34)
        h = grosso(t) + d
        return (x - h * math.sin(a), y + h * math.cos(a)), (x + h * math.sin(a), y - h * math.cos(a))

    tt = [-1.08, -.80, -.56, -.36, -.18, .18, .36, .56, .80, 1.08]
    for i in sorted(range(9), key=lambda i: -abs(i - 4)):
        a, b = tt[i], tt[i + 1]
        passi = [a - (.05 if i > 4 else 0) + (b - a + .05) * k / 8 for k in range(9)]
        gonfio = lambda k: .030 * math.sin(math.pi * k / 8)
        su, giu = [taglio(t, gonfio(k))[0] for k, t in enumerate(passi)], [taglio(t, gonfio(k))[1] for k, t in enumerate(passi)]
        forma(margine([su + giu[::-1]], -.012, .035), sfoglia[i % 2], .006 * (4 - abs(i - 4)), .030, .040)
    z = .1365
    bruno, crema = vernice(tinta("#5e2408"), .02), vernice(tinta("#fff2d2", 1.15), .02)
    zucchero = vernice((1, .99, .96), 0)
    for i in range(130):
        t = r.uniform(-.85, .85)
        (x0, y0), (x1, y1) = taglio(t)
        k = r.uniform(.05, .22) if abs(t) < .62 else r.uniform(.12, .85)
        pezzo(disco(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, r.uniform(.004, .011)), zucchero, z - .006 * (0 if abs(t) < .3 else min(4, abs(t) * 5)) + .001)
    testo("Pasticceria", OLEO, 0, .375, z + .002, .86, bruno, alt=.145, contorno=(crema, .018))
    testo("Mardinucci", LOBSTER, 0, .110, z + .003, 2.02, bruno, "rilievo", .345, contorno=(crema, .028))
    forma([rett(1.92, .155, .076)], bruno, .0, .018, .006, 0, -.440)
    sotto("pasticciotti · dolci salentini", 0, -.442, .0305, 1.62, crema, alt=.088)


@insegna("maglie_pebe")
def f():
    """Il macinapepe, che perde i grani."""
    scena(tela=(3.2, 1.1))
    noce, acciaio = legno(tinta("#a85a2c"), tinta("#7a3a16"), .10), materiale((.72, .72, .74), .8, .22, sporco=.05)
    intero = lambda p: [curva(p, False) + [(x, -y) for x, y in curva(p, False)[::-1]]]
    corpo = [(-1.20, .33), (-1.12, .375), (-.95, .375), (-.70, .325), (-.35, .300), (.02, .310), (.28, .365), (.44, .375), (.52, .325)]
    testa = [(.62, .26), (.70, .335), (.88, .365), (1.06, .315), (1.20, .20), (1.27, .13)]
    forma(margine(intero(corpo), 0, .015), noce, .0, .040, .050)
    forma(margine(intero(testa), 0, .015), noce, .0, .040, .050)
    forma([rett(.090, .50, .010)], acciaio, .02, .070, .012, .570, 0)
    lampadine([(1.375, 0)], acciaio, .07, .095)
    forma([rett(.075, .60, .010)], acciaio, .02, .070, .012, -1.235, 0)
    for x in (-1.02, .36):
        for d in (-.018, .018):
            tubi([[(x + d, -.350), (x + d, .350)]], vernice(tinta("#5a2a10"), 0), .1385, .006)
    z, crema = .1425, vernice(tinta("#fff0cc", 1.15), .02)
    testo("PEBÈ", TITAN, -.335, .055, z, 1.12, crema, "rilievo", .365, .03, contorno=(vernice(tinta("#4a1c0a"), 0), .018))
    sotto("cucina salentina", -.335, -.200, z, 1.02, crema, alt=.080)
    grano, r = materiale(tinta("#2a1c16"), 0, .8, tinta("#4a352a"), (30, 30, 30), 0, .8), random.Random(13)
    lampadine([(-1.30 - r.uniform(.03, .24), r.uniform(-.50, .24) * (1 if i % 3 else .6)) for i in range(26)], grano, .05, .024)


@insegna("maglie_venditre")
def f():
    """Mezza roulette, con la pallina sul ventitré."""
    scena(tela=(3.2, 1.46))
    mogano, oro, verde = legno(tinta("#6e2c16"), tinta("#54200e"), .08, lucido=.8), ottone(.03), materiale(tinta("#0f6a40"), 0, .8, tinta("#0c5a36"), (8, 8, 8), .05, .15)
    rosso, nero, crema = materiale(tinta("#c01c1c"), 0, .25, sporco=.03, lucido=.6), materiale(tinta("#1c1a1c"), 0, .25, sporco=.03, lucido=.6), vernice(tinta("#fff6e2", 1.1), 0)
    ex, y0, meta = 1.22, -.53, lambda R, da=0, a=180, n=60: [(1.22 * R * math.cos(math.radians(da + (a - da) * i / n)), -.53 + R * math.sin(math.radians(da + (a - da) * i / n))) for i in range(n + 1)]
    forma([meta(1.21)], mogano, .0, .050, .018)
    forma([meta(1.115)], oro, .060, .028, .004)
    numeri = (6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20)
    rossi = {27, 36, 30, 23, 5, 16, 1}
    passo = 180 / len(numeri)
    for k, n in enumerate(numeri):
        a = 180 - passo * (k + .5)
        fuori, dentro = meta(1.095, a - passo / 2 + .35, a + passo / 2 - .35, 8), meta(.885, a - passo / 2 + .45, a + passo / 2 - .45, 8)
        forma([fuori + dentro[::-1]], rosso if n in rossi else nero, .0885, .006, .003)
        px, py = meta(.995, a, a, 1)[0]
        testo(str(n), ALFA, px, py, .1010, .165, crema, alt=.105, gradi=math.degrees(math.atan2(py - y0, px)) - 90)
    forma([meta(.870)], oro, .0885, .012, .006)
    forma([meta(.835)], verde, .100, .012, .004)
    a = 180 - passo * 7.5
    lampadine([meta(.835, a, a, 1)[0]], materiale((1, 1, 1), 0, .08, sporco=0, lucido=1), .150, .050)
    z = .1205
    testo("VENTITRÉ", ABRIL, 0, -.120, z, 1.60, crema, "rilievo", .340, .03)
    sotto("cucina salentina", 0, -.375, z, 1.36, vernice(tinta("#ffd97a", 1.1), 0), alt=.100)


@insegna("maglie_sarapanda")
def f():
    """Un panda sdraiato, che mangia il bambù."""
    scena(tela=(3.2, 1.36))
    bianco, nero = materiale(tinta("#fbf8f0", 1.12), 0, .9, tinta("#efe9da"), (8, 8, 8), .03, .4), materiale(tinta("#26231f"), 0, .85, tinta("#1c1a17"), (8, 8, 8), .02, .4)
    corpo = curva([(-1.02, .02), (-.84, .27), (-.30, .390), (.40, .400), (1.00, .300), (1.30, .02), (1.24, -.30), (.90, -.460), (-.60, -.460), (-.96, -.32)])
    for x0, y0, x1, y1 in ((1.10, -.36, 1.44, -.40), (.92, -.44, 1.16, -.49)):                 # le zampe di dietro
        forma(margine([rett(.52, .22, .10)], 0, .004) and sposta([rett(.52, .22, .105)], (x0 + x1) / 2, (y0 + y1) / 2 + .02), nero, .030 + (.05 if x0 < 1 else 0), .030, .035)
    forma([corpo], bianco, .0, .060, .045)
    verde = [materiale(tinta(c), 0, .35, tinta("#5f9a2c"), (3, 14, 3), .05) for c in ("#8abf3a", "#6fa82e")]
    tubi([[(-1.52, -.46), (-1.06, .20)]], verde[0], .235, .034)
    for t in (.30, .62, .92):
        tubi([[(-1.52 + .46 * t - .010, -.46 + .66 * t - .014), (-1.52 + .46 * t + .010, -.46 + .66 * t + .014)]], verde[1], .235, .043)
    for x, y, g in ((-1.42, -.28, 165), (-1.30, -.14, 150), (-1.44, -.32, 200)):
        forma(margine(sposta(gira([curva([(0, 0), (.10, .040), (.24, 0), (.10, -.040)])], g), x, y), 0, .004), verde[1], .245, .004, .004)
    cx, cy = -1.05, .245
    for s in (-1, 1):
        forma(disco(cx + s * .285, cy + .275, .118), nero, .070, .030, .030)
    forma([curva([(cx, cy + .325), (cx + .25, cy + .27), (cx + .395, cy + .03), (cx + .31, cy - .22), (cx, cy - .335), (cx - .31, cy - .22), (cx - .395, cy + .03), (cx - .25, cy + .27)])], bianco, .100, .040, .045)
    zt = .2305
    for s in (-1, 1):
        pezzo(sposta(gira(disco(0, 0, .076, .102), -s * 32), cx + s * .150, cy + .035), nero, zt)
        pezzo(disco(cx + s * .138, cy + .050, .030), vernice((.96, .96, .92), 0), zt + .0018)
        pezzo(disco(cx + s * .130, cy + .048, .017), nero, zt + .0036)
    forma([curva([(cx - .058, cy - .070), (cx, cy - .055), (cx + .058, cy - .070), (cx, cy - .125)])], nero, zt, .008, .006)
    tubi([curva([(cx - .085, cy - .165), (cx - .040, cy - .190), (cx, cy - .145), (cx + .040, cy - .190), (cx + .085, cy - .165)], False)], nero, zt + .004, .009)
    forma(sposta(gira([rett(.62, .200, .098)], -30), -.93, -.235), nero, .250, .030, .035)                                  # il braccio sul bambù
    z, rosso = .1505, vernice(tinta("#c8281e"), .02)
    testo("SARAPANDA", TITAN, .325, .080, z + .001, 1.84, rosso, "rilievo", .380, .01)
    sotto("moda donna · uomo", .36, -.225, z + .001, 1.34, vernice(tinta("#26231f"), 0), alt=.100)


@insegna("maglie_camomirra")
def f():
    """La bustina della camomilla, col filo e il cartellino."""
    scena(tela=(3.2, 1.36))
    carta, fiori_ = materiale(tinta("#f3e3b8", 1.08), 0, .7, tinta("#e2c27a"), (3.5, 3.5, 3.5), .06, .10), materiale(tinta("#d8a83c"), 0, .9, tinta("#a8741c"), (22, 22, 22), .10, .6)
    busta = [(-1.50, -.52), (1.02, -.52), (1.02, .24), (.78, .42), (-1.26, .42), (-1.50, .24)]
    forma(margine([busta], 0, .015), carta, .0, .020, .012)
    forma(margine([[(-1.42, -.44), (.94, -.44), (.94, -.305), (.5, -.335), (0, -.300), (-.5, -.340), (-1.0, -.305), (-1.42, -.330)]], 0, .015), fiori_, .038, .004, .003)
    pezzo([[(-1.38, .235), (.90, .235), (.90, .230), (-1.38, .230)]], vernice(tinta("#c8a860"), 0), .0445)
    forma([rett(.150, .026, .008)], materiale((.7, .7, .73), .6, .25, sporco=0), .045, .006, .004, -.24, .330)
    z = .0445
    filo = vernice(tinta("#fffaf0", 1.1), 0)
    tubi([curva([(-.24, .330), (.10, .600), (.62, .640), (1.12, .520), (1.29, .200)], False)], materiale(tinta("#b8a070"), 0, .7, sporco=0), .062, .0095)
    rosa = materiale(tinta("#d8432e"), 0, .5, sporco=.04)
    forma(sposta(gira([rett(.440, .560, .03)], -5), 1.31, -.080), rosa, .060, .008, .003)
    pezzo(sposta(gira(telaio(.390, .510, .02, .008), -5), 1.31, -.080), filo, .0745)
    for t, y in (("moda", .055), ("donna", -.080), ("uomo", -.215)):
        testo(t, POPPINS, 1.31 + (y + .08) * .087, y, .0745, .340, filo, alt=.105, gradi=-5, grasso=.0015)
    testo("Camomirra", LOBSTER, -.24, -.020, z + .001, 2.22, vernice(tinta("#7a4a10"), .02), "rilievo", .400, .01, contorno=(vernice(tinta("#fffaf0", 1.1), .02), .022))
    petali, cuore = materiale(tinta("#fffdf6", 1.15), 0, .6, sporco=0), materiale(tinta("#f4b81c"), 0, .7, tinta("#dc9a10"), (30, 30, 30), 0, .5)
    for x, y, q, g in ((-1.30, .255, .150, 0), (-1.04, .345, .105, 14), (.80, -.330, .130, 8), (.56, -.420, .090, 20), (-1.34, -.400, .110, 5)):
        fiore(x, y, q, petali, cuore, .058, 11, g)


@insegna("maglie_terraveccia")
def f():
    """Terra così vecchia che c'erano ancora i dinosauri."""
    scena(tela=(3.2, 1.46))
    pelle, chiaro, scuro_, nero = materiale(tinta("#4f8f86"), 0, .7, tinta("#3a756e"), (6, 6, 6), .05, .45), materiale(tinta("#c8dcb8"), 0, .7, sporco=.03), materiale(tinta("#2f5f5a"), 0, .7, sporco=.03, rilievo=.3), vernice((.02, .02, .02), 0)
    for x, d in ((-.56, 1), (-.30, 0), (.40, 0), (.66, 1)):
        forma(margine([curva([(x - .13, -.10), (x + .14, -.10), (x + .115, -.36), (x + .150, -.505), (x - .125, -.505), (x - .105, -.36)])], 0, .008), scuro_ if d else pelle, .0 if d else .060, .050, .030)
        if not d:
            for k in range(3):
                forma(disco(x - .06 + .075 * k, -.488, .026, .020), chiaro, .160, .006, .008)
    corpo = curva([(-1.54, .02), (-1.30, .07), (-1.02, .16), (-.66, .32), (-.20, .400), (.30, .370), (.66, .300), (.88, .38), (1.00, .52), (1.12, .610), (1.30, .635), (1.46, .585), (1.530, .500), (1.49, .435), (1.34, .425), (1.22, .38), (1.14, .22), (1.02, -.02), (.80, -.20), (.30, -.310), (-.30, -.305), (-.74, -.20), (-1.06, -.05), (-1.32, .0)])
    cresta = materiale(tinta("#e08a3a"), 0, .6, sporco=.03)
    for k in range(12):                                                                       # la cresta
        x = -1.12 + .165 * k
        su = da_a(corpo, x)[1]
        h = .050 + .050 * math.sin(math.pi * (k + 1) / 13)
        forma(margine([curva([(x - .062, su - .03), (x + .062, su - .03), (x + .030, su + h), (x - .030, su + h)])], 0, .010), cresta, .030, .034, .012)
    forma(margine([corpo], 0, .006), pelle, .050, .055, .045)
    z = .1955
    lampadine([(1.300, .555)], vernice((1, 1, .95), 0), z - .008, .036)
    lampadine([(1.312, .553)], nero, z + .020, .020)
    pezzo(disco(1.465, .545, .012), nero, z)
    tubi([curva([(1.505, .490), (1.41, .475), (1.32, .500)], False)], nero, z, .008)
    for x, y, q in ((-1.12, .06, .036), (-.94, .12, .040), (.98, .30, .040), (1.08, .40, .032), (.94, .10, .036), (1.10, .51, .024), (-1.26, .04, .024)):
        forma(disco(x, y, q, q * .8), scuro_, z - .002, .003, .003)
    testo("TERRAVECCIA", RYE, -.05, .090, z + .001, 1.72, vernice(tinta("#fff2cc", 1.12), .02), "rilievo", .275, .01, grasso=.004, contorno=(vernice(tinta("#1f423e"), 0), .016))
    sotto("moda donna · uomo", -.05, -.150, z + .001, 1.24, vernice(tinta("#ffe09a", 1.1), 0), alt=.092)
    verde = [materiale(tinta(c), 0, .6, sporco=.03) for c in ("#4f8f34", "#6aa83a")]
    for x, k in ((-1.30, 1.), (1.28, .9)):                                                    # le felci
        for j, a in enumerate((150, 120, 90, 60, 30)):
            forma(margine(sposta(gira([curva([(0, -.012), (.12 * k, -.030), (.27 * k, 0), (.12 * k, .030), (0, .012)])], a), x, -.500), 0, .007), verde[j % 2], .020 + .012 * (j % 3), .006, .006)
    forma(margine([curva([(-1.52, -.500), (-.8, -.480), (0, -.492), (.8, -.480), (1.52, -.500), (1.50, -.545), (-1.50, -.545)])], 0, .014), materiale(tinta("#8a5a30"), 0, .9, sporco=.06, rilievo=.4), .100, .040, .012)


@insegna("maglie_plimigi")
def f():
    """Lo skateboard."""
    scena(tela=(3.2, 1.20))
    legno_, bordo_, ruota, ferro_ = materiale(tinta("#28a0a8"), 0, .25, tinta("#1c868e"), (2, 2, 2), .05, lucido=.7), [materiale(tinta(c), 0, .5, sporco=.03) for c in ("#f2c89a", "#d8402a", "#f2c89a")], materiale(tinta("#ff8a1e"), 0, .3, tinta("#f2761a"), (2, 2, 2), .03, lucido=.5), materiale((.62, .63, .67), .7, .25, sporco=.05)
    y0 = .120
    tavola_ = curva([(-1.52, y0 + .10), (-1.44, y0 + .28), (-1.20, y0 + .345), (-.6, y0 + .335), (0, y0 + .330), (.6, y0 + .335), (1.20, y0 + .345), (1.44, y0 + .28), (1.52, y0 + .10), (1.52, y0 - .10), (1.44, y0 - .28), (1.20, y0 - .345), (.6, y0 - .335), (0, y0 - .330), (-.6, y0 - .335), (-1.20, y0 - .345), (-1.44, y0 - .28), (-1.52, y0 - .10)])
    for x in (-.92, .92):                                                                     # carrelli e ruote
        forma(margine([[(x - .17, y0 - .30), (x + .17, y0 - .30), (x + .08, y0 - .44), (x - .08, y0 - .44)]], 0, .010), ferro_, .020, .070, .015)
        for d in (-.165, .165):
            forma(disco(x + d, y0 - .485, .140), ruota, .030, .080, .030)
            forma(disco(x + d, y0 - .485, .060), ferro_, .1685, .006, .006)
            lampadine([(x + d, y0 - .485)], materiale((.1, .1, .11), 0, .4, sporco=0), .186, .020)
    for k, m in enumerate(bordo_):                                                            # gli strati di legno
        forma([[(x, y - .034 + .011 * k) for x, y in tavola_]], m, .040 + .022 * k, .016, .003)
    forma([tavola_], legno_, .106, .024, .010)
    z = .1505
    for k, c in enumerate(("#ffd83a", "#ff8a1e", "#e83a5a")):                                  # le saette dipinte
        a = margine([tavola_], -.028, .004)
        for s in (-1, 1):
            zig = [(s * (1.20 + .085 * k), 1), (s * (1.10 + .085 * k), y0 + .02), (s * (1.20 + .085 * k), y0 + .02), (s * (1.06 + .085 * k), -1), (s * (1.145 + .085 * k), -1), (s * (1.285 + .085 * k), y0 + .02), (s * (1.185 + .085 * k), y0 + .02), (s * (1.285 + .085 * k), 1)]
            fuori = margine(a, 0, .001, meno=[zig[::s]])
            pezzo(margine(a, 0, .002, meno=fuori), vernice(tinta(c), .03), z)
    for x in (-.92, .92):
        for dx in (-.045, .045):
            for dy in (.225, .285):
                lampadine([(x + dx, y0 + dy)], ferro_, z + .002, .014)
    testo("PLIMIGI", FREDOKA, 0, y0 + .040, z + .001, 1.80, vernice(tinta("#fffaf0", 1.12), .02), "gonfia", .370, .05, contorno=(vernice(tinta("#0f4a50"), 0), .026))
    sotto("scarpe · borse", 0, y0 - .235, z + .001, 1.00, vernice(tinta("#fff0b8", 1.1), 0), alt=.095)


@insegna("maglie_intimissimo")
def f():
    """Il paravento: dietro qualcuno si sta cambiando."""
    scena(tela=(3.2, 1.46))
    tele = [materiale(tinta(c), 0, .7, tinta(c2), (3, 3, 3), .05, .1) for c, c2 in (("#d87a94", "#cc6c88"), ("#c2607e", "#b45472"))]
    noce, fiori, crema = legno(tinta("#7a4220"), tinta("#5e3014"), .08), [vernice(tinta(c), 0) for c in ("#ffe2ea", "#ffd0a8")], vernice(tinta("#fff4e8", 1.12), .02)
    w, y0, y1 = .745, -.430, .440
    for k in range(4):
        x = (k - 1.5) * w
        s = 1 if k % 2 else -1
        a, b = (.030, -.022) if s > 0 else (-.022, .030)                                        # le ante sono messe a zig zag
        anta = [(x - w / 2 + .012, y0 + a), (x + w / 2 - .012, y0 + b)] + [(x + w / 2 - .012 - (w - .024) * j / 12, y1 + b + (a - b) * j / 12 + .115 * math.sin(math.pi * j / 12)) for j in range(13)]
        forma(margine([anta], 0, .006), noce, .0, .050, .014)
        forma(margine([anta], -.050, .010), tele[k % 2], .060, .014, .005)
        for px in (x - w / 2 + .05, x + w / 2 - .05):
            forma([rett(.055, .110, .010)], noce, .0, .050, .012, px, y0 - .030)
    z = .0850
    r = random.Random(6)
    for k in range(4):
        x = (k - 1.5) * w
        for dx, dy in ((-.20, .30), (.16, .36), (-.02, -.30), (.22, -.26), (-.22, -.24)):
            if k in (1, 2) and dy < 0:
                continue
            fiore(x + dx, dy + .04, .046, fiori[(k + (dy > 0)) % 2], vernice(tinta("#f2c23a"), 0), z, 6, r.uniform(0, 60))
    testo("INTIMISSIMO", OLEO, 0, .050, z + .004, 2.72, crema, "rilievo", .330, .01, contorno=(vernice(tinta("#5a1830"), 0), .022))
    sotto("moda donna · uomo", 0, -.265, z + .004, 1.36, crema, alt=.098)
    calza = [vernice(tinta(c), .02) for c in ("#2a1a2a", "#fff2ea")]                              # i vestiti buttati sopra
    for x, g in ((-1.36, 0), (-1.24, 6)):
        forma(margine(sposta(gira([[(a * .86, b * .74) for a, b in curva([(-.050, .10), (.050, .10), (.045, -.12), (.050, -.26), (.120, -.305), (.110, -.350), (-.020, -.350), (-.045, -.26), (-.040, -.12)])]], g), x, .530), 0, .004), calza[0], .090 + .012 * (g > 0), .006, .005)
    forma([curva([(.86, .640), (1.24, .650), (1.27, .56), (1.22, .33), (1.10, .24), (1.00, .32), (.92, .27), (.84, .36), (.82, .56)])], materiale(tinta("#3a9aa8"), 0, .8, tinta("#2c8492"), (4, 4, 4), .02, .4), .080, .016, .014)
    for x in (.93, 1.06, 1.17):
        tubi([curva([(x, .62), (x + .02, .46), (x - .01, .36)], False)], materiale(tinta("#256f7a"), 0, .8, sporco=0), .124, .007)
    forma([curva([(-.20, .600), (.20, .600), (.26, .575), (.20, .555), (-.20, .555), (-.26, .575)])], materiale(tinta("#e8c070"), 0, .8, sporco=.03), .090, .010, .008)      # il cappello
    forma([curva([(-.13, .595), (-.11, .690), (0, .710), (.11, .690), (.13, .595)])], materiale(tinta("#e8c070"), 0, .8, sporco=.03), .088, .012, .010)
    pezzo([rett(.235, .024, .002)], vernice(tinta("#b02a4a"), 0), .1215, y=.612)
    pelle = materiale(tinta("#d8946a"), 0, .5, sporco=.02)
    for x, s in ((.24, 1), (.46, 1)):                                                         # i piedi che spuntano sotto
        forma([curva([(x - .035, y0 + .02), (x + .035, y0 + .02), (x + .040, y0 - .055), (x + .125, y0 - .085), (x + .120, y0 - .112), (x - .035, y0 - .112), (x - .042, y0 - .05)])], pelle, -.010, .020, .012)


@insegna("maglie_rahu")
def f():
    """Il nome scritto con una stringa, passata negli occhielli."""
    scena(tela=(3.2, 1.40))
    cuoio, bordo_, ott, buio = materiale(tinta("#9a5526"), 0, .5, tinta("#7e4018"), (4, 4, 4), .12, .35, lucido=.25), materiale(tinta("#6a3412"), 0, .6, sporco=.08), ottone(.05), vernice((.02, .015, .01), 0)
    stringa = materiale(tinta("#fbf4e2", 1.15), 0, .9, tinta("#e2d4b4"), (40, 40, 40), .02, .5)
    y0 = .100
    pelle = curva([(-1.50, y0 + .10), (-1.46, y0 + .44), (-1.20, y0 + .52), (-.4, y0 + .53), (.4, y0 + .53), (1.20, y0 + .52), (1.46, y0 + .44), (1.50, y0 + .10), (1.50, y0 - .16), (1.44, y0 - .44), (1.18, y0 - .525), (.4, y0 - .53), (-.4, y0 - .53), (-1.18, y0 - .525), (-1.44, y0 - .44), (-1.50, y0 - .16)])
    forma([pelle], bordo_, .0, .030, .012)
    forma(margine([pelle], -.018, .01), cuoio, .040, .012, .010)
    z = .0725
    for q in (.050, .066):
        cuciture(margine([pelle], -q, .01)[0], vernice(tinta("#f0c88a"), 0), z, .060, .008)
    W, H, fori = .43, .56, []
    def tratto(x, pts, morbida=False):
        p = [(x + a * W, y0 + .035 + (b - .5) * H) for a, b in pts]
        fori.extend((p[0], p[-1]))
        tubi([curva(p, False) if morbida else p], stringa, z + .034, .046)
    tratto(-1.21, [(0, 0), (0, 1)])                                                            # R
    tratto(-1.21, [(0, 1), (.60, 1.0), (.98, .76), (.62, .50), (0, .47)], True)
    tratto(-1.21, [(.36, .47), (1, 0)])
    tratto(-.56, [(0, 0), (.50, 1)])                                                           # A
    tratto(-.56, [(.50, 1), (1, 0)])
    tratto(-.56, [(.20, .36), (.80, .36)])
    tratto(.10, [(0, 0), (0, 1)])                                                              # H
    tratto(.10, [(1, 0), (1, 1)])
    tratto(.10, [(0, .5), (1, .5)])
    tratto(.76, [(0, 1), (.0, .40), (.18, .06), (.5, -.03), (.82, .06), (1.0, .40), (1.0, 1)], True)      # U
    fatti = []
    for x, y in fori:
        if all(math.hypot(x - a, y - b) > .05 for a, b in fatti):
            fatti.append((x, y))
            forma([cerchio(x, y, .068, n=26)[:-1], cerchio(x, y, .034, n=20)[:-1][::-1]], ott, z, .012, .008)
            pezzo(disco(x, y, .036), buio, z)
    capo = curva([(1.19, y0 + .315), (1.36, y0 + .30), (1.42, y0 + .05), (1.30, y0 - .20), (1.38, y0 - .42), (1.46, y0 - .545)], False)
    tubi([capo], stringa, z + .040, .036)
    tubi([[capo[-1], (1.485, y0 - .645)]], ott, z + .040, .030)
    sotto("scarpe · borse", 0, y0 - .395, z, 1.10, vernice(tinta("#ffe0a8", 1.1), 0), alt=.095)


@insegna("maglie_emoziomi_sposa")
def f():
    """La macchina degli sposi, coi barattoli legati dietro."""
    scena(tela=(3.2, 1.46))
    bianco_, crema, cromo, nero = materiale(tinta("#fbf6ec", 1.12), 0, .12, tinta("#ece4d4"), (1.5, 1.5, 1.5), .03, lucido=1), materiale(tinta("#f0dcb8"), 0, .4, sporco=.03), materiale((.76, .76, .80), .75, .14, sporco=.02), materiale((.05, .05, .055), 0, .5, sporco=.04)
    rosso, rosa = materiale(tinta("#c81e3a"), 0, .2, sporco=.02, lucido=.8), vernice(tinta("#d8406a"), 0)
    cabina = curva([(-.62, .16), (-.60, .44), (-.44, .620), (-.10, .670), (.24, .640), (.44, .48), (.54, .16)], False) + [(.54, .10), (-.62, .10)]
    forma(margine([cabina], 0, .012), bianco_, .0, .050, .030)
    vetro = materiale(tinta("#7ab4c8"), 0, .05, tinta("#a8d4e0"), (2, 2, 2), 0, lucido=1)
    for v in ([(-.50, .20), (-.48, .42), (-.36, .545), (-.12, .575), (-.12, .20)], [(-.04, .20), (-.04, .578), (.18, .555), (.33, .43), (.41, .20)]):
        forma(margine([v], 0, .020), vetro, .1105, .003, .002)
    for x, c in ((-.30, "#fff2ea"), (.12, "#2a2a30")):                                            # i due sposi, di spalle
        forma(disco(x, .32, .085, .095), materiale(tinta("#5a3218" if c != "#fff2ea" else "#c88a3a"), 0, .6, sporco=0), .1185, .006, .008)
    forma(margine([curva([(-.40, .40), (-.30, .44), (-.20, .40), (-.18, .24), (-.42, .24)])], 0, .010), vernice(tinta("#ffffff", 1.1), 0), .1420, .003, .003)
    corpo = curva([(-1.02, -.16), (-1.04, .06), (-.86, .20), (-.40, .225), (.50, .220), (.90, .225), (1.28, .190), (1.40, .06), (1.40, -.14), (1.20, -.250), (.2, -.260), (-.80, -.250)])
    forma(margine([corpo], 0, .008), bianco_, .040, .070, .040)
    for x in (-.66, .92):                                                                      # parafanghi e ruote
        forma(margine([[(x + .345 * math.cos(math.radians(a)), -.265 + .300 * math.sin(math.radians(a))) for a in range(0, 181, 9)]], 0, .010), crema, .150, .030, .012)
        forma(disco(x, -.330, .200), nero, .150, .060, .022)
        forma(disco(x, -.330, .118), bianco_, .2545, .006, .006)
        forma(disco(x, -.330, .072), cromo, .2700, .008, .010)
    z = .1905
    testo("Emozioni Sposa", LOBSTER, .13, .085, .2055, 1.86, rosso, "rilievo", .260, .02)
    forma([rett(.92, .135, .02)], crema, .120, .060, .012, .13, -.330)
    sotto("moda sposa", .13, -.330, .2045, .78, vernice(tinta("#7a1f30"), 0), alt=.082)
    lampadine([(1.33, .115)], cromo, .150, .078)
    forma(disco(1.345, .115, .052), vernice(tinta("#fff2b0", 1.1), 0), .218, .004, .008)
    forma([rett(.050, .300, .02)], cromo, .080, .060, .012, 1.455, -.150)
    for s, a in ((-1, 150), (1, 30)):                                                          # il fiocco sul cofano
        forma(margine(sposta(gira([curva([(0, 0), (.10, .070), (.17, .02), (.10, -.045)])], a), .92, .245), 0, .016), rosa, .120, .020, .014)
    lampadine([(.92, .245)], rosso, .150, .038)
    tubi([[(.95, .24), (1.36, .185)], [(.89, .24), (.56, .30)]], rosa, .130, .011)
    r = random.Random(4)
    for k, (x, y, c) in enumerate(((-1.24, -.460, "#c84a2a"), (-1.40, -.300, "#2f7a9a"), (-1.16, -.240, "#d8a02a"), (-1.45, -.485, "#4a8f3a"))):      # i barattoli
        filo = curva([(-1.00, -.13), ((-1.00 + x) / 2, (-.13 + y) / 2 - .05), (x, y)], False)
        tubi([filo], vernice(tinta("#e8dcc0"), 0), .015, .006)
        g = r.uniform(-35, 35)
        forma(sposta(gira([rett(.115, .150, .010)], g), x, y), cromo, .020 + .012 * k, .050, .012)
        pezzo(sposta(gira([rett(.112, .090, .002)], g), x, y), vernice(tinta(c), .02), .0955 + .012 * k)
    for x, y, q in ((-1.02, .48, .070), (-1.26, .62, .050), (-1.40, .34, .042), (.90, .56, .060), (1.22, .50, .042)):
        cuore = [(q * 1.05 * (16 * math.sin(t)**3) / 16, q * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in (2 * math.pi * k / 36 for k in range(36))]
        forma(margine(sposta([cuore[::-1]], x, y), 0, .010), rosa, .0, .022, .004)


@insegna("maglie_mumati_gioierri")
def f():
    """La corona del re."""
    scena(tela=(3.2, 1.46))
    oro, velluto, ermell, nero = materiale(tinta("#f0b42a"), .55, .25, tinta("#d8961a"), (3, 3, 3), .05), materiale(tinta("#8a1230"), 0, .9, tinta("#6e0c24"), (5, 5, 5), .03, .3), materiale(tinta("#fffaf0", 1.15), 0, .95, tinta("#ece4d8"), (20, 20, 20), .03, .5), vernice((.03, .03, .03), 0)
    gemme = [materiale(tinta(c), .1, .04, tinta(c2), (7, 7, 7), 0, lucido=1) for c, c2 in (("#d81e3a", "#ff5a6a"), ("#1f5fc8", "#5a9aff"), ("#1f9a5a", "#5ad88a"))]
    forma([curva([(-1.24, .10), (-1.20, .40), (-.60, .56), (0, .610), (.60, .56), (1.20, .40), (1.24, .10)])], velluto, .0, .040, .040)
    punte = [(-1.40, .655), (-.70, .600), (0, .640), (.70, .600), (1.40, .655)]
    base = -.060
    giro_ = [(-1.30, base), (1.30, base)]
    xs = [1.40, 1.02, .70, .35, 0, -.35, -.70, -1.02, -1.40]
    ys = [.560, .175, .500, .175, .540, .175, .500, .175, .560]
    forma(margine([giro_ + list(zip(xs, ys))], 0, .020), oro, .060, .040, .018)
    for k, (x, y) in enumerate(punte):
        lampadine([(x, y - .030)], oro, .100, .064)
        gx = x * .93
        forma(sposta(gira([rett(.105, .105, .01)], 45), gx, y - .275), gemme[k % 3], .1365, .012, .018)
    fascia_ = [(x, y + .020 * math.cos(x * .9)) for x, y in rett(2.80, .430, .05)]
    forma([[(x, y - .140) for x, y in fascia_]], oro, .100, .050, .025)
    z = .2005
    for y in (.052, -.330):
        lampadine([(-1.32 + .0943 * k, y) for k in range(29)], materiale(tinta("#fffaf0", 1.1), 0, .1, sporco=0, lucido=1), z, .020)
    testo("MUMATTI", CINZEL, -.62, -.135, z, 1.30, vernice(tinta("#6a0c26"), .02), "rilievo", .210, .02, peso=900, grasso=.003)
    testo("GIOIELLI", CINZEL, .70, -.135, z, 1.16, vernice(tinta("#6a0c26"), .02), "rilievo", .210, .02, peso=900, grasso=.003)
    forma([curva([(-1.46, -.440), (-1.40, -.345), (0, -.365), (1.40, -.345), (1.46, -.440), (1.40, -.535), (0, -.545), (-1.40, -.535)])], ermell, .120, .050, .045)
    ze = .2605
    for x in (-1.28, -1.04, -.80, .80, 1.04, 1.28):
        forma([curva([(x, -.395), (x + .022, -.440), (x + .012, -.485), (x - .012, -.485), (x - .022, -.440)])], nero, ze - .004, .003, .002)
    sotto("oro · argento", 0, -.448, ze + .001, 1.20, vernice(tinta("#6a0c26"), 0), alt=.092)


@insegna("maglie_brooker")
def f():
    """Una cravatta coricata."""
    scena(tela=(3.2, 1.10))
    seta, righe, scura = materiale(tinta("#1f3a7a"), 0, .35, tinta("#182e64"), (3, 3, 3), .03, lucido=.4), [vernice(tinta("#d8b04a"), .02), vernice(tinta("#a81e2a"), .02)], materiale(tinta("#14264e"), 0, .5, sporco=.03)
    y0 = .080
    forma(margine([[(-1.06, y0 - .110), (.90, y0 - .300), (1.10, y0 - .10), (.90, y0 + .100), (-1.06, y0 + .06)]], 0, .010), scura, .0, .030, .015)            # la coda, dietro
    pala = [(-1.16, y0 - .125), (1.18, y0 - .400), (1.53, y0), (1.18, y0 + .400), (-1.16, y0 + .125)]
    forma(margine([pala], 0, .012), seta, .060, .040, .030)
    z = .1605
    dentro_ = lambda a: margine(a, 0, .001, meno=margine(a, 0, .001, meno=margine([pala], -.004, .010)))
    for x0 in (-1.20, -1.06, 1.06, 1.20, 1.34):                                              # le righe, lontane dal nome
        for j, (d, w) in enumerate(((0, .040), (.060, .018))):
            pezzo(dentro_([[(x0 + d - .22, -1), (x0 + d - .22 + w, -1), (x0 + d + .30 + w, 1), (x0 + d + .30, 1)]]), righe[j], z)
    nodo = [(-1.50, y0 - .200), (-1.12, y0 - .125), (-1.12, y0 + .125), (-1.50, y0 + .200)]
    forma(margine([nodo], 0, .030), seta, .110, .060, .040)
    tubi([curva([(-1.47, y0 + .12), (-1.34, y0 + .02), (-1.16, y0 - .04)], False)], scura, .245, .010)
    testo("BROOKER", OLEO, .160, y0 + .050, z + .001, 1.62, vernice(tinta("#fff6e2", 1.12), .02), "rilievo", .330, .03, piega=lambda x, y: (x, y * (1 + .22 * x)))
    sotto("moda donna · uomo", .330, y0 - .205, z + .001, 1.10, vernice(tinta("#f0d080", 1.1), 0), alt=.078, gradi=-3)


@insegna("maglie_solbino")
def f():
    """Un limone da sorbetto."""
    scena(tela=(3.2, 1.40))
    buccia, foglia, chiaro, polpa = materiale(tinta("#ffd52a", 1.08), 0, .35, tinta("#f6bc14"), (30, 30, 30), .03, .5, lucido=.5), [materiale(tinta(c), 0, .4, tinta(c2), (5, 5, 5), .03, lucido=.3) for c, c2 in (("#3f8f34", "#2f7a28"), ("#58a83e", "#48962e"))], materiale(tinta("#fff4b8", 1.12), 0, .6, sporco=.02), materiale(tinta("#ffe25a", 1.1), 0, .15, tinta("#fff09a"), (12, 12, 12), 0, lucido=1)
    y0 = .055
    corpo = curva([(-1.20, y0), (-1.10, y0 + .28), (-.72, y0 + .495), (-.10, y0 + .560), (.42, y0 + .48), (.78, y0 + .26), (.92, y0 + .11), (1.04, y0 + .0), (.92, y0 - .11), (.78, y0 - .26), (.42, y0 - .48), (-.10, y0 - .560), (-.72, y0 - .495), (-1.10, y0 - .28)])
    for g, k, m, z in ((150, .52, 0, .0), (196, .46, 1, .014)):
        f_ = [curva([(0, 0), (.16 * k * 2, .13 * k * 2), (.34 * k * 2, .10 * k * 2), (.50 * k * 2, 0), (.34 * k * 2, -.10 * k * 2), (.16 * k * 2, -.12 * k * 2)])]
        forma(margine(sposta(gira(f_, g), -1.02, y0 + .16), 0, .004), foglia[m], z, .020, .012)
        nervo = sposta(gira([[(.04, 0), (.44 * k * 2, 0)]], g), -1.02, y0 + .16)
        tubi(nervo, chiaro, z + .046, .008)
    tubi([[(-1.17, y0), (-1.30, y0 + .02)]], legno(tinta("#6a4a20"), tinta("#5a3c18"), 0), .05, .030)
    forma([corpo], buccia, .030, .060, .065)
    z = .2205
    testo("Solbino", PACIFICO, -.14, y0 + .070, z + .001, 1.62, vernice(tinta("#2f6a2a"), .02), "rilievo", .460, .01, contorno=(vernice(tinta("#fffbe0", 1.12), 0), .020))
    sotto("moda donna · uomo", -.14, y0 - .310, z + .001, 1.16, vernice(tinta("#5a4a08"), 0), alt=.088)
    cx, cy, R = 1.18, -.170, .360                                                              # la fetta
    forma(disco(cx, cy, R), buccia, .100, .040, .016)
    forma(disco(cx, cy, R - .030), chiaro, .1645, .006, .004)
    for k in range(9):
        a0, a1 = 40 * k + 3.5, 40 * k + 36.5
        sp = [(cx + .040 * math.cos(math.radians((a0 + a1) / 2)), cy + .040 * math.sin(math.radians((a0 + a1) / 2)))] + [(cx + (R - .062) * math.cos(math.radians(a0 + (a1 - a0) * j / 8)), cy + (R - .062) * math.sin(math.radians(a0 + (a1 - a0) * j / 8))) for j in range(9)]
        forma(margine([sp], 0, .014), polpa, .1785, .006, .010)


@insegna("maglie_tarry_weijl")
def f():
    """La palla specchiata della discoteca."""
    scena(tela=(3.2, 1.46))
    r = random.Random(77)
    specchi = [materiale(tinta(c), .55, .10, sporco=0) for c in ("#e8eaf4", "#c8cce0", "#f8f0ff", "#a8b0d0", "#ffc8f0", "#b8f0ff")]
    nero, rosa = materiale((.06, .05, .09), 0, .4, sporco=.03), vernice(tinta("#ff3a9a", 1.12), .02)
    cx, cy, R = 0, .095, .550
    raggi = [materiale(tinta(c, 1.1), 0, .5, sporco=0, acceso=.35) for c in ("#ff5ab4", "#5ad8f0", "#ffe05a", "#a87aff")]
    for k, a in enumerate((8, 28, 47, 133, 152, 172, 197, 215, 325, 343)):                          # i fasci di luce
        q = 1.40 if abs(math.cos(math.radians(a))) > .85 else .82
        forma(margine([[(cx + .3 * math.cos(math.radians(a - 3)), cy + .3 * math.sin(math.radians(a - 3))), (cx + q * math.cos(math.radians(a - 4.5)), max(-.5, min(.70, cy + q * .82 * math.sin(math.radians(a - 4.5))))), (cx + q * math.cos(math.radians(a + 4.5)), max(-.5, min(.70, cy + q * .82 * math.sin(math.radians(a + 4.5)))))]], 0, .006), raggi[k % 4], -.030 - .004 * (k % 3), .006, .003)
    tubi([[(cx, cy + R - .02), (cx, .720)]], materiale((.6, .6, .64), .7, .2, sporco=0), .0, .014)
    forma(disco(cx, cy, R), nero, .0, .040, .060)
    n = 15
    for i in range(n):                                                                        # gli specchietti, in file come i paralleli
        la0, la1 = -90 + 180 * i / n, -90 + 180 * (i + 1) / n
        lam = math.radians((la0 + la1) / 2)
        m = max(4, round(26 * math.cos(lam)))
        for j in range(m // 2 + 1):
            lo0, lo1 = -90 + 360 * j / m, -90 + 360 * (j + 1) / m
            if lo1 > 91:
                continue
            p = [(cx + (R - .02) * math.cos(math.radians(la)) * math.sin(math.radians(lo)), cy + (R - .02) * math.sin(math.radians(la))) for la, lo in ((la0 + .7, lo0 + 1), (la0 + .7, lo1 - 1), (la1 - .7, lo1 - 1), (la1 - .7, lo0 + 1))]
            if abs(p[1][0] - p[0][0]) < .016:
                continue
            forma(margine([p], 0, .003), r.choice(specchi), .1605 + .002 * r.randint(0, 3), .004, .0014)
    testo("TARRY WEIJL", RIGHTEOUS, 0, .080, .190, 2.86, rosa, "scatola", .330, .02, contorno=(nero, .034))
    forma([rett(1.76, .185, .092)], nero, .230, .024, .008, 0, -.470)
    sotto("moda donna · uomo", 0, -.470, .2705, 1.50, vernice(tinta("#ffd8f0", 1.12), 0), alt=.105)
    for x, y, q in ((-.30, .48, .090), (.36, .34, .070), (-1.30, .52, .060), (1.34, .48, .070)):
        forma(margine(stella(x, y, q, 4, .20), 0, .003), vernice((1, 1, 1), 0), .2050 if abs(x) < .6 else .0, .004, .0014)


@insegna("maglie_thesie")
def f():
    """Il telaio, col nome mezzo tessuto."""
    scena(tela=(3.2, 1.46))
    noce, chiaro, ordito = legno(tinta("#8a5228"), tinta("#6e3e1a"), .10), legno(tinta("#d8a868"), tinta("#c08c48"), .06), vernice(tinta("#f4ead0", 1.05), 0)
    for s in (-1, 1):
        forma([rett(.120, 1.22, .02)], noce, .0, .080, .016, s * 1.46, .085)
    y1, y0 = .600, -.330                                                                       # i due subbi
    for y in (y1, y0 - .030):
        forma([rett(3.02, .125, .05)], chiaro, .030, .080, .035, 0, y)
        for s in (-1, 1):
            lampadine([(s * 1.545, y)], noce, .080, .050)
    r = random.Random(31)
    for k in range(94):                                                                        # l'ordito
        x = -1.300 + 2.600 * k / 93
        pezzo([[(x - .005, .2), (x + .005, .2), (x + .005, .56), (x - .005, .56)]], ordito, .060)
    lane = [materiale(tinta(c), 0, .95, scuro(tinta(c), .84), (60, 25, 60), .02, .7) for c in ("#b8302a", "#a82824", "#c23a30")]
    file = 15
    alto = .565 / file
    for j in range(file):                                                                      # le passate della trama, una fila un po' storta
        y = -.300 + alto * j
        d = r.uniform(-.012, .012) if j < file - 1 else 0
        forma([[(-1.330 + d, y), (1.330 + d, y), (1.330 + d, y + alto - .002), (-1.330 + d, y + alto - .002)]], lane[j % 3], .055, .012, .008)
    z = .0840
    giallo, blu = vernice(tinta("#f2c86a", 1.05), 0), vernice(tinta("#1f4a6a"), 0)
    for y, m in ((-.255, giallo), (.215, giallo)):                                                # la greca
        pezzo([[(x + a, y + b) for a, b in ((0, -.026), (.034, 0), (0, .026), (-.034, 0))] for x in (-1.26 + .084 * k for k in range(31))], m, z)
    testo("THESIE", META, 0, -.010, z, 2.10, vernice(tinta("#fff4dc", 1.12), .02), "rilievo", .320, .04, grasso=.008)
    forma([rett(2.90, .075, .012)], chiaro, .085, .040, .014, 0, .405)                             # il pettine
    for k in range(60):
        x = -1.28 + 2.56 * k / 59
        pezzo([[(x - .004, .300), (x + .004, .300), (x + .004, .372), (x - .004, .372)]], noce, .100)
    forma(margine([curva([(.62, .300), (.80, .345), (1.10, .345), (1.28, .300), (1.10, .255), (.80, .255)])], 0, .004), noce, .110, .030, .018)      # la navetta
    forma([curva([(.80, .300), (.86, .322), (1.04, .322), (1.10, .300), (1.04, .278), (.86, .278)])], lane[0], .1745, .006, .010)
    tubi([curva([(.66, .300), (.30, .262), (-.60, .285), (-1.28, .268)], False)], lane[2], .110, .008)
    sotto("moda donna · uomo", 0, -.360, .1810, 1.50, vernice(tinta("#5a2c0c"), 0), alt=.078)


# ---------------------------------------------------------------- Nardò
@insegna("nardo_largo_antonio_salandra")
def f():
    scena()
    z = lastra((.86, .84, .78), (.62, .57, .48), 2.95, .86)
    inciso, m = materiale((.05, .045, .04), 0, .6, sporco=.05), ottone()
    pezzo(telaio(2.74, .68, .01, .008), inciso, z)
    for a in (-1, 1):
        for b in (-1, 1):
            forma(disco(0, 0, .020), m, z, .006, .008, a * 1.425, b * .375)
    testo("BAR", CINZEL, 0, .235, z, .42, inciso, alt=.11, spazio=.25, peso=800, grasso=.002)
    testo("LARGO ANTONIO SALANDRA", CINZEL, 0, .03, z, 2.50, inciso, alt=.24, spazio=.03, peso=800, grasso=.002)
    sotto("caffè · aperitivi", 0, -.22, z, .95, inciso)


@insegna("nardo_vecchia_trattoria_salandra_bandiera")
def f():
    """Una padella di rame appesa per il manico."""
    bandiera(.92, 1.0)
    nero = materiale((.025, .024, .026), .5, .5, (.08, .05, .035), (6, 6, 6), .15)
    rame = materiale((.80, .30, .12), 1, .26, (.36, .13, .06), (3, 3, 3), .30)
    forma(margine([[(-.055, .245), (.055, .245), (.030, .330), (.032, .400), (.050, .440), (.040, .480), (-.040, .480), (-.050, .440), (-.032, .400), (-.030, .330)]], 0, .012, meno=[cerchio(0, .445, .018, n=20)[:-1]]), nero, .064, .014, .005)
    lampadine([(-.026, .268), (.026, .268)], rame, .089, .010)
    forma(disco(0, -.095, .385), rame, 0, .030, .010)
    forma([cerchio(0, -.095, .392, n=60)[:-1], cerchio(0, -.095, .352, n=60)[:-1]], rame, .030, .020, .010)
    forma(disco(0, -.095, .345), materiale((.045, .040, .040), .3, .55, (.075, .065, .060), (9, 9, 9), .25, .2), .0505, .003, .002)
    z, crema, oro = .0580, vernice(CREMA, .06), vernice(tinta("#f0b64e"), .06)
    fig("knife-fork", 0, .115, z, .16, crema, alt=.15)
    testo("Vecchia Trattoria", OLEO, 0, -.030, z, .60, crema, alt=.115, grasso=.001)
    testo("SALANDRA", RYE, 0, -.165, z, .61, oro, "rilievo", .115)
    sotto("cucina salentina", 0, -.285, z, .42, crema, alt=.048)


@insegna("nardo_pizzeria_pagliarunga")
def f():
    """La bocca del forno, col fuoco acceso."""
    scena(tela=(3.2, 1.5))
    r, mattoni = random.Random(11), [materiale(tinta(c), 0, .85, scuro(tinta(c), .75), (6, 6, 6), .28, .5) for c in ("#b9532e", "#a64524", "#c76238", "#9c3f22")]
    malta = materiale(tinta("#cbb791"), 0, .9, tinta("#a8946e"), (8, 8, 8), .2, .5)
    fuori = [(-1.55, -.54), (1.55, -.54), (1.55, -.14)] + [(1.55 * math.cos(t), -.14 + .86 * math.sin(t)) for t in (math.radians(3 * k) for k in range(1, 60))] + [(-1.55, -.14)]
    forma([fuori], malta, 0, .03, .008)
    n = 31
    for i in range(n):                                                                              # l'arco di mattoni
        a, b = math.radians(180 * i / n + .5), math.radians(180 * (i + 1) / n - .5)
        g = lambda t, q: (1.53 * math.cos(t) - q * 1.0 * math.cos(t), -.14 + .84 * math.sin(t) - q * math.sin(t))
        forma([[g(a, 0), g((a + b) / 2, 0), g(b, 0), g(b, .19), g(a, .19)]], r.choice(mattoni), .036, .014, .005)
    buio = [(-1.30, -.14)] + [(-1.30 * math.cos(t), -.14 + .61 * math.sin(t)) for t in (math.radians(4 * k) for k in range(1, 45))] + [(1.30, -.14)]
    forma([buio], materiale((.030, .012, .008), 0, .9, (.055, .020, .010), (3, 3, 3), .2), .0465, .002, .001)
    rosso, arancio, giallo = (materiale(tinta(a), 0, .4, tinta(b), (4, 4, 4), 0, acceso=q) for a, b, q in (("#e23c14", "#f0641c", .55), ("#ff8a1e", "#ff6a14", .75), ("#ffd23a", "#ffb822", .95)))
    for i in range(13):
        x = -1.14 + .19 * i
        h = (.16 + .17 * math.cos(x / 1.3 * math.pi / 2)) * (1.15 if i % 2 else .85)
        fig("flame", x, -.13 + h / 2, .051 + .0008 * (i % 2), .24, rosso, alt=h)
        fig("flame", x + .03, -.13 + h * .33, .0535, .16, arancio if i % 3 else giallo, alt=h * .62)
    crema, bruno = vernice(tinta("#fff2d2", 1.1), .05), vernice(tinta("#5e1a10"), .04)
    testo("PIZZERIA", RYE, 0, .325, .051, .96, crema, alt=.115, spazio=.06)
    for riga, y in enumerate((-.19, -.31, -.43)):                                                    # il banco, a mattoni
        for k in range(-1, 9):
            x = -1.55 + .3875 * k + (.19 if riga % 2 else 0)
            x0, x1 = max(-1.53, x + .008), min(1.53, x + .3795)
            if x1 - x0 > .05:
                forma([[(x0, y - .053), (x1, y - .053), (x1, y + .053), (x0, y + .053)]], r.choice(mattoni), .036, .010, .004)
    forma([[(p, q - .335) for p, q in rett(2.72, .385, .03)]], legno(tinta("#8a5a30"), tinta("#5c371a"), .25), .050, .024, .008)
    testo("Pagliarunga", LOBSTER, 0, -.275, .0915, 2.05, crema, "rilievo", .27)
    sotto("cucina salentina", 0, -.465, .0915, 1.10, vernice(tinta("#ffd23a"), .04), alt=.078)


@insegna("nardo_c_e_pinsa_per_te")
def f():
    """Una pinsa vera, lunga tre metri: il nome è di mozzarella."""
    scena(tela=(3.2, 1.2))
    r = random.Random(14)
    ovale = lambda a, b, s: [((a + s * math.sin(5 * t + 1) + s * .7 * math.sin(11 * t)) * math.copysign(abs(math.cos(t))**.85, math.cos(t)), (b + s * math.sin(4 * t) + s * .6 * math.sin(9 * t + 2)) * math.copysign(abs(math.sin(t))**.85, math.sin(t))) for t in (2 * math.pi * k / 150 for k in range(150))]
    forma([ovale(1.47, .485, .016)], materiale(tinta("#e2ac62"), 0, .75, tinta("#b06c28"), (6, 6, 6), .28, .4), 0, .045, .040)
    forma([ovale(1.355, .375, .014)], materiale(tinta("#c93a1c"), 0, .35, tinta("#a82a12"), (7, 7, 7), .12, .25, lucido=.5), .098, .010, .012)
    for _ in range(26):                                                                             # le bolle bruciate sul bordo
        t = r.uniform(0, 2 * math.pi)
        pezzo([[(1.45 * math.cos(t) + p, .465 * math.sin(t) + q) for p, q in cerchio(0, 0, r.uniform(.012, .030), r.uniform(.010, .022), 14)[:-1]]], vernice(tinta("#7c4214"), .2), .1262)
    z = .1325
    moz = materiale(tinta("#fffaf0", 1.1), 0, .22, tinta("#f7ecd2"), (5, 5, 5), .02, lucido=.7)
    testo("C'è Pinsa", TITAN, 0, .110, z, 1.86, moz, "gonfia", .27)
    testo("per Te", TITAN, 0, -.165, z, .92, moz, "gonfia", .20)
    foglia, oliva = vernice(tinta("#3f8a36"), .04), materiale((.030, .022, .035), 0, .2, sporco=.05, lucido=.8)
    for x, y, g in ((-1.14, .16, 20), (1.13, .13, 200), (-.72, -.225, 100), (.80, -.21, 300)):
        fig("linden-leaf", x, y, z + .004, .20, foglia, stile="rilievo", gradi=g)
    for x, y in ((-1.20, -.10), (-.96, -.02), (1.18, -.13), (.98, -.04), (-.58, -.095), (.60, -.115)):
        forma([cerchio(x, y, .042, n=22)[:-1], cerchio(x, y, .017, n=14)[:-1]], oliva, z, .012, .008)
    sotto("pizze · rustici · panzerotti", 0, -.323, z, 1.18, moz, alt=.075)


@insegna("nardo_da_robertone")
def f():
    """Il cappello e i baffi del cuoco."""
    scena(tela=(3.2, 1.46))
    tela_ = materiale(tinta("#fdfcf6", 1.1), 0, .7, tinta("#ece8dc"), (2, 3, 2), .08, .25)
    ombra = materiale(tinta("#d8d2c4"), 0, .8, sporco=0)
    palloni = [(-1.02, .30, .27), (-.62, .425, .235), (-.20, .455, .220), (.22, .445, .230), (.64, .420, .24), (1.03, .29, .27), (0, .25, .30), (-.5, .22, .28), (.5, .22, .28)]
    sboffo = margine([cerchio(*c, n=36)[:-1] for c in palloni] + [[(-1.10, .05), (1.10, .05), (1.10, .35), (-1.10, .35)]], 0, .015, unione=True)
    rosso = materiale(tinta("#b3201c"), 0, .6, sporco=.05)
    forma(margine(sboffo, .022), rosso, -.01, .010, .003)
    forma(margine(sboffo, .016, .03), tela_, .006, .050, .030)
    for x, y0, y1, d in ((-.82, .06, .36, -.05), (-.41, .06, .42, -.03), (.0, .06, .40, .0), (.42, .06, .42, .03), (.83, .06, .36, .05)):
        tubi([curva([(x, y0), (x + d * .5, (y0 + y1) / 2), (x + d, y1)], False)], ombra, .1125, .009)
    fascia_ = margine([[(-1.16, .075), (1.16, .075), (1.12, -.365), (-1.12, -.365)]], 0, .03)
    forma(margine(fascia_, .022), rosso, .100, .012, .003)
    forma(fascia_, tela_, .116, .020, .016)
    z = .1690
    testo("Da Robertone", LILITA, 0, -.080, z, 1.98, rosso, "rilievo", .275)
    sotto("ciceri e tria · orecchiette", 0, -.290, z, 1.72, vernice(tinta("#3a2418"), 0), alt=.090)
    baffo = lambda s: curva([(s * .010, -.400), (s * .13, -.385), (s * .30, -.415), (s * .46, -.475), (s * .60, -.455), (s * .645, -.385), (s * .72, -.405), (s * .700, -.500), (s * .56, -.550), (s * .34, -.548), (s * .14, -.520), (s * .010, -.475)])
    forma(margine([baffo(-1), baffo(1)], 0, .012, unione=True), materiale(tinta("#2a1a12"), 0, .5, tinta("#3a261a"), (3, 24, 3), 0, .6), .14, .015, .018)


@insegna("nardo_parigi")
def f():
    """L'ingresso liberty della metropolitana."""
    scena(tela=(3.2, 1.46))
    bronzo = materiale(tinta("#2f6b4a"), .35, .45, tinta("#4f8a68"), (6, 6, 6), .18, .25)
    quadro = [curva([(-1.02, .30), (-.50, .40), (0, .425), (.50, .40), (1.02, .30), (1.08, .05), (1.02, -.24), (.50, -.33), (0, -.350), (-.50, -.33), (-1.02, -.24), (-1.08, .05)])]
    giallo = materiale(tinta("#f0d27a"), 0, .35, tinta("#e2bd58"), (2, 3, 2), .16, lucido=.4)
    forma(margine(quadro, .050, .02), bronzo, 0, .030, .018)
    forma(margine(quadro, -.012), giallo, .060, .004, .003)
    z = .0705
    verde = vernice(tinta("#1c4a32"), .02)
    pezzo(margine(quadro, -.040) + margine(quadro, -.048), verde, z)
    for s in (-1, 1):                                                                    # gli steli che si piegano, e i lampioni a bocciolo
        stelo = curva([(s * 1.40, -.545), (s * 1.31, -.30), (s * 1.36, .02), (s * 1.42, .30), (s * 1.34, .52), (s * 1.14, .635), (s * .93, .625)], False)
        k = len(stelo)
        for i in range(0, k - 1, 4):                                                        # più grosso in basso
            tubi([stelo[i:i + 5]], bronzo, .06, .045 - .024 * i / k)
        tubi([curva([(s * 1.34, -.20), (s * 1.20, -.12), (s * 1.10, .0)], False), curva([(s * 1.40, .28), (s * 1.24, .26), (s * 1.10, .18)], False)], bronzo, .05, .019)
        tubi([curva([(s * 1.405, -.42), (s * 1.50, -.30), (s * 1.535, -.14), (s * 1.48, -.08), (s * 1.45, -.15)], False)], bronzo, .05, .014)
        luce = materiale(tinta("#ffb347"), 0, .12, tinta("#ff8a1e"), (3, 3, 3), 0, acceso=.55, lucido=1)
        boccio = curva([(s * .97, .600), (s * .89, .655), (s * .80, .615), (s * .775, .500), (s * .845, .370), (s * .935, .470)])       # pende come un bocciolo
        forma(margine([boccio], 0, .010), luce, .080, .020, .040)
        foglia = curva([(s * 1.02, .665), (s * .92, .715), (s * .80, .690), (s * .74, .640), (s * .86, .665), (s * .96, .640)])
        forma(margine([foglia], 0, .004), bronzo, .13, .008, .006)
    testo("PARIGI", META, 0, .085, z, 1.72, verde, "rilievo", .345, .03, grasso=.004)
    sotto("caffè · cornetti · pasticciotti", 0, -.205, z, 1.58, verde, alt=.090)


@insegna("nardo_vittoria_ai_punti")
def f():
    """L'angolo del ring, coi guantoni appesi."""
    scena(tela=(3.2, 1.36))
    r = random.Random(7)
    ferro_, bianco = ferro(), materiale(tinta("#fbfaf2", 1.1), 0, .4, tinta("#e8e5d8"), (3, 3, 3), .12)
    corde = [(materiale(tinta(c), 0, .4, sporco=.05, lucido=.3), y) for c, y in (("#c8241c", .470), ("#f8f5ea", .080), ("#1f4fb0", -.290))]
    for m, y in corde:
        tubi([[(-1.46, y), (1.46, y)]], m, .02, .021)
    for s, c, d in ((-1, "#c8241c", "#a81812"), (1, "#1f4fb0", "#173c8c")):
        imbottito = materiale(tinta(c), 0, .3, tinta(d), (4, 4, 4), .08, .15, lucido=.5)
        forma([rett(.10, 1.10, .02)], ferro_, .0, .05, .010, s * 1.49, .020)
        forma([rett(.150, .92, .05)], imbottito, .040, .030, .030, s * 1.475, .085)
        for y in (.47, .08, -.29):
            pezzo([rett(.13, .020, .006)], bianco, .1305, x=s * 1.475, y=y - .09)
        cuoio, polso = materiale(tinta(c), 0, .22, tinta(d), (3, 3, 3), .05, lucido=.9), bianco
        x0 = s * 1.165
        tubi([curva([(x0 - .05, .475), (x0 - .035, .40), (x0 + .02, .33)], False), curva([(x0 + .06, .475), (x0 + .05, .40), (x0 + .02, .33)], False)], bianco, .06, .008)
        guanto = curva([(-.115, .30), (.105, .30), (.115, .16), (.165, .05), (.185, -.10), (.135, -.215), (.0, -.255), (-.135, -.205), (-.170, -.06), (-.135, .10)])
        pollice = curva([(-.115, .13), (-.205, .06), (-.225, -.05), (-.185, -.105), (-.120, -.070), (-.085, .03)])
        messo = lambda a, x0=x0, s=s: [[(x0 + s * -px, py + .03) for px, py in q] for q in a]
        forma(margine(messo([guanto]), 0, .006), cuoio, .045, .020, .045)
        forma(margine(messo([pollice]), 0, .006), cuoio, .080, .020, .030)
        forma(margine(messo([[(-.125, .325), (.115, .325), (.120, .225), (-.130, .225)]]), 0, .012), polso, .070, .050, .020)
    fondo = materiale(tinta("#1b1c24"), 0, .5, tinta("#24262f"), (3, 3, 3), .12)
    forma([rett(3.14, .185, .012)], fondo, .030, .040, .010, 0, -.450)
    giallo = materiale(tinta("#f4b81c"), 0, .3, tinta("#e8a408"), (2, 2, 2), .05, lucido=.5)
    nero = vernice(tinta("#1b1c24"), 0)
    testo("VITTORIA", ANTON, 0, .285, .050, 1.78, giallo, "scatola", .330, .04, contorno=(nero, .030))
    testo("AI PUNTI", ANTON, 0, -.115, .050, 1.62, giallo, "scatola", .290, .04, contorno=(nero, .030))
    sotto("cocktail · stuzzichini", 0, -.452, .0905, 1.72, bianco, alt=.105)


@insegna("nardo_il_ripiano_del_gusto")
def f():
    """La mensola della dispensa, piena."""
    scena(tela=(3.2, 1.46))
    noce, ferro_ = legno(tinta("#a86a34"), tinta("#8a5022"), .12), ferro()
    forma([rett(3.14, .075, .012)], noce, .0, .200, .012, 0, .055)
    forma([rett(3.02, .330, .02)], legno(tinta("#7a4420"), tinta("#5f3214"), .12), .0, .080, .010, 0, -.155)
    for s in (-1, 1):                                                                         # le staffe a ricciolo
        x = s * 1.28
        tubi([curva([(x, -.330), (x, -.50), (x - s * .10, -.535), (x - s * .17, -.47), (x - s * .12, -.41), (x - s * .06, -.45)], False)], ferro_, .09, .020)
    z, crema = .1005, vernice(tinta("#fff0d0", 1.12), .02)
    testo("Il Ripiano del Gusto", OLEO, 0, -.150, z, 2.84, crema, "rilievo", .270, .01)
    forma([rett(1.42, .150, .02)], noce, .02, .030, .008, 0, -.450)
    sotto("prodotti tipici", 0, -.452, .0665, 1.16, vernice(tinta("#3a1c0a"), 0), alt=.095)
    tubi([[(s * .55, -.31), (s * .55, -.39)] for s in (-1, 1)], ferro_, .03, .010)
    y0, vetro = .095, materiale(tinta("#cfe2dc"), 0, .06, sporco=0, lucido=1)
    def barattolo(x, w, h, dentro, col):
        forma(margine([[(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h * .82), (x + w * .38, y0 + h * .90), (x - w * .38, y0 + h * .90), (x - w / 2, y0 + h * .82)]], 0, .018), vetro, .030, .040, .014)
        forma([rett(w * .86, h * .64, .02)], dentro, .0985, .004, .004, x, y0 + h * .39)
        forma([rett(w * .86, h * .13, .012)], col, .030, .050, .012, x, y0 + h * .955)
    # da sinistra: conserva, olio, salame, taralli, formaggio, lampascioni, vino, peperoni
    barattolo(-1.36, .30, .46, materiale(tinta("#c8301c"), 0, .3, sporco=0, lucido=.8), vernice(tinta("#e8c23a"), 0))
    def bottiglia(x, w, h, m, tappo, et):
        forma(margine([[(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h * .56), (x + w * .17, y0 + h * .74), (x + w * .17, y0 + h * .93), (x - w * .17, y0 + h * .93), (x - w * .17, y0 + h * .74), (x - w / 2, y0 + h * .56)]], 0, .015), m, .030, .040, .018)
        forma([rett(w * .44, h * .10, .008)], tappo, .035, .045, .014, x, y0 + h * .95)
        forma([rett(w * .82, h * .26, .006)], et, .1065, .002, .001, x, y0 + h * .28)
    bottiglia(-1.07, .20, .585, materiale(tinta("#b8a81c"), 0, .06, sporco=0, lucido=1), vernice(tinta("#2c2018"), 0), vernice(tinta("#fff6e2"), 0))
    salame = materiale(tinta("#8e2c22"), 0, .5, tinta("#c86a5a"), (30, 30, 30), .04, .2)
    forma([curva([(-.90, .20), (-.80, .29), (-.45, .30), (-.24, .23), (-.24, .15), (-.45, .10), (-.80, .108), (-.90, .15)])], salame, .040, .040, .035)
    tubi([[(x, .098), (x + .02, .200), (x, .302)] for x in (-.78, -.66, -.54, -.42)], vernice(tinta("#f0e4c8"), 0), .148, .006)
    barattolo(.0, .34, .52, materiale(tinta("#d8a048"), 0, .7, tinta("#a8702c"), (18, 18, 18), 0, .5), vernice(tinta("#c8281e"), 0))
    giallo = materiale(tinta("#f6c63a"), 0, .5, sporco=.04)
    forma(margine([[(.235, y0), (.80, y0), (.80, y0 + .235), (.235, y0 + .060)]], 0, .012), giallo, .040, .050, .012)
    for x, y, q in ((.66, .19, .036), (.52, .155, .026), (.735, .245, .022)):
        pezzo(disco(x, y, q), vernice(tinta("#d89a1c"), 0), .1145)
    barattolo(.985, .27, .40, materiale(tinta("#6a8f2c"), 0, .4, tinta("#4f7420"), (20, 20, 20), 0, .4), vernice(tinta("#e8c23a"), 0))
    bottiglia(1.23, .18, .60, materiale(tinta("#3a1424"), 0, .06, sporco=0, lucido=1), vernice(tinta("#8c1430"), 0), vernice(tinta("#f2e4c0"), 0))
    forma([curva([(1.36, .11), (1.50, .11), (1.535, .22), (1.50, .31), (1.44, .325), (1.37, .30), (1.345, .21)])], materiale(tinta("#d8281e"), 0, .15, sporco=0, lucido=1), .050, .030, .030)
    tubi([curva([(1.44, .32), (1.445, .38), (1.475, .41)], False)], vernice(tinta("#3f7a2c"), 0), .09, .014)


@insegna("nardo_il_dodicesimo_tocco")
def f():
    """L'orologio a cucù, che ha appena suonato mezzogiorno."""
    scena(tela=(3.2, 1.46))
    noce, scuro_, ott = legno(tinta("#8a5226"), tinta("#6e3c18"), .10), legno(tinta("#5a3014"), tinta("#44220c"), .10), ottone(.05)
    crema, nero = vernice(tinta("#fff4dc", 1.1), .02), vernice(tinta("#1e140c"), 0)
    forma(margine([[(-1.34, -.33), (1.34, -.33), (1.34, .26), (0, .62), (-1.34, .26)]], 0, .01), noce, .0, .060, .010)
    for s in (-1, 1):                                                                         # il tetto, con le tegole
        p = lambda t, d: (s * (1.52 * t), .715 - .415 * t - d)
        forma([[p(-.0, 0), p(1, 0), p(1, .095), p(0, .095)][::s]], scuro_, .070 + .004 * (s > 0), .060, .010)
        for k in range(9):
            t = .06 + .108 * k
            forma(margine([[p(t, .080), p(t + .092, .080), p(t + .092, .135), p(t + .046, .160), p(t, .135)]], 0, .006), noce, .100, .018, .006)
    forma(disco(0, .275, .255), scuro_, .080, .030, .012)
    forma(disco(0, .275, .215), crema, .134, .004, .003)
    for k in range(12):
        a = math.radians(30 * k)
        pezzo(sposta(gira([rett(.040 if k % 3 == 0 else .026, .014 if k % 3 == 0 else .009, .002)], 90 - 30 * k), .183 * math.sin(a), .275 + .183 * math.cos(a)), nero, .1442)
    tubi([[(0, .275), (0, .390)]], nero, .152, .010)
    tubi([[(0, .275), (0, .430)]], nero, .158, .006)
    lampadine([(0, .275)], ott, .158, .018)
    for s in (-1, 1):                                                                         # due finestrelle: in una c'è il cucù
        x = s * .78
        forma(margine([[(x - .150, .015), (x + .150, .015), (x + .150, .190)] + cerchio(x, .190, .150, .120, 14, 0, 180)[1:]], 0, .004), nero, .0785, .004, .002)
        for t in (-1, 1):
            forma(margine([[(x + t * .160, .010), (x + t * .275, .025), (x + t * .275, .235), (x + t * .160, .265)][::t]], 0, .004), materiale(tinta("#2f7a4a"), 0, .5, sporco=.05), .085, .012, .005)
    uccello = materiale(tinta("#2a8fd0"), 0, .4, sporco=.02)
    tubi([[(-.78, .03), (-.78, .10)]], ott, .10, .014)
    forma([curva([(-.90, .080), (-.80, .050), (-.68, .075), (-.625, .155), (-.605, .230), (-.665, .285), (-.740, .260), (-.790, .190), (-.900, .170), (-.975, .135)])], uccello, .100, .030, .022)
    forma(margine([[(-.612, .250), (-.500, .275), (-.605, .215)]], 0, .003), vernice(tinta("#f4a01c"), 0), .125, .008, .004)
    forma(margine([[(-.612, .205), (-.515, .190), (-.620, .180)]], 0, .003), vernice(tinta("#f4a01c"), 0), .125, .008, .004)
    lampadine([(-.655, .240)], nero, .174, .014)
    testo("cu cu!", CAVEAT, .78, .125, .0868, .240, vernice(tinta("#ffd04a", 1.1), 0), alt=.12, gradi=8)
    testo("Il Dodicesimo Tocco", LOBSTER, 0, -.092, .0812, 2.50, crema, "rilievo", .215, .01)
    sotto("cucina di casa", 0, -.276, .0812, 1.10, vernice(tinta("#ffd98a", 1.1), 0), alt=.075)
    for s, h in ((-1, .10), (1, .05), (-.55, .05), (.55, .09)):                                 # le pigne dei pesi e il pendolo
        x = s * .98
        tubi([[(x, -.33), (x, -.36 - h)]], ott, .03, .007)
        forma([curva([(x, -.345 - h), (x + .050, -.385 - h), (x + .040, -.445 - h), (x, -.480 - h), (x - .040, -.445 - h), (x - .050, -.385 - h)])], scuro_, .010, .020, .014)
    tubi([[(0, -.33), (.075, -.47)]], ott, .03, .010)
    forma(disco(.085, -.485, .062), ott, .010, .020, .012)


@insegna("nardo_randevu")
def f():
    """Un cuore inciso nel tronco, con la freccia."""
    scena(tela=(3.2, 1.36))
    corteccia, legno_, taglio = materiale(tinta("#7a5230"), 0, .95, tinta("#4a2e18"), (2.4, 11, 4), .10, 1.2), materiale(tinta("#f0d4a0"), 0, .7, tinta("#e2bd80"), (1.4, 10, 3), .04, .2), vernice(tinta("#3a2010"), 0)
    r = random.Random(9)
    su = [(-1.26 + .21 * k, .390 + r.uniform(-.018, .022)) for k in range(13)]
    giu = [(-1.26 + .21 * k, -.430 + r.uniform(-.022, .018)) for k in range(13)]
    for a, b, w0, w1 in (((-.86, .32), (-1.00, .50), .10, .06), ((.92, .32), (1.12, .50), .11, .055)):     # due rami tagliati
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        forma(margine([[(a[0] + nx * w0, a[1] + ny * w0), (b[0] + nx * w1, b[1] + ny * w1), (b[0] - nx * w1, b[1] - ny * w1), (a[0] - nx * w0, a[1] - ny * w0)]], 0, .012), corteccia, .0, .040, .030)
    forma([curva(giu + [(1.40, -.30), (1.42, .26)] + su[::-1] + [(-1.40, .28), (-1.42, -.28)])], corteccia, .0, .060, .050)
    cx, ry = 1.36, .385                                                                        # la faccia tagliata, con gli anelli
    forma([cerchio(cx, -.020, .155, ry, 44)[:-1]], legno_, .150, .012, .008)
    for q in (.78, .56, .34, .14):
        tubi([cerchio(cx, -.020, .155 * q, ry * q, 40)], vernice(tinta("#b88448"), 0), .1765, .005)
    z = .1605
    cuore = lambda q: [(q * 16 * math.sin(t)**3 / 16 - .13, q * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15.5 + .075) for t in (2 * math.pi * k / 70 for k in range(70))]
    largo = lambda q, k: [(-.13 + (x + .13) * k, y) for x, y in cuore(q)]
    pezzo(margine([largo(.330, 3.30)], .014, .004) + [a[::-1] for a in margine([largo(.330, 3.30)], -.030, .004)], taglio, z)
    pezzo(margine([largo(.330, 3.30)], .004, .004) + [a[::-1] for a in margine([largo(.330, 3.30)], -.026, .004)], legno_, z + .0018)
    for a, b in (((-1.27, -.235), (-.93, -.135)), ((.80, .255), (1.10, .330))):                 # la freccia
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = (-(b[1] - a[1]) / d * .015, (b[0] - a[0]) / d * .015)
        for q, m, dz in ((1.7, taglio, 0), (1, legno_, .0018)):
            pezzo([[(a[0] + n[0] * q, a[1] + n[1] * q), (b[0] + n[0] * q, b[1] + n[1] * q), (b[0] - n[0] * q, b[1] - n[1] * q), (a[0] - n[0] * q, a[1] - n[1] * q)]], m, z + dz)
    pezzo(sposta(gira([[(.13, 0), (-.03, .085), (0, 0), (-.03, -.085)]], 15), 1.045, .325), legno_, z + .0036)
    for k in range(3):
        for s in (-1, 1):
            pezzo(sposta(gira([[(0, 0), (-.085, s * .070), (-.055, s * .070), (.030, 0)][::s]], 17), -1.23 + .055 * k, -.223 + .017 * k), legno_, z + .0036 + .001 * k)
    testo("Randevù", LOBSTER, -.13, .075, z + .004, 1.60, legno_, "dipinta", .380, .01, contorno=(taglio, .014))
    sotto("caffè leccese · rustici", -.10, -.368, z, 1.44, vernice(tinta("#ffe2a8", 1.1), 0), alt=.085)
    verde = [materiale(tinta(c), 0, .5, sporco=.04) for c in ("#5f9a34", "#7ab03e")]
    for k, (x, y, g) in enumerate(((-1.03, .52, 150), (-1.00, .53, 60), (-1.05, .48, 190), (1.14, .50, 15), (1.10, .53, 100))):
        forma(margine(sposta(gira([curva([(0, 0), (.070, .045), (.175, 0), (.070, -.045)])], g), x, y - .02), 0, .004), verde[k % 2], .080 + .010 * k, .006, .005)


# ---------------------------------------------------------------- Casarano
@insegna("casarano_san_lolenzo")
def f():
    """Le luminarie della festa: archi di lampadine colorate sulla notte delle stelle cadenti."""
    scena(tela=(3.2, 1.46))
    archi = margine([[(x, y - .19) for x, y in rett(3.04, .66, .05)]] + [cerchio(s * 1.04, .06, .44, .32, 48, 0, 180) for s in (-1, 1)] + [cerchio(0, .06, .64, .60, 64, 0, 180)], 0, .01, True)
    z = sagoma(archi, tinta("#101d44"), vernice(tinta("#f4ead2"), .10), largo=.055, sporco=.12)
    luci = [materiale(tinta(c), 0, .2, sporco=0, acceso=.9) for c in ("#ffe04a", "#ff4a3c", "#5fe07a", "#58b4ff", "#fff4d8")]
    lampadine(lungo(margine(archi, -.026)[0], .075), luci, z + .012, .019)
    lampadine(lungo(margine(archi, -.095)[0], .050), luci[4], z + .004, .009)
    for s in (-1, 1):
        for raggio, n, m in ((.092, 12, luci[0]), (.052, 7, luci[1] if s < 0 else luci[2]), (0, 1, luci[4])):
            lampadine([(s * 1.08 + raggio * math.cos(2 * math.pi * k / n), .185 + raggio * math.sin(2 * math.pi * k / n)) for k in range(n)], m, z + .006, .013)
    fig("falling-star", 0, .385, z, .34, vernice(tinta("#ffd75e"), .02))
    testo("San Lorenzo", OLEO, 0, -.065, z, 2.05, vernice(CREMA, .05), "rilievo", .36)
    sotto("cucina salentina", 0, -.330, z, 1.10, vernice(tinta("#ffd75e"), .04), alt=.10)


@insegna("casarano_il_menestrello")
def f():
    """Una pergamena srotolata."""
    scena(tela=(3.2, 1.1))
    r = random.Random(3)
    carta = materiale(tinta("#ecd9ac"), 0, .75, tinta("#cfae72"), (2.4, 2.4, 2.4), .45, .25)
    su = [(-1.40 + 2.80 * k / 50, .37 + .014 * math.sin(k * .5) + r.uniform(-.006, .006)) for k in range(51)]
    giu = [(-1.40 + 2.80 * k / 50, -.37 + .014 * math.sin(k * .4 + 2) + r.uniform(-.006, .006)) for k in range(51)]
    forma([su + giu[::-1]], carta, 0, .012, .003)
    z, pomo = .0185, legno(tinta("#5a2c14"), tinta("#33170a"), .1, lucido=.4)
    for s in (-1, 1):                                                        # i due rotoli coi pomelli
        tubi([[(s * 1.42, -.41), (s * 1.42, .41)]], carta, .06, .075)
        tubi([[(s * 1.42, -.47), (s * 1.42, .47)]], pomo, .06, .038)
        lampadine([(s * 1.42, -.49), (s * 1.42, .49)], pomo, .06, .050)
    inchiostro, rosso = vernice(tinta("#3a1c10"), .05), vernice(tinta("#b8301f"), .05)
    fig("banjo", -1.02, .0, z, .56, rosso)
    testo("Il Menestrello", META, .28, .06, z, 1.90, inchiostro, "rilievo", .34, grasso=.005)
    pezzo(striscia([(-.62 + 1.80 * t / 24, -.135 + .012 * math.sin(t / 2)) for t in range(25)], .022), rosso, z)
    sotto("bombette · carne alla brace", .28, -.245, z, 1.45, inchiostro, alt=.095)


@insegna("casarano_taka_off")
def f():
    """Il tabellone delle partenze, a palette."""
    scena(tela=(3.2, 1.08))
    forma([rett(3.14, 1.02, .03)], materiale((.115, .120, .130), .4, .45, sporco=.25), 0, .05, .010)
    z, cassa = .0655, materiale((.013, .013, .015), 0, .35, sporco=.10, lucido=.25)
    giallo, bianco, taglio = materiale(tinta("#ffce1f"), sporco=.05, acceso=.35), materiale(BIANCO, sporco=.05, acceso=.25), vernice((.002, .002, .002), 0)

    def riga(parole, x0, y, passo, alta, mat, carattere):
        for i, c in enumerate(parole):
            x = x0 + passo * i
            forma([rett(passo * .92, alta, .012)], cassa, z, .008, .002, x, y)
            if c != " ":
                testo(c, carattere, x, y, z + .0115, passo * .70, mat, alt=alta * .74, peso=700)
            pezzo([rett(passo * .92, alta * .028, .001)], taglio, z + .0132, x=x, y=y)      # la cerniera a metà della paletta
    riga("DECOLLO", -1.29, .155, .43, .56, giallo, OSWALD)
    forma([rett(.36, .235, .02)], giallo, z, .006, .002, -1.295, -.315)
    fig("airplane-departure", -1.295, -.31, z + .0105, .24, vernice((.012, .012, .014), 0))
    riga("MODA DONNA UOMO", -.965, -.315, .1615, .235, bianco, OSWALD)


@insegna("casarano_buio_burger")
def f():
    """L'hamburger col pane nero."""
    scena(tela=(3.2, 1.46))
    pane, r = materiale(tinta("#2b2422"), 0, .4, tinta("#1c1614"), (3, 3, 3), .03, .15, lucido=.45), random.Random(17)
    cupola = [(-1.36, .010), (-1.42, .10), (-1.34, .30), (-1.08, .48), (-.70, .595), (0, .650), (.70, .595), (1.08, .48), (1.34, .30), (1.42, .10), (1.36, .010)]
    forma(margine([[(-1.34, -.330), (1.34, -.330), (1.37, -.42), (1.22, -.530), (-1.22, -.530), (-1.37, -.42)]], 0, .03), pane, .0, .070, .035)
    carne = materiale(tinta("#7a3c1e"), 0, .75, tinta("#52240f"), (14, 14, 14), 0, .9)
    forma([rett(2.94, .150, .070)], carne, .0, .090, .030, 0, -.250)
    formaggio = materiale(tinta("#f8b81e"), 0, .25, tinta("#f0a40c"), (3, 3, 3), 0, lucido=.5)
    dente = [(-1.44, -.120), (1.44, -.120), (1.40, -.185), (1.12, -.170), (.86, -.330), (.62, -.180), (.10, -.170), (-.20, -.300), (-.46, -.175), (-.92, -.180), (-1.14, -.310), (-1.32, -.185)]
    forma(margine([dente], 0, .012), formaggio, .100, .035, .012)
    pomodoro = materiale(tinta("#d8301c"), 0, .2, tinta("#b81e10"), (6, 6, 6), 0, lucido=.7)
    for x in (-.96, -.32, .32, .96):
        forma([rett(.60, .070, .032)], pomodoro, .040, .080, .018, x, -.085)
    lattuga = materiale(tinta("#6cb332"), 0, .4, tinta("#4f9420"), (5, 5, 5), 0, .5, lucido=.3)
    su = [(-1.50 + 3.0 * k / 60, .020) for k in range(61)]
    giu = [(-1.52 + 3.04 * k / 90, -.055 + .034 * math.sin(k * 1.05) + .012 * math.sin(k * .37)) for k in range(91)]
    forma(margine([su + giu[::-1]], 0, .008), lattuga, .080, .050, .014)
    forma(margine([curva(cupola, False)], 0, .02), pane, .070, .050, .050)
    z = .2215
    semi = []
    while len(semi) < 26:                                                                  # il sesamo, attorno al nome
        x, y = r.uniform(-1.24, 1.24), r.uniform(.05, .61)
        if y < .600 - .20 * abs(x / 1.24)**2 and (abs(x) > 1.13 or y > .475) and all(math.hypot(x - a, y - b) > .085 for a, b in semi):
            semi.append((x, y))
            forma(sposta(gira([curva([(-.024, 0), (0, .011), (.026, 0), (0, -.011)])], r.uniform(0, 180)), x, y), vernice(tinta("#f2dca8"), 0), z - .003, .003, .005)
    giallo = vernice(tinta("#ffc62e"), .02)
    testo("BUIO BURGER", LILITA, 0, .255, z, 2.06, giallo, "rilievo", .345, .02)
    sotto("panini · patatine", 0, -.445, .1415, 1.45, giallo, alt=.095)


@insegna("casarano_costa_poco")
def f():
    """Il salvadanaio."""
    scena(tela=(3.2, 1.46))
    rosa, scuro_ = materiale(tinta("#f29aa8"), 0, .22, tinta("#e88496"), (2, 2, 2), .05, lucido=.8), materiale(tinta("#d86a80"), 0, .3, sporco=.03, lucido=.6)
    for x in (-.82, -.52, .52, .84):
        forma(margine([[(x - .115, -.30), (x + .115, -.30), (x + .095, -.545), (x - .095, -.545)]], 0, .02), scuro_ if x in (-.52, .52) else rosa, .0 if x in (-.52, .52) else .020, .050, .020)
    tubi([curva([(-1.30, .12), (-1.42, .20), (-1.48, .10), (-1.40, .04), (-1.38, .16), (-1.50, .27)], False)], scuro_, .03, .022)
    corpo = curva([(-1.34, .02), (-1.24, .30), (-.90, .47), (-.30, .535), (.40, .525), (.90, .43), (1.16, .27), (1.30, .16), (1.32, -.04), (1.18, -.13), (.98, -.26), (.60, -.38), (-.10, -.42), (-.80, -.38), (-1.20, -.24)])
    forma(margine([corpo], 0, .01), rosa, .0, .060, .060)
    forma([curva([(1.27, .19), (1.41, .20), (1.485, .07), (1.41, -.07), (1.27, -.06)])], scuro_, .030, .060, .020)
    for y in (.115, .015):
        pezzo(disco(1.40, y, .020, .030), vernice(tinta("#8c2c44"), 0), .1315)
    forma([curva([(.60, .47), (.66, .66), (.80, .70), (.94, .56), (.96, .40), (.78, .36)])], scuro_, .110, .015, .020)                       # l'orecchio
    lampadine([(1.10, .215)], vernice((.03, .02, .03), 0), .165, .034)
    tubi([curva([(1.10, -.060), (1.17, -.040), (1.22, .000)], False)], vernice(tinta("#8c2c44"), 0), .1805, .010)
    forma([rett(.50, .040, .018)], materiale(tinta("#5a1c2c"), 0, .5, sporco=0), .118, .003, .001, -.08, .497)                             # la fessura e la moneta
    oro = materiale(tinta("#f0b92e"), .35, .25, tinta("#dc9f14"), (4, 4, 4), .03)
    forma([[(x, y) for x, y in cerchio(-.08, .545, .165, .165, 40, 0, 180)]], oro, .050, .020, .008)
    forma([[(x, y) for x, y in cerchio(-.08, .555, .122, .122, 40, 0, 180)]], materiale(tinta("#d8a020"), .35, .3, sporco=0), .087, .002, .001)
    z, crema = .1805, vernice(tinta("#fffaf0", 1.15), .02)
    prugna = vernice(tinta("#7a1636"), .02)
    testo("COSTA POCO", LILITA, -.13, .125, z, 1.92, prugna, "rilievo", .325, .02, contorno=(crema, .026))
    sotto("moda donna · uomo", -.13, -.190, z, 1.45, prugna, alt=.110)


@insegna("casarano_1001_misture")
def f():
    """La lampada magica, col fumo che esce dal becco."""
    scena(tela=(3.2, 1.46))
    oro, scuro_ = materiale(tinta("#eab13a"), .45, .25, tinta("#cf8f1c"), (3, 3, 3), .06, lucido=.4), materiale(tinta("#b87416"), .4, .35, sporco=.05)
    blu = materiale(tinta("#1f4fa0"), 0, .15, sporco=0, lucido=1)
    fumo = [materiale(tinta(a), 0, .8, tinta(b), (3, 3, 3), 0, .1) for a, b in (("#b79be0", "#9a78cc"), ("#d2bdf0", "#b79be0"), ("#e6daf8", "#cdb8ee"))]
    for x, y, q, k in ((-1.38, .30, .075, 0), (-1.36, .42, .105, 0), (-1.24, .53, .130, 1), (-1.04, .56, .140, 0), (-.84, .60, .110, 2), (-1.20, .40, .080, 2), (-.68, .55, .085, 1), (-.54, .60, .060, 2)):
        forma(disco(x, y, q, q * .92), fumo[k], .010 + .008 * k + .004 * (x % .1) * 10, .010, .025)
    tubi([curva([(1.02, .20), (1.30, .30), (1.52, .16), (1.48, -.06), (1.26, -.12), (1.18, .00), (1.30, .06)], False)], oro, .03, .040)               # il manico
    corpo = curva([(-1.49, .215), (-1.36, .245), (-1.10, .130), (-.84, .160), (-.40, .235), (.10, .260), (.62, .240), (1.02, .140), (1.16, -.03), (1.02, -.21), (.66, -.335), (.10, -.375), (-.44, -.345), (-.86, -.225), (-1.18, -.02), (-1.42, .100)])
    forma(margine([corpo], 0, .01), oro, .010, .060, .050)
    forma(margine([[(-.40, -.36), (.62, -.36), (.52, -.43), (.80, -.535), (-.58, -.535), (-.30, -.43)]], 0, .018), scuro_, .0, .060, .020)
    forma(margine([[(-.44, .225), (.66, .225), (.52, .345), (.24, .425), (-.02, .425), (-.30, .345)]], 0, .02), scuro_, .030, .060, .024)          # il coperchio
    forma([rett(1.16, .055, .025)], oro, .060, .070, .014, .11, .235)
    lampadine([(.11, .500)], oro, .07, .070)
    lampadine([(.11, .590)], blu, .07, .035)
    lampadine([(.11 + .22 * k, .335 - .012 * k * k) for k in (-1, 0, 1)], blu, .142, .028)
    z, notte = .1715, vernice(tinta("#3a1466"), .02)
    testo("1001 MISTURE", "CinzelDecorative-Black.ttf", .02, -.045, z, 1.90, notte, "rilievo", .275, contorno=(vernice(tinta("#fff0c4", 1.15), 0), .020))
    sotto("caffè · aperitivi", .02, -.262, z, 1.05, notte, alt=.090)


@insegna("casarano_tuist")
def f():
    """Una caramella incartata, attorcigliata ai due capi."""
    scena(tela=(3.2, 1.30))
    rosa, crema, verde = (materiale(tinta(c), 0, .10, sporco=.02, lucido=1) for c in ("#f0467a", "#fff4e6", "#2ab8a0"))
    for s in (-1, 1):                                                                         # i due capi della carta, a ventaglio
        for k in range(7):
            a0, a1 = -52 + 104 * k / 7, -52 + 104 * (k + 1) / 7
            q = .60 + .035 * (-1)**k
            p = [(s * .97, -.02)] + [(s * (.97 + q * math.cos(math.radians(a))), -.02 + q * .92 * math.sin(math.radians(a))) for a in (a0 + .7, (a0 + a1) / 2, a1 - .7)]
            forma(margine([p[::s]], 0, .003), (rosa, crema)[k % 2], .010 + .004 * (k % 2), .010, .004)
        forma([rett(.075, .180, .03)], verde, .030, .050, .020, s * 1.03, -.02)
    rx, ry = 1.02, .520
    corpo = cerchio(0, 0, rx, ry, 70)[:-1]
    forma([corpo], crema, .030, .060, .050)
    z, strisce = .1905, []
    for k in range(10):                                                                       # le strisce a girandola
        a0 = 36 * k
        su = [(.30 + .70 * t / 12, a0 + 62 * t / 12) for t in range(13)]
        p = [(rx * .995 * q * math.cos(math.radians(a)), ry * .995 * q * math.sin(math.radians(a))) for q, a in su] + [(rx * .995 * q * math.cos(math.radians(a + 18)), ry * .995 * q * math.sin(math.radians(a + 18))) for q, a in su[::-1]]
        pezzo(margine([p], 0, .002), rosa, z)
    forma([cerchio(0, 0, .835, .335, 60)[:-1]], crema, .188, .006, .010)
    zz = .2142
    testo("TUIST", TITAN, 0, .035, zz, 1.36, materiale(tinta("#d8265e"), 0, .2, sporco=.02, lucido=.8), "rilievo", .330, .03)
    sotto("gelato artigianale", 0, -.205, zz, .95, vernice(tinta("#14806e"), 0), alt=.088)
    pezzo(margine(striscia([(-.62 + .020 * k, .415 + .070 * math.sin(math.pi * k / 40)) for k in range(41)], .040), 0, .004), vernice((1, 1, 1), 0), z + .0018)


@insegna("casarano_involution")
def f():
    """Il telefono che torna indietro: ogni modello è più vecchio."""
    scena(tela=(3.2, 1.46))
    nero, grigio, vetro = materiale((.04, .04, .045), 0, .25, sporco=.03, lucido=.6), materiale(tinta("#8a8f98"), 0, .5, sporco=.06), materiale(tinta("#6fd0f0"), 0, .1, tinta("#7a5ae0"), (2, 2, 2), 0, acceso=.35)
    crema, rosso = vernice(tinta("#fff6e2", 1.1), .02), materiale(tinta("#d02a20"), 0, .15, sporco=.03, lucido=1)
    base = materiale(tinta("#1c3f5c"), 0, .4, tinta("#17354e"), (2, 2, 2), .08)
    forma([rett(3.12, .500, .04)], base, .0, .045, .010, 0, -.295)
    y0, z = -.035, .0655
    x = -1.22                                                                                 # il telefonino di oggi
    forma([rett(.330, .640, .045)], nero, .0, .030, .008, x, y0 + .325)
    forma([rett(.290, .585, .030)], vetro, .0462, .001, .0005, x, y0 + .325)
    for i in range(3):
        for j in range(4):
            pezzo([rett(.058, .058, .014)], vernice(tinta(("#f4d03a", "#e8504a", "#5ac86a", "#ffffff")[(i + 2 * j) % 4]), 0), .0485, x=x - .088 + .088 * i, y=y0 + .160 + .100 * j)
    x = -.62                                                                                  # il cellulare con l'antenna
    tubi([[(x + .085, y0 + .50), (x + .085, y0 + .70)]], nero, .04, .016)
    forma([rett(.270, .560, .05)], grigio, .0, .060, .015, x, y0 + .290)
    forma([rett(.205, .130, .015)], materiale(tinta("#a8c84a"), 0, .3, sporco=.02), .0905, .003, .001, x, y0 + .445)
    testo("CIAO", ARCHIVO, x, y0 + .445, .0958, .13, vernice(tinta("#2a3a10"), 0), alt=.05)
    for i in range(3):
        for j in range(4):
            forma([rett(.050, .040, .012)], crema, .0905, .008, .003, x - .068 + .068 * i, y0 + .075 + .072 * j)
    x = .22                                                                                   # il telefono a disco
    forma(margine([[(x - .36, y0), (x + .36, y0), (x + .30, y0 + .22), (x + .17, y0 + .40), (x - .17, y0 + .40), (x - .30, y0 + .22)]], 0, .03), rosso, .0, .060, .030)
    forma([curva([(x - .42, y0 + .475), (x - .38, y0 + .58), (x - .18, y0 + .625), (x + .18, y0 + .625), (x + .38, y0 + .58), (x + .42, y0 + .475), (x + .35, y0 + .415), (x + .24, y0 + .435), (x + .20, y0 + .505), (x - .20, y0 + .505), (x - .24, y0 + .435), (x - .35, y0 + .415)])], rosso, .020, .060, .025)
    forma(disco(x, y0 + .185, .155), crema, .1205, .008, .004)
    for k in range(10):
        a = math.radians(-50 + 30 * k)
        pezzo(disco(x + .108 * math.cos(a), y0 + .185 + .108 * math.sin(a), .024), nero, .1372)
    forma(disco(x, y0 + .185, .050), rosso, .1372, .004, .003)
    x = 1.13                                                                                  # due barattoli e lo spago
    latta = materiale((.70, .70, .73), .6, .3, sporco=.08)
    for d, g in ((-.23, 12), (.24, -10)):
        corpo = sposta(gira([rett(.250, .330, .012)], g), x + d, y0 + .20)
        forma(corpo, latta, .0 + .01 * (d > 0), .060, .015)
        for k in range(4):
            tubi(sposta(gira([[(-.118, -.10 + .065 * k), (.118, -.10 + .065 * k)]], g), x + d, y0 + .20), latta, .094 + .01 * (d > 0), .007)
        forma(sposta(gira([rett(.254, .100, .004)], g), x + d, y0 + .20), (rosso if d < 0 else vernice(tinta("#2f8f4e"), 0)), .0885 + .01 * (d > 0), .003, .001)
    tubi([curva([(x - .27, y0 + .37), (x - .20, y0 + .55), (x, y0 + .44), (x + .16, y0 + .58), (x + .27, y0 + .36)], False)], materiale(tinta("#c8a060"), 0, .9, sporco=0), .07, .011)
    testo("INVOLUTION", RIGHTEOUS, 0, -.222, z, 2.84, crema, "rilievo", .250, .06)
    sotto("smartphone · ricariche", 0, -.440, z, 1.70, vernice(tinta("#7fd8f4", 1.1), 0), alt=.100)
    for x in (-1.34, 1.34):
        pezzo(margine([[(x - .085, -.428), (x + .030, -.428), (x + .030, -.395), (x + .105, -.440), (x + .030, -.485), (x + .030, -.452), (x - .085, -.452)]], 0, .003), rosso, z)


@insegna("casarano_artigiani_dei_granchi")
def f():
    """Un granchio col metro in una chela e il mattarello nell'altra."""
    scena(tela=(3.2, 1.46))
    guscio, scuro_, nero = materiale(tinta("#e0452a"), 0, .3, tinta("#c4321c"), (6, 6, 6), .04, .3, lucido=.6), materiale(tinta("#c4361e"), 0, .35, sporco=.04, lucido=.5), vernice(tinta("#1e140c"), 0)
    for s in (-1, 1):
        for k, (y, x1, y1, x2, y2) in enumerate(((-.12, 1.26, .02, 1.46, -.22), (-.24, 1.22, -.14, 1.36, -.42), (-.34, 1.08, -.30, 1.16, -.53))):     # le zampe
            tubi([[(s * .80, y), (s * x1, y1)]], scuro_, .02 + .005 * k, .042)
            tubi([[(s * x1, y1), (s * (x1 + x2) / 2 + s * .04, (y1 + y2) / 2)], ], scuro_, .02 + .005 * k, .034)
            tubi([[(s * (x1 + x2) / 2 + s * .04, (y1 + y2) / 2), (s * x2, y2)]], scuro_, .02 + .005 * k, .020)
        tubi([curva([(s * .78, .10), (s * 1.06, .16), (s * 1.16, .30)], False)], scuro_, .05, .058)
    metro_ = materiale(tinta("#f6d23a"), 0, .5, sporco=.04)
    forma(sposta(gira([rett(.92, .085, .006)], 8), -1.08, .560), metro_, .060, .010, .003)
    for k in range(16):
        t = -.42 + .056 * k
        pezzo(sposta(gira([[(t - .003, .040), (t + .003, .040), (t + .003, -.005 - .02 * (k % 5 == 0)), (t - .003, -.005 - .02 * (k % 5 == 0))]], 8), -1.08, .560), nero, .0765)
    faggio = legno(tinta("#e2b878"), tinta("#c8965c"), .05)
    c, si = math.cos(math.radians(-8)), math.sin(math.radians(-8))
    tubi([[(1.08 - .46 * c, .555 - .46 * si), (1.08 + .44 * c, .555 + .44 * si)]], faggio, .080, .024)
    tubi([[(1.08 - .30 * c, .555 - .30 * si), (1.08 + .30 * c, .555 + .30 * si)]], faggio, .080, .060)
    for s in (-1, 1):                                                                         # le chele
        X = lambda p: [(s * x, y - .050) for x, y in p][::s]
        forma([curva(X([(1.08, .30), (1.26, .28), (1.40, .42), (1.42, .60), (1.33, .655), (1.27, .52), (1.18, .47), (1.05, .42)]))], guscio, .120, .030, .030)
        forma([curva(X([(1.06, .32), (1.00, .44), (1.00, .60), (1.08, .665), (1.12, .56), (1.17, .47), (1.14, .36)]))], guscio, .150, .020, .025)
    corpo = curva([(0, .335), (.52, .310), (.92, .215), (1.05, .04), (.90, -.24), (.54, -.440), (0, -.495), (-.54, -.440), (-.90, -.24), (-1.05, .04), (-.92, .215), (-.52, .310)])
    for s in (-1, 1):                                                                         # gli occhi
        tubi([[(s * .22, .30), (s * .26, .50)]], scuro_, .05, .030)
        lampadine([(s * .265, .535)], vernice((1, 1, .97), 0), .070, .078)
        lampadine([(s * .250, .530)], nero, .128, .036)
    forma([corpo], guscio, .060, .060, .050)
    z, crema = .2205, vernice(tinta("#fff4dc", 1.12), .02)
    testo("Artigiani", LOBSTER, 0, .150, z + .001, 1.50, crema, "rilievo", .275)
    testo("dei Granchi", LOBSTER, 0, -.110, z + .001, 1.56, crema, "rilievo", .275)
    sotto("pizza al metro · asporto", 0, -.325, z + .001, 1.18, vernice(tinta("#ffd97a", 1.1), 0), alt=.080)


# ---------------------------------------------------------------- Tricase
@insegna("tricase_della_sdazione")
def f():
    """Il treno: la locomotiva e un vagone solo, col nome."""
    scena(tela=(3.2, 1.2))
    nero, blu, crema = vernice((.022, .022, .026), .15), tinta("#23408f"), vernice(CREMA, .08)
    acciaio, grigio = materiale((.55, .56, .58), 1, .35, sporco=.25), vernice(tinta("#8d949c"), .25)
    tubi([[(-1.58, -.505), (1.58, -.505)]], acciaio, .03, .020)
    for i in range(16):
        forma([rett(.11, .045, .005)], legno(tinta("#5a3a22"), tinta("#33200f"), .3), -.01, .02, .004, -1.5 + .2 * i, -.545)
    fig("steam-locomotive", -1.10, .025, .015, .86, nero, alt=.98, stile="rilievo", specchio=True, fondo=vernice(tinta("#3a3d44"), .1))
    corpo = [[(x + .52, y - .05) for x, y in rett(2.04, .68, .05)]]
    forma(margine(corpo, 0, .02), materiale(blu, 0, .35, scuro(blu, .82), (2, 2, 2), .28, lucido=.5), 0, .05, .010)
    tetto = [(-.56, .27), (1.60, .27)] + [(.52 + 1.08 * math.cos(math.radians(a)), .27 + .14 * math.sin(math.radians(a))) for a in range(6, 175, 6)]
    forma(margine([tetto], 0, .012), grigio, .01, .055, .010)
    z, oro = .0705, vernice(tinta("#e9bd55"), .06)
    pezzo([[(x + .52, y - .05) for x, y in a] for a in telaio(1.94, .58, .03, .010)], oro, z)
    for x in (-.28, .06, .98, 1.32):
        forma(disco(x, -.44, .105), nero, .03, .03, .008)
        forma(disco(x, -.44, .055), acciaio, .076, .004, .003)
    testo("Bar", OLEO, .52, .145, z, .50, oro, alt=.16)
    testo("DELLA STAZIONE", OSWALD, .52, -.065, z, 1.78, crema, "rilievo", .22, .03, 700)
    sotto("caffè · cornetti · pasticciotti", .52, -.255, z, 1.42, crema, alt=.080)


@insegna("tricase_il_gerato_da_mimmo")
def f():
    """Un ghiacciolo di tre metri, già morso."""
    scena(tela=(3.2, 1.1))
    stecco = legno(tinta("#e6c792"), tinta("#c79c5e"), .15)
    forma([rett(.75, .19, .09)], stecco, .02, .03, .010, 1.20, .0)
    corpo = [(-1.52, -.42), (.90, -.42), (.98, -.34), (.98, .34), (.90, .42), (-1.10, .42)] + [(-1.10 + .42 * math.cos(math.radians(a)), .42 * math.sin(math.radians(a))) for a in range(96, 265, 8)] + [(-1.10, -.42)]
    corpo = [corpo[1:]]
    morsi = [cerchio(-1.22 + .19 * i, .47 - .05 * i * (i - 1) * .3, .155, n=24)[:-1] for i in range(3)]
    forma(margine(corpo, -.035, .02), vernice(tinta("#fdeed8"), .04), 0, .055, .012)              # la crema dentro, dove manca un morso
    glassa = margine(corpo, 0, .03, meno=[[(1.02, -.5), (.86, -.5), (.90, -.3), (.84, -.12), (.91, .06), (.85, .22), (.90, .5), (1.02, .5)]] + morsi)
    rosa = materiale(tinta("#e8508a"), 0, .16, tinta("#d63d77"), (2, 2, 2), .06, lucido=1)
    forma(glassa, rosa, .035, .05, .022)
    z = .1295
    r, colori = random.Random(2), [vernice(tinta(c), 0) for c in ("#fff2c9", "#7fd6c2", "#ffd23a", "#ffffff")]
    for i in range(64):                                                             # le codette di zucchero
        x, y = r.uniform(-1.42, .78), r.uniform(-.36, .36)
        if (abs(y) > .27 and not (x < -.68 and y > 0) and not (y < 0 and abs(x + .24) < .56)) or x < -1.18 and y < .15 or x > .62:
            pezzo(gira([rett(.050, .015, .006)], r.uniform(0, 180)), colori[i % 4], z, x=x, y=y)
    crema = vernice(tinta("#fff4e0", 1.1), .02)
    testo("Il Gelato", TITAN, -.24, .115, z, 1.52, crema, "rilievo", .28)
    testo("da Mimmu", PACIFICO, -.24, -.130, z, .92, vernice(tinta("#5a1c30"), .02), "dipinta", .22)
    sotto("gelati · spumoni", -.24, -.315, z, .92, crema, alt=.082)


@insegna("tricase_corlu_1980")
def f():
    """Uno smeraldo tagliato a gradini."""
    scena(tela=(3.2, 1.1))
    ott = lambda w, h, t: [(-w + t, -h), (w - t, -h), (w, -h + t), (w, h - t), (w - t, h), (-w + t, h), (-w, h - t), (-w, -h + t)]
    oro = materiale((.90, .56, .14), 1, .20, sporco=.08)
    forma([ott(1.55, .505, .22)], oro, 0, .030, .010)
    gradini = [ott(1.505, .460, .205), ott(1.36, .355, .155), ott(1.235, .265, .115)]
    luce = [.55, .95, 1.35, 1.0, 1.75, 1.30, .85, .62]                                                 # ogni faccetta prende la luce a modo suo
    for g, (a, b) in enumerate(zip(gradini, gradini[1:])):
        for i in range(8):
            j = (i + 1) % 8
            k = luce[i] * (1.0 if g == 0 else 1.22)
            c = tuple(min(1, v * k) for v in tinta("#0f7a56"))
            forma([[a[i], a[j], b[j], b[i]]], materiale(c, .15, .07, scuro(c, .7), (1.3, 1.3, 1.3), .02, lucido=1), .048 + .010 * g, .006, .0014)
    forma([gradini[2]], materiale(tinta("#0b5d42"), .15, .07, tinta("#0f7a56"), (.9, .9, .9), .02, lucido=1), .066, .006, .0018)
    for x, y in ((-1.40, .36), (1.40, .36), (-1.40, -.36), (1.40, -.36), (0, .475), (0, -.475)):           # le griffe
        lampadine([(x, y)], oro, .062, .042)
    z, chiaro = .0765, materiale(tinta("#ffe9b0", 1.1), .4, .2, tinta("#f2cf7a"), (3, 3, 3), .03)
    testo("CORLÙ", CINZEL, 0, .045, z, 1.55, chiaro, "rilievo", .32, .12, 900)
    sotto("1980 · oro · argento", 0, -.200, z, 1.10, chiaro, JOSEFINO, .078, .10)


@insegna("tricase_mariaccomciature")
def f():
    """Una spazzola per capelli."""
    scena(tela=(3.2, 1.36))
    legno_, rosa = legno(tinta("#b8763c"), tinta("#8a5222"), .10), materiale(tinta("#f7c9cf"), 0, .45, tinta("#efb2bb"), (3, 3, 3), .05, lucido=.2)
    r = random.Random(4)
    corpo = curva([(-1.50, .09), (-1.38, .42), (-.98, .60), (-.40, .625), (.12, .55), (.42, .34), (.62, .215), (1.00, .190), (1.36, .200), (1.52, .09), (1.36, -.020), (1.00, -.010), (.62, -.035), (.42, -.160), (.12, -.37), (-.40, -.445), (-.98, -.42), (-1.38, -.24)])
    for i in range(46):                                                                    # le setole, tutte attorno
        x = -1.36 + 1.72 * i / 45
        y = -.40 + .17 * abs((x + .5) / .92)**3
        tubi([[(x, y), (x + r.uniform(-.008, .008), y - .125)]], ferro(), -.02, .0075)
        lampadine([(x, y - .125)], vernice(tinta("#f4efe4"), 0), -.02, .012)
    forma(margine([corpo], 0, .01), legno_, 0, .050, .035)
    cuscino = curva([(-1.40, .09), (-1.28, .36), (-.94, .52), (-.40, .545), (.08, .465), (.30, .27), (.36, .09), (.30, -.09), (.08, -.285), (-.40, -.365), (-.94, -.34), (-1.28, -.18)])
    forma(margine([cuscino], 0, .01), rosa, .112, .012, .016)
    z, scuro_ = .1575, vernice(tinta("#7a1838"), .02)
    testo("Maria", PACIFICO, -.52, .285, z, 1.05, scuro_, "rilievo", .300)
    testo("Acconciature", OLEO, -.52, -.045, z, 1.54, scuro_, "rilievo", .250)
    sotto("taglio · piega", .92, .092, .1205, .80, vernice(tinta("#fff0d4", 1.15), 0), alt=.105)


@insegna("tricase_piante_e_petali_l_orchidea")
def f():
    """L'annaffiatoio, che ha già fatto effetto."""
    scena(tela=(3.2, 1.16))
    zinco, bordo = materiale(tinta("#7fb8a4"), .15, .35, tinta("#68a28e"), (3, 3, 3), .16, .1, lucido=.4), materiale(tinta("#5d9480"), .15, .35, sporco=.1, lucido=.4)
    corpo = [(-.62, .36), (1.12, .36), (1.20, -.44), (-.70, -.44)]
    forma(margine([[(-.62, -.36), (-.62, -.20), (-1.22, .30), (-1.29, .24)]], 0, .012), zinco, .010, .030, .016)            # il becco
    forma(margine([[(-1.20, .37), (-1.33, .17), (-1.44, .20), (-1.27, .47)]], 0, .012), bordo, .020, .050, .014)
    tubi([curva([(1.17, -.20), (1.44, -.12), (1.50, .14), (1.32, .33), (1.13, .30)], False)], bordo, .04, .034)
    tubi([curva([(-.40, .36), (-.20, .52), (.26, .52), (.44, .36)], False)], bordo, .02, .030)
    forma(margine([corpo], 0, .02), zinco, .0, .060, .024)
    for y, w in ((.325, 1.80), (-.405, 1.93)):
        forma([rett(w, .060, .028)], bordo, .060, .044, .010, .25, y)
    acqua = materiale(tinta("#9fd4ee"), 0, .05, sporco=0, lucido=1)
    r = random.Random(2)
    for i in range(14):
        k = r.random()
        lampadine([(-1.40 - .13 * k + .10 * r.random(), .12 - .52 * k)], acqua, .04, .013 + .008 * r.random())
    z, crema = .1135, vernice(tinta("#fffaec", 1.15), .02)
    testo("Piante e Petali", POPPINS, .00, .190, z, 1.05, crema, alt=.120, spazio=.02, grasso=.002)
    testo("L'Orchidea", LOBSTER, .00, -.055, z, 1.22, crema, "rilievo", .310, contorno=(vernice(tinta("#2c5c4c"), 0), .016))
    sotto("fiori · piante", .00, -.300, z, .86, crema, alt=.090)
    gambo, petalo, cuore = vernice(tinta("#4a7a34"), .05), materiale(tinta("#e58ad0"), 0, .5, tinta("#c85ab0"), (8, 8, 8), 0, .15), vernice(tinta("#8c1a6a"), 0)
    tubi([curva([(1.02, -.42), (.92, -.10), (.96, .16), (.84, .37)], False)], gambo, .150, .013)
    for (x, y, q, g) in ((.86, .33, .150, 10), (1.00, .06, .135, -14), (.90, -.21, .115, 8)):                            # le orchidee sullo stelo
        for a, lungo_, largo_, dz in ((90, 1.0, .40, 0), (215, .95, .38, .002), (325, .95, .38, .004), (12, 1.0, .72, .010), (168, 1.0, .72, .012)):
            foglia = curva([(0, 0), (.45 * q, .5 * largo_ * q), (.85 * q * lungo_, .36 * largo_ * q), (q * lungo_, 0), (.85 * q * lungo_, -.36 * largo_ * q), (.45 * q, -.5 * largo_ * q)])
            forma(sposta(gira([foglia], a + g), x, y), petalo, .160 + dz, .004, .005)
        forma(sposta(gira([curva([(0, .10 * q), (.20 * q, -.05 * q), (.13 * q, -.42 * q), (0, -.30 * q), (-.13 * q, -.42 * q), (-.20 * q, -.05 * q)])], g), x, y), cuore, .184, .004, .004)
        lampadine([(x, y + .02 * q)], vernice(tinta("#f8d648"), 0), .194, .13 * q)


@insegna("tricase_capbuccini")
def f():
    """Una tazza larga, con la schiuma che trabocca."""
    scena(tela=(3.2, 1.46))
    terra = materiale(tinta("#a8501f"), 0, .2, tinta("#8e3f14"), (2, 2, 2), .06, lucido=.8)
    schiuma, r = materiale(tinta("#fff6e4", 1.1), 0, .6, tinta("#f2dfbe"), (5, 5, 5), .02, .3), random.Random(3)
    forma(margine([[(-1.55, -.360), (1.55, -.360), (1.50, -.420), (1.12, -.520), (-1.12, -.520), (-1.50, -.420)]], 0, .02), terra, .0, .060, .015)
    tubi([curva([(1.18, .23), (1.46, .22), (1.55, .03), (1.40, -.16), (1.02, -.20)], False)], terra, .02, .052)
    for x in (-1.0, -.68, -.34, 0, .34, .68, 1.0):                                              # la schiuma
        forma(disco(x, .360 + .085 * (1 - (x / 1.1)**2), .26, .20), schiuma, .010 + .003 * abs(x), .030, .050)
    for i in range(260):                                                                    # il cacao
        x = r.gauss(0, .42)
        if abs(x) < 1.0:
            pezzo(disco(x, r.uniform(.335, .56) + .045 * (1 - (x / 1.0)**2), r.uniform(.004, .010)), vernice(tinta("#6e3412"), 0), .150)
    bordo = [(-1.26, .285), (1.26, .285)]
    corpo = [bordo[0], bordo[1], (1.21, .08), (1.05, -.12), (.72, -.27), (.45, -.32), (-.45, -.32), (-.72, -.27), (-1.05, -.12), (-1.21, .08)]
    forma(margine([curva(corpo[1:], False) + [bordo[0]]], 0, .015), terra, .060, .040, .045)
    goccia = curva([(-1.20, .33), (1.20, .33), (1.21, .22), (1.00, .195), (.86, .23), (.58, .235), (.30, .245), (-.10, .235), (-.62, .24), (-.82, .16), (-.90, .05), (-.98, .16), (-1.10, .225), (-1.21, .22)])
    forma(margine([goccia], 0, .010), schiuma, .165, .015, .022)
    z, crema = .1905, vernice(tinta("#fff3da", 1.15), .02)
    testo("Cappuccini", LOBSTER, .03, -.030, z, 1.78, crema, "rilievo", .375)
    testo("caffè · cornetti · pasticciotti", POPPINS, 0, -.450, .0905, 1.85, crema, alt=.090, spazio=.03, grasso=.001)


@insegna("tricase_bio_semza")
def f():
    """Una carota col ciuffo."""
    scena(tela=(3.2, 1.36))
    arancio, scuro_, verdi = materiale(tinta("#f07a1a"), 0, .45, tinta("#e2660c"), (2, 9, 3), .04, .2, lucido=.3), vernice(tinta("#b84a08"), 0), [materiale(tinta(c), 0, .5, sporco=.04) for c in ("#4f9a2c", "#6cb43a", "#3f8424")]
    for k, (g, q) in enumerate(((180, .56), (158, .60), (204, .54), (140, .56), (222, .46), (120, .46))):     # il ciuffo
        stelo = [(-.96 + q * t * math.cos(math.radians(g + 10 * t)), .06 + q * t * math.sin(math.radians(g + 10 * t))) for t in (0, .25, .5, .75, 1)]
        tubi([curva(stelo, False)], verdi[2], .010 + .012 * k, .016)
        for j, (x, y) in enumerate(curva(stelo, False)[6::4]):
            for s in (-1, 1):
                forma(margine(sposta(gira([curva([(0, 0), (.050, .030), (.120, 0), (.050, -.030)])], g + s * 48), x, y), 0, .003), verdi[(k + j) % 2], .012 + .012 * k + .0016 * j + .0008 * (s > 0), .004, .003)
        forma(margine(sposta(gira([curva([(0, 0), (.050, .036), (.130, 0), (.050, -.036)])], g + 10), *stelo[-1]), 0, .003), verdi[k % 2], .014 + .012 * k, .004, .003)
    corpo = curva([(-.98, .10), (-.94, .36), (-.74, .465), (-.30, .440), (.40, .330), (1.05, .165), (1.44, .030), (1.545, -.055), (1.40, -.110), (1.00, -.190), (.30, -.310), (-.40, -.385), (-.78, -.370), (-.95, -.24)])
    forma(margine([corpo], 0, .01), arancio, .100, .060, .050)
    z = .2605
    for x, da, w in ((-.80, 1, .20), (-.62, -1, .16), (-.18, 1, .13), (.86, 1, .13), (1.10, -1, .09), (1.28, 1, .07)):      # le grinze
        giu, su = da_a(corpo, x)
        y = su if da > 0 else giu
        pezzo([striscia([(x + .012 * math.sin(3 * t), y - da * (.012 + w * t)) for t in (0, .25, .5, .75, 1)], .016)[0]], scuro_, z)
    crema = vernice(tinta("#fff6e2", 1.12), .02)
    piega = lambda x, y: (x + .0, y * (1.06 - .30 * x) - .012 * x)
    testo("BIO & SENZA", LILITA, .10, .085, z + .001, 1.86, crema, "rilievo", .330, .02, piega=piega)
    testo("alimentari · casa", POPPINS, -.13, -.215, z + .001, 1.16, vernice(tinta("#6a2404"), 0), alt=.092, spazio=.04, grasso=.0012, piega=lambda x, y: (x, y + .060 * x))


@insegna("tricase_dorcemente_cake_design")
def f():
    """La tasca da pasticciere, che ha appena scritto il nome sulla torta."""
    scena(tela=(3.2, 1.46))
    cioc, panna, rosa = materiale(tinta("#5a2c18"), 0, .15, tinta("#4a2212"), (2, 2, 2), .02, lucido=1), materiale(tinta("#fff4e2", 1.12), 0, .45, sporco=.02, lucido=.3), materiale(tinta("#f28aa8", 1.1), 0, .30, sporco=.02, lucido=.5)
    pan = materiale(tinta("#eab868"), 0, .9, tinta("#d29a48"), (24, 24, 24), .05, .6)
    forma(margine([[(-1.50, -.52), (1.50, -.52), (1.50, -.10), (-1.50, -.10)]], 0, .02), pan, .0, .050, .015)
    forma([rett(3.00, .070, .02)], rosa, .010, .062, .015, 0, -.375)
    r = random.Random(2)
    xs = [-1.50 + .25 * k for k in range(13)]
    colate = [(-1.53, -.02), (1.53, -.02), (1.53, -.17)] + [q for k, x in enumerate(xs[::-1]) for q in (((x + .055, -.20), (x, -.235 - r.uniform(0, .08)), (x - .055, -.20)) if 0 < k < 12 else ((x, -.20),))] + [(-1.53, -.17)]
    copri = [(-1.53, .14), (-1.40, .20), (0, .215), (1.40, .20), (1.53, .14)]
    orlo = curva([(1.53, -.12)] + colate[3:-1] + [(-1.53, -.12)], False)
    forma(margine([curva(copri, False) + orlo], 0, .010), cioc, .072, .020, .014)
    z = .1205
    testo("Dolcemente", PACIFICO, -.30, .165, z, 2.18, rosa, "scatola", .420, contorno=(cioc, .045))
    for k in range(17):                                                                       # i ciuffetti di panna sul bordo della torta
        x = -1.48 + .185 * k
        forma(disco(x, -.500, .080, .058), panna, .030, .030, .025)
        forma(disco(x, -.490, .045, .034), panna, .100, .010, .018)
    testo("Cake Design", KAUSHAN, -.78, -.170, .1405, 1.20, panna, "rilievo", .160, .02)
    sotto("pasticciotti · dolci salentini", .60, -.165, .1405, 1.46, vernice(tinta("#ffd0dc", 1.1), 0), alt=.085)
    tela_ = materiale(tinta("#f4ece0", 1.08), 0, .6, tinta("#e2d4c0"), (5, 5, 5), .05, .15)     # la tasca, in alto a destra
    q = lambda p: [(.98 + x, .300 + y) for x, y in gira([p], 27)[0]]
    forma(margine([q([(.10, -.050), (.46, -.140), (.52, 0), (.46, .140), (.10, .050)])], 0, .015), tela_, .190, .050, .035)
    forma(margine([q([(-.05, -.022), (.12, -.060), (.12, .060), (-.05, .022)])], 0, .004), materiale((.74, .74, .77), .7, .2, sporco=.04), .205, .040, .012)
    tubi([q([(.20, -.03), (.42, -.07)]), q([(.22, .035), (.44, .075)])], vernice(tinta("#cbb898"), 0), .312, .006)


@insegna("tricase_pizza_roma_72")
def f():
    """Il Colosseo, con la mozzarella che cola."""
    scena(tela=(3.2, 1.46))
    pietra_, buio = materiale(tinta("#e2c490"), 0, .85, tinta("#c8a266"), (5, 5, 5), .12, .45), vernice(tinta("#4a2c18"), 0)
    curvo = lambda x, y: (x, y - .075 * (1 - (x / 1.45)**2) + .030)
    alto_ = lambda x: .60 if x < .20 else (.50 if x < .46 else (.385 if x < .80 else .270))
    n, w = 17, 2.90 / 17
    for k in range(n):                                                                        # un'arcata per volta
        x0 = -1.45 + w * k
        xm = x0 + w / 2
        su = alto_(xm)
        forma(margine([[curvo(x0 - .001, -.16), curvo(x0 + w + .001, -.16), curvo(x0 + w + .001, su), curvo(x0 - .001, su)]], 0, .002), pietra_, .0 + .0025 * (k % 2), .050, .003)
        zz = .0585
        for y, h in ((-.095, .155), (.105, .150), (.300, .140)):
            if y + h > su - .02 or (y > .25 and xm > .42):
                continue
            a = w * .28
            arco_ = [(xm - a, y), (xm + a, y), (xm + a, y + h * .62)] + [(xm + a * math.cos(math.radians(t)), y + h * .62 + a * 1.1 * math.sin(math.radians(t))) for t in range(15, 181, 15)]
            pezzo([[curvo(*p) for p in arco_]], buio, zz)
        if su > .59:
            pezzo([[curvo(xm - .022, .500), curvo(xm + .022, .500), curvo(xm + .022, .548), curvo(xm - .022, .548)]], buio, zz)
    for y, x1 in ((.085, 1.44), (.283, .79), (.475, .19)):
        tubi([[curvo(-1.45 + (x1 + 1.45) * t / 30, y) for t in range(31)]], pietra_, .055, .014)
    sugo, mozza = materiale(tinta("#c8281a"), 0, .25, tinta("#a81c10"), (6, 6, 6), .02, lucido=.7), materiale(tinta("#fff2cc", 1.12), 0, .3, tinta("#ffe098"), (5, 5, 5), .02, lucido=.6)
    r = random.Random(8)
    def colata(m, z, su_, lungo_, da, a, passo):
        x, p = da, []
        while x < a:
            s = alto_(min(x + passo / 2, 1.44))
            p += [(x + passo * .22, curvo(x, s)[1] - .035), (x + passo * .50, curvo(x, s)[1] - .06 - r.uniform(.3, 1) * lungo_), (x + passo * .78, curvo(x, s)[1] - .035)]
            x += passo
        cima = [(da, curvo(da, alto_(da + .01))[1] + su_)]
        for q in (.20, .46, .80):
            if da < q < a:
                cima += [(q - .004, curvo(q, alto_(q - .01))[1] + su_), (q + .012, curvo(q, alto_(q + .02))[1] + su_)]
        cima += [(a, curvo(a, alto_(a - .01))[1] + su_)]
        forma(margine([cima[::1] + curva(p, False)[::-1]], 0, .012), m, z, .010, .012)
    colata(sugo, .062, .045, .13, -1.46, 1.46, .182)
    colata(mozza, .086, .030, .10, -1.40, 1.40, .233)
    for x, g in ((-1.05, 20), (-.35, -15), (.10, 30)):
        forma(margine(sposta(gira([curva([(-.075, 0), (0, .040), (.075, 0), (0, -.040)])], g), x, .610), 0, .003), materiale(tinta("#3f8f34"), 0, .5, sporco=.03), .118, .006, .006)
    rosso, crema = materiale(tinta("#a81c18"), 0, .35, tinta("#8e1412"), (2, 2, 2), .08), vernice(tinta("#fff4dc", 1.12), .02)
    forma([rett(3.10, .420, .03)], rosso, .030, .060, .010, 0, -.340)
    testo("PIZZA ROMA 72", BUNGEE, 0, -.290, .1112, 2.84, crema, "rilievo", .230, .02)
    sotto("pizze · rustici · panzerotti", 0, -.480, .1112, 1.72, vernice(tinta("#ffd04a", 1.1), 0), alt=.082)


@insegna("tricase_calzetonia")
def f():
    """Un calzino a righe steso ad asciugare."""
    scena(tela=(3.2, 1.46))
    lana, riga, tallone = materiale(tinta("#2a9d9a"), 0, .95, tinta("#228684"), (30, 6, 10), .04, .6), materiale(tinta("#fff0d8", 1.1), 0, .95, tinta("#efdcbc"), (30, 6, 10), .04, .6), materiale(tinta("#f2623a"), 0, .95, tinta("#dc4e28"), (12, 12, 12), .04, .6)
    corpo = margine([[(-1.46, .02), (-1.46, .56), (.60, .58)] + [(.60 + .84 * math.sin(math.radians(a)), .0 + .58 * math.cos(math.radians(a))) for a in range(6, 85, 6)] + [(1.45, -.06), (1.47, -.30)] + [(1.17 + .30 * math.cos(math.radians(a)), -.30 - .235 * math.sin(math.radians(a))) for a in range(10, 171, 10)] + [(.87, -.28), (.86, -.12), (.76, .0), (.60, .04)]], 0, .02)
    forma(corpo, lana, .0, .040, .035)
    z = .1105
    def dentro(anelli, m, dz=0.):                                                              # un ritaglio della calza, di un altro colore
        fuori = margine(anelli, 0, .001, meno=corpo)
        pezzo(margine(anelli, 0, .003, meno=fuori), m, z + dz)
    dentro([[(-1.60, -.1), (-1.22, -.1), (-1.22, .70), (-1.60, .70)]], riga)
    for x in (-1.40, -1.33, -1.26):
        dentro([[(x - .007, -.1), (x + .007, -.1), (x + .007, .70), (x - .007, .70)]], vernice(tinta("#d8c4a0"), 0), .0018)
    dentro([[(.98, .70), (1.60, .70), (1.60, .02), (1.32, .06)]], tallone)
    dentro([[(.7, -.36), (1.60, -.36), (1.60, -.70), (.7, -.70)]], tallone)
    for y in (-.13, -.25):
        dentro([[(.7, y - .030), (1.60, y - .030), (1.60, y + .030), (.7, y + .030)]], riga, .0009)
    for x in (.80,):
        dentro([[(x, -.05), (x + .075, -.05), (x + .010, .70), (x - .065, .70)]], riga, .0009)
    dentro([[(-1.12, -.1), (-1.045, -.1), (-1.045, .70), (-1.12, .70)]], riga, .0009)
    crema = vernice(tinta("#fff6e2", 1.12), .02)
    testo("Calzetonia", LOBSTER, -.150, .295, z + .002, 1.62, crema, "rilievo", .370, .01)
    forma([rett(1.86, .200, .10)], materiale(tinta("#f2623a"), 0, .4, sporco=.05), .0, .024, .008, -.42, -.230)
    sotto("moda donna · uomo", -.42, -.230, .0405, 1.56, crema, alt=.105)
    faggio = legno(tinta("#e2b878"), tinta("#c8965c"), .06)
    tubi([[(-1.59, .655), (1.59, .655)]], materiale(tinta("#e8dcc0"), 0, .8, sporco=0), -.01, .010)
    for x in (-1.10, .40):
        for s in (-1, 1):
            forma(margine([[(x + s * .005, .715), (x + s * .040, .715), (x + s * .034, .49), (x + s * .008, .47)][::s]], 0, .004), faggio, .090, .040, .006)
        tubi([[(x - .036, .625), (x + .036, .625)]], materiale((.6, .6, .63), .7, .3, sporco=0), .146, .008)


# ---------------------------------------------------------------- Copertino
@insegna("copertino_duca_of_florence")
def f():
    """Un'etichetta di stoffa cucita, col bordo a zigzag."""
    scena(tela=(3.2, 1.12))
    w, h, d = 1.50, .47, .028
    zig = [(-w + 2 * w * k / 54, -h - d * (k % 2)) for k in range(54)] + [(w + d * (k % 2), -h + 2 * h * k / 18) for k in range(18)] + [(w - 2 * w * k / 54, h + d * (k % 2)) for k in range(54)] + [(-w - d * (k % 2), h - 2 * h * k / 18) for k in range(18)]
    tela = materiale(tinta("#7a1726"), 0, .95, tinta("#5e0f1c"), (70, 9, 30), .12, .7)
    forma([zig], tela, 0, .012, .004)
    z, filo, oro = .0205, vernice(tinta("#f0dca8"), .06), materiale(tinta("#e0a93c"), 0, .6, tinta("#b8801f"), (60, 60, 60), .05, .5)
    cucitura = lungo(rett(2.84, .82, .03), .034)
    tubi([[cucitura[k], cucitura[k + 1]] for k in range(0, len(cucitura) - 1, 2)], filo, z - .002, .0055)
    for s in (-1, 1):                                                             # due bottoni di madreperla
        forma([cerchio(s * 1.27, 0, .085, n=40)[:-1]] + [cerchio(s * 1.27 + a, b, .013, n=12)[:-1] for a in (-.024, .024) for b in (-.024, .024)], materiale(tinta("#f4efe4", 1.1), .1, .15, tinta("#d9cfe0"), (5, 5, 5), .05, lucido=1), z, .012, .006)
    fig("fleur-de-lys", 0, .275, z, .20, oro, alt=.22, stile="rilievo")
    testo("Duca", ABRIL, -.52, -.03, z, .94, filo, "rilievo", .36)
    testo("of Florence", PLAYBALL, .52, -.04, z, 1.00, oro, "rilievo", .29, grasso=.004)
    sotto("moda donna · uomo", 0, -.30, z, 1.25, filo, JOSEFINO, .090, .12)


@insegna("copertino_el_gazar_pub")
def f():
    """Il cammello sulle dune, davanti al sole."""
    scena(tela=(3.2, 1.46))
    forma(disco(-.78, .18, .53), materiale(tinta("#f07a2a"), 0, .35, tinta("#e05c1c"), (1.6, 1.6, 1.6), .10, acceso=.35), -.02, .03, .008)
    dietro = [(x / 30 * 1.50, .02 + .10 * math.sin(x / 30 * 2.6 + 2.2)) for x in range(-30, 31)]
    forma(margine([[(-1.50, -.50), (1.50, -.50)] + dietro[::-1]], 0, .03), materiale(tinta("#c98a3c"), 0, .8, tinta("#b57428"), (2, 8, 2), .15, .3), 0, .03, .008)
    davanti = [(x / 30 * 1.54, -.06 + .085 * math.sin(x / 30 * 2.9 - .5)) for x in range(-30, 31)]
    forma(margine([[(-1.54, -.54), (1.54, -.54)] + davanti[::-1]], 0, .03), materiale(tinta("#edc070"), 0, .8, tinta("#dca650"), (2, 8, 2), .15, .3), .035, .03, .008)
    notte = vernice(tinta("#2b1a14"), .04)
    fig("camel", -.78, .245, .050, .70, notte, stile="rilievo")
    fig("palm-tree", 1.12, .29, .030, .46, vernice(tinta("#2f5a34"), .06), alt=.58, stile="rilievo")
    z = .0815
    testo("El Gazar", LOBSTER, -.10, -.275, z, 1.75, vernice(tinta("#7c1f1c"), .05), "rilievo", .34)
    testo("PUB", JOSEFINO, 1.12, -.215, z, .42, notte, alt=.13, spazio=.10)
    sotto("birre · panini", 1.12, -.385, z, .66, notte, alt=.085)


@insegna("copertino_est_cafe_3")
def f():
    """Il sole che sorge a est, a raggiera."""
    scena(tela=(3.2, 1.46))
    n, c = 15, (0., -.13)
    colori = [materiale(tinta(e), 0, .4, tinta(f), (2, 2, 2), .16) for e, f in (("#f7c948", "#efb52e"), ("#ef8a2c", "#e07a1e"))]
    for i in range(n):
        a, b = math.radians(180 * i / n + 1.1), math.radians(180 * (i + 1) / n - 1.1)
        lungo_ = 1. if i % 2 == 0 else .86
        fuori = [(c[0] + 1.52 * lungo_ * math.cos(a + (b - a) * k / 5), c[1] + .84 * lungo_ * math.sin(a + (b - a) * k / 5)) for k in range(6)]
        forma(margine([[(c[0] + .30 * math.cos(b), c[1] + .30 * math.sin(b)), (c[0] + .30 * math.cos(a), c[1] + .30 * math.sin(a))] + fuori], 0, .006), colori[i % 2], 0, .022, .005)
    forma([cerchio(0, -.13, .46, .42, 48, 0, 180)], materiale(tinta("#d8432a"), 0, .35, tinta("#c43420"), (2, 2, 2), .12, lucido=.4), .02, .03, .010)
    testo("3", LILITA, 0, .055, .070, .40, vernice(CREMA, .04), "rilievo", .32)
    bruno = materiale(tinta("#5a2a16"), 0, .45, tinta("#47200f"), (2, 2, 2), .22, .06)
    forma([[(x, y - .335) for x, y in rett(3.06, .42, .04)]], bruno, .03, .035, .010)
    z = .0855
    testo("EST CAFÈ", RIGHTEOUS, 0, -.275, z, 1.85, vernice(tinta("#ffd766"), .05), "rilievo", .24, .10)
    sotto("caffè · cornetti · pasticciotti", 0, -.470, z, 1.70, vernice(CREMA, .05), alt=.085)


@insegna("copertino_arco_di_vino")
def f():
    """Un arco di pietra coi grappoli che pendono."""
    scena(tela=(3.2, 1.46))
    pietre = [materiale(tinta(a), 0, .85, tinta(b), (7, 7, 7), .28, .6) for a, b in (("#e6cf9c", "#d2b47a"), ("#dcc18a", "#c8a66a"), ("#ead8ac", "#d8bd86"))]
    R, yc, h = 1.475, -1.215, .445                                                           # raggio di sotto, centro, spessore
    n, mezzo = 11, 49.5
    p = lambda a, q: (q * math.sin(math.radians(a)), yc + q * math.cos(math.radians(a)))
    for i in range(n):
        a0, a1 = -mezzo + 2 * mezzo * i / n, -mezzo + 2 * mezzo * (i + 1) / n
        chiave = .05 if i == n // 2 else 0
        cuneo = [p(a0 + (a1 - a0) * k / 6, R - chiave * .6) for k in range(7)] + [p(a1 - (a1 - a0) * k / 6, R + h + chiave * .3) for k in range(7)]
        forma(margine([cuneo], -.007, .012), pietre[i % 3], .0 + (.012 if chiave else 0), .070, .012)
    for s in (-1, 1):                                                                    # le imposte
        forma(margine([[(s * 1.125, -.255), (s * 1.465, .035), (s * 1.545, .035), (s * 1.545, -.255)]], -.004, .010), pietre[0], .0, .070, .012)
        forma([rett(.56, .115, .012)], pietre[1], .0, .100, .012, s * 1.300, -.335)
        forma([rett(.46, .160, .010)], pietre[2], .0, .070, .012, s * 1.300, -.470)
    vino = vernice(tinta("#6a0f2e"), .04)
    giro = arco(R + h * .47)
    testo("Arco di Vino", CINZEL, 0, yc + R + h * .47 + .030, .108, 1.90, vino, "rilievo", .27, .03, 900, piega=lambda x, y: giro(x, y))
    uva, foglia = [materiale(tinta(a), 0, .2, tinta(b), (6, 6, 6), 0, lucido=.8) for a, b in (("#6a1a4a", "#4a0c32"), ("#7c2456", "#58123c"))], materiale(tinta("#4f7f2e"), 0, .5, tinta("#3a641e"), (8, 8, 8), .05, .2)
    r = random.Random(1)
    for gx in (-.70, .70):
        gy = -.030
        tubi([curva([(gx, yc + math.sqrt(R * R - gx * gx) + .02), (gx + .01, gy + .10), (gx, gy)], False)], vernice(tinta("#5a4020"), 0), .03, .012)
        for riga in range(6):
            for k in range(5 - riga if riga else 4):
                x = gx + (k - ((5 - riga if riga else 4) - 1) / 2) * .082
                lampadine([(x + r.uniform(-.008, .008), gy - .03 - .072 * riga)], uva[(k + riga) % 2], .05 + .012 * (k % 2), .049)
        for s in (-1, 1):
            f_ = curva([(0, 0), (.05, .07), (.13, .08), (.21, .03), (.17, -.03), (.09, -.05)])
            forma(sposta(gira([f_], 8, s < 0), gx, gy + .035), foglia, .09, .006, .008)
    tavoletta = legno(tinta("#8a5a34"), tinta("#5e3a1c"), .2)
    for x in (-.36, .36):
        tubi([[(x, yc + math.sqrt(R * R - x * x) + .01), (x, -.09)]], ferro(), .02, .009)
    forma([rett(1.02, .200, .02)], tavoletta, .0, .035, .010, 0, -.175)
    sotto("cucina salentina", 0, -.177, .0565, .90, vernice(tinta("#fff0cc", 1.15), 0), alt=.095)


@insegna("copertino_vecchia_fattoria")
def f():
    """Il segnavento, col gallo che guarda da che parte tira."""
    scena(tela=(3.2, 1.46))
    nero, rosso, oro = materiale(tinta("#23282e"), .2, .4, tinta("#2c333a"), (4, 4, 4), .10, .1), materiale(tinta("#b3261e"), 0, .35, sporco=.08), ottone(.10)
    ya = -.075
    forma([rett(2.60, .055, .02)], nero, .0, .030, .008, -.02, ya)                                                       # la freccia
    forma(margine([[(1.20, ya + .16), (1.56, ya), (1.20, ya - .16), (1.28, ya)]], 0, .012), nero, .0, .030, .010)
    coda = [(-1.20, ya + .035), (-1.32, ya + .17), (-1.56, ya + .17), (-1.44, ya), (-1.56, ya - .17), (-1.32, ya - .17), (-1.20, ya - .035)]
    forma(margine([coda], 0, .012), nero, .0, .030, .010)
    corpo = curva([(.135, .665), (.195, .600), (.250, .545), (.195, .535), (.205, .440), (.215, .300), (.130, .180), (.0, .125), (-.120, .150), (-.200, .235), (-.225, .320), (-.330, .290), (-.415, .335), (-.470, .440), (-.440, .570), (-.350, .640),
                   (-.250, .610), (-.300, .540), (-.290, .460), (-.215, .430), (-.095, .400), (-.010, .440), (.030, .560), (.070, .640)])
    forma(margine([corpo], 0, .006), nero, .010, .030, .012)                                                              # il gallo
    cresta = curva([(.030, .640), (.020, .690), (.062, .672), (.080, .715), (.118, .680), (.160, .705), (.158, .655), (.105, .630)])
    forma(margine([cresta], 0, .006), rosso, .030, .022, .008)
    forma([curva([(.175, .530), (.215, .480), (.185, .430), (.150, .480)])], rosso, .055, .010, .006)
    pezzo(disco(.135, .600, .015), vernice(tinta("#f8d050"), 0), .0655)
    for k in range(3):
        tubi([curva([(-.245 - .01 * k, .345 + .05 * k), (-.335, .355 + .05 * k), (-.385, .420 + .05 * k), (-.365, .520 + .03 * k)], False)], oro, .062, .006)
    tubi([curva([(-.130, .290), (-.040, .215), (.070, .240), (.110, .330)], False), curva([(-.070, .300), (-.010, .260), (.055, .285)], False)], oro, .062, .006)
    tubi([[(-.03, .13), (-.03, -.54)]], nero, .012, .024)
    crema = vernice(tinta("#fff3d6", 1.15), .02)
    for t, x in (("VECCHIA", -1.000), ("FATTORIA", .895)):
        testo(t, ANTON, x, .255, .010, 1.10, rosso, "scatola", .285, .05, contorno=(crema, .028))
    forma([rett(2.10, .180, .02)], nero, .020, .025, .008, 0, -.300)
    sotto("salumi · formaggi · pane", 0, -.302, .0625, 1.88, vernice(tinta("#f6cf62"), 0), alt=.105)
    lampadine([(-.03, -.475)], oro, .02, .05)


@insegna("copertino_ferscolor")
def f():
    """Una pennellata sul muro, e il pennello che l'ha data."""
    scena(tela=(3.2, 1.1))
    r = random.Random(21)
    colori = ["#e23a24", "#f2a81c", "#38a04a", "#1f78c4"]
    x1 = .56
    for i in range(4):                                                                    # quattro strisce bagnate, sfrangiate in fondo
        y0, y1 = .380 - .200 * i, .380 - .200 * (i + 1)
        su = [(-1.50 + r.uniform(0, .16), y0 - .010 + .012 * math.sin(i))] + [(x, y0 + .012 * math.sin(2.1 * x + i)) for x in (-1.2, -.8, -.4, 0, .4, x1)]
        giu = [(x, y1 + .012 * math.sin(2.1 * x + i + 1)) for x in (x1, .4, 0, -.4, -.8, -1.2)]
        frange = []
        for k in range(5):
            y = y1 + (y0 - y1) * (k + .3) / 5
            frange += [(-1.54 + r.uniform(0, .05), y), (-1.36 + r.uniform(0, .08), y + (y0 - y1) * .10)]
        forma(margine([su + giu + frange], 0, .006), materiale(tinta(colori[i]), 0, .15, tinta(colori[i], 1.15), (2, 22, 2), 0, .5, lucido=.9), .0012 * i, .010, .005)
    for x, l, i in ((-.98, .08, 3), (-.32, .05, 3), (.20, .10, 3)):                                                 # le colature
        m = materiale(tinta(colori[i]), 0, .15, sporco=0, lucido=.9)
        tubi([[(x, -.40), (x, -.42 - l)]], m, .012, .015)
        lampadine([(x, -.42 - l)], m, .012, .022)
    setole = materiale(tinta("#4a2c18"), 0, .7, tinta("#2e1a0c"), (3, 40, 3), .05, .6)
    forma(margine([[(.52, .400), (.82, .385), (.82, -.405), (.52, -.420), (.475, -.22), (.50, 0), (.475, .22)]], 0, .012), setole, .010, .050, .022)
    acciaio = materiale((.72, .72, .75), .7, .25, sporco=.08)
    forma([rett(.17, .84, .010)], acciaio, .010, .072, .020, .885, -.010)
    lampadine([(x, y) for x in (.845, .925) for y in (-.32, -.10, .10, .30)], materiale((.5, .5, .52), .6, .3, sporco=0), .125, .012)
    manico = curva([(.965, .395), (1.05, .370), (1.13, .17), (1.24, .095), (1.44, .110), (1.555, .060), (1.560, -.075), (1.44, -.130), (1.24, -.115), (1.13, -.19), (1.05, -.390), (.965, -.415)], False)
    forma(margine([manico], 0, .012), materiale(tinta("#e0a81c"), 0, .2, tinta("#cc920c"), (3, 3, 3), .08, lucido=.8), .010, .062, .022)
    forma(disco(1.445, -.010, .042), vernice(NERO, 0), .117, .001, .0005)
    z, bianco = .0275, vernice((1, 1, .98), 0)
    testo("FERSCOLOR", TITAN, -.47, .095, z, 1.80, bianco, "rilievo", .370, .015, contorno=(vernice(tinta("#1a2430"), 0), .020))
    sotto("ferramenta · casalinghi", -.47, -.235, z, 1.76, bianco, alt=.110, contorno=(vernice(tinta("#1a2430"), 0), .014))


@insegna("copertino_savana_store")
def f():
    """L'acacia della savana, e la giraffa che ne approfitta."""
    scena(tela=(3.2, 1.46))
    verde, tronco, terra = materiale(tinta("#4f7a28"), 0, .85, tinta("#3a621c"), (7, 7, 7), .05, .7), materiale(tinta("#6a4424"), 0, .85, tinta("#4f3018"), (4, 9, 4), .06, .5), materiale(tinta("#d8963a"), 0, .9, tinta("#c07c28"), (5, 5, 5), .06, .3)
    tubi([curva([(-.50, -.44), (-.44, -.20), (-.50, .02), (-.92, .20)], False), curva([(-.44, -.20), (-.36, .0), (.0, .12), (.34, .22)], False), curva([(-.46, -.08), (-.42, .10), (-.34, .25)], False)], tronco, .0, .040)
    tubi([curva([(-.53, -.46), (-.45, -.20), (-.44, -.08)], False)], tronco, .01, .062)
    r = random.Random(6)
    gobbe = [cerchio(-1.34 + .222 * k, .325 + .055 * math.sin(math.pi * k / 10), .20, .155 + .025 * (k % 2), 24)[:-1] for k in range(11)] + [cerchio(-1.10 + .27 * k, .470 + .020 * (k % 2), .23, .165, 24)[:-1] for k in range(8)] + [[(-1.36, .24), (.88, .24), (.80, .52), (-1.20, .52)]]
    forma(margine(gobbe, 0, .010, unione=True), verde, .040, .050, .035)
    z = .1605
    crema = vernice(tinta("#fff4d2", 1.12), .02)
    testo("SAVANA STORE", BUNGEE, -.33, .380, z + .001, 2.00, crema, "rilievo", .280, .01)
    prato = curva([(-1.54, -.545), (1.54, -.545), (1.50, -.40), (.9, -.375), (0, -.385), (-.9, -.370), (-1.50, -.40)])
    forma(margine([prato], 0, .01), terra, .110, .030, .012)
    sotto("abiti · maglie · jeans", -.30, -.468, .1655, 1.50, vernice(tinta("#4a2408"), 0), alt=.090)
    manto, macchie = materiale(tinta("#f4c25a"), 0, .6, sporco=.03), vernice(tinta("#a8581c"), 0)
    for x in (1.04, 1.13, 1.36, 1.45):
        forma([[(x - .020, -.44), (x + .020, -.44), (x + .030, -.12), (x - .030, -.12)]], manto, .020 + .02 * (x in (1.04, 1.45)), .020, .010)
    corpo = curva([(1.02, -.02), (1.12, .045), (1.34, .020), (1.49, -.05), (1.51, -.17), (1.40, -.215), (1.10, -.205), (1.00, -.13)])
    collo = [(1.00, -.10), (1.14, .02), (1.045, .455), (.965, .455)]
    forma(margine([corpo, collo], 0, .012, unione=True), manto, .050, .030, .018)
    forma([curva([(1.05, .520), (.98, .535), (.86, .480), (.80, .425), (.83, .390), (.95, .415), (1.05, .435)])], manto, .180, .020, .015)
    for x in (.985, 1.030):
        tubi([[(x, .52), (x + .005, .590)]], macchie, .205, .009)
        lampadine([(x + .005, .595)], macchie, .205, .015)
    forma([curva([(1.045, .510), (1.13, .555), (1.15, .525), (1.06, .475)])], manto, .180, .010, .008)
    lampadine([(.950, .485)], vernice(tinta("#1e140c"), 0), .230, .014)
    zg = .1165
    for x, y, q in ((1.10, -.03, .042), (1.20, -.09, .050), (1.32, -.04, .045), (1.42, -.11, .045), (1.29, -.155, .036), (1.10, -.145, .036), (1.055, .09, .032), (1.030, .19, .030), (1.020, .29, .027), (1.000, .375, .023)):
        a0 = r.uniform(0, 60)
        pezzo(margine([[(x + q * r.uniform(.8, 1.1) * math.cos(math.radians(a0 + 60 * k)), y + q * r.uniform(.8, 1.1) * math.sin(math.radians(a0 + 60 * k))) for k in range(6)]], 0, .005), macchie, zg)
    tubi([curva([(1.50, -.05), (1.555, -.12), (1.550, -.22)], False)], manto, .07, .010)
    lampadine([(1.550, -.235)], macchie, .07, .019)


@insegna("copertino_del_popolino")
def f():
    """Il megafono, col nome che esce sempre più forte."""
    scena(tela=(3.2, 1.40))
    rosso, bianco, nero = materiale(tinta("#d8261e"), 0, .2, tinta("#c01c16"), (2, 2, 2), .04, lucido=1), materiale(tinta("#f8f2e4", 1.1), 0, .25, sporco=.05, lucido=.8), materiale((.035, .035, .04), 0, .5, sporco=.05)
    cy, alto_ = .085, lambda x: .150 + .400 * ((x + 1.10) / 2.20)**1.5
    n = 30
    xs = [-1.10 + 2.20 * k / n for k in range(n + 1)]
    forma(margine([[(x, cy - alto_(x)) for x in xs] + [(x, cy + alto_(x)) for x in xs[::-1]]], 0, .004), rosso, .0, .070, .035)
    xb = [-1.10 + .16 * k / 4 for k in range(5)]
    forma([[(x, cy - alto_(x) - .012) for x in xb] + [(x, cy + alto_(x) + .012) for x in xb[::-1]]], bianco, .010, .120, .008)
    forma([rett(.34, .200, .03)], nero, .0, .080, .020, -1.27, cy)
    forma([rett(.070, .300, .03)], nero, .0, .090, .020, -1.47, cy)
    forma([cerchio(1.115, cy, .125, .585, 50)[:-1]], bianco, .060, .080, .020)
    forma([cerchio(1.125, cy, .090, .520, 50)[:-1]], nero, .180, .002, .001)
    forma([cerchio(1.120, cy, .045, .120, 30)[:-1]], bianco, .184, .010, .010)
    tubi([curva([(-.80, cy - .16), (-.80, -.36), (-.66, -.475), (-.40, -.475), (-.27, -.38), (-.26, cy - .26)], False)], nero, .04, .046)                 # il manico
    for k, (q, w) in enumerate(((.30, 34), (.42, 34))):
        tubi([[(1.02 + q * math.cos(math.radians(a)), cy + q * 1.5 * math.sin(math.radians(a))) for a in range(-w, w + 1, 4)]], rosso, .06, .024)
    z = .1405
    cresce = lambda x, y: (x, y * (.98 + .52 * x))
    testo("DEL POPOLINO", LILITA, .055, cy + .035, z + .001, 1.80, bianco, "rilievo", .300, .01, piega=cresce)
    testo("colazioni · aperitivi", POPPINS, .42, cy - .215, z + .001, 1.00, vernice(tinta("#ffd97a", 1.1), 0), alt=.082, spazio=.04, grasso=.0012, piega=lambda x, y: (x, y - .11 * x))


@insegna("copertino_glem")
def f():
    """Un pettine di tartaruga, tutto luccicante."""
    scena(tela=(3.2, 1.46))
    osso = materiale(tinta("#c8762a"), 0, .12, tinta("#4a1f0a"), (3.4, 3.4, 3.4), .02, lucido=1)
    dorso = curva([(-1.52, .06), (-1.50, .40), (-1.30, .575), (-.6, .665), (0, .690), (.6, .665), (1.30, .575), (1.50, .40), (1.52, .06)], False)
    denti, x, r = [], -1.41, 0
    while x < 1.42:
        fitto = x > .02
        w = .024 if fitto else .040
        denti.append([(x - w / 2, .12), (x + w / 2, .12), (x + w / 2 * .8, -.45), (x + w / 2 * .3, -.525), (x - w / 2 * .3, -.525), (x - w / 2 * .8, -.45)])
        x += .054 if fitto else .082
    for a, w in ((-1.485, .070), (1.485, .070)):
        denti.append([(a - w / 2, .12), (a + w / 2, .12), (a + w * .40, -.45), (a, -.535), (a - w * .40, -.45)])
    forma(margine([dorso + [(1.52, .045), (-1.52, .045)]] + denti, 0, .004, unione=True), osso, .0, .036, .005)
    z = .0468
    oro = oro_dipinto()
    pezzo(margine([dorso], -.050, .010) + [a[::-1] for a in margine([dorso], -.060, .010)], oro, z)
    testo("GLEM", ABRIL, 0, .415, z, 1.80, vernice(tinta("#ffe9b8", 1.15), .02), "rilievo", .290, .16)
    sotto("taglio · piega", 0, .188, z, 1.10, vernice(tinta("#ffe9b8", 1.1), 0), alt=.088)
    for x, y, q in ((-1.02, .400, .110), (1.05, .440, .095), (-.80, .245, .050), (.84, .270, .055), (1.24, .300, .050)):
        pezzo(margine(stella(x, y, q, 4, .16), 0, .002), vernice((1, 1, .96), 0), z + .0018)


@insegna("copertino_piazza_italica")
def f():
    """L'Italia coricata, col tricolore."""
    scena(tela=(3.2, 1.46))
    giro_ = [(7.5, 43.8), (8.2, 44.15), (8.9, 44.4), (9.85, 44.05), (10.3, 43.5), (10.5, 42.95), (11.1, 42.4), (11.8, 42.1), (12.6, 41.45), (13.55, 41.2), (14.2, 40.8), (14.8, 40.65), (14.9, 40.25), (15.3, 40.0), (15.65, 40.05), (16.0, 39.35), (16.2, 38.85), (15.85, 38.65), (15.65, 38.1), (16.05, 37.92), (16.55, 38.7), (17.15, 39.05), (17.1, 39.4), (16.5, 39.7), (16.6, 39.95), (16.85, 40.35), (17.2, 40.45), (17.8, 40.28), (17.98, 40.05), (18.35, 39.8), (18.5, 40.15), (17.98, 40.65), (16.9, 41.13), (16.3, 41.33), (15.9, 41.6), (16.18, 41.88), (15.85, 41.95), (15.0, 42.0), (14.25, 42.47), (13.9, 42.95), (13.55, 43.62), (12.6, 44.05), (12.35, 44.45), (12.5, 44.95), (12.3, 45.4), (12.95, 45.6), (13.75, 45.65), (13.55, 46.0), (13.7, 46.5), (12.3, 46.85), (11.5, 47.0), (10.5, 46.85), (10.1, 46.4), (9.3, 46.5), (9.0, 45.85), (8.2, 46.35), (7.85, 45.9), (6.85, 45.85), (6.65, 45.1), (7.0, 44.65), (7.0, 44.25)]
    isole_ = ([(8.2, 41.0), (9.2, 41.25), (9.75, 40.5), (9.55, 39.2), (9.0, 38.95), (8.4, 39.1), (8.45, 40.2)], [(12.5, 37.9), (13.4, 38.2), (15.6, 38.25), (15.1, 37.4), (15.1, 36.7), (14.2, 37.05), (12.7, 37.55)])
    storta = lambda p: gira([[((x - 12.6) * .737, y - 42.6) for x, y in p]], 50)[0]
    tutti = [q for p in (giro_, *isole_) for q in storta(p)]                                      # poi si stira finche riempie la tela
    (x0, x1), (b0, b1) = [(min(q[k] for q in tutti), max(q[k] for q in tutti)) for k in (0, 1)]
    posa = lambda p: [(-1.49 + 2.98 * (x - x0) / (x1 - x0), -.640 + 1.300 * (y - b0) / (b1 - b0)) for x, y in storta(p)]
    italia = margine([posa(giro_)[::-1]], 0, .006)
    isole = [posa(p) for p in isole_]
    blu = materiale(tinta("#1f4f8a"), 0, .35, sporco=.04)
    forma(margine(italia, .024, .010), blu, .0, .030, .008)
    zf, bordi = .0465, (-2, -.40, .62, 2)
    for k, c in enumerate(("#2a8f4a", "#fbf6e6", "#d0302a")):
        striscia_ = [(bordi[k], -1), (bordi[k + 1], -1), (bordi[k + 1] , 1), (bordi[k], 1)]
        resto = margine(italia, 0, .001, meno=[striscia_])
        forma(margine(italia, 0, .003, meno=resto) if resto else italia, materiale(tinta(c, 1.1), 0, .5, sporco=.06), zf, .020, .008)
    for a in isole:
        a = margine([a], 0, .010)
        forma(margine(a, .018, .008), blu, .0, .030, .008)
        forma(a, materiale(tinta("#e8b040"), 0, .5, sporco=.05), zf, .014, .008)
    z = .0835
    testo("PIAZZA ITALICA", RIGHTEOUS, -.02, .120, z, 2.76, vernice(tinta("#fffaf0", 1.15), .02), "scatola", .270, .02, contorno=(vernice(tinta("#14305a"), 0), .034))
    forma([rett(1.16, .165, .082)], blu, .060, .024, .008, -.96, -.500)
    sotto("moda donna · uomo", -.96, -.500, .1005, 1.02, vernice(tinta("#fff6e2", 1.1), 0), alt=.090)


@insegna("copertino_uvs_kids")
def f():
    """I cubi di legno dei bambini."""
    scena(tela=(3.2, 1.40))
    r = random.Random(9)
    faggio, lato_ = materiale(tinta("#f4dcae", 1.12), 0, .6, tinta("#e8c88e"), (1, 9, 1), .04), materiale(tinta("#c8985a"), 0, .7, sporco=.04)
    colori = [materiale(tinta(c), 0, .35, sporco=.03, lucido=.4) for c in ("#d8322a", "#1f6fb8", "#2f9a4a", "#f29a1e", "#8a3a9e")]
    posti = list(zip("UVS", (-1.27, -.84, -.41))) + list(zip("KIDS", (.17, .56, .94, 1.31)))
    h = .345
    for i, (c, x) in enumerate(posti):
        g, y = r.uniform(-6, 6), .035 + (.030 if i % 2 else -.010)
        m_ = lambda a: sposta(gira(a, g), x, y)
        q = h / 2
        forma(margine(m_([[(-q, q), (q, q), (q + .055, q + .075), (-q + .055, q + .075)][::-1]]), 0, .008), faggio, .0, .050, .006)      # la faccia di sopra
        forma(margine(m_([[(q, -q), (q, q), (q + .055, q + .075), (q + .055, -q + .075)][::-1]]), 0, .008), lato_, .002, .050, .006)
        forma(m_([rett(h, h, .018)]), faggio, .040, .050, .012)
        z = .1145
        pezzo(m_(telaio(h - .045, h - .045, .018, .024)), colori[i % 5], z)
        lettera(c, TITAN, x, y, z, .225, colori[(i + 1) % 5], "rilievo", .23, g)
    pelo, muso, nero = materiale(tinta("#a8682e"), 0, .9, tinta("#925620"), (30, 30, 30), .02, .5), materiale(tinta("#e8c898"), 0, .9, sporco=.02), vernice((.03, .02, .02), 0)
    bx, by = -.105, .430                                                                       # l'orsacchiotto
    for s in (-1, 1):
        forma(disco(bx + s * .125, by + .125, .070), pelo, .060, .030, .020)
        forma(disco(bx + s * .125, by + .125, .036), muso, .1285, .004, .004)
    forma(disco(bx, by, .180, .160), pelo, .080, .040, .040)
    forma(disco(bx, by - .055, .078, .060), muso, .1975, .010, .012)
    lampadine([(bx - .062, by + .035), (bx + .062, by + .035)], nero, .200, .018)
    forma(disco(bx, by - .030, .026, .018), nero, .2305, .004, .004)
    tubi([curva([(bx - .038, by - .068), (bx, by - .088), (bx + .038, by - .068)], False)], nero, .2325, .005)
    for s in (-1, 1):
        forma(margine(sposta(gira([curva([(0, 0), (.09, .055), (.115, 0), (.09, -.055)])], 90 + 90 * s), bx, by - .185), 0, .004), colori[0], .150, .014, .010)
    forma(margine([[(bx - .11, -.19), (bx + .11, -.19), (bx + .10, .27), (bx - .10, .27)]], 0, .04), pelo, .040, .030, .030)
    forma([rett(2.02, .185, .092)], colori[1], .060, .024, .008, 0, -.420)
    sotto("moda per bambini", 0, -.420, .1005, 1.62, vernice(tinta("#fffaf0", 1.12), 0), alt=.108)


@insegna("copertino_biancaneve")
def f():
    """Sette cappelli dietro l'insegna, e la mela già morsa."""
    scena(tela=(3.2, 1.46))
    colori = [materiale(tinta(c), 0, .85, tinta(c2), (6, 6, 6), .03, .2) for c, c2 in (("#d8382a", "#c22c20"), ("#2f8a4a", "#267a3e"), ("#f2b02a", "#e2a01e"), ("#2a6fb0", "#22609c"), ("#8a3a9a", "#7a3088"), ("#e8762a", "#d8681e"), ("#2a9a9a", "#228888"))]
    pelle, barba, neve, notte, nero = materiale(tinta("#f0b490", 1.04), 0, .6, sporco=.02), materiale(tinta("#fffaf0", 1.12), 0, .95, tinta("#ece6da"), (6, 20, 6), .02, .5), materiale(tinta("#ffffff", 1.18), 0, .85, tinta("#eef2f8"), (9, 9, 9), .0, .25), materiale(tinta("#1f3f7a"), 0, .4, tinta("#1a3466"), (3, 3, 3), .04), materiale((.03, .025, .03), 0, .15, sporco=0, lucido=1)
    r = random.Random(7)
    for k in range(7):
        x, h, g = -1.31 + .315 * k, (.40, .47, .38, .50, .40, .46, .39)[k], r.uniform(-9, 9)
        z = .0 + .012 * (k % 2)
        forma(disco(x, .020, .130, .150), pelle, z, .030, .030)
        cap = curva([(-.155, 0), (-.10, h * .45), (-.02, h * .88), (.05 * (-1)**k, h), (.045, h * .80), (.10, h * .42), (.155, 0), (.0, -.030)])
        forma(margine(sposta(gira([cap], g), x, .110), 0, .005), colori[k], z + .060, .030, .024)
        for s in (-1, 1):
            lampadine([(x + s * .048, .060)], nero, z + .092, .018)
        lampadine([(x, .010)], materiale(tinta("#e88a70"), 0, .5, sporco=0), z + .100, .042)
    mx, my = 1.18, .175                                                                       # la mela
    mela = curva([(0, .245), (.12, .300), (.28, .265), (.355, .08), (.31, -.16), (.16, -.33), (0, -.300), (-.16, -.33), (-.31, -.16), (-.355, .08), (-.28, .265), (-.12, .300)])
    morso = [p for a in (disco(mx + .385, my + .115, .110), disco(mx + .400, my - .030, .095)) for p in a]
    intera = sposta([mela], mx, my)
    forma(margine(intera, 0, .006, meno=morso), materiale(tinta("#d8202a"), 0, .12, tinta("#b8141e"), (2, 2, 2), .02, lucido=1), .040, .050, .050)
    forma(margine(intera, -.024, .006), materiale(tinta("#fff2c8", 1.1), 0, .5, sporco=0), .030, .030, .010)
    tubi([curva([(mx, my + .23), (mx + .02, my + .33), (mx + .08, my + .43)], False)], legno(tinta("#6a4420"), tinta("#5a3818"), 0), .12, .020)
    forma(margine(sposta(gira([curva([(0, 0), (.08, .055), (.20, 0), (.08, -.055)])], 22), mx + .04, my + .345), 0, .003), materiale(tinta("#4a9a3a"), 0, .4, sporco=.02), .110, .012, .010)
    pezzo([curva([(mx - .25, my + .13), (mx - .20, my + .20), (mx - .13, my + .215), (mx - .19, my + .12), (mx - .22, my + .02)])], vernice(tinta("#ff9a90"), 0), .1905)
    forma([rett(3.06, .500, .06)], notte, .100, .060, .016, 0, -.400)
    z = .1925
    tetto = [(-1.555, -.260)] + [(-1.555, -.130)] + [(-1.555 + 3.11 * k / 30, -.115 + .014 * math.sin(k * 1.9)) for k in range(31)] + [(1.555, -.130), (1.555, -.250)]
    denti = [(1.555 - 3.11 * k / 26, -.205 - (.060 if k % 4 == 1 else .035 if k % 4 == 3 else 0)) for k in range(1, 26)]
    forma(margine([curva(tetto + denti)[::-1]], 0, .006), neve, .110, .080, .024)
    testo("Biancaneve", LOBSTER, 0, -.405, z, 1.80, vernice(tinta("#fffaf4", 1.15), .02), "rilievo", .235, .02)
    sotto("cosmesi · profumi", 0, -.592, z, 1.16, vernice(tinta("#ffc8c8", 1.1), 0), alt=.080)
    for x, y, q in ((-1.30, -.45, .030), (-1.16, -.55, .022), (1.20, -.42, .026), (1.34, -.53, .032), (1.08, -.56, .020)):
        pezzo(margine(stella(x, y, q, 6, .35), 0, .001), vernice((1, 1, 1), 0), z)


@insegna("copertino_mister_amburgo")
def f():
    """La nave da carico che parte da Amburgo, carica come si deve."""
    scena(tela=(3.2, 1.46))
    r = random.Random(20)
    pane, carne, insalata, cacio, pomo, sesamo = materiale(tinta("#d8903a"), 0, .45, tinta("#c67c2a"), (3, 3, 3), .03, .1, lucido=.4), materiale(tinta("#5a2e18"), 0, .85, tinta("#46220f"), (16, 16, 16), .04, .7), materiale(tinta("#6ab83a"), 0, .5, tinta("#58a42c"), (6, 6, 6), .02), materiale(tinta("#ffc42a"), 0, .35, sporco=.02, lucido=.4), materiale(tinta("#e0382a"), 0, .3, sporco=.02, lucido=.5), vernice(tinta("#fff0cc", 1.1), 0)
    blu, rosso, bianco_, mare_ = materiale(tinta("#1f3a66"), 0, .4, tinta("#1a3158"), (3, 3, 3), .06), materiale(tinta("#b82a20"), 0, .45, sporco=.08), materiale(tinta("#fbf6ea", 1.1), 0, .4, sporco=.04), [materiale(tinta(c), 0, .3, sporco=.02, lucido=.5) for c in ("#3a9ac0", "#2a7fa6")]
    scafo = [(-1.42, -.020), (-1.34, -.460), (1.16, -.460), (1.545, .060), (1.22, -.020)]
    forma(margine([scafo[::-1]], 0, .020), blu, .080, .070, .020)
    pezzo(margine([[(-1.33, -.425), (1.17, -.425), (1.262, -.310), (-1.352, -.310)]], 0, .004), rosso, .1905)
    z = .1905
    testo("Mister Amburgo", ALFA, -.09, -.160, z, 2.22, vernice(tinta("#fff6e2", 1.12), .02), "rilievo", .200, .02)
    for x in (-1.20, 1.16):
        forma([cerchio(x, -.150, .058, n=30)[:-1]], bianco_, z - .003, .004, .003)
        pezzo(disco(x, -.150, .040), mare_[1], z + .0072)
    xa, xb = -.62, 1.02                                                                       # il carico: un panino a strati
    cx, w = (xa + xb) / 2, (xb - xa)
    forma([[(x + cx, y + .050) for x, y in rett(w, .120, .05)]], pane, .070, .060, .035)
    onda = lambda y, h, q, n, fase=0: [(cx - w * q / 2 + w * q * k / 60, y + h * math.sin(2 * math.pi * n * k / 60 + fase)) for k in range(61)]
    forma(margine([onda(.185, .012, 1.05, 9)[::-1] + onda(.115, .026, 1.05, 9)], 0, .010), insalata, .080, .070, .018)
    forma([[(x + cx, y + .235) for x, y in rett(w * .98, .110, .04)]], carne, .070, .060, .030)
    colata = [(cx - w * .5, .325), (cx - w * .5, .290)] + [(cx - w * .5 + w * k / 16, .290 - (.085 if k % 4 == 2 else .0)) for k in range(1, 16)] + [(cx + w * .5, .290), (cx + w * .5, .325)]
    forma(margine([colata], 0, .010), cacio, .110, .090, .010)
    for k in range(5):
        forma([[(x + cx - w * .38 + w * .19 * k, y + .345) for x, y in rett(w * .18, .055, .024)]], pomo, .080 + .004 * (k % 2), .070, .020)
    sopra = curva([(cx - w * .51, .385), (cx - w * .47, .52), (cx - w * .28, .630), (cx, .665), (cx + w * .28, .630), (cx + w * .47, .52), (cx + w * .51, .385), (cx, .372)])
    forma([sopra], pane, .070, .060, .050)
    semi = []
    for _ in range(200):
        x, y = r.uniform(cx - w * .42, cx + w * .42), r.uniform(.45, .62)
        if (abs(x - cx) / (w * .47))**2.2 + ((y - .385) / .24)**2 < 1 and all(math.hypot(x - a, y - b) > .085 for a, b in semi):
            semi.append((x, y))
            forma(sposta(gira(disco(0, 0, .022, .012), r.uniform(0, 180)), x, y), sesamo, .226, .004, .005)
    forma([[(x - 1.08, y + .150) for x, y in rett(.50, .400, .03)]], bianco_, .060, .070, .015)       # la plancia
    forma([[(x - 1.08, y + .385) for x, y in rett(.40, .130, .02)]], bianco_, .070, .070, .015)
    zb = .1705
    for k in range(4):
        pezzo([[(x - 1.23 + .10 * k, y + .385) for x, y in rett(.070, .060, .008)]], mare_[1], zb)
    for k in range(3):
        pezzo(disco(-1.24 + .16 * k, .170, .040), mare_[1], zb - .010)
    forma([[(x - 1.12, y + .500) for x, y in rett(.17, .140, .01)]], rosso, .060, .070, .015)          # il fumaiolo con la bombetta
    nero = materiale((.05, .05, .055), 0, .4, sporco=.03, lucido=.3)
    forma([[(x - 1.12, y + .575) for x, y in rett(.34, .036, .018)]], nero, .080, .080, .012)
    forma([curva([(-1.225, .580), (-1.215, .655), (-1.12, .690), (-1.025, .655), (-1.015, .580)])], nero, .085, .060, .020)
    for k, y in enumerate((-.430, -.520)):                                                     # il mare
        cresta = [(-1.555 + 3.11 * j / 80, y + .028 * math.sin(j * .78 + 1.6 * k)) for j in range(81)]
        forma(margine([cresta[::-1] + [(-1.555, -.690), (1.555, -.690)]], 0, .006), mare_[k], .160 + .034 * k, .020, .008)
    sotto("panini · patatine", 0, -.612, .2310, 1.30, vernice(tinta("#fffaf0", 1.15), 0), alt=.092)


# ---------------------------------------------------------------- Aradeo
@insegna("aradeo_arcivescovo")
def f():
    """Dipinta sul muro tanti anni fa."""
    scena(tela=(3.2, 1.5))
    r = random.Random(9)
    giro = []
    for (x0, y0), (x1, y1) in zip([(-1.52, -.52), (1.52, -.52), (1.52, .68), (-1.52, .68)], [(1.52, -.52), (1.52, .68), (-1.52, .68), (-1.52, -.52)]):
        n = int(math.dist((x0, y0), (x1, y1)) / .035)
        giro += [(x0 + (x1 - x0) * k / n + r.gauss(0, .009), y0 + (y1 - y0) * k / n + r.gauss(0, .009)) for k in range(n)]
    calce = (.70, .60, .42)
    forma(margine([giro], 0, .003), materiale(tinta("#f0dfb4"), 0, .9, tinta("#dcc48e"), (1.4, 1.4, 1.4), .50, .5, scrosta=(calce, .30)), 0, .0012, .0005)
    vecchia = lambda esa, q=.42: materiale(tinta(esa), 0, .92, tinta(esa, 1.7), (3.5, 3.5, 3.5), .30, .25, scrosta=(tinta("#e2cd9c"), q))
    rosso, blu, ocra = vecchia("#93301f", .20), vecchia("#28476b", .08), vecchia("#b9771f", .20)
    z = .0032
    for a, b in ((-.045, -.062), (-.080, -.086)):
        pezzo(margine([rett(3.02, 1.18, .02)], a) + margine([rett(3.02, 1.18, .02)], b), blu, z, y=.08)
    fig("pope-crown", 0, .435, z, .34, ocra, alt=.36)
    for s in (-1, 1):
        fig("wheat", s * .42, .42, z, .32, ocra, alt=.32, specchio=s > 0, gradi=-14 * s)
        testo("PANIFICIO" if s < 0 else "PIZZI", ABRIL, s * 1.0, .40, z, .74, blu, alt=.115, spazio=.08)
    testo("ARCIVESCOVO", ABRIL, 0, .055, z, 2.70, rosso, alt=.40, spazio=.02, grasso=.004, piega=pancia(1.35, -.22), contorno=(vecchia("#e3bd66", .10), .014))
    sotto("pane · friselle · pizzi", 0, -.315, z, 1.75, vecchia("#28476b", -.6), ABRIL, .125, .05)


@insegna("aradeo_lungimirante")
def f():
    """Un cannocchiale: le lettere rimpiccioliscono lungo i tubi, come alla visita dall'oculista."""
    scena(tela=(3.2, 1.1))
    cuoio = materiale(tinta("#5b2a18"), 0, .5, tinta("#43190c"), (12, 12, 12), .18, .3, lucido=.3)
    m = ottone()
    for x0, x1, r, q in ((-1.46, -.52, .415, .0), (-.52, .26, .335, .02), (.26, .90, .255, .04), (.90, 1.42, .185, .06)):
        forma([[(x0, -r), (x1, -r), (x1, r), (x0, r)]], cuoio, 0, .05, .010)
        for x, d in ((x0 + .035, .030), (x1 - .025, .018)):
            forma([[(x - .035, -r - d), (x + .035, -r - d), (x + .035, r + d), (x - .035, r + d)]], m, .0, .065, .010)
    forma([cerchio(-1.50, 0, .075, .43, 40)[:-1]], materiale(tinta("#bfe3ee", 1.1), 0, .05, tinta("#7fb8d0"), (2, 2, 2), 0, lucido=1, acceso=.25), .05, .02, .010)
    forma([[(1.42, -.10), (1.55, -.14), (1.55, .14), (1.42, .10)]], vernice((.02, .02, .022), .05), 0, .05, .010)
    crema, z = vernice(CREMA, .03), .0705
    x, q = -1.36, .385
    for t in "LUNGIMIRANTE":
        a = lettere(testo=t, font=ARCHIVO, larg=1., alt=q, spazio=0, peso=None, tondo=.0015, allarga=0.)
        mezza = max(p[0] for r in a for p in r)
        pezzo(a, crema, z + .003, "rilievo", x + mezza, 0)
        x += 2 * mezza + .16 * q
        q *= .888
    forma([[(p + .52, y - .445) for p, y in rett(1.60, .16, .02)]], m, 0, .02, .006)
    sotto("occhiali · lenti", .52, -.445, .0325, 1.20, vernice((.03, .02, .015), 0), alt=.095)


@insegna("aradeo_santa_pazienza")
def f():
    """Un'edicola votiva: al posto del santo, il cocktail con l'aureola."""
    scena(tela=(3.2, 1.5))
    arco_ = margine([[(p, q - .215) for p, q in rett(3.02, .66, .05)], [(-.60, -.2), (.60, -.2), (.60, .18)] + [(.60 * math.cos(math.radians(a)), .18 + .52 * math.sin(math.radians(a))) for a in range(6, 180, 6)] + [(-.60, .18)]], 0, .012, True)
    oro = oro_dipinto()
    z = sagoma(arco_, tinta("#8e1f28"), oro, largo=.045, sporco=.22)
    nicchia = [[(-.45, .105), (.45, .105)] + [(.45 * math.cos(math.radians(a)), .20 + .40 * math.sin(math.radians(a))) for a in range(0, 181, 6)]]
    forma(nicchia, materiale(tinta("#2f6fb0"), 0, .4, tinta("#1d4f8a"), (3, 3, 3), .10), z, .004, .002)
    zn = z + .009
    raggi = vernice(tinta("#f2c955"), .04)
    for a in [q for q in range(8, 180, 15) if abs(q - 90) > 20]:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t = 1 / math.hypot(c / .42, s / .37)
        pezzo([[(.13 * c, .20 + .13 * s), (t * c - .018 * s, .20 + t * s + .018 * c), (t * c + .018 * s, .20 + t * s - .018 * c)]], raggi, zn)
    fig("martini", 0, .255, zn + .002, .30, vernice(CREMA, .02), alt=.27, fondo=vernice(tinta("#163c6b"), 0))
    tubi([cerchio(0, .478, .150, .036, 32)], materiale(tinta("#ffd75e"), 0, .3, sporco=0, acceso=.9), zn + .012, .013)
    lampadine(lungo(margine(nicchia, .040)[0], .085), materiale(tinta("#fff0b8"), 0, .2, sporco=0, acceso=.9), z + .010, .014)
    crema = vernice(CREMA, .06)
    testo("Santa Pazienza", LOBSTER, 0, -.155, z, 2.20, crema, "rilievo", .31)
    sotto("cocktail · aperitivi", 0, -.415, z, 1.20, raggi, alt=.095)
    for s in (-1, 1):                                                             # gli ex voto
        fig("hearts", s * 1.24, -.415, z, .17, raggi, stile="dipinta")


@insegna("aradeo_fumu_persu")
def f():
    """La pipa, e il nome se ne va in fumo."""
    scena(tela=(3.2, 1.46))
    radica, nero = legno(tinta("#8c4a22"), tinta("#5c2a0e"), .06), materiale((.025, .024, .026), 0, .15, sporco=0, lucido=.9)
    grigio = [materiale(tinta(a), 0, .8, tinta(b), (3, 3, 3), .02, .12) for a, b in (("#e9ebee", "#d3d8de"), ("#dadfe4", "#c3cad2"))]
    sbuffi = [(1.12, .02, .10, .085), (1.02, .15, .15, .12), (.80, .28, .24, .20), (.36, .35, .32, .25), (-.14, .38, .34, .27), (-.62, .36, .33, .26), (-1.06, .33, .28, .22), (-1.36, .28, .17, .14), (.62, .16, .22, .15), (.12, .20, .30, .17), (-.40, .19, .32, .17), (-.88, .19, .28, .15)]
    nuvola = margine([cerchio(x, y, a, b, 40)[:-1] for x, y, a, b in sbuffi], 0, .015, unione=True)
    forma(nuvola, grigio[0], .0, .030, .035)
    z = .1015
    for x, y, q in ((-1.18, .44, .10), (.62, .42, .12), (-.02, .56, .13), (-.60, .53, .12)):
        pezzo([striscia([(x + q * math.cos(math.radians(a)), y + q * .8 * math.sin(math.radians(a))) for a in range(20, 161, 8)], .018)[0]], vernice(tinta("#b4bdc7"), 0), z - .004)
    ink = vernice(tinta("#2d3440"), .02)
    testo("Fumu Persu", PACIFICO, -.26, .285, z, 1.98, ink, "rilievo", .400)
    tubi([curva([(-1.52, -.335), (-1.20, -.300), (-.80, -.330), (-.40, -.385)], False)], nero, .04, .036)                                        # il bocchino
    forma(margine([[(-1.56, -.29), (-1.44, -.28), (-1.44, -.375), (-1.56, -.38)]], 0, .012), nero, .010, .040, .014)
    forma([rett(.075, .115, .01)], ottone(.05), .010, .060, .012, -.40, -.385)
    testa = curva([(-.36, -.335), (.10, -.330), (.52, -.315), (.76, -.230), (.80, -.070), (.80, .010), (1.40, .010), (1.42, -.140), (1.36, -.350), (1.18, -.490), (.86, -.545), (.40, -.500), (.0, -.460), (-.36, -.435)])
    forma(margine([testa], 0, .010), radica, .010, .060, .045)
    forma([rett(.62, .050, .022)], materiale(tinta("#3a1a08"), 0, .5, sporco=0), .030, .070, .012, 1.10, .010)
    sotto("sali e tabacchi", .565, -.420, .1625, 1.10, vernice(tinta("#ffe9bc", 1.15), 0), alt=.095)


@insegna("aradeo_l_immaginario")
def f():
    """Un dirigibile fra le nuvole."""
    scena(tela=(3.2, 1.46))
    crema_, rosso, oro, nuvole = materiale(tinta("#f8e6c0", 1.08), 0, .5, tinta("#eed4a0"), (2, 2, 2), .05, .08), materiale(tinta("#a02a4a"), 0, .45, tinta("#8a2040"), (3, 3, 3), .04), ottone(.05), materiale(tinta("#ffffff", 1.1), 0, .9, tinta("#e4eef6"), (4, 4, 4), .02, .2)
    y0 = .235
    for s in (-1, 1):                                                                         # i timoni
        forma(margine([[(-1.12, y0 + s * .10), (-1.30, y0 + s * .400), (-1.52, y0 + s * .430), (-1.50, y0 + s * .06)][::-s]], 0, .015), rosso, .0, .030, .012)
    n = 60
    lato = [(-1.45 * math.cos(math.pi * k / n), .405 * math.sin(math.pi * k / n)**.80) for k in range(n + 1)]
    corpo = [(x, y0 - y) for x, y in lato] + [(x, y0 + y) for x, y in lato[::-1]][1:-1]
    forma(margine([corpo], 0, .004), crema_, .030, .060, .050)
    z = .1905
    taglia = lambda a: margine(a, 0, .002, meno=margine(a, 0, .001, meno=corpo))
    for f0, f1 in ((.68, .99), (-.99, -.68)):                                                   # le fasce, che seguono la pancia
        alto_ = [(x, y0 + y * f1) for x, y in lato[4:-4]] + [(x, y0 + y * f0) for x, y in lato[4:-4][::-1]]
        pezzo(margine([alto_], 0, .003), rosso, z)
    for f0 in (.66, -.66):
        tubi([[(x, y0 + y * f0) for x, y in lato[3:-3]]], oro, z, .008)
    testo("L'Immaginario", LOBSTER, .0, y0 + .005, z + .001, 2.20, rosso, "rilievo", .330, .01)
    tubi([[(x0, y0 - .40), (x1, -.300)] for x0, x1 in ((-.44, -.38), (.44, .38), (-.10, -.12), (.10, .12))], oro, .06, .008)
    cabina = curva([(-.52, -.290), (.44, -.290), (.62, -.310), (.58, -.420), (.40, -.500), (-.42, -.500), (-.56, -.430)])
    forma(margine([cabina], 0, .008), legno(tinta("#8a4a20"), tinta("#6e3614"), .08), .040, .060, .020)
    for x in (-.40, -.20, .0, .20, .40):
        forma([rett(.120, .090, .025)], materiale(tinta("#ffe9a0", 1.1), 0, .2, sporco=0, acceso=.6), .1405, .003, .002, x, -.385)
    for k in range(3):
        forma(margine(sposta(gira([curva([(0, -.012), (.10, -.030), (.13, 0), (.10, .030), (0, .012)])], 30 + 120 * k), -.665, -.400), 0, .002), oro, .080, .006, .004)
    tubi([[(-.56, -.400), (-.67, -.400)]], oro, .08, .014)
    for x, y, k in ((-1.13, -.380, 1.25), (1.12, -.360, 1.35)):
        forma(margine([cerchio(x + dx * k, y + dy * k, q * k, n=24)[:-1] for dx, dy, q in ((-.24, -.03, .085), (-.09, .045, .120), (.08, .03, .105), (.23, -.03, .080))] + [[(x - .24 * k, y - .110 * k), (x + .23 * k, y - .110 * k), (x + .23 * k, y), (x - .24 * k, y)]], 0, .006, unione=True), nuvole, .100, .020, .020)
    for x, t in ((-1.13, "cosmesi"), (1.12, "profumi")):
        testo(t, POPPINS, x, -.415, .1615, .66, vernice(tinta("#7a2440"), 0), alt=.086 if t == "cosmesi" else .115, spazio=.03, grasso=.0012)


@insegna("aradeo_micio_s")
def f():
    """Il gatto che spunta da dietro l'insegna, con le zampe sul bordo."""
    scena(tela=(3.2, 1.46))
    pelo, rosa, chiaro, nero = materiale(tinta("#2c2a33"), 0, .7, tinta("#201e26"), (8, 8, 8), .02, .35), materiale(tinta("#f28aa0"), 0, .5, sporco=.02), vernice(tinta("#f4f0ea", 1.1), 0), vernice((.015, .015, .02), 0)
    lilla, crema = materiale(tinta("#7a4aa8"), 0, .35, tinta("#6a3c96"), (2, 2, 2), .05, lucido=.4), vernice(tinta("#fff6e8", 1.12), .02)
    tubi([curva([(.92, -.12), (1.12, .10), (1.34, .16), (1.42, .36), (1.30, .52), (1.14, .47)], False)], pelo, .02, .075, fine=.75)
    lampadine([(1.14, .47)], pelo, .02, .0563)
    for s in (-1, 1):
        forma(margine([[(s * .12, .40), (s * .56, .30), (s * .515, .660)][::s]], 0, .030), pelo, .040, .030, .025)
        forma(margine([[(s * .27, .40), (s * .48, .35), (s * .455, .555)][::s]], 0, .015), rosa, .1205, .002, .002)
    forma([curva([(0, .470), (.34, .445), (.62, .29), (.70, .05), (.56, -.18), (0, -.26), (-.56, -.18), (-.70, .05), (-.62, .29), (-.34, .445)])], pelo, .050, .050, .055)
    z = .2105
    for s in (-1, 1):                                                                         # gli occhi
        forma([curva([(s * .120, .150), (s * .250, .275), (s * .420, .235), (s * .400, .110), (s * .240, .075)][::s])], materiale(tinta("#b8e03a", 1.1), 0, .05, tinta("#e8d83a"), (5, 5, 5), 0, lucido=1), z - .002, .003, .003)
        pezzo([curva([(s * .275, .255), (s * .310, .170), (s * .275, .088), (s * .240, .170)][::s])], nero, z + .0075)
        pezzo(disco(s * .275 + .030, .215, .018), vernice((1, 1, 1), 0), z + .0092)
        tubi([[(s * .16, .010 - .012 * k), (s * .80, .080 - .075 * k)] for k in range(3)], chiaro, z + .010, .0055, fine=.4)
    forma(margine([[(-.045, .060), (.045, .060), (0, .010)]], 0, .010), rosa, z, .008, .006)
    forma([rett(3.04, .490, .06)], lilla, .150, .040, .012, 0, -.285)
    forma([[(x, y - .285) for x, y in a] for a in telaio(2.92, .370, .035, .010)], oro_dipinto(), .2145, .002, .001)
    zz = .2150
    testo("Micio's", LOBSTER, -.52, -.307, zz, 1.50, crema, "rilievo", .285, .01)
    testo("cosmesi", POPPINS, .92, -.225, zz, .80, vernice(tinta("#ffd0e0", 1.1), 0), alt=.086, spazio=.04, grasso=.0015)
    testo("profumi", POPPINS, .92, -.365, zz, .80, vernice(tinta("#ffd0e0", 1.1), 0), alt=.112, spazio=.04, grasso=.0015)
    for s in (-1, 1):                                                                         # le zampe
        forma([curva([(s * .72, .13), (s * .92, .13), (s * .965, .01), (s * .93, -.090), (s * .82, -.110), (s * .71, -.090), (s * .675, .01)][::s])], pelo, .200, .030, .035)
        for d in (-.045, .045):
            tubi([[(s * .82 + d, -.035), (s * .82 + d, -.110)]], vernice(tinta("#6a6676"), 0), .300, .006)


# ---------------------------------------------------------------- Galatone
@insegna("galatone_meglio_fiori")
def f():
    """Una fioriera di terracotta piena."""
    scena(tela=(3.2, 1.5))
    verde, r = vernice(tinta("#3f7a45"), .08), random.Random(6)
    colori = [materiale(tinta(a), 0, .4, tinta(b), (6, 6, 6), .04) for a, b in (("#f2b81e", "#e09a10"), ("#e0457a", "#c93468"), ("#f7f1e6", "#e8dcc8"), ("#8a4fb8", "#7038a0"), ("#e2562c", "#c8421c"))]
    giallo, bruno = vernice(tinta("#f0c03a"), 0), vernice(tinta("#5a2f14"), 0)
    for i in range(26):                                                              # le foglie dietro
        fig("linden-leaf", -1.36 + 2.72 * i / 25, .10 + r.uniform(0, .20), .004 * (i % 3), .24, verde, gradi=r.uniform(-60, 60), fondo=vernice(tinta("#28552f"), .06))
    for i in range(11):
        x, y = -1.30 + .26 * i, (.31, .50, .36, .55, .30, .52, .38, .56, .33, .49, .31)[i]
        tubi([[(x + .03, .0), (x, y)]], verde, .02, .010)
        fiore(x, y, (.155, .175, .150)[i % 3], colori[(i * 2) % 5], bruno if (i * 2) % 5 in (0, 2) else giallo, .035 + .003 * (i % 2), 9 + i % 3, 13 * i)
    cotto = lambda: materiale(tinta("#c2643a"), 0, .8, tinta("#a84f2a"), (3, 3, 3), .32, .3)
    forma(margine([[(-1.46, .03), (1.46, .03), (1.34, -.53), (-1.34, -.53)]], 0, .02), cotto(), .05, .04, .010)
    forma([rett(3.08, .13, .02)], cotto(), .05, .06, .012, 0, .035)
    testo("Meglio Fiori", PACIFICO, 0, -.215, .1105, 2.05, vernice(CREMA, .06), "rilievo", .33)
    sotto("fiori · piante", 0, -.445, .1105, 1.05, vernice(CREMA, .06), alt=.092)


@insegna("galatone_sogni_d_ottone")
def f():
    """La testiera di un letto d'ottone."""
    scena(tela=(3.2, 1.5))
    m, crema = ottone(), vernice(CREMA, .05)
    curva = lambda x: .30 + .34 * (.5 + .5 * math.cos(math.pi * x / 1.40))
    tubi([[(x / 20 * 1.40, curva(x / 20 * 1.40)) for x in range(-20, 21)]], m, .05, .030)
    tubi([[(-1.40, -.44), (1.40, -.44)]], m, .05, .024)
    for s in (-1, 1):
        tubi([[(s * 1.44, -.54), (s * 1.44, .40)]], m, .05, .038)
        lampadine([(s * 1.44, .47)], m, .05, .072)
    tubi([[(x, -.44), (x, curva(x))] for x in [-1.225 + .175 * k for k in range(15)]], m, .035, .012)
    ovale = [cerchio(0, -.02, 1.22, .345, 80)[:-1]]
    forma(ovale, materiale(tinta("#1b2b5c"), 0, .16, tinta("#142148"), (2, 2, 2), .10, lucido=.8), .06, .02, .008)
    forma(margine(ovale, .004) + margine(ovale, -.030), m, .085, .010, .006)
    testo("Sogni d'Ottone", OLEO, 0, .045, .0945, 1.98, crema, "rilievo", .30)
    sotto("materassi · divani", 0, -.225, .0945, 1.10, vernice(tinta("#e9bd55"), .04), alt=.095)
    for i, q in enumerate((.075, .10, .13)):
        testo("Z", LILITA, .98 + .11 * i, .455 + .085 * i, .09, .2, crema, "rilievo", alt=q, contorno=(vernice((.01, .014, .03), 0), .012))


@insegna("galatone_la_brugola")
def f():
    """Una lettera per dado, a nido d'ape."""
    scena(tela=(3.2, 1.08))
    acciaio, nero = materiale((.62, .63, .65), 1, .30, (.46, .47, .50), (6, 6, 6), .18), vernice((.02, .02, .024), .04)
    rosso, bianco = materiale(tinta("#c4281e"), 0, .3, tinta("#a01c14"), (4, 4, 4), .22, lucido=.5), vernice(BIANCO, .08)
    for i, c in enumerate("LABRUGOLA"):
        x, y = (i - 4) * .339, .165 + (.065 if i % 2 else -.025)
        forma([cerchio(0, 0, .190, n=6, da=30, a=390)[:-1]], rosso if i < 2 else acciaio, 0, .05, .012, x, y)
        forma([cerchio(0, 0, .160, n=6, da=30, a=390)[:-1], cerchio(0, 0, .150, n=6, da=30, a=390)[:-1]], vernice((.05, .05, .055), 0) if i > 1 else bianco, .0745, .0005, .0002, x, y)
        testo(c, ANTON, x, y, .0745, .19, bianco if i < 2 else nero, "rilievo", .20)
    tubi([[(-1.46, -.30), (-.70, -.30)] + [(-.70 + .07 * math.sin(math.radians(a)), -.23 - .07 * math.cos(math.radians(a))) for a in range(10, 91, 10)] + [(-.63, -.10)]], acciaio, .04, .028)
    forma([rett(1.94, .19, .02)], rosso, 0, .02, .006, .50, -.31)
    sotto("ferramenta · casalinghi", .50, -.31, .0325, 1.66, bianco, alt=.115)


@insegna("galatone_doremi")
def f():
    """Lo spartito, con le note che salgono."""
    scena(tela=(3.2, 1.46))
    nero, rosso, crema = materiale((.02, .02, .025), .1, .3, sporco=.04, lucido=.5), materiale(tinta("#c2203a"), 0, .25, tinta("#a4142c"), (3, 3, 3), .05, lucido=.6), vernice(tinta("#fff6e4", 1.15), .02)
    onda = lambda x: .050 * math.sin(1.9 * x + .4)
    righi = [-.300 + .165 * k for k in range(5)]
    for y in righi:
        tubi([[(-1.55 + 3.10 * k / 50, .060 + y + onda(-1.55 + 3.10 * k / 50)) for k in range(51)]], nero, .010, .011)
    for x in (-1.55, 1.50, 1.555):
        tubi([[(x, .060 + righi[0] + onda(x)), (x, .060 + righi[4] + onda(x))]], nero, .010, .011 if x < 1.55 else .022)
    chiave = curva([(-1.285, -.045), (-1.235, .050), (-1.310, .100), (-1.390, .020), (-1.370, -.105), (-1.260, -.150), (-1.155, -.080), (-1.150, .060), (-1.240, .220), (-1.330, .360), (-1.320, .520), (-1.250, .580), (-1.215, .470), (-1.255, .250), (-1.255, -.100), (-1.255, -.330), (-1.330, -.400), (-1.390, -.340)], False, 10)
    tubi([chiave], rosso, .055, .028)
    lampadine([(-1.372, -.335)], rosso, .055, .048)
    pos = in_fila("DOREMÌ", TITAN, 2.05, .40, .085)
    for i, (c, x, h, m) in enumerate(pos):                                                          # ogni sillaba un gradino più su
        x += .20
        y = .000 + .062 * i + onda(x)
        lettera(c, TITAN, x, y, .030, h, rosso if i % 2 == 0 else nero, "scatola", contorno=(crema, .030))
    forma([rett(1.44, .180, .088)], nero, .010, .018, .006, .20, -.440)
    sotto("taglio · piega", .20, -.442, .0415, 1.12, crema, alt=.105)


@insegna("galatone_min_design")
def f():
    """Un divano rosso."""
    scena(tela=(3.2, 1.36))
    stoffa = materiale(tinta("#d8452c"), 0, .85, tinta("#c63a22"), (40, 40, 40), .05, .35)
    chiara, piede = materiale(tinta("#e35a3e"), 0, .85, tinta("#d44c32"), (40, 40, 40), .03, .35), legno(tinta("#d8a868"), tinta("#b98444"), .1)
    for x in (-1.26, 1.26):
        forma(margine([[(x - .055, -.36), (x + .055, -.36), (x + .025, -.545), (x - .025, -.545)]], 0, .008), piede, .02, .040, .010)
    forma([rett(2.70, .82, .10)], stoffa, .0, .050, .045, 0, .210)                                                           # lo schienale
    for s in (-1, 1):
        forma([rett(.340, .720, .15)], stoffa, .080, .060, .045, s * 1.400, .000)
    for s in (-1, 1):
        forma([rett(1.205, .235, .070)], chiara, .080, .070, .040, s * .608, -.085)                                                # i cuscini
    forma([rett(2.46, .165, .030)], stoffa, .060, .060, .020, 0, -.300)
    z, crema = .1405, vernice(tinta("#fff4e2", 1.15), .02)
    testo("min design", COMFORTAA, -.07, .335, z, 1.92, crema, "rilievo", .370, .01, grasso=.004)
    sotto("mobili · arredo", 0, -.300, .1605, 1.40, crema, alt=.105)
    cuscino = materiale(tinta("#f2c230"), 0, .85, tinta("#e2ae18"), (40, 40, 40), .03, .35)
    forma(sposta(gira([curva([(-.17, .15), (0, .125), (.17, .15), (.145, 0), (.17, -.15), (0, -.125), (-.17, -.15), (-.145, 0)])], 14), 1.085, .035), cuscino, .180, .020, .035)


@insegna("galatone_nicolino")
def f():
    """Il nome sotto la lente d'ingrandimento."""
    scena(tela=(3.2, 1.46))
    blu, crema = materiale(tinta("#1c3f7a"), 0, .3, tinta("#17356a"), (3, 3, 3), .05, lucido=.5), vernice(tinta("#fff8ea", 1.12), .02)
    nero, ott = materiale((.04, .04, .045), 0, .2, sporco=.03, lucido=1), ottone(.04)
    cx, cy, R = .02, .085, .560
    a = math.radians(-38)                                                                     # il manico
    p = lambda q: (cx + q * math.cos(a), cy + q * math.sin(a))
    tubi([[p(R + .02), p(R + .10)]], ott, .040, .048)
    tubi([[p(R + .09), p(R + .46)]], nero, .040, .066)
    lampadine([p(R + .47)], ott, .040, .060)
    forma(disco(cx, cy, R), materiale(tinta("#d8f0fa", 1.12), 0, .04, tinta("#c0e2f2"), (1.5, 1.5, 1.5), 0, lucido=1), .0, .010, .004)
    tubi([cerchio(cx, cy, R, n=70)], nero, .045, .042)
    tubi([cerchio(cx, cy, R - .042, n=70)], ott, .050, .014)
    for parola, x0, w, h, stile, zz in (("NIC", cx - R - .490, .86, .300, "scatola", .004), ("OL", cx, .84, .560, "gonfia", .0225), ("INO", cx + R + .490, .86, .300, "scatola", .004)):
        for c, x, alta, _ in in_fila(parola, FREDOKA, w, h, .056):
            lettera(c, FREDOKA, x0 + x, cy - .010, zz, alta, blu, stile, contorno=(crema, .024))
    pezzo(margine(striscia([(cx + (R - .10) * math.cos(math.radians(t)), cy + (R - .10) * math.sin(math.radians(t))) for t in range(112, 156, 3)], .036), 0, .006), vernice((1, 1, 1), 0), .0205)
    forma([rett(2.02, .175, .087)], blu, .070, .020, .006, -.52, -.462)
    sotto("occhiali da vista · da sole", -.52, -.462, .1025, 1.80, crema, alt=.100)


@insegna("galatone_classe_83")
def f():
    """Lo stereo portatile degli anni Ottanta."""
    scena(tela=(3.2, 1.46))
    corpo, nero, cromo = materiale(tinta("#c8c8cc"), .35, .35, tinta("#b4b4ba"), (2, 2, 2), .08), materiale((.035, .035, .04), 0, .5, sporco=.05), materiale((.80, .80, .83), .8, .15, sporco=.03)
    y0 = -.010
    tubi([[(-1.12, y0 + .46), (-1.12, y0 + .66), (1.12, y0 + .66), (1.12, y0 + .46)]], cromo, .0, .034)
    tubi([[(.90, y0 + .47), (1.48, .705)]], cromo, -.040, .010)
    forma([[(x, y + y0 - .025) for x, y in rett(3.02, 1.02, .06)]], corpo, .0, .080, .020)
    z = .1205
    forma([[(x, y + y0 + .285) for x, y in rett(2.86, .330, .03)]], nero, z, .004, .002)
    for i, (c, x, h, _) in enumerate(in_fila("CLASSE 83", RIGHTEOUS, 2.56, .250, .050)):
        if c != " ":
            col = ("#ff4a8a", "#ff7a3a", "#ffc83a", "#5ad86a", "#3ac8e8", "#8a7aff", "#ff4a8a", "#ffc83a", "#3ac8e8")[i]
            lettera(c, RIGHTEOUS, x, y0 + .285, z + .0085, h, materiale(tinta(col, 1.2), 0, .3, sporco=0, acceso=.35), "rilievo")
    for s in (-1, 1):                                                                         # le casse
        x, y = s * 1.080, y0 - .215
        forma(disco(x, y, .295), cromo, z, .010, .008)
        forma(disco(x, y, .262), nero, z + .020, .006, .003)
        for q in (.21, .15):
            tubi([cerchio(x, y, q, n=44)], materiale((.10, .10, .11), 0, .4, sporco=0), z + .034, .012)
        lampadine([(x, y)], materiale((.55, .55, .58), .5, .3, sporco=0), z + .010, .078)
    forma([rett(1.36, .310, .025)], nero, z, .008, .003, 0, y0 - .155)                          # la cassetta
    forma([rett(.92, .215, .012)], materiale(tinta("#f2ead6", 1.08), 0, .5, sporco=.05), z + .0142, .004, .002, 0, y0 - .155)
    for s in (-1, 1):
        forma(disco(s * .20, y0 - .175, .062), nero, z + .0225, .002, .001)
        pezzo(margine(stella(s * .20, y0 - .175, .046, 6, .60), 0, .002), vernice(tinta("#f2ead6"), 0), z + .0268)
    pezzo([rett(.80, .036, .004)], vernice(tinta("#ff4a8a"), 0), z + .0225, y=y0 - .078)
    for s in (-1, 1):
        for k in range(5):                                                                    # le lucine del volume
            pezzo([rett(.090, .022, .003)], materiale(tinta("#5ad86a" if k < 3 else "#ffc83a" if k < 4 else "#ff3a2a"), 0, .3, sporco=0, acceso=.8), z + .0145, x=s * .570, y=y0 - .270 + .056 * k)
    for k in range(6):
        forma([rett(.180, .060, .010)], cromo, z, .020, .006, -.525 + .210 * k, y0 - .365)
    sotto("taglio · piega", 0, y0 - .468, z, .98, vernice(tinta("#2a2a30"), 0), alt=.082)


@insegna("galatone_the_barber_s_pollo")
def f():
    """Il pollo col pettine al posto della cresta, appollaiato sul palo del barbiere."""
    scena(tela=(3.2, 1.46))
    piume, coda_, rosso, ott = materiale(tinta("#fbf4e6", 1.12), 0, .8, tinta("#ecdcc0"), (6, 6, 6), .04, .35), [materiale(tinta(c), 0, .6, sporco=.04) for c in ("#c8762a", "#8a3a1a", "#e0a24a", "#5a2412")], materiale(tinta("#d8261e"), 0, .25, sporco=.03, lucido=.6), ottone(.04)
    becco, nero = materiale(tinta("#f4a01c"), 0, .4, sporco=.03), vernice((.02, .02, .02), 0)
    bianco_, blu = vernice(tinta("#fdf8ee", 1.12), .02), vernice(tinta("#1d4fa8"), .02)
    y0 = -.460                                                                                # il palo
    forma([rett(2.90, .150, .01)], bianco_, .0, .070, .030, 0, y0)
    for k in range(20):
        x = -1.40 + .147 * k
        a = [(max(-1.45, min(1.45, x + d)), y0 + e) for d, e in ((0, -.075), (.050, -.075), (.130, .075), (.080, .075))]
        pezzo([a], (materiale(tinta("#d8261e"), 0, .3, sporco=.02), blu)[k % 2], .1305)
    for s in (-1, 1):
        forma([rett(.110, .240, .03)], ott, .0, .110, .020, s * 1.46, y0)
    for k, (g, q) in enumerate(((150, .62), (134, .70), (118, .66), (166, .52))):              # la coda
        forma(margine(sposta(gira([curva([(0, -.05), (q * .5, -.09), (q * .9, -.07), (q, .02), (q * .82, .10), (q * .4, .075), (0, .05)])], g), -.92, -.02), 0, .004), coda_[k], .010 + .014 * k, .020, .012)
    corpo = curva([(-1.14, .06), (-.92, .24), (-.40, .290), (.30, .270), (.70, .300), (.84, .420), (.94, .545), (1.10, .590), (1.26, .530), (1.315, .400), (1.30, .220), (1.24, .0), (1.05, -.23), (.60, -.355), (-.30, -.365), (-.86, -.290), (-1.10, -.12)])
    forma([corpo], piume, .040, .060, .045)
    z = .1905
    base = [(.92, .550), (1.26, .575), (1.27, .615), (.91, .595)]                              # la cresta è un pettine
    denti = [[(.915 + .037 * k, .60 + .0015 * k), (.935 + .037 * k, .601 + .0015 * k), (.933 + .037 * k, .672), (.917 + .037 * k, .672)] for k in range(10)]
    forma(margine([base] + denti, 0, .002, unione=True), rosso, .080, .030, .004)
    lampadine([(1.150, .440)], vernice((1, 1, .98), 0), z - .010, .056)
    lampadine([(1.165, .440)], nero, z + .032, .027)
    forma(margine([[(1.285, .470), (1.520, .395), (1.290, .345)]], 0, .012), becco, .090, .040, .015)
    for s in (-1, 1):                                                                         # i baffi
        forma([curva([(1.225, .325), (1.225 + s * .080, .350), (1.225 + s * .170, .315), (1.225 + s * .215, .345), (1.225 + s * .170, .270), (1.225 + s * .070, .270)][::s])], materiale(tinta("#4a2412"), 0, .6, sporco=.03), z + .012, .012, .010)
    forma([curva([(1.17, .255), (1.23, .265), (1.29, .245), (1.275, .150), (1.23, .105), (1.185, .150)])], rosso, z, .012, .012)
    for x in (-.10, .30):
        for d in (-.055, 0, .055):
            tubi([[(x, -.350), (x + d, y0 + .015)]], becco, .150, .018)
    blu2 = vernice(tinta("#b8241c"), .02)
    testo("The Barber's", OLEO, -.06, .135, z + .001, 1.60, blu, "rilievo", .230)
    testo("Pollo", OLEO, -.06, -.100, z + .001, 1.20, blu2, "rilievo", .230, .02)
    sotto("barba · capelli", -.06, -.285, z + .001, 1.02, vernice(tinta("#4a2412"), 0), alt=.084)


# ---------------------------------------------------------------- Cutrofiano
@insegna("cutrofiano_scimmia_food")
def f():
    """La freccia con le lampadine, da tavola calda americana."""
    scena(tela=(3.2, 1.36))
    freccia = margine([[(-1.52, .36), (.88, .36), (.88, .56), (1.54, .0), (.88, -.56), (.88, -.36), (-1.52, -.36)], cerchio(-1.08, .06, .50, n=56)[:-1]], 0, .025, True)
    rosso, bruno = materiale(tinta("#c4281e"), 0, .3, sporco=.15, lucido=.4), materiale(tinta("#4a2413"), sporco=.04)
    z = sagoma(freccia, materiale(tinta("#f7c61f"), 0, .3, tinta("#eab012"), (1.5, 1.5, 1.5), .22, acceso=.25), rosso, largo=.085)
    lampadine(lungo(margine(freccia, -.042)[0], .092), materiale(tinta("#fff0b8"), 0, .2, sporco=0, acceso=1.), z + .016, .022)
    fig("monkey", -1.08, .06, z, .66, bruno, fondo=materiale(tinta("#f0c79a"), sporco=.03, acceso=.2))
    testo("Scimmia", LILITA, -.08, .09, z, 1.04, bruno, "rilievo", .34)
    testo("FOOD", LILITA, .80, .075, z, .60, rosso, "rilievo", .29, .03)
    sotto("panini · birre", .33, -.195, z, .95, bruno, alt=.115)


@insegna("cutrofiano_il_cardo")
def f():
    """Una lettera per piatto: Cutrofiano è il paese dei ceramisti."""
    scena(tela=(3.2, 1.08))
    smalto = materiale(tinta("#f6f1e2", 1.1), 0, .10, tinta("#e9e2cd"), (4, 4, 4), .08, lucido=1)
    blu, verde, giallo, viola = (materiale(tinta(c), 0, .18, sporco=.02, lucido=.6) for c in ("#1f4f9c", "#2f7a48", "#e0a01e", "#8a3f9a"))
    for i, c in enumerate("IL*CARDO"):
        x, y = (i - 3.5) * .388, .135 + (.035 if i % 2 else -.015)
        forma([cerchio(0, 0, .172, n=48)[:-1]], smalto, 0, .014, .012, x, y)
        bordo = (blu, verde, giallo)[i % 3]
        pezzo([cerchio(x, y, .170, n=48)[:-1], cerchio(x, y, .146, n=48)[:-1]], bordo, .038)
        tubi([cerchio(x, y, .124, n=48)], bordo, .036, .0035)
        if c == "*":
            tubi([[(x, y - .10), (x, y)]], verde, .037, .007)
            fig("dandelion-flower", x, y + .040, .038, .145, viola)
            pezzo([[(x + .045 * math.cos(math.radians(a)), y - .012 + .045 * math.sin(math.radians(a))) for a in range(165, 376, 14)]], verde, .040)
            for s in (-1, 1):
                fig("curled-leaf", x + s * .048, y - .066, .038, .075, verde, gradi=-10 * s, specchio=s < 0)
        else:
            testo(c, OLEO, x, y, .038, .16, blu, alt=.165, grasso=.003)
    forma([rett(2.10, .20, .02)], smalto, 0, .014, .008, 0, -.30)
    pezzo([[(p, q - .30) for p, q in a] for a in telaio(2.06, .16, .012, .008)], blu, .031)
    sotto("tisane · erbe · miele", 0, -.30, .031, 1.55, blu, alt=.105)


@insegna("cutrofiano_doretta_1906")
def f():
    """Un cammeo ovale col cappellino in cima."""
    scena(tela=(3.2, 1.5))
    ovale = [cerchio(0, -.09, 1.42, .47, 96)[:-1]]
    prugna = vernice(tinta("#6a1f40"), .04)
    z = sagoma(ovale, tinta("#f2c9cf"), oro_dipinto(), prugna, largo=.06, sporco=.14, rilievo=.02)
    cappello = lettere(figura="flower-hat", larg=.98, alt=.80, allarga=0.)
    cappello = [[(x, y + .312) for x, y in a] for a in cappello if min(q[1] for q in a) > -.13]      # via il sottogola
    pieno = [max(margine(cappello, .030, .012, True), key=len)]
    forma(pieno, oro_dipinto(), 0, .036, .006)
    pezzo(margine(pieno, -.026), vernice(tinta("#f7e3da"), .04), z + .008)
    pezzo(margine(cappello, 0, .003), prugna, z + .010)
    testo("Doretta", YESTER, 0, -.10, z, 1.62, prugna, "rilievo", .40, grasso=.007)
    sotto("coppole · cappelli", 0, -.375, z, 1.05, prugna, alt=.095)
    for s, anno in ((-1, "19"), (1, "06")):
        testo(anno, ABRIL, s * 1.10, -.09, z, .26, vernice(tinta("#a8702a"), .04), alt=.17)


@insegna("cutrofiano_la_cinquina")
def f():
    """La cartella della tombola, coi fagioli sopra i numeri usciti."""
    scena(tela=(3.2, 1.46))
    r = random.Random(90)
    carta, verde = materiale(tinta("#fbf3dc", 1.1), 0, .75, tinta("#eee0ba"), (2.4, 2.4, 2.4), .16, .1), vernice(tinta("#1f7a43"), .04)
    forma(gira([rett(3.08, 1.20, .03)], -.8), carta, 0, .012, .005, 0, .065)
    z = .0225
    messo = lambda a: gira(a, -.8)
    testo("La Cinquina", LOBSTER, -.52, .480, z, 1.72, vernice(tinta("#c4241c"), .03), "rilievo", .275, gradi=-.8)
    testo("tabacchi · giochi", POPPINS, .97, .535, z, .96, verde, alt=.095, spazio=.03, gradi=-.8, grasso=.001)
    testo("ricariche", POPPINS, .97, .405, z, .54, verde, alt=.095, spazio=.03, gradi=-.8, grasso=.001)
    w, h, x0, y0 = .325, .240, -1.462, .285
    pezzo(messo([rett(9 * w + .024, 3 * h + .024, .012)]) + messo([rett(9 * w, 3 * h, .004)]), verde, z, y=y0 - 1.5 * h)
    for i in range(1, 9):
        pezzo(messo([sposta([rett(.010, 3 * h, .001)], x0 + w * i, y0 - 1.5 * h)[0]]), verde, z + .0003)
    for j in (1, 2):
        pezzo(messo([sposta([rett(9 * w, .010, .001)], 0, y0 - h * j)[0]]), verde, z + .0005)
    righe = ((4, None, 23, None, 48, 57, None, 71, None), (None, 15, None, 36, 42, None, 60, None, 88), (9, 17, None, 31, None, 55, None, 77, None))
    fagiolo = materiale(tinta("#8a2c1c"), 0, .2, tinta("#c08a6a"), (9, 9, 9), 0, lucido=.8)
    puntini = vernice(tinta("#d8eadb"), 0)
    for j, riga in enumerate(righe):
        for i, n in enumerate(riga):
            (x, y), = gira([[(x0 + w * (i + .5), y0 - h * (j + .5))]], -.8)[0]
            if n is None:
                pezzo(messo(sposta([rett(w - .030, h - .030, .004)], x0 + w * (i + .5), y0 - h * (j + .5))), puntini, z)
                continue
            testo(str(n), ALFA, x, y, z, .23, vernice(tinta("#1d1a18"), 0), alt=.150)
            if j == 1:                                                                    # la riga fatta
                f_ = curva([(-.105, .010), (-.060, .062), (.020, .070), (.095, .035), (.110, -.030), (.060, -.066), (.015, -.030), (-.035, -.035), (-.080, -.052)])
                forma(sposta(gira([f_], r.uniform(-35, 35)), x + .030, y - .018), fagiolo, z + .004, .016, .022)


@insegna("cutrofiano_saracinesca")
def f():
    """La saracinesca alzata a metà: dentro stanno già facendo il caffè."""
    scena(tela=(3.2, 1.46))
    lamiera, ombra = materiale(tinta("#3f7d8c"), .1, .4, tinta("#336b79"), (2, 3, 2), .28, lucido=.3), vernice(tinta("#27525d"), .1)
    ferro_, luce = materiale(tinta("#5c6266"), .4, .45, sporco=.25), materiale(tinta("#ffd27a"), 0, .6, tinta("#ffb84a"), (1, 2, 1), 0, acceso=.75)
    forma([rett(2.96, 1.14, .01)], luce, -.05, .010, .002, 0, .055)
    nero = vernice(tinta("#2c1a10"), 0)
    pezzo([rett(2.96, .030, .004)], nero, -.034, y=-.405)                                                      # il bancone, in controluce
    macchina = [(-1.12, -.39), (-.42, -.39), (-.42, -.17), (-.36, -.17), (-.36, -.09), (-1.18, -.09), (-1.18, -.17), (-1.12, -.17)]
    pezzo([macchina], nero, -.034)
    for x in (-.95, -.60):
        pezzo([[(x - .06, -.305), (x + .06, -.305), (x + .045, -.385), (x - .045, -.385)]], luce, -.031)
        pezzo([rett(.10, .030, .008)], luce, -.031, x=x, y=-.215)
    for k, x in enumerate((.22, .52, .82, 1.12)):
        tazza = curva([(x - .10, -.225), (x + .10, -.225), (x + .085, -.330), (x + .045, -.385), (x - .045, -.385), (x - .085, -.330)])
        pezzo([tazza], nero, -.034)
        pezzo([rett(.045, .055, .02)], nero, -.0335, x=x + .110, y=-.285)
        tubi([curva([(x - .02, -.195), (x + .02, -.155), (x - .02, -.115)], False)], nero, -.030, .007)
    n, y0, h = 9, .615, .0785                                                                  # le doghe
    for i in range(n):
        forma([rett(2.96, h - .040, .012)], lamiera, .0, .012, .018, 0, y0 - h * (i + .5))
    forma([rett(3.00, .070, .012)], ferro_, .0, .050, .010, 0, y0 - h * n - .030)
    for x in (-.42, .42):
        forma([rett(.20, .034, .014)], ferro_, .070, .020, .008, x, y0 - h * n - .030)
    for s in (-1, 1):
        forma([rett(.090, 1.24, .006)], ferro_, .0, .070, .008, s * 1.525, .055)
    forma([rett(3.16, .115, .014)], ferro_, .0, .095, .012, 0, .655)
    z, crema = .0525, vernice(tinta("#fff3d4", 1.15), .02)
    testo("SARACINESCA", BUNGEE, 0, .295, z, 2.66, crema, "rilievo", .300, .01, contorno=(ombra, .020))
    sotto("espressino · cornetti", 0, .062, z, 1.75, vernice(tinta("#ffd566", 1.1), 0), alt=.110, contorno=(ombra, .014))


@insegna("cutrofiano_smaile")
def f():
    """Una fetta d'anguria che sorride."""
    scena(tela=(3.2, 1.46))
    buccia, bianco_, polpa, seme = materiale(tinta("#2f7a34"), 0, .25, tinta("#1c5424"), (9, 1.2, 3), .03, lucido=.7), materiale(tinta("#eaf4cc", 1.08), 0, .5, sporco=.03), materiale(tinta("#ee3a44"), 0, .45, tinta("#dc2a38"), (7, 7, 7), .03, .25, lucido=.3), materiale(tinta("#2a1410"), 0, .15, sporco=0, lucido=1)
    y0 = .360
    meta = lambda rx, ry, da=0.: margine([[(rx * math.cos(math.radians(a)), y0 - da + ry * math.sin(math.radians(a))) for a in range(180, 361, 3)]], 0, .012)
    forma(meta(1.525, .905), buccia, .0, .060, .025)
    forma(meta(1.425, .815, .0), bianco_, .1105, .003, .002)
    forma(meta(1.360, .755, .0), polpa, .1180, .010, .008)
    z = .1445
    for x, y, g in ((-1.14, .20, 20), (-.86, -.12, 30), (-.52, -.300, 12), (1.14, .20, -20), (.86, -.12, -30), (.52, -.300, -12), (-1.02, .05, 5), (1.02, .05, -8), (0, -.335, 0)):
        forma(sposta(gira([curva([(0, .042), (.024, -.008), (0, -.036), (-.024, -.008)])], g), x, y), seme, z - .002, .004, .007)
    crema = vernice(tinta("#fff8ea", 1.12), .02)
    testo("SMAILE", TITAN, 0, .110, z + .001, 1.76, crema, "rilievo", .370, .03)
    sotto("aperitivi · musica", 0, -.185, z + .001, 1.18, vernice(tinta("#ffe08a", 1.12), 0), alt=.100)
    for s in (-1, 1):                                                                         # gli occhi, sopra
        lampadine([(s * .42, .500)], vernice((1, 1, .98), 0), .070, .150)
        lampadine([(s * .42 + .03, .500)], seme, .180, .072)
        lampadine([(s * .42 + .055, .530)], vernice((1, 1, 1), 0), .245, .018)


@insegna("cutrofiano_temperino")
def f():
    """Il coltellino del nonno, con tutti gli attrezzi da tavola aperti."""
    scena(tela=(3.2, 1.46))
    rosso, acciaio, ott = materiale(tinta("#b81e24"), 0, .12, tinta("#a01820"), (2, 2, 2), .03, lucido=1), materiale((.76, .76, .79), .7, .2, (.62, .62, .66), (2, 2, 2), .04), ottone(.04)
    q = lambda p, g, x, y: sposta(gira([p], g), x, y)
    lama = curva([(0, -.075), (.55, -.085), (.84, -.045), (.95, .070), (.70, .085), (0, .080)])                                   # la lama
    forma(margine(q(lama, 38, .86, .060), 0, .004), acciaio, .020, .020, .008)
    pezzo(margine(q([(.10, .052), (.62, .055), (.62, .042), (.10, .040)], 38, .86, .060), 0, .002), vernice((.40, .40, .44), 0), .0565)
    forc = [(0, -.050), (.36, -.040), (.44, -.105), (.70, -.105), (.70, -.075), (.52, -.070), (.52, -.045), (.72, -.045), (.72, -.015), (.52, -.015), (.52, .015), (.72, .015), (.72, .045), (.52, .045), (.52, .070), (.70, .075), (.70, .105), (.44, .105), (.36, .040), (0, .050)]
    forma(margine(q(forc, 128, -.72, .060), 0, .006), acciaio, .020, .020, .008)
    cucc = curva([(0, -.040), (.34, -.035), (.46, -.105), (.62, -.120), (.74, -.060), (.76, .0), (.74, .060), (.62, .120), (.46, .105), (.34, .035), (0, .040)])
    cucc = [(x * .74, y) for x, y in cucc]
    forma(margine(q(cucc, 88, -.10, .080), 0, .004), acciaio, .020, .020, .010)
    forma(q(curva([(.37, -.070), (.46, -.085), (.515, -.040), (.515, .040), (.46, .085), (.37, .070)]), 88, -.10, .080), vernice((.55, .55, .59), 0), .0605, .001, .0005)
    y0 = -.165
    forma([[(x, y + y0) for x, y in rett(2.76, .600, .28)]], acciaio, .0, .070, .012)
    forma([[(x, y + y0) for x, y in rett(2.72, .560, .27)]], rosso, .070, .040, .030)
    z = .1705
    for x in (-1.16, 1.16):
        forma(disco(x, y0, .052), ott, z - .001, .006, .006)
    testo("TEMPERINO", RIGHTEOUS, 0, y0 + .055, z, 2.02, vernice(tinta("#fff6e2", 1.12), .02), "rilievo", .285, .04)
    sotto("fritti · pesce · pittule", 0, y0 - .165, z, 1.44, vernice(tinta("#ffd97a", 1.1), 0), alt=.090)


@insegna("cutrofiano_ultima_edicola")
def f():
    """Il giornale arrotolato con l'elastico."""
    scena(tela=(3.2, 1.10))
    carta, bordo_, nero, grigio = materiale(tinta("#f4eedc", 1.1), 0, .8, tinta("#e4dcc4"), (2, 2, 2), .08), materiale(tinta("#c8bea4"), 0, .8, sporco=.06), vernice(tinta("#1e1c1a"), .04), vernice(tinta("#a8a090"), .05)
    y0, h = .020, .370
    tubo = [(-1.38, y0 - h)] + [(1.34, y0 - h)] + [(1.34 + .150 * math.cos(math.radians(a)), y0 + h * math.sin(math.radians(a))) for a in range(-90, 91, 6)] + [(-1.38, y0 + h)] + [(-1.38 - .120 * math.cos(math.radians(a)), y0 + h * math.sin(math.radians(a))) for a in range(90, -91, -6)]
    forma(margine([tubo], 0, .006), carta, .0, .060, .070)
    z = .2005
    forma([cerchio(1.335, y0, .150, h - .012, 50)[:-1]], bordo_, z - .004, .003, .002)
    giri = [(1.335 + (.140 - .0125 * a / 60) * math.cos(math.radians(a)), y0 + (h - .030) * (1 - .0125 * a / 60 / .140) * math.sin(math.radians(a))) for a in range(0, 600, 12)]
    tubi([giri], carta, z + .006, .010)
    for y, w in ((y0 + .300, .010), (y0 - .090, .006), (y0 - .108, .006)):
        pezzo([[(-1.26, y), (1.13, y), (1.13, y + w), (-1.26, y + w)]], nero, z)
    testo("Ultima Edicola", ABRIL, -.24, y0 + .110, z, 2.00, nero, "dipinta", .300, .02)
    testo("giornali · riviste", PLAYFAIR, -.24, y0 - .185, z, 1.50, nero, "dipinta", .110, .04)
    for k in range(6):                                                                        # le colonne, che spariscono girando
        x = -1.24 + .345 * k
        for j in range(2):
            pezzo([rett(.290, .009, .001)], grigio, z - .001, x=x + .145, y=y0 - .280 - .022 * j)
    elastico = materiale(tinta("#d8322a"), 0, .4, sporco=.03, lucido=.5)
    forma([[(.94, y0 - h - .012), (1.005, y0 - h - .012), (1.005, y0 + h + .012), (.94, y0 + h + .012)]], elastico, .030, .160, .012)


@insegna("cutrofiano_me")
def f():
    """La porta del frigorifero, con le calamite."""
    scena(tela=(3.2, 1.40))
    smalto, cromo, carta = materiale(tinta("#8fd0c4", 1.08), 0, .15, tinta("#7cc0b4"), (1.5, 1.5, 1.5), .06, lucido=1), materiale((.74, .74, .77), .75, .16, sporco=.03), materiale(tinta("#fffaf0", 1.12), 0, .8, sporco=.05)
    y0 = .080
    forma([[(x, y + y0) for x, y in rett(3.02, 1.12, .16)]], smalto, .0, .070, .050)
    z = .1705
    pezzo([[(.760, y0 - .535), (.772, y0 - .535), (.772, y0 + .535), (.760, y0 + .535)]], vernice(tinta("#3f7a70"), 0), z)
    for x, y, h in ((.660, y0, .62), (.870, y0 + .16, .40)):                                     # le maniglie
        tubi([[(x, y - h / 2), (x, y + h / 2)]], cromo, z + .050, .026)
        for s in (-1, 1):
            lampadine([(x, y + s * h / 2)], cromo, z + .020, .040)
    for c, x, y, g, col in (("M", -.98, .130, 6, "#d8281e"), ("E", -.32, .110, -7, "#1f5fb8")):
        lettera(c, TITAN, x, y, z + .004, .560, materiale(tinta(col), 0, .15, sporco=.02, lucido=1), "scatola", .62, g)
    r = random.Random(3)
    def foglio_(x, y, w, h, g, cal, z1, m=carta):
        forma(sposta(gira([rett(w, h, .004)], g), x, y), m, z1, .002, .001)
        lampadine([sposta(gira([[(0, h / 2 - .03)]], g), x, y)[0][0]], materiale(tinta(cal), 0, .2, sporco=0, lucido=1), z1 + .010, .030)
    foglio_(1.17, .285, .36, .44, -5, "#f2b81e", z)
    for k, t_ in enumerate(("latte", "pane", "uova", "friselle")):
        testo(t_, CAVEAT, 1.05 + .012 * k, .390 - .078 * k, z + .0045, .22, vernice(tinta("#26262c"), 0), alt=.050 if t_ != "latte" else .058, ancora="s", gradi=-5)
    foglio_(1.15, -.230, .40, .30, 7, "#d8281e", z, materiale(tinta("#bfe2f4", 1.05), 0, .8, sporco=.03))
    q = lambda a: sposta(gira(a, 7), 1.15, -.230)                                                # il disegno del bambino
    pezzo(q([[(-.19, -.13), (.19, -.13), (.19, -.06), (-.19, -.06)]]), vernice(tinta("#5aa83a"), 0), z + .0045)
    pezzo(q([[(-.12, -.07), (.02, -.07), (.02, .03), (-.12, .03)]]), vernice(tinta("#f2c89a"), 0), z + .0052)
    pezzo(q([[(-.15, .03), (.05, .03), (-.05, .10)]]), vernice(tinta("#d8402a"), 0), z + .0059)
    pezzo(q(disco(.12, .05, .035)), vernice(tinta("#ffd83a"), 0), z + .0052)
    forma([rett(1.72, .150, .02)], carta, z, .004, .002, -.60, -.355)
    sotto("spesa di tutti i giorni", -.60, -.355, z + .0085, 1.54, vernice(tinta("#1c4a44"), 0), alt=.098)
    lampadine([(-1.42, -.355), (.22, -.355)], materiale(tinta("#2f9a4a"), 0, .2, sporco=0, lucido=1), z + .012, .030)
    for x in (-1.20, 1.20):
        forma(margine([[(x - .09, -.485), (x + .09, -.485), (x + .06, -.545), (x - .06, -.545)]], 0, .006), cromo, -.010, .040, .010)


# ---------------------------------------------------------------- Ugento
@insegna("ugento_the_phonogram_circolo")
def f():
    """Una musicassetta."""
    scena(tela=(3.2, 1.46))
    guscio = materiale((.030, .030, .034), 0, .42, (.040, .040, .045), (30, 30, 30), .16, .15, lucido=.2)
    forma([[(x, y + .08) for x, y in rett(2.36, 1.26, .06)]], guscio, 0, .05, .014)
    forma([[(-.82, -.545), (.82, -.545), (.74, -.30), (-.74, -.30)]], guscio, .05, .02, .008)
    for a in (-1, 1):
        for y in (-.47, .63):
            forma(disco(a * 1.10, y, .026), materiale((.5, .5, .52), 1, .3), .078, .003, .002)
        forma(disco(a * .52, -.43, .030), vernice((.004, .004, .004), 0), .098, .001, .0004)
    z = .078
    forma([[(x, y + .165) for x, y in rett(2.14, .93, .04)]], vernice(tinta("#f1e4c4"), .20), z, .002, .001)
    z += .0045
    for i, c in enumerate(("#c4351f", "#e8842a", "#f0bf3a", "#2f8f86")):
        pezzo([rett(2.14, .036, .001)], vernice(tinta(c), .12), z, y=.285 - .036 * i)
    testo("The Phonogram", RIGHTEOUS, 0, .465, z, 1.86, vernice(tinta("#2a1a14"), .05), "rilievo", .22)
    forma([[(x, y + .0) for x, y in rett(1.36, .30, .14)]], vernice((.012, .012, .014), .05), z, .004, .002)
    for s in (-1, 1):                                                                # le due bobine
        rocchetto = [cerchio(s * .43, 0, .115, n=40)[:-1]]
        forma(rocchetto, vernice(tinta("#f4efe4"), .05), z + .008, .006, .003)
        forma(disco(s * .43, 0, .062), vernice((.01, .01, .012), 0), z + .020, .001, .0004)
        for k in range(6):
            t = math.radians(60 * k)
            pezzo(gira([rett(.016, .030, .002)], -60 * k), vernice(tinta("#f4efe4"), .05), z + .0218, x=s * .43 + .050 * math.sin(t), y=.050 * math.cos(t))
    forma([rett(.30, .16, .01)], materiale(tinta("#6b4a34"), 0, .15, sporco=.05, lucido=.8), z + .008, .002, .001)
    testo("CIRCOLO", RIGHTEOUS, -.62, -.225, z, .56, vernice(tinta("#c4351f"), .05), alt=.085, spazio=.05)
    sotto("birre · panini", .56, -.225, z, .72, vernice(tinta("#2a1a14"), .05), alt=.085)


@insegna("ugento_il_viandante_stanco")
def f():
    """Due frecce di legno: la seconda ha ceduto."""
    scena(tela=(3.2, 1.5))
    r, ferro_ = random.Random(5), ferro((.05, .05, .055))

    def freccia(lunga, h, verso, gradi, x, y, col, col2, quota):
        p = [(-lunga / 2, h / 2), (lunga / 2 - h * .55, h / 2), (lunga / 2, 0), (lunga / 2 - h * .55, -h / 2), (-lunga / 2, -h / 2), (-lunga / 2 + .06, -h * .15), (-lunga / 2 + .02, h * .12)]
        p = [(a + r.uniform(-.012, .012), b + r.uniform(-.008, .008)) for a, b in p]
        forma(gira(margine([p], 0, .006), gradi, verso < 0), legno(col, col2, .35), quota, .03, .008, x, y)
        return quota + .0465
    crema, scuro_ = vernice(CREMA, .10), vernice(tinta("#3a1c0c"), .06)
    forma([rett(.13, 1.26, .01)], legno((.20, .10, .045), (.10, .045, .02), .35), -.03, .02, .006, -.92, .06)
    z = freccia(3.02, .50, 1, 1.5, .02, .40, (.30, .13, .05), (.14, .055, .022), 0)
    testo("Il Viandante", KAUSHAN, .02, .470, z, 2.16, crema, "rilievo", .30, gradi=1.5)
    sotto("cucina salentina", .02, .225, z, 1.10, crema, alt=.090, gradi=1.5)
    z = freccia(1.96, .40, 1, -13, .16, -.20, tinta("#d9a64e"), tinta("#a87428"), .01)
    testo("Stanco", KAUSHAN, .10, -.185, z, 1.18, scuro_, "rilievo", .29, gradi=-13)
    lampadine([(-.92, .52), (-.92, .28), (-.72, .02)], ferro_, .05, .020)
    fig("walking-boot", -1.24, -.28, .012, .46, vernice(tinta("#5a2f14"), .12), stile="gonfia", gradi=-6)
    tubi([[(-1.24, .0), (-1.20, .10), (-1.05, .14), (-.92, .12)]], vernice(tinta("#c9b48c"), .1), .05, .009)


@insegna("ugento_coffee_spid")
def f():
    """Un bolide degli anni Cinquanta, e al volante c'è la caffettiera."""
    scena(tela=(3.2, 1.46))
    rosso, nero, acciaio = materiale(tinta("#c81e1e"), 0, .15, tinta("#b01616"), (2, 2, 2), .05, lucido=1), materiale((.03, .03, .033), 0, .7, sporco=.12), materiale((.74, .74, .77), .7, .2, sporco=.03)
    corpo = curva([(-1.52, .060), (-1.34, .180), (-1.02, .225), (-.62, .240), (-.20, .235), (.40, .215), (.96, .160), (1.36, .050), (1.545, -.110), (1.44, -.255), (1.00, -.330), (-.90, -.330), (-1.32, -.240), (-1.50, -.080)])
    x0 = -.780
    forma([[(x0 - .125, .060), (x0 + .125, .060), (x0 + .100, .330), (x0 - .100, .330)]], acciaio, -.010, .040, .012)                              # la moka
    forma([rett(.225, .040, .012)], acciaio, .0, .040, .012, x0, .345)
    forma(margine([[(x0 - .100, .370), (x0 + .100, .370), (x0 + .150, .565), (x0 + .205, .590), (x0 + .120, .610), (x0 - .125, .610)]], 0, .010), acciaio, -.010, .040, .012)
    for k in (-.055, .010, .070):
        pezzo([[(x0 + k - .004, .375), (x0 + k + .004, .375), (x0 + k * 1.25 + .004, .605), (x0 + k * 1.25 - .004, .605)]], vernice((.32, .32, .35), 0), .0545)
    forma(margine([[(x0 - .125, .615), (x0 + .120, .615), (x0 + .020, .670), (x0 - .030, .670)]], 0, .008), acciaio, -.010, .040, .012)
    lampadine([(x0 - .005, .692)], nero, .02, .026)
    tubi([curva([(x0 - .120, .570), (x0 - .240, .555), (x0 - .235, .420), (x0 - .195, .370)], False)], nero, .02, .024)
    for d, m in ((-.055, nero), (.050, nero)):                                                                   # gli occhialoni
        forma(disco(x0 + d, .480, .052), m, .056, .010, .006)
        forma(disco(x0 + d, .480, .036), vernice(tinta("#a8dcf0"), 0), .0785, .002, .001)
    forma(margine([[(x0 + .290, .215), (x0 + .500, .215), (x0 + .360, .420), (x0 + .330, .420)]], 0, .01), materiale(tinta("#bfe4ee"), 0, .05, sporco=0, lucido=1), .0, .020, .008)
    forma(margine([corpo], 0, .010), rosso, .0, .060, .050)
    for x in (-1.02, .98):
        forma(disco(x, -.300, .235), nero, .070, .060, .025)
        forma(disco(x, -.300, .150), acciaio, .181, .004, .004)
        tubi([[(x + .030 * math.cos(k * math.pi / 8), -.300 + .030 * math.sin(k * math.pi / 8)), (x + .145 * math.cos(k * math.pi / 8 + .3), -.300 + .145 * math.sin(k * math.pi / 8 + .3))] for k in range(16)], vernice((.25, .25, .27), 0), .194, .0045)
        lampadine([(x, -.300)], acciaio, .195, .034)
    z, crema = .1615, vernice(tinta("#fff6e2", 1.15), .02)
    testo("COFFEE SPID", RACING, -.02, .060, z, 1.80, crema, "rilievo", .270)
    sotto("colazioni · centrifugati", -.02, -.205, z, 1.42, vernice(tinta("#ffd35c", 1.1), 0), alt=.092)
    tubi([[(-.50, -.405), (.44, -.405)]], acciaio, .06, .026)


@insegna("ugento_ai_vision")
def f():
    """La testa di un robot, col nome che scorre sulla visiera."""
    scena(tela=(3.2, 1.46))
    guscio, cromo, nero = materiale(tinta("#e8ecf0", 1.08), 0, .15, tinta("#d2d8e0"), (2, 2, 2), .05, lucido=1), materiale((.70, .71, .75), .7, .2, sporco=.04), materiale((.015, .02, .03), 0, .06, sporco=0, lucido=1)
    ciano = materiale(tinta("#3af0f0", 1.2), 0, .3, sporco=0, acceso=1.5)
    for s in (-1, 1):
        forma([rett(.130, .420, .05)], cromo, .0, .080, .025, s * 1.42, .060)
        forma([rett(.090, .240, .04)], materiale(tinta("#ff7a2a"), 0, .2, sporco=.02, lucido=1), .020, .070, .025, s * 1.525, .060)
        tubi([[(s * .72, .44), (s * .80, .630)]], cromo, .02, .020)
        lampadine([(s * .805, .655)], materiale(tinta("#ff5a2a"), 0, .2, sporco=0, acceso=1.5), .02, .050)
    testa = curva([(-1.32, .06), (-1.28, .32), (-1.04, .47), (-.5, .515), (0, .525), (.5, .515), (1.04, .47), (1.28, .32), (1.32, .06), (1.27, -.24), (1.02, -.42), (.5, -.50), (0, -.52), (-.5, -.50), (-1.02, -.42), (-1.27, -.24)])
    forma([testa], guscio, .0, .070, .060)
    z = .1905
    forma([[(x, y + .115) for x, y in rett(2.42, .500, .22)]], cromo, z, .010, .008)
    forma([[(x, y + .115) for x, y in rett(2.33, .420, .19)]], nero, z + .0265, .004, .002)
    testo("AI VISION", BUNGEE, 0, .115, z + .0350, 1.94, ciano, "dipinta", .290, .05)
    pezzo([rett(1.96, .008, .001)], materiale(tinta("#1a8a94"), 0, .4, sporco=0, acceso=.4), z + .0348, y=-.062)
    forma([[(x, y - .300) for x, y in rett(1.52, .175, .06)]], cromo, z, .006, .006)
    forma([[(x, y - .300) for x, y in rett(1.46, .125, .04)]], nero, z + .0185, .002, .001)
    sotto("elettronica · casa", 0, -.300, z + .0230, 1.28, vernice(tinta("#ffb04a", 1.2), 0), alt=.090)
    for x, y in ((-1.12, -.20), (1.12, -.20), (-.96, .415), (.96, .415)):
        forma(disco(x, y, .030), cromo, z - .002, .006, .004)


@insegna("ugento_la_lucertola")
def f():
    """La lucertola al sole sul muretto a secco."""
    scena(tela=(3.2, 1.46))
    sassi = [materiale(tinta(c), 0, .9, scuro(tinta(c), .84), (6, 6, 6), .12, .6) for c in ("#dccba0", "#cdb98a", "#e6d8b4", "#c4b48e")]
    r = random.Random(21)
    forma([rett(3.02, .52, .02)], materiale(tinta("#6a5838"), 0, .95, sporco=.10), .0, .020, .004, 0, -.285)
    for j, (y0, y1) in enumerate(((-.545, -.385), (-.380, -.215), (-.210, -.040))):             # i sassi, uno per uno
        x, k = -1.54, j
        while x < 1.50:
            w = r.uniform(.20, .38)
            w = 1.54 - x if x + w > 1.40 else w
            d = lambda q=.014: r.uniform(-q, q)
            p = [(x + .010, y0 + .010 + d()), (x + w * .5, y0 + .006 + d(.008)), (x + w - .010, y0 + .010 + d()), (x + w - .008 + d(.008), (y0 + y1) / 2), (x + w - .014, y1 - .008 + d()), (x + w * .5, y1 - .004 + d(.010)), (x + .012, y1 - .008 + d()), (x + .008 + d(.008), (y0 + y1) / 2)]
            forma(margine([p], -.006, .022), sassi[k % 4], .012 + r.uniform(0, .012), .030, .010)
            x, k = x + w, k + r.choice((1, 2, 3))
    verde, chiaro, nero = materiale(tinta("#5aa832"), 0, .35, tinta("#3f8a22"), (18, 18, 18), .03, .35, lucido=.5), vernice(tinta("#d8f08a", 1.1), 0), vernice((.02, .02, .02), 0)
    zl = .105
    for (x0, y0), ginocchio, piede in (((-.42, .20), (-.56, .36), (-.72, .24)), ((-.30, .10), (-.20, -.02), (-.36, -.10)), ((.52, .27), (.42, .44), (.26, .38)), ((.62, .16), (.78, .04), (.70, -.07))):
        tubi([curva([(x0, y0), ginocchio, piede], False)], verde, zl, .036, fine=.6)
        for g in (-40, 0, 40):
            a = math.atan2(piede[1] - ginocchio[1], piede[0] - ginocchio[0]) + math.radians(g)
            tubi([[piede, (piede[0] + .085 * math.cos(a), piede[1] + .085 * math.sin(a))]], verde, zl, .014, fine=.6)
    tubi([curva([(-.36, .165), (-.66, .10), (-.92, .16), (-1.14, .34), (-1.36, .40), (-1.50, .28), (-1.44, .14)], False)], verde, zl, .090, fine=.10)
    corpo = curva([(-.46, .15), (-.30, .265), (.0, .300), (.34, .330), (.62, .330), (.80, .400), (.98, .470), (1.16, .455), (1.30, .385), (1.335, .325), (1.22, .270), (1.02, .235), (.82, .195), (.60, .115), (.20, .060), (-.20, .060)])
    forma([corpo], verde, .060, .040, .040)
    z = .1805
    pezzo([striscia([(-.38, .185), (-.05, .215), (.30, .245), (.62, .260), (.86, .325), (1.04, .375)], .030)[0]], chiaro, z)
    for k in range(12):
        x = -.24 + .095 * k
        pezzo(disco(x, da_a(corpo, x)[1] - .050 - .012 * (k % 2), .017), materiale(tinta("#2a6418"), 0, .5, sporco=0), z)
    lampadine([(1.120, .385)], vernice(tinta("#ffd83a"), 0), z - .004, .034)
    lampadine([(1.128, .385)], nero, z + .018, .019)
    tubi([curva([(1.325, .325), (1.42, .335), (1.47, .385)], False), curva([(1.325, .325), (1.42, .335), (1.49, .305)], False)], vernice(tinta("#d8283a"), 0), .120, .009)
    testo("LA LUCERTOLA", LILITA, 0, -.225, .0790, 2.62, vernice(tinta("#8a2a14"), .02), "rilievo", .290, .03, contorno=(vernice(tinta("#fff8e6", 1.12), .02), .030))
    sotto("cucina di casa", 0, -.468, .0790, 1.20, vernice(tinta("#4a2010"), 0), alt=.095, contorno=(vernice(tinta("#fff8e6", 1.12), .02), .022))


# ---------------------------------------------------------------- Leuca
@insegna("leuca_de_finipus_terrae")
def f():
    """Mosaico di tessere, come il pavimento di una basilica: il faro e il mare."""
    scena(tela=(3.2, 1.08))
    forma([rett(3.12, 1.02, .015)], materiale((.80, .66, .43), 0, .85, (.66, .52, .32), (5, 5, 5), .3, .55), 0, .02, .006)
    forma([rett(3.02, .92, .004)], materiale(tinta("#a89a80"), 0, .9, sporco=.2), .0325, .001, .0005)

    def tinte(*esa):
        return [materiale(tinta(e), 0, .22, sporco=.06, lucido=.4) for e in esa]
    blu, avorio, mare, oro, cotto = tinte("#17376e", "#1f4585", "#122c5c"), tinte("#efe4c8", "#e4d5b0", "#f3ead4", "#dccba4"), tinte("#2f8aa8", "#4aa7bd", "#24708f"), tinte("#e0a52a", "#edbb4a", "#c98d1c"), tinte("#a5452c", "#b95a38")
    faro = [[(x - 1.14, y + .06) for x, y in a] for a in lettere(figura="lighthouse", larg=.62, alt=.72, allarga=0.)]
    sopra = [[(x + .34, y + .205) for x, y in a] for a in lettere(testo="DE FINIBUS", font=CINZEL, larg=1.98, alt=.27, spazio=.02, peso=900, allarga=.004)]
    parola = [[(x + .34, y - .13) for x, y in a] for a in lettere(testo="TERRAE", font=CINZEL, larg=1.40, alt=.27, spazio=.10, peso=900, allarga=.004)]
    onda = [[(-1.5 + .02 * k, -.335 + .026 * math.sin(k * .52)) for k in range(151)] + [(1.5, -.42), (-1.5, -.42)]]
    mosaico(2.98, .88, 0, .032, [(telaio(2.98, .88, .001, .041), cotto), (sopra, blu), (parola, blu), (onda, mare), (faro, blu), ([[(x + .34, y + .035) for x, y in rett(1.86, .021, .001)]], oro)], avorio)


@insegna("leuca_alta_marea_soubenir")
def f():
    """Il messaggio nella bottiglia."""
    scena(tela=(3.2, 1.1))
    su = [(-1.50, .30), (-1.44, .40), (-1.34, .43), (.62, .43), (.82, .38), (.98, .22), (1.08, .155), (1.38, .145)]
    bottiglia = margine([su + [(x, -y) for x, y in su[::-1]]], 0, .035)
    vetro = materiale(tinta("#3f9c8c"), .0, .06, tinta("#2f8274"), (1.2, 1.2, 1.2), .05, lucido=1)
    forma([rett(.30, .20, .03)], materiale(tinta("#c89a66"), 0, .85, tinta("#8f6438"), (24, 24, 24), .1, .5), .01, .03, .012, 1.44, 0)
    forma(bottiglia, vetro, 0, .05, .020)
    forma([rett(.075, .37, .03)], vetro, .01, .055, .015, 1.36, 0)
    z = .0905
    carta = materiale(tinta("#f1e0b4"), 0, .75, tinta("#dcc084"), (2.4, 2.4, 2.4), .28, .2)
    r = random.Random(4)
    bordo = [(-1.22 + 2.00 * k / 40, .285 + r.uniform(-.008, .008)) for k in range(41)] + [(.78 - 2.00 * k / 40, -.285 + r.uniform(-.008, .008)) for k in range(41)]
    forma([bordo], carta, z, .006, .003)
    for x in (-1.24, .80):
        tubi([[(x, -.30), (x, .30)]], carta, z + .02, .045)
    blu, z = vernice(tinta("#1d4f6b"), .04), z + .0125
    testo("Alta Marea", KAUSHAN, -.22, .075, z, 1.62, blu, "rilievo", .27)
    testo("SOUVENIR", JOSEFINO, -.22, -.115, z, 1.05, vernice(tinta("#c4532c"), .04), alt=.095, spazio=.16)
    sotto("idee regalo", -.22, -.215, z, .56, blu, alt=.062)
    riflesso = vernice(tinta("#d8f4ec", 1.2), 0)
    pezzo(striscia([(-1.36 + 1.9 * t / 20, .362 + .012 * math.sin(t / 20 * math.pi)) for t in range(21)], .036), riflesso, .0905)
    pezzo(striscia([(1.00 + .05 * t, .10 - .003 * t) for t in range(7)], .022), riflesso, .0905)


@insegna("leuca_capolinea")
def f():
    """La linea dell'autobus disegnata sul muro: l'ultima fermata è questa."""
    scena(tela=(3.2, 1.46))
    blu, rosso, bianco = materiale(tinta("#14406e"), 0, .3, tinta("#10345a"), (3, 3, 3), .08, lucido=.4), materiale(tinta("#d8301e"), 0, .3, tinta("#bc2412"), (3, 3, 3), .06, lucido=.4), vernice((1, 1, .98), .02)
    crema = vernice(tinta("#fff8e8", 1.15), .02)
    percorso = curva([(-1.58, -.330), (-1.20, -.330), (-.95, -.330), (-.70, -.230), (-.45, -.130), (-.20, -.130), (.60, -.130), (1.10, -.130), (1.25, -.130)], False)
    forma([[(-1.60, -.375), (-.930, -.375), (-.500, -.175), (1.26, -.175), (1.26, -.085), (-.520, -.085), (-.950, -.285), (-1.60, -.285)]], rosso, .0, .020, .006)
    fermate = (("Lecce", -1.36, -.330, .070), ("Maglie", -.985, -.330, .090), ("Tricase", -.200, -.130, .072), ("Gagliano", .420, -.130, .090))
    for nome, x, y, h in fermate:
        forma(disco(x, y, .062), bianco, .020, .012, .006)
        pezzo([cerchio(x, y, .066, n=40)[:-1], cerchio(x, y, .044, n=40)[:-1]], blu, .0452)
        testo(nome, POPPINS, x + (.02 if x > -1 else 0), y - (.128 if x > -.9 else .130), .002, .60, blu, alt=h, contorno=(crema, .022), grasso=.0014)
    forma(disco(1.27, -.130, .235), blu, .010, .020, .012)                                                                   # l'ultima
    forma(disco(1.27, -.130, .185), bianco, .056, .004, .002)
    forma(disco(1.27, -.130, .110), rosso, .064, .010, .008)
    testo("CAPOLINEA", ARCHIVO, 0, .330, .010, 2.86, blu, "scatola", .360, .02, contorno=(crema, .030))
    forma([rett(1.62, .165, .080)], blu, .0, .018, .006, .14, -.450)
    sotto("cucina di mare", .14, -.452, .0305, 1.30, crema, alt=.105)


@insegna("leuca_gmam")
def f():
    """Una bocca spalancata, col nome fra i denti."""
    scena(tela=(3.2, 1.46))
    labbra, buio = materiale(tinta("#d8242c"), 0, .14, tinta("#b8141e"), (2, 3, 2), 0, lucido=1), materiale(tinta("#3a0810"), 0, .8, tinta("#280408"), (3, 3, 3), 0)
    lingua, dente = materiale(tinta("#f07a86"), 0, .35, tinta("#e0606e"), (7, 7, 7), 0, .3, lucido=.4), materiale(tinta("#fffdf4", 1.1), 0, .15, tinta("#f2ecd8"), (3, 3, 3), 0, lucido=1)
    fuori = curva([(-1.55, .080), (-1.10, .420), (-.62, .620), (-.28, .665), (0, .600), (.28, .665), (.62, .620), (1.10, .420), (1.55, .080), (1.10, -.300), (.60, -.490), (0, -.530), (-.60, -.490), (-1.10, -.300)])
    dentro = curva([(-1.30, .080), (-.90, .330), (-.45, .455), (0, .445), (.45, .455), (.90, .330), (1.30, .080), (.90, -.190), (.45, -.330), (0, -.365), (-.45, -.330), (-.90, -.190)])
    forma([dentro], buio, -.010, .010, .004)
    ling = [curva([(-.85, -.330), (-.62, -.150), (-.28, -.105), (0, -.150), (.28, -.105), (.62, -.150), (.85, -.330), (0, -.480)])]
    forma(margine(ling, 0, .01), lingua, .010, .020, .020)
    for riga, s in (((11, .235, 1.18), 1), ((9, .150, .92), -1)):                                                       # i denti
        n, alto, mezza = riga
        for i in range(n):
            x = -mezza + 2 * mezza * (i + .5) / n
            w = 2 * mezza / n - .034
            y1 = (.500 - .235 * abs(x / 1.2)**2.4) if s > 0 else (-.400 + .150 * abs(x / 1.0)**2.4)
            forma(margine([[(x - w / 2, y1), (x + w / 2, y1), (x + w / 2, y1 - s * alto), (x - w / 2, y1 - s * alto)]], 0, .032), dente, .012, .020, .014)
    forma(margine([fuori], 0, .01) + margine([dentro], .020, .004), labbra, .030, .040, .040)
    for s in (-1, 1):
        pezzo([striscia([(s * (.16 + .055 * k), .585 + .020 * math.sin(k * .5) - .002 * k * k) for k in range(9)], .034)[0]], vernice((1, .86, .86), 0), .1505)
    giallo, bordo = vernice(tinta("#ffd23a", 1.1), .02), vernice(tinta("#3a0810"), 0)
    for i, (c, x, h, m) in enumerate(in_fila("GNAM", TITAN, 1.80, .420, .070)):
        lettera(c, TITAN, x, .055 + (.018 if i % 2 else -.014), .075 + .002 * i, h, giallo, "rilievo", gradi=(5, -4, 4, -5)[i], contorno=(bordo, .026))
    testo("cucina salentina", POPPINS, 0, -.440, .1505, 1.10, vernice(tinta("#fff4e4", 1.15), 0), alt=.085, spazio=.04, grasso=.0012)


@insegna("leuca_bruttosalento")
def f():
    """Una cartolina dal mare: piove."""
    scena(tela=(3.2, 1.46))
    carta, z = materiale(tinta("#fbf6ea", 1.1), 0, .7, sporco=.08), .0305
    y0, g = .055, -2.2
    m = lambda a: [[(x, y + y0) for x, y in q] for q in gira(a, g)]
    forma([[(x, y + y0 - .01) for x, y in q] for q in gira([rett(2.96, 1.06, .012)], 2.5)], carta, .0, .006, .002)
    forma(m([rett(3.00, 1.08, .012)]), carta, .012, .012, .003)
    pezzo(m([rett(2.88, .960, .004)]), materiale(tinta("#8a9aa6"), 0, .5, tinta("#6f808e"), (1.2, 2.4, 1), .04), z)
    pezzo(m([[(-1.44, -.10)] + [(-1.44 + 2.88 * k / 60, -.100 + .010 * math.sin(k * 1.1)) for k in range(61)] + [(1.44, -.48), (-1.44, -.48)]]), materiale(tinta("#4a7480"), 0, .3, tinta("#3a5f6c"), (2, 8, 2), .04), z + .0016)
    pezzo(m([curva([(-1.44, -.30), (-.8, -.27), (0, -.33), (.8, -.29), (1.44, -.35)], False) + [(1.44, -.48), (-1.44, -.48)]]), materiale(tinta("#c8b080"), 0, .8, tinta("#b0986a"), (5, 5, 5), .05), z + .0032)
    nuvola = lambda x, y, k: margine([cerchio(x + dx * k, y + dy * k, q * k, n=20)[:-1] for dx, dy, q in ((-.17, 0, .085), (-.06, .055, .110), (.07, .04, .095), (.17, -.005, .075))] + [[(x - .17 * k, y - .080 * k), (x + .17 * k, y - .080 * k), (x + .17 * k, y + .02 * k), (x - .17 * k, y + .02 * k)]], 0, .003, unione=True)
    for x, y, k, c in ((-1.02, .315, 1.15, "#5a6670"), (-.30, .360, .90, "#6a7680"), (.48, .330, 1.10, "#5a6670")):
        pezzo(m(nuvola(x, y, k)), vernice(tinta(c), .05), z + .0048)
    r = random.Random(17)
    goccia = vernice(tinta("#d8e8f0", 1.05), 0)
    for _ in range(46):
        x, y = r.uniform(-1.38, 1.02), r.uniform(-.44, .22)
        pezzo(m([[(x, y), (x + .008, y), (x - .012, y - .075), (x - .020, y - .075)]]), goccia, z + .0058)
    pezzo(m([striscia([(-1.26 - .02 * t + .012 * t * t, -.42 + .17 * t) for t in range(5)], .050)[0]]), vernice(tinta("#4a3420"), 0), z + .0066)      # la palma piegata dal vento
    for a in (10, -14, -40, 34, 60):
        pezzo(m(sposta(gira([curva([(0, 0), (.13, .035), (.28, -.030), (.13, -.008)])], a), -1.15, .262)), vernice(tinta("#3f6a3a"), 0), z + .0076 + .0009 * abs(a) / 20)
    testo("Saluti dal", KAUSHAN, -.30, .222 + y0, .0420, .92, vernice(tinta("#fff6e2", 1.12), .02), "rilievo", .180, contorno=(vernice(tinta("#3a2a3a"), 0), .016), gradi=g)
    rosso, crema = vernice(tinta("#d8402a"), .02), vernice(tinta("#fff2c8", 1.12), .02)
    testo("BRUTTOSALENTO", LILITA, .05, -.080 + y0, .0420, 2.62, rosso, "scatola", .330, .01, contorno=(crema, .030), gradi=g, piega=pancia(1.32, .22))
    sotto("cucina salentina", .02, -.412 + y0, .0420, 1.20, vernice(tinta("#3a2410"), 0), alt=.092, gradi=g)
    bollo = rett(.300, .330, .002)                                                             # il francobollo
    forma(m(sposta(margine([bollo], 0, .001, meno=[cerchio(x, y, .013, n=10)[:-1] for x, y in lungo(bollo, .042)]), 1.215, .275)), carta, .0370, .004, .001)
    pezzo(m(sposta([rett(.236, .266, .002)], 1.215, .275)), materiale(tinta("#2a8fa8"), 0, .5, sporco=.02), .0432)
    fig("lighthouse", 1.225, .280 + y0 - .045, .0450, .13, carta, alt=.215, gradi=g)
    for k, q in enumerate((.150, .118)):
        pezzo(m([a for a in (cerchio(1.00, .235, q, n=40)[:-1], cerchio(1.00, .235, q - .008, n=40)[:-1][::-1])]), vernice(tinta("#26262c"), 0), .0468)
    for k in range(3):
        pezzo(m([striscia([(.62 + .025 * t, .290 - .055 * k + .012 * math.sin(t * 1.1)) for t in range(11)], .010)[0]]), vernice(tinta("#26262c"), 0), .0468)


@insegna("leuca_la_gorgone")
def f():
    """La testa di Medusa coi bigodini: chi la guarda diventa di pietra, nome compreso."""
    scena(tela=(3.2, 1.46))
    pelle, verdi, nero = materiale(tinta("#a8d08a"), 0, .5, tinta("#94c078"), (4, 4, 4), .03), [materiale(tinta(c), 0, .3, tinta(c2), (14, 14, 14), .02, .3, lucido=.5) for c, c2 in (("#3f8f4a", "#2a6e36"), ("#2f7a6a", "#1f5e52"), ("#6aa83a", "#4f8a28"))], vernice((.02, .02, .02), 0)
    rosa, giallo = materiale(tinta("#f07aa8"), 0, .3, sporco=.02, lucido=.6), vernice(tinta("#ffe23a", 1.1), 0)
    cx, cy = -1.00, -.010
    forma([curva([(cx, cy + .400), (cx + .27, cy + .330), (cx + .385, cy + .08), (cx + .345, cy - .20), (cx + .20, cy - .26), (cx - .20, cy - .26), (cx - .345, cy - .20), (cx - .385, cy + .08), (cx - .27, cy + .330)])], verdi[1], .0, .050, .040)      # la cute, sotto i serpenti
    for k, a in enumerate((205, 178, 150, 122, 94, 66, 38, 10, -18)):                            # i serpenti
        s = 1 if k % 2 else -1
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = .24 + .02 * (k % 3) if a not in (150, 178, 205) else (.19 if a == 150 else .12)
        q = min(q, .17) if 60 < a < 130 else q
        pt = lambda t, d: (cx + (.30 + t) * ca * 1.02 - d * sa, cy + .03 + (.33 + t) * sa + d * ca)
        linea = curva([pt(-.10, 0), pt(q * .25, .055 * s), pt(q * .6, -.055 * s), pt(q * .95, .035 * s), pt(q * 1.12, .085 * s)], False)
        tubi([linea], verdi[k % 3], .040 + .009 * k, .052, fine=.72)
        x, y = linea[-1]
        d = math.degrees(math.atan2(linea[-1][1] - linea[-4][1], linea[-1][0] - linea[-4][0]))
        zt = .060 + .009 * k
        forma(sposta(gira([curva([(-.050, -.040), (.030, -.046), (.085, 0), (.030, .046), (-.050, .040)])], d), x, y), verdi[k % 3], zt, .020, .018)
        for w in (-1, 1):
            lampadine(sposta([[gira([[(.028, .024 * w)]], d)[0][0]]], x, y)[0], giallo, zt + .056, .013)
        tubi(sposta(gira([[(.09, 0), (.125, .0), (.15, .018)], [(.125, 0), (.15, -.018)]], d), x, y), vernice(tinta("#d8283a"), 0), zt + .025, .006)
        if k in (2, 4, 6):                                                                     # i bigodini
            bx, by = linea[len(linea) // 2]
            db = math.degrees(math.atan2(linea[len(linea) // 2 + 2][1] - by, linea[len(linea) // 2 + 2][0] - bx))
            forma(sposta(gira([rett(.100, .160, .02)], db), bx, by), rosa, .065 + .009 * k, .040, .020)
    forma([curva([(cx, cy + .335), (cx + .22, cy + .275), (cx + .305, cy + .06), (cx + .27, cy - .19), (cx + .12, cy - .385), (cx, cy - .425), (cx - .12, cy - .385), (cx - .27, cy - .19), (cx - .305, cy + .06), (cx - .22, cy + .275)])], pelle, .130, .040, .045)
    zt = .2605
    for s in (-1, 1):
        pezzo([curva([(cx + s * .035, cy + .045), (cx + s * .110, cy + .105), (cx + s * .205, cy + .060), (cx + s * .115, cy + .015)][::s])], vernice((1, 1, .96), 0), zt)
        pezzo(disco(cx + s * .115, cy + .058, .034), vernice(tinta("#3aa04a"), 0), zt + .0016)
        pezzo([curva([(cx + s * .115, cy + .090), (cx + s * .124, cy + .058), (cx + s * .115, cy + .026), (cx + s * .106, cy + .058)][::s])], nero, zt + .0032)
        tubi([curva([(cx + s * .040, cy + .115), (cx + s * .120, cy + .165), (cx + s * .225, cy + .135)], False)], verdi[1], zt, .014)
        lampadine([(cx + s * .310, cy - .12)], ottone(.03), .200, .036)
    tubi([curva([(cx - .020, cy - .02), (cx - .030, cy - .115), (cx + .025, cy - .120)], False)], materiale(tinta("#6f9a58"), 0, .5, sporco=0), zt, .008)
    forma([curva([(cx - .110, cy - .215), (cx - .035, cy - .185), (cx, cy - .200), (cx + .035, cy - .185), (cx + .110, cy - .215), (cx, cy - .275)])], materiale(tinta("#c8283a"), 0, .2, sporco=0, lucido=.8), zt, .004, .006)
    pietra_, ombra = materiale(tinta("#b8b2a4"), 0, .95, tinta("#948e80"), (8, 8, 8), .20, .7), vernice(tinta("#5a564e"), .05)
    testo("La", CINZEL, .02, .420, .002, .50, pietra_, "scatola", .240, .02, peso=900, contorno=(ombra, .016))
    testo("GORGONE", CINZEL, .565, .070, .002, 1.84, pietra_, "scatola", .330, .02, peso=900, contorno=(ombra, .016))
    forma([rett(1.92, .175, .02)], pietra_, .0, .050, .012, .54, -.300)
    sotto("taglio · colore · piega", .54, -.300, .0745, 1.66, vernice(tinta("#2f3a2a"), 0), alt=.095)


@insegna("leuca_federe")
def f():
    """Un cuscino gonfio, col nome ricamato."""
    scena(tela=(3.2, 1.40))
    tela_, riga, filo = materiale(tinta("#f4efe4", 1.12), 0, .95, tinta("#e4dccb"), (3, 3, 3), .06, .35), vernice(tinta("#9cc0dc"), .03), vernice(tinta("#c8485a"), 0)
    lato = [(1.365, .0), (1.41, .32), (1.485, .535), (1.36, .570), (1.02, .515), (.5, .478), (0, .468)]
    giro = lato + [(-x, y) for x, y in lato[:-1][::-1]] + [(-x, -y) for x, y in lato[1:]] + [(x, -y) for x, y in lato[1:-1][::-1]]
    corpo = curva([(x * .945, y * .87 + .01) for x, y in giro])
    forma([corpo], tela_, .0, .020, .085)
    orlo = margine([corpo], .083, .01)[0]
    tubi([orlo + [orlo[0]]], filo, .095, .016)
    z = .1905
    for x in (-1.18, -1.10, 1.10, 1.18):
        giu, su = da_a(corpo, x)
        pezzo([[(x - .013, giu + .01), (x + .013, giu + .01), (x + .013, su - .01), (x - .013, su - .01)]], riga, z)
    testo("Federe", PACIFICO, -.02, .085, z + .001, 1.62, filo, "rilievo", .430, .01)
    sotto("cucina salentina", 0, -.270, z, 1.40, vernice(tinta("#4a6a88"), 0), alt=.105)
    for x, y, g, q in ((1.30, .600, 35, 1.), (-1.05, .600, 150, .8)):                             # due piume che scappano
        forma(margine(sposta(gira([curva([(-.13 * q, 0), (-.02 * q, .050 * q), (.12 * q, .020 * q), (.145 * q, .0), (.05 * q, -.040 * q), (-.06 * q, -.030 * q)])], g), x, y), 0, .003), vernice((1, 1, 1), 0), .200, .004, .003)


# ---------------------------------------------------------------- Castro
@insegna("castro_ciurro")
def f():
    """Una cassetta del pesce, e qualcuno che cerca di uscirne."""
    scena(tela=(3.2, 1.1))
    asse = lambda: legno(tinta("#3f7fae"), tinta("#2c6592"), .30, scrosta=(tinta("#c9b48c"), .10))
    for y, h in ((.36, .20), (.015, .42), (-.33, .20)):
        forma([rett(3.02, h, .008)], asse(), 0, .03, .008, 0, y)
    for x in (-1.45, 1.45):
        forma([rett(.13, .94, .008)], legno(tinta("#2f6a96"), tinta("#22557c"), .30), .035, .03, .008, x, .015)
        for y in (.36, .11, -.08, -.33):
            forma(disco(x, y, .015), ferro((.12, .10, .08)), .080, .003, .003)
    bianco = vernice(BIANCO, .24)
    testo("CIURRO", ALFA, .36, .015, .0465, 1.86, bianco, "dipinta", .34, .05)
    sotto("pesce fresco", .30, .362, .0465, 1.25, bianco, alt=.095, spazio=.10)
    sotto("pescato del giorno", .30, -.328, .0465, 1.50, bianco, alt=.095, spazio=.10)
    arancio = materiale(tinta("#e8623c"), 0, .28, tinta("#d14c28"), (7, 7, 7), .04, .10, lucido=.7)
    fig("octopus", -1.03, .02, .050, .92, arancio, alt=.96, stile="gonfia", fondo=vernice(tinta("#a83418"), 0))


@insegna("castro_bucchero")
def f():
    """I cocci di un vaso antico rimessi insieme."""
    scena(tela=(3.2, 1.1))
    r, passo = random.Random(12), .352
    righe = [.44, .20, .04, -.12, -.28]
    tagli = [[-1.50 + r.uniform(-.05, .05) for _ in righe]] + [[(k - 4) * passo + r.uniform(-.045, .045) * (0 if abs(y - .08) < .15 else 1.3) for y in righe] for k in (2, 3, 5, 6)] + [[1.50 + r.uniform(-.06, .06) for _ in righe]]
    nero, cotto = materiale((.030, .026, .026), 0, .22, (.050, .042, .040), (3, 3, 3), .14, lucido=.7), vernice(tinta("#e07a3c"), .10)
    parole, gradi, su = ("BU", "C", "CH", "E", "RO"), (-1.6, 2.4, -1.2, 3.0, -2.0), (.0, .025, -.015, .02, -.01)
    i = 0
    for k, gruppo in enumerate(parole):
        a, b = tagli[k], tagli[k + 1]
        g = [(x + .009, y) for x, y in zip(a, righe)] + [(x - .009, y) for x, y in zip(b, righe)][::-1]
        cx = sum(x for x, _ in g) / len(g)
        sposta = lambda aa: [[(p + cx, q + .08 + su[k]) for p, q in c] for c in gira([[(p - cx, q - .08) for p, q in c] for c in aa], gradi[k])]
        forma(sposta(margine([g], 0, .008)), nero, 0, .035, .007)
        z = .0495
        for y0, y1 in ((.385, .365), (.350, .342), (-.205, -.225), (-.190, -.182)):       # le righe dipinte, che si interrompono a ogni coccio
            t = lambda c, y: c[0] + (c[1] - c[0]) * (.44 - y) / .24 if y > .2 else c[3] + (c[4] - c[3]) * (-.12 - y) / .16
            pezzo(sposta([[(t(a, y0) + .020, y0), (t(b, y0) - .020, y0), (t(b, y1) - .020, y1), (t(a, y1) + .020, y1)]]), cotto, z)
        for c in gruppo:
            m = sposta([[(p + (i - 3.5) * passo, q + .08) for p, q in v] for v in lettere(testo=c, font=CINZEL, larg=.29, alt=.31, spazio=0, peso=900, tondo=.001, allarga=.005)])
            pezzo(m, cotto, z)
            i += 1
    forma([[(p, q - .43) for p, q in rett(1.46, .17, .02)]], materiale(tinta("#d9925c"), 0, .8, tinta("#c47a44"), (4, 4, 4), .2, .3), 0, .018, .006)
    sotto("granite · gelati", 0, -.43, .0305, 1.15, vernice(tinta("#2a1612"), .02), alt=.098)


@insegna("castro_sottosuolo")
def f():
    """Lo spaccato della terra: sotto l'erba c'è qualcuno che apparecchia."""
    scena(tela=(3.2, 1.46))
    r = random.Random(23)
    onda = lambda x, a, b, c: a * math.sin(b * x + c) + .4 * a * math.sin(2.7 * b * x + 2 * c)
    xs = [-1.55 + 3.10 * k / 50 for k in range(51)]
    colori = (("#6a4222", "#4c2c12"), ("#b8482a", "#96341a"), ("#d8b27a", "#bf9458"), ("#8a7a68", "#6c5e4e"))
    confini = [.480, .330, -.255, -.420, -.545]
    linee = [[(x, y + onda(x, .022, 1.7 + .5 * i, i)) for x in xs] for i, y in enumerate(confini)]
    linee[4] = [(x, min(-.505, -.545 + .14 * max(0, abs(x) - 1.15) + r.uniform(0, .025))) for x in xs]
    for i, (a, b) in enumerate(colori):
        forma(margine([linee[i] + linee[i + 1][::-1]], .0025, .004), materiale(tinta(a), 0, .9, tinta(b), (9, 14, 9), .05, .9), .0 + .003 * i, .045, .006)
    erba = [materiale(tinta(a), 0, .7, tinta(b), (12, 12, 12), 0, .3) for a, b in (("#5f9f32", "#47831f"), ("#7ab845", "#5f9f32"))]
    for i in range(150):
        x = r.uniform(-1.53, 1.53)
        y = .470 + onda(x, .022, 1.7, 0)
        forma([[(x - .013, y - .02), (x + .013, y - .02), (x + r.uniform(-.035, .035), y + r.uniform(.05, .115))]], erba[i % 2], .020 + .0003 * i, .003, .001)
    for x, c in ((-1.16, "#f4f0e2"), (-.98, "#f4c832"), (1.20, "#d8302a")):
        tubi([[(x, .47), (x + .01, .600)]], erba[0], .06, .007)
        fiore(x + .01, .610, .055, vernice(tinta(c), 0), vernice(tinta("#e8a01c"), 0), .070, 7)
    z = .0655
    radice = materiale(tinta("#e2cfa4"), 0, .8, tinta("#c4ac78"), (9, 9, 9), 0, .4)
    for x, l in ((-1.36, .30), (1.40, .34)):
        for d in (-.09, .0, .10):
            tubi([curva([(x, .45), (x + d * .4, .45 - l * .5), (x + d, .45 - l)], False)], radice, .055, .010)
    osso = vernice(tinta("#f4ecd6", 1.1), .05)
    fig("knife-fork", 1.250, -.120, z, .250, osso, stile="rilievo", gradi=22)
    for q in (.100, .072, .044, .018):                                                          # una chiocciola di pietra
        tubi([cerchio(-1.270, -.110, q, q * .95, 30, 0, 330)], osso, z + .002, .013)
    for i in range(34):
        x, k = r.uniform(-1.4, 1.4), r.choice((2, 3))
        y = {2: -.340, 3: -.465}[k] + r.uniform(-.030, .030)
        if k == 3 or abs(x) > 1.05:
            forma(disco(x, y, r.uniform(.015, .036), r.uniform(.012, .024)), materiale(tinta(r.choice(("#efe2c4", "#9a8872", "#c8b698"))), 0, .7, sporco=.1), .050 + .0022 * (i % 5), .008, .010)
    crema = vernice(tinta("#fff2d2", 1.15), .02)
    testo("SOTTOSUOLO", ALFA, 0, .045, z, 2.12, crema, "rilievo", .330, .01, contorno=(vernice(tinta("#4c1a0a"), 0), .020))
    forma([rett(1.62, .165, .080)], vernice(tinta("#4c2c12"), .05), .062, .010, .005, 0, -.345)
    sotto("cucina salentina", 0, -.347, .0835, 1.36, crema, alt=.105)


@insegna("castro_slarghetto")
def f():
    """Una fisarmonica aperta al massimo."""
    scena(tela=(3.2, 1.46))
    rosso, avorio, nero, ott = materiale(tinta("#b01c28"), 0, .1, tinta("#8e1420"), (5, 5, 5), .02, lucido=1), materiale(tinta("#fff6e4", 1.1), 0, .2, sporco=.03, lucido=.8), materiale((.03, .03, .035), 0, .2, sporco=.02, lucido=1), ottone(.04)
    chiaro, buio = materiale(tinta("#f2dcb0", 1.05), 0, .6, sporco=.05), materiale(tinta("#c8a468"), 0, .7, sporco=.05)
    n, ang = 22, 27
    R0, R1, cy = 1.42, 2.32, -1.72                                                             # il mantice è un pezzo di ventaglio
    pt = lambda q, a: (q * math.sin(math.radians(a)), cy + q * math.cos(math.radians(a)))
    for k in range(n):
        a0, a1 = -ang + 2 * ang * k / n, -ang + 2 * ang * (k + 1) / n
        am = (a0 + a1) / 2
        for (b0, b1, m, dz) in ((a0, am, chiaro, 0), (am, a1, buio, .002)):
            forma(margine([[pt(R0 - .03, b0 + .10), pt(R0 - .055 if b0 == a0 else R0 - .03, b1 - .10), pt(R1 + (.028 if b0 == a0 else 0), b1 - .10), pt(R1 + (0 if b0 == a0 else .028), b0 + .10)]], 0, .006), m, .010 + dz, .040, .003)
    for s in (-1, 1):                                                                         # le due casse
        g = -s * (ang + 6.5)
        c0 = pt((R0 + R1) / 2, s * (ang + 5.2))
        q = lambda p: sposta(gira([p], g), *c0)
        forma(q([(x, y) for x, y in rett(.40, .94, .05)]), rosso, .0, .100, .025)
        forma(q([(x - s * .160, y) for x, y in rett(.040, .92, .008)]), ott, .010, .100, .012)
        z0 = .1505
        if s > 0:
            for k in range(9):
                forma(q([(x + .080, y - .372 + .093 * k) for x, y in rett(.190, .083, .010)]), avorio, z0, .012, .005)
            for k in (0, 1, 3, 4, 5, 7):
                forma(q([(x + .035, y - .3255 + .093 * k) for x, y in rett(.110, .050, .008)]), nero, z0 + .0225, .012, .004)
        else:
            for i in range(3):
                for j in range(8):
                    lampadine([q([(-.115 + .080 * i, -.360 + .103 * j)])[0][0]], avorio, z0 + .004, .022)
    crema, bruno = vernice(tinta("#fff6e2", 1.12), .02), vernice(tinta("#6a1018"), .02)
    piega = lambda x, y: ((1.90 + y) * math.sin(x / 1.90), (1.90 + y * 1.0) * math.cos(x / 1.90) - 1.90)
    testo("Slarghetto", LOBSTER, 0, .240, .064, 1.70, bruno, "rilievo", .400, .01, contorno=(crema, .034), piega=piega)
    testo("cucina salentina", POPPINS, 0, -.100, .064, 1.20, bruno, "dipinta", .095, .04, grasso=.0015, contorno=(crema, .022), piega=lambda x, y: ((1.55 + y) * math.sin(x / 1.55), (1.55 + y) * math.cos(x / 1.55) - 1.55))


@insegna("castro_oceano_vivo")
def f():
    """Una balena, con lo spruzzo."""
    scena(tela=(3.2, 1.1))
    blu, chiaro, buio, acqua = materiale(tinta("#2f5f96"), 0, .3, tinta("#244e80"), (3, 3, 3), .04, lucido=.6), materiale(tinta("#e4eef4", 1.08), 0, .4, sporco=.03), vernice(tinta("#10202e"), 0), materiale(tinta("#8fdcf4", 1.1), 0, .06, sporco=0, lucido=1)
    forma([curva([(-1.02, .02), (-1.24, .14), (-1.32, .30), (-1.52, .43), (-1.54, .27), (-1.42, .16), (-1.30, .10), (-1.16, .07), (-1.10, .22), (-.98, .37), (-.92, .23), (-1.00, .10), (-.94, -.02)])], blu, .0, .040, .025)
    corpo = curva([(-1.26, .09), (-1.02, .02), (-.70, .10), (-.30, .235), (.30, .300), (.90, .260), (1.30, .115), (1.46, -.10), (1.42, -.32), (1.18, -.465), (.60, -.500), (-.10, -.485), (-.64, -.36), (-1.00, -.14)])
    forma(margine([corpo], 0, .006), blu, .020, .060, .045)
    z = .1705
    sotto_ = [(x, max(da_a(corpo, x)[0] + .004, -.60)) for x in (-.86 + .109 * k for k in range(21))]
    pancia_ = [(1.32, -.245)] + [(x, -.245 - .02 * math.sin(3 * x)) for x in (1.10, .8, .5, .2, -.1, -.4)] + [(-.66, -.215)] + sotto_
    pezzo(margine([pancia_], 0, .004), chiaro, z)
    for k in range(4):                                                                        # le pieghe della pancia
        pezzo([striscia([(1.24 - .03 * k + (-1.62 + .16 * k) * t / 20, -.292 - .048 * k - .016 * math.sin(3 * (1.2 - 1.6 * t / 20))) for t in range(21)], .009)[0]], vernice(tinta("#a8bccb"), 0), z + .0016) if k != 1 and k != 2 else ()
    tubi([curva([(1.435, -.215), (1.24, -.215), (1.08, -.180), (1.00, -.120)], False)], buio, z, .010)
    lampadine([(1.08, -.020)], vernice((1, 1, .98), 0), z - .008, .040)
    lampadine([(1.090, -.020)], buio, z + .020, .022)
    crema = vernice(tinta("#ffffff", 1.1), .02)
    testo("Oceano Vivo", LOBSTER, .14, .010, z + .001, 1.64, crema, "rilievo", .320, .01)
    sotto("pesce fresco", .30, -.375, z + .0036, 1.14, vernice(tinta("#1c3f66"), 0), alt=.100, contorno=(chiaro, .016))
    for s in (-1, 1):                                                                         # lo spruzzo
        tubi([curva([(.62, .29), (.62 + s * .02, .41), (.62 + s * .13, .475), (.62 + s * .24, .40)], False)], acqua, .06, .034, fine=.45)
    for x, y, q in ((.36, .33, .024), (.89, .34, .026), (.95, .43, .018), (.29, .42, .016)):
        lampadine([(x, y)], acqua, .06, q)


# ---------------------------------------------------------------- Santa Maria al Bagno
@insegna("santamaria_dafni_senza_cloe")
def f():
    """Due cornici: una piena, l'altra vuota."""
    scena(tela=(3.2, 1.2))
    oro, crema = oro_dipinto(), vernice(CREMA, .05)
    piena, vuota = [cerchio(-.56, .02, .96, .50, 90)[:-1]], [cerchio(1.02, .02, .50, .50, 70)[:-1]]
    z = sagoma(piena, tinta("#1d4a34"), oro, oro, largo=.055, sporco=.18)
    fig("laurels", -.56, .06, z, 1.40, vernice(tinta("#4f8a5c"), .05), alt=.62)
    testo("Dafni", OLEO, -.56, .06, z + .001, 1.05, crema, "rilievo", .42)
    sotto("antipasti · primi · dolci", -.56, -.285, z, .98, vernice(tinta("#e9c46a"), .04), alt=.075)
    forma(vuota + margine(vuota, -.060), oro, .0, .042, .010)                          # quella di Cloe: solo la cornice e il chiodo
    forma(margine(vuota, -.075) + margine(vuota, -.088), oro, .0, .030, .006)
    lampadine([(1.02, .27)], ferro(), .02, .018)
    tubi([[(1.02, .27), (.80, .06)], [(1.02, .27), (1.24, .06)]], vernice(tinta("#8a6a3a"), 0), .02, .005)
    forma([[(p + 1.02, q - .015) for p, q in rett(.70, .24, .02)]], materiale(tinta("#efe0c0"), 0, .8, tinta("#dcc796"), (5, 5, 5), .25, .2), .01, .012, .004)
    testo("senza Cloe", PLAYBALL, 1.02, -.015, .0305, .60, vernice(tinta("#5a2416"), .03), alt=.15, grasso=.002)


@insegna("santamaria_il_porticciuolo")
def f():
    """La fiancata di un gozzo, coi gelati per passeggeri."""
    scena(tela=(3.2, 1.5))
    bordo = lambda x: .06 + .10 * (x / 1.45)**2 + (.17 * (x / 1.5)**3 if x > 0 else 0)
    chiglia = lambda x: -.52 + (.85 * ((x - .75) / .73)**2.4 if x > .75 else 0) + (.42 * ((-x - 1.12) / .30)**2 if x < -1.12 else 0)
    xs = [-1.42 + 2.90 * k / 70 for k in range(71)]
    legna = legno(tinta("#c98f4e"), tinta("#9a6430"), .15)
    for i, (x, q) in enumerate(((-.85, .0), (-.42, .05), (.02, .0), (.46, .05), (.90, .02))):
        fig("ice-cream-cone", x, .33 + q, .008, .40, vernice(tinta("#b9763a"), .04), alt=.60, cima=(vernice(tinta(("#e2708c", "#f4ead2", "#7fcfae", "#6b3a22", "#f0c23a")[i]), .03), .02), stile="rilievo")
    forma([[(x, bordo(x)) for x in xs] + [(x, min(bordo(x) - .01, chiglia(x))) for x in xs[::-1]]], materiale(tinta("#f3efe2", 1.1), 0, .35, tinta("#dcd6c4"), (1.1, 12, 4), .35, .12, scrosta=(tinta("#8fb7c4"), .10)), .035, .03, .008)
    z, blu, rosso = .0815, vernice(tinta("#1d4f8a"), .22), vernice(tinta("#b5342a"), .25)
    forma([[(x, bordo(x) + .02) for x in xs] + [(x, bordo(x) - .075) for x in xs[::-1]]], blu, .055, .03, .010)
    forma([[(x, max(-.445, chiglia(x) + .001)) for x in xs if chiglia(x) < -.445] + [(x, chiglia(x) + .004) for x in xs[::-1] if chiglia(x) < -.445]], rosso, z, .001, .0004)
    tubi([[(x, bordo(x) - .10) for x in xs[3:-3]]], legna, z, .008)
    testo("Il Porticciuolo", OLEO, -.06, -.165, z, 1.95, blu, "rilievo", .26)
    sotto("gelato artigianale", -.06, -.375, z, .95, blu, alt=.085)
    lampadine([(1.20, .09)], ottone(), z, .035)


@insegna("santamaria_friddo_misto")
def f():
    """La vaschetta di carta a righe, piena di fritto."""
    scena(tela=(3.2, 1.46))
    r = random.Random(14)
    dorato = [materiale(tinta(a), 0, .7, tinta(b), (16, 16, 16), 0, .9) for a, b in (("#e8a83c", "#c67c1c"), ("#f0bc58", "#d49230"))]
    for i in range(15):                                                                    # calamari, a mucchio
        x = -1.22 + 2.44 * i / 14
        y = .300 + .170 * (1 - (x / 1.3)**2) + r.uniform(-.075, .075)
        q = r.uniform(.105, .140)
        g = r.uniform(-35, 35)
        tubi([sposta(gira([cerchio(0, 0, q, q * .70, 30)], g), x, y)[0]], dorato[i % 2], .020 + .012 * (i % 4), .036)
    gambero = materiale(tinta("#f07a4a"), 0, .5, tinta("#d85a2c"), (9, 9, 9), 0, .5)
    for x, y, g, s in ((-.86, .430, 12, False), (.12, .490, -8, True), (.92, .410, -14, True)):
        fig("shrimp", x, y, .110, .40, gambero, stile="gonfia", gradi=g, specchio=s, fondo=vernice(tinta("#a83c18"), 0))
    for x, y, g in ((-.40, .47, 34), (.56, .48, -32)):
        pesciolino(x, y, .52, g, dorato[1], .080, None)
    limone = materiale(tinta("#ffe04a"), 0, .3, tinta("#f8cc20"), (6, 6, 6), 0, lucido=.6)
    forma([cerchio(1.24, .300, .185, .185, 40, 20, 200)], limone, .130, .030, .012)
    forma([cerchio(1.236, .302, .150, .150, 40, 20, 200)], vernice(tinta("#fff6bc"), 0), .185, .002, .001)
    vaschetta = [(-1.50, .260), (1.50, .260), (1.20, -.500), (-1.20, -.500)]
    carta, rosso = materiale(tinta("#fffaf0", 1.1), 0, .6, tinta("#f0e6d2"), (2, 2, 2), .08), materiale(tinta("#d8281e"), 0, .6, sporco=.06)
    forma(margine([vaschetta], 0, .012), carta, .150, .035, .012)
    z = .2100
    for i in range(13):                                                                    # le righe, che stringono verso il basso
        if i % 2 == 0:
            a0, a1 = -1.485 + 2.97 * i / 13, -1.485 + 2.97 * (i + 1) / 13
            pezzo([[(a0, .252), (a1, .252), (a1 * .800, -.492), (a0 * .800, -.492)]], rosso, z)
    denti = [(-1.52 + 3.04 * k / 38, .295 if k % 2 else .235) for k in range(39)]
    forma(margine([denti + [(1.48, .185), (-1.48, .185)]], 0, .006), carta, .206, .008, .003)
    fascia_ = margine([[(-1.36, .110), (1.36, .110), (1.225, -.235), (-1.225, -.235)]], 0, .02)
    forma(fascia_, carta, .2115, .004, .002)
    zz = .2200
    testo("FRITTO MISTO", LILITA, 0, -.060, zz, 2.26, rosso, "rilievo", .290, .01)
    forma([rett(2.06, .160, .078)], carta, .2115, .004, .002, 0, -.360)
    sotto("pizze · rustici · panzerotti", 0, -.362, zz, 1.80, vernice(tinta("#8c1a12"), 0), alt=.095)


@insegna("santamaria_ole_del_mar")
def f():
    """Il toro con la maschera da sub: olè, ma del mare."""
    scena(tela=(3.2, 1.46))
    manto, scuro_, corno, nero = materiale(tinta("#5a3020"), 0, .6, tinta("#48241a"), (4, 4, 4), .03, .25), materiale(tinta("#3a1c14"), 0, .6, sporco=.03), materiale(tinta("#f6e8c8", 1.08), 0, .3, tinta("#d8bc8a"), (3, 3, 3), .03, lucido=.5), vernice((.02, .02, .02), 0)
    tubi([curva([(-1.10, .22), (-1.32, .30), (-1.46, .16), (-1.50, -.08)], False)], manto, .03, .034, fine=.7)
    forma([curva([(-1.46, -.05), (-1.50, -.16), (-1.555, -.24), (-1.49, -.27), (-1.44, -.18)])], scuro_, .030, .030, .012)
    for x, y, x2, d in ((-.98, -.20, -1.16, 0), (-.66, -.22, -.52, 1), (.36, -.24, .26, 0), (.66, -.22, .88, 1)):      # le zampe al galoppo
        forma(margine([[(x - .11, y), (x + .11, y), (x2 + .055, -.46), (x2 - .055, -.46)]], 0, .015), scuro_ if d else manto, .06 * (1 - d), .040, .025)
        forma(margine([[(x2 - .060, -.450), (x2 + .060, -.450), (x2 + .080, -.535), (x2 - .070, -.535)]], 0, .008), nero, .010 + .06 * (1 - d), .040, .020)
    corpo = curva([(-1.14, .16), (-.96, .290), (-.40, .265), (.10, .300), (.48, .475), (.80, .500), (1.02, .360), (1.08, .08), (.92, -.20), (.50, -.330), (-.10, -.310), (-.70, -.300), (-1.04, -.22), (-1.18, -.02)])
    forma([corpo], manto, .050, .060, .050)
    for s, pts in ((1, [(1.30, .330), (1.46, .400), (1.535, .540), (1.50, .655)]), (-1, [(1.02, .360), (1.00, .500), (1.10, .610), (1.22, .655)])):
        tubi([curva(pts, False)], corno, .225, .052, fine=.18)
    forma([curva([(.98, .240), (.86, .330), (.74, .315), (.80, .220), (.95, .170)])], scuro_, .190, .020, .015)
    testa = curva([(1.00, .310), (1.16, .390), (1.33, .350), (1.40, .16), (1.42, -.06), (1.36, -.220), (1.20, -.255), (1.06, -.190), (1.00, .0), (.95, .16)])
    forma([testa], manto, .180, .040, .040)
    zt = .3005
    forma([curva([(1.03, -.115), (1.22, -.075), (1.40, -.110), (1.37, -.225), (1.20, -.262), (1.07, -.205)])], materiale(tinta("#d8a890"), 0, .5, sporco=.02), zt - .004, .012, .010)
    for x in (1.14, 1.29):
        pezzo(disco(x, -.150, .024, .018), nero, zt + .0285)
    tubi([cerchio(1.215, -.215, .055, .060, 24)], ottone(.03), zt + .030, .012)
    gomma, vetro = materiale(tinta("#f4b81c"), 0, .3, sporco=.02, lucido=.6), materiale(tinta("#8fdcf4", 1.1), 0, .04, sporco=0, lucido=1)
    forma([[(x + 1.200, y + .130) for x, y in rett(.460, .260, .09)]], gomma, zt - .004, .024, .010)
    forma([[(x + 1.200, y + .130) for x, y in rett(.385, .185, .065)]], vetro, zt + .0412, .002, .002)
    for s in (-1, 1):
        pezzo(disco(1.200 + s * .085, .130, .046, .054), vernice((1, 1, .98), 0), zt + .0475)
        pezzo(disco(1.215 + s * .085, .120, .024), nero, zt + .0490)
    z = .2105
    crema = vernice(tinta("#fff2d2", 1.12), .02)
    testo("OLÈ DEL MAR", LILITA, -.13, .045, z + .001, 1.78, crema, "rilievo", .310, .01)
    sotto("colazioni · aperitivi", -.16, -.195, z + .001, 1.42, vernice(tinta("#ffc46a", 1.1), 0), alt=.092)
    for x, y, q in ((-1.28, -.485, .070), (-1.42, -.465, .055), (-1.36, -.400, .050)):
        forma(disco(x, y, q), materiale(tinta("#dcc8a0"), 0, .9, sporco=.03), .0, .012, .018)


# ---------------------------------------------------------------- Torre San Giovanni
@insegna("torresangiovanni_maggiu")
def f():
    """Un pesce di legno dipinto, grande quanto la vetrina."""
    scena(tela=(3.2, 1.36))
    n = 48
    alto = lambda x: .50 * max(0., 1 - abs((x - .18) / 1.36)**2.3)**.62
    xs = [-1.10 + 2.638 * k / n for k in range(n + 1)]
    corpo = [(x, alto(x) + .055 if -1.05 > x else alto(x) + .02) for x in xs] + [(x, -alto(x) - .0) for x in xs[::-1]]
    coda = [(-.98, .10), (-1.16, .16), (-1.55, .50), (-1.42, .02), (-1.55, -.46), (-1.16, -.14), (-.98, -.08)]
    pinna = [(-.35, .44), (-.52, .66), (.02, .64), (.42, .50), (.40, .40)]
    pesce = margine([corpo, coda, pinna], 0, .02, True)
    blu, giallo, crema = tinta("#1d5fa8"), vernice(tinta("#ffd23a"), .08), vernice(CREMA, .08)
    z = sagoma(pesce, blu, sporco=.25, scrosta=(tinta("#c9b48c"), .10))
    riga = lambda x: -.16 + .06 * math.cos(x * 1.6)
    basso = [x for x in [-1.1 + .02 * k for k in range(131)] if riga(x) > -alto(x) + .030]
    pancia_ = [(x, riga(x)) for x in basso] + [(x, -alto(x) + .028) for x in basso[::-1]]
    pezzo([pancia_], vernice(tinta("#cfe4ea"), .18), z)
    for k in range(5):
        tubi([[(-1.44 + .09 * abs(t) + .02, (.085 * k - .17) * (1 - .5 * t)) for t in (0, .5, 1)]], crema, z, .006)
    tubi([[(.93 - .11 * math.cos(math.radians(a)), .02 + .33 * math.sin(math.radians(a))) for a in range(-75, 76, 10)]], crema, z, .010)      # la branchia
    forma(disco(1.20, .12, .075), crema, z, .004, .003)
    forma(disco(1.21, .12, .038), vernice(NERO, 0), z + .010, .003, .002)
    tubi([[(1.50, -.045), (1.38, -.085), (1.27, -.075)]], vernice(NERO, 0), z, .010)
    testo("Pescheria", OLEO, -.10, .335, z, .82, crema, alt=.17)
    testo("MAGGIU", RACING, -.12, .055, z, 1.72, giallo, "rilievo", .36, .02, contorno=(vernice(tinta("#0d2c57"), 0), .014))
    sotto("fritture · panini di mare", -.06, -.285, z, 1.42, vernice(tinta("#123a6b"), .04), alt=.10)


@insegna("torresangiovanni_dei_digiuni")
def f():
    """La lavagna del menù: finito tutto."""
    scena(tela=(3.2, 1.1))
    forma([rett(3.0, .92, .01)], materiale((.022, .027, .026), 0, .75, (.050, .058, .056), (1.6, 2.6, 2), .10, .10), 0, .02, .004)
    asse = legno(tinta("#b98a50"), tinta("#8a5c2c"), .25)
    for s in (-1, 1):
        forma([rett(3.12, .075, .01)], asse, .01, .03, .008, 0, s * .475)
        forma([rett(.075, 1.03, .01)], legno(tinta("#b98a50"), tinta("#8a5c2c"), .25), .014, .03, .008, s * 1.525, 0)
    z = .0285
    gesso, giallo, rosso = (materiale(tinta(c, 1.1), 0, .9, tinta(d), (26, 26, 26), 0) for c, d in (("#f2efe4", "#b9bab2"), ("#f6d36a", "#b99c48"), ("#f08a76", "#b2604f")))
    testo("Osteria", CAVEAT, -.52, .305, z, .74, giallo, alt=.18)
    testo("dei Digiuni", CAVEAT, -.52, .035, z, 1.72, gesso, alt=.36, grasso=.004)
    sotto("ciceri e tria · orecchiette", -.52, -.31, z, 1.50, gesso, CAVEAT, .125)
    tubi([[(-1.20 + 1.36 * t / 12, -.195 + .010 * math.sin(t * 1.7)) for t in range(13)]], giallo, z - .004, .008)
    tubi([[(.52, .36), (.51, -.36)]], gesso, z - .004, .006)
    for i, voce in enumerate(("primo", "secondo", "dolce")):                     # primo, secondo e dolce: cancellati
        y = .31 - .165 * i
        x0, x1 = testo(voce, CAVEAT, .66, y, z, .74, gesso, alt=.15, ancora="s")
        tubi([[(x0 - .04, y - .02), ((x0 + x1) / 2, y + .015), (x1 + .05, y + .01)]], rosso, z, .0065)
    testo("acqua", CAVEAT, .66, -.22, z, .62, giallo, alt=.14, ancora="s")
    tubi([[(1.24, -.215), (1.29, -.27), (1.40, -.13)]], giallo, z, .010)


@insegna("torresangiovanni_cucina_e_pesci")
def f():
    """Una scatoletta di sardine, col coperchio arrotolato a metà."""
    scena(tela=(3.2, 1.36))
    latta, azzurro = materiale((.74, .74, .76), .7, .24, (.66, .66, .69), (3, 3, 3), .06), materiale(tinta("#1f7fb0"), 0, .22, tinta("#186c98"), (2, 2, 2), .08, lucido=.7)
    forma([rett(3.10, 1.12, .26)], latta, .0, .060, .025, 0, .080)
    forma([rett(2.94, .96, .20)], materiale(tinta("#c99a2a"), 0, .10, tinta("#a87a18"), (2, 2, 2), 0, lucido=1), .111, .002, .001, 0, .080)                 # l'olio
    argento = [(materiale(tinta(a), .15, .18, tinta(b), (8, 3, 3), 0, .2, lucido=.8), vernice(tinta("#f0f4f4"), 0)) for a, b in (("#7f9fb4", "#567c96"), ("#8fb0b8", "#64909c"))]
    for i in range(5):                                                                    # le sardine, una accanto all'altra
        a, b = argento[i % 2]
        pesciolino(.905, .450 - .186 * i, 1.02, 2 if i % 2 else -2, a, .100 + .004 * (i % 2), b)
    coperchio = margine([[(-1.47, -.40), (.46, -.40), (.46, .56), (-1.47, .56)]], 0, .010)
    dentro = margine(coperchio, 0, .010, meno=[[(-1.60, .36), (-1.27, .60), (-1.27, .80), (-1.60, .80)], [(-1.60, -.20), (-1.27, -.44), (-1.27, -.60), (-1.60, -.60)]])
    forma(margine(dentro, 0, .06), azzurro, .165, .006, .004)
    for q, d in ((.075, .0), (.050, .035)):                                                     # il coperchio arrotolato e la chiavetta
        tubi([[(.500, -.415), (.500, .575)]], latta, .200 + d, q)
    tubi([[(.500, .56), (.500, .620)]], ferro(), .230, .014)
    tubi([cerchio(.500, .640, .052, .026, 24)], ferro(), .230, .011)
    z, crema, giallo = .1800, vernice(tinta("#fff8e6", 1.15), .02), vernice(tinta("#ffd04a", 1.1), .02)
    pezzo(margine(margine(dentro, 0, .06), -.040) + margine(margine(dentro, 0, .06), -.052), giallo, z)
    testo("Cucina", LOBSTER, -.500, .330, z, 1.16, crema, "rilievo", .300)
    testo("e Pesci", LOBSTER, -.500, .000, z, 1.26, crema, "rilievo", .330)
    sotto("crudi · fritture di mare", -.500, -.255, z, 1.44, giallo, alt=.090)


@insegna("torresangiovanni_no_me_gusta")
def f():
    """Un peperoncino di tre metri."""
    scena(tela=(3.2, 1.36))
    rosso, verde = materiale(tinta("#d4201a"), 0, .14, tinta("#b01210"), (2, 3, 2), .02, lucido=1), materiale(tinta("#4f8a2c"), 0, .4, tinta("#3a701e"), (6, 6, 6), .05, .15)
    corpo = curva([(-1.13, .19), (-1.02, .380), (-.60, .470), (.0, .430), (.55, .290), (1.00, .060), (1.30, -.200), (1.545, -.470), (1.20, -.330), (.80, -.300), (.30, -.310), (-.30, -.290), (-.80, -.180), (-1.06, .000)])
    tubi([curva([(-1.10, .19), (-1.30, .27), (-1.42, .42), (-1.49, .60)], False)], verde, .060, .045)
    forma(margine([corpo], 0, .010), rosso, .0, .060, .060)
    calice = curva([(-1.24, .235), (-1.16, .400), (-1.02, .440), (-.90, .400), (-.96, .310), (-.86, .230), (-.96, .150), (-.90, .040), (-1.02, -.010), (-1.14, .050)])
    forma(margine([calice], 0, .012), verde, .128, .020, .030)
    pezzo([striscia([(-.62, .400), (-.20, .405), (.20, .365), (.52, .275)], .042)[0]], vernice((1, .82, .78), 0), .1805)
    z, giallo = .1815, vernice(tinta("#ffe15a", 1.1), .02)
    curvo = lambda x, y: (x, y - .085 * (x + .35)**2 - .035 * x)
    testo("NO ME GUSTA", BUNGEE, .045, .085, z, 1.68, giallo, "rilievo", .300, .01, piega=curvo, contorno=(vernice(tinta("#6a0a08"), 0), .020))
    testo("cucina salentina", POPPINS, .090, -.180, z, 1.22, vernice(tinta("#fff4e2", 1.15), 0), alt=.095, spazio=.03, gradi=-3.5, grasso=.0012)


@insegna("torresangiovanni_talget_beach")
def f():
    """La freccia col nome, piantata nel centro del bersaglio."""
    scena(tela=(3.2, 1.46))
    rosso, bianco_, faggio = materiale(tinta("#d8281e"), 0, .5, tinta("#c01e16"), (3, 3, 3), .06), materiale(tinta("#fdf6e6", 1.1), 0, .5, tinta("#f0e4c8"), (3, 3, 3), .06), legno(tinta("#e8c08a"), tinta("#cf9c5c"), .08)
    cx, cy = .86, .080
    for k, q in enumerate((.625, .500, .375, .250, .125)):
        forma([cerchio(cx, cy, q, n=60)[:-1]], (rosso, bianco_)[k % 2], .0 + (.016 + .012 * k if k else 0), .008 if k else .020, .002)
    y0 = .080
    asta = [(-1.18, y0 - .165), (.52, y0 - .165), (.52, y0 + .165), (-1.18, y0 + .165)]
    forma(margine([asta], 0, .012), faggio, .080, .060, .020)
    forma(margine([[(.46, y0 - .300), (.96, y0), (.46, y0 + .300), (.54, y0)]], 0, .010), materiale((.66, .67, .71), .7, .25, sporco=.06), .100, .058, .015)
    blu = materiale(tinta("#1f8fb8"), 0, .5, sporco=.04)
    for s in (-1, 1):                                                                         # le penne
        for k in range(3):
            x = -1.24 + .150 * k
            forma(margine([[(x, y0 + s * .120), (x + .125, y0 + s * .120), (x - .040, y0 + s * .420), (x - .165, y0 + s * .420)][::s]], 0, .006), (blu, bianco_)[k % 2], .060, .020, .008)
    forma(margine([[(-1.36, y0 - .115), (-1.16, y0 - .165), (-1.16, y0 + .165), (-1.36, y0 + .115)]], 0, .01), materiale(tinta("#1f8fb8"), 0, .5, sporco=.04), .080, .068, .020)
    testo("TARGET BEACH", BUNGEE, -.33, y0, .1815, 1.58, vernice(tinta("#8a1c14"), .02), "rilievo", .220, .01)
    forma([rett(1.66, .180, .090)], rosso, .0, .024, .008, -.52, -.440)
    sotto("moda donna · uomo", -.52, -.440, .0405, 1.42, bianco_, alt=.100)


@insegna("torresangiovanni_u_purpidiellu")
def f():
    """Il polpo che abbraccia il suo nome."""
    scena(tela=(3.2, 1.1))
    viola, ventosa = materiale(tinta("#c8486a"), 0, .3, tinta("#a83258"), (6, 6, 6), .03, .25, lucido=.6), vernice(tinta("#ffd2d8", 1.1), 0)
    bracci = [[(-.36, .06), (-.72, .12), (-1.00, .30), (-1.26, .40), (-1.44, .28), (-1.34, .16), (-1.24, .24)], [(-.34, -.02), (-.80, .0), (-1.20, .08), (-1.50, -.06), (-1.46, -.28), (-1.32, -.24)],
              [(-.28, -.10), (-.66, -.34), (-1.04, -.42), (-1.36, -.46), (-1.50, -.36)], [(-.12, -.12), (-.30, -.40), (-.58, -.485), (-.84, -.46)]]
    for k, b in enumerate(bracci):
        for s in (-1, 1):
            linea = [(-s * x, y) for x, y in curva(b, False)]
            tubi([linea], viola, .040 + .012 * k, .092, fine=.18)
            for j in range(6, len(linea) - 6, 4):
                f_ = 1 - .82 * j / len(linea)
                forma(disco(linea[j][0], linea[j][1] - .030 * f_, .024 * f_ + .003), ventosa, .040 + .012 * k + .088 * f_, .003, .003)
    testa = curva([(-.44, -.10), (-.47, .12), (-.40, .32), (-.20, .435), (0, .455), (.20, .435), (.40, .32), (.47, .14), (.44, -.10), (.20, -.20), (-.20, -.20)])
    forma([testa], viola, .070, .050, .050)
    z = .2205
    for s in (-1, 1):
        lampadine([(s * .165, .225)], vernice((1, 1, .97), 0), z - .010, .085)
        lampadine([(s * .150, .215)], vernice((.02, .02, .02), 0), z + .052, .040)
        forma(disco(s * .300, .110, .050, .034), materiale(tinta("#f07a90"), 0, .5, sporco=0), z - .003, .002, .002)
    tubi([curva([(-.055, .122), (0, .097), (.055, .122)], False)], vernice(tinta("#5a1428"), 0), z, .010)
    crema, buio = vernice(tinta("#fff6e2", 1.14), .02), vernice(tinta("#3a1030"), .02)
    testo("U Purpitiellu", LOBSTER, 0, -.110, z + .002, 2.60, crema, "rilievo", .380, .01, contorno=(buio, .034))
    forma([rett(1.44, .150, .075)], buio, .200, .014, .006, 0, -.440)
    sotto("cucina salentina", 0, -.440, .2268, 1.24, crema, alt=.090)


# ---------------------------------------------------------------- Corigliano
@insegna("corigliano_koriandolo")
def f():
    """Lettere sole sul muro, e una manciata di coriandoli."""
    scena(tela=(3.2, 1.2))
    colori = [materiale(tinta(c), 0, .28, scuro(tinta(c), .85), (3, 3, 3), .14, lucido=.4) for c in ("#d83a2c", "#f0a81e", "#2f8f55", "#2a62b8", "#8a3f9a", "#e2708c")]
    r = random.Random(11)
    for i in range(60):
        x, y = r.uniform(-1.55, 1.55), r.choice((-1, 1)) * r.uniform(.30, .57)
        if y > -.24 or abs(x) > .98:
            forma(disco(x, y, r.uniform(.018, .030)), colori[i % 6], 0, .004, .002)
    for i, c in enumerate("KÒRIANDOLO"):
        q = (0, .01, .03, 0, -.02, .02, 0, .03, -.01, .02)[i]
        testo(c, LILITA, -1.385 + .308 * i, .10 + q + (.045 if i == 1 else 0), 0, .275, colori[i % 6], "scatola", .46 if i == 1 else .37, gradi=(-7, 5, -4, 8, -5)[i % 5])
    forma([rett(1.86, .20, .09)], vernice(tinta("#225c63"), .12), 0, .016, .005, 0, -.33)
    sotto("antipasti · primi · dolci", 0, -.33, .027, 1.55, vernice(CREMA, .05), alt=.105)


@insegna("corigliano_mieru_miu")
def f():
    """Il fondo di una botte e una doga di traverso."""
    scena(tela=(3.2, 1.38))
    R = .64
    for i in range(8):
        a, b, col = -R + i * R / 4 + .004, -R + (i + 1) * R / 4 - .004, i % 3 * .03
        q = [(a + (b - a) * k / 8, math.sqrt(max(0, R * R - (a + (b - a) * k / 8)**2))) for k in range(9)]
        forma(margine([[(y, x) for x, y in q] + [(-y, x) for x, y in q[::-1]]], -.002, .007), legno((.40 + col, .21 + col * .6, .085), (.22, .10, .04), .3), .002 * (i % 2), .03, .006)
    ferro_ = ferro((.05, .05, .055))
    forma([cerchio(0, 0, R + .035, n=72)[:-1], cerchio(0, 0, R - .030, n=72)[:-1]], ferro_, 0, .055, .006)
    lampadine([(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(20, 380, 40) if abs(math.sin(math.radians(a))) > .45], ferro_, .066, .016)
    fig("grapes", 0, .425, .047, .30, vernice(tinta("#6e1f45"), .06), alt=.30, cima=(vernice(tinta("#4f7a35"), .06), .18), stile="rilievo")
    m = legno((.16, .028, .035), (.075, .012, .018), .25, lucido=.2)
    forma([[(x / 20 * 1.55, .245 - .035 * (x / 20)**2 + .006 * math.sin(x)) for x in range(-20, 21)] + [(x / 20 * 1.55, -.245 + .035 * (x / 20)**2 + .006 * math.sin(x * 1.3)) for x in range(20, -21, -1)]], m, .065, .03, .008)
    for s in (-1, 1):
        lampadine([(s * 1.44, .12), (s * 1.44, -.12)], ferro_, .108, .017)
    testo("Mieru Miu", LOBSTER, 0, .0, .1115, 2.40, vernice(CREMA, .08), "rilievo", .36)
    sotto("vini · taglieri", 0, -.385, .047, .78, vernice(CREMA, .08), alt=.115)


@insegna("corigliano_l_accendino_bandiera")
def f():
    """L'accendino aperto e acceso."""
    bandiera(.86, 1.04)
    acciaio = materiale((.60, .61, .63), 1, .26, (.45, .46, .49), (3, 9, 3), .12)
    blu, fuoco, giallo = vernice(tinta("#17305e"), .06), materiale(tinta("#ff7a1c"), 0, .3, tinta("#ff5a10"), (4, 4, 4), 0, acceso=.8), materiale(tinta("#ffd84a"), 0, .3, sporco=0, acceso=1.)
    x = .125
    forma([rett(.54, .44, .045)], acciaio, 0, .04, .014, x, -.265)                # il corpo, col nome
    forma([rett(.22, .13, .01)], materiale((.30, .31, .33), 1, .4, sporco=.1), 0, .03, .006, x + .02, .005)
    for k in range(3):
        for j in range(2):
            forma(disco(x - .04 + .060 * k, -.012 + .048 * j, .012), vernice(NERO, 0), .040, .001, .0004)
    forma(gira([rett(.50, .165, .045)], 101), acciaio, 0, .04, .014, x - .398, .235)      # il coperchio aperto, sul suo perno
    lampadine([(x - .295, -.020)], acciaio, .03, .026)
    fiamma = [(0, 0), (.085, .05), (.105, .13), (.060, .21), (.030, .31), (-.02, .24), (-.075, .17), (-.085, .07)]
    for k, m, q, y in ((1.15, fuoco, .012, .075), (.62, giallo, .046, .092)):
        forma(margine([[(k * a, k * b) for a, b in fiamma]], 0, .012 * k), m, q, .02 if q < .02 else .004, .010 if q < .02 else .003, x + .02, y)
    z = .0685
    testo("L'Accendino", KAUSHAN, x, -.215, z, .50, blu, alt=.15, grasso=.002)
    testo("sali e tabacchi", POPPINS, x, -.385, z, .43, blu, alt=.052, spazio=.03, grasso=.001)


@insegna("corigliano_promemoria_food")
def f():
    """Foglietti attaccati al muro, e la spesa già spuntata."""
    scena(tela=(3.2, 1.50))
    r = random.Random(31)
    nero, rosso = vernice(tinta("#23232b"), 0), materiale(tinta("#d8281e"), 0, .15, sporco=0, lucido=1)
    fogli = (("Pro", "#ffe14a", -1.165, .335, 4), ("me", "#ff9ec0", -.400, .375, -3), ("mo", "#a6e36a", .375, .340, 3), ("ria", "#8fd4f4", 1.150, .365, -4))
    for i, (t, c, x, y, g) in enumerate(fogli):
        forma(sposta(gira([[(-.385, -.345), (.355, -.345), (.385, -.310), (.385, .345), (-.385, .345)]], g), x, y), materiale(tinta(c), 0, .75, tinta(c, 1.12), (1.5, 1.5, 1.5), .05), .004 + .007 * i, .003, .001)
        testo(t, CAVEAT, x - .010, y - .025, .0125 + .007 * i, .60, nero, alt=.420, gradi=g, grasso=.006)
        lampadine([(x + .010, y + .275)], rosso, .025 + .007 * i, .038)
    riga = materiale(tinta("#fdfaf0", 1.1), 0, .8, tinta("#efe9d6"), (3, 3, 3), .06)
    strappo = [(-1.40 + 2.80 * k / 56, -.500 + r.uniform(-.014, .014)) for k in range(57)]
    forma(gira([strappo + [(1.40, .010), (-1.40, .010)]], 1.2), riga, .030, .003, .001)
    z = .0355
    for k in range(5):
        pezzo(gira([sposta([rett(2.72, .005, .001)], 0, -.080 - .088 * k)[0]], 1.2), vernice(tinta("#9cc4e4"), 0), z)
    testo("Food", CAVEAT, -.98, -.255, z + .0004, .66, vernice(tinta("#d8281e"), 0), alt=.330, gradi=1.2, grasso=.006)
    for k, voce in enumerate(("ciceri e tria", "orecchiette")):
        y = -.135 - .225 * k
        pezzo(sposta(telaio(.110, .110, .012, .012), -.440, y), nero, z)
        pezzo([striscia([(-.485, y + .010), (-.445, y - .035), (-.350, y + .095)], .034)[0]], vernice(tinta("#1f8a3c"), 0), z + .0018)
        testo(voce, CAVEAT, -.310, y, z + .0004, 1.40, nero, alt=.165, ancora="s", grasso=.003)


@insegna("corigliano_coccole_a_righe")
def f():
    """Una maglia a righe, con le braccia aperte."""
    scena(tela=(3.2, 1.36))
    lana, blu = materiale(tinta("#fbf4e4", 1.1), 0, .95, tinta("#efe4cc"), (60, 26, 30), .04, .5), materiale(tinta("#1f3f74"), 0, .95, tinta("#193362"), (60, 26, 30), .03, .5)
    busto = [(-.80, .50), (-.34, .620), (-.18, .555), (0, .535), (.18, .555), (.34, .620), (.80, .50), (.92, .16), (.92, -.500), (-.92, -.500), (-.92, .16)]
    manica = lambda s: [(s * .60, .400), (s * .80, .500), (s * 1.02, .455), (s * 1.50, .205), (s * 1.565, .020), (s * 1.450, -.060), (s * .90, .080)]
    tutto = margine([busto, manica(-1), manica(1)], 0, .025, unione=True)
    forma(tutto, lana, .0, .020, .018)
    z = .0565
    for y in (.395, .230):                                                                 # le righe: sul busto dritte, sulle maniche di traverso
        pezzo([rett(1.826, .074, .001)], blu, z, y=y)
    for s in (-1, 1):
        for k in range(4):
            x = 1.010 + .130 * k
            a, b = (s * x, .478 - .565 * (x - 1.02) * 1.0 - .018), (s * (x - .055), .072 - .245 * (x - .92) + .016)
            pezzo([[(a[0] - s * .030, a[1] + .012), (a[0] + s * .030, a[1] - .020), (b[0] + s * .030, b[1] - .008), (b[0] - s * .030, b[1] + .006)]], blu, z)
        forma(margine([[(s * 1.488, .218), (s * 1.570, .012), (s * 1.452, -.066), (s * 1.375, .000)]], 0, .012), blu, .010, .040, .012)
    forma([rett(1.80, .075, .020)], blu, .008, .040, .014, 0, -.470)
    tubi([curva([(-.335, .605), (-.18, .545), (0, .525), (.18, .545), (.335, .605)], False)], blu, .050, .028)
    rosso, crema = vernice(tinta("#c4242c"), .02), vernice(tinta("#fffaf0", 1.15), 0)
    testo("Coccole", PACIFICO, 0, .190, z + .003, 1.55, rosso, "rilievo", .400, contorno=(crema, .030))
    testo("a righe", OLEO, .02, -.140, z + .006, 1.15, rosso, "rilievo", .250, contorno=(crema, .026))
    sotto("moda donna · uomo", 0, -.352, z + .009, 1.45, blu, alt=.100)


@insegna("corigliano_il_fossato")
def f():
    """Nel fossato del castello c'è il coccodrillo."""
    scena(tela=(3.2, 1.36))
    verde, ventre, scuro_, bianco_ = materiale(tinta("#4f9a3a"), 0, .5, tinta("#3c7f2c"), (7, 7, 7), .05, .4, lucido=.2), materiale(tinta("#cfe08a"), 0, .6, sporco=.03), materiale(tinta("#2f6a24"), 0, .5, sporco=.04), vernice(tinta("#fffdf2", 1.1), 0)
    schiena = curva([(-1.54, -.18), (-1.30, .02), (-1.00, .20), (-.55, .325), (.05, .340), (.55, .300), (.76, .330), (.88, .380), (1.02, .345), (1.10, .250), (1.32, .225), (1.46, .270), (1.535, .200), (1.50, .120)], False)
    sopra = schiena + curva([(1.50, .120), (1.20, .075), (.96, .020), (.86, -.06)], False)[1:] + [(.80, -.42), (-1.10, -.42), (-1.40, -.36)]
    for k in range(13):                                                                       # la cresta
        x = -1.28 + .148 * k
        su = da_a(sopra, x)[1]
        h = .075 + .035 * math.sin(math.pi * k / 12)
        forma(margine([[(x - .062, su - .030), (x + .062, su - .030), (x + .015, su + h)]], 0, .008), scuro_, .020, .040, .010)
    bocca = curva([(.80, .02), (1.10, .085), (1.44, .120), (1.43, .02), (1.20, -.12), (.90, -.18)])
    forma(margine([bocca], 0, .01), vernice(tinta("#a82838"), 0), .010, .030, .010)
    mento = curva([(.70, -.06), (.92, -.095), (1.18, -.120), (1.42, -.080), (1.485, -.130), (1.40, -.220), (1.10, -.310), (.70, -.40)])
    forma(margine([mento], 0, .008), verde, .020, .050, .030)
    for k in range(6):
        x = 1.00 + .082 * k
        forma(margine([[(x - .030, .055 + .13 * (x - 1.0)), (x + .030, .062 + .13 * (x - 1.0)), (x, -.030 + .13 * (x - 1.0))]], 0, .004), bianco_, .100, .012, .006)
        forma(margine([[(x - .040, -.118 + .02 * k * .4), (x + .012, -.118 + .02 * k * .4), (x - .014, -.045 + .02 * k * .4)][::-1]], 0, .004), bianco_, .100, .012, .006)
    forma(margine([sopra], 0, .008), verde, .040, .060, .035)
    z = .1705
    lampadine([(.900, .345)], bianco_, z - .010, .062)
    lampadine([(.918, .340)], vernice((.02, .02, .02), 0), z + .040, .026)
    forma([curva([(.80, .37), (.88, .435), (1.00, .400), (.98, .375), (.88, .390)])], scuro_, z + .020, .014, .010)
    pezzo(disco(1.445, .225, .020, .014), scuro_, z)
    crema, buio = vernice(tinta("#fffbe6", 1.12), .02), vernice(tinta("#1c3f14"), .02)
    testo("IL FOSSATO", LILITA, -.215, .050, z + .001, 1.76, crema, "rilievo", .310, .02, contorno=(buio, .020))
    acqua = materiale(tinta("#2a7f9a"), 0, .08, tinta("#1c6480"), (3, 3, 3), .02, lucido=1)
    for d, dz, y in ((0, .060, -.215), (.9, .110, -.300)):
        onda = lambda x: y + .026 * math.sin(x * 8 + d * 2)
        forma(margine([[(-1.54 + 3.08 * k / 90, onda(-1.54 + 3.08 * k / 90)) for k in range(91)] + [(1.54, -.545), (-1.54, -.545)]], 0, .006), acqua, dz, .060, .010)
    sotto("caffè in ghiaccio · panini", 0, -.435, .1915, 1.86, vernice(tinta("#e8fbff", 1.1), 0), alt=.105)


@insegna("corigliano_kili_cafe")
def f():
    """Un sacco di caffè rovesciato."""
    scena(tela=(3.2, 1.40))
    juta, orlo, bruno, buio = materiale(tinta("#d2a868"), 0, .95, tinta("#b88a4a"), (60, 60, 60), .12, .6), materiale(tinta("#b88844"), 0, .95, sporco=.10), materiale(tinta("#6a3818"), 0, .3, tinta("#54280e"), (9, 9, 9), 0, lucido=.6), vernice(tinta("#2a1206"), 0)
    r = random.Random(14)
    corpo = curva([(-1.44, .30), (-1.20, .43), (-.60, .50), (.10, .48), (.62, .43), (.90, .47), (.98, .33), (.92, .05), (.98, -.24), (.90, -.40), (.50, -.45), (-.20, -.50), (-.90, -.49), (-1.36, -.42), (-1.50, -.08)])
    for x, y, g in ((-1.42, .36, 150), (-1.44, -.40, 210)):                                    # le orecchie del sacco
        forma(margine(sposta(gira([curva([(-.06, -.07), (.10, -.075), (.16, 0), (.10, .075), (-.06, .07)])], g), x, y), 0, .006), juta, .010, .040, .025)
    forma([curva([(.84, .43), (1.02, .30), (1.10, .02), (1.04, -.26), (.86, -.42), (.78, -.10), (.78, .20)])], buio, .0, .040, .010)
    forma([corpo], juta, .0, .080, .060)
    tubi([curva([(.92, .455), (1.00, .32), (.945, .05), (1.00, -.24), (.92, -.395)], False)], orlo, .120, .042)
    z = .2005
    testo("KILI CAFÈ", RYE, -.27, .070, z + .001, 2.06, vernice(tinta("#4a1f0a"), .10), "dipinta", .400, .03, grasso=.004)
    for y in (.335, -.200):
        pezzo([rett(1.96, .014, .002)], vernice(tinta("#4a1f0a"), .10), z, x=-.27, y=y)
    sotto("caffè · cornetti · pasticciotti", -.27, -.310, z, 1.80, vernice(tinta("#4a1f0a"), 0), alt=.094)
    posti = []
    for strato, (y, x0, x1, n) in enumerate(((-.485, .80, 1.50, 9), (-.420, .86, 1.44, 7), (-.350, .92, 1.36, 6), (-.275, .96, 1.28, 4), (-.190, .98, 1.20, 3), (-.10, 1.00, 1.12, 2))):
        for k in range(n):
            posti.append((x0 + (x1 - x0) * k / max(1, n - 1) + r.uniform(-.015, .015), y + r.uniform(-.012, .012), .15 + .012 * strato + .011 * (k % 3)))
    for x, y, zz in posti:
        chicco(x, y, .062, r.uniform(0, 180), bruno, buio, zz)
    for x, y in ((-1.36, -.500), (.30, -.505), (-.42, -.515)):
        chicco(x, y, .056, r.uniform(0, 180), bruno, buio, .19)


# ---------------------------------------------------------------- Soleto
@insegna("soleto_luc")
def f():
    """Un paio di occhiali larghi tre metri: da una lente si vede sfocato, dall'altra bene."""
    scena(tela=(3.2, 1.26))
    nero, vetro = materiale((.014, .014, .016), 0, .15, sporco=.04, lucido=1), materiale(tinta("#f4f7f5", 1.1), 0, .12, tinta("#dfe8ea"), (1, 1, 1), .06, acceso=.35, lucido=1)
    lente = [(1.0 * .62 * math.copysign(abs(math.cos(math.radians(a)))**.70, math.cos(math.radians(a))), .46 * math.copysign(abs(math.sin(math.radians(a)))**.74, math.sin(math.radians(a)))) for a in range(0, 360, 5)]
    for s in (-1, 1):
        a = [[(p + s * .78, q + .06) for p, q in lente]]
        forma(margine(a, -.05), vetro, 0, .02, .004)
        forma(margine(a, .045) + margine(a, -.055), nero, .01, .05, .014)
        forma([rett(.18, .11, .02)], nero, .01, .04, .012, s * 1.48, .27)
    tubi([[(.17 * math.cos(math.radians(a)), .10 + .13 * math.sin(math.radians(a))) for a in range(0, 181, 12)]], nero, .045, .042)
    z = .0285
    grigi = [vernice(tinta(c), 0) for c in ("#dfe3e4", "#c6cccf", "#a9b1b6", "#8b959b")]
    for k, g in enumerate(grigi):                                                 # a sinistra: sfocato
        testo("LUC", COMFORTAA, -.78, .10, z + .0008 * k, .74, g, alt=.25, spazio=.08, grasso=.034 - .012 * k)
    testo("LUC", COMFORTAA, .78, .10, z, .80, vernice((.012, .012, .014), 0), "rilievo", .27, .08)
    sotto("occhiali", -.78, -.185, z, .52, grigi[2], JOSEFINO, .085, .06)
    sotto("lenti", .78, -.185, z, .36, vernice((.012, .012, .014), 0), JOSEFINO, .085, .06)


@insegna("soleto_il_barbarossa_bandiera")
def f():
    bandiera(.90, .90)
    tondo_ = [cerchio(0, 0, .43, n=80)[:-1]]
    nero, rosso = vernice((.035, .025, .022), .10), vernice(tinta("#c03a1c"), .06)
    z = sagoma(tondo_, tinta("#efdfb8"), nero, largo=.030, sporco=.25, rilievo=.10)
    pezzo(margine(tondo_, -.125) + margine(tondo_, -.131), nero, z)
    fig("beard", 0, -.005, z, .40, rosso, alt=.44, stile="rilievo")
    testo("IL BARBAROSSA", RYE, 0, .345, z, .80, nero, alt=.072, spazio=.03, piega=arco(.36))
    testo("sali e tabacchi", POPPINS, 0, -.350, z, .52, nero, alt=.055, spazio=.04, grasso=.001, piega=arco(-.36))


@insegna("soleto_bevibe")
def f():
    """La pecora, che beve con la cannuccia."""
    scena(tela=(3.2, 1.36))
    r = random.Random(52)
    lana, muso, nero = materiale(tinta("#fbf6ea", 1.1), 0, .95, tinta("#ece2cc"), (9, 9, 9), .04, .7), materiale(tinta("#3a302c"), 0, .6, tinta("#2c2420"), (6, 6, 6), .03, .2), vernice((.02, .02, .02), 0)
    for x in (-1.12, -.78, .38, .72):
        forma(margine([[(x - .060, -.25), (x + .060, -.25), (x + .050, -.535), (x - .050, -.535)]], 0, .015), muso, .0, .040, .015)
    cx, cy, rx, ry = -.22, .100, 1.10, .375
    riccioli = [(cx + rx * math.cos(2 * math.pi * k / 24), cy + ry * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    corpo = margine([cerchio(x, y, .165 + .020 * (k % 3), .150 + .012 * (k % 2), 26)[:-1] for k, (x, y) in enumerate(riccioli)] + [cerchio(cx, cy, rx, ry, 60)[:-1]], 0, .012, unione=True)
    forma(corpo, lana, .020, .050, .045)
    z = .1615
    for x, y in riccioli[::2]:                                                               # i ricci, dove non danno fastidio alle scritte
        if y < .40 and abs(x - cx) < 1.02:
            continue
        a0 = r.uniform(0, 360)
        tubi([[(x * .985 + cx * .015 + q * math.cos(math.radians(a0 + a)), y + q * math.sin(math.radians(a0 + a))) for a, q in ((t, .020 + .062 * t / 430) for t in range(0, 431, 30))]], materiale(tinta("#d8cbb0"), 0, .9, sporco=0), z, .0065)
    testa = curva([(.92, .420), (1.12, .455), (1.30, .400), (1.40, .230), (1.42, .040), (1.33, -.060), (1.19, -.050), (1.08, .070), (.96, .180), (.88, .310)])
    forma(margine([testa], 0, .008), muso, .100, .030, .040)
    for g, x in ((200, .960), (165, 1.02)):
        forma(sposta(gira([curva([(0, .045), (.12, .075), (.250, .030), (.270, -.030), (.13, -.060), (0, -.040)])], g), x, .360), muso, .080 + (.09 if g == 200 else 0), .020, .015)
    forma([curva([(.90, .43), (.98, .56), (1.12, .60), (1.26, .54), (1.28, .43), (1.16, .39), (1.04, .43)])], lana, .170, .015, .030)
    lampadine([(1.215, .270)], vernice((1, 1, .97), 0), .200, .048)
    lampadine([(1.232, .262)], nero, .228, .025)
    vetro, vino = materiale(tinta("#d2e6ea", 1.1), 0, .06, sporco=0, lucido=1), materiale(tinta("#8c1430"), 0, .10, sporco=0, lucido=1)
    forma(margine([[(1.30, -.250), (1.56, -.250), (1.53, -.535), (1.33, -.535)]], 0, .012), vetro, .060, .020, .010)
    forma(margine([[(1.325, -.320), (1.535, -.320), (1.515, -.515), (1.345, -.515)]], 0, .010), vino, .102, .002, .002)
    tubi([curva([(1.405, -.42), (1.420, -.20), (1.375, -.030)], False)], materiale(tinta("#f0c02a"), 0, .3, sporco=0), .125, .013)
    rosso = vernice(tinta("#a01c2c"), .02)
    testo("BEVIBÈ", TITAN, cx, .150, z + .001, 1.72, rosso, "rilievo", .440, .03)
    sotto("ciceri e tria · orecchiette", cx, -.165, z + .001, 1.64, vernice(tinta("#4a3428"), 0), alt=.092)


@insegna("soleto_speedy_pinsa")
def f():
    """Il motorino delle consegne, col cassone in piega."""
    scena(tela=(3.2, 1.46))
    rosso, crema_, nero, cromo = materiale(tinta("#d8261e"), 0, .15, tinta("#c01c16"), (2, 2, 2), .04, lucido=1), materiale(tinta("#fff2d6", 1.1), 0, .3, sporco=.05, lucido=.6), materiale((.035, .035, .038), 0, .6, sporco=.08), materiale((.72, .72, .75), .7, .2, sporco=.04)
    for x in (-.62, 1.10):
        forma(disco(x, -.340, .205), nero, .020, .050, .025)
        forma(disco(x, -.340, .110), cromo, .121, .006, .006)
        lampadine([(x, -.340)], nero, .140, .030)
    tubi([[(1.10, -.34), (.93, .06), (.80, .40)]], cromo, .10, .032)                             # la forcella e il manubrio
    tubi([curva([(.80, .40), (.72, .46), (.60, .43)], False)], nero, .12, .026)
    forma([curva([(1.10, -.100), (1.30, -.17), (1.375, -.30), (1.33, -.32), (1.24, -.22), (1.10, -.16), (.96, -.22), (.88, -.30), (.88, -.18)])], rosso, .130, .030, .015)
    scudo = curva([(.80, .30), (.90, .29), (.98, .02), (.90, -.26), (.70, -.38), (.20, -.40), (.18, -.33), (.60, -.30), (.74, -.18), (.80, .02)])
    forma(margine([scudo], 0, .008), rosso, .060, .060, .025)
    forma([curva([(.70, .33), (.80, .50), (.98, .47), (1.02, .36), (.92, .27), (.78, .27)])], rosso, .090, .050, .025)
    lampadine([(.985, .385)], materiale(tinta("#fff0b0"), 0, .1, sporco=0, acceso=1.2), .135, .070)
    coda = curva([(.24, -.10), (.24, -.36), (-.10, -.42), (-.40, -.42), (-.46, -.22), (-.62, -.10), (-.82, -.16), (-1.00, -.10), (-1.06, .02), (-.60, .06), (.10, .04)])
    forma(margine([coda], 0, .01), rosso, .080, .060, .030)
    forma([curva([(-.50, .035), (-.30, .12), (.10, .125), (.30, .08), (.32, .02), (.10, .0), (-.40, .0)])], nero, .090, .050, .030)
    tubi([curva([(-.30, -.40), (-.70, -.46), (-1.12, -.42)], False)], cromo, .12, .034)
    forma([[(px - .60, py + .335) for px, py in rett(1.72, .640, .05)]], crema_, .150, .060, .015)      # il cassone
    forma([[(px - .60, py + .335) for px, py in a] for a in telaio(1.72, .640, .05, .035)], rosso, .2405, .006, .003)
    z = .2412
    testo("SPEEDY", RACING, -.60, .505, z, 1.46, materiale(tinta("#c81c1c"), 0, .3, sporco=.03), "rilievo", .195, .02)
    testo("PINSA", RACING, -.60, .285, z, 1.46, materiale(tinta("#c81c1c"), 0, .3, sporco=.03), "rilievo", .195, .06)
    sotto("pane · friselle · pizzi", -.60, .115, z, 1.34, vernice(tinta("#3a241a"), 0), alt=.080)
    for y, x0, x1 in ((-.02, -1.56, -1.18), (-.16, -1.50, -1.02), (-.30, -1.56, -1.12)):         # la scia
        forma(margine(striscia([(x0 + (x1 - x0) * t / 8, y) for t in range(9)], .040), 0, .003), rosso, .0, .010, .004)
    for x, y, q in ((-1.30, -.46, .060), (-1.42, -.41, .050), (-1.50, -.48, .045)):
        forma(disco(x, y, q), materiale(tinta("#dcd6cc"), 0, .9, sporco=.03), .0, .015, .020)


@insegna("soleto_clack")
def f():
    """L'interruttore della luce: clack."""
    scena(tela=(3.2, 1.36))
    avorio, tasto, ombra = materiale(tinta("#f0e4c8", 1.08), 0, .25, tinta("#e4d4b0"), (2, 2, 2), .10, lucido=.6), materiale(tinta("#fffaf0", 1.12), 0, .18, sporco=.04, lucido=.8), vernice(tinta("#8a7a5c"), 0)
    y0 = .025
    forma([[(x, y + y0) for x, y in rett(3.04, 1.14, .10)]], avorio, .0, .050, .020)
    forma([[(x, y + y0 + .055) for x, y in rett(2.42, .800, .035)]], ombra, .0905, .002, .001)
    forma([[(x, y + y0 + .250) for x, y in rett(2.38, .370, .030)]], materiale(tinta("#e2d6bc"), 0, .22, sporco=.04, lucido=.6), .0935, .010, .006)      # la metà che rientra
    forma([[(x, y + y0 - .055) for x, y in rett(2.38, .570, .030)]], tasto, .0935, .034, .012)
    vite = materiale((.62, .62, .65), .7, .3, sporco=.08)
    for s, g in ((-1, 20), (1, -35)):
        forma(disco(s * 1.36, y0 + .055, .052), vite, .0905, .008, .006)
        pezzo(sposta(gira([rett(.080, .012, .001)], g), s * 1.36, y0 + .055), vernice((.10, .10, .11), 0), .1110)
    lampadine([(1.02, y0 + .285)], materiale(tinta("#ff8a1e"), 0, .2, sporco=0, acceso=1.6), .118, .032)
    testo("CLACK", TITAN, 0, y0 - .050, .1517, 1.96, vernice(tinta("#1d3f6e"), .02), "rilievo", .390, .05)
    sotto("colazioni · centrifugati", 0, y0 - .455, .0905, 1.76, vernice(tinta("#5a4420"), 0), alt=.095)
    for k, (g, q0, q1) in enumerate(((38, .10, .20), (62, .11, .23), (86, .10, .20), (142, .10, .20), (118, .11, .23))):     # clack!
        a = math.radians(g)
        cx, cy = -.95, y0 + .175
        forma(margine([striscia([(cx + (q0 + (q1 - q0) * t / 6) * math.cos(a), cy + (q0 + (q1 - q0) * t / 6) * math.sin(a)) for t in range(7)], .030)[0]], 0, .003), vernice(tinta("#e0502a"), 0), .1165, .004, .002)


@insegna("soleto_decu")
def f():
    """Dieci uova nella scatola: decù."""
    scena(tela=(3.2, 1.46))
    r = random.Random(10)
    cartone, scuro_ = materiale(tinta("#a8b4a4"), 0, .95, tinta("#93a090"), (28, 28, 28), .08, .6), materiale(tinta("#7a8878"), 0, .95, sporco=.08, rilievo=.4)
    coperchio = [(-1.42, .100), (1.42, .100), (1.34, .640), (1.26, .690), (-1.26, .690), (-1.34, .640)]
    forma(margine([coperchio], 0, .020), cartone, .0, .040, .020)
    z = .0805
    etich = [(x * 1.0, y) for x, y in rett(2.36, .440, .03)]
    forma([[(x, y + .400) for x, y in etich]], vernice(tinta("#f6d03a", 1.05), .05), z, .003, .002)
    testo("DECÙ", TITAN, 0, .420, z + .0085, 1.60, vernice(tinta("#c0281e"), .02), "rilievo", .370, .05)
    for s in (-1, 1):
        testo("10", ALFA, s * 1.00, .375, z + .0085, .22, vernice(tinta("#2f6a3a"), 0), alt=.150)
        testo("uova", POPPINS, s * 1.00, .262, z + .0085, .22, vernice(tinta("#2f6a3a"), 0), alt=.050)
    for k in range(10):
        x = -1.24 + .2755 * k
        uovo = materiale(tinta(("#e8b48a", "#f4e4cc", "#d89a6a", "#f0c8a0")[(k * 3 + k // 4) % 4], 1.08), 0, .55, sporco=.02)
        g = r.uniform(-7, 7)
        forma(sposta(gira([curva([(0, .185), (.080, .130), (.118, .02), (.100, -.10), (0, -.150), (-.100, -.10), (-.118, .02), (-.080, .130)])], g), x, -.010), uovo, .050, .040, .055)
        if k == 6:                                                                            # uno si è svegliato
            for s in (-1, 1):
                lampadine([(x + s * .038, .055)], vernice((1, 1, .98), 0), .198, .024)
                lampadine([(x + s * .034, .055)], vernice((.02, .02, .02), 0), .216, .012)
            tubi([curva([(x - .030, .005), (x, -.012), (x + .030, .005)], False)], vernice(tinta("#7a3a20"), 0), .2005, .006)
    onda = [(-1.42 + 2.84 * k / 160, -.090 + .040 * math.cos((-1.42 + 2.84 * k / 160 + 1.24) / .2755 * 2 * math.pi + math.pi)) for k in range(161)]
    vasca = onda + [(1.34, -.500), (-1.34, -.500)]
    forma(margine([vasca], 0, .010), cartone, .110, .060, .030)
    zv = .2305
    for k in range(10):
        x = -1.24 + .2755 * k
        if k:
            tubi([[(x - .138, -.150), (x - .138 * .97, -.470)]], scuro_, zv - .006, .010)
    forma([rett(1.90, .185, .03)], vernice(tinta("#f6d03a", 1.05), .05), zv, .010, .004, 0, -.350)
    sotto("spesa di tutti i giorni", 0, -.350, zv + .0190, 1.68, vernice(tinta("#2f4a30"), 0), alt=.110)


# ---------------------------------------------------------------- Porto Cesareo
@insegna("portocesareo_paratise_beach_bar")
def f():
    """Una tavola da surf appesa di traverso."""
    scena(tela=(3.2, 1.2))
    n = 60
    alto = lambda x: .43 * max(0., 1 - abs((x + .10) / (1.62 if x > -.10 else 1.44))**(2.1 if x > -.10 else 3.2))**.60
    xs = [-1.54 + 3.06 * k / n for k in range(n + 1)]
    tavola_ = gira([[(x, alto(x)) for x in xs] + [(x, -alto(x)) for x in xs[::-1][1:-1]]], 3)
    z = sagoma(tavola_, materiale(tinta("#f6efdc", 1.1), 0, .22, tinta("#e8dcc0"), (2, 2, 2), .20, lucido=.8))
    acqua, arancio, scura = vernice(tinta("#1f8f98"), .10), vernice(tinta("#ef8a2c"), .06), vernice(tinta("#174a50"), .06)
    for a, b, m in ((-.030, -.062, acqua), (-.074, -.090, arancio)):
        pezzo(margine(tavola_, a) + margine(tavola_, b), m, z)
    pezzo(disco(-.98, -.03, .27), arancio, z)
    fig("palm-tree", -.98, -.02, z + .002, .42, scura, alt=.50)
    testo("Paradiso", PACIFICO, .26, .130, z, 1.52, acqua, "rilievo", .40, grasso=.003, gradi=3)
    testo("BEACH BAR", BUNGEE, .30, -.125, z, 1.05, arancio, alt=.115, spazio=.04, gradi=3)
    sotto("caffè · aperitivi", .28, -.240, z, .72, scura, alt=.070, gradi=3)


@insegna("portocesareo_sott_acqua")
def f():
    """Un sottomarino tascabile."""
    scena(tela=(3.2, 1.46))
    esp = lambda v, e: math.copysign(abs(v)**e, v)
    scafo = [(.12 + 1.40 * esp(math.cos(math.radians(a)), .80), -.13 + .40 * esp(math.sin(math.radians(a)), .85)) for a in range(0, 360, 4)]
    arancio, blu, crema = materiale(tinta("#f08a24"), 0, .28, tinta("#e07412"), (2, 2, 2), .24, lucido=.6), vernice(tinta("#173c63"), .08), vernice(CREMA, .06)
    acciaio = materiale((.60, .62, .64), 1, .3, sporco=.2)
    forma(margine([[(.10, .15), (.86, .15), (.78, .46), (.24, .46)]], 0, .03), arancio, -.01, .04, .012)      # la torretta
    tubi([[(.36, .44), (.36, .66), (.42, .70), (.56, .70)]], acciaio, .03, .030)
    for s in (-1, 1):
        forma([cerchio(-1.43, -.13 + s * .15, .050, .145, 28)[:-1]], acciaio, .0, .02, .008)
    forma([[(-1.44, -.19), (-1.22, -.24), (-1.22, -.02), (-1.44, -.07)]], blu, -.005, .03, .008)
    forma(margine([[(-1.02, .10), (-1.30, .32), (-1.12, .34), (-.70, .20)]], 0, .020), arancio, -.015, .03, .010)
    forma(margine([scafo], 0, .030), arancio, 0, .06, .020)
    z = .1005
    basso = [(x, min(y, -.36)) for x, y in scafo if y < -.30]
    pezzo([[(x, y) for x, y in scafo if y < -.365]], blu, z)
    for x, y, r in ((1.18, -.08, .135), (.50, .325, .070)):
        forma([cerchio(x, y, r * 1.22, n=40)[:-1], cerchio(x, y, r * .92, n=40)[:-1]], acciaio, z if y < 0 else .05, .012, .006)
        forma(disco(x, y, r), materiale(tinta("#7fc6dd", 1.1), 0, .05, tinta("#4a9dbd"), (4, 4, 4), 0, lucido=1, acceso=.3), z if y < 0 else .05, .004, .002)
    for x in [-.96 + .16 * k for k in range(13)]:
        lampadine([(x, .185 - .02 * abs(x - .1)**2)], acciaio, z - .008, .013)
    testo("SOTT'ACQUA", LILITA, -.02, -.055, z, 1.86, blu, "rilievo", .29, .03)
    sotto("canne · ami · esche", -.02, -.275, z, 1.36, blu, alt=.095)
    bolla = materiale(tinta("#bfe6f2", 1.1), 0, .06, tinta("#8fcbe0"), (6, 6, 6), 0, lucido=1)
    lampadine([(-1.44, .22), (-1.36, .40), (-1.50, .52), (-1.30, .60)], bolla, .02, .045)


@insegna("portocesareo_niente_pesca")
def f():
    """La canna piegata in due, e attaccato all'amo uno scarpone."""
    scena(tela=(3.2, 1.46))
    canna, sughero, acciaio = materiale(tinta("#1f6b5a"), 0, .2, sporco=.05, lucido=.9), materiale(tinta("#cf9a5c"), 0, .9, tinta("#a87438"), (26, 26, 26), .06, .5), materiale((.66, .66, .69), .7, .28, sporco=.05)
    arco_ = curva([(-1.50, -.44), (-1.18, -.02), (-.72, .360), (-.10, .590), (.52, .665), (1.00, .630), (1.24, .520)], False)
    n = len(arco_)
    for i in range(0, n - 1, 4):
        tubi([arco_[i:i + 5]], canna, .05, .030 - .022 * i / n)
    tubi([arco_[:7]], sughero, .05, .050)
    for i in (12, 22, 32, 42, 52):
        if i < n:
            tubi([[(arco_[i][0] + .026 * math.cos(t * math.pi / 6), arco_[i][1] - .040 + .026 * math.sin(t * math.pi / 6)) for t in range(13)]], acciaio, .06, .006)
    forma(disco(-1.12, -.185, .110), acciaio, .02, .060, .020)                                                                 # il mulinello
    forma(disco(-1.12, -.185, .055), materiale(tinta("#c4281e"), 0, .3, sporco=0), .122, .004, .004)
    tubi([[(-1.12, -.185), (-1.02, -.285)]], acciaio, .135, .012)
    lampadine([(-1.02, -.285)], sughero, .135, .030)
    tubi([curva([arco_[-1], (1.27, .30), (1.26, .16)], False)], vernice(tinta("#f4f6f6"), 0), .05, .0055)
    cuoio, suola = materiale(tinta("#6e4a2a"), 0, .6, tinta("#4a2e16"), (7, 7, 7), .15, .3), materiale(tinta("#2a2018"), 0, .7, sporco=.05)
    stivale = curva([(1.10, .150), (1.42, .140), (1.44, -.020), (1.43, -.180), (1.40, -.300), (1.02, -.300), (.86, -.295), (.80, -.215), (.90, -.145), (1.06, -.100), (1.12, .020)])
    forma(margine([stivale], 0, .008), cuoio, .02, .050, .025)
    forma(margine([curva([(.80, -.265), (.78, -.340), (.90, -.365), (1.20, -.355), (1.24, -.375), (1.44, -.375), (1.445, -.270), (1.10, -.285)])], 0, .008), suola, .015, .070, .014)
    for k in range(4):
        tubi([[(1.075 + .010 * k, .105 - .058 * k), (1.215 + .005 * k, .080 - .058 * k)]], vernice(tinta("#e8c868"), 0), .122, .008)
    blu, crema = materiale(tinta("#123f6b"), 0, .3, tinta("#0f3458"), (3, 3, 3), .08, lucido=.4), vernice(tinta("#fff6e2", 1.15), .02)
    testo("Niente", LOBSTER, .040, .285, .010, .98, blu, "scatola", .255, contorno=(crema, .028))
    testo("Pesca", LOBSTER, .010, -.130, .010, 1.42, blu, "scatola", .370, contorno=(crema, .032))
    forma([rett(1.78, .175, .085)], blu, .0, .020, .006, .030, -.450)
    sotto("canne · ami · esche", .030, -.452, .0325, 1.52, crema, alt=.105)


@insegna("portocesareo_bau_miao")
def f():
    """Un bassotto lungo quanto l'insegna, e il gatto che ci dorme sopra."""
    scena(tela=(3.2, 1.40))
    pelo, scuro_, nero = materiale(tinta("#b8682c"), 0, .6, tinta("#a05620"), (5, 5, 5), .04, .25), materiale(tinta("#8a4418"), 0, .6, tinta("#743610"), (5, 5, 5), .03, .25), vernice((.02, .02, .02), 0)
    grigio, chiaro = materiale(tinta("#8f949e"), 0, .7, tinta("#7a7f8a"), (7, 7, 7), .03, .3), materiale(tinta("#f4f0ea", 1.08), 0, .7, sporco=.03)
    tubi([curva([(-1.22, .02), (-1.40, .10), (-1.52, .28), (-1.54, .42)], False)], pelo, .04, .055, fine=.35)
    for x, d in ((-1.06, 0), (-.82, 1), (.62, 0), (.86, 1)):
        forma(margine([[(x - .075, -.22), (x + .075, -.22), (x + .070, -.46), (x + .125, -.485), (x + .125, -.535), (x - .070, -.535)]], 0, .015), scuro_ if d else pelo, .0 + .07 * (1 - d), .040, .020)
    corpo = curva([(-1.26, .02), (-1.08, .135), (-.4, .150), (.4, .140), (.86, .215), (1.02, .10), (1.00, -.18), (.84, -.330), (.2, -.340), (-.8, -.335), (-1.18, -.26), (-1.31, -.12)])
    forma([corpo], pelo, .040, .060, .045)
    testa = curva([(.80, .30), (.90, .465), (1.08, .500), (1.22, .420), (1.36, .320), (1.52, .275), (1.545, .190), (1.46, .135), (1.22, .110), (1.02, .070), (.84, .100)])
    forma(margine([testa], 0, .006), pelo, .150, .040, .035)
    lampadine([(1.520, .262)], nero, .240, .046)
    lampadine([(1.215, .335)], vernice((1, 1, .97), 0), .248, .038)
    lampadine([(1.226, .333)], nero, .276, .022)
    tubi([curva([(1.50, .180), (1.38, .150), (1.24, .175)], False)], nero, .2605, .008)
    forma([curva([(.94, .470), (1.06, .440), (1.09, .28), (1.05, .06), (.95, -.03), (.85, .04), (.82, .24), (.85, .40)])], scuro_, .235, .020, .025)
    z = .1905
    crema = vernice(tinta("#fff6e2", 1.12), .02)
    testo("BAU & MIAO", LILITA, -.16, -.055, z + .001, 1.74, crema, "rilievo", .255, .03)
    sotto("tutto per gli animali", -.16, -.262, z + .001, 1.52, vernice(tinta("#ffd98a", 1.1), 0), alt=.088)
    gx, gy = -.52, .280                                                                       # il gatto
    tubi([curva([(gx + .44, gy - .06), (gx + .60, gy - .05), (gx + .74, gy - .13), (gx + .88, gy - .07)], False)], grigio, .20, .046, fine=.7)
    forma([curva([(gx - .42, gy - .11), (gx - .36, gy + .10), (gx - .05, gy + .230), (gx + .30, gy + .180), (gx + .50, gy + .0), (gx + .46, gy - .12), (gx, gy - .145)])], grigio, .100, .050, .040)
    for d in (.02, .15, .28):
        forma(margine([[(gx + d - .025, gy + .215 - .5 * max(0, d - .05)**1.2), (gx + d + .035, gy + .210 - .5 * max(0, d - .0)**1.2), (gx + d + .030, gy + .06)]], 0, .006), materiale(tinta("#6a6f7a"), 0, .7, sporco=.02), .2235, .002, .001)
    hx, hy = gx - .36, gy + .04
    for s in (-1, 1):
        forma(margine([[(hx + s * .045, hy + .125), (hx + s * .185, hy + .085), (hx + s * .165, hy + .270)][::s]], 0, .010), grigio, .185, .020, .012)
    forma(disco(hx, hy, .200, .165), grigio, .200, .030, .030)
    forma(disco(hx, hy - .070, .085, .055), chiaro, .2875, .004, .004)
    for s in (-1, 1):
        tubi([[(hx + s * .085 + .045 * math.cos(math.radians(a)), hy + .030 + .030 * math.sin(math.radians(a))) for a in range(200, 341, 20)]], nero, .294, .008)
        tubi([[(hx + s * .06, hy - .055 - .012 * k), (hx + s * .25, hy - .040 - .045 * k)] for k in range(2)], vernice((1, 1, 1), 0), .300, .004)
    forma(margine([[(hx - .022, hy - .030), (hx + .022, hy - .030), (hx, hy - .058)]], 0, .004), vernice(tinta("#e07a8a"), 0), .300, .004, .003)
    for k, (x, y, q) in enumerate(((gx - .62, .585, .085), (gx - .76, .660, .060))):
        testo("z", FREDOKA, x, y, .02, q, vernice(tinta("#3a4a6a"), 0), "rilievo", q)


@insegna("portocesareo_di_megrio")
def f():
    """Lo scontrino che esce dalla cassa."""
    scena(tela=(3.2, 1.36))
    carta, nero, grigio = materiale(tinta("#fdfaf0", 1.1), 0, .6, tinta("#f0ead8"), (2, 2, 2), .05), vernice(tinta("#2a2a32"), 0), materiale(tinta("#4a4f5c"), 0, .4, tinta("#3c404c"), (2, 2, 2), .06, lucido=.4)
    n, y0 = 15, .045
    denti = [q for k in range(n) for q in ((1.50, y0 - .50 + 1.0 * k / n), (1.555, y0 - .50 + 1.0 * (k + .5) / n))] + [(1.50, y0 + .50)]
    forma(margine([[(-1.22, y0 - .50)] + denti + [(-1.22, y0 + .50)]], 0, .001), carta, .030, .008, .002)
    forma([[(x - 1.36, y + y0) for x, y in rett(.36, 1.16, .05)]], grigio, .0, .110, .020)
    forma([[(x - 1.215, y + y0) for x, y in rett(.030, 1.04, .006)]], vernice((.01, .01, .012), 0), .148, .002, .001)
    for k, c in enumerate(("#d8402a", "#f2c23a", "#4aa84a", "#f4f0e6", "#f4f0e6", "#f4f0e6", "#f4f0e6")):
        forma([rett(.150, .095, .015)], materiale(tinta(c), 0, .3, sporco=.03, lucido=.5), .1505, .012, .008, -1.38, y0 + .420 - .140 * k)
    z = .0425
    testo("DI MEGRIO", BUNGEE, -.02, y0 + .255, z, 2.06, vernice(tinta("#c8281e"), .02), "rilievo", .330, .02)
    sotto("spesa di tutti i giorni", -.02, y0 + .010, z, 1.94, nero, alt=.115)
    for y in (y0 - .090, y0 - .335):
        pezzo([rett(.034, .012, .001) and [(x + a, y + b) for a, b in rett(.034, .012, .001)] for x in (-1.05 + .056 * k for k in range(38))], nero, z)
    for k, (a, b) in enumerate((("PUCCE X 2", "1,80"), ("POMODORI", "0,95"))):
        testo(a, OSWALD, -1.07, y0 - .160 - .100 * k, z, .74, nero, alt=.064, ancora="s", spazio=.05)
        testo(b, OSWALD, .02, y0 - .160 - .100 * k, z, .30, nero, alt=.064, ancora="d", spazio=.05)
    testo("TOTALE", ARCHIVO, .16, y0 - .210, z, .50, nero, alt=.090, ancora="s")
    testo("2,75", ARCHIVO, 1.05, y0 - .210, z, .34, nero, alt=.115, ancora="d")
    testo("GRAZIE E TORNA PRESTO", OSWALD, -.02, y0 - .410, z, 1.40, nero, alt=.066, spazio=.12)
    r, x = random.Random(5), y0 - .440
    while x < y0 + .430:                                                                       # il codice a barre
        w = r.choice((.008, .008, .014, .022))
        pezzo([[(1.170, x), (1.420, x), (1.420, x + w), (1.170, x + w)]], nero, z)
        x += w + r.choice((.010, .010, .016, .022))


# ---------------------------------------------------------------- Tuglie
@insegna("tuglie_il_girone_dei_magri")
def f():
    """Il calderone sul fuoco, coi peccatori di gola dentro."""
    scena(tela=(3.2, 1.5))
    rosso, giallo = (materiale(tinta(a), 0, .4, tinta(b), (4, 4, 4), .03, acceso=q) for a, b, q in (("#e8431c", "#f0701c", .45), ("#ffb82a", "#ff9a1c", .55)))
    fig("ham-shank", -.62, .50, .0, .56, vernice(tinta("#e8857a"), .05), alt=.46, stile="gonfia", gradi=50, fondo=vernice(tinta("#fbe9d8"), .03))
    fig("pig", .08, .43, .0, .56, vernice(tinta("#eda0a0"), .05), alt=.40, stile="gonfia")
    fig("cheese-wedge", .72, .46, .0, .46, vernice(tinta("#f2c94a"), .05), alt=.38, stile="gonfia", gradi=-14, fondo=vernice(tinta("#b9831c"), .03))
    for i in range(15):                                                                # il fuoco attorno
        x = -1.40 + .20 * i
        h = .30 + .26 * (abs(x) / 1.4)**2 + (.05 if i % 2 else 0)
        fig("flame", x, -.55 + h / 2, .004 * (i % 2), .30, rosso, alt=h)
    ghisa = materiale((.040, .038, .040), .4, .5, (.065, .060, .060), (6, 6, 6), .2, .25)
    pancia_ = [(-1.16, .22), (1.16, .22), (1.22, .02), (1.10, -.24), (.82, -.42), (-.82, -.42), (-1.10, -.24), (-1.22, .02)]
    forma(margine([pancia_], 0, .14), ghisa, .03, .05, .018)
    forma([[(p, q + .235) for p, q in rett(2.58, .11, .05)]], ghisa, .04, .06, .016)
    for s in (-1, 1):
        tubi([[(s * (1.20 + .13 * math.sin(math.radians(a))), .02 + .11 * math.cos(math.radians(a))) for a in range(0, 181, 15)]], ghisa, .06, .026)
    z = .1165
    testo("Il Girone", META, 0, .055, z, 1.42, giallo, "rilievo", .22, grasso=.005)
    testo("dei Magri", META, 0, -.165, z, 1.46, giallo, "rilievo", .22, grasso=.005)
    sotto("prodotti tipici", 0, -.335, z, .82, vernice(CREMA, .04), alt=.080)
    for i in range(8):
        x = -1.26 + .36 * i
        fig("flame", x, -.49, .125, .16, giallo if i % 2 else rosso, alt=.15)


@insegna("tuglie_provenzale")
def f():
    """Un centrino di carta sotto la torta."""
    scena(tela=(3.2, 1.24))
    base = margine([rett(2.80, .86, .30)], 0)[0]
    centri = lungo(base, .1325)
    pizzo = margine([base] + [cerchio(x, y, .078, n=20)[:-1] for x, y in centri], 0, .004, True)
    forma(pizzo, materiale(tinta("#faf6ee", 1.1), 0, .7, tinta("#eee6da"), (30, 30, 30), .10), 0, .010, .004)
    viola, lilla = vernice(tinta("#5b2d82"), .05), materiale(tinta("#c9aee3"), 0, .35, tinta("#b596d6"), (2, 2, 2), .14, lucido=.4)
    for x, y in centri:                                                           # i buchini del pizzo
        k = 1 + .028 / max(.4, math.hypot(x, y))
        pezzo(disco(x * k, y * k, .021), vernice(tinta("#8f6db5"), .03), .018)
    dentro = [rett(2.66, .72, .24)]
    forma(dentro, lilla, .018, .012, .006)
    forma(margine(dentro, -.030) + margine(dentro, -.038), viola, .042, .0006, .0003)
    z = .0425
    fig("cake-slice", -.98, .0, z, .46, viola, fondo=vernice(tinta("#fdf3e4"), .03))
    testo("Provenzale", YESTER, .10, .06, z, 1.42, viola, "rilievo", .36, grasso=.006)
    sotto("torte · pasta di mandorla", .10, -.225, z, 1.20, viola, alt=.090)
    verde = vernice(tinta("#4f7a45"), .04)
    for k, (dx, g) in enumerate(((-.15, 16), (0, 0), (.15, -16))):                # lavanda
        s, c = math.sin(math.radians(g)), math.cos(math.radians(g))
        tubi([[(1.03, -.26), (1.03 + dx * .5 - s * .10, .0), (1.03 + dx - s * .16, .24)]], verde, z + .002, .006)
        for j in range(8):
            q = .04 + .030 * j
            for l in (-1, 1):
                forma(disco(1.03 + dx * (.55 + .06 * j) - s * (.10 + .01 * j) + l * .013, q, .009, .012), viola, z, .003, .003)


@insegna("tuglie_da_tito")
def f():
    """La mannaia."""
    scena(tela=(3.2, 1.1))
    acciaio = materiale((.66, .67, .69), 1, .27, (.52, .53, .56), (1.2, 14, 4), .16)
    lama = margine([[(-1.52, -.40), (-1.50, .44), (.62, .44), (.74, .30), (.74, -.10), (.60, -.43), (-1.40, -.47)]], 0, .03, meno=[cerchio(-1.34, .30, .060, n=30)[:-1]])
    forma(lama, acciaio, 0, .03, .008)
    forma(margine([[(-1.50, -.38), (.62, -.345), (.585, -.43), (-1.40, -.465)]], 0, .006), materiale((.85, .86, .88), 1, .12, sporco=.03), .046, .001, .0005)
    forma([rett(.24, .15, .01)], materiale((.50, .51, .53), .2, .4, sporco=.2), -.012, .03, .008, .80, .13)
    manico = [(.80, .23), (1.42, .25), (1.54, .16), (1.52, .02), (1.42, .035), (1.10, .055), (.80, .03)]
    forma(margine([manico], 0, .03), legno(tinta("#7a3f1e"), tinta("#4f240e"), .2, lucido=.4), -.005, .05, .016)
    lampadine([(.92, .13), (1.14, .145), (1.36, .145)], ottone(), .070, .028)
    z, rosso = .0465, vernice(tinta("#b3201c"), .05)
    fig("pig", -1.06, -.02, z, .54, rosso)
    testo("MACELLERIA", OSWALD, -.12, .305, z, 1.12, vernice(tinta("#2a1a18"), .04), alt=.125, spazio=.06, peso=700)
    testo("da Tito", LOBSTER, -.12, .035, z, 1.36, rosso, "rilievo", .36)
    sotto("carni fresche", -.12, -.245, z, 1.05, vernice(tinta("#2a1a18"), .04), alt=.105)


@insegna("tuglie_per_sbaglio")
def f():
    """Una catena ha ceduto, e una lettera l'hanno avvitata a testa in giù."""
    scena(tela=(3.2, 1.46))
    g = -6.5
    asse, ferro_ = legno(tinta("#e2b04a"), tinta("#c08a2c"), .25), ferro()
    messo = lambda a, x=0., y=0.: sposta(gira(sposta(a, x, y), g), 0, -.030)
    forma(margine(messo([rett(2.98, .80, .04)]), 0, .004), asse, .0, .040, .014)
    bruno, crema = vernice(tinta("#4a2210"), .04), vernice(tinta("#fff4d8", 1.15), .02)
    z = .0685
    pezzo(messo(telaio(2.88, .70, .03, .012)), bruno, z)
    (ax, ay), = messo([[(-1.38, .335)]])[0]
    (bx, by), = messo([[(1.38, .335)]])[0]
    for k in range(6):                                                                    # la catena buona e quella rotta
        tubi([[(ax + .024 * math.cos(t * math.pi / 8) * (1 if k % 2 else .35), ay + .040 + .060 * k + .040 * math.sin(t * math.pi / 8)) for t in range(17)]], ferro_, .075, .0085)
    for k in range(5):
        x, y = bx + .030 + .020 * k, by - .030 - .068 * k
        tubi([[(x + .024 * math.cos(t * math.pi / 8) * (1 if k % 2 else .35), y + .040 * math.sin(t * math.pi / 8)) for t in range(17)]], ferro_, .085, .0085)
    lampadine([(1.20, .670)], ferro_, .02, .030)                                                                              # il chiodo rimasto solo
    tubi([[(1.20 + .024 * math.cos(t * math.pi / 8), .625 + .040 * math.sin(t * math.pi / 8)) for t in range(17)]], ferro_, .03, .0085)
    lampadine([(ax, ay), (bx, by)], ferro_, z + .004, .022)
    (px, py), = messo([[(-.98, .165)]])[0]
    testo("Per", OLEO, px, py, z, .60, bruno, "rilievo", .230, gradi=g)
    colori = [materiale(tinta(c), 0, .3, sporco=.05, lucido=.4) for c in ("#c4281e", "#1f6b45")]
    for i, (c, x, h, m) in enumerate(in_fila("SBAGLIO", LILITA, 2.02, .340, .062)):
        (px, py), = messo([[(x + .33, -.020)]])[0]
        storta = {2: 180 + g, 5: g - 10}.get(i, g)
        lettera(c, LILITA, px, py, z, h, colori[i % 2], gradi=storta, contorno=(crema, .018))
    (px, py), = messo([[(.05, -.275)]])[0]
    testo("colazioni · centrifugati", POPPINS, px, py, z, 1.75, bruno, alt=.095, spazio=.04, gradi=g, grasso=.0012)


@insegna("tuglie_mercato_scoperto")
def f():
    """La bancarella: il vento si è portato via la tenda."""
    scena(tela=(3.2, 1.46))
    r = random.Random(41)
    legno_, scuro_ = legno(tinta("#c8965c"), tinta("#a8743c"), .12), legno(tinta("#8a5a2c"), tinta("#6e4420"), .12)
    righe = [materiale(tinta(c), 0, .7, sporco=.05) for c in ("#d8362a", "#fff4e2")]
    for s in (-1, 1):
        tubi([[(s * 1.36, -.30), (s * 1.36, .33 if s < 0 else .16)]], scuro_, .0, .030)
    onda = lambda t: .500 + .16 * t + .050 * math.sin(6.2 * t + .4)                               # la tenda in volo
    for k in range(13):
        t0, t1 = k / 13, (k + 1) / 13
        x = lambda t: -1.30 + 2.62 * t
        p = [(x(t0 + (t1 - t0) * j / 4), onda(t0 + (t1 - t0) * j / 4)) for j in range(5)]
        g = [(px + .05, py - .235) for px, py in p]
        fondo = [(g[0][0] + (g[-1][0] - g[0][0]) * j / 6, g[0][1] + (g[-1][1] - g[0][1]) * j / 6 - .050 * math.sin(math.pi * j / 6)) for j in range(7)]
        forma(margine([p[::-1] + fondo], -.002, .002), righe[k % 2], .060, .010, .003)
    tubi([curva([(-1.36, .33), (-1.42, .42), (-1.29, .47)], False), curva([(1.36, .16), (1.44, .24), (1.40, .34), (1.48, .40)], False)], materiale(tinta("#c8a868"), 0, .9, sporco=0), .05, .010)
    frutta = {c: materiale(tinta(c), 0, .25, tinta(c2), (9, 9, 9), .02, lucido=.6) for c, c2 in (("#e0342a", "#c8241c"), ("#f4921a", "#e87c0c"), ("#7ab03a", "#649a2a"), ("#6a2a6a", "#561f58"), ("#f6d23a", "#ecc020"))}
    for k, (c, q) in enumerate((("#e0342a", .066), ("#f4921a", .072), ("#7ab03a", .066), ("#6a2a6a", .058), ("#f6d23a", .070))):      # le cassette
        cx = -1.10 + .55 * k
        forma([rett(.52, .150, .006)], legno_, .060, .080, .008, cx, -.055)
        pezzo([rett(.50, .010, .001)], vernice(tinta("#6e4420"), 0), .1562, x=cx, y=-.055)
        for riga_, (n, dy) in enumerate(((6, .035), (5, .035 + q * 1.35), (3, .035 + q * 2.65))):
            lampadine([(cx + (j - (n - 1) / 2) * min(q * 1.75, .46 / n * 1.0) + r.uniform(-.006, .006), dy + r.uniform(-.006, .006)) for j in range(n)], frutta[c], .075 + .012 * riga_, q)
    forma([rett(3.04, .390, .015)], materiale(tinta("#2f6a3a"), 0, .5, tinta("#265a30"), (2, 2, 2), .08), .080, .050, .010, 0, -.345)
    z, crema = .1505, vernice(tinta("#fff4d6", 1.12), .02)
    testo("MERCATO SCOPERTO", LILITA, 0, -.290, z, 2.80, crema, "rilievo", .235, .02)
    sotto("alimentari · casa", 0, -.480, z, 1.20, vernice(tinta("#ffd04a", 1.1), 0), alt=.085)


@insegna("tuglie_cooop")
def f():
    """Il pallottoliere per fare i conti: le O sono le palline."""
    scena(tela=(3.2, 1.46))
    faggio, ferro_ = legno(tinta("#dca862"), tinta("#c48c44"), .10), materiale((.62, .62, .65), .7, .25, sporco=.05)
    y0 = .070
    for s in (-1, 1):
        forma([[(x + s * 1.46, y + y0) for x, y in rett(.150, 1.24, .05)]], faggio, .0, .090, .025)
    forma([[(x, y + y0 + .535) for x, y in rett(2.96, .110, .02)]], faggio, .010, .070, .020)
    forma([[(x, y - .455) for x, y in rett(2.96, .200, .02)]], faggio, .010, .080, .020)
    sotto("spesa di tutti i giorni", 0, -.455, .1305, 1.70, vernice(tinta("#5a2c0c"), 0), alt=.105)
    colori = [materiale(tinta(c), 0, .12, sporco=.02, lucido=1) for c in ("#d8281e", "#f2a81e", "#2f8f4e", "#1f6fb8", "#8a3a9e")]
    tubi([[(-1.42, y), (1.42, y)] for y in (.435, .055, -.265)], ferro_, .055, .013)
    for y, gruppi in ((.435, ((-1.28, 4, 0), (.10, 3, 2), (.98, 3, 1))), (-.265, ((-1.28, 3, 3), (-.36, 4, 1), (.86, 4, 4)))):
        for x0, n, c in gruppi:
            for k in range(n):
                forma(disco(x0 + .125 * k, y, .056, .082), colori[c], .015, .050, .022)
    rosso = materiale(tinta("#c81e1e"), 0, .2, sporco=.02, lucido=.8)
    y1 = .078
    for c, x in (("C", -1.13), ("P", 1.13)):
        lettera(c, TITAN, x, y1, .060, .430, rosso, "scatola", .50, contorno=(vernice(tinta("#fff2d6", 1.1), 0), .024))
    for k, m in enumerate((1, 2, 3)):
        x = -.56 + .56 * k
        forma([cerchio(x, y1, .205, .205, 44)[:-1], cerchio(x, y1, .078, .088, 32)[:-1][::-1]], colori[m], .045, .040, .032)


# ---------------------------------------------------------------- San Foca
@insegna("sanfoca_lu_pesce_spada")
def f():
    """Un pesce spada intero, col nome sul fianco."""
    scena(tela=(3.2, 1.36))
    n = 44
    alto = lambda x: .345 * math.sin(math.pi * min(1, max(0, (x + 1.16) / 1.94))**.86)**.72
    xs = [-1.14 + 1.90 * k / n for k in range(n + 1)]
    corpo = [(x, alto(x) + .02) for x in xs] + [(1.56, .012), (1.56, -.006)] + [(x, -alto(x) - .015) for x in xs[::-1]]
    coda = [(-1.02, .05), (-1.22, .16), (-1.50, .56), (-1.33, .02), (-1.50, -.50), (-1.22, -.13), (-1.02, -.05)]
    dorso = [(.50, .22), (.36, .60), (.22, .62), (.10, .46), (-.08, .36), (-.2, .30)]
    petto = [(.42, -.24), (.18, -.56), (.08, -.55), (.12, -.28)]
    pesce = margine([corpo, coda, dorso, petto], 0, .008, True)
    z = sagoma(pesce, materiale(tinta("#2b4f78"), .35, .30, tinta("#1c3757"), (1.4, 5, 3), .22, .06, lucido=.3))
    argento = materiale(tinta("#c9d6dc"), .35, .32, tinta("#9fb2bd"), (2, 6, 3), .18)
    riga = lambda x: -.115 + .035 * math.cos(x * 2)
    basso = [x for x in [-1.1 + .02 * k for k in range(92)] if riga(x) > -alto(x) + .014]
    pezzo([[(x, riga(x)) for x in basso] + [(x, -alto(x) + .012) for x in basso[::-1]]], argento, z)
    forma([[(.80, .040), (1.545, .006), (1.545, .000), (.80, -.035)]], argento, z - .004, .010, .003)
    tubi([[(.44 - .07 * math.cos(math.radians(a)), .01 + .21 * math.sin(math.radians(a))) for a in range(-70, 71, 10)]], argento, z, .008)
    forma(disco(.62, .075, .044), vernice(CREMA, .02), z, .004, .003)
    forma(disco(.625, .075, .024), vernice(NERO, 0), z + .009, .003, .002)
    crema = vernice(CREMA, .06)
    testo("Lu Pesce Spada", OLEO, -.34, .085, z, 1.40, crema, "rilievo", .27, contorno=(vernice(tinta("#142c48"), 0), .010))
    sotto("pesce fresco", -.32, -.195, z, .70, vernice(tinta("#142c48"), .03), alt=.095)


@insegna("sanfoca_la_lantelna")
def f():
    """La lampada a gabbia delle barche, accesa."""
    scena(tela=(3.2, 1.2))
    ghiera = [cerchio(0, 0, 1.53, .54, 100)[:-1]]
    ottone_ = materiale((.62, .40, .13), 1, .32, (.36, .30, .16), (4, 4, 4), .30)
    forma(margine(ghiera, -.060), materiale(tinta("#ffd98a"), 0, .3, tinta("#ffbe52"), (1.1, 1.6, 1), .05, acceso=.75, lucido=.8), 0, .02, .006)
    forma(ghiera + margine(ghiera, -.105), ottone_, .0, .055, .014)
    lampadine([(1.475 * math.cos(math.radians(a)), .487 * math.sin(math.radians(a))) for a in range(15, 375, 30)], ottone_, .082, .022)
    tubi([cerchio(0, 0, 1.20, .335, 80)], ottone_, .115, .017)
    for a in (20, 65, 115, 160, 200, 245, 295, 340):                                    # la gabbia
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        cu = bpy.data.curves.new("sbarra", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .017, 5
        sp = cu.splines.new("POLY")
        sp.points.add(2)
        for p, v in zip(sp.points, ((1.45 * c, .46 * s, .06, 1), (1.34 * c, .40 * s, .105, 1), (1.20 * c, .335 * s, .115, 1))):
            p.co = v
        cu.materials.append(ottone_)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("sbarra", cu))
    scura = vernice(tinta("#5e1512"), .03)
    testo("La Lanterna", LOBSTER, 0, .045, .0325, 1.86, scura, "rilievo", .33)
    sotto("cucina salentina", 0, -.205, .0325, 1.02, scura, alt=.082)


@insegna("sanfoca_le_bionte")
def f():
    """Una treccia bionda, coi fiocchi."""
    scena(tela=(3.2, 1.1))
    biondi = [materiale(tinta(a), 0, .38, tinta(b), (30, 7, 7), .02, .6, lucido=.4) for a, b in (("#f0c25a", "#cf952c"), ("#f8d47a", "#dcaa44"))]
    n, passo, riga = 10, .236, vernice(tinta("#a8701c"), 0)
    x0 = -1.30
    for i in range(2 * n):                                                                 # le ciocche, una di sopra e una di sotto
        s, k = (1 if i % 2 else -1), 1 - .006 * i
        x, y, g = x0 + passo * i / 2 + .10, .070 + s * .135 * k, -s * 38
        ciocca = curva([(-.255 * k, .010), (-.150 * k, .105 * k), (.030, .135 * k), (.190 * k, .085 * k), (.265 * k, -.020), (.150 * k, -.095 * k), (-.030, -.125 * k), (-.190 * k, -.090 * k)])
        forma(margine(sposta(gira([ciocca], g), x, y), 0, .010), biondi[i % 2], .0045 * i, .012, .038)
        for d in (-.055, .0, .055):
            pezzo(sposta(gira(striscia([(-.20 * k + .04 * q, d * (1 - ((q - 5) / 5.6)**2) + .010 * (5 - abs(q - 5)) / 5) for q in range(11)], .010), g), x, y), riga, .0045 * i + .0885)
    zt = .0045 * 2 * n + .090
    fiocco = materiale(tinta("#c4243c"), 0, .5, tinta("#a4162c"), (4, 4, 4), 0, .2)
    for k in range(15):                                                                    # il ciuffo in fondo, che si allarga
        a = (k - 7) / 7
        tubi([curva([(1.08, .070 + a * .060), (1.26, .070 + a * .115), (1.43, .070 + a * .125 + .02), (1.555 - .05 * abs(a), .070 + a * .085 + .05)], False)], biondi[k % 2], .105 - .02 * abs(a), .019)
    for t in (1, -1):
        forma(margine([[(1.12, .070), (1.00, .070 + t * .270), (1.27, .070 + t * .290)]], 0, .025), fiocco, .150, .020, .020)
    lampadine([(1.12, .070)], fiocco, .195, .052)
    z, bruno, crema = zt + .008, vernice(tinta("#7a1626"), .02), vernice(tinta("#fff8e6", 1.15), .02)
    testo("Le Bionde", OLEO, -.22, .085, z, 1.86, bruno, "rilievo", .410, contorno=(crema, .034))
    forma([rett(1.60, .170, .082)], bruno, .030, .018, .006, 0, -.440)
    sotto("cucina salentina", 0, -.442, .0605, 1.34, crema, alt=.105)


@insegna("sanfoca_sdop")
def f():
    """Un semaforo coricato, tutto rosso."""
    scena(tela=(3.2, 1.14))
    nero, visiera = materiale(tinta("#23272a"), 0, .45, tinta("#1a1d20"), (4, 4, 4), .15, .1, lucido=.2), materiale((.02, .02, .022), 0, .4, sporco=.05)
    forma([rett(3.10, .82, .16)], nero, .0, .060, .020, 0, .125)
    spento, acceso_ = materiale(tinta("#8c1410"), 0, .10, tinta("#6e0c0a"), (3, 3, 3), 0, lucido=1), materiale(tinta("#ff2a1a"), 0, .10, tinta("#e01408"), (2, 2, 2), 0, acceso=.55, lucido=1)
    bianco = materiale(tinta("#fff6ea", 1.1), 0, .3, sporco=0, acceso=.5)
    z = .1005
    for i, c in enumerate("STOP"):
        x = -1.125 + .750 * i
        forma([cerchio(x, .125, .345, n=60)[:-1], cerchio(x, .125, .315, n=60)[:-1]], visiera, z, .070, .006)
        forma(disco(x, .125, .312), acceso_, z, .008, .010)
        for k in range(1, 4):
            pezzo([cerchio(x, .125, .078 * k + .003, n=50)[:-1], cerchio(x, .125, .078 * k, n=50)[:-1]], spento, z + .0288)
        lettera(c, ARCHIVO, x, .125, z + .0305, .380, bianco, "rilievo")
    for x in (-1.0, 1.0):
        forma([rett(.090, .110, .010)], nero, .0, .050, .010, x, -.345)
    forma([rett(2.36, .180, .030)], nero, .010, .040, .010, 0, -.450)
    pezzo(sposta(telaio(2.32, .140, .02, .007), 0, -.450), vernice(tinta("#ffd24a"), 0), .0705)
    sotto("moda donna · uomo", 0, -.452, .0705, 1.80, vernice(tinta("#ffd24a", 1.1), 0), alt=.100)


@insegna("sanfoca_carni_fresche_e_crude")
def f():
    """Una bistecca con l'osso."""
    scena(tela=(3.2, 1.46))
    grasso_, carne, osso = materiale(tinta("#f8e4c8", 1.08), 0, .45, tinta("#eccfa8"), (5, 5, 5), .04, .15, lucido=.4), materiale(tinta("#c22c30"), 0, .35, tinta("#a81f26"), (3.5, 5, 3), .03, .25, lucido=.6), materiale(tinta("#fff6e6", 1.1), 0, .5, tinta("#e8d8bc"), (9, 9, 9), .04, .2)
    fuori = curva([(-1.40, .14), (-1.24, .46), (-.84, .620), (-.30, .600), (.10, .510), (.55, .560), (1.05, .500), (1.42, .25), (1.52, -.06), (1.34, -.34), (.95, -.480), (.40, -.530), (-.20, -.500), (-.80, -.530), (-1.26, -.38), (-1.46, -.12)])
    forma([fuori], grasso_, .0, .060, .040)
    dentro_ = margine([fuori], -.075, .03)
    forma(dentro_, carne, .138, .008, .010)
    z = .1665
    ossatura = [curva([(1.02, .455), (1.11, .440), (1.095, .20), (1.10, .02), (1.13, -.18), (1.21, -.355), (1.10, -.405), (1.00, -.20), (.985, .02), (.985, .20)]), curva([(1.05, .115), (1.22, .105), (1.41, .150), (1.445, .060), (1.42, -.020), (1.22, .005), (1.05, -.005)])]
    forma(margine(ossatura, 0, .012, unione=True), osso, .150, .020, .014)
    forma(disco(1.045, .055, .034, .050), materiale(tinta("#c89a80"), 0, .8, tinta("#a8705c"), (40, 40, 40), 0, .4), .1965, .003, .002)
    vena = vernice(tinta("#f0b8a8"), 0)
    for pts in ([(-1.22, .10), (-1.10, .20), (-.98, .36)], [(-1.20, -.24), (-1.06, -.31), (-.92, -.42)], [(.62, .42), (.76, .36), (.86, .22)], [(.70, -.42), (.80, -.32), (.86, -.20)], [(-.30, .50), (-.15, .455), (.02, .43)], [(1.24, .30), (1.30, .22), (1.36, .20)], [(1.22, -.12), (1.30, -.16), (1.36, -.24)]):
        pezzo([striscia(curva(pts, False), .020)[0]], vena, z)
    crema, buio = vernice(tinta("#fff8ea", 1.14), .02), vernice(tinta("#5a0c14"), 0)
    testo("Carni Fresche", LOBSTER, -.19, .190, z + .001, 1.84, crema, "rilievo", .290, .01, contorno=(buio, .018))
    testo("e Crude", LOBSTER, -.19, -.110, z + .001, 1.40, crema, "rilievo", .290, .01, contorno=(buio, .018))
    sotto("carne · fornello", -.19, -.360, z + .001, 1.16, vernice(tinta("#ffd9b0", 1.1), 0), alt=.092)
    verde = [materiale(tinta(c), 0, .5, sporco=.03) for c in ("#3f8f34", "#58a842")]
    for k, (x, y, g) in enumerate(((-1.30, .40, 120), (-1.24, .47, 75), (-1.36, .32, 165), (-1.20, .42, 30), (-1.30, .46, 100))):
        forma(margine(sposta(gira([curva([(0, 0), (.055, .055), (.12, .040), (.17, 0), (.12, -.040), (.055, -.055)])], g), x, y), 0, .004), verde[k % 2], .170 + .009 * k, .005, .005)


@insegna("sanfoca_l_applodo")
def f():
    """L'ancora dei tatuaggi dei marinai, col nastro."""
    scena(tela=(3.2, 1.46))
    blu, ombra, crema, rosso = materiale(tinta("#1c3a5e"), 0, .35, tinta("#16304e"), (3, 3, 3), .05, lucido=.5), vernice(tinta("#10202e"), 0), materiale(tinta("#fbeccb", 1.1), 0, .7, tinta("#f0dcae"), (3, 3, 3), .05), materiale(tinta("#c8342c"), 0, .5, tinta("#b0281f"), (3, 3, 3), .04)
    y = .090
    tubi([cerchio(0, y + .520, .085, n=30)], blu, .030, .030)
    forma([rett(.120, .92, .03)], blu, .0, .050, .015, 0, y - .070)
    forma([rett(.660, .095, .045)], blu, .010, .050, .015, 0, y + .330)
    braccio = [(math.cos(math.radians(a)) * q * 1.28, y - .10 + math.sin(math.radians(a)) * q * .98) for q, giro in ((.50, range(205, 336, 5)), (.385, range(335, 204, -5))) for a in giro]
    forma(margine([braccio], 0, .006), blu, .0, .050, .015)
    for s in (-1, 1):
        forma(margine([[(s * .70, y - .150), (s * .775, y - .400), (s * .665, y - .345), (s * .480, y - .395)][::s]], 0, .008), blu, .010, .050, .012)
    def onda(x):
        return .045 * math.sin(x * 2.6)
    xs = [-1.10 + 2.20 * k / 44 for k in range(45)]
    for s in (-1, 1):                                                                         # i capi del nastro
        capo = [(s * .98, onda(s * .98) - .30), (s * 1.50, onda(s * 1.0) - .345), (s * 1.40, onda(s * 1.0) - .175), (s * 1.52, onda(s * 1.0) - .010), (s * .98, onda(s * .98) + .040)]
        forma(margine([capo[::s]], 0, .006), rosso, .060, .020, .006)
        forma(margine([[(s * .985, onda(s * 1.0) - .295), (s * 1.105, onda(s * 1.1) - .210), (s * .985, onda(s * 1.0) - .190)][::s]], 0, .002), ombra, .096, .006, .003)
    nastro = [(x, onda(x) - .205) for x in xs] + [(x, onda(x) + .215) for x in xs[::-1]]
    forma(margine([nastro], 0, .006), crema, .120, .020, .008)
    z = .1565
    for d in (-.178, .188):
        pezzo([[(x, onda(x) + d - .005) for x in xs] + [(x, onda(x) + d + .005) for x in xs[::-1]]], rosso, z)
    testo("L'APPRODO", ALFA, 0, .005, z + .001, 1.98, blu, "rilievo", .270, .03, piega=lambda x, y: (x, y + onda(x)))
    forma([rett(1.30, .160, .080)], rosso, .080, .024, .008, 0, -.462)
    sotto("cucina salentina", 0, -.462, .1205, 1.10, vernice(tinta("#fff6e2", 1.12), 0), alt=.090)
    for s in (-1, 1):                                                                         # due rose e due stelle, come si usa
        for k, q in enumerate((.135, .100, .065, .032)):
            a0 = 36 * k
            forma([curva([(s * .78 + q * (1.08 if j % 2 else .92) * math.cos(math.radians(a0 + 36 * j)), .440 + q * (1.08 if j % 2 else .92) * math.sin(math.radians(a0 + 36 * j))) for j in range(10)])], (rosso, materiale(tinta("#a8241e"), 0, .5, sporco=.02))[k % 2], .010 + .018 * k, .008, .008)
        for g in (200, 250):
            g = g if s < 0 else 180 - g
            forma(margine(sposta(gira([curva([(.10, 0), (.17, .045), (.27, 0), (.17, -.045)])], g), s * .78, .440), 0, .004), materiale(tinta("#3f7a3a"), 0, .5, sporco=.03), .004, .006, .005)
        forma(margine(stella(s * 1.28, .430, .115, 5, .42), 0, .004), blu, .0, .012, .005)
        forma(margine(stella(s * 1.30, -.455, .080, 5, .42), 0, .004), rosso, .0, .012, .005)


@insegna("sanfoca_tu_mamcia")
def f():
    """Le lettere sono biscotti, e qualcuno ha già cominciato."""
    scena(tela=(3.2, 1.30))
    r = random.Random(12)
    pasta, bordo_, cioc = materiale(tinta("#e2ac5e"), 0, .8, tinta("#cc8c3c"), (7, 7, 7), .06, .45), vernice(tinta("#8a4a1c"), .05), materiale(tinta("#4a2210"), 0, .3, sporco=0, lucido=.4)
    morsi = {1: [(.150, .185, .125)], 3: [(-.17, -.19, .105)], 4: [(.165, .10, .100), (.20, -.02, .080)], 6: [(-.02, .30, .120)], 7: [(.23, -.20, .110)], 8: [(.08, .285, .110), (.20, .20, .085)]}
    fila = in_fila("TU MANCIA", TITAN, 2.98, .560, .060)
    for i, (c, x, h, mezza) in enumerate(fila):
        if c == " ":
            continue
        a = lettere(testo=c, font=TITAN, larg=1., alt=h, spazio=0, peso=None, tondo=.004, allarga=.002)
        dx, dy, g = 0, .055 + .020 * (-1)**i, r.uniform(-5, 5)
        denti = [cerchio(mx + q * .74 * math.cos(math.radians(t)), my + q * .74 * math.sin(math.radians(t)), q * .42, n=16)[:-1] for mx, my, q in morsi.get(i, []) for t in range(0, 360, 45)] + [cerchio(mx, my, q * .85, n=20)[:-1] for mx, my, q in morsi.get(i, [])]
        sag = margine(a, 0, .006, meno=denti)
        messo = lambda q: sposta(gira(q, g), x, dy)
        forma(messo(margine(sag, .014, .006)), bordo_, .0, .020, .006)
        forma(messo(margine(sag, -.010, .010)), pasta, .020, .024, .012)
        stretto, messe = margine(sag, -.034, .004), []
        for _ in range(60):                                                                    # le gocce di cioccolato, solo dove c'è biscotto e mai una sull'altra
            px, py = r.uniform(-mezza, mezza), r.uniform(-h / 2, h / 2)
            conta = sum(1 for q in stretto for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]) if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1)
            if conta % 2 and all(math.hypot(px - u, py - w) > .062 for u, w in messe):
                messe.append((px, py))
                forma(messo(disco(px, py, .017, .014)), cioc, .066, .004, .006)
        for mx, my, q in morsi.get(i, []):                                                     # le briciole
            for _ in range(4):
                bx, by = messo([[(mx + r.uniform(-.6, .6) * q, my + r.uniform(-.5, .3) * q)]])[0][0]
                forma(disco(bx, by, r.uniform(.006, .013)), pasta, .0, .006, .006)
    for k in range(26):
        forma(disco(r.uniform(-1.45, 1.45), -.300 + r.uniform(-.025, .02), r.uniform(.006, .015)), pasta, .0, .006, .006)
    forma([rett(2.02, .185, .092)], materiale(tinta("#7a2f1a"), 0, .4, sporco=.05), .0, .024, .008, 0, -.430)
    sotto("pizze · rustici · panzerotti", 0, -.430, .0405, 1.80, vernice(tinta("#fff2d8", 1.12), 0), alt=.100)


# ---------------------------------------------------------------- Melpignano
@insegna("melpignano_pordico_san_giorgio")
def f():
    """Una loggia di pietra leccese in miniatura."""
    scena(tela=(3.2, 1.4))
    chiara = lambda k=1.: materiale((.82 * k, .68 * k, .45 * k), 0, .85, (.67 * k, .53 * k, .33 * k), (5, 5, 5), .28, .45)
    forma([rett(2.98, .46, .004)], materiale((.10, .062, .036), 0, .9, sporco=.2), -.03, .01, .002, 0, -.33)
    archi, passo = [], 2.86 / 9
    for i in range(9):
        x = (i - 4) * passo
        archi.append([(x + .112 * math.cos(math.radians(a)), -.275 + .112 * math.sin(math.radians(a))) for a in range(0, 181, 9)] + [(x - .112, -.52), (x + .112, -.52)])
    forma([[(p, q - .33) for p, q in rett(2.98, .46, .004)]] + archi, chiara(), 0, .05, .006)      # gli archi
    for i in range(9):
        x = (i - 4) * passo
        tubi([[(x + .122 * math.cos(math.radians(a)), -.275 + .122 * math.sin(math.radians(a))) for a in range(0, 181, 12)]], chiara(1.05), .062, .010)
        for s in (-1, 1):
            forma([rett(.050, .024, .004)], chiara(1.05), .055, .012, .004, x + s * .134, -.278)
    forma([rett(3.02, .46, .006)], chiara(), .012, .05, .006, 0, .13)              # il fregio col nome
    forma([rett(3.10, .050, .008)], chiara(1.05), .03, .06, .010, 0, -.105)
    forma([rett(3.16, .060, .010)], chiara(1.05), .03, .08, .012, 0, .375)
    forma([rett(3.06, .036, .008)], chiara(1.05), .03, .06, .010, 0, .325)
    for i in range(10):                                                            # le palle di pietra sul cornicione
        lampadine([((i - 4.5) * .338, .452)], chiara(1.05), .06, .044)
    rosso = vernice(tinta("#8e2a1e"), .16)
    testo("PORTICI DI SAN GIORGIO", CINZEL, 0, .195, .0745, 2.80, rosso, "rilievo", .20, .01, 900)
    sotto("cucina salentina", 0, .012, .0745, 1.0, vernice(tinta("#5a3a1e"), .08), alt=.080, spazio=.10)


@insegna("melpignano_leonaldo_e_figlio_bandiera")
def f():
    bandiera(.92, 1.06)
    scudo = [[(-.41, .47), (.41, .47)] + [(.41 * math.cos(math.radians(a))**.75, .08 - .56 * math.sin(math.radians(a))**1.25) for a in range(0, 90, 6)] + [(0, -.48)] + [(-.41 * math.cos(math.radians(a))**.75, .08 - .56 * math.sin(math.radians(a))**1.25) for a in range(84, -1, -6)]]
    oro, crema = oro_dipinto(), vernice(CREMA, .05)
    z = sagoma(margine(scudo, 0, .015), tinta("#8e1f1c"), oro, largo=.032, sporco=.18)
    fig("lion", -.055, .235, z, .40, crema, alt=.38)
    fig("lion", .235, .125, z, .16, vernice(tinta("#f0c048"), .04), alt=.16)            # e figlio
    testo("Leonaldo", ALFA, 0, -.060, z, .62, crema, "rilievo", .13)
    testo("e figlio", OLEO, 0, -.180, z, .32, vernice(tinta("#f0c048"), .04), alt=.085)
    testo("carne · fornello", POPPINS, 0, -.275, z, .42, crema, alt=.045, spazio=.03, grasso=.001)


@insegna("melpignano_kalo_kalo")
def f():
    """Un ventaglio aperto."""
    scena(tela=(3.2, 1.46))
    legno_, oro = legno(tinta("#8c5228"), tinta("#603212"), .06), ottone(.05)
    seta = [materiale(tinta(a), 0, .5, tinta(b), (3, 3, 3), .03, .1) for a, b in (("#c4202c", "#ae1622"), ("#9c141e", "#880e18"))]
    yc, n, a0, piatto = -.455, 26, 84, 1.32
    p = lambda a, q: (piatto * q * math.sin(math.radians(a)), yc + q * math.cos(math.radians(a)))
    for i in range(n):                                                                    # le pieghe della tela
        a, b = -a0 + 2 * a0 * i / n, -a0 + 2 * a0 * (i + 1) / n
        forma(margine([[p(a, .36), p(a, 1.145 - .022 * (i % 2)), p(b, 1.145 - .022 * ((i + 1) % 2)), p(b, .36)]], -.0015, .002), seta[i % 2], .020 + .0015 * (i % 2), .012, .004)
        if i:
            pezzo([[p(a - .9, .05), p(a - .7, .37), p(a + .7, .37), p(a + .9, .05)]], legno_, .046)
    for a in (-a0 - .8, a0 + .8):                                                               # le stecche grosse
        forma(margine([[p(a - 4.5, .04), p(a - 1.1, 1.15), p(a + 1.1, 1.15), p(a + 4.5, .04)]], 0, .012), legno_, .040, .022, .008)
    z = .0465
    tubi([[p(a, .985) for a in range(-83, 84, 2)]], oro, z - .004, .008)
    tubi([[p(a, .400) for a in range(-83, 84, 2)]], oro, z - .004, .008)
    for a in range(-78, 79, 12):                                                                # i fiorellini sul bordo
        fiore(*p(a, 1.060), .036, vernice(tinta("#ffd76a"), 0), vernice(tinta("#fff4e0"), 0), z, 6)
    lampadine([(0, yc)], oro, .070, .048)
    fiocco = materiale(tinta("#c4202c"), 0, .5, sporco=.02)
    for k in range(7):
        tubi([curva([(.01, yc - .02), (.16 + .012 * k, yc - .055), (.34 + .010 * k, yc - .035 - .009 * k)], False)], fiocco, .040, .008)
    crema, giro = vernice(tinta("#fff4da", 1.15), .02), arco(1.75)
    testo("Kalò Kalò", OLEO, 0, .335, z + .001, 2.02, crema, "rilievo", .350, .01, piega=giro, contorno=(vernice(tinta("#4c060c"), 0), .018))
    testo("antipasti · primi · dolci", POPPINS, 0, .028, z + .001, 1.55, vernice(tinta("#ffe08a", 1.1), 0), alt=.105, spazio=.03, piega=arco(2.0), grasso=.0014)


@insegna("melpignano_fabio_er")
def f():
    """Il nome tagliato a metà dalle forbici."""
    scena(tela=(3.2, 1.46))
    blu, crema = materiale(tinta("#1d2a4c"), 0, .3, tinta("#16203c"), (3, 3, 3), .06, lucido=.4), vernice(tinta("#fff8ea", 1.15), .02)
    lama, rosso = materiale((.76, .76, .79), .65, .20, (.66, .66, .70), (2, 6, 2), .04), materiale(tinta("#d8281e"), 0, .15, tinta("#bc1c12"), (3, 3, 3), .03, lucido=1)
    taglio, x0 = .165, -.340
    nome = [[(x + x0, y + .165) for x, y in a] for a in lettere(testo="FABIO ER", font=LILITA, larg=2.36, alt=.560, spazio=.03, peso=None, tondo=.0015, allarga=0.)]
    sopra = margine(nome, 0, .001, meno=[[(-2, -1), (2, -1), (2, taglio), (-2, taglio)]])
    sotto_ = margine(nome, 0, .001, meno=[[(-2, 1), (2, 1), (2, taglio), (-2, taglio)]])
    apri = lambda a, g: [[(x - 1.60, y + taglio) for x, y in r] for r in gira([[(x + 1.60, y - taglio) for x, y in r] for r in a], g)]          # la metà di sopra si alza, cerniera a sinistra
    for k, (pezzi, g) in enumerate(((sopra, 1.7), (sotto_, -.5))):
        pezzi = apri(pezzi, g)
        forma(margine(pezzi, .026, .004, unione=True), crema, .0 + .0022 * k, .001, .0005)
        forma(pezzi, blu, .012, .034, .003)
    px, py = .900, .190                                                                      # il perno
    for s, z in ((1, .064), (-1, .082)):
        g = s * 3.6
        lungo_ = [(-.80, s * -.006), (-.42, s * .044), (.0, s * .068), (.14, s * .050), (.14, s * -.040), (.0, s * -.045)]
        forma(margine(sposta(gira([lungo_], -g), px, py), 0, .003), lama, z, .010, .003)
        braccio = curva([(.10, s * .04), (.22, s * -.005), (.33, s * -.065)], False)
        tubi([sposta(gira([braccio], -g), px, py)[0]], rosso, z + .010, .034)
        tubi([sposta([cerchio(0, 0, .182, .135, 40)], px + .455, py - s * .195)[0]], rosso, z + .010, .036)
    lampadine([(px, py)], ottone(.03), .092, .030)
    forma([rett(2.10, .175, .085)], blu, .0, .018, .006, 0, -.430)
    sotto("taglio · colore · piega", 0, -.432, .0305, 1.78, crema, alt=.110)


@insegna("melpignano_gaetanino")
def f():
    """La tabella dell'oculista: finché leggi il nome, ci vedi."""
    scena(tela=(3.2, 1.36))
    forma([[(x, y + .04) for x, y in rett(3.06, 1.16, .05)]], materiale((.60, .60, .62), .7, .3, sporco=.10), .0, .070, .015)
    forma([[(x, y + .04) for x, y in rett(2.94, 1.04, .03)]], materiale(tinta("#fdfcf4", 1.12), 0, .4, sporco=.03, acceso=.35), .096, .006, .002)
    z, nero = .1072, vernice(tinta("#17171a"), 0)
    rosso, verde = vernice(tinta("#d8281e"), 0), vernice(tinta("#2f8f3e"), 0)
    testo("GAETANINO", ARCHIVO, 0, .300, z, 2.56, nero, alt=.340, spazio=.06)
    pezzo([rett(2.56, .020, .002)], rosso, z, y=.085)
    testo("OCCHIALI · LENTI", ARCHIVO, 0, -.030, z, 1.76, nero, alt=.125, spazio=.10)
    pezzo([rett(1.76, .014, .002)], verde, z, y=-.125)
    testo("M E L P I G N A N O", ARCHIVO, 0, -.200, z, 1.20, nero, alt=.072, spazio=.06)
    testo("SE LEGGI QUI NON TI SERVONO", ARCHIVO, 0, -.305, z, 1.10, nero, alt=.042, spazio=.10)
    testo("E SE STRIZZI GLI OCCHI ENTRA PURE", ARCHIVO, 0, -.385, z, .86, nero, alt=.025, spazio=.12)
    for k, (t, y) in enumerate((("1", .300), ("2", -.030), ("3", -.200), ("4", -.305))):
        testo(t, ARCHIVO, -1.395, y, z, .08, rosso, alt=.060)
    tubi([[(1.52, -.50), (.945, -.075)]], legno(tinta("#c08a48"), tinta("#a06a30"), .05), .150, .017)                          # la bacchetta
    tubi([[(.990, -.108), (.930, -.064)]], rosso, .152, .019)


@insegna("melpignano_a_u")
def f():
    """Il lupo che ulula alla luna: a-uuu!"""
    scena(tela=(3.2, 1.46))
    grigio, scuro_, chiaro = materiale(tinta("#5a6478"), 0, .8, tinta("#465064"), (9, 9, 9), .03, .5), materiale(tinta("#343c50"), 0, .8, sporco=.03, rilievo=.4), materiale(tinta("#aab4c4"), 0, .8, sporco=.03, rilievo=.3)
    luna, cratere, notte = materiale(tinta("#ffe9a0", 1.12), 0, .7, tinta("#f8d878"), (3, 3, 3), .03, .15, acceso=.12), materiale(tinta("#f0ca68"), 0, .8, sporco=0), vernice(tinta("#1c2f6a"), .02)
    cx, cy = .74, .115
    forma(disco(cx, cy, .540), luna, .0, .040, .050)
    for x, y, q in ((cx - .32, cy + .29, .065), (cx + .36, cy + .24, .045), (cx + .26, cy - .36, .055), (cx - .18, cy - .38, .036), (cx + .06, cy + .40, .040), (cx - .45, cy - .10, .030)):
        forma(disco(x, y, q), cratere, .1395, .002, .002)
    testo("A&U", TITAN, cx, cy + .005, .1445, .98, notte, "rilievo", .400, .05)
    colle = curva([(-1.54, -.20), (-1.20, -.165), (-.80, -.195), (-.30, -.275), (.30, -.330), (.90, -.330), (1.40, -.300), (1.54, -.340)], False)
    forma(margine([colle + [(1.54, -.545), (-1.54, -.545)]], 0, .010), materiale(tinta("#27406a"), 0, .8, tinta("#1c3054"), (5, 5, 5), .04, .3), .100, .060, .020)
    coda = curva([(-1.34, -.12), (-1.50, -.02), (-1.52, .16), (-1.44, .26), (-1.38, .10), (-1.26, .0), (-1.16, -.10)])
    forma([coda], scuro_, .060, .040, .025)
    corpo = curva([(-1.32, -.20), (-1.36, -.02), (-1.22, .13), (-1.05, .24), (-.97, .36), (-.82, .455), (-.64, .565), (-.47, .650), (-.40, .620), (-.45, .545), (-.53, .465), (-.44, .475), (-.340, .480), (-.36, .435), (-.51, .350), (-.62, .24), (-.64, .10), (-.60, -.06), (-.56, -.22), (-.68, -.24), (-.76, -.08), (-.90, -.10), (-.96, -.23), (-1.10, -.25)])
    for dx, dy, zz in ((.10, .035, .060), (0, 0, .150)):                                        # le orecchie, all'indietro
        forma(margine([[(-.90 + dx, .40 + dy), (-1.13 + dx, .52 + dy), (-1.07 + dx, .33 + dy), (-.95 + dx, .28 + dy)]], 0, .008), scuro_, zz, .030, .024)
    forma(margine([corpo], 0, .004), grigio, .090, .050, .035)
    z = .2105
    forma([curva([(-.66, .20), (-.76, .26), (-.82, .12), (-.78, -.04), (-.70, .0), (-.66, .10)])], chiaro, z - .004, .006, .006)
    tubi([curva([(-.80, .410), (-.75, .432), (-.70, .424)], False)], vernice((.02, .02, .03), 0), z, .011)
    lampadine([(-.425, .640)], vernice((.02, .02, .03), 0), .190, .036)
    for k, (x, y, q) in enumerate(((-.24, .570, .10), (-.05, .610, .125), (.13, .610, .11))):
        testo("u", FREDOKA, x, y, .150 if x > .1 else .02, .2, notte, "rilievo", q, contorno=(vernice(tinta("#fff6e2", 1.1), 0), .014), gradi=12)
    sotto("spesa di tutti i giorni", .10, -.440, .2015, 1.70, vernice(tinta("#ffe9a0", 1.12), 0), alt=.108)
    for x, y, q in ((-1.36, .56, .050), (-.20, .32, .040), (1.46, .56, .042), (-.28, .02, .030), (1.46, -.12, .034)):
        forma(margine(stella(x, y, q, 5, .42), 0, .002), luna, .0, .008, .004)


# ---------------------------------------------------------------- Corsano
@insegna("corsano_il_brigantino")
def f():
    """Una vela gonfia sul suo pennone."""
    scena(tela=(3.2, 1.5))
    legna, corda = legno(tinta("#7a4a24"), tinta("#4d2a11"), .2), vernice(tinta("#c9ab74"), .12)
    tubi([[(-1.56, .60), (1.56, .60)]], legna, .06, .042)
    lampadine([(-1.56, .60), (1.56, .60)], legna, .06, .055)
    su = [(-1.30 + 2.60 * k / 24, .545 - .018 * abs(math.sin(k * math.pi / 4))) for k in range(25)]
    lato = [(1.30 + .16 * math.sin(math.pi / 2 * t / 10)**1.5, .545 - 1.01 * t / 10) for t in range(1, 11)]
    giu = [(1.46 - 2.92 * k / 30, -.465 + .13 * math.sin(math.pi * k / 30)) for k in range(1, 30)]
    vela = [su + lato + giu + [(-x, y) for x, y in lato[::-1]]]
    tela_ = materiale(tinta("#f0e2c2"), 0, .9, tinta("#e2cfa2"), (2.2, .9, 2), .30, .25)
    forma(vela, tela_, 0, .012, .005)
    for x in (-.98, -.49, .49, .98):                                                    # le cuciture dei teli
        tubi([[(x * (1 + .10 * t), .53 - .93 * t) for t in (0, .5, 1)]], vernice(tinta("#cdb888"), .1), .021, .0035)
    for k in range(7):
        x = -1.30 + 2.60 * k / 6
        tubi([cerchio(x, .575, .035, .060, 16)], corda, .06, .011)
    for s in (-1, 1):
        tubi([[(s * 1.45, -.45), (s * 1.56, -.56)]], corda, .02, .012)
    z, rosso, bruno = .0225, vernice(tinta("#a3281c"), .08), vernice(tinta("#3a1c10"), .05)
    fig("caravel", 0, .375, z, .30, bruno, alt=.26)
    for s, t in ((-1, "PIZ"), (1, "ZERIA")):
        testo(t, RYE, s * .48, .365, z, .48, bruno, alt=.10, spazio=.06)
    testo("Il Brigantino", RYE, 0, .055, z, 2.34, rosso, "rilievo", .32, grasso=.002)
    sotto("pizza al metro · asporto", 0, -.215, z, 1.65, bruno, alt=.105)


@insegna("corsano_petalo")
def f():
    """Lettere sole sul muro: la O è il fiore, e perde i petali."""
    scena(tela=(3.2, 1.3))
    rosa = materiale(tinta("#e0457a"), 0, .28, tinta("#c93468"), (3, 3, 3), .12, lucido=.5)
    chiaro, verde = materiale(tinta("#f48fb0"), 0, .3, tinta("#ea7a9e"), (4, 4, 4), .10, lucido=.4), vernice(tinta("#3f7a45"), .10)
    foglia = lambda a, b: [cerchio(0, b * .55, a, b * .50, 28)[:-1]]
    testo("Petal", PACIFICO, -.42, .04, 0, 2.10, rosa, "scatola", .78, grasso=.004)
    x, y = 1.02, .0
    tubi([[(x + .10 * math.sin(t / 5), y - .12 - .47 * t / 10) for t in range(11)]], verde, .02, .018)
    for i in range(8):
        if i != 5:
            forma(gira(foglia(.092, .34), 45 * i + 10), chiaro if i % 2 else rosa, .02 + .0015 * i, .014, .010, x, y)
    forma(disco(x, y, .105), materiale(tinta("#f2b92a"), 0, .5, tinta("#d99a18"), (12, 12, 12), .06, .5), .05, .012, .014)
    for px, py, g in ((1.36, -.33, 62), (.74, -.47, 105)):
        forma(gira(foglia(.080, .26), g), rosa, 0, .010, .008, px, py)
    forma([rett(1.36, .20, .10)], verde, 0, .016, .005, -.42, -.46)
    sotto("fiori · piante", -.42, -.46, .027, 1.05, vernice(CREMA, .05), alt=.110)


@insegna("corsano_interregionale")
def f():
    """Il biglietto del treno, già bucato dal controllore."""
    scena(tela=(3.2, 1.40))
    carta, bordo = materiale(tinta("#f4dfae"), 0, .75, tinta("#e4c88c"), (2.2, 2.2, 2.2), .20, .15), vernice(tinta("#8c2a1c"), .08)
    foglio = [rett(3.04, 1.12, .05)]
    morsi = [cerchio(s * 1.52, .080 + y, .050, n=20)[:-1] for s in (-1, 1) for y in (-.42, -.28, -.14, 0, .14, .28, .42)]
    buco = margine(stella(1.02, .420, .098, 4, .50, 45), 0, .008)
    base = margine(sposta(foglio, 0, .080), 0, .004, meno=morsi + buco)
    forma(gira(base, 1.6), carta, .0, .010, .004)
    z = .0195
    g = lambda a: gira(a, 1.6)
    pezzo(g(sposta(telaio(2.78, .96, .02, .012), 0, .080)) + g(sposta(telaio(2.72, .90, .01, .004), 0, .080)), bordo, z)
    for y in (-.330, -.278, -.226, -.174, .286, .338, .390, .442, .494):                              # la riga da strappare
        pezzo(g(sposta([rett(.010, .030, .002)], .700, y)), bordo, z)
    nero, rosso = vernice(tinta("#2a1c14"), .02), vernice(tinta("#b3281a"), .03)
    pos = lambda x, y: g([[(x, y)]])[0][0]
    testo("CORSANO - LECCE", OSWALD, *pos(-.710, .415), z, 1.10, nero, alt=.105, spazio=.06, gradi=1.6, peso=500)
    testo("2ª CLASSE", OSWALD, *pos(.285, .415), z, .66, rosso, alt=.105, spazio=.06, gradi=1.6, peso=500)
    testo("INTERREGIONALE", ANTON, *pos(0, .075), z, 2.52, rosso, "rilievo", .330, .02, gradi=1.6)
    testo("caffè in ghiaccio · panini", POPPINS, *pos(-.300, -.235), z, 1.92, nero, alt=.100, spazio=.03, gradi=1.6, grasso=.0012)
    testo("N° 0366", ANTON, *pos(1.030, -.245), z, .50, nero, alt=.110, spazio=.05, gradi=1.6)


@insegna("corsano_coiffeusa_emanuela")
def f():
    """Il phon acceso, e i capelli che volano col nome."""
    scena(tela=(3.2, 1.1))
    menta, scuro_, acciaio = materiale(tinta("#46b8a8"), 0, .16, tinta("#38a294"), (3, 3, 3), .02, lucido=1), materiale((.03, .03, .035), 0, .4, sporco=.03, lucido=.3), materiale((.72, .72, .75), .7, .22, sporco=.04)
    forma(margine([[(-1.28, .05), (-1.02, .05), (-.98, -.30), (-1.03, -.495), (-1.24, -.495), (-1.27, -.30)]], 0, .025), menta, .0, .050, .028)                 # il manico
    for y in (-.13, -.22):
        forma([rett(.075, .050, .015)], scuro_, .106, .008, .005, -1.14, y)
    corpo = curva([(-1.52, .21), (-1.46, .40), (-1.26, .475), (-1.02, .440), (-.80, .370), (-.62, .350), (-.62, .060), (-.80, .045), (-1.02, -.030), (-1.26, -.060), (-1.46, .020)])
    forma(margine([corpo], 0, .008), menta, .040, .060, .040)
    forma(disco(-1.245, .210, .160), acciaio, .180, .008, .008)
    for k in range(4):
        pezzo([cerchio(-1.245, .210, .034 + .032 * k, n=36)[:-1], cerchio(-1.245, .210, .024 + .032 * k, n=36)[:-1]], scuro_, .2045)
    forma([rett(.115, .345, .02)], scuro_, .050, .070, .014, -.590, .205)
    r = random.Random(6)
    capelli = [materiale(tinta(a), 0, .35, tinta(b), (4, 20, 4), 0, .3, lucido=.5) for a, b in (("#8c3a1c", "#6a2610"), ("#a84a22", "#8c3a1c"), ("#c46a30", "#a84a22"))]
    onda = lambda x: .055 * math.sin(2.7 * (x + .5)) * min(1, (x + .55) * 1.6)
    for i in range(44):                                                                    # le ciocche al vento
        a = -1 + 2 * i / 43
        fine = 1.545 - r.uniform(0, .24) - .10 * abs(a)
        punti = []
        for k in range(31):
            x = -.530 + (fine + .530) * k / 30
            t = (x + .53) / 2.07
            apre = .115 + .185 * min(1, t * 2.4) - .100 * max(0, t - .72) / .28
            punti.append((x, .175 - .050 * t + a * apre + onda(x) + .012 * math.sin(9 * x + i)))
        tubi([punti], capelli[i % 3], .025 + .006 * (i % 3), .0135)
    z, crema, prugna = .062, vernice(tinta("#fff8ec", 1.15), .02), vernice(tinta("#5a1238"), .02)
    piega = lambda x, y: (x, y + onda(x + .52))
    testo("Coiffeuse", OLEO, .24, .350, z, 1.00, prugna, "rilievo", .185, contorno=(crema, .026))
    testo("Manuela", PACIFICO, .500, .055, z + .004, 1.72, prugna, "rilievo", .370, piega=piega, contorno=(crema, .032))
    forma([rett(1.34, .165, .080)], prugna, .0, .018, .006, .420, -.440)
    sotto("taglio · piega", .420, -.442, .0305, 1.06, crema, alt=.105)


@insegna("corsano_illogic")
def f():
    """La tastiera di un computer, coi tasti nell'ordine giusto."""
    scena(tela=(3.2, 1.40))
    beige, tasto, scuro_ = materiale(tinta("#d8ceb4"), 0, .5, tinta("#c8bc9c"), (2, 2, 2), .12), materiale(tinta("#f6f0e0", 1.08), 0, .4, sporco=.06), materiale(tinta("#8f8a80"), 0, .4, sporco=.06)
    rosso, nero = materiale(tinta("#d8402a"), 0, .35, sporco=.03, lucido=.4), vernice(tinta("#26262c"), 0)
    y0 = .010
    forma([[(x, y + y0) for x, y in rett(3.10, 1.10, .05)]], beige, .0, .060, .015)
    forma([[(x, y + y0) for x, y in rett(2.98, .98, .025)]], vernice(tinta("#6a6456"), .10), .0905, .001, .0005)
    z = .0925
    def un_tasto(x, y, w, h, m, dz=0., g=0.):
        forma(sposta(gira([rett(w, h, .018)], g), x, y), m, z + dz, .030, .012)
        forma(sposta(gira([rett(w * .86, h * .84, .016)], g), x, y + h * .02), m, z + dz + .0535, .004, .003)
        return z + dz + .0637
    for k, t in enumerate(("esc", "?", "!", "?!", "boh", "ma", "se", "x", "mah", "ok", "no")):
        x = -1.350 + .270 * k
        zz = un_tasto(x, y0 + .385, .245, .165, scuro_ if k % 5 == 0 else tasto)
        testo(t, POPPINS, x, y0 + .388, zz, .180, vernice(tinta("#fff6e2", 1.1), 0) if k % 5 == 0 else nero, alt=.085)
    for k, c in enumerate("ILLOGIC"):
        x = -1.272 + .424 * k
        su = k == 3
        zz = un_tasto(x, y0 + .040 + (.018 if su else 0), .400, .460, rosso if su else tasto, .030 if su else 0., 7 if su else 0)
        lettera(c, ARCHIVO, x, y0 + .045 + (.018 if su else 0), zz, .300, vernice(tinta("#fff6e2", 1.12), .02) if su else nero, "rilievo", .280, 7 if su else 0)
    un_tasto(-1.27, y0 - .345, .405, .220, scuro_)
    un_tasto(1.27, y0 - .345, .405, .220, scuro_)
    zz = un_tasto(0, y0 - .345, 2.08, .220, tasto)
    sotto("computer · riparazioni", 0, y0 - .342, zz, 1.72, nero, alt=.105)
    for s in (-1, 1):
        pezzo(margine([sposta(gira([[(-.060, -.035), (.060, 0), (-.060, .035)]], 0 if s > 0 else 180), s * 1.27, y0 - .342)[0]], 0, .003), vernice(tinta("#fff6e2", 1.1), 0), zz)


# ---------------------------------------------------------------- Salice
@insegna("salice_capostazione_bandiera")
def f():
    bandiera(.88, .96)
    bianco, verde = vernice(BIANCO, .16), materiale(tinta("#1f8a45"), 0, .3, tinta("#187238"), (3, 3, 3), .14, lucido=.5)
    forma([rett(.085, .25, .03)], legno(tinta("#8a5226"), tinta("#5a3012"), .15, lucido=.3), .01, .03, .012, 0, -.335)
    forma([cerchio(0, .055, .405, n=80)[:-1]], bianco, 0, .03, .010)
    forma([cerchio(0, .055, .325, n=80)[:-1]], verde, .045, .004, .003)
    testo("Bar", OLEO, 0, .220, .055, .26, vernice(tinta("#ffdf6b"), .03), alt=.12)
    testo("CAPO", OSWALD, 0, .085, .055, .46, bianco, "rilievo", .13, .05, 700)
    testo("STAZIONE", OSWALD, 0, -.070, .055, .48, bianco, "rilievo", .13, .02, 700)
    testo("caffè in ghiaccio · panini", POPPINS, 0, .4225, .0505, .92, vernice(tinta("#0f5427"), 0), alt=.055, grasso=.001, piega=arco(.3675))


@insegna("salice_gin_gin")
def f():
    """Neon vero: due tubi che seguono il nome, su un fondo tagliato attorno."""
    scena(.35, .22, "AgX", tela=(3.2, 1.3))
    rosa, ciano, oro = (materiale(c, sporco=0, acceso=q) for c, q in (((1, .05, .28), 7), ((.04, .75, 1), 5), ((1, .48, .06), 5)))
    larghe = [[(x + .34, y) for x, y in a] for a in lettere(testo="Gin Gin", font=PACIFICO, larg=2.10, allarga=.085)]
    fondo = margine([max(larghe, key=len)] + larghe + [cerchio(-1.03, .03, .53, .56, 60)[:-1], [(p + .36, q - .44) for p, q in rett(1.9, .22, .08)]], .02, .03, True)
    forma([max(fondo, key=len)], materiale((.016, .016, .022), 0, .3, sporco=.08, lucido=.5), 0, .03, .008)
    tubi(lettere(testo="Gin Gin", font=PACIFICO, larg=2.02, neon=True), rosa, .085, .0125, .34, .03)
    for s in (-1, 1):                                                              # due calici che si toccano
        g = lambda punti: [[(x - 1.03 + s * .20, y - .03) for x, y in a] for a in gira(punti, s * 13)]
        tubi(g([[(-.135, .27), (-.115, .10), (-.05, .0), (.05, .0), (.115, .10), (.135, .27), (-.135, .27)], [(0, 0), (0, -.26)], [(-.10, -.26), (.10, -.26)]]), ciano, .085, .0105)
        tubi(g([[(-.118, .15), (-.04, .165), (.04, .14), (.118, .155)]]), oro, .085, .009)
    tubi([[(-1.03 + .07 * math.cos(math.radians(a)), .36 + .07 * math.sin(math.radians(a))), (-1.03 + .15 * math.cos(math.radians(a)), .36 + .15 * math.sin(math.radians(a)))] for a in (40, 90, 140)], oro, .085, .009)
    tubi(lettere(testo="aperitivi · musica", font=COMFORTAA, larg=1.34, neon=True), ciano, .075, .0062, .36, -.44)
    lampadine([(.412, -.445)], ciano, .075, .011)


@insegna("salice_a_legna_cotta")
def f():
    """La catasta di legna del forno."""
    scena(tela=(3.2, 1.46))
    r = random.Random(41)
    legni = [materiale(tinta(a), 0, .75, tinta(b), (12, 12, 12), .08, .4) for a, b in (("#e4bd84", "#c8965a"), ("#d8a868", "#b87f42"), ("#ecca98", "#d4a86c"))]
    corteccia, anello = materiale(tinta("#5a3c24"), 0, .9, tinta("#3c2614"), (14, 14, 14), .1, .9), vernice(tinta("#a87440"), .02)
    k = 0
    for riga, (n, y) in enumerate(((11, -.400), (10, -.155), (11, .090), (10, .335), (7, .560))):                                # i tronchetti visti di testa
        for i in range(n):
            x, q = (i - (n - 1) / 2) * .283 + r.uniform(-.010, .010), r.uniform(.122, .138)
            k += 1
            forma(sposta([[(px * (1 + .05 * math.sin(3 * j * .3 + k)), py * (1 + .05 * math.cos(2 * j * .3 + k))) for j, (px, py) in enumerate(cerchio(0, 0, q, n=26)[:-1])]], x, y + r.uniform(-.008, .008)), corteccia, .004 * (k % 4), .040, .008)
            zz = .004 * (k % 4) + .0565
            forma(disco(x, y, q - .020), legni[k % 3], zz - .002, .004, .002)
            for f_ in (.72, .46, .20):
                e = (q - .020) * f_
                pezzo([cerchio(x + .004, y, e + .0035, n=24)[:-1], cerchio(x + .004, y, e, n=24)[:-1]], anello, zz + .0066)
    asse = legno(tinta("#7a4a26"), tinta("#4e2c12"), .15)
    bordo = [(-1.42, .345), (1.40, .360), (1.45, .180), (1.42, -.02), (1.44, -.175), (-1.41, -.190), (-1.45, .03), (-1.42, .200)]
    forma(margine([bordo], 0, .015), corteccia, .080, .030, .012)
    forma(margine([bordo], -.028, .012), asse, .120, .014, .008)
    z, crema = .1515, vernice(tinta("#ffedc4", 1.15), .02)
    testo("A Legna Còtta", SANSITA, 0, .165, z, 2.30, crema, "rilievo", .300)
    sotto("pane · friselle · pizzi", 0, -.080, z, 1.72, vernice(tinta("#ffc65a", 1.1), 0), alt=.100)
    lama = materiale((.70, .70, .73), .7, .25, sporco=.12)
    tubi([curva([(1.50, -.500), (1.20, -.420), (.80, -.400), (.52, -.330)], False)], legno(tinta("#d8a868"), tinta("#b8843e"), .05), .175, .026)       # l'accetta
    forma(margine([[(.470, -.255), (.620, -.270), (.640, -.360), (.560, -.500), (.400, -.520), (.330, -.470), (.440, -.390)]], 0, .010), lama, .165, .020, .012)


@insegna("salice_lo_scarapocchio")
def f():
    """Uno scarabocchio a pastello, grande come il muro."""
    scena(tela=(3.2, 1.46))
    r = random.Random(77)
    cere = [materiale(tinta(a), 0, .7, tinta(b), (26, 26, 26), 0, .6) for a, b in (("#2a7fd0", "#1f6ab4"), ("#f2b21c", "#e09c08"), ("#e2402c", "#c82c1a"))]
    zig = []
    for i in range(62):                                                                    # avanti e indietro, senza staccare la mano
        x = -1.38 + 2.62 * i / 61
        alto = .52 * math.sqrt(max(0, 1 - (x / 1.52)**2)) + .06
        zig.append((x + .14 * (1 if i % 2 else -1) + r.uniform(-.03, .03), .10 + (alto if i % 2 else -alto) * r.uniform(.84, 1.04)))
    tubi([curva(zig, False, 7)], cere[1], .015, .0165)
    giro = [((1.36 + .06 * math.sin(k * .9)) * math.cos(k * .21) - .06, .10 + (.50 + .05 * math.sin(k * 1.3)) * math.sin(k * .21)) for k in range(76)]
    tubi([curva(giro, False, 4)], cere[0], .040, .015)
    pastello = materiale(tinta("#e2402c"), 0, .5, tinta("#d03420"), (6, 6, 6), 0, .1)
    carta = materiale(tinta("#c42c1a"), 0, .8, sporco=.05)
    corpo = [[(-.36, -.070), (.20, -.070), (.36, -.022), (.36, .022), (.20, .070), (-.36, .070)]]
    forma(margine(sposta(gira(corpo, 212), 1.20, -.315), 0, .010), pastello, .080, .040, .025)
    forma(sposta(gira([rett(.46, .160, .006)], 212), 1.20 + .11 * math.cos(math.radians(32)), -.315 + .11 * math.sin(math.radians(32))), carta, .080, .068, .014)
    z, blu, crema = .065, materiale(tinta("#1b2f6e"), 0, .6, tinta("#142456"), (20, 20, 20), 0, .4), vernice(tinta("#fffaf0", 1.15), 0)
    testo("Lo", CAVEAT, -1.13, .400, z, .36, blu, "rilievo", .290, gradi=9, grasso=.006, contorno=(crema, .034))
    testo("Scarabocchio", CAVEAT, -.020, .110, z + .004, 2.44, blu, "rilievo", .500, gradi=3, grasso=.006, contorno=(crema, .036))
    testo("cartoleria · scuola", CAVEAT, -.300, -.330, z + .008, 1.50, cere[2], "rilievo", .150, gradi=2, grasso=.004, contorno=(crema, .030))


@insegna("salice_del_plebiscito")
def f():
    """L'urna del voto, con la scheda che entra: ha vinto il sì."""
    scena(tela=(3.2, 1.46))
    legno_, carta, nero, rosso = legno(tinta("#a86a30"), tinta("#8a5220"), .10), materiale(tinta("#fdf8ea", 1.1), 0, .7, sporco=.05), vernice(tinta("#26262c"), 0), vernice(tinta("#c8281e"), 0)
    q = lambda a: sposta(gira(a, -5), .10, .245)                                                # la scheda
    forma(q([rett(1.72, .74, .006)]), carta, .0, .006, .002)
    z = .0105
    pezzo(q(telaio(1.62, .64, .004, .008)), nero, z)
    for x, t, si in ((-.50, "SÌ", True), (.32, "NO", False)):
        px, py = q([[(x, .105)]])[0][0]
        testo(t, ARCHIVO, px, py, z, .34, nero, alt=.190, gradi=-5)
        pezzo(q(sposta(telaio(.250, .230, .006, .016), x + .320, .105)), nero, z)
        if si:
            for a, b in (((-.105, -.095), (.120, .125)), ((-.110, .105), (.110, -.100))):
                pezzo(margine(q([striscia([(x + .320 + a[0] + (b[0] - a[0]) * k / 6, .105 + a[1] + (b[1] - a[1]) * k / 6) for k in range(7)], .040)[0]]), 0, .003), rosso, z + .0016 + (.0012 if a[1] > 0 else 0))
    forma([rett(2.90, .100, .015)], legno_, .040, .090, .012, 0, -.030)
    forma([rett(2.06, .026, .006)], vernice((.02, .015, .01), 0), .1545, .001, .0005, .08, -.018)
    forma([rett(2.76, .480, .02)], legno_, .020, .080, .012, 0, -.305)
    for s in (-1, 1):
        for y in (-.115, -.490):
            forma([rett(.200, .055, .01)], ottone(.05), .1245, .006, .004, s * 1.27, y)
            forma([rett(.055, .150, .01)], ottone(.05), .1250, .007, .004, s * 1.345, y + (-.05 if y > -.3 else .05))
    crema = vernice(tinta("#fff2d6", 1.12), .02)
    testo("Del Plebiscito", OLEO, 0, -.265, .1245, 2.16, crema, "rilievo", .265, .01)
    sotto("caffè · pasticciotti", 0, -.462, .1245, 1.36, vernice(tinta("#ffd97a", 1.1), 0), alt=.085)


@insegna("salice_elettrizzando")
def f():
    """La spina e la presa: manca poco, e già scintilla."""
    scena(tela=(3.2, 1.40))
    nero, avorio, ott = materiale((.045, .045, .055), 0, .3, sporco=.04, lucido=.6), materiale(tinta("#f6eeda", 1.08), 0, .25, tinta("#ece0c4"), (2, 2, 2), .06, lucido=.6), ottone(.03)
    blu = materiale(tinta("#1f4fa8"), 0, .2, tinta("#1a4392"), (2, 2, 2), .04, lucido=.8)
    y0 = .060
    tubi([curva([(-1.34, y0), (-1.50, y0 - .02), (-1.545, y0 - .22), (-1.42, -.475), (-1.10, -.50), (-.60, -.485), (.0, -.500), (.70, -.470), (1.05, -.500)], False)], nero, .040, .034)
    corpo = curva([(-1.36, y0), (-1.33, y0 + .17), (-1.16, y0 + .275), (-.6, y0 + .315), (.20, y0 + .335), (.52, y0 + .320), (.585, y0 + .20), (.585, y0 - .20), (.52, y0 - .320), (.20, y0 - .335), (-.6, y0 - .315), (-1.16, y0 - .275), (-1.33, y0 - .17)])
    for s in (-1, 0, 1):
        tubi([[(.55, y0 + s * .170), (.900, y0 + s * .170)]], ott, .060, .034)
    forma([corpo], blu, .0, .070, .045)
    z, crema = .1605, vernice(tinta("#fff8ea", 1.12), .02)
    testo("Elettrizzando", RACING, -.38, y0 + .070, z + .001, 1.72, vernice(tinta("#ffe03a", 1.12), .02), "rilievo", .290, .01)
    sotto("computer · riparazioni", -.38, y0 - .160, z + .001, 1.48, crema, alt=.095)
    forma([[(x + 1.36, y + y0) for x, y in rett(.40, .92, .05)]], avorio, .0, .080, .020)
    forma([[(x + 1.36, y + y0) for x, y in rett(.27, .66, .04)]], avorio, .1205, .010, .008)
    for s in (-1, 0, 1):
        forma(disco(1.36, y0 + s * .170, .044), nero, .1465, .001, .0005)
    lampo = materiale(tinta("#ffe03a", 1.2), 0, .3, sporco=0, acceso=1.2)
    for x, y, g, k in ((1.02, .335, 14, .82), (1.02, y0 - .010, -6, .95), (1.03, -.250, -24, .80)):      # le scintille
        a = [(-.035, .150), (.055, .150), (.022, .040), (.070, .040), (-.040, -.160), (-.010, -.020), (-.062, -.020)]
        forma(margine(sposta(gira([[(px * k * 1.25, py * k) for px, py in a[::-1]]], g), x, y), 0, .004), lampo, .110, .012, .005)
    for x, y, q in ((.82, .480, .055), (1.16, .600, .045), (.80, -.340, .050)):
        forma(margine(stella(x, y, q, 4, .22), 0, .003), lampo, .100, .006, .003)


# ---------------------------------------------------------------- Sogliano
@insegna("sogliano_il_due_di_coppe")
def f():
    """Il panno verde del tavolo e le carte in mano."""
    scena(tela=(3.2, 1.4))
    asse = legno(tinta("#6b3a1c"), tinta("#42200d"), .2, lucido=.4)
    tavolo = [rett(3.06, .94, .30)]
    forma(tavolo, asse, 0, .03, .012)
    forma(margine(tavolo, -.055), materiale(tinta("#1f6b3e"), 0, .95, tinta("#1a5a34"), (60, 60, 60), .16, .35), .050, .004, .002)
    z, oro, rosso, blu = .0585, vernice(tinta("#e2a01c"), .03), vernice(tinta("#c4281e"), .03), vernice(tinta("#2a62b8"), .03)
    coppa = [(.125 * math.cos(math.radians(t)), .06 + .145 * math.sin(math.radians(t))) for t in range(180, 361, 12)]
    coppa = [(-.125, .10)] + coppa[:7] + [(-.026, -.095), (-.09, -.130), (-.09, -.150), (.09, -.150), (.09, -.130), (.026, -.095)] + coppa[9:] + [(.125, .10)]
    for k, (g, dx) in enumerate(((24, -.20), (7, -.03), (-10, .16))):                 # tre carte a ventaglio: davanti il due di coppe
        x, y, q = -.98 + dx, .02 - abs(dx) * .12, z + .012 * k
        forma(gira([rett(.52, .86, .04)], g), materiale(tinta("#fbf6e6", 1.1), 0, .35, sporco=.08), q, .006, .002, x, y)
        pezzo(gira(telaio(.47, .81, .03, .006), g), blu, q + .010, x=x, y=y)
        if k < 2:
            pezzo(gira(disco(-.155, .30, .045), g), oro if k else rosso, q + .010, x=x, y=y)
        else:
            for s in (-1, 1):
                (px, py), = gira([[(0, s * .195)]], g)[0]
                a = g + (0 if s > 0 else 180)
                pezzo(gira([coppa], a), oro, q + .010, x=x + px, y=y + py)
                pezzo(gira([[(-.118, .035), (.118, .035), (.110, -.002), (-.110, -.002)]], a), rosso, q + .012, x=x + px, y=y + py)
                pezzo(gira([cerchio(0, .10, .112, .016)[:-1]], a), rosso, q + .012, x=x + px, y=y + py)
    crema = vernice(CREMA, .05)
    testo("Il Due", OLEO, .50, .205, z, .86, crema, "rilievo", .27)
    testo("di Coppe", OLEO, .50, -.105, z, 1.22, vernice(tinta("#f2bf33"), .04), "rilievo", .32)
    sotto("caffè · aperitivi", .50, -.325, z, .95, crema, alt=.090)


@insegna("sogliano_elettrobuio")
def f():
    """Un pannello di led, mezzo fulminato."""
    scena(tela=(3.2, 1.06))
    forma([rett(3.12, .98, .02)], materiale((.10, .10, .11), .6, .42, sporco=.3), 0, .04, .010)
    forma([[(x, y + .115) for x, y in rett(2.98, .62, .008)]], materiale((.006, .006, .007), 0, .5, sporco=.05), .055, .002, .001)
    z, passo = .062, .0430
    acceso, spento, fioco = materiale((1, .16, .02), 0, .3, sporco=0, acceso=1.3), materiale((.040, .018, .015), 0, .3, sporco=0, lucido=.5), materiale((.30, .050, .022), 0, .3, sporco=0, lucido=.5)
    punti5x7 = {"E": (31, 16, 16, 30, 16, 16, 31), "L": (16, 16, 16, 16, 16, 16, 31), "T": (31, 4, 4, 4, 4, 4, 4), "R": (30, 17, 17, 30, 20, 18, 17),
                "O": (14, 17, 17, 17, 17, 17, 14), "B": (30, 17, 17, 30, 17, 17, 30), "U": (17, 17, 17, 17, 17, 17, 14), "I": (14, 4, 4, 4, 4, 4, 14)}
    luci = {}
    for k, c in enumerate("ELETTROBUIO"):                                              # lettere a 5 x 7 punti, come nei cartelli veri
        for j, riga in enumerate(punti5x7[c]):
            for i in range(5):
                if riga >> (4 - i) & 1:
                    luci[(1 + 6 * k + i, 3 + j)] = k < 7
    su, no, forse = [], [], []
    for i in range(67):
        for j in range(13):
            stato = luci.get((i, j))
            (no if stato is None else su if stato else forse).append(((i - 33) * passo, (6 - j) * passo + .115))
    lampadine(su, acceso, z, .0190)
    lampadine(no, spento, z, .0125)
    lampadine(forse, fioco, z, .0165)
    sotto("computer · riparazioni", 0, -.345, .0605, 1.80, vernice(BIANCO, .08), alt=.120, spazio=.06)


@insegna("sogliano_geltrude_gruv")
def f():
    """Lettere anni Settanta, con quattro contorni uno dentro l'altro."""
    scena(tela=(3.2, 1.46))
    toni = [materiale(tinta(c), 0, .35, sporco=.05, lucido=.4) for c in ("#5a1f4a", "#c4302b", "#f07a1a", "#f8c02c")]
    onda = lambda x, y: (x, y + .090 * math.sin(2.1 * x))
    parole = []
    for t, y, larg, alt in (("Geltrude Gruv", .150, 2.74, .420),):
        a = lettere(testo=t, font=SANSITA, larg=larg, alt=alt, spazio=.02, peso=None, tondo=.0015, allarga=0., fitto=.02)
        parole += [[(onda(px, 0)[0], py + y + onda(px, 0)[1]) for px, py in q] for q in a]
    for i, d in enumerate((.172, .124, .077, .035)):                                                       # dal più largo al più stretto
        forma([a for a in margine(parole, d, .03, unione=True) if len(a) > 100], toni[i], .012 * i, .008, .004 if i < 3 else .0014)          # senza gli occhielli
    forma(margine(parole, 0, .003), vernice(tinta("#fff4dc", 1.15), .02), .054, .010, .0025)
    for x, y, q in ((-1.20, -.400, .135), (1.22, -.330, .150)):
        fiore(x, y, q, toni[2], toni[3], .02, 7, 12)
    forma([rett(1.72, .150, .074)], toni[0], .062, .010, .005, 0, -.475)
    sotto("cocktail · aperitivi", 0, -.477, .0835, 1.46, vernice(tinta("#ffd766", 1.1), 0), alt=.095)


@insegna("sogliano_il_delfino")
def f():
    """Un delfino che salta fra le bolle di sapone."""
    scena(tela=(3.2, 1.46))
    blu, chiaro, nero = materiale(tinta("#2a86c8"), 0, .15, tinta("#1f70b0"), (2, 2, 2), .03, lucido=1), materiale(tinta("#dff0fa", 1.1), 0, .2, sporco=.02, lucido=.8), vernice(tinta("#10202e"), 0)
    pinna = [(-.32, .36), (.18, .36), (.0, .50), (-.16, .690), (-.27, .665), (-.25, .52)]
    forma(margine([curva(pinna)], 0, .006), blu, .010, .040, .020)
    forma([curva([(-1.10, .13), (-1.28, .30), (-1.42, .47), (-1.555, .55), (-1.50, .34), (-1.44, .20), (-1.52, .06), (-1.56, -.12), (-1.40, -.08), (-1.24, .02), (-1.10, .02)])], blu, .010, .040, .025)
    corpo = curva([(-1.24, .10), (-.90, .245), (-.40, .395), (.15, .430), (.68, .370), (1.02, .235), (1.17, .105), (1.36, .055), (1.52, -.005), (1.50, -.065), (1.32, -.090), (1.10, -.115), (.80, -.215), (.30, -.290), (-.25, -.250), (-.80, -.080)])
    forma(margine([corpo], 0, .006), blu, .030, .060, .045)
    z = .1805
    ventre = curva([(1.46, -.050), (1.20, -.045), (.94, -.095), (.52, -.170), (.02, -.195), (-.45, -.130), (-.72, -.075), (-.30, -.225), (.30, -.275), (.80, -.200), (1.10, -.105), (1.30, -.080)])
    pezzo(margine([ventre], 0, .003), chiaro, z)
    lampadine([(1.000, .125)], vernice((1, 1, .98), 0), z - .012, .036)
    lampadine([(1.008, .125)], nero, z + .010, .020)
    tubi([curva([(1.49, -.030), (1.30, -.012), (1.14, .0), (1.06, .040)], False)], nero, z, .007)
    forma([curva([(.40, -.16), (.62, -.19), (.52, -.34), (.34, -.485), (.24, -.47), (.32, -.32)])], materiale(tinta("#1f70b0"), 0, .15, sporco=.03, lucido=1), .170, .020, .020)
    crema = vernice(tinta("#ffffff", 1.1), .02)
    testo("Il Delfino", LOBSTER, -.03, .105, z + .001, 1.70, crema, "rilievo", .330, .01)
    acqua = materiale(tinta("#8fd8ea", 1.08), 0, .08, tinta("#5cbcd8"), (3, 3, 3), .02, lucido=1)
    onda = lambda x: -.385 + .030 * math.sin(x * 9)
    forma(margine([[(-1.52 + 3.04 * k / 80, onda(-1.52 + 3.04 * k / 80)) for k in range(81)] + [(1.52, -.545), (-1.52, -.545)]], 0, .006), acqua, .080, .060, .012)
    sotto("lavaggio · stiro", -.62, -.478, .1650, 1.36, vernice(tinta("#0e4468"), 0), alt=.092)
    for x, y, q in ((-1.02, .52, .085), (-.72, .60, .052), (.72, .585, .080), (.98, .510, .050), (1.22, .420, .095), (1.42, .570, .060), (-1.12, -.255, .070), (-.94, -.180, .040), (1.20, -.265, .070), (1.40, -.220, .042), (.46, .650, .038)):
        forma(disco(x, y, q), materiale(tinta("#c8ecf6", 1.05), 0, .05, tinta("#e8c8f0"), (6, 6, 6), 0, lucido=1), .060, .004, .010)
        pezzo(disco(x - q * .35, y + q * .35, q * .22, q * .16), vernice((1, 1, 1), 0), .0845)


@insegna("sogliano_cristallo")
def f():
    """Un lampadario di cristallo, con tutte le candele accese."""
    scena(tela=(3.2, 1.46))
    oro, vetro = materiale(tinta("#d8a23a"), .5, .25, tinta("#b87e20"), (5, 5, 5), .06), materiale(tinta("#d8eef8", 1.12), 0, .03, tinta("#a8d0e8"), (9, 9, 9), 0, lucido=1)
    cera, fuoco = vernice(tinta("#fff6e2", 1.1), 0), materiale(tinta("#ffc24a"), 0, .3, sporco=0, acceso=1.8)
    tubi([[(0, .20), (0, .720)]], oro, .0, .022)
    for y, q in ((.690, .050), (.560, .070), (.440, .055)):
        lampadine([(0, y)], oro, .010, q)
    for s in (-1, 1):                                                                         # le catene di perle dall'alto
        for x1, k in ((1.30, 0), (.72, 1)):
            filo = [(s * x1 * t, .600 - .02 * k - .385 * t - .24 * (1 - t) * t * 2) for t in (j / 26 for j in range(1, 27))]
            lampadine(filo[::1] if k == 0 else filo[::2], vetro, .0 + .02 * k, .021)
    for x in (-1.28, -.96, -.62, .62, .96, 1.28):                                              # le candele
        forma([rett(.120, .030, .012)], oro, .060, .050, .010, x, .235)
        forma([rett(.052, .150, .008)], cera, .070, .030, .010, x, .320)
        forma([curva([(x, .520), (x + .036, .445), (x + .022, .400), (x - .022, .400), (x - .036, .445)])], fuoco, .080, .010, .010)
    fascia_ = [(-1.50, .215), (1.50, .215), (1.44, -.155), (-1.44, -.155)]
    forma(margine([fascia_], 0, .03), oro, .040, .070, .018)
    forma(margine([fascia_], -.040, .02), materiale(tinta("#1a2f5c"), 0, .3, tinta("#142448"), (2, 2, 2), .04), .1465, .002, .001)
    z = .1505
    testo("CRISTALLO", CINZEL, 0, .032, z, 2.60, materiale(tinta("#f4fbff", 1.12), 0, .10, sporco=0, lucido=1), "rilievo", .250, .06, grasso=.012)
    goccia = lambda x, y, q: curva([(x, y + q * 1.3), (x + q * .50, y + q * .1), (x + q * .42, y - q * .45), (x, y - q * .80), (x - q * .42, y - q * .45), (x - q * .50, y + q * .1)])
    for k in range(15):                                                                       # le gocce appese
        x = -1.33 + .19 * k
        lun = .060 + .050 * math.cos(x * 1.1) + .025 * (k % 2)
        if abs(x) < .66:
            lun = .020
        lampadine([(x, -.190 - .036 * j) for j in range(int(lun / .036) + 1)], vetro, .090, .017)
        y = -.190 - .036 * (int(lun / .036)) - .085
        forma([goccia(x, y, .050)], vetro, .070, .012, .014)
    forma([rett(1.34, .165, .08)], oro, .080, .030, .012, 0, -.440)
    sotto("caffè in ghiaccio · latte di mandorla", 0, -.440, .1345, 1.22, vernice(tinta("#2a1808"), 0), alt=.075)


# ---------------------------------------------------------------- San Cataldo
@insegna("sancataldo_mare_calmo")
def f():
    """Tre onde ritagliate nel legno, una davanti all'altra."""
    scena(tela=(3.2, 1.3))

    def onda(y, k, fase, q, a, b, mezza):
        su = [(mezza * (1 - 2 * t / 90), y + .040 * abs(math.sin(k * t / 90 * math.pi + fase))**.8) for t in range(91)]
        forma(margine([[(-mezza, -.54), (mezza, -.54)] + su], 0, .010), legno(tinta(a), tinta(b), .22), q, .03, .010)
    onda(.15, 9, .6, -.06, "#a9d8e4", "#8cc6d6", 1.42)
    bianco = vernice(BIANCO, .06)
    fig("sailboat", -.86, .325, .0, .52, bianco, alt=.56, stile="rilievo", fondo=vernice(tinta("#c4452c"), .06))
    fig("seagull", 1.02, .335, -.005, .30, vernice(tinta("#f7f5ee", 1.1), .04), alt=.26, stile="rilievo", fondo=vernice(tinta("#48606c"), .02))
    onda(.02, 8, 0, .02, "#4fa8c6", "#3a93b4", 1.50)
    onda(-.13, 7, .9, .07, "#1c6a96", "#15577e", 1.56)
    z = .1225
    testo("Mare Calmo", JOSEFINO, 0, -.260, z, 2.35, bianco, "rilievo", .24, .10)
    sotto("crudi · fritture di mare", 0, -.455, z, 1.62, bianco, alt=.090)


@insegna("sancataldo_alibi_di_ferro")
def f():
    """Lamiera arrugginita traforata, con la luce dietro. E la finestra con le sbarre."""
    scena(tela=(3.2, 1.16))
    lastra_ = rett(3.10, 1.0, .012)
    sopra = [[(x + .42, y + .10) for x, y in a] for a in lettere(testo="ALIBI DI FERRO", font=ANTON, larg=2.02, alt=.38, spazio=.05, allarga=.004, tondo=.004)]
    motto = [[(x + .42, y - .32) for x, y in a] for a in lettere(testo="birre alla spina · musica", font=POPPINS, larg=1.60, alt=.10, spazio=.05, allarga=.003, tondo=.002)]
    finestra = [(x - 1.10, y) for x, y in rett(.60, .66, .01)]
    forma([rett(3.0, .92, .01)], materiale(tinta("#ffb43a"), 0, .5, tinta("#ff9a1e"), (2, 2, 2), 0, acceso=1.1), -.05, .01, .002)
    forma([lastra_, finestra] + sopra + motto, materiale((.17, .062, .028), .25, .78, (.33, .125, .042), (4.5, 4.5, 4.5), .30, .45), 0, .019, .0015)
    ferro_ = ferro((.045, .045, .05))
    tubi([[(-1.10 + d, -.36), (-1.10 + d, .36)] for d in (-.20, -.07, .07, .20)], ferro_, .012, .018)
    forma([[(x - 1.10, y) for x, y in a] for a in telaio(.70, .76, .015, .05)], ferro_, .022, .014, .005)
    fig("handcuffs", -1.08, -.04, .050, .40, materiale((.72, .73, .75), 1, .22, sporco=.05), alt=.46, stile="rilievo", grasso=.003, fondo=vernice(NERO, 0))
    lampadine([(a * 1.49, b * .445) for a in (-1, 1) for b in (-1, 1)], ferro_, .022, .020)


@insegna("sancataldo_lido_turlisi")
def f():
    """L'ombrellone, col nome sulla frangia."""
    scena(tela=(3.2, 1.46))
    mare, bianco = materiale(tinta("#1a9aa8"), 0, .8, tinta("#158592"), (3, 3, 3), .10, .1), materiale(tinta("#fdfaf0", 1.1), 0, .8, tinta("#efe9d8"), (3, 3, 3), .10, .1)
    palo, blu = legno(tinta("#d8a868"), tinta("#b07c3c"), .1), vernice(tinta("#14406e"), .02)
    forma([rett(.070, .62, .012)], palo, -.030, .040, .010, 0, -.260)
    lampadine([(0, .672)], palo, .06, .040)
    n, rx, y0, ry = 9, 1.52, .115, .530
    for i in range(n):                                                                    # gli spicchi
        s0, s1 = math.sin(math.radians(-90 + 180 * i / n)), math.sin(math.radians(-90 + 180 * (i + 1) / n))
        giro = lambda s: [(rx * s * math.sin(math.radians(q)), y0 + ry * math.cos(math.radians(q))) for q in range(3, 91, 3)]
        spicchio = margine([giro(s0) + giro(s1)[::-1]], -.001, .003)
        forma(spicchio, (mare, bianco)[i % 2], .010 + .0015 * (i % 2), .030, .010)
    smerli = []
    for i in range(12):
        x = -1.52 + 3.04 * i / 12
        smerli += [(x + 3.04 / 12 * k / 8, -.190 - .062 * math.sin(math.pi * k / 8)) for k in range(8)]
    frangia = margine([[(-1.52, .150)] + smerli + [(1.52, -.190), (1.52, .150)]], 0, .010)
    forma(frangia, bianco, .060, .016, .006)
    tubi([[(-1.53, .150), (1.53, .150)]], mare, .088, .018)
    tubi([[(x, y + .012) for x, y in smerli]], mare, .090, .009)
    testo("LIDO TURLISI", LILITA, 0, -.020, .0885, 2.70, blu, "rilievo", .250, .03)
    forma([rett(2.12, .175, .085)], mare, .010, .020, .006, 0, -.440)
    testo("caffè · cornetti · pasticciotti", POPPINS, 0, -.442, .0425, 1.86, vernice(tinta("#fffaf0", 1.15), 0), alt=.095, spazio=.03, grasso=.0012)


@insegna("sancataldo_porto_traiano")
def f():
    """Una nave romana, a vele spiegate e coi remi in acqua."""
    scena(tela=(3.2, 1.46))
    legno_, rosso, tela_, oro = legno(tinta("#9a5a28"), tinta("#7a4218"), .10), materiale(tinta("#b01e1e"), 0, .5, tinta("#981616"), (3, 3, 3), .06), materiale(tinta("#f6e8c8", 1.08), 0, .85, tinta("#e8d4a4"), (3, 3, 3), .08, .2), ottone(.06)
    acqua = materiale(tinta("#2f8fae"), 0, .08, tinta("#1f7490"), (3, 3, 3), .02, lucido=1)
    tubi([[(-.06, -.20), (-.06, .700)]], legno_, -.02, .030)
    tubi([[(-1.10, .600), (.98, .600)]], legno_, .02, .026)
    vela_ = curva([(-1.04, .585), (-.5, .572), (0, .568), (.5, .572), (.92, .585), (.985, .30), (.95, -.020), (.5, -.075), (0, -.092), (-.5, -.075), (-1.07, -.020), (-1.105, .30)])
    forma(margine([vela_], 0, .006), tela_, .020, .030, .030)
    z = .1105
    for x in (-.985, .865):
        su, giu = da_a(vela_, x)[1], da_a(vela_, x)[0]
        pezzo(margine([[(x - .048, giu + .01), (x + .048, giu + .01), (x + .048, su - .01), (x - .048, su - .01)]], 0, .004), rosso, z)
    testo("Porto", CINZEL, -.06, .430, z, 1.10, rosso, "rilievo", .175, .04, peso=800)
    testo("TRAIANO", CINZEL, -.06, .150, z, 1.56, rosso, "rilievo", .270, .03, peso=900)
    fig("laurels", -.60, .432, z, .20, oro, alt=.155, stile="rilievo")
    fig("laurels", .48, .432, z, .20, oro, alt=.155, stile="rilievo")
    for k in range(9):                                                                        # i remi
        x = -.98 + .225 * k
        tubi([[(x + .05, -.225), (x - .080, -.500)]], legno(tinta("#d8a060"), tinta("#c08848"), .05), .190, .013)
        forma(margine(sposta(gira([rett(.110, .042, .015)], 64), x - .092, -.520), 0, .003), legno_, .184, .010, .005)
    scafo = curva([(-1.42, .215), (-1.555, .10), (-1.50, -.10), (-1.28, -.30), (-.80, -.410), (.60, -.410), (1.10, -.345), (1.54, -.330), (1.55, -.275), (1.28, -.200), (1.30, -.02), (1.44, .16), (1.40, .200), (1.24, .100), (1.06, -.130), (-1.10, -.130), (-1.30, .0), (-1.38, .110)])
    forma(margine([scafo], 0, .006), legno_, .060, .060, .025)
    zs = .1705
    pezzo(margine([[(-1.18, -.165), (1.12, -.165), (1.18, -.200), (-1.24, -.200)]], 0, .003), vernice(tinta("#f2c23a"), 0), zs)
    forma([curva([(1.10, -.075), (1.20, -.035), (1.29, -.085), (1.20, -.120)])], vernice((1, 1, .96), 0), zs - .002, .002, .001)
    pezzo(disco(1.200, -.078, .030), vernice((.02, .02, .02), 0), zs + .0036)
    for k in range(8):                                                                        # gli scudi
        x = -.86 + .225 * k
        forma(disco(x - .02, -.130, .078), rosso if k % 2 else materiale(tinta("#1f4f8a"), 0, .5, sporco=.05), .165, .014, .010)
        tubi([cerchio(x - .02, -.130, .074, n=26)], oro, .196, .008)
        lampadine([(x - .02, -.130)], oro, .194, .020)
    onda = lambda x: -.470 + .024 * math.sin(x * 10)
    forma(margine([[(-1.54 + 3.08 * k / 90, onda(-1.54 + 3.08 * k / 90)) for k in range(91)] + [(1.54, -.610), (-1.54, -.610)]], 0, .006), acqua, .150, .050, .010)
    sotto("pesce fresco", 0, -.545, .2215, 1.10, vernice(tinta("#f0fbff", 1.1), 0), alt=.085)


@insegna("sancataldo_la_ricciara")
def f():
    """Un riccio di mare aperto a metà."""
    scena(tela=(3.2, 1.46))
    r = random.Random(33)
    viola, guscio, uova, dentro_ = [materiale(tinta(c), 0, .3, sporco=.02, lucido=.6) for c in ("#4a1f4e", "#5e2a5c", "#381640")], materiale(tinta("#4a1f4e"), 0, .5, tinta("#36143a"), (12, 12, 12), .03, .4), materiale(tinta("#f07a1a"), 0, .3, tinta("#e25e0c"), (16, 16, 16), 0, .5, lucido=.8), materiale(tinta("#f6ead8", 1.08), 0, .4, tinta("#ecd8c0"), (4, 4, 4), .04, lucido=.3)
    y0, rx, ry = .075, 1.06, .400
    for giro_, (n, q0, q1, z) in enumerate(((58, .30, .44, .02), (52, .24, .36, .07), (46, .16, .28, .12))):     # gli aculei
        linee = [[], [], []]
        for k in range(n):
            a = 2 * math.pi * (k + .33 * giro_ + r.uniform(-.2, .2)) / n
            c, s = math.cos(a), math.sin(a)
            lung = r.uniform(q0, q1) * (1 - .42 * abs(s))
            p0 = (rx * .96 * c, y0 + ry * .94 * s)
            d = math.atan2(s * rx, c * ry * 1.5) + r.uniform(-.10, .10)
            linee[k % 3].append([p0, (p0[0] + lung * .5 * math.cos(d), p0[1] + lung * .5 * math.sin(d)), (p0[0] + lung * math.cos(d), p0[1] + lung * math.sin(d))])
        for m, l in zip(viola, linee):
            tubi(l, m, z, .021, fine=.14)
    forma([cerchio(0, y0, rx, ry, 70)[:-1]], guscio, .080, .040, .040)
    forma([cerchio(0, y0, .985, .345, 70)[:-1]], dentro_, .2005, .004, .003)
    for a, w in ((90, .30), (38, .26), (142, .26), (218, .30), (322, .30), (270, .30)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = (.94 if abs(c) > .3 else .84) * c, y0 + .278 * s
        forma([curva([(x + w * .60 * t, y + .032 * u - (.05 * t * t * (1 if s > 0 else -1) if abs(c) < .3 else 0)) for t, u in ((-1, 0), (-.5, 1), (.0, 1.25), (.5, 1), (1, 0), (.5, -1), (0, -1.25), (-.5, -1))])] if abs(c) < .3 else sposta(gira([curva([(-w * .55, 0), (-w * .25, .036), (w * .15, .040), (w * .55, 0), (w * .15, -.040), (-w * .25, -.036)])], a + 90 if abs(c) > .9 else (-38 if c * s > 0 else 38)), x, y), uova, .208, .012, .014)
    testo("La Ricciara", LOBSTER, 0, y0 + .045, .2125, 1.16, vernice(tinta("#4a1450"), .02), "rilievo", .260, .01)
    sotto("cucina di mare", 0, y0 - .140, .2125, .96, vernice(tinta("#8a3a10"), 0), alt=.085)


# ---------------------------------------------------------------- Torre Colimena
@insegna("torrecolimena_casa_della_crosta")
def f():
    """Uno spicchio di formaggio con la porta e il comignolo."""
    scena(tela=(3.2, 1.44))
    fetta = margine([[(-1.52, -.50), (1.50, -.50), (1.50, .40), (-1.52, -.02)]], 0, .03)
    pasta = materiale(tinta("#f3cf5e"), 0, .5, tinta("#e6b93e"), (3, 3, 3), .14, .10, lucido=.25)
    crosta = materiale(tinta("#8a4a1e"), 0, .75, tinta("#5f2f10"), (7, 7, 7), .25, .5)
    forma([[(.86, .20), (1.10, .20), (1.10, .66), (.86, .66)]], crosta, -.01, .03, .008)      # il comignolo, col fumo
    forma([rett(.32, .055, .01)], crosta, .0, .035, .008, .98, .655)
    z = sagoma(fetta, pasta, alto=.04)
    forma([[(-1.55, -.04), (-1.55, .035), (1.53, .465), (1.53, .355)]], crosta, .005, .055, .012)
    fondo = vernice(tinta("#c08c1e"), .05)
    for x, y, r in ((-1.34, -.36, .075), (-1.12, -.10, .045), (-.98, -.43, .040), (.86, -.44, .035), (-.25, -.03, .045), (.10, .06, .065), (-1.38, -.12, .030)):
        forma(disco(x, y, r), fondo, z - .0045, .003, .002)
    bruno, crema = vernice(tinta("#4a2412"), .05), vernice(CREMA, .04)
    porta = [(1.16, -.49), (1.16, -.24)] + [(1.27 - .11 * math.cos(math.radians(a)), -.24 + .09 * math.sin(math.radians(a))) for a in range(0, 181, 15)] + [(1.38, -.49)]
    forma([porta], bruno, z, .008, .004)
    lampadine([(1.345, -.33)], ottone(), z + .018, .013)
    forma([rett(.20, .18, .01)], crema, z, .004, .002, 1.27, .07)
    pezzo(telaio(.22, .20, .01, .020) , bruno, z + .009, x=1.27, y=.07)
    for a, b in ((.20, .014), (.014, .18)):
        pezzo([rett(a, b, .002)], bruno, z + .009, x=1.27, y=.07)
    testo("Casa", OLEO, .62, .105, z, .60, bruno, "rilievo", .20)
    testo("della Crosta", OLEO, .13, -.195, z, 1.76, bruno, "rilievo", .26)
    sotto("pecorino · ricotta forte", .10, -.405, z, 1.36, vernice(tinta("#7a3a14"), .04), alt=.095)


@insegna("torrecolimena_molo63")
def f():
    """Lettere sul muro: le due O sono salvagenti."""
    scena(tela=(3.2, 1.1))
    blu, rosso, bianco, corda = materiale(tinta("#17406e"), 0, .3, tinta("#12345a"), (3, 3, 3), .16, lucido=.4), vernice(tinta("#d8402a"), .14), vernice(BIANCO, .14), vernice(tinta("#d9c294"), .1)
    y = .10
    testo("M", ALFA, -1.255, y, 0, .555, blu, "scatola", .54)
    testo("L", ALFA, -.135, y, 0, .40, blu, "scatola", .54)
    testo("63", ALFA, 1.14, y, 0, .80, rosso, "scatola", .54)
    for x in (-.645, .375):
        for k in range(8):                                                              # a spicchi, bianchi e rossi
            m, mezzo = (rosso, 32) if k % 2 else (bianco, 11)
            a0, a1 = 45 * k - mezzo, 45 * k + mezzo
            t = [math.radians(a0 + (a1 - a0) * j / 8) for j in range(9)]
            tubi([[(x + .215 * math.cos(q), y + .215 * math.sin(q)) for q in t]], m, .075, .072 if k % 2 else .076)
        tubi([[(x + (.292 + .020 * abs(math.sin(2 * math.radians(a)))) * math.cos(math.radians(a)), y + (.292 + .020 * abs(math.sin(2 * math.radians(a)))) * math.sin(math.radians(a))) for a in range(0, 361, 6)]], corda, .06, .009)
    forma([[(p, q - .40) for p, q in rett(2.05, .20, .02)]], legno(tinta("#b9b0a0"), tinta("#94897a"), .3), 0, .022, .007)
    sotto("cucina salentina", 0, -.40, .0365, 1.45, vernice(tinta("#17406e"), .04), alt=.105)


@insegna("torrecolimena_fanuri")
def f():
    """Il muso di una macchina d'epoca, coi fanali accesi."""
    scena(tela=(3.2, 1.1))
    carta_, cromo = materiale(tinta("#5fa8a0"), 0, .14, tinta("#4c948c"), (2, 2, 2), .08, lucido=1), materiale((.78, .78, .81), .75, .16, sporco=.05)
    nero, luce = materiale((.02, .02, .022), 0, .5, sporco=.1), materiale(tinta("#ffe9a4"), 0, .10, tinta("#ffd876"), (9, 2, 2), 0, acceso=.65, lucido=1)
    for s in (-1, 1):
        forma([rett(.34, .30, .05)], nero, -.020, .040, .015, s * 1.20, -.380)
    muso = curva([(-1.50, -.300), (-1.545, .020), (-1.44, .330), (-1.17, .450), (-.86, .400), (-.60, .420), (0, .465), (.60, .420), (.86, .400), (1.17, .450), (1.44, .330), (1.545, .020), (1.50, -.300)], False)
    forma(margine([muso], 0, .02), carta_, .0, .070, .030)
    for s in (-1, 1):
        tubi([curva([(s * .84, .395), (s * .785, .200), (s * .800, -.02), (s * .86, -.250)], False)], materiale(tinta("#2c5c58"), 0, .5, sporco=0), .128, .008)
        forma(disco(s * 1.165, .115, .262), cromo, .100, .040, .022)
        forma(disco(s * 1.165, .115, .212), luce, .160, .020, .025)
        for k in (-2, -1, 0, 1, 2):
            pezzo([rett(.006, 2 * math.sqrt(.19**2 - (.062 * k)**2), .001)], vernice(tinta("#d8a838"), 0), .2305, x=s * 1.165 + .062 * k, y=.115)
        forma(disco(s * 1.36, -.195, .046), materiale(tinta("#f08a1c"), 0, .1, sporco=0, acceso=.4, lucido=1), .120, .010, .010)
    griglia = margine([curva([(-.74, -.080), (0, -.065), (.74, -.080), (.68, -.235), (0, -.250), (-.68, -.235)])], 0, .015)
    forma(griglia, nero, .125, .003, .002)
    for k in range(4):
        tubi([[(-.68 + .012 * k, -.098 - .042 * k), (.68 - .012 * k, -.098 - .042 * k)]], cromo, .140, .010)
    z, crema = .1315, vernice(tinta("#fff6e2", 1.15), .02)
    testo("Fanuri", OLEO, 0, .180, z, 1.42, crema, "rilievo", .385, contorno=(vernice(tinta("#1c4844"), 0), .018))
    forma([rett(3.02, .125, .055)], cromo, .090, .070, .022, 0, -.350)
    for s in (-1, 1):
        forma([rett(.080, .200, .035)], cromo, .150, .040, .020, s * .88, -.355)
    forma([rett(1.32, .185, .022)], materiale(tinta("#f8f4e6", 1.1), 0, .4, sporco=.05), .206, .008, .003, 0, -.430)
    pezzo(sposta(telaio(1.28, .150, .016, .007), 0, -.430), vernice(tinta("#1d1a18"), 0), .2205)
    sotto("cucina salentina", 0, -.432, .2205, 1.10, vernice(tinta("#1d1a18"), 0), alt=.095)


@insegna("torrecolimena_h_bis")
def f():
    """La acca col cerotto sulla bocca."""
    scena(tela=(3.2, 1.1))
    viola, giallo = materiale(tinta("#6a2c8c"), 0, .25, tinta("#582078"), (3, 3, 3), .05, lucido=.6), materiale(tinta("#f0a01c"), 0, .25, tinta("#dc8a0a"), (3, 3, 3), .05, lucido=.6)
    crema, bianco, nero = vernice(tinta("#fff8ea", 1.15), .02), vernice((1, 1, .98), 0), vernice((.02, .02, .025), 0)
    for t, x in (("ACCA", -1.015), ("MUTA", 1.025)):
        for c, dx, h, m in in_fila(t, LILITA, 1.08, .420, .060):
            lettera(c, LILITA, x + dx, .140, .010, h, viola, "scatola", contorno=(crema, .028))
    lettera("H", TITAN, 0, .110, .010, .800, giallo, "scatola", contorno=(crema, .034))
    z = .0675
    for s in (-1, 1):                                                                     # gli occhi, e le ciglia preoccupate
        pezzo(disco(s * .215, .365, .085, .095), bianco, z)
        pezzo(disco(s * .200, .350, .040, .046), nero, z + .0018)
        pezzo(disco(s * .188, .368, .013), bianco, z + .0036)
    cerotto, garza = materiale(tinta("#f2c8a0"), 0, .7, tinta("#e6b688"), (6, 6, 6), 0, .1), materiale(tinta("#fbeedd"), 0, .9, sporco=0)
    for k, g in enumerate((24, -24)):
        forma(sposta(gira([rett(.64, .150, .070)], g), 0, .085), cerotto, z + .010 * k, .005, .003)
    forma(sposta([rett(.150, .150, .02)], 0, .085), garza, z + .0215, .002, .001)
    lampadine([sposta(gira([[(x, y)]], g), 0, .085)[0][0] for g in (24, -24) for x in (-.255, -.215, .215, .255) for y in (-.036, .0, .036)], vernice(tinta("#c08a5a"), 0), z + .0200, .0065)
    forma([rett(1.62, .165, .080)], viola, .0, .018, .006, 0, -.455)
    sotto("caffè · aperitivi", 0, -.457, .0305, 1.32, crema, alt=.105)


@insegna("torrecolimena_sumner_light")
def f():
    """Una lampadina coricata, accesa come il sole."""
    scena(tela=(3.2, 1.1), vista="Standard")
    luce, filo, ott = materiale(tinta("#ffd95a", 1.15), 0, .08, tinta("#ffb82a"), (1.0, 1.0, 1.0), 0, acceso=.45, lucido=1), materiale(tinta("#ff7a1a", 1.1), 0, .3, sporco=0, acceso=.9), materiale(tinta("#c89a4a"), .7, .25, tinta("#a87a30"), (3, 3, 3), .08)
    vetro = curva([(-1.52, .0), (-1.46, .27), (-1.24, .465), (-.86, .545), (-.40, .520), (.06, .415), (.46, .290), (.74, .245), (.74, -.245), (.46, -.290), (.06, -.415), (-.40, -.520), (-.86, -.545), (-1.24, -.465), (-1.46, -.27)])
    vetro = [(x, y * .92) for x, y in vetro]
    forma(margine([vetro], 0, .02), luce, .0, .060, .045)
    z = .1505
    for k in range(5):                                                                        # l'attacco a vite
        x = .84 + .115 * k
        forma(margine([[(x - .052, -.235 + .012 * k), (x + .052, -.215 + .012 * k), (x + .052, .235 - .012 * k), (x - .052, .215 - .012 * k)]], 0, .018), ott, .010, .070, .026)
    forma(margine([[(1.38, -.150), (1.49, -.075), (1.49, .075), (1.38, .150)]], 0, .01), vernice(tinta("#26262c"), 0), .020, .050, .015)
    lampadine([(1.505, 0)], ott, .060, .055)
    linea = [(.70, -.050), (.60, -.255), (.40, -.262)] + [(.36 - .068 * k, -.262 + (.040 if k % 2 else -.040)) for k in range(18)] + [(-.90, -.262), (-1.02, -.20)]
    tubi([curva(linea, False)], filo, z + .006, .011)
    blu = vernice(tinta("#8a2a10"), .02)
    testo("SUMMER LIGHT", LILITA, -.44, .125, z + .001, 1.86, blu, "rilievo", .310, .01, contorno=(vernice(tinta("#fff8dc", 1.15), 0), .022))
    sotto("caffè · aperitivi", -.62, -.385, z + .001, .96, blu, alt=.090)
    pezzo(margine(striscia([(-1.36 + .10 * math.cos(math.radians(a)) - .04, .06 + .30 * math.sin(math.radians(a))) for a in range(120, 200, 8)], .044), 0, .005), vernice((1, 1, 1), 0), z)


# ---------------------------------------------------------------- Noha
@insegna("noha_filone_vittorio")
def f():
    """L'insegna è il filone, con la corona."""
    scena(tela=(3.2, 1.5))
    esp = lambda v, e: math.copysign(abs(v)**e, v)
    corpo = [(1.50 * esp(math.cos(math.radians(a)), .72), -.15 + .385 * esp(math.sin(math.radians(a)), .80)) for a in range(0, 360, 4)]
    forma([corpo], materiale(tinta("#dc9647"), 0, .62, tinta("#b9702c"), (9, 10, 8), .10, .55), 0, .05, .055)
    z = .163
    taglio, farina = materiale(tinta("#f0cf92"), 0, .8, tinta("#dba85c"), (9, 9, 9), .04, .6), vernice(tinta("#fff6e2", 1.1), .02)
    for x in (-1.24, -1.05, 1.05, 1.24):
        righe = [(x - .09 + .18 * t / 8, -.38 + .46 * t / 8) for t in range(9)]
        pezzo(striscia(righe, .125), materiale(tinta("#a65c1e"), 0, .7, sporco=0), z - .002)
        forma(striscia(righe, .085), taglio, z - .008, .006, .006)
    fig("imperial-crown", 0, .475, .075, .56, oro_dipinto(), alt=.46, stile="gonfia", fondo=vernice(tinta("#8e2a1e"), .05))
    testo("Filone Vittorio", PLAYFAIR, 0, -.085, z, 1.86, farina, "rilievo", .31, contorno=(vernice(tinta("#4a2008"), 0), .014))
    sotto("puccia · pizzi · friselle", 0, -.345, z, 1.36, farina, alt=.095, contorno=(vernice(tinta("#4a2008"), 0), .010))


@insegna("noha_vossignoria")
def f():
    """Solo il nome, in ferro nero sul muro, col cilindro sulla V."""
    scena(tela=(3.2, 1.36))
    nero, oro = materiale((.014, .014, .016), .2, .28, sporco=.05, lucido=.5), ottone()
    testo("Vossignoria", GREAT, .05, .02, .01, 2.95, nero, "scatola", .74, grasso=.013)
    fig("top-hat", -1.26, .44, .075, .50, nero, stile="gonfia", gradi=14, fondo=vernice(tinta("#8e2a1e"), .03))
    forma([rett(1.90, .20, .02)], nero, 0, .02, .006, .30, -.455)
    forma([[(p + .30, q - .455) for p, q in a] for a in telaio(1.86, .16, .012, .007)], oro, .032, .001, .0005)
    sotto("antipasti · primi · dolci", .30, -.455, .0325, 1.55, vernice(tinta("#e9c46a"), .03), alt=.100)
    fig("bow-tie", -.90, -.455, .01, .36, vernice(tinta("#8e2a1e"), .05), stile="gonfia")


@insegna("noha_cornice")
def f():
    """Una cornice dorata da museo: nel quadro c'è l'aperitivo."""
    scena(tela=(3.2, 1.46))
    oro, vecchio = materiale(tinta("#d8a23a"), .45, .32, tinta("#b87e20"), (5, 5, 5), .14, .10), materiale(tinta("#b07818"), .4, .4, tinta("#8a5a10"), (6, 6, 6), .16, .10)
    cy = -.035
    tubi([[(-.62, .46), (0, .690)], [(.62, .46), (0, .690)]], materiale(tinta("#7a5a30"), 0, .7, sporco=0), -.03, .010)
    lampadine([(0, .690)], ferro(), .0, .026)
    fuori = [(x, y + cy) for x, y in rett(2.96, .98, .03)]
    gobbe = [cerchio(x, y, .058, n=20)[:-1] for x, y in lungo(fuori, .118)]                      # il bordo a perle
    forma(margine([fuori] + gobbe, 0, .006, unione=True), vecchio, .0, .030, .012)
    forma([[(x, y + cy) for x, y in a] for a in telaio(2.94, .96, .03, .150)], oro, .050, .030, .018)
    forma([[(x, y + cy) for x, y in a] for a in telaio(2.68, .70, .02, .040)], vecchio, .095, .020, .010)
    lampadine(lungo([(x, y + cy) for x, y in rett(2.56, .580, .01)], .052), oro, .100, .017)
    for sx in (-1, 1):                                                                            # le foglie negli angoli
        for sy in (-1, 1):
            for g, q in ((0, .24), (24, .22), (-24, .22), (48, .18), (-48, .18)):
                a = math.degrees(math.atan2(sy, sx)) + g
                forma(margine(sposta(gira([curva([(0, 0), (q * .45, q * .20), (q, 0), (q * .45, -q * .20)])], a), sx * 1.36, cy + sy * .370), 0, .004), oro, .112 + .004 * (abs(g) == 24) + .008 * (g == 0), .010, .010)
            lampadine([(sx * 1.36, cy + sy * .370)], oro, .150, .040)
    tela_ = materiale(tinta("#1f4a4a"), 0, .5, tinta("#5a2a3a"), (1.4, 1.4, 1.4), .05, .30, lucido=.3)
    forma([[(x, y + cy) for x, y in rett(2.56, .580, .005)]], tela_, .050, .010, .002)
    z = .0648
    vetro, rosso = vernice(tinta("#f4ecd8", 1.1), 0), vernice(tinta("#e86a3a"), 0)
    for s in (-1, 1):
        x = s * 1.05
        pezzo([[(x - .140, cy + .170), (x + .140, cy + .170), (x + .010, cy - .020), (x + .010, cy - .170), (x + .085, cy - .185), (x + .085, cy - .200), (x - .085, cy - .200), (x - .085, cy - .185), (x - .010, cy - .170), (x - .010, cy - .020)]], vetro, z)
        pezzo([[(x - .105, cy + .140), (x + .105, cy + .140), (x, cy - .010)]], rosso, z + .0018)
        pezzo(disco(x + .035, cy + .115, .028), vernice(tinta("#a8c23a"), 0), z + .0036)
    testo("CORNICE", PLAYFAIR, 0, cy + .050, z + .001, 1.62, vernice(tinta("#ffe9b8", 1.1), .02), "rilievo", .290, .06)
    sotto("cocktail · aperitivi", 0, cy - .185, z + .001, 1.36, vernice(tinta("#ffe9b8", 1.05), 0), alt=.090)


# ---------------------------------------------------------------- 24 in dodici paesi: oggetti e animali
def pillola(t, x, y, w, fondo, mat, z=0., h=.165, alt=.085):
    """Il motto su una targhetta tonda, sotto o accanto all'oggetto."""
    forma([rett(w, h, h / 2 - .002)], fondo, z, .020, .006, x, y)
    sotto(t, x, y, z + .0325, w - .16, mat, alt=alt)


def corona(x, y, w, z, gradi=0., gemma=None):
    """Una corona d'oro a cinque punte con le palline; y è la base. gemma: materiale del rombo in mezzo."""
    oro = materiale(tinta("#eab42c"), .35, .26, tinta("#c98a18"), (5, 5, 5), .04)
    u = w / 2
    punte = [(-1.12, .92), (-.56, .74), (0, 1.12), (.56, .74), (1.12, .92)]
    giro = [(-.86, 0), (.86, 0), (1.12, .92), (.78, .46), (.56, .80), (.28, .44), (0, 1.12), (-.28, .44), (-.56, .80), (-.78, .46), (-1.12, .92)]
    messo = lambda a: sposta(gira(a, gradi), x, y)
    forma(margine(messo([[(a * u, b * u) for a, b in giro]]), 0, .003), oro, z, .014, .006)
    forma(messo([[(a * u, b * u + .10 * u) for a, b in rett(1.80, .20, .06)]]), oro, z + .012, .012, .005)
    lampadine([messo([[(a * u, b * u)]])[0][0] for a, b in punte], oro, z + .018, .085 * w)
    if gemma:
        forma(messo([[(0, .36 * u), (.16 * u, .58 * u), (0, .84 * u), (-.16 * u, .58 * u)]]), gemma, z + .026, .006, .004)


def tonda(meta):
    """Sagoma morbida e uguale dalle due parti: si danno i punti della metà destra, dall'alto in basso."""
    return curva(list(meta) + [(-x, y) for x, y in list(meta)[::-1] if x > 1e-6])


def passi(linea, passo, da=0.):
    """Punti a distanza uguale lungo una linea aperta, con la direzione: [(x, y, gradi)]."""
    out, manca = [], da
    for (x0, y0), (x1, y1) in zip(linea, linea[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        while d > 1e-9 and manca <= d:
            out.append((x0 + (x1 - x0) * manca / d, y0 + (y1 - y0) * manca / d, math.degrees(math.atan2(y1 - y0, x1 - x0))))
            manca += passo
        manca -= d
    return out


@insegna("lecce_al_fanfurra")
def f():
    """L'elmo del cavaliere, col pennacchio lungo quanto l'insegna."""
    scena(tela=(3.2, 1.4))
    acciaio, chiaro = materiale((.50, .52, .56), .55, .30, (.36, .38, .42), (3, 3, 3), .10), materiale((.64, .66, .70), .50, .26, (.50, .52, .56), (3, 3, 3), .08)
    buio, oro, crema = vernice((.02, .02, .025), 0), materiale(tinta("#e0a62e"), .4, .28, sporco=.05), vernice(tinta("#fff2d6", 1.15), .02)
    rosso, cupo = materiale(tinta("#c0262c"), 0, .7, tinta("#a01c24"), (3, 3, 3), .05, .10), vernice(tinta("#7a1018"), 0)
    piuma = curva([(-1.02, .34), (-.80, .540), (-.30, .610), (.40, .605), (1.00, .540), (1.38, .370), (1.53, .10), (1.49, -.10), (1.36, -.095), (1.16, .010), (.80, .040), (.20, .040), (-.40, .070), (-.78, .18)])
    r, scuro_ = random.Random(15), materiale(tinta("#8e1620"), 0, .7, tinta("#74101a"), (3, 3, 3), .04, .10)

    def piumata(giro, x0, x1, mat, z, fondo):
        """Una piuma di struzzo: le barbe si aprono lungo i due bordi, tutte piegate verso la punta."""
        tagli, x = [], x0
        while x < x1:
            giu, su = da_a(giro, x)
            for y, k in ((su, 1), (giu, -1)):
                d = r.uniform(.055, .115) * min(1, (su - giu) / .40)
                tagli.append([(x - .004, y + .05 * k), (x + r.uniform(.030, .052), y + .05 * k), (x - d * .75, y - d * k)])
            x += r.uniform(.070, .105)
        forma(margine([giro], 0, .003, meno=tagli), mat, z, .022, .009)
        for k in range(int((x1 - x0) / .052)):                                                 # le righe delle barbe
            x = x0 + .052 * k
            giu, su = da_a(giro, x)
            for y, v in ((su, 1), (giu, -1)):
                pezzo(striscia([(x, y - .040 * v), (x - .038, y - .080 * v), (x - .085, y - .115 * v)], .007), fondo, z + .0405)
    dietro = curva([(-1.02, .30), (-.90, .53), (-.52, .655), (.10, .665), (.62, .660), (1.02, .625), (1.22, .535), (1.10, .48), (.60, .40), (-.40, .30)])
    piumata(dietro, -.70, 1.05, scuro_, -.030, cupo)
    piumata(piuma, -.72, 1.42, rosso, .015, cupo)
    z = .0560
    tubi([curva([(.98, .215), (1.22, .165), (1.40, .070), (1.47, -.020)], False)], vernice(tinta("#f4c9a0"), 0), z, .010, fine=.3)      # il rachide, verso la punta
    testo("Al Fanfulla", OLEO, .27, .330, z + .001, 1.80, crema, "rilievo", .29, contorno=(scuro_, .014))
    forma([curva([(-1.00, .455), (-1.24, .385), (-1.40, .20), (-1.44, -.02), (-1.40, -.22), (-1.22, -.34), (-.98, -.36), (-.78, -.30), (-.68, -.10), (-.70, .16), (-.82, .37)])], acciaio, .050, .040, .040)
    forma(margine([[(-1.42, -.30), (-.74, -.30), (-.58, -.50), (-1.52, -.50)]], 0, .015), acciaio, .080, .040, .020)      # la gorgiera
    tubi([[(-1.51, -.455), (-.60, -.455)]], oro, .165, .014)
    forma(margine([curva([(-1.02, .24), (-1.30, .20), (-1.45, .06), (-1.54, -.08), (-1.44, -.22), (-1.14, -.25), (-.98, -.14), (-.94, .06)])], 0, .008), chiaro, .150, .030, .020)      # la visiera
    pezzo(margine([[(-1.43, .070), (-1.10, .100), (-1.10, .058), (-1.45, .030)]], 0, .004), buio, .2205)
    pezzo([a for i in range(4) for j in range(3) for a in disco(-1.36 + .070 * i + .02 * j, -.050 - .055 * j, .013)], buio, .2205)
    tubi([curva([(-.86, .40), (-1.10, .43), (-1.30, .32), (-1.42, .12)], False)], oro, .150, .018)
    lampadine([(-1.02, -.02)], oro, .222, .042)
    forma(disco(-.90, .375, .070, .055), oro, .100, .040, .020)                                   # il portapennacchio
    pillola("cucina salentina", .42, -.170, 1.36, vernice(tinta("#2b3340"), .04), crema)


@insegna("lecce_pulred_pork")
def f():
    """Il maiale tirato: davanti di qua, dietro di là, e in mezzo un elastico."""
    scena(tela=(3.2, 1.3))
    rosa, scuro_, zoccolo = materiale(tinta("#f2a0a4"), 0, .45, tinta("#e88a90"), (2, 2, 2), .04, lucido=.2), vernice(tinta("#cf6a74"), 0), vernice(tinta("#6e3a3c"), .02)
    bruno, bianco, nero = vernice(tinta("#5c1820"), 0), vernice((1, 1, 1), 0), vernice((.02, .02, .02), 0)
    for i, x in enumerate((-1.18, -.92, .80, 1.02)):
        forma(margine([[(x - .075, -.02), (x + .075, -.02), (x + .062, -.40), (x - .062, -.40)]], 0, .02), rosa, .004 * i, .030, .020)
        forma([rett(.150, .080, .02)], zoccolo, .012 + .004 * i, .032, .020, x, -.385)
    tubi([curva([(-1.32, .22), (-1.42, .30), (-1.50, .24), (-1.45, .15), (-1.38, .20), (-1.43, .32), (-1.53, .36)], False)], rosa, .030, .024, fine=.45)
    corpo = curva([(-1.36, .10), (-1.29, .32), (-1.04, .43), (-.74, .355), (-.42, .285), (0, .270), (.36, .285), (.64, .345), (.88, .42), (1.12, .38), (1.20, .12), (1.10, -.14), (.86, -.20), (.62, -.125), (.34, -.065), (0, -.050), (-.42, -.065), (-.74, -.135), (-1.04, -.22), (-1.29, -.12)])
    forma([corpo], rosa, .030, .045, .040)
    z = .1555
    for s in (0, 1):                                                                         # le pieghe di dove tira
        for k, (a, b) in enumerate(((-.66, .56), (-.48, .40))):
            verso = -1 if s else 1
            riga = [(a + (b - a) * t / 14, da_a(corpo, a + (b - a) * t / 14)[s] + verso * (.020 + .020 * k)) for t in range(15)]
            pezzo(striscia(riga, .009), scuro_, z)
    testo("PULLED PORK", LILITA, -.085, .110, z, 1.90, bruno, "rilievo", .300, .02, piega=pancia(.95, -.24))
    forma([curva([(.98, .42), (1.00, .60), (1.14, .50), (1.16, .38)])], scuro_, .100, .020, .015)   # la testa
    forma([curva([(1.26, .42), (1.40, .58), (1.45, .44), (1.38, .32)])], scuro_, .100, .020, .015)
    forma(disco(1.20, .19, .265, .255), rosa, .110, .040, .040)
    zt = .2305
    forma(disco(1.37, .13, .135, .105), scuro_, zt - .012, .030, .020)
    pezzo(disco(1.33, .13, .020, .032) + disco(1.41, .13, .020, .032), bruno, zt + .0585)
    for x in (1.10, 1.26):                                                                    # occhi spalancati
        pezzo(disco(x, .285, .050, .058), bianco, zt)
        pezzo(disco(x + .010, .285, .018), nero, zt + .0018)
    pezzo(striscia([(1.10 + .030 * k, .005 - .022 * math.sin(math.pi * k / 7)) for k in range(8)], .018), bruno, zt)
    pillola("pizze · rustici · panzerotti", -.06, -.300, 1.44, bruno, vernice(tinta("#ffe9dc", 1.12), 0), alt=.080)


@insegna("lecce_jorry_roger")
def f():
    """Il forziere del pirata, aperto e troppo pieno."""
    scena(tela=(3.2, 1.46))
    r = random.Random(11)
    legno_, bordo_ = legno(tinta("#8a4f26"), tinta("#5e3012"), .20), legno(tinta("#6e3a18"), tinta("#4a240c"), .20)
    ferro_, velluto, osso = materiale((.13, .12, .115), .7, .42, (.22, .13, .07), (5, 5, 5), .15), materiale(tinta("#5a0f1c"), 0, .85, tinta("#44080f"), (3, 3, 3), .04, .1), vernice(tinta("#f0e6cc"), .06)
    monete = [materiale(tinta(c), .45, .24, sporco=.03) for c in ("#f2bc34", "#e0a020", "#ffd055")]
    cop = lambda k: [(-1.32 + k, .02), (1.32 - k, .02), (1.32 - k, .36)] + [((1.32 - k) * math.cos(math.radians(a)), .36 + (.345 - k) * math.sin(math.radians(a))) for a in range(6, 175, 6)] + [(-1.32 + k, .36)]
    forma(margine([cop(0)], 0, .01), bordo_, -.030, .040, .010)
    forma(margine([cop(.085)], 0, .01), velluto, .0305, .001, .0005)
    tubi([[(-.36, .345), (.36, .605)], [(-.36, .605), (.36, .345)]], osso, .046, .020)               # il teschio nel coperchio
    for x, y in ((-.36, .345), (.36, .605), (-.36, .605), (.36, .345)):
        lampadine([(x, y + .022), (x + math.copysign(.022, x), y - .012)], osso, .046, .027)
    forma(margine(disco(0, .505, .140, .125) + [rett(.150, .13, .03)] + [[(p, q + .37) for p, q in rett(.150, .12, .03)]], 0, .012, unione=True, meno=[rett(9, .62, .001)]), osso, .055, .014, .012)
    for x in (-.055, .055):
        pezzo(disco(x, .495, .034, .038), vernice(NERO, 0), .0935)
    pezzo([[(0, .455), (.016, .428), (-.016, .428)]], vernice(NERO, 0), .0935)
    for k in range(150):                                                                       # le monete, a mucchio
        x = r.uniform(-1.20, 1.20)
        y = r.uniform(-.02, .10 + .175 * (1 - (x / 1.25)**2))
        forma(sposta(gira(disco(0, 0, .066, .066 * r.uniform(.45, 1)), r.uniform(-50, 50)), x, y), monete[k % 3], .060 + .0009 * k - .10 * y, .006, .005)
    for x, y, c in ((-.78, .150, "#1f9a56"), (.52, .205, "#d02638"), (.96, .110, "#2a62c8"), (-.36, .215, "#d02638")):
        forma(sposta(gira([[(-.070, .020), (-.035, .060), (.035, .060), (.070, .020), (0, -.070)]], r.uniform(-25, 25)), x, y), materiale(tinta(c), 0, .06, sporco=0, lucido=1), .215, .014, .010)
    perle = curva([(.62, .16), (.70, .02), (.84, -.075), (1.00, -.04), (1.08, .10)], False)
    for i in range(3):                                                                         # il davanti, a doghe
        forma([rett(2.80, .172, .006)], (legno_, bordo_, legno_)[i], .240, .030, .007, 0, -.080 - .182 * i)
    for x in (-1.27, 1.27):
        forma([rett(.150, .575, .01)], ferro_, .285, .012, .005, x, -.262)
        lampadine([(x, y) for y in (-.05, -.19, -.33, -.47)], ferro_, .308, .020)
    z = .2845
    lampadine([(x, y) for x, y, _ in passi(perle, .046)], vernice((1, .97, .92), 0), z + .012, .024)
    forma([rett(.250, .175, .03)], ferro_, z + .002, .014, .006, -.0, .030)
    pezzo(disco(0, .045, .026) + [[(-.012, .035), (.012, .035), (.020, -.020), (-.020, -.020)]], vernice(NERO, 0), z + .029)
    testo("JOLLY ROGER", RYE, 0, -.205, z, 2.20, vernice(tinta("#ffe2a0", 1.12), .04), "rilievo", .255, .02)
    sotto("caffè · aperitivi", 0, -.445, z, 1.25, vernice(CREMA, .02), alt=.095)


@insegna("lecce_principe_di_quadri")
def f():
    """Il ranocchio con la corona, coi rombi delle carte."""
    scena(tela=(3.2, 1.46))
    verde, scuro_, pancia_ = materiale(tinta("#58a63c"), 0, .35, tinta("#468f2e"), (3, 3, 3), .04, lucido=.5), vernice(tinta("#1f4a18"), 0), materiale(tinta("#eef0b8"), 0, .4, tinta("#dfe49c"), (2, 2, 2), .03, lucido=.3)
    rosso, bianco = materiale(tinta("#d01f2e"), 0, .2, sporco=0, lucido=.8), vernice((1, 1, .97), 0)
    for s in (-1, 1):                                                                          # le zampe
        forma([curva([(s * 1.02, -.30), (s * 1.34, -.30), (s * 1.52, -.42), (s * 1.46, -.53), (s * 1.05, -.54)])], verde, -.012, .050, .025)
    corpo = tonda([(0, .285), (.55, .290), (1.05, .180), (1.36, -.03), (1.42, -.26), (1.18, -.46), (.60, -.535)])
    forma([corpo], verde, 0, .050, .045)
    z = .1405
    for s in (-1, 1):
        for k in range(3):
            forma(disco(s * (1.08 + .135 * k), -.515, .075, .038), verde, .060 + .002 * k, .030, .020)
        forma(disco(s * .66, .375, .215, .205), verde, .040, .050, .045)
        forma(disco(s * .66, .385, .145, .140), bianco, .172, .012, .010)
        pezzo(disco(s * .64, .380, .088, .060), scuro_, .2045)
        pezzo(disco(s * .64 - .03, .402, .020), bianco, .2063)
        pezzo(disco(s * .070, .205, .020, .014), scuro_, z)
    tubi([[(1.13 * t / 14, .020 + .135 * abs(t / 14)**2.2) for t in range(-14, 15)]], scuro_, z, .015)
    forma(margine([tonda([(0, -.045), (.55, -.030), (.98, -.020), (1.13, -.18), (.98, -.40), (.50, -.490), (0, -.500)])], 0, .01), pancia_, z - .002, .002, .001)
    for s in (-1, 1):
        for x, y, q in ((1.255, -.02, .066), (1.285, -.235, .056)):
            pezzo([[(s * x, y + q * 1.35), (s * x + q, y), (s * x, y - q * 1.35), (s * x - q, y)]], rosso, z + .003)
    testo("Principe di Quadri", OLEO, 0, -.195, z + .0025, 1.92, vernice(tinta("#8c1420"), .02), "rilievo", .27)
    sotto("idee regalo", 0, -.405, z + .0025, 1.0, scuro_, alt=.090)
    corona(0, .300, .50, .100, 0, rosso)


@insegna("nardo_gamberinus")
def f():
    """Un gambero con la corona e il boccale: il re della birra."""
    scena(tela=(3.2, 1.46))
    rosso, chiaro, cupo = materiale(tinta("#ec6238"), 0, .32, tinta("#dc4a26"), (3, 3, 3), .04, lucido=.5), materiale(tinta("#f68a58"), 0, .35, sporco=.03, lucido=.4), vernice(tinta("#9c2a14"), 0)
    crema = vernice(tinta("#fff4dc", 1.15), 0)
    for k, a in enumerate((188, 218, 250, 282)):                                              # il ventaglio della coda
        forma(sposta(gira([curva([(0, .030), (.16, .062), (.29, .050), (.30, -.040), (.16, -.062), (0, -.030)])], a), -1.12, -.215), chiaro if k % 2 else rosso, .010 + .004 * k, .016, .010)
    zampe = [[(x, -.02), (x + .10, -.15), (x + .02, -.285)] for x in (-.30, -.08, .14, .36, .58, .80)]
    tubi([curva(p, False) for p in zampe], cupo, .020, .024, fine=.35)
    tubi([curva([(1.20, .24), (1.44, .43), (1.38, .625), (1.05, .670), (.30, .640), (-.50, .560), (-1.20, .400), (-1.50, .230)], False)], cupo, .030, .014, fine=.35)
    tubi([curva([(1.24, .16), (1.47, .20), (1.54, .02), (1.50, -.14)], False)], cupo, .030, .013, fine=.4)
    corpo = curva([(-1.02, -.29), (-1.20, -.16), (-1.10, .04), (-.80, .24), (-.35, .375), (.20, .420), (.72, .385), (1.08, .300), (1.50, .285), (1.24, .160), (1.12, .010), (.86, -.075), (.40, -.055), (-.10, -.050), (-.52, -.110), (-.82, -.225)])
    forma(margine([corpo], 0, .006), rosso, .030, .050, .040)
    z = .1605
    for x in (-.95, -.74, -.50, -.22, .08, .38, .66):                                         # gli anelli del guscio, solo ai bordi
        su, giu = da_a(corpo, x)[1], da_a(corpo, x)[0]
        pezzo(striscia([(x, su - .012), (x - .022, su - .045), (x - .030, su - .085)], .018), cupo, z)
        if x > -.80:
            pezzo(striscia([(x - .030, giu + .070), (x - .020, giu + .040), (x, giu + .012)], .018), cupo, z)
    testo("Gamberinus", LILITA, .010, .165, z, 1.72, crema, "rilievo", .285, .02, piega=lambda x, y: (x, y - .150 * (x - .18)**2 + .02))
    lampadine([(1.065, .205)], vernice((.02, .02, .02), 0), z + .020, .046)
    lampadine([(1.052, .222)], vernice((1, 1, 1), 0), z + .058, .013)
    corona(.845, .365, .33, .120, -14)
    tubi([curva([(.92, -.03), (1.02, -.14), (1.12, -.19)], False)], cupo, .100, .028, fine=.7)
    vetro, birra, schiuma = materiale(tinta("#f6e2a8"), 0, .08, sporco=0, lucido=1), materiale(tinta("#eda21c"), 0, .10, tinta("#dc8a10"), (4, 4, 4), 0, lucido=1), materiale(tinta("#fffaf0", 1.12), 0, .6, sporco=0)
    tubi([curva([(1.37, -.16), (1.50, -.19), (1.51, -.35), (1.37, -.40)], False)], vetro, .080, .026)
    forma([rett(.300, .380, .03)], birra, .070, .040, .015, 1.235, -.300)
    pezzo([a for x in (1.165, 1.235, 1.305) for a in [[(p + x, q - .315) for p, q in rett(.018, .26, .008)]]], vetro, .1405)
    for x, y, q in ((1.10, -.11, .055), (1.18, -.085, .066), (1.28, -.080, .062), (1.365, -.115, .052), (1.12, -.165, .034)):
        forma(disco(x, y, q), schiuma, .100 + .003 * (x * 10 % 3), .030, .022)
    pillola("caffè in ghiaccio · panini", .02, -.425, 1.70, vernice(tinta("#7a1f12"), .03), crema, alt=.090)


@insegna("nardo_dei_dottoroni")
def f():
    """Il diploma di laurea, col tocco e il sigillo: centodieci."""
    scena(tela=(3.2, 1.46))
    carta, retro = materiale(tinta("#f3e3b8"), 0, .8, tinta("#e6cf98"), (2, 2, 2), .16, .12), materiale(tinta("#dcc288"), 0, .8, tinta("#caac6c"), (2, 2, 2), .16, .12)
    inchiostro, rosso, cera = vernice(tinta("#1d2440"), .02), materiale(tinta("#b01c2a"), 0, .6, tinta("#961622"), (3, 3, 3), .04), materiale(tinta("#a8161e"), 0, .22, tinta("#8c1016"), (6, 6, 6), 0, lucido=.6)
    nero, oro = materiale((.028, .028, .036), 0, .75, sporco=.04), materiale(tinta("#e8b030"), .3, .35, sporco=.03)
    su = [(-1.30 + 2.60 * k / 40, .430 + .012 * math.sin(k * .55)) for k in range(41)]
    giu = [(-1.30 + 2.60 * k / 40, -.440 + .012 * math.sin(k * .47 + 1)) for k in range(41)]
    forma([giu + su[::-1]], carta, 0, .016, .003)
    for s in (-1, 1):                                                                          # i due rotoli
        forma([rett(.230, .985, .02)], retro, .010, .030, .050, s * 1.330, -.005)
        for y in (.505, -.515):
            tubi([[(s * 1.330 + q * math.cos(a), y + q * .34 * math.sin(a)) for a, q in ((k * .45, .135 - .0034 * k) for k in range(34))]], vernice(tinta("#a88648"), 0), .120, .008)
    z = .0225
    pezzo(margine([rett(2.22, .74, .02)], 0) + margine([rett(2.19, .71, .02)], 0), inchiostro, z)
    testo("UNIVERSITÀ DELLA BUONA TAVOLA", CINZEL, .28, .268, z, 1.42, inchiostro, alt=.062, spazio=.06, peso=700)
    testo("Dei Dottoroni", PLAYBALL, 0, .040, z, 2.02, inchiostro, "rilievo", .345, .01, grasso=.008)
    sotto("antipasti · primi · dolci", -.24, -.245, z, 1.40, rosso, alt=.090)
    for g in (-16, 14):                                                                        # il nastro e il sigillo
        forma(margine(sposta(gira([[(-.055, 0), (.055, 0), (.055, -.290), (0, -.245), (-.055, -.290)]], g), .86, -.260), 0, .004), rosso, z + .003 + .004 * (g > 0), .004, .002)
    r = random.Random(4)
    forma([curva([(.86 + (.158 + r.uniform(-.012, .012)) * math.cos(2 * math.pi * k / 13), -.262 + (.158 + r.uniform(-.012, .012)) * math.sin(2 * math.pi * k / 13)) for k in range(13)])], cera, z + .012, .012, .014)
    tubi([cerchio(.86, -.262, .118, n=30)], cera, z + .052, .010)
    testo("110", ALFA, .86, -.262, z + .0525, .170, vernice(tinta("#ffd9c8", 1.1), 0), alt=.100)
    forma([curva([(-1.17, .47), (-.75, .47), (-.72, .32), (-.96, .270), (-1.20, .32)])], nero, .060, .020, .010)      # il tocco
    forma(margine([[(-1.46, .500), (-.96, .660), (-.46, .500), (-.96, .345)]], 0, .008), nero, .105, .012, .006)
    tubi([curva([(-.96, .505), (-.74, .510), (-.565, .470), (-.545, .360)], False)], oro, .134, .010)
    lampadine([(-.96, .505)], oro, .134, .022)
    lampadine([(-.545, .350)], oro, .134, .022)
    forma([[(-.565, .345), (-.525, .345), (-.505, .220), (-.585, .220)]], oro, .122, .010, .005)


@insegna("nardo_la_cattedra")
def f():
    """La cattedra del maestro, con la pizza al posto del registro."""
    scena(tela=(3.2, 1.46))
    piano, verde, ferro_ = legno(tinta("#d0964e"), tinta("#a86e2c"), .12, lucido=.3), materiale(tinta("#2f6a54"), 0, .4, tinta("#265844"), (2, 2, 2), .12), materiale((.30, .31, .32), .7, .35, sporco=.1)
    crema = vernice(tinta("#fbf3dc", 1.12), .02)
    for x in (-1.26, 1.26):
        forma([rett(.085, .30, .01)], ferro_, -.01, .030, .008, x, -.400)
    forma([rett(2.74, .515, .02)], verde, 0, .040, .008, 0, -.190)
    forma([rett(2.98, .085, .015)], piano, 0, .090, .012, 0, .085)
    forma(margine([[(p, q - .200) for p, q in rett(2.62, .400, .02)]], 0) + margine([[(p, q - .200) for p, q in rett(2.60, .380, .02)]], 0), crema, .0565, .0008, .0004)
    z = .0565
    testo("La Cattedra", OLEO, 0, -.130, z, 1.95, crema, "rilievo", .235)
    sotto("forno a legna", 0, -.330, z, 1.05, vernice(tinta("#ffd27a", 1.1), 0), alt=.085)
    base = .128
    for k, (c, w, dx) in enumerate((("#b8322a", .60, 0), ("#2c5c9c", .54, .02), ("#e0a42c", .56, -.02))):      # tre libri e la mela
        y = base + .040 + .080 * k
        forma([rett(w, .074, .010)], vernice(tinta(c), .06), .02, .050, .006, -1.05 + dx, y)
        pezzo([rett(.026, .074, .003)] + [[(p + w - .09, q) for p, q in rett(.012, .074, .003)]], crema, .0825, x=-1.05 + dx - w / 2 + .055, y=y)
    ym = base + .240
    forma([curva([(-1.05, ym + .175), (-.985, ym + .190), (-.925, ym + .125), (-.945, ym + .035), (-1.010, ym + .004), (-1.05, ym + .014), (-1.090, ym + .004), (-1.155, ym + .035), (-1.175, ym + .125), (-1.115, ym + .190)])], materiale(tinta("#cc2420"), 0, .18, tinta("#e0502a"), (4, 4, 4), 0, lucido=.8), .030, .030, .030)
    tubi([curva([(-1.05, ym + .165), (-1.045, ym + .215), (-1.020, ym + .245)], False)], vernice(tinta("#4a2a12"), 0), .080, .010)
    forma([curva([(-1.03, ym + .205), (-.96, ym + .245), (-.90, ym + .225), (-.96, ym + .195)])], vernice(tinta("#4f9a34"), 0), .075, .006, .004)
    px, py, q = .16, base + .268, .268                                                          # la pizza, in piedi
    crosta, sugo, latte, basilico = materiale(tinta("#d9984a"), 0, .7, tinta("#b8702a"), (9, 9, 9), .03, .3), materiale(tinta("#d23a1c"), 0, .4, tinta("#b82c12"), (8, 8, 8), 0), vernice(tinta("#fff6e0", 1.1), 0), vernice(tinta("#2f8a34"), 0)
    forma(disco(px, py, q), crosta, .0, .030, .030)
    forma(disco(px, py, q * .80), sugo, .0905, .002, .001)
    r = random.Random(8)
    for a, d in ((20, .55), (85, .50), (150, .60), (215, .45), (275, .58), (330, .30), (120, .12)):
        x, y = px + q * d * math.cos(math.radians(a)), py + q * d * math.sin(math.radians(a))
        forma([curva([(x + r.uniform(.040, .058) * math.cos(2 * math.pi * k / 7), y + r.uniform(.034, .050) * math.sin(2 * math.pi * k / 7)) for k in range(7)])], latte, .0935 + a * .000006, .003, .004)
    for a, d in ((50, .36), (180, .28), (300, .62), (245, .68), (118, .66)):
        x, y = px + q * d * math.cos(math.radians(a)), py + q * d * math.sin(math.radians(a))
        forma(sposta(gira([curva([(-.042, 0), (0, .022), (.046, 0), (0, -.022)])], a * 1.7), x, y), basilico, .1065, .003, .002)
    forma([rett(.230, .250, .02)], materiale(tinta("#3f78b0"), 0, .3, sporco=.05), .050, .040, .015, 1.14, base + .125)      # il portamatite
    for k, (dx, g, h, c) in enumerate(((-.065, 9, .27, "#e8b12a"), (-.015, 2, .32, "#d23a2a"), (.035, -5, .25, "#3c9a48"), (.075, -13, .29, "#e8762a"))):
        a = [[(-.021, 0), (.021, 0), (.021, h), (0, h + .055), (-.021, h)]]
        forma(margine(sposta(gira(a, g), 1.14 + dx, base + .11), 0, .006), vernice(tinta(c), 0), .012 + .006 * k, .012, .003)
        pezzo(sposta(gira([[(-.012, h + .025), (.012, h + .025), (0, h + .050)]], g), 1.14 + dx, base + .11), vernice((.05, .05, .06), 0), .0315 + .006 * k)
    tubi([[(.52, base + .012), (.86, base + .470)]], legno(tinta("#e2b878"), tinta("#c89850"), .02), .060, .014)          # la bacchetta


@insegna("casarano_local")
def f():
    """Una mappa aperta: la O è il segnaposto."""
    scena(tela=(3.2, 1.3))
    carta = [materiale(tinta(c), 0, .75, tinta(d), (2, 2, 2), .08, .06) for c, d in (("#f1ead0", "#e8dfbe"), ("#dcd3b2", "#d2c8a4"))]
    blu, crema, rosso, bianco = vernice(tinta("#1c2f58"), .02), vernice(tinta("#fffaf0", 1.12), 0), materiale(tinta("#d8282a"), 0, .18, sporco=.02, lucido=.8), vernice((1, 1, 1), 0)
    n, w, alt = 6, 3.02 / 6, .455
    orlo = lambda x: .060 * abs(((x + 1.51) / w + 1) % 2 - 1)                                    # la mappa va su e giù a ogni piega
    for i in range(n):
        x0, x1 = -1.51 + w * i, -1.51 + w * (i + 1)
        forma([[(x0 + .001, -.46 + orlo(x0)), (x1 - .001, -.46 + orlo(x1)), (x1 - .001, .56 + orlo(x1)), (x0 + .001, .56 + orlo(x0))]], carta[i % 2], 0, .016, .002)
    z = .0205
    tetto = [[(x, .545 + orlo(x)) for x in (-1.50 + .05 * k for k in range(61))] + [(1.50, 2), (-1.50, 2)], [(x, -.445 + orlo(x)) for x in (-1.50 + .05 * k for k in range(61))] + [(1.50, -2), (-1.50, -2)]]
    mare = curva([(-1.60, .70), (-.78, .70), (-.92, .46), (-1.10, .30), (-1.02, .10), (-1.22, -.08), (-1.30, -.30), (-1.60, -.40)])
    pezzo(margine([mare], 0, .002, meno=tetto + [[(-3, -2), (-1.49, -2), (-1.49, 2), (-3, 2)]]), vernice(tinta("#8cc4dc"), .04), z)
    for a in ([(.72, .50), (1.00, .56), (1.22, .46), (1.12, .33), (.82, .34)], [(-.72, -.26), (-.42, -.22), (-.30, -.36), (-.62, -.40)], [(1.18, -.12), (1.46, -.06), (1.47, -.32), (1.24, -.34)]):
        pezzo([curva(a)], vernice(tinta("#a9cf8c"), .04), z)
    giallo, strade = vernice(tinta("#f0b83a"), 0), vernice((1, 1, 1), 0)
    tubi([curva([(-1.02, -.42), (-.70, -.05), (-.20, .42), (.05, .55)], False), curva([(-1.0, .36), (-.4, .30), (.5, .44), (1.49, .28)], False)], strade, z, .012)
    tubi([curva([(-1.18, -.20), (-.30, -.28), (.55, -.18), (1.49, -.38)], False), curva([(.42, .52), (.62, .10), (.60, -.40)], False), curva([(1.05, -.42), (1.08, .10), (1.30, .55)], False)], strade, z, .010)
    tubi([curva([(-.86, .54), (-.62, .16), (.10, -.02), (.90, .06), (1.49, -.02)], False)], giallo, z + .004, .018)
    posti = in_fila("LOCAL", ARCHIVO, 2.55, alt, .075, {"O": .215})
    for c, x, h, m in posti:
        if c != "O":
            lettera(c, ARCHIVO, x, .085, z + .022, h, blu, "rilievo", contorno=(crema, .026))
        else:
            q, cy = .205, .245
            goccia = [(x + q * math.cos(math.radians(a)), cy + q * math.sin(math.radians(a))) for a in range(-28, 209, 8)] + [(x - .060, -.03), (x, -.165), (x + .060, -.03)]
            pezzo(disco(x, -.150, .105, .034), vernice(tinta("#8a8468"), 0), z + .022)
            forma(margine([curva(goccia, n=3)], 0, .004), rosso, z + .040, .030, .025)
            forma(disco(x, cy, .090), bianco, z + .1205, .004, .004)
    pillola("cucina di casa", 0, -.315, 1.18, blu, crema, z=.030, alt=.095)


@insegna("casarano_eulopa")
def f():
    """La valigia di uno che l'ha girata tutta, con gli adesivi."""
    scena(tela=(3.2, 1.46))
    cuoio, scuro_, ottone_ = materiale(tinta("#a9642e"), 0, .45, tinta("#8e4e1e"), (3, 3, 3), .14, .20, lucido=.2), materiale(tinta("#5e2f14"), 0, .5, tinta("#4a220c"), (4, 4, 4), .10, .15), materiale(tinta("#e0a83c"), .5, .28, sporco=.06)
    crema, blu, giallo, rosso, bianco = vernice(tinta("#fff0cf", 1.14), .02), vernice(tinta("#1f3f8c"), 0), vernice(tinta("#f6c62e"), 0), vernice(tinta("#c8302a"), 0), vernice(tinta("#f8f4e8", 1.1), .02)
    tubi([curva([(-.33, .40), (-.31, .57), (-.18, .635), (.18, .635), (.31, .57), (.33, .40)], False)], scuro_, .040, .042)
    corpo = [(p, q - .055) for p, q in rett(2.96, .980, .10)]
    forma([corpo], cuoio, 0, .045, .020)
    z = .0855
    tubi([[(p, q - .055) for p, q in rett(2.90, .920, .09)] + [(1.45, -.055 + .37)]], scuro_, z - .004, .010)
    for sx in (-1, 1):                                                                         # angoli e cinghie
        for sy in (-1, 1):
            angolo = [(1.485, .20), (1.485, .39), (1.45, .455), (1.385, .495), (1.18, .495), (1.24, .43), (1.42, .25)]
            forma(margine([[(sx * x, sy * y - .055) for x, y in angolo]], 0, .008), scuro_, z - .012, .012, .005)
            lampadine([(sx * 1.40, sy * .41 - .055)], ottone_, z + .012, .018)
        forma([rett(.120, 1.00, .01)], scuro_, z, .008, .004, sx * 1.02, -.055)
        forma(telaio(.180, .130, .02, .028), ottone_, z + .014, .008, .004, sx * 1.02, .285)
        forma([rett(.150, .085, .015)], ottone_, z, .014, .006, sx * .55, .385)
    testo("EUROPA", ABRIL, 0, .035, z + .001, 1.72, crema, "rilievo", .335, .02, contorno=(scuro_, .012))

    def adesivo(x, y, g, sagoma_, col, k):
        pezzo(sposta(gira(margine(sagoma_, .010), g), x, y), bianco, z + .0002 + .0002 * k)
        pezzo(sposta(gira(sagoma_, g), x, y), col, z + .0020 + .0002 * k)
        return lambda a, m: pezzo(sposta(gira(a, g), x, y), m, z + .0040 + .0002 * k)
    d = adesivo(-1.245, -.035, 0, disco(0, 0, .120), blu, 0)                                  # le stelle in cerchio
    d([s for k in range(12) for s in stella(.085 * math.cos(math.pi * k / 6), .085 * math.sin(math.pi * k / 6), .017)], giallo)
    d = adesivo(1.245, .045, 6, [rett(.225, .300, .015)], vernice(tinta("#f0a8b4"), 0), 1)       # Parigi
    d([[(-.075, -.115), (-.045, -.115), (-.012, .03), (-.006, .125), (.006, .125), (.012, .03), (.045, -.115), (.075, -.115), (.030, .0), (.012, .10), (-.012, .10), (-.030, .0)], rett(.080, .014, .002), [(p, q - .055) for p, q in rett(.110, .014, .002)]], vernice(tinta("#5a2a48"), 0))
    d = adesivo(-.735, -.375, -7, [rett(.380, .155, .02)], rosso, 2)
    testo("LONDRA", OSWALD, -.735, -.375, z + .0045, .29, bianco, alt=.090, peso=700, gradi=-7)
    d = adesivo(.745, -.375, 5, [rett(.370, .155, .075)], vernice(tinta("#2f8a5c"), 0), 3)
    testo("LISBONA", OSWALD, .745, -.375, z + .0047, .27, giallo, alt=.085, peso=700, gradi=5)
    d = adesivo(-.78, .305, 5, [[(-.150, -.075), (.150, -.075), (0, .125)]], vernice(tinta("#e88a2c"), 0), 4)
    testo("ATENE", OSWALD, -.78, .270, z + .0049, .150, bianco, alt=.055, peso=700, gradi=5)
    d = adesivo(.80, .320, -8, [rett(.300, .150, .02)], vernice(tinta("#f4d24a"), 0), 5)
    testo("BERLINO", OSWALD, .80, .320, z + .0051, .24, vernice((.05, .05, .05), 0), alt=.080, peso=700, gradi=-8)
    pezzo([rett(1.02, .150, .02)], crema, z + .0008, x=0, y=-.360)
    sotto("caffè · aperitivi", 0, -.360, z + .0028, .90, scuro_, alt=.085)


@insegna("cutrofiano_i_frutti_del_sarto")
def f():
    """Il puntaspilli a forma di pomodoro."""
    scena(tela=(3.2, 1.46))
    r = random.Random(6)
    raso, cupo, foglia = materiale(tinta("#d2281e"), 0, .38, tinta("#b81c16"), (2, 2, 2), .03, .05, lucido=.3), vernice(tinta("#8a120e"), 0), materiale(tinta("#3f8a34"), 0, .8, tinta("#327228"), (9, 9, 9), .03, .3)
    acciaio, crema = materiale((.72, .73, .76), .6, .2, sporco=0), vernice(tinta("#fff4dc", 1.15), 0)
    teste = [materiale(tinta(c), 0, .15, sporco=0, lucido=1) for c in ("#f4c52c", "#2f6fc4", "#ffffff", "#e85a9c", "#38a05c")]
    pomo = tonda([(0, .270), (.32, .335), (.80, .310), (1.17, .150), (1.29, -.07), (1.16, -.30), (.78, -.440), (.30, -.480)])
    for k, (x, dx, h) in enumerate(((-.98, -.17, .28), (-.74, -.10, .34), (-.50, -.10, .26), (-.28, -.02, .32), (.30, .05, .30), (.52, .06, .35), (.76, .13, .29), (.98, .20, .30))):
        y0 = da_a(pomo, x)[1] - .05
        tubi([[(x, y0), (x + dx, min(.655, y0 + .05 + h))]], acciaio, .055 - .006 * (k % 3), .009)
        lampadine([(x + dx, min(.655, y0 + .05 + h))], teste[k % 5], .055 - .006 * (k % 3), .042)
    forma([pomo], raso, 0, .060, .055)
    z = .1705
    for s in (-1, 1):                                                                          # gli spicchi, cuciti
        for a, b in ((.30, .47), (.62, .92)):
            tubi([curva([(s * .10, .275), (s * a, .290 - .05 * a), (s * (a + b) / 2, .215)], False)], cupo, z - .006, .011, fine=.4)
        tubi([curva([(s * 1.02, -.300), (s * .88, -.385), (s * .66, -.440)], False)], cupo, z - .006, .011, fine=.4)
    petalo = curva([(0, .035), (.15, .060), (.33, .0), (.15, -.050), (0, -.035)])
    for k, (g, q) in enumerate(((2, .95), (178, .95), (-13, .62), (193, .62), (40, .48), (140, .48))):
        forma(sposta(gira([[(x * q, y * .8) for x, y in petalo]], g), 0, .300), foglia, z + .002 + .0025 * k, .008, .006)
    lampadine([(0, .306)], foglia, z + .030, .034)
    testo("I Frutti", SANSITA, 0, .115, z, 1.05, crema, "rilievo", .190)
    testo("del Sarto", SANSITA, 0, -.135, z, 1.62, crema, "rilievo", .265)
    sotto("moda donna · uomo", 0, -.370, z, 1.16, vernice(tinta("#ffd98a", 1.1), 0), alt=.085)
    ago = [(0, 0), (.030, .30), (.032, .66), (.018, .74), (-.018, .74), (-.032, .66), (-.030, .30)]
    cruna = [(.010, .62), (.010, .70), (-.010, .70), (-.010, .62)]
    forma(margine(sposta(gira([ago, cruna], -32), 1.09, -.20), 0, .006), acciaio, z + .012, .006, .005)
    filo = curva([(1.447, .360), (1.52, .20), (1.44, -.02), (1.50, -.24), (1.36, -.44), (1.02, -.53)], False)
    tubi([filo], vernice(tinta("#f4c52c"), 0), z + .024, .011)

@insegna("copertino_zerodiciassette")
def f():
    """Un lucchetto a combinazione: 0, 1, 7."""
    scena(tela=(3.2, 1.46))
    ottone_, acciaio = materiale(tinta("#d9a23c"), .45, .30, tinta("#c08626"), (3, 3, 3), .10), materiale((.62, .64, .68), .8, .18, sporco=.05)
    buio, bianco, nero, cupo = vernice((.03, .025, .02), 0), materiale(tinta("#f8f4e6", 1.1), 0, .25, sporco=.02, lucido=.5), vernice((.02, .02, .025), 0), vernice(tinta("#4a2a08"), 0)
    tubi([[(-.78, .05), (-.78, .34)] + [(-.78 * math.cos(math.radians(a)), .34 + .275 * math.sin(math.radians(a))) for a in range(6, 175, 6)] + [(.78, .34), (.78, .05)]], acciaio, .040, .072)
    for x in (-.78, .78):
        forma([rett(.260, .070, .02)], ottone_, .010, .060, .015, x, .268)
    forma([[(p, q - .145) for p, q in rett(2.92, .770, .13)]], ottone_, 0, .055, .035)
    z = .1255
    giro = [(p, q - .148) for p, q in rett(2.78, .690, .10)]
    tubi([giro + giro[:1]], cupo, z - .003, .006)
    for i, c in enumerate("017"):                                                             # le rotelle
        x = (-.46, 0, .46)[i]
        forma([rett(.370, .290, .03)], buio, z, .003, .002, x, .030)
        forma([rett(.300, .250, .05)], bianco, z + .003, .010, .020, x, .030)
        testo(c, ALFA, x, .030, z + .0535, .24, nero, alt=.185)
        for y in (.146, -.086):
            pezzo([rett(.310, .012, .002)], materiale((.45, .43, .38), 0, .5, sporco=0), z + .0535, x=x, y=y)
        for s in (-1, 1):                                                                     # la zigrinatura
            for k in range(7):
                pezzo([rett(.016, .022, .003)], cupo, z + .0065, x=x + s * .172, y=.030 + (k - 3) * .036)
    forma([[(-.86, .030), (-.78, .075), (-.78, -.015)]], cupo, z, .002, .001)
    forma([[(.86, .030), (.78, .075), (.78, -.015)]], cupo, z, .002, .001)
    testo("ZERODICIASSETTE", OSWALD, 0, -.235, z, 2.50, cupo, "rilievo", .200, .06, peso=700)
    sotto("moda donna · uomo", 0, -.408, z, 1.16, cupo, alt=.080)


@insegna("copertino_ovestcafe_tre")
def f():
    """La bussola: l'ago punta a ovest ed è lui che porta il nome."""
    scena(tela=(3.2, 1.46))
    ottone_, carta, blu, rosso = materiale(tinta("#d9a441"), .5, .26, tinta("#b98024"), (4, 4, 4), .06), materiale(tinta("#f6ecd0", 1.05), 0, .7, tinta("#ead9ae"), (2, 2, 2), .10), materiale(tinta("#1f3a66"), 0, .25, sporco=.03, lucido=.5), materiale(tinta("#cf2d24"), 0, .25, sporco=.03, lucido=.5)
    crema, inchiostro = vernice(tinta("#fff6e0", 1.15), 0), vernice(tinta("#2c2418"), 0)
    y0, q = .085, .555
    forma(disco(0, y0, q), carta, 0, .020, .004)
    tubi([[(q * math.cos(2 * math.pi * k / 72), y0 + q * math.sin(2 * math.pi * k / 72)) for k in range(72)] + [(q, y0)]], ottone_, .030, .052)
    z = .0285
    for k in range(72):
        a, l = math.pi * k / 36, .060 if k % 6 == 0 else .030
        r0, r1 = .488 - l, .488
        pezzo(sposta(gira([rett(l, .012 if k % 6 == 0 else .006, .002)], k * 5), (r0 + r1) / 2 * math.cos(a), y0 + (r0 + r1) / 2 * math.sin(a)), inchiostro, z)
    for k in range(4):                                                                        # la rosa dei venti sotto l'ago
        pezzo(sposta(gira([[(0, 0), (.055, .055), (0, .40), (-.055, .055)]], 45 + 90 * k), 0, y0), vernice(tinta("#d9c594"), 0), z)
    testo("N", CINZEL, 0, y0 + .345, z + .001, .2, inchiostro, alt=.125, peso=800)
    lampadine([(0, y0 + q + .055)], ottone_, .030, .038)
    for s, m in ((-1, rosso), (1, blu)):                                                       # l'ago
        meta = [(0, .200), (s * 1.18, .175), (s * 1.56, 0), (s * 1.18, -.175), (0, -.200)]
        forma(margine([[(x, y + y0) for x, y in meta]], -.002, .004), m, .085, .020, .014)
    zn = .1335
    testo("OVESTCAFÉ TRE", OSWALD, 0, y0 + .012, zn, 2.30, crema, "rilievo", .285, .035, peso=700)
    forma([[(-1.500, y0), (-1.395, y0 + .055), (-1.395, y0 - .055)]], crema, zn, .002, .001)
    pillola("colazioni · aperitivi", 0, -.445, 1.36, blu, crema, z=.090, alt=.090)


@insegna("corigliano_store_58")
def f():
    """La tasca dei jeans."""
    scena(tela=(3.2, 1.46))
    r = random.Random(58)
    jeans, orlo_ = materiale(tinta("#2f5488"), 0, .9, tinta("#456fa6"), (26, 26, 26), .10, .35), materiale(tinta("#294b7c"), 0, .9, tinta("#3d659a"), (26, 26, 26), .08, .35)
    filo, rame, cuoio, bruno = vernice(tinta("#eb9a2e"), 0), materiale(tinta("#d98a4a"), .6, .28, sporco=.05), materiale(tinta("#c98a4c"), 0, .6, tinta("#b37236"), (3, 3, 3), .12, .2), vernice(tinta("#3f200c"), .02)
    # quello che spunta: il fazzoletto e il metro di legno
    rosso, bianco = materiale(tinta("#c6262a"), 0, .8, tinta("#a81c20"), (3, 3, 3), .03, .1), vernice(tinta("#fff6ea", 1.1), 0)
    pezza = curva([(-1.10, .30), (-1.16, .52), (-.98, .660), (-.80, .575), (-.62, .690), (-.44, .560), (-.24, .610), (-.20, .30)])
    forma(margine([pezza], 0, .01), rosso, -.030, .020, .015)
    pezzo(margine([a for x, y in ((-1.02, .555), (-.90, .47), (-.72, .56), (-.60, .60), (-.54, .48), (-.36, .52), (-.74, .44), (-.30, .43), (-1.06, .44)) for a in disco(x, y, .022)], 0), bianco, .0205)
    metro = materiale(tinta("#f2cf4a"), 0, .5, sporco=.04)
    for k, (x, g) in enumerate(((.98, 24), (.66, -10))):                                        # le due stecche, aperte a V
        forma(sposta(gira([rett(.165, .74, .02)], g), x, .330), metro, -.040 + .020 * k, .010, .004)
        tacche = [[(-.078, y), (-.078 + (.080 if j % 2 else .045), y), (-.078 + (.080 if j % 2 else .045), y - .009), (-.078, y - .009)] for j, y in enumerate(.330 - .048 * j for j in range(12))]
        pezzo(sposta(gira(tacche, g), x, .330), vernice((.06, .05, .04), 0), -.0115 + .020 * k)
    tasca = margine([[(-1.38, .400), (1.38, .400), (1.34, -.270), (1.16, -.385), (0, -.540), (-1.16, -.385), (-1.34, -.270)]], 0, .03)
    forma(tasca, jeans, 0, .030, .014)
    forma([rett(2.80, .165, .02)], orlo_, .020, .032, .012, 0, .345)
    z = .0585
    for d in (-.050, -.082):
        cuciture(margine([[(-1.38, .240), (1.38, .240), (1.34, -.270), (1.16, -.385), (0, -.540), (-1.16, -.385), (-1.34, -.270)]], d, .02)[0], filo, z, .048, .010)
    for y in (.392, .300):
        pezzo([a for k in range(56) for a in [[(p - 1.34 + .0487 * k, q + y) for p, q in rett(.030, .009, .003)]]], filo, z + .0185)
    for x in (-1.30, 1.30):
        forma(disco(x, .345, .044), rame, z + .018, .008, .012)
        pezzo(disco(x, .345, .014), bruno, z + .0505)
    pelle = rett(2.10, .420, .035)
    forma([[(p, q - .005) for p, q in pelle]], cuoio, z, .010, .006)
    cuciture([(p, q - .005) for p, q in rett(2.02, .340, .025)], filo, z + .0225, .055, .010)
    testo("STORE 58", ALFA, 0, -.003, z + .0225, 1.80, bruno, alt=.255, spazio=.03)
    sotto("abiti · maglie · jeans", 0, -.315, z, 1.42, vernice(tinta("#ffe2ae", 1.12), 0), alt=.088)


@insegna("corigliano_de_mattinis")
def f():
    """Un orologio da polso, col nome sul cinturino."""
    scena(tela=(3.2, 1.2))
    pelle, filo, oro = materiale(tinta("#5a2418"), 0, .45, tinta("#431810"), (5, 5, 5), .06, .25, lucido=.2), vernice(tinta("#e8c890"), 0), materiale(tinta("#e2ac42"), .55, .20, tinta("#cc8f28"), (4, 4, 4), .03)
    avorio, nero, crema = materiale(tinta("#fbf6e6", 1.08), 0, .2, sporco=.02, lucido=.6), vernice((.03, .03, .04), 0), vernice(tinta("#ffe6b4", 1.12), 0)
    y0 = .065
    lungo_ = curva([(-.62, y0 + .300), (0, y0 + .285), (.80, y0 + .262), (1.30, y0 + .240), (1.50, y0 + .135), (1.55, y0), (1.50, y0 - .135), (1.30, y0 - .240), (.80, y0 - .262), (0, y0 - .285), (-.62, y0 - .300)])
    forma([lungo_], pelle, 0, .030, .018)
    corto = [(-1.10, y0 - .290), (-1.10, y0 + .290), (-1.44, y0 + .270), (-1.44, y0 - .270)]
    forma([corto], pelle, 0, .030, .018)
    forma(sposta(telaio(.170, .640, .05, .042), -1.475, y0), oro, .040, .018, .010)
    tubi([[(-1.52, y0), (-1.30, y0)]], oro, .085, .016)
    z = .0665
    cuciture(margine([lungo_], -.036, .01)[0], filo, z, .050, .009)
    pezzo(disco(1.440, y0, .019, .024) + disco(1.345, y0, .019, .024) + disco(1.250, y0, .019, .024), nero, z)
    testo("De Mattinis", PLAYFAIR, .420, y0 + .045, z, 1.36, crema, "rilievo", .235, .02)
    sotto("gioielli · orologi", .420, y0 - .160, z, 1.05, crema, alt=.080)
    cx = -.86
    forma([rett(.120, .110, .02)], oro, .040, .040, .012, cx, y0 + .495)                       # la corona per caricarlo
    pezzo([[(p + cx + d, q + y0 + .505) for p, q in rett(.010, .085, .002)] for d in (-.040, -.020, 0, .020, .040)], nero, .1045)
    forma(disco(cx, y0, .465), oro, .030, .060, .035)
    forma(disco(cx, y0, .385), avorio, .1605, .003, .002)
    tubi([[(cx + .398 * math.cos(math.pi * k / 30), y0 + .398 * math.sin(math.pi * k / 30)) for k in range(60)] + [(cx + .398, y0)]], oro, .165, .017)
    zq = .1685
    for k in range(60):
        a, l = math.pi * k / 30, .052 if k % 5 == 0 else .018
        if k % 15:
            pezzo(sposta(gira([rett(l, .013 if k % 5 == 0 else .005, .002)], 6 * k), cx + (.362 - l / 2) * math.cos(a), y0 + (.362 - l / 2) * math.sin(a)), nero, zq)
    for t, a in (("12", 90), ("3", 0), ("6", 270), ("9", 180)):
        testo(t, PLAYFAIR, cx + .305 * math.cos(math.radians(a)), y0 + .305 * math.sin(math.radians(a)), zq, .12, nero, alt=.085)
    for g, l, w, k in ((150, .185, .030, 0), (30, .270, .022, 1)):                             # le dieci e dieci
        forma(margine(sposta(gira([[(-.050, -w / 2), (l * .8, -w * .42), (l, 0), (l * .8, w * .42), (-.050, w / 2)]], g), cx, y0), 0, .003), nero, zq + .003 + .007 * k, .003, .0015)
    tubi([[(cx + .07 * math.cos(math.radians(80)), y0 + .07 * math.sin(math.radians(80))), (cx - .28 * math.cos(math.radians(80)), y0 - .28 * math.sin(math.radians(80)))]], vernice(tinta("#c8281e"), 0), zq + .022, .005)
    lampadine([(cx, y0)], oro, zq + .020, .024)


@insegna("tuglie_il_calendario")
def f():
    """Il calendario del mese, col sabato già prenotato: birra."""
    scena(tela=(3.2, 1.46))
    carta, sotto_, rosso, nero = materiale(tinta("#fbf6e8", 1.06), 0, .7, tinta("#f0e8d2"), (2, 2, 2), .06), materiale(tinta("#d9cfb4"), 0, .8, sporco=.08), materiale(tinta("#c62a26"), 0, .45, tinta("#ac201e"), (2, 2, 2), .08), vernice(tinta("#262730"), 0)
    crema, acciaio, penna, grigio = vernice(tinta("#fff4dc", 1.15), 0), materiale((.62, .63, .66), .8, .22, sporco=.02), vernice(tinta("#d8261c"), 0), vernice(tinta("#a8a294"), 0)
    w, y1, y0 = 2.80, .555, -.530
    foglio_ = lambda dx: [(-w / 2, y0), (w / 2 - dx, y0), (w / 2, y0 + dx), (w / 2, y1), (-w / 2, y1)]
    for k, g in enumerate((-1.1, .7)):
        forma(gira([foglio_(0)], g), sotto_, .010 * k, .004, .002)
    forma([foglio_(.190)], carta, .020, .008, .002)
    z = .0325
    forma(margine([[(w / 2 - .190, y0), (w / 2, y0 + .190), (w / 2 - .165, y0 + .165)]], 0, .008), sotto_, z, .008, .003)       # l'angolo girato
    forma([[(p, q + .365) for p, q in rett(w, .380, .004)]], rosso, z, .003, .002)
    zt = z + .0075
    testo("IL CALENDARIO", ARCHIVO, 0, .340, zt, 2.42, crema, "rilievo", .245, .03)
    x = lambda c: -1.17 + .39 * c
    for c, t in enumerate("LMMGVSD"):
        testo(t, POPPINS, x(c), .112, z, .1, penna if c == 6 else nero, alt=.062, grasso=.003)
    pezzo([rett(2.62, .006, .001)], grigio, z, y=.062)
    pezzo([rett(2.62, .005, .001)], grigio, z, y=-.155)
    for k in range(14):
        c, y = k % 7, -.045 if k < 7 else -.265
        if k != 12:
            testo(str(9 + k), OSWALD, x(c), y, z, .3, penna if c == 6 else nero, alt=.125, peso=600)
        if k < 9:                                                                             # i giorni passati, cancellati
            tubi([[(x(c) - .085, y - .070), (x(c) + .085, y + .070)]], vernice(tinta("#4a6ab8"), 0), z + .002, .008)
    cx, cy = x(5), -.262                                                                      # sabato: la birra, cerchiata
    forma([rett(.105, .130, .015)], materiale(tinta("#eda21c"), 0, .2, sporco=0, lucido=.6), z, .006, .004, cx - .012, cy - .012)
    tubi([curva([(cx + .040, cy + .025), (cx + .085, cy + .015), (cx + .085, cy - .040), (cx + .040, cy - .050)], False)], materiale(tinta("#f0d48a"), 0, .2, sporco=0), z + .008, .009)
    for dx, q in ((-.052, .028), (-.012, .034), (.030, .028)):
        forma(disco(cx + dx, cy + .062, q), crema, z + .010 + abs(dx) * .02, .004, .005)
    giro = [(cx + (.158 + .010 * math.sin(k * .7)) * math.cos(.5 + k * .20), cy + (.122 + .003 * k * .2) * math.sin(.5 + k * .20)) for k in range(35)]
    tubi([giro], penna, z + .004, .010)
    sotto("birre · panini", -.12, -.440, z, .95, penna, alt=.088)
    for k in range(17):                                                                       # la spirale
        xs = -1.28 + .16 * k
        pezzo(disco(xs, .500, .022), nero, zt)
        tubi([[(xs - .012, .500), (xs - .020, .590), (xs, .622), (xs + .020, .590), (xs + .012, .505)]], acciaio, zt + .012, .010)


@insegna("tuglie_la_bombetta")
def f():
    """La bomba con la miccia di salsicce."""
    scena(tela=(3.2, 1.46))
    ghisa, orlo_, crema = materiale((.030, .031, .036), .15, .26, (.045, .046, .052), (3, 3, 3), .04, lucido=.7), materiale((.10, .10, .115), .5, .3, sporco=.05), vernice(tinta("#ffeecb", 1.15), 0)
    carne, lucida, spago = materiale(tinta("#b5452e"), 0, .22, tinta("#98341f"), (14, 14, 14), .02, .1, lucido=.8), vernice(tinta("#e88a6c"), 0), vernice(tinta("#f3e2bc"), 0)
    cx, cy, rx, ry = -.43, -.030, 1.045, .475
    forma([sposta(gira([rett(.300, .250, .03)], -52), cx + .93, cy + .385)[0]], orlo_, .040, .060, .020)
    forma([cerchio(cx, cy, rx, ry, 72)[:-1]], ghisa, 0, .060, .070)
    z = .2005
    luce = [(cx + (rx - .13) * math.cos(math.radians(a)), cy + (ry - .085) * math.sin(math.radians(a))) for a in range(106, 144, 5)]
    pezzo(striscia(luce, .055), vernice(tinta("#aab0bc"), 0), z)
    pezzo(disco(cx + (rx - .13) * math.cos(math.radians(97)), cy + (ry - .085) * math.sin(math.radians(97)), .026, .032), vernice(tinta("#aab0bc"), 0), z)
    testo("La Bombetta", LILITA, cx + .01, cy + .020, z, 1.74, crema, "rilievo", .310, .02)
    sotto("bombette · salsiccia", cx, cy - .245, z, 1.26, vernice(tinta("#ffb48a", 1.1), 0), alt=.088)
    miccia = curva([(.555, .400), (.72, .560), (.98, .610), (1.24, .530), (1.34, .330), (1.20, .150), (1.02, .010), (1.00, -.190), (1.16, -.330)], False)
    pezzi = passi(miccia, .232, .116)
    for k, (x, y, g) in enumerate(pezzi):
        q = [[(.112 * math.copysign(abs(math.cos(a))**.7, math.cos(a)), (.066 + .010 * math.cos(2 * a)) * math.copysign(abs(math.sin(a))**.8, math.sin(a))) for a in (math.pi * j / 16 for j in range(32))]]
        forma(sposta(gira(margine(q, 0, .004), g), x, y), carne, .090 + .003 * (k % 2), .030, .026)
        pezzo(sposta(gira(striscia([(-.060 + .020 * j, .022) for j in range(7)], .012), g if abs(g) < 100 else g + 180), x, y), lucida, .1735 + .003 * (k % 2))
    for x, y, g in passi(miccia, .232, .0):
        lampadine([(x, y)], spago, .120, .024)
    sx, sy = miccia[-1][0] + .085, miccia[-1][1] - .035                                       # la scintilla
    for q, c, k in ((.205, "#ff8a1e", 0), (.140, "#ffd23a", 1), (.075, "#fffbe0", 2)):
        forma(stella(sx, sy, q, 11, .52, 8 + 11 * k), materiale(tinta(c), 0, .4, sporco=0, acceso=.7), .150 + .008 * k, .004, .001)
    lampadine([(sx + d * math.cos(math.radians(a)), sy + d * math.sin(math.radians(a))) for a, d in ((20, .235), (75, .225), (-40, .215), (150, .245), (-110, .200))], materiale(tinta("#ffb02e"), 0, .4, sporco=0, acceso=.8), .15, .014)


@insegna("tuglie_fornello_acceso")
def f():
    """Il fornello a gas, con tutti i fuochi accesi."""
    scena(tela=(3.2, 1.3))
    smalto_, lamiera, ghisa = materiale(tinta("#f4ecd8", 1.05), 0, .22, tinta("#e9dfc4"), (2, 2, 2), .14, lucido=.6), materiale((.55, .56, .58), .7, .28, sporco=.12), materiale((.030, .030, .034), .3, .55, sporco=.04)
    blu, celeste, giallo = materiale(tinta("#1f62f0"), 0, .4, tinta("#2f7cff"), (4, 4, 4), 0, acceso=.55), materiale(tinta("#8fd0ff"), 0, .4, sporco=0, acceso=.75), materiale(tinta("#ffb43a"), 0, .4, sporco=0, acceso=.8)
    rosso, nero = materiale(tinta("#cc2a1c"), 0, .3, sporco=.03, lucido=.5), vernice((.03, .03, .035), 0)
    forma([[(p, q - .255) for p, q in rett(2.96, .560, .045)]], smalto_, 0, .050, .015)
    forma([rett(3.06, .060, .02)], lamiera, .010, .080, .010, 0, .045)
    for i, x0 in enumerate((-.98, 0, .98)):
        forma([rett(.420, .055, .012)], ghisa, .020, .040, .008, x0, .100)
        d = [-.150 + .060 * k for k in range(6)]
        alte = [.300, .390, .335, .420, .350, .310] if i != 1 else [.320, .375, .460, .400, .440, .320]
        forma(fiamma([(x0 + a, .130 + h) for a, h in zip(d, alte)], .130, .052), blu, .012, .010, .010)
        forma(fiamma([(x0 + a * .92, .130 + h * .60) for a, h in zip(d, alte)], .130, .034), celeste, .043, .004, .005)
        for a, h in list(zip(d, alte))[1:5:2]:
            forma([curva([(x0 + a - .014, .130 + h * .78), (x0 + a + (.012 if a < 0 else -.012), .130 + h * 1.0), (x0 + a + .016, .130 + h * .80), (x0 + a, .130 + h * .64)])], giallo, .045, .004, .003)
        for s in (-1, 1):                                                                     # la griglia
            tubi([[(x0 + s * .385, .078), (x0 + s * .385, .185), (x0 + s * .365, .205), (x0 + s * .235, .205)]], ghisa, .075, .020)
    z = .0805
    testo("FORNELLO", ANTON, .075, -.165, z, 1.36, nero, "rilievo", .270, .03, ancora="d")
    testo("ACCESO", ANTON, .165, -.165, z, 1.10, rosso, "rilievo", .270, .03, ancora="s")
    sotto("carne · fornello", 0, -.430, z, 1.00, nero, alt=.090)
    for x, g in ((-1.26, 90), (-.98, 90), (.98, 90), (1.26, 90)):
        forma(disco(x, -.425, .072), nero, z - .001, .020, .008)
        pezzo(sposta(gira([rett(.110, .018, .004)], g - 40), x, -.425), vernice((1, 1, 1), 0), z + .0355)


@insegna("soleto_benesserino")
def f():
    """I sassi in equilibrio, come nei centri benessere."""
    scena(tela=(3.2, 1.46))
    r = random.Random(3)
    sassi = [materiale(tinta(a), 0, .50, tinta(b), (13, 13, 13), .05, .10) for a, b in (("#5b6368", "#495156"), ("#8d8a82", "#7a776f"), ("#666f70", "#555e60"), ("#a39d92", "#8f897e"))]
    crema, verde, foglia = vernice(tinta("#fbf6e8", 1.12), 0), materiale(tinta("#7fae3e"), 0, .35, tinta("#6a9a30"), (2, 9, 2), .03, lucido=.3), materiale(tinta("#4f9238"), 0, .4, tinta("#417e2c"), (4, 4, 4), .02, lucido=.2)
    for k, (cx, y0, y1, w, s) in enumerate(((0, -.545, .020, 1.44, .05), (.06, .010, .280, .92, -.04), (-.07, .270, .490, .56, .05), (.03, .480, .640, .28, 0))):
        m, h = (y0 + y1) / 2, (y1 - y0) / 2
        giro = [(cx + w * math.copysign(abs(math.cos(a))**.72, math.cos(a)), m + h * math.copysign(abs(math.sin(a))**.80, math.sin(a)) + s * h * math.cos(a) * 1.5) for a in (2 * math.pi * j / 60 for j in range(60))]
        forma(margine([giro], -.006, .02), sassi[k], .006 * k, .040, (.065, .050, .042, .032)[k])
    z = .1705
    testo("Benesserino", PACIFICO, 0, -.195, z, 2.06, crema, "rilievo", .345, grasso=.002)
    sotto("bellezza · benessere", 0, -.440, z, 1.42, vernice(tinta("#d8e8c0", 1.1), 0), alt=.085)
    for x0, dx, alt_ in ((-1.24, .05, .66), (-1.40, -.04, .46)):                                # il bambù
        n = 5 if alt_ > .5 else 4
        y0, passo = -.06, (alt_ + .06) / n
        for k in range(n):
            a = [(x0 + dx * k / n - .032, y0 + passo * k + .006), (x0 + dx * k / n + .032, y0 + passo * k + .006), (x0 + dx * (k + 1) / n + .032, y0 + passo * (k + 1) - .006), (x0 + dx * (k + 1) / n - .032, y0 + passo * (k + 1) - .006)]
            forma(margine([a], 0, .006), verde, -.030, .020, .016)
    for x, y, g, q in ((-1.20, .40, 28, .30), (-1.21, .27, -12, .26), (-1.44, .30, 152, .15), (-1.20, .60, 12, .24), (-1.43, .44, 60, .22)):
        forma(sposta(gira([curva([(0, 0), (q * .35, .040), (q, 0), (q * .35, -.034)])], g), x, y), foglia, .020 + .003 * (x < -1.3) + abs(g) * .00005, .006, .005)
    bianco, giallo = materiale(tinta("#ffffff", 1.1), 0, .5, tinta("#ffeec4"), (6, 6, 6), 0), vernice(tinta("#f7c02e"), 0)
    for x, y, q, g in ((.74, .235, .155, 10), (1.03, .110, .125, 40)):                         # il frangipane
        for k in range(5):
            forma(sposta(gira([curva([(0, 0), (.052 * q / .15, .050 * q / .15), (.060 * q / .15, .120 * q / .15), (.012, q), (-.045 * q / .15, .110 * q / .15), (-.030 * q / .15, .040 * q / .15)])], 72 * k + g), x, y), bianco, .172 + .003 * (4 if k == 4 else k % 2), .006, .005)
        forma(disco(x, y, q * .20), giallo, .190, .003, .003)


@insegna("soleto_biuti_point")
def f():
    """Il rossetto, coricato, con la sua strisciata."""
    scena(tela=(3.2, 1.2))
    nero, oro, crema = materiale((.026, .024, .030), 0, .16, sporco=.03, lucido=1), materiale(tinta("#e8b24a"), .6, .18, tinta("#d29a30"), (4, 4, 4), .02), vernice(tinta("#ffe8c0", 1.14), 0)
    rosso, chiaro, cupo = materiale(tinta("#d3143c"), 0, .16, tinta("#c00f34"), (2, 2, 2), 0, lucido=1), vernice(tinta("#ff7a92"), 0), materiale(tinta("#a80d2c"), 0, .2, sporco=0, lucido=.8)
    y0 = .150
    r = random.Random(12)
    tratto = lambda x0, x1, y, h, k0: margine([[(x0 + (x1 - x0) * k / 40, y + h * (1 - (2 * k / 40 - 1)**8)**.5 + .006 * math.sin(k * .8 + k0)) for k in range(41)]
                                               + [(x1 - (x1 - x0) * k / 40, y - h * (1 - (2 * k / 40 - 1)**8)**.5 + .006 * math.sin(k * .6 + k0)) for k in range(1, 40)]], 0, .008)
    for k, (x0, x1, y, h) in enumerate(((-1.30, 1.22, -.408, .080), (-1.42, 1.46, -.352, .030), (-1.38, 1.36, -.462, .030), (-1.20, 1.52, -.410, .020))):
        forma(tratto(x0, x1, y, h, k), rosso, .0012 * k, .005, .006)
    pezzo(striscia([(-1.30 + .10 * k, -.340 + .004 * math.sin(k)) for k in range(26)], .010), chiaro, .0215)
    sotto("cosmesi · profumi", -.04, -.412, .0225, 1.40, crema, alt=.098)
    punta = margine([[(.70, y0 - .205), (.70, y0 + .205), (1.16, y0 + .205), (1.38, y0 + .165), (1.505, y0 + .040), (1.500, y0 - .040), (1.10, y0 - .205)]], 0, .045)
    forma(punta, rosso, .015, .060, .050)
    forma(margine([[(1.10, y0 - .200), (1.500, y0 - .040), (1.480, y0 + .065), (1.36, y0 + .115), (1.02, y0 - .120)]], -.012, .04), cupo, .170, .003, .002)
    pezzo([[(p + .92, q + y0 + .125) for p, q in rett(.30, .026, .012)]], chiaro, .1755)
    forma([rett(.340, .470, .012)], oro, .010, .070, .040, .560, y0)
    tubi([[(x, y0 - .215), (x, y0 + .215)] for x in (.480, .515, .605, .640)], materiale(tinta("#a8741c"), .4, .3, sporco=0), .168, .006)
    forma([rett(1.900, .580, .030)], nero, 0, .080, .045, -.560, y0)
    z = .1705
    pezzo([[(p - .56, q + y0 + .225) for p, q in rett(1.74, .020, .009)]], vernice(tinta("#6c6878"), 0), z)
    for x in (-1.455, .335):
        pezzo([rett(.030, .560, .004)], oro, z, "rilievo", x=x, y=y0)
    testo("BIUTI POINT", JOSEFINO, -.560, y0 - .010, z, 1.60, oro, "rilievo", .255, .05, grasso=.004)


@insegna("otranto_la_campusa")
def f():
    """La cassa di bordo stampigliata, piena di provviste."""
    scena(tela=(3.2, 1.46))
    r = random.Random(21)
    assi, listelli = legno(tinta("#d3a566"), tinta("#a97a40"), .22), legno(tinta("#bd8c4e"), tinta("#93662f"), .22)
    nero, chiodo, paglia = vernice(tinta("#33241a"), .22), ferro((.10, .095, .09)), [vernice(tinta(c), 0) for c in ("#e8c860", "#d8b048", "#f2d878")]
    for k in range(3):                                                                         # la paglia
        fili = []
        for _ in range(55):
            x, a, l = r.uniform(-1.25, 1.25), r.uniform(35, 145), r.uniform(.10, .22)
            fili.append([(x, .235), (x + l * .5 * math.cos(math.radians(a)) + r.uniform(-.02, .02), .235 + l * .5), (x + l * math.cos(math.radians(a)), .235 + l * math.sin(math.radians(a)))])
        tubi(fili, paglia[k], .030 + .012 * k, .008)

    def bottiglia(x, g, vetro, capsula, etichetta, z):
        meta = tonda([(.0, .560), (.040, .558), (.044, .440), (.060, .380), (.112, .300), (.118, .10), (.118, -.10)])
        forma(sposta(gira([meta], g), x, .080), materiale(tinta(vetro), 0, .06, sporco=0, lucido=1), z, .020, .035)
        forma(sposta(gira([[(-.046, .450), (.046, .450), (.046, .572), (-.046, .572)]], g), x, .080), vernice(tinta(capsula), 0), z + .040, .024, .016)
        pezzo(sposta(gira([[(-.095, .100), (.095, .100), (.095, .275), (-.095, .275)]], g), x, .080), vernice(tinta(etichetta), 0), z + .0905)
    bottiglia(-.92, 9, "#1f5a34", "#b8242c", "#f3e8c8", -.050)
    bottiglia(-.62, -5, "#5a1624", "#d8a23a", "#f7f0dc", -.040)
    forma(sposta(gira([curva([(-.33, .0), (-.28, .072), (0, .092), (.28, .072), (.33, 0), (.28, -.072), (0, -.092), (-.28, -.072)])], 62), .10, .365), materiale(tinta("#d9964a"), 0, .7, tinta("#b8702c"), (7, 7, 7), .04, .3), -.040, .030, .040)      # il pane
    for k in range(4):
        pezzo(sposta(gira(striscia([(-.050 + .025 * j, -.03 + .02 * j) for j in range(5)], .022), 62), .035 + .052 * k, .270 + .100 * k), vernice(tinta("#f0d09a"), 0), .0705)
    forma(sposta(gira([rett(.62, .150, .07)], -58), .56, .345), materiale(tinta("#8a2a2a"), 0, .5, tinta("#b86a60"), (22, 22, 22), .02, .1), -.030, .030, .035)      # il salame
    tubi([[(.56 + .30 * math.cos(math.radians(122)), .345 + .30 * math.sin(math.radians(122))), (.375, .670)]], vernice(tinta("#f0e2c0"), 0), .030, .010)
    giallo = materiale(tinta("#f0c44c"), 0, .45, tinta("#e2b038"), (4, 4, 4), .02, lucido=.2)
    forma(margine([[(.78, .16), (1.22, .16), (1.22, .47), (.78, .33)]], 0, .015), giallo, -.020, .050, .015)     # il formaggio
    pezzo(disco(.92, .285, .030) + disco(1.09, .350, .038) + disco(1.13, .262, .022), vernice(tinta("#b8862a"), 0), .0605)
    for i in range(4):
        w = 2.80 + r.uniform(-.02, .02)
        forma([rett(w, .180, .006)], assi, .100 + .003 * (i % 2), .026, .006, 0, .145 - .192 * i)
    for x in (-1.30, 1.30):
        forma([rett(.150, .790, .008)], listelli, .140, .024, .006, x, -.140)
        lampadine([(x + d, .145 - .192 * i) for i in range(4) for d in (-.035, .035)], chiodo, .177, .012)
        tubi([curva([(x + math.copysign(.075, x), .02), (x + math.copysign(.205, x), -.02), (x + math.copysign(.215, x), -.14), (x + math.copysign(.205, x), -.26), (x + math.copysign(.075, x), -.30)], False)], vernice(tinta("#cdb27a"), .1), .150, .022)
    z = .1415
    for c, x, h, m in in_fila("LA CAMBUSA", ARCHIVO, 2.20, .270, .038):                        # lettere da stampino, coi ponticelli
        if c != " ":
            a = lettere(testo=c, font=ARCHIVO, larg=1., alt=h, spazio=0, peso=None, tondo=.0015, allarga=.001)
            ponte = [rett(.020, 1, .002)] if c in "CBUSA" else [[(p, q + .02) for p, q in rett(1, .020, .002)]]
            pezzo(sposta(margine(a, 0, .001, meno=ponte), x, -.030), nero, z)
    sotto("caffè · aperitivi", 0, -.330, z, 1.18, nero, alt=.105)
    for x in (-1.02, -.86, .86, 1.02):                                                         # alto!
        pezzo([[(x - .022, -.420), (x + .022, -.420), (x + .022, -.325), (x + .060, -.325), (x, -.250), (x - .060, -.325), (x - .022, -.325)]], nero, z)


@insegna("portocesareo_classicone")
def f():
    """Il disco in vinile che esce dalla copertina."""
    scena(tela=(3.2, 1.46))
    vinile, solco, lucido_ = materiale((.022, .022, .025), 0, .22, sporco=.02, lucido=.6), materiale((.075, .075, .082), 0, .3, sporco=0), materiale((.20, .20, .22), 0, .3, sporco=0)
    cartone, dorso, rosso, blu, crema = materiale(tinta("#f3e4bc"), 0, .6, tinta("#e9d6a4"), (2, 2, 2), .12), vernice(tinta("#d8c490"), .1), vernice(tinta("#d23c22"), .06), vernice(tinta("#1d3557"), .04), vernice(tinta("#fff6de", 1.12), 0)
    cx, cy, q = .855, .080, .605
    forma([cerchio(cx, cy, q, n=80)[:-1]], vinile, 0, .010, .006)
    z = .0225
    for r_, m in ((.575, solco), (.545, solco), (.515, solco), (.485, lucido_), (.455, solco), (.425, solco), (.395, solco), (.365, lucido_), (.335, solco), (.305, solco), (.275, solco)):
        tubi([[(cx + r_ * math.cos(math.pi * k / 40), cy + r_ * math.sin(math.pi * k / 40)) for k in range(80)] + [(cx + r_, cy)]], m, z - .001, .0045)
    for a in (38, 218):                                                                        # il riflesso a clessidra
        pezzo([[(cx + .235 * math.cos(math.radians(a - 7)), cy + .235 * math.sin(math.radians(a - 7))), (cx + .590 * math.cos(math.radians(a - 9)), cy + .590 * math.sin(math.radians(a - 9))), (cx + .592 * math.cos(math.radians(a)), cy + .592 * math.sin(math.radians(a))), (cx + .590 * math.cos(math.radians(a + 9)), cy + .590 * math.sin(math.radians(a + 9))), (cx + .235 * math.cos(math.radians(a + 7)), cy + .235 * math.sin(math.radians(a + 7)))]], lucido_, z + .0005)
    forma([cerchio(cx, cy, .205, n=40)[:-1]], rosso, z + .001, .002, .001)
    pezzo([[(cx - .205 * math.cos(math.radians(a)), cy - .205 * math.sin(math.radians(a))) for a in range(8, 173, 6)]], crema, z + .0055)
    testo("LATO B", OSWALD, cx + .020, cy + .100, z + .0058, .20, crema, alt=.058, peso=700)
    testo("33 GIRI", OSWALD, cx + .020, cy - .110, z + .0078, .20, blu, alt=.055, peso=700)
    pezzo(disco(cx, cy, .022), vernice((.7, .7, .7), 0), z + .0078)
    forma([rett(2.24, 1.235, .012)], dorso, .030, .012, .003, -.425, cy)
    forma([rett(2.215, 1.235, .012)], cartone, .040, .012, .004, -.412 - .01, cy)
    zc = .0605
    x0 = -.425
    fasce = [("#d23c22", .400), ("#ee8a2a", .335), ("#f3c13c", .270), ("#2b8a84", .205)]       # mezzo sole a strisce, dietro al panino
    for k, (c, r_) in enumerate(fasce):
        pezzo([[(x0 + r_ * 1.9 * math.cos(math.radians(a)), .165 + r_ * math.sin(math.radians(a))) for a in range(0, 181, 5)]], vernice(tinta(c), .04), zc + .0004 * k)
    zb = zc + .003
    pane, pane2, carne, lattuga, giallo = materiale(tinta("#d98c3c"), 0, .4, tinta("#c87728"), (4, 4, 4), 0, lucido=.3), materiale(tinta("#c87a30"), 0, .5, sporco=0), vernice(tinta("#5a2a16"), 0), vernice(tinta("#5fa53a"), 0), vernice(tinta("#f6c22e"), 0)
    forma([rett(.560, .060, .025)], pane2, zb, .010, .008, x0, .205)
    forma([rett(.600, .044, .02)], carne, zb + .004, .012, .008, x0, .250)
    forma(margine([[(x0 - .29, .290), (x0 + .29, .290), (x0 + .29, .268), (x0 + .20, .262), (x0 + .13, .222), (x0 + .06, .262), (x0 - .29, .268)]], 0, .004), giallo, zb + .020, .004, .002)
    pezzo(striscia([(x0 - .31 + .62 * k / 30, .292 + .012 * math.sin(k * 1.5)) for k in range(31)], .044), lattuga, zb + .033)
    forma([curva([(x0 - .29, .310), (x0 - .25, .395), (x0 - .12, .450), (x0 + .12, .450), (x0 + .25, .395), (x0 + .29, .310), (x0, .300)])], pane, zb + .012, .016, .014)
    pezzo([a for dx, dy in ((-.15, .395), (-.06, .420), (.05, .415), (.14, .392), (-.01, .380), (-.20, .352), (.20, .350), (.09, .370), (-.10, .365)) for a in sposta(gira(disco(0, 0, .013, .008), dx * 200), x0 + dx, dy)], crema, zb + .0565)
    pezzo([rett(2.215, .345, .002)], blu, zc + .002, x=x0 + .003, y=-.010)
    testo("CLASSICONE", ANTON, x0, -.010, zc + .0035, 1.98, crema, "rilievo", .275, .045)
    sotto("panini · patatine", x0, -.290, zc, 1.36, rosso, alt=.105)
    pezzo([[(p + x0, q - .415) for p, q in rett(1.90, .010, .002)]], blu, zc)
    testo("STEREO", OSWALD, -1.36, .600, zc, .28, blu, alt=.060, spazio=.10, peso=700)
    testo("I GRANDI SUCCESSI", OSWALD, x0, -.470, zc, 1.2, blu, alt=.052, spazio=.18, peso=600)


@insegna("portocesareo_roofdop")
def f():
    """Le lettere in piedi sul tetto, con l'antenna e il gatto."""
    scena(tela=(3.2, 1.46))
    r = random.Random(17)
    coppi = [materiale(tinta(c), 0, .75, tinta(d), (6, 6, 6), .16, .25) for c, d in (("#c96a3c", "#b05428"), ("#d98552", "#c26c3c"), ("#b8592e", "#a04a22"))]
    blu, crema, nero, ferro_ = materiale(tinta("#173a5e"), 0, .3, tinta("#122f4e"), (3, 3, 3), .10, lucido=.4), vernice(tinta("#fff2d6", 1.14), .02), materiale((.022, .020, .024), 0, .6, sporco=0), materiale((.42, .43, .45), .8, .35, sporco=.1)
    for riga in range(3):                                                                      # tre file di coppi, quella sopra copre quella sotto
        y, mezza = -.455 + .150 * riga, 1.52 - .075 * riga
        n = 21 - riga
        for k in range(n):
            x = -mezza + 2 * mezza * (k + .5) / n
            forma([[(p + x, q + y) for p, q in rett(2 * mezza / n - .034, .185, .045)]], r.choice(coppi), .030 * riga + .002 * (k % 2), .020, .015)
    for k in range(13):                                                                       # il colmo
        forma([rett(.176, .078, .036)], coppi[k % 3], .110 + .003 * (k % 2), .020, .018, -1.284 + .214 * k, -.045)
    testo("ROOFTOP", TITAN, -.055, .175, .030, 2.14, blu, "scatola", .375, .045, contorno=None)
    tubi([[(-1.33, -.02), (-1.33, .640)]], ferro_, .040, .015)                                 # l'antenna
    for y, l in ((.610, .100), (.540, .125), (.470, .150)):
        tubi([[(-1.33 - l, y), (-1.33 + l, y)]], ferro_, .056, .009)
    tubi([[(-1.33, .400), (-1.20, .400)], [(-1.20, .330), (-1.20, .470)]], ferro_, .056, .009)
    gx, gy = 1.265, -.020                                                                      # il gatto
    forma([curva([(gx - .045, gy + .330), (gx - .120, gy + .180), (gx - .145, gy + .060), (gx - .125, gy + .0), (gx + .125, gy + .0), (gx + .150, gy + .070), (gx + .125, gy + .190), (gx + .045, gy + .330)])], nero, .100, .025, .025)
    forma(disco(gx, gy + .390, .108, .094), nero, .130, .025, .025)
    for s in (-1, 1):
        forma(margine([[(gx + s * .100, gy + .420), (gx + s * .096, gy + .545), (gx + s * .022, gy + .470)]], 0, .006), nero, .140, .012, .006)
    pezzo(disco(gx - .044, gy + .395, .026, .019) + disco(gx + .044, gy + .395, .026, .019), materiale(tinta("#f8d436"), 0, .3, sporco=0, acceso=.5), .2055)
    pezzo(disco(gx - .044, gy + .395, .007, .017) + disco(gx + .044, gy + .395, .007, .017), nero, .2075)
    pezzo([[(gx - .013, gy + .362), (gx + .013, gy + .362), (gx, gy + .346)]], vernice(tinta("#e88a8a"), 0), .2055)
    tubi([curva([(gx + .09, gy + .025), (gx + .150, gy - .08), (gx + .100, gy - .200), (gx + .130, gy - .310), (gx + .200, gy - .330)], False)], nero, .160, .026, fine=.6)
    forma([rett(1.60, .175, .085)], crema, .110, .022, .007, -.08, -.330)
    sotto("cucina salentina", -.08, -.330, .1465, 1.36, blu, alt=.100)


@insegna("aradeo_fisc_market")
def f():
    """La boccia dei pesci: uno è scappato."""
    scena(tela=(3.2, 1.46))
    r = random.Random(14)
    vetro, acqua, riflesso = materiale(tinta("#d6eef4", 1.05), 0, .06, tinta("#c4e4ee"), (2, 2, 2), .02, lucido=1), materiale(tinta("#2b9cc4"), 0, .12, tinta("#1f86b0"), (1.5, 1.5, 1.5), .02, lucido=.8), vernice((1, 1, 1), 0)
    boccia = tonda([(0, .505), (.60, .500), (.98, .490), (1.02, .450), (1.00, .405), (1.28, .290), (1.47, .060), (1.42, -.220), (1.14, -.450), (.60, -.525), (0, -.535)])
    forma([boccia], vetro, 0, .030, .030)
    tubi([[(-.98, .478), (.98, .478)]], vetro, .070, .030)
    su = [(-2 + .05 * k, .350 + .012 * math.sin(k * .9)) for k in range(81)]
    dentro_ = margine([boccia], -.062, .01, meno=[su + [(2, 2), (-2, 2)]])
    forma(dentro_, acqua, .0905, .002, .001)
    z = .0950
    ghiaia = margine([boccia], -.066, .004, meno=[[(-2 + .1 * k, -.385 + .018 * math.sin(k * 1.3)) for k in range(41)] + [(2, 2), (-2, 2)]])
    forma(ghiaia, vernice(tinta("#e8d09a"), .02), z, .003, .002)
    for k in range(46):
        x = r.uniform(-1.02, 1.02)
        forma(disco(x, r.uniform(-.455, -.405) + .035 * abs(x)**3, .026, .019), vernice(tinta(r.choice(("#f2e2ba", "#d8a860", "#e87a5a", "#b89a6a", "#ffffff"))), 0), z + .006 + .0003 * k, .003, .004)
    for x, n, h, c in ((-1.18, 3, .42, "#2f8a4a"), (1.16, 3, .46, "#2f8a4a"), (-1.02, 2, .25, "#56b04e"), (1.00, 2, .27, "#56b04e")):     # le alghe
        tubi([curva([(x + .035 * j, -.36), (x + .035 * j + .030, -.36 + h * .33), (x + .035 * j - .022, -.36 + h * .66), (x + .035 * j + .020, -.36 + h * (1 - .12 * j))], False) for j in range(n)], vernice(tinta(c), 0), z + .010, .015, fine=.4)
    blu, bianco = vernice(tinta("#0e3558"), 0), vernice(tinta("#ffffff", 1.12), 0)
    testo("FISC MARKET", TITAN, 0, .045, z + .001, 1.98, bianco, "rilievo", .270, .03, contorno=(blu, .022))
    sotto("pesce fresco", 0, -.200, z + .001, .98, bianco, alt=.105)
    arancio, giallo, rosa = (materiale(tinta(c), 0, .3, sporco=0, lucido=.6) for c in ("#f47a1f", "#f8c62c", "#ec5a86"))
    pesciolino(-.70, .268, .27, 4, arancio, z + .002, bianco)
    pesciolino(.52, .268, .25, -4, rosa, z + .002, None, True)
    pesciolino(-.80, -.215, .29, -5, giallo, z + .002, bianco)
    pesciolino(.80, -.225, .28, 6, arancio, z + .002, bianco, True)
    tubi([[(x + q * math.cos(math.pi * k / 10), y + q * math.sin(math.pi * k / 10)) for k in range(20)] + [(x + q, y)] for x, y, q in ((-.40, .270, .018), (-.33, .305, .012), (.20, .285, .016), (-.52, -.165, .017), (-.47, -.115, .011), (.52, -.165, .015))], bianco, z + .006, .005)
    pezzo(striscia([(-1.375 + .052 * math.sin(k * .22), -.02 + .030 * k) for k in range(10)], .036), riflesso, .0935)
    pesciolino(.10, .625, .34, 24, materiale(tinta("#f0452e"), 0, .3, sporco=0, lucido=.6), .100, bianco)       # quello che scappa
    goccia = lambda x, y, q: forma([curva([(x, y + q * 1.5), (x + q * .8, y), (x, y - q * .8), (x - q * .8, y)])], acqua, .100, .006, .006)
    for x, y, q in ((-.12, .555, .020), (-.17, .610, .015), (-.06, .650, .013), (.05, .530, .013)):
        goccia(x, y, q)


@insegna("gallipoli_seno_del_cannedo")
def f():
    """L'airone bianco fra le canne."""
    scena(tela=(3.2, 1.46))
    r = random.Random(9)
    canne = [materiale(tinta(c), 0, .6, sporco=.05) for c in ("#8fa84a", "#a9b85c", "#72923c")]
    foglie, spiga, acqua = [vernice(tinta(c), .02) for c in ("#6f9438", "#86a848")], materiale(tinta("#6a3a1a"), 0, .9, tinta("#54290f"), (20, 20, 20), .02, .4), materiale(tinta("#3f9aa8"), 0, .10, tinta("#2f8494"), (2, 5, 2), .02, lucido=.9)
    bianco, ombra, becco, nero = materiale(tinta("#fdfcf6", 1.1), 0, .6, tinta("#eeeade"), (4, 4, 4), .02), vernice(tinta("#c9ced0"), 0), materiale(tinta("#f0a020"), 0, .3, sporco=0), vernice((.03, .03, .03), 0)
    fili = [[], [], []]
    for k in range(27):                                                                        # le canne
        x = -1.46 + 2.92 * k / 26 + r.uniform(-.03, .03)
        alto_ = r.uniform(.36, .66) * (.62 if .72 < x < 1.32 else 1)
        dx = r.uniform(-.07, .07)
        linea = curva([(x, -.50), (x + dx * .3, 0), (x + dx, alto_)], False)
        fili[k % 3].append(linea)
        if k % 3 == 1 and not .70 < x < 1.34:
            g = math.degrees(math.atan2(linea[-1][1] - linea[-3][1], linea[-1][0] - linea[-3][0]))
            forma(sposta(gira([rett(.185, .062, .030)], g), x + dx, alto_ - .070), spiga, .010 + .002 * (k % 2), .014, .018)
        for s in range(2):
            y, verso, q = r.uniform(-.1, alto_ - .15), r.choice((-1, 1)), r.uniform(.20, .32)
            xm = min(1.50, max(-1.50, x + verso * q * .8))
            forma(margine(striscia(curva([(x + dx * .3, y), (x + (xm - x) * .4, y + q * .55), (xm, y + q * .50)], False), .030), 0, .001), foglie[k % 2], -.020 + .0015 * k, .002, .001)
    for m, l in zip(canne, fili):
        tubi(l, m, 0, .017, fine=.6)
    onda = lambda x: -.440 + .014 * math.sin(x * 14)
    forma(margine([[(-1.54 + 3.08 * k / 80, onda(-1.54 + 3.08 * k / 80)) for k in range(81)] + [(1.50, -.555), (-1.50, -.555)]], 0, .01), acqua, .020, .030, .010)
    chiaro = vernice(tinta("#c8eef2"), 0)
    for x, w in ((-1.15, .30), (1.02, .44), (1.36, .16), (-.2, .3), (.42, .26)):
        pezzo(striscia([(x - w / 2 + w * k / 8, -.495 + .006 * math.sin(k)) for k in range(9)], .014), chiaro, .0705)
    forma(margine([[(-1.52, .185), (-.9, .200), (.10, .190), (.66, .205), (.70, .06), (.66, -.330), (0, -.318), (-.8, -.332), (-1.50, -.318), (-1.535, -.05)]], 0, .012), legno(tinta("#e4cfa4"), tinta("#c3a672"), .22), .040, .034, .009)      # la tavola
    zt = .0925
    scura = vernice(tinta("#23443a"), .02)
    testo("Seno del Canneto", KAUSHAN, -.425, .000, zt, 2.00, scura, "rilievo", .300, grasso=.004)
    sotto("cucina salentina", -.425, -.225, zt, 1.34, scura, alt=.098)
    lampadine([(-1.455, .13), (.60, .14), (-1.445, -.265), (.60, -.275)], ferro((.12, .12, .12)), zt, .016)
    tubi([[(1.10, -.06), (1.085, -.27), (1.10, -.490)], [(1.20, -.06), (1.215, -.26), (1.195, -.500)]], nero, .070, .014)
    lampadine([(1.085, -.27), (1.215, -.26)], nero, .070, .020)
    corpo = curva([(.925, .200), (.955, .060), (1.060, -.060), (1.220, -.110), (1.400, -.135), (1.540, -.200), (1.480, -.060), (1.370, .070), (1.200, .180), (1.060, .260)])
    forma(margine([corpo], 0, .004), bianco, .070, .040, .035)
    for k in range(3):                                                                        # le penne dell'ala
        pezzo(striscia(curva([(1.090 + .03 * k, .120 - .055 * k), (1.250 + .02 * k, .030 - .045 * k), (1.430 - .02 * k, -.085 - .015 * k)], False), .012), ombra, .1805)
    tubi([curva([(1.030, .170), (.930, .270), (.960, .390), (1.075, .470), (1.090, .575), (1.000, .632)], False)], bianco, .120, .052, fine=.62)
    forma([curva([(1.070, .640), (1.000, .672), (.915, .655), (.880, .620), (.930, .592), (1.020, .588)])], bianco, .110, .020, .018)
    forma(margine([[(.900, .642), (.905, .602), (.640, .556), (.612, .560), (.625, .570)]], 0, .005), becco, .120, .014, .003)
    lampadine([(.952, .634)], nero, .164, .011)
    tubi([curva([(1.050, .645), (1.150, .625), (1.230, .560)], False), curva([(1.050, .635), (1.140, .600), (1.200, .530)], False)], bianco, .120, .010, fine=.3)


disegna_tutte()
