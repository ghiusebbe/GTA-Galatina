"""Le insegne dei paesi di mare (Gallipoli, Otranto, Leuca, le marine) e del Capo, col metodo nuovo: una funzione per insegna.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Attrezzi in insegne_officina.py e insegne_sagome.py. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


@insegna("gallipoli_cannedo")
def f():
    """Bar: canne legate in piedi, tagliate storte, e sopra il nome di legno bianco."""
    strada((3.2, 1.3))
    r = random.Random(7)
    c = [vero("oak_veneer_01", .5, 0, tinge=t, forza=.8, luce=1.3) for t in ((.62, .47, .20), (.52, .42, .18), (.70, .55, .28))]
    for k in range(66):
        x = -1.42 + .0437 * k
        tubo([(x, -.44 + r.uniform(-.05, .05), .030), (x + r.uniform(-.006, .006), .42 + r.uniform(-.10, .10), .030)], .0195, r.choice(c), morbido=False)
    corda = vero("rough_linen", .10, tinge=(.40, .28, .14), forza=.6)
    for y in (.27, -.29):
        tubo([(-1.46, y, .050), (1.46, y, .050)], .011, corda, morbido=False)
    scritta("Cannedo", AMATIC, 0, .010, .054, 1.76, .42, pittura("bianco", .5, legno=True), d=.022, grasso=.012)
    z = pannello(rett(1.90, .17, .01), pittura("bianco", .5, legno=True), .016, .054, y=-.42)
    piatta("caffè · cornetti · pasticciotti", AMATIC, 0, -.42, z, 1.60, .125, pittura("cacao", .2), grasso=.0025)


@insegna("gallipoli_la_penisora")
def f():
    """Ristorante: la carta nautica incorniciata, con la costa, le linee delle rotte e la rosa dei venti."""
    strada((3.2, 1.3))
    carta, seppia, blu = pittura((.78, .70, .52), 0, lucido=0, sporco=.6), sbiadito((.24, .13, .06), (.78, .70, .52), .1), sbiadito(col("petrolio"), (.78, .70, .52), .1)
    z = quadro(2.88, 1.12, carta, vero("lacquered_cherry_wood", 1.6, 90, luce=.8), largo=.7)
    cx, cy = .98, .02
    for k in range(16):
        g = math.radians(22.5 * k + 6)
        l_ = min(((1.32 - cx) if math.cos(g) > 0 else (cx + 1.32)) / max(.001, abs(math.cos(g))), .46 / max(.001, abs(math.sin(g))))
        sagomato(striscia([(cx, cy), (cx + l_ * .5 * math.cos(g), cy + l_ * .5 * math.sin(g)), (cx + l_ * math.cos(g), cy + l_ * math.sin(g))], .0028), .0008, seppia, z, .0001)
    figura_("compass", cx, cy, z + .001, .46, blu)
    costa = [(-1.32, -.10), (-1.10, -.20), (-.80, -.17), (-.50, -.27), (-.20, -.24), (.06, -.34), (.20, -.46)]
    sagomato([[(-1.32, -.47)] + [(.20, -.47)] + curva(costa, False)[::-1]], .0008, sbiadito(col("ocra"), (.78, .70, .52), .25), z + .0005, .0001)
    piatta("La Penisola", PLAYFAIR, -.40, .160, z + .002, 1.66, .29, blu)
    piatta("cucina salentina", GREAT, -.36, -.110, z + .002, 1.12, .155, seppia, grasso=.003)


@insegna("gallipoli_la_lampala_bandiera")
def f():
    """Ristorante: ovale di ferro blu mare, con la lampada dipinta e i raggi."""
    bandiera_(.9, 1.0)
    g_ = pittura("limone", .3)
    z = pannello(ovale(.42, .47), pittura("notte", .45, lucido=.5), .022, 0, orlo=metallo("ottone"), largo=.020, alto=.010)
    figura_("old-lantern", 0, .185, z, .22, g_)
    for k in range(9):
        a = math.radians(-10 + 25 * k)
        p, q = (.17 * math.cos(a), .19 + .17 * math.sin(a)), (.225 * math.cos(a), .19 + .215 * math.sin(a))
        sagomato(striscia([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], .010), .0008, g_, z, .0001)
    piatta("La Lampara", BERK, 0, -.120, z, .70, .145, pittura("crema", .2))
    piatta("cucina salentina", BERK, 0, -.255, z, .50, .062, g_)


@insegna("gallipoli_scanijadu")
def f():
    """Ristorante: tre tavole di una barca vecchia, ognuna col suo colore scrostato."""
    strada((3.2, 1.2))
    for y, c, x, w in ((.300, "azzurro", -.03, 2.84), (0, "panna", .05, 2.86), (-.300, "rosso", -.02, 2.76)):
        scatola(w, .285, .032, pittura(c, .75, legno=True, sporco=.5), x, y, .010, .006)
        for s in (-1, 1):
            for dy in (-.07, .07):
                O.borchia(x + s * (w / 2 - .07), y + dy, .041, .010, metallo("ferro"))
    piatta("SCANIJADU", KNEWAVE, 0, .030, .0428, 2.16, .43, pittura("notte", .45))
    piatta("cucina salentina", KNEWAVE, .10, -.305, .0428, 1.34, .130, pittura("panna", .35))


@insegna("gallipoli_pesce_flesco_da_amleto")
def f():
    """Trattoria di porto: la lavagna del pesce del giorno, col gesso e la lisca."""
    strada((3.2, 1.1))
    z = pannello(rett(2.86, .94, .01), vero("oak_veneer_01", 1.4, 90, luce=.9), .024, .010)
    z = pannello(rett(2.72, .80, .004), liscio((.026, .034, .032), .75, .05, .5), .001, z, smusso=.0002)
    g_, c = sbiadito((.88, .88, .84), (.03, .04, .036), .16), sbiadito((.55, .80, .95), (.03, .04, .036), .16)
    piatta("Pesce fresco", CAVEAT, -.42, .200, z, 1.62, .27, g_)
    piatta("da Amletu", CAVEAT, -.42, -.085, z, 1.40, .27, sbiadito((.98, .82, .25), (.03, .04, .036), .16))
    piatta("cucina salentina", CAVEAT, -.42, -.310, z, 1.10, .120, c)
    figura_("fishbone", .92, .02, z, .60, g_, gradi=0)


@insegna("gallipoli_la_palanza")
def f():
    """Ristorante di mare: un remo vero di traverso, e la rete con i sugheri sotto il nome."""
    strada((3.2, 1.3))
    corda = vero("rough_linen", .10, tinge=(.26, .40, .42), forza=.7)
    f_ = lambda x: .30 - .10 * math.sin(math.pi * (x + 1.4) / 2.8)
    g_ = lambda x: -.36 - .10 * math.sin(math.pi * (x + 1.4) / 2.8) + .03 * math.sin(4 * x)
    n, m = 23, 5
    p = lambda i, j: (-1.40 + 2.8 * i / n, f_(-1.4 + 2.8 * i / n) + (g_(-1.4 + 2.8 * i / n) - f_(-1.4 + 2.8 * i / n)) * j / m, .014)
    for i in range(n):
        for j in range(m):
            if (i + j) % 2 == 0:
                tubo([p(i, j), p(i + 1, j + 1)], .0036, corda, morbido=False)
            else:
                tubo([p(i + 1, j), p(i, j + 1)], .0036, corda, morbido=False)
    tubo([p(i, 0)[:2] + (.022,) for i in range(n + 1)], .010, vero("rough_linen", .10, tinge=(.66, .54, .34), forza=.5))
    for i in range(1, n, 3):
        x, y, _ = p(i, 0)
        O.tornito([(0, -.05), (.032, -.045), (.036, 0), (.032, .045), (0, .05)], pittura("terracotta", .5), x, y, .034, "X", 20)
    scritta("LA PARANZA", STAAT, 0, -.035, .030, 2.44, .34, pittura("bianco", .5, legno=True), d=.030, spazio=.03)
    z = pannello(rett(1.44, .18, .01), pittura("petrolio", .5, legno=True), .016, .024, y=-.44)
    piatta("cucina salentina", STAAT, 0, -.44, z, 1.14, .110, pittura("crema", .2), spazio=.05)


@insegna("gallipoli_pozzo_greca_caffe")
def f():
    """Bar: fascia di maiolica con la greca blu sopra e sotto."""
    strada((3.2, 1.2))
    b, blu = liscio(col("panna"), .13, .9, .3), liscio(col("blu"), .15, .8, .1)
    for k in range(6):
        scatola(.474, .96, .022, b, -1.195 + .478 * k, 0, .010, .006)
    z = .0326
    for y, s in ((.360, 1), (-.360, -1)):
        for k in range(14):
            x = -1.33 + .2046 * k
            q = [(-.095, -.055), (-.095, .055), (.060, .055), (.060, -.022), (-.018, -.022), (-.018, .012)]
            o = [(x + px, y + s * py) for px, py in q]
            for a, c in zip(o, o[1:]):
                scatola(abs(a[0] - c[0]) + .017, abs(a[1] - c[1]) + .017, .0008, blu, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, z, 0)
            scatola(.205, .017, .0008, blu, x, y - s * .055, z, 0)
    piatta("POZZO GRECO", META, 0, .070, z, 2.20, .24, blu)
    piatta("caffè · cornetti · pasticciotti", META, 0, -.170, z, 1.90, .110, blu)


@insegna("gallipoli_bijonto")
def f():
    """Gioielleria: velluto blu nella cornice d'oro, e il nome in corsivo di metallo."""
    strada((3.2, 1.2))
    oro = metallo("oro", .2, .1, .3)
    z = quadro(2.70, .98, stoffa((.020, .030, .10), .12, .1), oro, largo=.8)
    scritta("Bijonto", PARISIENNE, 0, .040, z, 1.66, .46, oro, d=.014, grasso=.009, smusso=.003)
    piatta("oro · argento", MARCELLUS, 0, -.290, z + .002, .84, .080, oro, grasso=.003)


@insegna("gallipoli_da_erio")
def f():
    """Trattoria: la tavola celeste e gialla di un gozzo, con la prua a punta."""
    strada((3.2, 1.05))
    a = curva([(-1.42, .36), (-1.36, -.10), (-1.10, -.40)], False) + curva([(.70, -.40), (1.12, -.20), (1.46, .42)], False)
    z = pannello(a, pittura("celeste", .6, legno=True), .036)
    for y, h_, c in ((.295, .075, "giallo"), (.215, .040, "rosso")):
        x0, x1 = -1.40 + (.012 if y < .25 else 0), 1.36 if y > .25 else 1.31
        scatola(x1 - x0, h_, .014, pittura(c, .5, legno=True), (x0 + x1) / 2, y, z - .002, .004)
    piatta("DA ERIO", ALFA, -.12, -.040, z, 1.56, .29, pittura("blu", .3), spazio=.05)
    piatta("cucina salentina", ALFA, -.12, -.290, z, 1.14, .095, pittura("blu", .3))


