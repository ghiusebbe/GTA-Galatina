"""Cinquanta insegne per locali in vista che non ne avevano una (nono giro, dicembre 2026), da tutti i paesi: una funzione per insegna.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Attrezzi in insegne_officina.py e insegne_sagome.py. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


def fitto(a, passo=.03):
    """La stessa sagoma con un punto ogni `passo`: così si può piegare senza spigoli."""
    out = []
    for p, q in zip(a, a[1:] + a[:1]):
        n = max(1, int(math.dist(p, q) / passo))
        out += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    return out


def dentro(anelli, contorno):
    """Solo la parte delle sagome che sta dentro il contorno."""
    return margine(anelli, 0, .0008, unione=True, dentro=contorno)


def goccia(x, y, lungo, largo, gradi):
    """Una foglia (o un petalo, o una fiamma): parte da x, y e va nella direzione data."""
    meta = [(lungo * t, largo / 2 * math.sin(math.pi * t ** .8)) for t in (k / 8 for k in range(9))]
    return spostata(meta + [(a, -b) for a, b in meta[-2:0:-1]], x, y, gradi)


def raccorda(punti, r, n=6):
    """Una spezzata con gli angoli tondi, come un tubo piegato."""
    out = [punti[0]]
    for a, b, c in zip(punti, punti[1:], punti[2:]):
        u, w = (tuple((q[i] - b[i]) / math.dist(q, b) for i in (0, 1)) for q in (a, c))
        p, s = (b[0] + u[0] * r, b[1] + u[1] * r), (b[0] + w[0] * r, b[1] + w[1] * r)
        out += [tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * b[i] + t * t * s[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]
    return out + [punti[-1]]


@insegna("nardo_nuovo_battistero")
def f():
    """Caffè: la pianta a otto lati del battistero, a intarsio di marmi, e il nome di bronzo sulla lastra di pietra."""
    strada((3.2, 1.3))
    bia, ver, ros = marmo(), marmo((.035, .100, .070), (.18, .28, .22)), marmo((.30, .085, .060), (.52, .34, .28))
    bro, x = pittura("cacao", .15, lucido=.4), -.90
    z = pannello(fusa(poligono(8, .60, 22.5), spostata(rett(2.32, .74, .01), 1.18, 0), tondo=.004), vero("sandstone_cracks", 1.6, tinge=(.74, .64, .48), forza=.5, luce=1.25), .045, .010, x=x, smusso=.005)
    for k, (r, m) in enumerate(((.535, ver), (.475, bia), (.375, ver), (.335, bia))):
        sagomato([poligono(8, r, 22.5)], .0012, m, z + .0004 * k, .0002, x)
    sagomato(stella(0, 0, .315, 8, .46, 22.5), .0012, ros, z + .0018, .0002, x)
    sagomato([poligono(8, .120, 0)], .0012, bia, z + .0024, .0002, x)
    sagomato([poligono(24, .050)], .0012, ver, z + .0030, .0002, x)
    scritta("NUOVO", CINZEL, -.26, .200, z, None, .165, bro, d=.012, ancora="s", peso=700, spazio=.10)
    scritta("BATTISTERO", CINZEL, -.26, -.035, z, 1.58, .205, bro, d=.012, ancora="s", peso=800)
    piatta("caffè in ghiaccio · latte di mandorla", PLAYFAIR, -.26, -.255, z, 1.66, .090, pittura("cacao", 0), ancora="s")


@insegna("tuglie_dei_mille_e_uno")
def f():
    """Caffè: lamiera blu bucata con mille forellini accesi, contati, e uno in più, grosso e rosso."""
    strada((3.2, 1.3), alone=.18)
    z = pannello(rett(2.90, 1.08, .05), pittura("notte", .25, lucido=.4), .050, .010, orlo=metallo("ottone", .3, .2, .4), largo=.018, alto=.008)
    piatta("Dei Mille e Uno", BERK, 0, .255, z, 2.30, .34, pittura("crema", .1))
    LUCI.append(sagomato([spostata(poligono(8, .0082), -1.352 + i * .0262, .000 - j * .0262) for i in range(100) for j in range(10)], .001, luce("giallo", 1.5), z, .0001))
    LUCI.append(tornito([(.046, 0), (.044, .014), (.032, .030), (0, .038)], luce("rosso", 1.6), 1.326, -.118, z, "Z"))
    piatta("caffè · pasticciotti", BERK, 0, -.390, z, 1.18, .125, pittura("ocra", .1))


@insegna("nardo_largo_salandra")
def f():
    """Bar anni Sessanta: due fasce sfalsate, e la parola «largo» larga davvero."""
    strada((3.2, 1.2))
    cre = pittura("panna", .15)
    z = pannello(rett(2.92, .40, .02), vero("lacquered_cherry_wood", 1.6, 90, tinge=(.40, .19, .08), forza=.5, luce=1.1, lucido=.4), .045, y=.300, smusso=.006)
    scritta("LARGO", AUDIO, 0, .300, z, None, .235, cre, d=.016, piega=lambda x, y: (x * 2.05, y))
    z = pannello(rett(1.80, .40, .02), pittura("petrolio", .3, lucido=.4), .030, x=.56, y=-.180, smusso=.004)
    piatta("SALANDRA", AUDIO, .56, -.180, z, 1.58, .200, cre)
    z = pannello(rett(1.02, .20, .02), pittura("ocra", .3, lucido=.3), .030, x=-.90, y=-.080, smusso=.004)
    piatta("caffè · aperitivi", MONT, -.90, -.080, z, .86, .100, pittura("cacao", .1), peso=600)


@insegna("corigliano_pipels")
def f():
    """Ristorante: tubi di rame da idraulico piegati a lettere, su assi nere."""
    strada((3.2, 1.2))
    z = pannello(rett(2.88, 1.04, .006), vero("black_painted_planks", 1.5, 90, luce=1.1, sporco=.2), .035, .010, smusso=.006)
    ram, giu, h, r = metallo("rame", .24, .1, .35), metallo("ottone", .26, .1, .4), .48, .085
    m, b = h / 2, .27
    lett = {"P": (b, [[(0, 0), (0, h), (b, h), (b, m), (0, m)]], [(0, 0), (0, m)]), "I": (0, [[(0, 0), (0, h)]], [(0, 0), (0, h)]),
            "E": (b, [[(b, 0), (0, 0), (0, h), (b, h)], [(0, m), (b * .82, m)]], [(b, 0), (b, h), (b * .82, m), (0, m)]), "L": (b, [[(0, h), (0, 0), (b, 0)]], [(0, h), (b, 0)]),
            "S": (b, [[(0, 0), (b, 0), (b, m), (0, m), (0, h), (b, h)]], [(0, 0), (b, h)])}
    vuoto = .19
    x = -(sum(lett[c][0] for c in "PIPELS") + 5 * vuoto) / 2
    for c in "PIPELS":
        w, linee, giunti = lett[c]
        for l in linee:
            tubo([(x + px, -.12 + py, z + .045) for px, py in raccorda(l, r)], .026, ram, morbido=False)
        for px, py in giunti:                                          # i raccordi di ottone in capo ai tubi e dove si incrociano
            piano = c == "E" or c == "S" or (c == "L" and px) or (c == "P" and py == m)
            a, q = ((.028, 0), (px, py)) if piano else ((0, .028), (px, py))
            tubo([(x + q[0] - a[0], -.12 + q[1] - a[1], z + .045), (x + q[0] + a[0], -.12 + q[1] + a[1], z + .045)], .035, giu, morbido=False)
        x += w + vuoto
    piatta("cucina salentina", COMFORTAA, 0, -.340, z, 1.30, .125, pittura("salmone", 0))


@insegna("lecce_cortile_dei_pandolfi")
def f():
    """Ristorante: le cementine del cortile, con la greca di mattonelle decorate attorno e il nome in mezzo."""
    strada((3.2, 1.3))
    q, a = .19, {k: liscio(tuple(.86 * v for v in col(c)), .55, .15, .45) for k, c in dict(fondo="panna", blu="petrolio", rosso="mattone", ocra="ocra").items()}
    scatola(14 * q + .02, 6 * q + .02, .020, pittura("tortora", .2, lucido=0), 0, 0, .010, .002)
    cs = [((i - 6.5) * q, (j - 2.5) * q) for i in range(14) for j in range(6)]
    bordo = [(x, y) for x, y in cs if abs(x) > 6 * q or abs(y) > 2 * q]
    sagomato([spostata(rett(q - .005, q - .005, .003), x, y) for x, y in cs], .014, a["fondo"], .028, .0015)
    quarto = lambda gx, gy: [(gx, gy)] + [(gx + .082 * math.cos(t), gy + .082 * math.sin(t)) for t in ((math.pi / 2 * k / 8) + {(-1, -1): 0, (1, -1): math.pi / 2, (1, 1): math.pi, (-1, 1): 1.5 * math.pi}[(1 if gx > 0 else -1, 1 if gy > 0 else -1)] for k in range(9))]
    l = q / 2 - .0035
    sagomato([spostata(quarto(sx * l, sy * l), x, y) for x, y in bordo for sx in (-1, 1) for sy in (-1, 1)], .0008, a["blu"], .0424, .0001)
    sagomato([spostata(stella(0, 0, .074, 4, .42, 0)[0], x, y) for x, y in bordo], .0008, a["rosso"], .0424, .0001)
    sagomato([spostata(poligono(14, .019), x, y) for x, y in bordo], .0008, a["ocra"], .0434, .0001)
    piatta("Cortile dei", DMSERIF, 0, .205, .0428, None, .165, a["rosso"])
    piatta("Pandolfi", DMSERIF, 0, -.030, .0436, 1.42, .275, a["blu"])
    piatta("cucina salentina", DMSERIF, 0, -.270, .0428, .96, .105, a["rosso"])


@insegna("casarano_daun")
def f():
    """Ottica: la tavola dei pallini colorati, quella per vedere se confondi il rosso col verde. Chi legge il nome ci vede bene."""
    strada((3.2, 1.2))
    ov = ovale(1.43, .53, esp=.62)
    z = pannello(ov, plastica("panna", .3, .3, .2), .028, .010, orlo=pittura("ardesia", .2), largo=.018, alto=.010)
    r, nome = random.Random(5), [spostata(a, 0, .085) for a in lettere(testo="DAUN", font=ARCHIVO, larg=2.40, alt=.50, spazio=.06, tondo=.0008)]
    lim, targa, messi = max(margine([ov], -.036, .002), key=len), rett(1.30, .20, .02), []
    griglia = {}
    for giro, prove in ((.034, 2500), (.026, 5000), (.019, 9000), (.0125, 16000)):
        for _ in range(prove):
            x, y = r.uniform(-1.40, 1.40), r.uniform(-.50, .50)
            if abs(x) < .69 and y < -.245:
                continue
            i, j = int(x / .075 + 50), int(y / .075 + 50)
            if any(math.dist((x, y), (a, b)) < giro + q + .0035 for ii in (i - 1, i, i + 1) for jj in (j - 1, j, j + 1) for a, b, q in griglia.get((ii, jj), ())):
                continue
            su = nel_pieno(x, y, nome)
            if not nel_pieno(x, y, [lim]) or (giro > .015 and any(nel_pieno(x + giro * .6 * c, y + giro * .6 * s, nome) != su for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
                continue
            griglia.setdefault((i, j), []).append((x, y, giro))
            messi.append((x, y, giro, su))
    tinte = {True: ("rosso", "carminio", "mattone"), False: ("salvia", "menta", "sabbia")}
    for su in (True, False):
        for k in range(3):
            sagomato([spostata(poligono(16, q), x, y) for n, (x, y, q, s) in enumerate(messi) if s == su and n % 3 == k], .0008, plastica(tinte[su][k], .35, .3), z, .0001)
    piatta("occhiali · lenti", MONT, 0, -.350, z, 1.14, .120, pittura("ardesia", .05), peso=700)


@insegna("lecce_il_pizzigotto")
def f():
    """Rosticceria: lamiera gialla pizzicata in mezzo come una farfalla di pasta, e il nome che si stringe con lei."""
    strada((3.2, 1.2))
    k = lambda x: 1 - .46 * math.exp(-(x / .40) ** 2)
    xs = [-1.40 + 2.80 * i / 80 for i in range(81)]
    zig = lambda s: [(s * (1.40 + (.055 if i % 2 else 0)), s * (-.52 + 1.04 * i / 14)) for i in range(1, 14)]
    a = [(x, -.52 * k(x)) for x in xs] + zig(1) + [(x, .52 * k(x)) for x in xs[::-1]] + zig(-1)
    z = pannello(a, pittura("giallo", .3, lucido=.4), .030, .012, smusso=.008)
    ros = pittura("rosso", .15)
    for y, s in ((.30, .05), (-.30, .05), (.17, .03), (-.17, .03)):
        for l in (-1, 1):
            sagomato(striscia([(l * (.05 + .40 * t), (y * .52 + y * .70 * t ** 1.6) * (1 - .1 * t)) for t in (i / 12 for i in range(13))], .016), .0006, pittura("ocra", .1), z, .0001)
    piatta("IL PIZZICOTTO", BOWLBY, 0, .035, z + .001, 2.52, .37, ros, piega=lambda x, y: (x, y * (k(x) - .02)))
    z = pannello(rett(1.86, .165, .080), ros, .018, .040, y=-.440, smusso=.004)
    piatta("pizze · rustici · panzerotti", PAYTONE, 0, -.440, z, 1.64, .105, pittura("panna", 0))


@insegna("gallipoli_portaderra")
def f():
    """Caffè della porta di città: la grossa chiave di ferro stesa per lungo, e il nome appoggiato sopra."""
    strada((3.2, 1.2))
    cx, fer, blu = -1.225, metallo("ferro", .5, .3, .6), pittura("petrolio", .25, lucido=.4)
    tre = [cerchio(cx + .125 * math.cos(math.radians(g)), -.090 + .125 * math.sin(math.radians(g)), .110, n=30)[:-1] for g in (90, 180, 270)]
    buchi = [cerchio(cx + .125 * math.cos(math.radians(g)), -.090 + .125 * math.sin(math.radians(g)), .055, n=24)[:-1] for g in (90, 180, 270)]
    denti = [spostata(rett(.30, .30, .004), 1.245, -.225), spostata(rett(2.68, .070, .030), .13, -.090), spostata(rett(.060, .150, .02), -1.02, -.090), spostata(rett(.060, .130, .02), -.92, -.090)]
    corpo_ = fusa(*tre, *denti, tondo=.008)
    tagli = [spostata(rett(.045, .110, .002), 1.245, -.335), spostata(rett(.120, .040, .002), 1.365, -.215)]
    sagomato([max(margine([corpo_], 0, .002, meno=tagli), key=lambda a: max(p[0] for p in a) - min(p[0] for p in a))] + buchi, .036, fer, .020, .008)
    scritta("PORTA TERRA", YESEVA, .24, .180, 0, 2.38, .325, blu, d=.020, stacco=.014, distanziali=fer)
    z = pannello(rett(1.90, .175, .02), blu, .014, .014, y=-.330, x=-.06)
    piatta("caffè · cornetti · pasticciotti", YESEVA, -.06, -.330, z, 1.70, .105, pittura("crema", .1))
    for x in (-.80, .68):
        catena((x, -.120, .040), (x, -.255, .030), fer, .040, .0050)


@insegna("lecce_vico_dei_borognesi_per_palaz")
def f():
    """Caffè nel vicolo: l'avviso del tipografo dell'Ottocento, con la mano nera che indica dove girare."""
    strada((3.2, 1.3))
    ner = pittura("nero", .22, lucido=.1)
    z = pannello(smussata(2.88, 1.10, .11), pittura("crema", .4, lucido=.2, sporco=.5), .024, .010, filo=ner, dentro=.030, spesso=.014, smusso=.005)
    piatta("VICO DEI", VAST, -1.22, .310, z, 1.30, .205, ner, ancora="s")
    figura_("pointing", .845, .345, z, .335, ner, 45)
    pannello(rett(.26, .150, .004), ner, .0008, z - .0004, x=.47, y=.348, smusso=.0002)
    pannello(rett(.075, .180, .004), ner, .0008, z - .0004, x=.655, y=.348, smusso=.0002)
    pannello(rett(.052, .157, .002), pittura("crema", .2), .0008, z + .0006, x=.655, y=.348, smusso=.0002)
    piatta("BOLOGNESI", ABRIL, 0, -.010, z, 2.56, .315, ner)
    pannello(rett(2.56, .190, .004), ner, .0008, z - .0004, y=-.335, smusso=.0002)
    piatta("caffè · cornetti · pasticciotti", ABRIL, 0, -.335, z + .001, 2.10, .115, pittura("crema", .2))


@insegna("tuglie_la_ricreazione")
def f():
    """Cartoleria: l'astuccio di stoffa rossa con la cerniera gialla, e il nome sull'etichetta cucita."""
    strada((3.2, 1.2))
    ros, gia, met = stoffa("rosso", .30), pittura("giallo", .1), metallo("ottone", .3, .1, .4)
    z = pannello(ovale(1.45, .53, esp=.42), ros, .070, .010, smusso=.034)
    y = lambda x: .315 - .05 * (x / 1.3) ** 2
    xs = [-1.24 + 2.48 * i / 60 for i in range(61)]
    sagomato([[(x, y(x) - .055) for x in xs] + [(x, y(x) + .055) for x in xs[::-1]]], .003, stoffa("notte", .2), z - .002, .0008)
    for s in (-1, 1):
        cuciti([(x, y(x) + s * .046) for x in xs], plastica("panna", .7, 0), z + .002, .030, .0028)
    denti = [spostata(rett(.014, .040, .002), -1.20 + .024 * i, y(-1.20 + .024 * i) + (.008 if i % 2 else -.008)) for i in range(94)]
    sagomato(denti, .006, met, z + .001, .001)
    sagomato([rett(.095, .070, .02)], .018, met, z + .004, .005, 1.10, y(1.10))
    sagomato([rett(.200, .058, .026), spostata(rett(.060, .024, .010), .055, 0)[::-1]], .008, gia, z + .018, .002, 1.215, y(1.10) - .030, -24)
    z = pannello(rett(2.22, .60, .03), pittura("panna", .05, lucido=0), .006, z - .001, y=-.095, smusso=.002)
    cuciti([(a, b - .095) for a, b in [*rett(2.15, .53, .02), rett(2.15, .53, .02)[0]]], plastica("rosso", .7, 0), z, .036, .0034)
    piatta("La Ricreazione", CAVEAT, 0, -.030, z, 1.86, .275, pittura("blu", .05), grasso=.004)
    piatta("cartoleria · scuola", CAVEAT, 0, -.262, z, 1.12, .105, pittura("rosso", .05), grasso=.002)


@insegna("otranto_albor_vitae")
def f():
    """Ristorante: l'albero della vita di ferro, coi rami che fanno da tetto alle due parole."""
    strada((3.2, 1.4))
    bro, let, fog = metallo("bronzo", .35, .2, .55), pittura("cacao", .15, lucido=.4), [pittura(c, .25, lucido=.2) for c in ("oliva", "bosco", "ocra")]
    foglie = [[], [], []]
    rami = [[(0, -.10), (.10, .12), (.42, .23), (.86, .26), (1.20, .22), (1.44, .12)], [(0, .02), (.09, .24), (.34, .39), (.72, .46), (1.06, .44), (1.26, .37)], [(0, .12), (.05, .34), (.18, .50), (.40, .58), (.60, .59)]]
    for s in (-1, 1):
        for r, l in enumerate(rami):
            p = curva([(s * x, y) for x, y in l], False, 10)
            tubo([(x, y, .030) for x, y in p[::2]], .0125 - .0022 * r, bro)
            for k in range(8, len(p) - 1, 3):
                d = math.degrees(math.atan2(p[k + 1][1] - p[k][1], p[k + 1][0] - p[k][0]))
                foglie[(k + r) % 3].append(goccia(*p[k], .105, .046, d + (52 if k % 2 else -52)))
            foglie[0].append(goccia(*p[-1], .10, .044, math.degrees(math.atan2(p[-1][1] - p[-3][1], p[-1][0] - p[-3][0]))))
    for k in range(3):
        for j, a in enumerate(foglie[k]):
            sagomato([a], .003, fog[k], .034 + .0036 * (j % 4) + .0011 * k, .0008)
    for s in (-1, 1):
        for l in ([(.020, .15), (.035, -.10), (.045, -.30), (.16, -.40), (.55, -.425), (1.42, -.420)], [(.008, .15), (.012, -.10), (.020, -.31), (.09, -.44)]):
            tubo([(s * x, y, .026) for x, y in curva(l, False, 8)], .014, bro)
    for x, t in ((-.80, "ARBOR"), (.80, "VITAE")):
        scritta(t, MARCELLUS, x, -.170, 0, 1.24, .29, let, d=.016, stacco=.016, grasso=.006, distanziali=bro)
    z = pannello(rett(1.30, .150, .010), pittura("bosco", .2), .010, .045, y=-.485)
    piatta("cucina salentina", MARCELLUS, 0, -.485, z, 1.06, .100, pittura("crema", .1), grasso=.003)


