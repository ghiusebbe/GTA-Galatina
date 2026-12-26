"""Altre cinquanta insegne nuove (undicesimo giro, dicembre 2026), in 22 paesi, nessuna a Lecce: una funzione per insegna.

    python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>

Attrezzi in insegne_officina.py e insegne_sagome.py. Metodo e gusto: .claude/skills/salento-grafiche/insegne-vere.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insegne_officina import *  # noqa: E402,F403
from insegne_sagome import *  # noqa: E402,F403


@insegna("aradeo_cicli_e_ricicli")
def f():
    """Biciclette: una catena vera, maglia per maglia, che gira attorno all'ovale verde."""
    strada((3.2, 1.25))
    pannello(ovale(1.32, .420, 120, .82), pittura("bosco", .22, lucido=.35), .030, .010, smusso=.006)
    z = .0408
    acc, scu = metallo("acciaio", .22, .3, .5), metallo("ferro", .35, .3, .4)
    giro_ = ovale(1.415, .500, 160, .82)
    q = list(O.perle([giro_ + giro_[:1]], .088))
    if len(q) % 2:
        q = q[:-1]
    m = fusa(spostata(poligono(16, .030), -.046, 0), spostata(poligono(16, .030), .046, 0), rett(.08, .034, .004), tondo=.010)
    for i, (x, y, _) in enumerate(q):
        x1, y1, _ = q[(i + 1) % len(q)]
        g = math.degrees(math.atan2(y1 - y, x1 - x))
        sagomato([spostata(m, (x + x1) / 2, (y + y1) / 2, g)], .008, scu if i % 2 else acc, .046 if i % 2 else .034, .002)
        tornito([(.013, 0), (.013, .034), (.008, .038), (0, .038)], acc, x, y, .024, "Z", 14)
    piatta("Cicli e Ricicli", YESTER, 0, .055, z, 1.98, .360, pittura("panna", .10))
    piatta("biciclette · riparazioni", OSWALD, 0, -.225, z, 1.20, .105, pittura("giallo", .08), peso=600)