@insegna("gallipoli_aperitivi_di_frutti_di_ocean")
def f():
    """Crudi di mare: il vassoio di zinco col ghiaccio, le ostriche e il cartellino."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, .98, .12), metallo("alluminio", .32, .3, .5), .040, .010, orlo=metallo("alluminio", .25, .2, .3), largo=.030, alto=.016, smusso=.010)
    piatta("Aperitivi", LOBSTER, -.34, .225, z, 1.40, .29, pittura("petrolio", .15))
    piatta("di frutti di mare", LOBSTER, -.34, -.050, z, 1.66, .20, pittura("petrolio", .15))
    piatta("cucina salentina", FREDOKA, -.34, -.300, z, 1.10, .098, pittura("rosso", .15))
    for x, y, r_, g in ((.92, .20, .19, 20), (1.14, -.13, .17, -25), (.76, -.20, .15, 60)):
        g_ = curva([(-r_, -.05), (-r_ * .6, r_ * .62), (r_ * .1, r_ * .75), (r_ * .9, r_ * .45), (r_, -.10), (r_ * .3, -r_ * .70), (-r_ * .55, -r_ * .62)], True)
        sagomato([spostata(g_, x, y, g)], .030, vero("sandstone_cracks", .35, tinge=(.30, .28, .25), forza=.7), z, .010)
        sagomato([spostata([(px * .80, py * .78) for px, py in g_], x, y, g)], .003, liscio((.80, .78, .74), .12, .9, .1), z + .0295, .001)
        sagomato([spostata([(px * .52 + .01, py * .48) for px, py in g_], x, y, g)], .008, liscio((.55, .50, .42), .10, .9, .1), z + .032, .004)


@insegna("gallipoli_gran_caffe_derro_sport")
def f():
    """Bar dello sport: la sciarpa da stadio a righe, con le frange."""
    strada((3.2, 1.2))
    f_ = lambda x: .045 * math.sin(2 * math.pi * x / 2.7 + .5)
    ros, gia, w = stoffa("rosso", .14, .1), stoffa("giallo", .14, .1), 2.60
    z = pannello(onda(w, .56, .045, 2.6 / 2.7, 60, .5), ros, .030, .010, smusso=.010, y=.06)
    for y in (.235, -.235):
        sagomato([onda(w, .055, .045, 2.6 / 2.7, 60, .5)], .001, gia, z, .0002, 0, .06 + y)
    for s in (-1, 1):
        for k in range(12):
            y = .06 - .25 + .5 * k / 11 + f_(s * 1.3)
            tubo([(s * 1.29, y, .022), (s * 1.38, y + .012 * (k % 3 - 1), .024), (s * 1.47, y + .020 * ((k * 7) % 3 - 1), .020)], .011, gia if k % 2 else ros)
    piatta("GRAN CAFFÈ", STAAT, -.62, .060, z + .001, 1.06, .235, gia, piega=lambda x, y: (x, y + f_(x - .62)), spazio=.02)
    piatta("DELLO SPORT", STAAT, .58, .045, z + .001, 1.10, .205, gia, piega=lambda x, y: (x, y + f_(x + .58)), spazio=.02)
    piatta("caffè · cornetti · pasticciotti", STAAT, 0, -.430, .0008, 1.76, .125, plastica("carminio"), spazio=.04)


@insegna("gallipoli_il_gilone_dei_golosi")
def f():
    """Bar: lamiera nera tagliata a fiamme, con la luce rossa dietro."""
    strada((3.2, 1.4), sole=.55, cielo=.6, alone=.6)
    r = random.Random(9)
    cima = [(1.42, -.30)]
    for k in range(14):
        x = 1.42 - .2186 * (k + .5)
        cima += [(x + .06, .16), (x + .015, .30 + r.uniform(0, .24)), (x - .05, .12)] if k % 2 else [(x + .05, .10), (x + .02, .22 + r.uniform(0, .10)), (x - .045, .08)]
    a = [(-1.42, -.48), (1.42, -.48)] + curva(cima + [(-1.42, -.30)], False, 5)
    LUCI.append(sagomato([max(margine([a], .014, .01), key=len)], .010, acceso((1, .10, .01), 2.2), .012, .001))
    z = pannello(a, liscio((.016, .013, .012), .4, .3, .2), .020, .045)
    piatta("Il Girone", GOTICO, 0, -.030, z, 1.30, .27, luce("arancio", 1.2))
    piatta("dei Golosi", GOTICO, 0, -.245, z, 1.26, .20, luce("arancio", 1.2))
    piatta("caffè · cornetti · pasticciotti", GOTICO, 0, -.405, z, 1.54, .085, pittura("crema", .1))


@insegna("gallipoli_largo_castello")
def f():
    """Idee regalo: il muro di tufo coi merli, e la lastra di marmo della piazza."""
    strada((3.2, 1.4))
    tufo = [vero("sandstone_cracks", .9 + .1 * k, 40 * k, tinge=t, forza=.8, luce=1.25, sporco=.45, fondo=.010) for k, t in enumerate(((.70, .58, .36), (.62, .50, .30), (.76, .65, .43)))]
    r = random.Random(2)
    for j in range(5):
        for i in range(-5, 6):
            if j == 4 and i % 2:
                continue
            x0, x1 = max(-1.43, i * .285 + (.142 if j % 2 else 0) - .140), min(1.43, i * .285 + (.142 if j % 2 else 0) + .140)
            if x1 - x0 > .05:
                scatola(x1 - x0, .200, .050 + r.uniform(0, .008), r.choice(tufo), (x0 + x1) / 2, -.47 + .205 * j, .004, .009)
    z = pannello(rett(2.24, .56, .01), marmo(), .022, .054, smusso=.003, y=-.12)
    n = liscio((.05, .045, .04), .5, .1, .1)
    piatta("LARGO CASTELLO", CINZEL, 0, -.055, z, 1.92, .185, n, peso=800)
    piatta("idee regalo", CINZEL, 0, -.275, z, .72, .090, n, peso=700)


@insegna("gallipoli_pizzeria_la_briciora")
def f():
    """Pizzeria: la tavola tonda e storta della pizza, col nome che le gira attorno e una fetta che manca."""
    strada((3.2, 1.4))
    ar = [math.radians(22 + 316 * k / 80) for k in range(81)]
    fetta = lambda r_: [(0, 0)] + [(r_ * math.cos(t), r_ * math.sin(t)) for t in ar]
    for r_, c, z, d in ((.60, (.50, .27, .09), .010, .045), (.535, (.60, .07, .03), .054, .004), (.505, (.92, .72, .32), .057, .005)):
        sagomato([spostata(fetta(r_), -.86, 0)], d, liscio(tuple(c), .6, .2, .5), z, min(.012, d / 2.2))
    for x, y in ((-.22, .24), (-.30, -.14), (.02, -.32), (.06, .30), (-.10, .02)):
        sagomato([poligono(40, .075)], .004, liscio((.55, .045, .025), .35, .5, .2), .0615, .0015, -.86 + x, y)
    for x, y, g in ((-.36, .08, 30), (-.04, .16, -40), (-.12, -.20, 80)):
        sagomato([ovale(.060, .028)], .003, liscio((.05, .22, .05), .4, .4, .1), .063, .001, -.86 + x, y, g)
    ros = plastica("rosso")
    scritta("La Briciola", LOBSTER, .74, .040, 0, 1.36, .32, ros, d=.020)
    piatta("PIZZERIA", STAAT, .74, .335, .0008, 1.0, .150, plastica("bosco"), spazio=.12)
    piatta("cucina salentina", STAAT, .74, -.285, .0008, 1.12, .115, plastica("bosco"), spazio=.05)


@insegna("gallipoli_seno_del_cannedo")
def f():
    """Ristorante sul mare: legno chiaro, onde azzurre tagliate a strati e il nome sottile."""
    strada((3.2, 1.3))
    for k, (c, y, d, f0) in enumerate((("sabbia", .10, .014, 0), ("celeste", -.14, .026, 1.1), ("acqua", -.27, .038, 2.3), ("petrolio", -.38, .050, 3.6))):
        xs = [-1.42 + 2.84 * i / 60 for i in range(61)]
        su = [(x, y + .035 * math.sin(4.4 * x + f0) + (.36 if k == 0 else 0)) for x in xs]
        if k == 0:
            su = [(-1.42, .50), (1.42, .50)]
        sagomato([[(-1.42, -.52), (1.42, -.52)] + su[::-1]], d, pittura(c, .4, legno=True), .010, .004)
    piatta("Seno del Canneto", YESEVA, 0, .200, .0244, 2.36, .27, pittura("petrolio", .15))
    piatta("cucina salentina", YESEVA, 0, -.450, .0604, 1.10, .098, pittura("crema", .15))


@insegna("otranto_radici_del_salentu")
def f():
    """Vini: il fianco di una cassetta con la vite stampata a fuoco e il nome a stampo."""
    strada((3.2, 1.3))
    pino, buio = vero("coated_pine_02", 1.5, 90, luce=1.35, sporco=.35), sbiadito((.10, .035, .015), (.52, .36, .18), .12)
    for y in (.27, -.27):
        scatola(2.80, .525, .026, pino, 0, y, .010, .004)
    figura_("grapes", -1.05, .03, .0366, .52, buio)
    piatta("RADICI", VAST, .36, .240, .0366, 1.60, .31, buio)
    piatta("DEL SALENTU", RYE, .36, -.070, .0366, 1.66, .20, buio)
    piatta("vini · liquori", RYE, .36, -.320, .0366, .98, .110, buio)
    for x in (-1.34, 1.34):
        for y in (.44, .10, -.10, -.44):
            O.borchia(x, y, .036, .008, metallo("ferro"))


@insegna("otranto_la_duchesga_bandiera")
def f():
    """Ristorante: il medaglione viola con la corona, come un cammeo."""
    bandiera_(.9, 1.0)
    oro = metallo("oro", .25, .1, .35)
    z = pannello(ovale(.40, .47), liscio(col("viola"), .15, .8, .1), .030, 0, orlo=oro, largo=.030, alto=.016)
    figura_("queen-crown", 0, .215, z, .30, oro, d=.006)
    piatta("La", GREAT, -.16, .070, z, None, .110, oro, grasso=.003)
    piatta("Duchessa", GREAT, .0, -.075, z, .62, .190, oro, grasso=.005)
    piatta("cucina salentina", MARCELLUS, 0, -.255, z, .44, .056, plastica("cipria"), grasso=.0015)


@insegna("otranto_maniero")
def f():
    """Bar: legno nero coi chiodi, e lo scudo rosso in mezzo che spezza la fascia."""
    strada((3.2, 1.3))
    f_ = metallo("ferro")
    for y in (.145, -.145):
        scatola(2.90, .285, .034, vero("black_painted_planks", 1.8, 90, luce=1.1), 0, y, .010, .006)
    for x in (-1.36, 1.36):
        scatola(.075, .62, .012, f_, x, 0, .042, .003)
        for y in (-.22, 0, .22):
            O.borchia(x, y, .053, .018, f_)
    z = pannello(scudo(.72, 1.12), pittura("carminio", .4, lucido=.4), .040, .046, orlo=metallo("oro", .3, .1, .4), largo=.024, alto=.012, y=-.02)
    figura_("castle", 0, .060, z, .46, metallo("oro", .3, .1, .4))
    piatta("Maniero", GOTICO, -.86, -.010, .0448, .82, .27, pittura("crema", .3))
    piatta("caffè", GOTICO, .86, .085, .0448, None, .150, pittura("crema", .3))
    piatta("aperitivi", GOTICO, .86, -.105, .0448, None, .150, pittura("crema", .3))


@insegna("otranto_posidano")
def f():
    """Abbigliamento: maioliche coi limoni, e il nome blu su otto piastrelle."""
    strada((3.2, 1.2))
    b, blu, gia, ver = liscio(col("panna"), .13, .9, .3), liscio(col("blu"), .15, .8, .1), liscio(col("giallo"), .15, .8, .1), liscio(col("verde"), .15, .8, .1)
    q = .352
    for i in range(8):
        for j in range(3):
            scatola(q - .008, q - .008, .020, b, (i - 3.5) * q, (j - 1) * q, .010, .005)
    z = .0306
    for i in range(8):
        for j in (-1, 1):
            x, y, g = (i - 3.5) * q, j * q, (20 if (i + j) % 2 else -25)
            l_ = curva([(-.115, 0), (-.095, .035), (-.055, .068), (.03, .070), (.080, .035), (.105, 0), (.080, -.035), (.03, -.070), (-.055, -.068), (-.095, -.035)], True)
            sagomato([spostata(l_, x, y, g)], .0008, gia, z, .0001)
            sagomato([spostata(ovale(.055, .020), x + .075, y + .085, g + 30)], .0008, ver, z, .0001)
            sagomato([spostata(ovale(.055, .020), x + .010, y + .105, g + 100 - 90)], .0008, ver, z, .0001)
    for y in (.186, -.186):
        scatola(2.80, .012, .0008, blu, 0, y, z, 0)
    piatta("POSITANO", YESEVA, 0, .025, z, 2.44, .21, blu, spazio=.10)
    piatta("moda donna · uomo", YESEVA, 0, -.128, z, 1.24, .072, blu)


@insegna("otranto_natare_pasticceria")
def f():
    """Forno: il rosso e l'oro delle scatole di panettone, tutto l'anno."""
    strada((3.2, 1.3))
    oro = metallo("oro", .3, .1, .4)
    z = pannello(smussata(2.80, 1.02, .24), pittura("carminio", .25, lucido=.4), .040, orlo=oro, largo=.018, alto=.008)
    piatta("Natare", GREAT, 0, .150, z, 1.50, .44, oro, grasso=.008)
    piatta("PASTICCERIA", CINZEL, 0, -.165, z, 1.56, .125, oro, spazio=.14, peso=800)
    piatta("pane · friselle · pizzi", CINZEL, 0, -.355, z, 1.30, .085, pittura("crema", .1), peso=700)
    r = random.Random(8)
    for s in (-1, 1):
        for k, (x, y, q) in enumerate(((1.08, .22, .070), (1.20, .02, .045), (1.02, -.10, .038), (.92, .36, .036), (1.16, -.24, .055))):
            for g in (0, 60, 120):
                sagomato(gira(sposta([rett(2 * q, q * .16)], 0, 0), g), .0008, oro, z + .0002 * (g // 60), .0001, s * x, y)


@insegna("otranto_alla_risacga")
def f():
    """Trattoria: il relitto di una tavola, bianca e celeste, mangiata dal mare."""
    strada((3.2, 1.2))
    r = random.Random(5)
    su = [(1.40 - .1 * k, .30 + .10 * math.sin(k * .31) + r.uniform(-.012, .012)) for k in range(29)]
    giu = [(-1.44 + .1 * k + r.uniform(-.01, .01), -.38 + .05 * math.sin(k * .45 + 1) + r.uniform(-.012, .012)) for k in range(30)]
    z = pannello(max(margine([giu + [(1.47, .05)] + su + [(-1.46, .10)]], 0, .02), key=len), vero("wood_peeling_paint_weathered", 1.6, 90, tinge=(.50, .66, .70), forza=.45, luce=1.2, fondo=.010), .050, smusso=.014)
    piatta("alla Risacca", KAUSHAN, -.02, .060, z + .001, 2.10, .36, pittura("notte", .5))
    piatta("cucina salentina", KAUSHAN, .06, -.220, z + .001, 1.14, .135, pittura("notte", .4))


@insegna("otranto_alomisia")
def f():
    """Profumi: vetro ambrato, sottile, col nome in oro e la luce che passa."""
    strada((3.2, 1.2), alone=.12)
    oro = metallo("oro", .2, .05, .2)
    z = luminosa(scavata(2.70, .84, .13), (.95, .66, .42), oro, .055, .62, bordo=.018)
    piatta("Alomisia", ITALIANA, 0, .070, z, 1.90, .38, plastica("bordeaux", .3, .4), grasso=.007)
    piatta("COSMESI · PROFUMI", MARCELLUS, 0, -.250, z, 1.16, .074, plastica("bordeaux", .3, .4), spazio=.18, grasso=.002)


@insegna("otranto_crema_cioccorato")
def f():
    """Gelateria: due metà fuse, una crema e una cioccolato, col confine che ondeggia."""
    strada((3.2, 1.3))
    cr, ci = liscio((.93, .80, .50), .16, .8, 0), liscio((.13, .050, .022), .14, .9, 0)
    a = rett(2.84, 1.0, .30)
    z = pannello(a, cr, .045, .010, smusso=.016)
    on = curva([(-.02, -.53), (.20, -.34), (-.16, -.10), (.22, .14), (-.08, .36), (.06, .53)], False)
    import shapely.geometry as sg
    q = sg.Polygon(max(margine([a], -.014, .004), key=len)).intersection(sg.Polygon(on + [(1.6, .6), (1.6, -.6)]))
    sagomato([list(q.exterior.coords)[:-1]], .006, ci, z - .001, .003)
    piatta("Crema", PACIFICO, -.74, .055, z + .0006, 1.02, .37, ci)
    piatta("&", LOBSTER, .03, .03, z + .0056, None, .24, plastica("rosso", .2, .6))
    piatta("Cioccolato", PACIFICO, .76, .055, z + .0056, 1.12, .33, cr)
    piatta("gelati", FREDOKA, -.60, -.315, z + .0006, None, .105, ci)
    piatta("spumoni", FREDOKA, .66, -.315, z + .0056, None, .105, cr)


@insegna("otranto_igon")
def f():
    """Ristorante moderno: quattro cubi bianchi accesi, una lettera nera per cubo."""
    strada((3.2, 1.2), alone=.05)
    for k, l_ in enumerate("ICON"):
        x = -1.02 + .68 * k
        z = luminosa(rett(.60, .60, .08), "bianco" if k != 3 else "rosso", plastica("nero"), .13, .85, bordo=.014, x=x, y=.10)
        piatta(l_, MONT, x, .10, z, None, .36, plastica("nero" if k != 3 else "bianco"))
    piatta("cucina salentina", MONT, 0, -.395, .0008, 1.56, .125, plastica("nero"))


@insegna("otranto_aque")
def f():
    """Bar: quattro lettere di plexiglas azzurro, piene, con la luce dentro."""
    strada((3.2, 1.2), sole=.65, cielo=.7, alone=.35)
    z = pannello(onda(2.90, .16, .030, 3), metallo("cromo", .2, .1, .1), .024, .010, y=-.27)
    scatolate("AQUA", COMFORTAA, 0, .115, 0, 2.30, .56, (.12, .62, .82), plastica("bianco"), .080, 1.0, grasso=.012)
    piatta("caffè · aperitivi", COMFORTAA, 0, -.455, .0008, 1.42, .125, plastica("petrolio"))


@insegna("otranto_posdo_fisso")
def f():
    """Rosticceria: la targa dell'ufficio statale, di ottone, avvitata, con il timbro."""
    strada((3.2, 1.2))
    n, ros = liscio((.03, .025, .02), .4, .2, .1), pittura("carminio", .4)
    z = pannello(rett(2.76, .92, .02), metallo("ottone", .28, .35, .55), .014, .012, smusso=.004)
    sagomato([rett(2.58, .74, .01), rett(2.565, .725, .008)], .0008, n, z, .0001)
    piatta("Posto Fisso", PLAYFAIR, -.10, .120, z, 1.76, .28, n)
    piatta("pizze · rustici · panzerotti", PLAYFAIR, -.10, -.180, z, 1.52, .100, n)
    viti(2.66, .82, z - .001, metallo("ottone"), .014)
    sagomato([poligono(60, .185), poligono(60, .172)], .0008, ros, z + .001, .0001, 1.04, -.13)
    sagomato([poligono(60, .135), poligono(60, .128)], .0008, ros, z + .001, .0001, 1.04, -.13)
    sagomato(stella(1.04, -.13, .085, 5, .42, 78), .0008, ros, z + .001, .0001)


