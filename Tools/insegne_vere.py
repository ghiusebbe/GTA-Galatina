"""Le insegne costruite come vere: una funzione per insegna, coi pezzi di Tools/insegne_officina.py.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Ognuna è fatta come l'avrebbe fatta fare quel negoziante: supporto, sagoma, impaginazione e luce sempre diversi, il nome con l'aria attorno, niente oggetti
incollati sopra. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403


CREMA_, INCHIOSTRO = (.80, .72, .52), (.012, .012, .014)


@insegna("lecce_il_laboradorio_dell_artigian")
def f():
    """Artigianato: multistrato di betulla tagliato al laser, le lettere sono i buchi."""
    strada()
    betulla = vero("oak_veneer_01", 1.8, 90, tinge=(.74, .56, .34), forza=.5, luce=1.35, sporco=.15, fondo=.001)
    scatola(2.70, 1.00, .010, liscio((.030, .020, .016), .8, 0), 0, 0, .012, .001)
    inciso(rett(2.78, 1.08, .10), [("IL LABORATORIO", OSWALD, 0, .215, 1.70, .235, 700), ("DELL'ARTIGIANATO LECCESE", OSWALD, 0, -.100, 2.36, .200, 700), ("idee regalo", OSWALD, 0, -.350, .66, .092, 500)], betulla, liscio((.030, .020, .016), .8, 0), 0, 0, .020, .024, .014)
    for x in (-1.31, 1.31):
        for y in (-.46, .46):
            borchia(x, y, .044, .012, metallo("acciaio"))


@insegna("lecce_putea_del_piccolo_artigiano")
def f():
    """Bottega di regali: tabella di legno appesa con due catenelle a un ferro."""
    strada((3.2, 1.4))
    ferro_, blu, crema = metallo("ferro"), vero("blue_painted_planks", 1.9, 0, luce=.55, sporco=.3), dipinto((.82, .74, .55), usura=.12, legno=True, lucido=0, sporco=.1)
    tubo([(-1.42, .60, .06), (1.42, .60, .06)], .014, ferro_, morbido=False)
    for x in (-1.42, 1.42):
        borchia(x, .60, .06, .026, ferro_)
    for x in (-1.05, 1.05):
        tubo([(x, .60, 0), (x, .60, .06)], .010, ferro_, morbido=False)
        catena((x, .59, .06), (x, .385, .06), ferro_)
    sagomato([rett(2.62, .92, .10)], .034, blu, .040, .006, 0, -.09)
    sagomato([rett(2.50, .80, .06), rett(2.482, .782, .055)], .001, crema, .0735, .0002, 0, -.09)
    scritta_piatta("Putea del", SANSITA, 0, .135, .0737, .92, .190, crema)
    scritta_piatta("Piccolo Artigiano", SANSITA, 0, -.125, .0737, 2.06, .245, crema)
    scritta_piatta("idee regalo", SANSITA, 0, -.365, .0737, .70, .095, crema)


@insegna("lecce_giunti_al_puntino")
def f():
    """Libreria: la fascia di legno laccato sopra la vetrina, lettere in foglia d'oro, tre lampade a collo d'oca."""
    strada()
    verde, oro, nero = dipinto((.012, .055, .036), usura=.35, legno=True, lucido=.45), metallo("oro", .30, .1), metallo("ferro")
    z = quadro(2.92, .80, verde, verde, 0, -.16, filo=oro)
    scritta("GIUNTI AL PUNTINO", CINZEL, 0, -.135, z, 2.46, .235, oro, d=.014, peso=800, smusso=.004)
    scritta_piatta("libri  ·  eventi", PLAYFAIR, 0, -.405, z, .84, .075, oro)
    for x in (-1.0, 0, 1.0):
        lampada(x, .42, nero, sporge=.22, verso=-.52, forza=3.)


@insegna("lecce_misbago_lounge_bar")
def f():
    """Lounge bar: lettere scatolate con le lampadine dentro, su due binari."""
    strada(esposizione=-.75, alone=.35)
    rosso, bordo_, nero = dipinto((.34, .012, .012), usura=.35, lucido=.3), dipinto((.60, .50, .34), usura=.4), metallo("ferro")
    for y in (.30, .0):
        scatola(2.90, .030, .035, nero, 0, y, .012, .003)
    scritta("MI SVAGO", ARCHIVO, 0, .15, .046, 2.76, .48, bordo_, d=.075, grasso=.012)
    scritta("MI SVAGO", ARCHIVO, 0, .15, .100, 2.72, .47, rosso, d=.022)
    pieno = margine(lettere(testo="MI SVAGO", font=ARCHIVO, larg=2.72, alt=.47), -.024)
    bulbi([p for p in perle(lettere(testo="MI SVAGO", font=ARCHIVO, larg=2.60, neon=True), .088) if nel_pieno(p[0], p[1], pieno)], .122, .0145, None, 0, .15)
    scatola(1.90, .36, .03, dipinto(INCHIOSTRO, usura=.3), 0, -.36, .012, .004)
    scritta_piatta("LOUNGE BAR", JOSEFINO, 0, -.315, .0425, 1.60, .145, dipinto(CREMA_, usura=.3), spazio=.12)
    scritta_piatta("caffè  ·  aperitivi", JOSEFINO, 0, -.475, .0425, .95, .080, dipinto(CREMA_, usura=.3))


@insegna("tricase_beta")
def f():
    """Scarpe: la freccia luminosa che indica la porta."""
    strada((3.2, 1.1), alone=.04)
    allu, rosso, blu = metallo("alluminio"), dipinto((.46, .010, .012), usura=.35, lucido=.5, sporco=.3), liscio((.010, .030, .20), .3, .3, .1)
    fr = lambda q: [(-1.42 + q, -.26 + q), (.62 + q * .3, -.26 + q), (.62 + q * .3, -.47 + q * 2.1), (1.44 - q * 1.7, 0), (.62 + q * .3, .47 - q * 2.1), (.62 + q * .3, .26 - q), (-1.42 + q, .26 - q)]
    sagomato([fr(0)], .12, rosso, .010, .005)
    LUCI.append(sagomato([fr(.062)], .005, acceso((1, .91, .68), .82), .1265, .001))
    bulbi([(x, y) for x, y, _ in perle([fr(.031) + fr(.031)[:1]], .108)], .128, .0125)
    scritta_piatta("Beta", RACING, -.62, .015, .1325, 1.05, .33, rosso)
    scritta_piatta("scarpe", RACING, .42, .075, .1325, .62, .125, blu)
    scritta_piatta("borse", RACING, .42, -.085, .1325, .50, .125, blu)


@insegna("tricase_supersdudio")
def f():
    """Fotografo: lo striscione è una pellicola, coi fori accesi sopra e sotto e tre fotogrammi."""
    strada((3.2, 1.2), alone=.16)
    nero, luce_ = dipinto((.012, .010, .010), usura=.18, ruvido=.4, lucido=.3, sporco=.2), acceso((1, .95, .86), .95)
    scatola(2.92, .96, .09, nero, 0, 0, .01, .004)
    for k in range(23):
        for s in (-1, 1):
            LUCI.append(sagomato([rett(.066, .070, .016)], .001, luce_, .0995, .0002, (k - 11) * .126, s * .400))
    for x, w, c_ in ((-1.16, .46, (.95, .36, .05)), (.0, 1.76, (1, .95, .86)), (1.16, .46, (.04, .38, .55))):
        LUCI.append(sagomato([rett(w, .58, .02)], .001, acceso(c_, .82), .0995, .0002, x, 0))
    scuro_ = liscio((.014, .012, .012), .4, .2, 0)
    scritta_piatta("super", RIGHTEOUS, -.80, .120, .1008, None, .24, scuro_, ancora="s")
    scritta_piatta("studio", RIGHTEOUS, .80, -.120, .1008, None, .24, scuro_, ancora="d")
    bianco = liscio((.86, .84, .78), .4, .2, 0)
    scritta_piatta("foto", RIGHTEOUS, -1.16, 0, .1008, .34, .13, bianco)
    scritta_piatta("stampe", RIGHTEOUS, 1.16, 0, .1008, .38, .13, bianco)


@insegna("tricase_gorosa")
def f():
    """Pasticceria: sagoma smerlata come il centrino sotto le paste, rosa e panna."""
    strada()
    panna, rosa, cacao = dipinto((.86, .79, .62), usura=.25, lucido=.4, sporco=.25), dipinto((.74, .27, .30), usura=.3, lucido=.5, sporco=.25), dipinto((.075, .018, .010), usura=.15, lucido=.3, sporco=0)

    def smerlo(a, b, n, r_):
        giro_ = [(a * math.copysign(abs(math.cos(t)) ** .62, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .62, math.sin(t))) for t in (2 * math.pi * k / 400 for k in range(401))]
        lungo_ = sum(math.dist(p, q) for p, q in zip(giro_, giro_[1:]))
        return margine([giro_[:-1]] + [cerchio(x, y, r_, n=22)[:-1] for x, y, _ in perle([giro_], lungo_ / n)], 0, .003, unione=True)
    sagomato([max(smerlo(1.34, .48, 44, .064), key=len)], .026, panna, .010, .006)
    sagomato([max(smerlo(1.20, .36, 44, .040), key=len)], .010, rosa, .035, .003)
    for x, y, _ in perle([[(1.325 * math.copysign(abs(math.cos(t)) ** .62, math.cos(t)), .468 * math.copysign(abs(math.sin(t)) ** .62, math.sin(t))) for t in (2 * math.pi * k / 200 for k in range(201))]], .1555):
        sagomato([cerchio(0, 0, .013, n=12)[:-1]], .0006, rosa, .0362, .0001, x, y)
    scritta("Golosa", PACIFICO, 0, .055, .0452, 1.36, .44, cacao, d=.016, smusso=.005)
    scritta_piatta("pasticciotti  ·  dolci salentini", PLAYFAIR, 0, -.270, .0454, 1.42, .080, cacao)


@insegna("tricase_el_pasu")
def f():
    """Ristorante: tavole da cantiere, il nome a pennello con la vernice che manca, due corde."""
    strada()
    r = random.Random(6)
    grigio = vero("brown_planks_03", 2.9, 90, luce=1.25, sporco=.5)
    for k, y in enumerate((.27, .0, -.27)):
        scatola(2.80 + r.uniform(-.09, .07), .255, .034, grigio, r.uniform(-.02, .02), y, .02 + .003 * (k % 2), .004, r.uniform(-.4, .4))
    for x in (-1.12, 1.12):
        for y in (.27, 0, -.27):
            for dy in (-.06, .06):
                borchia(x + r.uniform(-.01, .01), y + dy, .056, .009, metallo("corten"))
    rosso = sbiadito((.30, .022, .014), (.20, .165, .13), .42)
    scritta_piatta("EL PASO", RYE, 0, .085, .0585, 2.05, .47, rosso, grasso=.004)
    scritta_piatta("cucina salentina", RYE, 0, -.268, .0585, 1.60, .135, sbiadito((.30, .022, .014), (.20, .165, .13), .18), grasso=.003)


@insegna("maglie_dell_vecchia_via_di_mezzo")
def f():
    """Tabacchi: la targa smaltata come quelle delle strade e il quadro con la T."""
    strada((3.2, 1.2))
    bianco, blu, vite_ = dipinto((.80, .80, .74), usura=.42, lucido=.8, ruvido=.18, sporco=.3), dipinto((.008, .030, .15), usura=.35, lucido=.8, ruvido=.18, sporco=.2), metallo("corten")
    sagomato([rett(2.10, .84, .05)], .012, blu, .020, .005, .42, 0)
    sagomato([rett(2.03, .77, .03)], .004, bianco, .031, .0018, .42, 0)
    scritta_piatta("DELLA VECCHIA", OSWALD, .42, .205, .0352, 1.36, .175, blu, peso=600)
    scritta_piatta("VIA DI MEZZO", OSWALD, .42, -.035, .0352, 1.72, .245, blu, peso=700)
    scritta_piatta("sali e tabacchi", OSWALD, .42, -.270, .0352, .92, .105, blu, peso=500)
    for x in (-.54, 1.38):
        for y in (-.335, .335):
            borchia(x, y, .035, .012, vite_)
    scatola(.74, .84, .08, blu, -1.06, 0, .012, .006)
    scritta_piatta("T", OSWALD, -1.06, 0, .0925, .46, .56, bianco, peso=700)


@insegna("maglie_mieravigriosa_wines")
def f():
    """Vini: una tavola sola, spaccata dal tempo, col bordo dell'albero; corsivo d'ottone."""
    strada((3.2, 1.3))
    r, ott = random.Random(12), metallo("ottone", .36)
    tavola_ = vero("rough_wood", 1.9, 90, tinge=(.36, .155, .055), forza=.85, luce=.62, sporco=.55, fondo=.020)
    onda = lambda x, k: .012 * math.sin(3.1 * x + k) + .009 * math.sin(7.3 * x + 2 * k) + r.uniform(-.003, .003)
    su, giu = [(-1.36 + 2.72 * k / 46, .50 + onda(-1.36 + 2.72 * k / 46, .7)) for k in range(47)], [(-1.36 + 2.72 * k / 46, -.51 + onda(-1.36 + 2.72 * k / 46, 2.9)) for k in range(47)]
    sagomato([giu + [(1.43, -.33), (1.455, -.05), (1.44, .28)] + su[::-1] + [(-1.43, .30), (-1.45, .02), (-1.435, -.31)]], .055, tavola_, .010, .010)
    scritta("Mieru e Meraviglia", LOBSTER, 0, .070, .064, 2.42, .36, ott, d=.012, stacco=.004)
    scritta("VINI DEL SALENTO", JOSEFINO, 0, -.285, .064, 1.22, .080, ott, d=.006, stacco=.002, spazio=.14)


@insegna("otranto_art_creadive")
def f():
    """Regali: il telone stampato con gli occhielli, tirato con le fascette e già un po' molle."""
    strada()
    n, r = 60, random.Random(5)
    colori = ((.72, .030, .10), (.85, .30, .010), (.85, .62, .020), (.05, .42, .16), (.02, .26, .62), (.22, .05, .42))
    piega_ = lambda x, y: .010 + .006 * math.sin(4.2 * x + 2.6 * y) * (1 - abs(y) / .6) + .010 * math.cos(9 * x) * max(0, y - .2)
    v = [((i / n - .5) * 2.80, (j / 16 - .5) * 1.04 + (-.012 * math.sin(math.pi * ((i / n * 6) % 1)) if j == 16 else 0), piega_((i / n - .5) * 2.80, (j / 16 - .5) * 1.04)) for j in range(17) for i in range(n + 1)]
    maglia("telone", v, [(a, a + 1, a + n + 2, a + n + 1) for j in range(16) for a in range(j * (n + 1), j * (n + 1) + n)], liscio((.84, .84, .82), .42, .25, .3), z=.012)
    for k, c_ in enumerate(colori):                                                             # l'onda di colori in fondo
        y0, y1 = -.505 + .030 * k, -.505 + .030 * (k + 1)
        onda = [(x / 20 - 1.38, .035 * math.sin(2.2 * (x / 20 - 1.38) + .3)) for x in range(56)]
        sagomato([[(a, y0 + b + .035) for a, b in onda] + [(a, y1 + b + .035) for a, b in onda[::-1]]], .0008, liscio(c_, .42, .2, .2), .0295, .0001)
    x = -.96
    for k, l_ in enumerate("ART"):
        scritta_piatta(l_, FREDOKA, -.42 + .40 * k, .265, .0300, None, .30, liscio(colori[k * 2 % 6], .42, .2, .1))
    for k, l_ in enumerate("CREATIVE"):
        scritta_piatta(l_, FREDOKA, (-1.05, -.77, -.485, -.185, .115, .345, .60, .895)[k], -.075, .0300, None, .27, liscio(colori[(k * 2 + 1) % 6], .42, .2, .1))
    scritta_piatta("idee regalo", FREDOKA, 1.0, .27, .0300, .62, .10, liscio((.05, .05, .07), .42))
    for i in range(7):
        for y in (-.49, .49):
            px = (i / 6 - .5) * 2.70
            sagomato([cerchio(0, 0, .022, n=20)[:-1], cerchio(0, 0, .011, n=16)[:-1]], .004, metallo("acciaio"), .030, .001, px, y)
            tubo([(px, y, .034), (px, y + math.copysign(.05, y), .025), (px, y + math.copysign(.085, y), .0)], .0038, liscio((.78, .78, .76), .5), morbido=False)


