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
    strada((3.2, 1.45))
    r = random.Random(5)
    verdi = [pittura(c, .15, lucido=.2) for c in ("bosco", "verde", "oliva")]
    ar, bi = pittura("arancio", .15, lucido=.3), pittura("cipria", .1, lucido=.3)
    for i in range(11):
        x, tipo = -1.27 + .254 * i, i % 3
        if tipo == 0:                                                  # carota: la spalla arancione e il ciuffo a piuma
            sagomato([spostata(ovale(.078, .110), x, .175)], .024, ar, .052, .010)
            f_ = [(g, r.uniform(.24, .34), .034) for g in range(48, 140, 14)]
        elif tipo == 1:                                                # lattuga: larga e bassa
            f_ = [(g, r.uniform(.17, .23), .130) for g in range(15, 170, 25)]
        else:                                                          # cipolla: foglie dritte
            sagomato([spostata(ovale(.095, .092), x, .185)], .024, bi, .052, .010)
            f_ = [(g, r.uniform(.30, .40), .042) for g in (66, 84, 98, 116)]
        for j, (g, l, w) in enumerate(f_):
            sagomato([goccia(x, (.270, .165, .265)[tipo], l * (.85, 1.1, .85)[tipo], w, g)], .004, verdi[(j + tipo) % 3], .018 + .0045 * j, .001)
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
    for c, x, y, g, t in (("S", -1.22, .070, 12, "rosso"), ("E", -.91, -.060, -9, "verde"), ("M", -.53, .080, 7, "blu"), ("I", -.20, -.030, -11, "fucsia")):
        piatta(c, LILITA, x, y, z, None, .39, pittura(t, .08), gradi=g)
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
    leg, oro, ros = vero("dark_wood", 1.2, 90, luce=1.2), metallo("oro", .24, .1, .5), pittura("carminio", .12, lucido=.2)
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
    for k, (x, y, q, l) in enumerate(((-1.13, .200, .260, .052), (-1.05, -.290, .175, .034), (1.18, .200, .240, .046), (.93, -.315, .165, .030), (1.27, -.290, .160, .024))):
        f_ = [r.uniform(-.5, .5) for _ in range(6)]
        giro_ = lambda rr, s: [(x + (rr + s * sum(f_[j] * math.sin((j + 1) * t + j) for j in range(6))) * math.cos(t), y + (rr + s * sum(f_[j] * math.cos((j + 1) * t) for j in range(6))) * math.sin(t)) for t in (2 * math.pi * i / 70 for i in range(70))]
        sagomato([giro_(q, .005), giro_(q - l, .008)[::-1]], .0006, sbiadito((.36, .035, .075), (.66, .46, .44), .55, 5), z + .0009 * k, .0001)
        sagomato([giro_(q - .003, .005), giro_(q - .012, .006)[::-1]], .0006, pittura((.22, .010, .030), .3, lucido=0), z + .0009 * k + .0007, .0001)
    vin = sbiadito((.30, .014, .045), (.52, .20, .24), .10, 8)
    for _ in range(16):
        sagomato([spostata(poligono(12, r.uniform(.004, .013)), r.uniform(-1.35, 1.35), r.choice((-1, 1)) * r.uniform(.36, .48))], .0006, vin, z + .005, .0001)
    piatta("La Barrique", KAUSHAN, .02, .055, z + .006, 1.66, .40, vin)
    piatta("caffè · aperitivi", KAUSHAN, -.05, -.270, z + .006, 1.10, .130, pittura("ardesia", .05, lucido=0))


@insegna("leuca_maru")
def f():
    """Bar sul porto: la cima da ormeggio piegata a formare il nome, inchiodata su assi azzurre."""
    strada((3.2, 1.1))
    z = pannello(rett(2.90, .98, .008), vero("blue_painted_planks", 1.5, 90, luce=1.1), .030, .010, smusso=.005)
    cor = corda_((.86, .74, .52))
    for k, a in enumerate(lettere(testo="Marù", font=PACIFICO, larg=1.58, neon=True)):
        tubo([(px - .02, py + .105, z + .030 + .004 * (k % 2)) for px, py in a[::2] + a[-1:]], .0305, cor, morbido=False)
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
        x, y, g = .86 + r.uniform(-.47, .47), r.uniform(-.40, .40), math.radians(r.gauss(14, 34))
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
    oro, ner = metallo("oro", .2, 0, .15), pittura("nero", 0, lucido=.2)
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
    LUCI.append(scatola(1.06, .98, .004, luce("rosso", 1.7), .885, 0, .012, 0))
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
    blu, ott, leg = pittura((.008, .016, .055), .12, lucido=.6), pittura((.86, .58, .20), .05, lucido=.5), vero("lacquered_cherry_wood", .8, tinge=(.35, .13, .05), forza=.6)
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
    z = pannello(rett(2.90, 1.08, .025), vero("dark_wood", 1.5, 90, luce=.95), .036, .010, smusso=.008)
    cer = liscio(col("panna"), .15, .8, .1)
    for k, (a, b) in enumerate((((.78, .42, .030), (.62, .30, .015)), ((.52, .060, .020), (.36, .030, .012)), ((.26, .30, .085), (.15, .19, .045)), ((.24, .115, .050), (.12, .055, .024)))):
        x = (k - 1.5) * .640
        tornito([(.0, .004), (.205, .004), (.226, .020), (.232, .030), (.222, .036), (.206, .026), (.190, .012), (0, .010)], cer, x, .225, z - .002, "Z", 60)
        tornito([(.188, .012), (.150, .026), (.100, .040), (.040, .050), (0, .052)], granuloso(a, b, 60, .006), x, .225, z, "Z", 50)
    piatta("Le Quattro Spezie", BERK, 0, -.170, z, 2.44, .300, pittura("panna", .08))
    piatta("cucina salentina", BERK, 0, -.415, z, 1.02, .115, pittura("giallo", .05))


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


@insegna("cutrofiano_pesce_fatto_e_fritto")
def f():
    """Friggitoria di mare: un pesce intero impanato, con la crosta dorata e la fetta di limone sulla coda."""
    strada((3.2, 1.3))
    r = random.Random(12)
    a = fusa(spostata(ovale(1.16, .50, 120, .92), -.30, 0), [(.55, .10), (1.42, .52), (1.24, 0), (1.42, -.52), (.55, -.10)], [(-.55, .40), (.05, .60), (.35, .40)], [(-.30, -.40), (.10, -.60), (.25, -.38)], tondo=.03)
    a = [(x + r.uniform(-.008, .008), y + r.uniform(-.008, .008)) for x, y in fitto(a, .022)]
    z = pannello(a, granuloso((.66, .36, .080), (.44, .19, .030), 34, .014, .55), .060, .012, smusso=.022)
    for _ in range(170):                                               # le briciole più grosse
        x, y = r.uniform(-1.40, 1.36), r.uniform(-.50, .50)
        if nel_pieno(x, y, [max(margine([a], -.045, .003), key=len)]) and not (abs(x + .22) < .98 and abs(y) < .30):
            borchia(x, y, z - .004, r.uniform(.007, .015), liscio(((.56, .29, .055), (.38, .16, .025), (.72, .42, .11))[_ % 3], .6, .1))
    borchia(-1.215, .110, z, .046, plastica("nero", .15, .8))
    ros = pittura("carminio", .06, lucido=.3)
    piatta("Pesce fatto", LILITA, -.20, .155, z + .004, 1.72, .270, ros)
    piatta("e fritto", LILITA, -.20, -.110, z + .004, 1.12, .240, ros)
    piatta("cucina di mare", LILITA, -.20, -.325, z + .004, .92, .100, pittura("crema", .05))
    x, y, gia = 1.06, -.130, plastica("giallo", .3, .5)
    sagomato([poligono(40, .185)], .016, gia, z, .005, x, y, 20)
    sagomato([poligono(40, .162)], .0010, liscio(col("crema"), .4, .3), z + .0164, .0002, x, y)
    for k in range(9):
        q = 40 * k + 8
        sagomato([[(x + d_ * math.cos(math.radians(q + g)), y + d_ * math.sin(math.radians(q + g))) for d_, g in ((.022, 0), (.146, -15), (.152, 0), (.146, 15))]], .0020, liscio((.80, .62, .10), .2, .8), z + .0176, .0008)


