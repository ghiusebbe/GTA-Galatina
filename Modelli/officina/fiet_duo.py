"""Ricetta: Fiet Duo, utilitaria italiana a due volumi, seconda serie, tre porte (veicolo 436 del gioco), fatta da zero
coi riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 8121 "Fiat Uno 3-door Hatchback 1992", CC BY 4.0, 807x532 px a colori pieni,
  quattro viste alla stessa scala (128,5 px/m), ingrandito 4 volte. È piccolo ma pulito, ed è l'unico con muso e coda
  della seconda serie europea: i due più grandi dello stesso sito (13891 e 4657) sono la versione sudamericana.
  Letto con Tools/tavola_disegno.py (calibrazione in fiet_duo_tavola.json): misure in fiet_duo_disegno.json.
- scheda tecnica (quote sulla tavola, ultimatespecs.com "Uno II 1.0 Fire", quattroruote.it "Uno 45 3p Fire", aperte e
  lette): lunghezza 3,689, larghezza 1,558, altezza 1,405-1,43, passo 2,362, carreggiate 1,343 / 1,300, sbalzi
  0,756 / 0,571, gomme 135/80 R13, motore davanti di traverso, trazione davanti.
  Dal disegno: lunghezza 3,70, larghezza 1,566, altezza 1,39 (è disegnata carica).
- foto per quello che il disegno non dice (coppe ruota, plastica sotto il parabrezza, fasce nere, tappo del serbatoio):
  Wikimedia Commons, "Red Fiat Uno 1,0 3d in Kraków (1), (2), (3)", Lukas 3z, CC BY-SA 4.0.
Muso verso -Y, sinistra = +X, terra a z = 0.

Carrozzeria con kit.scafo_a_binari: mezzeria, piega del cofano, bordo del parabrezza, bordo alto (cucitura del cofano,
montante A, gronda, fessura del portellone), fianco dei vetri, cintura, spalla, piega, fascia, soglia, fondo. Muso e
coda pendono e sono curvi visti da sopra (kit.inclina_faccia con `arco`). I paraurti sono gusci di plastica nera che
arrivano ai passaruota (kit.paraurti_a_profilo).

Uso: blender -b --python Modelli/officina/fiet_duo.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_duo.py                 zip in Modelli/veicoli_esterni/
"""
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import kit                                   # noqa: E402

D = kit.Disegno(os.path.join(QUI, "fiet_duo_disegno.json"))
M, R, F, S, G = D["muso"], D["coda"], D["fianco_dettagli"], D["sopra_dettagli"], D["sagoma"]
Y0, Y1 = M["faccia_y"], R["faccia_y"]        # punta del muso e della coda (lamiera)
PLASTICA = 2                                 # indice del materiale "plastica nera" nella scocca
GUARNIZIONE = 3                              # guarnizioni e fessure: nere, ma da coprire col guscio (alla fine diventano 1)

SCORRE_0 = kit.scorrimento(Y0, M["profilo"], 0.25, M["arco"], 0.30)
SCORRE_1 = kit.scorrimento(Y1, R["profilo"], 0.15, R["arco"], 0.25)


def leggi(tabella):
    a, b = kit.tab(tabella)
    return lambda v: float(np.interp(v, a, b))


# ---- misure alla posizione vera (y dopo la curvatura di muso e coda) ----------------------------------------
pianta = leggi(G["pianta"])                  # mezza larghezza della lamiera alla quota più larga
_fianco = leggi(G["fianco"])
_coda = leggi(G["coda"])
z_fondo = leggi(G["fondo"])
_X = max(x for _, x in G["pianta"])

# mezzeria: sagoma alta del fianco, senza il tergicristallo e la bocca della plastica (dritta sul vetro e sul cofano)
_alto = [(y, z) for y, z in D["contorni"]["fianco_sopra"] if -1.838 <= y <= 1.70 and not -0.95 < y < -0.70]
_alto = kit.liscia_linea(_alto + [(-1.845, 0.70), (-0.90, 0.951), (-0.862, 0.972)], passo=0.01, finestra=3, da=-1.845, a=1.70)
_AY, _AZ = np.array([p[0] for p in _alto]), np.array([p[1] for p in _alto])
_AZ[0] = 0.70


def z_alto(y):
    return float(np.interp(y, _AY, _AZ))


x_cofano = leggi(S["cofano"]["x"])
_cofano = kit.tab([(-1.79, 0.697)] + D.punti("cofano") + [(-0.70, 0.925)])
_mont_z = kit.tab(D.punti("montante"))                                      # fianco: (y, z)
_mont_x = kit.tab([(z, -x) for x, z in D.punti("montante_fr")])             # davanti: z -> mezza larghezza
_gronda = kit.tab(D.punti("gronda"))
_gronda_x = kit.tab([(y, x) for y, x in D.punti("tetto_so")])
_portellone = kit.tab([p for p in R["portellone"] if p[0] <= 1.537] + [(1.60, 0.918), (1.65, 0.908), (1.70, 0.898)])
_portellone_x = kit.tab(R["portellone_x"])
A_PIEDE, A_CIMA = -0.70, -0.262              # montante A: piede sul parafango, cima alla gronda


