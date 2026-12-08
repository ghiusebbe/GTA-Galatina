"""
Basilica di Santa Caterina d'Alessandria, Galatina (1369-1391, voluta da Raimondello Orsini del Balzo).
Modello ESPLORABILE: si entra dal portale centrale.

Fuori: facciata tripartita in pietra leccese con portale ad archivolti, rosone, portali laterali; tetti.
Dentro: cinque navate con archi a sesto acuto, navata centrale con volta acuta, presbiterio ottagonale
con volta, altare e sepolcro di Raimondello; pareti e volte affrescate (affreschi IN STILE, non copie),
pavimento a lastre, panche, punti luce.

Misure dall'ingombro di OpenStreetMap (circa 42 x 28 m + presbiterio). Facciata verso +Y.

    python3 Tools/genera_texture.py          (prima, per gli affreschi)
    blender -b --python Tools/modelli/galatina_santa_caterina.py
"""
import math
import os
import sys

from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401

nuova_scena()
import bpy  # noqa: E402
P, S, O = materiale_texture("pietra_leccese", "pietra_leccese.png"), PIETRA_SCURA(), OMBRA()
AFF = materiale_texture("affreschi_pareti", "affreschi_pareti.jpg")
VOLTA = materiale_texture("affreschi_volta", "affreschi_volta.jpg")
PAV = materiale_texture("pavimento_chiesa", "pavimento_chiesa.jpg")
TETTO = materiale_texture("coppi_tetto", "coppi.png")
MARMO = materiale("marmo_bianco", srgb(235, 230, 220), 0.4)
VETRATA = materiale("vetrata", srgb(90, 120, 200), 0.2, emissione=srgb(120, 150, 230))
ORO = materiale("oro_altare", srgb(210, 165, 60), 0.3, 0.8)
LEGNO_P = LEGNO()

L, W, T = 41.6, 28.0, 1.2          # lunghezza, larghezza, spessore muri
YF, YB = L / 2, -L / 2             # facciata (+Y) e fondo (-Y)
XC, XI, XO = 4.5, 9.5, 14.0        # bordi: navata centrale, navatelle interne, esterne
HC, HI, HO = 15.0, 10.5, 7.5       # altezze dei muri
BAYS = [14.6, 4.9, -4.9, -14.6]    # centri delle quattro campate


def aff(o, metri=6.0):
    return uv_cubo(o, metri)


def falda(nome, tri_xz, y0, y1, mat):
    """Prisma a sezione triangolare (nel piano XZ) esteso lungo Y: tetti a falda e a capanna."""
    from _comune import _mesh_da_bmesh as _m
    import bmesh as _bm
    bm = _bm.new()
    f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in tri_xz])
    ext = _bm.ops.extrude_face_region(bm, geom=[f])
    _bm.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ext["geom"] if isinstance(v, _bm.types.BMVert)])
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    return _m(nome, bm, mat)


# ---------------------------------------------------------------- pavimento
aff(box("pavimento", (0, 0, -0.13), (W, L, 0.15), PAV), 2.0)   # 2 cm sopra il terreno (niente sfarfallio)

# ---------------------------------------------------------------- muri perimetrali (fuori pietra, dentro affreschi)
for sx in (-1, 1):
    box(f"muro_lato{sx}", (sx * (XO - T / 2), 0, 0), (T, L, HO), P)
    aff(box(f"fodera_lato{sx}", (sx * (XO - T - 0.03), 0, 0), (0.06, L - 2 * T, HO), AFF))
    # finestre strette (vetrate) nelle navatelle esterne
    for y in BAYS:
        box("finestra_lato", (sx * (XO + 0.02), y, 3.5), (0.08, 1.0, 2.6), VETRATA)
        box("finestra_lato_int", (sx * (XO - T - 0.07), y, 3.5), (0.04, 1.0, 2.6), VETRATA)

