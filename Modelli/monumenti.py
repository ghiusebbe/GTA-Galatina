"""
Monumenti salentini e luoghi della storia ad alto dettaglio (pipeline kit.py + arredi CC0 di Poly Haven):
- lecce_porta_napoli  : Porta Napoli / Arco di Trionfo (Lecce, 1548) — allineata alla sagoma OSM reale
- lecce_santoronzo    : Colonna di Sant'Oronzo (Piazza Sant'Oronzo, Lecce)
- galatina_casa_nonna : Casa di nonna Tetta (casa a corte salentina, Galatina)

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
"""
import math
import os
import sys

import bpy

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


WHAT = {
    "lecce_porta_napoli": porta_napoli,
    "lecce_santoronzo": santoronzo,
    "galatina_casa_nonna": casa_nonna,
}

name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
if name not in WHAT:
    sys.exit(__doc__)
kit.start()
WHAT[name]()
print(f"{name}: {kit.triangles()} triangoli")
kit.save()