@insegna("aradeo_telecomando")
def f():
    """Elettronica: il telecomando coricato, coi numeri di gomma, i quattro tasti colorati e la rotella."""
    strada((3.2, 1.2))
    z = pannello(rett(2.90, .96, .17), plastica((.040, .042, .046), .32, .4), .080, .012, smusso=.030)
    gom, bia = plastica((.20, .21, .22), .7, .05), plastica("panna", .4, .2, 0)
    for k in range(9):
        x, y = -1.245 + .160 * (k % 3), .215 - .160 * (k // 3)
        sagomato([rett(.128, .112, .034)], .018, gom, z - .002, .007, x, y)
        piatta(str(k + 1), OVERPASS, x, y, z + .0168, None, .056, bia, peso=700)
    sagomato([poligono(40, .060)], .018, plastica("rosso", .4, .4), z - .002, .007, -1.085, -.300)
    piatta("TELECOMANDO", MONT, -.015, .175, z, 1.50, .235, bia, peso=800)
    piatta("elettronica · casa", MONT, -.015, -.050, z, 1.10, .105, plastica("celeste", .4, .2, 0), peso=600)
    for i, c in enumerate(("rosso", "verde", "giallo", "blu")):
        sagomato([rett(.250, .090, .030)], .018, plastica(c, .35, .5), z - .002, .007, -.495 + .320 * i, -.285)
    x = 1.120
    sagomato([poligono(60, .285), poligono(60, .115)[::-1]], .022, gom, z - .002, .008, x, .020)
    sagomato([poligono(50, .095)], .024, plastica((.32, .33, .35), .4, .4), z - .002, .008, x, .020)
    piatta("OK", MONT, x, .020, z + .0225, None, .058, bia, peso=800)
    for g in range(0, 360, 90):
        sagomato([[(.030, -.034), (.062, 0), (.030, .034)]], .0010, bia, z + .0204, .0002, x + .155 * math.cos(math.radians(g)), .020 + .155 * math.sin(math.radians(g)), g)


@insegna("aradeo_digita_tu")
def f():
    """Computer: una fila di tasti beige da vecchia tastiera, una lettera per tasto, e la barra spaziatrice col motto."""
    strada((3.2, 1.25))
    z = pannello(rett(2.92, 1.08, .06), plastica((.50, .46, .37), .45, .2, .35), .050, .010, smusso=.014)
    sagomato([rett(2.80, .97, .03)], .0010, plastica((.050, .047, .042), .7, .05), z - .0002, .0002)
    def tasto(x, y, w, h, c):
        sagomato([rett(w, h, .022)], .040, plastica(tuple(v * .80 for v in c), .45, .25, .3), z, .012, x, y)
        sagomato([rett(w - .060, h - .070, .026)], .024, plastica(c, .40, .3, .2), z + .030, .008, x, y + .010)
        return z + .0544
    bei, sab, ner = (.70, .65, .53), (.42, .38, .30), pittura("cacao", .04, lucido=.2)
    x = -1.385
    for l in "DIGITA TU":
        w = .3345 if l != " " else .094
        if l != " ":
            zz = tasto(x + w / 2, .165, .322, .480, col("arancio") if l in "TU" and x > .5 else bei)
            piatta(l, OVERPASS, x + w / 2, .180, zz, None, .245, ner if x < .5 else pittura("panna", .04, lucido=.2), peso=800)
        x += w
    for s, t in ((-1, "ESC"), (1, "INVIO")):
        zz = tasto(s * 1.150, -.285, .470, .330, sab)
        piatta(t, OVERPASS, s * 1.150, -.275, zz, None, .070, pittura("panna", .04, lucido=.2), peso=700)
    zz = tasto(0, -.285, 1.780, .330, bei)
    piatta("computer · riparazioni", MONT, 0, -.275, zz, 1.46, .115, ner, peso=700)


@insegna("casarano_quadrobhenia")
def f():
    """Bar con la musica: la cassa di noce con quattro altoparlanti in fila, come gli impianti quadrifonici."""
    strada((3.2, 1.35))
    z = pannello(rett(2.90, 1.18, .05), vero("smoked_walnut_veneer", 1.4, 90, tinge=(.27, .14, .06), forza=.5, luce=1.2), .070, .010, smusso=.010)
    z = pannello(rett(2.78, 1.06, .02), liscio((.016, .015, .014), .85, 0, .1), .002, z, smusso=.0004)
    car, gom, acc = liscio((.050, .047, .044), .75, .05, .2), plastica("nero", .4, .3), metallo("alluminio", .22, .1, .2)
    for i in range(4):
        x, y = (i - 1.5) * .680, .215
        tornito([(.292, 0), (.292, .010), (.284, .014), (.262, .014), (.262, .004)], acc, x, y, z, "Z", 70)
        tornito([(.262, .006), (.252, .018), (.236, .020), (.224, .008)], gom, x, y, z, "Z", 70)
        tornito([(.224, .008), (.100, -.040), (.085, -.040)], car, x, y, z + .040, "Z", 70)
        tornito([(.224, .040), (.226, .010)], gom, x, y, z, "Z", 70)
        tornito([(.090, .0), (.078, .022), (.050, .036), (0, .042)], acc, x, y, z, "Z", 50)
        for g in (45, 135, 225, 315):
            borchia(x + .275 * math.cos(math.radians(g)), y + .275 * math.sin(math.radians(g)), z + .014, .009, metallo("ferro"))
    piatta("QUADRIFONIA", AUDIO, 0, -.235, z, 2.36, .245, pittura("panna", .05))
    piatta("caffè · aperitivi", AUDIO, 0, -.435, z, 1.02, .100, pittura("arancio", .05))


@insegna("casarano_barometro")
def f():
    """Bar: il barometro di legno del nonno, coricato, con la lancetta ferma su «bello»."""
    strada((3.2, 1.25))
    leg = vero("lacquered_cherry_wood", .9, 90, tinge=(.40, .17, .07), forza=.6, luce=1.2, lucido=.5)
    a = fusa(spostata(poligono(80, .560), .860, 0), spostata(rett(1.90, .720, .30), -.420, 0), spostata(poligono(40, .180), -1.340, 0), tondo=.05)
    z = pannello(a, leg, .050, .012, smusso=.020)
    sagomato([max(margine([a], -.040, .004), key=len), max(margine([a], -.048, .004), key=len)[::-1]], .0008, pittura("cacao", .1), z, .0001)
    ott, ner, x = metallo("ottone", .18, .1, .2), plastica("nero", .5, .1), .860
    tornito([(.480, 0), (.480, .020), (.462, .034), (.440, .030), (.424, .012)], ott, x, 0, z, "Z", 90)
    sagomato([poligono(80, .430)], .008, liscio(col("panna"), .3, .5), z, .001, x, 0)
    zq = z + .0084
    for k in range(37):
        g = math.radians(225 - 270 * k / 36)
        scatola(.050 if k % 6 == 0 else .028, .006, .0006, ner, x + .392 * math.cos(g), .392 * math.sin(g), zq, 0, math.degrees(g))
    for t, g in (("tempesta", 205), ("pioggia", 152), ("variabile", 90), ("bello", 28), ("secco", -25)):
        r_ = .318
        a_ = math.radians(g)
        piatta(t, DMSERIF, x + r_ * math.cos(a_), r_ * math.sin(a_), zq, None, .062, ner, gradi=g - 90, piega=corona("", r_))
    g = 34
    sagomato([spostata([(-.120, -.012), (.180, -.009), (.180, -.024), (.250, 0), (.180, .024), (.180, .009), (-.120, .012)], x, 0, g)], .003, plastica("blu", .25, .5), zq + .006, .0008)
    borchia(x, 0, zq + .006, .024, ott)
    piatta("Barometro", PLAYFAIR, -.560, .080, z, 1.48, .310, pittura("oro", .05, lucido=.4), peso=800)
    piatta("caffè in ghiaccio · latte di mandorla", PLAYFAIR, -.560, -.180, z, 1.62, .088, pittura("crema", .05), peso=700)


@insegna("casarano_binario_morto")
def f():
    """Pizzeria: il paraurti in fondo al binario, la traversa bianca e rossa coi due respingenti e la lanterna."""
    strada((3.2, 1.35))
    bia, ros, fer = pittura("panna", .30, sporco=.4), pittura("rosso", .30, sporco=.4), metallo("ferro", .5, .5, .6)
    r = random.Random(16)
    for _ in range(330):                                               # la ghiaia
        x = r.uniform(-1.44, 1.44)
        sagomato([spostata(poligono(6, r.uniform(.020, .040), 0, r.uniform(.8, 1.2)), x, r.uniform(-.570, -.485), r.uniform(0, 90))], r.uniform(.010, .030), pittura(("tortora", "grigio", "sabbia")[_ % 3], .1, lucido=0), .010, .006)
    leg = vero("rough_wood", .8, tinge=(.24, .15, .09), forza=.6, luce=1.2)
    for s in (-1, 1):
        scatola(.130, .90, .050, leg, s * .72, -.050, .010, .008)
        sagomato([striscia([(s * .72, .10), (s * 1.30, -.52)], .085)[0]], .030, fer, .014, .004)
    a = rett(2.90, .460, .015)
    z = pannello(a, bia, .060, .060, y=.180, smusso=.008)
    b = spostata(a, 0, .180)
    for s in (-1, 1):
        for k in range(4):
            x = s * (1.03 + .165 * k)
            sagomato(dentro([[(x - .045 - s * .13, -.10), (x + .045 - s * .13, -.10), (x + .045 + s * .13, .46), (x - .045 + s * .13, .46)]], b), .0008, ros, z, .0001)
    piatta("BINARIO MORTO", STAAT, 0, .180, z, 1.68, .300, pittura("nero", .16, lucido=.1), spazio=.03)
    for s in (-1, 1):
        tornito([(.070, 0), (.070, .050), (.058, .050), (.058, .090), (0, .090)], fer, s * .72, -.200, .060, "Z", 40)
        tornito([(.0, .118), (.120, .108), (.165, .090), (.168, .078), (.150, .072), (0, .072)], metallo("acciaio", .3, .5, .5), s * .72, -.200, .060, "Z", 60)
    z = pannello(rett(.98, .160, .010), pittura("nero", .2), .012, .030, y=-.200, smusso=.003)
    piatta("pizze · calzoni", STAAT, 0, -.200, z, .82, .112, bia, spazio=.03)
    LUCI.append(tornito([(.062, 0), (.058, .030), (.036, .046), (0, .052)], luce("rosso", 2.2), 0, .500, .060, "Z", 40))
    tornito([(.078, 0), (.078, .030), (.064, .034), (.064, .0)], fer, 0, .500, .050, "Z", 40)
    scatola(.050, .080, .040, fer, 0, .430, .020, .004)


@insegna("castro_fumo_di_faro")
def f():
    """Tabacchi: un faro coricato che pare una sigaretta, acceso in punta, col filo di fumo."""
    strada((3.2, 1.35), alone=.18)
    r_ = lambda x: .345 - .105 * (x + 1.45) / 2.25
    bia, ros, fer = pittura("panna", .20, lucido=.3), pittura("rosso", .22, lucido=.3), metallo("ferro", .4, .3, .4)
    y0 = -.110
    for a, b, m in ((-1.45, -1.22, ros), (-1.22, -1.05, bia), (-1.05, -.88, ros), (-.88, .52, bia), (.52, .66, ros), (.66, .80, bia)):
        sagomato([[(a, y0 - r_(a)), (b, y0 - r_(b)), (b, y0 + r_(b)), (a, y0 + r_(a))]], .090, m, .012, .0006)
    z = .1026
    scatola(.050, .620, .100, fer, .825, y0, .012, .008)
    for y in (-.27, .27):
        tubo([(.80, y0 + y, .100), (1.06, y0 + y, .100)], .009, fer, morbido=False)
    for x in (.88, .96, 1.04):
        for s in (-1, 1):
            tubo([(x, y0 + s * .27, .100), (x, y0 + s * .17, .080)], .006, fer, morbido=False)
    LUCI.append(scatola(.270, .330, .070, luce("arancio", 1.5), .990, y0, .020, .004))
    for x in (.90, .99, 1.08):
        scatola(.014, .345, .078, fer, x, y0, .018, .002)
    sagomato([[(1.130, y0 - .215), (1.175, y0 - .215)] + curva([(1.20, y0 - .185), (1.32, y0 - .105), (1.36, y0), (1.32, y0 + .105), (1.20, y0 + .185)], False, 8) + [(1.175, y0 + .215), (1.130, y0 + .215)]], .080, ros, .016, .010)
    borchia(1.385, y0, .055, .030, fer)
    fum = liscio((.62, .62, .62), .8, 0, 0)
    for k, p in enumerate(([(1.38, .02), (1.30, .16), (1.42, .28), (1.24, .40), (1.32, .52), (1.12, .58)], [(1.30, .03), (1.18, .15), (1.26, .27), (1.06, .38), (1.10, .50), (.90, .56)])):
        tubo([(x, y, .030 + .01 * k) for x, y in p], .013 - .003 * k, fum)
    piatta("Fumo di Faro", LECKERLI, -.180, y0 + .060, z, 1.30, .290, pittura("notte", .06))
    piatta("sali e tabacchi", LECKERLI, -.180, y0 - .165, z, .86, .115, pittura("rosso", .06))


@insegna("castro_38_nodi_al_pettine")
def f():
    """Pescheria: la tabella dei nodi della scuola nautica, coi pezzi di cima veri."""
    strada((3.2, 1.4))
    z = pannello(rett(2.78, 1.12, .01), pittura("notte", .18, lucido=.25), .020, .010, smusso=.002)
    O.cornice(2.78, 1.12, [(0, 0), (0, .040), (.020, .050), (.050, .044), (.070, .030), (.070, 0)], vero("stained_pine", .9, tinge=(.42, .22, .10), forza=.6, luce=1.2), 0, 0, .008)
    cor, z0 = corda_((.88, .76, .54)), z + .016
    def cima(p, dx, r_=.0165):
        tubo([(x + dx, y + .340, z0 + q) for x, y, q in p], r_, cor)
    # nodo piano, cappio, tacchetto, gassa, savoia
    cima([(-.24, .050, 0), (-.10, .050, .0), (.02, .055, .030), (.085, .030, .030), (.085, -.030, 0), (.02, -.055, 0), (-.10, -.050, .030), (-.24, -.050, .02)], -1.08)
    cima([(.24, .055, .0), (.10, .045, .030), (-.02, .050, 0), (-.085, .030, 0), (-.085, -.030, .030), (-.02, -.050, .030), (.10, -.045, 0), (.24, -.055, 0)], -1.08)
    cima([(-.24, -.070, 0), (-.08, -.070, 0), (.06, -.050, .030), (.115, .030, .02), (.04, .125, 0), (-.06, .110, 0), (-.105, .020, .0), (-.04, -.055, .038), (.06, -.080, .0), (.24, -.070, 0)], -.54)
    sagomato([fusa(rett(.40, .040, .018), rett(.14, .060, .02), tondo=.01)], .030, metallo("ottone", .2, .2, .3), z0 + .004, .010, 0, .340)
    cima([(-.26, -.115, 0), (-.16, -.075, .010), (-.11, .0, .020), (-.05, .055, .048), (.05, -.055, .050), (.13, -.050, .020), (.145, .040, .010), (.05, .060, .050), (-.05, -.060, .056), (-.14, -.050, .02), (-.14, .045, .012), (-.04, .070, .050), (.06, -.030, .060), (.16, .060, .020), (.25, .110, 0)], 0)
    cima([(.25, .0, 0), (.10, .005, .02), (.0, .030, .034), (-.08, .100, .0), (-.19, .070, 0), (-.215, .0, 0), (-.19, -.070, 0), (-.08, -.090, 0), (.01, -.030, .036), (.05, .045, .040), (.00, .075, .010), (-.035, .02, .0), (.03, -.04, .034), (.10, -.075, .010)], .54)
    cima([(-.25, .0, 0), (-.12, .060, .030), (.0, .0, .040), (.11, -.075, 0), (.175, .0, 0), (.11, .075, .010), (.0, .0, .010), (-.11, -.075, .0), (-.165, .0, 0), (-.10, .045, .010), (.02, .020, .050), (.14, .010, .040), (.26, .0, 0)], 1.08)
    piatta("38 Nodi al Pettine", OLEO, 0, -.055, z, 2.44, .335, pittura("crema", .12))
    piatta("pesce fresco", OLEO, 0, -.375, z, .96, .135, pittura("giallo", .10))


@insegna("copertino_la_valvola")
def f():
    """Computer: una valvola da radio coricata, col nome che fa da filamento arroventato."""
    strada((3.2, 1.2), sole=.45, cielo=.5, alone=.45)
    bak, acc = plastica((.030, .018, .012), .28, .6), metallo("cromo", .15, .1, .2)
    ve = [(-1.02, -.44), (1.02, -.44)] + curva([(1.16, -.41), (1.27, -.30), (1.31, -.12), (1.355, -.050), (1.44, -.028), (1.465, 0), (1.44, .028), (1.355, .050), (1.31, .12), (1.27, .30), (1.16, .41)], False, 7) + [(1.02, .44), (-1.02, .44)]
    pannello(ve, liscio((.20, .24, .26), .10, 1., .05), .050, .014, smusso=.022)
    z = pannello(max(margine([ve], -.030, .004), key=len), liscio((.022, .020, .022), .16, .8, .05), .002, .0635, smusso=.0006)
    for y in (-.30, .30):                                              # le piastrine di mica e l'argento in cima
        scatola(1.86, .018, .008, metallo("acciaio", .4, .4, .5), -.03, y, z, .002)
    sagomato(dentro([[(1.02, -.5), (1.5, -.5), (1.5, .5), (1.08, .5)]], max(margine([ve], -.036, .004), key=len)), .0010, liscio((.34, .35, .37), .12, .9, .05), z, .0002)
    for x in (-.90, .84):
        tubo([(x, -.300, z + .010), (x, .300, z + .010)], .008, acc, morbido=False)
    for k, (w, m) in enumerate(((.30, bak), (.07, acc))):
        pannello(rett(w, .92 - .10 * k, .03), m, .080 - .010 * k, .012, x=-1.175 + .175 * k, smusso=.014)
    for i in range(4):
        tubo([(-1.32, -.27 + .18 * i, .050), (-1.475, -.27 + .18 * i, .050)], .022, acc, morbido=False)
    scritta_neon("La Valvola", KAUSHAN, -.030, .050, z + .030, 1.50, "arancio", r=.0100, forza=3.2)
    piatta("computer · riparazioni", MONT, -.030, -.235, z, 1.24, .100, pittura("crema", .03), peso=600)
    for y, w in ((.375, 1.70), (.340, .60)):
        scatola(w, .014, .0010, liscio((.80, .84, .86), .1, .9, 0), .05, y, z + .0004, 0)


@insegna("copertino_dicembre")
def f():
    """Mobili: la tavola blu con la neve ferma sul bordo e i ghiaccioli sotto, tutto l'anno."""
    strada((3.2, 1.4))
    z = pannello(rett(2.86, .82, .02), pittura("notte", .28, legno=True), .040, .012, y=.010, smusso=.006)
    r = random.Random(12)
    gia = liscio((.62, .76, .84), .08, 1., 0)
    x = -1.40
    while x < 1.40:
        l, w = r.uniform(.070, .190), r.uniform(.030, .052)
        sagomato([[(x - w / 2, -.385), (x + w / 2, -.385), (x + w * .30, -.385 - l * .55), (x, -.385 - l), (x - w * .30, -.385 - l * .55)]], .020, gia, .020, .005)
        x += w + r.uniform(.000, .060)
    nev = liscio((.80, .84, .88), .75, .1, 0)
    bolle = [spostata(ovale(r.uniform(.14, .24), r.uniform(.060, .110)), -1.36 + .17 * k, .430 + .020 * math.sin(k * 1.3)) for k in range(17)]
    sagomato([fusa(*bolle, spostata(rett(2.94, .10, .04), 0, .415), tondo=.020)], .070, nev, .010, .026)
    for _ in range(46):
        a, b = r.uniform(-1.36, 1.36), r.uniform(-.33, .33)
        if abs(a) > 1.02 or b > .27 or b < -.32:
            sagomato([poligono(8, r.uniform(.006, .014))], .0008, pittura("bianco", 0, lucido=0), z, .0001, a, b)
    piatta("Dicembre", LOBSTER, 0, .050, z, 1.72, .400, pittura("panna", .10))
    piatta("mobili · arredo", LOBSTER, 0, -.255, z, .92, .125, pittura("celeste", .08))


@insegna("copertino_karateca")
def f():
    """Abbigliamento: la giacca del karate appesa a braccia aperte, col nome sul petto e la cintura nera."""
    strada((3.2, 1.35))
    tel = stoffa("bianco", .20, .15)
    man = lambda s: [(s * .55, .52), (s * 1.46, .40), (s * 1.44, -.075), (s * .72, -.030)]
    corpo_ = [(-.80, .20), (-.55, .52), (-.20, .575), (.20, .575), (.55, .52), (.80, .20), (.76, -.10), (.90, -.565), (-.90, -.565), (-.76, -.10)]
    for s in (-1, 1):
        zz = pannello(man(s)[::-s], tel, .012, .012, smusso=.005)
        cuciti([(s * 1.40, .395), (s * 1.385, -.060)], plastica("panna", .8, 0), zz, .024, .0022)
    z = pannello(corpo_, tel, .018, .014, smusso=.006)
    cal = stoffa("panna", .16, .25)
    sagomato([curva([(-.21, .575), (-.13, .50), (0, .455), (.13, .50), (.21, .575)], False, 8)], .002, liscio((.10, .10, .11), .9, 0), z - .0006, .0004)
    for s in (-1, 1):
        sagomato([striscia(curva([(s * .215, .580), (s * .13, .475), (0, .415)], False, 8), .060)[0]], .008, cal, z - .001 + .002 * (s > 0), .002)
    sagomato([[(-.070, -.205), (.070, -.205), (.130, -.565), (-.010, -.565)]], .003, tel, z, .0010)
    ner = stoffa("nero", .16, .1)
    zc = pannello(rett(1.60, .105, .010), ner, .012, z, y=-.155, smusso=.004)
    sagomato([[(-.085, -.090), (.075, -.105), (.090, -.205), (-.070, -.220)]], .024, ner, z + .006, .010)
    for g, l in ((-118, .360), (-66, .330)):
        sagomato([spostata(rett(l, .085, .008), .02 + math.cos(math.radians(g)) * l / 2, -.17 + math.sin(math.radians(g)) * l / 2, g)], .008, ner, z + .004 + (.004 if g < -90 else 0), .003)
    piatta("KARATECA", KNEWAVE, 0, .160, z, 1.94, .340, pittura("nero", .10, lucido=0))
    for x, t in ((-.505, "moda donna"), (.560, "uomo")):
        piatta(t, KNEWAVE, x, -.370, z, .600 if x < 0 else None, .105, pittura("carminio", .06, lucido=0))
    piatta("·", KNEWAVE, .285, -.370, z, None, .026, pittura("carminio", .06, lucido=0))


@insegna("copertino_il_ritardo")
def f():
    """Cucina di casa: il tabellone delle partenze a palette, con mezz'ora di ritardo."""
    strada((3.2, 1.35))
    z = pannello(rett(2.92, 1.16, .03), plastica((.030, .034, .040), .5, .2), .070, .010, orlo=metallo("alluminio", .3, .2, .3), largo=.030, alto=.016, smusso=.006)
    pal, tag = plastica((.018, .018, .020), .55, .15), plastica((.003, .003, .003), .9, 0)
    def riga(t, y, w, h, passo, font, c, alt, x0=None):
        x = (x0 if x0 is not None else -passo * (len(t) - 1) / 2)
        for l in t:
            for s in (-1, 1):
                sagomato([rett(w, h / 2 - .002, .010)], .010, pal, z, .002, x, y + s * h / 4)
            if l != " ":
                piatta(l, font, x, y, z + .0104, None, alt * (1. if l not in "·" else .16), c, peso=700)
            scatola(w, .0050, .0014, tag, x, y, z + .0108, 0)
            x += passo
    cre, gia = pittura("panna", .03, lucido=.1), pittura("giallo", .03, lucido=.1)
    riga("IL RITARDO", .235, .252, .400, .272, OSWALD, cre, .285)
    pannello(rett(2.72, .200, .010), pal, .010, z, y=-.105, smusso=.002)
    piatta("cucina di casa", OSWALD, -1.280, -.105, z + .0108, None, .125, gia, ancora="s", peso=600)
    piatta("tavolo 7", OSWALD, 1.280, -.105, z + .0108, None, .125, cre, ancora="d", peso=600)
    riga("13:00", -.370, .118, .200, .128, OSWALD, cre, .125, -1.290)
    piatta("RITARDO", OSWALD, .300, -.370, z, None, .100, pittura("salmone", .03), peso=600)
    riga("30", -.370, .118, .200, .128, OSWALD, gia, .125, .660)
    piatta("min", OSWALD, .950, -.370, z, None, .080, gia, peso=600)
    for i in range(2):
        LUCI.append(sagomato([poligono(24, .030)], .006, luce("rosso" if i else "giallo", 1.4), z, .002, 1.180 + .100 * i, -.370))


@insegna("copertino_satellite_pizza")
def f():
    """Pizzeria: un satellite con la pizza al posto del corpo e il nome sui due pannelli solari."""
    strada((3.2, 1.1))
    alu, pan = metallo("alluminio", .25, .1, .2), liscio((.010, .030, .130), .14, .9, .05)
    tubo([(-.50, .050, .040), (.50, .050, .040)], .022, alu, morbido=False)
    for s, t, w in ((-1, "SATELLITE", .900), (1, "PIZZA", .800)):
        x = s * .945
        z = pannello(rett(1.03, .700, .012), alu, .030, .020, x=x, y=.050, smusso=.005)
        for i in range(6):
            for j in range(4):
                sagomato([rett(.158, .158, .006)], .0030, pan, z, .0008, x + (i - 2.5) * .166, .050 + (j - 1.5) * .166)
        piatta(t, RIGHTEOUS, x, .050, z + .0036, w, .270, pittura("panna", 0, lucido=.3))
    r = random.Random(4)
    bor = [((.375 + r.uniform(-.008, .008)) * math.cos(g), (.375 + r.uniform(-.008, .008)) * math.sin(g)) for g in (2 * math.pi * k / 70 for k in range(70))]
    z = pannello(spostata(bor, 0, .060), granuloso((.62, .36, .12), (.40, .17, .045), 16, .006, .6), .050, .040, smusso=.022)
    z = pannello(spostata([(x * .84, y * .84) for x, y in bor], 0, .060), granuloso((.50, .055, .020), (.62, .16, .04), 12, .004, .4), .003, z - .001, smusso=.001)
    for k in range(9):
        g, d_ = r.uniform(0, 6.28), .25 * math.sqrt(r.uniform(.05, 1))
        sagomato([curva([((.045 + r.uniform(-.012, .018)) * math.cos(q), (.040 + r.uniform(-.010, .016)) * math.sin(q)) for q in (2 * math.pi * i / 8 for i in range(8))], True, 5)], .0055 + .0005 * k, liscio(col("panna"), .35, .5), z, .003, d_ * math.cos(g), .060 + d_ * math.sin(g))
    for g in (20, 140, 262):
        sagomato([goccia(.10 * math.cos(math.radians(g)), .060 + .10 * math.sin(math.radians(g)), .110, .060, g + 40)], .004, pittura("verde", .05, lucido=.3), z + .0105, .0012)
    tubo([(0, .42, .050), (0, .490, .060)], .010, alu, morbido=False)
    z = pannello(rett(1.36, .165, .080), pittura("rosso", .10, lucido=.3), .016, .050, y=-.430, smusso=.005)
    piatta("pizze · calzoni", RIGHTEOUS, 0, -.430, z, 1.12, .105, pittura("panna", .03))


@insegna("corigliano_l_accendino")
def f():
    """Tabacchi: l'accendino di plastica arancione, coricato e acceso, col gas che si vede dentro."""
    strada((3.2, 1.35), alone=.22)
    y0 = -.170
    cro = metallo("cromo", .14, .1, .2)
    z = pannello(rett(2.16, .720, .16), liscio(col("arancio"), .10, 1., .05), .080, .012, x=-.375, y=y0, smusso=.034)
    q = [(-1.36, -.290), (.62, -.290)] + [(.62 - 1.98 * k / 40, .120 + .012 * math.sin(k * .5)) for k in range(41)]
    sagomato([[(x, y + y0) for x, y in q]], .0010, liscio((.62, .17, .030), .10, 1., .05), z - .0002, .0002)
    scatola(1.90, .030, .0010, liscio((.95, .62, .40), .12, .9, 0), -.390, y0 + .270, z, 0)
    pannello(rett(.080, .700, .02), plastica("nero", .4, .3), .086, .012, x=.735, y=y0, smusso=.010)
    pannello([(.770, y0 - .350), (1.160, y0 - .350), (1.160, y0 + .330), (.770, y0 + .350)], cro, .080, .012, smusso=.014)
    for i in range(3):
        for j in range(2):
            sagomato([ovale(.026, .040, 20)], .0010, liscio((.02, .02, .02), .8, 0), .0926, .0002, 1.080 - .090 * i, y0 + .200 - .120 * j)
    tornito([(.0, .0), (.118, .0), (.118, .070), (0, .070)], metallo("ferro", .4, .3, .3), 1.235, y0 - .190, .020, "Z", 40)
    for k in range(20):
        g = math.radians(18 * k)
        scatola(.018, .012, .072, metallo("acciaio", .3, .2, .3), 1.235 + .118 * math.cos(g), y0 - .190 + .118 * math.sin(g), .020, .002, 18 * k)
    scatola(.150, .050, .050, cro, 1.170, y0 + .130, .030, .008)
    fia = lambda k: [(1.245 + k * a, y0 + .115 + k * b) for a, b in curva([(0, 0), (.085, .055), (.105, .160), (.055, .300), (.030, .420), (.075, .560), (-.035, .470), (-.085, .330), (-.100, .180), (-.075, .055)], True, 8)]
    for k, (q_, c, f_) in enumerate(((1.12, "arancio", 1.3), (.86, "giallo", 1.7), (.48, "panna", 2.0))):
        LUCI.append(sagomato([fia(q_)], .010, luce(c, f_), .030 + .011 * k, .004))
    piatta("L'Accendino", OLEO, -.370, y0 + .060, z + .0012, 1.74, .330, pittura("panna", .03, lucido=.4))
    piatta("sali e tabacchi", OLEO, -.370, y0 - .195, z + .0012, .98, .115, pittura("panna", .03, lucido=.4))


@insegna("corsano_quarta_dimensione")
def f():
    """Parrucchiere: un cubo dentro un cubo fatto di tubi al neon, accanto al nome su due righe."""
    strada((3.2, 1.3), sole=.32, cielo=.36, esposizione=-.1, alone=.58, notte=True)
    z = pannello([(-1.46, -.52), (1.30, -.52), (1.46, -.36), (1.46, .52), (-1.30, .52), (-1.46, .36)], liscio((.012, .012, .020), .18, .7), .030, .010, smusso=.004)
    q = lambda l, dx, dy: [(-.940 + dx + sx * l, dy + sy * l) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, b, c, d = q(.300, -.065, -.065), q(.300, .085, .085), q(.135, -.030, -.030), q(.135, .040, .040)
    neon([p + p[:1] for p in (a, b)] + [[u, v] for u, v in zip(a, b)], col("acqua"), z + .026, .0080, forza=2.8)
    neon([p + p[:1] for p in (c, d)] + [[u, v] for u, v in zip(c, d)], col("fucsia"), z + .040, .0065, forza=2.8)
    neon([[u, v] for u, v in list(zip(a, c)) + list(zip(b, d))], col("azzurro"), z + .032, .0045, forza=2.0, sostegni=False)
    bia = luce("panna", .95)
    LUCI.append(piatta("QUARTA", POIRET, -.430, .235, z, None, .225, bia, ancora="s", grasso=.012))
    LUCI.append(piatta("DIMENSIONE", POIRET, -.430, -.065, z, 1.76, .225, bia, ancora="s", grasso=.012))
    LUCI.append(piatta("taglio · piega", MONT, -.430, -.345, z, None, .108, luce("fucsia", 1.0), ancora="s", peso=600))


@insegna("cutrofiano_71_metri_quadri")
def f():
    """Bar: la pianta del locale come la disegna il geometra, linee bianche su carta blu, col bancone e i tavolini."""
    strada((3.2, 1.35))
    z = pannello(rett(2.90, 1.18, .006), liscio((.030, .085, .240), .80, 0, .35), .008, .012, smusso=.001)
    for i in range(1, 29):
        scatola(.0025, 1.17, .0003, liscio((.060, .130, .310), .8, 0), -1.45 + .1 * i, 0, z, 0)
    for j in range(1, 12):
        scatola(2.88, .0025, .0003, liscio((.060, .130, .310), .8, 0), 0, -.59 + .1 * j, z + .0001, 0)
    bia, z = pittura("panna", .05, lucido=0), z + .0006
    muri = [spostata(rett(abs(x1 - x0) + .034, abs(y1 - y0) + .034, .001), (x0 + x1) / 2, (y0 + y1) / 2) for x0, y0, x1, y1 in ((-1.32, .47, 1.32, .47), (-1.32, -.36, -.10, -.36), (.28, -.36, 1.32, -.36), (-1.32, -.36, -1.32, .47), (1.32, -.36, 1.32, .47), (-.92, .47, -.92, .22), (-.92, -.02, -.92, -.36), (.98, .47, .98, .16), (.98, -.10, .98, -.36), (-1.32, .06, -1.16, .06))]
    sagomato(margine(muri, .0005, .0005, unione=True), .0008, bia, z, .0001)
    linea = lambda p, r_=.0035: tubo([(x, y, z + .001) for x, y in p], r_, bia, morbido=False)
    linea([(-.083, -.36), (-.083, -.54)])  # la porta aperta e il suo quarto di giro
    linea([(-.083 + .345 * math.sin(math.pi / 2 * k / 12), -.36 - .180 * math.cos(math.pi / 2 * k / 12)) for k in range(13)], .0022)
    linea([(-.92, -.02), (-1.13, .02)]); linea([(.98, -.10), (1.18, -.04)])
    linea([(-1.12 + .055 * math.cos(q), -.20 + .075 * math.sin(q)) for q in (2 * math.pi * k / 24 for k in range(25))])
    scatola(.13, .040, .0008, bia, -1.12, -.300, z, 0)
    linea([(-1.24, .16), (-1.24, .40), (-1.02, .40), (-1.02, .16), (-1.24, .16)]); linea([(-1.24, .16), (-1.02, .40)], .0022); linea([(-1.24, .40), (-1.02, .16)], .0022)
    for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)):                      # i fornelli
        linea([(1.085 + .115 * i + .040 * math.cos(q), .280 + .110 * j + .040 * math.sin(q)) for q in (2 * math.pi * k / 20 for k in range(21))])
    linea([(1.10, -.24), (1.24, -.24), (1.24, -.31), (1.10, -.31), (1.10, -.24)])
    piatta("71", MONT, .030, .275, z, None, .240, bia, peso=800)
    piatta("METRI QUADRI", MONT, .030, .010, z, 1.68, .200, bia, peso=800)
    piatta("espressino · cornetti", MONT, .030, -.210, z, 1.24, .102, pittura("giallo", .05, lucido=0), peso=600)
    for x in (-1.32, 1.32):
        linea([(x, -.47), (x, -.55)], .0022)
    linea([(-1.32, -.51), (-.45, -.51)], .0022); linea([(.55, -.51), (1.32, -.51)], .0022)


