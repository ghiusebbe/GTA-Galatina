"""Altre cinquanta insegne nuove (decimo giro, dicembre 2026), soprattutto nei paesi piccoli: una funzione per insegna.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Attrezzi in insegne_officina.py e insegne_sagome.py. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


def granuloso(chiaro, scuro_, grana=14, rilievo=.004, ruvido=.85):
    """Terra, farina, spezie: due toni mescolati a chiazze, opachi e un po' ruvidi."""
    t = O.Nodi("granuloso")
    n = t.rumore(grana, 6)
    t.rilievo(n, rilievo, .6)
    return t.fine(t.mescola(t.fra(n, .38, .62), chiaro, scuro_), ruvido, 0, .1)


def corda_(c=(.66, .52, .32)):
    return vero("rough_linen", .07, tinge=c, forza=.75, luce=1.3)


def anello(a, b, spesso, n=48):
    """Un cerchio (o un ovale) vuoto: da dare a sagomato."""
    return [ovale(a, b, n), ovale(a - spesso, b - spesso, n)[::-1]]


def rosa_(x, y, r, z, tinte, giro=0.):
    """Una rosa di lamiera a strati: cinque petali tondi per giro, sempre più piccoli."""
    for k, c in enumerate(tinte):
        q = 1 - .24 * k
        petali = [spostata(poligono(18, r * .46 * q), x + r * .50 * q * math.cos(math.radians(72 * i + giro + 36 * k)), y + r * .50 * q * math.sin(math.radians(72 * i + giro + 36 * k))) for i in range(5)]
        sagomato([fusa(*petali, spostata(poligono(18, r * .5 * q), x, y), tondo=.004)], .006, c, z + .006 * k, .002)
    sagomato([spostata(poligono(14, r * .13), x, y)], .006, tinte[0], z + .006 * len(tinte), .002)


@insegna("lecce_terlamica")
def f():
    """Fruttivendolo: la terra dell'orto vista di taglio, coi ciuffi di carote, cipolle e lattuga che spuntano sopra."""
    strada((3.2, 1.35))
    r = random.Random(5)
    verdi = [pittura(c, .15, lucido=.2) for c in ("bosco", "verde", "oliva")]
    ar, bi = pittura("arancio", .15, lucido=.3), pittura("cipria", .1, lucido=.3)
    for i in range(11):
        x, tipo = -1.27 + .254 * i, i % 3
        if tipo == 0:                                                  # carota: la spalla arancione e il ciuffo a piuma
            sagomato([spostata(ovale(.062, .085), x, .150)], .020, ar, .016, .008)
            f_ = [(g, r.uniform(.24, .34), .034) for g in range(48, 140, 14)]
        elif tipo == 1:                                                # lattuga: larga e bassa
            f_ = [(g, r.uniform(.17, .23), .130) for g in range(15, 170, 25)]
        else:                                                          # cipolla: foglie dritte
            sagomato([spostata(ovale(.080, .080), x, .150)], .020, bi, .016, .008)
            f_ = [(g, r.uniform(.30, .40), .042) for g in (66, 84, 98, 116)]
        for j, (g, l, w) in enumerate(f_):
            sagomato([goccia(x, .165, l, w, g)], .004, verdi[(j + tipo) % 3], .018 + .0045 * j, .001)
    xs = [-1.45 + 2.90 * i / 90 for i in range(91)]
    suolo = [(x, .175 + .016 * math.sin(5 * x) + r.uniform(-.007, .007)) for x in xs[::-1]] + [(-1.45, -.54), (1.45, -.54)]
    z = pannello(suolo, granuloso((.200, .105, .052), (.115, .058, .030), 20, .010), .040, .046, smusso=.006)
    for _ in range(46):                                                # i sassolini
        x, y = r.uniform(-1.38, 1.38), r.uniform(-.50, .11)
        if abs(x) > 1.16 or y > .06 or y < -.46:
            sagomato([spostata(ovale(r.uniform(.012, .026), r.uniform(.010, .017), 14), x, y, r.uniform(0, 90))], .006, pittura(r.choice(("sabbia", "tortora", "terracotta")), .1, lucido=0), z - .002, .003)
    piatta("Terra Amica", LECKERLI, 0, -.130, z, 2.10, .345, pittura("panna", .08))
    piatta("frutta · verdura", LECKERLI, 0, -.400, z, 1.02, .125, pittura("giallo", .05))


@insegna("lecce_semiselio")
def f():
    """Ristorante: metà insegna scherza e metà no: di qua lettere storte e colorate, di là la targa di marmo."""
    strada((3.2, 1.25))
    a = [(-1.46 + .030 * math.sin(14 * y), y) for y in (.48 - .96 * i / 40 for i in range(41))]
    z = pannello(a + [(0, -.48), (0, .48)], pittura("giallo", .15, lucido=.3), .030, .012)
    for c, x, y, g, t in (("S", -1.15, .070, 12, "rosso"), ("E", -.80, -.060, -9, "verde"), ("M", -.44, .080, 7, "blu"), ("I", -.13, -.040, -13, "fucsia")):
        piatta(c, LILITA, x, y, z, None, .42, pittura(t, .08), gradi=g)
    r = random.Random(2)
    for k in range(20):
        x, y = r.uniform(-1.38, -.08), r.choice((-1, 1)) * r.uniform(.335, .435)
        sagomato([spostata([poligono(12, .017), rett(.045, .014, .003), poligono(3, .022)][k % 3], x, y, r.uniform(0, 180))], .0008, pittura(("rosso", "verde", "blu", "fucsia", "bianco")[k % 5], .05), z, .0001)
    z = pannello(spostata(rett(1.46, .96, .002), .73, 0), marmo(), .036, .010, smusso=.004)
    ner = pittura("nero", .05, lucido=0)
    piatta("SERIO", CINZEL, .73, .075, z, 1.18, .285, ner, peso=700)
    scatola(.40, .005, .0006, ner, .73, -.150, z, 0)
    piatta("cucina salentina", CINZEL, .73, -.255, z, 1.08, .088, ner, peso=700)
    for x in (.075, 1.385):
        for y in (-.40, .40):
            borchia(x, y, z, .015, metallo("ottone"))


