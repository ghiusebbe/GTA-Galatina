"""
Edicole votive delle case storiche (riferimenti: foto di edicole pugliesi e italiane su Wikimedia Commons).
Quattro tipi, ognuno con quattro santi (quadri da Tools/genera_texture_citta.py, pannelli_edicole):
  teca    - teca in legno modanato ad arco, tettuccio a due falde di coppi, lanterne in ferro battuto,
            mensola di marmo su due beccatelli con vasetti di fiori e lumini, toppa di calce attorno
  aperta  - la stessa con l'anta a vetri aperta e senza lanterne
  nicchia - cornice d'intonaco dipinta (rossa, azzurra, bianca) con davanzale di marmo e lumini
  barocca - pietra leccese: lesene con base e capitello, timpano curvo spezzato con la croce,
            mensola a conchiglia scanalata, immagine in maiolica bianca e blu

    blender -b --python Tools/modelli/edicole.py
Esporta Resources/Salento/Props/edicola_<tipo>_<santo>.json (il gioco le posa in OsmTownBuilder) e
l'anteprima Docs/Salento/modelli/edicole.png. Origine: centro in basso del vano, sul muro; +y = fuori dal muro.
Le parti a tinta unita usano una tavolozza (Textures/edicole/tinte.png): un solo materiale per tutte.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (_mesh_da_bmesh, cilindro, esporta_prop, materiale, nuova_scena, piramide,  # noqa: E402
                     render_anteprima, sfera, srgb, tubo, uv_cubo)

QUI = os.path.dirname(os.path.abspath(__file__))
TEXTURE = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures")
SANTI = ("madonna", "paolo", "antonio", "cuore")

# ---- tavolozza: ogni tinta è una cella 32x32 di una texture 256x96 (celle larghe: le mipmap non mischiano le tinte) -------------------------------------------
TINTE = {
    "noce": (96, 60, 34), "verde": (44, 84, 64), "oro": (196, 156, 68), "ferro": (40, 40, 44),
    "marmo": (226, 223, 214), "marmo_ombra": (196, 192, 184), "coppo": (172, 94, 60), "coppo2": (150, 80, 52),
    "fondo": (38, 58, 108), "lumino": (176, 30, 26), "rosso": (200, 36, 44), "bianco": (240, 238, 230),
    "giallo": (236, 196, 52), "rosa": (222, 110, 150), "foglia": (58, 104, 46), "bordo_rosso": (170, 44, 38),
    "bordo_azzurro": (96, 140, 180), "bordo_bianco": (236, 234, 226), "intonaco": (232, 228, 218),
    "ceramica": (238, 236, 228),
}
NOMI = list(TINTE)


def tinta(nome):
    m = materiale("tinta_" + nome, srgb(*TINTE[nome]))
    m["cella"] = NOMI.index(nome)
    return m


def salva_tavolozza():
    px = np.ones((96, 256, 4), np.float32)          # righe dal basso, come le v delle UV
    for k, nome in enumerate(NOMI):
        cx, cy = k % 8, k // 8
        px[cy * 32:(cy + 1) * 32, cx * 32:(cx + 1) * 32, :3] = (np.array(TINTE[nome], np.float32) / 255.0)
    img = bpy.data.images.new("tinte", 256, 96, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels[:] = px.ravel()
    os.makedirs(os.path.join(TEXTURE, "edicole"), exist_ok=True)
    img.filepath_raw = os.path.join(TEXTURE, "edicole", "tinte.png")
    img.file_format = "PNG"
    img.save()


def in_tavolozza(o, tav):
    """Le parti a tinta unita prendono la loro cella della tavolozza (tutte con un materiale solo)."""
    m = o.data.materials[0]
    if "cella" not in m:
        return
    k = m["cella"]
    u, v = ((k % 8) + 0.5) / 8.0, ((k // 8) + 0.5) / 3.0
    if not o.data.uv_layers:
        o.data.uv_layers.new()
    for l in o.data.uv_layers.active.data:
        l.uv = (u, v)
    o.data.materials[0] = tav


def con_texture(nome, tex, colore=(1, 1, 1)):
    m = materiale(nome, colore)
    m["tex"] = tex
    file = os.path.join(TEXTURE, tex + ".png")
    if os.path.exists(file):                         # anche nell'anteprima di Blender
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = bpy.data.images.load(file)
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# ---- attrezzi ----------------------------------------------------------------------------------------------

def percorso_arco(w, hr, r, n=14):
    """Vano ad arco: (x, z, ox, oz) con ox, oz = verso fuori nel piano del muro. Dal basso a sinistra al basso a destra."""
    p = [(-w / 2, 0, -1, 0), (-w / 2, hr, -1, 0)]
    for k in range(1, n):
        a = math.pi - math.pi * k / n
        p.append((r * math.cos(a), hr + r * math.sin(a), math.cos(a), math.sin(a)))
    p += [(w / 2, hr, 1, 0), (w / 2, 0, 1, 0)]
    return p


def percorso_arco_parziale(cx, cz, r, a0, a1, n=6):
    return [(cx + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a))
            for a in (a0 + (a1 - a0) * k / n for k in range(n + 1))]


def percorso_rettangolo(w, h, z0=0.0):
    """Rettangolo chiuso con gli angoli a 45° (ox, oz non unitari: l'offset resta giusto sulla diagonale)."""
    x, z1 = w / 2, z0 + h
    return [(-x, z0, -1, -1), (-x, z1, -1, 1), (x, z1, 1, 1), (x, z0, 1, -1)]


def sagoma(nome, percorso, profilo, mat, chiuso=False, y0=0.0):
    """Cornice modanata: il profilo (a = verso fuori nel piano del muro, d = fuori dal muro) scorre lungo il percorso."""
    bm = bmesh.new()
    anelli = [[bm.verts.new((x + ox * a, y0 + d, z + oz * a)) for a, d in profilo] for x, z, ox, oz in percorso]
    n = len(anelli)
    for i in range(n if chiuso else n - 1):
        r0, r1 = anelli[i], anelli[(i + 1) % n]
        for j in range(len(profilo) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    if not chiuso:
        for r in (anelli[0], anelli[-1]):
            try:
                bm.faces.new(r)
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def tornio(nome, profilo, centro, mat, lati=10):
    """Pezzo tornito: profilo [(raggio, z)] attorno all'asse verticale."""
    bm = bmesh.new()
    cx, cy, cz = centro
    anelli = [[bm.verts.new((cx + r * math.cos(2 * math.pi * k / lati), cy + r * math.sin(2 * math.pi * k / lati), cz + z))
               for k in range(lati)] for r, z in profilo]
    for i in range(len(anelli) - 1):
        for k in range(lati):
            bm.faces.new((anelli[i][k], anelli[i][(k + 1) % lati], anelli[i + 1][(k + 1) % lati], anelli[i + 1][k]))
    for a in (anelli[0], anelli[-1]):
        try:
            bm.faces.new(a)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def lastra(nome, x0, x1, y0, y1, z0, z1, mat, smusso=0.006):
    """Scatola con gli spigoli smussati (mensole, davanzali, basi)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    if smusso:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=smusso, segments=1, affect="EDGES")
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def estrudi_x(nome, profilo_yz, x0, x1, mat):
    """Profilo di fianco (y, z) tirato lungo x: beccatelli, timpani."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in profilo_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in profilo_yz]
    n = len(profilo_yz)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def quadro(nome, x0, x1, z0, z1, y, tex, arco_r=None, n=12):
    """Pannello col quadro, UV da 0 a 1; arco_r: la parte alta segue l'arco del vano."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    if arco_r:
        hr = z1 - arco_r
        pts = [(x0, z0), (x1, z0), (x1, hr)] + [((x0 + x1) / 2 + arco_r * math.cos(math.pi * k / n), hr + arco_r * math.sin(math.pi * k / n))
                                                 for k in range(1, n)] + [(x0, hr)]
    else:
        pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, z in pts])
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x - x0) / (x1 - x0), (l.vert.co.z - z0) / (z1 - z0))
    bm.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    return _mesh_da_bmesh(nome, bm, tex)


def tettuccio(nome, larg, prof, z0, alto, mat_coppi, mat_sotto):
    """Tettuccio a due falde con la cresta perpendicolare al muro: timpano d'intonaco e file di coppi."""
    # timpano pieno (cuneo) sotto le tegole
    bm = bmesh.new()
    tri = [(-larg / 2, z0), (larg / 2, z0), (0, z0 + alto)]
    a = [bm.verts.new((x, 0.0, z)) for x, z in tri]
    b = [bm.verts.new((x, prof, z)) for x, z in tri]
    for i in range(3):
        bm.faces.new((a[i], a[(i + 1) % 3], b[(i + 1) % 3], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sotto = _mesh_da_bmesh(nome + "_timpano", bm, mat_sotto)
    sotto["spigoli"] = 1
    # coppi: file lungo la falda, colonne lungo la profondità, sporgono un po' oltre il timpano
    bm = bmesh.new()
    r = 0.028
    falda = math.hypot(larg / 2 + 0.04, alto + 0.02)
    for lato in (-1, 1):
        d = (lato * (larg / 2 + 0.04), -(alto + 0.02))
        dl = math.hypot(*d)
        dn = (d[0] / dl, d[1] / dl)
        n_file = max(2, round(falda / 0.13))
        for c in range(max(3, round((prof + 0.04) / (2 * r * 0.95)))):
            y = 0.02 + c * 2 * r * 0.95
            for f in range(n_file):
                t = f * falda / n_file
                base = (dn[0] * t, y, z0 + alto + 0.025 + dn[1] * t)
                _coppo_shell(bm, base, falda / n_file + 0.02, r, dn)
    bm.normal_update()
    o = _mesh_da_bmesh(nome + "_coppi", bm, mat_coppi)
    o["spigoli"] = 1
    # colmo: fila di coppi lungo la cresta
    tubo(nome + "_colmo", [(0, -0.005, z0 + alto + 0.05), (0, prof + 0.05, z0 + alto + 0.05)], [0.026, 0.026], mat_coppi, lati=6)
    return sotto


def _coppo_shell(bm, base, lungo, r, dn):
    d = Vector((dn[0], 0, dn[1]))
    su = Vector((-d.z, 0, d.x))
    if su.z < 0:
        su = -su
    larg = Vector((0, 1, 0))
    anelli = [[bm.verts.new(Vector(base) + d * t + larg * (r * math.cos(math.pi * k / 6)) + su * (r * 0.75 * math.sin(math.pi * k / 6)))
               for k in range(7)] for t in (0.0, lungo)]
    for k in range(6):
        bm.faces.new((anelli[0][k], anelli[1][k], anelli[1][k + 1], anelli[0][k + 1]))
    # bordo di sotto chiuso: da sotto la gronda non si vede il vuoto
    bm.faces.new([anelli[1][k] for k in range(7)])


def lanterna(nome, x, z, verso, mat_ferro, mat_vetro):
    """Lanterna in ferro battuto su braccio a ricciolo, appesa a 16 cm dal muro."""
    y1 = 0.17
    braccio = [(x, 0.0, z), (x, 0.06, z + 0.01), (x, 0.12, z + 0.015), (x, y1, z + 0.005), (x, y1 + 0.02, z - 0.01)]
    tubo(nome + "_braccio", braccio, [0.008] * len(braccio), mat_ferro, lati=5)
    ricciolo = [(x, 0.0 + 0.004, z - 0.10)] + [(x, 0.05 + 0.035 * math.cos(a), z - 0.05 + 0.035 * math.sin(a))
                                                for a in np.linspace(math.pi, 2.4 * math.pi, 9)]
    tubo(nome + "_ricciolo", ricciolo, [0.006] * len(ricciolo), mat_ferro, lati=4)
    lastra(nome + "_piastra", x - 0.025, x + 0.025, 0.0, 0.008, z - 0.12, z + 0.03, mat_ferro, smusso=0.002)
    zl = z - 0.03
    tubo(nome + "_gancio", [(x, y1, z - 0.005), (x, y1, zl)], [0.004, 0.004], mat_ferro, lati=4)
    piramide(nome + "_cappello", (x, y1, zl - 0.035), 0.055, 0.035, mat_ferro, lati=6)
    sfera(nome + "_pomo", (x, y1, zl + 0.004), 0.009, mat_ferro, anelli=4, segmenti=6)
    cilindro(nome + "_vetro", (x, y1, zl - 0.115), 0.032, 0.08, mat_vetro, lati=6, raggio_alto=0.045)
    for k in range(6):
        a = 2 * math.pi * k / 6
        tubo(nome + f"_montante{k}", [(x + 0.032 * math.cos(a), y1 + 0.032 * math.sin(a), zl - 0.115),
                                       (x + 0.046 * math.cos(a), y1 + 0.046 * math.sin(a), zl - 0.035)], [0.0025, 0.0025], mat_ferro, lati=3)
    cilindro(nome + "_fondo", (x, y1, zl - 0.13), 0.022, 0.016, mat_ferro, lati=6, raggio_alto=0.033)


def vasetto(nome, x, y, z, rng, colori):
    """Vasetto di ceramica tornito con un mazzo di fiori finti."""
    tornio(nome, [(0.0, 0.0), (0.017, 0.0), (0.021, 0.012), (0.015, 0.042), (0.019, 0.058), (0.024, 0.064), (0.0, 0.064)],
           (x, y, z), tinta("bianco"), lati=8)
    for k in range(6):
        a = rng.uniform(0, 2 * math.pi)
        dx, dy = 0.03 * math.cos(a) * rng.uniform(0.4, 1), 0.02 * math.sin(a) * rng.uniform(0.4, 1)
        alto = rng.uniform(0.08, 0.13)
        tubo(nome + f"_stelo{k}", [(x, y, z + 0.06), (x + dx * 0.6, y + dy * 0.6, z + alto * 0.7), (x + dx, y + dy, z + alto)],
             [0.0022, 0.0022, 0.0022], tinta("foglia"), lati=3)
        sfera(nome + f"_fiore{k}", (x + dx, y + dy, z + alto + 0.008), rng.uniform(0.011, 0.016), tinta(colori[k % len(colori)]),
              anelli=4, segmenti=6, schiaccia=0.7)
        if k % 2 == 0:
            sfera(nome + f"_foglia{k}", (x + dx * 0.7, y + dy * 0.7, z + alto * 0.6), 0.013, tinta("foglia"),
                  anelli=3, segmenti=5, schiaccia=0.35)


def lumino(nome, x, y, z):
    tornio(nome, [(0.0, 0.0), (0.017, 0.0), (0.02, 0.045), (0.0, 0.045)], (x, y, z), tinta("lumino"), lati=8)
    sfera(nome + "_fiamma", (x, y, z + 0.056), 0.006, materiale("lanterna_fiamma", srgb(255, 210, 120)), anelli=3, segmenti=5, schiaccia=1.8)


def mensola(nome, larg, prof, z, mat, mat_ombra, beccatelli=True):
    """Mensola di marmo con il bordo smussato su due beccatelli a gola."""
    lastra(nome, -larg / 2, larg / 2, 0.0, prof, z - 0.035, z, mat, smusso=0.008)
    if beccatelli:
        prof_b = [(0.0, 0.0), (0.0, -0.13), (0.03, -0.12), (0.05, -0.09), (0.075, -0.05), (0.10, -0.02), (prof - 0.03, -0.005), (prof - 0.03, 0.0)]
        for sx in (-1, 1):
            estrudi_x(nome + f"_beccatello{sx}", [(y, z - 0.035 + zz) for y, zz in prof_b],
                      sx * larg * 0.32 - 0.025, sx * larg * 0.32 + 0.025, mat_ombra)


def toppa(nome, larg, alto, z0, rng, mat):
    """Toppa di calce rifatta attorno all'edicola: lastra spessa 1.5 cm con l'orlo storto e smussato."""
    n = 56
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        cx, cz = math.cos(a), math.sin(a)
        # rettangolo arrotondato (superellisse) col bordo mangiato
        r = (abs(cx) ** 6 + abs(cz) ** 6) ** (-1 / 6)
        r *= 1 + 0.05 * math.sin(3 * a + rng.uniform(0, 6)) + rng.uniform(-0.035, 0.035)
        pts.append((cx * r * larg / 2, z0 + alto / 2 + cz * r * alto / 2))
    bm = bmesh.new()
    dietro = [bm.verts.new((x, 0.0, z)) for x, z in pts]
    mezzo = [bm.verts.new((x * 0.985, 0.012, (z - z0 - alto / 2) * 0.985 + z0 + alto / 2)) for x, z in pts]
    davanti = [bm.verts.new((x * 0.965, 0.016, (z - z0 - alto / 2) * 0.965 + z0 + alto / 2)) for x, z in pts]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((dietro[i], dietro[j], mezzo[j], mezzo[i]))
        bm.faces.new((mezzo[i], mezzo[j], davanti[j], davanti[i]))
    bm.faces.new(davanti)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    uv_cubo(o, 1.5)
    return o


# ---- i quattro tipi ----------------------------------------------------------------------------------------

def teca(santo, aperta, legno_nome, lanterne, rng):
    w, hr = 0.44, 0.50
    r = w / 2
    legno, oro = tinta(legno_nome), tinta("oro")
    toppa("toppa", 1.10 if lanterne else 0.86, 1.30, -0.22, rng, con_texture("calce_edicola", "intonaco_calce"))
    y0 = 0.016
    # fondo dipinto e santino stampato nella cornice dorata
    quadro("fondo", -w / 2, w / 2, 0.0, hr + r, y0 + 0.002, tinta("fondo"), arco_r=r)
    pw, ph = 0.27, 0.37
    quadro("santino", -pw / 2, pw / 2, 0.10, 0.10 + ph, y0 + 0.016, con_texture(f"stampa_{santo}", f"edicole/{santo}_stampa"))
    sagoma("cornice_santino", percorso_rettangolo(pw, ph, 0.10),
           [(0, 0.0), (0, 0.016), (0.008, 0.022), (0.018, 0.018), (0.022, 0.0)], oro, chiuso=True, y0=y0)
    # cassa modanata ad arco: sguincio interno, gola, toro, listello
    sagoma("cassa", percorso_arco(w, hr, r),
           [(0, 0.0), (0, 0.11), (0.008, 0.122), (0.02, 0.128), (0.034, 0.125), (0.044, 0.112), (0.052, 0.10),
            (0.062, 0.096), (0.066, 0.0)], legno, y0=y0)
    lastra("cassa_fondo", -w / 2 - 0.066, w / 2 + 0.066, 0.0, y0 + 0.128, -0.02, 0.004, legno, smusso=0.004)
    # anta a vetri: telaio sottile ad arco col traverso; aperta = ruotata di 105° sul cardine di destra
    anta = [sagoma("anta", percorso_arco(w - 0.02, hr, r - 0.01), [(-0.012, 0.0), (-0.012, 0.018), (0.004, 0.018), (0.004, 0.0)],
                   legno, y0=y0 + 0.118)]
    anta.append(lastra("anta_traverso", -w / 2 + 0.01, w / 2 - 0.01, y0 + 0.118, y0 + 0.134, hr - 0.01, hr + 0.004, legno, smusso=0.002))
    anta.append(lastra("anta_croce", -0.006, 0.006, y0 + 0.118, y0 + 0.134, 0.004, hr, legno, smusso=0.002))
    if aperta:
        cardine = Vector((w / 2, y0 + 0.13, 0))
        m = Matrix.Translation(cardine) @ Matrix.Rotation(math.radians(-105), 4, "Z") @ Matrix.Translation(-cardine)
        for o in anta:
            o.data.transform(m)
    # mensola, fiori e lumini
    mensola("mensola", w + 0.30, 0.20, -0.02, tinta("marmo"), tinta("marmo_ombra"))
    colori = [("rosso", "bianco", "giallo"), ("rosa", "bianco"), ("giallo", "rosso"), ("bianco", "rosa", "rosso")]
    for k, sx in enumerate((-1, 1)):
        vasetto(f"vaso{sx}", sx * (w / 2 + 0.085), 0.10, -0.02, rng, colori[(k + SANTI.index(santo)) % 4])
    for k in range(3):
        lumino(f"lumino{k}", -0.06 + 0.06 * k, 0.15, -0.02)
    # tettuccio di coppi e lanterne
    tettuccio("tetto", w + 0.24, 0.20, hr + r + 0.035, 0.13, tinta("coppo"), tinta("intonaco"))
    lastra("tetto_cornice", -w / 2 - 0.13, w / 2 + 0.13, 0.0, 0.22, hr + r + 0.018, hr + r + 0.04, tinta("intonaco"), smusso=0.006)
    if lanterne:
        vetro = materiale("lanterna_vetro", srgb(250, 236, 196))
        for sx in (-1, 1):
            lanterna(f"lanterna{sx}", sx * (w / 2 + 0.20), hr + 0.10, sx, tinta("ferro"), vetro)


def nicchia(santo, bordo):
    w, hr = 0.38, 0.40
    r = w / 2
    pietra = tinta(bordo)
    quadro("fondo", -w / 2, w / 2, 0.0, hr + r, 0.004, con_texture(f"stampa_{santo}", f"edicole/{santo}_stampa"), arco_r=r)
    sagoma("cornice", percorso_arco(w, hr, r),
           [(0, 0.0), (0, 0.05), (0.01, 0.062), (0.026, 0.068), (0.044, 0.064), (0.056, 0.05), (0.064, 0.03), (0.07, 0.0)], pietra)
    lastra("davanzale", -w / 2 - 0.09, w / 2 + 0.09, 0.0, 0.13, -0.035, 0.0, tinta("marmo"), smusso=0.007)
    estrudi_x("davanzale_gola", [(0.0, -0.035), (0.0, -0.075), (0.04, -0.06), (0.09, -0.035)], -w / 2 - 0.06, w / 2 + 0.06, tinta("marmo_ombra"))
    for k in range(2):
        lumino(f"lumino{k}", -0.05 + 0.1 * k, 0.07, 0.0)


def barocca(santo):
    w, hr = 0.34, 0.36
    r = w / 2
    pietra = con_texture("pietra_edicola", "pietra_leccese")
    parti = []
    parti.append(quadro("maiolica", -w / 2, w / 2, 0.0, hr + r, 0.012, con_texture(f"maiolica_{santo}", f"edicole/{santo}_maiolica"), arco_r=r))
    parti.append(sagoma("cornice", percorso_arco(w, hr, r),
                        [(0, 0.0), (0, 0.04), (0.01, 0.05), (0.012, 0.065), (0.026, 0.074), (0.042, 0.072), (0.052, 0.064),
                         (0.056, 0.05), (0.068, 0.046), (0.072, 0.0)], pietra))
    # lesene con base e capitello
    xl = w / 2 + 0.11
    for sx in (-1, 1):
        x = sx * xl
        parti.append(lastra(f"lesena{sx}", x - 0.026, x + 0.026, 0.0, 0.045, 0.03, hr + 0.02, pietra, smusso=0.004))
        parti.append(lastra(f"base{sx}", x - 0.036, x + 0.036, 0.0, 0.06, -0.01, 0.03, pietra, smusso=0.006))
        parti.append(lastra(f"capitello{sx}", x - 0.034, x + 0.034, 0.0, 0.058, hr + 0.02, hr + 0.045, pietra, smusso=0.005))
        parti.append(lastra(f"abaco{sx}", x - 0.042, x + 0.042, 0.0, 0.068, hr + 0.045, hr + 0.062, pietra, smusso=0.004))
    # trabeazione sopra le lesene e timpano curvo spezzato con la croce
    parti.append(lastra("trabeazione", -xl - 0.045, xl + 0.045, 0.0, 0.075, hr + 0.062, hr + 0.09, pietra, smusso=0.006))
    rt = xl + 0.02
    for a0, a1 in ((math.radians(178), math.radians(118)), (math.radians(62), math.radians(2))):
        parti.append(sagoma(f"timpano{a0:.1f}", percorso_arco_parziale(0, hr + 0.09, rt * 0.62, a0, a1),
                            [(-0.03, 0.0), (-0.03, 0.05), (-0.015, 0.068), (0.012, 0.07), (0.02, 0.05), (0.02, 0.0)], pietra))
    zc = hr + 0.09 + rt * 0.62 * 0.6
    parti.append(lastra("piedistallo_croce", -0.03, 0.03, 0.0, 0.05, hr + 0.09, zc + 0.03, pietra, smusso=0.004))
    parti.append(lastra("croce_v", -0.009, 0.009, 0.01, 0.035, zc + 0.03, zc + 0.15, pietra, smusso=0.002))
    parti.append(lastra("croce_o", -0.04, 0.04, 0.01, 0.035, zc + 0.095, zc + 0.113, pietra, smusso=0.002))
    # mensola a conchiglia scanalata: mezzo cono rovesciato, costoloni alternati
    bm = bmesh.new()
    zt, R, D = -0.01, xl + 0.02, 0.15
    apice = bm.verts.new((0, D, zt))
    giro = []
    for k in range(25):
        a = math.pi + math.pi * k / 24
        rr = R * (1.0 if k % 2 == 0 else 0.9)
        giro.append(bm.verts.new((rr * math.cos(a), 0.0 if k % 2 == 0 else 0.012, zt + rr * math.sin(a) * 0.7)))
    mezzo = []
    for k in range(25):
        a = math.pi + math.pi * k / 24
        rr = R * 0.55 * (1.0 if k % 2 == 0 else 0.93)
        mezzo.append(bm.verts.new((rr * math.cos(a), D * 0.55 + (0.0 if k % 2 == 0 else -0.01), zt + rr * math.sin(a) * 0.7)))
    for k in range(24):
        bm.faces.new((giro[k], giro[k + 1], mezzo[k + 1], mezzo[k]))
        bm.faces.new((mezzo[k], mezzo[k + 1], apice))
    bm.faces.new([apice] + list(reversed(giro[:1])) + [giro[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    conchiglia = _mesh_da_bmesh("conchiglia", bm, pietra)
    conchiglia["spigoli"] = 1
    parti.append(conchiglia)
    parti.append(lastra("piano_conchiglia", -xl - 0.045, xl + 0.045, 0.0, 0.16, -0.012, 0.0, pietra, smusso=0.005))
    for o in parti:
        if o.data.materials[0] is pietra:
            uv_cubo(o, 0.8)
    lumino("lumino", 0.0, 0.11, 0.0)


# ---- costruzione ed esportazione ---------------------------------------------------------------------------

def costruisci(tipo, santo, i):
    rng = np.random.default_rng(100 + i)
    if tipo == "teca":
        teca(santo, False, "noce", True, rng)
    elif tipo == "aperta":
        teca(santo, True, "verde", False, rng)
    elif tipo == "nicchia":
        nicchia(santo, ("bordo_rosso", "bordo_azzurro", "bordo_bianco", "bordo_rosso")[SANTI.index(santo)])
    else:
        barocca(santo)


def esporta_tutte():
    nuova_scena()
    salva_tavolozza()
    for i, santo in enumerate(SANTI):
        for tipo in ("teca", "aperta", "nicchia", "barocca"):
            nuova_scena()
            costruisci(tipo, santo, i)
            tav = con_texture("edicole_tinte", "edicole/tinte")
            for o in list(bpy.context.scene.objects):
                if o.type == "MESH":
                    in_tavolozza(o, tav)
            tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
            esporta_prop(f"edicola_{tipo}_{santo}")
            print(f"edicola_{tipo}_{santo}: {tri} triangoli")


def anteprima(nome, elenco, larga, distanza, altezza):
    nuova_scena()
    x = 0.0
    for tipo, santo, i in elenco:
        prima = set(bpy.context.scene.objects)
        costruisci(tipo, santo, i)
        for o in set(bpy.context.scene.objects) - prima:
            o.location.x += x
            o.location.z += 1.25
        x += 1.45
    from _comune import box
    box("muro", (x / 2 - 0.72, -0.1, 0), (x + 0.4, 0.2, 3.4), con_texture("muro_tufo", "intonaco_muratura"))
    for o in bpy.context.scene.objects:
        if o.name == "muro":
            uv_cubo(o, 1.6)
    render_anteprima(nome, distanza=distanza, altezza_camera=altezza, larga=larga)


if __name__ == "__main__":
    esporta_tutte()
    anteprima("edicole", [("teca", "madonna", 0), ("aperta", "antonio", 2), ("nicchia", "paolo", 1), ("barocca", "cuore", 3)],
              True, 6.4, 1.9)
    anteprima("edicola_teca_vicino", [("teca", "cuore", 3)], False, 2.2, 1.9)
