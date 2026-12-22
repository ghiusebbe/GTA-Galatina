"""Ricetta: Apetta 50 (id 600 nel gioco), fatta con l'officina nel formato della serie.

Proporzioni dal disegno in proiezione ortogonale dell'Ape 50 a cassone (fianco, fronte, sopra, retro) mandato
dall'utente (resta fuori dal repo). Coincidenza delle sagome col disegno: fianco 95%, fronte 97%, sopra 97%.
Schede tecniche guardate (discordanti; il disegno a 2,53 m dà 1,35 m di altezza, come la tedesca):
- https://www.auto-motor-und-sport.de/marken-modelle/piaggio/ape/1-generation/technische-daten/ (altezza ~1,37 m)
- https://wide.piaggiogroup.com/en/articles/products/ape-50-euro-4-the-legend-is-updated/index.html (Ape 50 oggi)
- https://it.motor1.com/news/344575/cinquantanni-di-ape-50/ e https://en.wikipedia.org/wiki/Piaggio_Ape (storia)
Stimato: carreggiata dietro (1,04 m, dal fronte del disegno), gomme 100/90-10 -> raggio 0,20 m.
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

# muso della cabina quota per quota (y alle z), letto sul fianco del disegno e ripulito dai tremolii del tratto;
# sotto 0,6 m segue l'arco dietro la ruota (il parafango davanti è un pezzo a parte, vedi parafango())
MUSO = [(0.236, -0.80), (0.26, -0.83), (0.31, -0.86), (0.36, -0.90), (0.42, -0.94), (0.50, -0.975), (0.58, -0.99),
        (0.66, -0.988), (0.74, -0.984), (0.80, -0.972), (0.86, -0.952), (0.90, -0.926), (0.94, -0.899),
        (0.99, -0.862), (1.05, -0.824), (1.08, -0.8135), (1.2753, -0.6765), (1.3183, -0.6685), (1.3285, -0.6544),
        (1.3444, -0.6165), (1.3588, -0.5425), (1.3625, -0.49)]
# quote degli anelli della carrozzeria: fitte dove il fianco cambia (base del parabrezza, tetto)
Z_ANELLI = [0.237, 0.26, 0.31, 0.36, 0.42, 0.50, 0.58, 0.66, 0.74, 0.80, 0.86, 0.90, 0.94, 0.99, 1.08,
            1.20, 1.2753, 1.30, 1.318, 1.33, 1.345, 1.355, 1.361]
MEZZA_CABINA = 0.505
# solchi e modanature attorno alla cabina, come nelle auto della serie: listello sotto i vetri (cintura),
# solco sotto i fari che separa la fascia bassa
SOLCHI = [(0.555, 0.016, 0.009)]                               # quota, larghezza, profondità
LISTELLO = (0.865, 0.04, 0.014)                                 # quota, altezza, sporgenza (scuro, come la serie)
RILIEVI = [kit.solco(*s_) for s_ in SOLCHI] + [kit.modanatura(*LISTELLO)]                          # sotto la cintura il fronte del disegno mostra il cassone, più largo

# parafango davanti, sopra e sotto (z alle y), dal fianco del disegno
PARAF_SU = [(-1.268, 0.375), (-1.258, 0.43), (-1.235, 0.462), (-1.209, 0.484), (-1.149, 0.517), (-1.046, 0.549),
            (-1.0, 0.585), (-0.95, 0.60)]
PARAF_GIU = [(-1.268, 0.36), (-1.233, 0.351), (-1.194, 0.354), (-1.137, 0.389), (-1.079, 0.408), (-1.015, 0.41),
             (-0.95, 0.40)]

# fiancata sotto il cassone (y, z): dritta a 0,356 m, poi scende verso la cabina
FIANCATA = [(0.66, 0.49), (0.66, 0.356), (0.098, 0.356), (-0.150, 0.218), (-0.150, 0.49)]

FARI = (0.316, 0.70, 0.052)                  # x, z, raggio del faro (dentro le "occhiaie")

# cassone
CASS_Y = (-0.14, L / 2)
CASS_X = 0.59
CASS_Z = (0.49, 0.52, 0.76)                  # sotto del pianale, sopra del pianale, bordo delle sponde


def cabina(off):
    bm = kit.scafo_ad_anelli(PROF, Z_ANELLI, muso=lambda z: kit.interpola(MUSO, z),
                             mezza_max=lambda z: MEZZA_CABINA, y_pianta=(-0.93, 0.0),
                             n_ang=4, n_av=4, n_lato=6, n_di=3, rilievi=RILIEVI)
    for f in bm.faces:                                   # fondo dei solchi scuro, come le fessure degli sportelli
        zc = f.calc_center_median().z
        if any(abs(zc - zs_) < la / 4 for zs_, la, _ in SOLCHI) or abs(zc - LISTELLO[0]) < LISTELLO[1] / 2 - 0.002:
            f.material_index = 1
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
        facce = kit.scatola(bm, *sorted((x - 0.012 * s, x + 0.004 * s)), Y_MONTANTE - 0.012, Y_MONTANTE + 0.012,
                            Z_VETRI[0], Z_VETRI[1])
        for f in facce:
            f.material_index = 1
        for v in {v for f in facce for v in f.verts}:     # segue l'inclinazione del vetro, se no sparisce a metà
            v.co.x += (SG.mezza(v.co.z, Y_MONTANTE) - SG.mezza(1.1, Y_MONTANTE)) * s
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
    """Parafango davanti (il "becco" sopra la ruota), parafanghi dietro e forcella."""
    # parafango davanti: una sezione ogni pochi cm dalla punta fin dentro la cabina; sopra e sotto dal fianco del
    # disegno (PARAF_SU / PARAF_GIU), larghezza dalla sagoma "sopra"
    anelli = []
    n = 14
    for i in range(n + 1):
        y = PARAF_SU[0][0] + (PARAF_SU[-1][0] - PARAF_SU[0][0]) * (1 - math.cos(math.pi * i / n)) / 2
        su, giu = kit.interpola(PARAF_SU, y), kit.interpola(PARAF_GIU, y)
        w = max(0.05, min(0.22, max(abs(v) for v in kit._tagli(PROF["sopra"], 1, y, 0))))
        sm = min(0.04, (su - giu) * 0.45, w * 0.45)
        sez = [(w, giu), (w, su - sm), (w - sm * 0.3, su - sm * 0.3), (w - sm, su),
               (-(w - sm), su), (-(w - sm * 0.3), su - sm * 0.3), (-w, su - sm), (-w, giu)]
        anelli.append([(x, y, z) for x, z in sez])
    bf = kit.loft(anelli)
    kit.uv_scatola(bf, bf.faces)
    o = off.oggetto("Body_Fender_Front", bf, off.m("corpo"))
    kit.liscia(o, 50)
    # parafanghi dietro: arco sopra ogni ruota, sotto il cassone
    bp = bmesh.new()
    rr = R + 0.085                                       # dal disegno: arco esterno a 0,285 m dal mozzo
    for s in (1, -1):
        prof = [(-0.075, -0.07), (-0.075, 0.0), (0.075, 0.0), (0.075, -0.07)]
        anelli = []
        for i in range(13):
            t = math.radians(5 + 170 * i / 12)
            cy_, cz_ = Y_RUOTA_DI - math.cos(t) * rr, R + math.sin(t) * rr
            ny, nz = -math.cos(t), math.sin(t)
            anelli.append([bp.verts.new((s * X_RUOTA_DI + x, cy_ + ny * d, cz_ + nz * d)) for x, d in prof])
        for a, b in zip(anelli, anelli[1:]):
            for k in range(len(prof) - 1):
                bp.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bp, faces=bp.faces)
    # fiancate sotto il cassone, fra parafango e cabina (coprono il motore; dal fianco del disegno)
    for s in (1, -1):
        kit._prisma(bp, FIANCATA, 0, *sorted((s * 0.445, s * 0.465)))
    kit.uv_scatola(bp, bp.faces)
    o = off.oggetto("Body_Fenders_Rear", bp, off.m("corpo"))
    kit.liscia(o)
    # forcella e ammortizzatori
    cy, cz = Y_RUOTA_AV, R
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
    kit.scatola(bm, -x, x, y0, y0 + t, zp, zb + 0.022, smusso=0.004)             # sponda davanti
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
    kit.scatola(bm, -0.22, 0.22, -0.05, 0.40, 0.37, 0.48, smusso=0.02)                       # motore
    kit.scatola(bm, -0.40, 0.40, -0.90, -0.17, 0.24, 0.27)                                  # pianale cabina
    kit.scatola(bm, -0.19, 0.19, -0.16, -0.15, 0.05, 0.25)                                  # paraspruzzi
    for s in (1, -1):                                                                        # paraspruzzi dietro
        kit.scatola(bm, s * X_RUOTA_DI - 0.07, s * X_RUOTA_DI + 0.07, 0.895, 0.905, 0.08, 0.31)
    kit.tubo(bm, (-0.20, 0.30, 0.38), (-0.36, 0.88, 0.39), 0.02)                             # scarico
    kit.tubo(bm, (-0.36, 0.88, 0.39), (-0.36, 1.24, 0.39), 0.068, seg=12)                    # silenziatore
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
        y = kit.interpola(MUSO, zf) + 0.03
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
    kit.tubo(bt, (-0.02, kit.interpola(MUSO, za) - 0.012, za), (0.16, kit.interpola(MUSO, zb) - 0.012, zb), 0.007,
             seg=5)
    # la "cravatta" in mezzo al muso: listello verticale scuro con le feritoie (presa d'aria del clacson)
    yc = kit.interpola(MUSO, 0.73)
    kit.scatola(bt, -0.05, 0.05, yc - 0.006, yc + 0.03, 0.62, 0.84, smusso=0.005)
    for zf in (0.67, 0.71, 0.75, 0.79):
        kit.scatola(bt, -0.035, 0.035, yc - 0.009, yc - 0.004, zf - 0.008, zf + 0.008)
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
