"""Il terminale delle scommesse SalentoBet (Missions/SalaBet.Terminale.cs): la macchina attorno allo schermo, fatta in 3D.

    blender -b --python-exit-code 1 --python Tools/terminale_salentobet.py -- <cartella>      il disegno grande (macchina.png)
    python3 Tools/terminale_salentobet.py <cartella>/macchina.png                             lo taglia e lo mette nel gioco
    blender -b --python-exit-code 1 --python Tools/terminale_salentobet.py -- <cartella> --campo     il campo di sera (campo.png)
    python3 Tools/terminale_salentobet.py <cartella>/campo.png                                lo sfoca e lo mette nel gioco

Misure in "u", le stesse del gioco (lo schermo è alto 720 u); l'immagine ha 2 pixel per u. La macchina disegnata è larga 1100 u e
alta 420: il gioco la allarga e la alza ripetendo le strisce lisce (vedi SEZIONI), quindi lì non deve esserci niente.
Escono in Resources/Salento/Hud: bet_telaio.png (bordo di sopra e di lato), bet_console.png (il ripiano con lettore di biglietti,
banconote e stampante), bet_carta.png, bet_logo_nero.png, bet_icone.png e bet_campo.png (il fondo della diretta prima del fischio). Le scritte serigrafate e i simboli (Phosphor, MIT, in Tools/sorgenti/salentobet) si aggiungono dopo, in 2D.
"""
import os
import re
import subprocess
import sys
import tempfile

LARGA, ALTA, PX = 1100, 420, 2
SCHERMO = (20, 20, 1080, 330)            # x0, y0, x1, y1 dall'alto: il vetro
ANGOLO = 60                              # gli angoli del telaio
SEZIONI = [(0, 212), (212, 282), (282, 682), (682, 770), (770, 1100)]     # il ripiano: fissa, si allunga, fissa, si allunga, fissa
LISCIO = 8                               # quanto resta di una striscia che si allunga