@insegna("cutrofiano_casa_del_fischio")
def f():
    """Regali: il fischietto rosso dell'arbitro, coricato, col nome sul becco e la pallina dentro."""
    strada((3.2, 1.35))
    a = fusa([(-1.45, .02), (-1.45, .46), (.95, .46), (.95, .0), (.3, -.05), (-.6, .02)], spostata(poligono(80, .520), .780, -.055), tondo=.035)
    b = [(.130, .60), (.330, .60), (.420, .300), (.330, .262), (.130, .262)]
    z = pannello(a, plastica("rosso", .08, 1.), .100, .012, smusso=.032)
    sagomato(dentro([b], max(margine([a], -.004, .003), key=len)), .0012, liscio((.055, .008, .006), .7, 0), z - .001, .0003)
    sagomato([striscia([(.110, .262), (.110, .43)], .030)[0]], .012, plastica("rosso", .08, 1.), z - .004, .004)
    sagomato([poligono(70, .400), poligono(70, .370)[::-1]], .008, plastica("carminio", .1, .9), z - .002, .003, .780, -.055)
    borchia(.330, .305, z - .030, .068, vero("coated_pine_02", .2, tinge=(.72, .50, .26), forza=.5, luce=1.2))
    acc = metallo("cromo", .1, .1, .2)
    tubo([(1.300 + .105 * math.cos(q), .270 + .105 * math.sin(q), .060) for q in (2 * math.pi * k / 30 for k in range(30))], .013, acc, True, False)
    tubo([(1.400, .290, .066), (1.460, .420, .05), (1.380, .590, .04), (1.200, .600, .04), (1.160, .500, .05), (1.300, .400, .05)], .015, stoffa("blu", .06, .1), True)
    piatta("Casa del Fischio", PAYTONE, -.680, .245, z, 1.42, .250, pittura("panna", .02, lucido=.5))
    piatta("idee regalo", PAYTONE, .780, -.055, z, .640, .130, pittura("giallo", .02, lucido=.5))


@insegna("cutrofiano_offline")
def f():
    """Elettronica: il filo con la spina staccata dalla presa, e il nome spento sopra."""
    strada((3.2, 1.3))
    gri = pittura("ardesia", .12, lucido=.3)
    scritta("OFFLINE", AUDIO, 0, .270, 0, 2.60, .400, gri, d=.045, stacco=.018, distanziali=metallo("acciaio"), smusso=.004)
    ner, bia, ott = plastica("nero", .35, .4), plastica("panna", .3, .5), metallo("ottone", .18, .1, .2)
    y = -.170
    tubo([(-1.46, y - .14, .030), (-1.20, y - .15, .032), (-1.00, y + .03, .036), (-.80, y + .05, .040), (-.62, y, .046), (-.50, y, .046)], .024, ner)
    tubo([(1.46, y + .10, .030), (1.22, y + .12, .032), (1.02, y - .05, .036), (.82, y - .06, .040), (.66, y, .046), (.54, y, .046)], .024, bia)
    sagomato([[(-.54, y - .040), (-.38, y - .110), (-.17, y - .125), (-.17, y + .125), (-.38, y + .110), (-.54, y + .040)]], .060, ner, .018, .018)
    for d_ in (-.062, 0, .062):
        tubo([(-.17, y + d_, .050), (-.015, y + d_, .050)], .0145, ott, morbido=False)
    sagomato([[(.17, y - .135), (.40, y - .125), (.57, y - .045), (.57, y + .045), (.40, y + .125), (.17, y + .135)]], .064, bia, .016, .018)
    for d_ in (-.062, 0, .062):
        sagomato([rett(.060, .026, .008)], .0010, liscio((.02, .02, .02), .8, 0), .0806, .0002, .215, y + d_)
    z = pannello(rett(1.34, .165, .030), gri, .014, .010, y=-.450, smusso=.004)
    piatta("elettronica · casa", AUDIO, 0, -.450, z, 1.12, .098, pittura("panna", .05))


