"""
Kit 3D delle facciate: un pezzo per ogni finestra, portone, balcone, serranda disegnati da
Tools/genera_texture_citta.py (elenco in Tools/modelli/kit_facciate.json). Le misure sono quelle del disegno
(256 px = 3.8 m), così il pezzo si posa esattamente sopra la finestra dipinta: da vicino c'è il rilievo
(cornici in pietra leccese, persiane a stecche, battenti a specchiature, ringhiere, balconi su mensole),
da lontano resta la texture. Origine: al centro in basso del vano, sul muro; +y (Blender) = fuori dal muro.

    blender -b --python Tools/modelli/kit_facciate.py
Anteprima in Docs/Salento/modelli/kit_facciate.png.
"""
import hashlib
import json
import math
import os
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (_mesh_da_bmesh, box, esporta_prop, materiale, nuova_scena, render_anteprima,  # noqa: E402
                     srgb, uv_cubo)

QUI = os.path.dirname(os.path.abspath(__file__))
PX = 3.8 / 256.0          # metri per pixel del disegno


def col(c, nome):
    return materiale(f"{nome}_{int(c[0]*100)}_{int(c[1]*100)}_{int(c[2]*100)}", srgb(c[0] * 255, c[1] * 255, c[2] * 255))


def mats():
    pietra = materiale("kit_pietra", srgb(226, 192, 134))
    pietra["tex"] = "pietra_leccese"
    return {
        "pietra": pietra,
        "ferro": materiale("kit_ferro", srgb(46, 48, 52)),
        "vetro": materiale("kit_vetro", srgb(40, 52, 64)),
        "tenda": materiale("kit_tenda", srgb(170, 162, 146)),
        "buio": materiale("kit_buio", srgb(24, 24, 28)),
        "marmo": materiale("kit_marmo", srgb(222, 220, 212)),
        "cemento": materiale("kit_cemento", srgb(190, 186, 178)),
    }


def b(nome, x0, x1, z0, z1, y0, y1, mat):
    """Scatola: x e z in px del disegno (x attorno al centro del vano, z dal fondo del vano), y in metri fuori dal muro."""
    x0, x1 = sorted((x0 * PX, x1 * PX))
    z0, z1 = sorted((z0 * PX, z1 * PX))
    o = box(nome, ((x0 + x1) / 2, (y0 + y1) / 2, z0), (x1 - x0, y1 - y0, z1 - z0), mat)
    o["spigoli"] = 1
    return o


def anello(nome, rx_out, ry_out, rx_in, ry_in, z0, y0, y1, mat, n=12):
    """Mezzo anello ellittico (arco in pietra) sopra z0, spessore da y0 a y1 (metri). Raggi in px."""
    bm = bmesh.new()
    fr, re_ = [], []
    for k in range(n + 1):
        a = math.pi * k / n
        for y, lst in ((y1, fr), (y0, re_)):
            lst.append((bm.verts.new((math.cos(a) * rx_out * PX, y, z0 * PX + math.sin(a) * ry_out * PX)),
                        bm.verts.new((math.cos(a) * rx_in * PX, y, z0 * PX + math.sin(a) * ry_in * PX))))
    for k in range(n):
        (fo, fi), (fo2, fi2) = fr[k], fr[k + 1]
        (ro, ri), (ro2, ri2) = re_[k], re_[k + 1]
        bm.faces.new((fo, fo2, fi2, fi))       # davanti
        bm.faces.new((fo, ro, ro2, fo2))       # estradosso
        bm.faces.new((fi, fi2, ri2, ri))       # intradosso
    bm.normal_update()
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def ricciolo(nome, cx, cz, r, y0, y1, mat, giri=1.0, n=10):
    """Anello (o spirale aperta, giri < 1) in ferro tondo: centro (cx, cz) e raggio in px, piatto nel piano del muro."""
    bm = bmesh.new()
    sp = 1.2                                   # mezzo spessore del ferro (px)
    fr, re_ = [], []
    m = max(3, int(n * giri))
    for k in range(m + 1):
        a = 2 * math.pi * giri * k / m
        for y, lst in ((y1, fr), (y0, re_)):
            lst.append((bm.verts.new(((cx + math.cos(a) * (r + sp)) * PX, y, (cz + math.sin(a) * (r + sp)) * PX)),
                        bm.verts.new(((cx + math.cos(a) * (r - sp)) * PX, y, (cz + math.sin(a) * (r - sp)) * PX))))
    for k in range(m):
        (fo, fi), (fo2, fi2) = fr[k], fr[k + 1]
        (ro, ri), (ro2, ri2) = re_[k], re_[k + 1]
        bm.faces.new((fo, fo2, fi2, fi))
        bm.faces.new((ro2, ro, ri, ri2))
        bm.faces.new((fo, ro, ro2, fo2))
        bm.faces.new((fi, fi2, ri2, ri))
    bm.normal_update()
    return _mesh_da_bmesh(nome, bm, mat)


