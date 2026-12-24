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
    greca(blu, z)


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



# ---------------------------------------------------------------- Casarano
@insegna("casarano_san_lolenzo")
def f():
    scena()
    oro, crema = oro_dipinto(), vernice(CREMA, .08)
    z = fascia(tinta("#14234d"), oro, w=3.0, sporco=.18)
    fig("falling-star", -1.04, .0, z, .56, vernice(tinta("#ffd75e"), .04))
    r = random.Random(4)
    for i in range(16):                                                        # la notte delle stelle cadenti
        pezzo(stella(r.uniform(-.55, 1.32), r.choice((-.35, .33)) + r.uniform(-.03, .03), r.uniform(.012, .026), 4, .3), crema, z)
    testo("San Lolenzo", OLEO, .36, .05, z, 1.72, crema, "rilievo", .40)
    sotto("cucina salentina", .36, -.24, z, .95, vernice(tinta("#ffd75e"), .04))


@insegna("casarano_il_menestrello")
def f():
    scena()
    z = tavola((.30, .13, .05), (.13, .05, .02), 3.05, .92, 3, .016, .3)
    crema, rosso = vernice(CREMA, .12), vernice(tinta("#c9432e"), .1)
    fig("banjo", -1.10, .0, z, .62, crema)
    testo("Il Menestrello", META, .32, .07, z, 1.90, crema, "rilievo", .34, grasso=.004)
    pezzo(striscia([(-.60 + 1.84 * t / 24, -.145 + .012 * math.sin(t / 2)) for t in range(25)], .022), rosso, z)
    sotto("bombette · carne alla brace", .32, -.27, z, 1.45, crema)


@insegna("casarano_taka_off")
def f():
    scena()
    z = cassonetto(tinta("#26282c"), luce=.25)                                  # come i cartelli degli aeroporti
    giallo = materiale(tinta("#ffc81e"), sporco=.05, acceso=.5)
    forma([rett(.74, .74, .05)], giallo, z, .004, .002, -1.06, 0)
    fig("airplane-departure", -1.06, .02, z + .009, .56, vernice((.02, .02, .022), .03))
    testo("TAKA OFF", OSWALD, .38, .07, z, 1.75, giallo, "rilievo", .40, .06, 700)
    sotto("moda donna · uomo", .38, -.27, z, 1.05, materiale(BIANCO, sporco=.04, acceso=.35))


# ---------------------------------------------------------------- Tricase
@insegna("tricase_della_sdazione")
def f():
    scena()
    z = fascia(tinta("#1b3f8f"), w=3.05, tondo=.03, lucido=.9, sporco=.26, rilievo=.02)      # smalto blu delle stazioni
    bianco = vernice(BIANCO, .12)
    pezzo(telaio(2.90, .75, .03, .014), bianco, z)
    fig("steam-locomotive", -1.02, .0, z, .58, bianco)
    testo("Bar", OLEO, .36, .235, z, .32, vernice(tinta("#ffd23f"), .08), alt=.17)
    testo("DELLA SDAZIONE", OSWALD, .36, .0, z, 1.92, bianco, "rilievo", .28, .04, 700)
    sotto("caffè · cornetti · pasticciotti", .36, -.26, z, 1.50, bianco)


@insegna("tricase_il_gerato_da_mimmo")
def f():
    scena()
    z = fascia(tinta("#ffd9d6"), vernice(tinta("#d8486a")), w=2.95, tondo=.08, lucido=.9, sporco=.16, rilievo=.02)
    rosa, cioc = vernice(tinta("#d8486a"), .05), vernice(tinta("#5a2a1a"), .05)
    for i, (x, h, c) in enumerate(((-1.17, .62, "#fff1c9"), (-.90, .52, "#7fcfae"))):
        fig("ice-cream-cone", x, -.02 + .02 * i, z + .003 * i, .36, vernice(tinta("#b9763a"), .04), alt=h, fondo=vernice(tinta("#fff6e4"), .03), cima=(vernice(tinta(c), .03) if i else rosa, .10))
    testo("Il Gerato", TITAN, .34, .12, z, 1.60, rosa, "gonfia", .28, contorno=(vernice(BIANCO, .03), .018))
    testo("da Mimmo", PACIFICO, .34, -.155, z, .80, cioc, alt=.20)
    sotto("gelati · spumoni", .34, -.33, z, .80, cioc, alt=.065)


@insegna("tricase_corlu_1980")
def f():
    scena()
    z, m = lastra((.022, .085, .065), (.16, .30, .23), 2.9), ottone()
    fig("gem-pendant", -1.02, .0, z, .40, m, alt=.60, stile="rilievo", grasso=.002)
    testo("CORLÙ", CINZEL, .30, .055, z, 1.50, m, "rilievo", .36, .12, 800, contorno=(vernice((.008, .03, .024), 0), .006))
    testo("1980 · ORO · ARGENTO", CINZEL, .30, -.25, z, 1.25, vernice(tinta("#e3c27c")), spazio=.10, peso=700, grasso=.0024)


# ---------------------------------------------------------------- Copertino
@insegna("copertino_duca_of_florence")
def f():
    scena()
    oro = materiale((.80, .48, .12), 1, .24, (.62, .34, .07), (8, 8, 8), .08)
    z = fascia(tinta("#7d1620"), oro, w=3.05, sporco=.16, rilievo=0)
    fig("fleur-de-lys", -1.17, .0, z, .46, oro, stile="rilievo", grasso=.002)
    testo("Duca", PLAYFAIR, -.10, .06, z, 1.10, vernice(CREMA, .05), "rilievo", .36)
    testo("of Florence", PLAYBALL, .95, .045, z, .92, vernice(tinta("#f0c766"), .05), alt=.30, grasso=.002)
    sotto("moda donna · uomo", .24, -.26, z, 1.20, vernice(CREMA, .05), JOSEFINO, .078, .12)


@insegna("copertino_el_gazar_pub")
def f():
    scena()
    oro, notte = oro_dipinto(), tinta("#0f3550")
    z = fascia(notte, oro, w=2.95, sporco=.22)
    sole = [cerchio(-1.02, .03, .285, n=40)[:-1]]
    pezzo(sole, vernice(tinta("#d9662c"), .06), z)
    pezzo([[(-1.38, -.31), (-.66, -.31), (-.66, -.245), (-.84, -.215), (-1.05, -.235), (-1.22, -.205), (-1.38, -.24)]], vernice(tinta("#e2b25e"), .06), z + .002)
    fig("camel", -1.02, .005, z + .004, .46, vernice((.05, .03, .02), .02))
    testo("El Gazar", SANSITA, .34, .08, z, 1.55, vernice(tinta("#f0c766"), .06), "rilievo", .38)
    testo("PUB", JOSEFINO, -.20, -.265, z, .32, vernice(CREMA, .05), alt=.10, spazio=.2)
    sotto("birre · panini", .50, -.265, z, .80, vernice(CREMA, .05))