@insegna("cutrofiano_virgola_frutta")
def f():
    """Fruttivendolo: fra le due parole la virgola è una banana, sulla cassetta verde a listelli."""
    strada((3.2, 1.25))
    ver = pittura("verde", .38, legno=True)
    for i in range(4):
        z = pannello(rett(2.88, .235, .010), ver, .026, .024, y=.375 - .250 * i, smusso=.005)
    for x in (-1.34, 1.34):
        scatola(.090, 1.02, .020, vero("rough_wood", .6, tinge=(.40, .28, .15), forza=.6, luce=1.3), x, 0, .008, .004)
    cre = pittura("panna", .16, lucido=.1)
    piatta("Virgola", LILITA, -.640, .115, z, 1.24, .370, cre)
    piatta("Frutta", LILITA, .860, .115, z, .98, .330, cre)
    piatta("frutta · verdura", LILITA, .0, -.355, z, 1.16, .125, pittura("giallo", .10))
    fuori = curva([(.160, .330), (.240, .315), (.300, .190), (.290, .020), (.200, -.130), (.060, -.215)], False, 10)
    dentro_ = curva([(.055, -.195), (.120, -.080), (.150, .050), (.150, .190), (.135, .300)], False, 10)
    ban = fuori + dentro_
    sagomato([ban[::-1] if area(ban) < 0 else ban], .070, liscio((.86, .58, .055), .35, .4, .1), z - .002, .030)
    sagomato([[(.130, .300), (.168, .312), (.172, .395), (.128, .392)]], .040, liscio((.34, .30, .05), .5, .2), z + .010, .010)
    sagomato([poligono(12, .022)], .034, pittura("cacao", 0), z + .012, .008, .060, -.205)
    for p in ([(.232, .280), (.268, .170), (.258, .020), (.190, -.100), (.100, -.175)],):
        tubo([(x, y, z + .066) for x, y in p], .0040, liscio((.55, .36, .04), .5, .2))


@insegna("galatone_la_graffetta")
def f():
    """Cartoleria: una graffetta di ferro lunga tre metri, che tiene il biglietto col nome."""
    strada((3.2, 1.25))
    z = pannello(rett(2.36, .60, .004), liscio(col("giallo"), .85, 0, .15), .006, .014, y=-.050, smusso=.001)
    for i in range(5):
        scatola(2.30, .0035, .0004, pittura("ocra", 0, lucido=0), 0, .150 - .110 * i, z, 0)
    def tratto(x0, x1, y, zz, n=2):
        return [(x0 + (x1 - x0) * k / n, y, zz) for k in range(n + 1)]
    def arco(cx, y0, y1, verso, z0, z1, n=16):
        cy, r_ = (y0 + y1) / 2, abs(y1 - y0) / 2
        g0 = 90 if y0 > y1 else -90
        return [(cx + verso * r_ * math.sin(math.pi * k / n), cy + r_ * math.sin(math.radians(g0)) * math.cos(math.pi * k / n), z0 + (z1 - z0) * k / n) for k in range(1, n)]
    p = tratto(-.86, 1.00, .300, .052) + arco(1.00, .300, -.400, 1, .052, .052) + tratto(1.00, -1.00, -.400, .052) + arco(-1.00, -.400, .520, -1, .052, .048) + tratto(-1.00, .94, .520, .048) + arco(.94, .520, -.520, 1, .048, .048) + tratto(.94, -.60, -.520, .048)
    tubo(p, .0215, metallo("cromo", .13, .05, .15), morbido=False)
    ner = pittura("notte", .05, lucido=0)
    piatta("La Graffetta", CAVEAT, 0, .050, z + .0006, 1.72, .360, ner, peso=700)
    piatta("cartoleria · scuola", CAVEAT, 0, -.245, z + .0006, 1.16, .125, pittura("carminio", .05, lucido=0), peso=700)


@insegna("galatone_moka_moka_moka")
def f():
    """Bar: tre caffettiere di alluminio in fila sulla fascia rossa, una per ogni parola."""
    strada((3.2, 1.45))
    chi, med, scu, ner = liscio((.66, .68, .70), .25, .7, .15), liscio((.44, .46, .48), .25, .7, .15), liscio((.25, .265, .28), .25, .7, .15), plastica("nero", .25, .6)
    for i in range(3):
        x0 = (i - 1) * .930
        def fac(p, m, z, d):
            sagomato([[(x0 + a, b) for a, b in p]], d, m, z, .004)
        tubo([(x0 - .150, .560, .050), (x0 - .330, .560, .055), (x0 - .345, .420, .055), (x0 - .300, .290, .055)], .024, ner, morbido=False)
        for (xa, ya, xb, yb) in ((.190, -.010, .150, .230), (.150, .275, .200, .600)):
            fac([(-xa, ya), (-xa * .45, ya), (-xb * .45, yb), (-xb, yb)], med, .014, .058)
            fac([(xa * .45, ya), (xa, ya), (xb, yb), (xb * .45, yb)], scu, .014, .058)
            fac([(-xa * .45, ya), (xa * .45, ya), (xb * .45, yb), (-xb * .45, yb)], chi, .018, .064)
        sagomato([rett(.350, .052, .012)], .072, med, .012, .008, x0, .252)
        fac([(.180, .520), (.285, .612), (.200, .612)], scu, .016, .040)
        fac([(-.205, .600), (.205, .600), (.060, .655), (-.060, .655)], med, .016, .056)
        sagomato([rett(.070, .055, .018)], .050, ner, .018, .012, x0, .672)
        borchia(x0 - .110, .110, .072, .013, metallo("ottone"))
    z = pannello(rett(2.90, .580, .03), pittura("rosso", .16, lucido=.5), .100, .010, y=-.270, filo=pittura("panna", .05), dentro=.026, spesso=.007, smusso=.008)
    piatta("MOKA MOKA MOKA", LIMELIGHT, 0, -.200, z, 2.60, .250, pittura("panna", .06))
    piatta("espressino · cornetti", LIMELIGHT, 0, -.425, z, 1.26, .110, pittura("giallo", .05))


@insegna("galatone_polo_nord")
def f():
    """Alimentari: un igloo di blocchi di ghiaccio, con l'ingresso scuro e il nome in blu."""
    strada((3.2, 1.35))
    r = random.Random(3)
    cup = lunetta(2.88, 1.14, 90)
    pannello(max(margine([cup], -.012, .003), key=len), liscio((.46, .60, .70), .6, .2, 0), .056, .010, smusso=.004)
    ghi = [liscio(c, .45, .4, .1) for c in ((.72, .80, .86), (.66, .76, .84), (.78, .84, .88))]
    y, riga = -.570, 0
    for h in (.225, .215, .205, .190, .170, .140):
        x, w = -1.55 + (.17 if riga % 2 else 0), .345
        while x < 1.5:
            for b in dentro([[(x + .006, y + .006), (x + w - .006, y + .006), (x + w - .006, y + h - .006), (x + .006, y + h - .006)]], cup):
                if abs(area(b)) > .004:
                    sagomato([b], .050 + r.uniform(0, .003), ghi[r.randrange(3)], .024, .007)
            x += w
        y, riga = y + h, riga + 1
    arco = lambda q: [(.985 - .300 * q, -.570)] + [(.985 - .300 * q * math.cos(math.pi * k / 24), -.330 + .270 * q * math.sin(math.pi * k / 24)) for k in range(25)] + [(.985 + .300 * q, -.570)]
    sagomato([arco(1.)[::-1]], .110, ghi[0], .020, .016)
    sagomato([arco(.70)[::-1]], .0012, liscio((.015, .035, .070), .8, 0), .1306, .0002)
    blu = pittura("blu", .05, lucido=.3)
    piatta("Polo Nord", LILITA, -.200, .165, .0776, 1.68, .345, blu)
    piatta("salumi · formaggi · pane", LILITA, -.360, -.180, .0776, 1.78, .145, pittura("bordeaux", .05, lucido=.3))

@insegna("gallipoli_la_navicura")
def f():
    """Ristorante: un disco volante di lamiera cromata, con la cupola di vetro e il raggio che illumina il motto."""
    strada((3.2, 1.4), alone=.14)
    rag = sagomato([[(-.42, -.18), (.42, -.18), (.86, -.60), (-.86, -.60)]], .006, luce("limone", .42), .012, .001)
    LUCI.append(rag)
    pannello([(x, y) for x, y in spostata(ovale(.60, .46, 80, .9), 0, .150) if y > .05], liscio((.36, .62, .70), .06, 1., .05), .060, .014, smusso=.026)
    sagomato([curva([(-.46, .26), (-.36, .43), (-.20, .52), (-.24, .45), (-.36, .34)], True, 6)], .0010, liscio((.85, .93, .95), .1, .8, 0), .0750, .0002)
    acc = metallo("alluminio", .20, .1, .15)
    pannello(ovale(1.46, .325, 140, .92), acc, .080, .012, y=-.030, smusso=.030)
    z = pannello(ovale(1.18, .235, 120, .85), pittura("carminio", .10, lucido=.7), .012, .090, y=-.015, orlo=acc, largo=.016, alto=.010, smusso=.004)
    piatta("La Navicella", RIGHTEOUS, 0, -.010, z, 1.76, .310, pittura("panna", .04))
    LUCI.extend(borchia(1.335 * math.cos(g), -.030 + .285 * math.sin(g), .092, .026, luce(("giallo", "verde", "rosso")[k % 3], 1.9)) for k, g in enumerate(math.radians(-168 + 26 * i) for i in range(7)) if abs(math.cos(g)) > .5)
    tubo([(0, .55, .04), (0, .640, .04)], .008, acc, morbido=False)
    LUCI.append(borchia(0, .650, .040, .024, luce("rosso", 2.0)))
    piatta("cucina salentina", RIGHTEOUS, 0, -.475, .0190, 1.16, .120, pittura("nero", 0, lucido=0))


@insegna("gallipoli_la_pella")
def f():
    """Regali: la collana di perle posata sul velluto dell'espositore, a due giri, attorno al nome."""
    strada((3.2, 1.3))
    vel = stoffa("petrolio", .10, .1)
    pannello(rett(2.90, 1.10, .20), vero("lacquered_cherry_wood", .9, 90, tinge=(.24, .09, .04), forza=.6, luce=1.2), .040, .010, smusso=.012)
    z = pannello(rett(2.78, .98, .15), vel, .014, .048, smusso=.010)
    per, ott = liscio((.80, .76, .70), .10, 1., 0), metallo("oro", .15, 0, .1)
    for fuori, giu, r_, passo in ((1.24, .815, .036, .074), (1.10, .640, .029, .060)):
        p = curva([(-fuori, .400), (-fuori * .93, .400 - giu * .52), (-fuori * .60, .400 - giu * .90), (0, .400 - giu * 1.02), (fuori * .60, .400 - giu * .90), (fuori * .93, .400 - giu * .52), (fuori, .400)], False, 20)
        q = list(O.perle([p], passo))
        for i, (x, y, _) in enumerate(q):
            borchia(x, y, z + .010, r_ * (1 + .30 * math.sin(math.pi * i / (len(q) - 1)) ** 4), per)
    for s in (-1, 1):
        sagomato([ovale(.085, .034, 30)], .016, ott, z, .006, s * 1.165, .415)
    piatta("La Perla", PARISIENNE, 0, .165, z + .0006, 1.42, .440, pittura("panna", .02, lucido=.2), grasso=.007)
    piatta("idee regalo", PLAYFAIR, 0, -.120, z + .0006, .74, .115, pittura("oro", .02, lucido=.3), peso=700)


@insegna("leuca_foresta_nera")
def f():
    """Alimentari: la fetta lunga di torta, col pan di Spagna al cacao, la panna, le amarene e i ciuffi sopra."""
    strada((3.2, 1.4))
    r = random.Random(20)
    pan_, cac = liscio((.80, .74, .64), .45, .3, .05), granuloso((.115, .045, .020), (.055, .020, .010), 40, .010, .9)
    ros = liscio((.33, .012, .022), .08, 1., 0)
    def strato(y0, y1, m, d, mosso=.006, z=.014):
        xs = [-1.42 + 2.84 * k / 60 for k in range(61)]
        return pannello([(x, y0 + r.uniform(-mosso, mosso)) for x in xs] + [(x, y1 + r.uniform(-mosso, mosso)) for x in xs[::-1]], m, d, z, smusso=.010)
    strato(-.480, -.330, cac, .070)
    strato(-.340, -.250, pan_, .074, .010)
    for k in range(13):
        borchia(-1.30 + .217 * k + r.uniform(-.03, .03), -.292, .074, r.uniform(.034, .044), ros)
    z = strato(-.255, .185, cac, .072)
    strato(.180, .300, pan_, .078, .008)
    for k in range(11):                                                # colature e ciuffi
        x = -1.30 + .26 * k
        sagomato([goccia(x + .10, .215, r.uniform(.07, .12), .070, -90)], .070, pan_, .018, .010)
        for j, (q, y) in enumerate(((.110, .315), (.086, .372), (.056, .418))):
            sagomato([spostata([(q * (1 + .12 * math.cos(9 * g)) * math.cos(g), q * .52 * (1 + .12 * math.cos(9 * g)) * math.sin(g)) for g in (2 * math.pi * i / 72 for i in range(72))], x, y)], .070 + .006 * j, pan_, .014, .016)
        if k % 2 == 0:
            borchia(x, .470, .060, .056, ros)
            tubo([(x, .515, .060), (x + .02, .570, .062), (x + .055, .610, .064)], .0065, pittura("oliva", 0))
    pannello(rett(2.94, .070, .034), liscio(col("bianco"), .12, .9, .1), .110, .010, y=-.515, smusso=.012)
    piatta("Foresta Nera", GOTICO, 0, -.030, z, 2.10, .305, pittura("panna", .03, lucido=.2))
    piatta("alimentari · casa", GOTICO, 0, -.408, .0852, 1.20, .128, pittura("panna", .03, lucido=.2))