def semidisco(nome, rx, ry, z0, y0, y1, mat, n=12):
    bm = bmesh.new()
    davanti = [bm.verts.new((0, y1, z0 * PX))] + [bm.verts.new((math.cos(math.pi * k / n) * rx * PX, y1, z0 * PX + math.sin(math.pi * k / n) * ry * PX)) for k in range(n + 1)]
    for k in range(1, n + 1):
        bm.faces.new((davanti[0], davanti[k], davanti[k + 1]))
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def persiana(nome, x0, x1, z0, z1, y, mat):
    """Anta a stecche: fondo + una stecca sporgente ogni 9 px (ombre vere tra le stecche)."""
    b(nome + "_fondo", x0, x1, z0, z1, y, y + 0.03, mat)
    b(nome + "_telaio_s", x0, x0 + 4, z0, z1, y + 0.03, y + 0.05, mat)
    b(nome + "_telaio_d", x1 - 4, x1, z0, z1, y + 0.03, y + 0.05, mat)
    for zz in range(int(z0) + 8, int(z1) - 6, 9):
        b(f"{nome}_st{zz}", x0 + 4, x1 - 4, zz, zz + 3, y + 0.03, y + 0.045, mat)


def finestra(sp, M):
    h, hw = sp["h"], sp["hw"]
    sh = col(sp["col"], "persiana")
    # cornice in pietra leccese sporgente (o fascia d'intonaco più sottile nelle case popolari)
    cor = sp.get("cornice", "pietra")
    P = M["pietra"] if cor == "pietra" else col(cor, "intonaco")
    k = 1.0 if cor == "pietra" else 0.45
    for s in (-1, 1):
        b(f"stipite{s}", s * hw, s * (hw + 10), 0, h + 6, 0, 0.09 * k, P)
    b("davanzale", -(hw + 16), hw + 16, -9, 2, 0, 0.16 if cor == "pietra" else 0.08, P)
    b("architrave", -(hw + 15), hw + 15, h + 1, h + 14, 0, 0.12 * k, P)
    if sp["arco"]:
        semidisco("lunetta", hw + 6, 16, h + 10, 0, 0.1, P)
    tp = sp.get("timpano", "")
    if tp == "curvo":
        semidisco("timpano", hw + 18, 24, h + 14, 0, 0.12, P)
        anello("timpano_bordo", hw + 20, 26, hw + 14, 20, h + 14, 0, 0.16, P)
    elif tp == "tri":
        for k2 in range(5):      # timpano triangolare a gradini (5 lastre sempre più corte)
            ww = (hw + 18) * (1 - k2 / 5.0)
            b(f"timpano{k2}", -ww, ww, h + 14 + k2 * 5.2, h + 14 + (k2 + 1) * 5.2, 0, 0.12 if k2 else 0.16, P)
    if sp["aperta"]:
        b("vetro", -hw, hw, 2, h, 0, 0.015, M["vetro"])
        b("tenda", -hw + 3, hw - 3, 4, h * 0.5, 0.015, 0.02, M["tenda"])
        b("montante", -2, 2, 2, h, 0.015, 0.035, M["buio"])
        b("traverso", -hw, hw, h * 0.55 - 2, h * 0.55 + 2, 0.015, 0.035, M["buio"])
        lw = hw - 2
        persiana("anta_s", -(hw + 10 + lw), -(hw + 10), 2, h, 0.0, sh)
        persiana("anta_d", hw + 10, hw + 10 + lw, 2, h, 0.0, sh)
    else:
        persiana("anta_s", -hw, -2, 2, h, 0.02, sh)
        persiana("anta_d", 2, hw, 2, h, 0.02, sh)
    if sp["grata"]:
        for gx in range(int(-hw + 8), int(hw), 12):
            b(f"grata{gx}", gx, gx + 2, 2, h, 0.10, 0.12, M["ferro"])
        for gz in (h / 3, 2 * h / 3):
            b(f"grata_o{int(gz)}", -hw, hw, gz, gz + 2, 0.10, 0.12, M["ferro"])


