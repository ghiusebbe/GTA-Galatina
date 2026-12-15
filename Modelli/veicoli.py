"""
Veicoli modulari del Salento scolpiti in Blender (superfici curve ad alta densità + passaruota booleani + parti modulari).

Architettura MODULARE:
  1) I parametri di ogni mezzo stanno in Modelli/veicoli_modelli.json (modificabili senza toccare Python).
  2) Ogni FBX esportato contiene sotto-oggetti separati e nominati, così si possono modificare in Blender
     o attivare/scambiare a runtime in Unity (Officina Don Mimmo / VehicleCustomizer.cs):
       - Scocca, DettagliScocca, Abitacolo, Interni, ParaurtiAnt, ParaurtiPost, Mascherina, FariAnt, FariPost, Specchietti, Scarico
       - Ruota0..3 (pneumatico arrotondato 24-seg + cerchio 3D + disco freno + pinza rossa)
       - Mod_* (varianti di serie: Mod_Spoiler, Mod_BarreTetto, Mod_Fascia, Mod_Taxi, Mod_Lampeggiante, Mod_Rollbar...)
       - Mod_Opt_* (parti tuning opzionali: Mod_Opt_Spoiler, Mod_Opt_Minigonne, Mod_Opt_PresaAria)

Uso:
  blender -b --python Modelli/veicoli.py                 # esporta tutti gli FBX della "mappa"
  blender -b --python Modelli/veicoli.py -- 516 410      # esporta solo alcuni id
  blender -b --python Modelli/veicoli.py -- scheda 516   # fianco, davanti e dietro di alcuni id (controllo forme)
  blender -b --python Modelli/veicoli.py -- studio       # render Cycles ravvicinato (fronte + retro)
  blender -b --python Modelli/veicoli.py -- anteprima    # flotta completa: Docs/Salento/veicoli_anteprima.png
  blender -b --python Modelli/veicoli.py -- primopiano   # primi piani: Docs/Salento/veicoli_primi_piani.png
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
CONFIG_PATH = os.path.join(HERE, "veicoli_modelli.json")

with open(CONFIG_PATH, encoding="utf-8") as _f:
    _CFG = json.load(_f)
ARCHETIPI = _CFG["archetipi"]


def _risolvi(nome, visti=()):
    """un archetipo con "base" copia quello e cambia solo le voci scritte."""
    cfg = ARCHETIPI[nome]
    if "base" not in cfg:
        return cfg
    if nome in visti:
        raise ValueError(f"veicoli_modelli.json: 'base' in cerchio su {nome}")
    out = dict(_risolvi(cfg["base"], visti + (nome,)))
    out.update({k: v for k, v in cfg.items() if k != "base"})
    return out


ARCHETIPI = {k: _risolvi(k) for k in ARCHETIPI}
MAPPA = _CFG["mappa"]

# Colori extra automotive (compatibili con kit.COLORS e Looks.PolishVehicle in Unity)
EXTRA_COLORS = {
    "interni": (0.06, 0.06, 0.07),
    "pinza_rossa": (0.74, 0.07, 0.06),
    "disco_freno": (0.60, 0.61, 0.64),
    "retromarcia": (0.95, 0.97, 1.00),
    "luce_blu": (0.10, 0.36, 0.96),
    "griglia_nera": (0.04, 0.04, 0.05),
    "blu_cc": (0.03, 0.05, 0.14),            # livrea carabinieri
    "rosso_cc": (0.72, 0.06, 0.05),
    "azzurro_ps": (0.22, 0.52, 0.78),        # livrea polizia
    "giallo_taxi": (0.93, 0.72, 0.08),
    "valigia_cuoio": (0.48, 0.31, 0.17),     # bagagli sul tetto
    "valigia_rossa": (0.62, 0.15, 0.13),
    "valigia_verde": (0.22, 0.38, 0.30),
}
for _k, _v in EXTRA_COLORS.items():
    kit.COLORS.setdefault(_k, _v)


# ---- materiali automotive PBR & costruzione modulare --------------------------------------------
def _materiale_auto(base_name, suffix=""):
    nome = base_name + (f".{suffix}" if suffix else "")
    m = bpy.data.materials.new(nome)
    col = kit.COLORS.get(base_name, (0.5, 0.5, 0.5))
    m.diffuse_color = (*col, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    if base_name in ("vernice", "bianco_auto", "verde_fse"):
        bsdf.inputs["Metallic"].default_value = 0.28
        bsdf.inputs["Roughness"].default_value = 0.19
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.90
            bsdf.inputs["Coat Roughness"].default_value = 0.05
    elif base_name == "vetro_auto":
        bsdf.inputs["Base Color"].default_value = (0.04, 0.07, 0.10, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.22
        bsdf.inputs["Roughness"].default_value = 0.03
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 1.0
            bsdf.inputs["Coat Roughness"].default_value = 0.02
    elif base_name in ("cerchione", "cromo", "disco_freno"):
        bsdf.inputs["Metallic"].default_value = 0.90
        bsdf.inputs["Roughness"].default_value = 0.16 if base_name != "disco_freno" else 0.30
    elif base_name == "ferro":
        bsdf.inputs["Metallic"].default_value = 0.72
        bsdf.inputs["Roughness"].default_value = 0.36
    elif base_name in ("gomma", "plastica", "griglia_nera", "interni", "telone"):
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.78 if base_name != "plastica" else 0.52
    elif base_name == "pinza_rossa":
        bsdf.inputs["Metallic"].default_value = 0.38
        bsdf.inputs["Roughness"].default_value = 0.26
    elif base_name in ("fanale", "fanale_rosso", "freccia", "retromarcia", "luce_blu"):
        bsdf.inputs["Roughness"].default_value = 0.08
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.85
            bsdf.inputs["Coat Roughness"].default_value = 0.04
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.70 if base_name in ("fanale", "luce_blu") else 0.38
    else:
        bsdf.inputs["Roughness"].default_value = 0.65
    return m


def _finalizza_mesh(ob, suffix, bevel=0.0, split_angle=44.0):
    """Applica eventuale Bevel, edge-split pulito per Unity e materiali PBR automotive."""
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    if bevel > 0.0:
        bv = ob.modifiers.new("bv", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(34)
        bpy.ops.object.modifier_apply(modifier=bv.name)

    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    thresh = math.radians(split_angle)
    sharp = [
        e for e in bm.edges
        if len(e.link_faces) == 2 and (
            e.link_faces[0].material_index != e.link_faces[1].material_index
            or e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > thresh
        )
    ]
    if sharp:
        bmesh.ops.split_edges(bm, edges=sharp)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.update()

    for idx, old_m in enumerate(list(me.materials)):
        base = old_m.name.split(".")[0]
        me.materials[idx] = _materiale_auto(base, suffix)
    return ob


def build_part(name, bevel=0.0, split_angle=44.0):
    """Costruisce un singolo modulo nominato da kit.parts (ritorna None se vuoto)."""
    if not kit.parts:
        return None
    ob = kit.build(name)
    return _finalizza_mesh(ob, name, bevel=bevel, split_angle=split_angle)


def _crea_cilindro_taglio(x, z, r, d0, d1, seg=32):
    """Cilindro booleano orientato lungo l'asse delle ruote."""
    bm = bmesh.new()
    pts_a = [kit.P(x + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg), d0) for i in range(seg)]
    pts_b = [kit.P(x + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg), d1) for i in range(seg)]
    va = [bm.verts.new(p) for p in pts_a]
    vb = [bm.verts.new(p) for p in pts_b]
    bm.faces.new(list(reversed(va)))
    bm.faces.new(vb)
    for i in range(seg):
        i1 = (i + 1) % seg
        bm.faces.new((va[i], va[i1], vb[i1], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_cut")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("_cut", me)
    kit.collection().objects.link(ob)
    return ob


def taglia_passaruota(ob, wheel_xs, r, W, depth=0.40, extra_r=0.055):
    """Scava VERI vani passaruota circolari dentro la scocca (zero lamiera che taglia le gomme!)."""
    if ob is None:
        return
    bpy.context.view_layer.objects.active = ob
    for wx in wheel_xs:
        for s in (1, -1):
            d0, d1 = sorted((s * (W / 2 + 0.25), s * (W / 2 - depth)))
            cut = _crea_cilindro_taglio(wx, r + 0.025, r + extra_r, d0, d1, seg=32)
            mod = ob.modifiers.new("cut_w", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "EXACT"
            mod.object = cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut, do_unlink=True)
    _pulisci_dopo_taglio(ob)


def _pulisci_dopo_taglio(ob):
    me = ob.data
    for i in reversed(range(len(me.materials))):     # il booleano lascia uno slot vuoto (Blender 5)
        if me.materials[i] is None:
            me.materials.pop(index=i)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    thresh = math.radians(44.0)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and (
        e.link_faces[0].material_index != e.link_faces[1].material_index
        or e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > thresh)]
    if sharp:
        bmesh.ops.split_edges(bm, edges=sharp)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.update()


def scava_abitacolo(ob, scatole, mat="interni"):
    """Scava l'abitacolo dentro la scocca piena: ogni scatola (x0, x1, z0, z1, d0, d1) viene tolta e le pareti
    del taglio prendono il colore degli interni. Serve per sportelli che si aprono e vetri che si rompono."""
    if ob is None or not scatole:
        return
    bpy.context.view_layer.objects.active = ob
    bm = bmesh.new()                                  # ricuce gli spigoli separati: il booleano vuole un solido chiuso
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00002)
    bm.to_mesh(ob.data)
    bm.free()
    m_int = _materiale_auto(mat, ob.name)
    ob.data.materials.append(m_int)
    for x0, x1, z0, z1, d0, d1 in scatole:
        if x1 - x0 < 0.05 or z1 - z0 < 0.05:
            continue
        bm = bmesh.new()
        vv = [bm.verts.new(kit.P(x, z, d)) for x in (x0, x1) for z in (z0, z1) for d in (d0, d1)]
        for a, b, c, d_ in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new((vv[a], vv[b], vv[c], vv[d_]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("_tub")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m_int)
        cut = bpy.data.objects.new("_tub", me)
        kit.collection().objects.link(cut)
        mod = ob.modifiers.new("tub", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        if hasattr(mod, "material_mode"):
            mod.material_mode = "TRANSFER"
        mod.object = cut
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut, do_unlink=True)
    _pulisci_dopo_taglio(ob)


def dai_alle_porte(ob, porte, z_min, z_max, sporgenza=0.16):
    """Stacca da un pezzo (modanature, fasce, strisce delle livree) i tratti che stanno sugli sportelli e li
    affida allo sportello giusto, così si aprono insieme a lui. porte = [(n, s, xa, xb, d_min)]."""
    if ob is None:
        return []
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    piani = sorted({round(v, 4) for _, _, xa, xb, _ in porte for v in (xa, xb)})
    for xp in piani:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=kit.P(xp, 0, 0),
                               plane_no=(kit.frame[2], kit.frame[3], 0.0), dist=0.0005)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z_min),
                           plane_no=(0, 0, 1), dist=0.0005)
    bm.to_mesh(me)
    bm.free()
    nuovi = []
    for n, s, xa, xb, d_min in porte:
        bm = bmesh.new()
        bm.from_mesh(me)
        scelte = []
        for f in bm.faces:
            c = f.calc_center_median()
            x, d, z = c.x, -c.y, c.z           # kit.P con il riquadro di base: (x, -d, z)
            if xa < x < xb and z_min < z < z_max and d_min - 0.03 < s * d < d_min + sporgenza:
                scelte.append(f)
        if not scelte:
            bm.free()
            continue
        bm2 = bm.copy()
        tieni = {f.index for f in scelte}
        bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in tieni], context="FACES")
        bmesh.ops.delete(bm, geom=scelte, context="FACES")
        bm.to_mesh(me)
        bm.free()
        me2 = bpy.data.meshes.new(f"{ob.name}_P{n}")
        bm2.to_mesh(me2)
        bm2.free()
        for m in me.materials:
            me2.materials.append(m)
        o2 = bpy.data.objects.new(f"{ob.name}_P{n}", me2)
        o2["genitore"] = f"Porta{n}"
        kit.collection().objects.link(o2)
        nuovi.append(o2)
    me.update()
    return nuovi



# ---- geometria matematica curva (spline monotona + loft 3D + archi saldati continui) ------------
def interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6)
    return pts[-1][1]


def interp_smooth(pts, x):
    """Spline cubica Hermite monotona (Fritsch-Carlson): curve organiche C1 senza overshoot!"""
    n = len(pts)
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    d = [(ys[i + 1] - ys[i]) / max(xs[i + 1] - xs[i], 1e-6) for i in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0]
    m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0.0:
            m[i] = 0.0
        else:
            m[i] = 0.5 * (d[i - 1] + d[i])
    for i in range(n - 1):
        if abs(d[i]) < 1e-9:
            m[i] = m[i + 1] = 0.0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9.0:
                tau = 3.0 / math.sqrt(s)
                m[i] *= tau
                m[i + 1] *= tau
    for i in range(n - 1):
        if x <= xs[i + 1]:
            h = max(xs[i + 1] - xs[i], 1e-6)
            t = (x - xs[i]) / h
            t2, t3 = t * t, t * t * t
            return ((2 * t3 - 3 * t2 + 1) * ys[i]
                    + (t3 - 2 * t2 + t) * h * m[i]
                    + (-2 * t3 + 3 * t2) * ys[i + 1]
                    + (t3 - t2) * h * m[i + 1])
    return ys[-1]


def linspace(a, b, n):
    if n <= 1:
        return [a]
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def specchia(half):
    return half + [(-d, z) for d, z in reversed(half[1:-1])]


def loft(mat, stations, cap_start=True, cap_end=True):
    """Loft planare standard: stations = [(x, [(d, z), ...]), ...]."""
    n = len(stations[0][1])
    v, f = [], []
    for x, ring in stations:
        v += [kit.P(x, z, d) for d, z in ring]
    for i in range(len(stations) - 1):
        a, b = i * n, (i + 1) * n
        f += [[a + j, a + (j + 1) % n, b + (j + 1) % n, b + j] for j in range(n)]
    if cap_start:
        f.append(list(range(n))[::-1])
    if cap_end:
        f.append(list(range((len(stations) - 1) * n, len(stations) * n)))
    kit.add(mat, v, f)


def loft_3d(mat, rings, cap_start=True, cap_end=True):
    """Loft 3D curvo: ogni anello contiene punti espliciti (x, d, z) per muso/coda bombati!"""
    n = len(rings[0])
    v, f = [], []
    for ring in rings:
        v += [kit.P(x, z, d) for x, d, z in ring]
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        f += [[a + j, a + (j + 1) % n, b + (j + 1) % n, b + j] for j in range(n)]
    if cap_start:
        f.append(list(range(n))[::-1])
    if cap_end:
        f.append(list(range((len(rings) - 1) * n, len(rings) * n)))
    kit.add(mat, v, f)


def arco_continuo(mat, cx, cz, r_in, r_out, d0, d1, n=26, t0=0.0, t1=math.pi, crown=0.012):
    """Parafango/bordino passaruota CONTINUO saldato (singola mesh quad liscia, zero segmenti bruco!)."""
    d_lo, d_hi = sorted((d0, d1))
    dm = (d_lo + d_hi) * 0.5
    hd = (d_hi - d_lo) * 0.5
    # Sezione trasversale morbida ad 8 punti (chiusa, con bordo esterno leggermente bombato)
    prof = [
        (r_in, d_lo),
        (r_out - crown * 0.6, d_lo),
        (r_out + crown * 0.4, d_lo + hd * 0.25),
        (r_out + crown, dm),
        (r_out + crown * 0.4, d_hi - hd * 0.25),
        (r_out - crown * 0.6, d_hi),
        (r_in, d_hi),
        (r_in, dm),
    ]
    rings = []
    for i in range(n + 1):
        th = t0 + (t1 - t0) * i / n
        ct, st = math.cos(th), math.sin(th)
        rings.append([(cx + rr * ct, dd, cz + rr * st) for rr, dd in prof])
    loft_3d(mat, rings, cap_start=True, cap_end=True)


def fascia_curva(mat, x_fn, d_a, d_b, z0, z1, spessore, sgn_x=1, seg=10):
    """Pannello 3D curvo (faro, mascherina, cornice, fanale) che segue esattamente la curva x_fn(d)!"""
    ds = linspace(d_a, d_b, seg + 1)
    # Ordina da d crescente così le normali restano sempre coerenti
    if ds[0] > ds[-1]:
        ds = list(reversed(ds))
    rings = []
    for d in ds:
        xb = x_fn(d)
        xf = xb + sgn_x * spessore
        x_in, x_out = (xb, xf) if sgn_x > 0 else (xf, xb)
        zm = (z0 + z1) * 0.5
        hz = (z1 - z0) * 0.5
        # Sezione morbida a 6 punti sul profilo verticale
        rings.append([
            (x_in, d, z0),
            (x_out, d, z0 + hz * 0.14),
            (x_out + sgn_x * spessore * 0.12, d, zm),
            (x_out, d, z1 - hz * 0.14),
            (x_in, d, z1),
        ])
    loft_3d(mat, rings, cap_start=True, cap_end=True)


def montante_curvo(mat, p0, p1, rx, rd, seg_len=6):
    """Montante automobilistico scolpito a sezione ovale (ancorato dentro scocca e tetto!)."""
    rings = []
    for i in range(seg_len + 1):
        t = i / seg_len
        x = p0[0] + (p1[0] - p0[0]) * t
        d = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t
        # Leggera bombatura centrale coerente col vetro
        d += (1 if d >= 0 else -1) * 0.018 * math.sin(math.pi * t)
        ring = []
        for k in range(10):
            a = 2.0 * math.pi * k / 10
            ring.append((x + rx * math.cos(a), d + rd * math.sin(a), z))
        rings.append(ring)
    loft_3d(mat, rings, cap_start=True, cap_end=True)