@insegna("gallipoli_la_cortile_d_angio")
def f():
    """Ristorante: la mantovana di stoffa blu dei d'Angiò, un giglio d'oro in ogni pendente."""
    strada((3.2, 1.3))
    oro, n, w = metallo("oro", .32, .1, .4), 7, 2.80
    p, giu = w / n, lambda x: -.10 - .40 * math.sqrt(max(0, 1 - (2 * ((x + w / 2) % (w / n)) / (w / n) - 1) ** 2)) ** .75
    xs = [-w / 2 + w * i / (n * 24) for i in range(n * 24 + 1)]
    a = [(x, giu(x)) for x in xs] + [(w / 2, .52), (-w / 2, .52)]
    z = pannello(a, stoffa("blu", .32), .016, .012, smusso=.004)
    sagomato([[(x, giu(x)) for x in xs] + [(x, giu(x) + .024) for x in xs[::-1]]], .005, oro, z - .001, .0015)
    for i in range(n):
        x = -w / 2 + p * (i + .5)
        figura_("fleur-de-lys", x, -.270, z, .22, oro)
        for g in (-24, 0, 24):
            tubo([(x + .17 * math.sin(math.radians(g)), -.525 + .035 * abs(g) / 24, z), (x + .18 * math.sin(math.radians(g)), -.560 + .035 * abs(g) / 24, z)], .006, oro, morbido=False)
    scatola(2.94, .070, .070, vero("dark_wood", 1.4, 90, luce=1.1), 0, .535, .010, .012)
    piatta("Il Cortile d'Angiò", GOTICO, 0, .270, z, 2.40, .34, oro)
    piatta("cucina salentina", GOTICO, 0, .015, z, .98, .125, pittura("crema", .05))


