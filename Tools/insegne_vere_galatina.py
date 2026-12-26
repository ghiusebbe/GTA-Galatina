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
    a = fusa(*margine(sposta(lettere(testo="Katy", font=DAFOE, larg=1.70), 0, .055), .10, .02, unione=True), spostata(rett(1.9, .20, .09), .10, -.55), tondo=.03)
    sagomato([a], .010, plexi((.25, .20, .24), .55), .050, .003)
    scritta_neon("Katy", DAFOE, 0, .055, .085, 1.65, (1, .06, .30), .011)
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
    piatta("prodotti tipici salentini", OSWALD, 0, -.435, .0330, 1.24, .080, pittura("crema", .1), spazio=.08, peso=600)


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
    piatta("avola", PARISIENNE, .02, .03, z, 1.56, .46, oro, grasso=.005)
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


@insegna("real_domo")
def f():
    """Ottico e fotografo: lettere nere sul muro, e le due O sono obiettivi veri."""
    strada((3.2, 1.2))
    nero, acc = plastica("nero", .4), metallo("cromo", .15, .1, .1)
    scritta("D", MONT, -1.16, .06, 0, None, .52, nero, d=.040, stacco=.010)
    scritta("M", MONT, .26, .06, 0, None, .52, nero, d=.040, stacco=.010)
    for x in (-.48, 1.06):
        sagomato([poligono(80, .33), poligono(80, .285)], .090, nero, .006, .006, x, .06)
        sagomato([poligono(80, .288), poligono(80, .235)], .075, acc, .006, .005, x, .06)
        sagomato([poligono(80, .240)], .040, liscio((.010, .016, .040), .05, 1., 0), .006, .015, x, .06)
        sagomato([ovale(.075, .045)], .0008, plastica("celeste"), .0465, .0001, x - .08, .15, 35)
    piatta("occhiali · foto", MONT, 0, -.43, .0008, 1.30, .110, nero)


@insegna("real_bacca")
def f():
    """Ristorante: legno verde scuro, il nome piccolo di lato e tre bacche che scappano dal bordo."""
    strada((3.2, 1.05))
    z = pannello(rett(2.80, .78, .03), pittura("bosco", .4, legno=True), .030, x=-.03)
    piatta("bacca", COMFORTAA, -1.26, .040, z, 1.36, None, pittura("crema", .15), ancora="s")
    piatta("cucina salentina", COMFORTAA, -1.24, -.265, z, .96, .090, pittura("salvia", .15), ancora="s")
    for x, y, r_ in ((.76, .10, .20), (1.16, -.12, .25), (1.20, .30, .13)):
        sagomato([poligono(60, r_)], .030, pittura("rosso", .3, lucido=.6), z + .001, .010, x, y)
        sagomato([ovale(r_ * .22, r_ * .13)], .0008, pittura("salmone", .1), z + .0325, .0001, x - r_ * .35, y + r_ * .42, 35)


@insegna("real_arrostipizza")
def f():
    """Rosticceria: cassonetto ovale giallo anni Novanta, col fuoco disegnato male."""
    strada((3.2, 1.3), alone=.04)
    z = luminosa(ovale(1.40, .54, esp=.75), "giallo", plastica("rosso"), .12, .80, bordo=.04)
    rosso = plastica("rosso")
    for x in (-1.12, 1.12):
        figura_("flame", x, -.02, z, .30, plastica("arancio"))
    for g, m, k in ((.020, plastica("panna"), 0), (0, rosso, 1)):
        piatta("Arrostipizza", BANGERS, 0, .060, z + .001 * k, 1.90, .34, m, gradi=3, grasso=g)
    piatta("pizze · rustici · panzerotti", FREDOKA, 0, -.305, z, 1.42, .098, plastica("cacao"))


