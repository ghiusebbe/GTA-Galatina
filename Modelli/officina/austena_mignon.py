"""Ricetta: Austena Mignon, utilitaria inglese anni '60 rifatta da zero coi riferimenti trovati online (secondo banco
di prova della skill salento-veicolo-da-disegni: è la stessa auto della serie "Lasley '67" (id 547), che si guarda
SOLO alla fine per misurare quanto ci siamo andati vicino).

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 22816 "Austin Mini Cooper", CC BY 4.0, 1219x740 px a colori, 253 px/m.
  Letto con Tools/tavola_disegno.py (calibrazione in austena_mignon_tavola.json): misure in
  austena_mignon_disegno.json. Comanda il fianco; il dietro è
  disegnato il 2,1% più grande, il sopra schiacciato in larghezza del 4,5%: corretti nella tavola. È una Mini un
  po' più tarda (finestrini a manovella, fanali grandi), con la stessa carrozzeria delle anni '60.
  Scartato un disegno del 1963 (getoutlines 4146): passo sbagliato del 3,7% rispetto alla scheda.
- scheda tecnica (en.wikipedia.org/wiki/Mini_(Mark_I), conceptcarz.com "Austin Mini Cooper", uniquecarsandparts.com
  scheda Mini Mk2): lunghezza 3,054-3,061, larghezza 1,41, altezza 1,346, passo 2,036, carreggiate 1,204 / 1,164,
  gomme 5.20-10 (0,50 m), altezza da terra 0,15.
  Dal disegno: lunghezza 3,079 (coi paraurti), passo 2,019, altezza 1,352, larghezza 1,40, gomme 0,498.
- stimati: interni (foto), raggio delle cerniere esterne e del labbro dei passaruota.
Muso verso -Y, sinistra = +X, terra a z = 0.

La carrozzeria è fatta con kit.scafo_a_binari: le linee del disegno, portate in 3D (fianco + larghezza da sopra,
da davanti o da dietro), sono i binari; le sezioni passano per i binari. Le cuciture esterne saldate (la firma della
Mini: montanti A e C, gronda, soglia), le cerniere delle porte, i paraurti cromati e gli specchietti sono pezzi a
parte o modanature in rilievo, come nell'auto vera.

Risultato (dicembre 2026): sul disegno 97,9% fianco, 95,3% davanti, 95,4% dietro, 98,3% sopra; contro la 547
passo uguale, distanza mediana 3,3 cm, scarto quasi tutto della serie (cofano 8 cm più basso, gomme più piccole):
i dettagli nella skill, punto 6.

Uso: blender -b --python Modelli/officina/austena_mignon.py [-- <cartella di uscita>]
     con la cartella salva .blend e triangoli (.npz) per il controllo:
     python3 Tools/tavola_disegno.py confronta <disegno> Modelli/officina/austena_mignon_tavola.json <npz> <prefisso>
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

D = json.load(open(os.path.join(QUI, "austena_mignon_disegno.json")))
C, L = D["contorni"], D["linee"]

Y0, Y1 = -1.488, 1.46                        # faccia davanti (fari, griglia) e dietro (fanali) della scocca
Z_CINTURA = 0.848                            # base dei finestrini (porta 0,846, quarto 0,854)
Z_GRONDA = 1.212
BAULE_Z0, CERNIERE_BAULE_X = 0.412, 0.345    # fondo del coperchio del baule e cerniere esterne (triangoli nel disegno)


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


def largo(y, z):
    """Mezza larghezza della scocca a (y, z), mai oltre la vista da sopra. Sotto la cintura: sagoma da davanti nella
    metà anteriore, da dietro in quella posteriore (sfumate in mezzo). Dalla cintura in su le due viste non vanno
    d'accordo (il dietro è disegnato più stretto del 4%: impossibile, la sagoma è la stessa): si usa la media, che
    torna con la vista da sopra (gronda a 0,58)."""
    t = min(1.0, max(0.0, (y + 0.3) / 0.9))
    w = (1 - t) * fronte(z) + t * dietro(z)
    s = min(1.0, max(0.0, (z - 0.75) / 0.05))
    return min((1 - s) * w + s * 0.5 * (fronte(z) + dietro(z)), pianta(y))


def pianta(y):
    """Mezza larghezza della scocca vista da sopra. Agli estremi la vista da sopra è il paraurti che gira attorno
    agli angoli: lì la faccia davanti e dietro è larga 1,27 m (i fari con la cornice arrivano a 0,604) e
    l'angolo è tondo."""
    d = min(y - Y0, Y1 - y)
    angolo = 0.635 + 0.07 * (1.0 - math.exp(-max(d, 0.0) / 0.035))
    return min(angolo, mezza(y)) if d > 0.12 else angolo


