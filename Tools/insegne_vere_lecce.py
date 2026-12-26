"""Le insegne dei negozi di Lecce, col metodo nuovo: una funzione per insegna (attrezzi in insegne_officina.py e insegne_sagome.py).

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


@insegna("lecce_vecchia_edicola_cremonesini")
def f():
    """Edicola: la testata di lamiera verde del chiosco, col bordo a merletto."""
    strada((3.2, 1.46))
    v, oro = pittura("bosco", .4, lucido=.5), pittura("oro", .25, lucido=.4)
    denti = [(1.42 - .1578 * (k + .5) + .079 * math.cos(math.pi * i / 8), -.30 - .11 * math.sin(math.pi * i / 8)) for k in range(18) for i in range(9)]
    pannello([(-1.42, -.30), (-1.42, .16)] + [(1.42, .16), (1.42, -.30)] + denti, v, .016, .040)
    pannello(spostata(lunetta(1.70, .42), 0, .37), v, .016, .040, orlo=oro, largo=.016, alto=.008)
    scatola(2.94, .050, .075, oro, 0, .165, .012, .010)
    piatta("VECCHIA EDICOLA", LIMELIGHT, 0, .285, .0570, 1.10, .115, oro)
    piatta("CREMONESINI", LIMELIGHT, 0, -.045, .0570, 2.46, .27, pittura("crema", .2))
    piatta("giornali · riviste", LIMELIGHT, 0, -.270, .0570, .90, .085, oro)


@insegna("lecce_arvino")
def f():
    """Bar: l'etichetta di una bottiglia di vino, di carta pesante, coi quattro angoli morsi."""
    strada((3.2, 1.1))
    b = pittura("bordeaux", .15)
    z = pannello(scavata(2.60, .92, .13), pittura("crema", .1, lucido=0, sporco=.45), .012, .012, filo=b, dentro=.035, spesso=.012)
    piatta("ARVINO", YESEVA, 0, .075, z, 1.86, .30, b, spazio=.06)
    piatta("caffè · aperitivi", PLAYBALL, 0, -.195, z, 1.06, .130, pittura("nero", .1))
    for s in (-1, 1):
        figura_("grapes", s * 1.10, .06, z, .19, b)


@insegna("lecce_madis")
def f():
    """Abbigliamento: l'etichetta cucita dentro il cappotto, ingrandita dieci volte."""
    strada((3.2, 1.2))
    filo = plastica("panna", .7, 0)
    z = pannello(rotta(2.62, .86, .003, .05, 9), stoffa("nero", .22), .012, .008, smusso=.003)
    cuciti([(-1.25, -.375), (1.25, -.375)], filo, z)
    cuciti([(-1.25, .375), (1.25, .375)], filo, z)
    piatta("Madis", PARISIENNE, 0, .060, z + .001, 1.62, .46, plastica("panna", .7, 0), grasso=.006)
    piatta("MODA DONNA · UOMO", MARCELLUS, 0, -.255, z + .001, 1.36, .090, plastica("salmone", .7, 0), spazio=.14, grasso=.004)


@insegna("lecce_loiagono")
def f():
    """Gioielleria: marmo verde lucido e lettere d'ottone lontane una dall'altra."""
    strada((3.2, 1.2))
    o_ = metallo("ottone", .2, .1, .2)
    scatola(2.90, .84, .035, marmo((.020, .075, .050), (.22, .32, .26)), 0, 0, .010, .003)
    scritta("LOIAGONO", CINZEL, 0, .075, .045, 2.42, .25, o_, d=.018, spazio=.16, peso=800, smusso=.002)
    scatola(.9, .006, .004, o_, 0, -.135, .045, .001)
    piatta("oro · argento", CINZEL, 0, -.255, .0454, 1.10, .105, pittura("crema", 0), peso=800)


@insegna("lecce_tobacco_bottega")
def f():
    """Tabacchi: la fascetta del sigaro, rossa e oro, con le due ali."""
    strada((3.2, 1.05))
    oro = metallo("oro", .3, .1, .4)
    a = fusa(rett(2.90, .40, .01), ovale(.92, .46, esp=.85), tondo=.03)
    z = pannello(a, pittura("carminio", .35, lucido=.5), .014, .014, orlo=oro, largo=.018, alto=.006)
    sagomato([ovale(.80, .36, esp=.85), ovale(.785, .345, esp=.85)], .0008, oro, z, .0001)
    piatta("TOBACCO", VAST, 0, .095, z, 1.16, .19, oro)
    piatta("BOTTEGA", ABRIL, 0, -.115, z, .86, .135, pittura("crema", .2))
    for x, t in ((-1.17, "sali e"), (1.17, "tabacchi")):
        piatta(t, ABRIL, x, 0, z, .42, .105, pittura("crema", .2))
    for y in (-.265, .265):
        sagomato(stella(0, y, .038, 5, .42, 90), .0008, oro, z, .0001)


@insegna("lecce_giuli_ss")
def f():
    """Bar: la tazzina vista dall'alto, col cuore nella schiuma, e il nome scritto sul muro."""
    strada((3.2, 1.2))
    por, caf = liscio(col("bianco"), .12, .9, .1), liscio((.21, .085, .030), .25, .6, 0)
    for r_, z, m, d in ((.46, .010, por, .020), (.30, .030, por, .050), (.262, .0815, caf, .0008)):
        sagomato([poligono(90, r_)], d, m, z, .006, -1.02, 0)
    sagomato([rett(.20, .085, .040), rett(.12, .035, .015)], .020, por, .050, .006, -.665, .0)
    for k, c in enumerate(((.55, .33, .16), (.93, .84, .70))):
        figura_("hearts", -1.02, -.005, .0826 + .001 * k, .30 - .09 * k, liscio(c, .3, .3, 0))
    piatta("Giuli'ss", LECKERLI, .52, .080, .0008, 1.92, .42, plastica("marrone"))
    piatta("caffè · cornetti · pasticciotti", FREDOKA, .52, -.310, .0008, 1.80, .115, plastica("marrone"))


@insegna("lecce_palmieli")
def f():
    """Bar anni Sessanta: la tavola storta color turchese, con la palma e la stellina."""
    strada((3.2, 1.4))
    a = curva([(-1.42, .10), (-1.20, .52), (-.40, .42), (.50, .30), (1.36, .44), (1.44, .02), (1.20, -.46), (.30, -.42), (-.60, -.52), (-1.28, -.40)], True)
    z = pannello(a, pittura("acqua", .4, lucido=.5), .028, orlo=metallo("cromo", .2, .2, .2), largo=.020, alto=.010)
    figura_("palm-tree", -1.02, .030, z, .56, pittura("panna", .2))
    piatta("Palmieli", YESTER, .28, .030, z + .001, 1.70, .42, pittura("panna", .15), gradi=3)
    piatta("caffè · cornetti · pasticciotti", RIGHTEOUS, .26, -.285, z, 1.62, .092, pittura("limone", .15))
    sagomato(stella(1.18, .26, .085, 4, .25, 90), .0008, pittura("limone", .15), z, .0001)


@insegna("lecce_saromi")
def f():
    """Ottico: la tabella per la vista, accesa: il nome rimpicciolisce lettera dopo lettera."""
    strada((3.2, 1.1), alone=.04)
    z = cassonetto_(2.90, .92, col("bianco"), metallo("alluminio"), 0, 0, forza=.85, tubi_=2)
    x = -1.28
    for l_, h_ in zip("SAROMI", (.56, .48, .41, .35, .295, .25)):
        w = {"M": 1.10, "I": .34, "O": 1.0}.get(l_, .84) * h_
        piatta(l_, MONT, x + w / 2, -.29 + h_ / 2 + .03, z, w, h_, plastica("nero"))
        x += w + .085
    scatola(2.60, .010, .0008, plastica("rosso"), 0, -.300, z, 0)
    piatta("occhiali · lenti", MONT, 1.28, .28, z, .92, .105, plastica("nero"), ancora="d")


@insegna("lecce_la_tipoglafia")
def f():
    """Ristorante: manifesto stampato coi caratteri di legno, nero sopra rosso e un po' fuori posto."""
    strada((3.2, 1.3))
    carta = pittura("sabbia", 0, lucido=0, ruvido=.8, sporco=.45)
    z = pannello(rotta(2.80, 1.08, .003, .1, 4), carta, .006, .012, smusso=.001)
    n, r_ = sbiadito(col("nero"), col("sabbia"), .20), sbiadito(col("rosso"), col("sabbia"), .20)
    piatta("LA", ABRIL, -1.135, .215, z, .40, .27, r_)
    piatta("STAMPERIA", ANTON, .245, .165, z, 2.12, .46, r_)
    piatta("STAMPERIA", ANTON, .230, .180, z + .001, 2.12, .46, n)
    for y, h_ in ((-.150, .030), (-.440, .012)):
        scatola(2.56, h_, .0008, n, 0, y, z, 0)
    piatta("cucina salentina", RYE, 0, -.300, z, 1.60, .150, r_)


