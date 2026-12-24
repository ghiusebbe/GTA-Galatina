"""Le insegne dei negozi di Galatina, una funzione per insegna: ognuna è un oggetto, una scena o una tecnica diversa.

Uso:  blender -b -t 1 --python Tools/insegne_galatina.py -- <cartella> [--prova] [id...]     tutte, o solo quelle scritte
      python3 Tools/insegne_installa.py <cartella> [id...]                                   le mette nel gioco
Meglio passare da Tools/insegne_prove.py, che ne disegna quattro insieme e fa il foglio di confronto. Metodo e idee già usate: skill
salento-grafiche (insegne-varieta.md). Quelle col nome che finisce in _bandiera sporgono dal muro.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_blender import *  # noqa: E402,F403


@insegna("real_madò")
def f():
    """Lettere di lamiera arrugginita coi lampioncini."""
    scena()
    ruggine = materiale((.42, .13, .035), .25, .8, (.17, .05, .02), (5, 7, 5), .2, .5, scrosta=((.55, .22, .07), .22))
    nero = ferro()
    for y in (-.02, -.34):
        forma([rett(2.3, .028, .004)], nero, 0, .02, .003, 0, y)
    testo("MADÒ", ARCHIVO, 0, -.10, .03, 2.2, ruggine, "scatola", .70, .03, grasso=.004)
    testo("caffè", OLEO, -.80, .345, .0, .62, vernice(BIANCO), "rilievo", .21, contorno=(nero, .013))
    lampada, luce = ferro((.05, .05, .052)), materiale((1, .75, .4), sporco=0, acceso=4)
    for x in (-.22, .42):
        tubi([[(x + .16 * math.cos(math.radians(a)), .33 + .13 * math.sin(math.radians(a))) for a in range(0, 181, 12)]], nero, .12, .010)
        tubi([[(x + .16, .33), (x + .16, -.02)]], nero, .12, .010)
        pezzo([[(x - .20, .35), (x - .12, .35), (x - .075, .245), (x - .245, .245)]], lampada, .10, "gonfia")
        pezzo(disco(x - .16, .238, .07, .016), luce, .115)


@insegna("real_katy")
def f():
    """Neon rosa."""
    scena(.35, .22, "AgX")
    nero, rosa, azzurro = materiale(NERO, 0, .35, sporco=.12, lucido=.3), materiale((1, .06, .32), sporco=0, acceso=7), materiale((.05, .55, 1), sporco=0, acceso=4.5)
    forma([rett(2.35, .92, .05)], nero, 0, .05, .012)
    forma(telaio(2.37, .94, .06, .03), materiale((.45, .45, .47), 1, .3), .05, .02, .006)
    tubi(lettere(testo="Katy Bar", font=PACIFICO, larg=1.62, neon=True), rosa, .115, .012, 0, .045)
    tubi([[(-.95 + 1.9 * t / 40, -.345 + .018 * math.sin(t / 40 * 4 * math.pi)) for t in range(41)]], azzurro, .10, .009)
    for x in (-.62, -.05, .55):                                                                                     # supporti dei tubi
        pezzo(disco(x, -.345, .014), materiale((.5, .5, .52), .8, .4), .07, "rilievo")


@insegna("real_la_tana_della_volpe_bandiera")
def f():
    """La volpe nel cerchio di ferro battuto."""
    bandiera(.8, .8)
    nero, rame = ferro(), materiale((.50, .17, .05), .6, .5, (.28, .08, .03), (6, 6, 6), .15, .3)
    forma([cerchio(0, .10, .285, n=60)[:-1], cerchio(0, .10, .262, n=60)[:-1]], nero, 0, .015, .005)
    for s in (-1, 1):                                                      # riccioli di ferro battuto
        tubi([[(s * (.30 + .055 * k / 40 * math.cos(k * .30)), .315 + .055 * k / 40 * math.sin(k * .30)) for k in range(41)]], nero, .012, .007)
        tubi([[(s * .345, .30), (s * .33, .05), (s * .27, -.17)]], nero, .012, .007)
    fig("fox", 0, .10, .015, .40, rame, alt=.45, stile="rilievo", fondo=nero)
    forma([rett(.77, .25, .02)], vernice(tinta("#a3201c")), .02, .012, .005, 0, -.265)
    crema = vernice(CREMA)
    pezzo(telaio(.735, .215, .012, .005), crema, .0425, y=-.265)
    testo("La Tana", OLEO, 0, -.215, .0425, .40, crema, alt=.090)
    testo("della Volpe", OLEO, 0, -.315, .0425, .55, crema, alt=.090)


@insegna("real_uvs")
def f():
    """Una giacca con la cerniera aperta: la lampo è la V."""
    scena(tela=(3.2, 1.1))
    stoffa = materiale(tinta("#33414f"), 0, .9, tinta("#273340"), (40, 40, 40), .16, .5)
    metallo, arancio, bianco = materiale((.80, .80, .82), .7, .28, sporco=.05), vernice(tinta("#f07a1a"), .06), vernice(BIANCO, .04)
    forma(margine([[(-.60, .44), (.60, .44), (.05, -.30), (-.05, -.30)]], 0, .008), vernice(tinta("#f07a1a"), .15), 0, .012, .003)
    for s in (-1, 1):
        lato = [(s * 1.54, -.48), (s * .012, -.48), (s * .012, -.24), (s * .46, .50), (s * 1.54, .50)]
        forma(margine([lato], 0, .025), stoffa, .020, .028, .010)
        cuciture(margine([lato], -.05, .02)[0], arancio, .069, .062, .010)
        a, b = (s * .030, -.22), (s * .475, .50)
        for i in range(19):                                                          # i denti
            t = i / 18
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            forma(gira([rett(.105, .026, .008)], s * 58 - 90), metallo, .068, .016, .004, x, y)
    for i in range(6):                                                               # sotto è chiusa
        forma([rett(.10, .024, .008)], metallo, .068, .016, .004, .012 * (-1)**i, -.30 - .034 * i)
    forma(margine([curva([(-.075, -.13), (.075, -.13), (.055, -.27), (-.055, -.27)])], 0, .01), arancio, .09, .020, .008)
    forma([rett(.075, .20, .035), rett(.035, .11, .016)[::-1]], arancio, .118, .012, .004, 0, -.345)
    for c, x in (("U", -.98), ("S", .98)):
        lettera(c, ARCHIVO, x, .085, .0695, .54, bianco)
    for t, x in (("moda donna", -.90), ("uomo", .90)):
        sotto(t, x, -.330, .0695, .95, vernice(tinta("#ffb066"), 0), alt=.105)


def tamburello(x, y, r, pelle, legno_, ottone_, giro=0.):
    """Il tamburello della pizzica: cerchio di legno, pelle, sonagli. Restituisce la quota della pelle."""
    n = 9
    forma([cerchio(x, y, r, n=72)[:-1], cerchio(x, y, r * .885, n=72)[:-1]], legno_, .0, .055, .010)
    forma(disco(x, y, r * .90), pelle, .0, .030, .006)
    for i in range(n):
        g = giro + 360 * i / n
        cx, cy = x + r * .945 * math.cos(math.radians(g)), y + r * .945 * math.sin(math.radians(g))
        for k in (-1, 1):
            q = sposta(gira(disco(0, k * .034, .050 + .02 * r, .024), g), cx, cy)
            forma(q, ottone_, .068 + .004 * (k + 1), .008, .004)
    return .0425


@insegna("real_il_nido_della_taranta")
def f():
    """Tre tamburelli coi nastri, e il ragno che scende in mezzo."""
    scena(tela=(3.2, 1.46))
    pelle = materiale(tinta("#efdcb4"), 0, .6, tinta("#dcc08a"), (2.4, 2.4, 2.4), .30, .08)
    bosco, m = legno(tinta("#a5301f"), tinta("#84210f"), .2), ottone()
    r = random.Random(5)
    nastri = [vernice(tinta(c), .06) for c in ("#c4281e", "#f2b81e", "#1f7a43", "#f4efe0", "#1d3f94")]
    for x0, y0, n in ((-1.40, -.24, 5), (1.38, -.30, 5)):
        for i in range(n):
            x, g = x0 + (i - n / 2) * .055, r.uniform(-.10, .10)
            pezzo(striscia([(x + g * t / 14 + .022 * math.sin(t * .9 + i), y0 - .32 * t / 14) for t in range(15)], .046), nastri[i % 5], .001 + .002 * i)
    nero, rosso = vernice(NERO, .05), vernice(tinta("#8e1f14"), .05)
    z = tamburello(-.985, .10, .545, pelle, bosco, m, 10)
    testo("Il Nido", SANSITA, -.985, .10, z, .86, rosso, "rilievo", .30)
    z = tamburello(-.125, -.195, .300, pelle, bosco, m, 30)
    testo("della", SANSITA, -.125, -.195, z, .40, nero, "rilievo", .20)
    z = tamburello(.86, .06, .65, pelle, bosco, m, 0)
    testo("Taranta", SANSITA, .86, .10, z, 1.06, rosso, "rilievo", .34)
    sotto("cucina salentina", .86, -.185, z, .84, nero, alt=.090)
    tubi([[(-.125, .72), (-.125, .50)]], nero, .02, .005)
    fig("spider-alt", -.125, .38, .02, .38, nero, stile="rilievo")


@insegna("real_cielo")
def f():
    """Una nuvola col sole dietro."""
    scena(tela=(3.2, 1.46))
    sole = materiale(tinta("#ffc93a"), 0, .35, tinta("#ffb020"), (2, 2, 2), .04, acceso=.35)
    forma(disco(1.02, .38, .30), sole, 0, .02, .008)
    for i in range(16):
        a = math.radians(22.5 * i + 5)
        forma(sposta(gira([rett(.10, .034, .016)], math.degrees(a)), 1.02 + .385 * math.cos(a), .38 + .385 * math.sin(a)), sole, 0, .012, .004) if .38 + .43 * math.sin(a) < .72 else None
    tondi = [(-1.18, -.12, .34), (-.78, .13, .36), (-.24, .27, .42), (.34, .15, .42), (.82, .02, .36), (1.20, -.17, .32)]
    base = [sposta([rett(2.55, .52, .25)], 0, -.23)[0]]
    nuvola = margine([cerchio(x, y, r)[:-1] for x, y, r in tondi] + base, 0, .012, unione=True)
    forma(sposta(margine(nuvola, .012), .045, -.040), materiale(tinta("#9fcdea"), 0, .6, tinta("#86bce0"), (2, 2, 2), .05), .016, .015, .008)
    forma(nuvola, materiale(tinta("#fbfaf5", 1.1), 0, .6, tinta("#e6eef4"), (1.6, 1.6, 1.6), .06, .05, acceso=.12), .05, .022, .022)
    z, blu = .1170, vernice(tinta("#1c7fc9"), .03)
    testo("CIELO", FREDOKA, -.02, .035, z, 1.95, blu, "rilievo", .46, .06)
    sotto("moda donna · uomo", 0, -.335, z, 1.45, blu, alt=.110)


@insegna("real_dekko_bandiera")
def f():
    """Un pacco regalo appeso."""
    bandiera(.9, 1.)
    carta = materiale(tinta("#c4281e"), 0, .35, tinta("#a81d15"), (2, 2, 2), .10, lucido=.5)
    raso = materiale(tinta("#f2b81e"), .15, .3, tinta("#dd9c10"), (3, 9, 3), .05, lucido=.6)
    forma([rett(.74, .54, .012)], carta, 0, .03, .008, 0, -.20)
    for x, y in [(-.28 + .14 * i, -.40 + .13 * j) for i in range(5) for j in range(4)]:
        pezzo(stella(x + .07 * (round((y + .40) / .13) % 2) - .035, y, .020), vernice(tinta("#e8685c"), 0), .0465)
    forma([rett(.12, .54, .003)], raso, .0465, .003, .001, 0, -.20)
    forma([rett(.84, .15, .012)], carta, .012, .04, .008, 0, .125)
    forma([rett(.12, .15, .003)], raso, .0685, .003, .001, 0, .125)
    for s in (-1, 1):                                                                # il fiocco
        ansa = curva([(0, .21), (s * .10, .36), (s * .25, .41), (s * .32, .31), (s * .22, .21), (s * .08, .19)])
        forma(margine([ansa], 0, .008), raso, .020, .018, .010)
        forma(margine([[(x * .56 + s * .06, (y - .285) * .50 + .295) for x, y in ansa]], 0, .006), materiale(tinta("#b97a08"), 0, .5, sporco=0), .0585, .001, .0005)
        forma(margine([[(0, .21), (s * .06, .22), (s * .24, .085), (s * .185, .085), (s * .165, .045)]], 0, .004), raso, .070 + .001 * s, .006, .004)
    forma(disco(0, .235, .058, .050), raso, .05, .024, .014)
    forma([[(x, y - .19) for x, y in cerchio(0, 0, .335, .155, 60)[:-1]]], materiale(CREMA, 0, .5, sporco=.10), .052, .008, .004)
    z = .0685
    pezzo([[(x, y - .19) for x, y in a] for a in (cerchio(0, 0, .315, .136, 60)[:-1], cerchio(0, 0, .307, .128, 60)[:-1])], vernice(tinta("#a81d15"), 0), z)
    testo("Dekko", FREDOKA, 0, -.163, z, .47, vernice(tinta("#a81d15"), 0), "rilievo", .135)
    sotto("idee regalo", 0, -.284, z, .34, vernice(tinta("#5a2016"), 0), alt=.045)


@insegna("real_virgola")
def f():
    """Una matita lunga tre metri."""
    scena(tela=(3.2, 1.))
    colori = [materiale(tinta(a), 0, .25, tinta(b), (.4, 6, 3), .08, lucido=.7) for a, b in (("#8a4fd0", "#7a3fc2"), ("#6a2fb4", "#5e27a4"), ("#47197f", "#3d1470"))]
    for (y0, y1), m in zip(((.185, .37), (-.185, .185), (-.37, -.185)), colori):
        forma([[(-1.16, y0 + .002), (.96, y0 + .002), (.96, y1 - .002), (-1.16, y1 - .002)]], m, 0, .05, .004)
    bosco = legno(tinta("#e9c38c"), tinta("#cc9a58"), .06)
    denti = [(.96, -.374), (1.00, -.28), (.90, -.185), (1.03, -.07), (1.03, .07), (.90, .185), (1.00, .28), (.96, .374)]
    forma(margine([denti + [(1.37, .100), (1.37, -.100)]], 0, .004), bosco, .012, .05, .004)
    forma(margine([[(1.36, .102), (1.55, .012), (1.55, -.012), (1.36, -.102)]], 0, .010), materiale(tinta("#2a2540"), .2, .3, sporco=0), .012, .052, .004)
    m = materiale((.78, .78, .76), .6, .3, (.55, .55, .55), (30, 1, 1), .10)
    forma([rett(.24, .77, .012)], m, 0, .055, .008, -1.27, 0)
    for x in (-1.345, -1.27, -1.195):
        forma([rett(.018, .78, .008)], m, .068, .006, .004, x, 0)
    forma(margine([[(-1.38, .36), (-1.38, -.36), (-1.54, -.33), (-1.565, -.20), (-1.565, .20), (-1.54, .33)]], 0, .03), materiale(tinta("#ee8f9c"), 0, .8, tinta("#e07886"), (5, 5, 5), .12, .1), 0, .05, .010)
    z, giallo = .0585, vernice(tinta("#ffd640", 1.4), .02)
    testo("virgola", COMFORTAA, -.12, .030, z, 1.55, giallo, "rilievo", .45, grasso=.010)
    sotto("cartoleria · scuola", -.12, -.292, z, 1.50, giallo, alt=.110)


@insegna("real_frisella_corner")
def f():
    """Mezza frisella ad arco, coi pomodorini."""
    scena(tela=(3.2, 1.46))
    crosta = materiale(tinta("#b8702c"), 0, .9, tinta("#94531c"), (7, 7, 7), .20, .8)
    mollica = materiale(tinta("#e3b065"), 0, .95, tinta("#c88a3e"), (16, 16, 16), .16, 1.)
    c, r = -.90, random.Random(8)

    def mezzaluna(fuori, dentro, y0):
        a, b = math.degrees(math.asin((y0 - c) / fuori)), math.degrees(math.asin((y0 - c) / dentro))
        return margine([cerchio(0, c, fuori, n=60, da=a, a=180 - a) + cerchio(0, c, dentro, n=40, da=180 - b, a=b)], 0, .05)
    forma(mezzaluna(1.60, .82, -.50), crosta, 0, .03, .030)
    forma(mezzaluna(1.54, .88, -.47), mollica, .05, .035, .016)
    z = .1185
    rosso, seme, olio = materiale(tinta("#d8321f"), 0, .16, tinta("#b92314"), (6, 6, 6), 0, lucido=1), vernice(tinta("#f3c76a"), 0), vernice(tinta("#3f6b2c"), 0)
    for s in (-1, 1):                                                                    # i pomodorini tagliati a metà
        for x, y in ((1.36, -.34), (1.02, -.36), (1.21, -.09)):
            x, g = s * x, 20 * x
            if y > -.45:
                forma(disco(x, y, .098, .088), rosso, .10, .012, .016)
                for k in range(5):
                    pezzo(gira(disco(.050, 0, .016, .009), 72 * k + g), seme, .1445, x=x, y=y)
    for i in range(46):                                                                  # origano
        g, q = r.uniform(15, 165), r.choice((r.uniform(.93, .99), r.uniform(1.45, 1.51)))
        x, y = q * math.cos(math.radians(g)), c + q * math.sin(math.radians(g))
        if y > -.44:
            pezzo(gira([rett(.030, .010, .004)], r.uniform(0, 180)), olio, z, x=x, y=y)
    testo("FRISELLA", LILITA, 0, c + 1.215, z, 2.02, vernice(tinta("#8c1f12"), .04), "rilievo", .42, .03, contorno=(vernice(tinta("#fff1d2", 1.1), .04), .026), piega=arco(1.215))
    verde = materiale(tinta("#4e7a2c"), 0, .4, tinta("#40681f"), (2, 2, 2), .14)
    forma([rett(1.26, .245, .03)], verde, .0, .06, .010, 0, -.255)
    testo("CORNER", LILITA, 0, -.262, .0805, .90, vernice(CREMA, .04), "rilievo", .165, .06)
    forma([rett(1.26, .135, .03)], materiale(CREMA, 0, .5, sporco=.12), .0, .05, .008, 0, -.462)
    sotto("friselle · pizzi · pane", 0, -.464, .0665, 1.08, vernice(tinta("#40681f"), 0), alt=.080)


@insegna("real_chalet_dei_gerani")
def f():
    """La facciata di uno chalet: il tetto, le assi e il balcone pieno di gerani."""
    scena(tela=(3.2, 1.46))
    scuro_, chiaro = legno(tinta("#5e3418"), tinta("#42220e"), .2), legno(tinta("#b9803f"), tinta("#94602a"), .2)
    forma([[(-1.30, -.34), (1.30, -.34), (1.30, .16), (0, .60), (-1.30, .16)]], chiaro, 0, .02, .006)
    for i in range(1, 12):
        x = -1.30 + 2.60 * i / 12
        forma([[(x - .006, -.33), (x + .006, -.33), (x + .006, .58 - .44 * abs(x) / 1.30), (x - .006, .58 - .44 * abs(x) / 1.30)]], scuro_, .030, .002, .001)
    for s in (-1, 1):                                                                 # il tetto che sporge
        forma(margine([[(0, .72), (s * 1.56, .19), (s * 1.53, .07), (0, .59)]], 0, .008), scuro_, .035 + .001 * s, .045, .008)
        for k in range(1, 5):
            x = s * .32 * k
            forma([rett(.05, .09, .01)], scuro_, .0, .03, .006, x + s * .09, .575 - .34 * abs(x + s * .09))
    cuore = [(.0, -.085), (.075, -.005), (.085, .045), (.052, .075), (.015, .062), (0, .035)]
    forma([curva([(x, y + .425) for x, y in cuore] + [(-x, y + .425) for x, y in cuore[:0:-1]])], vernice(tinta("#a3201c"), .05), .030, .010, .005)
    z = .0345
    testo("Chalet dei Gerani", SANSITA, 0, .115, z, 2.10, vernice(tinta("#14542c"), .04), "rilievo", .30, contorno=(vernice(tinta("#fff3d6", 1.1), .05), .022))
    r = random.Random(4)
    verde, verde2 = vernice(tinta("#3f7a35"), .05), vernice(tinta("#2c5c28"), .05)
    rossi = [materiale(tinta(a), 0, .4, sporco=0) for a in ("#e0301e", "#f0566a", "#c81e2c")]
    for i in range(34):
        x = -1.38 + 2.76 * i / 33
        fig("linden-leaf", x, -.245 + r.uniform(-.05, .05), .036 + .003 * (i % 3), .17, verde if i % 2 else verde2, gradi=r.uniform(-70, 70), fondo=verde2)
    for i in range(23):
        x, y = -1.36 + 2.72 * i / 22, -.185 + .055 * (i % 2) + r.uniform(-.02, .02)
        for k in range(5):
            a = k * 72 + i * 20
            fiore(x + .036 * math.cos(math.radians(a)), y + .036 * math.sin(math.radians(a)), .036, rossi[i % 3], rossi[(i + 1) % 3], .052 + .002 * k, 5, a)
    forma([rett(3.02, .23, .015)], scuro_, .035, .045, .010, 0, -.425)
    for x in (-1.40, 1.40):
        forma([rett(.10, .29, .015)], scuro_, .045, .055, .010, x, -.405)
    sotto("caffè · aperitivi", 0, -.425, .1005, 1.60, vernice(tinta("#fff0cc", 1.1), .03), alt=.125)


@insegna("real_stretto")
def f():
    """Le lettere strette in una morsa da falegname."""
    scena(tela=(3.2, 1.1))
    acciaio = materiale((.60, .60, .62), .75, .32, (.42, .42, .44), (1, 20, 6), .16)
    arancio, bosco = materiale(tinta("#d8431f"), 0, .35, tinta("#bb3413"), (2, 2, 2), .16, lucido=.4), legno(tinta("#c98d4a"), tinta("#9c6529"), .12)
    forma([rett(2.86, .085, .008)], acciaio, .0, .035, .006, -.13, .475)
    for i in range(24):                                                               # la zigrinatura della barra
        pezzo([rett(.007, .055, .002)], vernice((.05, .05, .055), 0), .0475, x=-1.12 + .085 * i, y=.475)
    forma(margine([[(-1.57, .53), (-1.40, .53), (-1.36, .38), (-1.36, -.34), (-1.46, -.40), (-1.57, -.34)]], 0, .025), arancio, .012, .05, .012)
    forma(margine([[(1.04, .53), (1.24, .53), (1.27, .34), (1.27, .16), (1.32, .10), (1.32, -.10), (1.27, -.16), (1.04, -.16), (1.04, .10)]], 0, .020), arancio, .012, .055, .012)
    tubi([[(1.00, 0), (1.44, 0)]], acciaio, .05, .034)
    for i in range(6):
        forma(gira([rett(.012, .080, .004)], 14), acciaio, .070, .010, .003, 1.345 + .017 * i, 0)
    forma([rett(.15, .30, .06)], bosco, .0, .06, .022, 1.485, 0)
    for x in (-1.335, 1.00):
        forma([rett(.050, .60, .012)], bosco, .010, .05, .008, x, 0)
    nero = materiale(tinta("#1f1d22"), 0, .3, sporco=.05, lucido=.5)
    testo("STRETTO", ANTON, -.165, .0, 0, 2.14, nero, "scatola", .56, -.018, contorno=(vernice(tinta("#f4bcc4"), .06), .030), piega=lambda x, y: (x * 1.235, y * (1 + .16 * (1 - (x / .86)**2))))
    forma([rett(1.62, .155, .075)], materiale(tinta("#f0a9b4"), 0, .4, sporco=.10), 0, .018, .006, -.165, -.455)
    sotto("moda donna · uomo", -.165, -.457, .0305, 1.34, nero, alt=.092)


@insegna("real_l_albero_di_osiride_bandiera")
def f():
    """L'albero, con tutte le foglie."""
    bandiera(.9, 1.)
    corteccia, oro = legno(tinta("#7a5230"), tinta("#523318"), .2), materiale((.86, .56, .16), .6, .3, sporco=.06)
    tronco = curva([(-.055, -.02), (-.050, -.22), (-.10, -.33), (-.33, -.372), (-.34, -.392), (-.14, -.385), (0, -.365), (.14, -.385), (.34, -.392), (.33, -.372), (.10, -.33), (.050, -.22), (.055, -.02)])
    forma(margine([tronco], 0, .008), corteccia, .0, .03, .012)
    forma([rett(.80, .095, .02)], legno(tinta("#e0b060"), tinta("#c08a3a"), .05), .0, .03, .008, 0, -.450)
    chiome = margine([cerchio(x, y, r)[:-1] for x, y, r in ((-.25, .06, .17), (-.27, .24, .16), (-.10, .33, .15), (.11, .33, .15), (.27, .23, .16), (.25, .05, .17), (0, .14, .26))], 0, .01, unione=True)
    forma(chiome, materiale(tinta("#1f5a34"), 0, .5, tinta("#174826"), (4, 4, 4), .08), .012, .03, .012)
    r = random.Random(3)
    verdi = [vernice(tinta(c), .03) for c in ("#3f8a3e", "#5ba046", "#2f7236")]
    for i, (x, y) in enumerate(lungo(margine(chiome, -.045)[0], .062)):
        fig("linden-leaf", x, y, .066 + .0021 * (i % 11), .110, verdi[i % 3], gradi=r.uniform(0, 360), fondo=verdi[2])
    for i, (x, y) in enumerate(lungo(margine(chiome, -.050)[0], .23)):
        lampadine([(x, y)], oro, .098, .016)
    crema = vernice(tinta("#fff0c4", 1.15), .02)
    testo("L'Albero", OLEO, 0, .230, .070, .44, crema, "rilievo", .135)
    testo("di Osiride", OLEO, 0, .075, .070, .53, crema, "rilievo", .140)
    sotto("idee regalo", 0, -.451, .0465, .50, vernice(tinta("#4a2a12"), 0), alt=.056)