@insegna("otranto_il_ristorante_agli_angeli_ri")
def f():
    """Ristorante: neon soffiato su un fondo di lamiera nera. L'aureola sta storta."""
    strada(sole=.25, cielo=.30, esposizione=0, alone=.75, notte=True)
    nero, bianco, rosso, oro = dipinto((.014, .014, .017), usura=.3), (1, .62, .34), (1, .012, .02), (1, .42, .05)
    scatola(2.90, 1.06, .05, nero, 0, 0, .02, .008)
    neon(lettere(testo="Agli Angeli", font=PACIFICO, larg=1.66, neon=True), bianco, .115, .0090, -.50, .17)
    neon(lettere(testo="Ribelli", font=PACIFICO, larg=1.18, neon=True), rosso, .115, .0095, .60, -.10)
    c, s_ = math.cos(math.radians(-14)), math.sin(math.radians(-14))
    neon([[(.25 * math.cos(t) * c - .065 * math.sin(t) * s_, .25 * math.cos(t) * s_ + .065 * math.sin(t) * c) for t in (2 * math.pi * k / 40 for k in range(41))]], oro, .115, .0085, .66, .36)
    neon(lettere(testo="cucina salentina", font=COMFORTAA, larg=1.10, neon=True), bianco, .10, .0055, -.55, -.36, sostegni=False)