@insegna("real_galenica_leccese")
def f():
    """Cosmesi: la croce verde a led delle farmacie e la lastra bianca col nome sottile."""
    strada((3.2, 1.2), alone=.35)
    nero, verde = plastica("nero", .5), acceso((.04, 1, .22), 1.5)
    c = lambda q, w: [(-q, -w), (q, -w), (q, -q), (w, -q), (w, q), (q, q), (q, w), (-q, w), (-q, q), (-w, q), (-w, -q), (-q, -q)]
    sagomato([c(.16, .44)], .09, nero, .010, .004, -1.02, 0)
    for k in (.0, .055, .11):
        LUCI.append(sagomato([c(.14 - k, .42 - k), c(.118 - k, .398 - k)], .004, verde, .100, .001, -1.02, 0))
    z = pannello(rett(1.98, .62, .01), pittura("bianco", .1), .016, .020, smusso=.002, x=.50)
    piatta("Galenica", MARCELLUS, .50, .125, z, 1.40, .25, plastica("bosco"), grasso=.003)
    piatta("LECCESE", MARCELLUS, .50, -.090, z, .92, .088, plastica("verde"), spazio=.35, grasso=.002)
    piatta("cosmesi · casa", MARCELLUS, .50, -.222, z, .74, .078, plastica("grigio"), grasso=.0015)


@insegna("real_vento_quattro")
def f():
    """Telefonia: due cassonetti, il nome lungo e il disco a quattro spicchi colorati."""
    strada((3.2, 1.4), alone=.04)
    z = cassonetto_(2.10, .66, col("blu"), metallo("alluminio"), -.40, .06, forza=.75, tubi_=2)
    piatta("VENTO", AUDIO, -.40, .185, z, 1.70, .23, plastica("bianco"))
    piatta("QUATTRO", AUDIO, -.40, -.065, z, 1.10, .125, plastica("celeste"), spazio=.10)
    luminosa(poligono(80, .44), "bianco", None, .13, .90, x=1.02, y=.10)
    for k, c_ in enumerate(("rosso", "giallo", "verde", "azzurro")):
        a = [math.radians(90 * k + 6 + 78 * i / 12) for i in range(13)]
        sagomato([[(1.02 + .045 * math.cos(a[6]), .10 + .045 * math.sin(a[6]))] + [(1.02 + .37 * math.cos(t), .10 + .37 * math.sin(t)) for t in a]], .0008, luce(c_, .75), .1440, .0001)
    piatta("telefonia · internet", AUDIO, -.40, -.52, .0008, 1.70, .125, plastica("blu"))


@insegna("real_coniglio_s")
def f():
    """Telefonini: fumetto di lamiera viola, con le due orecchie avvitate sopra."""
    strada((3.2, 1.4))
    v, r_ = pittura("viola", .3, lucido=.5), pittura("rosa", .3)
    for x, g in ((-.72, 8), (-.40, -14)):
        pannello(ovale(.105, .34), v, .020, .006, x=x, y=.34, gradi=g)
        sagomato([ovale(.055, .24)], .0008, r_, .0268, .0001, x, .36, g)
    z = pannello(fusa(spostata(rett(2.70, .72, .30), 0, -.06), [(.70, -.36), (1.20, -.36), (1.26, -.66)], tondo=.015), v, .030, .012)
    piatta("Coniglio's", TITAN, 0, .015, z, 2.10, .36, pittura("panna", .15))
    piatta("smartphone · ricariche", FREDOKA, -.12, -.295, z, 1.40, .100, r_)


@insegna("real_ponento")
def f():
    """Fruttivendolo: il fianco di una cassetta, col nome a stampino."""
    strada((3.2, 1.2))
    pino, verde = vero("coated_pine_02", 1.9, 90, luce=1.25, sporco=.4), sbiadito(col("crema"), (.42, .20, .06), .18)
    for y in (.32, 0, -.32):
        scatola(2.86, .27, .016, pino, 0, y, .030, .003)
    for x in (-1.32, 1.32):
        scatola(.13, 1.00, .024, vero("coated_pine_02", 1.4, 0, luce=1.05, sporco=.5), x, 0, .046, .005)
        for y in (.32, 0, -.32):
            for dy in (-.05, .05):
                O.borchia(x, y + dy, .069, .007, metallo("ferro"))
    piatta("PONENTO", BLACKOPS, 0, .155, .0464, 2.20, .42, verde)
    piatta("FRUTTA · VERDURA", BLACKOPS, 0, -.320, .0464, 1.50, .130, verde)


@insegna("real_zona_libera")
def f():
    """Ristorante: cartello di dogana, strisce bianche e rosse e lettere a stampino."""
    strada((3.2, 1.05))
    b, r_ = pittura("bianco", .45, sporco=.5), pittura("rosso", .45, sporco=.4)
    z = pannello(rett(2.88, .92, .02), b, .012, .020)
    for y in (.385, -.385):
        for k in range(15):
            x = -1.40 + .20 * k
            sagomato([[(max(-1.44, min(1.44, px)), y + py) for px, py in ((x - .05, -.075), (x + .05, -.075), (x + .15, .075), (x + .05, .075))]], .0008, r_, z, .0001)
    piatta("ZONA LIBERA", BLACKOPS, 0, .060, z, 2.52, .32, pittura("nero", .4))
    piatta("cucina salentina", BLACKOPS, 0, -.205, z, 1.30, .100, r_)