@insegna("copertino_est_cafe_3")
def f():
    scena()
    z = fascia(tinta("#f3c36a"), vernice(tinta("#8a2f1c")), w=2.85, sporco=.24)
    rosso, bruno = vernice(tinta("#cf4a22"), .05), vernice(tinta("#5e2415"), .06)
    x, y = -.98, -.16                                                            # il sole che spunta a est
    pezzo([[(x + .20 * math.cos(math.radians(a)), y + .20 * math.sin(math.radians(a))) for a in range(0, 181, 6)]], rosso, z)
    for a in range(20, 161, 28):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pezzo(striscia([(x + (.25 + .13 * t / 6) * c, y + (.25 + .13 * t / 6) * s) for t in range(7)], .042), rosso, z)
    pezzo([rett(.72, .024, .01)], bruno, z, x=x, y=y - .035)
    pezzo([rett(.50, .020, .009)], bruno, z, x=x, y=y - .085)
    testo("EST CAFÈ", RIGHTEOUS, .14, .06, z, 1.40, bruno, "rilievo", .34, .03)
    pezzo(disco(1.12, .05, .185), rosso, z)
    testo("3", RIGHTEOUS, 1.12, .05, z + .002, .20, vernice(CREMA, .03), alt=.25)
    sotto("caffè · cornetti · pasticciotti", .30, -.26, z, 1.50, bruno)


# ---------------------------------------------------------------- Aradeo
@insegna("aradeo_arcivescovo")
def f():
    scena()
    oro, crema = oro_dipinto(), vernice(CREMA, .06)
    z = fascia(tinta("#5a1d52"), oro, w=3.0, sporco=.2)
    fig("pope-crown", -1.16, .0, z, .40, oro, alt=.60)
    fig("wheat", 1.19, .0, z, .40, oro)
    testo("Panificio", GREAT, .02, .245, z, .70, crema, alt=.18, grasso=.0015)
    testo("ARCIVESCOVO", CINZEL, .02, .0, z, 1.75, crema, "rilievo", .28, .04, 800)
    sotto("pane · friselle · pizzi", .02, -.265, z, 1.20, vernice(tinta("#f0c766"), .05))


@insegna("aradeo_lungimirante")
def f():
    scena()
    z = cassonetto(tinta("#f4f3ec", 1.0), w=2.95)
    nero = materiale((.02, .022, .026), sporco=.03)
    fig("spyglass", -1.06, .0, z, .56, materiale(tinta("#a8691c"), sporco=.06, acceso=.15), specchio=True)
    x = -.66                                                                     # come la tabella dell'oculista: sempre più piccole
    for i, c in enumerate("LUNGIMIRANTE"):
        q = .268 * .912**i
        a = lettere(testo=c, font=ARCHIVO, larg=q * 1.05, alt=q, spazio=0, peso=None, tondo=.0008, allarga=0.)
        w = 2 * max(p[0] for b in a for p in b)
        pezzo(a, nero, z, "dipinta", x + w / 2, -.045 + q / 2)
        x += w + q * .13
    pezzo([rett(x - .02 + .66, .016, .006)], materiale(tinta("#c4281e"), sporco=.03, acceso=.2), z, x=(x - .02 - .66) / 2, y=-.115)
    sotto("occhiali · lenti", (x - .68) / 2, -.255, z, 1.10, nero, alt=.10)


@insegna("aradeo_santa_pazienza")
def f():
    scena()
    z = fascia(tinta("#8c1c22"), vernice(tinta("#3a0b0d")), w=2.85, sporco=.24)
    crema, oro = vernice(CREMA, .08), materiale(tinta("#ffc94a"), .3, .3, sporco=.03, acceso=.35)
    fig("martini", -.98, -.06, z, .40, crema, alt=.52)
    tubi([cerchio(-1.0, .30, .165, .045, n=40)], oro, z + .02, .013)              # l'aureola
    testo("Santa Pazienza", LOBSTER, .32, .05, z, 1.72, crema, "rilievo", .40)
    sotto("cocktail · aperitivi", .32, -.265, z, 1.10, vernice(tinta("#ffc94a"), .05))


# ---------------------------------------------------------------- Galatone
@insegna("galatone_meglio_fiori")
def f():
    scena()
    verde, giallo, bruno = vernice(tinta("#2d6b34"), .08), vernice(tinta("#f4b81e"), .04), vernice(tinta("#5a2f14"), .04)
    z = fascia(tinta("#eef0d8"), verde, w=2.95, sporco=.2)
    for x, y, q, k in ((-1.10, .06, .50, 0), (1.17, -.03, .38, 1)):
        for g in (-55, 25):
            fig("curled-leaf", x + (.17 if g > 0 else -.15) * q / .5, y - .24 * q / .5, z, .17, verde, gradi=g, specchio=g < 0)
        fig("sunflower", x, y, z + .003, q, giallo, gradi=20 * k)
        pezzo(disco(x, y, q * .155), bruno, z + .006)
    testo("Meglio Fiori", PACIFICO, .06, .07, z, 1.62, verde, "rilievo", .42)
    sotto("fiori · piante", .06, -.285, z, .85, bruno)


@insegna("galatone_sogni_d_ottone")
def f():
    scena()
    m, crema = ottone(), vernice(CREMA, .06)
    z = fascia(tinta("#1c2c55"), w=3.0, sporco=.18, rilievo=.02)
    pezzo(telaio(2.86, .76, .05, .012), m, z, "rilievo")
    fig("bed", -1.04, -.03, z, .56, m, stile="rilievo", grasso=.002)              # il letto d'ottone
    for i, q in enumerate((.070, .092, .118)):
        testo("Z", LILITA, -.80 + .085 * i, .15 + .075 * i, z, .2, crema, alt=q)
    testo("Sogni", OLEO, -.10, .075, z, .74, crema, "rilievo", .34)
    testo("d'Ottone", OLEO, .84, .095, z, .96, m, "rilievo", .34, contorno=(vernice((.01, .014, .03), 0), .008))
    sotto("materassi · divani", .42, -.24, z, 1.20, crema)