@insegna("tuglie_almelissa")
def f():
    """Intimo: il corsetto di raso lilla allacciato ai due lati col nastro bianco, e il pizzo che spunta dal bordo."""
    strada((3.2, 1.25))
    lil, piz, nas = stoffa("lilla", .22, .2), pittura("panna", .05, lucido=0), stoffa("panna", .10, .1)
    pannello(smerlata(2.90, 1.02, .040), piz, .006, .010, smusso=.001)
    sagomato([spostata(poligono(10, .013), x, s * .492) for s in (-1, 1) for x in (-1.38 + .0806 * i for i in range(35))], .0008, liscio(col("viola"), .9, 0), .0166, .0001)
    z = pannello(rett(1.98, .90, .02), lil, .030, .016, smusso=.012)
    for s in (-1, 1):
        pannello(rett(.215, .90, .02), lil, .030, .016, x=s * 1.300, smusso=.012)
        pannello(rett(.215, .90, .004), stoffa("viola", .22), .004, .016, x=s * 1.090, smusso=.001)
        occhi = [(-.36 + .144 * i) for i in range(6)]
        for i, y in enumerate(occhi):
            for x in (.945, 1.235):
                sagomato([poligono(18, .021), poligono(18, .011)[::-1]], .006, metallo("cromo", .1, .1, .2), z, .002, s * x, y)
            if i < 5:
                for k, (x0, x1) in enumerate(((.945, 1.235), (1.235, .945))):
                    tubo([(s * x0, y, z + .002), (s * (x0 + x1) / 2, y + .072, z + .010 + .012 * k), (s * x1, y + .144, z + .002)], .0095, nas)
    piatta("Almelissa", PARISIENNE, 0, .075, z, 1.60, .46, pittura("viola", .05), grasso=.006)
    piatta("intimo · pigiami · casa", PLAYFAIR, 0, -.280, z, 1.26, .098, pittura("viola", .05))


@insegna("nardo_dressina")
def f():
    """Sartoria e abbigliamento: il foglio del cartamodello, con le linee tratteggiate e gli spilli."""
    strada((3.2, 1.25))
    z = pannello(rotta(2.90, 1.06, .003, .09, 4), liscio((.60, .45, .27), .85, 0, .4), .006, .012, smusso=.001)
    blu, ros, ner = (plastica(c, .7, 0) for c in ("blu", "carminio", "nero"))
    linee = ((curva([(-1.34, -.44), (-1.32, .10), (-1.12, .40), (-.80, .44), (-.55, .28), (-.10, .40), (.40, .42)], False, 10), blu, .042),
             (curva([(-1.24, -.44), (-1.20, .02), (-.98, .30), (-.60, .10), (-.20, -.38), (.10, -.46)], False, 10), ros, .034),
             (curva([(1.38, .44), (1.26, .06), (1.34, -.44)], False, 10), blu, .042), (curva([(.52, .46), (.98, .36), (1.12, -.02), (1.02, -.46)], False, 10), ros, .034),
             (curva([(.30, -.47), (.80, -.40), (1.38, -.30)], False, 10), ner, .050), (curva([(-1.38, .47), (-.30, .47), (.90, .47), (1.38, .30)], False, 10), ner, .050))
    for l, m, p in linee:
        cuciti(l, m, z, p, .0032)
    pannello(ovale(1.02, .335, esp=.75), liscio((.66, .51, .32), .85, 0, .3), .0006, z + .0008, smusso=.0001)
    piatta("Dressina", KAUSHAN, 0, .050, z + .0024, 1.66, .40, pittura("blu", .06, lucido=0))
    piatta("moda · accessori", KAUSHAN, 0, -.225, z + .0024, .98, .115, pittura("carminio", .06, lucido=0))
    acc = metallo("acciaio", .15, 0, .2)
    for x, y, g, c in ((-1.37, .455, -40, "rosso"), (1.37, .455, 215, "giallo"), (-1.37, -.455, 30, "bianco"), (1.37, -.455, 150, "verde")):
        t = math.radians(g)
        tubo([(x, y, z + .018), (x + .15 * math.cos(t), y + .15 * math.sin(t), z + .003)], .0036, acc, morbido=False)
        borchia(x, y, z + .018, .021, plastica(c, .15, .8))


@insegna("casarano_momo")
def f():
    """Cucina di casa: lo strofinaccio di lino con le righe rosse, appeso per i due occhielli."""
    strada((3.2, 1.3))
    lin, ros, ott = stoffa("panna", .26, .3), stoffa("carminio", .26, .2), metallo("ottone")
    giu = lambda x: -.500 + .018 * math.sin(4.2 * x + .6)
    su = lambda x: .455 - .060 * (1 - (x / 1.40) ** 2) + .008 * math.sin(9 * x)
    xs = [-1.40 + 2.80 * i / 80 for i in range(81)]
    fascia = lambda a, b: [(x, giu(x)) for x in xs if a <= x <= b] + [(x, su(x)) for x in xs[::-1] if a <= x <= b]
    z = pannello(fascia(-2, 2), lin, .012, .020, smusso=.005)
    for a, b in ((-1.24, -1.13), (-1.10, -1.06), (-1.03, -.99), (.99, 1.03), (1.06, 1.10), (1.13, 1.24)):
        sagomato([[(x, giu(x) + .002) for x in (a, (a + b) / 2, b)] + [(x, su(x) - .002) for x in (b, (a + b) / 2, a)]], .0008, ros, z, .0001)
    for k, v in ((0, .055), (1, .090)):
        sagomato([[(x, giu(x) + v) for x in xs] + [(x, giu(x) + v + .016) for x in xs[::-1]]], .0008, ros, z + .001, .0001)
    for s in (-1, 1):
        borchia(s * 1.36, .555, .030, .030, ott)
        tubo([(s * 1.385, .440, .024), (s * 1.40, .530, .050), (s * 1.36, .585, .060), (s * 1.32, .530, .050), (s * 1.335, .430, .024)], .010, ros)
    piatta("Momò", PACIFICO, 0, .050, z + .0010, 1.18, .46, ros)
    piatta("cucina di casa", PACIFICO, 0, -.300, z + .0010, .86, .130, stoffa("blu", .26, .2))