@insegna("maglie_la_trombeddiera")
def f():
    """Ristorante: la tromba lunga dell'araldo, con appeso il drappo rosso frangiato."""
    strada((3.2, 1.35))
    ott = metallo("ottone", .16, .1, .15)
    y0, z0 = .400, .080
    tornio_x([(0, -1.47), (.050, -1.465), (.034, -1.43), (.014, -1.39), (.016, -1.32), (.020, -1.30), (.020, .50), (.026, .80), (.044, 1.08), (.076, 1.28), (.130, 1.41), (.175, 1.468), (.170, 1.470), (.120, 1.42), (.060, 1.28), (0, 1.20)], ott, 0, y0, z0, 1., 60)
    for x in (-1.10, -.30, .56):
        tornio_x([(.020, -.05), (.034, -.03), (.040, 0), (.034, .03), (.020, .05)], ott, x, y0, z0, 1., 40)
    ros = stoffa("bordeaux", .22, .15)
    xs = [-1.08 + 1.94 * k / 60 for k in range(61)]
    giu = lambda x: -.430 - .080 * abs(((x + 1.08) / (1.94 / 3)) % 1 * 2 - 1)
    onda_ = lambda x: .004 * math.sin(6 * x)
    a = [(x, giu(x)) for x in xs] + [(x, .345 + onda_(x)) for x in xs[::-1]]
    z = pannello(a, ros, .008, .040, smusso=.002)
    q = max(margine([a], -.030, .003), key=len)
    sagomato([q, max(margine([a], -.044, .003), key=len)[::-1]], .0010, stoffa("ocra", .2, .1), z, .0002)
    for k in range(70):                                                # la frangia
        x = -1.07 + 1.92 * k / 69
        tubo([(x, giu(x) + .004, .044), (x + .002, giu(x) - .055, .042)], .0062, stoffa("ocra", .2, .1), morbido=False)
    for k in range(9):
        x = -1.02 + .228 * k
        tubo([(x, .330, .046), (x - .010, .385, .108), (x, y0 + .026, .080), (x + .010, .385, .052), (x, .330, .046)], .0062, stoffa("ocra", .2, .1))
    for x, l in ((1.00, .34), (1.08, .27)):                            # le nappe
        tubo([(x - .06, y0, .100), (x, y0 - .10, .100), (x, y0 - l, .100)], .008, stoffa("ocra", .2, .1))
        tornito([(0, .02), (.022, .012), (.026, -.01), (.020, -.03), (.034, -.13), (0, -.13)], stoffa("ocra", .2, .1), x, y0 - l, .100)
    oro = stoffa("giallo", .2, .1)
    piatta("La", PLAYFAIR, -.110, .235, z + .001, None, .125, oro, peso=800)
    piatta("Trombettiera", PLAYFAIR, -.110, .020, z + .001, 1.72, .300, oro, peso=800)
    piatta("cucina salentina", PLAYFAIR, -.110, -.255, z + .001, 1.00, .115, stoffa("panna", .2, .1), peso=700)


@insegna("melpignano_temporale")
def f():
    """Fioraio: un ombrello aperto a fiori, largo quanto la vetrina, col nome sulla cupola."""
    strada((3.2, 1.45))
    kx, base = 1.43, -.140
    n = 6
    cupola = lambda t: (kx * math.cos(t), base + .660 * math.sin(t))
    orlo_ = []
    for k in range(n):                                                 # gli smerli fra una stecca e l'altra
        a, b = -kx + 2 * kx * k / n, -kx + 2 * kx * (k + 1) / n
        orlo_ += [(a + (b - a) * i / 10, base + .085 * math.sin(math.pi * i / 10)) for i in range(10)]
    a = orlo_ + [cupola(math.pi * k / 80) for k in range(81)]
    tel = pittura("viola", .10, lucido=.35)
    z = pannello(a, tel, .050, .030, smusso=.018)
    for k in range(1, n):
        x = -1 + 2 * k / n
        p = [(kx * x * math.sin(math.pi / 2 * t), base + .660 * math.cos(math.pi / 2 * t)) for t in (i / 14 for i in range(15))]
        tubo([(px, py, z - .002) for px, py in p], .0045, pittura("notte", .05), morbido=False)
    acc, leg = metallo("acciaio", .2, .1, .2), vero("lacquered_cherry_wood", .4, tinge=(.42, .18, .07), forza=.6, luce=1.3)
    tornito([(0, .06), (.008, .05), (.014, .0), (.020, -.03), (0, -.03)], acc, 0, .555, .055)
    tubo([(0, -.05, .030), (0, -.330, .030)], .012, acc, morbido=False)
    tubo([(0, -.330, .030), (0, -.480, .030), (.005, -.560, .030), (.055, -.605, .030), (.110, -.575, .030), (.118, -.520, .030)], .021, leg)
    r, i, messi = random.Random(15), 0, []
    for _ in range(400):
        x, y = r.uniform(-1.36, 1.36), r.uniform(-.10, .48)
        if i > 25:
            break
        if (abs(x) < .93 and -.12 < y < .330) or any(math.dist(m, (x, y)) < .125 for m in messi) or not nel_pieno(x, y, [max(margine([a], -.075, .003), key=len)]):
            continue
        O.fiore(x, y, r.uniform(.036, .058), pittura(("rosa", "panna", "giallo", "fucsia")[i % 4], .05), pittura("ocra", .05), z + .0004, 6)
        i += 1
        messi.append((x, y))
    piatta("Temporale", PACIFICO, 0, .160, z + .0010, 1.62, .400, pittura("panna", .04))
    zz = pannello(rett(1.20, .190, .090), pittura("panna", .10), .014, .046, y=-.330, smusso=.005)
    piatta("fiori · piante", LECKERLI, 0, -.330, zz, .94, .135, pittura("viola", .04))


@insegna("nardo_la_catena_di_montaggio")
def f():
    """Pizzeria: il nastro trasportatore coi rulli, e la pizza che si fa un pezzo alla volta."""
    strada((3.2, 1.4))
    gia, ner, acc = pittura("giallo", .28, lucido=.3), plastica("nero", .6, .1), metallo("acciaio", .25, .2, .3)
    z = pannello(rett(2.90, .400, .012), gia, .030, .012, y=.415, smusso=.005)
    b = spostata(rett(2.90, .400, .012), 0, .415)
    for s in (-1, 1):
        for k in range(3):
            x = s * (1.235 + .110 * k)
            sagomato(dentro([[(x - .030 - .10, .20), (x + .026 - .10, .20), (x + .026 + .10, .63), (x - .030 + .10, .63)]], b), .0008, pittura("nero", .2), z, .0001)
    piatta("LA CATENA DI MONTAGGIO", BEBAS, 0, .415, z, 2.14, .262, pittura("nero", .14, lucido=.1))
    sagomato([rett(2.90, .330, .160), rett(2.846, .276, .134)[::-1]], .110, ner, .010, .004, 0, -.350)
    for s in (-1, 1):
        tornito([(0, .100), (.022, .100), (.026, .090), (.090, .090), (.124, .084), (.128, .070), (.128, 0)], acc, s * 1.285, -.350, .010, "Z", 50)
    z = pannello(rett(2.20, .200, .010), pittura("petrolio", .22, lucido=.3), .070, .012, y=-.350, smusso=.005)
    piatta("pizze · calzoni", BEBAS, 0, -.350, z, 1.10, .125, pittura("panna", .06))
    for s in (-1, 1):
        for g in range(0, 360, 60):
            borchia(s * 1.285 + .070 * math.cos(math.radians(g)), -.350 + .070 * math.sin(math.radians(g)), .100, .010, ner)
    r = random.Random(6)
    cro, sal, moz, bas = granuloso((.66, .42, .17), (.48, .25, .08), 16, .005, .6), granuloso((.52, .055, .020), (.62, .15, .04), 12, .003, .4), liscio(col("panna"), .35, .5), pittura("verde", .05, lucido=.3)
    for k in range(5):
        x, y, q = -1.16 + .58 * k, .012, .178
        zz = .014
        bor = [((q + r.uniform(-.004, .004)) * math.cos(g), (q + r.uniform(-.004, .004)) * math.sin(g)) for g in (2 * math.pi * i / 50 for i in range(50))]
        zz = pannello(spostata(bor, x, y), cro, .046, zz, smusso=.018)
        if k > 0:
            zz = pannello(spostata([(a * .82, c * .82) for a, c in bor], x, y), sal, .003, zz - .001, smusso=.001)
        if k > 1:
            for _ in range(6):
                g, d_ = r.uniform(0, 6.28), .115 * math.sqrt(r.uniform(.05, 1))
                sagomato([curva([((.024 + r.uniform(-.006, .008)) * math.cos(p), (.022 + r.uniform(-.006, .008)) * math.sin(p)) for p in (2 * math.pi * i / 7 for i in range(7))], True, 5)], .005, moz, zz, .002, x + d_ * math.cos(g), y + d_ * math.sin(g))
        if k > 2:
            for g in (30, 150, 270):
                sagomato([goccia(x + .03 * math.cos(math.radians(g)), y + .03 * math.sin(math.radians(g)), .075, .044, g + 30)], .004, bas, zz + .005, .0010)
        if k == 4:                                                     # l'ultima è già tagliata
            for g in (0, 60, 120):
                sagomato([spostata(rett(2 * q + .01, .007, .001), x, y, g)], .0010, pittura("cacao", 0), zz + .010, .0002)


@insegna("nardo_il_movente")
def f():
    """Colazioni: la scena del delitto, col nastro giallo, la sagoma di gesso del cornetto e il cartellino numero uno."""
    strada((3.2, 1.35))
    z = pannello(rett(2.86, 1.12, .015), granuloso((.075, .078, .082), (.040, .042, .045), 60, .004, .9), .024, .010, smusso=.004)
    ges = pittura("panna", .30, lucido=0)
    cor = lettere(figura="croissant", larg=.50, tondo=.004)
    esterna, interna = (max(margine(cor, q, .012, unione=True), key=lambda a: abs(area(a))) for q in (.036, .020))
    sagomato([spostata(esterna, .960, -.340), spostata(interna, .960, -.340)[::-1]], .0008, ges, z, .0001)
    zc = pannello(spostata([(-.105, -.090), (.105, -.090), (.075, .100), (-.075, .100)], .400, -.360), pittura("giallo", .06), .012, z, smusso=.003)
    piatta("1", BEBAS, .400, -.355, zc, None, .125, pittura("nero", .03))
    piatta("colazioni · centrifugati", BEBAS, -.640, -.390, z, 1.32, .125, ges)
    gia, ner = plastica("giallo", .30, .4), plastica("nero", .4, .2)
    def nastro_(p0, p1, h, z0, sc=None):
        g, l = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])), math.dist(p0, p1)
        cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        zz = pannello(rett(l, h, .002), gia, .003, z0, x=cx, y=cy, gradi=g, smusso=.0008)
        fondo_ = spostata(rett(l, h, .002), cx, cy, g)
        for k in range(int(l / .13) + 1):
            x = -l / 2 + .13 * k
            for s in (-1, 1):
                sagomato(dentro([spostata([(x, s * (h / 2 - .045)), (x + .065, s * (h / 2 - .045)), (x + .095, s * h / 2), (x + .030, s * h / 2)][::s], cx, cy, g)], fondo_), .0006, ner, zz, .0001)
        return zz, g, cx, cy
    nastro_((-1.49, .06), (1.49, .50), .170, z + .010)
    zz, g, cx, cy = nastro_((-1.49, .270), (1.49, .130), .420, z + .020)
    piatta("IL MOVENTE", BEBAS, cx, cy, zz + .0006, 1.80, .270, ner, gradi=g)


@insegna("portocesareo_box_e_gomme")
def f():
    """Bar dell'autofficina: mezza gomma da camion, coi tasselli e le lettere bianche in rilievo sul fianco."""
    strada((3.2, 1.45))
    y0, kx, ky = -.555, 1.0, .80
    pt = lambda q, g: (q * kx * math.cos(g), y0 + q * ky * math.sin(g))
    arco = lambda q, n=80: [pt(q, math.pi * k / n) for k in range(n + 1)]
    gom, piu = liscio((.030, .030, .032), .62, .1, .45), liscio((.022, .022, .024), .75, .05, .5)
    for k in range(38):                                                # i tasselli del battistrada
        a, b = math.pi * (k + .10) / 38, math.pi * (k + .86) / 38
        sagomato([[pt(1.33, a), pt(1.475, a), pt(1.475, b), pt(1.33, b)]], .100 if k % 2 else .090, piu, .012, .012)
    z = pannello(arco(1.40) + arco(.66)[::-1], gom, .090, .014, smusso=.020)
    for q in (1.345, .745):
        sagomato([arco(q) + arco(q - .014)[::-1]], .006, gom, z - .001, .002)
    acc = metallo("alluminio", .25, .2, .3)
    sagomato([arco(.665) + arco(.600)[::-1]], .080, acc, .016, .012)
    pannello([pt(.61, math.pi * k / 60) for k in range(61)], metallo("acciaio", .35, .3, .5), .030, .014, smusso=.004)
    def giro(q):
        return lambda x, y: ((q + y / ky) * kx * math.sin(x / q), (q + y / ky) * ky * math.cos(x / q) - q * ky)
    bia = pittura("panna", .20, lucido=.1)
    piatta("BOX E GOMME", ANTON, 0, y0 + 1.045 * ky, z, 2.52, .330, bia, piega=giro(1.045), spazio=.05)
    zz = pannello(rett(1.02, .170, .020), pittura("rosso", .15, lucido=.4), .016, .046, y=-.445, smusso=.004)
    piatta("colazioni · aperitivi", ANTON, 0, -.445, zz, .86, .105, bia)
    for g in (30, 60, 90, 120, 150):
        x, y = pt(.46, math.radians(g))
        borchia(x, y, .045, .026, acc)


@insegna("salice_viti_e_chiovi")
def f():
    """Ferramenta: il pannello forato dell'officina, con una vite e un chiodo lunghi due metri e mezzo appesi ai ganci."""
    strada((3.2, 1.4))
    z = pannello(rett(2.90, 1.20, .02), pittura("salvia", .15, lucido=.15), .020, .010, orlo=metallo("alluminio", .3, .2, .3), largo=.022, alto=.012, smusso=.004)
    buchi = []
    for i in range(24):
        for j in range(10):
            x, y = (i - 11.5) * .118, (j - 4.5) * .118
            if not (abs(x) < 1.16 and abs(y + .010) < .20) and not (abs(x) < .72 and -.27 < y < -.14):
                buchi.append(spostata(poligono(10, .0145), x, y))
    for k in range(0, len(buchi), 40):
        sagomato(buchi[k:k + 40], .0006, liscio((.05, .06, .05), .9, 0), z, .0001)
    acc, ott = metallo("acciaio", .20, .1, .2), metallo("ottone", .20, .1, .2)
    y1, zz = .390, z + .075
    prof = [(0, -1.32), (.125, -1.315), (.135, -1.295), (.060, -1.20), (.052, -1.18), (.052, -.72)]
    x = -.72
    while x < 1.10:
        q = 1 - .30 * max(0, (x - .70) / .40)
        prof += [(.046 * q, x), (.078 * q, x + .030), (.046 * q, x + .046)]
        x += .058
    prof += [(.030, 1.15), (0, 1.32)]
    tornio_x(prof, ott, 0, y1, zz, 1., 50)
    y2 = -.455
    tornio_x([(0, -1.33), (.110, -1.328), (.116, -1.312), (.105, -1.296), (.040, -1.286), (.036, -1.26), (.036, 1.12), (.026, 1.20), (0, 1.33)], acc, 0, y2, z + .055, 1., 50)
    gan = metallo("ferro", .3, .2, .3)
    for x, y, q in ((-.95, y1, .056), (.55, y1, .078), (-.95, y2, .040), (.75, y2, .040)):
        tubo([(x, y - q - .030, z), (x, y - q - .034, zz + .02), (x, y - q - .010, zz + .075), (x, y - q + .035, zz + .080)], .010, gan)
    ner = pittura("bosco", .10, lucido=.2)
    piatta("VITI E CHIOVI", ALFA, 0, .055, z, 2.14, .270, ner)
    piatta("ferramenta · casalinghi", ALFA, 0, -.205, z, 1.34, .108, pittura("carminio", .08))