@insegna("real_bestie_house")
def f():
    """Animali: l'osso di legno dipinto di azzurro."""
    strada((3.2, 1.05))
    osso = fusa(rett(2.30, .62, .05), *[spostata(poligono(40, .235), sx * 1.19, sy * .215) for sx in (-1, 1) for sy in (-1, 1)], tondo=.05)
    z = pannello(osso, pittura("azzurro", .4, legno=True, lucido=.35), .034, filo=pittura("panna", .2), dentro=.045, spesso=.011)
    piatta("BESTIE HOUSE", KNEWAVE, 0, .040, z, 1.86, .27, pittura("panna", .15))
    piatta("tutto per gli animali", FREDOKA, 0, -.195, z, 1.24, .100, pittura("giallo", .1))
    for x in (-1.20, 1.20):
        figura_("paw", x, 0, z, .24, pittura("panna", .15), gradi=-10 if x < 0 else 10)


@insegna("real_viva_minerva")
def f():
    """Libreria antica: tavola ad arco verde inglese, con la civetta e il nome in oro."""
    strada((3.2, 1.4))
    oro = metallo("oro", .3, .1, .35)
    z = pannello(arcata(2.80, .74, .30), pittura("petrolio", .4, legno=True, lucido=.35), .036, orlo=vero("dark_wood", 1.6), largo=.05, filo=oro, dentro=.03, spesso=.008, y=-.15)
    figura_("owl", 0, .230, z, .27, oro)
    piatta("VIVA MINERVA", CINZEL, 0, -.120, z, 2.10, .23, oro, peso=800)
    piatta("libri · eventi", PLAYFAIR, 0, -.345, z, .82, .085, oro)


@insegna("real_muscarda")
def f():
    """Rosticceria: la tenda da sole rossa, col nome sulla balza."""
    strada((3.2, 1.4))
    a, z = tendone(2.90, [pittura("rosso", .1, lucido=0), pittura("panna", .1, lucido=0)], su=.56, giu=-.16, sporge=.30, cade=.36, strisce=15, denti=False)
    scatola(2.92, .34, .006, pittura("panna", .1, lucido=0), 0, -.345, z - .003, .001)
    scatola(2.92, .018, .001, pittura("rosso", .1), 0, -.500, z + .0035, 0)
    piatta("Muscarda", SHRIK, -1.34, -.335, z + .0036, 1.46, .27, pittura("rosso", .1), ancora="s")
    piatta("pizze · rustici · panzerotti", FREDOKA, 1.36, -.345, z + .0036, 1.18, .085, pittura("cacao", .1), ancora="d")


@insegna("real_muscara")
def f():
    """Gelateria: lastra rosa cipria e la crema di cioccolato che cola dal bordo di sopra."""
    strada((3.2, 1.3))
    z = pannello(rett(2.80, 1.02, .12), pittura("cipria", .15, lucido=.6, ruvido=.2), .030, .010)
    r = random.Random(11)
    giu = [(-1.40, .30)]
    for k in range(9):
        x, h_ = -1.24 + .31 * k, r.uniform(.05, .20)
        giu += [(x - .10, .30 - h_ * .4), (x - .055, .28 - h_), (x, .25 - h_), (x + .055, .28 - h_), (x + .10, .30 - h_ * .4)]
    sagomato([[(1.40, .39), (1.28, .51), (-1.28, .51), (-1.40, .39)] + curva(giu + [(1.40, .30)], False, 5)], .012, pittura("cacao", 0, lucido=1., ruvido=.12, sporco=0), z, .005)
    piatta("Muscara", MOLLE, 0, -.120, z + .001, 1.80, .36, pittura("carminio", .1))
    piatta("gelati · spumoni · creme", FREDOKA, 0, -.400, z + .001, 1.32, .095, pittura("cacao", .1))