@insegna("nardo_il_sacro_boccale")
def f():
    """Pub: un polittico a fondo oro, con il boccale nell'aureola al posto del santo."""
    strada((3.2, 1.5))
    leg, oro, ros = vero("dark_wood", 1.2, 90, luce=1.2), metallo("oro", .36, .15, .35), pittura("carminio", .12, lucido=.2)
    def ogiva(w, h, su, x):
        arco_ = [(-w / 2 + w * math.cos(t), math.sin(t) / math.sin(math.pi / 3) * su + h) for t in (math.pi / 3 * i / 16 for i in range(17))]
        return [(x + a, b) for a, b in [(-w / 2, -.37), (w / 2, -.37)] + arco_ + [(-a, b) for a, b in arco_[-2::-1]]]
    sagome_ = [ogiva(1.02, .02, .36, -.93), ogiva(1.02, .02, .36, .93), ogiva(.84, .20, .46, 0)]
    z = pannello(fusa(*sagome_, spostata(rett(2.92, .22, .01), 0, -.440), allarga=.022, tondo=.004), leg, .050, .010, smusso=.010)
    for k, a in enumerate(sagome_):
        q = max(margine([a], -.020, .003), key=len)
        zz = pannello(q, oro if k < 2 else pittura("blu", .12, lucido=.2), .006, z - .002, orlo=oro if k == 2 else None, largo=.016, alto=.006, smusso=.001)
    sagomato([goccia(0, .110, .46 if g % 2 else .35, .042, 22.5 * g) for g in range(16)], .0008, oro, zz, .0001)
    sagomato(anello(.265, .265, .018), .003, oro, zz + .001, .001, 0, .110)
    sagomato([poligono(60, .247)], .0010, ros, zz + .0012, .0002, 0, .110)
    bir, sch = pittura("ocra", .05, lucido=.6), pittura("panna", .05)
    sagomato([spostata(b, .118, .075) for b in anello(.085, .092, .028)], .004, sch, zz + .0024, .001)
    sagomato([rett(.215, .270, .020)], .006, bir, zz + .0030, .002, -.010, .065)
    for x in (-.075, -.010, .055):
        scatola(.018, .200, .001, pittura("mattone", .05), x, .050, zz + .0090, 0)
    sagomato([fusa(*[spostata(poligono(20, q), x, y) for x, y, q in ((-.105, .205, .046), (-.045, .230, .056), (.025, .228, .052), (.085, .208, .044))], spostata(rett(.22, .055, .02), -.010, .195), tondo=.004)], .008, sch, zz + .0060, .003)
    for x, t in ((-.93, "il Sacro"), (.93, "Boccale")):
        piatta(t, GOTICO, x, -.060, z + .005, .86, .29, ros)
    piatta("birre alla spina · musica", GOTICO, 0, -.452, z + .0006, 1.62, .120, oro)


@insegna("corigliano_malumore")
def f():
    """Regali: la nuvola nera di lamiera, con le gocce che pendono dai fili."""
    strada((3.2, 1.35))
    c = [(-1.08, .10, .30), (-.62, .28, .34), (-.05, .32, .32), (.48, .24, .36), (.98, .10, .32), (1.20, .02, .24), (-1.24, .00, .20)]
    nuv = fusa(*[spostata(poligono(50, q), x, y) for x, y, q in c], spostata(rett(2.66, .34, .15), -.02, -.030), tondo=.02)
    r, fil = random.Random(6), metallo("acciaio", .3, 0, .3)
    for i in range(13):
        x, y = -1.20 + .20 * i, r.uniform(-.455, -.335)
        tubo([(x, -.15, .030), (x, y + .085, .030)], .0028, fil, morbido=False)
        lato = [(.034 * math.sin(math.pi * t) * (1 - t) ** .35 * 1.5, .090 - .165 * (1 - t)) for t in (k / 14 for k in range(15))]
        sagomato([[(x + a, y + b) for a, b in lato] + [(x - a, y + b) for a, b in lato[-2:0:-1]]], .014, plastica(("azzurro", "celeste", "blu")[i % 3], .12, .8), .024, .005)
    z = pannello(nuv, pittura("ardesia", .25, lucido=.3), .040, .036, smusso=.016)
    sagomato([max(margine([nuv], -.050, .004), key=len), max(margine([nuv], -.062, .004), key=len)[::-1]], .0008, pittura("grigio", .1), z, .0001)
    piatta("Malumore", FREDOKA, -.02, .165, z, 1.92, .330, pittura("panna", .06))
    piatta("idee regalo", FREDOKA, -.02, -.090, z, .76, .115, pittura("celeste", .05))


@insegna("lecce_la_barlique")
def f():
    """Bar: la tovaglia di carta con i cerchi di vino lasciati dai bicchieri, e il nome scritto col dito nel vino."""
    strada((3.2, 1.25))
    car = (.78, .74, .65)
    z = pannello(rotta(2.90, 1.04, .004, .05, 11), liscio(car, .85, 0, .3), .006, .012, smusso=.001)
    r = random.Random(14)
    for k, (x, y, q, l) in enumerate(((-1.10, .235, .225, .030), (-.98, -.255, .175, .022), (1.12, .180, .215, .026), (.90, -.290, .165, .020), (1.24, -.325, .150, .016))):
        f_ = [r.uniform(-.5, .5) for _ in range(6)]
        giro_ = lambda rr, s: [(x + (rr + s * sum(f_[j] * math.sin((j + 1) * t + j) for j in range(6))) * math.cos(t), y + (rr + s * sum(f_[j] * math.cos((j + 1) * t) for j in range(6))) * math.sin(t)) for t in (2 * math.pi * i / 70 for i in range(70))]
        sagomato([giro_(q, .005), giro_(q - l, .008)[::-1]], .0006, sbiadito((.30, .020, .050), (.60, .36, .36), .45, 11), z + .0009 * k, .0001)
        sagomato([giro_(q - .003, .005), giro_(q - .009, .005)[::-1]], .0006, pittura((.22, .010, .030), .3, lucido=0), z + .0009 * k + .0007, .0001)
    vin = sbiadito((.30, .014, .045), (.52, .20, .24), .10, 8)
    for _ in range(16):
        sagomato([spostata(poligono(12, r.uniform(.004, .013)), r.uniform(-1.35, 1.35), r.choice((-1, 1)) * r.uniform(.36, .48))], .0006, vin, z + .005, .0001)
    piatta("La Barrique", KAUSHAN, 0, .055, z + .006, 1.90, .40, vin)
    piatta("caffè · aperitivi", KAUSHAN, 0, -.270, z + .006, .98, .115, pittura("ardesia", .05, lucido=0))


