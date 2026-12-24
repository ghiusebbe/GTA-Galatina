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

ROSSO, BLU, GIALLO = tinta("#c4281e"), tinta("#1d3f94"), tinta("#f2c230")


def onde(x0, x1, y, mat, z, alta=.014, largo=.020, passo=.055):
    n = int((x1 - x0) / passo * 2)
    pezzo(striscia([(x0 + (x1 - x0) * t / n, y + alta * math.sin(t * math.pi / 2)) for t in range(n + 1)], largo), mat, z)


def greca(mat, z, n=15, a=.062, y=.400):
    """La greca, in alto e in basso."""
    for s in (-1, 1):
        p = []
        for i in range(n):
            x = (i - n / 2) * a * 3
            p += [(x, 0), (x, a), (x + a * 2, a), (x + a * 2, a * .4), (x + a, a * .4), (x + a, 0)]
        tubi([[(q, s * (y - r * .8)) for q, r in p]], mat, z - .001, .0065)


def curva(punti, chiusa=True, n=8):
    """Linea morbida che passa per tutti i punti dati: per disegnare a mano scarpe, pesci, rami."""
    p, out = list(punti), []
    m = len(p)
    for i in range(m if chiusa else m - 1):
        a, b, c, d = (p[(i + k) % m] if chiusa else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in (j / n for j in range(n)):
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t**2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t**3) for q in (0, 1)))
    return out if chiusa else out + [p[-1]]


def fiore(x, y, r, petali, cuore, z, n=9, giro=0.):
    """Un fiore visto di fronte: n petali e il bottone."""
    for i in range(n):
        forma(gira([cerchio(0, r * .60, r * 1.9 / n, r * .42, 20)[:-1]], 360 * i / n + giro), petali, z + .0012 * (i % 3), .006, .005, x, y)
    forma(disco(x, y, r * .34), cuore, z + .008, .008, .008)


def una_a_una(parole, font, x, y, z, passo, mat, stile="rilievo", alt=.2, larg=.17, gradi=(0,)):
    """Lettere messe una per una: mat, alt e gradi possono cambiare da una all'altra (liste, girano in tondo)."""
    for i, c in enumerate(parole):
        if c != " ":
            al = alt(i) if callable(alt) else alt
            a = lettere(testo=c, font=font, larg=larg, alt=al, spazio=0, peso=None, tondo=.0015, allarga=0.)
            pezzo(gira(a, gradi[i % len(gradi)]), mat[i % len(mat)] if isinstance(mat, list) else mat, z, stile, x + i * passo, y)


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
    """Caratteri da stampa di legno. Uno è montato a testa in giù: il refuso."""
    scena()
    z = tavola((.13, .055, .028), (.05, .020, .010), 3.05, .94, 2, 0, .2)
    chiaro, nero, matita = materiale(tinta("#c99a5c"), 0, .5, tinta("#a4743a"), (2, 26, 6), .25, .4), vernice((.03, .025, .022), .02), vernice(tinta("#d8291c"), .05)
    r, nome, passo = random.Random(5), "IL REFUSO", .315
    for i, c in enumerate(nome):
        if c == " ":
            continue
        x, y, g = (i - (len(nome) - 1) / 2) * passo, .085 + r.uniform(-.015, .015), r.uniform(-3, 3)
        forma(gira([rett(.285, .50, .012)], g), chiaro, z, .030, .005, x, y)
        a = lettere(testo=c, font=ALFA if i % 3 else ABRIL, larg=.225, alt=.36, spazio=0, peso=None, tondo=.0008, allarga=.001)
        pezzo(gira(a, g + (180 if c == "F" else 0)), nero, z + .0405, "dipinta", x, y)
        if c == "F":                                                              # il segno del correttore
            pezzo(striscia([(x + .185 * math.cos(math.radians(a)), y + .285 * math.sin(math.radians(a))) for a in range(60, 446, 8)], .022), matita, z + .0425)
    sotto("cucina salentina", 0, -.335, z, 1.15, vernice(CREMA), alt=.10)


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
    testo("Canne al Vento", PACIFICO, 0, .040, z, 2.28, vernice(tinta("#7a2418"), .06), "rilievo", .46, contorno=(crema, .026), piega=vento, grasso=.003)
    forma([[(p, q - .375) for p, q in rett(1.86, .185, .02)]], legno(tinta("#7c5230"), tinta("#4f3019"), .2), .070, .014, .005)
    sotto("caffè · cornetti · pasticciotti", 0, -.377, .0955, 1.62, crema, alt=.095)


