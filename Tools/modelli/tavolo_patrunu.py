"""
Il tavolo del patrunu delle osterie: tavolo quadrato di legno da 90 cm, senza panno, macchiato di vino, con quattro sedie; e le
due cose che si muovono, il rsulu (la brocca di terracotta smaltata, 23 cm) e il bicchiere da osteria col vino.
Li usa Missions/TavoloPatrunu.cs, che ci mette sopra carte e soldi; la lavagna coi nomi è "lavagnetta" (Tools/modelli/props_citta.py).

Misure (in metri, uguali in TavoloPatrunu.Scena.cs): il piano è a 0,755; il centro dei sedili è a 0,69 dal centro del tavolo e a 0,46
da terra. Il giocatore sta dalla parte -Y (in Unity -Z).

    blender -b --python Tools/modelli/tavolo_patrunu.py -- [--salva <cartella>]
La sedia è painted_wooden_chair_02 di Poly Haven (CC0); il legno è wood_table_worn (CC0): tutto il resto è fatto qui.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import esporta_prop, materiale, nuova_scena, srgb  # noqa: E402
from tavolo_briscola import LEGNO, PIANO, TEX, asse, morbido, oggetto, salva, sedie  # noqa: E402

LATO, LONTANE = .90, .69


def immagine(percorso):
    img = bpy.data.images.load(percorso)
    w, h = img.size
    return np.array(img.pixels[:]).reshape(h, w, -1)[::-1, :, :3]


def con_texture(nome, ruvidezza=.8):
    m = materiale(nome, (.8, .8, .8), ruvidezza)
    m["tex"] = "props/" + nome
    t = m.node_tree.nodes.new("ShaderNodeTexImage")         # per l'anteprima
    t.image = bpy.data.images.load(os.path.join(TEX, nome + ".png"))
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def piano():
    """Cinque assi scure e unte: giunti neri, bordo consumato dalle braccia, aloni di vino lasciati dai bicchieri."""
    n, rng = 512, np.random.default_rng(23)
    legno = immagine(LEGNO)
    legno = np.concatenate([legno, legno[:, ::-1]], 1)      # abbastanza lungo per sfalsare le assi
    a = np.zeros((n, n, 3))
    tagli = np.round(np.cumsum([0, .19, .215, .19, .205, .20]) * n).astype(int)
    for k, (s, g) in enumerate(zip(tagli, tagli[1:])):
        dy, dx = int(rng.integers(0, legno.shape[0] - (g - s))), int(rng.integers(0, legno.shape[1] - n))
        a[s:g] = legno[dy:dy + g - s, dx:dx + n] * (.80 + .24 * rng.random())
        y = np.arange(g - s)
        a[s:g] *= (1 - .75 * np.exp(-np.minimum(y, g - s - 1 - y) / 1.1))[:, None, None]
    a = a * [.70, .60, .50]
    a *= (.80 + .34 * (morbido(rng, n, 4) * .6 + morbido(rng, n, 13) * .4))[..., None]
    yy, xx = np.mgrid[:n, :n] / n - .5
    logoro = np.exp(-(.5 - np.maximum(abs(xx), abs(yy))) / .035)
    a += logoro[..., None] * np.array([.075, .062, .045]) * (.4 + .9 * morbido(rng, n, 30))[..., None]
    vino = np.array([.36, .10, .13])
    for cx, cy, r, f in ((.06, -.08, .036, .55), (-.10, .05, .035, .40), (.17, .20, .036, .45), (-.28, -.16, .035, .35),
                         (.30, -.24, .036, .50), (-.21, .31, .035, .42), (.02, .13, .036, .25)):
        d, giro = np.hypot(xx - cx, yy - cy), np.arctan2(yy - cy, xx - cx)
        forza = 1.5 * f * np.exp(-((d - r) / .0036) ** 2) * (.55 + .45 * np.cos(giro + cx * 40)) * (.6 + .6 * morbido(rng, n, 40))
        a = a * (1 - forza)[..., None] + vino * .42 * forza[..., None]
    for cx, cy, r in ((.11, -.035, .030), (-.24, .24, .022)):    # due gocce cadute e asciugate
        d = np.hypot(xx - cx, (yy - cy) * 1.3) + (morbido(rng, n, 26) - .5) * .022
        m = np.clip((r - d) / .006, 0, 1) * .6
        a = a * (1 - m)[..., None] + vino * .40 * m[..., None]
    a *= (1 + (rng.random((n, n)) - .5) * .05)[..., None]
    salva("tavolo_patrunu_piano", a)


def smalto():
    """Terracotta smaltata bianca dipinta a pennello: filetti, foglie verdi e fiori blu, come il servito delle case di campagna.
    u gira attorno alla brocca (0 = davanti, sotto il becco), v sale dal piede all'orlo."""
    w, h, rng = 512, 256, np.random.default_rng(5)
    bordo = np.zeros((h, w))
    v, u = np.mgrid[:h, :w].astype(float)
    v, u = 1 - v / h, u / w
    macchie, fino = morbido(rng, h, 9), morbido(rng, h, 50)     # a specchio: dove l'immagine si chiude non si vede il taglio
    macchie, fino = (np.concatenate([m, m[:, ::-1]], 1) for m in (macchie, fino))
    a = np.ones((h, w, 3)) * [.88, .845, .76]
    a *= (.93 + .10 * macchie)[..., None]

    def pennello(m, col, piena=.88):
        nonlocal a, bordo
        m = np.clip(m, 0, 1) * (piena - .38 * fino)
        a = a * (1 - m)[..., None] + np.array(col) * m[..., None]
        bordo = np.maximum(bordo, m)

    blu, verde, giallo, bruno = [.10, .20, .44], [.17, .36, .20], [.80, .55, .13], [.42, .22, .10]
    onda = (macchie - .5) * .012
    for q, s, c in ((.085, .012, blu), (.120, .005, blu), (.690, .006, blu), (.725, .013, giallo), (.760, .005, blu)):
        pennello(1 - abs(v - q - onda) / s * .8, c)
    per_v = .42                                             # quanto è larga la brocca in v rispetto a u, per fare tondi i fiori

    def goccia(cu, cv, ang, lunga, larga, col):
        du = ((u - cu + .5) % 1 - .5) / per_v
        dv = v - cv
        x = du * math.cos(ang) + dv * math.sin(ang)
        y = -du * math.sin(ang) + dv * math.cos(ang)
        t = np.clip(x / lunga, 0, 1)
        pennello((larga * np.sin(np.pi * t ** .75) - abs(y)) / .008 * (x > 0) * (x < lunga), col)

    for k in range(3):
        cu, cv = k / 3, .43
        for j in range(8):
            goccia(cu, cv, j * math.tau / 8 + .2, .150, .034, blu)
        d = np.hypot(((u - cu + .5) % 1 - .5) / per_v, v - cv)
        pennello((.036 - d) / .008, giallo, 1)
        for s in (-1, 1):
            for j, (l, g) in enumerate(((.17, .75), (.20, .15), (.16, -.55))):
                goccia(cu + s * .068, cv - .05 + j * .035, (0 if s > 0 else math.pi) + s * g, l, .030, verde)
        for g in (-.5, 0, .5):
            goccia(cu + 1 / 6, .27 + .02 * abs(g), math.pi / 2 + g, .13, .021, verde)
        goccia(cu + 1 / 6, .55, math.pi / 2, .095, .028, giallo)
    a[v > .965] = a[v > .965] * .4 + np.array(bruno) * .6   # l'orlo dove lo smalto se n'è andato
    a[v < .035] = a[v < .035] * .25 + np.array([.62, .36, .22]) * .75
    a *= (1 + (rng.random((h, w)) - .5) * .04)[..., None]
    salva("rsulu", a)