# ---------------------------------------------------------------- facciata tripartita
facciata = box("facciata_centrale", (0, YF - T / 2, 0), (2 * XC + 2.0, T, HC + 3.0), P)
fod_f = box("fodera_facciata", (0, YF - T - 0.03, 0), (2 * XC + 2.0, 0.06, HC + 3.0), AFF)
for sx in (-1, 1):
    box(f"facciata_ala{sx}", (sx * (XC + 1.0 + (XO - XC - 1.0) / 2), YF - T / 2, 0), (XO - XC - 1.0, T, HI + 0.5), P)
    # affreschi interni della facciata: solo fino ai soffitti delle navatelle (sopra c'è il tetto)
    aff(box(f"fodera_ala_i{sx}", (sx * (XC + 1.0 + (XI - XC - 1.0) / 2), YF - T - 0.03, 0), (XI - XC - 1.0, 0.06, HI - 0.25), AFF))
    aff(box(f"fodera_ala_e{sx}", (sx * (XI + (XO - XI) / 2), YF - T - 0.03, 0), (XO - XI, 0.06, HO - 0.25), AFF))
    # spiovente delle ali
    prisma(f"spiovente{sx}", [(sx * (XC + 1.0), YF - T), (sx * XO, YF - T), (sx * XO, YF), (sx * (XC + 1.0), YF)], HI + 0.5, 0.6, S)
    # portali laterali (chiusi) e paraste
    box("portale_lat", (sx * 9.2, YF + 0.03, 0), (1.8, 0.1, 3.4), LEGNO_P)
    arco_a_tutto_sesto("lunetta_lat", (sx * 9.2, YF + 0.06, 3.4), 2.6, 0.01, 0.12, S)
    for x in (XC + 1.0, XO):
        box("parasta", (sx * x, YF + 0.1, 0), (0.7, 0.4, HI + 0.5), S)
# frontone centrale
from _comune import _mesh_da_bmesh  # noqa: E402
import bmesh  # noqa: E402
bm = bmesh.new()
tri = [(-XC - 1.2, HC + 3.0), (XC + 1.2, HC + 3.0), (0, HC + 7.5)]
f = bm.faces.new([bm.verts.new((x, YF - T, z)) for x, z in tri])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, T + 0.1, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
_mesh_da_bmesh("frontone", bm, P)
# cornice ad archetti sotto il frontone
for k in range(14):
    box("archetto_facciata", (-XC - 0.4 + k * (2 * XC + 0.8) / 13, YF + 0.1, HC + 2.4), (0.4, 0.2, 0.5), S)

# portale centrale: apertura VERA (si entra), archivolti, lunetta, colonnine
taglio = lambda: arco_a_tutto_sesto("taglio", (0, YF - T / 2, -0.2), 3.6, 4.4, T + 2.0, O, lati=16)
sottrai(facciata, taglio())
sottrai(fod_f, taglio())
aff(fod_f)
for k, (w, prof) in enumerate(((5.6, 0.9), (4.9, 0.7), (4.3, 0.5))):
    ghiera = arco_a_tutto_sesto(f"archivolto{k}", (0, YF + prof / 2, 0), w, 4.4, prof, S if k % 2 == 0 else P, lati=16)
    sottrai(ghiera, arco_a_tutto_sesto("taglio_a", (0, YF + prof / 2, -0.2), 3.6, 4.4, prof + 1.0, O, lati=16))
for sx in (-1, 1):
    colonna("colonna_portale", (sx * 2.25, YF + 0.55, 0), 0.22, 4.4, MARMO)
    box("leone_stiloforo", (sx * 2.25, YF + 0.6, 0), (0.6, 1.0, 0.45), S)
# rosone (vetrata con raggi)
ros = cilindro("rosone_cornice", (0, 0, -0.25), 2.4, 0.5, S, lati=32)
ros.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
ros.data.transform(Matrix.Translation((0, YF + 0.1, HC - 0.5)))
vet = cilindro("rosone", (0, 0, -0.3), 2.0, 0.6, VETRATA, lati=32)
vet.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
vet.data.transform(Matrix.Translation((0, YF + 0.05, HC - 0.5)))
for k in range(12):
    a = k * math.pi / 6
    r = box("raggio_rosone", (0, 0, 0), (0.12, 0.3, 1.9), S)
    r.data.transform(Matrix.Rotation(a, 4, "Y"))
    r.data.transform(Matrix.Translation((0, YF + 0.25, HC - 0.5)))