def misto(a, b, y, y0, y1):
    """Da `a` a `b` mentre y va da y0 a y1, senza spigoli."""
    t = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t


def fianco(y, z):
    """Mezza larghezza della fiancata: la sagoma a metà auto, più stretta verso muso e coda come la pianta."""
    mezzo = _fianco(z) - (_X - pianta(y)) * float(np.interp(z, [0.77, 1.05], [1.0, 0.65]))
    return misto(mezzo, pianta(y) + _coda(z), y, 1.28, 1.54)


def z_bordo(y):
    """Bordo alto: cucitura del cofano, montante A, gronda, fessura del portellone."""
    if y < A_PIEDE:
        return float(np.interp(y, *_cofano))
    if y < A_CIMA:
        return max(float(np.interp(y, *_mont_z)), 0.925)
    if y < 1.262:
        return misto(float(np.interp(A_CIMA, *_mont_z)), float(np.interp(y, *_gronda)), y, A_CIMA, A_CIMA + 0.08) \
            if y < A_CIMA + 0.08 else float(np.interp(y, *_gronda))
    return float(np.interp(y, *_portellone))


def x_bordo(y):
    if y < A_PIEDE:
        return misto(x_cofano(y), 0.677, y, -0.80, A_PIEDE)
    if y < A_CIMA:
        return float(np.interp(z_bordo(y), *_mont_x))
    if y < 1.262:
        return misto(0.54, float(np.interp(y, *_gronda_x)) + 0.004, y, A_CIMA, A_CIMA + 0.10)
    return min(float(np.interp(y, *_portellone_x)), fianco(y, z_bordo(y)) - 0.006)


# parabrezza e lunotto curvi visti da sopra: lontano dal centro il vetro sta più indietro (parabrezza) o più avanti
_curva_pb = lambda x: 0.25 * abs(x) ** 2.5
_curva_lu = lambda x: 0.045 * abs(x) ** 2
x_piega = leggi(S["piega_cofano"])
x_vetro_di = leggi(R["vetro_x"])


def x_1(y):
    if y < -0.95:
        return x_piega(y)
    return misto(0.39, 0.30, y, -0.95, -0.40) if y < 1.2 else misto(0.30, 0.36, y, 1.2, 1.6)


def x_2(y):
    if y < -0.90:
        return (x_piega(y) + x_cofano(y)) / 2
    if y < -0.80:
        return misto(0.515, 0.592, y, -0.90, -0.80)
    if y < -0.20:
        return float(np.interp(y, [-0.80, -0.32, -0.20], [0.592, 0.482, 0.47]))
    return misto(0.47, x_vetro_di(y), y, 1.0, 1.36) if y < 1.36 else min(x_vetro_di(y), x_bordo(y) - 0.02)


def z_sopra(x, y, quota_cofano):
    """Quota della superficie sopra il bordo alto, a mezza larghezza x: cofano bombato fra cucitura e mezzeria,
    parabrezza e lunotto curvi, tetto quasi piatto."""
    z0, z3, x3 = z_alto(y), z_bordo(y), x_bordo(y)
    cofano = z3 + (z0 - z3) * quota_cofano
    vetro = z_alto(max(-1.845, y - _curva_pb(x)))
    tetto = z0 - 0.45 * (z0 - z3) * (x / x3) ** 3
    if y < -0.80:
        return misto(cofano, vetro, y, -0.93, -0.84)
    if y < 0.5:
        return misto(vetro, tetto, y, A_CIMA - 0.04, -0.12)
    return misto(tetto, z_alto(min(1.70, y + _curva_lu(x))) - 0.001, y, 1.30, 1.42)


ZC, ZS, ZP = F["cintura_z"], F["spalla_z"], F["piega_z"]


def z_cintura(y):
    """Alla coda cintura e spalla scendono e si allargano: il gradino sfuma dietro il montante."""
    return misto(min(ZC, z_bordo(y) - 0.017), z_bordo(y) - 0.075, y, 1.40, 1.56)


def z_spalla(y):
    avanti = float(np.interp(y, [-1.845, -1.80, -1.70, -1.50, -1.20, -0.95, -0.80], [0.678, 0.686, 0.705, 0.742, 0.79, 0.835, 0.862]))
    return misto(min(avanti, z_bordo(y) - 0.010), min(ZS, z_cintura(y) - misto(0.025, 0.045, y, 1.40, 1.56)), y, -0.80, -0.62)


def x_spalla(y):
    return misto(pianta(y) - 0.013, fianco(y, z_spalla(y)), y, -0.85, -0.62)


def alto(y, k, dopo):
    """Punto fra bordo alto e spalla: davanti il parafango (quarto di ellisse, `k` della strada), sui vetri il fianco
    alla frazione `dopo` fra la cintura e il bordo alto (0 = cintura)."""
    x3, z3, x5, z5 = x_bordo(y), z_bordo(y), x_spalla(y), z_spalla(y)
    a = math.radians(90 * k)
    xf, zf = x3 + (x5 - x3) * math.sin(a), z5 + (z3 - z5) * math.cos(a)
    zv = z_cintura(y) + (z3 - z_cintura(y)) * dopo
    xv = max(fianco(y, zv), x3 + 0.004 * (1 - dopo))
    return misto(xf, xv, y, -0.86, -0.64), misto(zf, zv, y, -0.86, -0.64)