def linea(nome, **k):
    return liscia_linea(L[nome]["punti"], **k)


# profilo in mezzeria (muso, cofano, parabrezza, tetto, lunotto, baule) = sagoma alta del fianco senza paraurti
_alto = liscia_linea([(y, z) for y, z in zip(SY, SZ) if Y0 - 0.01 <= y <= Y1 + 0.01], passo=0.015, finestra=3,
                     da=Y0, a=Y1)
_AY, _AZ = np.array([p[0] for p in _alto]), np.array([p[1] for p in _alto])
_AZ[0], _AZ[-1] = 0.705, 0.700              # spigolo alto della faccia davanti e dietro (fra le righe del disegno)


def z_alto(y):
    return float(np.interp(y, _AY, _AZ))


# ---- binari (linee di stile in 3D), dal centro in alto al centro in basso ---------------------------------
def bordo_alto():
    """Binario 1: cucitura del cofano (da sopra), base del parabrezza, montante A, gronda del tetto, montante C
    (bordo del lunotto, da dietro), bordo del baule."""
    b = []
    for y in np.arange(Y0, -0.86, 0.04):                       # cucitura del cofano: 0,355 davanti, 0,471 dietro
        x = 0.355 + 0.116 * min(1.0, max(0.0, (y + 1.40) / 0.544))
        b.append((x, float(y), z_alto(y) - 0.008))
    b.append((0.60, -0.76, 0.902))                              # angolo fra parabrezza, cofano e parafango
    for y, z in linea("montante_A", finestra=3):                # montante A = bordo davanti del vetro della porta
        if y > -0.62:
            b.append((largo(y, z) - 0.012, y, z))
    gy = b[-1][1] + 0.03
    for y in np.arange(gy, 0.95, 0.06):                         # gronda
        b.append((largo(y, Z_GRONDA) - 0.01, float(y), Z_GRONDA))
    for y in np.arange(0.97, Y1 + 1e-9, 0.03):                  # montante C e baule: poco sotto il profilo
        z = z_alto(y) - (0.03 if y < 1.36 else 0.012)
        b.append((largo(y, z) - (0.014 if y < 1.36 else 0.05), float(y), z))
    b.sort(key=lambda p: p[1])
    return b


def binari():
    b0 = kit.binario(_alto, 0.0)
    b2_ = bordo_alto()
    # 1: spalla del tetto (e bombatura di cofano e baule), fra il centro e il bordo alto
    b1 = [(0.84 * x, y, z_alto(y) - 0.37 * (z_alto(y) - z)) for x, y, z in b2_]
    # 3: cintura = base dei finestrini, davanti la cresta del parafango, dietro la spalla della coda
    ys = np.arange(Y0, Y1 + 1e-9, 0.04)
    cin = [(float(y), min(Z_CINTURA, z_alto(y) - (0.07 if y < 0 else 0.045))) for y in ys]
    b3 = kit.binario(cin, lambda y, z: largo(y, z) - 0.006)
    # 4: fianco alla larghezza massima, 5: fondo delle porte (labbro), 6: soglia rientrata, 7: bordo del fondo
    b4 = kit.binario([(float(y), 0.575) for y in ys], lambda y, z: largo(y, z))
    zf = [min(max(sotto(y), 0.186), 0.30) for y in ys]
    b5 = kit.binario([(float(y), max(0.322, f + 0.05)) for y, f in zip(ys, zf)], lambda y, z: largo(y, z) - 0.012)
    b6 = kit.binario([(float(y), max(0.255, f + 0.025)) for y, f in zip(ys, zf)], lambda y, z: largo(y, z) - 0.06)
    b7 = kit.binario([(float(y), f) for y, f in zip(ys, zf)], lambda y, z: largo(y, z) - 0.13)
    b8 = kit.binario([(float(y), f + 0.004) for y, f in zip(ys, zf)], 0.0)
    return [b0, b1, b2_, b3, b4, b5, b6, b7, b8]