@insegna("lecce_il_panettiere")
def f():
    """Forno: una pagnotta di legno, coi tagli sopra."""
    strada((3.2, 1.1))
    z = pannello(ovale(1.40, .46, esp=.80), pittura("ocra", .45, legno=True, sotto=(.30, .14, .05)), .050, smusso=.018)
    for x in (-1.13, -.95, .95, 1.13):
        sagomato([spostata(ovale(.030, .24), x, .0, -16)], .0008, pittura("crema", .3, legno=True), z, .0001)
    piatta("Il Panettiere", BERK, 0, .055, z, 1.56, .26, pittura("cacao", .2))
    piatta("pane · friselle · pizzi", BERK, 0, -.195, z, 1.08, .105, pittura("cacao", .15))


@insegna("lecce_citta_del_luna")
def f():
    """Giocattoli: la mezza luna accesa e le lettere colorate che le stanno accanto."""
    strada((3.2, 1.4), sole=.7, cielo=.75, alone=.15)
    ang = [math.radians(58 + 244 * k / 40) for k in range(41)]
    a = [(-.94 + .54 * math.cos(t), .54 * math.sin(t)) for t in ang]
    dentro = [(-.94 + .20 + .455 * math.cos(math.radians(263 - 166 * k / 40)), .45 * math.sin(math.radians(263 - 166 * k / 40))) for k in range(41)]
    luminosa(a + dentro, "giallo", plastica("bianco"), .10, .95, bordo=.020)
    figura_("sitting-dog", -.80, -.12, .012, .30, plastica("notte"), d=.03)
    cc = ("rosso", "azzurro", "verde", "arancio", "fucsia")
    for t, x, y, h_ in (("CITTÀ", -.30, .34, .27), ("DELLA", 1.17, .30, .135), ("LUNA", -.20, -.12, .36)):
        if t == "DELLA":
            piatta(t, TITAN, x, y, .0008, None, h_, plastica("notte"))
            continue
        for k, l_ in enumerate(t):
            scritta(l_, TITAN, x + .13 + k * h_ * (.80 if t == "CITTÀ" else 1.02) - (.03 if l_ in "I" else 0), y + (.02 if k % 2 else -.02), 0, None, h_ * (1.22 if l_ == "À" else 1), plastica(cc[k % 5]), d=.040, gradi=5 if k % 2 else -4)
    piatta("giochi · giocattoli", FREDOKA, .42, -.475, .0008, 1.40, .120, plastica("notte"))


@insegna("lecce_mardinucci_laboratory")
def f():
    """Gelateria: tre palle di gelato accese, pistacchio, fragola e crema, e il nastro di cioccolato."""
    strada((3.2, 1.3), alone=.05)
    for x, c in ((-.82, "menta"), (.82, "limone"), (0, "rosa")):
        luminosa(poligono(80, .54 if x == 0 else .50), c, plastica("bianco"), .100 if x else .125, .80, x=x, y=.045 if x == 0 else .02)
    z = pannello(onda(2.90, .44, .022, 1.5), plastica("cacao", .2, .6), .020, .142, smusso=.006, y=-.02)
    g = lambda x, y: (x, y + .022 * math.sin(2 * math.pi * 1.5 * x / 2.9))
    piatta("Mardinucci", LOBSTER, 0, .050, z, 1.80, .28, plastica("panna"), piega=g)
    piatta("LABORATORY", MONT, 0, -.182, z, 1.30, .066, plastica("rosa"), spazio=.24, piega=g)
    piatta("gelati · spumoni", FREDOKA, 0, -.375, .1395, .78, .095, plastica("cacao"))


@insegna("lecce_da_michere")
def f():
    """Trattoria: il piatto da portata ovale, bianco col filo blu."""
    strada((3.2, 1.3))
    blu, b = liscio(col("blu"), .15, .8, .1), liscio(col("bianco"), .12, .9, .25)
    sagomato([ovale(1.40, .56)], .040, b, .010, .016)
    sagomato([ovale(1.34, .515), ovale(1.315, .495)], .0008, blu, .0504, .0001)
    sagomato([ovale(1.13, .385), ovale(1.05, .335)], .008, b, .0495, .003)
    for k in range(28):
        t = 2 * math.pi * k / 28
        sagomato([ovale(.034, .013)], .0008, blu, .0504, .0001, 1.225 * math.cos(t), .445 * math.sin(t), math.degrees(t) + 40)
    piatta("da Michere", LECKERLI, 0, .055, .0504, 1.44, .26, blu)
    piatta("cucina salentina", PLAYBALL, 0, -.190, .0504, .84, .110, blu)


@insegna("lecce_cittatino")
def f():
    """Bar: il pannello della linea dell'autobus: le fermate sono caffè, cornetti e pasticciotti."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .05), pittura("bianco", .3, lucido=.6), .014, .020)
    scatola(2.78, .46, .0008, pittura("arancio", .3, lucido=.6), 0, .21, z, 0)
    piatta("CITTADINO", MONT, 0, .210, z + .001, 2.36, .27, pittura("bianco", .2))
    scatola(2.10, .022, .0008, pittura("ardesia", .15), 0, -.145, z, 0)
    for x, t in ((-1.02, "caffè"), (0, "cornetti"), (1.02, "pasticciotti")):
        sagomato([poligono(40, .055)], .0008, pittura("ardesia", .15), z + .0004, .0001, x, -.145)
        sagomato([poligono(40, .034)], .0008, pittura("bianco", .15), z + .0012, .0001, x, -.145)
        piatta(t, MONT, x, -.320, z, None, .105, pittura("ardesia", .15))


@insegna("lecce_felice_shop")
def f():
    """Casalinghi: un sorriso giallo largo tre metri."""
    strada((3.2, 1.2))
    f_ = lambda x: -.46 + .34 * (x / 1.42) ** 2
    xs = [-1.42 + 2.84 * k / 50 for k in range(51)]
    alt_ = lambda x: .50 - .24 * (abs(x) / 1.42) ** 3
    z = pannello([(x, f_(x)) for x in xs] + [(x, f_(x) + alt_(x)) for x in xs[::-1]], plastica("giallo", .2, .6), .035, smusso=.012)
    for x in (-.62, .62):
        pannello(ovale(.075, .115), plastica("nero", .2, .6), .035, smusso=.012, x=x, y=.42)
    piatta("FELICE SHOP", FREDOKA, 0, -.170, z, 2.02, .25, plastica("nero"), piega=lambda x, y: (x, y + .34 * (x / 1.42) ** 2))
    piatta("casalinghi · regali", FREDOKA, 0, .215, .0008, 1.24, .115, plastica("marrone"))


@insegna("lecce_molo")
def f():
    """Bar: quattro bandiere da segnale stese su una cima, una lettera per bandiera."""
    strada((3.2, 1.4))
    corda = vero("rough_linen", .10, tinge=(.62, .50, .30), forza=.5, luce=1.2)
    cima = lambda x: .54 - .10 * (1 - (x / 1.5) ** 2)
    tubo([(-1.5 + .2 * k, cima(-1.5 + .2 * k), .030) for k in range(16)], .012, corda)
    for k, (l_, a, b_) in enumerate(zip("MOLO", ("blu", "giallo", "rosso", "bianco"), ("bianco", "notte", "bianco", "blu"))):
        x = -1.02 + .68 * k
        y = cima(x) - .345
        z = pannello(onda(.60, .62, .010, 1, 20, k), stoffa(a), .006, .020, smusso=.002, x=x, y=y)
        piatta(l_, STAAT, x, y, z, None, .43, stoffa(b_), grasso=.004)
        for dx in (-.27, .27):
            tubo([(x + dx, y + .30, .026), (x + dx, cima(x + dx), .030)], .005, corda, morbido=False)
    z = pannello(rett(1.50, .17, .02), pittura("panna", .5, legno=True), .018, .010, y=-.50)
    piatta("caffè · aperitivi", STAAT, 0, -.50, z, 1.16, .105, pittura("blu", .3), spazio=.06)


@insegna("lecce_mario_mossa_gioierriere")
def f():
    """Gioielleria di una volta: vetro nero verniciato dal rovescio, con la foglia d'oro."""
    strada((3.2, 1.3))
    oro = metallo("oro", .22, .05, .3)
    z = quadro(2.86, 1.06, liscio((.012, .012, .015), .06, 1., .2), vero("lacquered_cherry_wood", 1.8, 90, luce=.75, lucido=.4), largo=.75)
    piatta("Mario Mosca", GREAT, 0, .100, z, 1.94, .42, oro, grasso=.007)
    piatta("GIOIELLIERE", CINZEL, 0, -.165, z, 1.36, .115, oro, spazio=.18, peso=800)
    for s in (-1, 1):
        scatola(.52, .005, .0008, oro, s * .82, -.325, z, 0)
    piatta("oro · argento", CINZEL, 0, -.325, z, .74, .078, oro, peso=800)


