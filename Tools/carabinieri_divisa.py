# Disegna sulla divisa del carabiniere (Rocketbox Carabiniere_Male_03, dopo Tools/carabinieri_texture.py) le parti che
# girano intorno al corpo, partendo dalla posizione 3D di ogni pixel: così combaciano anche dove la texture è a pezzi.
#   - la bandoliera bianca, dalla spalla sinistra al fianco destro, davanti e dietro
#   - gli alamari: mostrine rosse con il ricamo d'argento sul colletto
# Riferimento: foto Wikimedia "Carabiniere a Bologna (April 2006).jpg".
# Uso: blender -b --python Tools/carabinieri_divisa.py -- <rocketbox>/Assets/Avatars/Professions/<Grado>_Male_03 <grado>
# Alamaro (it.wikipedia "Alamaro"): mostrina rossa, in alto una fascia di cordoncino d'argento, sotto la lastra d'argento
# divisa da un filetto rosso, in fondo la stelletta. Truppa: plastificato e largo; sottufficiali: ricamato e più stretto.
import bpy, sys, os
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
cart = a[0]
grado = a[1] if len(a) > 1 else "carabiniere"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(cart, "Export", os.path.basename(cart.rstrip("/\\")) + ".fbx"))
o = next(x for x in bpy.data.objects if x.type == 'MESH')
me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
me.calc_loop_triangles()
P = np.array([o.matrix_world @ v.co for v in me.vertices])
print("altezza", P[:, 2].min(), P[:, 2].max(), "x", P[:, 0].min(), P[:, 0].max(), "y", P[:, 1].min(), P[:, 1].max())
h = P[:, 2].max()
P /= h / 1.8           # tutto in metri su un uomo di 1.80
uv = me.uv_layers.active.data

img = bpy.data.images.load(os.path.join(cart, "Textures", "m172_body_color.tga"))
W, H = img.size
px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)

BIANCO, ORLO = np.array([0.93, 0.93, 0.90]), np.array([0.70, 0.70, 0.68])
ROSSO = np.array([0.69, 0.08, 0.12])
ARGENTO = np.array([0.85, 0.86, 0.88])