@insegna("aradeo_il_muro")
def f():
    """Riparazione computer: il videogioco del muro di mattoncini, con la racchetta e la pallina che torna su."""
    strada((3.2, 1.3), alone=.14, cielo=.7, sole=.8)
    z = pannello(rett(2.90, 1.10, .035), plastica("nero", .22, .6), .050, .010, orlo=metallo("alluminio"), largo=.018, alto=.012, smusso=.005)
    via = {(1, 6), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (3, 10), (2, 11), (3, 11), (3, 1)}
    for j, c in enumerate(("rosso", "arancio", "giallo", "verde")):
        for i in range(13):
            if (j, i) not in via:
                LUCI.append(scatola(.200, .070, .012, luce(c, .62), (i - 6) * .2115, .455 - .083 * j, z, .003))
    bia = luce("panna", .85)
    LUCI.append(piatta("IL MURO", AUDIO, 0, -.045, z, 1.86, .285, bia))
    LUCI.append(piatta("computer · riparazioni", AUDIO, 0, -.300, z, 1.44, .095, luce("celeste", .75)))
    LUCI.append(scatola(.46, .050, .012, luce("celeste", .75), .62, -.450, z, .012))
    LUCI.append(sagomato([poligono(24, .030)], .012, bia, z, .004, 1.16, .020))
    for k in range(5):
        LUCI.append(sagomato([poligono(12, .011 - .0014 * k)], .002, luce("panna", .35 - .06 * k), z, .0005, 1.115 - .055 * k, -.050 - .078 * k))


@insegna("portocesareo_claudietta")
def f():
    """Estetica: lo specchio del camerino con le lampadine attorno, e il nome scritto col rossetto."""
    strada((3.2, 1.35), alone=.22, sole=.8, cielo=.8)
    z = pannello(rett(2.90, 1.18, .10), pittura("cipria", .12, lucido=.5), .046, .010, smusso=.012)
    a = rett(2.52, .82, .05)
    sagomato([max(margine([a], .022, .003), key=len), a[::-1]], .014, metallo("ottone", .2, .1, .2), z - .002, .004)
    t = O.Nodi("specchio")
    x_ = t.rumore((.5, .9, 1), 2)
    zs = pannello(a, t.fine(t.mescola(t.fra(x_, .3, .7), (.50, .58, .62), (.72, .77, .78)), .08, .55, .6), .003, z, smusso=.0005)
    for x, w in ((-.92, .13), (-.72, .045), (1.02, .09)):
        sagomato(dentro([[(x - .20, -.5), (x - .20 + w, -.5), (x + .20 + w, .5), (x + .20, .5)]], a), .0004, liscio((.88, .91, .92), .2, .5, 0), zs, .0001)
    ros = plastica((.62, .015, .060), .35, .5, 0)
    scritta("Claudietta", DAFOE, -.02, .060, zs, 1.94, .44, ros, d=.005, smusso=.002)
    piatta("bellezza · benessere", DAFOE, 0, -.290, zs + .0006, 1.10, .120, ros)
    bulbi(list(O.perle([fitto(rett(2.71, 1.00, .06), .02) + [rett(2.71, 1.00, .06)[0]]], .205)), z, .026)


@insegna("portocesareo_il_forno_spento")
def f():
    """Forno: lo sportello di ghisa del forno, chiuso, con la maniglia e il termometro fermo a zero."""
    strada((3.2, 1.35))
    ghi = liscio((.045, .045, .050), .42, .25, .35)
    a = arcata(2.86, 1.16, .26)
    z = pannello(a, ghi, .050, .012, orlo=ghi, largo=.060, alto=.020, smusso=.008)
    q = max(margine([a], -.030, .003), key=len)
    for x, y, _ in O.perle([fitto(q, .02) + [q[0]]], .235):
        borchia(x, y, z + .016, .013, ghi)
    cre, acc = pittura("crema", .18, lucido=.1), metallo("acciaio", .25, .3, .4)
    scritta("IL FORNO", ALFA, -.34, .215, z, 1.50, .245, cre, d=.010, smusso=.002)
    scritta("SPENTO", ALFA, -.34, -.085, z, 1.72, .285, cre, d=.010, smusso=.002)
    piatta("puccia · pizzi · friselle", ALFA, -.34, -.370, z, 1.72, .105, pittura("arancio", .10))
    for y in (.17, -.33):
        tornito([(0, -.085), (.030, -.085), (.030, .085), (0, .085)], ghi, -1.44, y, .050)
        scatola(.20, .085, .016, ghi, -1.33, y, z, .004)
    x, y = .96, .115
    tornito([(.205, 0), (.205, .020), (.190, .028), (.176, .020), (.176, .010)], metallo("ottone", .2, .2, .3), x, y, z, "Z", 60)
    sagomato([poligono(60, .180)], .008, liscio(col("panna"), .3, .4), z, .001, x, y)
    ner, zq = plastica("nero", .5, .1), z + .0084
    for k in range(13):
        g = math.radians(225 - 22.5 * k)
        scatola(.034 if k % 3 == 0 else .020, .007, .0006, ner if k < 9 else plastica("rosso", .4, .2), x + .145 * math.cos(g), y + .145 * math.sin(g), zq, 0, math.degrees(g))
    piatta("0", OSWALD, x - .068, y - .080, zq, None, .046, ner, peso=600)
    piatta("400", OSWALD, x + .070, y - .080, zq, None, .046, ner, peso=600)
    g = 225
    sagomato([spostata([(-.030, -.008), (.128, -.002), (.128, .002), (-.030, .008)], x, y, g)], .003, plastica("rosso", .3, .4), zq + .003, .0005)
    borchia(x, y, zq + .003, .017, metallo("ottone"))
    for s in (-1, 1):                                                  # la maniglia
        tubo([(.96 + s * .20, -.300, z), (.96 + s * .20, -.300, z + .060)], .014, acc, morbido=False)
    tornito([(0, -.25), (.020, -.245), (.026, -.12), (.028, 0), (.026, .12), (.020, .245), (0, .25)], vero("dark_wood", .5, luce=1.3), .96, -.300, z + .066).rotation_euler = (0, 0, math.pi / 2)


@insegna("sancataldo_ivonne")
def f():
    """Bar sulla spiaggia: un ventaglio aperto color corallo, con le stecche di legno e il nome che gira sulle pieghe."""
    strada((3.2, 1.1))
    n, kx, y0 = 34, 1.44, -.530
    punto = lambda g, r_: (kx * r_ * math.cos(g), y0 + r_ * math.sin(g))
    gr = lambda k: math.radians(168 - 156 * k / n)
    for nome, r0, r1, m, alza in (("tela", .30, .925, stoffa("salmone", .30, .15), 0), ("bordo", .925, 1.0, stoffa("panna", .30, .1), .0003)):
        v, f_ = [], []
        for k in range(n + 1):
            zz = .014 + (.026 if k % 2 else 0)
            v += [(*punto(gr(k), r0), zz * .8 + alza), (*punto(gr(k), r1 + (.012 if k % 2 else 0)), zz + alza)]
        for k in range(n):
            f_.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
        O.maglia(nome, v, f_, m, liscia=False)
    leg = vero("coated_pine_02", .5, tinge=(.55, .33, .16), forza=.6, luce=1.2)
    for k in range(0, n + 1, 2):
        g = gr(k)
        p, q = punto(g, .02), punto(g, .36 if 0 < k < n else 1.0)
        nx, ny = -math.sin(g) * .013, math.cos(g) * .013
        sagomato([[(p[0] - nx * .7, p[1] - ny * .7), (q[0] - nx * 1.6, q[1] - ny), (q[0] + nx * 1.6, q[1] + ny), (p[0] + nx * .7, p[1] + ny * .7)]], .006, leg, .034 + .0007 * k, .001)
    def giro(r_):
        return lambda x, y: (kx * (r_ + y) * math.sin(x / r_ / 1.22), (r_ + y) * math.cos(x / r_ / 1.22) - r_)
    piatta("IVONNE", LIMELIGHT, 0, y0 + .670, .0415, 1.62, .290, pittura("carminio", .05, lucido=0), piega=giro(.670), spazio=.03)
    z = pannello(rett(1.90, .165, .075), pittura("panna", .10, lucido=.3), .014, .062, y=-.425, smusso=.005)
    piatta("caffè in ghiaccio · panini", LIMELIGHT, 0, -.425, z, 1.62, .100, pittura("carminio", .05))


