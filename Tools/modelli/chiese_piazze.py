"""
Chiese dei paesi (quelle senza un modello proprio) e arredi delle piazze.

    blender -b --python Tools/modelli/chiese_piazze.py

Facciate (origine: centro in basso sul muro, +y fuori dal muro; il gioco le scala sulla larghezza
e sull'altezza vere della chiesa, OsmTownBuilder.ChiesaDelPaese):
  chiesa_barocca   12 x 14 m - barocco leccese a due ordini: lesene e semicolonne, portale col timpano spezzato
                   e la nicchia del santo, finestrone, volute, fastigio curvo con la croce, vasi sugli angoli
  chiesa_capanna   10 x 10 m (+ timpano) - romanico pugliese: portale strombato, rosone, archetti pensili
  chiesa_semplice   8 x 9 m - intonaco giallo con lesene in pietra, portale col timpanino, oculo, campanile a vela
  chiesa_cappella   6 x 7 m - cappella o confraternita: portale, finestra, timpano e vela con la campana
Fianchi (stesso muro, li ripete OsmTownBuilder.FianchiChiesa): chiesa_lesena (10 m), chiesa_finestrone (origine sul
davanzale), chiesa_porta_lato.
Campanili: campanile_1 (cella con bifore e cuspide di maiolica), campanile_2 (cupoletta), 3 x 3 x 22 m.
Piazze: fontana_piazza, monumento_caduti, colonna_votiva. Portoni: gradini_1, gradini_2.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comune import (_mesh_da_bmesh, box, cilindro, esporta_prop, materiale, nuova_scena, piramide,  # noqa: E402
                     render_anteprima, sfera, srgb, tubo, uv_cubo)
from edicole import (con_texture, estrudi_x, lastra, percorso_arco, percorso_arco_parziale, quadro,  # noqa: E402
                     sagoma, tornio)


def M():
    return {
        "pietra": con_texture("chiesa_pietra", "pietra_leccese"),
        "giallo": con_texture("chiesa_intonaco", "intonaco_giallo"),
        "legno": materiale("chiesa_legno", srgb(84, 52, 30)),
        "borchie": materiale("chiesa_bronzo", srgb(70, 58, 38), 0.5, 0.6),
        "buio": materiale("chiesa_buio", srgb(28, 24, 22)),
        "vetro": materiale("chiesa_vetro", srgb(70, 86, 98), 0.2),
        "ferro": materiale("chiesa_ferro", srgb(38, 38, 40), 0.5, 0.7),
        "bronzo": materiale("chiesa_bronzo_statua", srgb(74, 86, 66), 0.5, 0.6),
        "campana": materiale("chiesa_campana", srgb(120, 92, 46), 0.4, 0.8),
        "maiolica": materiale("chiesa_maiolica", srgb(196, 160, 54), 0.35),
        "maiolica2": materiale("chiesa_maiolica_verde", srgb(52, 112, 84), 0.35),
        "acqua": materiale("chiesa_acqua", srgb(64, 108, 120), 0.05),
        "marmo": materiale("chiesa_marmo", srgb(226, 222, 212)),
    }


# ---- attrezzi -----------------------------------------------------------------------------------------------

def estrudi_y(nome, profilo_xz, y0, y1, mat):
    """Sagoma nel piano della facciata (x, z) tirata fuori dal muro: volute, timpani, vele."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in profilo_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in profilo_xz]
    n = len(profilo_xz)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _mesh_da_bmesh(nome, bm, mat)
    o["spigoli"] = 1
    return o


def trabeazione(nome, x0, x1, z, mat, y=0.0, alta=0.9, sporto=0.5):
    """Architrave, fregio e cornice aggettante."""
    lastra(nome + "_arch", x0, x1, y, y + 0.28, z, z + alta * 0.35, mat, 0.02)
    lastra(nome + "_fregio", x0 + 0.05, x1 - 0.05, y, y + 0.22, z + alta * 0.35, z + alta * 0.7, mat, 0.01)
    estrudi_x(nome + "_cornice", [(y, z + alta * 0.7), (y + 0.3, z + alta * 0.72), (y + sporto, z + alta * 0.9),
                                   (y + sporto, z + alta), (y, z + alta)], x0 - 0.15, x1 + 0.15, mat)


def lesena(nome, x, z0, z1, mat, larga=0.7, y=0.0, sporto=0.28):
    lastra(nome + "_base", x - larga / 2 - 0.1, x + larga / 2 + 0.1, y, y + sporto + 0.1, z0, z0 + 0.45, mat, 0.03)
    lastra(nome, x - larga / 2, x + larga / 2, y, y + sporto, z0 + 0.45, z1 - 0.4, mat, 0.02)
    lastra(nome + "_cap", x - larga / 2 - 0.08, x + larga / 2 + 0.08, y, y + sporto + 0.08, z1 - 0.4, z1 - 0.15, mat, 0.02)
    lastra(nome + "_abaco", x - larga / 2 - 0.14, x + larga / 2 + 0.14, y, y + sporto + 0.14, z1 - 0.15, z1, mat, 0.02)


def semicolonna(nome, x, z0, z1, r, mat, y=0.0):
    lastra(nome + "_plinto", x - r - 0.12, x + r + 0.12, y, y + r + 0.15, z0, z0 + 0.5, mat, 0.03)
    tornio(nome + "_base", [(0, 0), (r + 0.1, 0), (r + 0.1, 0.08), (r + 0.02, 0.18), (r, 0.22), (0, 0.22)], (x, y, z0 + 0.5), mat, 12)
    tornio(nome, [(0, 0), (r, 0), (r * 0.86, z1 - z0 - 1.25), (0, z1 - z0 - 1.25)], (x, y, z0 + 0.72), mat, 12)
    tornio(nome + "_cap", [(0, 0), (r * 0.86, 0), (r * 1.05, 0.25), (r * 1.3, 0.45), (r * 1.3, 0.53), (0, 0.53)],
           (x, y, z1 - 0.53), mat, 12)


