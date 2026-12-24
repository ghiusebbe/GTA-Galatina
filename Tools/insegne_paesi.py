"""Le insegne dei locali più in vista negli altri paesi (quelli vicini ai punti delle missioni), una funzione per insegna.
Le altre 2.600 le compone il gioco da sole: pannello colorato, nome e icona. Se qui c'è un'immagine, vince lei.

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


# ---------------------------------------------------------------- Lecce
@insegna("lecce_vecchia_edicola_cremonesini")
def f():
    scena()
    z = fascia(tinta("#1c4630"), vernice(tinta("#0f2a1c")), oro_dipinto(), 3.05, tondo=.01)
    crema = vernice(CREMA)
    fig("newspaper", -1.14, .0, z, .46, crema)
    testo("Vecchia Edicola", PLAYFAIR, .26, .225, z, 1.25, vernice(tinta("#e8b84a")), alt=.19)
    testo("CREMONESINI", ALFA, .26, -.03, z, 2.05, crema, "rilievo", .27, .04)
    sotto("giornali · riviste", .26, -.29, z, 1.05, crema)


@insegna("lecce_arvino")
def f():
    scena()
    z = tavola((.20, .06, .035), (.09, .025, .014), 2.75, .88, 3, .006, .25)
    crema, oro = vernice(CREMA), oro_dipinto()
    pezzo(telaio(2.60, .74, .06, .010), oro, z)
    fig("wine-glass", -.98, .0, z, .34, crema, alt=.56)
    testo("Arvino", LOBSTER, .28, .06, z, 1.50, crema, "rilievo", .42)
    sotto("caffè · aperitivi", .28, -.26, z, .90, oro)


@insegna("lecce_madis")
def f():
    scena()
    z = fascia(tinta("#e9e3d6", 1.1), w=2.75, h=.80, sporco=.18, rilievo=.35)
    nero = materiale((.012, .012, .014), 0, .3, sporco=.05, lucido=.3)
    testo("MADIS", JOSEFINO, 0, .06, z, 1.95, nero, "scatola", .34, .30, grasso=.002)
    sotto("moda donna · uomo", 0, -.25, z, 1.05, nero, JOSEFINO, .075, .12)


@insegna("lecce_loiagono")
def f():
    scena()
    z, m = lastra((.018, .021, .028), (.115, .095, .06), 2.95), ottone()
    fig("diamond-ring", -1.08, .01, z, .38, m, stile="rilievo", grasso=.003)
    testo("LOIAGONO", CINZEL, .26, .06, z, 1.95, m, "rilievo", .28, .08, 800)
    testo("ORO · ARGENTO", CINZEL, .26, -.24, z, .95, vernice(tinta("#d9b36a")), spazio=.12, peso=700, grasso=.0024)


@insegna("lecce_tobacco_bottega")
def f():
    scena()
    z = tavola(tinta("#7a4a22"), tinta("#4e2b12"), 3.0, .90, 4, .012, .3)
    crema, nero = vernice(CREMA, .2), vernice(NERO, .1)
    fig("smoking-pipe", -1.07, -.10, z, .62, crema)
    for i in range(4):                                                         # il fumo che sale dal fornello
        pezzo(disco(-1.29 + (.0, .045, .015, .075)[i], .085 + .075 * i, .020 + .011 * i, .016 + .009 * i), crema, z + .001 * i)
    testo("Tobacco Bottega", RYE, .34, .05, z, 1.90, crema, "rilievo", .30, contorno=(nero, .010))
    sotto("sali e tabacchi", .34, -.26, z, .95, crema)


@insegna("lecce_giuli_ss")
def f():
    scena()
    z = fascia(tinta("#f6dfa0"), vernice(tinta("#c9573f")), w=2.75)
    rosso, pane = vernice(tinta("#c9573f")), materiale(tinta("#d98f34"), 0, .45, tinta("#a9601c"), (9, 9, 9), .05, .3, lucido=.3)
    fig("croissant", -.95, .0, z, .54, pane, stile="gonfia", fondo=vernice(tinta("#7a3f12")))
    testo("Giuli'ss", PACIFICO, .33, .06, z, 1.35, rosso, "rilievo", .46)
    sotto("caffè · cornetti · pasticciotti", .33, -.305, z, 1.50, rosso)


@insegna("lecce_palmieli")
def f():
    scena()
    verde = tinta("#1f6b52")
    z = fascia(tinta("#f0e4c4"), vernice(verde), w=2.75, tondo=.10, lucido=.8, sporco=.18, rilievo=.02)
    pezzo(telaio(2.55, .70, .08, .010), vernice(verde), z)
    for s in (-1, 1):
        fig("palm-tree", s * 1.03, .0, z, .42, vernice(verde), alt=.54, specchio=s < 0)
    testo("Palmieli", RIGHTEOUS, 0, .06, z, 1.40, vernice(tinta("#9c2a1e")), "rilievo", .36, .03)
    sotto("caffè · cornetti · pasticciotti", 0, -.235, z, 1.40, vernice(verde))


@insegna("lecce_saromi")
def f():
    scena()
    z = cassonetto(tinta("#f3f5f4", 1.0), w=2.75)
    blu = materiale(tinta("#1b4fa0"), sporco=.05, acceso=.2)
    testo("SAROMI", COMFORTAA, 0, .12, z, 1.85, blu, "rilievo", .32, .08, grasso=.010)
    fig("sunglasses", -.78, -.24, z, .44, materiale(tinta("#e0532f"), sporco=.05, acceso=.2), grasso=.002)
    sotto("occhiali · lenti", .22, -.24, z, 1.15, blu, alt=.11)


@insegna("lecce_la_tipoglafia")
def f():
    scena()
    z = tavola((.13, .055, .028), (.05, .020, .010), 3.05, .90, 2, 0, .2)
    chiaro, nero = materiale(tinta("#c99a5c"), 0, .5, tinta("#a4743a"), (2, 26, 6), .25, .4), vernice((.03, .025, .022), .02)
    r, nome, passo = random.Random(5), "LA TIPOGLAFIA", .218
    for i, c in enumerate(nome):                                               # ogni lettera sul suo blocchetto di legno, come in tipografia
        if c == " ":
            continue
        x, y, g = (i - (len(nome) - 1) / 2) * passo, .09 + r.uniform(-.018, .018), r.uniform(-4, 4)
        forma(gira([rett(.198, .36, .010)], g), chiaro, z, .030, .005, x, y)
        a = lettere(testo=c, font=ALFA if i % 3 else ABRIL, larg=.150, alt=.255, spazio=0, peso=None, tondo=.0008, allarga=.001)
        pezzo(gira(a, g), nero, z + .0405, "dipinta", x, y)
    sotto("cucina salentina", 0, -.29, z, 1.15, vernice(CREMA), alt=.10)


@insegna("lecce_il_panettiere")
def f():
    scena()
    z = tavola(tinta("#c9995c"), tinta("#94652f"), 3.05, .90, 3, .016, .3)
    bruno, pane = materiale((.045, .016, .007), 0, .6, sporco=.03), materiale(tinta("#dc9a45"), 0, .6, tinta("#a8611f"), (10, 10, 10), .05, .5)
    fig("bread", -1.12, .02, z, .50, pane, stile="gonfia", fondo=bruno)
    fig("wheat", 1.20, .0, z, .44, bruno)
    testo("Il Panettiere", LOBSTER, .04, .07, z, 1.56, bruno, "rilievo", .42)
    sotto("pane · friselle · pizzi", .06, -.27, z, 1.25, bruno)


@insegna("lecce_citta_del_luna")
def f():
    scena()
    z = cassonetto(tinta("#1a2a66"), luce=.35)
    giallo = materiale(tinta("#ffdc5a"), sporco=.04, acceso=.5)
    c = [(-1.14 + .29 * math.cos(math.radians(a)), .29 * math.sin(math.radians(a))) for a in range(50, 311, 5)]
    d = [(-1.14 + .29 * math.cos(math.radians(50)) - .33 * math.sin(math.radians(a)), .222 * math.cos(math.radians(a))) for a in range(175, 4, -5)]
    pezzo([c + d], giallo, z, "gonfia")
    for x, y, q in ((-.86, .24, .050), (-1.00, .02, .034), (-.84, -.24, .040), (1.36, .30, .036), (1.36, -.27, .034)):
        pezzo(stella(x, y, q), giallo, z)
    colori = [materiale(tinta(h), sporco=.04, acceso=.35) for h in ("#ff6f59", "#ffd23f", "#5ad1a0", "#6fc3ff", "#ff9ecb")]
    x, parole = -.71, "CITTÀ DEL LUNA"
    larghe = [.105 if q == " " else .080 if q == "I" else .165 for q in parole]
    for i, q in enumerate(parole):
        if q != " ":
            a = lettere(testo=q, font=TITAN, larg=.150, alt=.245 if q == "À" else .195, spazio=0, peso=None, tondo=.0015, allarga=0.)
            pezzo(gira(a, (-7, 6, -4, 8, -6)[i % 5]), colori[i % 5], z, "rilievo", x + larghe[i] / 2, .09 + (.022 if i % 2 else -.022) + (.025 if q == "À" else 0))
        x += larghe[i]
    sotto("giochi · giocattoli", .28, -.24, z, 1.25, materiale(BIANCO, sporco=.04, acceso=.35), alt=.10)


@insegna("lecce_mardinucci_laboratory")
def f():
    scena()
    azzurro, corallo = tinta("#8fd0d8"), vernice(tinta("#e0604f"))
    z = fascia(tinta("#fbf3e4"), w=2.95, h=.90, tondo=.05, sporco=.18, lucido=.6, rilievo=.02)
    for i in range(13):                                                        # la tenda a righe della gelateria
        if i % 2 == 0:
            x = (i - 6) * .2215
            pezzo([[(x - .105, .43), (x + .105, .43), (x + .105, .315)] + [(x + .105 * math.cos(math.radians(a)), .315 - .05 * math.sin(math.radians(a))) for a in range(0, 181, 15)]], vernice(azzurro), z)
    fig("ice-cream-cone", -1.18, -.09, z, .30, vernice(tinta("#c98a45")), alt=.50, fondo=vernice(tinta("#fff8ea")), cima=(corallo, .10))
    testo("Mardinucci", LILITA, .16, .02, z, 1.95, corallo, "rilievo", .32)
    testo("LABORATORY", JOSEFINO, -.32, -.27, z, .85, vernice(tinta("#2f7f88")), alt=.085, spazio=.12)
    sotto("gelati · spumoni", .72, -.27, z, .85, vernice(tinta("#2f7f88")))


# ---------------------------------------------------------------- Gallipoli
@insegna("gallipoli_cannedo")
def f():
    scena()
    z = tavola(tinta("#2c6ea6"), tinta("#1d4f7e"), 3.05, .90, 4, .010, .3, scrosta=(tinta("#b9a27c"), .22))      # assi di una barca
    bianco = vernice(BIANCO, .15)
    fig("anchor", -1.12, .0, z, .54, bianco)
    testo("CANNEDO", OSWALD, .30, .07, z, 1.95, bianco, "rilievo", .38, .07, 700)
    sotto("caffè · cornetti · pasticciotti", .30, -.27, z, 1.50, bianco)


@insegna("gallipoli_la_penisora")
def f():
    scena()
    z = fascia(tinta("#f2e6cc"), vernice(tinta("#1f5f8c")), w=2.95)
    blu, rosso = vernice(tinta("#1f5f8c")), vernice(tinta("#c9432e"))
    fig("fishing-boat", -1.04, .03, z, .56, blu)
    onde(-1.36, -.72, -.285, vernice(tinta("#4f9fc0")), z)
    testo("La Penisora", KAUSHAN, .32, .06, z, 1.85, rosso, "rilievo", .42)
    sotto("cucina salentina", .32, -.27, z, .95, blu)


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
    testo("La Lampala", KAUSHAN, 0, -.232, .0365, .58, crema, alt=.125)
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
    scena()
    z = cassonetto(tinta("#1583a8"), col2=tinta("#106a90"), sporco=.32)
    bianco, oro = materiale(BIANCO, sporco=.06, acceso=.3), materiale(tinta("#ffce4a"), sporco=.05, acceso=.45)
    x, y = -1.08, -.06                                                          # essere o non essere: un pesce con la corona
    corpo = [(x + .30 * math.cos(math.radians(a)) - .02, y + .155 * math.sin(math.radians(a))) for a in range(25, 336, 8)]
    pezzo([corpo + [(x + .36, y - .155), (x + .31, y), (x + .36, y + .155)]], bianco, z)
    pezzo(disco(x - .20, y + .035, .020), vernice(tinta("#0e4a66"), 0), z + .002)
    pezzo(striscia([(x - .10 + .045 * math.cos(math.radians(a)), y + .11 * math.sin(math.radians(a))) for a in range(-80, 81, 16)], .014), vernice(tinta("#0e4a66"), 0), z + .002)
    fig("queen-crown", x - .13, y + .235, z + .003, .20, oro, gradi=8)
    testo("Pesce Flesco", LILITA, .34, .15, z, 1.80, bianco, "rilievo", .27)
    testo("da Amleto", OLEO, .34, -.115, z, 1.05, oro, alt=.21, grasso=.002)
    sotto("cucina salentina", .34, -.315, z, .90, bianco, alt=.075)


@insegna("gallipoli_la_palanza")
def f():
    scena()
    z = tavola(tinta("#e4e0d2"), tinta("#c2bba6"), 3.05, .90, 4, .012, .3, scrosta=(tinta("#7fa3a8"), .28))
    blu, corallo = vernice(tinta("#1c4a70")), vernice(tinta("#d9573a"))
    fig("fishing-net", -1.12, .0, z, .56, blu)
    fig("shrimp", 1.20, .0, z, .42, corallo, specchio=True)
    testo("La Palanza", OLEO, .06, .06, z, 1.60, blu, "rilievo", .42)
    sotto("cucina salentina", .06, -.27, z, .95, corallo)


@insegna("gallipoli_pozzo_greca_caffe")
def f():
    scena()
    z = pietra(2.95, .90)
    blu, solco = vernice(tinta("#1f4f8f"), .2), materiale((.20, .13, .06), 0, .9, sporco=0)
    fig("well", -1.08, .0, z, .46, solco)
    testo("Pozzo Greca", CINZEL, .30, .10, z, 1.85, blu, "rilievo", .28, .02, 800, contorno=(solco, .004))
    testo("CAFFÈ", CINZEL, .30, -.20, z, .55, blu, alt=.15, spazio=.20, peso=800, grasso=.002)
    n, a, y = 15, .062, .400                                                    # la greca, in alto e in basso
    for s in (-1, 1):
        p = []
        for i in range(n):
            x = (i - n / 2) * a * 3
            p += [(x, 0), (x, a), (x + a * 2, a), (x + a * 2, a * .4), (x + a, a * .4), (x + a, 0)]
        tubi([[(q, s * (y - r * .8)) for q, r in p]], blu, z - .001, .0065)


@insegna("gallipoli_bijonto")
def f():
    scena()
    oro = materiale((.80, .48, .12), 1, .24, (.62, .34, .07), (8, 8, 8), .08)
    z = fascia(tinta("#0f4a52"), oro, w=2.75, h=.84, sporco=.18, rilievo=0)
    fig("big-diamond-ring", -.98, .0, z, .36, oro, stile="rilievo", grasso=.003)
    testo("Bijonto", ABRIL, .27, .055, z, 1.40, vernice(tinta("#f0c766")), "rilievo", .36)
    testo("ORO · ARGENTO", JOSEFINO, .27, -.24, z, .90, vernice(CREMA), alt=.075, spazio=.14)


# ---------------------------------------------------------------- Otranto
@insegna("otranto_radici_del_salentu")
def f():
    scena()
    z = tavola((.36, .17, .075), (.17, .07, .03), 3.05, .92, 3, .022, .35)
    crema = vernice(CREMA, .15)
    fig("plant-roots", -1.16, .0, z, .58, crema, cima=(vernice(tinta("#a8c25a"), .05), .02))      # una vite giovane con le radici nella terra
    fig("wine-bottle", 1.26, .0, z, .32, crema, alt=.60)
    testo("Radici", OLEO, .04, .17, z, .95, crema, "rilievo", .30)
    testo("del Salentu", OLEO, .04, -.12, z, 1.50, crema, "rilievo", .28)
    sotto("vini · liquori", .04, -.345, z, .75, crema, alt=.07)


@insegna("otranto_la_duchesga_bandiera")
def f():
    bandiera(.8, .8)
    oro = materiale((.86, .55, .14), .9, .28, (.62, .34, .07), (16, 16, 16), .05, .3)
    bordo = [((.375 + .018 * math.cos(math.radians(8 * a))) * math.cos(math.radians(a)), (.375 + .018 * math.cos(math.radians(8 * a))) * math.sin(math.radians(a))) for a in range(0, 360, 3)]
    forma([bordo], oro, 0, .022, .007)
    forma([[(x * .93, y * .93) for x, y in bordo]], materiale(tinta("#5e1530"), 0, .4, scuro(tinta("#5e1530"), .8), sporco=.15), .036, .006, .003)
    z, crema = .0485, vernice(CREMA)
    fig("queen-crown", 0, .185, z, .24, oro, stile="rilievo")
    testo("La Duchesga", PLAYBALL, 0, .0, z, .60, crema, alt=.17, grasso=.0022)
    for s in (-1, 1):
        fig("curled-leaf", s * .10, -.262, z, .115, oro, gradi=-25 * s, specchio=s < 0)
    sotto("cucina salentina", 0, -.118, z, .42, crema, alt=.048)


@insegna("otranto_maniero")
def f():
    scena()
    z, nero = pietra(2.75, .88), ferro()
    solco = materiale((.24, .16, .08), 0, .9, sporco=0)
    fig("castle", -.98, .0, z, .54, solco)
    testo("Maniero", META, .30, .06, z, 1.45, nero, "scatola", .36, .02, grasso=.008)
    sotto("caffè · aperitivi", .30, -.26, z, .95, solco)


@insegna("otranto_posidano")
def f():
    scena()
    blu, giallo = vernice(tinta("#1a57a8"), .08), vernice(GIALLO, .05)
    z = fascia(tinta("#fbf6ea"), blu, w=2.75, sporco=.15)
    fig("ample-dress", -.98, .0, z, .46, blu, alt=.58)
    for dx, dy in ((-.10, -.17), (.05, -.20), (.13, -.12), (-.02, -.10), (-.15, -.24), (.17, -.235), (.0, .13)):       # limoni stampati sul vestito
        pezzo(disco(-.98 + dx, dy, .026, .019), giallo, z + .002)
    testo("Posidano", LOBSTER, .30, .055, z, 1.55, blu, "rilievo", .42)
    sotto("moda donna · uomo", .30, -.27, z, 1.05, vernice(tinta("#c98a12")))


@insegna("otranto_natare_pasticceria")
def f():
    scena()
    rosa, bruno = tinta("#f2c4c0"), vernice(tinta("#6b3320"))
    z = fascia(rosa, bruno, w=2.95, sporco=.18)
    pezzo(telaio(2.78, .72, .02, .006), bruno, z)
    pane = materiale(tinta("#d98f34"), 0, .45, tinta("#a9601c"), (9, 9, 9), .05, .3, lucido=.3)
    fig("croissant", -1.06, .0, z, .46, pane, stile="gonfia", fondo=bruno)
    testo("Natare", YESTER, .28, .155, z, 1.10, bruno, "rilievo", .30, grasso=.004)
    testo("PASTICCERIA", JOSEFINO, .28, -.145, z, 1.20, bruno, alt=.10, spazio=.14)
    sotto("pane · friselle · pizzi", .28, -.27, z, 1.05, bruno, alt=.075)


# ---------------------------------------------------------------- Maglie
@insegna("maglie_blums")
def f():
    scena()
    z = fascia((.020, .020, .024), w=2.75, h=.84, sporco=.12, rilievo=0, lucido=.5)
    rosa, bianco = vernice(tinta("#ef8fae"), .05), materiale(BIANCO, 0, .3, sporco=.06)
    fig("rose", -.95, .0, z, .50, rosa)
    testo("BLUMS", ABRIL, .30, .055, z, 1.50, bianco, "rilievo", .36, .08)
    sotto("moda donna · uomo", .30, -.25, z, 1.10, rosa, JOSEFINO, .075, .12)


@insegna("maglie_nirs")
def f():
    scena()
    z = cassonetto(tinta("#c9202c"), w=2.75, sporco=.28)
    bianco = materiale(BIANCO, sporco=.05, acceso=.35)
    fig("high-heel", -.90, .03, z, .54, bianco)
    testo("NIRS", ARCHIVO, .38, .07, z, 1.30, bianco, "rilievo", .42, .06)
    sotto("scarpe · borse", .38, -.28, z, .95, bianco)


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
    scena()
    verde, rosso = vernice(tinta("#2c7a45")), vernice(ROSSO)
    z = fascia(tinta("#f3ead2"), vernice(tinta("#5a2a17")), w=2.95, sporco=.32)
    for i, m in enumerate((verde, vernice(BIANCO, .05), rosso)):                # il nastro tricolore sotto la tazza
        pezzo(striscia([(-1.36 + .66 * t / 20, -.225 - .042 * i + .030 * math.sin(t / 20 * 2 * math.pi)) for t in range(21)], .050), m, z + .0008 * i)
    fig("coffee-cup", -1.03, .10, z + .004, .40, vernice(tinta("#5a2a17")))
    testo("Caffè", OLEO, .32, .235, z, .50, rosso, alt=.17)
    testo("della Libeltà", OLEO, .32, -.02, z, 1.75, verde, "rilievo", .36)
    sotto("cornetti · pasticciotti", .32, -.30, z, 1.15, vernice(tinta("#5a2a17")))


@insegna("maglie_magrio")
def f():
    scena()
    z = fascia(tinta("#8fd3bd"), vernice(BIANCO), w=2.75, tondo=.08, lucido=.9, sporco=.16, rilievo=.02)
    bianco, bruno, rosa = vernice(BIANCO, .06), vernice(tinta("#6b3a22")), vernice(tinta("#e2708c"))
    forma([cerchio(-.96, 0, .295, n=50)[:-1]], bianco, z, .004, .003)
    fig("ice-cream-cone", -.96, .0, z + .0105, .38, vernice(tinta("#c98a45")), alt=.52, fondo=vernice(tinta("#fff3dc")), cima=(rosa, .10))
    testo("Magrio", TITAN, .32, .05, z, 1.35, bianco, "gonfia", .34, contorno=(bruno, .020))
    sotto("gelati · spumoni", .32, -.27, z, 1.05, bruno)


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
    bandiera(.8, .8)
    z = tavola((.30, .14, .06), (.14, .055, .024), .77, .77, 4, 0, .3)
    crema, rosso = vernice(CREMA), vernice(tinta("#a3281c"))
    pezzo(telaio(.70, .70, .03, .009), crema, z)
    pezzo(disco(0, .165, .150), crema, z)
    pezzo(disco(0, .165, .128), rosso, z + .002)
    fig("knife-fork", 0, .165, z + .004, .19, crema)
    testo("Vecchia Trattoria", OLEO, 0, -.075, z, .60, crema, alt=.11, grasso=.001)
    testo("SALANDRA", RYE, 0, -.195, z, .58, vernice(tinta("#f0c766")), alt=.10)
    sotto("cucina salentina", 0, -.292, z, .40, crema, alt=.044)


@insegna("nardo_pizzeria_pagliarunga")
def f():
    scena()
    z = fascia(tinta("#dc9a2c"), vernice(tinta("#7a2a16")), w=3.05, sporco=.3)
    bruno, crema = vernice(tinta("#7a2a16")), vernice(CREMA, .08)
    fig("pizza-slice", -1.12, .0, z, .52, vernice(tinta("#b8321f"), .05), fondo=vernice(tinta("#ffe7a6"), .05))
    fig("wheat", 1.24, .0, z, .38, crema)
    testo("Pizzeria", OLEO, .08, .22, z, .75, bruno, alt=.18)
    testo("Pagliarunga", LOBSTER, .08, -.07, z, 1.75, crema, "rilievo", .42, contorno=(bruno, .014))
    sotto("cucina salentina", .08, -.325, z, .90, bruno, alt=.07)


@insegna("nardo_c_e_pinsa_per_te")
def f():
    scena()
    z = cassonetto(tinta("#4a2a78"), luce=.35)
    giallo, bianco = materiale(tinta("#ffd23f"), sporco=.05, acceso=.45), materiale(BIANCO, sporco=.05, acceso=.3)
    x, y = -1.05, .0                                                             # la pinsa, ovale e bitorzoluta
    bordo = [((.36 + .012 * math.sin(a * .21)) * math.cos(math.radians(a)) + x, (.215 + .010 * math.sin(a * .17 + 1)) * math.sin(math.radians(a)) + y) for a in range(0, 360, 5)]
    pezzo([bordo], materiale(tinta("#e0a24a"), 0, .6, tinta("#b06a24"), (9, 9, 9), .04, .5, .1), z, "gonfia")
    pezzo([[(x + (p - x) * .82, y + (q - y) * .78) for p, q in bordo]], materiale(tinta("#cf3a22"), 0, .4, tinta("#a82a18"), (12, 12, 12), 0, .3, .1), z + .043)
    r = random.Random(2)
    for i in range(9):
        a, q = i * 2.4, .25 + .62 * r.random()
        pezzo(disco(x + .27 * q * math.cos(a), y + .145 * q * math.sin(a), .036, .028), vernice(tinta("#fff4d8"), 0), z + .045 + .0006 * i)
    for a, b in ((-.10, .05), (.09, -.05), (.02, .10)):
        fig("curled-leaf", x + a, y + b, z + .053, .085, vernice(tinta("#3f8a2a"), 0), gradi=200 * a)
    testo("C'è pinsa per te", FREDOKA, .38, .07, z, 1.75, giallo, "rilievo", .32)
    sotto("pizze · rustici · panzerotti", .38, -.25, z, 1.50, bianco)


disegna_tutte()
