"""Ricetta: Apetta 50 (id 600 nel gioco), fatta con l'officina nel formato della serie.

Proporzioni dal disegno in proiezione ortogonale dell'Ape 50 a cassone (fianco, fronte, sopra, retro).
Muso verso -Y, sinistra = +X, terra a z = 0.
Uso: blender -b --python Modelli/officina/ape50.py      (scrive Modelli/veicoli_esterni/ape50_officina.zip)
poi: blender -b --python Modelli/veicoli_esterni.py -- 600
"""
import json
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit                                   # noqa: E402

# Tutto dal disegno in proiezione ortogonale (fianco, fronte, sopra, retro) che ha mandato l'utente.
# La cabina è la parte comune alle tre sagome (ape50_sagome.json, fatto con Tools/sagome_da_proiezioni.py);
# il resto (vetri, fari, ruote, cassone) è misurato sullo stesso disegno, scala 436 px/m (lunghezza 2,53 m).
PROF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ape50_sagome.json")))
SG = kit.Sagome(PROF)
L = 2.53
R = 0.20                                     # raggio ruote
Y_RUOTA_AV, Y_RUOTA_DI, X_RUOTA_DI = -1.04, 0.66, 0.52

Z_VETRI = (0.92, 1.27)                       # finestrini dello sportello: sotto e sopra
Z_PARABREZZA = (0.92, 1.26)
Y_FIANCO = (-0.565, -0.225)
Y_MONTANTE = -0.428                          # montante fra i due vetri dello sportello
X_PARABREZZA = 0.37
LUNOTTO = (0.20, 1.08, 1.20)                 # mezza larghezza, z sotto, z sopra

FARI = (0.316, 0.70, 0.052)                  # x, z, raggio del faro (dentro le "occhiaie")

# cassone
CASS_Y = (-0.12, L / 2)
CASS_X = 0.59
CASS_Z = (0.49, 0.52, 0.76)                  # sotto del pianale, sopra del pianale, bordo delle sponde