@insegna("real_stazione_bandiera")
def f():
    """Bar: l'orologio della stazione, tondo, che sporge, con la targhetta sotto."""
    bandiera_(.9, 1.0)
    nero, b = pittura("nero", .3, lucido=.4), liscio(col("panna"), .15, .8, .25)
    sagomato([poligono(90, .385)], .050, nero, 0, .008, 0, .095)
    sagomato([poligono(90, .345)], .004, b, .049, .001, 0, .095)
    for k in range(60):
        a, l_, w = math.radians(6 * k), .055 if k % 5 == 0 else .020, .016 if k % 5 == 0 else .006
        scatola(w, l_, .0008, plastica("nero"), .310 * math.sin(a) * (1 if k % 5 else .95), .095 + .310 * math.cos(a) * (1 if k % 5 else .95), .0535, 0, -6 * k)
    for g, l_, w in ((-300, .19, .024), (-60, .28, .016)):
        a = math.radians(-g)
        scatola(w, l_, .003, plastica("nero"), l_ * .42 * math.sin(a), .095 + l_ * .42 * math.cos(a), .056 + .004 * (w < .02), .0005, g)
    O.borchia(0, .095, .062, .020, plastica("rosso"))
    z = pannello(rett(.84, .195, .02), nero, .030, .030, y=-.385)
    piatta("Bar Stazione", OSWALD, 0, -.355, z, .70, .095, b, peso=600)
    piatta("caffè · cornetti", OSWALD, 0, -.445, z, .40, .044, b)


@insegna("real_ginnastica")
def f():
    """Tabacchi e bar: la T dei tabaccai e la tavola con le strisce della tuta."""
    strada((3.2, 1.2))
    b = pittura("bianco", .3, lucido=.6)
    z = pannello(rett(.62, .92, .02), pittura("nero", .3, lucido=.6), .020, .030, filo=b, dentro=.025, spesso=.010, x=-1.13)
    piatta("T", STAAT, -1.13, .02, z, None, .56, b)
    z = pannello(rett(2.16, .74, .02), pittura("blu", .4, legno=True), .026, .012, x=.32)
    for k in (0, 1):
        scatola(2.16, .035, .0008, b, .32, .285 - .065 * k, z, 0)
    piatta("GINNASTICA", STAAT, .32, -.010, z, 1.80, .26, b, spazio=.04)
    piatta("sali e tabacchi · caffè", STAAT, .32, -.255, z, 1.24, .098, pittura("giallo", .2), spazio=.04)


@insegna("real_dak")
def f():
    """Supermercato: il cassonetto lungo coi bordi tondi, il nome in corsa e la riga rossa."""
    strada((3.2, 1.05), alone=.04)
    z = luminosa(rett(2.86, .86, .20), "bianco", plastica("azzurro"), .12, .98, bordo=.035, tubi_=2)
    piatta("DAK", RACING, -.62, .065, z, 1.40, .50, plastica("azzurro"))
    for x0, x1, y in ((-1.30, .30, -.270), (-1.22, .10, -.325)):
        sagomato([[(x0, y - .017), (x1, y - .017), (x1 + .03, y + .017), (x0 + .03, y + .017)]], .0008, plastica("rosso"), z, .0001)
    for t, y in (("spesa", .215), ("di tutti", .005), ("i giorni", -.215)):
        piatta(t, RACING, .42, y, z, None, .135, plastica("rosso" if t == "spesa" else "azzurro"), ancora="s")


@insegna("real_il_loggiato")
def f():
    """Ristorante: tre archi di pietra leccese, e il nome in ferro sotto."""
    strada((3.2, 1.4))
    pietra_ = vero("sandstone_cracks", 1.3, 0, tinge=(.64, .56, .40), forza=.75, luce=1.2, sporco=.45, fondo=.008, ruvido=(.7, .95))
    fuori = fusa(spostata(rett(2.84, .56, .01), 0, -.24), *[spostata(arcata(.945, .30, .30), x, .12) for x in (-.945, 0, .945)], tondo=.004)
    buchi = [spostata(arcata(.62, .16, .24, 24), x, .13) for x in (-.945, 0, .945)]
    sagomato([fuori] + [b[::-1] for b in buchi], .060, pietra_, .005, .010)
    for x in (-.945, 0, .945):
        sagomato([spostata(arcata(.60, .15, .23, 24), x, .13)], .006, pittura("cacao", .3, lucido=0), .004, .001)
    scritta("IL LOGGIATO", MARCELLUS, 0, -.185, .066, 2.10, .22, metallo("ferro"), d=.012, grasso=.005, smusso=.002)
    piatta("cucina salentina", MARCELLUS, 0, -.415, .0662, 1.10, .092, pittura("cacao", .2), grasso=.002)