@insegna("sogliano_annarosa")
def f():
    """Fioraio: l'arco di ferro battuto del giardino con le rose rampicanti, e il nome sotto."""
    strada((3.2, 1.45))
    fer = liscio((.030, .050, .040), .45, .3)
    arco = lambda q, n=40: [(-q, -.60)] + [(-q * math.cos(math.pi * k / n), -.05 + (.655 - (1.40 - q)) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(q, -.60)]
    a, b = arco(1.40), arco(1.27)
    for l in (a, b):
        tubo([(x, y, .040) for x, y in l], .012, fer, morbido=False)
    pa, pb = list(O.perle([a], .150)), list(O.perle([b], .150 * .93))
    m = min(len(pa), len(pb))
    for i in range(m - 1):
        tubo([(pa[i][0], pa[i][1], .040), (pb[i + 1][0], pb[i + 1][1], .040)], .0055, fer, morbido=False)
        tubo([(pb[i][0], pb[i][1], .046), (pa[i + 1][0], pa[i + 1][1], .046)], .0055, fer, morbido=False)
    r = random.Random(8)
    verdi = [pittura(c, .15, lucido=.2) for c in ("bosco", "verde", "oliva")]
    c_ = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, p[2]) for p, q in zip(O.perle([a], .055), O.perle([b], .055 * .93))]
    for i, (x, y, g) in enumerate(c_):
        if i % 9 in (7, 8) and 14 < i < len(c_) - 14:
            continue
        for s in (-1, 1):
            sagomato([goccia(x, y, r.uniform(.075, .125), .055, g + s * r.uniform(30, 95))], .003, verdi[r.randrange(3)], .052 + .0008 * (i % 9), .0008)
    ro = [[pittura(c, .06, lucido=.2) for c in t] for t in (("carminio", "rosso", "carminio"), ("fucsia", "rosa", "fucsia"), ("rosa", "cipria", "rosa"))]
    for i in range(2, len(c_) - 2, 5):
        x, y, g = c_[i]
        rosa_(x + r.uniform(-.03, .03), y + r.uniform(-.03, .03), r.uniform(.070, .105), .064, ro[r.randrange(3)], r.uniform(0, 70))
    scritta("Annarosa", PARISIENNE, 0, .020, 0, 2.02, .50, pittura("carminio", .08), d=.022, stacco=.030, grasso=.011, distanziali=metallo("acciaio"))
    scritta("fiori · piante", PLAYFAIR, 0, -.370, 0, 1.12, .125, fer, d=.010, stacco=.030, grasso=.004, distanziali=metallo("acciaio"))


@insegna("aradeo_palmeto")
def f():
    """Bar: una foglia di palma di lamiera lunga tre metri, col nome bianco posato sopra."""
    strada((3.2, 1.35))
    r = random.Random(17)
    ver = [pittura(c, .18, lucido=.35) for c in ((.020, .085, .035), (.030, .120, .045), (.045, .150, .050), (.070, .175, .045))]
    st = curva([(-1.46, -.22), (-.80, -.02), (.10, .10), (.90, .08), (1.30, -.02)], False, 24)
    n = len(st)
    for i in range(4, n - 1, 2):
        t = i / n
        x, y = st[i]
        g = math.degrees(math.atan2(st[i + 1][1] - st[i - 1][1], st[i + 1][0] - st[i - 1][0]))
        l = (.30 + .34 * math.sin(math.pi * min(1, t * 1.12)) ** .7) * (1 - .35 * t)
        for s in (-1, 1):
            sagomato([goccia(x, y, l * r.uniform(.94, 1.05), .072 - .020 * t, g + s * (68 - 34 * t))], .005, ver[r.randrange(4)], .016 + .0045 * (i % 8) / 2 + (.003 if s > 0 else 0), .0014)
    sagomato([goccia(*st[-2], .20, .055, -12)], .005, ver[2], .030, .0014)
    tubo([(x, y, .046) for x, y in st[::3] + st[-1:]], .016, pittura("oliva", .15), morbido=False)
    bia = pittura("panna", .10, lucido=.3)
    scritta("PALMETO", TITAN, -.06, .080, .050, 2.10, .37, bia, d=.026, smusso=.005)
    z = pannello(rett(1.96, .165, .080), bia, .016, .050, x=-.06, y=-.250, smusso=.005)
    piatta("caffè · cornetti · pasticciotti", TITAN, -.06, -.250, z, 1.70, .100, pittura("bosco", .05))


@insegna("copertino_perche_no")
def f():
    """Vino sfuso: le assi col nome a pennello, e accanto un punto interrogativo fatto d'uva."""
    strada((3.2, 1.35))
    z = pannello(spostata(rotta(2.06, .86, .005, .14, 6), -.43, -.030), vero("weathered_planks", 1.4, 90, tinge=(.55, .60, .42), forza=.6, luce=1.25), .030, .010, smusso=.005)
    vin = pittura((.115, .012, .050), .12, lucido=.1)
    piatta("PERCHÉ", BERK, -.43, .175, z, 1.72, .270, vin)
    piatta("NO", BERK, -.43, -.120, z, None, .240, vin)
    piatta("vino sfuso · bottiglie", BERK, -.43, -.365, z, 1.40, .105, vin)
    r = random.Random(3)
    uva = [liscio(c, .28, .5, .2) for c in ((.075, .014, .080), (.105, .016, .070), (.050, .012, .075), (.140, .025, .085))]
    p = curva([(.72, .235), (.76, .420), (.92, .520), (1.12, .500), (1.24, .360), (1.20, .200), (1.06, .080), (1.00, -.060), (1.00, -.190)], False, 12)
    for i, (x, y, g) in enumerate(O.perle([p], .068)):
        nx, ny = -math.sin(math.radians(g)), math.cos(math.radians(g))
        for s in (-.062, 0, .062):
            borchia(x + nx * s + r.uniform(-.008, .008), y + ny * s + r.uniform(-.008, .008), .030 + (.032 if s == 0 else r.uniform(0, .012)), r.uniform(.044, .052), uva[r.randrange(4)])
    for x, y, zz in ((-.085, .05, 0), (0, .06, 0), (.085, .05, 0), (-.045, -.02, 0), (.045, -.02, 0), (0, -.09, 0), (-.045, .035, .034), (.045, .035, .034), (0, -.025, .036)):
        borchia(1.00 + x, -.430 + y, .030 + zz, .052, uva[r.randrange(4)])
    ver = pittura("oliva", .15, lucido=.2)
    tubo([(1.00, -.33, .04), (1.01, -.28, .05), (1.00, -.24, .05)], .010, pittura("marrone", .1))
    tubo([(.72, .235, .04), (.66, .16, .05), (.60, .19, .06), (.62, .25, .06), (.67, .22, .06)], .007, ver)
    f_ = fusa(*[goccia(0, 0, l, w, g) for g, l, w in ((0, .26, .17), (62, .21, .15), (-62, .21, .15), (125, .14, .12), (-125, .14, .12))], tondo=.006)
    sagomato([spostata(f_, 1.26, .420, 35)], .005, ver, .100, .0014)


@insegna("squinzano_taglio_netto")
def f():
    """Parrucchiere: un pettine di tartaruga lungo tutta la vetrina, coi denti tagliati di sbieco, netti."""
    strada((3.2, 1.3))
    t = O.Nodi("tartaruga")
    n = t.rumore((2.6, 4.2, 1), 3)
    tar = t.fine(t.mescola(t.fra(n, .44, .58), (.60, .27, .055), (.075, .022, .008)), .14, 0, .9)
    denti, x = [], -1.34
    while x < 1.33:
        w, p = (.040, .066) if x < -.05 else (.024, .043)
        giu = -.545 if x < .20 else -.545 + (x - .20) * .42
        denti.append([(x - w / 2, .02), (x - w / 2 * .7, giu), (x + w / 2 * .7, giu + (0 if x < .20 else w * .42)), (x + w / 2, .02)])
        x += p
    dorso = [(-1.45, -.545), (-1.375, -.545), (-1.37, -.020), (1.37, -.020), (1.375, -.045), (1.45, -.020)] + curva([(1.45, .20), (1.36, .44), (.70, .535), (-.70, .535), (-1.36, .44), (-1.45, .20)], False, 10)
    a = max(margine([dorso] + denti, 0, .003, unione=True), key=lambda b: abs(area(b)))
    z = pannello(a, tar, .034, .014, smusso=.006)
    cre = pittura("crema", .06, lucido=.3)
    piatta("Taglio Netto", GRAVITAS, 0, .285, z, 2.26, .270, cre)
    piatta("taglio · piega", GRAVITAS, 0, .075, z, 1.04, .098, cre)