# ---- RUOTE 3D SCOLPITE (pneumatico morbido 24-seg + cerchio + disco freno + pinza rossa!) -------
def _ruota_3d(x, z, r, d_center, tw, stile="lega5", mat_cerchio="cerchione", seg=16, lato_esterno=None):
    s = lato_esterno if lato_esterno is not None else (1 if d_center >= 0 else -1)
    hw = tw / 2.0
    r_rim = r * 0.64
    r_sh = r * 0.92
    prof = [
        (r_rim, -hw * 0.84),
        (r_rim * 1.12, -hw * 0.98),
        (r_sh, -hw),
        (r * 0.992, -hw * 0.72),
        (r, 0.0),
        (r * 0.992, hw * 0.72),
        (r_sh, hw),
        (r_rim * 1.12, hw * 0.98),
        (r_rim, hw * 0.84),
    ]
    v, f = [], []
    np_ = len(prof)
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        for rr, dd in prof:
            v.append(kit.P(x + rr * ca, z + rr * sa, d_center + dd))
    for i in range(seg):
        i1 = (i + 1) % seg
        for j in range(np_):
            j1 = (j + 1) % np_
            f.append([i * np_ + j, i1 * np_ + j, i1 * np_ + j1, i * np_ + j1])
    kit.add("gomma", v, f)

    # Disco freno metallico + pinza rossa sportiva
    kit.disc("disco_freno", x, z, r_rim * 0.78, d_center - hw * 0.24, d_center + hw * 0.24, seg=12)
    d_cal0, d_cal1 = sorted((d_center + s * hw * 0.12, d_center + s * hw * 0.40))
    kit.box("pinza_rossa", x - r_rim * 0.68, x - r_rim * 0.36, z + r_rim * 0.05, z + r_rim * 0.45, d_cal0, d_cal1)

    # Canale esterno cerchio concavo
    d_out = d_center + s * hw * 0.90
    d_in = d_center + s * hw * 0.36
    d0, d1 = sorted((d_in, d_out))
    out_pts = kit.arc_pts(x, z, r_rim * 1.03, r_rim * 1.03, 0, 2 * math.pi, seg)[:-1]
    in_pts = kit.arc_pts(x, z, r_rim * 0.85, r_rim * 0.85, 0, 2 * math.pi, seg)[:-1]
    vr, fr = [], []
    for px, pz in out_pts:
        vr.extend((kit.P(px, pz, d0), kit.P(px, pz, d1)))
    for px, pz in in_pts:
        vr.extend((kit.P(px, pz, d0), kit.P(px, pz, d1)))
    o_in = 2 * seg
    for i in range(seg):
        i1 = (i + 1) % seg
        fr.append([2 * i + 1, 2 * i1 + 1, o_in + 2 * i1 + 1, o_in + 2 * i + 1])
        fr.append([2 * i, o_in + 2 * i, o_in + 2 * i1, 2 * i1])
        fr.append([2 * i, 2 * i1, 2 * i1 + 1, 2 * i + 1])
        fr.append([o_in + 2 * i, o_in + 2 * i + 1, o_in + 2 * i1 + 1, o_in + 2 * i1])
    kit.add(mat_cerchio, vr, fr)

    d_hub = d_center + s * hw * 0.72
    if stile == "acciaio":
        kit.disc(mat_cerchio, x, z, r_rim * 0.86, *sorted((d_in, d_hub)), seg=16)
        kit.ball("cromo", x, z, d_hub + s * 0.015, r_rim * 0.36, seg=8)
    elif stile == "sport":
        kit.disc("cromo", x, z, r_rim * 0.25, *sorted((d_in, d_hub + s * 0.03)), seg=14)
        for k in range(5):
            a0 = 2.0 * math.pi * k / 5
            for da in (-0.18, 0.18):
                a1 = a0 + da
                p0 = (x + r_rim * 0.18 * math.cos(a0), z + r_rim * 0.18 * math.sin(a0), d_hub)
                p1 = (x + r_rim * 0.88 * math.cos(a1), z + r_rim * 0.88 * math.sin(a1), d_out - s * 0.015)
                kit.tube(mat_cerchio, p0, p1, r_rim * 0.085, r_rim * 0.065, seg=6)
    else:
        n_sp = 8 if stile == "lega8" else 5
        kit.disc("cromo", x, z, r_rim * 0.26, *sorted((d_in, d_hub + s * 0.025)), seg=14)
        for k in range(n_sp):
            a = 2.0 * math.pi * k / n_sp
            p0 = (x + r_rim * 0.16 * math.cos(a), z + r_rim * 0.16 * math.sin(a), d_hub)
            p1 = (x + r_rim * 0.88 * math.cos(a), z + r_rim * 0.88 * math.sin(a), d_out - s * 0.015)
            kit.tube(mat_cerchio, p0, p1, r_rim * 0.11, r_rim * 0.085, seg=6)


def crea_ruote(W, r, xf, xr, tw=0.23, inset=-0.005, pairs=None, stile="lega5", mat_cerchio="cerchione"):
    if pairs is None:
        d = W / 2 - inset - tw / 2
        pairs = [(xf, d), (xf, -d), (xr, d), (xr, -d)]
    out = []
    for i, (x, d) in enumerate(pairs):
        _ruota_3d(x, r, r, d, tw, stile=stile, mat_cerchio=mat_cerchio)
        out.append(build_part("Ruota%d" % i, split_angle=55.0))
    return out


# ---- MODULI COMUNI SCOLPITI (curvi ed esatti senza ritiro Subsurf!) -----------------------------
def _paraurti_curvo(mat, x_end, sgn, hw_fn, bow_mag, z0, z1, wrap=0.38, out_x=0.055, out_d=0.032, presa_aria=False):
    """Paraurti scolpito avvolgente che segue la bombatura bow_mag di muso/coda (zero spigoli cubici!)."""
    ts = linspace(0.0, 1.0, 11)
    rings = []
    zc, hz = (z0 + z1) * 0.5, (z1 - z0) * 0.5
    for t in ts:
        x_base = (x_end - sgn * wrap) + sgn * (wrap + out_x) * t
        h_raw = hw_fn(min(max(x_base, -10.0), 10.0)) + out_d
        if t > 0.82:
            u = (t - 0.82) / 0.18
            h = h_raw * (1.0 - 0.18 * (u * u))
        else:
            h = h_raw
        half = [
            (0.0, z0),
            (h * 0.72, z0),
            (h * 0.94, z0 + hz * 0.18),
            (h, z0 + hz * 0.48),
            (h + 0.012, zc),
            (h, z1 - hz * 0.40),
            (h * 0.92, z1 - hz * 0.12),
            (h * 0.74, z1),
            (0.0, z1),
        ]
        ring = []
        # Curva l'estremità anteriore/posteriore in modo esattamente coerente con la scocca!
        bow_f = bow_mag * (t ** 1.6)
        for d, z in specchia(half):
            frac = abs(d) / max(h, 0.15)
            dx = -sgn * bow_f * (frac * frac)
            ring.append((x_base + dx, d, z))
        rings.append(ring)
    if sgn < 0:
        rings.reverse()
    loft_3d(mat, rings, cap_start=True, cap_end=True)

    hn = hw_fn(x_end) + out_d

    def x_front(d):
        frac = min(1.0, abs(d) / max(hn, 0.15))
        return x_end + sgn * out_x - sgn * bow_mag * (frac * frac)

    if presa_aria:
        # Presa d'aria inferiore curva + listelli + coppia fendinebbia tondi con anello cromato!
        fascia_curva("griglia_nera", lambda d: x_front(d) - sgn * 0.018, -hn * 0.48, hn * 0.48,
                     z0 + 0.025, z0 + (z1 - z0) * 0.56, 0.026, sgn_x=sgn, seg=10)
        for j in (0, 1):
            z_bar = z0 + 0.048 + j * 0.036
            fascia_curva("plastica", lambda d: x_front(d) - sgn * 0.005, -hn * 0.46, hn * 0.46,
                         z_bar, z_bar + 0.012, 0.014, sgn_x=sgn, seg=8)
        for s in (1, -1):
            df = s * (hn * 0.66)
            xf_f = x_front(df)
            kit.tube("griglia_nera", (xf_f - sgn * 0.035, zc - 0.01, df), (xf_f + sgn * 0.010, zc - 0.01, df), 0.046, seg=10)
            kit.tube("cromo", (xf_f - sgn * 0.020, zc - 0.01, df), (xf_f + sgn * 0.014, zc - 0.01, df), 0.038, seg=10)
            kit.tube("fanale", (xf_f - sgn * 0.010, zc - 0.01, df), (xf_f + sgn * 0.018, zc - 0.01, df), 0.031, seg=10)
    else:
        # Estrattore posteriore inferiore scuro
        fascia_curva("griglia_nera", lambda d: x_front(d) - sgn * 0.015, -hn * 0.54, hn * 0.54,
                     z0 - 0.005, z0 + (z1 - z0) * 0.34, 0.022, sgn_x=sgn, seg=10)
    return x_front


def _specchietti_modulo(x, z, W, tinta="vernice", grandezza=1.0):
    for s in (1, -1):
        d_base = s * (W / 2 - 0.04)
        d_tip = s * (W / 2 + 0.135 * grandezza)
        kit.tube("plastica", (x, z - 0.01, d_base), (x - 0.035, z + 0.042 * grandezza, d_tip * 0.96), 0.018 * grandezza, seg=8)
        kit.lathe(tinta, x - 0.035, d_tip, z + 0.012 * grandezza, [
            (0.0, 0.028), (0.022, 0.066), (0.052, 0.070), (0.082, 0.052), (0.098, 0.018)
        ], k=grandezza, seg=14, squash=0.70)
        d0, d1 = sorted((d_tip - s * 0.044 * grandezza, d_tip + s * 0.044 * grandezza))
        kit.box("vetro_auto", x - 0.035 - 0.072 * grandezza, x - 0.035 - 0.048 * grandezza,
                z + 0.024 * grandezza, z + 0.084 * grandezza, d0, d1)
    return build_part("Specchietti", split_angle=48.0)


# ---- COSTRUTTORE MODULARE AUTO ------------------------------------------------------------------
# Forme pulite da auto italiane anni '70-'00: cofano teso, muso verticale, spigolo di spalla, tetto sottile,
# montanti veri, fari incassati. Tutto deciso dai parametri di veicoli_modelli.json (vedi "legenda" nel file).
def _montante(mat, p0, p1, lx0, lx1=None, dentro=0.045, fuori=0.014, seg=2):
    """Montante a sezione rettangolare fra due punti (x, d, z): largo lx in lunghezza, sporge 'fuori' dal vetro."""
    lx1 = lx0 if lx1 is None else lx1
    s = 1 if p0[1] >= 0 else -1
    rings = []
    for i in range(seg + 1):
        t = i / seg
        x = p0[0] + (p1[0] - p0[0]) * t
        d = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t
        lx = lx0 + (lx1 - lx0) * t
        rings.append([(x - lx, d - s * dentro, z), (x + lx, d - s * dentro, z),
                      (x + lx, d + s * fuori, z), (x - lx, d + s * fuori, z)])
    loft_3d(mat, rings, cap_start=True, cap_end=True)


def _specchietti_auto(x, z, d_base, tinta="plastica", k=1.0):
    """Specchietti compatti attaccati alla porta (guscio + vetro), niente steli."""
    for s in (1, -1):
        d0, d1 = sorted((s * (d_base - 0.02), s * (d_base + 0.05)))
        kit.box("plastica", x - 0.030 * k, x + 0.030 * k, z + 0.012, z + 0.060 * k, d0, d1)
        d0, d1 = sorted((s * (d_base + 0.035), s * (d_base + 0.185 * k)))
        kit.prism(tinta, [(x - 0.040 * k, z + 0.004), (x + 0.020 * k, z + 0.010), (x + 0.045 * k, z + 0.060 * k),
                          (x + 0.020 * k, z + 0.118 * k), (x - 0.040 * k, z + 0.124 * k)], d0, d1)
        d0, d1 = sorted((s * (d_base + 0.050), s * (d_base + 0.172 * k)))
        kit.box("cromo", x - 0.046 * k, x - 0.038 * k, z + 0.018, z + 0.110 * k, d0, d1)
    return build_part("Specchietti", split_angle=40.0)


