#!/usr/bin/env python3
"""Prove e controlli delle insegne fatte in Blender (insegne_vere*.py; insegne_galatina.py e insegne_paesi.py hanno i disegni di prima), prima di metterle nel gioco.

  python3 Tools/insegne_prove.py disegna  <cartella> [--prova] <id...>   quattro Blender insieme; alla fine <cartella>/foglio.png,
                                                                         e «TAGLIATA» per quelle che toccano il bordo dell'immagine
  python3 Tools/insegne_prove.py foglio   <cartella> <file.png> <id...>  le insegne affiancate; con --piccole alla grandezza che hanno in gioco (250 px)
  python3 Tools/insegne_prove.py schegge  <id...>                        spigoli che schizzano fuori dal contorno (smusso su punte troppo strette)
  python3 Tools/insegne_prove.py muri     <id...>                        muro libero ai lati del negozio e altezza della facciata

disegna: 10 s l'una con --prova, un minuto l'una senza (34 insegne: un quarto d'ora). Su Windows, dove non c'è Python, si usa Blender come al solito.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento")
SCRIPT = sorted((f[:-3] for f in os.listdir(QUI) if re.fullmatch(r"insegne_(vere\w*|galatina|paesi)\.py", f)), key=lambda n: "vere" not in n)      # le vere per prime
GRUPPI = 4


def in_quale(ids):
    """script -> gli id che contiene."""
    out = {}
    for s in SCRIPT:
        with open(os.path.join(QUI, s + ".py"), encoding="utf-8") as f:
            suoi = set(re.findall(r'^@insegna\("([^"]+)"\)', f.read(), re.M))
        out[s] = [i for i in ids if i in suoi and not any(i in v for v in out.values())]
    persi = set(ids) - {i for v in out.values() for i in v}
    if persi:
        sys.exit("non c'è una funzione per: " + ", ".join(sorted(persi)))
    return out


def insieme(comandi, registri):
    """Lancia i comandi tutti insieme e aspetta: True se sono andati bene."""
    fatti = []
    for c, r in zip(comandi, registri):
        with open(r, "w") as f:
            fatti.append(subprocess.Popen(c, stdout=f, stderr=subprocess.STDOUT))
    esiti = [p.wait() for p in fatti]
    for r, e in zip(registri, esiti):
        if e:
            with open(r, errors="replace") as f:
                print(r, "".join(f.readlines()[-12:]))
    return not any(esiti)


def blender(*coda):
    b = shutil.which("blender") or sys.exit("Blender non c'è")
    return [b, "-b", "-t", "1", "--python-exit-code", "1", "--python", *coda]


def disegna(cartella, *ids):
    prova = ["--prova"] if "--prova" in ids else []
    ids = [i for i in ids if i != "--prova"]
    os.makedirs(cartella, exist_ok=True)
    bene = True
    for s, suoi in in_quale(ids).items():
        gruppi = [suoi[k::GRUPPI] for k in range(GRUPPI) if suoi[k::GRUPPI]]
        bene &= insieme([blender(os.path.join(QUI, s + ".py"), "--", cartella, *prova, *g) for g in gruppi],
                        [os.path.join(cartella, f"{s}_{k}.log") for k in range(len(gruppi))])
    foglio(cartella, os.path.join(cartella, "foglio.png"), *ids)
    if not bene:
        sys.exit("qualcosa non si è disegnato")


def foglio(cartella, uscita, *ids):
    from PIL import Image, ImageDraw
    piccole = "--piccole" in ids
    ids = [i for i in ids if i != "--piccole"]
    w, h, colonne = (262, 130, 6) if piccole else (640, 316, 3)
    im = Image.new("RGB", (colonne * w, -(-len(ids) // colonne) * h), (196, 180, 148))      # il colore della pietra leccese, non bianco
    d = ImageDraw.Draw(im)
    for i, n in enumerate(ids):
        x, y, f = i % colonne * w, i // colonne * h, os.path.join(cartella, n + ".png")
        if not os.path.exists(f):
            d.text((x + 6, y + h - 14), "MANCA " + n, fill=(160, 20, 20))
            continue
        g = Image.open(f).convert("RGBA")
        t, (gw, gh) = g.getchannel("A"), g.size
        if not n.endswith("_bandiera") and max(sum(t.crop(b).histogram()[200:]) / m for b, m in (
                ((0, 0, gw, 1), gw), ((0, gh - 1, gw, gh), gw), ((0, 0, 1, gh), gh), ((gw - 1, 0, gw, gh), gh))) > .015:
            print("TAGLIATA dal bordo della tela:", n)
        k = (w - 12) / g.width if not n.endswith("_bandiera") else (h - 22) / g.height
        k = min(k, (h - 6) / g.height)
        g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS)
        im.paste(g, (x + (w - g.width) // 2, y + (h - g.height) // 2), g)
        if not piccole:
            d.text((x + 6, y + h - 14), n, fill=(60, 40, 20))
    im.save(uscita)
    print(uscita)


def schegge(*ids):
    bene, registri = True, []
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        for s, suoi in in_quale(ids).items():
            gruppi = [suoi[k::GRUPPI] for k in range(GRUPPI) if suoi[k::GRUPPI]]
            r = [os.path.join(t, f"{s}{k}.log") for k in range(len(gruppi))]
            bene &= insieme([blender(os.path.abspath(__file__), "--", "dentro", s, *g) for g in gruppi], r)
            registri += r
        trovate = [x.strip() for r in registri for x in open(r, errors="replace") if x.startswith("SCHEGGIA")]
    print("\n".join(trovate))
    if not bene:
        sys.exit("un gruppo si è fermato: controllo non finito")
    if not trovate:
        print("nessuna scheggia")


def dentro(modulo, *ids):
    """La parte di schegge che gira in Blender: ogni vertice dello smusso deve stare vicino al suo contorno."""
    import importlib
    import bpy
    from mathutils.kdtree import KDTree
    sys.path.insert(0, QUI)
    import insegne_blender as B
    trovate = []

    def guarda(o, anelli, smusso):
        if smusso < .0015:
            return
        p = []
        for a in anelli:
            for u, v in zip(a, list(a[1:]) + [a[0]]):
                n = int(math.dist(u, v) / (smusso * .4)) + 1
                p += [(u[0] + (v[0] - u[0]) * t / n, u[1] + (v[1] - u[1]) * t / n, 0) for t in range(n)]
        albero = KDTree(len(p))
        for i, q in enumerate(p):
            albero.insert(q, i)
        albero.balance()
        me = o.to_mesh()
        peggio = max((albero.find((v.co.x, v.co.y, 0))[2] for v in me.vertices), default=0)
        o.to_mesh_clear()
        if peggio > max(smusso * 2.2, .0035):
            trovate.append(round(peggio * 1000))
    if modulo.startswith("insegne_vere"):
        import insegne_officina as O
        O.costruisci_tutte, sagomato = lambda: None, O.sagomato

        def sagomato_(anelli, d, mat, z=0., smusso=.002, *resto, **altro):
            o = sagomato(anelli, d, mat, z, smusso, *resto, **altro)
            guarda(o, anelli, o.data.bevel_depth or .0015)             # lo smusso che ha tenuto davvero: di là si stringe da solo
            return o
        O.sagomato = importlib.import_module("insegne_sagome").sagomato = sagomato_                                         # le funzioni dell'officina e, dopo l'import, anche le insegne usano questa
        importlib.import_module(modulo)
    else:
        B.disegna_tutte, forma = lambda: None, B.forma

        def forma_(anelli, mat, z=0., alto=.02, smusso=.006, x=0., y=0.):
            forma(anelli, mat, z, alto, smusso, x, y)
            guarda(bpy.context.scene.collection.objects[-1], anelli, smusso)
        B.forma = forma_
        importlib.import_module(modulo).forma = forma_
    for n in ids:
        trovate.clear()
        B.INSEGNE[n]()
        if trovate:
            print("SCHEGGIA", n, "fuori di mm", trovate, flush=True)


def muri(*ids):
    with open(os.path.join(RES, "world.json"), encoding="utf-8") as f:
        k = math.cos(math.radians(json.load(f)["origin"]["lat"]))
    with open(os.path.join(RES, "negozi.json"), encoding="utf-8") as f:
        negozi, paesi = {n["id"]: n for n in json.load(f)["pois"]}, {}

    def dal_lato(p, a, b):
        vx, vy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy or 1e-9)))
        return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)
    print("a bandiera servono 3,1 m di muro a sinistra e 4 m di altezza; un'insegna più alta di 1,1 m vuole il muro oltre i 4 m")
    for i in ids:
        n = negozi[i.removesuffix("_bandiera")]
        if n["town"] not in paesi:
            with open(os.path.join(RES, "towns", n["town"] + ".json"), encoding="utf-8") as f:
                t = json.load(f)
            lati = []
            for b in t["buildings"]:
                q = b["points"] + b["points"][:2]
                lati += [((q[j], q[j + 1]), (q[j + 2], q[j + 3]), b["height"]) for j in range(0, len(q) - 2, 2)]
            paesi[n["town"]] = t, lati
        t, lati = paesi[n["town"]]
        o = n.get("offset") or {}
        p = ((n["lon"] - t["centerLon"]) * 111320 * k + o.get("x", 0), (n["lat"] - t["centerLat"]) * 110574 + o.get("y", 0))
        h = math.radians(n["heading"])
        vicini = [e for e in lati if dal_lato(p, *e[:2]) < 12]

        def libero(s):
            for m in range(1, 33):
                q = p[0] + s * math.cos(h) * m / 4, p[1] - s * math.sin(h) * m / 4
                if min((dal_lato(q, *e[:2]) for e in vicini), default=9) > .35:
                    return m / 4
            return 8.
        alto = max((e[2] for e in vicini if dal_lato(p, *e[:2]) < .4), default=0)
        print(f"{i:42s} sinistra {libero(-1):4.2f}  destra {libero(1):4.2f}  muro alto {alto or '?'}")


if __name__ == "__main__":
    argomenti = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    azioni = {f.__name__: f for f in (disegna, foglio, schegge, muri, dentro)}
    if len(argomenti) < 2 or argomenti[0] not in azioni:
        sys.exit(__doc__)
    azioni[argomenti[0]](*argomenti[1:])
