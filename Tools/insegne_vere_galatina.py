"""Le insegne dei negozi di Galatina, col metodo nuovo: una funzione per insegna (attrezzi in insegne_officina.py e insegne_sagome.py).

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md. Qui non ci sono Katy Bar, Cupido... fatte con Nano Banana (Insegne/real_*.png).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


@insegna("real_madò")
def f():
    """Bar: la fascia dipinta dal pittore di insegne, col nome enorme e la lista a destra."""
    strada((3.2, 1.2))
    z = pannello(rett(2.92, .92, .01), pittura("crema", .45, legno=True))
    scatola(.94, .92, .001, pittura("mattone", .45, legno=True), .99, 0, z, 0)
    piatta("Madò", LIMELIGHT, -.48, 0, z, 1.72, .62, pittura("nero", .25))
    for t, y in (("caffè", .25), ("cornetti", 0), ("pasticciotti", -.25)):
        piatta(t, LIMELIGHT, .60, y, z + .0014, None, .125 if t != "caffè" else .15, pittura("crema", .2), ancora="s")


@insegna("real_katy")
def f():
    """Bar: il nome al neon rosa su una lastra trasparente tagliata attorno."""
    strada((3.2, 1.4), sole=.25, cielo=.30, esposizione=0, alone=.8, notte=True)
    a = fusa(*margine(sposta(lettere(testo="Katy", font=DAFOE, larg=1.75), 0, .08), .10, .02, unione=True), spostata(rett(1.9, .20, .09), .10, -.55), tondo=.03)
    sagomato([a], .010, plexi((.25, .20, .24), .55), .050, .003)
    scritta_neon("Katy", DAFOE, 0, .08, .085, 1.70, (1, .06, .30), .011)
    scritta_neon("caffè · cornetti · pasticciotti", COMFORTAA, .10, -.55, .080, 1.66, (.45, .85, 1), .0042)


@insegna("real_la_tana_della_volpe_bandiera")
def f():
    """Ristorante: tondo di corten che sporge, con la volpe tagliata al laser."""
    bandiera_(.8, .8)
    c = metallo("corten")
    sagomato([poligono(80, .385), poligono(80, .355)], .030, metallo("ferro"), .0, .004)
    pannello(poligono(80, .357), c, .012, .006, smusso=.001)
    figura_("fox", 0, .115, .0185, .34, pittura("crema", .3))
    piatta("La Tana", BERK, 0, -.120, .0188, .40, .105, pittura("crema", .2))
    piatta("della Volpe", BERK, 0, -.225, .0188, .42, .088, pittura("crema", .2))


@insegna("real_uvs")
def f():
    """Abbigliamento: tre lettere sottili e lontanissime su una lastra nera. Costa caro e si vede."""
    strada((3.2, 1.0))
    z = pannello(rett(2.90, .74, .004), pittura("nero", .1, ruvido=.5), .018, .025, smusso=.001)
    b = plastica("bianco")
    for c_, x in (("U", -1.02), ("V", 0), ("S", 1.02)):
        scritta(c_, MARCELLUS, x, .055, z, None, .40, b, d=.008, grasso=.004, smusso=.001)
    piatta("MODA DONNA · UOMO", MARCELLUS, 0, -.265, z, 1.30, .066, b, spazio=.22, grasso=.0015)


@insegna("real_il_nido_della_taranta")
def f():
    """Ristorante: il tamburello con la pelle dipinta e la fascia rossa annodata che porta il nome."""
    strada((3.2, 1.3))
    pelle, rosso, legno_ = pittura("crema", .5), pittura("carminio", .3, legno=True), vero("wood_table_worn", 1.2)
    pannello(nastro(2.30, .40, .14, .0), rosso, .022, .010, x=.33, y=-.06)
    sagomato([poligono(90, .52), poligono(90, .455)], .085, legno_, .010, .006, -.92, 0)
    sagomato([poligono(90, .46)], .010, pelle, .062, .002, -.92, 0)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        O.borchia(-.92 + .487 * math.cos(a), .487 * math.sin(a), .093, .020, metallo("ottone"))
    figura_("spider-alt", -.92, .02, .0725, .50, pittura("nero", .3))
    piatta("IL NIDO DELLA TARANTA", CINZEL, .42, -.06, .0326, 1.66, .150, pittura("crema", .2), peso=800)
    piatta("cucina salentina", PLAYBALL, .42, -.36, .0008, 1.05, .125, pittura("carminio", .2))


@insegna("real_cielo")
def f():
    """Abbigliamento: cinque lettere celesti appese ai fili a un tubo di ferro."""
    strada((3.2, 1.3))
    f_, c = metallo("ferro"), [plastica(k) for k in ("celeste", "azzurro", "celeste", "azzurro", "celeste")]
    tubo([(-1.42, .55, .075), (1.42, .55, .075)], .013, f_, morbido=False)
    for x in (-1.36, 1.36):
        tubo([(x, .55, 0), (x, .55, .075)], .011, f_, morbido=False)
    for l_, x, y, m in zip("CIELO", (-1.08, -.54, -.04, .46, 1.08), (.10, .16, .08, .15, .11), c):
        scritta(l_, MONT, x, y - .08, .060, None, .46, m, d=.030)
        for dx in ((-.1, .1) if l_ != "I" else (0,)):
            tubo([(x + dx, .55, .075), (x + dx, y + .10, .075)], .0022, f_, morbido=False)
    piatta("moda donna · uomo", MONT, 0, -.42, .0008, 1.42, .105, plastica("blu"))


@insegna("real_dekko_bandiera")
def f():
    """Idee regalo: smalto fucsia a bordi scavati, col nome di traverso."""
    bandiera_(.9, 1.0)
    z = pannello(scavata(.82, .92, .10), pittura("fucsia", .3, lucido=.7, ruvido=.15), .020, 0, filo=pittura("panna", .1), dentro=.030, spesso=.007)
    piatta("Dekko", SHRIK, 0, .05, z, .70, .30, pittura("panna", .15), gradi=9)
    piatta("idee regalo", FREDOKA, .02, -.285, z, .46, .085, pittura("giallo", .1))


@insegna("real_virgola")
def f():
    """Cartoleria: un foglio di quaderno a righe, col nome in bella copia e la virgola segnata in rosso."""
    strada((3.2, 1.3))
    z = pannello(rett(2.86, 1.08, .05), pittura("panna", .15, lucido=.1), .014, .018, smusso=.002)
    for k in range(7):
        scatola(2.86, .006, .0006, pittura("celeste", .1), 0, .36 - .135 * k, z, 0)
    scatola(.010, 1.08, .0006, pittura("salmone", .1), -1.02, 0, z + .0004, 0)
    for y in (-.34, 0, .34):
        O.borchia(-1.27, y, z, .034, liscio((.05, .05, .05), .8, 0))
    piatta("Virgola", DAFOE, .02, .060, z + .001, 1.80, .52, pittura("blu", .1))
    piatta(",", ABRIL, 1.16, -.06, z + .0012, None, .36, pittura("rosso", .1))
    piatta("cartoleria · scuola", DAFOE, .06, -.385, z + .001, 1.20, .15, pittura("blu", .1))


@insegna("real_frisella_corner")
def f():
    """Friselleria: la lunetta di legno sopra la porta, col nome lungo l'arco."""
    strada((3.2, 1.4))
    z = pannello(lunetta(2.86, 1.12), pittura("ocra", .45, legno=True), .035, orlo=pittura("bosco", .4, legno=True), largo=.06, alto=.016)
    piatta("FRISELLA", BOWLBY, 0, .16, z, 2.05, .30, pittura("bosco", .2), piega=corona(0, 1.75))
    piatta("corner", MOLLE, 0, -.16, z, .92, .24, pittura("panna", .15), gradi=4)
    piatta("friselle · pizzi · pane", FREDOKA, 0, -.405, z, 1.50, .105, pittura("bosco", .15))


