"""Le insegne dei negozi di Galatina, una funzione per insegna, seguendo le descrizioni della sezione I di
Docs/Salento/PROMPT_GRAFICHE.md (quelle scritte per Nano Banana).

Uso:  blender -b --python Tools/insegne_galatina.py -- <cartella> [id...]            le disegna tutte, o solo quelle scritte
      blender -b --python Tools/insegne_galatina.py -- <cartella> --prova [id...]    piccole e veloci, per guardare la composizione
      python3 Tools/insegne_installa.py <cartella>                                   le mette nel gioco
Tela 1024x320 trasparente = 3,2 x 1 m; quelle a bandiera (nome che finisce in _bandiera) sono grandi quanto il pannello.
Circa un minuto l'una con un processore solo: lanciarne tre o quattro gruppi insieme, con -t 1.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_blender import (cassonetto, cerchio, disco, disegna_tutte, fascia, ferro, fig, forma, insegna, lettere, materiale,  # noqa: E402
                             oro_dipinto, ottone, pezzo, pietra, rett, scena, scuro, stella, striscia, tavola, telaio, testo, tinta,
                             tubi, vernice)

ABRIL, ALFA, ANTON, ARCHIVO, BUNGEE = "AbrilFatface.ttf", "AlfaSlabOne.ttf", "Antonio-Bold.ttf", "ArchivoBlack.ttf", "Bungee.ttf"
CAVEAT, CINZEL, COMFORTAA, FREDOKA = "CaveatBrush.ttf", "Cinzel.ttf", "Comfortaa-Bold.ttf", "Fredoka-SemiBold.ttf"
GREAT, JOSEFINO, KAUSHAN = "GreatVibes.ttf", "JosefinSans-SemiBold.ttf", "KaushanScript.ttf"
LILITA, LOBSTER, META, OLEO, OSWALD = "LilitaOne.ttf", "Lobster-Regular.ttf", "Metamorphous.ttf", "OleoScript-Bold.ttf", "Oswald.ttf"
PACIFICO, PLAYBALL, PLAYFAIR, POPPINS = "Pacifico-Regular.ttf", "Playball-Regular.ttf", "PlayfairDisplay-Bold.ttf", "Poppins-Medium.ttf"
RACING, RIGHTEOUS, RYE, SANSITA = "RacingSansOne.ttf", "Righteous.ttf", "Rye.ttf", "SansitaSwashed-Bold.ttf"
TITAN, YESTER = "TitanOne-Regular.ttf", "Yesteryear.ttf"

CREMA, BIANCO, NERO = tinta("#f3e6c8"), tinta("#f4f2ea", 1.1), (.02, .02, .022)


def sotto(t, x, y, z, larg, mat, font=POPPINS, alt=.085, spazio=.04, **altro):
    """La riga piccola sotto il nome: piatta, se no da lontano si impasta."""
    testo(t, font, x, y, z, larg, mat, "dipinta", alt, spazio, grasso=.0012, **altro)


def bandiera(w, h):
    scena(tela=(w, h), px=800)


# ---------------------------------------------------------------- centro
@insegna("real_madò")
def f():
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


@insegna("real_uvs")
def f():
    scena()
    z = cassonetto(tinta("#3a3f45"), luce=.25)
    forma([rett(3.02, .085, .002)], materiale(tinta("#f07a1a"), sporco=.15, acceso=.4), z, .001, .0004, 0, -.352)
    testo("UVS", ARCHIVO, 0, .055, z, 1.75, materiale(BIANCO, sporco=.08, acceso=.35), "rilievo", .56, .06)


@insegna("real_il_nido_della_taranta")
def f():
    scena()
    z = tavola((.50, .29, .13), (.27, .14, .06), 3.1, .92, 3, .012)
    rosso, senape = vernice(tinta("#a5301f"), .3), vernice(tinta("#d99a22"), .3)
    testo("Il Nido della Taranta", SANSITA, .02, .075, z, 1.95, rosso, "rilievo", .36, contorno=(vernice(CREMA, .3), .012))
    sotto("cucina salentina", .02, -.27, z, .95, vernice(CREMA, .2))
    tubi([[(-1.27, .46), (-1.27, .22)]], vernice(NERO), z, .004)
    fig("spider-alt", -1.27, .0, z, .40, vernice(NERO, .1), fondo=rosso)
    pezzo(disco(1.27, .0, .20), senape, z)
    fig("tambourine", 1.27, .0, z + .002, .50, rosso)


@insegna("real_cielo")
def f():
    scena(cielo=.8)
    z = fascia(BIANCO, w=2.9, h=.80, sporco=.2, rilievo=0)
    alone = materiale(tinta("#a9dcff"), sporco=0, acceso=.5)
    testo("CIELO", JOSEFINO, 0, .0, z, 2.2, materiale(tinta("#2aa3ea"), 0, .15, sporco=0, acceso=1.1, lucido=.6), "scatola", .44, .16, contorno=(alone, .022))


@insegna("real_dekko_bandiera")
def f():
    bandiera(.7, .7)
    marrone, senape = vernice(tinta("#5a2f16")), materiale(tinta("#d79a2b"), 0, .45, tinta("#c08420"), (2, 30, 6), .3, .4)
    forma([cerchio(0, 0, .325, n=60)[:-1]], senape, 0, .03, .008)
    forma([cerchio(0, 0, .335, n=60)[:-1], cerchio(0, 0, .305, n=60)[:-1]], marrone, .03, .01, .005)
    fig("present", 0, .10, .046, .26, marrone, fondo=vernice(tinta("#c23b2e")))
    testo("Dekko", FREDOKA, 0, -.145, .046, .43, marrone, "rilievo", .15)


@insegna("real_virgola")
def f():
    scena()
    z = fascia(tinta("#6b2f9c"), w=2.75, h=.88, sporco=.18, rilievo=0)
    testo(",", ABRIL, -.92, .02, z, .60, materiale(tinta("#ffd21f"), 0, .3, sporco=.08, lucido=.6), "gonfia", .60, grasso=.006)
    testo("virgola", COMFORTAA, -.50, .06, z, 1.60, vernice(BIANCO), "rilievo", .40, ancora="s")
    sotto("cartoleria · scuola", -.48, -.29, z, 1.05, vernice(BIANCO), ancora="s")


def frisella(x, y, z, r, mat, rosso, verde):
    """Una frisella vista dall'alto coi pomodorini."""
    pezzo([cerchio(x, y, r)[:-1], cerchio(x, y, r * .30)[:-1]], mat, z, "gonfia")
    for i, a in enumerate((20, 80, 150, 205, 265, 325)):
        c = (x + r * .66 * math.cos(math.radians(a)), y + r * .66 * math.sin(math.radians(a)))
        pezzo(disco(*c, r * .17), rosso if i % 3 != 2 else verde, z + .03, "rilievo")


@insegna("real_frisella_corner")
def f():
    scena()
    z = cassonetto(tinta("#6b7a2a"), w=2.75)
    bianco = materiale(BIANCO, sporco=.06, acceso=.3)
    pane = materiale(tinta("#d9a55a"), 0, .7, tinta("#a86a2a"), (14, 14, 14), .1, .7)
    frisella(-1.02, .0, z, .25, pane, vernice(tinta("#d8301f"), .05), vernice(tinta("#3f8a2a"), .05))
    testo("FRISELLA CORNER", LILITA, .29, .07, z, 1.95, bianco, "rilievo", .30, .02)
    sotto("friselle · pizzi · pane", .29, -.24, z, 1.30, bianco)