@insegna("leuca_maru")
def f():
    """Bar sul porto: la cima da ormeggio piegata a formare il nome, inchiodata su assi azzurre."""
    strada((3.2, 1.1))
    z = pannello(rett(2.90, .98, .008), vero("blue_painted_planks", 1.5, 90, luce=1.1), .030, .010, smusso=.005)
    cor = corda_()
    for k, a in enumerate(lettere(testo="Marù", font=PACIFICO, larg=1.62, neon=True)):
        tubo([(px - .02, py + .075, z + .026 + .004 * (k % 2)) for px, py in a[::2] + a[-1:]], .0265, cor, morbido=False)
    b = rett(2.74, .82, .08)
    tubo([(x, y, z + .008) for x, y in b], .0135, cor, True, False)
    z2 = pannello(rett(1.78, .150, .010), pittura("panna", .25, legno=True), .012, z, y=-.300, smusso=.003)
    piatta("caffè in ghiaccio · panini", FREDOKA, 0, -.300, z2, 1.56, .100, pittura("blu", .08))


@insegna("lecce_dimora_della_caramella")
def f():
    """Dolciumi: la cornice è un bastoncino di zucchero bianco e rosso piegato attorno al nome."""
    strada((3.2, 1.25))
    a = fitto(rett(2.78, .98, .24), .008)
    z = pannello(rett(2.78, .98, .24), pittura("menta", .10, lucido=.3), .024, .012)
    ros, bia = plastica("rosso", .10, .9), plastica("bianco", .10, .9)
    n = 58
    per = len(a) / n
    for i in range(n):
        q = [a[int(per * i + k) % len(a)] for k in range(int(per) + 2)]
        tubo([(x, y, z + .010) for x, y in q[::3] + q[-1:]], .050 if i % 2 else .0503, ros if i % 2 else bia, morbido=False)
    piatta("Dimora della", SHRIK, 0, .250, z, 1.10, .165, pittura("carminio", .05))
    piatta("Caramella", SHRIK, 0, -.010, z + .0004, 1.92, .325, pittura("rosso", .06))
    piatta("dolci · confetti", SHRIK, 0, -.285, z, .96, .115, pittura("petrolio", .05))


@insegna("leuca_muretto")
def f():
    """Alimentari: un pezzo di muretto a secco, e l'asse di legno infilata fra le pietre."""
    strada((3.2, 1.25))
    r = random.Random(19)
    pie = [vero("sandstone_cracks", .9, 35 * k, tinge=c, forza=.6, luce=1.15, lucido=0) for k, c in enumerate(((.62, .54, .42), (.52, .45, .36), (.70, .62, .50), (.58, .47, .34)))]
    pannello(rett(2.74, .86, .03), pittura("cacao", .1, lucido=0), .012, .008, y=-.050)
    y = -.545
    while y < .40:
        h, x = r.uniform(.135, .200), -1.46 + r.uniform(0, .04)
        while x < 1.36:
            w = min(r.uniform(.17, .42), 1.47 - x)
            if w < .10:
                break
            hh = h + (r.uniform(-.045, .075) if y + h >= .40 else r.uniform(-.008, .004))
            b = [(px + r.uniform(-.013, .013), py + r.uniform(-.010, .010)) for px, py in ((-w / 2, -hh / 2), (0, -hh / 2 - .004), (w / 2, -hh / 2), (w / 2 + .004, 0), (w / 2, hh / 2), (0, hh / 2 + .006), (-w / 2, hh / 2), (-w / 2 - .004, 0))]
            sagomato([curva([(px * .965, py * .955) for px, py in b], True, 5)], r.uniform(.055, .085), r.choice(pie), .012, .018, x + w / 2, y + hh / 2)
            x += w
        y += h
    z = pannello(rotta(2.06, .56, .005, .12, 8), vero("rough_wood", 1.1, 90, tinge=(.46, .30, .16), forza=.4, luce=1.35), .030, .092, y=-.055, gradi=-.8, smusso=.006)
    piatta("MURETTO", STAAT, 0, -.005, z, 1.78, .335, pittura("panna", .22, lucido=0), gradi=-.8, spazio=.04)
    piatta("spesa di tutti i giorni", STAAT, 0, -.255, z, 1.24, .098, pittura("panna", .15, lucido=0), gradi=-.8, spazio=.03)