@insegna("otranto_cometa_d_otranto")
def f():
    """Borse e accessori: la stella accesa e la coda di neon che sottolinea il nome."""
    strada((3.2, 1.3), sole=.35, cielo=.40, esposizione=-.2, alone=.55, notte=True)
    pannello(ovale(1.44, .54, esp=.6), pittura("notte", .2, lucido=.4), .030, .010, orlo=metallo("ottone", .25, .1, .3), largo=.014, alto=.008)
    st = stella(-1.06, .12, .20, 5, .45, 80)[0]
    neon([st + st[:1]], (1, .62, .12), .085, .009, forza=2.8)
    neon([curva([(-.88, .02), (-.30, -.24), (.50, -.30), (1.16, -.16)], False), curva([(-.92, -.04), (-.40, -.31), (.40, -.38), (.96, -.30)], False)], (.35, .75, 1), .080, .0065)
    scritta_neon("Cometa", PACIFICO, .20, .180, .090, 1.36, (1, .72, .44), .0095)
    scritta_neon("d'Otranto", COMFORTAA, .44, -.110, .090, .92, (1, .72, .44), .0065)
    piatta("borse · accessori", COMFORTAA, .0, -.455, .0415, .96, .072, plastica("celeste"))


@insegna("ugento_the_phonogram_circolo")
def f():
    """Circolo e pub: il disco in vinile che esce di lato da una fascia rossa."""
    strada((3.2, 1.3))
    vin = liscio((.014, .013, .014), .22, .8, .1)
    sagomato([poligono(110, .58)], .014, vin, .010, .003, .90, 0)
    for r_ in (.54, .50, .465, .43, .395, .36, .325, .29):
        sagomato([poligono(90, r_), poligono(90, r_ - .005)], .0008, liscio((.07, .07, .075), .3, .7, 0), .0244, .0001, .90, 0)
    sagomato([poligono(70, .215), poligono(20, .018)], .0010, pittura("arancio", .15), .0246, .0001, .90, 0)
    piatta("LATO A", RIGHTEOUS, .90, .105, .0260, .22, .042, plastica("nero"))
    piatta("birre · panini", RIGHTEOUS, .90, -.100, .0260, .30, None, plastica("nero"))
    z = pannello(rett(1.86, .82, .01), pittura("rosso", .35, lucido=.3), .026, .034, x=-.50)
    piatta("the", YESTER, -1.24, .245, z, None, .150, pittura("crema", .2))
    piatta("Phonogram", YESTER, -.48, .045, z, 1.60, .32, pittura("crema", .2))
    piatta("CIRCOLO", RIGHTEOUS, -.02, -.235, z, .72, .115, pittura("giallo", .2), spazio=.10)


@insegna("ugento_il_viandante_stanco")
def f():
    """Trattoria: il segnale dei sentieri, tavola a punta bianca e rossa."""
    strada((3.2, 1.2))
    b, ros = pittura("panna", .45, legno=True), pittura("rosso", .45, legno=True)
    a = [(-1.42, -.36), (1.06, -.36), (1.46, .02), (1.06, .40), (-1.42, .40)]
    z = pannello(a, b, .036)
    sagomato([[(1.02, -.355), (1.06, -.355), (1.45, .02), (1.06, .395), (1.02, .395)]], .0008, ros, z, .0001)
    for y in (.345, -.305):
        scatola(2.43, .085, .0008, ros, -.20, y, z, 0)
    n = pittura("nero", .25)
    piatta("Il Viandante Stanco", BERK, -.20, .080, z, 2.24, .26, n)
    piatta("cucina salentina", BERK, -.20, -.155, z, 1.10, .125, n)
    figura_("walking-boot", 1.19, .02, z + .001, .24, b)


@insegna("ugento_coffee_spid")
def f():
    """Bar: la calandra di un'auto anni Cinquanta, rosso e cromo, col baffo della velocità."""
    strada((3.2, 1.2))
    cr, ros = metallo("cromo", .12, .05, .1), liscio(col("rosso"), .08, 1., .1)
    a = curva([(-1.44, -.10), (-1.30, .28), (-.70, .42), (.50, .40), (1.20, .22), (1.46, -.08), (1.24, -.34), (.40, -.42), (-.90, -.42), (-1.34, -.32)], True)
    z = pannello(a, ros, .050, .010, smusso=.020)
    for y, x0, x1 in ((-.180, -1.18, 1.16), (-.255, -1.02, .92)):
        tubo([(x0, y, z), (0, y - .015, z + .004), (x1, y + .03, z)], .011, cr)
    scritta("Coffee Spid", YESTER, 0, .085, z, 2.06, .35, cr, d=.016, grasso=.008, smusso=.005)
    piatta("colazioni · centrifugati", RIGHTEOUS, .0, -.335, z, 1.10, .080, plastica("panna"))


@insegna("ugento_ai_vision")
def f():
    """Elettronica: schermo nero con le lettere a pixel verdi, e il cursore."""
    strada((3.2, 1.2), sole=.55, cielo=.6, alone=.45)
    z = pannello(rett(2.86, .96, .06), liscio((.05, .055, .06), .4, .4, .2), .070, .010, smusso=.012)
    sagomato([rett(2.68, .78, .04)], .004, liscio((.006, .012, .010), .08, 1., 0), z - .002, .001)
    v = acceso((.10, 1, .35), 1.6)
    for t, x, y, w, h_ in (("AI VISION", -.10, .110, 2.10, .22), ("elettronica", -.63, -.165, 1.05, None), ("casa", .52, -.165, .32, None)):
        LUCI.append(piatta(t, PIXEL, x, y, z + .003, w, h_, v))
    LUCI.append(scatola(.14, .22, .0008, v, 1.16, .110, z + .003, 0))
    LUCI.append(scatola(.030, .030, .0008, v, .13, -.165, z + .003, 0))


