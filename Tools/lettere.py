#!/usr/bin/env python3
"""Contorni puliti di una scritta per Tools/insegne_blender.py (che lo lancia da solo).

Le lettere che si toccano (corsivi) vengono fuse in una sagoma sola, se no lo smusso di Blender le buca.
Uso:  python3 Tools/lettere.py '{"testo": "Scalone", "font": "Lobster-Regular.ttf", "larg": 1.55}'
      in uscita un JSON con gli anelli (pieni e buchi) centrati sullo zero, larghi `larg` metri.
      "spazio": fra le lettere, in parti del corpo; "peso": per i caratteri variabili; "allarga": metri in più (o in meno) sul bordo;
      "alt": altezza massima (si tiene la scala che rispetta larg e alt); "tondo": quanto arrotondare gli spigoli;
      {"figura": "fox", "larg": .4} dà la sagoma di Tools/sorgenti/insegne/fox.svg allo stesso modo;
      {"anelli": [...], "allarga": -.04} allarga o stringe una sagoma qualsiasi senza spostarla; con "unione": true prima ne fonde i pezzi; "meno": [...] toglie (un morso);
      "fitto": metri al massimo fra un punto e l'altro, se poi la scritta va piegata (ad arco);
      "neon": true dà le linee di mezzo delle lettere invece dei contorni, per i tubi al neon.
Serve: pip install numpy pillow scipy fonttools shapely uharfbuzz scikit-image
"""
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
CARATTERI, FIGURE = os.path.join(QUI, "caratteri"), os.path.join(QUI, "sorgenti", "insegne")


def _anelli(disegna, gs=None, dx=0, dy=0, n=14):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    pen, out, c = DecomposingRecordingPen(gs), [], []
    disegna(pen)
    passi = [k / n for k in range(1, n + 1)]
    for op, a in pen.value:
        if op == "moveTo":
            c = [a[0]]
        elif op == "lineTo":
            c.append(a[0])
        elif op == "qCurveTo":
            q = list(a)
            if q[-1] is None:                        # contorno fatto solo di punti di controllo
                q[-1] = ((q[-2][0] + q[0][0]) / 2, (q[-2][1] + q[0][1]) / 2)
                c = [q[-1]]
            p = c[-1]
            for i in range(len(q) - 1):
                m = q[i]
                e = q[i + 1] if i == len(q) - 2 else ((m[0] + q[i + 1][0]) / 2, (m[1] + q[i + 1][1]) / 2)
                c += [tuple((1 - t)**2 * p[k] + 2 * t * (1 - t) * m[k] + t * t * e[k] for k in (0, 1)) for t in passi]
                p = e
        elif op == "curveTo":
            p, (m1, m2, e) = c[-1], a
            c += [tuple((1 - t)**3 * p[k] + 3 * t * (1 - t)**2 * m1[k] + 3 * t * t * (1 - t) * m2[k] + t**3 * e[k] for k in (0, 1)) for t in passi]
        elif op in ("closePath", "endPath") and len(c) > 2:
            out.append([(x + dx, y + dy) for x, y in c])
            c = []
    return out


def _fuori(g, fitto=None):
    """Gli anelli, senza le briciole del taglio (meno di un millimetro quadrato): lo smusso di Blender ci costruisce sopra una scheggia lunga dieci centimetri."""
    if fitto:
        g = g.segmentize(fitto)
    return [[list(q) for q in r.coords[:-1]] for p in (g.geoms if hasattr(g, "geoms") else [g]) for r in (p.exterior, *p.interiors) if abs(r.envelope.area) > 1e-6]


def sagoma(anelli, allarga=0, tondo=.002, unione=False, fitto=None, meno=(), dentro=None):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    pezzi = [Polygon(a).buffer(0) for a in anelli]
    g = unary_union(pezzi) if unione else pezzi[0]
    for q in [] if unione else pezzi[1:]:
        g = g.symmetric_difference(q)
    for a in meno:
        g = g.difference(Polygon(a).buffer(0))
    if dentro:
        g = g.intersection(Polygon(dentro).buffer(0))
    return _fuori(g.buffer(allarga - tondo).buffer(tondo, quad_segs=8).simplify(.0003), fitto)


def _misura(g, larg, alt, allarga, tondo, bordi=None, fitto=None):
    """Porta la sagoma alla misura giusta, centrata sullo zero, e la restituisce ad anelli. bordi: di un'altra sagoma da ricalcare."""
    from shapely import affinity
    x0, y0, x1, y1 = bordi or g.bounds
    k = min(larg / (x1 - x0), alt / (y1 - y0) if alt else 1e9)
    g = affinity.affine_transform(g, [k, 0, 0, k, -k * (x0 + x1) / 2, -k * (y0 + y1) / 2])
    if tondo is None:
        tondo = .0035 if larg > .9 else .0008        # spigoli arrotondati: con quelli vivi lo smusso fa le punte
    g = g.buffer(allarga - tondo).buffer(tondo, quad_segs=6).simplify(.00025)
    return _fuori(g, fitto)