@insegna("gallipoli_la_penisora")
def f():
    """La carta nautica: al posto dell'Italia c'è solo il tratteggio."""
    scena(tela=(3.2, 1.46))
    r = random.Random(21)
    frastaglia = lambda a, b, n: [(a[0] + (b[0] - a[0]) * t / n + r.uniform(-.012, .012), a[1] + (b[1] - a[1]) * t / n + r.uniform(-.012, .012)) for t in range(n)]
    A, B, C, D = (-1.50, -.52), (1.50, -.50), (1.52, .66), (-1.51, .68)
    foglio = frastaglia(A, B, 50) + frastaglia(B, C, 22) + frastaglia(C, D, 50) + frastaglia(D, A, 22)
    forma([foglio], materiale(tinta("#ecd6a0"), 0, .85, tinta("#d2b070"), (1.8, 1.8, 1.8), .42, .25), 0, .010, .004)
    z, inch = .0185, vernice(tinta("#4a2a16"), .06)
    pezzo(telaio(2.84, 1.02, .01, .006)[:1] + telaio(2.84, 1.02, .01, .006)[1:], inch, z, y=.08)
    # l'Italia, da longitudine e latitudine
    coste = ((7.6, 43.8), (8.9, 44.4), (9.8, 44.1), (10.3, 43.5), (10.5, 42.95), (11.1, 42.4), (11.8, 42.1), (12.3, 41.75), (13., 41.23), (13.6, 41.2), (14.2, 40.8), (14.35, 40.57), (14.75, 40.65), (15.28, 40.03),
             (15.65, 40.05), (16., 39.35), (15.85, 38.68), (15.65, 38.2), (15.8, 37.92), (16.05, 37.93), (16.55, 38.65), (17.15, 39.05), (17.15, 39.4), (16.5, 39.7), (16.85, 40.35), (17.2, 40.45), (17.98, 40.05),
             (18.36, 39.8), (18.5, 40.15), (18., 40.65), (16.87, 41.13), (16.3, 41.32), (15.9, 41.6), (16.18, 41.88), (15.9, 41.93), (15., 42.), (14.2, 42.47), (13.5, 43.62), (12.57, 44.07), (12.3, 44.5), (12.5, 45.),
             (12.3, 45.4), (13.75, 45.65), (13.6, 46.5), (11.5, 47.), (10.4, 46.5), (9., 45.85), (8.4, 46.4), (7.85, 45.95), (6.9, 45.85), (6.65, 45.1), (7.05, 44.65), (7.6, 44.15))
    dove = lambda x, y: ((x - 12.6) * .737 * .103 - .92, (y - 42.45) * .103 + .08)
    terra = curva([dove(*q) for q in coste], n=4)
    pezzo(margine([terra], .055, .02) + margine([terra], .012, .01), vernice(tinta("#b9d6cd"), .12), z)
    punti = lungo(margine([terra], 0, .006)[0], .022)
    tubi([[punti[k], punti[k + 1]] for k in range(0, len(punti) - 1, 2)], inch, z + .002, .0075)
    testo("?", ABRIL, *dove(10.2, 45.3), z + .003, .15, vernice(tinta("#a3281c"), .05), alt=.165)
    for a in range(8):                                                                    # la rosa dei venti
        l = .15 if a % 2 == 0 else .095
        t = math.radians(45 * a)
        p = [(1.18 + l * math.cos(t), .37 + l * math.sin(t)), (1.18 + .030 * math.cos(t + .8), .37 + .030 * math.sin(t + .8)), (1.18, .37), (1.18 + .030 * math.cos(t - .8), .37 + .030 * math.sin(t - .8))]
        pezzo([p], vernice(tinta("#a3281c"), .05) if a % 2 == 0 else inch, z + .0004 * a)
    rotta = [(-.42 + .035 * k, -.33 - .045 * math.sin(k / 9)) for k in range(0, 44)]
    tubi([[rotta[k], rotta[k + 1]] for k in range(0, 42, 2)], vernice(tinta("#a3281c"), .05), z + .002, .006)
    testo("×", ARCHIVO, *dove(17.98, 40.1), z + .001, .11, vernice(tinta("#c42a1c"), .02), alt=.11)
    testo("La Penisola", KAUSHAN, .30, .285, z, 1.50, vernice(tinta("#a3281c"), .06), "rilievo", .32)
    testo("che non c'è", KAUSHAN, .52, .010, z, 1.30, vernice(tinta("#a3281c"), .06), "rilievo", .27)
    sotto("cucina salentina", .44, -.222, z, 1.00, inch, alt=.088)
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
    testo("Al Lumicino", KAUSHAN, 0, -.232, .0365, .58, crema, alt=.125)
    sotto("cucina salentina", 0, -.335, .0365, .36, crema, alt=.040)