@insegna("ugento_la_lucertola")
def f():
    """Trattoria: il muretto a secco in pietra, e la lucertola di ferro che ci passa sopra."""
    strada((3.2, 1.3))
    r = random.Random(17)
    pie = [vero("sandstone_cracks", .7 + .1 * k, 60 * k, tinge=t, forza=.7, luce=1.2, sporco=.4, fondo=.012) for k, t in enumerate(((.62, .56, .44), (.54, .49, .40), (.70, .64, .52)))]
    for j, h_ in enumerate((.26, .23, .24)):
        x = -1.44
        y = -.56 + (0, .27, .51)[j] + h_ / 2
        while x < 1.36:
            w = min(r.uniform(.22, .44), 1.44 - x)
            if 1.44 - x - w < .12:
                w = 1.44 - x
            a = [(px + r.uniform(-.02, .02), py + r.uniform(-.018, .018)) for px, py in smussata(w - .02, h_, .05)]
            sagomato([a], .045 + r.uniform(0, .014), r.choice(pie), .006, .014, x + w / 2, y)
            x += w
    figura_("gecko", 1.04, .30, .060, .52, metallo("ferro"), gradi=-70, d=.010)
    z = pannello(rett(2.10, .52, .01), metallo("corten"), .010, .072, smusso=.001, x=-.26, y=-.10)
    piatta("La Lucertola", BERK, -.26, -.040, z, 1.80, .27, pittura("crema", .25))
    piatta("cucina di casa", BERK, -.26, -.270, z, .86, .100, pittura("crema", .2))


@insegna("leuca_de_finipus_terrae")
def f():
    """Bar: il marmo del santuario, con le lettere romane scavate e tinte di rosso."""
    strada((3.2, 1.2))
    a = [(-1.44, -.40), (1.44, -.40), (1.44, .28), (1.50, .28), (1.50, .42), (-1.50, .42), (-1.50, .28), (-1.44, .28)]
    inciso(a, [("DE FINIBUS TERRAE", CINZEL, 0, .085, 2.60, .200, 800), ("caffè · cornetti · pasticciotti", CINZEL, 0, -.215, 1.70, .098, 700)], marmo((.82, .79, .72), (.42, .38, .34)), liscio((.42, .05, .03), .6, 0, .2), 0, 0, .008, .055, .010)
    scatola(3.0, .012, .003, marmo((.60, .57, .52)), 0, .275, .0605, .001)


@insegna("leuca_alta_marea_soubenir")
def f():
    """Souvenir: lettere sul muro, e l'acqua di plexiglas azzurro che ne copre la metà."""
    strada((3.2, 1.2))
    scritta("ALTA MAREA", BOWLBY, 0, .100, 0, 2.70, .34, plastica("rosso"), d=.045)
    xs = [-1.46 + 2.92 * k / 70 for k in range(71)]
    f_ = lambda x, q=0: .075 + .035 * math.sin(6.2 * x + q)
    sagomato([[(-1.46, -.46), (1.46, -.46)] + [(x, f_(x)) for x in xs[::-1]]], .012, plexi((.16, .55, .75), .62), .055, .004)
    sagomato([[(x, f_(x) - .028) for x in xs] + [(x, f_(x) - .002) for x in xs[::-1]]], .002, plastica("bianco"), .0665, .0006)
    piatta("idee regalo", FREDOKA, 0, -.265, .0675, 1.06, .165, plastica("bianco"))


@insegna("leuca_capolinea")
def f():
    """Ristorante: la palina gialla dell'ultima fermata, tonda, attaccata a una fascia bianca."""
    strada((3.2, 1.2))
    n, g_, b = pittura("nero", .3, lucido=.5), pittura("giallo", .35, lucido=.5), pittura("bianco", .35, lucido=.5)
    z = pannello(rett(2.36, .58, .03), b, .014, .010, filo=n, dentro=.022, spesso=.010, x=.24, y=-.02)
    piatta("CAPOLINEA", OVERPASS, .38, .060, z, 1.84, .23, n)
    piatta("cucina di mare", OVERPASS, .38, -.185, z, .98, .100, n)
    z = pannello(poligono(80, .47), g_, .014, .026, filo=n, dentro=.028, spesso=.022, x=-.98)
    figura_("double-fish", -.98, .100, z, .40, n)
    piatta("fermata", OVERPASS, -.98, -.200, z, .46, .080, n)


@insegna("leuca_gmam")
def f():
    """Trattoria: quattro lettere cicciotte, e alla M manca un morso."""
    strada((3.2, 1.2))
    import shapely.geometry as sg
    ros = pittura("rosso", .2, lucido=.6)
    a = lettere(testo="GNAM", font=CHANGO, larg=2.60, alt=.62, tondo=.004)
    pezzi = None
    for r_ in a:
        q = sg.Polygon(r_).buffer(0)
        pezzi = q if pezzi is None else pezzi.symmetric_difference(q)
    morso = sg.Point(1.30, .32).buffer(.105)
    for x, y in ((1.13, .27), (1.18, .16), (1.29, .11)):
        morso = morso.union(sg.Point(x, y).buffer(.095))
    pezzi = pezzi.difference(morso)
    for q in getattr(pezzi, "geoms", [pezzi]):
        if q.area > 2e-4:
            sagomato([list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors], .055, ros, .006, .008, 0, .10)
    for x, y, r_ in ((1.36, .34, .022), (1.42, .22, .014), (1.40, .42, .012)):
        sagomato([poligono(10, r_, 20)], .012, ros, .006, .004, x, y)
    piatta("cucina salentina", FREDOKA, 0, -.400, .0008, 1.66, .145, plastica("marrone"))


@insegna("leuca_bruttosalento")
def f():
    """Trattoria: la cartolina «Saluti da», coi bordi seghettati e il francobollo."""
    strada((3.2, 1.3))
    z = pannello(rett(2.80, 1.08, .01), liscio(col("bianco"), .35, .4, .3), .008, .012, smusso=.002)
    for y0, y1, c in ((-.49, -.20, "sabbia"), (-.20, .08, "acqua"), (.08, .49, "tortora")):
        scatola(2.68, y1 - y0, .0008, pittura(c, .05, lucido=.4), 0, (y0 + y1) / 2, z, 0)
    r = random.Random(6)
    for k in range(60):
        x, y = r.uniform(-1.30, 1.28), r.uniform(-.44, .44)
        sagomato([[(x, y), (x + .004, y), (x - .012, y - .075), (x - .016, y - .075)]], .0008, pittura("celeste", 0), z + .001, .0001)
    for g, m, zz in ((.018, plastica("bianco"), .002), (0, plastica("carminio"), .003)):
        piatta("BRUTTOSALENTO", PAYTONE, 0, -.030, z + zz, 2.40, .28, m, grasso=g)
    piatta("saluti dalla", DAFOE, -.86, .285, z + .003, .84, .185, plastica("bianco"), gradi=4)
    piatta("cucina salentina", DAFOE, .62, -.335, z + .003, 1.10, .175, plastica("bianco"), gradi=2)


@insegna("leuca_la_gorgone")
def f():
    """Parrucchiera: tondo di marmo coi serpenti di ferro, e il nome di bronzo sul muro."""
    strada((3.2, 1.4))
    br, m = metallo("bronzo", .3, .3, .6), marmo((.78, .75, .70))
    for k in range(13):
        g = math.radians(-28 + 236 * k / 12)
        p = [(-.96 + q * math.cos(g + .20 * math.sin(q * 26 + k)), -.04 + q * math.sin(g + .20 * math.sin(q * 26 + k)), .040) for q in (.30, .36, .42, .48, .54, .60)]
        tubo(p, .019, br)
        O.borchia(p[-1][0], p[-1][1], .038, .030, br)
    sagomato([poligono(90, .36)], .050, m, .012, .012, -.96, -.04)
    figura_("comb", -.96, -.04, .0626, .34, br, d=.005)
    scritta("La Gorgone", CINZEL, .52, .070, 0, 1.86, .24, br, d=.022, stacco=.012, peso=800)
    piatta("taglio · colore · piega", CINZEL, .52, -.200, .0008, 1.60, .115, plastica("marrone"), peso=800)


@insegna("leuca_federe")
def f():
    """Trattoria: la tovaglia ricamata, col bordo a festone e la cifra a punto croce."""
    strada((3.2, 1.3))
    li, blu = vero("rough_linen", .22, tinge=(.86, .84, .78), forza=.95, luce=1.4, sporco=.15), plastica("azzurro", .7, 0)
    z = pannello(smerlata(2.76, 1.00, .058, .004), li, .012, .010, smusso=.004)
    b = rett(2.62, .88, .01)
    cuciti(b + b[:1], blu, z, .040, .0045)
    piatta("Federe", GREAT, 0, .065, z + .001, 1.62, .47, blu, grasso=.007)
    piatta("cucina salentina", PLAYBALL, 0, -.265, z + .001, 1.06, .125, blu)
    for s in (-1, 1):
        for i, riga in enumerate(("0010100", "0111110", "1111111", "0111110", "0011100", "0001000")):
            for j, c in enumerate(riga):
                if c == "1":
                    for g in (45, -45):
                        scatola(.034, .008, .0010, plastica("rosso", .7, 0), s * 1.06 + (j - 3) * .030, .13 - i * .030, z + .001, 0, g)


@insegna("castro_ciurro")
def f():
    """Pescheria: cassonetto azzurro coi tubi mezzi andati, e il pesce ritagliato in vinile."""
    strada((3.2, 1.05), alone=.04)
    z = cassonetto_(2.92, .86, col("celeste"), metallo("alluminio", .5, .6, .8), 0, 0, forza=.62, tubi_=3)
    blu = plastica("blu")
    piatta("CIURRO", ARCHIVO, -1.26, .060, z, 1.66, .36, blu, ancora="s")
    piatta("pesce fresco", ARCHIVO, -1.25, -.245, z, 1.12, .125, plastica("rosso"), ancora="s")
    figura_("double-fish", .96, -.01, z, .66, blu)


@insegna("castro_bucchero")
def f():
    """Gelateria: ceramica nera lucida, coi segni graffiati come sui vasi antichi."""
    strada((3.2, 1.1))
    n, t = liscio((.022, .021, .023), .16, .8, .2), sbiadito((.62, .36, .18), (.03, .03, .03), .12)
    z = pannello(ovale(1.42, .46, esp=.62), n, .046, .010, smusso=.018)
    for s in (-1, 1):
        for k in range(23):
            x = -1.10 + .10 * k
            sagomato([[(x - .038, s * .300), (x + .038, s * .300), (x, s * .368)][::s]], .0008, t, z, .0001)
        scatola(2.28, .008, .0008, t, 0, s * .280, z, 0)
    piatta("BUCCHERO", META, 0, .045, z, 1.94, .255, t)
    piatta("granite · gelati", META, 0, -.185, z, 1.02, .095, t)


@insegna("castro_sottosuolo")
def f():
    """Ristorante in cantina: gli strati della terra, e il nome che sta sotto."""
    strada((3.2, 1.4))
    r = random.Random(4)
    xs = [-1.42 + .0947 * k for k in range(31)]
    linee = [[.56] * 31, [.36 + r.uniform(-.018, .018) for _ in xs], [.22 + r.uniform(-.022, .022) for _ in xs], [-.36 + r.uniform(-.022, .022) for _ in xs], [-.56] * 31]
    mats = [pittura("oliva", .3, lucido=.1), pittura("ocra", .4, lucido=.05), vero("sandstone_cracks", 1.0, tinge=(.24, .14, .08), forza=.9, luce=1.1, fondo=.010), pittura("cacao", .3, lucido=.05)]
    for k, m in enumerate(mats):
        sagomato([[(x, y) for x, y in zip(xs, linee[k + 1])] + [(x, y) for x, y in zip(xs, linee[k])][::-1]], .026 + .008 * k, m, .010, .004)
    scritta("SOTTOSUOLO", STAAT, 0, -.075, .053, 2.40, .34, pittura("crema", .4), d=.016, spazio=.05)
    piatta("cucina salentina", STAAT, 0, -.460, .0608, 1.30, .115, pittura("ocra", .2), spazio=.08)


@insegna("castro_slarghetto")
def f():
    """Ristorante: le lettere si allargano verso il centro e si stringono ai lati."""
    strada((3.2, 1.2))
    z = pannello(arcata(2.86, .70, .20), pittura("petrolio", .4, legno=True), .034, orlo=pittura("ocra", .3, legno=True), largo=.035, alto=.012, y=-.09)
    c = pittura("crema", .2)
    pp = [.17, .19, .22, .26, .31, .35, .31, .26, .22, .19]
    x = -sum(pp) / 2 - .02
    for l_, w in zip("SLARGHETTO", pp):
        h_ = .17 + (w - .17) * 1.25
        piatta(l_, BOWLBY, x + w / 2, -.005, z, w - .028, h_, c)
        x += w
    piatta("cucina salentina", FREDOKA, 0, -.310, z, 1.32, .110, pittura("limone", .2))