@insegna("real_chalet_dei_gerani")
def f():
    scena()
    n, w, h = 34, 3.02, .78                                                # bordo intagliato a onde
    sopra = [(-w / 2 + w * i / (n * 8), h / 2 + .045 * abs(math.sin(math.pi * i / 8))) for i in range(n * 8 + 1)]
    legno = materiale((.62, .38, .17), 0, .5, (.44, .24, .10), (1.1, 24, 6), .25, .5)
    forma([sopra + [(x, -y) for x, y in sopra[::-1]]], materiale((.34, .17, .07), 0, .5, (.22, .10, .04), (1.1, 24, 6), .2, .5), 0, .02, .008)
    forma([rett(2.90, .70, .02)], legno, .036, .008, .006)
    verde, rosso = vernice(tinta("#1f4d2b"), .1), vernice(tinta("#cf2a24"), .08)
    testo("Chalet dei Gerani", LOBSTER, 0, .0, .056, 1.95, verde, "rilievo", .42)
    foglia, cuore = vernice(tinta("#3f7a35"), .1), vernice(tinta("#f0b53a"), 0)
    for s in (-1, 1):
        for dx, dy, l, g in ((-.13, -.17, .17, 20), (.10, -.20, .16, -50), (.0, -.05, .14, 70)):
            fig("linden-leaf", s * (1.24 + dx), dy, .056, l, foglia, gradi=g * s, specchio=s < 0)
        for dx, dy, l in ((-.06, .15, .19), (.10, .06, .17), (-.13, .0, .15), (.03, -.10, .14)):
            fig("flower-emblem", s * (1.24 + dx), dy, .058, l, rosso, fondo=cuore, gradi=dx * 200)


@insegna("real_stretto")
def f():
    scena()
    z = fascia(tinta("#e8b7b4"), w=2.55, h=.92, sporco=.18, rilievo=0)
    testo("STRETTO", ANTON, 0, 0, z, 2.1, materiale((.006, .006, .007), 0, .3, sporco=.03, lucido=.25), "scatola", .70, .10)


@insegna("real_l_albero_di_osiride_bandiera")
def f():
    bandiera(.8, .8)
    z = fascia(tinta("#16264f"), w=.77, h=.77, tondo=.01, sporco=.15)
    oro = materiale((.86, .55, .14), .9, .28, (.62, .34, .07), (16, 16, 16), .05, .3)
    pezzo(telaio(.70, .70, .01, .008), oro, z)
    fig("fruit-tree", 0, .11, z, .40, oro, alt=.36, stile="rilievo")
    testo("L'Albero", PLAYFAIR, 0, -.125, z, .34, oro, alt=.075, grasso=.001)
    testo("di Osiride", PLAYFAIR, 0, -.215, z, .42, oro, alt=.085, grasso=.001)
    sotto("idee regalo", 0, -.300, z, .24, oro, alt=.036)


@insegna("real_fiordipagina")
def f():
    scena()
    z = fascia(tinta("#0f5560"), vernice(tinta("#0a3a42")), vernice(CREMA), 2.95)
    crema = vernice(CREMA)
    fig("open-book", -1.02, -.13, z, .50, crema)
    tubi([[(-1.02, -.02), (-1.01, .08), (-1.02, .16)]], vernice(tinta("#6fa04a")), z, .009)
    for s in (-1, 1):
        fig("curled-leaf", -1.02 + s * .075, .06, z, .12, vernice(tinta("#6fa04a")), specchio=s > 0)
    fig("flower-emblem", -1.02, .22, z, .22, vernice(tinta("#e2694a")), fondo=vernice(tinta("#f2c14a")))
    testo("Fiordipagina", ABRIL, .26, .06, z, 1.95, crema, "rilievo", .40)
    sotto("libri · eventi", .26, -.27, z, .80, crema)


@insegna("real_terre___sapori_alimentari")
def f():
    scena()
    z = tavola((.46, .30, .17), (.22, .13, .07), 3.1, .92, 4, .02, .4)
    fuoco = materiale((.045, .020, .010), 0, .8, (.09, .04, .018), (9, 9, 9), .05)
    testo("TERRE", RYE, 0, .17, z, 1.25, fuoco, alt=.30, spazio=.04)
    testo("– Sapori Alimentari –", PLAYFAIR, 0, -.10, z, 1.75, fuoco, alt=.17, grasso=.002)
    sotto("prodotti tipici salentini", 0, -.31, z, 1.15, fuoco)
    fig("wheat", -1.22, .0, z, .52, fuoco)
    fig("olive", 1.22, .0, z, .50, fuoco)


@insegna("real_la_tana_della_volpe_bandiera")
def f():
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


@insegna("real_carapace")
def f():
    scena()
    z = cassonetto(tinta("#efe0bd"))
    cuoio = materiale(tinta("#7a4420"), sporco=.08, acceso=.12)
    fig("suitcase", -1.13, .01, z, .44, cuoio)
    testo("CARAPACE", OSWALD, .27, .07, z, 2.05, cuoio, "rilievo", .36, .05, 700)
    sotto("borse · valigie · accessori", .27, -.26, z, 1.55, cuoio)


@insegna("real_favola")
def f():
    scena()
    z = fascia(tinta("#182650"), vernice(tinta("#0e1838")), w=2.55)
    oro, crema = oro_dipinto(), vernice(CREMA)
    testo("Favola", PLAYFAIR, 0, .05, z, 1.45, crema, "rilievo", .42)
    sotto("libri · eventi", 0, -.27, z, .75, crema)
    for x, y, r in ((-1.02, .20, .075), (-.86, -.05, .035), (-1.10, -.14, .045), (-.93, -.28, .028), (.90, .24, .045),
                    (1.06, .04, .075), (.89, -.14, .032), (1.08, -.25, .045), (-1.13, .04, .022), (.80, .06, .02)):
        pezzo(stella(x, y, r), oro, z, "dipinta")


@insegna("real_orobella")
def f():
    scena()
    z = fascia(tinta("#ecebe6", 1.1), w=2.95, h=.78, sporco=.15, rilievo=0)
    testo("OROBELLA", CINZEL, 0, 0, z, 2.45, materiale((.60, .61, .63), 1, .18, sporco=.04), "scatola", .30, .16, 700, .003)


@insegna("real_vento")
def f():
    scena()
    z = cassonetto(tinta("#0fa3a3"))
    bianco = materiale(BIANCO, sporco=.06, acceso=.3)
    for i in range(3):
        pezzo(striscia([(-1.36 + i * .05 + .52 * t / 20, .17 - i * .16 + .055 * math.sin(t / 20 * 2 * math.pi)) for t in range(21)], .062), bianco, z)
    testo("VENTO", RIGHTEOUS, .30, .06, z, 1.85, bianco, "rilievo", .40, .03)
    sotto("smartphone · ricariche", .30, -.27, z, 1.35, bianco)


@insegna("real_soraurora")
def f():
    scena()
    z = cassonetto(tinta("#efe3b8"), col2=tinta("#d9c27a"), sporco=.35)
    rosso, arancio = materiale(tinta("#c9241c"), sporco=.08, acceso=.2), materiale(tinta("#f08a1c"), sporco=.06, acceso=.35)
    x0, y0 = -1.08, -.17
    pezzo([cerchio(x0, y0, .20, n=40, da=0, a=180)], arancio, z)
    for a in range(0, 181, 22):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pezzo([[(x0 + .235 * c - .020 * s, y0 + .235 * s + .020 * c), (x0 + .335 * c, y0 + .335 * s), (x0 + .235 * c + .020 * s, y0 + .235 * s - .020 * c)]], arancio, z)
    pezzo([rett(.62, .022, .004)], rosso, z, x=x0 + .02, y=y0 - .025)
    testo("Rosticceria", FREDOKA, .32, .235, z, .95, rosso, alt=.17)
    testo("Soraurora", FREDOKA, .32, .005, z, 1.75, rosso, "rilievo", .33)
    sotto("pizze · rustici · panzerotti", .32, -.29, z, 1.45, rosso)


