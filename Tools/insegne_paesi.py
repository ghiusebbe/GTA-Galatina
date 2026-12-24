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
    testo("San Lolenzo", OLEO, 0, -.065, z, 2.05, vernice(CREMA, .05), "rilievo", .36)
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
    riga("TAKA OFF", -1.295, .155, .37, .56, giallo, OSWALD)
    forma([rett(.36, .235, .02)], giallo, z, .006, .002, -1.295, -.315)
    fig("airplane-departure", -1.295, -.31, z + .0105, .24, vernice((.012, .012, .014), 0))
    riga("MODA DONNA UOMO", -.965, -.315, .1615, .235, bianco, OSWALD)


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
    sopra = [[(x + .34, y + .205) for x, y in a] for a in lettere(testo="DE FINIPUS", font=CINZEL, larg=1.98, alt=.27, spazio=.02, peso=900, allarga=.004)]
    parola = [[(x + .34, y - .13) for x, y in a] for a in lettere(testo="TERRAE", font=CINZEL, larg=1.40, alt=.27, spazio=.10, peso=900, allarga=.004)]
    onda = [[(-1.5 + .02 * k, -.335 + .026 * math.sin(k * .52)) for k in range(151)] + [(1.5, -.42), (-1.5, -.42)]]
    mosaico(2.98, .88, 0, .032, [(telaio(2.98, .88, .001, .041), cotto), (sopra, blu), (parola, blu), (onda, mare), (faro, blu), ([[(x + .34, y + .035) for x, y in rett(1.86, .021, .001)]], oro)], avorio)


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
    sotto("pizze · rustici · panzerotti", -.06, -.285, z, 1.42, vernice(tinta("#123a6b"), .04), alt=.10)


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
    testo("Paratise", PACIFICO, .26, .130, z, 1.52, acqua, "rilievo", .40, grasso=.003, gradi=3)
    testo("BEACH BAR", BUNGEE, .30, -.125, z, 1.05, arancio, alt=.115, spazio=.04, gradi=3)
    sotto("caffè · aperitivi", .28, -.240, z, .72, scura, alt=.070, gradi=3)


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
    scena()
    z = fascia(tinta("#8e1b1b"), ferro(), w=2.9, sporco=.24)
    nero, crema = vernice((.03, .018, .012), .02), vernice(CREMA, .07)
    fig("lantern-flame", -1.0, .0, z, .46, vernice(tinta("#ffc23a"), .02), alt=.64, fondo=nero, grasso=.001)
    testo("La Lantelna", LOBSTER, .32, .065, z, 1.72, crema, "rilievo", .40)
    sotto("cucina salentina", .32, -.26, z, 1.0, vernice(tinta("#ffc23a"), .04), alt=.092)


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
    testo("PORDICO SAN GIORGIO", CINZEL, 0, .195, .0745, 2.72, rosso, "rilievo", .21, .02, 900)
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
    """Lamiera arrugginita traforata, con la luce dietro. E la finestra con le sbarre."""
    scena(tela=(3.2, 1.16))
    lastra_ = rett(3.10, 1.0, .012)
    sopra = [[(x + .42, y + .10) for x, y in a] for a in lettere(testo="ALIBÌ DI FERRO", font=ANTON, larg=2.02, alt=.44, spazio=.05, allarga=.004, tondo=.004)]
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
