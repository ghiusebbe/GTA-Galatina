"""
Monumenti salentini e luoghi della storia ad alto dettaglio (pipeline kit.py + arredi CC0 di Poly Haven):
- lecce_porta_napoli  : Porta Napoli / Arco di Trionfo (Lecce, 1548) — allineata alla sagoma OSM reale
- lecce_santoronzo    : Colonna di Sant'Oronzo (Piazza Sant'Oronzo, Lecce)
- galatina_casa_nonna : Casa di nonna Tetta (casa a corte salentina, Galatina)
- leuca_faro          : Faro di Santa Maria di Leuca (1866, 48 m) — allineato alla sagoma OSM reale
- masseria_li_ragni   : Masseria Li Ragni (masseria fortificata salentina con torre colombaia e corte)
- galatina_villa      : Piazza Fortunato Cesari (Villetta di Galatina: giardino con stele all'aviatore, viali e giochi)

Uso:
    blender -b --python Tools/blender_landmark.py -- crea <id>       (una volta sola)
    blender -b Modelli/<id>.blend --python Modelli/monumenti.py
    blender -b Modelli/<id>.blend --python Tools/blender_landmark.py -- esporta

Riferimenti fotografici (solo per guardare, non ridistribuiti):
- Porta Napoli (Lecce):
  * Wikimedia Commons "File:Porta Napoli, Lecce.jpg" (Bernard Gagnon, CC0)
  * Wikimedia Commons "File:Lecce - Porta Napoli - Pediment.jpg" (Benjamin Smith, CC BY-SA 4.0)
- Colonna di Sant'Oronzo (Lecce):
  * elenco, misure e stime in Tools/sorgenti/lecce_santoronzo/LEGGIMI.md
- Guglia di Raimondello (Soleto):
  * Wikimedia Commons "File:Soleto - Guglia di Raimondello.JPG", "File:Soleto Guglia di Raimondello.JPG"
    (Freddyballo, CC BY-SA 3.0)
- Faro di Santa Maria di Leuca:
  * Wikimedia Commons "File:Faro di Santa Maria di Leuca 01.jpg", "...02.jpg" (Bernard Gagnon, CC0)
  * Wikimedia Commons "File:Santa Maria di Leuca Faro-3179.jpg" (Isiwal, CC BY-SA 4.0)
- Stazione di Galatina:
  * Wikimedia Commons "File:Galatina, stazione (1).jpg", "File:Galatina, stazione (2).jpg" (Palickap, CC BY-SA 4.0)
- Piazza Fortunato Cesari (Galatina):
  * Wikimedia Commons "File:Inaugurazione della lapide commemorativa intitolata al S.Ten Pilota M.O.V.M. Fortunato Cesari - p.zza F. Cesari - Galatina.jpg" (Pierorusso72, CC BY-SA 4.0)
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import scultura  # noqa: E402
from kit import box, prism, wedge, slab, disc, half_disc, arch_band, lathe, cyl, ball, tube  # noqa: E402


# ---- helper architettonici riutilizzabili -------------------------------------------
def corinthian_capital(x, d, z0, h, r_bot, r_top, mat="pietra", seg=12):
    """Capitello corinzio stilizzato: campana, due ordini di foglie d'acanto, 4 volute angolari e abaco."""
    lathe(mat, x, d, z0, [
        (0.0, r_bot * 1.12), (0.08 * h, r_bot * 1.02),
        (0.45 * h, r_bot * 1.12), (0.82 * h, r_top * 0.92), (0.88 * h, r_top * 1.02)
    ], seg=seg)
    # due giri di foglie d'acanto
    for ring, (zr, n, rad, lh) in enumerate(((0.12 * h, 8, r_bot * 1.08, 0.36 * h),
                                             (0.42 * h, 8, r_bot * 1.18, 0.40 * h))):
        off = ring * (math.pi / n)
        for i in range(n):
            a = 2 * math.pi * i / n + off
            ca, sa = math.cos(a), math.sin(a)
            p0 = (x + ca * rad, z0 + zr, d + sa * rad)
            p1 = (x + ca * (rad + 0.14 * h), z0 + zr + lh, d + sa * (rad + 0.14 * h))
            tube(mat, p0, p1, 0.10 * h, 0.04 * h, 5)
    # 4 volute agli angoli
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        ca, sa = math.cos(a), math.sin(a)
        vx, vd = x + ca * r_top * 1.12, d + sa * r_top * 1.12
        ball(mat, vx, z0 + 0.78 * h, vd, 0.13 * h, 7)
    # abaco modanato
    w = r_top * 1.18
    box(mat, x - w * 0.92, x + w * 0.92, z0 + 0.84 * h, z0 + 0.92 * h, d - w * 0.92, d + w * 0.92)
    box(mat, x - w, x + w, z0 + 0.92 * h, z0 + h, d - w, d + w)


def classical_column(x, d, z_base, h_shaft, r0, r1, mat="pietra", cap_h=1.05, seg=14):
    """Colonna classica completa: plinto, base attica (toro-scozia-toro), fusto rastremato, capitello corinzio."""
    bh = 0.50
    w = r0 * 1.38
    box(mat, x - w, x + w, z_base, z_base + 0.16, d - w, d + w)
    lathe(mat, x, d, z_base + 0.16, [
        (0.0, r0 * 1.30), (0.09, r0 * 1.32), (0.14, r0 * 1.10),
        (0.22, r0 * 1.06), (0.28, r0 * 1.20), (0.34, r0 * 1.04)
    ], seg=seg)
    z_sh = z_base + bh
    # fusto con leggera entasi
    lathe(mat, x, d, z_sh, [
        (0.0, r0), (0.33 * h_shaft, r0 * 0.985),
        (0.70 * h_shaft, r0 * 0.92), (h_shaft - 0.08, r1),
        (h_shaft - 0.04, r1 * 1.10), (h_shaft, r1 * 1.02)
    ], seg=seg)
    corinthian_capital(x, d, z_sh + h_shaft, cap_h, r1, r1 * 1.48, mat=mat, seg=10)


# ---- 1. Porta Napoli, Lecce (1548) --------------------------------------------------
def porta_napoli():
    # Allineamento esatto sulla facciata esterna (NW, verso Piazza Angelo Rizzo) della sagoma OSM di Lecce:
    # il fornice cade esattamente sulla strada pedonale OSM che attraversa l'arco.
    kit.set_frame((3.14, 12.92), (-9.86, -13.48))

    W_TOTAL = 12.6      # semilarghezza totale del bastione (25.2 m)
    W_CENTER = 6.35     # semilarghezza del corpo centrale trionfale
    W_ARCH = 2.65       # semilarghezza del fornice (5.3 m percorribile)
    D = 5.4             # profondità del corpo murario (d in [-D, 0])
    Z_IMP = 5.95        # imposta dell'arco
    Z_ARCH_TOP = Z_IMP + W_ARCH   # 8.60 m
    Z_ENT_BOT = 10.65   # base trabeazione
    Z_ENT_TOP = 12.65   # cima cornicione principale
    Z_WING_TOP = 12.95  # cima ali laterali
    Z_ATTIC_TOP = 17.55 # muro d'attico dietro il frontone

    # 1. Corpo murario principale (due piloni laterali + timpano sopra il fornice: apertura VERA senza booleane)
    for s in (-1, 1):
        box("pietra", s * W_ARCH, s * W_TOTAL, 0.0, Z_WING_TOP, -D, 0.0)
        # zoccolo bugnato alla base delle ali e dei piloni
        box("zoccolo", s * (W_ARCH - 0.04), s * (W_TOTAL + 0.08), 0.0, 1.45, -D - 0.08, 0.08)
        # cornice marcapiano che corre sulle ali laterali (come in foto)
        box("pietra", s * W_CENTER, s * (W_TOTAL + 0.14), 10.15, 10.55, -D - 0.14, 0.16)
        box("pietra", s * W_CENTER, s * (W_TOTAL + 0.18), 10.55, 10.75, -D - 0.18, 0.22)
        # coronamento sommitale delle ali (tra l'attico e la voluta d'angolo)
        box("pietra", s * W_CENTER, s * 9.55, Z_WING_TOP, Z_WING_TOP + 0.35, -D - 0.06, 0.08)
        # rampa concava a voluta d'angolo sulle ali (a spicchi verticali convessi: niente artefatti di triangolazione)
        n_vol = 8
        for i in range(n_vol):
            t0, t1 = i / n_vol, (i + 1) / n_vol
            # x va da 9.45 (interno, alto 15.15) a 12.50 (esterno, alto 12.95) con curva concava verso l'alto
            x0 = s * (9.45 + (W_TOTAL - 0.10 - 9.45) * t0)
            x1 = s * (9.45 + (W_TOTAL - 0.10 - 9.45) * t1)
            z0 = Z_WING_TOP + 2.20 * (1.0 - math.sin(math.pi * 0.5 * t0))
            z1 = Z_WING_TOP + 2.20 * (1.0 - math.sin(math.pi * 0.5 * t1))
            quad = [(x0, Z_WING_TOP), (x1, Z_WING_TOP), (x1, z1), (x0, z0)]
            prism("pietra", quad if s == 1 else quad[::-1], -D + 0.15, -0.05)
            # modanatura di bordo che segue la curva concava
            cap = [(x0, z0), (x1, z1), (x1, z1 + 0.24), (x0, z0 + 0.24)]
            prism("statua", cap if s == 1 else cap[::-1], -D + 0.05, 0.12)
        kit.spiral("statua", s * (W_TOTAL - 0.18), Z_WING_TOP + 0.30, 0.40, -D + 0.05, 0.16, s=-s, turns=1.35, t=0.14)
        kit.spiral("statua", s * 9.55, Z_WING_TOP + 2.22, 0.44, -D + 0.05, 0.16, s=s, turns=1.35, t=0.15)

    # Pennacchi sopra l'arco (da Z_IMP a Z_ENT_BOT) — niente buchi né intersezioni
    n_arch = 16
    arc = kit.arc_pts(0.0, Z_IMP, W_ARCH, W_ARCH, 0.0, math.pi, n_arch)
    for i in range(n_arch):
        p0, p1 = arc[i], arc[i + 1]
        prism("pietra", [p0, p1, (p1[0], Z_ENT_BOT + 0.3), (p0[0], Z_ENT_BOT + 0.3)], -D, 0.0)

    # Muro d'attico rettangolare che si erge dietro il frontone (identico alla foto)
    box("pietra", -6.95, 6.95, Z_ENT_BOT, Z_ATTIC_TOP, -D + 0.15, -0.35)
    box("pietra", -7.05, 7.05, Z_ATTIC_TOP - 0.28, Z_ATTIC_TOP + 0.06, -D + 0.05, -0.25)

    # 2. Fornice: imposte modanate, ghiere su entrambi i fronti, chiave di volta e costoloni interni
    for s in (-1, 1):
        box("pietra", s * (W_ARCH - 0.14), s * (W_ARCH + 0.30), Z_IMP - 0.32, Z_IMP, -D - 0.12, 0.16)
        box("pietra", s * (W_ARCH - 0.22), s * (W_ARCH + 0.36), Z_IMP, Z_IMP + 0.22, -D - 0.16, 0.22)
        # piedritti scanalati del fornice
        box("zoccolo", s * (W_ARCH - 0.06), s * (W_ARCH + 0.18), 0.0, 1.45, -D - 0.04, 0.06)
    for d0, d1 in ((0.0, 0.26), (-D - 0.24, -D)):
        arch_band("pietra", 0.0, Z_IMP, W_ARCH + 0.56, W_ARCH + 0.56, 0.56, d0, d1, n=20)
        arch_band("statua", 0.0, Z_IMP, W_ARCH + 0.68, W_ARCH + 0.68, 0.16, d0, d1 + (0.06 if d1 > 0 else -0.06), n=20)
        # chiave di volta aggettante
        prism("statua", [(-0.22, Z_ARCH_TOP - 0.06), (0.22, Z_ARCH_TOP - 0.06),
                         (0.34, Z_ARCH_TOP + 0.72), (-0.34, Z_ARCH_TOP + 0.72)],
              d0, d1 + (0.14 if d1 > 0 else -0.14))
    # archi trasversali a cassettoni nella volta interna
    for k in range(4):
        dk = -0.6 - k * 1.4
        arch_band("ombra", 0.0, Z_IMP, W_ARCH + 0.02, W_ARCH + 0.02, 0.10, dk - 0.18, dk + 0.18, n=16)

    # 3. Coppie di colonne corinzie su alti piedistalli (fronte principale esterno d > 0)
    col_d = 0.88
    for s in (-1, 1):
        # piedistallo unico o abbinato per la coppia di colonne + specchiature
        for x in (s * 4.00, s * 5.65):
            box("zoccolo", x - 0.68, x + 0.68, 0.0, 0.35, -0.05, col_d + 0.68)
            box("pietra", x - 0.58, x + 0.58, 0.35, 1.62, -0.05, col_d + 0.58)
            box("zoccolo", x - 0.42, x + 0.42, 0.52, 1.46, col_d + 0.56, col_d + 0.61)  # specchiatura
            box("pietra", x - 0.66, x + 0.66, 1.62, 1.85, -0.05, col_d + 0.66)
            classical_column(x, col_d, 1.85, 7.25, 0.40, 0.34, mat="pietra", cap_h=1.05, seg=14)
            # lesena retrostante sul muro
            box("pietra", x - 0.42, x + 0.42, 1.85, Z_ENT_BOT, 0.0, 0.22)
        # fascia di cornice tra le due colonne
        box("pietra", s * 3.55, s * 6.05, Z_IMP - 0.18, Z_IMP + 0.14, 0.0, 0.24)
        # fronte interno (d < -D): paraste binate piatte sobrie come dal lato centro storico
        for x in (s * 4.00, s * 5.65):
            box("zoccolo", x - 0.50, x + 0.50, 0.0, 1.65, -D - 0.24, -D)
            box("pietra", x - 0.40, x + 0.40, 1.65, Z_ENT_BOT, -D - 0.22, -D)
            box("pietra", x - 0.52, x + 0.52, Z_ENT_BOT - 0.55, Z_ENT_BOT, -D - 0.34, -D)

    # 4. Trabeazione aggettante sulle coppie di colonne + grande lapide dedicatoria a Carlo V
    # Corpo centrale arretrato (fregio con iscrizione)
    box("pietra", -W_CENTER, W_CENTER, Z_ENT_BOT, Z_ENT_BOT + 0.52, -D - 0.28, 0.42)
    box("pietra", -W_CENTER, W_CENTER, Z_ENT_BOT + 0.52, Z_ENT_BOT + 1.38, -D - 0.22, 0.32)
    box("pietra", -W_CENTER - 0.25, W_CENTER + 0.25, Z_ENT_BOT + 1.38, Z_ENT_TOP, -D - 0.48, 0.68)
    # Risalti in avanti sopra le due coppie di colonne (identici alla foto)
    for s in (-1, 1):
        xa, xb = (3.30, 6.40) if s == 1 else (-6.40, -3.30)
        box("pietra", xa, xb, Z_ENT_BOT, Z_ENT_BOT + 0.52, 0.32, col_d + 0.58)
        box("pietra", xa + 0.08, xb - 0.08, Z_ENT_BOT + 0.52, Z_ENT_BOT + 1.38, 0.28, col_d + 0.48)
        box("pietra", xa - 0.20, xb + 0.20, Z_ENT_BOT + 1.38, Z_ENT_TOP - 0.22, 0.30, col_d + 0.78)
        box("pietra", xa - 0.38, xb + 0.38, Z_ENT_TOP - 0.22, Z_ENT_TOP, 0.30, col_d + 1.05)
        # mensole / modiglioni sotto la cornice sporgente
        for k in range(5):
            mx = xa + 0.22 + (xb - xa - 0.44) * k / 4.0
            box("statua", mx - 0.09, mx + 0.09, Z_ENT_BOT + 1.24, Z_ENT_BOT + 1.40, col_d + 0.48, col_d + 0.74)
    # Cornice centrale con dentelli sopra la lapide
    box("pietra", -3.40, 3.40, Z_ENT_TOP - 0.24, Z_ENT_TOP, 0.32, 0.92)
    for i in range(15):
        mx = -3.15 + 6.30 * i / 14.0
        box("statua", mx - 0.08, mx + 0.08, Z_ENT_TOP - 0.44, Z_ENT_TOP - 0.24, 0.46, 0.68)

    # Iscrizione latina reale (trascritta da File:Lecce - Porta Napoli - Pediment.jpg)
    kit.inscription("M . D . XLVIII", -1.25, 1.25, Z_ENT_BOT + 0.18, 0.16, 0.435, "lettere")
    kit.inscription("IMP. CAESARI CAROLO V TRIVMPHATORI SEMPER AVG.", -3.18, 3.18, Z_ENT_BOT + 1.18, 0.16, 0.335, "lettere")
    kit.inscription("TVRCARVM PAVORI FVGATORIQ. REIP. CHRISTIANAE", -3.18, 3.18, Z_ENT_BOT + 0.94, 0.16, 0.335, "lettere")
    kit.inscription("OR. P. Q. LITIENSIS DEVOTVS MAIESTATIQ. EIVS DIC.", -3.18, 3.18, Z_ENT_BOT + 0.70, 0.16, 0.335, "lettere")

    # 5. Frontone triangolare + Stemma imperiale di Carlo V + Trofei militari + Acroteri
    ped_w, ped_h = 6.30, 4.15
    z_ped = Z_ENT_TOP
    # timpano arretrato (dentro le cornici rampanti, senza sbordare)
    prism("pietra", [(-ped_w + 0.10, z_ped), (ped_w - 0.10, z_ped), (0.0, z_ped + ped_h - 0.05)], -0.35, 0.56)
    # cornici rampanti a due gradini nette e ben aggettanti
    for s in (-1, 1):
        p0 = (s * (ped_w + 0.35), z_ped - 0.02)
        p1 = (0.0, z_ped + ped_h + 0.16)
        dx, dz = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dz)
        nx, nz = (-dz / ln * s, dx / ln * s)
        if nz < 0:
            nx, nz = -nx, -nz
        # sottocornice
        q1 = [(p0[0] - nx * 0.16, p0[1] - nz * 0.16), (p1[0] - nx * 0.16, p1[1] - nz * 0.16),
              (p1[0] + nx * 0.14, p1[1] + nz * 0.14), (p0[0] + nx * 0.14, p0[1] + nz * 0.14)]
        prism("pietra", q1 if s == -1 else q1[::-1], 0.35, 0.96)
        # gocciolatoio superiore aggettante
        q2 = [(p0[0] + nx * 0.12, p0[1] + nz * 0.12), (p1[0] + nx * 0.12, p1[1] + nz * 0.12),
              (p1[0] + nx * 0.42, p1[1] + nz * 0.42), (p0[0] + nx * 0.42, p0[1] + nz * 0.42)]
        prism("statua", q2 if s == -1 else q2[::-1], 0.35, 1.24)
        # acroteri d'angolo: ricciolo a spirale + fiaccola/vaso fiammeggiante
        kit.spiral("statua", s * (ped_w - 0.15), z_ped + 0.55, 0.40, 0.35, 0.78, s=-s, turns=1.35, t=0.12)
        lathe("statua", s * (ped_w - 0.15), 0.58, z_ped + 0.92, [
            (0.0, 0.10), (0.18, 0.22), (0.45, 0.18), (0.72, 0.09), (0.92, 0.02)
        ], seg=8)
    # acroterio sommitale: doppia voluta a spirale + conchiglia/capitello (identico alla foto)
    for s in (-1, 1):
        kit.spiral("statua", s * 0.42, z_ped + ped_h + 0.62, 0.42, 0.35, 0.85, s=s, turns=1.35, t=0.13)
    prism("statua", [(-0.55, z_ped + ped_h + 0.92), (0.55, z_ped + ped_h + 0.92),
                     (0.70, z_ped + ped_h + 1.28), (-0.70, z_ped + ped_h + 1.28)], 0.30, 0.92)

    # Stemma imperiale asburgico di Carlo V nel timpano (aquila bicipite, scudo inquartato, corona, Toson d'Oro)
    zc = z_ped + 1.85
    sd = 0.56
    # Scudo inquartato con cornice sagomata
    prism("statua", [(-0.76, zc - 0.95), (0.76, zc - 0.95), (0.82, zc + 0.62), (-0.82, zc + 0.62)], sd, sd + 0.28)
    box("ombra", -0.62, 0.62, zc - 0.80, zc + 0.48, sd + 0.26, sd + 0.30)
    box("statua", -0.05, 0.05, zc - 0.82, zc + 0.50, sd + 0.28, sd + 0.35)
    box("statua", -0.64, 0.64, zc - 0.18, zc - 0.08, sd + 0.28, sd + 0.35)
    box("statua", -0.24, 0.24, zc - 0.34, zc + 0.10, sd + 0.30, sd + 0.39)   # scudetto centrale
    # Collare del Toson d'Oro sotto lo scudo
    arch_band("statua", 0.0, zc - 0.82, 0.60, 0.35, 0.10, sd + 0.08, sd + 0.26, n=10, t0=math.pi, t1=2 * math.pi)
    ball("statua", 0.0, zc - 1.28, sd + 0.22, 0.18, 8)
    # Aquila bicipite: ali spiegate a piume sovrapposte, due colli/teste e corona imperiale
    for s in (-1, 1):
        # ala superiore a ventaglio
        wing_pts = [(s * 0.72, zc + 0.55), (s * 1.45, zc + 0.72), (s * 2.15, zc - 0.48),
                    (s * 1.65, zc - 0.62), (s * 0.82, zc - 0.25)]
        prism("statua", wing_pts if s == 1 else wing_pts[::-1], sd, sd + 0.22)
        for k in range(5):
            fx0 = s * (0.92 + k * 0.22)
            fz0 = zc + 0.48 - k * 0.12
            tube("statua", (fx0, fz0, sd + 0.20), (fx0 + s * 0.32, fz0 - 0.82, sd + 0.18), 0.075, 0.045, 5)
        # collo e testa dell'aquila
        tube("statua", (s * 0.18, zc + 0.62, sd + 0.18), (s * 0.46, zc + 0.96, sd + 0.24), 0.14, 0.11, 7)
        ball("statua", s * 0.55, zc + 1.00, sd + 0.24, 0.14, 8)
        tube("statua", (s * 0.62, zc + 1.00, sd + 0.24), (s * 0.85, zc + 0.94, sd + 0.24), 0.06, 0.02, 5)  # becco
    # Corona imperiale sopra le due teste
    lathe("statua", 0.0, sd + 0.24, zc + 1.10, [
        (0.0, 0.30), (0.14, 0.38), (0.34, 0.42), (0.52, 0.24), (0.64, 0.08)
    ], seg=10)
    ball("statua", 0.0, zc + 1.78, sd + 0.24, 0.08, 6)

    # Trofei militari ai lati dello stemma: Colonne d'Ercole, cannoni su ruote, corazze e alabarde incrociate
    for s in (-1, 1):
        # coppia di Colonne d'Ercole (Plus Ultra)
        for dx in (1.18, 1.50):
            cyl("statua", s * dx, sd + 0.14, z_ped + 0.22, z_ped + 1.25, 0.09, 0.08, 8)
            box("statua", s * dx - 0.13, s * dx + 0.13, z_ped + 0.12, z_ped + 0.24, sd, sd + 0.24)
            box("statua", s * dx - 0.13, s * dx + 0.13, z_ped + 1.24, z_ped + 1.36, sd, sd + 0.24)
        # cannone su affusto con ruota
        disc("statua", s * 2.28, z_ped + 0.50, 0.24, sd + 0.08, sd + 0.22, 10)
        tube("statua", (s * 1.92, z_ped + 0.56, sd + 0.16), (s * 2.75, z_ped + 0.72, sd + 0.16), 0.09, 0.06, 8)
        # corazza romana inclinata lungo lo spiovente
        tube("statua", (s * 2.95, z_ped + 0.95, sd + 0.16), (s * 3.40, z_ped + 1.48, sd + 0.16), 0.24, 0.18, 8)
        ball("statua", s * 3.55, z_ped + 1.62, sd + 0.16, 0.14, 7)  # elmo
        # alabarde / aste incrociate nell'angolo del timpano
        tube("statua", (s * 3.65, z_ped + 0.30, sd + 0.14), (s * 4.35, z_ped + 0.95, sd + 0.14), 0.05, 0.04, 6)
        tube("statua", (s * 4.35, z_ped + 0.30, sd + 0.14), (s * 3.65, z_ped + 0.95, sd + 0.14), 0.05, 0.04, 6)

    # 6. Paracarri in pietra con catene in ferro lungo il fronte (come in foto, lasciando libero il fornice)
    for s in (-1, 1):
        xs = [s * 3.45, s * 6.35, s * 9.35, s * 12.20]
        for bx in xs:
            cyl("zoccolo", bx, 1.55, 0.0, 0.78, 0.16, 0.14, 8)
            ball("zoccolo", bx, 0.80, 1.55, 0.14, 7)
        for x0, x1 in zip(xs, xs[1:]):
            # catenaria a 4 segmenti
            pts = []
            for k in range(5):
                t = k / 4.0
                cx = x0 + (x1 - x0) * t
                cz = 0.66 - 0.24 * math.sin(math.pi * t)
                pts.append((cx, cz, 1.55))
            for a, b in zip(pts, pts[1:]):
                tube("ferro", a, b, 0.022, 0.022, 4)

    kit.build("porta_napoli")