@insegna("squinzano_energia_piu")
def f():
    """Elettronica: una pila stilo coricata, nera e rame, col polo positivo che spunta."""
    strada((3.2, 1.2))
    acc = metallo("cromo", .2, .1, .3)
    pannello(rett(.12, .80, .02), acc, .070, .012, x=-1.415, smusso=.018)
    pannello(rett(.17, .34, .03), acc, .070, .014, x=1.400, smusso=.020)
    pannello(rett(.10, .90, .03), acc, .080, .012, x=1.290, smusso=.022)
    pannello(rett(2.02, .96, .03), plastica((.016, .016, .018), .20, .7), .090, .012, x=-.390, smusso=.036)
    pannello(rett(.70, .96, .03), metallo("rame", .22, .1, .25), .090, .012, x=.930, smusso=.036)
    z = .1032
    scatola(.018, .90, .0008, pittura("panna", 0), .598, 0, z, 0)
    piatta("ENERGIA", RACING, -.405, .090, z, 1.72, .335, plastica("giallo", .3, .5))
    piatta("elettronica · casa", RACING, -.405, -.225, z, 1.22, .110, plastica("panna", .3, .4))
    ner = plastica("nero", .3, .4)
    piatta("PIÙ", RACING, .930, .060, z, .50, .340, ner)
    sagomato([rett(.17, .044, .002)], .0009, ner, z, .0002, .930, -.260)
    sagomato([rett(.044, .17, .002)], .0009, ner, z + .0010, .0002, .930, -.260)


@insegna("squinzano_bar_grande")
def f():
    """Bar: sei tazze in fila sulla mensola, dalla più piccola alla più grande, una lettera per tazza."""
    strada((3.2, 1.4))
    leg = vero("smoked_walnut_veneer", 1.4, 90, tinge=(.34, .18, .08), forza=.5, luce=1.25)
    z = pannello(rett(2.92, .20, .012), leg, .120, .010, y=-.450, smusso=.008)
    piatta("caffè · aperitivi", CHANGO, 0, -.450, z, 1.44, .115, pittura("panna", .06))
    x, cre = -1.43, pittura("panna", .05, lucido=.4)
    for i, (c, l) in enumerate(zip(("celeste", "giallo", "verde", "arancio", "blu", "rosso"), "GRANDE")):
        w, h = .270 + .050 * i, .250 + .092 * i
        cx = x + w / 2
        mat = plastica(c, .12, .85)
        lato = [(w * .34, -.348), (w * .44, -.348 + h * .22), (w * .485, -.348 + h * .60), (w * .50, -.348 + h)]
        corpo_ = curva(lato, False, 8)
        man = [(cx + w * .46, -.348 + h * .80), (cx + w * .66, -.348 + h * .82), (cx + w * .68, -.348 + h * .50), (cx + w * .58, -.348 + h * .28), (cx + w * .42, -.348 + h * .26)]
        tubo([(px, py, .060) for px, py in man], .013 + .0032 * i, mat)
        sagomato([[(cx + a, b) for a, b in corpo_] + [(cx - a, b) for a, b in corpo_[::-1]]], .070 + .004 * i, mat, .018, .018 + .002 * i)
        piatta(l, CHANGO, cx, -.348 + h * .54, .0184 + .070 + .004 * i, None, h * .56, cre)
        x += w * 1.18 + .018
    scritta("BAR", CHANGO, -.74, .330, 0, .92, .330, pittura("rosso", .08), d=.030, stacco=.020, distanziali=metallo("acciaio"))


@insegna("sanfoca_concebita")
def f():
    """Ristorante: il grembiule della cuoca steso sul muro, a fiorellini, coi lacci e la balza di pizzo."""
    strada((3.2, 1.35))
    pan, ros = stoffa("panna", .28, .2), stoffa("carminio", .28, .2)
    r = random.Random(27)
    lato = lambda s: [(s * .80, .400), (s * .98, .10), (s * 1.14, -.25), (s * 1.20, -.44)]
    orlo_ = [(1.20 - 2.40 * k / 60, -.455 - .012 * math.sin(k * .9)) for k in range(61)]
    a = lato(-1) + orlo_[::-1] + lato(1)[::-1]
    pannello(spostata(smerlata(2.44, .14, .032), 0, -.480), pittura("panna", .05, lucido=0), .006, .010, smusso=.001)
    z = pannello(a, pan, .010, .016, smusso=.004)
    for k in range(-5, 6):                                             # le pieghe sotto la cintura
        tubo([(k * .135, .385, z - .004), (k * .150, .26, z - .004), (k * .165, .16 + .03 * (k % 2), z - .008)], .006, pan)
    fi = [pittura(c, .05, lucido=0) for c in ("rosso", "blu", "ocra")]
    ver = pittura("oliva", .05, lucido=0)
    i = 0
    for gy in range(8):
        for gx in range(17):
            x, y = -1.12 + .14 * gx + (.07 if gy % 2 else 0), .30 - .102 * gy
            if not nel_pieno(x, y, [max(margine([a], -.045, .003), key=len)]) or (abs(x) < .98 and -.175 < y < .235) or (abs(x) < .56 and y < -.20):
                continue
            i += 1
            sagomato([goccia(x, y, .036, .016, g + 11 * i) for g in (200, 330)], .0004, ver, z, .0001)
            sagomato([fusa(*[spostata(poligono(8, .0105), x + .0125 * math.cos(1.2566 * k + i), y + .0125 * math.sin(1.2566 * k + i)) for k in range(5)], tondo=.001)], .0005, fi[i % 3], z + .0005, .0001)
    zc = pannello(rett(1.68, .125, .012), ros, .014, .018, y=.420, smusso=.004)
    for s in (-1, 1):
        sagomato([striscia(curva([(s * .82, .420), (s * 1.08, .470), (s * 1.24, .360), (s * 1.38, .180), (s * 1.36, -.08), (s * 1.44, -.26)], False, 10), .070)[0]], .004, ros, .012, .001)
    piatta("Cuncetta", LECKERLI, 0, .035, z, 1.84, .400, ros)
    piatta("cucina salentina", LECKERLI, 0, -.310, z, .98, .125, stoffa("blu", .28, .2))


@insegna("sanfoca_lu_capasieddhu")
def f():
    """Prodotti tipici: il capasone di terracotta coricato, con lo smalto giallo che si ferma a metà e cola."""
    strada((3.2, 1.35))
    su = curva([(-1.40, .22), (-1.28, .36), (-.80, .52), (-.10, .565), (.55, .50), (.92, .36), (1.08, .27), (1.22, .255), (1.30, .30), (1.42, .315)], False, 10)
    a = su + [(x, -y) for x, y in su[::-1]]
    ter = pittura("terracotta", .25, lucido=0, sporco=.5)
    for s in (-1, 1):
        tubo([(.62, s * .43, .045), (.70, s * .58, .050), (.92, s * .60, .050), (1.06, s * .44, .050), (1.08, s * .24, .045)], .036, ter)
    z = pannello(a, ter, .080, .012, smusso=.034)
    r = random.Random(4)
    b = max(margine([a], -.030, .004), key=len)
    ys = [.60 - 1.20 * k / 60 for k in range(61)]
    cola = [(.80 + .05 * math.sin(9 * y + 1) + .09 * max(0, math.sin(17 * y)) ** 2 + .05 * max(0, math.sin(31 * y + 2)) ** 3, y) for y in ys]
    t = O.Nodi("smalto colato")
    n = t.rumore((3, 2.2, 1), 5)
    sma = t.fine(t.sporca(t.mescola(t.fra(n, .60, .72), (.74, .49, .11), (.14, .27, .09)), .25), .10, 0, .95)
    q = max(dentro([[(-1.6, -.60), (-1.6, .60)] + cola], b), key=len)
    sagomato([q], .004, sma, z - .0006, .0018)
    z += .0040
    ver = pittura((.030, .085, .040), .05, lucido=.3)
    piatta("Lu Capasieddhu", OLEO, -.28, .075, z, 1.98, .360, ver)
    piatta("prodotti tipici", OLEO, -.28, -.235, z, .98, .125, ver)