@insegna("real_chalet_dei_gerani")
def f():
    """Bar: assi scure tagliate a tetto, scritta gotica e tre cuori traforati."""
    strada((3.2, 1.1))
    legno_, orlo = vero("dark_wood", 2.2, 0, luce=1.1), pittura("panna", .5, legno=True)
    casa = [(-1.40, -.48), (1.40, -.48), (1.40, .12), (0, .46), (-1.40, .12)]
    pannello(casa, legno_, .030)
    for s in (-1, 1):
        sagomato([[(0, .52), (s * 1.50, .155), (s * 1.50, .065), (0, .43)][::s]], .030, orlo, .036, .003)
    piatta("Chalet dei Gerani", GOTICO, 0, -.045, .0405, 2.30, .30, pittura("panna", .25))
    piatta("caffè · aperitivi", GOTICO, 0, -.335, .0405, 1.10, .125, pittura("salmone", .2))
    for x in (-1.12, 1.12):
        figura_("hearts", x, -.32, .0405, .20, pittura("rosso", .2))


@insegna("real_stretto")
def f():
    """Abbigliamento: l'insegna è stretta come il nome, un listello solo da muro a muro."""
    strada((3.2, 1.0))
    z = pannello(rett(2.96, .40, .003), pittura("nero", .12, ruvido=.5), .040, .012, smusso=.001)
    piatta("STRETTO", BEBAS, 0, 0, z, 2.35, .30, plastica("bianco"), spazio=.55, ancora="c")
    z = pannello(rett(1.10, .13, .003), pittura("rosso", .15), .024, .012, smusso=.001, x=.93, y=-.31)
    piatta("MODA DONNA · UOMO", BEBAS, .93, -.31, z, .92, .080, plastica("bianco"), spazio=.12)