def orlo(y):
    """Sotto il bordo alto, lungo la fiancata: 7 mm (le fessure) o 14 mm (la gronda del tetto)."""
    a, b = (x_bordo(y), z_bordo(y)), alto(y, 0.30, 0.68)
    largo = misto(0.007, 0.014, y, A_CIMA - 0.02, A_CIMA + 0.06) if y < 1.0 else misto(0.014, 0.008, y, 1.23, 1.27)
    t = min(0.5, largo / max(math.dist(a, b), 1e-6))
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def al_vero(y, punto, z0=0.6):
    """Punto di un binario alla stazione y: `punto(y_vera)` = (x, z) letti dove la lamiera finirà dopo inclina_faccia."""
    x, z = 0.62, z0
    for _ in range(14):
        yv = y + SCORRE_0(x, y, z) + SCORRE_1(x, y, z)
        nx, nz = punto(yv)
        x, z = (x + nx) / 2, (z + nz) / 2
    return x, y, z


def stazioni():
    """Fitte al muso, sui montanti e alla coda; rade su cofano, tetto e fiancata."""
    s = {Y0, Y1}
    s |= {Y0 + d for d in (0.010, 0.022, 0.038, 0.058, 0.082, 0.112, 0.15, 0.20, 0.27)}
    s |= {float(y) for y in np.arange(-1.52, -0.94, 0.115)}
    s |= {float(y) for y in np.arange(-0.93, -0.18, 0.04)}
    s |= {-0.12, 0.05, 0.25, 0.45, 0.65, 0.85, 1.02, 1.14, 1.21, 1.262, 1.28, 1.30, 1.32, 1.345, 1.37, 1.39, 1.402, 1.42, 1.45, 1.49, 1.53}
    s |= {Y1 - d for d in (0.135, 0.10, 0.07, 0.045, 0.026, 0.012, 0.005)}
    return sorted(round(y, 4) for y in s)


def binari():
    ys = stazioni()
    basso = lambda y, z: max(z, z_fondo(y) + (0.045 if z > 0.33 else 0.02))
    punti = [lambda y: (0.0, z_alto(y)),                                               # 0 mezzeria
             lambda y: (x_1(y), z_sopra(x_1(y), y, 0.80)),                             # 1 piega del cofano
             lambda y: (x_2(y), z_sopra(x_2(y), y, 0.44)),                             # 2 bordo del parabrezza
             lambda y: (x_bordo(y), z_bordo(y)),                                       # 3 bordo alto
             orlo,                                                                     # 4 la riga nera sotto il bordo alto
             lambda y: alto(y, 0.30, 0.68),                                            # 5, 6 fianco dei vetri
             lambda y: alto(y, 0.55, 0.34),
             lambda y: alto(y, 0.80, 0.0),                                             # 7 cintura
             lambda y: (x_spalla(y), z_spalla(y)),                                     # 8 spalla
             lambda y: (fianco(y, 0.77) + 0.002, (z_spalla(y) + ZP) / 2),              # 9
             lambda y: (pianta(y), ZP),                                                # 10 piega
             lambda y: (pianta(y), 0.545),                                             # 11 fascia
             lambda y: (fianco(y, basso(y, F["soglia_z"])), basso(y, F["soglia_z"])),  # 12 soglia
             lambda y: (fianco(y, z_fondo(y)) - 0.004, z_fondo(y)),                    # 13 bordo del fondo
             lambda y: (min(0.60, fianco(y, 0.195) - 0.06), z_fondo(y) - 0.028)]       # 14 sotto
    out = []
    for i, p in enumerate(punti):
        if i == 0:                           # in mezzeria la x resta zero
            b = []
            for y in ys:
                z = 0.7
                for _ in range(14):
                    z = (z + z_alto(y + SCORRE_0(0, y, z) + SCORRE_1(0, y, z))) / 2
                b.append((0.0, y, z))
            out.append(b)
        else:
            out.append([al_vero(y, p) for y in ys])
    out.append([(0.0, y, z) for _, y, z in out[-1]])
    return out


