"""Ricetta: Cosacca '79, berlina sovietica a tre volumi col motore dietro, rifatta da zero coi riferimenti trovati
online (terzo banco di prova della skill salento-veicolo-da-disegni: è la stessa auto della serie "Ukrainer '79"
(id 549), che si guarda SOLO alla fine per misurare quanto ci siamo andati vicino).

Riferimenti (restano fuori dal repo; qui solo le misure lette):
- disegno: getoutlines.com, blueprint 11116 "ZAZ 968 M Sedan 1979", CC BY 4.0, 2120x1354 px al tratto, fatto a mano,
  343,5 px/m. Letto con Tools/tavola_disegno.py (calibrazione in cosacca_79_tavola.json): misure in
  cosacca_79_disegno.json. Comanda il fianco; davanti -1%, dietro +1%, sopra +1% in lunghezza: corretti nella
  tavola. In larghezza comandano davanti e dietro. Le gomme sono disegnate grandi (0,635): si usa la misura vera.
- scheda tecnica (en.wikipedia.org/wiki/ZAZ_Zaporozhets, ru.wikipedia.org ЗАЗ-968М, aperte e lette): passo 2,160,
  carreggiate 1,220 / 1,200, altezza 1,400 (1,370 nella voce inglese), lunghezza 3,730, larghezza 1,570 (1,540
  nella voce inglese), altezza da terra 0,19, motore V4 ad aria dietro, trazione dietro. Gomme 6.15-13 (0,60 m).
  Dal disegno: passo 2,157, altezza 1,400, lunghezza 3,808 coi paraurti, larghezza 1,506 la scocca e 1,58 il
  paraurti davanti (è la larghezza della scheda).
- stimati: la larghezza al muso (la vista da sopra la stringe a 1,41, quella davanti coi fari chiede 1,49: vince
  quella davanti), interni, colore dei paraurti (cromati) e del listello fra i fari (nero), raggio degli angoli.
- muso (letto sul fianco e sul davanti ingranditi a griglia metrica): la lamiera sta a y -1,60; davanti sporgono
  il labbro del cofano (fino a -1,655, più corto ai lati), l'anello cromato e il vetro a cupola dei fari (fino a
  -1,705); sotto il labbro c'è la fessura scura del cofano, fra i fari l'incavo a farfalla col listello nero;
  sotto il paraurti la lamiera gira indietro e i rostri hanno la staffa. La placca sul labbro è senza marchio,
  la scritta sul listello non c'è.
- non fatti: la feritoia sulla coda sotto il labbro del cofano motore, lo specchietto interno, il tappo tondo
  sotto il paraurti davanti (al suo posto c'è la targa).
Coincidenza delle sagome col disegno: fianco 96,6%, davanti 97,0%, dietro 95,9%, sopra 97,9%. 14.600 triangoli.
Contro la 549 (Tools/confronta_modelli.py, muso +X): sagome 85 / 82 / 93%; la 549 ha il tetto 11 cm più basso della
scheda e le gomme da 0,51 m (vedi banchi-di-prova.md nella skill).
Muso verso -Y, sinistra = +X, terra a z = 0.

Carrozzeria con kit.scafo_a_binari: mezzeria, bordo alto (bordo dei cofani, montanti, gronda), spalla (base dei
vetri), cintura (la piega che gira tutta l'auto), linea bassa, soglia, fondo.

Uso: blender -b --python Modelli/officina/cosacca_79.py -- <cartella>   prova: .blend, triangoli e zip lì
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

D = kit.Disegno(os.path.join(QUI, "cosacca_79_disegno.json"))
M, R, F, S = D["muso"], D["coda"], D["fianco_dettagli"], D["sopra_dettagli"]

Y0, Y1 = M["faccia_y"], R["faccia_y"]        # faccia davanti (fari) e dietro (fanali) della scocca
Z_VETRI = 0.915                              # spalla: base dei vetri (i vetri cominciano a 0,925)
Z_GRONDA = 1.325
X_GRONDA, X_SPALLA, X_FIANCO = 0.572, 0.655, 0.753
Z_SOGLIA, Z_FONDO, Z_CODA = F["soglia_z"], 0.19, 0.36    # soglia sotto le porte, bordo del fondo, fondo della coda
A_PIEDE, A_CIMA = -0.62, -0.33               # montante A: piede sul cofano, cima alla gronda
C_CIMA, C_PIEDE = 0.80, 1.115                # montante C


def pianta(y):
    """Mezza larghezza della scocca vista da sopra: fianchi quasi dritti, appena più stretti al muso e alla coda,
    angoli tondi. (Agli estremi la vista da sopra è il paraurti.)"""
    w = X_FIANCO - 0.004 * min(1.0, max(0.0, (-0.9 - y) / 0.6)) - 0.008 * min(1.0, max(0.0, (y - 1.3) / 0.6))
    # davanti gli anelli dei fari riempiono gli angoli fino al bordo: quasi vivi; dietro un po' tondi
    return w - 0.004 * math.exp(-max(y - Y0, 0.0) / 0.02) - 0.014 * math.exp(-max(Y1 - y, 0.0) / 0.02)


# profilo in mezzeria (cofano, parabrezza, tetto, lunotto, cofano motore) = sagoma alta del fianco senza paraurti
_alto = kit.liscia_linea([(y, z) for y, z in D["contorni"]["fianco_sopra"] if Y0 + 0.03 <= y <= Y1 - 0.03],
                         passo=0.015, finestra=3, da=Y0, a=Y1)
_AY, _AZ = np.array([p[0] for p in _alto]), np.array([p[1] for p in _alto])
_AZ[0], _AZ[1], _AZ[-2], _AZ[-1] = 0.886, 0.895, 0.848, 0.832      # spigoli alti delle facce davanti e dietro


def z_alto(y):
    return float(np.interp(y, _AY, _AZ))


_cin = kit.tab(D.punti("cintura"))
_sp = kit.tab(D.punti("spalla_cofano") + [(A_PIEDE, Z_VETRI), (C_PIEDE, Z_VETRI)] + D.punti("spalla_baule"))


def z_spalla(y):
    return min(float(np.interp(y, *_sp)), z_alto(y) - 0.012)


def z_cintura(y):
    return min(float(np.interp(y, *_cin)), z_spalla(y) - 0.012)


def z_fondo(y):
    """Bordo basso della scocca: gonna sotto il muso, soglia fra le ruote, coda più alta (lì sotto c'è il motore)."""
    gy, gz = zip(*M["gonna"]["profilo"])        # sotto il paraurti la lamiera del muso gira indietro
    return float(np.interp(y, list(gy) + [-1.42, -0.70, 0.70, 1.42, Y1 - 0.08, Y1],
                           list(gz) + [0.275, Z_FONDO, Z_FONDO, Z_CODA, Z_CODA, 0.40]))


# ---- binari (linee di stile in 3D), dal centro in alto al centro in basso ---------------------------------
def bordo_alto():
    """Binario 2: bordo del cofano davanti (da sopra), montante A, gronda del tetto, montante C, bordo del cofano
    motore."""
    # i cofani con gli stessi punti della mezzeria: con punti più radi lo spigolo di muso e coda viene ondulato
    b = [(S["cofano"]["x"], float(y), z_alto(y) - 0.006) for y in _AY if y < -0.70]
    for t in np.linspace(0, 1, 6):
        b.append((X_SPALLA - 0.012 + (X_GRONDA - X_SPALLA + 0.012) * t, A_PIEDE + (A_CIMA - A_PIEDE) * t,
                  Z_VETRI + 0.015 + (Z_GRONDA - Z_VETRI - 0.015) * t))
    for y in np.arange(A_CIMA + 0.08, C_CIMA - 0.02, 0.08):
        b.append((X_GRONDA, float(y), Z_GRONDA))
    for t in np.linspace(0, 1, 6):
        b.append((X_GRONDA + (X_SPALLA - 0.012 - X_GRONDA) * t, C_CIMA + (C_PIEDE - C_CIMA) * t,
                  Z_GRONDA + (Z_VETRI + 0.015 - Z_GRONDA) * t))
    b += [(S["baule"]["x"], float(y), z_alto(y) - 0.006) for y in _AY if y > 1.20]
    b.sort(key=lambda p: p[1])
    return b


def binari():
    b0 = kit.binario(_alto, 0.0)
    b2 = bordo_alto()
    b1 = [(0.70 * x, y, z_alto(y) - 0.18 * (z_alto(y) - z)) for x, y, z in b2]      # bombatura di tetto e cofani
    ys = [float(y) for y in np.arange(Y0, Y1 + 1e-9, 0.04)] + [Y1]
    sx = lambda y, z: min(X_SPALLA if A_PIEDE - 0.1 < y < C_PIEDE + 0.1 else S["spalla_x"], pianta(y) - 0.03)
    b3 = kit.binario([(y, z_spalla(y)) for y in ys], sx)
    b4 = kit.binario([(y, z_cintura(y)) for y in ys], lambda y, z: pianta(y))
    b5 = kit.binario([(y, F["linea_bassa_z"]) for y in ys], lambda y, z: pianta(y) - 0.016)
    b6 = kit.binario([(y, max(Z_SOGLIA, z_fondo(y) + 0.04)) for y in ys], lambda y, z: pianta(y) - 0.02)
    stringe = lambda y: (X_FIANCO - 0.07 - M["gonna"]["x_basso"]) * max(0.0, 1 - (y - Y0) / 0.25)   # gonna del muso
    b7 = kit.binario([(y, z_fondo(y)) for y in ys], lambda y, z: pianta(y) - 0.07 - stringe(y))
    b8 = kit.binario([(y, z_fondo(y) + 0.004) for y in ys], 0.0)
    return [b0, b1, b2, b3, b4, b5, b6, b7, b8]


def stazioni():
    """Fitte al muso, sui montanti e alla coda; rade su cofani, tetto e fiancata."""
    s = set()
    for a, b, passo in ((Y0, Y0 + 0.12, 0.02), (Y0 + 0.12, -0.72, 0.11), (-0.72, A_CIMA + 0.04, 0.04),
                        (A_CIMA + 0.04, C_CIMA - 0.04, 0.16), (C_CIMA - 0.04, 1.22, 0.04), (1.22, Y1 - 0.12, 0.11),
                        (Y1 - 0.12, Y1, 0.02)):
        for y in np.arange(a, b, passo):
            s.add(round(float(y), 4))
    s.add(Y1)
    return sorted(s)


TRA = [2, 1, 1, 0, 1, 1, 0, 0]               # punti in più fra un binario e il successivo
SPIGOLI = (2, 3, 4, 5, 6, 7)                 # gronda, spalla, cintura, linea bassa, soglia, bordo del fondo


def lato(s, x_min=0.45):
    """Solo le facce del fianco sinistro (s = 1) o destro (s = -1)."""
    return lambda f: f.calc_center_median().x * s > x_min and f.normal.x * s > 0.4


A = D["archi"]
ARCO_POST = [(0.70, -0.2), (0.743, 0.29), (0.765, 0.40), (0.80, 0.452), (0.856, 0.492), (0.93, 0.50), (1.288, 0.50),
             (1.345, 0.477), (1.385, 0.435), (1.414, 0.39), (1.445, 0.335), (1.46, -0.2)]   # schiacciato: copre mezza gomma
ARCHI = [(A["ant"]["y"], A["ant"]["z"], A["ant"]["r"], 0.47),
         (A["post"]["y"], A["post"]["z"], 0.40, 0.47, ARCO_POST)]


def finestre(off, bm):
    """Apre i vetri disegnati: porta, deflettore e vetro dietro sui due fianchi, parabrezza, lunotto."""
    alto = lambda f: f.calc_center_median().z > Z_VETRI and abs(f.normal.z) < 0.85
    c = lambda f: f.calc_center_median()
    prove = [("Windshield", D.vetro("parabrezza"), "fronte", 1, lambda f: -0.75 < c(f).y < -0.30 and c(f).z > Z_VETRI),
             ("Glass_Rear", D.vetro("lunotto"), "dietro", 1, lambda f: 0.78 < c(f).y < 1.20 and c(f).z > Z_VETRI)]
    for s, lt in ((1, "L"), (-1, "R")):
        prove += [("Glass_Driver" if s > 0 else "Glass_Passanger", D.vetro("porta"), "fianco", s, alto),
                  (f"Glass_Vent_{lt}", D.vetro("deflettore"), "fianco", s, alto),
                  (f"Glass_Quarter_{lt}", D.vetro("quarto"), "fianco", s, alto)]
    kit.apri_vetri(off, bm, prove)


def u_tonda(y0, y1, z_alto_, z0, r=0.06, n=4):
    """Linea a U (fessura di una porta): giù da (y0, z_alto_), fondo a z0 con gli angoli tondi, su fino a (y1, z_alto_)."""
    out = [(y0, z_alto_)]
    for cy, a0 in ((y0 + r, 180), (y1 - r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cy + r * math.cos(a), z0 + r + r * math.sin(a)))
    return out + [(y1, z_alto_)]


def quasi_chiuso(x, y0, y1, r=0.03):
    """Contorno di un cofano visto da sopra (x, y), aperto di 2 cm a metà del lato dietro: una striscia chiusa si
    sovrapporrebbe a se stessa."""
    return [(-0.01, y1)] + _giro_da_dietro(x, y0, y1, r) + [(0.01, y1)]


def _giro_da_dietro(x, y0, y1, r, n=3):
    """Dal lato dietro a sinistra del centro: angolo dietro (-x), davanti (-x), davanti (+x), dietro (+x)."""
    out = []
    for cx, cy, a0 in ((-x + r, y1 - r, 90), (-x + r, y0 + r, 180), (x - r, y0 + r, 270), (x - r, y1 - r, 0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def fessure(bm):
    """Fessure delle porte (fianco), dei due cofani (da sopra); griglia davanti al parabrezza e presa d'aria sul
    fianco dietro (incavi scuri)."""
    su = lambda f: f.normal.z > 0.5
    pa = F["presa_aria"]
    for s in (1, -1):
        kit.solco_vista(bm, u_tonda(-0.658, 0.297, Z_VETRI - 0.004, 0.297), "fianco", s, largo=0.007, scelta=lato(s))
        kit.incavo_vista(bm, kit.riquadro(pa["y"][0], pa["z"][0], pa["y"][1], pa["z"][1], 0.02), "fianco", s,
                         fondo=0.022, scelta=lato(s), bordo=0.006, locale=False)
    c, b = S["cofano"], S["baule"]
    xc, r = c["x"] - 0.02, 0.03                 # i cofani arrivano al bordo (davanti c'è il labbro): la fessura esce
    u = [(xc, Y0 + 0.004)] + _giro_da_dietro(xc, Y0 - 0.2, c["y"][1], r)[12:] + \
        _giro_da_dietro(xc, Y0 - 0.2, c["y"][1], r)[:4] + [(-xc, Y0 + 0.004)]
    kit.solco_vista(bm, u, "sopra", largo=0.007, locale=False,
                    scelta=lambda f: su(f) and f.calc_center_median().y < -0.64)
    xb = b["x"] - 0.02
    u = [(-xb, Y1 - 0.004)] + _giro_da_dietro(xb, b["y"][0], Y1 + 0.2, r)[4:12] + [(xb, Y1 - 0.004)]
    kit.solco_vista(bm, u, "sopra", largo=0.007, locale=False,
                    scelta=lambda f: su(f) and f.calc_center_median().y > 1.16)
    g = S["griglia_parabrezza"]
    kit.incavo_vista(bm, kit.riquadro(g["x"][0], g["y"][0], g["x"][1], g["y"][1], 0.008), "sopra", fondo=0.006,
                     scelta=lambda f: su(f) and f.calc_center_median().y < -0.70, bordo=0.003, locale=False)
    bm.normal_update()


def coppia(poli):
    """Un poligono del lato sinistro (vista davanti o dietro) e il suo specchio a destra."""
    return [poli, kit.specchia_u(poli)]


def muso_e_coda(bm, luci):
    """Muso: incavo a farfalla fra i fari e attorno ai fari, fessura sotto il labbro del cofano, frecce, fari a
    cupola. Coda: fanali larghi, vano della targa. Frecce tonde sui parafanghi davanti."""
    davanti = lambda f: f.calc_center_median().y < Y0 + 0.02 and f.normal.y < -0.5
    dietro_ = lambda f: f.calc_center_median().y > Y1 - 0.02 and f.normal.y > 0.5
    fa = [tuple(p) for p in M["farfalla"]["punti"]]
    kit.incavo_vista(bm, [(-x, z) for x, z in fa[1:-1]] + [(x, z) for x, z in reversed(fa[1:-1])], "fronte",
                     fondo=0.016, materiale=None, scelta=davanti, bordo=0.008, locale=False)
    vt = R["vano_targa"]
    kit.incavo_vista(bm, kit.riquadro(vt["x"][0], vt["z"][0], vt["x"][1], vt["z"][1], vt["r"]), "dietro",
                     fondo=0.012, materiale=None, scelta=dietro_, bordo=0.005, locale=False)
    fc = M["fessura_cofano"]                    # la fessura scura sotto il labbro del cofano
    kit.solco_vista(bm, [(-fc["x"], fc["z"]), (fc["x"], fc["z"])], "fronte", largo=fc["largo"], fondo=0.008,
                    scelta=davanti)
    bm.normal_update()
    f = M["fari"]                               # vetro a cupola dentro l'anello cromato (cromature)
    for x in (f["x"], -f["x"]):
        kit.luce_tonda(luci["Headlights"], (x, Y0 - f["anello"] + 0.002, f["z"]), (0, -1, 0), f["r_vetro"],
                       kit.rett_luce("faro_tondo"), spessore=0.02, bombatura=f["cupola"], anelli=3)
    fr = M["frecce"]
    for p in coppia(kit.riquadro(fr["x"][0], fr["z"][0], fr["x"][1], fr["z"][1], 0.004)):
        kit.luce(luci["Headlights"], bm, p, "fronte", kit.rett_luce("freccia_arancio"), scostamento=0.005)
    fl = F["freccia_lato"]
    ar = kit.rett_luce("freccia_tonda")
    for s in (1, -1):                           # gemme che sporgono dal parafango: da davanti sono due orecchie
        kit.luce_tonda(luci["Headlights"], (s * (x_fianco(fl["y"], fl["z"]) + fl["sporge"]), fl["y"], fl["z"]),
                       (s, 0, 0), fl["r"], ar, seg=10, spessore=fl["sporge"] + 0.01,
                       fianchi=((ar[0] + ar[2]) / 2, (ar[1] + ar[3]) / 2))
    fn = R["fanale"]
    for p in coppia(kit.riquadro(fn["x"][0], fn["z"][0], fn["x"][1], fn["z"][1], 0.01)):
        if not kit.luce(luci["Taillights"], bm, p, "dietro", kit.rett_luce("fanale_rettangolare"), scostamento=0.035):
            print("[cosacca] fanale fuori dalla carrozzeria")
    t = R["targa"]
    r = kit.decalco(bm, kit.riquadro(t["x"][0], t["z"][0], t["x"][1], t["z"][1]), "dietro", scostamento=0.003,
                    anelli=1)
    if r:
        kit.unisci(luci["Numberplate_Rear"], r[0])
    t = M["targa"]
    bm_targa = bmesh.new()
    yt = M["paraurti"]["y"][0] + 0.06           # appesa sotto il paraurti, fra i rostri
    kit.scatola(bm_targa, t["x"][0], t["x"][1], yt - 0.01, yt, t["z"][0], t["z"][1])
    kit.unisci(luci["Numberplate_Front"], bm_targa)


def scocca(off, luci):
    bm, anelli = kit.scafo_a_binari(binari(), stazioni(), TRA, SPIGOLI)
    kit.tappi_in_triangoli(bm)
    bm, vasche = kit.passaruota(bm, ARCHI, x_fuori=0.72)
    vasche.free()
    for f in kit.facce_passaruota(bm, ARCHI):
        f.material_index = 1
    finestre(off, bm)
    fessure(bm)
    muso_e_coda(bm, luci)
    bm.normal_update()
    kit.scurisci_fondo(bm, lambda v: pianta(v.co.y) - abs(v.co.x), Y0 + 0.14, Y1 - 0.10, z_max=0.42)
    kit.alleggerisci(bm)
    bm.normal_update()
    kit.guscio_interno(off, bm, ARCHI)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    return bm


def x_fianco(y, z):
    """Mezza larghezza della fiancata a (y, z), fra soglia e spalla (per appoggiarci maniglie e listelli)."""
    zc = z_cintura(y)
    if z >= zc:
        t = min(1.0, (z - zc) / max(z_spalla(y) - zc, 1e-6))
        return pianta(y) + (X_SPALLA - pianta(y)) * t
    return pianta(y) - 0.016 * min(1.0, (zc - z) / max(zc - F["linea_bassa_z"], 1e-6))


# labbro del cofano di fianco: (quanto sporge, quanto scende), in frazioni di `sporge` e `alto`
_LABBRO = [(0.0, 0.0), (-0.5, -0.09), (-0.87, -0.32), (-1.0, -0.66), (-0.82, -0.95), (0.0, -1.0)]


def labbro(bm, out):
    """Labbro del cofano: sporge dalla faccia del muso, tondo di fianco, più corto verso i lati; il sopra continua
    il cofano (la quota si legge sulla lamiera, che è bombata)."""
    from mathutils.bvhtree import BVHTree
    albero = BVHTree.FromBMesh(bm)
    L = M["labbro"]
    profilo = [(0.006, 0.001)] + _LABBRO[1:] + [(0.006, -1.0)]
    sezioni = []
    for x in np.linspace(-L["x"], L["x"], 15):
        hit = albero.ray_cast(Vector((float(x), Y0 + 0.004, 3.0)), Vector((0, 0, -1)))[0]
        if hit is None:
            continue
        k = L["sporge"] * (1 - 0.55 * (x / L["x"]) ** 2)
        h = L["alto"] * (1 - 0.5 * max(0.0, (abs(x) - 0.5) / (L["x"] - 0.5)))
        sezioni.append([out.verts.new((float(x), Y0 + (k * a if a < 0 else a), hit.z + h * b)) for a, b in profilo])
    for a, b in zip(sezioni, sezioni[1:]):
        for i in range(len(profilo) - 1):
            out.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    out.faces.new(sezioni[0])
    out.faces.new(list(reversed(sezioni[-1])))
    out.normal_update()
    if sum(f.normal.y for f in out.faces if abs(f.normal.x) < 0.5) > 0:      # devono guardare in avanti
        for f in out.faces:
            f.normal_flip()
        out.normal_update()


def rilievi(off, bm):
    """Rilievi in tinta: labbro del cofano, gronda del tetto, labbri dei passaruota, nervature dei due cofani,
    listelli della presa d'aria. E le feritoie scure del cofano motore."""
    out = bmesh.new()
    gronda = [(float(y), Z_GRONDA + 0.004) for y in np.arange(A_CIMA + 0.02, C_CIMA - 0.01, 0.14)]
    y, z, r = ARCHI[0][:3]
    rr = r + 0.012
    f0 = math.asin(max(-1.0, min(1.0, (0.30 - z) / rr)))
    arco_a = [(y + rr * math.cos(f), z + rr * math.sin(f)) for f in np.linspace(f0, math.pi - f0, 12)]
    arco_p = [(py + (-0.012 if i < 4 else 0.012 if i > 7 else 0.0), pz + 0.012) for i, (py, pz) in enumerate(ARCO_POST[1:-1])]
    for s in (1, -1):
        kit.unisci(out, kit.fascia(bm, gronda, 0.016, "fianco", s, scostamento=0.010))
        for arco in (arco_a, arco_p):
            kit.unisci(out, kit.fascia(bm, arco, 0.022, "fianco", s, scostamento=0.008))
    n = S["nervature"]
    for x in (n["x"], -n["x"]):
        for y0, y1 in (n["davanti"], n["dietro"]):
            linea_ = [(x, float(y)) for y in np.linspace(y0, y1, 5)]
            r_ = kit.fascia(bm, linea_, 0.022, "sopra", scostamento=0.006)
            if r_:
                kit.unisci(out, r_)
    pa = F["presa_aria"]
    ys = np.linspace(pa["y"][0] + 0.03, pa["y"][1] - 0.03, pa["listelli"])
    for s in (1, -1):
        for y in ys:
            w = x_fianco(float(y), 0.65)
            kit.scatola(out, *sorted((s * (w - 0.024), s * (w - 0.004))), float(y) - 0.007, float(y) + 0.007,
                        pa["z"][0] + 0.012, pa["z"][1] - 0.012)
    labbro(bm, out)
    kit.uv_scatola(out, out.faces)
    m = S["feritoie_motore"]                    # due file di feritoie sul cofano motore, a sinistra: strisce scure
    xm = (m["x"][0] + m["x"][1]) / 2            # appoggiate (dieci incavi così vicini al bordo vengono a blocchi)
    for x0, x1 in ((m["x"][0], xm - 0.012), (xm + 0.012, m["x"][1])):
        for y in np.linspace(m["y"][0] + 0.012, m["y"][1] - 0.012, 5):
            r_ = kit.decalco(bm, kit.riquadro(x0, float(y) - 0.010, x1, float(y) + 0.010), "sopra",
                             scostamento=0.003, anelli=1)
            if r_:
                kit.uv_punto(r_[0], r_[0].faces)
                kit.unisci(out, r_[0], 1)
    o = off.oggetto("Body_Seams", out, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 40)


def cromature(off):
    """Cromo: anelli dei fari (tronchi di cono che escono dalla lamiera), inserto del listello, placca sul cofano,
    maniglie, rostri del paraurti davanti."""
    out = bmesh.new()
    f = M["fari"]
    for x in (f["x"], -f["x"]):
        kit.tubo(out, (x, Y0 + 0.004, f["z"]), (x, Y0 - f["anello"], f["z"]), f["r_base"], seg=16, r2=f["r_cornice"])
    ins = M["striscia"]["inserto"]
    kit.scatola(out, ins["x"][0], ins["x"][1], Y0 - 0.001, Y0 + 0.006, ins["z"][0], ins["z"][1])
    st, L, zt = M["stemma"], M["labbro"], z_alto(Y0 + 0.004)        # placca piegata sul labbro del cofano, in mezzo
    pelle = [(Y0 + L["sporge"] * a, zt + L["alto"] * b) for a, b in ((-0.2, -0.036), *_LABBRO[1:3], (-0.96, -0.55))]
    fuori = [(y + dy, z + dz) for (y, z), (dy, dz) in
             zip(pelle, ((0, 0.009), (-0.003, 0.009), (-0.006, 0.007), (-0.010, 0.001)))]
    dentro = [(y + 0.008, z - 0.008) for y, z in pelle]
    v = lambda x, p: out.verts.new((x, p[0], p[1]))
    for i in range(len(fuori) - 1):             # tutte facce a quattro lati: un tappo unico sarebbe concavo
        a0, a1, b0, b1 = fuori[i], fuori[i + 1], dentro[i], dentro[i + 1]
        out.faces.new((v(st["x"][0], a0), v(st["x"][0], a1), v(st["x"][1], a1), v(st["x"][1], a0)))
        out.faces.new((v(st["x"][0], a1), v(st["x"][0], a0), v(st["x"][0], b0), v(st["x"][0], b1)))
        out.faces.new((v(st["x"][1], a0), v(st["x"][1], a1), v(st["x"][1], b1), v(st["x"][1], b0)))
    for a0, b0, verso in ((fuori[0], dentro[0], 1), (fuori[-1], dentro[-1], -1)):
        q = [v(st["x"][0], a0), v(st["x"][1], a0), v(st["x"][1], b0), v(st["x"][0], b0)]
        out.faces.new(q[::verso])
    bmesh.ops.remove_doubles(out, verts=out.verts, dist=1e-5)
    m = F["maniglia"]
    for s in (1, -1):
        w = x_fianco(sum(m["y"]) / 2, sum(m["z"]) / 2)
        kit.scatola(out, *sorted((s * (w - 0.006), s * (w + 0.018))), *m["y"], *m["z"], smusso=0.006)
    ro, pu = M["rostri"], M["paraurti"]
    for x in (ro["x"], -ro["x"]):
        kit.scatola(out, x - ro["largo"] / 2, x + ro["largo"] / 2, pu["y"][0] - 0.012, pu["y"][0] + 0.10,
                    ro["z"][0], ro["z"][1] + 0.02, smusso=0.008)
        kit.scatola(out, x - ro["largo"] / 2 + 0.006, x + ro["largo"] / 2 - 0.006, pu["y"][0] + 0.09, Y0 + 0.03,
                    ro["z"][0] + 0.03, ro["z"][1] - 0.005)                  # la staffa che torna alla lamiera
    kit.uv_scatola(out, out.faces)
    o = off.oggetto("Body_Chrome", out, off.m("cromo"))
    kit.liscia(o, 40)


def paraurti(off):
    """Paraurti a lama che girano attorno agli angoli: anelli orizzontali dentro le tre sagome (fianco, davanti o
    dietro, e da sopra, dove agli estremi la sagoma è proprio il paraurti)."""
    def poli_sopra(y0, y1, x_max):
        pts = [(D.mezza(y), y) for y in np.arange(y0, y1, 0.01)]
        k = x_max / max(x for x, _ in pts)      # la vista da sopra li stringe: comandano quelle davanti e dietro
        pts = [(x * k, y) for x, y in pts]
        return pts + [(-x, y) for x, y in reversed(pts)]
    for nome, P, sopra, davanti in (("Bumper_Front", M["paraurti"], (-1.785, -1.39), True),
                                    ("Bumper_Rear", R["paraurti"], (1.73, 2.04), False)):
        (y0, y1), (za, zb) = P["y"], P["z"]
        sag = {"fianco": [(y0, za), (y1, za), (y1, zb), (y0, zb)],
               "fronte": [(P["x"], za), (P["x"], zb), (-P["x"], zb), (-P["x"], za)], "sopra": poli_sopra(*sopra, P["x"])}
        if davanti:
            bm = kit.scafo_ad_anelli(sag, list(np.linspace(za, zb, 3)), r_av=0.08, r_di=0.01, n_ang=4, n_av=4,
                                     n_lato=4, n_di=2)
        else:
            bm = kit.scafo_ad_anelli(sag, list(np.linspace(za, zb, 3)), r_av=0.01, r_di=0.08, n_ang=4, n_av=2,
                                     n_lato=4, n_di=4)
        kit.uv_scatola(bm, bm.faces)
        o = off.oggetto(nome, bm, off.m("cromo"))
        kit.liscia(o, 45)


def accessori(off):
    """Specchietto (solo a sinistra, come nel disegno), tergicristalli, listello nero del muso, paraspruzzi."""
    sp = F["specchietto"]
    (y0, y1), (z0, z1), (x0, x1) = sp["y"], sp["z"], sp["x"]
    bm = bmesh.new()
    testa = kit.scatola(bm, x1 - 0.13, x1, y0 + 0.02, y0 + 0.06, z0, z1, smusso=0.012)
    kit.tubo(bm, (X_SPALLA + 0.02, y0 + 0.05, Z_VETRI - 0.02), (x1 - 0.07, y0 + 0.04, z0 + 0.03), 0.008, seg=5)
    bm.normal_update()
    scure = [f for f in testa if f.is_valid and f.normal.y > 0.9]
    for x, x2 in ((0.42, 0.02), (-0.12, -0.50)):                    # tergicristalli a riposo, verso destra
        scure += kit.tubo(bm, (x, -0.655, 0.945), (x2, -0.615, 0.975), 0.007, seg=4) or []
    st = M["striscia"]                                              # listello di plastica nera fra i fari
    scure += kit.scatola(bm, st["x"][0], st["x"][1], Y0 + 0.004, Y0 + 0.018, st["z"][0], st["z"][1])
    pz = F["paraspruzzi"]
    for s in (1, -1):
        scure += kit.scatola(bm, *sorted((s * 0.47, s * 0.745)), *pz["y"], *pz["z"])
    for f in scure:
        if f.is_valid:
            f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body_Mirrors", bm, off.m("cromo"), off.m("fessura"))
    kit.liscia(o, 40)


def interni(off):
    """Due sedili davanti, divano, cruscotto, volante a sinistra, leva, mensola sopra il motore."""
    bm = bmesh.new()
    for s in (1, -1):
        xs = sorted((s * 0.08, s * 0.56))
        kit.prisma(bm, [(-0.45, 0.28), (0.02, 0.28), (0.04, 0.46), (-0.45, 0.48)], 0, *xs)        # seduta
        kit.prisma(bm, [(-0.02, 0.44), (0.12, 0.44), (0.24, 0.94), (0.12, 0.96)], 0, *xs)        # schienale
    kit.prisma(bm, [(0.42, 0.28), (0.86, 0.28), (0.86, 0.46), (0.40, 0.48)], 0, -0.60, 0.60)     # divano
    kit.prisma(bm, [(0.80, 0.44), (0.94, 0.44), (1.04, 0.90), (0.92, 0.92)], 0, -0.60, 0.60)
    kit.prisma(bm, [(-0.74, 0.66), (-0.50, 0.66), (-0.48, 0.86), (-0.74, 0.90)], 0, -0.62, 0.62)  # cruscotto
    kit.scatola(bm, -0.60, 0.60, 1.00, 1.14, 0.84, 0.89)                                         # mensola
    kit.scatola(bm, -0.07, 0.07, -0.60, 0.40, 0.24, 0.33, smusso=0.02)                           # tunnel
    kit.tubo(bm, (0.0, -0.22, 0.32), (0.0, -0.14, 0.58), 0.010, seg=6)                           # leva
    c = Vector((0.33, -0.40, 0.88))                                                               # volante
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


def ruote(off):
    r = D["ruote"]
    ca, cp = r["carreggiata"]
    for nome, k, x in (("Wheel_FL", "ant", ca / 2), ("Wheel_FR", "ant", -ca / 2),
                       ("Wheel_RL", "post", cp / 2), ("Wheel_RR", "post", -cp / 2)):
        off.ruota(nome, (x, r[k]["y"], r[k]["z"]), r[k]["r"], r["larga"], cerchio=CERCHIO, fuori=1 if x > 0 else -1)


CERCHIO = "Wheel_Stamped_Old"


def main():
    off = kit.Officina("cosacca_79")
    luci = {k: bmesh.new() for k in ("Headlights", "Taillights", "Numberplate_Rear", "Numberplate_Front")}
    bm = scocca(off, luci)
    rilievi(off, bm)
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 32)                        # auto squadrata: pieghe vive
    cromature(off)
    paraurti(off)
    accessori(off)
    interni(off)
    ruote(off)
    r = D["ruote"]
    kit.sottoscocca(off, Y0 + 0.22, Y1 - 0.14, lambda y: pianta(y) - 0.12, lambda y: z_fondo(y) - 0.006,
                    [(r["ant"]["y"], r["ant"]["z"], r["carreggiata"][0]), (r["post"]["y"], r["post"]["z"], r["carreggiata"][1])],
                    motore="dietro", trazione="dietro", scarico=1, luce=0.19)
    off.oggetto("Headlights", luci["Headlights"], off.m("luci"))
    off.oggetto("Taillights", luci["Taillights"], off.m("luci"))
    off.oggetto("Numberplate_Rear", luci["Numberplate_Rear"], off.m("targa"))
    off.oggetto("Numberplate_Front", luci["Numberplate_Front"], off.m("targa"))
    off.consegna()                           # con `-- <cartella>`: .blend, triangoli e zip di prova lì dentro


if __name__ == "__main__":
    main()