def costruisci(cartella):
    import math
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    K = 0.1                              # 1 u = 0,1 unità di Blender

    def materiale(nome, colore, ruvido, metallo=0.0, luce=0.0, grana=0.0, vetro=0.0):
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*colore, 1)
        b.inputs["Roughness"].default_value = ruvido
        b.inputs["Metallic"].default_value = metallo
        b.inputs["Coat Weight"].default_value = vetro
        b.inputs["Coat Roughness"].default_value = 0.08
        if luce:
            b.inputs["Emission Color"].default_value = (*colore, 1)
            b.inputs["Emission Strength"].default_value = luce
        if grana:                        # vernice a polvere: puntini fini
            t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 9.0; t.inputs["Detail"].default_value = 2
            c = n.new("ShaderNodeTexCoord"); l.new(c.outputs["Object"], t.inputs["Vector"])
            r = n.new("ShaderNodeBump"); r.inputs["Strength"].default_value = grana; r.inputs["Distance"].default_value = 0.05
            l.new(t.outputs["Fac"], r.inputs["Height"]); l.new(r.outputs["Normal"], b.inputs["Normal"])
        return m

    scocca = materiale("scocca", (0.030, 0.032, 0.038), 0.42, 0.35, grana=0.10)
    ripiano = materiale("ripiano", (0.058, 0.061, 0.070), 0.38, 0.45, grana=0.08)
    nero = materiale("nero", (0.010, 0.010, 0.012), 0.35, vetro=0.4)
    buio = materiale("buio", (0.002, 0.002, 0.002), 0.9)
    gomma = materiale("gomma", (0.012, 0.012, 0.013), 0.7)
    acciaio = materiale("acciaio", (0.78, 0.79, 0.82), 0.36, 1.0)
    acciaio_scuro = materiale("acciaio_scuro", (0.20, 0.205, 0.22), 0.34, 1.0)
    rosso = materiale("led_rosso", (1.0, 0.012, 0.018), 0.4, luce=1.5)
    laser = materiale("laser", (1.0, 0.03, 0.02), 0.4, luce=7.0)
    verde = materiale("led_verde", (0.05, 1.0, 0.16), 0.4, luce=4.5)
    vetro_rosso = materiale("vetro_rosso", (0.075, 0.003, 0.004), 0.06, vetro=1.0)

    def punti(x0, y0, x1, y1, r, n=10):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        p = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return p

    def lastra(contorni, z0, z1, mat, smusso=1.0):
        """Una lastra dai contorni dati (dall'alto, in u): il primo è il bordo, gli altri sono buchi."""
        c = bpy.data.curves.new("lastra", "CURVE")
        c.dimensions, c.fill_mode = "2D", "BOTH"
        c.bevel_depth, c.bevel_resolution = smusso * K, 3
        c.offset = -smusso * K
        c.extrude = max(0.001, (z1 - z0) / 2 * K - smusso * K)
        for q in contorni:
            s = c.splines.new("POLY")
            s.points.add(len(q) - 1)
            for v, (x, y) in zip(s.points, q):
                v.co = (x * K, -y * K, 0, 1)
            s.use_cyclic_u = True
        o = bpy.data.objects.new("lastra", c)
        o.location.z = (z0 + z1) / 2 * K
        c.materials.append(mat)
        sc.collection.objects.link(o)
        return o

    def riq(x0, y0, x1, y1, r):
        return punti(x0, y0, x1, y1, r)

    def filo(q, z, grosso, mat, chiuso=True):
        c = bpy.data.curves.new("filo", "CURVE")
        c.dimensions = "3D"
        c.bevel_depth, c.bevel_resolution = grosso * K, 4
        s = c.splines.new("POLY")
        s.points.add(len(q) - 1)
        for v, (x, y) in zip(s.points, q):
            v.co = (x * K, -y * K, z * K, 1)
        s.use_cyclic_u = chiuso
        c.materials.append(mat)
        o = bpy.data.objects.new("filo", c)
        sc.collection.objects.link(o)

    def tondo(x, y, r):
        return [(x + r * math.cos(a * math.tau / 28), y + r * math.sin(a * math.tau / 28)) for a in range(28)]

    def vite(x, y):
        lastra([tondo(x, y, 5.2)], 10, 12.5, acciaio_scuro, 0.9)
        lastra([[(x + 2.5 * math.cos(math.radians(a)), y + 2.5 * math.sin(math.radians(a))) for a in range(15, 375, 60)]], 12.3, 12.9, buio, 0.05)

    x0, y0, x1, y1 = SCHERMO
    # la scocca col buco dello schermo, il profilo di alluminio, il filo di led rosso della sala
    lastra([riq(2, 2, LARGA - 2, ALTA - 2, 27), riq(x0 - 5, y0 - 5, x1 + 5, y1 + 5, 11)], -12, 8, scocca, 3.0)
    filo(riq(3.6, 3.6, LARGA - 3.6, ALTA - 3.6, 26), 4.5, 3.4, acciaio)
    filo(riq(9.6, 9.6, LARGA - 9.6, ALTA - 9.6, 21), 7.9, 1.0, rosso)
    # la guarnizione, a scendere verso il vetro
    lastra([riq(x0 - 6, y0 - 6, x1 + 6, y1 + 6, 12), riq(x0, y0, x1, y1, 7)], -10, 4.5, gomma, 2.0)

    # il ripiano
    ry0, ry1 = y1 + 11, ALTA - 13
    lastra([riq(17, ry0, LARGA - 17, ry1, 13)], 2, 12, ripiano, 2.2)
    cy = (ry0 + ry1) / 2

    # a sinistra: lettore di biglietti, vetro scuro col raggio rosso
    lastra([riq(32, cy - 24, 150, cy + 24, 9), riq(40, cy - 16, 142, cy + 16, 5)], 8, 18, nero, 2.0)
    lastra([riq(38, cy - 18, 144, cy + 18, 5)], 11, 13.2, vetro_rosso, 0.3)
    filo([(47, cy + 1), (135, cy + 1)], 13.6, 0.75, laser, False)

    # in mezzo: la bocca delle banconote, con le frecce verdi che invitano, e la griglia della cassa acustica
    bx = 390
    lastra([riq(bx - 100, cy - 27, bx + 100, cy + 27, 14)], 8, 17, nero, 3.0)
    lastra([riq(bx - 78, cy - 15, bx + 78, cy + 15, 12), riq(bx - 66, cy - 4.5, bx + 66, cy + 4.5, 4)], 14, 25, nero, 4.0)
    lastra([riq(bx - 70, cy - 7, bx + 70, cy + 7, 4)], 10, 15.5, buio, 0.2)
    for lato in (-1, 1):
        for i in range(2):
            px = bx + lato * (92 - i * 6.5)
            filo([(px + lato * 2.2, cy - 6), (px - lato * 2.2, cy), (px + lato * 2.2, cy + 6)], 17.6, 0.95, verde, False)
    for i in range(9):
        for j in range(4):
            lastra([tondo(632 + i * 7.4 + (j % 2) * 3.7 - 26, cy - 11 + j * 7.4, 1.9)], 11.4, 12.25, buio, 0.05)

    # a destra: la stampante, piastra di acciaio con la fessura e la lama che strappa la carta
    sx0, sx1 = 784, 1064
    lastra([riq(sx0 - 5, cy - 27, sx1 + 5, cy + 6, 8)], 9, 15, nero, 1.6)
    lastra([riq(sx0, cy - 22.5, sx1, cy + 1.5, 5), riq(sx0 + 10, cy - 15, sx1 - 10, cy - 7, 3)], 11, 19, acciaio, 1.6)
    lastra([riq(sx0 + 6, cy - 18, sx1 - 6, cy - 4, 3)], 6, 12.5, buio, 0.2)
    denti = []
    n = 52
    for i in range(n):
        a, b = sx0 + 11 + (sx1 - sx0 - 22) * i / n, sx0 + 11 + (sx1 - sx0 - 22) * (i + 0.5) / n
        denti += [(a, cy - 7.4), (b, cy - 10.2)]
    denti += [(sx1 - 11, cy - 7.4), (sx1 - 11, cy - 5), (sx0 + 11, cy - 5)]
    lastra([denti], 15, 17.4, acciaio, 0.15)

    for vx in (24.5, LARGA - 24.5):
        vite(vx, ry0 + 8); vite(vx, ry1 - 8)

    # luci: tutto uniforme da sinistra a destra, così le strisce lisce si possono allungare
    def sole(rx, ry, forza, morbido, colore=(1, 1, 1)):
        d = bpy.data.lights.new("sole", "SUN")
        d.energy, d.angle, d.color = forza, math.radians(morbido), colore
        o = bpy.data.objects.new("sole", d)
        o.rotation_euler = (math.radians(rx), math.radians(ry), 0)
        sc.collection.objects.link(o)
    sole(-52, 0, 3.6, 12, (1.0, 0.98, 0.95))
    sole(-20, 25, 0.9, 40, (0.86, 0.92, 1.0))
    w = bpy.data.worlds.new("sala")
    sc.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    g, s, m = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(g.outputs["Generated"], s.inputs[0]); l.new(s.outputs["Y"], m.inputs[0])
    r = m.color_ramp
    r.elements[0].position, r.elements[0].color = 0.0, (0.05, 0.05, 0.06, 1)
    r.elements[1].position, r.elements[1].color = 1.0, (1.0, 0.98, 0.95, 1)
    e = r.elements.new(0.42); e.color = (0.16, 0.165, 0.18, 1)
    e = r.elements.new(0.62); e.color = (0.85, 0.86, 0.90, 1)
    l.new(m.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = 0.75

    cam = bpy.data.cameras.new("cam")
    cam.type, cam.ortho_scale = "ORTHO", LARGA * K
    o = bpy.data.objects.new("cam", cam)
    o.location = (LARGA / 2 * K, -ALTA / 2 * K, 50)
    sc.collection.objects.link(o)
    sc.camera = o
    prova = "--prova" in sys.argv
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24 if prova else 96
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = LARGA * PX, ALTA * PX
    sc.render.resolution_percentage = 50 if prova else 100
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(os.path.abspath(cartella), "macchina.png")
    bpy.ops.render.render(write_still=True)


def campo(cartella):
    """Lo stadio di paese di sera, visto da bordo campo: erba a strisce, righe bianche, torri dei fari, la gente come puntini."""
    import math
    import random
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    caso = random.Random(4)

    def tinta(nome, colore, luce=0.0, ruvido=0.8):
        m = bpy.data.materials.new(nome)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*colore, 1)
        b.inputs["Roughness"].default_value = ruvido
        if luce:
            b.inputs["Emission Color"].default_value = (*colore, 1)
            b.inputs["Emission Strength"].default_value = luce
        return m

    def scatole(nome, lista, mat):
        """lista di (cx, cy, cz, lx, ly, lz) in una mesh sola"""
        v, f = [], []
        for cx, cy, cz, lx, ly, lz in lista:
            i = len(v)
            v += [(cx + sx * lx / 2, cy + sy * ly / 2, cz + sz * lz / 2) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f += [tuple(i + k for k in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        m = bpy.data.meshes.new(nome)
        m.from_pydata(v, [], f)
        m.materials.append(mat)
        o = bpy.data.objects.new(nome, m)
        sc.collection.objects.link(o)

    erba = [tinta("erba1", (0.018, 0.105, 0.022)), tinta("erba2", (0.032, 0.165, 0.036))]
    for k in (0, 1):
        scatole("strisce%d" % k, [(x * 6.0, 34, -0.05, 6.0, 90, 0.1) for x in range(-14, 15) if x % 2 == k], erba[k])
    riga = tinta("riga", (0.85, 0.87, 0.85))
    r = [(0, 34, 0.01, 0.14, 68, 0.02), (0, 0, 0.01, 105, 0.14, 0.02), (0, 68, 0.01, 105, 0.14, 0.02)]
    for s in (-1, 1):
        r += [(s * 52.5, 34, 0.01, 0.14, 68, 0.02), (s * 36, 34, 0.01, 0.14, 40.3, 0.02), (s * 44.25, 13.85, 0.01, 16.5, 0.14, 0.02), (s * 44.25, 54.15, 0.01, 16.5, 0.14, 0.02)]
    scatole("righe", r, riga)
    bpy.ops.mesh.primitive_torus_add(major_radius=9.15, minor_radius=0.075, major_segments=96, minor_segments=6, location=(0, 34, 0))
    bpy.context.object.data.materials.append(riga)
    # la tribuna di fronte, la rete e la gente
    cemento, buio = tinta("cemento", (0.10, 0.10, 0.11)), tinta("buio", (0.012, 0.012, 0.016))
    scatole("gradoni", [(0, 76 + g * 1.0, 0.6 + g * 0.5, 110, 1.0, 1.2 + g * 1.0) for g in range(9)], cemento)
    scatole("tetto", [(0, 82, 9.6, 80, 9, 0.35)] + [(x, 86, 5, 0.4, 0.4, 9) for x in range(-40, 41, 10)], buio)
    gente = {}
    for _ in range(900):
        g = caso.randrange(9)
        gente.setdefault(caso.randrange(6), []).append((caso.uniform(-54, 54), 76 + g, 1.2 + g + 0.45, 0.5, 0.4, 0.95))
    for k, c in enumerate([(0.5, 0.03, 0.04), (0.75, 0.72, 0.66), (0.06, 0.09, 0.28), (0.55, 0.40, 0.06), (0.05, 0.05, 0.06), (0.10, 0.30, 0.14)]):
        scatole("gente%d" % k, gente[k], tinta("maglia%d" % k, c))
    scatole("cartelloni", [(x, 71.5, 0.55, 9.4, 0.2, 1.1) for x in range(-50, 51, 20)], tinta("cart1", (0.72, 0.02, 0.035), 0.5))
    scatole("cartelloni2", [(x, 71.5, 0.55, 9.4, 0.2, 1.1) for x in range(-40, 41, 20)], tinta("cart2", (0.75, 0.76, 0.78), 0.35))
    # le torri dei fari
    lampada = tinta("lampada", (1.0, 0.96, 0.86), 60)
    for x in (-46, 46):
        scatole("torre%d" % x, [(x, 92, 11, 0.7, 0.7, 22), (x, 92, 22.5, 7, 0.4, 4.2)], buio)
        scatole("fari%d" % x, [(x + (c - 2) * 1.35, 91.6, 21.2 + q * 1.35, 0.9, 0.2, 0.9) for c in range(5) for q in range(3)], lampada)
    for x, y in ((-46, 90), (46, 90), (-46, -14), (46, -14)):
        d = bpy.data.lights.new("faro", "SPOT")
        d.energy, d.spot_size, d.spot_blend, d.shadow_soft_size, d.color = 90000, math.radians(95), 0.6, 1.5, (1.0, 0.95, 0.86)
        o = bpy.data.objects.new("faro", d)
        o.location = (x, y, 22)
        o.rotation_euler = (math.radians(52 if y < 0 else -52), 0, math.radians(25 if (x < 0) == (y > 0) else -25))
        sc.collection.objects.link(o)
    sc.world = bpy.data.worlds.new("sera")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.014, 0.034, 1)
    cam = bpy.data.cameras.new("cam")
    cam.lens = 27
    o = bpy.data.objects.new("cam", cam)
    o.location, o.rotation_euler = (-13, -11, 7.5), (math.radians(83), 0, math.radians(-13))
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = os.path.join(os.path.abspath(cartella), "campo.png")
    bpy.ops.render.render(write_still=True)


def monta_campo(file):
    """Sfocato e scuro ai bordi: ci va sopra la grafica, che si deve leggere."""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(file).convert("RGB").filter(ImageFilter.GaussianBlur(3.2)).resize((640, 360), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    y, x = np.mgrid[0:im.height, 0:im.width]
    d = np.hypot((x / im.width - 0.5) * 1.5, (y / im.height - 0.5) * 1.3)
    a *= (0.92 - 0.62 * np.clip(d, 0, 1) ** 1.6)[..., None]
    a += np.random.default_rng(1).uniform(-1.2, 1.2, a.shape)          # niente gradini nelle zone scure
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(os.path.join(HUD, "bet_campo.png"), optimize=True)


ICONE = ["calcio", "diretta", "risultati", "classifica", "schedine", "esci", "chiuso", "orologio",
         "ok", "no", "togli", "soldi", "stampa", "barre", "cestino", "attesa", "prima", "dopo", "freccia"]          # lo stesso ordine di SalaBet.Icona


def icone(lato, colonne, cartella):
    """I simboli Phosphor in un foglio, bianchi: li disegna Chrome o Chromium senza finestra."""
    import shutil
    from PIL import Image
    chrome = next((c for c in ["/opt/pw-browsers/chromium", *map(shutil.which, ("chromium", "google-chrome", "chrome"))] if c and os.path.exists(c)), None)
    if not chrome:
        sys.exit("Serve Chrome o Chromium")
    pezzi = []
    for i, nome in enumerate(ICONE):
        corpo = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(SORGENTI, nome + ".svg"), encoding="utf-8").read(), re.S).group(1)
        s = (lato - 4) / 256
        pezzi.append(f'<g transform="translate({i % colonne * lato + 2} {i // colonne * lato + 2}) scale({s})">{corpo}</g>')
    w, h = lato * colonne, lato * (-(-len(ICONE) // colonne))
    html, png = os.path.join(cartella, "icone.html"), os.path.join(cartella, "icone.png")
    open(html, "w", encoding="utf-8").write(f'<html><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">'
                                            f'<style>*{{fill:#fff}}</style>{"".join(pezzi)}</svg></body></html>')
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    f"--window-size={w},{h}", f"--screenshot={png}", "file://" + html], check=True, stderr=subprocess.DEVNULL)
    return Image.open(png).convert("RGBA")


def carta():
    """Il rotolo termico: bianco appena caldo, un po' curvo ai lati, con l'orlo strappato in alto. 264 x 512 u."""
    import numpy as np
    from PIL import Image
    w, h = 264 * PX, 512 * PX
    y, x = np.mgrid[0:h, 0:w].astype(float)
    caso = np.random.default_rng(3)
    lato = np.minimum(x, w - 1 - x) / w
    luce = 1 - 0.13 * np.exp(-lato / 0.018) - 0.05 * np.exp(-lato / 0.10)
    luce *= 1 + 0.008 * np.sin(y / 37.0) + 0.004 * caso.standard_normal((h, 1))
    luce += 0.006 * caso.standard_normal((h, w))
    rgb = np.array([252, 250, 243]) * luce[..., None]
    dente = 9.0
    orlo = 2 + 6 * np.abs(((x / dente) % 2) - 1)
    alfa = np.clip(y - orlo + 0.5, 0, 1) * np.clip(np.minimum(x, w - 1 - x) + 0.5, 0, 1)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alfa * 255]).astype("uint8"), "RGBA")