@insegna("melpignano_tucson")
def f():
    """Cartoleria col nome da film: la trave di legno e sotto le due ante del saloon, coi listelli."""
    strada((3.2, 1.4))
    leg, chi = vero("dark_wood", 1.5, 90, tinge=(.30, .16, .07), forza=.4, luce=1.3), vero("rough_wood", 1.1, 0, tinge=(.50, .28, .12), forza=.5, luce=1.35)
    for s in (-1, 1):
        scatola(.12, 1.18, .060, leg, s * 1.395, 0, .010, .008)
        su = lambda x: -.045 + .085 * math.cos(math.pi * (x - .02) / 1.26)
        xs = [.020 + 1.270 * k / 40 for k in range(41)]
        fuori = [(s * x, su(x)) for x in xs] + [(s * 1.290, -.585), (s * .020, -.585)]
        q = max(margine([fuori], -.095, .004), key=len)
        sagomato([fuori, q[::-1] if area(fuori) * area(q) > 0 else q], .038, chi, .026, .006)
        for k in range(8):
            y = -.475 + .052 * k
            xx = [x for x in xs if .10 < x < 1.21 and su(x) - .080 > y]
            if xx:
                x0, x1 = min(xx), max(xx)
                o = scatola(x1 - x0 + .03, .050, .008, chi, s * (x0 + x1) / 2, y, .036, .002)
                o.rotation_euler[0] = math.radians(28)
        for y in (-.18, -.50):
            scatola(.075, .055, .012, metallo("ottone", .3, .5, .5), s * 1.315, y, .062, .003)
    z = pannello(rotta(2.92, .47, .005, .15, 9), leg, .076, .010, y=.345, smusso=.010)
    piatta("TUCSON", SANCREEK, 0, .345, z, 1.96, .330, pittura("ocra", .16))
    for s in (-1, 1):
        sagomato([[(q * math.cos(math.pi * k / 5 + math.pi / 2), q * math.sin(math.pi * k / 5 + math.pi / 2)) for k, q in enumerate([.105, .044] * 5)]], .006, metallo("ottone", .3, .3, .4), z, .002, s * 1.235, .345)
    z = pannello(rotta(1.56, .190, .004, .12, 3), vero("rough_wood", .9, 90, tinge=(.68, .50, .28), forza=.6, luce=1.2), .022, .082, y=-.285, smusso=.004)
    piatta("cartoleria · scuola", RYE, 0, -.285, z, 1.34, .110, pittura("cacao", .10, lucido=0))


@insegna("melpignano_sfizio")
def f():
    """Ristorante: lo stuzzicadenti col ricciolo e sei bocconi infilati, una lettera per boccone."""
    strada((3.2, 1.2))
    bam = vero("coated_pine_02", .4, 90, tinge=(.68, .50, .24), forza=.5, luce=1.2)
    tubo([(-1.47, .16, .052), (-1.36, .27, .056), (-1.25, .16, .052), (-1.33, .085, .048), (-1.40, .10, .050), (-1.30, .100, .050), (0, .100, .050), (1.30, .100, .050), (1.48, .100, .050)], .014, bam)
    r = random.Random(9)
    forme = [("oliva", ovale(.200, .175)), ("giallo", [(-.185, -.185), (.175, -.180), (.185, .180), (-.180, .185)]), ("rosso", poligono(50, .200)), ("panna", ovale(.215, .200, 60, .85)), ("bordeaux", poligono(50, .195)), ("nero", ovale(.200, .175))]
    for i, ((c, a), l) in enumerate(zip(forme, "SFIZIO")):
        x = -1.005 + .430 * i
        z = pannello(a, liscio(col(c), .22, .6, .15), .078, .012, x=x, y=.100, smusso=.036)
        if c == "giallo":
            for dx, dy, q in ((-.13, .12, .020), (.13, -.11, .024), (.12, .13, .014), (-.12, -.13, .013)):
                sagomato([poligono(16, q)], .0006, pittura("ocra", 0), z, .0001, x + dx, .100 + dy)
        if c == "bordeaux":
            for _ in range(22):
                g, d_ = r.uniform(0, 6.28), r.uniform(.125, .158)
                sagomato([ovale(.012, .008, 10)], .0006, pittura("cipria", 0), z, .0001, x + d_ * math.cos(g), .100 + d_ * math.sin(g))
        piatta(l, FREDOKA, x, .100, z + .0008, None, .235, pittura("notte" if c in ("panna", "giallo") else "panna", 0, lucido=.3), peso=700)
    z = pannello(rett(1.30, .185, .090), pittura("bosco", .12, lucido=.3), .018, .010, y=-.300, smusso=.005)
    piatta("cucina salentina", FREDOKA, 0, -.300, z, 1.06, .115, pittura("panna", .05), peso=600)


@insegna("soleto_pipol_is_mi")
def f():
    """Bar: tre spille da zaino appuntate su una tela verde militare, una parola per spilla."""
    strada((3.2, 1.35))
    tel, filo = stoffa("oliva", .26, .35), plastica("ocra", .8, 0)
    z = pannello(rett(2.90, 1.16, .05), tel, .014, .012, smusso=.005)
    for q in (.030, .050):
        b = max(margine([rett(2.90, 1.16, .05)], -q, .003), key=len)
        cuciti(b + b[:1], filo, z, .034, .0030)
    acc = metallo("cromo", .15, .1, .2)
    for x, y, q, c, c2, t, w, h, g in ((-.930, .110, .430, "rosso", "panna", "PIPOL", .690, .30, -6), (.030, .150, .335, "giallo", "nero", "IS", None, .270, 8), (.930, .110, .430, "blu", "panna", "MI", None, .340, -4)):
        tornito([(q, 0), (q + .004, .014), (q - .004, .026), (q - .020, .032)], acc, x, y, z, "Z", 70)
        tornito([(q - .010, .026), (q - .030, .038), (q * .80, .047), (q * .5, .054), (0, .057)], plastica(c, .08, .9), x, y, z, "Z", 70)
        scritta(t, BOWLBY, x, y, z + .046, w, h, plastica(c2, .1, .9), d=.0125, gradi=g, smusso=.0008)
    piatta("caffè in ghiaccio · latte di mandorla", FREDOKA, 0, -.435, z, 2.46, .115, pittura("panna", .05, lucido=0), peso=600)


@insegna("galatone_cartuccia")
def f():
    """Cartoleria: la cartuccia della stilografica, enorme, con l'inchiostro blu, la bolla e la pallina nel collo."""
    strada((3.2, 1.2))
    a = [(-1.44, -.40), (.98, -.40), (1.08, -.30), (1.10, -.20), (1.44, -.17), (1.44, .17), (1.10, .20), (1.08, .30), (.98, .40), (-1.44, .40)]
    a = fusa(a, spostata(rett(.10, .92, .02), -1.42, 0), spostata(rett(.06, .92, .02), -1.10, 0), tondo=.012)
    z = pannello(a, liscio((.52, .62, .68), .12, .9, .1), .060, .012, smusso=.022)
    b = [(-1.335, -.330), (.95, -.330), (1.02, -.26), (1.04, -.14), (1.18, -.11), (1.18, .11), (1.04, .14)]
    pelo = [(1.02 - 2.355 * k / 60, .245 + .020 * math.sin(k * .17 + 1) + .035 * (abs(k / 60 - .5) * 2) ** 6) for k in range(61)]
    zi = pannello(b + pelo, liscio((.012, .040, .260), .10, .9, .05), .003, z - .0006, smusso=.0008)
    for x, y, q in ((.80, .125, .040), (.915, .165, .020), (.70, .170, .013)):
        sagomato(anello(q, q, .006, 30), .0010, liscio((.30, .45, .75), .1, .8), zi, .0002, x, y)
    borchia(1.300, 0, z, .105, metallo("cromo", .08, 0, .1))
    scatola(2.20, .026, .0010, liscio((.90, .94, .96), .15, .8, 0), -.18, .318, z + .0004, 0)
    piatta("Cartuccia", KAUSHAN, -.16, .010, zi, 1.80, .400, pittura("panna", 0, lucido=.4))
    piatta("cartoleria · scuola", KAUSHAN, -.16, -.245, zi, .98, .115, pittura("celeste", 0, lucido=.4))


