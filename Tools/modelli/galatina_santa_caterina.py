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
altare maggiore con polittico gotico dorato e sepolcri di Raimondello e Giovanni Antonio Orsini del Balzo.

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

    da_normalizzare = [
        ("pietra_leccese.png", 2.6),
        ("sc_pietra_scura.jpg", 3.2),
        ("sc_intonaco_facciata.jpg", 1.8),
        ("sc_facciata_portale.jpg", 3.4),
        ("sc_porta_sx.jpg", 3.2),
        ("sc_porta_dx.jpg", 3.2),
        ("coppi.png", 3.5),
        ("pavimento_chiesa.jpg", 2.0),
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
FAC_CENT = mat_rilievo("sc_facciata_portale", "sc_facciata_portale.jpg", 0.72, 0.94, forza_norm=0.90, ao_forza=0.35, ao_dist=1.6)
PORTA_SX = mat_rilievo("sc_porta_sx", "sc_porta_sx.jpg", 0.72, 0.94, forza_norm=0.85, ao_forza=0.30, ao_dist=1.4)
PORTA_DX = mat_rilievo("sc_porta_dx", "sc_porta_dx.jpg", 0.72, 0.94, forza_norm=0.85, ao_forza=0.30, ao_dist=1.4)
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

PAV = mat_rilievo("pavimento_chiesa", "pavimento_chiesa.jpg", 0.42, 0.72, forza_norm=0.55, ao_forza=0.45, ao_dist=1.8)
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
HC, HI, HO = 17.0, 10.2, 7.5
H_FAC_C = 18.0

BAY_LEN = L_INT / 3.0                  # 13.067 m ciascuna (1=Apocalisse, 2=Genesi, 3=Nuovo Testamento)
BAYS_Y = [(Y_INT_F - (i + 1) * BAY_LEN, Y_INT_F - i * BAY_LEN) for i in range(3)]
BAYS = [(y0 + y1) / 2 for y0, y1 in BAYS_Y]
PIERS_Y = [Y_INT_F - BAY_LEN, Y_INT_F - 2 * BAY_LEN]


# ---------------------------------------------------------------- utilità UV e geometria scolpita
def uv_planare_y(obj, x0, x1, z0, z1, v0=0.0, v1=1.0, inverti_u=False):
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
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def uv_planare_x(obj, y0, y1, z0, z1, inverti_u=False, rep_u=1.0):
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


def archetto_pensile_3d(nome, centro, larghezza, prof, mat, asse="Y"):
    """Vero archetto pensile romanico-gotico (semicircolare con peduccio), non un cubetto piatto."""
    r = larghezza * 0.45
    anello_3d(nome + "_arco", (centro[0], centro[1], centro[2] + 0.16), r * 0.55, r, prof, mat, lati=8, ang0=0.0, ang1=math.pi, asse=asse)
    if asse == "Y":
        box(nome + "_ped", (centro[0] - r, centro[1], centro[2]), (0.14, prof, 0.24), mat)
    else:
        box(nome + "_ped", (centro[0], centro[1] - r, centro[2]), (prof, 0.14, 0.24), mat)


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
            _mesh_da_bmesh(f"{nome}_costolone_{diag}", bm_r, S)
        cilindro(f"{nome}_chiave", ((x0 + x1) / 2, (y0 + y1) / 2, z_chiave - 0.42), 0.44, 0.46, S, lati=12)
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
uv_cubo(box("pavimento", (0, 0, -0.13), (W, L, 0.15), PAV), 2.0)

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

# ---------------------------------------------------------------- facciata tripartita (rilievi 3D + portoni aperti)
W_FAC_C = 2 * (XC + 0.8)               # 10.6 m
X_FAC_C = W_FAC_C / 2                  # 5.3 m
PORTA_W, PORTA_H = 3.3, 5.1

facciata = box("facciata_centrale", (0, YF - T / 2, 0), (W_FAC_C, T, H_FAC_C), INT_FAC)
sottrai(facciata, box("taglio_porta_muro", (0, YF - T / 2, -0.1), (PORTA_W, T + 1.0, PORTA_H + 0.1), O))
uv_cubo(facciata, 3.0)

fac_foto = box("facciata_foto_centrale", (0, YF + 0.03, 0), (W_FAC_C, 0.05, H_FAC_C), FAC_CENT)
sottrai(fac_foto, box("taglio_porta_foto", (0, YF + 0.03, -0.1), (PORTA_W, 0.6, PORTA_H + 0.1), O))
uv_planare_y(fac_foto, -X_FAC_C, X_FAC_C, 0.0, H_FAC_C, v0=0.075, v1=1.0, inverti_u=True)

# Controfacciata affrescata interna (ripulita in basso con zoccolo trecentesco!)
fod_contro = box("fodera_controfacciata", (0, Y_INT_F - 0.03, 0), (2 * XC - 0.1, 0.06, HC), CONTROFAC)
sottrai(fod_contro, box("taglio_porta_int", (0, Y_INT_F - 0.03, -0.1), (PORTA_W, 0.6, PORTA_H + 0.1), O))
uv_planare_y(fod_contro, -(XC - 0.05), XC - 0.05, 0.0, HC, v0=0.0, v1=1.0, inverti_u=False)

# Sagrato a 3 gradini larghi davanti alla facciata + stipiti del passaggio
for g in range(3):
    box(f"sagrato_{g}", (0, YF + 0.60 + g * 0.42, 0.0), (W_FAC_C + 1.8 + g * 0.7, 0.48, 0.15 * (3 - g) / 2.2), S)
for sx in (-1, 1):
    box("stipite_portale", (sx * (PORTA_W / 2 + 0.08), YF - T / 2, 0), (0.18, T + 0.14, PORTA_H), S)
box("architrave_passaggio", (0, YF - T / 2, PORTA_H), (PORTA_W + 0.36, T + 0.14, 0.20), S)

# PORTONI LIGNEI A CASSETTONI APERTI VERSO L'INTERNO (danno profondità vera al varco d'ingresso!)
for sx in (-1, 1):
    ante = []
    aw, ah = 1.52, PORTA_H - 0.15
    ante.append(box(f"anta_porta_{sx}", (0, 0, 0), (aw, 0.12, ah), LEGNO_SCURO))
    for r in range(4):
        for c in range(2):
            bx = -aw / 2 + 0.38 + c * 0.74
            bz = 0.50 + r * 1.12
            ante.append(box(f"cassetto_{sx}_{r}_{c}", (bx, 0.0, bz), (0.52, 0.16, 0.84), LEGNO_P))
    # ruota l'anta attorno al cardine (±PORTA_W/2, Y_INT_F) aprendola ~100° verso l'interno della chiesa
    ang_open = math.radians(-102 * sx)
    piv = Vector((sx * (PORTA_W / 2 - 0.06), Y_INT_F - 0.08, 0.02))
    shift_x = -sx * (aw / 2)
    m_anta = Matrix.Translation(piv) @ Matrix.Rotation(ang_open, 4, "Z") @ Matrix.Translation((shift_x, 0, 0))
    for ob in ante:
        ob.data.transform(m_anta)

# Rilievi scultorei 3D del portale maggiore
anello_3d("archivolto_portale_in", (0, YF + 0.22, 6.2), 2.35, 2.85, 0.34, S, lati=24, ang0=0.0, ang1=math.pi, asse="Y")
anello_3d("archivolto_portale_out", (0, YF + 0.34, 6.2), 2.85, 3.32, 0.50, S, lati=24, ang0=0.0, ang1=math.pi, asse="Y")
for sx in (-1, 1):
    box("piedritto_in", (sx * 2.60, YF + 0.18, 0.0), (0.50, 0.32, 6.25), S)
    box("piedritto_out", (sx * 3.10, YF + 0.26, 0.0), (0.48, 0.44, 6.25), S)
    # Leoni stilofori SCOLPITI 3D + colonne marmoree + leoncini sul capitello
    x_col = sx * (X_FAC_C * 0.72)
    leone_stiloforo_3d(f"leone_base_{sx}", (x_col, YF + 0.62, 0.0), S, scala=1.05)
    colonna("colonna_portale", (x_col, YF + 0.58, 0.72), 0.21, 6.45, MARMO)
    leone_stiloforo_3d(f"leone_cima_{sx}", (x_col, YF + 0.58, 7.17), S, scala=0.72)
    # Paraste centrali con gugliotto/pinnacolo in cima!
    box("parasta_centrale", (sx * (X_FAC_C + 0.16), YF + 0.22, 0), (0.72, 0.54, H_FAC_C), S)
    box("parasta_centrale_base", (sx * (X_FAC_C + 0.16), YF + 0.28, 0), (0.94, 0.68, 1.15), S)
    pinnacolo_gotico(f"pinnacolo_fac_{sx}", (sx * (X_FAC_C + 0.16), YF + 0.16, H_FAC_C), 0.32, 2.0, S)

# Protiro a cuspide 3D sopra il portale
PROT_W, PROT_Z0, PROT_Z1 = 4.30, 8.45, 11.95
prot_ang = math.atan2(PROT_Z1 - PROT_Z0, PROT_W)
prot_len = math.hypot(PROT_W, PROT_Z1 - PROT_Z0)
for sx in (-1, 1):
    falda_p = box(f"protiro_cuspide_{sx}", (0, 0, 0), (prot_len + 0.25, 0.68, 0.30), S)
    falda_p.rotation_euler = (0, -sx * prot_ang, 0)
    falda_p.location = (-sx * PROT_W / 2, YF + 0.36, (PROT_Z0 + PROT_Z1) / 2)
box("protiro_chiave", (0, YF + 0.40, PROT_Z1 - 0.20), (0.62, 0.72, 0.40), S)

# Cornice marcapiano + Rosone 3D a 12 raggi centrati
box("cornice_marcapiano", (0, YF + 0.22, 12.10), (W_FAC_C + 0.85, 0.46, 0.28), S)
box("cornice_marcapiano_b", (0, YF + 0.16, 11.87), (W_FAC_C + 0.65, 0.32, 0.23), S)
Z_ROS = 14.88
anello_3d("rosone_ghiera_est", (0, YF + 0.22, Z_ROS), 2.18, 2.75, 0.42, S, lati=36, asse="Y")
anello_3d("rosone_ghiera_int", (0, YF + 0.14, Z_ROS), 1.92, 2.22, 0.26, MARMO, lati=36, asse="Y")
anello_3d("rosone_oculo_centro", (0, YF + 0.18, Z_ROS), 0.24, 0.42, 0.28, MARMO, lati=20, asse="Y")
for k in range(12):
    a = k * math.pi / 6
    r = box(f"rosone_raggio_{k}", (0, 0, 0.38), (0.10, 0.18, 1.58), MARMO)
    r.data.transform(Matrix.Rotation(a, 4, "Y"))
    r.data.transform(Matrix.Translation((0, YF + 0.15, Z_ROS)))

# Ali laterali della facciata + archetti pensili AD ARCO + gugliotti d'angolo + portali laterali
ALA_W = XO - X_FAC_C
ALA_X = X_FAC_C + ALA_W / 2
H_ALA_IN, H_ALA_OUT = HI + 2.1, HO + 1.5

for sx in (-1, 1):
    bm = bmesh.new()
    pts_ala = [(sx * X_FAC_C, 0.0), (sx * (XO + 0.04), 0.0), (sx * (XO + 0.04), H_ALA_OUT), (sx * X_FAC_C, H_ALA_IN)]
    f = bm.faces.new([bm.verts.new((x, YF - T, z)) for x, z in pts_ala])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, T, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_cubo(_mesh_da_bmesh(f"facciata_ala{sx}", bm, INT_FAC), 2.5)

    dx_a, dz_a = ALA_W, H_ALA_IN - H_ALA_OUT
    lung_a = math.hypot(dx_a, dz_a)
    ang_a = math.atan2(dz_a, dx_a)
    c_ala = box(f"cornice_ala{sx}", (0, 0, 0), (lung_a + 0.65, 0.62, 0.34), S)
    c_ala.rotation_euler = (0, sx * ang_a, 0)
    c_ala.location = (sx * ALA_X, YF + 0.24, (H_ALA_IN + H_ALA_OUT) / 2 - 0.05)
    for k in range(1, 9):
        t = k / 9
        ax = sx * (X_FAC_C + dx_a * t)
        az = H_ALA_IN - dz_a * t - 0.65
        archetto_pensile_3d(f"arch_ala_{sx}_{k}", (ax, YF + 0.14, az), 0.90, 0.28, S, asse="Y")

    box("parasta_angolo", (sx * (XO - 0.22), YF + 0.20, 0), (0.76, 0.50, H_ALA_OUT), S)
    box("parasta_angolo_base", (sx * (XO - 0.22), YF + 0.26, 0), (0.96, 0.64, 1.05), S)
    pinnacolo_gotico(f"pinnacolo_ala_{sx}", (sx * (XO - 0.22), YF + 0.14, H_ALA_OUT + 0.05), 0.28, 1.55, S)

    px_porta = sx * 9.5
    if sx == 1:
        pw, ph = 3.2, 7.65
        pannello_quad("portale_foto_sx",
                      (px_porta + pw / 2, YF + 0.04, 0.0), (px_porta - pw / 2, YF + 0.04, 0.0),
                      (px_porta - pw / 2, YF + 0.04, ph), (px_porta + pw / 2, YF + 0.04, ph), PORTA_SX)
        anello_3d("oculo_sx_3d", (px_porta, YF + 0.16, 6.72), 0.62, 0.94, 0.28, S, lati=24, asse="Y")
    else:
        pw, ph = 3.1, 6.15
        pannello_quad("portale_foto_dx",
                      (px_porta + pw / 2, YF + 0.04, 0.0), (px_porta - pw / 2, YF + 0.04, 0.0),
                      (px_porta - pw / 2, YF + 0.04, ph), (px_porta + pw / 2, YF + 0.04, ph), PORTA_DX,
                      uv_rect=(0.0, 0.11, 1.0, 1.0))
        anello_3d("oculo_dx_3d", (px_porta, YF + 0.18, 7.45), 0.56, 0.92, 0.30, S, lati=24, asse="Y")
        ocv = cilindro("oculo_dx_vetro", (0, 0, -0.06), 0.58, 0.12, VETRATA, lati=20)
        ocv.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        ocv.data.transform(Matrix.Translation((px_porta, YF + 0.06, 7.45)))

    for d in (-1, 1):
        box("stipite_lat_3d", (px_porta + d * (pw / 2 + 0.06), YF + 0.18, 0.0), (0.28, 0.34, 4.35), S)
    anello_3d("archivolto_lat_3d", (px_porta, YF + 0.20, 4.30), pw / 2 - 0.10, pw / 2 + 0.22, 0.34, S, lati=20, ang0=0.0, ang1=math.pi, asse="Y")
    box("gradino_lat_1", (px_porta, YF + 0.35, 0.0), (pw + 0.7, 0.65, 0.22), S)

    # Fodere interne delle ali della facciata AFFRESCATE con sc_navatella!
    f_ai = box(f"fodera_ala_i{sx}", (sx * (XC + XI) / 2, Y_INT_F - 0.03, 0), (XI - XC - 0.9, 0.06, HI - 0.25), NAVATELLA)
    uv_planare_y(f_ai, sx * (XC + 0.45), sx * (XI - 0.45), 0.0, HI - 0.25)
    f_ae = box(f"fodera_ala_e{sx}", (sx * (XI + XO - T) / 2, Y_INT_F - 0.03, 0), (XO - XI - T - 0.6, 0.06, HO - 0.25), NAVATELLA)
    uv_planare_y(f_ae, sx * (XI + 0.4), sx * (XO - T - 0.2), 0.0, HO - 0.25)

# Frontone centrale con archetti pensili AD ARCO e croce
H_FRONT = 4.8
MEZZA_F = X_FAC_C + 0.38
bm = bmesh.new()
tri_f = [(-MEZZA_F, H_FAC_C), (MEZZA_F, H_FAC_C), (0, H_FAC_C + H_FRONT)]
f = bm.faces.new([bm.verts.new((x, YF - T, z)) for x, z in tri_f])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, vec=(0, T + 0.08, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
uv_cubo(_mesh_da_bmesh("frontone", bm, INT_FAC), 2.5)

box("cornice_sotto_frontone", (0, YF + 0.24, H_FAC_C - 0.16), (W_FAC_C + 0.85, 0.48, 0.24), S)
for k in range(11):
    ax = -X_FAC_C + 0.55 + k * (W_FAC_C - 1.1) / 10
    archetto_pensile_3d(f"arch_fac_{k}", (ax, YF + 0.15, H_FAC_C - 0.72), 0.85, 0.28, S, asse="Y")
pend = math.atan2(H_FRONT, MEZZA_F)
for sx in (-1, 1):
    c = box("cornice_frontone", (0, 0, 0), (MEZZA_F / math.cos(pend) + 0.15, 0.66, 0.38), S)
    c.rotation_euler = (0, -sx * pend, 0)
    c.location = (-sx * MEZZA_F / 2, YF + 0.24, H_FAC_C + H_FRONT / 2 - 0.06)
    for k in range(1, 7):
        t = k / 7
        archetto_pensile_3d(f"arch_front_{sx}_{k}", (-sx * MEZZA_F * (1 - t), YF + 0.15, H_FAC_C + H_FRONT * t - 0.78), 0.80, 0.26, S, asse="Y")
box("croce_base", (0, YF - T / 2 + 0.12, H_FAC_C + H_FRONT - 0.18), (0.58, 0.52, 0.34), S)
box("croce", (0, YF - T / 2, H_FAC_C + H_FRONT), (0.18, 0.18, 1.85), S)
box("croce_braccio", (0, YF - T / 2, H_FAC_C + H_FRONT + 1.15), (0.95, 0.18, 0.18), S)

# ---------------------------------------------------------------- muro di fondo + ARCO TRIONFALE AFFRESCATO
# Larghezza 6.0 m: combacia al centimetro con il lato anteriore aperto dell'ottagono (R_OTT=7.8 -> lato 5.97 m)!
fondo_c = box("muro_fondo_centrale", (0, YB + T / 2, 0), (2 * (XC + 0.6), T, HC + 0.4), P)
fod_b_c = box("fodera_fondo_centrale", (0, Y_INT_B + 0.03, 0), (2 * XC - 0.1, 0.06, HC), ARCO_TRIONF)
for o in (fondo_c, fod_b_c):
    tag = arco_campata("taglio_trionfale", 6.0, 5.2, 3.6, T + 2.0, O)
    tag.data.transform(Matrix.Translation((0, YB + T / 2, -0.1)))
    sottrai(o, tag)
uv_planare_y(fod_b_c, -(XC - 0.05), XC - 0.05, 0.0, HC, inverti_u=True)

# Sottarco dipinto e ghiera dell'arco trionfale
gh_tr = ghiera_ogivale_3d("ghiera_trionfale", 0.0, 0.0, 6.0, 5.2, 3.6, 0.28, 0.38, S)
ruota_z(gh_tr, 90)
gh_tr.data.transform(Matrix.Translation((0, Y_INT_B + 0.12, 0)))
sot_tr = sottarco_dipinto_x("sottarco_trionfale", 0.0, 0.0, 6.0, 5.2, 3.6, T + 0.06, SOTTARCO)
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
        ghiera_ogivale_3d(f"ghiera_c_{sx}", sx * (XC - 0.56), y, ARCH_W, ARCH_IMP, ARCH_FRECCIA, 0.22, 0.32, S)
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
        cilindro(f"semicolonna_{sx}", (sx * (XC - 0.86), y, 0.55), 0.18, 13.25, S, lati=12)
        box("plinto_pilastro", (sx * (XC - 0.14), y, 0), (1.82, 1.88, 0.28), S)
        box("base_pilastro", (sx * (XC - 0.14), y, 0.28), (1.60, 1.66, 0.28), S)
        box("capitello_imposta", (sx * XC, y, ARCH_IMP - 0.35), (1.42, 1.62, 0.38), S)
        box("capitello_volta_a", (sx * (XC - 0.56), y, 13.75), (1.05, 1.48, 0.26), S)
        box("capitello_volta_b", (sx * (XC - 0.56), y, 14.01), (1.22, 1.64, 0.22), S)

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
        box("base_pilastro_e", (sx * XI, y, 0), (1.28, 1.48, 0.48), S)
        box("capitello_e", (sx * XI, y, 3.3), (1.28, 1.48, 0.36), S)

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
    arcone_trasversale("arcone_navata", y, -(XC - 0.48), XC - 0.48, Z_IMP_V, Z_LUN_V, S)

# Volte a crociera stellate anche nelle navatelle interne (con arconi trasversali!) + soffitti navatelle esterne
for sx in (-1, 1):
    x_in, x_out = (XC + 0.48, XI - 0.44) if sx == 1 else (-(XI - 0.44), -(XC + 0.48))
    for idx, (y0, y1) in enumerate(BAYS_Y):
        volta_crociera_campata(f"volta_i_{sx}_{idx}", x_in, x_out, y0, y1, HI - 1.35, HI - 0.45, HI - 0.15, VOLTA_PRESB, suddiv=6, con_costoloni=False)
    for y in PIERS_Y:
        arcone_trasversale(f"arcone_i_{sx}", y, x_in, x_out, HI - 1.35, HI - 0.45, S, spessore=0.35, prof=0.25, lati=8)
    uv_cubo(box(f"soffitto_e{sx}", (sx * (XI + XO - T) / 2, 0, HO - 0.25), (XO - XI - T - 0.4, L_INT, 0.25), VOLTA_PRESB), 6.0)
    falda(f"tetto_i{sx}", [(sx * (XC + 0.2), HI), (sx * (XI + 0.65), HI - 0.22), (sx * (XC + 0.2), HI + 1.95)], YB, YF - T, TETTO)
    falda(f"tetto_e{sx}", [(sx * (XI + 0.2), HO), (sx * (XO + 0.55), HO - 0.22), (sx * (XI + 0.2), HO + 1.65)], YB, YF - T, TETTO)

falda_cava("tetto_centrale", -XC - 1.25, XC + 1.25, HC + 0.15, HC + 5.45, YB - 0.15, YF - T + 0.15, TETTO, spessore=0.35)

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
cilindro("pulpito_cassa", (PX, PY, 1.85), 0.92, 1.15, S, lati=8)
cilindro("pulpito_cornice", (PX, PY, 2.98), 1.00, 0.14, MARMO, lati=8)
box("pulpito_leggio", (PX - 0.78, PY - 0.35, 3.12), (0.45, 0.35, 0.22), LEGNO_SCURO)
for st in range(6):
    box(f"pulpito_scala_{st}", (PX + 0.25, PY + 0.95 + st * 0.26, 0.0), (0.72, 0.28, 0.30 * (6 - st)), S)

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
pav_p = cilindro("pavimento_presbiterio", (PC[0], PC[1], -0.13), R_OTT - 0.05, 0.15, PAV, lati=8)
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
# Polittico gotico dorato a 3 cuspidi (triconco)
for idx_t, (dx_t, tw, th) in enumerate(((-1.05, 0.88, 2.55), (0.0, 1.12, 3.10), (1.05, 0.88, 2.55))):
    px_t, py_t = PC[0] + dx_t, PC[1] - 1.55
    box(f"polittico_cornice_{idx_t}", (px_t, py_t, 1.79), (tw + 0.16, 0.22, th), ORO)
    pan = box(f"polittico_pan_{idx_t}", (px_t, py_t + 0.135, 1.92), (tw - 0.08, 0.04, th - 0.26), PRESB_S if idx_t != 1 else PRESB_D)
    uv_planare_y(pan, px_t - tw / 2, px_t + tw / 2, 1.92, 1.92 + th - 0.26)
    bm_g = bmesh.new()
    f_g = bm_g.faces.new([bm_g.verts.new((px_t + xx, py_t - 0.12, 1.79 + th + zz)) for xx, zz in ((-tw / 2 - 0.08, 0), (tw / 2 + 0.08, 0), (0, 0.78 if idx_t == 1 else 0.58))])
    ext_g = bmesh.ops.extrude_face_region(bm_g, geom=[f_g])
    bmesh.ops.translate(bm_g, vec=(0, 0.24, 0), verts=[v for v in ext_g["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    _mesh_da_bmesh(f"polittico_cuspide_{idx_t}", bm_g, ORO)
    pinnacolo_gotico(f"polittico_pin_{idx_t}", (px_t - tw / 2 - 0.08, py_t, 1.79 + th), 0.07, 0.72, ORO)
pinnacolo_gotico("polittico_pin_dx", (PC[0] + 1.05 + 0.88 / 2 + 0.08, PC[1] - 1.55, 1.79 + 2.55), 0.07, 0.72, ORO)
# 6 candelabri accesi sull'altare maggiore
for dx in (-1.45, -1.10, -0.75, 0.75, 1.10, 1.45):
    cilindro("candelabro", (PC[0] + dx, PC[1] - 0.60, 1.79), 0.045, 0.55, ORO, lati=8)
    cilindro("candela_alt", (PC[0] + dx, PC[1] - 0.60, 2.34), 0.028, 0.22, CERA, lati=6)
    sfera("fiamma", (PC[0] + dx, PC[1] - 0.60, 2.60), 0.06, MAT_FIAMMA, anelli=5, segmenti=8)

# Sepolcri gotici a baldacchino di Raimondello (+X) e Giovanni Antonio Orsini del Balzo (-X)!
for sx_t, nome_t in ((1, "raimondello"), (-1, "giovanni_antonio")):
    SX, SY = PC[0] + sx_t * 5.25, PC[1] + 0.45
    box(f"basamento_{nome_t}", (SX, SY, 0), (1.55, 3.1, 0.95), MARMO)
    box(f"paliotto_{nome_t}", (SX - sx_t * 0.79, SY, 0.14), (0.06, 2.5, 0.68), MARMO_ROSSO)
    for dy in (-1.22, 1.22):
        for dx_c in (-0.52, 0.52):
            colonna(f"col_{nome_t}", (SX + dx_c, SY + dy, 0.95), 0.12, 2.65, MARMO, capitello=True)
    box(f"sarcofago_{nome_t}", (SX, SY, 1.85), (1.28, 2.65, 0.88), MARMO)
    box(f"gisant_{nome_t}", (SX, SY, 2.73), (0.56, 1.95, 0.34), MARMO)
    sfera(f"gisant_testa_{nome_t}", (SX, SY + 0.96, 3.12), 0.18, MARMO, anelli=6, segmenti=10)
    ghiera = arco_acuto(f"baldacchino_{nome_t}", (SX, SY, 3.60), 3.05, 0.75, 1.50, S)
    ruota_z(ghiera, 90, (SX, SY, 0))
    for dy in (-1.35, 0.0, 1.35):
        pinnacolo_gotico(f"pin_{nome_t}_{dy}", (SX, SY + dy, 5.15 if dy != 0 else 6.25), 0.16, 1.15, S)

# ---------------------------------------------------------------- dettagli esterni (zoccolo, contrafforti, archetti ad arco)
for sx in (-1, 1):
    box("zoccolo_lato", (sx * (XO + 0.14), 0, 0), (0.34, L, 0.95), S)
    box("zoccolo_fac_est", (sx * 12.6, YF + 0.12, 0), (2.8, 0.28, 0.72), S)
    box("zoccolo_fac_int", (sx * 6.5, YF + 0.12, 0), (2.4, 0.28, 0.72), S)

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
luce("altare", (PC[0], PC[1] - 0.5, 4.2))

# ---------------------------------------------------------------- esportazione + anteprime
esporta("galatina_santa_caterina", anteprima=False)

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
