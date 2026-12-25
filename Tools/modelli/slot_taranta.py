"""
La slot "La Taranta d'Oro" delle sale SalentoBet: mobile di lacca rossa e cromo, tre rulli veri dietro la finestra, display dei soldi,
tabella dei premi e in cima un arco di luminarie. Ci si gioca da seduti, senza pannello: Missions/SlotTaranta.cs.

Fa due oggetti: "slot_taranta" (il mobile, senza rulli: li mette il gioco perché girano) e "slot_taranta_leva" (origine sul perno).
Misure in metri, uguali in SlotTaranta.Scena.cs: origine a terra, in mezzo, sul filo del ripiano dei bottoni; chi gioca sta dalla parte -Y
(in Unity -Z), la parete a +0,62. Il ripiano è a 0,90; la finestra ha il centro in FINESTRA ed è inclinata come il pannello.

    blender -b --python Tools/modelli/slot_taranta.py                (prima: python3 Tools/genera_slot.py, che fa le figure)
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import RADICE, esporta_prop, materiale, nuova_scena, srgb  # noqa: E402

FOGLIO = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Textures", "props", "slot_taranta.png")
ZONE = {"arco": (784, 0, 1264, 860), "premi": (784, 876, 1264, 190), "pancia": (784, 1082, 1010, 760), "display": (784, 1858, 1264, 190)}   # come in genera_slot.py
MEZZA, FONDO, RIPIANO = .31, .62, .90
BASSO, ALTO = Vector((0, .165, .93)), Vector((0, .235, 1.465))      # il pannello inclinato davanti: da qui a qui
SU = (ALTO - BASSO).normalized()
FUORI = Vector((0, -SU.z, SU.y))                                    # verso chi gioca
FIN0, FIN1, FIN_X = .120, .390, .212                                # la finestra dei rulli: lungo il pannello, e mezza larghezza
RAGGIO, FESSURA = .165, .010                                        # rulli: raggio, e quanto stanno dietro la finestra
CENTRO_ARCO, RAGGIO_ARCO = 1.576, .31
PERNO = Vector((.352, .20, 1.02))                                   # della leva


def punto(x, s, fuori=0.0):
    """Un punto sul pannello inclinato: x di lato, s metri lungo il pannello dal basso, fuori verso chi gioca."""
    return Vector((x, 0, 0)) + BASSO + SU * s + FUORI * fuori


FINESTRA = punto(0, (FIN0 + FIN1) / 2)
ASSE = FINESTRA - FUORI * (RAGGIO + FESSURA) - SU * .005            # un filo più giù: chi gioca guarda dall'alto


def oggetto(nome, facce, mat, uv=None, spigoli=True):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("UVMap") if uv else None
    for i, f in enumerate(facce):
        g = bm.faces.new([bm.verts.new(p) for p in f])
        if uv:
            for l, c in zip(g.loops, uv[i]):
                l[lay].uv = c
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    if spigoli:
        o["spigoli"] = True
    bpy.context.scene.collection.objects.link(o)
    return o


def verso(f, d):
    """La faccia girata in modo che guardi dalla parte di d."""
    n = (Vector(f[1]) - Vector(f[0])).cross(Vector(f[2]) - Vector(f[0]))
    return f if n.dot(Vector(d)) > 0 else list(reversed(f))


def scatola(nome, x0, x1, y0, y1, z0, z1, mat, m=None):
    v = [Vector((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if m:
        v = [m @ p for p in v]
    return oggetto(nome, [[v[i] for i in q] for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], mat)


def barra(nome, a, b, r, mat, lati=8):
    """Tubo dritto da a a b."""
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat("Z", "Y").to_matrix()
    giri = [[p + q @ Vector((r * math.cos(t), r * math.sin(t), 0)) for t in (2 * math.pi * (k + .5) / lati for k in range(lati))] for p in (a, b)]
    bm = bmesh.new()
    vv = [[bm.verts.new(p) for p in g] for g in giri]
    for k in range(lati):
        bm.faces.new([vv[0][k], vv[0][(k + 1) % lati], vv[1][(k + 1) % lati], vv[1][k]])
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tubo_lungo(nome, punti, r, mat, lati=6):
    """Filo di cromo lungo una spezzata in un piano di fianco (x costante): gli anelli si girano a ogni spigolo."""
    bm, giri = bmesh.new(), []
    for i, p in enumerate(punti):
        a = Vector(punti[max(0, i - 1)])
        b = Vector(punti[min(len(punti) - 1, i + 1)])
        t = (b - a).normalized()
        u = Vector((1, 0, 0)) if abs(t.x) < .9 else Vector((0, 1, 0))
        w = t.cross(u).normalized()
        u = w.cross(t)
        giri.append([bm.verts.new(Vector(p) + u * r * math.cos(2 * math.pi * k / lati) + w * r * math.sin(2 * math.pi * k / lati)) for k in range(lati)])
    for g, h in zip(giri, giri[1:]):
        for k in range(lati):
            bm.faces.new([g[k], h[k], h[(k + 1) % lati], g[(k + 1) % lati]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def palla(nome, c, r, mat, giri=5, lati=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=lati, v_segments=giri, radius=r, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def bottone(c, n, r, alto, mat, orlo):
    """Bottone tondo su un piano di normale n."""
    c, n = Vector(c), Vector(n)
    barra("orlo", c, c + n * alto * .45, r * 1.22, orlo, 12)
    disco("orlo", c + n * alto * .45, n, r * 1.22, orlo)
    barra("bottone", c, c + n * alto, r, mat, 12)
    disco("bottone", c + n * alto, n, r, mat)


def disco(nome, c, n, r, mat, lati=12):
    q = Vector(n).to_track_quat("Z", "Y").to_matrix()
    return oggetto(nome, [[Vector(c) + q @ Vector((r * math.cos(2 * math.pi * (k + .5) / lati), r * math.sin(2 * math.pi * (k + .5) / lati), 0)) for k in range(lati)]], mat)


def vetro(nome):
    """Il materiale delle figure illuminate da dietro: in gioco "schermo_" è acceso (SalaSlotInterno.Accendi)."""
    m = materiale("schermo_slot", (1, 1, 1))
    if "tex" not in m:
        m["tex"] = "props/slot_taranta"
        nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(FOGLIO)
        e = nt.nodes["Principled BSDF"]
        nt.links.new(t.outputs[0], e.inputs["Emission Color"])
        e.inputs["Emission Strength"].default_value = 1.0
        e.inputs["Base Color"].default_value = (0, 0, 0, 1)
    return m


def uv(zona, u, v):
    """u da sinistra, v dal basso, tra 0 e 1 dentro la zona."""
    x, y, w, h = ZONE[zona]
    return ((x + 1 + u * (w - 2)) / 2048, 1 - (y + 1 + (1 - v) * (h - 2)) / 2048)


def quadro(zona, p, m):
    """p: basso sinistra, basso destra, alto destra, alto sinistra (visti da chi gioca)."""
    return oggetto(zona, [p], m, [[uv(zona, 0, 0), uv(zona, 1, 0), uv(zona, 1, 1), uv(zona, 0, 1)]])


# ------------------------------------------------------------------ il mobile

def mobile():
    rosso = materiale("slot_lacca", srgb(128, 14, 22), .25)
    scuro = materiale("slot_scuro", srgb(28, 22, 26), .5)
    cromo = materiale("slot_cromo", srgb(206, 210, 218), .15, 1.0)
    oro = materiale("slot_oro", srgb(214, 160, 62), .25, 1.0)
    m = vetro("foglio")

    # i fianchi e la schiena: il profilo di lato, dalla base all'arco
    davanti = [(.10, 0), (.10, .80), (.012, .845), (0, .86), (0, RIPIANO), (.150, RIPIANO), (BASSO.y, BASSO.z), (ALTO.y, ALTO.z), (ALTO.y, CENTRO_ARCO)]
    for s in (-1, 1):
        x = s * MEZZA
        fette = [[(x, a[0], a[1]), (x, FONDO, a[1]), (x, FONDO, b[1]), (x, b[0], b[1])] for a, b in zip(davanti, davanti[1:]) if b[1] - a[1] > 1e-5]
        oggetto("fianco", [verso(f, (s, 0, 0)) for f in fette], rosso)
        tubo_lungo("filo", [(x, y - .002, z) for y, z in davanti], .0085, cromo)
    # davanti, sotto il ripiano: zoccolo, pancia, sottopiano
    oggetto("zoccolo", [verso([(-MEZZA, .10, 0), (MEZZA, .10, 0), (MEZZA, .10, .10), (-MEZZA, .10, .10)], (0, -1, 0))], scuro)
    oggetto("fronte", [verso([(-MEZZA, .10, .10), (MEZZA, .10, .10), (MEZZA, .10, .80), (-MEZZA, .10, .80)], (0, -1, 0))], rosso)
    oggetto("sotto", [verso([(-MEZZA, .10, .80), (MEZZA, .10, .80), (MEZZA, .012, .845), (-MEZZA, .012, .845)], (0, -1, -1)),
                      verso([(-MEZZA, .012, .845), (MEZZA, .012, .845), (MEZZA, 0, .86), (-MEZZA, 0, .86)], (0, -1, 0))], scuro)
    px, z0, z1 = .245, .335, .335 + .49 * 760 / 1010
    quadro("pancia", [(-px, .096, z0), (px, .096, z0), (px, .096, z1), (-px, .096, z1)], m)
    for a, b in (((-px, z0), (px, z0)), ((px, z0), (px, z1)), ((px, z1), (-px, z1)), ((-px, z1), (-px, z0))):
        barra("cornice", (a[0], .094, a[1]), (b[0], .094, b[1]), .009, cromo)
    # la vaschetta delle monete
    for x0, x1, y0, y1, zz0, zz1 in ((-.15, .15, .015, .027, .165, .235), (-.15, -.138, .027, .10, .165, .235), (.138, .15, .027, .10, .165, .235), (-.15, .15, .015, .10, .155, .167)):
        scatola("vaschetta", x0, x1, y0, y1, zz0, zz1, cromo)
    oggetto("bocca", [verso([(-.11, .099, .24), (.11, .099, .24), (.11, .099, .295), (-.11, .099, .295)], (0, -1, 0))], scuro)

    # il ripiano coi bottoni
    oggetto("ripiano", [verso([(-MEZZA, 0, RIPIANO), (MEZZA, 0, RIPIANO), (MEZZA, .150, RIPIANO), (-MEZZA, .150, RIPIANO)], (0, 0, 1)),
                        verso([(-MEZZA, .150, RIPIANO), (MEZZA, .150, RIPIANO), (MEZZA, BASSO.y, BASSO.z), (-MEZZA, BASSO.y, BASSO.z)], (0, -1, 0))], scuro)
    oggetto("bordo", [verso([(-MEZZA, 0, .86), (MEZZA, 0, .86), (MEZZA, 0, RIPIANO), (-MEZZA, 0, RIPIANO)], (0, -1, 0))], cromo)
    for x, c in ((-.075, (242, 236, 214)), (-.015, (242, 196, 52)), (.045, (242, 196, 52)), (.105, (242, 236, 214))):
        bottone((x, .105, RIPIANO), (0, 0, 1), .018, .012, materiale(f"slot_tasto_{c[2]}", srgb(*c), .3), cromo)

    # il pannello inclinato, col buco della finestra
    def lastra(x0, x1, s0, s1, mat, fuori=0.0):
        return oggetto("pannello", [verso([punto(x0, s0, fuori), punto(x1, s0, fuori), punto(x1, s1, fuori), punto(x0, s1, fuori)], FUORI)], mat)
    lungo = (ALTO - BASSO).length
    lastra(-MEZZA, MEZZA, 0, FIN0, rosso)
    lastra(-MEZZA, -FIN_X, FIN0, FIN1, rosso)
    lastra(FIN_X, MEZZA, FIN0, FIN1, rosso)
    lastra(-MEZZA, MEZZA, FIN1, lungo, rosso)
    dx = .26
    for zona, s0, s1 in (("display", .014, .014 + .52 * 190 / 1264), ("premi", FIN1 + .024, FIN1 + .024 + .52 * 190 / 1264)):
        quadro(zona, [punto(-dx, s0, .003), punto(dx, s0, .003), punto(dx, s1, .003), punto(-dx, s1, .003)], m)
        for a, b in (((-dx, s0), (dx, s0)), ((dx, s0), (dx, s1)), ((dx, s1), (-dx, s1)), ((-dx, s1), (-dx, s0))):
            barra("listello", punto(*a, .004), punto(*b, .004), .0045, cromo, 6)
    # l'interno scuro attorno ai rulli
    dentro = [punto(x, s) for x, s in ((-FIN_X, FIN0), (FIN_X, FIN0), (FIN_X, FIN1), (-FIN_X, FIN1))]
    fondo = [p - FUORI * .10 for p in dentro]
    c = sum(dentro, Vector()) / 4 - FUORI * .05
    oggetto("vano", [verso([dentro[i], dentro[(i + 1) % 4], fondo[(i + 1) % 4], fondo[i]], c - (dentro[i] + dentro[(i + 1) % 4] + fondo[i] + fondo[(i + 1) % 4]) / 4) for i in range(4)]
            + [verso(fondo, FUORI)], materiale("slot_vano", srgb(14, 11, 14), .8))
    # la cornice grossa della finestra e i due montanti fra i rulli
    e = .012
    for a, b in (((-FIN_X - e, FIN0 - e), (FIN_X + e, FIN0 - e)), ((FIN_X + e, FIN0 - e), (FIN_X + e, FIN1 + e)), ((FIN_X + e, FIN1 + e), (-FIN_X - e, FIN1 + e)), ((-FIN_X - e, FIN1 + e), (-FIN_X - e, FIN0 - e))):
        barra("cornice", punto(*a, .004), punto(*b, .004), .0125, cromo, 10)
    for i in range(4):
        x = (-1.5 + i) * .1413
        r = .0045 if i in (1, 2) else .003
        barra("montante", punto(x, FIN0, -.004), punto(x, FIN1, -.004), r, cromo, 6)
    # le frecce sulla riga che vince
    s = (FIN0 + FIN1) / 2
    for q in (-1, 1):
        x = q * (FIN_X + .030)
        oggetto("freccia", [verso([punto(x + q * .016, s - .015, .006), punto(x + q * .016, s + .015, .006), punto(x - q * .010, s, .006)], FUORI)], materiale("neon_slot_riga", srgb(255, 206, 60)))

    # l'arco in cima
    n = 28
    giro = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
    y = ALTO.y
    sesto = [Vector((RAGGIO_ARCO * a, y, CENTRO_ARCO + RAGGIO_ARCO * b)) for a, b in giro]
    dietro = [Vector((p.x, FONDO, p.z)) for p in sesto]
    base = [Vector((-MEZZA, y, ALTO.z)), Vector((MEZZA, y, ALTO.z))]
    oggetto("volta", [verso([sesto[k], sesto[k + 1], dietro[k + 1], dietro[k]], (giro[k][0], 0, giro[k][1])) for k in range(n)], rosso)
    oggetto("fronte_arco", [verso(base + sesto, (0, -1, 0))], rosso)
    tubo_lungo("filo_arco", [(p.x, y - .002, p.z) for p in sesto], .0085, cromo)
    r, k = .284, 1264 / .58                                         # il vetro: quante figure per metro
    bordo = [Vector((-r, y - .004, ALTO.z + .012)), Vector((r, y - .004, ALTO.z + .012))] + [Vector((r * a, y - .004, CENTRO_ARCO + r * b)) for a, b in giro]
    oggetto("arco", [verso(bordo, (0, -1, 0))], m, [[uv("arco", .5 + p.x * k / 1264, (p.z - ALTO.z) * k / 860) for p in verso(bordo, (0, -1, 0))]])
    # le lampadine attorno: metà si accendono mentre le altre si spengono
    luci = [materiale("neon_slot_a", srgb(255, 226, 140)), materiale("neon_slot_b", srgb(255, 120, 40))]
    posti = [(-.297, ALTO.z + .03 + .036 * i) for i in range(3)]
    posti += [(-.297 * math.cos(math.pi * i / 24), CENTRO_ARCO + .297 * math.sin(math.pi * i / 24)) for i in range(25)]
    posti += [(.297, ALTO.z + .03 + .036 * i) for i in reversed(range(3))]
    for i, (x, z) in enumerate(posti):
        palla("lampadina", (x, y - .006, z), .0085, luci[i % 2], 4, 6)
    # il mozzo della leva
    barra("mozzo", (MEZZA, PERNO.y, PERNO.z), (PERNO.x + .012, PERNO.y, PERNO.z), .034, cromo, 14)
    disco("mozzo", (PERNO.x + .012, PERNO.y, PERNO.z), (1, 0, 0), .034, oro, 14)
    disco("serratura", (.19, .0985, .85 - .09), (0, -1, 0), .012, cromo)


def leva():
    """Ferma sta in su, un po' verso chi gioca (che ci arriva senza sdraiarsi sulla macchina); in gioco si gira attorno a X. L'origine è il perno."""
    cromo = materiale("slot_cromo", srgb(206, 210, 218), .15, 1.0)
    barra("asta", (0, 0, .0), (0, -.136, .213), .0095, cromo, 10)
    palla("pomo", Vector((0, -.150, .235)), .031, materiale("slot_pomo", srgb(196, 16, 24), .15), 9, 14)
    barra("collare", (0, -.129, .202), (0, -.140, .219), .015, cromo, 10)


if __name__ == "__main__":
    nuova_scena()
    leva()
    esporta_prop("slot_taranta_leva")
    nuova_scena()
    mobile()
    esporta_prop("slot_taranta")
    print("finestra", tuple(round(v, 4) for v in FINESTRA), "asse", tuple(round(v, 4) for v in ASSE), "su", tuple(round(v, 4) for v in SU), "perno", tuple(PERNO))