@insegna("nardo_il_cordile")
def f():
    """Ristorante nel centro storico: ferro battuto sul muro, senza fondo."""
    strada()
    f_ = metallo("ferro")
    for y in (.17, -.37):
        scatola(2.86, .026, .012, f_, 0, y, .040, .002)
    for x in (-1.42, 1.42):
        scatola(.026, .57, .012, f_, x, -.10, .040, .002)
        for y in (-.37, .17):
            tubo([(x, y, 0), (x, y, .05)], .010, f_, morbido=False)
    scritta("IL CORTILE", CINZEL, 0, -.10, .036, 2.56, .36, f_, d=.012, peso=800)
    for s in (-1, 1):
        tubo([(s * 1.40, .18, .046), (s * 1.12, .20, .046), (s * .98, .36, .046), (s * .74, .40, .046)], .009, f_)
        ricciolo(s * .74, .310, .046, .090, 1.5, f_, .009, s, 90)
        tubo([(s * .62, .18, .046), (s * .44, .22, .046), (s * .36, .44, .046), (s * .10, .50, .046), (0, .56, .046)], .009, f_)
        ricciolo(s * .26, .315, .046, .110, 1.6, f_, .009, -s, 90)
    borchia(0, .56, .046, .022, f_)
    for x in (-.56, .56):
        catena((x, -.375, .046), (x, -.435, .046), f_)
    scatola(1.44, .145, .010, dipinto((.030, .028, .026), usura=.3, sporco=.4), 0, -.510, .040, .003)
    scritta_piatta("cucina salentina", CINZEL, 0, -.512, .0505, 1.24, .085, liscio((.74, .66, .48), .6), peso=800)


@insegna("nardo_fai_da_te")
def f():
    """Macelleria: le piastrelle bianche del banco, le lettere rosse avvitate sopra, una piastrella rotta."""
    strada()
    piastra, fuga, rosso = liscio((.80, .79, .74), .10, .9, .35), vero("plastered_wall", 1., 0, luce=.55), dipinto((.40, .008, .008), usura=.3, lucido=.5, sporco=.2)
    scatola(2.90, 1.02, .03, fuga, 0, 0, .012, .003)
    for i in range(17):
        for j in range(6):
            if (i, j) != (15, 0):
                scatola(.164, .163, .010, piastra, (i - 8) * .170, (j - 2.5) * .169, .038 + .0012 * ((i * 7 + j * 5) % 3), .004)
    scritta("FAI DA TE", ANTON, 0, .10, .052, 1.98, .46, rosso, d=.026, stacco=.006, spazio=.06)
    scritta_piatta("CARNE  ·  FORNELLO", ANTON, 0, -.300, .0510, 1.24, .115, rosso, spazio=.08)


@insegna("nardo_il_monsignore")
def f():
    """Cocktail bar: lo stendardo di velluto viola con la frangia d'oro, appeso alla sua asta."""
    strada((3.2, 1.4))
    velluto, oro, ott = vero("rough_linen", .30, 0, tinge=(.17, .010, .12), forza=.92, luce=.30, sporco=.25), vero("rough_linen", .06, 0, tinge=(.80, .52, .14), forza=.92, luce=1.15), metallo("ottone", .24, .2, .3)
    tubo([(-1.40, .52, .07), (1.40, .52, .07)], .017, ott, morbido=False)
    for s in (-1, 1):
        borchia(s * 1.42, .52, .07, .036, ott)
        tubo([(s * 1.22, .52, 0), (s * 1.22, .52, .07)], .012, ott, morbido=False)
    bordo = lambda x: -.40 - .13 * abs(math.cos(math.pi * x / .868))                           # tre code tonde
    n, m = 124, 18
    onda = lambda x, t: .050 + .010 * math.sin(7.5 * x) * t + .006 * math.sin(17 * x + 1) * t
    v = [(x, .53 + (bordo(x) - .53) * j / m, onda(x, j / m)) for j in range(m + 1) for x in (-1.302 + 2.604 * i / n for i in range(n + 1))]
    maglia("stendardo", v, [(a, a + n + 1, a + n + 2, a + 1) for j in range(m) for a in range(j * (n + 1), j * (n + 1) + n)], velluto)
    for k in range(13):
        x = -1.23 + 2.46 * k / 12
        sagomato([[(x - .045, .46), (x + .045, .46), (x + .045, .55), (x - .045, .55)]], .006, velluto, .088, .002)
    r = random.Random(4)
    for k in range(170):                                                                       # la frangia
        x = -1.298 + 2.596 * k / 169
        y = bordo(x)
        tubo([(x, y + .012, onda(x, 1) + .004), (x + r.uniform(-.004, .004), y - .035, onda(x, 1) + .006), (x + r.uniform(-.008, .008), y - .078, onda(x, 1) + .003)], .0052, oro)
    tubo([(x, bordo(x) + .012, onda(x, 1) + .008) for x in (-1.30 + 2.60 * i / 120 for i in range(121))], .0085, oro)
    scritta_piatta("il", GREAT, -.98, .285, .0690, None, .22, oro, grasso=.004)
    scritta_piatta("MONSIGNORE", CINZEL, 0, .055, .0690, 2.20, .235, oro, peso=800)
    scritta_piatta("aperitivi  ·  musica", PLAYFAIR, 0, -.200, .0690, 1.16, .100, oro)


@insegna("nardo_buone_maniere")
def f():
    """Pucce: la lavagna nella cornice di legno, scritta col gesso stamattina."""
    strada()
    ardesia, noce = vero("plastered_wall", 1.4, 0, tinge=(.030, .036, .034), forza=1, luce=.9, sporco=0, ruvido=(.85, .95), fondo=.001), vero("dark_wood", .8, 90, luce=.75, sporco=.2)
    scatola(2.72, 1.02, .015, ardesia, 0, 0, .015, .001)
    for s in (-1, 1):
        scatola(2.84, .065, .036, noce, 0, s * .515, .012, .006)
        scatola(.065, .97, .034, noce, s * 1.39, 0, .012, .006)
    gesso, giallo = sbiadito((.78, .78, .74), (.050, .056, .054), .46, 26), sbiadito((.80, .56, .16), (.050, .056, .054), .46, 26)
    scritta_piatta("Buone Maniere", KAUSHAN, 0, .115, .0304, 2.16, .33, gesso)
    tubo([(-.95, -.105, .031), (-.3, -.125, .031), (.4, -.100, .031), (.98, -.118, .031)], .0050, gesso)
    scritta_piatta("pucce  ·  rustici", CAVEAT, 0, -.285, .0304, 1.30, .170, giallo)


@insegna("nardo_il_cantuccio")
def f():
    """Bar: la tenda da sole a strisce, il nome sul telo e il motto sulla balza."""
    strada((3.2, 1.3), sole=1.2)
    verde, panna, scuro_ = vero("rough_linen", .35, 0, tinge=(.030, .135, .075), forza=.9, luce=.42, sporco=.5), vero("rough_linen", .35, 0, tinge=(.80, .74, .60), forza=.9, luce=1.35, sporco=.4), liscio((.030, .10, .058), .8, 0, 0)
    a, z = tendone(2.90, (verde, panna), .54, -.22, .30, .22, 17)
    o = sagomato([rett(2.02, .44, .04)], .004, panna, 0, .0008)
    o.location, o.rotation_euler = (0, .19, .168), (-a, 0, 0)
    o = scritta_piatta("Il Cantuccio", OLEO, 0, 0, 0, 1.74, .30, verde)
    o.location, o.rotation_euler = (0, .195, .176), (-a, 0, 0)
    sagomato([rett(1.70, .165, .02)], .003, panna, z, .0006, 0, -.325)
    scritta_piatta("colazioni  ·  aperitivi", OLEO, 0, -.325, z + .0032, 1.36, .105, scuro_)


@insegna("copertino_deleone")
def f():
    """Vini: targa ovale di ghisa, fusa con le lettere in rilievo passate d'oro."""
    strada()
    ghisa, oro = dipinto((.055, .010, .014), (.05, .045, .04), usura=.6, ruvido=.5, sporco=.4), dipinto((.52, .33, .09), (.10, .06, .03), usura=.25, ruvido=.35, sporco=.3)
    ov = lambda a, b: [(a * math.cos(t), b * math.sin(t)) for t in (2 * math.pi * k / 140 for k in range(140))]
    sagomato([ov(1.44, .60)], .035, ghisa, .010, .010)
    sagomato([ov(1.40, .56), ov(1.352, .512)], .014, oro, .040, .005)
    fig_ = lettere(figura="lion", larg=.30, alt=None, tondo=.0008)
    sagomato(fig_, .014, oro, .042, .003, 0, .335)
    scritta("DELEONE", ABRIL, 0, .005, .042, 1.90, .275, oro, d=.016, spazio=.03, smusso=.004)
    scritta("vini del Salento", PLAYFAIR, 0, -.290, .042, 1.06, .110, oro, d=.008, smusso=.002)