def costruisci_auto(cfg):
    L, W, g = cfg["L"], cfg["W"], cfg["g"]
    belt, roof, r = cfg["belt"], cfg["roof"], cfg["r"]
    hood, trunk, ws, rs = cfg["hood"], cfg.get("trunk", 0.0), cfg["ws"], cfg["rs"]
    fo = cfg.get("fo", r * 2.25)
    ro = cfg.get("ro", r * 2.35)
    porte = cfg.get("porte", 4)
    tondo = cfg.get("tondo", 0.16)
    muso = cfg.get("muso", 0.20)
    rientro = cfg.get("rientro", 0.15)
    tinta = cfg.get("tinta", "vernice")
    cabina = cfg.get("cabina", "vetro_auto")
    fari = cfg.get("fari", "moderni")
    griglia = cfg.get("griglia", "barre")
    paraurti = cfg.get("paraurti", "vernice")
    mat_paraurti = tinta if paraurti == "vernice" else paraurti
    cerchi = cfg.get("cerchi", "lega5")
    moduli = set(cfg.get("moduli", []))
    forma = cfg.get("forma") or ("pickup" if "pickup" in moduli else "3vol" if trunk > 0.2 else "2vol")
    cuneo = cfg.get("cuneo", 0.0)            # la linea di cintura sale verso la coda (auto a cuneo)
    coda = cfg.get("coda", 0.0)              # altezza del baule rispetto alla cintura (3 volumi)
    faccia = cfg.get("faccia", 0.03)         # di quanto il muso è inclinato all'indietro
    finestrini = cfg.get("finestrini", 3 if forma == "sw" else 2)
    fari_post = cfg.get("fari_post", "orizzontali" if trunk > 0.2 else "verticali")
    mat_tetto = cfg.get("tetto", tinta)      # tetto di un altro colore (livree, bicolore)
    striscia = cfg.get("striscia")           # banda colorata lungo la fiancata (livree)
    lc = cfg.get("montante_c", 0.085 if trunk > 0.2 else 0.060)
    spider = forma == "spider"

    trunk_e = max(trunk, 0.06)
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws, x_rw = L / 2 - hood, -L / 2 + trunk_e
    zn = belt - muso                         # spigolo alto del muso
    bt = belt + cuneo                        # cintura dietro
    zc = bt + (coda if trunk > 0.2 else 0.0)
    bow_f = 0.05 + 0.30 * tondo              # curvatura in pianta del muso
    bow_r = 0.04 + 0.20 * tondo

    def belt_at(x):
        if x >= x_ws:
            return belt
        if x <= x_rw:
            return bt
        return belt + cuneo * (x_ws - x) / (x_ws - x_rw)

    def hw(x):
        uf = max(0.0, (x - (L / 2 - 1.10)) / 1.10)
        ur = max(0.0, ((-L / 2 + 0.95) - x) / 0.95)
        taper = tondo * 0.62 * (uf ** 2.0 + ur ** 2.1)
        fl_f = 0.022 * math.exp(-((x - xf) / (r * 1.38)) ** 2)
        fl_r = 0.026 * math.exp(-((x - xr) / (r * 1.38)) ** 2)
        return W / 2 * (1.0 - taper) - 0.026 + fl_f + fl_r

    def wb(x):                                            # base dei vetri
        return hw(x) - 0.050

    def x_bow(x, d, h, z=None):
        frac = min(1.0, abs(d) / max(h, 0.15))
        uf = max(0.0, (x - (L / 2 - 0.85)) / 0.85)
        ur = max(0.0, ((-L / 2 + 0.75) - x) / 0.75)
        return x - bow_f * (uf ** 1.8) * (frac ** 2.4) + bow_r * (ur ** 1.8) * (frac ** 2.4)

    top_pts = [(-L / 2, zc - 0.050), (-L / 2 + 0.035, zc - 0.014), (-L / 2 + 0.09, zc)]
    if trunk > 0.2:
        top_pts.append((x_rw, bt))
    top_pts += [(x_ws, belt), (x_ws + (hood - 0.12) * 0.5, belt - muso * 0.44),
                (L / 2 - 0.12, zn), (L / 2 - 0.045, zn - 0.014), (L / 2, zn - 0.055)]
    bot_pts = [(-L / 2, g + 0.10), (-L / 2 + 0.16, g + 0.03), (-L / 2 + 0.38, g),
               (L / 2 - 0.38, g), (L / 2 - 0.16, g + 0.03), (L / 2, g + 0.09)]

    def top_z(x):
        return interp(top_pts, x)

    for wx, nome in ((xf, "davanti"), (xr, "dietro")):       # il passaruota non deve bucare cofano o baule
        if top_z(wx) < 2 * r + 0.10:
            print(f"[veicolo] ATTENZIONE: ruota {nome} troppo alta per la carrozzeria ({top_z(wx):.2f} m): "
                  f"abbassa r o alza belt/muso")

    def bot_z(x):
        return interp(bot_pts, x)

    def belly_at(x):
        return 0.026 * (1.0 - max(0.0, (abs(x) - (L / 2 - 0.65)) / 0.65) ** 2)

    def crown_at(x):
        if x > x_ws:
            return 0.010 + 0.016 * math.sin(math.pi * min(1.0, (x - x_ws) / max(hood, 0.2)))
        return 0.012

    def half_section(x):
        h, zb, zt = hw(x), bot_z(x), top_z(x)
        dh = max(0.20, zt - zb)
        bl, cr = belly_at(x), crown_at(x)
        zs = zt - min(0.085, dh * 0.17)                   # spigolo di spalla
        return h, [
            (0.0, zb),
            (h - 0.14, zb),
            (h - 0.035, zb + 0.045),
            (h - 0.004, zb + 0.115),
            (h + bl, zb + dh * 0.42),
            (h + bl * 0.86, zs - 0.035),
            (h - 0.002, zs),                             # spigolo
            (h - 0.020, zt - 0.020),
            (h - 0.070, zt + cr * 0.25),
            (h * 0.50, zt + cr * 0.86),
            (0.0, zt + cr),
        ]

    def lato(x):
        """profilo della fiancata dalla soglia allo spigolo: [(d, z)]."""
        return half_section(x)[1][3:7]

    # 1) SCOCCA
    xs_key = [-L / 2 + 0.035, -L / 2 + 0.09, x_rw, x_ws, L / 2 - 0.12, L / 2 - 0.045]
    xs = sorted({round(v, 3) for v in linspace(-L / 2, L / 2, 30) + xs_key if -L / 2 <= v <= L / 2})
    rings = []
    for x in xs:
        h, half = half_section(x)
        zb, zt = half[0][1], half[-1][1]
        ring = []
        for d, z in specchia(half):
            xx = x_bow(x, d, h)
            if x > L / 2 - 0.01:                          # muso un po' inclinato all'indietro
                xx -= faccia * max(0.0, (z - zb) / max(zt - zb, 0.2))
            ring.append((xx, d, z))
        rings.append(ring)
    loft_3d(tinta, rings, cap_start=True, cap_end=True)

    if forma == "pickup":
        x0 = x_rw - 0.05
        for d0, d1 in ((W / 2 - 0.09, W / 2 - 0.02), (-W / 2 + 0.02, -W / 2 + 0.09)):
            kit.box(tinta, -L / 2 + 0.06, x0, bt - 0.02, bt + 0.34, d0, d1)
        kit.box(tinta, -L / 2 + 0.03, -L / 2 + 0.10, bt - 0.04, bt + 0.34, -W / 2 + 0.04, W / 2 - 0.04)
        kit.box("plastica", -L / 2 + 0.10, x0, bt - 0.02, bt + 0.02, -W / 2 + 0.08, W / 2 - 0.08)

    scocca = build_part("Scocca", split_angle=40.0)
    taglia_passaruota(scocca, (xf, xr), r, W, depth=0.42, extra_r=0.055)

    # 1b) SPORTELLI E ABITACOLO VUOTO: gli sportelli sono pezzi a sé (Porta0..3, perno sulla cerniera davanti)
    #     e sotto c'è un abitacolo vero, così si possono aprire e i vetri si possono rompere.
    rx0, rx1 = x_rw + rs, x_ws - ws
    xb = (rx1 + rx0) / 2 + (0.06 if porte == 4 else -0.10)
    if spider:
        xb = rx1 - 0.78
    x_p0 = min(x_ws - 0.08, xf - r - 0.13)                # davanti della porta (dietro il passaruota)
    x_min_p = xr + r + 0.13
    x_p2 = max(x_min_p, x_rw + 0.04)                      # dietro della porta posteriore
    if porte == 4 and xb - x_p2 < 0.40:
        porte = 2
    if porte != 4:
        xb = max(xb, x_min_p)
    x_pr = x_p2 if porte == 4 else xb                     # dove finisce l'ultima porta
    zf = g + 0.125                                        # pavimento / battitacco
    gioco = 0.006
    # (numero, lato, x dietro, x davanti): 0 guidatore (sinistra = d negativo), 1 passeggero, 2 e 3 dietro
    porte_def = [(0, -1, xb, x_p0), (1, 1, xb, x_p0)]
    if porte == 4:
        porte_def += [(2, -1, x_p2, xb), (3, 1, x_p2, xb)]
    h_min = min(hw(x) for x in linspace(x_pr, x_p0, 7))
    x_tb = max(x_rw + 0.05, -L / 2 + 0.24)
    z_tb = max(zf, 2 * r + 0.14) if x_tb < xr + r + 0.12 else zf
    scava_abitacolo(scocca, [
        (x_pr, x_p0, zf, roof + 0.3, -W, W),                                   # vano porte, da parte a parte
        (x_tb, x_pr + 0.01, z_tb, roof + 0.3, -(min(h_min, hw(x_tb)) - 0.075), min(h_min, hw(x_tb)) - 0.075),  # dietro, fra le fiancate
    ])
    for n_p, s, xa_p, xb_p in porte_def:
        xs_p = linspace(xa_p + gioco, xb_p - gioco, 5)
        anelli = []
        for x in xs_p:
            h, sec = half_section(x)
            b = belt_at(x)
            fuori = [(interp([(zq, dq) for dq, zq in sec[2:5]], zf + 0.004), zf + 0.004)] + sec[4:8] \
                + [(wb(x) + 0.004, b + 0.004)]
            dentro = [(wb(x) - 0.012, b - 0.004), (h - 0.060, b - 0.05), (h - 0.060, zf + 0.004)]
            anelli.append([(x, s * dq, zq) for dq, zq in fuori + dentro])
        loft_3d(tinta, anelli, cap_start=True, cap_end=True)
        b_min = min(belt_at(xa_p), belt_at(xb_p))
        d0, d1 = sorted((s * (h_min - 0.085), s * (h_min - 0.058)))
        kit.box("interni", xa_p + 0.03, xb_p - 0.03, zf + 0.03, b_min - 0.06, d0, d1)                 # pannello interno
        d0, d1 = sorted((s * (h_min - 0.125), s * (h_min - 0.085)))
        kit.box("plastica", xa_p + 0.16, xb_p - 0.22, b_min - 0.22, b_min - 0.17, d0, d1)              # bracciolo
        d_m = lato(xa_p + 0.11)[2][0] + 0.010                                                         # maniglia
        z_m = belt_at(xa_p) - 0.115
        d0, d1 = sorted((s * (d_m - 0.012), s * (d_m + 0.012)))
        kit.box("plastica" if paraurti != "cromo" else "cromo", xa_p + 0.06, xa_p + 0.19, z_m - 0.014, z_m + 0.014, d0, d1)
        if not spider:
            for xa, xb_i in zip(xs_p, xs_p[1:]):                                                      # guarnizione del vetro
                kit.tube("plastica", (xa, belt_at(xa) + 0.004, s * (wb(xa) + 0.006)),
                         (xb_i, belt_at(xb_i) + 0.004, s * (wb(xb_i) + 0.006)), 0.012, seg=5)
        porta = build_part("Porta%d" % n_p, split_angle=40.0)
        porta["cerniera"] = kit.P(xb_p - gioco, zf + 0.004, s * (hw(xb_p) - 0.03))
    # pezzi che stanno sugli sportelli e li seguono: [(numero, lato, x0, x1, d minimo)]
    porte_box = [(n_p, s, xa_p + gioco, xb_p - gioco, h_min - 0.01) for n_p, s, xa_p, xb_p in porte_def]

    # 2) DETTAGLI SCOCCA: bordi dei passaruota, fessure di porte e cofani, maniglie, frecce laterali
    mat_arco = "plastica" if moduli & {"fascia", "pickup", "parafanghi"} else tinta
    for wx in (xf, xr):
        h_w = hw(wx)
        for s in (1, -1):
            a0, a1 = sorted((s * (h_w - 0.04), s * (h_w + 0.040)))
            arco_continuo(mat_arco, wx, r + 0.025, r + 0.052, r + 0.100, a0, a1,
                          n=14, t0=math.radians(4), t1=math.radians(176), crown=0.008)

    for s in (1, -1):
        x_rep = xf + r * 0.92 if (xf + r * 0.92) < x_p0 - 0.10 else (x_p0 - 0.14)
        d_rep = lato(x_rep)[2][0] + 0.004
        z_rep = belt - 0.15
        kit.box("freccia", x_rep - 0.040, x_rep + 0.040, z_rep - 0.016, z_rep + 0.016,
                *sorted((s * (d_rep - 0.012), s * (d_rep + 0.008))))
        if striscia:
            for xa, xb_i in zip(*(lambda v: (v, v[1:]))(linspace(xr - r * 0.4, xf + r * 0.4, 9))):
                da, db = lato(xa)[2][0], lato(xb_i)[2][0]
                za, zb_ = belt_at(xa) - 0.20, belt_at(xb_i) - 0.20
                loft_3d(striscia, [
                    [(xa, s * (da - 0.01), za - 0.05), (xa, s * (da + 0.006), za - 0.05),
                     (xa, s * (da + 0.006), za + 0.05), (xa, s * (da - 0.01), za + 0.05)],
                    [(xb_i, s * (db - 0.01), zb_ - 0.05), (xb_i, s * (db + 0.006), zb_ - 0.05),
                     (xb_i, s * (db + 0.006), zb_ + 0.05), (xb_i, s * (db - 0.01), zb_ + 0.05)],
                ])
    # fessura del cofano e del baule
    for xc in ([x_ws + 0.05] + ([x_rw - 0.04] if trunk > 0.2 else [])):
        h_c = hw(xc) - 0.075
        z_c = top_z(xc) + crown_at(xc) * 0.25
        kit.tube("griglia_nera", (xc, z_c + 0.002, -h_c), (xc, z_c + 0.002, h_c), 0.0045, seg=4)
    dai_alle_porte(build_part("DettagliScocca", split_angle=48.0), porte_box, zf, belt + cuneo + 0.03)

    # 3) INTERNI VISIBILI + VANI RUOTA SCURI
    for wx in (xf, xr):
        for s in (1, -1):
            d0, d1 = sorted((s * (W / 2 - 0.05), s * (W / 2 - 0.44)))
            kit.half_disc("interni", wx, r + 0.025, r + 0.052, d0, d1, seg=22)
    w_dash = max(0.28, hw(x_ws) - 0.21)
    if cabina == "vetro_auto" or spider:
        x_dash_f = x_ws - ws * 0.50
        x_dash_b = x_ws - ws * 0.86
        x_par = x_p0 + 0.01                                # parete parafiamma
        kit.prism("interni", [(x_dash_b, belt - 0.10), (x_par, belt - 0.10), (x_par, belt - 0.012),
                              (min(x_dash_f, x_par - 0.02), belt + 0.070), (x_dash_b, belt + 0.075)], -w_dash - 0.10, w_dash + 0.10)
        kit.box("interni", x_dash_b + 0.10, x_par, zf, belt - 0.10, -0.10, 0.10)                       # tunnel centrale
        d_vol = -min(0.30, w_dash * 0.55)                  # volante a sinistra
        kit.tube("plastica", (x_dash_b - 0.075, belt + 0.085, d_vol), (x_dash_b - 0.050, belt + 0.075, d_vol), 0.15, seg=12)
        kit.tube("plastica", (x_dash_b - 0.06, belt + 0.08, d_vol), (x_dash_b + 0.08, belt + 0.02, d_vol), 0.025, seg=6)
        sedili = [(x_dash_b - 0.62, 1), (x_dash_b - 0.62, -1)]
        if not spider and x_dash_b - 1.45 > rx0 - 0.1:
            sedili += [(x_dash_b - 1.42, 1), (x_dash_b - 1.42, -1)]
        ks = min(1.0, max(0.5, (roof - 0.05 - belt - 0.05) / 0.40))     # sedili più bassi nelle auto basse
        for sx, s in sedili:
            d0, d1 = sorted((s * 0.08, s * min(0.46, w_dash - 0.02)))
            kit.box("interni", sx - 0.06, sx + 0.38, belt - 0.14, belt + 0.02, d0, d1)                  # seduta
            kit.box("plastica", sx - 0.02, sx + 0.32, zf - 0.02, belt - 0.14, d0 + 0.05, d1 - 0.05)     # base fino al pavimento
            kit.prism("interni", [(sx - 0.10, belt - 0.10), (sx + 0.02, belt - 0.10),
                                  (sx - 0.08, belt + 0.26 * ks), (sx - 0.17, belt + 0.26 * ks)], d0, d1)  # schienale
            dm = (d0 + d1) / 2
            if sx > x_dash_b - 1.0:
                kit.box("interni", sx - 0.18, sx - 0.10, belt + 0.27 * ks, belt + 0.38 * ks, dm - 0.09, dm + 0.09)    # poggiatesta
    if spider:
        kit.box("telone", x_rw + 0.04, x_rw + 0.36, bt - 0.01, bt + 0.085, -w_dash - 0.06, w_dash + 0.06)
    build_part("Interni", bevel=0.010 if spider else 0.0, split_angle=50.0)

    # 4) ABITACOLO: vetri, tetto, montanti
    zr = roof - 0.050

    def zg(x):
        return interp([(x_rw, bt), (rx0, zr), (rx1, zr), (x_ws, belt)], x)

    def wt(x, z):
        b = belt_at(x)
        th = max(0.0, min(1.0, (z - b) / max(zr - b, 0.2)))
        return wb(x) - rientro * th

    def glass_x_bow(x, d, w_cur):
        frac = min(1.0, abs(d) / max(w_cur, 0.15))
        if x > rx1:
            u = min(1.0, (x - rx1) / max(ws, 0.15))
            return x - (0.085 * u) * (frac * frac)
        if x < rx0:
            u = min(1.0, (rx0 - x) / max(rs, 0.15))
            return x + (0.055 * u) * (frac * frac)
        return x

    def angolo(x_base, x_top, z_top, s, dz=0.0):
        """estremi dello spigolo fra un vetro e il fianco (dove va il montante)."""
        w0, w1 = wb(x_base), wt(x_top, z_top)
        return ((glass_x_bow(x_base, w0, w0), s * w0, belt_at(x_base) - 0.02),
                (glass_x_bow(x_top, w1, w1), s * w1, z_top + dz))

    def parabrezza(mat="vetro_auto", avanti=0.0):
        w0, w1 = wb(x_ws) - avanti, wt(rx1, zr) - avanti
        rr = []
        for d in linspace(-1.0, 1.0, 9):
            bw = 0.085 * d * d - avanti
            rr.append([(x_ws - bw, d * w0, belt - 0.02), (rx1 - bw, d * w1, zr),
                       (rx1 - bw - 0.025, d * w1, zr), (x_ws - bw - 0.025, d * w0, belt - 0.02)])
        loft_3d(mat, rr, cap_start=True, cap_end=True)

    sp_v = 0.008                                          # spessore delle lastre

    def lastra_lato(s, xa, xb_):
        """vetro di fiancata fra due x: lastra chiusa che segue il profilo della cabina."""
        st = sorted({round(v, 3) for v in [xa, xb_] + [v for v in gx if xa < v < xb_]})
        rr = []
        for x in st:
            b = belt_at(x)
            z_t = max(b + 0.012, zg(x))
            w0, w1 = wb(x), wt(x, z_t)
            wm = max(w0, w1)
            ext = [(w0, b - 0.02), ((w0 + w1) * 0.5, (b + z_t) * 0.5), (w1, z_t)]
            pts = ext + [(d - sp_v, z) for d, z in reversed(ext)]
            rr.append([(glass_x_bow(x, d, wm), s * d, z) for d, z in pts])
        loft_3d("vetro_auto", rr, cap_start=True, cap_end=True)

    def lastra_sopra(xa, xb_):
        """parabrezza o lunotto: la parte alta della cabina fra due x."""
        st = sorted({round(v, 3) for v in [xa, xb_] + [v for v in gx if xa < v < xb_]})
        rr = []
        for x in st:
            b = belt_at(x)
            z_t = max(b + 0.012, zg(x))
            w0, w1 = wb(x), wt(x, z_t)
            ext = [(w1, z_t), (w1 * 0.50, z_t + 0.010), (0.0, z_t + 0.014), (-w1 * 0.50, z_t + 0.010), (-w1, z_t)]
            pts = ext + [(d, z - sp_v) for d, z in reversed(ext)]
            rr.append([(glass_x_bow(x, d, max(w0, w1)), d, z) for d, z in pts])
        loft_3d("vetro_auto", rr, cap_start=True, cap_end=True)

    vetri = []                                            # (nome, genitore)
    if spider:
        parabrezza()
        build_part("Vetro_Parabrezza", split_angle=40.0)
        for s in (1, -1):
            p0, p1 = angolo(x_ws, rx1, zr, s, 0.012)
            _montante(tinta, p0, p1, 0.030, 0.024, dentro=0.035)
        w1 = wt(rx1, zr)
        kit.tube("plastica", (rx1 - 0.085, zr + 0.008, -w1), (rx1 - 0.085, zr + 0.008, w1), 0.018, seg=6)
    else:
        gx = sorted({round(v, 3) for v in linspace(x_rw, x_ws, 14) + [rx0, rx1]})
        if cabina != "vetro_auto":                        # cappotta di tela: resta un blocco pieno, col parabrezza a parte
            parabrezza(avanti=0.03)
            build_part("Vetro_Parabrezza", split_angle=40.0)
            g_rings = []
            for x in gx:
                b = belt_at(x)
                z_t = max(b + 0.012, zg(x))
                w0, w1 = wb(x), wt(x, z_t)
                half = [(0.0, b - 0.030), (w0, b - 0.030), (w0, b), ((w0 + w1) * 0.5, (b + z_t) * 0.5),
                        (w1, z_t), (w1 * 0.50, z_t + 0.010), (0.0, z_t + 0.014)]
                g_rings.append([(glass_x_bow(x, d, max(w0, w1)), d, z) for d, z in specchia(half)])
            loft_3d(cabina, g_rings, cap_start=True, cap_end=True)
        else:
            lastra_sopra(rx1, x_ws)
            build_part("Vetro_Parabrezza", split_angle=40.0)
            lastra_sopra(x_rw, rx0)
            build_part("Vetro_Lunotto", split_angle=40.0)
            for n_p, s, xa_p, xb_p in porte_def:
                lastra_lato(s, xa_p + gioco, xb_p - gioco)
                v = build_part("Vetro_Porta%d" % n_p, split_angle=40.0)
                v["genitore"] = "Porta%d" % n_p
            for i_l, s in ((0, -1), (1, 1)):              # vetri fissi: dietro le porte e l'angolino davanti
                if x_pr - x_rw > 0.06:
                    lastra_lato(s, x_rw, x_pr - gioco)
                if x_ws - x_p0 > 0.03:
                    lastra_lato(s, x_p0 + gioco, x_ws)
                build_part("Vetro_Lato%d" % i_l, split_angle=40.0)

        # tetto sottile con i bordi che scendono sui vetri
        sbalzo = 0.05
        r_xs = sorted({round(v, 3) for v in [rx0 - sbalzo, rx0 - sbalzo + 0.03, rx1 + sbalzo - 0.03, rx1 + sbalzo]
                       + linspace(rx0, rx1, 6)})
        r_rings = []
        for x in r_xs:
            e = max(0.12, min(1.0, (x - (rx0 - sbalzo)) / 0.07, ((rx1 + sbalzo) - x) / 0.07))
            xc = min(max(x, rx0), rx1)
            um = (xc - rx0) / max(rx1 - rx0, 0.1)
            w_e = wt(xc, zr) + 0.016
            z_top = zr + 0.012 + (roof - zr - 0.012) * (e ** 0.6) * (0.86 + 0.14 * math.sin(math.pi * um))
            half = [
                (0.0, zr - 0.012),
                (w_e - 0.012, zr - 0.012),
                (w_e, zr + 0.002),
                (w_e - 0.006 - 0.020 * e, z_top - 0.010 * e),
                (w_e * 0.55, z_top + 0.004),
                (0.0, z_top + 0.008),
            ]
            r_rings.append([(glass_x_bow(x, d, w_e), d, z) for d, z in specchia(half)])
        loft_3d(mat_tetto if cabina == "vetro_auto" else cabina, r_rings, cap_start=True, cap_end=True)

        for s in (1, -1):
            if cabina == "vetro_auto":
                p0, p1 = angolo(x_ws, rx1, zr, s)
                _montante(tinta, p0, p1, 0.046, 0.040)                                   # A
                p0, p1 = angolo(x_rw, rx0, zr, s)
                _montante(tinta, p0, p1, lc, lc * 0.8)                                   # C (o D)
                if finestrini == 3:
                    xq = max(xr + 0.10, x_rw + rs + 0.30)
                    _montante(tinta, (xq, s * wb(xq), belt_at(xq) - 0.02), (xq, s * wt(xq, zr), zr), 0.045)
            for xm_ in (xb,):                                                                  # B
                zt_m = min(zr, zg(xm_))
                _montante("plastica", (xm_, s * (wb(xm_) + 0.002), belt_at(xm_) - 0.02),
                          (xm_, s * (wt(xm_, zt_m) + 0.002), zt_m), 0.030, dentro=0.03, fuori=0.010)
            gx_b = [v for v in linspace(x_rw + 0.04, x_pr - gioco, 4)] if x_pr - x_rw > 0.12 else []
            for xa, xb_i in zip(gx_b, gx_b[1:]):                                          # guarnizione dei vetri fissi
                kit.tube("plastica", (xa, belt_at(xa) + 0.004, s * (wb(xa) + 0.006)),
                         (xb_i, belt_at(xb_i) + 0.004, s * (wb(xb_i) + 0.006)), 0.012, seg=5)

    # dettagli fini: tergicristalli, retrovisore interno, antenna, tappo del serbatoio
    def p_ws(u, d):
        x = x_ws + (rx1 - x_ws) * u
        return (glass_x_bow(x, d, wb(x_ws)) + 0.018, belt + (zr - belt) * u + 0.016, d)
    w_t = wb(x_ws)
    for d_a, d_b in ((-0.02 - w_t * 0.62, -0.06), (0.02, w_t * 0.58)):
        kit.tube("plastica", p_ws(0.035, d_a), p_ws(0.085, d_b), 0.009, seg=4)
        kit.tube("plastica", p_ws(0.0, d_a + 0.02), p_ws(0.035, d_a), 0.012, seg=4)
    if not spider and cabina == "vetro_auto":
        kit.box("interni", rx1 - 0.05, rx1 - 0.02, zr - 0.115, zr - 0.050, -0.10, 0.10)
        kit.tube("interni", (rx1 - 0.035, zr - 0.05, 0.0), (rx1 - 0.035, zr - 0.012, 0.0), 0.010, seg=4)
    if not spider:
        xa_ = rx0 + 0.10
        kit.tube("plastica", (xa_, roof - 0.01, 0.0), (xa_ - 0.03, roof + 0.03, 0.0), 0.016, 0.010, seg=6)
        kit.tube("plastica", (xa_ - 0.03, roof + 0.03, 0.0), (xa_ - 0.20, roof + 0.30, 0.0), 0.005, seg=4)
    x_tp = xr - r - 0.15
    if x_tp > -L / 2 + 0.22:
        (da_, za_), (db_, zb_) = lato(x_tp)[1:3]
        d_tp, z_tp = (da_ + db_) / 2, za_ + (zb_ - za_) * 0.62
        kit.disc(tinta, x_tp, z_tp, 0.058, d_tp - 0.02, d_tp + 0.007, seg=14)
        kit.disc("plastica", x_tp, z_tp, 0.064, d_tp - 0.02, d_tp + 0.003, seg=14)
    build_part("Abitacolo", split_angle=40.0)

    # 5) PARAURTI
    zb0 = bot_z(L / 2) - 0.022
    zbt = zb0 + 0.21
    x_front_bmp = _paraurti_curvo(mat_paraurti, L / 2, 1, hw, bow_f, zb0, zbt, wrap=0.38, presa_aria=paraurti != "cromo")
    fascia_curva("targa", lambda d: x_front_bmp(d) + 0.002, -0.24, 0.24, zb0 + 0.055, zb0 + 0.155, 0.012, sgn_x=1, seg=6)
    build_part("ParaurtiAnt", split_angle=44.0)

    x_rear_bmp = _paraurti_curvo(mat_paraurti, -L / 2, -1, hw, bow_r, zb0, zbt, wrap=0.38, presa_aria=False)
    fascia_curva("targa", lambda d: x_rear_bmp(d) - 0.002, -0.24, 0.24, zb0 + 0.095, zb0 + 0.195, 0.012, sgn_x=-1, seg=6)
    build_part("ParaurtiPost", split_angle=44.0)

    # 6) FARI ANTERIORI incassati nel muso
    hn = hw(L / 2 - 0.02)

    def x_nose(d):
        return x_bow(L / 2, d, hn) - faccia * 0.70 - 0.028

    zl1 = zn - 0.060
    alt = {"tondi2": 0.150, "tondi1": 0.170, "moderni": 0.095, "sottili": 0.070}.get(fari, 0.125)
    zl0 = max(zbt + 0.012, zl1 - alt)
    zm_l = (zl0 + zl1) * 0.5
    rl = min(0.080, (zl1 - zl0) * 0.5 + 0.004)
    if fari in ("tondi2", "tondi1"):
        n_l = 2 if fari == "tondi2" else 1
        rl = rl if n_l == 2 else min(0.095, rl * 1.15)
        for s in (1, -1):
            for k in range(n_l):
                d = s * (hn - 0.07 - rl - k * (rl * 2 + 0.02))
                xl = x_nose(d)
                kit.tube("cromo", (xl, zm_l, d), (xl + 0.040, zm_l, d), rl, seg=16)
                kit.tube("fanale", (xl + 0.01, zm_l, d), (xl + 0.048, zm_l, d), rl * 0.82, seg=16)
            if n_l == 1:                                   # freccia a parte, sotto il faro
                d_i = s * (hn - 0.07 - rl)
                fascia_curva("freccia", x_nose, d_i - 0.05, d_i + 0.05, zl0 - 0.050, zl0 - 0.012, 0.040, sgn_x=1, seg=3)
        luce_int = hn - 0.11 - n_l * (rl * 2 + 0.02)
    else:
        larg = 0.46 if fari in ("moderni", "sottili") else 0.38
        for s in (1, -1):
            d_ext, d_int = s * (hn - 0.035), s * (hn - 0.035 - larg)
            d_fr = s * (hn - 0.035 - 0.085)
            fascia_curva("griglia_nera", x_nose, d_int, d_ext, zl0 - 0.010, zl1 + 0.010, 0.032, sgn_x=1, seg=8)
            fascia_curva("fanale", x_nose, d_int + s * 0.012, d_fr, zl0, zl1, 0.040, sgn_x=1, seg=6)
            fascia_curva("freccia", x_nose, d_fr + s * 0.006, d_ext - s * 0.008, zl0, zl1, 0.040, sgn_x=1, seg=4)
            if fari in ("moderni", "sottili"):
                for k in (0, 1):
                    df = s * (hn - 0.20 - k * 0.13)
                    xp = x_nose(df)
                    kit.tube("retromarcia", (xp + 0.02, zm_l, df), (xp + 0.050, zm_l, df), (zl1 - zl0) * 0.36, seg=12)
        luce_int = hn - 0.035 - larg - 0.015
    build_part("FariAnt", split_angle=45.0)

    # 7) MASCHERINA
    def barra(mat, z0, z1, w, sp=0.040):
        fascia_curva(mat, x_nose, -w, w, z0, z1, sp, sgn_x=1, seg=8)

    if griglia == "pannello":
        barra("plastica", zl0 - 0.012, zl1 + 0.012, luce_int + 0.02, 0.034)
        for i in range(4):
            dq = luce_int * (0.15 + 0.2 * i)
            kit.box("griglia_nera", x_nose(dq) + 0.030, x_nose(dq) + 0.038, zl0 + 0.02, zl1 - 0.02, dq - 0.012, dq + 0.012)
    elif griglia != "nessuna":
        barra("griglia_nera", zl0, zl1, luce_int, 0.030)

    if griglia == "scudetto":
        z_v0, z_v1 = zbt - 0.10, zl1 + 0.030
        x0 = x_nose(0.0) + 0.030
        for mat, kk, av in (("cromo", 1.0, 0.0), ("griglia_nera", 0.76, 0.012)):
            v_rings = []
            for t in linspace(0.0, 1.0, 7):
                zv = z_v0 + (z_v1 - z_v0) * (t if kk == 1.0 else 0.06 + 0.88 * t)
                wv = (0.030 + 0.125 * (t ** 0.85)) * kk
                xv = x0 + av + 0.016 * (1.0 - abs(t - 0.4))
                v_rings.append([(xv - 0.05, -wv, zv), (xv, -wv * 0.92, zv), (xv + 0.012, 0.0, zv),
                                (xv, wv * 0.92, zv), (xv - 0.05, wv, zv)])
            loft_3d(mat, v_rings, cap_start=True, cap_end=True)
        for i in range(5):
            tt = 0.16 + i * 0.16
            zs = z_v0 + (z_v1 - z_v0) * tt
            wb_s = (0.030 + 0.125 * (tt ** 0.85)) * 0.74
            kit.box("cromo", x0 + 0.01, x0 + 0.034, zs - 0.005, zs + 0.005, -wb_s, wb_s)
        for s in (1, -1):                                   # baffi cromati ai lati dello scudetto
            fascia_curva("cromo", x_nose, s * 0.17, s * luce_int * 0.96, zm_l - 0.008, zm_l + 0.008, 0.040, sgn_x=1, seg=4)
    elif griglia == "ovale":
        barra("cromo", zl0 - 0.016, zl1 + 0.016, luce_int * 0.84, 0.036)
        barra("griglia_nera", zl0 - 0.002, zl1 + 0.002, luce_int * 0.76, 0.040)
        for i in range(7):
            db = luce_int * 0.66 * (i - 3) / 3.0
            kit.box("cromo", x_nose(db) + 0.036, x_nose(db) + 0.048, zl0 + 0.004, zl1 - 0.004, db - 0.006, db + 0.006)
    elif griglia == "barre":
        for i in range(5):
            db = (i - 2) * 0.045
            kit.box("cromo", x_nose(db) + 0.026, x_nose(db) + 0.040, zl0 + 0.014, zl1 - 0.014, db - 0.008, db + 0.008)
    elif griglia == "righe":
        n_r = max(2, int((zl1 - zl0) / 0.035))
        for i in range(n_r):
            z_r = zl0 + (zl1 - zl0) * (i + 0.5) / n_r
            barra("cromo", z_r - 0.006, z_r + 0.006, luce_int * 0.97, 0.038)
    elif griglia == "cornice":                              # cornice cromata con stemma (berline di lusso)
        barra("cromo", zl0 - 0.012, zl1 + 0.022, luce_int * 0.62, 0.036)
        barra("griglia_nera", zl0, zl1 + 0.010, luce_int * 0.55, 0.042)
        for i in range(5):
            db = luce_int * 0.44 * (i - 2) / 2.0
            kit.box("cromo", x_nose(db) + 0.038, x_nose(db) + 0.050, zl0 + 0.004, zl1 + 0.006, db - 0.006, db + 0.006)
    elif griglia == "nessuna":                              # motore dietro: solo un baffo cromato e lo stemma
        barra("cromo", zm_l - 0.006, zm_l + 0.006, luce_int * 0.80, 0.036)
        kit.box("cromo", x_nose(0) + 0.03, x_nose(0) + 0.042, zm_l - 0.035, zm_l + 0.035, -0.03, 0.03)
    build_part("Mascherina", split_angle=45.0)

    # 8) FARI POSTERIORI
    zt_r = top_z(-L / 2 + 0.09)
    hr = hw(-L / 2 + 0.02)

    def x_tail(d):
        return x_bow(-L / 2, d, hr) + 0.028

    def dietro(mat, d0, d1, z0, z1, sp=0.040, seg=5):
        fascia_curva(mat, x_tail, d0, d1, z0, z1, sp, sgn_x=-1, seg=seg)

    for s in (1, -1):
        if fari_post == "verticali":
            d_e, d_i = s * (hr - 0.03), s * (hr - 0.17)
            z0, z1 = zbt + 0.03, zt_r - 0.07
            dietro("griglia_nera", d_i - s * 0.008, d_e, z0 - 0.008, z1 + 0.008, 0.032)
            h3 = (z1 - z0)
            dietro("fanale_rosso", d_i, d_e - s * 0.006, z0 + h3 * 0.45, z1)
            dietro("freccia", d_i, d_e - s * 0.006, z0 + h3 * 0.20, z0 + h3 * 0.43)
            dietro("retromarcia", d_i, d_e - s * 0.006, z0, z0 + h3 * 0.18)
        elif fari_post == "tondi":
            z_t = zt_r - 0.15
            for k in (0, 1):
                d = s * (hr - 0.13 - k * 0.165)
                xl = x_tail(d)
                kit.tube("cromo", (xl, z_t, d), (xl - 0.038, z_t, d), 0.074, seg=14)
                kit.tube("fanale_rosso" if k == 0 else "freccia", (xl - 0.01, z_t, d), (xl - 0.046, z_t, d), 0.060, seg=14)
        elif fari_post == "fascia":
            z0, z1 = zt_r - 0.20, zt_r - 0.075
            if s == 1:
                dietro("griglia_nera", -(hr - 0.03), hr - 0.03, z0 - 0.008, z1 + 0.008, 0.032, seg=10)
                dietro("fanale_rosso", -(hr - 0.40), hr - 0.40, z0, z1, seg=8)
            dietro("fanale_rosso", s * (hr - 0.39), s * (hr - 0.15), z0, z1)
            dietro("freccia", s * (hr - 0.145), s * (hr - 0.04), z0, z1, seg=3)
        else:
            d_e, d_i = s * (hr - 0.03), s * (hr - 0.44)
            z0, z1 = zt_r - 0.215, zt_r - 0.075
            dietro("griglia_nera", d_i - s * 0.008, d_e, z0 - 0.008, z1 + 0.008, 0.032, seg=7)
            dietro("fanale_rosso", d_i, d_e - s * 0.006, z0 + 0.062, z1, seg=7)
            dietro("freccia", s * (hr - 0.21), d_e - s * 0.006, z0, z0 + 0.056)
            dietro("retromarcia", d_i, s * (hr - 0.22), z0, z0 + 0.056)
    if paraurti == "cromo":
        dietro("cromo", -0.28, 0.28, zbt + 0.03, zbt + 0.046, 0.036, seg=6)
    build_part("FariPost", split_angle=45.0)

    # 9) SPECCHIETTI & SCARICO
    x_sp = min(x_p0 + 0.055, x_ws - 0.03)                 # sul montante, non sullo sportello che si apre
    _specchietti_auto(x_sp, belt + 0.005, wb(x_sp), tinta="plastica" if paraurti != "vernice" else tinta)
    scarichi = (-hr * 0.54, hr * 0.54) if "doppio_scarico" in moduli else (-hr * 0.50,)
    for ds in scarichi:
        xt_s = x_tail(ds) - 0.028
        kit.tube("cromo", (xt_s + 0.26, g + 0.055, ds), (xt_s - 0.085, g + 0.055, ds), 0.038, seg=12)
        kit.tube("griglia_nera", (xt_s - 0.05, g + 0.055, ds), (xt_s - 0.090, g + 0.055, ds), 0.028, seg=10)
    build_part("Scarico", split_angle=50.0)

    # 10) MODULI DI SERIE
    xm = (rx0 + rx1) * 0.5
    w_tetto = wt(xm, zr)
    if "fascia" in moduli:
        for s in (1, -1):
            for xa, xb_i in zip(*(lambda v: (v, v[1:]))(linspace(xr + r + 0.10, xf - r - 0.10, 5))):
                da, db = lato(xa)[1][0], lato(xb_i)[1][0]
                loft_3d("plastica", [
                    [(xa, s * (da - 0.03), g + 0.01), (xa, s * (da + 0.014), g + 0.01),
                     (xa, s * (da + 0.014), g + 0.25), (xa, s * (da - 0.03), g + 0.25)],
                    [(xb_i, s * (db - 0.03), g + 0.01), (xb_i, s * (db + 0.014), g + 0.01),
                     (xb_i, s * (db + 0.014), g + 0.25), (xb_i, s * (db - 0.03), g + 0.25)],
                ])
        dai_alle_porte(build_part("Mod_Fascia"), porte_box, zf, belt)

    if "modanatura" in moduli:                              # striscia paracolpi nera a metà porta (anni '80)
        for s in (1, -1):
            for xa, xb_i in zip(*(lambda v: (v, v[1:]))(linspace(xr + r + 0.12, xf - r - 0.12, 5))):
                za, zb_ = belt_at(xa) - 0.30, belt_at(xb_i) - 0.30
                da, db = interp([(z, d) for d, z in lato(xa)], za), interp([(z, d) for d, z in lato(xb_i)], zb_)
                loft_3d("plastica", [
                    [(xa, s * (da - 0.01), za - 0.022), (xa, s * (da + 0.010), za - 0.022),
                     (xa, s * (da + 0.010), za + 0.022), (xa, s * (da - 0.01), za + 0.022)],
                    [(xb_i, s * (db - 0.01), zb_ - 0.022), (xb_i, s * (db + 0.010), zb_ - 0.022),
                     (xb_i, s * (db + 0.010), zb_ + 0.022), (xb_i, s * (db - 0.01), zb_ + 0.022)],
                ])
        dai_alle_porte(build_part("Mod_Modanatura"), porte_box, zf, belt)

    if moduli & {"barre_tetto", "bagagli"} and not spider:
        for s in (1, -1):
            w_r = w_tetto - 0.07
            kit.tube("plastica", (rx0 + 0.14, roof + 0.060, s * w_r), (rx1 - 0.14, roof + 0.060, s * w_r), 0.017, seg=6)
            for xp in (rx0 + 0.24, rx1 - 0.24):
                kit.tube("plastica", (xp, roof - 0.02, s * w_r), (xp, roof + 0.060, s * w_r), 0.017, seg=6)
        for xp in (rx0 + 0.24, rx1 - 0.24):
            kit.tube("plastica", (xp, roof + 0.060, -(w_tetto - 0.07)), (xp, roof + 0.060, w_tetto - 0.07), 0.015, seg=6)
        build_part("Mod_BarreTetto")

    if "bagagli" in moduli and not spider:                  # valigie legate sul tetto: si parte per il mare
        z0 = roof + 0.078
        lung = (rx1 - 0.22) - (rx0 + 0.22)
        w_b = w_tetto - 0.10
        kit.box("valigia_cuoio", xm - lung * 0.48, xm + lung * 0.02, z0, z0 + 0.22, -w_b, w_b * 0.25)
        kit.box("valigia_rossa", xm - lung * 0.46, xm - lung * 0.05, z0, z0 + 0.30, w_b * 0.32, w_b)
        kit.box("valigia_verde", xm + lung * 0.06, xm + lung * 0.48, z0, z0 + 0.18, -w_b * 0.8, w_b * 0.7)
        kit.box("telone", xm + lung * 0.10, xm + lung * 0.40, z0 + 0.18, z0 + 0.30, -w_b * 0.5, w_b * 0.4)
        for xq in (xm - lung * 0.25, xm + lung * 0.27):
            kit.box("plastica", xq - 0.015, xq + 0.015, z0, z0 + 0.31, -w_b - 0.01, w_b + 0.01)
        build_part("Mod_Bagagli", bevel=0.012)

    if "taxi" in moduli:
        loft("freccia", [
            (xm + 0.01, specchia([(0, roof + 0.005), (0.24, roof + 0.005), (0.20, roof + 0.14), (0, roof + 0.155)])),
            (xm + 0.23, specchia([(0, roof + 0.005), (0.24, roof + 0.005), (0.20, roof + 0.14), (0, roof + 0.155)])),
        ])
        build_part("Mod_Taxi", bevel=0.012)

    if "lampeggiante" in moduli:                            # barra blu sul tetto (carabinieri, polizia)
        kit.box("plastica", xm + 0.02, xm + 0.20, roof + 0.005, roof + 0.045, -w_tetto + 0.12, w_tetto - 0.12)
        for s in (1, -1):
            d0, d1 = sorted((s * 0.06, s * (w_tetto - 0.14)))
            kit.box("luce_blu", xm + 0.03, xm + 0.19, roof + 0.045, roof + 0.125, d0, d1)
        kit.box("bianco_auto", xm + 0.04, xm + 0.18, roof + 0.045, roof + 0.110, -0.06, 0.06)
        build_part("Mod_Lampeggiante", bevel=0.012)

    if "rollbar" in moduli:
        x0 = x_rw - 0.12
        for s in (1, -1):
            kit.tube("cromo", (x0, bt + 0.02, s * (W / 2 - 0.12)), (x0, roof - 0.06, s * (W / 2 - 0.24)), 0.036, seg=10)
            kit.tube("cromo", (x0, roof - 0.06, s * (W / 2 - 0.24)), (x0 - 0.60, bt + 0.10, s * (W / 2 - 0.12)), 0.030, seg=10)
        kit.tube("cromo", (x0, roof - 0.06, -(W / 2 - 0.24)), (x0, roof - 0.06, W / 2 - 0.24), 0.036, seg=10)
        build_part("Mod_Rollbar")

    if "ruota_scorta" in moduli:                            # ruota di scorta sul portellone (fuoristrada)
        zs_ = g + r + 0.22
        kit.tube("gomma", (-L / 2 - 0.02, zs_, 0.12), (-L / 2 - 0.21, zs_, 0.12), r * 0.96, seg=16)
        kit.tube("cerchione", (-L / 2 - 0.19, zs_, 0.12), (-L / 2 - 0.222, zs_, 0.12), r * 0.56, seg=12)
        build_part("Mod_RuotaScorta", bevel=0.02)

    if "bullbar" in moduli:
        xq = L / 2 + 0.13
        for s in (1, -1):
            kit.tube("ferro", (xq - 0.10, zb0 + 0.04, s * 0.30), (xq, zn + 0.02, s * 0.30), 0.026, seg=8)
        for zq in (zn + 0.02, (zn + zbt) * 0.5):
            kit.tube("ferro", (xq - 0.03, zq, -0.52), (xq - 0.03, zq, 0.52), 0.024, seg=8)
        build_part("Mod_Bullbar")

    if "spoiler" in moduli:
        w_sp = hw(-L / 2 + 0.12) * 0.88
        if trunk > 0.2:
            z_sp = top_z(-L / 2 + 0.05)
            kit.prism(tinta, [(-L / 2 + 0.20, z_sp + 0.012), (-L / 2 + 0.03, z_sp - 0.006), (-L / 2 + 0.005, z_sp + 0.040),
                              (-L / 2 + 0.03, z_sp + 0.052)], -w_sp, w_sp)
        else:                                               # sul bordo del tetto, sopra il lunotto
            w_sp = wt(rx0, zr)
            kit.prism(tinta, [(rx0 - 0.20, zr - 0.035), (rx0 - 0.03, zr + 0.005), (rx0 - 0.03, roof - 0.01),
                              (rx0 - 0.22, zr + 0.005)], -w_sp, w_sp)
        build_part("Mod_Spoiler")

    # 11) MODULI TUNING OPZIONALI (Mod_Opt_*: li accende l'Officina Don Mimmo, vedi VehicleCustomizer.cs)
    if forma != "pickup" and cabina == "vetro_auto":
        w_w = W * 0.44
        coda_alta = trunk > 0.2 or spider
        z_base = (top_z(-L / 2 + 0.16) + 0.012) if coda_alta else (roof + 0.005)
        z_w = z_base + (0.18 if coda_alta else 0.10)
        x_w = (-L / 2 + 0.16) if coda_alta else (rx0 + 0.05)
        wing_rings = []
        for d in linspace(-w_w, w_w, 9):
            frac = abs(d) / w_w
            dx = 0.045 * (frac * frac)
            dz = -0.012 * (frac * frac)
            wing_rings.append([
                (x_w - 0.13 + dx, d, z_w + 0.032 + dz),
                (x_w + 0.09 + dx, d, z_w + 0.012 + dz),
                (x_w + 0.10 + dx, d, z_w - 0.008 + dz),
                (x_w - 0.13 + dx, d, z_w + 0.006 + dz),
            ])
        loft_3d(tinta, wing_rings, cap_start=True, cap_end=True)
        for s in (1, -1):
            kit.prism("plastica", [
                (x_w - 0.12, z_w - 0.03), (x_w + 0.14, z_w - 0.02),
                (x_w + 0.12, z_w + 0.06), (x_w - 0.11, z_w + 0.07),
            ], *sorted((s * (w_w - 0.012), s * (w_w + 0.014))))
            kit.prism("plastica", [
                (x_w - 0.05, z_base - 0.02), (x_w + 0.07, z_base - 0.02),
                (x_w + 0.03, z_w + 0.01), (x_w - 0.06, z_w + 0.01),
            ], *sorted((s * (w_w * 0.52 - 0.014), s * (w_w * 0.52 + 0.014))))
        build_part("Mod_Opt_Spoiler", split_angle=45.0)

        for s in (1, -1):
            sk_rings = []
            for x in linspace(xr + r + 0.07, xf - r - 0.07, 6):
                h_s = hw(x)
                d_in, d_out = s * (h_s - 0.06), s * (h_s + 0.040)
                if s < 0:
                    d_in, d_out = d_out, d_in
                sk_rings.append([
                    (x, d_in, g - 0.028), (x, d_out, g - 0.024),
                    (x, d_out + s * 0.008, g + 0.035), (x, d_out - s * 0.015, g + 0.095),
                    (x, d_in, g + 0.095),
                ])
            loft_3d(tinta, sk_rings, cap_start=True, cap_end=True)
        build_part("Mod_Opt_Minigonne", split_angle=45.0)

        x_sc0, x_sc1 = x_ws + hood * 0.18, x_ws + hood * 0.58
        sc_rings = []
        for t in linspace(0.0, 1.0, 5):
            x = x_sc0 + (x_sc1 - x_sc0) * t
            z_b = top_z(x) + crown_at(x) - 0.012
            h_sc = 0.018 + 0.060 * (t ** 0.75)
            w_sc = 0.24 - 0.03 * t
            sc_rings.append([(x, d, z) for d, z in specchia([
                (0.0, z_b), (w_sc, z_b), (w_sc * 0.86, z_b + h_sc * 0.82), (0.0, z_b + h_sc)
            ])])
        loft_3d(tinta, sc_rings, cap_start=True, cap_end=True)
        z_f = top_z(x_sc1) + crown_at(x_sc1)
        kit.box("griglia_nera", x_sc1 - 0.025, x_sc1 + 0.008, z_f - 0.004, z_f + 0.052, -0.17, 0.17)
        build_part("Mod_Opt_PresaAria", split_angle=45.0)

    return crea_ruote(W, r, xf, xr, stile=cerchi)