@insegna("real_non_solo_selfie")
def f():
    """Stampe foto: tre istantanee appese al filo con le mollette, una parola l'una."""
    strada((3.2, 1.4))
    legno_, bianco = vero("coated_pine_02", .6, 0, luce=1.2), pittura("bianco", .05, sporco=.3)
    tubo([(-1.5, .56, .03), (-.75, .47, .03), (0, .445, .03), (.75, .47, .03), (1.5, .56, .03)], .0045, plastica("nero"))
    for t, x, y, w, g, c in (("NON", -.98, .0, .86, 4, "azzurro"), ("SOLO", 0, -.045, .92, -3, "fucsia"), ("SELFIE", 1.0, .0, .88, 5, "arancio")):
        p = lambda dx, dy: spostata([(dx, dy)], x, y, g)[0]
        sagomato([rett(w, .92, .012)], .005, bianco, .014, .001, x, y, g)
        a = p(0, .075)
        sagomato([rett(w - .11, .66, .004)], .0008, pittura(c, .08), .0194, .0001, *a, g)
        piatta(t, MONT, *a, .0204, w - .22, .27, bianco, gradi=g)
        scatola(.045, .16, .022, legno_, *p(0, .475), .018, .004, g)
    piatta("stampe", DAFOE, -.96, -.350, .0202, None, .125, plastica("nero"), gradi=4)
    piatta("fototessere", DAFOE, 1.03, -.345, .0202, None, .130, plastica("nero"), gradi=5)


@insegna("real_la_guglia")
def f():
    """Pizzeria: tavola rossa che in mezzo sale a guglia, con la croce di ferro in cima."""
    strada((3.2, 1.5))
    oro = metallo("oro", .3, .1, .35)
    meta = [(1.44, -.50), (1.44, .10), (.46, .10), (.40, .20), (.27, .20), (.23, .33), (.13, .33), (.095, .46), (.045, .46), (0, .66)]
    z = pannello(meta + [(-x, y) for x, y in meta[-2::-1]], pittura("bordeaux", .45, legno=True, lucido=.3), .036, orlo=oro, largo=.018, alto=.009)
    figura_("fleur-de-lys", 0, .245, z, .17, oro)
    piatta("La Guglia", BERK, 0, -.075, z, 1.95, .28, oro)
    piatta("cucina salentina", BERK, 0, -.350, z, 1.24, .110, pittura("crema", .2))


@insegna("real_desper")
def f():
    """Supermercato di quartiere: lamiera verde e gialla, il nome in negativo e il prezzo tondo."""
    strada((3.2, 1.2))
    z = pannello(rett(2.90, .92, .02), pittura("limone", .4, lucido=.4), .012, .020)
    sagomato([[(-1.45, -.46), (.62, -.46), (.92, .46), (-1.45, .46)]], .0008, pittura("verde", .4, lucido=.4), z, .0001)
    piatta("DESPER", BOWLBY, -.40, .070, z + .001, 1.72, .36, pittura("panna", .2))
    piatta("spesa di tutti i giorni", FREDOKA, -.42, -.300, z + .001, 1.40, .105, pittura("limone", .2))
    figura_("shopping-cart", 1.14, .0, z, .46, pittura("verde", .3))


@insegna("real_riva")
def f():
    """Pasticceria: un biscotto secco gigante, coi bordi smerlati, i buchini e il nome stampato."""
    strada((3.2, 1.3))
    z = pannello(smerlata(2.62, .88, .046, .010), pittura("ocra", .0, ruvido=.6, lucido=.05, sporco=.55), .045, .012, smusso=.014)
    buio = pittura("marrone", 0, ruvido=.7, lucido=0)
    sagomato([rett(2.46, .72, .04), rett(2.44, .70, .035)], .0008, buio, z, .0001)
    for x in range(-6, 7):
        for y in (-.29, .29):
            sagomato([poligono(16, .012)], .0008, buio, z, .0001, x * .185, y)
    piatta("RIVA", BOWLBY, 0, .055, z, 1.50, .32, buio, spazio=.12)
    piatta("PASTICCIOTTI · DOLCI SALENTINI", FREDOKA, 0, -.180, z, 1.66, .080, buio, spazio=.05)