# ---------------------------------------------------------------- muro di fondo con arco trionfale verso il presbiterio
fondo = box("muro_fondo", (0, YB + T / 2, 0), (W, T, HC), P)
fod_b = box("fodera_fondo", (0, YB + T + 0.03, 0), (W - 2 * T, 0.06, HC), AFF)
for o in (fondo, fod_b):
    sottrai(o, arco_acuto("taglio_trionfale", (0, YB + T / 2, -0.2), 8.0, 7.0, T + 2.0, O))
aff(fod_b)

# ---------------------------------------------------------------- arcate fra le navate (archi a sesto acuto)
def arcata(nome, x, altezza, larghezza_arco, imposta, mat_basso=AFF):
    lung = L - 2 * T
    muro = box(nome, (x, 0, 0), (1.0, lung, altezza), mat_basso)
    for y in BAYS:
        c = arco_acuto("taglio_arco", (0, 0, -0.2), larghezza_arco, imposta, 2.0, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((x, y, 0)))
        sottrai(muro, c)
    aff(muro)
    # fascia d'imposta e capitelli dei pilastri
    for y in (9.8, 0, -9.8):
        box("capitello", (x, y, imposta - 0.4), (1.3, 1.6, 0.4), S)
        box("base_pilastro", (x, y, 0), (1.3, 1.6, 0.5), S)
    return muro


for sx in (-1, 1):
    arcata(f"arcata_c{sx}", sx * XC, HI, 7.2, 6.5)        # fra navata centrale e navatella
    arcata(f"arcata_e{sx}", sx * XI, HO, 6.8, 4.2)        # fra navatella interna ed esterna
    # parte alta della navata centrale (sopra i tetti delle navatelle): fuori pietra, dentro affreschi
    box(f"cleristorio{sx}", (sx * (XC + 0.3), 0, HI), (0.6, L - 2 * T, HC - HI), P)
    aff(box(f"fodera_cler{sx}", (sx * (XC - 0.03), 0, HI), (0.06, L - 2 * T, HC - HI), AFF))
    for y in BAYS:
        box("finestra_cler", (sx * (XC + 0.62), y, HI + 1.3), (0.06, 1.0, 2.2), VETRATA)

# ---------------------------------------------------------------- soffitti affrescati (visti da sotto) e tetti
# volta a sesto acuto della navata centrale: volume capovolto => si vede da dentro
volta = arco_acuto("volta", (0, 0, HC - 0.05), 2 * XC, 0.01, L - 2 * T, VOLTA)
volta.data.transform(Matrix.Translation((0, 0, 0)))
ruota_z(volta, 0)
uv_cubo(volta, 7.0)
capovolgi(volta)
# ...ruotata: il profilo di arco_acuto sta nel piano XZ ed è estruso lungo Y: è già orientato lungo la navata
for sx in (-1, 1):
    s1 = box(f"soffitto_i{sx}", (sx * (XC + XI) / 2, 0, HI - 0.25), (XI - XC - 1.0, L - 2 * T, 0.25), VOLTA)
    uv_cubo(s1, 5.0)
    s2 = box(f"soffitto_e{sx}", (sx * (XI + XO - T) / 2, 0, HO - 0.25), (XO - XI - T - 1.0, L - 2 * T, 0.25), VOLTA)
    uv_cubo(s2, 5.0)
    # tetti delle navatelle a una falda (scendono verso l'esterno)
    falda(f"tetto_i{sx}", [(sx * XC, HI), (sx * (XI + 0.3), HI), (sx * XC, HI + 1.8)], YB, YF - T, TETTO)
    falda(f"tetto_e{sx}", [(sx * XI, HO), (sx * (XO + 0.3), HO), (sx * XI, HO + 1.6)], YB, YF - T, TETTO)
    # muro sopra l'arcata esterna (fra il tetto basso e quello più alto): fuori pietra, dentro affreschi
    box(f"muro_sopra_arcata{sx}", (sx * (XI + 0.2), 0, HO), (0.6, L - 2 * T, HI - HO), P)
    aff(box(f"fodera_sopra_arcata{sx}", (sx * (XI - 0.13), 0, HO), (0.06, L - 2 * T, HI - HO), AFF))
