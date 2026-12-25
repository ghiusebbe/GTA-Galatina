"""Pezzi comuni delle corriere (autobus 431, Pullman 437): li usano le ricette `autobus_sud_estremo.py` e `pullman_sud_estremo.py`.
Una corriera e' una scatola lunga: fianchi che salgono e si stringono, muso e coda curvi coi quattro spigoli tondi, tetto a schiena.
`Forma` la costruisce da poche tabelle di misure (una riga per quota), cosi' ogni corriera cambia solo i numeri letti sulle foto.
Muso verso -Y, sinistra (guidatore) = +X, terra a z = 0, mozzo davanti a y = -3,00 (come la classe `bus` del gioco).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                   # noqa: E402

NERO = 1
kit.SCARTO_TAGLIO = 1e-4
UV_BIANCO, UV_GRIGIO = (0.790, 0.910), (0.790, 0.785)            # bianco e grigio chiaro pieni della texture UCB_BOTTOM_GT (materiale "sotto")
LUCE = lambda x0, y0, x1, y1: (x0 / 2048, 1 - y1 / 2048, x1 / 2048, 1 - y0 / 2048)
ROSSO, ARANCIO, CHIARO = LUCE(1066, 262, 1134, 330), LUCE(1095, 890, 1180, 950), LUCE(1440, 344, 1786, 464)
CARATTERE = os.path.join(kit.MODELLI, "..", "Assets", "Salento", "Resources", "Salento", "Hud", "PassionOne-Bold.ttf")
centro = lambda f: f.calc_center_median()


def tab(*t):
    """Tabella (quota, valore) interpolata."""
    return lambda z: float(np.interp(z, [p[0] for p in t], [p[1] for p in t]))


class Forma:
    """Carrozzeria chiusa ad anelli orizzontali, stesse colonne a ogni quota.
    larga, muso, coda: mezza larghezza, y della faccia davanti e di quella dietro, per quota; spigolo_av / spigolo_di = (x dove finisce
    la faccia, quanto e' lungo lo spigolo tondo in y); bomba_av / bomba_di: quanto la faccia sporge in mezzo;
    incasso_av / incasso_di = (quota, rientro, y del bordo per quota): sotto quella quota lo spigolo rientra e ci sta il paraurti;
    gronda: quota dove comincia il tetto; colmo = (y davanti, y dietro) della schiena; tetto_* = salita per distanza dal bordo (0-1)."""

    def __init__(self, quote, larga, muso, coda, spigolo_av, spigolo_di, bomba_av, bomba_di, incasso_av, incasso_di, gronda, colmo,
                 tetto_lato, tetto_av, tetto_di, lato=(), fondo=lambda y: 0.0, tondo=2.0):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})

    def pianta(self, z, sotto=False):
        """Mezza pianta alla quota z, dalla mezzeria davanti a quella dietro."""
        w = self.larga(z)
        ia, id_ = (self.incasso_av[1], self.incasso_di[1]) if sotto else (0.0, 0.0)
        ya, yd = self.incasso_av[2](z), self.incasso_di[2](z)
        f, r = self.muso(z) + ia, self.coda(z) - id_
        xf, xr = self.spigolo_av(z) - ia, self.spigolo_di(z) - id_
        out = [(xf * u, f - self.bomba_av * (1 - u * u)) for u in (0, 0.35, 0.65, 0.87, 1)]
        ang = np.radians([18, 36, 54, 72, 90])
        e = 2.0 / self.tondo
        out += [(xf + (w - ia - xf) * math.sin(a) ** e, ya + (f - ya) * math.cos(a) ** e if a < 1.57 else ya) for a in ang]
        out += [(w, ya + 0.004)] + [(w, y) for y in self.lato] + [(w, yd - 0.004)]
        out += [(xr + (w - id_ - xr) * math.sin(a) ** e, yd + (r - yd) * math.cos(a) ** e if a < 1.57 else yd) for a in ang[::-1]]
        return out + [(xr * u, r + self.bomba_di * (1 - u * u)) for u in (1, 0.87, 0.65, 0.35, 0)]

    def pesi(self):
        """Quanto ogni colonna guarda avanti o indietro (per raccordare le tre salite del tetto)."""
        a = [math.cos(math.radians(g)) ** 2 for g in (18, 36, 54, 72, 90)]
        av = [1.0] * 5 + a + [0.0] * (len(self.lato) + 2) + [0.0] * 10
        return av, av[::-1]

    def lamiera(self):
        anelli = []
        for z in self.quote:
            for alto, dentro in ((self.incasso_av[0], True), (None, False)):
                if dentro and z > alto + 1e-6:
                    continue
                if not dentro and z < self.incasso_av[0] - 1e-6:
                    continue
                anelli.append([(x, y, z + (self.fondo(y) if z == self.quote[0] else 0.0)) for x, y in self.pianta(z, dentro)])
        base, (av, di) = anelli[-1], self.pesi()
        ya, yb = self.colmo
        for t in (0.04, 0.10, 0.19, 0.35, 0.60, 1.0):
            ha, hd, hl = self.tetto_av(t), self.tetto_di(t), self.tetto_lato(t)
            anelli.append([(x * (1 - t), y + (min(max(y, ya), yb) - y) * t, self.gronda + ha * p + hd * q + hl * (1 - p - q))
                           for (x, y, _), p, q in zip(base, av, di)])
        bm, vs = bmesh.new(), {}

        def v(p, s=1):
            k = (round(p[0] * s, 5) + 0.0, round(p[1], 5), round(p[2], 5))
            if k not in vs:
                vs[k] = bm.verts.new(k)
            return vs[k]

        def faccia(q):
            giro = []
            for w in q:
                if w not in giro:
                    giro.append(w)
            if len(giro) > 2 and bm.faces.get(giro) is None:
                bm.faces.new(giro)
        for a, b in zip(anelli, anelli[1:]):
            for i in range(len(a) - 1):
                for s in (1, -1):
                    faccia([v(p, s) for p in (a[i], a[i + 1], b[i + 1], b[i])][::s])
        for p, q in zip(anelli[0], anelli[0][1:]):
            faccia((v(p), v(q), v(q, -1), v(p, -1)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
        aperti = sum(len(e.link_faces) != 2 for e in bm.edges)
        if aperti:
            print("[corriera] ATTENZIONE: spigoli aperti", aperti)
        return bm


class Appoggio:
    """I pezzi sottili sopra la lamiera intera, divisi per materiale: nero (fessure), plastica, tinta (vernice), cromo, chiaro."""

    def __init__(self, liscia):
        self.src, self.al = liscia, BVHTree.FromBMesh(liscia)
        self.nero, self.plastica, self.tinta, self.cromo, self.chiaro = (bmesh.new() for _ in range(5))

    def tocca(self, da, verso):
        return self.al.ray_cast(Vector(da), Vector(verso))[:2]

    def davanti(self, x, z, h=0.0):
        p, n = self.tocca((x, -9, z), (0, 1, 0))
        return p + n * h

    def dietro(self, x, z, h=0.0):
        p, n = self.tocca((x, 9, z), (0, -1, 0))
        return p + n * h

    def fianco(self, y, z, s=1, h=0.0):
        p, n = self.tocca((4 * s, y, z), (-s, 0, 0))
        return p + n * h

    def sopra(self, x, y, h=0.0):
        p, n = self.tocca((x, y, 6), (0, 0, -1))
        return p + n * h

    def filo(self, pts, largo=0.010, su=0.003, chiusa=False, passo=0.5, dove=None):
        kit.unisci(dove or self.nero, kit.linea_3d(self.src, [tuple(p) for p in pts], largo, su, chiusa, passo))

    def blocco(self, dove, y, z, s, dy, dz, su=0.008, smusso=0.004):
        """Scatolina appoggiata al fianco: maniglie, chiusure dei vani, lucine."""
        x = abs(self.fianco(y, z, s).x)
        return kit.scatola(dove, *sorted((s * (x - 0.03), s * (x + su))), y - dy / 2, y + dy / 2, z - dz / 2, z + dz / 2, smusso=smusso)


def finestra(bm, poli, vista, s, scelta=None):
    """Colora di nero la zona (cornici, montanti e gomme dei vetri sono neri su queste corriere). Ritorna le facce."""
    f = kit.taglia_vista(bm, poli, vista, s, scelta, convesso=True, soglia=0.06)
    for x in f:
        x.material_index = NERO
    return f


def vasche_nere(bm, archi):
    """Dentro i passaruota tutto scuro: le facce tagliate dagli anelli della scocca cadono un filo dentro il cerchio e il kit le salta."""
    for f in bm.faces:
        for y, z, r, _ in archi:
            if abs(f.normal.x) < 0.5 and all(math.hypot(v.co.y - y, v.co.z - z) < r + 0.004 for v in f.verts):
                f.material_index = NERO
    for f in kit.facce_passaruota(bm, archi):
        f.material_index = NERO


def lastre(off, bm, zone):
    """Apre i vetri dentro le zone nere: zone = [(nome, poligono, vista, segno, scelta)]."""
    kit.apri_vetri(off, bm, [(n, p, v, s, (lambda f, d=d, s=s: f.material_index == NERO and d(f, s))) for n, p, v, s, d in zone], convesso=True)


def fodera(off, bm, zone, z_min=1.05, y_porta=-4.0):
    """La lamiera vista da dentro (`Interior_Shell`), scura. Si fa da una copia della carrozzeria intera coi soli buchi dei vetri: partendo
    da quella rifinita, cornici e guarnizioni attorno a venti finestrini le farebbero pesare il triplo. Sotto `z_min` (il pavimento) non si vede niente, tranne
    davanti a `y_porta`, dove ci sono i gradini. `bm` si consuma."""
    for _, poli, vista, s, dove in zone:
        bmesh.ops.delete(bm, geom=kit.taglia_vista(bm, poli, vista, s, lambda f, s=s, d=dove: d(f, s), convesso=True, soglia=0.06), context="FACES")
    kit.guscio_interno(off, bm, [], z_min=0.32, gradi=6, serve=lambda f: max(v.co.z for v in f.verts) > z_min or max(v.co.y for v in f.verts) < y_porta)
    bm.free()


def a_profilo(bm, linea, profilo, tappi=True):
    """Barra (paraurti, spoiler) lungo la pianta `linea` [(x, y)] coi punti `profilo` [(verso fuori, z)] in giro chiuso. Se il profilo e'
    una funzione, prende il punto della linea (0-1) e ritorna i punti."""
    P = np.array(linea, float)
    t = np.gradient(P, axis=0)
    n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    if n[len(n) // 2].dot(P[len(P) // 2] - P[0]) < 0:
        n = -n
    g = np.linspace(0, 1, len(P))
    prof = profilo if callable(profilo) else (lambda u: profilo)
    kit.unisci(bm, kit.loft([[(x + a * o, y + b * o, z) for o, z in prof(u)] for (x, y), (a, b), u in zip(P, n, g)], tappi, tappi))


def giro_pianta(mezza):
    """Dalla mezza pianta (x >= 0, dalla mezzeria allo spigolo) a quella intera, da destra (-X) a sinistra."""
    return [(-x, y) for x, y in mezza[:0:-1]] + list(mezza)


def placca(dest, colpo, u0, u1, z0, z1, rett, su=0.010, n=5, r=0.0, bordo=None):
    """Fanale largo che segue la curva del paraurti: griglia di `n` tratti. `colpo(u, z)` = (punto, normale) sulla superficie (la u cresce
    verso la destra di chi guarda). `bordo` = (bmesh, largo): cornice nera attorno, poco piu' sporgente."""
    us = np.linspace(u0, u1, n + 1)
    out = bmesh.new()
    uv = out.loops.layers.uv.verify()
    giu, alto, fg, fa = [], [], [], []
    for u in us:
        for z, a, b in ((z0, giu, fg), (z1, alto, fa)):
            p, m = colpo(float(u), z)
            a.append(out.verts.new(p + m * su))
            b.append(out.verts.new(p - m * 0.01))
    U = lambda i: rett[0] + (rett[2] - rett[0]) * i / n
    for i in range(n):
        f = out.faces.new((giu[i], giu[i + 1], alto[i + 1], alto[i]))
        for l, t in zip(f.loops, ((U(i), rett[1]), (U(i + 1), rett[1]), (U(i + 1), rett[3]), (U(i), rett[3]))):
            l[uv].uv = t
        for q in ((fg[i], fg[i + 1], giu[i + 1], giu[i]), (alto[i], alto[i + 1], fa[i + 1], fa[i])):
            kit.uv_punto(out, [out.faces.new(q)], kit.UV_NERO_LUCI)
    kit.uv_punto(out, [out.faces.new((fg[0], giu[0], alto[0], fa[0])), out.faces.new((giu[n], fg[n], fa[n], alto[n]))], kit.UV_NERO_LUCI)
    out.normal_update()
    out.faces.ensure_lookup_table()
    if out.faces[0].normal.dot(colpo(float(us[0]), z0)[1]) < 0:
        bmesh.ops.reverse_faces(out, faces=out.faces[:])
        out.normal_update()
    kit.unisci(dest, out)


def cornice(dest, colpo, u0, u1, z0, z1, largo=0.014, su=0.014, n=5):
    """La cornice nera attorno a `placca`: quattro listelli che seguono la superficie."""
    def barra(pts, t):
        a = []
        for u, z in pts:
            p, m = colpo(float(u), z)
            v = Vector(t)
            a.append([tuple(p + v * k * largo / 2 + m * h) for k, h in ((-1, -0.01), (-1, su), (1, su), (1, -0.01))])
        kit.unisci(dest, kit.loft(a))
    us = np.linspace(u0, u1, n + 1)
    for z in (z0, z1):
        barra([(u, z) for u in us], (0, 0, 1))
    for u in (u0, u1):
        p, q = colpo(float(u - 0.001), z0)[0], colpo(float(u + 0.001), z0)[0]
        barra([(u, z0 - largo / 2), (u, z1 + largo / 2)], (q - p).normalized())


def specchio(ap, s, m, alto=0.60, largo=0.27, fondo=0.10, giro=12):
    """Specchio da corriera: guscio nero alto e stretto, vetro cromato verso chi guida (dietro). `m` = centro."""
    m = Vector(m)
    e = 0.45
    sag = [(largo / 2 * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), alto / 2 * math.copysign(abs(math.sin(t)) ** e, math.sin(t)))
           for t in np.linspace(0, 2 * math.pi, giro + 1)[:-1]]
    kit.unisci(ap.nero, kit.loft([[(m.x + u * k, m.y + yy, m.z + v * k) for u, v in sag] for yy, k in ((0.35 * fondo, 0.97), (0.2 * fondo, 1.0), (-0.35 * fondo, 0.94), (-0.65 * fondo, 0.72))]))
    f = ap.cromo.faces.new([ap.cromo.verts.new((m.x + u * 0.88, m.y + 0.35 * fondo + 0.002, m.z + v * 0.94)) for u, v in sag])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()