@insegna("gallipoli_scanijadu")
def f():
    scena()
    z, blu, celeste = maiolica(), vernice(BLU, .03), vernice(tinta("#6f95cf"), .03)
    pezzo(telaio(2.66, .84, .02, .020), blu, z)
    pezzo(telaio(2.58, .76, .02, .008), celeste, z)
    fig("double-fish", -.92, .0, z, .54, blu)
    testo("LA SCAPECE", SANSITA, .35, .06, z, 1.66, blu, alt=.32, grasso=.002)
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
    testo("Pesce o non Pesce", LILITA, .12, .118, z + .0385, 1.80, vernice(tinta("#155d8c"), .05), "rilievo", .20)
    cartello(1.30, .20, -.150, tinta("#f3c63a"))
    testo("da Amleto", LOBSTER, .12, -.148, z + .0385, 1.02, vernice(tinta("#3a1c10"), .04), alt=.155)
    sotto("cucina salentina", .12, -.385, z, 1.16, vernice(BIANCO, .05), alt=.092)


@insegna("gallipoli_la_palanza")
def f():
    """La rete stesa ad asciugare, coi sugheri: finora quattro pesci e due gamberi."""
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
    testo("La Speranza", OLEO, 0, .005, .045, 2.30, blu, "rilievo", .42, contorno=(crema, .034))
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
    """Una collana: sei ciondoli, uno per lettera."""
    scena(tela=(3.2, 1.3))
    oro = materiale((.90, .56, .14), 1, .20, sporco=.08)
    filo = lambda x: .50 - .26 * math.cos(x / 1.52 * math.pi / 2)**1.1
    xs = [-1.52 + 3.04 * k / 76 for k in range(77)]
    lampadine([(x, filo(x)) for x in xs], materiale(tinta("#fbf4e6", 1.1), .15, .12, tinta("#e8dcd4"), (9, 9, 9), .02, lucido=1), .035, .024)
    colori = ["#0f6b4f", "#8c1430", "#1b3f94", "#5a2a8c", "#0d6f86", "#a8541a", "#0f6b4f"]
    for i, c in enumerate("TESORO"):
        x = -1.125 + .45 * i
        y = filo(x) - .325
        tubi([cerchio(x, filo(x) - .045, .030, .042, 16)], oro, .035, .008)
        forma([cerchio(x, y, .200, .235, 48)[:-1]], oro, 0, .030, .012)
        forma([cerchio(x, y, .170, .205, 48)[:-1]], materiale(tinta(colori[i]), 0, .08, scuro(tinta(colori[i]), .55), (2.6, 2.6, 2.6), .02, lucido=1), .040, .010, .012)
        lampadine([(x + .185 * math.cos(math.radians(a)), y + .220 * math.sin(math.radians(a))) for a in range(0, 360, 30)], materiale((.95, .96, 1), .2, .03, sporco=0, lucido=1), .054, .0085)
        a = lettere(testo=c, font=ABRIL, larg=.20, alt=.225, spazio=0, peso=None, tondo=.0015, allarga=.0035)
        pezzo(a, vernice(tinta("#fff3d0", 1.1), 0), .0745, "rilievo", x, y)
    forma([[(p, q - .475) for p, q in rett(1.26, .17, .085)]], vernice(tinta("#173d3c"), .10), 0, .018, .006)
    pezzo(margine([[(p, q - .475) for p, q in rett(1.22, .13, .065)]], 0) + margine([[(p, q - .475) for p, q in rett(1.22, .13, .065)]], -.006), oro, .0305)
    sotto("ORO · ARGENTO", 0, -.477, .0305, .88, vernice(tinta("#f0cf86"), .03), JOSEFINO, .070, .14)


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
    testo("Radici", OLEO, -.16, .105, .035, 1.30, bordeaux, "rilievo", .30, contorno=(crema, .034))
    testo("di Vite", OLEO, .30, -.215, .038, 1.30, bordeaux, "rilievo", .32, contorno=(crema, .034))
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
    pezzi = [(maglia, "#1f5fb0", "#f6f1e2"), (abito, "#f3c33a", "#1d4f8c"), (telo, "#f4efe2", "#d8433a"), (maglia, "#d8433a", "#f6f1e2"), (abito, "#2f9f97", "#f6f1e2"), (maglia, "#f4efe2", "#1f5fb0"), (telo, "#f08a3a", "#f6f1e2"), (abito, "#24407c", "#f3c33a"), (maglia, "#8f3f8a", "#f6f1e2"), (telo, "#3f9a5c", "#f6f1e2")]
    r, legno_ = random.Random(4), legno(tinta("#d9ab6c"), tinta("#b07c3e"), .1)
    for i, (c, (s, col, col2)) in enumerate(zip("PANNISTESI", pezzi)):
        x, g = -1.34 + .286 * i + (.10 if i > 4 else 0), (-2.5, 1.8, -1., 2.6, -2., 1.4, -1.6, 2.2, -1.2, 1.6)[i]
        y = filo(x) - .004
        stoffa = materiale(tinta(col), 0, .9, scuro(tinta(col), .86), (7, 2, 4), .10, .45)
        g_ = lambda aa: [[(p * .74 + x, q * .92 + y) for p, q in b] for b in gira(aa, g)]
        forma(g_(margine([s], 0, .012)), stoffa, .002 * (i % 2), .010, .005)
        if s is telo:
            for q in (-.055, -.455):
                pezzo(g_([[(p, v + q) for p, v in rett(.285, .035, .002)]]), vernice(tinta(col2), .05), .0225)
        if s is abito:
            pezzo(g_([[(p, v - .205) for p, v in rett(.185, .026, .003)]]), vernice(tinta(col2), .05), .0225)
        dove = -.275 if s is not abito else -.390
        a = lettere(testo=c, font=LILITA, larg=.235, alt=.225, spazio=0, peso=None, tondo=.0015, allarga=0.)
        pezzo(g_([[(p, q + dove) for p, q in b] for b in a]), vernice(tinta(col2), .04), .0225)
        for p in ((-.055, .055) if s is not telo else (-.095, .095)):
            forma([[(x + p + u, y - .008 + v) for u, v in rett(.020, .085, .006)]], legno_, .020, .012, .003)
    forma([[(p, q - .455) for p, q in rett(1.72, .17, .085)]], vernice(tinta("#1f5fb0"), .12), 0, .018, .006)
    sotto("moda donna · uomo", 0, -.457, .0305, 1.38, vernice(BIANCO, .04), alt=.092)