@insegna("salice_fa_diesis")
def f():
    """Strumenti musicali: un pezzo di manico di chitarra, col palissandro, i tasti, le corde e le lettere di madreperla."""
    strada((3.2, 1.2))
    pannello(rett(2.92, .98, .012), pittura("crema", .12, lucido=.5), .060, .010, smusso=.010)
    z = pannello(rett(2.92, .930, .008), vero("dark_wood", 1.1, 90, tinge=(.12, .062, .036), forza=.45, luce=1.15), .012, .068, smusso=.003)
    acc, bro = metallo("cromo", .15, .05, .15), metallo("ottone", .25, .1, .2)
    for x in (-1.36, -.985, -.630, -.295, .020, .320, .600, .865, 1.115, 1.350):
        tubo([(x, -.462, z), (x, .462, z)], .0105, acc, morbido=False)
    mad = liscio((.70, .74, .72), .10, 1., .05)
    piatta("Fa Diesis", SANSITA, .060, .070, z + .0004, 1.94, .400, mad)
    piatta("strumenti · corde", SANSITA, .060, -.270, z + .0004, 1.06, .120, mad)
    d_, w = .062, .024                                                 # il diesis, intarsiato al primo tasto
    x, y = -1.172, .070
    for s in (-1, 1):
        sagomato([[(x + s * d_ - w / 2, y - .205 + s * .012), (x + s * d_ + w / 2, y - .205 + s * .012), (x + s * d_ + w / 2, y + .205 + s * .012), (x + s * d_ - w / 2, y + .205 + s * .012)]], .0009, mad, z + .0004, .0001)
        sagomato([[(x - .125, y + s * .075 - .050), (x + .125, y + s * .075 - .005), (x + .125, y + s * .075 + .045), (x - .125, y + s * .075)]], .0009, mad, z + .0014, .0001)
    for i in range(6):
        yy = -.395 + .158 * i
        tubo([(-1.47, yy, z + .034), (1.47, yy, z + .034)], .0060 - .0007 * i, bro if i < 3 else acc, morbido=False)


@insegna("sancataldo_cu_la_paletta")
def f():
    """Pizzeria del lido: il nome scavato nella sabbia bagnata, coi castelli fatti col secchiello e la paletta rossa piantata."""
    strada((3.2, 1.4))
    r = random.Random(2)
    asc, bag = granuloso((.72, .56, .34), (.60, .44, .25), 60, .006, .9), granuloso((.50, .36, .20), (.40, .28, .15), 50, .006, .8)
    for x, y, q in ((-1.13, .20, 1.), (-.72, .17, .82), (.36, .18, .82), (1.17, .20, 1.)):
        w, h = .175 * q, .300 * q                                      # una formina di secchiello, coi merli
        corpo_ = [(x - w, y - .10), (x + w, y - .10), (x + w * .82, y + h), (x - w * .82, y + h)]
        sagomato([corpo_], .060, asc, .012, .012)
        for k in (-1, 0, 1):
            sagomato([rett(.070 * q, .070 * q, .006)], .056, asc, .014, .008, x + k * w * .60, y + h + .024)
        sagomato([[(x - .036 * q, y + .02), (x + .036 * q, y + .02), (x + .036 * q, y + .13 * q), (x, y + .18 * q), (x - .036 * q, y + .13 * q)]], .0010, liscio((.16, .10, .05), .9, 0), .0722, .0002)
        if q == 1.:
            tubo([(x, y + h, .040), (x, y + h + .155, .040)], .006, vero("coated_pine_02", .3, luce=1.2), morbido=False)
            sagomato([[(x + .004, y + h + .150), (x + .004, y + h + .080), (x + .110, y + h + .115)]], .004, pittura("azzurro" if x < 0 else "giallo", .05), .038, .001)
    ros = plastica("rosso", .12, .9)
    g = -14
    pos = lambda a: spostata(a, .800, .350, g)
    sagomato([pos(rett(.052, .300, .020))], .040, ros, .020, .012)
    sagomato([pos(spostata(rett(.200, .120, .045), 0, .195)), pos(spostata(rett(.120, .046, .020), 0, .197))[::-1]], .036, ros, .022, .012)
    sagomato([pos([(-.120, -.110), (-.130, -.30), (.130, -.30), (.120, -.110), (.060, -.080), (-.060, -.080)])], .030, ros, .024, .010)
    xs = [-1.46 + 2.92 * k / 80 for k in range(81)]
    a = [(x, .135 + .020 * math.sin(3.1 * x) + .010 * math.sin(9 * x) + r.uniform(-.004, .004)) for x in xs[::-1]] + [(-1.46 + .01 * math.sin(k), .10 - .064 * k) for k in range(1, 11)] + [(x, -.545 + .008 * math.sin(7 * x)) for x in xs]
    z = pannello(a[::-1] if area(a) < 0 else a, asc, .050, .046, smusso=.014)
    piatta("Cu la Paletta", CHANGO, 0, -.120, z + .0004, 2.20, .280, liscio((.17, .085, .035), .9, 0, .2))
    piatta("pizze · calzoni", CHANGO, 0, -.385, z + .0004, 1.10, .120, liscio((.17, .085, .035), .9, 0, .2))
    conc = [pittura(c, .1, lucido=.3) for c in ("panna", "cipria", "salmone")]
    for k in range(16):
        x, y = r.uniform(-1.38, 1.38), r.uniform(-.49, .06)
        if abs(x) > 1.18 or y < -.47:
            sagomato([ovale(r.uniform(.016, .030), r.uniform(.012, .018), 14)], .008, conc[k % 3], z - .003, .004, x, y, r.uniform(0, 180))


@insegna("sanfoca_panna_e_braccioli")
def f():
    """Gelateria: il materassino gonfiabile, a tre salsicciotti col cuscino e la valvola."""
    strada((3.2, 1.35))
    pvc = lambda c: liscio(col(c), .07, 1., .05)
    for y, c in ((.375, "azzurro"), (0, "panna"), (-.375, "azzurro")):
        pannello(rett(2.36, .366, .110), pvc(c), .120, .014, x=.270, y=y, smusso=.050)
    pannello(rett(.460, 1.130, .130), pvc("giallo"), .130, .014, x=-1.215, smusso=.055)
    for y in (.375, 0, -.375):
        scatola(.004, .10, .002, pvc("ocra"), -1.215, y, .1450, 0)
    z = .1355
    ros = plastica("rosso", .15, .8)
    piatta("Panna e Braccioli", FREDOKA, .270, .010, z, 1.98, .250, ros, peso=700)
    piatta("gelati · spumoni", FREDOKA, .270, -.375, z, 1.10, .135, plastica("panna", .15, .8), peso=700)
    for i in range(5):                                                 # le stelline stampate sul salsicciotto di sopra
        sagomato([[((.066 if k % 2 == 0 else .028) * math.cos(math.pi * k / 5 + math.pi / 2), (.066 if k % 2 == 0 else .028) * math.sin(math.pi * k / 5 + math.pi / 2)) for k in range(10)]], .0008, plastica("panna", .15, .8), z, .0001, -.530 + .400 * i, .375)
    tornito([(.044, 0), (.044, .012), (.026, .016), (.026, .044), (.020, .050), (0, .050)], pvc("panna"), -1.215, -.400, .142, "Z", 30)
    tubo([(-1.185, -.400, .165), (-1.120, -.400, .175), (-1.095, -.440, .165)], .008, pvc("panna"))
    borchia(-1.090, -.455, .165, .022, pvc("panna"))


@insegna("santamaria_strisce")
def f():
    """Alimentari: le strisce pedonali, consumate dalle gomme, col nome dipinto nello stesso bianco."""
    strada((3.2, 1.35))
    z = pannello(rotta(2.90, 1.16, .006, .06, 7), granuloso((.085, .087, .090), (.042, .043, .046), 70, .005, .95), .030, .010, smusso=.006)
    bia = sbiadito((.72, .72, .68), (.30, .30, .30), .22, 14)
    for s in (-1, 1):
        for k in range(3):
            sagomato([rett(.130, 1.02, .004)], .0010, bia, z, .0002, s * (.965 + .205 * k), 0)
    piatta("STRISCE", ANTON, 0, .100, z, 1.56, .560, pittura("bianco", .20, lucido=0))
    piatta("alimentari · casa", MONT, 0, -.375, z, 1.46, .140, pittura("giallo", .14, lucido=0), peso=800)


@insegna("santamaria_mare_e_carta")
def f():
    """Edicola del lungomare: la barchetta fatta col foglio di giornale, sulle onde."""
    strada((3.2, 1.1))
    r = random.Random(28)
    car = [liscio(c, .85, 0, .2) for c in ((.74, .71, .64), (.60, .57, .51), (.80, .77, .70), (.52, .49, .44))]
    ner = pittura((.16, .16, .16), .10, lucido=0)
    def righe(poli, z, g, passo=.030):
        q = max(margine([poli], -.030, .002), key=len)
        barre = []
        for i in range(-30, 31):
            y = i * passo
            x = -1.6
            while x < 1.6:
                l = r.uniform(.10, .24)
                barre.append(spostata(rett(l, .010, .001), x + l / 2, y, g))
                x += l + r.uniform(.016, .05)
        for k in range(0, len(barre), 40):
            b_ = [b for b in barre[k:k + 40] if any(nel_pieno(x, y, [q]) for x, y in b)]
            for j in range(0, len(b_), 12):
                sagomato(dentro(b_[j:j + 12], q), .0004, ner, z, .0001)
    ve = [[(-.66, .02), (0, .02), (0, .520)], [(0, .02), (.66, .02), (0, .520)]]
    for p, m, zz, g in ((ve[0], car[0], .020, 24), (ve[1], car[1], .016, -24)):
        righe(p, pannello(p, m, .010, zz, smusso=.001), g)
    sc = [[(-1.47, .150), (0, .020), (0, -.440), (-.90, -.440)], [(0, .020), (1.47, .150), (.90, -.440), (0, -.440)]]
    zf = pannello(sc[0][::-1], car[2], .010, .040, smusso=.001)
    pannello(sc[1][::-1], car[3], .010, .036, smusso=.001)
    lato = [(-1.47, .150), (0, .020), (1.47, .150), (1.30, -.020), (0, -.075), (-1.30, -.020)]
    zl = pannello(lato[::-1], car[0], .006, .050, smusso=.001)
    blu, bi = pittura("blu", .05, lucido=0), pittura("carminio", .05, lucido=0)
    piatta("Mare e Carta", ABRIL, 0, -.205, .0520, 1.76, .245, blu)
    xs = [-1.47 + 2.94 * k / 120 for k in range(121)]
    for k, (c, y, a_, f_) in enumerate((("azzurro", -.385, .030, 0), ("blu", -.425, .026, 1.4))):
        z = pannello([(x, -.520) for x in xs] + [(x, y + a_ * abs(math.sin(5.4 * x + f_)) ** .7) for x in xs[::-1]], pittura(c, .12, lucido=.5), .010, .058 + .012 * k, smusso=.002)
    piatta("giornali · secchielli", ABRIL, 0, -.460, z, 1.36, .106, pittura("panna", .04))


@insegna("soleto_lo_spigolo")
def f():
    """Pizzeria: una lamiera piegata in mezzo, che sembra uno spigolo di palazzo che viene avanti."""
    strada((3.2, 1.35))
    q = lambda x: .600 - .230 * abs(x) / 1.46
    chi, scu = pittura("giallo", .16, lucido=.25), pittura((.42, .235, .020), .16, lucido=.25)
    z = pannello([(-1.46, -q(1.46)), (0, -q(0)), (0, q(0)), (-1.46, q(1.46))], chi, .040, .012, smusso=.001)
    pannello([(0, -q(0)), (1.46, -q(1.46)), (1.46, q(1.46)), (0, q(0))], scu, .040, .012, smusso=.001)
    def prosp(cx, cy, stira=1.):
        return lambda x, y: (x, (cy + y * stira) * q(x + cx) / q(0) - cy)
    ner, ner2 = pittura("nero", .08, lucido=.1), pittura("panna", .08, lucido=.1)
    a = lettere(testo="LO SPIGOLO", font=ANTON, larg=2.56, alt=.60, tondo=.0008)
    f_ = lambda x, y: (x, (y + .110) * q(x) / q(0))
    a = [[f_(x, y) for x, y in fitto(b, .02)] for b in a]
    sagomato(dentro(a, [(-1.45, -.7), (-.0005, -.7), (-.0005, .7), (-1.45, .7)]), .0009, ner, z, .0002)
    sagomato(dentro(a, [(.0005, -.7), (1.45, -.7), (1.45, .7), (.0005, .7)]), .0009, ner2, z, .0002)
    piatta("pizze · rustici ·", MONT, -.045, -.390, z, 1.12, .115, ner, ancora="d", peso=700, piega=prosp(-.600, -.390))
    piatta("panzerotti", MONT, .060, -.390, z, .78, .115, ner2, ancora="s", peso=700, piega=prosp(.450, -.390))
    scatola(.010, 1.19, .0012, pittura("panna", .2), 0, 0, z, 0)