@insegna("real_teatro_averno")
def f():
    scena()
    z, m = pietra(3.1, .92), ottone()
    solco = materiale((.20, .13, .06), 0, .9, sporco=0)
    testo("GALLERIE", CINZEL, 0, .235, z, 1.10, m, "rilievo", .14, .16, 800, contorno=(solco, .005))
    testo("TEATRO AVERNO", CINZEL, 0, -.03, z, 1.98, m, "rilievo", .30, .05, 800, contorno=(solco, .006))
    for y in (.36, -.30):
        forma([rett(2.0, .010, .002)], m, z, .003, .002, 0, y)
    chiara = materiale((.86, .73, .50), 0, .8, (.74, .60, .38), (5, 5, 5), .2, .4)
    for s in (-1, 1):
        fig("duality-mask", s * 1.27, .0, z, .42, chiara, stile="gonfia", gradi=-8 * s, specchio=s < 0, fondo=materiale((.30, .22, .12), sporco=0))


@insegna("real_partenopea")
def f():
    scena()
    z = fascia(tinta("#dca19a"), vernice(tinta("#7a1f2b")), vernice(tinta("#7a1f2b")), 2.75)
    bord = vernice(tinta("#7a1f2b"))
    pezzo([[(-1.24, -.24), (-1.10, -.02), (-1.03, .05), (-.985, .03), (-.95, .06), (-.90, .12), (-.865, .10), (-.835, .125), (-.79, .06), (-.67, -.14), (-.58, -.24)]], bord, z)
    for i, (dx, dy, q) in enumerate(((0, 0, .030), (.035, .045, .040), (.095, .085, .050), (.17, .115, .056), (.25, .125, .042))):
        pezzo(disco(-.865 + dx, .155 + dy, q, q * .82), vernice(CREMA, 0), z + .001 * i)      # mai due pezzi alla stessa quota: si bucano
    for i in range(2):
        pezzo(striscia([(-1.26 + .70 * t / 24, -.275 - i * .035 + .010 * math.sin(t * 1.0 + i)) for t in range(25)], .016), vernice(tinta("#2f6f8f")), z)
    testo("Pizzeria", OLEO, .36, .215, z, .75, bord, alt=.19)
    testo("Partenopea", LOBSTER, .36, -.06, z, 1.55, bord, "rilievo", .40)


@insegna("real_pilastri")
def f():
    scena()
    z = fascia(tinta("#cf8f62"), w=2.55, h=.86, sporco=.28)
    legno = materiale((.14, .055, .022), 0, .4, (.05, .018, .008), (1.2, 26, 6), .15, .3, lucido=.3)
    testo("Bar Pilastri", OSWALD, 0, .0, z, 1.66, legno, "rilievo", .40, .06, 700)
    chiara = vernice(CREMA, .2)
    for s in (-1, 1):
        fig("ionic-column", s * 1.08, .17, z, .24, chiara)
        for k in (-1, 0, 1):
            pezzo([rett(.036, .36, .004)], chiara, z, x=s * 1.08 + k * .052, y=-.13)
        pezzo([rett(.23, .035, .004)], chiara, z, x=s * 1.08, y=-.335)


@insegna("real_il_cantafavole_bandiera")
def f():
    bandiera(.8, .8)
    z = tavola(tinta("#cf9434"), tinta("#a86f1f"), .77, .77, 4, 0, .25)
    bruno, rosso, crema = vernice(tinta("#4a2412")), vernice(tinta("#9c2a1e")), vernice(CREMA)
    pezzo(telaio(.70, .70, .015, .007), bruno, z)
    pezzo([[(-.17, -.12), (-.135, .06), (-.07, .125), (.07, .125), (.135, .06), (.17, -.12)]], rosso, z)             # mantello
    pezzo(disco(0, .185, .058, .066), vernice(tinta("#e3b48a")), z + .002)
    pezzo([[(-.115, .212), (.115, .212), (.062, .232), (.045, .305), (-.050, .315), (-.062, .232)]], bruno, z + .004)   # cappello
    pezzo(striscia([(.045 + .13 * t / 12, .245 + .09 * math.sin(t / 12 * 2.2)) for t in range(13)], .035), crema, z + .006)   # piuma
    for s in (-1, 1):
        pezzo(disco(s * .021, .192, .006), bruno, z + .005)
        pezzo(striscia([(s * .034 * t / 6, .163 - .012 * math.sin(t / 6 * 2)) for t in range(7)], .014), bruno, z + .005)   # baffi
    fig("open-book", 0, -.02, z + .006, .29, crema, fondo=bruno)
    testo("Il Cantafavole", META, 0, -.215, z, .62, bruno, alt=.12, grasso=.003)


@insegna("real_della_via")
def f():
    scena()
    z = fascia(tinta("#ead9b0"), w=2.6, h=.88, rilievo=.5, sporco=.4, scrosta=(tinta("#c2b08a"), .20))
    bord = materiale(tinta("#7a1f2b"), 0, .6, sporco=.25, scrosta=(tinta("#e2cfa4"), .17))
    testo("Bar della Via", KAUSHAN, 0, .03, z, 2.05, bord, alt=.46, grasso=.003)
    pezzo(striscia([(-.75 + 1.6 * t / 24, -.29 + .035 * math.sin(t / 24 * math.pi)) for t in range(25)], .035), bord, z)


@insegna("real_lo_sperone_bandiera")
def f():
    bandiera(.8, .8)
    z = tavola((.16, .065, .028), (.06, .022, .010), .77, .77, 4, 0, .2)
    oro = materiale((.80, .48, .12), 1, .26, (.62, .34, .07), (8, 8, 8), .1)
    pezzo(telaio(.70, .70, .05, .010), oro, z)
    x, y = -.10, .17                                                       # la staffa a U aperta verso il tacco, il gambo e la rotella
    pezzo([cerchio(x, y, .135, n=40, da=-125, a=125) + cerchio(x, y, .105, n=40, da=-125, a=125)[::-1]], oro, z, "rilievo")
    for v in (-1, 1):
        pezzo(disco(x - .070, y + v * .100, .024), oro, z + .006, "rilievo")
    pezzo([[(x + .115, y + .030), (x + .20, y + .014), (x + .20, y - .014), (x + .115, y - .030)]], oro, z + .004, "rilievo")
    pezzo(stella(x + .275, y, .110, 8, .42), oro, z + .008, "rilievo")
    pezzo(disco(x + .275, y, .020), vernice(NERO), z + .026)
    testo("Lo Sperone", RYE, 0, -.115, z, .60, vernice(tinta("#f0c766")), alt=.13, grasso=.001)
    sotto("birre · panini", 0, -.245, z, .40, vernice(CREMA), alt=.055)


@insegna("real_il_pagliaio")
def f():
    scena()
    z = tavola(tinta("#1d3866"), tinta("#122446"), 2.95, .90, 3, .008, .25)
    paglia, ombra, crema = vernice(tinta("#dba436")), vernice(tinta("#a06c1c")), vernice(CREMA)
    x0, y0 = -.98, -.27
    pezzo([[(x0 + .31 * math.cos(math.radians(a)) * (1 - .12 * math.sin(math.radians(a))), y0 + .55 * math.sin(math.radians(a))**.85) for a in range(0, 181, 9)]], paglia, z)
    r = random.Random(4)
    for _ in range(46):
        a, q = math.radians(r.uniform(12, 168)), r.uniform(.25, .92)
        x, y = x0 + .30 * q * math.cos(a), y0 + .50 * q * math.sin(a)
        pezzo(striscia([(x, y), (x + r.uniform(-.02, .02), y - .035), (x + (x - x0) * .18, y - .075)], .010), ombra if r.random() < .7 else crema, z + .0025 + .0001 * _)
    pezzo([rett(.012, .12, .002)], ombra, z - .001, x=x0, y=y0 + .60)
    pezzo([rett(.80, .020, .002)], ombra, z + .010, x=x0, y=y0 - .008)
    testo("Il Pagliaio", OLEO, .36, .0, z, 1.75, crema, "rilievo", .42)