@insegna("castro_oceano_vivo")
def f():
    """Pescheria: una balena di lamiera blu lunga quanto la vetrina, col nome sul fianco."""
    strada((3.2, 1.1))
    a = curva([(-1.42, -.02), (-1.30, .26), (-.86, .40), (-.20, .40), (.46, .25), (.90, .08), (1.12, .10), (1.22, .30), (1.46, .44), (1.42, .20), (1.30, .04), (1.40, -.10), (1.36, -.20), (1.14, -.13), (.80, -.17), (.30, -.33), (-.40, -.42), (-1.06, -.36), (-1.36, -.20)], True)
    z = pannello(a, pittura("azzurro", .5, lucido=.4), .018, .014)
    b = pittura("panna", .3)
    sagomato([curva([(-1.35, -.13), (-1.02, -.16), (-.50, -.23), (.10, -.26), (.36, -.27), (.10, -.36), (-.42, -.400), (-1.04, -.34), (-1.32, -.20)], True)], .0008, b, z, .0001)
    sagomato([poligono(30, .034)], .0008, plastica("nero"), z, .0001, -1.14, .06)
    piatta("OCEANO VIVO", LILITA, -.20, .110, z, 1.60, .25, b)
    piatta("pesce fresco", LILITA, -.42, -.305, z + .001, .84, .100, pittura("blu", .2))


@insegna("santamaria_dafni_senza_cloe")
def f():
    """Trattoria: cornice dorata d'altri tempi, coi due nomi e il secondo cancellato."""
    strada((3.2, 1.3))
    oro = metallo("oro", .35, .3, .5)
    z = quadro(2.86, 1.10, pittura("salvia", .3, lucido=.1), oro, largo=1.05)
    c = pittura("panna", .2)
    piatta("Dafni", PARISIENNE, -.62, .130, z, 1.06, .40, c, grasso=.007)
    piatta("senza Cloe", PARISIENNE, .56, .060, z, 1.16, .26, c, grasso=.005)
    sagomato(striscia([(.40, .030), (.80, .062), (1.16, .046)], .016), .0008, pittura("carminio", .2), z + .001, .0001)
    piatta("antipasti · primi · dolci", PLAYFAIR, 0, -.270, z, 1.46, .110, c)


@insegna("santamaria_il_porticciuolo")
def f():
    """Gelateria: salvagente bianco e rosso, e il nome dipinto su due tavolette."""
    strada((3.2, 1.3))
    b, ros, corda = pittura("bianco", .3, lucido=.5), pittura("rosso", .3, lucido=.5), vero("rough_linen", .10, tinge=(.66, .54, .34), forza=.5)
    for k in range(8):
        a = [math.radians(45 * k - 11 + 45 * i / 10) for i in range(11)]
        sagomato([[(-.90 + .54 * math.cos(t), .54 * math.sin(t)) for t in a] + [(-.90 + .31 * math.cos(t), .31 * math.sin(t)) for t in a[::-1]]], .075, ros if k % 2 else b, .010, .028)
    tubo([(-.90 + (.575 + .030 * math.cos(4 * t)) * math.cos(t), (.575 + .030 * math.cos(4 * t)) * math.sin(t), .045) for t in (2 * math.pi * k / 64 for k in range(64))], .010, corda, True)
    figura_("ice-cream-cone", -.90, .0, .0008, .30, plastica("rosso"), d=.004)
    for y, h_, w, t, a, c, m in ((.17, .34, 1.76, "Il Porticciuolo", .22, "azzurro", "panna"), (-.17, .24, 1.50, "gelato artigianale", .125, "panna", "azzurro")):
        z = pannello(rett(w, h_, .02), pittura(c, .5, legno=True), .026, .010, x=.60 if w > 1.6 else .52, y=y)
        piatta(t, LOBSTER if w > 1.6 else FREDOKA, .60 if w > 1.6 else .52, y, z, w - .24, a, pittura(m, .2))


@insegna("santamaria_friddo_misto")
def f():
    """Friggitoria: il cartoccio di carta gialla da fritto, unto, col nome scritto a pennarello."""
    strada((3.2, 1.3))
    carta = pittura((.80, .60, .28), 0, lucido=.05, ruvido=.7, sporco=.6)
    z = pannello([(-1.38, .30), (-1.02, -.54), (1.02, -.54), (1.38, .30), (1.10, .38), (.80, .30), (.45, .40), (.10, .31), (-.25, .40), (-.60, .31), (-.95, .40)][::1], carta, .030, .020, smusso=.006)
    r = random.Random(13)
    oro_ = [liscio(c, .55, .3, .3) for c in ((.80, .45, .10), (.72, .36, .07), (.86, .54, .16))]
    for k in range(17):
        x = -1.10 + .137 * k
        if k % 3 == 0:
            sagomato([spostata(poligono(40, .115), x, .40), spostata(poligono(40, .055), x, .40)[::-1]], .030, r.choice(oro_), .010, .012)
        elif k % 3 == 1:
            tubo([(x, .24, .02), (x + .03, .44, .025), (x + r.uniform(-.08, .08), .56, .02)], .034, r.choice(oro_))
        else:
            sagomato([spostata(ovale(.075, .125), x, .40, r.uniform(-25, 25))], .026, r.choice(oro_), .012, .010)
    n = plastica("rosso", .6, .1)
    piatta("Fritto Misto", BANGERS, 0, -.030, z, 1.96, .35, n)
    piatta("pizze · rustici · panzerotti", CAVEAT, 0, -.355, z, 1.60, .130, plastica("nero", .6, .1))


@insegna("santamaria_ole_del_mar")
def f():
    """Bar: manifesto da corrida, giallo e rosso, col toro."""
    strada((3.2, 1.3))
    z = pannello(rett(2.86, 1.08, .01), pittura("giallo", .4, lucido=.2), .012, .016)
    sagomato([[(-1.43, -.54), (.10, -.54), (-.50, .54), (-1.43, .54)]], .0008, pittura("rosso", .4, lucido=.2), z, .0001)
    figura_("bull-horns", -.92, .02, z + .001, .74, pittura("nero", .3))
    n, ros = pittura("nero", .3), pittura("rosso", .3)
    piatta("OLÈ", BOWLBY, .56, .190, z + .001, 1.20, .42, ros)
    piatta("DEL MAR", BOWLBY, .52, -.160, z + .001, 1.42, .23, n)
    piatta("colazioni · aperitivi", RIGHTEOUS, .48, -.410, z + .001, 1.46, .112, n)


@insegna("torresangiovanni_maggiu")
def f():
    """Panini di mare: compensato giallo tagliato a forma di sole, tutto dipinto a mano."""
    strada((3.2, 1.4))
    r = random.Random(3)
    a = [((1.40 if k % 2 else 1.18) * math.cos(math.pi * k / 24) * (1 + r.uniform(-.015, .015)), (.62 if k % 2 else .47) * math.sin(math.pi * k / 24) * (1 + r.uniform(-.02, .02))) for k in range(48)]
    pannello(a, pittura("arancio", .5, legno=True), .020)
    z = pannello(ovale(1.12, .43), pittura("limone", .45, legno=True), .018, .030)
    piatta("Maggiu", LECKERLI, 0, .060, z, 1.46, .37, pittura("rosso", .3))
    piatta("fritture · panini di mare", FREDOKA, 0, -.245, z, 1.36, .105, pittura("blu", .3))


@insegna("torresangiovanni_dei_digiuni")
def f():
    """Trattoria: il foglio del menù col nome in alto e i piatti sotto, con la matita rossa."""
    strada((3.2, 1.3))
    n, ros = plastica("nero", .6, .1), plastica("rosso", .6, .1)
    z = pannello(rett(2.72, 1.10, .008), vero("dark_wood", 1.4, 90), .022, .010)
    z = pannello(rett(2.54, .96, .003), pittura("panna", 0, lucido=0, ruvido=.8, sporco=.35), .002, z, smusso=.0004)
    scatola(.40, .085, .020, metallo("cromo", .25, .2, .3), 0, .500, z, .006)
    piatta("dei Digiuni", GREAT, 0, .195, z, 1.66, .36, n, grasso=.006)
    for y, t in ((-.110, "ciceri e tria"), (-.300, "orecchiette")):
        piatta(t, PLAYFAIR, -.98, y, z, None, .135, n, ancora="s")
        for k in range(15):
            sagomato([poligono(8, .006)], .0008, n, z, .0001, .10 + .05 * k, y - .045)
    sagomato(striscia([(-1.02, -.125), (-.40, -.095), (.96, -.130)], .012), .0008, ros, z + .001, .0001)


@insegna("torresangiovanni_cucina_e_pesci")
def f():
    """Trattoria: la latta delle acciughe, rettangolare coi bordi tondi, stampata a colori."""
    strada((3.2, 1.2))
    oro = metallo("oro", .25, .2, .4)
    a = rett(2.80, 1.00, .22)
    z = pannello(a, oro, .050, .010, orlo=metallo("oro", .2, .1, .3), largo=.026, alto=.014, smusso=.010)
    z = pannello(max(margine([a], -.060, .01), key=len), pittura("azzurro", .3, lucido=.6), .001, z, smusso=.0003, filo=pittura("panna", .1), dentro=.022, spesso=.010)
    b = pittura("panna", .15, lucido=.5)
    piatta("Cucina", LOBSTER, -.58, .135, z, None, .30, b)
    piatta("e", LOBSTER, .10, .100, z, None, .17, pittura("giallo", .15))
    piatta("Pesci", LOBSTER, .72, .135, z, None, .30, b)
    piatta("crudi · fritture di mare", OSWALD, 0, -.130, z, 1.50, .105, pittura("giallo", .15), spazio=.05, peso=600)
    for k in (0, 4):
        figura_("double-fish", -1.0 + .5 * k, -.315, z, .19, b, gradi=-20)
    scatola(1.36, .008, .0008, pittura("giallo", .15), 0, -.250, z, 0)


@insegna("torresangiovanni_no_me_gusta")
def f():
    """Ristorante messicano a modo suo: striscioni di carta traforata, uno per lettera."""
    strada((3.2, 1.3))
    corda, r = plastica("panna", .6), random.Random(2)
    f_ = lambda x: .52 - .07 * (1 - (x / 1.5) ** 2)
    tubo([(-1.5 + .2 * k, f_(-1.5 + .2 * k), .016) for k in range(16)], .006, corda)
    x = -1.40
    for k, (l_, c) in enumerate(zip("NO ME GUSTA", ("fucsia", "verde", "", "arancio", "azzurro", "", "giallo", "fucsia", "verde", "arancio", "viola"))):
        if l_ == " ":
            x += .085
            continue
        w = .284
        y1 = f_(x + w / 2) + .010
        a = [(x + w, y1), (x, y1)] + [(x + w * i / 12, y1 - .66 - .032 * abs(math.sin(math.pi * 3 * i / 12))) for i in range(13)]
        buchi = [poligono(4, .022, 45 * (i % 2)) for i in range(3)]
        sagomato([a] + [spostata(b, x + w * (.22 + .28 * i), y1 - .56)[::-1] for i, b in enumerate(buchi)] + [spostata(poligono(8, .020), x + w * (.22 + .28 * i), y1 - .075)[::-1] for i in range(3)], .0025, pittura(c, 0, lucido=.05, ruvido=.7, sporco=.1), .012, .0005)
        piatta(l_, CHANGO, x + w / 2, y1 - .305, .0150, w - .035, .27, plastica("nero" if c in ("giallo", "arancio") else "bianco", .6))
        x += w + .012
    piatta("cucina salentina", CHANGO, 0, -.400, .0008, 1.66, .135, plastica("nero"))


@insegna("torresangiovanni_talget_beach")
def f():
    """Abbigliamento da spiaggia: il pannello a righe degli ombrelloni, col bersaglio che fa da O."""
    strada((3.2, 1.2))
    z = pannello(rett(2.86, 1.00, .02), pittura("bianco", .35, legno=True), .026)
    for k in range(6):
        scatola(.238, 1.00, .0008, pittura("arancio", .35, legno=True), -1.31 + .476 * k + .0, 0, z, 0)
    z = pannello(rett(2.86, .54, .0), pittura("blu", .3, legno=True), .014, z, y=0)
    b = pittura("bianco", .2)
    piatta("TARGET", MONT, -.62, .065, z, 1.24, .24, b)
    piatta("BEACH", MONT, .84, .065, z, 1.02, .24, b)
    for k, (r_, m) in enumerate(((.150, pittura("rosso", .2)), (.110, b), (.070, pittura("rosso", .2)), (.030, b))):
        sagomato([poligono(50, r_)], .0008, m, z + .001 * k, .0001, .155, .065)
    piatta("moda donna · uomo", MONT, 0, -.170, z, 1.26, .095, pittura("giallo", .2))