@insegna("soleto_punto_e_allarme")
def f():
    """Elettronica: la centralina dell'antifurto, bianca, con la sirena rossa che gira."""
    strada((3.2, 1.4), alone=.24)
    bia = plastica((.66, .67, .66), .32, .4, .25)
    z = pannello(rett(2.90, .800, .06), bia, .080, .012, y=-.165, smusso=.018)
    LUCI.append(tornito([(.245, 0), (.250, .10), (.225, .225), (.150, .300), (0, .325)], luce("rosso", 1.05), 0, .285, .070))
    for k in range(7):
        x = -.21 + .07 * k
        tubo([(x, .30, .070 + .24 * math.cos(math.asin(min(.99, abs(x) / .245)))), (x * .92, .47, .070 + .21 * math.cos(math.asin(min(.99, abs(x) / .245))))], .006, plastica((.40, .015, .010), .1, .9), morbido=False)
    tornito([(0, -.06), (.290, -.06), (.290, 0), (.262, .012), (0, .012)], plastica("nero", .35, .4), 0, .285, .070)
    ner, ros = plastica("nero", .4, .2), plastica("rosso", .35, .4)
    piatta("PUNTO E ALLARME", BLACKOPS, 0, -.045, z, 2.52, .250, ner)
    piatta("elettronica · casa", BLACKOPS, 0, -.300, z, 1.20, .112, ros)
    for s in (-1, 1):
        for k in range(6):
            sagomato([rett(.330, .016, .007)], .0010, liscio((.03, .03, .03), .8, 0), z, .0002, s * 1.120, -.230 - .038 * k)
    LUCI.append(sagomato([poligono(20, .020)], .005, luce("verde", 1.6), z, .002, 1.370, .170))
    sagomato([poligono(30, .030), poligono(30, .010)[::-1]], .004, metallo("cromo"), z, .001, -1.360, .165)


@insegna("soleto_il_cetriolino")
def f():
    """Pizzeria: un cetriolino sottaceto di vetroresina, coi bitorzoli, grande come la porta."""
    strada((3.2, 1.25))
    r = random.Random(18)
    asse = lambda x: .050 - .120 * (x / 1.46) ** 2
    meta = lambda x: .430 * (1 - abs(x / 1.47) ** 3.4) ** .55 * (1 + .025 * math.sin(6 * x + 1))
    xs = [-1.44 + 2.88 * k / 90 for k in range(91)]
    a = [(x, asse(x) - meta(x) + r.uniform(-.004, .004)) for x in xs] + [(x, asse(x) + meta(x) + r.uniform(-.004, .004)) for x in xs[::-1]]
    ver = liscio((.090, .150, .022), .16, .9, .15)
    z = pannello(a, ver, .110, .014, smusso=.050)
    b = max(margine([a], -.045, .004), key=len)
    chi = liscio((.150, .215, .040), .18, .9, .1)
    for y0 in (.285, .345, -.300, -.350):                              # le striature chiare
        p = [(x, asse(x) + y0 * meta(x) / .43 + .008 * math.sin(9 * x + y0 * 30)) for x in xs[8:-8]]
        sagomato(dentro([striscia(p, .016)[0]], b), .0008, chi, z, .0002)
    for _ in range(420):
        x, y = r.uniform(-1.42, 1.42), r.uniform(-.48, .52)
        if nel_pieno(x, y, [b]) and not (abs(x) < 1.10 and -.215 < y - asse(x) + .01 < .205):
            borchia(x, y, z - .003, r.uniform(.009, .021), chi if _ % 3 else ver)
    tubo([(-1.40, .0, .060), (-1.47, .05, .065), (-1.48, .13, .065)], .022, pittura("oliva", .1))
    cre = pittura("panna", .03, lucido=.4)
    piatta("Il Cetriolino", LOBSTER, 0, .110, z + .0004, 2.00, .340, cre)
    piatta("pizze · rustici · panzerotti", LOBSTER, 0, -.165, z + .0004, 1.78, .138, pittura("limone", .03, lucido=.4))


@insegna("squinzano_il_compasso")
def f():
    """Cartoleria: la carta millimetrata coi cerchi a matita, e il compasso di ottone ancora puntato."""
    strada((3.2, 1.4))
    z = pannello(rett(2.90, 1.14, .006), liscio((.74, .73, .66), .85, 0, .25), .010, .012, smusso=.001)
    for passo, r_, c in ((.05, .0010, (.62, .52, .44)), (.25, .0028, (.62, .36, .24))):
        m = liscio(c, .85, 0, 0)
        for i in range(int(1.44 / passo) + 1):
            for s in (-1, 1):
                scatola(r_ * 2, 1.13, .0003, m, s * i * passo, 0, z + (.0002 if passo > .1 else 0), 0)
        for j in range(int(.56 / passo) + 1):
            for s in (-1, 1):
                scatola(2.89, r_ * 2, .0003, m, 0, s * j * passo, z + (.0002 if passo > .1 else 0), 0)
    z += .0007
    mat, cx, cy = pittura("ardesia", .15, lucido=0), .860, -.400
    for q, m in ((.470, mat), (.330, pittura("carminio", .1, lucido=0)), (.640, mat), (.860, pittura("blu", .1, lucido=0))):
        arco = [(cx + q * math.cos(t), cy + q * math.sin(t), z) for t in (math.radians(3 * k) for k in range(-10, 71))]
        tubo([p for p in arco if abs(p[1]) < .555 and p[0] < 1.435], .0036, m, morbido=False)
    ott, acc = metallo("ottone", .18, .1, .2), metallo("acciaio", .15, .1, .2)
    per, pun, mia = (1.115, .470), (cx, cy), (cx + .470 * math.cos(math.radians(8)), cy + .470 * math.sin(math.radians(8)))
    for p, d_ in ((pun, .55), (mia, .55)):
        m_ = (per[0] + (p[0] - per[0]) * d_, per[1] + (p[1] - per[1]) * d_)
        sagomato([[(per[0] - .038, per[1]), (per[0] + .038, per[1]), (m_[0] + .026, m_[1]), (m_[0] - .026, m_[1])][::-1]], .026, ott, z + .030, .008)
        tubo([(*m_, z + .044), (p[0] + (m_[0] - p[0]) * .16, p[1] + (m_[1] - p[1]) * .16, z + .020)], .018, acc, morbido=False)
        tubo([(p[0] + (m_[0] - p[0]) * .16, p[1] + (m_[1] - p[1]) * .16, z + .020), (*p, z + .002)], .007, plastica("nero", .4, .2) if p is mia else acc, morbido=False)
        tornito([(.030, 0), (.030, .012), (.020, .016), (0, .016)], acc, *m_, z + .056, "Z", 24)
    tornito([(.066, 0), (.066, .040), (.052, .052), (0, .052)], ott, *per, z + .026, "Z", 40)
    tornito([(0, .15), (.024, .148), (.026, .10), (.020, .05), (0, .05)], ott, *per, z + .044)
    blu = pittura("blu", .05, lucido=.1)
    piatta("Il Compasso", JOSEFINO, -.520, .130, z, 1.66, .330, blu, peso=700)
    piatta("cartoleria · scuola", JOSEFINO, -.600, -.225, z, 1.32, .138, pittura("carminio", .05, lucido=.1), peso=700)


@insegna("squinzano_il_rocchetto")
def f():
    """Merceria: un rocchetto di legno coricato, avvolto di filo rosso vero, con l'ago che ci passa sotto."""
    strada((3.2, 1.3))
    leg = vero("coated_pine_02", .7, tinge=(.68, .46, .24), forza=.6, luce=1.2)
    for s in (-1, 1):
        tornio_x([(0, -.115), (.470, -.115), (.500, -.095), (.505, -.045), (.480, .010), (.400, .070), (.395, .115), (0, .115)] if s < 0 else [(0, -.115), (.395, -.115), (.400, -.070), (.480, -.010), (.505, .045), (.500, .095), (.470, .115), (0, .115)], leg, s * 1.335, .030, .080, .26, 80)
    n, r = 176, random.Random(4)
    tinte = [stoffa(c, .05, .05) for c in ((.43, .020, .022), (.52, .030, .028), (.36, .014, .018))]
    for i in range(n):
        x = -1.225 + 2.45 * i / (n - 1)
        q = .372 + .018 * math.sin(math.pi * i / (n - 1)) + r.uniform(-.004, .004)
        tubo([(x + r.uniform(-.004, .004), .030 + q * math.cos(t), .046 + .070 * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))], .0092, tinte[r.randrange(3)], morbido=False)
    cre = stoffa("panna", .12, .05)
    scritta("Il Rocchetto", LECKERLI, 0, .120, .1200, 1.92, .350, cre, d=.010, smusso=.002)
    scritta("filati · bottoni", LECKERLI, 0, -.170, .1170, 1.10, .140, cre, d=.010, smusso=.001)
    acc = metallo("cromo", .1, .05, .1)
    y = -.520
    tubo([(1.10, -.300, .110), (1.18, -.44, .09), (1.05, y + .02, .06), (.93, y - .002, .040), (.86, y + .03, .05), (.60, y + .055, .03), (.10, y + .02, .03)], .0085, tinte[1])
    tornio_x([(0, -1.05), (.006, -.95), (.017, -.55), (.019, .60), (.022, .72)], acc, 0, y, .036)
    sagomato([[(px, py) for px, py in spostata(ovale(.115, .030, 40), .820, y)], spostata(ovale(.080, .013, 40), .820, y)[::-1]], .026, acc, .024, .006)


@insegna("squinzano_il_divano")
def f():
    """Tende e divani: un divano di velluto verde petrolio con la spalliera a bottoni e il nome ricamato."""
    strada((3.2, 1.45))
    vel, scu, leg = stoffa("petrolio", .13, .1), stoffa((.012, .070, .080), .13, .1), vero("dark_wood", .5, luce=1.2)
    for x in (-1.22, -.42, .42, 1.22):
        tornito([(0, -.06), (.022, -.06), (.028, .0), (.042, .05), (0, .05)], leg, x, -.550, .080)
    sch = curva([(-1.24, -.10), (-1.25, .30), (-1.10, .470), (-.60, .520), (0, .600), (.60, .520), (1.10, .470), (1.25, .30), (1.24, -.10)], False, 10)
    z = pannello(sch[::-1], vel, .060, .012, smusso=.028)
    tubo([(x, y - .012, .062) for x, y in sch[6:-6]], .024, leg)
    for j, y in enumerate((.405, .300)):
        for i in range(9 if j else 8):
            x = (i - (4 if j else 3.5)) * .260
            if y < .52 - .10 * abs(x) and not (j and abs(x) < 1.0):
                borchia(x, y, z - .002, .017, scu)
    for i in range(3):
        pannello(rett(.790, .180, .060), vel, .150, .014, x=(i - 1) * .800, y=-.235, smusso=.040)
    pannello(rett(2.46, .200, .020), vel, .140, .012, y=-.415, smusso=.020)
    for s in (-1, 1):
        pannello(rett(.300, .560, .040), vel, .160, .012, x=s * 1.300, y=-.235, smusso=.024)
        tornito([(0, .170), (.120, .170), (.158, .150), (.170, .110), (.170, 0)], vel, s * 1.300, .070, .012, "Z", 50)
        sagomato(anello(.112, .112, .010), .004, scu, .1810, .001, s * 1.300, .070)
        borchia(s * 1.300, .070, .182, .024, scu)
    oro = stoffa("giallo", .12, .05)
    scritta("Il Divano", PARISIENNE, 0, .165, z, 1.56, .420, stoffa("panna", .12, .05), grasso=.010, d=.004, smusso=.001)
    piatta("tende · divani · stoffe", PLAYFAIR, 0, -.415, .1532, 1.40, .118, oro, peso=700)


@insegna("torresangiovanni_aquilone")
def f():
    """Bar: un aquilone di stoffa a quattro spicchi, con le stecche e la coda di fiocchi."""
    strada((3.2, 1.45))
    A, B, C, D, M = (-1.42, .180), (-.52, .640), (1.02, .060), (-.44, -.560), (-.480, .120)
    for p, c in (((A, M, B), "rosso"), ((B, M, C), "arancio"), ((C, M, D), "rosso"), ((D, M, A), "arancio")):
        a = list(p)
        pannello(a if area(a) > 0 else a[::-1], stoffa(c, .20, .1), .006, .016, smusso=.001)
    z = .0236
    leg = vero("coated_pine_02", .5, tinge=(.58, .38, .18), forza=.6, luce=1.3)
    b = [A, D, C, B]
    tubo([(x, y, .020) for x, y in b], .011, leg, True, False)
    cre = pittura("panna", .04, lucido=.1)
    piatta("Aquilone", CHANGO, -.300, .150, z, 1.56, .290, cre)
    piatta("caffè leccese · rustici", CHANGO, -.330, -.100, z, 1.30, .115, cre)
    coda = curva([C, (1.16, .15), (1.32, .06), (1.24, -.16), (1.05, -.24), (1.12, -.42), (1.34, -.46), (1.44, -.56)], False, 12)
    tubo([(x, y, .030) for x, y in coda], .006, corda_())
    for k, (x, y, g) in enumerate(list(O.perle([coda], .190))[1:]):
        for s in (0, 180):
            sagomato([spostata([(0, -.010), (.085, -.050), (.075, 0), (.085, .050), (0, .010)], x, y, g + 90 + s)], .006, stoffa(("giallo", "azzurro", "rosso", "panna")[k % 4], .12, .05), .036, .002)
        borchia(x, y, .042, .015, stoffa(("giallo", "azzurro", "rosso", "panna")[k % 4], .12, .05))


@insegna("torresangiovanni_potium")
def f():
    """Abbigliamento: il podio delle gare, coi tre gradini, i numeri e il nome sul davanti."""
    strada((3.2, 1.4))
    bia, ner = pittura("panna", .14, lucido=.3), pittura("nero", .10, lucido=.2)
    for x, su, c in ((-.970, .370, "grigio"), (0, .590, "oro"), (.970, .250, "terracotta")):
        z = pannello([(x - .482, -.560), (x + .482, -.560), (x + .482, su), (x - .482, su)], bia, .110 if x == 0 else .090, .012, smusso=.006)
        scatola(.966, .046, .012, pittura(c, .1, lucido=.4), x, su - .030, z - .001, .004)
        piatta("2" if x < 0 else "3" if x else "1", ANTON, x, (su - .055 + .040) / 2 + .006, z, None, .200 if x < 0 else .110 if x else .380, pittura(c, .08, lucido=.4))
    z = pannello(rett(2.92, .470, .010), pittura("blu", .14, lucido=.4), .020, .108, y=-.200, smusso=.005)
    piatta("PODIUM", ARCHIVO, 0, -.135, z, 2.16, .280, bia)
    piatta("moda donna · uomo", ARCHIVO, 0, -.365, z, 1.24, .105, pittura("giallo", .06))