@insegna("copertino_svista")
def f():
    """Ottico: lastra di plexiglas trasparente su quattro distanziali, scritta adesiva blu."""
    strada((3.2, 1.2))
    acc, blu = metallo("acciaio"), liscio((.010, .045, .26), .3, .3, .05)
    scatola(2.70, .84, .012, plexi(pieno=.22), 0, 0, .050, .002)
    for x in (-1.26, 1.26):
        for y in (-.34, .34):
            tubo([(x, y, 0), (x, y, .05)], .014, acc, morbido=False)
            tornito([(0, .016), (.020, .016), (.023, .012), (.023, 0)], acc, x, y, .062, "Z", 24)
    scritta_piatta("svista", COMFORTAA, 0, .075, .0625, 1.72, None, blu)
    scritta_piatta("occhiali  ·  lenti", POPPINS, 0, -.255, .0625, 1.02, .085, blu, spazio=.10)


@insegna("casarano_pollo_baguette")
def f():
    """Fast food: il cassonetto stampato, rosso e giallo, con le lettere grasse bordate."""
    strada(alone=.03)
    z = cassonetto_(2.90, 1.06, (.95, .55, .03), metallo("alluminio"), d=.12, forza=.62, tubi_=3)
    rosso, bianco, nero = liscio((.55, .008, .008), .3, .3, .2), liscio((.86, .85, .80), .3, .3, .2), liscio((.020, .010, .010), .3, .3, .1)
    sagomato([[(-1.39, -.47), (1.39, -.47), (1.39, -.16), (-1.39, -.275)]], .0008, rosso, z, .0001)
    for t, x, y, l_, a, s_ in (("Pollo", -.66, .250, 1.18, .36, 0), ("Baguette", .42, .015, 1.66, .36, 3)):
        for g, m, k in ((.026, nero, s_), (.014, bianco, s_ + 1), (.0, rosso, s_ + 2)):
            scritta_piatta(t, LILITA, x, y, z + .001 * k, l_, a, m, grasso=g, gradi=4)
    scritta_piatta("hamburger  ·  panini", LILITA, .15, -.360, z + .001, 1.42, .130, bianco)


@insegna("casarano_spolt")
def f():
    """Bar Sport: cinque cubi luminosi, uno per lettera, come negli anni Sessanta."""
    strada((3.2, 1.2), alone=.05)
    allu, blu, rosso = metallo("alluminio"), liscio((.010, .040, .30), .3, .3, .1), liscio((.50, .010, .010), .3, .3, .1)
    for k, l_ in enumerate("SPORT"):
        x, y = (k - 2) * .575, .055 + (.035 if k % 2 else -.0)
        scatola(.535, .60, .13, allu, x, y, .01, .010)
        LUCI.append(sagomato([rett(.500, .565, .05)], .012, acceso((1, .93, .74), .80), .134, .005, x, y))
        scritta_piatta(l_, RACING, x, y, .1465, None, .40, blu if k % 2 else rosso)
    scatola(2.835, .19, .05, blu, 0, -.40, .01, .004)
    scritta_piatta("CAFFÈ  ·  APERITIVI", RACING, 0, -.40, .0605, 1.44, .100, liscio((.82, .80, .72), .3), spazio=.06)


@insegna("casarano_taglia_e_cuci")
def f():
    """Braceria: lastra di corten traforata, dietro la luce calda."""
    strada(alone=.35)
    corten = vero("rusty_metal_04", 2.2, 0, tinge=(.30, .10, .035), forza=.6, luce=.55, sporco=.2, ruvido=(.7, .9), fondo=.003)
    LUCI.append(scatola(2.66, .92, .004, acceso((1, .52, .16), 1.25, 2), 0, 0, .012, 0))
    buchi = [[(px + sx, py + sy) for px, py in a] for t, font, sx, sy, larg, alt, sp in (("TAGLIA E CUCI", ALFA, 0, .085, 2.40, .30, .03), ("bombette  ·  carne alla brace", ALFA, 0, -.265, 1.66, .100, .04)) for a in lettere(testo=t, font=font, larg=larg, alt=alt, spazio=sp, peso=None, tondo=.0008, allarga=0)]
    sagomato([rett(2.82, 1.04, .01)] + buchi, .006, corten, .040, .0008)
    for x in (-1.35, 1.35):
        for y in (-.46, .46):
            bullone(x, y, .046, .014, metallo("ferro"))


@insegna("gallipoli_antico_ingrosso_pasticceria_")
def f():
    """Pasticceria antica: vetro nero dorato a foglia nella cornice di mogano."""
    strada()
    nero, oro, mogano = liscio((.006, .006, .007), .06, 1., .12), metallo("oro", .30, .1), vero("lacquered_cherry_wood", .9, 90, tinge=(.22, .050, .022), forza=.8, luce=1.1, lucido=.7, sporco=.3)
    z = quadro(2.90, 1.14, nero, mogano, largo=1.35, filo=oro)
    sagomato([rett(2.58, .82, .03), rett(2.565, .805, .025)], .0008, oro, z, .0001)
    scritta_piatta("ANTICO INGROSSO", PLAYFAIR, 0, .205, z, 2.00, .205, oro, spazio=.06)
    scritta_piatta("Pasticceria Bar", GREAT, 0, -.085, z, 1.50, .270, oro, grasso=.0035)
    scritta_piatta("PASTICCIOTTI  ·  DOLCI SALENTINI", PLAYFAIR, 0, -.320, z, 1.50, .062, oro, spazio=.10)


@insegna("gallipoli_blanc_cafe_living_bottega")
def f():
    """Bar e negozio: doghe bianche in piedi, lettere nere sottili tutte a sinistra, molto vuoto."""
    strada()
    bianco, nero = dipinto((.80, .79, .75), usura=.12, legno=True, lucido=0, sporco=.35), liscio((.012, .012, .013), .5, .1)
    z = listelli(2.90, 1.06, bianco, largo=.108, vuoto=.012, d=.022)
    scritta("Blanc", JOSEFINO, -1.26, .160, z, None, .42, nero, d=.012, stacco=.016, ancora="s", distanziali=nero)
    scritta("cafe & living bottega", JOSEFINO, -1.26, -.215, z, 1.72, None, nero, d=.008, stacco=.010, ancora="s")
    scritta_piatta("caffè  ·  aperitivi", JOSEFINO, 1.28, -.405, z, .92, .085, nero, ancora="d")


@insegna("gallipoli_mela")
def f():
    """Ristorante: solo lettere grosse di resina rossa sul muro. La fogliolina basta."""
    strada()
    rosso, verde = liscio((.46, .012, .010), .16, .9, .2), liscio((.10, .26, .025), .22, .7, .2)
    scritta("mela", FREDOKA, 0, -.02, 0, 2.10, .74, rosso, d=.070, stacco=.012, smusso=.006)
    sagomato([curva([(0, 0), (.06, .10), (.20, .16), (.33, .13), (.27, .03), (.13, -.02)])], .040, verde, .014, .010, .60, .375, 6)
    scatola(1.04, .125, .012, rosso, .54, -.500, .012, .003)
    scritta_piatta("cucina salentina", FREDOKA, .54, -.500, .0245, .90, .078, liscio((.84, .80, .70), .4))


@insegna("cutrofiano_commercialista")
def f():
    """Bar: la targa d'ottone dello studio, seria, lucidata ogni sabato."""
    strada((3.2, 1.0))
    ott, nero = metallo("ottone", .20, .25, .22), liscio((.015, .012, .010), .7, 0, 0)
    scatola(2.42, .74, .020, vero("lacquered_cherry_wood", .9, 90, luce=.9, lucido=.5), 0, 0, .008, .006)
    scatola(2.30, .62, .006, ott, 0, 0, .028, .002)
    sagomato([rett(2.18, .50, .005), rett(2.170, .490, .003)], .0006, nero, .0342, .0001)
    scritta_piatta("COMMERCIALISTA", PLAYFAIR, 0, .085, .0342, 1.86, .185, nero, spazio=.05)
    scritta_piatta("caffè in ghiaccio  ·  panini", PLAYFAIR, 0, -.135, .0342, 1.30, .100, nero)
    for x in (-1.115, 1.115):
        for y in (-.275, .275):
            borchia(x, y, .034, .011, ott)


