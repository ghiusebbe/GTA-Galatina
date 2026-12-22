"""Disegna le targhe dei veicoli: un foglio solo con tutte le targhe e le loro misure vere.

Scrive in Assets/Salento/Resources/Salento/:
  targhe.png    il foglio (2048 px). Le lettere sono linee disegnate qui sotto (GLIFI), non un carattere: niente licenze.
  targhe.json   formati (misure in metri), tipi (quali formati davanti e dietro) e dove sta ogni targa nel foglio (UV,
                v dal basso come in Unity)
Li leggono Core/Targhe.cs e Tools/posa_targhe.py. Il tipo di ogni veicolo è il campo "targa" di veicoli.json; se manca è
"moderna" ("moto" per moto e Ape); "ciclomotore" per i cinquantini.

Le misure e i colori sono quelli delle targhe italiane vere. I numeri no: sono serie mai uscite (le auto vere nel 2025
erano a HA, qui si parte da L; le vecchie LE cominciano da 700000).

Uso: python3 Tools/genera_targhe.py [anteprima.png]        (serve Pillow; se cambi le misure rilancia Tools/posa_targhe.py)
"""
import json
import math
import os
import sys
import uuid

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RISORSE = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento")
LATO, SOVRA, MARGINE = 2048, 4, 8           # px del foglio; quante volte più grande si disegna; px attorno a ogni targa

BIANCO, NERO, FONDO_NERO = (240, 240, 235), (17, 17, 19), (24, 24, 27)
BLU, GIALLO, ROSSO, ARANCIO = (12, 52, 150), (250, 205, 30), (200, 26, 32), (240, 112, 28)
PLASTICA, BORDO = (28, 28, 30), (196, 197, 194)

# (id, larghezza, altezza, cornice portatarga, raggio degli angoli) in millimetri; la cornice si aggiunge alle misure
FORMATI = [
    ("ant", 360, 110, 6, 10), ("lunga", 520, 110, 6, 10), ("quadra", 297, 214, 6, 12),
    ("bianca_ant", 325, 107, 5, 9), ("bianca_lunga", 486, 109, 5, 9), ("bianca_quadra", 336, 202, 5, 12),
    ("nera_ant", 262, 57, 0, 5), ("nera_quadra", 275, 200, 0, 12),
    ("moto", 177, 177, 0, 10), ("moto_vecchia", 165, 165, 0, 10),
    ("ciclomotore", 141, 121, 0, 9),        # figura III 3 del regolamento (D.P.R. 153/2006)
]
# tipo -> formati davanti, formati dietro (il primo che ci sta bene vince), targhe
TIPI = {
    "moderna": (["ant"], ["lunga", "quadra"], [
        ("LE 406GT", "06", "LE"), ("SA 313NT", "", "LE"), ("TR 127LL", "03", "LE"), ("PZ 084CA", "11", "LE"),
        ("LN 562GL", "", ""), ("MR 730SC", "01", "BR"), ("NV 219RK", "08", "LE"), ("SL 645BX", "", "LE"),
        ("TV 871EJ", "15", "TA"), ("RC 358VN", "", "LE"), ("LB 490DW", "99", "LE"), ("VP 903TM", "18", "BA")]),
    "bianca": (["bianca_ant"], ["bianca_lunga", "bianca_quadra"], [
        ("LE 712406",), ("LE 780351",), ("LE 734968",), ("LE 801275",), ("LE 756190",), ("LE 829543",), ("BR 717082",),
        ("LE 768834",), ("TA 903617",), ("LE 745029",)]),
    "nera": (["nera_ant"], ["nera_quadra"], [
        ("LE 703418",), ("LE 726950",), ("LE 791364",), ("LE 748207",), ("BR 735681",), ("LE 710593",), ("LE 767142",),
        ("TA 854036",), ("LE 782975",), ("LE 759820",)]),
    "moto": ([], ["moto"], [
        ("LE 40617", "05", "LE"), ("SA 73052", "", "LE"), ("TR 18946", "09", "LE"), ("PZ 52380", "", ""),
        ("MR 96173", "14", "LE"), ("LN 30498", "", "BR"), ("NV 64725", "02", "LE"), ("SL 81509", "", "LE")]),
    "moto_vecchia": ([], ["moto_vecchia"], [
        ("LE 71284",), ("SA 40937",), ("TR 95360",), ("LN 28416",), ("PZ 63075",), ("MR 17852",)]),
    "ciclomotore": ([], ["ciclomotore"], [                  # sei segni su due righe, senza vocali, 0, 1 e Q
        ("ZL2 4GT",), ("ZS7 3KB",), ("ZP5 8NC",), ("ZR9 6DV",), ("ZN4 2HX",), ("ZT8 5MF",)]),
    "carabinieri": (["ant"], ["lunga", "quadra"], [("CC LE414",), ("CC SA112",)]),
    "polizia": (["ant"], ["lunga", "quadra"], [("POLIZIA L4150",), ("POLIZIA S1130",)]),
    "vigili": (["ant"], ["lunga", "quadra"], [("VF 95115",)]),
}