@insegna("galatone_la_brugola")
def f():
    scena()
    z = fascia(tinta("#c4281e"), w=3.0, tondo=.02, lucido=.5, sporco=.32, rilievo=.02)
    acciaio, bianco = materiale((.62, .63, .65), 1, .3, sporco=.12), vernice(BIANCO, .12)
    for a in (-1, 1):
        for b in (-1, 1):
            forma([cerchio(0, 0, .024, n=6)[:-1]], acciaio, z, .008, .003, a * 1.44, b * .39)
    fig("hexagonal-nut", -1.17, .0, z, .42, acciaio, stile="rilievo", grasso=.001)
    tubi([[(-.82, .27), (-.82, -.17)] + [(-.82 + .09 - .09 * math.cos(math.radians(a)), -.17 - .09 * math.sin(math.radians(a))) for a in range(10, 91, 10)] + [(-.60, -.26)]], acciaio, z + .03, .030)
    testo("LA BRUGOLA", ANTON, .47, .07, z, 1.70, bianco, "rilievo", .40, .04)
    sotto("ferramenta · casalinghi", .47, -.27, z, 1.35, bianco)


# ---------------------------------------------------------------- Cutrofiano
@insegna("cutrofiano_scimmia_food")
def f():
    scena()
    z = cassonetto(tinta("#f5c21f"), sporco=.26)
    bruno = materiale(tinta("#4a2413"), sporco=.04)
    fig("monkey", -1.06, .0, z, .62, bruno, fondo=materiale(tinta("#f0c79a"), sporco=.03, acceso=.2))
    testo("Scimmia", LILITA, .10, .07, z, 1.20, bruno, "rilievo", .32)
    testo("FOOD", LILITA, 1.08, .055, z, .62, materiale(tinta("#c4281e"), sporco=.04, acceso=.25), "rilievo", .26, .04)
    sotto("panini · birre", .40, -.26, z, 1.0, bruno, alt=.10)


@insegna("cutrofiano_il_cardo")
def f():
    scena()
    z = tavola(tinta("#d9bf92"), tinta("#ab8a58"), 2.85, .90, 3, .014, .28)
    verde, viola = vernice(tinta("#3c5f34"), .06), vernice(tinta("#8a3f9a"), .04)
    tubi([[(-1.0 + .05 * math.sin(t / 5), -.38 + .30 * t / 10) for t in range(11)]], verde, z + .004, .014)      # il cardo: ciuffo viola e calice verde
    for s in (-1, 1):
        fig("curled-leaf", -1.0 + s * .15, -.24, z, .22, verde, gradi=-10 * s, specchio=s < 0)
    fig("dandelion-flower", -.98, .16, z, .42, viola)
    pezzo([[(-.98 + .125 * math.cos(math.radians(a)), .02 + .125 * math.sin(math.radians(a))) for a in range(165, 376, 10)]], verde, z + .004, "rilievo")
    testo("Il Cardo", OLEO, .32, .06, z, 1.40, verde, "rilievo", .42)
    sotto("tisane · erbe · miele", .32, -.265, z, 1.25, vernice(tinta("#5a2f14"), .05))


@insegna("cutrofiano_doretta_1906")
def f():
    scena()
    z = fascia(tinta("#ecc9c3"), oro_dipinto(), w=2.85, sporco=.26, rilievo=.2)
    prugna = vernice(tinta("#5d1f38"), .08)
    fig("flower-hat", -.98, -.01, z, .58, prugna)
    testo("Doretta", PLAYBALL, .30, .075, z, 1.45, prugna, "rilievo", .42, grasso=.005)
    testo("1906", ABRIL, -.22, -.255, z, .30, vernice(tinta("#a8691c"), .05), alt=.125)
    sotto("coppole · cappelli", .52, -.255, z, .98, prugna)


# ---------------------------------------------------------------- Ugento
@insegna("ugento_the_phonogram_circolo")
def f():
    scena()
    z = fascia(tinta("#2a2320"), w=3.0, sporco=.16, rilievo=.02)
    arancio, crema = vernice(tinta("#ee7b2a"), .05), vernice(CREMA, .06)
    nero = materiale((.012, .012, .014), 0, .18, sporco=.02, lucido=1)
    x = -1.06
    forma([cerchio(x, 0, .385, n=60)[:-1]], nero, z, .012, .004)                  # il disco coi solchi
    for q in (.345, .305, .265, .225, .185):
        tubi([cerchio(x, 0, q, n=60)], materiale((.10, .10, .11), .3, .25, sporco=0), z + .0195, .0022)
    pezzo(disco(x, 0, .135), arancio, z + .020)
    pezzo(disco(x, 0, .022), nero, z + .022)
    for i, c in enumerate(("#f2c230", "#ee7b2a", "#c4281e")):                     # tre righe anni Settanta che escono dal disco
        pezzo([rett(2.02, .026, .004)], vernice(tinta(c), .06), z, x=.40, y=-.118 - .036 * i)
    testo("The Phonogram", RIGHTEOUS, .40, .15, z, 1.92, crema, "rilievo", .29, .01)
    testo("CIRCOLO", RIGHTEOUS, -.18, -.305, z, .66, arancio, alt=.115, spazio=.10)
    sotto("birre · panini", .92, -.305, z, .78, crema, alt=.09)


@insegna("ugento_il_viandante_stanco")
def f():
    scena()
    z = tavola((.33, .19, .10), (.17, .085, .04), 3.05, .94, 4, .024, .38)
    crema = vernice(CREMA, .16)
    fig("walking-boot", -1.12, .0, z, .52, crema)
    testo("Il Viandante", OLEO, .22, .13, z, 1.70, crema, "rilievo", .30)
    a = lettere(testo="Stanco", font=OLEO, larg=.86, alt=.24, spazio=0, peso=None, tondo=.0015, allarga=0.)
    pezzo(gira(a, -7), vernice(tinta("#f0b03a"), .1), z, "rilievo", .92, -.165)    # stanco: pende da una parte
    sotto("cucina salentina", -.06, -.245, z, .85, crema)


# ---------------------------------------------------------------- Leuca
@insegna("leuca_de_finipus_terrae")
def f():
    scena()
    z = pietra(3.05, .92)
    blu, luce = vernice(tinta("#1b3f78"), .14), vernice(tinta("#d99a1e"), .05)
    fig("lighthouse", -1.10, .0, z, .60, blu)
    testo("De Finipus", CINZEL, .32, .17, z, 1.60, blu, "rilievo", .25, .03, 800)
    testo("TERRAE", CINZEL, .32, -.10, z, 1.20, blu, "rilievo", .20, .14, 800)
    pezzo([rett(1.90, .010, .004)], luce, z, x=.32, y=-.245)
    sotto("caffè · cornetti · pasticciotti", .32, -.325, z, 1.40, blu, alt=.08)