@insegna("cutrofiano_fabbrichetta")
def f():
    """Bar: lamiera tagliata come il tetto di un capannone, coi denti di sega e la ciminiera."""
    strada((3.2, 1.4))
    mattone, bianco, ferro_ = dipinto((.27, .050, .022), usura=.7, sporco=.6), dipinto((.78, .74, .62), usura=.65, sporco=.4), metallo("ferro")
    denti = [(1.42, -.56), (1.42, .22)]
    for k in range(4):
        x1 = 1.42 - .58 * k
        denti += [(x1, .47), (x1 - .58, .22)]
    denti += [(-.98, .22), (-1.00, .60), (-1.19, .60), (-1.21, .22), (-1.42, .22), (-1.42, -.56)]
    sagomato([denti], .012, mattone, .024, .002)
    sagomato([[(-1.42, .165), (1.42, .165), (1.42, .180), (-1.42, .180)]], .0008, bianco, .036, .0001)
    scritta_piatta("FABBRICHETTA", ANTON, 0, -.115, .0362, 2.52, .40, bianco, spazio=.05)
    scritta_piatta("CAFFÈ LECCESE  ·  RUSTICI", ANTON, 0, -.445, .0362, 1.50, .100, bianco, spazio=.10)
    for x, y in ((-1.34, .10), (1.34, .10), (-1.34, -.48), (1.34, -.48), (.55, .28), (-.03, .28)):
        bullone(x, y, .036, .012, ferro_)


@insegna("cutrofiano_mastica_pizza")
def f():
    """Pizza al metro: il cassonetto tricolore di plastica, col corsivo in salita."""
    strada(alone=.03)
    allu = metallo("alluminio")
    scatola(2.92, 1.02, .13, allu, 0, 0, .01, .004)
    for x, w, c_ in ((-1.22, .40, (.020, .30, .070)), (0, 2.02, (.92, .90, .80)), (1.22, .40, (.62, .015, .012))):
        LUCI.append(scatola(w, .94, .004, acceso(c_, .85, 3), x, 0, .139, 0))
        cornice(w - .02, .92, [(0, 0), (0, .012), (.022, .012), (.024, 0)], allu, x, 0, .138)
    rosso, verde, nero = liscio((.52, .010, .008), .3, .3, .1), liscio((.012, .20, .045), .3, .3, .1), liscio((.02, .02, .02), .3, .3, .1)
    for m, d_, q in ((verde, .016, 0), (rosso, 0, 1)):
        scritta_piatta("Mastica", LOBSTER, -.40 + d_, .185 - d_, .1435 + .001 * q, 1.10, .36, m, gradi=5)
        scritta_piatta("Pizza", LOBSTER, .50 + d_, -.035 - d_, .1460 + .001 * q, .90, .36, m, gradi=5)
    scritta_piatta("pizza al metro  ·  asporto", POPPINS, 0, -.385, .1435, 1.52, .090, nero)


@insegna("galatone_il_morso")
def f():
    """Ristorante: pannello nero moderno con l'angolo mangiato."""
    strada()
    nero, bianco = dipinto((.012, .012, .013), usura=.12, ruvido=.5, sporco=.15), liscio((.84, .83, .79), .35, .2, .1)
    morso = [cerchio(1.30 + dx, .44 + dy, r_, n=26)[:-1] for dx, dy, r_ in ((-.34, .06, .17), (-.23, -.16, .17), (-.02, -.26, .17), (.16, -.28, .15), (0, .08, .27))]
    lastra_ = margine([rett(2.84, 1.06, .01)], 0, .004, meno=morso)
    sagomato([max(lastra_, key=len)], .020, nero, .030, .002)
    scritta("il", COMFORTAA, -1.26, .215, .050, None, .235, bianco, d=.010, ancora="s")
    scritta("morso", COMFORTAA, -1.26, -.120, .050, 1.62, None, bianco, d=.010, ancora="s")
    scritta_piatta("cucina salentina", COMFORTAA, -1.26, -.410, .0502, .98, .088, bianco, ancora="s")


@insegna("galatone_ago_senza_filo")
def f():
    """Sartoria: tabella coi quattro angoli scavati, il filo dorato che scrive da solo e l'ago che resta senza."""
    strada()
    vino, oro, acc = dipinto((.085, .008, .022), usura=.35, legno=True, lucido=.4, sporco=.25), dipinto((.60, .40, .12), usura=.25, lucido=.3, sporco=0), metallo("acciaio", .15, .1)

    def scavato(w, h, q):
        p = []
        for cx, cy, da in ((w, h, 270), (-w, h, 0), (-w, -h, 90), (w, -h, 180)):
            p += [(cx + q * math.cos(math.radians(da - 90 * k / 12)), cy + q * math.sin(math.radians(da - 90 * k / 12))) for k in range(13)]
        return p
    sagomato([scavato(1.42, .54, .17)], .035, vino, .010, .008)
    sagomato([scavato(1.36, .48, .17), scavato(1.348, .468, .17)], .0008, oro, .0452, .0001)
    scritta_piatta("Ago senza filo", GREAT, 0, .075, .0452, 1.98, .36, oro, grasso=.004)
    tubo([(-.98, -.135, .047), (-.70, -.20, .047), (-.35, -.10, .047), (-.05, -.21, .047), (.22, -.17, .047), (.40, -.20, .047)], .0035, oro)
    o = tornito([(0, 0), (.0055, .10), (.0085, .30), (.0095, .52), (.0070, .555), (0, .565)], acc, 1.10, -.165, .050)
    o.rotation_euler = (0, 0, math.radians(94))
    scritta_piatta("orli  ·  riparazioni", PLAYFAIR, 0, -.345, .0452, 1.02, .085, oro)


@insegna("aradeo_brrr_cool")
def f():
    """Parrucchiere: lettere di acciaio staccate dal muro con la luce azzurra dietro, su due altezze."""
    strada(sole=.45, cielo=.55, alone=.85)
    acc, ghiaccio = metallo("cromo", .20, .1, .1), acceso((.12, .62, 1), 2.2)
    retro("BRRR", RIGHTEOUS, -.42, .105, 0, 1.92, .62, acc, ghiaccio, d=.030, stacco=.045)
    retro("cool", COMFORTAA, .98, -.165, 0, .86, None, acc, ghiaccio, d=.022, stacco=.045)
    sagomato([rett(1.20, .15, .07)], .020, acc, .010, .004, -.78, -.425)
    scritta_piatta("taglio  ·  piega", COMFORTAA, -.78, -.425, .0302, .90, .086, liscio((.010, .015, .025), .5, 0, 0))


@insegna("aradeo_anno_uno")
def f():
    """Cocktail bar: lastra di pietra col bordo rotto, il nome inciso e rubricato."""
    strada()
    r = random.Random(9)
    pietra_ = vero("sandstone_cracks", 1.5, 0, tinge=(.62, .54, .38), forza=.75, luce=1.12, sporco=.5, fondo=.010, ruvido=(.7, .95))
    lato = lambda x0, y0, x1, y1, k, q: [(x0 + (x1 - x0) * i / k + (r.uniform(-q, q) if 0 < i < k else 0), y0 + (y1 - y0) * i / k + (r.uniform(-q, q) if 0 < i < k else 0)) for i in range(k)]
    giro_ = lato(-1.40, -.52, 1.38, -.53, 40, .006) + lato(1.38, -.53, 1.42, .30, 16, .007) + lato(1.42, .30, 1.08, .53, 9, .022) + lato(1.08, .53, -1.42, .51, 38, .006) + lato(-1.42, .51, -1.40, -.52, 16, .006)
    inciso(giro_, [("ANNO  UNO", CINZEL, -.02, .095, 2.10, .34, 600), ("COCKTAIL  ·  APERITIVI", CINZEL, -.02, -.285, 1.42, .080, 700)], pietra_, liscio((.20, .028, .014), .85, 0, 0), 0, 0, .008, .060, .010)


@insegna("aradeo_lu_ficurinniu")
def f():
    """Fruttivendolo: compensato segato a pala di fico d'India e pitturato in casa."""
    strada((3.2, 1.4))
    verde, chiaro, rosso, bianco = (dipinto(c_, usura=u_, legno=True, lucido=.1, sporco=.3) for c_, u_ in (((.045, .155, .040), .55), ((.105, .235, .060), .5), ((.46, .030, .055), .35), ((.84, .82, .72), .35)))

    def pala(x, y, a, b, g, m, z):
        p = [(a * math.cos(t) * (1 + .10 * math.sin(t)), b * math.sin(t)) for t in (2 * math.pi * k / 60 for k in range(60))]
        sagomato(sposta(gira([p], g), x, y), .018, m, z, .002)
    pala(-1.02, .20, .30, .40, 24, chiaro, .010)
    pala(1.06, .17, .30, .40, -28, chiaro, .010)
    pala(.36, .30, .36, .30, -6, chiaro, .010)
    pala(-.35, .32, .32, .27, 10, chiaro, .010)
    pala(0, -.12, 1.36, .43, 0, verde, .026)
    for x, y, g in ((-1.14, .59, 14), (-.95, .60, 4), (-.42, .60, 4), (-.22, .57, -10), (.28, .62, 6), (.50, .60, -8), (1.16, .565, -20), (1.30, .47, -40)):
        sagomato(sposta(gira([[(.055 * math.cos(t), .080 * math.sin(t)) for t in (2 * math.pi * k / 24 for k in range(24))]], g), x, y), .016, rosso, .030, .003)
    scritta_piatta("Lu Ficurinniu", CAVEAT, 0, -.045, .0445, 2.22, .36, bianco)
    scritta_piatta("frutta  ·  verdura", CAVEAT, 0, -.355, .0445, 1.16, .135, bianco)