# tetto a capanna della navata centrale
bm = bmesh.new()
tri = [(-XC - 1.6, HC), (XC + 1.6, HC), (0, HC + 9.8)]   # più ampio della volta, che così resta coperta
f = bm.faces.new([bm.verts.new((x, YB, z)) for x, z in tri])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, L - T, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
_mesh_da_bmesh("tetto_centrale", bm, TETTO)

# ---------------------------------------------------------------- presbiterio ottagonale
PC = (0, YB - 5.8)      # centro
R_OTT = 6.6
H_P = 15.0
for k in range(8):
    a0 = math.radians(22.5 + k * 45)
    a1 = math.radians(22.5 + (k + 1) * 45)
    x0, y0 = PC[0] + math.cos(a0) * R_OTT, PC[1] + math.sin(a0) * R_OTT
    x1, y1 = PC[0] + math.cos(a1) * R_OTT, PC[1] + math.sin(a1) * R_OTT
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    ang = math.atan2(y1 - y0, x1 - x0)
    lato = math.hypot(x1 - x0, y1 - y0)
    if mid[1] > PC[1] + R_OTT * 0.8:
        continue    # il lato verso la navata resta aperto (arco trionfale)
    box(f"ottagono{k}", (mid[0], mid[1], 0), (lato + 0.6, T, H_P), P, rot_z=ang)
    nx, ny = -math.cos((a0 + a1) / 2), -math.sin((a0 + a1) / 2)
    aff(box(f"fodera_ott{k}", (mid[0] + nx * (T / 2 + 0.03), mid[1] + ny * (T / 2 + 0.03), 0), (lato, 0.06, H_P), AFF, rot_z=ang))
    if k in (5, 6, 7):  # finestre gotiche
        fx, fy = mid[0] + nx * (T / 2 + 0.07), mid[1] + ny * (T / 2 + 0.07)
        box("finestra_ott", (fx, fy, 6.5), (1.0, 0.05, 4.0), VETRATA, rot_z=ang)
        fx, fy = mid[0] - nx * (T / 2 + 0.03), mid[1] - ny * (T / 2 + 0.03)
        box("finestra_ott_est", (fx, fy, 6.5), (1.0, 0.05, 4.0), VETRATA, rot_z=ang)
# volta ottagonale (dentro, capovolta) e copertura (fuori)
vp = cilindro("volta_presbiterio", (PC[0], PC[1], H_P - 0.05), R_OTT - 0.6, 5.0, VOLTA, lati=8, raggio_alto=0.01)
ruota_z(vp, 22.5, (PC[0], PC[1], 0))
uv_cubo(vp, 6.0)
capovolgi(vp)
tp = cilindro("tetto_presbiterio", (PC[0], PC[1], H_P), R_OTT + 0.8, 5.6, TETTO, lati=8, raggio_alto=0.01)
ruota_z(tp, 22.5, (PC[0], PC[1], 0))
aff(box("pavimento_presbiterio", (PC[0], PC[1], -0.13), (2 * R_OTT, 2 * R_OTT, 0.15), PAV), 2.0)

# altare con gradini e pala dorata
box("gradini_altare", (PC[0], PC[1] - 0.5, 0.3), (5.0, 3.0, 0.3), MARMO)
box("altare", (PC[0], PC[1] - 0.8, 0.6), (3.0, 1.2, 1.1), MARMO)
box("pala", (PC[0], PC[1] - 1.5, 1.7), (2.6, 0.2, 3.0), ORO)
for dx in (-1.2, 1.2):
    cilindro("candelabro", (PC[0] + dx, PC[1] - 0.5, 1.7), 0.05, 0.6, ORO, lati=6)
    sfera("fiamma", (PC[0] + dx, PC[1] - 0.5, 2.38), 0.07, materiale("fiamma", srgb(255, 200, 90), emissione=srgb(255, 190, 80)))

# sepolcro di Raimondello Orsini del Balzo (sul lato sinistro del presbiterio)
SX, SY = PC[0] - 4.6, PC[1] - 1.5
box("basamento_sepolcro", (SX, SY, 0), (1.6, 3.2, 1.0), MARMO)
for dy in (-1.2, 1.2):
    colonna("colonna_sepolcro", (SX, SY + dy, 1.0), 0.14, 1.4, MARMO, capitello=False)
