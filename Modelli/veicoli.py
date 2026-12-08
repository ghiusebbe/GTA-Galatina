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
  blender -b --python Modelli/veicoli.py                 # esporta tutti i 38 FBX
  blender -b --python Modelli/veicoli.py -- 516 410      # esporta solo alcuni id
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
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")
CONFIG_PATH = os.path.join(HERE, "veicoli_modelli.json")

with open(CONFIG_PATH, encoding="utf-8") as _f:
    _CFG = json.load(_f)
ARCHETIPI = _CFG["archetipi"]
MAPPA = _CFG["mappa"]

# Colori extra automotive (compatibili con kit.COLORS e Looks.PolishVehicle in Unity)
EXTRA_COLORS = {
    "interni": (0.06, 0.06, 0.07),
    "pinza_rossa": (0.74, 0.07, 0.06),
    "disco_freno": (0.60, 0.61, 0.64),
    "retromarcia": (0.95, 0.97, 1.00),
    "luce_blu": (0.10, 0.36, 0.96),
    "griglia_nera": (0.04, 0.04, 0.05),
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
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    thresh = math.radians(44.0)
    sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > thresh]
    if sharp:
        bmesh.ops.split_edges(bm, edges=sharp)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.update()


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
def _ruota_3d(x, z, r, d_center, tw, stile="lega5", mat_cerchio="cerchione", seg=24, lato_esterno=None):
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
    kit.disc("disco_freno", x, z, r_rim * 0.78, d_center - hw * 0.24, d_center + hw * 0.24, seg=20)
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
        kit.disc(mat_cerchio, x, z, r_rim * 0.86, *sorted((d_in, d_hub)), seg=20)
        kit.ball("cromo", x, z, d_hub + s * 0.015, r_rim * 0.36, seg=14)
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
            kit.tube("griglia_nera", (xf_f - sgn * 0.035, zc - 0.01, df), (xf_f + sgn * 0.010, zc - 0.01, df), 0.046, seg=14)
            kit.tube("cromo", (xf_f - sgn * 0.020, zc - 0.01, df), (xf_f + sgn * 0.014, zc - 0.01, df), 0.038, seg=14)
            kit.tube("fanale", (xf_f - sgn * 0.010, zc - 0.01, df), (xf_f + sgn * 0.018, zc - 0.01, df), 0.031, seg=14)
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