@insegna("real_corte_della_brace")
def f():
    scena()
    z = fascia(tinta("#e6dcc4"), w=2.95, h=.86, rilievo=.55, sporco=.3)
    rame = materiale((.75, .26, .10), 1, .28, (.5, .14, .05), (4, 4, 4), .1)
    fig("flame", -1.12, .02, z, .42, rame, stile="scatola", grasso=.004)
    testo("Corte della Brace", META, .24, .0, z, 2.05, ferro(), "scatola", .34, .02, grasso=.007)


@insegna("real_del_campanile")
def f():
    scena()
    z = fascia(tinta("#741c29"), vernice(tinta("#4f111b")), w=2.75)
    oro, crema, bord = oro_dipinto(), vernice(CREMA), vernice(tinta("#4f111b"))
    x = -1.05
    for y, w, h in ((-.19, .24, .26), (.03, .21, .15), (.165, .18, .10)):                                             # tre piani
        pezzo([rett(w, h, .003)], oro, z, x=x, y=y)
        pezzo([rett(w + .035, .016, .003)], oro, z + .001, x=x, y=y + h / 2)
    pezzo([[(x - .075, .225), (x + .075, .225), (x + .030, .31), (x, .37), (x - .030, .31)]], oro, z)
    pezzo([rett(.006, .05, .001)], oro, z, x=x, y=.385)
    for y, w, h in ((-.20, .07, .13), (.025, .075, .09), (.16, .05, .055)):                                           # finestre ad arco
        pezzo([[(x - w / 2, y - h / 2), (x + w / 2, y - h / 2)] + [(x + w / 2 * math.cos(math.radians(a)), y + h / 4 + w / 2 * math.sin(math.radians(a))) for a in range(0, 181, 15)]], bord, z + .002)
    testo("Caffè del Campanile", PLAYFAIR, .24, .06, z, 2.0, crema, "rilievo", .32)
    sotto("caffè · souvenir", .24, -.25, z, .90, crema)


@insegna("real_santa_cristina")
def f():
    scena()
    m = materiale(tinta("#f2f0e6", 1.05), 0, .10, (.80, .82, .84), (3, 3, 3), .1, lucido=1)
    lato, nx, ny = .304, 9, 3                                                                                        # piastrelle vere
    forma([rett(2.72, .90, .006)], materiale(tinta("#8f8a7c"), 0, .9, sporco=.2), -.012, .012, .002)
    for i in range(nx):
        for j in range(ny):
            forma([[(p[0] + (i - nx / 2 + .5) * lato, p[1] + (j - ny / 2 + .5) * lato) for p in rett(lato - .010, lato - .010, .008)]], m, .002 * ((i * 7 + j * 3) % 3) / 3, .02, .004)
    z, blu, celeste = .0305, vernice(tinta("#1d3f94"), .03), vernice(tinta("#6f95cf"), .03)
    pezzo(telaio(2.66, .84, .02, .020), blu, z)
    pezzo(telaio(2.58, .76, .02, .008), celeste, z)
    testo("Trattoria", GREAT, 0, .20, z, .85, blu, alt=.24, grasso=.0035)
    testo("Santa Cristina", SANSITA, 0, -.09, z, 1.55, blu, alt=.30)
    limone, foglia = vernice(tinta("#f2c81e"), .03), vernice(tinta("#4d7f3a"), .03)
    for s in (-1, 1):
        for dx, dy, l, g in ((.06, .20, .17, 40), (-.13, -.20, .17, -70), (.12, -.04, .15, -10)):
            fig("linden-leaf", s * (1.04 + dx), dy, z, l, foglia, gradi=s * g, specchio=s < 0)
        for dx, dy, l, g in ((-.05, .06, .22, 0), (.07, -.20, .20, 30)):
            fig("lemon", s * (1.04 + dx), dy, z + .003, l, limone, gradi=s * g, specchio=s < 0, fondo=blu)


@insegna("real_civico_11_bandiera")
def f():
    bandiera(.6, .6)
    z = fascia(tinta("#1f3a2a"), w=.58, h=.58, tondo=.01, sporco=.15)
    forma([rett(.47, .47, .008)], materiale((.66, .42, .15), 1, .34, (.54, .32, .10), (1.5, 60, 4), .12, .15), z, .006, .002)
    nero, zz = vernice((.03, .035, .03), 0), z + .0105
    for a in (-1, 1):
        for b in (-1, 1):
            pezzo(disco(a * .205, b * .205, .010), ottone(), zz, "rilievo")
    testo("Civico", PLAYFAIR, 0, .155, zz, .24, nero, alt=.075, grasso=.001)
    testo("11", ABRIL, 0, -.015, zz, .30, nero, alt=.20)
    sotto("cucina salentina", 0, -.180, zz, .305, nero, alt=.042)


@insegna("real_degli_orsetti")
def f():
    scena()
    z = fascia(tinta("#86bfe0"), vernice(BIANCO), w=2.75)
    pelo, muso, nero, x, y = vernice(tinta("#8a5528")), vernice(tinta("#e0b888")), vernice(NERO, 0), -1.0, .05
    for s in (-1, 1):
        pezzo(disco(x + s * .155, y + .155, .075), pelo, z)
        pezzo(disco(x + s * .160, y + .162, .040), muso, z + .0045)
    pezzo(disco(x, y - .30, .20, .16), pelo, z)
    pezzo(disco(x, y, .215, .195), pelo, z + .0025)
    pezzo(disco(x, y - .055, .105, .082), muso, z + .0048)
    pezzo(disco(x, y - .015, .036, .026), nero, z + .007)
    for s in (-1, 1):
        pezzo(disco(x + s * .085, y + .055, .021, .027), nero, z + .0048)
        pezzo(disco(x + s * .085 + .006, y + .063, .007), vernice(BIANCO, 0), z + .007)
    pezzo(striscia([(x + .060 * t / 8, y - .068 - .034 * (1 - (t / 8)**2)) for t in range(-8, 9)], .014), nero, z + .007)          # sorride
    pane = materiale(tinta("#e0a850"), 0, .6, tinta("#b8732a"), (12, 12, 12), .05, .4)                              # la focaccia
    pezzo(disco(x, y - .30, .215, .105), pane, z + .004, "rilievo")
    for dx, dy in ((-.12, .01), (-.04, .045), (.05, .0), (.13, .025), (-.03, -.045), (.10, -.045)):
        pezzo(disco(x + dx, y - .30 + dy, .024, .018), vernice(tinta("#c4301f"), 0), z + .024)
    for s in (-1, 1):
        pezzo(disco(x + s * .21, y - .29, .048, .058), pelo, z + .026)
    testo("Focacceria", FREDOKA, .32, .20, z, .95, vernice(BIANCO, .06), alt=.17)
    testo("degli Orsetti", FREDOKA, .32, -.08, z, 1.75, vernice(BIANCO, .06), "rilievo", .36, contorno=(pelo, .014))


@insegna("real_salento_sogno_case")
def f():
    scena()
    z = cassonetto(tinta("#f4f3ea", 1.0))
    verde, giallo = materiale(tinta("#2f8a3c"), sporco=.06, acceso=.2), materiale(tinta("#f2b21c"), sporco=.05, acceso=.35)
    pezzo(disco(-.92, .20, .085), giallo, z)
    for a in range(0, 360, 36):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pezzo([[(-.92 + .105 * c - .010 * s, .20 + .105 * s + .010 * c), (-.92 + .150 * c, .20 + .150 * s), (-.92 + .105 * c + .010 * s, .20 + .105 * s - .010 * c)]], giallo, z)
    fig("house", -1.16, -.04, z + .002, .50, verde, fondo=materiale(BIANCO, sporco=0, acceso=.3))
    testo("Salento Sogno Case", RIGHTEOUS, .34, .05, z, 1.98, verde, "rilievo", .30)
    sotto("case nel Salento", .34, -.25, z, 1.05, verde)