def tubi(bm, pts, r, seg=6):
    for a, b in zip(pts, pts[1:]):
        kit.tubo(bm, a, b, r, seg=seg)


def poltrona(bm, x, y, z, larga=0.44):
    """Sedile da corriera (blu): cuscino e schienale inclinato, la testa piu' stretta."""
    kit.prisma(bm, [(y - 0.40, z + 0.30), (y + 0.06, z + 0.28), (y + 0.06, z + 0.40), (y - 0.40, z + 0.45)], 0, x - larga / 2, x + larga / 2)
    q = [(y - 0.02, z + 0.36, larga / 2), (y + 0.10, z + 0.90, larga / 2), (y + 0.145, z + 1.14, larga * 0.36)]
    kit.unisci(bm, kit.loft([[(x - w, a, b), (x + w, a, b), (x + w * 0.94, a + 0.085, b - 0.01), (x - w * 0.94, a + 0.085, b - 0.01)] for a, b, w in q]))


def salone(off, blu, y0, y1, z, passo, mezza, salta=lambda y, s: False, tetto=2.72):
    """Corridoio in mezzo, due poltrone per lato a ogni passo; pavimento, mancorrenti, cappelliere. `blu`: materiale delle poltrone."""
    bm, tinta = bmesh.new(), bmesh.new()
    kit.scatola(bm, -mezza, mezza, y0 - 0.55, y1 + 0.35, z - 0.02, z)
    n = int((y1 - y0) / passo) + 1
    for s in (1, -1):
        for i in range(n):
            y = y0 + i * passo
            if salta(y, s):
                continue
            for x in (0.50, 0.965):
                poltrona(tinta, s * x, y, z)
            kit.scatola(bm, *sorted((s * 0.34, s * 1.12)), y - 0.30, y - 0.02, z, z + 0.29)
        kit.prisma(bm, [(s * 0.62, tetto - 0.26), (s * (mezza - 0.10), tetto - 0.30), (s * (mezza - 0.12), tetto - 0.22), (s * 0.62, tetto - 0.21)], 1, y0 - 0.2, y1 + 0.2)
    for b in (bm, tinta):
        b.normal_update()
    kit.uv_interni(bm, bm.faces)
    kit.uv_punto(tinta, tinta.faces)
    off.oggetto("Interior", bm, off.m("interni"))
    off.oggetto("Interior_Sedili", tinta, blu)