@insegna("torresangiovanni_u_purpidiellu")
def f():
    """Trattoria: il polpo di lamiera rossa, e il nome che esce dai tentacoli su una tavola blu."""
    strada((3.2, 1.1))
    z = pannello(rett(2.30, .66, .02), pittura("blu", .5, legno=True), .030, x=.30, y=-.02)
    figura_("octopus", -.94, .0, .0012, 1.02, pittura("rosso", .35, lucido=.4), d=.050)
    piatta("U Purpitiellu", LOBSTER, .46, .055, z, 1.78, .30, pittura("panna", .25))
    piatta("cucina salentina", FREDOKA, .46, -.230, z, 1.20, .110, pittura("salmone", .2))


@insegna("portocesareo_paratise_beach_bar")
def f():
    """Bar in spiaggia: lettere di legno di colori diversi su due bambù."""
    strada((3.2, 1.3))
    ba = vero("oak_veneer_01", .5, 90, tinge=(.68, .52, .24), forza=.8, luce=1.3)
    for y in (.30, .02):
        tubo([(-1.46, y, .030), (1.46, y, .030)], .026, ba, morbido=False)
        for k in range(7):
            x = -1.30 + .435 * k
            tubo([(x - .008, y, .030), (x + .008, y, .030)], .031, ba, morbido=False)
    for k, (l_, c) in enumerate(zip("PARADISO", ("fucsia", "arancio", "giallo", "verde", "acqua", "azzurro", "viola", "rosso"))):
        x = (-1.20, -.86, -.50, -.14, .20, .47, .74, 1.13)[k]
        scritta(l_, FREDOKA, x, .160 + (.015 if k % 2 else -.015), .058, None, .40, pittura(c, .35, legno=True), d=.028, gradi=(4, -3, 3, -5, 2, 0, -4, 5)[k], grasso=.008)
    z = pannello(etichetta(1.50, .30, .12), pittura("panna", .4, legno=True), .022, .010, x=.0, y=-.24, gradi=2)
    piatta("BEACH", FREDOKA, .05, -.24, z, 1.02, .190, pittura("azzurro", .2), gradi=2)
    piatta("caffè · aperitivi", FREDOKA, 0, -.500, .0008, 1.20, .120, plastica("marrone"))


@insegna("portocesareo_sott_acqua")
def f():
    """Articoli da pesca: l'oblò d'ottone, e il nome che si specchia sotto il pelo dell'acqua."""
    strada((3.2, 1.2))
    o_ = metallo("ottone", .28, .35, .6)
    z = pannello(rett(2.20, .84, .03), pittura("petrolio", .4, lucido=.5), .016, .012, x=.34)
    sagomato([rett(2.18, .40, .02)], .0008, pittura("acqua", .35, lucido=.5), z, .0001, .34, -.21)
    piatta("SOTT'ACQUA", STAAT, .48, .170, z, 1.72, .25, pittura("panna", .2), spazio=.03)
    a = lettere(testo="SOTT'ACQUA", font=STAAT, larg=1.72, alt=.25, spazio=.03, tondo=.0008)
    sagomato([[(x + .018 * math.sin(y * 60), -y * .62) for x, y in q][::-1] for q in a], .0008, pittura("petrolio", .3, lucido=.5), z + .001, .0001, .48, -.095)
    piatta("canne · ami · esche", STAAT, .48, -.305, z + .001, 1.34, .115, pittura("panna", .2), spazio=.05)
    sagomato([poligono(80, .46), poligono(80, .33)], .045, o_, .026, .012, -.94, 0)
    sagomato([poligono(80, .34)], .012, liscio((.03, .16, .22), .05, 1., .1), .026, .004, -.94, 0)
    figura_("squid", -.94, 0, .0386, .36, pittura("acqua", .1))
    for k in range(8):
        g = math.radians(22.5 + 45 * k)
        bullone(-.94 + .395 * math.cos(g), .395 * math.sin(g), .070, .024, o_, 15 * k)


@insegna("portocesareo_niente_pesca")
def f():
    """Articoli da pesca: il divieto di pesca, quello rotondo dei porti, con la targa accanto."""
    strada((3.2, 1.2))
    b, ros, n = pittura("bianco", .4, lucido=.5), pittura("rosso", .4, lucido=.5), pittura("nero", .3)
    z = pannello(rett(1.92, .70, .03), b, .012, .012, filo=n, dentro=.022, spesso=.008, x=.48)
    piatta("NIENTE", OVERPASS, -.36, .165, z, .82, .19, n, ancora="s")
    piatta("PESCA", OVERPASS, -.36, -.065, z, .74, .19, ros, ancora="s")
    piatta("canne · ami · esche", OVERPASS, -.36, -.260, z, 1.06, .092, n, ancora="s")
    figura_("fishing-pole", 1.08, .06, z, .44, n)
    z = pannello(poligono(90, .50), b, .014, .020, x=-.94)
    figura_("double-fish", -.94, 0, z, .54, n)
    sagomato([poligono(90, .485), poligono(90, .395)], .0008, ros, z + .001, .0001, -.94, 0)
    scatola(.82, .080, .0008, ros, -.94, 0, z + .001, 0, -45)


@insegna("portocesareo_bau_miao")
def f():
    """Animali: due sagome di legno ai lati, il cane e il gatto, che si guardano sopra la fascia."""
    strada((3.2, 1.4))
    figura_("sitting-dog", -1.04, .06, .012, .74, pittura("marrone", .4, legno=True), d=.034)
    figura_("cat", 1.04, .04, .012, .70, pittura("nero", .4, legno=True), d=.034)
    piatta("BAU", LILITA, -.36, .150, .0008, .62, .36, plastica("marrone"))
    piatta("&", LILITA, .05, .140, .0008, None, .22, plastica("rosso"))
    piatta("MIAO", LILITA, .46, .150, .0008, .64, .30, plastica("nero"))
    z = pannello(onda(2.80, .24, .010, 1.5), pittura("giallo", .4, legno=True), .026, .036, y=-.42)
    piatta("tutto per gli animali", FREDOKA, 0, -.42, z, 1.74, .135, pittura("nero", .2))


@insegna("portocesareo_di_megrio")
def f():
    """Supermercato: cassonetto rosso con la fascia gialla in diagonale, da ferramenta di provincia."""
    strada((3.2, 1.1), alone=.04)
    z = cassonetto_(2.94, .90, col("rosso"), metallo("alluminio"), 0, 0, forza=.70, tubi_=3)
    sagomato([[(-1.42, -.40), (1.42, -.40), (1.42, -.02), (-1.42, -.28)]], .0008, plastica("giallo"), z, .0001)
    piatta("DI MEGRIO", PAYTONE, 0, .110, z + .001, 2.30, .32, plastica("bianco"), gradi=2.5)
    piatta("spesa di tutti i giorni", MONT, 1.34, -.290, z + .001, 1.30, .105, plastica("blu"), ancora="d")


@insegna("portocesareo_classicone")
def f():
    """Panini: l'insegna da tavola calda americana, stella di lampadine e corsivo su fascia cromata."""
    strada((3.2, 1.4), alone=.12)
    cr, ros = metallo("cromo", .15, .1, .1), liscio(col("rosso"), .12, .9, .15)
    for k in range(5):
        scatola(2.90, .035, .022, cr, 0, -.40 + .045 * k, .010, .009)
    st = stella(-.98, .06, .56, 5, .50, 90)[0]
    pannello(st, pittura("giallo", .2, lucido=.6), .040, .030, orlo=cr, largo=.014, alto=.010)
    dentro = max(margine([st], -.050, .002), key=len)
    bulbi([p[:2] for p in perle([dentro + dentro[:1]], .072)], .071, .0125)
    a = max(margine(lettere(testo="Classicone", font=OLEO, larg=2.0), .055, .02, unione=True), key=len)
    z = pannello(a, ros, .034, .072, orlo=None, x=.40, y=.10)
    piatta("Classicone", OLEO, .40, .10, z, 2.0, None, plastica("panna"))
    piatta("panini · patatine", STAAT, .46, -.475, .0008, 1.30, .115, plastica("nero"), spazio=.08)


@insegna("portocesareo_roofdop")
def f():
    """Ristorante in terrazza: lettere grandi in piedi sul tubo del parapetto, coi puntelli dietro."""
    strada((3.2, 1.3), alone=.10)
    f_ = metallo("ferro")
    tubo([(-1.44, -.22, .06), (1.44, -.22, .06)], .016, f_, morbido=False)
    for k in range(9):
        x = -1.40 + .35 * k
        tubo([(x, -.22, .06), (x, -.52, .06)], .010, f_, morbido=False)
        if k < 8:
            tubo([(x, .16, .025), (x + .35, -.22, .040)], .006, f_, morbido=False)
    tubo([(-1.44, -.52, .06), (1.44, -.52, .06)], .010, f_, morbido=False)
    scatolate("ROOFTOP", BEBAS, 0, .125, .030, 2.50, .62, "giallo", pittura("nero", .3), .060, .95, spazio=.05)
    z = pannello(rett(1.50, .20, .004), pittura("nero", .2), .012, .074, y=-.37)
    piatta("cucina salentina", BEBAS, 0, -.37, z, 1.20, .120, plastica("panna"), spazio=.10)


@insegna("sanfoca_lu_pesce_spada")
def f():
    """Pescheria: il pesce spada di legno grigio azzurro, largo tutta la vetrina."""
    strada((3.2, 1.1))
    corpo = curva([(-1.48, .055), (-.92, .10), (-.62, .22), (-.42, .27), (-.34, .46), (-.12, .28), (.30, .20), (.80, .09), (1.08, .04), (1.40, .36), (1.27, 0), (1.42, -.32), (1.08, -.06), (.70, -.13), (.20, -.23), (-.30, -.26), (-.42, -.40), (-.56, -.24), (-.80, -.10), (-.92, .02)], True, 7)
    z = pannello(corpo, pittura((.20, .32, .42), .55, legno=True, lucido=.3), .040, .012, smusso=.008)
    b = pittura("panna", .35)
    sagomato([curva([(-.86, .005), (-.56, -.10), (-.10, -.13), (.40, -.10), (.96, -.03), (.60, -.115), (.15, -.200), (-.32, -.225), (-.60, -.17)], True, 6)], .0008, b, z, .0001)
    sagomato([poligono(24, .028), poligono(24, .012)], .0008, b, z, .0001, -.70, .09)
    piatta("LU PESCE SPADA", BOWLBY, .10, .055, z + .001, 1.32, .135, pittura("limone", .2))
    piatta("pesce fresco", LILITA, .30, -.460, .0008, 1.10, .130, plastica("blu"))


@insegna("sanfoca_la_lantelna")
def f():
    """Trattoria: il pannello scuro con due lanterne vere accese ai lati."""
    strada((3.2, 1.3), sole=.55, cielo=.6, alone=.45)
    o_, n = metallo("ottone", .3, .35, .6), pittura("bordeaux", .4, legno=True)
    z = pannello(arcata(2.24, .62, .20), n, .034, orlo=o_, largo=.016, alto=.008, y=-.06)
    piatta("La Lanterna", BERK, 0, .030, z, 1.80, .31, pittura("crema", .2))
    piatta("cucina salentina", BERK, 0, -.265, z, 1.10, .115, pittura("ocra", .2))
    lum = acceso((1, .60, .20), 3.2)
    for s in (-1, 1):
        x = s * 1.32
        tubo([(x, .46, 0), (x, .50, .05), (x, .44, .10)], .010, o_)
        O.tornito([(0, .44), (.028, .42), (.11, .33), (.115, .30), (.085, .29)], o_, x, 0, .11, "Y", 6)
        LUCI.append(O.tornito([(.070, .285), (.078, .02), (.055, -.05)], lum, x, 0, .11, "Y", 6))
        O.tornito([(.080, -.05), (.090, -.075), (.040, -.12), (0, -.13)], o_, x, 0, .11, "Y", 6)
        for k in range(6):
            g = math.radians(60 * k)
            tubo([(x + .088 * math.sin(g), .29, .11 + .088 * math.cos(g)), (x + .066 * math.sin(g), -.05, .11 + .066 * math.cos(g))], .006, o_, morbido=False)