@insegna("lecce_maccheloni")
def f():
    """Ristorante: la scatola della pasta, di cartone verde, con la finestra da cui si vedono i maccheroni."""
    strada((3.2, 1.25))
    r = random.Random(7)
    fin = spostata(ovale(.50, .385, 70, .72), .86, .010)
    pannello(rett(2.80, 1.00, .01), liscio((.055, .040, .025), .8, 0), .008, .010)
    pas, buio = [liscio(c, .45, .25, .1) for c in ((.80, .52, .15), (.74, .46, .12), (.86, .60, .22))], liscio((.20, .10, .025), .8, 0)
    for k in range(135):
        x, y, g = .86 + r.uniform(-.56, .56), r.uniform(-.44, .46), math.radians(r.gauss(14, 34))
        l, z = r.uniform(.090, .115), .030 + .040 * (k / 135)
        dx, dy = l * math.cos(g), l * math.sin(g)
        tubo([(x - dx, y - dy, z), (x - dx * .3, y - dy * .3 + .010, z + .004), (x + dx * .3, y + dy * .3 + .010, z + .004), (x + dx, y + dy, z)], .033, pas[k % 3])
        for s in (-1, 1):
            tubo([(x + s * dx * .97, y + s * dy * .97, z), (x + s * dx * 1.012, y + s * dy * 1.012, z)], .0225, buio, morbido=False)
    ver, cre = pittura("bosco", .12, lucido=.25, sporco=.25), pittura("crema", .05)
    z = .118
    sagomato([rett(2.88, 1.06, .012), fin[::-1]], .012, ver, z - .012, .002)
    for w, h, x, y in ((2.88, .020, 0, .520), (2.88, .020, 0, -.520), (.020, 1.06, -1.430, 0), (.020, 1.06, 1.430, 0)):
        scatola(w, h, .102, ver, x, y, .006, .001)
    sagomato([max(margine([fin], .030, .002), key=len), max(margine([fin], .012, .002), key=len)[::-1]], .0008, cre, z, .0001)
    piatta("Maccheroni", OLEO, -.555, .105, z, 1.60, .37, cre)
    piatta("cucina salentina", OLEO, -.555, -.215, z, 1.02, .120, pittura("giallo", .05))
    for y in (.455, -.455):
        scatola(2.76, .010, .0008, pittura("giallo", .05), 0, y, z, 0)


@insegna("aradeo_la_puccia_carda")
def f():
    """Forno: il guantone da forno steso, rosso e trapuntato, che la puccia scotta."""
    strada((3.2, 1.3))
    ros, cre = stoffa("rosso", .24, .25), stoffa("panna", .24, .2)
    a = curva([(-1.10, .30), (-.55, .285), (-.30, .33), (-.08, .50), (.20, .585), (.44, .545), (.47, .440), (.34, .345), (.42, .290), (.90, .265), (1.28, .180), (1.465, -.100), (1.32, -.385), (.90, -.480), (0, -.505), (-1.10, -.490)], False, 9)
    z = pannello(a, ros, .046, .012, smusso=.020)
    lim, filo = max(margine([a], -.035, .004), key=len), plastica("carminio", .8, 0)
    for s in (-1, 1):
        for i in range(-16, 17):
            x0, dentro_ = i * .185, []
            for k in range(80):
                x, y = x0 + s * (-.62 + 1.24 * k / 79), -.62 + 1.24 * k / 79
                if nel_pieno(x, y, [lim]) and not (abs(x - .13) < 1.12 and -.395 < y < .185):
                    dentro_.append((x, y))
                elif len(dentro_) > 3:
                    cuciti(dentro_, filo, z - .0015, .026, .0030)
                    dentro_ = []
                else:
                    dentro_ = []
            if len(dentro_) > 3:
                cuciti(dentro_, filo, z - .0015, .026, .0030)
    zc = pannello(rett(.40, .90, .05), cre, .056, .010, x=-1.255, y=-.095, smusso=.020)
    for k in (-1, 0, 1):
        scatola(.030, .87, .0010, ros, -1.255 + .095 * k, -.095, zc - .0005, 0)
    tubo([(-1.40, .330, .030), (-1.47, .400, .040), (-1.44, .500, .040), (-1.36, .470, .040), (-1.33, .330, .030)], .014, cre)
    piatta("La Puccia Carda", PAYTONE, .13, -.050, z, 2.02, .290, cre)
    piatta("pane · pucce", PAYTONE, .13, -.310, z, .92, .120, stoffa("giallo", .24, .1))


@insegna("corigliano_lavi_tu")
def f():
    """Lavanderia: l'etichetta di raso cucita dentro i vestiti, coi simboli del lavaggio."""
    strada((3.2, 1.25))
    zig = [(1.42 + (.030 if i % 2 else 0), -.50 + 1.00 * i / 20) for i in range(21)]
    z = pannello(zig + [(-x, y) for x, y in zig[::-1]], stoffa("panna", .16, .25), .008, .014, smusso=.002)
    ner, ros = plastica("nero", .7, 0, 0), plastica("rosso", .7, 0)
    for x in (-1.33, 1.33):
        cuciti([(x, -.47), (x, .47)], ros, z, .046, .0042)
    piatta("LAVI TU", MONT, 0, .240, z, 1.66, .300, ner, peso=800, spazio=.05)
    def linea(p, chiuso=False):
        tubo([(x, y, z) for x, y in p], .0085, ner, chiuso, False)
    y0, l = -.105, .105
    x = -.84                                                           # la vaschetta coi trenta gradi
    linea([(x - l * 1.25, y0 + .085), (x - l, y0 - l), (x + l, y0 - l), (x + l * 1.25, y0 + .085)])
    linea([(x - l * 1.18 + l * 2.36 * i / 24, y0 + .055 + .014 * math.sin(i * math.pi / 3)) for i in range(25)])
    piatta("30", MONT, x, y0 - .030, z, None, .082, ner, peso=800)
    linea([(-.42 - l * 1.1, y0 - l), (-.42 + l * 1.1, y0 - l), (-.42, y0 + l)], True)
    linea([(-l, y0 - l), (l, y0 - l), (l, y0 + l), (-l, y0 + l)], True)
    linea([(px, py + y0) for px, py in poligono(30, l * .80)], True)
    x = .42                                                            # il ferro da stiro
    linea([(x - l * 1.3, y0 - l * .85), (x + l * 1.3, y0 - l * .85), (x + l * 1.05, y0 + l * .80), (x - l * .45, y0 + l * .80)] , False)
    linea([(x - l * 1.3, y0 - l * .85), (x - l * .95, y0 + .010), (x + l * 1.16, y0 + .010)])
    linea([(.84 + px, py + y0) for px, py in poligono(36, l)], True)
    piatta("P", MONT, .84, y0, z, None, .105, ner, peso=800)
    piatta("lavanderia · stireria", MONT, 0, -.355, z, 1.40, .108, ros, peso=700)


