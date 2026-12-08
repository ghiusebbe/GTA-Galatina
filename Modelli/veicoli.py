"""
Veicoli del Salento scolpiti e arrotondati: proporzioni italiane autentiche, superfici curve con smooth shading
e spigoli netti solo sui tagli di carrozzeria, parafanghi/passaruota modellati, paraurti avvolgenti, ruote 3D
con spalla arrotondata e cerchi a razze.

Ogni veicolo è un FBX in Assets/Salento/Resources/Salento/Veicoli/<nome>.fbx con la carrozzeria e le ruote
Ruota0..3 (0-1 anteriori) come oggetti separati, muso verso -Y (in Unity: +Z).
<nome> è un id di veicoli.json oppure un "tipo" (auto, furgone, camion, ape, moto, bus, trattore).

  blender -b --python Modelli/veicoli.py                 # tutti
  blender -b --python Modelli/veicoli.py -- 410 ape      # solo alcuni
  blender -b --python Modelli/veicoli.py -- anteprima    # render di tutti in fila: Docs/Salento/veicoli_anteprima.png

Si costruisce nel piano di kit: x = lunghezza (muso a +x), z = altezza, d = larghezza. Colori solo da kit.COLORS:
"vernice" la ricolora il gioco per ogni veicolo.
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

ROOT = os.path.dirname(kit.HERE)
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")


# ---- costruzione mesh con smooth shading + edge-split pulito (identico in Blender e Unity) --------
def _stile_materiale(m, base_name):
    """Dà riflessi realistici da vernice/vetro/cromo anche nei render Blender (Unity usa Looks.PolishVehicle)."""
    if not m.use_nodes:
        return
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        return
    if base_name in ("vernice", "bianco_auto", "verde_fse"):
        bsdf.inputs["Metallic"].default_value = 0.22
        bsdf.inputs["Roughness"].default_value = 0.26
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.65
            bsdf.inputs["Coat Roughness"].default_value = 0.12
    elif base_name == "vetro_auto":
        bsdf.inputs["Metallic"].default_value = 0.15
        bsdf.inputs["Roughness"].default_value = 0.08
    elif base_name in ("cerchione", "cromo", "ferro"):
        bsdf.inputs["Metallic"].default_value = 0.82
        bsdf.inputs["Roughness"].default_value = 0.22
    elif base_name in ("gomma", "plastica", "telone"):
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.78
    elif base_name in ("fanale", "fanale_rosso", "freccia"):
        bsdf.inputs["Roughness"].default_value = 0.16
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*kit.COLORS[base_name], 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.45 if base_name == "fanale" else 0.30


def build(name, split_angle_deg=44.0):
    """Costruisce la mesh con smooth shading sui pannelli curvi e spigoli netti > split_angle_deg."""
    ob = kit.build(name)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    # Rimuove eventuali vertici duplicati a distanza microscopica sui raccordi dello stesso materiale
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Spezza gli spigoli vivi (angolo fra facce > soglia o cambio materiale) così Unity mantiene lo shading curvo perfetto!
    thresh = math.radians(split_angle_deg)
    sharp_edges = []
    for e in bm.edges:
        if len(e.link_faces) == 2:
            f0, f1 = e.link_faces[0], e.link_faces[1]
            if f0.material_index != f1.material_index or f0.normal.angle(f1.normal, 0.0) > thresh:
                sharp_edges.append(e)
    if sharp_edges:
        bmesh.ops.split_edges(bm, edges=sharp_edges)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.update()
    for m in me.materials:
        base = m.name
        _stile_materiale(m, base)
        m.name = base + "." + name
    return ob


# ---- primitive curve per veicoli -----------------------------------------------------------------
def loft(mat, stations, cap_start=True, cap_end=True):
    """Superficie fluida per sezioni: stations = [(x, [(d, z), ...])]."""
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


def specchia(half):
    """Mezza sezione dal centro in basso (d=0) al centro in alto (d=0) -> sezione chiusa simmetrica."""
    return half + [(-d, z) for d, z in reversed(half[1:-1])]


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def interp_smooth(pts, x):
    """Interpolazione dolce tra punti di controllo [(x, y)] con leggero arrotondamento ai nodi."""
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x <= x1:
            t = (x - x0) / max(x1 - x0, 1e-6)
            return y0 + (y1 - y0) * t
    return pts[-1][1]


def ruota_3d(x, z, r, d_center, tw, mat_cerchio="cerchione", razze=5, seg=20, lato_esterno=None):
    """Ruota 3D arrotondata: pneumatico con spalla curva + canale + cerchione a razze + borchia centrale."""
    s = lato_esterno if lato_esterno is not None else (1 if d_center >= 0 else -1)
    hw = tw / 2.0
    r_rim = r * 0.62
    r_sh = r * 0.91
    # Profilo pneumatico arrotondato attorno all'asse d (ruota centrata in (x, z, d_center))
    prof = [
        (r_rim, -hw * 0.86),
        (r_sh, -hw),
        (r, -hw * 0.65),
        (r, hw * 0.65),
        (r_sh, hw),
        (r_rim, hw * 0.86),
    ]
    v, f = [], []
    n_p = len(prof)
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        for rr, dd in prof:
            v.append(kit.P(x + rr * ca, z + rr * sa, d_center + dd))
    for i in range(seg):
        i1 = (i + 1) % seg
        for j in range(n_p):
            j1 = (j + 1) % n_p
            f.append([i * n_p + j, i1 * n_p + j, i1 * n_p + j1, i * n_p + j1])
    kit.add("gomma", v, f)

    # Disco freno / fondello scuro interno
    kit.disc("plastica", x, z, r_rim * 0.96, d_center - hw * 0.40, d_center + hw * 0.40, seg=14)
    # Cerchione esterno (canale + flangia + borchia + razze 3D!)
    d_out = d_center + s * hw * 0.88
    d_in = d_center + s * hw * 0.42
    d0, d1 = sorted((d_in, d_out))
    # Bordo/canale del cerchio (anello)
    r_lip = r_rim * 1.02
    r_inner = r_rim * 0.82
    out_pts = kit.arc_pts(x, z, r_lip, r_lip, 0, 2 * math.pi, seg)[:-1]
    in_pts = kit.arc_pts(x, z, r_inner, r_inner, 0, 2 * math.pi, seg)[:-1]
    vr, fr = [], []
    for px, pz in out_pts:
        vr.append(kit.P(px, pz, d0))
        vr.append(kit.P(px, pz, d1))
    for px, pz in in_pts:
        vr.append(kit.P(px, pz, d0))
        vr.append(kit.P(px, pz, d1))
    o_in = 2 * seg
    for i in range(seg):
        i1 = (i + 1) % seg
        # faccia esterna, interna, bordo esterno e interno
        fr.append([2 * i + 1, 2 * i1 + 1, o_in + 2 * i1 + 1, o_in + 2 * i + 1])
        fr.append([2 * i, o_in + 2 * i, o_in + 2 * i1, 2 * i1])
        fr.append([2 * i, 2 * i1, 2 * i1 + 1, 2 * i + 1])
        fr.append([o_in + 2 * i, o_in + 2 * i + 1, o_in + 2 * i1 + 1, o_in + 2 * i1])
    kit.add(mat_cerchio, vr, fr)

    # Mozzo centrale + razze scultoree
    d_hub = d_center + s * hw * 0.82
    kit.disc(mat_cerchio, x, z, r_rim * 0.28, *sorted((d_in, d_hub + s * 0.015)), seg=12)
    if razze > 0:
        for k in range(razze):
            a = 2.0 * math.pi * k / razze
            p0 = (x + r_rim * 0.16 * math.cos(a), z + r_rim * 0.16 * math.sin(a), d_hub)
            p1 = (x + r_rim * 0.88 * math.cos(a), z + r_rim * 0.88 * math.sin(a), d_out - s * 0.01)
            kit.tube(mat_cerchio, p0, p1, r_rim * 0.11, r_rim * 0.08, seg=6)


def ruote(L, W, r, xf, xr, tw=0.23, inset=-0.01, pairs=None, razze=5, mat_cerchio="cerchione"):
    """4 ruote 3D separate (Ruota0..3) a filo parafango con pneumatico arrotondato e cerchi a razze."""
    if pairs is None:
        d = W / 2 - inset - tw / 2
        pairs = [(xf, d), (xf, -d), (xr, d), (xr, -d)]
    out = []
    for i, (x, d) in enumerate(pairs):
        ruota_3d(x, r, r, d, tw, mat_cerchio=mat_cerchio, razze=razze)
        out.append(build("Ruota%d" % i, split_angle_deg=55.0))
    return out


def passaruota_scolpito(x, r, W, mat_arco="plastica", sporgenza=0.048, depth=0.34):
    """Arco passaruota scolpito + vano ruota scuro incavato."""
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.015), s * (W / 2 - depth)))
        kit.half_disc("gomma", x, r, r + 0.055, d0, d1, seg=16)
        a0, a1 = sorted((s * (W / 2 - 0.01), s * (W / 2 + sporgenza)))
        kit.arch_band(mat_arco, x, r, r + 0.105, r + 0.105, 0.055, a0, a1, n=16, t0=math.radians(6), t1=math.radians(174))


def specchietti_aerodinamici(x, z, W, tinta="vernice", grandezza=1.0):
    """Specchietti laterali arrotondati su stelo inclinato."""
    for s in (1, -1):
        d_base = s * (W / 2 - 0.02)
        d_tip = s * (W / 2 + 0.13 * grandezza)
        kit.tube("plastica", (x, z - 0.01, d_base), (x - 0.02, z + 0.04 * grandezza, d_tip * 0.96), 0.018 * grandezza, seg=6)
        # Calotta arrotondata dello specchietto (ellissoide tramite lathe)
        r_m = 0.068 * grandezza
        kit.ball(tinta, x - 0.02, z + 0.055 * grandezza, d_tip, r_m, seg=10)
        # Vetro specchio sul retro
        d0, d1 = sorted((d_tip - s * 0.045 * grandezza, d_tip + s * 0.045 * grandezza))
        kit.box("vetro_auto", x - 0.02 - r_m * 0.95, x - 0.02 - r_m * 0.65,
                z + 0.018 * grandezza, z + 0.092 * grandezza, d0, d1)


def paraurti_aderente(mat, x_end, sgn, hw_fn, z0, z1, wrap=0.34, out_x=0.045, out_d=0.036):
    """Paraurti sagomato a filo carrozzeria (segue ESATTAMENTE hw_fn(x) lungo i fianchi e curva davanti/dietro!)."""
    # Stazioni lungo x dal fianco verso l'estremità, con sezione arrotondata continua (zero fessure!)
    ts = [0.0, 0.25, 0.55, 0.80, 0.94, 1.0]
    st = []
    zc = (z0 + z1) * 0.5
    hz = (z1 - z0) * 0.5
    for t in ts:
        x = (x_end - sgn * wrap) + sgn * (wrap + out_x) * t
        x_clamp = max(-100.0, min(100.0, x))
        # Usa hw_fn dentro la lunghezza e arrotonda la punta del paraurti
        if t < 0.88:
            h = hw_fn(x_clamp) + out_d
        else:
            u = (t - 0.88) / 0.12
            h = (hw_fn(x_end) + out_d) * (1.0 - 0.14 * u * u)
        half = [
            (0.0, z0 + 0.01),
            (h * 0.80, z0),
            (h, z0 + hz * 0.35),
            (h + 0.008, zc),
            (h, z1 - hz * 0.35),
            (h * 0.82, z1),
            (0.0, z1 + 0.008),
        ]
        st.append((x, specchia(half)))
    if sgn < 0:
        st.reverse()
    loft(mat, st)


def dettagli_fiancata_curva(L, hw_fn, g, belt, x_ws, x_rw, ws, rs, porte=4):
    """Modanatura laterale, linee portiere e maniglie arrotondate aderenti alla curvatura della fiancata."""
    zm = g + (belt - g) * 0.44
    xb = (x_ws - ws + x_rw + rs) / 2 + 0.08
    tagli = [x_ws - 0.04, xb] + ([x_rw + rs * 0.28] if porte == 4 else [])
    for s in (1, -1):
        # Fascia paracolpi leggermente bombata lungo le portiere
        x0, x1 = -L / 2 + 0.35, L / 2 - 0.35
        n_seg = 10
        for i in range(n_seg):
            xa = x0 + (x1 - x0) * i / n_seg
            xb_s = x0 + (x1 - x0) * (i + 1) / n_seg
            da = s * (hw_fn(xa) + 0.028)
            db = s * (hw_fn(xb_s) + 0.028)
            kit.tube("plastica", (xa, zm, da), (xb_s, zm, db), 0.022, seg=6)
        for x in tagli[1:]:
            dm = s * (hw_fn(x) + 0.024)
            kit.tube("plastica", (x - 0.16, belt - 0.08, dm), (x - 0.04, belt - 0.08, dm), 0.018, seg=6)


# ---- AUTO: berline, utilitarie, station wagon, sportive, supercar, limousine, pickup ------------
def auto(L, W, g, belt, roof, r, hood, trunk, ws, rs, fo=None, ro=None, cabina="vetro_auto", tinta="vernice",
         spigolo=0.12, pickup=False, bed_wall=0.35, porte=4, tondo=0.16, muso=0.20, rientro=0.15,
         fari="rett", griglia="nera", paraurti="plastica", fascia=False, spoiler=False,
         barre_tetto=False, scudetto=False, doppio_scarico=False, insegna_taxi=False, razze=5):
    """
    Carrozzeria fluida a 24 stazioni longitudinali e sezione curva a 13 punti (bombatura fiancata, spalle morbide,
    cofano bombato, parabrezza curvo, tetto bombato, paraurti avvolgenti, passaruota scolpiti e ruote 3D a razze).
    """
    fo = fo if fo is not None else r * 2.25
    ro = ro if ro is not None else r * 2.35
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws, x_rw = L / 2 - hood, -L / 2 + trunk
    nose = belt - muso

    def hw(x):
        """Mezza larghezza in pianta: rastrematura morbida su muso e coda + leggera bombatura sui passaruota."""
        u_f = max(0.0, (x - (L / 2 - 0.95)) / 0.95)
        u_r = max(0.0, ((-L / 2 + 0.85) - x) / 0.85)
        taper = tondo * (u_f ** 2.1 + u_r ** 2.2)
        # leggera muscolatura sui parafanghi anteriori e posteriori
        fl_f = 0.022 * math.exp(-((x - xf) / (r * 1.45)) ** 2)
        fl_r = 0.028 * math.exp(-((x - xr) / (r * 1.45)) ** 2)
        return W / 2 * (1.0 - taper) + fl_f + fl_r

    # Profilo superiore e inferiore morbidi
    top = [
        (-L / 2, belt - (0.16 if trunk > 0 else 0.06)),
        (-L / 2 + 0.08, belt - (0.07 if trunk > 0 else 0.02)),
        (-L / 2 + 0.25, belt - (0.02 if trunk > 0 else 0.0)),
        (x_rw, belt + 0.01),
        (x_ws, belt),
        (x_ws + hood * 0.45, belt - muso * 0.38),
        (L / 2 - 0.26, nose + 0.05),
        (L / 2 - 0.09, nose - 0.01),
        (L / 2, nose - 0.09),
    ]
    bottom = [
        (-L / 2, g + 0.14),
        (-L / 2 + 0.12, g + 0.04),
        (-L / 2 + 0.30, g),
        (L / 2 - 0.30, g),
        (L / 2 - 0.12, g + 0.04),
        (L / 2, g + 0.12),
    ]

    # 24 stazioni fitte lungo la lunghezza per curve fluide su muso, cofano, fiancate e coda
    base_xs = [
        -L / 2, -L / 2 + 0.04, -L / 2 + 0.12, -L / 2 + 0.25, -L / 2 + 0.45,
        xr - r, xr, xr + r, x_rw, 0.0, xf - r, xf, xf + r, x_ws,
        x_ws + hood * 0.45, L / 2 - 0.45, L / 2 - 0.25, L / 2 - 0.12, L / 2 - 0.04, L / 2,
    ]
    xs = sorted({round(x, 3) for x in base_xs if -L / 2 <= x <= L / 2})
    stations = []
    for x in xs:
        h = hw(x)
        zb = interp_smooth(bottom, x)
        zt = interp_smooth(top, x)
        dh = max(0.18, zt - zb)
        # Bombatura dolce della fiancata (pancia morbida a metà altezza, rientro elegante in basso e spalla curva in alto!)
        belly = 0.032 * (1.0 - max(0.0, (abs(x) - (L / 2 - 0.5)) / 0.5) ** 2)
        crown = (0.045 if x > x_ws else (0.030 if x < x_rw else 0.015))
        half = [
            (0.0, zb),
            (h * 0.72, zb),
            (h - 0.08, zb + dh * 0.06),
            (h - 0.01, zb + dh * 0.20),
            (h + belly, zb + dh * 0.48),
            (h + belly * 0.65, zb + dh * 0.72),
            (h - 0.02, zt - dh * 0.13),
            (h - 0.08, zt - dh * 0.04),
            (h - 0.17, zt + crown * 0.35),
            (h * 0.45, zt + crown * 0.85),
            (0.0, zt + crown),
        ]
        stations.append((x, specchia(half)))
    loft(tinta, stations)

    # ABITACOLO CURVO: parabrezza e lunotto leggermente bombati, finestrini laterali curvi, tetto a cupola morbida!
    zr = roof - 0.075

    def zg(x):
        return interp_smooth([(x_rw, belt + 0.005), (x_rw + rs * 0.5, (belt + zr) * 0.54),
                              (x_rw + rs, zr), (x_ws - ws, zr),
                              (x_ws - ws * 0.5, (belt + zr) * 0.54), (x_ws, belt + 0.005)], x)

    def wb(x):
        return hw(x) - 0.065

    def wt(x, z):
        t_h = max(0.0, min(1.0, (z - belt) / max(roof - belt, 0.2)))
        return wb(x) - rientro * (t_h ** 1.15)

    gx = sorted({round(v, 3) for v in (
        x_rw, x_rw + rs * 0.25, x_rw + rs * 0.60, x_rw + rs,
        (x_rw + rs + x_ws - ws) * 0.5,
        x_ws - ws, x_ws - ws * 0.60, x_ws - ws * 0.25, x_ws
    )})
    g_stations = []
    for x in gx:
        z_top = zg(x)
        w0 = wb(x)
        w1 = wt(x, z_top)
        # Curvatura morbida del vetro laterale e bombatura centrale del parabrezza/lunotto
        zm = belt + (z_top - belt) * 0.52
        wm = (w0 + w1) * 0.5 + 0.022
        bow = 0.028 if (x <= x_rw + rs or x >= x_ws - ws) else 0.018
        g_stations.append((x, specchia([
            (0.0, belt), (w0, belt), (wm, zm), (w1, z_top), (w1 * 0.5, z_top + bow * 0.75), (0.0, z_top + bow)
        ])))
    loft(cabina, g_stations)

    # Tetto arrotondato a cupola morbida (6 stazioni longitudinali, 6 punti per lato -> zero spigoli piatti!)
    rx0, rx1 = x_rw + rs - 0.04, x_ws - ws + 0.04
    rx = [rx0, rx0 + (rx1 - rx0) * 0.12, rx0 + (rx1 - rx0) * 0.35,
          rx0 + (rx1 - rx0) * 0.65, rx0 + (rx1 - rx0) * 0.88, rx1]
    r_stations = []
    for i, x in enumerate(rx):
        w_e = wt(x, zr) + 0.016
        # Leggera curva anche in lunghezza (il tetto scende dolcemente verso parabrezza e lunotto)
        end_drop = 0.020 if i in (0, len(rx) - 1) else (0.006 if i in (1, len(rx) - 2) else 0.0)
        z_r = roof - end_drop
        r_stations.append((x, specchia([
            (0.0, zr - 0.015),
            (w_e, zr - 0.015),
            (w_e + 0.006, zr + 0.025),
            (w_e - 0.05, z_r - 0.018),
            (w_e * 0.55, z_r + 0.015),
            (0.0, z_r + 0.028),
        ])))
    loft(tinta, r_stations)

    # Montanti arrotondati A, B, C
    xb = (x_ws - ws + x_rw + rs) / 2 + 0.08
    for s in (1, -1):
        kit.tube(tinta, (x_ws, belt, s * (wb(x_ws) - 0.01)), (x_ws - ws, zr, s * wt(x_ws - ws, zr)), 0.032, 0.028, seg=8)
        kit.tube(tinta, (x_rw, belt, s * (wb(x_rw) - 0.01)), (x_rw + rs, zr, s * wt(x_rw + rs, zr)), 0.052, 0.044, seg=8)
        kit.tube(tinta, (xb, belt, s * (wb(xb) + 0.008)), (xb, zr, s * (wt(xb, zr) + 0.008)), 0.032, 0.028, seg=8)
        if barre_tetto:
            kit.tube("plastica", (rx0 + 0.15, roof + 0.04, s * (wt(rx0 + 0.15, zr) - 0.08)),
                     (rx1 - 0.15, roof + 0.04, s * (wt(rx1 - 0.15, zr) - 0.08)), 0.018, seg=6)
            for xp in (rx0 + 0.25, rx1 - 0.25):
                kit.tube("plastica", (xp, roof - 0.01, s * (wt(xp, zr) - 0.08)),
                         (xp, roof + 0.04, s * (wt(xp, zr) - 0.08)), 0.018, seg=6)

    if spoiler and trunk > 0.2:
        w_sp = hw(-L / 2 + 0.15) * 0.88
        kit.tube(tinta, (-L / 2 + 0.12, belt + 0.03, -w_sp), (-L / 2 + 0.12, belt + 0.03, w_sp), 0.032, seg=8)

    if insegna_taxi:
        # Insegna "TAXI" arrotondata sul tetto
        xc_t = (rx0 + rx1) * 0.5 + 0.12
        kit.loft_box_pod if False else None
        loft("freccia", [
            (xc_t - 0.10, specchia([(0, roof + 0.01), (0.24, roof + 0.01), (0.21, roof + 0.13), (0, roof + 0.15)])),
            (xc_t + 0.10, specchia([(0, roof + 0.01), (0.24, roof + 0.01), (0.21, roof + 0.13), (0, roof + 0.15)])),
        ])

    if pickup:
        x0 = x_rw - 0.05
        for d0, d1 in ((W / 2 - 0.06, W / 2 + 0.01), (-W / 2 - 0.01, -W / 2 + 0.06)):
            kit.box(tinta, -L / 2 + 0.06, x0, belt, belt + bed_wall, d0, d1)
        kit.box(tinta, -L / 2 + 0.03, -L / 2 + 0.09, belt - 0.04, belt + bed_wall, -W / 2 + 0.05, W / 2 - 0.05)
        kit.box("plastica", -L / 2 + 0.09, x0, belt - 0.02, belt + 0.01, -W / 2 + 0.05, W / 2 - 0.05)
        # Roll-bar cromato dietro la cabina del pickup
        for s in (1, -1):
            kit.tube("cromo", (x0 - 0.08, belt + 0.02, s * (W / 2 - 0.12)), (x0 - 0.08, roof - 0.08, s * (W / 2 - 0.24)), 0.032, seg=8)
            kit.tube("cromo", (x0 - 0.08, roof - 0.08, s * (W / 2 - 0.24)), (x0 - 0.58, belt + 0.10, s * (W / 2 - 0.12)), 0.028, seg=8)
        kit.tube("cromo", (x0 - 0.08, roof - 0.08, -(W / 2 - 0.24)), (x0 - 0.08, roof - 0.08, W / 2 - 0.24), 0.032, seg=8)

    # FRONTALE CURVO: fari, mascherina, scudetto Alfa, paraurti aderenti, targa
    hn, xn = hw(L / 2 - 0.04), L / 2
    zl1 = nose - 0.04
    zl0 = zl1 - (0.14 if fari == "tondi2" else 0.13)
    if fari == "tondi2":
        for s in (1, -1):
            for k in (0, 1):
                d = s * (hn - 0.14 - k * 0.18)
                kit.tube("cromo", (xn - 0.04, (zl0 + zl1) / 2, d), (xn + 0.024, (zl0 + zl1) / 2, d), 0.078, seg=14)
                kit.tube("fanale", (xn - 0.02, (zl0 + zl1) / 2, d), (xn + 0.032, (zl0 + zl1) / 2, d), 0.064, seg=14)
        luce_int = hn - 0.40
    else:
        for s in (1, -1):
            d_out = s * (hn - 0.04)
            d_in = s * (hn - 0.37)
            d0, d1 = sorted((d_out, d_in))
            kit.box("cromo", xn - 0.07, xn + 0.018, zl0 - 0.01, zl1 + 0.01, d0, d1)
            kit.box("fanale", xn - 0.05, xn + 0.026, zl0, zl1, d0, d1)
            e0, e1 = sorted((s * (hn + 0.02), s * (hn - 0.05)))
            kit.box("freccia", xn - 0.12, xn + 0.014, zl0, zl1, e0, e1)
        luce_int = hn - 0.39

    if griglia == "pannello":
        kit.box("plastica", xn - 0.05, xn + 0.012, zl0 - 0.05, zl1 + 0.03, -hn + 0.03, hn - 0.03)
    kit.box("plastica", xn - 0.05, xn + 0.016, zl0, zl1, -luce_int, luce_int)
    if scudetto:
        # Iconico scudetto triangolare cromato Alfa Remo (sporge netto sul muso!)
        kit.prism("cromo", [(xn + 0.010, zl0 - 0.12), (xn + 0.042, zl0 - 0.10), (xn + 0.038, zl1 + 0.04), (xn + 0.010, zl1 + 0.04)], -0.15, 0.15)
        kit.prism("plastica", [(xn + 0.018, zl0 - 0.10), (xn + 0.047, zl0 - 0.09), (xn + 0.043, zl1 + 0.02), (xn + 0.018, zl1 + 0.02)], -0.12, 0.12)
        for i in range(4):
            z_s = zl0 - 0.06 + i * 0.045
            kit.box("cromo", xn + 0.036, xn + 0.052, z_s, z_s + 0.010, -0.10, 0.10)
    elif griglia == "barre":
        for i in range(5):
            d = (i - 2) * 0.032
            kit.box("cromo", xn + 0.008, xn + 0.025, zl0 + 0.015, zl1 - 0.015, d - 0.006, d + 0.006)
    elif griglia == "righe":
        for i in range(3):
            z = zl0 + 0.025 + i * (zl1 - zl0 - 0.05) / 2
            kit.box("cromo", xn + 0.008, xn + 0.024, z - 0.006, z + 0.006, -luce_int, luce_int)

    # Paraurti aderenti continui davanti e dietro + presa d'aria + targhe
    zb0 = interp_smooth(bottom, L / 2) - 0.03
    paraurti_aderente(paraurti, L / 2, 1, hw, zb0, zb0 + 0.19, wrap=0.34)
    paraurti_aderente(paraurti, -L / 2, -1, hw, zb0, zb0 + 0.19, wrap=0.34)
    kit.box("plastica", L / 2 + 0.02, L / 2 + 0.055, zb0 + 0.02, zb0 + 0.09, -hn * 0.55, hn * 0.55)
    kit.box("targa", L / 2 + 0.046, L / 2 + 0.058, zb0 + 0.04, zb0 + 0.15, -0.25, 0.25)
    kit.box("targa", -L / 2 - 0.058, -L / 2 - 0.046, zb0 + 0.12, zb0 + 0.23, -0.25, 0.25)

    # Fanali posteriori avvolgenti (rosso + freccia ambra + retromarcia)
    zt_r = interp_smooth(top, -L / 2 + 0.04)
    hr = hw(-L / 2 + 0.04)
    for s in (1, -1):
        d0, d1 = sorted((s * (hr - 0.03), s * (hr - 0.36)))
        kit.box("fanale_rosso", -L / 2 - 0.018, -L / 2 + 0.04, zt_r - 0.26, zt_r - 0.10, d0, d1)
        f0, f1 = sorted((s * (hr + 0.005), s * (hr - 0.09)))
        kit.box("freccia", -L / 2 - 0.016, -L / 2 + 0.06, zt_r - 0.26, zt_r - 0.18, f0, f1)

    # Tubo di scarico cromato (singolo o doppio sulle sportive)
    scarichi = (-hr * 0.55, hr * 0.55) if doppio_scarico else (-hr * 0.52,)
    for ds in scarichi:
        kit.tube("cromo", (-L / 2 + 0.25, g + 0.05, ds), (-L / 2 - 0.07, g + 0.05, ds), 0.032, seg=8)

    if fascia:
        for s in (1, -1):
            d0, d1 = sorted((s * (W / 2 + 0.026), s * (W / 2 - 0.01)))
            kit.box("plastica", xr + r + 0.12, xf - r - 0.12, g + 0.02, g + 0.30, d0, d1)

    dettagli_fiancata_curva(L, hw, g, belt, x_ws, x_rw, ws, rs, porte)
    specchietti_aerodinamici(x_ws - 0.06, belt + 0.02, W, tinta=tinta)
    for x in (xf, xr):
        passaruota_scolpito(x, r, W, mat_arco="plastica" if fascia or pickup else tinta, sporgenza=0.030)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr, razze=razze)


# ---- FURGONI ARROTONDATI (loft curvo completo, niente scatoloni!) --------------------------------
def furgone(L, W, g, belt, roof, r, hood, ws, fo=None, ro=None, tinta="vernice", finestrini=1.35):
    fo = fo if fo is not None else r * 2.25
    ro = ro if ro is not None else r * 2.55
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws = L / 2 - hood
    nose = belt - 0.18

    def hw(x):
        uf = max(0.0, (x - (L / 2 - 0.85)) / 0.85)
        ur = max(0.0, ((-L / 2 + 0.45) - x) / 0.45)
        return W / 2 * (1.0 - 0.11 * uf ** 2 - 0.05 * ur ** 2)

    top = [
        (-L / 2, roof - 0.10), (-L / 2 + 0.10, roof - 0.02), (-L / 2 + 0.30, roof),
        (x_ws - ws, roof), (x_ws - ws * 0.5, (belt + roof) * 0.52),
        (x_ws, belt + 0.02), (L / 2 - 0.18, nose + 0.05), (L / 2, nose - 0.06),
    ]
    bot = [(-L / 2, g + 0.08), (-L / 2 + 0.2, g), (L / 2 - 0.2, g), (L / 2, g + 0.10)]
    xs = sorted({round(x, 3) for x in [
        -L / 2, -L / 2 + 0.08, -L / 2 + 0.28, xr, 0.0, xf,
        x_ws - ws - 0.15, x_ws - ws, x_ws - ws * 0.5, x_ws,
        L / 2 - 0.35, L / 2 - 0.15, L / 2 - 0.04, L / 2
    ]})
    stations = []
    for x in xs:
        h, zb, zt = hw(x), interp_smooth(bot, x), interp_smooth(top, x)
        dh = max(0.2, zt - zb)
        taper_top = 0.09 if zt > belt + 0.2 else 0.05
        half = [
            (0.0, zb), (h * 0.75, zb), (h - 0.05, zb + dh * 0.06),
            (h + 0.02, zb + dh * 0.35), (h + 0.01, zb + dh * 0.65),
            (h - taper_top * 0.6, zt - dh * 0.10), (h - taper_top - 0.06, zt - 0.02),
            (h * 0.5, zt + 0.03), (0.0, zt + 0.04),
        ]
        stations.append((x, specchia(half)))
    loft(tinta, stations)

    # Parabrezza curvo a filo esterno (segue la bombatura del muso: zero compenetrazioni!) e finestrini cabina
    ws_st = []
    for t in (0.0, 0.35, 0.70, 1.0):
        x_w = x_ws - ws * t
        z_surf = interp_smooth(top, x_w)
        h_w = hw(x_w) - 0.14
        ws_st.append((x_w + 0.09, specchia([(0.0, z_surf + 0.065), (h_w * 0.55, z_surf + 0.055), (h_w, z_surf + 0.015),
                                            (h_w, z_surf - 0.025), (0.0, z_surf - 0.015)])))
    loft("vetro_auto", ws_st)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.028), s * (W / 2 - 0.04)))
        kit.prism("vetro_auto", [(x_ws - finestrini, belt + 0.04), (x_ws - 0.08, belt + 0.04),
                                 (x_ws - ws + 0.06, roof - 0.18), (x_ws - finestrini, roof - 0.18)], d0, d1)
    # Paraurti aderenti, fari, mascherina e specchietti grandi
    hn = hw(L / 2 - 0.05)
    paraurti_aderente("plastica", L / 2, 1, hw, g, g + 0.22, wrap=0.30)
    paraurti_aderente("plastica", -L / 2, -1, hw, g, g + 0.22, wrap=0.28)
    zl0, zl1 = nose - 0.22, nose - 0.06
    for s in (1, -1):
        d0, d1 = sorted((s * (hn - 0.05), s * (hn - 0.34)))
        kit.box("fanale", L / 2 - 0.05, L / 2 + 0.015, zl0, zl1, d0, d1)
        f0, f1 = sorted((s * (W / 2 - 0.08), s * (W / 2 - 0.28)))
        kit.box("fanale_rosso", -L / 2 - 0.018, -L / 2 + 0.03, g + 0.32, g + 0.72, f0, f1)
    kit.box("plastica", L / 2 - 0.04, L / 2 + 0.01, zl0, zl1, -(hn - 0.36), hn - 0.36)
    kit.box("targa", L / 2 + 0.045, L / 2 + 0.058, g + 0.05, g + 0.16, -0.26, 0.26)
    kit.box("targa", -L / 2 - 0.058, -L / 2 - 0.045, g + 0.30, g + 0.41, -0.26, 0.26)
    specchietti_aerodinamici(x_ws - 0.12, belt + 0.10, W, tinta="plastica", grandezza=1.25)
    for x in (xf, xr):
        passaruota_scolpito(x, r, W, mat_arco="plastica", sporgenza=0.03)


# ---- CAMION ARROTONDATI --------------------------------------------------------------------------
def camion(L, W, g, r, cab_len, cab_h, hood, bed_h, tinta="vernice", sponde="legno", telone=False):
    xf, xr = L / 2 - r * 2.4, -L / 2 + r * 3.0
    x_cab0 = L / 2 - hood - cab_len
    xc1 = L / 2 - hood
    belt = g + 0.78

    # Telaio e serbatoio cilindrico laterale
    kit.box("plastica", -L / 2 + 0.2, L / 2 - 0.2, g - 0.1, g + 0.12, -W / 2 + 0.32, W / 2 - 0.32)
    kit.disc("ferro", x_cab0 - 0.55, g + 0.04, 0.22, W / 2 - 0.45, W / 2 - 0.08, seg=12)

    # Cofano arrotondato sul Fiat 615 (hood > 0)
    if hood > 0:
        hw_h = W / 2 - 0.30
        h_xs = [xc1, xc1 + hood * 0.4, L / 2 - 0.18, L / 2 - 0.05, L / 2]
        h_st = []
        for x in h_xs:
            uf = max(0.0, (x - (L / 2 - 0.45)) / 0.45)
            h = hw_h * (1.0 - 0.14 * uf ** 2)
            zt = belt + 0.06 - 0.16 * uf ** 1.5
            zb = g + 0.10
            h_st.append((x, specchia([(0, zb), (h - 0.05, zb), (h, zb + 0.14), (h, zt - 0.12),
                                      (h - 0.08, zt), (0, zt + 0.06)])))
        loft(tinta, h_st)

    # Cabina arrotondata (tetti e spigoli morbidi!)
    c_xs = [x_cab0, x_cab0 + 0.12, (x_cab0 + xc1) * 0.5, xc1 - 0.16, xc1 - 0.04, xc1]
    c_st = []
    for x in c_xs:
        uf = max(0.0, (x - (xc1 - 0.30)) / 0.30)
        h = W / 2 * (1.0 - 0.08 * uf ** 2)
        zt = cab_h - 0.14 * uf ** 2
        zb = g + 0.10
        c_st.append((x, specchia([(0, zb), (h - 0.06, zb), (h + 0.02, (zb + zt) * 0.45),
                                  (h - 0.04, zt - 0.16), (h - 0.14, zt), (0, zt + 0.05)])))
    loft(tinta, c_st)
    kit.box("vetro_auto", xc1 - 0.02, xc1 + 0.015, belt + 0.14, cab_h - 0.24, -W / 2 + 0.16, W / 2 - 0.16)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.016), s * (W / 2 - 0.04)))
        kit.box("vetro_auto", x_cab0 + 0.24, xc1 - 0.18, belt + 0.14, cab_h - 0.26, d0, d1)

    # Cassone + eventuale telone ad arco curvo
    fl = max(g + 0.12, 2 * r + 0.08)
    xb1 = x_cab0 - 0.12
    kit.box(sponde, -L / 2, xb1, fl, fl + 0.12, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.06, W / 2), (-W / 2, -W / 2 + 0.06)):
        kit.box(sponde, -L / 2, xb1, fl + 0.12, fl + 0.12 + bed_h, d0, d1)
    kit.box(sponde, -L / 2, -L / 2 + 0.06, fl + 0.12, fl + 0.12 + bed_h, -W / 2, W / 2)
    kit.box(sponde, xb1 - 0.06, xb1, fl + 0.12, fl + 0.12 + bed_h + 0.3, -W / 2, W / 2)
    if telone:
        zt0 = fl + 0.12 + bed_h
        zt1 = cab_h + 0.18
        wt = W / 2 - 0.02
        t_xs = [-L / 2, -L / 2 + 0.2, (xb1 - L / 2) * 0.5, xb1 - 0.2, xb1]
        loft("telone", [(x, specchia([(0, zt0), (wt, zt0), (wt, zt1 - 0.25),
                                      (wt - 0.18, zt1 - 0.04), (0, zt1 + 0.08)])) for x in t_xs])

    # Paraurti, fari tondi e specchietti
    paraurti_aderente("plastica", L / 2, 1, lambda _x: W / 2 - (0.14 if hood > 0 else 0.0), g + 0.02, g + 0.24, wrap=0.24)
    for s in (1, -1):
        d_f = s * (W / 2 - (0.42 if hood > 0 else 0.26))
        kit.tube("cromo", (L / 2 - 0.04, g + 0.42, d_f), (L / 2 + 0.02, g + 0.42, d_f), 0.10, seg=12)
        kit.tube("fanale", (L / 2 - 0.02, g + 0.42, d_f), (L / 2 + 0.03, g + 0.42, d_f), 0.085, seg=12)
        f0, f1 = sorted((s * (W / 2 - 0.12), s * (W / 2 - 0.42)))
        kit.box("fanale_rosso", -L / 2 - 0.018, -L / 2 + 0.03, fl - 0.16, fl, f0, f1)
    specchietti_aerodinamici(xc1 - 0.20, belt + 0.30, W, tinta="plastica", grandezza=1.35)
    for x in (xf, xr):
        passaruota_scolpito(x, r, W, mat_arco="plastica", sporgenza=0.03, depth=0.14)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr, tw=0.30, inset=0.06, razze=6)


# ---- I VEICOLI ITALIANI DEL SALENTO -------------------------------------------------------------
def berlina():                       # tre volumi classica (Fiet 132, Tempera, Lancetta Prismo...)
    return auto(L=4.25, W=1.68, g=0.25, belt=0.92, roof=1.39, r=0.30, hood=1.15, trunk=0.82, ws=0.52, rs=0.44,
                tondo=0.14, muso=0.16, rientro=0.14, fari="tondi2", griglia="righe", paraurti="cromo", razze=5)


def pandora():                       # Fiet Pandora: compatta italiana morbida e simpatica (non un cubo!)
    return auto(L=3.45, W=1.54, g=0.25, belt=0.90, roof=1.46, r=0.28, hood=0.66, trunk=0.0, ws=0.44, rs=0.12,
                fo=0.62, ro=0.50, porte=2, tondo=0.11, muso=0.22, rientro=0.10, fascia=True, griglia="pannello", razze=4)


def duo():                           # Fiet Duo / Lancetta Epsilon / Rimo: compatta slanciata anni '80-'90
    return auto(L=3.70, W=1.58, g=0.24, belt=0.88, roof=1.41, r=0.28, hood=0.82, trunk=0.0, ws=0.52, rs=0.28,
                fo=0.70, ro=0.55, porte=4, tondo=0.15, muso=0.25, rientro=0.13, griglia="barre", razze=5)


def primula():                       # Autonera Primula: piccola fastback tondeggiante
    return auto(L=3.80, W=1.60, g=0.24, belt=0.84, roof=1.35, r=0.28, hood=0.92, trunk=0.0, ws=0.52, rs=0.48,
                porte=2, tondo=0.20, muso=0.22, rientro=0.16, fari="tondi2", paraurti="cromo", razze=4)


def bassa_marea():                   # Fiet Bassa Marea SW: station wagon sinuosa con barre al tetto
    return auto(L=4.50, W=1.74, g=0.26, belt=0.93, roof=1.48, r=0.31, hood=1.08, trunk=0.0, ws=0.58, rs=0.18,
                tondo=0.16, muso=0.24, rientro=0.14, barre_tetto=True, razze=5)


def alfa():                          # Alfa Remo 157/165/76: bassa, sinuosa, scudetto cromato e spoilerino!
    return auto(L=4.44, W=1.77, g=0.23, belt=0.87, roof=1.38, r=0.32, hood=1.28, trunk=0.78, ws=0.66, rs=0.52,
                tondo=0.20, muso=0.28, rientro=0.18, scudetto=True, spoiler=True, doppio_scarico=True, razze=5)


def cinqueporte():                   # Maserotti Cinqueporte / Lancetta Tesi: ammiraglia GT filante
    return auto(L=4.92, W=1.85, g=0.24, belt=0.90, roof=1.40, r=0.33, hood=1.40, trunk=0.92, ws=0.65, rs=0.54,
                tondo=0.20, muso=0.26, rientro=0.18, griglia="barre", paraurti="vernice",
                spoiler=True, doppio_scarico=True, razze=6)


def limousine():                     # Mercedez Classe Z Limousine: lunga ed elegante
    return auto(L=5.60, W=1.88, g=0.25, belt=0.94, roof=1.45, r=0.33, hood=1.42, trunk=1.02, ws=0.62, rs=0.50,
                tondo=0.16, muso=0.20, rientro=0.15, griglia="righe", paraurti="cromo", razze=6)


def taxi():                          # Taxi Lecce: berlina bianca arrotondata con insegna luminosa sul tetto
    return auto(L=4.40, W=1.74, g=0.25, belt=0.92, roof=1.40, r=0.31, hood=1.16, trunk=0.84, ws=0.56, rs=0.45,
                tondo=0.16, muso=0.22, rientro=0.15, tinta="bianco_auto", insegna_taxi=True, razze=5)


def pickup():                        # Mitsubushi L201 / Fiet Sentiero: cabina curva, roll-bar cromato e cassone
    return auto(L=5.00, W=1.78, g=0.40, belt=1.10, roof=1.72, r=0.36, hood=1.18, trunk=1.95, ws=0.44, rs=0.06,
                fo=0.85, ro=1.10, pickup=True, porte=2, tondo=0.13, muso=0.18, rientro=0.12, razze=6)


def campagnolo():                    # Fiet Campagnolo: fuoristrada retrò morbido con fari tondi e ruota di scorta
    return auto(L=3.85, W=1.64, g=0.40, belt=1.00, roof=1.86, r=0.36, hood=1.02, trunk=0.0, ws=0.16, rs=0.04,
                fo=0.66, ro=0.60, cabina="telone", porte=2, tondo=0.09, muso=0.10, rientro=0.06,
                fari="tondi2", paraurti="cromo", razze=5)


def ducatone():
    L, W, r = 5.0, 1.96, 0.34
    furgone(L, W, g=0.32, belt=1.04, roof=2.28, r=r, hood=0.72, ws=0.58)
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.85, -L / 2 + 1.0, razze=5)


def scudetto():
    L, W, r = 4.5, 1.82, 0.31
    furgone(L, W, g=0.29, belt=0.98, roof=1.88, r=r, hood=0.86, ws=0.58)
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.80, -L / 2 + 0.85, razze=5)


def ambulanza():
    L, W, r = 5.4, 2.02, 0.34
    furgone(L, W, g=0.32, belt=1.04, roof=2.48, r=r, hood=0.72, ws=0.58, tinta="bianco_auto")
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.025), s * (W / 2 - 0.01)))
        kit.box("freccia", -L / 2 + 0.20, L / 2 - 0.90, 1.15, 1.32, d0, d1)
    # Barra lampeggiante arrotondata blu/bianca sul tetto
    loft("fanale", [
        (L / 2 - 1.15, specchia([(0, 2.48), (0.56, 2.48), (0.52, 2.60), (0, 2.63)])),
        (L / 2 - 0.82, specchia([(0, 2.48), (0.56, 2.48), (0.52, 2.60), (0, 2.63)])),
    ])
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.85, -L / 2 + 1.10, razze=5)


def camion_615():
    return camion(L=5.9, W=2.05, g=0.60, r=0.44, cab_len=1.32, cab_h=2.34, hood=1.12, bed_h=0.45, telone=True)


def camion_682():
    return camion(L=7.0, W=2.40, g=0.68, r=0.52, cab_len=1.72, cab_h=2.88, hood=0.0, bed_h=0.70, sponde="vernice")


def bus():                           # Autobus FSE aerodinamico (loft arrotondato, tetto bombato e unità A/C!)
    L, W, r = 11.0, 2.52, 0.50
    g, belt, roof = 0.42, 1.25, 3.05
    xs = [-L / 2, -L / 2 + 0.10, -L / 2 + 0.35, -3.0, 0.0, 3.0, L / 2 - 0.45, L / 2 - 0.14, L / 2]
    st = []
    for x in xs:
        uf = max(0.0, (x - (L / 2 - 0.6)) / 0.6)
        ur = max(0.0, ((-L / 2 + 0.5) - x) / 0.5)
        h = W / 2 * (1.0 - 0.07 * uf ** 2 - 0.06 * ur ** 2)
        zt = roof - 0.14 * uf ** 2 - 0.10 * ur ** 2
        zb = g + 0.10 * (uf ** 2 + ur ** 2)
        st.append((x, specchia([
            (0, zb), (h - 0.10, zb), (h + 0.02, zb + 0.28), (h + 0.02, zt - 0.25),
            (h - 0.12, zt - 0.02), (h * 0.55, zt + 0.06), (0, zt + 0.08)
        ])))
    loft("bianco_auto", st)
    # Unit A/C arrotondata sul tetto
    loft("bianco_auto", [
        (-1.6, specchia([(0, roof + 0.05), (0.85, roof + 0.05), (0.72, roof + 0.28), (0, roof + 0.31)])),
        (1.6, specchia([(0, roof + 0.05), (0.85, roof + 0.05), (0.72, roof + 0.28), (0, roof + 0.31)])),
    ])
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.026), s * (W / 2 - 0.02)))
        kit.box("vetro_auto", -L / 2 + 0.45, L / 2 - 0.42, belt, roof - 0.36, d0, d1)
        kit.box("verde_fse", -L / 2 + 0.25, L / 2 - 0.25, g + 0.28, g + 0.64, d0, d1)
    kit.box("vetro_auto", L / 2 - 0.02, L / 2 + 0.015, 1.05, roof - 0.30, -W / 2 + 0.20, W / 2 - 0.20)
    kit.box("vetro_auto", -L / 2 - 0.015, -L / 2 + 0.02, 1.60, roof - 0.38, -W / 2 + 0.24, W / 2 - 0.24)
    paraurti_aderente("plastica", L / 2, 1, lambda _x: W / 2 - 0.05, g, g + 0.28, wrap=0.34)
    paraurti_aderente("plastica", -L / 2, -1, lambda _x: W / 2 - 0.05, g, g + 0.28, wrap=0.34)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 - 0.18), s * (W / 2 - 0.50)))
        kit.box("fanale", L / 2 - 0.04, L / 2 + 0.02, g + 0.32, g + 0.50, d0, d1)
        kit.box("fanale_rosso", -L / 2 - 0.02, -L / 2 + 0.04, g + 0.38, g + 0.72, d0, d1)
    specchietti_aerodinamici(L / 2 - 0.22, 2.15, W, tinta="plastica", grandezza=1.5)
    xf, xr = L / 2 - 2.5, -L / 2 + 3.0
    for x in (xf, xr):
        passaruota_scolpito(x, r, W, mat_arco="plastica", sporgenza=0.02, depth=0.40)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr, tw=0.32, inset=0.08, razze=6)


def ape():                           # Piaggo Apetta Car: cabina curva a goccia, faro tondo cromato e cassone
    L, W, r = 3.0, 1.36, 0.25
    g = 0.28
    x_cab0, x_cab1 = 0.26, 1.50
    # Cabina arrotondata che si stringe dolcemente sul muso triangolare tipico dell'Ape!
    c_xs = [x_cab0, x_cab0 + 0.25, 0.85, 1.18, 1.38, x_cab1]
    c_st = []
    for x in c_xs:
        t = (x - x_cab0) / (x_cab1 - x_cab0)
        h = 0.63 * (1.0 - 0.58 * (t ** 1.7))
        zb = g + 0.12 * (t ** 2)
        zt = 1.74 - 0.72 * (max(0.0, t - 0.55) / 0.45) ** 1.4
        c_st.append((x, specchia([
            (0, zb), (h * 0.78, zb), (h + 0.02, zb + (zt - zb) * 0.38),
            (h - 0.04, zt - 0.12), (h * 0.65, zt), (0, zt + 0.04)
        ])))
    loft("vernice", c_st)
    # Parabrezza inclinato curvo a filo esterno (segue la curva della cabina a goccia!)
    ape_ws = []
    for t in (0.0, 0.5, 1.0):
        xw = 1.44 - 0.30 * t
        tt = (xw - x_cab0) / (x_cab1 - x_cab0)
        zt_s = 1.74 - 0.72 * (max(0.0, tt - 0.55) / 0.45) ** 1.4
        hw_w = 0.63 * (1.0 - 0.58 * (tt ** 1.7)) - 0.07
        ape_ws.append((xw + 0.08, specchia([(0.0, zt_s + 0.06), (hw_w, zt_s + 0.015),
                                            (hw_w, zt_s - 0.025), (0.0, zt_s - 0.015)])))
    loft("vetro_auto", ape_ws)
    for s in (1, -1):
        d0, d1 = sorted((s * 0.635, s * 0.58))
        kit.box("vetro_auto", x_cab0 + 0.16, 1.06, 1.02, 1.56, d0, d1)
    # Faro tondo cromato centrale + parafango curvo sulla ruota anteriore
    kit.tube("cromo", (1.44, 0.82, 0.0), (1.53, 0.82, 0.0), 0.10, seg=14)
    kit.tube("fanale", (1.46, 0.82, 0.0), (1.54, 0.82, 0.0), 0.082, seg=14)
    kit.arch_band("vernice", x_cab1 - 0.15, r, r + 0.08, r + 0.08, 0.04, -0.10, 0.10, n=12)
    specchietti_aerodinamici(1.05, 1.15, 1.24, tinta="plastica", grandezza=0.85)
    # Cassone con bordi arrotondati e fanali
    kit.box("plastica", -L / 2 + 0.08, x_cab0, g, g + 0.08, -0.32, 0.32)
    kit.box("vernice", -L / 2, x_cab0 - 0.04, g + 0.24, g + 0.32, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.045, W / 2), (-W / 2, -W / 2 + 0.045)):
        kit.box("vernice", -L / 2, x_cab0 - 0.04, g + 0.32, g + 0.72, d0, d1)
    kit.box("vernice", -L / 2, -L / 2 + 0.045, g + 0.32, g + 0.72, -W / 2, W / 2)
    for s in (1, -1):
        d0, d1 = sorted((s * 0.24, s * 0.42))
        kit.box("fanale_rosso", -L / 2 - 0.016, -L / 2 + 0.01, g + 0.40, g + 0.52, d0, d1)
    build("carrozzeria")
    xf, xr, dr = x_cab1 - 0.15, -L / 2 + 0.58, W / 2 - 0.20
    return ruote(L, W, r, xf, xr, tw=0.09, pairs=[(xf, 0.045), (xf, -0.045), (xr, dr), (xr, -dr)], razze=4)


def vespetta(cassetta=False):        # Piaggo Vespetta: scudo curvo e pance tonde iconiche!
    L, r = 1.82, 0.21
    # Scudo anteriore avvolgente a clessidra (loft curvo!)
    sc_xs = [0.46, 0.54, 0.62, 0.68]
    sc_st = []
    for i, x in enumerate(sc_xs):
        w_s = 0.24 + 0.08 * math.sin(math.pi * i / 3)
        z0 = 0.24 + 0.08 * i
        z1 = 0.96 + 0.03 * i
        sc_st.append((x, specchia([(0, z0), (w_s * 0.85, z0 + 0.12), (w_s, (z0 + z1) * 0.5),
                                   (w_s * 0.75, z1 - 0.08), (0, z1)])))
    loft("vernice", sc_st)
    # Pedana + tunnel centrale
    loft("vernice", [
        (-0.34, specchia([(0, 0.21), (0.23, 0.22), (0.23, 0.28), (0.08, 0.30), (0, 0.36)])),
        (0.54, specchia([(0, 0.21), (0.24, 0.22), (0.24, 0.28), (0.08, 0.30), (0, 0.36)])),
    ])
    # Pance posteriori tonde a goccia (la silhouette inconfondibile della Vespa!)
    p_xs = [-0.88, -0.80, -0.64, -0.44, -0.28, -0.18]
    p_st = []
    for i, x in enumerate(p_xs):
        t = i / (len(p_xs) - 1)
        w_p = 0.10 + 0.24 * math.sin(math.pi * t) ** 0.8
        zb = 0.30 + 0.12 * (1.0 - math.sin(math.pi * t))
        zt = 0.79 - 0.16 * ((t - 0.45) ** 2)
        p_st.append((x, specchia([
            (0, zb), (w_p * 0.72, zb + 0.05), (w_p, (zb + zt) * 0.48),
            (w_p * 0.78, zt - 0.05), (0, zt + 0.02)
        ])))
    loft("vernice", p_st)
    # Parafango anteriore curvo + sella sagomata
    kit.arch_band("vernice", 0.70, r, r + 0.09, r + 0.09, 0.045, -0.11, 0.11, n=12)
    loft("plastica", [
        (-0.74, specchia([(0, 0.77), (0.14, 0.78), (0.13, 0.86), (0, 0.89)])),
        (-0.24, specchia([(0, 0.77), (0.13, 0.78), (0.12, 0.85), (0, 0.88)])),
    ])
    # Manubrio con cupolino tondo e faro circolare cromato
    kit.tube("cromo", (0.68, 0.36, 0), (0.61, 1.04, 0), 0.030, seg=8)
    kit.tube("vernice", (0.61, 1.06, -0.28), (0.61, 1.06, 0.28), 0.036, 0.026, seg=10)
    kit.tube("plastica", (0.61, 1.06, -0.37), (0.61, 1.06, -0.26), 0.022, seg=8)
    kit.tube("plastica", (0.61, 1.06, 0.26), (0.61, 1.06, 0.37), 0.022, seg=8)
    kit.ball("vernice", 0.62, 1.06, 0.0, 0.10, seg=12)
    kit.tube("cromo", (0.66, 1.06, 0.0), (0.73, 1.06, 0.0), 0.072, seg=14)
    kit.tube("fanale", (0.69, 1.06, 0.0), (0.745, 1.06, 0.0), 0.060, seg=14)
    kit.box("fanale_rosso", -0.90, -0.86, 0.60, 0.69, -0.055, 0.055)
    if cassetta:
        loft("bianco_auto", [
            (-0.96, specchia([(0, 0.86), (0.25, 0.86), (0.25, 1.22), (0.21, 1.26), (0, 1.27)])),
            (-0.46, specchia([(0, 0.86), (0.25, 0.86), (0.25, 1.22), (0.21, 1.26), (0, 1.27)])),
        ])
    build("carrozzeria")
    xf, xr = 0.70, -0.60
    return ruote(L, 0.42, r, xf, xr, tw=0.075, pairs=[(xf, 0.038), (xf, -0.038), (xr, 0.038), (xr, -0.038)], razze=4)


def moto():                          # Ducatti / Moto Guzzo / Aprilla: serbatoio a goccia, fari tondi, scarico cromato
    r = 0.31
    xf, xr = 0.74, -0.70
    # Serbatoio scolpito a goccia (loft morbido!)
    t_xs = [-0.14, 0.04, 0.26, 0.46, 0.56]
    t_st = []
    for i, x in enumerate(t_xs):
        u = i / (len(t_xs) - 1)
        w = 0.09 + 0.12 * math.sin(math.pi * u) ** 0.75
        zb = 0.78 + 0.06 * u
        zt = 0.90 + 0.16 * math.sin(math.pi * u) ** 0.7
        t_st.append((x, specchia([(0, zb), (w, (zb + zt) * 0.45), (w * 0.75, zt - 0.02), (0, zt + 0.03)])))
    loft("vernice", t_st)
    # Sella sagomata e codino sportivo affusolato
    loft("plastica", [
        (-0.74, specchia([(0, 0.84), (0.12, 0.86), (0.10, 0.95), (0, 0.97)])),
        (-0.44, specchia([(0, 0.82), (0.14, 0.84), (0.11, 0.90), (0, 0.92)])),
        (-0.14, specchia([(0, 0.83), (0.13, 0.85), (0.11, 0.92), (0, 0.94)])),
    ])
    loft("vernice", [
        (-1.02, specchia([(0, 0.86), (0.06, 0.88), (0.05, 0.94), (0, 0.95)])),
        (-0.70, specchia([(0, 0.82), (0.13, 0.85), (0.11, 0.96), (0, 0.98)])),
    ])
    # Motore, telaio a traliccio, forcellone, forcelle, parafango, faro tondo, scarico
    kit.box("ferro", -0.26, 0.34, 0.36, 0.78, -0.15, 0.15)
    kit.disc("cromo", 0.06, 0.54, 0.15, -0.19, 0.19, seg=12)
    kit.tube("ferro", (-0.22, 0.52, 0), (xr, r, 0), 0.042, seg=8)
    for d in (0.09, -0.09):
        kit.tube("cromo", (xf, r, d), (0.50, 1.06, d), 0.026, seg=8)
    kit.arch_band("vernice", xf, r, r + 0.06, r + 0.06, 0.035, -0.09, 0.09, n=10, t0=math.radians(30), t1=math.radians(150))
    kit.tube("plastica", (0.50, 1.09, -0.37), (0.50, 1.09, 0.37), 0.022, seg=8)
    kit.tube("cromo", (0.55, 0.98, 0.0), (0.67, 0.98, 0.0), 0.095, seg=14)
    kit.tube("fanale", (0.59, 0.98, 0.0), (0.685, 0.98, 0.0), 0.080, seg=14)
    kit.box("fanale_rosso", -1.04, -1.00, 0.87, 0.93, -0.05, 0.05)
    kit.tube("cromo", (0.15, 0.42, 0.17), (-0.30, 0.36, 0.18), 0.032, seg=8)
    kit.tube("cromo", (-0.30, 0.36, 0.18), (-0.98, 0.56, 0.19), 0.045, 0.055, seg=10)
    build("carrozzeria")
    return ruote(2.02, 0.42, r, xf, xr, tw=0.085, pairs=[(xf, 0.044), (xf, -0.044), (xr, 0.044), (xr, -0.044)], razze=5)


def trattore():                      # Lamborghina Trattore R1: cofano arrotondato, parafanghi curvi e ruotone posteriori
    rf, rr = 0.42, 0.72
    xf, xr = 1.12, -0.50
    # Cofano arrotondato
    c_xs = [-0.22, 0.30, 1.25, 1.58, 1.70]
    c_st = []
    for i, x in enumerate(c_xs):
        uf = max(0.0, (x - 1.35) / 0.35)
        h = 0.39 * (1.0 - 0.18 * uf ** 2)
        zb = 0.56 + 0.06 * uf
        zt = 1.34 - 0.14 * uf ** 1.5
        c_st.append((x, specchia([(0, zb), (h - 0.05, zb), (h, (zb + zt) * 0.5),
                                  (h - 0.06, zt - 0.06), (0, zt + 0.05)])))
    loft("vernice", c_st)
    kit.box("plastica", 1.67, 1.71, 0.72, 1.16, -0.26, 0.26)
    for s in (1, -1):
        kit.tube("cromo", (1.42, 1.02, s * 0.44), (1.54, 1.02, s * 0.44), 0.075, seg=12)
        kit.tube("fanale", (1.45, 1.02, s * 0.44), (1.55, 1.02, s * 0.44), 0.062, seg=12)
    kit.box("plastica", -0.78, -0.22, 0.52, 0.90, -0.48, 0.48)
    kit.box("plastica", -0.76, -0.42, 0.90, 1.32, -0.28, 0.28)
    for s in (1, -1):
        d0, d1 = sorted((s * 0.62, s * 1.10))
        kit.arch_band("vernice", xr, rr, rr + 0.14, rr + 0.14, 0.065, d0, d1, n=14, t0=math.radians(10), t1=math.radians(170))
        kit.tube("ferro", (-0.86, 0.90, s * 0.55), (-0.86, 2.38, s * 0.55), 0.042, seg=8)
    kit.tube("ferro", (-0.86, 2.38, -0.55), (-0.86, 2.38, 0.55), 0.042, seg=8)
    kit.tube("ferro", (1.20, 1.25, 0.22), (1.20, 1.98, 0.22), 0.048, seg=8)
    kit.tube("plastica", (-0.12, 1.18, 0), (0.06, 1.56, 0), 0.030, seg=8)
    kit.disc("plastica", 0.06, 1.56, 0.18, -0.02, 0.02, seg=14)
    build("carrozzeria")
    pairs = [(xf, 0.62), (xf, -0.62), (xr, 0.85), (xr, -0.85)]
    out = []
    for i, (x, d) in enumerate(pairs):
        r, tw = (rf, 0.22) if i < 2 else (rr, 0.38)
        ruota_3d(x, r, r, d, tw, mat_cerchio="vernice", razze=6)
        out.append(build("Ruota%d" % i, split_angle_deg=55.0))
    return out


VEICOLI = {
    "auto": berlina, "furgone": ducatone, "camion": camion_682, "bus": bus, "ape": ape, "moto": moto,
    "trattore": trattore,
    "410": pandora, "436": duo, "547": primula, "546": duo, "404": bassa_marea, "479": bassa_marea,
    "516": alfa, "405": alfa, "551": alfa, "466": duo, "580": cinqueporte, "421": cinqueporte, "409": limousine,
    "420": taxi, "422": pickup, "543": pickup, "400": campagnolo, "418": ducatone, "482": scudetto,
    "440": ducatone, "498": ducatone, "499": scudetto, "416": ambulanza, "478": camion_615, "455": camion_682,
    "431": bus, "437": bus, "600": ape, "462": vespetta, "448": lambda: vespetta(cassetta=True), "531": trattore,
}


# ---- costruzione ed esportazione ----------------------------------------------------------------
def costruisci(fn):
    kit.start()
    fn()
    objs = list(kit.collection().objects)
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
    print(f"[veicolo] {name}: {tris} triangoli")


def anteprima(names, path, primo_piano=False):
    """Render di anteprima: tutti in fila o primi piani ravvicinati delle auto principali."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette = [
        (0.62, 0.10, 0.09, 1),   # rosso Alfa
        (0.12, 0.25, 0.48, 1),   # blu Salento
        (0.82, 0.80, 0.75, 1),   # avorio
        (0.18, 0.42, 0.26, 1),   # verde bottiglia
        (0.76, 0.56, 0.14, 1),   # giallo ocra
        (0.24, 0.25, 0.28, 1),   # antracite
        (0.68, 0.24, 0.12, 1),   # terracotta
        (0.26, 0.46, 0.62, 1),   # azzurro
    ]
    rows = [names] if len(names) <= 5 else [names[: (len(names) + 1) // 2], names[(len(names) + 1) // 2:]]
    width = 0.0
    color_i = 0
    for row_i, row in enumerate(rows):
        x = 0.0
        for n in row:
            objs = costruisci(VEICOLI[n])
            pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
            length = max(p.y for p in pts) - min(p.y for p in pts)
            x += length * 0.45 + 0.9
            pivot = bpy.data.objects.new(n, None)
            kit.collection().objects.link(pivot)
            col = palette[color_i % len(palette)]
            color_i += 1
            for o in objs:
                o.parent = pivot
                o.name = n + "_" + o.name
                for m in o.data.materials:
                    if m.name.startswith("vernice"):
                        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col
                    m.name = n + "|" + m.name
            pivot.rotation_euler = (0, 0, math.radians(-38))
            pivot.location = (x, -row_i * (6.2 if primo_piano else 8.8), 0)
            x += length * 0.45 + 0.9
            kit.collection().name = "fatto_" + n
        width = max(width, x)

    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=600, location=(width / 2, 0, 0))
    ground = bpy.context.object
    gm = bpy.data.materials.new("terra")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.35, 0.33, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    ground.data.materials.append(gm)

    sun = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sun.data.energy = 4.2
    sun.data.color = (1.0, 0.96, 0.88)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(-32))
    scene.collection.objects.link(sun)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width * (1.05 if primo_piano else 1.08)
    cy = -(len(rows) - 1) * (3.1 if primo_piano else 4.4)
    elev = math.radians(24 if primo_piano else 32)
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
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = (1800, 900) if primo_piano else (2400, 960)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args[:1] == ["anteprima"]:
        names = args[1:] or ["410", "436", "auto", "516", "580", "404", "420", "422", "400", "418", "416", "478", "455",
                             "bus", "600", "462", "moto", "531"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_anteprima.png")
        anteprima(names, out)
    elif args[:1] == ["primopiano"]:
        names = args[1:] or ["410", "436", "516", "580", "404", "420", "600", "462", "moto", "418"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_primi_piani.png")
        anteprima(names, out, primo_piano=True)
    else:
        for name in args or VEICOLI:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = costruisci(VEICOLI[name])
            esporta(name, objs)