@insegna("aradeo_la_permanente")
def f():
    """Parrucchiera dal 1962: la sagoma a fagiolo rosa, il corsivo cromato che esce dal bordo, le stelline."""
    strada((3.2, 1.4))
    rosa, crema, cromo, turchese = dipinto((.70, .22, .27), usura=.4, lucido=.6, sporco=.3), dipinto((.82, .74, .54), usura=.3, lucido=.4, sporco=.2), metallo("cromo", .12, .1, .1), dipinto((.05, .34, .34), usura=.4, lucido=.6)
    sagomato([curva([(-1.05, .44), (-.20, .37), (.62, .56), (1.28, .43), (1.33, -.05), (.92, -.40), (.10, -.36), (-.70, -.58), (-1.32, -.35), (-1.38, .14)])], .045, rosa, .010, .010)
    sagomato([rett(1.48, .20, .10)], .022, turchese, .056, .005, .30, -.330, 4)
    scritta_piatta("taglio  ·  piega", FREDOKA, .30, -.330, .0785, .98, .105, crema, gradi=4)
    scritta("La Permanente", YESTER, .0, .075, .056, 2.86, .56, cromo, d=.024, stacco=.012, gradi=4, grasso=.004)
    for x, y, r_ in ((-1.05, -.33, .085), (-.72, .41, .055), (1.15, .37, .075)):
        sagomato(stella(x, y, r_, 4, .30, 90), .012, crema, .054, .002)


@insegna("castro_varpan")
def f():
    """Panificio: pannello di maioliche dipinte, col bordo blu e giallo."""
    strada((3.2, 1.1))
    bianco, blu, giallo, fuga = liscio((.82, .79, .70), .12, .9, .3), liscio((.012, .050, .26), .14, .9, .2), liscio((.70, .38, .030), .14, .9, .2), vero("plastered_wall", 1., 0, luce=.7)
    nx, ny, q = 20, 6, .143
    scatola(nx * q + .02, ny * q + .02, .022, fuga, 0, 0, .010, .003)
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * q, (j - (ny - 1) / 2) * q
            scatola(q - .005, q - .005, .010, bianco, x, y, .030 + .0010 * ((i * 5 + j * 3) % 3), .003)
            if i in (0, nx - 1) or j in (0, ny - 1):
                m = q / 2 - .004
                sagomato([[(m, 0), (0, m), (-m, 0), (0, -m)], [(m * .62, 0), (0, m * .62), (-m * .62, 0), (0, -m * .62)]], .0008, blu, .0425, .0001, x, y)
                sagomato([cerchio(0, 0, .022, n=16)[:-1]], .0008, giallo, .0425, .0001, x, y)
                for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    sagomato([[(a * m, b * m), (a * m, b * m * .55), (a * m * .55, b * m)][::a * b]], .0008, giallo, .0425, .0001, x, y)
    scritta_piatta("Varpan", OLEO, 0, .065, .0426, 1.42, .34, blu)
    scritta_piatta("pane  ·  friselle  ·  pizzi", OLEO, 0, -.195, .0426, 1.42, .100, blu)


@insegna("corigliano_riflessi_lenti")
def f():
    """Ottico: due lenti luminose col ponte in mezzo, una parola per lente."""
    strada((3.2, 1.2), alone=.04)
    nero, scuro_ = dipinto((.012, .012, .014), usura=.15, lucido=.8, ruvido=.2, sporco=.1), liscio((.012, .013, .016), .35, .2, 0)
    lente = [curva([(-.60, .30), (0, .40), (.62, .34), (.66, .02), (.42, -.35), (-.08, -.40), (-.52, -.27), (-.66, .04)])]
    ponte = curva([(-.20, .19), (0, .245), (.20, .19), (.20, .10), (0, .155), (-.20, .10)])
    sagomato([ponte], .09, nero, .01, .012, 0, .02)
    for s, t in ((-1, "Riflessi"), (1, "Lenti")):
        a = lente if s < 0 else [[(-x, y) for x, y in lente[0]][::-1]]
        sagomato(margine(a, .058), .11, nero, .01, .014, s * .775, 0)
        LUCI.append(sagomato(a, .006, acceso((.80, .93, 1), .92), .1165, .001, s * .775, 0))
        scritta_piatta(t, POPPINS, s * .775, .045, .1235, .98 if s < 0 else .72, .28, scuro_)
    scritta_piatta("occhiali  ·  lenti", POPPINS, -.775, -.195, .1235, .72, .078, scuro_)


@insegna("galatone_primissimo")
def f():
    """Supermercato: la fascia rossa di alluminio, il tondo giallo che sporge, l'offerta fissa."""
    strada((3.2, 1.3))
    rosso, giallo, bianco = dipinto((.50, .010, .012), usura=.2, lucido=.5, ruvido=.25, sporco=.35), liscio((.82, .46, .010), .25, .5, .25), liscio((.85, .84, .80), .25, .5, .2)
    scatola(2.92, .70, .060, rosso, 0, -.04, .010, .003)
    for x in (-.45, .52):
        scatola(.003, .70, .001, liscio((.10, .004, .004), .6), x, -.04, .0702, 0)
    sagomato([cerchio(0, 0, .52, n=70)[:-1]], .055, giallo, .055, .006, -.96, .02)
    sagomato([cerchio(0, 0, .475, n=70)[:-1], cerchio(0, 0, .455, n=70)[:-1]], .001, rosso, .1102, .0001, -.96, .02)
    scritta("1", RACING, -.985, .02, .110, None, .58, rosso, d=.016)
    scritta("Primissimo", RACING, .50, .035, .070, 1.78, .36, bianco, d=.028)
    scritta_piatta("spesa di tutti i giorni", RACING, 1.40, -.270, .0705, 1.40, .115, giallo, ancora="d")


@insegna("leuca_pasta_eleuca")
def f():
    """Trattoria: la scritta dipinta sul muro cinquant'anni fa, mezza lavata dal mare."""
    strada((3.2, 1.1))
    r = random.Random(21)
    intonaco, fondo = vero("plastered_wall", 1.6, 0, tinge=(.80, .74, .60), forza=.6, luce=1.35, sporco=.55, fondo=.006), (.60, .55, .44)
    lato = lambda x0, y0, x1, y1, k: [(x0 + (x1 - x0) * i / k + r.uniform(-.013, .013), y0 + (y1 - y0) * i / k + r.uniform(-.013, .013)) for i in range(k)]
    giro_ = lato(-1.36, -.47, 1.38, -.48, 46) + lato(1.44, -.40, 1.43, .38, 14) + lato(1.37, .46, -1.30, .48, 44) + lato(-1.42, .40, -1.44, -.40, 14)
    sagomato([giro_], .006, intonaco, .001, .002)
    blu, rosso = sbiadito((.030, .095, .24), fondo, .50, 7), sbiadito((.33, .050, .030), fondo, .50, 7)
    scritta_piatta("Pasta", ABRIL, -1.26, .185, .0072, None, .30, blu, ancora="s")
    scritta_piatta("Eleuca", ABRIL, 1.26, -.075, .0072, None, .35, blu, ancora="d")
    for y in (.225, .180):
        scatola(.98, .012, .0006, rosso, .76, y, .0068, 0)
    scatola(.98, .012, .0006, rosso, -.77, -.115, .0068, 0)
    scritta_piatta("antipasti  ·  primi  ·  dolci", OSWALD, 0, -.345, .0072, 1.86, .110, rosso, spazio=.06)


@insegna("melpignano_del_palco")
def f():
    """Bar: il cartellone del cinema, con le lettere nere infilate a mano nei binari e le lampadine attorno."""
    strada((3.2, 1.2), esposizione=-.75, alone=.08)
    rosso, nero, binario = dipinto((.30, .010, .012), usura=.4, lucido=.4), liscio((.014, .013, .013), .4, .2, .1), metallo("alluminio")
    scatola(2.90, 1.04, .10, rosso, 0, 0, .01, .006)
    LUCI.append(scatola(2.60, .74, .004, acceso((1, .92, .72), .92, 3), 0, 0, .109, 0))
    bulbi([(-1.375 + 2.75 * k / 22, s * .445) for k in range(23) for s in (-1, 1)] + [(s * 1.375, -.445 + .89 * k / 7) for k in range(1, 7) for s in (-1, 1)], .110, .0150)
    r = random.Random(8)
    for y in (.330, -.045, -.085, -.330):
        scatola(2.60, .012, .008, binario, 0, y, .113, .002)
    x = -1.06
    for l_ in "DEL PALCO":
        if l_ != " ":
            scritta(l_, OSWALD, x, .142 + r.uniform(-.008, .008), .114, None, .305, nero, d=.003, gradi=r.uniform(-2.6, 2.6), peso=700, smusso=.0005)
        x += .265 if l_ != " " else .20
    scritta("CAFFÈ · CORNETTI · PASTICCIOTTI", OSWALD, 0, -.205, .114, 2.30, .145, nero, d=.003, peso=600, smusso=.0005, spazio=.06)