def porta_telaio(n, s, tinta, d_at, x0, x1, z0, z_top, finestra, scalino=None, sp=0.05, maniglia="plastica"):
    """Sportello con il telaio del finestrino, per cabine alte (furgoni, camion, Ape): segue la fiancata d_at(x, z).
    finestra = (x dietro, x davanti, z sotto, z sopra); z_top e z sopra possono dipendere da x.
    scalino = (x, z): davanti a quella x lo sportello parte da z (gira attorno al passaruota).
    Crea Porta<n> (perno sulla cerniera davanti) e il vetro Vetro_Porta<n>, figlio dello sportello."""
    def fn(v):
        return v if callable(v) else (lambda _x: v)

    xw0, xw1, zw0, zw1 = finestra
    z_top, zw1 = fn(z_top), fn(zw1)

    def pezzo(mat, xa, xb, zlo, zhi, fuori=0.0, spess=sp):
        if xb - xa < 0.012:
            return
        zlo, zhi = fn(zlo), fn(zhi)
        rr = []
        for x in linspace(xa, xb, max(2, int((xb - xa) / 0.22) + 2)):
            lo = zlo(x)
            hi = max(lo + 0.012, zhi(x))
            zs = linspace(lo, hi, 4)
            est = [(d_at(x, z) + fuori, z) for z in zs]
            rr.append([(x, s * d, z) for d, z in est + [(d - spess, z) for d, z in reversed(est)]])
        loft_3d(mat, rr, cap_start=True, cap_end=True)

    z_fascia = z0
    if scalino:
        xs_, z_fascia = scalino
        pezzo(tinta, x0, xs_, z0, z_fascia)                # la parte bassa, dietro la ruota
    pezzo(tinta, x0, x1, z_fascia, zw0)                    # pannello sotto il finestrino
    pezzo(tinta, x0, xw0, zw0, z_top)                      # telaio: dietro, davanti, sopra
    pezzo(tinta, xw1, x1, zw0, z_top)
    pezzo(tinta, xw0, xw1, zw1, z_top)
    d_min = min(d_at(x, z) for x in (x0, x1) for z in (z_fascia, zw0))
    d0, d1 = sorted((s * (d_min - sp - 0.025), s * (d_min - sp + 0.005)))
    kit.box("interni", x0 + 0.03, x1 - 0.03, z_fascia + 0.03, zw0 - 0.03, d0, d1)                      # pannello interno
    d0, d1 = sorted((s * (d_min - sp - 0.065), s * (d_min - sp - 0.025)))
    kit.box("plastica", x0 + 0.14, x1 - 0.20, zw0 - 0.20, zw0 - 0.15, d0, d1)                          # bracciolo
    if maniglia:
        zm = zw0 - 0.12
        dm = d_at(x0 + 0.12, zm)
        d0, d1 = sorted((s * (dm - 0.01), s * (dm + 0.018)))
        kit.box(maniglia, x0 + 0.06, x0 + 0.20, zm - 0.016, zm + 0.016, d0, d1)
    porta = build_part("Porta%d" % n, split_angle=40.0)
    porta["cerniera"] = kit.P(x1, z_fascia, s * (d_at(x1, zw0) - 0.025))
    pezzo("vetro_auto", xw0 - 0.01, xw1 + 0.01, zw0 - 0.01, lambda x: zw1(x) + 0.01, fuori=-0.018, spess=0.008)
    vetro = build_part("Vetro_Porta%d" % n, split_angle=40.0)
    vetro["genitore"] = "Porta%d" % n
    return porta


