"""Ricetta: Fiet 128, utilitaria italiana a due volumi degli anni '70 (veicolo 402 del gioco), fatta da zero coi
riferimenti trovati online.

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 4441 "Fiat 127 Hatchback 1975", CC BY 4.0, 1315x731 px al tratto, 246,3 px/m
  (appena sotto i 250 della skill: è il più grande che c'è, nitido, e torna con le sue quote di fabbrica).
  Letto con Tools/tavola_disegno.py (calibrazione in fiet_128_tavola.json): misure in fiet_128_disegno.json.
  Comanda il fianco; il dietro è disegnato più largo e più basso, il sopra l'1% più stretto: corretti nella tavola.
  È la due porte col baule (il lunotto è fisso), allestimento coi paraurti con la gomma.
- scheda tecnica (it.wikipedia.org/wiki/Fiat_127, en.wikipedia.org/wiki/Fiat_127 e le quote di fabbrica sulla
  tavola getoutlines 4442, aperte e lette): lunghezza 3,595 (3,635 coi paraurti con la gomma), larghezza 1,527,
  altezza 1,36-1,37 (1,325 nella voce inglese), passo 2,225, carreggiate 1,280 / 1,295, sbalzi 0,65 / 0,76,
  gomme 135 SR 13, motore davanti di traverso, trazione davanti.
  Dal disegno: lunghezza 3,63 coi paraurti, passo 2,225, altezza 1,345 (è disegnata a pieno carico), larghezza 1,53.
Muso verso -Y, sinistra = +X, terra a z = 0.

Carrozzeria con kit.scafo_a_binari: mezzeria, bordo alto (cucitura del cofano, montante A, gronda, spigolo della
coda), base dei vetri, piega della spalla, fianco, piega bassa, soglia, fondo. Il muso pende in avanti e la coda
rientra verso il basso (kit.inclina_faccia).

Uso: blender -b --python Modelli/officina/fiet_128.py -- <cartella>   prova: .blend, triangoli e zip lì
     blender -b --python Modelli/officina/fiet_128.py                 zip in Modelli/veicoli_esterni/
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

D = kit.Disegno(os.path.join(QUI, "fiet_128_disegno.json"))
M, R, F, S = D["muso"], D["coda"], D["fianco_dettagli"], D["sopra_dettagli"]

Y0, Y1 = M["faccia_y"], R["faccia_y"]        # punta del muso e della coda (lamiera)
Z_GRONDA, X_GRONDA = 1.252, 0.578
A_PIEDE, A_CIMA = -0.70, -0.36               # montante A: piede sul parafango, cima alla gronda

# fianchi visti da sopra: angoli molto tondi davanti e dietro (agli estremi la vista da sopra è il paraurti: la
# scocca è la linea dentro)
_P = kit.tab(M["pianta"] + [(-1.50, 0.708), (-1.40, 0.722), (-1.30, 0.742), (-1.20, 0.757), (-1.05, 0.765), (1.10, 0.765),
                            (1.25, 0.757), (1.35, 0.742), (1.45, 0.722), (1.55, 0.71)] + R["pianta"])
# abitacolo e spalla visti da davanti e da dietro: mezza larghezza a ogni quota (a 0,865 c'è il gradino dei vetri)
_TZ = [0.67, 0.73, 0.79, 0.85, 0.87, 0.92, 1.00, 1.10, 1.20, 1.26]
_TX = [0.765, 0.744, 0.731, 0.706, 0.684, 0.668, 0.642, 0.612, 0.59, 0.575]


def pianta(y):
    return float(np.interp(y, *_P))


def tx(z):
    return float(np.interp(z, _TZ, _TX))


# profilo in mezzeria = sagoma alta del fianco senza paraurti
_alto = kit.liscia_linea([(y, z) for y, z in D["contorni"]["fianco_sopra"] if Y0 + 0.04 <= y <= Y1 - 0.03],
                         passo=0.015, finestra=3, da=Y0, a=Y1)
_AY, _AZ = np.array([p[0] for p in _alto]), np.array([p[1] for p in _alto])
_AZ[0], _AZ[1], _AZ[2] = 0.768, 0.786, 0.795                    # spigolo alto del muso
_k = _AY > 1.72                              # coda: dritta fino allo spigolo (nel disegno lì c'è il labbro del baule)
_AZ[_k] = np.interp(_AY[_k], [1.72, 1.79, 1.805, Y1], [float(np.interp(1.72, _AY, _AZ)), 0.722, 0.708, 0.69])


def z_alto(y):
    return float(np.interp(y, _AY, _AZ))


_piega = kit.tab(D.punti("spalla_av") + D.punti("spalla") + [(1.30, 0.885), (1.45, 0.895)])
_gronda = kit.tab(D.punti("gronda") + D.punti("gronda_di") + [(Y1, 0.69)])


def z_gronda(y):
    """Bordo alto dietro al montante A: gronda del tetto, poi lo spigolo fra fianco e coda inclinata."""
    return min(float(np.interp(y, *_gronda)), z_alto(y) - 0.006)


def z_piega(y):
    """Piega della spalla: cresta del parafango davanti, bordo alto della porta, sale verso la coda."""
    z = min(float(np.interp(y, *_piega)), z_alto(y) - 0.03)
    return min(z, z_gronda(y) - 0.024) if y > 0.9 else z


def z_base(y):
    """Base dei vetri (4 cm sopra la piega); davanti al montante A è il dorso del parafango."""
    if y < -0.88:
        return z_alto(y) - 0.012
    z = z_piega(y) + 0.043
    if y < A_PIEDE:
        t = (y + 0.88) / (A_PIEDE + 0.88)
        return (1 - t) * (z_alto(-0.88) - 0.012) + t * z
    return min(z, z_gronda(y) - 0.012) if y > 0.9 else z


def z_fondo(y):
    """Bordo basso della scocca: gonna sotto il muso, soglia fra le ruote, gonna sotto la coda."""
    g, h = M["gonna"]["profilo"], R["gonna"]["profilo"]
    ys = [p[0] for p in g] + [-1.46, -0.79, -0.70, 0.75, 0.83, 1.42] + [p[0] for p in h]
    zs = [p[1] for p in g] + [0.25, 0.235, F["fondo_z"], F["fondo_z"], 0.235, 0.25] + [p[1] for p in h]
    return float(np.interp(y, ys, zs))


# ---- binari (linee di stile in 3D), dal centro in alto al centro in basso ---------------------------------
def bordo_alto():
    """Binario 2: cucitura del cofano (da sopra), angolo del parabrezza, montante A, gronda, spigolo della coda."""
    c = S["cofano"]
    b = [(min(c["x"], pianta(float(y)) - 0.12), float(y), z_alto(y) - 0.006) for y in _AY if y < -0.86]
    b.append((0.63, -0.79, 0.892))
    for t in np.linspace(0, 1, 6):
        b.append((tx(0.905) + (X_GRONDA - tx(0.905)) * t, A_PIEDE + (A_CIMA - A_PIEDE) * t,
                  0.905 + (Z_GRONDA - 0.905) * t))
    for y in np.arange(A_CIMA + 0.08, 0.90, 0.08):
        b.append((X_GRONDA, float(y), z_gronda(float(y))))
    for y in list(np.arange(0.95, Y1, 0.05)) + [Y1]:
        z = z_gronda(float(y))
        b.append((min(tx(z) - 0.015, pianta(float(y)) - 0.02), float(y), z))
    b.sort(key=lambda p: p[1])
    return b


def x_base(y):
    xp = S["parafango_x"]                        # dorso del parafango (linea sottile nella vista da sopra)
    if y < -0.88:
        return min(xp, pianta(y) - 0.05)
    if y < A_PIEDE:
        t = (y + 0.88) / (A_PIEDE + 0.88)
        return xp + (tx(z_base(A_PIEDE)) - xp) * t
    return min(tx(z_base(y)), pianta(y) - 0.012)


def binari():
    b0 = kit.binario([(float(y), float(z)) for y, z in zip(_AY, _AZ)], 0.0)     # con le correzioni di muso e coda
    b2 = bordo_alto()
    # 1: bombatura del cofano; sul tetto la spalla sta più in fuori (da davanti il tetto è quasi piatto)
    k = lambda y: min(1.0, max(0.0, (y + 0.80) / 0.40))
    b1 = [((0.70 + 0.20 * k(y)) * x, y, z_alto(y) - (0.18 + 0.20 * k(y)) * (z_alto(y) - z)) for x, y, z in b2]
    ys = [float(y) for y in np.arange(Y0, Y1, 0.04)] + [Y1]
    b3 = kit.binario([(y, z_base(y)) for y in ys], lambda y, z: x_base(y))
    b4 = kit.binario([(y, z_piega(y)) for y in ys], lambda y, z: min(tx(z), pianta(y) - 0.006))
    b5 = kit.binario([(y, max(0.56, z_fondo(y) + 0.09)) for y in ys], lambda y, z: pianta(y))
    b6 = kit.binario([(y, max(F["linea_bassa_z"], z_fondo(y) + 0.05)) for y in ys], lambda y, z: pianta(y) - 0.003)
    b7 = kit.binario([(y, max(F["soglia_z"], z_fondo(y) + 0.025)) for y in ys], lambda y, z: pianta(y) - 0.022)
    stringe = lambda y: 0.05 * max(0.0, 1 - (y - Y0) / 0.25) + 0.03 * max(0.0, 1 - (Y1 - y) / 0.25)
    b8 = kit.binario([(y, z_fondo(y)) for y in ys], lambda y, z: pianta(y) - 0.07 - stringe(y))
    b9 = kit.binario([(y, z_fondo(y) + 0.004) for y in ys], 0.0)
    return [b0, b1, b2, b3, b4, b5, b6, b7, b8, b9]


def stazioni():
    """Fitte al muso, sui montanti e alla coda; rade su cofano, tetto e fiancata."""
    s = set()
    for a, b, passo in ((Y0, Y0 + 0.12, 0.02), (Y0 + 0.12, -0.90, 0.11), (-0.90, A_CIMA + 0.04, 0.04),
                        (A_CIMA + 0.04, 0.86, 0.16), (0.86, 1.10, 0.04), (1.10, Y1 - 0.14, 0.08), (Y1 - 0.14, Y1, 0.02)):
        for y in np.arange(a, b, passo):
            s.add(round(float(y), 4))
    s.add(Y1)
    return sorted(s)


TRA = [2, 1, 1, 0, 1, 0, 1, 0, 0]            # punti in più fra un binario e il successivo
SPIGOLI = (2, 3, 4, 6, 7, 8)                 # gronda, base dei vetri, piega, piega bassa, soglia, bordo del fondo


def lato(s, x_min=0.45):
    """Solo le facce del fianco sinistro (s = 1) o destro (s = -1)."""
    return lambda f: f.calc_center_median().x * s > x_min and f.normal.x * s > 0.4


A = D["archi"]
ARCHI = [(A["ant"]["y"], A["ant"]["z"], A["ant"]["r"], 0.47), (A["post"]["y"], A["post"]["z"], A["post"]["r"], 0.47)]


def finestre(off, bm):
    """Apre i vetri disegnati: porta, deflettore e vetro dietro sui due fianchi, parabrezza, lunotto.
    Il deflettore sta nello sportello: porta lo stesso nome del vetro della porta, così si apre con lui."""
    c = lambda f: f.calc_center_median()
    alto = lambda f: c(f).z > 0.85 and abs(f.normal.z) < 0.85
    prove = [("Windshield", D.vetro("parabrezza"), "fronte", 1, lambda f: -0.86 < c(f).y < -0.33 and c(f).z > 0.88),
             ("Glass_Rear", D.vetro("lunotto"), "dietro", 1, lambda f: 0.95 < c(f).y < 1.60 and c(f).z > 0.88)]
    for s, lt in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", D.vetro("porta"), "fianco", s, alto),
                  ("Glass_Driver" if s > 0 else "Glass_Passanger", D.vetro("deflettore"), "fianco", s, alto),
                  (f"Glass_Quarter_{lt}", D.vetro("quarto"), "fianco", s, alto)]
    kit.apri_vetri(off, bm, prove, convesso=True)


def y_muso(z):
    """Dove sta la lamiera del muso alla quota z (pende in avanti)."""
    return float(np.interp(z, *kit.tab(M["profilo"])))


def x_fianco(y, z):
    """Mezza larghezza della fiancata a (y, z), fra la soglia e la piega della spalla."""
    zp = z_piega(y)
    if z >= 0.56:
        t = min(1.0, (z - 0.56) / max(zp - 0.56, 1e-6))
        return pianta(y) + (min(tx(zp), pianta(y) - 0.006) - pianta(y)) * t
    return pianta(y) - 0.003 * min(1.0, (0.56 - z) / 0.13)


def u_tonda(y0, y1, z_alto_, z0, r=0.05, n=4):
    """Linea a U (fessura di una porta): giù da (y0, z_alto_), fondo a z0 con gli angoli tondi, su fino a (y1, z_alto_)."""
    out = [(y0, z_alto_)]
    for cy, a0 in ((y0 + r, 180), (y1 - r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cy + r * math.cos(a), z0 + r + r * math.sin(a)))
    return out + [(y1, z_alto_)]


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti o dietro) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def fessure(bm):
    """Fessure: porte, cofano (da sopra e sul muso), coperchio del baule (da dietro)."""
    c = lambda f: f.calc_center_median()
    p = F["porta"]
    for s in (1, -1):
        kit.solco_vista(bm, u_tonda(p["y"][0], p["y"][1], 0.816, p["z0"]), "fianco", s, largo=0.007, scelta=lato(s))
    # cofano: una U aperta in avanti (i lati escono dal bordo del muso), il lato dietro sotto il parabrezza
    xc, yc, r = S["cofano"]["x"], S["cofano"]["y"][1], 0.03
    u = [(xc, Y0 - 0.03)]
    for cx, a0 in ((xc - r, 0), (-xc + r, 90)):
        u += [(cx + r * math.cos(math.radians(a0 + 30 * k)), yc - r + r * math.sin(math.radians(a0 + 30 * k)))
              for k in range(4)]
    u.append((-xc, Y0 - 0.03))
    kit.solco_vista(bm, u, "sopra", largo=0.007, locale=False,
                    scelta=lambda f: f.normal.z > 0.5 and c(f).y < -0.80)
    fc = M["fessura_cofano"]                    # sul muso il cofano chiude sopra la griglia, fra i fari
    davanti = lambda f: c(f).y < Y0 + 0.09 and f.normal.y < -0.5
    for s in (1, -1):
        kit.solco_vista(bm, [(s * fc["x"][0], fc["z"]), (s * fc["x"][1], fc["z"])], "fronte", largo=0.008,
                        fondo=0.006, scelta=davanti)
        kit.solco_vista(bm, [(s * x, z) for x, z in fc["lato"]], "fronte", largo=0.007, scelta=davanti)
    b = R["baule"]
    lin = [(-0.004, b["z"][1]), (-b["x_alto"], b["z"][1]), (-b["x_basso"], b["z"][0]), (b["x_basso"], b["z"][0]),
           (b["x_alto"], b["z"][1]), (0.004, b["z"][1])]
    kit.solco_vista(bm, lin, "dietro", 1, largo=0.007, locale=False,
                    scelta=lambda f: c(f).y > 1.38 and f.normal.y > 0.2)
    bm.normal_update()


def muso_e_coda(bm, luci, scuri):
    """Muso: griglia incassata, fari rettangolari con la cornice nera, frecce sotto i fari, frecce tonde sui
    parafanghi. Coda: fanali a nastro che girano sugli angoli, luce di retromarcia, portatarga quadrato."""
    c = lambda f: f.calc_center_median()
    davanti = lambda f: c(f).y < Y0 + 0.09 and f.normal.y < -0.5
    dietro_ = lambda f: c(f).y > Y1 - 0.09 and f.normal.y > 0.5
    g = M["griglia"]
    kit.incavo_vista(bm, kit.riquadro(-g["x"], g["z"][0], g["x"], g["z"][1], g["r"]), "fronte", fondo=0.03,
                     scelta=davanti, bordo=0.004, locale=False)
    vt = R["vano_targa"]
    kit.incavo_vista(bm, kit.riquadro(vt["x"][0], vt["z"][0], vt["x"][1], vt["z"][1], vt["r"]), "dietro",
                     fondo=0.012, materiale=None, scelta=dietro_, bordo=0.005, locale=False)
    bm.normal_update()
    f = M["fari"]
    k = f["cornice"]
    vetro = kit.riquadro(f["x"][0] + k, f["z"][0] + k, f["x"][1] - k, f["z"][1] - k, f["r"] - k * 0.6)
    anello = kit.riquadro(f["x"][0] + k / 2, f["z"][0] + k / 2, f["x"][1] - k / 2, f["z"][1] - k / 2, f["r"] - k * 0.3)
    for p, q in zip(coppia(vetro), coppia(anello)):
        if not kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce("fendinebbia"), scostamento=0.014, anelli=3):
            print("[fiet] faro fuori dalla carrozzeria")
        kit.unisci(scuri, kit.fascia(bm, q + q[:1], k, "fronte", scostamento=0.016))
    fr = M["frecce"]
    for p in coppia(kit.riquadro(fr["x"][0], fr["z"][0], fr["x"][1], fr["z"][1], 0.01)):
        kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce("freccia_arancio"), scostamento=0.008, anelli=2)
    fl = F["freccia_lato"]
    ar = kit.rett_luce("freccia_tonda")
    for s in (1, -1):
        kit.luce_tonda(luci["Headlights"], (s * (x_fianco(fl["y"], fl["z"]) + 0.008), fl["y"], fl["z"]), (s, 0, 0),
                       fl["r"], ar, seg=8, spessore=0.016, fianchi=((ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2))
    fn = R["fanale"]                            # nastro: tratto dritto sulla coda, poi attorno all'angolo
    for s in (1, -1):
        raggi = [((s * float(x), Y1 + 0.5), (0.0, -1.0)) for x in np.linspace(fn["x"][0], 0.50, 4)]
        for a in np.radians(np.linspace(12, 78, 7)):
            d = (s * math.sin(a), math.cos(a))
            raggi.append(((s * 0.50 + d[0] * 0.8, 1.60 + d[1] * 0.8), (-d[0], -d[1])))
        if not kit.luce_avvolta(luci["Taillights"], bm, raggi, fn["z"][0], fn["z"][1],
                                kit.rett_luce("fanale_rettangolare"), sporge=0.012):
            print("[fiet] fanale fuori dalla carrozzeria")
    rm = fn["retromarcia"]
    for p in coppia(kit.riquadro(rm["x"][0], rm["z"][0], rm["x"][1], rm["z"][1], 0.006)):
        kit.luce(luci["Taillights"], bm, p, "dietro", kit.rett_luce("retromarcia"), scostamento=0.016)
    t = R["targa"]
    r = kit.decalco(bm, kit.riquadro(t["x"][0], t["z"][0], t["x"][1], t["z"][1]), "dietro", scostamento=0.003,
                    anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])
    t = M["targa"]
    bm_targa = bmesh.new()
    kit.scatola(bm_targa, t["x"][0], t["x"][1], t["y"] - 0.008, t["y"], t["z"][0], t["z"][1])
    kit.unisci(luci["Numberplate_Front"], bm_targa)


def scocca(off, luci, scuri):
    bm, anelli = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    kit.tappi_in_triangoli(bm)
    kit.inclina_faccia(bm, Y0, M["profilo"])
    kit.inclina_faccia(bm, Y1, R["profilo"])
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.73)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    finestre(off, bm)
    fessure(bm)
    muso_e_coda(bm, luci, scuri)
    bm.normal_update()
    kit.scurisci_fondo(bm, lambda v: pianta(v.co.y) - abs(v.co.x), Y0 + 0.16, Y1 - 0.12, z_max=0.30)
    kit.alleggerisci(bm)
    bm.normal_update()
    # fino alla soglia (se no dai vetri si vede in tinta); non nel vano motore né nel baule sotto la cappelliera
    nascosta = lambda f: all(v.co.y < -0.84 for v in f.verts) or all(v.co.y > 1.20 and v.co.z < 0.82 for v in f.verts)
    kit.guscio_interno(off, bm, ARCHI, z_min=0.22, serve=lambda f: not nascosta(f))
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm


def rilievi(off, bm):
    """Rilievi in tinta: gronda del tetto, labbri dei passaruota. E, scure, le feritoie del cofano (due file) e
    le cinque asole sotto la griglia."""
    out = bmesh.new()
    gronda = [(float(y), z_gronda(float(y)) + 0.004) for y in np.arange(A_CIMA + 0.02, 0.88, 0.14)]
    for s in (1, -1):
        kit.unisci(out, kit.fascia(bm, gronda, 0.016, "fianco", s, scostamento=0.010))
        for y, z, r, _ in ARCHI:
            rr = r + 0.013
            f0 = math.asin(max(-1.0, min(1.0, (0.30 - z) / rr)))
            arco = [(y + rr * math.cos(f), z + rr * math.sin(f)) for f in np.linspace(f0, math.pi - f0, 12)]
            kit.unisci(out, kit.fascia(bm, arco, 0.026, "fianco", s, scostamento=0.008))
    kit.uv_scatola(out, out.faces)
    fe = S["feritoie_cofano"]
    passo = (fe["x"][1] - fe["x"][0]) / fe["n"]
    scure = []
    for y0, y1 in fe["righe"]:
        for i in range(fe["n"]):
            x = fe["x"][0] + passo * (i + 0.5)
            scure.append(kit.decalco(bm, kit.riquadro(x - passo * 0.28, y0, x + passo * 0.28, y1), "sopra",
                                     scostamento=0.003, anelli=1))
    for x0, x1 in M["feritoie"]["x"]:
        for a, b in ((x0, x1),) if x0 < 0 else ((x0, x1), (-x1, -x0)):
            scure.append(kit.decalco(bm, kit.riquadro(a, M["feritoie"]["z"][0], b, M["feritoie"]["z"][1], 0.008, n=2),
                                     "fronte", scostamento=0.003, anelli=1))
    for r_ in scure:
        if r_:
            kit.uv_punto(r_[0], r_[0].faces)
            kit.unisci(out, r_[0], 1)
    o = off.oggetto("Body_Seams", out, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 40)


def cromature(off):
    """Cromo: listelli della griglia, leve delle maniglie, serratura del baule, luce della targa."""
    out = bmesh.new()
    g = M["griglia"]
    for z in g["orizzontali"]:
        y = y_muso(z)
        kit.scatola(out, -g["x"] + 0.012, g["x"] - 0.012, y + 0.008, y + 0.020, z - 0.005, z + 0.005)
    za, zb = g["z"][0] + 0.01, g["z"][1] - 0.008
    for x in g["verticali"]:
        for xx in ((x,) if x == 0 else (x, -x)):
            kit.prisma(out, [(y_muso(za) + 0.010, za), (y_muso(za) + 0.022, za), (y_muso(zb) + 0.022, zb),
                             (y_muso(zb) + 0.010, zb)], 0, xx - 0.004, xx + 0.004)
    m = F["maniglia"]
    for s in (1, -1):
        w = x_fianco(sum(m["y"]) / 2, sum(m["z"]) / 2)
        kit.scatola(out, *sorted((s * (w - 0.004), s * (w + 0.012))), m["y"][0] + 0.008, m["y"][1] - 0.03,
                    m["z"][0] + 0.016, m["z"][1] - 0.006, smusso=0.004)                 # la leva, sopra l'ombra
    se = R["serratura"]
    k = _AY > 1.40                              # sulla coda inclinata, alla quota della serratura
    ys = float(np.interp(se["z"], _AZ[k][::-1], _AY[k][::-1]))
    kit.disco(out, (se["x"], ys + 0.003, se["z"] + 0.003), (0.0, 0.66, 0.75), se["r"], seg=10, spessore=0.012)
    lt, pr = R["luce_targa"], R["paraurti"]
    kit.scatola(out, lt["x"][0], lt["x"][1], pr["y"][1] - 0.10, pr["y"][1] - 0.045, lt["z"][0], lt["z"][1], smusso=0.005)
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Chrome", out, off.m("cromo"))
    kit.liscia(o, 40)


def accessori(off, scuri):
    """Specchietto (solo a sinistra, come nel disegno), e i pezzi neri: listello paracolpi sui fianchi, cornici
    dei fari (già in `scuri`), tergicristalli, terminale dello scarico sotto il paraurti dietro."""
    sp = F["specchietto"]
    (y0, y1), (z0, z1), (x0, x1) = sp["y"], sp["z"], sp["x"]
    bm = bmesh.new()
    testa = kit.scatola(bm, x1 - 0.065, x1, y0 + 0.05, y0 + 0.085, z0 + 0.02, z1 - 0.005, smusso=0.01)
    kit.tubo(bm, (x0 - 0.02, y1 - 0.03, z0 + 0.005), (x1 - 0.04, y0 + 0.07, z0 + 0.04), 0.007, seg=5)
    bm.normal_update()
    nere = [f for f in testa if f.is_valid and f.normal.y > 0.9]
    base = lambda x: -0.787 + 0.095 * (x / 0.6) ** 2             # base del parabrezza vista da sopra
    for xa, xb in ((0.47, 0.0), (-0.08, -0.55)):                 # tergicristalli a riposo, verso destra
        xs = np.linspace(xa, xb, 4)
        pts = [(float(x), base(float(x)) - 0.004, 0.905 + 0.012 * i) for i, x in enumerate(xs)]
        for a, b in zip(pts, pts[1:]):
            nere += kit.tubo(bm, a, b, 0.006, seg=4) or []
    gr = R["griglietta"]
    nere += kit.scatola(bm, gr["x"][0], gr["x"][1], gr["y"][0], gr["y"][1], gr["z"][0], gr["z"][1], smusso=0.008)
    for f in nere:
        if f.is_valid:
            f.material_index = 1
    m, t = F["maniglia"], F["tappo"]             # ombra delle maniglie e giro dello sportellino del serbatoio
    giro = kit.cerchio(t["y"], t["z"], t["r"], 14)
    kit.unisci(scuri, kit.fascia(bm_scocca[0], giro + giro[:1], 0.008, "fianco", 1, scostamento=0.002))
    for s in (1, -1):
        r_ = kit.decalco(bm_scocca[0], kit.riquadro(m["y"][0], m["z"][0], m["y"][1], m["z"][1], 0.012), "fianco", s,
                         scostamento=0.002, anelli=1)
        if r_:
            kit.unisci(scuri, r_[0])
    li = F["listello"]
    zl = lambda y: li["z"][0] + (li["z"][1] - li["z"][0]) * (y + 1.60) / 3.20
    for s in (1, -1):
        for ya, yb in li["tratti"]:
            lin = [(float(y), zl(float(y))) for y in np.linspace(ya, yb, max(3, int((yb - ya) / 0.16) + 2))]
            kit.unisci(scuri, kit.fascia(bm_scocca[0], lin, li["alto"], "fianco", s, scostamento=0.009))
    kit.unisci(bm, scuri, 1)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body_Mirrors", bm, off.m("cromo"), off.m("fessura"))
    kit.liscia(o, 40)


bm_scocca = [None]                           # la scocca finita, per appoggiarci i listelli


def interni(off):
    """Due sedili davanti, divano, cruscotto, volante a sinistra, leva, cappelliera sotto il lunotto, pavimento."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.08, s * 0.56))
        kit.prisma(bm, [(-0.32, 0.26), (0.16, 0.26), (0.18, 0.43), (-0.32, 0.45)], 0, *xs)        # seduta
        kit.prisma(bm, [(0.12, 0.41), (0.26, 0.41), (0.38, 0.90), (0.26, 0.92)], 0, *xs)         # schienale
    kit.prisma(bm, [(0.56, 0.26), (1.00, 0.26), (1.00, 0.43), (0.54, 0.45)], 0, -0.60, 0.60)     # divano
    kit.prisma(bm, [(0.95, 0.41), (1.09, 0.41), (1.20, 0.86), (1.08, 0.88)], 0, -0.60, 0.60)
    kit.prisma(bm, [(-0.80, 0.62), (-0.58, 0.62), (-0.56, 0.82), (-0.80, 0.86)], 0, -0.62, 0.62)  # cruscotto
    kit.scatola(bm, -0.56, 0.56, 1.16, 1.44, 0.84, 0.88)                                         # cappelliera
    kit.scatola(bm, -0.07, 0.07, -0.60, 0.50, 0.22, 0.30, smusso=0.02)                           # tunnel
    kit.scatola(bm, -0.66, 0.66, -0.78, 0.82, 0.244, 0.256)        # pavimento: senza, dai vetri si vede la strada
    kit.scatola(bm, -0.46, 0.46, 0.82, 1.12, 0.244, 0.256)         # fra le vasche delle ruote dietro
    kit.tubo(bm, (0.0, -0.18, 0.29), (0.0, -0.10, 0.54), 0.010, seg=6)                           # leva
    c = Vector((0.33, -0.44, 0.83))                                                               # volante
    n = Vector((0.0, 0.88, 0.47)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.19 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.012, seg=5)
    for t in (0.0, math.pi):
        kit.tubo(bm, c, c + (u * math.cos(t) + w * math.sin(t)) * 0.19, 0.008, seg=4)
    kit.tubo(bm, c, c - n * 0.30, 0.022, seg=6)                                                  # piantone
    bm.normal_update()
    kit.uv_interni(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def paraurti(off):
    """Paraurti a lama cromata che girano attorno agli angoli, con la fascia di gomma nera in mezzo: la gomma è la
    stessa lama, spinta in fuori di 6 mm fra le sue due quote (due pezzi separati si bucano agli angoli)."""
    def poli_sopra(y0, y1, x_max):
        pts = [(D.mezza(y), y) for y in np.arange(y0, y1, 0.01)]
        k = x_max / max(x for x, _ in pts)      # la vista da sopra agli estremi è proprio il paraurti
        pts = [(x * k, y) for x, y in pts]
        return pts + [(-x, y) for x, y in reversed(pts)]
    for nome, P, davanti in (("Bumper_Front", M["paraurti"], True), ("Bumper_Rear", R["paraurti"], False)):
        (y0, y1), (za, zb), (ga, gb) = P["y"], P["z"], P["gomma"]
        sag = {"fianco": [(y0, za), (y1, za), (y1, zb), (y0, zb)],
               "fronte": [(P["x"], za), (P["x"], zb), (-P["x"], zb), (-P["x"], za)],
               "sopra": poli_sopra(y0 - 0.02, y1 + 0.02, P["x"])}
        zs = [za, ga - 0.002, ga, gb, gb + 0.002, zb]
        if davanti:
            bm = kit.scafo_ad_anelli(sag, zs, r_av=0.08, r_di=0.01, n_ang=4, n_av=4, n_lato=4, n_di=2)
        else:
            bm = kit.scafo_ad_anelli(sag, zs, r_av=0.01, r_di=0.08, n_ang=4, n_av=2, n_lato=4, n_di=4)
        bm.normal_update()
        dentro = y1 - 0.03 if davanti else y0 + 0.03          # il lato verso la scocca resta cromato
        fuori = lambda v: (v.co.y < dentro) if davanti else (v.co.y > dentro)
        for f in bm.faces:
            if all(ga - 1e-4 < v.co.z < gb + 1e-4 for v in f.verts) and all(fuori(v) for v in f.verts):
                f.material_index = 1
        for v in bm.verts:
            if ga - 1e-4 < v.co.z < gb + 1e-4 and fuori(v):
                n = Vector((v.normal.x, v.normal.y, 0.0))
                if n.length > 1e-6:
                    v.co += n.normalized() * 0.006
        kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
        kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
        o = off.oggetto(nome, bm, off.m("cromo"), off.m("fessura"))
        kit.liscia(o, 45)


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2),
                       ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


CERCHIO = "Wheel_Stamped_Old"


def main():
    off = kit.Officina("fiet_128")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    scuri = bmesh.new()
    bm = scocca(off, luci, scuri)
    bm_scocca[0] = bm
    rilievi(off, bm)
    cromature(off)
    accessori(off, scuri)
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 35, pesata=True)
    paraurti(off)
    interni(off)
    ruote(off)
    r = D["ruote"]
    kit.sottoscocca(off, Y0 + 0.24, Y1 - 0.16, lambda y: pianta(y) - 0.12, lambda y: z_fondo(y) - 0.006,
                    [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                    motore="davanti", trazione="davanti", scarico=1, luce=0.16)
    off.oggetto("Headlights", luci["Headlights"], off.m("luci"))
    off.oggetto("Taillights", luci["Taillights"], off.m("luci"))
    off.oggetto("Numberplate_Rear", luci["Numberplate_Rear"], off.m("targa"))
    off.oggetto("Numberplate_Front", luci["Numberplate_Front"], off.m("targa"))
    off.consegna()                           # con `-- <cartella>`: .blend, triangoli e zip di prova lì dentro


if __name__ == "__main__":
    main()
