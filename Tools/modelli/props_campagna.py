"""
Oggetti ripetuti della campagna salentina (esportati come JSON leggero per il gioco):
  ulivo_1..4        ulivi secolari, tronco contorto diviso in più fusti, chioma argentata irregolare
  ulivo_secco_1..2  ulivi seccati dalla Xylella: rami spogli e grigi
  pajara_1          pajara (furnieddhu) circolare a gradoni con scaletta esterna
  pajara_2          pajara a pianta quadrata

    blender -b --python Tools/modelli/props_campagna.py
"""
import math
import os
import random
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import *  # noqa: E402,F401
from _comune import _mesh_da_bmesh  # noqa: E402


def tubo(nome, punti, raggi, mat, lati=6):
    """Tubo lungo una polilinea, con raggio variabile (tronchi e rami)."""
    bm = bmesh.new()
    anelli = []
    for i, p in enumerate(punti):
        p = Vector(p)
        d = (Vector(punti[min(i + 1, len(punti) - 1)]) - Vector(punti[max(i - 1, 0)])).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        anello = []
        for k in range(lati):
            ang = 2 * math.pi * k / lati
            anello.append(bm.verts.new(p + (a * math.cos(ang) + b * math.sin(ang)) * raggi[i]))
        anelli.append(anello)
    for i in range(len(anelli) - 1):
        for k in range(lati):
            bm.faces.new([anelli[i][k], anelli[i][(k + 1) % lati], anelli[i + 1][(k + 1) % lati], anelli[i + 1][k]])
    bm.faces.new(list(reversed(anelli[0])))
    bm.faces.new(anelli[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_da_bmesh(nome, bm, mat)


def ciuffo(nome, centro, raggio, mat, rng, schiaccia=0.65):
    """Ciuffo di foglie: icosfera deformata."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=raggio)
    for v in bm.verts:
        v.co *= 1 + rng.uniform(-0.22, 0.22)
        v.co.z *= schiaccia
    bmesh.ops.translate(bm, vec=centro, verts=bm.verts)
    return _mesh_da_bmesh(nome, bm, mat)


def ulivo(seed, secco=False):
    rng = random.Random(seed)
    nuova_scena()
    tronco = materiale("ulivo_tronco", srgb(96, 82, 64))
    foglie = materiale("ulivo_foglie", srgb(116, 132, 88))
    secchi = materiale("ulivo_secco", srgb(150, 140, 122))
    legno = secchi if secco else tronco
    n_fusti = rng.choice((2, 2, 3))
    cime = []
    for f in range(n_fusti):
        ang = 2 * math.pi * f / n_fusti + rng.uniform(-0.4, 0.4)
        lean = rng.uniform(0.45, 0.9)
        h = rng.uniform(2.0, 2.9)
        pts, raggi = [], []
        for k in range(5):
            t = k / 4
            torsione = math.sin(t * math.pi * 1.5 + seed) * 0.18
            x = math.cos(ang) * (0.15 + lean * t) + math.cos(ang + 1.6) * torsione
            y = math.sin(ang) * (0.15 + lean * t) + math.sin(ang + 1.6) * torsione
            pts.append((x, y, h * t))
            raggi.append((0.55 - 0.27 * t) * (1.45 if k == 0 else 1.0))
        tubo(f"fusto{f}", pts, raggi, legno)
        cime.append(Vector(pts[-1]))
        # due rami per fusto
        for r in range(2):
            a2 = ang + rng.uniform(-0.9, 0.9)
            l = rng.uniform(1.0, 1.8)
            fine = Vector(pts[-1]) + Vector((math.cos(a2) * l, math.sin(a2) * l, rng.uniform(0.5, 1.2)))
            tubo(f"ramo{f}{r}", [pts[-1], (Vector(pts[-1]) + fine) / 2 + Vector((0, 0, 0.2)), fine], [0.16, 0.1, 0.05], legno, lati=5)
            cime.append(fine)
    if secco:
        # rametti spogli in più, nessuna foglia (o quasi)
        for i, c in enumerate(cime):
            for r in range(2):
                a3 = rng.uniform(0, 2 * math.pi)
                fine = c + Vector((math.cos(a3) * 0.9, math.sin(a3) * 0.9, rng.uniform(0.3, 0.9)))
                tubo(f"rametto{i}{r}", [c, fine], [0.05, 0.02], legno, lati=4)
        if seed % 2 == 0:
            ciuffo("foglie_secche", cime[0] + Vector((0, 0, 0.4)), 0.6, materiale("foglie_secche", srgb(140, 120, 70)), rng)
    else:
        centro = sum(cime, Vector()) / len(cime)
        for i in range(6):
            off = Vector((rng.uniform(-2.0, 2.0), rng.uniform(-2.0, 2.0), rng.uniform(0.3, 1.2)))
            ciuffo(f"chioma{i}", centro + off, rng.uniform(1.3, 1.9), foglie, rng)
        for i, c in enumerate(cime):
            ciuffo(f"chioma_r{i}", c + Vector((0, 0, 0.35)), rng.uniform(0.8, 1.2), foglie, rng)
    return esporta_prop(f"ulivo_secco_{seed - 10}" if secco else f"ulivo_{seed}")


def pajara_tonda():
    nuova_scena()
    pietra = materiale("pietra_a_secco", srgb(178, 168, 148))
    scura = materiale("pietra_a_secco_scura", srgb(150, 140, 120))
    # gradoni: ogni anello di pietre è un tronco di cono leggermente diverso
    z = 0.0
    for i, (r0, r1, h) in enumerate(((4.4, 4.1, 1.4), (4.1, 3.8, 1.3), (3.3, 3.0, 1.1), (3.0, 2.6, 1.0), (2.1, 1.6, 0.9))):
        cilindro(f"anello{i}", (0, 0, z), r0, h, pietra if i % 2 == 0 else scura, lati=18, raggio_alto=r1)
        z += h
    cilindro("chiusura", (0, 0, z), 1.6, 0.5, pietra, lati=12, raggio_alto=0.9)
    # scaletta esterna a spirale (lastre di pietra sporgenti)
    for k in range(10):
        a = math.radians(-40 + k * 18)
        r = 4.15 if k < 5 else 3.5
        box(f"gradino{k}", (math.cos(a) * r, math.sin(a) * r, 0.35 + k * 0.42), (1.0, 0.6, 0.22), scura, rot_z=a + math.pi / 2)
    # porta d'ingresso con architrave (verso +Y)
    box("porta", (0, 4.3, 0), (0.9, 0.3, 1.6), OMBRA())
    box("architrave", (0, 4.25, 1.6), (1.5, 0.4, 0.3), scura)
    return esporta_prop("pajara_1")


def pajara_quadra():
    nuova_scena()
    pietra = materiale("pietra_a_secco", srgb(178, 168, 148))
    scura = materiale("pietra_a_secco_scura", srgb(150, 140, 120))
    z = 0.0
    for i, (lato, h) in enumerate(((7.0, 1.8), (5.8, 1.4), (4.4, 1.1))):
        box(f"gradone{i}", (0, 0, z), (lato, lato, h), pietra if i % 2 == 0 else scura)
        z += h
    piramide("tetto", (0, 0, z), 2.6, 1.6, pietra, lati=4)
    for k in range(6):
        box(f"scalino{k}", (3.7, -2.8 + k * 0.6, k * 0.5), (0.7, 0.6, 0.5), scura)
    box("porta", (0, 3.55, 0), (0.9, 0.2, 1.6), OMBRA())
    box("architrave", (0, 3.55, 1.6), (1.4, 0.3, 0.3), scura)
    return esporta_prop("pajara_2")


tot = 0
for s in (1, 2, 3, 4):
    tot += ulivo(s)
for s in (11, 12):
    tot += ulivo(s, secco=True)
pajara_tonda()
pajara_quadra()

# anteprima: tutti insieme in una scena
nuova_scena()
import json  # noqa: E402
x = 0
for nome in ("ulivo_1", "ulivo_2", "ulivo_3", "ulivo_4", "ulivo_secco_1", "ulivo_secco_2", "pajara_1", "pajara_2"):
    d = json.load(open(os.path.join(CARTELLA_PROPS, nome + ".json")))
    larg = 10 if nome.startswith("pajara") else 6
    x += larg / 2
    for p in d["parts"]:
        m = d["materials"][p["m"]]
        mat = materiale(m["name"], tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in m["color"]))
        bm = bmesh.new()
        vs = [bm.verts.new((p["v"][i] + x, p["v"][i + 2], p["v"][i + 1])) for i in range(0, len(p["v"]), 3)]
        for i in range(0, len(p["t"]), 3):
            try:
                bm.faces.new((vs[p["t"][i]], vs[p["t"][i + 2]], vs[p["t"][i + 1]]))
            except ValueError:
                pass
        _mesh_da_bmesh(nome, bm, mat)
    x += larg / 2
render_anteprima("campagna", distanza=40, altezza_camera=9, larga=True)