# Ogni lettera è fatta di linee: vertici (x, y) nel riquadro 0..1 con y verso il basso, più il raggio della curva in quel
# vertice (1 = mezza larghezza della lettera).
GLIFI = {
    "0": [[(0.5, 0), (1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1), (0.5, 0)]],
    "1": [[(0.12, 0.24), (0.62, 0), (0.62, 1)]],
    "2": [[(0, 0.27), (0, 0, 1), (1, 0, 1), (1, 0.5, 0.7), (0, 1), (1, 1)]],
    "3": [[(0, 0.23), (0, 0, 1), (1, 0, 1), (1, 0.47, 0.9), (0.38, 0.47)], [(0.38, 0.47), (1, 0.47, 0.9), (1, 1, 1), (0, 1, 1), (0, 0.77)]],
    "4": [[(0.55, 0), (0, 0.74), (1.04, 0.74)], [(0.74, 0.46), (0.74, 1)]],
    "5": [[(0.94, 0), (0.1, 0), (0.04, 0.44), (0.1, 0.41), (1, 0.41, 1), (1, 1, 1), (0, 1, 1), (0, 0.77)]],
    "6": [[(0.98, 0.2), (0.98, 0, 1), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0.42, 1), (0, 0.42, 0.9), (0, 0.62)]],
    "7": [[(0, 0), (1, 0), (0.36, 1)]],
    "8": [[(0.5, 0), (0.96, 0, 0.9), (0.96, 0.46, 0.9), (0.04, 0.46, 0.9), (0.04, 0, 0.9), (0.5, 0)], [(0.5, 0.46), (1, 0.46, 0.95), (1, 1, 1), (0, 1, 1), (0, 0.46, 0.95), (0.5, 0.46)]],
    "9": [[(0.02, 0.8), (0.02, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1), (0, 0.58, 1), (1, 0.58, 0.9), (1, 0.38)]],
    "A": [[(-0.04, 1), (0.42, 0), (0.58, 0), (1.04, 1)], [(0.14, 0.7), (0.86, 0.7)]],
    "B": [[(0.5, 0), (0.95, 0, 0.8), (0.95, 0.47, 0.8), (0, 0.47)], [(0.5, 0.47), (1, 0.47, 0.85), (1, 1, 0.9), (0, 1), (0, 0), (0.55, 0)]],
    "C": [[(1, 0.27), (1, 0, 1), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0.73)]],
    "D": [[(0.4, 0), (1, 0, 1), (1, 1, 1), (0, 1), (0, 0), (0.45, 0)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.48), (0.88, 0.48)]],
    "F": [[(1, 0), (0, 0), (0, 1)], [(0, 0.5), (0.88, 0.5)]],
    "G": [[(1, 0.27), (1, 0, 1), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0.54), (0.54, 0.54)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.48), (1, 0.48)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "J": [[(1, 0), (1, 1, 1), (0, 1, 1), (0, 0.7)]],
    "K": [[(0, 0), (0, 1)], [(1, 0), (0.06, 0.6)], [(0.38, 0.4), (1.03, 1)]],
    "L": [[(0, 0), (0, 1), (1, 1)]],
    "M": [[(0, 1), (0, 0), (0.5, 0.62), (1, 0), (1, 1)]],
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "O": [[(0.5, 0), (1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1), (0.5, 0)]],
    "P": [[(0, 1), (0, 0), (1, 0, 0.95), (1, 0.55, 0.95), (0, 0.55)]],
    "R": [[(0, 1), (0, 0), (1, 0, 0.95), (1, 0.53, 0.95), (0, 0.53)], [(0.5, 0.53), (1.02, 1)]],
    "S": [[(0.98, 0.23), (0.98, 0, 1), (0.02, 0, 1), (0.02, 0.47, 0.95), (1, 0.47, 0.95), (1, 1, 1), (0, 1, 1), (0, 0.77)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "V": [[(-0.02, 0), (0.45, 1), (0.55, 1), (1.02, 0)]],
    "W": [[(-0.02, 0), (0.22, 1), (0.5, 0.3), (0.78, 1), (1.02, 0)]],
    "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    "Y": [[(0, 0), (0.5, 0.5), (1, 0)], [(0.5, 0.5), (0.5, 1)]],
    "Z": [[(0, 0), (1, 0), (0, 1), (1, 1)]],
}


def curva(p, passi=10):
    """La linea con gli angoli arrotondati (raggio in px nel terzo valore del vertice)."""
    fuori = []
    for i, q in enumerate(p):
        if len(q) < 3 or i in (0, len(p) - 1):
            fuori.append(q[:2])
            continue
        b, r = q[:2], q[2]
        (ux, uy), (wx, wy) = [(a[0] - b[0], a[1] - b[1]) for a in (p[i - 1], p[i + 1])]
        lu, lw = math.hypot(ux, uy), math.hypot(wx, wy)
        ux, uy, wx, wy = ux / lu, uy / lu, wx / lw, wy / lw
        meta = math.acos(max(-1, min(1, ux * wx + uy * wy))) / 2
        t = min(r / math.tan(meta), lu * 0.999, lw * 0.999)
        r = t * math.tan(meta)
        mx, my = ux + wx, uy + wy
        k = r / math.sin(meta) / math.hypot(mx, my)
        cx, cy = b[0] + mx * k, b[1] + my * k
        a0 = math.atan2(b[1] + uy * t - cy, b[0] + ux * t - cx)
        a1 = math.atan2(b[1] + wy * t - cy, b[0] + wx * t - cx)
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        fuori += [(cx + r * math.cos(a0 + d * j / passi), cy + r * math.sin(a0 + d * j / passi)) for j in range(passi + 1)]
    return fuori


def lettera(im, ch, x, y, w, h, t, colore):
    """Una lettera larga w e alta h con le linee spesse t (px). Le punte sono tagliate dritte sul bordo del riquadro."""
    m = Image.new("L", (round(w), round(h)), 0)
    d = ImageDraw.Draw(m)
    for linea in GLIFI[ch]:
        p = curva([(t / 2 + q[0] * (w - t), t / 2 + q[1] * (h - t), *([q[2] * (w - t) / 2] if len(q) > 2 else [])) for q in linea])
        if p[0] != p[-1]:                            # le linee che finiscono sul bordo lo superano: poi il riquadro le taglia
            for i, j in ((0, 1), (-1, -2)):
                if min(abs(p[i][1] - t / 2), abs(p[i][1] - h + t / 2)) < 1 and abs(p[i][1] - p[j][1]) > 1:
                    dx, dy = p[i][0] - p[j][0], p[i][1] - p[j][1]
                    k = t / math.hypot(dx, dy)
                    p[i] = (p[i][0] + dx * k, p[i][1] + dy * k)
        d.line(p, fill=255, width=round(t), joint="curve")
        for x1, y1 in p[1:-1]:                       # le giunture piene, senza tacche
            d.ellipse((x1 - t / 2, y1 - t / 2, x1 + t / 2, y1 + t / 2), fill=255)
    im.paste(colore, (round(x), round(y)), m)


class Targa:
    """Una targa disegnata in millimetri (0, 0 = angolo in alto a sinistra della targa, senza la cornice)."""

    def __init__(self, formato, scala):
        _, self.w, self.h, self.c, self.r = next(f for f in FORMATI if f[0] == formato)
        self.formato, self.k = formato, scala * SOVRA
        self.px = (round((self.w + 2 * self.c) * scala), round((self.h + 2 * self.c) * scala))
        self.im = Image.new("RGB", (self.px[0] * SOVRA, self.px[1] * SOVRA), PLASTICA)
        self.d = ImageDraw.Draw(self.im)

    def q(self, *v):
        return [(x + self.c) * self.k for x in v]

    def rett(self, x0, y0, x1, y1, r, colore, angoli=(True,) * 4):
        self.d.rounded_rectangle(self.q(x0, y0, x1, y1), r * self.k, fill=colore, corners=angoli)

    def fondo(self, colore, bordo):
        self.rett(0, 0, self.w, self.h, self.r if self.c else 0, bordo)
        self.rett(2.5, 2.5, self.w - 2.5, self.h - 2.5, max(2, self.r - 2.5), colore)

    def scrivi(self, testo, x0, x1, y, h, larg, t, colori, aria=0.20, gruppo=0.42):
        """Testo centrato fra x0 e x1, largo al massimo "larg" per lettera; colori: uno per gruppo separato da spazio."""
        largo = {"I": 0.45, "1": 0.8}                        # lettere più strette delle altre
        lettere, spazi = testo.replace(" ", ""), testo.count(" ")
        n = sum(largo.get(ch, 1) for ch in lettere)
        quanto = n + (len(lettere) - 1) * aria + spazi * gruppo
        larg = min(larg, (x1 - x0) / quanto)
        tot = larg * quanto
        x, g, vuoti = (x0 + x1 - tot) / 2, 0, []
        for ch in testo:
            if ch == " ":
                g += 1
                vuoti.append(x - larg * aria / 2 + larg * gruppo / 2)
                x += larg * gruppo
                continue
            px, py = self.q(x, y)
            w = larg * largo.get(ch, 1)
            lettera(self.im, ch, px, py, w * self.k, h * self.k, min(t, larg * 0.27) * self.k, colori[min(g, len(colori) - 1)])
            x += w + larg * aria
        return vuoti

    def bande(self, largh, anno, prov):
        """Bande blu: a sinistra le dodici stelle e la I, a destra l'anno nel cerchio giallo e la provincia."""
        self.rett(2.5, 2.5, largh, self.h - 2.5, 7, BLU, (True, False, False, True))
        self.rett(self.w - largh, 2.5, self.w - 2.5, self.h - 2.5, 7, BLU, (False, True, True, False))
        cx, dx, r = largh / 2 + 1, self.w - largh / 2 - 1, largh * 0.31
        cy = self.h * 0.30
        for i in range(12):
            a = math.pi * i / 6
            sx, sy, s = cx + r * math.cos(a), cy + r * math.sin(a), 2.5
            punte = [(sx + (s if j % 2 == 0 else s * 0.42) * math.sin(math.pi * j / 5),
                      sy - (s if j % 2 == 0 else s * 0.42) * math.cos(math.pi * j / 5)) for j in range(10)]
            self.d.polygon([tuple(self.q(*p)) for p in punte], fill=GIALLO)
        b = min(34, self.h * 0.27)
        self.scrivi("I", cx - 9, cx + 9, self.h * 0.72 - b / 2, b, 18, 6.5, [BIANCO])
        if anno:
            self.d.ellipse(self.q(dx - r - 2, cy - r - 2, dx + r + 2, cy + r + 2), outline=GIALLO, width=round(2 * self.k))
            self.scrivi(anno, dx - r * 0.72, dx + r * 0.72, cy - 7.5, 15, 8.5, 2.3, [GIALLO])
        if prov:
            self.scrivi(prov, dx - largh * 0.4, dx + largh * 0.4, self.h * 0.72 - 11, 22, 13, 3.6, [BIANCO])

    def finita(self):
        return self.im.resize(self.px, Image.LANCZOS)


def disegna(tipo, formato, dati, scala):
    t, testo = Targa(formato, scala), dati[0]
    w, h = t.w, t.h
    sigla, resto = testo.split(" ", 1)
    if tipo == "nera":
        t.fondo(FONDO_NERO, (70, 70, 74))
        if formato == "nera_ant":
            t.scrivi(testo, 12, w - 12, 11, h - 22, 26, 6, [ARANCIO, BIANCO])
        else:
            t.scrivi(sigla, 20, w - 20, 20, 70, 50, 11.5, [ARANCIO], aria=0.30)
            t.scrivi(resto, 14, w - 14, 108, 72, 36, 9, [BIANCO])
        return t.finita()
    if tipo == "ciclomotore":                               # bordo nero di 4 mm, lettere 25 x 43 spesse 5, a 10 l'una dall'altra
        t.rett(0, 0, w, h, 9, NERO)
        t.rett(4, 4, w - 4, h - 4, 6, BIANCO)
        for riga, y in ((sigla, 12.5), (resto, 65.5)):
            t.scrivi(riga, 23, w - 23, y, 43, 25, 5, [NERO], aria=0.40)
        t.d.ellipse(t.q(7, 28, 17, 38), outline=(120, 122, 124), width=round(1.4 * t.k))      # lo stemmino della Repubblica
        return t.finita()
    t.fondo(BIANCO, BORDO)
    rosso = tipo in ("carabinieri", "polizia", "vigili")
    colori = [ROSSO, NERO] if rosso else [NERO]
    banda = 0
    if tipo in ("moderna", "moto", "carabinieri"):
        banda = {"ant": 36, "moto": 30}.get(formato, 40)
        t.bande(banda, *(dati[1:] or ("", "")))
    x0, x1 = banda + (9 if h < 150 else 8), w - banda - (9 if h < 150 else 8)
    if h < 150:                                             # una riga sola
        alto = 76
        y = (h - alto) / 2
        vuoti = t.scrivi(testo, x0, x1, y, alto, 46, 10.5, colori, gruppo=0.34 if tipo == "polizia" else 0.50)
        if tipo == "moderna":                               # lo stemmino della Repubblica fra lettere e numeri
            t.d.ellipse(t.q(vuoti[0] - 4, h / 2 - 4, vuoti[0] + 4, h / 2 + 4), outline=(120, 122, 124), width=round(1.6 * t.k))
    elif tipo in ("moto", "moto_vecchia"):
        su, giu = (sigla, resto) if tipo == "moto" else (sigla + " " + resto[0], resto[1:])
        t.scrivi(su, x0, x1, 18, 62, 36, 9.5, colori, aria=0.26)
        t.scrivi(giu, x0 - (3 if banda else 0), x1 + (3 if banda else 0), 96, 62, 32, 8.5, colori, aria=0.18)
    else:                                                   # quadrata, due righe
        t.scrivi(sigla, x0, x1, h * 0.105, h * 0.35, 48, 11.5, colori[:1], aria=0.26)
        t.scrivi(resto, x0, x1, h * 0.55, h * 0.35, 46, 11, colori[-1:], aria=0.18)
    return t.finita()


def disponi(scala):
    """Le targhe in file, dalle più alte alle più basse. Torna i posti e l'altezza usata."""
    lista = [(tipo, f, dati) for tipo, (a, p, targhe) in TIPI.items() for f in dict.fromkeys(a + p) for dati in targhe]
    mis = {f[0]: (round((f[1] + 2 * f[3]) * scala), round((f[2] + 2 * f[3]) * scala)) for f in FORMATI}
    lista.sort(key=lambda v: (-mis[v[1]][1], -mis[v[1]][0]))
    posti, file_ = [], []                                   # ogni fila: [y, altezza, x libera]
    for v in lista:
        w, h = (m + 2 * MARGINE for m in mis[v[1]])
        fila = next((r for r in file_ if r[1] >= h and r[2] + w <= LATO), None)
        if fila is None:
            y = file_[-1][0] + file_[-1][1] if file_ else 0
            fila = [y, h, 0]
            file_.append(fila)
        posti.append((v, fila[2] + MARGINE, fila[0] + MARGINE))
        fila[2] += w
    return posti, file_[-1][0] + file_[-1][1]


def meta(percorso, modello=None):
    """Il .meta che Unity vuole accanto al file; per il foglio: niente ripetizione, filtro anisotropo, compressione buona."""
    if os.path.exists(percorso + ".meta"):
        return
    guid = uuid.uuid5(uuid.NAMESPACE_URL, "salento/" + os.path.basename(percorso)).hex
    if modello:
        with open(modello, encoding="utf-8") as f:
            t = f.read()
        vecchio = t.split("guid: ")[1][:32]
        t = t.replace(vecchio, guid).replace("aniso: 1", "aniso: 8")
        t = t.replace("textureCompression: 0", "textureCompression: 2").replace("textureCompression: 1", "textureCompression: 2")
    else:
        t = f"fileFormatVersion: 2\nguid: {guid}\nTextScriptImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    with open(percorso + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(t)


def main():
    scala = 1.0
    while disponi(scala)[1] > LATO:
        scala -= 0.005
    posti, _ = disponi(scala)
    foglio, celle = Image.new("RGB", (LATO, LATO), PLASTICA), []
    for (tipo, f, dati), x, y in posti:
        im = disegna(tipo, f, dati, scala)
        w, h = im.size
        # il margine ripete il bordo della targa: da lontano la texture si rimpicciolisce e non deve entrare il colore vicino
        foglio.paste(im.resize((w + 2 * MARGINE, h + 2 * MARGINE), Image.NEAREST, (0, 0, 1, 1)), (x - MARGINE, y - MARGINE))
        foglio.paste(im, (x, y))
        celle.append({"tipo": tipo, "formato": f, "testo": dati[0], "u": round(x / LATO, 6), "v": round(1 - (y + h) / LATO, 6),
                      "w": round(w / LATO, 6), "h": round(h / LATO, 6)})
    ordine = [(t, d[0]) for t, (_, _, targhe) in TIPI.items() for d in targhe]
    celle.sort(key=lambda c: (ordine.index((c["tipo"], c["testo"])), c["formato"]))
    png, js = os.path.join(RISORSE, "targhe.png"), os.path.join(RISORSE, "targhe.json")
    foglio.save(png, optimize=True)
    righe = lambda v: ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in v)
    formati = [{"id": i, "larg": round((w + 2 * c) / 1000, 4), "alt": round((h + 2 * c) / 1000, 4), "raggio": round(r / 1000, 4),
                "spessore": 0.012 if c else 0.006} for i, w, h, c, r in FORMATI]
    tipi = [{"id": t, "ant": a, "post": p} for t, (a, p, _) in TIPI.items()]
    with open(js, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"note": "Generato da Tools/genera_targhe.py: non modificare a mano",\n "formati": [\n' + righe(formati)
                + '\n],\n "tipi": [\n' + righe(tipi) + '\n],\n "targhe": [\n' + righe(celle) + "\n]}\n")
    meta(png, os.path.join(RISORSE, "Marche", "fiet.png.meta"))
    meta(js)
    print(f"[targhe] {len(celle)} targhe, {scala:.3f} px per millimetro -> {png}")
    if len(sys.argv) > 1:
        campioni(sys.argv[1])


def campioni(percorso):
    """Una targa per tipo e formato, in proporzione fra loro (per guardarle)."""
    im, x, y, alto = Image.new("RGB", (1500, 2000), (120, 124, 128)), 30, 30, 0
    for tipo, (a, p, targhe) in TIPI.items():
        for f in dict.fromkeys(a + p):
            t = disegna(tipo, f, targhe[0], 1.0)
            if x + t.width > 1480:
                x, y, alto = 30, y + alto + 18, 0
            im.paste(t, (x, y))
            x, alto = x + t.width + 18, max(alto, t.height)
    im.crop((0, 0, 1500, y + alto + 30)).save(percorso)


if __name__ == "__main__":
    main()