@insegna("real_fiordipagina")
def f():
    """Un libro aperto col fiore per segnalibro."""
    scena(tela=(3.2, 1.3))
    pelle, m = materiale(tinta("#17595c"), 0, .5, tinta("#0f4649"), (6, 6, 6), .16, .2), ottone()
    su = lambda x, k=0.: .40 + .085 * math.sin(min(1, abs(x) / 1.5) * math.pi * .93) - .055 * math.exp(-abs(x) / .05) + k
    giu = lambda x, k=0.: -.43 + .075 * math.sin(min(1, abs(x) / 1.5) * math.pi * .93) - .050 * math.exp(-abs(x) / .05) + k
    xs = [1.56 * k / 40 for k in range(-40, 41)]
    forma(margine([[(x, su(x, .035)) for x in xs] + [(x, giu(x, -.055)) for x in xs[::-1]]], 0, .015), pelle, 0, .02, .008)
    for i in range(5):                                                                # le pagine, una sopra l'altra
        carta = materiale(tinta("#f6ecd2" if i % 2 else "#e2d3ae"), 0, .8, tinta("#e8d9b4"), (2, 2, 2), .10)
        for s in (-1, 1):
            q = [s * (.004 + (1.515 - .014 * i) * k / 30) for k in range(31)]
            forma(margine([[(x, su(x, -.010)) for x in q] + [(x, giu(x, .008 * i - .028)) for x in q[::-1]]], 0, .003), carta, .030 + .006 * i, .004, .001)
    z, blu = .0605, vernice(tinta("#14484c"), .03)
    segui = lambda cx: (lambda x, y: (x, y + .080 * math.sin(min(1, abs(x + cx) / 1.5) * math.pi * .93) - .060))
    testo("Fiordi", ABRIL, -.80, .035, z, 1.18, blu, "rilievo", .40, piega=segui(-.80), grasso=.004)
    testo("pagina", ABRIL, .80, .0, z, 1.18, blu, "rilievo", .42, piega=segui(.80), grasso=.004)
    for t, x in (("libri", -.80), ("eventi", .80)):
        sotto(t, x, -.300, z, .55, vernice(tinta("#a5432a"), 0), alt=.110)
    verde = vernice(tinta("#3f7a45"), .04)
    tubi([curva([(0, -.56), (.012, -.2), (-.010, .10), (0, .42)], False)], verde, .072, .010)
    for y, g, s in ((.12, 40, 1), (-.06, -40, -1), (-.28, 40, 1)):
        forma(sposta(gira([curva([(0, 0), (.05, .035), (.12, 0), (.05, -.035)])], g if s > 0 else 180 + g), 0, y), verde, .070, .006, .004)
    fiore(0, .490, .150, vernice(tinta("#f0566a"), .03), vernice(tinta("#f2c230"), 0), .075, 9)


@insegna("real_terre___sapori_alimentari")
def f():
    """La mensola della dispensa, un barattolo per lettera."""
    scena(tela=(3.2, 1.3))
    asse = legno(tinta("#8a5a30"), tinta("#5e391b"), .25)
    forma([rett(3.10, .075, .010)], asse, .0, .060, .008, 0, -.225)
    forma([rett(2.86, .285, .020)], asse, .0, .035, .008, 0, -.405)
    dentro = [("#c4341c", "#a32511"), ("#6d7a2a", "#56641c"), ("#d99a2a", "#bd7d17"), ("#7a2a4a", "#5e1a36"), ("#b8622a", "#94481a")]
    panni = [("#c4281e", "#f6efe0"), ("#1f6a43", "#f6efe0"), ("#1d3f94", "#f6efe0"), ("#c4281e", "#f6efe0"), ("#d9901e", "#f6efe0")]
    r, spago, carta, scritta = random.Random(7), vernice(tinta("#d8b878"), .1), materiale(tinta("#f8efd8", 1.1), 0, .7, sporco=.08), vernice(tinta("#3a1d10"), .02)
    for i, c in enumerate("TERRE"):
        x, (a, b), (p1, p2) = -1.20 + .60 * i, dentro[i], panni[i]
        corpo = curva([(-.185, .165), (-.235, .10), (-.245, -.02), (-.245, -.155), (-.215, -.185), (.215, -.185), (.245, -.155), (.245, -.02), (.235, .10), (.185, .165)])
        forma(margine(sposta([corpo], x, .005), 0, .012), materiale(tinta(a), 0, .08, tinta(b), (13, 13, 13), 0, .1, lucido=1), .012, .04, .024)
        pezzo(striscia([(x - .205, .10), (x - .216, .0), (x - .212, -.13)], .022), vernice((1, 1, 1), 0), .1005)      # il riflesso del vetro
        falda = [(x - .235, .175)] + [(x - .235 + .47 * k / 16, .150 + .022 * math.cos(k * math.pi)) for k in range(17)] + [(x + .235, .175), (x + .175, .245), (x + .150, .345), (x - .150, .345), (x - .175, .245)]
        stoffa = vernice(tinta(p1), .06)
        forma(margine([falda], 0, .008), stoffa, .050, .030, .008)
        for k in range(5):
            pezzo([[(x - .165 + .075 * k + s * .008, .335) for s in (-1, 1)] + [(x - .190 + .0875 * k + s * .010, .180) for s in (1, -1)]], vernice(tinta(p2), .02), .0965)
        for y in (.300, .205):
            pezzo([rett(.285 if y > .25 else .37, .014, .003)], vernice(tinta(p2), .02), .0985, x=x, y=y)
        tubi([[(x - .172, .252), (x + .172, .252)]], spago, .098, .010)
        forma([rett(.330, .275, .02)], carta, .0985, .002, .001, x, -.030)
        lettera(c, ALFA, x, -.030, .1030, .225, scritta)
    crema = vernice(tinta("#fbeccb", 1.1), .03)
    testo("Sapori Alimentari", OLEO, 0, -.366, .0520, 1.80, crema, "rilievo", .150)
    sotto("prodotti tipici salentini", 0, -.494, .0520, 1.55, crema, alt=.078)