@insegna("portocesareo_iwash_sisders_wash")
def f():
    """Lavanderia a gettoni: cassonetto sagomato a bolle di sapone."""
    strada((3.2, 1.4), alone=.04)
    allu, blu, bianco = metallo("alluminio"), liscio((.010, .070, .36), .25, .4, .1), liscio((.86, .88, .88), .25, .4, .1)
    palle = [(-1.05, .02, .36), (-.62, .19, .40), (-.10, .10, .47), (.45, .17, .43), (.92, .05, .39), (1.16, -.12, .27), (-.36, -.14, .40), (.25, -.17, .42), (.72, -.16, .36), (-.86, -.18, .33)]
    contorno = margine([cerchio(x, y, r_, n=60)[:-1] for x, y, r_ in palle], 0, .012, unione=True)
    sagomato(margine(contorno, .028), .11, allu, .010, .005)
    LUCI.append(sagomato(contorno, .006, acceso((.42, .80, 1), .82), .1165, .001))
    for x, y, r_ in ((-1.24, .45, .10), (-1.02, .55, .055), (1.28, .33, .085), (1.13, .47, .045)):
        sagomato([cerchio(0, 0, r_ + .012, n=36)[:-1]], .07, allu, .010, .004, x, y)
        LUCI.append(sagomato([cerchio(0, 0, r_, n=36)[:-1]], .005, acceso((.42, .80, 1), .82), .0765, .001, x, y))
    for g, m, z in ((.020, bianco, .1230), (0, blu, .1240)):
        scritta_piatta("Sisters", FREDOKA, -.28, .165, z, 1.34, .33, m, grasso=g)
        scritta_piatta("Wash", FREDOKA, .34, -.155, z + .0022, 1.04, .33, m, grasso=g)
    scritta_piatta("lavanderia  ·  stireria", FREDOKA, -.02, -.420, .1235, .98, .082, blu)


@insegna("salice_disinfolab")
def f():
    """Elettronica: il display a led che scorre, coi puntini spenti che si vedono."""
    strada((3.2, 1.0), sole=.6, cielo=.7, alone=.55)
    scatola(2.92, .74, .09, dipinto((.016, .016, .018), usura=.25, ruvido=.45), 0, 0, .010, .005)
    scatola(2.80, .62, .004, liscio((.006, .006, .007), .15, .8, .2), 0, 0, .099, 0)
    led(2.76, .58, [("DISINFOLAB", 1, 2, (1, .035, .010)), ("ELETTRONICA - CASA", 18, 1, (.06, 1, .10))], .1035)


@insegna("salice_pilu_e_contrapilu")
def f():
    """Barbiere: due pali a strisce accesi e in mezzo la lamiera dipinta a mano."""
    strada((3.2, 1.4), alone=.05)
    crema, rosso, blu, cromo_ = dipinto((.80, .73, .55), usura=.38, lucido=.15, ruvido=.45, sporco=.4), dipinto((.42, .014, .014), usura=.45, lucido=.1, sporco=.2), dipinto((.014, .040, .15), usura=.45, lucido=.1, sporco=.2), metallo("cromo", .15, .1, .1)
    for s in (-1, 1):
        x, r_ = s * 1.30, .095
        n, giri, luci = 48, 1.6, [acceso(c_, .85) for c_ in ((.92, .91, .86), (.62, .012, .012), (.92, .91, .86), (.012, .045, .42))]
        for b, m in enumerate(luci):                                                           # le quattro strisce a elica
            v, f_ = [], []
            for j in range(61):
                y = -.36 + .72 * j / 60
                for i in range(7):
                    a = 2 * math.pi * (giri * j / 60 + (b + i / 6) / 4) * s
                    v.append((r_ * math.sin(a), y, r_ * math.cos(a)))
            f_ = [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(60) for i in range(6)]
            LUCI.append(maglia("striscia", v, f_, m, x, 0, .13))
        for t in (-1, 1):
            tornito([(0, .115 * t), (.050, .110 * t), (.085, .075 * t), (.112, .050 * t), (.112, .0), (.098, -.004 * t)], cromo_, x, t * .36, .13)
            borchia(x, t * .505, .11, .034, cromo_)
            scatola(.05, .05, .10, cromo_, x, t * .40, 0, .004)
    scatola(2.20, .96, .008, crema, 0, 0, .020, .002)
    sagomato([rett(2.10, .86, .05), rett(2.066, .826, .04)], .0010, blu, .0282, .0002)
    scritta_piatta("PILU E", ABRIL, -.92, .195, .0282, None, .235, rosso, ancora="s", spazio=.03)
    scritta_piatta("CONTRAPILU", ABRIL, .92, -.075, .0282, 1.74, .250, rosso, ancora="d", spazio=.02)
    scritta_piatta("taglio", PLAYBALL, .62, .210, .0282, .48, .160, blu, gradi=8)
    scritta_piatta("barba", PLAYBALL, -.62, -.310, .0282, .46, .160, blu, gradi=8)


@insegna("sanfoca_da_rida")
def f():
    """Edicola: tre cassonetti di plastica montati insieme in tre momenti diversi."""
    strada((3.2, 1.2), alone=.03)
    allu, nero, bianco = metallo("alluminio"), liscio((.016, .016, .018), .3, .3, .1), liscio((.86, .85, .80), .3, .3, .1)
    z = cassonetto_(1.92, .94, (.98, .66, .030), allu, -.50, 0, d=.12, forza=.72, tubi_=3)
    scritta_piatta("DA RIDA", BUNGEE, -.50, .0, z, 1.66, .34, nero)
    z = cassonetto_(.96, .46, (.030, .16, .62), allu, .97, .245, d=.10, forza=.70, tubi_=2)
    scritta_piatta("giornali", OSWALD, .97, .245, z, .70, .19, bianco, peso=600)
    z = cassonetto_(.96, .46, (.66, .020, .030), allu, .965, -.235, d=.13, forza=.70, tubi_=2)
    scritta_piatta("riviste", OSWALD, .965, -.235, z, .62, .19, bianco, peso=600)


@insegna("sancataldo_la_filiale_al_mare")
def f():
    """Ristorante nella vecchia banca: il marmo e le lettere di bronzo sono rimasti, «al mare» l'ha aggiunto il cuoco a pennello."""
    strada()
    bronzo, blu = metallo("bronzo", .32), dipinto((.020, .14, .34), usura=.3, lucido=.1, sporco=0)
    scatola(1.45, 1.00, .030, marmo(), -.728, 0, .012, .002)
    scatola(1.45, 1.00, .030, marmo((.79, .77, .72)), .728, 0, .012, .002)
    for x in (-1.36, -.09, .09, 1.36):
        for y in (-.42, .42):
            borchia(x, y, .042, .013, bronzo)
    scritta("LA FILIALE", CINZEL, 0, .150, .042, 2.30, .275, bronzo, d=.020, stacco=.008, peso=700, distanziali=bronzo)
    scritta_piatta("al mare", KAUSHAN, .42, -.150, .0424, 1.10, .30, blu, gradi=5)
    scritta_piatta("cucina salentina", CINZEL, -.78, -.330, .0424, .86, .062, bronzo, peso=700)


@insegna("santamaria_invidia")
def f():
    """Gelateria: cassonetto tagliato attorno al corsivo, verde d'invidia."""
    strada((3.2, 1.4), alone=.03)
    allu, verde, rosa, bianco = metallo("alluminio"), liscio((.030, .27, .055), .18, .8, .1), liscio((.72, .10, .22), .25, .5, .1), liscio((.86, .85, .80), .3)
    a = lettere(testo="Invidia", font=LOBSTER, larg=2.30, alt=.80, tondo=.0008)
    a = sposta(a, 0, .08)
    pillola = [(x + .12, y - .455) for x, y in rett(1.70, .22, .108)]
    fuori_ = margine([max(margine(a, .085, .004, unione=True), key=len), pillola], .012, .012, unione=True)
    sagomato([max(margine(fuori_, .022), key=len)], .11, allu, .010, .005)
    LUCI.append(sagomato([max(fuori_, key=len)], .006, acceso((.96, .93, .84), .80), .1165, .001))
    sagomato([[(x, y) for x, y in pillola]], .002, rosa, .1225, .0004)
    scritta("Invidia", LOBSTER, 0, .08, .1228, 2.30, .80, verde, d=.020, smusso=.006)
    scritta_piatta("gelato artigianale", FREDOKA, .12, -.455, .1248, 1.36, .115, bianco)