def statua(nome, x, y, z, alta, mat):
    """Santo in piedi col manto: corpo tornito, testa, braccio benedicente, aureola."""
    tornio(nome, [(0, 0), (alta * 0.16, 0), (alta * 0.15, alta * 0.2), (alta * 0.12, alta * 0.5), (alta * 0.13, alta * 0.68),
                  (alta * 0.1, alta * 0.78), (alta * 0.05, alta * 0.82), (0, alta * 0.82)], (x, y, z), mat, 10)
    sfera(nome + "_testa", (x, y, z + alta * 0.9), alta * 0.075, mat, 6, 8)
    tubo(nome + "_braccio", [(x + alta * 0.1, y + 0.02, z + alta * 0.7), (x + alta * 0.17, y + alta * 0.1, z + alta * 0.6),
                             (x + alta * 0.15, y + alta * 0.14, z + alta * 0.76)], [alta * 0.035] * 3, mat, 6)
    tornio(nome + "_basamento", [(0, 0), (alta * 0.2, 0), (alta * 0.2, alta * 0.06), (0, alta * 0.06)], (x, y, z - alta * 0.06), mat, 10)


def croce(nome, x, z, alta, mat, y=0.0):
    lastra(nome + "_v", x - alta * 0.06, x + alta * 0.06, y, y + alta * 0.1, z, z + alta, mat, 0.01)
    lastra(nome + "_o", x - alta * 0.3, x + alta * 0.3, y, y + alta * 0.1, z + alta * 0.62, z + alta * 0.74, mat, 0.01)


def vaso_pinnacolo(nome, x, y, z, s, mat):
    tornio(nome, [(0, 0), (0.22 * s, 0), (0.22 * s, 0.1 * s), (0.12 * s, 0.18 * s), (0.28 * s, 0.42 * s), (0.25 * s, 0.6 * s),
                  (0.12 * s, 0.68 * s), (0.08 * s, 0.85 * s), (0.14 * s, 0.95 * s), (0, 1.15 * s)], (x, y, z), mat, 10)


def battenti(nome, hw, z0, z1, mat_legno, mat_b, y=0.02, arco=False):
    """Portone a due battenti con le specchiature e le borchie."""
    quadro(nome + "_fondo", -hw, hw, z0, z1, y, mat_legno, arco_r=hw if arco else None)
    zt = z1 - (hw if arco else 0)
    for s in (-1, 1):
        for k, (a, b) in enumerate(((0.08, 0.42), (0.5, 0.92))):
            zz0, zz1 = z0 + (zt - z0) * a, z0 + (zt - z0) * b
            lastra(f"{nome}_spec{s}{k}", min(s * 0.12, s * (hw - 0.12)), max(s * 0.12, s * (hw - 0.12)), y, y + 0.05,
                   zz0, zz1, mat_legno, 0.015)
        sfera(f"{nome}_batt{s}", (s * 0.18, y + 0.07, z0 + (zt - z0) * 0.48), 0.05, mat_b, 4, 6)
    lastra(nome + "_giunto", -0.025, 0.025, y, y + 0.06, z0, zt, mat_legno, 0.005)


def portale_timpano(nome, hw, h, P, spezzato=True, y0=0.0):
    """Portale rettangolare con cornice modanata, mensoloni e timpano (spezzato con la nicchia o intero)."""
    battenti(nome + "_porta", hw, 0.0, h, P["legno"], P["borchie"], y=y0 + 0.01)
    sagoma(nome + "_cornice", [(-hw, 0, -1, 0), (-hw, h, -1, 1), (hw, h, 1, 1), (hw, 0, 1, 0)],
           [(0, 0.0), (0, 0.18), (0.08, 0.24), (0.2, 0.22), (0.3, 0.12), (0.34, 0.0)], P["pietra"], y0=y0)
    for s in (-1, 1):
        estrudi_x(f"{nome}_mensolone{s}", [(y0, h - 0.6), (y0 + 0.2, h - 0.62), (y0 + 0.45, h + 0.02), (y0, h + 0.02)],
                  s * (hw + 0.36) - 0.13, s * (hw + 0.36) + 0.13, P["pietra"])
    trabeazione(nome + "_trab", -hw - 0.55, hw + 0.55, h + 0.02, P["pietra"], y=y0, alta=0.55, sporto=0.5)
    zt = h + 0.57
    if spezzato:
        r = hw + 0.7
        for a0, a1 in ((math.radians(175), math.radians(120)), (math.radians(60), math.radians(5))):
            sagoma(f"{nome}_timpano{a0:.1f}", percorso_arco_parziale(0, zt - r * 0.45, r, a0, a1, 6),
                   [(-0.18, 0.0), (-0.18, 0.4), (0.0, 0.5), (0.12, 0.38), (0.12, 0.0)], P["pietra"], y0=y0)
    else:
        sagoma(nome + "_timpano", [(-hw - 0.6, zt, -0.3, 1), (0, zt + (hw + 0.6) * 0.42, 0, 1), (hw + 0.6, zt, 0.3, 1)],
               [(-0.2, 0.0), (-0.2, 0.35), (0.0, 0.45), (0.12, 0.3), (0.12, 0.0)], P["pietra"], y0=y0)
        estrudi_y(nome + "_timpano_fondo", [(-hw - 0.5, zt), (hw + 0.5, zt), (0, zt + (hw + 0.5) * 0.4)], y0, y0 + 0.12, P["pietra"])
    lastra(nome + "_soglia", -hw - 0.5, hw + 0.5, y0, y0 + 0.5, -0.02, 0.06, P["pietra"], 0.02)


