"""
Basilica di Santa Caterina d'Alessandria, Galatina (1369-1391, voluta da Raimondello Orsini del Balzo).
Modello ESPLORABILE: si entra dal portale centrale con portoni lignei a cassettoni aperti verso l'interno.

Fuori: facciata tripartita con rilievi scolpiti 3D (archivolti a 2 ordini, protiro a cuspide, rosone 3D a 12
raggi, colonne su leoni stilofori scolpiti, portali laterali incassati con oculi 3D, archetti pensili ad arco,
gugliotti, sagrato a gradini, campanile a vela con campane in bronzo), foto reali Wikimedia Commons (CC BY-SA:
vedi Tools/modelli/texture/LEGGIMI_santa_caterina.md), pietra leccese invecchiata PBR con normal map e AO,
contrafforti a gradoni, monofore gotiche incassate e tetti a coppi scalati.

Dentro: cinque navate integralmente affrescate in modo coerente (3 campate con Apocalisse, Genesi, Nuovo
Testamento, sottarchi dipinti a clipei, navatelle affrescate con zoccolo trecentesco, arco trionfale,
controfacciata, pilastri polistili con stemma Orsini, volte a crociera ogivali 3D con costoloni e chiavi di
volta), panche rivolte verso l'altare, acquasantiere, pulpito scolpito, 6 altari laterali nelle navatelle,
lampadari sospesi in ferro battuto, balaustra presbiteriale, presbiterio ottagonale con coro ligneo,
altare maggiore semplice, coro di pietra chiara e sepolcri di Raimondello e Giovanni Antonio Orsini del Balzo.

Misure dall'ingombro di OpenStreetMap (circa 41.6 x 28.0 m + presbiterio). Facciata verso +Y.

    blender -b --python Tools/modelli/affreschi_santa_caterina.py   (compone sc_*.jpg coerenti)
    blender -b --python Tools/modelli/galatina_santa_caterina.py
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401
from _comune import _mesh_da_bmesh  # noqa: E402

nuova_scena()

CARTELLA_TEX_UNITY = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures")


# ---------------------------------------------------------------- texture derivate e normal map locali
def _genera_pietra_scura_e_normali():
    """Ricava sc_pietra_scura.jpg (pietra leccese invecchiata calda) e le normal map *_n.png."""
    src_pietra = os.path.join(CARTELLA_TEXTURE, "pietra_leccese.png")
    dst_scura_b = os.path.join(CARTELLA_TEXTURE, "sc_pietra_scura.jpg")
    dst_scura_u = os.path.join(CARTELLA_TEX_UNITY, "sc_pietra_scura.jpg")
    if os.path.exists(src_pietra):
        img = bpy.data.images.load(src_pietra, check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        a = px.reshape(h, w, 4)
        lum = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
        patina = np.clip((lum - 0.15) * 1.18, 0.25, 1.0)[..., None]
        scura = np.empty_like(a)
        scura[..., 0] = np.clip(a[..., 0] * 0.78 * (0.75 + 0.35 * patina[..., 0]), 0, 1)
        scura[..., 1] = np.clip(a[..., 1] * 0.73 * (0.75 + 0.35 * patina[..., 0]), 0, 1)
        scura[..., 2] = np.clip(a[..., 2] * 0.64 * (0.75 + 0.35 * patina[..., 0]), 0, 1)
        scura[..., 3] = 1.0
        out = bpy.data.images.new("sc_pietra_scura", w, h, alpha=False)
        out.pixels.foreach_set(scura.ravel())
        out.file_format = "JPEG"
        for p in (dst_scura_b, dst_scura_u):
            out.filepath_raw = p
            out.save()
        bpy.data.images.remove(out)
        # pietra chiara delle cornici e delle parti scolpite della facciata: meno gialla, come nelle foto
        grigio = lum[..., None] / max(float(lum.mean()), 1e-3)
        chiara = np.ones_like(a)
        chiara[..., :3] = np.clip(np.array([0.80, 0.735, 0.62]) * (0.55 * grigio + 0.45 * a[..., :3] / a[..., :3].mean(axis=(0, 1))), 0, 1)
        out = bpy.data.images.new("sc_pietra_chiara", w, h, alpha=False)
        out.pixels.foreach_set(chiara.astype(np.float32).ravel())
        out.file_format = "JPEG"
        for p in (os.path.join(CARTELLA_TEXTURE, "sc_pietra_chiara.jpg"), os.path.join(CARTELLA_TEX_UNITY, "sc_pietra_chiara.jpg")):
            out.filepath_raw = p
            out.save()
        bpy.data.images.remove(out)

    # pavimento vero della basilica: lastre di pietra liscia grigio-beige, non a scacchi (dalle foto della navata)
    rng = np.random.default_rng(1391)
    n = 256
    yy, xx = np.mgrid[0:n, 0:n]
    riga = yy * 2 // n
    xo = (xx + riga * (n // 4)) % n
    tono = 1 + rng.uniform(-0.05, 0.04, (2, 2))[riga, xo * 2 // n] + np.kron(rng.uniform(-0.03, 0.03, (32, 32)), np.ones((8, 8)))
    lastre = np.ones((n, n, 4), np.float32)
    lastre[..., :3] = np.array([0.60, 0.56, 0.50]) * tono[..., None]
    lastre[((yy * 2 % n) < 3) | ((xo * 2 % n) < 3), :3] *= 0.80
    out = bpy.data.images.new("sc_pavimento", n, n, alpha=False)
    out.pixels.foreach_set(np.clip(lastre, 0, 1).astype(np.float32).ravel())
    out.file_format = "JPEG"
    for p in (os.path.join(CARTELLA_TEXTURE, "sc_pavimento.jpg"), os.path.join(CARTELLA_TEX_UNITY, "sc_pavimento.jpg")):
        out.filepath_raw = p
        out.save()
    bpy.data.images.remove(out)

    da_normalizzare = [
        ("pietra_leccese.png", 2.6),
        ("sc_pietra_scura.jpg", 3.2),
        ("sc_pietra_chiara.jpg", 2.6),
        ("sc_intonaco_facciata.jpg", 1.8),
        ("sc_facciata_portale.jpg", 3.4),
        ("sc_porta_sx.jpg", 3.2),
        ("sc_porta_dx.jpg", 3.2),
        ("coppi.png", 3.5),
        ("pavimento_chiesa.jpg", 2.0),
        ("sc_pavimento.jpg", 1.2),
    ]
    for fn, forza in da_normalizzare:
        src = os.path.join(CARTELLA_TEXTURE, fn)
        if not os.path.exists(src):
            continue
        base = os.path.splitext(fn)[0]
        dst_b = os.path.join(CARTELLA_TEXTURE, base + "_n.png")
        img = bpy.data.images.load(src, check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        a = px.reshape(h, w, 4)
        alt = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
        for _ in range(2):
            alt = (alt + np.roll(alt, 1, 0) + np.roll(alt, -1, 0) + np.roll(alt, 1, 1) + np.roll(alt, -1, 1)) / 5.0
        dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * 0.5 * forza
        dy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * 0.5 * forza
        n = np.stack([-dx, -dy, np.ones_like(alt)], axis=-1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        rgb = n * 0.5 + 0.5
        out = bpy.data.images.new(base + "_n", w, h, alpha=False)
        out.colorspace_settings.name = "Non-Color"
        buf = np.ones((h, w, 4), np.float32)
        buf[..., :3] = rgb
        out.pixels.foreach_set(buf.ravel())
        out.file_format = "PNG"
        out.filepath_raw = dst_b
        out.save()
        bpy.data.images.remove(out)


_genera_pietra_scura_e_normali()

# ---------------------------------------------------------------- materiali della facciata dalle foto (solo materiali)
# La facciata è un modello 3D: dalle foto frontali di Commons si prendono solo i MATERIALI, cioè le fasce
# scolpite degli stipiti del portale maggiore e un pezzo di muro in conci. Ogni ritaglio è ripetuto a specchio,
# così si ripete senza giunture. Foto: "Galatina - Santa Caterina d'Alessandria - 01.jpg" (vedi LEGGIMI).
FOTO_PORTALE = os.path.join(RADICE, "Tools", "ref_models", "santa_caterina", "Galatina_-_Santa_Caterina_d_Alessandria_-_01.jpg")


def _genera_texture_facciata():
    uscite = {"sc_fregio.jpg": ((367, 1360, 430, 1900), "v"),      # fascia a girali (stipite sinistro)
              "sc_fregio2.jpg": ((242, 1360, 292, 1900), "v"),     # fascia a foglie
              "sc_conci.jpg": ((20, 20, 240, 300), "vh")}          # muro in conci sopra il marcapiano
    if all(os.path.exists(os.path.join(CARTELLA_TEXTURE, n)) for n in uscite):
        return
    img = bpy.data.images.load(FOTO_PORTALE, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[::-1, :, :3]                       # righe dall'alto
    k = w / 1280.0                                             # misure prese sulla versione larga 1280
    for nome, ((x0, y0, x1, y1), specchio) in uscite.items():
        t = a[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]
        if "v" in specchio:
            t = np.concatenate([t, t[::-1]], 0)
        if "h" in specchio:
            t = np.concatenate([t, t[:, ::-1]], 1)
        if nome == "sc_conci.jpg":                               # la foto da vicino è schiarita: nella foto intera della
            t = t * np.array([0.86, 0.80, 0.75], np.float32)     # facciata i conci sono più scuri dell'intonaco
        H, W = t.shape[:2]
        out = bpy.data.images.new(nome, W, H, alpha=False)
        px = np.ones((H, W, 4), np.float32)
        px[..., :3] = t[::-1]
        out.pixels.foreach_set(px.ravel())
        out.file_format = "JPEG"
        for d in (os.path.join(CARTELLA_TEXTURE, nome), os.path.join(CARTELLA_TEX_UNITY, nome)):
            out.filepath_raw = d
            out.save()
        bpy.data.images.remove(out)


_genera_texture_facciata()


def mat_rilievo(nome, file_texture, ruv_min=0.72, ruv_max=0.95, forza_norm=0.8, ao_forza=0.45, ao_dist=2.2, tinta=None):
    """Materiale PBR con texture, normal map reale, rugosità variabile e Ambient Occlusion nelle cavità."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nodi, link = nt.nodes, nt.links
    bsdf = nodi.get("Principled BSDF")

    tex = nodi.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(CARTELLA_TEXTURE, file_texture))
    col_out = tex.outputs["Color"]

    if tinta is not None:
        mul_t = nodi.new("ShaderNodeMix")
        mul_t.data_type = "RGBA"
        mul_t.blend_type = "MULTIPLY"
        mul_t.inputs["Factor"].default_value = 1.0
        mul_t.inputs["B"].default_value = (*tinta, 1.0)
        link.new(col_out, mul_t.inputs["A"])
        col_out = mul_t.outputs["Result"]

    if ao_forza > 0:
        ao = nodi.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = ao_dist
        ramp = nodi.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.20
        ramp.inputs["From Max"].default_value = 1.0
        ramp.inputs["To Min"].default_value = 1.0 - ao_forza
        ramp.inputs["To Max"].default_value = 1.0
        link.new(ao.outputs["AO"], ramp.inputs["Value"])

        mix_ao = nodi.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 1.0
        link.new(col_out, mix_ao.inputs["A"])
        link.new(ramp.outputs["Result"], mix_ao.inputs["B"])
        col_out = mix_ao.outputs["Result"]

    link.new(col_out, bsdf.inputs["Base Color"])

    bw = nodi.new("ShaderNodeRGBToBW")
    link.new(tex.outputs["Color"], bw.inputs["Color"])
    rmap = nodi.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.15
    rmap.inputs["From Max"].default_value = 0.90
    rmap.inputs["To Min"].default_value = ruv_max
    rmap.inputs["To Max"].default_value = ruv_min
    link.new(bw.outputs["Val"], rmap.inputs["Value"])
    link.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    base = os.path.splitext(file_texture)[0]
    norm_path = os.path.join(CARTELLA_TEXTURE, base + "_n.png")
    if os.path.exists(norm_path) and forza_norm > 0:
        ntex = nodi.new("ShaderNodeTexImage")
        ntex.image = bpy.data.images.load(norm_path)
        ntex.image.colorspace_settings.name = "Non-Color"
        nmap = nodi.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = forza_norm
        link.new(ntex.outputs["Color"], nmap.inputs["Color"])
        link.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    elif forza_norm > 0:
        bump = nodi.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = forza_norm * 0.35
        bump.inputs["Distance"].default_value = 0.04
        link.new(bw.outputs["Val"], bump.inputs["Height"])
        link.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return m


# ---------------------------------------------------------------- materiali PBR scolpiti
P = mat_rilievo("pietra_leccese", "pietra_leccese.png", 0.74, 0.96, forza_norm=0.95, ao_forza=0.52, ao_dist=2.6)
S = mat_rilievo("sc_pietra_scura", "sc_pietra_scura.jpg", 0.70, 0.95, forza_norm=1.05, ao_forza=0.55, ao_dist=2.2)
INT_FAC = mat_rilievo("sc_intonaco_facciata", "sc_intonaco_facciata.jpg", 0.76, 0.94, forza_norm=0.55, ao_forza=0.48, ao_dist=2.5)
FREGIO = mat_rilievo("sc_fregio", "sc_fregio.jpg", 0.72, 0.94, forza_norm=1.1, ao_forza=0.5, ao_dist=1.2)
FREGIO2 = mat_rilievo("sc_fregio2", "sc_fregio2.jpg", 0.72, 0.94, forza_norm=1.1, ao_forza=0.5, ao_dist=1.2)
PF = mat_rilievo("sc_pietra_chiara", "sc_pietra_chiara.jpg", 0.74, 0.96, forza_norm=0.95, ao_forza=0.52, ao_dist=2.6)
CONCI_M = mat_rilievo("sc_conci", "sc_conci.jpg", 0.74, 0.95, forza_norm=0.9, ao_forza=0.45, ao_dist=2.0)
O = OMBRA()