def vetro_con_fondo(nome, x0, x1, z0, z1, d0, d1, asse="x", sp=0.012):
    """Vetro piatto su una parete piena (lunotti dei furgoni, bus, camion) con dietro un fondo scuro:
    quando in gioco il vetro si rompe, al suo posto resta il buio dell'interno e non la lamiera.
    Il fondo finisce nel pezzo in costruzione, il vetro diventa un pezzo a sé chiamato 'nome'."""
    fondo = dict(kit.parts)
    kit.parts.clear()
    kit.box("vetro_auto", x0, x1, z0, z1, d0, d1)
    ob = build_part(nome, split_angle=40.0)
    kit.parts.update(fondo)
    if asse == "x":                                       # parete davanti o dietro: il fondo è più sottile in x
        xm, dx = (x0 + x1) / 2, abs(x1 - x0) / 2 - 0.004
        kit.box("interni", xm - dx, xm + dx, z0 + 0.004, z1 - 0.004, d0 + 0.004, d1 - 0.004)
    else:                                                 # fiancata
        dm, dd = (d0 + d1) / 2, abs(d1 - d0) / 2 - 0.004
        kit.box("interni", x0 + 0.004, x1 - 0.004, z0 + 0.004, z1 - 0.004, dm - dd, dm + dd)
    return ob


# ---- FURGONI, CAMION, BUS, APE, VESPA, MOTO, TRATTORE (tutti lisci, esatti e modulari!) ---------
def costruisci_furgone(cfg):
    L, W, g = cfg["L"], cfg["W"], cfg["g"]
    belt, roof, r = cfg["belt"], cfg["roof"], cfg["r"]
    hood, ws = cfg["hood"], cfg["ws"]
    fo, ro = cfg.get("fo", r * 2.25), cfg.get("ro", r * 2.55)
    tinta = cfg.get("tinta", "vernice")
    moduli = set(cfg.get("moduli", []))
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws = L / 2 - hood
    nose = belt - 0.18
    bow_f, bow_r = 0.085, 0.045

    def hw(x):
        uf = max(0.0, (x - (L / 2 - 0.95)) / 0.95)
        ur = max(0.0, ((-L / 2 + 0.45) - x) / 0.45)
        return W / 2 * (1.0 - 0.11 * uf ** 2 - 0.04 * ur ** 2)

    def x_bow(x, d, h):
        frac = min(1.0, abs(d) / max(h, 0.2))
        uf = max(0.0, (x - (L / 2 - 0.75)) / 0.75)
        ur = max(0.0, ((-L / 2 + 0.45) - x) / 0.45)
        return x - bow_f * (uf ** 1.8) * (frac * frac) + bow_r * (ur ** 1.8) * (frac * frac)

    top_pts = [
        (-L / 2, roof - 0.08), (-L / 2 + 0.14, roof - 0.015), (-L / 2 + 0.36, roof),
        (x_ws - ws, roof), (x_ws - ws * 0.5, (belt + roof) * 0.52),
        (x_ws, belt + 0.02), (L / 2 - 0.18, nose + 0.03), (L / 2, nose - 0.06),
    ]
    bot_pts = [(-L / 2, g + 0.08), (-L / 2 + 0.22, g), (L / 2 - 0.22, g), (L / 2, g + 0.08)]

    def top_z(x):
        return interp_smooth(top_pts, x)

    def bot_z(x):
        return interp_smooth(bot_pts, x)

    def sezione(x):
        h, zb, zt = hw(x), bot_z(x), top_z(x)
        dh = max(0.2, zt - zb)
        tp = 0.08 if zt > belt + 0.2 else 0.04
        return h, [
            (0, zb), (h * 0.76, zb), (h - 0.05, zb + dh * 0.05), (h + 0.022, zb + dh * 0.36),
            (h + 0.016, zb + dh * 0.68), (h - tp * 0.55, zt - dh * 0.10),
            (h - tp - 0.05, zt - 0.015), (h * 0.5, zt + 0.03), (0, zt + 0.042),
        ]

    def d_at(x, z):
        """mezza larghezza della fiancata a quell'altezza."""
        return interp([(zq, dq) for dq, zq in sezione(x)[1][2:7]], z)

    xs = sorted({round(x, 3) for x in linspace(-L / 2, L / 2, 26) + [x_ws - ws, x_ws, L / 2 - 0.14, L / 2 - 0.05]})
    rings = []
    for x in xs:
        h, half = sezione(x)
        rings.append([(x_bow(x, d, h), d, z) for d, z in specchia(half)])
    loft_3d(tinta, rings, cap_start=True, cap_end=True)
    scocca = build_part("Scocca", split_angle=44.0)
    taglia_passaruota(scocca, (xf, xr), r, W, depth=0.42, extra_r=0.055)

    # Sportelli della cabina (Porta0 guidatore, Porta1 passeggero) e cabina scavata
    x_d1 = x_ws - 0.12
    x_d0 = x_d1 - 1.10
    x_arco = xf - r - 0.13
    zf = g + 0.16
    z_sc = 2 * r + 0.17                                    # sopra il passaruota
    scalino = (x_arco, z_sc) if x_arco < x_d1 - 0.05 else None
    z_taglio = roof - 0.24

    def z_porta(x):
        return min(z_taglio, top_z(x) - 0.13)

    def z_vetro(x):
        return min(roof - 0.36, top_z(x) - 0.23)

    scava_abitacolo(scocca, [(x_d0, x_d1, z_sc if scalino else zf, z_taglio, -W, W)]
                    + ([(x_d0, x_arco, zf, z_sc + 0.01, -W, W)] if scalino else []))
    for n_p, s in ((0, -1), (1, 1)):
        porta_telaio(n_p, s, tinta, d_at, x_d0 + 0.006, x_d1 - 0.006, zf + 0.004, z_porta,
                     (x_d0 + 0.08, x_d1 - 0.10, belt + 0.04, z_vetro), scalino=scalino)
    porte_box = [(n_p, s, x_d0 + 0.006, x_d1 - 0.006, hw(x_d0) - 0.06) for n_p, s in ((0, -1), (1, 1))]

    for wx in (xf, xr):
        for s in (1, -1):
            kit.half_disc("interni", wx, r + 0.025, r + 0.052, *sorted((s * (W / 2 - 0.03), s * (W / 2 - 0.44))), seg=20)
            arco_continuo("plastica", wx, r + 0.025, r + 0.052, r + 0.108,
                          *sorted((s * (W / 2 - 0.03), s * (W / 2 + 0.040))), n=24, crown=0.010)
    # dentro la cabina: sedili, plancia sul rialzo delle ruote, volante a sinistra
    z_pl = z_sc if scalino else zf + 0.40
    w_in = hw(x_d0) - 0.16
    for s in (1, -1):
        d0, d1 = sorted((s * 0.10, s * (w_in - 0.04)))
        kit.box("plastica", x_d0 + 0.14, x_d0 + 0.50, zf, zf + 0.26, d0 + 0.04, d1 - 0.04)
        kit.box("interni", x_d0 + 0.10, x_d0 + 0.56, zf + 0.26, zf + 0.40, d0, d1)
        kit.prism("interni", [(x_d0 + 0.04, zf + 0.36), (x_d0 + 0.16, zf + 0.36), (x_d0 + 0.10, belt + 0.42),
                              (x_d0 + 0.02, belt + 0.42)], d0, d1)
        dm = (d0 + d1) / 2
        kit.box("interni", x_d0 + 0.01, x_d0 + 0.08, belt + 0.43, belt + 0.60, dm - 0.10, dm + 0.10)
    kit.prism("interni", [(x_d1 - 0.42, z_pl - 0.02), (x_d1 + 0.01, z_pl - 0.02), (x_d1 + 0.01, belt + 0.02),
                          (x_d1 - 0.20, belt + 0.10), (x_d1 - 0.42, belt + 0.06)], -w_in, w_in)
    kit.tube("plastica", (x_d1 - 0.50, belt + 0.10, -w_in * 0.55), (x_d1 - 0.46, belt + 0.06, -w_in * 0.55), 0.17, seg=12)
    kit.tube("plastica", (x_d1 - 0.48, belt + 0.08, -w_in * 0.55), (x_d1 - 0.34, belt - 0.02, -w_in * 0.55), 0.025, seg=6)
    # montanti del parabrezza: restano fissi quando lo sportello si apre
    for s in (1, -1):
        rr = []
        for x in linspace(x_ws - ws * 0.98, x_d1 + 0.02, 6):
            h, zt = hw(x), top_z(x)
            rr.append([(x, s * (h - 0.012), zt - 0.135), (x, s * (h - 0.030), zt - 0.060),
                       (x, s * (h - 0.150), zt + 0.012), (x, s * (h - 0.165), zt - 0.060)])
        loft_3d(tinta, rr, cap_start=True, cap_end=True)
    build_part("Interni")

    # Parabrezza curvo convesso: lastra a sé, sopra il vuoto della cabina
    ws_rings = []
    for t in linspace(0.08, 0.90, 9):
        x_w = x_ws - ws * t
        zs = top_z(x_w)
        h_w = hw(x_w) - 0.14
        half = [(0, zs - 0.020), (h_w, zs - 0.020), (h_w, zs + 0.008),
                (h_w * 0.58, zs + 0.028), (0, zs + 0.036)]
        ws_rings.append([(x_bow(x_w, d, hw(x_w)) + 0.026, d, z) for d, z in specchia(half)])
    loft_3d("vetro_auto", ws_rings, cap_start=True, cap_end=True)
    build_part("Vetro_Parabrezza", split_angle=48.0)

    # Dettagli della carrozzeria: porta scorrevole a destra, porte posteriori, fascia paracolpi, tergicristalli
    x_sc1, x_sc0 = x_d0 - 0.06, max(xr + r + 0.16, x_d0 - 1.20)
    for tx in (x_sc0, x_sc1):
        kit.box("griglia_nera", tx - 0.006, tx + 0.006, g + 0.20, roof - 0.26, W / 2 + 0.004, W / 2 + 0.024)
    kit.box("griglia_nera", x_sc0 - 0.95, x_sc1, belt + 0.02, belt + 0.045, W / 2 + 0.004, W / 2 + 0.026)         # guida
    kit.box("plastica", x_sc1 - 0.20, x_sc1 - 0.06, belt - 0.12, belt - 0.085, W / 2 + 0.006, W / 2 + 0.034)       # maniglia
    xt = -L / 2 + 0.01
    kit.box("griglia_nera", xt - 0.016, xt + 0.004, g + 0.30, roof - 0.22, -0.006, 0.006)                         # battuta
    kit.box("plastica", xt - 0.030, xt, belt - 0.02, belt + 0.03, -0.20, -0.04)
    for s in (1, -1):
        for zc in (g + 0.50, roof - 0.50):                                                                        # cerniere
            kit.box("plastica", xt - 0.02, xt + 0.03, zc - 0.05, zc + 0.05, *sorted((s * (W / 2 - 0.10), s * (W / 2 - 0.04))))
        for xa, xb_i in zip(*(lambda v: (v, v[1:]))(linspace(xr + r + 0.14, xf - r - 0.14, 6))):                  # fascia
            za = g + 0.50
            da, db = d_at(xa, za), d_at(xb_i, za)
            loft_3d("plastica", [
                [(xa, s * (da - 0.01), za - 0.035), (xa, s * (da + 0.014), za - 0.035),
                 (xa, s * (da + 0.014), za + 0.035), (xa, s * (da - 0.01), za + 0.035)],
                [(xb_i, s * (db - 0.01), za - 0.035), (xb_i, s * (db + 0.014), za - 0.035),
                 (xb_i, s * (db + 0.014), za + 0.035), (xb_i, s * (db - 0.01), za + 0.035)],
            ])
        xw = x_ws - ws * 0.14
        kit.tube("griglia_nera", (xw + 0.03, top_z(xw) + 0.05, s * 0.10 - 0.25),
                 (x_ws - ws * 0.55 + 0.03, top_z(x_ws - ws * 0.55) + 0.05, s * 0.10 + 0.10), 0.010, seg=4)        # tergicristalli
    dai_alle_porte(build_part("DettagliScocca", split_angle=48.0), porte_box, zf, belt + 0.03)
    if "ambulanza" not in moduli:                          # i due vetri delle porte dietro
        for i_v, (d0, d1) in enumerate(((-W / 2 + 0.22, -0.06), (0.06, W / 2 - 0.22))):
            vetro_con_fondo("Vetro_Dietro%d" % i_v, -L / 2 - 0.004, -L / 2 + 0.05, belt + 0.16, roof - 0.42, d0, d1)
    build_part("Abitacolo", split_angle=48.0)

    x_fb = _paraurti_curvo("plastica", L / 2, 1, hw, bow_f, g, g + 0.24, wrap=0.34, presa_aria=True)
    fascia_curva("targa", lambda d: x_fb(d) + 0.002, -0.25, 0.25, g + 0.06, g + 0.17, 0.012, sgn_x=1, seg=6)
    build_part("ParaurtiAnt")
    x_rb = _paraurti_curvo("plastica", -L / 2, -1, hw, bow_r, g, g + 0.24, wrap=0.30)
    fascia_curva("targa", lambda d: x_rb(d) - 0.002, -0.25, 0.25, g + 0.32, g + 0.43, 0.012, sgn_x=-1, seg=6)
    build_part("ParaurtiPost")

    hn = hw(L / 2 - 0.05)
    zl0, zl1 = nose - 0.21, nose - 0.05
    for s in (1, -1):
        fascia_curva("griglia_nera", lambda d: x_bow(L / 2, d, hn) - 0.025, s * (hn - 0.37), s * (hn - 0.05), zl0 - 0.01, zl1 + 0.01, 0.040, sgn_x=1, seg=6)
        fascia_curva("fanale", lambda d: x_bow(L / 2, d, hn) - 0.012, s * (hn - 0.36), s * (hn - 0.06), zl0, zl1, 0.036, sgn_x=1, seg=6)
        fascia_curva("fanale_rosso", lambda d: x_bow(-L / 2, d, W / 2) + 0.014, s * (W / 2 - 0.28), s * (W / 2 - 0.08), g + 0.34, g + 0.76, 0.034, sgn_x=-1, seg=5)
    fascia_curva("griglia_nera", lambda d: x_bow(L / 2, d, hn) - 0.015, -(hn - 0.39), hn - 0.39, zl0, zl1, 0.034, sgn_x=1, seg=8)
    build_part("FariAnt")
    _specchietti_modulo(x_ws - 0.12, belt + 0.10, W, tinta="plastica", grandezza=1.25)

    if "ambulanza" in moduli:
        for s in (1, -1):
            kit.box("freccia", -L / 2 + 0.22, L / 2 - 0.90, 1.15, 1.32, *sorted((s * (W / 2 + 0.028), s * (W / 2 - 0.01))))
        loft("luce_blu", [
            (L / 2 - 1.18, specchia([(0, roof + 0.02), (0.60, roof + 0.02), (0.55, roof + 0.16), (0, roof + 0.19)])),
            (L / 2 - 0.80, specchia([(0, roof + 0.02), (0.60, roof + 0.02), (0.55, roof + 0.16), (0, roof + 0.19)])),
        ])
        build_part("Mod_Lampeggiante", bevel=0.012)

    return crea_ruote(W, r, xf, xr, stile="acciaio")