def finestra(nome, hw, z0, z1, P, arco=True, y0=0.0, timpano=False):
    quadro(nome + "_vetro", -hw, hw, z0, z1, y0 + 0.005, P["vetro"], arco_r=hw if arco else None)
    if arco:
        sagoma(nome + "_cornice", percorso_arco(2 * hw, z1 - hw - z0, hw), [(0, 0.0), (0, 0.15), (0.1, 0.2), (0.22, 0.14), (0.25, 0.0)],
               P["pietra"], y0=y0)
        for o in bpy.context.scene.objects:
            if o.name == nome + "_cornice":
                o.data.transform(Matrix.Translation((0, 0, z0)))
    else:
        sagoma(nome + "_cornice", [(-hw, z0, -1, -1), (-hw, z1, -1, 1), (hw, z1, 1, 1), (hw, z0, 1, -1)],
               [(0, 0.0), (0, 0.15), (0.1, 0.2), (0.22, 0.14), (0.25, 0.0)], P["pietra"], chiuso=True, y0=y0)
    lastra(nome + "_davanzale", -hw - 0.3, hw + 0.3, y0, y0 + 0.3, z0 - 0.18, z0, P["pietra"], 0.02)
    if timpano:
        trabeazione(nome + "_trab", -hw - 0.3, hw + 0.3, z1 + 0.25, P["pietra"], y=y0, alta=0.35, sporto=0.3)


def nicchia_santo(nome, x, z0, hw, h, P, y0=0.0):
    quadro(nome + "_fondo", x - hw, x + hw, z0, z0 + h, y0 + 0.005, P["buio"], arco_r=hw)
    o = sagoma(nome + "_cornice", percorso_arco(2 * hw, h - hw, hw), [(0, 0.0), (0, 0.14), (0.1, 0.18), (0.2, 0.0)], P["pietra"], y0=y0)
    o.data.transform(Matrix.Translation((x, 0, z0)))
    lastra(nome + "_mensola", x - hw - 0.15, x + hw + 0.15, y0, y0 + 0.4, z0 - 0.15, z0, P["pietra"], 0.02)
    statua(nome + "_statua", x, y0 + 0.2, z0 + 0.08, h * 0.82, P["pietra"])


