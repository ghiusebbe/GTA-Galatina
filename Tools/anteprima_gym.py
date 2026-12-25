"""
La Gym in 3D, prima di averla nel gioco: la costruisce da Resources/Salento/gym.json, lo stesso file che leggerà Unity.

    blender -b --python Tools/anteprima_gym.py -- scena <gym.blend>                       # costruisce e salva la scena (una volta)
    blender -b <gym.blend> --python Tools/anteprima_gym.py -- scatta <cartella> [viste]   # fa le foto: le viste sono in VISTE
    blender -b <gym.blend> --python Tools/anteprima_gym.py -- scatta <cartella> nome=x,y,z:x,y,z[:campo]   # una vista a mano

Viste e misure sono in coordinate del gioco: x est, y alto, z nord. I veicoli sono in Git LFS: per quelli che mancano si usano le forme
leggere che il gioco disegna da lontano (per averli veri: git lfs pull --include="Assets/Salento/Resources/Salento/Veicoli/<id>.fbx").
I personaggi del camerino sono quelli veri, se ci sono (git lfs pull --include="Assets/Salento/Resources/Salento/Personaggi/*.fbx").
Il paesino qui è solo volumi e strade: porte, balconi, lampioni e cartelli li mette il gioco quando lo costruisce. Gli scogli
sono un gradino dritto: quelli veri li fa Riva.cs.
Più viste insieme: si lanciano due o tre Blender sullo stesso .blend, ognuno con le sue.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIS = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento")
sys.path.insert(0, os.path.join(RADICE, "Tools"))
import veicoli_lontani  # noqa: E402

# texture -> metri coperti da una ripetizione; colore pieno -> tinta (come in gioco)
TESSUTI = {"gym_griglia": 4, "gym_si": 4, "gym_no": 4, "tufo": 4, "cordolo": 2, "basolato": 5, "asfalto_nuovo": 10, "asfalto": 10,
           "sterrato": 5, "sabbia": 5, "terra_rossa": 8}
TINTE = {"ferro": (0.36, 0.37, 0.38), "bianco": (0.93, 0.91, 0.86), "legno": (0.62, 0.46, 0.30), "rosso": (0.72, 0.16, 0.12),
         "scuro": (0.13, 0.12, 0.12), "vernice": (0.92, 0.90, 0.84), "viola": (0.52, 0.26, 0.62), "spenta": (0.45, 0.45, 0.43),
         "testo_scuro": (0.15, 0.12, 0.10), "testo_chiaro": (0.96, 0.94, 0.88), "testo_verde": (0.16, 0.45, 0.20),
         "casa_0": (0.90, 0.87, 0.80), "casa_1": (0.86, 0.76, 0.56), "casa_2": (0.84, 0.70, 0.62), "casa_3": (0.80, 0.80, 0.77), "foglie": (0.20, 0.32, 0.14),
         "testo_rosso": (0.70, 0.13, 0.10), "testo_ambra": (0.78, 0.44, 0.05), "fondale": (0.45, 0.52, 0.42), "scoglio": (0.62, 0.55, 0.45)}

# nome: (occhio, mira, campo visivo in verticale). In gioco il campo è 60 gradi
VISTE = {
    "insieme": ((0, 640, -530), (0, 0, 22), 42),
    "atrio": ((0, 2.6, -16.5), (0, 3.2, 17), 60),
    "atrio_alto": ((-42, 26, -34), (0, 0, 4), 50),
    "corpo": ((-30, 36, 190), (-44, 0, 265), 50),
    "corpo_muretti": ((-73.5, 2.5, 269.5), (-54, 1.0, 282), 60),
    "corpo_torri": ((-46, 2.6, 266), (-42, 10.5, 303), 60),
    "corpo_scale": ((-44, 7.5, 272), (-44, 0.2, 252), 60),
    "corpo_fossi": ((-20, 5.2, 219.5), (-44, 0.8, 229), 55),
    "poligono": ((-109, 2.7, 224.2), (-106.6, 1.7, 262), 60),
    "poligono_alto": ((-140, 34, 200), (-100, 0, 282), 45),
    "arena": ((-2, 32, 312), (-46, 0, 358), 50),
    "arena_dentro": ((-17, 2.6, 358.5), (-50, 1.0, 354), 60),
    "guida": ((172, 78, 0), (62, 0, 122), 45),
    "guida_mezzi": ((33, 3.4, 50), (62, 0.2, 38), 48),
    "guida_salti": ((44, 2.6, 60), (47, 1.2, 92), 60),
    "guida_muro": ((137, 2.6, 428), (141, 1.2, 449), 55),
    "menu": ((2, 24, 22), (-52, 0, 48), 45),
    "menu_dentro": ((-14, 2.6, 46), (-42, 1.8, 50), 60),
    "vicoli": ((-6, 40, 206), (56, 0, 243), 48),
    "vicoli_dentro": ((18, 2.0, 243.85), (54, 1.2, 243.85), 60),
    "vicoli_arco": ((62, 2.2, 229.6), (92, 1.0, 228.6), 60),
    "vicoli_portico": ((101.5, 2.4, 224), (106, 1.2, 246), 60),
    "autorimessa": ((8, 44, 120), (-62, 0, 168), 48),
    "autorimessa_corsia": ((-9, 3.0, 170), (-60, 0.6, 171.5), 60),
    "autorimessa_grossi": ((-42, 3.0, 182), (-70, 1.4, 197), 60),
    "autorimessa_piccoli": ((-49, 2.4, 149.5), (-72, 0.4, 142), 60),
    "paesino_alto": ((63, 118, 236), (63, 0, 326), 50),
    "vuota": ((0, 3.2, -30), (-6, 1.5, -80), 60),
    "porto": ((70, 52, 396), (4, -2, 470), 50),
    "porto_spiaggia": ((-44, 2.4, 432), (-30, -0.4, 462), 60),
    "porto_molo": ((-13.4, 2.8, 443), (-6, -0.6, 476), 60),
    "porto_risalita": ((27, 3.0, 443.5), (32, 0.4, 468), 60),
    "porto_tuffo": ((38, 2.2, 440), (58, 6.5, 446), 60),
    "camerino": ((2, 26, 88), (-62, 0, 114), 45),
    "camerino_file": ((-59, 2.3, 111.5), (-84, 1.0, 111.5), 60),
    "camerino_vestiti": ((-34, 2.4, 107), (-36, 1.1, 120), 60),
    "missione": ((4, 26, 52), (-58, 0, 82), 45),
    "missione_muro": ((-22, 2.6, 78), (-34, 1.4, 92), 60),
    "missione_totem": ((-22, 2.4, 82), (-23, 1.6, 68), 60),
}

# chi c'è nelle foto, per capire le misure: posa (azione del modello), fotogramma, posto, angolo
GENTE = (("parado", 0.1, (0, 0, -11), 0), ("correr", 0.3, (-70, 0.06, 278.2), 0), ("parado", 0.1, (-39.6, 0.06, 276.2), 0), ("parado", 0.1, (-20.8, 26.12, 301.2), 180),
         ("andar", 0.3, (-70, 0.06, 256.8), 180), ("parado", 0.1, (-34, 0.06, 245.4), 180), ("parado", 0.1, (-59.6, 0.06, 294.4), 0),
         ("pular", 0.45, (-31.5, 2.5, 227), 270), ("apontar", 0.5, (-107.6, 0.06, 228.2), 0), ("parado", 0.1, (-18, 0.06, 356), 270),
         ("parado", 0.1, (47, 0.06, 46), 180), ("parado", 0.1, (-18, 0.06, 48.5), 270), ("parado", 0.1, (0, 0.06, -44), 180),
         ("andar", 0.3, (22, 0.06, 243.85), 90), ("parado", 0.1, (68, 0.06, 229), 270), ("andar", 0.3, (103, 0.06, 238), 0), ("parado", 0.1, (-13, 0.06, 170), 270),
         ("parado", 0.1, (-56, 0.06, 146.5), 180),
         ("andar", 0.3, (-35, -0.45, 451.5), 0), ("parado", 0.1, (-13, 0.06, 461), 90), ("parado", 0.1, (27, -0.1, 467), 180), ("parado", 0.1, (57, 11.4, 449), 0),
         ("parado", 0.1, (-20, 0.06, 74), 180), ("parado", 0.1, (-31, 0.06, 88), 0))


def bl(p):
    """dal gioco (y in alto) a Blender (z in alto)"""
    return Vector((p[0], p[2], p[1]))


def lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def materiale(nome, colore=(1, 1, 1), tex=None, ritaglio=False):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.1
    b.inputs["Base Color"].default_value = (*lin(colore), 1)
    if tex:
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(tex, check_existing=True)
        m.node_tree.links.new(n.outputs["Color"], b.inputs["Base Color"])
        if ritaglio:
            s = m.node_tree.nodes.new("ShaderNodeMath")
            s.operation, s.inputs[1].default_value = "GREATER_THAN", 0.4
            m.node_tree.links.new(n.outputs["Alpha"], s.inputs[0])
            m.node_tree.links.new(s.outputs[0], b.inputs["Alpha"])
    return m


def del_gioco(nome):
    if nome in TINTE:
        return materiale(nome, TINTE[nome])
    if nome not in TESSUTI:
        sys.exit(f"materiale «{nome}» sconosciuto: aggiungilo a TESSUTI o a TINTE")
    return materiale(nome, tex=os.path.join(RIS, "Textures", nome + ".png"))


class Mucchio:
    """Le facce di un materiale, tutte in una mesh sola."""

    def __init__(self):
        self.v, self.f, self.uv = [], [], []

    def faccia(self, punti, uv):
        o = len(self.v)
        self.v += punti
        self.f.append(list(range(o, o + len(punti))))
        self.uv += uv

    def posa(self, nome, mat):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [k for c in self.uv for k in c])
        me.materials.append(mat)
        me.update()
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def costruisci_pezzi(pezzi):
    mucchi = {}
    for e in pezzi:
        m = mucchi.setdefault(e["m"], Mucchio())
        metri = TESSUTI.get(e["m"], 1)
        r = Matrix.Rotation(-math.radians(e.get("r", 0)), 3, "Z")
        c = bl(e["p"])

        def P(x, y, z):                      # x a destra, y in avanti (l'angolo r), z in alto
            return c + r @ Vector((x, y, z))

        def a_terra(punti):                  # i piani seguono il mondo: i quadretti di due pezzi vicini combaciano
            return [(p.x / metri, p.y / metri) for p in punti]

        def lato(a, b, ha, hb):              # parete da a a b (viste da fuori, da sinistra a destra), alta ha e hb
            l = math.hypot(b[0] - a[0], b[1] - a[1]) / metri
            m.faccia([P(*a, 0), P(*b, 0), P(*b, hb), P(*a, ha)], [(0, 0), (l, 0), (l, hb / metri), (0, ha / metri)])
        if e["f"] == "cilindro":
            r0, h, r1 = e["d"]
            n = 16
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                q = [P(r0 * math.cos(a), r0 * math.sin(a), 0), P(r0 * math.cos(b), r0 * math.sin(b), 0),
                     P(r1 * math.cos(b), r1 * math.sin(b), h), P(r1 * math.cos(a), r1 * math.sin(a), h)]
                m.faccia(q, [(a * r0 / metri, 0), (b * r0 / metri, 0), (b * r0 / metri, h / metri), (a * r0 / metri, h / metri)])
            giro = [P(r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), h) for i in range(n)]
            m.faccia(giro, a_terra(giro))
            continue
        lx, h, lz = e["d"]
        x, y = lx / 2, lz / 2
        if e["f"] == "scatola":
            for a, b in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
                lato(a, b, h, h)
            q = [P(-x, -y, h), P(x, -y, h), P(x, y, h), P(-x, y, h)]
            m.faccia(q, a_terra(q))
            q = [P(-x, y, 0), P(x, y, 0), P(x, -y, 0), P(-x, -y, 0)]
            m.faccia(q, a_terra(q))
        elif e["f"] == "rampa":
            lato((x, y), (-x, y), h, h)                            # il dietro, alto
            for s in (-1, 1):                                      # i fianchi a triangolo
                q = [(s * x, -y, 0), (s * x, y, 0), (s * x, y, h)]
                uv = [(0, 0), (lz / metri, 0), (lz / metri, h / metri)]
                if s < 0:
                    q, uv = q[::-1], uv[::-1]
                m.faccia([P(*k) for k in q], uv)
            lung = math.hypot(lz, h) / metri
            m.faccia([P(-x, -y, 0), P(x, -y, 0), P(x, y, h), P(-x, y, h)], [(0, 0), (lx / metri, 0), (lx / metri, lung), (0, lung)])
        else:
            sys.exit(f"forma «{e['f']}» sconosciuta")
    for nome, m in mucchi.items():
        m.posa("gym_" + nome, del_gioco(nome))


def costruisci_strade(strade):
    for k, s in enumerate(strade):
        m, metri = Mucchio(), TESSUTI[s["tipo"]]
        p = [Vector((s["punti"][i], s["punti"][i + 1])) for i in range(0, len(s["punti"]), 2)]
        chiusa, mezzo, alto = (p[0] - p[-1]).length < 0.01, s["larghezza"] / 2, s.get("alto", 0.02) + k * 0.003
        bordi = []
        for i, q in enumerate(p):
            prima = p[i - 1] if i else (p[-2] if chiusa else None)
            dopo = p[i + 1] if i + 1 < len(p) else (p[1] if chiusa else None)
            d = ((q - prima).normalized() if prima is not None else Vector((0, 0))) + ((dopo - q).normalized() if dopo is not None else Vector((0, 0)))
            d.normalize()
            n = Vector((-d.y, d.x)) * mezzo
            bordi.append((q + n, q - n))
        for (a, b), (c, d) in zip(bordi, bordi[1:]):
            q = [Vector((*v, alto)) for v in (b, d, c, a)]
            m.faccia(q, [(v.x / metri, v.y / metri) for v in q])
        m.posa("strada_" + s["id"], del_gioco(s["tipo"]))


def costruisci_scritte(scritte):
    font = bpy.data.fonts.load(os.path.join(RIS, "Hud", "SalentoTufo.ttf"))
    for e in scritte:
        scritta(font, e["t"], bl(e["p"]), e["r"], e["h"], "testo_" + e["c"], e.get("terra", False))


def scritta(font, testo, p, r, h, mat, terra=False):
    c = bpy.data.curves.new("scritta", "FONT")
    c.font, c.body, c.align_x, c.align_y, c.resolution_u = font, testo, "CENTER", "CENTER", 3
    c.size = h / 0.72                         # h è l'altezza delle maiuscole
    c.materials.append(del_gioco(mat))
    o = bpy.data.objects.new("scritta", c)
    o.location = p
    o.rotation_euler = (0 if terra else math.pi / 2, 0, math.pi - math.radians(r))
    bpy.context.scene.collection.objects.link(o)
    return o


def costruisci_arredi(arredi):
    fatti = {}

    def forma(nome):
        with open(os.path.join(RIS, "Props", nome + ".json"), encoding="utf-8") as f:
            d = json.load(f)
        v, t, uv, chi = [], [], [], []
        for p in d["parts"]:
            o = len(v)
            v += [(p["v"][i], p["v"][i + 2], p["v"][i + 1]) for i in range(0, len(p["v"]), 3)]
            u = p.get("uv") or [k * 0.5 for i in range(0, len(p["v"]), 3) for k in (p["v"][i] + p["v"][i + 2], p["v"][i + 1])]
            uv += [(u[i], u[i + 1]) for i in range(0, len(u), 2)]
            t += [(p["t"][i] + o, p["t"][i + 2] + o, p["t"][i + 1] + o) for i in range(0, len(p["t"]), 3)]
            chi += [p["m"]] * (len(p["t"]) // 3)
        me = bpy.data.meshes.new("arredo_" + nome)
        me.from_pydata(v, [], t)
        strato = me.uv_layers.new(name="UVMap").data
        for l in me.loops:
            strato[l.index].uv = uv[l.vertex_index]
        for m in d["materials"]:
            file = os.path.join(RIS, "Textures", *m["tex"].split("/")) + ".png" if m.get("tex") else ""
            me.materials.append(materiale("arredo_" + m["name"], m["color"][:3], file if os.path.isfile(file) else None, m.get("cutout", False)))
        me.polygons.foreach_set("material_index", chi)
        return me
    for a in arredi:
        if a["n"] not in fatti:
            fatti[a["n"]] = forma(a["n"])
        o = bpy.data.objects.new("arredo_" + a["n"], fatti[a["n"]])
        o.location, o.rotation_euler = bl(a["p"]), (0, 0, -math.radians(a["r"]))
        bpy.context.scene.collection.objects.link(o)


def mezzo_leggero(model, colore, fatti={}):
    """La mesh che il gioco disegna oltre i 40 m: colori sui vertici, la vernice (alfa 255) si tinge."""
    k = (model, colore)
    if k not in fatti:
        q = veicoli_lontani.leggi(os.path.join(RIS, "VeicoliLontani", f"{model}.bytes"))
        giu = min(p[1] for p in q["pos"])
        me = fatti[k] = bpy.data.meshes.new(f"leggero_{model}")
        me.from_pydata([(x, z, y - giu) for x, y, z in q["pos"]], [], [(a, c, b) for a, b, c in q["tri"] + [t for _, tt in q["livree"] for t in tt]])
        tinte = me.color_attributes.new("colore", "FLOAT_COLOR", "POINT")
        for i, (r, g, b, a) in enumerate(q["col"]):
            tinte.data[i].color = (*lin([v / 255 * (colore[j] if a == 255 else 1) for j, v in enumerate((r, g, b))]), 1)
        nuovo = "leggero" not in bpy.data.materials
        m = materiale("leggero")
        if nuovo:
            n = m.node_tree.nodes.new("ShaderNodeVertexColor")
            n.layer_name = "colore"
            m.node_tree.links.new(n.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
        me.materials.append(m)
    return fatti[k]


def costruisci_mezzi(mezzi):
    vernici = [(0.70, 0.12, 0.10), (0.36, 0.55, 0.42), (0.35, 0.55, 0.75), (0.85, 0.75, 0.45), (0.16, 0.25, 0.50), (0.88, 0.88, 0.86), (0.25, 0.42, 0.62)]
    for i, e in enumerate(mezzi):
        file = os.path.join(RIS, "Veicoli", f"{e['model']}.fbx")
        if os.path.getsize(file) < 1000:
            o = bpy.data.objects.new(f"mezzo_{e['model']}", mezzo_leggero(e["model"], vernici[i % len(vernici)]))
            o.location, o.rotation_euler = bl(e["p"]) + Vector((0, 0, 0.06)), (0, 0, -math.radians(e["r"]))
            bpy.context.scene.collection.objects.link(o)
            continue
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=file)
        nuovi = [o for o in bpy.data.objects if o not in prima]
        ob = {o.name.split(".")[0]: o for o in nuovi}
        ruote = [ob[k].matrix_world.translation.copy() for k in ("Ruota0", "Ruota1", "Ruota2", "Ruota3") if k in ob]
        meta = len(ruote) // 2                # davanti le prime, dietro le ultime (le moto ne hanno due)
        av = sum(ruote[:meta], Vector()) / meta - sum(ruote[meta:], Vector()) / (len(ruote) - meta)
        av.z = 0
        av.normalize()
        centro = sum(ruote, Vector()) / len(ruote)
        pezzi = [o for o in nuovi if o.type == "MESH" and not o.name.startswith("Mod_Opt_")]
        for o in nuovi:
            if o.name.startswith("Mod_Opt_"):
                o.hide_render = True
            for s in getattr(o.data, "materials", None) or []:
                if s and s.name.startswith("vernice"):
                    b = next((n for n in s.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                    if b and not b.inputs["Base Color"].links:
                        b.inputs["Base Color"].default_value = (*lin(vernici[i % len(vernici)]), 1)
        terra = min((o.matrix_world @ Vector(c)).z for o in pezzi for c in o.bound_box)
        assi = Matrix((av.cross(Vector((0, 0, 1))), av, Vector((0, 0, 1)))).to_4x4() @ Matrix.Translation(Vector((-centro.x, -centro.y, -terra)))
        posto = Matrix.Translation(bl(e["p"]) + Vector((0, 0, 0.06))) @ Matrix.Rotation(-math.radians(e["r"]), 4, "Z")
        for o in [o for o in nuovi if o.parent is None]:
            o.matrix_world = posto @ assi @ o.matrix_world


def costruisci_paesino(d, riquadro):
    """Vie, case, piazza e muri di gym_paesino.json, a volumi."""
    x0, z0, x1, z1 = riquadro
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    pezzi = [{"f": "scatola", "m": "cordolo", "p": [cx, 0, cz], "d": [x1 - x0, 0.03, z1 - z0]}]
    for i, b in enumerate(d["buildings"]):
        xs, ys = b["points"][::2], b["points"][1::2]
        q = [cx + (min(xs) + max(xs)) / 2, 0, cz + (min(ys) + max(ys)) / 2]
        lati = max(xs) - min(xs), max(ys) - min(ys)
        pezzi.append({"f": "scatola", "m": f"casa_{i * 7 % 4}", "p": q, "d": [lati[0], b["height"], lati[1]]})
        pezzi.append({"f": "scatola", "m": "cordolo", "p": [q[0], b["height"], q[2]], "d": [lati[0] + 0.3, 0.3, lati[1] + 0.3]})
    for a in d["areas"]:
        xs, ys = a["points"][::2], a["points"][1::2]
        pezzi.append({"f": "scatola", "m": "basolato" if a["kind"] == "piazza" else "asfalto_nuovo", "p": [cx + (min(xs) + max(xs)) / 2, 0.03, cz + (min(ys) + max(ys)) / 2],
                      "d": [max(xs) - min(xs), 0.05, max(ys) - min(ys)]})
    for m in d["muri"]:
        xa, ya, xb, yb = m["points"]
        pezzi.append({"f": "scatola", "m": "tufo", "p": [cx + (xa + xb) / 2, 0, cz + (ya + yb) / 2], "d": [abs(xb - xa) + 0.3, m["height"], abs(yb - ya) + 0.3]})
    for o in d["oggetti"]:
        pezzi += [{"f": "cilindro", "m": "legno", "p": [cx + o["x"], 0, cz + o["y"]], "d": [0.18, 2.6, 0.14]},
                  {"f": "cilindro", "m": "foglie", "p": [cx + o["x"], 2.2, cz + o["y"]], "d": [1.8, 2.8, 1.1]}]
    costruisci_pezzi(pezzi)
    vie = [(w, [k + (cz if i % 2 else cx) for i, k in enumerate(w["points"])]) for w in d["ways"]]
    costruisci_strade([{"id": "marciapiedi", "tipo": "cordolo", "larghezza": w["width"] + 2 * w["marciapiede"], "punti": p, "alto": 0.1} for w, p in vie if w["marciapiede"]])
    costruisci_strade([{"id": "via", "tipo": "basolato" if w["kind"] == "pedestrian" else "asfalto_nuovo", "larghezza": w["width"], "punti": p, "alto": 0.12} for w, p in vie])


def costruisci_gente():
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RIS, "Persone", "giocatore.glb"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    arm = next(o for o in nuovi if o.type == "ARMATURE")
    corpo = next(o for o in nuovi if o.type == "MESH" and o.parent == arm)
    fatti, scala = {}, None
    for posa, quando, dove, angolo in GENTE:
        if posa not in fatti:
            azione = bpy.data.actions[posa]
            arm.animation_data_create()
            for t in arm.animation_data.nla_tracks:
                t.mute = True
            arm.animation_data.action = azione
            if getattr(azione, "slots", None):
                arm.animation_data.action_slot = azione.slots[0]
            a, b = azione.frame_range
            bpy.context.scene.frame_set(int(a + (b - a) * quando))
            dg = bpy.context.evaluated_depsgraph_get()
            ev = corpo.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
            me.transform(ev.matrix_world)
            z = [v.co.z for v in me.vertices]
            if posa == "parado" or scala is None:
                scala = 1.75 / (max(z) - min(z)) if posa == "parado" else scala
            me.transform(Matrix.Scale(scala, 4) @ Matrix.Translation((0, 0, -min(z))))
            fatti[posa] = me
        o = bpy.data.objects.new("persona_" + posa, fatti[posa])
        o.location, o.rotation_euler = bl(dove), (0, 0, math.pi - math.radians(angolo))     # il modello guarda verso -y
        bpy.context.scene.collection.objects.link(o)
    for o in nuovi:
        o.hide_render = True


def costruisci_costa(coste):
    """La terra finisce sulla costa; più in là acqua trasparente e il fondale, alle quote del gioco."""
    terra, scogli, l, p = Mucchio(), Mucchio(), 1500, []
    for c in coste:
        q = list(zip(c["punti"][::2], c["punti"][1::2]))
        p += q
        if c["tipo"] == "banchina":                     # il cordolo di Riva.Muro
            (xa, za), (xb, _) = q
            costruisci_pezzi([{"f": "scatola", "m": "cordolo", "p": [(xa + xb) / 2, 0, za - 0.25], "d": [abs(xa - xb), 0.07, 0.5]}])
        if c["tipo"] != "spiaggia":                     # la spiaggia è una rampa della stanza
            for (xa, za), (xb, zb) in zip(q, q[1:]):
                scogli.faccia([Vector((xa, za, -3)), Vector((xb, zb, -3)), Vector((xb, zb, 0.06)), Vector((xa, za, 0.06))], [(0, 0)] * 4)
    for (xa, za), (xb, zb) in zip(p, p[1:]):
        if xa > xb:
            q = [Vector((xb, -l, 0)), Vector((xa, -l, 0)), Vector((xa, za, 0)), Vector((xb, zb, 0))]
            terra.faccia(q, [(v.x / 8, v.y / 8) for v in q])
    terra.posa("terra", del_gioco("terra_rossa"))
    scogli.posa("scogli", del_gioco("scoglio"))
    for nome, quota, giu, m in (("fondale", -3, 300, del_gioco("fondale")), ("acqua", -0.6, 440, materiale("acqua", (0.13, 0.42, 0.52)))):
        d = Mucchio()
        d.faccia([Vector((-2500, giu, quota)), Vector((2500, giu, quota)), Vector((2500, 4000, quota)), Vector((-2500, 4000, quota))], [(0, 0)] * 4)
        d.posa(nome, m)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Alpha"].default_value, b["Roughness"].default_value, b["Specular IOR Level"].default_value = 0.72, 0.25, 0.5
    m.surface_render_method = "BLENDED"


def costruisci_persone(persone):
    """I personaggi veri, uno per file, con le braccia giù (le animazioni le ha solo il gioco)."""
    with open(os.path.join(RIS, "personaggi.json"), encoding="utf-8") as f:
        catalogo = json.load(f)
    risorsa = {p["model"]: p["risorsa"] for p in catalogo["personaggi"]}
    vestiti = {o["id"]: o["risorsa"] for o in catalogo["outfitsGiocatore"]}
    fatti = {}
    for p in persone:
        nome = (vestiti[p["v"]] if p.get("v") else risorsa[p["model"]]).split("/")[-1]
        file = os.path.join(RIS, "Personaggi", nome + ".fbx")
        if not os.path.isfile(file) or os.path.getsize(file) < 1000:
            print("manca il personaggio", nome)
            continue
        if nome not in fatti:
            prima = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=file)
            nuovi = [o for o in bpy.data.objects if o not in prima]
            arm = next(o for o in nuovi if o.type == "ARMATURE")
            arm.animation_data_clear()
            for b in arm.pose.bones:
                b.matrix_basis = Matrix()
            bpy.context.view_layer.update()
            for lato, segno in (("L", -1), ("R", 1)):
                b = arm.pose.bones["DEF-upper_arm." + lato]
                c = b.head.copy()
                giu = math.atan2(b.head.z - b.tail.z, abs(b.tail.x - b.head.x))
                b.matrix = Matrix.Translation(c) @ Matrix.Rotation(segno * (math.radians(76) - giu), 4, "Y") @ Matrix.Translation(-c) @ b.matrix
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            fatti[nome] = []
            for o in nuovi:
                for s in getattr(o.data, "materials", None) or []:      # basta il colore: rilievi e riflessi qui sono solo megabyte da caricare
                    for l in list(s.node_tree.links) if s else []:
                        if l.to_socket.name not in ("Base Color", "Alpha", "Surface"):
                            s.node_tree.links.remove(l)
                if o.type == "MESH" and "LOD1" not in o.name:
                    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
                    me.transform(o.matrix_world)
                    fatti[nome].append(me)
            for o in nuovi:
                bpy.data.objects.remove(o)
        for me in fatti[nome]:
            o = bpy.data.objects.new("persona_" + nome, me)
            o.location, o.rotation_euler = bl(p["p"]), (0, 0, -math.radians(p["r"]))       # questi guardano verso +y
            bpy.context.scene.collection.objects.link(o)


def scena(file):
    with open(os.path.join(RIS, "gym.json"), encoding="utf-8") as f:
        g = json.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 8           # con 16 una foto dura il doppio e si vede uguale
    sc.eevee.shadow_resolution_scale = 0.5
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("cielo")
    sc.world.use_nodes = True
    fondo = sc.world.node_tree.nodes["Background"]
    fondo.inputs[0].default_value, fondo.inputs[1].default_value = (0.50, 0.68, 0.90, 1), 0.75
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.energy, sole.data.color, sole.rotation_euler = 3.2, (1.0, 0.95, 0.86), (math.radians(50), 0, math.radians(-35))
    sc.collection.objects.link(sole)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.sensor_fit, cam.data.clip_end = "VERTICAL", 4000
    sc.collection.objects.link(cam)
    sc.camera = cam
    costruisci_costa(g["coste"])
    costruisci_pezzi(g["pezzi"])
    costruisci_strade(g["strade"])
    with open(os.path.join(RIS, "gym_paesino.json"), encoding="utf-8") as f:
        costruisci_paesino(json.load(f), next(s["riquadro"] for s in g["stanze"] if s["id"] == "paesino"))
    costruisci_scritte(g["scritte"])
    costruisci_arredi(g["arredi"] + [{"n": f"barca_{b['kind']}_1", "p": b["p"], "r": b["r"]} for b in g["barche"]])
    costruisci_gente()                        # prima dei mezzi: l'importazione degli FBX cambia i fotogrammi al secondo
    costruisci_mezzi(g["mezzi"])
    costruisci_persone(g["persone"])
    sc["gym"] = json.dumps(g["stanze"], ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(file))
    print(f"SCENA {len(g['pezzi'])} pezzi, {len(g['scritte'])} scritte, {len(g['mezzi'])} mezzi, {len(bpy.data.objects)} oggetti")


def etichette(cam):
    """Per la vista d'insieme: il nome di ogni stanza, girato verso la camera."""
    fatti = []
    font = next(f for f in bpy.data.fonts if "Tufo" in f.filepath)
    for s in json.loads(bpy.context.scene["gym"]):
        x0, z0, x1, z1 = s["riquadro"]
        nome = f"{s['numero']} {s['nome']}" if s["numero"] else "Atrio"
        h = min(12, max(8.5, 1.15 * (x1 - x0) / (0.62 * len(nome))))       # non più larga della stanza: accanto ce n'è un'altra
        z = (z0 + z1) / 2 if x1 - x0 < 40 else z0 + min(10, (z1 - z0) / 2)          # sul bordo davanti: dentro si deve vedere
        if s["id"] == "porto":
            z = 548                                     # al largo: molo e barche stanno fuori dal riquadro
        o = scritta(font, nome, Vector(((x0 + x1) / 2, z, 20 if s["id"] == "paesino" else 8)), 0, h, "testo_chiaro")
        o.rotation_euler = cam.rotation_euler
        fatti.append(o)
        bpy.context.view_layer.update()
        q = Mucchio()
        a, b = o.dimensions.x / 2 + 4, h * 0.85
        q.faccia([Vector((-a, -b, -2)), Vector((a, -b, -2)), Vector((a, b, -2)), Vector((-a, b, -2))], [(0, 0)] * 4)
        t = q.posa("targa", del_gioco("scuro"))
        t.matrix_world = o.matrix_world
        fatti.append(t)
    for o in fatti:
        o.visible_shadow = False
    return fatti