def monta(file):
    """Serigrafie, ombra sul vetro, taglio nelle due immagini del gioco."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(file).convert("RGBA").resize((LARGA * PX, ALTA * PX), Image.LANCZOS)
    x0, y0, x1, y1 = (v * PX for v in SCHERMO)
    cy = (SCHERMO[3] + 11 + ALTA - 13) / 2 * PX
    font = ImageFont.truetype(os.path.join(HUD, "BarlowSemiCondensed-Bold.ttf"), 11 * PX)
    colore = (206, 209, 216, 235)
    with tempfile.TemporaryDirectory() as tmp:
        foglio = icone(96, 4, tmp)
    foglio.save(os.path.join(HUD, "bet_icone.png"), optimize=True)

    def simbolo(nome, cx, y, lato):
        i = ICONE.index(nome)
        q = foglio.crop((i % 4 * 96, i // 4 * 96, i % 4 * 96 + 96, i // 4 * 96 + 96)).resize((lato * PX, lato * PX), Image.LANCZOS)
        t = Image.new("RGBA", q.size, colore[:3] + (0,))
        t.putalpha(q.getchannel("A").point(lambda v: v * colore[3] // 255))
        im.alpha_composite(t, (round(cx * PX - lato * PX / 2), round(y - lato * PX / 2)))

    d = ImageDraw.Draw(im)
    simbolo("barre", 172, cy - 13 * PX, 26)
    for i, s in enumerate(("LETTORE", "BIGLIETTI")):
        d.text((160 * PX, cy + (6 + i * 12.5) * PX), s, font=font, fill=colore, anchor="lm")
    simbolo("soldi", 512, cy - 9 * PX, 26)
    d.text((500 * PX, cy + 12 * PX), "BANCONOTE", font=font, fill=colore, anchor="lm")
    s, cx = "RITIRA QUI IL BIGLIETTO", 924
    d.text((cx * PX, cy + 20 * PX), s, font=font, fill=colore, anchor="mm")
    simbolo("stampa", cx - d.textlength(s, font=font) / 2 / PX - 14, cy + 20 * PX, 16)

    a = np.asarray(im).astype(float)
    # l'ombra del bordo sul vetro: più forte in alto
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    dentro = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum((yy - y0) * 0.55, y1 - 1 - yy))
    ombra = np.where(dentro >= -6, 0.42 * np.exp(-np.maximum(dentro, 0) / (4.5 * PX)), 0) * (np.maximum(dentro, 0) < 30 * PX)
    ombra[ombra < 0.012] = 0
    al = a[..., 3:4] / 255
    tot = al + ombra[..., None] * (1 - al)
    a[..., :3] = np.where(tot > 0, a[..., :3] * al / np.maximum(tot, 1e-6), 0)
    a[..., 3:4] = tot * 255

    def striscia(q, sezioni, asse):
        """Tiene le parti fisse; di quelle lisce resta una media, tutta uguale, larga LISCIO."""
        pezzi = []
        for i, (da, fino) in enumerate(sezioni):
            p = np.take(q, range(da * PX, fino * PX), axis=asse)
            if i % 2:
                p = np.repeat(p.mean(axis=asse, keepdims=True), LISCIO * PX, axis=asse)
            pezzi.append(p)
        return np.concatenate(pezzi, axis=asse)

    def salva(q, nome):
        Image.fromarray(np.clip(q + 0.5, 0, 255).astype("uint8"), "RGBA").save(os.path.join(HUD, nome), optimize=True)
        print(nome, q.shape[1], "x", q.shape[0])

    console = SCHERMO[3] - 30                                      # la console comincia 30 u sopra la fine del vetro
    salva(striscia(a[console * PX:], SEZIONI, 1), "bet_console.png")
    sopra = striscia(a, [(0, ANGOLO), (520, 580), (LARGA - ANGOLO, LARGA)], 1)
    salva(striscia(sopra, [(0, ANGOLO), (150, 250)], 0), "bet_telaio.png")
    carta().save(os.path.join(HUD, "bet_carta.png"), optimize=True)
    # il logo in nero per i biglietti, come lo stampa una termica: la targa piena, le lettere vuote
    logo = np.asarray(Image.open(os.path.join(HUD, "logo_salentobet.png")).convert("RGBA")).astype(float) / 255
    bianco = np.clip((np.minimum(logo[..., 1], logo[..., 2]) - 0.30) / 0.55, 0, 1)
    nero = np.dstack([np.full(bianco.shape, 34.0), np.full(bianco.shape, 34.0), np.full(bianco.shape, 40.0), logo[..., 3] * (1 - bianco) * 255])
    Image.fromarray(nero.astype("uint8"), "RGBA").save(os.path.join(HUD, "bet_logo_nero.png"), optimize=True)


HERE = os.path.dirname(os.path.abspath(__file__))
SORGENTI = os.path.join(HERE, "sorgenti", "salentobet")
HUD = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Hud")

if __name__ == "__main__":
    if "--" in sys.argv:
        (campo if "--campo" in sys.argv else costruisci)(sys.argv[sys.argv.index("--") + 1])
    elif os.path.basename(sys.argv[1]) == "campo.png":
        monta_campo(sys.argv[1])
    else:
        monta(sys.argv[1])