def cabina(off):
    bm = kit.scafo_da_sagome(PROF)
    z0, z1 = Z_VETRI
    zp0, zp1 = Z_PARABREZZA
    zl0, zl1 = LUNOTTO[1], LUNOTTO[2]
    kit.taglia(bm, [((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)), ((0, 0, zl0), (0, 0, 1)),
                    ((0, 0, zp0), (0, 0, 1)), ((0, 0, zp1), (0, 0, 1)),
                    ((0, 0, zl1), (0, 0, 1)), ((0, Y_FIANCO[0], 0), (0, 1, 0)), ((0, Y_FIANCO[1], 0), (0, 1, 0)),
                    ((X_PARABREZZA, 0, 0), (1, 0, 0)), ((-X_PARABREZZA, 0, 0), (1, 0, 0)),
                    ((LUNOTTO[0], 0, 0), (1, 0, 0)), ((-LUNOTTO[0], 0, 0), (1, 0, 0))])
    bm.normal_update()

    def c(f):
        return f.calc_center_median()
    finestre = {
        "Windshield": lambda f: zp0 < c(f).z < zp1 and abs(c(f).x) < X_PARABREZZA and f.normal.y < -0.45,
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
            if len(set(vs)) < len(vs):                    # bordo cortissimo: la striscia è schiacciata
                continue
            nf = bm.faces.new(vs)
            nf.material_index = 1
        g.free()
    # montante fra i due vetri e maniglie degli sportelli
    for s in (1, -1):
        x = SG.mezza(1.1, Y_MONTANTE) * s
        for f in kit.scatola(bm, *sorted((x - 0.012 * s, x + 0.004 * s)), Y_MONTANTE - 0.012, Y_MONTANTE + 0.012,
                             Z_VETRI[0], Z_VETRI[1]):
            f.material_index = 1
    for s in (1, -1):
        x = SG.mezza(0.85, -0.31) * s
        for f in kit.scatola(bm, *sorted((x, x + 0.018 * s)), -0.35, -0.27, 0.835, 0.855, smusso=0.004):
            f.material_index = 1
    kit.uv_scatola(bm, [f for f in bm.faces if f.material_index == 0])
    kit.uv_punto(bm, [f for f in bm.faces if f.material_index == 1])
    o = off.oggetto("Body", bm, off.m("corpo"), off.m("fessura"))
    kit.liscia(o, 55)
    return o


def parafango(off):
    """Parafanghi dietro e forcella davanti (il "becco" sopra la ruota è già nella carrozzeria)."""
    # parafanghi dietro: arco sopra ogni ruota, sotto il cassone
    bp = bmesh.new()
    rr = R + 0.045
    for s in (1, -1):
        prof = [(-0.075, -0.02), (-0.075, 0.0), (0.075, 0.0), (0.075, -0.02)]
        anelli = []
        for i in range(11):
            t = math.radians(15 + 150 * i / 10)
            cy_, cz_ = Y_RUOTA_DI - math.cos(t) * rr, R + math.sin(t) * rr
            ny, nz = -math.cos(t), math.sin(t)
            anelli.append([bp.verts.new((s * X_RUOTA_DI + x, cy_ + ny * d, cz_ + nz * d)) for x, d in prof])
        for a, b in zip(anelli, anelli[1:]):
            for k in range(len(prof) - 1):
                bp.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bp, faces=bp.faces)
    kit.uv_scatola(bp, bp.faces)
    o = off.oggetto("Body_Fenders_Rear", bp, off.m("corpo"))
    kit.liscia(o)
    cy, cz = Y_RUOTA_AV, R
    # forcella e ammortizzatori
    bs = bmesh.new()
    for s in (1, -1):
        kit.tubo(bs, (0.075 * s, cy, cz), (0.075 * s, cy + 0.03, 0.47), 0.02)
    kit.tubo(bs, (0.09, cy, cz), (-0.09, cy, cz), 0.015)
    kit.scatola(bs, -0.09, 0.09, cy - 0.01, cy + 0.07, 0.44, 0.50, smusso=0.01)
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
        kit.scatola(bm, s * 0.26 - 0.03, s * 0.26 + 0.03, -0.80, 1.20, 0.44, 0.50)         # longheroni
        kit.scatola(bm, s * 0.40 - 0.03, s * 0.40 + 0.03, Y_RUOTA_DI - 0.30, Y_RUOTA_DI + 0.30, R + 0.07,
                    R + 0.10)                                                               # balestre
    kit.scatola(bm, -0.22, 0.22, -0.05, 0.42, 0.22, 0.50, smusso=0.02)                       # motore
    kit.scatola(bm, -0.40, 0.40, -0.90, -0.17, 0.24, 0.27)                                  # pianale cabina
    kit.scatola(bm, -0.19, 0.19, -0.16, -0.15, 0.05, 0.25)                                  # paraspruzzi
    kit.tubo(bm, (0.15, 0.40, 0.28), (0.30, 1.10, 0.26), 0.022)                              # scarico
    kit.uv_scatola(bm, bm.faces, 0.5)
    off.oggetto("Bottom_Chassis", bm, off.m("sotto"))
    bs = bmesh.new()
    kit.tubo(bs, (X_RUOTA_DI - 0.04, Y_RUOTA_DI, R), (-X_RUOTA_DI + 0.04, Y_RUOTA_DI, R), 0.035)
    kit.uv_scatola(bs, bs.faces, 0.5)
    off.oggetto("Suspension_Rear", bs, off.m("sotto"))