@insegna("real_conat")
def f():
    """Supermercato: il cassonetto basso, bianco, col nome verde e il cestino."""
    strada((3.2, .95), alone=.04)
    z = cassonetto_(2.92, .66, col("panna"), metallo("alluminio"), 0, 0, forza=.98, tubi_=2)
    v = plastica("verde")
    piatta("conat", COMFORTAA, -1.28, .010, z, 1.28, None, v, ancora="s")
    scatola(.006, .42, .0008, v, .20, 0, z, 0)
    piatta("spesa di", COMFORTAA, .32, .075, z, None, .115, plastica("arancio"), ancora="s")
    piatta("tutti i giorni", COMFORTAA, .32, -.095, z, None, .115, plastica("arancio"), ancora="s")
    figura_("basket", 1.22, .0, z, .27, v)


@insegna("real_valle_del_re")
def f():
    """Prodotti tipici: il coperchio di una cassa di vino, marchiato a fuoco e inchiodato."""
    strada((3.2, 1.2))
    z, buio = pannello(rett(2.76, .90, .008), vero("oak_veneer_01", 1.4, 90, luce=1.35, sporco=.35), .022, .014), sbiadito((.055, .022, .010), (.40, .25, .11), .10)
    sagomato([rett(2.58, .72, .05), rett(2.55, .69, .04)], .0008, buio, z, .0001)
    figura_("crown", -.98, .035, z, .44, buio)
    piatta("Valle del Re", GOTICO, .30, .095, z, 1.76, .27, buio)
    piatta("PRODOTTI TIPICI", MARCELLUS, .30, -.180, z, 1.24, .085, buio, spazio=.14, grasso=.002)
    viti(2.66, .80, z - .001, metallo("ferro"), .008)


@insegna("real_fiorentina_bandiera")
def f():
    """Vini: il fondo di una botte, col cerchio di ferro e il marchio."""
    bandiera_(.9, 1.0)
    f_ = metallo("ferro")
    sagomato([poligono(90, .435), poligono(90, .395)], .060, f_, 0, .004)
    pannello(poligono(90, .397), vero("wood_table_worn", .9, 90, luce=1.1, sporco=.45), .034, .004, smusso=.002)
    for x in (-.24, -.08, .08, .24):
        h_ = math.sqrt(.395 ** 2 - x * x)
        scatola(.004, 2 * h_, .0008, pittura("cacao", 0), x, 0, .0385, 0)
    c = pittura("crema", .3)
    figura_("grapes", 0, .195, .0395, .20, c)
    piatta("Fiorentina", BERK, 0, -.045, .0395, .66, .155, c)
    piatta("vini del Salento", PLAYFAIR, 0, -.205, .0395, .48, .062, c)


@insegna("real_pizza_follia")
def f():
    """Pizzeria: manifesto da circo, raggi rossi e gialli e l'ovale in mezzo."""
    strada((3.2, 1.3))
    z = pannello(rett(2.86, 1.08, .03), pittura("giallo", .45, sporco=.4), .014, .020)
    for k in range(0, 36, 2):
        a0, a1 = math.radians(10 * k), math.radians(10 * k + 10)
        t = lambda a: min(1.42 / max(1e-6, abs(math.cos(a))), .53 / max(1e-6, abs(math.sin(a))))
        p = [(0, 0)] + [(t(a0 + (a1 - a0) * i / 6) * math.cos(a0 + (a1 - a0) * i / 6), t(a0 + (a1 - a0) * i / 6) * math.sin(a0 + (a1 - a0) * i / 6)) for i in range(7)]
        sagomato([p], .0008, pittura("rosso", .45, sporco=.4), z, .0001)
    z = pannello(ovale(1.14, .40, esp=.8), pittura("crema", .4, sporco=.4), .001, z + .001, filo=pittura("rosso", .3), dentro=.022, spesso=.010, smusso=.0002)
    piatta("PIZZA FOLLIA", SANCREEK, 0, .055, z, 1.86, .33, pittura("nero", .3))
    piatta("cucina salentina", SANCREEK, 0, -.235, z, 1.06, .110, pittura("rosso", .3))