# ---- 2. Colonna di Sant'Oronzo, Lecce --------------------------------------------------
# Misure da sei foto (Tools/sorgenti/lecce_santoronzo): scala dal diametro del fusto, 1,31 m (Università del Salento).
# Fonti e stime nel LEGGIMI.md di quella cartella. Com'è oggi: restaurata nel 2021, in cima dal 2024 la copia in bronzo della statua del 1739.
SO_Q = {"zoccolo": 1.38, "dado": 1.78, "cornice": 4.84, "piano": 5.53, "base": 5.88, "fusto": 6.47, "collare": 17.62, "campana": 17.80,
        "abaco": 19.02, "pulvino": 19.25, "tavola": 20.56, "statua": 20.80}
kit.COLORS.update({
    "or_marmo": (0.79, 0.755, 0.68), "or_zoccolo": (0.74, 0.705, 0.63), "or_cornice": (0.66, 0.625, 0.555), "or_liscio": (0.76, 0.72, 0.65),
    "or_fusto": (0.68, 0.63, 0.54), "or_capitello": (0.66, 0.60, 0.52), "or_figure": (0.69, 0.63, 0.55), "or_fondo": (0.40, 0.36, 0.31), "or_cavo": (0.36, 0.31, 0.26),
    "or_ferro": (0.16, 0.14, 0.13), "or_scritta": (0.59, 0.57, 0.52), "or_bronzo": (0.23, 0.27, 0.21), "or_bronzo2": (0.31, 0.36, 0.285)})
kit.TILE.update({"or_marmo": 3.0, "or_zoccolo": 3.0, "or_cornice": 2.5, "or_liscio": 3.0, "or_fusto": 2.6, "or_capitello": 1.6,
                 "or_figure": 1.6, "or_cavo": 1.6, "or_bronzo": 2.2, "or_bronzo2": 2.2})
kit.FLAT_SHEETS += ("or_scritta",)
_D2 = math.sqrt(0.5)


def _so_piano(gradi):
    """piano verticale per l'asse della colonna: d esce verso `gradi` (0 = sud, 90 = est, 180 = nord), x a destra di chi guarda."""
    a = math.radians(gradi)
    kit.frame[:] = [0.0, 0.0, math.cos(a), math.sin(a), math.sin(a), -math.cos(a)]


def _so_incavato(mat, livelli, n=8):
    """solido a pianta di abaco (fianchi incavati, angoli smussati): livelli = [(quota, mezzo lato agli angoli, incavo)]."""
    v = []
    for z, l, inc in livelli:
        for k in range(4):
            c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
            for i in range(n + 1):
                q = -1 + 2 * i / n
                a, b = 0.86 * l * q, l - inc * l * (1 - q * q)
                v.append(kit.P(a * c + b * s, z, b * c - a * s))
    m, h = 4 * (n + 1), len(livelli)
    kit.add(mat, v, [list(range(m))[::-1], list(range((h - 1) * m, h * m))]
            + [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(h - 1) for i in range(m)])


