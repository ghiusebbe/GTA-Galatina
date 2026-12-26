"""
L'interno dei negozi in cui si entra a piedi (Missions/NegozioInterno.cs): una stanza sola, 5,6 x 6,6 m, con due arredi:

    negozio_tabacchi_interno      parete delle sigarette, gratta e spera, riviste, cartoline, gelati e giochi da mare
    negozio_alimentari_interno    volta a crociera, cementine, banco dei salumi, scaffali, cassette di frutta

e i pezzi che nel gioco si muovono: `negozio_cassetto` (il cassetto della cassa, coi soldi) e `negozio_mazzetta` (le banconote sul banco).
Un negozio nuovo che vende le stesse cose non vuole un modello: basta una riga in rapine.json.

Convenzioni (come sala_slot.py): origine al centro del pavimento, porta e vetrina a -Y, bancone a +Y con dietro la cassiera.
In Unity (x, z, y): la porta è a -Z. Il vetro della vetrina non è nel modello: lo mette il gioco, che ci fa passare davanti le ombre
della gente. Le misure qui sotto sono ripetute in NegozioInterno.cs.

    python3 Tools/modelli/negozio_texture.py                         # prima le texture (serve Pillow)
    blender -b --python Tools/modelli/negozio.py                     # esporta e fa le anteprime
    blender -b --python Tools/modelli/negozio.py -- --senza-anteprima
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import CARTELLA_ANTEPRIME, _collega, box, cilindro, esporta_prop, materiale, nuova_scena, srgb, uv_cubo  # noqa: E402
from negozio_texture import CARTELLI, INSEGNE, SCATOLE, TONDI, USCITA as CARTELLA_TEX  # noqa: E402

LARGA, LUNGA, ALTA = 5.6, 6.6, 3.0
X, Y = LARGA / 2, LUNGA / 2
# ---- misure usate anche dal gioco (NegozioInterno.cs)
BANCO_Y, BANCO_FONDO, BANCO_ALTO = 1.15, 0.62, 1.02      # filo davanti del bancone, quanto è profondo, quanto è alto
CASSA_X = 0.72                                           # la cassa, alla sinistra della cassiera
VETRINA = (-2.45, 2.45, 0.55, 2.35)                      # il vetro: da x a x, da z a z (la porta è in mezzo)
PORTA_L = 1.0


# ------------------------------------------------------------------ pezzi

def tex(nome, file):
    m = materiale(nome, srgb(255, 255, 255))
    m["tex"] = "props/" + file
    return m


def _uv(ob, funzione):
    """funzione(normale, coordinata) -> (u, v) per ogni angolo di ogni faccia."""
    me = ob.data
    uv = (me.uv_layers.active or me.uv_layers.new()).data
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv[li].uv = funzione(poly.normal, me.vertices[me.loops[li].vertex_index].co)
    return ob


def quadro(nome, centro, l, h, mat, verso, riq=(0, 0, 1, 1), pende=0.0):
    """Un cartello piatto: guarda verso '-y', '+y', '+x' o '-x'; riq = (u0, v0, u1, v1) nella texture; pende: gradi all'indietro."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-l / 2, 0, -h / 2), (l / 2, 0, -h / 2), (l / 2, 0, h / 2), (-l / 2, 0, h / 2))]
    f = bm.faces.new(vs)
    lay = bm.loops.layers.uv.new()
    for lo, c in zip(f.loops, ((riq[0], riq[1]), (riq[2], riq[1]), (riq[2], riq[3]), (riq[0], riq[3]))):
        lo[lay].uv = c
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nome, me)
    _collega(ob)
    rz = {"-y": 0.0, "+x": math.pi / 2, "+y": math.pi, "-x": -math.pi / 2}[verso]
    me.transform(Matrix.Translation(centro) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(math.radians(-pende), 4, "X"))
    return ob


def cartello(M, nome, centro, l, verso, pende=0.0, spesso=0.0):
    x, y, w, h = CARTELLI[nome] if nome in CARTELLI else INSEGNE[nome]
    e = 0.6
    riq = ((x + e) / 256, 1 - (y + h - e) / 256, (x + w - e) / 256, 1 - (y + e) / 256)
    alto = l * h / w
    if spesso:
        cx, cy, cz = centro
        dx, dy = {"-y": (0, 1), "+y": (0, -1), "+x": (-1, 0), "-x": (1, 0)}[verso]
        q = (spesso, l + 0.03) if dx else (l + 0.03, spesso)
        box("dietro", (cx + dx * (spesso / 2 + 0.002), cy + dy * (spesso / 2 + 0.002), cz - alto / 2 - 0.015), (*q, alto + 0.03), M["nero"])
    return quadro("cartello_" + nome, centro, l, alto, M["cartelli" if nome in CARTELLI else "insegne"], verso, riq, pende)


def casella(nome, lista):
    i = lista.index(nome)
    return (i % 4) / 4 + 0.004, 1 - (i // 4 + 1) / 4 + 0.004, 1 / 4 - 0.008


def scatola(M, cosa, centro, misure, verso="-y"):
    """Una scatola con la sua figura davanti (e dietro); i lati e il sopra prendono il colore del bordo."""
    u0, v0, l = casella(cosa, SCATOLE)
    ob = box(cosa, centro, misure, M["scatole"])
    cx, cy, cz = centro
    lungo = 0 if verso[1] == "y" else 1
    segno = {"-y": 1, "+y": -1, "+x": 1, "-x": -1}[verso]

    def f(n, co):
        if abs(n[1 - lungo]) > 0.5:
            s = (co[lungo] - (cx, cy)[lungo]) / misure[lungo] * segno + 0.5
            if n[1 - lungo] * {"-y": -1, "+y": 1, "+x": 1, "-x": -1}[verso] < 0:
                s = 1 - s                                       # dietro: la figura non si legge a rovescio
            return u0 + l * s, v0 + l * (co.z - cz) / misure[2]
        return u0 + l * 0.03, v0 + l * (0.3 + 0.4 * (co.z - cz) / misure[2])
    return _uv(ob, f)


def tondo(M, cosa, centro, raggio, alto, lati=8, collo=None):
    """Un barattolo o una bottiglia con la sua fascia che gira attorno; collo = (raggio, altezza) per le bottiglie."""
    u0, v0, l = casella(cosa, TONDI)
    bm = bmesh.new()
    profilo = [(raggio, 0.0), (raggio, alto)]
    if collo:
        profilo = [(raggio, 0.0), (raggio, alto - collo[1] * 1.45), (collo[0], alto - collo[1]), (collo[0], alto)]
    anelli = [[bm.verts.new((r * math.cos(a * math.tau / lati), r * math.sin(a * math.tau / lati), z)) for a in range(lati)] for r, z in profilo]
    lay = bm.loops.layers.uv.new()
    corpo = profilo[1][1]
    for k in range(len(anelli) - 1):
        for a in range(lati):
            b = (a + 1) % lati
            f = bm.faces.new((anelli[k][a], anelli[k][b], anelli[k + 1][b], anelli[k + 1][a]))
            f.smooth = True
            for lo, (s, z) in zip(f.loops, ((a, profilo[k][1]), (a + 1, profilo[k][1]), (a + 1, profilo[k + 1][1]), (a, profilo[k + 1][1]))):
                v = z / corpo if k == 0 else 0.97
                lo[lay].uv = (u0 + l * ((s / lati + 0.0) % 1.0001), v0 + l * min(1, v))
    f = bm.faces.new(anelli[-1])
    for lo in f.loops:
        lo[lay].uv = (u0 + l * 0.5, v0 + l * 0.95)
    me = bpy.data.meshes.new(cosa)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["tondi"])
    ob = bpy.data.objects.new(cosa, me)
    _collega(ob)
    me.transform(Matrix.Translation(centro))
    return ob