def scatta(cartella, chieste):
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    os.makedirs(cartella, exist_ok=True)
    for nome in chieste or list(VISTE):
        if "=" in nome:
            nome, dove = nome.split("=")
            k = dove.split(":")
            vista = ([float(q) for q in k[0].split(",")], [float(q) for q in k[1].split(",")], float(k[2]) if len(k) > 2 else 60)
        elif nome in VISTE:
            vista = VISTE[nome]
        else:
            sys.exit(f"vista «{nome}» sconosciuta; ci sono: {' '.join(VISTE)}")
        sc.render.resolution_x, sc.render.resolution_y = (1080, 1620) if nome == "insieme" else (1280, 720)     # l'insieme in piedi, per il telefono
        occhio, mira = bl(vista[0]), bl(vista[1])
        cam.location, cam.data.angle = occhio, math.radians(vista[2])
        cam.data.clip_start = max(0.1, occhio.z / 10)            # dall'alto: se no i piani sottili (strade, pavimenti) sfarfallano
        cam.rotation_euler = (mira - occhio).to_track_quat("-Z", "Y").to_euler()
        nomi = etichette(cam) if nome == "insieme" else []
        sc.render.filepath = os.path.abspath(os.path.join(cartella, nome + ".png"))
        bpy.ops.render.render(write_still=True)
        for o in nomi:
            bpy.data.objects.remove(o)
        print("FOTO", sc.render.filepath)


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(arg) >= 2 and arg[0] == "scena":
        scena(arg[1])
    elif len(arg) >= 2 and arg[0] == "scatta":
        scatta(arg[1], arg[2:])
    else:
        sys.exit(__doc__)


main()