@insegna("real_eurospan")
def f():
    """Supermercato: il cassonetto da periferia, blu, con lo spicchio di strisce colorate."""
    strada((3.2, 1.05), alone=.04)
    z = cassonetto_(2.94, .86, col("blu"), metallo("alluminio"), 0, 0, forza=.72, tubi_=3)
    for k, c_ in enumerate(("rosso", "arancio", "giallo", "panna")):
        x = 1.415 - .15 * (4 - k)
        sagomato([[(x - .30, -.385), (min(1.42, x - .15), -.385), (min(1.42, x + .15), .385), (x, .385)]], .0008, plastica(c_), z + .0002 * k, .0001)
    piatta("EUROSPAN", MONT, -1.34, .080, z, 1.94, .28, plastica("bianco"), ancora="s")
    piatta("spesa di tutti i giorni", MONT, -1.33, -.225, z, 1.40, .105, plastica("giallo"), ancora="s")


@insegna("real_cristallo")
def f():
    """Bar: lastra a specchio con gli spigoli tagliati, incisa e verniciata di nero."""
    strada((3.2, 1.2))
    nero = plastica("nero", .4)
    z = pannello(smussata(2.80, .92, .20), pittura("nero", .1, lucido=.6), .018, .010)
    z = pannello(smussata(2.70, .82, .175), metallo("cromo", .10, .1, .1), .010, z, smusso=.006)
    sagomato([smussata(2.56, .68, .145), smussata(2.535, .655, .140)], .0008, nero, z, .0001)
    piatta("CRISTALLO", LIMELIGHT, 0, .055, z, 2.10, .29, nero)
    piatta("caffè · cornetti · pasticciotti", LIMELIGHT, 0, -.205, z, 1.52, .080, nero)
    for x in (-1.17, 1.17):
        sagomato([poligono(4, .070, 0)], .0008, nero, z, .0001, x, .05)


@insegna("real_acqua___shampoo")
def f():
    """Cosmesi e casa: la lastra che ondeggia, lettere bianche da piscina."""
    strada((3.2, 1.3))
    z = pannello(onda(2.90, .84, .055, 2.5), liscio(col("acqua"), .12, .9, .2), .035, .010, smusso=.012)
    for k, y in enumerate((-.295, -.355)):
        sagomato([onda(2.90, .020, .050, 2.5)], .0008, pittura("menta", 0, sporco=0), z, .0001, 0, y)
    f_ = lambda x, y: (x, y + .055 * math.sin(2 * math.pi * 2.5 * x / 2.90))
    b = plastica("bianco")
    piatta("Acqua & Shampoo", LILITA, 0, .110, z + .0012, 2.42, .30, b, piega=f_)
    piatta("cosmesi · casa", LILITA, 0, -.170, z + .0012, 1.10, .115, b, piega=f_)


@insegna("real_da_giampaolo")
def f():
    """Bar aperto nel 1974: le tre strisce marroni e arancio che fanno la curva."""
    strada((3.2, 1.3))
    z = pannello(rett(2.86, 1.06, .16), pittura("crema", .4, lucido=.5, sporco=.4), .030, .010)
    for k, c_ in enumerate(("marrone", "terracotta", "arancio", "ocra")):
        r0, r1, cx, cy = .86 - .085 * k, .785 - .085 * k, 1.42, -.53
        arco_ = lambda r_: [(cx + r_ * math.cos(math.radians(90 + 90 * i / 24)), cy + r_ * math.sin(math.radians(90 + 90 * i / 24))) for i in range(25)]
        sagomato([[(min(x, 1.43), max(y, -.53)) for x, y in arco_(r0) + arco_(r1)[::-1]]], .0008, pittura(c_, .4, lucido=.5), z, .0001)
    piatta("da", YESTER, -1.20, .285, z, None, .20, pittura("terracotta", .3), ancora="s")
    piatta("Giampaolo", YESTER, -.36, -.010, z + .001, 1.72, .38, pittura("marrone", .25))
    piatta("caffè · cornetti · pasticciotti", RIGHTEOUS, -1.22, -.375, z, 1.50, .100, pittura("marrone", .2), ancora="s")


@insegna("real_familia")
def f():
    """Supermercato di famiglia: cinque sagome accanto, dalla più alta alla più piccola, e la fascia col nome."""
    strada((3.2, 1.1))
    for x, h_, c_ in ((-1.24, .60, "blu"), (-1.02, .54, "rosso"), (-.82, .40, "verde"), (-.65, .30, "arancio")):
        m = pittura(c_, .3, lucido=.4)
        pannello(fusa(spostata(rett(.17 * (h_ + .35), h_ * .72, .06), 0, -.40 + h_ * .36), spostata(poligono(36, .10 * (h_ + .35)), 0, -.40 + h_ * .84), tondo=.008), m, .022, .012 + .006 * (x > -1), x=x)
    z = pannello(rett(1.94, .60, .02), pittura("giallo", .35, lucido=.4), .024, .012, x=.46, y=-.10)
    piatta("Familia", PAYTONE, .46, -.040, z, 1.62, .33, pittura("blu", .2))
    piatta("spesa di tutti i giorni", FREDOKA, .46, -.310, z, 1.40, .100, pittura("rosso", .2))