# ---- COSTRUTTORE MODULARE AUTO (alta densità curva esatta + passaruota tagliati + 15 moduli!) ---
def costruisci_auto(cfg):
    L, W, g = cfg["L"], cfg["W"], cfg["g"]
    belt, roof, r = cfg["belt"], cfg["roof"], cfg["r"]
    hood, trunk, ws, rs = cfg["hood"], cfg["trunk"], cfg["ws"], cfg["rs"]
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
    cerchi = cfg.get("cerchi", "lega5")
    moduli = set(cfg.get("moduli", []))

    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws, x_rw = L / 2 - hood, -L / 2 + trunk
    nose = belt - muso
    bow_f = 0.075 + 0.22 * tondo     # curvatura in pianta del muso verso gli angoli
    bow_r = 0.050 + 0.14 * tondo     # curvatura in pianta della coda verso gli angoli

    def hw(x):
        uf = max(0.0, (x - (L / 2 - 1.10)) / 1.10)
        ur = max(0.0, ((-L / 2 + 0.95) - x) / 0.95)
        taper = tondo * 0.72 * (uf ** 2.0 + ur ** 2.1)
        fl_f = 0.032 * math.exp(-((x - xf) / (r * 1.38)) ** 2)
        fl_r = 0.038 * math.exp(-((x - xr) / (r * 1.38)) ** 2)
        return W / 2 * (1.0 - taper) + fl_f + fl_r

    def x_bow(x, d, h):
        """Curva muso e coda in pianta: i bordi laterali arretrano armoniosamente!"""
        frac = min(1.0, abs(d) / max(h, 0.15))
        uf = max(0.0, (x - (L / 2 - 0.85)) / 0.85)
        ur = max(0.0, ((-L / 2 + 0.75) - x) / 0.75)
        return x - bow_f * (uf ** 1.8) * (frac * frac) + bow_r * (ur ** 1.8) * (frac * frac)

    top_pts = [
        (-L / 2, belt - (0.12 if trunk > 0 else 0.05)),
        (-L / 2 + 0.14, belt - (0.03 if trunk > 0 else 0.01)),
        (x_rw, belt + 0.015),
        (x_ws, belt),
        (x_ws + hood * 0.45, belt - muso * 0.34),
        (L / 2 - 0.24, nose + 0.035),
        (L / 2 - 0.08, nose - 0.025),
        (L / 2, nose - 0.095),
    ]
    bot_pts = [
        (-L / 2, g + 0.11), (-L / 2 + 0.16, g + 0.035), (-L / 2 + 0.38, g),
        (L / 2 - 0.38, g), (L / 2 - 0.16, g + 0.035), (L / 2, g + 0.095),
    ]

    def top_z(x):
        return interp_smooth(top_pts, x)

    def bot_z(x):
        return interp_smooth(bot_pts, x)

    def belly_at(x):
        return 0.034 * (1.0 - max(0.0, (abs(x) - (L / 2 - 0.65)) / 0.65) ** 2)

    def crown_at(x):
        if x > x_ws:
            return 0.048 * math.sin(math.pi * min(1.0, (x - x_ws) / max(hood, 0.2)) * 0.85 + 0.15)
        if x < x_rw:
            return 0.026
        return 0.012

    def half_section(x):
        h, zb, zt = hw(x), bot_z(x), top_z(x)
        dh = max(0.18, zt - zb)
        bl, cr = belly_at(x), crown_at(x)
        return h, [
            (0.0, zb),
            (h * 0.68, zb),
            (h - 0.10, zb + dh * 0.04),
            (h - 0.04, zb + dh * 0.14),
            (h + bl * 0.45, zb + dh * 0.30),
            (h + bl, zb + dh * 0.52),
            (h + bl * 0.78, zb + dh * 0.74),         # nervatura spalla
            (h + bl * 0.18, zb + dh * 0.88),
            (h - 0.045, zt - dh * 0.03),             # spalla arrotondata verso cintura
            (h - 0.14, zt + cr * 0.35),
            (h * 0.46, zt + cr * 0.88),
            (0.0, zt + cr),
        ]

    # 1) SCOCCA PRINCIPALE (34 stazioni fitte + curva 3D muso/coda + TAGLIO BOOLEANO PASSARUOTA!)
    xs_dense = linspace(-L / 2, L / 2, 32)
    xs_key = [-L / 2 + 0.05, -L / 2 + 0.14, x_rw, x_ws, L / 2 - 0.14, L / 2 - 0.05]
    xs = sorted({round(v, 3) for v in xs_dense + xs_key if -L / 2 <= v <= L / 2})
    rings = []
    for x in xs:
        h, half = half_section(x)
        rings.append([(x_bow(x, d, h), d, z) for d, z in specchia(half)])
    loft_3d(tinta, rings, cap_start=True, cap_end=True)

    if "pickup" in moduli:
        x0 = x_rw - 0.05
        for d0, d1 in ((W / 2 - 0.06, W / 2 + 0.02), (-W / 2 - 0.02, -W / 2 + 0.06)):
            kit.box(tinta, -L / 2 + 0.06, x0, belt, belt + 0.34, d0, d1)
        kit.box(tinta, -L / 2 + 0.03, -L / 2 + 0.10, belt - 0.04, belt + 0.34, -W / 2 + 0.05, W / 2 - 0.05)
        kit.box("plastica", -L / 2 + 0.10, x0, belt - 0.02, belt + 0.02, -W / 2 + 0.05, W / 2 - 0.05)

    scocca = build_part("Scocca", split_angle=44.0)
    taglia_passaruota(scocca, (xf, xr), r, W, depth=0.42, extra_r=0.055)

    # 2) DETTAGLI SCOCCA (bordini passaruota continui saldati + fessure porte a filo + maniglie + frecce laterali!)
    mat_arco = "plastica" if "fascia" in moduli or "pickup" in moduli else tinta
    for wx in (xf, xr):
        h_w = hw(wx)
        for s in (1, -1):
            a0, a1 = sorted((s * (h_w - 0.04), s * (h_w + 0.042)))
            arco_continuo(mat_arco, wx, r + 0.025, r + 0.052, r + 0.106, a0, a1,
                          n=26, t0=math.radians(4), t1=math.radians(176), crown=0.010)

    xb = (x_ws - ws + x_rw + rs) / 2 + 0.08
    tagli = [x_ws - 0.04, xb] + ([x_rw + rs * 0.28] if porte == 4 else [])
    for s in (1, -1):
        # Fessure portiere che seguono ESATTAMENTE il profilo curvo della fiancata (zero clipping!)
        for tx in tagli:
            _, half = half_section(tx)
            # Prendi i punti di fiancata dalla soglia alla spalla
            pts_side = [(d, z) for d, z in half[3:9]]
            for (d0, z0), (d1, z1) in zip(pts_side, pts_side[1:]):
                kit.tube("griglia_nera", (tx, z0, s * (d0 + 0.005)), (tx, z1, s * (d1 + 0.005)), 0.0045, seg=4)
        # Maniglie scolpite a filo
        for tx in tagli[1:]:
            _, half = half_section(tx - 0.11)
            d_m = half[6][0] + 0.016
            z_m = belt - 0.085
            kit.tube("plastica" if paraurti != "cromo" else "cromo",
                     (tx - 0.19, z_m, s * d_m), (tx - 0.05, z_m, s * d_m), 0.015, seg=8)
        # Piccola freccia laterale sul parafango anteriore (tocco autentico auto italiane!)
        x_rep = xf + r * 0.92 if (xf + r * 0.92) < x_ws - 0.10 else (x_ws - 0.16)
        _, half_r = half_section(x_rep)
        d_rep = half_r[6][0] + 0.006
        z_rep = belt - 0.13
        kit.box("freccia", x_rep - 0.040, x_rep + 0.040, z_rep - 0.016, z_rep + 0.016,
                *sorted((s * (d_rep - 0.012), s * (d_rep + 0.010))))
    build_part("DettagliScocca", split_angle=48.0)

    # 3) INTERNI VISIBILI + VANI RUOTA SCURI
    for wx in (xf, xr):
        for s in (1, -1):
            d0, d1 = sorted((s * (W / 2 - 0.03), s * (W / 2 - 0.44)))
            kit.half_disc("interni", wx, r + 0.025, r + 0.052, d0, d1, seg=22)
    if cabina == "vetro_auto":
        # Cruscotto posizionato ESATTAMENTE dietro il parabrezza inclinato (zero fuoriuscite dal vetro!)
        x_dash_f = x_ws - ws * 0.44
        x_dash_b = x_ws - ws * 0.82
        w_dash = max(0.28, hw(x_ws) - 0.21)
        kit.box("interni", x_dash_b, x_dash_f, belt - 0.06, belt + 0.085, -w_dash, w_dash)
        kit.disc("plastica", x_dash_b - 0.04, belt + 0.10, 0.145, 0.24, 0.28, seg=14)
        for s in (1, -1):
            sx_seat = xb - 0.16
            kit.box("interni", sx_seat - 0.22, sx_seat + 0.18, belt - 0.10, belt + 0.22, s * 0.10, s * min(0.46, w_dash - 0.02))
            kit.ball("interni", sx_seat - 0.10, belt + 0.30, s * min(0.28, w_dash * 0.55), 0.090, seg=10)
    build_part("Interni", split_angle=50.0)

    # 4) ABITACOLO (vetri curvi ancorati dentro scocca e tetto + tetto a cupola + montanti solidali: ZERO GAP!)
    zr = roof - 0.065
    rx0, rx1 = x_rw + rs, x_ws - ws

    zg_pts = [
        (x_rw - 0.03, belt - 0.025),
        (x_rw + rs * 0.35, belt + (zr - belt) * 0.38),
        (x_rw + rs * 0.72, belt + (zr - belt) * 0.78),
        (rx0, zr + 0.012),
        (rx1, zr + 0.012),
        (x_ws - ws * 0.72, belt + (zr - belt) * 0.78),
        (x_ws - ws * 0.35, belt + (zr - belt) * 0.38),
        (x_ws + 0.03, belt - 0.025),
    ]

    def zg(x):
        return interp_smooth(zg_pts, x)

    def wb(x):
        return hw(x) - 0.055

    def wt(x, z):
        th = max(0.0, min(1.0, (z - belt) / max(roof - belt, 0.2)))
        return wb(x) - rientro * (th ** 1.12)

    def glass_x_bow(x, d, w_cur):
        frac = min(1.0, abs(d) / max(w_cur, 0.15))
        if x > rx1:
            u = min(1.0, (x - rx1) / max(ws, 0.15))
            return x - (0.075 * u) * (frac * frac)
        if x < rx0:
            u = min(1.0, (rx0 - x) / max(rs, 0.15))
            return x + (0.060 * u) * (frac * frac)
        return x

    # Guscio vetri (parte 2.5 cm DENTRO la scocca e arriva 1.5 cm DENTRO il tetto -> zero fessure!)
    gx = sorted({round(v, 3) for v in linspace(x_rw - 0.02, x_ws + 0.02, 20) + [x_rw, rx0, rx1, x_ws]})
    g_rings = []
    for x in gx:
        z_t = max(belt + 0.01, zg(x))
        w0, w1 = wb(x), wt(x, z_t)
        zm = belt + (z_t - belt) * 0.52
        wm = (w0 + w1) * 0.5 + 0.026
        bow_z = 0.024
        half = [
            (0.0, belt - 0.030),
            (w0 - 0.01, belt - 0.030),
            (w0, belt),
            (wm, zm),
            (w1, z_t),
            (w1 * 0.50, z_t + bow_z * 0.75),
            (0.0, z_t + bow_z),
        ]
        g_rings.append([(glass_x_bow(x, d, max(w0, w1)), d, z) for d, z in specchia(half)])
    loft_3d(cabina, g_rings, cap_start=True, cap_end=True)

    # Tetto a cupola morbida (sovrapposto 2 cm al bordo superiore dei vetri e dei montanti, angoli raccordati!)
    r_xs = linspace(rx0 - 0.04, rx1 + 0.04, 14)
    r_rings = []
    for i, x in enumerate(r_xs):
        t = i / (len(r_xs) - 1)
        arch = math.sin(math.pi * t) ** 0.55
        w_e = (wt(x, zr) + 0.022) * (0.94 + 0.06 * arch)
        z_r = (zr + 0.015) + (roof - zr - 0.015) * arch
        z_bot_r = zr - 0.020
        half = [
            (0.0, z_bot_r),
            (w_e * 0.96, z_bot_r),
            (w_e + 0.008 * arch, zr + 0.010),
            (w_e - 0.042, z_r - 0.006),
            (w_e * 0.52, z_r + 0.020),
            (0.0, z_r + 0.032),
        ]
        r_rings.append([(glass_x_bow(x, d, w_e), d, z) for d, z in specchia(half)])
    loft_3d(tinta, r_rings, cap_start=True, cap_end=True)

    # Montanti A, B, C scolpiti (ancorati 3 cm dentro la scocca e 3 cm dentro il tetto!) + guarnizioni
    for s in (1, -1):
        # Montante A
        w_a0, w_a1 = wb(x_ws) - 0.006, wt(rx1, zr) + 0.006
        pa0 = (glass_x_bow(x_ws, s * w_a0, w_a0), s * w_a0, belt - 0.030)
        pa1 = (glass_x_bow(rx1, s * w_a1, w_a1), s * w_a1, zr + 0.028)
        montante_curvo(tinta, pa0, pa1, rx=0.042, rd=0.026)

        # Montante C (più largo e muscoloso sul posteriore)
        w_c0, w_c1 = wb(x_rw) - 0.006, wt(rx0, zr) + 0.006
        pc0 = (glass_x_bow(x_rw, s * w_c0, w_c0), s * w_c0, belt - 0.030)
        pc1 = (glass_x_bow(rx0, s * w_c1, w_c1), s * w_c1, zr + 0.028)
        montante_curvo(tinta, pc0, pc1, rx=0.068, rd=0.028)

        # Montante B nero lucido/plastica fra finestrini anteriori e posteriori
        w_b0, w_b1 = wb(xb) + 0.008, wt(xb, zr) + 0.008
        montante_curvo("plastica", (xb, s * w_b0, belt - 0.020), (xb, s * w_b1, zr + 0.022), rx=0.036, rd=0.020)

        # Guarnizione nera continua alla base dei finestrini laterali
        gx_b = linspace(x_rw + 0.04, x_ws - 0.04, 8)
        for xa, xb_i in zip(gx_b, gx_b[1:]):
            kit.tube("plastica", (xa, belt + 0.005, s * (wb(xa) + 0.008)),
                     (xb_i, belt + 0.005, s * (wb(xb_i) + 0.008)), 0.014, seg=6)
    build_part("Abitacolo", split_angle=45.0)

    # 5) PARAURTI ANTERIORE E POSTERIORE CURVI AVVOLGENTI
    zb0 = bot_z(L / 2) - 0.022
    x_front_bmp = _paraurti_curvo(paraurti, L / 2, 1, hw, bow_f, zb0, zb0 + 0.21, wrap=0.38, presa_aria=True)
    # Targa anteriore curva a filo paraurti
    fascia_curva("targa", lambda d: x_front_bmp(d) + 0.002, -0.24, 0.24, zb0 + 0.055, zb0 + 0.155, 0.012, sgn_x=1, seg=6)
    build_part("ParaurtiAnt", split_angle=44.0)

    x_rear_bmp = _paraurti_curvo(paraurti, -L / 2, -1, hw, bow_r, zb0, zb0 + 0.21, wrap=0.38, presa_aria=False)
    fascia_curva("targa", lambda d: x_rear_bmp(d) - 0.002, -0.24, 0.24, zb0 + 0.095, zb0 + 0.195, 0.012, sgn_x=-1, seg=6)
    build_part("ParaurtiPost", split_angle=44.0)

    # 6) FARI ANTERIORI CURVI & AVVOLGENTI (seguono ESATTAMENTE la curva x_bow del muso!)
    hn = hw(L / 2 - 0.04)

    def x_nose(d):
        return x_bow(L / 2, d, hn)

    zl1 = nose - 0.025
    zl0 = zl1 - (0.145 if fari == "tondi2" else 0.125)
    zm_l = (zl0 + zl1) * 0.5

    if fari == "tondi2":
        for s in (1, -1):
            for k in (0, 1):
                d = s * (hn - 0.15 - k * 0.18)
                xf_l = x_nose(d)
                kit.tube("cromo", (xf_l - 0.045, zm_l, d), (xf_l + 0.024, zm_l, d), 0.078, seg=18)
                kit.tube("fanale", (xf_l - 0.015, zm_l, d), (xf_l + 0.032, zm_l, d), 0.064, seg=18)
        luce_int = hn - 0.43
    else:
        for s in (1, -1):
            d_ext = s * (hn - 0.04)
            d_int = s * (hn - 0.42)
            # Cornice nera incassata + lente curva avvolgente + doppi proiettori + freccia angolare curva!
            fascia_curva("griglia_nera", lambda d: x_nose(d) - 0.030, d_int, d_ext, zl0 - 0.014, zl1 + 0.014, 0.042, sgn_x=1, seg=8)
            fascia_curva("cromo", lambda d: x_nose(d) - 0.020, d_int, d_ext, zl0 - 0.006, zl1 + 0.006, 0.038, sgn_x=1, seg=8)
            fascia_curva("fanale", lambda d: x_nose(d) - 0.010, d_int, s * (hn - 0.10), zl0 + 0.005, zl1 - 0.005, 0.036, sgn_x=1, seg=8)
            fascia_curva("freccia", lambda d: x_nose(d) - 0.012, s * (hn - 0.11), d_ext, zl0 + 0.005, zl1 - 0.005, 0.034, sgn_x=1, seg=5)
            for k in (0, 1):
                df = s * (hn - 0.18 - k * 0.14)
                xf_p = x_nose(df)
                kit.tube("retromarcia", (xf_p - 0.005, zm_l, df), (xf_p + 0.030, zm_l, df), 0.042, seg=14)
        luce_int = hn - 0.44
    build_part("FariAnt", split_angle=45.0)

    # 7) MASCHERINA ANTERIORE CURVA (Scudetto Alfa V 3D, Ovale Maserati, Barre Fiat, Pannello Panda!)
    if griglia == "pannello":
        fascia_curva("plastica", lambda d: x_nose(d) - 0.025, -hn + 0.05, hn - 0.05, zl0 - 0.03, zl1 + 0.02, 0.036, sgn_x=1, seg=12)
    fascia_curva("griglia_nera", lambda d: x_nose(d) - 0.022, -luce_int, luce_int, zl0, zl1, 0.036, sgn_x=1, seg=10)

    if griglia == "scudetto":
        # Scudetto triangolare V cromato Alfa Remo scolpito in 3D con listelli orizzontali e stemma!
        z_v0, z_v1 = zl0 - 0.145, zl1 + 0.035
        v_rings = []
        for t in linspace(0.0, 1.0, 7):
            zv = z_v0 + (z_v1 - z_v0) * t
            wv = 0.032 + 0.140 * (t ** 0.85)
            xv = x_nose(0.0) + 0.022 + 0.030 * (1.0 - abs(t - 0.35))
            v_rings.append([
                (xv - 0.045, -wv, zv), (xv, -wv * 0.92, zv), (xv + 0.012, 0.0, zv),
                (xv, wv * 0.92, zv), (xv - 0.045, wv, zv),
            ])
        loft_3d("cromo", v_rings, cap_start=True, cap_end=True)
        # Cuore scuro incassato dello scudetto + 5 barre cromate
        g_rings = []
        for t in linspace(0.06, 0.94, 6):
            zv = z_v0 + (z_v1 - z_v0) * t
            wv = (0.032 + 0.140 * (t ** 0.85)) * 0.78
            xv = x_nose(0.0) + 0.030 + 0.030 * (1.0 - abs(t - 0.35))
            g_rings.append([(xv - 0.03, -wv, zv), (xv + 0.008, -wv * 0.9, zv), (xv + 0.014, 0.0, zv),
                            (xv + 0.008, wv * 0.9, zv), (xv - 0.03, wv, zv)])
        loft_3d("griglia_nera", g_rings, cap_start=True, cap_end=True)
        for i in range(5):
            tt = 0.16 + i * 0.16
            zs = z_v0 + (z_v1 - z_v0) * tt
            wb_s = (0.032 + 0.140 * (tt ** 0.85)) * 0.76
            xv = x_nose(0.0) + 0.036 + 0.028 * (1.0 - abs(tt - 0.35))
            kit.box("cromo", xv - 0.010, xv + 0.012, zs - 0.005, zs + 0.005, -wb_s, wb_s)
        kit.tube("pinza_rossa", (x_nose(0.0) + 0.035, z_v1 - 0.012, 0.0), (x_nose(0.0) + 0.056, z_v1 - 0.012, 0.0), 0.022, seg=12)
    elif griglia == "ovale":
        fascia_curva("cromo", lambda d: x_nose(d) - 0.010, -luce_int * 0.88, luce_int * 0.88, zl0 - 0.018, zl1 + 0.018, 0.034, sgn_x=1, seg=10)
        fascia_curva("griglia_nera", lambda d: x_nose(d) - 0.002, -luce_int * 0.80, luce_int * 0.80, zl0 - 0.004, zl1 + 0.004, 0.032, sgn_x=1, seg=10)
        for i in range(9):
            db = -luce_int * 0.70 + i * (luce_int * 1.40 / 8.0)
            xf_b = x_nose(db)
            kit.box("cromo", xf_b + 0.012, xf_b + 0.034, zl0, zl1, db - 0.006, db + 0.006)
    elif griglia == "barre":
        for i in range(5):
            db = (i - 2) * 0.042
            xf_b = x_nose(db)
            kit.box("cromo", xf_b + 0.008, xf_b + 0.024, zl0 + 0.014, zl1 - 0.014, db - 0.007, db + 0.007)
    elif griglia == "righe":
        for i in range(3):
            z_r = zl0 + 0.022 + i * (zl1 - zl0 - 0.044) / 2
            fascia_curva("cromo", lambda d: x_nose(d) + 0.005, -luce_int * 0.95, luce_int * 0.95, z_r - 0.006, z_r + 0.006, 0.018, sgn_x=1, seg=8)
    build_part("Mascherina", split_angle=45.0)

    # 8) FARI POSTERIORI CURVI MULTI-FASCIA (seguono la curvatura della coda: zero mattoni piatti!)
    zt_r = top_z(-L / 2 + 0.06)
    hr = hw(-L / 2 + 0.04)

    def x_tail(d):
        return x_bow(-L / 2, d, hr)

    for s in (1, -1):
        d_ext = s * (hr - 0.03)
        d_int = s * (hr - 0.44)
        fascia_curva("griglia_nera", lambda d: x_tail(d) + 0.026, d_int, d_ext, zt_r - 0.24, zt_r - 0.06, 0.042, sgn_x=-1, seg=8)
        fascia_curva("fanale_rosso", lambda d: x_tail(d) + 0.014, d_int, d_ext, zt_r - 0.165, zt_r - 0.072, 0.036, sgn_x=-1, seg=8)
        fascia_curva("freccia", lambda d: x_tail(d) + 0.014, s * (hr - 0.21), d_ext, zt_r - 0.228, zt_r - 0.168, 0.034, sgn_x=-1, seg=5)
        fascia_curva("retromarcia", lambda d: x_tail(d) + 0.014, d_int, s * (hr - 0.22), zt_r - 0.228, zt_r - 0.168, 0.034, sgn_x=-1, seg=5)
    # Listello cromato sopra la targa posteriore
    fascia_curva("cromo", lambda d: x_tail(d) + 0.008, -0.28, 0.28, zt_r - 0.27, zt_r - 0.252, 0.018, sgn_x=-1, seg=6)
    build_part("FariPost", split_angle=45.0)

    # 9) SPECCHIETTI & SCARICO
    _specchietti_modulo(x_ws - 0.06, belt + 0.015, W, tinta=tinta)
    scarichi = (-hr * 0.54, hr * 0.54) if "doppio_scarico" in moduli else (-hr * 0.50,)
    for ds in scarichi:
        xt_s = x_tail(ds)
        kit.tube("cromo", (xt_s + 0.26, g + 0.055, ds), (xt_s - 0.085, g + 0.055, ds), 0.038, seg=14)
        kit.tube("griglia_nera", (xt_s - 0.05, g + 0.055, ds), (xt_s - 0.090, g + 0.055, ds), 0.028, seg=12)
    build_part("Scarico", split_angle=50.0)

    # 10) MODULI DI SERIE (visibili di default su questo modello)
    if "fascia" in moduli:
        for s in (1, -1):
            d0, d1 = sorted((s * (W / 2 + 0.038), s * (W / 2 - 0.01)))
            kit.box("plastica", xr + r + 0.10, xf - r - 0.10, g + 0.01, g + 0.26, d0, d1)
        build_part("Mod_Fascia", bevel=0.012)

    if "barre_tetto" in moduli:
        for s in (1, -1):
            w_r = wt((rx0 + rx1) * 0.5, zr) - 0.07
            kit.tube("plastica", (rx0 + 0.14, roof + 0.055, s * w_r), (rx1 - 0.14, roof + 0.055, s * w_r), 0.019, seg=8)
            for xp in (rx0 + 0.24, rx1 - 0.24):
                kit.tube("plastica", (xp, roof - 0.015, s * w_r), (xp, roof + 0.055, s * w_r), 0.019, seg=8)
        build_part("Mod_BarreTetto")

    if "taxi" in moduli:
        xc_t = (rx0 + rx1) * 0.5 + 0.12
        loft("freccia", [
            (xc_t - 0.11, specchia([(0, roof + 0.01), (0.24, roof + 0.01), (0.20, roof + 0.14), (0, roof + 0.155)])),
            (xc_t + 0.11, specchia([(0, roof + 0.01), (0.24, roof + 0.01), (0.20, roof + 0.14), (0, roof + 0.155)])),
        ])
        build_part("Mod_Taxi", bevel=0.012)

    if "rollbar" in moduli:
        x0 = x_rw - 0.12
        for s in (1, -1):
            kit.tube("cromo", (x0, belt + 0.02, s * (W / 2 - 0.12)), (x0, roof - 0.06, s * (W / 2 - 0.24)), 0.036, seg=10)
            kit.tube("cromo", (x0, roof - 0.06, s * (W / 2 - 0.24)), (x0 - 0.60, belt + 0.10, s * (W / 2 - 0.12)), 0.030, seg=10)
        kit.tube("cromo", (x0, roof - 0.06, -(W / 2 - 0.24)), (x0, roof - 0.06, W / 2 - 0.24), 0.036, seg=10)
        build_part("Mod_Rollbar")

    if "spoiler" in moduli:
        # Lip spoiler basso curvo integrato sul bordo baule
        w_sp = hw(-L / 2 + 0.12) * 0.88
        z_sp = top_z(-L / 2 + 0.12) + 0.025
        fascia_curva(tinta, lambda d: x_bow(-L / 2 + 0.14, d, w_sp), -w_sp, w_sp, z_sp, z_sp + 0.045, 0.065, sgn_x=-1, seg=10)
        build_part("Mod_Spoiler")

    # 11) MODULI TUNING OPZIONALI (Mod_Opt_*: attivabili in Unity da Officina Don Mimmo / VehicleCustomizer!)
    if "pickup" not in moduli and cabina == "vetro_auto":
        # Alettone sportivo GT curvo con paratie sagomate e piloncini aerodinamici
        w_w = W * 0.45
        z_base = (top_z(-L / 2 + 0.16) + 0.015) if trunk > 0.2 else (roof + 0.01)
        z_w = z_base + (0.18 if trunk > 0.2 else 0.11)
        x_w = (-L / 2 + 0.16) if trunk > 0.2 else (rx0 + 0.05)
        wing_rings = []
        for d in linspace(-w_w, w_w, 11):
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
            # Paratie laterali GT
            kit.prism("plastica", [
                (x_w - 0.12, z_w - 0.03), (x_w + 0.14, z_w - 0.02),
                (x_w + 0.12, z_w + 0.06), (x_w - 0.11, z_w + 0.07),
            ], *sorted((s * (w_w - 0.012), s * (w_w + 0.014))))
            # Piloni inclinati ancorati al baule/tetto
            kit.prism("plastica", [
                (x_w - 0.05, z_base - 0.01), (x_w + 0.07, z_base - 0.01),
                (x_w + 0.03, z_w + 0.01), (x_w - 0.06, z_w + 0.01),
            ], *sorted((s * (w_w * 0.52 - 0.014), s * (w_w * 0.52 + 0.014))))
        build_part("Mod_Opt_Spoiler", split_angle=45.0)

        # Minigonne sportive aerodinamiche scolpite a filo sottoporta
        for s in (1, -1):
            sk_rings = []
            for x in linspace(xr + r + 0.07, xf - r - 0.07, 8):
                h_s = hw(x)
                d_in, d_out = s * (h_s - 0.06), s * (h_s + 0.050)
                if s < 0:
                    d_in, d_out = d_out, d_in
                sk_rings.append([
                    (x, d_in, g - 0.028), (x, d_out, g - 0.024),
                    (x, d_out + s * 0.008, g + 0.035), (x, d_out - s * 0.015, g + 0.095),
                    (x, d_in, g + 0.095),
                ])
            loft_3d(tinta, sk_rings, cap_start=True, cap_end=True)
        build_part("Mod_Opt_Minigonne", split_angle=45.0)

        # Presa d'aria turbo scolpita perfettamente appoggiata sul cofano!
        x_sc0, x_sc1 = x_ws + hood * 0.18, x_ws + hood * 0.58
        sc_rings = []
        for t in linspace(0.0, 1.0, 6):
            x = x_sc0 + (x_sc1 - x_sc0) * t
            z_b = top_z(x) + crown_at(x) - 0.010
            h_sc = 0.015 + 0.065 * (t ** 0.75)
            w_sc = 0.24 - 0.03 * t
            sc_rings.append([(x, d, z) for d, z in specchia([
                (0.0, z_b), (w_sc, z_b), (w_sc * 0.86, z_b + h_sc * 0.82), (0.0, z_b + h_sc)
            ])])
        loft_3d(tinta, sc_rings, cap_start=True, cap_end=True)
        z_f = top_z(x_sc1) + crown_at(x_sc1)
        kit.box("griglia_nera", x_sc1 - 0.025, x_sc1 + 0.008, z_f - 0.004, z_f + 0.056, -0.17, 0.17)
        build_part("Mod_Opt_PresaAria", split_angle=45.0)

    return crea_ruote(W, r, xf, xr, stile=cerchi)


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

    xs = sorted({round(x, 3) for x in linspace(-L / 2, L / 2, 26) + [x_ws - ws, x_ws, L / 2 - 0.14, L / 2 - 0.05]})
    rings = []
    for x in xs:
        h, zb, zt = hw(x), bot_z(x), top_z(x)
        dh = max(0.2, zt - zb)
        tp = 0.08 if zt > belt + 0.2 else 0.04
        half = [
            (0, zb), (h * 0.76, zb), (h - 0.05, zb + dh * 0.05), (h + 0.022, zb + dh * 0.36),
            (h + 0.016, zb + dh * 0.68), (h - tp * 0.55, zt - dh * 0.10),
            (h - tp - 0.05, zt - 0.015), (h * 0.5, zt + 0.03), (0, zt + 0.042),
        ]
        rings.append([(x_bow(x, d, h), d, z) for d, z in specchia(half)])
    loft_3d(tinta, rings, cap_start=True, cap_end=True)
    scocca = build_part("Scocca", split_angle=44.0)
    taglia_passaruota(scocca, (xf, xr), r, W, depth=0.42, extra_r=0.055)

    for wx in (xf, xr):
        for s in (1, -1):
            kit.half_disc("interni", wx, r + 0.025, r + 0.052, *sorted((s * (W / 2 - 0.03), s * (W / 2 - 0.44))), seg=20)
            arco_continuo("plastica", wx, r + 0.025, r + 0.052, r + 0.108,
                          *sorted((s * (W / 2 - 0.03), s * (W / 2 + 0.040))), n=24, crown=0.010)
    build_part("Interni")

    # Parabrezza curvo convesso e finestrini cabina ESATTAMENTE a filo della scocca (zero gap o n-gon concavi!)
    ws_rings = []
    for t in linspace(0.08, 0.90, 9):
        x_w = x_ws - ws * t
        zs = top_z(x_w)
        h_w = hw(x_w) - 0.14
        half = [(0, zs - 0.045), (h_w, zs - 0.045), (h_w, zs + 0.008),
                (h_w * 0.58, zs + 0.028), (0, zs + 0.036)]
        ws_rings.append([(x_bow(x_w, d, hw(x_w)) + 0.026, d, z) for d, z in specchia(half)])
    loft_3d("vetro_auto", ws_rings, cap_start=True, cap_end=True)

    for s in (1, -1):
        # Finestrino laterale cabina che segue hw(x) esattamente!
        w_rings = []
        for x in linspace(x_ws - 1.28, x_ws - 0.10, 6):
            z_top_w = min(roof - 0.18, top_z(x) - 0.14)
            z_bot_w = belt + 0.04
            if z_top_w <= z_bot_w + 0.08:
                continue
            h_s = hw(x)
            d_in, d_out = sorted((s * (h_s - 0.06), s * (h_s + 0.020)))
            w_rings.append([(x, d_in, z_bot_w), (x, d_out, z_bot_w), (x, d_out - s * 0.03, z_top_w), (x, d_in, z_top_w)])
        if len(w_rings) >= 2:
            loft_3d("vetro_auto", w_rings, cap_start=True, cap_end=True)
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
    c_st = []
    for x in linspace(x_cab0, xc1, 12):
        uf = max(0.0, (x - (xc1 - 0.32)) / 0.32)
        h, zt, zb = W / 2 * (1.0 - 0.07 * uf ** 2), cab_h - 0.14 * uf ** 2, g + 0.10
        c_st.append((x, specchia([(0, zb), (h - 0.06, zb), (h + 0.02, (zb + zt) * 0.45),
                                  (h - 0.04, zt - 0.16), (h - 0.14, zt), (0, zt + 0.05)])))
    loft("vernice", c_st)
    scocca = build_part("Scocca", split_angle=44.0)
    if hood <= 0.0:
        taglia_passaruota(scocca, (xf,), r, W, depth=0.38, extra_r=0.06)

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
    build_part("Interni", split_angle=45.0)

    kit.box("vetro_auto", xc1 - 0.03, xc1 + 0.018, belt + 0.14, cab_h - 0.24, -W / 2 + 0.18, W / 2 - 0.18)
    for s in (1, -1):
        kit.box("vetro_auto", x_cab0 + 0.24, xc1 - 0.22, belt + 0.14, cab_h - 0.26, *sorted((s * (W / 2 + 0.024), s * (W / 2 - 0.04))))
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

    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.030), s * (W / 2 - 0.02)))
        kit.box("vetro_auto", -L / 2 + 0.45, L / 2 - 0.42, belt, roof - 0.36, d0, d1)
        kit.box("verde_fse", -L / 2 + 0.25, L / 2 - 0.25, g + 0.28, g + 0.64, d0, d1)
    kit.box("vetro_auto", L / 2 - 0.02, L / 2 + 0.022, 1.05, roof - 0.30, -W / 2 + 0.20, W / 2 - 0.20)
    kit.box("vetro_auto", -L / 2 - 0.022, -L / 2 + 0.02, 1.60, roof - 0.38, -W / 2 + 0.24, W / 2 - 0.24)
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

    # Parafango anteriore CONTINUO saldato (zero segmenti bruco!) + forcella
    arco_continuo("vernice", xf_w, r, r + 0.032, r + 0.072, -0.095, 0.095, n=22, t0=math.radians(8), t1=math.radians(172), crown=0.014)
    kit.tube("ferro", (xf_w, r, 0.0), (xf_w - 0.06, r + 0.34, 0.0), 0.026, seg=10)
    build_part("Scocca", split_angle=45.0)

    # 2) Parabrezza curvo CONVESSO + finestrini laterali a filo esatto (zero n-gon concavi o sporgenze!)
    ws_rings = []
    for t in linspace(0.0, 1.0, 9):
        xw = 1.44 - 0.42 * t
        zt_s = ape_zt(xw)
        hw_w = ape_h(xw) * 0.72
        # Sezione 100% convessa: base piatta interna + faccia esterna curva pulita sopra la corona cabina
        half = [(0, zt_s - 0.045), (hw_w, zt_s - 0.045), (hw_w, zt_s + 0.014),
                (hw_w * 0.55, zt_s + 0.042), (0, zt_s + 0.054)]
        ws_rings.append([(xw + 0.042 - 0.022 * (abs(d) / max(hw_w, 0.1)) ** 2, d, z) for d, z in specchia(half)])
    loft_3d("vetro_auto", ws_rings, cap_start=True, cap_end=True)

    for s in (1, -1):
        sw_rings = []
        for x in linspace(x_cab0 + 0.15, 0.98, 7):
            h_s = ape_h(x)
            z_b, z_t = 1.08, min(1.56, ape_zt(x) - 0.12)
            if z_t <= z_b + 0.10:
                continue
            # Il vetro sporge solo 1.0 cm fuori lungo la curva esatta del profilo cabina (aderente a filo!)
            d_in, d_out = sorted((s * (h_s - 0.050), s * (h_s + 0.008)))
            d_top = s * (h_s - 0.012)
            if s > 0:
                sw_rings.append([(x, d_in, z_b), (x, d_out, z_b), (x, d_top, z_t), (x, d_in, z_t)])
            else:
                sw_rings.append([(x, d_in, z_b), (x, d_out, z_b), (x, d_top, z_t), (x, d_in, z_t)])
        loft_3d("vetro_auto", sw_rings, cap_start=True, cap_end=True)
        # Maniglia porta a filo
        kit.tube("plastica", (x_cab0 + 0.22, 0.96, s * (ape_h(x_cab0 + 0.22) + 0.022)),
                 (x_cab0 + 0.34, 0.96, s * (ape_h(x_cab0 + 0.34) + 0.022)), 0.012, seg=6)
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
    kit.box("ferro", -0.26, 0.34, 0.36, 0.78, -0.15, 0.15)
    kit.disc("cromo", 0.06, 0.54, 0.15, -0.19, 0.19, seg=16)
    kit.tube("ferro", (-0.22, 0.52, 0), (xr, r, 0), 0.042, seg=10)
    for d in (0.09, -0.09):
        kit.tube("cromo", (xf, r, d), (0.50, 1.06, d), 0.026, seg=10)
    kit.tube("plastica", (0.50, 1.09, -0.37), (0.50, 1.09, 0.37), 0.022, seg=8)
    kit.tube("cromo", (0.55, 0.98, 0.0), (0.67, 0.98, 0.0), 0.095, seg=18)
    kit.tube("fanale", (0.59, 0.98, 0.0), (0.688, 0.98, 0.0), 0.080, seg=18)
    kit.box("fanale_rosso", -1.04, -1.00, 0.87, 0.93, -0.05, 0.05)
    kit.tube("cromo", (0.15, 0.42, 0.17), (-0.30, 0.36, 0.18), 0.032, seg=10)
    kit.tube("cromo", (-0.30, 0.36, 0.18), (-0.98, 0.56, 0.19), 0.045, 0.055, seg=12)
    build_part("Abitacolo")
    return crea_ruote(0.42, r, xf, xr, tw=0.09, pairs=[(xf, 0.045), (xf, -0.045), (xr, 0.045), (xr, -0.045)], stile="sport")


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
    return objs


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
            if m.name.startswith("vernice"):
                m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col