@insegna("lecce_sergio_andonio")
def f():
    """Edicola: il pacco dei giornali del mattino visto di costa, legato con lo spago, e il foglio col nome sopra."""
    strada((3.2, 1.2))
    r = random.Random(4)
    carte = [liscio(c, .9, 0, .5) for c in ((.60, .56, .48), (.50, .47, .41), (.66, .63, .56), (.56, .42, .34))]
    y = -.535
    while y < .50:
        h = r.uniform(.020, .036)
        scatola(2.78 + r.uniform(-.05, .05), h - .003, .055 + r.uniform(-.004, .004), carte[r.choice((0, 0, 1, 2, 2, 3))], r.uniform(-.022, .022), y + h / 2, .010, .008)
        y += h
    spa = vero("rough_linen", .06, tinge=(.50, .36, .18), forza=.8, luce=1.2)
    z = pannello(rotta(2.20, .66, .002, .08, 3), pittura("panna", 0, lucido=0, sporco=.35), .004, .072, gradi=-1.2, smusso=.001)
    piatta("SERGIO ANDONIO", ABRIL, 0, .055, z, 1.98, .275, pittura("nero", .05), gradi=-1.2)
    scatola(1.98, .007, .0006, pittura("nero", 0), -.004, -.125, z, 0, -1.2)
    piatta("giornali · riviste", ABRIL, -.005, -.215, z, 1.06, .110, pittura("carminio", .05), gradi=-1.2)
    for x in (-1.22, 1.22):
        for d in (0, .016):
            tubo([(x + d, .52, .030), (x + d, .515, .078), (x + d - .01, 0, .080), (x + d, -.535, .078), (x + d, -.545, .030)], .0075, spa, morbido=False)


@insegna("lecce_campopasso")
def f():
    """Abbigliamento: un pannello quasi vuoto e il nome in fondo, tagliato dal bordo: il campo è basso."""
    strada((3.2, 1.3))
    z = pannello(rett(2.90, 1.08, .003), pittura("terracotta", .12, lucido=.1, sporco=.2), .040, .010, smusso=.002)
    a = [[(x, y * 1.75) for x, y in b] for b in lettere(testo="CAMPOBASSO", font=ARCHIVO, larg=2.80, alt=.44, tondo=.0008)]
    sagomato(dentro([spostata(b, 0, -.328) for b in a], rett(2.90, 1.08, .003)), .0010, pittura("cipria", .05, lucido=.1), z, .0002)
    piatta("moda donna · uomo", MONT, -1.38, .440, z, None, .100, pittura("cipria", .05), ancora="s", peso=600)


@insegna("leuca_mercato_25re")
def f():
    """Rosticceria: il bollino della frutta, ovale e lucido, con la corona del re."""
    strada((3.2, 1.3))
    ver, gia, pan = plastica("bosco", .18, .7), plastica("giallo", .18, .7), plastica("panna", .2, .7)
    z = pannello(ovale(1.44, .58, esp=.92), gia, .016, .010, smusso=.006)
    sagomato([ovale(1.37, .51, esp=.92)], .001, ver, z, .0002)
    fascia = dentro([rett(3.0, .37, .001)], ovale(1.37, .51, esp=.92))
    sagomato([spostata(b, 0, -.055) for b in fascia], .001, pan, z + .001, .0002)
    figura_("queen-crown", -.99, .000, z + .0025, .29, gia)
    figura_("queen-crown", .99, .000, z + .0025, .29, gia)
    piatta("MERCATO", LILITA, 0, .285, z + .0012, 1.12, .185, gia, piega=corona("", 3.2))
    piatta("25RE", LILITA, 0, -.055, z + .0024, 1.32, .315, plastica("rosso", .2, .6))
    piatta("pizze · rustici · panzerotti", LILITA, 0, -.345, z + .0012, 1.42, .100, pan, piega=corona("", -3.4))


@insegna("lecce_asien_kebab")
def f():
    """Kebab: cassonetto rosso da pochi soldi, col tetto a pagoda di lamiera verde comprato a parte."""
    strada((3.2, 1.3), alone=.05)
    z = luminosa(spostata(rett(2.52, .66, .02), 0, -.185), "rosso", pittura("bosco", .3), forza=.85, tubi_=2)
    piatta("ASIAN KEBAB", BANGERS, 0, -.110, z, 2.20, .345, luce("giallo", 1.0))
    piatta("pizze · rustici · panzerotti", BANGERS, 0, -.400, z, 1.50, .115, luce("panna", 1.0))
    su = curva([(-1.47, .345), (-1.20, .290), (-.95, .400), (-.78, .580)], False, 10)
    giu = [(x, .190 + .115 * (abs(x) / 1.47) ** 4) for x in (1.47 - 2.94 * i / 40 for i in range(41))]
    tetto = su + [(-x, y) for x, y in su[::-1]] + giu
    zt = pannello(tetto, pittura("bosco", .3, lucido=.5), .150, .010, smusso=.010)
    for i in range(-9, 10):
        x = i * .125
        fondo_ = .200 + .115 * (abs(x) / 1.47) ** 4
        cima = min(.575, .575 if abs(x) < .70 else .575 - (abs(x) - .70) * .62)
        tubo([(x, fondo_, zt), (x * .80 if abs(x) > .7 else x * .86, cima - .012, zt)], .012, pittura("bosco", .4, lucido=.5), morbido=False)
    tubo([(-.80, .585, zt), (.80, .585, zt)], .020, pittura("giallo", .3), morbido=False)
    for s in (-1, 1):
        borchia(s * 1.455, .340, zt, .030, pittura("giallo", .2))


@insegna("lecce_rococo")
def f():
    """Abbigliamento: ovale rosa cipria nella cornice a riccioli dorati, tutta curve."""
    strada((3.2, 1.3))
    oro, bor = metallo("oro", .30, .1, .35), pittura("bordeaux", .08)
    z = pannello(ovale(1.02, .47), pittura("cipria", .15, lucido=.2), .030, .010, orlo=oro, largo=.030, alto=.020)
    for s in (-1, 1):
        v = 1 if s > 0 else -1
        for x, y, r, g, par, ve in ((1.125, .250, .175, 1.7, 200, 1), (1.125, -.250, .175, 1.7, 160, -1), (1.335, .0, .110, 1.5, 180, 1), (.72, .435, .100, 1.6, 235, 1), (.72, -.435, .100, 1.6, 125, -1)):
            ricciolo(s * x, y, .036, r, g, oro, .0165, ve * v, par if s > 0 else 180 - par)
        for x, y, g in ((1.185, .370, 48), (1.185, -.370, -48), (1.260, .285, 8), (1.260, -.285, -8), (.885, .385, 66), (.885, -.385, -66)):
            sagomato([goccia(s * x, y, .150, .055, g if s > 0 else 180 - g)], .012, oro, .030, .005)
    sagomato([goccia(0, .485, .115, .07, g) for g in (90,)] + [goccia(s * .035, .490, .12, .05, 90 - s * 42) for s in (-1, 1)], .014, oro, .034, .005)
    piatta("Rococò", GREAT, 0, .060, z, 1.38, .46, bor, grasso=.008)
    piatta("moda donna · uomo", PLAYFAIR, 0, -.265, z, .96, .090, bor)


@insegna("lecce_lold_bandiera")
def f():
    """Abbigliamento, sporge dal muro: lo scudo col tessuto scozzese e il nome sulla fascia nera."""
    bandiera_(.90, 1.00)
    s, oro = scudo(.82, .92), metallo("oro", .3, .1, .3)
    z = pannello(s, stoffa("bosco", .30), .040, -.020, orlo=metallo("ottone", .26, .1, .3), largo=.022, alto=.010)
    d = max(margine([s], -.020, .002), key=len)
    passo = .272
    vert, oriz = [[spostata(rett(.105, 1.2, .001), i * passo, 0) for i in (-1, 0, 1)]], [[spostata(rett(1.2, .105, .001), 0, .06 + i * passo) for i in (-2, -1, 0, 1)]]
    sagomato(dentro(vert[0], d), .0005, stoffa("notte", .30), z, .0001)
    sagomato(dentro(oriz[0], d), .0005, stoffa("notte", .30), z + .0005, .0001)
    sagomato([b for i in (-1, 0, 1) for j in (-2, -1, 0, 1) for b in dentro([spostata(rett(.105, .105, .001), i * passo, .06 + j * passo)], d)], .0005, stoffa((.012, .016, .030), .30), z + .0010, .0001)
    for k, (c, sp, q) in enumerate((("giallo", .009, 0), ("carminio", .013, .5))):
        sagomato(dentro([spostata(rett(sp, 1.2, .0005), (i + q) * passo, 0) for i in (-2, -1, 0, 1)], d), .0005, stoffa(c, .3), z + .0015 + .001 * k, .0001)
        sagomato(dentro([spostata(rett(1.2, sp, .0005), 0, .06 + (i + q) * passo) for i in (-3, -2, -1, 0, 1)], d), .0005, stoffa(c, .3), z + .0020 + .001 * k, .0001)
    z = pannello(rett(.86, .330, .006), pittura("nero", .15, lucido=.5), .012, z + .001, y=.085, filo=oro, dentro=.014, spesso=.006)
    piatta("LORD", CINZEL, 0, .130, z, .72, .170, oro, peso=800)
    piatta("moda donna · uomo", CINZEL, 0, -.025, z, .72, .062, oro, peso=700)


@insegna("lecce_albano_carlisi")
def f():
    """Enoteca: i fondi di bottiglia legati a piombo come una vetrata, con la luce dietro, e la fascia di ferro col nome."""
    strada((3.2, 1.3), alone=.10)
    r, rr = random.Random(8), .0875
    pio = metallo("ferro", .5, .2, .5)
    z = pannello(rett(2.92, 1.10, .01), liscio((.030, .032, .030), .6, .1, .2), .060, .010)
    tinte = {"a": (.070, .185, .045), "b": (.13, .22, .035), "c": (.36, .19, .035), "d": (.035, .145, .070)}
    file_ = {k: [] for k in tinte}
    for j in range(7):
        for i in range(17 if j % 2 == 0 else 16):
            x, y = (i - (8 if j % 2 == 0 else 7.5)) * rr * 1.955, (j - 3) * rr * 1.72
            if abs(y) > .16:
                file_[r.choice("aaabbcd")].append((x, y))
    for k, v in file_.items():
        LUCI.append(sagomato([spostata(poligono(28, rr * .93), x, y) for x, y in v], .010, luce(tinte[k], 1.0), z, .004))
        for f_, l in ((.72, .75), (.30, 1.55)):
            sagomato([spostata(b, x, y) for x, y in v for b in (poligono(24, rr * f_), poligono(24, rr * (f_ - .07)))], .0008, luce(tuple(l * q for q in tinte[k]), 1.0), z + .0102, .0001)
    zf = pannello(rett(2.92, .44, .004), pio, .016, z + .002, smusso=.004)
    piatta("ALBANO CARLISI", CINZEL, 0, .050, zf, 2.58, .215, pittura("crema", .1), peso=800)
    piatta("vini del Salento", CINZEL, 0, -.140, zf, 1.10, .095, pittura("ocra", 0), peso=800)
    cornice(2.86, 1.04, [(0, 0), (0, .026), (.030, .026), (.030, -.06)], pio, 0, 0, z)
    for x in (-1.41, 1.41):
        for y in (-.17, .17):
            borchia(x, y, zf, .016, pio)