@insegna("ugento_numero_3")
def f():
    """Tabacchi: il biliardo visto dall'alto, con le buche, la stecca e la palla numero tre."""
    strada((3.2, 1.35))
    leg = vero("lacquered_cherry_wood", 1.2, 90, tinge=(.32, .12, .05), forza=.6, luce=1.2, lucido=.4)
    z = pannello(rett(2.92, 1.18, .07), leg, .056, .010, smusso=.014)
    a = rett(2.62, .88, .02)
    pannello(a, stoffa("bosco", .20, .15), .002, z - .001, smusso=.0002)
    sagomato([max(margine([a], .002, .002), key=len), max(margine([a], -.034, .002), key=len)[::-1]], .016, stoffa("verde", .20, .1), z - .001, .006)
    ner, ott = liscio((.010, .010, .010), .7, 0), metallo("ottone", .25, .2, .3)
    for x in (-1.315, 0, 1.315):
        for s in (-1, 1):
            q = .078 if x else .066
            sagomato([poligono(40, q + .014), poligono(40, q)[::-1]], .017, ott, z, .004, x * .995, s * (.435 if x else .462))
            sagomato([poligono(40, q)], .0162, ner, z, .0002, x * .995, s * (.435 if x else .462))
    for x in (-.98, -.66, -.33, .33, .66, .98):
        for s in (-1, 1):
            sagomato([[(-.018, 0), (0, -.013), (.018, 0), (0, .013)]], .0008, pittura("panna", 0), z, .0001, x, s * .520)
    x, y, q = -.930, .010, .285
    sfera = [(q * math.cos(t), .60 * q * math.sin(t)) for t in (math.pi / 2 * k / 20 for k in range(21))]
    tornito(sfera, liscio(col("rosso"), .06, 1., .05), x, y, z, "Z", 60)
    tornito([(q * 1.004 * math.cos(t), .605 * q * math.sin(t)) for t in (math.radians(58 + 32 * k / 10) for k in range(11))], liscio(col("panna"), .06, 1., .05), x, y, z, "Z", 60)
    piatta("3", MONT, x, y, z + .605 * q - .0012, None, .185, plastica("nero", .1, .8), peso=800)
    cre = pittura("panna", .05, lucido=0)
    piatta("NUMERO", MONT, .360, .140, z + .0016, 1.56, .275, cre, peso=800)
    piatta("sali e tabacchi", MONT, .360, -.080, z + .0016, 1.06, .115, cre, peso=600)
    o = tornito([(0, -.92), (.010, -.92), (.011, -.89), (.013, -.60), (.020, .30), (.024, .92), (0, .925)], vero("coated_pine_02", .8, tinge=(.72, .50, .24), forza=.5, luce=1.2), .330, -.262, z + .026)
    o.rotation_euler = (0, 0, -math.pi / 2)
    o = tornito([(0, -.17), (.0245, -.17), (.0260, .17), (0, .172)], plastica("nero", .3, .5), 1.085, -.262, z + .026)
    o.rotation_euler = (0, 0, -math.pi / 2)
    scatola(.035, .024, .012, pittura("celeste", 0), -.585, -.262, z + .020, .003)


@insegna("ugento_patti_chiari")
def f():
    """Parrucchiere: il contratto su carta bollata, con le righe, il bollo a secco e le due firme."""
    strada((3.2, 1.35))
    z = pannello(rotta(2.90, 1.18, .0015, .20, 2), liscio((.74, .69, .54), .85, 0, .35), .008, .012, smusso=.001)
    blu, inc = pittura((.28, .36, .50), .05, lucido=0), pittura((.020, .035, .200), .04, lucido=0)
    for k in range(9):
        scatola(2.72, .0045, .0004, blu, 0, .415 - .118 * k, z, 0)
    for x in (-1.20, -1.185, 1.06, 1.075):
        scatola(.004, 1.12, .0004, pittura((.55, .20, .18), .05, lucido=0), x, 0, z + .0001, 0)
    z += .0006
    ner = pittura("nero", .10, lucido=0)
    piatta("PATTI CHIARI", BERK, -.060, .205, z, 2.08, .300, ner)
    piatta("taglio · piega", BERK, -.060, -.075, z, 1.02, .125, ner)
    for x, g, s in ((-.70, 5, 1), (.52, -4, 2)):                        # le firme
        r = random.Random(s)
        p = [(-.30 + .62 * k / 34, (.055 if k % 2 else -.045) * r.uniform(.4, 1.25) * (1 - .55 * k / 34)) for k in range(35)]
        p = [(-.36, -.08), (-.33, .12), (-.28, .10)] + [(a + .018 * math.sin(k), b) for k, (a, b) in enumerate(p)] + [(.38, .03), (.10, -.085), (-.20, -.075)]
        tubo([(x + a, -.335 + b + a * math.tan(math.radians(g)), z + .0015) for a, b in p], .0042, inc)
    ros = pittura("carminio", .12, lucido=0)
    x, y = 1.265, .395
    sagomato([poligono(60, .125), poligono(60, .116)[::-1]], .0008, ros, z, .0001, x, y)
    sagomato([poligono(60, .080), poligono(60, .075)[::-1]], .0008, ros, z, .0001, x, y)
    for k in range(24):
        sagomato([spostata(rett(.018, .006, .001), x + .098 * math.cos(math.pi * k / 12), y + .098 * math.sin(math.pi * k / 12), 15 * k)], .0008, ros, z, .0001)
    piatta("L. 700", OSWALD, x, y, z, .110, .046, ros, peso=600)
    zz = pannello(smerlata(.27, .34, .017), pittura("salvia", .06, lucido=0), .001, z, x=1.265, y=-.330, gradi=-4, smusso=.0002)
    figura_("comb", 1.265, -.330, zz, .17, pittura("bosco", .05, lucido=0))


@insegna("tricase_la_putea_del_fornaio")
def f():
    """Forno: la pala per infornare, larga come la vetrina, infarinata e col nome marchiato a fuoco."""
    strada((3.2, 1.3))
    meta = curva([(-1.465, .0), (-1.44, .26), (-1.30, .44), (-1.00, .50), (.20, .50), (.62, .44), (.92, .18), (1.08, .075), (1.25, .062), (1.47, .062)], False, 10)
    a = meta + [(x, -y) for x, y in meta[:0:-1]]
    z = pannello(a[::-1], vero("coated_pine_02", 1.5, 90, tinge=(.70, .49, .26), forza=.6, luce=1.25), .030, .014, smusso=.008)
    r = random.Random(21)
    far, bru = pittura("panna", 0, lucido=0), sbiadito((.085, .035, .012), (.24, .11, .04), .30, 7)
    for _ in range(260):
        x, y = r.uniform(-1.42, .80), r.choice((-1, 1)) * abs(r.gauss(.44, .07))
        if nel_pieno(x, y, [max(margine([a], -.012, .003), key=len)]):
            sagomato([spostata(poligono(7, r.uniform(.003, .010)), x, y)], .0010, far, z, .0002)
    piatta("La Putea", CHANGO, -.36, .190, z, 1.32, .250, bru)
    piatta("del Fornaio", CHANGO, -.36, -.095, z, 1.70, .250, bru)
    piatta("pane · friselle · pizzi", CHANGO, -.36, -.330, z, 1.30, .100, bru)