@insegna("leuca_alta_marea_soubenir")
def f():
    scena()
    z = fascia(tinta("#1f8f98"), vernice(BIANCO), w=3.0, sporco=.26, lucido=.4)
    bianco, sabbia = vernice(BIANCO, .06), vernice(tinta("#ffdc9a"), .05)
    fig("big-wave", -1.10, .0, z, .60, bianco)
    fig("spiral-shell", 1.21, -.02, z, .36, sabbia, gradi=8)
    testo("Alta Marea", KAUSHAN, .06, .10, z, 1.60, bianco, "rilievo", .38)
    testo("SOUBENIR", JOSEFINO, .06, -.165, z, 1.00, sabbia, alt=.125, spazio=.18)
    sotto("idee regalo", .06, -.32, z, .60, bianco, alt=.072)


# ---------------------------------------------------------------- Castro
@insegna("castro_ciurro")
def f():
    scena()
    z = fascia(tinta("#f1f0ea"), vernice(tinta("#1a4f86")), w=2.85, sporco=.34)
    blu, corallo = vernice(tinta("#1a4f86"), .08), vernice(tinta("#dd5a3c"), .05)
    fig("octopus", -.98, .0, z, .62, corallo)
    testo("CIURRO", TITAN, .34, .08, z, 1.45, blu, "gonfia", .34, .02)
    onde(-.42, 1.10, -.155, vernice(tinta("#5ea3c9"), .04), z, .013, .022)
    sotto("pesce fresco", .34, -.285, z, .90, blu, alt=.095)


@insegna("castro_bucchero")
def f():
    scena()
    z = fascia(tinta("#c9662f"), w=2.9, h=.92, sporco=.26, rilievo=.35)            # terracotta e vernice nera, come i vasi
    nero = materiale((.018, .015, .014), 0, .28, sporco=.04, lucido=.4)
    greca(nero, z, 14, .062, .405)
    fig("amphora", -1.05, .0, z, .36, nero, alt=.54)
    fig("ice-cream-cone", 1.14, .0, z, .26, nero, alt=.50)
    testo("BUCCHERO", CINZEL, .05, .055, z, 1.62, nero, "rilievo", .30, .05, 900)
    sotto("granite · gelati", .05, -.215, z, 1.0, nero)


# ---------------------------------------------------------------- Santa Maria al Bagno
@insegna("santamaria_dafni_senza_cloe")
def f():
    scena()
    verde = tinta("#114b46")
    z = fascia(verde, oro_dipinto(), w=2.95, sporco=.2)
    oro, crema = vernice(tinta("#e3b95c"), .05), vernice(CREMA, .06)
    fig("laurels", -1.04, .0, z, .58, oro)                                        # Dafne diventò un alloro
    testo("D", PLAYFAIR, -1.04, .02, z + .002, .22, crema, alt=.25)
    testo("Dafni", OLEO, -.06, .055, z, .90, crema, "rilievo", .40)
    testo("senza Cloe", PLAYBALL, .91, .025, z, .88, oro, alt=.27, grasso=.002)
    sotto("antipasti · primi · dolci", .42, -.27, z, 1.35, crema)


@insegna("santamaria_il_porticciuolo")
def f():
    scena()
    z = tavola(tinta("#eef0ea"), tinta("#c9d0cc"), 3.05, .90, 4, .008, .3, scrosta=(tinta("#6fa7bd"), .22))
    blu, rosa = vernice(tinta("#1d5a8a"), .08), vernice(tinta("#e0708a"), .05)
    fig("sailboat", -1.12, .02, z, .54, blu)
    fig("ice-cream-cone", 1.24, .0, z, .28, vernice(tinta("#b9763a"), .05), alt=.54, fondo=vernice(tinta("#fff6e4"), .03), cima=(rosa, .10))
    testo("Il Porticciuolo", LOBSTER, .08, .06, z, 1.78, blu, "rilievo", .40)
    onde(-.62, .78, -.175, vernice(tinta("#5ea3c9"), .04), z, .012, .018)
    sotto("gelato artigianale", .08, -.295, z, 1.05, blu)


# ---------------------------------------------------------------- Torre San Giovanni
@insegna("torresangiovanni_maggiu")
def f():
    scena()
    z = cassonetto(tinta("#f7d21e"), w=2.95, sporco=.3)
    blu, rosso = materiale(tinta("#12418a"), sporco=.05, acceso=.12), materiale(tinta("#d02a1e"), sporco=.05, acceso=.2)
    fig("fried-fish", -1.04, .0, z, .62, blu)
    testo("Pescheria", OLEO, .36, .27, z, .72, blu, alt=.14)
    testo("MAGGIU", RACING, .36, .02, z, 1.65, rosso, "rilievo", .34, .02, contorno=(materiale(BIANCO, sporco=.03, acceso=.3), .012))
    sotto("pizze · rustici · panzerotti", .36, -.275, z, 1.55, blu)


@insegna("torresangiovanni_dei_digiuni")
def f():
    scena()
    z = tavola((.075, .115, .062), (.035, .058, .030), 3.0, .90, 3, .010, .28)
    crema, bianco = vernice(CREMA, .1), materiale(tinta("#f4f2ea", 1.05), 0, .12, sporco=.03, lucido=1)
    x = -1.04                                                                      # un piatto vuoto con un cece solo
    forma([cerchio(x, 0, .30, n=56)[:-1]], bianco, z, .012, .006)
    tubi([cerchio(x, 0, .205, n=56)], materiale((.62, .62, .60), 0, .3, sporco=0), z + .024, .004)
    tubi([cerchio(x, 0, .283, n=56)], materiale(tinta("#1d4f8a"), 0, .3, sporco=0), z + .022, .005)
    forma(disco(0, 0, .020), materiale(tinta("#c98f3a"), 0, .5, sporco=0), z + .024, .008, .008, x + .05, -.04)
    testo("Osteria", OLEO, .34, .25, z, .56, vernice(tinta("#e3b95c"), .06), alt=.15)
    testo("dei Digiuni", OLEO, .34, -.005, z, 1.65, crema, "rilievo", .36)
    sotto("ciceri e tria · orecchiette", .34, -.285, z, 1.40, crema)