box("sarcofago", (SX, SY, 2.4), (1.4, 3.0, 1.0), MARMO)
box("gisant", (SX, SY, 3.4), (0.6, 2.0, 0.35), MARMO)          # la figura distesa
sfera("gisant_testa", (SX, SY + 1.0, 3.85), 0.2, MARMO)
ghiera = arco_acuto("baldacchino", (SX, SY, 3.8), 3.2, 1.0, 1.6, S)
ruota_z(ghiera, 90, (SX, SY, 0))

# ---------------------------------------------------------------- panche nella navata centrale
for row in range(8):
    y = 12.0 - row * 2.6
    for sx in (-1, 1):
        box("panca_seduta", (sx * 2.2, y, 0.45), (3.4, 0.45, 0.08), LEGNO_P)
        box("panca_schienale", (sx * 2.2, y - 0.22, 0.45), (3.4, 0.06, 0.55), LEGNO_P)
        for dx in (-1.5, 1.5):
            box("panca_gamba", (sx * 2.2 + dx, y, 0), (0.08, 0.45, 0.45), LEGNO_P)

# ---------------------------------------------------------------- dettagli esterni (dic 2026: "a blocchi" -> pietra viva)
# zoccolo in pietra più scura tutto intorno (navate e facciata)
for sx in (-1, 1):
    box("zoccolo_lato", (sx * (XO + 0.12), 0, 0), (0.3, L, 0.9), S)
box("zoccolo_facciata", (0, YF + 0.12, 0), (2 * XO + 0.5, 0.3, 0.9), S)
sottrai(bpy.data.objects["zoccolo_facciata"], box("taglio_z", (0, YF, -0.2), (3.6, 2.0, 2.0), O))

# contrafforti fra le campate e archetti pensili sotto le gronde (navatelle esterne e cleristorio)
for sx in (-1, 1):
    for y in (YF - 1.0, 9.75, 0.0, -9.75, YB + 1.0):
        box("contrafforte", (sx * (XO + 0.45), y, 0), (0.9, 1.1, HO - 1.2), S)
        wedge_h = 1.2
        prisma("contrafforte_cima", [(sx * XO, y - 0.55), (sx * (XO + 0.9), y - 0.55), (sx * (XO + 0.9), y + 0.55), (sx * XO, y + 0.55)], HO - 1.2, 0.35, S)
    n = int((L - 2.0) / 1.3)
    for k in range(n + 1):
        y = YB + 1.0 + k * (L - 2.0) / n
        box("archetto_gronda", (sx * (XO + 0.12), y, HO - 0.7), (0.25, 0.45, 0.55), S)
        box("archetto_cleristorio", (sx * (XI + 0.62), y, HI - 0.6), (0.25, 0.45, 0.45), S)
    box("cornice_gronda", (sx * (XO + 0.2), 0, HO - 0.2), (0.45, L + 0.4, 0.22), S)
    box("cornice_cleristorio", (sx * (XI + 0.65), 0, HI - 0.18), (0.4, L - 2 * T, 0.2), S)
    # cornici in pietra attorno alle vetrate dei fianchi, con l'archetto acuto in cima
    for y in BAYS:
        box("stipite", (sx * (XO + 0.06), y - 0.62, 3.3), (0.14, 0.24, 2.9), S)
        box("stipite", (sx * (XO + 0.06), y + 0.62, 3.3), (0.14, 0.24, 2.9), S)
        box("davanzale", (sx * (XO + 0.08), y, 3.2), (0.2, 1.5, 0.15), S)
        for d in (-1, 1):
            # due conci inclinati a punta sopra la finestra (ruotati attorno al loro centro)
            c = (sx * (XO + 0.06), y + d * 0.3, 6.1)
            t = box("ogiva", (0, 0, -0.1), (0.14, 0.75, 0.2), S)
            t.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(-d * 35), 4, "X"))
    # spioventi inclinati delle ali della facciata (prima erano piatti)
    import bmesh as _bm2
    bm = _bm2.new()
    tri = [(sx * (XC + 1.0), HI + 0.5), (sx * (XO + 0.35), HI + 0.5 - 1.2), (sx * (XC + 1.0), HI + 0.5 + 1.9)]
    f = bm.faces.new([bm.verts.new((x, YF - T, z)) for x, z in tri])
    ext = _bm2.ops.extrude_face_region(bm, geom=[f])
    _bm2.ops.translate(bm, vec=(0, T + 0.2, 0), verts=[v for v in ext["geom"] if isinstance(v, _bm2.types.BMVert)])
    _bm2.ops.recalc_face_normals(bm, faces=bm.faces)
    _mesh_da_bmesh("spiovente_ala", bm, P)