@insegna("lecce_adenze")
def f():
    """Ristorante greco e salentino: un pezzo di vaso antico, curvo, terracotta e nero, con la greca sopra e sotto."""
    strada((3.2, 1.3))
    c, dy = corona("", -2.9), -.175
    curvo = lambda aa: [[(p[0], p[1] + dy) for p in (c(*q) for q in fitto(a, .02))] for a in aa]
    z = pannello(curvo([rotta(2.62, .78, .007, .07, 12)])[0], pittura("terracotta", .18, lucido=.35), .034, .012, smusso=.006)
    ner = liscio((.016, .013, .012), .2, .6, .1)
    p, h, s = .1475, .100, .0165
    def greca(y0, v):
        q = []
        for i in range(-8, 8):
            x = i * p + p * .14
            for x0, y1, x1, y2 in ((0, 0, 0, h), (0, h, .72 * p, h), (.72 * p, h, .72 * p, .36 * h), (.72 * p, .36 * h, .36 * p, .36 * h), (0, 0, p, 0) if i < 7 else (0, 0, .72 * p, 0)):
                q.append([(x + a, y0 + v * b) for a, b in ((x0 - s / 2, min(y1, y2) - s / 2), (x1 + s / 2 if x1 > x0 else x0 + s / 2, min(y1, y2) - s / 2), (x1 + s / 2 if x1 > x0 else x0 + s / 2, max(y1, y2) + s / 2), (x0 - s / 2, max(y1, y2) + s / 2))] if x1 >= x0
                         else [(x + a, y0 + v * b) for a, b in ((x1 - s / 2, y1 - s / 2), (x0 + s / 2, y1 - s / 2), (x0 + s / 2, y1 + s / 2), (x1 - s / 2, y1 + s / 2))])
        return margine(q, 0, .0005, unione=True)
    for y0, v in ((.225, 1), (-.225, -1)):
        sagomato(curvo(greca(y0, v)), .0008, ner, z, .0001)
    piatta("ATENE", META, 0, dy + .080, z, 1.55, .240, ner, piega=c, grasso=.004)
    piatta("cucina salentina", META, 0, dy - .148, z, 1.24, .095, ner, piega=c)


@insegna("lecce_salendinamente")
def f():
    """Regali: carta da pacchi stampata col rullo, polpi, olive e fari, e il cartellino legato sopra."""
    strada((3.2, 1.2))
    z = pannello(rett(2.90, 1.04, .010), liscio((.36, .235, .120), .85, 0, .35), .050, .010, smusso=.006)
    bia, nomi = pittura("panna", .25, lucido=0), ("octopus", "olive", "lighthouse", "sailboat", "fishbone", "grapes", "amphora")
    for j in range(5):
        for i in range(13):
            x, y = (i - 6 + (.5 if j % 2 else 0)) * .232, (j - 2) * .212
            if abs(x) < 1.36 and not (abs(y) < .22 and abs(x) < 1.12):
                figura_(nomi[(i * 3 + j * 2) % 7], x, y, z, .125, bia, (-14, 9, 0, 16)[(i + j) % 4], alt=None)
    spa = vero("rough_linen", .06, tinge=(.62, .10, .08), forza=.9, luce=1.2)
    for y in (.012, -.012):
        tubo([(-1.46, y, .03), (-1.45, y, z + .006), (1.45, -y, z + .006), (1.46, -y, .03)], .0085, spa, morbido=False)
    z = pannello(etichetta(2.40, .50, .20), pittura("panna", .05, lucido=0, sporco=.3), .006, z + .016, smusso=.0015)
    sagomato([poligono(24, .050), poligono(24, .024)], .003, metallo("ottone"), z, .001, -1.080, 0)
    tubo([(-1.080, .0, z - .01), (-1.090, .02, z + .016), (-1.20, .05, z + .012), (-1.32, .012, z - .010)], .0075, spa)
    piatta("Salentinamente", LECKERLI, .085, .045, z, 1.98, .285, pittura("petrolio", .05))
    piatta("idee regalo", LECKERLI, .085, -.170, z, .66, .110, pittura("rosso", .05))


@insegna("lecce_fresco_pesce_bar")
def f():
    """Rosticceria di pesce: il coperchio di una cassetta di polistirolo, scritto col pennarello e chiuso col nastro blu."""
    strada((3.2, 1.3))
    t = O.Nodi("polistirolo")
    t.rilievo(t.foto("schegge", .30), .004, .6)
    pol = t.fine(t.sporca(t.mescola(t.fra(t.rumore(60, 2), .4, .6), (.80, .82, .82), (.70, .72, .73)), .45), .85, 0, .1)
    z = pannello(rett(2.90, 1.08, .11), pol, .060, .010, orlo=pol, largo=.085, alto=.026, smusso=.016)
    blu = pittura("blu", .12, lucido=.1)
    piatta("Fresco Pesce", KNEWAVE, -.02, .130, z, 2.02, .30, blu, gradi=1.5)
    piatta("BAR", KNEWAVE, -.62, -.205, z, None, .245, blu, gradi=1.5)
    piatta("pizze · rustici · panzerotti", CAVEAT, .30, -.205, z, 1.28, .115, blu, grasso=.004, gradi=1.5)
    for s in (-1, 1):
        pannello(rotta(.150, 1.12, .003, .04, 5 + s), liscio((.030, .125, .34), .25, .5, .1), .002, z + .0265, x=s * 1.200, gradi=s * 2, smusso=.0005)


@insegna("corigliano_olo_kilo")
def f():
    """Trattoria a peso: l'etichetta che esce dalla bilancia, col codice a barre, sulla sua striscia di carta gialla."""
    strada((3.2, 1.2))
    pannello(rotta(3.0, 1.12, .0025, .1, 6), liscio((.62, .47, .20), .5, .3, .2), .010, .008, smusso=.001)
    z, ner = .0190, pittura("nero", .12, lucido=0)
    z = pannello(rett(2.64, .98, .07), liscio((.76, .76, .73), .45, .2, .2), .002, z, smusso=.0005)
    pannello(rett(2.64, .165, .001), pittura("verde", .1), .0006, z - .0002, y=.310, smusso=.0001)
    piatta("antipasti · primi · dolci", MONT, 0, .310, z + .0006, 1.72, .110, pittura("bianco", 0), peso=700)
    piatta("OLO KILO", ARCHIVO, -1.20, .015, z, 1.62, .315, ner, ancora="s")
    r, x = random.Random(21), .60
    barre = []
    while x < 1.17:
        w = r.choice((.008, .008, .016, .024))
        barre.append(spostata(rett(w, .43 if len(barre) not in (0, 1, 16, 17) else .47, .0005), x + w / 2, -.055 if len(barre) not in (0, 1, 16, 17) else -.075))
        x += w + r.choice((.009, .009, .017, .022))
    sagomato(barre, .0006, ner, z, .0001)
    for i, (t_, x) in enumerate((("peso", -1.20), ("tara", -.62), ("euro/kg", -.06))):
        piatta(t_, OVERPASS, x, -.235, z, None, .062, ner, ancora="s", peso=700)
        scatola(.44, .006, .0006, ner, x + .22, -.385, z, 0)
    for x in (-1.20, -.62, -.06):
        piatta({-1.20: "1,000", -.62: "0,000", -.06: "9,90"}[x], ARCHIVO, x, -.325, z, None, .078, ner, ancora="s")


@insegna("lecce_dolciumi_cometa")
def f():
    """Dolciumi: la stella di Natale rimasta su tutto l'anno, con le lampadine e la coda di lamiera blu."""
    strada((3.2, 1.3), alone=.16)
    blu, gia = pittura("notte", .25, lucido=.4), pittura("giallo", .25, lucido=.3)
    su = curva([(-1.05, .34), (-.40, .40), (.40, .36), (1.02, .40), (1.47, .53)], False, 10)
    giu = curva([(1.44, -.52), (.90, -.38), (.30, -.36), (-.40, -.40), (-1.05, -.34)], False, 10)
    coda = su + [(1.20, .29), (1.40, .17), (1.16, .02), (1.42, -.16), (1.17, -.27)] + giu
    z = pannello(coda, blu, .024, .010, orlo=gia, largo=.020, alto=.006)
    st = lambda r, q=.50: stella(-1.00, .0, r, 8, q, 90)[0]
    zs = pannello(st(.56), gia, .030, .036, smusso=.006)
    sagomato([st(.40)], .0010, pittura("panna", .2), zs, .0002)
    bulbi(list(perle([st(.49, .53) + st(.49, .53)[:1]], .128)), zs, .0155)
    for x, y, r in ((1.02, .20, .042), (1.06, -.16, .034), (-.30, .29, .030)):
        sagomato(stella(x, y, r, 5, .42), .0008, gia, z, .0001)
    piatta("DOLCIUMI", LIMELIGHT, .28, .205, z, 1.16, .150, gia)
    piatta("COMETA", LIMELIGHT, .28, -.035, z, 1.34, .255, pittura("panna", .1))
    piatta("dolci · confetti", LIMELIGHT, .28, -.255, z, .88, .090, gia)


@insegna("lecce_deje_vu")
def f():
    """Ristorante: la stessa insegna due volte, una dietro l'altra, e il nome che si vede doppio."""
    strada((3.2, 1.3))
    f_ = ovale(1.27, .43, esp=.55)
    for k, (x, y, g, c, l, o) in enumerate(((.150, .115, 0, "salvia", "panna", "panna"), (-.120, -.100, 0, "petrolio", "panna", "ocra"))):
        z = pannello(f_, pittura(c, .45 - .25 * k, lucido=.3), .024, .010 + .040 * k, orlo=pittura(o, .3 - .15 * k), largo=.020, alto=.008, x=x, y=y)
        if k:
            piatta("Déjà Vu", OLEO, x + .070, y + .125, z, 1.86, .42, liscio((.030, .155, .190), .5, .1, .2))
        piatta("Déjà Vu", OLEO, x, y + .065, z + .001 * k, 1.86, .42, pittura(l, .1))
        piatta("cucina salentina", OLEO, x, y - .265, z, .98, .120, pittura(o, .1))


@insegna("lecce_piadina_salentina_doc")
def f():
    """Rosticceria: la piadina piegata a metà, con le bruciature della piastra, e il nome marchiato a fuoco."""
    strada((3.2, 1.3))
    def pasta(chiaro, bruno):
        t = O.Nodi("piadina")
        m = t.fra(t.conto("ADD", t.conto("MULTIPLY", t.rumore((6.5, 7.5, 1), 3), .75), t.conto("MULTIPLY", t.rumore(26, 3), .25)), .54, .67)
        t.rilievo(t.rumore(9, 4), .010, .5)
        return t.fine(t.mescola(m, chiaro, bruno), .75, 0, .1)
    bordo = lambda w, h, s: [(x + random.Random(s + i).uniform(-.006, .006), y + random.Random(s + i + 500).uniform(-.006, .006)) for i, (x, y) in enumerate(lunetta(w, h, 70))]
    pannello(bordo(2.90, 1.10, 1), pasta((.60, .43, .24), (.24, .11, .040)), .026, .010, y=.030, smusso=.012)
    z = pannello(bordo(2.80, 1.06, 2), pasta((.74, .57, .35), (.40, .20, .075)), .030, .038, y=-.015, smusso=.014)
    bru = pittura("cacao", .12, lucido=0)
    piatta("Piadina", PAYTONE, 0, .235, z, 1.36, .30, bru)
    piatta("SALENTINA DOC", PAYTONE, 0, -.065, z, 2.12, .205, bru)
    piatta("pizze · rustici · panzerotti", PAYTONE, 0, -.340, z, 2.02, .120, pittura("bordeaux", .05, lucido=0))