def stazioni():
    """Fitte al muso, sul parabrezza, sul lunotto e alla coda; rade su cofano e tetto."""
    s = set()
    for a, b, passo in ((Y0, Y0 + 0.14, 0.025), (Y0 + 0.14, -0.86, 0.09), (-0.86, -0.42, 0.045), (-0.42, 0.95, 0.15),
                        (0.95, 1.40, 0.05), (1.40, Y1, 0.02)):
        for y in np.arange(a, b, passo):
            s.add(round(float(y), 4))
    s.add(Y1)
    return sorted(s)


TRA = [2, 1, 1, 2, 1, 0, 0, 0]               # punti in più fra un binario e il successivo
SPIGOLI = (2, 3, 5, 7)                       # gronda, cintura, labbro in fondo alle porte, bordo del fondo


def lato(s, x_min=0.45):
    """Solo le facce del fianco sinistro (s = 1) o destro (s = -1)."""
    return lambda f: f.calc_center_median().x * s > x_min and f.normal.x * s > 0.4


ARCHI = [(D["archi"][k]["y"], D["archi"][k]["z"], D["archi"][k]["r"], 0.50) for k in ("ant", "post")]


def finestre(off, bm):
    """Apre i vetri disegnati (zone bianche del disegno): porta e quarto sui due fianchi, parabrezza da davanti,
    lunotto da dietro. Il vetro della porta si chiama come nella serie (Glass_Driver a sinistra, Glass_Passanger a
    destra): il convertitore ci ricava lo sportello che si apre. Ritorna le guarnizioni da unire alla carrozzeria."""
    V = D["vetri"]
    alto = lambda f: f.calc_center_median().z > 0.84 and abs(f.normal.z) < 0.85
    c = lambda f: f.calc_center_median()
    prove = [("Windshield", V["parabrezza"]["punti"], "fronte", 1, lambda f: -0.85 < c(f).y < -0.40 and c(f).z > 0.87),
             ("Glass_Rear", V["lunotto"]["punti"], "dietro", 1, lambda f: c(f).y > 0.95 and c(f).z > 0.86)]
    for s, lt in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", V["porta"]["punti"], "fianco", s, alto),
                  (f"Glass_Quarter_{lt}", V["quarto"]["punti"], "fianco", s, alto)]
    guarnizioni = []
    for nome, poli, vista, s, scelta in prove:
        soglia = 0.08 if vista != "fianco" else 0.25
        # taglio intero, non "locale": le facce del tetto sono larghe 13 cm e gli angoli dei vetri hanno lati
        # corti, e richiudendo i tagli il coltello rimetteva insieme pezzi dentro e fuori dal vetro (vetri a gradini)
        facce = set(kit.taglia_vista(bm, poli, vista, s, scelta, locale=False, soglia=soglia))
        vetro, guarn = kit.apri_finestra(bm, lambda f: f in facce)
        off.oggetto(nome, vetro, off.m("vetro"))
        guarnizioni.append(guarn)
    return guarnizioni