def tornito(nome, profilo, mat, posa, lati=10, uv=None):
    """Un solido di rivoluzione attorno a z: [(raggio, z)...]; posa = matrice."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new()
    anelli = [[bm.verts.new((r * math.cos(a * math.tau / lati), r * math.sin(a * math.tau / lati), z)) for a in range(lati)] for r, z in profilo]
    for k in range(len(anelli) - 1):
        for a in range(lati):
            b = (a + 1) % lati
            f = bm.faces.new((anelli[k][a], anelli[k][b], anelli[k + 1][b], anelli[k + 1][a]))
            f.smooth = True
            if uv:
                for lo, (s, t) in zip(f.loops, ((a, k), (a + 1, k), (a + 1, k + 1), (a, k + 1))):
                    lo[lay].uv = (uv[0] + uv[2] * s / lati, uv[1] + uv[3] * t / (len(anelli) - 1))
    for an, giro in ((anelli[0], True), (anelli[-1], False)):
        if min(profilo[0][0] if giro else profilo[-1][0], 1) > 0.004:
            f = bm.faces.new(list(reversed(an)) if giro else an)
            if uv:
                for lo in f.loops:
                    lo[lay].uv = (uv[0] + uv[2] / 2, uv[1] + uv[3] / 2)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nome, me)
    _collega(ob)
    me.transform(posa)
    return ob


def T(x, y, z, rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")


def palla(nome, centro, raggio, mat, schiaccia=1.0, lati=8, anelli=5):
    p = [(raggio * math.sin(math.pi * k / anelli), -raggio * schiaccia * math.cos(math.pi * k / anelli)) for k in range(anelli + 1)]
    p[0], p[-1] = (0.001, p[0][1]), (0.001, p[-1][1])
    return tornito(nome, p, mat, Matrix.Translation(centro), lati)


# ------------------------------------------------------------------ la stanza

def tavolozza():
    c = {
        "muro": (238, 232, 216), "muro_giallo": (240, 220, 168), "soffitto": (236, 236, 230), "fascia": (112, 74, 48), "legno": (142, 106, 76), "legno_chiaro": (190, 150, 100),
        "nero": (30, 30, 34), "grigio": (120, 122, 128), "acciaio": (182, 184, 190), "bianco": (246, 246, 244), "rosso": (190, 40, 36), "blu": (24, 50, 116), "verde": (50, 110, 64),
        "marmo": (228, 224, 216), "vetro": (190, 214, 216), "porta": (168, 160, 146), "pietra": (222, 202, 160), "corda": (170, 140, 96), "crosta": (176, 116, 60),
        "arancia": (240, 140, 36), "pomodoro": (206, 46, 34), "melone": (170, 176, 96), "melanzana": (66, 30, 60), "limone": (246, 214, 60), "zucchina": (70, 120, 50),
        "peperoncino": (190, 20, 24), "cacio": (236, 206, 130), "gelato": (206, 232, 244), "giallo": (244, 200, 50), "azzurro": (70, 160, 214), "rosa": (236, 120, 160),
    }
    M = {k: materiale("neg_" + k, srgb(*v)) for k, v in c.items()}
    for k in ("scatole", "tondi", "sigarette", "gratta", "riviste", "cartoline", "cartelli", "insegne", "cementine", "piastrelle", "salumi", "banconote"):
        M[k] = tex("neg_t_" + k, "negozio_" + k)
    M["gres"] = tex("neg_t_gres", "sala_piastrelle")
    # "neon_" e "schermo_" in gioco sono accesi, senza luce né ombra (SalaSlotInterno.Accendi)
    M["neon"] = materiale("neon_negozio", srgb(255, 252, 240), emissione=(1.0, 0.98, 0.94))
    M["neon_frigo"] = materiale("neon_frigo", srgb(214, 236, 250), emissione=srgb(214, 236, 250))
    M["neon_verde"] = materiale("neon_verde", srgb(40, 230, 110), emissione=srgb(40, 230, 110))
    return M


def guscio(M, alimentari):
    """Pavimento, pareti, soffitto, vetrina e porta: uguali per tutti, cambia il vestito."""
    uv_cubo(box("pavimento", (0, 0, -0.3), (LARGA + 0.6, LUNGA + 0.6, 0.3), M["cementine" if alimentari else "gres"]), 0.4 if alimentari else 1.2)
    muro = M["muro_giallo" if alimentari else "muro"]
    alto = ALTA + (0.95 if alimentari else 0.0)
    for nome, c, d in (("sx", (-X - 0.15, 0, 0), (0.3, LUNGA + 0.6, alto)), ("dx", (X + 0.15, 0, 0), (0.3, LUNGA + 0.6, alto)), ("fondo", (0, Y + 0.15, 0), (LARGA, 0.3, alto))):
        box("parete_" + nome, c, d, muro)
    x0, x1, z0, z1 = VETRINA
    box("sotto_vetrina_sx", ((x0 - PORTA_L / 2) / 2, -Y - 0.12, 0), (-PORTA_L / 2 - x0, 0.24, z0), muro)
    box("sotto_vetrina_dx", ((x1 + PORTA_L / 2) / 2, -Y - 0.12, 0), (x1 - PORTA_L / 2, 0.24, z0), muro)
    box("sopra_vetrina", (0, -Y - 0.12, z1), (LARGA, 0.24, alto - z1), muro)
    for s in (-1, 1):
        box("spalla", (s * (X + x1) / 2, -Y - 0.12, 0), (X - x1, 0.24, z1), muro)
        box("davanzale", (s * (x1 + PORTA_L / 2) / 2, -Y - 0.06, z0), (x1 - PORTA_L / 2, 0.26, 0.04), M["marmo"])
    # gli infissi, davanti al vetro che mette il gioco
    telaio = M["legno" if alimentari else "acciaio"]
    for x in (x0 + 0.03, -PORTA_L / 2 - 0.03, PORTA_L / 2 + 0.03, x1 - 0.03):
        box("montante", (x, -Y - 0.02, 0 if abs(x) < 1 else z0), (0.06, 0.08, z1 - (0 if abs(x) < 1 else z0)), telaio)
    for z in (z0 + 0.04, z1 - 0.06):
        for s in (-1, 1):
            box("traversa", (s * (x1 + PORTA_L / 2) / 2, -Y - 0.02, z), (x1 - PORTA_L / 2, 0.07, 0.06), telaio)
    box("traversa_porta", (0, -Y - 0.02, z1 - 0.06), (PORTA_L, 0.07, 0.06), telaio)
    for z, h in ((0.0, 0.34), (1.02, 0.07)):
        box("porta_zoccolo", (0, -Y - 0.015, z), (PORTA_L, 0.05, h), telaio)
    for s in (-1, 1):
        box("porta_bordo", (s * (PORTA_L / 2 - 0.04), -Y - 0.015, 0), (0.08, 0.05, z1 - 0.06), telaio)
    box("maniglia", (0.36, -Y + 0.05, 0.92), (0.03, 0.03, 0.34), M["nero"])
    cartello(M, "aperto", (0.0, -Y + 0.02, 1.62), 0.34, "+y")
    box("uscita", (0, -Y + 0.03, z1 + 0.1), (0.42, 0.05, 0.16), M["neon_verde"])
    # battiscopa
    for c, d in (((-X + 0.01, 0, 0), (0.02, LUNGA, 0.1)), ((X - 0.01, 0, 0), (0.02, LUNGA, 0.1)), ((0, Y - 0.01, 0), (LARGA, 0.02, 0.1))):
        box("battiscopa", c, d, M["fascia"])
    if alimentari:
        volta(M)
    else:
        box("soffitto", (0, 0, ALTA), (LARGA + 0.6, LUNGA + 0.6, 0.2), M["soffitto"])
        for k in range(1, 5):
            box("controsoffitto", (0, -Y + k * LUNGA / 5, ALTA - 0.012), (LARGA, 0.03, 0.012), M["acciaio"])
        for k in (-1, 0, 1):
            box("controsoffitto", (k * 1.4, 0, ALTA - 0.012), (0.03, LUNGA, 0.012), M["acciaio"])
        for x, y in ((-1.4, -1.6), (1.4, -1.6), (-1.4, 1.2), (1.4, 1.2)):
            box("plafoniera", (x, y, ALTA - 0.05), (0.34, 1.26, 0.05), M["bianco"])
            for s in (-0.08, 0.08):
                box("tubo", (x + s, y, ALTA - 0.075), (0.04, 1.2, 0.03), M["neon"])


def volta(M):
    """Volta a crociera in pietra leccese: due botti che si incrociano e si appoggiano agli angoli, con le costole sulle diagonali."""
    n, alza = 14, 0.95
    bm = bmesh.new()

    def z(u, v):
        return ALTA + alza * max(math.sqrt(max(0, 1 - u * u)), math.sqrt(max(0, 1 - v * v))) - 0.02
    righe = [[bm.verts.new((u * (X + 0.02), v * (Y + 0.02), z(u, v))) for u in [math.sin((i / n - 0.5) * math.pi) for i in range(n + 1)]] for v in [math.sin((j / n - 0.5) * math.pi) for j in range(n + 1)]]
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((righe[j][i], righe[j + 1][i], righe[j + 1][i + 1], righe[j][i + 1]))
            f.smooth = True
    me = bpy.data.meshes.new("volta")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["pietra"])
    ob = bpy.data.objects.new("volta", me)
    _collega(ob)
    box("sopra_volta", (0, 0, ALTA + alza + 0.02), (LARGA + 0.6, LUNGA + 0.6, 0.1), M["pietra"])
    # la chiave di volta e la lampada
    cilindro("chiave", (0, 0, ALTA + alza - 0.07), 0.16, 0.08, M["muro"], lati=12)
    for x, y in ((0, -1.7), (0, 1.0)):
        cima = z(0, y / Y)
        box("filo", (x, y, 2.62), (0.015, 0.015, cima - 2.62), M["nero"])
        tornito("lampada", [(0.05, 0.2), (0.22, 0.02), (0.225, 0.0)], M["verde"], T(x, y, 2.45), 12)
        palla("lampadina", (x, y, 2.47), 0.075, M["neon"], 1.0, 8, 4)


def telecamera(M, x, y, z, rz):
    m = T(x, y, z, 0, 0, rz)
    for c, d, mat in (((0, 0.05, 0.06), (0.05, 0.1, 0.05), "grigio"), ((0, -0.08, 0.0), (0.09, 0.2, 0.09), "bianco"), ((0, -0.19, 0.015), (0.06, 0.02, 0.06), "nero")):
        ob = box("telecamera", c, d, M[mat])
        ob.data.transform(m @ ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)


def frigo(M, y, porte, merce, ordine):
    """Frigo delle bibite sulla parete destra: vano acceso, ripiani e bottiglie vere davanti."""
    l = 0.62 * porte
    x = X - 0.3
    for c, d, m in (((x, y, 0), (0.6, l, 0.22), "bianco"), ((x, y, 1.84), (0.6, l, 0.2), "rosso"), ((X - 0.03, y, 0.22), (0.05, l, 1.62), "bianco"),
                    ((x, y - l / 2 + 0.02, 0.22), (0.6, 0.04, 1.62), "bianco"), ((x, y + l / 2 - 0.02, 0.22), (0.6, 0.04, 1.62), "bianco")):
        box("frigo", c, d, M[m])
    box("frigo_luce", (X - 0.06, y, 0.24), (0.01, l - 0.1, 1.58), M["neon_frigo"])
    for i in range(5):
        z = 0.24 + i * 0.32
        box("ripiano", (x + 0.02, y, z), (0.48, l - 0.1, 0.015), M["acciaio"])
        cosa = merce[i % len(merce)]
        r = 0.033 if cosa in ("birra", "cola", "gazzosa") else 0.04
        for f in range(2):
            k = 0
            q = y - l / 2 + 0.1
            while q < y + l / 2 - 0.08:
                if ordine.random() > 0.1:
                    tondo(M, cosa, (x - 0.14 + f * 0.13, q, z + 0.015), r, 0.24, 7, (0.014, 0.07))
                q += r * 2 + 0.018
                k += 1
    for p in range(porte):
        c = y - l / 2 + 0.31 + p * 0.62
        for s in (-1, 1):
            box("frigo_anta", (x - 0.31, c + s * 0.285, 0.22), (0.03, 0.05, 1.62), M["nero"])
        for z in (0.22, 1.79):
            box("frigo_anta", (x - 0.31, c, z), (0.03, 0.62, 0.05), M["nero"])
        box("frigo_maniglia", (x - 0.35, c - 0.24, 0.8), (0.03, 0.03, 0.5), M["acciaio"])
    cartello(M, "kola", (x - 0.303, y, 1.94), 0.6 if porte == 1 else 0.86, "-x")


def cassa(M, x, z, mobile):
    """Il registratore: base larga (dentro c'è il cassetto, a parte), tastiera inclinata, display ai due lati. La cassiera sta a +Y."""
    y = BANCO_Y + 0.21
    box("cassa_base", (x, y, z), (0.44, 0.02, 0.13), mobile)                                          # il davanti, verso i clienti
    for s in (-1, 1):
        box("cassa_fianco", (x + s * 0.21, y + 0.19, z), (0.02, 0.38, 0.13), mobile)
    box("cassa_sopra", (x, y + 0.19, z + 0.12), (0.44, 0.38, 0.02), mobile)
    ob = box("cassa_testa", (0, 0, 0), (0.4, 0.3, 0.1), mobile)
    ob.data.transform(T(x, y + 0.16, z + 0.17, math.radians(-14)) @ ob.matrix_world)
    ob.matrix_world = Matrix.Identity(4)
    e = CARTELLI["tasti"]
    ob = quadro("tasti", (0, 0, 0), 0.3, 0.24, M["cartelli"], "+y", ((e[0] + 1) / 256, 1 - (e[1] + e[3] - 1) / 256, (e[0] + e[2] - 1) / 256, 1 - (e[1] + 1) / 256))
    ob.data.transform(T(x, y + 0.17, z + 0.276, math.radians(76)))
    box("display_collo", (x + 0.1, y + 0.05, z + 0.24), (0.04, 0.04, 0.16), M["nero"])
    cartello(M, "scontrino", (x + 0.1, y + 0.015, z + 0.45), 0.2, "-y", 0, 0.05)
    return y


def bancone_base(M, x0, x1, davanti, piano):
    box("banco", ((x0 + x1) / 2, BANCO_Y + BANCO_FONDO / 2, 0.08), (x1 - x0, BANCO_FONDO - 0.06, BANCO_ALTO - 0.12), M[davanti])
    box("banco_zoccolo", ((x0 + x1) / 2, BANCO_Y + BANCO_FONDO / 2, 0), (x1 - x0, BANCO_FONDO - 0.14, 0.08), M["nero"])
    box("banco_piano", ((x0 + x1) / 2, BANCO_Y + BANCO_FONDO / 2, BANCO_ALTO - 0.04), (x1 - x0, BANCO_FONDO, 0.04), M[piano])


def porta_retro(M, x):
    box("retro_telaio", (x, Y - 0.03, 0), (0.98, 0.06, 2.14), M["fascia"])
    box("retro_anta", (x, Y - 0.07, 0.02), (0.84, 0.04, 2.05), M["porta"])
    palla("retro_pomello", (x - 0.34, Y - 0.12, 1.0), 0.035, M["acciaio"], 1, 8, 4)
    cartello(M, "privato", (x, Y - 0.095, 1.6), 0.44, "-y")


# ------------------------------------------------------------------ tabacchi

def tabacchi(M):
    r = random.Random(12)
    guscio(M, False)
    # boiserie bassa di laminato e filo
    for c, d in (((-X + 0.012, -0.9, 0.1), (0.024, 4.6, 0.95)), ((X - 0.012, -0.9, 0.1), (0.024, 4.6, 0.95))):
        box("boiserie", c, d, M["legno"])
        box("boiserie_filo", (c[0], c[1], 1.05), (0.04, d[1], 0.05), M["fascia"])
    # ---- dietro: la parete delle sigarette, i cassetti, l'insegna col T
    box("retrobanco", (-0.75, Y - 0.2, 0), (3.7, 0.4, 0.98), M["legno"])
    box("retrobanco_piano", (-0.75, Y - 0.2, 0.98), (3.74, 0.44, 0.04), M["nero"])
    for k in range(6):
        box("cassetto_dietro", (-2.3 + k * 0.62, Y - 0.41, 0.55), (0.56, 0.02, 0.34), M["legno_chiaro"])
        box("cassetto_pomo", (-2.3 + k * 0.62, Y - 0.43, 0.7), (0.14, 0.02, 0.02), M["acciaio"])
    box("espositore", (-0.75, Y - 0.09, 1.02), (3.7, 0.18, 1.4), M["nero"])
    for k in range(3):                                          # tre pannelli da 5 x 10 pacchetti, un po' diversi l'uno dall'altro
        u = (0.0, 0.3, 0.1)[k]
        quadro("sigarette", (-1.97 + k * 1.22, Y - 0.19, 1.72), 1.2, 1.3, M["sigarette"], "-y", (u, 0.0, u + 0.7, 1.0))
        box("divisorio", (-2.58 + k * 1.22, Y - 0.2, 1.05), (0.02, 0.06, 1.34), M["acciaio"])
    e = CARTELLI["tabacchi"]
    box("insegna", (-0.75, Y - 0.14, 2.44), (3.7, 0.28, 0.42), M["blu"])
    quadro("insegna_scritta", (-0.75, Y - 0.285, 2.65), 2.42, 0.416, M["cartelli"], "-y", (0, 1 - (e[1] + e[3]) / 256, 1, 1 - e[1] / 256))
    porta_retro(M, 1.95)
    cartello(M, "orologio", (1.95, Y - 0.03, 2.55), 0.32, "-y", 0, 0.03)
    # ---- bancone: davanti le caramelle e le gomme, sopra la vetrinetta dei gratta e spera
    bancone_base(M, -X, X, "legno", "nero")
    quadro("caramelle", (-1.1, BANCO_Y - 0.004 + 0.03, 0.66), 2.4, 0.44, M["gratta"], "-y", (0.0, 0.175, 1.0, 0.44))
    for z in (0.42, 0.66, 0.9):
        box("caramelle_ripiano", (-1.1, BANCO_Y + 0.0, z - 0.01), (2.44, 0.08, 0.02), M["acciaio"])
    ob = box("gratta_espositore", (-1.75, BANCO_Y + 0.2, BANCO_ALTO), (1.3, 0.26, 0.03), M["acciaio"])
    ob = quadro("gratta", (-1.75, BANCO_Y + 0.19, BANCO_ALTO + 0.21), 1.26, 0.36, M["gratta"], "-y", (0, 0.4375, 1, 1.0), 24)
    ob = quadro("gratta_dietro", (-1.75, BANCO_Y + 0.195, BANCO_ALTO + 0.21), 1.3, 0.4, M["blu"], "+y", (0, 0, 1, 1), -24)
    cassa(M, CASSA_X, BANCO_ALTO, M["grigio"])
    cartello(M, "lotteria", (1.55, BANCO_Y + 0.02, 0.56), 0.82, "-y", 0, 0.012)
    # accendini, POS, piattino del resto
    for k in range(12):
        box("accendino", (1.35 + (k % 6) * 0.045, BANCO_Y + 0.14 + (k // 6) * 0.05, BANCO_ALTO + 0.05), (0.024, 0.014, 0.08), M[("rosso", "verde", "giallo", "azzurro", "rosa", "nero")[(k * 5 + k // 6) % 6]])
    box("accendini_base", (1.46, BANCO_Y + 0.16, BANCO_ALTO), (0.34, 0.14, 0.07), M["bianco"])
    box("pos", (0.32, BANCO_Y + 0.2, BANCO_ALTO), (0.09, 0.17, 0.05), M["nero"])
    cilindro("piattino", (-0.25, BANCO_Y + 0.17, BANCO_ALTO), 0.09, 0.012, M["verde"], lati=12)
    for k in range(3):                                          # barattoli di caramelle sfuse
        tornito("barattolo", [(0.07, 0), (0.08, 0.03), (0.08, 0.16), (0.05, 0.19)], M[("rosso", "giallo", "verde")[k]], T(1.95 + k * 0.2, BANCO_Y + 0.22, BANCO_ALTO), 10)
        cilindro("barattolo_tappo", (1.95 + k * 0.2, BANCO_Y + 0.22, BANCO_ALTO + 0.19), 0.058, 0.03, M["bianco"], lati=10)
    # ---- sinistra: riviste a gradini, giornali in basso
    x = -X
    box("riviste_fondo", (x + 0.05, -1.25, 0.0), (0.08, 2.9, 2.05), M["legno"])
    for k in range(4):
        z, d = 0.42 + k * 0.4, 0.42 - k * 0.09
        box("riviste_ripiano", (x + d / 2 + 0.05, -1.25, z), (d, 2.9, 0.02), M["legno_chiaro"])
        box("riviste_bordo", (x + d + 0.05, -1.25, z), (0.02, 2.9, 0.07), M["legno"])
        for i in range(11):
            c = r.randrange(16)
            quadro("rivista", (x + d - 0.02, -2.58 + i * 0.266, z + 0.17), 0.22, 0.29, M["riviste"], "+x", ((c % 4) / 4 + .004, 1 - (c // 4 + 1) / 4 + .004, (c % 4 + 1) / 4 - .004, 1 - (c // 4) / 4 - .004), 14)
    for i in range(5):                                          # pile di giornali
        h = r.uniform(0.08, 0.2)
        y = -2.4 + i * 0.56
        box("giornali", (x + 0.3, y, 0.1), (0.34, 0.44, h), M["bianco"])
        ob = quadro("giornale", (0, 0, 0), 0.42, 0.32, M["riviste"], "-y", (0.004, 0.004, 0.246, 0.246))
        ob.data.transform(T(x + 0.3, y, 0.1 + h + 0.004, 0, 0, math.pi / 2) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    box("giornali_pedana", (x + 0.27, -1.25, 0), (0.42, 2.9, 0.1), M["fascia"])
    cartello(M, "servizi", (x + 0.02, 0.62, 1.75), 0.66, "+x", 0, 0.03)
    # ---- destra: gelati, frigo, giochi da mare
    gy = -2.42
    box("gelati", (X - 0.36, gy, 0.06), (0.66, 1.16, 0.74), M["bianco"])
    box("gelati_zoccolo", (X - 0.36, gy, 0), (0.6, 1.1, 0.06), M["nero"])
    for z in (0.12, 0.7):
        box("gelati_filo", (X - 0.695, gy, z), (0.012, 1.16, 0.03), M["azzurro"])
    cartello(M, "gelatino", (X - 0.697, gy, 0.43), 1.1, "-x")
    box("gelati_vasca", (X - 0.36, gy, 0.80), (0.56, 1.06, 0.004), M["gelato"])
    for k in range(24):                                         # dentro: le confezioni in fila
        box("gelato", (X - 0.56 + (k % 4) * 0.135, gy - 0.44 + (k // 4) * 0.175, 0.804), (0.11, 0.07 + 0.03 * (k % 2), 0.012), M[("rosso", "giallo", "azzurro", "rosa", "verde", "crosta", "limone")[(k * 5 + k // 4) % 7]])
    for s in (-1, 1):                                           # la cornice e i due coperchi scorrevoli, con le maniglie
        box("gelati_bordo", (X - 0.36, gy + s * 0.56, 0.80), (0.66, 0.05, 0.06), M["grigio"])
        box("gelati_bordo", (X - 0.36 + s * 0.31, gy, 0.80), (0.05, 1.16, 0.06), M["grigio"])
        box("gelati_maniglia", (X - 0.36, gy + s * 0.07, 0.852), (0.3, 0.025, 0.02), M["acciaio"])
    box("gelati_mezzo", (X - 0.36, gy, 0.83), (0.58, 0.04, 0.03), M["grigio"])
    cartello(M, "gelati", (X - 0.02, gy + 0.05, 1.62), 0.72, "-x", 0, 0.02)
    frigo(M, -1.3, 1, ("cola", "gazzosa", "birra", "acqua", "succo"), r)
    # il pannello forato dei ricordini: occhiali, corni, tamburelli, pumi, ventagli
    box("pannello", (X - 0.02, 0.1, 0.92), (0.02, 1.42, 1.2), M["bianco"])
    e = INSEGNE["forata"]
    ob = quadro("pannello_forato", (X - 0.034, 0.1, 1.52), 1.42, 1.2, M["insegne"], "-x", ((e[0] + 1) / 256, 1 - (e[1] + e[3] - 1) / 256, (e[0] + e[2] - 1) / 256, 1 - (e[1] + 1) / 256))
    cartello(M, "souvenir", (X - 0.03, 0.1, 2.29), 1.42, "-x", 0, 0.015)
    colori = ("nero", "rosso", "azzurro", "giallo", "verde", "rosa", "bianco")
    for a, quanti in enumerate((8, 6, 9, 6, 5)):                # dal basso
        for b in range(quanti):
            y, z = 0.1 + (b - (quanti - 1) / 2) * 1.32 / quanti, 1.06 + a * 0.232
            m = M[colori[(a * 3 + b * 5) % 7]]
            if a < 4:
                box("gancio", (X - 0.075, y, z + 0.075), (0.09, 0.008, 0.008), M["acciaio"])
            if a == 0:                                          # ventagli chiusi e penne
                box("ventaglio", (X - 0.09, y, z - 0.08), (0.02, 0.035, 0.15), m)
            elif a == 1:                                        # i pumi di ceramica
                tornito("pumo", [(0.02, -0.05), (0.028, -0.04), (0.02, -0.02), (0.045, 0.01), (0.04, 0.045), (0.004, 0.075)], M[("azzurro", "bianco", "verde")[b % 3]], T(X - 0.09, y, z), 8)
            elif a == 2:                                        # i corni rossi
                tornito("corno", [(0.004, 0.05), (0.014, 0.04), (0.012, 0.0), (0.002, -0.06)], M["peperoncino"], T(X - 0.09, y, z, 0.2 if b % 2 else -0.15), 6)
            elif a == 3:                                        # tamburelli piccoli
                tornito("tamburello", [(0.07, -0.012), (0.07, 0.012)], M["legno_chiaro"], T(X - 0.09, y, z, 0, math.pi / 2, 0), 12)
                tornito("pelle", [(0.064, -0.002), (0.064, 0.002)], M["muro"], T(X - 0.103, y, z, 0, math.pi / 2, 0), 12)
            else:                                               # occhiali da sole
                for s in (-0.05, 0.05):
                    tornito("lente", [(0.042, -0.004), (0.042, 0.004)], M["nero"], T(X - 0.12, y + s, z, 0, math.pi / 2, 0) @ Matrix.Diagonal((.8, 1, 1, 1)), 8)
                    box("stanghetta", (X - 0.08, y + s * 1.9, z + 0.012), (0.09, 0.006, 0.01), m)
                box("montatura", (X - 0.122, y, z + 0.02), (0.012, 0.18, 0.014), m)
    # la cesta dei palloni e delle palette
    tornito("cesta", [(0.26, 0), (0.33, 0.5), (0.345, 0.5), (0.345, 0.47)], M["legno_chiaro"], T(-1.95, -Y + 0.5, 0), 12)
    for k, (a, b, c, m) in enumerate(((-2.05, 0.42, 0.55, "rosso"), (-1.83, 0.56, 0.56, "azzurro"), (-1.95, 0.45, 0.74, "giallo"))):
        palla("pallone", (a, -Y + b, c), 0.13, M[m], 1, 10, 6)
    for k in range(3):
        box("retino", (-1.7 + k * 0.05, -Y + 0.42 + k * 0.08, 0.3), (0.016, 0.016, 0.95), M["legno_chiaro"])
    # ---- l'espositore girevole delle cartoline
    cx, cy = 2.28, -0.78
    cilindro("girevole_base", (cx, cy, 0), 0.24, 0.04, M["nero"], lati=12)
    cilindro("girevole_asta", (cx, cy, 0.04), 0.02, 1.66, M["acciaio"], lati=8)
    for k in range(4):
        rz = k * math.pi / 2 + 0.4
        ob = quadro("cartoline", (0, 0, 0), 0.32, 0.78, M["cartoline"], "-y", ((k % 2) * 0.5, 0.0, (k % 2) * 0.5 + 0.375, 1.0))
        ob.data.transform(T(cx, cy, 1.2, 0, 0, rz) @ T(0, -0.17, 0))
        ob = quadro("cartoline_dietro", (0, 0, 0), 0.34, 0.8, M["grigio"], "+y")
        ob.data.transform(T(cx, cy, 1.2, 0, 0, rz) @ T(0, -0.165, 0))
    # ---- cartelli e cose appese
    cartello(M, "credito", (-X + 0.02, 2.35, 1.75), 0.6, "+x", 0, 0.02)
    cartello(M, "fumare", (X - 0.02, 2.2, 1.85), 0.3, "-x", 0, 0.01)
    cartello(M, "calendario", (X - 0.02, 2.75, 1.55), 0.34, "-x")
    condizionatore(M, -1.6)
    telecamera(M, X - 0.18, Y - 0.35, ALTA - 0.3, math.radians(-40))
    telecamera(M, -X + 0.18, -Y + 0.3, ALTA - 0.3, math.radians(140))
    tornito("cestino", [(0.12, 0), (0.15, 0.46), (0.16, 0.46), (0.16, 0.49), (0.14, 0.49), (0.135, 0.3)], M["grigio"], T(0.95, -Y + 0.32, 0), 12)
    cilindro("cestino_sacco", (0.95, -Y + 0.32, 0.38), 0.137, 0.01, M["nero"], lati=12)


def condizionatore(M, y):
    box("condizionatore", (-X + 0.12, y, 2.35), (0.24, 0.9, 0.3), M["bianco"])
    box("condizionatore_bocca", (-X + 0.235, y, 2.38), (0.02, 0.8, 0.05), M["nero"])


# ------------------------------------------------------------------ alimentari

def scaffale(M, x, y0, y1, verso, ripiani, r):
    """Scaffale a muro lungo y: verso = +1 se guarda a +x. ripiani: [(z, [cosa...])]."""
    d = 0.36
    cx = x + verso * d / 2
    box("scaffale_fondo", (x + verso * 0.02, (y0 + y1) / 2, 0), (0.03, y1 - y0, 2.1), M["bianco"])
    for y in (y0, (y0 + y1) / 2, y1):
        box("scaffale_fianco", (cx, y, 0), (d, 0.035, 2.1), M["legno"])
    box("scaffale_cima", (cx, (y0 + y1) / 2, 2.08), (d, y1 - y0 + 0.035, 0.05), M["legno"])
    guarda = "+x" if verso > 0 else "-x"
    misure = {"orecchiette": (.08, .16, .24), "sagne": (.08, .16, .24), "taralli": (.09, .18, .24), "frise": (.1, .2, .22), "caffe": (.08, .13, .13), "mustazzoli": (.07, .2, .16),
              "sale": (.07, .12, .17), "zucchero": (.08, .12, .18), "farina": (.08, .13, .2), "detersivo": (.1, .18, .24), "riso": (.07, .12, .18), "cracker": (.08, .2, .15), "patatine": (.09, .19, .25),
              "carta": (.2, .22, .24), "latte": (.08, .09, .22), "caramelle": (.06, .13, .16)}
    for z, cose in ripiani:
        box("ripiano", (cx + verso * 0.01, (y0 + y1) / 2, z - 0.02), (d, y1 - y0, 0.02), M["legno_chiaro"])
        box("ripiano_prezzi", (x + verso * (d + 0.015), (y0 + y1) / 2, z - 0.045), (0.008, y1 - y0, 0.04), M["bianco"])
        y = y0 + 0.05
        i = vuoti = 0
        while y < y1 - 0.12 and vuoti < len(cose):              # finché ci sta ancora qualcosa
            cosa, prima = cose[i % len(cose)], y
            quanti = r.randrange(2, 5)
            for _ in range(quanti):
                if cosa in SCATOLE:
                    a, b, h = misure[cosa]
                    if y + b > y1 - 0.03:
                        break
                    if abs(y + b / 2 - (y0 + y1) / 2) < b / 2 + 0.02:
                        y = (y0 + y1) / 2 + 0.03
                    if r.random() > 0.07:
                        scatola(M, cosa, (x + verso * (d - a / 2 - r.uniform(0.02, 0.05)), y + b / 2, z), (a, b - 0.012, h), guarda)
                    y += b
                else:
                    g, h, collo = {"olio": (.05, .26, None), "negroamaro": (.038, .3, (.014, .1)), "rosato": (.038, .3, (.014, .1)), "amaro": (.045, .26, (.016, .07)), "acqua": (.045, .3, (.015, .06)),
                                   "sapone": (.045, .24, (.016, .06)), "succo": (.04, .16, None)}.get(cosa, (.04, .11, None))
                    if y + g * 2 > y1 - 0.03:
                        break
                    if abs(y + g - (y0 + y1) / 2) < g + 0.02:
                        y = (y0 + y1) / 2 + 0.03
                    for pila in range(2 if h < 0.13 and z < 1.9 else 1):
                        if r.random() > 0.08 * (pila + 0.5):
                            tondo(M, cosa, (x + verso * (d - g - 0.03), y + g, z + pila * h), g, h, 8, collo)
                    y += g * 2 + 0.008
            vuoti = 0 if y > prima else vuoti + 1
            i += 1


def cassetta(M, x, y, z, rz, frutto, r, pende=12):
    """Una cassetta di legno con la frutta dentro."""
    m = T(x, y, z, math.radians(pende), 0, rz)
    pezzi = [box("cassetta", (0, 0, 0), (0.48, 0.34, 0.02), M["legno_chiaro"])]
    for s in (-1, 1):
        pezzi.append(box("cassetta", (0, s * 0.165, 0), (0.48, 0.012, 0.13), M["legno_chiaro"]))
        pezzi.append(box("cassetta", (s * 0.235, 0, 0), (0.012, 0.33, 0.15), M["legno_chiaro"]))
    for ob in pezzi:
        ob.data.transform(m @ ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
    g, schiaccia, passo = {"arancia": (.045, 1, .094), "pomodoro": (.038, .85, .08), "melone": (.07, 1, .145), "melanzana": (.045, 1.7, .1), "limone": (.034, 1.2, .074), "zucchina": (.026, 1, .06)}[frutto]
    nx, ny = int(0.44 / passo), int(0.3 / passo)
    for a in range(nx):
        for b in range(ny):
            c = m @ Vector((-0.22 + passo * (a + 0.5) + r.uniform(-.006, .006), -0.15 + passo * (b + 0.5) + r.uniform(-.006, .006), 0.03 + g + r.uniform(0, 0.03)))
            if frutto in ("zucchina", "melanzana"):
                tornito(frutto, [(0.004, -0.1), (g, -0.07), (g, 0.05), (0.01, 0.09)], M[frutto], T(c.x, c.y, c.z, math.pi / 2, 0, rz + r.uniform(-.2, .2)), 6)
            else:
                palla(frutto, c, g, M[frutto], schiaccia, 7, 4)


def salume(M, tipo, x, y, z, r):
    """Quello che sta nel banco: ogni pezzo col suo taglio."""
    fette = {"mortadella": 0, "salame": 1, "prosciutto": 2, "provolone": 3, "crosta": 4, "cacio": 5, "ricotta": 6}
    i = fette[tipo]
    uv = ((i % 4) / 4 + .01, 0.5 - (i // 4) * 0.5 + .02, .23, .46)
    g, l = {"mortadella": (.1, .3), "salame": (.04, .34), "prosciutto": (.09, .3), "provolone": (.06, .3), "crosta": (.05, .3), "cacio": (.11, .09), "ricotta": (.08, .07)}[tipo]
    if tipo in ("cacio", "ricotta"):
        tornito(tipo, [(g * .94, 0), (g, l * .3), (g, l * .7), (g * .94, l)], M["salumi"], T(x, y, z), 12, uv)
    else:
        tornito(tipo, [(g * .97, -l / 2), (g, -l / 2 + .01), (g, l / 2 - .03), (g * .5, l / 2)], M["salumi"], T(x, y, z + g, math.pi / 2, 0, 0), 12, uv)


def alimentari(M):
    r = random.Random(21)
    guscio(M, True)
    # piastrelle bianche dietro e di fianco al banco
    uv_cubo(box("piastrelle_fondo", (0, Y - 0.012, 0.1), (LARGA, 0.024, 1.95), M["piastrelle"]), 0.6)
    for s in (-1, 1):
        uv_cubo(box("piastrelle_lato", (s * (X - 0.012), 2.3, 0.1), (0.024, 2.0, 1.95), M["piastrelle"]), 0.6)
    # ---- dietro: insegna, mensole col vino e l'olio, tagliere e pane, la sbarra dei prosciutti
    e = CARTELLI["salumeria"]
    box("insegna", (-0.6, Y - 0.05, 2.62), (2.6, 0.06, 0.45), M["fascia"])
    quadro("insegna_scritta", (-0.6, Y - 0.085, 2.845), 2.5, 0.43, M["cartelli"], "-y", (0, 1 - (e[1] + e[3]) / 256, 1, 1 - e[1] / 256))
    box("retrobanco", (-0.75, Y - 0.22, 0), (3.6, 0.42, 0.9), M["bianco"])
    box("retrobanco_piano", (-0.75, Y - 0.22, 0.9), (3.64, 0.46, 0.04), M["marmo"])
    for z, cose in ((1.32, ("negroamaro", "rosato", "negroamaro", "amaro")), (1.78, ("olio", "ulive", "lampascioni", "marmellata", "pelati"))):
        box("mensola", (-0.75, Y - 0.14, z - 0.03), (3.4, 0.24, 0.03), M["legno"])
        x, i = -2.38, 0
        while x < 0.86:
            cosa = cose[i % len(cose)]
            for _ in range(4):
                g, h, collo = {"olio": (.05, .26, None), "negroamaro": (.038, .3, (.014, .1)), "rosato": (.038, .3, (.014, .1)), "amaro": (.045, .26, (.016, .07))}.get(cosa, (.045, .12, None))
                tondo(M, cosa, (x + g, Y - 0.13, z), g, h, 8, collo)
                x += g * 2 + 0.012
            i += 1
    for k in range(5):                                          # il pane sul retrobanco
        palla("pane", (-2.3 + k * 0.3, Y - 0.24 + 0.03 * (k % 2), 1.0), 0.13, M["crosta"], 0.55, 10, 5)
    for k in range(7):                                          # le frise infilate
        tornito("frisa", [(0.035, 0), (0.085, 0.01), (0.09, 0.03), (0.035, 0.04)], M["crosta"], T(-0.72 + k * 0.045, Y - 0.24, 1.03, 0, math.pi / 2, 0), 9)
    # affettatrice
    box("affettatrice", (0.55, Y - 0.24, 0.94), (0.42, 0.3, 0.12), M["rosso"])
    cilindro("lama", (0.5, Y - 0.24, 1.06), 0.02, 0.04, M["rosso"], lati=8)
    tornito("lama", [(0.001, -0.012), (0.13, 0), (0.001, 0.012)], M["acciaio"], T(0.5, Y - 0.24, 1.2, 0, math.pi / 2, 0), 16)
    tornito("mortadella", [(0.1, -0.12), (0.1, 0.1), (0.05, 0.12)], M["salumi"], T(0.7, Y - 0.24, 1.17, 0, math.pi / 2, 0), 12, (.01, .52, .23, .46))
    porta_retro(M, 1.95)
    # la sbarra sopra il banco: prosciutti, caciocavalli, peperoncini, trecce d'aglio
    box("sbarra", (-0.9, 2.2, 2.42), (3.6, 0.03, 0.03), M["nero"])
    for x in (-2.6, 0.8):
        box("sbarra_tirante", (x, 2.2, 2.44), (0.02, 0.02, 0.9), M["nero"])
    for k in range(9):
        x = -2.4 + k * 0.38
        if k % 3 == 0:
            box("spago", (x, 2.2, 2.3), (0.01, 0.01, 0.12), M["corda"])
            tornito("prosciutto_appeso", [(0.02, 0.0), (0.035, -0.12), (0.12, -0.3), (0.13, -0.42), (0.07, -0.54), (0.01, -0.57)], M["salumi"], T(x, 2.2, 2.32) @ Matrix.Diagonal((1, .62, 1, 1)), 10, (.01, .02, .23, .46))
        elif k % 3 == 1:
            for s in (-1, 1):
                tornito("caciocavallo", [(0.01, 0.0), (0.045, -0.04), (0.02, -0.08), (0.075, -0.16), (0.08, -0.24), (0.03, -0.32), (0.005, -0.33)], M["cacio"], T(x + s * 0.09, 2.2, 2.34 - 0.03 * s), 9)
        else:
            for a in range(14):
                an = a * 2.4
                tornito("peperoncino", [(0.004, 0), (0.014, -0.02), (0.002, -0.09)], M["peperoncino"], T(x + 0.03 * math.cos(an), 2.2 + 0.03 * math.sin(an), 2.36 - a * 0.026, 0.5 * math.sin(an), 0.5 * math.cos(an)), 5)
    # ---- il banco dei salumi: vetro curvo, luce, tre piani di roba; a destra il banco basso con cassa e bilancia
    a, b = -X, 0.22
    bancone_base(M, b, X, "bianco", "marmo")
    uv_cubo(box("banco_piastrelle", ((b + X) / 2, BANCO_Y + 0.02, 0.08), (X - b, 0.02, BANCO_ALTO - 0.14), M["piastrelle"]), 0.6)
    box("frigobanco", ((a + b) / 2, BANCO_Y + 0.42, 0.08), (b - a, 0.76, 0.7), M["bianco"])
    box("frigobanco_fascia", ((a + b) / 2, BANCO_Y + 0.035, 0.3), (b - a, 0.02, 0.24), M["rosso"])
    box("frigobanco_zoccolo", ((a + b) / 2, BANCO_Y + 0.44, 0), (b - a, 0.66, 0.08), M["nero"])
    box("frigobanco_piano", ((a + b) / 2, BANCO_Y + 0.42, 0.78), (b - a, 0.72, 0.02), M["acciaio"])
    box("frigobanco_sopra", ((a + b) / 2, BANCO_Y + 0.62, 1.24), (b - a, 0.4, 0.03), M["marmo"])
    box("frigobanco_luce", ((a + b) / 2, BANCO_Y + 0.46, 1.215), (b - a - 0.1, 0.04, 0.02), M["neon"])
    box("frigobanco_dietro", ((a + b) / 2, BANCO_Y + 0.8, 0.8), (b - a, 0.02, 0.44), M["acciaio"])
    for x in (a + 0.02, b - 0.02):
        box("frigobanco_fianco", (x, BANCO_Y + 0.44, 0.78), (0.03, 0.74, 0.46), M["bianco"])
    # il vetro: tre strisce sottili che fanno vedere dov'è (un vetro trasparente qui non c'è)
    for q in range(6):
        t = q / 5
        x = a + 0.05 + (b - a - 0.1) * t
        for (y0, z0), (y1, z1) in (((0.05, 0.8), (0.12, 1.06)), ((0.12, 1.06), (0.42, 1.25))):
            ob = box("vetro_nervo", (0, 0, 0), (0.012, 0.012, math.hypot(y1 - y0, z1 - z0)), M["acciaio"])
            ob.data.transform(T(x, BANCO_Y + y0, z0, -math.atan2(y1 - y0, z1 - z0)) @ ob.matrix_world)
            ob.matrix_world = Matrix.Identity(4)
    for y, z in ((0.05, 0.8), (0.12, 1.06), (0.42, 1.25)):
        box("vetro_bordo", ((a + b) / 2, BANCO_Y + y, z), (b - a, 0.014, 0.014), M["acciaio"])
    giro = ["mortadella", "salame", "salame", "prosciutto", "crosta", "salame", "provolone", "cacio", "cacio", "ricotta", "provolone"]
    x = a + 0.22
    for tipo in giro:
        g = {"mortadella": .13, "salame": .06, "prosciutto": .12, "provolone": .08, "crosta": .07, "cacio": .13, "ricotta": .1}[tipo]
        salume(M, tipo, x + g - 0.05, BANCO_Y + 0.36, 0.8, r)
        x += g * 2 + 0.02
    cassa(M, CASSA_X, BANCO_ALTO, M["bianco"])
    # bilancia, carta, ciotola delle caramelle, il pane caldo
    box("bilancia", (1.5, BANCO_Y + 0.32, BANCO_ALTO), (0.36, 0.34, 0.1), M["bianco"])
    box("bilancia_piatto", (1.5, BANCO_Y + 0.3, BANCO_ALTO + 0.1), (0.32, 0.28, 0.015), M["acciaio"])
    box("bilancia_collo", (1.5, BANCO_Y + 0.46, BANCO_ALTO + 0.1), (0.04, 0.03, 0.28), M["acciaio"])
    cartello(M, "scontrino", (1.5, BANCO_Y + 0.44, BANCO_ALTO + 0.42), 0.24, "-y", 0, 0.05)
    for k in range(3):
        scatola(M, ("caramelle", "cracker", "mustazzoli")[k], (2.05 + k * 0.22, BANCO_Y + 0.2, BANCO_ALTO), (0.2, 0.09, 0.18))
    cartello(M, "prezzi", (0.72, BANCO_Y + 0.004, 0.55), 0.5, "-y")
    # ---- sinistra: scaffale di pasta e conserve; destra: frigo e scaffale
    scaffale(M, -X, -1.95, 0.75, 1, [(0.12, ("carta", "detersivo", "carta", "sapone")), (0.52, ("orecchiette", "sagne", "farina", "orecchiette")), (0.92, ("pelati", "ceci", "tonno", "riso", "pelati")),
                                      (1.3, ("caffe", "zucchero", "sale", "cracker")), (1.68, ("taralli", "frise", "mustazzoli", "taralli"))], r)
    frigo(M, -2.35, 2, ("birra", "cola", "acqua", "gazzosa", "succo"), r)
    scaffale(M, X, -1.55, 0.75, -1, [(0.12, ("acqua", "acqua", "negroamaro")), (0.52, ("patatine", "taralli", "patatine")), (0.92, ("latte", "cracker", "caramelle")), (1.3, ("olio", "marmellata", "ulive", "lampascioni")), (1.68, ("mustazzoli", "frise", "caffe"))], r)
    # ---- davanti alla vetrina: le cassette di frutta a gradini
    box("frutta_banco", (-1.72, -Y + 0.32, 0), (1.62, 0.56, 0.42), M["legno"])
    for k, f in enumerate(("arancia", "pomodoro", "limone")):
        cassetta(M, -2.24 + k * 0.52, -Y + 0.24, 0.5, 0, f, r, -14)
    for k, f in enumerate(("melone", "zucchina", "melanzana")):
        cassetta(M, -2.24 + k * 0.52, -Y + 0.68, 0.16, 0, f, r, -14)
    box("frutta_pedana", (-1.72, -Y + 0.7, 0), (1.6, 0.36, 0.12), M["legno"])
    cartello(M, "pane", (1.0, -Y + 0.03, 1.42), 0.5, "+y", 0, 0.015)
    # ---- cartelli e cose appese
    cartello(M, "credito", (-X + 0.03, 2.35, 1.72), 0.6, "+x", 0, 0.02)
    cartello(M, "calendario", (X - 0.03, 2.65, 1.6), 0.34, "-x")
    cartello(M, "foto", (-X + 0.02, -0.6, 2.52), 0.62, "+x", 0, 0.03)
    cartello(M, "orologio", (1.95, Y - 0.04, 2.5), 0.32, "-y", 0, 0.03)
    telecamera(M, X - 0.18, Y - 0.35, 2.75, math.radians(-40))


# ------------------------------------------------------------------ i pezzi che si muovono

def cassetto(M):
    """Il cassetto della cassa: l'origine è dove sta chiuso, davanti è a +Y (verso la cassiera). Il gioco lo tira fuori di 26 cm."""
    box("fondo", (0, 0.18, 0.012), (0.39, 0.35, 0.01), M["nero"])
    box("fronte", (0, 0.365, 0.005), (0.42, 0.02, 0.112), M["grigio"])
    for x in (-0.19, 0.19):
        box("fianco", (x, 0.18, 0.012), (0.012, 0.35, 0.06), M["nero"])
    box("dietro", (0, 0.01, 0.012), (0.39, 0.012, 0.06), M["nero"])
    box("traversa", (0, 0.24, 0.012), (0.38, 0.008, 0.05), M["grigio"])
    for k in range(5):                                          # cinque scomparti: un taglio per uno, e davanti le monete
        x = -0.152 + k * 0.076
        if k:
            box("divisorio", (x - 0.038, 0.18, 0.012), (0.004, 0.34, 0.05), M["grigio"])
        i = k
        q = ((i % 2) * .5 + .004, 1 - (i // 2 + 1) * 66 / 256 + .004, (i % 2) * .5 + .496, 1 - (i // 2) * 66 / 256 - .004)
        h = (0.03, 0.026, 0.022, 0.014, 0.006)[k]
        ob = box("mazzo", (x, 0.125, 0.022), (0.066, 0.13, h), M["banconote"])
        _uv(ob, lambda n, co, q=q, x=x: (q[0] + (q[2] - q[0]) * (co.y - 0.06) / 0.13, q[1] + (q[3] - q[1]) * (x + 0.033 - co.x) / 0.066) if abs(n.z) > 0.5 else (0.3 + co.x, 0.13 + co.z))
        for m in range(4):
            cilindro("moneta", (x + (m % 2) * 0.026 - 0.013, 0.275 + (m // 2) * 0.03, 0.022), 0.012, 0.004 + 0.004 * (m % 3), M["giallo" if k < 3 else "acciaio"], lati=8)


def mazzetta(M):
    """Una mazzetta di banconote da venti con la fascetta: 13 x 7 cm, spessa 2."""
    ob = box("mazzetta", (0, 0, 0), (0.128, 0.066, 0.02), M["banconote"])
    q = (.004, 1 - 2 * 66 / 256 + .004, .496, 1 - 66 / 256 - .004)
    _uv(ob, lambda n, co: (q[0] + (q[2] - q[0]) * (co.x / 0.128 + 0.5), q[1] + (q[3] - q[1]) * (co.y / 0.066 + 0.5)) if abs(n.z) > 0.5 else (0.2 + (co.x + co.y) * 2, 0.12 + co.z * 4))
    ob = box("fascetta", (0.012, 0, -0.0006), (0.024, 0.0676, 0.0212), M["banconote"])
    _uv(ob, lambda n, co: (0.3 + co.x, 0.05))


# ------------------------------------------------------------------ esporta e fotografa

def dividi():
    """esporta_prop legge un materiale per oggetto."""
    n = 0
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            n += len(o.data.loop_triangles)
    return n


def collega_texture():
    for m in bpy.data.materials:
        t = m.get("tex")
        if not t or not m.use_nodes:
            continue
        nome = t.split("/")[-1]
        nodi = m.node_tree.nodes
        bsdf = next((n for n in nodi if n.type == "BSDF_PRINCIPLED"), None)
        i = nodi.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(os.path.join(CARTELLA_TEX, nome + ".png"), check_existing=True)
        m.node_tree.links.new(i.outputs["Color"], bsdf.inputs["Base Color"])


def scatta(nome, da, verso, lente, luci, campioni=24, l=1280, h=720):
    s = bpy.context.scene
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    _collega(cam)
    cam.location = da
    cam.rotation_euler = (Vector(verso) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    cam.data.clip_start = 0.05
    s.camera = cam
    messe = []
    for p, forza, col in luci:
        o = bpy.data.objects.new("Luce", bpy.data.lights.new("Luce", "POINT"))
        _collega(o)
        o.location = p
        o.data.energy, o.data.color, o.data.shadow_soft_size = forza, col, 0.35
        messe.append(o)
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.device, s.cycles.use_denoising = campioni, "CPU", True
    s.render.resolution_x, s.render.resolution_y = l, h
    os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
    s.render.filepath = os.path.join(CARTELLA_ANTEPRIME, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("ANTEPRIMA", s.render.filepath)
    for o in messe + [cam]:
        bpy.data.objects.remove(o)


def vetro():
    """Solo per le anteprime: il vetro della vetrina, che in gioco è una lastra accesa col colore dell'ora."""
    x0, x1, _, z1 = VETRINA
    m = materiale("anteprima_vetro", srgb(214, 226, 232), emissione=srgb(214, 226, 232))
    box("vetro_strada", (0, -Y - 0.13, 0), (x1 - x0, 0.01, z1), m)


FATTI = {"tabacchi": ("negozio_tabacchi_interno", tabacchi), "alimentari": ("negozio_alimentari_interno", alimentari), "cassetto": ("negozio_cassetto", cassetto), "mazzetta": ("negozio_mazzetta", mazzetta)}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    solo = [a for a in args if a in FATTI] or list(FATTI)
    for chi in solo:
        nuova_scena()
        import _comune
        _comune._materiali.clear()
        nome, fai = FATTI[chi]
        fai(tavolozza())
        print("TRIANGOLI", nome, dividi())
        esporta_prop(nome)
        if "--senza-anteprima" in args or chi in ("cassetto", "mazzetta"):
            continue
        vetro()
        collega_texture()
        caldo = (1.0, 0.95, 0.86)
        luci = [((x, y, 2.6), 60, caldo) for x in (-1.4, 1.4) for y in (-1.6, 1.0)] + [((0, 2.4, 2.5), 30, caldo)]
        for k, (da, verso, lente) in enumerate((((0.4, -Y + 0.35, 1.7), (-0.15, 2.0, 1.3), 17), ((1.3, 2.75, 1.75), (-0.7, -2.6, 0.95), 17), ((1.5, -0.2, 1.65), (-2.8, -1.0, 1.0), 20), ((-1.6, 0.4, 1.65), (2.8, -1.2, 1.0), 20))):
            viste = [int(v[2:]) for v in args if v.startswith("-v")]          # -v2 = solo la seconda
            if viste and k + 1 not in viste:
                continue
            piccola = "--piccole" in args                                       # per guardare in fretta
            scatta(f"{nome}_{k + 1}", da, verso, lente, luci, 8 if piccola else 16, *((960, 540) if piccola else (1280, 720)))