def battenti(x0, x1, z1, legno, M):
    b("battenti", x0, x1, 0, z1, 0, 0.03, legno)
    b("battuta", -2, 2, 0, z1, 0.03, 0.045, M["buio"])
    for sx in (-1, 1):
        px0, px1 = (x0 + 8, -6) if sx == -1 else (6, x1 - 8)
        for pz0, pz1 in ((12, 62), (74, z1 - 12)):
            b(f"specchio{sx}{pz0}", px0, px1, pz0, pz1, 0.03, 0.05, legno)
    b("maniglia", 6, 11, 62, 78, 0.05, 0.07, materiale("kit_bronzo", srgb(90, 72, 44)))


def portone(sp, M):
    h, hw = sp["h"], sp["hw"]
    legno = col(sp["col"], "legno")
    z_imp = int(h * 0.72)
    ry = int((h - z_imp) * 1.18)
    for s in (-1, 1):
        b(f"stipite{s}", s * hw, s * (hw + 14), 0, z_imp + 4, 0, 0.12, M["pietra"])
        b(f"imposta{s}", s * (hw - 2), s * (hw + 16), z_imp, z_imp + 7, 0, 0.15, M["pietra"])
    anello("arco", hw + 14, ry, hw, ry - 14, z_imp, 0, 0.12, M["pietra"])
    b("chiave", -7, 7, z_imp + ry - 15, z_imp + ry + 2, 0, 0.16, M["pietra"])
    semidisco("lunetta", hw, ry - 14, z_imp, 0, 0.01, M["buio"])
    for k in range(1, 4):
        a = math.pi * k / 4
        b(f"raggio{k}", math.cos(a) * hw * 0.5 - 1, math.cos(a) * hw * 0.5 + 1, z_imp, z_imp + math.sin(a) * (ry - 14) * 0.9, 0.012, 0.025, M["ferro"])
    battenti(-hw, hw, z_imp, legno, M)
    b("soglia", -(hw + 16), hw + 16, 0, 9, 0, 0.3, M["pietra"])


def portone_rett(sp, M):
    h, hw = sp["h"], sp["hw"]
    legno = col(sp["col"], "legno")
    for s in (-1, 1):
        b(f"stipite{s}", s * hw, s * (hw + 14), 0, h + 14, 0, 0.12, M["pietra"])
    b("architrave", -(hw + 18), hw + 18, h + 10, h + 20, 0, 0.15, M["pietra"])
    b("sopraluce", -hw, hw, h - 34, h, 0, 0.01, M["buio"])
    for gx in range(int(-hw + 6), int(hw), 10):
        b(f"grata{gx}", gx, gx + 2, h - 34, h, 0.01, 0.025, M["ferro"])
    battenti(-hw, hw, h - 36, legno, M)
    b("soglia", -(hw + 16), hw + 16, 0, 9, 0, 0.3, M["pietra"])


VASI = ((0.62, 0.30, 0.20), (0.70, 0.40, 0.26))          # terracotta
FIORI = ((0.80, 0.12, 0.14), (0.86, 0.36, 0.52), (0.92, 0.88, 0.86))   # gerani rossi, rosa, bianchi