@insegna("lecce_tarallucci_e_mosto")
def f():
    """Idee regalo: il pacco di carta marrone, col nastro rosso e il fiocco vero."""
    strada((3.2, 1.3))
    ros = stoffa("rosso", .25, .1)
    z = pannello(rett(2.80, 1.00, .01), pittura("tortora", 0, lucido=0, ruvido=.8, sporco=.4), .060, .010, smusso=.008, y=-.04)
    scatola(.17, 1.02, .003, ros, -1.02, -.04, z, .001)
    scatola(2.82, .10, .003, ros, 0, .30, z + .001, .001)
    for g in (28, 152):
        a = curva([(0, 0), (.16, .10), (.30, .11), (.33, 0), (.30, -.10), (.16, -.09)], True)
        sagomato([spostata(a, -1.02, .30, g)], .035, ros, z + .004, .015)
    O.borchia(-1.02, .30, z + .036, .050, ros)
    n = plastica("nero", .7, 0)
    piatta("Tarallucci", LOBSTER, .20, .060, z + .001, 1.60, .30, n)
    piatta("e Mosto", LOBSTER, .20, -.225, z + .001, None, .22, n)
    piatta("idee regalo", FREDOKA, .20, -.440, z + .001, .78, .092, ros)


@insegna("lecce_rivendita_tabacchi_22")
def f():
    """Tabacchi: l'ovale di smalto di una volta, col numero della rivendita in mezzo."""
    strada((3.2, 1.3))
    b = pittura("panna", .3, lucido=.8, ruvido=.12)
    z = pannello(ovale(1.34, .58), pittura("notte", .45, lucido=.8, ruvido=.12), .014, .014, filo=b, dentro=.028, spesso=.014)
    piatta("RIVENDITA TABACCHI", OSWALD, 0, .345, z, 1.62, .125, b, spazio=.10, piega=lambda x, y: (x, y - .13 * (x / .8) ** 2), peso=600)
    piatta("22", ABRIL, 0, -.030, z, None, .46, b)
    piatta("sali e tabacchi", OSWALD, 0, -.400, z, .86, .100, b, piega=lambda x, y: (x, y + .07 * (x / .5) ** 2), peso=600)
    for s in (-1, 1):
        sagomato(stella(s * .82, -.03, .085, 5, .42, 90), .0008, b, z, .0001)