# ---------------------------------------------------------------- fuori dal centro
@insegna("real_domo")
def f():
    scena()
    z = fascia(tinta("#172a56"), w=2.75, sporco=.2, rilievo=0)
    bianco = vernice(BIANCO)
    fig("sunglasses", -.86, .04, z, .72, bianco, grasso=.003)
    testo("DOMO", COMFORTAA, .43, .06, z, 1.45, bianco, "rilievo", .36, .06, grasso=.012)
    sotto("foto · ottica", .43, -.26, z, .80, bianco)


@insegna("real_bacca")
def f():
    scena()
    z = fascia(tinta("#0f5358"), w=2.75, sporco=.22)
    rosso = materiale(tinta("#c21f33"), 0, .2, sporco=.05, lucido=.8)
    fig("elderberry", -1.0, .02, z, .52, vernice(tinta("#8fae6a")))
    for px, py in ((.23, .39), (.38, .21), (.43, -.08), (.41, -.285), (.17, -.40), (-.18, -.35), (-.35, -.295)):
        pezzo(disco(-1.0 + px * .52, .02 + py * .52, .046), rosso, z + .002, "gonfia")
    testo("BACCA", LILITA, .28, .08, z, 1.55, rosso, "scatola", .40, .05)
    sotto("pizzeria con cucina", .28, -.27, z, 1.15, vernice(CREMA))


@insegna("real_arrostipizza")
def f():
    scena()
    z = cassonetto(tinta("#b81d17"), col2=tinta("#a8401c"), sporco=.34)
    giallo = materiale(tinta("#ffd23a"), sporco=.1, acceso=.35)
    tubi([[(-1.46, .015), (-.82, .015)]], materiale(BIANCO, .6, .3), z + .004, .008)
    fig("roast-chicken", -1.14, .0, z + .006, .30, giallo, stile="rilievo", gradi=90)
    testo("ARROSTIPIZZA", BUNGEE, .32, .07, z, 2.05, giallo, "rilievo", .30)
    sotto("pizze · rustici · panzerotti", .32, -.25, z, 1.55, giallo)


@insegna("real_galenica_leccese")
def f():
    scena()
    z = fascia(tinta("#9db892"), vernice(tinta("#3d5a3c")), w=2.75)
    verde = vernice(tinta("#264330"))
    fig("pestle-mortar", -1.05, -.03, z, .40, verde)
    fig("herbs-bundle", 1.09, .0, z, .40, verde, gradi=-10)
    testo("Galenica Leccese", PLAYFAIR, .02, .06, z, 1.58, verde, alt=.30, grasso=.001)
    sotto("erboristeria · cosmesi", .02, -.24, z, 1.10, verde)


@insegna("real_vento_quattro")
def f():
    scena()
    z = cassonetto(tinta("#0d9aa8"))
    bianco = materiale(BIANCO, sporco=.06, acceso=.3)
    testo("4", TITAN, -1.13, .0, z, .55, bianco, "gonfia", .66, grasso=.004)
    testo("VENTO QUATTRO", RIGHTEOUS, .30, .06, z, 2.0, bianco, "rilievo", .30, .02)
    sotto("telefonia · internet", .30, -.25, z, 1.25, bianco)


@insegna("real_coniglio_s")
def f():
    scena()
    z = cassonetto(tinta("#79b82a"), w=2.75)
    bianco = materiale(BIANCO, sporco=.05, acceso=.3)
    fig("rabbit", -.97, .0, z, .54, bianco, specchio=False)
    testo("CONIGLIO'S", TITAN, .32, .07, z, 1.80, bianco, "rilievo", .32, .02)
    sotto("smartphone · ricariche", .32, -.25, z, 1.35, bianco)


@insegna("real_ponento")
def f():
    scena()
    z = tavola(tinta("#2c6a35"), tinta("#1f4d27"), 2.95, .90, 3, .008, .28)
    crema, bruno = vernice(CREMA, .15), vernice(tinta("#3a2412"), 0)
    c = lambda h: vernice(tinta(h), .04)
    for nome, x, y, l, col, bordo in (("lemon", -1.27, .16, .24, "#f0c928", "#8f6b0c"), ("tomato", -1.03, .03, .27, "#d4311f", "#7d1a12"), ("shiny-apple", -1.25, -.17, .27, "#b8241c", "#f1c9a0"),
                                     ("orange", 1.26, .17, .24, "#f08a1c", "#fbe3b0"), ("carrot", 1.02, .02, .28, "#ea7a1c", "#8f4410"), ("grapes", 1.25, -.16, .27, "#8a4a9c", "#3a1846")):
        fig(nome, x, y, z, l, c(col), fondo=c(bordo), cima=(c("#3f8a2a"), .26) if nome in ("tomato", "grapes", "carrot") else None)
    testo("Frutta e Verdura", CAVEAT, 0, .20, z, 1.25, crema, alt=.20, grasso=.003)
    testo("Ponento", SANSITA, 0, -.11, z, 1.45, crema, "rilievo", .38, contorno=(bruno, .012))


@insegna("real_zona_libera")
def f():
    scena()
    z = fascia(tinta("#3a2418"), w=2.55, h=.88, sporco=.2, rilievo=.2)
    bianco = materiale(tinta("#eceae2"), .2, .45, sporco=.18)
    testo("Zona Libera", JOSEFINO, 0, .06, z, 2.05, bianco, "scatola", .36, .03, grasso=.004)
    sotto("cucina salentina", 0, -.27, z, .95, bianco)


@insegna("real_bestie_house")
def f():
    scena()
    z = fascia(tinta("#d49a3a"), w=2.95, sporco=.25)
    bruno, chiaro = vernice(tinta("#4a2812")), vernice(tinta("#a8701f"), .1)
    for x, y, l, g in ((-.72, .33, .11, -20), (-.40, -.34, .12, 25), (.10, .35, .10, 10), (.62, -.34, .11, -15), (.78, .33, .12, 20), (1.40, .33, .10, -10), (-1.40, .30, .10, 15)):
        zampa = disco(0, -.12 * l, .27 * l, .22 * l) + sum((disco(a * l, b * l, .10 * l, .14 * l) for a, b in ((-.36, .12), (-.14, .33), (.14, .33), (.36, .12))), [])
        c, q = math.cos(math.radians(g)), math.sin(math.radians(g))
        pezzo([[(x + u * c - v * q, y + u * q + v * c) for u, v in b] for b in zampa], chiaro, z)
    fig("labrador-head", -1.17, -.02, z, .46, bruno, alt=.50)
    fig("cat", 1.17, -.08, z, .50, bruno)
    testo("BESTIE HOUSE", LILITA, 0, .05, z, 1.66, bruno, "rilievo", .30, .03, contorno=(vernice(CREMA), .012))
    sotto("tutto per gli animali", -.0, -.20, z, 1.15, bruno)


@insegna("real_viva_minerva")
def f():
    scena()
    z = fascia(tinta("#93291c"), vernice(tinta("#5e170f")), w=2.75)
    oro, crema = oro_dipinto(), vernice(CREMA)
    fig("owl", -1.02, .0, z, .50, oro, alt=.62, stile="dipinta", fondo=vernice(tinta("#4a120c")))
    testo("Viva Minerva", CINZEL, .27, .06, z, 1.80, crema, "rilievo", .32, .01, 800, .003)
    sotto("libri · eventi", .27, -.26, z, .80, crema)