@insegna("otranto_natare_pasticceria")
def f():
    """Natale tutto l'anno: ghirlanda, lucine e sette palle di vetro."""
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
    for i, c in enumerate("VIGILIA"):
        x = -1.29 + .43 * i
        col = ("#b8202c", "#176a45", "#c9982a")[i % 3]
        y = -.045 + .035 * (-1)**i
        tubi([[(x, y + .27), (x, arco_(x))]], oro, .02, .005)
        forma([[(x + p, y + .245 + q) for p, q in rett(.085, .060, .008)]], oro, .01, .04, .008)
        forma(disco(x, y, .158), materiale(tinta(col), .55, .14, scuro(tinta(col), .75), (2, 2, 2), .04, lucido=1), 0, .05, .055)
        a = lettere(testo=c, font=OLEO, larg=.29, alt=.27, spazio=0, peso=None, tondo=.0015, allarga=.004)
        pezzo(a, vernice(tinta("#fff6e0", 1.1), .02), .1625, "rilievo", x, y)
    bianco = vernice(tinta("#fffaf0", 1.1), .06)
    forma([[(p, q - .435) for p, q in rett(2.76, .235, .03)]], rosso, 0, .020, .006)
    pezzo(telaio(2.70, .180, .02, .006), bianco, .0325, y=-.435)
    testo("PASTICCERIA", JOSEFINO, -.60, -.435, .0325, 1.20, bianco, alt=.105, spazio=.12)
    sotto("pane · friselle · pizzi", .68, -.437, .0325, 1.14, bianco, alt=.080)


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
    testo("SCARPE DIEM", ARCHIVO, -.13, -.130, z, 1.92, bianco, "rilievo", .21, .01)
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
    testo("della Libera Uscita", LOBSTER, .03, .040, z, 2.80, verde, "rilievo", .34, contorno=(crema, .030), piega=segui(.03))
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
    testo("Dieci Agosto", OLEO, 0, -.065, z, 2.05, vernice(CREMA, .05), "rilievo", .36)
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
                su = c == "É"                                                          # l'accento sta sopra, la lettera resta alta come le altre
                testo(c, carattere, x, y + su * alta * .075, z + .0115, passo * .70, mat, alt=alta * (.89 if su else .74), peso=700)
            pezzo([rett(passo * .92, alta * .028, .001)], taglio, z + .0132, x=x, y=y)      # la cerniera a metà della paletta
    riga("DECOLLETÉ", -1.36, .155, .34, .56, giallo, OSWALD)
    forma([rett(.36, .235, .02)], giallo, z, .006, .002, -1.295, -.315)
    fig("airplane-departure", -1.295, -.31, z + .0105, .24, vernice((.012, .012, .014), 0))
    riga("MODA DONNA UOMO", -.965, -.315, .1615, .235, bianco, OSWALD)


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
    testo("DEL TRENO PERSO", OSWALD, .52, -.065, z, 1.78, crema, "rilievo", .22, .03, 700)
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
    testo("Che Gelida", TITAN, -.24, .115, z, 1.52, crema, "rilievo", .27)
    testo("Manina", PACIFICO, -.24, -.125, z, 1.00, vernice(tinta("#5a1c30"), .02), "dipinta", .22)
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
    testo("Gobba a Levante", LOBSTER, -.34, -.280, z, 2.20, vernice(tinta("#7c1f1c"), .05), "rilievo", .34)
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
    testo("Lato B", RIGHTEOUS, 0, .455, z, 1.60, vernice(tinta("#2a1a14"), .05), "rilievo", .26)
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
    sopra = [[(x + .34, y + .205) for x, y in a] for a in lettere(testo="IN CAPO", font=CINZEL, larg=1.98, alt=.27, spazio=.06, peso=900, allarga=.004)]
    parola = [[(x + .34, y - .13) for x, y in a] for a in lettere(testo="AL MONDO", font=CINZEL, larg=1.98, alt=.27, spazio=.04, peso=900, allarga=.004)]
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
    testo("Bassa Marea", KAUSHAN, -.22, .075, z, 1.62, blu, "rilievo", .27)
    testo("SOUVENIR", JOSEFINO, -.22, -.115, z, 1.05, vernice(tinta("#c4532c"), .04), alt=.095, spazio=.16)
    sotto("idee regalo", -.22, -.215, z, .56, blu, alt=.062)
    riflesso = vernice(tinta("#d8f4ec", 1.2), 0)
    pezzo(striscia([(-1.36 + 1.9 * t / 20, .362 + .012 * math.sin(t / 20 * math.pi)) for t in range(21)], .036), riflesso, .0905)
    pezzo(striscia([(1.00 + .05 * t, .10 - .003 * t) for t in range(7)], .022), riflesso, .0905)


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
    testo("Gozzoviglia", OLEO, -.06, -.155, z, 1.95, blu, "rilievo", .33)
    sotto("gelato artigianale", -.06, -.375, z, .95, blu, alt=.085)
    lampadine([(1.20, .09)], ottone(), z, .035)


