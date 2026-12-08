"""
Basilica di Santa Caterina d'Alessandria, Galatina (1369-1391, voluta da Raimondello Orsini del Balzo).
Modello ESPLORABILE: si entra dal portale centrale.

Fuori: facciata tripartita con rilievi scolpiti 3D (archivolti aggettanti, protiro a cuspide, rosone 3D a 12
raggi, colonne su leoni stilofori, portali laterali incassati con oculi 3D, cornice ad archetti pensili e croce),
foto reali Wikimedia Commons (CC BY-SA: vedi Tools/modelli/texture/LEGGIMI_santa_caterina.md), pietra leccese
invecchiata con normal map e ambient occlusion, contrafforti a gradoni, monofore gotiche incassate e tetti a coppi.
Dentro: cinque navate, tre campate voltate a crociera ogivale 3D con costoloni diagonali e chiavi di volta,
i tre cicli veri di affreschi (1: Apocalisse, 2: Genesi, 3: Nuovo Testamento), controfacciata, pilastri
affrescati con capitelli, presbiterio ottagonale con storie di Santa Caterina, volta stellata, altare e
sepolcro di Raimondello Orsini del Balzo.

Misure dall'ingombro di OpenStreetMap (circa 41.6 x 28.0 m + presbiterio). Facciata verso +Y.

    blender -b --python Tools/modelli/affreschi_santa_caterina.py   (scarica/compone sc_*.jpg)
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
    """Ricava sc_pietra_scura.jpg (pietra leccese invecchiata e calda per cornici/contrafforti/costoloni)
    e le normal map *_n.png dalle texture reali, così nessuna superficie resta piatta né in Blender né in Unity."""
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
        # Scurisce e scalda la pietra leccese esaltando le fughe scure tra i conci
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

    # Normal map (stile Tools/normal_map.py) per rilievo scultoreo reale su pietra, facciata, portali e coppi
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
    """Materiale PBR con texture, normal map reale, variazione di rugosità e Ambient Occlusion nelle cavità."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nodi, link = nt.nodes, nt.links
    bsdf = nodi.get("Principled BSDF")

    tex = nodi.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(CARTELLA_TEXTURE, file_texture))
    col_out = tex.outputs["Color"]

    # Eventuale leggera tinta calda/scura
    if tinta is not None:
        mul_t = nodi.new("ShaderNodeMix")
        mul_t.data_type = "RGBA"
        mul_t.blend_type = "MULTIPLY"
        mul_t.inputs["Factor"].default_value = 1.0
        mul_t.inputs["B"].default_value = (*tinta, 1.0)
        link.new(col_out, mul_t.inputs["A"])
        col_out = mul_t.outputs["Result"]

    # Ambient Occlusion calda nelle fessure, sotto le cornici, negli angoli degli archi e costoloni
    if ao_forza > 0:
        ao = nodi.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = ao_dist
        # Curva AO: rende profonde le cavità senza sporcare le facce aperte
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

    # Rugosità variabile dalla luminosità (fughe opache, facce leggermente satinate dal sole)
    bw = nodi.new("ShaderNodeRGBToBW")
    link.new(tex.outputs["Color"], bw.inputs["Color"])
    rmap = nodi.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.15
    rmap.inputs["From Max"].default_value = 0.90
    rmap.inputs["To Min"].default_value = ruv_max
    rmap.inputs["To Max"].default_value = ruv_min
    link.new(bw.outputs["Val"], rmap.inputs["Value"])
    link.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    # Normal map reale se generata, altrimenti bump sottile dalla luminosità (intonaco/affresco vivo)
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

# Affreschi reali per campata e ambiente (con leggera trama dell'intonaco e AO negli angoli delle volte)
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
VOLTA_PRESB = mat_rilievo("sc_volta_presbiterio", "sc_volta_presbiterio.jpg", 0.82, 0.96, forza_norm=0.20, ao_forza=0.42, ao_dist=2.6)

PAV = mat_rilievo("pavimento_chiesa", "pavimento_chiesa.jpg", 0.42, 0.72, forza_norm=0.55, ao_forza=0.45, ao_dist=1.8)
TETTO = mat_rilievo("coppi_tetto", "coppi.png", 0.70, 0.94, forza_norm=1.15, ao_forza=0.50, ao_dist=2.0)
MARMO = mat_rilievo("marmo_bianco", "pietra_leccese.png", 0.35, 0.55, forza_norm=0.25, ao_forza=0.40, ao_dist=1.4, tinta=(1.05, 1.03, 1.00))
# Vetrata istoriata blu-ambra (mai un rettangolo bianco piatto!)
VETRATA = materiale("vetrata", srgb(45, 72, 118), 0.15, emissione=srgb(115, 138, 178))
VETRATA.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.55
ORO = materiale("oro_altare", srgb(218, 172, 68), 0.28, 0.85)
LEGNO_P = mat_rilievo("legno_panche", "sc_pietra_scura.jpg", 0.48, 0.72, forza_norm=0.35, ao_forza=0.50, ao_dist=1.2, tinta=(0.44, 0.29, 0.18))

# ---------------------------------------------------------------- misure (footprint OSM)
L, W, T = 41.6, 28.0, 1.2              # lunghezza, larghezza, spessore muri perimetrali
YF, YB = L / 2, -L / 2                 # facciata (+Y = +20.8) e fondo (-Y = -20.8)
Y_INT_F, Y_INT_B = YF - T, YB + T      # +19.6 .. -19.6 (interno 39.2 m)
L_INT = Y_INT_F - Y_INT_B

XC, XI, XO = 4.5, 9.5, 14.0            # semi-larghezze: navata centrale, navatelle interne, esterne
HC, HI, HO = 17.0, 10.2, 7.5           # altezze muri: navata centrale (lunetta), navatella interna, esterna
H_FAC_C = 18.0                         # altezza corpo centrale della facciata (sotto il frontone)

# Tre campate autentiche della navata centrale (1=Apocalisse, 2=Genesi, 3=Nuovo Testamento)
BAY_LEN = L_INT / 3.0                  # 13.067 m ciascuna
BAYS_Y = [(Y_INT_F - (i + 1) * BAY_LEN, Y_INT_F - i * BAY_LEN) for i in range(3)]
BAYS = [(y0 + y1) / 2 for y0, y1 in BAYS_Y]
PIERS_Y = [Y_INT_F - BAY_LEN, Y_INT_F - 2 * BAY_LEN]   # +6.533, -6.533