def tavolo():
    l, m = LATO / 2, con_texture("tavolo_patrunu_piano")
    q = [(-l, -l), (l, -l), (l, l), (-l, l)]
    oggetto("piano", [([Vector((x, y, PIANO)) for x, y in q], [(0, 0), (1, 0), (1, 1), (0, 1)])], m)
    pezzi = []
    for i in range(4):                                      # il fianco delle assi: prende il bordo della stessa immagine
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]
        t = .012 if i % 2 == 0 else .10
        pezzi.append(([Vector((x0, y0, PIANO - .034)), Vector((x1, y1, PIANO - .034)), Vector((x1, y1, PIANO)), Vector((x0, y0, PIANO))],
                      [(0, t), (1, t), (1, t + .038), (0, t + .038)]))
    pezzi.append(([Vector((x, y, PIANO - .034)) for x, y in reversed(q)], [(0, .1), (1, .1), (1, .2), (0, .2)]))
    oggetto("fianchi", pezzi, m)
    gambe, a = [], l - .065
    for s in (-1, 1):
        gambe += asse(-a, a, s * a - .011, s * a + .011, PIANO - .125, PIANO - .034, "x", 1, .3 + s * .1)
        gambe += asse(s * a - .011, s * a + .011, -a, a, PIANO - .125, PIANO - .034, "y", 1, .5 + s * .1)
        for t in (-1, 1):
            x, y = s * a, t * a
            gambe += asse(x - .030, x + .030, y - .030, y + .030, 0, PIANO - .034, "z", .74, .2 + s * .3 + t * .17)
    m2 = materiale("tavolo_gambe", (.8, .8, .8))
    m2["tex"] = "props/tavolo_briscola_legno"
    m2.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .07, .035, 1)
    oggetto("gambe", gambe, m2)