def anteprima(names, path, primo_piano=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette = [
        (0.60, 0.07, 0.06, 1),   # rosso Alfa
        (0.09, 0.22, 0.46, 1),   # blu Salento
        (0.84, 0.82, 0.77, 1),   # avorio
        (0.14, 0.36, 0.22, 1),   # verde inglese
        (0.76, 0.54, 0.10, 1),   # ocra oro
        (0.18, 0.19, 0.22, 1),   # antracite
        (0.68, 0.22, 0.10, 1),   # terracotta
        (0.22, 0.44, 0.62, 1),   # azzurro
    ]
    rows = [names] if len(names) <= 5 else [names[: (len(names) + 1) // 2], names[(len(names) + 1) // 2:]]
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
                o.parent = pivot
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
            o.parent = piv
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
        names = args[1:] or ["410", "436", "auto", "516", "580", "404", "420", "422", "400", "418", "416", "478", "455",
                             "bus", "600", "462", "moto", "531"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_anteprima.png")
        anteprima(names, out)
    elif args[:1] == ["primopiano"]:
        names = args[1:] or ["410", "436", "516", "580", "404", "420", "600", "462", "moto", "418"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_primi_piani.png")
        anteprima(names, out, primo_piano=True)
    else:
        for name in args or MAPPA:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = costruisci(name)
            esporta(name, objs)