TRA = [2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
SPIGOLI = (3, 7, 8, 10, 12, 13, 14)
ORLO = sum(TRA[:3]) + 3                      # posizione nell'anello della striscia fra i binari 3 e 4


def riga_nera(bm):
    """Cucitura del cofano, montante A, gronda e bordo del portellone corrono tutti sul bordo alto: la striscia fra i
    binari 3 e 4 diventa nera. Così non si taglia la lamiera, che lì è curva e coi tagli si macchia."""
    n = 2 * (sum(TRA) + len(TRA))            # punti di un anello
    ys = stazioni()
    bm.faces.ensure_lookup_table()
    for k, (a, b) in enumerate(zip(ys, ys[1:])):
        y = (a + b) / 2
        m = 0 if y > 1.53 else PLASTICA if A_CIMA < y < 1.262 else GUARNIZIONE
        for i in (ORLO, n - 1 - ORLO):
            bm.faces[k * n + i].material_index = m


def lato(s, x_min=0.45):
    """Solo le facce del fianco sinistro (s = 1) o destro (s = -1)."""
    return lambda f: f.calc_center_median().x * s > x_min and f.normal.x * s > 0.4


A = D["archi"]
ARCHI = [(A[k]["y"], A[k]["z"], A[k]["r"], 0.47) for k in ("ant", "post")]


def pulito(poli, minimo=0.012):
    """Il contorno di un vetro senza i punti troppo vicini (gradini di pixel): i lati cortissimi fanno punte."""
    out = [poli[0]]
    for p in poli[1:]:
        if math.dist(p, out[-1]) > minimo:
            out.append(p)
    return out if math.dist(out[0], out[-1]) > minimo else out[:-1]


def finestre(off, bm):
    """Apre i vetri disegnati, ognuno con la sua guarnizione nera attorno (nelle foto si vede bene)."""
    c = lambda f: f.calc_center_median()
    # solo le facce che il vetro tocca: ogni lato taglia dritto fino in fondo, e sui montanti i tagli in più macchiano
    alto_ = lambda y0, y1: lambda f: c(f).z > 0.88 and abs(f.normal.z) < 0.85 and y0 < c(f).y < y1
    pb = [(x, max(z, 0.978)) for x, z in D.vetro("parabrezza")]
    pb = [((x - 0.0065), z) for x, z in pb]                                   # il disegno è spostato di 6 mm: al centro
    pb = pulito([(x + 0.013, z) if x > 0 else (x, z) for x, z in pb])
    lu = pulito([(x - 0.0055, z) for x, z in D.vetro("lunotto")])
    prove = [("Windshield", pb, "fronte", 1, lambda f: -0.92 < c(f).y < -0.24 and c(f).z > 0.90 and f.normal.y < -0.2 and abs(c(f).x) < x_bordo(c(f).y), 0.014),
             ("Glass_Rear", lu, "dietro", 1, lambda f: 1.36 < c(f).y < 1.72 and c(f).z > 0.88 and f.normal.y > 0.2 and abs(c(f).x) < x_2(c(f).y), 0.022)]
    for s, lt in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", pulito(D.vetro("porta")), "fianco", s, alto_(-0.56, 0.44), 0.012),
                  (f"Glass_Quarter_{lt}", pulito(D.vetro("quarto")), "fianco", s, alto_(0.46, 1.33), 0.012)]
    for nome, poli, vista, s, scelta, largo in prove:
        for f in kit.taglia_vista(bm, kit.allarga(poli, largo), vista, s, scelta, convesso=True,
                                  soglia=0.25 if vista == "fianco" else 0.08):
            f.material_index = GUARNIZIONE
    kit.apri_vetri(off, bm, [p[:5] for p in prove], convesso=True)


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti o dietro) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def fessure(bm):
    """Fessure: porte (giù dalla cintura, sotto, e su dal montante centrale), bordo davanti del cofano, portellone
    (accanto ai fanali e sopra, dietro il tetto). Quelle lungo il bordo alto le fa `riga_nera`."""
    c = lambda f: f.calc_center_median()
    p = F["porta"]
    solco = lambda *a, **k: kit.solco_vista(bm, *a, materiale=GUARNIZIONE, **k)
    for s in (1, -1):
        solco(p["av"] + p["di"], "fianco", s, largo=0.007, locale=False,
              scelta=lambda f, s=s: lato(s)(f) and -0.95 < c(f).y < 0.9 and c(f).z > 0.18)
        solco([(1.528, 0.943)] + [q for q in R["portellone"] if q[0] >= 1.537], "fianco", s, largo=0.008,
              scelta=lambda f, s=s: c(f).x * s > 0.35 and c(f).y > 1.45)
    solco([(x, y) for y, x in S["portellone_y"]] + [(-x, y) for y, x in reversed(S["portellone_y"][:-1])], "sopra",
          largo=0.008, locale=False, scelta=lambda f: f.normal.z > 0.5 and 1.24 < c(f).y < 1.31 and c(f).z > 1.2)
    fc = M["fessura_cofano"]
    davanti = lambda f: c(f).y < -1.70 and f.normal.y < -0.3
    solco([(-0.655, fc["z"]), (0.655, fc["z"])], "fronte", largo=0.008, scelta=davanti, locale=False)
    for s in (1, -1):
        solco([(s * x, z) for x, z in fc["lato"]], "fronte", largo=0.007, scelta=davanti)
    bm.normal_update()


def plastica_parabrezza(bm):
    """La plastica nera fra cofano e parabrezza (dal disegno di sopra e dalle foto)."""
    c = lambda f: f.calc_center_median()
    dx = [(x, y) for y, x in S["plastica"]]
    poli = dx + [(-x, y) for x, y in reversed(dx[1:])]
    for f in kit.taglia_vista(bm, poli, "sopra", 1, lambda f: f.normal.z > 0.3 and -1.15 < c(f).y < -0.66 and c(f).z > 0.86
                              and abs(c(f).x) < x_bordo(c(f).y) + 0.001,
                              locale=False):
        if f.material_index == 0:
            f.material_index = PLASTICA