@insegna("real_l_albero_di_osiride_bandiera")
def f():
    """Regali: scudo di legno verde con l'albero in foglia d'oro."""
    bandiera_(.9, 1.0)
    oro = metallo("oro", .3, .1, .4)
    z = pannello(scudo(.80, .92), pittura("bosco", .4, legno=True), .035, 0, orlo=oro, largo=.020, alto=.012)
    figura_("fruit-tree", 0, .14, z, .42, oro, d=.004)
    piatta("L'Albero", BERK, 0, -.150, z, .50, .115, oro)
    piatta("di Osiride", BERK, 0, -.270, z, .42, .090, oro)


@insegna("real_fiordipagina")
def f():
    """Libreria: una pagina stampata, col capolettera rosso."""
    strada((3.2, 1.2))
    z = pannello(rett(2.80, .96, .004), pittura("panna", .1, lucido=0, sporco=.35), .016, .022, smusso=.001)
    scatola(.62, .62, .001, pittura("carminio", .15), -.98, .06, z, 0)
    piatta("F", DMSERIF, -.98, .06, z + .0012, None, .46, pittura("panna", .1))
    piatta("iordipagina", DMSERIF, -.58, .165, z, 1.80, None, pittura("nero", .12), ancora="s")
    for k, w in enumerate((1.80, 1.80)):
        scatola(w, .006, .0006, pittura("nero", .1), .32, -.115 - .135 * k, z, 0)
    piatta("libri · eventi", DMSERIF, .32, -.180, z, .92, .092, pittura("carminio", .12))
    piatta("cap. I", DMSERIF, -.98, -.355, z, .26, .062, pittura("nero", .1))


@insegna("real_terre___sapori_alimentari")
def f():
    """Alimentari: la latta di una volta, con la targa in mezzo e la vernice partita."""
    strada((3.2, 1.3))
    oro = pittura("oro", .35)
    z = pannello(rett(2.86, 1.08, .06), pittura("terracotta", .6, lucido=.4), .016, .016, filo=oro, dentro=.045, spesso=.012)
    z = pannello(cartiglio(2.30, .56), pittura("crema", .45, lucido=.3), .004, z - .002, filo=pittura("bosco", .3), dentro=.030, spesso=.007, y=.13)
    piatta("TERRE", SANCREEK, 0, .135, z, 1.40, .36, pittura("bosco", .3))
    piatta("Sapori Alimentari", LOBSTER, 0, -.275, .0330, 1.46, .185, pittura("crema", .3))
    piatta("prodotti tipici salentini", OSWALD, 0, -.435, .0330, 1.12, .072, oro, spazio=.08)


