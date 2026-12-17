"""Ricetta: Lancetta Epsilon, rifatta da zero coi riferimenti trovati online (banco di prova della skill
salento-veicolo-da-disegni: è la stessa auto della serie "Asti Stradale '89" (id 466), che si guarda SOLO alla
fine per misurare quanto ci siamo andati vicino).

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 13963 "1991 Lancia Delta Integrale Evo hatchback", CC BY 4.0, 1745x1001 px
  al tratto, ~294 px/m. Letto con Tools/tavola_disegno.py: misure in lancetta_epsilon_disegno.json.
  Comanda il fianco (scala dalla lunghezza 3,90 m); davanti era disegnata l'1,4% più grande, dietro il 5% più
  stretta, sopra girata di 0,46 gradi: corretti nella tavola, ora le viste vanno d'accordo entro l'1%.
- scheda tecnica (en.wikipedia.org/wiki/Lancia_Delta, voce Integrale Evo; schede 16v): lunghezza 3,898-3,900,
  passo 2,479, altezza 1,365, larghezza 1,700 (16v) - 1,770 (Evo), gomme 205/50 R15.
  Dal disegno: lunghezza 3,897, passo 2,459, altezza 1,35, larghezza 1,72-1,73, gomme 0,590.
Muso verso -Y, sinistra = +X, terra a z = 0.

La carrozzeria è fatta con kit.scafo_a_binari: le linee di stile del disegno, portate in 3D (fianco + larghezza da
sopra, da davanti o da dietro), sono i binari; le sezioni passano per i binari. Paraurti, passaruota allargati,
specchietti e spoiler sono pezzi a parte, come nell'auto vera.

Uso: blender -b --python Modelli/officina/lancetta_epsilon.py [-- <cartella di uscita>]
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import kit                                   # noqa: E402

D = json.load(open(os.path.join(QUI, "lancetta_epsilon_disegno.json")))
C, L = D["contorni"], D["linee"]

Y0, Y1 = -1.89, 1.878                        # faccia davanti (fari, griglia) e dietro (fanali) della scocca


def tab(pts):
    """[(a, b)] -> due array in ordine di a, con le a ripetute mediate (i gradini del tratto)."""
    d = {}
    for a, b in pts:
        d.setdefault(round(a, 4), []).append(b)
    a = np.array(sorted(d))
    return a, np.array([np.mean(d[k]) for k in sorted(d)])


def liscia_linea(pts, passo=0.02, finestra=5, da=None, a=None):
    """Ricampiona una linea [(y, z)] ogni `passo` e la liscia con una media mobile: via i gradini dei pixel."""
    y, z = tab(pts)
    da = y[0] if da is None else da
    a = y[-1] if a is None else a
    ys = np.arange(da, a + 1e-9, passo)
    zs = np.interp(ys, y, z)
    if finestra > 1:
        k = np.ones(finestra) / finestra
        zz = np.convolve(np.pad(zs, finestra // 2, mode="edge"), k, mode="valid")
        zs = zz[:len(ys)]
    return [(float(p), float(q)) for p, q in zip(ys, zs)]


MY, MW = tab(C["mezza"])
FZ, FW = tab(C["fronte"])
DZ, DW = tab(C["dietro"])
SY, SZ = tab(C["fianco_sopra"])
GY, GZ = tab(C["fianco_sotto"])


def mezza(y):
    return float(np.interp(y, MY, MW))


def fronte(z):
    return float(np.interp(z, FZ, FW))


def dietro(z):
    return float(np.interp(z, DZ, DW))


def sotto(y):
    return float(np.interp(y, GY, GZ))


def dentro(x, z):
    """Un punto non esce dalla sagoma vista da davanti; sopra la cintura nemmeno da quella vista da dietro (sotto,
    il dietro del disegno è più stretto delle altre viste)."""
    x = min(x, fronte(z) - 0.002)
    return min(x, dietro(z) - 0.002) if z > 0.80 else x


def linea(nome, **k):
    return liscia_linea(L[nome]["punti"], **k)


# ---- binari (linee di stile in 3D), dal centro in alto al centro in basso ---------------------------------
def binari():
    # 0: profilo in mezzeria (cofano, parabrezza, tetto, lunotto) = sagoma alta del fianco, senza le spazzole
    # dei tergicristalli che sporgono (alla base del parabrezza e sul lunotto)
    alto = [(y, z) for y, z in zip(SY, SZ) if Y0 - 0.01 <= y <= Y1 + 0.01
            and not (-0.97 < y < -0.83) and not (1.62 < y < 1.85)]
    alto = liscia_linea(alto, passo=0.015, finestra=3, da=Y0, a=Y1)
    z_alto = lambda y: float(np.interp(y, [p[0] for p in alto], [p[1] for p in alto]))
    b0 = kit.binario(alto, 0.0)

    # 1: bordo alto = bordo del cofano, montante del parabrezza, bordo del tetto, bordo del lunotto
    b1 = [(0.695, Y0, z_alto(Y0) - 0.006)]
    for y, z in linea("s_cofano"):
        if y > -0.93:
            break
        b1.append((0.695 + 0.03 * (y - Y0) / (-0.93 - Y0), y, z))
    for y, z in linea("s_montante_a", finestra=3):
        b1.append((dentro(1.0, z) - 0.004, y, z))
    for y, z in linea("s_tetto_bordo"):
        if y < b1[-1][1] + 0.02 or y > 1.18:
            continue
        b1.append((dentro(1.0, z) - 0.004, y, z))
    for y in np.arange(1.20, Y1 + 1e-9, 0.03):
        z = z_alto(y) - 0.012
        b1.append((dentro(1.0, z) - 0.004, float(y), z))
    b1.sort(key=lambda p: p[1])

    # 2: cintura = cresta del parafango davanti, poi base dei finestrini fino alla coda
    cin = linea("s_cresta") + [p for p in linea("s_cintura") if p[0] > -0.70]
    cin = [(Y0, cin[0][1])] + cin + [(Y1, cin[-1][1])]
    b2 = kit.binario(cin, lambda y, z: dentro(mezza(y) - 0.035, z))

    # 3: spalla (piega lungo tutto il fianco, ~0,66 m), 4: listello (0,55 m), 5: fondo delle porte (~0,29 m)
    sp = linea("s_spalla_E")
    sp = [(Y0, sp[0][1])] + sp + [(Y1, sp[-1][1])]
    b3 = kit.binario(sp, lambda y, z: dentro(mezza(y) - 0.006, z))
    b4 = kit.binario([(float(y), 0.553) for y in np.arange(Y0, Y1, 0.05)] + [(Y1, 0.553)],
                     lambda y, z: dentro(mezza(y), z))
    b5 = kit.binario([(float(y), 0.29) for y in np.arange(Y0, Y1, 0.05)] + [(Y1, 0.29)],
                     lambda y, z: dentro(mezza(y) - 0.03, z))

    # 6: bordo del fondo (sagoma bassa del fianco, i paraurti a parte), 7: fondo in mezzeria
    fondo = [(float(y), min(max(sotto(y), 0.175), 0.25)) for y in np.arange(Y0, Y1 + 1e-9, 0.05)]
    b6 = kit.binario(fondo, lambda y, z: dentro(mezza(y) - 0.09, z))
    b7 = kit.binario([(y, max(z, 0.195)) for y, z in fondo], 0.0)
    return [b0, b1, b2, b3, b4, b5, b6, b7]


# stazioni: fitte al muso, alla base del parabrezza, all'attacco del tetto, alla fine del tetto e alla coda
def stazioni():
    s = set()
    for a, b, passo in ((Y0, Y0 + 0.12, 0.03), (Y0 + 0.12, -1.0, 0.16), (-1.0, -0.6, 0.06), (-0.6, -0.3, 0.10),
                        (-0.3, -0.1, 0.05), (-0.1, 1.05, 0.19), (1.05, 1.30, 0.05), (1.30, Y1 - 0.12, 0.12),
                        (Y1 - 0.12, Y1, 0.03)):
        for y in np.arange(a, b, passo):
            s.add(round(float(y), 4))
    s.add(Y1)
    return sorted(s)


TRA = [2, 1, 1, 1, 1, 1, 0]                  # punti in più fra un binario e il successivo
SPIGOLI = (1, 2, 3, 6)


def finestre(off, bm):
    """Apre i vetri disegnati: porte e quarto sui due fianchi, parabrezza da davanti, lunotto da dietro. Il vetro
    della porta davanti si chiama come nella serie (Glass_Driver a sinistra, Glass_Passanger a destra): il
    convertitore ci ricava lo sportello che si apre. Ritorna le guarnizioni (bmesh) da unire alla carrozzeria."""
    V = D["vetri"]
    alto = lambda f: f.calc_center_median().z > 0.80 and abs(f.normal.z) < 0.85
    def parabrezza(f):          # agli angoli bassi il raccordo col cofano è quasi piano: resta carrozzeria
        c = f.calc_center_median()
        return -1.0 < c.y < -0.2 and c.z > 0.85 and not (abs(c.x) > 0.4 and f.normal.z > 0.9)
    prove = [("Windshield", V["parabrezza"]["punti"], "fronte", 1, parabrezza),
             ("Glass_Rear", V["lunotto"]["punti"], "dietro", 1,
              lambda f: f.calc_center_median().y > 1.0 and f.calc_center_median().z > 0.85)]
    for s, lato in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", V["porta_ant"]["punti"], "fianco", s, alto),
                  (f"Glass_Side_{lato}", V["porta_post"]["punti"], "fianco", s, alto),
                  (f"Glass_Quarter_{lato}", V["quarto"]["punti"], "fianco", s, alto)]
    guarnizioni = []
    for nome, poli, vista, s, scelta in prove:
        soglia = 0.08 if vista != "fianco" else 0.25           # parabrezza e lunotto raccordano col cofano
        facce = set(kit.taglia_vista(bm, poli, vista, s, scelta, locale=True, soglia=soglia))
        vetro, guarn = kit.apri_finestra(bm, lambda f: f in facce)
        off.oggetto(nome, vetro, off.m("vetro"))
        guarnizioni.append(guarn)
    return guarnizioni


def scocca(off, luci):
    bm, anelli = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    a = D["archi"]
    archi = [(a["ant"]["y"], a["ant"]["z"], a["ant"]["r"], 0.58), (a["post"]["y"], a["post"]["z"], a["post"]["r"], 0.58)]
    bm, vasche = kit.passaruota(bm, archi, x_fuori=0.80)
    vasche.free()                            # la scocca è chiusa: il taglio lascia già la vasca dentro l'arco
    for f in kit.facce_passaruota(bm, archi):
        f.material_index = 1
    for g in finestre(off, bm):
        kit.unisci(bm, g, 1)
    F = D["fianco_dettagli"]
    lato = lambda s: (lambda f: f.calc_center_median().x * s > 0.55 and f.normal.x * s > 0.5)   # solo il fianco
    for s in (1, -1):
        for f in kit.taglia_vista(bm, F["vela"], "fianco", s, lato(s), locale=True):   # vela nera dello specchio
            f.material_index = 1
    bm.normal_update()
    vicino_arco = lambda c: any(math.hypot(c.y - y, c.z - z) < r + 0.08 for y, z, r, _ in archi)
    off.oggetto("Interior_Shell", kit.parete_interna(bm, scelta=lambda f: f.material_index == 0 and
                                                     not vicino_arco(f.calc_center_median())),
                off.m("interni"))
    # fessure delle porte e dello sportellino, maniglie incassate
    for s in (1, -1):
        for k in ("porta_ant_fronte", "porta_ant_davanti", "porte_fondo", "porte_in_mezzo", "porta_post_dietro"):
            kit.solco_vista(bm, F[k], "fianco", s, scelta=lato(s))
        kit.solco_vista(bm, F["benzina"] + F["benzina"][:1], "fianco", s, largo=0.006, scelta=lato(s))
        for k in ("maniglia_ant", "maniglia_post"):
            kit.incavo_vista(bm, F[k], "fianco", s, fondo=0.012, scelta=lato(s), bordo=0.004)
    for s in (1, -1):                          # listello lungo il fianco: doppia riga del disegno
        kit.solco_vista(bm, [(-0.70, 0.551), (1.00, 0.551)], "fianco", s, largo=0.010, fondo=0.003,
                        scelta=lato(s))
    muso_e_coda(bm, luci)
    bordi_passaruota(off, bm)
    kit.alleggerisci(bm)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 50)
    return anelli


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti o dietro) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def rq(d, r=None):
    """Riquadro da un dizionario {"x": [a, b], "z": [c, d]} (o "y" al posto di "z", vista da sopra)."""
    v = d["z"] if "z" in d else d["y"]
    return kit.riquadro(d["x"][0], v[0], d["x"][1], v[1], d.get("r", 0.0) if r is None else r)


def muso_e_coda(bm, luci):
    """Muso: alloggi neri dei quattro fari tondi e griglia; cofano: le tre prese d'aria; coda: fanali, vano della
    targa e maniglia del portellone. Fari, fanali e targa finiscono nei bmesh di `luci`."""
    M, R, T = D["muso"], D["coda"], D["cofano"]
    davanti = lambda f: f.calc_center_median().y < -1.70
    dietro_ = lambda f: f.calc_center_median().y > 1.70
    for p in coppia(rq(M["alloggio_fari"])):
        kit.incavo_vista(bm, p, "fronte", fondo=0.012, scelta=davanti, bordo=0.006)
    for p in coppia(rq(M["griglia"])):
        kit.incavo_vista(bm, p, "fronte", fondo=0.02, scelta=davanti, bordo=0.006)
    sopra = lambda f: f.normal.z > 0.5 and f.calc_center_median().y < -0.9
    kit.incavo_vista(bm, rq(T["presa_centrale"], 0.012), "sopra", fondo=0.012, scelta=sopra, bordo=0.004)
    for p in (rq(T["prese_laterali"], 0.012), kit.specchia_u(rq(T["prese_laterali"], 0.012))):
        kit.incavo_vista(bm, p, "sopra", fondo=0.012, scelta=sopra, bordo=0.004)
    kit.incavo_vista(bm, rq(R["vano_targa"]), "dietro", fondo=0.012, materiale=None, scelta=dietro_, bordo=0.006)
    kit.incavo_vista(bm, rq(R["maniglia"], 0.01), "dietro", fondo=0.01, scelta=dietro_, bordo=0.003)
    bm.normal_update()
    f = M["fari"]
    for x in f["x"]:
        for xx in (x, -x):
            if not kit.luce(luci["Headlights"], bm, kit.cerchio(xx, f["z"], f["r"], 12), "fronte",
                            kit.rett_luce("faro_tondo")):
                print("[lancetta] faro fuori dalla carrozzeria", xx)
    for p in coppia(R["fanale"]):
        if not kit.luce(luci["Taillights"], bm, p, "dietro", kit.rett_luce("fanale_quadro")):
            print("[lancetta] fanale fuori dalla carrozzeria")
    for p in coppia(rq(R["retromarcia"])):
        kit.luce(luci["Taillights"], bm, p, "dietro", kit.rett_luce("retromarcia"))
    r = kit.decalco(bm, rq(R["targa"]), "dietro", scostamento=0.003, anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])


def bordi_passaruota(off, bm, largo=0.045, sporge=0.012):
    """Bordo in rilievo attorno agli archi (i parafanghi allargati dell'Integrale): dal paraurti alla
    minigonna, sopra la ruota."""
    a = D["archi"]
    out = bmesh.new()
    for k, z_av, z_di in (("ant", 0.553, 0.29), ("post", 0.29, 0.555)):
        yc, zc, r = a[k]["y"], a[k]["z"], a[k]["r"] + largo / 2 + 0.004
        f0 = math.asin(max(-1.0, min(1.0, (z_di - zc) / r)))              # lato verso la coda
        f1 = math.pi - math.asin(max(-1.0, min(1.0, (z_av - zc) / r)))    # lato verso il muso
        arco = [(yc + r * math.cos(f), zc + r * math.sin(f)) for f in np.linspace(f0, f1, 16)]
        for s in (1, -1):
            kit.unisci(out, kit.fascia(bm, arco, largo, "fianco", s, scostamento=sporge))
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Arches", out, off.m("corpo"))
    kit.liscia(o, 50)


def interni(off):
    """Sedili, cruscotto, volante (guida a sinistra, +X) e tunnel: quello che si vede dai vetri."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.14, s * 0.60))
        kit.prisma(bm, [(-0.30, 0.28), (0.20, 0.28), (0.22, 0.44), (-0.30, 0.46)], 0, *xs)       # seduta
        kit.prisma(bm, [(0.16, 0.42), (0.30, 0.42), (0.46, 0.92), (0.34, 0.94)], 0, *xs)         # schienale
        kit.prisma(bm, [(0.38, 0.94), (0.50, 0.93), (0.53, 1.06), (0.42, 1.07)], 0,
                   *sorted((s * 0.27, s * 0.47)))                                                # poggiatesta
    kit.prisma(bm, [(0.72, 0.28), (1.15, 0.28), (1.15, 0.44), (0.70, 0.46)], 0, -0.62, 0.62)    # divano
    kit.prisma(bm, [(1.08, 0.42), (1.22, 0.42), (1.32, 0.86), (1.20, 0.88)], 0, -0.62, 0.62)
    kit.prisma(bm, [(-0.90, 0.60), (-0.66, 0.60), (-0.60, 0.78), (-0.68, 0.86), (-0.86, 0.86)], 0,
               -0.56, 0.56)                                                # cruscotto, fuori dai passaruota
    kit.scatola(bm, 0.22, 0.52, -0.80, -0.66, 0.84, 0.91, smusso=0.01)                          # strumenti
    kit.scatola(bm, -0.10, 0.10, -0.70, 0.05, 0.26, 0.52, smusso=0.02)                          # tunnel
    kit.tubo(bm, (0.0, -0.20, 0.50), (0.0, -0.24, 0.66), 0.012, seg=6)                          # leva
    c = Vector((0.37, -0.52, 0.84))                                                              # volante
    n = Vector((0.0, 0.85, 0.53)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.18 for t in np.linspace(0, 2 * math.pi, 11)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.014, seg=5)
    for t in (0.0, math.pi, 1.5 * math.pi):
        kit.tubo(bm, c, c + (u * math.cos(t) + w * math.sin(t)) * 0.18, 0.01, seg=4)
    kit.tubo(bm, c, c - n * 0.25, 0.025, seg=6)                                                  # piantone
    kit.uv_scatola(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def specchietti(off):
    """Specchietti col colore della carrozzeria (vanno con lo sportello), vetro scuro dietro."""
    S = D["fianco_dettagli"]["specchietto"]
    (y0, y1), (z0, z1), (x0, x1) = S["y"], S["z"], S["x"]
    bm = bmesh.new()
    for s in (1, -1):
        testa = kit.scatola(bm, *sorted((s * x0, s * x1)), y0, y1, z0, z1, smusso=0.018)
        kit.scatola(bm, *sorted((s * (x0 - 0.06), s * (x0 + 0.01))), y0 + 0.03, y1 - 0.04, z0 + 0.02, z0 + 0.06,
                    smusso=0.008)                                              # braccio verso la vela
        bm.normal_update()
        for f in testa:
            if f.is_valid and f.normal.y > 0.9:
                f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body_Mirrors", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 40)


def paraurti(off, luci):
    """Paraurti davanti e dietro, pezzi a parte: anelli orizzontali dentro le tre sagome (profilo del fianco riga
    per riga, larghezza da davanti/dietro e da sopra), poi tagliati dai passaruota."""
    MZ, MYm = tab(C["fianco_muso"])
    CZ, CYc = tab(C["fianco_coda"])
    a = D["archi"]
    def poli_fianco(zs, y_fronte, y_fine, z_basso):
        su = [(y_fronte(z), z) for z in zs]
        return su + [(y_fine, zs[-1]), (y_fine, z_basso)]
    def poli_lato(tab_w, z0, z1):
        pts = [(w, z) for z, w in zip(*tab_w) if z0 <= z <= z1]
        return pts + [(-w, z) for w, z in reversed(pts)]
    def poli_sopra(y0, y1):
        pts = [(mezza(y), y) for y in np.arange(y0, y1, 0.01)]
        return pts + [(-x, y) for x, y in reversed(pts)]
    # davanti: dalla faccia (fino a -1,953) al passaruota; sotto, lo spoiler scende fino a 0,24 m
    zs = [0.24, 0.27, 0.30, 0.33, 0.36, 0.39, 0.42, 0.47, 0.51, 0.53, 0.545, 0.553]
    y_av = lambda z: float(np.interp(z, MZ, MYm)) + 0.003
    sag = {"fianco": poli_fianco(zs, y_av, -1.40, 0.24), "fronte": poli_lato((FZ, FW), 0.20, 0.57),
           "sopra": poli_sopra(-1.99, -1.39)}
    bm = kit.scafo_ad_anelli(sag, zs, muso=y_av, r_av=0.09, r_di=0.01)
    bm, v1 = kit.passaruota(bm, [(a["ant"]["y"], a["ant"]["z"], a["ant"]["r"], 0.58)])
    v1.free()
    M = D["muso"]
    davanti = lambda f: f.normal.y < -0.5
    for presa in M["prese_paraurti"]:
        for p in coppia(rq(presa, 0.01)):
            kit.incavo_vista(bm, p, "fronte", fondo=0.025, scelta=davanti, bordo=0.004)
    kit.incavo_vista(bm, rq(M["griglia_bassa"], 0.02), "fronte", fondo=0.02, scelta=davanti, bordo=0.005)
    bm.normal_update()
    for p in coppia(rq(M["frecce"], 0.008)):
        kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce("freccia_arancio"))
    for p in coppia(rq(M["fendinebbia"], 0.01)):
        kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce("fendinebbia"))
    kit.alleggerisci(bm)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Bumper_Front", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 45)
    # dietro: dal passaruota alla coda (fino a 1,953), da 0,30 a 0,555 m
    zs = [0.30, 0.33, 0.36, 0.39, 0.42, 0.46, 0.50, 0.53, 0.545, 0.555]
    y_di = lambda z: float(np.interp(z, CZ, CYc)) - 0.003
    sag = {"fianco": [(1.48, z) for z in (zs[0], zs[-1])] + [(y_di(z), z) for z in reversed(zs)],
           "fronte": poli_lato((DZ, DW), 0.26, 0.58), "sopra": poli_sopra(1.47, 1.99)}
    bm = kit.scafo_ad_anelli(sag, zs, r_av=0.01, r_di=0.09)
    bm, v1 = kit.passaruota(bm, [(a["post"]["y"], a["post"]["z"], a["post"]["r"], 0.58)])
    v1.free()
    kit.alleggerisci(bm)
    kit.uv_scatola(bm, bm.faces)
    o = off.oggetto("Bumper_Rear", bm, off.m("corpo"))
    kit.liscia(o, 45)


def ruote(off):
    r = D["ruote"]
    for nome, k, x in (("Wheel_FL", "ant", 0.69), ("Wheel_FR", "ant", -0.69),
                       ("Wheel_RL", "post", 0.70), ("Wheel_RR", "post", -0.70)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], 0.205, cerchio="Wheel_Turin",
                  fuori=1 if x > 0 else -1)


def main():
    off = kit.Officina("lancetta_epsilon")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear")}
    scocca(off, luci)
    paraurti(off, luci)
    specchietti(off)
    interni(off)
    ruote(off)
    off.oggetto("Headlights", luci["Headlights"], off.m("luci"))
    off.oggetto("Taillights", luci["Taillights"], off.m("luci"))
    off.oggetto("Numberplate_Rear", luci["Numberplate_Rear"], off.m("targa"))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv:                                 # prova: triangoli per il confronto e .blend per i render
        kit.salva_triangoli(off, os.path.join(argv[0], "lancetta_epsilon_triangoli.npz"))
        off.pulisci()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(argv[0], "lancetta_epsilon.blend"))
    else:
        off.esporta_zip("lancetta_epsilon_officina.zip")


if __name__ == "__main__":
    main()