def normale_pianta(y):
    """Direzione in fuori della lamiera vista da sopra, sul fianco sinistro alla posizione y."""
    dx = (pianta(y + 0.012) - pianta(y - 0.012)) / 0.024
    n = math.hypot(1.0, dx)
    return 1 / n, -dx / n


def raggi_angolo(s, ys):
    """Raggi per `kit.luce_avvolta` attorno all'angolo di muso o coda, alle posizioni `ys` della pianta."""
    out = []
    for y in ys:
        nx, ny = normale_pianta(y)
        out.append(((s * (pianta(y) + nx * 0.3), y + ny * 0.3), (-s * nx, -ny)))
    return out


def luci_muso(bm, luci):
    f, fr = M["faro"], M["freccia"]
    interno = leggi([(f["z"][0], f["x_basso"]), (f["z"][1], f["x_alto"])])
    for s in (1, -1):
        raggi = lambda z, s=s: [((s * float(x), Y0 - 1), (0.0, 1.0)) for x in np.linspace(interno(z), f["x_fuori"], 5)]
        if not kit.luce_avvolta(luci["Headlights"], bm, raggi, f["z"][0], f["z"][1], kit.rett_luce("faro_rettangolare"), sporge=0.007):
            print("[duo] faro fuori dalla carrozzeria")
        giro = [((s * fr["x"], Y0 - 1), (0.0, 1.0)), ((s * 0.640, Y0 - 1), (0.0, 1.0)), ((s * 0.950, -2.108), (-s, 1.0))] + \
            raggi_angolo(s, [-1.795, -1.77, -1.74, -1.715, fr["y_lato"]])
        if not kit.luce_avvolta(luci["Headlights"], bm, giro, f["z"][0], f["z"][1], kit.rett_luce("freccia_ambra"), sporge=0.007):
            print("[duo] freccia fuori dalla carrozzeria")


def luci_coda(bm, luci):
    f = R["fanale"]
    interno = leggi([(f["z"][0], f["x_basso"]), tuple(f["x_mezzo"]), (f["z"][1], f["x_alto"])])
    for s in (1, -1):
        raggi = lambda z, s=s: [((s * float(x), Y1 + 1), (0.0, -1.0)) for x in np.linspace(interno(z), 0.60, 4)] + \
            [((s * 0.622, Y1 + 1), (0.10 * -s, -1.0))] + raggi_angolo(s, [1.655, 1.64, 1.62, 1.595, f["y_lato"]])
        if not kit.luce_avvolta(luci["Taillights"], bm, raggi, f["z"][0], f["z"][1], kit.rett_luce("fanale_quadro"), sporge=0.007,
                                righe=5):
            print("[duo] fanale fuori dalla carrozzeria")
        rm = f["retromarcia"]
        kit.luce(luci["Taillights"], bm, [(s * x, z) for x, z in kit.riquadro(rm["x"][0], rm["z"][0], rm["x"][1], rm["z"][1], 0.006)][::s],
                 "dietro", kit.rett_luce("retromarcia"), scostamento=0.011)


def muso_e_coda(bm, luci):
    """Griglia in tinta con due asole nere, fari e frecce a filo che girano sull'angolo, fanali, vano della targa."""
    c = lambda f: f.calc_center_median()
    luci_muso(bm, luci)
    luci_coda(bm, luci)
    for z0, z1 in M["griglia"]["asole"]:
        kit.incavo_vista(bm, kit.riquadro(-M["griglia"]["x"], z0, M["griglia"]["x"], z1, 0.006), "fronte", fondo=0.03, bordo=0.003,
                         scelta=lambda f: c(f).y < -1.78 and f.normal.y < -0.5, locale=False)
    v = R["vano_targa"]
    kit.incavo_vista(bm, kit.riquadro(-v["x"], v["z"][0], v["x"], v["z"][1], v["r"]), "dietro", fondo=0.014, bordo=0.006,
                     materiale=None, scelta=lambda f: c(f).y > 1.6 and f.normal.y > 0.5, locale=False)
    bm.normal_update()
    t = R["targa"]
    r = kit.decalco(bm, kit.riquadro(t["x"][0], t["z"][0], t["x"][1], t["z"][1]), "dietro", scostamento=0.004, anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])
    t = M["targa"]
    kit.scatola(luci["Numberplate_Front"], t["x"][0], t["x"][1], t["y"] - 0.006, t["y"] + 0.004, t["z"][0], t["z"][1])


bm_scocca = [None]