@insegna("real_carapace")
def f():
    """Una tartaruga che è una valigia: il guscio ha la maniglia e le serrature."""
    scena(tela=(3.2, 1.46))
    pelle = materiale(tinta("#8fa552"), 0, .7, tinta("#728a3c"), (12, 12, 12), .14, .4)
    cuoio, bordo = materiale(tinta("#8a4a22"), 0, .4, tinta("#6e3615"), (5, 5, 5), .16, .25, lucido=.3), materiale(tinta("#5e2c10"), 0, .45, tinta("#4a200a"), (5, 5, 5), .12, .2)
    m, nero = ottone(), vernice(NERO, 0)
    testa = curva([(1.02, -.14), (1.22, .0), (1.30, .16), (1.42, .22), (1.54, .14), (1.555, .02), (1.46, -.06), (1.34, -.12), (1.24, -.26), (1.05, -.30)])
    forma(margine([testa], 0, .01), pelle, 0, .03, .020)
    lampadine([(1.445, .115)], vernice(BIANCO, 0), .062, .036)
    lampadine([(1.458, .115)], nero, .085, .020)
    pezzo(striscia([(1.555, .005), (1.49, -.015), (1.43, .0)], .014), nero, .0715)
    for x, s in ((-.86, 1), (.66, 1), (-.40, .86), (.26, .86)):
        zampa = [(x - .15, -.20), (x + .15, -.20), (x + .16, -.44), (x + .20, -.53), (x - .13, -.53), (x - .12, -.42)]
        forma(margine([zampa], 0, .035), pelle, .0 if s == 1 else -.02, .03, .014)
    forma(margine([[(-1.10, -.18), (-1.42, -.33), (-1.12, -.32)]], 0, .02), pelle, 0, .02, .010)
    cupola = [(1.24, -.20)] + [(1.24 * math.cos(math.radians(a)), -.20 + .76 * math.sin(math.radians(a))**.82) for a in range(4, 177, 4)] + [(-1.24, -.20)]
    forma(margine([cupola], 0, .02), cuoio, .02, .045, .035)
    z = .1355
    linea = vernice(tinta("#4a200a"), 0)
    for giri in ([(-1.0, .20), (-.62, .24), (-.40, .52)], [(-.62, .24), (-.20, .29), (0, .57)], [(-.20, .29), (.20, .29), (0, .57)], [(.20, .29), (.62, .24), (.40, .52)], [(.62, .24), (1.0, .20)]):
        pezzo([p for a, b in zip(giri, giri[1:]) for p in gira([rett(math.dist(a, b), .013, .004)], 0) and sposta(gira([rett(math.dist(a, b) + .01, .013, .004)], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)], linea, z - .001 + .0004 * giri[0][0])
    forma([rett(2.62, .185, .08)], bordo, .035, .075, .018, 0, -.235)
    cuciture(rett(2.52, .125, .05) and [(x, y - .235) for x, y in rett(2.53, .125, .05)], vernice(tinta("#f0c47a"), 0), .1465, .06, .009)
    crema = vernice(tinta("#ffeac0", 1.15), .02)
    testo("CARAPACE", OSWALD, 0, .055, z + .004, 1.78, crema, "rilievo", .30, .05, 700)
    sotto("borse · valigie · accessori", 0, -.237, .1465, 1.95, crema, alt=.090)
    tubi([curva([(-.26, .535), (-.25, .655), (-.16, .690), (.16, .690), (.25, .655), (.26, .535)], False)], bordo, .07, .028)
    for x in (-.26, .26):
        forma([rett(.10, .075, .015)], m, .09, .02, .006, x, .545)
    for x in (-1.02, 1.02):                                                           # le serrature
        forma([rett(.11, .13, .015)], m, .125, .016, .006, x, -.140)
        forma([rett(.05, .06, .01)], m, .150, .010, .004, x, -.120)


@insegna("real_favola")
def f():
    """Un tappeto volante."""
    scena(tela=(3.2, 1.3))
    onda = lambda x: .105 * math.sin(x * 2.35 + .5) + .03 * x
    bordo = lambda x0, x1, a, b, n=40: [(x0 + (x1 - x0) * k / n, a + onda(x0 + (x1 - x0) * k / n)) for k in range(n + 1)] + [(x1 + (x0 - x1) * k / n, b + onda(x1 + (x0 - x1) * k / n)) for k in range(n + 1)]
    lana = lambda a, b: materiale(tinta(a), 0, .95, tinta(b), (50, 14, 10), .14, .7)
    oro, rosso, blu = lana("#e0a52c", "#c78c1a"), lana("#a3201c", "#86150f"), lana("#1f2f72", "#17245a")
    y0 = -.03
    forma([bordo(-1.38, 1.38, y0 + .42, y0 - .42)], rosso, 0, .020, .006)
    forma([bordo(-1.30, 1.30, y0 + .355, y0 - .355)], oro, .0325, .002, .001)
    forma([bordo(-1.275, 1.275, y0 + .330, y0 - .330)], rosso, .0370, .002, .001)
    forma([bordo(-1.13, 1.13, y0 + .235, y0 - .235)], blu, .0415, .002, .001)
    z = .0460
    for i in range(19):                                                               # i rombi della cornice
        x = -1.215 + 2.43 * i / 18
        for s in (-1, 1):
            pezzo([[(x + p, y0 + s * .283 + q + onda(x + p)) for p, q in ((0, .034), (.048, 0), (0, -.034), (-.048, 0))]], oro, .0415)
    for x in (-1.20, 1.20):
        for k in range(-2, 3):
            pezzo([[(x + p, y0 + .092 * k + q + onda(x + p)) for p, q in ((0, .036), (.045, 0), (0, -.036), (-.045, 0))]], oro, .0415)
    frange = []
    for s in (-1, 1):
        for i in range(17):
            y = y0 - .40 + .80 * i / 16 + onda(s * 1.38)
            frange.append([(s * 1.38, y), (s * 1.45, y - .012 * s), (s * 1.53, y + .018 * (-1)**i)])
    tubi(frange, oro, .014, .009)
    crema = vernice(tinta("#fff0cc", 1.15), .02)
    segui = lambda x, y: (x, y + onda(x))
    testo("Favola", SANSITA, 0, y0 + .050, z, 1.55, crema, "rilievo", .315, piega=segui)
    sotto("libri · eventi", .02, y0 - .180, z, .85, vernice(tinta("#ffd766"), 0), alt=.072, piega=segui)
    argento = materiale(tinta("#ffd23a"), .1, .3, sporco=0, acceso=.25)
    for x, y, r in ((-1.30, .53, .075), (-.42, .55, .055), (.35, .56, .045), (1.30, -.50, .06), (-.95, -.56, .05), (.10, -.53, .045)):
        forma(margine(stella(x, y, r), 0, .005), argento, .0, .012, .005)
    luna = margine([cerchio(1.02, .56 - .02, .085)[:-1]], 0, .003, meno=[cerchio(1.055, .575, .075)[:-1]])
    forma(luna, argento, 0, .012, .004)


@insegna("real_orobella")
def f():
    """I palloncini dorati a forma di lettera."""
    scena(tela=(3.2, 1.3))
    oro = materiale((.90, .56, .14), .85, .16, (.80, .46, .08), (2, 2, 2), 0, .12)
    spago, r = vernice(tinta("#8a6a2a"), 0), random.Random(3)
    for i, (c, cx, h, _) in enumerate(in_fila("OROBELLA", TITAN, 3.04, .50, .008)):
        a = lettere(testo=c, font=TITAN, larg=1., alt=h, spazio=0, peso=None, tondo=.02, allarga=-.030)
        cy, g = .175 + (.035, -.03, .045, -.01, .03, -.035, .02, -.02)[i], (-5, 3, -2, 5, -4, 3, -3, 5)[i]
        forma(gira(a, g), oro, .004 * (i % 2), .006, .038, cx, cy)
        tubi([curva([(cx, cy - .22), (cx * .97 + .03 * (-1)**i, cy - .32), (cx * .86, -.375)], False)], spago, .02, .0045)
    forma([rett(2.80, .165, .08)], materiale(tinta("#1d1a1c"), 0, .3, sporco=.08, lucido=.5), 0, .020, .008, 0, -.445)
    sotto("moda donna · uomo", 0, -.447, .0365, 1.60, materiale(tinta("#f2c65a"), .3, .3, sporco=0), alt=.100, spazio=.08)


@insegna("real_vento")
def f():
    """Una manica a vento, una fascia per lettera."""
    scena(tela=(3.2, 1.1))
    m = materiale((.55, .55, .57), .7, .35, sporco=.2)
    forma([rett(.075, 1.02, .03)], m, 0, .05, .010, -1.50, -.035)
    lampadine([(-1.50, .49)], materiale(tinta("#d8321f"), 0, .2, sporco=0), .03, .045)
    centro = lambda t: .075 + .075 * math.sin(t * 3.9 + .4) * (.25 + t) + .02
    raggio = lambda t: .385 - .150 * t
    turchese, bianco = [materiale(tinta(a), 0, .8, tinta(b), (3, .8, 2), .10, .35) for a, b in (("#12a3ae", "#0d8d98"), ("#f6f3ea", "#e2ded0"))]
    n, x0, lungo_ = 5, -1.36, 2.90
    for i, c in enumerate("VENTO"):
        a, b = i / n, (i + 1) / n
        ts = [a + (b - a) * k / 12 for k in range(13)]
        forma([[(x0 + lungo_ * t, centro(t) + raggio(t)) for t in ts] + [(x0 + lungo_ * t, centro(t) - raggio(t)) for t in ts[::-1]]], bianco if i % 2 else turchese, .010, .02, .010)
        t = (a + b) / 2
        lettera(c, LILITA, x0 + lungo_ * t, centro(t), .0505, .50 * raggio(t) / raggio(.1) + .02, turchese if i % 2 else bianco)
    forma([cerchio(x0 - .005, centro(0), .055, .40, 48)[:-1]], materiale(tinta("#0a5f68"), 0, .6, sporco=0), .016, .022, .008)
    tubi([cerchio(x0 - .005, centro(0), .060, .405, 48)], m, .055, .014)
    for y in (.30, -.16):
        tubi([[(-1.47, y), (x0 - .03, y + .02)]], m, .035, .012)
    forma([rett(1.80, .155, .075)], materiale(tinta("#0d7f89"), 0, .35, sporco=.10), 0, .018, .006, .10, -.455)
    sotto("smartphone · ricariche", .10, -.457, .0305, 1.52, bianco, alt=.092)


@insegna("real_soraurora")
def f():
    """Il mattarello sulla sfoglia."""
    scena(tela=(3.2, 1.3))
    r = random.Random(12)
    giro = [(1.36 * math.cos(math.radians(a)) + r.uniform(-.05, .05), -.04 + .50 * math.sin(math.radians(a)) + r.uniform(-.035, .035)) for a in range(0, 360, 20)]
    pasta = materiale(tinta("#f4e2b8"), 0, .8, tinta("#e6cd98"), (3, 3, 3), .06, .15)
    forma(margine([curva(giro)], 0, .02), pasta, 0, .010, .016)
    for i in range(34):                                                              # la farina
        a, q = r.uniform(0, 6.28), r.uniform(1.0, 1.10)
        forma(disco(1.40 * q * math.cos(a), -.04 + .52 * q * math.sin(a), r.uniform(.006, .016)), vernice((1, .98, .92), 0), 0, .002, .002)
    bosco = materiale(tinta("#d69a55"), 0, .4, tinta("#b67633"), (1.1, 20, 6), .10, .2, lucido=.4)
    rosso = materiale(tinta("#c4281e"), 0, .3, tinta("#a81d15"), (2, 2, 2), .08, lucido=.6)
    for s in (-1, 1):
        manico = [(s * 1.10, .165), (s * 1.18, .155), (s * 1.24, .225), (s * 1.40, .245), (s * 1.53, .205), (s * 1.565, .12), (s * 1.53, .035), (s * 1.40, -.005), (s * 1.24, .015), (s * 1.18, .085), (s * 1.10, .075)]
        forma(margine([curva(manico)], 0, .008), rosso, .06, .02, .030)
    forma([rett(2.02, .42, .04)], bosco, .03, .03, .085, 0, .120)
    z = .2305
    testo("Soraurora", OLEO, 0, .115, z, 1.72, vernice(tinta("#8c1c12"), .03), "rilievo", .36)
    sotto("pizze · rustici · panzerotti", 0, -.330, .0435, 1.62, vernice(tinta("#8c1c12"), .02), alt=.100)


@insegna("real_teatro_averno")
def f():
    """Il sipario aperto, con le due maschere."""
    scena(tela=(3.2, 1.46))
    velluto, buio = materiale(tinta("#a8182a"), 0, .75, tinta("#8a0f1e"), (3, 3, 3), .08, .15), materiale(tinta("#3a0c14"), 0, .8, tinta("#26070c"), (3, 3, 3), .05)
    oro = materiale((.88, .58, .18), .6, .3, sporco=.05)
    forma([rett(2.90, .96, .01)], buio, 0, .010, .003, 0, -.03)
    bosco = legno(tinta("#a8763e"), tinta("#7e5426"), .15)
    forma([rett(3.10, .085, .012)], bosco, .0, .10, .008, 0, -.505)
    for s in (-1, 1):                                                                # i due teli raccolti, piega per piega
        for k in range(11):
            u = k / 10
            su, vita, giu = 1.50 - .62 * u, 1.51 - .24 * u, 1.51 - .40 * u
            p = curva([(s * su, .50), (s * (su * .6 + vita * .4 + .01), .22), (s * vita, -.12), (s * giu, -.455)], False)
            tubi([p], velluto, .030 + .012 * (k % 2), .034)
        tubi([curva([(s * 1.55, -.10), (s * 1.40, -.145), (s * 1.24, -.12)], False)], oro, .095, .020)
        lampadine([(s * 1.24, -.125)], oro, .10, .034)
        forma([[(s * 1.225 - .028, -.27), (s * 1.225 + .028, -.27), (s * 1.24 + .012, -.14), (s * 1.24 - .012, -.14)]], oro, .09, .010, .006)
    archi = 7
    for k in range(64):                                                              # la mantovana
        x = -1.54 + 3.08 * k / 63
        giu = .365 - .105 * abs(math.sin((x + 1.54) / 3.08 * archi * math.pi))**.8
        tubi([[(x, .60), (x, giu)]], velluto, .10 + .010 * (k % 2), .030)
        tubi([[(x, giu), (x, giu - .045)]], oro, .115 + .006 * (k % 2), .013)
    tubi([[(-1.56, .60), (1.56, .60)]], oro, .13, .024)
    luce = materiale((1, .74, .28), .2, .35, sporco=0, acceso=.35)
    testo("GALLERIE", CINZEL, 0, .090, .0165, .95, luce, "rilievo", .120, .12, 700)
    testo("TEATRO AVERNO", CINZEL, 0, -.125, .0165, 1.98, luce, "rilievo", .26, .02, 800)
    sotto("negozi · caffè · cinema", 0, -.335, .0165, 1.35, luce, alt=.090)
    fig("duality-mask", 0, .555, .150, .44, oro, alt=.30, stile="rilievo", fondo=buio)


@insegna("real_partenopea")
def f():
    """Il Vesuvio che erutta pomodoro e mozzarella, sopra il golfo."""
    scena(tela=(3.2, 1.46))
    roccia = materiale(tinta("#6b3a3a"), 0, .8, tinta("#4e2628"), (3, 3, 3), .16, .4)
    monte = curva([(-1.52, -.30), (-1.15, -.17), (-.78, .06), (-.48, .34), (-.30, .50), (-.16, .455), (.02, .46), (.16, .52), (.32, .36), (.50, .25), (.66, .30), (.80, .28), (1.02, .06), (1.28, -.15), (1.54, -.30)], False)
    fumo = materiale(tinta("#efe8dc"), 0, .9, tinta("#d8cfc0"), (3, 3, 3), .06, .1)
    forma(margine([cerchio(x, y, r)[:-1] for x, y, r in ((-.06, .52, .085), (.05, .60, .080), (.17, .615, .085), (.30, .60, .075), (.42, .625, .060))], 0, .01, unione=True), fumo, 0, .012, .012)
    forma(margine([monte + [(1.54, -.42), (-1.54, -.42)]], 0, .012), roccia, .012, .035, .012)
    sugo = materiale(tinta("#d8321a"), 0, .15, tinta("#bd2410"), (4, 4, 4), 0, lucido=1)
    colata = curva([(-.36, .455), (-.30, .515), (-.16, .468), (.02, .472), (.16, .535), (.24, .455), (.27, .33), (.21, .315), (.18, .40), (.10, .385), (.06, .27), (0, .275), (-.03, .37), (-.12, .36), (-.17, .24), (-.24, .245), (-.25, .35), (-.33, .335), (-.44, .29), (-.47, .325)])
    forma(margine([colata], 0, .012), sugo, .060, .014, .012)
    latte = materiale(tinta("#fff6e4", 1.1), 0, .3, sporco=0, lucido=.6)
    for x, y, r in ((-.27, .43, .045), (-.08, .415, .038), (.12, .455, .040), (-.20, .31, .026)):
        forma(disco(x, y, r * 1.25, r), latte, .090, .006, .008)
    verde = vernice(tinta("#3f8a3e"), 0)
    for x, y, g in ((.02, .425, 30), (-.36, .405, -20)):
        forma(sposta(gira([curva([(-.055, 0), (0, .030), (.055, 0), (0, -.030)])], g), x, y), verde, .098, .004, .004)
    mare = [materiale(tinta(c), 0, .2, scuro(tinta(c), .85), (1.2, 5, 3), .05, lucido=.6) for c in ("#2a86b8", "#1c6a9c")]
    for i, (y, m) in enumerate(((-.300, mare[0]), (-.375, mare[1]))):
        p = [(-1.56 + 3.12 * k / 80, y + .026 * math.sin(k * .82 + i * 2)) for k in range(81)]
        forma([p + [(1.56, -.55), (-1.56, -.55)]], m, .055 + .022 * i, .012, .005)
    crema = vernice(tinta("#fff0d0", 1.15), .03)
    testo("Pizzeria", OLEO, 0, .165, .0725, .62, crema, "dipinta", .145)
    testo("Partenopea", LOBSTER, 0, -.080, .0725, 1.92, crema, "rilievo", .36)
    sotto("cucina salentina", 0, -.468, .1005, 1.35, crema, alt=.095)


@insegna("real_pilastri")
def f():
    """Le due I sono colonne, su un gradino di pietra."""
    scena(tela=(3.2, 1.1))
    sasso = materiale(tinta("#ead9b4"), 0, .85, tinta("#d2b98a"), (5, 5, 5), .28, .45)
    mattone = materiale(tinta("#a5432a"), 0, .5, tinta("#8a3119"), (4, 4, 4), .16, .15)
    forma([rett(3.10, .10, .010)], sasso, 0, .10, .010, 0, -.305)
    forma([rett(3.16, .15, .010)], sasso, 0, .14, .010, 0, -.435)
    for c, cx, h, _ in in_fila("PILASTRI", ABRIL, 3.00, .50, .046, {"I": .165}):
        if c == "I":                                                                  # base, fusto scanalato, capitello
            forma([rett(.30, .055, .012)], sasso, 0, .075, .010, cx, -.225)
            forma([rett(.245, .040, .018)], sasso, 0, .070, .010, cx, -.180)
            fusto = specchia([(.088, .33), (.092, .1), (.100, -.165)])
            forma(sposta(fusto, cx, 0), sasso, 0, .055, .010)
            for k in range(-2, 3):
                forma([rett(.013, .43, .006)], materiale(tinta("#a88a58"), 0, .9, sporco=0), .0755, .001, .0004, cx + .036 * k, .08)
            forma([rett(.24, .045, .015)], sasso, 0, .075, .010, cx, .345)
            for s in (-1, 1):
                tubi([[(cx + s * (.118 + (.050 - .0045 * j * .35) * math.cos(j * .42)), .335 + (.050 - .0045 * j * .35) * math.sin(j * .42)) for j in range(28)]], sasso, .085, .011)
            forma([rett(.34, .050, .010)], sasso, 0, .085, .010, cx, .415)
        else:
            lettera(c, ABRIL, cx, -.250 + h / 2, .0, h, mattone, "scatola", contorno=(vernice(CREMA, .1), .018))
    sotto("caffè · aperitivi", 0, -.437, .1605, 1.65, mattone, alt=.105)


@insegna("real_il_cantafavole_bandiera")
def f():
    """Il cartellone del cantastorie, con le scene della storia."""
    bandiera(.9, 1.)
    bosco, tela = legno(tinta("#7a5230"), tinta("#523318"), .15), materiale(tinta("#f0dfb6"), 0, .85, tinta("#dfc88e"), (4, 4, 4), .22, .3)
    fianco = lambda y: .385 + .010 * math.sin(y * 9)
    ys = [-.40 + .82 * k / 24 for k in range(25)]
    forma([[(fianco(y), y) for y in ys] + [(-fianco(y + .3), y) for y in ys[::-1]]], tela, 0, .008, .003)
    for y, r in ((.435, .022), (-.415, .018)):
        tubi([[(-.42, y), (.42, y)]], bosco, .03, r)
        lampadine([(-.425, y), (.425, y)], ottone(), .03, r * 1.35)
    z, nero = .0145, vernice(tinta("#2a1710"), .02)
    testo("Il Cantafavole", LOBSTER, 0, .335, z, .69, vernice(tinta("#a3201c"), .02), "rilievo", .130)
    fondi = ("#7fb8d8", "#f0b84a", "#c96a4a", "#4a5a9a", "#8ab06a", "#d88a9a")
    disegni = (("caravel", "#5a2f14"), ("lion", "#a3541c"), ("castle", "#f3e3c0"), ("falling-star", "#ffe27a"), ("fox", "#b8451c"), ("queen-crown", "#ffe08a"))
    for i, (c, (nome, col)) in enumerate(zip(fondi, disegni)):
        x, y = -.235 + .235 * (i % 3), .150 - .235 * (i // 3)
        forma([rett(.222, .222, .003)], nero, z, .0008, .0003, x, y)
        forma([rett(.210, .210, .003)], materiale(tinta(c), 0, .8, scuro(tinta(c), .85), (6, 6, 6), .12), z + .0016, .0008, .0003, x, y)
        fig(nome, x, y, z + .0034, .165, vernice(tinta(col), .02), alt=.165, fondo=nero)
    sotto("libri · eventi", 0, -.285, z, .58, nero, alt=.062)
    for s in (-1, 1):
        tubi([[(s * .30, .455), (0, .492)]], vernice(tinta("#caa86a"), 0), .02, .006)


@insegna("real_della_via")
def f():
    """Un pezzo di strada, col nome dipinto per terra."""
    scena(tela=(3.2, 1.3))
    piega = lambda x: .115 * math.sin(x * 2.05)
    fascia_ = lambda a, b, x0=-1.55, x1=1.55, n=60: [(x0 + (x1 - x0) * k / n, a + piega(x0 + (x1 - x0) * k / n)) for k in range(n + 1)] + [(x1 + (x0 - x1) * k / n, b + piega(x1 + (x0 - x1) * k / n)) for k in range(n + 1)]
    asfalto = materiale(tinta("#4a4a4d"), 0, .95, tinta("#38383b"), (45, 45, 45), .20, .7)
    pietra_ = [materiale(tinta(c), 0, .85, scuro(tinta(c), .85), (6, 6, 6), .2, .4) for c in ("#e8d6ac", "#cdb482")]
    forma([fascia_(.40, -.42)], asfalto, 0, .03, .004)
    for a, b in ((.485, .405), (-.425, -.505)):                                        # i cordoli del marciapiede
        for i in range(16):
            u = 3.10 / 16
            forma([fascia_(a, b, -1.55 + u * i + .004, -1.55 + u * (i + 1) - .004, 4)], pietra_[i % 2], 0, .055, .006)
    z, bianco = .0385, materiale(tinta("#f2efe4", 1.1), 0, .8, sporco=.10, scrosta=((.06, .06, .062), .10))
    for y in (.345, -.355):
        pezzo([fascia_(y + .012, y - .012)], bianco, z)
    for s in (-1, 1):                                                                 # le strisce pedonali
        for i in range(6):
            y = .245 - .10 * i
            pezzo([fascia_(y + .030, y - .030, s * 1.30 - .13, s * 1.30 + .13, 6)], bianco, z)
    segui = lambda x, y: (x, y + piega(x))
    testo("Bar della Via", KAUSHAN, 0, .055, z, 2.12, materiale(tinta("#ffd23a", 1.3), 0, .7, sporco=.06), "rilievo", .42, piega=segui, grasso=.004)
    sotto("caffè · aperitivi", 0, -.245, z, 1.35, bianco, alt=.110, piega=segui)


@insegna("real_lo_sperone_bandiera")
def f():
    """Un boccale di legno con la schiuma, e lo sperone inchiodato davanti."""
    bandiera(.9, 1.)
    bosco, cerchi = legno(tinta("#9a6230"), tinta("#6e411a"), .18), materiale((.50, .48, .46), .7, .4, sporco=.25)
    for i in range(7):                                                                # le doghe
        a, b = -.33 + .60 * i / 7, -.33 + .60 * (i + 1) / 7
        k = lambda x, y: (x + .03) * (1 + .10 * (.22 - y)) - .03
        forma([[(k(a + .003, .25), .25), (k(b - .003, .25), .25), (k(b - .003, -.44), -.44), (k(a + .003, -.44), -.44)]], bosco, .004 * (i % 2), .035, .008)
    forma([curva([(.25, .16), (.38, .155), (.430, .05), (.430, -.18), (.38, -.30), (.27, -.31)]), curva([(.28, .085), (.335, .080), (.355, .02), (.355, -.15), (.33, -.215), (.28, -.225)])[::-1]], bosco, -.004, .03, .012)
    for y in (.185, -.375):
        w = .635 + .06 * (.22 - y)
        forma([rett(w, .062, .010)], cerchi, .040, .020, .005, -.03, y)
        lampadine([(-.03 + s * w * .42, y) for s in (-1, 1)], cerchi, .070, .012)
    schiuma = materiale(tinta("#fff6e2", 1.1), 0, .5, tinta("#f3e4c2"), (8, 8, 8), .03, .12)
    tondi = [(-.32, .29, .085), (-.20, .35, .10), (-.05, .37, .105), (.10, .345, .10), (.225, .29, .08), (-.03, .28, .12), (-.17, .27, .10), (.10, .27, .10)]
    goccia = [curva([(-.31, .30), (-.325, .16), (-.295, .06), (-.262, .14), (-.24, .28)]), curva([(.04, .30), (.05, .20), (.075, .13), (.105, .20), (.11, .30)])]
    forma(margine([cerchio(*c)[:-1] for c in tondi] + goccia, 0, .008, unione=True), schiuma, .060, .018, .020)
    z, crema = .0535, vernice(tinta("#ffedc4", 1.15), .02)
    testo("Lo", RYE, -.03, .085, z, .16, crema, "rilievo", .085)
    testo("Sperone", RYE, -.03, -.040, z, .56, crema, "rilievo", .135)
    oro = materiale((.86, .60, .22), .7, .28, sporco=.08)
    forma(margine(stella(-.03, -.215, .092, 8, .50, 90), 0, .004), oro, z, .012, .005)
    forma(disco(-.03, -.215, .020), cerchi, z + .022, .008, .004)
    for s in (-1, 1):
        forma([rett(.115, .020, .008)], oro, z, .010, .004, -.03 + s * .165, -.215)
        forma(disco(-.03 + s * .230, -.215, .022), oro, z, .010, .004)
    sotto("birre · panini", -.03, -.375, .0705, .42, vernice((.02, .02, .02), 0), alt=.044)


@insegna("real_il_pagliaio")
def f():
    """Una balla di paglia, con l'ago dentro."""
    scena(tela=(3.2, 1.1))
    r = random.Random(21)
    paglie = [vernice(tinta(c), .02) for c in ("#e8bc4a", "#d6a232", "#f3d276", "#b98422")]
    forma(margine([[(-1.46, -.40), (1.46, -.41), (1.47, .39), (-1.45, .41)]], 0, .05), materiale(tinta("#c8932e"), 0, .9, tinta("#a8741c"), (2, 40, 6), .15, .8), 0, .05, .02)
    fili = [[] for _ in paglie]
    for i in range(900):
        x, y, g, q = r.uniform(-1.42, 1.42), r.uniform(-.40, .40), r.gauss(0, 16), r.uniform(.05, .13)
        a = math.radians(g)
        fili[i % 4].append([(x - q * math.cos(a), y - q * math.sin(a)), (x + q * math.cos(a), y + q * math.sin(a))])
    for i in range(150):                                                              # quelle che scappano dai bordi
        s = r.choice((-1, 1))
        if i % 3:
            x, y, g = r.uniform(-1.42, 1.42), s * .41, s * r.uniform(25, 155)
        else:
            x, y, g = s * 1.45, r.uniform(-.36, .36), (0 if s > 0 else 180) + r.uniform(-40, 40)
        q, a = r.uniform(.03, .085), math.radians(g)
        fili[i % 4].append([(x, y), (x + q * math.cos(a), y + q * math.sin(a))])
    for i, (m, f_) in enumerate(zip(paglie, fili)):
        tubi(f_, m, .086 + .003 * i, .0048)
    spago = materiale(tinta("#7c3b1c"), 0, .9, tinta("#5e2a10"), (3, 60, 3), .1, .5)
    for x in (-1.08, 1.12):
        tubi([[(x + .010 * math.sin(k), -.44 + .88 * k / 20) for k in range(21)]], spago, .100, .018)
    scura = vernice(tinta("#5a2410"), .02)
    testo("Il Pagliaio", OLEO, 0, .055, .098, 1.86, scura, "rilievo", .44, contorno=(vernice(tinta("#fff2cf", 1.1), .03), .034))
    forma([rett(1.42, .165, .02)], legno(tinta("#6e4220"), tinta("#4a2a12"), .15), .09, .016, .006, 0, -.315)
    sotto("cucina salentina", 0, -.317, .1185, 1.12, vernice(tinta("#fff0cc", 1.1), 0), alt=.095)
    lama = materiale((.80, .81, .84), .75, .2, sporco=0)
    ago = [[(-.36, 0), (.24, .020), (.33, .026), (.36, 0), (.33, -.026), (.24, -.020)], curva([(.245, .0), (.28, .010), (.32, .0), (.28, -.010)])[::-1]]
    forma(sposta(gira(margine(ago, 0, .002), 52), 1.33, .20), lama, .12, .008, .004)
    a = (1.33 + .285 * math.cos(math.radians(52)), .20 + .285 * math.sin(math.radians(52)))
    tubi([curva([a, (a[0] - .10, a[1] - .02), (a[0] - .12, a[1] - .16), (a[0] - .02, a[1] - .30), (a[0] - .10, a[1] - .46), (a[0] - .02, a[1] - .60)], False)], vernice(tinta("#d8231a"), 0), .140, .007)


@insegna("real_corte_della_brace")
def f():
    """La graticola sulla brace accesa."""
    scena(tela=(3.2, 1.1))
    nero, r = ferro(), random.Random(9)
    forma([rett(2.86, .86, .10)], materiale((.030, .026, .024), .2, .8, sporco=.1), 0, .02, .010, -.13, 0)
    accesi = [materiale(c, 0, .9, d, (9, 9, 9), 0, .6, acceso=f_) for c, d, f_ in (((1, .20, .02), (.35, .03, .0), 1.6), ((1, .42, .06), (.6, .08, .0), 2.0), ((.28, .05, .02), (.05, .03, .03), .5))]
    for i in range(330):
        x, y = r.uniform(-1.50, 1.24), r.uniform(-.37, .37)
        q = r.uniform(.035, .070)
        giro = [(x + q * r.uniform(.7, 1.1) * math.cos(a * math.pi / 4), y + q * r.uniform(.7, 1.1) * math.sin(a * math.pi / 4)) for a in range(8)]
        forma([giro], accesi[i % 3], .030 + .00012 * i, .006, .008)
    ferro_ = materiale((.12, .12, .125), .8, .4, sporco=.15)
    forma(telaio(2.92, .92, .10, .050), ferro_, .10, .020, .010, -.13, 0)
    for i in range(23):
        x = -1.49 + 2.72 * i / 22
        tubi([[(x, -.42), (x, .42)]], ferro_, .118, .011)
    tubi([[(1.32, .13), (1.44, .10), (1.44, -.10), (1.32, -.13)]], ferro_, .118, .017)
    forma([rett(.15, .36, .06)], legno(tinta("#8a5228"), tinta("#5e3314"), .1), .09, .03, .018, 1.50, 0)
    forma([rett(2.52, .43, .03)], materiale((.022, .021, .022), .4, .5, (.05, .05, .052), (8, 8, 8), .05, .15), .130, .018, .006, -.13, .02)
    luce = materiale((1, .62, .22), 0, .5, (1, .40, .08), (3, 3, 3), 0, acceso=.55)
    testo("Corte della Brace", META, -.13, .080, .1605, 2.30, luce, "rilievo", .235)
    sotto("cucina salentina", -.13, -.140, .1605, 1.05, vernice(CREMA, 0), alt=.075)
    salsa = materiale(tinta("#8c3a1c"), 0, .25, tinta("#6a2410"), (9, 9, 9), .05, .2, lucido=.8)
    for x, y in ((-1.05, .325), (-.45, .325), (.15, .325), (.75, .325), (-.75, -.315), (-.13, -.315), (.49, -.315)):       # le salsicce
        g = r.uniform(-.02, .02)
        p = curva([(x - .20, y + g), (x, y + .025), (x + .20, y - g)], False)
        tubi([p], salsa, .135, .044)
        lampadine([p[0], p[-1]], salsa, .135, .044)
        for k in (-.11, 0, .11):
            tubi([[(x + k - .015, y - .022), (x + k + .015, y + .045)]], materiale((.05, .02, .01), 0, .8, sporco=0), .172, .006)


@insegna("real_del_campanile_bandiera")
def f():
    """Una campana appesa al suo ceppo di legno."""
    bandiera(.9, 1.)
    bronzo = materiale((.33, .18, .06), .72, .36, (.20, .17, .09), (4, 4, 4), .14, .12)
    chiaro = materiale((.86, .60, .26), .75, .28, sporco=.05)
    forma(margine([[(-.30, .47), (.30, .47), (.34, .36), (.22, .325), (-.22, .325), (-.34, .36)]], 0, .015), legno(tinta("#7a4c26"), tinta("#4e2d13"), .2), .02, .04, .012)
    for x in (-.17, .17):
        forma([rett(.045, .165, .008)], ferro(), .070, .010, .005, x, .395)
        lampadine([(x, .44), (x, .35)], ferro(), .095, .012)
    lampadine([(0, -.415)], ferro((.05, .05, .052)), .02, .062)
    corpo = specchia([(.0, .345), (.10, .340), (.185, .300), (.225, .22), (.240, .08), (.262, -.08), (.315, -.22), (.395, -.315), (.415, -.355), (.400, -.385)])
    c = curva(corpo[0][1:10], False)
    forma(margine([c + [(-x, y) for x, y in c[::-1]]], 0, .008), bronzo, .0, .03, .035)
    for y, w in ((.245, .425), (.215, .435), (-.262, .650), (-.318, .765)):
        forma([rett(w, .013, .006)], chiaro, .097, .006, .004, 0, y)
    z = .1005
    crema = vernice(tinta("#ffeebc", 1.2), 0)
    testo("Caffè del", OLEO, 0, .130, z, .36, crema, "rilievo", .105)
    testo("Campanile", OLEO, 0, -.015, z, .455, crema, "rilievo", .140)
    croce = [(-.013, .06), (.013, .06), (.013, .022), (.045, .022), (.045, -.004), (.013, -.004), (.013, -.06), (-.013, -.06), (-.013, -.004), (-.045, -.004), (-.045, .022), (-.013, .022)]
    forma([[(x, y - .175) for x, y in croce]], chiaro, z, .006, .002)
    sotto("caffè · souvenir", 0, -.290, .1005, .54, crema, alt=.033)


@insegna("real_santa_cristina")
def f():
    """La tovaglia a quadri, con il piatto grande apparecchiato."""
    scena(tela=(3.2, 1.3))
    lino = materiale(tinta("#f8f2e4", 1.1), 0, .9, tinta("#e8dfca"), (60, 60, 6), .10, .4)
    p, nx, ny = .127, 24, 7
    y0 = .035
    pizzo = [sposta([rett(nx * p + .03, ny * p + .03, .01)], 0, y0)[0]] + [cerchio(-nx * p / 2 + p * (i + .5), y0 - ny * p / 2, .078)[:-1] for i in range(nx)]
    forma(margine(pizzo, 0, .003, unione=True, meno=[cerchio(-nx * p / 2 + p * (i + .5), y0 - ny * p / 2 - .035, .018)[:-1] for i in range(nx)]), lino, 0, .008, .003)
    toni = {2: vernice(tinta("#c4281e"), .05), 1: vernice(tinta("#e88a80"), .05)}
    for quanto, m in toni.items():
        pezzo([[(x + p * (i - nx / 2 + .5), y + y0 + p * (j - ny / 2 + .5)) for x, y in rett(p - .001, p - .001, .001)] for i in range(nx) for j in range(ny) if (i % 2 == 0) + (j % 2 == 0) == quanto], m, .0145)
    ceramica = materiale(tinta("#fbf8ef", 1.1), 0, .12, tinta("#eeeae0"), (2, 2, 2), .05, lucido=1)
    forma([cerchio(0, .035, 1.12, .475, 90)[:-1]], ceramica, .016, .016, .016)
    blu = materiale(tinta("#1d3f94"), 0, .12, sporco=0, lucido=1)
    pezzo([cerchio(0, .035, 1.085, .445, 90)[:-1], cerchio(0, .035, 1.060, .420, 90)[:-1]], blu, .0645)
    forma([cerchio(0, .035, .965, .335, 90)[:-1]], ceramica, .055, .004, .010)
    for k in range(40):
        a = math.radians(9 * k)
        pezzo(disco(1.012 * math.cos(a), .035 + .378 * math.sin(a), .014), blu, .0645)
    z = .0805
    testo("Trattoria", KAUSHAN, 0, .215, z, .70, vernice(tinta("#a3201c"), 0), alt=.165)
    testo("Santa Cristina", LOBSTER, 0, .005, z, 1.66, blu, "rilievo", .30)
    sotto("cucina salentina", 0, -.210, z, .86, vernice(tinta("#a3201c"), 0), alt=.075)
    acciaio = materiale((.78, .78, .80), .8, .2, sporco=.05)
    denti = [(-1.38 + .034 * k, .38) for k in range(4)]
    forma(margine([[(x - .010, .10), (x + .010, .10), (x + .010, y), (x - .010, y)] for x, y in denti] + [curva([(-1.395, .16), (-1.265, .16), (-1.27, .07), (-1.315, .0), (-1.345, .0), (-1.39, .07)])] + [sposta([rett(.036, .42, .017)], -1.33, -.18)[0]], 0, .004, unione=True), acciaio, .018, .008, .006)
    forma(margine([curva([(1.30, .39), (1.375, .30), (1.385, .10), (1.375, -.03), (1.305, -.03)])] + [sposta([rett(.050, .36, .022)], 1.325, -.20)[0]], 0, .004, unione=True), acciaio, .018, .008, .006)


@insegna("real_civico_11_bandiera")
def f():
    """Un portone con due ante, e ogni anta è un 1."""
    bandiera(.9, 1.)
    sasso = materiale(tinta("#ead7aa"), 0, .85, tinta("#d0b47e"), (6, 6, 6), .26, .45)
    verde, scuro_ = materiale(tinta("#1f5a40"), 0, .35, tinta("#184a33"), (2, 9, 3), .16, .1, lucido=.4), materiale(tinta("#123c2a"), 0, .4, sporco=.1)
    fuori = [(-.40, -.47), (.40, -.47)] + cerchio(0, .10, .40, .37, 40, 0, 180)
    dentro = [(-.315, -.47), (.315, -.47)] + cerchio(0, .10, .315, .285, 40, 0, 180)
    forma(margine([fuori], 0, .006), sasso, 0, .012, .004)
    forma(margine([fuori], 0, .006, meno=[dentro]), sasso, .018, .028, .008)
    for i in range(1, 9):                                                             # i conci dell'arco
        a = math.radians(20 * i)
        tubi([[(.322 * math.cos(a), .10 + .292 * math.sin(a)), (.392 * math.cos(a), .10 + .362 * math.sin(a))]], materiale(tinta("#9a7e4e"), 0, .9, sporco=0), .0625, .003)
    forma(margine([[(-.055, .345), (.055, .345), (.075, .487), (-.075, .487)]], 0, .006), sasso, .05, .024, .008)
    vetro = materiale(tinta("#f6d98a"), 0, .1, tinta("#e8b850"), (3, 3, 3), 0, lucido=1, acceso=.35)
    forma([[(x * .97, y) for x, y in cerchio(0, .115, .315, .265, 40, 0, 180)]], vetro, .018, .004, .001)
    for a in (45, 90, 135):
        tubi([[(0, .115), (.30 * math.cos(math.radians(a)), .115 + .262 * math.sin(math.radians(a)))]], verde, .030, .009)
    forma([rett(.64, .045, .006)], verde, .018, .030, .006, 0, .100)
    oro = materiale((.88, .62, .22), .7, .26, sporco=.06)
    for s in (-1, 1):
        x = s * .158
        forma([rett(.305, .535, .006)], verde, .018, .016, .006, x, -.195)
        for y, h in ((.0, 0), (-.385, .115)):
            if h:
                forma(telaio(.225, h, .006, .016), scuro_, .046, .004, .002, x, y)
        lettera("1", ABRIL, x, -.140, .0465, .285, oro, "rilievo")
        lampadine([(s * .030, -.300)], oro, .062, .017)
    forma([rett(.80, .060, .010)], sasso, 0, .075, .008, 0, -.462)
    forma([cerchio(0, .205, .195, .082, 50)[:-1]], materiale(tinta("#fdf6e2", 1.1), 0, .12, sporco=.04, lucido=1), .034, .010, .006)
    testo("Civico", OLEO, 0, .205, .0565, .29, vernice(tinta("#14402c"), 0), "rilievo", .100)
    sotto("cucina salentina", 0, -.463, .0925, .56, vernice(tinta("#4a2c12"), 0), alt=.042)


@insegna("real_degli_orsetti")
def f():
    """Tre orsetti affacciati dietro una focaccia."""
    scena(tela=(3.2, 1.46))
    peli = [materiale(tinta(a), 0, .85, tinta(b), (14, 14, 14), .06, .3) for a, b in (("#8a5228", "#6e3e1a"), ("#c98a48", "#ad7232"), ("#e6c08a", "#d0a468"))]
    muso, nero, rosa = vernice(tinta("#f6e2bc"), .02), materiale((.02, .015, .012), 0, .15, sporco=0, lucido=1), vernice(tinta("#d8806a"), 0)
    for (x, y, r), pelo in zip(((-.98, .30, .295), (.06, .345, .325), (1.04, .25, .245)), peli):
        for s in (-1, 1):
            forma(disco(x + s * r * .72, y + r * .72, r * .34), pelo, 0, .012, .018)
            forma(disco(x + s * r * .72, y + r * .72, r * .17), rosa, .046, .003, .004)
        forma(disco(x, y, r, r * .92), pelo, .012, .025, .035)
        zz = .1075
        forma(disco(x, y - r * .26, r * .44, r * .34), muso, zz, .010, .012)
        forma(disco(x, y - r * .11, r * .16, r * .11), nero, zz + .030, .008, .010)
        pezzo(striscia([(x + r * .17 * math.sin(a / 5), y - r * .40 - r * .06 * math.cos(a / 5 * 1.0)) for a in range(-7, 8)], .016), nero, zz + .0345)
        lampadine([(x + s * r * .36, y + r * .16) for s in (-1, 1)], nero, zz + .004, r * .105)
        lampadine([(x + s * r * .36 + r * .035, y + r * .20) for s in (-1, 1)], vernice((1, 1, 1), 0), zz + .004 + r * .085, r * .032)
    r_ = random.Random(6)
    giro = [(1.42 * (abs(math.cos(a)))**.55 * (1 if math.cos(a) > 0 else -1) + r_.uniform(-.03, .03), -.235 + .30 * (abs(math.sin(a)))**.6 * (1 if math.sin(a) > 0 else -1) + r_.uniform(-.015, .015)) for a in (k * math.pi / 14 for k in range(28))]
    pane = materiale(tinta("#e2a64e"), 0, .85, tinta("#c17e2c"), (4, 4, 4), .16, .7)
    forma(margine([curva(giro)], 0, .02), pane, .125, .035, .035)
    z = .2305
    olio = materiale(tinta("#c98a34"), 0, .3, sporco=0, lucido=.8)
    for x, y in ((-1.30, -.06), (-1.34, -.30), (-1.16, -.44), (1.30, -.07), (1.33, -.31), (1.14, -.44), (-.55, -.47), (.55, -.47), (-.95, -.03), (.92, -.03)):
        forma(disco(x, y, .046, .036), olio, z, .0008, .0004)
    pomodoro, ros = materiale(tinta("#d8321f"), 0, .15, tinta("#b8220f"), (7, 7, 7), 0, lucido=1), vernice(tinta("#3f6b34"), 0)
    for x, y in ((-1.22, -.18), (1.21, -.19), (-1.24, -.40), (1.24, -.42)):
        forma(disco(x, y, .060, .052), pomodoro, z - .004, .006, .012)
    for (x, y, rr), pelo in zip(((-.98, .30, .295), (.06, .345, .325), (1.04, .25, .245)), peli):           # le zampe sul bordo
        for s in (-1, 1):
            forma(disco(x + s * rr * .62, .045, rr * .24, rr * .19), pelo, z - .01, .012, .016)
    testo("Focacceria", FREDOKA, .06, -.072, z, .74, vernice(tinta("#6e2a10"), .02), alt=.120)
    testo("degli Orsetti", FREDOKA, 0, -.275, z, 1.96, vernice(tinta("#6e2a10"), .02), "rilievo", .245, contorno=(vernice(tinta("#fff0cc", 1.1), .02), .014))
    sotto("cucina salentina", 0, -.452, z, .96, vernice(tinta("#6e2a10"), 0), alt=.072)


@insegna("real_salento_sogno_case")
def f():
    """La chiave di casa, con la casa al posto dell'anello."""
    scena(tela=(3.2, 1.3))
    oro = materiale((.85, .58, .20), .72, .26, (.72, .46, .13), (2, 2, 2), .08, .04)
    casa = [(-1.50, -.44), (-.72, -.44), (-.72, .14), (-.60, .14), (-.86, .37), (-.86, .56), (-.98, .56), (-.98, .475), (-1.11, .59), (-1.62 + .0, .14), (-1.50, .14)]
    casa = [(max(x, -1.57), y) for x, y in casa]
    porta = [(-1.20, -.32), (-1.02, -.32), (-1.02, -.05)] + cerchio(-1.11, -.05, .09, n=12, da=0, a=180) + [(-1.20, -.05)]
    finestre = [sposta([rett(.15, .15, .01)], x, .10)[0] for x in (-1.29, -.93)]
    forma(margine([casa], 0, .012, meno=[porta] + finestre + [cerchio(-1.11, .36, .062)[:-1]]), oro, 0, .045, .012)
    for x in (-1.29, -.93):
        tubi([[(x - .07, .10), (x + .07, .10)], [(x, .03), (x, .17)]], oro, .035, .009)
    forma([rett(2.22, .43, .03)], oro, .0, .055, .012, .42, .045)
    for x in (-.60, 1.47):
        forma([rett(.075, .53, .02)], oro, .0, .075, .012, x, .045)
    denti = [(.98, -.15), (1.42, -.15), (1.42, -.47), (1.33, -.47), (1.33, -.36), (1.27, -.36), (1.27, -.47), (1.17, -.47), (1.17, -.30), (1.09, -.30), (1.09, -.42), (.98, -.42)]
    forma(margine([denti], 0, .006), oro, .004, .040, .010)
    verde = materiale(tinta("#1f6a3a"), 0, .35, tinta("#185a2f"), (2, 2, 2), .10, lucido=.3)
    forma([rett(1.96, .345, .02)], verde, .0795, .003, .001, .435, .045)
    z, crema = .0850, vernice(tinta("#fff2cf", 1.15), .02)
    testo("Salento Sogno Case", FREDOKA, .435, .100, z, 1.86, crema, "rilievo", .20)
    sotto("case nel Salento", .435, -.070, z, 1.05, vernice(tinta("#ffd766"), 0), alt=.082)


@insegna("real_domo")
def f():
    """Una macchina fotografica: la prima O è l'obiettivo."""
    scena(tela=(3.2, 1.3))
    argento = materiale((.66, .66, .67), .7, .32, (.52, .52, .54), (1, 14, 4), .14)
    pelle = materiale((.030, .030, .034), 0, .8, (.055, .055, .060), (70, 70, 70), .08, .9)
    corpo = margine([[(-1.52, -.52), (1.52, -.52), (1.52, .33), (.26, .33), (.17, .52), (-.85, .52), (-.94, .33), (-1.52, .33)]], 0, .05)
    forma(corpo, argento, 0, .04, .014)
    forma([rett(3.00, .70, .02)], pelle, .055, .012, .006, 0, -.10)
    forma([rett(.26, .075, .02)], argento, 0, .05, .010, 1.12, .385)                      # lo scatto e la rotella
    forma([rett(.13, .05, .02)], materiale(tinta("#c4281e"), 0, .3, sporco=0), 0, .04, .008, 1.12, .44)
    forma([rett(.30, .085, .012)], argento, 0, .06, .010, -1.22, .385)
    for k in range(9):
        forma([rett(.012, .075, .003)], argento, .078, .004, .002, -1.345 + .031 * k, .385)
    vetro = materiale(tinta("#9ac8e8"), 0, .04, tinta("#5a8ab8"), (4, 4, 4), 0, lucido=1, acceso=.12)
    forma([rett(.40, .115, .02)], pelle, .060, .010, .004, -.34, .405)
    forma([rett(.33, .070, .012)], vetro, .078, .004, .002, -.34, .405)
    z, crema = .0795, vernice(tinta("#f8f2e2", 1.15), .02)
    cx, cy = -.36, -.06
    for r, q, m in ((.385, .10, argento), (.345, .12, pelle), (.300, .14, argento), (.270, .15, pelle)):
        forma(disco(cx, cy, r), m, z - .02 + (q - .10), .035, .010)
    for k in range(48):
        a = math.radians(7.5 * k)
        tubi([[(cx + .350 * math.cos(a), cy + .350 * math.sin(a)), (cx + .372 * math.cos(a), cy + .372 * math.sin(a))]], pelle, z + .038, .004)
    forma(disco(cx, cy, .205), materiale((.05, .10, .28), .2, .06, (.16, .05, .30), (3, 3, 3), 0, lucido=1), .165, .008, .010)
    for x, y, r in ((-.07, .08, .055), (.06, -.07, .030)):
        forma(disco(cx + x, cy + y, r, r * .8), vernice((1, 1, 1), 0), .1935, .0008, .0004)
    for c, x in (("D", -1.09), ("M", .43), ("O", 1.12)):
        lettera(c, COMFORTAA, x, -.02, z, .42, crema)
    for t, x in (("occhiali", -1.12), ("foto", .78)):
        sotto(t, x, -.360, z, .60, vernice(tinta("#ffcf5a"), 0), alt=.095)


@insegna("real_bacca")
def f():
    """Una ghirlanda di foglie e bacche."""
    scena(tela=(3.2, 1.1))
    crema = materiale(tinta("#f6ead0"), 0, .6, tinta("#ead9b2"), (3, 3, 3), .10, .08)
    ramo, r = legno(tinta("#7a5230"), tinta("#4e2f18"), .1), random.Random(4)
    forma([cerchio(0, 0, 1.36, .405, 90)[:-1]], crema, 0, .016, .008)
    giro = cerchio(0, 0, 1.37, .415, 120)
    tubi([giro, [(x * 1.008, y + .020 * math.sin(i * .5)) for i, (x, y) in enumerate(giro)]], ramo, .035, .012)
    verdi = [vernice(tinta(c), .04) for c in ("#3f7a3e", "#5b9440", "#2c5f38")]
    punti = lungo(giro[:-1], .088)
    for i, (x, y) in enumerate(punti):
        a = math.degrees(math.atan2(y / .415**2, x / 1.37**2))                          # verso fuori
        g = a + (-52 if i % 2 else 128) + r.uniform(-14, 14)
        foglia = [curva([(0, 0), (.055, .030), (.125, .012), (.165, 0), (.125, -.022), (.055, -.030)])]
        forma(sposta(gira(foglia, g), x, y), verdi[i % 3], .046 + .003 * (i % 4), .004, .005)
    rosso = materiale(tinta("#c81e2a"), 0, .14, tinta("#a01020"), (9, 9, 9), 0, lucido=1)
    for i, (x, y) in enumerate(lungo(giro[:-1], .36)):
        for k in range(3):
            a = k * 2.1 + i
            lampadine([(x * .985 + .042 * math.cos(a), y * .97 + .042 * math.sin(a))], rosso, .085, .040)
    z = .0325
    testo("BACCA", LILITA, 0, .060, z, 1.62, materiale(tinta("#b3182a"), 0, .3, sporco=.04, lucido=.5), "rilievo", .37, .05)
    sotto("cucina salentina", 0, -.215, z, 1.15, vernice(tinta("#2c5f38"), 0), alt=.095)


@insegna("real_arrostipizza")
def f():
    """Le lettere infilate nello spiedo, sopra la fiamma."""
    scena(tela=(3.2, 1.1))
    acciaio = materiale((.62, .62, .64), .8, .28, sporco=.12)
    nero = ferro()
    for s in (-1, 1):                                                                # le due forcelle
        tubi([[(s * 1.40, -.54), (s * 1.40, .02)], curva([(s * 1.40 - .085, .16), (s * 1.40 - .075, .04), (s * 1.40, .0), (s * 1.40 + .075, .04), (s * 1.40 + .085, .16)], False)], nero, .02, .022)
    y0 = .095
    tubi([[(-1.52, y0), (1.52, y0)]], acciaio, .042, .020)
    forma(margine([[(-1.60 + .03, y0), (-1.47, y0 + .045), (-1.47, y0 - .045)]], 0, .004), acciaio, .03, .012, .006)
    tubi([curva([(1.50, y0), (1.545, y0 + .01), (1.55, y0 + .16), (1.555, y0 + .20)], False)], acciaio, .045, .017)
    forma([rett(.075, .20, .03)], legno(tinta("#8a5228"), tinta("#5e3314"), .1), .03, .03, .012, 1.545, y0 + .27)
    r = random.Random(2)
    dorati = [materiale(tinta(a), 0, .22, tinta(b), (6, 6, 6), .05, .15, lucido=.8) for a, b in (("#e08a24", "#a8501a"), ("#d6761c", "#94401a"), ("#eba23a", "#b8601c"))]
    parola = "ARROSTIPIZZA"
    bruno = vernice(tinta("#4a1a0a"), 0)
    for i, (c, x, h, _) in enumerate(in_fila(parola, LILITA, 2.60, .42, .040)):
        lettera(c, LILITA, x, y0 + .015 * (-1)**i, .030, h, dorati[i % 3], "scatola", gradi=r.uniform(-4, 4), contorno=(bruno, .015))
    fuoco = [materiale(c, 0, .5, d, (3, 3, 3), 0, acceso=1.1) for c, d in (((1, .22, .02), (1, .10, .01)), ((1, .58, .06), (1, .36, .03)))]
    for i in range(27):
        x, h = -1.25 + 2.50 * i / 26, r.uniform(.13, .22)
        for k, (q, m) in enumerate(((1., fuoco[0]), (.55, fuoco[1]))):
            lingua = curva([(0, h * q), (.030 * q, h * .55 * q), (.052 * q, h * .18 * q), (.030 * q, 0), (-.030 * q, 0), (-.050 * q, h * .22 * q), (-.018 * q, h * .52 * q)])
            forma(sposta(gira([lingua], r.uniform(-9, 9)), x, -.400), m, .0 + .012 * k + .0012 * (i % 4), .006, .003)
    forma([rett(2.70, .155, .03)], materiale(tinta("#7a1f12"), 0, .4, tinta("#5e130a"), (3, 3, 3), .12), .030, .022, .006, 0, -.465)
    sotto("pizze · rustici · panzerotti", 0, -.467, .0650, 1.95, vernice(tinta("#ffe0a0", 1.1), 0), alt=.100)


@insegna("real_galenica_leccese")
def f():
    """Una foglia di salvia con le gocce."""
    scena(tela=(3.2, 1.1))
    verde = materiale(tinta("#6f9a62"), 0, .55, tinta("#557f4c"), (7, 7, 7), .10, .35)
    su = [(-1.32, .02), (-1.12, .24), (-.72, .42), (-.20, .49), (.36, .46), (.86, .33), (1.24, .15), (1.54, -.03)]
    giu = [(1.24, -.19), (.84, -.33), (.34, -.44), (-.22, -.48), (-.74, -.42), (-1.12, -.24)]
    r = random.Random(3)
    lembo = curva(su + giu)
    dentato = [(x + .010 * math.sin(i * 1.9), y + .010 * math.cos(i * 1.7)) for i, (x, y) in enumerate(lembo)]
    forma(margine([dentato], 0, .008), verde, 0, .030, .014)
    z, chiara = .0590, materiale(tinta("#a9c98f"), 0, .5, sporco=.04)
    gambo = curva([(-1.56, -.14), (-1.42, -.03), (-1.30, .005), (-.6, .012), (.4, .0), (1.44, -.025)], False)
    tubi([gambo[:18]], chiara, .035, .026)
    for i in range(7):                                                                # le vene, sopra e sotto la scritta
        x = -1.02 + .27 * i
        alto = .43 - .30 * abs(x + .05)**2.2 / 2.2
        for s in (-1, 1):
            tubi([curva([(x - .02, s * .245), (x + .07, s * (.245 + (alto - .245) * .6)), (x + .17, s * max(.255, alto - .05))], False)], chiara, z - .001, .006)
    scura = vernice(tinta("#14371f"), .02)
    testo("Galenica Leccese", SANSITA, .02, .065, z, 2.20, scura, "rilievo", .33, contorno=(vernice(tinta("#f3f3da", 1.1), .03), .020))
    sotto("cosmesi · casa", .02, -.205, z, 1.00, scura, alt=.095)
    goccia_ = materiale(tinta("#e6f4ea", 1.1), 0, .03, tinta("#bfdcc6"), (6, 6, 6), 0, lucido=1)
    for x, y, q in ((-1.21, .10, .034), (-1.17, -.12, .027), (1.28, .05, .030), (1.22, -.13, .024), (1.40, -.03, .018), (-.84, -.30, .032), (.80, .28, .026), (.66, -.30, .022)):
        forma(disco(x, y, q, q * .85), goccia_, z, .002, .014)
        pezzo(disco(x - q * .3, y + q * .35, q * .28, q * .2), vernice((1, 1, 1), 0), z + .0305)


@insegna("real_vento_quattro")
def f():
    """Una girandola a quattro pale fra le due parole."""
    scena(tela=(3.2, 1.3))
    turchese, bianco = materiale(tinta("#0f8f9c"), 0, .3, tinta("#0b7c88"), (2, 2, 2), .10, lucido=.4), vernice(BIANCO, .06)
    forma([rett(.050, .80, .02)], legno(tinta("#e2b878"), tinta("#c08f4e"), .1), -.01, .03, .008, .0 - .105, -.15)
    cx, cy = -.105, .125
    coppie = [("#f2b81e", "#c98a08"), ("#e8452c", "#b52a14"), ("#2f8fd0", "#17639c"), ("#4fae4a", "#2f8030")]
    for i, (a, b) in enumerate(coppie):
        davanti, dietro = (materiale(tinta(c), 0, .3, sporco=.05, lucido=.5) for c in (a, b))
        pala = [curva([(.0, .0), (.17, -.075), (.37, -.030), (.455, .10)], False) + [(.30, .27), (.10, .20)]]
        piega = [[(.0, .0), (.455, .10), (.30, .27), (.15, .19)]]
        forma(sposta(gira(margine(pala, 0, .006), 90 * i + 12), cx, cy), dietro, .020 + .002 * i, .010, .004)
        forma(sposta(gira(margine(piega, 0, .014), 90 * i + 12), cx, cy), davanti, .046 + .002 * i, .010, .006)
    forma(disco(cx, cy, .055), bianco, .080, .014, .010)
    forma(disco(cx, cy, .022), turchese, .113, .008, .005)
    bordo = (vernice(tinta("#f8f6ee", 1.1), .04), .028)
    testo("VENTO", TITAN, -1.055, .125, 0, .92, turchese, "scatola", .27, contorno=bordo)
    testo("QUATTRO", TITAN, .965, .125, 0, 1.14, turchese, "scatola", .27, contorno=bordo)
    for t, x, w in (("telefonia", -1.055, .80), ("internet", .965, .74)):
        forma([rett(w, .150, .072)], turchese, 0, .018, .006, x, -.170)
        sotto(t, x, -.172, .0305, w - .16, bianco, alt=.092)


@insegna("real_coniglio_s")
def f():
    """Un fumetto con le orecchie."""
    scena(tela=(3.2, 1.46))
    verde, chiaro = materiale(tinta("#5fae1e"), 0, .3, tinta("#4f9a14"), (2, 2, 2), .10, lucido=.4), vernice(tinta("#fbf8ee", 1.1), .05)
    rosa, scuro_ = vernice(tinta("#f0a0ac"), 0), vernice(tinta("#2f6a08"), .05)
    ritta = curva([(-.115, -.02), (-.150, .22), (-.105, .44), (-.02, .515), (.065, .44), (.110, .22), (.090, -.02)])
    piegata = curva([(-.10, -.02), (-.13, .20), (-.06, .37), (.10, .42), (.27, .33), (.38, .16), (.36, .08), (.25, .13), (.14, .20), (.10, .16), (.09, -.02)])
    for o, x, g, dentro in ((ritta, -.30, 7, .042), (piegata, .20, -4, .044)):
        s = sposta(gira(margine([o], 0, .01), g), x, .185)
        forma(margine(s, .024), scuro_, .0, .012, .004)
        forma(s, chiaro, .014, .020, .010)
        forma(margine(s, -dentro, .012), rosa, .054, .002, .002)
    fumetto = margine([[(x, y - .105) for x, y in rett(2.92, .66, .30)], [(-1.02, -.36), (-.62, -.36), (-1.18, -.555)]], 0, .012, unione=True)
    forma(margine(fumetto, .030), scuro_, .040, .016, .005)
    forma(fumetto, chiaro, .058, .018, .008)
    forma(margine(fumetto, -.040, .010), verde, .080, .012, .004)
    coda = margine([cerchio(1.43 + .055 * math.cos(a), -.02 + .055 * math.sin(a), .058, n=14)[:-1] for a in (k * math.pi / 4 for k in range(8))], 0, .006, unione=True)
    forma(coda, chiaro, .100, .012, .016)
    z = .1005
    testo("CONIGLIO'S", LILITA, -.03, -.045, z, 2.22, chiaro, "rilievo", .33, .03)
    sotto("smartphone · ricariche", -.03, -.310, z, 1.40, chiaro, alt=.088)


@insegna("real_ponento")
def f():
    """Una cassetta piena di frutta."""
    scena(tela=(3.2, 1.46))
    asse, r = legno(tinta("#d8a862"), tinta("#b07c3c"), .25), random.Random(14)
    liscia = lambda a, b, l=.7: materiale(tinta(a), 0, .25, tinta(b), (5, 5, 5), .03, .1, lucido=l)
    frutti = {"arancia": (liscia("#f08a1c", "#e0760c"), .135), "mela": (liscia("#d02a20", "#a81a14", 1), .130), "limone": (liscia("#f6d22c", "#e8bc14"), .115), "pomodoro": (liscia("#e23a20", "#c82a12", 1), .120), "melanzana": (liscia("#3d1a4c", "#2a0f38", 1), .125), "pera": (liscia("#b8c23c", "#9aa628"), .125)}
    verde, bruno = vernice(tinta("#3f7a35"), 0), vernice(tinta("#5a3a1c"), 0)
    dietro = ["mela", "limone", "arancia", "melanzana", "pera", "pomodoro", "arancia", "limone", "mela", "pera"]
    davanti = ["arancia", "pomodoro", "mela", "limone", "arancia", "melanzana", "pera", "pomodoro", "limone", "arancia", "mela"]
    for fila, y0, z0, passo in ((dietro, .420, .10, .270), (davanti, .245, .16, .262)):
        for i, f_ in enumerate(fila):
            m, q = frutti[f_]
            x, y = (i - (len(fila) - 1) / 2) * passo, y0 + r.uniform(-.02, .03)
            if f_ == "melanzana":
                for k in range(6):
                    lampadine([(x - .10 + .040 * k, y - .02 + .018 * k)], m, z0, q * (1 - .06 * k))
                forma(sposta(gira([curva([(0, .06), (.05, .03), (.03, 0), (.05, -.03), (0, -.06), (-.02, 0)])], 20), x + .150, y + .085), verde, z0 + .06, .006, .004)
            elif f_ == "limone":
                for k in (-1, 0, 1):
                    lampadine([(x + .052 * k, y + .010 * k)], m, z0, q * (1 if k == 0 else .72))
            elif f_ == "pera":
                for k in range(5):
                    lampadine([(x + .014 * k, y + .036 * k)], m, z0, q * (1 - .12 * k))
                tubi([[(x + .06, y + .19), (x + .085, y + .245)]], bruno, z0, .008)
            else:
                lampadine([(x, y)], m, z0, q)
                if f_ == "mela":
                    tubi([[(x, y + .075), (x + .015, y + .155)]], bruno, z0 + .06, .008)
                    forma(sposta(gira([curva([(0, 0), (.05, .025), (.10, 0), (.05, -.025)])], 25), x + .015, y + .130), verde, z0 + .08, .003, .004)
                if f_ == "pomodoro":
                    for k in range(5):
                        forma(sposta(gira([curva([(0, .010), (.035, .012), (.058, 0), (.035, -.012), (0, -.010)])], 72 * k + 18), x, y + .035), verde, z0 + q * .93, .003, .003)
    for x in (-1.44, 0, 1.44):
        forma([rett(.115, .70, .010)], asse, .10, .05, .008, x, -.200)
    forma([rett(3.10, .355, .012)], asse, .250, .03, .008, 0, -.055)
    forma([rett(3.10, .200, .012)], asse, .250, .03, .008, 0, -.420)
    chiodo = materiale((.45, .44, .42), .7, .5, sporco=.2)
    lampadine([(x, y) for x in (-1.44, 1.44) for y in (.05, -.16, -.375, -.465)], chiodo, .294, .012)
    z, scura = .2965, vernice(tinta("#1f5a2c"), .05)
    testo("Ponento", RYE, 0, -.055, z, 1.95, scura, "rilievo", .27)
    sotto("frutta · verdura", 0, -.420, z, 1.40, scura, alt=.120)


@insegna("real_zona_libera")
def f():
    """La sbarra della frontiera, alzata, col cartello appeso."""
    scena(tela=(3.2, 1.1))
    sale = 3.2
    k = math.tan(math.radians(sale))
    bianco, rosso = materiale(tinta("#f4f1e6", 1.05), 0, .4, tinta("#dcd8ca"), (3, 3, 3), .22), materiale(tinta("#c8241c"), 0, .4, tinta("#a81a14"), (3, 3, 3), .20)
    nero = ferro()
    y0 = lambda x: .370 + k * (x + .10)
    forma([rett(.27, .92, .02)], materiale(tinta("#3b4046"), 0, .5, tinta("#2c3035"), (3, 3, 3), .30), -.02, .05, .010, -1.35, -.085)
    for i in range(6):
        forma([rett(.155, .018, .005)], nero, .049, .002, .001, -1.35, -.40 + .040 * i)
    n, a = 14, -1.56
    u = 3.10 / n
    for i in range(n):
        x0, x1 = a + u * i, a + u * (i + 1)
        d = .030
        forma([[(x0 - d + .001, y0(x0) - .062), (x1 - d - .001, y0(x1) - .062), (x1 + d - .001, y0(x1) + .062), (x0 + d + .001, y0(x0) + .062)]] if 0 < i < n - 1 else margine([[(x0 - (d if i else 0), y0(x0) - .062), (x1 - (d if i < n - 1 else 0), y0(x1) - .062), (x1 + (d if i < n - 1 else 0), y0(x1) + .062), (x0 + (d if i else 0), y0(x0) + .062)]], -.001, .004), bianco if i % 2 else rosso, .045, .030, .008)
    forma(disco(-1.35, y0(-1.35), .085), materiale((.5, .5, .52), .7, .4, sporco=.2), .092, .016, .008)
    for x in (-.72, 1.02):                                                            # le catene
        for i in range(5):
            forma([cerchio(x, y0(x) - .075 - .036 * i, .010 if i % 2 else .020, .024, 16)[:-1]] + ([] if i % 2 else [cerchio(x, y0(x) - .075 - .036 * i, .010, .014, 16)[:-1]]), nero, .060 + .003 * (i % 2), .006, .003)
    forma([[(x + .15, y - .165) for x, y in rett(2.40, .60, .035)]], materiale(tinta("#2a2f36"), 0, .4, tinta("#1f2329"), (2, 2, 2), .20, .05), .040, .022, .008)
    pezzo([[(x + .15, y - .165) for x, y in q] for q in telaio(2.30, .50, .025, .016)], bianco, .0785)
    testo("ZONA LIBERA", OSWALD, .15, -.105, .0785, 1.98, bianco, "rilievo", .265, .03, 700)
    sotto("cucina salentina", .15, -.325, .0785, 1.20, materiale(tinta("#ff8a7a"), 0, .4, sporco=0), alt=.090)


@insegna("real_bestie_house")
def f():
    """Un osso di tre metri."""
    scena(tela=(3.2, 1.1))
    osso = materiale(tinta("#f6ebcf", 1.05), 0, .5, tinta("#e6d3a4"), (3, 3, 3), .14, .15)
    sagoma_ = margine([sposta([rett(2.40, .58, .02)], 0, 0)[0]] + [cerchio(s * 1.265, t * .235, .285, .265, 40)[:-1] for s in (-1, 1) for t in (-1, 1)], 0, .02, unione=True)
    dolce = margine(margine(sagoma_, .035), -.035, .02)
    forma(margine(dolce, .022), materiale(tinta("#6b3b1c"), 0, .6, sporco=.1), -.004, .012, .004)
    forma(dolce, osso, .012, .025, .030)
    z = .0985
    bruno, arancio = vernice(tinta("#5a2d12"), .02), vernice(tinta("#e0862a"), 0)
    testo("BESTIE HOUSE", LILITA, 0, .075, z, 2.04, bruno, "rilievo", .28, .02)
    sotto("tutto per gli animali", 0, -.175, z, 1.45, bruno, alt=.100)
    for x, y, g, q in ((-1.30, .23, 25, 1.), (-1.24, -.22, -15, .85), (1.31, .22, -20, .9), (1.24, -.23, 15, 1.)):             # le impronte
        for (px, py, rx, ry) in ((0, -.030, .058, .046), (-.066, .030, .021, .029), (-.024, .066, .021, .030), (.024, .066, .021, .030), (.066, .030, .021, .029)):
            pezzo(sposta(gira(disco(px * q, py * q, rx * q, ry * q), g), x, y), arancio, z)


@insegna("real_viva_minerva")
def f():
    """Lo scaffale: una lettera sul dorso di ogni libro, e la civetta in mezzo."""
    scena(tela=(3.2, 1.3))
    asse = legno(tinta("#8a5228"), tinta("#5a3014"), .2)
    oro = materiale((.86, .60, .22), .6, .3, sporco=.05)
    forma([rett(3.12, .175, .012)], asse, 0, .10, .010, 0, -.445)
    sotto("libri · eventi", 0, -.447, .1205, 1.10, vernice(tinta("#ffe0a0", 1.1), 0), alt=.105)
    colori = ["#7c1a22", "#1d3f5e", "#2c5a34", "#8a5a1c", "#4a2456", "#7c1a22", "#1f5a5c", "#a34a1c", "#26346a", "#3f5a2a", "#8a1f2c"]
    alte = [.80, .72, .86, .76, .82, .74, .88, .78, .84, .72, .80]
    larga, base = .232, -.350
    for i, c in enumerate("VIVAMINERVA"):
        x, h = -1.42 + .238 * i + (.42 if i > 3 else 0), alte[i]
        w = larga - .012 * (i % 3)
        pelle = materiale(tinta(colori[i]), 0, .45, scuro(tinta(colori[i]), .78), (5, 5, 5), .14, .2, lucido=.2)
        forma([rett(w - .024, h, .020)], pelle, .0, .04, .014, x, base + h / 2)
        for y in (.055, .085, h - .055, h - .085, h * .5 - .175, h * .5 + .175):
            pezzo([rett(w - .008, .009, .003)], oro, .0675, x=x, y=base + y)
        lettera(c, ABRIL, x, base + h * .5, .0675, .235, oro, "rilievo", .185)
        for y in (.155, h - .150):
            pezzo(stella(x, base + y, .020, 4, .4), oro, .0675) if h > .78 else None
    cx = -1.42 + .238 * 3 + .33
    fig("owl", cx, base + .225, .03, .32, materiale(tinta("#c98a3a"), 0, .5, tinta("#a86a22"), (9, 9, 9), .05), alt=.44, stile="rilievo", fondo=vernice(tinta("#3a1d0c"), 0))


@insegna("real_muscarda")
def f():
    """Un panzerotto fritto, col bordo pizzicato."""
    scena(tela=(3.2, 1.3))
    fritto = materiale(tinta("#e09a3c"), 0, .5, tinta("#b8661c"), (4, 4, 4), .08, .6, lucido=.4)
    orlo = materiale(tinta("#c97a26"), 0, .5, tinta("#98500f"), (6, 6, 6), .06, .5, lucido=.3)
    arco_ = lambda k, a: (k * 1.40 * math.cos(a), -.42 + k * .90 * math.sin(a)**.88)
    giro = [arco_(1., math.pi * t / 60) for t in range(61)]
    for i, (x, y) in enumerate(p for p in lungo(giro, .150) if p[1] > -.40):              # le pieghe, una per una
        a = math.degrees(math.atan2((y + .42) / .81, x / 1.96))
        forma(sposta(gira([curva([(-.10, -.070), (.055, -.085), (.125, -.01), (.070, .060), (-.10, .060)])], a), x, y), orlo, .006 + .004 * (i % 2), .020, .020)
    forma(margine([giro + [(-1.30, -.50), (1.30, -.50)]], -.015, .05), fritto, .025, .030, .050)
    z, r = .1555, random.Random(5)
    bolla = materiale(tinta("#f0b85a"), 0, .5, tinta("#d08a30"), (9, 9, 9), 0, .3, lucido=.4)
    for i in range(60):
        a, q = r.uniform(.12, 3.02), r.uniform(.30, .90)
        x, y = arco_(q, a)
        if y > .245 or abs(x) > 1.02 and y > -.40:
            forma(disco(x, y, r.uniform(.012, .034), r.uniform(.010, .026)), bolla, z - .004, .001, .006)
    rosso, crema = vernice(tinta("#a81d14"), .02), vernice(tinta("#fff0cc", 1.1), .02)
    testo("Rosticceria", OLEO, 0, .165, z + .001, .92, rosso, alt=.165)
    testo("Muscarda", LOBSTER, 0, -.075, z + .001, 1.86, rosso, "rilievo", .36, contorno=(crema, .026))
    sotto("pizze · rustici · panzerotti", 0, -.375, z + .001, 1.82, vernice(tinta("#5a1c0c"), 0), alt=.095)


@insegna("real_muscara")
def f():
    """La crema che cola su una cialda."""
    scena(tela=(3.2, 1.46))
    cialda = materiale(tinta("#d9a052"), 0, .7, tinta("#bd7f30"), (4, 4, 4), .10, .3)
    riga = materiale(tinta("#b87a2c"), 0, .7, tinta("#a0661e"), (4, 4, 4), .06)
    forma([[(x, y - .125) for x, y in rett(2.92, .84, .07)]], cialda, 0, .035, .012)
    fili = []
    for i in range(-14, 15):
        for s in (-1, 1):
            x0, x1 = i * .20 - s * .42, i * .20 + s * .42
            a, b = max(-1.42, min(x0, x1)), min(1.42, max(x0, x1))
            if b > a:
                y = lambda x: -.125 + s * (x - i * .20)
                fili.append([(a, max(-.525, min(.28, y(a)))), (b, max(-.525, min(.28, y(b))))])
    tubi(fili, riga, .058, .010)
    rosa = materiale(tinta("#f08aa6"), 0, .20, tinta("#e5708f"), (2, 2, 2), .03, lucido=1)
    sopra = curva([(-1.52, .22), (-1.40, .46), (-1.10, .55), (-.78, .53), (-.52, .62), (-.12, .66), (.24, .60), (.60, .63), (.98, .53), (1.30, .52), (1.50, .33), (1.53, .18)], False)
    gocce = [(1.50, .02, .16), (1.31, -.30, 0), (1.13, -.02, 0), (.94, -.20, 0), (.76, -.08, 0), (.52, -.13, 0), (.24, -.07, 0), (-.06, -.12, 0), (-.34, -.07, 0), (-.62, -.15, 0), (-.86, -.05, 0), (-1.06, -.26, 0), (-1.25, -.02, 0), (-1.42, -.40, 0), (-1.54, .0, 0)]
    sotto_ = []
    for i, (x, y, _) in enumerate(gocce):
        if i % 2:                                                                     # la goccia: tonda in fondo
            sotto_ += [(x + .062, y + .10), (x + .052, y + .015), (x, y - .035), (x - .052, y + .015), (x - .062, y + .10)]
        else:
            sotto_.append((x, y))
    forma(margine([curva([p for p in sopra[::6]] + sotto_)], 0, .012), rosa, .060, .030, .030)
    z, crema = .1510, vernice(tinta("#fff6e4", 1.15), .02)
    testo("Cremeria", YESTER, -.02, .455, z, .84, crema, alt=.20, grasso=.003)
    testo("Muscara", YESTER, -.02, .165, z, 1.86, crema, "rilievo", .42, grasso=.006)
    rosso = materiale(tinta("#c4142a"), 0, .1, tinta("#960a1c"), (6, 6, 6), 0, lucido=1)
    lampadine([(1.06, .565)], rosso, .12, .100)
    tubi([curva([(1.06, .64), (1.09, .70), (1.17, .715)], False)], vernice(tinta("#3f6b2c"), 0), .14, .009)
    r, colori = random.Random(2), [vernice(tinta(c), 0) for c in ("#ffe27a", "#7fd6c2", "#ffffff", "#8a4fd0")]
    for i in range(46):
        x, y = r.uniform(-1.40, 1.36), r.uniform(.02, .50)
        if abs(x) > 1.02 and not (x > .90 and y > .42):
            pezzo(gira([rett(.052, .015, .006)], r.uniform(0, 180)), colori[i % 4], z, x=x, y=y)
    forma([rett(1.76, .145, .070)], vernice(tinta("#3f9c84"), .06), .060, .020, .006, .0, -.415)
    sotto("gelati · spumoni · creme", 0, -.417, .0930, 1.48, crema, alt=.085)


@insegna("real_stazione_bandiera")
def f():
    """L'orologio della stazione."""
    bandiera(.9, 1.)
    verde, bianco = ferro((.018, .055, .038)), materiale(tinta("#fbf7ea", 1.1), 0, .2, tinta("#efe8d4"), (2, 2, 2), .06, lucido=.6, acceso=.12)
    nero, cx, cy = vernice((.02, .02, .022), 0), 0, .130
    for r, z, a in ((.345, 0, .05), (.318, .028, .04)):
        forma([cerchio(cx, cy, r, n=72)[:-1], cerchio(cx, cy, .285, n=72)[:-1]], verde, z, a, .010)
    forma(disco(cx, cy, .292), bianco, .0, .030, .004)
    z = .0385
    for i in range(60):
        a, l, w = math.radians(6 * i), .055 if i % 5 == 0 else .020, .018 if i % 5 == 0 else .006
        pezzo(gira([sposta([rett(l, w, .002)], .262 - l / 2, 0)[0]], 6 * i), nero, z, x=cx, y=cy)
    for g, l, w in ((90 - 304, .150, .030), (90 - 48, .215, .020)):                       # le 10 e 8
        lancia = [(-.045, -w * .5), (l * .72, -w * .62), (l, 0), (l * .72, w * .62), (-.045, w * .5)]
        forma(margine(sposta(gira([lancia], g), cx, cy), 0, .003), nero, z + .004 + (.008 if w < .025 else 0), .003, .002)
    tubi([[(0, cy), (.225 * math.cos(math.radians(-60)), cy + .225 * math.sin(math.radians(-60)))]], materiale(tinta("#d8231a"), 0, .4, sporco=0), .066, .0045)
    forma(disco(cx, cy, .022), materiale(tinta("#d8231a"), 0, .4, sporco=0), .066, .010, .004)
    for s in (-1, 1):                                                                 # le due mensole di ghisa
        tubi([curva([(s * .30, -.045), (s * .37, -.10), (s * .395, -.20)], False), curva([(s * .22, -.17), (s * .30, -.13), (s * .345, -.20)], False)], verde, .03, .011)
    forma(margine([[(-.07, .455), (.07, .455), (.045, .495), (-.045, .495)]], 0, .004), verde, .0, .04, .006)
    forma([rett(.86, .270, .025)], verde, .030, .028, .008, 0, -.330)
    pezzo(sposta(telaio(.815, .225, .015, .006), 0, -.330), materiale((.86, .60, .22), .5, .3, sporco=0), .0745)
    crema = vernice(tinta("#fff3d6", 1.15), .02)
    testo("Bar Stazione", OSWALD, 0, -.300, .0745, .72, crema, "rilievo", .125, .02, 700)
    sotto("caffè · cornetti · pasticciotti", 0, -.412, .0745, .70, crema, alt=.036)


@insegna("real_ginnastica")
def f():
    """Il bilanciere, che si piega dal peso."""
    scena(tela=(3.2, 1.1))
    acciaio = materiale((.66, .66, .68), .8, .25, sporco=.08)
    y0 = lambda x: -.050 - .085 * (x / 1.5)**2
    tubi([[(-1.55 + 3.10 * k / 40, y0(-1.55 + 3.10 * k / 40)) for k in range(41)]], acciaio, .05, .026)
    gomma = [materiale(tinta(a), 0, .55, tinta(b), (6, 6, 6), .10, .1) for a, b in (("#1c1d22", "#2a2b30"), ("#c4281e", "#a81d15"), ("#f0b41e", "#d99c0c"))]
    for s in (-1, 1):
        g = -s * 6.5
        for x, h, w, m in ((1.20, .82, .085, gomma[0]), (1.305, .72, .075, gomma[1]), (1.395, .52, .060, gomma[2])):
            forma(sposta(gira([rett(w, h, .025)], g), s * x, y0(x)), m, .0, .10, .012)
        forma(sposta(gira([rett(.050, .13, .012)], g), s * 1.462, y0(1.462)), acciaio, .02, .06, .008)
    blu, bianco = materiale(tinta("#1d4fb0"), 0, .3, tinta("#1a429a"), (2, 2, 2), .08, lucido=.4), vernice(BIANCO, .04)
    segui = lambda x, y: (x, y - .085 * (x / 1.5)**2)
    testo("Caffè Ginnastica", OLEO, 0, .235, 0, 2.10, blu, "scatola", .42, contorno=(bianco, .032), piega=segui)
    forma([rett(1.96, .165, .080)], blu, .0, .018, .006, 0, -.300)
    sotto("sali e tabacchi · caffè", 0, -.302, .0305, 1.66, bianco, alt=.105)


@insegna("real_dak")
def f():
    """Le lettere dentro al carrello."""
    scena(tela=(3.2, 1.46))
    verde, filo_ = materiale(tinta("#17502f"), 0, .35, tinta("#114226"), (2, 2, 2), .10, lucido=.3), materiale((.60, .60, .62), .8, .28, sporco=.12)
    # la spesa che spunta dietro
    pane = materiale(tinta("#d8923e"), 0, .6, tinta("#a8621c"), (6, 6, 6), .05, .3)
    for x, g in ((.93, 68), (1.08, 60)):
        forma(sposta(gira([rett(.74, .115, .055)], g), x, .33), pane, .0, .02, .022)
        for k in range(4):
            pezzo(sposta(gira([[(-.02 + .15 * k - .15, -.035), (.02 + .15 * k - .15, -.035), (.06 + .15 * k - .15, .035), (.02 + .15 * k - .15, .035)]], g), x, .33), vernice(tinta("#f3d29a"), 0), .0645)
    for x, h, a, b in ((-.72, .62, "#f4f1e6", "#1f6fb8"), (.60, .58, "#e8452c", "#f6efe0")):
        forma(margine([[(x - .13, 0), (x + .13, 0), (x + .13, h - .10), (x + .07, h), (x - .07, h), (x - .13, h - .10)]], 0, .008), materiale(tinta(a), 0, .5, sporco=.08), -.03, .03, .008)
        pezzo([[(x - .125, h - .20), (x + .125, h - .20), (x + .125, h - .14), (x - .125, h - .14)]], vernice(tinta(b), 0), .0165)
    foglia_ = vernice(tinta("#4f9a3a"), .03)
    for k in range(5):
        tubi([curva([(-.20 + .03 * k, .15), (-.26 + .07 * k, .45), (-.36 + .13 * k, .66)], False)], foglia_, .0, .020)
    su, giu, alto, basso = (-1.12, 1.40), (-.92, 1.16), .360, -.300
    lato = lambda t: ((su[0] + (giu[0] - su[0]) * t, alto + (basso - alto) * t), (su[1] + (giu[1] - su[1]) * t, alto + (basso - alto) * t))
    forma([[(su[0], alto), (su[1], alto), (giu[1], basso), (giu[0], basso)]], materiale(tinta("#f7f4ea", 1.05), 0, .5, tinta("#e8e4d6"), (3, 3, 3), .10), .02, .020, .006)
    tubi([list(lato(t)) for t in (1/6, 2/6, 3/6, 4/6, 5/6)] + [[(su[0] + (su[1] - su[0]) * k / 14, alto), (giu[0] + (giu[1] - giu[0]) * k / 14, basso)] for k in range(1, 14)], filo_, .056, .006)
    tubi([[(su[0], alto), (su[1], alto), (giu[1], basso), (giu[0], basso), (su[0], alto)]], filo_, .060, .018)
    tubi([curva([(su[0], alto), (-1.24, .50), (-1.40, .55), (-1.50, .55)], False), curva([(giu[0], basso), (-1.00, -.36), (-.88, -.405), (-.5, -.415), (1.20, -.415)], False)], filo_, .05, .020)
    tubi([[(-1.56, .55), (-1.40, .55)]], materiale(tinta("#c4281e"), 0, .3, sporco=0), .052, .030)
    for x in (-.80, 1.12):
        forma(disco(x, -.478, .072), ferro(), .03, .025, .008)
        forma(disco(x, -.478, .028), filo_, .070, .008, .004)
    testo("DAK", ARCHIVO, .13, .055, .070, 1.62, verde, "scatola", .43, .06, contorno=(vernice(BIANCO, .03), .024))
    forma([rett(1.76, .140, .03)], verde, .062, .014, .005, .13, -.255)
    sotto("spesa di tutti i giorni", .13, -.257, .0865, 1.50, vernice(BIANCO, 0), alt=.088)


@insegna("real_il_loggiato")
def f():
    """Una balaustra di pietra coi vasi."""
    scena(tela=(3.2, 1.46))
    sasso = materiale(tinta("#ecdcb6"), 0, .85, tinta("#d3bb8a"), (5, 5, 5), .30, .5)
    forma([rett(3.14, .075, .012)], sasso, 0, .13, .010, 0, .285)
    forma([rett(3.02, .330, .008)], sasso, 0, .09, .010, 0, .085)
    forma([rett(3.14, .055, .012)], sasso, 0, .12, .010, 0, -.100)
    forma([rett(3.14, .150, .012)], sasso, 0, .11, .010, 0, -.470)
    prof = curva([(.050, -.125), (.056, -.150), (.030, -.170), (.034, -.200), (.066, -.270), (.070, -.310), (.044, -.360), (.034, -.375), (.056, -.392)], False)
    for i in range(12):                                                                 # i balaustrini
        x = -1.200 + 2.40 * i / 11
        forma(sposta(margine(specchia(prof), 0, .002), x, 0), sasso, .010, .040, .018)
    for s in (-1, 1):
        forma([rett(.230, .30, .008)], sasso, 0, .10, .010, s * 1.440, -.260)
        vaso = curva([(.115, .600), (.125, .575), (.085, .560), (.100, .490), (.080, .420), (.036, .385), (.045, .360), (.078, .335)], False)
        forma(sposta(margine(specchia(vaso), 0, .003), s * 1.400, 0), materiale(tinta("#c2643a"), 0, .8, tinta("#a84f2a"), (3, 3, 3), .25, .3), .030, .030, .018)
        for k in range(9):                                                              # l'agave
            g = 90 + (k - 4) * 21
            l = .165 - .010 * abs(k - 4)
            x0 = s * 1.400
            foglia = [(0, -.016), (l * .6, -.018), (l, 0), (l * .6, .018), (0, .016)]
            p = gira([foglia], g)
            p = [[(max(-1.585, min(1.585, x + x0)), y + .580) for x, y in a] for a in p]
            forma(margine(p, 0, .004), vernice(tinta("#6f9a72" if k % 2 else "#558060"), .04), .05 + .004 * (k % 3), .006, .004)
    scura = materiale(tinta("#6e3a14"), .2, .45, tinta("#55290a"), (4, 4, 4), .10)
    testo("IL LOGGIATO", CINZEL, 0, .085, .1105, 2.35, scura, "rilievo", .235, .03, 800)
    sotto("cucina salentina", 0, -.472, .1305, 1.35, scura, alt=.098)


@insegna("real_non_solo_selfie")
def f():
    """Il rullino, con una parola per fotogramma."""
    scena(tela=(3.2, 1.1))
    onda = lambda x: .030 * math.sin(x * 2.6 + .8)
    xs = [-1.30 + 2.86 * k / 60 for k in range(61)]
    buchi = []
    for i in range(23):
        x = -.92 + 2.42 * i / 22
        for s in (-1, 1):
            buchi.append(sposta([rett(.052, .066, .014)], x, s * .400 + onda(x))[0][::-1])
    pellicola = materiale((.045, .028, .020), 0, .16, (.070, .040, .025), (2, 2, 2), .06, lucido=1)
    forma([[(x, .485 + onda(x)) for x in xs] + [(x, -.485 + onda(x)) for x in xs[::-1]]] + buchi, pellicola, .010, .008, .003)
    z = .0245
    foto = [("NON", .56, "#2f8fd0", "#fdf6e6"), ("SOLO", .66, "#f0b41e", "#5a2410"), ("SELFIE", .82, "#e2503a", "#fff4dc")]
    x = -.97
    for t, w, c, c2 in foto:
        cx = x + w / 2
        storta = lambda aa, cx=cx: [[(p + cx, q + .045 + onda(p + cx)) for p, q in margine_] for margine_ in aa]
        lati = [(-w / 2 + w * k / 10, .255) for k in range(11)] + [(w / 2 - w * k / 10, -.255) for k in range(11)]
        pezzo(storta([lati]), materiale(tinta(c), 0, .2, scuro(tinta(c), .85), (2, 2, 2), .05, lucido=1, acceso=.10), z)
        testo(t, LILITA, cx, .045, z + .0018, w - .10, vernice(tinta(c2), .02), "rilievo", .30, piega=lambda p, q, cx=cx: (p, q + onda(p + cx)))
        x += w + .035
    w = 1.525 - x                                                                     # l'ultimo fotogramma: la faccia
    cx = x + w / 2
    pezzo([[(cx + p, .045 + q + onda(cx + p)) for p, q in [(-w / 2 + w * k / 8, .255) for k in range(9)] + [(w / 2 - w * k / 8, -.255) for k in range(9)]]], materiale(tinta("#59b36a"), 0, .2, sporco=.05, lucido=1, acceso=.10), z)
    yy = .045 + onda(cx)
    forma(disco(cx, yy, .165), materiale(tinta("#ffd23a"), 0, .3, sporco=0, lucido=.5), z + .002, .006, .004)
    nero = vernice(NERO, 0)
    pezzo(disco(cx - .055, yy + .045, .020, .028), nero, z + .017)
    pezzo(striscia([(cx + .025, yy + .040), (cx + .055, yy + .060), (cx + .088, yy + .040)], .018), nero, z + .017)
    pezzo([cerchio(cx, yy - .030, .080, .070, 20, 180, 360)], nero, z + .017)
    forma([curva([(cx + .000, yy - .060), (cx + .060, yy - .060), (cx + .066, yy - .125), (cx + .030, yy - .150), (cx - .004, yy - .120)])], materiale(tinta("#e2503a"), 0, .3, sporco=0), z + .019, .002, .001)
    testo("stampe · fototessere", POPPINS, .28, -.285, z, 1.65, materiale(tinta("#ffb43a"), 0, .4, sporco=0, acceso=.25), alt=.088, spazio=.05, piega=lambda p, q: (p, q + onda(p + .28)), grasso=.0012)
    giallo, m = materiale(tinta("#f2b81e"), 0, .3, tinta("#e0a20c"), (2, 9, 2), .10, lucido=.5), materiale((.10, .10, .11), .6, .35, sporco=.05)
    forma([rett(.44, .90, .02)], giallo, .0, .06, .045, -1.27, 0)
    for y in (-.485, .485):
        forma([rett(.54, .075, .02)], m, .0, .09, .030, -1.27, y * .985)
    forma([rett(.040, .90, .010)], m, .02, .11, .012, -1.005, 0)
    pezzo([rett(.50, .20, .004)], vernice(tinta("#c4281e"), 0), .1505, x=-1.27, y=-.22)
    testo("36", ARCHIVO, -1.27, .13, .1505, .34, vernice(tinta("#1c1a18"), 0), "rilievo", .24)
    sotto("FOTO", -1.27, -.22, .1525, .36, vernice(CREMA, 0), alt=.105)


@insegna("real_la_guglia")
def f():
    """Le guglie di pietra leccese sopra il nome."""
    scena(tela=(3.2, 1.46))
    sasso = materiale(tinta("#ecd8a8"), 0, .85, tinta("#d0b27a"), (6, 6, 6), .28, .55)
    ombra = materiale(tinta("#a8824a"), 0, .9, sporco=.1)

    def guglia(x, y, h, w):
        """Dado, due piani sempre più stretti con le cornici, cuspide e palla."""
        zeta, pezzi = .020, [(0, .16, 1.), (.19, .20, .74), (.42, .17, .52)]
        for a, b, k in pezzi:
            forma([rett(w * k, h * b, .006)], sasso, zeta, .035, .008, x, y + h * (a + b / 2))
            forma([rett(w * k * 1.22, h * .030, .005)], sasso, zeta, .055, .008, x, y + h * (a + b + .012))
            if k < 1:
                forma([[(x - w * k * .22, y + h * (a + .03)), (x + w * k * .22, y + h * (a + .03))] + cerchio(x, y + h * (a + b * .58), w * k * .22, h * b * .20, 10, 0, 180)], ombra, zeta + .0515, .001, .0005)
            for s in (-1, 1):
                lampadine([(x + s * w * k * .52, y + h * (a + b + .050))], sasso, zeta + .035, w * .060)
        forma(margine([[(x - w * .20, y + h * .615), (x + w * .20, y + h * .615), (x + w * .035, y + h * .92), (x - w * .035, y + h * .92)]], 0, .004), sasso, zeta, .035, .010)
        lampadine([(x, y + h * .945)], sasso, zeta + .03, w * .085)
    for x, h, w in ((-1.30, .47, .24), (-.72, .66, .30), (0, .92, .42), (.72, .66, .30), (1.30, .47, .24)):
        guglia(x, -.215, h, w)
    cresta = [(-1.52, -.30)] + [(-1.52 + 3.04 * k / 80, -.165 + .045 * abs(math.cos(k / 80 * 10 * math.pi))) for k in range(81)] + [(1.52, -.30)]
    forma(margine([cresta], 0, .004), sasso, .012, .040, .008)
    forma([rett(3.10, .400, .012)], sasso, .030, .062, .010, 0, -.345)
    z, rosso = .1125, vernice(tinta("#8c1c12"), .04)
    testo("Pizzeria", PLAYFAIR, -1.00, -.300, z, .74, rosso, "dipinta", .170)
    testo("La Guglia", ABRIL, .46, -.300, z, 1.62, rosso, "rilievo", .285)
    sotto("cucina salentina", -1.00, -.450, z, .74, rosso, alt=.060)


@insegna("real_desper")
def f():
    """Il cartellino del prezzo, con lo spago."""
    scena(tela=(3.2, 1.3))
    blu, giallo = materiale(tinta("#1f2f7a"), 0, .35, tinta("#192868"), (2, 2, 2), .12, lucido=.3), materiale(tinta("#ffcf1e"), 0, .35, tinta("#f0ba0c"), (2, 2, 2), .10, lucido=.3)
    cart = lambda q=0.: margine([[(-1.50, -.17), (-1.23, -.42), (1.45, -.42), (1.45, .42), (-1.23, .42), (-1.50, .17)]], q, .045, meno=[cerchio(-1.235, 0, .072, n=30)[:-1]])
    forma(sposta(gira(cart(), 5.5), .04, .02), giallo, 0, .016, .005)
    forma(gira(cart(), -1.2), blu, .030, .020, .006)
    z = .0625
    pezzo(gira(margine([[(-1.50, -.17), (-1.23, -.42), (1.45, -.42), (1.45, .42), (-1.23, .42), (-1.50, .17)]], -.045, .03) + margine([[(-1.50, -.17), (-1.23, -.42), (1.45, -.42), (1.45, .42), (-1.23, .42), (-1.50, .17)]], -.062, .03), -1.2), giallo, z)
    forma([cerchio(-1.235, .026, .105, n=40)[:-1], cerchio(-1.235, .026, .070, n=40)[:-1]], materiale((.72, .72, .74), .8, .25, sporco=.05), .058, .010, .006)
    spago = materiale(tinta("#e8d2a0"), 0, .9, tinta("#c8a868"), (40, 40, 5), .05, .5)
    tubi([curva([(-1.235, .03), (-1.33, .20), (-1.28, .42), (-1.10, .56), (-.90, .59)], False), curva([(-1.235, .03), (-1.16, .24), (-1.08, .42), (-.94, .54), (-.78, .55)], False)], spago, .085, .015)
    bianco = vernice(BIANCO, .03)
    testo("DESPER", COMFORTAA, .13, .085, z, 1.98, bianco, "rilievo", .34, .03, grasso=.014, gradi=-1.2)
    testo("spesa di tutti i giorni", POPPINS, .125, -.225, z, 1.62, giallo, alt=.115, spazio=.04, gradi=-1.2, grasso=.0012)
    forma(margine(stella(1.285, .215, .105), 0, .005), giallo, z, .010, .005)


@insegna("real_riva")
def f():
    """Un cannolo gigante."""
    scena(tela=(3.2, 1.1))
    r = random.Random(16)
    crema = materiale(tinta("#fff6e2", 1.1), 0, .45, tinta("#f2e4c4"), (6, 6, 6), .02, .2)
    scorza = materiale(tinta("#cf8a3a"), 0, .5, tinta("#94521a"), (3.4, 3.4, 3.4), .06, .55, lucido=.4)
    orlo = materiale(tinta("#a8621f"), 0, .55, tinta("#7c3f10"), (5, 5, 5), .05, .5)
    for s in (-1, 1):                                                                # la ricotta che esce, coi pistacchi
        for x, y, q in ((1.24, .16, .175), (1.26, -.14, .175), (1.36, .02, .185), (1.20, .0, .20)):
            lampadine([(s * x, y + .02)], crema, .05, q)
    pist = [vernice(tinta(c), .02) for c in ("#7fa83a", "#5f8a24", "#a3c25a")]
    for i in range(70):
        s = r.choice((-1, 1))
        x, y = r.uniform(1.30, 1.51), r.uniform(-.24, .28)
        if (x - 1.33)**2 / .20**2 + (y - .02)**2 / .27**2 < 1:
            forma(sposta(gira([rett(.044, .026, .008)], r.uniform(0, 180)), s * x, y), pist[i % 3], .215 + .0008 * i % .012, .006, .004)
    for s in (-1, 1):
        lampadine([(s * 1.42, .22)], materiale(tinta("#d0182a"), 0, .1, tinta("#a00c1c"), (5, 5, 5), 0, lucido=1), .20, .075)
    # il tubo: più largo ai capi, con la falda in diagonale
    prof = lambda x: .385 + .060 * (x / 1.2)**2
    xs = [-1.17 + 2.34 * k / 40 for k in range(41)]
    forma(margine([[(x, prof(x) + .02) for x in xs] + [(x, -prof(x) + .02) for x in xs[::-1]]], -.06, .02), scorza, .06, .03, .065)
    for s in (-1, 1):
        tubi([curva([(s * 1.17, .455), (s * 1.225, .25), (s * 1.215, .0), (s * 1.225, -.22), (s * 1.17, -.415)], False)], orlo, .16, .034)
    falda = curva([(-1.10, -.330), (-.70, -.395), (-.10, -.365), (.50, -.300), (1.12, -.335)], False)
    tubi([falda], orlo, .200, .014)
    z = .2235
    bolla = materiale(tinta("#e2a552"), 0, .5, tinta("#b8702a"), (9, 9, 9), 0, .3, lucido=.4)
    for i in range(60):
        x, y = r.uniform(-1.08, 1.08), r.choice((-1, 1)) * r.uniform(.06, .36) + .02
        if abs(x) > .72:
            forma(disco(x, y, r.uniform(.012, .034), r.uniform(.010, .026)), bolla, z - .003, .001, .005)
    zucchero = vernice((1, .98, .94), 0)
    for i in range(80):
        x, y = r.uniform(-1.12, 1.12), r.uniform(.26, .40)
        pezzo(disco(x, y, r.uniform(.003, .008)), zucchero, z + .001)
    bruno = vernice(tinta("#5a1f0a"), .02)
    testo("Pasticceria", OLEO, 0, .235, z, .92, vernice(tinta("#fff2d2", 1.15), 0), alt=.145)
    testo("Riva", LOBSTER, 0, -.015, z, 1.20, vernice(tinta("#fff2d2", 1.15), .02), "rilievo", .36, contorno=(bruno, .024))
    sotto("pasticciotti · dolci salentini", 0, -.270, z, 1.62, vernice(tinta("#fff2d2", 1.15), 0), alt=.082)


@insegna("real_conat")
def f():
    """Cinque buste della spesa, una lettera per busta."""
    scena(tela=(3.2, 1.46))
    verde, scuro_, bianco = materiale(tinta("#2b9a4a"), 0, .6, tinta("#23863e"), (5, 5, 5), .10, .2), materiale(tinta("#1a6a30"), 0, .6, tinta("#155826"), (5, 5, 5), .10, .2), materiale(tinta("#f8f5ea", 1.05), 0, .7, tinta("#e9e4d2"), (5, 5, 5), .08, .2)
    pane, foglia_ = materiale(tinta("#d8923e"), 0, .6, tinta("#a8621c"), (6, 6, 6), .05, .3), vernice(tinta("#5fae3a"), .02)
    arancio, r = materiale(tinta("#ee7a1c"), 0, .4, tinta("#d86408"), (9, 9, 9), .03), random.Random(3)
    for i, c in enumerate("CONAT"):
        x, bianca = -1.24 + .62 * i, i % 2 == 1
        g = (-1.5, 1.2, -.8, 1.6, -1.2)[i]
        if i == 0:                                                                     # il pane
            for d, a in ((-.10, 96), (.06, 82)):
                forma(sposta(gira([rett(.66, .100, .048)], a), x + d, .36), pane, .0, .012, .020)
        if i == 1:                                                                     # le carote
            for d in (-.11, 0, .11):
                forma(margine([[(x + d - .045, .42), (x + d + .045, .42), (x + d + .03, .20), (x + d - .03, .20)]], 0, .02), arancio, .0, .012, .010)
                for k in (-1, 0, 1):
                    tubi([curva([(x + d, .42), (x + d + .025 * k, .52), (x + d + .06 * k, .60)], False)], foglia_, .012, .009)
        if i == 2:                                                                     # le mele
            lampadine([(x - .12, .37), (x + .10, .385), (x - .01, .46)], materiale(tinta("#d02a20"), 0, .15, tinta("#a81a14"), (5, 5, 5), 0, lucido=1), .0, .095)
        if i == 3:                                                                     # il cavolo
            for k in range(7):
                forma(disco(x - .16 + .053 * k, .38 + .05 * math.sin(k * 1.05), .075, .085), vernice(tinta("#6fb84a" if k % 2 else "#4f9a34"), .02), .004 * (k % 3), .006, .010)
        if i == 4:                                                                     # il latte e l'olio
            forma([rett(.17, .52, .012)], materiale(tinta("#f4f6f8"), 0, .4, sporco=.05), .0, .02, .006, x - .09, .33)
            pezzo([rett(.165, .07, .003)], vernice(tinta("#1f6fb8"), 0), .0335, x=x - .09, y=.50)
            forma(margine([curva([(x + .10 + p, q) for p, q in ((-.035, .60), (.035, .60), (.036, .50), (.075, .40), (.075, .2), (-.075, .2), (-.075, .40), (-.036, .50))])], 0, .004), materiale(tinta("#9aa82a"), 0, .1, sporco=0, lucido=1), .0, .012, .012)
        busta = [(-.255, .30), (.255, .30), (.275, -.33), (-.275, -.33)]
        m = bianco if bianca else verde
        forma(sposta(gira(margine([busta], 0, .012), g), x, 0), m, .034 + .003 * (i % 2), .028, .012)
        zz = .0895
        pezzo(sposta(gira([[(-.250, .285), (.250, .285), (.252, .245), (-.252, .245)]], g), x, 0), verde if bianca else scuro_, zz)
        manico = curva([(-.125, .265), (-.120, .40), (-.055, .475), (.055, .475), (.120, .40), (.125, .265)], False)
        tubi(sposta(gira([manico], g), x, 0), verde if bianca else scuro_, zz + .004, .014)
        lampadine([p for p in sposta(gira([[(-.125, .265), (.125, .265)]], g), x, 0)[0]], materiale((.7, .7, .72), .7, .3, sporco=0), zz + .012, .018)
        lettera(c, COMFORTAA, x, -.045, zz, .33, verde if bianca else bianco, "rilievo", .40, gradi=g, contorno=(verde if bianca else bianco, .010))
    forma([rett(2.10, .155, .075)], scuro_, .0, .018, .006, 0, -.455)
    sotto("spesa di tutti i giorni", 0, -.457, .0305, 1.72, bianco, alt=.102)


@insegna("real_valle_del_re")
def f():
    """Un tappo di sughero marchiato a fuoco, col cavatappi."""
    scena(tela=(3.2, 1.1))
    sughero, r = materiale(tinta("#cf9a5c"), 0, .95, tinta("#b07c3e"), (9, 9, 9), .12, .8), random.Random(11)
    acciaio = materiale((.72, .72, .74), .85, .22, sporco=.05)
    giri = [(1.02 + .40 * k / 60, .115 * math.sin(k / 60 * 5.2 * math.pi)) for k in range(61)]
    tubi([giri], acciaio, .05, .022)
    tubi([curva([(1.42, .115 * math.sin(5.2 * math.pi)), (1.45, .02), (1.50, 0)], False)], acciaio, .05, .024)
    forma([curva([(1.455, .43), (1.535, .44), (1.575, .33), (1.550, .15), (1.575, .0), (1.550, -.15), (1.575, -.33), (1.535, -.44), (1.455, -.43), (1.445, -.30), (1.465, -.12), (1.445, .0), (1.465, .12), (1.445, .30)])], legno(tinta("#7a4422"), tinta("#4e2810"), .1), .03, .03, .020)
    forma([rett(2.44, .74, .03)], sughero, .0, .03, .070, -.30, 0)
    pori = materiale(tinta("#6e4420"), 0, 1., tinta("#51300f"), (9, 9, 9), 0)
    for i in range(150):
        x, y = r.uniform(-1.50, .90), r.uniform(-.40, .40)
        if abs(y) > .335 or x < -1.40 or x > .80 or r.random() < .30:
            w, h = r.uniform(.006, .034), r.uniform(.003, .010)
            pezzo(sposta(gira(disco(0, 0, w, h), r.uniform(-12, 12)), x, y), pori, .1705 - (.030 * max(0, abs(y) - .37) / .03 if abs(y) > .37 else 0))
    z, bruciato = .1712, materiale(tinta("#4a2008"), 0, .9, tinta("#331404"), (12, 12, 12), 0, .2)
    fig("queen-crown", -1.18, .09, z, .42, bruciato)
    for s in (-1, 1):
        tubi([curva([(-1.18 + s * .02, -.29), (-1.18 + s * .13, -.25), (-1.18 + s * .19, -.13)], False)], bruciato, z - .004, .008)
        for k in range(4):
            pezzo(sposta(gira([curva([(0, 0), (.035, .016), (.075, 0), (.035, -.016)])], 90 - s * 60 + s * 12 * k), -1.18 + s * (.075 + .038 * k), -.27 + .032 * k), bruciato, z)
    testo("Cantine", OLEO, .015, .225, z, .74, bruciato, alt=.165)
    testo("Valle del Re", ABRIL, .015, -.015, z, 1.62, bruciato, "rilievo", .30)
    sotto("prodotti tipici", .015, -.255, z, 1.00, bruciato, alt=.095)


@insegna("real_fiorentina_bandiera")
def f():
    """Un fiasco impagliato."""
    bandiera(.9, 1.)
    vetro = materiale(tinta("#1f4a2a"), 0, .05, tinta("#143a1e"), (3, 3, 3), 0, lucido=1)
    paglia = [materiale(tinta(a), 0, .85, tinta(b), (3, 30, 3), .10, .6) for a, b in (("#e2b660", "#c8953a"), ("#d2a048", "#b07c28"))]
    corpo = curva([(.0, -.485), (.20, -.480), (.335, -.40), (.395, -.24), (.385, -.06), (.300, .085), (.170, .175), (.085, .250), (.068, .340), (.066, .425), (0, .430)], False)
    forma(margine(specchia([p for p in corpo[::-1] if p[0] > .004]), 0, .006), vetro, .0, .03, .035)
    pezzo(striscia([(-.115, .185), (-.062, .27), (-.050, .40)], .020), vernice((.75, .9, .75), 0), .1005)
    forma([rett(.150, .034, .012)], vetro, .02, .06, .012, 0, .405)
    forma([rett(.100, .070, .012)], materiale(tinta("#cf9a5c"), 0, .95, tinta("#b07c3e"), (15, 15, 15), .05, .6), .02, .04, .012, 0, .455)
    pti = sorted((p[1], p[0]) for p in corpo)

    def largo(y):
        i = min(max(sum(p[0] < y for p in pti), 1), len(pti) - 1)
        (y0, x0), (y1, x1) = pti[i - 1], pti[i]
        return x0 + (x1 - x0) * (y - y0) / ((y1 - y0) or 1)

    for i in range(19):                                                               # le corde di paglia, una sull'altra
        y = -.462 + .0295 * i
        w = largo(y) + .012
        tubi([[(w * math.sin(a * math.pi / 24), y - .014 * math.cos(a * math.pi / 24)) for a in range(-12, 13)]], paglia[i % 2], .092 + .001 * (i % 2), .0185)
    for x in (-.80, -.40, .40, .80):
        tubi([[(x * (largo(-.462 + .53 * k / 16) + .004), -.462 + .53 * k / 16) for k in range(17)]], paglia[1], .112, .012)
    forma([rett(.60, .335, .02)], materiale(tinta("#fbf0d2", 1.1), 0, .7, tinta("#eedcae"), (4, 4, 4), .10), .124, .004, .002, 0, -.205)
    z, rosso = .1325, vernice(tinta("#7c1424"), .02)
    pezzo(sposta(telaio(.565, .300, .014, .005), 0, -.205), rosso, z)
    testo("Cantina", OLEO, 0, -.115, z, .28, rosso, alt=.068)
    testo("Fiorentina", OLEO, 0, -.205, z, .49, rosso, "rilievo", .105)
    sotto("vini del Salento", 0, -.305, z, .42, vernice(tinta("#3a1a10"), 0), alt=.042)


@insegna("real_pizza_follia")
def f():
    """Il tendone del circo."""
    scena(tela=(3.2, 1.46))
    rosso, crema = materiale(tinta("#cc2a1e"), 0, .7, tinta("#b01f14"), (3, 3, 3), .10, .1), materiale(tinta("#fbf0d4", 1.05), 0, .7, tinta("#ecdcb4"), (3, 3, 3), .12, .1)
    oro, blu = materiale(tinta("#ffcf2e"), .1, .3, sporco=0), materiale(tinta("#1d3f94"), 0, .4, tinta("#183580"), (2, 2, 2), .10)
    n, cima, largo, giu = 14, (0, .600), 1.50, .060
    curvo = lambda x, t: (x * (.055 + .945 * t**1.45), cima[1] + (giu - cima[1]) * t)           # dal colmo alla gronda, un po' insellato
    for i in range(n):
        a, b = -largo + 2 * largo * i / n, -largo + 2 * largo * (i + 1) / n
        ts = [k / 16 for k in range(17)]
        forma(margine([[curvo(a, t) for t in ts] + [curvo(b, t) for t in ts[::-1]]], -.001, .001), rosso if i % 2 else crema, .010, .020, .003)
    for i in range(n):                                                               # la balza
        a = -largo - .04 + (2 * largo + .08) * i / n
        b = a + (2 * largo + .08) / n
        forma([[(a, giu + .035), (b, giu + .035), (b, giu - .065)] + cerchio((a + b) / 2, giu - .065, (b - a) / 2, .060, 12, 0, -180) + [(a, giu - .065)]], crema if i % 2 else rosso, .090, .012, .003)
        lampadine([((a + b) / 2, giu - .150)], oro, .100, .015)
    tubi([[(-1.55, giu + .035), (1.55, giu + .035)]], oro, .105, .013)
    tubi([[(0, .58), (0, .72)]], ferro(), .02, .008)
    forma(margine([[(.004, .725), (.004, .640), (.175, .672)]], 0, .003), blu, .02, .008, .002)
    for s in (-1, 1):
        tubi([[(s * 1.47, .09), (s * 1.47, .235)]], ferro(), .02, .007)
        forma(margine([[(s * 1.465, .235), (s * 1.465, .160), (s * 1.335, .197)]], 0, .003), oro, .02, .008, .002)
    forma([rett(2.96, .52, .015)], blu, .020, .040, .008, 0, -.285)
    z, r = .0765, random.Random(6)
    parola, colori = "PIZZA FOLLIA", [materiale(tinta(c), 0, .35, sporco=.03, lucido=.4) for c in ("#ffcf2e", "#ff6a4a", "#fbf0d4", "#6fd0c4")]
    for i, (c, x, h, _) in enumerate(in_fila(parola, TITAN, 2.66, .285, .035)):
        if c != " ":
            lettera(c, TITAN, x, -.255 + .022 * (-1)**i, z, h, colori[i % 4], gradi=(-7, 6, -4, 8, -6, 0, 7, -6, 5, -7, 6, -5)[i])
    sotto("cucina salentina", 0, -.490, z, 1.35, crema, alt=.078)


@insegna("real_eurospan")
def f():
    """Lo scoppio dell'offerta, come sui volantini."""
    scena(tela=(3.2, 1.46))
    rosso, giallo, bianco = materiale(tinta("#d8231c"), 0, .3, tinta("#c01a14"), (2, 2, 2), .08, lucido=.4), materiale(tinta("#ffd21e"), 0, .3, tinta("#f4bc08"), (2, 2, 2), .08, lucido=.4), vernice(BIANCO, .02)
    r, n = random.Random(17), 30
    lunghi = [r.uniform(.94, 1.) for _ in range(n)]
    scoppio = lambda rx, ry, k, da=0.: [[((rx * lunghi[i // 2 % n] if i % 2 == 0 else rx * k) * math.cos(math.pi * i / n + da), .055 + (ry * lunghi[i // 2 % n] if i % 2 == 0 else ry * k) * math.sin(math.pi * i / n + da)) for i in range(2 * n)]]
    forma(margine(scoppio(1.56, .650, .84), 0, .006), giallo, 0, .018, .005)
    forma(margine(scoppio(1.47, .575, .86, .105), 0, .006), rosso, .030, .020, .006)
    z = .0625
    testo("EUROSPAN", RACING, 0, .105, z, 2.28, bianco, "scatola", .42, .01, contorno=(vernice(tinta("#6e0c08"), 0), .026), gradi=3.2)
    testo("spesa di tutti i giorni", POPPINS, .03, -.225, z, 1.62, giallo, alt=.110, spazio=.04, gradi=3.2, grasso=.0014)
    pezzo(gira([rett(1.72, .016, .006)], 3.2), giallo, z, x=.01, y=-.128)


@insegna("real_cristallo")
def f():
    """Una vetrata a piombo."""
    scena(tela=(3.2, 1.3))
    piombo = materiale((.050, .050, .058), .5, .5, (.090, .090, .100), (9, 9, 9), .08, .2)
    sopra = lambda x: .235 + .330 * math.sqrt(max(0, 1 - (x / 1.62)**2))
    giu, r = -.480, random.Random(23)
    xs = [-1.50 + 3.00 * k / 40 for k in range(41)]
    forma(margine([[(x, sopra(x) + .045) for x in xs] + [(1.545, giu - .045), (-1.545, giu - .045)]], .012, .02), legno(tinta("#4e2f1c"), tinta("#341c0f"), .15), 0, .030, .010)
    forma(margine([[(x, sopra(x)) for x in xs] + [(1.50, giu), (-1.50, giu)]], 0, .004), piombo, .040, .008, .003)
    nx, ny = 13, 6
    nodi = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -1.49 + 2.98 * i / nx
            if 0 < i < nx and 0 < j < ny:
                x += r.uniform(-.060, .060)
            elif 0 < i < nx:
                x += r.uniform(-.050, .050)
            alto = sopra(x) - .008
            y = giu + .008 + (alto - giu - .016) * j / ny + (r.uniform(-.028, .028) if 0 < j < ny else 0)
            nodi[i, j] = (x, y)
    vetri = [materiale(tinta(a), 0, .06, tinta(b), (3, 3, 3), 0, .25, acceso=.28, lucido=1) for a, b in (("#7a4fc0", "#9a74d8"), ("#3f6fd0", "#6a96e6"), ("#4fb8c8", "#86d8e0"), ("#c04f9a", "#dc80ba"), ("#e8b84a", "#f4d684"), ("#5a3aa0", "#7a5ac0"))]
    prima = None
    for i in range(nx):
        for j in range(ny):
            q = [nodi[i, j], nodi[i + 1, j], nodi[i + 1, j + 1], nodi[i, j + 1]]
            for tri in ((q[:3], [q[0], q[2], q[3]]) if (i + j) % 2 else ([q[0], q[1], q[3]], q[1:])):
                m = r.choice([v for v in vetri if v is not prima])
                prima = m
                a = margine([tri], -.010, .004)
                if a:
                    forma(a, m, .050 + r.uniform(0, .002), .006, .003)
    # al centro un vetro chiaro col nome
    ovale = cerchio(0, -.030, 1.16, .315, 90)[:-1]
    forma([ovale], piombo, .062, .010, .004)
    forma(margine([ovale], -.028), materiale(tinta("#efe8fb", 1.1), 0, .08, tinta("#dcd0f2"), (2, 2, 2), 0, lucido=1, acceso=.30), .074, .008, .004)
    z, viola = .0905, vernice(tinta("#43217c"), 0)
    testo("Café Cristallo", LOBSTER, 0, .010, z, 1.84, viola, "rilievo", .29)
    sotto("caffè · cornetti · pasticciotti", 0, -.205, z, 1.30, viola, alt=.072)


@insegna("real_acqua___shampoo")
def f():
    """La vasca da bagno piena di schiuma, con la paperella."""
    scena(tela=(3.2, 1.46))
    smalto = materiale(tinta("#fbfaf4", 1.1), 0, .12, tinta("#ece9e0"), (2, 2, 2), .10, lucido=1)
    oro, r = ottone(.06), random.Random(31)
    bolla = [materiale(tinta(a), 0, .10, tinta(b), (4, 4, 4), 0, lucido=1) for a, b in (("#ffffff", "#e2f0fb"), ("#eaf6ff", "#cfe6f8"), ("#f8ecff", "#e6d2f6"))]
    for i in range(170):
        x = r.uniform(-1.24, 1.24)
        cima_ = .20 + .24 * math.exp(-((x + .62) / .42)**2) + .30 * math.exp(-((x - .22) / .40)**2) + .05
        y = r.uniform(.10, cima_)
        q = r.uniform(.045, .105) * (1 if y < cima_ - .08 else .75)
        lampadine([(x, y)], bolla[i % 3], .0 + r.uniform(0, .05), q)
    for x, y, q in ((-1.05, .60, .040), (-.18, .66, .030), (.72, .62, .046), (.60, .52, .028), (-1.22, .48, .026)):          # le bolle che volano
        lampadine([(x, y)], bolla[2], .03, q)
    giallo, arancio = materiale(tinta("#ffd01e"), 0, .15, tinta("#f6bc0a"), (3, 3, 3), 0, lucido=1), materiale(tinta("#f0761c"), 0, .2, sporco=0, lucido=.6)
    corpo = curva([(.66, .30), (.72, .16), (.92, .11), (1.12, .16), (1.215, .33), (1.10, .285), (.98, .300), (.90, .335), (.945, .42), (.925, .525), (.835, .575), (.745, .535), (.705, .44), (.730, .365)])
    forma(margine([corpo], 0, .008), giallo, .10, .02, .030)
    forma(margine([[(.720, .485), (.640, .470), (.605, .435), (.650, .415), (.720, .420)]], 0, .012), arancio, .13, .014, .010)
    lampadine([(.805, .490)], vernice(NERO, 0), .180, .020)
    forma([curva([(.93, .26), (1.10, .235), (1.17, .285), (1.04, .195), (.94, .200)])], materiale(tinta("#f0a80a"), 0, .2, sporco=0), .182, .004, .003)
    tubi([curva([(-1.40, .10), (-1.41, .42), (-1.36, .56), (-1.24, .60), (-1.13, .55), (-1.11, .46)], False)], oro, .10, .030)
    tubi([[(-1.50, .30), (-1.31, .30)]], oro, .11, .018)
    lampadine([(-1.50, .30), (-1.31, .30)], oro, .11, .030)
    vasca = [(-1.36, .12), (1.36, .12), (1.33, -.06), (1.24, -.24), (1.06, -.385), (.86, -.425), (-.86, -.425), (-1.06, -.385), (-1.24, -.24), (-1.33, -.06)]
    for s in (-1, 1):                                                                 # i piedi di leone
        forma([curva([(s * .90, -.36), (s * 1.12, -.30), (s * 1.15, -.42), (s * 1.10, -.49), (s * 1.18, -.545), (s * .98, -.545), (s * .98, -.47)])], oro, .0, .05, .012)
    forma(margine([curva(vasca[2:], False) + vasca[:2]], 0, .015), smalto, .05, .04, .040)
    tubi([[(-1.42, .125), (1.42, .125)]], smalto, .15, .058)
    lampadine([(-1.42, .125), (1.42, .125)], smalto, .15, .058)
    z, blu = .1715, vernice(tinta("#1c6fb0"), .02)
    testo("Acqua & Shampoo", PACIFICO, 0, -.105, z, 2.02, blu, "rilievo", .285)
    sotto("cosmesi · casa", 0, -.345, z, 1.00, vernice(tinta("#a04fb0"), 0), alt=.092)


@insegna("real_da_giampaolo")
def f():
    """Il chiosco, col tetto a righe."""
    scena(tela=(3.2, 1.46))
    verde, crema = materiale(tinta("#1f7a4a"), 0, .6, tinta("#18683d"), (3, 3, 3), .14, .08), materiale(tinta("#fbf0d4", 1.05), 0, .6, tinta("#ecdcb4"), (3, 3, 3), .12, .08)
    bosco, m = legno(tinta("#8a5228"), tinta("#5e3314"), .2), ottone()
    n = 13
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        forma(margine([[(a * 1.10, .610), (b * 1.10, .610), (b * 1.52, .255), (a * 1.52, .255)]], -.0008, .0008), crema if i % 2 else verde, .05, .020, .003)
        x0, x1 = a * 1.52, b * 1.52
        forma([[(x0, .258), (x1, .258), (x1, .190)] + cerchio((x0 + x1) / 2, .190, (x1 - x0) / 2, .070, 12, 0, -180) + [(x0, .190)]], crema if i % 2 else verde, .085, .012, .003)
    forma([rett(2.34, .075, .025)], verde, .04, .05, .010, 0, .630)
    lampadine([(-1.15, .685), (1.15, .685), (0, .685)], m, .06, .030)
    forma([rett(2.86, .62, .005)], materiale(tinta("#3a2418"), 0, .8, tinta("#2a170e"), (3, 3, 3), .05), 0, .010, .002, 0, -.10)        # l'interno in ombra
    for x in (-1.40, 1.40):
        forma([rett(.095, .72, .012)], bosco, .010, .055, .008, x, -.175)
    forma([rett(2.96, .360, .015)], crema, .060, .022, .008, 0, -.045)
    z, rosso = .0985, materiale(tinta("#a3281c"), 0, .35, sporco=.03, lucido=.3)
    pezzo(sposta(telaio(2.88, .290, .010, .010), 0, -.045), verde, z)
    testo("Da Giampaolo", KAUSHAN, 0, -.045, z, 2.08, rosso, "rilievo", .275)
    # sul banco: tazzine e pasticciotti
    bianco, dolce = materiale(tinta("#fdfbf4", 1.1), 0, .12, sporco=0, lucido=1), materiale(tinta("#e0a04a"), 0, .5, tinta("#b8702a"), (7, 7, 7), .03, .2)
    for x in (-1.12, -.42, .42, 1.12):
        forma(margine([[(x - .060, -.262), (x + .060, -.262), (x + .040, -.350), (x - .040, -.350)]], 0, .012), bianco, .055, .02, .010)
        tubi([curva([(x + .055, -.280), (x + .098, -.290), (x + .090, -.325), (x + .048, -.330)], False)], bianco, .07, .008)
        forma([rett(.17, .014, .006)], bianco, .055, .02, .004, x, -.360)
    for x in (-.86, -.68, .02, .20, -.16, .68, .86):
        forma(disco(x, -.328, .078, .034), dolce, .058, .014, .010)
    forma([rett(3.10, .165, .015)], bosco, .050, .070, .010, 0, -.460)
    sotto("caffè · cornetti · pasticciotti", 0, -.462, .1405, 2.05, vernice(tinta("#fff0cc", 1.1), 0), alt=.098)


@insegna("real_familia")
def f():
    """Le lettere sono la famiglia, dal nonno alla più piccola."""
    scena(tela=(3.2, 1.46))
    base, r = -.300, random.Random(2)
    toni = [materiale(tinta(a), 0, .3, tinta(b), (2, 2, 2), .06, lucido=.5) for a, b in (("#1f6a3c", "#185a32"), ("#e2503a", "#cc3f2a"), ("#1f6a3c", "#185a32"), ("#f0a81e", "#dc940c"), ("#1f6a3c", "#185a32"), ("#e2503a", "#cc3f2a"), ("#1f6a3c", "#185a32"))]
    alte = [.62, .56, .60, .36, .50, .30, .58]
    crema, nero, bianco = vernice(tinta("#fff6e0", 1.1), .03), vernice(NERO, 0), vernice((.95, .95, .93), 0)
    centri, fila = [], in_fila("FAMILIA", TITAN, 2.96, alte, .050)
    alte = [h for _, _, h, _ in fila]
    for (c, x, h, m), t in zip(fila, toni):
        lettera(c, TITAN, x, base + h / 2, 0, h, t, "scatola", contorno=(crema, .022))
        centri.append((x, base + h, m))
    z = .0605
    occhi = [(0, -.115, -.02), (1, -.330, 0), (2, -.105, 0), (3, -.095, 0), (4, -.105, -.062), (5, -.085, 0), (6, -.340, 0)]
    for i, dy, dx in occhi:
        cx, cima_, m = centri[i]
        for s in (-1, 1):
            q = .036 if alte[i] > .4 else .030
            x_, y_ = cx + dx + s * q * 1.12, cima_ + dy
            if i in (1, 6):
                y_ = base + alte[i] * .60
                x_ = cx + s * .062
            if i == 2:
                x_ = cx + s * m * .66
            if i == 6:
                continue
            forma(disco(x_, y_, q, q * 1.15), bianco, z, .004, .003)
            forma(disco(x_ + .008, y_ - .004, q * .48), nero, z + .010, .003, .002)
    f_, a1, m_, i1, l_, i2, a2 = centri
    fig("top-hat", f_[0] - .02, f_[1] + .105, .02, .36, vernice(tinta("#26211f"), .03), stile="rilievo", gradi=8)
    fig("flower-hat", a1[0], a1[1] + .060, .02, .40, vernice(tinta("#f2b81e"), .03), stile="rilievo", fondo=vernice(tinta("#8a3a5e"), 0), gradi=-6)
    fig("bow-tie", l_[0] - l_[2] * .52, base + .235, z, .185, materiale(tinta("#c4281e"), 0, .4, sporco=0), stile="rilievo")
    fig("sunglasses", a2[0], base + alte[6] * .62, z, .36, nero, stile="rilievo")
    for s in (-1, 1):                                                                 # il fiocco della piccola
        forma(margine([[(i2[0], i2[1] + .055), (i2[0] + s * .095, i2[1] + .115), (i2[0] + s * .095, i2[1] + .005)]], 0, .012), materiale(tinta("#f06a9a"), 0, .4, sporco=0), .03, .010, .008)
    forma(disco(i2[0], i2[1] + .058, .024), materiale(tinta("#d8437a"), 0, .4, sporco=0), .05, .010, .008)
    for k in range(5):                                                                # il ciuffo del bambino
        tubi([curva([(i1[0] - .02 + .010 * k, i1[1] - .01), (i1[0] - .045 + .024 * k, i1[1] + .055), (i1[0] - .035 + .034 * k, i1[1] + .105 - .010 * abs(k - 2))], False)], vernice(tinta("#5a3014"), 0), .035, .011)
    lampadine([(m_[0] - .02 + d, m_[1] + .012 + e) for d, e in ((-.13, .02), (-.06, .055), (.02, .065), (.10, .055), (.17, .02))], vernice(tinta("#7a3a1c"), 0), .03, .052)
    forma([rett(2.20, .165, .080)], toni[0], 0, .018, .006, 0, -.440)
    sotto("spesa di tutti i giorni", 0, -.442, .0305, 1.82, crema, alt=.105)


@insegna("real_dolci_e_paraggi")
def f():
    """Una torta a tre piani."""
    scena(tela=(3.2, 1.46))
    pan = [materiale(tinta(a), 0, .55, tinta(b), (4, 4, 4), .05, .15) for a, b in (("#f7d9b0", "#ecc48c"), ("#f8c3cd", "#f0a9b8"), ("#f7d9b0", "#ecc48c"))]
    glassa = materiale(tinta("#6e2a16"), 0, .15, tinta("#561d0c"), (3, 3, 3), 0, lucido=1)
    panna = materiale(tinta("#fff8ea", 1.1), 0, .4, tinta("#f6e8cc"), (6, 6, 6), 0, .1)
    rosso, r = materiale(tinta("#d0182a"), 0, .1, tinta("#a00c1c"), (5, 5, 5), 0, lucido=1), random.Random(8)
    forma([rett(3.14, .055, .025)], materiale(tinta("#fbfaf4", 1.1), 0, .12, sporco=.05, lucido=1), 0, .10, .010, 0, -.520)
    for i, (w, y0, y1) in enumerate(((2.92, -.485, -.215), (2.56, -.215, .235), (1.36, .235, .500))):
        zz = .012 * (2 - i)
        forma([[(x, y + (y0 + y1) / 2) for x, y in rett(w, y1 - y0, .020)]], pan[i], zz, .040, .022)
        n = round(w / .165)                                                           # la glassa che scende
        orlo = [(-w / 2 - .022, y1 + .018), (w / 2 + .022, y1 + .018)]
        for k in range(n, 0, -1):
            cx, d = -w / 2 + w * (k - .5) / n, r.uniform(.028, .072)
            orlo += [(cx + w / n * .50, y1 - .040), (cx + w / n * .30, y1 - .045 - d * .7), (cx, y1 - .050 - d), (cx - w / n * .30, y1 - .045 - d * .7)]
        orlo.append((-w / 2 - .022, y1 - .040))
        if i != 1:
            forma(margine([orlo], 0, .014), glassa if i == 0 else panna, zz + .070, .008, .010)
        else:
            forma(margine([[(a, b if b > y1 else y1 + (b - y1) * .62) for a, b in orlo]], 0, .014), glassa, zz + .070, .008, .010)
        n2 = round(w / .115)
        lampadine([(-w / 2 + .03 + (w - .06) * k / (n2 - 1), y0 + .010) for k in range(n2)], panna, zz + .075, .030) if i else None
    for x in (-.52, -.26, 0, .26, .52):
        lampadine([(x, .545)], panna, .04, .066)
        lampadine([(x, .615)], rosso, .05, .050)
    for x in (-1.36, -1.10, -.88, .88, 1.10):
        if abs(x) > .75 and abs(x) < 1.30:
            lampadine([(x, .275)], panna, .05, .060)
            lampadine([(x, .335)], rosso, .06, .044)
    z = .0965
    testo("Dolci e Paraggi", LOBSTER, 0, .015, z, 2.18, vernice(tinta("#7c1a34"), .02), "rilievo", .29, contorno=(panna, .018))
    sotto("caffè · dolci · aperitivi", 0, -.400, .1085, 1.90, vernice(tinta("#7c1a34"), 0), alt=.098)


@insegna("real_scalone")
def f():
    """Uno scalone di marmo: una lettera per gradino."""
    scena(tela=(3.2, 1.46))
    marmo = materiale(tinta("#efe6d6"), 0, .22, tinta("#ddd0ba"), (1.6, 2.6, 2), .12, lucido=.4, vene=((.45, .38, .30), (1.1, 2.3, 1)))
    rosso = materiale(tinta("#a3182a"), 0, .85, tinta("#86101f"), (30, 30, 30), .05, .3)
    n, x0, u, y0, h = 7, -1.52, 3.04 / 7, -.395, .098
    profilo = [(x0, -.54)]
    for i in range(n):
        profilo += [(x0 + u * i, y0 + h * i), (x0 + u * (i + 1), y0 + h * i)]
    profilo.append((x0 + u * n, -.54))
    forma([profilo], marmo, 0, .055, .008)
    for i in range(n):                                                                # la pedata che sporge e la guida rossa
        x, y = x0 + u * (i + .5), y0 + h * i
        forma([rett(u + .030, .030, .010)], marmo, 0, .090, .008, x, y)
        forma([rett(u - .10, .016, .006)], rosso, .020, .070, .003, x, y + .022)
    oro = ottone()
    scritta_ = materiale(tinta("#7c1a2a"), 0, .3, tinta("#661220"), (3, 3, 3), .06, lucido=.5)
    for i, c in enumerate("SCALONE"):
        x = x0 + u * (i + .5)
        lettera(c, ABRIL, x, y0 + h * i + .036 + .170, 0, .325, scritta_, "scatola", contorno=(vernice(tinta("#fbf0d4", 1.1), .04), .020))
    z, bruno = .0735, vernice(tinta("#5a1420"), 0)
    testo("Pasticceria", OLEO, .845, -.215, z, 1.12, bruno, alt=.190)
    sotto("pasticciotti · dolci salentini", .60, -.435, z, 1.62, bruno, alt=.085)


@insegna("real_cose_costose")
def f():
    """Una pila di lingotti d'oro."""
    scena(tela=(3.2, 1.1))
    oro = materiale((.92, .62, .18), .85, .20, (.82, .50, .11), (2, 2, 2), .03, .08)
    chiaro = materiale((1, .74, .30), .75, .16, sporco=0)
    nero = materiale(tinta("#17151a"), 0, .14, tinta("#26222a"), (2, 3, 2), .06, lucido=.8, vene=((.5, .42, .30), (1.2, 2.4, 1)))
    forma([rett(3.14, .175, .012)], nero, 0, .11, .010, 0, -.440)
    sotto("oro · argento", 0, -.442, .1305, 1.15, chiaro, JOSEFINO, .100, .10)
    inciso = vernice(tinta("#4a2806"), 0)
    for parola, y, ordine in (("COSE", .275, 1), ("COSTOSE", -.150, 0)):
        for i, c in enumerate(parola):
            x = (i - (len(parola) - 1) / 2) * .440
            forma(margine([[(x - .205, y - .195), (x + .205, y - .195), (x + .165, y + .205), (x - .165, y + .205)]], 0, .018), oro, .010 * (1 - ordine), .055, .016)
            forma(margine([[(x - .150, y - .145), (x + .150, y - .145), (x + .122, y + .150), (x - .122, y + .150)]], 0, .012), chiaro, .0975, .004, .004)
            lettera(c, ABRIL, x, y, .1100, .235, inciso, larg=.23)


@insegna("real_tuttocento")
def f():
    """Le due O sono monete da cento."""
    scena(tela=(3.2, 1.1))
    rosso, giallo = materiale(tinta("#c81e1a"), 0, .3, tinta("#b01612"), (2, 2, 2), .08, lucido=.5), vernice(tinta("#ffd23a"), .05)
    argento, oro = materiale((.76, .76, .78), .8, .22, (.60, .60, .63), (4, 4, 4), .06), materiale((.90, .62, .20), .8, .22, (.78, .48, .12), (4, 4, 4), .06)
    for i, (c, cx, h, raggio) in enumerate(in_fila("TUTTOCENTO", TITAN, 3.06, .46, .044, {"O": .262})):
        y = .130
        if c == "O":
            g = 9 if i < 5 else -8
            forma(disco(cx, y, raggio), oro, .0, .035, .008)
            forma([cerchio(cx, y, raggio * .99, n=60)[:-1], cerchio(cx, y, raggio * .90, n=60)[:-1]], oro, .045, .008, .005)
            forma(disco(cx, y, raggio * .70), argento, .047, .003, .003)
            for t in range(24):
                a = math.radians(15 * t)
                lampadine([(cx + raggio * .80 * math.cos(a), y + raggio * .80 * math.sin(a))], oro, .052, .008)
            testo("100", ABRIL, cx, y, .0562, raggio * 1.14, vernice(tinta("#3a2408"), 0), "rilievo", raggio * .62, gradi=g)
        else:
            lettera(c, TITAN, cx, y + .012 * (-1)**i, 0, h, rosso, "scatola", contorno=(giallo, .020))
    forma([rett(1.90, .175, .085)], rosso, 0, .018, .006, 0, -.340)
    sotto("casalinghi · regali", 0, -.342, .0305, 1.55, giallo, alt=.110)


disegna_tutte()
