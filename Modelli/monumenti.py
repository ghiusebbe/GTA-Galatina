"""
Monumenti salentini e luoghi della storia ad alto dettaglio (pipeline kit.py + arredi CC0 di Poly Haven):
- lecce_porta_napoli  : Porta Napoli / Arco di Trionfo (Lecce, 1548) — allineata alla sagoma OSM reale
- lecce_santoronzo    : Colonna di Sant'Oronzo (Piazza Sant'Oronzo, Lecce)
- galatina_casa_nonna : Casa di nonna Tetta (casa a corte salentina, Galatina)
- soleto_guglia       : Guglia di Raimondello Orsini (Soleto, 1397) — allineata alla sagoma OSM reale
- leuca_faro          : Faro di Santa Maria di Leuca (1866, 48 m) — allineato alla sagoma OSM reale
- masseria_li_ragni   : Masseria Li Ragni (masseria fortificata salentina con torre colombaia e corte)
- galatina_stazione   : Stazione di Galatina (FSE, allineata alla sagoma OSM con pensilina verde e binari)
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
  * Wikimedia Commons "File:Colonne Sant Oronzo - Lecce (IT75) - 2026-10-26 - 1.jpg", "...4.jpg", "...5.jpg"
    (Chabe01, CC BY-SA 4.0)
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


# ---- 2. Colonna di Sant'Oronzo, Lecce (XVII secolo, ~29.6 m) ------------------------
def santoronzo():
    kit.set_origin(0.0, 0.0)

    # 1. Pavimentazione circolare in basolato + gradoni ottagonali/quadrati
    lathe("basolato", 0.0, 0.0, -0.15, [(0.0, 6.2), (0.20, 6.2)], seg=32)
    for i, (w, h) in enumerate(((2.75, 0.26), (2.48, 0.26), (2.22, 0.26))):
        z0 = 0.05 + i * 0.26
        box("zoccolo", -w, w, z0, z0 + h, -w, w)

    # 2. Alto piedistallo barocco quadrato con basamento modanato, specchiature e grande cornice
    zb = 0.83
    box("pietra", -2.02, 2.02, zb, zb + 0.34, -2.02, 2.02)
    box("pietra", -1.86, 1.86, zb + 0.34, zb + 0.62, -1.86, 1.86)
    box("zoccolo", -1.72, 1.72, zb + 0.62, zb + 0.82, -1.72, 1.72)
    # dado principale
    zd = zb + 0.82   # 1.65 m
    box("pietra", -1.62, 1.62, zd, zd + 3.35, -1.62, 1.62)
    # specchiature incorniciate sui 4 lati
    for rot_side in range(4):
        if rot_side == 0:
            kit.set_origin(0.0, 0.0)
        elif rot_side == 1:
            kit.frame[:] = [0.0, 0.0, 0.0, 1.0, 1.0, 0.0]
        elif rot_side == 2:
            kit.frame[:] = [0.0, 0.0, -1.0, 0.0, 0.0, 1.0]
        else:
            kit.frame[:] = [0.0, 0.0, 0.0, -1.0, -1.0, 0.0]
        box("zoccolo", -1.25, 1.25, zd + 0.40, zd + 2.95, 1.60, 1.68)
        box("pietra", -1.10, 1.10, zd + 0.55, zd + 2.80, 1.65, 1.71)
        if rot_side == 0:
            kit.inscription("DIVO ORONTIO", -0.95, 0.95, zd + 2.25, 0.22, 1.725, "lettere")
            kit.inscription("PATRONO", -0.70, 0.70, zd + 1.85, 0.20, 1.725, "lettere")
            kit.inscription("A . D . MDCLXVI", -0.85, 0.85, zd + 1.15, 0.16, 1.725, "lettere")
    kit.set_origin(0.0, 0.0)

    # Grande cornice superiore sporgente del piedistallo (come in santoronzo_4.jpg)
    zc = zd + 3.35   # 5.00 m
    box("pietra", -1.76, 1.76, zc, zc + 0.20, -1.76, 1.76)
    box("pietra", -1.96, 1.96, zc + 0.20, zc + 0.44, -1.96, 1.96)
    box("pietra", -2.14, 2.14, zc + 0.44, zc + 0.68, -2.14, 2.14)
    # dado di raccordo sopra la cornice
    box("zoccolo", -1.42, 1.42, zc + 0.68, zc + 1.25, -1.42, 1.42)

    # 3. Colonna romana (dalla Via Appia di Brindisi): base attica + fusto a rocchi fasciati
    z_col = zc + 1.25   # 6.25 m
    box("pietra", -1.24, 1.24, z_col, z_col + 0.24, -1.24, 1.24)
    lathe("pietra", 0.0, 0.0, z_col + 0.24, [
        (0.0, 1.16), (0.14, 1.20), (0.24, 0.96), (0.40, 0.94),
        (0.52, 1.06), (0.64, 0.90), (0.72, 0.84)
    ], seg=20)
    z_sh = z_col + 0.96  # 7.21 m
    h_sh = 15.20
    # fusto leggermente rastremato con i caratteristici anelli/rocchi visibili in foto
    n_drums = 8
    dh = h_sh / n_drums
    for k in range(n_drums):
        r0 = 0.84 - 0.12 * (k / n_drums)
        r1 = 0.84 - 0.12 * ((k + 1) / n_drums)
        zk = z_sh + k * dh
        cyl("pietra", 0.0, 0.0, zk, zk + dh - 0.06, r0, r1, seg=20)
        cyl("zoccolo", 0.0, 0.0, zk + dh - 0.06, zk + dh, r1 * 1.03, r1 * 1.03, seg=20)
    # astragalo sommitale
    z_cap = z_sh + h_sh  # 22.41 m
    lathe("pietra", 0.0, 0.0, z_cap - 0.16, [(0.0, 0.72), (0.08, 0.84), (0.16, 0.76)], seg=16)

    # 4. DOPPIO capitello barocco (Corinzio inferiore + Dado con volute e cherubini superiore, da santoronzo_4.jpg)
    corinthian_capital(0.0, 0.0, z_cap, 1.50, 0.74, 1.14, mat="statua", seg=14)
    # 4 teste di cherubino al centro di ciascun lato del capitello inferiore
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        ball("statua", math.cos(a) * 1.02, z_cap + 1.05, math.sin(a) * 1.02, 0.18, 7)

    # Secondo ordine barocco sopra l'abaco (dado con 4 grandi volute d'angolo e angeli alati)
    z_u = z_cap + 1.50   # 23.91 m
    box("statua", -0.82, 0.82, z_u, z_u + 1.32, -0.82, 0.82)
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        ca, sa = math.cos(a), math.sin(a)
        # grande voluta angolare a S (due sfere + raccordo)
        ball("statua", ca * 1.08, z_u + 0.30, sa * 1.08, 0.28, 8)
        tube("statua", (ca * 1.08, z_u + 0.30, sa * 1.08), (ca * 0.96, z_u + 1.08, sa * 0.96), 0.22, 0.24, 7)
        ball("statua", ca * 1.02, z_u + 1.12, sa * 1.02, 0.24, 8)
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        ca, sa = math.cos(a), math.sin(a)
        # cherubino alato sulle 4 facce
        ball("statua", ca * 0.90, z_u + 0.82, sa * 0.90, 0.18, 7)
        tx, td = -sa, ca
        for s in (-1, 1):
            tube("statua", (ca * 0.86, z_u + 0.84, sa * 0.86),
                 (ca * 0.82 + s * tx * 0.48, z_u + 1.02, sa * 0.82 + s * td * 0.48), 0.11, 0.05, 5)
    # cornice finale sotto la statua
    box("statua", -1.04, 1.04, z_u + 1.32, z_u + 1.52, -1.04, 1.04)

    # 5. Statua di Sant'Oronzo in bronzo scuro (~4.2 m, braccio destro alzato a benedire, piviale barocco, mitra e pastorale)
    zs = z_u + 1.52      # 25.43 m
    box("bronzo", -0.72, 0.72, zs, zs + 0.26, -0.72, 0.72)
    zb = zs + 0.26
    # Corpo e veste vescovile panneggiata in bronzo scuro coerente
    lathe("bronzo", 0.0, 0.0, zb, [
        (0.0, 0.56), (0.25, 0.58), (0.95, 0.48), (1.70, 0.42),
        (2.35, 0.48), (2.78, 0.56), (3.00, 0.42), (3.15, 0.19)
    ], seg=18, squash=0.82, folds=(10, 0.11, 2.60))
    # Piviale barocco avvolgente in bronzo (spalle ampie + pieghe scolpite che ricadono dietro e di lato)
    lathe("bronzo", 0.04, -0.18, zb + 0.35, [
        (0.0, 0.42), (0.55, 0.62), (1.25, 0.74), (1.95, 0.70), (2.40, 0.56), (2.56, 0.26)
    ], seg=14, squash=0.58, folds=(7, 0.14, 2.35))
    # cappuccio/scudo del piviale dietro le spalle
    half_disc("bronzo", 0.0, zb + 2.30, 0.38, -0.62, -0.48, seg=12)
    # testa, collo, barba e alta mitra vescovile
    ball("bronzo", 0.0, zb + 3.38, 0.04, 0.24, 12)
    lathe("bronzo", 0.0, 0.04, zb + 3.52, [
        (0.0, 0.24), (0.18, 0.29), (0.48, 0.21), (0.76, 0.04)
    ], seg=12, squash=0.72)
    # aureola/nimbo dietro la testa (visibile in santoronzo_1.jpg)
    arch_band("bronzo", 0.0, zb + 3.58, 0.38, 0.38, 0.05, -0.18, -0.12, n=14, t0=0.0, t1=2 * math.pi)

    # Braccio destro levato in alto e disteso a benedire la città (da santoronzo_1.jpg e santoronzo_5.jpg)
    ball("bronzo", 0.40, zb + 2.72, 0.06, 0.19, 8)
    tube("bronzo", (0.38, zb + 2.72, 0.06), (0.86, zb + 3.10, 0.30), 0.16, 0.13, 8)
    tube("bronzo", (0.86, zb + 3.10, 0.30), (1.30, zb + 3.46, 0.44), 0.13, 0.09, 8)
    ball("bronzo", 1.36, zb + 3.50, 0.46, 0.10, 6)  # mano benedicente
    # Braccio sinistro che regge il pastorale
    ball("bronzo", -0.40, zb + 2.70, 0.05, 0.18, 8)
    tube("bronzo", (-0.38, zb + 2.68, 0.05), (-0.64, zb + 2.16, 0.24), 0.15, 0.12, 8)
    tube("bronzo", (-0.64, zb + 2.16, 0.24), (-0.56, zb + 2.14, 0.56), 0.12, 0.09, 8)
    # Pastorale vescovile con riccio in cima (poggia sulla base)
    tube("bronzo", (-0.56, zb + 0.0, 0.56), (-0.56, zb + 3.55, 0.56), 0.048, 0.042, 7)
    kit.spiral("bronzo", -0.56, zb + 3.74, 0.26, 0.51, 0.61, s=-1, turns=1.25, t=0.07)

    kit.build("santoronzo")

    # 6. Arredi CC0 di Poly Haven attorno alla base (lampioni storici e panchine, lasciando liberi i percorsi)
    lamp = kit.prop("street_lamp_01", 400)
    bench = kit.prop("modular_street_seating", 380, key="panchina", keep=lambda n: n in (
        "arm_rest_01", "arm_rest_02", "back_support_l", "back_support_r", "crossbar", "legs_double", "legs_single",
        "seat", "seat_back", "suspended_support_01"))
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        kit.place(lamp, 5.4 * math.cos(t), 5.4 * math.sin(t), 0.05, rot=t, scale=1.25)
    for a in (0, 180):
        t = math.radians(a)
        kit.place(bench, 4.9 * math.cos(t), 4.9 * math.sin(t), 0.05, rot=t + math.pi / 2)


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
def soleto_guglia():
    # Allineata alla sagoma OSM di Soleto: lato frontale (-2.48, -3.58) -> (2.22, -4.28), centro ~(0.22, -1.23)
    cx, cy = 0.22, -1.23
    ang = math.atan2(-4.28 - (-3.58), 2.22 - (-2.48))
    ux, uy = math.cos(ang), math.sin(ang)

    def face_frame(side):
        """Imposta il piano di facciata su uno dei 4 lati della torre quadrata (0=S, 1=E, 2=N, 3=O)."""
        a = ang + side * (math.pi / 2)
        u0, u1 = math.cos(a), math.sin(a)
        kit.frame[:] = [cx, cy, u0, u1, u1, -u0]

    def corbel_cornice(w, z0, h=0.95, mat="pietra", n_arches=8, gargoyles=False):
        """Cornice marcapiano con archetti pensili su mensole su tutti e 4 i lati."""
        for side in range(4):
            face_frame(side)
            # fascia d'imposta, archetti pensili, cornice aggettante a gradini
            box(mat, -w - 0.08, w + 0.08, z0, z0 + 0.14, w - 0.05, w + 0.12)
            step = (2 * w) / n_arches
            for i in range(n_arches):
                ax = -w + step * (i + 0.5)
                # mensolina
                box(mat, ax - 0.08, ax + 0.08, z0 + 0.06, z0 + 0.42, w, w + 0.24)
                # archetto tra due mensole
                arch_band(mat, ax, z0 + 0.34, step * 0.48, 0.24, 0.10, w, w + 0.22, n=4)
            box(mat, -w - 0.24, w + 0.24, z0 + 0.56, z0 + 0.74, w - 0.04, w + 0.32)
            box(mat, -w - 0.36, w + 0.36, z0 + 0.74, z0 + h, w - 0.04, w + 0.46)
            if gargoyles:
                # leoncini / doccioni scolpiti che sporgono agli angoli (come in soleto_guglia_1.jpg)
                for s in (-1, 1):
                    tube("statua", (s * (w + 0.18), z0 + h + 0.15, w + 0.18),
                         (s * (w + 0.72), z0 + h + 0.42, w + 0.72), 0.22, 0.12, 6)
                    ball("statua", s * (w + 0.74), z0 + h + 0.46, w + 0.74, 0.15, 6)

    def gothic_bifora(w, z0, h_win, mat_frame="statua", rich=False):
        """Bifora gotica salentina: due luci ogivali divise da colonnina centrale, ghiere a rilievo e arco a sesto acuto."""
        ww = 1.05   # semilarghezza finestra
        z_imp = z0 + h_win * 0.68
        # apertura buia profonda (ferro/ombra scura come la cella campanaria vera)
        box("ferro", -ww, ww, z0, z_imp, w - 0.02, w + 0.05)
        og_in = [(-ww, z_imp), (-ww * 0.6, z_imp + 0.55), (0.0, z0 + h_win), (ww * 0.6, z_imp + 0.55), (ww, z_imp)]
        prism("ferro", og_in, w - 0.02, w + 0.05)
        # colonnina centrale con base e capitello
        cyl(mat_frame, 0.0, w + 0.10, z0 + 0.12, z_imp + 0.15, 0.09, 0.08, 6)
        box(mat_frame, -0.15, 0.15, z0, z0 + 0.14, w - 0.02, w + 0.24)
        box(mat_frame, -0.16, 0.16, z_imp + 0.10, z_imp + 0.26, w - 0.02, w + 0.26)
        # due archetti interni delle luci
        for s in (-1, 1):
            arch_band(mat_frame, s * (ww * 0.50), z_imp + 0.18, ww * 0.52, 0.55, 0.12, w + 0.02, w + 0.18, n=5)
        # stipiti modanati a colonnine laterali + davanzale
        box(mat_frame, -ww - 0.42, ww + 0.42, z0 - 0.22, z0, w - 0.04, w + 0.32)
        for s in (-1, 1):
            box(mat_frame, s * ww, s * (ww + 0.36), z0, z_imp + 0.12, w, w + 0.26)
            cyl(mat_frame, s * (ww + 0.14), w + 0.24, z0, z_imp + 0.10, 0.10, 0.09, 6)
        # doppia ghiera gotica esterna a sesto acuto
        for dr, dep in ((0.22, 0.26), (0.44, 0.36)):
            for s in (-1, 1):
                p0 = (s * (ww + dr), z_imp + 0.04)
                p1 = (s * (ww * 0.62 + dr * 0.8), z_imp + 0.65 + dr * 0.5)
                p2 = (0.0, z0 + h_win + dr * 1.15)
                for a, b in ((p0, p1), (p1, p2)):
                    tube(mat_frame, (a[0], a[1], w + dep * 0.7), (b[0], b[1], w + dep * 0.7), 0.12, 0.12, 5)
        if rich:
            # gattoni / mensoline fiorite lungo l'estradosso dell'arco (stile tardogotico di Soleto)
            for s in (-1, 1):
                for t in (0.25, 0.55, 0.85):
                    px = s * ((ww + 0.46) * (1 - t))
                    pz = z_imp + 0.20 + (h_win - (z_imp - z0) + 0.45) * math.sqrt(t)
                    ball(mat_frame, px, pz, w + 0.34, 0.13, 5)
            ball(mat_frame, 0.0, z0 + h_win + 0.72, w + 0.34, 0.18, 6)

    # 1. Primo ordine (basamento massiccio in blocchi di pietra/tufo, z = 0..7.5 m)
    face_frame(0)
    W1 = 2.75
    box("zoccolo", -W1 - 0.12, W1 + 0.12, 0.0, 1.35, -W1 - 0.12, W1 + 0.12)
    box("pietra", -W1, W1, 1.35, 7.50, -W1, W1)
    # porticina gotica sul lato sud
    box("pietra", -0.95, 0.95, 0.0, 2.85, W1, W1 + 0.24)
    arch_band("pietra", 0.0, 2.85, 0.95, 1.10, 0.24, W1, W1 + 0.26, n=10)
    box("legno", -0.72, 0.72, 0.0, 2.85, W1 + 0.04, W1 + 0.10)
    half_disc("legno", 0.0, 2.85, 0.72, W1 + 0.04, W1 + 0.10, seg=8)
    corbel_cornice(W1, 7.50, h=0.85, mat="pietra", n_arches=8)

    # 2. Secondo ordine cieco in conci di pietra (z = 8.35..16.2 m)
    face_frame(0)
    W2 = 2.68
    box("pietra", -W2, W2, 8.35, 16.20, -W2, W2)
    corbel_cornice(W2, 16.20, h=0.95, mat="pietra", n_arches=9)

    # 3. Terzo ordine in pietra chiara intagliata con bifore gotiche e doccioni angolari (z = 17.15..24.4 m)
    face_frame(0)
    W3 = 2.52
    box("statua", -W3, W3, 17.15, 24.40, -W3, W3)
    for side in range(4):
        face_frame(side)
        # lesene angolari
        for s in (-1, 1):
            box("statua", s * (W3 - 0.34), s * (W3 + 0.06), 17.15, 24.40, W3 - 0.04, W3 + 0.10)
        gothic_bifora(W3, 18.25, 4.55, mat_frame="statua", rich=False)
    corbel_cornice(W3, 24.40, h=1.05, mat="statua", n_arches=10, gargoyles=True)

    # 4. Quarto ordine riccamente decorato con bifore scolpite + balaustra sommitale (z = 25.45..32.8 m)
    face_frame(0)
    W4 = 2.38
    box("statua", -W4, W4, 25.45, 31.65, -W4, W4)
    for side in range(4):
        face_frame(side)
        for s in (-1, 1):
            box("statua", s * (W4 - 0.32), s * (W4 + 0.06), 25.45, 31.65, W4 - 0.04, W4 + 0.12)
        gothic_bifora(W4, 26.35, 4.15, mat_frame="statua", rich=True)
    corbel_cornice(W4, 31.65, h=1.00, mat="statua", n_arches=10, gargoyles=False)
    # Balaustra/parapetto traforato alla sommità del corpo quadrato (identico a soleto_guglia_2.jpg)
    face_frame(0)
    W_BAL = W4 + 0.18
    for side in range(4):
        face_frame(side)
        box("statua", -W_BAL, W_BAL, 32.65, 32.88, W_BAL - 0.28, W_BAL)
        box("statua", -W_BAL, W_BAL, 33.72, 33.98, W_BAL - 0.30, W_BAL + 0.04)
        for i in range(9):
            px = -W_BAL + 0.25 + (2 * W_BAL - 0.50) * i / 8.0
            box("statua", px - 0.09, px + 0.09, 32.88, 33.72, W_BAL - 0.24, W_BAL - 0.04)

    # 5. Quinto ordine: lanterna OTTAGONALE gotica con 8 bifore/monofore e colonnine (z = 32.8..39.4 m)
    face_frame(0)
    R_OCT = 2.05
    # tamburo ottagonale interno
    cyl("statua", 0.0, 0.0, 32.65, 34.10, R_OCT * 1.06, R_OCT * 1.02, seg=8)
    cyl("statua", 0.0, 0.0, 34.10, 39.20, R_OCT * 0.96, R_OCT * 0.94, seg=8)
    # 8 facce ottagonali: archi gotici, ombre delle aperture, colonnine agli spigoli e pinnacoli
    apothem = R_OCT * 0.96 * math.cos(math.pi / 8)
    for k in range(8):
        ak = ang + (k + 0.5) * (math.pi / 4)
        u0, u1 = math.cos(ak), math.sin(ak)
        kit.frame[:] = [cx, cy, u0, u1, u1, -u0]
        # apertura slanciata ogivale (scura come la cella campanaria aperta)
        box("ferro", -0.44, 0.44, 34.55, 37.35, apothem - 0.04, apothem + 0.07)
        prism("ferro", [(-0.44, 37.35), (0.0, 38.20), (0.44, 37.35)], apothem - 0.04, apothem + 0.07)
        cyl("statua", 0.0, apothem + 0.09, 34.55, 37.40, 0.06, 0.055, 5)
        # ghiera ogivale esterna
        tube("statua", (-0.54, 37.25, apothem + 0.14), (0.0, 38.42, apothem + 0.16), 0.10, 0.10, 5)
        tube("statua", (0.54, 37.25, apothem + 0.14), (0.0, 38.42, apothem + 0.16), 0.10, 0.10, 5)
        # colonnina sullo spigolo + doccione in cima
        for s in (-1, 1):
            cyl("statua", s * 0.72, apothem + 0.10, 34.10, 38.90, 0.11, 0.10, 6)
        ball("statua", 0.72, 37.65, apothem + 0.24, 0.13, 5)
    # cornice superiore della lanterna ottagonale
    face_frame(0)
    cyl("statua", 0.0, 0.0, 38.95, 39.48, R_OCT * 1.08, R_OCT * 1.15, seg=8)

    # 6. Cupola ogivale ottagonale a MAIOLICHE POLICROME a spina di pesce (z = 39.48..43.2 m, da soleto_guglia_2.jpg)
    lathe("maiolica", 0.0, 0.0, 39.48, [
        (0.0, R_OCT * 0.98), (0.85, R_OCT * 0.90), (1.75, R_OCT * 0.74),
        (2.60, R_OCT * 0.50), (3.30, R_OCT * 0.24), (3.72, 0.18)
    ], seg=8)
    # 8 costoloni in pietra bianca lungo gli spigoli della cupola
    for k in range(8):
        a = k * (math.pi / 4)
        ca, sa = math.cos(a), math.sin(a)
        pts_rib = [(R_OCT * 0.99, 39.48), (R_OCT * 0.92, 40.33), (R_OCT * 0.76, 41.23),
                   (R_OCT * 0.52, 42.08), (R_OCT * 0.26, 42.78), (0.18, 43.20)]
        for (r0, z0), (r1, z1) in zip(pts_rib, pts_rib[1:]):
            tube("statua", (ca * r0, z0, sa * r0), (ca * r1, z1, sa * r1), 0.06, 0.05, 5)
    # sfera sommitale in pietra + alta asta/parafulmine in ferro fino a ~46.5 m
    ball("statua", 0.0, 43.52, 0.0, 0.36, 12)
    tube("ferro", (0.0, 43.82, 0.0), (0.0, 46.60, 0.0), 0.045, 0.015, 6)

    kit.build("soleto_guglia")


# ---- 5. Faro di Santa Maria di Leuca (1866, ~48 m) ----------------------------------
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


# ---- 7. Stazione di Galatina (FSE, allineata alla sagoma OSM) -----------------------
def galatina_stazione():
    # Lato frontale verso Piazza Stazione: (-13.27, -6.88) -> (14.73, -1.38) (largo 28.54 m, profondo 8.6 m verso i binari)
    kit.set_frame((-13.27, -6.88), (14.73, -1.38))

    W_WING = 14.20   # semilarghezza totale con le due ali basse (28.4 m)
    W_MAIN = 9.20    # semilarghezza corpo centrale a due piani (18.4 m)
    D = 8.60         # profondità fabbricato viaggiatori (d in [-D, 0])
    H_WING = 4.65
    H_MAIN = 8.40
    Z_G = 4.45       # marcapiano

    # 1. Corpo centrale a 2 piani + avancorpo centrale leggermente sporgente (3 campate centrali)
    box("intonaco_panna", -W_MAIN, W_MAIN, 0.0, H_MAIN, -D, 0.0)
    box("intonaco_panna", -5.50, 5.50, 0.0, H_MAIN + 0.35, -D - 0.12, 0.14)
    # Due ali laterali simmetriche a 1 piano (come in galatina_stazione_1.jpg)
    for s in (-1, 1):
        box("intonaco_panna", s * W_MAIN, s * W_WING, 0.0, H_WING, -D + 0.20, -0.25)
        box("zoccolo", s * W_MAIN, s * (W_WING + 0.05), 0.0, 0.72, -D + 0.15, -0.20)
        box("pietra", s * W_MAIN, s * (W_WING + 0.14), H_WING - 0.30, H_WING, -D + 0.08, -0.12)
        # parapetto delle ali
        box("intonaco_panna", s * W_MAIN, s * W_WING, H_WING, H_WING + 0.55, -0.50, -0.25)
        box("pietra", s * W_MAIN, s * (W_WING + 0.06), H_WING + 0.55, H_WING + 0.68, -0.55, -0.20)
        # lesena d'angolo sulle ali
        box("pietra", s * (W_WING - 0.55), s * (W_WING + 0.04), 0.72, H_WING - 0.30, -D + 0.16, -0.18)

    # Zoccolo, lesene verticali, marcapiano, cornicione e parapetto del corpo centrale
    box("zoccolo", -W_MAIN - 0.06, W_MAIN + 0.06, 0.0, 0.72, -D - 0.16, 0.20)
    for px in (-8.90, -5.45, 5.45, 8.90):
        box("pietra", px - 0.32, px + 0.32, 0.72, H_MAIN - 0.25, -D - 0.18, 0.24)
    box("pietra", -W_MAIN - 0.12, W_MAIN + 0.12, Z_G - 0.14, Z_G + 0.14, -D - 0.20, 0.28)
    box("pietra", -W_MAIN - 0.18, W_MAIN + 0.18, H_MAIN - 0.38, H_MAIN - 0.08, -D - 0.24, 0.34)
    box("pietra", -W_MAIN - 0.30, W_MAIN + 0.30, H_MAIN - 0.08, H_MAIN + 0.14, -D - 0.32, 0.44)
    # parapetto sommitale a gradino (più alto sulle 3 campate centrali, identico alla foto)
    box("intonaco_panna", -W_MAIN, W_MAIN, H_MAIN + 0.14, H_MAIN + 0.65, -0.35, 0.0)
    box("intonaco_panna", -5.50, 5.50, H_MAIN + 0.14, H_MAIN + 0.92, -0.25, 0.14)
    box("pietra", -W_MAIN - 0.06, W_MAIN + 0.06, H_MAIN + 0.65, H_MAIN + 0.78, -0.40, 0.06)
    box("pietra", -5.56, 5.56, H_MAIN + 0.92, H_MAIN + 1.06, -0.30, 0.20)

    def arched_portal(ax, d_face, outw=1, glazed=True, hw=1.22, z_imp=2.35):
        """Portale o nicchia ad arco a tutto sesto (i 3 grandi archi vetrati centrali e le nicchie laterali)."""
        d0 = d_face if outw == 1 else d_face - 0.14
        d1 = d_face + 0.14 if outw == 1 else d_face
        for s in (-1, 1):
            box("pietra", ax + s * hw, ax + s * (hw + 0.28), 0.0, z_imp, d0, d1)
        arch_band("pietra", ax, z_imp, hw + 0.28, hw + 0.28, 0.28, d0, d1, n=12)
        if glazed:
            # portone metallico inferiore + lunetta vetrata con raggiatura in ferro
            di0 = d_face + (0.04 if outw == 1 else -0.10)
            di1 = d_face + (0.10 if outw == 1 else -0.04)
            box("ferro", ax - hw, ax + hw, 0.0, 1.15, di0, di1)
            box("vetrina", ax - hw, ax + hw, 1.15, z_imp, di0, di1)
            half_disc("vetrina", ax, z_imp, hw, di0, di1, seg=12)
            # montanti in ferro della vetrata + raggiera nella lunetta
            dm0 = d_face + (0.10 if outw == 1 else -0.13)
            dm1 = d_face + (0.13 if outw == 1 else -0.10)
            for mx in (ax - hw * 0.5, ax, ax + hw * 0.5):
                box("ferro", mx - 0.03, mx + 0.03, 0.0, z_imp, dm0, dm1)
            for mz in (1.15, 1.75, z_imp):
                box("ferro", ax - hw, ax + hw, mz - 0.03, mz + 0.03, dm0, dm1)
            arch_band("ferro", ax, z_imp, hw * 0.56, hw * 0.56, 0.04, dm0, dm1, n=8)
            for a_deg in (30, 60, 90, 120, 150):
                ar = math.radians(a_deg)
                tube("ferro", (ax, z_imp, (dm0 + dm1) / 2),
                     (ax + hw * math.cos(ar), z_imp + hw * math.sin(ar), (dm0 + dm1) / 2), 0.022, 0.022, 4)
        else:
            # nicchia cieca intonacata leggermente rientrante
            di0 = d_face + (0.01 if outw == 1 else -0.05)
            di1 = d_face + (0.05 if outw == 1 else -0.01)
            box("intonaco_giallo", ax - hw, ax + hw, 0.72, z_imp, di0, di1)
            half_disc("intonaco_giallo", ax, z_imp, hw, di0, di1, seg=10)

    # Fronte Piazza Stazione (d = 0.14 sull'avancorpo centrale, d = 0.0 sulle campate laterali, d = -0.25 sulle ali)
    for ax in (-3.35, 0.0, 3.35):
        arched_portal(ax, 0.14, outw=1, glazed=True, hw=1.22, z_imp=2.35)
    for ax in (-7.20, 7.20):
        arched_portal(ax, 0.0, outw=1, glazed=False, hw=0.88, z_imp=2.25)
    # Ali laterali: porticina a sinistra, nicchia cieca a destra (come in galatina_stazione_1.jpg)
    arched_portal(-11.70, -0.25, outw=1, glazed=True, hw=0.80, z_imp=2.25)
    arched_portal(11.70, -0.25, outw=1, glazed=False, hw=0.82, z_imp=2.25)

    # 5 finestre ad arco ribassato al primo piano (su entrambi i fronti)
    for d_base, outw in ((0.0, 1), (-D, -1)):
        for wx in (-7.20, -3.35, 0.0, 3.35, 7.20):
            df = d_base + ((0.14 if outw == 1 else -0.12) if abs(wx) < 5.0 else 0.0)
            d0, d1 = (df, df + 0.14) if outw == 1 else (df - 0.14, df)
            box("pietra", wx - 0.78, wx + 0.78, 5.45, 7.15, d0, d1)
            arch_band("pietra", wx, 7.05, 0.78, 0.36, 0.18, d0, d1, n=8)
            ds = df + 0.24 * outw
            box("pietra", wx - 0.88, wx + 0.88, 5.30, 5.46, min(df, ds), max(df, ds))
            dv0 = df + (0.10 if outw == 1 else -0.15)
            dv1 = df + (0.15 if outw == 1 else -0.10)
            box("vetrina", wx - 0.60, wx + 0.60, 5.48, 7.10, dv0, dv1)
            half_disc("vetrina", wx, 7.05, 0.60, dv0, dv1, seg=8)
            # croce del serramento
            dm0 = df + (0.14 if outw == 1 else -0.17)
            dm1 = df + (0.17 if outw == 1 else -0.14)
            box("ferro", wx - 0.03, wx + 0.03, 5.48, 7.38, dm0, dm1)
            box("ferro", wx - 0.60, wx + 0.60, 6.42, 6.48, dm0, dm1)

    # Insegna verde FSE sopra l'arco centrale verso la piazza (come in galatina_stazione_1.jpg)
    box("verde_fse", -1.65, 1.65, 4.48, 5.08, 0.14, 0.30)
    kit.inscription("FSE  GALATINA", -1.42, 1.42, 4.78, 0.24, 0.315, "statua")

    # 4 fioriere in pietra davanti ai pilastri centrali (identiche alla foto)
    for fx in (-4.80, -1.68, 1.68, 4.80):
        box("pietra", fx - 0.52, fx + 0.52, 0.0, 0.56, 0.22, 0.86)
        box("terra", fx - 0.42, fx + 0.42, 0.48, 0.58, 0.32, 0.76)

    # 2. Fronte binari (d = -D) + Marciapiede rialzato + Pensilina verde FSE a struttura reticolare (galatina_stazione_2.jpg)
    for ax in (-3.35, 0.0, 3.35):
        arched_portal(ax, -D - 0.12, outw=-1, glazed=True, hw=1.12, z_imp=2.35)
    for ax in (-7.20, 7.20):
        arched_portal(ax, -D, outw=-1, glazed=True, hw=0.88, z_imp=2.25)

    # Marciapiede rialzato in basolato con bordo in pietra chiara (37 m lungo i binari, profondo 4.9 m)
    W_PLAT = 18.5
    D_PLAT = -D - 4.90   # -13.50
    box("basolato", -W_PLAT, W_PLAT, -0.10, 0.55, D_PLAT + 0.35, -D + 0.10)
    box("statua", -W_PLAT, W_PLAT, -0.10, 0.58, D_PLAT, D_PLAT + 0.40)   # cordolo lato binario
    # rampe laterali d'accesso al marciapiede
    for s in (-1, 1):
        wedge("basolato", s * W_PLAT, s * (W_PLAT + 1.8) if s == 1 else s * (W_PLAT + 1.8),
              [(D_PLAT, 0.0), (D_PLAT, 0.55), (-D, 0.55), (-D, 0.0)])

    # Pensilina moderna FSE: 7 colonne tonde in cemento chiaro, travatura reticolare scura e fascia verde brillante
    W_CAN = 17.4
    Z_CAN = 4.05
    col_d = -D - 3.35
    col_xs = [-15.6 + i * 5.2 for i in range(7)]
    for cx_col in col_xs:
        cyl("statua", cx_col, col_d, 0.55, Z_CAN, 0.24, 0.23, seg=12)
        cyl("zoccolo", cx_col, col_d, 0.55, 0.80, 0.28, 0.26, seg=12)
    # copertura e fascia verde FSE perimetrale (come in galatina_stazione_2.jpg)
    box("ferro", -W_CAN, W_CAN, Z_CAN + 0.18, Z_CAN + 0.34, D_PLAT + 0.15, -D)
    box("verde_fse", -W_CAN - 0.10, W_CAN + 0.10, Z_CAN + 0.14, Z_CAN + 0.50, D_PLAT + 0.05, D_PLAT + 0.24)
    for s in (-1, 1):
        box("verde_fse", s * W_CAN, s * (W_CAN + 0.14), Z_CAN + 0.14, Z_CAN + 0.50, D_PLAT + 0.05, -D)
    # travi reticolari e controventi diagonali sotto la pensilina (a vista)
    for td in (D_PLAT + 0.45, col_d, -D - 0.60):
        tube("ferro", (-W_CAN, Z_CAN - 0.02, td), (W_CAN, Z_CAN - 0.02, td), 0.05, 0.05, 6)
    for cx_col in col_xs:
        tube("ferro", (cx_col, Z_CAN - 0.02, D_PLAT + 0.45), (cx_col, Z_CAN - 0.02, -D - 0.40), 0.055, 0.055, 6)
        # puntoni diagonali dal capitello della colonna verso la griglia superiore
        for dx, dd in ((-1.3, 0.0), (1.3, 0.0), (0.0, -1.3), (0.0, 1.3)):
            tube("ferro", (cx_col, Z_CAN - 0.18, col_d), (cx_col + dx, Z_CAN + 0.18, col_d + dd), 0.032, 0.032, 4)

    # 2 cartelli pensili verdi FSE GALATINA centrati tra i pilastri (x = ±7.8)
    for sx in (-7.8, 7.8):
        box("verde_fse", sx - 1.55, sx + 1.55, 2.85, 3.48, col_d - 0.55, col_d - 0.45)
        for s in (-1, 1):
            tube("ferro", (sx + s * 1.15, 3.48, col_d - 0.50), (sx + s * 1.15, Z_CAN, col_d - 0.50), 0.022, 0.022, 4)
        # scritta visibile dal lato binari (frame girato verso -d)
        old = kit.frame[:]
        kit.frame[:] = [old[0], old[1], -old[2], -old[3], -old[4], -old[5]]
        kit.inscription("FSE  GALATINA", -sx - 1.35, -sx + 1.35, 3.16, 0.24, -(col_d - 0.565), "statua")
        kit.frame[:] = old

    kit.build("galatina_stazione")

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
    "soleto_guglia": soleto_guglia,
    "leuca_faro": leuca_faro,
    "masseria_li_ragni": masseria_li_ragni,
    "galatina_stazione": galatina_stazione,
    "galatina_villa": galatina_villa,
}

name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