def tornito(nome, prof, mat, lati, forma=None, chiuso=False):
    """prof: (raggio, quota); forma(angolo, r, z) sposta i punti (il becco). La u gira attorno, la v va lungo il profilo."""
    bm = bmesh.new()
    luv = bm.loops.layers.uv.new("UVMap")
    lung = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])])
    giri = []
    for r, z in prof:
        giro = []
        for k in range(lati):
            t = math.tau * k / lati - math.pi / 2           # u = 0 dalla parte -Y, dove sta il becco
            p = Vector((r * math.cos(t), r * math.sin(t), z))
            giro.append(bm.verts.new(forma(t, p, r, z) if forma else p))
        giri.append(giro)
    for i, (a, b) in enumerate(zip(giri, giri[1:])):
        for k in range(lati):
            j = (k + 1) % lati                              # l'ultimo si richiude sul primo: con le uv che ripartono, ma senza riga nella luce
            f = bm.faces.new([a[k], a[j], b[j], b[k]])
            f.smooth = True
            for l, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                l[luv].uv = (kk / lati, lung[ii] / lung[-1])
    if chiuso:
        bm.faces.new([giri[-1][k] for k in range(lati)]).smooth = False
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def rsulu():
    m = con_texture("rsulu", .25)

    def becco(t, p, r, z):
        k = max(0, (z - .165) / .065)                       # solo il collo: davanti si stringe e si allunga
        d = max(0, math.cos(t + math.pi / 2)) ** 5 * k
        return p + Vector((0, -.034 * d, .016 * d))
    prof = [(.040, 0), (.046, .004), (.052, .018), (.066, .045), (.0745, .078), (.0725, .108), (.060, .138), (.046, .160), (.0405, .178), (.043, .200), (.050, .228)]
    tornito("rsulu", prof, m, 20, becco)
    dentro = materiale("rsulu_dentro", srgb(150, 118, 88), .6)
    tornito("orlo", [(.050, .228), (.046, .227), (.038, .196), (.036, .180)], dentro, 20, becco)
    tornito("vino_dentro", [(.0375, .190), (.0374, .1905)], materiale("mieru", srgb(74, 12, 26), .12), 14, chiuso=True)
    # il manico: una fascia che esce dal collo e torna sulla pancia, dalla parte opposta al becco
    punti = [Vector((0, .044, .212)), Vector((0, .074, .222)), Vector((0, .100, .204)), Vector((0, .108, .170)), Vector((0, .100, .134)), Vector((0, .070, .108))]
    bm = bmesh.new()
    luv = bm.loops.layers.uv.new("UVMap")
    giri = []
    for i, p in enumerate(punti):
        d = (punti[min(i + 1, 5)] - punti[max(i - 1, 0)]).normalized()
        n = Vector((1, 0, 0)).cross(d)
        giri.append([bm.verts.new(p + Vector((1, 0, 0)) * (.0115 * math.cos(t)) + n * (.0065 * math.sin(t))) for t in (math.tau * k / 7 for k in range(7))])
    for i, (a, b) in enumerate(zip(giri, giri[1:])):
        for k in range(7):
            f = bm.faces.new([a[k], a[(k + 1) % 7], b[(k + 1) % 7], b[k]])
            f.smooth = True
            for l, c in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                l[luv].uv = (.46 + c[0] * .01, .80 + c[1] * .028)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("manico")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("manico", me))


def bicchiere():
    """Bicchiere da osteria, vetro grosso a facce: 9 cm, un quinto di litro. Il vino è a parte ("mieru"): il gioco lo abbassa."""
    chiaro = materiale("orlo_vetro", srgb(196, 208, 204), .1)
    vetro = materiale("vetro_osteria", srgb(200, 214, 210), .05)
    b = vetro.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = .22
    tornito("fondo", [(.0225, .011), (.0240, 0), (.0255, .002), (.0262, .011), (.0100, .011)], chiaro, 12, chiuso=True)
    tornito("orlo", [(.0322, .0885), (.0326, .0905), (.0304, .0905), (.0300, .0885)], chiaro, 12)
    tornito("vetro", [(.0262, .011), (.0325, .090)], vetro, 12)
    tornito("mieru", [(.0238, .012), (.0292, .072)], materiale("mieru", srgb(74, 12, 26), .12), 12, chiuso=True)


def finisci(nome):
    esporta_prop(nome)
    if "--salva" in sys.argv:                               # le scene per le prove
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(sys.argv[sys.argv.index("--salva") + 1], nome + ".blend"))


if __name__ == "__main__":
    import _comune
    for nome, pezzi in (("tavolo_patrunu", (piano, tavolo, lambda: sedie(LONTANE, (0, 90, 180, 270)))), ("rsulu", (smalto, rsulu)), ("bicchiere_mieru", (bicchiere,))):
        nuova_scena()
        _comune._materiali.clear()
        for f in pezzi:
            f()
        finisci(nome)