# ---------------------------------------------------------------- Torre San Giovanni
@insegna("torresangiovanni_maggiu")
def f():
    """Un pesce (d'aprile) di legno dipinto, grande quanto la vetrina."""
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
    testo("APRILE", RACING, -.12, .055, z, 1.72, giallo, "rilievo", .36, .02, contorno=(vernice(tinta("#0d2c57"), 0), .014))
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
    for i, c in enumerate("CORIANDOLO"):
        q = (0, .01, .03, 0, -.02, .02, 0, .03, -.01, .02)[i]
        testo(c, LILITA, -1.385 + .308 * i, .10 + q, 0, .275, colori[i % 6], "scatola", .37, gradi=(-7, 5, -4, 8, -5)[i % 5])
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
        testo("VEDO", COMFORTAA, -.78, .10, z + .0008 * k, .84, g, alt=.25, spazio=.03, grasso=.034 - .012 * k)
    testo("MEGLIO", COMFORTAA, .78, .10, z, .94, vernice((.012, .012, .014), 0), "rilievo", .27, .01)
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
    testo("Purgatorio", PACIFICO, .27, .130, z, 1.66, acqua, "rilievo", .40, grasso=.003, gradi=3)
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
    testo("Lucciole", LOBSTER, -.16, .130, .0325, 1.20, scura, "rilievo", .25)
    testo("per Lanterne", LOBSTER, .08, -.085, .0325, 1.52, scura, "rilievo", .24)
    sotto("cucina salentina", 0, -.258, .0325, .78, scura, alt=.066)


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
    testo("SOTTO I PORTICI", CINZEL, 0, .195, .0745, 2.62, rosso, "rilievo", .23, .03, 900)
    sotto("cucina salentina", 0, .012, .0745, 1.0, vernice(tinta("#5a3a1e"), .08), alt=.080, spazio=.10)