def porte(bm):
    """Fessure delle porte (fianco, y z) fino alla base dei finestrini: sopra c'è la cornice del vetro, e il labbro
    in fondo alle porte è già lo spigolo della scocca. Fessura del cofano del baule (vista dietro)."""
    davanti = [(-0.622, 0.335), (-0.630, 0.45), (-0.634, 0.70), (-0.628, 0.80), (-0.619, 0.862)]
    dietro_ = [(0.287, 0.335), (0.287, 0.60), (0.285, 0.80), (0.281, 0.862)]
    for s in (1, -1):
        for lin in (davanti, dietro_):
            kit.solco_vista(bm, lin, "fianco", s, largo=0.007, scelta=lato(s))
    # coperchio del baule: dal disegno largo 0,96 (x ±0,478 col bordo), da 0,412 (sopra il paraurti, all'altezza
    # delle cerniere) a 0,805; la linea tracciata va a gradini di pixel, qui ridisegnata dritta con gli angoli tondi.
    # Il giro è chiuso tranne 1,6 cm sotto la cerniera destra, che lo copre (una striscia chiusa si sovrapporrebbe)
    x, z0, z1, r = 0.462, BAULE_Z0, 0.805, 0.07
    hx = CERNIERE_BAULE_X
    linea_b = [(hx + 0.008, z0)] + kit.riquadro(-x, z0, x, z1, r, n=4) + [(hx - 0.008, z0)]
    kit.solco_vista(bm, linea_b, "dietro", 1, largo=0.007, locale=False,
                    scelta=lambda f: f.calc_center_median().y > Y1 - 0.12 and f.normal.y > 0.3)


def scocca(off, luci):
    bm, anelli = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    # le facce davanti e dietro sono un poligono solo: in triangoli, se no i tagli di griglia e targa sbordano
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY",
                          ngon_method="BEAUTY")
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.66)
    vasche.free()                            # la scocca è chiusa: il taglio lascia già la vasca dentro l'arco
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    for g in finestre(off, bm):
        kit.unisci(bm, g, 1)
    bm.normal_update()
    vicino_arco = lambda c: any(math.hypot(c.y - y, c.z - z) < r + 0.08 for y, z, r, _ in ARCHI)
    porte(bm)
    muso_e_coda(bm, luci)
    bm.normal_update()
    # il fondo è scuro come nella serie: le facce girate in giù che arrivano al bordo del fondo (binario 7, 13 cm
    # dentro il fianco). La soglia sotto le porte (binari 5-6, 6 cm dentro) e il giro sotto muso e coda restano in
    # tinta: con la sola pendenza cambierebbero colore a metà porta e farebbero una scaletta sugli spigoli tondi
    dentro = lambda v: largo(v.co.y, v.co.z) - abs(v.co.x)
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.z < -0.6 and c.z < 0.33 and Y0 + 0.14 < c.y < Y1 - 0.10 and max(map(dentro, f.verts)) > 0.09:
            f.material_index = 1
    kit.alleggerisci(bm)
    bm.normal_update()
    # dopo `alleggerisci` il fianco è una faccia sola (il centro cade vicino al passaruota): si guardano i vertici
    guscio = kit.parete_interna(bm, scelta=lambda f: f.material_index == 0 and
                                max(v.co.z for v in f.verts) > 0.30 and
                                not all(vicino_arco(v.co) for v in f.verts))
    kit.alleggerisci(guscio, 4.0)                            # si vede solo dai vetri, al buio
    off.oggetto("Interior_Shell", guscio, off.m("interni"))
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti o dietro) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def griglia_poli():
    g = [(0.375, 0.648), (0.445, 0.534), (0.399, 0.407)]
    return [(-x, z) for x, z in g] + [(x, z) for x, z in reversed(g)]


