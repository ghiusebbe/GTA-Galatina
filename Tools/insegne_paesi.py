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
    giro = [((rx + .010 * math.sin(math.radians(12 * a))) * math.cos(math.radians(a)), cy + (ry + .008 * math.sin(math.radians(10 * a) + 1)) * math.sin(math.radians(a))) for a in range(0, 370, 3)]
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
    scena(tela=(3.2, 1.1))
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
    scena(tela=(3.2, 1.36))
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
        forma([[(x - .010, -.375), (x + .010, -.375), (x + r.uniform(-.02, .02), -.375 + r.uniform(.035, .075))]], prato, .010 + .004 * (i % 6), .002, .0008)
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
    scena(tela=(3.2, 1.1))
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
        forma([[(x - .013, y - .02), (x + .013, y - .02), (x + r.uniform(-.035, .035), y + r.uniform(.05, .115))]], erba[i % 2], .020 + .004 * (i % 7), .003, .001)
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
    scena(tela=(3.2, 1.46))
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
    scena(tela=(3.2, 1.1))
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
        tubi([sposta([cerchio(0, 0, .182, .135, 40, 0, 372)], px + .455, py - s * .195)[0]], rosso, z + .010, .036)
    lampadine([(px, py)], ottone(.03), .092, .030)
    forma([rett(2.10, .175, .085)], blu, .0, .018, .006, 0, -.430)
    sotto("taglio · colore · piega", 0, -.432, .0305, 1.78, crema, alt=.110)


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
    scena(tela=(3.2, 1.36))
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