@insegna("real_carapace")
def f():
    """Borse e valigie: otto piastre come quelle del guscio, una lettera per piastra."""
    strada((3.2, 1.1))
    r_ = .213
    for k, l_ in enumerate("CARAPACE"):
        x, y = (k - 3.5) * .368, .115 + (.055 if k % 2 else -.055)
        z = pannello(poligono(6, r_, 30), vero("brown_leather", .5 + .05 * k, 40 * k, tinge=(.20, .17, .06) if k % 2 else (.30, .15, .05), forza=.7, luce=1.2, lucido=.3), .030, .012, smusso=.012, x=x, y=y)
        scritta(l_, CINZEL, x, y, z - .001, None, .205, metallo("ottone", .25, .1, .3), d=.007, peso=800, smusso=.0015)
    z = pannello(rett(1.72, .17, .008), vero("brown_leather", .6, tinge=(.14, .10, .04), forza=.6), .014, .012, y=-.345)
    piatta("borse · valigie · accessori", MARCELLUS, 0, -.345, z, 1.50, .085, metallo("ottone", .25, .1, .3), grasso=.002)


@insegna("real_favola")
def f():
    """Libreria: la tavola blu notte con le stelle d'oro sparse, e la F che è il doppio delle altre."""
    strada((3.2, 1.3))
    oro = metallo("oro", .3, .1, .35)
    z = pannello(cartiglio(2.84, .98), pittura("notte", .35, legno=True, lucido=.3), .034, orlo=oro, largo=.016, alto=.008)
    piatta("F", PARISIENNE, -.80, .04, z, None, .70, oro, grasso=.006)
    piatta("avola", PARISIENNE, .12, .03, z, 1.50, .44, oro, grasso=.005)
    r = random.Random(5)
    for k in range(16):
        x = -1.25 + 2.5 * k / 15
        sagomato(stella(x, (.34 if k % 2 else -.36) + r.uniform(-.05, .05), r.uniform(.012, .030), 4, .32, 90), .0008, oro, z, .0001)
    piatta("libri · eventi", PLAYFAIR, .22, -.300, z, .82, .085, oro)


@insegna("real_orobella")
def f():
    """Abbigliamento: lettere d'oro sottili con la luce calda dietro, su una lastra nera."""
    strada((3.2, 1.1), sole=.6, cielo=.7, alone=.45)
    z = pannello(rett(2.90, .84, .004), pittura("nero", .1, ruvido=.5), .025, .020, smusso=.001)
    retro("Orobella", ITALIANA, 0, .070, z, 2.20, .42, metallo("oro", .25, .05, .2), acceso((1, .62, .25), 1.6), d=.014, stacco=.022, grasso=.010)
    piatta("MODA DONNA · UOMO", MARCELLUS, 0, -.285, z, 1.16, .062, metallo("oro", .25, .05, .2), spazio=.20, grasso=.0015)


@insegna("real_vento")
def f():
    """Telefonini: cassonetto storto in avanti e lettere con la scia."""
    strada((3.2, 1.2), alone=.04)
    z = luminosa([(-1.46, -.42), (1.20, -.42), (1.46, .42), (-1.20, .42)], "acqua", None, .11, .78)
    piatta("VENTO", FASTER, -.02, .085, z, 2.30, .42, plastica("bianco"), grasso=.003)
    piatta("smartphone · ricariche", AUDIO, .06, -.265, z, 1.70, .105, plastica("notte"))


@insegna("real_soraurora")
def f():
    """Rosticceria: il sole che sorge a raggi dietro la fascia, tutto dipinto a mano su tavole."""
    strada((3.2, 1.4))
    a = [(.98 * math.cos(math.pi * k / 40), -.22 + .82 * math.sin(math.pi * k / 40)) for k in range(41)]
    pannello(a, pittura("giallo", .45, legno=True), .024, .006)
    for k in range(0, 11, 2):
        t0, t1 = math.pi * k / 11, math.pi * (k + 1) / 11
        sagomato([[(0, -.2), (.96 * math.cos(t0), -.22 + .80 * math.sin(t0)), (.96 * math.cos((t0 + t1) / 2), -.22 + .80 * math.sin((t0 + t1) / 2)), (.96 * math.cos(t1), -.22 + .80 * math.sin(t1))]], .0008, pittura("arancio", .45, legno=True), .0312, .0001)
    z = pannello(rett(2.86, .56, .02), pittura("rosso", .4, legno=True), .030, .012, filo=pittura("crema", .3), dentro=.030, spesso=.008, y=-.20)
    piatta("Soraurora", LECKERLI, 0, -.135, z, 2.02, .32, pittura("crema", .15))
    piatta("pizze · rustici · panzerotti", FREDOKA, 0, -.385, z, 1.55, .090, pittura("giallo", .15))