def costruisci_camion(cfg):
    L, W, g, r = cfg["L"], cfg["W"], cfg["g"], cfg["r"]
    cab_len, cab_h, hood, bed_h = cfg["cab_len"], cfg["cab_h"], cfg["hood"], cfg["bed_h"]
    sponde, telone = cfg.get("sponde", "legno"), cfg.get("telone", False)
    xf, xr = L / 2 - r * 2.4, -L / 2 + r * 3.0
    x_cab0, xc1 = L / 2 - hood - cab_len, L / 2 - hood
    belt = g + 0.78

    # Cabina chiusa pulita (mesh singola manifold!)
    def sezione(x):
        uf = max(0.0, (x - (xc1 - 0.32)) / 0.32)
        h, zt, zb = W / 2 * (1.0 - 0.07 * uf ** 2), cab_h - 0.14 * uf ** 2, g + 0.10
        return [(0, zb), (h - 0.06, zb), (h + 0.02, (zb + zt) * 0.45), (h - 0.04, zt - 0.16), (h - 0.14, zt), (0, zt + 0.05)]

    def d_at(x, z):
        return interp([(zq, dq) for dq, zq in sezione(x)[1:4]], z)

    loft("vernice", [(x, specchia(sezione(x))) for x in linspace(x_cab0, xc1, 12)])
    scocca = build_part("Scocca", split_angle=44.0)
    if hood <= 0.0:
        taglia_passaruota(scocca, (xf,), r, W, depth=0.38, extra_r=0.06)

    # Sportelli della cabina e cabina scavata. Sul camion a cabina avanzata lo sportello sta sopra la ruota.
    x_d0, x_d1 = x_cab0 + 0.14, xc1 - 0.18
    if hood > 0:
        x_d1 = min(x_d1, xf - r - 0.18)                    # dietro il parafango
        zf = g + 0.14
    else:
        zf = max(g + 0.14, 2 * r + 0.17)
    z_taglio = cab_h - 0.24
    scava_abitacolo(scocca, [(x_d0, x_d1, zf, z_taglio, -W, W)])
    for n_p, s in ((0, -1), (1, 1)):
        porta_telaio(n_p, s, "vernice", d_at, x_d0 + 0.006, x_d1 - 0.006, zf + 0.004, z_taglio - 0.004,
                     (x_d0 + 0.08, x_d1 - 0.08, belt + 0.10, cab_h - 0.34), maniglia="cromo" if hood > 0 else "plastica")

    # Telaio, serbatoio, eventuale cofano lungo (camion 615) e parafanghi anteriori saldati continui!
    kit.box("plastica", -L / 2 + 0.2, L / 2 - 0.2, g - 0.1, g + 0.12, -W / 2 + 0.32, W / 2 - 0.32)
    kit.disc("ferro", x_cab0 - 0.55, g + 0.04, 0.22, W / 2 - 0.45, W / 2 - 0.08, seg=16)
    if hood > 0:
        hw_h = W / 2 - 0.34
        h_st = []
        for x in linspace(xc1 - 0.04, L / 2, 10):
            uf = max(0.0, (x - (L / 2 - 0.45)) / 0.45)
            h, zt, zb = hw_h * (1.0 - 0.14 * uf ** 2), belt + 0.06 - 0.16 * uf ** 1.5, g + 0.10
            h_st.append((x, specchia([(0, zb), (h - 0.05, zb), (h, zb + 0.16), (h, zt - 0.12), (h - 0.08, zt), (0, zt + 0.06)])))
        loft("vernice", h_st)
        for s in (1, -1):
            arco_continuo("vernice", xf, r, r + 0.05, r + 0.12,
                          *sorted((s * (W / 2 - 0.36), s * (W / 2 + 0.02))), n=22, t0=math.radians(8), t1=math.radians(172), crown=0.014)
    else:
        for s in (1, -1):
            arco_continuo("plastica", xf, r + 0.025, r + 0.055, r + 0.115,
                          *sorted((s * (W / 2 - 0.03), s * (W / 2 + 0.045))), n=22, crown=0.012)
    # dentro la cabina: panca, plancia, volante grande a sinistra
    w_in = W / 2 - 0.16
    kit.box("plastica", x_d0 + 0.10, x_d0 + 0.46, zf, zf + 0.30, -w_in + 0.06, w_in - 0.06)
    kit.box("interni", x_d0 + 0.06, x_d0 + 0.52, zf + 0.30, zf + 0.44, -w_in, w_in)
    kit.prism("interni", [(x_d0 + 0.01, zf + 0.40), (x_d0 + 0.13, zf + 0.40), (x_d0 + 0.08, belt + 0.50),
                          (x_d0 + 0.01, belt + 0.50)], -w_in, w_in)
    x_pl = x_d1 + 0.01
    kit.prism("interni", [(x_pl - 0.26, zf), (x_pl, zf), (x_pl, belt + 0.06), (x_pl - 0.26, belt + 0.10)], -w_in, w_in)
    kit.tube("plastica", (x_pl - 0.36, belt + 0.16, -w_in * 0.55), (x_pl - 0.32, belt + 0.10, -w_in * 0.55), 0.21, seg=12)
    kit.tube("plastica", (x_pl - 0.34, belt + 0.13, -w_in * 0.55), (x_pl - 0.20, belt - 0.04, -w_in * 0.55), 0.03, seg=6)
    build_part("Interni", split_angle=45.0)

    vetro_con_fondo("Vetro_Parabrezza", xc1 - 0.03, xc1 + 0.018, belt + 0.14, cab_h - 0.24, -W / 2 + 0.18, W / 2 - 0.18)
    vetro_con_fondo("Vetro_Lunotto", x_cab0 - 0.014, x_cab0 + 0.03, belt + 0.24, cab_h - 0.34, -W / 2 + 0.50, W / 2 - 0.50)
    # dettagli: tergicristalli, mascherina, predellini, maniglioni
    for s in (1, -1):
        kit.tube("griglia_nera", (xc1 + 0.03, belt + 0.16, s * 0.40 - 0.30), (xc1 + 0.03, belt + 0.56, s * 0.40 + 0.02), 0.012, seg=4)
        kit.box("ferro", x_d0 + 0.10, x_d1 - 0.10, zf - 0.34, zf - 0.30, *sorted((s * (W / 2 - 0.10), s * (W / 2 + 0.06))))   # predellino
        kit.tube("cromo", (x_d0 - 0.03, belt + 0.10, s * (W / 2 + 0.03)), (x_d0 - 0.03, belt + 0.62, s * (W / 2 + 0.03)), 0.014, seg=6)
    if hood <= 0:
        kit.box("griglia_nera", xc1 - 0.01, xc1 + 0.022, g + 0.34, belt - 0.06, -W / 2 + 0.42, W / 2 - 0.42)
        for zq in linspace(g + 0.40, belt - 0.12, 5):
            kit.box("cromo", xc1 + 0.018, xc1 + 0.034, zq - 0.012, zq + 0.012, -W / 2 + 0.46, W / 2 - 0.46)
    else:
        for dq in linspace(-0.26, 0.26, 7):
            kit.box("cromo", L / 2 - 0.015, L / 2 + 0.02, g + 0.20, belt - 0.12, dq - 0.014, dq + 0.014)
    build_part("Abitacolo")

    fl, xb1 = max(g + 0.12, 2 * r + 0.08), x_cab0 - 0.12
    kit.box(sponde, -L / 2, xb1, fl, fl + 0.12, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.06, W / 2), (-W / 2, -W / 2 + 0.06)):
        kit.box(sponde, -L / 2, xb1, fl + 0.12, fl + 0.12 + bed_h, d0, d1)
    kit.box(sponde, -L / 2, -L / 2 + 0.06, fl + 0.12, fl + 0.12 + bed_h, -W / 2, W / 2)
    kit.box(sponde, xb1 - 0.06, xb1, fl + 0.12, fl + 0.12 + bed_h + 0.30, -W / 2, W / 2)
    build_part("Mod_Cassone", bevel=0.01)
    if telone:
        zt0, zt1, wt_t = fl + 0.12 + bed_h, cab_h + 0.18, W / 2 - 0.02
        loft("telone", [(x, specchia([(0, zt0), (wt_t, zt0), (wt_t, zt1 - 0.25), (wt_t - 0.18, zt1 - 0.04), (0, zt1 + 0.08)]))
                        for x in linspace(-L / 2, xb1, 10)])
        build_part("Mod_Telone")

    _paraurti_curvo("plastica", L / 2, 1, lambda _x: W / 2 - (0.14 if hood > 0 else 0.0), 0.05, g + 0.02, g + 0.24, wrap=0.24)
    build_part("ParaurtiAnt")
    for s in (1, -1):
        d_f = s * (W / 2 - (0.42 if hood > 0 else 0.26))
        kit.tube("cromo", (L / 2 - 0.04, g + 0.42, d_f), (L / 2 + 0.025, g + 0.42, d_f), 0.10, seg=16)
        kit.tube("fanale", (L / 2 - 0.02, g + 0.42, d_f), (L / 2 + 0.035, g + 0.42, d_f), 0.085, seg=16)
        kit.box("fanale_rosso", -L / 2 - 0.020, -L / 2 + 0.03, fl - 0.16, fl, *sorted((s * (W / 2 - 0.12), s * (W / 2 - 0.42))))
    build_part("FariAnt")
    _specchietti_modulo(xc1 - 0.20, belt + 0.30, W, tinta="plastica", grandezza=1.35)
    return crea_ruote(W, r, xf, xr, tw=0.30, inset=0.05, stile="acciaio")


def costruisci_bus(cfg):
    L, W, g, belt, roof, r = cfg["L"], cfg["W"], cfg["g"], cfg["belt"], cfg["roof"], cfg["r"]
    xf, xr = L / 2 - 2.5, -L / 2 + 3.0
    xs = sorted({round(x, 3) for x in linspace(-L / 2, L / 2, 24) + [-L / 2 + 0.12, -L / 2 + 0.35, L / 2 - 0.35, L / 2 - 0.12]})
    st = []
    for x in xs:
        uf = max(0.0, (x - (L / 2 - 0.65)) / 0.65)
        ur = max(0.0, ((-L / 2 + 0.55) - x) / 0.55)
        h = W / 2 * (1.0 - 0.07 * uf ** 2 - 0.06 * ur ** 2)
        zt, zb = roof - 0.14 * uf ** 2 - 0.10 * ur ** 2, g + 0.10 * (uf ** 2 + ur ** 2)
        st.append((x, specchia([(0, zb), (h - 0.10, zb), (h + 0.02, zb + 0.30), (h + 0.02, zt - 0.26),
                                (h - 0.12, zt - 0.02), (h * 0.55, zt + 0.06), (0, zt + 0.08)])))
    loft("bianco_auto", st)
    scocca = build_part("Scocca", split_angle=44.0)
    taglia_passaruota(scocca, (xf, xr), r, W, depth=0.45, extra_r=0.06)

    # Vetri a lastre separate (si rompono una alla volta) su una fascia scura; porte a destra, disegnate
    zv0, zv1 = belt, roof - 0.36
    xa, xb_ = -L / 2 + 0.45, L / 2 - 0.42
    porte_bus = [(L / 2 - 1.95, L / 2 - 0.80), (-0.75, 0.55)]
    n_v = 0
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.030), s * (W / 2 - 0.02)))
        e0, e1 = sorted((s * (W / 2 + 0.022), s * (W / 2 - 0.02)))
        kit.box("plastica", xa - 0.04, xb_ + 0.04, zv0 - 0.04, zv1 + 0.04, e0, e1)
        kit.box("verde_fse", -L / 2 + 0.25, L / 2 - 0.25, g + 0.28, g + 0.64, d0, d1)
        tratti, x_c = [], xa
        for pa, pb in (sorted(porte_bus) if s > 0 else []):
            tratti.append((x_c, pa - 0.05, False))
            tratti.append((pa, pb, True))
            x_c = pb + 0.05
        tratti.append((x_c, xb_, False))
        for ta, tb, porta in tratti:
            if porta:                                     # porta a due ante: vetro alto, telaio e gradino
                zp0 = g + 0.30
                p0, p1 = sorted((s * (W / 2 + 0.034), s * (W / 2 - 0.02)))
                kit.box("plastica", ta - 0.03, tb + 0.03, zp0 - 0.04, zv1 + 0.06, p0, p1)
                tm = (ta + tb) / 2
                for va, vb in ((ta + 0.05, tm - 0.03), (tm + 0.03, tb - 0.05)):
                    q0, q1 = sorted((s * (W / 2 + 0.042), s * (W / 2 + 0.010)))
                    vetro_con_fondo("Vetro_Lato%d" % n_v, va, vb, zp0 + 0.10, zv1, q0, q1, asse="d")
                    n_v += 1
                q0, q1 = sorted((s * (W / 2 + 0.046), s * (W / 2 + 0.030)))
                kit.box("cromo", tm - 0.10, tm - 0.07, zp0 + 0.75, zp0 + 1.15, q0, q1)
                kit.box("cromo", tm + 0.07, tm + 0.10, zp0 + 0.75, zp0 + 1.15, q0, q1)
            else:
                n = max(1, int(round((tb - ta) / 1.45)))
                for k in range(n):
                    va = ta + (tb - ta) * k / n + 0.03
                    vb = ta + (tb - ta) * (k + 1) / n - 0.03
                    vetro_con_fondo("Vetro_Lato%d" % n_v, va, vb, zv0, zv1, d0, d1, asse="d")
                    n_v += 1
    vetro_con_fondo("Vetro_Parabrezza", L / 2 - 0.02, L / 2 + 0.022, 1.05, roof - 0.30, -W / 2 + 0.20, W / 2 - 0.20)
    vetro_con_fondo("Vetro_Lunotto", -L / 2 - 0.022, -L / 2 + 0.02, 1.60, roof - 0.38, -W / 2 + 0.24, W / 2 - 0.24)
    # tabella della linea, tergicristalli, griglia del motore dietro, sportelli dei bagagli, frecce laterali
    kit.box("plastica", L / 2 - 0.02, L / 2 + 0.026, roof - 0.27, roof - 0.07, -0.80, 0.80)
    kit.box("freccia", L / 2 + 0.024, L / 2 + 0.030, roof - 0.24, roof - 0.10, -0.70, 0.70)
    for d_a, d_b in ((-0.95, -0.15), (0.10, 0.90)):
        kit.tube("plastica", (L / 2 + 0.035, 1.10, d_a), (L / 2 + 0.035, 1.22, d_b), 0.014, seg=4)
    for k in range(5):
        zk = g + 0.86 + 0.11 * k
        kit.box("plastica", -L / 2 - 0.024, -L / 2 + 0.02, zk, zk + 0.06, -0.80, 0.80)
    kit.box("targa", -L / 2 - 0.026, -L / 2 + 0.02, g + 0.36, g + 0.48, -0.26, 0.26)
    kit.box("targa", L / 2 - 0.02, L / 2 + 0.026, g + 0.30, g + 0.42, -0.26, 0.26)
    for s in (1, -1):
        q0, q1 = sorted((s * (W / 2 + 0.034), s * (W / 2 + 0.010)))
        for xs_ in (xr + r + 0.45, xr + r + 1.75):
            if xs_ + 1.1 < xf - r - 0.2:
                kit.box("plastica", xs_, xs_ + 1.10, g + 0.66, g + 0.68, q0, q1)
                kit.box("plastica", xs_, xs_ + 0.02, g + 0.30, g + 0.68, q0, q1)
                kit.box("plastica", xs_ + 1.08, xs_ + 1.10, g + 0.30, g + 0.68, q0, q1)
        for xs_ in (-L / 2 + 0.9, 0.9, L / 2 - 0.6):
            kit.box("freccia", xs_, xs_ + 0.10, g + 0.70, g + 0.75, q0, q1)
    build_part("Abitacolo")

    loft("bianco_auto", [
        (x, specchia([(0, roof + 0.04), (0.86, roof + 0.04), (0.72, roof + 0.28), (0, roof + 0.31)]))
        for x in linspace(-1.6, 1.6, 8)
    ])
    build_part("Mod_Clima")

    _paraurti_curvo("plastica", L / 2, 1, lambda _x: W / 2 - 0.05, 0.06, g, g + 0.28, wrap=0.34)
    build_part("ParaurtiAnt")
    _paraurti_curvo("plastica", -L / 2, -1, lambda _x: W / 2 - 0.05, 0.06, g, g + 0.28, wrap=0.34)
    build_part("ParaurtiPost")
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 - 0.18), s * (W / 2 - 0.50)))
        kit.box("fanale", L / 2 - 0.04, L / 2 + 0.025, g + 0.32, g + 0.50, d0, d1)
        kit.box("fanale_rosso", -L / 2 - 0.025, -L / 2 + 0.04, g + 0.38, g + 0.72, d0, d1)
    build_part("FariAnt")
    _specchietti_modulo(L / 2 - 0.22, 2.15, W, tinta="plastica", grandezza=1.5)
    return crea_ruote(W, r, xf, xr, tw=0.32, inset=0.06, stile="acciaio")


