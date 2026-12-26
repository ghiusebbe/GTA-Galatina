"""Le insegne dei paesi dell'interno (Maglie, Nardò, Casarano, Tricase, Copertino, la Grecìa...), col metodo nuovo: una funzione per insegna.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Attrezzi in insegne_officina.py e insegne_sagome.py. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


@insegna("maglie_blums")
def f():
    """Abbigliamento: velluto verde salvia e un mazzo di fiori dipinti nell'angolo."""
    strada((3.2, 1.2))
    z = pannello(rett(2.80, .90, .44), pittura("salvia", .25, lucido=.1), .030, orlo=metallo("ottone", .25, .1, .3), largo=.014, alto=.008)
    piatta("Blums", SHRIK, -.02, .060, z, 1.42, .40, pittura("panna", .15))
    piatta("moda donna · uomo", FREDOKA, 0, -.275, z, 1.10, .095, pittura("bosco", .15))
    for x, y, q, c in ((-1.10, .06, .30, "salmone"), (-.92, -.22, .20, "panna"), (1.08, .02, .28, "rosa"), (.90, .26, .18, "panna")):
        figura_("daisy", x, y, z, q, pittura(c, .15), gradi=q * 200)


@insegna("maglie_nirs")
def f():
    """Scarpe: scatola da scarpe arancione, vista di fronte, col coperchio e l'etichetta della misura."""
    strada((3.2, 1.2))
    z = pannello(rett(2.72, .84, .006), pittura("arancio", .1, lucido=.2, sporco=.2), .050, .010, y=-.06)
    scatola(2.82, .24, .070, pittura("arancio", .1, lucido=.2, sporco=.2), 0, .330, .010, .006)
    b, n = plastica("bianco"), plastica("nero")
    piatta("NIRS", RACING, -.40, -.140, z, 1.50, .44, b)
    z = pannello(rett(.66, .46, .006), pittura("bianco", 0, lucido=.1), .0015, z, smusso=.0003, x=.94, y=-.14)
    piatta("scarpe", OSWALD, .68, -.02, z, None, .100, n, ancora="s")
    piatta("borse", OSWALD, .68, -.155, z, None, .100, n, ancora="s")
    for k, w in enumerate((.012, .006, .018, .006, .010, .020, .006, .014, .006, .012, .018, .008)):
        scatola(w, .080, .0006, n, .69 + .043 * k, -.290, z, 0)


@insegna("maglie_candido_1860")
def f():
    """Abbigliamento storico: porcellana bianca con le lettere nere e la data in un ovale."""
    strada((3.2, 1.2))
    n, b = liscio(col("nero"), .15, .8, .1), liscio(col("bianco"), .12, .9, .3)
    z = pannello(rett(2.88, .80, .02), b, .024, .010, smusso=.008)
    sagomato([rett(2.76, .68, .01), rett(2.735, .655, .008)], .0008, n, z, .0001)
    piatta("CANDIDO", DMSERIF, -.32, .055, z, 1.78, .30, n)
    piatta("moda donna · uomo", DMSERIF, -.32, -.220, z, 1.20, .098, n)
    z = pannello(ovale(.36, .27), n, .012, z - .002, smusso=.005, x=1.0)
    piatta("dal", DMSERIF, 1.0, .125, z, None, .070, b)
    piatta("1860", DMSERIF, 1.0, -.030, z, .50, .170, b)


@insegna("maglie_della_libelta")
def f():
    """Bar: tre fasce di lamiera, verde bianca e rossa, leggermente sfalsate."""
    strada((3.2, 1.3))
    for y, c, x in ((.330, "verde", -.06), (-.330, "rosso", .06)):
        pannello(rett(2.76, .30, .01), pittura(c, .45, lucido=.4), .014, .012, x=x, y=y)
    z = pannello(rett(2.86, .38, .01), pittura("bianco", .45, lucido=.4), .018, .028)
    piatta("DELLA LIBERTÀ", STAAT, 0, .012, z, 2.42, .29, pittura("nero", .3), spazio=.03)
    piatta("caffè · cornetti", STAAT, -1.30, -.345, .0268, 1.10, .125, pittura("bianco", .25), ancora="s", spazio=.04)
    piatta("pasticciotti", STAAT, 1.32, -.345, .0268, .84, .125, pittura("bianco", .25), ancora="d", spazio=.04)


@insegna("maglie_magrio")
def f():
    """Gelateria: cassonetto stretto e alto in mezzo a due barre pastello."""
    strada((3.2, 1.3), alone=.05)
    for k, c in enumerate(("rosa", "limone", "menta", "celeste")):
        for s in (-1, 1):
            luminosa(rett(.080, 1.06 - .16 * k, .040), c, plastica("bianco"), .075, .80, bordo=.010, x=s * (.84 + .165 * k), y=0)
    z = luminosa(rett(1.40, 1.06, .06), "bianco", plastica("bianco"), .11, .85, bordo=.018, tubi_=2)
    piatta("MAGRIO", BEBAS, 0, .100, z, 1.14, .56, plastica("fucsia"))
    piatta("gelati · spumoni", FREDOKA, 0, -.340, z, 1.04, .115, plastica("petrolio"))


@insegna("maglie_vittoria_1964")
def f():
    """Abbigliamento: la pubblicità dipinta di una volta, giallo ocra e ombre nere sulle lettere."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .02), pittura("ocra", .5, lucido=.2), .014, .016)
    n, c = pittura("nero", .35), pittura("crema", .3)
    for dx, m, k in ((.026, n, 0), (0, c, 1)):
        piatta("Vittoria", YESTER, -.34 + dx, .080 - dx, z + .0011 * k, 1.90, .46, m)
    z2 = pannello(poligono(50, .265), pittura("rosso", .35, lucido=.3), .001, z, smusso=.0003, x=1.06, y=.04)
    piatta("1964", STAAT, 1.06, .04, z2, .42, .19, c)
    sagomato([[(-1.30, -.235), (.62, -.235), (.72, -.33), (.62, -.425), (-1.30, -.425)]], .0008, n, z, .0001)
    piatta("moda donna · uomo", RIGHTEOUS, -.34, -.330, z + .001, 1.50, .115, c)


@insegna("maglie_mardinucci")
def f():
    """Pasticceria storica: marrone e oro, col fregio di riccioli e il corsivo."""
    strada((3.2, .95))
    oro = metallo("oro", .28, .1, .35)
    z = pannello(rett(2.88, .74, .02), pittura("cacao", .3, legno=True, lucido=.4), .034, orlo=vero("lacquered_cherry_wood", 1.8, 90, luce=.8), largo=.05, alto=.018)
    piatta("Mardinucci", LOBSTER, 0, .060, z, 1.86, .30, oro)
    piatta("pasticciotti · dolci salentini", PLAYFAIR, 0, -.205, z, 1.66, .092, pittura("crema", .1))


@insegna("maglie_pebe")
def f():
    """Ristorante: tre semicerchi di colore e il nome minuscolo, da trattoria di design."""
    strada((3.2, 1.2))
    z = pannello(rett(2.80, .96, .008), pittura("panna", .15, lucido=.1), .024, .012)
    meta = lambda r_, g0: [(r_ * math.cos(math.radians(g0 + 180 * k / 40)), r_ * math.sin(math.radians(g0 + 180 * k / 40))) for k in range(41)]
    for x, y, r_, g, c in ((-1.02, 0, .36, 90, "terracotta"), (-1.00, 0, .36, -90, "ocra"), (-.62, -.12, .24, 0, "bosco")):
        sagomato([meta(r_, g)], .0008, pittura(c, .2, lucido=.1), z, .0001, x, y)
    piatta("pebè", COMFORTAA, .36, .080, z, 1.24, .46, pittura("nero", .1))
    piatta("cucina salentina", COMFORTAA, .36, -.320, z, 1.12, .115, pittura("terracotta", .1))


@insegna("maglie_venditre")
def f():
    """Ristorante: il numero in rilievo grande, bianco su rosso mattone, e il nome in lettere accanto."""
    strada((3.2, 1.3))
    z = pannello(rett(.96, 1.04, .01), pittura("mattone", .35, legno=True), .040, x=-.94)
    scritta("23", ABRIL, -.94, .02, z, .74, .56, pittura("panna", .2), d=.026)
    piatta("VENTITRÉ", DMSERIF, .56, .150, .0008, 1.80, .285, plastica("mattone"))
    scatola(1.80, .010, .004, plastica("mattone"), .56, -.105, 0, .001)
    piatta("cucina salentina", DMSERIF, .56, -.250, .0008, 1.40, .145, plastica("nero"))


@insegna("maglie_sarapanda")
def f():
    """Abbigliamento: il tondo col panda, e il nome su canne di bambù verdi."""
    strada((3.2, 1.3))
    ba = vero("oak_veneer_01", .4, 90, tinge=(.30, .46, .14), forza=.85, luce=1.4)
    for k in range(5):
        y = .28 - .14 * k
        tubo([(-.62, y, .030), (1.46, y, .030)], .068, ba, morbido=False)
        for x in (-.10, .52, 1.14):
            x += .10 * (k % 2)
            tubo([(x - .006, y, .030), (x + .006, y, .030)], .073, ba, morbido=False)
    z = pannello(rett(1.86, .40, .02), pittura("nero", .3, legno=True), .018, .096, x=.44, y=.03)
    piatta("SARAPANDA", KNEWAVE, .44, .03, z, 1.62, .27, pittura("bianco", .2))
    z = pannello(poligono(80, .52), pittura("bianco", .2, lucido=.5), .030, .086, orlo=plastica("nero"), largo=.028, alto=.010, x=-.90)
    figura_("panda", -.90, 0, z, .70, plastica("nero"))
    piatta("moda donna · uomo", KNEWAVE, .44, -.485, .0008, 1.34, .135, plastica("nero"))


@insegna("maglie_camomirra")
def f():
    """Abbigliamento: giallo camomilla e lettere tonde bianche, una margherita al posto del punto."""
    strada((3.2, 1.2))
    z = pannello(fusa(*[spostata(poligono(40, r_), x, y) for x, y, r_ in ((-1.0, 0, .42), (-.4, .06, .46), (.3, .03, .47), (.95, 0, .43), (0, -.10, .40))], tondo=.05), pittura("giallo", .2, lucido=.3), .030)
    piatta("Camomirra", CHANGO, 0, .070, z, 2.10, .27, pittura("bianco", .1))
    piatta("moda donna · uomo", FREDOKA, 0, -.215, z, 1.30, .110, pittura("terracotta", .15))
    for x, y in ((-1.10, .24), (1.12, -.20)):
        figura_("daisy", x, y, z, .19, pittura("bianco", .1))


@insegna("maglie_terraveccia")
def f():
    """Abbigliamento: un cotto antico inciso, spaccato a metà."""
    strada((3.2, 1.2))
    cotto, buio = vero("sandstone_cracks", 1.0, tinge=(.60, .26, .13), forza=.92, luce=1.25, sporco=.4, fondo=.012), pittura("cacao", .2, lucido=0)
    r = random.Random(4)
    cr = [(.20 + r.uniform(-.05, .05), -.46 + .092 * k) for k in range(11)]
    for s, a in ((0, [(-1.42, -.46)] + cr + [(-1.42, .46)]), (1, [(1.42, .46)] + cr[::-1] + [(1.42, -.46)])):
        a = [(px + (.018 if s else -.018), py + (.014 if s else -.006)) for px, py in a]
        z = pannello(a, cotto, .045, smusso=.008, gradi=-.8 if s else 0)
    piatta("TERRAVECCIA", META, 0, .070, z, 2.40, .235, pittura("crema", .35))
    piatta("moda donna · uomo", META, 0, -.225, z, 1.40, .110, pittura("crema", .3))


@insegna("maglie_plimigi")
def f():
    """Scarpe: lettere scatolate rosse e basse su una lunga mensola di metallo."""
    strada((3.2, 1.2), alone=.05)
    scatola(2.92, .030, .110, metallo("alluminio"), 0, -.180, 0, .004)
    scatolate("PLIMIGI", ARCHIVO, 0, .070, .006, 2.56, .42, "rosso", metallo("alluminio"), .085, .85)
    piatta("scarpe · borse", ARCHIVO, 0, -.330, .0008, 1.46, .145, plastica("nero"))


@insegna("maglie_intimissimo")
def f():
    """Biancheria: raso color cipria teso nella cornice sottile, e il nome piccolo in corsivo."""
    strada((3.2, 1.2))
    z = quadro(2.76, .94, liscio((.80, .50, .47), .30, .8, 0), metallo("oro", .25, .1, .2), largo=.45)
    piatta("Intimissimo", PARISIENNE, 0, .055, z, 1.92, .36, plastica("bordeaux"), grasso=.007)
    piatta("MODA DONNA · UOMO", MARCELLUS, 0, -.240, z, 1.10, .070, plastica("bordeaux"), spazio=.20, grasso=.002)


@insegna("maglie_rahu")
def f():
    """Scarpe: pannello di sughero coi bordi tagliati e il nome cucito con lo spago."""
    strada((3.2, 1.2))
    z = pannello(rett(2.72, .94, .06), vero("sandstone_cracks", .45, tinge=(.56, .36, .18), forza=.9, luce=1.3, fondo=.006), .030)
    spago, n = plastica("panna", .7, 0), pittura("nero", .1)
    piatta("RAHU", TITAN, 0, .090, z, 1.90, .46, n)
    for a in lettere(testo="RAHU", font=TITAN, larg=1.90, alt=.46, tondo=.004):
        q = max(margine([a if sum(p[0] * w[1] - w[0] * p[1] for p, w in zip(a, a[1:] + a[:1])) > 0 else a[::-1]], .024, .004), key=len) if max(p[0] for p in a) - min(p[0] for p in a) > .22 else None
        if q:
            cuciti([(px, py + .090) for px, py in q + q[:1]], spago, z, .036)
    piatta("scarpe · borse", FREDOKA, 0, -.300, z, 1.06, .125, n)


@insegna("maglie_emoziomi_sposa")
def f():
    """Abiti da sposa: una striscia di pizzo bianco e il corsivo argento sul muro grigio perla."""
    strada((3.2, 1.3))
    b, ar = pittura("bianco", .05, lucido=.3, sporco=.15), metallo("cromo", .25, .1, .15)
    z = pannello(rett(2.80, .84, .01), pittura((.60, .57, .56), .05, lucido=.3, sporco=.1), .020, y=.02)
    for s in (-1, 1):
        den = [spostata(poligono(24, .075), -1.33 + .148 * k, .02 + s * .42) for k in range(19)]
        buchi = [spostata(poligono(10, .022), -1.33 + .148 * k, .02 + s * .44)[::-1] for k in range(19)] + [spostata(poligono(8, .012), -1.256 + .148 * k, .02 + s * .385)[::-1] for k in range(18)]
        sagomato([fusa(spostata(rett(2.80, .10), 0, .02 + s * .39), *den, tondo=.002)] + buchi, .006, b, z - .004 + .002, .001)
    piatta("Emozioni", GREAT, -.34, .110, z, 1.56, .38, ar, grasso=.008)
    piatta("SPOSA", MARCELLUS, .88, .050, z, .74, .135, ar, spazio=.20, grasso=.003)
    piatta("moda donna · uomo", MARCELLUS, 0, -.205, z, 1.20, .092, plastica("ardesia"), grasso=.002)


@insegna("maglie_mumati_gioierri")
def f():
    """Gioielleria: lastra d'acciaio satinato e il nome inciso, col taglio del diamante."""
    strada((3.2, 1.1))
    ac, blu = metallo("acciaio", .28, .1, .3), liscio(col("notte"), .15, .8, .05)
    z = pannello(rett(2.90, .74, .003), blu, .018, .010, smusso=.002)
    z = pannello(rett(2.78, .62, .003), ac, .012, z, smusso=.003)
    piatta("MUMATTI", ITALIANA, .24, .070, z, 1.62, .25, blu, spazio=.08, grasso=.006)
    piatta("GIOIELLI", ITALIANA, -.57, -.190, z, .72, .100, blu, spazio=.12, grasso=.003, ancora="s")
    piatta("oro · argento", ITALIANA, 1.04, -.190, z, .72, .092, blu, ancora="d", grasso=.003)
    r_ = .26
    for a, b_ in (((-r_, .10), (r_, .10)), ((-r_, .10), (0, -.26)), ((r_, .10), (0, -.26)), ((-r_ * .6, .22), (r_ * .6, .22)), ((-r_ * .6, .22), (-r_, .10)), ((r_ * .6, .22), (r_, .10)), ((-.10, .10), (0, -.26)), ((.10, .10), (0, -.26)), ((-.10, .10), (0, .22)), ((.10, .10), (0, .22))):
        sagomato(striscia([a, ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2), b_], .012), .0008, blu, z, .0001, -.98, .02)


@insegna("maglie_brooker")
def f():
    """Abbigliamento: tessuto gessato grigio e l'etichetta bordeaux appuntata."""
    strada((3.2, 1.1))
    z = pannello(rett(2.88, .90, .004), stoffa((.085, .090, .105), .14, .1), .022, smusso=.004)
    for k in range(20):
        scatola(.006, .90, .0006, plastica("tortora", .7, 0), -1.33 + .14 * k, 0, z, 0)
    z = pannello(rett(2.02, .56, .004), stoffa("bordeaux", .14, .1), .006, z, smusso=.002)
    b = rett(1.94, .48)
    c = plastica("panna", .7, 0)
    cuciti(b + b[:1], c, z, .040)
    piatta("BROOKER", CINZEL, 0, .050, z, 1.56, .210, c, peso=800)
    piatta("moda donna · uomo", CINZEL, 0, -.140, z, 1.06, .078, c, peso=800)


@insegna("maglie_solbino")
def f():
    """Abbigliamento estivo: spicchio di sole a righe larghe, giallo e bianco, sopra la fascia blu."""
    strada((3.2, 1.3))
    a = [(.90 * math.cos(math.pi * k / 40), -.10 + .66 * math.sin(math.pi * k / 40)) for k in range(41)]
    pannello(a, pittura("giallo", .3, lucido=.3), .022, .010)
    import shapely.geometry as sg
    for y in (.02, .15, .27, .38):
        q = sg.Polygon(a).intersection(sg.box(-1, y, 1, y + .055 - (y - .02) * .04))
        sagomato([list(q.exterior.coords)[:-1]], .0008, pittura("arancio", .3, lucido=.3), .0326, .0001)
    z = pannello(rett(2.80, .52, .26), pittura("azzurro", .3, lucido=.4), .030, .012, y=-.22)
    piatta("Solbino", LECKERLI, 0, -.165, z, 1.60, .30, pittura("bianco", .15))
    piatta("moda donna · uomo", FREDOKA, 0, -.400, z, 1.16, .092, pittura("giallo", .15))


@insegna("maglie_tarry_weijl")
def f():
    """Abbigliamento da ragazze: neon doppio rosa e viola su un pannello a specchietti."""
    strada((3.2, 1.2), sole=.30, cielo=.35, esposizione=-.1, alone=.65, notte=True)
    pannello(rett(2.90, .98, .02), pittura("nero", .1), .012, .010)
    r = random.Random(6)
    ms = [metallo("cromo", q, .1, .1) for q in (.08, .20, .35)] + [liscio(col("viola"), .1, .9, 0), liscio(col("fucsia"), .1, .9, 0)]
    gr = {k: [] for k in range(5)}
    for i in range(36):
        for j in range(12):
            gr[r.choice((0, 0, 1, 1, 2, 3, 4))].append(spostata(rett(.070, .070, .004), -1.40 + .08 * i, -.44 + .08 * j))
    for k, a in gr.items():
        sagomato(a, .008, ms[k], .021, .003)
    z = pannello(rett(2.40, .66, .06), liscio((.020, .014, .024), .2, .8, 0), .014, .030, smusso=.004)
    scritta_neon("Tarry Weijl", PACIFICO, 0, .070, .095, 1.96, (1, .06, .42), .0100)
    scritta_neon("moda donna · uomo", COMFORTAA, 0, -.215, .080, 1.34, (.62, .45, 1), .0050)