@insegna("real_dolci_e_paraggi")
def f():
    """Pasticceria: tre tavole una sopra l'altra come i piani di una torta."""
    strada((3.2, 1.4))
    for t, w, h_, y, c_, m, a in (("caffè · dolci · aperitivi", 2.84, .26, -.385, "cacao", "cipria", .115), ("Paraggi", 2.36, .40, -.045, "rosa", "cacao", .31), ("Dolci e", 1.62, .36, .345, "panna", "carminio", .27)):
        z = pannello(rett(w, h_, .035), pittura(c_, .3, legno=True, lucido=.35), .034, .010, y=y)
        piatta(t, BERK if a > .2 else MARCELLUS, 0, y - (.0 if a > .2 else 0), z, w - .30, a, pittura(m, .15), grasso=.002)
        for k in range(int(w / .11)):
            sagomato([poligono(16, .020)], .012, pittura("panna", .1, lucido=.4), .024, .006, (k - (int(w / .11) - 1) / 2) * .11, y + h_ / 2)


@insegna("real_scalone")
def f():
    """Pasticceria: sette lastre di marmo che scendono come gradini, una lettera di bronzo l'una."""
    strada((3.2, 1.4))
    b = metallo("bronzo", .3, .2, .5)
    for k, l_ in enumerate("SCALONE"):
        x, y = -1.23 + .41 * k, .36 - .095 * k
        scatola(.395, .44, .034, marmo((.80 - .02 * (k % 3), .78, .73)), x, y, .008, .003)
        scritta(l_, CINZEL, x, y, .042, None, .25, b, d=.014, peso=800, smusso=.002)
    piatta("pasticciotti", CINZEL, -1.40, -.255, .0008, 1.02, .105, plastica("marrone"), ancora="s", peso=800)
    piatta("dolci salentini", CINZEL, -1.40, -.390, .0008, 1.24, .105, plastica("marrone"), ancora="s", peso=800)


@insegna("real_cose_costose")
def f():
    """Oro e argento: tutto nero, tutto vuoto, e il nome piccolissimo. Il prezzo non c'è."""
    strada((3.2, 1.1))
    z = pannello(rett(2.94, .86, .003), liscio((.010, .010, .012), .08, 1., .15), .020, .025, smusso=.001)
    scritta("cose costose", ITALIANA, .0, .02, z, 1.70, .205, metallo("oro", .2, .05, .15), d=.006, grasso=.006, smusso=.0015)
    piatta("ORO · ARGENTO", MARCELLUS, 1.36, -.355, z, .52, .046, metallo("oro", .2, .05, .15), ancora="d", spazio=.2, grasso=.001)


@insegna("real_tuttocento")
def f():
    """Casalinghi a poco prezzo: il cartellone scritto a pennarello su carta fluorescente."""
    strada((3.2, 1.3))
    nero, rosso = plastica("nero", .6), plastica("rosso", .6)
    z = pannello(rotta(2.80, 1.04, .003, .2, 3), liscio((.98, .82, .02), .7, 0, .1), .004, .012, smusso=.0005, gradi=-1)
    piatta("TUTTOCENTO", KNEWAVE, 0, .175, z, 2.44, .36, nero, gradi=-1)
    sagomato(striscia([(-1.18, -.055), (-.6, -.030), (0, -.050), (.6, -.040), (1.20, -.075)], .035), .0008, rosso, z, .0001)
    piatta("casalinghi · regali", KNEWAVE, -.26, -.260, z, 1.62, .170, rosso, gradi=1)
    sagomato(margine(stella(1.05, -.26, .20, 12, .74), 0, .004), .0008, rosso, z, .0001)
    piatta("100", KNEWAVE, 1.05, -.26, z + .001, .24, .15, plastica("bianco", .6), gradi=10)
    for x in (-1.32, 1.32):
        scatola(.15, .055, .0010, liscio((.75, .70, .52), .5, .1), x, .47, z + .001, 0, 32 if x < 0 else -32)


costruisci_tutte()