@insegna("real_teatro_averno")
def f():
    """Galleria del vecchio teatro: facciata déco a gradoni, oro su nero, con due file di lampadine."""
    strada((3.2, 1.4), alone=.12)
    oro = metallo("oro", .28, .1, .3)
    p = [(1.46, -.52), (1.46, .12), (1.20, .12), (1.20, .30), (.90, .30), (.90, .46), (.56, .46), (.56, .60)]
    g = p + [(-x, y) for x, y in p[::-1]]
    z = pannello(g, pittura("nero", .25, lucido=.4), .045, orlo=oro, largo=.022, alto=.012)
    piatta("TEATRO", LIMELIGHT, 0, .345, z, .82, .17, oro)
    scritta("AVERNO", LIMELIGHT, 0, .030, z, 2.12, .34, oro, d=.012)
    piatta("negozi · caffè · cinema", LIMELIGHT, 0, -.290, z, 1.60, .100, oro)
    bulbi([(-1.32 + 2.64 * k / 24, -.440) for k in range(25)], z + .004, .0140)


@insegna("real_partenopea")
def f():
    """Pizzeria: una lastra bianca e una riga sola di ferro blu che fa il Vesuvio e il mare."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .012), pittura("bianco", .15, sporco=.35), .016, .020, smusso=.002)
    v = [(-1.30, -.02), (-1.02, .0), (-.80, .10), (-.60, .27), (-.51, .345), (-.44, .31), (-.37, .335), (-.27, .24), (-.14, .13), (.02, .16), (.14, .10), (.34, .01), (.70, -.02), (1.30, -.02)]
    tubo([(x, y, z + .004) for x, y in curva(v, False)], .0095, plastica("azzurro"), morbido=False)
    piatta("partenopea", COMFORTAA, 0, -.190, z, 2.10, .27, plastica("blu"))
    piatta("cucina salentina", COMFORTAA, 1.30, .270, z, .86, .090, plastica("azzurro"), ancora="d")


@insegna("real_pilastri")
def f():
    """Bar: due pilastri di pietra ai lati e in mezzo la trave di ferro col nome."""
    strada((3.2, 1.3))
    pietra_ = vero("sandstone_cracks", 1.1, 0, tinge=(.62, .54, .38), forza=.8, luce=1.15, sporco=.5, fondo=.010, ruvido=(.7, .95))
    for s in (-1, 1):
        for w, h, y, d in ((.40, .10, .50, .085), (.34, .82, .04, .065), (.42, .12, -.43, .090)):
            scatola(w, h, d, pietra_, s * 1.24, y, .004, .010)
    scatola(2.20, .52, .022, metallo("ferro"), 0, .02, .016, .003)
    for y in (.27, -.23):
        scatola(2.20, .028, .050, metallo("ferro"), 0, y, .016, .003)
    piatta("PILASTRI", STAAT, 0, .065, .0384, 1.72, .27, pittura("crema", .3), spazio=.14)
    piatta("caffè · aperitivi", STAAT, 0, -.145, .0384, .86, .085, pittura("ocra", .25), spazio=.08)


@insegna("real_il_cantafavole_bandiera")
def f():
    """Libreria: il telo dipinto del cantastorie, appeso al bastone."""
    bandiera_(.9, 1.0)
    tubo([(-.42, .44, .02), (.42, .44, .02)], .014, vero("dark_wood", .8), morbido=False)
    z = pannello(spostata(rotta(.76, .86, .004, .06, 4), 0, 0), vero("rough_linen", .35, tinge=(.74, .62, .40), forza=.9, luce=1.3), .008, .010, smusso=.002)
    piatta("Il Cantafavole", SANCREEK, 0, .325, z, .66, .13, pittura("carminio", .35))
    for k, (n, c) in enumerate((("castle", "blu"), ("crown", "ocra"), ("lion", "terracotta"), ("caravel", "petrolio"))):
        x, y = (-.18, .18)[k % 2], (.115, -.150)[k // 2]
        scatola(.33, .245, .0008, pittura(c, .4), x, y, z, 0)
        figura_(n, x, y, z + .001, .19, pittura("crema", .3), alt=.20)
    piatta("libri · eventi", LOBSTER, 0, -.355, z, .46, .095, pittura("nero", .25))


@insegna("real_della_via")
def f():
    """Bar: la targa della via, di smalto blu, coi buchi dei tasselli."""
    strada((3.2, 1.1))
    b = pittura("bianco", .2, lucido=.8, ruvido=.12)
    z = pannello(rett(2.70, .82, .05), pittura("blu", .35, lucido=.8, ruvido=.12, sporco=.35), .010, .012, filo=b, dentro=.030, spesso=.016)
    piatta("Bar", MARCELLUS, -1.10, .235, z, .30, .13, b, ancora="s", grasso=.003)
    piatta("DELLA VIA", MONT, 0, -.015, z, 2.16, .27, b)
    piatta("caffè · aperitivi", MARCELLUS, 1.14, -.265, z, .86, .105, b, ancora="d", grasso=.002)
    viti(2.52, .64, z - .001, metallo("ferro"), .013)


@insegna("real_lo_sperone_bandiera")
def f():
    """Birreria: la rotella dello sperone tagliata nella lamiera, col cartello di legno davanti."""
    bandiera_(.9, 1.0)
    c = metallo("corten")
    pannello(stella(0, .05, .43, 12, .72, 90)[0], c, .014, 0, smusso=.002)
    sagomato([poligono(60, .275), poligono(60, .255)], .006, metallo("ferro"), .0145, .001, 0, .05)
    z = pannello(rett(.86, .33, .015), vero("wood_table_worn", 1.1), .022, .020, smusso=.005, y=-.02)
    piatta("Lo Sperone", RYE, 0, .025, z, .76, .150, pittura("crema", .2))
    piatta("birre · panini", RYE, 0, -.115, z, .52, .075, pittura("ocra", .2))


@insegna("real_il_pagliaio")
def f():
    """Trattoria di campagna: tela di sacco tirata su un telaio, il nome marchiato."""
    strada((3.2, 1.2))
    z = quadro(2.70, .84, vero("rough_linen", .32, tinge=(.60, .43, .20), forza=.85, luce=1.2, sporco=.4), vero("wood_planks_dirt", 1.4, 90), largo=.9)
    piatta("Il Pagliaio", RYE, 0, .070, z, 2.02, .33, sbiadito((.10, .045, .02), (.36, .25, .12), .18))
    piatta("cucina salentina", RYE, 0, -.235, z, 1.24, .115, sbiadito((.10, .045, .02), (.36, .25, .12), .12))


@insegna("real_corte_della_brace")
def f():
    """Braceria: assi bruciate, e le lettere di ferro con la brace accesa dietro."""
    strada((3.2, 1.2), sole=.55, cielo=.6, alone=.65)
    for k in range(4):
        scatola(2.90 - .05 * (k % 2), .238, .030, vero("black_painted_planks", 1.9, 90, luce=.8, sporco=.2), .02 * (k % 3 - 1), .363 - .242 * k, .008, .005)
    retro("CORTE DELLA BRACE", ALFA, 0, .080, .040, 2.52, .30, metallo("ferro"), acceso((1, .16, .015), 2.4), d=.022, stacco=.030)
    piatta("cucina salentina", ALFA, 0, -.235, .0392, 1.16, .110, pittura("arancio", .15))


@insegna("real_del_campanile_bandiera")
def f():
    """Bar: la campana di bronzo in lamiera, piatta, col nome a sbalzo."""
    bandiera_(.9, 1.0)
    b = metallo("bronzo", .32)
    meta = [(0, .44), (.055, .435), (.065, .36), (.17, .31), (.225, .18), (.245, -.05), (.29, -.23), (.40, -.36), (.40, -.41), (0, -.41)]
    pannello(curva(meta[:8], False) + meta[8:] + [(-x, y) for x, y in meta[8:9]] + [(-x, y) for x, y in curva(meta[:8], False)[::-1]], b, .035, 0, smusso=.012)
    O.borchia(0, -.44, .010, .050, b)
    for y in (.265, -.300):
        scatola(.34 if y > 0 else .62, .012, .008, metallo("ottone"), 0, y, .035, .002)
    piatta("Del", MARCELLUS, 0, .165, .0356, None, .085, pittura("panna", .1), grasso=.002)
    piatta("Campanile", MARCELLUS, 0, .015, .0356, .44, .100, pittura("panna", .1), grasso=.003)
    piatta("caffè · souvenir", MARCELLUS, 0, -.155, .0356, .42, .058, pittura("panna", .1), grasso=.0015)


@insegna("real_santa_cristina")
def f():
    """Trattoria: smalto bianco con la cornice a quadretti rossi della tovaglia."""
    strada((3.2, 1.2))
    z = pannello(rett(2.88, 1.00, .02), pittura("panna", .3, lucido=.6), .014, .016)
    q, r_ = .10, pittura("rosso", .3, lucido=.6)
    for i in range(28):
        for j in range(10):
            if (i < 2 or i > 25 or j < 2 or j > 7) and (i + j) % 2 == 0:
                scatola(q, q, .0007, r_, -1.35 + q * i, -.45 + q * j, z, 0)
    piatta("Santa Cristina", OLEO, 0, .060, z, 2.10, .31, r_)
    piatta("cucina salentina", OLEO, 0, -.195, z, 1.05, .110, pittura("bosco", .2))


@insegna("real_civico_11_bandiera")
def f():
    """Ristorante: il numero civico di maiolica, quello della porta accanto, grande."""
    bandiera_(.9, 1.0)
    blu = liscio(col("blu"), .15, .9, .2)
    z = pannello(rett(.80, .92, .03), liscio(col("panna"), .13, .9, .35), .028, 0, smusso=.010)
    sagomato([rett(.72, .84, .06), rett(.685, .805, .05)], .0008, blu, z, .0001)
    piatta("civico", PARISIENNE, 0, .265, z, .42, .16, blu, grasso=.003)
    piatta("11", ABRIL, 0, -.035, z, None, .36, blu)
    piatta("cucina salentina", MARCELLUS, 0, -.325, z, .54, .064, blu, grasso=.0015)


@insegna("real_degli_orsetti")
def f():
    """Focacceria per famiglie: la tavola coi bordi tondi e le orecchie."""
    strada((3.2, 1.4))
    m, c = pittura("marrone", .35, legno=True, lucido=.3), pittura("crema", .25)
    orecchie = [spostata(poligono(40, .19), x, .34) for x in (-1.16, -.74, .74, 1.16)]
    z = pannello(fusa(spostata(rett(2.84, .86, .28), 0, -.10), *orecchie, tondo=.03), m, .032)
    for x in (-1.16, -.74, .74, 1.16):
        sagomato([poligono(30, .105)], .0008, pittura("salmone", .3), z, .0001, x, .355)
    piatta("degli Orsetti", CHANGO, 0, -.030, z + .001, 2.30, .30, c)
    piatta("cucina salentina", FREDOKA, 0, -.330, z + .001, 1.20, .115, pittura("ocra", .2))


@insegna("real_salento_sogno_case")
def f():
    """Agenzia immobiliare: cassonetto da franchising, bianco e blu, col tetto a spigolo."""
    strada((3.2, 1.2), alone=.04)
    z = cassonetto_(2.92, .96, col("bianco"), metallo("alluminio"), 0, 0, forza=.80, tubi_=2)
    blu, arancio = plastica("blu"), plastica("arancio")
    scatola(.86, .86, .0008, blu, -.98, 0, z, 0)
    sagomato([[(-1.30, .02), (-.98, .30), (-.66, .02), (-.66, .10), (-.98, .385), (-1.30, .10)]], .0008, arancio, z + .001, .0001)
    sagomato([[(-1.18, -.28), (-.78, -.28), (-.78, .06), (-.98, .235), (-1.18, .06)], [(-1.03, -.28), (-1.03, -.06), (-.93, -.06), (-.93, -.28)]], .0008, plastica("bianco"), z + .001, .0001)
    piatta("SALENTO", MONT, -.44, .215, z, 1.52, .20, blu, ancora="s")
    piatta("SOGNO CASE", MONT, -.44, -.025, z, 1.80, .20, arancio, ancora="s")
    piatta("case nel Salento", MONT, -.44, -.285, z, 1.20, .092, blu, ancora="s")


costruisci_tutte()
