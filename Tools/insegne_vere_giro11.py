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
    piatta("TELECOMANDO", MONT, .060, .175, z, 1.60, .235, bia, peso=800)
    piatta("elettronica · casa", MONT, .060, -.050, z, 1.10, .105, plastica("celeste", .4, .2, 0), peso=600)
    for i, c in enumerate(("rosso", "verde", "giallo", "blu")):
        sagomato([rett(.250, .090, .030)], .018, plastica(c, .35, .5), z - .002, .007, -.420 + .320 * i, -.285)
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
        w = .345 if l != " " else .110
        if l != " ":
            zz = tasto(x + w / 2, .165, .325, .480, col("arancio") if l in "TU" and x > .5 else bei)
            piatta(l, OVERPASS, x + w / 2, .180, zz, None, .245, ner if x < .5 else pittura("panna", .04, lucido=.2), peso=800)
        x += w
    for s, t in ((-1, "ESC"), (1, "INVIO")):
        zz = tasto(s * 1.150, -.285, .470, .330, sab)
        piatta(t, OVERPASS, s * 1.150, -.275, zz, None, .070, pittura("panna", .04, lucido=.2), peso=700)
    zz = tasto(0, -.285, 1.780, .330, bei)
    piatta("computer · riparazioni", OVERPASS, 0, -.275, zz, 1.42, .120, ner, peso=700)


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
    piatta("computer · riparazioni", OVERPASS, -.030, -.215, z, 1.20, .105, pittura("crema", .03), peso=700)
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
    for s, w in ((-1, .30), (1, .22)):
        sagomato([fusa(*[spostata(ovale(w * q, .055 + .03 * (q > .5)), s * (1.40 - w * .55), -.350 - .010 * k) for k, q in enumerate((1., .6))], tondo=.02)], .030, nev, z - .004, .012)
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
    for s, t in ((-1, "moda donna"), (1, "uomo")):
        piatta(t, KNEWAVE, s * .500, -.370, z, None, .105, pittura("carminio", .06, lucido=0))
    piatta("·", KNEWAVE, .260, -.370, z + .030, None, .030, pittura("carminio", .06, lucido=0))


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
    riga("30'", -.370, .118, .200, .128, OSWALD, gia, .125, .760)
    for i in range(2):
        LUCI.append(sagomato([poligono(24, .030)], .006, luce("rosso" if i else "giallo", 1.4), z, .002, 1.180 + .100 * i, -.370))


@insegna("copertino_satellite_pizza")
def f():
    """Pizzeria: un satellite con la pizza al posto del corpo e il nome sui due pannelli solari."""
    strada((3.2, 1.1))
    alu, pan = metallo("alluminio", .25, .1, .2), liscio((.010, .030, .130), .14, .9, .05)
    tubo([(-.50, .050, .040), (.50, .050, .040)], .022, alu, morbido=False)
    for s, t, w in ((-1, "SATELLITE", .940), (1, "PIZZA", .800)):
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
        sagomato([curva([((.045 + r.uniform(-.012, .018)) * math.cos(q), (.040 + r.uniform(-.010, .016)) * math.sin(q)) for q in (2 * math.pi * i / 8 for i in range(8))], True, 5)], .006, liscio(col("panna"), .35, .5), z, .003, d_ * math.cos(g), .060 + d_ * math.sin(g))
    for g in (20, 140, 262):
        sagomato([goccia(.10 * math.cos(math.radians(g)), .060 + .10 * math.sin(math.radians(g)), .110, .060, g + 40)], .004, pittura("verde", .05, lucido=.3), z + .006, .0012)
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
    def muro(x0, y0, x1, y1, s=.034):
        scatola(abs(x1 - x0) + s, abs(y1 - y0) + s, .0008, bia, (x0 + x1) / 2, (y0 + y1) / 2, z, 0)
    for m_ in ((-1.32, .47, 1.32, .47), (-1.32, -.36, -.10, -.36), (.28, -.36, 1.32, -.36), (-1.32, -.36, -1.32, .47), (1.32, -.36, 1.32, .47), (-.92, .47, -.92, .22), (-.92, -.02, -.92, -.36), (.98, .47, .98, .16), (.98, -.10, .98, -.36), (-1.32, .06, -1.16, .06)):
        muro(*m_)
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
    tubo([(1.390, .300, .066), (1.44, .42, .05), (1.40, .56, .04), (1.28, .60, .03)], .015, stoffa("blu", .06, .1))
    piatta("Casa del Fischio", PAYTONE, -.655, .245, z, 1.50, .260, pittura("panna", .02, lucido=.5))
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
    pannello(max(margine([cup], -.012, .003), key=len), liscio((.24, .38, .50), .6, .2, 0), .020, .010, smusso=.004)
    ghi = [liscio(c, .45, .4, .1) for c in ((.72, .80, .86), (.66, .76, .84), (.78, .84, .88))]
    y, riga = -.570, 0
    for h in (.225, .215, .205, .190, .170, .140):
        x, w = -1.55 + (.17 if riga % 2 else 0), .345
        while x < 1.5:
            for b in dentro([[(x + .006, y + .006), (x + w - .006, y + .006), (x + w - .006, y + h - .006), (x + .006, y + h - .006)]], cup):
                if abs(area(b)) > .004:
                    sagomato([b], .040 + r.uniform(0, .006), ghi[r.randrange(3)], .024, .010)
            x += w
        y, riga = y + h, riga + 1
    arco = lambda q: [(.985 - .300 * q, -.570)] + [(.985 - .300 * q * math.cos(math.pi * k / 24), -.330 + .270 * q * math.sin(math.pi * k / 24)) for k in range(25)] + [(.985 + .300 * q, -.570)]
    sagomato([arco(1.)[::-1]], .110, ghi[0], .020, .016)
    sagomato([arco(.70)[::-1]], .0012, liscio((.015, .035, .070), .8, 0), .1306, .0002)
    blu = pittura("blu", .05, lucido=.3)
    piatta("Polo Nord", LILITA, -.200, .145, .0726, 1.62, .330, blu)
    piatta("salumi · formaggi · pane", LILITA, -.330, -.200, .0726, 1.62, .125, pittura("carminio", .05, lucido=.3))


costruisci_tutte()