@insegna("maglie_thesie")
def f():
    """Abbigliamento: lana intrecciata a righe, coi fili che escono dai lati e il nome tessuto."""
    strada((3.2, 1.2))
    r = random.Random(8)
    cc = ("terracotta", "crema", "ocra", "crema", "petrolio", "crema", "ocra", "crema", "terracotta")
    for k, c in enumerate(cc):
        scatola(2.62, .101, .026, stoffa(c, .10 + .01 * (k % 3), .15), 0, .404 - .101 * k, .010, .009)
    for s in (-1, 1):
        for k in range(28):
            y = -.44 + .0326 * k
            tubo([(s * 1.30, y, .022), (s * 1.38, y + r.uniform(-.010, .010), .024), (s * r.uniform(1.44, 1.50), y + r.uniform(-.022, .022), .018)], .0055, stoffa(cc[min(8, int((.455 - y) / .101))], .10, .1))
    z = pannello(rett(1.80, .50, .02), stoffa("nero", .10, .1), .012, .036, smusso=.005)
    piatta("THESIE", VAST, 0, .040, z, 1.44, .22, stoffa("crema", .10, .1))
    piatta("moda donna · uomo", FREDOKA, 0, -.150, z, 1.10, .092, stoffa("ocra", .10, .1))


@insegna("nardo_largo_antonio_salandra")
def f():
    """Bar di piazza: la lapide della via, marmo con le lettere nere e i quattro chiodi di ottone."""
    strada((3.2, 1.2))
    a = scavata(2.70, .92, .09)
    n = liscio((.03, .03, .032), .5, .1, .1)
    inciso(a, [("LARGO", CINZEL, 0, .260, .62, .125, 700), ("ANTONIO SALANDRA", CINZEL, 0, .035, 2.30, .190, 800), ("caffè · aperitivi", CINZEL, 0, -.225, 1.00, .098, 700)], marmo((.78, .76, .71)), n, 0, 0, .010, .040, .008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            O.borchia(sx * 1.20, sy * .315, .049, .024, metallo("ottone"))


@insegna("nardo_vecchia_trattoria_salandra_bandiera")
def f():
    """Trattoria: la padella di rame appesa per il manico."""
    bandiera_(.9, 1.0)
    ra, buio = metallo("rame", .28, .25, .5), pittura("cacao", .1)
    z = pannello(fusa(spostata(poligono(80, .355), 0, -.13), spostata(rett(.085, .34, .03), 0, .33), tondo=.03), ra, .030, 0, smusso=.008)
    sagomato([spostata(poligono(24, .020), 0, .455)], .0008, buio, z, .0001)
    sagomato([poligono(80, .355), poligono(80, .325)], .022, ra, z - .003, .008, 0, -.13)
    piatta("Vecchia Trattoria", LOBSTER, 0, .015, z, .52, .095, buio)
    piatta("SALANDRA", ALFA, 0, -.130, z, .56, .115, buio)
    piatta("cucina salentina", LOBSTER, 0, -.280, z, .42, .070, buio)


@insegna("nardo_pizzeria_pagliarunga")
def f():
    """Pizzeria: mattoni a vista dell'arco del forno, con la brace accesa dietro alle lettere di ferro."""
    strada((3.2, 1.3), sole=.7, cielo=.75, alone=.40)
    r = random.Random(3)
    mat_ = [vero("sandstone_cracks", .6 + .1 * k, 50 * k, tinge=t, forza=.9, luce=1.1, sporco=.5, fondo=.010) for k, t in enumerate(((.46, .16, .08), (.54, .22, .11), (.38, .12, .07)))]
    for j in range(7):
        for i in range(-6, 7):
            x0, x1 = max(-1.44, i * .27 + (.135 if j % 2 else 0) - .130), min(1.44, i * .27 + (.135 if j % 2 else 0) + .130)
            if x1 - x0 > .04:
                scatola(x1 - x0, .142, .034 + r.uniform(0, .008), r.choice(mat_), (x0 + x1) / 2, -.465 + .150 * j, .004, .006)
    piatta("PIZZERIA", ALFA, 0, .330, .0450, 1.00, .150, pittura("crema", .3), spazio=.08)
    retro("Pagliarunga", LECKERLI, 0, .020, .044, 2.34, .36, metallo("ferro"), acceso((1, .30, .03), 2.4), d=.022, stacco=.030)
    piatta("cucina salentina", ALFA, 0, -.360, .0450, 1.30, .115, pittura("crema", .3))


@insegna("nardo_c_e_pinsa_per_te")
def f():
    """Rosticceria: manifesto dello zio Sam fatto in casa: rosso, crema e giallo."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .05), pittura("rosso", .4, lucido=.4), .014, .014, filo=pittura("crema", .2), dentro=.028, spesso=.012)
    c = pittura("crema", .2)
    piatta("C'È", BOWLBY, -1.02, .150, z, .60, .27, c)
    piatta("PINSA", BOWLBY, .28, .120, z, 1.70, .38, pittura("giallo", .2))
    sagomato([[(-1.20, -.115), (1.20, -.115), (1.20, -.375), (-1.20, -.375)]], .0008, c, z, .0001)
    piatta("PER TE", BOWLBY, -.72, -.245, z + .001, .82, .170, pittura("rosso", .2))
    piatta("pizze · rustici · panzerotti", FREDOKA, .46, -.245, z + .001, 1.34, .105, pittura("nero", .2))


@insegna("nardo_da_robertone")
def f():
    """Trattoria: un cappello da cuoco di lamiera bianca e i baffi sotto al nome."""
    strada((3.2, 1.4))
    n = plastica("nero", .5, .2)
    b = pittura("bianco", .3, lucido=.4)
    a = fusa(*[spostata(poligono(40, r_), x, y) for x, y, r_ in ((-.26, .40, .15), (0, .47, .17), (.26, .40, .15))], spostata(rett(.52, .30), 0, .28), tondo=.02)
    z = pannello(a, b, .026, .010)
    scatola(.54, .080, .010, b, 0, .165, z - .003, .004)
    piatta("da Robertone", LOBSTER, 0, -.110, .0008, 2.50, .36, plastica("carminio"))
    sagomato([curva([(0, -.400), (.16, -.365), (.34, -.395), (.52, -.345), (.40, -.445), (.20, -.470), (0, -.435), (-.20, -.470), (-.40, -.445), (-.52, -.345), (-.34, -.395), (-.16, -.365)], True)], .014, n, .002, .004)
    piatta("ciceri e tria", FREDOKA, -1.36, -.500, .0008, None, .115, n, ancora="s")
    piatta("orecchiette", FREDOKA, 1.36, -.500, .0008, None, .115, n, ancora="d")


@insegna("nardo_parigi")
def f():
    """Bar: la targa blu delle strade di Parigi, col bordo verde bottiglia."""
    strada((3.2, 1.2))
    sm = dict(lucido=.8, ruvido=.12)
    z = pannello(rett(2.70, .92, .03), pittura("bosco", .4, **sm), .012, .014)
    z = pannello(rett(2.54, .76, .01), pittura("blu", .35, **sm), .003, z, smusso=.0006)
    b = pittura("bianco", .25, **sm)
    piatta("caffè · cornetti", LIMELIGHT, 0, .275, z, .98, .088, b)
    piatta("PARIGI", LIMELIGHT, 0, .010, z, 1.90, .33, b, spazio=.05)
    piatta("pasticciotti", LIMELIGHT, 0, -.275, z, .76, .088, b)
    viti(2.60, .82, z - .001, metallo("ferro"), .012)


@insegna("nardo_vittoria_ai_punti")
def f():
    """Bar: il cartellone dell'incontro di pugilato, con le stelle e i due colori d'angolo."""
    strada((3.2, 1.3))
    z = pannello(rotta(2.82, 1.08, .003, .1, 7), pittura("crema", 0, lucido=0, ruvido=.8, sporco=.5), .006, .012, smusso=.001)
    ros, blu, n = sbiadito(col("rosso"), col("crema"), .18), sbiadito(col("blu"), col("crema"), .18), sbiadito(col("nero"), col("crema"), .15)
    sagomato([[(-1.41, -.54), (-1.05, -.54), (-1.25, .54), (-1.41, .54)]], .0008, ros, z, .0001)
    sagomato([[(1.41, -.54), (1.25, -.54), (1.05, .54), (1.41, .54)]], .0008, blu, z, .0001)
    piatta("VITTORIA", ALFA, 0, .230, z, 1.94, .36, n)
    piatta("AI PUNTI", ALFA, 0, -.105, z, 1.30, .22, ros)
    for s in (-1, 1):
        for x in (.80, .95):
            sagomato(stella(s * x, -.105, .055, 5, .42, 90), .0008, blu, z, .0001)
    scatola(2.0, .014, .0008, n, 0, -.265, z, 0)
    piatta("cocktail · stuzzichini", ANTON, 0, -.380, z, 1.40, .130, n)


@insegna("nardo_il_ripiano_del_gusto")
def f():
    """Prodotti tipici: la mensola di legno coi barattoli, e il nome sul bordo."""
    strada((3.2, 1.4))
    leg = vero("oak_veneer_01", 1.4, 90, luce=1.05, sporco=.35)
    scatola(2.90, .40, .040, leg, 0, -.36, .070, .008)
    scatola(2.90, .035, .110, leg, 0, -.15, .0, .005)
    vetro = lambda c: liscio(c, .06, 1., .05)
    tappo = metallo("ottone", .3, .3, .5)
    for k, (w, h_, c, fo) in enumerate(((.24, .34, (.45, .05, .02), "tomato"), (.20, .44, (.30, .32, .04), "olive"), (.28, .28, (.62, .30, .03), "wheat"), (.18, .50, (.10, .16, .03), "olive"), (.26, .36, (.50, .06, .03), "chili-pepper"), (.24, .30, (.66, .46, .10), "garlic"), (.20, .46, (.34, .015, .05), "grapes"), (.27, .34, (.40, .10, .02), "tomato"))):
        x, y0 = -1.24 + .354 * k, -.132
        O.tornito([(w * .48, y0), (w / 2, y0 + .02), (w / 2, y0 + h_ * .72), (w * .36, y0 + h_ * .84), (w * .36, y0 + h_ * .88)], vetro(c), x, 0, .060, "Y", 30)
        O.tornito([(w * .40, y0 + h_ * .86), (w * .40, y0 + h_), (0, y0 + h_ + .004)], tappo, x, 0, .060, "Y", 30)
        sagomato([rett(w * .62, h_ * .36, .008)], .001, pittura("panna", 0, lucido=0), .060 + w * .5 - .004, .0002, x, y0 + h_ * .38)
        figura_(fo, x, y0 + h_ * .38, .060 + w * .5 - .002, min(w * .42, h_ * .26), plastica("cacao"))
    z = .1106
    piatta("Il Ripiano del Gusto", BERK, 0, -.315, z, 2.40, .24, pittura("cacao", .2))
    piatta("prodotti tipici", BERK, 0, -.490, z, .92, .100, pittura("mattone", .2))


@insegna("nardo_il_dodicesimo_tocco")
def f():
    """Trattoria: il quadrante di smalto coi numeri romani, e le due lancette sul dodici."""
    strada((3.2, 1.4))
    n, b = liscio(col("nero"), .3, .5, .1), liscio(col("panna"), .13, .9, .35)
    sagomato([poligono(100, .60), poligono(100, .545)], .050, metallo("ottone", .28, .3, .5), .010, .012, -.86, 0)
    sagomato([poligono(100, .55)], .010, b, .020, .001, -.86, 0)
    for k, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        g = math.radians(90 - 30 * k)
        piatta(t, CINZEL, -.86 + .435 * math.cos(g), .435 * math.sin(g), .0304, None, .100, n if k else plastica("rosso"), peso=900, gradi=-30 * k)
    for l_, w, z in ((.28, .036, .040), (.37, .022, .047)):
        sagomato([[(-w / 2, -.06), (w / 2, -.06), (w * .35, l_ * .8), (0, l_), (-w * .35, l_ * .8)]], .004, n, z, .001, -.86, 0)
    O.borchia(-.86, 0, .052, .028, metallo("ottone"))
    piatta("Il Dodicesimo", PLAYFAIR, .60, .190, .0008, 1.66, .24, plastica("marrone"))
    piatta("Tocco", PLAYFAIR, .60, -.110, .0008, 1.02, .27, plastica("marrone"))
    piatta("cucina di casa", GREAT, .60, -.400, .0008, 1.20, .180, plastica("rosso"), grasso=.004)


@insegna("nardo_randevu")
def f():
    """Bar: cuore al neon rosso e il nome in corsivo bianco su lamiera blu notte."""
    strada((3.2, 1.3), sole=.30, cielo=.34, esposizione=0, alone=.70, notte=True)
    pannello(rett(2.86, 1.02, .14), pittura("notte", .3, lucido=.3), .030, .010)
    cu = curva([(0, -.36), (-.30, -.06), (-.36, .16), (-.20, .32), (0, .20), (.20, .32), (.36, .16), (.30, -.06)], True)
    neon([spostata(cu, -.92, .04) + spostata(cu, -.92, .04)[:1]], (1, .012, .03), .095, .0100, forza=2.8)
    neon([spostata([(x * .74, y * .74) for x, y in cu], -.92, .035) + spostata([(x * .74, y * .74) for x, y in cu], -.92, .035)[:1]], (1, .16, .20), .095, .0060)
    scritta_neon("Randevù", PACIFICO, .46, .090, .095, 1.62, (1, .72, .46), .0100)
    scritta_neon("caffè leccese · rustici", COMFORTAA, .46, -.310, .085, 1.44, (.40, .78, 1), .0050)


@insegna("nardo_gamberinus")
def f():
    """Bar birreria: l'insegna ovale di smalto coi due raggi di malto, rossa e oro."""
    strada((3.2, 1.3))
    oro, ros = pittura("oro", .25, lucido=.7), pittura("rosso", .35, lucido=.7, ruvido=.15)
    z = pannello(fusa(ovale(1.40, .44, esp=.7), spostata(ovale(.52, .30), 0, .32), tondo=.05), ros, .016, .014, filo=oro, dentro=.026, spesso=.014)
    figura_("shrimp", 0, .385, z, .34, oro)
    piatta("Gamberinus", GOTICO, 0, .010, z, 2.10, .37, pittura("panna", .15))
    piatta("caffè in ghiaccio · panini", OSWALD, 0, -.300, z, 1.36, .095, oro, spazio=.05, peso=600)


@insegna("nardo_dei_dottoroni")
def f():
    """Trattoria: il diploma incorniciato, col sigillo di ceralacca e il nastro."""
    strada((3.2, 1.3))
    carta = pittura("panna", 0, lucido=0, ruvido=.8, sporco=.4)
    z = quadro(2.86, 1.14, carta, vero("dark_wood", 1.6, 90, luce=1.0, lucido=.3), largo=.75, filo=metallo("oro", .3, .1, .3))
    n, ros = plastica("cacao", .7, 0), liscio(col("carminio"), .25, .6, .1)
    piatta("dei", GREAT, -1.02, .300, z, None, .14, n, grasso=.002)
    piatta("Dottoroni", GOTICO, -.10, .110, z, 1.90, .33, n)
    piatta("antipasti · primi · dolci", GREAT, -.20, -.200, z, 1.60, .150, n, grasso=.003)
    for g in (-14, 10):
        sagomato([spostata([(-.045, 0), (.045, 0), (.045, -.24), (0, -.20), (-.045, -.24)], 1.02, -.20, g)], .002, stoffa("carminio", .15, .1), z, .0005)
    r = random.Random(3)
    sagomato([[(.125 * (1 + r.uniform(-.06, .06)) * math.cos(2 * math.pi * k / 26), .125 * (1 + r.uniform(-.06, .06)) * math.sin(2 * math.pi * k / 26)) for k in range(26)]], .022, ros, z + .002, .009, 1.02, -.17)
    figura_("chef-toque", 1.02, -.17, z + .0235, .13, liscio(col("bordeaux"), .3, .5, 0), d=.003)


@insegna("nardo_la_cattedra")
def f():
    """Pizzeria: la lavagna di scuola nel telaio di legno, col nome in corsivo da maestra e il gessetto."""
    strada((3.2, 1.3))
    leg, g_ = vero("coated_pine_02", 1.4, 90, luce=1.05), sbiadito((.90, .90, .86), (.035, .085, .060), .12)
    z = quadro(2.86, 1.12, liscio((.030, .075, .052), .75, .05, .6), leg, largo=.8)
    piatta("La Cattedra", DAFOE, -.14, .110, z, 1.96, .42, g_)
    for y in (-.120, -.330):
        scatola(2.40, .004, .0008, sbiadito((.60, .62, .58), (.035, .085, .060), .3), 0, y, z, 0)
    piatta("forno a legna", DAFOE, -.30, -.235, z, 1.30, .180, sbiadito((.98, .80, .30), (.035, .085, .060), .12))
    scatola(1.00, .035, .070, leg, .60, -.520, .02, .004)
    for x, c in ((.40, "bianco"), (.72, "giallo")):
        tubo([(x, -.490, .075), (x + .16, -.490, .075)], .013, pittura(c, 0), morbido=False)


@insegna("casarano_san_lolenzo")
def f():
    """Trattoria: la notte delle stelle cadenti, blu e argento."""
    strada((3.2, 1.3))
    ar = metallo("cromo", .22, .1, .2)
    z = pannello(ovale(1.44, .54, esp=.62), pittura("notte", .3, lucido=.4), .030, orlo=ar, largo=.014, alto=.008)
    for x, y, l_, q in ((-.92, .20, .34, .055), (.10, .345, .40, .040), (.96, .16, .30, .060), (.62, -.32, .30, .036)):
        g = math.radians(28)
        sagomato([[(x, y + q * .3), (x + l_ * math.cos(g), y + l_ * math.sin(g) * .6 + .004), (x + .02, y - q * .2)]], .0008, plastica("celeste"), z, .0001)
        sagomato(stella(x, y, q, 5, .42, 90), .0008, ar, z + .0005, .0001)
    piatta("San Lorenzo", BERK, 0, .000, z + .001, 2.16, .31, pittura("panna", .1))
    piatta("cucina salentina", BERK, -.10, -.290, z, 1.10, .115, pittura("celeste", .1))


@insegna("casarano_il_menestrello")
def f():
    """Braceria: legno scuro inciso e lettere medievali tinte di rosso e di oro."""
    strada((3.2, 1.3))
    leg = vero("dark_wood", 1.7, 0, luce=1.1, lucido=.2)
    a = max(margine([[(-1.44, -.40), (-1.28, -.50), (1.28, -.50), (1.44, -.40), (1.38, 0), (1.44, .40), (1.28, .50), (-1.28, .50), (-1.44, .40), (-1.38, 0)]], 0, .02), key=len)
    inciso(a, [("Il Menestrello", GOTICO, .16, .100, 1.90, .31, None)], leg, liscio(col("rosso"), .5, .2, .2), 0, 0, .010, .050, .010)
    figura_("banjo", -1.12, .04, .0604, .52, pittura("oro", .25), gradi=0)
    piatta("bombette · carne alla brace", GOTICO, .18, -.270, .0604, 1.84, .140, pittura("oro", .25))


@insegna("casarano_taka_off")
def f():
    """Abbigliamento: la freccia gialla e nera degli aeroporti, col pittogramma dell'aereo."""
    strada((3.2, 1.1), alone=.04)
    z = cassonetto_(2.92, .88, col("giallo"), plastica("nero"), 0, 0, forza=.78, tubi_=2)
    n = plastica("nero")
    z2 = pannello(rett(.60, .60, .06), n, .001, z, smusso=.0003, x=-1.06)
    figura_("airplane-departure", -1.06, 0, z2, .46, plastica("giallo"))
    piatta("Decollo", OVERPASS, -.62, .085, z, 1.52, .32, n, ancora="s", grasso=.004)
    piatta("moda donna · uomo", OVERPASS, -.61, -.225, z, 1.24, .118, n, ancora="s")
    sagomato([spostata([(-.13, -.030), (.02, -.030), (.02, -.095), (.15, 0), (.02, .095), (.02, .030), (-.13, .030)], 1.22, .03, 40)], .0008, n, z, .0001)


@insegna("casarano_buio_burger")
def f():
    """Panini: tutto nero, e il nome si legge solo perché è lucido sull'opaco, con un filo di luce rossa."""
    strada((3.2, 1.2), sole=1.0, cielo=1.0, alone=.35)
    z = pannello(rett(2.88, .96, .02), liscio((.020, .019, .021), .75, .05, .1), .030, .014)
    LUCI.append(scatola(2.60, .014, .006, acceso((1, .05, .02), 2.4), 0, -.215, z, .001))
    scritta("BUIO", MONT, -.66, .115, z, 1.12, .33, liscio((.13, .13, .14), .10, 1., 0), d=.016)
    scritta("BURGER", MONT, .62, .115, z, 1.30, .33 * .74, plastica("rosso", .2, .7), d=.016)
    piatta("panini · patatine", MONT, 0, -.350, z, 1.24, .110, plastica("panna"))


@insegna("casarano_costa_poco")
def f():
    """Abbigliamento: tre cartellini del prezzo, storti e di tre colori, uno sull'altro."""
    strada((3.2, 1.3))
    n, b = plastica("nero", .5), plastica("bianco", .5)
    for t, x, y, w, h_, g, c, m, a in (("COSTA", -.55, .200, 1.70, .52, 4, "limone", n, .34), ("POCO", .58, -.06, 1.62, .54, -4, "rosso", b, .36)):
        z = pannello(etichetta(w, h_, .20), pittura(c, .05, lucido=.2, sporco=.15), .010, .012 + .014 * (x > 0), smusso=.002, x=x, y=y, gradi=g)
        sagomato([spostata([(px - w / 2 + .10, py) for px, py in poligono(24, .034)], x, y, g)], .0008, n, z, .0001)
        piatta(t, KNEWAVE, x + .10, y, z, w - .50, a, m, gradi=g)
    z = pannello(rett(1.46, .20, .02), pittura("bianco", .05, lucido=.2), .008, .012, smusso=.002, x=-.46, y=-.40, gradi=2)
    piatta("moda donna · uomo", KNEWAVE, -.46, -.40, z, 1.24, .125, n, gradi=2)


@insegna("casarano_1001_misture")
def f():
    """Bar: arco moresco viola con la stella a otto punte e il nome dorato."""
    strada((3.2, 1.46))
    oro = metallo("oro", .28, .1, .35)
    cupola = curva([(-.62, .02), (-.70, .22), (-.52, .40), (-.22, .50), (0, .66), (.22, .50), (.52, .40), (.70, .22), (.62, .02)], False)
    z = pannello(fusa(spostata(rett(2.80, .62, .03), 0, -.22), cupola[::-1], tondo=.02), pittura("viola", .35, legno=True, lucido=.3), .034, orlo=oro, largo=.016, alto=.008)
    for g in (0, 45):
        sagomato([spostata(rett(.20, .20), 0, .30, g), spostata(rett(.165, .165), 0, .30, g)], .0010, oro, z + .0006 * (g > 0), .0001)
    piatta("1001 Misture", SHRIK, 0, -.130, z, 2.12, .31, oro)
    piatta("caffè · aperitivi", FREDOKA, 0, -.405, z, 1.06, .105, pittura("lilla", .1))


@insegna("casarano_tuist")
def f():
    """Gelateria: la spirale rosa e bianca del cono, in un tondo acceso, e il nome che gira."""
    strada((3.2, 1.3), alone=.06)
    z = luminosa(poligono(100, .54), "bianco", plastica("fucsia"), .11, .85, bordo=.030, x=-.88)
    p = [(-.88 + (.05 + .0098 * k) * math.cos(k * .262), (.05 + .0098 * k) * math.sin(k * .262)) for k in range(46)]
    sagomato(striscia(p, .085), .0010, plastica("rosa"), z, .0002)
    scatolate("Tuist", LECKERLI, .60, .080, 0, 1.60, .46, "fucsia", plastica("bianco"), .070, .85)
    piatta("gelato artigianale", FREDOKA, .60, -.360, .0008, 1.46, .135, plastica("fucsia"))


@insegna("casarano_involution")
def f():
    """Telefonia: da pixel grossi a lettera liscia, al contrario: il nome si sgrana verso destra."""
    strada((3.2, 1.1))
    z = pannello(rett(2.90, .86, .05), liscio(col("ardesia"), .35, .4, .2), .024, .014)
    x = -1.32
    a, m = plastica("bianco"), plastica("limone")
    for k, (l_, w) in enumerate(zip("INVOLUTION", (.12, .29, .28, .30, .23, .29, .26, .12, .30, .29))):
        fo = MONT if k < 4 else AUDIO if k < 7 else PIXEL
        piatta(l_, fo, x + w / 2, .070, z, w - .035, .26 if fo != PIXEL else .25, a if k < 7 else m)
        x += w + .012
    piatta("smartphone · ricariche", MONT, -1.32, -.245, z, 1.44, .110, plastica("limone"), ancora="s")


@insegna("casarano_artigiani_dei_granchi")
def f():
    """Pizzeria: insegna di mestiere, tonda in mezzo e con due bracci, come quella dei maniscalchi."""
    strada((3.2, 1.3))
    ros, c = pittura("mattone", .45, legno=True), pittura("crema", .3)
    z = pannello(fusa(rett(2.88, .56, .03), poligono(80, .54), tondo=.03), pittura("notte", .45, legno=True), .034, filo=pittura("oro", .3), dentro=.028, spesso=.010)
    figura_("crab", 0, .06, z, .62, pittura("arancio", .35))
    piatta("ARTIGIANI", RYE, -.90, .075, z, .92, .150, c)
    piatta("DEI GRANCHI", RYE, .92, .075, z, .94, .130, c)
    piatta("pizza al metro", RYE, -.90, -.140, z, .84, .088, pittura("oro", .2))
    piatta("asporto", RYE, .92, -.140, z, .54, .088, pittura("oro", .2))


@insegna("casarano_local")
def f():
    """Trattoria: il compensato grezzo con lo spillo rosso della mappa al posto della O."""
    strada((3.2, 1.2))
    z = pannello(rett(2.76, .94, .02), vero("coated_pine_02", 2.2, 0, luce=1.4), .024, .014)
    n, ros = plastica("nero", .5), plastica("rosso", .15, .8)
    for l_, x in (("L", -1.02), ("C", .02), ("A", .52), ("L", 1.02)):
        piatta(l_, MONT, x, .055, z, None, .42, n)
    g = [math.radians(-28 + 236 * k / 40) for k in range(41)]
    sagomato([[(-.51 + .205 * math.cos(t), .115 + .205 * math.sin(t)) for t in g] + [(-.51, -.250)], spostata(poligono(40, .085), -.51, .115)[::-1]], .030, ros, z, .010)
    piatta("cucina di casa", MONT, .52, -.310, z, 1.30, .125, n)


@insegna("casarano_eulopa")
def f():
    """Bar: tabella blu con le stelle in cerchio attorno alla tazzina. Aperto dal 1957."""
    strada((3.2, 1.2))
    g_, b = pittura("giallo", .3, lucido=.5), pittura("bianco", .3, lucido=.5)
    z = pannello(rett(2.88, .98, .06), pittura("blu", .45, lucido=.6), .014, .016)
    for k in range(12):
        t = math.radians(30 * k)
        sagomato(stella(-.92 + .36 * math.cos(t), .36 * math.sin(t), .052, 5, .42, 90), .0008, g_, z, .0001)
    figura_("coffee-cup", -.92, 0, z, .38, b)
    piatta("EUROPA", RIGHTEOUS, .48, .100, z, 1.64, .32, b)
    piatta("caffè · aperitivi", RIGHTEOUS, .48, -.240, z, 1.24, .125, g_)


@insegna("tricase_della_sdazione")
def f():
    """Bar: la targa di ghisa della stazione, col bordo rialzato e le lettere fuse."""
    strada((3.2, 1.2))
    v, b = pittura("bosco", .45, lucido=.5), pittura("panna", .3, lucido=.4)
    z = pannello(max(margine([scavata(2.84, .90, .12)], 0, .01), key=len), v, .024, .014, orlo=b, largo=.022, alto=.012, smusso=.005)
    scritta("DELLA STAZIONE", ANTON, 0, .080, z, 2.36, .28, b, d=.008, spazio=.05)
    piatta("caffè · cornetti · pasticciotti", ANTON, 0, -.235, z, 1.70, .120, b, spazio=.04)


@insegna("tricase_il_gerato_da_mimmo")
def f():
    """Gelateria: tre stecchi colorati a destra e il nome rotondo su plexiglas celeste."""
    strada((3.2, 1.3), alone=.05)
    z = luminosa(rett(2.10, .92, .22), "celeste", plastica("bianco"), .11, .82, bordo=.028, tubi_=2, x=-.38)
    b, blu = plastica("bianco"), plastica("blu")
    for g, m, k in ((.026, b, 0), (0, plastica("fucsia"), 1)):
        piatta("Il Gelato", PACIFICO, -.38, .150, z + .001 * k, 1.36, .34, m, grasso=g)
    piatta("DA MIMMU", FREDOKA, -.38, -.150, z, 1.24, .160, blu)
    piatta("gelati · spumoni", FREDOKA, -.38, -.350, z, 1.00, .095, blu)
    leg = vero("coated_pine_02", .8, 0, luce=1.3)
    for x, c, g in ((.86, "fucsia", 8), (1.10, "limone", -3), (1.34, "menta", -13)):
        scatola(.070, .34, .018, leg, x + .40 * math.sin(math.radians(g)), -.36, .030, .006, g)
        pannello(arcata(.235, .50, .115, 24), liscio(col(c), .18, .8, 0), .050, .014, smusso=.018, x=x - .04 * math.sin(math.radians(g)), y=.08, gradi=g)
        for dx in (-.05, .05):
            sagomato([spostata(rett(.022, .36, .011), x + dx - .04 * math.sin(math.radians(g)), .09, g)], .003, liscio(tuple(min(1, q * 1.15) for q in col(c)), .2, .8, 0), .0640, .001)


@insegna("tricase_corlu_1980")
def f():
    """Gioielleria: smalto verde smeraldo sfaccettato attorno alla cornice, e lettere d'oro."""
    strada((3.2, 1.2))
    oro = metallo("oro", .22, .05, .2)
    v = [liscio((.01, .20 + .07 * k, .12 + .04 * k), .08, 1., 0) for k in range(4)]
    a, b_ = smussata(2.84, .94, .22), smussata(2.40, .56, .13)
    for k in range(8):
        i, j = k, (k + 1) % 8
        sagomato([[a[i], a[j], b_[j], b_[i]]], .020, v[(k * 3) % 4], .010, .003)
    z = pannello(smussata(2.41, .57, .13), v[0], .026, .010, smusso=.003)
    piatta("CORLÙ", CINZEL, -.32, .055, z, 1.30, .30, oro, peso=800)
    piatta("1980", CINZEL, .74, .020, z, .52, .150, oro, peso=700)
    piatta("oro · argento", CINZEL, 0, -.190, z, .92, .080, oro, peso=700)


@insegna("tricase_mariaccomciature")
def f():
    """Parrucchiera: onde di capelli di lamiera color rame, e il nome in corsivo sopra."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .03), pittura("cipria", .2, lucido=.4), .020, .012)
    for k in range(7):
        g = [(-1.43 + .0953 * i, -.30 - .030 * k + .085 * math.sin(i * .42 + k * .16) * (1 - k * .05)) for i in range(31)]
        q = [(max(-1.41, min(1.41, x)), max(-.475, y)) for x, y in g]
        sagomato(striscia(q, .016), .0008, pittura("terracotta" if k % 2 else "marrone", .15), z, .0001)
    piatta("Maria", PARISIENNE, -.78, .190, z + .001, .92, .36, pittura("marrone", .1), grasso=.007)
    piatta("ACCONCIATURE", ITALIANA, .50, .165, z + .001, 1.50, .165, pittura("marrone", .1), grasso=.004, spazio=.04)
    piatta("taglio · piega", ITALIANA, .50, -.040, z + .001, .92, .115, pittura("terracotta", .1), grasso=.004)


@insegna("tricase_piante_e_petali_l_orchidea")
def f():
    """Fioraio: targhetta da vivaio, bianca, piantata nel verde di lamiera."""
    strada((3.2, 1.1))
    r = random.Random(5)
    ver = [pittura(c, .3, lucido=.3) for c in ("bosco", "verde", "oliva", "salvia")]
    for k in range(34):
        x = -1.38 + .0836 * k
        y = -.16 + r.uniform(-.06, .06)
        l_ = r.uniform(.34, .58)
        g = r.uniform(-28, 28)
        fo = [(0, 0), (.045, l_ * .35), (.030, l_ * .75), (0, l_), (-.030, l_ * .75), (-.045, l_ * .35)]
        sagomato([spostata(curva(fo, True), x, y, g)], .006, ver[k % 4], .008 + .006 * (k % 3), .002)
    z = pannello(rett(2.84, .56, .04), pittura("bianco", .3, lucido=.4), .018, .034, y=-.20)
    piatta("Piante e Petali", LOBSTER, -.46, -.120, z, 1.62, .23, pittura("bosco", .15))
    piatta("L'Orchidea", GREAT, .88, -.120, z, .92, .23, pittura("fucsia", .15), grasso=.005)
    piatta("fiori · piante", FREDOKA, 0, -.375, z, .92, .110, pittura("bosco", .15))


@insegna("tricase_capbuccini")
def f():
    """Bar: lettere color caffè sul muro con la schiuma bianca che le copre a metà."""
    strada((3.2, 1.2))
    a = lettere(testo="Cappuccini", font=LECKERLI, larg=2.60, alt=.46, tondo=.001)
    sagomato(a, .045, liscio((.24, .10, .045), .30, .5, .1), .006, .006, 0, .080)
    import shapely.geometry as sg
    s_ = None
    for q in a:
        g = sg.Polygon(q).buffer(0)
        s_ = g if s_ is None else s_.symmetric_difference(g)
    xs = [-1.5 + 3.0 * k / 90 for k in range(91)]
    su = sg.Polygon([(x, .030 + .022 * math.sin(9 * x) + .012 * math.sin(23 * x)) for x in xs] + [(1.5, .5), (-1.5, .5)])
    f_ = s_.intersection(su).buffer(-.004).buffer(.004)
    for q in getattr(f_, "geoms", [f_]):
        if q.area > 4e-4:
            sagomato([list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors if sg.Polygon(i).area > 4e-5], .004, liscio(col("panna"), .5, .2, .05), .0505, .0012, 0, .080)
    piatta("caffè · cornetti · pasticciotti", FREDOKA, 0, -.390, .0008, 2.00, .130, plastica("marrone"))


@insegna("tricase_bio_semza")
def f():
    """Alimentari: due cartoni riciclati, uno verde pieno e uno vuoto, col nome a timbro."""
    strada((3.2, 1.1))
    kr, ver = vero("rough_linen", .16, tinge=(.52, .36, .20), forza=.7, luce=1.2), pittura("verde", .1, lucido=.05)
    z = pannello(rotta(1.10, .84, .003, .08, 1), ver, .022, .012, smusso=.002, x=-.88, y=.02)
    piatta("BIO", FREDOKA, -.88, .080, z, .78, .32, plastica("bianco", .7))
    figura_("curled-leaf", -.88, -.225, z, .22, plastica("limone", .7))
    z = pannello(rotta(1.72, .84, .003, .08, 2), kr, .022, .012, smusso=.002, x=.58, y=.02)
    piatta("& SENZA", FREDOKA, .58, .080, z, 1.42, .30, sbiadito(col("bosco"), (.40, .27, .14), .15))
    piatta("alimentari · casa", FREDOKA, .58, -.225, z, 1.16, .115, sbiadito(col("bosco"), (.40, .27, .14), .12))


@insegna("tricase_dorcemente_cake_design")
def f():
    """Torte: un'alzata bianca di profilo che porta il nome, tutto color confetto."""
    strada((3.2, 1.4))
    b, ros = pittura("bianco", .1, lucido=.6), pittura("rosa", .15, lucido=.5)
    z = pannello(rett(2.10, .40, .06), ros, .040, .010, smusso=.012, y=.34)
    for k in range(15):
        x = -.98 + .14 * k
        sagomato([poligono(24, .062)], .020, b, .040, .008, x, .535)
    piatta("Dolcemente", PACIFICO, 0, .330, z, 1.56, .29, plastica("bianco"))
    z = pannello(rett(2.60, .42, .06), pittura("menta", .15, lucido=.5), .050, .010, smusso=.012, y=-.09)
    piatta("CAKE DESIGN", LIMELIGHT, 0, -.070, z, 1.90, .19, plastica("marrone"))
    for k in range(24):
        sagomato([poligono(14, .022)], .014, b, z - .003, .006, -1.22 + .1061 * k, -.255)
    a = [(-1.44, -.32), (1.44, -.32), (1.44, -.38), (.30, -.42), (.22, -.52), (.42, -.60), (-.42, -.60), (-.22, -.52), (-.30, -.42), (-1.44, -.38)]
    z = pannello(max(margine([a], 0, .01), key=len), b, .060, .010, smusso=.012)
    piatta("pasticciotti", FREDOKA, -.90, -.505, .0008, .90, .115, plastica("marrone"))
    piatta("dolci salentini", FREDOKA, .94, -.505, .0008, .98, .115, plastica("marrone"))


@insegna("tricase_pizza_roma_72")
def f():
    """Pizza al taglio: targa stradale di marmo di Roma, coi numeri del rione in rosso."""
    strada((3.2, 1.2))
    n, ros = liscio((.03, .03, .03), .5, .1, .1), liscio(col("carminio"), .5, .1, .1)
    z = pannello(rett(2.76, .96, .01), marmo((.86, .84, .80), (.52, .49, .46)), .028, .010, smusso=.003)
    sagomato([rett(2.62, .82, .004), rett(2.596, .796, .003)], .0008, n, z, .0001)
    piatta("PIZZA ROMA", CINZEL, -.22, .080, z, 1.92, .235, n, peso=800)
    piatta("72", CINZEL, 1.04, .080, z, .40, .260, ros, peso=900)
    piatta("pizze · rustici · panzerotti", CINZEL, 0, -.230, z, 1.72, .105, n, peso=700)


@insegna("tricase_calzetonia")
def f():
    """Calze: cassonetto a righe orizzontali colorate, col nome in una finestra bianca tonda ai capi."""
    strada((3.2, 1.1), alone=.04)
    z = cassonetto_(2.92, .90, col("bianco"), metallo("alluminio"), 0, 0, forza=.80, tubi_=2)
    for k, c in enumerate(("fucsia", "arancio", "limone", "acqua", "viola", "rosa")):
        scatola(2.82, .066, .0008, plastica(c), 0, .335 - .134 * k, z, 0)
    z2 = pannello(rett(2.20, .52, .25), plastica("bianco"), .001, z, smusso=.0003)
    piatta("Calzetonia", TITAN, 0, .055, z2, 1.80, .24, plastica("viola"))
    piatta("moda donna · uomo", FREDOKA, 0, -.160, z2, 1.22, .105, plastica("fucsia"))


@insegna("copertino_duca_of_florence")
def f():
    """Abbigliamento: stemma araldico al centro, feltro verde inglese e passamaneria d'oro."""
    strada((3.2, 1.3))
    oro = metallo("oro", .3, .1, .4)
    z = pannello(rett(2.84, .84, .01), stoffa((.020, .080, .045), .12, .1), .020, .010, smusso=.004, y=-.05)
    for y in (.32, -.42):
        for k in range(47):
            tubo([(-1.40 + .06 * k, y - .012, z), (-1.37 + .06 * k, y + .012, z + .006), (-1.34 + .06 * k, y - .012, z)], .008, oro)
    zz = pannello(scudo(.46, .60), pittura("bordeaux", .2, lucido=.4), .020, z, orlo=oro, largo=.018, alto=.008, y=.18)
    figura_("fleur-de-lys", 0, .19, zz, .26, oro)
    piatta("Duca", BERK, -.84, .020, z + .001, .90, .34, oro)
    piatta("of Florence", BERK, .86, .010, z + .001, 1.04, .25, oro)
    piatta("moda donna · uomo", CINZEL, 0, -.285, z + .001, 1.32, .095, plastica("crema", .7, 0), peso=800)


@insegna("copertino_el_gazar_pub")
def f():
    """Pub: assi e lamiera, col cammello traforato e la luce arancione che passa."""
    strada((3.2, 1.2), sole=.6, cielo=.65, alone=.40)
    LUCI.append(scatola(.86, .80, .004, acceso((1, .42, .06), 1.8), -.98, 0, .012, 0))
    c = [[(px - .98, py) for px, py in a] for a in lettere(figura="camel", larg=.74, tondo=.002)]
    sagomato([spostata(rett(.92, .94, .01), -.98, 0)] + c, .012, metallo("corten"), .040, .001)
    for y in (.32, 0, -.32):
        scatola(1.94, .312, .034, vero("wood_table_worn", 1.6, 90, luce=.95), .48, y, .012, .006)
    piatta("El Gazar", SANCREEK, .48, .130, .0470, 1.60, .42, pittura("crema", .3))
    piatta("PUB", SANCREEK, .05, -.230, .0470, .48, .21, pittura("arancio", .25))
    piatta("birre · panini", SANCREEK, .86, -.230, .0470, .92, .125, pittura("crema", .25))


@insegna("copertino_est_cafe_3")
def f():
    """Bar: il vecchio cartello di Berlino, bianco col bordo nero, e il 3 rosso."""
    strada((3.2, 1.2))
    n, ros = pittura("nero", .4, lucido=.3), pittura("rosso", .4, lucido=.4)
    z = pannello(rett(2.80, 1.00, .02), pittura("panna", .5, lucido=.4, sporco=.5), .012, .018, filo=n, dentro=.024, spesso=.018)
    piatta("EST CAFÈ", STAAT, -.30, .120, z, 1.86, .40, n, spazio=.02)
    z2 = pannello(poligono(60, .30), ros, .001, z, smusso=.0003, x=1.0, y=.07)
    piatta("3", STAAT, 1.0, .07, z2, None, .38, pittura("panna", .3))
    piatta("caffè · cornetti · pasticciotti", STAAT, 0, -.325, z, 2.10, .125, n, spazio=.04)


@insegna("copertino_ovestcafe_tre")
def f():
    """Bar: lo stesso cartello, ma dall'altra parte del muro: nero, col bordo bianco e il 3 a sinistra."""
    strada((3.2, 1.2))
    n, b, g_ = pittura("nero", .5, lucido=.4, sporco=.5), pittura("panna", .4, lucido=.4), pittura("arancio", .4, lucido=.4)
    z = pannello(rett(2.80, 1.00, .02), n, .012, .018, filo=b, dentro=.024, spesso=.018)
    z2 = pannello(poligono(60, .30), g_, .001, z, smusso=.0003, x=-1.0, y=.07)
    piatta("TRE", STAAT, -1.0, .07, z2, .44, .24, pittura("nero", .3))
    piatta("OVESTCAFÉ", STAAT, .30, .120, z, 1.88, .38, b, spazio=.02)
    piatta("colazioni · aperitivi", STAAT, .30, -.325, z, 1.60, .125, g_, spazio=.04)


@insegna("copertino_arco_di_vino")
def f():
    """Ristorante: l'arco di conci di pietra, e sotto la tavola col nome."""
    strada((3.2, 1.5))
    r = random.Random(6)
    pie = [vero("sandstone_cracks", .7 + .1 * k, 40 * k, tinge=t, forza=.75, luce=1.22, sporco=.45, fondo=.010) for k, t in enumerate(((.66, .57, .40), (.60, .52, .37), (.71, .63, .46)))]
    n, R0, R1, cy = 13, 1.55, 1.93, -1.36
    g0, g1 = math.radians(37.5), math.radians(142.5)
    for k in range(n):
        a, b = g0 + (g1 - g0) * (k + .025) / n, g0 + (g1 - g0) * (k + .975) / n
        q = [a + (b - a) * i / 5 for i in range(6)]
        R = R1 + (.05 if k == n // 2 else 0)
        sagomato([[(R0 * math.cos(t), cy + R0 * math.sin(t)) for t in q[::-1]] + [(R * math.cos(t), cy + R * math.sin(t)) for t in q]], .070 + (.02 if k == n // 2 else 0), r.choice(pie), .004, .010)
    figura_("grapes", 0, .385, .0945, .19, metallo("ferro"), d=.006)
    z = pannello(rett(2.04, .46, .02), pittura("bordeaux", .45, legno=True), .034, .010, y=-.42)
    piatta("Arco di Vino", BERK, 0, -.365, z, 1.66, .24, pittura("crema", .25))
    piatta("cucina salentina", BERK, 0, -.575, z, .96, .090, pittura("ocra", .2))


@insegna("copertino_vecchia_fattoria")
def f():
    """Salumeria: assi da fienile bianche e rosse, con la croce delle porte ai lati."""
    strada((3.2, 1.3))
    ros, b = pittura("mattone", .6, legno=True, sporco=.5), pittura("panna", .5, legno=True)
    for k in range(6):
        scatola(2.84, .172, .026, ros, 0, .440 - .176 * k, .010, .004)
    for y in (.50, -.50):
        scatola(2.90, .060, .020, b, 0, y, .034, .004)
    for s in (-1, 1):
        for x in (.78, 1.42):
            scatola(.060, 1.0, .020, b, s * x, 0, .034, .004)
        for g in (57, -57):
            scatola(1.10, .050, .016, b, s * 1.10, 0, .034, .004, g)
    piatta("Vecchia", RYE, 0, .245, .0380, 1.14, .24, pittura("crema", .3))
    piatta("Fattoria", RYE, 0, -.055, .0380, 1.26, .24, pittura("crema", .3))
    piatta("salumi · formaggi", RYE, 0, -.270, .0380, 1.30, .098, pittura("ocra", .2))
    piatta("pane", RYE, 0, -.400, .0380, .36, .090, pittura("ocra", .2))


@insegna("copertino_ferscolor")
def f():
    """Ferramenta: cassonetto giallo con la striscia dei campioni di vernice."""
    strada((3.2, 1.2), alone=.04)
    z = cassonetto_(2.94, 1.00, col("limone"), metallo("alluminio"), 0, 0, forza=.80, tubi_=3)
    for k, c in enumerate(("rosso", "arancio", "giallo", "verde", "acqua", "azzurro", "blu", "viola", "fucsia", "marrone", "grigio", "nero")):
        scatola(.2318, .22, .0008, plastica(c), -1.275 + .2318 * k, -.325, z, 0)
    piatta("FERSCOLOR", RACING, 0, .235, z, 2.50, .30, plastica("rosso"))
    piatta("ferramenta · casalinghi", RACING, 0, -.080, z, 1.90, .140, plastica("nero"))


@insegna("copertino_savana_store")
def f():
    """Abbigliamento: il tramonto a fasce, dal giallo al bruno, con l'elefante e il nome a stampino."""
    strada((3.2, 1.2))
    z = pannello(rett(2.84, 1.00, .03), pittura("giallo", .2, legno=True), .030)
    for y0, y1, c in ((.10, .28, "arancio"), (-.10, .10, "terracotta"), (-.29, -.10, "mattone"), (-.50, -.29, "cacao")):
        scatola(2.80, y1 - y0, .0008, pittura(c, .2, legno=True), 0, (y0 + y1) / 2 + (.01 if y0 == -.50 else 0), z, 0)
    sagomato([poligono(60, .20)], .0008, pittura("panna", .15, legno=True), z + .001, .0001, .98, .19)
    figura_("elephant", .98, -.080, z + .002, .72, pittura("nero", .2))
    piatta("Savana", KNEWAVE, -.52, .140, z + .002, 1.46, .37, pittura("panna", .2))
    piatta("STORE", KNEWAVE, -.30, -.165, z + .002, .86, .180, pittura("panna", .2), spazio=.10)
    piatta("abiti · maglie · jeans", KNEWAVE, -.50, -.390, z + .002, 1.38, .120, pittura("giallo", .2))


@insegna("copertino_del_popolino")
def f():
    """Bar: il manifesto politico, rosso, coi raggi e la tazzina alzata."""
    strada((3.2, 1.3))
    z = pannello(rotta(2.82, 1.08, .003, .1, 11), pittura("rosso", 0, lucido=.05, ruvido=.75, sporco=.4), .006, .012, smusso=.001)
    c, n = sbiadito(col("crema"), col("rosso"), .18), sbiadito(col("nero"), col("rosso"), .15)
    for k in range(9):
        g0, g1 = math.radians(18 * k + 3), math.radians(18 * k + 11)
        cx, cy = -.90, -.20
        t = lambda g: min((1.40 + (cx if math.cos(g) < 0 else -cx)) / max(.001, abs(math.cos(g))) if math.cos(g) < 0 else .95, .72 / max(.001, abs(math.sin(g))), .95)
        sagomato([[(cx + .30 * math.cos(g0), cy + .30 * math.sin(g0)), (cx + min(t(g0), .505 if math.cos(g0) < -.6 else 9) * math.cos(g0), cy + t(g0) * math.sin(g0)), (cx + min(t(g1), .505 if math.cos(g1) < -.6 else 9) * math.cos(g1), cy + t(g1) * math.sin(g1)), (cx + .30 * math.cos(g1), cy + .30 * math.sin(g1))]], .0008, c, z, .0001)
    figura_("coffee-cup", -.90, -.20, z + .001, .50, n)
    piatta("DEL", ANTON, .02, .330, z + .001, None, .190, c, ancora="s")
    piatta("POPOLINO", ANTON, .02, .020, z + .001, 1.32, .33, c, ancora="s")
    sagomato([[(.02, -.225), (1.34, -.225), (1.34, -.425), (.02, -.425)]], .0008, n, z, .0001)
    piatta("colazioni · aperitivi", ANTON, .68, -.325, z + .001, 1.20, .120, c)


@insegna("copertino_glem")
def f():
    """Parrucchiera: lettere scatolate viola che vanno e vengono di altezza, con la scintilla."""
    strada((3.2, 1.2), alone=.07)
    for l_, x, h_ in (("g", -.98, .44), ("l", -.42, .52), ("e", .10, .36), ("m", .84, .36)):
        scatolate(l_, MONT, x, .100 + (-.10 if l_ == "g" else .055 if l_ == "l" else -.020), 0, None, h_, "fucsia", plastica("notte"), .075, .9)
    for x, y, q in ((1.36, .38, .095), (1.20, .50, .045)):
        LUCI.append(sagomato(stella(x, y, q, 4, .28, 90), .020, luce("limone", 1.1), .004, .002))
    piatta("taglio · piega", MONT, 0, -.430, .0008, 1.40, .140, plastica("notte"))


@insegna("copertino_piazza_italica")
def f():
    """Abbigliamento: bianco con tre righe sottili, verde bianca e rossa, su un bordo solo."""
    strada((3.2, 1.1), alone=.04)
    z = luminosa(rett(2.88, .80, .02), "bianco", plastica("blu"), .10, .84, bordo=.018, tubi_=2)
    for k, c in enumerate(("verde", "panna", "rosso")):
        scatola(.075, .80, .0008, plastica(c), -1.40 + .075 * k, 0, z, 0)
    piatta("PIAZZA", ITALIANA, -1.06, .100, z, 1.02, .22, plastica("blu"), ancora="s", grasso=.006)
    piatta("ITALICA", ITALIANA, .12, .100, z, 1.16, .22, plastica("blu"), ancora="s", grasso=.006)
    piatta("moda donna · uomo", ITALIANA, -1.05, -.215, z, 1.22, .110, plastica("rosso"), ancora="s", grasso=.004)


@insegna("copertino_uvs_kids")
def f():
    """Bambini: le tre lettere sottili di sempre, ma ognuna su una lastra colorata, e «kids» a pastello."""
    strada((3.2, 1.1))
    for k, (l_, c) in enumerate(zip("UVS", ("azzurro", "giallo", "rosso"))):
        x = -1.14 + .60 * k
        z = pannello(rett(.56, .74, .05), liscio(col(c), .15, .8, .1), .022, .012, smusso=.005, x=x, y=.06)
        piatta(l_, MARCELLUS, x, .060, z, None, .38, plastica("bianco"), grasso=.005)
    for l_, x, y, c, g in (("K", .62, .10, "verde", -8), ("i", .86, .04, "rosso", 6), ("d", 1.06, .11, "azzurro", -5), ("s", 1.32, .04, "arancio", 9)):
        piatta(l_, KNEWAVE, x, y, .0008, None, .40 if l_ in "Kd" else .33, plastica(c, .6), gradi=g)
    piatta("moda donna · uomo", MARCELLUS, 0, -.445, .0008, 1.66, .120, plastica("nero"), grasso=.003)


@insegna("copertino_biancaneve")
def f():
    """Cosmesi: lo specchio della regina, ovale, con la cornice d'oro lavorata."""
    strada((3.2, 1.3))
    oro = metallo("oro", .28, .2, .5)
    sagomato([ovale(1.42, .57, esp=.92), ovale(1.22, .42, esp=.92)], .050, oro, .010, .018)
    for k in range(40):
        t = 2 * math.pi * k / 40
        O.borchia(1.32 * math.copysign(abs(math.cos(t)) ** .92, math.cos(t)), .495 * math.copysign(abs(math.sin(t)) ** .92, math.sin(t)), .058, .026 if k % 2 else .017, oro)
    z = pannello(ovale(1.23, .43, esp=.92), liscio((.62, .72, .76), .06, 1., .1), .020, .010, smusso=.002)
    piatta("Biancaneve", PARISIENNE, 0, .070, z, 1.76, .33, plastica("carminio"), grasso=.007)
    piatta("cosmesi · profumi", MARCELLUS, 0, -.210, z, .98, .092, plastica("nero"), grasso=.003)


@insegna("copertino_mister_amburgo")
def f():
    """Panini: insegna rotonda e fascia, come le tavole calde degli anni Settanta."""
    strada((3.2, 1.3), alone=.05)
    z = luminosa(rett(2.60, .50, .08), "rosso", metallo("alluminio"), .09, .75, bordo=.024, tubi_=2, x=.14, y=-.06)
    piatta("MISTER AMBURGO", PAYTONE, .44, -.050, z, 1.82, .19, plastica("bianco"))
    z = luminosa(poligono(90, .50), "giallo", metallo("alluminio"), .135, .85, bordo=.028, x=-.92, y=.02)
    figura_("hamburger", -.92, .03, z, .66, plastica("marrone"))
    piatta("panini · patatine", PAYTONE, .44, -.460, .0008, 1.36, .135, plastica("rosso"))


@insegna("copertino_zerodiciassette")
def f():
    """Bambini: il righello dell'altezza, coi numeri da zero a diciassette."""
    strada((3.2, 1.1))
    z = pannello(rett(2.88, .84, .01), pittura("limone", .2, legno=True), .024)
    n = plastica("nero", .6)
    for k in range(18):
        x = -1.33 + .1565 * k
        scatola(.008, .16 if k in (0, 17) else .10 if k % 5 else .13, .0008, plastica("rosso", .6) if k in (0, 17) else n, x, .34 - (.0 if k in (0, 17) else .02), z, 0)
        piatta(str(k), OSWALD, x, .205, z, None, .070, plastica("rosso", .6) if k in (0, 17) else n, peso=600)
    piatta("zerodiciassette", FREDOKA, 0, -.055, z, 2.50, .25, plastica("azzurro", .5))
    piatta("moda donna · uomo", FREDOKA, 0, -.310, z, 1.40, .115, n)


@insegna("aradeo_arcivescovo")
def f():
    """Forno: la scritta dipinta sull'intonaco viola, coi margini mangiati dal tempo."""
    strada((3.2, 1.3))
    z = pannello(rotta(2.88, 1.06, .022, .07, 3), vero("plastered_wall", 1.6, tinge=(.34, .10, .22), forza=.9, luce=1.2, sporco=.5, fondo=.008), .010, .002, smusso=.003)
    c, g_ = sbiadito(col("crema"), (.34, .12, .22), .28), sbiadito(col("oro"), (.34, .12, .22), .25)
    sagomato([rett(2.62, .82, .03), rett(2.585, .785, .02)], .0008, g_, z, .0001)
    figura_("pope-crown", -1.06, .02, z, .42, g_)
    piatta("ARCIVESCOVO", CINZEL, .22, .100, z, 1.98, .235, c, peso=900)
    piatta("pane · friselle · pizzi", CINZEL, .22, -.190, z, 1.54, .115, g_, peso=800)


@insegna("aradeo_lungimirante")
def f():
    """Ottico: due bracci di ottone e in mezzo la lastra curva; il nome cresce da sinistra a destra."""
    strada((3.2, 1.2))
    n, o_ = plastica("nero", .3, .5), metallo("ottone", .25, .2, .4)
    a = [(-1.44, -.13), (1.44, -.46), (1.44, .46), (-1.44, .13)]
    z = pannello(max(margine([a], 0, .03), key=len), pittura("panna", .2, lucido=.3), .024, .012, orlo=o_, largo=.018, alto=.010)
    ww, x = [.105 * 1.095 ** k for k in range(12)], -1.33
    tot = sum(ww)
    for l_, w in zip("LUNGIMIRANTE", ww):
        w = w * 2.62 / tot * (.55 if l_ == "I" else 1.075)
        h_ = .13 + .145 * (x + 1.33) / 2.6
        piatta(l_, MONT, x + w / 2, .03 + .035 * (x + 1.33) / 2.6, z, w * .82, h_ * 1.25, n)
        x += w
    piatta("occhiali · lenti", MONT, 1.30, -.265, z, 1.00, .110, plastica("rosso"), ancora="d")


@insegna("aradeo_santa_pazienza")
def f():
    """Bar: lampada votiva: cuore dorato coi raggi su velluto bordeaux, dentro una nicchia bianca."""
    strada((3.2, 1.4))
    oro = metallo("oro", .28, .15, .4)
    z = pannello(arcata(2.80, .72, .28), pittura("bianco", .35, lucido=.2), .040, y=-.12)
    z = pannello(arcata(2.60, .60, .22), stoffa("bordeaux", .20, .15), .006, z - .001, y=-.12, smusso=.002)
    for k in range(20):
        g = 2 * math.pi * k / 20
        r0, r1 = .14, .23 if k % 2 else .185
        sagomato(striscia([(r0 * math.cos(g), .245 + r0 * math.sin(g)), ((r0 + r1) / 2 * math.cos(g), .245 + (r0 + r1) / 2 * math.sin(g)), (r1 * math.cos(g), .245 + r1 * math.sin(g))], .012), .004, oro, z, .001)
    figura_("hearts", 0, .245, z, .23, oro, d=.016)
    piatta("Santa Pazienza", GOTICO, 0, -.120, z + .001, 2.20, .30, oro)
    piatta("cocktail · aperitivi", GOTICO, 0, -.350, z + .001, 1.10, .120, plastica("panna", .6, .1))


@insegna("aradeo_fumu_persu")
def f():
    """Tabacchi: legno di radica, e le lettere che si sbiadiscono una dopo l'altra."""
    strada((3.2, 1.2))
    leg = vero("lacquered_cherry_wood", 1.0, 0, luce=.75, lucido=.5)
    z = pannello(rett(2.84, .90, .30), leg, .050, .010, smusso=.016)
    base = (.16, .060, .025)
    x = -1.13
    for k, l_ in enumerate("FUMU PERSU"):
        if l_ == " ":
            x += .12
            continue
        w = .29 if l_ == "M" else .235
        piatta(l_, OSWALD, x + w / 2, .060, z, w - .03, .30, sbiadito(col("crema"), base, .04 + .085 * k), peso=700)
        x += w
    piatta("sali e tabacchi", PLAYFAIR, 0, -.250, z, 1.10, .120, pittura("oro", .1))


@insegna("aradeo_l_immaginario")
def f():
    """Profumeria: due strati di plexiglas colorati sfalsati, come una stampa fuori registro."""
    strada((3.2, 1.2))
    for dx, dy, c, z in ((-.045, .035, (.10, .65, .80), .012), (.045, -.035, (.92, .12, .45), .024)):
        sagomato([spostata(rett(2.66, .80, .40), dx, dy + .02)], .008, plexi(c, .72), z, .003)
    z = pannello(rett(2.52, .66, .33), plastica("panna"), .010, .036, smusso=.003, y=.02)
    for dx, dy, c, k in ((-.012, .010, "acqua", 0), (.012, -.010, "fucsia", 1), (0, 0, "notte", 2)):
        piatta("l'Immaginario", DAFOE, dx, .070 + dy, z + .0009 * k, 1.96, .34, plastica(c))
    piatta("cosmesi · profumi", POPPINS, 0, -.195, z, 1.00, .095, plastica("notte"))


@insegna("aradeo_micio_s")
def f():
    """Cosmetici: due orecchie a punta sull'insegna e i baffi ai lati del nome."""
    strada((3.2, 1.3))
    n = pittura("nero", .15, lucido=.5)
    corpo = fusa(ovale(1.36, .42, esp=.75), [(-.98, .10), (-.42, .30), (-.86, .72)][::1], [(.42, .30), (.98, .10), (.86, .72)][::1], tondo=.03)
    z = pannello(spostata(corpo, 0, -.10), n, .034)
    for s in (-1, 1):
        sagomato([[(s * .84, .24), (s * .58, .28), (s * .80, .47)][::s]], .0008, pittura("rosa", .1), z, .0001)
        for dy, g in ((.05, 8), (-.05, 0), (-.15, -8)):
            tubo([(s * 1.02, -.10 + dy * .6, z + .004), (s * 1.22, -.10 + dy + .02 * g / 8, z + .006), (s * 1.48, -.10 + dy * 2.0, z + .004)], .0055, plastica("bianco"))
    piatta("Micio's", LECKERLI, 0, -.050, z, 1.50, .36, plastica("rosa"))
    piatta("cosmesi · profumi", FREDOKA, 0, -.345, z, .98, .098, plastica("panna"))


@insegna("aradeo_fisc_market")
def f():
    """Pescheria: tre insegne sovrapposte come le scaglie, dal blu al celeste, e il pesce bianco."""
    strada((3.2, 1.2))
    for j in range(5):
        c = ("blu", "azzurro", "acqua", "celeste", "menta")[j]
        for i in range(15):
            x = -1.33 + .19 * i + (.095 if j % 2 else 0)
            if x < 1.36:
                sagomato([[(x + .098 * math.cos(t), .36 - .185 * j + .115 * math.sin(t)) for t in (math.pi + math.pi * k / 14 for k in range(15))] + [(x + .098, .46 - .185 * j), (x - .098, .46 - .185 * j)]], .008, pittura(c, .3, lucido=.6), .034 - .006 * j, .003)
    z = pannello(rett(2.50, .54, .06), pittura("bianco", .3, lucido=.5), .016, .044, y=-.02)
    piatta("FISC", RACING, -.80, .040, z, .74, .27, pittura("rosso", .15))
    piatta("MARKET", RACING, .30, .040, z, 1.24, .27, pittura("blu", .15))
    piatta("pesce fresco", RACING, 0, -.200, z, .96, .105, pittura("azzurro", .15))


@insegna("galatone_meglio_fiori")
def f():
    """Fioraio: la persiana verde salvia col cartello bianco appeso, e i fiori di lamiera negli angoli."""
    strada((3.2, 1.3))
    persiana(2.86, 1.06, pittura("salvia", .5, legno=True), 0, 0, .008, .066, .075)
    z = pannello(ovale(1.02, .36, esp=.8), pittura("panna", .3, lucido=.3), .016, .062)
    piatta("Meglio Fiori", GREAT, 0, .060, z, 1.66, .30, pittura("carminio", .15), grasso=.006)
    piatta("fiori · piante", PLAYFAIR, 0, -.195, z, .84, .105, pittura("bosco", .15))
    for x, y, q, c in ((-1.14, -.28, .34, "rosso"), (-.92, -.42, .22, "panna"), (1.14, .28, .34, "rosso"), (.92, .42, .22, "panna")):
        figura_("rose", x, y, .062, q, pittura(c, .25, lucido=.4), d=.014)


@insegna("galatone_sogni_d_ottone")
def f():
    """Materassi: trapunta capitonné color panna coi bottoni, e il nome in ottone vero."""
    strada((3.2, 1.3))
    o_, st = metallo("ottone", .2, .1, .25), vero("rough_linen", .20, tinge=(.72, .66, .56), forza=.95, luce=1.3, sporco=.15)
    scatola(2.88, 1.06, .020, st, 0, 0, .008, .006)
    r_ = .18
    for i in range(-8, 9):
        for j in range(-3, 4):
            if (i + j) % 2 == 0:
                x, y = i * r_, j * r_
                p = [(max(-1.43, min(1.43, px)), max(-.52, min(.52, py))) for px, py in ((x - r_, y), (x, y - r_), (x + r_, y), (x, y + r_))]
                if max(q[0] for q in p) - min(q[0] for q in p) > .1 and max(q[1] for q in p) - min(q[1] for q in p) > .1:
                    sagomato([max(margine([p], -.006, .012), key=len)], .040, st, .012, .019)
            elif abs(i) < 8 and abs(j) < 3:
                O.borchia(i * r_, j * r_, .026, .014, o_)
    scatola(2.30, .50, .010, vero("dark_wood", 1.4, 90), 0, 0, .052, .003)
    scritta("Sogni d'Ottone", BERK, 0, .055, .062, 2.02, .25, o_, d=.012)
    piatta("materassi · divani", BERK, 0, -.170, .0625, 1.06, .105, o_)


@insegna("galatone_la_brugola")
def f():
    """Ferramenta: lamiera rossa, e la testa della vite grande con l'esagono dentro."""
    strada((3.2, 1.2))
    ac = metallo("acciaio", .28, .2, .4)
    z = pannello(rett(2.86, .72, .02), pittura("rosso", .45, lucido=.4), .014, .014)
    O.tornito([(.41, 0), (.43, .012), (.43, .070), (.40, .092), (.275, .092)], ac, -1.00, 0, .020, "Z", 80)
    sagomato([poligono(60, .276), poligono(6, .200, 30)], .012, ac, .100, .003, -1.00, 0)
    sagomato([poligono(60, .27)], .004, liscio((.06, .06, .065), .5, .3), .040, .001, -1.00, 0)
    c = pittura("bianco", .3)
    piatta("La Brugola", OLEO, .40, .080, z, 1.72, .29, c)
    piatta("ferramenta · casalinghi", OSWALD, .40, -.195, z, 1.44, .115, pittura("giallo", .25), spazio=.04, peso=600)


@insegna("galatone_doremi")
def f():
    """Parrucchiera: tasti bianchi e neri lungo tutta l'insegna, e il nome sul coperchio del pianoforte."""
    strada((3.2, 1.2))
    n, b = liscio((.012, .011, .012), .06, 1., .1), liscio(col("panna"), .15, .8, .2)
    z = pannello(rett(2.90, .56, .02), n, .060, .010, smusso=.006, y=.24)
    piatta("Doremì", YESTER, -.40, .240, z, 1.50, .40, metallo("oro", .22, .05, .2))
    piatta("taglio · piega", YESTER, .92, .160, z, .86, .165, metallo("oro", .22, .05, .2))
    w = 2.86 / 21
    for k in range(21):
        scatola(w - .006, .44, .034, b, -1.43 + w * (k + .5), -.27, .010, .005)
    for k in range(20):
        if k % 7 in (0, 1, 3, 4, 5):
            scatola(w * .56, .27, .024, n, -1.43 + w * (k + 1), -.180, .042, .006)


@insegna("galatone_min_design")
def f():
    """Arredamento: tre rettangoli di legno, colore e vuoto, alla maniera moderna, e «min» piccolo piccolo."""
    strada((3.2, 1.1))
    for x, y, w, h_, m, d in ((-1.06, .10, .74, .56, vero("smoked_walnut_veneer", 1.2, 0, luce=1.2), .040), (.10, .23, 1.50, .30, pittura("ocra", .1, lucido=.1), .022), (.10, -.10, 1.50, .28, pittura("panna", .1, lucido=.1), .030), (1.16, .10, .54, .62, pittura("mattone", .1, lucido=.1), .034)):
        z = pannello(rett(w, h_, .003), m, d, .010, smusso=.0015, x=x, y=y)
        if abs(x + 1.06) < .01:
            piatta("min", MONT, x, y - .01, z, .54, None, plastica("panna"))
        elif y > .2:
            piatta("DESIGN", MONT, x, y, z, 1.26, .165, plastica("nero"), spazio=.12)
        elif x < .2:
            piatta("mobili · arredo", MONT, x, y, z, 1.10, .110, plastica("nero"))


@insegna("galatone_nicolino")
def f():
    """Ottico: la forma di una montatura da sole dorata, col nome steso sulle due lenti."""
    strada((3.2, 1.2))
    oro = metallo("oro", .2, .1, .25)
    le = curva([(-1.38, .30), (-.70, .36), (-.14, .28), (-.16, -.08), (-.48, -.40), (-.98, -.40), (-1.32, -.12)], True)
    for s in (-1, 1):
        a = [(s * x, y) for x, y in le][::s]
        sagomato([a], .014, liscio((.10, .045, .015), .05, 1., 0), .024, .006, 0, .04)
        tubo([(x, y + .04, .034) for x, y in a[::2]], .017, oro, True, False)
    tubo([(-.17, .24, .034), (0, .30, .046), (.17, .24, .034)], .013, oro)
    tubo([(-.40, .385, .036), (0, .400, .044), (.40, .385, .036)], .010, oro)
    piatta("Nico", LOBSTER, -.76, .090, .0388, .84, .30, oro)
    piatta("lino", LOBSTER, .74, .090, .0388, .72, .30, oro)
    piatta("da vista", FREDOKA, -.74, -.190, .0388, .50, .090, plastica("panna"))
    piatta("da sole", FREDOKA, .74, -.190, .0388, .46, .090, plastica("panna"))
    piatta("occhiali", FREDOKA, 0, -.495, .0008, .72, .120, plastica("marrone"))


@insegna("galatone_classe_83")
def f():
    """Parrucchieri anni Ottanta: triangoli, zigzag e puntini su bianco, e il nome in tre colori."""
    strada((3.2, 1.2))
    z = pannello(rett(2.88, 1.00, .02), pittura("bianco", .15, lucido=.5), .016, .016)
    n = plastica("nero")
    r = random.Random(83)
    for k in range(22):
        x, y = -1.38 + .062 * (k % 11), -.44 + .062 * (k // 11)
        sagomato([poligono(12, .014)], .0008, n, z, .0001, x, y)
    sagomato([[(-1.38, .12), (-1.02, .12), (-1.20, .43)]], .0008, plastica("fucsia"), z, .0001)
    sagomato([[(1.38, -.44), (.98, -.44), (1.38, -.04)]], .0008, plastica("acqua"), z, .0001)
    sagomato(striscia([(.72 + .09 * k, .40 - (.07 if k % 2 else 0)) for k in range(8)], .022), .0008, plastica("giallo"), z, .0001)
    sagomato([poligono(40, .115), poligono(40, .080)], .0008, plastica("arancio"), z, .0001, -1.22, -.12)
    piatta("Classe", DAFOE, -.36, .070, z + .001, 1.20, .42, plastica("viola"))
    piatta("83", INLINE, .74, .040, z + .001, .66, .37, plastica("fucsia"))
    piatta("taglio · piega", AUDIO, .06, -.330, z + .001, 1.20, .125, n)


@insegna("galatone_the_barber_s_pollo")
def f():
    """Barbiere: le strisce del palo in diagonale ai lati, e il galletto in mezzo ai nomi."""
    strada((3.2, 1.2))
    import shapely.geometry as sg
    z = pannello(rett(2.88, .98, .04), pittura("panna", .4, lucido=.3), .016, .014)
    for s in (-1, 1):
        cassa = sg.box(-1.41 if s < 0 else 1.17, -.46, -1.17 if s < 0 else 1.41, .46)
        for k in range(-3, 9):
            q = sg.Polygon([(s * 1.29 - .2, -.70 + .20 * k), (s * 1.29 + .2, -.46 + .20 * k), (s * 1.29 + .2, -.38 + .20 * k), (s * 1.29 - .2, -.62 + .20 * k)]).intersection(cassa)
            if q.area > .001:
                sagomato([list(q.exterior.coords)[:-1]], .0008, pittura("rosso" if k % 2 else "blu", .35, lucido=.3), z, .0001)
    n, ros = pittura("nero", .3), pittura("rosso", .3)
    piatta("the Barber's", OLEO, 0, .275, z, 1.24, .22, n)
    piatta("POLLO", ALFA, -.26, -.030, z, 1.24, .29, ros)
    figura_("rooster", .76, .000, z, .50, n)
    piatta("barba · capelli", OSWALD, -.10, -.320, z, 1.10, .125, n, spazio=.05, peso=600)


@insegna("cutrofiano_scimmia_food")
def f():
    """Panini: la scimmia in un tondo giallo che morde il bordo della fascia di lamiera verde."""
    strada((3.2, 1.2))
    g_, v = pittura("giallo", .4, lucido=.4), pittura("bosco", .5, lucido=.4)
    z = pannello(rett(2.30, .70, .03), v, .014, .014, filo=g_, dentro=.024, spesso=.010, x=.28)
    piatta("SCIMMIA", BANGERS, .48, .100, z, 1.50, .29, g_)
    piatta("FOOD", BANGERS, .06, -.185, z, .62, .185, pittura("panna", .3))
    piatta("panini · birre", FREDOKA, .86, -.190, z, .84, .110, pittura("panna", .3))
    z = pannello(poligono(80, .46), g_, .016, .030, x=-.94)
    figura_("monkey", -.94, 0, z, .66, pittura("cacao", .3))


@insegna("cutrofiano_il_cardo")
def f():
    """Erboristeria: ceramica verde e bianca di Cutrofiano, una targa ovale col bordo a pennellate."""
    strada((3.2, 1.2))
    b, ver, vi = liscio(col("panna"), .13, .9, .3), liscio(col("oliva"), .15, .8, .1), liscio(col("viola"), .15, .8, .1)
    z = pannello(rett(2.72, .92, .36), b, .034, .010, smusso=.012)
    for p in list(perle([(lambda q: q + q[:1])(max(margine([rett(2.72, .92, .36)], -.055, .01), key=len))], .100)):
        sagomato([spostata(ovale(.042, .015), p[0], p[1], p[2] + 35)], .0008, ver, z, .0001)
    figura_("dandelion-flower", -.98, .01, z, .42, vi)
    piatta("Il Cardo", GREAT, .22, .100, z, 1.42, .38, vi, grasso=.007)
    piatta("tisane · erbe · miele", PLAYFAIR, .24, -.205, z, 1.32, .115, ver)


@insegna("cutrofiano_doretta_1906")
def f():
    """Cappelli: la scatola tonda da modista, a righe rosa e panna, e il nome sulla fascetta."""
    strada((3.2, 1.3))
    z = pannello(ovale(1.40, .56, esp=.78), pittura("panna", .25, lucido=.2), .030)
    import shapely.geometry as sg
    ov = sg.Polygon(ovale(1.385, .545, esp=.78))
    for k in range(12):
        x = -1.32 + .24 * k
        q = ov.intersection(sg.box(x - .06, -1, x + .06, 1))
        if q.area > .002:
            sagomato([list(q.exterior.coords)[:-1]], .0008, pittura("rosa", .25, lucido=.2), z, .0001)
    z = pannello(cartiglio(2.24, .62), pittura("panna", .15, lucido=.2), .012, z, orlo=metallo("oro", .3, .1, .3), largo=.012, alto=.006)
    n = pittura("cacao", .1)
    piatta("Doretta", PARISIENNE, -.30, .050, z, 1.22, .36, n, grasso=.007)
    piatta("1906", MARCELLUS, .72, .030, z, .44, .150, n, grasso=.003)
    piatta("coppole · cappelli", MARCELLUS, 0, -.210, z, 1.06, .092, n, grasso=.003)


@insegna("cutrofiano_la_cinquina")
def f():
    """Tabacchi: cinque palline del lotto in fila, bianche col bordo colorato, e il nome sotto."""
    strada((3.2, 1.3))
    b, n = liscio(col("bianco"), .10, 1., .1), plastica("nero")
    for k, (t, c) in enumerate((("5", "rosso"), ("22", "azzurro"), ("47", "verde"), ("71", "arancio"), ("90", "viola"))):
        x = -1.08 + .54 * k
        O.tornito([(.215, 0), (.225, .03), (.205, .09), (.14, .135), (0, .155)], liscio(col(c), .10, 1., .1), x, .285, .004, "Z", 50)
        sagomato([poligono(40, .118)], .003, b, .150, .001, x, .285)
        piatta(t, FREDOKA, x, .285, .1535, .150 if len(t) > 1 else None, .125, n)
    z = pannello(rett(2.86, .50, .03), pittura("blu", .35, lucido=.5), .016, .014, y=-.28)
    piatta("La Cinquina", RIGHTEOUS, 0, -.215, z, 1.90, .25, pittura("panna", .2))
    piatta("tabacchi · giochi · ricariche", FREDOKA, 0, -.435, z, 1.64, .105, pittura("giallo", .2))


@insegna("cutrofiano_saracinesca")
def f():
    """Bar: la saracinesca grigia abbassata, col nome fatto a spray."""
    strada((3.2, 1.3))
    zn = metallo("alluminio", .45, .6, .9)
    for k in range(13):
        o = scatola(2.80, .078, .014, zn, 0, -.468 + .078 * k, .016, .006)
        o.rotation_euler = (math.radians(9), 0, 0)
    for x in (-1.43, 1.43):
        scatola(.070, 1.08, .045, zn, x, 0, .006, .004)
    for y, h_ in ((-.535, .050),):
        scatola(2.80, h_, .034, zn, 0, y, .014, .005)
    for dx, m, k in ((.016, pittura("nero", 0, lucido=0), 0), (0, pittura("fucsia", 0, lucido=.1), 1)):
        piatta("Saracinesca", KNEWAVE, dx, .090 - dx, .0400 + .0010 * k, 2.46, .42, m, gradi=2)
    piatta("espressino · cornetti", KNEWAVE, .10, -.330, .0400, 1.60, .150, pittura("nero", 0, lucido=0), gradi=2)


@insegna("cutrofiano_smaile")
def f():
    """Bar: cinque dischetti accesi colorati e il nome minuscolo, con un sorriso di neon sotto."""
    strada((3.2, 1.3), sole=.40, cielo=.45, esposizione=-.15, alone=.55, notte=True)
    for k, (l_, c) in enumerate(zip("SMAILE", ("fucsia", "arancio", "giallo", "verde", "azzurro", "viola"))):
        x = -1.15 + .46 * k
        y = .16 - .10 * math.cos(math.radians(36 * (k - 2.5) * .9)) + .06
        z = luminosa(poligono(60, .195), c, plastica("bianco"), .075, .80, bordo=.012, x=x, y=y)
        piatta(l_, FREDOKA, x, y, z, None, .24, plastica("bianco"))
    neon([[(x, -.40 + .26 * (x / 1.2) ** 2 + .02) for x in (-1.10 + 2.2 * k / 40 for k in range(41))]], (1, .55, .10), .060, .0110)
    piatta("aperitivi · musica", FREDOKA, 0, -.525, .0008, 1.30, .130, plastica("bianco"))


@insegna("cutrofiano_temperino")
def f():
    """Friggitoria: il manico rosso del coltellino, coi due perni e lo scudetto."""
    strada((3.2, 1.1))
    cr = metallo("cromo", .18, .1, .15)
    sagomato([rett(2.88, .72, .355)], .040, cr, .010, .010)
    z = pannello(rett(2.84, .68, .335), liscio(col("rosso"), .10, 1., .1), .034, .040, smusso=.024)
    for x in (-1.16, 1.16):
        O.borchia(x, 0, z - .001, .030, cr)
    piatta("TEMPERINO", STAAT, 0, .050, z, 1.94, .30, cr, spazio=.05)
    piatta("fritti · pesce · pittule", STAAT, 0, -.195, z, 1.40, .115, plastica("bianco"), spazio=.05)


@insegna("cutrofiano_ultima_edicola")
def f():
    """Edicola: la prima pagina: testata, filetti, colonne di righe e la notizia che è l'ultima."""
    strada((3.2, 1.3))
    n, g_ = sbiadito(col("nero"), (.70, .68, .62), .10), sbiadito((.25, .25, .24), (.70, .68, .62), .15)
    z = pannello(rett(2.80, 1.10, .004), pittura((.72, .70, .63), 0, lucido=0, ruvido=.85, sporco=.35), .008, .014, smusso=.001)
    piatta("Ultima Edicola", GOTICO, 0, .285, z, 2.24, .33, n)
    for y, h_ in ((.075, .012), (.050, .004), (-.115, .004)):
        scatola(2.62, h_, .0008, n, 0, y, z, 0)
    piatta("GIORNALI · RIVISTE", ANTON, 0, -.030, z, 1.80, .115, n, spazio=.10)
    r = random.Random(4)
    for c in range(4):
        for k in range(8):
            w = .58 * (1 if k < 7 else .55)
            if c != 2:
                scatola(w, .014, .0008, g_, -.985 + .657 * c - (.58 - w) / 2, -.165 - .046 * k, z, 0)
    scatola(.58, .33, .0008, g_, .329, -.318, z, 0)


@insegna("cutrofiano_me")
def f():
    """Supermercato: due lettere enormi in un cassonetto quadrato rosso, e la fascia bianca lunga."""
    strada((3.2, 1.2), alone=.05)
    z = cassonetto_(2.92, .56, col("bianco"), metallo("alluminio"), 0, -.10, forza=.92, tubi_=2)
    piatta("spesa di", PAYTONE, -.18, .000, z, None, .145, plastica("nero"), ancora="s")
    piatta("tutti i giorni", PAYTONE, -.18, -.210, z, None, .145, plastica("rosso"), ancora="s")
    z = luminosa(rett(1.06, .98, .14), "rosso", metallo("alluminio"), .19, .80, bordo=.026, x=-.84, y=.02)
    piatta("me", PAYTONE, -.84, .02, z, .84, None, plastica("bianco"))


@insegna("cutrofiano_i_frutti_del_sarto")
def f():
    """Sartoria: due pezze imbastite, una a quadretti e una rossa, con la cerniera in mezzo."""
    strada((3.2, 1.2))
    fi = plastica("panna", .7, 0)
    z1 = pannello(rotta(2.84, .48, .003, .06, 1), stoffa("carminio", .16, .15), .014, .010, smusso=.004, y=.26)
    z2 = pannello(rotta(2.84, .40, .003, .06, 2), stoffa("crema", .16, .15), .014, .010, smusso=.004, y=-.27)
    ott = metallo("ottone", .3, .3, .5)
    for k in range(70):
        scatola(.022, .034, .012, ott, -1.38 + .040 * k, -.028 + (.008 if k % 2 else -.008), .016, .003)
    sagomato([poligono(4, .070, 45), poligono(20, .020)], .012, ott, .030, .003, 1.24, -.028)
    sagomato([rett(.055, .20, .024), spostata(poligono(16, .015), 0, -.065)[::-1]], .008, ott, .042, .002, 1.24, -.150)
    for y in (.455, .075):
        cuciti([(-1.36, y), (1.36, y)], fi, z1)
    cuciti([(-1.36, -.42), (1.36, -.42)], plastica("carminio", .7, 0), z2)
    piatta("I Frutti del Sarto", LOBSTER, 0, .260, z1 + .001, 2.20, .27, fi)
    piatta("moda donna · uomo", LOBSTER, 0, -.265, z2 + .001, 1.40, .155, plastica("carminio", .7, 0))


@insegna("corigliano_koriandolo")
def f():
    """Trattoria: panna, coi coriandoli veri di lamiera sparsi e il nome a colori."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .96, .04), pittura("panna", .25, lucido=.3), .022, .012)
    r, cc = random.Random(10), ("fucsia", "arancio", "giallo", "verde", "azzurro", "viola", "rosso")
    for k in range(80):
        x, y = r.uniform(-1.38, 1.38), r.choice((r.uniform(.24, .44), r.uniform(-.44, -.36), r.uniform(-.44, -.36)))
        sagomato([poligono(14, .026)], .002, pittura(cc[k % 7], .1), z + .001 * (k % 3), .0004, x, y)
    x = -1.22
    for k, l_ in enumerate("KÒRIANDOLO"):
        w = {"I": .115, "N": .275, "D": .265, "Ò": .275, "O": .275}.get(l_, .235)
        piatta(l_, FREDOKA, x + w / 2, .030 + (.035 if l_ == "Ò" else 0), z + .003, w - .025, .27 * (1.27 if l_ == "Ò" else 1), pittura(cc[k % 7], .1))
        x += w
    piatta("antipasti · primi · dolci", FREDOKA, 0, -.235, z + .003, 1.50, .120, pittura("nero", .1))


@insegna("corigliano_mieru_miu")
def f():
    """Vineria: tre doghe di botte curve, macchiate di rosso, e i cerchi di ferro ai lati."""
    strada((3.2, 1.2))
    f_ = lambda x, k: (.055 * math.cos(x * 1.05)) * k
    xs = [-1.42 + 2.84 * i / 40 for i in range(41)]
    for k, (y, t) in enumerate(((.30, (.40, .20, .13)), (0, (.34, .11, .09)), (-.30, (.42, .22, .14)))):
        sagomato([[(x, y - .147 + f_(x, (k == 0) * 1 - (k == 2) * 1) * .6) for x in xs] + [(x, y + .147 + f_(x, (k == 0) * 1 - (k == 2) * 1)) for x in xs[::-1]]], .034, vero("oak_veneer_01", 1.3, 90, tinge=t, forza=.55, luce=1.0, sporco=.5), .010, .007)
    for x in (-1.22, 1.22):
        scatola(.085, .98, .012, metallo("ferro"), x, 0, .040, .003)
        for y in (-.30, 0, .30):
            O.borchia(x, y, .051, .014, metallo("ferro"))
    piatta("Mieru Miu", BERK, 0, .070, .0448, 1.86, .40, pittura("crema", .25))
    piatta("vini · taglieri", BERK, 0, -.300, .0448, 1.10, .130, pittura("ocra", .2))


@insegna("corigliano_l_accendino_bandiera")
def f():
    """Tabacchi: la fiamma gialla e rossa su nero, coi sali e tabacchi sotto."""
    bandiera_(.8, .8)
    z = pannello(rett(.74, .74, .08), pittura("nero", .3, lucido=.6), .020, 0, filo=pittura("giallo", .2), dentro=.024, spesso=.010)
    figura_("flame", 0, .130, z, .28, pittura("arancio", .2, lucido=.6))
    figura_("flame", 0, .095, z + .001, .13, pittura("limone", .1, lucido=.6))
    piatta("L'Accendino", OLEO, 0, -.120, z, .60, .120, pittura("panna", .15))
    piatta("sali e tabacchi", OSWALD, 0, -.245, z, .48, .064, pittura("giallo", .15), peso=600)


@insegna("corigliano_promemoria_food")
def f():
    """Trattoria: foglietti gialli, rosa e verdi attaccati a un pannello di sughero."""
    strada((3.2, 1.3))
    z = quadro(2.86, 1.14, vero("sandstone_cracks", .35, tinge=(.55, .36, .18), forza=.9, luce=1.3), vero("coated_pine_02", 1.5, 90, luce=1.2), largo=.6)
    n = plastica("nero", .6, .1)
    for t, x, y, w, h_, g, c, a, lw in (("Promemoria", -.40, .170, 1.60, .50, 2, "limone", .27, 1.44), ("FOOD", .86, .120, .66, .50, -5, "rosa", .22, .54), ("ciceri e tria", -.70, -.280, .88, .28, -2, "menta", .130, .74), ("orecchiette", .40, -.290, .84, .28, 3, "celeste", .130, .70)):
        zz = pannello(rett(w, h_, .003), pittura(c, 0, lucido=.05, ruvido=.8, sporco=.1), .0015, z + .003, smusso=.0004, x=x, y=y, gradi=g)
        piatta(t, CAVEAT, x, y, zz, lw, a, n, gradi=g)
        O.borchia(x, y + h_ / 2 - .040, zz, .020, plastica("rosso", .15, .8))


@insegna("corigliano_coccole_a_righe")
def f():
    """Abbigliamento per bambini: maglia a righe larga tutta l'insegna, coi bottoni sulla spalla."""
    strada((3.2, 1.2))
    b, a = stoffa("panna", .12, .1), stoffa("azzurro", .12, .1)
    for k in range(9):
        scatola(2.80, .110, .026, a if k % 2 else b, 0, .440 - .110 * k, .010, .010)
    z = pannello(rett(2.20, .50, .22), stoffa("rosso", .12, .1), .012, .034, smusso=.005)
    q = max(margine([rett(2.20, .50, .22)], -.032, .01), key=len)
    cuciti(q + q[:1], plastica("panna", .7, 0), z, .040)
    piatta("Coccole a righe", LECKERLI, 0, .045, z + .001, 1.84, .25, plastica("panna", .7, 0))
    piatta("moda donna · uomo", FREDOKA, 0, -.150, z + .001, 1.12, .088, plastica("limone", .7, 0))
    for y in (.33, 0, -.33):
        O.tornito([(.052, 0), (.056, .008), (.046, .016), (.034, .010), (0, .010)], plastica("panna", .15, .8), 1.28, y, .036, "Z", 30)


@insegna("corigliano_il_fossato")
def f():
    """Bar: la catena del ponte levatoio e la tavola pesante che ci sta appesa."""
    strada((3.2, 1.4))
    fe = metallo("ferro")
    for s in (-1, 1):
        catena((s * 1.18, .66, .05), (s * 1.18, .24, .07), fe, .085, .011)
        O.borchia(s * 1.18, .66, .020, .040, fe)
    for y in (.13, -.11, -.35):
        scatola(2.86, .235, .055, vero("wood_planks_dirt", 1.8, 90, luce=1.0), 0, y, .020, .010)
    for x in (-1.18, 1.18):
        scatola(.11, .74, .014, fe, x, -.11, .074, .004)
        for y in (.17, -.11, -.39):
            O.borchia(x, y, .087, .026, fe)
    piatta("Il Fossato", META, 0, .030, .0758, 1.76, .31, pittura("crema", .35))
    piatta("caffè in ghiaccio · panini", META, 0, -.340, .0758, 1.66, .120, pittura("ocra", .25))


@insegna("corigliano_kili_cafe")
def f():
    """Bar: il sacco di juta del caffè, cucito in alto, con la stampa nera."""
    strada((3.2, 1.2))
    ju = vero("rough_linen", .30, tinge=(.50, .35, .18), forza=.9, luce=1.25, sporco=.3)
    a = curva([(-1.34, -.44), (0, -.47), (1.34, -.44), (1.42, -.30), (1.38, 0), (1.42, .32), (1.32, .45), (0, .42), (-1.32, .45), (-1.42, .32), (-1.38, 0), (-1.42, -.30)], True)
    z = pannello(a, ju, .045, .006, smusso=.020)
    n, ros = sbiadito(col("cacao"), (.40, .28, .14), .16), sbiadito(col("carminio"), (.40, .28, .14), .16)
    cuciti([(-1.30, .375), (0, .350), (1.30, .375)], plastica("panna", .7, 0), z)
    piatta("KILI", BLACKOPS, -.66, .080, z, 1.10, .36, n)
    piatta("CAFÈ", BLACKOPS, .66, .115, z, 1.12, .43, ros)
    piatta("caffè · cornetti · pasticciotti", BLACKOPS, 0, -.275, z, 2.14, .115, n)


@insegna("corigliano_store_58")
def f():
    """Jeans: lo scudo di smalto delle strade americane, blu, bianco e rosso."""
    strada((3.2, 1.4))
    b, blu, ros = pittura("bianco", .4, lucido=.6), pittura("blu", .4, lucido=.6), pittura("rosso", .4, lucido=.6)
    z = pannello(rett(2.86, .54, .03), blu, .014, .012, filo=b, dentro=.022, spesso=.010, y=-.02)
    piatta("STORE", OVERPASS, -.92, .010, z, .78, .20, b)
    for t, y in (("abiti", .130), ("maglie", 0), ("jeans", -.130)):
        piatta(t, OVERPASS, .62, y - .01, z, None, .105, b, ancora="s")
    a = curva([(0, .60), (-.18, .52), (-.38, .56), (-.44, .42), (-.40, .20), (-.45, -.12), (-.30, -.42), (0, -.60), (.30, -.42), (.45, -.12), (.40, .20), (.44, .42), (.38, .56), (.18, .52)], True)
    z = pannello(a, b, .016, .026)
    q = max(margine([a], -.026, .002), key=len)
    sagomato([q], .0008, blu, z, .0001)
    import shapely.geometry as sg
    s_ = sg.Polygon(q).intersection(sg.box(-1, .25, 1, 1))
    sagomato([list(s_.exterior.coords)[:-1]], .0008, ros, z + .001, .0001)
    scatola(.80, .018, .0008, b, 0, .245, z + .002, 0)
    piatta("58", OVERPASS, 0, -.060, z + .001, .60, .38, b)


@insegna("corigliano_de_mattinis")
def f():
    """Gioielleria: il quadrante di un orologio elegante, tagliato a metà, e il nome in ottone."""
    strada((3.2, 1.2))
    o_, n = metallo("oro", .2, .08, .2), liscio((.014, .016, .022), .12, .9, .05)
    z = pannello(rett(2.88, .92, .01), n, .024, .012, smusso=.003)
    cx = -1.42
    for k in range(-15, 16):
        g = math.radians(6 * k)
        l_, w = (.11, .014) if k % 5 == 0 else (.045, .006)
        r_ = .42 - l_ / 2
        if cx + (r_ + .06) * math.cos(g) > -1.42:
            scatola(l_, w, .004, o_, cx + r_ * math.cos(g), r_ * math.sin(g), z, .0008, 6 * k)
    for g, l_, w in ((38, .24, .022), (-8, .34, .014)):
        q = math.radians(g)
        scatola(l_, w, .005, o_, cx + l_ / 2 * math.cos(q), l_ / 2 * math.sin(q), z + .003, .001, g)
    scritta("De Mattinis", PLAYFAIR, .28, .070, z, 1.76, .28, o_, d=.010)
    piatta("gioielli · orologi", MARCELLUS, .28, -.225, z, 1.04, .100, o_, grasso=.003)


@insegna("soleto_luc")
def f():
    """Ottico: tre lettere enormi di plexiglas trasparente giallo, col bordo che si accende."""
    strada((3.2, 1.2), sole=.65, cielo=.7, alone=.30)
    n = liscio((.018, .018, .020), .2, .7, .05)
    z = pannello(rett(2.84, .94, .02), n, .020, .012)
    for l_, x in (("L", -.94), ("U", -.16), ("C", .70)):
        LUCI.append(scritta(l_, MONT, x, .085, z, None, .52, luce("limone", 1.1), d=.006, grasso=.010))
        scritta(l_, MONT, x, .085, z + .006, None, .52, liscio((.85, .62, .10), .15, .9, 0), d=.024)
    piatta("occhiali · lenti", MONT, 0, -.330, z, 1.30, .115, plastica("panna"))


@insegna("soleto_il_barbarossa_bandiera")
def f():
    """Tabacchi: lo scudo nero con la barba rossa e la corona."""
    bandiera_(.9, 1.0)
    oro = pittura("oro", .3, lucido=.6)
    z = pannello(scudo(.80, .92), pittura("nero", .4, lucido=.4), .022, 0, orlo=metallo("ferro"), largo=.022, alto=.010)
    figura_("imperial-crown", 0, .270, z, .26, oro)
    figura_("beard", 0, .075, z, .32, pittura("rosso", .25))
    piatta("Il Barbarossa", GOTICO, 0, -.130, z, .64, .130, pittura("panna", .2))
    piatta("sali e", GOTICO, 0, -.235, z, None, .072, oro)
    piatta("tabacchi", GOTICO, 0, -.320, z, None, .072, oro)


@insegna("soleto_bevibe")
def f():
    """Trattoria: la sagoma bianca della pecora con la scritta sul fianco lanoso."""
    strada((3.2, 1.2))
    lana = fusa(*[spostata(poligono(30, .155), .96 * math.cos(t) * .98, .32 * math.sin(t)) for t in (2 * math.pi * k / 22 for k in range(22))], ovale(1.0, .36), tondo=.012)
    n = pittura("nero", .3)
    for x in (-.62, -.40, .42, .66):
        pannello(rett(.075, .34, .01), n, .022, .006, x=x + .10, y=-.42)
    pannello(ovale(.20, .150), n, .034, .040, x=-1.22, y=.13, gradi=-18)
    pannello(ovale(.095, .036), n, .020, .036, x=-1.05, y=.27, gradi=18)
    z = pannello(spostata(lana, .10, .06), pittura("panna", .3, lucido=.1), .036, .012, smusso=.010)
    sagomato([poligono(16, .018)], .001, plastica("bianco"), .0745, .0002, -1.24, .165)
    piatta("Bevibè", CHANGO, .10, .110, z, 1.54, .32, pittura("nero", .2))
    piatta("ciceri e tria · orecchiette", FREDOKA, .10, -.160, z, 1.56, .110, pittura("rosso", .2))


@insegna("soleto_speedy_pinsa")
def f():
    """Forno: la portiera del furgoncino, celeste, col nome in corsivo e le linee di velocità."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .94, .10), liscio(col("celeste"), .12, .9, .3), .030, .010, smusso=.012)
    sagomato([[(-1.42, -.18), (1.42, .10), (1.42, -.36), (1.33, -.455), (-1.33, -.455), (-1.42, -.36)]], .0008, liscio(col("panna"), .12, .9, .3), z, .0001)
    tubo([(-1.42, -.18, z), (0, -.04, z + .003), (1.42, .10, z)], .009, metallo("cromo", .15, .1, .2))
    figura_("scooter", 1.00, -.010, z + .001, .58, pittura("rosso", .2, lucido=.6))
    piatta("Speedy", YESTER, -.60, .180, z + .001, 1.28, .35, pittura("rosso", .2, lucido=.6), gradi=4)
    piatta("PINSA", RACING, -.36, -.120, z + .001, .88, .180, pittura("blu", .2, lucido=.6), gradi=4)
    piatta("pane · friselle · pizzi", RACING, -.50, -.335, z + .001, 1.40, .110, pittura("blu", .2, lucido=.6))


@insegna("soleto_clack")
def f():
    """Bar: la placca bianca con tre interruttori, e il nome sul muro."""
    strada((3.2, 1.2), alone=.10)
    b = liscio(col("bianco"), .20, .8, .15)
    z = pannello(rett(1.20, .84, .07), b, .024, .006, smusso=.012, x=-.84, y=.02)
    for k in range(3):
        x = -1.18 + .34 * k
        scatola(.27, .56, .004, liscio((.55, .54, .52), .5, .2), x, .02, z - .001, .001)
        o = scatola(.24, .53, .030, b, x, .02, z, .008)
        o.rotation_euler = (math.radians(4 if k != 1 else -4), 0, 0)
        LUCI.append(scatola(.050, .014, .003, luce("arancio" if k == 1 else "grigio", 1.6 if k == 1 else .15), x, .175, z + .042, 0))
    piatta("clack", MONT, -.10, .100, .0008, 1.50, None, plastica("nero"), ancora="s")
    piatta("colazioni · centrifugati", MONT, -.08, -.300, .0008, 1.50, .115, plastica("arancio"), ancora="s")


@insegna("soleto_decu")
def f():
    """Supermercato: cassonetto arancione col dieci in un cerchio, e il nome in stampatello schiacciato."""
    strada((3.2, 1.1), alone=.04)
    z = cassonetto_(2.92, .92, col("arancio"), metallo("alluminio"), 0, 0, forza=.80, tubi_=3)
    b = plastica("bianco")
    sagomato([poligono(60, .33)], .0008, b, z, .0001, -1.02, 0)
    piatta("10", ARCHIVO, -1.02, 0, z + .001, .46, .32, plastica("arancio"))
    piatta("DECÙ", ARCHIVO, .38, .115, z, 1.66, .38, b)
    piatta("spesa di tutti i giorni", ARCHIVO, .38, -.260, z, 1.66, .115, plastica("notte"))


@insegna("soleto_benesserino")
def f():
    """Benessere: tre foglie di legni diversi e il nome sottilissimo sul muro."""
    strada((3.2, 1.3))
    fo = curva([(0, -.30), (.13, -.10), (.13, .12), (0, .34), (-.13, .12), (-.13, -.10)], True)
    for x, g, m in ((-1.24, 38, vero("oak_veneer_01", .8, 0, luce=1.3)), (-1.02, 0, vero("smoked_walnut_veneer", .8, 0, luce=1.2)), (-.80, -38, vero("lacquered_cherry_wood", .8, 0, luce=1.1))):
        pannello(fo, m, .026, .010 + (.018 if g == 0 else 0), smusso=.008, x=x, y=.06 - (.0 if g == 0 else .04), gradi=g)
    scritta("benesserino", POIRET, .50, .080, 0, 1.84, .32, plastica("bosco"), d=.014, grasso=.012, stacco=.006)
    piatta("bellezza · benessere", POIRET, .50, -.240, .0008, 1.50, .135, plastica("marrone"), grasso=.006)


@insegna("soleto_biuti_point")
def f():
    """Profumi: il bersaglio a cerchi fucsia che esce dal cassonetto bianco, il «point»."""
    strada((3.2, 1.2), alone=.05)
    z = luminosa(rett(2.30, .60, .30), "bianco", plastica("fucsia"), .10, .90, bordo=.022, tubi_=2, x=-.26)
    piatta("BIUTI", COMFORTAA, -.44, .060, z, 1.36, .25, plastica("fucsia"), grasso=.006)
    piatta("cosmesi · profumi", COMFORTAA, -.44, -.170, z, 1.16, .100, plastica("notte"))
    z = luminosa(poligono(90, .46), "fucsia", plastica("bianco"), .135, .80, bordo=.022, x=.96)
    for r0, r1 in ((.42, .400), (.365, .350)):
        sagomato([poligono(80, r0), poligono(80, r1)], .0008, plastica("bianco"), z, .0001, .96, 0)
    piatta("POINT", COMFORTAA, .96, 0, z, .58, .150, plastica("bianco"), grasso=.004)


@insegna("tuglie_il_girone_dei_magri")
def f():
    """Prodotti tipici: la targa sottile, alta dodici centimetri a lettera, fra due ganci da salumi."""
    strada((3.2, 1.2))
    ac, n = metallo("acciaio", .3, .3, .5), pittura("nero", .3)
    for s in (-1, 1):
        tubo([(s * 1.26, .52, .02), (s * 1.26, .30, .05), (s * 1.26, .22, .05)], .012, ac)
    z = pannello(rett(2.86, .46, .01), vero("wood_table_worn", 1.7, 90, luce=1.0), .040, .020, y=.02)
    piatta("Il Girone dei Magri", AMATIC, 0, .025, z, 2.46, .33, pittura("crema", .2), grasso=.010)
    z = pannello(rett(1.30, .20, .01), pittura("carminio", .35, legno=True), .022, .010, y=-.36)
    piatta("prodotti tipici", AMATIC, 0, -.360, z, 1.04, .145, pittura("crema", .2), grasso=.004)
    for s in (-1, 1):
        figura_("ham-shank", s * 1.10, -.38, .0008, .30, plastica("carminio"), gradi=0, d=.010)


@insegna("tuglie_provenzale")
def f():
    """Pasticceria: legno lavanda decapato e una ghirlanda ovale dipinta attorno al nome."""
    strada((3.2, 1.3))
    z = pannello(rett(2.84, 1.04, .03), pittura("lilla", .65, legno=True, sotto=(.80, .76, .68)), .032)
    ver, vi, p = pittura("oliva", .25), pittura("viola", .25), pittura("panna", .2)
    for k in range(46):
        t = 2 * math.pi * k / 46
        x, y = 1.18 * math.cos(t), .40 * math.sin(t)
        g = math.degrees(math.atan2(.40 * math.cos(t), -1.18 * math.sin(t)))
        sagomato([spostata(ovale(.050, .014), x, y, g + (28 if k % 2 else -28))], .0008, ver, z, .0001)
        if k % 3 == 0:
            sagomato([poligono(12, .024)], .0008, vi, z + .001, .0001, x, y)
    piatta("Provenzale", PARISIENNE, 0, .070, z, 1.76, .36, vi, grasso=.007)
    piatta("torte · pasta di mandorla", PLAYFAIR, 0, -.195, z, 1.36, .100, pittura("bosco", .2))


@insegna("tuglie_da_tito")
def f():
    """Macelleria: piastrelle rosse e bianche e la vacca di smalto coi tagli segnati."""
    strada((3.2, 1.2))
    b, ros = liscio(col("bianco"), .12, .9, .3), liscio(col("carminio"), .12, .9, .2)
    q = .160
    for i in range(18):
        for j in range(6):
            scatola(q - .006, q - .006, .018, ros if j in (0, 5) else b, (i - 8.5) * q, (j - 2.5) * q, .010, .004)
    figura_("cow", -.90, .01, .0286, .84, plastica("nero", .3, .5))
    piatta("da Tito", LOBSTER, .52, .060, .0286, 1.34, .36, ros)
    piatta("carni fresche", FREDOKA, .52, -.215, .0286, 1.16, .125, plastica("nero"))


@insegna("tuglie_per_sbaglio")
def f():
    """Bar: il nome scritto e corretto col bianchetto, con la freccia che inserisce la lettera dimenticata."""
    strada((3.2, 1.2))
    z = pannello(rett(2.80, .98, .01), pittura("celeste", .15, lucido=.2), .018, .014)
    b, n, ros = plastica("bianco", .5), plastica("nero", .5), plastica("rosso", .5)
    piatta("Per", CAVEAT, -.88, .050, z, None, .36, n)
    piatta("sba", CAVEAT, -.12, .070, z, None, .36, n)
    piatta("lio", CAVEAT, .62, .070, z, None, .36, n)
    piatta("g", CAVEAT, .285, .300, z + .001, None, .30, ros)
    sagomato(striscia([(.20, -.140), (.275, .010), (.350, -.140)], .020), .0008, ros, z, .0001)
    piatta("colazioni · centrifugati", CAVEAT, 0, -.350, z, 1.70, .150, n)


@insegna("tuglie_mercato_scoperto")
def f():
    """Alimentari: il cartello dei prezzi del mercato, verde coi bordi gialli, infilato nella verdura."""
    strada((3.2, 1.4))
    figs = (("tomato", "rosso"), ("carrot", "arancio"), ("garlic", "panna"), ("olive", "oliva"), ("chili-pepper", "rosso"), ("cherry", "carminio"), ("watermelon", "verde"), ("tomato", "rosso"), ("carrot", "arancio"))
    for k, (n_, c) in enumerate(figs):
        figura_(n_, -1.24 + .31 * k, .43 + .03 * (k % 2), .008, .30, pittura(c, .3, lucido=.4), d=.024)
    g_, c = pittura("giallo", .3), pittura("panna", .2)
    z = pannello(rett(2.86, .86, .03), pittura("bosco", .45, legno=True), .034, .012, filo=g_, dentro=.026, spesso=.012, y=-.18)
    piatta("Mercato", KAUSHAN, -.62, -.080, z, 1.18, .33, c)
    piatta("Scoperto", KAUSHAN, .64, -.095, z, 1.20, .33, g_)
    piatta("alimentari · casa", KAUSHAN, 0, -.440, z, 1.20, .150, c)


@insegna("tuglie_cooop")
def f():
    """Supermercato: tre O come tre anelli accesi incatenati, rossi, fra la C e la P."""
    strada((3.2, 1.1), alone=.05)
    z = cassonetto_(2.92, .90, col("bianco"), metallo("alluminio"), 0, 0, forza=.92, tubi_=3)
    ros = plastica("rosso")
    piatta("c", COMFORTAA, -1.10, .080, z, None, .38, ros, grasso=.014)
    for k in range(3):
        sagomato([poligono(80, .235), poligono(80, .160)], .0008, plastica(("rosso", "arancio", "rosso")[k]), z + .001 * (k % 2), .0001, -.62 + .37 * k, .080)
    piatta("p", COMFORTAA, .62, .020, z, None, .50, ros, grasso=.014)
    for t, y in (("spesa", .215), ("di tutti", .065), ("i giorni", -.085)):
        piatta(t, COMFORTAA, .88, y, z, None, .115, plastica("nero"), ancora="s")
    scatola(2.70, .035, .0008, plastica("verde"), 0, -.310, z, 0)


@insegna("tuglie_il_calendario")
def f():
    """Pub: il foglio del calendario: il mese in rosso, i giorni in fila, il sabato cerchiato."""
    strada((3.2, 1.3))
    ros, n, b = plastica("rosso", .5), plastica("nero", .5), pittura("panna", 0, lucido=0, ruvido=.8, sporco=.3)
    z = pannello(rett(2.76, 1.06, .01), b, .012, .012, smusso=.001)
    scatola(2.76, .50, .0010, ros, 0, .280, z, 0)
    for k in range(22):
        tubo([(-1.26 + .12 * k, .490, z), (-1.26 + .12 * k, .545, z + .020), (-1.26 + .12 * k, .560, z - .006)], .0060, metallo("cromo", .2, .1, .2))
    piatta("Il Calendario", ABRIL, 0, .245, z + .0012, 2.20, .30, plastica("bianco", .5))
    for k, t in enumerate(("L", "M", "M", "G", "V", "S", "D")):
        x = -1.14 + .38 * k
        piatta(t, OSWALD, x, -.080, z, None, .120, ros if k == 6 else n, peso=600)
    sagomato([ovale(.150, .115), ovale(.134, .100)], .0008, plastica("azzurro", .5), z, .0001, .76, -.082, 12)
    piatta("birre · panini", ABRIL, 0, -.355, z, 1.40, .160, n)


@insegna("tuglie_la_bombetta")
def f():
    """Macelleria: tre spiedini di ferro veri con le bombette, e il nome su lamiera nera."""
    strada((3.2, 1.3))
    ac = metallo("acciaio", .3, .3, .5)
    z = pannello(rett(2.86, .62, .02), pittura("nero", .4, lucido=.3), .014, .012, y=-.24)
    piatta("La Bombetta", CHANGO, 0, -.160, z, 2.26, .28, pittura("arancio", .2))
    piatta("bombette · salsiccia", FREDOKA, 0, -.420, z, 1.30, .115, pittura("panna", .2))
    r = random.Random(7)
    car = [liscio(c, .35, .5, .3) for c in ((.34, .10, .045), (.42, .15, .06), (.28, .075, .035))]
    for k, y in enumerate((.44, .24)):
        tubo([(-1.46, y, .055), (1.46, y, .055)], .008, ac, morbido=False)
        sagomato([poligono(24, .042), poligono(24, .026)], .010, ac, .050, .003, -1.44 if k else 1.44, y)
        for i in range(11):
            x = -1.16 + .232 * i
            O.tornito([(0, -.100), (.055, -.090), (.078, -.030), (.080, .030), (.058, .090), (0, .100)], r.choice(car), x, y, .055, "X", 24)


@insegna("tuglie_fornello_acceso")
def f():
    """Braceria: la fila di fiammelle azzurre del gas sotto le lettere di ghisa."""
    strada((3.2, 1.2), sole=.55, cielo=.6, alone=.55)
    fe = metallo("ferro")
    scritta("FORNELLO", ALFA, -.60, .190, .006, 1.60, .27, fe, d=.045)
    scritta("ACCESO", ALFA, .84, .190, .006, 1.10, .27, pittura("rosso", .3), d=.045)
    scatola(2.90, .050, .070, fe, 0, -.075, .006, .010)
    bl, ce = acceso((.10, .32, 1), 2.6), acceso((.55, .80, 1), 2.8)
    for k in range(36):
        x = -1.40 + .08 * k
        h_ = .060 + .012 * ((k * 5) % 3)
        LUCI.append(sagomato([spostata([(-.020, 0), (.020, 0), (.015, -h_ * .1), (0, -h_)][::-1], x, -.103)], .010, bl if k % 2 else ce, .040, .002))
    piatta("carne · fornello", ALFA, 0, -.360, .0008, 1.50, .140, plastica("nero"))


@insegna("melpignano_pordico_san_giorgio")
def f():
    """Trattoria: tavola da portone, verde scuro con le borchie."""
    strada((3.2, 1.3))
    o_ = metallo("ottone", .3, .3, .5)
    z = pannello(rett(2.80, .92, .02), pittura("petrolio", .45, legno=True), .040, .012)
    for x in range(-9, 10):
        for y in (-.395, .395):
            O.borchia(x * .148, y, z - .001, .014, o_)
    piatta("Portici", META, 0, .200, z, 1.10, .23, pittura("crema", .25))
    piatta("di San Giorgio", META, 0, -.050, z, 1.86, .22, pittura("crema", .25))
    piatta("cucina salentina", META, 0, -.265, z, 1.16, .105, pittura("oro", .2))


@insegna("melpignano_leonaldo_e_figlio_bandiera")
def f():
    """Macelleria: smalto bianco e rosso, col leone sopra e i due nomi."""
    bandiera_(.9, 1.0)
    ros = pittura("carminio", .35, lucido=.7, ruvido=.15)
    z = pannello(rett(.82, .92, .05), pittura("bianco", .35, lucido=.7, ruvido=.15), .012, 0, filo=ros, dentro=.026, spesso=.016)
    figura_("lion", 0, .215, z, .34, ros)
    piatta("Leonaldo", ABRIL, 0, -.045, z, .64, .150, ros)
    piatta("e Figlio", ABRIL, 0, -.195, z, .44, .110, pittura("nero", .2))
    piatta("carne · fornello", OSWALD, 0, -.340, z, .48, .064, pittura("nero", .2), peso=600)


@insegna("melpignano_kalo_kalo")
def f():
    """Trattoria: le due parole uguali, una bianca su blu e una blu su bianco, come una bandiera greca."""
    strada((3.2, 1.2))
    b, blu = pittura("bianco", .4, legno=True), pittura("azzurro", .4, legno=True)
    z = pannello(rett(1.42, .66, .01), blu, .032, x=-.73, y=.13)
    piatta("Kalò", BERK, -.73, .150, z, 1.10, .43, b)
    z = pannello(rett(1.42, .66, .01), b, .032, x=.73, y=.13)
    piatta("Kalò", BERK, .73, .150, z, 1.10, .43, blu)
    z = pannello(rett(2.88, .26, .01), blu, .032, y=-.355)
    piatta("antipasti · primi · dolci", BERK, 0, -.355, z, 1.74, .145, b)


@insegna("melpignano_fabio_er")
def f():
    """Parrucchiere: acciaio e nero, il nome tagliato di netto a metà altezza e scivolato."""
    strada((3.2, 1.2))
    import shapely.geometry as sg
    z = pannello(rett(2.86, .96, .02), pittura("nero", .1, ruvido=.45), .020, .014)
    s_ = None
    for q in lettere(testo="FABIO ER", font=ARCHIVO, larg=2.40, alt=.34, tondo=.0008):
        g = sg.Polygon(q).buffer(0)
        s_ = g if s_ is None else s_.symmetric_difference(g)
    b = plastica("bianco")
    for box_, dx, dy in (([(-2, .012), (2, .080), (2, 1), (-2, 1)], .050, .010), ([(-2, .000), (2, .068), (2, -1), (-2, -1)], 0, -.010)):
        p = s_.intersection(sg.Polygon(box_))
        for q in getattr(p, "geoms", [p]):
            if q.area > 1e-4:
                sagomato([list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors], .0010, b, z, .0002, dx - .02, .120 + dy)
    piatta("taglio · colore · piega", MONT, 0, -.270, z, 1.66, .115, plastica("rosso"))


@insegna("melpignano_gaetanino")
def f():
    """Ottico di paese: vetrofania ovale verde coi caratteri d'oro e gli occhialini tondi."""
    strada((3.2, 1.2))
    oro = metallo("oro", .22, .1, .25)
    z = pannello(rett(2.84, .94, .10), liscio((.012, .070, .050), .07, 1., .1), .022, .012, orlo=vero("lacquered_cherry_wood", 1.6, 90, luce=.8, lucido=.4), largo=.050, alto=.022)
    for s in (-1, 1):
        sagomato([poligono(50, .130), poligono(50, .112)], .003, oro, z, .0008, -.98 + s * .155, .02)
    sagomato(striscia([(-1.015, .045), (-.98, .062), (-.945, .045)], .014), .003, oro, z, .0008)
    piatta("Gaetanino", LOBSTER, .32, .070, z, 1.60, .31, oro)
    piatta("occhiali · lenti", PLAYFAIR, .32, -.225, z, 1.00, .110, oro)


@insegna("melpignano_a_u")
def f():
    """Supermercato: due cassonetti quadrati e la & in mezzo, blu e rossi."""
    strada((3.2, 1.2), alone=.05)
    for t, x, c in (("A", -1.08, "blu"), ("U", .10, "rosso")):
        z = luminosa(rett(.76, .80, .08), c, metallo("alluminio"), .13, .80, bordo=.024, x=x, y=.03)
        piatta(t, ARCHIVO, x, .03, z, None, .50, plastica("bianco"))
    piatta("&", ARCHIVO, -.49, .03, .0008, None, .30, plastica("nero"))
    for t, y in (("spesa", .230), ("di tutti", .035), ("i giorni", -.160)):
        piatta(t, ARCHIVO, .62, y, .0008, None, .155, plastica("blu"), ancora="s")


@insegna("salice_capostazione_bandiera")
def f():
    """Bar: la paletta del capostazione, verde col bordo bianco, e il berretto rosso."""
    bandiera_(.9, 1.0)
    b = pittura("bianco", .3, lucido=.6)
    leg = vero("dark_wood", .5)
    scatola(.075, .30, .030, leg, 0, -.340, 0, .008)
    z = pannello(poligono(90, .400), b, .018, .010, y=.085)
    sagomato([poligono(90, .355)], .0008, pittura("verde", .3, lucido=.6), z, .0001, 0, .085)
    piatta("CAPO", STAAT, 0, .215, z + .001, None, .165, b, spazio=.04)
    piatta("STAZIONE", STAAT, 0, .035, z + .001, .60, .150, b)
    piatta("caffè in ghiaccio", STAAT, 0, -.105, z + .001, .44, .060, pittura("giallo", .2), spazio=.03)
    piatta("panini", STAAT, 0, -.190, z + .001, None, .060, pittura("giallo", .2), spazio=.03)


@insegna("salice_gin_gin")
def f():
    """Bar: due calici al neon che si toccano, verde e rosa, con le scintille."""
    strada((3.2, 1.3), sole=.25, cielo=.30, esposizione=0, alone=.75, notte=True)
    pannello(rett(2.90, 1.06, .02), pittura("bosco", .25, lucido=.4), .025, .010)
    for s, c in ((-1, (.10, 1, .45)), (1, (1, .08, .40))):
        k_ = [(-.19, .24), (0, 0), (.19, .24)]
        neon([spostata(k_ + k_[:1], s * .24 - .92, .05, -s * 14), spostata([(0, 0), (0, -.24)], s * .24 - .92, .05, -s * 14), spostata([(-.10, -.24), (.10, -.24)], s * .24 - .92, .05, -s * 14)], c, .095, .0080)
    neon([[(-.92, .38), (-.92, .46)], [(-1.02, .36), (-1.07, .43)], [(-.82, .36), (-.77, .43)]], (1, .75, .20), .095, .0065, sostegni=False)
    scritta_neon("Gin Gin", PACIFICO, .52, .120, .100, 1.46, (.10, 1, .45), .0100)
    scritta_neon("aperitivi · musica", COMFORTAA, .52, -.320, .090, 1.40, (1, .75, .45), .0052)


@insegna("salice_a_legna_cotta")
def f():
    """Forno: rondelle di tronco affiancate, coi cerchi del legno, una lettera per rondella."""
    strada((3.2, 1.3))
    r = random.Random(14)
    lett, buio = "ALEGNACÒTTA", sbiadito((.08, .030, .012), (.50, .32, .16), .10)
    x = -1.39
    for k, l_ in enumerate(lett):
        q = .137 if k not in (0, 6) else .146
        x += q * .96
        y = .17 + (.030 if k % 2 else -.030)
        a = [(q * (1 + r.uniform(-.035, .035)) * math.cos(2 * math.pi * i / 22), q * 1.18 * (1 + r.uniform(-.035, .035)) * math.sin(2 * math.pi * i / 22)) for i in range(22)]
        sagomato([curva(a, True, 3)], .050, vero("rough_wood", .6, 20 * k, tinge=(.18, .10, .05), forza=.6), .006, .010, x, y)
        z = .056
        sagomato([curva([(px * .90, py * .90) for px, py in a], True, 3)], .003, vero("oak_veneer_01", .5, 30 * k, luce=1.45), z, .001, x, y)
        for f_ in (.72, .52):
            sagomato([[(px * f_, py * f_) for px, py in curva(a, True, 3)], [(px * (f_ - .03), py * (f_ - .03)) for px, py in curva(a, True, 3)]], .0006, pittura("ocra", 0, lucido=0), z + .003, .0001, x, y)
        piatta(l_, CHANGO, x, y + (.018 if l_ == "Ò" else 0), z + .0042, None, .150 * (1.26 if l_ == "Ò" else 1), buio)
        x += q * .96
        if k in (0, 5):
            x += .045
    z = pannello(rett(2.20, .24, .02), vero("wood_table_worn", 1.3, 90, luce=1.0), .026, .010, y=-.30)
    piatta("pane · friselle · pizzi", CHANGO, 0, -.300, z, 1.80, .125, pittura("crema", .2))


@insegna("salice_lo_scarapocchio")
def f():
    """Cartoleria: tre matite di legno giganti, coricate, che reggono il nome."""
    strada((3.2, 1.3))
    leg, n = vero("coated_pine_02", .5, 90, luce=1.35), plastica("nero", .6)
    for y, c, s, m in ((.34, "rosso", 1, "Lo"), (-.02, "giallo", 1, ""), (-.40, "azzurro", -1, "")):
        h_ = .165 if y != -.02 else .22
        w = 2.90
        zc = .010
        corpo = [(-1.45 * s, -h_), (1.10 * s, -h_), (1.10 * s, h_), (-1.45 * s, h_)][::s]
        pannello(corpo, liscio(col(c), .2, .7, .15), .055, zc, smusso=.018, y=y)
        for dy in (-.36, .36):
            scatola(2.50, .006, .0008, liscio(tuple(q * .6 for q in col(c)), .3, .5, 0), -.18 * s, y + dy * h_, .0656, 0)
        sagomato([[(1.10 * s, -h_ * .96), (1.34 * s, -h_ * .32), (1.34 * s, h_ * .32), (1.10 * s, h_ * .96)][::s]], .048, leg, .012, .010, 0, y)
        sagomato([[(1.34 * s, -h_ * .32), (1.47 * s, 0), (1.34 * s, h_ * .32)][::s]], .036, liscio(col(c), .5, .2, 0), .016, .008, 0, y)
        scatola(.10, h_ * 2.02, .060, metallo("ottone", .3, .2, .4), -1.36 * s, y, .010, .010)
    piatta("Lo", DAFOE, -.62, .345, .0668, None, .20, plastica("bianco", .5))
    piatta("Scarabocchio", DAFOE, -.12, -.010, .0668, 1.96, .33, n)
    piatta("cartoleria · scuola", DAFOE, .14, -.400, .0668, 1.50, .190, plastica("bianco", .5))


@insegna("salice_del_plebiscito")
def f():
    """Bar: la scheda elettorale: due simboli, e la croce a matita su quello del caffè."""
    strada((3.2, 1.2))
    n, gr = plastica("nero", .6), plastica("ardesia", .7)
    z = pannello(rett(2.80, .98, .004), pittura((.86, .72, .66), 0, lucido=0, ruvido=.85, sporco=.3), .008, .014, smusso=.001)
    sagomato([rett(2.66, .84), rett(2.648, .828)], .0008, n, z, .0001)
    for x, fi in ((-1.02, "coffee-cup"), (1.02, "croissant")):
        sagomato([poligono(60, .255), poligono(60, .243)], .0008, n, z, .0001, x, .04)
        figura_(fi, x, .04, z, .30, n)
    for g in (42, -48):
        scatola(.66, .016, .0008, plastica("blu", .7), -1.02, .04, z + .001, 0, g)
    piatta("DEL", DMSERIF, 0, .265, z, None, .110, n)
    piatta("PLEBISCITO", DMSERIF, 0, .050, z, 1.36, .215, n)
    piatta("caffè", DMSERIF, -1.02, -.320, z, None, .100, n)
    piatta("pasticciotti", DMSERIF, 1.0, -.320, z, .62, .100, n)
    scatola(1.20, .006, .0008, n, 0, -.140, z, 0)


@insegna("salice_elettrizzando")
def f():
    """Computer: il cartello triangolare dell'alta tensione e il nome su lamiera gialla e nera."""
    strada((3.2, 1.2))
    g_, n = pittura("giallo", .4, lucido=.5), pittura("nero", .35, lucido=.4)
    z = pannello(rett(2.20, .74, .02), n, .012, .012, x=.34)
    piatta("Elettrizzando", RACING, .42, .080, z, 1.88, .25, g_)
    piatta("computer · riparazioni", OSWALD, .42, -.185, z, 1.46, .115, pittura("panna", .25), spazio=.04, peso=600)
    t = max(margine([poligono(3, .56, 90)], 0, .06), key=len)
    z = pannello(t, n, .012, .026, x=-1.0, y=-.12)
    q = max(margine([t], -.045, .02), key=len)
    sagomato([spostata(q, -1.0, -.12)], .0008, g_, z, .0001)
    sagomato([spostata([(.05, .22), (-.11, -.03), (-.015, -.03), (-.06, -.22), (.12, .05), (.020, .05)], -1.0, -.10)], .0008, n, z + .001, .0001)


@insegna("sogliano_il_due_di_coppe")
def f():
    """Bar: due coppe d'oro delle carte napoletane sul panno verde."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .12), stoffa((.020, .16, .075), .10, .1), .016, .012, smusso=.004, orlo=vero("dark_wood", 1.6, 90, luce=1.0), largo=.055, alto=.026)
    for s in (-1, 1):
        zz = pannello(rett(.40, .66, .04), liscio(col("panna"), .25, .6, .2), .003, z, smusso=.0006, x=s * 1.08, gradi=s * -9)
        x = s * 1.08
        g = s * -9
        co = [(-.115, .20), (-.105, .05), (-.05, -.02), (-.018, -.05), (-.018, -.12), (-.085, -.17), (.085, -.17), (.018, -.12), (.018, -.05), (.05, -.02), (.105, .05), (.115, .20)]
        sagomato([spostata(co, x, 0, g)], .0008, plastica("ocra"), zz, .0001)
        sagomato([spostata(ovale(.115, .030), *spostata([(0, .20)], x, 0, g)[0], g)], .0008, plastica("rosso"), zz + .001, .0001)
        sagomato([spostata(rett(.17, .035), *spostata([(0, .10)], x, 0, g)[0], g)], .0008, plastica("azzurro"), zz + .001, .0001)
    piatta("Il Due", BERK, 0, .180, z + .001, None, .25, plastica("panna", .6, .1))
    piatta("di Coppe", BERK, 0, -.080, z + .001, 1.24, .25, plastica("panna", .6, .1))
    piatta("caffè · aperitivi", BERK, 0, -.300, z + .001, 1.00, .110, plastica("giallo", .6, .1))


@insegna("sogliano_elettrobuio")
def f():
    """Computer: lettere scatolate, metà accese e metà spente."""
    strada((3.2, 1.1), sole=.55, cielo=.6, alone=.30)
    n = plastica("nero")
    z = pannello(rett(2.94, .52, .01), liscio((.05, .052, .058), .4, .3, .2), .020, .008, y=.10)
    x = -1.36
    for k, (l_, w) in enumerate(zip("ELETTROBUIO", (.232, .215, .232, .232, .232, .245, .275, .255, .255, .110, .275))):
        if k not in (3, 7, 8, 9, 10):
            scatolate(l_, ARCHIVO, x + w / 2 * 1.06, .100, z, w - .030, .27, "limone", n, .055, .95)
        else:
            scritta(l_, ARCHIVO, x + w / 2 * 1.06, .100, z, w - .030, .27, n, d=.055, grasso=.007)
            scritta(l_, ARCHIVO, x + w / 2 * 1.06, .100, z + .053, w - .030, .27, liscio((.20, .19, .15), .4, .3, .3), d=.006, smusso=.001)
        x += w * 1.063
    piatta("computer · riparazioni", ARCHIVO, 0, -.320, .0008, 1.94, .145, n)


@insegna("sogliano_geltrude_gruv")
def f():
    """Bar: lettere grasse anni Settanta con tre contorni di colore uno dentro l'altro, tagliate a filo."""
    strada((3.2, 1.3))
    b = plastica("panna")
    aa = sposta(lettere(testo="Geltrude", font=SHRIK, larg=2.10, alt=.34, tondo=.001), -.18, .170) + sposta(lettere(testo="Gruv", font=SHRIK, larg=1.16, alt=.34, tondo=.001), .52, -.190)
    z = .010
    for m, c, d in ((.120, "cacao", .020), (.080, "terracotta", .014), (.042, "ocra", .012)):
        for q in margine(aa, m, .03, unione=True):
            if area(q) > .03:
                sagomato([q], d, pittura(c, .2, lucido=.4), z, .004)
        z += d - .001
    sagomato(aa, .0010, b, z + .0004, .0002)
    piatta("cocktail", RIGHTEOUS, -1.38, -.300, .0008, .84, .135, plastica("cacao"), ancora="s")
    piatta("aperitivi", RIGHTEOUS, -1.38, -.475, .0008, .84, .135, plastica("cacao"), ancora="s")


@insegna("sogliano_il_delfino")
def f():
    """Lavanderia: bolle di plexiglas chiaro sul fondo blu e il delfino bianco."""
    strada((3.2, 1.2), alone=.04)
    z = luminosa(rett(2.80, .92, .46), "azzurro", plastica("bianco"), .11, .75, bordo=.026, tubi_=2)
    for x, y, q in ((-1.18, .20, .070), (-1.24, -.08, .100), (-.58, .34, .050), (1.20, .10, .095), (1.10, -.24, .055), (1.00, .33, .060), (-.98, -.33, .050)):
        sagomato([poligono(40, q), poligono(40, q * .88)], .0008, plastica("celeste"), z, .0001, x, y)
        sagomato([ovale(q * .26, q * .13)], .0008, plastica("bianco"), z, .0001, x - q * .38, y + q * .42, 40)
    figura_("dolphin", -.86, .02, z + .001, .50, plastica("bianco"))
    piatta("Il Delfino", PACIFICO, .32, .080, z + .001, 1.42, .34, plastica("bianco"))
    piatta("lavaggio · stiro", FREDOKA, .32, -.260, z + .001, 1.06, .125, plastica("limone"))


@insegna("sogliano_cristallo")
def f():
    """Bar: vetro sabbiato con le lettere trasparenti e le gocce del lampadario appese sotto."""
    strada((3.2, 1.4), alone=.10)
    o_ = metallo("ottone", .22, .1, .25)
    z = pannello(arcata(2.70, .50, .20), plexi((.72, .86, .88), .80), .016, .034, y=.12, smusso=.004)
    a = spostata(arcata(2.70, .50, .20), 0, .12)
    tubo([(x, y, .042) for x, y in a], .014, o_, True, False)
    piatta("Cristallo", PARISIENNE, 0, .180, z, 1.70, .37, plastica("notte"), grasso=.007)
    piatta("caffè in ghiaccio · latte di mandorla", MARCELLUS, 0, -.070, z, 2.10, .098, plastica("notte"), grasso=.003)
    ve = liscio((.60, .72, .78), .04, 1., 0)
    for k in range(19):
        x = -1.26 + .14 * k
        l_ = .10 + .16 * math.sin(math.pi * k / 18)
        tubo([(x, -.140, .042), (x, -.150 - l_, .042)], .0028, o_, morbido=False)
        O.tornito([(0, -.150 - l_), (.012, -.165 - l_), (.034, -.215 - l_), (.022, -.250 - l_), (0, -.262 - l_)], ve, x, 0, .042, "Y", 8)
        O.tornito([(0, -.150 - l_ * .5), (.014, -.164 - l_ * .5), (0, -.178 - l_ * .5)], ve, x, 0, .042, "Y", 8)


@insegna("noha_filone_vittorio")
def f():
    """Forno: tavola di noce col nome in oro e le spighe che fanno da corona, da ditta antica."""
    strada((3.2, 1.3))
    oro = metallo("oro", .3, .15, .4)
    z = quadro(2.88, 1.10, vero("smoked_walnut_veneer", 1.8, 0, luce=1.05, lucido=.3), vero("dark_wood", 1.6, 90, luce=.9), largo=.85, filo=oro)
    for s in (-1, 1):
        for g in (18, 52):
            a = lettere(figura="wheat", larg=.16, alt=.32, tondo=.0008)
            sagomato([spostata(q, s * (1.02 + (.04 if g > 40 else 0)), .02 + (-.14 if g > 40 else .06), -s * g) for q in a], .0008, oro, z, .0001)
    piatta("FILONE", CINZEL, 0, .200, z, 1.30, .195, oro, peso=900, spazio=.08)
    piatta("VITTORIO", CINZEL, 0, -.050, z, 1.56, .195, oro, peso=900, spazio=.08)
    piatta("puccia · pizzi · friselle", GREAT, 0, -.290, z, 1.36, .165, pittura("crema", .1), grasso=.003)


@insegna("noha_vossignoria")
def f():
    """Trattoria: solo il nome, in ferro battuto corsivo, staccato dal muro, col cappello a cilindro."""
    strada((3.2, 1.3))
    fe = metallo("ferro")
    scritta("Vossignoria", PARISIENNE, 0, .080, 0, 2.70, .50, fe, d=.014, stacco=.030, grasso=.012, distanziali=fe)
    figura_("top-hat", -1.20, .500, .030, .24, fe, gradi=14, d=.014)
    tubo([(-.92, -.265, .035), (0, -.285, .035), (.92, -.265, .035)], .009, fe)
    for s in (-1, 1):
        ricciolo(s * .92, -.215, .035, .050, 1.1, fe, .007, s, -90)
    piatta("antipasti · primi · dolci", PLAYFAIR, 0, -.420, .0008, 1.70, .130, plastica("nero"))


@insegna("noha_cornice")
def f():
    """Bar: una cornice d'oro vuota, col nome piccolo nell'angolo in basso, come la firma."""
    strada((3.2, 1.3))
    oro = metallo("oro", .3, .2, .5)
    z = quadro(2.90, 1.18, vero("plastered_wall", 1.4, tinge=(.10, .16, .18), forza=.9, luce=1.1), oro, largo=1.25)
    b = pittura("panna", .15)
    piatta("Cornice", DAFOE, .52, .030, z, 1.36, .36, b)
    piatta("cocktail · aperitivi", PLAYFAIR, .52, -.260, z, 1.20, .110, oro)
    figura_("martini", -.80, .0, z, .36, oro)


costruisci_tutte()