# frontone: cornice inclinata con archetti pensili lungo i due spioventi e croce in cima
alt_f, mezza = 4.5, XC + 1.2
pend = math.atan2(alt_f, mezza)
for sx in (-1, 1):
    c = box("cornice_frontone", (0, 0, 0), (mezza / math.cos(pend) + 0.6, 0.5, 0.35), S)
    c.rotation_euler = (0, -sx * pend, 0)
    c.location = (-sx * mezza / 2, YF + 0.15, HC + 3.0 + alt_f / 2 - 0.05)
    for k in range(1, 7):
        t = k / 7
        a = box("archetto_frontone", (-sx * mezza * (1 - t), YF + 0.12, HC + 3.0 + alt_f * t - 0.75), (0.3, 0.22, 0.45), S)
box("croce", (0, YF - T / 2, HC + 7.5), (0.18, 0.18, 1.8), S)
box("croce_braccio", (0, YF - T / 2, HC + 8.6), (0.9, 0.18, 0.18), S)
# paraste della parte centrale (dividono la facciata in tre) e cornice sopra il portale
for sx in (-1, 1):
    box("parasta_centrale", (sx * (XC + 0.7), YF + 0.15, 0), (0.6, 0.5, HC + 3.0), S)
box("cornice_portale", (0, YF + 0.2, 7.9), (2 * XC + 0.8, 0.45, 0.3), S)
# protiro: due colonnine sui leoni e tettuccio a capanna sopra il portale centrale
for sx in (-1, 1):
    colonna("colonna_protiro", (sx * 2.25, YF + 1.6, 0.45), 0.18, 3.6, P)
    box("leone_protiro", (sx * 2.25, YF + 1.6, 0), (0.55, 1.1, 0.5), S)
box("architrave_protiro", (0, YF + 1.2, 4.05), (5.2, 1.2, 0.35), S)
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, YF + 0.3, z)) for x, z in ((-2.8, 4.4), (2.8, 4.4), (0, 5.8))])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, 1.6, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
_mesh_da_bmesh("tetto_protiro", bm, P)

# texture: pietra leccese vera sulle pareti (2.5 m per ripetizione), coppi sui tetti
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o.data.materials and o.data.materials[0] in (P, TETTO):
        uv_cubo(o, 2.5 if o.data.materials[0] == P else 3.0)

# ---------------------------------------------------------------- luci (il gioco le trasforma in luci calde)
for i, y in enumerate(BAYS):
    luce(f"navata{i}", (0, y, 9.0))
    luce(f"navatella_s{i}", (-(XC + XI) / 2, y, 6.0))
    luce(f"navatella_d{i}", ((XC + XI) / 2, y, 6.0))
luce("presbiterio", (PC[0], PC[1], 9.0))
luce("altare", (PC[0], PC[1] - 0.5, 3.0))

esporta("galatina_santa_caterina", distanza=70, altezza_camera=26)

# seconda anteprima: dentro la navata, verso il presbiterio
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
scena = bpy.context.scene
cam = scena.camera
cam.location = (0, YF - 3.0, 2.2)
d = Vector((0, YB - 6, 4.5)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 22
for o in list(scena.objects):
    if o.name.startswith("luce_"):
        L_ = bpy.data.objects.new("pl_" + o.name, bpy.data.lights.new("pl", "POINT"))
        L_.data.energy = 900
        L_.data.color = (1.0, 0.85, 0.6)
        L_.location = o.location
        scena.collection.objects.link(L_)
scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, "galatina_santa_caterina_interno.png")
bpy.ops.render.render(write_still=True)
print("ANTEPRIMA", scena.render.filepath)