def posto_guida(off, x, y, z, cruscotto, volante=0.235, blu=None):
    """Poltrona, volante grande quasi piatto, piantone, plancia sotto il parabrezza. `cruscotto` = (y davanti, y dietro, z sotto, z sopra, mezza)."""
    bm, t = bmesh.new(), bmesh.new()
    ya, yb, za, zb, me = cruscotto
    kit.prisma(bm, [(ya, za), (yb, za), (yb, zb - 0.16), (yb - 0.10, zb), (ya, zb)], 0, -me, me)
    kit.prisma(bm, [(yb - 0.16, zb - 0.02), (yb + 0.04, zb - 0.20), (yb + 0.02, zb + 0.03), (yb - 0.10, zb + 0.10)], 0, x - 0.36, x + 0.36)
    ce, n = Vector((x, y - 0.48, z + 0.78)), Vector((0.0, 0.40, 0.92)).normalized()
    u = Vector((1.0, 0.0, 0.0))
    w = n.cross(u).normalized()
    g = [ce + (u * math.cos(a) + w * math.sin(a)) * volante for a in np.linspace(0, 2 * math.pi, 15)]
    tubi(bm, g, 0.014, 5)
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        kit.tubo(bm, ce - n * 0.03, ce + (u * math.cos(a) + w * math.sin(a)) * volante, 0.013, seg=4)
    kit.disco(bm, ce - n * 0.01, n, 0.055, seg=10, spessore=0.05)
    kit.tubo(bm, ce, (x, y - 0.78, z), 0.035, seg=6)
    kit.scatola(bm, x - 0.17, x + 0.17, y - 0.30, y + 0.05, z, z + 0.30)
    poltrona(t, x, y, z, 0.50)
    for b in (bm, t):
        b.normal_update()
    kit.uv_interni(bm, bm.faces)
    kit.uv_punto(t, t.faces)
    off.oggetto("Interior_Guida", bm, off.m("interni"))
    off.oggetto("Interior_Sedile_Guida", t, blu)