@insegna("lecce_i_garri_bandiera")
def f():
    """Bar, sporge dal muro: due galletti segnavento di ferro, uno di fronte all'altro, sopra la tavoletta rossa."""
    bandiera_(.90, 1.00)
    fer, gia = metallo("ferro", .5, .2, .5), pittura("giallo", .2)
    g = lettere(figura="rooster", larg=.36, tondo=.0008)
    mezzo = (min(p[1] for a in g for p in a) + max(p[1] for a in g for p in a)) / 2
    for s in (-1, 1):
        sagomato([[(s * x + s * .215, y - mezzo + .245) for x, y in (a if s > 0 else a[::-1])] for a in g], .012, fer, .0, .003)
    tubo([(-.42, .045, .006), (.42, .045, .006)], .012, fer, morbido=False)
    tubo([(0, -.02, .006), (0, .40, .006)], .010, fer, morbido=False)
    borchia(0, .415, .006, .026, gia)
    for x in (-.30, .30):
        tubo([(x, .045, .006), (x, -.05, .006)], .009, fer, morbido=False)
    z = pannello(scavata(.86, .41, .055), pittura("carminio", .3, lucido=.3), .026, -.010, y=-.245, filo=gia, dentro=.020, spesso=.007)
    piatta("I GALLI", RYE, 0, -.190, z, .70, .175, pittura("crema", .1))
    piatta("caffè · aperitivi", RYE, 0, -.360, z, .56, .066, gia)


@insegna("corigliano_il_sipario")
def f():
    """Cocktail bar: il sipario rosso che si apre sul nome, con la mantovana e le luci della ribalta."""
    strada((3.2, 1.3), alone=.18)
    ros, oro = stoffa("carminio", .30), metallo("oro", .3, .1, .3)
    scatola(2.84, 1.06, .020, pittura("nero", .15, lucido=.1), 0, 0, .010, .002)
    for s in (-1, 1):
        tenda(.66, 1.02, ros, s * 1.10, -.020, .034, 6, .030, 3 + s)
    tenda(2.90, .215, ros, 0, .425, .080, 26, .022, 9)
    scatola(2.92, .026, .012, oro, 0, .310, .118, .004)
    scatola(2.94, .060, .150, vero("dark_wood", 1.3, 90), 0, .540, .010, .010)
    scatola(2.94, .070, .160, vero("dark_wood", 1.3, 90), 0, -.525, .010, .010)
    z = .0312
    piatta("IL", LIMELIGHT, 0, .205, z, None, .115, oro)
    piatta("SIPARIO", LIMELIGHT, 0, -.010, z, 1.38, .265, pittura("crema", .05))
    piatta("cocktail · stuzzichini", LIMELIGHT, 0, -.255, z, 1.26, .100, oro)
    bulbi([(-.60 + .15 * i, -.450) for i in range(9)], .040, .020)