@insegna("sanfoca_le_bionte")
def f():
    """Trattoria: etichetta di birra artigianale, ovale verde e oro, con la spiga."""
    strada((3.2, 1.1))
    oro, ver = pittura("oro", .25, lucido=.5), pittura("bosco", .3, lucido=.4)
    z = pannello(rett(2.80, .52, .02), oro, .014, .010, smusso=.002)
    sagomato([rett(2.70, .42, .012), rett(2.68, .40, .010)], .0008, ver, z, .0001)
    for s in (-1, 1):
        figura_("wheat", s * 1.16, 0, z, .20, ver, alt=.34)
    z = pannello(ovale(.96, .47, esp=.9), ver, .012, z, orlo=oro, largo=.020, alto=.006)
    piatta("Le Bionde", LOBSTER, 0, .040, z, 1.44, .30, pittura("crema", .15))
    piatta("cucina salentina", OSWALD, 0, -.235, z, .86, .088, oro, spazio=.04, peso=600)
    sagomato(stella(0, .315, .055, 5, .42, 90), .0008, oro, z, .0001)


@insegna("sanfoca_sdop")
def f():
    """Abbigliamento: l'ottagono rosso ripetuto quattro volte, una lettera per cartello."""
    strada((3.2, 1.1))
    b, ros = pittura("bianco", .35, lucido=.6), pittura("rosso", .35, lucido=.6)
    for k, l_ in enumerate("STOP"):
        x = -1.08 + .72 * k
        z = pannello(poligono(8, .365, 22.5), b, .010, .014, x=x, y=.09)
        sagomato([poligono(8, .335, 22.5)], .0008, ros, z, .0001, x, .09)
        piatta(l_, OSWALD, x, .09, z + .001, None, .36, b, peso=700)
        for dy in (-.255, .255):
            O.borchia(x, .09 + dy, z, .010, metallo("ferro"))
    piatta("moda donna · uomo", OSWALD, 0, -.420, .0008, 1.44, .130, plastica("nero"), spazio=.05, peso=600)


@insegna("sanfoca_carni_fresche_e_crude")
def f():
    """Macelleria: marmo bianco venato, lettere rosse e un filetto sotto."""
    strada((3.2, 1.2))
    ros = plastica("carminio", .2, .6)
    for x, w in ((-.72, 1.43), (.72, 1.43)):
        scatola(w, .98, .030, marmo((.84, .82, .79), (.45, .38, .38)), x, 0, .010, .004)
    piatta("CARNI", ALFA, -.80, .175, .0408, 1.10, .28, ros)
    piatta("FRESCHE", ALFA, .62, .175, .0408, 1.46, .28, ros)
    piatta("E CRUDE", ALFA, .62, -.160, .0408, 1.46, .28, ros)
    piatta("carne · fornello", OLEO, -.80, -.165, .0408, 1.06, .150, plastica("nero"))
    scatola(2.74, .012, .002, ros, 0, -.390, .040, .0005)


