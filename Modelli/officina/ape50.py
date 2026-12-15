"""Ricetta: Apetta 50 classica anni '70-'80 (id 600 nel gioco), fatta con l'officina nel formato della serie.

Misure vere dell'Ape 50 a cassone: lunga 2,53 m, larga 1,20 m, alta 1,62 m; ruote da 10" (raggio 0,22 m).
Muso verso -Y, sinistra = +X, terra a z = 0.
Uso: blender -b --python Modelli/officina/ape50.py      (scrive Modelli/veicoli_esterni/ape50_officina.zip)
poi: blender -b --python Modelli/veicoli_esterni.py -- 600
"""
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                   # noqa: E402
from kit import interpola                    # noqa: E402

L = 2.53
R = 0.22                                     # raggio ruote
Y_RUOTA_AV, Y_RUOTA_DI, X_RUOTA_DI = -0.98, 0.62, 0.50

# ---- cabina: fette orizzontali (z) con pianta a rettangolo tondo -----------------------------------------
Z_VETRI = (1.04, 1.42)                       # finestrini: sotto e sopra
Z_FETTE = [0.46, 0.52, 0.60, 0.70, 0.80, 0.90, 0.98, 1.04, 1.12, 1.20, 1.28, 1.35, 1.42, 1.48, 1.53, 1.57,
           1.60, 1.62]
Y_DAVANTI = [(0.46, -1.15), (0.55, -1.18), (0.80, -1.19), (0.95, -1.17), (1.04, -1.14), (1.42, -1.02),
             (1.50, -0.98), (1.57, -0.92), (1.62, -0.82)]
Y_DIETRO = [(0.46, -0.20), (1.50, -0.20), (1.58, -0.24), (1.62, -0.30)]
MEZZA_LARGHEZZA = [(0.46, 0.50), (0.62, 0.555), (1.04, 0.56), (1.42, 0.535), (1.52, 0.51), (1.58, 0.47),
                   (1.62, 0.38)]
R_DAVANTI = [(0.46, 0.20), (1.04, 0.22), (1.42, 0.22), (1.62, 0.18)]
R_DIETRO = [(0.46, 0.06), (1.62, 0.08)]

# finestrini: fianco (y), parabrezza e lunotto (x, z)
Y_FIANCO = (-0.70, -0.30)
X_PARABREZZA = 0.40
LUNOTTO = (0.30, 1.12, 1.36)                 # mezza larghezza, z sotto, z sopra

# cassone
CASS_Y = (-0.14, L / 2)
CASS_X = 0.60
CASS_Z = (0.58, 0.62, 0.90)                  # sotto del pianale, sopra del pianale, bordo delle sponde