def muso_e_coda(bm, luci):
    """Muso: fari tondi e frecce sulla faccia davanti, vano scuro della griglia. Coda: fanali, vano della targa.
    Fari, fanali e targhe finiscono nei bmesh di `luci`."""
    M, R = D["muso"], D["coda"]
    davanti = lambda f: f.calc_center_median().y < Y0 + 0.02
    dietro_ = lambda f: f.calc_center_median().y > Y1 - 0.02
    kit.incavo_vista(bm, griglia_poli(), "fronte", fondo=0.025, scelta=davanti, bordo=0.004, locale=False)
    vt = R["vano_targa"]
    kit.incavo_vista(bm, kit.riquadro(vt["x"][0], vt["z"][0], vt["x"][1], vt["z"][1], vt["r"]), "dietro",
                     fondo=0.012, materiale=None, scelta=dietro_, bordo=0.005, locale=False)
    bm.normal_update()
    f = M["fari"]
    for x in (f["x"], -f["x"]):
        if not kit.luce(luci["Headlights"], bm, kit.cerchio(x, f["z"], f["r_vetro"], 16), "fronte",
                        kit.rett_luce("faro_tondo"), scostamento=0.012, anelli=3):  # 3 giri: segue la curva
            print("[mignon] faro fuori dalla carrozzeria", x)
    fr = M["frecce"]
    for x in (fr["x"], -fr["x"]):
        kit.luce(luci["Headlights"], bm, kit.cerchio(x, fr["z"], fr["r"], 10), "fronte",
                 kit.rett_luce("freccia_tonda"), scostamento=0.006)
    fa = R["fanale"]
    for p in coppia(kit.riquadro(fa["x"][0], fa["z"][0], fa["x"][1], fa["z"][1], 0.012)):
        if not kit.luce(luci["Taillights"], bm, p, "dietro", kit.rett_luce("fanale_quadro"), scostamento=0.01):
            print("[mignon] fanale fuori dalla carrozzeria")
    t = R["targa"]
    r = kit.decalco(bm, kit.riquadro(t["x"][0], t["z"][0], t["x"][1], t["z"][1]), "dietro", scostamento=0.003,
                    anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])


def cuciture(off, bm):
    """Le cuciture saldate in vista, la firma della Mini: montante A (dal parabrezza al passaruota), montante C
    (dal tetto alla coda), gronda del tetto, soglia sotto le porte; labbri dei passaruota. Rilievi color
    carrozzeria, pezzo a parte come i bordi dei passaruota della serie."""
    out = bmesh.new()
    righe = [linea("solco_A", passo=0.05, finestra=3), linea("solco_C", passo=0.06, finestra=3),
             [(float(y), Z_GRONDA + 0.008) for y in np.arange(-0.44, 0.931, 0.12)],
             [(float(y), 0.302) for y in np.arange(-0.69, 0.651, 0.19)]]
    for s in (1, -1):
        for r in righe:
            kit.unisci(out, kit.fascia(bm, r, 0.014, "fianco", s, scostamento=0.008))
    for y, z, r, _ in ARCHI:                 # labbro dei passaruota: dal fondo davanti al fondo dietro
        rr = r + 0.012
        f0 = math.asin(max(-1.0, min(1.0, (0.30 - z) / rr)))
        arco = [(y + rr * math.cos(f), z + rr * math.sin(f)) for f in np.linspace(f0, math.pi - f0, 12)]
        for s in (1, -1):
            kit.unisci(out, kit.fascia(bm, arco, 0.022, "fianco", s, scostamento=0.008))
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Seams", out, off.m("corpo"))
    kit.liscia(o, 50)


def cromature(off, bm):
    """Cromo: cornici dei fari, cornice e listelli della griglia, cerniere esterne delle porte, maniglie,
    maniglia del baule."""
    out = bmesh.new()
    f = D["muso"]["fari"]
    for x in (f["x"], -f["x"]):
        giro = kit.cerchio(x, f["z"], 0.098, 16)        # come il vetro del faro
        kit.unisci(out, kit.fascia(bm, giro + giro[:1], 0.018, "fronte", scostamento=0.016))
    g = griglia_poli()
    kit.unisci(out, kit.fascia(bm, g + g[:1], 0.016, "fronte", scostamento=0.006))
    gx = lambda z: float(np.interp(z, [0.407, 0.534, 0.648], [0.399, 0.445, 0.375])) - 0.012
    for z in np.linspace(0.43, 0.625, 9):
        kit.scatola(out, -gx(z), gx(z), Y0 + 0.006, Y0 + 0.018, z - 0.005, z + 0.005)
    kit.scatola(out, -0.008, 0.008, Y0 + 0.004, Y0 + 0.018, 0.42, 0.635)
    for s in (1, -1):                        # cerniere esterne (Mini anni '60) e maniglia a tirare
        for z in (0.455, 0.69):
            w = largo(-0.64, z)
            kit.scatola(out, *sorted((s * (w - 0.006), s * (w + 0.014))), -0.675, -0.615, z - 0.025, z + 0.025,
                        smusso=0.006)
        m = D["fianco_dettagli"]["maniglia"]
        w = largo(0.18, 0.74)
        kit.scatola(out, *sorted((s * (w - 0.004), s * (w + 0.018))), *m["y"], *m["z"], smusso=0.006)
    kit.scatola(out, -0.075, 0.075, Y1 - 0.004, Y1 + 0.022, 0.652, 0.672, smusso=0.006)
    for x in (CERNIERE_BAULE_X, -CERNIERE_BAULE_X):   # cerniere del baule, a cavallo della fessura in basso
        kit.prisma(out, [(Y1 - 0.004, BAULE_Z0 - 0.018), (Y1 + 0.016, BAULE_Z0 - 0.018), (Y1 + 0.012, BAULE_Z0 + 0.02),
                         (Y1 - 0.004, BAULE_Z0 + 0.026)], 0, x - 0.013, x + 0.013)
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Chrome", out, off.m("cromo"))
    kit.liscia(o, 40)