def alamaro(grado):
    """L'alamaro disegnato in piedi, 40 x 70 (4 x 7 cm), colori 0-1."""
    sottuf = grado == "maresciallo"
    W, H = 40, 70
    im = np.zeros((H, W, 3)); im[:] = [0.62, 0.06, 0.10]                      # mostrina rossa
    m = 4 if not sottuf else 7                                               # i sottufficiali hanno la lastra più stretta
    yy, xx = np.mgrid[0:H, 0:W]
    lastra = (xx >= m) & (xx < W - m) & (yy >= 3) & (yy < H - 3)
    im[lastra] = [0.80, 0.81, 0.84]
    cordone = lastra & (yy < 18)                                              # in alto il cordoncino a righe
    im[cordone & ((xx + yy // 2) % 4 < 2)] = [0.55, 0.56, 0.60]
    im[lastra & (yy == 18)] = [0.45, 0.45, 0.48]
    filo = lastra & (yy > 20) & (yy < 50) & (np.abs(xx - (W - 1) / 2) < (2.5 if not sottuf else 1.5))
    im[filo] = [0.62, 0.06, 0.10]                                             # il filetto rosso in mezzo alla lastra
    im[lastra & (np.abs(np.abs(xx - (W - 1) / 2) - 5) < 0.6) & (yy > 20) & (yy < 50)] = [0.60, 0.61, 0.65]
    # la stelletta a cinque punte
    cx, cy, R = (W - 1) / 2, 58, 8.5
    ang = np.arctan2(yy - cy, xx - cx) + np.pi / 2
    r = np.hypot(xx - cx, yy - cy)
    k = np.cos(np.pi / 5) / np.cos((ang % (2 * np.pi / 5)) - np.pi / 5)       # contorno di un pentagono
    stella = r < R * (0.45 + 0.55 * np.abs(np.cos(ang * 2.5))) * k ** 0.2
    im[stella] = [0.95, 0.95, 0.97]
    im[stella & (xx > cx) & (yy > cy)] = [0.70, 0.71, 0.74]
    return im


AL = alamaro(grado)


def colore(Q, fronte=True):
    """Q: punti 3D (n,3) -> (n,3) colore o nan dove resta la texture."""
    out = np.full((len(Q), 3), np.nan)
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    # bandoliera: una fascia inclinata che taglia il busto, dalla spalla sinistra (x+) al fianco destro (x-)
    A, B = np.array([0.17, 1.47]), np.array([-0.15, 0.98])
    t = (B - A) / np.linalg.norm(B - A); n = np.array([-t[1], t[0]])
    d = (x - A[0]) * n[0] + (z - A[1]) * n[1]
    busto = (np.abs(x) < 0.21) & (z > 0.95) & (z < 1.44)   # sopra la spalla passa sotto la controspallina
    out[busto & (np.abs(d) < 0.026)] = ORLO
    out[busto & (np.abs(d) < 0.022)] = BIANCO
    # alamari: sul colletto davanti, a destra e a sinistra della cravatta; l'immagine in piedi, la stelletta in basso
    coll = (z > 1.42) & (z < 1.49) & (np.abs(x) > 0.03) & (np.abs(x) < 0.07) & (y < -0.02) & fronte   # solo il davanti del bavero
    if coll.any():
        u = ((np.abs(x[coll]) - 0.03) / 0.04 * (AL.shape[1] - 1)).astype(int)
        v = ((1.49 - z[coll]) / 0.07 * (AL.shape[0] - 1)).astype(int)
        out[coll] = AL[v, u]
    return out


corpo = {i for i, m in enumerate(me.materials) if m and "body" in m.name.lower()}   # testa e cinturone hanno altre texture
fatti = 0
for tri in me.loop_triangles:
    if tri.material_index not in corpo: continue
    cu = np.mean([uv[l].uv[0] for l in tri.loops]) * 2048; cv = (1 - np.mean([uv[l].uv[1] for l in tri.loops])) * 2048
    if (600 < cu < 735 or 1350 < cu < 1485) and 1010 < cv < 1068: continue   # controspalline: la bandoliera ci passa sotto
    vs = P[list(tri.vertices)]
    # solo i triangoli vicini a qualcosa da disegnare
    if not ((vs[:, 2] > 0.95) & (np.abs(vs[:, 0]) < 0.25)).any(): continue
    t = np.array([uv[l].uv[:] for l in tri.loops]) * [W, H]
    x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
    if x1 - x0 > 600 or y1 - y0 > 600: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = t
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-9: continue
    l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
    l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
    l3 = 1 - l1 - l2
    m = (l1 > -0.1) & (l2 > -0.1) & (l3 > -0.1)          # un po' oltre i bordi: niente fessure fra i triangoli
    if not m.any(): continue
    L = np.stack([l1[m], l2[m], l3[m]], 1)
    Q = L @ vs
    nrm = np.cross(vs[1] - vs[0], vs[2] - vs[0]); nrm /= np.linalg.norm(nrm) + 1e-12
    c = colore(Q, nrm[1] < -0.35)
    ok = ~np.isnan(c[:, 0])
    if not ok.any(): continue
    ix = (gx[m][ok] - 0.5).astype(int) % W; iy = (gy[m][ok] - 0.5).astype(int) % H
    # tiene le pieghe della stoffa: il colore nuovo moltiplicato per la luce della texture
    luce = px[iy, ix, :3].mean(1, keepdims=True)              # stessa regola per tutti i triangoli: niente scacchi
    luce = np.clip(0.95 + (luce - 0.07) * 0.8, 0.9, 1.04)
    px[iy, ix, :3] = c[ok] * luce
    fatti += ok.sum()

img.pixels[:] = px.ravel()
img.filepath_raw = os.path.join(cart, "Textures", "m172_body_color.tga"); img.file_format = 'TARGA'; img.save()
print("pixel ridipinti:", fatti)