def vasi(w, d, M, n_seme):
    """Vasi di gerani sulla lastra, lungo la ringhiera (2-4 a seconda della larghezza)."""
    n = max(2, min(4, int(2 * w / 40)))
    for k in range(n):
        x = -w + 10 + (2 * w - 20) * (k + 0.5) / n
        v = materiale(f"kit_vaso{(k + n_seme) % 2}", VASI[(k + n_seme) % 2])
        f = materiale(f"kit_fiori{(k + n_seme) % 3}", FIORI[(k + n_seme) % 3])
        b(f"vaso{k}", x - 7, x + 7, 0, 14, d - 0.36, d - 0.18, v)
        b(f"foglie{k}", x - 9, x + 9, 14, 22, d - 0.38, d - 0.16, materiale("kit_foglie", (0.10, 0.25, 0.06)))
        b(f"fiori{k}", x - 7, x + 7, 22, 27, d - 0.36, d - 0.18, f)


def balcone(sp, M):
    """Balcone su mensole: lastra sporgente 85 cm sotto la portafinestra, ringhiera in ferro sul bordo.
    sp["var"] (varianti, il gioco ne sceglie una per facciata): 1 ringhiera panciuta verde,
    2 ferro battuto a riccioli con i gerani, 3 parapetto in lamiera anni '60."""
    hw = sp["hw"]
    var = sp.get("var", 0)
    w = hw + 20
    d = 0.85
    b("lastra", -w, w, -8, 0, 0, d, M["pietra"])
    if sp.get("mensoloni"):
        # tre mensoloni scolpiti a gradoni che si stringono verso il basso (come a Palazzo Scrimieri)
        n_m = max(3, round((2 * hw + 12) / 90) + 1)                   # un mensolone ogni 1.3 m circa
        for mx in [-(hw + 6) + (2 * hw + 12) * k / (n_m - 1) for k in range(n_m)]:
            for k2, (w_, z0, z1, dd) in enumerate(((9, -18, -8, 0.80), (7, -28, -18, 0.62), (5, -40, -28, 0.42), (4, -52, -40, 0.22))):
                b(f"mensolone{mx}_{k2}", mx - w_, mx + w_, z0, z1, 0, dd, M["pietra"])
    else:
        for s in (-1, 1):
            b(f"mensola{s}", s * (w * 0.62) - 6, s * (w * 0.62) + 6, -28, -8, 0, d * 0.72, M["pietra"])
    alto = 0.95 / PX
    if sp.get("balaustra"):
        # parapetto in pietra a colonnine (palazzi di Lecce): zoccolo, colonnine a vaso, corrimano, pilastrini
        p = M["pietra"]
        b("zoccolo", -w, w, 0, 7, d - 0.16, d - 0.02, p)
        b("corrimano", -w - 2, w + 2, 56, 66, d - 0.18, d, p)
        for xx in range(int(-w + 7), int(w - 4), 11):
            b(f"col{xx}_a", xx - 2, xx + 2, 7, 18, d - 0.12, d - 0.06, p)
            b(f"col{xx}_b", xx - 4, xx + 4, 18, 42, d - 0.13, d - 0.05, p)
            b(f"col{xx}_c", xx - 2, xx + 2, 42, 56, d - 0.12, d - 0.06, p)
        for s_ in (-1, 1):
            b(f"pilastrino{s_}", s_ * w - 3, s_ * w + 3, 0, 56, d - 0.17, d - 0.01, p)
            b(f"spalla{s_}", s_ * (w - 3), s_ * w, 0, 66, 0, d - 0.16, p)
        if var:
            vasi(w, d - 0.2, M, var)
        return
    if var == 1:
        # ringhiera panciuta: le bacchette escono in basso (in tre tratti), ferro verde
        fe = materiale("kit_ferro_verde", srgb(38, 70, 52))
        tratti = 6
        for xx in range(int(-w + 3), int(w - 2), 7):
            for k in range(tratti):
                z0, z1 = alto * k / tratti, alto * (k + 1) / tratti
                fuori = 0.12 * math.sin(math.pi * (k + 0.5) / tratti)   # la pancia: più in fuori a metà altezza
                b(f"pancia{xx}_{k}", xx, xx + 1.6, z0, z1 + 0.5, d - 0.07 + fuori, d - 0.05 + fuori, fe)
        b("corrimano", -w + 2, w - 2, alto - 3, alto, d - 0.09, d - 0.03, fe)
        b("fascia", -w + 2, w - 2, alto / 2 - 1.5, alto / 2 + 1.5, d + 0.05, d + 0.09, fe)
        for s in (-1, 1):
            b(f"lato{s}", s * (w - 4), s * (w - 2), alto - 3, alto, 0, d - 0.03, fe)
        return
    if var == 3:
        # parapetto in lamiera ondulata su telaio, come nelle palazzine degli anni '60 (con un vaso)
        lam = materiale("kit_lamiera_balcone", srgb(206, 200, 184))
        fe = materiale("kit_ferro_grigio", srgb(92, 94, 96))
        b("pannello", -w + 3, w - 3, 8, alto - 6, d - 0.06, d - 0.04, lam)
        for zz in range(12, int(alto) - 8, 9):
            b(f"onda{zz}", -w + 3, w - 3, zz, zz + 3, d - 0.04, d - 0.03, materiale("kit_lamiera_ombra", srgb(170, 164, 150)))
        b("corrimano", -w + 2, w - 2, alto - 6, alto, d - 0.09, d - 0.02, fe)
        b("traverso", -w + 2, w - 2, 4, 8, d - 0.08, d - 0.03, fe)
        for s in (-1, 1):
            b(f"lato{s}", s * (w - 4), s * (w - 2), alto - 6, alto, 0, d - 0.03, fe)
            b(f"montante{s}", s * (w - 4), s * (w - 2), 4, alto, d - 0.08, d - 0.02, fe)
        vasi(min(w, 30), d - 0.1, M, 1)
        return
    if var == 2:
        # ferro battuto: bacchette rade, fascia di riccioli (rombi) a metà, gerani sulla lastra
        fe = materiale("kit_ferro_battuto", srgb(30, 30, 34))
        passo = 14
        for xx in range(int(-w + 3), int(w - 2), passo):
            b(f"bacchetta{xx}", xx, xx + 1.8, 0, alto, d - 0.07, d - 0.05, fe)
            if xx + passo < w - 2:
                # una "S" fra due bacchette: due anelli uno sopra l'altro, e un anellino in basso
                ricciolo(f"riccio_su{xx}", xx + passo / 2 + 1, 35.5, 4.6, d - 0.07, d - 0.05, fe)
                ricciolo(f"riccio_giu{xx}", xx + passo / 2 + 1, 25.5, 4.6, d - 0.07, d - 0.05, fe)
                ricciolo(f"anellino{xx}", xx + passo / 2 + 1, 12, 3, d - 0.07, d - 0.05, fe)
        b("fascia_alta", -w + 2, w - 2, 40, 42, d - 0.08, d - 0.04, fe)
        b("fascia_bassa", -w + 2, w - 2, 18, 20, d - 0.08, d - 0.04, fe)
        b("corrimano", -w + 2, w - 2, alto - 3, alto, d - 0.09, d - 0.03, fe)
        b("traverso", -w + 2, w - 2, 6, 8, d - 0.08, d - 0.04, fe)
        for s in (-1, 1):
            b(f"lato{s}", s * (w - 4), s * (w - 2), alto - 3, alto, 0, d - 0.03, fe)
            b(f"lato_basso{s}", s * (w - 4), s * (w - 2), 6, 8, 0, d - 0.03, fe)
        vasi(w, d, M, 2)
        return
    for xx in range(int(-w + 3), int(w - 2), 8):
        b(f"bacchetta{xx}", xx, xx + 1.6, 0, alto, d - 0.07, d - 0.05, M["ferro"])
    b("corrimano", -w + 2, w - 2, alto - 3, alto, d - 0.09, d - 0.03, M["ferro"])
    b("traverso", -w + 2, w - 2, 6, 8, d - 0.08, d - 0.04, M["ferro"])
    for s in (-1, 1):
        b(f"lato{s}", s * (w - 4), s * (w - 2), alto - 3, alto, 0, d - 0.03, M["ferro"])
        b(f"lato_basso{s}", s * (w - 4), s * (w - 2), 6, 8, 0, d - 0.03, M["ferro"])