# ---------------------------------------------------------------- Corigliano
@insegna("corigliano_koriandolo")
def f():
    scena()
    z = fascia(tinta("#f8f1de"), vernice(tinta("#2f7f88")), w=3.05, sporco=.2)
    colori = [vernice(tinta(c), .04) for c in ("#d83a2c", "#f0a81e", "#2f8f55", "#2a62b8", "#8a3f9a", "#e2708c")]
    r = random.Random(8)
    for i in range(46):                                                           # coriandoli ai lati e lungo i bordi
        x, y = (r.uniform(-1.42, 1.42), r.choice((-1, 1)) * r.uniform(.30, .36)) if i % 2 else (r.choice((-1, 1)) * r.uniform(1.22, 1.42), r.uniform(-.34, .34))
        if y > -.2 or abs(x) > .72:
            pezzo(disco(x, y, .021), colori[i % 6], z + .0003 * (i % 5))
    una_a_una("KÒRIANDOLO", LILITA, -1.03, .035, z, .229, colori, alt=lambda i: .335 if i == 1 else .27, larg=.21, gradi=(-5, 4, -3, 6, -4))
    sotto("antipasti · primi · dolci", 0, -.265, z, 1.30, vernice(tinta("#225c63"), .05))


@insegna("corigliano_mieru_miu")
def f():
    scena()
    z = tavola((.17, .030, .040), (.075, .012, .018), 2.95, .90, 3, .012, .26)
    crema, oro = vernice(CREMA, .1), oro_dipinto()
    fig("barrel", -1.04, .0, z, .50, oro)
    fig("grapes", 1.16, .0, z, .36, oro, alt=.52)
    testo("Mieru Miu", LOBSTER, .08, .06, z, 1.50, crema, "rilievo", .42)
    sotto("vini · taglieri", .08, -.27, z, .90, oro, alt=.092)


@insegna("corigliano_l_accendino")
def f():
    scena()
    z = fascia(tinta("#16305c"), w=3.0, lucido=.6, sporco=.24, rilievo=.02)
    acciaio, bianco = materiale((.66, .67, .70), 1, .26, sporco=.08), vernice(BIANCO, .06)
    pezzo(telaio(2.84, .74, .03, .010), acciaio, z)
    pezzo([[(-.835 + .10 * math.cos(math.radians(a)) * (1 - .45 * max(0, math.sin(math.radians(a)))), .165 + .15 * math.sin(math.radians(a))) for a in range(0, 360, 10)]], materiale(tinta("#ff9a2e"), sporco=0, acceso=.6), z)
    fig("lighter", -1.02, .0, z + .002, .60, acciaio, stile="rilievo")
    testo("L'Accendino", KAUSHAN, .38, .065, z, 1.68, bianco, "rilievo", .40)
    sotto("sali e tabacchi", .38, -.26, z, 1.0, materiale(tinta("#ffb347"), sporco=.04, acceso=.25), alt=.092)


# ---------------------------------------------------------------- Soleto
@insegna("soleto_luc")
def f():
    scena()
    z = cassonetto((.035, .038, .045), w=2.75, luce=.1, sporco=.18)
    luce, grigio = materiale(tinta("#fff3c4"), sporco=0, acceso=1.5), materiale((.55, .57, .60), sporco=.04, acceso=.15)
    fig("sunglasses", -.78, .03, z, .82, luce, grasso=.002)
    testo("LUC", COMFORTAA, .62, .07, z, .92, luce, "scatola", .36, .16, grasso=.014)
    sotto("occhiali · lenti", .62, -.265, z, .92, grigio, JOSEFINO, .082, .12)


@insegna("soleto_il_barbarossa")
def f():
    scena()
    z = fascia(tinta("#e9d9b4"), ferro(), w=2.95, sporco=.32, rilievo=.2)
    rosso, bruno = vernice(tinta("#b5371c"), .05), vernice(tinta("#33190f"), .06)
    fig("beard", -1.03, .0, z, .62, rosso, alt=.60)
    testo("Il Barbarossa", META, .34, .06, z, 1.80, bruno, "rilievo", .34, grasso=.005)
    sotto("sali e tabacchi", .34, -.255, z, 1.0, rosso, alt=.092)


# ---------------------------------------------------------------- Porto Cesareo
@insegna("portocesareo_paratise_beach_bar")
def f():
    scena()
    z = tavola(tinta("#2f9aa0"), tinta("#1f7379"), 3.05, .92, 4, .018, .3, scrosta=(tinta("#c9b48c"), .14))
    crema, sole = vernice(CREMA, .1), vernice(tinta("#f59a2c"), .06)
    pezzo([cerchio(-1.08, .02, .30, n=44)[:-1]], sole, z)
    fig("palm-tree", -1.08, -.01, z + .002, .54, vernice(tinta("#10383a"), .03), alt=.66)
    testo("Paratise", PACIFICO, .30, .10, z, 1.50, crema, "rilievo", .44)
    testo("BEACH BAR", BUNGEE, .30, -.195, z, 1.05, sole, alt=.125, spazio=.06)
    sotto("caffè · aperitivi", .30, -.345, z, .80, crema, alt=.072)


@insegna("portocesareo_sott_acqua")
def f():
    scena()
    z = fascia(tinta("#0f5c8c"), vernice(tinta("#0a2f4a")), w=2.95, sporco=.22, lucido=.4)
    cielo = [(-1.42, .39), (1.42, .39)] + [(1.42 - 2.84 * t / 72, .235 + .018 * math.sin(t * math.pi / 4)) for t in range(73)]
    pezzo([cielo], vernice(tinta("#d8eef2"), .08), z)                              # sopra c'è l'aria, il nome sta sotto
    fig("scuba-mask", -1.02, .02, z + .002, .56, vernice(tinta("#ffcf33"), .04))
    testo("SOTT'ACQUA", LILITA, .36, .02, z, 1.70, vernice(BIANCO, .05), "rilievo", .28, .03)
    r = random.Random(3)
    for i in range(9):
        q = r.uniform(.012, .026)
        tubi([cerchio(r.uniform(-.70, -.58) if i % 2 else r.uniform(1.24, 1.36), -.30 + .055 * i, q, n=16)], vernice(tinta("#bfe6f2"), 0), z + .003, .0035)
    sotto("canne · ami · esche", .36, -.245, z, 1.20, vernice(tinta("#ffcf33"), .04))