def scritta(testo, alta, risoluzione=1):
    """Testo come superficie piatta (x a destra, y in su, centrato), pochi triangoli: per i numeri del mezzo."""
    cu = bpy.data.curves.new("scritta", "FONT")
    cu.font = bpy.data.fonts.load(CARATTERE, check_existing=True)
    cu.body, cu.resolution_u, cu.align_x, cu.align_y = testo, risoluzione, "CENTER", "CENTER"
    o = bpy.data.objects.new("scritta", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.objects.remove(o, do_unlink=True)
    lo, hi = min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts)
    k = alta / (hi - lo)
    for v in bm.verts:
        v.co = Vector((v.co.x * k, (v.co.y - (lo + hi) / 2) * k, 0))
    return bm


def appoggia_scritta(dove, testo, alta, p, n):
    """La scritta su una superficie: `p` punto, `n` normale (verso chi legge)."""
    n = Vector(n).normalized()
    u = Vector((0, 0, 1)).cross(n).normalized()
    w = n.cross(u)
    bm = scritta(testo, alta)
    for v in bm.verts:
        v.co = Vector(p) + n * 0.004 + u * v.co.x + w * v.co.y
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(n) < 0:
            f.normal_flip()
    kit.unisci(dove, bm)


def materiale(nome, colore):
    """Colore pieno con un nome suo (nel gioco lo decide "materiali" in veicoli_esterni.json)."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(c ** 2.2 for c in colore), 1)
    b.inputs["Roughness"].default_value = 0.8
    return m


def ruote(off, r, y_av, y_di, x_fuori=1.205):
    """Cerchi da autocarro: davanti la gomma singola col mozzo che sporge, dietro la coppia col cerchio incavato."""
    for s, l in ((1, "L"), (-1, "R")):
        off.ruota("Wheel_F" + l, (s * (x_fuori - 0.15), y_av, r), r, 0.30, cerchio="Wheel_Heavy_Dually_Front", fuori=s)
        off.ruota("Wheel_R" + l, (s * (x_fuori - 0.29), y_di, r), r, 0.58, cerchio="Wheel_Heavy_Dually_Rear", fuori=s)


def telaio(off, r, y_av, y_di, z, y0, y1):
    """Sotto: assali, balestre ad aria, longheroni, albero corto, motore dietro, scarico, serbatoi. `z` = quota del fondo."""
    bm = bmesh.new()
    for s in (1, -1):
        kit.scatola(bm, s * 0.42 - 0.04, s * 0.42 + 0.04, y0, y1, z - 0.045, z + 0.02)
        for y in (y_av - 0.42, y_av + 0.42, y_di - 0.55, y_di + 0.55):
            kit.tubo(bm, (s * 0.60, y, r - 0.07), (s * 0.60, y, r + 0.25), 0.11, seg=8)
    for y in np.arange(y0 + 0.6, y1 - 0.4, 1.4):
        kit.scatola(bm, -0.95, 0.95, y - 0.03, y + 0.03, z - 0.03, z + 0.02)
    kit.tubo(bm, (-0.92, y_av, r - 0.09), (0.92, y_av, r - 0.09), 0.055, seg=8)
    kit.tubo(bm, (-0.75, y_di, r), (0.75, y_di, r), 0.085, seg=8)
    kit.scatola(bm, -0.20, 0.20, y_di - 0.24, y_di + 0.24, r - 0.20, r + 0.20, smusso=0.07)
    kit.scatola(bm, -0.38, 0.38, y_di + 1.35, y1 - 0.15, z - 0.09, z + 0.03, smusso=0.04)          # coppa del motore
    kit.scatola(bm, -0.20, 0.20, y_di + 0.75, y_di + 1.35, z - 0.05, z + 0.03, smusso=0.03)        # cambio
    kit.tubo(bm, (0, y_di + 0.75, z + 0.04), (0, y_di + 0.20, r), 0.045, seg=6)
    kit.tubo(bm, (0.72, y_di + 1.30, z - 0.04), (0.72, y_di + 2.10, z - 0.04), 0.10, seg=8)        # marmitta
    kit.tubo(bm, (0.72, y_di + 2.10, z - 0.03), (0.72, y1 + 0.02, z - 0.03), 0.035, seg=6)
    for s in (1, -1):
        kit.scatola(bm, *sorted((s * 0.52, s * 1.02)), y_av + 1.05, y_av + 2.05, z - 0.06, z + 0.02, smusso=0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit.uv_punto(bm, bm.faces, kit.UV_SOTTO)
    kit.liscia(off.oggetto("Bottom", bm, off.m("sotto")), 40)


def chiudi(off, bm, ap, extra=(), angolo=32):
    """Mette nella scena la scocca (gia' alleggerita) e i pezzi sottili di `ap`; `extra` = [(nome, bmesh, materiale, punto UV)]."""
    ap.tinta.normal_update()
    kit.unisci(bm, ap.tinta, 0)
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == NERO])
    kit.liscia(off.oggetto("Body", bm, off.m("corpo"), off.m("fessura")), angolo, pesata=True)
    for nome, b, m, uv in (("Body_Seams", ap.nero, "fessura", None), ("Body_Plastics", ap.plastica, "sotto", kit.UV_PLASTICA),
                           ("Body_Listelli", ap.chiaro, "sotto", UV_GRIGIO), ("Body_Chrome", ap.cromo, "cromo", None), *extra):
        if not len(b.faces):
            continue
        b.normal_update()
        if m == "cromo":
            kit.uv_scatola(b, b.faces)
        else:
            kit.uv_punto(b, b.faces, *([uv] if uv else []))
        kit.liscia(off.oggetto(nome, b, off.m(m)), 40)