@insegna("salice_the_kitchen")
def f():
    """Rosticceria: la barra d'acciaio con gli attrezzi appesi, mestolo, schiumarola, frusta, forchettone."""
    strada((3.2, 1.45))
    acc, leg = metallo("alluminio", .25, .1, .25), vero("dark_wood", .5, luce=1.4)
    z = pannello(rett(2.86, .52, .16), pittura("petrolio", .14, lucido=.5), .040, .010, orlo=metallo("cromo", .12, .1, .2), largo=.016, alto=.010, y=.355, smusso=.008)
    piatta("LA CUCINA", LILITA, 0, .425, z, 1.92, .270, pittura("panna", .06))
    piatta("pizze · rustici · panzerotti", LILITA, 0, .195, z, 1.66, .105, pittura("giallo", .05))
    tubo([(-1.44, .040, .070), (1.44, .040, .070)], .013, acc, morbido=False)
    for x in (-1.44, 1.44):
        borchia(x, .040, .070, .026, acc)
    for x in (-1.15, 1.15):
        tubo([(x, .040, .0), (x, .040, .070)], .010, acc, morbido=False)
    for i in range(10):
        x, tipo, zz = -1.27 + .282 * i, (0, 3, 1, 5, 2, 4, 0, 1, 3, 2)[i], .070
        tubo([(x, .053, zz), (x + .016, .046, zz), (x + .012, .010, zz), (x, .000, zz)], .0045, acc)
        tubo([(x, .000, zz), (x, -.330, zz)], .0085, acc, morbido=False)
        tornito([(0, -.115), (.013, -.110), (.017, 0), (.014, .110), (0, .115)], leg, x, -.115, zz)
        if tipo == 0:                                                  # mestolo
            tornito([(0, -.085), (.045, -.075), (.078, -.040), (.088, .0), (.084, .0), (.070, -.030), (0, -.060)], acc, x, -.375, zz)
        elif tipo == 1:                                                # schiumarola
            fori = [spostata(poligono(10, .010), .036 * a, .036 * b) for a in range(-2, 3) for b in range(-2, 3) if a * a + b * b < 6]
            sagomato([poligono(40, .108)] + [h_[::-1] for h_ in fori], .006, acc, zz - .003, .001, x, -.420)
        elif tipo == 2:                                                # frusta
            for k in range(5):
                q = (k - 2) * .040
                tubo([(x + q * .1, -.310, zz), (x + q * 1.15, -.400, zz + .01 * (2 - abs(k - 2))), (x + q * .9, -.500, zz + .01 * (2 - abs(k - 2))), (x, -.535, zz)], .0040, acc)
        elif tipo == 3:                                                # forchettone
            sagomato([[(-.040, -.33), (.040, -.33), (.046, -.52), (.036, -.52), (.024, -.38), (-.024, -.38), (-.036, -.52), (-.046, -.52)]], .008, acc, zz - .004, .002, x, 0)
        elif tipo == 4:                                                # spatola
            sagomato([rett(.120, .200, .012)] + [spostata(rett(.012, .120, .004), dx, 0)[::-1] for dx in (-.032, 0, .032)], .006, acc, zz - .003, .001, x, -.420)
        else:                                                          # rotella della pizza
            sagomato([poligono(44, .098)], .006, acc, zz - .003, .002, x, -.405)
            borchia(x, -.405, zz + .003, .020, leg)


@insegna("salice_la_pipa_corta")
def f():
    """Tabacchi: un quadro con una pipa dipinta e la didascalia in bella calligrafia, come quello famoso."""
    strada((3.2, 1.4))
    leg = vero("smoked_walnut_veneer", .9, tinge=(.24, .13, .06), forza=.5, luce=1.2)
    fon = dipinto((.60, .50, .31), None, .06, .8, 0, sporco=.25)
    z = pannello(rett(2.80, 1.10, .004), fon, .016, .010, smusso=.001)
    O.cornice(2.76, 1.06, [(0, 0), (0, .050), (.022, .056), (.040, .038), (.058, .034), (.058, 0)], leg, 0, 0, .008)
    rad, luc, ner = dipinto((.20, .062, .018), None, .03, .3, .5), liscio((.42, .17, .055), .3, .4), liscio((.016, .014, .014), .16, .8)
    x0, y0 = -.10, .225
    can = striscia(curva([(-.20, -.130), (.02, -.135), (.20, -.075), (.30, -.030)], False, 10), .105)[0]
    cor = curva([(-.470, .270), (-.150, .270), (-.125, .110), (-.130, -.060), (-.190, -.170), (-.310, -.215), (-.430, -.160), (-.480, -.020), (-.492, .130)], True, 8)
    boc = striscia(curva([(.28, -.036), (.42, .030), (.56, .075), (.66, .085)], False, 10), .068)[0]
    sagomato([spostata(boc, x0, y0)], .014, ner, z, .008)
    sagomato([spostata(rett(.030, .100, .006), x0 + .660, y0 + .085, 6)], .016, ner, z, .006)
    sagomato([spostata(fusa(cor, can, tondo=.02), x0, y0)], .026, rad, z, .016)
    sagomato([spostata(rett(.040, .118, .008), x0 + .285, y0 - .036, 27)], .024, metallo("ottone", .2, .1, .2), z, .006)
    sagomato([spostata(rett(.335, .034, .014), x0 - .310, y0 + .268)], .029, luc, z, .008)
    sagomato([spostata(curva([(-.445, .20), (-.425, .20), (-.420, .02), (-.400, -.09), (-.420, -.08), (-.448, .02)], True, 6), x0, y0)], .0006, luc, z + .0262, .0001)
    sc = pittura((.035, .024, .016), .04, lucido=0)
    piatta("La Pipa Corta", PLAYBALL, 0, -.175, z, 1.90, .330, sc)
    piatta("sali e tabacchi", PLAYBALL, 0, -.415, z, .96, .115, sc)