@insegna("tuglie_nasoteca")
def f():
    """Profumeria: lo schedario di legno dell'archivio, un cassettino per lettera, con la targhetta e il pomello."""
    strada((3.2, 1.3))
    scuro_, chi, ott, car = vero("smoked_walnut_veneer", 1.5, 90, tinge=(.22, .11, .05), forza=.5), vero("oak_veneer_01", 1.3, 90, tinge=(.52, .30, .13), forza=.55, luce=1.2, fondo=.002), metallo("ottone", .28, .2, .4), pittura("panna", .05, lucido=0, sporco=.35)
    scatola(2.82, 1.10, .040, scuro_, 0, .0, .010, .008)
    for k, c in enumerate("NASOTECA"):
        x, y = (k % 4 - 1.5) * .680, .315 - .440 * (k // 4)
        scatola(.650, .410, .026, chi, x, y, .052, .006)
        sagomato([rett(.340, .270, .012), rett(.296, .226, .004)[::-1]], .010, ott, .079, .003, x, y + .045)
        scatola(.310, .240, .0030, car, x, y + .045, .079, .0005)
        piatta(c, PLAYFAIR, x, y + .045, .0824, None, .185, pittura("nero", .05), grasso=.004)
        tornito([(.012, 0), (.010, .014), (.022, .024), (.024, .034), (.014, .043), (0, .045)], ott, x, y - .145, .078, "Z")
        for s in (-1, 1):
            borchia(x + s * .159, y + .045, .089, .006, ott)
    scatola(2.72, .150, .016, ott, 0, -.445, .050, .003)
    piatta("cosmesi · profumi", PLAYFAIR, 0, -.445, .0664, 1.12, .105, pittura("nero", .05), grasso=.003)


@insegna("sancataldo_tarandini")
def f():
    """Macelleria: una salsiccia lunga quanto la vetrina, legata con lo spago, col nome dentro."""
    strada((3.2, 1.2))
    c = corona("", 5.5)
    car, chi, spa = pittura((.40, .040, .026), .10, lucido=.6, ruvido=.3), pittura((.56, .17, .13), .1, lucido=.7), pittura("panna", .1, lucido=0)
    salame = lambda a, b, x: [c(px + x, py) for px, py in ovale(a, b, 90, .62)]
    corpo_ = fusa(salame(1.06, .315, 0), *(salame(.235, .185, s * 1.25) for s in (-1, 1)), *([c(px + s * 1.045, py) for px, py in rett(.12, .085, .01)] for s in (-1, 1)), tondo=.022)
    z = pannello(corpo_, car, .050, .012, y=.115, smusso=.020)
    sagomato(striscia([(x, c(x, .222)[1] + .115) for x in (-.86 + 1.5 * i / 30 for i in range(31))], .034), .0008, chi, z, .0001)
    for s in (-1, 1):
        sagomato(striscia([(s * 1.25 - .12 + .22 * i / 10, c(s * 1.25, .125)[1] + .115) for i in range(11)], .022), .0008, chi, z, .0001)
        for d in (-.012, .012):
            tubo([(s * 1.045 + d + px, c(1.045, 0)[1] + .115 + py, q) for px, py, q in ((0, .150, .02), (0, .110, z + .002), (.004, 0, z + .006), (0, -.110, z + .002), (0, -.150, .02))], .0085, spa, morbido=False)
    piatta("TARANDINI", CHANGO, 0, .085, z, 1.78, .275, pittura("panna", .08), piega=c)
    z = pannello(rett(1.36, .190, .020), pittura("panna", .2, lucido=.4), .016, .012, y=-.395, orlo=pittura((.33, .06, .045), .1), largo=.012, alto=.004)
    piatta("carne · fornello", PAYTONE, 0, -.395, z, 1.10, .115, pittura((.33, .060, .045), .05))


@insegna("lecce_verde")
def f():
    """Ristorante: la parete di foglie, folta, e le cinque lettere bianche accese davanti."""
    strada((3.2, 1.3), alone=.12)
    r = random.Random(3)
    scatola(2.84, 1.06, .030, pittura("bosco", .1, lucido=0), 0, 0, .010, .01)
    for k, (c, s) in enumerate((((.012, .050, .014), 0), ((.030, .105, .022), 1), ((.070, .175, .035), 2), ((.155, .260, .060), 3))):
        v, fa = [], []
        for _ in range((520, 560, 480, 190)[k]):
            x, y, l, g, a, b = r.uniform(-1.40, 1.40), r.uniform(-.51, .50), r.uniform(.050, .092), r.uniform(0, 6.28), r.uniform(-.5, .5), r.uniform(-.5, .5)
            z0, n, m = .034 + .014 * s + r.uniform(0, .012), len(v), .52
            for u, w, su in ((0, 0, 0), (.30, .5 * m, .10), (.62, .42 * m, .12), (1, 0, 0), (.62, -.42 * m, .12), (.30, -.5 * m, .10), (.45, 0, 0)):
                px, py = l * (u - .5), l * w
                v.append((x + px * math.cos(g) - py * math.sin(g), y + px * math.sin(g) + py * math.cos(g), z0 + su * l + a * px * .8 + b * py * .8 + .012))
            fa += [(n + 6, n + i, n + (i + 1) % 6) for i in range(6)]
        maglia("foglie", v, fa, liscio(c, .38, .35, .1), liscia=False)
    scatolate("VERDE", MONT, 0, .080, .100, 2.05, .40, "panna", d=.050, forza=1.5, peso=800, spazio=.08)
    z = pannello(rett(1.36, .180, .090), pittura("bosco", .05, lucido=.2), .012, .098, y=-.330)
    piatta("cucina salentina", MONT, 0, -.330, z, 1.06, .105, pittura("panna", 0), peso=600)


@insegna("corigliano_sinfonia")
def f():
    """Ristorante: il piano di un violino steso per lungo, vernice ambrata, le due effe e il nome in mezzo."""
    strada((3.2, 1.3))
    meta = [(-1.47, 0), (-1.40, .30), (-1.12, .455), (-.80, .420), (-.60, .330), (-.545, .375), (-.42, .315), (0, .285), (.40, .325), (.52, .400), (.575, .345), (.80, .470), (1.12, .545), (1.40, .37), (1.475, 0)]
    a = curva(meta + [(x, -y) for x, y in meta[-2:0:-1]], True, 8)
    leg, ner = vero("lacquered_cherry_wood", 1.7, 0, tinge=(.78, .27, .050), forza=.85, luce=3.3, lucido=.5, ruvido=(.2, .5), sporco=.2), pittura("cacao", 0, lucido=.3)
    z = pannello(a, leg, .050, .010, smusso=.018, filo=ner, dentro=.036, spesso=.007)
    for s in (-1, 1):                                                  # le effe, coricate come il violino
        x0 = -.93
        e = curva([(x0 - .235, -.030), (x0 - .215, .030), (x0 - .13, .040), (x0, 0), (x0 + .13, -.040), (x0 + .215, -.030), (x0 + .235, .030)], False, 8)
        sagomato([[(px, s * (py + .255)) for px, py in b] for b in margine([*striscia(e, .038), cerchio(x0 - .222, -.022, .023, n=16)[:-1], cerchio(x0 + .222, .022, .023, n=16)[:-1], spostata(rett(.012, .072, .002), x0, 0)], 0, .001, unione=True)], .0008, ner, z, .0001)
    pannello([(.98, -.075), (1.46, -.135), (1.46, .135), (.98, .075)], pittura("nero", .1, lucido=.7), .022, z, smusso=.006)
    cre = pittura("panna", .05)
    piatta("Sinfonia", GREAT, .150, .050, z, 1.42, .42, cre, grasso=.010)
    piatta("cucina salentina", PLAYFAIR, .150, -.205, z, .94, .095, cre)


@insegna("lecce_tendazioni")
def f():
    """Caffetteria: il nome al neon rosso, e la riga di sotto che finisce con la coda del diavolo."""
    strada((3.2, 1.3), sole=.30, cielo=.35, esposizione=-.1, alone=.60, notte=True)
    z = pannello(ovale(1.45, .56, esp=.55), liscio((.016, .012, .014), .12, .8, .2), .040, .010, orlo=metallo("cromo", .1, .1, .2), largo=.016, alto=.010)
    ros = (1, .035, .030)
    scritta_neon("Tentazioni", PACIFICO, .03, .120, z + .050, 2.05, ros, .0105)
    coda = curva([(-1.02, -.215), (-.40, -.175), (.30, -.215), (.90, -.235), (1.16, -.130), (1.19, .060), (1.10, .200)], False, 12)
    neon([coda], ros, z + .050, .0085)
    neon([[(1.10, .335), (1.035, .205), (1.10, .225), (1.175, .215), (1.10, .335)]], ros, z + .050, .0085)
    neon([curva([(-1.00, .305), (-1.045, .365), (-1.030, .435)], False, 6), curva([(-.80, .335), (-.775, .395), (-.800, .455)], False, 6)], (1, .50, .06), z + .050, .0075)
    piatta("caffè · cornetti · pasticciotti", COMFORTAA, -.02, -.375, z, 1.62, .110, luce("giallo", 1.1))


@insegna("lecce_dell_anfideatro")
def f():
    """Caffè: l'anfiteatro visto dall'alto, coi gradoni di pietra attorno all'arena."""
    strada((3.2, 1.3))
    pie = [vero("sandstone_cracks", 1.4, 40 * k, tinge=tuple(q * v for v in (.66, .54, .38)), forza=.6, luce=1.2) for k, q in enumerate((1., .88, .76, .66))]
    e = lambda a, b: ovale(a, b, 140)
    for k, (a, b, d) in enumerate(((1.47, .580, .120), (1.375, .505, .092), (1.28, .430, .064), (1.185, .355, .036))):
        sagomato([e(a, b), e(a - .098, b - .078)[::-1]], d, pie[k], .010, .008)
    sagomato([e(1.10, .30)], .012, pittura("sabbia", .15, lucido=0, sporco=.5), .010, .001)
    omb = pittura("marrone", .1, lucido=0)
    for g in range(15, 360, 30):                                       # le scalette fra gli spicchi
        t = math.radians(g)
        for a, b, d in ((1.42, .541, .1302), (1.325, .466, .1022), (1.23, .391, .0742), (1.14, .316, .0462)):
            dx, dy = 1.42 * math.cos(t), .54 * math.sin(t)
            scatola(.066, .026, .0008, omb, a * math.cos(t), b * math.sin(t), d, 0, math.degrees(math.atan2(dy, dx * .38)))
    piatta("Dell'Anfiteatro", YESEVA, 0, .045, .0226, 1.76, .255, pittura("bordeaux", .08))
    piatta("caffè · cornetti · pasticciotti", YESEVA, 0, -.160, .0226, 1.20, .085, pittura("cacao", 0))


@insegna("lecce_al_venduno")
def f():
    """Trattoria: la cartella della tombola, col ventuno già coperto dal gettone rosso."""
    strada((3.2, 1.3))
    ver = pittura("petrolio", .15, lucido=.1)
    z = pannello(rett(2.90, 1.10, .045), pittura("panna", .15, lucido=.1, sporco=.45), .018, .010, filo=ver, dentro=.022, spesso=.012)
    p, righe = 2.78 / 9, ((.395, {0: 4, 1: 13, 3: 37, 5: 58, 7: 71}), (-.395, {0: 7, 2: 21, 4: 45, 6: 66, 8: 89}))
    for y, numeri in righe:
        for i in range(9):
            x = (i - 4) * p
            if i in numeri:
                piatta(str(numeri[i]), ALFA, x, y, z, .24, .165, ver)
            else:
                pannello(rett(p - .024, .225, .012), pittura("menta", .15, lucido=.1), .0006, z - .0002, x=x, y=y, smusso=.0001)
            if i:
                scatola(.008, .250, .0006, ver, x - p / 2, y, z, 0)
    for y in (.265, -.265):
        scatola(2.78, .008, .0006, ver, 0, y, z, 0)
    x = -2 * p
    tornito([(0, .018), (.105, .018), (.128, .014), (.134, .006), (.134, 0)], plastica("rosso", .2, .7), x, -.395, z, "Z", 60)
    piatta("21", ALFA, x, -.395, z + .0186, .20, .135, pittura("panna", 0))
    piatta("AL VENTUNO", ALFA, 0, .060, z, 2.34, .290, pittura("rosso", .12, lucido=.1))
    piatta("cucina salentina", ALFA, 0, -.180, z, 1.12, .100, ver)


@insegna("corigliano_pagina_strappata")
def f():
    """Libreria: la pagina di un romanzo strappata a mano, col titolo rimasto e il testo che si interrompe."""
    strada((3.2, 1.25))
    r = random.Random(17)
    strappo = [(1.12 + .10 * math.sin(3.1 * t + .5) + .22 * (1 - t) + r.uniform(-.022, .022), .54 - 1.08 * t) for t in (i / 34 for i in range(35))]
    carta, ner = liscio((.74, .68, .55), .85, 0, .45), pittura("nero", .15, lucido=0)
    pannello([(-1.42, -.555), *[(x + .050 + r.uniform(-.010, .012), y) for x, y in strappo[::-1]], (-1.42, .54)], liscio((.82, .80, .74), .95, 0, .1), .012, .010, smusso=.003)
    z = pannello([(-1.42, -.555), *strappo[::-1], (-1.42, .54)], carta, .005, .021, smusso=.001)
    lim = [(-1.42, -.55), *[(x - .018, y) for x, y in strappo[::-1]], (-1.42, .53)]
    righe = []
    for y in (.470, .425, -.330, -.375, -.420, -.465, -.510):
        x = -1.27 + (.10 if y in (.470, -.330) else 0)
        while x < 1.5:
            w = r.uniform(.05, .17)
            righe.append(spostata(rett(w, .014, .003), x + w / 2, y))
            x += w + .028
    for k in range(0, len(righe), 12):
        sagomato(dentro(righe[k:k + 12], lim), .0006, pittura("ardesia", .25, lucido=0), z, .0001)
    piatta("Pagina", PLAYFAIR, -1.27, .235, z, None, .255, ner, ancora="s")
    piatta("Strappata", PLAYFAIR, -.38, .010, z + .0002, 1.42, .275, pittura("carminio", .1, lucido=0), ancora="s")
    piatta("libri · eventi", PLAYFAIR, -1.27, -.205, z, None, .100, ner, ancora="s")


@insegna("corigliano_dell_archetto")
def f():
    """Caffè sotto l'arco: la fascia di lamiera celeste curvata come un archetto, e sotto la tavoletta appesa."""
    strada((3.2, 1.3))
    c, dy = corona("", 1.95), .165
    cel, pan = pittura("celeste", .28, lucido=.4), pittura("panna", .15, lucido=.3)
    fascia = [(p[0], p[1] + dy) for p in (c(*q) for q in fitto(rett(2.84, .44, .004), .03))]
    z = pannello(fascia, cel, .034, .012, orlo=pan, largo=.024, alto=.012)
    for s in (-1, 1):
        g = -math.degrees(s * 1.42 / 1.95)
        x, y = c(s * 1.42, 0)
        scatola(.075, .52, .070, pan, x, y + dy, .010, .008, g)
    piatta("Dell'Archetto", PLAYBALL, 0, dy + .005, z, 2.20, .345, pittura("blu", .1), piega=c)
    z = pannello(rett(1.92, .185, .092), pittura("blu", .25, lucido=.3), .020, .012, y=-.425, filo=pan, dentro=.014, spesso=.006)
    piatta("caffè in ghiaccio · latte di mandorla", PLAYBALL, 0, -.425, z, 1.70, .115, pan)
    for x in (-.62, .62):
        catena((x, c(x, -.215)[1] + dy, .030), (x, -.345, .026), metallo("ottone"), .040, .005)


@insegna("lecce_fornelli_tranquillo")
def f():
    """Trattoria: il frontale d'acciaio della cucina, con le manopole al minimo e la fila di fiammelle azzurre in cima."""
    strada((3.2, 1.3), alone=.22)
    acc = metallo("alluminio", .32, .2, .35)
    z = pannello(rett(2.90, .92, .05), acc, .060, .010, y=-.080, smusso=.016)
    scatola(2.70, .050, .040, pittura("nero", .2), 0, .395, .016, .008)
    r = random.Random(2)
    ff = [(-1.28 + .0985 * i, .415, .125 + r.uniform(-.018, .018)) for i in range(27)]
    LUCI.append(sagomato([goccia(x, y, h, .058, 90) for x, y, h in ff], .004, acceso((.030, .16, .95), 1.7), .034, .0008))
    LUCI.append(sagomato([goccia(x, y + .006, h * .55, .028, 90) for x, y, h in ff], .003, acceso((.45, .78, 1.), 1.8), .0395, .0006))
    ner = pittura("nero", .08, lucido=.3)
    piatta("FORNELLO", RIGHTEOUS, 0, .205, z, 1.62, .205, ner, spazio=.04)
    piatta("TRANQUILLO", RIGHTEOUS, 0, -.055, z, 1.98, .215, pittura("blu", .05), spazio=.04)
    for x in (-1.20, -.88, .88, 1.20):
        sagomato([poligono(40, .108)], .004, plastica("panna", .3), z, .001, x, -.350)
        for g in range(-130, 131, 26):
            scatola(.004, .020, .0006, ner, x + .096 * math.sin(math.radians(g)), -.350 + .096 * math.cos(math.radians(g)), z + .0042, 0, -g)
        tornito([(.074, .004), (.072, .030), (.064, .036), (0, .037)], plastica("nero", .3, .5), x, -.350, z, "Z", 40)
        scatola(.018, .066, .004, plastica("rosso", .3), x - .038 * math.sin(math.radians(118)), -.350 + .038 * math.cos(math.radians(118)), z + .0372, .001, 118)
    piatta("cucina salentina", RIGHTEOUS, 0, -.345, z, 1.10, .115, ner)


@insegna("casarano_la_cornice_storta")
def f():
    """Corniciaio: una cornice dorata vuota appesa storta davvero, col nome dentro che resta dritto."""
    strada((3.2, 1.4))
    g, w, h = -5.5, 2.36, .66
    scatola(w + .06, h + .06, .012, pittura("panna", .1, lucido=0, sporco=.4), 0, -.030, .012, .001, g)
    prof = [(a * 1.7, d * 1.35) for a, d in GOLA]
    for a, b, sez, m in ((w, h, prof, metallo("oro", .34, .15, .55)), (w - .002, h - .002, [(-.024, 0), (-.022, .014), (.004, .018)], pittura("carminio", .2))):
        o = cornice(a, b, sez, m, 0, -.030, .022)
        o.rotation_euler = (0, 0, math.radians(g))
    fer = metallo("ferro")
    borchia(.0, .625, .020, .020, metallo("ottone"))
    for s in (-1, 1):
        tubo([(0, .622, .018), (s * .50 * math.cos(math.radians(g)) - .40 * math.sin(math.radians(g)), .40 * math.cos(math.radians(g)) + s * .50 * math.sin(math.radians(g)) - .030, .018)], .0045, fer, morbido=False)
    piatta("La Cornice Storta", DMSERIF, 0, .025, .0250, 1.98, .285, pittura("bosco", .08))
    piatta("cornici · stampe", DMSERIF, 0, -.215, .0250, .92, .105, pittura("carminio", .08))


@insegna("tuglie_l_urtima")
def f():
    """Tabacchi: la bustina di fiammiferi aperta, tutti strappati tranne uno, l'ultimo."""
    strada((3.2, 1.25))
    r = random.Random(9)
    car, leg = pittura("bosco", .25, lucido=.3), liscio((.62, .44, .24), .8, 0, .2)
    z = pannello(rett(2.86, 1.08, .025), car, .014, .010, filo=pittura("ocra", .1), dentro=.030, spesso=.010)
    p = .1200
    for i in range(23):
        x, h = (i - 11) * p, r.uniform(.035, .110)
        su = [(x - .046 + .092 * k / 5, -.330 + h + r.uniform(-.014, .014)) for k in range(6)]
        if i != 19:
            sagomato([[(x - .046, -.40), (x + .046, -.40), *su[::-1]]], .012, leg, z, .002)
    x = 8 * p
    scatola(.092, .72, .013, leg, x, -.040, z, .002)
    sagomato([[(x + .066 * math.cos(t), .345 + .095 * math.sin(t)) for t in (2 * math.pi * k / 40 for k in range(40))]], .036, pittura("rosso", .15, lucido=.1), z - .002, .017)
    zb = pannello(rett(2.90, .210, .012), car, .012, z + .012, y=-.450, smusso=.005)
    for s in (-1, 1):
        tubo([(s * 1.18 - .09, -.450, zb - .004), (s * 1.18 - .08, -.450, zb + .005), (s * 1.18 + .08, -.450, zb + .005), (s * 1.18 + .09, -.450, zb - .004)], .006, metallo("acciaio"), morbido=False)
    piatta("L'Urtima", PLAYBALL, -.42, .150, z, 1.56, .47, pittura("crema", .08), grasso=.006)
    piatta("sali e tabacchi", PLAYBALL, 0, -.450, zb, 1.12, .125, pittura("ocra", .05), grasso=.002)


@insegna("tuglie_tutto_zappa")
def f():
    """Agraria: la zappa appesa per lungo, e la tela del sacco allacciata al manico."""
    strada((3.2, 1.3))
    man, fer = vero("rough_wood", .8, 90, tinge=(.50, .33, .16), forza=.5, luce=1.3), metallo("ferro", .5, .3, .7)
    tubo([(-1.46, .475, .045), (-.50, .485, .045), (.50, .478, .045), (1.44, .490, .045)], .027, man)
    lama = [(1.265, .500), (1.385, .500), (1.400, .330), (1.440, .235), (1.485, -.120), (1.165, -.120), (1.210, .235), (1.250, .330)]
    sagomato([lama], .014, fer, .052, .004)
    sagomato([[(1.1695, -.085), (1.165, -.120), (1.485, -.120), (1.4805, -.085)]], .0008, metallo("acciaio"), .0662, .0002)
    tornito([(.046, -.075), (.050, 0), (.046, .075)], fer, 1.325, .485, .045).rotation_euler = (0, 0, math.radians(90))
    juta = vero("rough_linen", .30, tinge=(.50, .35, .18), forza=.75, luce=1.1, sporco=.4)
    tela = [(x, .345 + .012 * math.sin(9 * x)) for x in (-1.40 + 2.42 * i / 50 for i in range(51))] + [(1.015, -.10), (1.025, -.530)] + [(x, -.530 + .010 * math.sin(7 * x)) for x in (1.00 - 2.40 * i / 50 for i in range(51))] + [(-1.412, -.10)]
    z = pannello(tela, juta, .012, .020, smusso=.005)
    spa = vero("rough_linen", .06, tinge=(.68, .56, .36), forza=.7, luce=1.3)
    cuciti([(-1.36, -.495), (.99, -.495)], spa, z, .050, .0045)
    for i in range(9):
        x = -1.32 + .278 * i
        sagomato([poligono(20, .026), poligono(20, .013)[::-1]], .004, fer, z, .001, x, .285)
        tubo([(x, .285, z + .004), (x - .012, .40, .080), (x + .004, .515, .062), (x + .03, .53, .030)], .0085, spa)
        tubo([(x, .285, z + .004), (x + .055, .40, .080), (x + .075, .515, .062), (x + .06, .53, .030)], .0085, spa)
    piatta("TUTTO ZAPPA", STAAT, -.170, .035, z, 2.10, .330, sbiadito((.030, .115, .035), (.36, .24, .12), .20))
    piatta("sementi · attrezzi · mangimi", STAAT, -.170, -.305, z, 1.72, .125, sbiadito((.030, .115, .035), (.36, .24, .12), .12))


@insegna("tuglie_lunatica")
def f():
    """Parrucchiera: le fasi della luna tagliate nella lamiera blu, con la luce dietro."""
    strada((3.2, 1.1), alone=.14)
    z = pannello(rett(2.90, .98, .49), pittura("notte", .15, lucido=.3), .040, .010, smusso=.006)
    r, pal = .118, luce((.92, .84, .62), 1.15)
    def fase(q):
        """q da -1 (nuova, cresce) a 0 (piena) a 1: il pezzo illuminato."""
        s, k = (1 if q <= 0 else -1), 1 - 2 * abs(q)
        lato = [(s * r * math.cos(t), r * math.sin(t)) for t in (-math.pi / 2 + math.pi * i / 30 for i in range(31))]
        return lato + [(-s * k * r * math.cos(t), r * math.sin(t)) for t in (math.pi / 2 - math.pi * i / 30 for i in range(1, 30))]
    for i in range(9):
        x, q = (i - 4) * .272, (i - 4) / 4.6
        sagomato([poligono(48, r)], .0006, pittura((.035, .050, .105), 0, lucido=0), z, .0001, x, .255)
        LUCI.append(sagomato([fase(q)], .001, pal, z + .0006, .0001, x, .255))
    piatta("LUNATICA", ITALIANA, 0, -.075, z, 1.96, .270, pittura("panna", .05), grasso=.007, spazio=.10)
    piatta("taglio · piega", ITALIANA, 0, -.335, z, .92, .110, pittura("celeste", .05), grasso=.003, spazio=.06)


@insegna("corigliano_miriami")
def f():
    """Estetica: la facciata di un albergo di Miami, rosa e turchese a gradini, col fenicottero e il nome al neon."""
    strada((3.2, 1.3), sole=.62, cielo=.70, alone=.42)
    ros, tur, pan = pittura("rosa", .15, lucido=.2), pittura("acqua", .2, lucido=.3), pittura("panna", .15)
    for k, (w, h, m) in enumerate(((2.92, .62, pan), (2.86, .56, ros), (2.52, .90, pan), (2.46, .84, ros), (2.10, 1.14, pan), (2.04, 1.08, pittura("notte", .12, lucido=.5)))):
        z = pannello(rett(w, h, .06), m, .014, .010 + .009 * k, smusso=.004)
    for y in (-.13, 0, .13):
        for s in (-1, 1):
            scatola(.150, .045, .014, tur, s * 1.345, y, .032, .006)
    fuc = (1, .05, .40)
    neon_figura("flamingo", -.70, .06, z + .035, .46, fuc, .0080, sotto=.05)
    scritta_neon("Miriamì", DAFOE, .23, .100, z + .045, 1.34, fuc, .0105)
    neon([[(-.40, -.210), (.92, -.210)], [(-.28, -.250), (.80, -.250)]], (.10, .85, .85), z + .035, .0065)
    piatta("bellezza · benessere", LIMELIGHT, .06, -.400, z, 1.34, .110, pittura("cipria", .05))


@insegna("tuglie_tuie_e_cipressi")
def f():
    """Ristorante: la siepe di tuie e cipressi ritagliata nella lamiera, che spunta dietro la tavola col nome."""
    strada((3.2, 1.35))
    r = random.Random(12)
    def albero(x, h, w, tondo):
        n = 26
        f_ = (lambda t: math.sin(math.pi * min(1, t * .62 + .30)) ** .9 * (1 - t ** 3.2)) if tondo else (lambda t: math.sin(math.pi * min(1, t * .74 + .16)) ** 1.1 * (1 - t ** 5))
        lato = [(w / 2 * max(.02, f_(k / n)) * (1 + r.uniform(-.09, .09)), -.10 + (h + .10) * k / n) for k in range(n + 1)]
        return [(x + a, b) for a, b in lato] + [(x - a, b) for a, b in lato[::-1]]
    for k, (n, c, z0, h0, h1) in enumerate(((13, "bosco", .010, .47, .62), (12, "verde", .024, .26, .46))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.62 / (n - 1)
            cip = (i + k) % 3 != 1
            pannello(albero(x, r.uniform(h0, h1) * (1 if cip else .72), .185 if cip else .300, not cip), pittura(c, .25, lucido=.2), .008, z0 + .003 * (i % 2), smusso=.001)
    z = pannello(rett(2.92, .58, .012), pittura("panna", .38, legno=True), .034, .044, y=-.255, smusso=.006)
    ver = pittura("bosco", .08)
    piatta("Tuie e Cipressi", BERK, 0, -.180, z, 2.30, .320, ver)
    piatta("ciceri e tria · orecchiette", BERK, 0, -.430, z, 1.46, .110, pittura("bordeaux", .05))


@insegna("soleto_schin")
def f():
    """Estetica: il tubetto della crema coricato, col tappo e la chiusura a pressa."""
    strada((3.2, 1.2))
    ros, bia, tur = pittura("cipria", .06, lucido=.7, ruvido=.25), plastica("panna", .22, .6), pittura("petrolio", .05, lucido=.4)
    a = curva([(-1.31, -.505), (-.60, -.470), (.20, -.430), (.86, -.395)], False, 8) + curva([(1.00, -.30), (1.04, 0), (1.00, .30)], False, 8) + curva([(.86, .395), (.20, .430), (-.60, .470), (-1.31, .505)], False, 8)
    z = pannello(a, ros, .070, .012, smusso=.030)
    pannello(rett(.155, 1.03, .012), ros, .022, .024, x=-1.375, smusso=.005)
    for i in range(5):
        scatola(.010, 1.00, .008, ros, -1.428 + .026 * i, 0, .045, .003)
    pannello(rett(.10, .46, .02), ros, .060, .014, x=1.045, smusso=.010)
    zt = pannello(rett(.385, .72, .045), bia, .080, .012, x=1.275, smusso=.022)
    for i in range(15):
        scatola(.330, .018, .010, bia, 1.275, -.294 + .042 * i, zt - .003, .005)
    sagomato(striscia([(-1.16 + 1.96 * i / 20, .372 - .030 * i / 20) for i in range(21)], .040), .0006, pittura("panna", 0, lucido=.6), z, .0001)
    piatta("SCHIN", COMFORTAA, -.19, .080, z, 1.72, .380, tur, spazio=.05)
    piatta("bellezza · benessere", COMFORTAA, -.19, -.245, z, 1.36, .120, pittura("mattone", .03))


@insegna("sanfoca_birleghe")
def f():
    """Pub: la cassa di plastica gialla delle birre, coi colli delle bottiglie che spuntano."""
    strada((3.2, 1.3))
    gia, amb, tappi = plastica("giallo", .35, .4, .35), plastica((.16, .055, .012), .12, .9), [metallo("oro", .3, 0, .2), pittura("rosso", .15, lucido=.5), pittura("bosco", .15, lucido=.5)]
    r = random.Random(4)
    for i in range(13):
        x = (i - 6) * .212
        collo = [(-.078, .10), (.078, .10), (.074, .30), (.034, .40), (.032, .505), (-.032, .505), (-.034, .40), (-.074, .30)]
        sagomato([spostata(curva(collo, True, 4), x, 0)], .060, amb, .016, .022)
        sagomato([[(x + (.041 + .005 * (k % 2)) * math.cos(math.pi * k / 11), .500 + (.052) * math.sin(math.pi * k / 11)) for k in range(12)]], .070, tappi[r.randrange(3)], .012, .010)
        scatola(.012, .10, .001, plastica((.52, .26, .08), .1, .9), x - .040, .285, .0765, 0, -4)
    corpo_, manico = rett(2.90, .84, .040), spostata(rett(.62, .105, .050), 0, .270)
    lati = [spostata(rett(.38, .105, .050), s * 1.05, .270) for s in (-1, 1)]
    sagomato([spostata(corpo_, 0, 0)] + [b[::-1] for b in (manico, *lati)], .100, gia, .012, .010, 0, -.140)
    scatola(2.70, .20, .004, plastica((.30, .15, .02), .5, .1), 0, .130, .012, 0)
    for y in (-.545, .020):
        scatola(2.92, .034, .118, gia, 0, y, .010, .010)
    for x in (-1.40, 1.40):
        scatola(.060, .56, .116, gia, x, -.262, .010, .010)
    ros = plastica("carminio", .35, .4)
    scritta("BIRRETTE", TITAN, 0, -.205, .110, 2.28, .310, ros, d=.012, smusso=.004)
    piatta("birre · panini", TITAN, 0, -.445, .1124, 1.10, .110, ros)


@insegna("corsano_hi_tach")
def f():
    """Elettronica: la scheda verde con le piste di rame, e il nome stampato sul chip."""
    strada((3.2, 1.08))
    r = random.Random(6)
    z = pannello(rett(2.88, .96, .02), liscio((.012, .085, .040), .25, .6, .15), .024, .010)
    chi, sta, pin = liscio((.030, .160, .075), .3, .5, 0), metallo("oro", .25, .05, .2), metallo("acciaio", .25, .1, .2)
    n, piste, fori = 17, [], []
    for s in (-1, 1):
        for i in range(n):
            x0, k = (i - 8) * .106, (i - 8) / 8
            y1, x1 = .335 + .020 * (i % 3), x0 + k * .46
            if abs(x0 - x1) < .02:
                l = [(x0, .24), (x0, .46)]
            else:
                l = [(x0, .24), (x0, y1), (x0 + math.copysign(min(abs(x1 - x0), .46 - y1), k), y1 + min(abs(x1 - x0), .46 - y1) - .0)]
            piste += [(p, s * q, w, s * t) for (p, q), (w, t) in zip(l, l[1:])]
            fori.append((l[-1][0], s * min(l[-1][1], .435)))
        for i in range(5):
            y = (i - 2) * .096
            piste += [(s * .97, y, s * (1.10 + .03 * i), y), (s * (1.10 + .03 * i), y, s * (1.10 + .03 * i + .08), y + .05 * (1 if y >= 0 else -1)), (s * (1.18 + .03 * i), y + .05 * (1 if y >= 0 else -1), s * 1.40, y + .05 * (1 if y >= 0 else -1))]
    for a, b, c, d in piste:
        l_ = math.dist((a, b), (c, d))
        scatola(l_ + .010, .0105, .0006, chi, (a + c) / 2, (b + d) / 2, z, 0, math.degrees(math.atan2(d - b, c - a)))
    sagomato([q for x, y in fori for q in (spostata(poligono(16, .017), x, y), spostata(poligono(12, .007), x, y)[::-1])], .0010, sta, z + .0006, .0002)
    for x, y, w, h, m in ((-1.28, .36, .16, .085, plastica("sabbia", .4)), (1.28, .36, .16, .085, plastica("nero", .4)), (-1.28, -.37, .10, .10, metallo("alluminio")), (1.26, -.37, .18, .075, plastica("nero", .4))):
        scatola(w + .05, h * .7, .010, pin, x, y, z, .002)
        scatola(w, h, .030, m, x, y, z, .006)
    for s in (-1, 1):
        for i in range(n):
            scatola(.050, .085, .016, pin, (i - 8) * .106, s * .275, z, .004)
        for i in range(5):
            scatola(.085, .050, .016, pin, s * .940, (i - 2) * .096, z, .004)
    zc = pannello(smussata(1.86, .56, .018), liscio((.022, .023, .026), .45, .3, .2), .050, z + .004, smusso=.010)
    sagomato([poligono(24, .024)], .0006, liscio((.05, .052, .056), .6, .1), zc, .0001, -.86, -.215)
    las = pittura((.62, .64, .64), 0, lucido=0)
    piatta("HI TECH", AUDIO, 0, .050, zc, 1.46, .245, las)
    piatta("elettronica · casa", MONT, 0, -.175, zc, 1.00, .100, las, peso=600)


@insegna("ugento_l_arte_del_mangiare_al_catte")
def f():
    """Ristorante accanto al duomo: il rosone di pietra coi vetri accesi, che spunta dalla fascia col nome."""
    strada((3.2, 1.5), alone=.10)
    pie, cy, r = vero("sandstone_cracks", 1.5, tinge=(.70, .59, .42), forza=.55, luce=1.25), .235, .445
    a = fusa(spostata(rett(2.92, .80, .01), 0, -.150), spostata(poligono(80, r), 0, cy), tondo=.010)
    petali = []
    for k in range(12):
        g = math.radians(30 * k)
        p = [(.135, -.016), (.300, -.055), (.340, -.030), (.352, 0), (.340, .030), (.300, .055), (.135, .016)]
        petali.append([(x * math.cos(g) - y * math.sin(g), cy + x * math.sin(g) + y * math.cos(g)) for x, y in curva(p, True, 5)])
    tondini = [spostata(poligono(16, .023), .385 * math.cos(math.radians(30 * k + 15)), cy + .385 * math.sin(math.radians(30 * k + 15))) for k in range(12)]
    for k, c in enumerate(((.05, .13, .62), (.62, .035, .035), (.75, .43, .05))):
        LUCI.append(sagomato([margine([p], .008, .001)[0] for p in petali[k::3]] + ([spostata(poligono(24, .085), 0, cy)] if k == 2 else [margine([p], .006, .001)[0] for p in tondini[k::2]]), .004, luce(c, 1.5), .022, .0005))
    z = pannello(a, pie, .012, .008)
    sagomato([a] + [b[::-1] for b in petali + tondini] + [spostata(poligono(24, .072), 0, cy)[::-1]], .040, pie, .028, .006)
    z = .0686
    for q, d in ((r - .004, r - .030), (.118, .100)):
        sagomato([spostata(poligono(80, q), 0, cy), spostata(poligono(80, d), 0, cy)[::-1]], .012, pie, z - .002, .004)
    bru = pittura("cacao", .1, lucido=0)
    piatta("L'arte del", META, -.965, .090, z, .86, .165, bru)
    piatta("mangiare...", META, .965, .075, z, .86, .165, bru)
    piatta("IN CATTEDRALE", META, 0, -.310, z, 2.44, .195, pittura("bordeaux", .08, lucido=0), grasso=.003)
    piatta("cucina salentina", META, 0, -.482, z, 1.06, .088, bru)


@insegna("portocesareo_la_formaggina")
def f():
    """Formaggi: lo spicchio di formaggino nella stagnola, con l'etichetta azzurra e la linguetta rossa per aprirlo."""
    strada((3.2, 1.3))
    sta, blu, pan = metallo("alluminio", .22, .1, .3), pittura("azzurro", .08, lucido=.4), pittura("panna", .05, lucido=.3)
    arco_ = lambda q: [(1.30 - q + .14 * (1 - (y / (.575 - q)) ** 2), y) for y in ((.575 - q) * (-1 + 2 * i / 24) for i in range(25))]
    sp = lambda q: max(margine([[(-1.49 + 2.9 * q, -.045 + .3 * q)] + arco_(q) + [(-1.49 + 2.9 * q, .045 - .3 * q)]], 0, .012), key=len)
    z = pannello(sp(0), sta, .075, .010, smusso=.026)
    r = random.Random(3)
    for i in range(26):                                                # le pieghe della stagnola lungo i bordi
        x = -1.20 + .098 * i
        for s in (-1, 1):
            y = s * (.045 + (x + 1.49) * .190)
            tubo([(x, y - s * .010, z - .010), (x + r.uniform(.01, .03), y - s * .075, z - .001)], .0035, sta, morbido=False)
    z = pannello(sp(.075), blu, .0015, z - .0005, filo=pan, dentro=.016, spesso=.010, smusso=.0004)
    f_ = lambda x, y: (x, y * (.50 + .62 * (x + 1.0) / 2.05))
    piatta("LA FORMAGGINA", LILITA, .36, .040, z, 1.80, .40, pan, piega=f_)
    piatta("pecorino · ricotta forte", LILITA, .67, -.272, z, 1.10, .098, pittura("giallo", .05), gradi=-9.5)
    sagomato([[(1.395, -.050), (1.485, -.062), (1.485, .062), (1.395, .050)]], .004, plastica("rosso", .3), z + .002, .001)


@insegna("tricase_original_marinai")
def f():
    """Abbigliamento, una catena: il berretto del marinaio di profilo, col nome in oro sul nastro nero."""
    strada((3.2, 1.3))
    bia, ner, oro = vero("rough_linen", .30, tinge=(.62, .60, .54), forza=.8, luce=1.45, sporco=.3), stoffa("notte", .14), metallo("oro", .28, .05, .2)
    su = curva([(-1.24, .02), (-1.37, .13), (-1.455, .285), (-1.33, .395), (-.80, .500), (0, .560), (.80, .500), (1.33, .395), (1.455, .285), (1.37, .13), (1.24, .02)], False, 8)
    zs = pannello(su, bia, .080, .010, smusso=.034)
    cuciti(curva([(-1.30, .285), (-.80, .385), (0, .435), (.80, .385), (1.30, .285)], False, 10), plastica("tortora", .7, 0), zs, .034, .0030)
    for s in (-1, 1):                                                  # le due code del nastro, dietro
        pannello([(-.055, .26), (.055, .26), (.060, -.26), (0, -.20), (-.060, -.26)], ner, .006, .012 + .004 * s, x=1.335 + .055 * s, y=-.200, gradi=6 + 9 * s, smusso=.001)
    fascia = [(-1.27, .045), (1.27, .045)] + curva([(1.255, -.20), (1.215, -.400)], False, 6) + curva([(.70, -.445), (0, -.460), (-.70, -.445), (-1.215, -.400)], False, 8) + [(-1.255, -.20)]
    z = pannello(fascia, ner, .070, .016, smusso=.012)
    piatta("ORIGINAL MARINAI", CINZEL, 0, -.130, z, 2.32, .215, oro, peso=800)
    piatta("moda donna · uomo", CINZEL, 0, -.335, z, 1.20, .090, oro, peso=700)


costruisci_tutte()