def scocca(off, luci):
    bm, _ = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    riga_nera(bm)
    for y in (Y0, Y1):
        kit.tappo_a_strisce(bm, y, [s * x for x in (0.15, 0.30, 0.45, 0.55) for s in (1, -1)] + [0.0], (0.60,))
    kit.tappi_in_triangoli(bm)
    kit.inclina_faccia(bm, Y0, M["profilo"], 0.25, M["arco"], 0.30)
    kit.inclina_faccia(bm, Y1, R["profilo"], 0.15, R["arco"], 0.25)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.73)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    finestre(off, bm)
    if not BLOCCO:
        muso_e_coda(bm, luci)
        plastica_parabrezza(bm)
        fessure(bm)
        for f in bm.faces:                   # sotto le porte la fascia di plastica nera, fra i due passaruota
            c = f.calc_center_median()
            if f.material_index == 0 and -1.0 < c.y < 1.0 and max(v.co.z for v in f.verts) < F["soglia_z"] + 0.004:
                f.material_index = PLASTICA if abs(f.normal.x) > 0.4 else 1
        kit.scurisci_fondo(bm, lambda v: pianta(v.co.y) - abs(v.co.x), Y0 + 0.05, Y1 - 0.04, z_max=0.50)
    bm.normal_update()
    kit.alleggerisci(bm)
    bm.normal_update()
    if not BLOCCO:                           # guscio: non nel vano motore né nel baule sotto la cappelliera
        nascosta = lambda f: all(v.co.y < -0.84 for v in f.verts) or all(v.co.y > 1.20 and v.co.z < 0.86 for v in f.verts)
        kit.guscio_interno(off, bm, ARCHI, z_min=0.33, serve=lambda f: not nascosta(f), materiali=(0, PLASTICA, GUARNIZIONE))
    for f in bm.faces:
        if f.material_index == GUARNIZIONE:
            f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == PLASTICA], kit.UV_PLASTICA)
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm


def rilievi(off, bm):
    """In rilievo: bordi dei passaruota in tinta; di plastica nera la fascia sui fianchi, il gradino sotto le porte, il
    bordo davanti alla ruota dietro, la maniglia della porta e quella del portellone."""
    tinta, nera, buia = bmesh.new(), bmesh.new(), bmesh.new()

    def arco(k, da, a, n):
        w = A[k]
        r = (w["r"] + w["r_labbro"]) / 2
        return [(w["y"] + r * math.cos(t), w["z"] + r * math.sin(t)) for t in np.linspace(da, a, n)], w["r_labbro"] - w["r"]

    def alza(k, z):                          # angolo a cui il bordo dell'arco sta alla quota z
        return math.asin((z - A[k]["z"]) / ((A[k]["r"] + A[k]["r_labbro"]) / 2))

    li = F["listello"]
    zm, alto_l = sum(li["z"]) / 2, li["z"][1] - li["z"][0]
    zg, alto_g = (F["soglia_z"] + F["gradino_soglia_z"]) / 2, F["soglia_z"] - F["gradino_soglia_z"]
    for s in (1, -1):
        for k, da, a, n, dest in (("ant", alza("ant", 0.35), math.pi - alza("ant", 0.52), 12, tinta),
                                  ("post", alza("post", 0.51), math.pi - alza("post", 0.545), 10, tinta),
                                  ("post", math.pi - alza("post", 0.545), math.pi - alza("post", 0.305), 5, nera)):
            linea, largo = arco(k, da, a, n)
            kit.unisci(dest, kit.fascia(bm, linea, largo, "fianco", s, scostamento=0.006 if dest is tinta else 0.010, tondo=0.7))
        for ya, yb in li["tratti"]:
            kit.unisci(nera, kit.fascia(bm, [(float(y), zm) for y in np.linspace(ya, yb, max(2, int((yb - ya) / 0.3) + 1))], alto_l,
                                        "fianco", s, scostamento=0.011, tondo=0.8))
        for ya, yb in ((-0.835, -0.695), (-0.672, 0.352), (0.378, 0.815)):
            kit.unisci(nera, kit.fascia(bm, [(ya, zg), (yb, zg)], alto_g, "fianco", s, scostamento=0.009, tondo=0.5))
        m = F["maniglia"]
        se = F["serratura"]
        for poli in (kit.riquadro(m["y"][0], m["z"][0], m["y"][1], m["z"][1], 0.012), kit.cerchio(se["y"], se["z"], se["r"], 10)):
            r = kit.decalco(bm, poli, "fianco", s, scostamento=0.002, anelli=1)
            if r:
                kit.unisci(buia, r[0])
    t = F["tappo"]                           # tappo del serbatoio, solo a destra
    for dest, r_t, su in ((nera, t["r"], 0.006), (buia, t["r"] * 0.42, 0.009)):
        r = kit.decalco(bm, kit.cerchio(t["y"], t["z"], r_t, 14), "fianco", -1, scostamento=su, anelli=1)
        if r:
            kit.unisci(dest, r[0])
    h = R["maniglia"]
    kit.scatola(nera, -h["x"], h["x"], h["y"] - 0.045, h["y"], h["z"][0], h["z"][1], smusso=0.008)
    kit.disco(buia, (0.0, h["y"] + 0.002, sum(h["z"]) / 2), (0, 1, 0), 0.014, seg=10, spessore=0.006)
    gp = S["griglia_plastica"]
    passo = 2 * gp["x"] / gp["n"]
    for i in range(gp["n"]):
        x = -gp["x"] + passo * (i + 0.5)
        r = kit.decalco(bm, kit.riquadro(x - passo * 0.38, gp["y"][0], x + passo * 0.38, gp["y"][1]), "sopra", scostamento=0.002, anelli=1)
        if r:
            kit.unisci(buia, r[0])
    kit.uv_scatola(tinta, tinta.faces)
    kit.uv_punto(nera, nera.faces, kit.UV_PLASTICA)
    kit.uv_punto(buia, buia.faces)
    kit.unisci(tinta, buia, 1)
    kit.unisci(tinta, nera, 2)
    o = off.oggetto("Body_Seams", tinta, off.m("corpo"), off.m("fessura"), off.m("sotto"))
    kit.liscia(o, 40)