# ---------------------------------------------------------------- Tuglie
@insegna("tuglie_il_girone_dei_magri")
def f():
    scena()
    z = fascia((.045, .010, .010), oro_dipinto(), w=3.0, sporco=.16)
    r = random.Random(6)
    for i in range(15):                                                           # le fiamme del girone
        x, h = -1.36 + 2.72 * i / 14, r.uniform(.15, .24)
        fig("flame", x, -.385 + h / 2, z + .0004 * i, h * 1.1, vernice(tinta(("#d8381c", "#ee7b1e")[i % 2]), .03), alt=h)
    fig("ham-shank", -1.06, .08, z + .008, .54, vernice(tinta("#f08a7a"), .04), stile="rilievo")
    testo("Il Girone", META, -.10, .125, z + .008, .92, vernice(tinta("#f4c24a"), .05), alt=.24, grasso=.004)
    testo("dei Magri", META, .90, .125, z + .008, .92, vernice(CREMA, .05), alt=.24, grasso=.004)
    sotto("prodotti tipici", .38, -.095, z + .008, .95, vernice(CREMA, .05), alt=.092)


@insegna("tuglie_provenzale")
def f():
    scena()
    lilla, viola = tinta("#d9cdea"), vernice(tinta("#4d2f73"), .06)
    z = fascia(lilla, vernice(tinta("#7a5aa6")), w=2.95, sporco=.2)
    fig("cake-slice", -1.04, .0, z, .54, viola, fondo=vernice(tinta("#fff6ea"), .03))
    verde, fiore = vernice(tinta("#5f7f4a"), .05), vernice(tinta("#6f48b0"), .03)
    for k, g in enumerate((-16, 2, 19)):                                          # tre spighe di lavanda
        a = math.radians(90 - g)
        c = lambda t: (1.17 + t * math.cos(a), -.31 + t * math.sin(a))
        tubi([[c(.60 * t / 8) for t in range(9)]], verde, z + .002, .005)
        for i in range(8):
            px, py = c(.25 + .046 * i)
            for s in (-1, 1):
                pezzo(disco(px + s * .020 * math.sin(a), py - s * .020 * math.cos(a), .019 - .0011 * i, .021), fiore, z + .004)
    testo("Provenzale", YESTER, .06, .08, z, 1.55, viola, "rilievo", .40, grasso=.005)
    sotto("torte · pasta di mandorla", .06, -.265, z, 1.40, viola)


@insegna("tuglie_da_tito")
def f():
    scena()
    z, rosso = maiolica(), vernice(tinta("#b81e1e"), .03)
    pezzo(telaio(2.66, .84, .02, .022), rosso, z)
    fig("pig", -.88, .01, z, .62, rosso)
    testo("MACELLERIA", OSWALD, .42, .25, z, .92, vernice(tinta("#2a2a2c"), .03), alt=.115, spazio=.16, peso=700)
    testo("da Tito", LOBSTER, .42, .0, z, 1.25, rosso, alt=.36)
    sotto("carni fresche", .42, -.275, z, .85, vernice(tinta("#2a2a2c"), .03), alt=.095)


# ---------------------------------------------------------------- San Foca
@insegna("sanfoca_lu_pesce_spada")
def f():
    scena()
    z = tavola(tinta("#e6dcc4"), tinta("#bfae88"), 3.05, .90, 4, .012, .3)
    blu, acciaio = vernice(tinta("#17456e"), .07), materiale((.62, .64, .67), 1, .28, sporco=.08)
    fig("flatfish", -1.18, .0, z, .52, blu)                                       # il pesce con una spada vera
    pezzo(gira(lettere(figura="broadsword", larg=.46, alt=None, allarga=0.), -45), acciaio, z + .003, "rilievo", -.60, .02)
    testo("Lu Pesce", OLEO, .56, .17, z, 1.15, blu, "rilievo", .28)
    testo("Spada", OLEO, .56, -.10, z, .95, vernice(tinta("#c4381e"), .06), "rilievo", .28)
    sotto("pesce fresco", .56, -.33, z, .75, blu, alt=.075)


@insegna("sanfoca_la_lantelna")
def f():
    scena()
    z = fascia(tinta("#8e1b1b"), ferro(), w=2.9, sporco=.24)
    nero, crema = vernice((.03, .018, .012), .02), vernice(CREMA, .07)
    fig("lantern-flame", -1.0, .0, z, .46, vernice(tinta("#ffc23a"), .02), alt=.64, fondo=nero, grasso=.001)
    testo("La Lantelna", LOBSTER, .32, .065, z, 1.72, crema, "rilievo", .40)
    sotto("cucina salentina", .32, -.26, z, 1.0, vernice(tinta("#ffc23a"), .04), alt=.092)


# ---------------------------------------------------------------- Melpignano
@insegna("melpignano_pordico_san_giorgio")
def f():
    scena()
    z = pietra(3.05, .92)
    solco = materiale((.20, .13, .06), 0, .9, sporco=0)
    for i in range(3):                                                            # i portici della piazza
        x = -1.28 + .235 * i
        pezzo([[(x - .085, -.27), (x - .085, .08)] + [(x - .085 * math.cos(math.radians(a)), .08 + .085 * math.sin(math.radians(a))) for a in range(10, 180, 10)] + [(x + .085, .08), (x + .085, -.27)]], solco, z)
        pezzo([rett(.045, .028, .004)], solco, z, x=x, y=.275)
    pezzo([rett(.76, .018, .004)], solco, z, x=-1.045, y=.215)
    pezzo([rett(.76, .024, .004)], solco, z, x=-1.045, y=.325)
    rosso = vernice(tinta("#8c2a18"), .16)
    testo("Pordico", CINZEL, .36, .19, z, 1.20, rosso, "rilievo", .24, .05, 800)
    testo("San Giorgio", CINZEL, .36, -.075, z, 1.60, rosso, "rilievo", .25, .03, 800)
    sotto("cucina salentina", .36, -.305, z, .95, solco)


@insegna("melpignano_leonaldo_e_figlio")
def f():
    scena()
    z = fascia(tinta("#f3e7cf"), vernice(tinta("#8c1c1c")), w=3.0, sporco=.28)
    rosso, bruno = vernice(tinta("#a8231d"), .06), vernice(tinta("#3a1a10"), .06)
    fig("lion", -1.13, .02, z, .52, rosso)                                        # il padre e il figlio
    fig("lion", 1.24, -.10, z, .27, rosso, specchio=True)
    testo("Leonaldo", ALFA, .08, .10, z, 1.62, bruno, "rilievo", .30)
    testo("e figlio", OLEO, .08, -.145, z, .60, rosso, alt=.17)
    sotto("carne · fornello", .08, -.305, z, .85, bruno, alt=.080)