def costruisci_ape(cfg):
    """Apetta Car 50/TM: cabina curva esatta, vetri 100% a filo fiancata, parafango saldato liscio!"""
    L, W, g, r = cfg["L"], cfg["W"], cfg["g"], cfg["r"]
    x_cab0, x_cab1 = 0.26, 1.50
    xf_w = x_cab1 - 0.16

    def ape_h(x):
        t = max(0.0, min(1.0, (x - x_cab0) / (x_cab1 - x_cab0)))
        return 0.62 * (1.0 - 0.56 * (t ** 1.75))

    def ape_zb(x):
        t = max(0.0, min(1.0, (x - x_cab0) / (x_cab1 - x_cab0)))
        return g + 0.14 * (t ** 2.0)

    def ape_zt(x):
        t = max(0.0, min(1.0, (x - x_cab0) / (x_cab1 - x_cab0)))
        return 1.72 - 0.72 * (max(0.0, t - 0.52) / 0.48) ** 1.35

    # 1) Cabina scolpita ad alta densità (zero ritiro Subsurf -> vetri perfettamente aderenti!)
    c_st = []
    for x in linspace(x_cab0, x_cab1, 18):
        h, zb, zt = ape_h(x), ape_zb(x), ape_zt(x)
        dh = max(0.18, zt - zb)
        half = [
            (0, zb),
            (h * 0.78, zb),
            (h, zb + dh * 0.15),
            (h + 0.020, zb + dh * 0.42),
            (h - 0.015, zb + dh * 0.74),
            (h - 0.055, zt - 0.08),
            (h * 0.68, zt),
            (0, zt + 0.042),
        ]
        c_st.append((x, specchia(half)))
    loft("vernice", c_st)

    scocca = build_part("Scocca", split_angle=45.0)

    # 1b) Sportelli veri e cabina vuota (sedile, manubrio), come sulle auto
    def d_at(x, z):
        h, zb, zt = ape_h(x), ape_zb(x), ape_zt(x)
        dh = max(0.18, zt - zb)
        return interp([(zb, h * 0.78), (zb + dh * 0.15, h), (zb + dh * 0.42, h + 0.020),
                       (zb + dh * 0.74, h - 0.015), (zt - 0.08, h - 0.055), (zt, h * 0.68)], z)

    x_d0, x_d1, zf, z_pt = 0.36, 1.00, g + 0.20, 1.54
    scava_abitacolo(scocca, [
        (x_d0, x_d1, zf, z_pt, -1.0, 1.0),
        (0.31, 1.03, g + 0.10, 1.48, -0.38, 0.38),
        (1.00, 1.18, g + 0.14, 1.30, -0.30, 0.30),
        (1.16, 1.32, 0.55, 1.20, -0.26, 0.26),
        (1.05, 1.19, 1.30, 1.80, -0.27, 0.27),            # l'apertura del parabrezza
        (1.17, 1.33, 1.10, 1.70, -0.21, 0.21),
    ])
    gioco = 0.006
    for n_p, s in ((0, -1), (1, 1)):
        porta_telaio(n_p, s, "vernice", d_at, x_d0 + gioco, x_d1 - gioco, zf + gioco, z_pt - gioco,
                     (x_d0 + 0.07, x_d1 - 0.09, 1.08, z_pt - 0.07), sp=0.035)

    kit.box("interni", 0.36, 0.74, g + 0.10, 0.60, -0.37, 0.37)                 # sedile
    kit.box("interni", 0.32, 0.42, 0.60, 1.12, -0.37, 0.37)
    kit.box("plastica", 1.02, 1.17, 0.86, 1.00, -0.32, 0.32)                    # cruscotto
    kit.tube("ferro", (1.24, 0.56, 0.0), (1.04, 1.02, 0.0), 0.022, seg=6)       # piantone e manubrio
    kit.tube("plastica", (1.04, 1.02, -0.24), (1.04, 1.02, 0.24), 0.016, seg=6)
    kit.box("plastica", 0.80, 1.20, g + 0.10, g + 0.115, -0.30, 0.30)           # tappetino
    build_part("Interni", bevel=0.010)

    # Parafango anteriore continuo + forcella
    arco_continuo("vernice", xf_w, r, r + 0.032, r + 0.072, -0.095, 0.095, n=22, t0=math.radians(8), t1=math.radians(172), crown=0.014)
    kit.tube("ferro", (xf_w, r, 0.0), (xf_w - 0.06, r + 0.34, 0.0), 0.026, seg=10)
    build_part("DettagliScocca", split_angle=45.0)

    # 2) Parabrezza curvo (pezzo a sé: si rompe) e lunotto della cabina
    ws_rings = []
    for t in linspace(0.0, 1.0, 9):
        xw = 1.44 - 0.42 * t
        zt_s = ape_zt(xw)
        hw_w = ape_h(xw) * 0.72
        half = [(0, zt_s - 0.045), (hw_w, zt_s - 0.045), (hw_w, zt_s + 0.014),
                (hw_w * 0.55, zt_s + 0.042), (0, zt_s + 0.054)]
        ws_rings.append([(xw + 0.042 - 0.022 * (abs(d) / max(hw_w, 0.1)) ** 2, d, z) for d, z in specchia(half)])
    loft_3d("vetro_auto", ws_rings, cap_start=True, cap_end=True)
    build_part("Vetro_Parabrezza", split_angle=48.0)

    vetro_con_fondo("Vetro_Lunotto", x_cab0 - 0.014, x_cab0 + 0.02, 1.12, 1.50, -0.36, 0.36)
    kit.tube("plastica", (1.40, ape_zt(1.40) + 0.075, -0.02), (1.20, ape_zt(1.20) + 0.085, 0.20), 0.009, seg=4)   # tergicristallo
    kit.box("targa", -L / 2 - 0.02, -L / 2 + 0.005, g + 0.54, g + 0.66, -0.13, 0.13)
    build_part("Abitacolo", split_angle=48.0)

    # 3) Faro tondo cromato centrale + frecce + paraurti anteriore in plastica
    kit.tube("cromo", (1.42, 0.80, 0.0), (1.53, 0.80, 0.0), 0.102, seg=18)
    kit.tube("fanale", (1.45, 0.80, 0.0), (1.545, 0.80, 0.0), 0.084, seg=18)
    for s in (1, -1):
        kit.box("freccia", 1.38, 1.46, 0.72, 0.80, *sorted((s * 0.16, s * 0.26)))
    fascia_curva("plastica", lambda d: 1.50 - 0.14 * (d / 0.38) ** 2, -0.36, 0.36, g + 0.16, g + 0.28, 0.045, sgn_x=1, seg=8)
    build_part("FariAnt")
    _specchietti_modulo(0.98, 1.15, 2.0 * ape_h(0.98) + 0.04, tinta="plastica", grandezza=0.82)

    # 4) Cassone posteriore dettagliato con nervature e fanalini
    kit.box("plastica", -L / 2 + 0.08, x_cab0, g, g + 0.08, -0.32, 0.32)
    kit.box("vernice", -L / 2, x_cab0 - 0.04, g + 0.24, g + 0.32, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.045, W / 2), (-W / 2, -W / 2 + 0.045)):
        kit.box("vernice", -L / 2, x_cab0 - 0.04, g + 0.32, g + 0.72, d0, d1)
    kit.box("vernice", -L / 2, -L / 2 + 0.045, g + 0.32, g + 0.72, -W / 2, W / 2)
    # Nervature orizzontali esterne sponde
    for s in (1, -1):
        kit.box("plastica", -L / 2 + 0.02, x_cab0 - 0.06, g + 0.69, g + 0.73, *sorted((s * (W / 2 - 0.05), s * (W / 2 + 0.015))))
        kit.box("fanale_rosso", -L / 2 - 0.018, -L / 2 + 0.01, g + 0.38, g + 0.50, *sorted((s * 0.24, s * 0.42)))
        kit.box("freccia", -L / 2 - 0.018, -L / 2 + 0.01, g + 0.38, g + 0.50, *sorted((s * 0.43, s * 0.54)))
    build_part("Mod_Cassone", bevel=0.008)

    xr, dr = -L / 2 + 0.58, W / 2 - 0.20
    return crea_ruote(W, r, xf_w, xr, tw=0.095, pairs=[(xf_w, 0.048), (xf_w, -0.048), (xr, dr), (xr, -dr)], stile="acciaio")


def costruisci_vespa(cfg):
    """Vespetta 50/PX scolpita: scudo curvo con nasello, pance a goccia, sella sagomata e parafango saldato!"""
    r = 0.21
    xf, xr = 0.70, -0.58
    cassetta = cfg.get("cassetta", False)

    # 1) Scudo anteriore curvo + nasello centrale iconico + pedana continua + pance posteriori a goccia!
    sc_rings = []
    for t in linspace(0.0, 1.0, 10):
        x = 0.44 + 0.24 * t
        z0 = 0.22 + 0.20 * (t ** 1.4)
        z1 = 0.94 + 0.06 * t
        w_s = 0.22 + 0.11 * math.sin(math.pi * t) ** 0.7
        half = [
            (0.0, z0),
            (w_s * 0.78, z0 + 0.08),
            (w_s, (z0 + z1) * 0.48),
            (w_s * 0.82, z1 - 0.07),
            (0.0, z1),
        ]
        # Leggera curva verso dietro sui bordi esterni dello scudo
        sc_rings.append([(x - 0.06 * (abs(d) / max(w_s, 0.1)) ** 2, d, z) for d, z in specchia(half)])
    loft_3d("vernice", sc_rings, cap_start=True, cap_end=True)

    # Nasello centrale Vespa sul fronte dello scudo
    nas_st = []
    for t in linspace(0.0, 1.0, 7):
        z = 0.46 + 0.44 * t
        w_n = 0.062 - 0.022 * t
        x_f = 0.695 - 0.045 * t
        nas_st.append([(x_f - 0.05, -w_n, z), (x_f, -w_n * 0.7, z), (x_f + 0.022, 0.0, z),
                       (x_f, w_n * 0.7, z), (x_f - 0.05, w_n, z)])
    loft_3d("vernice", nas_st, cap_start=True, cap_end=True)

    # Pedana piatta con tunnel centrale + listelli antiscivolo in gomma
    loft("vernice", [
        (x, specchia([(0, 0.20), (0.23, 0.21), (0.24, 0.26), (0.09, 0.27), (0.06, 0.34), (0, 0.35)]))
        for x in linspace(-0.36, 0.54, 8)
    ])

    # Pance posteriori arrotondate a goccia (14 stazioni lisce -> zero faccette!)
    p_rings = []
    for t in linspace(0.0, 1.0, 14):
        x = -0.88 + 0.74 * t
        w_p = 0.09 + 0.24 * math.sin(math.pi * t) ** 0.75
        zb = 0.27 + 0.14 * (1.0 - math.sin(math.pi * t))
        zt = 0.76 - 0.12 * ((t - 0.45) ** 2)
        half = [
            (0.0, zb),
            (w_p * 0.70, zb + 0.04),
            (w_p, (zb + zt) * 0.46),
            (w_p * 0.85, zt - 0.06),
            (w_p * 0.48, zt),
            (0.0, zt + 0.022),
        ]
        p_rings.append([(x, d, z) for d, z in specchia(half)])
    loft_3d("vernice", p_rings, cap_start=True, cap_end=True)

    # Parafango anteriore CONTINUO saldato a conchiglia (zero bruco!)
    arco_continuo("vernice", xf, r, r + 0.032, r + 0.082, -0.098, 0.098, n=24, t0=math.radians(8), t1=math.radians(172), crown=0.018)
    build_part("Scocca", split_angle=50.0)

    # 2) Sella bicilindrica sagomata in pelle scura (poggia perfettamente sulle pance!) + manubrio + faro
    sella_rings = []
    for t in linspace(0.0, 1.0, 10):
        x = -0.78 + 0.58 * t
        w_s = 0.105 + 0.055 * math.sin(math.pi * t) ** 0.65
        zb = 0.70
        zt = 0.825 + 0.030 * math.sin(math.pi * t * 0.9) - 0.018 * (t ** 2)
        half = [(0, zb), (w_s, zb + 0.01), (w_s * 1.04, (zb + zt) * 0.52), (w_s * 0.76, zt - 0.01), (0, zt + 0.012)]
        sella_rings.append([(x, d, z) for d, z in specchia(half)])
    loft_3d("interni", sella_rings, cap_start=True, cap_end=True)
    # Piccola marmitta cromata sotto la pancia destra
    kit.tube("cromo", (-0.42, 0.24, -0.14), (-0.76, 0.27, -0.15), 0.024, 0.028, seg=10)

    # Listelli gomma pedana + cinghia passeggero
    for s in (1, -1):
        kit.box("gomma", -0.26, 0.40, 0.255, 0.272, *sorted((s * 0.12, s * 0.16)))
        kit.box("gomma", -0.22, 0.36, 0.255, 0.272, *sorted((s * 0.18, s * 0.21)))

    # Forcella cromata, piantone, manubrio verniciato carenato, manopole, faro tondo cromato, specchietto!
    kit.tube("cromo", (xf, r, 0.0), (0.60, 1.03, 0.0), 0.028, seg=12)
    kit.tube("vernice", (0.60, 1.05, -0.26), (0.60, 1.05, 0.26), 0.038, 0.026, seg=12)
    kit.tube("gomma", (0.60, 1.05, -0.36), (0.60, 1.05, -0.25), 0.022, seg=10)
    kit.tube("gomma", (0.60, 1.05, 0.25), (0.60, 1.05, 0.36), 0.022, seg=10)
    kit.ball("vernice", 0.61, 1.05, 0.0, 0.095, seg=16)
    kit.tube("cromo", (0.65, 1.05, 0.0), (0.725, 1.05, 0.0), 0.072, seg=18)
    kit.tube("fanale", (0.68, 1.05, 0.0), (0.742, 1.05, 0.0), 0.058, seg=18)
    # Specchietto tondo cromato sinistro
    kit.tube("cromo", (0.60, 1.07, 0.19), (0.62, 1.24, 0.25), 0.008, seg=8)
    kit.disc("cromo", 0.62, 1.25, 0.052, 0.23, 0.26, seg=14)
    # Fanale posteriore rosso con cornice cromata
    kit.box("cromo", -0.905, -0.85, 0.585, 0.695, -0.062, 0.062)
    kit.box("fanale_rosso", -0.912, -0.86, 0.595, 0.685, -0.052, 0.052)
    build_part("Abitacolo", split_angle=50.0)

    if cassetta:
        loft("bianco_auto", [
            (-0.96, specchia([(0, 0.85), (0.25, 0.85), (0.25, 1.22), (0.21, 1.26), (0, 1.27)])),
            (-0.46, specchia([(0, 0.85), (0.25, 0.85), (0.25, 1.22), (0.21, 1.26), (0, 1.27)])),
        ])
        build_part("Mod_Cassetta", bevel=0.012)

    return crea_ruote(0.42, r, xf, xr, tw=0.085, pairs=[(xf, 0.042), (xf, -0.042), (xr, 0.042), (xr, -0.042)], stile="acciaio")


def costruisci_moto(cfg):
    r, xf, xr = 0.31, 0.74, -0.70
    t_st = []
    for u in linspace(0.0, 1.0, 10):
        x = -0.14 + 0.70 * u
        w = 0.09 + 0.135 * math.sin(math.pi * u) ** 0.72
        zb, zt = 0.78 + 0.06 * u, 0.90 + 0.175 * math.sin(math.pi * u) ** 0.68
        t_st.append((x, specchia([(0, zb), (w, (zb + zt) * 0.45), (w * 0.75, zt - 0.02), (0, zt + 0.03)])))
    loft("vernice", t_st)
    loft("vernice", [
        (-1.02, specchia([(0, 0.86), (0.06, 0.88), (0.05, 0.94), (0, 0.95)])),
        (-0.70, specchia([(0, 0.82), (0.13, 0.85), (0.11, 0.96), (0, 0.98)])),
    ])
    arco_continuo("vernice", xf, r, r + 0.026, r + 0.062, -0.082, 0.082, n=20, t0=math.radians(28), t1=math.radians(152), crown=0.012)
    build_part("Scocca", split_angle=50.0)

    loft("interni", [
        (-0.74, specchia([(0, 0.84), (0.12, 0.86), (0.10, 0.95), (0, 0.97)])),
        (-0.44, specchia([(0, 0.82), (0.14, 0.84), (0.11, 0.90), (0, 0.92)])),
        (-0.14, specchia([(0, 0.83), (0.13, 0.85), (0.11, 0.92), (0, 0.94)])),
    ])
    # motore: carter, cilindro alettato, coperchi, radiatore; telaio a tubi, forcellone, ammortizzatori, pedane
    kit.box("ferro", -0.26, 0.26, 0.34, 0.56, -0.12, 0.12)
    kit.disc("ferro", 0.10, 0.46, 0.155, -0.15, 0.15, seg=14)
    kit.disc("cromo", 0.10, 0.46, 0.105, -0.175, 0.175, seg=14)
    kit.disc("cromo", -0.14, 0.45, 0.085, -0.165, 0.165, seg=12)
    kit.box("ferro", 0.00, 0.20, 0.56, 0.79, -0.085, 0.085)
    for k in range(6):
        zk = 0.585 + 0.034 * k
        kit.box("cromo", -0.025, 0.225, zk, zk + 0.013, -0.115, 0.115)
    kit.box("plastica", 0.30, 0.335, 0.50, 0.82, -0.13, 0.13)
    for d in (0.10, -0.10):
        kit.tube("ferro", (0.47, 0.98, d * 0.3), (-0.20, 0.80, d), 0.022, seg=6)
        kit.tube("ferro", (0.45, 0.94, d * 0.3), (0.26, 0.38, d), 0.022, seg=6)
        kit.tube("ferro", (-0.20, 0.80, d), (-0.24, 0.42, d), 0.022, seg=6)
        kit.tube("ferro", (-0.22, 0.48, d), (xr, r, d * 1.05), 0.030, seg=8)
        kit.tube("cromo", (-0.40, 0.82, d * 1.5), (xr + 0.10, r + 0.05, d * 1.5), 0.020, seg=6)
        kit.tube("plastica", (-0.40, 0.82, d * 1.5), (xr + 0.33, r + 0.26, d * 1.5), 0.032, seg=6)
        kit.tube("plastica", (-0.12, 0.36, d * 1.3), (-0.12, 0.36, d * 2.6), 0.015, seg=5)
        kit.tube("plastica", (-0.48, 0.52, d * 1.3), (-0.48, 0.52, d * 2.3), 0.013, seg=5)
        kit.tube("plastica", (0.50, 1.09, d * 3.0), (0.46, 1.25, d * 3.4), 0.008, seg=4)
        kit.box("plastica", 0.445, 0.465, 1.22, 1.30, *sorted((d * 2.9, d * 4.1)))
    kit.tube("plastica", (0.53, 1.09, 0.0), (0.50, 1.16, 0.0), 0.055, seg=10)
    kit.box("plastica", -1.07, -1.02, 0.66, 0.86, -0.02, 0.02)
    kit.box("targa", -1.085, -1.07, 0.66, 0.80, -0.09, 0.09)
    for d in (0.09, -0.09):
        kit.tube("cromo", (xf, r, d), (0.50, 1.06, d), 0.026, seg=10)
    kit.tube("plastica", (0.50, 1.09, -0.37), (0.50, 1.09, 0.37), 0.022, seg=8)
    kit.tube("cromo", (0.55, 0.98, 0.0), (0.67, 0.98, 0.0), 0.095, seg=18)
    kit.tube("fanale", (0.59, 0.98, 0.0), (0.688, 0.98, 0.0), 0.080, seg=18)
    kit.box("fanale_rosso", -1.04, -1.00, 0.87, 0.93, -0.05, 0.05)
    kit.tube("cromo", (0.15, 0.42, 0.17), (-0.30, 0.36, 0.18), 0.032, seg=10)
    kit.tube("cromo", (-0.30, 0.36, 0.18), (-0.98, 0.56, 0.19), 0.045, 0.055, seg=12)
    build_part("Abitacolo")

    stile = cfg.get("stile", "naked")
    if stile == "sport":                                    # carena e cupolino
        c_st = []
        for u in linspace(0.0, 1.0, 6):
            x = 0.20 + 0.56 * u
            w = 0.17 - 0.09 * u * u
            z0, z1 = 0.50 + 0.30 * u, 1.02 + 0.10 * math.sin(math.pi * u)
            c_st.append((x, specchia([(0, z0), (w, z0 + 0.04), (w + 0.02, (z0 + z1) * 0.5), (w * 0.8, z1 - 0.03), (0, z1)])))
        loft("vernice", c_st)
        kit.prism("vernice", [(-1.06, 0.92), (-0.66, 0.90), (-0.66, 1.00), (-1.10, 1.06)], -0.09, 0.09)
        build_part("Mod_Carena", split_angle=50.0)
        kit.prism("vetro_auto", [(0.50, 1.10), (0.70, 1.06), (0.56, 1.24), (0.46, 1.26)], -0.11, 0.11)
        build_part("Vetro_Parabrezza", split_angle=50.0)   # cupolino: si rompe come i vetri delle auto
    elif stile == "enduro":                                 # parafango alto, becco, paramani
        kit.prism("vernice", [(0.52, 0.80), (1.02, 0.74), (1.04, 0.78), (0.56, 0.88)], -0.07, 0.07)
        for s_ in (1, -1):
            d0, d1 = sorted((s_ * 0.27, s_ * 0.40))
            kit.box("plastica", 0.50, 0.58, 1.05, 1.13, d0, d1)
        kit.box("plastica", -1.02, -0.72, 0.96, 0.99, -0.13, 0.13)
        kit.box("ferro", -0.30, 0.30, 0.30, 0.34, -0.14, 0.14)
        build_part("Mod_Enduro", bevel=0.008)
    elif stile == "viaggio":                                # parabrezza, borse laterali, schienale
        kit.prism("vetro_auto", [(0.56, 1.06), (0.62, 1.04), (0.52, 1.42), (0.48, 1.42)], -0.24, 0.24)
        build_part("Vetro_Parabrezza", split_angle=50.0)
        for d_ in (0.16, -0.16):
            kit.tube("cromo", (0.52, 1.02, d_), (0.57, 1.12, d_), 0.010, seg=4)
        for s_ in (1, -1):
            d0, d1 = sorted((s_ * 0.13, s_ * 0.30))
            kit.box("interni", -1.00, -0.56, 0.52, 0.82, d0, d1)
            kit.box("cromo", -0.98, -0.58, 0.82, 0.835, d0, d1)
        kit.box("interni", -0.86, -0.78, 0.96, 1.20, -0.12, 0.12)
        build_part("Mod_Viaggio", bevel=0.012)
    return crea_ruote(0.42, r, xf, xr, tw=0.09, pairs=[(xf, 0.045), (xf, -0.045), (xr, 0.045), (xr, -0.045)], stile="sport")