@insegna("salice_silver")
def f():
    """Colazioni: un cucchiaino d'acciaio lungo tre metri, con la schiuma del cappuccino nella coppa."""
    strada((3.2, 1.15))
    meta = curva([(-1.465, 0), (-1.42, .20), (-1.20, .37), (-.92, .37), (-.68, .22), (-.52, .10), (-.36, .095), (-.16, .17), (.10, .255), (.70, .275), (1.25, .290), (1.42, .19), (1.465, 0)], False, 10)
    acc = metallo("alluminio", .24, .05, .22)
    z = pannello((meta + [(x, -y) for x, y in meta[-2:0:-1]])[::-1], acc, .034, .016, smusso=.016)
    c = spostata(ovale(.340, .285, 80, .92), -1.075, 0)
    sagomato([max(margine([c], .022, .003), key=len), c[::-1]], .010, acc, z - .002, .004)
    zc = pannello(c, liscio((.30, .14, .055), .35, .3), .003, z, smusso=.0006)
    r = random.Random(2)
    sch = [(-1.075 + (.262 + .020 * math.sin(3 * q + 1) + .012 * math.sin(7 * q)) * math.cos(q), (.215 + .016 * math.sin(4 * q) + .012 * math.sin(6 * q + 2)) * math.sin(q)) for q in (2 * math.pi * k / 70 for k in range(70))]
    zz = pannello(sch, pittura("panna", 0, lucido=.1), .006, zc, smusso=.003)
    cuore = [(.115 * math.sin(q) ** 3, .0075 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in (2 * math.pi * k / 60 for k in range(60))]
    sagomato([spostata(cuore[::-1], -1.075, .005, 90)], .0008, liscio((.36, .17, .065), .4, .2), zz, .0002)
    ner = pittura("ardesia", 0, lucido=.3)
    piatta("SILVER", MONT, .640, .060, z, 1.28, .240, ner, peso=800, spazio=.06)
    piatta("colazioni · centrifugati", MONT, .640, -.150, z, 1.26, .086, ner, peso=700)


@insegna("corsano_del_viale")
def f():
    """Bar: il viale alberato in prospettiva, a strati di compensato, col nome scritto in terra come sulle strade."""
    strada((3.2, 1.35))
    z = pannello(rett(2.90, 1.16, .05), pittura("crema", .15, lucido=.2), .024, .010, smusso=.005)
    a = rett(2.90, 1.16, .05)
    yo = .130
    sagomato(dentro([[(-1.6, -.7), (1.6, -.7), (1.6, yo), (-1.6, yo)]], a), .004, pittura("salvia", .15, lucido=.1), z, .001)
    z += .0044
    sagomato(dentro([[(-1.50, -.60), (1.50, -.60), (.045, yo), (-.045, yo)]], a), .004, pittura("ardesia", .18, lucido=.1), z, .001)
    zs = z + .0044
    for s in (-1, 1):
        sagomato(dentro([[(s * 1.50, -.60), (s * 1.62, -.60), (s * .050, yo), (s * .045, yo)][::s]], a), .005, pittura("panna", .1), z, .001)
    tro = pittura("cacao", .15, lucido=.1)
    ver = [pittura(c, .15, lucido=.2) for c in ("bosco", "verde", "oliva")]
    r = random.Random(5)
    for k in range(7, -1, -1):
        t = 1 / (1 + .52 * k)
        for s in (-1, 1):
            x, y, zz = s * (.085 + 1.215 * t), yo - .460 * t, zs + .006 * (7 - k)
            sagomato(dentro([[(x - .030 * t, y), (x + .030 * t, y), (x + .022 * t, y + .45 * t), (x - .022 * t, y + .45 * t)]], a), .005, tro, zz, .001)
            c_ = [spostata(poligono(26, q * t), x + dx * t, y + dy * t) for dx, dy, q in ((0, .62, .185), (-.12, .50, .135), (.12, .50, .135), (.02, .46, .150))]
            sagomato(dentro([fusa(*c_, tondo=.01 * t)], a), .008, ver[(k + (s > 0)) % 3], zz + .003, .0025)
    f_ = lambda x, y: (x * (1 - .95 * y), y * (1 + .25 * y))
    piatta("Del Viale", LILITA, 0, -.330, zs, 1.60, .330, pittura("panna", .15, lucido=0), piega=f_)
    piatta("caffè · cornetti · pasticciotti", LILITA, 0, .430, zs - .0080, 1.62, .110, pittura("bosco", .06))


@insegna("santamaria_la_cafederia")
def f():
    """Bar: la macchina del caffè vista dal banco: carrozzeria rossa e cromo, tre gruppi, le tazzine e il manometro."""
    strada((3.2, 1.45))
    cro, ros, ner = metallo("cromo", .12, .1, .2), pittura("rosso", .06, lucido=.8), plastica("nero", .25, .6)
    for s in (-1, 1):
        scatola(.16, .62, .060, cro, s * 1.31, -.200, .012, .014)
    scatola(2.50, .46, .016, metallo("acciaio", .3, .2, .3), 0, -.180, .010, .004)
    a = [(-1.46, .02), (1.46, .02), (1.46, .30)] + curva([(1.44, .44), (1.32, .54), (.90, .585), (-.90, .585), (-1.32, .54), (-1.44, .44)], False, 8) + [(-1.46, .30)]
    z = pannello(a, ros, .090, .012, orlo=cro, largo=.024, alto=.014, smusso=.016)
    piatta("La Caffetteria", PACIFICO, 0, .330, z, 2.10, .370, pittura("panna", .04, lucido=.4))
    for x in (-.86, 0, .86):
        tornito([(0, .060), (.110, .055), (.118, 0), (.118, -.060), (.092, -.075), (.092, -.120), (0, -.122)], cro, x, -.025, .110)
        tornito([(0, .02), (.100, .02), (.104, -.035), (.060, -.055), (0, -.057)], cro, x, -.150, .112)
        for d_ in (-.030, .030):
            tubo([(x + d_ * .3, -.200, .112), (x + d_, -.235, .112), (x + d_, -.255, .112)], .009, cro)
        o = tornito([(0, 0), (.016, .0), (.019, .05), (.026, .15), (.022, .200), (0, .208)], ner, x, -.165, .20)
        o.rotation_euler = (math.radians(78), 0, 0)
        for d_ in (-.064, .064):                                       # due tazzine per gruppo
            tornito([(0, -.095), (.028, -.095), (.048, -.050), (.054, 0), (.049, 0), (.040, -.045), (0, -.060)], pittura("panna", 0, lucido=.7), x + d_, -.300, .112)
    for x in (-.43, .43):
        tornito([(.078, 0), (.078, .016), (.068, .020), (.062, .012)], cro, x, -.130, .026, "Z", 50)
        sagomato([poligono(40, .068)], .006, pittura("panna", 0), .026, .001, x, -.130)
        sagomato([spostata([(-.012, -.004), (.050, -.001), (.050, .001), (-.012, .004)], x, -.130, 118 if x < 0 else 62)], .002, plastica("rosso", .3, .4), .0335, .0005)
        borchia(x, -.130, .034, .008, ner)
    z = pannello(rett(2.94, .185, .018), cro, .110, .012, y=-.485, smusso=.010)
    zz = pannello(rett(2.10, .140, .010), ner, .004, z - .001, y=-.485, smusso=.001)
    piatta("caffè · cornetti · pasticciotti", PACIFICO, 0, -.485, zz, 1.62, .112, pittura("panna", .03))


@insegna("casarano_acquerello")
def f():
    """Forno: la scatola di latta degli acquerelli aperta, le vaschette in fila e il nome provato sul coperchio."""
    strada((3.2, 1.35))
    smo, bia = liscio((.018, .018, .020), .22, .7, .2), pittura("bianco", .08, lucido=.5)
    z = pannello(rett(2.92, 1.18, .06), smo, .030, .010, smusso=.010)
    sagomato([rett(2.92, 1.18, .06), rett(2.83, 1.09, .035)[::-1]], .022, smo, z - .002, .006)
    zc = pannello(rett(2.80, .690, .020), bia, .003, z, y=.185, smusso=.001)
    zb = pannello(rett(2.80, .330, .020), bia, .003, z, y=-.365, smusso=.001)
    scatola(2.84, .024, .026, smo, 0, -.180, z, .006)
    tinte = ("rosso", "arancio", "giallo", "limone", "verde", "bosco", "acqua", "azzurro", "blu", "viola", "fucsia", "mattone")
    r = random.Random(33)
    for i, c in enumerate(tinte):
        x = (i - 5.5) * .2265
        sagomato([rett(.200, .265, .014), rett(.176, .240, .010)[::-1]], .018, bia, zb, .003, x, -.365)
        sagomato([rett(.178, .242, .010)], .009, liscio(tuple(v * .75 for v in col(c)), .10, .9, .1), zb, .004, x, -.365)
        q = [((.052 + r.uniform(-.010, .010)) * math.cos(g), (.075 + r.uniform(-.014, .014)) * math.sin(g)) for g in (2 * math.pi * k / 16 for k in range(16))]
        sagomato([spostata(curva(q, True, 4), x + r.uniform(-.015, .015), -.365 + r.uniform(-.02, .02))], .0010, liscio(col(c), .06, 1., 0), zb + .0088, .0004)
    for k, (c, x, y, w, h) in enumerate((("celeste", -.95, .30, .42, .17), ("rosa", .10, .32, .50, .15), ("giallo", 1.00, .28, .36, .18), ("menta", -.40, .06, .46, .11), ("cipria", .70, .05, .50, .12))):
        q = [(x + w * (1 + .10 * math.sin(3 * g + k) + .06 * math.sin(7 * g + 2 * k)) * math.cos(g), y + h * (1 + .12 * math.sin(4 * g + k) + .05 * math.sin(9 * g)) * math.sin(g)) for g in (2 * math.pi * i / 90 for i in range(90))]
        chi = tuple(.74 * .60 + .40 * v for v in col(c))
        sagomato(dentro([q], spostata(rett(2.78, .67, .02), 0, .185)), .0004, sbiadito(chi, (.76, .77, .76), .45, 3), zc + .0005 * k, .0001)
    zc += .0030
    t = O.Nodi("acquerello")
    m = t.rumore((1.6, .8, 1), 3)
    piatta("Acquerello", KAUSHAN, -.02, .230, zc, 2.06, .42, t.fine(t.mescola(t.fra(m, .40, .60), (.020, .050, .330), (.330, .012, .150)), .8, 0, 0))
    piatta("puccia · pizzi · friselle", KAUSHAN, 0, -.080, zc, 1.30, .115, pittura("blu", .04, lucido=0))


costruisci_tutte()