@insegna("sogliano_minosa_cafe")
def f():
    """Caffè: lunetta di legno color salvia sopra la porta, il nome che segue l'arco e la mimosa dipinta ai lati."""
    strada((3.2, 1.4))
    salvia, crema, giallo, foglia, noce = (dipinto(c_, usura=u_, legno=True, lucido=.15, sporco=.25) for c_, u_ in (((.23, .31, .21), .4), ((.84, .77, .58), .25), ((.80, .50, .020), .1), ((.045, .11, .035), .2), ((.10, .040, .018), .5)))
    arco_ = lambda q: [(-1.40 + q, -.54 + q), (1.40 - q, -.54 + q)] + [((1.40 - q) * math.cos(t), -.18 + (.76 - q) * math.sin(t)) for t in (math.pi * k / 60 for k in range(61))]
    sagomato([arco_(0)], .050, noce, .008, .008)
    sagomato([arco_(.075)], .006, salvia, .056, .002)
    r = random.Random(14)
    for s in (-1, 1):
        for k in range(5):
            g = math.radians(28 + 24 * k)
            x0, y0 = s * (1.18 - .035 * k), -.37
            x1, y1 = x0 - s * .36 * math.cos(g), y0 + .34 * math.sin(g)
            tubo([(x0, y0, .0625), ((x0 + x1) / 2, (y0 + y1) / 2 + .02, .0625), (x1, y1, .0625)], .0040, foglia)
            for _ in range(11):
                t = r.uniform(.35, 1.05)
                sagomato([cerchio(0, 0, r.uniform(.013, .026), n=14)[:-1]], .003, giallo, .0625 + r.uniform(0, .008), .0010, x0 + (x1 - x0) * t + r.uniform(-.035, .035), y0 + (y1 - y0) * t + r.uniform(-.035, .035))
    scritta_piatta("Mimosa Cafe", SANSITA, 0, .085, .0625, 1.66, .27, crema, piega=arco(2.6))
    scritta_piatta("caffè  ·  cornetti", PLAYFAIR, 0, -.205, .0625, .92, .082, crema)
    scritta_piatta("pasticciotti", PLAYFAIR, 0, -.345, .0625, .62, .082, crema)


@insegna("torresangiovanni_naudicus")
def f():
    """Ristorante: la tavola di poppa col nome della barca, intagliata e dorata, e sotto l'assicella legata con la cima."""
    strada((3.2, 1.3))
    blu, oro, corda, bianco = dipinto((.012, .048, .115), usura=.55, legno=True, lucido=.3, sporco=.3), dipinto((.62, .40, .10), (.16, .10, .05), usura=.5, lucido=.3, sporco=.1), vero("rough_linen", .10, 35, tinge=(.52, .38, .20), forza=.9), dipinto((.80, .77, .66), usura=.6, legno=True, lucido=0)
    meta = [(-1.46, .0), (-1.38, .10), (-1.24, .10), (-1.16, .20), (-.70, .245), (0, .262), (.70, .245), (1.16, .20), (1.24, .10), (1.38, .10), (1.46, .0)]
    giro_ = lambda q: [(x * (1 - q / 1.46), y * (1 - q / .262)) for x, y in meta + [(-x, -y) for x, y in meta[1:-1]]]
    sagomato([[(x, y + .19) for x, y in giro_(0)][::-1]], .045, blu, .012, .010)
    sagomato([[(x, y + .19) for x, y in giro_(.030)][::-1], [(x, y + .19) for x, y in giro_(.044)][::-1]], .003, oro, .0565, .0008)
    scritta("NAUTICUS", PLAYFAIR, 0, .19, .057, 1.98, .255, oro, d=.012, spazio=.08, smusso=.005)
    for s in (-1, 1):
        sagomato(stella(s * 1.27, .19, .050, 5, .42), .006, oro, .057, .002)
        tubo([(s * .72, -.03, .062), (s * .72, -.14, .055), (s * .72, -.25, .050)], .011, corda)
        tubo([(s * .72 + .028 * math.cos(t), -.265 + .030 * math.sin(t), .058) for t in (2 * math.pi * k / 10 for k in range(10))], .010, corda, True)
    scatola(1.84, .22, .030, bianco, 0, -.345, .018, .008, -.8)
    scritta_piatta("cucina salentina", PLAYFAIR, 0, -.348, .0485, 1.26, .120, blu, gradi=-.8)


@insegna("torresangiovanni_underglound")
def f():
    """Ristorante nel seminterrato: lamiera arrugginita, scritta a stampino e la freccia che manda giù."""
    strada()
    lamiera, bianco, giallo, ferro_ = vero("rusty_metal_04", 2.0, 0, luce=.85, sporco=.3, ruvido=(.55, .9), fondo=.003), sbiadito((.80, .78, .70), (.12, .060, .035), .38, 11), sbiadito((.78, .42, .020), (.12, .060, .035), .34, 11), metallo("corten")
    scatola(2.86, 1.04, .010, lamiera, 0, 0, .022, .002)
    sagomato([[(.93, -.455), (1.37, -.455), (1.37, .455), (.93, .455)]], .0006, giallo, .0322, .0001)
    nero = sbiadito((.012, .010, .010), (.40, .22, .03), .28, 11)
    sagomato([[(1.15, -.36), (1.32, -.10), (1.215, -.10), (1.215, .36), (1.085, .36), (1.085, -.10), (.98, -.10)]], .0006, nero, .0330, .0001)
    scritta_piatta("UNDER", ANTON, -1.34, .225, .0322, None, .40, bianco, ancora="s", spazio=.05)
    scritta_piatta("GROUND", ANTON, .80, -.225, .0322, None, .40, bianco, ancora="d", spazio=.05)
    scritta_piatta("cucina", ANTON, .80, .265, .0322, None, .115, bianco, ancora="d", spazio=.05)
    scritta_piatta("salentina", ANTON, -1.34, -.370, .0322, None, .115, bianco, ancora="s", spazio=.05)
    for x in (-1.385, 1.40):
        for y in (-.48, 0, .48):
            borchia(x, y, .032, .012, ferro_)


@insegna("tuglie_prestigiatore")
def f():
    """Gioielli: niente pannello. Un medaglione nero col cilindro e le lettere d'ottone una per una sul muro."""
    strada()
    ott, nero = metallo("ottone", .26, .2, .3), dipinto((.010, .010, .012), usura=.2, lucido=.7, ruvido=.2, sporco=.15)
    sagomato([cerchio(0, 0, .43, n=80)[:-1]], .035, nero, .012, .006, -1.03, 0)
    sagomato([cerchio(0, 0, .43, n=80)[:-1], cerchio(0, 0, .405, n=80)[:-1]], .012, ott, .044, .004, -1.03, 0)
    sagomato(lettere(figura="top-hat", larg=.44, alt=None, tondo=.0008), .012, ott, .0465, .003, -1.03, 0)
    scritta("PRESTI", CINZEL, -.47, .170, 0, 1.40, .30, ott, d=.016, stacco=.022, ancora="s", distanziali=ott, peso=700, smusso=.004)
    scritta("GIATORE", CINZEL, -.47, -.150, 0, 1.92, .30, ott, d=.016, stacco=.022, ancora="s", distanziali=ott, peso=700, smusso=.004)
    scatola(1.92, .150, .012, nero, .49, -.425, .012, .003)
    scritta_piatta("gioielli  ·  orologi", PLAYFAIR, .49, -.425, .0245, 1.30, .100, ott)


@insegna("ugento_pelle_d_oca")
def f():
    """Pelletteria: un'etichetta di cuoio vero cucita a mano, col nome stampato a caldo e l'occhiello."""
    strada((3.2, 1.3))
    cuoio, oro, filo, ott = vero("brown_leather", .75, 0, tinge=(.36, .155, .055), forza=.75, luce=1.25, lucido=.15, ruvido=(.45, .7), sporco=.35, fondo=.004), metallo("oro", .30, 0, .2), vero("rough_linen", .06, 0, tinge=(.84, .74, .52), forza=.9, luce=1.5), metallo("ottone")
    et = lambda q: [(-1.42 + q, -.34 + q * .4), (-1.16 + q * .4, -.54 + q), (1.40 - q, -.54 + q), (1.40 - q, .54 - q), (-1.16 + q * .4, .54 - q), (-1.42 + q, .34 - q * .4)]
    buco = [cerchio(-1.20, 0, .062, n=30)[:-1]]
    sagomato(margine([et(0)], 0, .035, meno=buco), .028, cuoio, .010, .009)
    sagomato([cerchio(-1.20, 0, .098, n=36)[:-1], cerchio(-1.20, 0, .060, n=30)[:-1]], .010, ott, .036, .004)
    cuciti([*et(.060), et(.060)[0]], filo, .040, .050, .0046)
    scritta_piatta("Pelle d'Oca", PLAYBALL, .13, .100, .0383, 2.06, .40, oro)
    scritta_piatta("BORSE  ·  CINTURE  ·  PORTAFOGLI", PLAYFAIR, .13, -.270, .0383, 1.72, .075, oro, spazio=.08)


costruisci_tutte()