@insegna("lecce_buco_d_argento")
def f():
    """Gioielleria: una lastra d'argento con un buco vero, bordato d'oro, al posto della O."""
    strada((3.2, 1.2))
    a, b = ovale(1.45, .50, 140, .62), spostata(poligono(80, .172), .385, .135)
    sagomato([a, b[::-1]], .034, metallo("alluminio", .22, .05, .20), .012, .010)
    z = .0464
    sagomato([max(margine([a], -.034, .003), key=len), max(margine([a], -.041, .003), key=len)[::-1]], .0008, pittura("ardesia", 0), z, .0001)
    oro, ner = metallo("oro", .2, 0, .15), pittura("ardesia", 0, lucido=.3)
    sagomato([spostata(poligono(80, .190), .385, .135), spostata(poligono(80, .164), .385, .135)[::-1]], .046, oro, .006, .005)
    piatta("BUC", MARCELLUS, .165, .135, z, None, .315, ner, ancora="d", grasso=.008, spazio=.03)
    piatta("D'ARGENTO", MARCELLUS, 0, -.155, z, 1.36, .165, ner, grasso=.004, spazio=.08)
    piatta("oro · argento", MARCELLUS, 0, -.355, z, .78, .092, ner, grasso=.003)


@insegna("lecce_la_guglia_di_merlino")
def f():
    """Ristorante: la pergamena del mago srotolata fra due bastoni, scritta in rosso e sigillata con la ceralacca."""
    strada((3.2, 1.3))
    t = O.Nodi("pergamena")
    per = t.fine(t.sporca(t.mescola(t.fra(t.rumore((2.2, 2.8, 1), 6), .36, .66), (.74, .59, .36), (.55, .38, .19)), .45), .8, 0, .1)
    r = random.Random(23)
    xs = [-1.30 + 2.60 * i / 70 for i in range(71)]
    bordo = lambda s: [(x, s * (.435 + .014 * math.sin(6 * x + s) + r.uniform(-.006, .006))) for x in xs]
    z = pannello(bordo(-1) + bordo(1)[::-1], per, .006, .040, smusso=.001)
    leg = vero("dark_wood", .8, luce=1.2)
    for s in (-1, 1):
        tornito([(.064, -.455), (.067, -.20), (.064, .10), (.067, .455)], per, s * 1.325, 0, .062)
        tornito([(0, -.600), (.030, -.595), (.042, -.565), (.030, -.535), (.024, -.515), (.050, -.480), (.024, -.450), (.024, .450), (.050, .480), (.024, .515), (.030, .535), (.042, .565), (.030, .595), (0, .600)], leg, s * 1.325, 0, .062)
    ros, ner = pittura("carminio", .10, lucido=0), pittura("cacao", .12, lucido=0)
    piatta("La Guglia di", GOTICO, -.02, .265, z, 1.20, .195, ner)
    piatta("Merlino", GOTICO, -.02, -.030, z + .0004, 1.70, .380, ros)
    piatta("cucina salentina", GOTICO, -.02, -.320, z, 1.02, .115, ner)
    figura_("falling-star", -.98, .230, z, .25, pittura("notte", .1))
    cer = plastica((.42, .018, .020), .25, .7)
    sagomato([[((.105 + .009 * math.sin(5 * q) + .006 * math.sin(9 * q + 1)) * math.cos(q), (.105 + .009 * math.sin(5 * q) + .006 * math.sin(9 * q + 1)) * math.sin(q)) for q in (2 * math.pi * k / 60 for k in range(60))]], .018, cer, z, .008, 1.02, -.245)
    sagomato(anello(.074, .074, .010), .005, cer, z + .017, .002, 1.02, -.245)
    piatta("M", GOTICO, 1.02, -.245, z + .0185, None, .080, plastica((.56, .035, .035), .25, .7))


@insegna("casarano_anna_e_il_lupo")
def f():
    """Scarpe e borse: la lamiera verde bosco con quattro unghiate, e la luce rossa che esce dagli strappi."""
    strada((3.2, 1.25), alone=.20)
    a = rett(2.88, 1.02, .02)
    tagli = []
    for k in range(4):
        x, l = .62 + .205 * k, (.40, .46, .47, .40)[k]
        p = [(x + .16 * t + .05 * t * t, l * t - .01) for t in (-1 + 2 * i / 24 for i in range(25))]
        tagli.append(striscia(p, .078)[0])
    LUCI.append(scatola(1.10, .98, .004, luce("rosso", 1.7), .92, 0, .012, 0))
    ver = pittura("bosco", .28, lucido=.35)
    sagomato([a] + [t[::-1] for t in tagli], .016, ver, .034, .001)
    for t in tagli:                                                    # il labbro di lamiera piegato in fuori
        sagomato([max(margine([t], .011, .001), key=len), t[::-1]], .010, metallo("acciaio", .3, .2, .4), .048, .003)
    z = .0504
    cre = pittura("crema", .10)
    piatta("Anna e il", FREDOKA, -1.30, .265, z, None, .190, cre, ancora="s")
    piatta("Lupo", RYE, -1.30, -.055, z, 1.54, .400, cre, ancora="s")
    piatta("scarpe · borse", FREDOKA, -1.30, -.370, z, None, .110, pittura("salmone", .05), ancora="s")
    for x in (-1.36, 1.36):
        for y in (-.43, .43):
            borchia(x, y, z, .014, metallo("acciaio"))