@insegna("real_muscarda")
def f():
    scena()
    z = cassonetto(tinta("#f0e2bc"), w=2.95)
    rosso, oro = materiale(tinta("#c0231c"), sporco=.08, acceso=.2), materiale(tinta("#d98f2e"), 0, .5, tinta("#b56a1c"), (9, 9, 9), .05, .3, .15)
    fig("dumpling", -1.02, .0, z, .50, oro, stile="rilievo", gradi=42, fondo=vernice(tinta("#7a3f12")))
    testo("Rosticceria", LOBSTER, .30, .215, z, .90, rosso, alt=.20)
    testo("Muscarda", LOBSTER, .30, -.07, z, 1.65, rosso, "rilievo", .42)


@insegna("real_muscara")
def f():
    scena()
    smalto, ruggine = dict(sporco=.18, lucido=1., rilievo=.02), materiale(tinta("#8a4a26"), 0, .9, tinta("#5a2a14"), (20, 20, 20), 0)
    z = fascia(tinta("#f3e3cf"), w=2.75, h=.90, tondo=.12, **smalto)
    r = random.Random(3)
    for x, y, q in ((1.30, .36, .036), (-1.30, -.37, .040), (.52, .425, .016), (-.35, -.43, .020), (1.345, -.12, .014)):       # smalto saltato agli orli
        for i in range(9):
            pezzo(disco(x + r.gauss(0, q * .5), y + r.gauss(0, q * .35), q * r.uniform(.25, .6), q * r.uniform(.2, .5)), ruggine, z + .002 + .0003 * i)
        if y > -.3:                                                                                                  # la colatura, se sotto c'è ancora lamiera
            pezzo(striscia([(x, y), (x + .003, y - q * 1.6), (x, y - q * 3)], q * .22), materiale(tinta("#b98a62"), 0, .9, sporco=0), z + .0015)
    menta, rosa = tinta("#7fcdb4"), tinta("#e2708c")
    pezzo(telaio(2.66, .81, .10, .028), vernice(menta), z)
    forma([cerchio(-.99, 0, .285, n=50)[:-1]], materiale(menta, 0, .15, sporco=.08, lucido=1), z, .004, .003)
    fig("ice-cream-cone", -.99, .0, z + .0105, .40, vernice(tinta("#c98a45")), alt=.52, fondo=vernice(tinta("#fbf1dc")), cima=(vernice(rosa), .10))
    testo("Cremeria", YESTER, .44, .235, z, .85, vernice(tinta("#3f9c84")), alt=.21, grasso=.002)
    testo("Muscara", YESTER, .30, -.045, z, 1.60, vernice(rosa), "rilievo", .37, grasso=.004)
    sotto("gelati · spumoni · creme", .34, -.300, z, 1.30, vernice(tinta("#3f9c84")), alt=.075)


@insegna("real_stazione")
def f():
    scena()
    z = fascia(tinta("#3a1f52"), w=2.95, sporco=.2)
    bianco, nero, x = vernice(BIANCO), vernice(NERO, 0), -1.03
    forma([cerchio(x, 0, .315, n=60)[:-1]], ferro(), z, .02, .008)
    forma([cerchio(x, 0, .285, n=60)[:-1]], materiale(BIANCO, sporco=.1, acceso=.3), z + .036, .001, .0005)
    zz = z + .0385
    for i in range(12):
        c, s = math.cos(math.radians(30 * i)), math.sin(math.radians(30 * i))
        a, b, g = .20 if i % 3 == 0 else .225, .262, .011 if i % 3 == 0 else .006
        pezzo([[(x + a * c - g * s, a * s + g * c), (x + b * c - g * s, b * s + g * c), (x + b * c + g * s, b * s - g * c), (x + a * c + g * s, a * s - g * c)]], nero, zz)
    for gradi, lungo, g in ((55, .135, .014), (145, .205, .010)):
        c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
        pezzo([[(x - .04 * c - g * s, -.04 * s + g * c), (x + lungo * c - g * .5 * s, lungo * s + g * .5 * c), (x + lungo * c + g * .5 * s, lungo * s - g * .5 * c), (x - .04 * c + g * s, -.04 * s - g * c)]], nero, zz + .002)
    pezzo(disco(x, 0, .020), nero, zz + .004)
    testo("Bar Stazione", OSWALD, .37, .0, z, 1.80, bianco, "rilievo", .36, .03, 600)


@insegna("real_ginnastica")
def f():
    scena()
    z = fascia(tinta("#1f4f96"), w=2.95, sporco=.22)
    bianco = vernice(BIANCO)
    forma([rett(.46, .66, .012)], materiale(tinta("#123a7a"), 0, .2, sporco=.12, lucido=.6, acceso=.1), z, .03, .004, -1.17, 0)          # il cartello dei tabacchi
    zz = z + .0385
    pezzo(telaio(.43, .63, .010, .012), bianco, zz, x=-1.17)
    testo("T", ALFA, -1.17, .0, zz, .32, bianco, alt=.42)
    testo("Caffè Ginnastica", OLEO, .30, .06, z, 1.95, bianco, "rilievo", .38)
    sotto("sali e tabacchi · caffè", .30, -.27, z, 1.25, bianco)


@insegna("real_dak")
def f():
    scena()
    z = cassonetto(tinta("#f4f3ec", 1.0))
    verde = materiale(tinta("#17502f"), sporco=.05, acceso=.15)
    fig("shopping-cart", -.98, .02, z, .54, verde, grasso=.004)
    testo("DAK", ARCHIVO, .38, .07, z, 1.45, verde, "rilievo", .44, .08)
    sotto("spesa di tutti i giorni", .38, -.28, z, 1.30, verde)


@insegna("real_il_loggiato")
def f():
    scena()
    z, m = pietra(2.95, .90), ottone()
    solco = materiale((.33, .24, .13), 0, .9, sporco=0)
    for i in range(3):                                                                                              # tre archetti incisi
        x = -1.24 + i * .24
        pezzo([[(x + .105 * math.cos(math.radians(a)), .10 + .105 * math.sin(math.radians(a))) for a in range(0, 181, 10)] + [(x - .105, -.24), (x - .082, -.24)]
               + [(x + .082 * math.cos(math.radians(a)), .10 + .082 * math.sin(math.radians(a))) for a in range(180, -1, -10)] + [(x + .082, -.24), (x + .105, -.24)]], solco, z)
        pezzo([rett(.045, .018, .002)], solco, z + .0006, x=x + .12, y=.09)
    pezzo([rett(.045, .018, .002)], solco, z + .0006, x=-1.36, y=.09)
    pezzo([rett(.78, .018, .002)], solco, z + .0006, x=-1.0, y=-.255)
    testo("Il Loggiato", CINZEL, .42, .0, z, 1.80, m, "rilievo", .34, .04, 800, contorno=(solco, .007))


@insegna("real_non_solo_selfie")
def f():
    scena()
    z = fascia(tinta("#1f5fa8"), w=2.75, sporco=.2, rilievo=0)
    bianco = vernice(BIANCO)
    fig("photo-camera", -.98, .01, z, .56, bianco)
    testo("Non Solo Selfie", RIGHTEOUS, .33, .06, z, 1.80, bianco, "rilievo", .32)
    sotto("stampe · fototessere", .33, -.25, z, 1.20, bianco)