def luci(off):
    """Fari tondi negli angoli del muso, dentro due occhiaie in rilievo; "cravatta" in mezzo."""
    xf, zf, rf = FARI
    bm = bmesh.new()
    bo = bmesh.new()
    for s in (1, -1):
        y = SG.muso(zf) - 0.012
        xl = SG.mezza(zf, y + 0.1) - 0.005
        kit.scatola(bo, *sorted((s * (xf - 0.11), s * xl)), y - 0.035, y + 0.17, zf - 0.10, zf + 0.10,
                    smusso=0.03)                                                   # occhiaia, gira sul fianco
        vs = kit.disco(bm, (s * xf, y - 0.04, zf), (0.15 * s, -1, 0), rf, seg=16, spessore=0.02)
        av = [f for f in {f for v in vs for f in v.link_faces} if f.normal.y < -0.9]
        kit.uv_piano(bm, av, (1, 0, 0), (0, 0, 1), kit.rett_luce("faro_tondo"))
        vs = kit.disco(bm, (s * (xf + 0.075), y - 0.04, zf - 0.05), (0.3 * s, -1, 0), 0.02, seg=10,
                       spessore=0.015)                                             # freccia
        av = [f for f in {f for v in vs for f in v.link_faces} if f.normal.y < -0.8]
        kit.uv_piano(bm, av, (1, 0, 0), (0, 0, 1), kit.rett_luce("freccia_tonda"))
    off.oggetto("Headlights", bm, off.m("luci"))
    kit.uv_scatola(bo, bo.faces)
    o = off.oggetto("Body_Headlight_Pods", bo, off.m("corpo"))
    kit.liscia(o)
    # fanalini dietro, sotto gli angoli del cassone
    bt = bmesh.new()
    for s in (1, -1):
        fs = kit.scatola(bt, s * 0.50 - 0.07, s * 0.50 + 0.07, L / 2 - 0.10, L / 2 - 0.07, 0.44, 0.50,
                         smusso=0.006)
        bt.normal_update()
        dietro = [f for f in fs if f.normal.y > 0.9]
        kit.uv_piano(bt, dietro, (-1, 0, 0), (0, 0, 1), kit.rett_luce("fanale_rettangolare"))
    off.oggetto("Taillights", bt, off.m("luci"))
    bp = bmesh.new()
    kit.scatola(bp, -0.13, 0.13, L / 2 - 0.10, L / 2 - 0.08, 0.36, 0.49)
    off.oggetto("Numberplate_Rear", bp, off.m("targa"))


def interni(off):
    bm = bmesh.new()
    kit.scatola(bm, -0.42, 0.42, -0.46, -0.20, 0.30, 0.58, smusso=0.03)        # panca
    kit.scatola(bm, -0.42, 0.42, -0.26, -0.19, 0.58, 0.98, smusso=0.03)        # schienale
    kit.scatola(bm, -0.40, 0.40, -0.90, -0.80, 0.76, 0.86, smusso=0.02)        # cruscotto
    kit.tubo(bm, (0, -0.98, 0.45), (0, -0.74, 0.92), 0.022)                    # piantone
    kit.tubo(bm, (-0.30, -0.72, 0.94), (0.30, -0.72, 0.94), 0.016)             # manubrio
    for s in (1, -1):
        kit.tubo(bm, (0.30 * s, -0.72, 0.94), (0.36 * s, -0.68, 0.94), 0.022)  # manopole
    kit.uv_scatola(bm, bm.faces)
    off.oggetto("Interior", bm, off.m("interni"))
    # specchietti e tergicristallo
    bt = bmesh.new()
    for s in (1, -1):
        a = (SG.mezza(0.91, -0.70) * s, -0.70, 0.91)
        b = (0.60 * s, -0.65, 0.96)
        kit.tubo(bt, a, b, 0.008, seg=6)
        kit.scatola(bt, *sorted((0.595 * s, 0.655 * s)), -0.665, -0.64, 0.92, 1.04, smusso=0.012)
    za, zb = 0.94, 1.17                                                                 # tergicristallo
    kit.tubo(bt, (-0.02, SG.muso(za) - 0.012, za), (0.16, SG.muso(zb) - 0.012, zb), 0.007, seg=5)
    # la "cravatta" in mezzo al muso: listello verticale scuro con le feritoie (presa d'aria del clacson)
    yc = SG.muso(0.73)
    kit.scatola(bt, -0.05, 0.05, yc - 0.015, yc + 0.02, 0.62, 0.84, smusso=0.008)
    for zf in (0.67, 0.71, 0.75, 0.79):
        kit.scatola(bt, -0.035, 0.035, yc - 0.019, yc - 0.013, zf - 0.008, zf + 0.008)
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