@insegna("torresangiovanni_il_ricciu")
def f():
    """Ristorante: un riccio di mare aperto, con gli aculei viola tutt'intorno e l'arancio in mezzo."""
    strada((3.2, 1.35))
    r = random.Random(7)
    acu = [liscio(c, .20, .8, .05) for c in ((.055, .012, .060), (.090, .020, .085), (.030, .008, .040))]
    for giro_, (n, z0, l0, l1) in enumerate(((78, .016, .30, .42), (66, .030, .24, .36), (54, .044, .18, .28))):
        for k in range(n):
            g = 2 * math.pi * (k + .33 * giro_) / n + r.uniform(-.02, .02)
            x, y = 1.02 * math.cos(g), .285 * math.sin(g)
            nx, ny = math.cos(g) / 1.02, math.sin(g) / .285
            t = math.atan2(ny * .55, nx) + r.uniform(-.13, .13)
            l = min(r.uniform(l0, l1), (.610 - abs(y)) / max(.05, abs(math.sin(t))), (1.475 - abs(x)) / max(.05, abs(math.cos(t))))
            sagomato([spostata([(-.03, -.013), (l * .55, -.0085), (l, 0), (l * .55, .0085), (-.03, .013)], x, y, math.degrees(t))], .013, acu[r.randrange(3)], z0, .003)
    z = pannello(ovale(1.12, .355, 130), liscio((.045, .012, .048), .4, .5, .1), .070, .014, smusso=.020)
    z = pannello(ovale(1.060, .312, 130), liscio((.62, .53, .46), .5, .3, .15), .004, z - .001, smusso=.001)
    z = pannello(ovale(1.020, .285, 130), liscio((.50, .125, .018), .25, .7, .1), .003, z, smusso=.001)
    piatta("Il Riccio", KAUSHAN, 0, .072, z, 1.36, .330, pittura("panna", .02, lucido=.3))
    piatta("cucina salentina", KAUSHAN, 0, -.182, z, 1.06, .138, pittura("panna", .02, lucido=.3))


@insegna("tricase_pimocchio")
def f():
    """Pizzeria: il burattino di legno di profilo, col naso lungo due metri che fa da insegna."""
    strada((3.2, 1.4))
    chi, scu = vero("coated_pine_02", .8, 90, tinge=(.88, .66, .40), forza=.6, luce=1.5), pittura((.10, .030, .012), .05, lucido=.2)
    tes = curva([(-.72, .18), (-.70, .05), (-.735, -.10), (-.80, -.22), (-.96, -.310), (-1.18, -.290), (-1.37, -.14), (-1.42, .06), (-1.36, .27), (-1.16, .36), (-.90, .34)], True, 10)
    sagomato([rett(.24, .24, .02)], .050, chi, .012, .012, -1.080, -.400)
    ros = pittura("rosso", .12, lucido=.3)
    pannello(rett(.560, .110, .050), ros, .064, .014, x=-1.080, y=-.505, smusso=.018)
    z = pannello(tes if area(tes) > 0 else tes[::-1], chi, .080, .014, smusso=.034)
    cap = curva([(-1.440, .245), (-1.10, .325), (-.720, .300)], False, 8)
    cono = cap + curva([(-.760, .420), (-.980, .560), (-1.240, .640), (-1.330, .560), (-1.420, .400)], False, 8)
    zc = pannello(cono if area(cono) > 0 else cono[::-1], pittura("giallo", .14, lucido=.2), .092, .012, smusso=.022)
    sagomato([striscia(curva([(-1.455, .235), (-1.10, .325), (-.705, .295)], False, 10), .075)[0]], .100, ros, .014, .014)
    sagomato([goccia(-1.300, .370, .300, .080, 68)], .010, ros, zc, .003)
    bia, ner = pittura("bianco", .02, lucido=.6), plastica("nero", .1, .9)
    sagomato([ovale(.078, .098, 40)], .008, bia, z - .002, .004, -.930, .120)
    borchia(-.905, .110, z + .006, .036, ner)
    borchia(-.893, .124, z + .024, .009, bia)
    tubo([(-1.02, .245, z), (-.94, .268, z + .004), (-.86, .245, z)], .011, scu)
    sagomato([poligono(40, .062)], .0010, pittura("salmone", .1), z, .0002, -1.080, -.085)
    tubo([(-1.010, -.135, z - .004), (-.930, -.195, z), (-.835, -.180, z - .002)], .0135, scu)
    # il naso
    tornio_x([(0, -.80), (.215, -.795), (.222, -.70), (.205, .40), (.196, 1.22), (.178, 1.36), (.110, 1.445), (0, 1.468)], vero("coated_pine_02", 1.2, tinge=(.92, .70, .43), forza=.6, luce=1.5), 0, .040, .075, .42, 70)
    zn = .1676
    bru = pittura((.060, .022, .010), .06, lucido=0)
    scritta("Pinocchio", LILITA, .300, .055, zn - .0300, 1.62, .285, bru, d=.0320, smusso=.001)
    for x in (-.180, .800):
        tubo([(x, -.150, .060), (x, -.345, .050)], .005, corda_(), morbido=False)
    z = pannello(rett(1.62, .180, .012), ros, .016, .040, x=.310, y=-.420, smusso=.004)
    piatta("pizze · rustici · panzerotti", LILITA, .310, -.420, z, 1.42, .110, pittura("panna", .05))


@insegna("tuglie_cocci_interi")
def f():
    """Ceramiche: un piatto ovale rotto e rincollato con l'oro, come fanno in Giappone."""
    strada((3.2, 1.35))
    a = ovale(1.45, .585, 150, .92)
    cer = liscio((.74, .73, .69), .08, 1., .15)
    z = pannello(a, cer, .046, .014, smusso=.020)
    sagomato([max(margine([a], -.105, .004), key=len), max(margine([a], -.125, .004), key=len)[::-1]], .0010, liscio((.030, .070, .260), .1, .9, .1), z, .0002)
    blu = liscio((.022, .060, .240), .1, .9, .1)
    for x, y, g in O.perle([max(margine([a], -.055, .004), key=len)], .150):
        for d_ in (-1, 1):
            sagomato([goccia(x, y, .062, .030, g + 90 * (1 + d_) + d_ * 24)], .0010, blu, z + (.0004 if d_ > 0 else 0), .0002)
    r, oro = random.Random(11), metallo("oro", .18, 0, .15)
    nodi = {"a": (-.74, .300), "b": (.70, .285), "c": (1.05, -.130), "d": (-1.09, -.150), "e": (.10, -.425)}
    def crepa(p, q, s=.0085):
        n = max(3, int(math.dist(p, q) / .085))
        l = [(p[0] + (q[0] - p[0]) * k / n + (r.uniform(-.018, .018) if 0 < k < n else 0), p[1] + (q[1] - p[1]) * k / n + (r.uniform(-.018, .018) if 0 < k < n else 0)) for k in range(n + 1)]
        tubo([(x, y, z + .0005) for x, y in l], s, oro, morbido=False)
    b = lambda g: (1.435 * abs(math.cos(math.radians(g))) ** .92 * math.copysign(1, math.cos(math.radians(g))), .572 * abs(math.sin(math.radians(g))) ** .92 * math.copysign(1, math.sin(math.radians(g))))
    for p, q in (("a", b(112)), ("a", b(150)), ("a", "d"), ("d", b(188)), ("d", b(236)), ("a", "b"), ("b", b(62)), ("b", "c"), ("c", b(8)), ("c", b(-38)), ("c", "e"), ("e", b(-84)), ("e", "d")):
        crepa(nodi[p], nodi[q] if isinstance(q, str) else q)
    piatta("Cocci Interi", YESEVA, 0, .050, z + .0004, 1.66, .300, blu)
    piatta("ceramiche · terrecotte", YESEVA, 0, -.190, z + .0004, 1.16, .108, blu)


@insegna("ugento_piuma_d_oca")
def f():
    """Abbigliamento: una penna d'oca lunga tre metri, tagliata nel compensato e dipinta, con la punta sporca d'inchiostro."""
    strada((3.2, 1.25))
    r = random.Random(13)
    ass = curva([(-1.46, -.330), (-1.10, -.235), (-.40, -.040), (.50, .060), (1.42, .030)], False, 14)
    def lobo(s):
        fuori, n = [], len(ass)
        for k, (x, y) in enumerate(ass):
            t = max(0, (x + 1.02) / 2.44)
            w = 0 if x < -1.02 else (.40 if s > 0 else .36) * min(1, t * 5) ** .6 * (1 - t ** 5) ** .7
            fuori.append((x + .03 * w, y + s * (w + .012)))
        return fuori
    su, giu = lobo(1), lobo(-1)
    def tacca(l, xs_, s):                                              # le barbe che si aprono
        out = []
        for x, y in l:
            for c in xs_:
                d_ = x - c
                if 0 <= d_ < .10:
                    y -= s * .16 * (1 - d_ / .10)
            out.append((x, y))
        return out
    a = tacca(fitto(su, .012)[:-1], (-.52, .62, 1.10), 1)[: -1] + tacca(fitto(giu, .012)[:-1], (-.20, .88), -1)[::-1]
    a = [p for p in a if p[0] > -1.12]
    a = max(margine([a], 0, .003, unione=True), key=lambda b: abs(area(b)))
    z = pannello(a, pittura("panna", .10, lucido=.15), .018, .014, smusso=.006)
    lim, gri = max(margine([a], -.006, .003), key=len), pittura("tortora", .05, lucido=0)
    barbe = []
    for k in range(6, len(ass) - 1, 1):
        x, y = ass[k]
        for s in (-1, 1):
            p = [(x + .30 * t, y + s * .42 * t ** .85) for t in (i / 6 for i in range(7))]
            barbe.append(striscia(p, .0032)[0])
    for k in range(0, len(barbe), 12):
        sagomato(dentro(barbe[k:k + 12], lim), .0005, gri, z, .0001)
    tubo([(x, y, z + .001) for x, y in ass[::4] + ass[-1:]], .013, pittura((.72, .64, .48), .05, lucido=.4), morbido=False)
    sagomato([[(-1.475, -.345), (-1.33, -.312), (-1.30, -.275), (-1.36, -.290)]], .030, pittura("notte", 0, lucido=.6), .016, .004)
    blu = pittura("notte", .05, lucido=.1)
    piatta("Piuma d'Oca", GREAT, .140, .080, z + .0140, 1.78, .440, blu, grasso=.008)
    piatta("abiti · maglie · jeans", PLAYFAIR, .260, -.185, z + .0010, 1.16, .108, blu, peso=700)


@insegna("ugento_sciarman")
def f():
    """Merceria: il cartoncino dei bottoni, otto bottoni grandi cuciti a mano sotto al nome."""
    strada((3.2, 1.35))
    z = pannello(scavata(2.90, 1.16, .09), liscio((.76, .70, .56), .8, 0, .25), .010, .012, filo=pittura("carminio", .08, lucido=0), dentro=.034, spesso=.008, smusso=.001)
    tinte = ("rosso", "petrolio", "ocra", "viola", "bosco", "arancio", "blu", "fucsia")
    fil = [stoffa(c, .06, .05) for c in ("panna", "nero")]
    for i, c in enumerate(tinte):
        x, y, q = (i - 3.5) * .335, -.270, .142
        m = liscio(col(c), .10, 1., .05)
        fori = [spostata(poligono(14, .017), a * .034, b * .034) for a in (-1, 1) for b in (-1, 1)]
        sagomato([poligono(60, q)] + [h[::-1] for h in fori], .020, m, z, .006, x, y, 7 * i)
        sagomato([poligono(60, q), poligono(60, q - .030)[::-1]], .012, m, z + .016, .006, x, y)
        g = math.radians(7 * i)
        rot = lambda a, b: (x + a * math.cos(g) - b * math.sin(g), y + a * math.sin(g) + b * math.cos(g))
        for p, k in ((((-.034, -.034), (.034, .034)), 0), (((-.034, .034), (.034, -.034)), 1)) if i % 2 else ((((-.034, -.034), (-.034, .034)), 0), (((.034, -.034), (.034, .034)), 0)):
            (x0, y0), (x1, y1) = rot(*p[0]), rot(*p[1])
            tubo([(x0, y0, z + .010), (x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .2, z + .027 + .006 * k), (x0 + (x1 - x0) * .8, y0 + (y1 - y0) * .8, z + .027 + .006 * k), (x1, y1, z + .010)], .0068, fil[i % 2 == 0 and c in ("ocra", "arancio")])
    piatta("Sciarmàn", BERK, 0, .245, z, 1.90, .400, pittura("carminio", .06, lucido=.1))
    piatta("bottoni · filati · intimo", BERK, 0, -.030, z, 1.34, .120, pittura("notte", .05, lucido=.1))


@insegna("ugento_otto_decimi")
def f():
    """Ottico: la tavola luminosa dell'esame della vista, con le righe sempre più piccole e i decimi ai lati."""
    strada((3.2, 1.45), alone=.10)
    z = luminosa(rett(2.80, 1.16, .03), "panna", metallo("acciaio", .3, .2, .3), d=.080, forza=.80)
    ner = plastica("nero", .5, .1)
    piatta("OTTO", ARCHIVO, 0, .360, z, None, .330, ner, spazio=.20)
    piatta("DECIMI", ARCHIVO, 0, .010, z, None, .250, ner, spazio=.22)
    piatta("occhiali da vista · da sole", ARCHIVO, 0, -.255, z, 1.52, .108, ner)
    for y, c in ((-.150, "rosso"), (-.360, "verde")):
        scatola(2.10, .014, .0008, plastica(c, .4, .2), 0, y, z, 0)
    piatta("E F P T O Z L P E D", ARCHIVO, 0, -.455, z, 1.30, .055, ner)
    for y, t in ((.360, "1/10"), (.010, "4/10"), (-.255, "8/10")):
        for s in (-1, 1):
            piatta(t, MONT, s * 1.230, y, z, None, .068, plastica("rosso", .4, .2), peso=700)


costruisci_tutte()