@insegna("real_la_guglia")
def f():
    scena()
    z = fascia(tinta("#1f4a2e"), vernice(tinta("#12301d")), w=2.75)
    oro, crema, x = oro_dipinto(), vernice(CREMA), -1.05
    for y, w, h in ((-.315, .30, .05), (-.265, .24, .05), (-.17, .16, .13), (-.09, .21, .025), (-.02, .125, .11), (.045, .165, .022), (.10, .09, .08), (.148, .12, .018)):   # guglia barocca a piani
        pezzo([rett(w, h, .004)], oro, z, x=x, y=y)
    pezzo([[(x - .040, .155), (x + .040, .155), (x + .010, .30), (x - .010, .30)]], oro, z)
    pezzo(disco(x, .315, .020), oro, z)
    pezzo([rett(.007, .07, .001)], oro, z, x=x, y=.36)
    pezzo([rett(.036, .007, .001)], oro, z, x=x, y=.368)
    for s in (-1, 1):
        for y, d in ((-.12, .098), (.0, .078), (.10, .056)):
            fig("curled-leaf", x + s * d, y - .035, z, .075, oro, specchio=s > 0)
    testo("Pizzeria", PLAYFAIR, .24, .225, z, .75, crema, alt=.17, grasso=.001)
    testo("La Guglia", PLAYFAIR, .24, -.06, z, 1.65, crema, "rilievo", .38)


@insegna("real_desper")
def f():
    scena()
    z = cassonetto(tinta("#14234f"), luce=.3)
    bianco, giallo = materiale(BIANCO, sporco=.05, acceso=.3), materiale(tinta("#ffce1f"), sporco=.05, acceso=.4)
    pezzo(stella(-1.12, .02, .27, 5, .46), giallo, z, "rilievo")
    testo("DESPER", FREDOKA, .28, .07, z, 1.95, bianco, "rilievo", .40, .04)
    sotto("spesa di tutti i giorni", .28, -.27, z, 1.35, bianco)


@insegna("real_riva")
def f():
    scena()
    z = fascia(tinta("#4fb3a5"), vernice(BIANCO), w=2.75)
    bianco, scura = vernice(BIANCO), vernice(tinta("#1f6f70"))
    fig("big-wave", -1.0, .02, z, .52, bianco, fondo=scura)
    testo("Pasticceria", OLEO, .33, .245, z, .85, bianco, alt=.16)
    testo("Riva", LOBSTER, .33, -.035, z, 1.05, bianco, "rilievo", .31)
    sotto("pasticciotti · dolci salentini", .33, -.295, z, 1.40, bianco, alt=.078)


@insegna("real_conat")
def f():
    scena()
    z = cassonetto(tinta("#f4f3ec", 1.0))
    verde, bianco = materiale(tinta("#2b9a4a"), sporco=.12, acceso=.25), materiale(BIANCO, sporco=.05, acceso=.3)
    forma([rett(3.0, .52, .002)], verde, z, .001, .0004, 0, .165)
    testo("CONAT", COMFORTAA, 0, .155, z + .002, 1.75, bianco, "rilievo", .33, .08, grasso=.016)
    sotto("spesa di tutti i giorni", 0, -.24, z, 1.75, verde, alt=.13)


@insegna("real_valle_del_re")
def f():
    scena()
    z = tavola((.36, .17, .075), (.17, .07, .03), 2.95, .90, 5, 0, .35)
    for x in (-1.36, 1.36):                                                                                         # cerchi di botte
        forma([rett(.075, .94, .006)], ferro((.10, .085, .07)), z - .004, .004, .003, x, 0)
        for y in (-.36, -.12, .12, .36):
            pezzo(disco(x, y, .012), ferro((.2, .18, .16)), z + .006, "rilievo")
    oro = materiale((.80, .48, .12), 1, .28, (.60, .32, .07), (8, 8, 8), .1)
    fig("crown", -.99, .20, z, .36, oro, stile="rilievo")
    fig("grapes", -.99, -.13, z, .40, oro, alt=.40, stile="rilievo", grasso=.003)
    testo("Cantine", PLAYFAIR, .30, .235, z, .70, vernice(CREMA), alt=.15)
    testo("Valle del Re", PLAYFAIR, .30, -.01, z, 1.70, vernice(CREMA), "rilievo", .32)
    sotto("prodotti tipici", .30, -.29, z, .90, vernice(CREMA))


@insegna("real_fiorentina_bandiera")
def f():
    bandiera(.8, .8)
    nero, oro = ferro(), materiale((.62, .36, .10), 1, .3, sporco=.1)
    tubi([[(-.36, .385), (.36, .385)], [(-.36, .385), (-.36, -.13)], [(.36, .385), (.36, -.13)]], nero, .012, .010)
    for s in (-1, 1):
        tubi([[(s * (.27 + .06 * k / 40 * math.cos(k * .30)), .31 + .06 * k / 40 * math.sin(k * .30)) for k in range(41)]], nero, .012, .007)
        tubi([[(s * (.27 + .05 * k / 40 * math.cos(k * .30)), -.06 + .05 * k / 40 * math.sin(k * .30)) for k in range(41)]], nero, .012, .006)
    legno = materiale((.42, .20, .08), 0, .5, (.26, .11, .04), (20, 2, 6), .15, .3)
    fig("barrel", .14, .10, .010, .27, legno, stile="rilievo", fondo=nero)
    fig("grapes", -.15, .13, .010, .34, materiale(tinta("#6d2a6a"), 0, .25, sporco=.05, lucido=.6), alt=.36, stile="rilievo", fondo=nero, cima=(vernice(tinta("#4f8a3a")), .24))
    forma([rett(.77, .27, .02)], vernice(tinta("#5e1524")), .014, .012, .005, 0, -.255)
    pezzo(telaio(.735, .235, .012, .005), oro, .0365, y=-.255)
    crema = vernice(CREMA)
    testo("Cantina", OLEO, 0, -.190, .0365, .30, crema, alt=.065)
    testo("Fiorentina", OLEO, 0, -.262, .0365, .46, crema, alt=.080)
    sotto("vini del Salento", 0, -.340, .0365, .36, crema, alt=.040)


@insegna("real_katy")
def f():
    scena(.35, .22, "AgX")
    nero, rosa, azzurro = materiale(NERO, 0, .35, sporco=.12, lucido=.3), materiale((1, .06, .32), sporco=0, acceso=7), materiale((.05, .55, 1), sporco=0, acceso=4.5)
    forma([rett(2.35, .92, .05)], nero, 0, .05, .012)
    forma(telaio(2.37, .94, .06, .03), materiale((.45, .45, .47), 1, .3), .05, .02, .006)
    tubi(lettere(testo="Katy Bar", font=PACIFICO, larg=1.62, neon=True), rosa, .115, .012, 0, .045)
    tubi([[(-.95 + 1.9 * t / 40, -.345 + .018 * math.sin(t / 40 * 4 * math.pi)) for t in range(41)]], azzurro, .10, .009)
    for x in (-.62, -.05, .55):                                                                                     # supporti dei tubi
        pezzo(disco(x, -.345, .014), materiale((.5, .5, .52), .8, .4), .07, "rilievo")


@insegna("real_eurospan")
def f():
    scena()
    z = cassonetto(tinta("#c21a1a"))
    bianco = materiale(BIANCO, sporco=.05, acceso=.35)
    testo("EUROSPAN", RACING, -.10, .07, z, 2.35, bianco, "rilievo", .36, .02)
    pezzo(stella(1.30, .20, .105), bianco, z, "rilievo")
    pezzo(striscia([(-1.28 + 2.3 * t / 20, -.150 + .012 * t / 20) for t in range(21)], .028), bianco, z)
    sotto("spesa di tutti i giorni", -.10, -.28, z, 1.40, bianco)


@insegna("real_cristallo")
def f():
    scena(cielo=.8)
    z = fascia(tinta("#4b2a78"), w=2.75, h=.84, sporco=.18, rilievo=0)
    luce, vetro = materiale(tinta("#e9dcff"), sporco=0, acceso=1.6), materiale(tinta("#8f74c4"), 0, .05, sporco=.02, lucido=1)
    testo("Café Cristallo", RIGHTEOUS, 0, .0, z, 2.25, vetro, "rilievo", .40, .02, contorno=(luce, .016))