def interni(off):
    """Sedili, mensola-cruscotto col tachimetro in mezzo, volante quasi orizzontale (guida a sinistra, +X),
    leva del cambio lunga: quello che si vede dai vetri."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.10, s * 0.52))
        kit.prisma(bm, [(-0.25, 0.24), (0.22, 0.24), (0.24, 0.40), (-0.25, 0.42)], 0, *xs)        # seduta
        kit.prisma(bm, [(0.18, 0.38), (0.32, 0.38), (0.44, 0.88), (0.32, 0.90)], 0, *xs)         # schienale
    kit.prisma(bm, [(0.50, 0.24), (0.95, 0.24), (0.95, 0.40), (0.48, 0.42)], 0, -0.56, 0.56)    # divano
    kit.prisma(bm, [(0.90, 0.38), (1.04, 0.38), (1.14, 0.82), (1.02, 0.84)], 0, -0.56, 0.56)
    kit.prisma(bm, [(-0.82, 0.56), (-0.60, 0.56), (-0.58, 0.64), (-0.82, 0.68)], 0, -0.58, 0.58)  # mensola
    kit.tubo(bm, (0.0, -0.66, 0.70), (0.0, -0.58, 0.70), 0.075, seg=12)                          # tachimetro
    kit.scatola(bm, -0.09, 0.09, -0.75, 0.10, 0.20, 0.32, smusso=0.02)                          # tunnel
    kit.tubo(bm, (0.0, -0.42, 0.30), (0.0, -0.30, 0.62), 0.010, seg=6)                          # leva lunga
    c = Vector((0.33, -0.42, 0.80))                                                              # volante
    n = Vector((0.0, 0.70, 0.71)).normalized()
    u, w = Vector((1.0, 0.0, 0.0)), n.cross(Vector((1.0, 0.0, 0.0))).normalized()
    giro = [c + (u * math.cos(t) + w * math.sin(t)) * 0.19 for t in np.linspace(0, 2 * math.pi, 13)]
    for p, q in zip(giro, giro[1:]):
        kit.tubo(bm, p, q, 0.012, seg=5)
    for t in (0.0, math.pi, 1.5 * math.pi):
        kit.tubo(bm, c, c + (u * math.cos(t) + w * math.sin(t)) * 0.19, 0.008, seg=4)
    kit.tubo(bm, c, c - n * 0.30, 0.022, seg=6)                                                  # piantone
    kit.uv_scatola(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))


def specchietti(off):
    """Specchietti tondi cromati sullo sportello, vetro scuro dietro."""
    S = D["fianco_dettagli"]["specchietto"]
    (y0, y1), (z0, z1), (x0, x1) = S["y"], S["z"], S["x"]
    bm = bmesh.new()
    for s in (1, -1):
        testa = kit.scatola(bm, *sorted((s * (x1 - 0.075), s * x1)), y0, y1, z0, z1, smusso=0.02)
        w = largo(-0.44, 0.86)
        kit.scatola(bm, *sorted((s * (w - 0.01), s * (x1 - 0.05))), -0.448, -0.428, 0.855, 0.875, smusso=0.006)
        bm.normal_update()
        for f in testa:
            if f.is_valid and f.normal.y > 0.9:
                f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body_Mirrors", bm, off.m("cromo"), off.m("fessura"))
    kit.liscia(o, 40)


def paraurti(off, luci):
    """Paraurti cromati, lame sottili che girano attorno agli angoli: anelli orizzontali dentro le tre sagome
    (fianco, davanti o dietro, e da sopra, dove agli estremi la sagoma è proprio il paraurti)."""
    def poli_sopra(y0, y1):
        pts = [(mezza(y) + 0.002, y) for y in np.arange(y0, y1, 0.01)]
        return pts + [(-x, y) for x, y in reversed(pts)]
    M, R = D["muso"], D["coda"]
    for nome, P, za, zb, sopra, gira in (("Bumper_Front", M["paraurti"], 0.336, 0.391, (-1.545, -1.30), False),
                                         ("Bumper_Rear", R["paraurti"], 0.352, 0.400, (1.27, 1.565), True)):
        y0, y1 = P["y"]
        zs = list(np.linspace(za, zb, 4))
        fz = lambda z: 1.0 - 0.6 * ((z - (za + zb) / 2) / ((zb - za) / 2)) ** 2      # lama bombata
        if not gira:
            sag = {"fianco": [(y0, za), (y1, za), (y1, zb), (y0, zb)],
                   "fronte": [(P["x"], za), (P["x"], zb), (-P["x"], zb), (-P["x"], za)], "sopra": poli_sopra(*sopra)}
            bm = kit.scafo_ad_anelli(sag, zs, muso=lambda z: y0 + 0.008 * (1 - fz(z)), r_av=0.10, r_di=0.01,
                                     n_ang=4, n_av=4, n_lato=4, n_di=2)
        else:
            sag = {"fianco": [(y0, za), (y1, za), (y1, zb), (y0, zb)],
                   "fronte": [(P["x"], za), (P["x"], zb), (-P["x"], zb), (-P["x"], za)], "sopra": poli_sopra(*sopra)}
            bm = kit.scafo_ad_anelli(sag, zs, r_av=0.01, r_di=0.10, n_ang=4, n_av=2, n_lato=4, n_di=4)
        kit.uv_scatola(bm, bm.faces)
        o = off.oggetto(nome, bm, off.m("cromo"))
        kit.liscia(o, 45)
    t = M["targa"]                           # targa davanti, sulla gonna sotto il paraurti
    bm_targa = bmesh.new()
    kit.scatola(bm_targa, t["x"][0], t["x"][1], Y0 - 0.012, Y0 - 0.004, t["z"][0], t["z"][1])
    kit.unisci(luci["Numberplate_Front"], bm_targa)


def ruote(off):
    r = D["ruote"]
    for nome, k, x in (("Wheel_FL", "ant", 0.602), ("Wheel_FR", "ant", -0.602),
                       ("Wheel_RL", "post", 0.582), ("Wheel_RR", "post", -0.582)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], 0.132, cerchio=CERCHIO, fuori=1 if x > 0 else -1)


CERCHIO = "Wheel_Stamped_Old"


def main():
    off = kit.Officina("austena_mignon")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = scocca(off, luci)
    cuciture(off, bm)
    cromature(off, bm)
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 50)
    paraurti(off, luci)
    specchietti(off)
    interni(off)
    ruote(off)
    off.oggetto("Headlights", luci["Headlights"], off.m("luci"))
    off.oggetto("Taillights", luci["Taillights"], off.m("luci"))
    off.oggetto("Numberplate_Rear", luci["Numberplate_Rear"], off.m("targa"))
    off.oggetto("Numberplate_Front", luci["Numberplate_Front"], off.m("targa"))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv:                                 # prova: triangoli per il confronto e .blend per i render
        kit.salva_triangoli(off, os.path.join(argv[0], "austena_mignon_triangoli.npz"))
        off.pulisci()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(argv[0], "austena_mignon.blend"))
    else:
        off.esporta_zip("austena_mignon_officina.zip")


if __name__ == "__main__":
    main()