@insegna("lecce_sartolia")
def f():
    """Sartoria: il metro giallo, coi centimetri e il puntale di ottone."""
    strada((3.2, 1.0))
    n = plastica("nero", .5)
    z = pannello(rett(2.86, .64, .004), pittura("giallo", .15, lucido=.3, ruvido=.4), .012, .012, smusso=.002)
    for k in range(1, 57):
        x = -1.43 + .05 * k
        for s in (-1, 1):
            h_ = .11 if k % 10 == 0 else .075 if k % 5 == 0 else .045
            scatola(.007, h_, .0008, n, x, s * (.32 - h_ / 2), z, 0)
        if k % 10 == 0:
            piatta(str(k // 10), OSWALD, x - .045, .245, z, None, .075, plastica("rosso", .5))
    for s in (-1, 1):
        scatola(.10, .67, .020, metallo("ottone"), s * 1.43, 0, .010, .004)
    piatta("SARTORIA", OSWALD, 0, .025, z, 1.90, .27, n, spazio=.12, peso=700)
    piatta("moda donna · uomo", OSWALD, 0, -.420, .0008, 1.06, .095, n, spazio=.06)


@insegna("lecce_carmelo_tigre")
def f():
    """Gioielleria: lastra d'ottone, con le strisce della tigre di smalto nero che entrano dai lati."""
    strada((3.2, 1.3))
    n, o_ = liscio((.014, .013, .013), .12, .9, .05), metallo("ottone", .22, .15, .3)
    z = pannello(rett(2.84, 1.00, .02), o_, .020, .020, smusso=.003)
    for s in (-1, 1):
        for k, (y, l_, h_) in enumerate(((.40, .36, .075), (.23, .52, .095), (.04, .40, .080), (-.14, .55, .095), (-.33, .38, .080))):
            a = [(1.42, y + h_ / 2), (1.42 - l_ * .5, y + h_ * .42), (1.42 - l_, y - .04), (1.42 - l_ * .45, y - h_ * .40), (1.42, y - h_ / 2)]
            sagomato([[(s * px, py) for px, py in curva(a, False)]], .0008, n, z, .0001)
    figura_("tiger-head", 0, .290, z, .28, n)
    piatta("CARMELO TIGRE", CINZEL, 0, -.030, z, 1.72, .185, n, peso=900)
    piatta("oro · argento", CINZEL, 0, -.270, z, .86, .090, n, peso=800)


@insegna("lecce_benalte")
def f():
    """Bar degli artisti: la tela bianca con tre pennellate, e il nome dipinto sopra."""
    strada((3.2, 1.3))
    z = pannello(rett(2.72, 1.04, .004), vero("rough_linen", .30, tinge=(.88, .85, .78), forza=.95, luce=1.95, sporco=.15), .045, .008, smusso=.004)
    r = random.Random(4)
    for k, (c, y, x0, x1, g) in enumerate((("giallo", .20, -1.12, .72, .17), ("azzurro", -.02, -.80, 1.14, .19), ("rosso", -.24, -1.05, .30, .15))):
        su = [(x0 + (x1 - x0) * i / 40, y + .030 * math.sin(i * .16 + k) + g / 2 + r.uniform(-.008, .008)) for i in range(41)]
        giu = [(px + r.uniform(-.05, .05) * (i in (0, 40)), py - g + r.uniform(-.010, .010)) for i, (px, py) in enumerate(su)]
        sagomato([giu + su[::-1]], .0012, liscio(col(c), .35, .3, 0), z + .0008 * k, .0003)
    piatta("Bell'Arte", KAUSHAN, 0, .040, z + .004, 1.90, .42, plastica("nero", .5))
    piatta("caffè · aperitivi", KAUSHAN, .74, -.400, z + .004, .84, .115, plastica("nero", .5))


@insegna("lecce_montbranc")
def f():
    """Accessori: il corpo lucido di una stilografica, coi tre anelli d'oro."""
    strada((3.2, 1.0))
    oro = metallo("oro", .18, .05, .2)
    a = max(margine([rett(2.90, .56, .26)], 0, .01), key=len)
    z = pannello(a, liscio((.010, .009, .012), .05, 1., .05), .060, .010, smusso=.028)
    for x, w in ((.82, .022), (.88, .055), (.94, .022)):
        scatola(w, .575, .008, oro, x, 0, z - .001, .003)
    piatta("Montbranc", PARISIENNE, -.28, .015, z, 1.66, .36, oro, grasso=.006)
    piatta("accessori moda", MARCELLUS, -.28, -.415, .0008, 1.06, .100, plastica("nero"), spazio=.12, grasso=.002)


@insegna("lecce_doppiozelo")
def f():
    """Ristorante: il sacco della farina, con lo zero zero stampato."""
    strada((3.2, 1.4))
    ros, blu = sbiadito(col("rosso"), (.80, .74, .60), .22), sbiadito(col("blu"), (.80, .74, .60), .22)
    a = curva([(-1.30, -.52), (0, -.55), (1.30, -.52), (1.40, -.40), (1.36, 0), (1.40, .38), (1.32, .53), (0, .50), (-1.32, .53), (-1.40, .38), (-1.36, 0), (-1.40, -.40)], True)
    z = pannello(a, vero("rough_linen", .24, tinge=(.80, .72, .55), forza=.9, luce=1.9, sporco=.3), .050, .006, smusso=.022)
    cuciti([(-1.28, .455), (0, .435), (1.28, .455)], plastica("rosso", .7, 0), z)
    for x in (-1.02, 1.02):
        figura_("wheat", x, -.03, z, .20, blu, alt=.44)
    piatta("DOPPIO", STAAT, -.52, .165, z, .74, .25, blu)
    piatta("ZERO", STAAT, .52, .165, z, .62, .25, blu)
    piatta("00", ABRIL, 0, -.175, z, .66, .40, ros)
    piatta("cucina", STAAT, -.60, -.210, z, .46, .110, ros)
    piatta("salentina", STAAT, .62, -.210, z, .52, .110, ros)


@insegna("lecce_cone_vuoi")
def f():
    """Rosticceria: ogni lettera è una piastra diversa, di colore, forma e carattere."""
    strada((3.2, 1.3))
    lett = (("C", ABRIL, "rosso", "panna", "r"), ("O", BUNGEE, "giallo", "nero", "t"), ("M", RYE, "bosco", "crema", "s"), ("E", LOBSTER, "panna", "azzurro", "r"),
            ("V", STAAT, "arancio", "nero", "e"), ("U", GOTICO, "nero", "panna", "s"), ("O", TITAN, "fucsia", "limone", "t"), ("I", BLACKOPS, "azzurro", "bianco", "r"))
    for k, (l_, fo, a, b_, f_) in enumerate(lett):
        x, y, g = -1.31 + .355 * k + (.13 if k > 3 else 0), .12 + (.035 if k % 2 else -.03), (-6, 4, -2, 7, -4, 3, 0, -5)[k]
        p = {"r": rett(.33, .44, .015), "t": poligono(40, .195), "s": scavata(.33, .42, .05), "e": poligono(6, .20, 30)}[f_]
        z = pannello(p, pittura(a, .3, lucido=.4), .018, .010 + .006 * (k % 2), x=x, y=y, gradi=g)
        piatta(l_, fo, x, y, z, None, .25, pittura(b_, .15), gradi=g)
    z = pannello(rett(2.20, .20, .02), pittura("bianco", .3, lucido=.4), .014, .010, y=-.36, gradi=-1)
    piatta("pizze · rustici · panzerotti", CAVEAT, 0, -.36, z, 1.94, .125, pittura("nero", .15), gradi=-1)


@insegna("lecce_de_lucie")
def f():
    """Borse: una cintura di cuoio con la fibbia, e il nome impresso in oro."""
    strada((3.2, 1.0))
    cuoio, oro = vero("brown_leather", .55, tinge=(.42, .17, .06), forza=.6, luce=1.25, lucido=.3), metallo("oro", .22, .1, .3)
    a = [(-1.38, -.23), (1.20, -.23), (1.46, 0), (1.20, .23), (-1.38, .23)]
    z = pannello(max(margine([a], 0, .02), key=len), cuoio, .022, .014, smusso=.006)
    b = max(margine([a], -.032, .02), key=len)
    cuciti(b + b[:1], plastica("crema", .7, 0), z, .045)
    sagomato([rett(.40, .66, .06), rett(.27, .53, .03)], .028, oro, .032, .008, -1.17, 0)
    tubo([(-1.32, 0, .058), (-1.17, .0, .066), (-1.0, 0, .058)], .013, oro)
    for x in (.98, 1.12, 1.26):
        sagomato([poligono(24, .019)], .0008, liscio((.02, .012, .008), .8, 0), z, .0001, x, 0)
    piatta("De Lucie", PLAYFAIR, .02, .0, z, 1.50, .23, oro)
    piatta("borse · accessori", PLAYFAIR, 0, -.375, .0008, 1.12, .110, plastica("cacao"))


@insegna("lecce_du_paleil_au_meme")
def f():
    """Abbigliamento: due cartelli gemelli, uguali in tutto tranne la parola."""
    strada((3.2, 1.1))
    for s, t, c in ((-1, "DU PALEIL", "lilla"), (1, "AU MÊME", "lilla")):
        z = pannello(scavata(1.40, .58, .09), pittura(c, .25, lucido=.3), .022, .012, filo=pittura("viola", .1), dentro=.030, spesso=.010, x=s * .75, y=.10)
        piatta(t, YESEVA, s * .75, .10 if s < 0 else .115, z, 1.12 if s < 0 else 1.06, .19 if s < 0 else .235, pittura("viola", .1))
    piatta("moda donna · uomo", YESEVA, 0, -.375, .0008, 1.36, .115, plastica("viola"))


@insegna("lecce_conat_city")
def f():
    """Supermercato: la versione cittadina del cassonetto basso: verde, col riquadro «city»."""
    strada((3.2, .95), alone=.04)
    z = cassonetto_(2.92, .66, col("verde"), metallo("alluminio"), 0, 0, forza=.70, tubi_=2)
    b = plastica("bianco")
    piatta("conat", COMFORTAA, -1.30, .010, z, 1.20, None, b, ancora="s")
    scatola(.86, .56, .0008, plastica("arancio"), .40, 0, z, 0)
    piatta("city", COMFORTAA, .40, .015, z + .001, .66, None, b)
    piatta("spesa di", COMFORTAA, .885, .075, z, None, .092, b, ancora="s")
    piatta("tutti i giorni", COMFORTAA, .885, -.075, z, .47, None, b, ancora="s")


@insegna("lecce_vodafon")
def f():
    """Telefonia: le tacche del segnale accese, che crescono, e il nome a lettere scatolate."""
    strada((3.2, 1.2), alone=.05)
    for k in range(5):
        h_ = .16 + .14 * k
        luminosa(rett(.115, h_, .025), "lilla" if k < 4 else "arancio", plastica("viola"), .075, .85, bordo=.012, x=-1.36 + .165 * k, y=-.30 + h_ / 2)
    scatolate("Vodafon", FREDOKA, .46, .055, 0, 1.86, .42, "viola", plastica("bianco"), .07, .85)
    piatta("telefonia · internet", FREDOKA, .46, -.375, .0008, 1.36, .115, plastica("viola"))


@insegna("lecce_united_colors_of_benettone")
def f():
    """Abbigliamento: sette pezze di stoffa cucite insieme, e il nome su una striscia bianca."""
    strada((3.2, 1.3))
    for k, c in enumerate(("rosso", "arancio", "giallo", "verde", "azzurro", "viola", "fucsia")):
        x = -1.23 + .41 * k
        z = pannello(rotta(.425, 1.02, .003, .08, k), stoffa(c, .22, .15), .010 + .002 * (k % 2), .010, smusso=.003, x=x)
        if k:
            cuciti([(x - .195, -.49), (x - .195, .49)], plastica("panna", .7, 0), .0225, .048)
    z = pannello(rett(2.36, .40, .004), stoffa("bianco", .20, .1), .006, .0225, smusso=.002)
    cuciti([(-1.15, -.175), (1.15, -.175), (1.15, .175), (-1.15, .175), (-1.15, -.175)], plastica("nero", .7, 0), z, .048)
    piatta("BENETTONE", PAYTONE, 0, .055, z + .001, 1.84, .18, plastica("nero", .7, 0))
    piatta("moda donna · uomo", FREDOKA, 0, -.108, z + .001, 1.04, .080, plastica("nero", .7, 0))


@insegna("lecce_mondadoro_bookstore")
def f():
    """Libreria: una fila di dorsi sullo scaffale: nove libri, nove lettere."""
    strada((3.2, 1.3))
    oro, r = metallo("oro", .3, .1, .4), random.Random(12)
    legno_ = vero("dark_wood", 1.8)
    scatola(2.94, .055, .130, legno_, 0, -.365, .0, .006)
    x = -1.38
    for k, l_ in enumerate("MONDADORO"):
        w, h_ = (.33, .29, .30, .28, .30, .28, .29, .30, .31)[k], (.80, .72, .86, .70, .76, .84, .72, .80, .74)[k]
        c = ("bordeaux", "bosco", "notte", "terracotta", "petrolio", "carminio", "marrone", "blu", "oliva")[k]
        g = -5 if k == 8 else 0
        z = pannello(rett(w - .012, h_, .012), vero("brown_leather", .45, 30 * k, tinge=col(c), forza=.85, luce=1.5, lucido=.25), .085, .010, smusso=.014, x=x + w / 2 + (.035 if g else 0), y=-.337 + h_ / 2 + (.012 if g else 0), gradi=g)
        for y in (-.27, h_ - .43):
            scatola(w - .03, .014, .003, oro, x + w / 2 + (.035 if g else 0) - math.radians(g) * -y * (g != 0), y, z - .001, .001, g)
        piatta(l_, CINZEL, x + w / 2 + (.035 if g else 0), -.337 + h_ / 2 + .01, z, None, .215, oro, peso=800, gradi=g)
        x += w
    piatta("libri · eventi", CINZEL, 0, -.520, .0008, 1.16, .110, plastica("cacao"), peso=800)


@insegna("lecce_max_go")
def f():
    """Abbigliamento: due lastre tagliate in diagonale, nera e arancione."""
    strada((3.2, 1.1))
    b = plastica("bianco")
    z = pannello([(-1.46, -.36), (.38, -.36), (.62, .36), (-1.46, .36)], pittura("nero", .1, ruvido=.45), .022, .012, smusso=.002)
    piatta("MAX&", RACING, -.44, .015, z, 1.62, .42, b)
    z = pannello([(.44, -.36), (1.46, -.36), (1.46, .36), (.68, .36)], pittura("arancio", .1), .022, .012, smusso=.002)
    piatta("GO.", RACING, 1.04, .015, z, .66, .42, b)
    piatta("MODA DONNA · UOMO", MONT, -1.44, -.450, .0008, 1.26, .078, plastica("nero"), ancora="s", spazio=.12)


@insegna("lecce_tum")
def f():
    """Telefonia: tre tamburi accesi che battono, uno più forte dell'altro."""
    strada((3.2, 1.44), alone=.06)
    for l_, x, r_, c in (("T", -.98, .34, "azzurro"), ("U", -.16, .42, "azzurro"), ("M", .86, .54, "azzurro")):
        z = luminosa(poligono(90, r_), c, plastica("bianco"), .10, .75, bordo=.030, x=x, y=.14)
        for k in (.90, .80):
            sagomato([poligono(90, r_ * k), poligono(90, r_ * k - .008)], .0008, plastica("celeste"), z, .0001, x, .14)
        piatta(l_, BOWLBY, x, .14, z, None, r_ * .82, plastica("bianco"))
    piatta("telefonia · internet", FREDOKA, -.62, -.545, .0008, 1.46, .140, plastica("blu"))


@insegna("lecce_sommy_bono")
def f():
    """Abbigliamento anni Sessanta: ovale rosa e lettere a cinque righe, psichedeliche."""
    strada((3.2, 1.3), alone=.05)
    z = luminosa(ovale(1.42, .54, esp=.72), "cipria", metallo("cromo", .2, .2, .2), .11, .82, bordo=.032)
    for t, x, y, w in (("SOMMY", -.02, .180, 1.96), ("BONO", -.02, -.140, 1.44)):
        piatta(t, MONOTON, x, y, z, w, .30, plastica("carminio"), grasso=.0015)
    piatta("moda donna · uomo", RIGHTEOUS, 0, -.400, z, 1.16, .092, plastica("carminio"))


@insegna("lecce_clai")
def f():
    """Supermercato: quattro lettere scatolate grosse e gialle su una sbarra rossa."""
    strada((3.2, 1.2), alone=.06)
    scatola(2.70, .22, .030, pittura("rosso", .2, lucido=.4), 0, -.385, .010, .004)
    scatolate("CLAI", TITAN, 0, .115, 0, 2.20, .62, "giallo", plastica("rosso"), .10, .95)
    piatta("spesa di tutti i giorni", FREDOKA, 0, -.385, .0408, 1.70, .125, plastica("bianco"))


@insegna("lecce_rucgo")
def f():
    """Ottico: cinque lenti colorate che si accavallano, una lettera per lente."""
    strada((3.2, 1.1))
    for k, (l_, c) in enumerate(zip("RUCGO", ("celeste", "salmone", "limone", "menta", "lilla"))):
        x = -1.08 + .54 * k
        z = .030 + .018 * (k % 2)
        sagomato([poligono(80, .34)], .010, plexi(col(c), .55), z, .004, x, .07)
        sagomato([poligono(80, .352), poligono(80, .334)], .018, plastica("nero", .3, .5), z - .004, .004, x, .07)
        scritta(l_, MONT, x, .07, .0165 + z, None, .30, plastica("nero"), d=.010)
    piatta("occhiali · lenti", MONT, 0, -.420, .0008, 1.20, .115, plastica("nero"))


@insegna("lecce_golosita_del_salentu")
def f():
    """Prodotti tipici: il tagliere d'ulivo, col manico e il buco, marchiato a fuoco."""
    strada((3.2, 1.2))
    a = fusa(spostata(rett(2.30, .92, .10), -.27, 0), spostata(rett(.70, .24, .11), 1.10, 0), tondo=.06)
    legno_, buio = vero("oak_veneer_01", 1.1, 0, luce=1.35, sporco=.35), sbiadito((.022, .009, .004), (.34, .20, .09), .04)
    sagomato([a, spostata(poligono(30, .055), 1.30, 0)[::-1]], .045, legno_, .010, .012)
    z = .0556
    sagomato([spostata(rett(2.14, .76, .06), -.27, 0), spostata(rett(2.115, .735, .05), -.27, 0)], .0008, buio, z, .0001)
    piatta("Golosità", LOBSTER, -.27, .170, z, 1.50, .32, buio)
    piatta("del Salentu", LOBSTER, .06, -.080, z, 1.06, .18, buio)
    piatta("prodotti tipici", FREDOKA, -.27, -.275, z, 1.04, .100, buio)


@insegna("lecce_rebirth34")
def f():
    """Abbigliamento: lamiera da container, con la scritta a stampino spruzzata sopra."""
    strada((3.2, 1.2))
    ondulata(2.86, .96, pittura("petrolio", .65, lucido=.15, sporco=.6), 0, 0, .012, .095, .012)
    piatta("REBIRTH", BLACKOPS, -.42, .075, .0385, 1.66, .34, sbiadito(col("bianco"), col("petrolio"), .22))
    piatta("34", BLACKOPS, .98, .075, .0385, .72, .54, sbiadito(col("arancio"), col("petrolio"), .22))
    piatta("moda donna · uomo", BLACKOPS, -.42, -.250, .0385, 1.44, .115, sbiadito(col("bianco"), col("petrolio"), .15))


@insegna("lecce_san_carrino")
def f():
    """Pizzeria: l'edicola del santo, celeste coi bordi dorati; il santo è un cane."""
    strada((3.2, 1.46))
    oro = metallo("oro", .3, .1, .4)
    z = pannello(rett(2.86, .56, .02), pittura("blu", .4, legno=True), .028, .010, filo=oro, dentro=.030, spesso=.008, y=-.28)
    for s in (-1, 1):
        piatta("SAN" if s < 0 else "CARLINO", CINZEL, -.90 if s < 0 else .91, -.215, z, .58 if s < 0 else .92, .20, pittura("giallo", .2), peso=900)
        piatta("pizze · rustici" if s < 0 else "panzerotti", FREDOKA, -.90 if s < 0 else .88, -.430, z, .86 if s < 0 else .78, .100, pittura("crema", .2))
    z = pannello(arcata(.74, .86, .28), pittura("celeste", .35, lucido=.4), .055, .010, orlo=oro, largo=.040, alto=.018, y=-.10)
    n = pittura("cacao", .15)
    figura_("sitting-dog", 0, -.150, z, .42, n)
    sagomato([ovale(.125, .036), ovale(.100, .020)], .006, oro, z + .010, .002, .03, .215, 6)
    for k in range(9):
        a_ = math.radians(20 + 140 * k / 8)
        sagomato(stella(.27 * math.cos(a_), .165 + .20 * math.sin(a_), .020, 5, .42, 90), .0008, oro, z, .0001)


@insegna("lecce_fuscinoi")
def f():
    """Rosticceria di corsa: il cartello della curva pericolosa, coi galloni gialli."""
    strada((3.2, 1.2))
    g_, n = pittura("giallo", .4, lucido=.5), pittura("nero", .35, lucido=.5)
    z = pannello(rett(2.90, .86, .04), n, .012, .020, filo=g_, dentro=.022, spesso=.012)
    for k in range(3):
        x = .74 + .24 * k
        sagomato([[(x - .16, -.33), (x - .02, -.33), (x + .16, 0), (x - .02, .33), (x - .16, .33), (x + .02, 0)]], .0008, g_, z, .0001)
    piatta("Fusci Fusci", BANGERS, -.45, .090, z, 1.64, .36, g_, gradi=2)
    piatta("pizze · rustici · panzerotti", FREDOKA, -.45, -.245, z, 1.60, .100, pittura("bianco", .2))
    viti(2.72, .70, z - .001, metallo("ferro"))


@insegna("lecce_branc_du_nil")
def f():
    """Abbigliamento: il pilone di un tempio egizio, intonaco sabbia, blu e oro."""
    strada((3.2, 1.3))
    oro, blu = pittura("oro", .3, lucido=.4), pittura("blu", .3)
    a = [(-1.44, -.50), (1.44, -.50), (1.30, .30), (-1.30, .30)]
    z = pannello(a, vero("sandstone_cracks", 1.2, tinge=(.76, .62, .38), forza=.8, luce=1.2, sporco=.4), .040, .010, smusso=.006)
    pannello([(-1.46, .30), (1.46, .30), (1.40, .54), (-1.40, .54)][::1], pittura("blu", .4, lucido=.3), .060, .010, smusso=.008)
    for k in range(29):
        scatola(.048, .20, .001, oro if k % 2 else pittura("terracotta", .3), -1.33 + .095 * k, .42, .0706, 0)
    piatta("Branc du Nil", POIRET, 0, -.020, z, 2.16, .34, blu, grasso=.010)
    piatta("moda donna · uomo", MARCELLUS, 0, -.330, z, 1.24, .100, pittura("terracotta", .2), grasso=.003)


@insegna("lecce_wycon_cosmedics")
def f():
    """Cosmetici: la scatola degli ombretti aperta, con dieci cialde colorate."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .10), liscio((.018, .017, .020), .18, .9, .05), .050, .010, smusso=.014)
    for k, c in enumerate(("cipria", "rosa", "salmone", "fucsia", "carminio", "viola", "lilla", "celeste", "acqua", "ocra")):
        x = -1.215 + .27 * k
        sagomato([poligono(50, .112), poligono(50, .100)], .006, metallo("cromo", .2, .1, .1), z - .001, .002, x, -.300)
        sagomato([poligono(50, .100)], .003, liscio(col(c), .85, .05, .1), z, .001, x, -.300)
    piatta("WICOM", ITALIANA, -1.32, .165, z, 1.30, .28, plastica("bianco"), ancora="s", grasso=.006)
    piatta("COSMETICS", ITALIANA, .10, .165, z, 1.22, None, plastica("rosa"), ancora="s", grasso=.003)
    piatta("cosmesi · profumi", MARCELLUS, 1.32, -.045, z, .88, .088, plastica("bianco"), ancora="d", grasso=.002)


@insegna("lecce_301mila")
def f():
    """Ristorante: il contachilometri, coi rulli dei numeri uno accanto all'altro."""
    strada((3.2, 1.3))
    n, cr = liscio((.014, .014, .015), .3, .6, .1), metallo("cromo", .18, .15, .2)
    sagomato([rett(2.88, .92, .12), rett(2.66, .70, .06)], .070, cr, .010, .012, 0, .08)
    scatola(2.70, .74, .012, n, 0, .08, .008, .001)
    for k, l_ in enumerate("301MILA"):
        x = -1.08 + .36 * k
        rosso_ = k > 2
        scatola(.345, .67, .030, liscio(col("rosso" if rosso_ else "panna"), .4, .3, .2), x, .08, .021, .010)
        piatta(l_, OSWALD, x, .08 + (.035 if k == 5 else 0), .0518, None, .33, plastica("nero" if not rosso_ else "bianco", .4), peso=700)
    piatta("cucina salentina", OSWALD, 0, -.500, .0008, 1.16, .115, plastica("nero"), spazio=.06, peso=600)


@insegna("lecce_tezenys")
def f():
    """Abbigliamento: un pezzo di campo da tennis visto dall'alto, con le righe e la pallina."""
    strada((3.2, 1.2))
    b = pittura("bianco", .35, lucido=.1)
    z = pannello(rett(2.86, 1.00, .01), pittura("terracotta", .55, lucido=.05, ruvido=.7, sporco=.5), .018, .012)
    for w, h_, x, y in ((2.70, .024, 0, .415), (2.70, .024, 0, -.415), (.024, .85, -1.34, 0), (.024, .85, 1.34, 0), (2.70, .016, 0, .275), (2.70, .016, 0, -.275), (.016, .55, .86, 0), (.48, .016, 1.10, 0)):
        scatola(w, h_, .0008, b, x, y, z, 0)
    piatta("TEZENYS", RACING, -.24, .075, z, 1.92, .28, b)
    sagomato([poligono(50, .080)], .040, liscio((.70, .85, .06), .8, .05, .1), z, .036, 1.10, .13)
    piatta("moda donna · uomo", RACING, -.24, -.175, z, 1.30, .100, b)


@insegna("lecce_habaianas")
def f():
    """Scarpe e borse: una tavola da surf dipinta a strisce."""
    strada((3.2, 1.1))
    a = [(1.45 * math.cos(t), .40 * math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t))) for t in (2 * math.pi * k / 120 for k in range(120))]
    z = pannello(a, liscio(col("giallo"), .12, .9, .15), .045, .010, smusso=.018)
    dentro = lambda x: .385 * (1 - (x / 1.45) ** 2) ** .625
    for x, w, c in ((-1.02, .09, "verde"), (-.90, .045, "arancio"), (.90, .045, "arancio"), (1.02, .09, "verde")):
        y0, y1 = dentro(x - w / 2), dentro(x + w / 2)
        sagomato([[(x - w / 2, -y0), (x + w / 2, -y1), (x + w / 2, y1), (x - w / 2, y0)]], .0008, liscio(col(c), .12, .9, .1), z, .0001)
    piatta("Habaianas", PACIFICO, 0, .045, z, 1.50, .40, liscio(col("blu"), .12, .9, .1))
    piatta("scarpe · borse", FREDOKA, 0, -.255, z, .82, .095, liscio(col("rosso"), .12, .9, .1))