def moderna(sp, M):
    h, hw = sp["h"], sp["hw"]
    telaio = col(sp["col"], "telaio")
    tap = col(sp["tap"], "tapparella")
    b("davanzale", -(hw + 10), hw + 10, -6, 0, 0, 0.07, M["marmo"])
    for s in (-1, 1):
        b(f"montante{s}", s * hw, s * (hw - 5), 0, h, 0, 0.05, telaio)
    b("telaio_alto", -hw, hw, h - 5, h, 0, 0.05, telaio)
    b("telaio_basso", -hw, hw, 0, 5, 0, 0.05, telaio)
    b("vetro", -hw + 5, hw - 5, 5, h - 5, 0, 0.015, M["vetro"])
    yt = h - h * sp["frac"]
    if yt < h - 3:
        b("tapparella", -hw + 3, hw - 3, yt, h - 2, 0.015, 0.035, tap)
        for zz in range(int(yt) + 2, int(h) - 4, 6):
            b(f"stecca{zz}", -hw + 3, hw - 3, zz, zz + 1, 0.035, 0.04, materiale("kit_tap_ombra", srgb(110, 108, 100)))
    b("cassonetto", -(hw + 6), hw + 6, h, h + 22, 0, 0.03, M["cemento"])


def serranda(sp, M):
    h, hw = sp["h"], sp["hw"]
    lamiera = materiale("kit_serranda", srgb(150, 152, 155))
    b("serranda", -hw, hw, 0, h, 0, 0.04, lamiera)
    for zz in range(4, int(h) - 2, 6):
        b(f"onda{zz}", -hw, hw, zz, zz + 2, 0.04, 0.05, materiale("kit_serranda_ombra", srgb(112, 114, 118)))
    b("cassonetto", -(hw + 4), hw + 4, h, h + 8, 0, 0.14, M["cemento"])
    for s in (-1, 1):
        b(f"guida{s}", s * hw, s * (hw + 4), 0, h, 0, 0.06, lamiera)