@insegna("sanfoca_l_applodo")
def f():
    """Trattoria sul porto: bandiera da nave bianca e blu, tesa con le cime agli occhielli."""
    strada((3.2, 1.3))
    corda, o_ = vero("rough_linen", .10, tinge=(.66, .54, .34), forza=.5), metallo("ottone")
    b, blu = stoffa("bianco", .20, .2), stoffa("blu", .20, .2)
    z = pannello(rotta(2.50, .92, .003, .06, 5), b, .008, .020, smusso=.002)
    for y in (.355, -.355):
        scatola(2.49, .200, .001, blu, 0, y, z, 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sagomato([poligono(24, .034), poligono(24, .018)], .006, o_, z, .002, sx * 1.17, sy * .37)
            tubo([(sx * 1.17, sy * .37, .034), (sx * 1.32, sy * .46, .030), (sx * 1.50, sy * .56, .010)], .010, corda)
    figura_("anchor", -.90, 0, z, .36, plastica("rosso", .7, 0))
    piatta("L'Approdo", PLAYFAIR, .22, .005, z, 1.66, .26, plastica("blu", .7, 0))
    piatta("cucina salentina", PLAYFAIR, .22, -.355, z + .001, 1.10, .105, plastica("bianco", .7, 0))


@insegna("sanfoca_tu_mamcia")
def f():
    """Rosticceria: tovaglietta di carta a quadri verdi, forchetta e coltello ai lati."""
    strada((3.2, 1.3))
    ver, b = pittura("verde", 0, lucido=0, sporco=.2), pittura("panna", 0, lucido=0, sporco=.3)
    z = pannello(rett(2.86, 1.06, .02), b, .010, .012, smusso=.001)
    for k in range(15):
        scatola(.095, 1.06, .0006, pittura((.30, .56, .38), 0, lucido=0, sporco=.2), -1.33 + .19 * k, 0, z, 0)
    for k in range(6):
        scatola(2.86, .088, .0006, pittura((.12, .42, .22), 0, lucido=0, sporco=.2), 0, -.44 + .176 * k, z + .0007, 0)
    z = pannello(rett(2.10, .70, .35), pittura("bianco", .1, lucido=.6), .020, z + .001, orlo=pittura("bianco", .1, lucido=.6), largo=.045, alto=.008, smusso=.006)
    ros = plastica("rosso")
    piatta("Tu Mancia", LECKERLI, 0, .060, z, 1.60, .28, ros)
    piatta("pizze · rustici · panzerotti", FREDOKA, 0, -.180, z, 1.44, .092, plastica("nero"))
    figura_("knife-fork", 1.25, 0, z - .012, .27, metallo("alluminio", .25, .1, .2), d=.010)
    figura_("knife-fork", -1.25, 0, z - .012, .27, metallo("alluminio", .25, .1, .2), d=.010)


@insegna("corsano_il_brigantino")
def f():
    """Pizzeria: timone di legno vero e nome sulla tavola di prua."""
    strada((3.2, 1.3))
    leg, o_ = vero("lacquered_cherry_wood", .8, 0, luce=.95, lucido=.3), metallo("ottone", .3, .3, .5)
    z = pannello([(-.98, -.27), (1.24, -.27), (1.46, 0), (1.24, .27), (-.98, .27)], pittura("notte", .5, legno=True), .034, filo=pittura("oro", .3), dentro=.030, spesso=.010)
    piatta("Il Brigantino", SANCREEK, .38, .050, z, 1.50, .26, pittura("crema", .2))
    piatta("pizza al metro · asporto", PLAYFAIR, .38, -.165, z, 1.20, .092, pittura("oro", .2))
    sagomato([poligono(80, .40), poligono(80, .315)], .040, leg, .046, .010, -.94, 0)
    for k in range(8):
        g = math.radians(45 * k)
        tubo([(-.94 + r_ * math.cos(g), r_ * math.sin(g), .066) for r_ in (.06, .20, .32, .42, .50, .57)], .016, leg, morbido=False)
        tubo([(-.94 + r_ * math.cos(g), r_ * math.sin(g), .066) for r_ in (.45, .50, .565)], .023, leg)
    sagomato([poligono(40, .105)], .050, o_, .046, .012, -.94, 0)


@insegna("corsano_petalo")
def f():
    """Fioraio: una fila di margherite di lamiera che fa da sfondo al nome verde."""
    strada((3.2, 1.2))
    r = random.Random(12)
    for k in range(9):
        x, y, q = -1.28 + .32 * k, .36 + .07 * math.sin(k * 2.1), .170 + .035 * math.cos(k * 1.7)
        c = ("bianco", "rosa", "bianco", "lilla", "bianco", "salmone", "bianco", "rosa", "bianco")[k]
        pet = fusa(*[spostata(ovale(q * .52, q * .20), x + q * .55 * math.cos(math.radians(g)), y + q * .55 * math.sin(math.radians(g)), g) for g in range(8 * k, 360 + 8 * k, 40)], spostata(poligono(20, q * .4), x, y), tondo=.004)
        sagomato([pet], .008, pittura(c, .25, lucido=.4), .010 + .010 * (k % 2), .003)
        sagomato([poligono(24, q * .30)], .014, pittura("giallo", .2, lucido=.4), .016 + .010 * (k % 2), .005, x, y)
    z = pannello(rett(2.70, .56, .28), pittura("bosco", .35, lucido=.4), .022, .034, y=-.10)
    piatta("Petalo", PACIFICO, -.42, -.075, z, 1.24, .40, pittura("panna", .15))
    piatta("fiori", COMFORTAA, .46, .005, z, None, .125, pittura("rosa", .15), ancora="s")
    piatta("piante", COMFORTAA, .46, -.175, z, None, .125, pittura("rosa", .15), ancora="s")


@insegna("corsano_interregionale")
def f():
    """Bar della stazione: il pannello azzurro delle ferrovie, col nome bianco e la freccia."""
    strada((3.2, 1.1))
    b, blu = pittura("bianco", .3, lucido=.6), pittura("blu", .35, lucido=.6)
    z = pannello(rett(2.90, .84, .02), blu, .014, .020, filo=b, dentro=.022, spesso=.010)
    piatta("INTERREGIONALE", OVERPASS, 0, .105, z, 2.56, .25, b)
    scatola(2.62, .010, .0008, b, 0, -.105, z, 0)
    piatta("caffè in ghiaccio · panini", OVERPASS, -1.28, -.245, z, 1.62, .120, b, ancora="s")
    sagomato([[(.90, -.262), (1.12, -.262), (1.12, -.325), (1.28, -.240), (1.12, -.155), (1.12, -.218), (.90, -.218)]], .0008, pittura("giallo", .3, lucido=.6), z, .0001)
    viti(2.74, .68, z - .001, metallo("ferro"), .012)


@insegna("corsano_coiffeusa_emanuela")
def f():
    """Parrucchiera anni Ottanta: plexiglas nero e lettere a specchio rosa, con le forbici."""
    strada((3.2, 1.1))
    ro = metallo("cromo", .14, .05, .1)
    z = pannello(rett(2.90, .92, .02), liscio((.015, .013, .018), .06, 1., .1), .014, .014, smusso=.004)
    sagomato([[(-1.45, -.10), (-.62, .46), (-.40, .46), (-1.45, -.25)]], .0008, plastica("fucsia"), z, .0001)
    sagomato([[(-1.45, -.31), (-.31, .46), (-.24, .46), (-1.45, -.36)]], .0008, plastica("acqua"), z, .0001)
    scritta("Coiffeuse", DAFOE, .10, .175, z + .001, 1.42, .33, plastica("fucsia", .1, .9), d=.006, smusso=.001)
    piatta("MANUELA", POIRET, .32, -.115, z, 1.72, .22, plastica("bianco"), grasso=.009, spazio=.08)
    piatta("taglio · piega", POIRET, .32, -.330, z, .92, .100, plastica("acqua"), grasso=.004)


@insegna("corsano_illogic")
def f():
    """Computer: cassonetto beige da ufficio, coi colori del primo arcobaleno e la griglia di ventilazione."""
    strada((3.2, 1.1))
    z = pannello(rett(2.86, .92, .05), liscio((.62, .57, .45), .5, .2, .4), .075, .010, smusso=.012)
    for k, c in enumerate(("verde", "giallo", "arancio", "rosso", "viola", "azzurro")):
        scatola(.30, .052, .0010, plastica(c), -1.18, .155 - .052 * k, z, 0)
    piatta("illogic", AUDIO, -.92, .040, z, 1.44, .34, plastica("ardesia"), ancora="s")
    piatta("computer · riparazioni", AUDIO, -.90, -.265, z, 1.56, .105, plastica("ardesia"), ancora="s")
    for k in range(13):
        scatola(.44, .018, .0010, liscio((.05, .045, .04), .7, 0), 1.08, .32 - .054 * k, z, 0)


@insegna("sancataldo_mare_calmo")
def f():
    """Ristorante: una lastra celeste tutta liscia e una riga d'orizzonte. È calmo."""
    strada((3.2, 1.1))
    z = pannello(rett(2.90, .86, .004), pittura("celeste", .15, lucido=.1), .020, .020, smusso=.001)
    sagomato([rett(2.90, .30)], .0008, pittura("azzurro", .15, lucido=.3), z, .0001, 0, -.28)
    sagomato([[(1.02 + .17 * math.cos(math.pi * k / 30), -.130 + .17 * math.sin(math.pi * k / 30)) for k in range(31)]], .0008, pittura("arancio", .1), z, .0001)
    piatta("mare calmo", JOSEFINO, -1.28, .085, z, 1.86, None, pittura("blu", .1), ancora="s")
    piatta("crudi · fritture di mare", JOSEFINO, -1.28, -.285, z + .001, 1.40, .115, pittura("bianco", .1), ancora="s")


@insegna("sancataldo_alibi_di_ferro")
def f():
    """Pub: lamiera di ferro nudo saldata e rivettata, col nome tagliato e la luce gialla dietro."""
    strada((3.2, 1.2), sole=.6, cielo=.65, alone=.40)
    f_ = metallo("ferro", .4)
    a = rett(2.84, .92, .004)
    LUCI.append(scatola(2.60, .64, .004, acceso((1, .60, .16), 1.7), 0, .02, .012, 0))
    buchi = [[(px, py + .095) for px, py in q] for q in lettere(testo="ALIBI DI FERRO", font=BLACKOPS, larg=2.44, alt=.26, tondo=.0008)]
    buchi += [[(px, py - .185) for px, py in q] for q in lettere(testo="birre alla spina · musica", font=BLACKOPS, larg=1.86, alt=.115, tondo=.0008)]
    sagomato([a] + buchi, .010, f_, .040, .001)
    for x in (-1.36, -.68, 0, .68, 1.36):
        for y in (-.405, .405):
            O.borchia(x, y, .050, .020, f_)


@insegna("sancataldo_lido_turlisi")
def f():
    """Bar del lido: le cabine in fila, una lettera per porta."""
    strada((3.2, 1.4))
    b = pittura("bianco", .45, legno=True)
    w = .262
    for k, l_ in enumerate("LIDO TURLISI"):
        if l_ == " ":
            continue
        x = (k - 5.5) * w * .985 + (.05 if k < 4 else -.05)
        c = pittura(("azzurro", "rosso", "verde", "giallo")[k % 4], .45, legno=True)
        pannello([(-w / 2 + .006, -.36), (w / 2 - .006, -.36), (w / 2 - .006, .22), (0, .38), (-w / 2 + .006, .22)], c, .040, .008, x=x, y=.11)
        z = pannello(rett(w - .070, .46, .004), b, .006, .0484, smusso=.001, x=x, y=.045)
        piatta(l_, STAAT, x, .060, z, .15, .27, pittura("blu", .25))
        for s in (-1, 1):
            sagomato([[(x, .505), (x + s * w * .53, .335), (x + s * w * .53, .295), (x, .465)][::s]], .016, b, .046, .003)
    z = pannello(rett(2.90, .22, .02), pittura("azzurro", .4, legno=True), .026, .010, y=-.40)
    piatta("caffè · cornetti · pasticciotti", STAAT, 0, -.40, z, 2.10, .130, pittura("bianco", .2), spazio=.06)


@insegna("sancataldo_porto_traiano")
def f():
    """Trattoria: mosaico romano a tessere bianche e nere, col delfino."""
    strada((3.2, 1.2))
    r = random.Random(1)
    scatola(2.86, .98, .020, vero("plastered_wall", 1.2, tinge=(.40, .36, .30), forza=.8), 0, 0, .008, .004)
    n = plastica("nero", .5, .1)
    m = [liscio(c, .5, .2, .3) for c in ((.80, .76, .66), (.74, .69, .58), (.85, .82, .74), (.70, .66, .56))]
    q = .046
    gruppi = {0: [], 1: [], 2: [], 3: [], 4: []}
    for i in range(62):
        for j in range(21):
            x, y = (i - 30.5) * q, (j - 10) * q
            bordo = i in (1, 60) or j in (1, 19)
            greca = 1 < i < 60 and j in (2, 18) and i % 4 < 2
            g = 4 if (bordo and 0 < j < 20 and 0 < i < 61) or greca else r.randrange(4)
            gruppi[g].append(spostata(rett(q * .84, q * .84), x, y, r.uniform(-6, 6)))
    for g, a in gruppi.items():
        sagomato(a, .006, n if g == 4 else m[g], .026, .0008)
    ne = liscio(col("carminio"), .5, .2, .2)
    figura_("dolphin", -1.02, .0, .0328, .46, n, d=.002)
    scritta("PORTO", CINZEL, .22, .165, .0326, None, .205, n, d=.002, peso=900, smusso=.0004)
    scritta("TRAIANO", CINZEL, .22, -.080, .0326, None, .205, n, d=.002, peso=900, smusso=.0004)
    scritta("pesce fresco", CINZEL, .22, -.290, .0326, 1.10, .115, ne, d=.002, peso=900, smusso=.0004)


@insegna("sancataldo_la_ricciara")
def f():
    """Ristorante: rete da pesca nera tesa in un cerchio di botte, e il nome su un legno di mare."""
    strada((3.2, 1.3))
    vi, n = pittura("viola", .2, lucido=.5), liscio((.050, .025, .055), .3, .5, .1)
    r = random.Random(4)
    for k in range(54):
        g, l_ = 2 * math.pi * k / 54 + r.uniform(-.04, .04), r.uniform(.44, .56)
        tubo([(-.92 + .28 * math.cos(g), .28 * math.sin(g), .050), (-.92 + l_ * math.cos(g), l_ * math.sin(g), .030 + r.uniform(0, .05))], .0065, n, morbido=False)
    sagomato([poligono(60, .34)], .090, n, .008, .030, -.92, 0)
    sagomato([poligono(60, .27)], .002, liscio((.80, .72, .60), .4, .4, .2), .0985, .0005, -.92, 0)
    for k in range(5):
        g = 90 + 72 * k
        sagomato([spostata(ovale(.105, .036), -.92 + .135 * math.cos(math.radians(g)), .135 * math.sin(math.radians(g)), g)], .008, liscio((.85, .20, .030), .2, .7, 0), .100, .003)
    z = pannello(rett(1.94, .62, .05), vero("wood_peeling_paint_weathered", 1.3, 90, tinge=(.72, .70, .66), forza=.5, luce=1.25), .034, x=.50)
    piatta("La Ricciara", BERK, .54, .070, z, 1.62, .29, vi)
    piatta("cucina di mare", BERK, .54, -.180, z, 1.00, .125, vi)


@insegna("torrecolimena_casa_della_crosta")
def f():
    """Formaggi: una forma intera di pecorino, col nome marchiato sulla crosta, e due tavolette."""
    strada((3.2, 1.3))
    cr, buio = vero("sandstone_cracks", .8, tinge=(.68, .42, .14), forza=.9, luce=1.2, sporco=.4, fondo=.010), sbiadito((.16, .06, .02), (.55, .34, .12), .15)
    z = pannello(ovale(1.40, .54, esp=.72), cr, .075, .010, smusso=.030)
    sagomato([ovale(1.24, .43, esp=.72), ovale(1.225, .418, esp=.72)], .0008, buio, z, .0001)
    piatta("Casa della Crosta", ALFA, 0, .080, z, 2.02, .215, buio)
    piatta("PECORINO · RICOTTA FORTE", OSWALD, 0, -.165, z, 1.44, .100, buio, spazio=.06, peso=700)


@insegna("torrecolimena_molo63")
def f():
    """Ristorante: la sigla dipinta sulla banchina, cemento e vernice gialla."""
    strada((3.2, .95))
    z = pannello(rotta(2.90, .72, .006, .05, 6), vero("plastered_wall", 1.0, tinge=(.42, .42, .40), forza=.8, luce=1.1, sporco=.5, fondo=.008), .040, smusso=.008)
    g_ = sbiadito(col("giallo"), (.40, .40, .38), .24)
    piatta("MOLO", STAAT, -.60, .050, z, 1.30, .38, g_, spazio=.05)
    piatta("63", STAAT, .84, .010, z, .80, .52, g_)
    piatta("cucina salentina", STAAT, -.60, -.250, z, 1.28, .115, g_, spazio=.06)


@insegna("torrecolimena_fanuri")
def f():
    """Trattoria: lettere chiare su lamiera nera, sotto due faretti accesi."""
    strada((3.2, .95), sole=.55, cielo=.6, alone=.15)
    z = pannello(rett(2.84, .56, .02), pittura("nero", .45, lucido=.3), .012, .020, y=-.10)
    piatta("FANURI", BOWLBY, -.44, -.065, z, 1.64, .30, pittura("giallo", .25))
    piatta("cucina", FREDOKA, .52, -.010, z, None, .115, pittura("panna", .2), ancora="s")
    piatta("salentina", FREDOKA, .52, -.175, z, None, .115, pittura("panna", .2), ancora="s")
    for x in (-.80, .30):
        lampada(x, .22, metallo("ferro"), sporge=.26, alza=.10, forza=7., apre=.075)


@insegna("torrecolimena_h_bis")
def f():
    """Bar: la acca maiuscola e muta, piccola, e il nome a capo."""
    strada((3.2, .95))
    z = pannello(rett(.66, .72, .01), pittura("arancio", .2, lucido=.3), .034, x=-1.10)
    piatta("h", COMFORTAA, -1.10, .01, z, None, .46, plastica("bianco"))
    z = pannello(rett(2.10, .72, .01), pittura("nero", .2, lucido=.2), .024, x=.32)
    piatta("acca muta", COMFORTAA, .32, .065, z, 1.76, None, plastica("bianco"))
    piatta("caffè · aperitivi", COMFORTAA, .32, -.230, z, 1.24, .115, plastica("arancio"))


@insegna("torrecolimena_sumner_light")
def f():
    """Bar: ghirlanda di lampadine da sagra appesa sopra il nome bianco."""
    strada((3.2, 1.3), sole=.45, cielo=.5, alone=.50)
    n = plastica("nero")
    f_ = lambda x: .50 - .14 * abs(math.sin(math.pi * (x + 1.45) / 1.45))
    xs = [-1.45 + 2.9 * k / 48 for k in range(49)]
    tubo([(x, f_(x), .030) for x in xs], .006, n)
    for k in range(17):
        x = -1.36 + .17 * k
        m = acceso(((1, .62, .22), (1, .12, .05), (.20, .85, .30), (.15, .45, 1))[k % 4], 2.6)
        O.tornito([(.016, f_(x) + .004), (.018, f_(x) - .035)], n, x, 0, .030, "Y", 14)
        LUCI.append(O.tornito([(.014, f_(x) - .035), (.030, f_(x) - .062), (.034, f_(x) - .085), (.022, f_(x) - .112), (0, f_(x) - .120)], m, x, 0, .030, "Y", 16))
    z = pannello(onda(2.70, .60, .030, 1), pittura("petrolio", .4, legno=True), .030, .010, y=-.21)
    p = lambda x, y: (x, y + .030 * math.sin(2 * math.pi * x / 2.70))
    piatta("Summer Light", LECKERLI, 0, -.155, z, 2.16, .31, pittura("panna", .2), piega=p)
    piatta("caffè · aperitivi", FREDOKA, 0, -.405, z, 1.20, .110, pittura("giallo", .2), piega=p)


@insegna("otranto_la_campusa")
def f():
    """Bar: la coperta della nave, assi col nerofumo in mezzo, e la targhetta di ottone."""
    strada((3.2, 1.3))
    leg, buio = vero("oak_veneer_01", 1.3, 90, luce=1.05, sporco=.4), liscio((.02, .017, .015), .7, .1)
    scatola(2.86, 1.06, .020, buio, 0, 0, .006, .002)
    for k in range(8):
        for x, w in (((-.48, 1.90), (.95, .94)) if k % 2 else ((-.95, .94), (.48, 1.90))):
            scatola(w, .124, .012, leg, x, .462 - .132 * k, .020, .002)
    b = sbiadito(col("notte"), (.36, .24, .12), .22)
    piatta("La Cambusa", BLACKOPS, -.02, .175, .0328, 2.36, .36, b)
    o_ = metallo("ottone", .25, .3, .5)
    z = pannello(rett(1.42, .28, .02), o_, .010, .032, smusso=.002, y=-.250)
    piatta("caffè · aperitivi", MARCELLUS, 0, -.250, z, 1.12, .125, liscio((.03, .02, .015), .5, .1), grasso=.003)
    viti(1.32, .19, z - .001, metallo("ottone"), .008, 0, -.250)


costruisci_tutte()