@insegna("lecce_64_osteria_contemporanea")
def f():
    """Osteria moderna: la scacchiera col 64, e accanto una lastra grigia quasi vuota."""
    strada((3.2, 1.2))
    legno1, legno2 = vero("dark_wood", .8, 0, luce=.8), vero("oak_veneer_01", .8, 0, luce=1.5)
    for i in range(8):
        for j in range(8):
            scatola(.119, .119, .030, (legno1, legno2)[(i + j) % 2], -1.38 + .12 * i, -.42 + .12 * j, .010, .002)
    pannello(poligono(70, .41), plastica("panna", .3, .5), .008, .0405, smusso=.003, x=-.96)
    scritta("64", MONT, -.96, 0, .050, .60, .36, plastica("rosso", .3, .5), d=.022)
    z = pannello(rett(1.86, .96, .004), liscio(col("ardesia"), .55, .1, .3), .022, .010, smusso=.002, x=.50)
    piatta("osteria", JOSEFINO, -.30, .215, z, 1.02, None, plastica("bianco"), ancora="s")
    piatta("contemporanea", JOSEFINO, -.30, -.040, z, 1.58, None, plastica("bianco"), ancora="s")
    piatta("cucina salentina", JOSEFINO, -.30, -.330, z, .96, .100, plastica("limone"), ancora="s")