def _so_quadro(mat, livelli):
    """modanatura quadrata: [(quota, mezzo lato)]."""
    v = [kit.P(a * l, z, b * l) for z, l in livelli for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    h = len(livelli)
    kit.add(mat, v, [[3, 2, 1, 0], [4 * h - 4, 4 * h - 3, 4 * h - 2, 4 * h - 1]]
            + [[4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i] for j in range(h - 1) for i in range(4)])


def _so_vene(nome, file, n=256):
    """marmo cipollino a letti orizzontali ondulati, come i rocchi della colonna."""
    rng = np.random.default_rng(1684)
    y, x = np.mgrid[0:n, 0:n] / n
    onda = 0.010 * np.sin(2 * math.pi * x) + 0.006 * np.sin(4 * math.pi * x + 1.3)
    t = np.zeros((n, n))
    for f, a in ((3, 0.035), (7, 0.045), (13, 0.045), (29, 0.035), (47, 0.02)):
        t += a * np.sin(2 * math.pi * (f * (y + onda) + rng.uniform()))
    for _ in range(9):
        c, w = rng.uniform(), rng.uniform(0.003, 0.010)
        q = np.abs((y + onda - c + 0.5) % 1.0 - 0.5)
        t -= rng.uniform(0.08, 0.17) * np.exp(-(q / w) ** 2)
    c = np.ones((n, n, 3)) * np.array(kit.COLORS[nome]) * (1 + 0.65 * t + rng.uniform(-0.03, 0.03, (n, n)))[..., None]
    if nome in bpy.data.images:
        bpy.data.images.remove(bpy.data.images[nome])
    img = bpy.data.images.new(nome, n, n)
    img.pixels[:] = np.concatenate([np.clip(c, 0, 1), np.ones((n, n, 1))], axis=2).astype(np.float32).ravel()
    img.filepath_raw, img.file_format = os.path.join(kit.HERE, "textures", file), "PNG"
    img.save()
    return img


def _so_foglia():
    """foglia d'acanto larga 0,46 e alta 0,64 che si arriccia in fuori; origine al piede."""
    q = [("u", (0, 0.26, 0.03), (0.225, 0.36, 0.075)), ("c", (0, 0.0, 0.09), (0, 0.50, 0.16), 0.024, 0.020)]
    for k in range(5):                                  # lobi larghi che si toccano, con la punta che gira in fuori
        z, w = 0.02 + 0.105 * k, 0.225 - 0.020 * abs(k - 2)
        for l in (-1, 1):
            q += [("c", (l * 0.04, z, 0.075 + 0.010 * k), (l * w * 0.72, z + 0.09, 0.065 + 0.016 * k), 0.034, 0.052),
                  ("c", (l * w * 0.72, z + 0.09, 0.065 + 0.016 * k), (l * w, z + 0.085, 0.105 + 0.02 * k), 0.046, 0.026)]
    q += [("u", (x, 0.575 - 0.55 * x * x, 0.18 - 0.4 * abs(x)), (0.060, 0.062, 0.105)) for x in (-0.16, -0.08, 0.0, 0.08, 0.16)]
    q += [("c", (x, 0.56, 0.23), (x * 1.1, 0.45, 0.27 - 0.3 * abs(x)), 0.042, 0.026) for x in (-0.12, -0.04, 0.04, 0.12)]
    return scultura.scolpisci("so_foglia", q, 0.0105, 1500, 1)


def _so_angioletto(alto):
    """testa d'angioletto con le ali aperte verso gli angoli e il collare di penne. alto = quello del capitello di sopra, con la frutta.
    Origine al centro del viso; le punte delle ali vengono in avanti perché il fianco è incavato."""
    r = 0.125
    q = scultura.viso(0, 0.0, 0.10, r)
    q += [("u", (0.105 * math.cos(t), 0.035 + 0.10 * math.sin(t), 0.09 + 0.05 * math.sin(3 * t)), (0.034, 0.036, 0.042)) for t in (math.pi * k / 9 for k in range(10))]
    lung, su = (0.70, 0.22) if alto else (0.58, 0.16)
    for l in (-1, 1):
        q += [("c", (l * 0.10, -0.06, 0.02), (l * 0.24, su * 0.85, 0.07), 0.060, 0.062), ("c", (l * 0.24, su * 0.85, 0.07), (l * lung * 0.86, su, 0.16), 0.055, 0.030)]
        for giro_, (n, a0, a1, ln, dd) in enumerate(((7, 0.0, 1.0, 1.0, 0.0), (6, 0.08, 0.80, 0.70, 0.035), (4, 0.1, 0.55, 0.42, 0.065))):
            for k in range(n):                          # tre file di penne, dall'attacco alla punta
                f = a0 + (a1 - a0) * k / (n - 1)
                x0, z0 = l * (0.17 + 0.30 * f * (lung - 0.15)), su * (0.55 + 0.35 * f)
                an = 0.10 - 0.95 * (1 - f)
                e = ln * (0.24 + 0.17 * f) * lung / 0.62
                x1, z1 = x0 + l * e * math.cos(an), z0 + e * math.sin(an)
                q.append(("c", (x0, z0, 0.045 + dd), (x1, z1, 0.015 + dd + 0.22 * abs(x1) ** 1.6), 0.019, 0.030))
    for g, (n, z, w) in enumerate(((9, -0.17, 0.060), (8, -0.115, 0.058))):      # collare di penne
        for k in range(n):
            t = -1.15 + 2.3 * k / (n - 1)
            q.append(("c", (0.095 * math.sin(t), z + 0.05, 0.05 + 0.05 * math.cos(t)), (0.225 * math.sin(t), z - w * (0.4 + math.cos(t)), 0.055 + (0.075 + 0.03 * g) * math.cos(t)), 0.024, 0.027))
    if alto:                                            # tre frutti con le foglie
        q += [("u", (x, z, 0.09), (0.066, 0.066, 0.066)) for x, z in ((-0.068, -0.34), (0.066, -0.355), (0.0, -0.45))]
        q += [("u", (x, z, 0.035), (0.095, 0.036, 0.024), a) for x, z, a in ((-0.15, -0.34, 0.5), (0.15, -0.34, -0.5), (-0.10, -0.47, -0.7), (0.10, -0.47, 0.7), (0.0, -0.55, 1.57))]
    else:
        q += [("u", (0, -0.29, 0.07), (0.040, 0.052, 0.040)), ("c", (0, -0.32, 0.05), (0, -0.40, 0.03), 0.026, 0.014)]
    return scultura.scolpisci("so_angioletto%d" % alto, q, 0.0088, 3400, 1)


def _so_voluta(x, z, r, largo, sopra):
    """voluta d'angolo nel piano della diagonale (x = lontano dall'asse): due spirali ai lati, il nastro che scende dall'abaco."""
    m = "or_figure"
    kit.disc("or_cavo", x, z, r * 0.90, -largo + 0.030, largo - 0.030, seg=20)
    for s in (-1, 1):
        scultura.chiocciola(m, x, z, r, s * (largo - 0.045), s * largo, 1, 2.1, 0.27)
        kit.disc(m, x, z, r * 0.17, s * (largo - 0.05), s * (largo + 0.012), seg=10)
    giro_ = [(x + r * 0.97 * math.cos(t), z + r * 0.97 * math.sin(t)) for t in (math.pi * k / 12 for k in range(3, -17, -1))]
    scultura.nastro("or_capitello", scultura.curva(sopra, 4)[:-1] + giro_, 0.05, -largo + 0.02, largo - 0.02)
    for k in range(5):                                  # squame lungo il dorso del nastro
        t = math.pi * (0.10 - 0.16 * k)
        kit.ball(m, x + r * 1.02 * math.cos(t), z + r * 1.02 * math.sin(t), 0.0, 0.040, seg=6)


def _so_capitelli():
    Q, fig, cap = SO_Q, "or_figure", "or_capitello"
    foglia, sotto, sopra = _so_foglia(), _so_angioletto(0), _so_angioletto(1)
    kit.set_origin()
    # capitello antico: campana tonda che diventa quadrata, abaco sottile
    lathe(cap, 0, 0, Q["campana"], [(0.0, 0.575), (0.35, 0.585), (0.62, 0.62), (0.80, 0.60)], seg=32)
    _so_incavato(cap, [(18.38, 0.55, 0.20), (18.70, 0.60, 0.24), (18.97, 0.76, 0.25)])
    _so_incavato("or_ferro", [(18.965, 0.925, 0.24), (19.0, 0.925, 0.24)])        # la cinta di acciaio sotto l'abaco
    _so_incavato(cap, [(18.995, 0.90, 0.24), (19.09, 0.915, 0.24), (19.11, 0.955, 0.24), (19.16, 0.99, 0.24), (19.20, 1.007, 0.24), (19.25, 1.007, 0.24)])
    # "pulvino" del 1938: due gradini modanati, corpo che si allarga, tavola
    _so_incavato(cap, [(19.24, 0.755, 0.20), (19.40, 0.755, 0.20), (19.43, 0.72, 0.20), (19.49, 0.675, 0.20), (19.53, 0.675, 0.20), (19.56, 0.70, 0.20), (19.62, 0.705, 0.20),
                       (19.67, 0.675, 0.20), (19.71, 0.62, 0.20), (20.02, 0.63, 0.20), (20.30, 0.70, 0.21), (20.48, 0.76, 0.22), (20.57, 0.79, 0.22)])
    _so_incavato(cap, [(20.55, 0.80, 0.22), (20.61, 0.84, 0.22), (20.68, 0.845, 0.22), (20.70, 0.875, 0.22), (20.80, 0.879, 0.22)])
    for k in range(4):
        _so_piano(45 + 90 * k)                          # sotto ogni angolo: la foglia e le volute
        scultura.posa(fig, foglia, 0.0, Q["campana"] + 0.02, 0.545)
        _so_piano(45 + 90 * k - 90)
        _so_voluta(0.905, 18.77, 0.205, 0.135, [(0.93, 19.0), (1.02, 18.96), (1.075, 18.92)])
        _so_voluta(0.905, 20.03, 0.195, 0.125, [(1.07, 20.56), (0.985, 20.44), (0.955, 20.30), (1.0, 20.20), (1.04, 20.17)])
        for z0, z1, r0, r1 in ((18.45, 18.97, 0.88, 0.97), (19.80, 20.56, 0.86, 1.03)):
            prism(cap, [(0.45, z0), (r0 - 0.08, z0 + 0.12), (r0, (z0 + z1) / 2 + 0.08), (r1, z1), (0.45, z1)], -0.10, 0.10)
        _so_piano(90 * k)                               # su ogni faccia l'angioletto e i calici
        scultura.posa(fig, sotto, 0.0, 18.80, 0.56)
        scultura.posa(fig, sopra, 0.0, 20.37, 0.57)
        for s in (-1, 1):
            scultura.nastro(cap, scultura.curva([(s * 0.36, 18.44), (s * 0.20, 18.40), (s * 0.115, 18.27), (s * 0.05, 18.10), (s * 0.02, 17.96)], 4), 0.055, 0.45, 0.665)
            scultura.nastro(cap, scultura.curva([(s * 0.36, 18.35), (s * 0.26, 18.28), (s * 0.24, 18.14), (s * 0.26, 18.00)], 4), 0.045, 0.40, 0.625)
        box(fig, -0.075, 0.075, 17.88, 18.02, 0.5, 0.66)
        scultura.tornito("or_fondo", 0.0, 17.95, [(0.0, 0.655), (0.032, 0.655), (0.032, 0.664), (0.0, 0.664)], seg=10)


def _so_statua():
    """Sant'Oronzo benedicente, alto 4,4 m con la mitria: corpo e testa scolpiti, piviale e mitria a lamiera. d = davanti, -x = la sua destra."""
    b = []
    # camice con le pieghe lunghe e i piedi
    b += [("t", (0, 0.04, -0.08), (0, 1.35, 0.02), 0.50, 0.41), ("t", (0, 1.33, 0.02), (0, 2.45, 0.05), 0.42, 0.37)]
    for k, (alto, gr) in enumerate(((1.9, 0.070), (0.9, 0.050), (1.5, 0.085), (2.1, 0.055), (0.7, 0.060), (1.7, 0.080), (1.1, 0.050), (2.0, 0.075), (0.8, 0.055), (1.6, 0.085), (1.2, 0.055), (1.9, 0.070), (1.0, 0.060))):
        t = 2 * math.pi * (k + 0.3 * math.sin(k * 2.7)) / 13
        c = 1 - 0.27 * alto / 2.0
        b.append(("c", (0.50 * math.cos(t), 0.05, -0.08 + 0.46 * math.sin(t)), (0.50 * c * math.cos(t + 0.15), alto, 0.02 + 0.46 * c * math.sin(t + 0.15) - 0.03), gr, 0.030))
    b += [("u", (-0.17, 0.98, 0.28), (0.15, 0.42, 0.17)), ("u", (-0.20, 0.06, 0.52), (0.105, 0.075, 0.19)), ("u", (0.17, 0.06, 0.40), (0.105, 0.075, 0.19))]
    b += [("c", (0.47 * math.cos(t), 0.09, -0.08 + 0.46 * math.sin(t)), (0.47 * math.cos(t + 0.2), 0.09, -0.08 + 0.46 * math.sin(t + 0.2)), 0.055, 0.055) for t in (0.2 * k for k in range(32))]
    # busto chino in avanti e mozzetta coi bordi frangiati
    b += [("u", (0, 2.74, 0.08), (0.47, 0.42, 0.37)), ("u", (0, 2.95, 0.02), (0.56, 0.24, 0.34)), ("u", (0, 3.12, 0.10), (0.30, 0.17, 0.25)), ("c", (0, 3.08, 0.14), (0, 3.38, 0.30), 0.165, 0.150)]
    # braccio destro alzato e proteso, la manica larga coi risvolti; il sinistro piegato sul pastorale
    b += [("c", (-0.40, 2.98, 0.06), (-0.56, 3.06, 0.52), 0.225, 0.195), ("c", (-0.56, 3.06, 0.52), (-0.68, 3.61, 1.05), 0.185, 0.105), ("c", (-0.50, 2.80, 0.36), (-0.62, 3.05, 0.76), 0.120, 0.090),
          ("c", (-0.44, 2.72, 0.20), (-0.54, 2.74, 0.48), 0.12, 0.08)]
    b += [("c", (-0.68 + 0.115 * math.cos(t), 3.59 + 0.08 * math.sin(t), 1.03 - 0.08 * math.sin(t)), (-0.68 + 0.13 * math.cos(t), 3.66 + 0.085 * math.sin(t), 1.11 - 0.085 * math.sin(t)), 0.034, 0.028) for t in (math.pi * k / 6 for k in range(12))]
    # la fascia di stoffa che dal fianco va a reggere il mantello
    b += [("c", (0.10, 2.22, 0.40), (-0.42, 2.08, 0.36), 0.05, 0.075), ("c", (-0.42, 2.08, 0.36), (-1.00, 1.98, 0.02), 0.075, 0.060), ("c", (-0.42, 2.00, 0.34), (-0.95, 1.92, 0.0), 0.05, 0.05)]
    b += [("c", (0.42, 2.98, 0.04), (0.66, 2.50, -0.16), 0.21, 0.17), ("c", (0.66, 2.50, -0.16), (0.60, 2.22, -0.10), 0.13, 0.080)]
    b += [("u", (0.61, 2.20, -0.08), (0.085, 0.095, 0.095))] + [("c", (0.56, 2.13 + 0.045 * k, -0.01), (0.69, 2.13 + 0.045 * k, -0.04), 0.026, 0.024) for k in range(4)]
    corpo = scultura.scolpisci("so_corpo", b, 0.019, 11000, 2)
    # mano benedicente: pollice aperto, indice e medio tesi, le altre due dita piegate
    m = [("u", (0, 0.05, 0), (0.070, 0.095, 0.040)), ("c", (0, -0.10, 0), (0, 0.0, 0), 0.055, 0.052), ("c", (0.045, 0.02, 0.01), (0.125, 0.10, 0.035), 0.028, 0.024), ("c", (0.125, 0.10, 0.035), (0.150, 0.175, 0.04), 0.023, 0.018),
         ("c", (0.038, 0.11, 0), (0.045, 0.22, 0.012), 0.024, 0.021), ("c", (0.045, 0.22, 0.012), (0.045, 0.30, 0.02), 0.021, 0.016), ("c", (0.0, 0.12, 0), (-0.005, 0.24, 0.018), 0.024, 0.021), ("c", (-0.005, 0.24, 0.018), (-0.005, 0.32, 0.035), 0.021, 0.016),
         ("c", (-0.035, 0.11, 0.0), (-0.038, 0.16, 0.055), 0.023, 0.021), ("c", (-0.038, 0.16, 0.055), (-0.035, 0.10, 0.085), 0.021, 0.018), ("c", (-0.062, 0.09, 0.0), (-0.066, 0.135, 0.045), 0.021, 0.019), ("c", (-0.066, 0.135, 0.045), (-0.06, 0.085, 0.07), 0.019, 0.016)]
    mano = scultura.scolpisci("so_mano", m, 0.0065, 900, 1)
    # testa con la barba lunga e i capelli ai lati
    h = scultura.viso(0, 0, 0, 0.225, 0.13, 0)
    h += [("u", (s * 0.175, -0.02 - 0.10 * k, -0.02 - 0.02 * k), (0.055, 0.085, 0.10)) for s in (-1, 1) for k in range(2)]
    h += [("c", (0.05 * k, -0.15, 0.17), (0.062 * k, -0.33 + 0.02 * abs(k), 0.155), 0.040, 0.026) for k in range(-3, 4)]
    h += [("c", (s * 0.012, -0.075, 0.222), (s * 0.115, -0.145, 0.165), 0.026, 0.020) for s in (-1, 1)] + [("u", (s * 0.078, 0.022, 0.178), (0.030, 0.014, 0.018)) for s in (-1, 1)]
    testa = scultura.scolpisci("so_testa", h, 0.0115, 2400, 1)
    B, L = "or_bronzo", "or_bronzo2"
    z = SO_Q["statua"]
    _so_piano(135)                                      # guarda a nord-est, verso il centro della piazza
    k0 = z + 0.22                                       # i piedi
    scultura.posa(L, corpo, 0, k0, 0)
    scultura.posa(L, testa, 0.0, k0 + 3.53, 0.40, inc=0.30)
    scultura.posa(B, mano, -0.70, k0 + 3.74, 1.17, k=1.42, inc=0.80)
    # la cotta corta sulla veste, poi la mantellina coi bordi frangiati e il fermaglio
    _so_telo(L, -180, 180, [(2.42, 0.42, 0.43, 0), (2.20, 0.475, 0.49, 0.2), (1.95, 0.52, 0.535, 0.6), (1.68, 0.575, 0.58, 1.0)], k0, lambda g: 0.12 * math.sin(3 * g + 0.6) + 0.05 * math.sin(8 * g), 13)
    _so_telo(L, -100, 72, [(3.17, 0.25, 0.33, 0), (3.06, 0.42, 0.42, 0), (2.88, 0.53, 0.485, 0.1), (2.66, 0.555, 0.51, 0.3), (2.44, 0.565, 0.53, 0.6)], k0, lambda g: 0.10 - 0.18 * math.cos(1.6 * g) + 0.03 * math.sin(9 * g), 9)
    for r, h in ((0.095, 0.0), (0.05, 0.03)):
        kit.disc(B, 0.03, k0 + 2.72, r, 0.5 + h, 0.585 + h, seg=10)
    _so_mitria(B, L, 0.0, k0 + 3.74, 0.31, 0.40)
    _so_piviale(B, k0)
    # pastorale: asta, nodi, ricciolo girato di sbieco con la foglia e la croce
    x, d = 0.64, -0.06
    tube(B, (x, k0 + 0.02, d - 0.04), (x, k0 + 3.42, d), 0.030, 0.027, 8)
    lathe(L, x, d, k0 + 3.20, [(0.0, 0.03), (0.03, 0.062), (0.07, 0.045), (0.11, 0.075), (0.17, 0.075), (0.21, 0.04), (0.25, 0.045)], seg=10)
    p = kit.P(x, 0, d)
    vecchio = kit.frame[:]
    a = math.radians(135 + 62)
    kit.frame[:] = [p[0], p[1], math.cos(a), math.sin(a), math.sin(a), -math.cos(a)]
    c = k0 + 3.68
    P = [(0.235 * (1 - 0.55 * max(0, i - 15) / 12) * math.cos(t), c + 0.235 * (1 - 0.55 * max(0, i - 15) / 12) * math.sin(t), 0.0) for i, t in ((i, -math.pi / 2 + math.pi * i / 9) for i in range(28))]
    scultura.cordone(B, P, 0.032, 0, seg=7)
    for i in range(1, 16, 2):                           # le foglioline sul dorso
        q = P[i]
        kit.ball(L, q[0] * 1.13, c + (q[1] - c) * 1.13, 0.0, 0.030, seg=6)
    kit.ball(L, 0.0, c + 0.02, 0.0, 0.055, seg=8)
    tube(B, (0, c + 0.24, 0), (0, c + 0.50, 0), 0.014, 0.012, 6)
    tube(B, (-0.065, c + 0.42, 0), (0.065, c + 0.42, 0), 0.012, 0.012, 6)
    kit.frame[:] = vecchio
    # cordone con la nappa che pende davanti a destra
    scultura.cordone(L, [(-0.30, k0 + 2.36, 0.36), (-0.36, k0 + 2.0, 0.46), (-0.34, k0 + 1.6, 0.52), (-0.36, k0 + 1.25, 0.52)], 0.022, 0, seg=6)
    lathe(B, -0.36, 0.52, k0 + 0.93, [(0.0, 0.055), (0.20, 0.062), (0.22, 0.045), (0.25, 0.060), (0.30, 0.05), (0.33, 0.02)], seg=8)


def _so_mitria(mat, bordo, x, z, d, inc):
    """mitria a due punte: due lamine curve accostate, fascia, bottoni e le due infule al vento. inc = quanto pende in avanti."""
    ci, si = math.cos(inc), math.sin(inc)
    R = lambda a, h, e: kit.P(x + a, z + h * ci - e * si, d + h * si + e * ci)
    H, n, m = 0.80, 12, 8
    for s in (1, -1):                                   # s = 1 davanti, -1 dietro
        v = []
        for sp in (0.0, 0.028):
            for j in range(m + 1):
                h = H * j / m
                w = 0.235 + 0.045 * math.sin(math.pi * min(1, h / 0.42) * 0.5)
                w *= 1.0 if h < 0.34 else max(0.03, math.cos((h - 0.34) / (H - 0.34) * math.pi / 2) ** 0.72)
                fuori = s * (0.235 - 0.19 * (h / H) ** 2.0)
                for i in range(n + 1):
                    t = math.pi * i / n
                    v.append(R(-max(0.4 * w, w - sp) * math.cos(t), h, (fuori - s * sp) * math.sin(t) + s * 0.03 * (h / H)))
        r = n + 1
        o = r * (m + 1)
        f = [[c + j * r + i, c + j * r + i + 1, c + (j + 1) * r + i + 1, c + (j + 1) * r + i] for c in (0, o) for j in range(m) for i in range(n)]
        f += [[j * r + i, (j + 1) * r + i, o + (j + 1) * r + i, o + j * r + i] for i in (0, n) for j in range(m)] + [[q + i, q + i + 1, o + q + i + 1, o + q + i] for q in (0, m * r) for i in range(n)]
        kit.add(mat, v, f)
        c = R(0, H + 0.02, s * 0.075)
        kit.parts.setdefault(bordo, ([], []))
        u = bpy.data.meshes.new("t")
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.042)
        kit.add(bordo, [(c[0] + q.co.x, c[1] + q.co.y, c[2] + q.co.z) for q in bm.verts], [[w.index for w in q.verts] for q in bm.faces])
        bm.free()
        bpy.data.meshes.remove(u)
        # riga di mezzo e gemma
        for j in range(m - 1):
            a0, a1 = H * j / m, H * (j + 1) / m
            e = lambda h: s * (0.235 - 0.19 * (h / H) ** 2.0 + 0.03 * h / H + 0.012)
            kit.add(bordo, [R(q, h, e(h) * (1 - 0.0 * abs(q))) for h in (a0, a1) for q in (-0.022, 0.022)] + [R(q, h, e(h) - s * 0.03) for h in (a0, a1) for q in (-0.022, 0.022)],
                    [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    for h0, h1, r0 in ((0.0, 0.10, 0.252),):            # la fascia
        N = 24
        v = [R(rr * math.cos(2 * math.pi * i / N), h, rr * math.sin(2 * math.pi * i / N)) for h, rr in ((h0 - 0.02, r0 - 0.02), (h0, r0), (h1, r0 + 0.012), (h1 + 0.015, r0 - 0.015)) for i in range(N)]
        kit.add(bordo, v, [list(range(N))[::-1], list(range(3 * N, 4 * N))] + [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(3) for i in range(N)])
    for s in (-1, 1):                                   # infule
        p = [(s * 0.10, z + 0.02, d - 0.21), (s * 0.13, z - 0.16, d - 0.42), (s * 0.15, z - 0.36, d - 0.66), (s * 0.17, z - 0.58, d - 0.93)]
        v = [kit.P(a + q * (0.055 + 0.012 * i), b_ + w, c) for i, (a, b_, c) in enumerate(p) for w in (0, 0.024) for q in (-1, 1)]
        f = [[0, 1, 3, 2], [12, 14, 15, 13]]
        for i in range(3):
            o = 4 * i
            f += [[o, o + 4, o + 5, o + 1], [o + 2, o + 3, o + 7, o + 6], [o, o + 2, o + 6, o + 4], [o + 1, o + 5, o + 7, o + 3]]
        kit.add(mat, v, f)


def _so_piviale(fuori, k0):
    """il mantello gonfiato dal vento: una lamiera doppia dalle spalle all'orlo. Angolo 0 = davanti, 90 = sua sinistra, 180 = dietro, 270 = sua destra.
    A sinistra è raccolto sul braccio, dietro arriva a terra e si gonfia, a destra vola dietro il braccio alzato."""
    A = [18, 45, 72, 98, 122, 145, 165, 180, 192, 204, 220, 236]
    orlo_z = [2.62, 2.52, 2.42, 2.30, 2.12, 1.95, 1.80, 1.55, 0.95, 0.20, 0.04, 0.10]
    orlo_r = [0.42, 0.55, 0.68, 0.84, 1.04, 1.24, 1.27, 1.10, 0.86, 0.76, 0.76, 0.74]
    gonfio = [0.02, 0.04, 0.05, 0.05, 0.04, 0.02, 0.02, 0.06, 0.10, 0.12, 0.10, 0.06]
    nu, nv, sp = 66, 16, 0.035
    v = []
    for lato in (0, 1):
        for j in range(nv + 1):
            t = j / nv
            for i in range(nu + 1):
                g = A[0] + (A[-1] - A[0]) * i / nu
                oz, orr, go = (float(np.interp(g, A, w)) for w in (orlo_z, orlo_r, gonfio))
                a = math.radians(g)
                zs = 3.12 - 0.06 * abs(math.sin(a)) ** 2
                rs = 0.30 + 0.22 * abs(math.sin(a))          # alle spalle: più largo di fianco
                q = t ** 0.86
                r = rs + (orr - rs) * (min(1.0, t * 1.25) ** 0.75 if orr < 0.8 else t) + go * math.sin(math.pi * t ** 0.9) * (0.75 if g > 215 else 1.0)
                onda = 0.055 * t * math.sin(math.radians(g) * 11 + 1.5 * math.sin(3 * t)) + 0.022 * t * math.sin(math.radians(g) * 23)
                r += onda - lato * sp
                z = zs + (oz - zs) * q + 0.045 * t * t * math.sin(math.radians(g) * 9)
                v.append(kit.P(r * math.sin(a), k0 + z + lato * 0.004, 0.02 + r * math.cos(a) * (0.86 if g < 90 or g > 270 else 1.0)))
    r, o = nu + 1, (nu + 1) * (nv + 1)
    f = lambda c: [[c + j * r + i, c + j * r + i + 1, c + (j + 1) * r + i + 1, c + (j + 1) * r + i] for j in range(nv) for i in range(nu)]
    bordo = [[i, i + 1, o + i + 1, o + i] for i in range(nu)] + [[nv * r + i, nv * r + i + 1, o + nv * r + i + 1, o + nv * r + i] for i in range(nu)]
    bordo += [[j * r + i, (j + 1) * r + i, o + (j + 1) * r + i, o + j * r + i] for i in (0, nu) for j in range(nv)]
    kit.add(fuori, v, f(0) + f(o) + bordo)
    orlo = v[nv * r:nv * r + r]
    _so_frangia(orlo)
    # i due lembi gonfi sul fianco destro: la conchiglia alta fino alla spalla e quella bassa fino ai piedi
    for (xc, zc, dc), a, b, fondo, storto in (((-0.80, 2.74, -0.22), 0.62, 0.84, 0.40, 0.22), ((-0.66, 1.22, -0.20), 0.56, 0.90, 0.34, -0.18)):
        N, M = 40, 7
        v = []
        for lato in (0, 1):
            for j in range(1, M + 1):
                q = j / M
                for i in range(N):
                    t = 2 * math.pi * i / N
                    e = 1 + 0.05 * q * math.sin(7 * t) + 0.025 * q * math.sin(16 * t)
                    x, z = a * q * e * math.cos(t), b * q * e * math.sin(t)
                    d = -fondo * (1 - q * q) + 0.05 * q * math.sin(5 * t + 1) + 0.03 * q * math.sin(11 * t)      # concava, coi solchi che arrivano al bordo
                    v.append(kit.P(xc + x + storto * z * 0.35, k0 + zc + z, dc + d - 0.18 * x - lato * 0.035))
        o = N * M
        f = lambda c: [[c + j * N + i, c + j * N + (i + 1) % N, c + (j + 1) * N + (i + 1) % N, c + (j + 1) * N + i] for j in range(M - 1) for i in range(N)] + [[c + i for i in range(N)]]
        bordo = [[(M - 1) * N + i, (M - 1) * N + (i + 1) % N, o + (M - 1) * N + (i + 1) % N, o + (M - 1) * N + i] for i in range(N)]
        kit.add(fuori, v, f(0) + f(o) + bordo)
        _so_frangia(v[(M - 1) * N:M * N] + [v[(M - 1) * N]], (xc, zc + k0))


def _so_telo(mat, g0, g1, livelli, k0, orlo, pieghe):
    """telo di stoffa attorno al busto, fra gli angoli g0 e g1 (0 = davanti, 90 = sua sinistra): livelli = [(quota, raggio di fianco,
    raggio davanti, quanto pieghettato)]; orlo(angolo) = quanto sale o scende il bordo di sotto."""
    n, m = max(8, round((g1 - g0) / 6)), len(livelli)
    v = []
    for lato in (0, 1):
        for j, (z, rx, rd, pg) in enumerate(livelli):
            for i in range(n + 1):
                g = math.radians(g0 + (g1 - g0) * i / n)
                k = 1 + 0.045 * pg * math.sin(pieghe * g + 0.5 * math.sin(2 * g)) - lato * 0.05
                v.append(kit.P(rx * k * math.sin(g), k0 + z + orlo(g) * (j / (m - 1)) ** 2, 0.05 + rd * k * math.cos(g)))
    r, o = n + 1, (n + 1) * m
    f = [[c + j * r + i, c + j * r + i + 1, c + (j + 1) * r + i + 1, c + (j + 1) * r + i] for c in (0, o) for j in range(m - 1) for i in range(n)]
    f += [[q + i, q + i + 1, o + q + i + 1, o + q + i] for q in (0, (m - 1) * r) for i in range(n)]          # guscio chiuso, se no le normali si girano
    f += [[j * r + i, (j + 1) * r + i, o + (j + 1) * r + i, o + j * r + i] for i in (0, n) for j in range(m - 1)]
    kit.add(mat, v, f)
    _so_frangia(v[(m - 1) * r:m * r])


def _so_frangia(orlo, centro=None):
    """dentini lungo il bordo del mantello: verso terra, o verso fuori se c'è un centro (x, z)."""
    if centro:
        cx, cy, cz = kit.P(centro[0], centro[1], -0.25)
    for a, b_ in zip(orlo, orlo[1:]):
        c = [(p + q) / 2 for p, q in zip(a, b_)]
        g = [c[0] - cx, c[1] - cy, c[2] - cz] if centro else [0, 0, -1]
        n = math.sqrt(sum(q * q for q in g))
        p = tuple(q + 0.026 * w / n for q, w in zip(c, g))
        r = tuple(q - 0.02 * w / n + u for q, w, u in zip(c, g, (c[0] * 0.03, c[1] * 0.03, 0)))
        kit.add("or_bronzo2", [tuple(a), tuple(b_), p, r], [[0, 1, 2], [0, 2, 3], [1, 3, 2]])


def santoronzo():
    Q = SO_Q
    kit.set_origin()
    solo = scultura.collisioni_inizio()
    solo(False)
    lathe("basolato", 0.0, 0.0, -0.15, [(0.0, 6.2), (0.20, 6.2)], seg=32)
    # piedistallo liscio: zoccolo, gola, dado a grandi lastre, cornice
    solo(True)
    _so_quadro("or_zoccolo", [(0.0, 1.27), (Q["zoccolo"], 1.27)])
    _so_quadro("or_marmo", [(Q["dado"], 1.01), (Q["cornice"], 1.01)])
    solo(False)
    _so_quadro("or_marmo", [(1.375, 1.235), (1.42, 1.235), (1.45, 1.215), (1.52, 1.19), (1.58, 1.14), (1.65, 1.075), (1.72, 1.04), (1.74, 1.04), (1.745, 1.022), (1.79, 1.022)])
    for z in (2.72, 3.86):                              # le giunte fra i corsi, e una in verticale per corso
        _so_quadro("or_fondo", [(z - 0.006, 1.0125), (z + 0.006, 1.0125)])
    for k in range(4):
        _so_piano(90 * k)
        for z0, z1, x in ((1.80, 2.72, -0.22), (2.72, 3.86, 0.30), (3.86, 4.80, -0.35)):
            box("or_fondo", x - 0.005, x + 0.005, z0, z1, 0.9, 1.0125)
    _so_piano(90)                                       # a est tre righe incise, consumate: dalle foto non si leggono
    rng = np.random.default_rng(1666)
    for riga in range(3):
        x = -0.62 + 0.05 * riga
        while x < 0.62 - 0.05 * riga:
            w = rng.uniform(0.018, 0.045)
            z = 4.20 - 0.10 * riga
            kit.add("or_scritta", [kit.P(x, z, 1.013), kit.P(x + w, z, 1.013), kit.P(x + w, z + 0.055, 1.013), kit.P(x, z + 0.055, 1.013)], [[0, 1, 2, 3]])
            x += w + rng.choice((0.014, 0.014, 0.014, 0.05))
    kit.set_origin()
    c = Q["cornice"]
    solo(True)
    _so_quadro("or_cornice", [(c - 0.002, 1.035), (c + 0.03, 1.035), (c + 0.045, 1.055), (c + 0.09, 1.075), (c + 0.15, 1.12), (c + 0.20, 1.19), (c + 0.235, 1.215), (c + 0.26, 1.215)])
    solo(False)
    _so_quadro("or_cornice", [(c + 0.25, 1.235), (c + 0.27, 1.265), (c + 0.31, 1.285), (c + 0.36, 1.285), (c + 0.395, 1.265), (c + 0.41, 1.24)])
    _so_quadro("or_fondo", [(c + 0.40, 1.235), (c + 0.43, 1.235)])
    _so_quadro("or_cornice", [(c + 0.42, 1.29), (c + 0.45, 1.29), (c + 0.47, 1.30), (c + 0.52, 1.315), (c + 0.58, 1.35), (c + 0.625, 1.39), (c + 0.635, 1.405), (Q["piano"] - 0.01, 1.405), (Q["piano"] + 0.06, 1.0)])
    # soletta e base attica
    _so_quadro("or_zoccolo", [(Q["piano"] - 0.02, 0.945), (Q["base"] - 0.015, 0.945), (Q["base"], 0.93)])
    toro = lambda z0, h, r, g: [(z0 + h * (0.5 - 0.5 * math.cos(t)), r - g + g * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))]
    lathe("or_liscio", 0, 0, Q["base"], toro(0.0, 0.20, 0.90, 0.10) + [(0.215, 0.795), (0.23, 0.765), (0.28, 0.735), (0.335, 0.735), (0.36, 0.755), (0.375, 0.755)] + toro(0.38, 0.145, 0.82, 0.07) + [(0.53, 0.72), (0.555, 0.715), (0.575, 0.68), (0.60, 0.656)], seg=40)
    # fusto: primo e ultimo tratto lisci (rifatti), in mezzo i rocchi antichi venati; si assottiglia piano
    f0, f1 = Q["fusto"], Q["collare"]
    rag = lambda z: 0.656 - 0.093 * ((z - f0) / (f1 - f0)) ** 1.35
    def tratto(mat, a, b, n):
        lathe(mat, 0, 0, a, [((b - a) * i / n, rag(a + (b - a) * i / n)) for i in range(n + 1)], seg=40)
    solo(True)
    lathe("or_liscio", 0, 0, f0, [(0.0, 0.656), (1.30, rag(f0 + 1.30))], seg=40)
    solo(False)
    tagli = [f0 + 1.30, 8.27, 10.95, 11.72, 13.44, 15.82]
    for a, b in zip(tagli, tagli[1:]):
        tratto("or_fusto", a + 0.004, b - 0.004, 2)
        lathe("or_fondo", 0, 0, b - 0.006, [(0.0, rag(b) - 0.006), (0.012, rag(b) - 0.006)], seg=40)
    tratto("or_liscio", 15.824, f1, 2)
    for i, z in enumerate((7.88, 8.14, 8.41, 10.88, 11.53, 13.44, 15.82, 16.66)):      # le cerchiature con i tiranti
        r = rag(z)
        lathe("or_ferro", 0, 0, z - 0.022, [(0.0, r - 0.01), (0.0, r + 0.014), (0.044, r + 0.014), (0.044, r - 0.01)], seg=40)
        for g in (35 + 50 * i, 215 + 50 * i):
            _so_piano(g)
            box("or_ferro", -0.05, 0.05, z - 0.034, z + 0.034, r - 0.02, r + 0.05)
        kit.set_origin()
    lathe("or_liscio", 0, 0, f1 - 0.02, [(0.0, 0.565), (0.03, 0.60), (0.05, 0.605), (0.06, 0.605)] + toro(0.06, 0.12, 0.638, 0.05) + [(0.20, 0.575)], seg=40)
    _so_capitelli()
    # lastra sotto la statua
    kit.set_origin()
    _so_quadro("or_bronzo", [(Q["statua"] - 0.01, 0.56), (Q["statua"] + 0.20, 0.56), (Q["statua"] + 0.23, 0.53)])
    _so_statua()
    # panchine di pietra attorno, come nella piazza
    kit.set_origin()
    solo(True)
    for g in (0, 90, 180, 270):
        _so_piano(g)
        box("or_zoccolo", -0.95, 0.95, 0.42, 0.52, 2.75, 3.25)
        for x in (-0.55, 0.55):
            box("or_zoccolo", x - 0.09, x + 0.09, 0.05, 0.42, 2.85, 3.15)
    solo(False)
    kit.set_origin()
    scultura.collisioni_fine("lecce_santoronzo_collider")
    ob = kit.build("santoronzo")
    img = scultura.pietre_texture("lecce_or_", 1739, {
        "or_marmo": ("rumore", 256, 0.05, 0.001), "or_zoccolo": ("rumore", 256, 0.09, 0.002), "or_cornice": ("rumore", 256, 0.08, 0.003), "or_liscio": ("rumore", 256, 0.03, 0.0),
        "or_capitello": ("rumore", 256, 0.06, 0.001), "or_figure": ("rumore", 256, 0.05, 0.0), "or_cavo": ("rumore", 128, 0.06, 0.0), "or_bronzo": ("rumore", 256, 0.16, 0.02), "or_bronzo2": ("rumore", 256, 0.16, 0.03)})
    img["or_fusto"] = _so_vene("or_fusto", "lecce_or_fusto.png")
    scultura.vesti(ob, img)
    if "bozza" not in sys.argv:
        print("facce mai visibili tolte:", scultura.togli_nascoste(ob))
    ob["lod1_min"] = 0.12

    # 6. Lampioni CC0 di Poly Haven attorno alla base, lasciando liberi i percorsi
    lamp = kit.prop("street_lamp_01", 400)
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        kit.place(lamp, 5.4 * math.cos(t), 5.4 * math.sin(t), 0.05, rot=t, scale=1.25)


# ---- 3. Casa di nonna Tetta, Galatina (casa a corte salentina) ----------------------
def casa_nonna():
    # Facciata a 0.5 m dietro il punto del luogo, rivolta verso Via Pietro Siciliani (heading 90 -> ovest)
    kit.set_origin(0.0, -0.5)

    # Corpo casa (sinistra: x in [-5.6, +1.8]) + Corte murata con arco e cancello (destra: x in [+1.8, +5.6])
    X0, XM, X1 = -5.6, 1.8, 5.6
    D = 8.8
    G, H = 3.9, 7.3

    # 1. Volume principale della casa a due piani in calce bianca + zoccolo e cantonali in pietra leccese
    box("intonaco_bianco", X0, XM, 0.0, H, -D, 0.0)
    box("zoccolo", X0 - 0.04, XM + 0.04, 0.0, 1.05, -D - 0.04, 0.08)
    # cantonali bugnati alternati in pietra leccese
    for sx in (X0, XM):
        for k in range(11):
            zk = 1.05 + k * 0.54
            w = 0.52 if k % 2 == 0 else 0.34
            xa, xb = (X0 - 0.04, X0 + w) if sx == X0 else (XM - w, XM + 0.04)
            box("pietra", xa, xb, zk, zk + 0.48, -0.10, 0.09)
    # marcapiano, cornicione dentellato e parapetto del lastrico solare
    box("pietra", X0 - 0.06, XM + 0.06, G - 0.14, G + 0.14, -D - 0.06, 0.16)
    kit.entablature(X0, XM, H + 0.25, 0.85, mat="pietra", dentil=True)
    # parapetto sul terrazzo (4 lati) + copertina in pietra
    box("intonaco_bianco", X0, XM, H + 0.25, H + 0.95, -0.28, 0.0)
    box("intonaco_bianco", X0, XM, H, H + 0.95, -D, -D + 0.28)
    box("intonaco_bianco", X0, X0 + 0.28, H, H + 0.95, -D, 0.0)
    box("intonaco_bianco", XM - 0.28, XM, H, H + 0.95, -D, 0.0)
    box("pietra", X0 - 0.05, XM + 0.05, H + 0.95, H + 1.08, -0.32, 0.06)
    # torrino/camino salentino sul lastrico solare
    box("intonaco_bianco", -4.4, -3.5, H, H + 1.75, -6.5, -5.6)
    box("pietra", -4.52, -3.38, H + 1.75, H + 1.92, -6.62, -5.48)

    # 2. Piano terra: portone ad arco in pietra leccese + finestra con persiana e inferriata
    dx_door = -2.8
    # gradino d'ingresso
    box("zoccolo", dx_door - 1.15, dx_door + 1.15, 0.0, 0.18, 0.0, 0.52)
    # piedritti, arco e chiave di volta del portone
    for s in (-1, 1):
        box("pietra", dx_door + s * 0.72, dx_door + s * 1.08, 0.18, 2.25, 0.0, 0.22)
        box("pietra", dx_door + s * 0.68, dx_door + s * 1.14, 2.20, 2.34, 0.0, 0.28)
    arch_band("pietra", dx_door, 2.25, 1.08, 1.08, 0.36, 0.0, 0.22, n=12)
    prism("statua", [(dx_door - 0.14, 3.02), (dx_door + 0.14, 3.02),
                     (dx_door + 0.22, 3.48), (dx_door - 0.22, 3.48)], 0.0, 0.30)
    # battente in legno a pannelli + lunetta con grata
    box("legno", dx_door - 0.72, dx_door + 0.72, 0.18, 2.25, 0.02, 0.08)
    box("legno", dx_door - 0.04, dx_door + 0.04, 0.18, 2.25, 0.08, 0.12)
    box("bronzo", dx_door + 0.12, dx_door + 0.17, 1.05, 1.32, 0.12, 0.18)   # battente/maniglia
    half_disc("grata", dx_door, 2.25, 0.72, 0.04, 0.08, seg=10)

    # Finestra piano terra (destra della casa, x = -0.25)
    wx = -0.25
    box("pietra", wx - 0.75, wx + 0.75, 1.25, 2.85, 0.0, 0.16)
    box("pietra", wx - 0.88, wx + 0.88, 1.12, 1.26, 0.0, 0.32)              # davanzale
    box("pietra", wx - 0.88, wx + 0.88, 2.85, 3.02, 0.0, 0.32)              # architrave
    box("vetrina", wx - 0.56, wx + 0.56, 1.32, 2.76, 0.10, 0.14)
    for s in (-1, 1):
        box("persiana", wx + s * 0.03, wx + s * 0.56, 1.34, 2.74, 0.14, 0.19)

    # 3. Primo piano: balcone barocco su mensole con porta-finestra aperta + finestra con persiane
    # Balcone sopra il portone (dx_door = -2.8)
    box("pietra", dx_door - 1.55, dx_door + 1.55, 4.18, 4.38, 0.0, 0.98)
    for bx in (dx_door - 1.25, dx_door, dx_door + 1.25):
        wedge("pietra", bx - 0.12, bx + 0.12, [(0.0, 3.72), (0.0, 4.18), (0.86, 4.18), (0.62, 3.92)])
    # Ringhiera in ferro battuto del balcone
    for s in (-1, 1):
        tube("ferro", (dx_door + s * 1.48, 5.30, 0.0), (dx_door + s * 1.48, 5.30, 0.92), 0.024)
        tube("ferro", (dx_door + s * 1.48, 4.48, 0.0), (dx_door + s * 1.48, 4.48, 0.92), 0.016)
        for i in range(1, 6):
            box("ferro", dx_door + s * 1.48 - 0.012, dx_door + s * 1.48 + 0.012,
                4.38, 5.30, i * 0.15 - 0.012, i * 0.15 + 0.012)
    tube("ferro", (dx_door - 1.48, 5.30, 0.92), (dx_door + 1.48, 5.30, 0.92), 0.024)
    tube("ferro", (dx_door - 1.48, 4.48, 0.92), (dx_door + 1.48, 4.48, 0.92), 0.016)
    for i in range(21):
        rx = dx_door - 1.48 + 2.96 * i / 20.0
        box("ferro", rx - 0.012, rx + 0.012, 4.38, 5.30, 0.908, 0.932)
    # Porta-finestra del balcone con persiane verdi aperte
    box("pietra", dx_door - 0.78, dx_door + 0.78, 4.38, 6.65, 0.0, 0.15)
    box("pietra", dx_door - 0.95, dx_door + 0.95, 6.65, 6.84, 0.0, 0.34)
    box("vetrina", dx_door - 0.58, dx_door + 0.58, 4.42, 6.55, 0.12, 0.16)
    for s in (-1, 1):
        box("persiana", dx_door + s * 0.60, dx_door + s * 1.16, 4.42, 6.55, 0.14, 0.19)

    # Finestra primo piano (x = -0.25)
    box("pietra", wx - 0.75, wx + 0.75, 4.55, 6.60, 0.0, 0.15)
    box("pietra", wx - 0.88, wx + 0.88, 4.42, 4.55, 0.0, 0.30)
    box("pietra", wx - 0.92, wx + 0.92, 6.60, 6.80, 0.0, 0.34)
    for s in (-1, 1):
        box("persiana", wx + s * 0.02, wx + s * 0.58, 4.60, 6.52, 0.14, 0.19)

    # 4. Corte salentina murata sul lato destro (x in [1.8, 5.6], d in [-D, 0]) con grande arco carraio
    cx = 3.70   # centro arco della corte
    aw = 1.46   # semilarghezza luce (2.92 m: combacia col cancello CC0 large_iron_gate!)
    # pavimentazione in basolato della corte
    box("basolato", XM, X1, -0.10, 0.06, -D, 0.25)
    # muro frontale con arco VERO (due pilastri + pennacchi sopra l'arco)
    box("intonaco_bianco", XM, cx - aw, 0.0, 3.95, -0.50, 0.0)
    box("intonaco_bianco", cx + aw, X1, 0.0, 3.95, -0.50, 0.0)
    box("zoccolo", XM, cx - aw + 0.02, 0.0, 1.05, -0.54, 0.06)
    box("zoccolo", cx + aw - 0.02, X1 + 0.05, 0.0, 1.05, -0.54, 0.06)
    # arco del portale della corte (imposta z = 2.05, raggio 1.46 -> luce 3.51 m)
    z_cimp = 2.15
    carc = kit.arc_pts(cx, z_cimp, aw, 1.25, 0.0, math.pi, 14)
    for i in range(14):
        p0, p1 = carc[i], carc[i + 1]
        prism("intonaco_bianco", [p0, p1, (p1[0], 3.95), (p0[0], 3.95)], -0.50, 0.0)
    arch_band("pietra", cx, z_cimp, aw + 0.26, 1.51, 0.28, -0.54, 0.12, n=14)
    prism("statua", [(cx - 0.16, z_cimp + 1.18), (cx + 0.16, z_cimp + 1.18),
                     (cx + 0.24, z_cimp + 1.66), (cx - 0.24, z_cimp + 1.66)], -0.54, 0.20)
    # coronamento del muro della corte + muri laterali e di fondo della corte
    box("pietra", XM, X1 + 0.08, 3.95, 4.14, -0.58, 0.12)
    box("intonaco_bianco", X1 - 0.35, X1, 0.0, 3.55, -D, -0.45)
    box("intonaco_bianco", XM, X1, 0.0, 3.55, -D, -D + 0.35)
    box("pietra", X1 - 0.40, X1 + 0.05, 3.55, 3.68, -D - 0.05, -0.40)
    box("pietra", XM, X1 + 0.05, 3.55, 3.68, -D - 0.05, -D + 0.40)
    # scaletta esterna in pietra dentro la corte lungo il muro della casa
    for i in range(8):
        box("pietra", XM, XM + 0.95, 0.06, 0.26 * (i + 1), -6.5 + i * 0.34, -6.16 + i * 0.34)
    # pergolato in legno semplice sopra un angolo della corte
    for px in (XM + 0.2, X1 - 0.45):
        cyl("legno", px, -7.2, 0.06, 3.15, 0.07, 0.07, 6)
    for k in range(5):
        box("legno", XM + 0.1, X1 - 0.35, 3.10, 3.22, -8.5 + k * 0.45, -8.38 + k * 0.45)

    # Numerino civico discreto sopra il portone
    box("statua", dx_door - 0.28, dx_door + 0.28, 3.56, 3.84, 0.0, 0.06)
    kit.inscription("14", dx_door - 0.20, dx_door + 0.20, 3.70, 0.18, 0.075, "lettere")

    # Finestra sul fianco destro (affacciata sulla corte al primo piano) così il muro laterale è vivo
    box("pietra", XM, XM + 0.14, 4.75, 6.45, -5.2, -3.9)
    box("pietra", XM, XM + 0.26, 4.62, 4.76, -5.32, -3.78)
    box("pietra", XM, XM + 0.26, 6.45, 6.60, -5.32, -3.78)
    box("persiana", XM + 0.12, XM + 0.18, 4.80, 6.40, -5.06, -4.56)
    box("persiana", XM + 0.12, XM + 0.18, 4.80, 6.40, -4.52, -4.04)

    # Cancello in ferro battuto salentino nell'arco della corte (sbarre nitide + traverse + punte a lancia + riccioli)
    gd = -0.25
    # telai delle due ante (battuta centrale e montanti laterali)
    for gx in (cx - aw + 0.04, cx - 0.03, cx + 0.03, cx + aw - 0.04):
        box("ferro", gx - 0.025, gx + 0.025, 0.08, 2.75, gd - 0.025, gd + 0.025)
    for gz in (0.14, 0.95, 2.08):
        box("ferro", cx - aw + 0.04, cx + aw - 0.04, gz - 0.022, gz + 0.022, gd - 0.022, gd + 0.022)
    # 16 aste verticali che seguono la curva dell'arco con punte a lancia
    for i in range(17):
        gx = cx - aw + 0.18 + (2 * aw - 0.36) * i / 16.0
        if abs(gx - cx) < 0.07:
            continue
        dx_rel = (gx - cx) / aw
        z_top = z_cimp + 1.18 * math.sqrt(max(0.0, 1.0 - dx_rel * dx_rel)) - 0.10
        box("ferro", gx - 0.013, gx + 0.013, 0.14, z_top, gd - 0.013, gd + 0.013)
        ball("ferro", gx, z_top + 0.03, gd, 0.024, 5)
    # fascia ad arco superiore del cancello + riccioli ornamentali
    arch_band("ferro", cx, z_cimp, aw - 0.02, 1.22, 0.04, gd - 0.02, gd + 0.02, n=14)
    for s in (-1, 1):
        kit.spiral("ferro", cx + s * 0.42, z_cimp + 0.32, 0.24, gd - 0.02, gd + 0.02, s=s, turns=1.1, t=0.04)

    kit.build("casa_nonna")

    # 5. Arredi CC0 scaricati da Poly Haven (vasi di terracotta, piante, botte, cassetta, lanterna)
    pot_clay = kit.prop("planter_pot_clay", 260)
    plant_succ = kit.prop("potted_plant_04", 360)
    plant_leaf = kit.prop("potted_plant_02", 380)
    barrel = kit.prop("wine_barrel_01", 900)
    crate = kit.prop("wooden_crate_01", 420)
    lantern = kit.prop("street_lamp_02", 320)

    # Note coordinate di place(): set_origin(0, -0.5) => facciata a y = -0.5, d positivo verso -y
    # Lanterna a muro a destra del portone, ben staccata dal balcone soprastante
    kit.place(lantern, dx_door + 1.45, -0.5 - 0.36, 2.35)
    # Vasi in terracotta e piante ai lati del portone
    kit.place(plant_leaf, dx_door - 1.38, -0.5 - 0.45, 0.0, scale=1.45)
    kit.place(pot_clay, dx_door + 1.32, -0.5 - 0.42, 0.0, scale=1.7)
    kit.place(plant_succ, dx_door + 1.32, -0.5 - 0.42, 0.34, scale=1.5)
    # Vasi in terracotta sul balcone del primo piano (d = 0.55 => y = -0.5 - 0.55 = -1.05, z = 4.38)
    kit.place(plant_succ, dx_door - 1.15, -1.08, 4.38, scale=1.6)
    kit.place(plant_succ, dx_door + 1.15, -1.08, 4.38, rot=1.2, scale=1.6)
    kit.place(pot_clay, dx_door - 0.80, -1.08, 4.38, scale=1.35)
    # Botte d'olio/vino e cassette di legno dentro la corte (visibili attraverso il cancello!)
    kit.place(barrel, X1 - 0.85, -0.5 + 2.6, 0.06, rot=0.4, scale=1.05)
    kit.place(barrel, X1 - 0.92, -0.5 + 3.55, 0.06, rot=1.8, scale=0.95)
    kit.place(crate, X1 - 1.75, -0.5 + 2.8, 0.06, rot=0.25, scale=1.15)
    kit.place(crate, X1 - 1.70, -0.5 + 2.8, 0.46, rot=-0.15, scale=1.10)


# ---- 4. Guglia di Raimondello Orsini, Soleto (1397, ~45 m) --------------------------
def leuca_faro():
    # Allineato esattamente alla sagoma OSM di Leuca:
    # fronte sud (-12.46, -0.37) -> (10.54, -3.27) largo 23.18 m, profondo 12.90 m verso nord (-d)
    kit.set_frame((-12.46, -0.37), (10.54, -3.27))

    W, D = 11.45, 12.80    # 22.9 x 12.8 m (calza la sagoma OSM!)
    H = 8.40               # edificio a 2 piani dei fanalisti
    Z_G = 4.20             # marcapiano tra piano terra e primo piano

    # 1. Edificio bianco dei fanalisti (neoclassico a due piani, 5 campate frontali, da leuca_faro_3.jpg)
    box("intonaco_bianco", -W, W, 0.0, H, -D, 0.0)
    box("zoccolo", -W - 0.08, W + 0.08, 0.0, 0.95, -D - 0.08, 0.10)
    # marcapiano, fascia sotto-cornice, cornicione aggettante e parapetto del terrazzo
    box("statua", -W - 0.12, W + 0.12, Z_G - 0.14, Z_G + 0.14, -D - 0.12, 0.16)
    box("statua", -W - 0.18, W + 0.18, H - 0.42, H - 0.14, -D - 0.18, 0.22)
    box("statua", -W - 0.34, W + 0.34, H - 0.14, H + 0.12, -D - 0.34, 0.38)
    # parapetto sul terrazzo perimetrale
    box("intonaco_bianco", -W, W, H + 0.12, H + 0.95, -0.32, 0.0)
    box("intonaco_bianco", -W, W, H + 0.12, H + 0.95, -D, -D + 0.32)
    box("intonaco_bianco", -W, -W + 0.32, H + 0.12, H + 0.95, -D, 0.0)
    box("intonaco_bianco", W - 0.32, W, H + 0.12, H + 0.95, -D, 0.0)
    box("statua", -W - 0.06, W + 0.06, H + 0.95, H + 1.12, -D - 0.06, 0.08)

    def window_bay(wx, z0, z1, d_face, outward=1, door=False):
        """Finestra con cornice bianca/chiara e persiane verde scuro (o portale vetrato centrale)."""
        hw = 0.72 if not door else 1.05
        d0, d1 = (d_face, d_face + 0.14) if outward == 1 else (d_face - 0.14, d_face)
        d_sill = d_face + 0.24 * outward
        box("statua", wx - hw - 0.16, wx + hw + 0.16, z0, z1, min(d0, d1), max(d0, d1))
        box("statua", wx - hw - 0.22, wx + hw + 0.22, z1, z1 + 0.18, min(d_face, d_sill), max(d_face, d_sill))
        if not door:
            box("statua", wx - hw - 0.22, wx + hw + 0.22, z0 - 0.14, z0, min(d_face, d_sill), max(d_face, d_sill))
            # persiane verdi chiuse o socchiuse
            for s in (-1, 1):
                box("persiana", wx + s * 0.03, wx + s * hw, z0 + 0.05, z1 - 0.05,
                    d_face + (0.10 if outward == 1 else -0.16), d_face + (0.16 if outward == 1 else -0.10))
        else:
            box("vetrina", wx - hw, wx + hw, z0, z1 - 0.05,
                d_face + (0.14 if outward == 1 else -0.18), d_face + (0.18 if outward == 1 else -0.14))
            box("ferro", wx - 0.04, wx + 0.04, z0, z1 - 0.05,
                d_face + (0.17 if outward == 1 else -0.20), d_face + (0.20 if outward == 1 else -0.17))
            box("ferro", wx - hw, wx + hw, z1 - 0.75, z1 - 0.68,
                d_face + (0.17 if outward == 1 else -0.20), d_face + (0.20 if outward == 1 else -0.17))

    # 5 campate su fronte anteriore (d = 0) e posteriore (d = -D)
    bays_x = (-8.4, -4.2, 0.0, 4.2, 8.4)
    for d_face, outw in ((0.0, 1), (-D, -1)):
        for wx in bays_x:
            window_bay(wx, 0.0 if (wx == 0.0 and outw == 1) else 1.25, 3.35, d_face, outw, door=(wx == 0.0 and outw == 1))
            window_bay(wx, 5.15, 7.25, d_face, outw, door=False)
    # 3 campate sui fianchi corti (x = ±W)
    for sx in (-1, 1):
        for dy in (-2.8, -6.4, -10.0):
            for z0, z1 in ((1.25, 3.35), (5.15, 7.25)):
                xa, xb = (W, W + 0.16) if sx == 1 else (-W - 0.16, -W)
                box("statua", xa, xb, z0, z1, dy - 0.85, dy + 0.85)
                box("persiana", xa + (0.06 if sx == 1 else -0.04), xb + (0.04 if sx == 1 else -0.06),
                    z0 + 0.06, z1 - 0.06, dy - 0.68, dy + 0.68)

    # 2. Torre OTTAGONALE bianca del faro (~48 m totali, facce piatte orientate verso fronte/retro come in leuca_faro_2.jpg)
    td = -D * 0.45          # leggermente arretrata al centro del fabbricato
    z_t0 = H                # 8.40 m

    def oct_lathe(mat, z0, profile):
        """Ottagono ruotato di 22.5 gradi così la faccia frontale è piatta verso +d (niente spigolo centrale)."""
        v = []
        for h, r in profile:
            for i in range(8):
                a = 2 * math.pi * (i + 0.5) / 8
                v.append(kit.P(r * math.cos(a), z0 + h, td + r * math.sin(a)))
        n = len(profile)
        f = [list(range(8))[::-1], list(range((n - 1) * 8, n * 8))]
        for j in range(n - 1):
            f += [[j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i] for i in range(8)]
        kit.add(mat, v, f)

    # Basamento ottagonale a gradini sulla terrazza (z = 8.4..13.0 m)
    oct_lathe("intonaco_bianco", z_t0, [
        (0.0, 3.25), (3.10, 3.25), (3.45, 3.42), (3.70, 3.15), (4.20, 2.85), (4.60, 2.58)
    ])
    # porticina ad arco alla base della torre, a filo della faccia piatta frontale (apotema = 3.25 * cos(22.5°) = 3.00)
    ap_base = 3.25 * math.cos(math.pi / 8)
    box("statua", -0.78, 0.78, z_t0 + 0.95, z_t0 + 2.45, td + ap_base - 0.04, td + ap_base + 0.14)
    arch_band("statua", 0.0, z_t0 + 2.45, 0.78, 0.78, 0.22, td + ap_base - 0.04, td + ap_base + 0.14, n=10)
    box("vetrina", -0.56, 0.56, z_t0 + 1.00, z_t0 + 2.45, td + ap_base + 0.12, td + ap_base + 0.16)
    half_disc("vetrina", 0.0, z_t0 + 2.45, 0.56, td + ap_base + 0.12, td + ap_base + 0.16, seg=8)

    # Fusto ottagonale slanciato rastremato (z = 13.0..39.2 m) con fasce orizzontali e finestrelle
    z_s0 = z_t0 + 4.60      # 13.00 m
    h_sh = 26.20
    oct_lathe("intonaco_bianco", z_s0, [(0.0, 2.52), (h_sh, 2.08)])
    # 5 lievi ricorsi / fasce orizzontali sul fusto + finestrelle feritoie sulla faccia piatta fronte e retro
    for k in range(1, 6):
        zk = z_s0 + h_sh * k / 6.0
        rk = 2.52 - 0.44 * (k / 6.0)
        oct_lathe("statua", zk - 0.08, [(0.0, rk + 0.06), (0.16, rk + 0.06)])
    for zf in (17.5, 23.5, 29.5, 35.5):
        r_at = 2.52 - 0.44 * ((zf - z_s0) / h_sh)
        ap = r_at * math.cos(math.pi / 8)
        for s in (-1, 1):
            box("vetrina", -0.24, 0.24, zf, zf + 0.95, td + s * (ap + 0.01), td + s * (ap + 0.08))

    # 3. Ballatoio / galleria ottagonale aggettante (z = 39.2..42.4 m, identico a leuca_faro_2.jpg)
    z_g = z_s0 + h_sh       # 39.20 m
    oct_lathe("intonaco_bianco", z_g, [
        (0.0, 2.08), (0.35, 2.38), (0.85, 2.86), (1.35, 3.05), (1.75, 3.12),
        (1.95, 2.95), (2.95, 2.95), (3.12, 3.06), (3.12, 2.65), (2.00, 2.65)
    ])
    # piccola apertura sotto il cornicione del ballatoio (sulla faccia piatta frontale)
    ap_top = 2.08 * math.cos(math.pi / 8)
    box("ferro", -0.22, 0.22, z_g - 0.95, z_g - 0.25, td + ap_top + 0.01, td + ap_top + 0.08)

    # 4. Lanterna vetrata, ringhiera in ferro e cupola metallica con parafulmine (z = 42.32..48.4 m)
    z_l = z_g + 3.12        # 42.32 m
    # basamento metallico della lanterna
    cyl("ferro", 0.0, td, z_l - 0.30, z_l + 0.85, 1.98, 1.98, seg=16)
    # camminamento e ringhiera superiore in ferro attorno alla lanterna
    for k in range(16):
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        r_rail = 2.48
        p0 = (r_rail * math.cos(a0), z_l + 0.0, td + r_rail * math.sin(a0))
        p1 = (r_rail * math.cos(a0), z_l + 1.15, td + r_rail * math.sin(a0))
        p2 = (r_rail * math.cos(a1), z_l + 1.15, td + r_rail * math.sin(a1))
        tube("ferro", p0, p1, 0.025, 0.025, 4)
        tube("ferro", p1, p2, 0.032, 0.032, 4)
        tube("ferro", (p0[0], z_l + 0.60, p0[2]), (p2[0], z_l + 0.60, p2[2]), 0.02, 0.02, 4)
    # tamburo vetrato dell'ottica di Fresnel + 12 montanti in ferro
    cyl("vetrina", 0.0, td, z_l + 0.85, z_l + 3.05, 1.72, 1.72, seg=16)
    for k in range(12):
        a = 2 * math.pi * k / 12
        ca, sa = math.cos(a), math.sin(a)
        tube("ferro", (1.76 * ca, z_l + 0.85, td + 1.76 * sa), (1.76 * ca, z_l + 3.05, td + 1.76 * sa), 0.04, 0.04, 5)
    # cornicione della lanterna + cupola metallica patinata + aeratore + parafulmine
    cyl("ferro", 0.0, td, z_l + 3.05, z_l + 3.30, 1.95, 1.88, seg=16)
    lathe("bronzo_patina", 0.0, td, z_l + 3.30, [
        (0.0, 1.78), (0.55, 1.62), (1.10, 1.25), (1.52, 0.68), (1.75, 0.42)
    ], seg=16)
    cyl("ferro", 0.0, td, z_l + 5.05, z_l + 5.45, 0.44, 0.44, seg=12)
    ball("ferro", 0.0, z_l + 5.58, td, 0.24, 8)
    tube("ferro", (0.0, z_l + 5.75, td), (0.0, z_l + 6.95, td), 0.03, 0.015, 5)

    kit.build("leuca_faro")

    # Arredi CC0 di Poly Haven davanti al fabbricato (panchine classiche in legno e lanterne)
    bench = kit.prop("painted_wooden_bench", 380)
    lantern = kit.prop("street_lamp_02", 260)
    for sx in (-1, 1):
        p_b = kit.P(sx * 4.2, 0.0, 2.2)
        kit.place(bench, p_b[0], p_b[1], 0.0, rot=math.atan2(kit.frame[3], kit.frame[2]))
        p_l = kit.P(sx * 1.55, 2.95, 0.35)
        kit.place(lantern, p_l[0], p_l[1], p_l[2], rot=math.atan2(kit.frame[3], kit.frame[2]))


# ---- 6. Masseria Li Ragni (masseria fortificata salentina, base del clan) -----------
def masseria_li_ragni():
    kit.set_origin(0.0, 0.0)
    # Complesso fortificato a U attorno a un'aia in basolato (26 x 22 m, ingresso carraio aperto percorribile!)
    W_ALL = 12.6
    D_FRONT = 2.0      # muro di cinta frontale (d = +2.0)
    D_BACK = -19.5     # fondo corte

    # 1. Pavimentazione dell'aia centrale in basolato + stradello d'ingresso
    box("basolato", -W_ALL + 0.3, W_ALL - 0.3, -0.15, 0.06, D_BACK + 0.3, D_FRONT + 2.4)

    # 2. Muro di cinta fortificato frontale (h = 3.5 m) con grande portale ad arco percorribile in auto (4.4 m)
    aw = 2.25          # luce 4.5 m -> ci passa comodamente un'auto!
    z_imp = 2.55
    for s in (-1, 1):
        box("pietra", s * aw, s * W_ALL, 0.0, 3.55, D_FRONT - 0.75, D_FRONT)
        box("zoccolo", s * (aw - 0.04), s * (W_ALL + 0.06), 0.0, 1.05, D_FRONT - 0.80, D_FRONT + 0.08)
        box("pietra", s * (aw - 0.06), s * (W_ALL + 0.12), 3.55, 3.78, D_FRONT - 0.86, D_FRONT + 0.14)
        # pilastri del portale rialzati con pinnacoli a pigna/sfera
        box("pietra", s * (aw + 0.05), s * (aw + 0.95), 0.0, 5.15, D_FRONT - 0.85, D_FRONT + 0.22)
        box("statua", s * (aw - 0.02), s * (aw + 1.04), 5.15, 5.38, D_FRONT - 0.90, D_FRONT + 0.30)
        lathe("statua", s * (aw + 0.50), D_FRONT - 0.30, 5.38, [
            (0.0, 0.24), (0.18, 0.28), (0.50, 0.22), (0.78, 0.05)
        ], seg=8)
    # pennacchi sopra l'arco del portale + fastigio con targa MASSERIA LI RAGNI
    parc = kit.arc_pts(0.0, z_imp, aw, 1.55, 0.0, math.pi, 14)
    for i in range(14):
        p0, p1 = parc[i], parc[i + 1]
        prism("pietra", [p0, p1, (p1[0], 5.15), (p0[0], 5.15)], D_FRONT - 0.75, D_FRONT)
    arch_band("statua", 0.0, z_imp, aw + 0.34, 1.89, 0.34, D_FRONT - 0.80, D_FRONT + 0.18, n=14)
    prism("statua", [(-0.22, z_imp + 1.48), (0.22, z_imp + 1.48),
                     (0.32, z_imp + 2.02), (-0.32, z_imp + 2.02)], D_FRONT - 0.82, D_FRONT + 0.26)
    box("statua", -aw - 0.15, aw + 0.15, 5.15, 5.42, D_FRONT - 0.84, D_FRONT + 0.28)
    # timpano curvo del portale + targa incisa
    half_disc("pietra", 0.0, 5.42, 1.75, D_FRONT - 0.65, D_FRONT + 0.10, seg=12)
    arch_band("statua", 0.0, 5.42, 1.92, 1.92, 0.22, D_FRONT - 0.68, D_FRONT + 0.18, n=12)
    box("statua", -1.95, 1.95, 4.46, 5.04, D_FRONT, D_FRONT + 0.12)
    kit.inscription("MASSERIA LI RAGNI", -1.78, 1.78, 4.75, 0.24, D_FRONT + 0.135, "lettere")

    # 3. Torre fortificata / Torre Colombaia sull'angolo sinistro (x in [-12.6, -6.2], d in [-6.5, 0.2], h = 13.8 m)
    tx0, tx1, td0, td1 = -12.6, -6.2, -6.5, 0.2
    # scarpata / basamento a scarpa fortificato (tipico delle masserie fortificate salentine!)
    prism("zoccolo", [(tx0 - 0.45, 0.0), (tx1 + 0.45, 0.0), (tx1, 3.2), (tx0, 3.2)], td0 - 0.45, td1 + 0.45)
    box("pietra", tx0, tx1, 3.2, 12.6, td0, td1)
    # toro marcapiano che separa la scarpata dal fusto
    box("statua", tx0 - 0.14, tx1 + 0.14, 3.12, 3.44, td0 - 0.14, td1 + 0.14)
    # beccatelli e piombatoi / caditoie in cima alla torre + merlatura bassa
    box("pietra", tx0 - 0.36, tx1 + 0.36, 12.6, 13.65, td0 - 0.36, td1 + 0.36)
    box("statua", tx0 - 0.42, tx1 + 0.42, 13.65, 13.88, td0 - 0.42, td1 + 0.42)
    # mensole/beccatelli lungo tutti e 4 i lati della torre
    for mx in (-12.0, -10.8, -9.6, -8.4, -7.2):
        for md in (td1, td0 - 0.32):
            box("zoccolo", mx - 0.18, mx + 0.18, 11.85, 12.60, md, md + 0.32)
    for md in (-5.8, -4.4, -3.0, -1.6, -0.4):
        for mx in (tx0 - 0.32, tx1):
            box("zoccolo", mx, mx + 0.32, 11.85, 12.60, md - 0.18, md + 0.18)
    # finestrelle ferrate e feritoie della torre
    for wz in (5.6, 9.2):
        box("pietra", -10.1, -8.7, wz, wz + 1.45, td1, td1 + 0.16)
        box("grata", -9.9, -8.9, wz + 0.12, wz + 1.32, td1 + 0.12, td1 + 0.18)
        box("pietra", tx1, tx1 + 0.16, wz, wz + 1.45, -3.9, -2.5)
        box("grata", tx1 + 0.12, tx1 + 0.18, wz + 0.12, wz + 1.32, -3.7, -2.7)

    # 4. Corpo padronale a due piani sul fondo dell'aia (x in [-12.6, +12.6], d in [-19.5, -11.5], H = 7.8 m)
    H_MAIN = 7.8
    D_FAC = -11.5
    box("intonaco_bianco", -W_ALL, W_ALL, 0.0, H_MAIN, D_BACK, D_FAC)
    box("zoccolo", -W_ALL - 0.06, W_ALL + 0.06, 0.0, 1.15, D_BACK - 0.06, D_FAC + 0.08)
    box("pietra", -W_ALL - 0.08, W_ALL + 0.08, 4.05, 4.30, D_BACK - 0.08, D_FAC + 0.14)
    # cornicione sommitale a gradini posato A FILO di D_FAC (non a d = 0!)
    box("pietra", -W_ALL - 0.10, W_ALL + 0.10, H_MAIN - 0.35, H_MAIN - 0.05, D_BACK - 0.10, D_FAC + 0.22)
    box("pietra", -W_ALL - 0.22, W_ALL + 0.22, H_MAIN - 0.05, H_MAIN + 0.25, D_BACK - 0.22, D_FAC + 0.38)
    # parapetto del lastrico solare
    box("intonaco_bianco", -W_ALL, W_ALL, H_MAIN + 0.25, H_MAIN + 0.95, D_FAC - 0.30, D_FAC)
    box("intonaco_bianco", -W_ALL, W_ALL, H_MAIN, H_MAIN + 0.95, D_BACK, D_BACK + 0.30)
    box("pietra", -W_ALL - 0.06, W_ALL + 0.06, H_MAIN + 0.95, H_MAIN + 1.08, D_FAC - 0.36, D_FAC + 0.06)

    # Loggiato / porticato a 3 archi al piano terra del corpo padronale (piedritti aperti + portoni in legno visibili)
    for ax in (-5.2, 0.0, 5.2):
        for s in (-1, 1):
            box("pietra", ax + s * 1.22, ax + s * 1.56, 0.0, 2.35, D_FAC, D_FAC + 0.24)
        arch_band("pietra", ax, 2.35, 1.56, 1.22, 0.34, D_FAC, D_FAC + 0.26, n=12)
        box("legno", ax - 1.22, ax + 1.22, 0.06, 2.35, D_FAC + 0.02, D_FAC + 0.12)
        box("legno", ax - 0.04, ax + 0.04, 0.06, 2.35, D_FAC + 0.12, D_FAC + 0.16)
        half_disc("grata", ax, 2.35, 1.22, D_FAC + 0.04, D_FAC + 0.12, seg=10)
    # 5 finestre al primo piano del corpo padronale con persiane verdi
    for wx in (-8.8, -4.4, 0.0, 4.4, 8.8):
        box("pietra", wx - 0.80, wx + 0.80, 4.85, 6.75, D_FAC, D_FAC + 0.16)
        box("pietra", wx - 0.94, wx + 0.94, 4.70, 4.86, D_FAC, D_FAC + 0.32)
        box("pietra", wx - 0.94, wx + 0.94, 6.75, 6.94, D_FAC, D_FAC + 0.34)
        for s in (-1, 1):
            box("persiana", wx + s * 0.03, wx + s * 0.60, 4.90, 6.70, D_FAC + 0.14, D_FAC + 0.20)

    # Scala esterna in pietra nell'aia che sale al primo piano (lato sinistro, x in [-11.8, -8.2])
    box("pietra", -11.8, -8.8, 0.06, 4.15, D_FAC, D_FAC + 1.65)
    for i in range(14):
        box("pietra", -11.8, -10.3, 0.06, 0.29 * (i + 1), D_FAC + 1.65 + (13 - i) * 0.34, D_FAC + 1.99 + (13 - i) * 0.34)
    # muretto parapetto lungo la scala
    prism("pietra", [(-10.3, 0.95), (-10.3, 4.95), (-10.1, 4.95), (-10.1, 0.95)], D_FAC + 1.65, D_FAC + 6.45)

    # 5. Ala destra bassa (frantoio / stalle, x in [7.2, 12.6], d in [-11.5, 1.25], H = 4.4 m) + muro sinistro
    box("pietra", 7.2, W_ALL, 0.0, 4.40, D_FAC, D_FRONT - 0.70)
    box("zoccolo", 7.15, W_ALL + 0.06, 0.0, 1.05, D_FAC, D_FRONT - 0.65)
    box("statua", 7.10, W_ALL + 0.12, 4.40, 4.64, D_FAC, D_FRONT - 0.60)
    # grande arco del frantoio affacciato sull'aia
    box("pietra", 7.04, 7.22, 0.06, 2.35, -7.2, -3.6)
    box("legno", 7.10, 7.22, 0.06, 2.35, -6.9, -3.9)
    # muro di chiusura sul fianco sinistro tra la torre e il corpo padronale
    box("pietra", -W_ALL, -W_ALL + 0.65, 0.0, 3.55, D_FAC, td0)
    box("statua", -W_ALL - 0.08, -W_ALL + 0.72, 3.55, 3.76, D_FAC, td0)

    kit.build("masseria_li_ragni")

    # 6. Arredi CC0 di Poly Haven (botti d'olio/vino, cassette, panchina rustica, vasi di terracotta, lanterne)
    barrel = kit.prop("wine_barrel_01", 850)
    crate1 = kit.prop("wooden_crate_01", 380)
    crate2 = kit.prop("wooden_crate_02", 420)
    bench = kit.prop("painted_wooden_bench", 380)
    pot = kit.prop("planter_pot_clay", 260)
    succ = kit.prop("potted_plant_04", 340)
    lantern = kit.prop("street_lamp_02", 280)

    # Nota coordinate world: frame di default => (x, y, z) = (x, -d, z)
    # Lanterne ai lati del portale d'ingresso esterno (d = D_FRONT + 0.4 -> y = -2.4)
    for s in (-1, 1):
        kit.place(lantern, s * (aw + 0.50), -(D_FRONT + 0.35), 3.20)
        kit.place(pot, s * (aw + 1.15), -(D_FRONT + 0.45), 0.0, scale=1.9)
        kit.place(succ, s * (aw + 1.15), -(D_FRONT + 0.45), 0.38, scale=1.6)
    # Botti e casse vicino al frantoio dentro la corte (visibili anche dal portale d'ingresso!)
    kit.place(barrel, 5.8, 5.8, 0.06, rot=0.3, scale=1.1)
    kit.place(barrel, 6.2, 6.8, 0.06, rot=1.6, scale=1.05)
    kit.place(barrel, 5.1, 6.4, 0.06, rot=2.4, scale=1.0)
    kit.place(crate2, 6.2, 8.2, 0.06, rot=0.15, scale=1.15)
    kit.place(crate1, 6.1, 9.3, 0.06, rot=-0.25, scale=1.2)
    kit.place(crate1, 6.15, 9.3, 0.48, rot=0.2, scale=1.15)
    # Panchina e vasi davanti al corpo padronale (d = -10.2 -> y = 10.2)
    kit.place(bench, -2.6, 10.2, 0.06, rot=math.pi)
    kit.place(bench, 2.6, 10.2, 0.06, rot=math.pi)
    kit.place(pot, -7.2, 10.5, 0.06, scale=1.8)
    kit.place(pot, 6.4, 10.5, 0.06, scale=1.8)


    # 3. Arredi CC0 di Poly Haven (panchine sotto la pensilina, cestini, lampioni e piante nelle fioriere)
    bench = kit.prop("modular_street_seating", 360, key="panchina", keep=lambda n: n in (
        "arm_rest_01", "arm_rest_02", "back_support_l", "back_support_r", "crossbar", "legs_double", "legs_single",
        "seat", "seat_back", "suspended_support_01"))
    bin_ = kit.prop("metal_trash_can", 110, key="cestino", keep=lambda n: n in (
        "metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"))
    lamp = kit.prop("street_lamp_01", 380)
    plant_succ = kit.prop("potted_plant_04", 260)

    ang_f = math.atan2(kit.frame[3], kit.frame[2])
    for bx in (-10.4, -2.6, 5.2, 13.0):
        p = kit.P(bx, 0.55, -D - 1.25)
        kit.place(bench, p[0], p[1], p[2], rot=ang_f + math.pi)
    for bx in (-6.5, 9.1):
        p = kit.P(bx, 0.55, -D - 1.20)
        kit.place(bin_, p[0], p[1], p[2])
    for lx in (-17.8, 17.8):
        p = kit.P(lx, 0.55, D_PLAT + 0.90)
        kit.place(lamp, p[0], p[1], p[2], rot=ang_f, scale=1.15)
    for fx in (-4.80, -1.68, 1.68, 4.80):
        p = kit.P(fx, 0.56, 0.54)
        kit.place(plant_succ, p[0], p[1], p[2], scale=1.65)


# ---- 8. Piazza Fortunato Cesari / Villetta, Galatina --------------------------------
# colori e texture proprie della Villetta (prato, siepe e fiori generati qui sotto; giostre a tinta unita)
kit.COLORS.update({"villa_prato": (0.30, 0.42, 0.17), "villa_siepe": (0.13, 0.24, 0.10), "villa_fiori": (0.30, 0.40, 0.18),
                   "villa_ghiaia": (0.50, 0.48, 0.45), "villa_gomma": (0.16, 0.36, 0.20), "villa_verde": (0.22, 0.42, 0.27), "villa_blu": (0.10, 0.30, 0.62), "villa_marmo": (0.78, 0.78, 0.76),
                   "giostra_rossa": (0.62, 0.10, 0.08), "giostra_gialla": (0.85, 0.62, 0.10), "giostra_blu": (0.10, 0.25, 0.55)})
kit.TILE.update({"villa_prato": 3.0, "villa_siepe": 1.6, "villa_fiori": 1.5, "villa_ghiaia": 2.5})


def _villa_texture():
    """Prato rasato, siepe di bosso, aiuola fiorita e betonelle dei viali: texture generate (numpy), salvate in Modelli/textures."""
    rng = np.random.default_rng(31)

    def sfuma(n, celle):
        """Rumore morbido che si ripete senza cuciture: celle ingrandite e poi sfumate."""
        a = np.kron(rng.uniform(-1, 1, (celle, celle)), np.ones((n // celle, n // celle)))
        for _ in range(3):
            k = max(1, n // celle // 3)
            a = (a + np.roll(a, k, 0) + np.roll(a, -k, 0) + np.roll(a, k, 1) + np.roll(a, -k, 1)) / 5
        return a * 1.6

    out = {}
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    fili = rng.uniform(-1, 1, (n, n))
    fili = (fili + np.roll(fili, 1, 0) + np.roll(fili, 2, 0) + np.roll(fili, 3, 0)) / 4          # fili d'erba: tratti verticali
    t = np.array((0.36, 0.50, 0.21)) * (1 + 0.10 * sfuma(n, 8) + 0.07 * sfuma(n, 32) + 0.22 * fili)[..., None]
    t[..., 0] += 0.05 * np.clip(sfuma(n, 4), 0, 1)                                              # chiazze un po' più secche
    out["villa_prato"] = t
    n = 128
    foglie = np.kron(rng.uniform(-1, 1, (64, 64)), np.ones((2, 2)))
    foglie = (foglie + np.roll(foglie, 1, 0) + np.roll(foglie, 1, 1)) / 3 * 1.5
    t = np.array((0.17, 0.31, 0.14)) * (1 + 0.22 * foglie + 0.12 * sfuma(n, 8) + 0.05 * rng.uniform(-1, 1, (n, n)))[..., None]
    t[foglie > 0.7] = (0.27, 0.42, 0.19)                                                         # foglioline in luce
    t[foglie < -0.75] *= 0.7
    out["villa_siepe"] = t
    t = np.array((0.24, 0.40, 0.17)) * (1 + 0.2 * sfuma(n, 16) + 0.08 * rng.uniform(-1, 1, (n, n)))[..., None]
    for colore, quanti in (((0.80, 0.12, 0.14), 70), ((0.95, 0.78, 0.15), 50), ((0.93, 0.90, 0.86), 40), ((0.75, 0.25, 0.55), 40)):
        for _ in range(quanti):                                                                  # gerani, tagete, margherite, petunie
            cx, cy = rng.integers(0, n, 2)
            yy, xx = np.mgrid[0:n, 0:n]
            dx, dy = np.minimum(abs(xx - cx), n - abs(xx - cx)), np.minimum(abs(yy - cy), n - abs(yy - cy))
            t[dx * dx + dy * dy < rng.uniform(4, 11)] = colore
    out["villa_fiori"] = t
    grana = rng.uniform(-1, 1, (n, n))
    grana = (grana + np.roll(grana, 1, 0) + np.roll(grana, 1, 1)) / 3
    yy, xx = np.mgrid[0:n, 0:n]                                                                  # betonelle 16 x 32 cm a correre
    fila = yy // 8
    xs = (xx + (fila % 2) * 8) // 16
    tono = rng.uniform(-1, 1, (n // 8, n // 16 + 1))[fila, xs]
    t = np.array((0.60, 0.57, 0.54)) * (1 + 0.10 * tono + 0.10 * grana + 0.05 * sfuma(n, 8))[..., None]
    t[(yy % 8 == 0) | ((xx + (fila % 2) * 8) % 16 == 0)] *= 0.72
    out["villa_ghiaia"] = t
    immagini = {}
    for nome, t in out.items():
        h, w = t.shape[:2]
        if nome in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[nome])
        img = bpy.data.images.new(nome, w, h)
        img.pixels[:] = np.concatenate([np.clip(t, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32).ravel()
        img.filepath_raw = os.path.join(kit.HERE, "textures", "galatina_" + nome + ".png")
        img.file_format = "PNG"
        img.save()
        immagini[nome] = img
    return immagini


# pianta reale da OpenStreetMap (way 204653066, leisure=park "Piazza Fortunato Cesari"), metri dal punto del luogo (x = est, y = nord)
VILLA_OSM = [(-38.2, 41.8), (26.8, 53.0), (41.6, -36.1), (40.0, -41.1), (36.2, -44.9), (-25.2, -53.8), (-41.6, 40.3)]
VILLA_ROT = math.radians(9.8)          # il parco è un rettangolo girato di 9,8° rispetto al nord
# alberi della libreria del gioco, in coordinate del parco (u lungo il lato nord, v verso nord): finiscono nel campo "arredi"
VILLA_ALBERI = (
    [("pino_1" if i % 2 else "pino_2", u, v) for i, (u, v) in enumerate(
        [(-4.5, v) for v in (-38, -31.5, -22, -17, 17, 22)] + [(5.5, v) for v in (-38, -31.5, -22, -17, 17, 22, 31.5, 38)])] +
    [("leccio_1" if i % 2 else "leccio_2", u, v) for i, (u, v) in enumerate([
        (-22, -8), (-18, -19), (-10, -21), (-23, -34), (-13, -38), (-18, -31.5), (19, -7), (24, -18), (15, -21), (21, -34), (12, -38),
        (20, 8), (25, 18), (13, 20), (22, 33), (13, 37), (25, 39), (-25.5, 14.5), (-9, 19), (-16, 21), (-24, 37)])] +
    [("palma_1", u, v) for u, v in ((-21.4, 11.6), (-14.2, 11.6), (26, 5.5), (26, -5.5), (-25.5, -5.5), (-25.2, 5.5))])


def _villa_w(u, v):
    """coordinate del parco -> coordinate del modello (est, nord)."""
    c, s = math.cos(VILLA_ROT), math.sin(VILLA_ROT)
    return (u * c - v * s, u * s + v * c)


def _villa_scala(i):
    return round(0.9 + 0.2 * ((i * 37) % 10) / 10.0, 2)


def villa_arredi():
    """stringa per il campo "arredi" di world.json."""
    return ";".join("%s:%.1f,%.1f,%.2f" % ((n,) + tuple(round(q, 1) for q in _villa_w(u, v)) + (_villa_scala(i),))
                    for i, (n, u, v) in enumerate(VILLA_ALBERI))


def _rientra(poly, d):
    """poligono rimpicciolito di d metri (lati spostati verso l'interno)."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
        poly = poly[::-1]
    n, linee = len(poly), []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ln = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
        linee.append(((a[0] + nx * d, a[1] + ny * d), (b[0] - a[0], b[1] - a[1])))
    out = []
    for i in range(n):
        (p, r), (q, s) = linee[i - 1], linee[i]
        den = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den if abs(den) > 1e-9 else 1.0
        out.append((p[0] + r[0] * t, p[1] + r[1] * t))
    return out


def _prop_libreria(nome):
    """mesh di un oggetto della libreria del gioco (Resources/Salento/Props/<nome>.json) con le sue texture, per le anteprime."""
    import json
    radice = os.path.join(kit.HERE, "..", "Assets", "Salento", "Resources", "Salento")
    dati = json.load(open(os.path.join(radice, "Props", nome + ".json")))
    verts, facce, uv, indici = [], [], [], []
    for parte in dati["parts"]:
        o = len(verts)
        pv, pt, puv = parte["v"], parte["t"], parte.get("uv")
        verts += [(pv[k], pv[k + 2], pv[k + 1]) for k in range(0, len(pv), 3)]          # Unity (x, y, z) -> Blender (x, z, y)
        for k in range(0, len(pt), 3):
            tri = (pt[k], pt[k + 2], pt[k + 1])
            facce.append([j + o for j in tri])
            uv += [(puv[2 * j], puv[2 * j + 1]) if puv else (0.0, 0.0) for j in tri]
            indici.append(parte["m"])
    me = bpy.data.meshes.new("anteprima_" + nome)
    me.from_pydata(verts, [], facce)
    strato = me.uv_layers.new()
    for k, c in enumerate(uv):
        strato.data[k].uv = c
    for md in dati["materials"]:
        m = bpy.data.materials.get("anteprima_" + md["name"]) or bpy.data.materials.new("anteprima_" + md["name"])
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*md["color"], 1)
        bsdf.inputs["Roughness"].default_value = 0.9
        if md.get("tex") and not any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
            nodo.image = bpy.data.images.load(os.path.join(radice, "Textures", md["tex"] + ".png"), check_existing=True)
            m.node_tree.links.new(nodo.outputs["Color"], bsdf.inputs["Base Color"])
            if md.get("cutout"):
                m.node_tree.links.new(nodo.outputs["Alpha"], bsdf.inputs["Alpha"])
        me.materials.append(m)
    for p, k in zip(me.polygons, indici):
        p.material_index = k
        p.use_smooth = True
    me.update()
    return me


def galatina_villa():
    """Villetta (Piazza Fortunato Cesari): il giardino vero, un rettangolo di 65 x 95 m con la pianta presa da OpenStreetMap.
    Da OSM: contorno, posto del monumento all'aviatore, area giochi, bagni, fontanella e tettoia. Dalle foto degli articoli locali
    (pianetalecce.it, galatina24.it): monumento a Cesari, cancellata su muretto, bagni verdi, gomma verde dei giochi, fontanella.
    Viali, piazzale, aiuole e arredi sono un disegno verosimile; la statua di San Francesco è generica (nessuna foto trovata). Gli alberi NON sono nel modello: li mette il gioco
    dalla libreria (campo "arredi" del luogo in world.json; la stringa la stampa questo script)."""
    W = _villa_w
    kit.set_frame(W(-1, 0), W(1, 0))               # x = u, d = -v: le "facciate" guardano a sud
    Z = 0.09                                       # quota dei viali

    def qui(u=0.0, v=0.0):                         # sposta l'origine del kit in un punto del parco
        kit.frame[0], kit.frame[1] = W(u, v)

    def piano(mat, pts, z0, z1):
        slab(mat, [W(u, v) for u, v in pts], z0, z1)

    def rett(mat, u0, u1, v0, v1, z0, z1):
        piano(mat, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1)

    c, s = math.cos(-VILLA_ROT), math.sin(-VILLA_ROT)
    osm = [(x * c - y * s, x * s + y * c) for x, y in VILLA_OSM]
    bordo = _rientra(osm, 2.6)                     # il marciapiede della strada entra per un paio di metri nel poligono OSM
    dentro = _rientra(osm, 2.95)

    # 1. Fondo in betonelle; recinzione come nelle foto: muretto in pietra e cancellata in ferro, pilastri ai varchi
    piano("villa_ghiaia", bordo, -0.12, Z)
    n = len(bordo)

    def varco(u, v, orizz):
        return abs(u - 0.5) < 3.0 if orizz else (abs(v) < 3.0 or abs(v - 26.5) < 2.3 or abs(v + 27.0) < 2.3)

    for i in range(n):
        a, b, a2, b2 = bordo[i], bordo[(i + 1) % n], dentro[i], dentro[(i + 1) % n]
        ln = math.dist(a, b)
        orizz = abs(b[0] - a[0]) > abs(b[1] - a[1])
        k = max(1, int(ln / 0.5))
        lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        pieno = [not varco(*lerp(a, b, (j + 0.5) / k), orizz) for j in range(k)]
        j = 0
        while j < k:
            if not pieno[j]:
                j += 1
                continue
            j0 = j
            while j < k and pieno[j]:
                j += 1
            t0, t1 = j0 / k, j / k
            q4 = [lerp(a, b, t0), lerp(a, b, t1), lerp(a2, b2, t1), lerp(a2, b2, t0)]
            piano("pietra", q4, Z, 0.62)
            piano("zoccolo", [lerp(q4[0], q4[3], -0.12), lerp(q4[1], q4[2], -0.12), lerp(q4[1], q4[2], 1.12), lerp(q4[0], q4[3], 1.12)], 0.62, 0.7)
            m0, m1 = lerp(q4[0], q4[3], 0.5), lerp(q4[1], q4[2], 0.5)
            for zz in (0.82, 1.82):
                tube("ferro", (m0[0], zz, -m0[1]), (m1[0], zz, -m1[1]), 0.022, seg=3)
            nb = max(1, int(math.dist(m0, m1) / 0.8))
            for jb in range(nb + 1):
                bu, bv = lerp(m0, m1, jb / nb)
                grosso = jb % 4 == 0
                tube("ferro", (bu, 0.7, -bv), (bu, 2.05 if grosso else 1.95, -bv), 0.03 if grosso else 0.014, seg=3)
            for t, estremo in ((t0, j0 > 0), (t1, j < k)):
                if estremo:                         # pilastro del varco con cappello a punta
                    pu, pv = lerp(lerp(a, b, t), lerp(a2, b2, t), 0.5)
                    qui(pu, pv)
                    box("pietra", -0.3, 0.3, Z, 2.0, -0.3, 0.3)
                    box("zoccolo", -0.36, 0.36, 2.0, 2.1, -0.36, 0.36)
                    lathe("pietra", 0.0, 0.0, 2.1, [(0.0, 0.3), (0.12, 0.26), (0.34, 0.0)], seg=4)
                    qui()
    qui()

    # 2. Aiuole a prato con cordolo in carparo; in mezzo i viali (4 m i due principali in croce, 3 m gli altri)
    aiuole = [
        [(-27.5, 2), (-22.6, 2), (-22.6, 13.5), (-1.5, 13.5), (-1.5, 25), (-27.5, 25), (-27.5, 23), (-21, 23), (-21, 18), (-27.5, 18)],
        [(-27.5, 33), (-19.5, 33), (-19.5, 41), (-27.5, 41)],
        [(14, 2), (28.5, 2), (28.5, 25), (2.5, 25), (2.5, 13.5), (14, 13.5)],
        [(2.5, 28), (28.5, 28), (28.5, 41), (2.5, 41)],
        [(-27.5, -25.5), (-1.5, -25.5), (-1.5, -13.5), (-13, -13.5), (-13, -2), (-27.5, -2)],
        [(-27.5, -42.5), (-1.5, -42.5), (-1.5, -28.5), (-27.5, -28.5)],
        [(2.5, -25.5), (28.5, -25.5), (28.5, -2), (14, -2), (14, -13.5), (2.5, -13.5)],
        [(2.5, -42.5), (26, -42.5), (28.5, -40), (28.5, -28.5), (2.5, -28.5)],
    ]
    for a in aiuole:
        piano("zoccolo", a, Z - 0.02, Z + 0.15)
        piano("villa_prato", _rientra(a, 0.22), Z + 0.1, Z + 0.21)
    ZP = Z + 0.2                                   # quota del prato
    # siepi basse di bosso lungo i due viali principali, fasce fiorite attorno al piazzale
    for su in (-1, 1):
        for v0, v1 in ((14.2, 24.4), (28.6, 40.4), (-24.9, -14.2), (-41.9, -29.1)):
            if su < 0 and v0 > 26:
                continue                            # a nord-ovest ci sono i giochi
            rett("villa_siepe", 0.5 + su * 2.4, 0.5 + su * 2.95, v0, v1, ZP, ZP + 0.5)
        for sv in (-1, 1):
            if su < 0 and sv > 0:
                continue                            # lì c'è lo slargo del monumento
            rett("villa_siepe", *sorted((0.5 + su * 14.6, 0.5 + su * 27.3)), *sorted((sv * 2.4, sv * 2.95)), ZP, ZP + 0.5)
            rett("villa_fiori", *sorted((0.5 + su * 14.0, 0.5 + su * 15.1)), *sorted((sv * 3.4, sv * 15.1)), ZP, ZP + 0.12)
        for sv in (-1, 1):
            u1 = 0.5 + su * (14.0 if (su > 0 or sv < 0) else 22.5)
            rett("villa_fiori", *sorted((0.5 + su * 3.4, u1)), *sorted((sv * 14.0, sv * 15.1)), ZP, ZP + 0.12)
    # cespugli di oleandro
    for bu, bv in ((-24, -15), (-7, -34), (25, -30), (20, -14), (24, 12), (8, 34), (-20, 16), (-6, 16.5), (-23.5, 39.5), (8, -19)):
        lathe("villa_siepe", bu, -bv, ZP, [(0.0, 0.5), (0.5, 0.95), (1.1, 1.0), (1.6, 0.7), (1.9, 0.25)], seg=7)
        lathe("villa_fiori", bu, -bv, ZP + 1.12, [(0.0, 0.78), (0.3, 0.55), (0.47, 0.2)], seg=7)

    # 3. Piazzale centrale in basolato (27 x 27 m) con fascia chiara, e slargo del monumento
    rett("pietra", -13, 14, -13.5, 13.5, Z - 0.02, Z + 0.025)
    rett("basolato", -12.5, 13.5, -13, 13, Z, Z + 0.035)
    rett("pietra", -22.6, -13, 2, 13.5, Z - 0.02, Z + 0.025)
    rett("basolato", -22.2, -13.0, 2.4, 13.1, Z, Z + 0.035)
    for pu in (-21.6, -14.9):                       # due siepi squadrate ai lati del monumento (foto)
        rett("villa_siepe", pu, pu + 1.7, 7.9, 9.0, Z + 0.03, 1.15)
    for pu in (-21.4, -14.2):                       # tondi di terra per le due palme
        lathe("zoccolo", pu, -11.0, Z, [(0.0, 0.85), (0.1, 0.85), (0.1, 0.7)], seg=10)
        lathe("terra", pu, -11.0, Z, [(0.0, 0.7), (0.08, 0.7)], seg=10)

    # 4. Monumento al S.Ten. Pilota Fortunato Cesari M.O.V.M. (nodo OSM "memorial"), rifatto sulle foto di pianetalecce.it
    # (13.12.2024, "Monumento Fortunato Cesari prima"): disco di marmo con aquila e volute su una base dipinta d'azzurro,
    # pedana rialzata con bordo di marmo, muretto bianco dietro, colonnine in ghisa con catene, fioriere. Testo trascritto.
    mu, mv = -17.8, 7.2
    pedana = [(mu - 3.6, mv + 1.7), (mu + 3.6, mv + 1.7), (mu + 3.6, mv - 1.2), (mu + 2.2, mv - 2.7), (mu - 2.2, mv - 2.7), (mu - 3.6, mv - 1.2)]
    piano("villa_marmo", pedana, Z, 0.3)
    piano("pietra", _rientra(pedana, 0.2), 0.28, 0.33)
    qui(mu, mv)
    box("intonaco_bianco", -3.45, 3.45, 0.3, 1.25, -1.6, -1.35)                 # muretto bianco di fondo
    box("villa_marmo", -3.5, 3.5, 1.25, 1.31, -1.65, -1.3)
    box("villa_blu", -1.35, 1.35, 0.33, 1.45, -0.3, 0.3)                        # base dipinta d'azzurro
    box("villa_marmo", -1.43, 1.43, 1.45, 1.53, -0.37, 0.37)
    zc, rd = 2.36, 0.85
    kit.disc("villa_marmo", 0.0, zc, rd, -0.09, 0.09, seg=28)
    arch_band("lettere", 0.0, zc, rd - 0.05, rd - 0.05, 0.012, 0.09, 0.094, n=28, t0=0.0, t1=2 * math.pi)
    for sg in (-1, 1):                              # volute ai lati
        prism("villa_marmo", [(sg * 0.62, 1.53), (sg * 1.42, 1.53), (sg * 1.42, 1.74), (sg * 1.2, 1.98), (sg * 0.86, 2.02)], -0.08, 0.08)
        kit.spiral("lettere", sg * 1.14, 1.76, 0.2, 0.08, 0.086, s=sg, turns=2.2, t=0.03)
    for sg in (-1, 1):                              # aquila dell'Aeronautica incisa in alto
        tube("lettere", (sg * 0.02, zc + 0.69, 0.093), (sg * 0.17, zc + 0.72, 0.093), 0.014, 0.004, 4)
    for riga, (testo, mezza, alto) in enumerate((
            ("S. TENENTE PILOTA", 0.34, 0.05), ("FORTUNATO CESARI", 0.5, 0.085), ("MEDAGLIA D'ORO", 0.33, 0.05),
            ("AL VALORE MILITARE", 0.4, 0.05), ("ARDITO PILOTA", 0.3, 0.05), ("DA RICOGNIZIONE STRATEGICA", 0.58, 0.05),
            ("LA SUA BALDA GIOVINEZZA", 0.54, 0.05), ("IMMOLO' PER LA PATRIA NOSTRA", 0.64, 0.05), ("CIELO DEL LAGO AUASA", 0.48, 0.05),
            ("8 NOVEMBRE 1936", 0.36, 0.05), ("GALATINA RICONOSCENTE", 0.5, 0.05), ("ONORA IL SUO MARTIRIO", 0.48, 0.05),
            ("7 GIUGNO 1998", 0.3, 0.05))):
        zr = zc + 0.57 - riga * 0.085 - (0.02 if riga > 0 else 0) - (0.02 if riga > 1 else 0) - (0.03 if riga > 3 else 0) - (0.03 if riga > 9 else 0)
        kit.inscription(testo, -mezza, mezza, zr, alto, 0.094, "lettere")
    for lato in (-1, 1):                            # colonnine in ghisa con catena agli angoli davanti
        pali = [(lato * 3.35, 1.0), (lato * 2.75, 1.9), (lato * 2.0, 2.5)]
        for bx, bd in pali:
            cyl("ferro", bx, bd, 0.33, 1.1, 0.07, 0.055, 6)
            ball("ferro", bx, 1.16, bd, 0.09, 6)
        for (x0, d0), (x1, d1) in zip(pali, pali[1:]):
            pts = [(x0 + (x1 - x0) * q / 3.0, 0.98 - 0.15 * math.sin(math.pi * q / 3.0), d0 + (d1 - d0) * q / 3.0) for q in range(4)]
            for a, b in zip(pts, pts[1:]):
                tube("ferro", a, b, 0.018, 0.018, 4)
        for fx, fd in ((lato * 2.6, 0.9), (lato * 1.0, 2.0)):     # fioriere in pietra con crisantemi bianchi
            box("pietra", fx - 0.45, fx + 0.45, 0.33, 0.68, fd - 0.2, fd + 0.2)
            lathe("intonaco_bianco", fx, fd, 0.66, [(0.0, 0.36), (0.08, 0.4), (0.16, 0.3), (0.2, 0.0)], seg=7, squash=0.5)
    qui()

    # 5. Statua di San Francesco al centro del piazzale. ATTENZIONE: la statua esiste (ne parlano gli articoli locali) ma non ho
    # trovato foto né il punto esatto: figura e piedistallo sono generici, da rifare appena c'è una foto.
    qui(0.5, 0.0)
    lathe("zoccolo", 0.0, 0.0, Z, [(0.0, 3.2), (0.3, 3.2), (0.3, 2.95)], seg=20)
    lathe("villa_prato", 0.0, 0.0, Z, [(0.0, 2.95), (0.26, 2.95), (0.34, 0.0)], seg=20)
    lathe("villa_fiori", 0.0, 0.0, Z, [(0.3, 2.75), (0.4, 2.6), (0.4, 1.7), (0.34, 1.55)], seg=20)
    box("zoccolo", -0.9, 0.9, Z + 0.3, 0.75, -0.9, 0.9)
    box("pietra", -0.62, 0.62, 0.75, 2.05, -0.62, 0.62)
    box("zoccolo", -0.72, 0.72, 2.05, 2.2, -0.72, 0.72)
    kit.statue(0.0, 2.2, 0.0, h=1.9)
    qui()

    # 6. Area giochi (nodo OSM "playground") su gomma verde con macchia gialla e altalena in legno, come nella foto di galatina24.it: altalena, scivolo, giostrina, due molle
    piano("zoccolo", [(-18, 28), (-3.5, 28), (-3.5, 41), (-18, 41)], Z - 0.02, Z + 0.05)
    piano("villa_gomma", _rientra([(-18, 28), (-3.5, 28), (-3.5, 41), (-18, 41)], 0.15), Z, Z + 0.07)
    zg = Z + 0.07
    piano("giostra_gialla", [(-10.5 + (1.45 + 0.45 * math.sin(5 * q * math.pi / 15)) * math.cos(q * math.pi / 15),
                              33.3 + (1.45 + 0.45 * math.sin(5 * q * math.pi / 15)) * math.sin(q * math.pi / 15)) for q in range(30)], zg - 0.02, zg + 0.008)
    ax, ay, rot = -7.3, 37.6, math.radians(0)
    cr, sr = math.cos(rot), math.sin(rot)

    def g(lx, ly, z):                               # punto locale dei giochi -> (x, z, d) del kit
        return (ax + lx * cr - ly * sr, z, -(ay + lx * sr + ly * cr))

    for ex in (-1.5, 1.5):
        for ey in (-0.8, 0.8):
            tube("legno", g(ex, ey, zg), g(ex, 0.0, 2.35), 0.075, seg=4)
    tube("legno", g(-1.75, 0.0, 2.38), g(1.75, 0.0, 2.38), 0.09, seg=4)
    for sx in (-0.7, 0.7):
        for e in (-0.22, 0.22):
            tube("ferro", g(sx + e, 0.0, 2.33), g(sx + e, 0.0, 0.66), 0.012, seg=4)
        kit.add("giostra_gialla", [kit.P(*g(sx + ux, uy, z)) for z in (0.6, 0.66) for ux, uy in ((-0.25, -0.12), (0.25, -0.12), (0.25, 0.12), (-0.25, 0.12))],
                [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    bx, by, brot = -14.6, 39.6, math.radians(180)
    bc, bs = math.cos(brot), math.sin(brot)

    def gs(lx, ly, z):
        return (bx + lx * bc - ly * bs, z, -(by + lx * bs + ly * bc))

    for e in (-0.28, 0.28):
        tube("giostra_blu", gs(e, 0.0, zg), gs(e, 0.9, 1.75), 0.035, seg=5)                      # scaletta
        tube("giostra_blu", gs(e, 0.9, zg), gs(e, 0.9, 2.35), 0.035, seg=5)
        tube("giostra_blu", gs(e, 1.6, zg), gs(e, 1.6, 2.35), 0.035, seg=5)
        tube("giostra_blu", gs(e, 0.9, 2.35), gs(e, 1.6, 2.35), 0.03, seg=5)
        tube("giostra_gialla", gs(e, 1.6, 1.82), gs(e, 3.9, 0.42), 0.04, seg=5)                  # sponde della discesa
    for k in range(5):
        tube("giostra_blu", gs(-0.28, 0.15 + k * 0.17, 0.42 + k * 0.26), gs(0.28, 0.15 + k * 0.17, 0.42 + k * 0.26), 0.022, seg=4)
    for (y0, z0), (y1, z1) in (((0.9, 1.7), (1.6, 1.7)), ((1.6, 1.7), (3.9, 0.3))):
        kit.add("giostra_rossa" if y0 < 1.0 else "cromo",
                [kit.P(*gs(e, yy, zz + dz)) for dz in (0.0, 0.05) for e, yy, zz in ((-0.28, y0, z0), (0.28, y0, z0), (0.28, y1, z1), (-0.28, y1, z1))],
                [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
    # giostrina girevole
    gu, gv = -14.2, 32.6
    cyl("ferro", gu, -gv, zg, zg + 0.3, 0.12, 0.12, 8)
    lathe("giostra_blu", gu, -gv, zg + 0.3, [(0.0, 1.25), (0.07, 1.25), (0.07, 0.0)], seg=14)
    cyl("giostra_gialla", gu, -gv, zg + 0.37, zg + 1.05, 0.06, 0.06, 6)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        ca, sa = math.cos(a), math.sin(a)
        e = (gu + 1.15 * ca, zg + 0.95, -(gv + 1.15 * sa))
        tube("giostra_gialla", (gu + 1.15 * ca, zg + 0.37, -(gv + 1.15 * sa)), e, 0.025, seg=5)
        tube("giostra_gialla", e, (gu, zg + 0.95, -gv), 0.025, seg=5)
    # due giochi a molla
    for (mu, mv), col in (((-6.2, 31.3), "giostra_rossa"), ((-6.6, 34.2), "giostra_blu")):
        cyl("ferro", mu, -mv, zg, zg + 0.38, 0.1, 0.08, 6)
        box(col, mu - 0.14, mu + 0.14, zg + 0.38, zg + 0.62, -mv - 0.5, -mv + 0.5)
        box(col, mu - 0.12, mu + 0.12, zg + 0.62, zg + 0.95, -mv + 0.22, -mv + 0.5)
        tube("ferro", (mu - 0.3, zg + 0.8, -mv + 0.32), (mu + 0.3, zg + 0.8, -mv + 0.32), 0.02, seg=5)

    # 7. Fontanella in bronzo ossidato su base tonda di pietra (nodo OSM "drinking_water"; foto di galatina24.it, luglio 2021)
    fx, fy = -10.6, 29.2
    lathe("pietra", fx, -fy, zg, [(0.0, 0.42), (0.22, 0.42), (0.26, 0.36), (0.26, 0.0)], seg=10)
    lathe("bronzo_patina", fx, -fy, zg + 0.26, [(0.0, 0.11), (0.05, 0.11), (0.08, 0.08), (0.62, 0.065), (0.66, 0.1), (0.72, 0.1), (0.76, 0.06), (0.78, 0.0)], seg=8)

    # 8. Bagni pubblici (nodo OSM "toilets"): casotto dipinto di verde con tetto piano sporgente, come si vede dietro al monumento
    u0, u1, v0, v1 = -23.4, -19.8, 28.6, 31.2
    box("villa_verde", u0, u1, Z, 2.55, -v1, -v0)
    box("villa_verde", u0 - 0.45, u1 + 0.45, 2.55, 2.85, -v1 - 0.45, -v0 + 0.45)
    box("zoccolo", u0 - 0.4, u1 + 0.4, 2.85, 2.9, -v1 - 0.4, -v0 + 0.4)
    for du in (u0 + 0.45, u1 - 1.35):
        box("persiana", du, du + 0.9, Z, 2.1, -v0, -v0 + 0.06)
    box("grata", (u0 + u1) / 2 - 0.3, (u0 + u1) / 2 + 0.3, 1.75, 2.1, -v0, -v0 + 0.05)

    # 9. Tettoia in legno (edificio OSM "roof", 3,7 x 2,3 m) su una piazzola del viale di ponente
    for pu in (-25.6, -22.2):
        for pv in (19.3, 21.4):
            box("legno", pu - 0.07, pu + 0.07, Z, 2.45, -pv - 0.07, -pv + 0.07)
    for pv in (19.3, 21.4):
        box("legno", -26.0, -21.8, 2.45, 2.6, -pv - 0.06, -pv + 0.06)
    for k in range(9):
        pu = -25.9 + k * 0.5
        box("legno", pu - 0.05, pu + 0.05, 2.6, 2.7, -21.8, -18.9)
    box("tenda_verde", -26.0, -21.8, 2.7, 2.74, -21.85, -18.85)

    ob = kit.build("galatina_villa")
    for nome, img in _villa_texture().items():
        m = ob.data.materials[ob.data.materials.find(nome)]
        nodo = m.node_tree.nodes.new("ShaderNodeTexImage")
        nodo.image = img
        m.node_tree.links.new(nodo.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

    # 10. Arredi CC0 di Poly Haven: lampioni, panchine, cestini
    lamp = kit.prop("street_lamp_01", 220)
    bench = kit.prop("painted_wooden_bench", 200)
    bin_ = kit.prop("metal_trash_can", 110, key="cestino", keep=lambda n: n in (
        "metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right"))

    def metti(me, u, v, rot=0.0, scale=1.0, z=Z):
        x, y = W(u, v)
        kit.place(me, x, y, z, rot=rot + VILLA_ROT, scale=scale)

    for u, v in ((-12, 12.5), (13, 12.5), (-12, -12.5), (13, -12.5), (-1.1, 20), (2.1, 34), (2.1, -20), (-1.1, -34), (21, 1.6), (-26, -1.6),
                 (-29.6, -44.3), (29.6, -41), (30.2, 43), (-29.6, 43), (-29.8, -14), (30.3, 14), (-4.2, 28.6)):
        metti(lamp, u, v, scale=1.2)
    N, S, E, O = math.pi, 0.0, -math.pi / 2, math.pi / 2          # da che parte guarda la panchina
    for u, v, r in ((-6.5, 12.6, S), (7.5, 12.6, S), (-6.5, -12.6, N), (7.5, -12.6, N), (13.1, 7, O), (13.1, -7, O), (-12.1, -7, E),
                    (-1.0, 18.5, E), (2.0, -18.5, O), (-1.0, -37, E), (2.0, 37, O), 
                    (-17.2, 30.5, E), (-11, 28.7, N), (-24.8, 20.4, E), (-23.0, 20.4, O), (20, -1.4, N), (-20, -1.4, N)):
        metti(bench, u, v, rot=r)
    for u, v in ((-11.2, 12.4), (12.2, -12.4), (-0.9, 22), (1.9, -22), (-4.4, 29.4), (-13.5, 3.2)):
        metti(bin_, u, v)

    # anteprima degli alberi (solo per le immagini): gli stessi della libreria del gioco, letti dai loro JSON e messi
    # nella collezione "Riferimento", che non viene esportata
    rif = bpy.data.collections.get("Riferimento")
    if not rif:
        rif = bpy.data.collections.new("Riferimento")
        bpy.context.scene.collection.children.link(rif)
    for o in list(rif.objects):
        if o.name.startswith("anteprima_"):
            bpy.data.objects.remove(o)
    libreria = {}
    for i, (nome, u, v) in enumerate(VILLA_ALBERI):
        if nome not in libreria:
            libreria[nome] = _prop_libreria(nome)
        ob = bpy.data.objects.new("anteprima_" + nome, libreria[nome])
        ob.location = (*W(u, v), 0.0)
        ob.rotation_euler = (0, 0, -math.radians(i * 67 % 360))
        ob.scale = (_villa_scala(i),) * 3
        rif.objects.link(ob)
    print("ARREDI " + villa_arredi())


WHAT = {
    "lecce_porta_napoli": porta_napoli,
    "lecce_santoronzo": santoronzo,
    "galatina_casa_nonna": casa_nonna,
    "leuca_faro": leuca_faro,
    "masseria_li_ragni": masseria_li_ragni,
    "galatina_villa": galatina_villa,
}

name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