def grata(sp, M):
    h, hw = sp["h"], sp["hw"]
    for gx in range(int(-hw + 4), int(hw), 11):
        b(f"bar{gx}", gx, gx + 2, 0, h, 0.04, 0.06, M["ferro"])
    for gz in (4, h / 2, h - 4):
        b(f"bar_o{int(gz)}", -hw, hw, gz - 1, gz + 1, 0.04, 0.06, M["ferro"])


def portale(sp, M):
    """Portale ad arco: conci a raggiera (o bugnato barocco con stemma), ventaglio in ferro, battenti, paracarri."""
    h, hw = sp["h"], sp["hw"]
    legno = col(sp["col"], "legno")
    z_imp = int(h * 0.70)
    ry = h - z_imp
    barocco = sp.get("stile") == "barocco"
    if barocco:
        for k2, zb in enumerate(range(0, z_imp, 22)):
            w_ = 22 if k2 % 2 == 0 else 14
            for s in (-1, 1):
                b(f"bugna{s}_{k2}", s * hw, s * (hw + w_), zb, zb + 20, 0, 0.16 if k2 % 2 == 0 else 0.12, M["pietra"])
        conci, sp_ = 13, 22
    else:
        for s in (-1, 1):
            b(f"stipite{s}", s * hw, s * (hw + 16), 0, z_imp, 0, 0.12, M["pietra"])
            b(f"imposta{s}", s * (hw - 2), s * (hw + 18), z_imp - 6, z_imp, 0, 0.15, M["pietra"])
        conci, sp_ = 15, 26
    # conci dell'arco: un blocco per concio, sporgenze alterne
    for k2 in range(conci):
        a0, a1 = math.pi * k2 / conci, math.pi * (k2 + 1) / conci
        bm = bmesh.new()
        dy = 0.14 if k2 % 2 == 0 else 0.11
        pts = []
        for a in (a0 + 0.01, a1 - 0.01):
            pts.append(((math.cos(a) * hw) * PX, (z_imp + math.sin(a) * ry) * PX))
            pts.append(((math.cos(a) * (hw + sp_)) * PX, (z_imp + math.sin(a) * (ry + sp_)) * PX))
        (i0, o0), (i1, o1) = (pts[0], pts[1]), (pts[2], pts[3])
        quad = [i0, o0, o1, i1]
        fr = [bm.verts.new((x, dy, z)) for x, z in quad]
        bk = [bm.verts.new((x, 0, z)) for x, z in quad]
        bm.faces.new(fr)
        for j in range(4):
            bm.faces.new((fr[j], bk[j], bk[(j + 1) % 4], fr[(j + 1) % 4]))
        bm.normal_update()
        o = _mesh_da_bmesh(f"concio{k2}", bm, M["pietra"])
        o["spigoli"] = 1
    b("chiave", -8, 8, z_imp + ry - 4, z_imp + ry + 24, 0, 0.18, M["pietra"])
    if barocco:
        semidisco("stemma", 13, 16, z_imp + ry + 26, 0, 0.12, M["pietra"])
        b("stemma_base", -13, 13, z_imp + ry + 24, z_imp + ry + 30, 0, 0.14, M["pietra"])
        b("corona", -14, 14, z_imp + ry + 40, z_imp + ry + 46, 0, 0.13, M["pietra"])
    semidisco("lunetta", hw, ry, z_imp, 0, 0.01, M["buio"])
    for k2 in range(1, 6):
        a = math.pi * k2 / 6
        b(f"ventaglio{k2}", math.cos(a) * hw * 0.5 - 1, math.cos(a) * hw * 0.5 + 1, z_imp, z_imp + math.sin(a) * ry * 0.92, 0.012, 0.025, M["ferro"])
    anello("ventaglio_arco", hw * 0.8, ry * 0.8, hw * 0.74, ry * 0.74, z_imp, 0.012, 0.025, M["ferro"])
    battenti(-hw, hw, z_imp, legno, M)
    b("soglia", -(hw + 16), hw + 16, 0, 9, 0, 0.3, M["pietra"])
    # paracarri: tronchi di cono in pietra ai lati
    for s in (-1, 1):
        for k2 in range(4):
            r = (9 - k2 * 2.0)
            b(f"paracarro{s}_{k2}", s * (hw + 10) - r, s * (hw + 10) + r, k2 * 7.5, (k2 + 1) * 7.5, 0, r * PX * 2.2, M["pietra"])