@insegna("lecce_fasdweb")
def f():
    """Telefonia: una ragnatela di tondino bianco tesa nell'angolo di una lastra blu."""
    strada((3.2, 1.3))
    b = plastica("bianco", .3, .5)
    z = pannello(rett(2.86, 1.06, .04), pittura("blu", .2, lucido=.5), .020, .012)
    cx, cy = 1.41, .51
    raggi = [180, 199, 218, 236, 253, 270]
    for g in raggi:
        l_ = min(1.05, .99 / max(.001, abs(math.sin(math.radians(g)))))
        tubo([(cx - .01, cy - .01, z + .008), (cx + l_ * math.cos(math.radians(g)), cy + l_ * math.sin(math.radians(g)), z + .004)], .0055, b, morbido=False)
    for r_ in (.26, .46, .68, .92):
        p = []
        for g0, g1 in zip(raggi, raggi[1:]):
            for i in range(7):
                g, t = g0 + (g1 - g0) * i / 6, i / 6
                q = r_ * (1 - .16 * math.sin(math.pi * t))
                p.append((cx + q * math.cos(math.radians(g)), cy + q * math.sin(math.radians(g)), z + .006))
        tubo(p, .0048, b, morbido=False)
    piatta("FASDWEB", AUDIO, -1.32, -.025, z, 1.86, .30, plastica("limone"), ancora="s")
    piatta("telefonia · internet", AUDIO, -1.30, -.335, z, 1.36, .105, b, ancora="s")
    figura_("spider-alt", .84, .10, z + .010, .22, plastica("nero"), d=.006)


@insegna("lecce_a_rona_l_osteria")
def f():
    """Osteria: ovale di lamiera dentro la cornice di ferro battuto, coi riccioli ai lati."""
    strada((3.2, 1.3))
    f_ = metallo("ferro")
    z = pannello(ovale(1.02, .50), pittura("crema", .5, sporco=.5), .010, .030, smusso=.002)
    tubo([(1.03 * math.cos(t), .51 * math.sin(t), .034) for t in (2 * math.pi * k / 70 for k in range(70))], .016, f_, True, False)
    for s in (-1, 1):
        for v in (-1, 1):
            ricciolo(s * 1.24, v * .20, .034, .165, 1.3, f_, .011, -s * v, 180 if s > 0 else 0)
        O.borchia(s * 1.06, 0, .040, .030, f_)
        tubo([(s * 1.06, 0, .034), (s * 1.48, 0, .034)], .011, f_, morbido=False)
    piatta("Aroma", LOBSTER, 0, .150, z, 1.02, .28, pittura("carminio", .3))
    piatta("d'Osteria", LOBSTER, 0, -.110, z, 1.12, .20, pittura("carminio", .3))
    piatta("cucina salentina", PLAYFAIR, 0, -.300, z, .86, .092, pittura("nero", .2))