# ---------------------------------------------------------------- Corsano
@insegna("corsano_il_brigantino")
def f():
    scena()
    z = tavola((.10, .055, .03), (.045, .022, .012), 3.05, .92, 4, .014, .28)
    oro, crema = oro_dipinto(), vernice(CREMA, .1)
    tubi([rett(2.90, .78, .05) + rett(2.90, .78, .05)[:1]], materiale(tinta("#b89a62"), 0, .8, tinta("#7a6238"), (40, 40, 40), .1, .6), z + .006, .013)      # una cima tutto intorno
    fig("caravel", -1.06, .0, z, .58, crema)
    testo("Pizzeria", OLEO, .34, .245, z, .56, oro, alt=.14)
    testo("Il Brigantino", RYE, .34, .0, z, 1.75, oro, "rilievo", .30, contorno=(vernice(NERO, .02), .009))
    sotto("pizza al metro · asporto", .34, -.27, z, 1.35, crema)


@insegna("corsano_petalo")
def f():
    scena()
    z = fascia(tinta("#fbf6f1"), w=2.75, h=.86, tondo=.06, sporco=.16, lucido=.4, rilievo=.02)
    rosa, verde = vernice(tinta("#dd5f8a"), .04), vernice(tinta("#5c8a4c"), .05)
    x, y = -.92, .04
    for i in range(8):                                                            # una margherita a cui manca un petalo: è già per terra
        if i != 7:
            pezzo(gira([[(.165 + .115 * math.cos(math.radians(a)), .062 * math.sin(math.radians(a))) for a in range(0, 360, 12)]], 45 * i + 10), rosa, z + .0009 * i, x=x, y=y)
    pezzo(disco(x, y, .070), vernice(tinta("#f2b92a"), .03), z + .009)
    pezzo(gira([[(.110 * math.cos(math.radians(a)), .058 * math.sin(math.radians(a))) for a in range(0, 360, 12)]], -18), rosa, z, x=-.48, y=-.285)
    testo("Petalo", PACIFICO, .38, .06, z, 1.25, rosa, "rilievo", .42)
    sotto("fiori · piante", .38, -.27, z, .85, verde, alt=.092)


# ---------------------------------------------------------------- Salice
@insegna("salice_capostazione")
def f():
    scena()
    z = fascia(tinta("#1d5a3c"), vernice(CREMA), w=2.95, sporco=.28, lucido=.4)
    crema = vernice(CREMA, .08)
    forma([rett(.052, .36, .015)], materiale(tinta("#8a5a2c"), 0, .5, sporco=.1), z, .012, .004, -1.04, -.20)      # la paletta del capostazione
    forma([cerchio(-1.04, .10, .235, n=44)[:-1]], crema, z + .004, .012, .004)
    pezzo(disco(-1.04, .10, .165), vernice(tinta("#2f9a4c"), .04), z + .025)
    testo("Bar", OLEO, .32, .255, z, .32, vernice(tinta("#f2c230"), .05), alt=.15)
    testo("CAPOSTAZIONE", OSWALD, .32, .035, z, 1.80, crema, "rilievo", .27, .04, 700)
    for y in (-.115, -.165):                                                      # il binario
        pezzo([rett(1.86, .012, .003)], crema, z, x=.32, y=y)
    for i in range(20):
        pezzo([rett(.030, .085, .003)], vernice(tinta("#3a2412"), .03), z - .0004, x=-.58 + 1.80 * i / 19, y=-.14)
    sotto("caffè in ghiaccio · panini", .32, -.285, z, 1.35, crema, alt=.082)


@insegna("salice_gin_gin")
def f():
    scena()
    z = fascia((.016, .030, .034), w=2.8, h=.86, sporco=.10, lucido=.8, rilievo=0)
    ciano, bianco = materiale(tinta("#7ff0e0"), sporco=0, acceso=.9), vernice(BIANCO, .04)
    pezzo(telaio(2.66, .72, .04, .008), ciano, z)
    fig("glass-celebration", -.92, .0, z, .54, ciano, alt=.56)
    testo("Gin Gin", YESTER, .36, .06, z, 1.45, bianco, "rilievo", .42, grasso=.006)
    sotto("aperitivi · musica", .36, -.255, z, 1.0, ciano, JOSEFINO, .085, .10)


# ---------------------------------------------------------------- Sogliano
@insegna("sogliano_il_due_di_coppe")
def f():
    scena()
    z = fascia(tinta("#1f6a45"), vernice(tinta("#5a2a14")), w=2.95, sporco=.2, rilievo=.3)      # il panno del tavolo
    carta, oro, rosso = vernice(tinta("#fbf4e0"), .08), vernice(tinta("#d9971c"), .03), vernice(tinta("#c4281e"), .03)
    a = gira([rett(.44, .70, .035)], 8)
    coppa = [(.135 * math.cos(math.radians(t)), .09 + .165 * math.sin(math.radians(t))) for t in range(180, 361, 12)]      # la coppa delle carte napoletane
    coppa = [(-.135, .125)] + coppa[:7] + [(-.028, -.085), (-.095, -.125), (-.095, -.145), (.095, -.145), (.095, -.125), (.028, -.085)] + coppa[9:] + [(.135, .125)]
    fascetta = [(-.128, .062), (.128, .062), (.122, .028), (-.122, .028)]
    bocca = cerchio(0, .125, .122, .017)[:-1]
    forma(a, carta, z, .003, .002, -1.03, 0)
    for s in (-1, 1):
        px, py = gira([[(0, s * .172)]], 8)[0][0]
        for sagoma, m, q in ((coppa, oro, 0), (fascetta, rosso, .002), (bocca, rosso, .002)):
            pezzo(gira([sagoma], 8 + (0 if s > 0 else 180)), m, z + .0075 + q, x=-1.03 + px, y=py)
    testo("Il Due", OLEO, -.18, .055, z, .84, vernice(CREMA, .06), "rilievo", .34)
    testo("di Coppe", OLEO, .84, .012, z, 1.02, vernice(tinta("#f2c230"), .05), "rilievo", .34)
    sotto("caffè · aperitivi", .36, -.265, z, 1.0, vernice(CREMA, .06), alt=.092)