def cabina(off):
    fette = []
    for z in Z_FETTE:
        pts = kit.rettangolo_tondo(interpola(Y_DAVANTI, z), interpola(Y_DIETRO, z), interpola(MEZZA_LARGHEZZA, z),
                                   interpola(R_DAVANTI, z), interpola(R_DIETRO, z))
        fette.append((z, pts))
    bm = kit.guscio_a_fette(fette)
    z0, z1 = Z_VETRI
    zl0, zl1 = LUNOTTO[1], LUNOTTO[2]
    kit.taglia(bm, [((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)), ((0, 0, zl0), (0, 0, 1)),
                    ((0, 0, zl1), (0, 0, 1)), ((0, Y_FIANCO[0], 0), (0, 1, 0)), ((0, Y_FIANCO[1], 0), (0, 1, 0)),
                    ((X_PARABREZZA, 0, 0), (1, 0, 0)), ((-X_PARABREZZA, 0, 0), (1, 0, 0)),
                    ((LUNOTTO[0], 0, 0), (1, 0, 0)), ((-LUNOTTO[0], 0, 0), (1, 0, 0))])
    bm.normal_update()

    def c(f):
        return f.calc_center_median()
    finestre = {
        "Windshield": lambda f: z0 < c(f).z < z1 and abs(c(f).x) < X_PARABREZZA and f.normal.y < -0.45,
        "Glass_Driver": lambda f: z0 < c(f).z < z1 and Y_FIANCO[0] < c(f).y < Y_FIANCO[1] and f.normal.x > 0.7,
        "Glass_Passanger": lambda f: z0 < c(f).z < z1 and Y_FIANCO[0] < c(f).y < Y_FIANCO[1] and f.normal.x < -0.7,
        "Glass_Rear": lambda f: zl0 < c(f).z < zl1 and abs(c(f).x) < LUNOTTO[0] and f.normal.y > 0.7,
    }
    guarnizioni = []
    for nome, scelta in finestre.items():
        vetro, guarn = kit.apri_finestra(bm, scelta)
        off.oggetto(nome, vetro, off.m("vetro"))
        guarnizioni.append(guarn)
    # parete interna (si vede dai vetri) e pavimento
    bm.normal_update()
    interna = kit.parete_interna(bm)
    off.oggetto("Interior_Shell", interna, off.m("interni"))
    # guarnizioni nella carrozzeria (materiale 1): così seguono lo sportello quando si apre
    for g in guarnizioni:
        mappa = {}
        for f in g.faces:
            vs = []
            for v in f.verts:
                k = tuple(round(x, 5) for x in v.co)
                if k not in mappa:
                    mappa[k] = bm.verts.new(v.co)
                vs.append(mappa[k])
            nf = bm.faces.new(vs)
            nf.material_index = 1
        g.free()
    # maniglie degli sportelli
    for s in (1, -1):
        x = interpola(MEZZA_LARGHEZZA, 0.95) * s
        for f in kit.scatola(bm, *sorted((x, x + 0.018 * s)), -0.40, -0.31, 0.94, 0.965, smusso=0.004):
            f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o)
    return o