def murata(sp, M):
    """Finestra murata: resta solo la cornice in pietra (il tamponamento è nel disegno)."""
    h, hw = sp["h"], sp["hw"]
    for s in (-1, 1):
        b(f"stipite{s}", s * hw, s * (hw + 10), 0, h + 6, 0, 0.09, M["pietra"])
    b("davanzale", -(hw + 16), hw + 16, -7, 2, 0, 0.12, M["pietra"])
    b("architrave", -(hw + 15), hw + 15, h + 4, h + 14, 0, 0.1, M["pietra"])


def doccione(sp, M):
    """Doccione in pietra: canale che sputa l'acqua del lastrico solare fuori dal muro."""
    b("canale", -7, 7, 0, 9, 0, 0.42, M["pietra"])
    b("bocca", -5, 5, 2, 9, 0.30, 0.43, M["buio"])
    b("base", -10, 10, -4, 0, 0, 0.12, M["pietra"])


COSTRUISCI = {"finestra": finestra, "portone": portone, "portone_rett": portone_rett, "balcone": balcone,
              "moderna": moderna, "serranda": serranda, "grata": grata, "portale": portale, "murata": murata, "doccione": doccione}

kit = json.load(open(os.path.join(QUI, "kit_facciate.json"), encoding="utf-8"))
kit["kit_doccione"] = {"t": "doccione"}       # lo posa il gioco lungo la linea del tetto delle case storiche
# varianti dei balconi (<nome>_v1.._v3): il gioco ne sceglie una per facciata (OsmTownBuilder.PosaKit)
for nome, sp in list(kit.items()):
    if sp["t"] == "balcone":
        for v in (1, 2, 3):
            kit[f"{nome}_v{v}"] = dict(sp, var=v)
# via i pezzi di un kit vecchio
cartella = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Props")
for f in os.listdir(cartella):
    if f.startswith("kit_") and f[:-5] not in kit and f.endswith(".json"):
        os.remove(os.path.join(cartella, f))
        if os.path.exists(os.path.join(cartella, f + ".meta")):
            os.remove(os.path.join(cartella, f + ".meta"))