@insegna("melpignano_leonaldo_e_figlio_bandiera")
def f():
    bandiera(.92, 1.06)
    scudo = [[(-.41, .47), (.41, .47)] + [(.41 * math.cos(math.radians(a))**.75, .08 - .56 * math.sin(math.radians(a))**1.25) for a in range(0, 90, 6)] + [(0, -.48)] + [(-.41 * math.cos(math.radians(a))**.75, .08 - .56 * math.sin(math.radians(a))**1.25) for a in range(84, -1, -6)]]
    oro, crema = oro_dipinto(), vernice(CREMA, .05)
    z = sagoma(margine(scudo, 0, .015), tinta("#8e1f1c"), oro, largo=.032, sporco=.18)
    fig("lion", -.055, .235, z, .40, crema, alt=.38)
    fig("lion", .235, .125, z, .16, vernice(tinta("#f0c048"), .04), alt=.16)            # e figlio
    testo("LEONE", ALFA, 0, -.060, z, .60, crema, "rilievo", .15)
    testo("e figlio", OLEO, 0, -.180, z, .32, vernice(tinta("#f0c048"), .04), alt=.085)
    testo("carne · fornello", POPPINS, 0, -.275, z, .42, crema, alt=.045, spazio=.03, grasso=.001)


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


disegna_tutte()