@insegna("nardo_scataflash")
def f():
    """Pub: la saetta gialla accesa dietro, e davanti la lamiera nera di sbieco col nome di corsa."""
    strada((3.2, 1.35), alone=.22)
    sae = [(.62, .64), (-.52, -.02), (-.10, .02), (-.62, -.62), (.56, .06), (.12, .02)]
    LUCI.append(sagomato([max(margine([sae], .030, .006), key=len)], .012, luce("panna", 1.3), .012, .003))
    LUCI.append(sagomato([sae], .010, luce("giallo", 1.5), .026, .003))
    a = [(-1.47, -.245), (1.33, -.245), (1.47, .245), (-1.33, .245)]
    z = pannello(a, pittura("nero", .15, lucido=.6), .030, .050, orlo=metallo("cromo", .1, .1, .2), largo=.014, alto=.008)
    piatta("SCATAFLASH", RACING, 0, .055, z, 2.44, .275, pittura("giallo", .06))
    piatta("birre artigianali", RACING, 0, -.155, z, 1.10, .098, pittura("panna", .05))


@insegna("lecce_orient_expless")
def f():
    """Pub: la fiancata della carrozza letto, blu notte coi filetti d'oro, i finestrini accesi e le lettere d'ottone."""
    strada((3.2, 1.3), alone=.12)
    blu, ott, leg = pittura((.020, .036, .105), .15, lucido=.7), metallo("ottone", .22, .1, .3), vero("lacquered_cherry_wood", .8, tinge=(.35, .13, .05), forza=.6)
    pannello([(-1.47, .46), (1.47, .46), (1.44, .575), (1.34, .60), (-1.34, .60), (-1.44, .575)], pittura("panna", .3, lucido=.2), .070, .010, smusso=.012)
    z = pannello(rett(2.90, 1.02, .02), blu, .046, .010, y=-.040, smusso=.006)
    for i in range(6):
        x = (i - 2.5) * .468
        sagomato([rett(.392, .330, .050), rett(.352, .290, .035)[::-1]], .012, leg, z - .001, .004, x, .265)
        LUCI.append(sagomato([rett(.354, .292, .035)], .002, luce((.95, .62, .26), .95), z, .0002, x, .265))
        for s in (-1, 1):
            sagomato([[(s * .176, .144), (s * .040, .144), (s * .105, .030), (s * .125, -.144), (s * .176, -.144)][::s]], .003, stoffa("carminio", .2), z + .002, .001, x, .265)
    for y, h in ((.050, .010), (.030, .004), (-.330, .004), (-.350, .010)):
        scatola(2.84, h, .0010, ott, 0, y, z, 0)
    scritta("ORIENT EXPRESS", LIMELIGHT, 0, -.145, z, 2.52, .225, ott, d=.010, smusso=.002)
    piatta("birre · panini", LIMELIGHT, 0, -.445, z, .90, .098, pittura("crema", .05))
    for i in range(30):
        for y in (.442, -.522):
            borchia(-1.40 + .0966 * i, y, z, .0065, blu)


@insegna("leuca_da_totino")
def f():
    """Fioraio: otto vasi di terracotta in fila sulla mensola, una lettera per vaso."""
    strada((3.2, 1.4))
    r = random.Random(31)
    ter, ver, leg = pittura("terracotta", .22, lucido=0, sporco=.45), [pittura(c, .15, lucido=.2) for c in ("bosco", "verde", "oliva", "salvia")], vero("rough_wood", 1.3, 90, tinge=(.45, .28, .14), forza=.5, luce=1.3)
    xs = [-1.265, -.930] + [-.470 + .347 * i for i in range(6)]
    for i, (c, x) in enumerate(zip("DATOTINO", xs)):
        tipo = i % 4
        if tipo == 0:
            f_ = [(g, r.uniform(.26, .38), .060) for g in range(35, 150, 15)]
        elif tipo == 1:
            f_ = [(g, r.uniform(.17, .24), .105) for g in range(10, 175, 22)]
        elif tipo == 2:
            f_ = [(g, r.uniform(.34, .46), .038) for g in range(58, 128, 9)]
        else:
            f_ = [(g, r.uniform(.22, .30), .075) for g in range(20, 165, 18)]
        for j, (g, l, w) in enumerate(f_):
            sagomato([goccia(x, .060, l, w, g)], .004, ver[(i + j) % 4], .030 + .0045 * j, .001)
        if tipo in (0, 3):
            for k in range(3):
                O.fiore(x + r.uniform(-.10, .10), .29 + r.uniform(-.05, .10), .048, pittura(("rosa", "giallo", "rosso", "panna")[(i + k) % 4], .05), pittura("ocra", .05), .075 + .004 * k, 7)
        sagomato([[(x - .118, -.330), (x + .118, -.330), (x + .150, .020), (x - .150, .020)]], .070, ter, .024, .014)
        z = pannello(rett(.332, .095, .012), ter, .082, .022, x=x, y=.040, smusso=.012)
        piatta(c, ALFA, x, -.155, .0944, None, .200, pittura("panna", .10))
    z = pannello(rett(2.92, .185, .010), leg, .110, .010, y=-.430, smusso=.008)
    piatta("fiori · piante", ALFA, 0, -.430, z, 1.06, .110, pittura("panna", .08))


@insegna("lecce_le_quattro_spezielie")
def f():
    """Ristorante: quattro ciotole di spezie viste dall'alto, incassate nella tavola scura sopra al nome."""
    strada((3.2, 1.3))
    z = pannello(rett(2.90, 1.08, .025), vero("smoked_walnut_veneer", 1.7, 90, tinge=(.22, .12, .06), forza=.4, luce=1.15), .036, .010, smusso=.008)
    cer = liscio(col("panna"), .15, .8, .1)
    for k, (a, b) in enumerate((((.78, .42, .030), (.62, .30, .015)), ((.52, .060, .020), (.36, .030, .012)), ((.26, .30, .085), (.15, .19, .045)), ((.24, .115, .050), (.12, .055, .024)))):
        x = (k - 1.5) * .640
        tornito([(.0, .004), (.205, .004), (.226, .020), (.232, .030), (.222, .036), (.206, .026), (.190, .012), (0, .010)], cer, x, .225, z - .002, "Z", 60)
        tornito([(.188, .012), (.150, .026), (.100, .040), (.040, .050), (0, .052)], granuloso(a, b, 60, .006), x, .225, z, "Z", 50)
    piatta("Le Quattro Spezie", BERK, 0, -.170, z, 2.44, .300, pittura("panna", .08))
    piatta("cucina salentina", BERK, 0, -.415, z, 1.02, .115, pittura("ocra", .05))