# ---------------------------------------------------------------- utilità UV e geometria scolpita
def uv_planare_y(obj, x0, x1, z0, z1, v0=0.0, v1=1.0, inverti_u=False):
    """Proietta la texture nel piano XZ (muri orientati lungo X)."""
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


def uv_planare_x(obj, y0, y1, z0, z1, inverti_u=False):
    """Proietta la texture nel piano YZ (pareti lunghe della navata, campata per campata)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    dy, dz = max(y1 - y0, 1e-4), max(z1 - z0, 1e-4)
    for f in bm.faces:
        for loop in f.loops:
            co = obj.matrix_world @ loop.vert.co
            u = (co.y - y0) / dy
            if inverti_u:
                u = 1.0 - u
            v = (co.z - z0) / dz
            loop[uv].uv = (min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0))
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def pannello_quad(nome, p00, p10, p11, p01, mat, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Singolo pannello planare con UV controllate."""
    bm = bmesh.new()
    verts = [bm.verts.new(p) for p in (p00, p10, p11, p01)]
    face = bm.faces.new(verts)
    uv = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    for loop, c in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        loop[uv].uv = c
    return _mesh_da_bmesh(nome, bm, mat)


def falda(nome, tri_xz, y0, y1, mat):
    """Prisma triangolare esteso lungo Y: tetti a una falda delle navatelle."""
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
            (xa, za),
            (xb, zb),
            (xb + nx * spessore, zb + nz * spessore),
            (xa + nx * spessore, za + nz * spessore),
        ]
        f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts])
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def anello_3d(nome, centro, r_in, r_out, profondita, mat, lati=32, ang0=0.0, ang1=2 * math.pi, asse="Y"):
    """Anello o arco semicircolare 3D in rilievo (per rosoni, oculi e archivolti scolpiti)."""
    bm = bmesh.new()
    chiuso = abs((ang1 - ang0) - 2 * math.pi) < 1e-4
    n = lati
    prof = profondita / 2
    for i in range(n):
        a0 = ang0 + (ang1 - ang0) * i / n
        a1 = ang0 + (ang1 - ang0) * (i + 1) / n
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        pts_2d = [(r_in * c0, r_in * s0), (r_out * c0, r_out * s0), (r_out * c1, r_out * s1), (r_in * c1, r_in * s1)]
        if asse == "Y":
            v_f = [bm.verts.new((centro[0] + px, centro[1] + prof, centro[2] + pz)) for px, pz in pts_2d]
            v_b = [bm.verts.new((centro[0] + px, centro[1] - prof, centro[2] + pz)) for px, pz in pts_2d]
        else:
            v_f = [bm.verts.new((centro[0] + prof, centro[1] + px, centro[2] + pz)) for px, pz in pts_2d]
            v_b = [bm.verts.new((centro[0] - prof, centro[1] + px, centro[2] + pz)) for px, pz in pts_2d]
        bm.faces.new(v_f)
        bm.faces.new(list(reversed(v_b)))
        bm.faces.new((v_f[1], v_b[1], v_b[2], v_f[2]))   # bordo esterno
        bm.faces.new((v_f[3], v_b[3], v_b[0], v_f[0]))   # intradosso interno
        if not chiuso and i == 0:
            bm.faces.new((v_f[0], v_b[0], v_b[1], v_f[1]))
        if not chiuso and i == n - 1:
            bm.faces.new((v_f[2], v_b[2], v_b[3], v_f[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def arco_campata(nome, larghezza, imposta, freccia, spessore, mat, lati=12):
    """Arco ogivale a freccia controllata (combacia con l'arco dipinto in sc_parete_c*)."""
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


def ghiera_ogivale_3d(nome, x_pos, y_c, larghezza, imposta, freccia, spessore_x, spessore_arco, mat, lati=12):
    """Cornice/ghiera ogivale 3D aggettante attorno a ogni arco della navata (dà profondità e ombre)."""
    hw = larghezza / 2
    pts_in, pts_out = [], []
    for i in range(lati + 1):
        t = i / lati
        ang = math.pi * t
        s = math.sin(ang) ** 0.85
        c = math.cos(ang)
        yi = y_c + hw * c
        zi = imposta + freccia * s
        yo = y_c + (hw + spessore_arco) * c
        zo = imposta + (freccia + spessore_arco) * s
        pts_in.append((yi, zi))
        pts_out.append((yo, zo))
    bm = bmesh.new()
    hx = spessore_x / 2
    for i in range(lati):
        y0i, z0i = pts_in[i]
        y1i, z1i = pts_in[i + 1]
        y0o, z0o = pts_out[i]
        y1o, z1o = pts_out[i + 1]
        vf = [
            bm.verts.new((x_pos + hx, y0i, z0i)),
            bm.verts.new((x_pos + hx, y0o, z0o)),
            bm.verts.new((x_pos + hx, y1o, z1o)),
            bm.verts.new((x_pos + hx, y1i, z1i)),
        ]
        vb = [
            bm.verts.new((x_pos - hx, y0i, z0i)),
            bm.verts.new((x_pos - hx, y0o, z0o)),
            bm.verts.new((x_pos - hx, y1o, z1o)),
            bm.verts.new((x_pos - hx, y1i, z1i)),
        ]
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        bm.faces.new((vf[1], vb[1], vb[2], vf[2]))
        bm.faces.new((vf[3], vb[3], vb[0], vf[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def finestra_gotica(nome, centro, larghezza, altezza, rot_z=0.0, prof=0.30):
    """Monofora gotica 3D incassata: stipiti strombati, davanzale sporgente, ogiva, traversino e vetrata scura."""
    objs = []
    hw = larghezza / 2
    # Vetrata incassata (dietro gli stipiti)
    objs.append(box(nome + "_vetro", (0, -0.02, 0.1), (larghezza - 0.14, 0.06, altezza - 0.15), VETRATA))
    # Stipiti laterali in rilievo profondo
    for sx in (-1, 1):
        objs.append(box(nome + "_stip", (sx * (hw + 0.08), prof * 0.35, -0.05), (0.20, prof, altezza + 0.1), S))
    # Davanzale sporgente inclinato e cornice superiore
    objs.append(box(nome + "_dav", (0, prof * 0.55, -0.22), (larghezza + 0.50, prof + 0.18, 0.22), S))
    # Traversino gotico (divide la vetrata in specchiature)
    objs.append(box(nome + "_mullion_v", (0, prof * 0.18, 0.1), (0.09, 0.10, altezza - 0.1), S))
    objs.append(box(nome + "_mullion_h", (0, prof * 0.18, altezza * 0.55), (larghezza - 0.06, 0.10, 0.09), S))
    # Ogiva scolpita in cima (due conci inclinati a punta ^ verso l'alto)
    for d in (-1, 1):
        og = box(nome + "_og", (0, 0, -0.11), (larghezza * 0.72, prof + 0.08, 0.22), S)
        og.data.transform(Matrix.Translation((d * hw * 0.50, prof * 0.40, altezza + 0.14)) @ Matrix.Rotation(math.radians(d * 38), 4, "Y"))
        objs.append(og)
    m_rot = Matrix.Translation(centro) @ Matrix.Rotation(rot_z, 4, "Z")
    for ob in objs:
        ob.data.transform(m_rot)
    return objs


def volta_crociera_campata(nome, x0, x1, y0, y1, z_imposta, z_lunetta, z_chiave, mat, suddiv=10):
    """Volta a crociera ogivale 3D vista da sotto (normali verso -Z) con costoloni diagonali 3D e chiave di volta."""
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

    # Costoloni diagonali 3D in pietra scolpita (incrociano sulla chiave di volta al centro della campata!)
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

    # Chiave di volta scolpita al centro della crociera
    cilindro(f"{nome}_chiave", ((x0 + x1) / 2, (y0 + y1) / 2, z_chiave - 0.42), 0.42, 0.45, S, lati=12)
    return volta_ob


def arcone_trasversale(nome, y, x_half, z_imposta, z_lunetta, mat, spessore=0.52, lati=12):
    """Arcone trasversale gotico 3D fra due campate della navata centrale."""
    bm = bmesh.new()
    sp, prof = spessore / 2, 0.42
    for i in range(lati):
        t0, t1 = i / lati, (i + 1) / lati
        xa, xb = -x_half + 2 * x_half * t0, -x_half + 2 * x_half * t1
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

# ---------------------------------------------------------------- muri perimetrali laterali (navatelle esterne)
for sx in (-1, 1):
    box(f"muro_lato{sx}", (sx * (XO - T / 2), 0, 0), (T, L, HO), P)
    uv_cubo(box(f"fodera_lato{sx}", (sx * (XO - T - 0.03), 0, 0), (0.06, L_INT, HO - 0.25), INT_FAC), 3.0)
    for y in BAYS:
        # Monofora gotica 3D esterna ed interna
        finestra_gotica(f"fin_lato_{sx}", (sx * (XO + 0.02), y, 3.0), 1.05, 2.7, rot_z=math.radians(-90 * sx), prof=0.28)
        finestra_gotica(f"fin_lato_i_{sx}", (sx * (XO - T - 0.04), y, 3.0), 1.05, 2.7, rot_z=math.radians(90 * sx), prof=0.20)

# ---------------------------------------------------------------- facciata tripartita (foto reali + rilievo scolpito 3D!)
W_FAC_C = 2 * (XC + 0.8)               # 10.6 m
X_FAC_C = W_FAC_C / 2                  # 5.3 m
PORTA_W, PORTA_H = 3.3, 5.1            # apertura rettangolare vera allineata al portone nella foto

# Corpo murario centrale (con apertura vera)
facciata = box("facciata_centrale", (0, YF - T / 2, 0), (W_FAC_C, T, H_FAC_C), INT_FAC)
sottrai(facciata, box("taglio_porta_muro", (0, YF - T / 2, -0.1), (PORTA_W, T + 1.0, PORTA_H + 0.1), O))
uv_cubo(facciata, 3.0)

# Rivestimento fotografico esterno della facciata centrale (con normal map reale!)
fac_foto = box("facciata_foto_centrale", (0, YF + 0.03, 0), (W_FAC_C, 0.05, H_FAC_C), FAC_CENT)
sottrai(fac_foto, box("taglio_porta_foto", (0, YF + 0.03, -0.1), (PORTA_W, 0.6, PORTA_H + 0.1), O))
uv_planare_y(fac_foto, -X_FAC_C, X_FAC_C, 0.0, H_FAC_C, v0=0.075, v1=1.0, inverti_u=True)

# Controfacciata affrescata interna
fod_contro = box("fodera_controfacciata", (0, Y_INT_F - 0.03, 0), (2 * XC - 0.1, 0.06, HC), CONTROFAC)
sottrai(fod_contro, box("taglio_porta_int", (0, Y_INT_F - 0.03, -0.1), (PORTA_W, 0.6, PORTA_H + 0.1), O))
uv_planare_y(fod_contro, -(XC - 0.05), XC - 0.05, 0.0, HC, v0=0.0, v1=1.0, inverti_u=False)

# Gradinata di 3 gradini in pietra davanti al portale maggiore + stipiti profondi del varco
for g in range(3):
    box(f"gradino_portale_{g}", (0, YF + 0.55 + g * 0.32, 0.0), (PORTA_W + 2.6 + g * 0.45, 0.42, 0.14 * (3 - g) / 2.2), S)
for sx in (-1, 1):
    box("stipite_portale", (sx * (PORTA_W / 2 + 0.08), YF - T / 2, 0), (0.18, T + 0.14, PORTA_H), S)
box("architrave_passaggio", (0, YF - T / 2, PORTA_H), (PORTA_W + 0.36, T + 0.14, 0.20), S)

# RILIEVO 3D SCULTOREO DEL PORTALE MAGGIORE:
# 1) Archivolti scolpiti a 2 ordini aggettanti attorno alla lunetta (lasciano visibili gli apostoli e la lunetta!)
anello_3d("archivolto_portale_in", (0, YF + 0.22, 6.2), 2.35, 2.85, 0.34, S, lati=24, ang0=0.0, ang1=math.pi, asse="Y")
anello_3d("archivolto_portale_out", (0, YF + 0.34, 6.2), 2.85, 3.35, 0.50, S, lati=24, ang0=0.0, ang1=math.pi, asse="Y")
for sx in (-1, 1):
    # Piedritti in rilievo sotto gli archivolti
    box("piedritto_in", (sx * 2.60, YF + 0.18, 0.0), (0.50, 0.32, 6.25), S)
    box("piedritto_out", (sx * 3.10, YF + 0.26, 0.0), (0.48, 0.44, 6.25), S)
    # Colonne su leoni stilofori (allineate alla foto u=0.14 e 0.86) + capitelli con leoncini in cima
    x_col = sx * (X_FAC_C * 0.72)      # ±3.82 m
    box("leone_base", (x_col, YF + 0.55, 0.0), (0.72, 1.05, 0.72), S)
    colonna("colonna_portale", (x_col, YF + 0.55, 0.72), 0.21, 6.45, MARMO)
    box("leone_cima", (x_col, YF + 0.55, 7.17), (0.62, 0.85, 0.72), S)
    # Paraste a gradoni che tripartiscono la facciata
    box("parasta_centrale", (sx * (X_FAC_C + 0.16), YF + 0.22, 0), (0.72, 0.54, H_FAC_C), S)
    box("parasta_centrale_base", (sx * (X_FAC_C + 0.16), YF + 0.28, 0), (0.94, 0.68, 1.15), S)

# 2) Protiro a cuspide 3D sopra il portale (proietta un'ombra diagonale netta e scultorea!)
PROT_W, PROT_Z0, PROT_Z1 = 4.30, 8.45, 11.95
prot_ang = math.atan2(PROT_Z1 - PROT_Z0, PROT_W)
prot_len = math.hypot(PROT_W, PROT_Z1 - PROT_Z0)
for sx in (-1, 1):
    falda_p = box(f"protiro_cuspide_{sx}", (0, 0, 0), (prot_len + 0.25, 0.68, 0.30), S)
    falda_p.rotation_euler = (0, -sx * prot_ang, 0)
    falda_p.location = (-sx * PROT_W / 2, YF + 0.36, (PROT_Z0 + PROT_Z1) / 2)
box("protiro_chiave", (0, YF + 0.40, PROT_Z1 - 0.20), (0.62, 0.72, 0.40), S)

# 3) Cornice marcapiano aggettante sotto il rosone (proietta ombra orizzontale forte)
box("cornice_marcapiano", (0, YF + 0.22, 12.10), (W_FAC_C + 0.85, 0.46, 0.28), S)
box("cornice_marcapiano_b", (0, YF + 0.16, 11.87), (W_FAC_C + 0.65, 0.32, 0.23), S)

# 4) ROSONE SCOLPITO 3D A 12 RAGGI (raggi esattamente centrati sull'oculo centrale a z = 14.88 m!)
Z_ROS = 14.88
anello_3d("rosone_ghiera_est", (0, YF + 0.22, Z_ROS), 2.18, 2.75, 0.42, S, lati=36, asse="Y")
anello_3d("rosone_ghiera_int", (0, YF + 0.14, Z_ROS), 1.92, 2.22, 0.26, MARMO, lati=36, asse="Y")
anello_3d("rosone_oculo_centro", (0, YF + 0.18, Z_ROS), 0.24, 0.42, 0.28, MARMO, lati=20, asse="Y")
for k in range(12):
    a = k * math.pi / 6
    r = box(f"rosone_raggio_{k}", (0, 0, 0.38), (0.10, 0.18, 1.58), MARMO)
    r.data.transform(Matrix.Rotation(a, 4, "Y"))
    r.data.transform(Matrix.Translation((0, YF + 0.15, Z_ROS)))

# Ali laterali della facciata (spioventi reali + portali laterali in nicchia 3D con archivolti e oculi 3D!)
ALA_W = XO - X_FAC_C                   # 8.7 m
ALA_X = X_FAC_C + ALA_W / 2            # 9.65 m
H_ALA_IN = HI + 2.1                    # 12.3 m (copre del tutto la falda interna)
H_ALA_OUT = HO + 1.5                   # 9.0 m (copre la falda esterna)

for sx in (-1, 1):
    bm = bmesh.new()
    pts_ala = [(sx * X_FAC_C, 0.0), (sx * (XO + 0.04), 0.0), (sx * (XO + 0.04), H_ALA_OUT), (sx * X_FAC_C, H_ALA_IN)]
    f = bm.faces.new([bm.verts.new((x, YF - T, z)) for x, z in pts_ala])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, T, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_cubo(_mesh_da_bmesh(f"facciata_ala{sx}", bm, INT_FAC), 2.5)

    # Cornice inclinata aggettante + archetti pensili 3D
    dx_a, dz_a = ALA_W, H_ALA_IN - H_ALA_OUT
    lung_a = math.hypot(dx_a, dz_a)
    ang_a = math.atan2(dz_a, dx_a)
    c_ala = box(f"cornice_ala{sx}", (0, 0, 0), (lung_a + 0.65, 0.62, 0.34), S)
    c_ala.rotation_euler = (0, sx * ang_a, 0)
    c_ala.location = (sx * ALA_X, YF + 0.24, (H_ALA_IN + H_ALA_OUT) / 2 - 0.05)
    for k in range(1, 8):
        t = k / 8
        ax = sx * (X_FAC_C + dx_a * t)
        az = H_ALA_IN - dz_a * t - 0.58
        box("archetto_ala", (ax, YF + 0.16, az), (0.34, 0.30, 0.48), S)

    # Parasta d'angolo esterna a gradoni
    box("parasta_angolo", (sx * (XO - 0.22), YF + 0.20, 0), (0.76, 0.50, H_ALA_OUT), S)
    box("parasta_angolo_base", (sx * (XO - 0.22), YF + 0.26, 0), (0.96, 0.64, 1.05), S)

    # Portale laterale fotografico incassato in cornice/archivolto 3D (+X=sx -> porta_sx; -X=dx -> porta_dx)
    px_porta = sx * 9.5
    if sx == 1:
        pw, ph = 3.2, 7.65
        pannello_quad(
            "portale_foto_sx",
            (px_porta + pw / 2, YF + 0.04, 0.0),
            (px_porta - pw / 2, YF + 0.04, 0.0),
            (px_porta - pw / 2, YF + 0.04, ph),
            (px_porta + pw / 2, YF + 0.04, ph),
            PORTA_SX,
        )
        # Ghiera 3D attorno all'oculo in alto di porta_sx (z ~= 6.7 m)
        anello_3d("oculo_sx_3d", (px_porta, YF + 0.16, 6.72), 0.62, 0.94, 0.28, S, lati=24, asse="Y")
    else:
        pw, ph = 3.1, 6.15
        pannello_quad(
            "portale_foto_dx",
            (px_porta + pw / 2, YF + 0.04, 0.0),
            (px_porta - pw / 2, YF + 0.04, 0.0),
            (px_porta - pw / 2, YF + 0.04, ph),
            (px_porta + pw / 2, YF + 0.04, ph),
            PORTA_DX,
            uv_rect=(0.0, 0.11, 1.0, 1.0),
        )
        anello_3d("oculo_dx_3d", (px_porta, YF + 0.18, 7.45), 0.56, 0.92, 0.30, S, lati=24, asse="Y")
        ocv = cilindro("oculo_dx_vetro", (0, 0, -0.06), 0.58, 0.12, VETRATA, lati=20)
        ocv.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        ocv.data.transform(Matrix.Translation((px_porta, YF + 0.06, 7.45)))

    # Stipiti 3D, archivolto 3D e 2 gradini in pietra sul portale laterale
    for d in (-1, 1):
        box("stipite_lat_3d", (px_porta + d * (pw / 2 + 0.06), YF + 0.18, 0.0), (0.28, 0.34, 4.35), S)
    anello_3d("archivolto_lat_3d", (px_porta, YF + 0.20, 4.30), pw / 2 - 0.10, pw / 2 + 0.22, 0.34, S, lati=20, ang0=0.0, ang1=math.pi, asse="Y")
    box("gradino_lat_1", (px_porta, YF + 0.35, 0.0), (pw + 0.7, 0.65, 0.22), S)

    # Fodere interne delle ali della facciata
    uv_cubo(box(f"fodera_ala_i{sx}", (sx * (XC + XI) / 2, Y_INT_F - 0.03, 0), (XI - XC - 0.9, 0.06, HI - 0.25), INT_FAC), 3.0)
    uv_cubo(box(f"fodera_ala_e{sx}", (sx * (XI + XO - T) / 2, Y_INT_F - 0.03, 0), (XO - XI - T - 0.6, 0.06, HO - 0.25), INT_FAC), 3.0)

# Frontone centrale (timpano + cornice aggettante con archetti pensili + croce)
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
for k in range(13):
    box("archetto_facciata", (-X_FAC_C + 0.4 + k * (W_FAC_C - 0.8) / 12, YF + 0.16, H_FAC_C - 0.62), (0.36, 0.28, 0.46), S)
pend = math.atan2(H_FRONT, MEZZA_F)
for sx in (-1, 1):
    c = box("cornice_frontone", (0, 0, 0), (MEZZA_F / math.cos(pend) + 0.15, 0.66, 0.38), S)
    c.rotation_euler = (0, -sx * pend, 0)
    c.location = (-sx * MEZZA_F / 2, YF + 0.24, H_FAC_C + H_FRONT / 2 - 0.06)
    for k in range(1, 7):
        t = k / 7
        box("archetto_frontone", (-sx * MEZZA_F * (1 - t), YF + 0.16, H_FAC_C + H_FRONT * t - 0.74), (0.32, 0.28, 0.44), S)
box("croce_base", (0, YF - T / 2 + 0.12, H_FAC_C + H_FRONT - 0.18), (0.58, 0.52, 0.34), S)
box("croce", (0, YF - T / 2, H_FAC_C + H_FRONT), (0.18, 0.18, 1.85), S)
box("croce_braccio", (0, YF - T / 2, H_FAC_C + H_FRONT + 1.15), (0.95, 0.18, 0.18), S)

# ---------------------------------------------------------------- muro di fondo SCALATO per navata (ZERO sporgenze!)
fondo_c = box("muro_fondo_centrale", (0, YB + T / 2, 0), (2 * (XC + 0.6), T, HC + 0.4), P)
fod_b_c = box("fodera_fondo_centrale", (0, Y_INT_B + 0.03, 0), (2 * XC - 0.1, 0.06, HC), PRESB_S)
for o in (fondo_c, fod_b_c):
    sottrai(o, arco_acuto("taglio_trionfale", (0, YB + T / 2, -0.2), 7.4, 6.8, T + 2.0, O))
uv_planare_y(fod_b_c, -(XC - 0.05), XC - 0.05, 0.0, HC, inverti_u=True)
# Ghiera scolpita attorno all'arco trionfale (sul lato navata)
anello_3d("ghiera_trionfale", (0, Y_INT_B + 0.12, 6.8), 3.65, 4.15, 0.30, S, lati=20, ang0=0.0, ang1=math.pi, asse="Y")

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
    uv_cubo(box(f"fodera_fondo_i{sx}", (sx * (XC + XI) / 2, Y_INT_B + 0.03, 0), (XI - XC - 0.9, 0.06, HI - 0.25), INT_FAC), 3.0)
    # Termina esattamente sul bordo interno di muro_lato (XO - T + 0.02) per evitare facce coplanari/z-fighting!
    w_be = (XO - T + 0.04) - (XI + 0.2)
    box(f"muro_fondo_e{sx}", (sx * ((XI + 0.2) + w_be / 2), YB + T / 2, 0), (w_be, T, HO), P)
    uv_cubo(box(f"fodera_fondo_e{sx}", (sx * (XI + XO - T) / 2, Y_INT_B + 0.03, 0), (XO - XI - T - 0.6, 0.06, HO - 0.25), INT_FAC), 3.0)

# ---------------------------------------------------------------- pareti della navata centrale (3 campate con affreschi VERI)
ARCH_W = 7.4
ARCH_IMP = 4.2
ARCH_FRECCIA = 3.2

for sx in (-1, 1):
    # Struttura muraria spessa 1.0 m (intonaco/pietra caldo negli intradossi degli archi)
    muro_c = box(f"arcata_c{sx}", (sx * XC, 0, 0), (1.0, L_INT, HI), INT_FAC)
    for y in BAYS:
        c = arco_campata("taglio_arco_c", ARCH_W, ARCH_IMP, ARCH_FRECCIA, 2.2, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((sx * XC, y, -0.1)))
        sottrai(muro_c, c)
        # Ghiera 3D in pietra attorno a ogni arco della navata centrale
        ghiera_ogivale_3d(f"ghiera_c_{sx}", sx * (XC - 0.56), y, ARCH_W, ARCH_IMP, ARCH_FRECCIA, 0.22, 0.32, S)
    uv_cubo(muro_c, 3.0)

    # Cleristorio esterno con monofore gotiche 3D incassate + cornicione aggettante sotto il tetto centrale!
    box(f"cleristorio{sx}", (sx * (XC + 0.15), 0, HI), (0.7, L_INT, HC - HI + 0.3), P)
    box(f"cornice_alta_cler{sx}", (sx * (XC + 0.58), 0, HC - 0.05), (0.48, L_INT + 0.4, 0.28), S)
    for y in BAYS:
        finestra_gotica(f"fin_cler_{sx}", (sx * (XC + 0.52), y, HI + 1.4), 1.10, 3.6, rot_z=math.radians(-90 * sx), prof=0.28)
    for y in PIERS_Y:
        # Lesene esterne sul cleristorio allineate ai pilastri (spezzano la parete piatta!)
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

    # Pilastri affrescati sporgenti fra le campate (con modanature scolpite, basi e capitelli a due ordini)
    for y in PIERS_Y:
        pil = box(f"pilastro_int{sx}", (sx * (XC - 0.56), y, 0.55), (0.60, 1.18, 13.65), PILASTRO)
        bm_p = bmesh.new()
        bm_p.from_mesh(pil.data)
        uv_p = bm_p.loops.layers.uv.verify()
        for f_p in bm_p.faces:
            for lp in f_p.loops:
                co = pil.matrix_world @ lp.vert.co
                u = (co.y - (y - 0.6)) / 1.2
                v = 0.22 + (co.z - 0.55) / 13.65 * 0.78
                lp[uv_p].uv = (min(max(u, 0.0), 1.0), min(max(v, 0.22), 1.0))
        bm_p.to_mesh(pil.data)
        bm_p.free()
        # Plinto a gradoni + capitello d'imposta + capitello della crociera
        box("plinto_pilastro", (sx * (XC - 0.1), y, 0), (1.70, 1.85, 0.28), S)
        box("base_pilastro", (sx * (XC - 0.1), y, 0.28), (1.50, 1.65, 0.28), S)
        box("capitello_imposta", (sx * XC, y, ARCH_IMP - 0.35), (1.42, 1.62, 0.38), S)
        box("capitello_volta_a", (sx * (XC - 0.50), y, 13.75), (0.95, 1.45, 0.26), S)
        box("capitello_volta_b", (sx * (XC - 0.50), y, 14.01), (1.10, 1.60, 0.22), S)

    # Arcata fra navatella interna ed esterna
    muro_e = box(f"arcata_e{sx}", (sx * XI, 0, 0), (0.9, L_INT, HO), INT_FAC)
    for y in BAYS:
        c = arco_campata("taglio_arco_e", 7.6, 3.6, 2.2, 2.2, O)
        ruota_z(c, 90)
        c.data.transform(Matrix.Translation((sx * XI, y, -0.1)))
        sottrai(muro_e, c)
    uv_cubo(muro_e, 3.0)
    for y in PIERS_Y:
        box("base_pilastro_e", (sx * XI, y, 0), (1.28, 1.48, 0.48), S)
        box("capitello_e", (sx * XI, y, 3.3), (1.28, 1.48, 0.36), S)

    # Muro sopra l'arcata esterna (con lesene esterne)
    box(f"muro_sopra_arcata{sx}", (sx * (XI + 0.15), 0, HO), (0.65, L_INT, HI - HO), P)
    uv_cubo(box(f"fodera_sopra_arcata{sx}", (sx * (XI - 0.22), 0, HO), (0.06, L_INT, HI - HO - 0.25), INT_FAC), 3.0)

# ---------------------------------------------------------------- volte a crociera 3D con costoloni + tetto cavo!
Z_IMP_V = 14.2
Z_LUN_V = HC                           # 17.0 m
Z_CHI_V = 18.6                         # chiave di volta (100% libera sotto il tetto a capanna cavo!)

for idx, (y0, y1) in enumerate(BAYS_Y):
    volta_crociera_campata(
        f"volta_c{idx + 1}",
        -(XC - 0.48), XC - 0.48,
        y0, y1,
        Z_IMP_V, Z_LUN_V, Z_CHI_V,
        C_VOLTE[idx],
        suddiv=10,
    )

for y in PIERS_Y:
    arcone_trasversale("arcone_navata", y, XC - 0.48, Z_IMP_V, Z_LUN_V, S)

for sx in (-1, 1):
    uv_cubo(box(f"soffitto_i{sx}", (sx * (XC + XI) / 2, 0, HI - 0.25), (XI - XC - 0.7, L_INT, 0.25), VOLTA_PRESB), 6.0)
    uv_cubo(box(f"soffitto_e{sx}", (sx * (XI + XO - T) / 2, 0, HO - 0.25), (XO - XI - T - 0.4, L_INT, 0.25), VOLTA_PRESB), 6.0)
    falda(f"tetto_i{sx}", [(sx * (XC + 0.2), HI), (sx * (XI + 0.65), HI - 0.22), (sx * (XC + 0.2), HI + 1.95)], YB, YF - T, TETTO)
    falda(f"tetto_e{sx}", [(sx * (XI + 0.2), HO), (sx * (XO + 0.55), HO - 0.22), (sx * (XI + 0.2), HO + 1.65)], YB, YF - T, TETTO)

# Tetto a capanna CAVO (nessuna soletta piatta sotto -> si vedono le vere volte a crociera affrescate!)
falda_cava("tetto_centrale", -XC - 1.25, XC + 1.25, HC + 0.15, HC + 5.45, YB - 0.15, YF - T + 0.15, TETTO, spessore=0.35)

# ---------------------------------------------------------------- presbiterio ottagonale (Storie di Santa Caterina)
PC = (0, YB - 5.8)
R_OTT = 6.6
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
    # Lesene d'angolo esterne dell'abside ottagonale + zoccolo e cornice di gronda
    box(f"lesena_ott{k}", (x0, y0, 0), (0.65, 0.65, H_P), S, rot_z=a0)
    box(f"cornice_ott{k}", (mid[0] - math.cos((a0 + a1) / 2) * (-0.75), mid[1] - math.sin((a0 + a1) / 2) * (-0.75), H_P - 0.35), (lato + 1.0, 0.45, 0.32), S, rot_z=ang)
    # Fodera interna affrescata planare
    nx, ny = -math.cos((a0 + a1) / 2), -math.sin((a0 + a1) / 2)
    off = T / 2 + 0.04
    p00 = (x0 + nx * off, y0 + ny * off, 0.0)
    p10 = (x1 + nx * off, y1 + ny * off, 0.0)
    p11 = (x1 + nx * off, y1 + ny * off, H_P)
    p01 = (x0 + nx * off, y0 + ny * off, H_P)
    pannello_quad(f"fodera_ott{k}", p10, p00, p01, p11, PRESB_S if mid[0] >= 0 else PRESB_D)
    if k in (4, 5, 6):
        # Monofore gotiche 3D sul presbiterio (fuori e dentro)
        ang_est = (a0 + a1) / 2 - math.pi / 2
        fx_e, fy_e = mid[0] - nx * (T / 2 + 0.02), mid[1] - ny * (T / 2 + 0.02)
        finestra_gotica(f"fin_ott_est_{k}", (fx_e, fy_e, 6.8), 1.05, 4.1, rot_z=ang_est, prof=0.30)
        fx_i, fy_i = mid[0] + nx * (T / 2 + 0.06), mid[1] + ny * (T / 2 + 0.06)
        finestra_gotica(f"fin_ott_int_{k}", (fx_i, fy_i, 6.8), 1.05, 4.1, rot_z=ang_est + math.pi, prof=0.22)

# Volta stellata ottagonale + copertura ottagonale + pavimento ottagonale (ZERO sporgenze!)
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

tp = cilindro("tetto_presbiterio", (PC[0], PC[1], H_P), R_OTT + 0.95, 5.5, TETTO, lati=8, raggio_alto=0.01)
ruota_z(tp, 22.5, (PC[0], PC[1], 0))
pav_p = cilindro("pavimento_presbiterio", (PC[0], PC[1], -0.13), R_OTT - 0.05, 0.15, PAV, lati=8)
ruota_z(pav_p, 22.5, (PC[0], PC[1], 0))
uv_cubo(pav_p, 2.0)

# Altare maggiore con gradini, paliotto scolpito, pala dorata e candelabri
box("gradini_altare", (PC[0], PC[1] - 0.5, 0.0), (5.0, 3.0, 0.35), MARMO)
box("gradino_altare2", (PC[0], PC[1] - 0.65, 0.35), (4.2, 2.3, 0.25), MARMO)
box("altare", (PC[0], PC[1] - 0.8, 0.6), (3.0, 1.2, 1.1), MARMO)
box("mensa_altare", (PC[0], PC[1] - 0.8, 1.65), (3.25, 1.4, 0.14), MARMO)
box("pala_cornice", (PC[0], PC[1] - 1.55, 1.75), (2.95, 0.26, 3.25), S)
box("pala", (PC[0], PC[1] - 1.48, 1.90), (2.50, 0.18, 2.85), ORO)
MAT_FIAMMA = materiale("fiamma", srgb(255, 200, 90), emissione=srgb(255, 190, 80))
for dx in (-1.2, 1.2):
    cilindro("candelabro", (PC[0] + dx, PC[1] - 0.5, 1.79), 0.05, 0.6, ORO, lati=8)
    sfera("fiamma", (PC[0] + dx, PC[1] - 0.5, 2.46), 0.07, MAT_FIAMMA)

# Sepolcro di Raimondello Orsini del Balzo (sul lato sinistro del presbiterio)
SX, SY = PC[0] + 4.4, PC[1] - 1.4
box("basamento_sepolcro", (SX, SY, 0), (1.6, 3.2, 1.0), MARMO)
for dy in (-1.2, 1.2):
    colonna("colonna_sepolcro", (SX, SY + dy, 1.0), 0.14, 1.4, MARMO, capitello=False)
box("sarcofago", (SX, SY, 2.4), (1.4, 3.0, 1.0), MARMO)
box("gisant", (SX, SY, 3.4), (0.6, 2.0, 0.35), MARMO)
sfera("gisant_testa", (SX, SY + 1.0, 3.85), 0.2, MARMO)
ghiera = arco_acuto("baldacchino", (SX, SY, 3.8), 3.2, 1.0, 1.6, S)
ruota_z(ghiera, 90, (SX, SY, 0))

# ---------------------------------------------------------------- panche scolpite in noce scuro
for row in range(8):
    y = 12.5 - row * 3.1
    for sx in (-1, 1):
        cx = sx * 2.15
        box("panca_seduta", (cx, y, 0.44), (3.1, 0.44, 0.07), LEGNO_P)
        box("panca_schienale", (cx, y - 0.21, 0.46), (3.1, 0.06, 0.52), LEGNO_P)
        box("panca_cimasa", (cx, y - 0.21, 0.96), (3.18, 0.10, 0.06), LEGNO_P)
        box("panca_inginocchiatoio", (cx, y + 0.32, 0.14), (2.95, 0.18, 0.05), LEGNO_P)
        for dx in (-1.50, 0.0, 1.50):
            box("panca_fianco", (cx + dx, y - 0.02, 0.0), (0.09, 0.54, 0.94 if dx != 0 else 0.44), LEGNO_P)

# ---------------------------------------------------------------- dettagli esterni (zoccolo, contrafforti a gradoni, cornici)
for sx in (-1, 1):
    box("zoccolo_lato", (sx * (XO + 0.14), 0, 0), (0.34, L, 0.95), S)
    box("zoccolo_fac_est", (sx * 12.6, YF + 0.12, 0), (2.8, 0.28, 0.72), S)
    box("zoccolo_fac_int", (sx * 6.5, YF + 0.12, 0), (2.4, 0.28, 0.72), S)

for sx in (-1, 1):
    # Contrafforti a due gradoni con cappuccio inclinato
    for y in (YF - 1.8, PIERS_Y[0], PIERS_Y[1], YB + 1.4):
        box("contrafforte_base", (sx * (XO + 0.46), y, 0), (1.08, 1.28, 1.6), S)
        box("contrafforte", (sx * (XO + 0.36), y, 1.6), (0.86, 1.08, HO - 2.7), S)
        falda(
            "contrafforte_cappuccio",
            [(sx * (XO - 0.08), HO - 1.1), (sx * (XO + 0.80), HO - 1.1), (sx * (XO - 0.08), HO - 0.45)],
            y - 0.56, y + 0.56, S,
        )
    # Archetti pensili e cornici di gronda aggettanti
    n = int((L - 2.0) / 1.35)
    for k in range(n + 1):
        y = YB + 1.0 + k * (L - 2.0) / n
        box("archetto_gronda", (sx * (XO + 0.16), y, HO - 0.78), (0.32, 0.45, 0.58), S)
        box("archetto_cleristorio", (sx * (XI + 0.56), y, HI - 0.68), (0.30, 0.45, 0.48), S)
    box("cornice_gronda", (sx * (XO + 0.26), 0, HO - 0.22), (0.58, L + 0.5, 0.26), S)
    box("cornice_cleristorio", (sx * (XI + 0.62), 0, HI - 0.20), (0.52, L_INT, 0.24), S)

# UV automatiche su tutte le pietre, marmi, legni e coppi (così NESSUN elemento scolpito resta senza texture!)
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o.data.materials:
        m0 = o.data.materials[0]
        if m0 == P:
            uv_cubo(o, 2.5)
        elif m0 == S:
            uv_cubo(o, 2.0)
        elif m0 == TETTO:
            uv_cubo(o, 3.0)
        elif m0 in (MARMO, LEGNO_P):
            uv_cubo(o, 1.8)

# ---------------------------------------------------------------- luci calde (convertite da LandmarkBuilder in Unity)
for i, y in enumerate(BAYS):
    luce(f"navata{i}", (0, y, 7.2))
    luce(f"navata_volta{i}", (0, y, 13.8))
    luce(f"navatella_s{i}", ((XC + XI) / 2, y, 5.2))
    luce(f"navatella_d{i}", (-(XC + XI) / 2, y, 5.2))
luce("presbiterio", (PC[0], PC[1], 8.2))
luce("presbiterio_alto", (PC[0], PC[1], 13.2))
luce("altare", (PC[0], PC[1] - 0.5, 4.2))

# ---------------------------------------------------------------- esportazione + anteprime con luce radente & chiaroscuro
esporta("galatina_santa_caterina", anteprima=False)

scena = bpy.context.scene
scena.render.engine = "CYCLES"
scena.cycles.samples = 56
scena.cycles.use_denoising = False
scena.cycles.device = "CPU"
# Color management cinematografico per sfumature ricche (niente grigi piatti!)
scena.view_settings.view_transform = "AgX"
try:
    scena.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scena.view_settings.exposure = 0.0

# Terreno pavimentato caldo (basolato di Piazza Orsini, naturale senza scacchiera)
bpy.ops.mesh.primitive_plane_add(size=240, location=(0, 0, -0.02))
terreno = bpy.context.object
terreno.data.materials.append(mat_rilievo("piazza_terreno", "pietra_leccese.png", 0.82, 0.96, forza_norm=0.55, ao_forza=0.45, ao_dist=3.0, tinta=(0.74, 0.67, 0.58)))
uv_cubo(terreno, 5.5)

# Luce solare radente pomeridiana mediterranea (ombre lunghe che scolpiscono archivolti, rosone e contrafforti!)
sole = bpy.data.objects.new("Sole", bpy.data.lights.new("Sole", "SUN"))
scena.collection.objects.link(sole)
sole.rotation_euler = (math.radians(58), math.radians(12), math.radians(-38))
sole.data.energy = 4.6
sole.data.angle = math.radians(1.2)
sole.data.color = (1.0, 0.93, 0.80)

# Cielo fisico Nishita (luce azzurra calda naturale sulle ombre -> sfumature autentiche!)
mondo = bpy.data.worlds.new("CieloSalento")
mondo.use_nodes = True
wn = mondo.node_tree.nodes
wl = mondo.node_tree.links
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

# 1) Anteprima ufficiale ESTERNO 3/4 (luce radente sulla facciata e sul fianco)
cam.location = (34.0, YF + 44.0, 18.0)
cam.rotation_euler = (Vector((0.0, 1.5, 9.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 38
scena.render.resolution_x, scena.render.resolution_y = 800, 960
os.makedirs(CARTELLA_ANTEPRIME, exist_ok=True)
scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, "galatina_santa_caterina.png")
bpy.ops.render.render(write_still=True)
print("ANTEPRIMA", scena.render.filepath)

# Luci interne a chiaroscuro caldo (pochi punti mirati caldi + luce radente dal portale, niente luce piatta!)
for o in list(scena.objects):
    if o.name.startswith("luce_"):
        L_ = bpy.data.objects.new("pl_" + o.name, bpy.data.lights.new("pl", "POINT"))
        if "volta" in o.name or "alto" in o.name:
            L_.data.energy = 850
            L_.data.color = (1.0, 0.84, 0.58)
        elif "altare" in o.name:
            L_.data.energy = 520
            L_.data.color = (1.0, 0.78, 0.42)
        elif "navatella" in o.name:
            L_.data.energy = 260
            L_.data.color = (1.0, 0.80, 0.52)
        else:
            L_.data.energy = 680
            L_.data.color = (1.0, 0.85, 0.60)
        L_.data.shadow_soft_size = 0.85
        L_.location = o.location
        scena.collection.objects.link(L_)

# 2) Anteprima ufficiale INTERNO (navata centrale -> volte a crociera, costoloni, affreschi e presbiterio!)
scena.view_settings.exposure = 0.35
cam.location = (0.0, Y_INT_F - 2.4, 2.6)
cam.rotation_euler = (Vector((0.0, YB - 4.0, 8.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 19
scena.render.resolution_x, scena.render.resolution_y = 960, 768
scena.render.filepath = os.path.join(CARTELLA_ANTEPRIME, "galatina_santa_caterina_interno.png")
bpy.ops.render.render(write_still=True)
print("ANTEPRIMA", scena.render.filepath)

# 3) Anteprime di controllo QA opzionali (retro, facciata ravvicinata, controfacciata)
qa_dir = os.environ.get("QA_DIR")
if qa_dir:
    os.makedirs(qa_dir, exist_ok=True)
    scena.view_settings.exposure = 0.0
    # Retro 3/4
    cam.location = (-34.0, YB - 34.0, 19.0)
    cam.rotation_euler = (Vector((0, -8, 8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 35
    scena.render.resolution_x, scena.render.resolution_y = 800, 600
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_retro.png")
    bpy.ops.render.render(write_still=True)

    # Facciata ravvicinata leggermente di tre quarti (mostra il rilievo 3D del protiro, archivolti e rosone!)
    cam.location = (8.5, YF + 23.0, 8.8)
    cam.rotation_euler = (Vector((0, YF, 9.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 28
    scena.render.resolution_x, scena.render.resolution_y = 840, 840
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_facciata.png")
    bpy.ops.render.render(write_still=True)

    # Interno verso la controfacciata
    scena.view_settings.exposure = 0.35
    cam.location = (0.0, YB + 6.5, 2.8)
    cam.rotation_euler = (Vector((0.0, Y_INT_F, 8.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 19
    scena.render.resolution_x, scena.render.resolution_y = 840, 672
    scena.render.filepath = os.path.join(qa_dir, "sc_qa_controfacciata.png")
    bpy.ops.render.render(write_still=True)