def accessori(off, luci):
    """Specchietti di plastica nera col soffietto, tergicristallo unico, antenna, frecce sui parafanghi."""
    sp, fl = F["specchietto"], F["freccia_lato"]
    (y0, y1), (z0, z1), (x0, x1) = sp["y"], sp["z"], sp["x"]
    bm, specchi = bmesh.new(), bmesh.new()
    for s in (1, -1):
        faccia = [(x0 + 0.012, z0), (x1 - 0.004, z0 + 0.004), (x1, z0 + 0.012), (x1 - 0.004, z1 - 0.012), (x1 - 0.02, z1), (x0 + 0.02, z1),
                  (x0, z1 - 0.02), (x0, z0 + 0.012)]
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        fette = [(y1, 1.0), (y1 - 0.035, 1.0), (y0 + 0.02, 0.86), (y0, 0.55)]            # dal vetro verso il muso
        anelli = [[(s * (cx + (x - cx) * k), y, cz + (z - cz) * k) for x, z in faccia] for y, k in fette]
        testa = kit.loft(anelli)
        kit.unisci(bm, testa)
        v = [specchi.verts.new((s * (cx + (x - cx) * 0.86), y1 + 0.002, cz + (z - cz) * 0.84)) for x, z in faccia]
        f = specchi.faces.new(v)
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        piede = (s * (fianco(sp["piede_y"], z0 + 0.03) - 0.02), sp["piede_y"], z0 + 0.03)
        for r, k in ((0.026, 0.0), (0.021, 0.35), (0.024, 0.55), (0.019, 0.8)):          # soffietto
            a = Vector(piede).lerp(Vector((s * (x0 + 0.01), sp["piede_y"], z0 + 0.035)), k)
            kit.tubo(bm, a, a + Vector((s * 0.022, 0, 0)), r, seg=8, r2=r * 0.88)
    sul_vetro = lambda x, y, su: (x, y, z_sopra(x, y, 0.44) + su)                          # tergicristallo a riposo
    perno = sul_vetro(0.03, -0.915, 0.012)
    lama = [sul_vetro(x, -0.835 + _curva_pb(x), 0.014) for x in (-0.62, -0.48, -0.34, -0.20, -0.06)]
    for a, b in zip(lama, lama[1:]):
        kit.tubo(bm, a, b, 0.006, seg=4)
    kit.tubo(bm, perno, sul_vetro(-0.33, -0.842 + _curva_pb(0.33), 0.022), 0.008, seg=5, r2=0.005)
    kit.disco(bm, (perno[0], perno[1], perno[2] + 0.004), (0, -0.3, 1), 0.018, seg=8, spessore=0.03)
    kit.tubo(bm, (0.0, -0.19, z_alto(-0.19) - 0.004), (0.0, -0.165, z_alto(-0.165) + 0.035), 0.016, seg=8, r2=0.007)      # antenna
    kit.tubo(bm, (0.0, -0.165, z_alto(-0.165) + 0.03), (0.0, 0.02, z_alto(-0.165) + 0.24), 0.003, seg=4)
    bm.normal_update()
    kit.uv_punto(bm, bm.faces, kit.UV_PLASTICA)
    kit.uv_scatola(specchi, specchi.faces)
    kit.unisci(bm, specchi, 1)
    o = off.oggetto("Body_Mirrors", bm, off.m("sotto"), off.m("cromo"))
    kit.liscia(o, 40)
    ar = kit.rett_luce("freccia_tonda")
    for s in (1, -1):
        kit.luce_tonda(luci["Headlights"], (s * (fianco(fl["y"], fl["z"]) + 0.002), fl["y"], fl["z"]), (s, 0, 0), fl["r"], ar, seg=10,
                       spessore=0.006, bombatura=0.008, anelli=2, fianchi=((ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2))


def interni(off):
    """Sedili davanti coi poggiatesta, divano, cruscotto, volante a sinistra, leva, cappelliera, pannelli delle porte."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.09, s * 0.58))
        kit.prisma(bm, [(-0.28, 0.27), (0.20, 0.27), (0.22, 0.46), (-0.28, 0.48)], 0, *xs)       # seduta
        kit.prisma(bm, [(0.16, 0.44), (0.30, 0.44), (0.44, 0.98), (0.32, 1.00)], 0, *xs)         # schienale
        kit.prisma(bm, [(0.37, 1.02), (0.45, 1.01), (0.48, 1.14), (0.41, 1.15)], 0, *sorted((s * 0.22, s * 0.45)))
        kit.scatola(bm, *sorted((s * 0.705, s * 0.722)), -0.78, 0.82, 0.24, 0.62)                 # pannello della porta
    kit.prisma(bm, [(0.62, 0.27), (1.08, 0.27), (1.08, 0.46), (0.60, 0.48)], 0, -0.60, 0.60)     # divano
    kit.prisma(bm, [(1.02, 0.44), (1.16, 0.44), (1.28, 0.93), (1.17, 0.95)], 0, -0.60, 0.60)
    kit.prisma(bm, [(-0.78, 0.62), (-0.56, 0.62), (-0.53, 0.86), (-0.62, 0.92), (-0.78, 0.92)], 0, -0.61, 0.61)  # cruscotto
    kit.prisma(bm, [(-0.62, 0.92), (-0.52, 0.90), (-0.56, 0.98), (-0.64, 0.98)], 0, 0.16, 0.52)   # palpebra degli strumenti
    kit.scatola(bm, -0.58, 0.58, 1.26, 1.60, 0.885, 0.915)                                       # cappelliera
    kit.scatola(bm, -0.07, 0.07, -0.60, 0.55, 0.22, 0.30, smusso=0.02)                           # tunnel
    kit.scatola(bm, -0.70, 0.70, -0.82, 0.80, 0.244, 0.256)        # pavimento: senza, dai vetri si vede la strada
    kit.scatola(bm, -0.46, 0.46, 0.80, 1.16, 0.244, 0.256)         # fra le vasche delle ruote dietro
    kit.tubo(bm, (0.0, -0.20, 0.29), (0.0, -0.13, 0.58), 0.010, seg=6)                           # leva
    c = Vector((0.34, -0.40, 0.89))                                                               # volante
    n = Vector((0.0, 0.88, 0.47)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.185 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.013, seg=5)
    for t in (0.0, math.pi, -math.pi / 2):
        kit.tubo(bm, c, c + (u * math.cos(t) + w * math.sin(t)) * 0.185, 0.010, seg=4)
    kit.tubo(bm, c, c - n * 0.28, 0.024, seg=6)                                                  # piantone
    kit.scatola(bm, -0.11, 0.11, -0.40, -0.375, 1.195, 1.255, smusso=0.01)                       # specchietto interno
    kit.tubo(bm, (0.0, -0.385, 1.25), (0.0, -0.365, 1.29), 0.008, seg=5)
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def paraurti(off):
    """Paraurti di plastica nera: gusci che avvolgono gli angoli fino ai passaruota, con la piega a metà e la gonna
    sotto; davanti la bocca con la griglia."""
    fuori = kit.tab(D["contorni"]["mezza"])
    for nome, P, davanti in (("Bumper_Front", M["paraurti"], True), ("Bumper_Rear", R["paraurti"], False)):
        if davanti:
            ys = [-1.9415, -1.937, -1.93, -1.92, -1.905, -1.885, -1.86, -1.825, -1.78, -1.70, -1.58, -1.47, P["y_fine"] - 0.005]
        else:
            ys = [1.7605, 1.757, 1.75, 1.742, 1.73, 1.715, 1.695, 1.665, 1.62, 1.55, 1.47, P["y_fine"] + 0.005]
        y_punta = min(p[1] for p in P["profilo"]) if davanti else max(p[1] for p in P["profilo"])
        pts = [(float(np.interp(y, *fuori)), y) for y in ys]
        pts = [(0.0, y_punta), (0.14, y_punta + (0.002 if davanti else -0.001))] + \
              [(x, max(y, y_punta + 0.004) if davanti else min(y, y_punta - 0.003)) for x, y in pts if x > 0.2]
        bm = kit.paraurti_a_profilo(pts, P["profilo"], P["lato"], P["y_fine"], P["scende"], P["piega_z"])
        bm, vasche = kit.passaruota(bm, ARCHI)
        vasche.free()
        if davanti and not BLOCCO:
            b = P["bocca"]
            kit.incavo_vista(bm, kit.riquadro(-b["x"], b["z"][0], b["x"], b["z"][1], 0.01), "fronte", fondo=0.03, bordo=0.004,
                             scelta=lambda f: f.normal.y < -0.5 and f.calc_center_median().y < -1.88, locale=False)
        bm.normal_update()
        kit.alleggerisci(bm)
        kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 0], kit.UV_PLASTICA)
        kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
        o = off.oggetto(nome, bm, off.m("sotto"), off.m("fessura"))
        kit.liscia(o, 40)


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2),
                       ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


CERCHIO = "Wheels_Rally_Mesh"                # coppa piena con le asole attorno e i bulloni al centro, come la vera
BLOCCO = "blocco" in kit.argomenti()         # solo la forma, senza dettagli: per il primo controllo sul disegno


def main():
    off = kit.Officina("fiet_duo")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = scocca(off, luci)
    bm_scocca[0] = bm.copy()                 # la scocca finita, per appoggiarci i rilievi
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"), off.m("sotto"))
    kit.liscia(o, 35, pesata=True)
    paraurti(off)
    ruote(off)
    if not BLOCCO:
        rilievi(off, bm_scocca[0])
        accessori(off, luci)
        interni(off)
        r = D["ruote"]
        kit.sottoscocca(off, Y0 + 0.30, Y1 - 0.20, lambda y: pianta(y) - 0.16, lambda y: z_fondo(y) - 0.034,
                        [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                        motore="davanti", trazione="davanti", scarico=1, luce=0.15)
        for nome, bl in luci.items():
            off.oggetto(nome, bl, off.m("targa" if nome.startswith("Number") else "luci"))
    off.consegna(kit.argomenti()[0] if kit.argomenti() else None)


if __name__ == "__main__":
    main()