@insegna("lecce_cartoon_mondo")
def f():
    """Giocattoli: il monoscopio della televisione, quello che si vedeva aspettando i cartoni."""
    strada((3.2, 1.3), alone=.05)
    z = pannello(rett(2.90, 1.10, .10), plastica("nero", .25, .6), .060, .010, smusso=.016)
    a = rett(2.78, .98, .06)
    z = pannello(a, plastica((.33, .35, .36), .3, .4), .001, z, smusso=.0002)
    bia = plastica((.62, .64, .64), .3, .3, 0)
    for i in range(-9, 10):
        scatola(.007, .97, .0005, bia, i * .150, 0, z, 0)
    for j in range(-3, 4):
        scatola(2.76, .007, .0005, bia, 0, j * .150, z + .0001, 0)
    q = ovale(1.06, .465, 120)
    z = pannello(q, bia, .0010, z + .0008, smusso=.0002)
    barre = ("panna", "giallo", "acqua", "verde", "fucsia", "rosso", "blu")
    q = ovale(1.04, .447, 120)
    for i, c in enumerate(barre):
        sagomato(dentro([spostata(rett(2.08 / 7 + .001, .40, .0005), (i - 3) * 2.08 / 7, .260)], q), .0008, plastica(c, .3, .3), z, .0001)
    for i in range(16):
        sagomato(dentro([spostata(rett(2.08 / 16, .10, .0005), (i - 7.5) * 2.08 / 16, -.250)], q), .0008, plastica((.015,) * 3 if i % 2 else (.78,) * 3, .3, .3), z, .0001)
    sagomato(dentro([spostata(rett(2.2, .20, .0005), 0, -.395)], q), .0008, plastica("giallo", .3, .3), z, .0001)
    z = pannello(rett(2.52, .370, .012), plastica((.012, .012, .014), .25, .5), .0012, z + .0010, y=-.010, smusso=.0003)
    piatta("MONDO CARTOON", BANGERS, 0, -.010, z, 2.30, .275, plastica("panna", .3, .3))
    piatta("giochi · giocattoli", BANGERS, 0, -.375, z, .86, .096, plastica("nero", .3, .3))


@insegna("maglie_la_tana_del_lupporo")
def f():
    """Trattoria: il tronco cavo steso, con la tana scura in mezzo e il nome che ci sta dentro."""
    strada((3.2, 1.1))
    r = random.Random(41)
    xs = [-1.44 + 2.62 * i / 60 for i in range(61)]
    cor = lambda s: [(x, s * (.440 + .012 * math.sin(7 * x + s) + r.uniform(-.013, .013))) for x in xs]
    z = pannello(cor(-1) + cor(1)[::-1], vero("rough_wood", .55, 90, tinge=(.24, .13, .065), forza=.6, luce=1.15), .080, .010, smusso=.034)
    leg = vero("coated_pine_02", 1.2, tinge=(.66, .44, .22), forza=.5, luce=1.2)
    pannello(ovale(.255, .455, 70), vero("rough_wood", .5, 90, tinge=(.22, .12, .06), forza=.6), .088, .010, x=1.185, smusso=.010)
    zt = pannello(ovale(.222, .420, 70), leg, .002, .099, x=1.185, smusso=.0005)
    for k in range(1, 8):
        sagomato(anello(.222 - .027 * k, .420 - .052 * k, .006, 50), .0006, pittura("marrone", .2, lucido=0), zt, .0001, 1.185 + .006 * math.sin(k), .004 * k)
    buca = ovale(1.10, .315, 90, .80)
    sagomato([max(margine([buca], .034, .004), key=len), buca[::-1]], .014, leg, z - .004, .006, -.270, .055)
    pannello(buca, liscio((.040, .022, .013), .8, .05), .002, z, x=-.270, y=.055, smusso=.0004)
    z += .0030
    gia, cre = pittura("giallo", .10), pittura("crema", .08)
    piatta("La Tana del", RYE, -.270, .195, z, 1.02, .145, cre)
    piatta("LUPPOLO", RYE, -.270, -.045, z, 1.62, .260, gia)
    piatta("cucina salentina", RYE, -.270, -.355, .0935, 1.06, .085, cre)
    ver = [pittura(c, .1, lucido=.2) for c in ("verde", "oliva")]
    for x, y in ((.900, .270), (.780, .345), (-1.340, -.260)):         # i coni del luppolo
        for j in range(4):
            for i in range(4 - (j > 2)):
                sagomato([goccia(x + (i - 1.5 + .25 * (j % 2)) * .034, y + .05 - .036 * j, .062, .044, -90 + (i - 1.5) * 16)], .004, ver[(i + j) % 2], .096 + .0032 * j, .0012)


@insegna("cutrofiano_grigio_chiaro")
def f():
    """Ristorante: la scala dei grigi del colorificio, dal quasi nero al quasi bianco, e il nome che cambia a metà."""
    strada((3.2, 1.2))
    n, w = 14, 2.90
    for i in range(n):
        t = i / (n - 1)
        g = .030 + .62 * t ** 1.7
        pannello(rett(w / n - .006, 1.00 + .035 * math.sin(math.pi * t), .004), pittura((g, g * 1.005, g * 1.0), .10, lucido=.15, sporco=.2), .022, .010 + .0012 * i, x=(i - (n - 1) / 2) * w / n, smusso=.003)
    z = .050
    piatta("GRIGIO", MONT, -.085, .070, z, 1.24, .270, pittura("panna", .05), ancora="d", peso=700)
    piatta("CHIARO", MONT, .085, .070, z, 1.24, .270, pittura("nero", .05), ancora="s", peso=700)
    piatta("ciceri e tria ·", MONT, -.030, -.245, z, None, .098, pittura("panna", .05), ancora="d", peso=600)
    piatta("orecchiette", MONT, .030, -.257, z, None, .098, pittura("nero", .05), ancora="s", peso=600)


costruisci_tutte()