def rosone(nome, z, r, P, y0=0.0):
    quadro(nome + "_vetro", -r, r, z - r, z + r, y0 + 0.01, P["vetro"], arco_r=None)
    giro = [(r * math.cos(a), z + r * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    sagoma(nome + "_anello", giro, [(0, 0.0), (0, 0.25), (0.12, 0.32), (0.3, 0.3), (0.42, 0.18), (0.46, 0.0)], P["pietra"],
           chiuso=True, y0=y0)
    # il vetro quadrato dietro il rosone: copre solo il tondo (resto dentro il muro di riempimento)
    riempi = [(-r - 0.5, z - r - 0.5), (r + 0.5, z - r - 0.5), (r + 0.5, z + r + 0.5), (-r - 0.5, z + r + 0.5)]
    _ = riempi
    tornio(nome + "_mozzo", [(0, 0), (r * 0.2, 0), (r * 0.18, 0.18), (0, 0.22)], (0, y0 + 0.02, z), P["pietra"], 12)
    for o in bpy.context.scene.objects:
        if o.name == nome + "_mozzo":
            o.data.transform(Matrix.Translation((0, y0 + 0.02, z)) @ Matrix.Rotation(-math.pi / 2, 4, "X")
                             @ Matrix.Translation((0, -(y0 + 0.02), -z)))
    for k in range(12):
        a = 2 * math.pi * k / 12
        tubo(f"{nome}_raggio{k}", [(r * 0.2 * math.cos(a), y0 + 0.08, z + r * 0.2 * math.sin(a)),
                                   (r * 0.98 * math.cos(a), y0 + 0.08, z + r * 0.98 * math.sin(a))], [0.06, 0.06], P["pietra"], 5)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        cx, cz = r * 0.75 * math.cos(a), z + r * 0.75 * math.sin(a)
        giro2 = [(cx + r * 0.16 * math.cos(b), cz + r * 0.16 * math.sin(b), math.cos(b), math.sin(b)) for b in np.linspace(0, 2 * math.pi, 9)[:-1]]
        sagoma(f"{nome}_archetto{k}", giro2, [(0, 0.04), (0, 0.1), (0.05, 0.1), (0.05, 0.04)], P["pietra"], chiuso=True, y0=y0)


def muro_riempimento(nome, contorno, buchi_z, mat, y=0.0, spessore=0.06):
    """Pannello di fondo della facciata (copre il muro piatto dell'edificio): poligono nel piano x-z."""
    return estrudi_y(nome, contorno, y - 0.02, y + spessore, mat)


# ---- facciate ------------------------------------------------------------------------------------------------

def chiesa_barocca(P):
    W, H = 12.0, 14.0
    p = P["pietra"]
    muro_riempimento("fondo", [(-W / 2, 0), (W / 2, 0), (W / 2, 8.9), (3.4, 8.9), (3.4, H), (-3.4, H), (-3.4, 8.9), (-W / 2, 8.9)], None, p)
    lastra("zoccolo", -W / 2 - 0.1, W / 2 + 0.1, 0, 0.35, 0, 0.6, p, 0.03)
    # ordine inferiore: lesene agli angoli, semicolonne ai lati del portale, nicchie in mezzo
    for s in (-1, 1):
        lesena(f"lesena_ang{s}", s * 5.6, 0.6, 8.0, p, 0.8)
        lesena(f"lesena_med{s}", s * 3.2, 0.6, 8.0, p, 0.7)
        semicolonna(f"colonna{s}", s * 2.2, 0.6, 8.0, 0.32, p, y=0.25)
        nicchia_santo(f"nicchia{s}", s * 4.4, 3.2, 0.55, 2.4, P, y0=0.05)
        finestra(f"finestrella{s}", 0.4, 6.2, 7.3, P, arco=False, y0=0.05)
    trabeazione("trab1", -W / 2 - 0.1, W / 2 + 0.1, 8.0, p, alta=0.9, sporto=0.6)
    portale_timpano("portale", 1.05, 4.2, P, spezzato=True, y0=0.06)
    nicchia_santo("nicchia_portale", 0, 5.55, 0.42, 1.75, P, y0=0.15)
    # ordine superiore
    for s in (-1, 1):
        lesena(f"lesena_sup{s}", s * 3.0, 8.9, 13.2, p, 0.6)
        lesena(f"lesena_sup_in{s}", s * 1.8, 8.9, 13.2, p, 0.45)
        vaso_pinnacolo(f"vaso{s}", s * 5.6, 0.3, 8.9, 1.1, p)
        # voluta che raccorda i due ordini
        prof = [(s * 3.4, 8.9), (s * 3.4, 11.6)]
        for k in range(10):
            a = math.pi / 2 * k / 9
            prof.append((s * (3.4 + 2.1 * (1 - math.cos(a))), 8.9 + 2.5 * (1 - math.sin(a)) + 0.1))
        prof.append((s * 5.5, 8.9))
        if s < 0:
            prof = list(reversed(prof))
        estrudi_y(f"voluta{s}", prof, 0.0, 0.32, p)
        cilindro(f"ricciolo{s}", (s * 5.35, 0.0, 9.15), 0.32, 0.4, p, 10)
        for o in bpy.context.scene.objects:
            if o.name == f"ricciolo{s}":
                o.data.transform(Matrix.Translation((s * 5.35, 0.0, 9.15)) @ Matrix.Rotation(-math.pi / 2, 4, "X")
                                 @ Matrix.Translation((-s * 5.35, 0.0, -9.15)))
    finestra("finestrone", 0.85, 9.7, 12.4, P, arco=True, y0=0.05)
    trabeazione("trab2", -3.4, 3.4, 13.2, p, alta=0.8, sporto=0.5)
    # fastigio curvo con la croce
    prof = [(-3.2, 14.0)] + [(3.2 * math.cos(a), 14.0 + 0.9 * math.sin(a)) for a in np.linspace(math.pi, 0, 15)][1:-1] + [(3.2, 14.0)]
    estrudi_y("fastigio", prof, -0.02, 0.25, p)
    sagoma("fastigio_cornice", [(x, z, x / 3.2, (z - 14.0) / 0.9) for x, z in prof],
           [(-0.1, 0.0), (-0.1, 0.35), (0.05, 0.42), (0.15, 0.3), (0.15, 0.0)], p)
    croce("croce", 0, 14.85, 1.5, P["ferro"], y=0.05)
    for s in (-1, 1):
        vaso_pinnacolo(f"vaso_sup{s}", s * 3.2, 0.25, 14.0, 0.9, p)


def chiesa_capanna(P):
    W, H, G = 10.0, 10.0, 3.6
    p = P["pietra"]
    muro_riempimento("fondo", [(-W / 2, 0), (W / 2, 0), (W / 2, H), (0, H + G), (-W / 2, H)], None, p)
    lastra("zoccolo", -W / 2 - 0.1, W / 2 + 0.1, 0, 0.3, 0, 0.5, p, 0.03)
    for s in (-1, 1):
        lesena(f"lesena{s}", s * (W / 2 - 0.35), 0.5, H, p, 0.7, sporto=0.2)
        lesena(f"lesena_med{s}", s * 2.4, 0.5, 6.0, p, 0.5, sporto=0.18)
        finestra(f"monofora{s}", 0.28, 4.0, 6.0, P, arco=True, y0=0.05)
        for o in bpy.context.scene.objects:
            if o.name.startswith(f"monofora{s}"):
                o.data.transform(Matrix.Translation((s * 3.6, 0, 0)))
    # portale strombato: tre ghiere concentriche che rientrano, lunetta, protiro su due colonne
    hw, hp = 1.0, 3.2
    battenti("porta", hw, 0.0, hp, P["legno"], P["borchie"], y=0.01)
    quadro("lunetta", -hw, hw, hp, hp + hw, 0.012, P["buio"], arco_r=hw)
    for k in range(3):
        w_ = hw + 0.22 * (k + 1)
        o = sagoma(f"ghiera{k}", percorso_arco(2 * w_, hp, w_), [(-0.22, 0.0), (-0.22, 0.1 + 0.08 * k), (0, 0.1 + 0.08 * k + 0.06), (0, 0.0)], p)
        _ = o
    for s in (-1, 1):
        semicolonna(f"protiro_col{s}", s * 1.9, 0.0, 3.5, 0.18, p, y=0.9)
        sfera(f"leone{s}", (s * 1.9, 0.9, 0.35), 0.35, p, 6, 8, schiaccia=0.8)
    estrudi_y("protiro_tetto", [(-2.3, 3.5), (2.3, 3.5), (0, 4.6)], 0.0, 1.2, p)
    sagoma("protiro_cornice", [(-2.4, 3.5, -0.4, 1), (0, 4.7, 0, 1), (2.4, 3.5, 0.4, 1)], [(-0.12, 1.25), (0.0, 1.32), (0.1, 1.25), (0.1, 0.0), (-0.12, 0.0)], p)
    rosone("rosone", 7.3, 1.35, P, y0=0.05)
    # cornice degli spioventi con gli archetti pensili sotto
    sagoma("spioventi", [(-W / 2 - 0.2, H - 0.1, -0.3, 1), (0, H + G + 0.1, 0, 1), (W / 2 + 0.2, H - 0.1, 0.3, 1)],
           [(-0.3, 0.0), (-0.3, 0.3), (-0.1, 0.42), (0.1, 0.42), (0.1, 0.0)], p)
    n = 9
    for s in (-1, 1):
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            xa, xb = s * (W / 2 - 0.1) * (1 - t0), s * (W / 2 - 0.1) * (1 - t1)
            za, zb = H - 0.45 + G * t0, H - 0.45 + G * t1
            cx, cz = (xa + xb) / 2, (za + zb) / 2
            rr = abs(xb - xa) / 2
            o = sagoma(f"archetto{s}_{k}", percorso_arco_parziale(0, 0, rr, math.pi, 0, 5), [(-0.07, 0.0), (-0.07, 0.14), (0.0, 0.14), (0.0, 0.0)], p)
            o.data.transform(Matrix.Translation((cx, 0, cz - 0.25)))
    croce("croce", 0, H + G + 0.2, 1.2, p, y=0.0)


def chiesa_semplice(P, vela=True):
    W, H = 8.0, 9.0
    p, g = P["pietra"], P["giallo"]
    muro_riempimento("fondo", [(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], None, g)
    lastra("zoccolo", -W / 2 - 0.05, W / 2 + 0.05, 0, 0.18, 0, 0.7, p, 0.03)
    for s in (-1, 1):
        lesena(f"lesena{s}", s * (W / 2 - 0.35), 0.7, H - 0.6, p, 0.7, sporto=0.18)
        lesena(f"lesena_in{s}", s * 1.85, 0.7, H - 0.6, p, 0.5, sporto=0.15)
        finestra(f"finestra{s}", 0.42, 3.4, 5.0, P, arco=False, y0=0.05)
        for o in bpy.context.scene.objects:
            if o.name.startswith(f"finestra{s}"):
                o.data.transform(Matrix.Translation((s * 2.95, 0, 0)))
    lastra("marcapiano", -W / 2, W / 2, 0, 0.2, 5.6, 5.85, p, 0.02)
    portale_timpano("portale", 0.9, 3.4, P, spezzato=False, y0=0.04)
    # oculo ovale
    giro = [(0.75 * math.cos(a), 7.0 + 0.55 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)[:-1]]
    sagoma("oculo", giro, [(0, 0.0), (0, 0.18), (0.1, 0.22), (0.25, 0.0)], p, chiuso=True)
    quadro("oculo_vetro", -0.75, 0.75, 6.45, 7.55, 0.01, P["vetro"])
    trabeazione("cornicione", -W / 2 - 0.1, W / 2 + 0.1, H - 0.6, p, alta=0.6, sporto=0.45)
    # timpano triangolare
    estrudi_y("timpano", [(-W / 2, H), (W / 2, H), (0, H + 1.9)], -0.02, 0.1, g)
    sagoma("timpano_cornice", [(-W / 2 - 0.2, H, -0.4, 1), (0, H + 2.0, 0, 1), (W / 2 + 0.2, H, 0.4, 1)],
           [(-0.2, 0.0), (-0.2, 0.3), (0.0, 0.4), (0.12, 0.3), (0.12, 0.0)], p)
    if vela:
        campanile_a_vela("vela", W / 2 - 1.0, H, P)
    croce("croce", 0, H + 2.0, 1.0, P["ferro"], y=0.0)


def campanile_a_vela(nome, x, z, P):
    """Muro della campana sopra la facciata: archetto con la campana, coronamento e croce."""
    p = P["pietra"]
    estrudi_y(nome, [(x - 0.75, z), (x + 0.75, z), (x + 0.75, z + 1.9), (x, z + 2.3), (x - 0.75, z + 1.9)], -0.3, 0.05, p)
    quadro(nome + "_luce", x - 0.42, x + 0.42, z + 0.5, z + 1.65, 0.06, P["buio"], arco_r=0.42)
    for o in bpy.context.scene.objects:
        if o.name == nome + "_luce":
            pass
    tornio(nome + "_campana", [(0, 0), (0.28, 0), (0.24, 0.08), (0.17, 0.3), (0.15, 0.45), (0, 0.5)], (x, -0.12, z + 0.72), P["campana"], 10)
    lastra(nome + "_ceppo", x - 0.3, x + 0.3, -0.25, 0.0, z + 1.2, z + 1.3, P["legno"], 0.01)
    croce(nome + "_croce", x, z + 2.25, 0.6, P["ferro"], y=-0.15)


def chiesa_cappella(P):
    W, H = 6.0, 7.0
    p, g = P["pietra"], P["giallo"]
    muro_riempimento("fondo", [(-W / 2, 0), (W / 2, 0), (W / 2, H), (0, H + 1.6), (-W / 2, H)], None, g)
    lastra("zoccolo", -W / 2 - 0.05, W / 2 + 0.05, 0, 0.16, 0, 0.5, p, 0.03)
    for s in (-1, 1):
        lesena(f"lesena{s}", s * (W / 2 - 0.3), 0.5, H - 0.4, p, 0.6, sporto=0.15)
    portale_timpano("portale", 0.75, 2.9, P, spezzato=False, y0=0.04)
    finestra("finestra", 0.4, 4.7, 5.9, P, arco=True, y0=0.04)
    trabeazione("cornicione", -W / 2 - 0.05, W / 2 + 0.05, H - 0.4, p, alta=0.45, sporto=0.35)
    sagoma("timpano_cornice", [(-W / 2 - 0.15, H, -0.4, 1), (0, H + 1.7, 0, 1), (W / 2 + 0.15, H, 0.4, 1)],
           [(-0.18, 0.0), (-0.18, 0.28), (0.0, 0.36), (0.1, 0.26), (0.1, 0.0)], p)
    campanile_a_vela("vela", 0.0, H + 1.55, P)


def finestrone(P):
    """Finestra alta dei fianchi: 1.4 x 3 m ad arco, vetro scuro e ferri."""
    finestra("finestrone", 0.7, 0.0, 3.0, P)
    for x in (-0.35, 0.0, 0.35):
        lastra(f"ferro_v{x}", x - 0.02, x + 0.02, 0.02, 0.05, 0.0, 2.9 if x == 0 else 2.75, P["ferro"], 0.0)
    for z in (0.75, 1.5, 2.25):
        lastra(f"ferro_o{z}", -0.7, 0.7, 0.02, 0.05, z - 0.02, z + 0.02, P["ferro"], 0.0)


def campanile(P, tipo):
    """Torre di 3 x 3 m alta 22: fusto a ripiani, cella campanaria con bifore sui quattro lati, cuspide."""
    p = P["pietra"]
    L = 3.0
    h_fusto = 15.0
    lastra("basamento", -L / 2 - 0.15, L / 2 + 0.15, -L / 2 - 0.15, L / 2 + 0.15, 0, 1.0, p, 0.04)
    lastra("fusto", -L / 2, L / 2, -L / 2, L / 2, 1.0, h_fusto, p, 0.02)
    for zz in (5.5, 10.5, h_fusto):
        lastra(f"fascia{zz}", -L / 2 - 0.12, L / 2 + 0.12, -L / 2 - 0.12, L / 2 + 0.12, zz - 0.3, zz, p, 0.03)
    for a in range(4):
        rot = Matrix.Rotation(math.pi / 2 * a, 4, "Z")
        prima = set(bpy.context.scene.objects)
        # finestrella sul fusto e bifora nella cella
        quadro(f"feritoia{a}", -0.18, 0.18, 7.5, 8.6, L / 2 + 0.005, P["buio"], arco_r=0.18)
        for s in (-1, 1):
            quadro(f"bifora{a}{s}", s * 0.55 - 0.42, s * 0.55 + 0.42, h_fusto + 0.4, h_fusto + 2.9, L / 2 + 0.005, P["buio"], arco_r=0.42)
            o = sagoma(f"bifora_cornice{a}{s}", percorso_arco(0.84, 2.08, 0.42), [(0, 0.0), (0, 0.12), (0.12, 0.12), (0.12, 0.0)], p)
            o.data.transform(Matrix.Translation((s * 0.55, L / 2, h_fusto + 0.4)))
        lastra(f"colonnina{a}", -0.08, 0.08, L / 2 - 0.1, L / 2 + 0.08, h_fusto + 0.4, h_fusto + 2.5, p, 0.01)
        lastra(f"balaustra{a}", -L / 2, L / 2, L / 2, L / 2 + 0.22, h_fusto + 0.25, h_fusto + 0.45, p, 0.02)
        for o in set(bpy.context.scene.objects) - prima:
            o.data.transform(rot)
    lastra("cella", -L / 2 + 0.02, L / 2 - 0.02, -L / 2 + 0.02, L / 2 - 0.02, h_fusto, h_fusto + 3.4, p, 0.02)
    for s in (-1, 1):
        tornio(f"campana{s}", [(0, 0), (0.42, 0), (0.36, 0.12), (0.25, 0.45), (0.22, 0.7), (0, 0.76)],
               (s * 0.55, L / 2 + 0.05, h_fusto + 0.9), P["campana"], 10)
    lastra("cornicione", -L / 2 - 0.25, L / 2 + 0.25, -L / 2 - 0.25, L / 2 + 0.25, h_fusto + 3.4, h_fusto + 3.75, p, 0.05)
    zt = h_fusto + 3.75
    if tipo == 1:
        # tamburo ottagonale e cuspide piramidale di maiolica a squame gialle e verdi
        tornio("tamburo", [(0, 0), (1.15, 0), (1.15, 0.9), (1.25, 1.0), (0, 1.0)], (0, 0, zt), p, 8)
        tornio("cuspide", [(0, 0), (1.05, 0), (0.0, 3.2)], (0, 0, zt + 1.0), P["maiolica"], 8)
        for k in range(1, 4):
            tornio(f"squame{k}", [(0, 0), (1.06 * (1 - k * 0.24), 0), (1.06 * (1 - k * 0.24) - 0.05, 0.25), (0, 0.25)],
                   (0, 0, zt + 1.0 + 3.2 * k * 0.24 - 0.1), P["maiolica2"], 8)
        sfera("pomo", (0, 0, zt + 4.3), 0.18, P["bronzo"], 5, 8)
        croce("croce", 0, zt + 4.4, 1.1, P["ferro"], y=-0.05)
    else:
        # cupoletta su tamburo con i pinnacoli agli angoli
        tornio("tamburo", [(0, 0), (1.2, 0), (1.2, 1.1), (1.3, 1.2), (0, 1.2)], (0, 0, zt), p, 12)
        tornio("cupola", [(0, 0)] + [(1.2 * math.cos(a), 1.4 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 8)], (0, 0, zt + 1.2), P["maiolica2"], 12)
        tornio("lanternino", [(0, 0), (0.25, 0), (0.25, 0.5), (0.32, 0.55), (0, 0.8)], (0, 0, zt + 2.55), p, 8)
        for sx in (-1, 1):
            for sz in (-1, 1):
                vaso_pinnacolo(f"pinnacolo{sx}{sz}", sx * (L / 2 + 0.05), sz * (L / 2 + 0.05), zt, 0.8, p)
        croce("croce", 0, zt + 3.3, 1.0, P["ferro"], y=-0.05)


# ---- arredi delle piazze -------------------------------------------------------------------------------------

def gradoni(nome, lati, raggi, alti, mat, z=0.0):
    for k, (r, a) in enumerate(zip(raggi, alti)):
        tornio(f"{nome}{k}", [(0, 0), (r, 0), (r, a), (0, a)], (0, 0, z), mat, lati)
        z += a
    return z


def fontana_piazza(P):
    p, acqua = P["pietra"], P["acqua"]
    z = gradoni("gradino", 8, [3.3, 3.0], [0.16, 0.16], p)
    # vasca ottagonale col bordo modanato
    tornio("vasca", [(0, 0), (2.75, 0), (2.75, 0.15), (2.68, 0.25), (2.68, 0.55), (2.82, 0.62), (2.82, 0.72), (2.5, 0.72),
                     (2.5, 0.2), (0, 0.2)], (0, 0, z), p, 8)
    tornio("acqua", [(0, 0), (2.52, 0), (2.52, 0.46), (0, 0.46)], (0, 0, z), acqua, 16)
    # fusto a balaustro, catino tondo e pigna in cima con i getti
    tornio("fusto", [(0, 0), (0.6, 0), (0.6, 0.3), (0.38, 0.45), (0.5, 0.9), (0.28, 1.3), (0.24, 1.6), (0.36, 1.75), (0, 1.75)],
           (0, 0, z + 0.2), p, 12)
    tornio("catino", [(0, 0), (0.35, 0), (1.25, 0.3), (1.35, 0.45), (1.28, 0.5), (0, 0.4)], (0, 0, z + 1.95), p, 16)
    tornio("acqua_catino", [(0, 0), (1.22, 0), (1.22, 0.02), (0, 0.02)], (0, 0, z + 2.38), acqua, 16)
    tornio("pigna", [(0, 0), (0.18, 0), (0.24, 0.25), (0.2, 0.5), (0.1, 0.7), (0, 0.78)], (0, 0, z + 2.4), p, 10)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        tubo(f"getto{k}", [(0.15 * math.cos(a), 0.15 * math.sin(a), z + 2.7), (0.8 * math.cos(a), 0.8 * math.sin(a), z + 2.9),
                           (1.1 * math.cos(a), 1.1 * math.sin(a), z + 2.45)], [0.025, 0.03, 0.035], P["acqua"], 5)
    for k in range(8):
        a = 2 * math.pi * k / 8
        tornio(f"mascherone{k}", [(0, 0), (0.14, 0), (0.12, 0.12), (0, 0.16)], (0.42 * math.cos(a), 0.42 * math.sin(a), z + 0.95), p, 6)


def monumento_caduti(P):
    p, br, m = P["pietra"], P["bronzo"], P["marmo"]
    z = gradoni("gradino", 4, [2.9, 2.5, 2.1], [0.2, 0.2, 0.2], p)
    lastra("basamento", -1.4, 1.4, -1.4, 1.4, z, z + 0.7, p, 0.05)
    lastra("dado", -1.05, 1.05, -1.05, 1.05, z + 0.7, z + 2.6, p, 0.04)
    for a in range(4):
        rot = Matrix.Rotation(math.pi / 2 * a, 4, "Z")
        prima = set(bpy.context.scene.objects)
        lastra(f"lapide{a}", -0.75, 0.75, 1.05, 1.08, z + 1.0, z + 2.3, m, 0.005)
        for r in range(6):
            lastra(f"nomi{a}_{r}", -0.55, 0.55 - 0.15 * (r % 3), 1.08, 1.085, z + 1.2 + r * 0.16, z + 1.25 + r * 0.16, P["buio"], 0)
        tornio(f"corona{a}", [(0.2, 0), (0.28, 0.04), (0.2, 0.08)], (0, 1.1, z + 2.05), br, 10)
        for o in set(bpy.context.scene.objects) - prima:
            if o.name.startswith("corona"):
                o.data.transform(Matrix.Translation((0, 1.1, z + 2.05)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, -1.1, -(z + 2.05))))
            o.data.transform(rot)
    lastra("cornice", -1.25, 1.25, -1.25, 1.25, z + 2.6, z + 2.85, p, 0.05)
    # obelisco con la Vittoria alata in bronzo in cima
    zo = z + 2.85
    bm = bmesh.new()
    for (r0, z0), (r1, z1) in [((0.62, 0), (0.42, 4.2))]:
        v0 = [bm.verts.new((r0 * sx, r0 * sy, zo + z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        v1 = [bm.verts.new((r1 * sx, r1 * sy, zo + z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            bm.faces.new((v0[i], v0[(i + 1) % 4], v1[(i + 1) % 4], v1[i]))
        bm.faces.new(list(reversed(v0)))
        bm.faces.new(v1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _mesh_da_bmesh("obelisco", bm, p)
    ob["spigoli"] = 1
    lastra("capitello", -0.55, 0.55, -0.55, 0.55, zo + 4.2, zo + 4.45, p, 0.03)
    statua("vittoria", 0, 0, zo + 4.55, 2.0, br)
    for s in (-1, 1):
        prof = [(s * 0.1, zo + 5.9), (s * 0.9, zo + 6.7), (s * 1.05, zo + 6.4), (s * 0.7, zo + 5.9), (s * 0.12, zo + 5.6)]
        if s < 0:
            prof = list(reversed(prof))
        bm = bmesh.new()
        a = [bm.verts.new((x, -0.12, zz)) for x, zz in prof]
        b = [bm.verts.new((x, -0.2, zz + 0.05)) for x, zz in prof]
        n = len(prof)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = _mesh_da_bmesh(f"ala{s}", bm, br)
        o["spigoli"] = 1
    # paracarri con la catena attorno
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        x, y = 3.3 * math.cos(a), 3.3 * math.sin(a)
        tornio(f"paracarro{k}", [(0, 0), (0.17, 0), (0.15, 0.6), (0.1, 0.7), (0, 0.72)], (x, y, 0), p, 8)
        a2 = 2 * math.pi * (k + 1.5) / 8
        x2, y2 = 3.3 * math.cos(a2), 3.3 * math.sin(a2)
        tubo(f"catena{k}", [(x, y, 0.6), ((x + x2) / 2, (y + y2) / 2, 0.42), (x2, y2, 0.6)], [0.02] * 3, P["ferro"], 4)


def colonna_votiva(P):
    p = P["pietra"]
    z = gradoni("gradino", 4, [2.6, 2.2, 1.8], [0.22, 0.22, 0.22], p)
    lastra("piedistallo", -1.2, 1.2, -1.2, 1.2, z, z + 0.5, p, 0.04)
    lastra("dado", -0.95, 0.95, -0.95, 0.95, z + 0.5, z + 2.4, p, 0.04)
    lastra("cimasa", -1.15, 1.15, -1.15, 1.15, z + 2.4, z + 2.7, p, 0.05)
    for a in range(4):
        prima = set(bpy.context.scene.objects)
        lastra(f"stemma{a}", -0.35, 0.35, 0.95, 1.0, z + 1.1, z + 1.9, p, 0.02)
        for o in set(bpy.context.scene.objects) - prima:
            o.data.transform(Matrix.Rotation(math.pi / 2 * a, 4, "Z"))
    zc = z + 2.7
    tornio("base", [(0, 0), (0.75, 0), (0.75, 0.15), (0.62, 0.3), (0.58, 0.4), (0, 0.4)], (0, 0, zc), p, 16)
    tornio("fusto", [(0, 0), (0.55, 0), (0.5, 7.0), (0, 7.0)], (0, 0, zc + 0.4), p, 16)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        tubo(f"scanalatura{k}", [(0.555 * math.cos(a), 0.555 * math.sin(a), zc + 0.6), (0.505 * math.cos(a), 0.505 * math.sin(a), zc + 7.2)],
             [0.035, 0.03], p, 4)
    # capitello composito: campana di foglie e abaco
    tornio("capitello", [(0, 0), (0.52, 0), (0.6, 0.3), (0.75, 0.6), (0.82, 0.75), (0, 0.75)], (0, 0, zc + 7.4), p, 16)
    for k in range(8):
        a = 2 * math.pi * k / 8
        sfera(f"foglia{k}", (0.68 * math.cos(a), 0.68 * math.sin(a), zc + 7.85), 0.16, p, 4, 6, schiaccia=1.5)
    lastra("abaco", -0.85, 0.85, -0.85, 0.85, zc + 8.15, zc + 8.4, p, 0.03)
    statua("santo", 0, 0, zc + 8.5, 2.4, P["bronzo"])
    tornio("aureola", [(0.32, 0), (0.36, 0), (0.36, 0.03), (0.32, 0.03)], (0, -0.05, zc + 8.5 + 2.3), P["maiolica"], 16)


def gradini(P, n):
    """Gradini di pietra consumati davanti a un portone (1.7 m), il più alto contro la soglia."""
    p = P["pietra"]
    for k in range(n):
        d = 0.36 * (n - k)
        lastra(f"gradino{k}", -0.85 - 0.08 * (n - k), 0.85 + 0.08 * (n - k), 0, d, 0.15 * k, 0.15 * (k + 1), p, 0.035)


# ---- esportazione --------------------------------------------------------------------------------------------

PEZZI = {
    "chiesa_barocca": chiesa_barocca, "chiesa_capanna": chiesa_capanna, "chiesa_semplice": chiesa_semplice,
    "chiesa_cappella": chiesa_cappella,
    "chiesa_lesena": lambda P: lesena("lesena", 0, 0.0, 10.0, P["pietra"], 0.8, sporto=0.2),
    "chiesa_finestrone": finestrone,
    "chiesa_porta_lato": lambda P: portale_timpano("porta", 0.8, 3.0, P, spezzato=False),
    "campanile_1": lambda P: campanile(P, 1), "campanile_2": lambda P: campanile(P, 2),
    "fontana_piazza": fontana_piazza, "monumento_caduti": monumento_caduti, "colonna_votiva": colonna_votiva,
    "gradini_1": lambda P: gradini(P, 1), "gradini_2": lambda P: gradini(P, 2),
}


def costruisci(nome):
    P = M()
    PEZZI[nome](P)
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0].get("tex"):
            uv_cubo(o, 2.0)
    return P


def anteprima(nome, elenco, passo, distanza, altezza):
    nuova_scena()
    x = -passo * (len(elenco) - 1) / 2
    for n in elenco:
        prima = set(bpy.context.scene.objects)
        costruisci(n)
        for o in set(bpy.context.scene.objects) - prima:
            o.location.x += x
        x += passo
    render_anteprima(nome, distanza=distanza, altezza_camera=altezza, larga=True)


if __name__ == "__main__":
    for nome in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else PEZZI:
        nuova_scena()
        costruisci(nome)
        tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
        esporta_prop(nome)
        print(f"{nome}: {tri} triangoli")
    anteprima("chiese_paese", ["chiesa_barocca", "chiesa_capanna", "chiesa_semplice", "chiesa_cappella"], 14.0, 72.0, 9.0)
    anteprima("chiese_fianchi", ["chiesa_lesena", "chiesa_finestrone", "chiesa_porta_lato"], 4.0, 22.0, 5.0)
    anteprima("piazze_arredi", ["fontana_piazza", "monumento_caduti", "colonna_votiva", "campanile_1", "campanile_2"], 9.0, 62.0, 11.0)