def parafango(off):
    """Parafango davanti: profilo a U girato attorno alla ruota (solo la parte fuori dalla cabina)."""
    bm = bmesh.new()
    cy, cz, rr = Y_RUOTA_AV, R, R + 0.05
    prof = [(-0.095, -0.035), (-0.095, 0.0), (-0.07, 0.022), (0.07, 0.022), (0.095, 0.0), (0.095, -0.035)]
    anelli = []
    for i in range(13):
        t = math.radians(8 + (125 - 8) * i / 12)          # 0 = davanti, 90 = sopra
        cy_, cz_ = cy - math.cos(t) * rr, cz + math.sin(t) * rr
        ny, nz = -math.cos(t), math.sin(t)                # verso fuori
        anelli.append([bm.verts.new((x, cy_ + ny * d, cz_ + nz * d)) for x, d in prof])
    for a, b in zip(anelli, anelli[1:]):
        for i in range(len(prof) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kit.uv_scatola(bm, bm.faces)
    o = off.oggetto("Body_Fender", bm, off.m("corpo"))
    kit.liscia(o)
    # forcella e ammortizzatori
    bs = bmesh.new()
    for s in (1, -1):
        kit.tubo(bs, (0.075 * s, cy, cz), (0.075 * s, cy + 0.06, cz + 0.34), 0.018)
    kit.tubo(bs, (0.09, cy, cz), (-0.09, cy, cz), 0.015)
    kit.tubo(bs, (0, cy + 0.06, cz + 0.30), (0, cy + 0.10, 0.62), 0.03)
    kit.uv_scatola(bs, bs.faces, 0.5)
    off.oggetto("Suspension_Front", bs, off.m("sotto"))


def cassone(off):
    bm = bmesh.new()
    y0, y1 = CASS_Y
    zs, zp, zb = CASS_Z
    x = CASS_X
    t = 0.022
    kit.scatola(bm, -x, x, y0, y1, zs, zp, smusso=0.006)                       # pianale
    for s in (1, -1):                                                           # sponde laterali
        kit.scatola(bm, *sorted((s * x, s * (x - t))), y0, y1, zp, zb, smusso=0.004)
        for zr in (zp + 0.09, zp + 0.18):                                       # nervature
            kit.scatola(bm, *sorted((s * x, s * (x + 0.008))), y0 + 0.04, y1 - 0.04, zr - 0.012, zr + 0.012,
                        smusso=0.003)
        kit.scatola(bm, *sorted((s * (x + 0.012), s * (x - t - 0.005))), y0, y1, zb, zb + 0.022, smusso=0.005)
    kit.scatola(bm, -x, x, y0, y0 + t, zp, zb + 0.10, smusso=0.004)              # sponda davanti, più alta
    kit.scatola(bm, -x, x, y1 - t, y1, zp, zb, smusso=0.004)                    # sponda dietro (ribaltabile)
    for zr in (zp + 0.09, zp + 0.18):
        kit.scatola(bm, -x + 0.04, x - 0.04, y1, y1 + 0.008, zr - 0.012, zr + 0.012, smusso=0.003)
    for s in (1, -1):                                                           # cerniere e ganci
        kit.scatola(bm, s * 0.35 - 0.03, s * 0.35 + 0.03, y1 - 0.005, y1 + 0.02, zp - 0.01, zp + 0.03)
        kit.scatola(bm, *sorted((s * (x - 0.01), s * (x + 0.02))), y1 - 0.05, y1 - 0.01, zb - 0.06, zb - 0.01)
    kit.uv_scatola(bm, bm.faces)
    o = off.oggetto("Body_Bed", bm, off.m("corpo"))
    kit.liscia(o)


def sotto(off):
    bm = bmesh.new()
    for s in (1, -1):
        kit.scatola(bm, s * 0.26 - 0.03, s * 0.26 + 0.03, -1.0, 1.15, 0.44, 0.50)          # longheroni
        kit.scatola(bm, s * 0.40 - 0.03, s * 0.40 + 0.03, Y_RUOTA_DI - 0.30, Y_RUOTA_DI + 0.30, R + 0.07,
                    R + 0.10)                                                               # balestre
    kit.scatola(bm, -0.22, 0.22, -0.05, 0.42, 0.24, 0.56, smusso=0.02)                       # motore
    kit.tubo(bm, (0.15, 0.40, 0.28), (0.30, 1.10, 0.26), 0.022)                              # scarico
    kit.uv_scatola(bm, bm.faces, 0.5)
    off.oggetto("Bottom_Chassis", bm, off.m("sotto"))
    bs = bmesh.new()
    kit.tubo(bs, (X_RUOTA_DI - 0.04, Y_RUOTA_DI, R), (-X_RUOTA_DI + 0.04, Y_RUOTA_DI, R), 0.035)
    kit.uv_scatola(bs, bs.faces, 0.5)
    off.oggetto("Suspension_Rear", bs, off.m("sotto"))


def luci(off):
    zf = 0.80
    yf = interpola(Y_DAVANTI, zf)
    bm = bmesh.new()
    vs = kit.disco(bm, (0, yf - 0.012, zf), (0, -1, 0.12), 0.085, seg=18, spessore=0.03)
    davanti = [f for f in {f for v in vs for f in v.link_faces} if f.normal.y < -0.9]
    kit.uv_piano(bm, davanti, (1, 0, 0), (0, 0.12, 1), kit.rett_luce("faro_tondo"))
    for s in (1, -1):                                                          # frecce tonde sotto il parabrezza
        z = 0.98
        x = 0.33 * s
        y = interpola(Y_DAVANTI, z)
        vs = kit.disco(bm, (x, y - 0.012, z), (0.35 * s, -1, 0), 0.034, seg=12, spessore=0.03)
        fr = [f for f in {f for v in vs for f in v.link_faces} if f.normal.y < -0.8]
        kit.uv_piano(bm, fr, (1, 0, 0), (0, 0, 1), kit.rett_luce("freccia_tonda"))
    off.oggetto("Headlights", bm, off.m("luci"))
    # cornice cromata del faro (vernice: sul muso dell'Ape è dello stesso colore)
    bc = bmesh.new()
    kit.disco(bc, (0, yf + 0.004, zf), (0, -1, 0.12), 0.104, seg=18, spessore=0.03)
    kit.uv_scatola(bc, bc.faces)
    o = off.oggetto("Body_Headlight_Ring", bc, off.m("corpo"))
    kit.liscia(o)
    # fanalini dietro, sotto gli angoli del cassone
    bt = bmesh.new()
    for s in (1, -1):
        fs = kit.scatola(bt, s * 0.40 - 0.09, s * 0.40 + 0.09, L / 2 - 0.03, L / 2 + 0.005, 0.47, 0.545,
                         smusso=0.006)
        bt.normal_update()
        dietro = [f for f in fs if f.normal.y > 0.9]
        kit.uv_piano(bt, dietro, (-1, 0, 0), (0, 0, 1), kit.rett_luce("fanale_rettangolare"))
    off.oggetto("Taillights", bt, off.m("luci"))
    bp = bmesh.new()
    kit.scatola(bp, -0.13, 0.13, L / 2 - 0.02, L / 2 + 0.004, 0.43, 0.56)
    off.oggetto("Numberplate_Rear", bp, off.m("targa"))


def interni(off):
    bm = bmesh.new()
    kit.scatola(bm, -0.42, 0.42, -0.52, -0.24, 0.46, 0.78, smusso=0.03)        # panca
    kit.scatola(bm, -0.42, 0.42, -0.30, -0.22, 0.78, 1.18, smusso=0.03)        # schienale
    kit.scatola(bm, -0.45, 0.45, -1.10, -0.98, 0.90, 1.02, smusso=0.02)        # cruscotto
    kit.tubo(bm, (0, -1.05, 0.62), (0, -0.82, 1.10), 0.022)                    # piantone
    kit.tubo(bm, (-0.30, -0.80, 1.12), (0.30, -0.80, 1.12), 0.016)             # manubrio
    for s in (1, -1):
        kit.tubo(bm, (0.30 * s, -0.80, 1.12), (0.36 * s, -0.76, 1.12), 0.022)  # manopole
    kit.uv_scatola(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))
    # specchietti e tergicristallo
    bt = bmesh.new()
    for s in (1, -1):
        a = (0.53 * s, -0.95, 1.08)
        b = (0.62 * s, -1.02, 1.20)
        kit.tubo(bt, a, b, 0.008, seg=6)
        kit.scatola(bt, *sorted((0.58 * s, 0.68 * s)), -1.04, -1.01, 1.17, 1.26, smusso=0.01)
    kit.tubo(bt, (-0.02, -1.155, 1.05), (0.20, -1.06, 1.33), 0.007, seg=5)            # tergicristallo
    # la "cravatta" sul muso: listello scuro con le prese d'aria, sotto il parabrezza
    yc = interpola(Y_DAVANTI, 0.97)
    kit.scatola(bt, -0.09, 0.09, yc - 0.012, yc + 0.02, 0.90, 1.00, smusso=0.006)
    for zf in (0.92, 0.95, 0.98):
        kit.scatola(bt, -0.07, 0.07, yc - 0.016, yc - 0.010, zf - 0.006, zf + 0.006)
    kit.uv_scatola(bt, bt.faces, 0.5)
    off.oggetto("Trim_Mirrors", bt, off.m("sotto"))


def main():
    off = kit.Officina("Ape50")
    cabina(off)
    parafango(off)
    cassone(off)
    sotto(off)
    luci(off)
    interni(off)
    off.ruota("Wheel_FL", (0, Y_RUOTA_AV, R), R, 0.12, fuori=1)
    off.ruota("Wheel_RL", (X_RUOTA_DI, Y_RUOTA_DI, R), R, 0.12, fuori=1)
    off.ruota("Wheel_RR", (-X_RUOTA_DI, Y_RUOTA_DI, R), R, 0.12, fuori=-1)
    off.esporta_zip("ape50_officina.zip")


if __name__ == "__main__":
    main()
