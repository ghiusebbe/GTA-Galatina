"""
Cappella di San Bartolo a Corsano (1714): facciata piccola di pietra viva con la porta a timpano, la nicchia con l'occhio tondo e il campaniletto a
vela; il fianco sulla strada fa gomito, con un portale murato e una lesena col capitello.
Metodo: .claude/skills/salento-modelli-3d/monumenti-da-foto.md.

    blender -b Modelli/corsano_san_bartolo.blend --python Modelli/corsano_san_bartolo.py [-- bozza]
    blender -b Modelli/corsano_san_bartolo.blend --python Tools/blender_landmark.py -- esporta

Misure: una foto sola, messa in scala sulla pianta (Tools/sorgenti/corsano_san_bartolo/misure.json). Fonti e stime: LEGGIMI.md lì accanto.
Unità: metri della foto (alla fine tutto si moltiplica per SCALA); x dall'asse della facciata (a destra di chi guarda), d verso chi guarda, z dalla soglia.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from corsano_immacolata import solo_urto  # noqa: E402
from galatone_crocifisso import prisma  # noqa: E402
from kit import box, tube  # noqa: E402
from nardo_teatro import rett  # noqa: E402
from scultura import corsa, lastra, sagoma, solido, su_faccia  # noqa: E402

ID = "corsano_san_bartolo"
P_ = "cosr_"
PI, MO, NI, ZO, CO, MB, LE, BU, FE, LS, CA = (P_ + n for n in ("pietra", "modanature", "nicchia", "zoccolo", "cornice", "bianco", "portone", "buio", "ferro", "lastrico", "cassetta"))
kit.COLORS.update({
    PI: (0.690, 0.605, 0.490), MO: (0.650, 0.590, 0.490), NI: (0.735, 0.660, 0.530), ZO: (0.810, 0.655, 0.475), CO: (0.860, 0.690, 0.475), MB: (0.850, 0.830, 0.790), LE: (0.245, 0.150, 0.105),
    BU: (0.050, 0.045, 0.045), FE: (0.170, 0.130, 0.115), LS: (0.640, 0.600, 0.520), CA: (0.660, 0.680, 0.670)})
kit.TILE.update({PI: 3.0, MO: 2.0, NI: 2.0, ZO: 3.0, CO: 2.0, MB: 1.0, LE: 1.0, BU: 1.0, FE: 1.0, LS: 3.0, CA: 1.0})

A, B_ = (-10.0, -2.5), (10.0, -2.5)                        # il punto del luogo sta 2,5 m dietro la facciata
SCALA = 0.97
W = 2.22
F0, F1, K, E = (-W, 0.0), (W, 0.0), (-2.39, -3.09), (-3.40, -5.35)       # spigoli: facciata, gomito del fianco, fine
R1 = (2.22, -5.55)
ZP, ZA, ZT, ZB = 0.68, 5.50, 5.77, 6.45                    # zoccolo, cornice, tetto davanti, tetto dietro
GIU = -0.35


def fianco(p, q, f):
    """disegna sulla parete p -> q del fianco: lo zero è in p."""
    w, base = su_faccia(p, q)
    f(lambda s: s - w, 2 * w)
    kit.frame[:] = base


def modanatura(pl, z0, z1, sporto):
    h = z1 - z0
    corsa(MO, pl, [(0.0, z0), (sporto * 0.35, z0 + h * 0.10), (sporto * 0.35, z0 + h * 0.32), (sporto * 0.55, z0 + h * 0.38), (sporto * 0.85, z0 + h * 0.62), (sporto, z0 + h * 0.66), (sporto, z1), (0.0, z1 + 0.02)], -0.22)


def facciata():
    nic = [(-0.49, 2.90), (0.48, 2.90), (0.48, 4.20), (0.42, 4.34), (0.30, 4.45), (0.15, 4.52), (0.0, 4.54), (-0.16, 4.52), (-0.31, 4.45), (-0.43, 4.34), (-0.49, 4.20)]
    solido(PI, [(-W, GIU), (-0.55, GIU), (-0.55, 2.24), (0.46, 2.24), (0.46, GIU), (W, GIU), (W, ZT - 0.05), (-W, ZT - 0.05)], [(nic, -0.20)], -0.50, 0.0)
    prisma(NI, [(x * 0.998, z) for x, z in nic], -0.21, -0.185)
    sagoma(NI, [(-0.49, 4.05), (0.48, 4.05)], [(0.0, 0.0), (0.02, 0.025), (0.05, 0.025), (0.06, 0.0)], -0.185, -0.03)
    scultura.tornito(NI, -0.14, 3.46, [(0.165, -0.19), (0.165, -0.165), (0.19, -0.165), (0.20, -0.19)], 18)
    prisma(BU, [(-0.14 + 0.17 * math.cos(2 * math.pi * i / 18), 3.46 + 0.17 * math.sin(2 * math.pi * i / 18)) for i in range(18)], -0.20, -0.178)
    box(PI, -0.52, 0.51, 2.85, 2.90, -0.2, 0.02)
    # lesena d'angolo col capitello, che gira sul fianco
    fine = tuple(a + (b - a) * 0.14 for a, b in zip(F0, K))
    lastra(PI, [(-W - 0.07, 0.07), (-1.78, 0.07), (-1.78, -0.1), (fine[0] + 0.1, fine[1]), (fine[0] - 0.07, fine[1])], GIU, 4.82)
    lastra(NI, [(-W - 0.072, 0.072), (-2.06, 0.072), (-2.06, 0.0), (-W, -0.18), (-W - 0.08, -0.18)], 0.6, 4.22)
    modanatura([(fine[0] - 0.05, fine[1]), (-W - 0.05, 0.05), (-1.78, 0.05), (-1.78, -0.05)], 4.79, 5.06, 0.14)
    modanatura([K, F0, F1], ZA, ZT, 0.15)
    # zoccolo dipinto
    for pl in ([(-W - 0.10, 0.10), (-1.72, 0.10), (-1.72, 0.0), (-W + 0.1, -0.1), (fine[0] + 0.1, fine[1] - 0.02), (fine[0] - 0.10, fine[1] - 0.02)], [(-1.73, 0.035), (-0.60, 0.035), (-0.60, -0.02), (-1.73, -0.02)], [(0.52, 0.035), (W, 0.035), (W, -0.02), (0.52, -0.02)]):
        lastra(ZO, pl, GIU, ZP)
    # cassetta del contatore
    box(CA, 0.90, 1.14, 1.50, 1.92, -0.02, 0.05)
    box(MO, 0.88, 1.16, 1.92, 1.95, -0.02, 0.07)
    box(BU, 1.07, 1.12, 1.66, 1.72, 0.0, 0.055)


def porta():
    # cornice tonda dipinta coi due spioventi
    f = [(-0.61, 0.0), (-0.61, 2.32), (-0.045, 2.75), (0.52, 2.32), (0.52, 0.0)]
    q = [(-0.55, 0.0), (-0.55, 2.27), (0.46, 2.27), (0.46, 0.0)]
    lastra_ = lambda a, b: tube(CO, (a[0], a[1], 0.02), (b[0], b[1], 0.02), 0.055, seg=8)
    for a, b in zip(f, f[1:]):
        lastra_(a, b)
    lastra_((-0.61, 2.27), (0.52, 2.27))
    prisma(MB, [(-0.58, 2.28), (0.49, 2.28), (-0.045, 2.70)], -0.02, 0.018)
    box(CO, -0.065, -0.025, 2.33, 2.57, 0.0, 0.035)
    box(CO, -0.15, 0.06, 2.46, 2.50, 0.0, 0.035)
    box(MB, -0.55, -0.525, 0.05, 2.24, -0.45, 0.01)
    box(MB, 0.40, 0.46, 0.05, 2.24, -0.45, 0.01)
    box(MB, -0.55, 0.46, 2.19, 2.24, -0.45, 0.01)
    box(MB, -0.58, 0.50, GIU, 0.10, -0.5, 0.06)
    # due battenti a quadri
    box(BU, -0.53, 0.41, 0.09, 2.2, -0.36, -0.30)
    for x0, x1 in ((-0.52, -0.065), (-0.055, 0.40)):
        box(LE, x0, x1, 0.11, 2.18, -0.31, -0.26)
        c = (x0 + x1) / 2
        for z0, z1 in ((0.25, 0.95), (1.08, 2.03)):
            scultura.anello(LE, rett(c - 0.12, c + 0.12, z0 + 0.05, z1 - 0.05), rett(c - 0.16, c + 0.16, z0, z1), [(0, -0.27), (0, -0.24), (1, -0.24), (1, -0.27)])
    kit.ball(FE, -0.10, 1.10, -0.235, 0.025, 8)


def vela():
    """campaniletto: due pilastrini, arco, spalle con le bocce, croce."""
    d0, d1, c = -0.44, -0.06, -1.20
    corpo = [(-1.69, ZT), (-1.39, ZT), (-1.39, 6.60)] + [(c + 0.19 * math.cos(math.pi * (1 - i / 10)), 6.62 + 0.23 * math.sin(math.pi * (1 - i / 10))) for i in range(1, 10)] + [(-1.02, 6.60), (-1.02, ZT), (-0.70, ZT), (-0.70, 6.90),
             (-0.76, 6.95), (-0.92, 6.96), (-1.05, 7.03), (-1.12, 7.12), (-1.28, 7.12), (-1.35, 7.03), (-1.48, 6.95), (-1.62, 6.94), (-1.69, 6.88)]
    prisma(PI, corpo, d0, d1)
    for x0, x1 in ((-1.69, -1.39), (-1.02, -0.70)):
        for z0, z1, s in ((6.42, 6.47, 0.025), (6.47, 6.55, 0.05), (6.55, 6.61, 0.075)):
            box(MO, x0 - s, x1 + s, z0, z1, d0 - s, d1 + s)
        box(MO, x0 - 0.03, x1 + 0.03, ZT - 0.02, ZT + 0.09, d0 - 0.03, d1 + 0.03)
        kit.ball(MO, (x0 + x1) / 2 + (0.0 if x0 < -1.3 else 0.03), 6.985, (d0 + d1) / 2, 0.075, 8)
    kit.ball(MO, c, 7.14, (d0 + d1) / 2, 0.085, 8)
    m = (d0 + d1) / 2
    box(MO, c - 0.026, c + 0.026, 7.18, 7.43, m - 0.03, m + 0.03)
    box(MO, c - 0.080, c + 0.080, 7.31, 7.36, m - 0.03, m + 0.03)
    for z in (6.40, 6.56):
        tube(FE, (-1.40, z, m), (-1.01, z, m), 0.012, seg=5)
    kit.lathe(FE, c + 0.02, m, 6.20, [(0.0, 0.095), (0.03, 0.088), (0.10, 0.062), (0.16, 0.048), (0.20, 0.018)], seg=10)
    tube(FE, (c + 0.02, 6.24, m), (c - 0.01, 5.80, m), 0.007, seg=4)


def resti():
    """i pilastrini rimasti in piedi sul tetto e il moncone di merlo."""
    def pil(x0, x1, z0, z1, d0, d1):
        m, r = (x0 + x1) / 2, (x1 - x0) / 4
        cima = [(m + r + r * math.cos(math.pi * i / 5), z1 - r + r * math.sin(math.pi * i / 5)) for i in range(6)] + [(m - r + r * math.cos(math.pi * i / 5), z1 - r + r * math.sin(math.pi * i / 5)) for i in range(6)]
        prisma(PI, [(x0, z0), (x1, z0)] + cima, d0, d1)
    pil(-0.20, 0.18, ZT - 0.05, 7.16, -0.42, -0.06)
    pil(-2.24, -1.90, ZT - 0.05, 7.02, -1.95, -1.60)
    pil(-0.66, -0.40, ZT - 0.05, 5.92, -0.30, -0.06)


def lato_strada():
    def primo(X, l):
        """dal gomito alla facciata: portale murato con la trabeazione."""
        box(PI, X(0), X(l), GIU, ZT - 0.05, -0.45, 0.0)
        box(ZO, X(0), X(l - 0.42), GIU, ZP, -0.1, 0.035)
        for a, b in ((0.30, 0.62), (1.62, 1.94)):          # stipiti
            box(PI, X(a), X(b), 0.6, 2.60, -0.1, 0.06)
            box(MO, X(a + 0.05), X(b - 0.05), 0.6, 2.55, -0.1, 0.085)
        scultura.anello(MO, rett(X(0.78), X(1.46), 0.5, 2.18), rett(X(0.66), X(1.58), 0.5, 2.30), [(0, -0.02), (0, 0.03), (1, 0.05), (1, -0.02)])
        box(NI, X(0.74), X(1.50), 0.6, 2.22, -0.1, 0.012)
        for z0, z1, s in ((2.60, 2.78, 0.09), (2.78, 2.84, 0.13), (2.84, 2.90, 0.17), (2.90, 3.08, 0.08), (3.08, 3.16, 0.14), (3.16, 3.26, 0.20)):
            box(MO, X(0.30 - s * 0.7), X(1.94 + s * 0.7), z0, z1, -0.1, s)
    fianco(K, F0, primo)

    def secondo(X, l):
        """dalla fine al gomito: lesena larga col capitello e il dado sopra."""
        box(PI, X(0), X(l), GIU, ZB, -0.45, 0.0)
        box(PI, X(0.0), X(1.35), GIU, 5.55, -0.1, 0.10)
        box(PI, X(0.62), X(1.35), 0.6, 5.55, -0.1, 0.14)
        box(PI, X(0.04), X(1.32), 5.80, 6.66, -0.35, 0.11)
        box(MO, X(0.0), X(1.36), 6.62, 6.70, -0.37, 0.14)
        for z0, z1, s in ((5.48, 5.56, 0.14), (5.56, 5.68, 0.20), (5.68, 5.82, 0.27)):
            box(MO, X(-0.02), X(1.35 + s - 0.08), z0, z1, -0.1, s)
        box(ZO, X(0.0), X(1.40), GIU, ZP + 0.02, -0.1, 0.175)
        box(ZO, X(1.40), X(l + 0.02), GIU, ZP + 0.02, -0.1, 0.035)
        box(CA, X(0.18), X(0.44), 2.56, 2.76, 0.0, 0.112)
    fianco(E, K, secondo)


def corpo():
    lastra(LS, [K, F0, F1, (2.22, -3.09)], ZT - 0.10, ZT)
    lastra(LS, [E, K, (2.22, -3.09), R1], ZB - 0.10, ZB)
    box(PI, K[0] + 0.05, 2.22, ZT - 0.1, ZB, -3.3, -3.09)
    fianco(F1, R1, lambda X, l: (box(PI, X(0), X(l), GIU, ZT - 0.02, -0.4, 0.0), box(PI, X(3.09), X(l), ZT - 0.1, ZB - 0.02, -0.4, 0.0)))
    fianco(R1, E, lambda X, l: box(PI, X(0), X(l), GIU, ZB - 0.02, -0.4, 0.0))


def masse():
    def f():
        lastra(PI, [(-W - 0.06, 0.06), (W, 0.06), (W, -3.09), (K[0] - 0.03, -3.09)], GIU, ZT)
        lastra(PI, [K, (W, -3.09), R1, E], GIU, ZB)
        fianco(E, K, lambda X, l: box(PI, X(0), X(1.4), GIU, 6.66, -0.2, 0.14))
        box(PI, -1.72, -0.68, ZT, 7.0, -0.44, -0.06)
        box(PI, -0.20, 0.18, ZT, 7.1, -0.42, -0.06)
        box(PI, -2.24, -1.90, ZT, 7.0, -1.95, -1.60)
        box(PI, -0.58, 0.50, GIU, 0.10, -0.2, 0.06)
    solo_urto(f)


def pietra(nome, seme, chiaro, quanto):
    """pietra viva macchiata: fondo bruno e croste chiare di calce, a chiazze fitte."""
    n, rng = 256, np.random.default_rng(seme)

    def macchie(celle):
        a = rng.uniform(-1, 1, (celle, celle))
        k = n // celle
        i = np.arange(n) / k
        i0, t = i.astype(int) % celle, i % 1
        t = t * t * (3 - 2 * t)
        r = lambda m: m[i0] * (1 - t)[:, None] + m[(i0 + 1) % celle] * t[:, None]
        return r(r(a).T).T
    m = 0.75 * macchie(64) + 0.45 * macchie(128) + 0.12 * macchie(16) + 0.18 * macchie(4) + 0.25 * rng.uniform(-1, 1, (n, n))
    q = 0.75 * np.clip((m - quanto) * 2.2, 0, 1)[..., None]
    t = np.array(kit.COLORS[nome]) * (1 + 0.14 * macchie(16) + 0.08 * macchie(4) + rng.uniform(-0.05, 0.05, (n, n)))[..., None]
    return t * (1 - q) + np.array(chiaro) * q


def immagine(nome, t):
    h, w = t.shape[:2]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, w, h)
    img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw = os.path.join(kit.HERE, "textures", "corsano_sr_" + nome.split("_", 1)[1] + ".png")
    img.file_format = "PNG"
    img.save()
    return img


def main():
    if bpy.data.objects.get(ID) is None and "pianta" not in bpy.context.scene:
        sys.exit("manca la pianta: rifai il .blend con Tools/blender_landmark.py -- crea " + ID)
    bpy.context.scene["pianta"] = 1
    bozza = "bozza" in sys.argv
    kit.start()
    kit.set_frame(A, B_)
    sol = scultura.collisioni_inizio()
    sol(False)
    facciata()
    porta()
    vela()
    resti()
    lato_strada()
    corpo()
    masse()
    in_scala = lambda vs: [(x * SCALA, -2.5 + (y + 2.5) * SCALA, z * SCALA) for x, y, z in vs]
    for m, (vs, _) in kit.parts.items():
        vs[:] = in_scala(vs)
    scultura._COLL["v"][:] = in_scala(scultura._COLL["v"])
    ob = kit.build(ID)
    ob["lod1_min"] = 0.20
    ob["lod1_fermi"] = ",".join((PI, ZO, NI, LS))
    ob["lod1_via"] = FE
    if not bozza:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    scultura.collisioni_fine(ID + "_collisioni")
    rumore = lambda v, r=0.004: ("rumore", 128, v, r)
    img = scultura.pietre_texture("corsano_sr_", 1714, {
        ZO: rumore(0.05, 0.003), CO: rumore(0.05, 0.0), MB: rumore(0.04, 0.0), LE: rumore(0.10, 0.0), BU: rumore(0.04, 0.0), FE: rumore(0.10, 0.0), LS: ("conci", 128, 6, 5, 0.06, 0.88, 0.10), CA: rumore(0.04, 0.0)})
    img[PI], img[MO], img[NI] = immagine(PI, pietra(PI, 1, (0.830, 0.800, 0.740), 0.05)), immagine(MO, pietra(MO, 2, (0.470, 0.430, 0.365), 0.30)), immagine(NI, pietra(NI, 3, (0.800, 0.760, 0.660), 0.25))
    scultura.vesti(ob, img)
    print(f"{ID}: {kit.triangles()} triangoli")
    kit.save()


if __name__ == "__main__":
    main()