def costruisci_quad(cfg):
    r, xf, xr, W = 0.27, 0.58, -0.56, 1.10
    st = []
    for u in linspace(0.0, 1.0, 8):
        x = -0.86 + 1.74 * u
        w = 0.20 + 0.10 * math.sin(math.pi * u) ** 0.8
        zb, zt = 0.40 + 0.04 * u, 0.70 + 0.16 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7
        st.append((x, specchia([(0, zb), (w, zb + 0.03), (w + 0.02, (zb + zt) * 0.5), (w * 0.75, zt - 0.02), (0, zt)])))
    loft("vernice", st)
    for wx, x0, x1 in ((xf, xf - 0.30, xf + 0.32), (xr, xr - 0.32, xr + 0.30)):       # parafanghi larghi
        for s_ in (1, -1):
            d0, d1 = sorted((s_ * 0.22, s_ * (W / 2 + 0.04)))
            kit.prism("vernice", [(x0, r * 2 + 0.03), (x1, r * 2 + 0.03), (x1 - 0.06, r * 2 + 0.09), (x0 + 0.06, r * 2 + 0.09)], d0, d1)
    build_part("Scocca", split_angle=50.0)
    kit.box("interni", -0.56, -0.02, 0.80, 0.88, -0.17, 0.17)                           # sella
    kit.box("ferro", -0.36, 0.34, 0.26, 0.44, -0.16, 0.16)                              # motore
    kit.tube("ferro", (0.30, 0.74, 0), (0.22, 1.02, 0), 0.03, seg=8)
    kit.tube("plastica", (0.22, 1.03, -0.38), (0.22, 1.03, 0.38), 0.022, seg=8)
    for s_ in (1, -1):
        kit.tube("cromo", (0.84, 0.66, s_ * 0.14), (0.90, 0.66, s_ * 0.14), 0.06, seg=12)
        kit.tube("fanale", (0.86, 0.66, s_ * 0.14), (0.915, 0.66, s_ * 0.14), 0.048, seg=12)
        kit.tube("ferro", (xf, r, s_ * 0.20), (xf, r, s_ * (W / 2 - 0.10)), 0.03, seg=6)
        kit.tube("ferro", (xr, r, s_ * 0.20), (xr, r, s_ * (W / 2 - 0.10)), 0.03, seg=6)
    kit.box("fanale_rosso", -0.88, -0.85, 0.60, 0.66, -0.12, 0.12)
    for xa, xb in ((0.50, 0.92), (-0.90, -0.58)):                                       # portapacchi
        for s_ in (1, -1):
            kit.tube("ferro", (xa, 0.90, s_ * 0.20), (xb, 0.90, s_ * 0.20), 0.014, seg=6)
        for xq in (xa, xb):
            kit.tube("ferro", (xq, 0.90, -0.20), (xq, 0.90, 0.20), 0.014, seg=6)
            kit.tube("ferro", (xq, 0.76, 0.0), (xq, 0.90, 0.0), 0.014, seg=6)
    kit.tube("cromo", (-0.20, 0.36, 0.17), (-0.84, 0.46, 0.19), 0.035, 0.045, seg=10)
    build_part("Abitacolo")
    d = W / 2 - 0.10
    return crea_ruote(W, r, xf, xr, tw=0.22, pairs=[(xf, d), (xf, -d), (xr, d), (xr, -d)], stile="acciaio")


def costruisci_trattore(cfg):
    rf, rr, xf, xr = 0.42, 0.72, 1.12, -0.50
    c_st = []
    for x in linspace(-0.22, 1.70, 12):
        uf = max(0.0, (x - 1.35) / 0.35)
        h, zb, zt = 0.39 * (1.0 - 0.18 * uf ** 2), 0.56 + 0.06 * uf, 1.34 - 0.14 * uf ** 1.5
        c_st.append((x, specchia([(0, zb), (h - 0.05, zb), (h, (zb + zt) * 0.5), (h - 0.06, zt - 0.06), (0, zt + 0.05)])))
    loft("vernice", c_st)
    for s in (1, -1):
        arco_continuo("vernice", xr, rr, rr + 0.070, rr + 0.135, *sorted((s * 0.62, s * 1.10)),
                      n=22, t0=math.radians(10), t1=math.radians(170), crown=0.016)
    build_part("Scocca", split_angle=45.0)

    kit.box("griglia_nera", 1.67, 1.715, 0.72, 1.16, -0.26, 0.26)
    for s in (1, -1):
        kit.tube("cromo", (1.42, 1.02, s * 0.44), (1.54, 1.02, s * 0.44), 0.075, seg=16)
        kit.tube("fanale", (1.45, 1.02, s * 0.44), (1.555, 1.02, s * 0.44), 0.062, seg=16)
        kit.tube("ferro", (-0.86, 0.90, s * 0.55), (-0.86, 2.38, s * 0.55), 0.042, seg=10)
    kit.tube("ferro", (-0.86, 2.38, -0.55), (-0.86, 2.38, 0.55), 0.042, seg=10)
    kit.tube("ferro", (1.20, 1.25, 0.22), (1.20, 1.98, 0.22), 0.048, seg=12)
    kit.box("plastica", -0.78, -0.22, 0.52, 0.90, -0.48, 0.48)
    kit.box("interni", -0.76, -0.42, 0.90, 1.32, -0.28, 0.28)
    kit.tube("plastica", (-0.12, 1.18, 0), (0.06, 1.56, 0), 0.030, seg=8)
    kit.disc("plastica", 0.06, 1.56, 0.18, -0.02, 0.02, seg=16)
    build_part("Abitacolo")

    out = []
    for i, (x, d, r, tw) in enumerate(((xf, 0.62, rf, 0.22), (xf, -0.62, rf, 0.22), (xr, 0.85, rr, 0.38), (xr, -0.85, rr, 0.38))):
        _ruota_3d(x, r, r, d, tw, stile="lega8", mat_cerchio="vernice")
        out.append(build_part("Ruota%d" % i, split_angle=55.0))
    return out


BUILDERS = {
    "auto": costruisci_auto,
    "furgone": costruisci_furgone,
    "camion": costruisci_camion,
    "bus": costruisci_bus,
    "ape": costruisci_ape,
    "vespa": costruisci_vespa,
    "moto": costruisci_moto,
    "quad": costruisci_quad,
    "trattore": costruisci_trattore,
}


# ---- costruzione ed esportazione ----------------------------------------------------------------
def costruisci(model_id):
    arch_name = MAPPA.get(model_id, model_id)
    cfg = ARCHETIPI[arch_name]
    kit.start()
    BUILDERS[cfg["tipo"]](cfg)
    objs = [o for o in kit.collection().objects if o.type == "MESH"]
    for o in objs:
        o.rotation_euler = (0, 0, -math.pi / 2)    # muso da +X a -Y (in Unity: +Z)
    bpy.context.view_layer.update()
    for o in objs:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if o.name.startswith("Ruota"):
            bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    per_nome = {o.name: o for o in objs}
    for o in objs:                                 # sportelli: l'origine va sulla cerniera, così in Unity ruotano lì
        if "cerniera" in o:
            cx, cy, cz = o["cerniera"]
            perno = Vector((cy, -cx, cz))          # la stessa rotazione di -90° fatta sopra
            o.data.transform(Matrix.Translation(-perno))
            o.location = perno
    bpy.context.view_layer.update()
    for o in objs:                                 # vetro, modanature e strisce seguono il loro sportello
        gen = per_nome.get(o.get("genitore", ""))
        if gen is not None:
            o.parent = gen
            o.matrix_parent_inverse = gen.matrix_world.inverted()
    bpy.context.view_layer.update()
    return objs


def apri_porte(objs, gradi=62.0):
    """Solo per le anteprime: spalanca gli sportelli come farà Unity."""
    for o in objs:
        if o.name.startswith("Porta") and "cerniera" in o:
            o.rotation_euler = (0, 0, math.radians(gradi) * (-1 if o.location.x > 0 else 1))
    bpy.context.view_layer.update()


def esporta(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, name + ".fbx"),
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        add_leaf_bones=False,
        bake_anim=False,
        mesh_smooth_type="EDGE",
    )
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[veicolo] {name}: {len(objs)} moduli, {tris} triangoli")


# ---- anteprime QA (EEVEE catalogo + Cycles Studio ravvicinato fronte & retro) -------------------
def _tinta_moduli(objs, col, mostra_opt=False):
    has_opt_spoiler = any(o.name == "Mod_Opt_Spoiler" for o in objs)
    for o in objs:
        if o.name.startswith("Mod_Opt_") and not mostra_opt:
            o.hide_render = True
            o.hide_viewport = True
        elif o.name == "Mod_Spoiler" and mostra_opt and has_opt_spoiler:
            # Quando si monta l'alettone GT opzionale si rimuove il lip di serie (zero sovrapposizioni!)
            o.hide_render = True
            o.hide_viewport = True
        for m in o.data.materials:
            if m and m.name.startswith("vernice"):
                m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col


PALETTE = [
    (0.60, 0.07, 0.06, 1),   # rosso Alfa
    (0.09, 0.22, 0.46, 1),   # blu Salento
    (0.84, 0.82, 0.77, 1),   # avorio
    (0.14, 0.36, 0.22, 1),   # verde inglese
    (0.76, 0.54, 0.10, 1),   # ocra oro
    (0.18, 0.19, 0.22, 1),   # antracite
    (0.68, 0.22, 0.10, 1),   # terracotta
    (0.22, 0.44, 0.62, 1),   # azzurro
]


def anteprima(names, path, primo_piano=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette = PALETTE
    per_riga = 5 if len(names) <= 10 else 7
    rows = [names[i:i + per_riga] for i in range(0, len(names), per_riga)]
    width = 0.0
    color_i = 0
    for row_i, row in enumerate(rows):
        x = 0.0
        for n in row:
            objs = costruisci(n)
            vis_objs = [o for o in objs if not o.name.startswith("Mod_Opt_")]
            pts = [o.matrix_world @ v.co for o in vis_objs for v in o.data.vertices]
            length = max(p.y for p in pts) - min(p.y for p in pts)
            x += length * 0.45 + 0.9
            pivot = bpy.data.objects.new(n, None)
            kit.collection().objects.link(pivot)
            _tinta_moduli(objs, palette[color_i % len(palette)], mostra_opt=False)
            color_i += 1
            for o in objs:
                o.parent = o.parent or pivot
                o.name = n + "_" + o.name
                for m in o.data.materials:
                    m.name = n + "|" + m.name
            pivot.rotation_euler = (0, 0, math.radians(-38))
            pivot.location = (x, -row_i * (6.2 if primo_piano else 10.6), 0)
            x += length * 0.45 + 0.9
            kit.collection().name = "fatto_" + n
        width = max(width, x)

    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=600, location=(width / 2, 0, 0))
    ground = bpy.context.object
    gm = bpy.data.materials.new("terra")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.33, 0.32, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    ground.data.materials.append(gm)

    sun = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sun.data.energy = 4.2
    sun.data.color = (1.0, 0.96, 0.88)
    sun.rotation_euler = (math.radians(46), math.radians(12), math.radians(-32))
    scene.collection.objects.link(sun)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width * (1.04 if primo_piano else 1.08)
    cy = -(len(rows) - 1) * (3.1 if primo_piano else 5.3)
    elev = math.radians(22 if primo_piano else 30)
    cam.location = (width / 2, cy - 60 * math.cos(elev), 60 * math.sin(elev))
    cam.rotation_euler = (math.pi / 2 - elev, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam

    mondo = bpy.data.worlds.new("cielo")
    mondo.use_nodes = True
    bg = mondo.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    scene.world = mondo
    scene.view_settings.view_transform = "AgX"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = (1800, 900) if primo_piano else (2200, 900)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def scheda(names, path):
    """Scheda di controllo: ogni veicolo di fianco, da davanti e da dietro (una riga per veicolo)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dx, dy, viste = 5.8, 9.5, (90, -35, 145)
    for i, n in enumerate(names):
        for j, rot in enumerate(viste):
            objs = costruisci(n)
            if j == 2 and os.environ.get("APRI"):          # APRI=1: da dietro con gli sportelli spalancati
                apri_porte(objs)
            piv = bpy.data.objects.new(f"{n}_{j}", None)
            kit.collection().objects.link(piv)
            _tinta_moduli(objs, PALETTE[i % len(PALETTE)], mostra_opt=False)
            for o in objs:
                o.parent = o.parent or piv
                o.name = f"{n}{j}_" + o.name
                for m in o.data.materials:
                    m.name = f"{n}{j}|" + m.name
            piv.rotation_euler = (0, 0, math.radians(rot))
            piv.location = (j * dx, -i * dy, 0)
            kit.collection().name = f"fatto_{n}{j}"
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=900)
    gm = bpy.data.materials.new("terra")
    gm.diffuse_color = (0.30, 0.30, 0.30, 1)
    bpy.context.object.data.materials.append(gm)
    sun = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sun.data.energy = 2.6
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))
    scene.collection.objects.link(sun)
    mondo = bpy.data.worlds.new("cielo")
    mondo.use_nodes = True
    mondo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.60, 0.70, 0.85, 1.0)
    scene.world = mondo
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    larg = len(viste) * dx
    cam.data.ortho_scale = larg
    el = math.radians(14)
    cam.location = (dx, -(len(names) - 1) * dy / 2 - 80 * math.cos(el), 80 * math.sin(el) + 0.8)
    cam.rotation_euler = (math.pi / 2 - el, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = 2000
    scene.render.resolution_y = int(2000 * (len(names) * dy * math.sin(el) + 2.6) / larg)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_studio(path_out):
    """Render Cycles studio ravvicinato: Alfa 157 (stock + tuning Mod_Opt!), Pandora, Vespa e Ape!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    showcase = [
        ("516", (-3.5, 0.0, 0.0), -34, (0.62, 0.05, 0.05, 1), False),   # Alfa Remo 157 stock (fronte completo visibile!)
        ("516", (0.3, 0.0, 0.0), 144, (0.08, 0.14, 0.34, 1), True),     # Alfa 157 TUNING (retro + spoiler GT/minigonne/presa!)
        ("410", (3.8, 0.0, 0.0), -34, (0.82, 0.78, 0.68, 1), False),    # Fiet Pandora
        ("462", (-1.8, -3.5, 0.0), -42, (0.26, 0.56, 0.70, 1), False),  # Vespetta
        ("600", (1.6, -3.5, 0.0), -36, (0.16, 0.42, 0.24, 1), False),   # Apetta Car
    ]
    for idx, (mid, loc, rot_d, col, opt) in enumerate(showcase):
        objs = costruisci(mid)
        piv = bpy.data.objects.new(f"show_{idx}", None)
        kit.collection().objects.link(piv)
        _tinta_moduli(objs, col, mostra_opt=opt)
        for o in objs:
            o.parent = o.parent or piv
            o.name = f"s{idx}_" + o.name
            for m in o.data.materials:
                m.name = f"s{idx}|" + m.name
        piv.location = loc
        piv.rotation_euler = (0, 0, math.radians(rot_d))
        kit.collection().name = f"done_{idx}"

    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0))
    g_obj = bpy.context.object
    gm = bpy.data.materials.new("pav_studio")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.42
    g_obj.data.materials.append(gm)

    for nm, loc, rot, en, col, sz in (
        ("Key", (8, -9, 7), (52, 0, 42), 1800, (1.0, 0.96, 0.90), 5.0),
        ("Fill", (-10, -6, 5), (60, 0, -52), 800, (0.78, 0.88, 1.0), 6.0),
        ("Top", (0, -1, 10), (0, 0, 0), 1200, (1.0, 1.0, 1.0), 10.0),
    ):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en
        ld.color = col
        ld.size = sz
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        scene.collection.objects.link(lo)

    mondo = bpy.data.worlds.new("studio_w")
    mondo.use_nodes = True
    mondo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.14, 0.16, 0.20, 1)
    mondo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
    scene.world = mondo

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.location = (0.0, -14.2, 3.8)
    cam.rotation_euler = (Vector((0.0, -1.0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 38
    scene.collection.objects.link(cam)
    scene.camera = cam

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.render.resolution_x, scene.render.resolution_y = 1400, 780
    scene.render.filepath = path_out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args[:1] == ["studio"]:
        out = os.environ.get("STUDIO_OUT") or os.path.join(ROOT, "Docs", "Salento", "veicoli_studio.png")
        render_studio(out)
    elif args[:1] == ["anteprima"]:
        names = args[1:] or ["401", "410", "406", "466", "404", "424", "425", "549", "516", "580", "411", "413", "414",
                             "420", "422", "423", "400", "418", "416", "478", "455", "bus", "600", "462", "461", "463", "471", "531"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_anteprima.png")
        anteprima(names, out)
    elif args[:1] == ["scheda"]:
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_scheda.png")
        scheda(args[1:] or ["410", "516", "404"], out)
    elif args[:1] == ["primopiano"]:
        names = args[1:] or ["401", "410", "516", "411", "413", "414", "424", "423", "462", "461"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_primi_piani.png")
        anteprima(names, out, primo_piano=True)
    else:
        with open(os.path.join(HERE, "veicoli_esterni.json"), encoding="utf-8") as _f:
            esterni = {v["id"] for v in json.load(_f)["modelli"]}   # fatti da Modelli/veicoli_esterni.py
        esterni |= {"600"}                                         # vestiti col material system: Modelli/veicoli_serie.py
        for name in args or [m for m in MAPPA if m not in esterni]:
            if name in esterni:
                print(f"[veicolo] {name}: lo fa Modelli/veicoli_esterni.py o veicoli_serie.py, salto")
                continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = costruisci(name)
            esporta(name, objs)