def figura(nome, larg, alt=None, allarga=0, tondo=.0008, pieno=False):
    from fontTools.svgLib.path import parse_path
    from shapely import affinity
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    with open(os.path.join(FIGURE, nome + ".svg"), encoding="utf-8") as f:
        g = None
        for d in re.findall(r'\sd="([^"]+)"', f.read())[1:]:             # il primo tracciato è lo sfondo
            for a in _anelli(lambda pen: parse_path(d, pen)):
                q = Polygon(a).buffer(0)
                g = q if g is None else g.symmetric_difference(q)        # un anello dentro l'altro: pieno, buco, pieno...
    g = affinity.scale(g, 1, -1, origin=(0, 0))
    bordi = g.bounds
    if pieno:                                                            # la sagoma senza vuoti: chiude le fessure e tappa i buchi
        g = g.buffer(14).buffer(-14)
        g = unary_union([Polygon(q.exterior) for q in (g.geoms if hasattr(g, "geoms") else [g])])
    return _misura(g, larg, alt, allarga, tondo, bordi)


def contorni(testo, font, larg, spazio=0, peso=None, allarga=0, alt=None, tondo=None, fitto=None):
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    def area(r):
        return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2
    percorso, var = os.path.join(CARATTERI, font), {"wght": peso} if peso else {}
    tt = TTFont(percorso)
    gs, f = tt.getGlyphSet(location=var), hb.Font(hb.Face(hb.Blob.from_file_path(percorso)))
    f.set_variations(var)
    b = hb.Buffer()
    b.add_str(testo)
    b.guess_segment_properties()
    hb.shape(f, b)
    x, glifi = 0, []
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        r = _anelli(gs[tt.getGlyphName(i.codepoint)].draw, gs, x + p.x_offset, p.y_offset)
        x += p.x_advance + spazio * tt["head"].unitsPerEm
        if r:
            verso = area(max(r, key=lambda q: abs(area(q)))) > 0
            pieni = unary_union([Polygon(q).buffer(0) for q in r if (area(q) > 0) == verso])
            glifi.append(pieni.difference(unary_union([Polygon(q).buffer(0) for q in r if (area(q) > 0) != verso])))
    return _misura(unary_union(glifi), larg, alt, allarga, tondo, fitto=fitto)


def neon(testo, font, larg):
    """Le lettere ridotte alla linea di mezzo: ogni linea è un tubo."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import gaussian_filter1d
    from skimage.morphology import skeletonize
    px = 420
    f = ImageFont.truetype(os.path.join(CARATTERI, font), px)
    b = f.getbbox(testo)
    im = Image.new("L", (b[2] - b[0] + 80, b[3] - b[1] + 80))
    ImageDraw.Draw(im).text((40 - b[0], 40 - b[1]), testo, font=f, fill=255)
    sk = skeletonize(np.asarray(im) > 128)
    punti = set(zip(*(v.tolist() for v in np.nonzero(sk))))

    def vicini(q):
        return [(q[0] + i, q[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (q[0] + i, q[1] + j) in punti]
    nodi, visti, linee = {q for q in punti if len(vicini(q)) != 2}, set(), []

    def segui(a, b):
        c = [a, b]
        visti.update(((a, b), (b, a)))
        while c[-1] not in nodi and c[-1] != c[0]:
            n = [v for v in vicini(c[-1]) if v != c[-2] and (c[-1], v) not in visti]
            if not n:
                break
            visti.update(((c[-1], n[0]), (n[0], c[-1])))
            c.append(n[0])
        return c
    for q in sorted(nodi):
        for v in vicini(q):
            if (q, v) not in visti:
                linee.append(segui(q, v))
    resto = punti - nodi - {x for c in linee for x in c}
    while resto:                                     # anelli senza incroci (o, puntini)
        q = min(resto)
        c = segui(q, vicini(q)[0])
        linee.append(c + [c[0]])
        resto -= set(c)
    ys, xs = np.nonzero(sk)
    k, cx, cy, out = larg / (xs.max() - xs.min()), (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2, []
    for c in linee:
        a = np.array(c, float)
        if len(a) > 8:
            s = gaussian_filter1d(a, 5, axis=0, mode="nearest")
            s[0], s[-1] = a[0], a[-1]
            a = np.vstack([s[:-1:6], s[-1:]])
        out.append([[(x - cx) * k, (cy - y) * k] for y, x in a])
    return out


if __name__ == "__main__":
    arg = json.loads(sys.argv[1])
    print(json.dumps(neon(**arg) if arg.pop("neon", False) else sagoma(**arg) if "anelli" in arg else figura(arg.pop("figura"), **arg) if "figura" in arg else contorni(**arg)))