@insegna("sogliano_elettrobuio")
def f():
    scena()
    z = cassonetto((.040, .044, .058), luce=.08, sporco=.2)
    acceso, spento = materiale(tinta("#ffe27a"), sporco=0, acceso=1.6), materiale(tinta("#56607a"), sporco=.1, acceso=.04)
    fig("light-bulb", -1.14, .0, z, .42, spento, alt=.62)                         # la lampadina è fulminata, e metà insegna pure
    testo("ELETTRO", BUNGEE, -.18, .07, z, 1.28, acceso, "rilievo", .27)
    testo("BUIO", BUNGEE, .98, .07, z, .80, spento, "rilievo", .27)
    sotto("computer · riparazioni", .32, -.245, z, 1.50, materiale(BIANCO, sporco=.04, acceso=.25), alt=.098)


# ---------------------------------------------------------------- San Cataldo
@insegna("sancataldo_mare_calmo")
def f():
    scena()
    z = fascia(tinta("#e4f0f0"), vernice(tinta("#2c6f93")), w=2.95, sporco=.24)
    blu = vernice(tinta("#1f5a80"), .06)
    pezzo([rett(2.862, .290, .004)], vernice(tinta("#4f9dbd"), .06), z, x=0, y=-.260)      # una tavola: neanche un'onda
    fig("sailboat", -1.04, .045, z + .002, .42, vernice(BIANCO, .03), fondo=blu)
    fig("seagull", 1.22, .20, z + .002, .24, blu)
    testo("Mare Calmo", JOSEFINO, .20, .075, z, 1.72, blu, "rilievo", .30, .06, grasso=.004)
    sotto("crudi · fritture di mare", .20, -.265, z + .002, 1.35, vernice(BIANCO, .03))


@insegna("sancataldo_alibi_di_ferro")
def f():
    scena()
    m = materiale((.20, .20, .21), .9, .48, (.11, .10, .10), (4, 4, 4), .3, .25)
    forma([rett(3.0, .90, .02)], m, 0, .03, .008)
    z, acciaio = .046, materiale((.70, .71, .73), 1, .24, sporco=.08)
    for i in range(12):                                                           # lamiera coi ribattini
        for s in (-1, 1):
            forma(disco(0, 0, .017), m, z - .002, .004, .007, -1.41 + 2.82 * i / 11, s * .39)
    fig("handcuffs", -1.02, .0, z, .54, acciaio, stile="rilievo")
    testo("Alibì di Ferro", ALFA, .36, .05, z, 1.78, vernice(tinta("#f0a03a"), .1), "rilievo", .30, contorno=(vernice((.015, .013, .012), 0), .008))
    sotto("birre alla spina · musica", .36, -.24, z, 1.35, vernice(CREMA, .06))


# ---------------------------------------------------------------- Torre Colimena
@insegna("torrecolimena_casa_della_crosta")
def f():
    scena()
    z = tavola(tinta("#b98a4e"), tinta("#855a2a"), 3.0, .90, 3, .014, .3)
    giallo, bruno = vernice(tinta("#f6c444"), .05), vernice(tinta("#33190b"), .05)
    fig("cheese-wedge", -1.06, .0, z, .60, giallo, fondo=bruno, stile="rilievo")
    testo("Casa", OLEO, -.14, .215, z, .52, bruno, alt=.22)
    testo("della Crosta", OLEO, .38, -.035, z, 1.68, bruno, "rilievo", .34)
    sotto("pecorino · ricotta forte", .38, -.29, z, 1.35, vernice(CREMA, .06))


@insegna("torrecolimena_molo63")
def f():
    scena()
    z = tavola(tinta("#a9a698"), tinta("#7d7a6e"), 3.0, .92, 5, .012, .34)
    bianco, blu, rosso = vernice(BIANCO, .12), vernice(tinta("#1b3a5c"), .1), vernice(tinta("#c4381e"), .06)
    fig("seagull", -1.12, .03, z, .52, bianco, fondo=blu)
    testo("MOLO", ARCHIVO, .02, .07, z, 1.22, blu, "rilievo", .34, .04)
    forma([cerchio(1.06, .05, .285, n=48)[:-1]], bianco, z, .006, .004)            # il salvagente col numero
    for a in (45, 135, 225, 315):
        arco = [(1.06 + q * math.cos(math.radians(a + d)), .05 + q * math.sin(math.radians(a + d))) for q, giro in ((.283, range(-20, 21, 5)), (.205, range(20, -21, -5))) for d in giro]
        pezzo([arco], rosso, z + .0145)
    testo("63", ARCHIVO, 1.06, .05, z + .0145, .30, blu, alt=.20)
    sotto("cucina salentina", .02, -.27, z, 1.0, blu, alt=.095)


# ---------------------------------------------------------------- Noha
@insegna("noha_filone_vittorio")
def f():
    scena()
    z = fascia(tinta("#efe0c0"), vernice(tinta("#6b3a1c")), w=3.0, sporco=.28, rilievo=.2)
    bruno, pane = vernice(tinta("#4a2412"), .06), materiale(tinta("#dc9a45"), 0, .6, tinta("#a8611f"), (10, 10, 10), .05, .5)
    corpo = [(-1.06 + .36 * math.copysign(abs(math.cos(math.radians(a)))**.75, math.cos(math.radians(a))), -.09 + .135 * math.copysign(abs(math.sin(math.radians(a)))**.85, math.sin(math.radians(a)))) for a in range(0, 360, 8)]
    pezzo([corpo], pane, z, "gonfia")                                             # un filone con la corona in testa
    for i in range(4):
        pezzo(striscia([(-1.28 + .145 * i + .030 * t / 6, -.165 + .15 * t / 6) for t in range(7)], .030), bruno, z + .043)
    fig("imperial-crown", -1.06, .19, z + .004, .25, oro_dipinto(), stile="rilievo")
    testo("Filone Vittorio", PLAYFAIR, .34, .07, z, 1.86, bruno, "rilievo", .32)
    sotto("puccia · pizzi · friselle", .34, -.25, z, 1.30, bruno)


@insegna("noha_vossignoria")
def f():
    scena()
    z = fascia((.022, .022, .026), oro_dipinto(), w=2.95, sporco=.12, rilievo=0, lucido=.5)
    crema, oro = vernice(CREMA, .05), vernice(tinta("#e3b95c"), .04)
    fig("top-hat", -1.03, .09, z, .54, crema)
    fig("bow-tie", -1.03, -.245, z, .30, oro)
    testo("Vossignoria", GREAT, .34, .055, z, 1.78, crema, "rilievo", .46, grasso=.006)
    sotto("antipasti · primi · dolci", .34, -.27, z, 1.35, oro)


disegna_tutte()