# Affreschi coerenti dell'intera basilica
C_PARETI = [
    (mat_rilievo("sc_parete_c1_s", "sc_parete_c1_s.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4),
     mat_rilievo("sc_parete_c1_d", "sc_parete_c1_d.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4)),
    (mat_rilievo("sc_parete_c2_s", "sc_parete_c2_s.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4),
     mat_rilievo("sc_parete_c2_d", "sc_parete_c2_d.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4)),
    (mat_rilievo("sc_parete_c3_s", "sc_parete_c3_s.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4),
     mat_rilievo("sc_parete_c3_d", "sc_parete_c3_d.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4)),
]
C_VOLTE = [
    mat_rilievo("sc_volta_c1", "sc_volta_c1.jpg", 0.82, 0.96, forza_norm=0.25, ao_forza=0.45, ao_dist=2.6),
    mat_rilievo("sc_volta_c2", "sc_volta_c2.jpg", 0.82, 0.96, forza_norm=0.25, ao_forza=0.45, ao_dist=2.6),
    mat_rilievo("sc_volta_c3", "sc_volta_c3.jpg", 0.82, 0.96, forza_norm=0.25, ao_forza=0.45, ao_dist=2.6),
]
CONTROFAC = mat_rilievo("sc_controfacciata", "sc_controfacciata.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.38, ao_dist=2.4)
PILASTRO = mat_rilievo("sc_pilastro", "sc_pilastro.jpg", 0.78, 0.94, forza_norm=0.45, ao_forza=0.42, ao_dist=1.8)
PRESB_S = mat_rilievo("sc_presbiterio_s", "sc_presbiterio_s.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.40, ao_dist=2.4)
PRESB_D = mat_rilievo("sc_presbiterio_d", "sc_presbiterio_d.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.40, ao_dist=2.4)
ARCO_TRIONF = mat_rilievo("sc_arco_trionfale", "sc_arco_trionfale.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.40, ao_dist=2.4)
SOTTARCO = mat_rilievo("sc_sottarco", "sc_sottarco.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.42, ao_dist=1.8)
NAVATELLA = mat_rilievo("sc_navatella", "sc_navatella.jpg", 0.80, 0.95, forza_norm=0.30, ao_forza=0.42, ao_dist=2.4)
VOLTA_PRESB = mat_rilievo("sc_volta_presbiterio", "sc_volta_presbiterio.jpg", 0.82, 0.96, forza_norm=0.20, ao_forza=0.42, ao_dist=2.6)

PAV = mat_rilievo("sc_pavimento", "sc_pavimento.jpg", 0.42, 0.72, forza_norm=0.35, ao_forza=0.45, ao_dist=1.8)
TETTO = mat_rilievo("coppi_tetto", "coppi.png", 0.70, 0.94, forza_norm=1.15, ao_forza=0.50, ao_dist=2.0)
MARMO = mat_rilievo("marmo_bianco", "pietra_leccese.png", 0.35, 0.55, forza_norm=0.25, ao_forza=0.40, ao_dist=1.4, tinta=(1.05, 1.03, 1.00))
MARMO_ROSSO = mat_rilievo("marmo_rosso", "pietra_leccese.png", 0.28, 0.48, forza_norm=0.25, ao_forza=0.40, ao_dist=1.2, tinta=(0.56, 0.22, 0.18))
VETRATA = materiale("vetrata", srgb(45, 72, 118), 0.15, emissione=srgb(115, 138, 178))
VETRATA.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.55
ORO = materiale("oro_altare", srgb(218, 172, 68), 0.26, 0.88)
BRONZO = materiale("bronzo_campane", srgb(115, 92, 58), 0.35, 0.82)
FERRO_B = materiale("ferro_battuto", srgb(34, 34, 38), 0.42, 0.85)
LEGNO_P = mat_rilievo("legno_panche", "sc_pietra_scura.jpg", 0.46, 0.70, forza_norm=0.35, ao_forza=0.50, ao_dist=1.2, tinta=(0.44, 0.28, 0.16))
LEGNO_SCURO = mat_rilievo("legno_portone_int", "sc_pietra_scura.jpg", 0.50, 0.76, forza_norm=0.45, ao_forza=0.55, ao_dist=1.2, tinta=(0.30, 0.19, 0.11))
CERA = materiale("cera_candela", srgb(240, 228, 198), 0.55)
MAT_FIAMMA = materiale("fiamma", srgb(255, 205, 95), emissione=srgb(255, 190, 80))

# ---------------------------------------------------------------- misure (footprint OSM)
L, W, T = 41.6, 28.0, 1.2
YF, YB = L / 2, -L / 2                 # facciata (+Y = +20.8) e fondo (-Y = -20.8)
Y_INT_F, Y_INT_B = YF - T, YB + T      # +19.6 .. -19.6 (interno 39.2 m)
L_INT = Y_INT_F - Y_INT_B

XC, XI, XO = 4.5, 9.5, 14.0
SCALA_Z = 0.8                          # abbassamento dell'interno (vedi "interno abbassato")
HC, HI, HO = 17.0, 10.2, 7.5

BAY_LEN = L_INT / 3.0                  # 13.067 m ciascuna (1=Apocalisse, 2=Genesi, 3=Nuovo Testamento)
BAYS_Y = [(Y_INT_F - (i + 1) * BAY_LEN, Y_INT_F - i * BAY_LEN) for i in range(3)]
BAYS = [(y0 + y1) / 2 for y0, y1 in BAYS_Y]
PIERS_Y = [Y_INT_F - BAY_LEN, Y_INT_F - 2 * BAY_LEN]


# ---------------------------------------------------------------- utilità UV e geometria scolpita
def _lati_a_parte(obj, bm, uv, asse, mat_lati, metri=1.5, fronte=None, zona=None):
    """
    Le facce di taglio (spessore, sottarchi dei tagli ad arco, fianchi dei pilastri) non guardano l'asse della
    proiezione: con la foto proiettata diventerebbero righe stirate. Prendono mat_lati con UV a cubo, oppure
    (zona = u0, v0, u1, v1) un riquadro della stessa texture steso su ogni faccia: muro vero della stessa foto.
    """
    if mat_lati is None:
        return
    mats = obj.data.materials
    if mat_lati.name not in [m.name for m in mats if m]:
        mats.append(mat_lati)
    idx = [m.name if m else "" for m in mats].index(mat_lati.name)
    rot = obj.matrix_world.to_3x3()
    for f in bm.faces:
        n = rot @ f.normal
        if (n[asse] * fronte if fronte else abs(n[asse])) >= 0.5:
            continue
        f.material_index = idx
        a, b = (1, 2) if abs(n.x) >= max(abs(n.y), abs(n.z)) else ((0, 2) if abs(n.y) >= abs(n.z) else (0, 1))
        cos = [obj.matrix_world @ loop.vert.co for loop in f.loops]
        if zona:
            amin, amax = min(c[a] for c in cos), max(c[a] for c in cos)
            bmin, bmax = min(c[b] for c in cos), max(c[b] for c in cos)
        for loop, co in zip(f.loops, cos):
            if zona:
                ta = (co[a] - amin) / max(amax - amin, 1e-4)
                tb = (co[b] - bmin) / max(bmax - bmin, 1e-4)
                loop[uv].uv = (zona[0] + ta * (zona[2] - zona[0]), zona[1] + tb * (zona[3] - zona[1]))
            else:
                loop[uv].uv = (co[a] / metri, co[b] / metri)


def uv_planare_y(obj, x0, x1, z0, z1, v0=0.0, v1=1.0, inverti_u=False, mat_lati=None, fronte=None, zona=None):
    x0, x1 = min(x0, x1), max(x0, x1)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    dx, dz = max(x1 - x0, 1e-4), max(z1 - z0, 1e-4)
    for f in bm.faces:
        for loop in f.loops:
            co = obj.matrix_world @ loop.vert.co
            u = (co.x - x0) / dx
            if inverti_u:
                u = 1.0 - u
            v = v0 + (co.z - z0) / dz * (v1 - v0)
            loop[uv].uv = (min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0))
    _lati_a_parte(obj, bm, uv, 1, mat_lati or SOTTARCO, fronte=fronte, zona=zona)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def uv_planare_x(obj, y0, y1, z0, z1, inverti_u=False, rep_u=1.0, mat_lati=None):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    dy, dz = max(y1 - y0, 1e-4), max(z1 - z0, 1e-4)
    for f in bm.faces:
        for loop in f.loops:
            co = obj.matrix_world @ loop.vert.co
            u = ((co.y - y0) / dy) * rep_u
            if inverti_u:
                u = rep_u - u
            v = (co.z - z0) / dz
            loop[uv].uv = (u if rep_u > 1.0 else min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0))
    _lati_a_parte(obj, bm, uv, 0, mat_lati or SOTTARCO)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def pannello_quad(nome, p00, p10, p11, p01, mat, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    bm = bmesh.new()
    verts = [bm.verts.new(p) for p in (p00, p10, p11, p01)]
    face = bm.faces.new(verts)
    uv = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    for loop, c in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        loop[uv].uv = c
    return _mesh_da_bmesh(nome, bm, mat)


def falda(nome, tri_xz, y0, y1, mat):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in tri_xz])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def falda_cava(nome, x_sx, x_dx, z_base, z_colmo, y0, y1, mat, spessore=0.35):
    """Tetto a capanna CAVO (due falde simmetriche inclinate: zero soletta piatta sotto, non taglia le volte!)."""
    bm = bmesh.new()
    for (xa, za), (xb, zb) in (((x_sx, z_base), (0.0, z_colmo)), ((0.0, z_colmo), (x_dx, z_base))):
        dx, dz = xb - xa, zb - za
        lung = math.hypot(dx, dz)
        nx, nz = -dz / lung, dx / lung
        if nz < 0:
            nx, nz = -nx, -nz
        pts = [
            (xa, za), (xb, zb),
            (xb + nx * spessore, zb + nz * spessore),
            (xa + nx * spessore, za + nz * spessore),
        ]
        f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts])
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def anello_3d(nome, centro, r_in, r_out, profondita, mat, lati=28, ang0=0.0, ang1=2 * math.pi, asse="Y"):
    bm = bmesh.new()
    chiuso = abs((ang1 - ang0) - 2 * math.pi) < 1e-4
    prof = profondita / 2
    for i in range(lati):
        a0 = ang0 + (ang1 - ang0) * i / lati
        a1 = ang0 + (ang1 - ang0) * (i + 1) / lati
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        pts_2d = [(r_in * c0, r_in * s0), (r_out * c0, r_out * s0), (r_out * c1, r_out * s1), (r_in * c1, r_in * s1)]
        if asse == "Y":
            v_f = [bm.verts.new((centro[0] + px, centro[1] + prof, centro[2] + pz)) for px, pz in pts_2d]
            v_b = [bm.verts.new((centro[0] + px, centro[1] - prof, centro[2] + pz)) for px, pz in pts_2d]
        elif asse == "X":
            v_f = [bm.verts.new((centro[0] + prof, centro[1] + px, centro[2] + pz)) for px, pz in pts_2d]
            v_b = [bm.verts.new((centro[0] - prof, centro[1] + px, centro[2] + pz)) for px, pz in pts_2d]
        else:
            v_f = [bm.verts.new((centro[0] + px, centro[1] + pz, centro[2] + prof)) for px, pz in pts_2d]
            v_b = [bm.verts.new((centro[0] + px, centro[1] + pz, centro[2] - prof)) for px, pz in pts_2d]
        bm.faces.new(v_f)
        bm.faces.new(list(reversed(v_b)))
        bm.faces.new((v_f[1], v_b[1], v_b[2], v_f[2]))
        bm.faces.new((v_f[3], v_b[3], v_b[0], v_f[0]))
        if not chiuso and i == 0:
            bm.faces.new((v_f[0], v_b[0], v_b[1], v_f[1]))
        if not chiuso and i == lati - 1:
            bm.faces.new((v_f[2], v_b[2], v_b[3], v_f[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def archetto_pensile_3d(nome, centro, larghezza, prof, mat, asse="Y", gamba=0.25):
    """Archetto pensile come nella foto: arco a tutto sesto su due gambe pendenti (gamba = lunghezza sotto
    l'imposta), ognuna chiusa da una mensolina. centro = punto d'imposta al centro dell'arco."""
    r = larghezza / 2
    sp = max(0.08, larghezza * 0.16)               # spessore di anello e gambe
    cx, cy, cz = centro
    anello_3d(nome + "_arco", (cx, cy, cz), r - sp, r, prof, mat, lati=10, ang0=0.0, ang1=math.pi, asse=asse)
    for s in (-1, 1):
        d = s * (r - sp / 2)
        if asse == "Y":
            box(nome + "_gamba", (cx + d, cy, cz - gamba), (sp, prof, gamba), mat)
            box(nome + "_mensola", (cx + d, cy + 0.02, cz - gamba - 0.12), (sp + 0.06, prof + 0.04, 0.12), mat)
        else:
            box(nome + "_gamba", (cx, cy + d, cz - gamba), (prof, sp, gamba), mat)
            box(nome + "_mensola", (cx + 0.02, cy + d, cz - gamba - 0.12), (prof + 0.04, sp + 0.06, 0.12), mat)


def _profilo_trilobo(ri, n=13):
    """Bordo interno trilobato (unione di 3 cerchi), da 0 a pi: per ogni direzione il punto più lontano."""
    lobi = ((0.55 * ri, 0.0), (-0.55 * ri, 0.0), (0.0, 0.55 * ri))
    q = 0.45 * ri
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        u = (math.cos(a), math.sin(a))
        t = max(u[0] * cx + u[1] * cz + math.sqrt(max(0.0, q * q - cx * cx - cz * cz + (u[0] * cx + u[1] * cz) ** 2))
                for cx, cz in lobi)
        pts.append((t * u[0], t * u[1]))
    return pts


def mensola_gradini(nome, x, y_fronte, z_alto, larg, prof, mat):
    """Mensola modanata a 3 gradini sotto il peduccio (come sotto gli archetti della facciata)."""
    zb = z_alto
    for i, (dl, dp, h) in enumerate(((0.06, 0.06, 0.1), (0.02, 0.03, 0.09), (-0.02, 0.0, 0.09))):
        zb -= h
        box(f"{nome}_m{i}", (x, y_fronte - (prof + dp) / 2, zb), (larg + dl, prof + dp, h), mat)


def fila_archetti(nome, xs, z_imposta, z_cima, r, y_fronte, prof, mat, gamba=0.25, trilobi=None, sp=0.09):
    """Archetti pensili CONTIGUI come nella foto: gli archi sono aperture ricavate in una fascia di pietra in rilievo
    che riempie i pennacchi e sale fino alla cornice (z_cima(x), di solito il sotto della cornice). Archi orizzontali
    a gradini lungo la falda; il peduccio fra due archi è in comune e la gamba dell'arco più alto scende fino al
    livello del vicino, poi una mensola a gradini. xs: centri in ordine; trilobi(k): True = arco trilobato."""
    zs = [z_imposta(x) for x in xs]
    peducci = {}                                          # x del peduccio -> (cima, piede): uno solo se condiviso
    for k, (x, z) in enumerate(zip(xs, zs)):
        ri = r - sp
        if trilobi and trilobi(k):
            interno = [(x + px, z + pz) for px, pz in _profilo_trilobo(ri)]
        else:
            interno = [(x + ri * math.cos(math.pi * i / 14), z + ri * math.sin(math.pi * i / 14)) for i in range(15)]
        # pezzo di fascia: dal centro del peduccio condiviso (o dal bordo, in fondo alla fila) fino alla cornice
        bordi = []
        for lato in (-1, 1):
            ha_vicino = any(abs(xj - (x + lato * (2 * r - sp))) < 0.05 for xj in xs)
            bordi.append(x + lato * (r - sp / 2 if ha_vicino else r))
        xa, xb = bordi
        cima = [(xa + (xb - xa) * t / 4, z_cima(xa + (xb - xa) * t / 4)) for t in range(5)]   # 5 punti: segue il colmo
        contorno = [(xa, z)] + cima + [(xb, z)] + interno     # interno va da (x+ri, z) a (x-ri, z)
        dy = 0.006 * (k % 2)                              # pezzi vicini non complanari (niente spicchi neri)
        estrudi_xz(f"{nome}_arco{k}", contorno, y_fronte - prof + dy, y_fronte + dy, mat)
        for lato in (-1, 1):
            xl = x + lato * (r - sp / 2)
            vicini = [zj for xj, zj in zip(xs, zs) if abs(xj - (x + lato * (2 * r - sp))) < 0.05]
            z_basso = min([z] + vicini)                   # scende fino all'imposta del vicino più basso
            chiave = round(xl, 2)
            cima, piede = peducci.get(chiave, (z, z_basso - gamba))
            peducci[chiave] = (max(cima, z), min(piede, z_basso - gamba))
    # gambe e mensole create una volta: due box coincidenti, fusi all'export, davano facce nere
    for i, (xl, (cima, piede)) in enumerate(sorted(peducci.items())):
        if cima - piede > 1e-3:
            box(f"{nome}_gamba{i}", (xl, y_fronte - prof / 2 + 0.01, piede), (sp, prof, cima - piede), mat)   # 1 cm davanti agli archi
        mensola_gradini(f"{nome}_mens{i}", xl, y_fronte + 0.04, piede, sp + 0.08, prof + 0.04, mat)


def arco_campata(nome, larghezza, imposta, freccia, spessore, mat, lati=12):
    hw = larghezza / 2
    pts = [(-hw, 0), (hw, 0), (hw, imposta)]
    for i in range(1, lati):
        ang = math.pi / 2 * (i / lati)
        pts.append((hw * math.cos(ang), imposta + freccia * math.sin(ang) ** 0.85))
    pts.append((0.0, imposta + freccia))
    for i in range(lati - 1, 0, -1):
        ang = math.pi / 2 * (i / lati)
        pts.append((-hw * math.cos(ang), imposta + freccia * math.sin(ang) ** 0.85))
    pts.append((-hw, imposta))
    bm = bmesh.new()
    front = [bm.verts.new((x, -spessore / 2, z)) for x, z in pts]
    f = bm.faces.new(front)
    est = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, spessore, 0), verts=[v for v in est["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def sottarco_dipinto_x(nome, x_centro, y_c, larghezza, imposta, freccia, profondita_x, mat, lati=14):
    """Rivestimento curvo dell'intradosso dell'arco con sc_sottarco.jpg (clipei e fasce cosmatesche!)."""
    hw = larghezza / 2 - 0.02
    hx = profondita_x / 2
    pts = [(y_c + hw, 0.0), (y_c + hw, imposta)]
    for i in range(1, lati):
        ang = math.pi * (i / lati)
        pts.append((y_c + hw * math.cos(ang), imposta + freccia * (math.sin(ang) ** 0.85) - 0.02))
    pts.append((y_c - hw, imposta))
    pts.append((y_c - hw, 0.0))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    # lunghezza cumulativa lungo l'arco per UV v senza distorsioni
    dists = [0.0]
    for i in range(1, len(pts)):
        dists.append(dists[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = max(dists[-1], 1.0)
    for i in range(len(pts) - 1):
        y0, z0 = pts[i]
        y1, z1 = pts[i + 1]
        # Scala v proporzionata alla larghezza reale dell'intradosso (512x1024 -> 1:2) così i clipei restano CERCHI perfetti!
        rep_v = tot / max(profondita_x * 2.0, 1.0)
        v0, v1 = dists[i] / tot * rep_v, dists[i + 1] / tot * rep_v
        va = bm.verts.new((x_centro - hx, y0, z0))
        vb = bm.verts.new((x_centro + hx, y0, z0))
        vc = bm.verts.new((x_centro + hx, y1, z1))
        vd = bm.verts.new((x_centro - hx, y1, z1))
        # normale rivolta verso il centro dell'apertura dell'arco (visibile da sotto!)
        f = bm.faces.new((va, vb, vc, vd))
        # verifica orientamento verso il centro dell'arco (x_centro, y_c, 1.5)
        mid = (va.co + vb.co + vc.co + vd.co) * 0.25
        f.normal_update()
        if f.normal.dot(Vector((x_centro, y_c, 1.0)) - mid) < 0:
            f.normal_flip()
        for lp in f.loops:
            u = 0.0 if lp.vert.co.x < x_centro else 1.0
            v = v0 if abs(lp.vert.co.y - y0) + abs(lp.vert.co.z - z0) < 1e-3 else v1
            lp[uv].uv = (u, v)
    return _mesh_da_bmesh(nome, bm, mat)


def ghiera_ogivale_3d(nome, x_pos, y_c, larghezza, imposta, freccia, spessore_x, spessore_arco, mat, lati=12):
    hw = larghezza / 2
    pts_in, pts_out = [], []
    for i in range(lati + 1):
        ang = math.pi * (i / lati)
        s = math.sin(ang) ** 0.85
        c = math.cos(ang)
        pts_in.append((y_c + hw * c, imposta + freccia * s))
        pts_out.append((y_c + (hw + spessore_arco) * c, imposta + (freccia + spessore_arco) * s))
    bm = bmesh.new()
    hx = spessore_x / 2
    for i in range(lati):
        y0i, z0i = pts_in[i]
        y1i, z1i = pts_in[i + 1]
        y0o, z0o = pts_out[i]
        y1o, z1o = pts_out[i + 1]
        vf = [bm.verts.new((x_pos + hx, y0i, z0i)), bm.verts.new((x_pos + hx, y0o, z0o)),
              bm.verts.new((x_pos + hx, y1o, z1o)), bm.verts.new((x_pos + hx, y1i, z1i))]
        vb = [bm.verts.new((x_pos - hx, y0i, z0i)), bm.verts.new((x_pos - hx, y0o, z0o)),
              bm.verts.new((x_pos - hx, y1o, z1o)), bm.verts.new((x_pos - hx, y1i, z1i))]
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        bm.faces.new((vf[1], vb[1], vb[2], vf[2]))
        bm.faces.new((vf[3], vb[3], vb[0], vf[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def finestra_gotica(nome, centro, larghezza, altezza, rot_z=0.0, prof=0.30):
    objs = []
    hw = larghezza / 2
    objs.append(box(nome + "_vetro", (0, -0.02, 0.1), (larghezza - 0.14, 0.06, altezza - 0.15), VETRATA))
    for sx in (-1, 1):
        objs.append(box(nome + "_stip", (sx * (hw + 0.08), prof * 0.35, -0.05), (0.20, prof, altezza + 0.1), S))
    objs.append(box(nome + "_dav", (0, prof * 0.55, -0.22), (larghezza + 0.50, prof + 0.18, 0.22), S))
    objs.append(box(nome + "_mullion_v", (0, prof * 0.18, 0.1), (0.09, 0.10, altezza - 0.1), S))
    objs.append(box(nome + "_mullion_h", (0, prof * 0.18, altezza * 0.55), (larghezza - 0.06, 0.10, 0.09), S))
    for d in (-1, 1):
        og = box(nome + "_og", (0, 0, -0.11), (larghezza * 0.72, prof + 0.08, 0.22), S)
        og.data.transform(Matrix.Translation((d * hw * 0.50, prof * 0.40, altezza + 0.14)) @ Matrix.Rotation(math.radians(d * 38), 4, "Y"))
        objs.append(og)
    m_rot = Matrix.Translation(centro) @ Matrix.Rotation(rot_z, 4, "Z")
    for ob in objs:
        ob.data.transform(m_rot)
    return objs


def leone_stiloforo_3d(nome, centro, mat, scala=1.0):
    """Leone stiloforo scolpito (plinto, corpo accovacciato, criniera, testa e zampe anteriori)."""
    x, y, z = centro
    s = scala
    box(nome + "_plinto", (x, y, z), (0.76 * s, 1.18 * s, 0.20 * s), mat)
    # corpo accovacciato + criniera + testa che guarda verso la piazza (+Y)
    box(nome + "_corpo", (x, y - 0.05 * s, z + 0.20 * s), (0.50 * s, 0.82 * s, 0.44 * s), mat)
    sfera(nome + "_criniera", (x, y + 0.26 * s, z + 0.50 * s), 0.28 * s, mat, anelli=6, segmenti=10, schiaccia=0.95)
    sfera(nome + "_testa", (x, y + 0.42 * s, z + 0.54 * s), 0.19 * s, mat, anelli=6, segmenti=10)
    for dx in (-0.17, 0.17):
        box(nome + "_zampa", (x + dx * s, y + 0.34 * s, z + 0.20 * s), (0.14 * s, 0.36 * s, 0.18 * s), mat)


def pinnacolo_gotico(nome, centro, raggio, altezza, mat):
    """Gugliotto/pinnacolo in pietra leccese."""
    x, y, z = centro
    box(nome + "_dado", (x, y, z), (raggio * 2.2, raggio * 2.2, altezza * 0.38), mat)
    piramide(nome + "_guglia", (x, y, z + altezza * 0.38), raggio * 1.15, altezza * 0.62, mat, lati=4)
    sfera(nome + "_palla", (x, y, z + altezza + 0.06), raggio * 0.26, mat, anelli=5, segmenti=8)


def lampadario_gotico(nome, centro_chiave, z_anello, raggio=1.25):
    """Lampadario sospeso in ferro battuto con catena dalla chiave di volta, anello e 8 candele accese."""
    x, y, z_top = centro_chiave
    # catena verticale
    cilindro(nome + "_catena", (x, y, z_anello + 1.1), 0.035, max(0.5, z_top - z_anello - 1.1), FERRO_B, lati=6)
    # corona circolare in ferro battuto
    anello_3d(nome + "_anello", (x, y, z_anello), raggio - 0.08, raggio + 0.08, 0.14, FERRO_B, lati=20, asse="Z")
    # 4 tiranti inclinati verso il nodo centrale
    for k in range(4):
        a = k * math.pi / 2
        px, py = x + math.cos(a) * raggio, y + math.sin(a) * raggio
        p0, p1 = Vector((px, py, z_anello + 0.07)), Vector((x, y, z_anello + 1.25))
        dv = p1 - p0
        rod = cilindro(nome + f"_tir{k}", (0, 0, 0), 0.022, dv.length, FERRO_B, lati=5)
        rod.data.transform(Matrix.Translation(p0) @ dv.to_track_quat("Z", "Y").to_matrix().to_4x4())
    # 8 candele accese sull'anello
    for k in range(8):
        a = k * math.pi / 4
        cx, cy = x + math.cos(a) * raggio, y + math.sin(a) * raggio
        cilindro(nome + f"_piatto{k}", (cx, cy, z_anello + 0.07), 0.09, 0.03, ORO, lati=8)
        cilindro(nome + f"_cand{k}", (cx, cy, z_anello + 0.10), 0.032, 0.24, CERA, lati=6)
        sfera(nome + f"_fiamma{k}", (cx, cy, z_anello + 0.39), 0.055, MAT_FIAMMA, anelli=5, segmenti=8)


def altare_laterale(nome, x_muro, y_c, verso_x, mat_pala):
    """Altare laterale barocco/rinascimentale scolpito nelle navatelle (visibile attraverso gli archi!)."""
    # verso_x = -1 se sul muro +X (guarda verso -X), +1 se sul muro -X (guarda verso +X)
    cx = x_muro + verso_x * 0.72
    # gradino + mensa + paliotto marmo rosso
    box(nome + "_grad", (cx + verso_x * 0.25, y_c, 0.0), (1.75, 3.3, 0.20), MARMO)
    box(nome + "_mensa_base", (cx, y_c, 0.20), (1.15, 2.6, 0.95), MARMO)
    box(nome + "_paliotto", (cx + verso_x * 0.59, y_c, 0.30), (0.06, 2.1, 0.72), MARMO_ROSSO)
    box(nome + "_mensa_top", (cx + verso_x * 0.05, y_c, 1.15), (1.30, 2.85, 0.12), MARMO)
    # alzata con colonne scanalate, cornice scolpita e pala votiva incorniciata
    ax = x_muro + verso_x * 0.26
    box(nome + "_dossale", (ax, y_c, 1.27), (0.36, 2.55, 3.55), S)
    for dy in (-1.05, 1.05):
        colonna(nome + "_col", (ax + verso_x * 0.26, y_c + dy, 1.27), 0.13, 3.25, MARMO)
    # cornice dorata + pala affrescata
    box(nome + "_cornice_oro", (ax + verso_x * 0.18, y_c, 1.55), (0.12, 1.72, 2.65), ORO)
    pala = box(nome + "_pala", (ax + verso_x * 0.24, y_c, 1.65), (0.04, 1.52, 2.45), mat_pala)
    uv_planare_x(pala, y_c - 0.76, y_c + 0.76, 1.65, 4.10)
    # timpano triangolare scolpito in cima
    box(nome + "_architrave", (ax + verso_x * 0.18, y_c, 4.55), (0.58, 2.85, 0.28), S)
    bm = bmesh.new()
    tri = [(-1.35, 4.83), (1.35, 4.83), (0.0, 5.75)]
    f = bm.faces.new([bm.verts.new((ax - 0.12, y_c + yy, zz)) for yy, zz in tri])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(verso_x * 0.56, 0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _mesh_da_bmesh(nome + "_timpano", bm, S)
    # candelabri + croce sulla mensa
    for dy in (-0.85, 0.85):
        cilindro(nome + "_cand", (cx + verso_x * 0.18, y_c + dy, 1.27), 0.04, 0.42, ORO, lati=6)
        sfera(nome + "_fiamma", (cx + verso_x * 0.18, y_c + dy, 1.74), 0.055, MAT_FIAMMA, anelli=5, segmenti=8)
    box(nome + "_croce_v", (cx + verso_x * 0.12, y_c, 1.27), (0.05, 0.05, 0.65), ORO)
    box(nome + "_croce_h", (cx + verso_x * 0.12, y_c, 1.72), (0.05, 0.34, 0.05), ORO)


def acquasantiera_3d(nome, centro):
    """Acquasantiera scolpita in marmo bianco all'ingresso della navata."""
    x, y, z = centro
    box(nome + "_base", (x, y, z), (0.58, 0.58, 0.16), MARMO)
    cilindro(nome + "_fusto", (x, y, z + 0.16), 0.14, 0.68, MARMO, lati=12, raggio_alto=0.11)
    cilindro(nome + "_coppa", (x, y, z + 0.84), 0.14, 0.24, MARMO, lati=12, raggio_alto=0.38)
    cilindro(nome + "_bordo", (x, y, z + 1.08), 0.38, 0.08, MARMO, lati=12)
    cilindro(nome + "_acqua", (x, y, z + 1.09), 0.31, 0.04, VETRATA, lati=12)


def volta_crociera_campata(nome, x0, x1, y0, y1, z_imposta, z_lunetta, z_chiave, mat, suddiv=10, con_costoloni=True):
    """Volta a crociera ogivale 3D vista da sotto con costoloni diagonali scolpiti e chiave di volta."""
    bm = bmesh.new()
    griglia = []
    for iy in range(suddiv + 1):
        v = iy / suddiv
        y = y0 + (y1 - y0) * v
        sy = math.sin(math.pi * v)
        riga = []
        for ix in range(suddiv + 1):
            u = ix / suddiv
            x = x0 + (x1 - x0) * u
            sx = math.sin(math.pi * u)
            dz_lato = (z_lunetta - z_imposta) * (sx + sy)
            dz_corr = (2 * (z_lunetta - z_imposta) - (z_chiave - z_imposta)) * sx * sy
            z = z_imposta + dz_lato - dz_corr
            riga.append(bm.verts.new((x, y, z)))
        griglia.append(riga)
    uv = bm.loops.layers.uv.verify()
    for iy in range(suddiv):
        for ix in range(suddiv):
            v00, v10 = griglia[iy][ix], griglia[iy][ix + 1]
            v11, v01 = griglia[iy + 1][ix + 1], griglia[iy + 1][ix]
            f = bm.faces.new((v00, v01, v11, v10))
            u0, u1 = ix / suddiv, (ix + 1) / suddiv
            vv0, vv1 = iy / suddiv, (iy + 1) / suddiv
            for loop, c in zip(f.loops, ((u0, vv0), (u0, vv1), (u1, vv1), (u1, vv0))):
                loop[uv].uv = c
    volta_ob = _mesh_da_bmesh(nome, bm, mat)

    if con_costoloni:
        for diag in (0, 1):
            bm_r = bmesh.new()
            w_rib, h_rib = 0.22, 0.28
            for i in range(suddiv):
                t0, t1 = i / suddiv, (i + 1) / suddiv
                u0, v0 = (t0, t0) if diag == 0 else (t0, 1.0 - t0)
                u1, v1 = (t1, t1) if diag == 0 else (t1, 1.0 - t1)

                def pt_v(uu, vv):
                    sx, sy = math.sin(math.pi * uu), math.sin(math.pi * vv)
                    dz_l = (z_lunetta - z_imposta) * (sx + sy)
                    dz_c = (2 * (z_lunetta - z_imposta) - (z_chiave - z_imposta)) * sx * sy
                    return Vector((x0 + (x1 - x0) * uu, y0 + (y1 - y0) * vv, z_imposta + dz_l - dz_c))

                p0, p1 = pt_v(u0, v0), pt_v(u1, v1)
                dir_xy = Vector((p1.x - p0.x, p1.y - p0.y, 0.0)).normalized()
                perp = Vector((-dir_xy.y, dir_xy.x, 0.0)) * (w_rib / 2)
                a0, a1 = bm_r.verts.new(p0 - perp - Vector((0, 0, h_rib))), bm_r.verts.new(p0 + perp - Vector((0, 0, h_rib)))
                b0, b1 = bm_r.verts.new(p1 - perp - Vector((0, 0, h_rib))), bm_r.verts.new(p1 + perp - Vector((0, 0, h_rib)))
                c0, c1 = bm_r.verts.new(p0 - perp + Vector((0, 0, 0.04))), bm_r.verts.new(p0 + perp + Vector((0, 0, 0.04)))
                d0, d1 = bm_r.verts.new(p1 - perp + Vector((0, 0, 0.04))), bm_r.verts.new(p1 + perp + Vector((0, 0, 0.04)))
                bm_r.faces.new((a0, a1, b1, b0))
                bm_r.faces.new((a0, b0, d0, c0))
                bm_r.faces.new((a1, c1, d1, b1))
            bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
            _mesh_da_bmesh(f"{nome}_costolone_{diag}", bm_r, PF)
        cilindro(f"{nome}_chiave", ((x0 + x1) / 2, (y0 + y1) / 2, z_chiave - 0.42), 0.44, 0.46, PF, lati=12)
    return volta_ob


def arcone_trasversale(nome, y, x0, x1, z_imposta, z_lunetta, mat, spessore=0.52, prof=0.42, lati=12):
    bm = bmesh.new()
    sp = spessore / 2
    for i in range(lati):
        t0, t1 = i / lati, (i + 1) / lati
        xa, xb = x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1
        za = z_imposta + (z_lunetta - z_imposta) * math.sin(math.pi * t0)
        zb = z_imposta + (z_lunetta - z_imposta) * math.sin(math.pi * t1)
        va0, va1 = bm.verts.new((xa, y - sp, za - prof)), bm.verts.new((xa, y + sp, za - prof))
        vb0, vb1 = bm.verts.new((xb, y - sp, zb - prof)), bm.verts.new((xb, y + sp, zb - prof))
        ua0, ua1 = bm.verts.new((xa, y - sp, za + 0.06)), bm.verts.new((xa, y + sp, za + 0.06))
        ub0, ub1 = bm.verts.new((xb, y - sp, zb + 0.06)), bm.verts.new((xb, y + sp, zb + 0.06))
        bm.faces.new((va0, va1, vb1, vb0))
        bm.faces.new((va0, vb0, ub0, ua0))
        bm.faces.new((va1, ua1, ub1, vb1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


# ---------------------------------------------------------------- pavimento
# il piano sta a +ALZO_PAV (dopo l'abbassamento): sopra le pavimentazioni della piazza (fino a 9 cm), che in Unity
# passano sotto la chiesa e coprivano il pavimento. Gli arredi salgono con lui.
ALZO_PAV = 0.12
uv_cubo(box("pavimento", (0, 0, -0.13), (W, L, 0.13 + ALZO_PAV / SCALA_Z), PAV), 2.0)

# ---------------------------------------------------------------- muri perimetrali laterali (navatelle affrescate!)
for sx in (-1, 1):
    box(f"muro_lato{sx}", (sx * (XO - T / 2), 0, 0), (T, L, HO), P)
    # Parete interna delle navatelle affrescata con sc_navatella (zoccolo + santi incorniciati + fregio!)
    fod_lat = box(f"fodera_lato{sx}", (sx * (XO - T - 0.03), 0, 0), (0.06, L_INT, HO - 0.25), NAVATELLA)
    uv_planare_x(fod_lat, Y_INT_B, Y_INT_F, 0.0, HO - 0.25, inverti_u=(sx == 1), rep_u=3.0)
    for idx_b, y in enumerate(BAYS):
        finestra_gotica(f"fin_lato_{sx}", (sx * (XO + 0.02), y, 3.0), 1.05, 2.7, rot_z=math.radians(-90 * sx), prof=0.28)
        # Altare laterale scolpito in ogni campata (visibile attraverso le arcate della navata centrale!)
        mat_pala_lat = PRESB_S if (idx_b + (1 if sx > 0 else 0)) % 2 == 0 else PRESB_D
        altare_laterale(f"altare_lat_{sx}_{idx_b}", sx * (XO - T - 0.06), y, -sx, mat_pala_lat)

# ---------------------------------------------------------------- facciata 3D (misure dalle foto frontali, simmetrica)
# Tutto è modellato: muro basso intonacato, corpo centrale alto in conci, cornici, archetti pensili, pilastri,
# protiro su leoni e colonne, archivolti a fasce scolpite, rosone tondo a 12 petali, portali laterali, oculi.
# Le misure vengono dalle foto frontali e dalla foto intera raddrizzata, ma il disegno è dritto e simmetrico.
# x modello: + a SINISTRA di chi guarda la facciata (che guarda +Y). La facciata non segue SCALA_Z.
PORTA_W, PORTA_H = 2.5, 4.0
Z_MARC = 8.95                       # marcapiano
Y_ALTO = YF - 0.25                  # il corpo centrale alto è arretrato: il muro basso ne nasconde il piede


def estrudi_xz(nome, pts, y0, y1, mat):
    """Poligono nel piano XZ estruso da y0 a y1 (riusa falda)."""
    return falda(nome, pts, y0, y1, mat)


def specchia(mezza):
    return [(x, z) for x, z in reversed(mezza)] + [(-x, z) for x, z in mezza[1:]]


def uv_fascia(obj, cx, cz, r_in, r_out, verticale=False):
    """Fascia scolpita: u attraverso la fascia, v lungo l'arco (o lungo z) con le proporzioni della texture."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    larg = max(r_out - r_in, 1e-3)
    img = obj.data.materials[0].node_tree.nodes["Image Texture"].image
    passo = larg * img.size[1] / img.size[0]
    rm = (r_in + r_out) / 2
    for f in bm.faces:
        cos = [obj.matrix_world @ lp.vert.co for lp in f.loops]
        if verticale:
            for lp, co in zip(f.loops, cos):
                lp[uv].uv = ((abs(co.x - cx) - r_in) / larg, co.z / passo)
            continue
        ang = [math.atan2(co.z - cz, co.x - cx) for co in cos]
        if max(ang) - min(ang) > math.pi:
            ang = [x + 2 * math.pi if x < 0 else x for x in ang]
        for lp, co, an in zip(f.loops, cos, ang):
            r = math.hypot(co.x - cx, co.z - cz)
            lp[uv].uv = ((r - r_in) / larg, an * rm / passo)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def ghiera(nome, cx, cz, r_in, r_out, y_fronte, prof, mat, ang0=0.0, ang1=math.pi, lati=24):
    o = anello_3d(nome, (cx, y_fronte - prof / 2, cz), r_in, r_out, prof, mat, lati=lati, ang0=ang0, ang1=ang1)
    return uv_fascia(o, cx, cz, r_in, r_out) if mat in (FREGIO, FREGIO2) else o


def portale(nome, cx, z_imp, fasce, y_muro, porta_w, porta_h, lunetta_mat):
    """Portale strombato: fasce concentriche (r_in, r_out, sporgenza, materiale) ad arco + stipiti fino a terra."""
    for i, (r0, r1, sp, mat) in enumerate(fasce):
        ghiera(f"{nome}_arco{i}", cx, z_imp, r0, r1, y_muro + sp, sp + 0.05, mat)
        for s in (-1, 1):
            o = box(f"{nome}_stipite{i}", (cx + s * (r0 + r1) / 2, y_muro + sp / 2 - 0.025, 0), (r1 - r0, sp + 0.05, z_imp), mat)
            if mat in (FREGIO, FREGIO2):
                uv_fascia(o, cx, 0, r0, r1, verticale=True)
    r_l = fasce[0][0]
    # lunetta intonacata e architrave sopra la porta
    uv_cubo(anello_3d(f"{nome}_lunetta", (cx, y_muro + 0.01, z_imp), 0.001, r_l, 0.04, lunetta_mat, lati=20, ang0=0, ang1=math.pi), 3.0)
    uv_cubo(box(f"{nome}_lunetta_piede", (cx, y_muro + 0.01, porta_h), (2 * r_l, 0.04, z_imp - porta_h), lunetta_mat), 3.0)
    box(f"{nome}_architrave", (cx, y_muro + 0.06, porta_h), (porta_w + 0.2, 0.14, min(0.45, z_imp - porta_h)), PF)


# --- muro basso (z <= marcapiano, con i timpanetti delle navate laterali), intonacato
# Le due ali NON sono uguali (misure dalla foto intera della facciata, presa di sbieco e riportata in metri con
# l'altezza del marcapiano): a sinistra il muro è più alto, a destra più basso. Per ogni lato: quota d'attacco al
# corpo centrale, colmo del timpanetto, quota del tratto piano esterno.
X_ATT, X_COLMO, X_PIANO = 6.2, 8.8, 11.4
ALI = {1: (Z_MARC, 10.75, 9.6), -1: (8.35, 9.6, 8.1)}


def quota_ala(s, x):
    """Quota del filo alto del muro dell'ala s (+1 sinistra di chi guarda) all'ascissa |x|."""
    zi, zp, zj = ALI[s]
    x = abs(x)
    if x <= X_COLMO:
        return zi + (zp - zi) * (x - X_ATT) / (X_COLMO - X_ATT)
    return zp + (zj - zp) * min(x - X_COLMO, X_PIANO - X_COLMO) / (X_PIANO - X_COLMO)


BASSO = ([(14.1, 0.0), (14.1, ALI[1][2]), (X_PIANO, ALI[1][2]), (X_COLMO, ALI[1][1]), (X_ATT, Z_MARC), (-X_ATT, Z_MARC),
          (-X_ATT, ALI[-1][0]), (-X_COLMO, ALI[-1][1]), (-X_PIANO, ALI[-1][2]), (-14.1, ALI[-1][2]), (-14.1, 0.0)])
muro_basso = estrudi_xz("fac_muro_basso", BASSO, YF - T, YF, INT_FAC)
sottrai(muro_basso, box("taglio_porta", (0, YF - T / 2, -0.1), (PORTA_W, T + 1.0, PORTA_H + 0.1), O))
uv_cubo(muro_basso, 3.0)
# --- corpo centrale alto in conci, arretrato, con i due pilastri d'angolo
ALTO = [(0.0, 18.4), (5.35, 14.0), (5.35, Z_MARC - 0.3)]
uv_cubo(estrudi_xz("fac_muro_alto", specchia(ALTO), YF - T, Y_ALTO, CONCI_M), 2.4)
for s in (-1, 1):
    uv_cubo(box("fac_pilastro", (s * 5.78, YF - T / 2 - 0.1, Z_MARC - 0.3), (0.85, T, 13.3 - Z_MARC + 0.3), CONCI_M), 2.4)
    box("fac_pilastro_cimasa", (s * 5.78, YF - T / 2 - 0.05, 13.3), (1.0, T + 0.2, 0.22), PF)
    # colonnine libere ai fianchi del timpano (sopra le navatelle) con capitello
    cilindro("fac_colonnina", (s * 6.62, YF - 0.55, Z_MARC), 0.24, 4.0, PF, lati=12)
    box("fac_colonnina_cap", (s * 6.62, YF - 0.55, Z_MARC + 4.0), (0.62, 0.62, 0.3), PF)
    # statue sugli angoli del timpano
    cilindro("fac_statua", (s * 5.6, YF - 0.3, 13.52), 0.2, 0.75, PF, lati=10, raggio_alto=0.14)
    sfera("fac_statua_testa", (s * 5.6, YF - 0.3, 14.4), 0.13, PF, anelli=5, segmenti=8)

# --- cornici: marcapiano, falde del timpano centrale e dei timpanetti, gronde delle ali
box("fac_marcapiano", (0, YF + 0.06, Z_MARC - 0.18), (12.6, 0.3, 0.22), PF)
for s in (-1, 1):
    zi, zp, zj = ALI[s]
    box("fac_cornice_ala", (s * (X_PIANO + 14.1) / 2, YF + 0.06, zj - 0.18), (14.1 - X_PIANO + 0.1, 0.3, 0.22), PF)
    estrudi_xz("fac_cornice_falda", [(0.0, 18.55), (s * 5.55, 14.0), (s * 5.55, 14.0 - 0.26), (0.0, 18.55 - 0.26)],
               YF - T - 0.1, Y_ALTO + 0.28, PF)
    for (xa, za), (xb, zb) in (((X_ATT, zi + 0.04), (X_COLMO, zp + 0.15)), ((X_COLMO, zp + 0.15), (X_PIANO, zj + 0.04))):
        estrudi_xz("fac_cornice_falda", [(s * xa, za), (s * xb, zb), (s * xb, zb - 0.22), (s * xa, za - 0.22)], YF - 0.4, YF + 0.22, PF)
    # timpanetto: archetti contigui a gradini sotto le due falde; sono intonacati come il muro (dalla foto)
    fila_archetti(f"fac_arch_t{s}", [s * (X_COLMO + j * 0.56) for j in range(-4, 5)],
                  lambda x, s=s: quota_ala(s, x) - 0.2 - 0.3 - 0.32, lambda x, s=s: quota_ala(s, x) - 0.15, 0.32, YF + 0.18, 0.18,
                  INT_FAC, gamba=0.32, trilobi=lambda k: k % 2 == 0, sp=0.08)
    # tratto piano esterno: quattro archi su mensole, più in basso della cornice, con la fascia liscia sopra
    fila_archetti(f"fac_arch_a{s}", [s * (X_PIANO + 0.42 + k * 0.6) for k in range(4)],
                  lambda x, zj=zj: zj - 1.5, lambda x, zj=zj: zj - 0.18, 0.34, YF + 0.18, 0.18, INT_FAC,
                  gamba=0.0, trilobi=lambda k: k % 2 == 1, sp=0.08)
# timpano centrale (cornice 18.55 -> 14.0 su 5.55 m): 9 + 9 archetti contigui a gradini, coppia trilobata al colmo
XS_C = sorted(s * (0.29 + k * 0.58) for s in (-1, 1) for k in range(9))
fila_archetti("fac_arch_c", XS_C, lambda x: 18.55 - 0.26 - 0.82 * abs(x) - 0.6 - 0.335,
              lambda x: 18.55 - 0.26 - 0.82 * abs(x) + 0.03, 0.335, Y_ALTO + 0.2, 0.2, CONCI_M,
              gamba=0.45, trilobi=lambda k: int(abs(k - 8.5) - 0.5) % 2 == 0)
box("croce", (0, YF - T / 2, 18.3), (0.2, 0.2, 1.5), S)
box("croce_braccio", (0, YF - T / 2, 19.2), (0.8, 0.2, 0.2), S)

# --- ROSONE tondo a 12 petali (centro a 10.07 m; il piede finisce dietro il muro basso)
ZR = 10.07
VETRO_F = materiale("vetro_facciata", srgb(78, 88, 102), 0.18)   # da fuori il vetro è grigio, non luminoso
YR = Y_ALTO
anello_3d("fac_rosone_vetro", (0, YR + 0.01, ZR), 0.001, 1.52, 0.02, VETRO_F, lati=36)
ghiera("fac_rosone_telaio", 0, ZR, 1.46, 1.6, YR + 0.14, 0.14, PF, 0, 2 * math.pi, lati=40)
ghiera("fac_rosone_fascia1", 0, ZR, 1.6, 1.84, YR + 0.19, 0.19, FREGIO, 0, 2 * math.pi, lati=40)
ghiera("fac_rosone_fascia2", 0, ZR, 1.84, 2.08, YR + 0.24, 0.24, FREGIO2, 0, 2 * math.pi, lati=40)
ghiera("fac_rosone_cappa", 0, ZR, 2.2, 2.42, YR + 0.36, 0.3, FREGIO, math.radians(15), math.radians(165), lati=24)
for s in (-1, 1):
    box("fac_rosone_mensola", (s * 2.31, YR + 0.2, ZR + 0.42), (0.34, 0.38, 0.3), PF)
anello_3d("fac_rosone_mozzo", (0, YR + 0.1, ZR), 0.19, 0.31, 0.2, PF, lati=20)
for i in range(12):
    a = math.radians(i * 30)
    c, sn = math.cos(a), math.sin(a)
    q = (-sn * 0.055, c * 0.055)
    p0, p1 = (0.3 * c, ZR + 0.3 * sn), (1.47 * c, ZR + 1.47 * sn)
    estrudi_xz("fac_rosone_raggio", [(p0[0] + q[0], p0[1] + q[1]), (p1[0] + q[0], p1[1] + q[1]),
                                     (p1[0] - q[0], p1[1] - q[1]), (p0[0] - q[0], p0[1] - q[1])], YR + 0.01, YR + 0.17, PF)
    b = a + math.radians(15)                       # petalo fra due raggi, punta tonda
    anello_3d("fac_rosone_petalo", (1.17 * math.cos(b), YR + 0.09, ZR + 1.17 * math.sin(b)), 0.22, 0.3, 0.16, PF,
              lati=8, ang0=b - math.pi / 2, ang1=b + math.pi / 2)

# --- portale maggiore: 4 fasce scolpite strombate, lunetta, architrave con Cristo e 12 apostoli
Z_IMP = 5.2
portale("fac_portale", 0, Z_IMP, [(1.3, 1.62, 0.1, FREGIO), (1.62, 1.95, 0.2, FREGIO2), (1.95, 2.3, 0.3, FREGIO),
                                  (2.3, 2.67, 0.4, FREGIO2)], YF, PORTA_W, PORTA_H, INT_FAC)
box("fac_fregio_apostoli", (0, YF + 0.06, PORTA_H + 0.2), (2.68, 0.2, 0.68), PF)
for i in range(13):
    x = (i - 6) * 0.2
    alto = 0.62 if i == 6 else 0.5
    box("fac_apostolo", (x, YF + 0.2, PORTA_H + 0.24), (0.15 if i != 6 else 0.22, 0.1, alto - 0.1), PF)
    sfera("fac_apostolo_testa", (x, YF + 0.21, PORTA_H + 0.18 + alto), 0.055 if i != 6 else 0.075, PF, anelli=4, segmenti=6)
box("fac_lunetta_cornice", (0, YF + 0.03, PORTA_H + 0.88), (2.8, 0.12, 0.1), PF)

# --- protiro: cornice a timpano su capitelli, colonne su leoni stilofori, grifi sui capitelli
ARCO_P = [(2.95 * math.cos(math.radians(a)), Z_IMP + 0.18 + 2.95 * math.sin(math.radians(a))) for a in range(0, 181, 12)]
cornice_protiro = [(3.3, Z_IMP + 0.18), (3.3, 7.18), (0.0, 9.13), (-3.3, 7.18), (-3.3, Z_IMP + 0.18)] + ARCO_P[::-1]
estrudi_xz("fac_protiro", cornice_protiro, YF, YF + 0.6, PF)
for s in (-1, 1):
    estrudi_xz("fac_protiro_falda", [(0.0, 9.3), (s * 3.55, 7.2), (s * 3.55, 6.98), (0.0, 9.06)], YF, YF + 0.75, PF)
    for k in range(1, 9):
        x = k * 0.37
        sfera("fac_protiro_bugna", (s * x, YF + 0.66, 9.13 - x * 1.95 / 3.3 - 0.1), 0.07, PF, anelli=4, segmenti=6)
    leone_stiloforo_3d(f"fac_leone_{s}", (s * 2.88, YF + 0.95, 0), PF, scala=1.0)
    box("fac_leone_base", (s * 2.88, YF + 0.95, 0.64), (0.5, 0.5, 0.31), PF)
    cilindro("fac_colonna_protiro", (s * 2.88, YF + 0.95, 0.95), 0.18, 3.75, PF, lati=14)
    box("fac_capitello", (s * 2.88, YF + 0.95, 4.7), (0.48, 0.48, 0.5), PF)
    box("fac_abaco", (s * 2.88, YF + 0.9, 5.2), (0.7, 0.9, 0.18), PF)
    # grifo accucciato sull'abaco, davanti alla cornice
    box("fac_grifo_corpo", (s * 2.88, YF + 1.0, 5.38), (0.3, 0.5, 0.36), PF)
    sfera("fac_grifo_petto", (s * 2.88, YF + 1.18, 5.78), 0.17, PF, anelli=5, segmenti=8)
    sfera("fac_grifo_testa", (s * 2.88, YF + 1.25, 6.02), 0.11, PF, anelli=4, segmenti=8)
    for d in (-1, 1):
        box("fac_grifo_ala", (s * 2.88 + d * 0.16, YF + 0.95, 5.55), (0.05, 0.4, 0.45), PF)
    # nicchie cieche ai lati del protiro
    for d in (3.13, 3.72):
        box("fac_nicchia_lesena", (s * d, YF + 0.03, 0.15), (0.1, 0.06, 4.0), PF)
    ghiera(f"fac_nicchia_arco{s}", s * 3.425, 4.15, 0.25, 0.35, YF + 0.06, 0.06, PF, lati=8)

# --- portali laterali (centro 6.85 m): 2 fasce scolpite, architrave con iscrizione, lunetta; porte chiuse
for s in (-1, 1):
    cx = s * 6.85
    portale(f"fac_portale_lat{s}", cx, 3.89, [(0.79, 1.07, 0.12, FREGIO2), (1.07, 1.35, 0.22, FREGIO)], YF, 1.55, 2.95, INT_FAC)
    box("fac_porta_lat", (cx, YF + 0.02, 0), (1.55, 0.06, 2.95), LEGNO_SCURO)
    for r in range(3):
        for c in (-1, 1):
            box("fac_porta_lat_cassetto", (cx + c * 0.38, YF + 0.05, 0.3 + r * 0.88), (0.6, 0.04, 0.7), LEGNO_P)
    box("fac_soglia_lat", (cx, YF + 0.35, 0), (3.0, 0.7, 0.12), S)

FORO = materiale("foro_scuro", srgb(28, 26, 30))
# --- oculi: rosetta traforata sopra il portale di sinistra, vetro semplice a destra, finestre tonde sulle ali
for cx, cz, r_v, r_c, traforo in ((6.75, 6.15, 0.46, 0.72, True), (-6.75, 6.0, 0.42, 0.62, False),
                                  (10.6, 6.3, 0.85, 1.08, False), (-10.5, 6.1, 0.5, 0.75, False)):
    # l'oculo dell'ala sinistra è il più grande e ha la grata a maglie (dalla foto intera della facciata)
    ghiera(f"fac_oculo{cx}", cx, cz, r_v, r_c, YF + 0.16, 0.16, FREGIO2, 0, 2 * math.pi, lati=24)
    if traforo:
        anello_3d("fac_oculo_disco", (cx, YF + 0.05, cz), 0.001, r_v, 0.06, PF, lati=20)
        for i in range(9):
            rr, aa = (0.0, 0.0) if i == 8 else (0.27, i * math.pi / 4)
            anello_3d("fac_oculo_foro", (cx + rr * math.cos(aa), YF + 0.081, cz + rr * math.sin(aa)), 0.001, 0.075, 0.01, FORO, lati=10)
    else:
        anello_3d("fac_oculo_vetro", (cx, YF + 0.01, cz), 0.001, r_v, 0.02, VETRO_F, lati=20)
        for off in ((-0.5, -0.25, 0.0, 0.25, 0.5) if r_v > 0.8 else (0.0,)):
            m = math.sqrt(max(r_v ** 2 - off ** 2, 0.0))
            estrudi_xz("fac_oculo_grata", [(cx + off - 0.02, cz - m), (cx + off + 0.02, cz - m), (cx + off + 0.02, cz + m),
                                           (cx + off - 0.02, cz + m)], YF + 0.01, YF + 0.05, FERRO_B)
            estrudi_xz("fac_oculo_grata", [(cx - m, cz + off - 0.02), (cx + m, cz + off - 0.02), (cx + m, cz + off + 0.02),
                                           (cx - m, cz + off + 0.02)], YF + 0.01, YF + 0.05, FERRO_B)


# Controfacciata affrescata interna (il taglio della porta è alto PORTA_H dopo l'abbassamento)
fod_contro = box("fodera_controfacciata", (0, Y_INT_F - 0.03, 0), (2 * XC - 0.1, 0.06, HC), CONTROFAC)
sottrai(fod_contro, box("taglio_porta_int", (0, Y_INT_F - 0.03, -0.1), (PORTA_W, 0.6, PORTA_H / SCALA_Z + 0.1), O))
uv_planare_y(fod_contro, -(XC - 0.05), XC - 0.05, 0.0, HC, v0=0.0, v1=1.0, inverti_u=False)

# Sagrato a gradini davanti alla porta maggiore + stipiti e architrave del passaggio
for g in range(3):
    box(f"sagrato_{g}", (0, YF + 0.60 + g * 0.42, 0.0), (9.0 + g * 0.7, 0.48, 0.15 * (3 - g) / 2.2), S)
box("sagrato_soglia", (0, YF + 0.17, 0.0), (PORTA_W + 0.4, 0.4, 0.2), S)   # chiude il buco fra muro e primo gradino
for sx in (-1, 1):
    box("stipite_portale", (sx * (PORTA_W / 2 + 0.08), YF - T / 2, 0), (0.18, T - 0.1, PORTA_H), S)
box("architrave_passaggio", (0, YF - T / 2, PORTA_H), (PORTA_W + 0.36, T - 0.1, 0.20), S)

# Portoni lignei a cassettoni aperti verso l'interno
for sx in (-1, 1):
    aw, ah = PORTA_W / 2 - 0.04, PORTA_H - 0.15
    ante = [box(f"anta_porta_{sx}", (0, 0, 0), (aw, 0.12, ah), LEGNO_SCURO)]
    for r in range(3):
        for c in range(2):
            ante.append(box(f"cassetto_{sx}_{r}_{c}", (-aw / 4 + c * aw / 2, 0.0, 0.4 + r * 1.15), (aw * 0.38, 0.16, 0.85), LEGNO_P))
    piv = Vector((sx * (PORTA_W / 2 - 0.06), Y_INT_F - 0.08, 0.02))
    m_anta = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-102 * sx), 4, "Z") @ Matrix.Translation((-sx * aw / 2, 0, 0))
    for ob in ante:
        ob.data.transform(m_anta)

# Fodere interne affrescate delle ali della facciata
for sx in (-1, 1):
    f_ai = box(f"fodera_ala_i{sx}", (sx * (XC + XI) / 2, Y_INT_F - 0.03, 0), (XI - XC - 0.9, 0.06, HI - 0.25), NAVATELLA)
    uv_planare_y(f_ai, sx * (XC + 0.45), sx * (XI - 0.45), 0.0, HI - 0.25)
    f_ae = box(f"fodera_ala_e{sx}", (sx * (XI + XO - T) / 2, Y_INT_F - 0.03, 0), (XO - XI - T - 0.6, 0.06, HO - 0.25), NAVATELLA)
    uv_planare_y(f_ae, sx * (XI + 0.4), sx * (XO - T - 0.2), 0.0, HO - 0.25)


# ---------------------------------------------------------------- muro di fondo + ARCO TRIONFALE AFFRESCATO
# Larghezza 6.0 m: combacia al centimetro con il lato anteriore aperto dell'ottagono (R_OTT=7.8 -> lato 5.97 m)!
fondo_c = box("muro_fondo_centrale", (0, YB + T / 2, 0), (2 * (XC + 0.6), T, HC + 0.4), P)
fod_b_c = box("fodera_fondo_centrale", (0, Y_INT_B + 0.03, 0), (2 * XC - 0.1, 0.06, HC), ARCO_TRIONF)
for o in (fondo_c, fod_b_c):
    tag = arco_campata("taglio_trionfale", 6.0, 8.2, 4.8, T + 2.0, O)
    tag.data.transform(Matrix.Translation((0, YB + T / 2, -0.1)))
    sottrai(o, tag)
uv_planare_y(fod_b_c, -(XC - 0.05), XC - 0.05, 0.0, HC, inverti_u=True)

# Sottarco dipinto e ghiera dell'arco trionfale
gh_tr = ghiera_ogivale_3d("ghiera_trionfale", 0.0, 0.0, 6.0, 8.2, 4.8, 0.28, 0.38, PF)
ruota_z(gh_tr, 90)
gh_tr.data.transform(Matrix.Translation((0, Y_INT_B + 0.12, 0)))
sot_tr = sottarco_dipinto_x("sottarco_trionfale", 0.0, 0.0, 6.0, 8.2, 4.8, T + 0.06, SOTTARCO)
ruota_z(sot_tr, 90)
sot_tr.data.transform(Matrix.Translation((0, YB + T / 2, 0)))

# Timpano posteriore della navata centrale
bm = bmesh.new()
tri_b = [(-XC - 0.6, HC + 0.3), (XC + 0.6, HC + 0.3), (0, HC + 5.4)]
f = bm.faces.new([bm.verts.new((x, YB, z)) for x, z in tri_b])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, T, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
_mesh_da_bmesh("timpano_fondo", bm, P)

for sx in (-1, 1):
    w_bi = (XI + 0.2) - (XC + 0.6)
    box(f"muro_fondo_i{sx}", (sx * ((XC + 0.6) + w_bi / 2), YB + T / 2, 0), (w_bi, T, HI), P)
    f_bi = box(f"fodera_fondo_i{sx}", (sx * (XC + XI) / 2, Y_INT_B + 0.03, 0), (XI - XC - 0.9, 0.06, HI - 0.25), NAVATELLA)
    uv_planare_y(f_bi, sx * (XC + 0.45), sx * (XI - 0.45), 0.0, HI - 0.25)
    w_be = (XO - T + 0.04) - (XI + 0.2)
    box(f"muro_fondo_e{sx}", (sx * ((XI + 0.2) + w_be / 2), YB + T / 2, 0), (w_be, T, HO), P)
    f_be = box(f"fodera_fondo_e{sx}", (sx * (XI + XO - T) / 2, Y_INT_B + 0.03, 0), (XO - XI - T - 0.6, 0.06, HO - 0.25), NAVATELLA)
    uv_planare_y(f_be, sx * (XI + 0.4), sx * (XO - T - 0.2), 0.0, HO - 0.25)

# ---------------------------------------------------------------- CAMPANILE A VELA (con 2 campane in bronzo!)
CV_X, CV_Y, CV_Z = XC + 0.35, YB + 2.2, HC + 0.3
cv = box("campanile_vela", (CV_X, CV_Y, CV_Z), (0.75, 4.2, 4.8), P)
for dy in (-0.95, 0.95):
    fornice = arco_a_tutto_sesto("taglio_camp", (0, 0, 0), 1.25, 1.55, 1.6, O, lati=12)
    ruota_z(fornice, 90)
    fornice.data.transform(Matrix.Translation((CV_X, CV_Y + dy, CV_Z + 1.0)))
    sottrai(cv, fornice)
    # Campana in bronzo sospesa nel fornice
    cilindro(f"campana_{dy}", (CV_X, CV_Y + dy, CV_Z + 1.45), 0.38, 0.72, BRONZO, lati=12, raggio_alto=0.18)
    box(f"giogo_{dy}", (CV_X, CV_Y + dy, CV_Z + 2.18), (0.35, 1.15, 0.14), LEGNO_SCURO)
# Frontoncino del campanile a vela + croce
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((CV_X - 0.42, CV_Y + yy, CV_Z + zz)) for yy, zz in ((-2.25, 4.8), (2.25, 4.8), (0.0, 6.2))])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0.84, 0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
_mesh_da_bmesh("campanile_timpano", bm, S)
box("campanile_croce_v", (CV_X, CV_Y, CV_Z + 6.2), (0.12, 0.12, 1.15), S)
box("campanile_croce_h", (CV_X, CV_Y, CV_Z + 6.85), (0.12, 0.65, 0.12), S)

# ---------------------------------------------------------------- pareti della navata centrale (3 campate + sottarchi dipinti!)
ARCH_W, ARCH_IMP, ARCH_FRECCIA = 7.4, 4.2, 3.2

for sx in (-1, 1):
    # Muro strutturale delle arcate centrali (rivestito sul lato navatella con affreschi coerenti!)
    muro_c = box(f"arcata_c{sx}", (sx * XC, 0, 0), (1.0, L_INT, HI), NAVATELLA)
    for y in BAYS:
        c = arco_campata("taglio_arco_c", ARCH_W, ARCH_IMP, ARCH_FRECCIA, 2.2, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((sx * XC, y, -0.1)))
        sottrai(muro_c, c)
        # Ghiera 3D in pietra scolpita + SOTTARCO DIPINTO a clipei su ogni arcata!
        ghiera_ogivale_3d(f"ghiera_c_{sx}", sx * (XC - 0.56), y, ARCH_W, ARCH_IMP, ARCH_FRECCIA, 0.22, 0.32, PF)
        sottarco_dipinto_x(f"sottarco_c_{sx}", sx * XC, y, ARCH_W, ARCH_IMP, ARCH_FRECCIA, 1.04, SOTTARCO)
    uv_planare_x(muro_c, Y_INT_B, Y_INT_F, 0.0, HI, inverti_u=(sx == -1), rep_u=3.0)

    # Cleristorio esterno con monofore gotiche 3D, lesene e cornicione
    box(f"cleristorio{sx}", (sx * (XC + 0.15), 0, HI), (0.7, L_INT, HC - HI + 0.3), P)
    box(f"cornice_alta_cler{sx}", (sx * (XC + 0.58), 0, HC - 0.05), (0.48, L_INT + 0.4, 0.28), S)
    for y in BAYS:
        finestra_gotica(f"fin_cler_{sx}", (sx * (XC + 0.52), y, HI + 1.4), 1.10, 3.6, rot_z=math.radians(-90 * sx), prof=0.28)
    for y in PIERS_Y:
        box(f"lesena_cler{sx}", (sx * (XC + 0.56), y, HI), (0.34, 0.72, HC - HI + 0.1), S)

    # Fodere interne affrescate per ciascuna delle 3 campate (Apocalisse, Genesi, Nuovo Testamento)
    for idx, (y0, y1) in enumerate(BAYS_Y):
        mat_p = C_PARETI[idx][0] if sx == 1 else C_PARETI[idx][1]
        yc = (y0 + y1) / 2
        fod = box(f"affresco_c{idx + 1}_{'s' if sx == 1 else 'd'}", (sx * (XC - 0.52), yc, 0.0), (0.06, BAY_LEN - 0.02, HC), mat_p)
        c = arco_campata("taglio_fod", ARCH_W, ARCH_IMP, ARCH_FRECCIA, 0.8, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((sx * (XC - 0.52), yc, -0.1)))
        sottrai(fod, c)
        uv_planare_x(fod, y0, y1, 0.0, HC, inverti_u=(sx == 1))

    # Pilastri polistili affrescati fra le campate (con semicolonne addossate, plinti e capitelli!)
    for y in PIERS_Y:
        pil = box(f"pilastro_int{sx}", (sx * (XC - 0.56), y, 0.55), (0.60, 1.18, 13.65), PILASTRO)
        uv_planare_x(pil, y - 0.6, y + 0.6, 0.55, 14.2)
        # Semicolonna gotica addossata verso la navata centrale (porta i costoloni della crociera!)
        cilindro(f"semicolonna_{sx}", (sx * (XC - 0.86), y, 0.55), 0.18, 13.25, PF, lati=12)
        box("plinto_pilastro", (sx * (XC - 0.14), y, 0), (1.82, 1.88, 0.28), PF)
        box("base_pilastro", (sx * (XC - 0.14), y, 0.28), (1.60, 1.66, 0.28), PF)
        box("capitello_imposta", (sx * XC, y, ARCH_IMP - 0.35), (1.42, 1.62, 0.38), PF)
        box("capitello_volta_a", (sx * (XC - 0.56), y, 13.75), (1.05, 1.48, 0.26), PF)
        box("capitello_volta_b", (sx * (XC - 0.56), y, 14.01), (1.22, 1.64, 0.22), PF)

    # Arcata fra navatella interna ed esterna (con sottarchi dipinti e affreschi coerenti!)
    muro_e = box(f"arcata_e{sx}", (sx * XI, 0, 0), (0.9, L_INT, HO), NAVATELLA)
    for y in BAYS:
        c = arco_campata("taglio_arco_e", 7.6, 3.6, 2.2, 2.2, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((sx * XI, y, -0.1)))
        sottrai(muro_e, c)
        sottarco_dipinto_x(f"sottarco_e_{sx}", sx * XI, y, 7.6, 3.6, 2.2, 0.94, SOTTARCO)
    uv_planare_x(muro_e, Y_INT_B, Y_INT_F, 0.0, HO, inverti_u=(sx == 1), rep_u=3.0)
    for y in PIERS_Y:
        box("base_pilastro_e", (sx * XI, y, 0), (1.28, 1.48, 0.48), PF)
        box("capitello_e", (sx * XI, y, 3.3), (1.28, 1.48, 0.36), PF)

    # Muro sopra l'arcata esterna (affrescato dentro!)
    box(f"muro_sopra_arcata{sx}", (sx * (XI + 0.15), 0, HO), (0.65, L_INT, HI - HO), P)
    f_sa = box(f"fodera_sopra_arcata{sx}", (sx * (XI - 0.22), 0, HO), (0.06, L_INT, HI - HO - 0.25), NAVATELLA)
    uv_planare_x(f_sa, Y_INT_B, Y_INT_F, HO, HI - 0.25, rep_u=3.0)

# ---------------------------------------------------------------- volte a crociera 3D (navata centrale + navatelle!) + tetto cavo
Z_IMP_V, Z_LUN_V, Z_CHI_V = 14.2, HC, 18.6

for idx, (y0, y1) in enumerate(BAYS_Y):
    volta_crociera_campata(f"volta_c{idx + 1}", -(XC - 0.48), XC - 0.48, y0, y1, Z_IMP_V, Z_LUN_V, Z_CHI_V, C_VOLTE[idx], suddiv=10)
    # Lampadario in ferro battuto sospeso dalla chiave di volta di ciascuna campata!
    lampadario_gotico(f"lampadario_c{idx + 1}", (0.0, (y0 + y1) / 2, Z_CHI_V - 0.35), 8.2, raggio=1.25)

for y in PIERS_Y:
    arcone_trasversale("arcone_navata", y, -(XC - 0.48), XC - 0.48, Z_IMP_V, Z_LUN_V, PF)

# Volte a crociera stellate anche nelle navatelle interne (con arconi trasversali!) + soffitti navatelle esterne
for sx in (-1, 1):
    x_in, x_out = (XC + 0.48, XI - 0.44) if sx == 1 else (-(XI - 0.44), -(XC + 0.48))
    for idx, (y0, y1) in enumerate(BAYS_Y):
        volta_crociera_campata(f"volta_i_{sx}_{idx}", x_in, x_out, y0, y1, HI - 1.35, HI - 0.45, HI - 0.15, VOLTA_PRESB, suddiv=6, con_costoloni=False)
    for y in PIERS_Y:
        arcone_trasversale(f"arcone_i_{sx}", y, x_in, x_out, HI - 1.35, HI - 0.45, PF, spessore=0.35, prof=0.25, lati=8)
    uv_cubo(box(f"soffitto_e{sx}", (sx * (XI + XO - T) / 2, 0, HO - 0.25), (XO - XI - T - 0.4, L_INT, 0.25), VOLTA_PRESB), 6.0)
    falda(f"tetto_i{sx}", [(sx * (XC + 0.2), HI), (sx * (XI + 0.65), HI - 0.22), (sx * (XC + 0.2), HI + 1.95)], YB, YF - T, TETTO)
    falda(f"tetto_e{sx}", [(sx * (XI + 0.2), HO), (sx * (XO + 0.55), HO - 0.22), (sx * (XI + 0.2), HO + 1.65)], YB, YF - T, TETTO)

falda_cava("tetto_centrale", -XC - 1.25, XC + 1.25, HC - 0.6, HC + 5.0, YB - 0.15, YF - T + 0.15, TETTO, spessore=0.35)   # sotto gli spioventi della facciata

# ---------------------------------------------------------------- ARREDI LITURGICI DELLA NAVATA
# 1) PANCHE ORIENTATE CORRETTAMENTE VERSO L'ALTARE (-Y)!
#    Schienale verso +Y (alle spalle di chi guarda l'altare -Y), inginocchiatoio dietro per la fila seguente!
for row in range(8):
    y = 11.8 - row * 3.05
    for sx in (-1, 1):
        cx = sx * 2.18
        # Seduta
        box("panca_seduta", (cx, y, 0.44), (3.05, 0.44, 0.07), LEGNO_P)
        # Schienale sul lato +Y (verso l'ingresso -> sedendosi si guarda l'altare verso -Y!)
        sch = box("panca_schienale", (0, 0, 0), (3.05, 0.06, 0.54), LEGNO_P)
        sch.data.transform(Matrix.Translation((cx, y + 0.22, 0.46)) @ Matrix.Rotation(math.radians(-7), 4, "X"))
        box("panca_cimasa", (cx, y + 0.26, 0.98), (3.14, 0.11, 0.06), LEGNO_SCURO)
        # Mensola porta-messale sul retro dello schienale (+Y) e inginocchiatoio per la fila dietro
        box("panca_leggio", (cx, y + 0.34, 0.78), (2.96, 0.14, 0.04), LEGNO_P)
        box("panca_inginocchiatoio", (cx, y + 0.52, 0.14), (2.92, 0.18, 0.05), LEGNO_SCURO)
        # Fianchi scolpiti + montante centrale
        for dx in (-1.48, 0.0, 1.48):
            box("panca_fianco", (cx + dx, y + 0.08, 0.0), (0.09, 0.62, 0.98 if dx != 0 else 0.44), LEGNO_SCURO)

# 2) Due acquasantiere scolpite in marmo ai lati del portale d'ingresso
for sx in (-1, 1):
    acquasantiera_3d(f"acquasantiera_{sx}", (sx * 2.85, Y_INT_F - 1.55, 0.0))

# 3) Pulpito / Ambone scolpito in pietra leccese addossato al pilastro sinistro (+X)
PX, PY = XC - 1.25, PIERS_Y[0] - 0.95
cilindro("pulpito_colonna", (PX, PY, 0.0), 0.36, 1.85, MARMO, lati=12, raggio_alto=0.52)
cilindro("pulpito_cassa", (PX, PY, 1.85), 0.92, 1.15, PF, lati=8)
cilindro("pulpito_cornice", (PX, PY, 2.98), 1.00, 0.14, MARMO, lati=8)
box("pulpito_leggio", (PX - 0.78, PY - 0.35, 3.12), (0.45, 0.35, 0.22), LEGNO_SCURO)
for st in range(6):
    box(f"pulpito_scala_{st}", (PX + 0.25, PY + 0.95 + st * 0.26, 0.0), (0.72, 0.28, 0.30 * (6 - st)), PF)

# 4) Balaustra presbiteriale in marmo (separa la navata dal presbiterio con varco centrale aperto!)
BY_BAL = Y_INT_B + 1.15
for sx in (-1, 1):
    x_mid = sx * 2.60
    box(f"bal_zoccolo_{sx}", (x_mid, BY_BAL, 0.0), (2.75, 0.34, 0.18), MARMO)
    box(f"bal_corrimano_{sx}", (x_mid, BY_BAL, 0.86), (2.82, 0.38, 0.12), MARMO_ROSSO)
    for k in range(6):
        bx = sx * (1.42 + k * 0.46)
        cilindro(f"balaustro_{sx}_{k}", (bx, BY_BAL, 0.18), 0.08, 0.68, MARMO, lati=8, raggio_alto=0.06)
    box(f"bal_pilastrino_{sx}", (sx * 1.24, BY_BAL, 0.0), (0.34, 0.40, 1.04), MARMO)

# ---------------------------------------------------------------- presbiterio ottagonale (Storie di Santa Caterina)
# Lato anteriore aperto allineato ESATTAMENTE a y = YB + T/2 (zero spigoli dentro l'arco trionfale!)
R_OTT = 7.8
PC = (0, YB + T / 2 - R_OTT * math.cos(math.radians(22.5)))
H_P = 16.0
for k in range(8):
    a0 = math.radians(22.5 + k * 45)
    a1 = math.radians(22.5 + (k + 1) * 45)
    x0, y0 = PC[0] + math.cos(a0) * R_OTT, PC[1] + math.sin(a0) * R_OTT
    x1, y1 = PC[0] + math.cos(a1) * R_OTT, PC[1] + math.sin(a1) * R_OTT
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    ang = math.atan2(y1 - y0, x1 - x0)
    lato = math.hypot(x1 - x0, y1 - y0)
    if mid[1] > PC[1] + R_OTT * 0.8:
        continue
    box(f"ottagono{k}", (mid[0], mid[1], 0), (lato + 0.65, T, H_P), P, rot_z=ang)
    box(f"lesena_ott{k}", (x0, y0, 0), (0.65, 0.65, H_P), S, rot_z=a0)
    nx, ny = -math.cos((a0 + a1) / 2), -math.sin((a0 + a1) / 2)
    box(f"cornice_ott{k}", (mid[0] - nx * 0.75, mid[1] - ny * 0.75, H_P - 0.35), (lato + 1.0, 0.45, 0.32), S, rot_z=ang)
    # Fodera interna affrescata planare (Storie di Santa Caterina senza lacune!)
    off = T / 2 + 0.04
    p00 = (x0 + nx * off, y0 + ny * off, 0.0)
    p10 = (x1 + nx * off, y1 + ny * off, 0.0)
    p11 = (x1 + nx * off, y1 + ny * off, H_P)
    p01 = (x0 + nx * off, y0 + ny * off, H_P)
    if k in (3, 4, 5, 6, 7):                           # il coro in fondo è di pietra chiara, senza affreschi (dalle foto)
        pannello_quad(f"fodera_ott{k}", p10, p00, p01, p11, PF, uv_rect=(0.0, 0.0, lato / 3.0, H_P / 3.0))
    else:
        pannello_quad(f"fodera_ott{k}", p10, p00, p01, p11, PRESB_S if mid[0] >= 0 else PRESB_D)
    # Coro ligneo intagliato lungo i 5 lati di fondo del presbiterio!
    if k in (3, 4, 5, 6, 7):
        cx_c, cy_c = mid[0] + nx * (T / 2 + 0.48), mid[1] + ny * (T / 2 + 0.48)
        box(f"coro_base_{k}", (cx_c, cy_c, 0.0), (lato - 0.55, 0.65, 0.48), LEGNO_SCURO, rot_z=ang)
        cx_s, cy_s = mid[0] + nx * (T / 2 + 0.22), mid[1] + ny * (T / 2 + 0.22)
        box(f"coro_spalliera_{k}", (cx_s, cy_s, 0.48), (lato - 0.50, 0.16, 1.85), LEGNO_P, rot_z=ang)
        box(f"coro_cimasa_{k}", (cx_c, cy_c, 2.33), (lato - 0.45, 0.52, 0.14), LEGNO_SCURO, rot_z=ang)
    if k in (4, 5, 6):
        ang_est = (a0 + a1) / 2 - math.pi / 2
        fx_e, fy_e = mid[0] - nx * (T / 2 + 0.02), mid[1] - ny * (T / 2 + 0.02)
        finestra_gotica(f"fin_ott_est_{k}", (fx_e, fy_e, 6.8), 1.05, 4.1, rot_z=ang_est, prof=0.30)
        fx_i, fy_i = mid[0] + nx * (T / 2 + 0.06), mid[1] + ny * (T / 2 + 0.06)
        finestra_gotica(f"fin_ott_int_{k}", (fx_i, fy_i, 6.8), 1.05, 4.1, rot_z=ang_est + math.pi, prof=0.22)

# Volta stellata ottagonale + lampadario presbiteriale + copertura e pavimento ottagonali
vp = cilindro("volta_presbiterio", (PC[0], PC[1], H_P - 0.05), R_OTT - 0.5, 4.8, VOLTA_PRESB, lati=8, raggio_alto=0.01)
ruota_z(vp, 22.5, (PC[0], PC[1], 0))
bm = bmesh.new()
bm.from_mesh(vp.data)
uv_l = bm.loops.layers.uv.verify()
for f in bm.faces:
    for loop in f.loops:
        co = loop.vert.co
        loop[uv_l].uv = (0.5 + (co.x - PC[0]) / (2 * R_OTT), 0.5 + (co.y - PC[1]) / (2 * R_OTT))
bm.to_mesh(vp.data)
bm.free()
capovolgi(vp)
lampadario_gotico("lampadario_presbiterio", (PC[0], PC[1], H_P + 4.2), 8.8, raggio=1.55)

tp = cilindro("tetto_presbiterio", (PC[0], PC[1], H_P), R_OTT + 0.95, 5.5, TETTO, lati=8, raggio_alto=0.01)
ruota_z(tp, 22.5, (PC[0], PC[1], 0))
pav_p = cilindro("pavimento_presbiterio", (PC[0], PC[1], -0.13), R_OTT - 0.05, 0.13 + ALZO_PAV / SCALA_Z, PAV, lati=8)
ruota_z(pav_p, 22.5, (PC[0], PC[1], 0))
uv_cubo(pav_p, 2.0)

# Altare maggiore scolpito + POLITTICO GOTICO DORATO a 3 cuspidi + 6 candelabri + croce
box("gradini_altare", (PC[0], PC[1] - 0.4, 0.0), (5.4, 3.3, 0.22), MARMO)
box("gradino_altare2", (PC[0], PC[1] - 0.55, 0.22), (4.6, 2.6, 0.20), MARMO)
box("gradino_altare3", (PC[0], PC[1] - 0.70, 0.42), (3.8, 1.9, 0.18), MARMO)
box("altare", (PC[0], PC[1] - 0.80, 0.60), (3.15, 1.25, 1.05), MARMO)
box("altare_paliotto", (PC[0], PC[1] - 0.16, 0.74), (2.55, 0.06, 0.76), MARMO_ROSSO)
box("mensa_altare", (PC[0], PC[1] - 0.80, 1.65), (3.42, 1.45, 0.14), MARMO)
# Tabernacolo dorato + Crocifisso
box("tabernacolo", (PC[0], PC[1] - 1.05, 1.79), (0.62, 0.46, 0.72), ORO)
piramide("tabernacolo_cima", (PC[0], PC[1] - 1.05, 2.51), 0.34, 0.36, ORO, lati=4)
box("croce_altare_v", (PC[0], PC[1] - 1.05, 2.85), (0.06, 0.06, 0.75), ORO)
box("croce_altare_h", (PC[0], PC[1] - 1.05, 3.38), (0.42, 0.06, 0.06), ORO)
# 6 candelabri accesi sull'altare maggiore
for dx in (-1.45, -1.10, -0.75, 0.75, 1.10, 1.45):
    cilindro("candelabro", (PC[0] + dx, PC[1] - 0.60, 1.79), 0.045, 0.55, ORO, lati=8)
    cilindro("candela_alt", (PC[0] + dx, PC[1] - 0.60, 2.34), 0.028, 0.22, CERA, lati=6)
    sfera("fiamma", (PC[0] + dx, PC[1] - 0.60, 2.60), 0.06, MAT_FIAMMA, anelli=5, segmenti=8)

# Sepolcri a baldacchino degli Orsini del Balzo: Raimondello sul fianco, Giovanni Antonio al centro in fondo al
# coro, dietro l'altare, più alto e su colonne (come si vede dalla navata). Forme semplificate.
def sepolcro(nome_t, SX, SY, lungo_x, k=1.0):
    def dim(a, b, c):
        return (b, a, c) if lungo_x else (a, b, c)

    def pos(da, db):
        return (SX + db, SY + da) if lungo_x else (SX + da, SY + db)
    box(f"basamento_{nome_t}", (SX, SY, 0), dim(1.55, 3.1, 0.95 * k), MARMO)
    for db in (-1.22, 1.22):
        for da in (-0.52, 0.52):
            colonna(f"col_{nome_t}", (*pos(da, db), 0.95 * k), 0.12, 2.65 * k, MARMO, capitello=True)
    box(f"sarcofago_{nome_t}", (SX, SY, 0.95 * k + 0.9 * k), dim(1.28, 2.65, 0.88), MARMO)
    box(f"gisant_{nome_t}", (SX, SY, 0.95 * k + 0.9 * k + 0.88), dim(0.56, 1.95, 0.34), MARMO)
    sfera(f"gisant_testa_{nome_t}", (*pos(0.0, 0.96), 0.95 * k + 0.9 * k + 1.27), 0.18, MARMO, anelli=6, segmenti=10)
    gh = arco_acuto(f"baldacchino_{nome_t}", (SX, SY, 3.60 * k), 3.05, 0.75, 1.50, MARMO)
    if not lungo_x:
        ruota_z(gh, 90, (SX, SY, 0))
    for db in (-1.35, 0.0, 1.35):
        pinnacolo_gotico(f"pin_{nome_t}_{db}", (*pos(0.0, db), 3.6 * k + (1.55 if db != 0 else 2.65)), 0.16, 1.15 * k, MARMO)


sepolcro("raimondello", PC[0] + 5.25, PC[1] + 0.45, False)
sepolcro("giovanni_antonio", PC[0], PC[1] - 5.2, True, k=1.45)

# ---------------------------------------------------------------- dettagli esterni (zoccolo, contrafforti, archetti ad arco)
for sx in (-1, 1):
    box("zoccolo_lato", (sx * (XO + 0.14), 0, 0), (0.34, L, 0.95), S)

    for y in (YF - 1.8, PIERS_Y[0], PIERS_Y[1], YB + 1.4):
        box("contrafforte_base", (sx * (XO + 0.46), y, 0), (1.08, 1.28, 1.6), S)
        box("contrafforte", (sx * (XO + 0.36), y, 1.6), (0.86, 1.08, HO - 2.7), S)
        falda("contrafforte_cappuccio",
              [(sx * (XO - 0.08), HO - 1.1), (sx * (XO + 0.80), HO - 1.1), (sx * (XO - 0.08), HO - 0.45)],
              y - 0.56, y + 0.56, S)

    n = int((L - 2.4) / 1.45)
    for k in range(n + 1):
        y = YB + 1.2 + k * (L - 2.4) / n
        archetto_pensile_3d(f"arch_gr_{sx}_{k}", (sx * (XO + 0.14), y, HO - 0.86), 1.18, 0.28, S, asse="X")
        archetto_pensile_3d(f"arch_cl_{sx}_{k}", (sx * (XI + 0.54), y, HI - 0.78), 1.18, 0.26, S, asse="X")
    box("cornice_gronda", (sx * (XO + 0.26), 0, HO - 0.22), (0.58, L + 0.5, 0.26), S)
    box("cornice_cleristorio", (sx * (XI + 0.62), 0, HI - 0.20), (0.52, L_INT, 0.24), S)

# ---------------------------------------------------------------- interno abbassato all'altezza vera
# Il modello era stato pensato più alto: la facciata vera (foto raddrizzata) ha il timpano a 18.4 m e i pilastrini
# del corpo centrale a ~13.5 m. Tutta l'architettura si abbassa di SCALA_Z (pareti della navata 17 -> 13.6 m,
# colmo 22.5 -> 18 m, sotto la punta del timpano). Facciata e protiro restano veri; gli arredi tengono le misure
# e scendono solo con il pavimento su cui poggiano.
FACCIATA_VERA = {"facciata", "croce", "croce_braccio", "leone_stiloforo", "colonna_protiro", "capitello_grifo",
                 "timpano_protiro", "stipite_portale", "architrave_passaggio"}
FACCIATA_PREF = ("sagrato_", "anta_porta_", "cassetto_", "fac_")
ARREDI = ("panca", "pulpito", "altare", "mensa_altare", "tabernacolo", "polittico", "candelabro", "candela",
          "croce_altare", "acquasantiera", "sarcofago", "gisant", "coro_", "bal_", "balaustro", "paliotto",
          "campana", "giogo", "basamento", "gradini_altare", "gradino_altare")
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    nome = o.name.split(".")[0]
    if nome in FACCIATA_VERA or nome.startswith(FACCIATA_PREF):
        continue
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    if nome.startswith(ARREDI):
        zmin = min(v.co.z for v in o.data.vertices)
        o.data.transform(Matrix.Translation((0, 0, zmin * (SCALA_Z - 1) + (ALZO_PAV if zmin < 1.0 else 0.0))))   # campane: no
    else:
        o.data.transform(Matrix.Diagonal((1, 1, SCALA_Z, 1)))


# UV automatiche su tutte le pietre, marmi, legni e coppi
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o.data.materials:
        m0 = o.data.materials[0]
        if m0 == P:
            uv_cubo(o, 2.5)
        elif m0 == S:
            uv_cubo(o, 2.0)
        elif m0 == TETTO:
            uv_cubo(o, 3.0)
        elif m0 in (MARMO, MARMO_ROSSO, LEGNO_P, LEGNO_SCURO):
            uv_cubo(o, 1.8)

# ---------------------------------------------------------------- luci calde (convertite da LandmarkBuilder in Unity)
for i, y in enumerate(BAYS):
    luce(f"navata{i}", (0, y, 7.6))
    luce(f"navata_volta{i}", (0, y, 13.8))
    luce(f"navatella_s{i}", ((XC + XI) / 2, y, 5.2))
    luce(f"navatella_d{i}", (-(XC + XI) / 2, y, 5.2))
luce("presbiterio", (PC[0], PC[1], 8.2))
luce("presbiterio_alto", (PC[0], PC[1], 13.2))
luce("coro_fondo", (PC[0], PC[1] - 3.0, 9.0))
luce("coro_finestre", (PC[0], PC[1] - 4.5, 5.0))
luce("altare", (PC[0], PC[1] - 0.5, 4.2))

for o in bpy.context.scene.objects:          # le luci seguono l'abbassamento
    if o.type == "EMPTY" and o.name.startswith("luce_"):
        o.location.z *= SCALA_Z

# ---------------------------------------------------------------- esportazione + anteprime
# L'FBX porta la texture solo se è collegata DIRETTAMENTE al Base Color: per l'export si salta il nodo AO
# (Unity non lo legge comunque); i materiali tinti (legno, marmo rosso) passano come colore pieno. Dopo si ripristina.
ripristina = []
for m in bpy.data.materials:
    if not m.use_nodes or not m.node_tree.nodes.get("Principled BSDF"):
        continue
    bc = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    tex = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
                and n.image.colorspace_settings.name != "Non-Color"), None)
    if not bc.is_linked or tex is None or bc.links[0].from_node == tex:
        continue
    ripristina.append((m, bc.links[0].from_socket, tuple(bc.default_value)))
    tinta = next((n.inputs["B"].default_value for n in m.node_tree.nodes
                  if n.type == "MIX" and n.inputs["B"].is_linked is False and n.inputs["A"].is_linked
                  and n.inputs["A"].links[0].from_node == tex), None)
    m.node_tree.links.remove(bc.links[0])
    if tinta is not None:
        px = np.array(tex.image.pixels[:]).reshape(-1, 4)[:, :3].mean(axis=0)   # colore medio x tinta
        bc.default_value = (*(px * np.array(tinta[:3])), 1.0)
    else:
        m.node_tree.links.new(tex.outputs["Color"], bc)
esporta("galatina_santa_caterina", anteprima=False)
# Unity cerca le texture per nome in Resources/Salento/Textures: copia quelle che mancano
import shutil  # noqa: E402
for img in bpy.data.images:
    if img.filepath and img.colorspace_settings.name != "Non-Color":
        dst = os.path.join(CARTELLA_TEX_UNITY, os.path.basename(img.filepath))
        if not os.path.exists(dst) and os.path.exists(bpy.path.abspath(img.filepath)):
            shutil.copy(bpy.path.abspath(img.filepath), dst)
            print("texture copiata per Unity:", os.path.basename(dst))
for m, sock, val in ripristina:
    bc = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    if bc.is_linked:
        m.node_tree.links.remove(bc.links[0])
    bc.default_value = val
    m.node_tree.links.new(sock, bc)
print("materiali ricollegati per l'FBX:", len(ripristina))

scena = bpy.context.scene
scena.render.engine = "CYCLES"
scena.cycles.samples = 56
scena.cycles.use_denoising = False
scena.cycles.device = "CPU"
scena.view_settings.view_transform = "AgX"
try:
    scena.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scena.view_settings.exposure = 0.0

bpy.ops.mesh.primitive_plane_add(size=240, location=(0, 0, -0.02))
terreno = bpy.context.object
terreno.data.materials.append(mat_rilievo("piazza_terreno", "pietra_leccese.png", 0.82, 0.96, forza_norm=0.55, ao_forza=0.45, ao_dist=3.0, tinta=(0.74, 0.67, 0.58)))
uv_cubo(terreno, 5.5)

sole = bpy.data.objects.new("Sole", bpy.data.lights.new("Sole", "SUN"))
scena.collection.objects.link(sole)
sole.rotation_euler = (math.radians(58), math.radians(12), math.radians(-38))
sole.data.energy = 4.6
sole.data.angle = math.radians(1.2)
sole.data.color = (1.0, 0.93, 0.80)

mondo = bpy.data.worlds.new("CieloSalento")
mondo.use_nodes = True
wn, wl = mondo.node_tree.nodes, mondo.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "NISHITA"
w_sky.sun_disc = False
w_sky.sun_elevation = math.radians(28)
w_sky.sun_rotation = math.radians(142)
w_sky.air_density = 1.2
w_sky.dust_density = 1.4
w_bg.inputs["Strength"].default_value = 0.45
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])
scena.world = mondo

cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scena.collection.objects.link(cam)
scena.camera = cam

# 1) Anteprima ufficiale ESTERNO 3/4
cam.location = (34.0, YF + 44.0, 18.0)
cam.rotation_euler = (Vector((0.0, 1.5, 9.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 38
scena.render.resolution_x, scena.render.resolution_y = 800, 960
os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, "galatina_santa_caterina.png")
bpy.ops.render.render(write_still=True)
print("ANTEPRIMA", scena.render.filepath)

# Luci interne a chiaroscuro caldo (ancorate ai lampadari e alle navatelle!)
for o in list(scena.objects):
    if o.name.startswith("luce_"):
        L_ = bpy.data.objects.new("pl_" + o.name, bpy.data.lights.new("pl", "POINT"))
        if "volta" in o.name or "alto" in o.name:
            L_.data.energy = 900
            L_.data.color = (1.0, 0.85, 0.60)
        elif "altare" in o.name:
            L_.data.energy = 420
            L_.data.color = (1.0, 0.80, 0.45)
        elif "navatella" in o.name:
            L_.data.energy = 380
            L_.data.color = (1.0, 0.82, 0.54)
        else:
            L_.data.energy = 720
            L_.data.color = (1.0, 0.86, 0.62)
        L_.data.shadow_soft_size = 0.85
        L_.location = o.location
        scena.collection.objects.link(L_)

# 2) Anteprima ufficiale INTERNO (navata -> panche girate giuste, pulpito, lampadari, sottarchi, altari laterali, volte!)
scena.view_settings.exposure = 0.35
cam.location = (0.0, Y_INT_F - 2.6, 2.7)
cam.rotation_euler = (Vector((0.0, YB - 4.0, 7.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 19
scena.render.resolution_x, scena.render.resolution_y = 960, 768
scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, "galatina_santa_caterina_interno.png")
bpy.ops.render.render(write_still=True)
print("ANTEPRIMA", scena.render.filepath)

# 3) Anteprime QA opzionali (retro con campanile a vela, facciata 3D, presbiterio/altare/sepolcri, controfacciata+panche)
qa_dir = os.environ.get("QA_DIR")
if qa_dir:
    os.makedirs(qa_dir, exist_ok=True)
    scena.view_settings.exposure = 0.0
    # Retro 3/4 (mostra anche il campanile a vela!)
    cam.location = (34.0, YB - 34.0, 20.0)
    cam.rotation_euler = (Vector((0, -8, 9)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 35
    scena.render.resolution_x, scena.render.resolution_y = 800, 600
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_retro.png")
    bpy.ops.render.render(write_still=True)

    # Facciata 3/4 ravvicinata (leoni stilofori, portoni aperti, archetti ad arco, gugliotti)
    cam.location = (9.0, YF + 23.0, 8.5)
    cam.rotation_euler = (Vector((0, YF, 9.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    scena.render.resolution_x, scena.render.resolution_y = 840, 840
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_facciata.png")
    bpy.ops.render.render(write_still=True)

    # Archetti pensili da vicino: timpano centrale e ala con timpanetto (da confrontare con la foto)
    for nome_qa, guarda, dist in (("sc_qa_timpano.png", (2.0, YF, 16.2), 9.0), ("sc_qa_ala.png", (10.0, YF, 8.6), 7.0)):
        cam.location = (guarda[0] - 1.0, YF + dist, guarda[2] - 1.5)
        cam.rotation_euler = (Vector(guarda) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 40
        scena.render.resolution_x, scena.render.resolution_y = 900, 600
        scena.render.filepath = os.path.join(qa_dir, nome_qa)
        bpy.ops.render.render(write_still=True)

    # Interno: primo piano presbiterio, balaustra, altare maggiore con polittico, coro ligneo e sepolcri Orsini!
    scena.view_settings.exposure = 0.35
    cam.location = (-1.6, Y_INT_B + 7.5, 2.5)
    cam.rotation_euler = (Vector((0.6, PC[1] - 1.0, 3.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 24
    scena.render.resolution_x, scena.render.resolution_y = 840, 672
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_presbiterio.png")
    bpy.ops.render.render(write_still=True)

    # Interno verso la controfacciata (verifica sedute delle panche verso l'altare, acquasantiere, portoni aperti, navatelle!)
    cam.location = (0.0, YB + 6.5, 2.8)
    cam.rotation_euler = (Vector((0.0, Y_INT_F, 7.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 19
    scena.render.resolution_x, scena.render.resolution_y = 840, 672
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_controfacciata.png")
    bpy.ops.render.render(write_still=True)