@insegna("real_acqua___shampoo")
def f():
    scena()
    z = cassonetto(tinta("#f3f3ee", 1.0), w=2.95)
    bord = materiale(tinta("#7a1f3a"), sporco=.05, acceso=.15)
    r = random.Random(8)
    for x, y, g in ((-1.20, .10, .17), (-.98, -.16, .12), (-1.27, -.22, .085), (-.95, .20, .075), (1.25, -.10, .15), (1.10, .20, .10), (1.33, .22, .065), (1.05, -.27, .06), (-1.05, .33, .035), (1.21, .34, .03)):
        c = tinta(r.choice(("#a9d4ea", "#c5b8e6", "#b4e2dc", "#e6bcd2")))
        pezzo(disco(x, y, g), materiale(c, 0, .15, scuro(c, .85), (3, 3, 3), 0, acceso=.3, lucido=1), z, "gonfia")
        pezzo(disco(x - g * .35, y + g * .38, g * .20, g * .13), materiale(BIANCO, sporco=0, acceso=.6), z + .042)
    testo("Acqua & Shampoo", SANSITA, .06, .06, z, 1.75, bord, "rilievo", .32)
    sotto("profumeria · casa", .06, -.25, z, 1.05, bord)


@insegna("real_da_giampaolo")
def f():
    scena()
    z = fascia(tinta("#efe0ba"), vernice(tinta("#6b3b1c")), w=2.35, h=.84, sporco=.35)
    bruno = vernice(tinta("#6b3b1c"))
    fig("coffee-cup", -.80, .01, z, .46, bruno)
    testo("Da Giampaolo", KAUSHAN, .25, .0, z, 1.42, bruno, alt=.40, grasso=.002)


@insegna("real_familia")
def f():
    scena()
    z = cassonetto(tinta("#0f4a35"), luce=.3)
    bianco = materiale(BIANCO, sporco=.05, acceso=.32)
    testo("FAMILIA", LILITA, 0, .07, z, 2.2, bianco, "rilievo", .42, .05)
    sotto("spesa di tutti i giorni", 0, -.28, z, 1.45, bianco)


@insegna("real_dolci_e_paraggi")
def f():
    scena()
    z = fascia(tinta("#234a86"), vernice(tinta("#16315c")), w=2.95)
    crema, x = vernice(CREMA), -1.07
    pasta = materiale(tinta("#e0a044"), 0, .4, tinta("#b8702a"), (7, 7, 7), .04, .3, lucido=.5)
    def ovale(a, b, onde=0.):                                                                                       # il pasticciotto: ovale a punta, bordo increspato
        return [[(x + a * math.cos(t) * (1 + onde * math.cos(30 * t)), .01 + b * math.copysign(abs(math.sin(t))**1.15, math.sin(t)) * (1 + onde * math.cos(30 * t))) for t in [k * math.pi / 120 for k in range(240)]]]
    forma(ovale(.300, .185, .022), materiale(tinta("#c98a3a"), 0, .5, tinta("#8f551c"), (9, 9, 9), .04, .4), z, .010, .006)
    forma(ovale(.255, .145), pasta, z + .014, .012, .030)
    for dx, g in ((-.10, .05), (.0, .065), (.10, .05)):                                                              # riflessi dell'uovo spennellato
        pezzo(striscia([(x + dx + .02 * t / 6, .01 + g * t / 6) for t in range(-6, 7)], .012), vernice(tinta("#8f4e18"), 0), z + .087)
    pezzo(disco(x - .10, .085, .060, .016), vernice(tinta("#ffe3a8"), 0), z + .087)
    testo("Dolci e Paraggi", LOBSTER, .30, .06, z, 1.90, crema, "rilievo", .36)
    sotto("bar · pasticceria", .30, -.27, z, 1.0, crema)


# ---------------------------------------------------------------- le prime quattro
@insegna("real_scalone")
def f():
    scena()
    legno = materiale((.16, .055, .02), 0, .35, (.05, .016, .007), (1.2, 26, 6), .25, .35, lucido=.4)
    crema = materiale((.86, .74, .50), 0, .3, (.76, .62, .38), (2, 2, 2), .4)
    rosso = materiale((.33, .008, .03), 0, .12, sporco=.06, lucido=1)
    oro, bruno = materiale((.80, .50, .16), 1, .24, sporco=.15), materiale((.16, .05, .02), sporco=0)
    forma(telaio(3.1, .9, .03, .12), legno, 0, .05, .022)
    forma([rett(2.95, .75, .01)], crema, -.03, .02, .001)
    forma(telaio(2.80, .60, .02, .0125), oro, 0, .004, .002)
    testo("Pasticceria", PLAYBALL, -.85, .07, 0, .90, bruno, grasso=.0015)
    sotto("pasticciotti · dolci salentini", -.85, -.17, 0, .92, bruno)
    testo("Scalone", LOBSTER, .46, .035, 0, 1.55, rosso, "gonfia")


@insegna("real_cose_costose")
def f():
    scena()
    marmo = materiale((.88, .87, .84), 0, .16, (.72, .72, .72), (1.6, 2.6, 2), .10, lucido=.4, vene=((.23, .23, .25), (1.1, 2.3, 1)))
    m, bronzo = ottone(), materiale((.20, .10, .025), .3, .4, sporco=.05)           # scritta piccola: scura, se no sul marmo sparisce
    forma([rett(3.0, .86, .015)], marmo, 0, .04, .008)
    testo("Cose Costose", CINZEL, 0, .075, .059, 2.3, m, "scatola", None, .03, 900, .004)
    testo("ORO · ARGENTO", CINZEL, 0, -.245, .057, 1.02, bronzo, spazio=.12, peso=700, grasso=.0024)
    for s in (-1, 1):
        forma([rett(.72, .008, .002)], m, .06, .004, .002, s * .98, -.245)
        for t in (-1, 1):
            forma(disco(0, 0, .022), m, .056, .006, .008, s * 1.42, t * .35)


@insegna("real_pizza_follia")
def f():
    scena(.35, .22, "AgX")
    nero, telaietto = materiale((.018, .018, .022), 0, .35, sporco=.12, lucido=.3), materiale((.45, .45, .47), 1, .3)
    rosso = materiale((1, .035, .03), sporco=0, acceso=7)
    verde, giallo = materiale((.03, 1, .16), sporco=0, acceso=4.5), materiale((1, .45, .04), sporco=0, acceso=5)
    forma([rett(3.1, .92, .05)], nero, 0, .05, .012)
    forma(telaio(3.12, .94, .06, .035), telaietto, .05, .02, .006)
    tubi(lettere(testo="Pizza Follia", font=PACIFICO, larg=2.27, neon=True), rosso, .115, .0105, -.27)
    tubi([[(-1.35, y), (.95, y)] for y in (-.36, .37)], verde, .10, .008)
    tubi([[(-.22, .17), (0, -.28), (.22, .17)], cerchio(0, .15, .24, .075, 24, 0, 180), [(-.24, .15), (.24, .15)]], giallo, .11, .0105, 1.18)
    tubi([cerchio(-.07, .08, .04), cerchio(.075, .06, .035), cerchio(0, -.08, .03)], rosso, .11, .008, 1.18)


@insegna("real_tuttocento")
def f():
    scena()
    z = cassonetto((.95, .50, .012), luce=.55, sporco=.22, col2=(.90, .56, .05))
    rosso = materiale((.62, .008, .008), 0, .3, (.52, .02, .012), sporco=.10, acceso=.3)
    testo("TUTTOCENTO", TITAN, 0, .075, z, 2.55, rosso, "rilievo")
    sotto("casalinghi · regali", 0, -.25, z, 1.3, rosso, alt=None, spazio=0)


disegna_tutte()