@insegna("lecce_vestobazzo")
def f():
    """Gioielleria: i rombi del costume di Arlecchino, smaltati in nero, oro e rosso."""
    strada((3.2, 1.3))
    m = [liscio(col(c), .15, .8, .1) for c in ("carminio", "nero", "petrolio", "ocra")]
    pannello(rett(2.88, 1.02, .006), metallo("oro", .25, .1, .3), .020, .010, smusso=.002)
    for i in range(-9, 10):
        for j in range(-3, 4):
            if (i + j) % 2:
                continue
            x, y, a, b_ = i * .16, j * .17, .150, .160
            p = [(x - a, y), (x, y - b_), (x + a, y), (x, y + b_)]
            p = [(max(-1.425, min(1.425, px)), max(-.495, min(.495, py))) for px, py in p]
            if max(q[0] for q in p) - min(q[0] for q in p) > .05 and max(q[1] for q in p) - min(q[1] for q in p) > .05:
                sagomato([p], .003, m[(i * 3 + j) // 2 % 4], .0300, .001)
    z = pannello(cartiglio(2.10, .56), pittura("panna", .1, lucido=.4), .014, .034, orlo=metallo("oro", .25, .1, .3), largo=.014, alto=.008)
    piatta("Vestobazzo", MOLLE, 0, .055, z, 1.66, .30, plastica("nero"))
    piatta("oro · argento", MARCELLUS, 0, -.175, z, .78, .085, plastica("carminio"), grasso=.003)


@insegna("lecce_primatonna")
def f():
    """Scarpe: un nastro di raso rosa che fa un'onda larga tutta la vetrina."""
    strada((3.2, 1.4))
    raso, raso2 = liscio((.86, .42, .46), .28, .8, 0), liscio((.55, .20, .24), .35, .6, 0)
    for s in (-1, 1):
        pannello([(s * x, y) for x, y in ((1.02, -.34), (1.48, -.42), (1.36, -.20), (1.48, .02), (1.02, .06))][::s], raso2, .008, .006, smusso=.003)
    z = pannello(nastro(2.44, .44, .0, .12), raso, .020, .024, smusso=.008, y=-.08)
    p = lambda x, y: (x, y + .12 * (1 - (2 * x / 2.44) ** 2) - .10)
    piatta("Prima Ballerina", PARISIENNE, 0, .015, z, 2.06, .31, plastica("panna"), piega=p, grasso=.006)
    figura_("ballerina-shoes", 0, .415, .0008, .27, plastica("carminio"), d=.004)
    piatta("scarpe · borse", PLAYFAIR, 0, -.470, .0008, .96, .105, plastica("carminio"))


@insegna("lecce_alcot")
def f():
    """Abbigliamento: l'etichetta di cuoio cucita sul denim dei pantaloni, coi rivetti di rame."""
    strada((3.2, 1.2))
    filo = plastica("ocra", .7, 0)
    z = pannello(rotta(2.86, 1.02, .004, .05, 6), stoffa((.045, .085, .19), .16, .4), .014, .010, smusso=.004)
    for y in (.44, .40, -.44, -.40):
        cuciti([(-1.40, y), (1.40, y)], filo, z)
    z = pannello(rett(2.10, .60, .03), vero("brown_leather", .5, tinge=(.50, .24, .09), forza=.5, luce=1.5), .012, z)
    b = rett(2.02, .52, .02)
    cuciti(b + b[:1], plastica("panna", .7, 0), z)
    buio = plastica("crema", .7, 0)
    piatta("ALCOT", ALFA, 0, .060, z, 1.42, .28, buio, spazio=.08)
    piatta("moda donna · uomo", ALFA, 0, -.170, z, 1.30, .092, buio)
    for x in (-1.24, 1.24):
        O.borchia(x, .22, .0245, .034, metallo("rame"))
        O.borchia(x, -.22, .0245, .034, metallo("rame"))


@insegna("lecce_yamamai")
def f():
    """Abbigliamento: lacca nera, il sole rosso acceso e il nome a pennello."""
    strada((3.2, 1.05), sole=.7, cielo=.75, alone=.18)
    z = pannello(rett(2.90, .74, .01), liscio((.014, .012, .013), .10, .9, .05), .030, .010, smusso=.004)
    LUCI.append(sagomato([poligono(90, .40)], .020, luce("rosso", 1.1), .044, .004, -.98, 0))
    piatta("Yamamai", KNEWAVE, .10, .050, .0650, 2.06, .40, plastica("panna"))
    piatta("moda donna · uomo", MARCELLUS, .42, -.265, z, 1.30, .088, plastica("panna"), grasso=.002, spazio=.06)


@insegna("lecce_salmoilaghi_vigano")
def f():
    """Ottico: due lastre di vetro satinato, una per socio, tenute dalla & rossa."""
    strada((3.2, 1.1))
    blu, cr = plastica("petrolio"), metallo("cromo", .2, .1, .1)
    for x, w, t, lw in ((-.60, 1.72, "SALMOILAGHI", 1.36), (.99, .96, "VIGANÒ", .72)):
        sagomato([rett(w, .56, .02)], .010, plexi((.80, .92, .93), .60), .040, .002, x, .09)
        for sx in (-1, 1):
            for sy in (-1, 1):
                O.borchia(x + sx * (w / 2 - .055), .09 + sy * .225, .050, .015, cr)
        piatta(t, MARCELLUS, x - (.05 if x < 0 else -.05), .085 + (.025 if x > 0 else 0), .0505, lw, None, blu, grasso=.004)
    sagomato([poligono(60, .175)], .024, plastica("rosso", .2, .6), .052, .006, .385, .09)
    piatta("&", DMSERIF, .385, .09, .0765, None, .22, plastica("bianco"))
    piatta("occhiali · lenti", MARCELLUS, 0, -.370, .0008, 1.16, .115, blu, grasso=.003)


@insegna("lecce_aw_officina")
def f():
    """Abbigliamento da lavoro: lamiera zincata coi bulloni e le strisce gialle e nere del pericolo."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .01), metallo("alluminio", .4, .6, .8), .010, .024, smusso=.002)
    g_, n = pittura("giallo", .45, sporco=.4), pittura("nero", .4)
    scatola(2.70, .13, .0008, g_, 0, -.385, z, 0)
    for k in range(14):
        x = -1.30 + .20 * k
        sagomato([[(max(-1.35, x - .10), -.45), (min(1.35, x), -.45), (min(1.35, x + .10), -.32), (max(-1.35, x), -.32)]], .0008, n, z + .0008, .0001)
    piatta("AW", STAAT, -.99, .095, z, .66, .52, n)
    piatta("OFFICINA", STAAT, .34, .165, z, 1.78, .36, n, spazio=.02)
    piatta("moda donna · uomo", STAAT, .34, -.150, z, 1.50, .120, n, spazio=.05)
    for x in (-1.36, 1.36):
        for y in (-.24, .42):
            bullone(x, y, z - .001, .022, metallo("ferro"))


@insegna("lecce_robe_di_kabba")
def f():
    """Abbigliamento: una gruccia di legno larga come la vetrina, col cartello appeso."""
    strada((3.2, 1.46))
    legno_ = vero("lacquered_cherry_wood", 1.4, 90, luce=1.05, lucido=.4)
    su = [(-1.40, -.02), (-1.02, .16), (-.50, .36), (0, .46), (.50, .36), (1.02, .16), (1.40, -.02)]
    a = curva(su, False)[::-1] + [(-1.44, -.10)] + curva([(-1.34, -.14), (-.96, .02), (-.46, .18), (0, .24), (.46, .18), (.96, .02), (1.34, -.14)], False) + [(1.44, -.10)]
    pannello(a, legno_, .060, .010, smusso=.022)
    cr = metallo("cromo", .2, .2, .2)
    tubo([(0, .44, .045), (0, .53, .045), (.055, .575, .045), (.085, .635, .045), (.045, .690, .045), (-.02, .690, .045), (-.06, .650, .045)], .011, cr)
    for x in (-.80, .80):
        tubo([(x, .10, .04), (x, -.10, .04)], .006, cr, morbido=False)
    z = pannello(rett(2.20, .54, .02), pittura("panna", .3, legno=True), .024, .028, filo=pittura("carminio", .2), dentro=.028, spesso=.008, y=-.36)
    piatta("Robe di Kabba", OLEO, 0, -.300, z, 1.86, .24, pittura("carminio", .2))
    piatta("moda donna · uomo", OLEO, 0, -.515, z, 1.04, .092, pittura("nero", .15))


@insegna("lecce_rinascinento")
def f():
    """Abbigliamento: il foglio di uno studio, col cerchio e il quadrato tracciati a sanguigna."""
    strada((3.2, 1.4))
    s_, n = sbiadito((.42, .13, .06), (.70, .56, .34), .12), sbiadito((.12, .055, .03), (.70, .56, .34), .10)
    z = pannello(rotta(2.82, 1.16, .009, .05, 8), pittura((.70, .55, .33), 0, lucido=0, ruvido=.85, sporco=.7), .005, .012, smusso=.001)
    for r_ in (.46,):
        sagomato([poligono(90, r_, 0), poligono(90, r_ - .007)], .0008, s_, z, .0001, -.90, .02)
    q = .39
    for a, b_ in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q)), ((-.52, 0), (.52, 0)), ((0, -.52), (0, .52)), ((-q, -q), (q, q)), ((-q, q), (q, -q))):
        sagomato(striscia([a, ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2), b_], .0055), .0008, s_, z + .0003, .0001, -.90, .02)
    figura_("butterfly", -.90, .02, z + .0008, .50, n)
    piatta("Il", CINZEL, -.26, .300, z, None, .150, n, ancora="s", peso=700)
    piatta("RINASCIMENTO", CINZEL, .53, .045, z, 1.58, .175, n, peso=800)
    piatta("moda donna · uomo", GREAT, .53, -.260, z, 1.40, .160, s_, grasso=.003)


@insegna("lecce_la_dimora_del_tarallino")
def f():
    """Prodotti tipici: il piatto di ceramica col galletto, appeso al muro, e due tavolette di legno."""
    strada((3.2, 1.4))
    cer, blu, ver = liscio(col("panna"), .12, .9, .3), liscio(col("blu"), .15, .8, .1), liscio(col("verde"), .15, .8, .1)
    sagomato([poligono(90, .56)], .035, cer, .010, .014, -.90, 0)
    sagomato([poligono(90, .40), poligono(90, .385)], .0008, blu, .0454, .0001, -.90, 0)
    for k in range(20):
        t = 2 * math.pi * k / 20
        sagomato([poligono(16, .026)], .0008, blu if k % 2 else ver, .0454, .0001, -.90 + .475 * math.cos(t), .475 * math.sin(t))
    figura_("rooster", -.90, 0, .0454, .52, blu)
    legno_ = pittura("panna", .5, legno=True)
    for y, h_, w, t, a, g in ((.19, .34, 1.66, "La Dimora", .23, 0), (-.17, .30, 1.72, "del Tarallino", .20, 0)):
        z = pannello(rett(w, h_, .02), legno_, .028, .010, x=.58, y=y)
        piatta(t, LOBSTER, .58, y - .005, z, w - .28, a, pittura("blu", .2))
    piatta("prodotti tipici", LOBSTER, .58, -.440, .0008, .94, .125, plastica("bosco"))


@insegna("lecce_al_fanfurra")
def f():
    """Trattoria: il gonfalone di stoffa a quarti, giallo e rosso, con le tre punte in basso."""
    strada((3.2, 1.46))
    oro = metallo("oro", .3, .1, .4)
    tubo([(-1.46, .60, .05), (1.46, .60, .05)], .018, vero("dark_wood", .8), morbido=False)
    for x in (-1.46, 1.46):
        O.tornito([(0, -.045), (.030, -.030), (.040, 0), (.030, .030), (0, .045)], oro, x, .60, .05, "X", 24)
    p = lambda x: -.42 - .16 * abs(math.cos(math.pi * 1.5 * x / 1.38))
    xs = [-1.38 + 2.76 * k / 60 for k in range(61)]
    ros, gia = stoffa("carminio", .22), stoffa("ocra", .22)
    for i, (a, b_) in enumerate(((-1.38, -.46), (-.46, .46), (.46, 1.38))):
        qs = [x for x in xs if a - 1e-6 <= x <= b_ + 1e-6]
        qs = [a] + [x for x in qs if a + .01 < x < b_ - .01] + [b_]
        sagomato([[(x, p(x)) for x in qs] + [(b_, .59), (a, .59)]], .010, (ros, gia, ros)[i], .030, .002)
    z = .0412
    for x in (-.92, .92):
        figura_("lion", x, .425, z, .30, oro)
    piatta("AL", META, 0, .400, z, None, .140, plastica("carminio"))
    scatola(2.76, .37, .004, stoffa("nero", .22), 0, .075, z + .0012, .001)
    piatta("FANFULLA", META, 0, .080, z + .0056, 2.30, .23, oro)
    piatta("cucina", META, 0, -.225, z, None, .110, plastica("carminio"), grasso=.003)
    piatta("salentina", META, 0, -.355, z, None, .110, plastica("carminio"), grasso=.003)


@insegna("lecce_pulred_pork")
def f():
    """Panini: il maiale al neon rosa sui mattoni neri, coi tagli segnati."""
    strada((3.2, 1.3), sole=.25, cielo=.30, esposizione=0, alone=.75, notte=True)
    nero = pittura("nero", .25, lucido=.4)
    r = random.Random(3)
    for j in range(8):
        for i in range(-6, 7):
            x0, x1 = max(-1.46, i * .25 + (.125 if j % 2 else 0) - .12), min(1.46, i * .25 + (.125 if j % 2 else 0) + .12)
            if x1 - x0 > .03:
                scatola(x1 - x0, .125, .030 + r.uniform(0, .004), nero, (x0 + x1) / 2, -.47 + .134 * j, .008, .004)
    neon_figura("pig", -.88, .02, .105, .92, (1, .10, .30), .0085)
    scritta_neon("Pulled", PACIFICO, .56, .200, .105, 1.24, (1, .62, .34), .0095)
    scritta_neon("PORK", COMFORTAA, .62, -.160, .105, 1.10, (1, .012, .02), .0100)
    scritta_neon("pizze · rustici · panzerotti", COMFORTAA, 0, -.460, .095, 1.90, (1, .62, .34), .0048)


@insegna("lecce_jorry_roger")
def f():
    """Bar: la bandiera nera, strappata, inchiodata al muro."""
    strada((3.2, 1.4))
    r = random.Random(21)
    su = [(-1.40 + .1 * k, .52 + .020 * math.sin(k * .7)) for k in range(29)]
    dx = [(1.40 + r.uniform(-.09, .04), .44 - .075 * k) for k in range(13)]
    giu = [(1.38 - .1 * k, -.50 + .020 * math.sin(k * .7) + r.uniform(-.012, .012)) for k in range(28)]
    z = pannello([q for q in (su + dx + giu)[::-1]], stoffa((.022, .021, .022), .20, .6), .010, .010, smusso=.003)
    b = sbiadito(col("crema"), col("nero"), .20)
    figura_("skull-crossed-bones", -.86, .02, z, .82, b)
    piatta("JOLLY", SANCREEK, .46, .220, z, 1.24, .30, b)
    piatta("ROGER", SANCREEK, .46, -.115, z, 1.30, .30, b)
    piatta("caffè · aperitivi", SANCREEK, .46, -.370, z, 1.06, .100, sbiadito(col("giallo"), col("nero"), .15))
    for x in (-1.32, 0, 1.30):
        O.borchia(x, .48, z, .018, metallo("ottone"))


@insegna("lecce_principe_di_quadri")
def f():
    """Idee regalo: una carta da gioco coricata, coi quadri rossi agli angoli."""
    strada((3.2, 1.3))
    ros, n = plastica("rosso", .3, .5), plastica("nero", .3, .5)
    rombo = lambda a: [(-a * .74, 0), (0, -a), (a * .74, 0), (0, a)]
    z = pannello(rett(2.76, 1.08, .11), liscio(col("bianco"), .2, .7, .25), .016, .012)
    sagomato([rett(2.56, .88, .05), rett(2.545, .865, .045)], .0008, plastica("blu"), z, .0001)
    for s in (-1, 1):
        sagomato([rombo(.070)], .0008, ros, z, .0001, s * 1.14, -s * .130)
        piatta("P", ABRIL, s * 1.14, -s * .300, z, None, .170, ros, gradi=0 if s < 0 else 180)
    figura_("crown", 0, .300, z, .30, ros)
    piatta("Principe di Quadri", PLAYFAIR, 0, .035, z, 1.90, .22, n)
    piatta("idee regalo", PLAYFAIR, 0, -.245, z, .78, .110, ros)


costruisci_tutte()