# ---- atlante: tutto il kit con UN materiale (una sola chiamata di disegno per pezzo): a sinistra la pietra
# leccese (512x256: u 0..0.5, 1 ripetizione = 4 m), a destra le tinte piatte in celle da 16 px
import bpy  # noqa: E402
import numpy as np  # noqa: E402

TINTE = {}          # nome materiale -> (u, v) al centro della sua cella


def cella(m):
    if m.name not in TINTE:
        k = len(TINTE)
        cx, cy = k % 16, k // 16
        TINTE[m.name] = (0.5 + (cx + 0.5) / 32.0, (cy + 0.5) / 16.0, tuple(m.diffuse_color[:3]))
    return TINTE[m.name][:2]


def in_atlante(o, atlante):
    m = o.data.materials[0]
    if m.get("tex"):
        uv_cubo(o, 4.0)
        for loop_uv in o.data.uv_layers.active.data:
            u, v = loop_uv.uv
            loop_uv.uv = (min(0.495, max(0.005, (u + 0.5) * 0.5)), min(0.995, max(0.005, v + 0.1)))
    else:
        u, v = cella(m)
        if not o.data.uv_layers:
            o.data.uv_layers.new()
        for loop_uv in o.data.uv_layers.active.data:
            loop_uv.uv = (u, v)
    o.data.materials[0] = atlante


def salva_atlante():
    def lin2srgb(c):
        return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
    px = np.ones((256, 512, 4), dtype=np.float32)
    pietra = bpy.data.images.load(os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures", "pietra_leccese.png"))
    w, h = pietra.size
    pp = np.array(pietra.pixels[:], dtype=np.float32).reshape(h, w, 4)
    px[:, :256] = pp[np.linspace(0, h - 1, 256).astype(int)][:, np.linspace(0, w - 1, 256).astype(int)]
    for nome, (u, v, c) in TINTE.items():
        x0 = int((u - 0.5) * 512 - 8 + 256)
        y0 = int(v * 256 - 8)
        px[y0:y0 + 16, x0:x0 + 16, :3] = [lin2srgb(x) for x in c]
    img = bpy.data.images.new("kit_atlas", 512, 256, alpha=False)
    img.pixels[:] = px.ravel()
    img.filepath_raw = os.path.join(QUI, "..", "..", "Assets", "Salento", "Resources", "Salento", "Textures", "props", "kit_atlas.png")
    img.file_format = "PNG"
    img.save()
    print("atlante:", len(TINTE), "tinte")


for nome, sp in kit.items():
    nuova_scena()
    M = mats()
    atlante = materiale("kit_atlas", (1, 1, 1))
    atlante["tex"] = "props/kit_atlas"
    COSTRUISCI[sp["t"]](sp, M)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            in_atlante(o, atlante)
    esporta_prop(nome)
salva_atlante()

# anteprima: un pezzo per tipo, in fila sul muro
import bpy  # noqa: E402
nuova_scena()
M = mats()
x = 0
visti = set()
for nome, sp in kit.items():
    chiave = (sp["t"], sp.get("aperta"), sp.get("arco"), sp.get("timpano"), sp.get("stile"), sp.get("mensoloni"), sp.get("balaustra"), sp.get("cornice", "pietra") == "pietra", sp.get("var"))
    if chiave in visti or sp["t"] in ("moderna", "serranda", "grata", "portone_rett"):
        continue
    visti.add(chiave)
    prima = set(bpy.context.scene.objects)
    COSTRUISCI[sp["t"]](sp, M)
    for o in set(bpy.context.scene.objects) - prima:
        o.location.x += x
        o.location.z += 1.0 if sp["t"] in ("finestra", "moderna", "balcone") else 0.0
    x += 2.6
box("muro", (x / 2 - 1.3, -0.1, 0), (x + 1, 0.2, 4.5), materiale("muro", srgb(236, 230, 214)))
render_anteprima("kit_facciate", distanza=x * 0.9, altezza_camera=2.5, larga=True)
