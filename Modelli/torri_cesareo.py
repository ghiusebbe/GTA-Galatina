"""
Pezzi comuni alle torri quadrate della costa di Porto Cesareo (torrelapillo_torre, torrechianca_torre): muri a conci con il piede a scarpa,
cordone, mensole, caditoie, merli, muretti di pietrame, cespugli. Parenti stretti di quelli di Modelli/santacaterina_torre.py.

Una torre è un oggetto Torre: misure in metri, 0 = centro della pianta a terra, facciata k = 0 (quella con l'ingresso); x corre a destra di chi
guarda la faccia, d verso chi guarda. Le facce girano così: 0 facciata, 1 il fianco a destra di chi guarda, 2 il retro, 3 il fianco a sinistra.
"""
import json
import math
import os
import random

import kit
import scultura
from galatone_crocifisso import prisma, quattro
from kit import ball, box, wedge
from nardo_teatro import lontana, rett
from scultura import corsa, lastra

NOMI = ("conci", "conci_consumati", "conci_lisci", "conci_grigi", "colature", "parapetti", "cordoni", "fianchi", "lastre", "gradini", "lastrico", "pietrame", "buio",
        "legno", "ferro", "foglie_scure", "foglie", "roccia", "cemento", "chiaro", "passaggi", "copertina", "prato", "ghiaia", "terracotta", "fiori_scuri", "fiori")
SIGLE = ("PO", "PE", "PI", "PN", "PC", "PR", "MO", "SC", "CI", "SL", "LA", "SE", "BU", "LE", "FE", "VI", "VF", "RO", "CE", "BI", "SD", "CO", "VE", "GH", "TE", "RS", "RF")


def materiali(prefisso, colori):
    """registra i materiali della torre; colori = {sigla: (r, g, b)}. Rende un oggetto coi nomi: m.PO, m.PE..."""
    class M:
        pass
    m = M()
    for s, n in zip(SIGLE, NOMI):
        setattr(m, s, prefisso + n)
    kit.COLORS.update({getattr(m, s): c for s, c in colori.items()})
    kit.TILE.update({getattr(m, s): 2.0 for s in SIGLE})
    kit.TILE.update({getattr(m, s): 1.0 for s in ("BU", "LE", "FE", "VI", "VF", "TE", "RS", "RF")})
    kit.TILE.update({m.LA: 3.0, m.RO: 3.0})
    m.MURI = (m.PO, m.PE, m.PI, m.PN, m.PC)
    for s in ("PO", "PE", "PI", "PN"):                     # gemelli per i solidi chiusi: il verso lo ricalcola kit.build
        g = getattr(m, s) + "_n"
        kit.COLORS[g], kit.TILE[g] = kit.COLORS[getattr(m, s)], 2.0
        setattr(m, s + "n", g)
    kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + m.MURI      # la pelle dei muri è aperta: il verso delle facce lo decide parete()
    return m


def tondo(c, z, r, n=8):
    return [(c + r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)]


def macchie(x, z, a, b, passo):
    """chiazze morbide, circa fra -1 e 1, sempre uguali a sé stesse."""
    return (math.sin(x * a + 1.7 * math.sin(z * b * 0.7 + passo) + passo) + math.sin(z * b + 1.3 * math.sin(x * a * 0.8) + 2.1 * passo)) / 2


class Torre:
    def __init__(self, m, H, scarpa, ZT, ZC, seme, fondo=-0.6, corso=0.25):
        self.m, self.H, self.S, self.ZT, self.ZC, self.fondo, self.corso = m, H, scarpa, ZT, ZC, fondo, corso
        self.caso = random.Random(seme)
        self.quanti = {m.PE: 0.22, m.PO: 0.05, m.PN: 0.10, m.PC: 0.10}

    def esce(self, z):
        return self.S * (1 - z / self.ZT) if z < self.ZT else 0.0

    # ---- muri
    def parete(self, k, scegli, vani):
        """pelle di una faccia, corso per corso: ogni concio prende il materiale da scegli(x, z). vani = [(x0, x1, z0, z1, fondo)]."""
        m, esce, ZT, caso = self.m, self.esce, self.ZT, self.caso
        telaio, h = quattro(0.0, 0.0, self.H, self.H)[k]
        prima = kit.frame[:]
        kit.frame[:] = telaio
        cima, c = self.ZC - 0.1, self.corso
        n = max(1, round((cima - ZT) / c))
        zz = sorted({round(ZT - c * i, 4) for i in range(80) if ZT - c * i > self.fondo + 0.05} | {self.fondo} | {round(ZT + (cima - ZT) * i / n, 4) for i in range(n + 1)} | {q for v in vani for q in v[2:4]})
        zz = [z for i, z in enumerate(zz) if i == 0 or z - zz[i - 1] > 0.004]
        for r, (za, zb) in enumerate(zip(zz, zz[1:])):
            wa, wb, zm = h + esce(za), h + esce(zb), (za + zb) / 2
            tagli = [x for v in vani if v[2] < zm < v[3] for x in v[:2]]
            xs = sorted({round(-9.25 + 0.5 * i + 0.25 * (r % 2), 3) for i in range(38)} | set(tagli))
            xs = [x for x in xs if abs(x) < wb - 0.12]
            xs = [x for x in xs if x in tagli or all(abs(x - t) > 0.12 for t in tagli)]
            giro, uno = [None] + xs + [None], []
            for a, b in zip(giro, giro[1:]):
                q = ((a if a is not None else -wb) + (b if b is not None else wb)) / 2
                if any(v[0] < q < v[1] and v[2] < zm < v[3] for v in vani):
                    uno.append((a, b, None))
                    continue
                mat = scegli(q, zm)
                if uno and uno[-1][2] == mat and uno[-1][1] == a:
                    uno[-1] = (uno[-1][0], b, mat)
                else:
                    uno.append((a, b, mat))
            for a, b, mat in uno:
                if not mat:
                    continue
                g = lambda x, z, w, s: kit.P(s * w if x is None else x, z, esce(z))
                kit.add(mat, [g(a, za, wa, -1), g(b, za, wa, 1), g(b, zb, wb, 1), g(a, zb, wb, -1)], [[0, 1, 2, 3]])
                x, fine = (a if a is not None else -wb + 0.02), (b if b is not None else wb - 0.02)
                while x < fine - 0.3:                      # conci rosi: qualcuno è rimasto in fuori
                    lungo = min(caso.uniform(0.38, 0.62), fine - x)
                    if zb > 0.1 and caso.random() < self.quanti.get(mat, 0.0):
                        self.concio(mat, x + 0.01, x + lungo - 0.01, za + 0.012, zb - caso.choice((0.012, 0.012, 0.09)), caso.uniform(0.012, 0.030))
                    x += lungo
        for x0, x1, z0, z1, f in vani:                     # spalle dei vani
            for a, b, p, q in ((x0 - 0.02, x0, z0, z1), (x1, x1 + 0.02, z0, z1), (x0, x1, z1, z1 + 0.02), (x0, x1, z0 - 0.02, z0)):
                box(m.MO, a, b, p, q, f - 0.05, esce((z0 + z1) / 2) - 0.004)
            box(m.BU, x0, x1, z0, z1, f - 0.05, f)
        kit.frame[:] = prima
        return telaio

    def concio(self, mat, x0, x1, z0, z1, s):
        """un concio che sporge s dal muro, a scarpa sotto il cordone; smussato sull'orlo."""
        e = 0.012
        v = [kit.P(x, z, self.esce(z) - 0.01) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        v += [kit.P(x, z, self.esce(z) + s) for x, z in ((x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e))]
        kit.add(mat, v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])

    def fondo_lontano(self, k, vani, basso, alto):
        """solo da lontano: un telo liscio dietro la pelle, perché lì le pietre piccole spariscono e si vedrebbe attraverso."""
        telaio, h = quattro(0.0, 0.0, self.H, self.H)[k]
        prima = kit.frame[:]
        kit.frame[:] = telaio
        zz = sorted({self.fondo, self.ZT, self.ZC - 0.1} | {q for v in vani for q in v[2:4]})
        for za, zb in zip(zz, zz[1:]):
            fori = sorted(v[:2] for v in vani if v[2] < (za + zb) / 2 < v[3])
            orli = [None] + [q for v in fori for q in v] + [None]
            for a, b in zip(orli[::2], orli[1::2]):
                q = []
                for x, z, s in ((a, za, -1), (b, za, 1), (b, zb, 1), (a, zb, -1)):
                    q.append(kit.P(s * (h + self.esce(z) - 0.012) if x is None else x, z, self.esce(z) - 0.012))
                scultura.lontano(basso if zb <= self.ZT else alto, q, [[0, 1, 2, 3]])
        for x0, x1, z0, z1, _ in vani:
            if (x1 - x0) * (z1 - z0) < 3.0:
                lontana(self.m.BU, rett(x0, x1, z0, z1), 0, self.esce(z1) - 0.012, False)
        kit.frame[:] = prima

    def giro(self, o=0.0):
        """la pianta sopra il cordone, chiusa in mezzo alla facciata, più larga di o. Gira nel verso di scultura.corsa: il profilo sporge in fuori."""
        h = self.H + o
        return [(s * h, t * h) for s, t in ((0, 1), (1, 1), (1, -1), (-1, -1), (-1, 1), (0, 1))]

    # ---- coronamento
    def mensola(self, x, w, z0, z1, sp, mat=None):
        """mensola coi quarti di tondo: x = asse, w = mezza larghezza, sp = sporgenza."""
        pr = [(-0.05, z0 - 0.08)] + [(sp * math.sin(t), z0 + 0.18 - 0.20 * math.cos(t)) for t in (math.pi / 2 * i / 4 for i in range(1, 5))] + [(sp, z1), (-0.05, z1)]
        wedge(mat or self.m.PR, x - w, x + w, pr)

    def merlo(self, x0, x1, z0, cima, d0, d1, mat=None):
        """pezzo di parapetto con la cima consumata: cima = quota o elenco di quote da sinistra a destra."""
        if not isinstance(cima, (list, tuple)):
            cima = [cima + self.caso.uniform(-0.035, 0.035) for _ in range(max(2, round((x1 - x0) / 0.7) + 1))]
        n = len(cima) - 1
        prisma(mat or self.m.PR, [(x0, z0), (x1, z0)] + [(x0 + (x1 - x0) * i / n, cima[i]) for i in range(n, -1, -1)], d0, d1)

    def linea(self, h, op, oq, cad):
        """il filo del coronamento su una faccia, con le caditoie in fuori: per i cordoni."""
        pl = [(-h - op, op)]
        for x0, x1 in cad:
            pl += [(x0, op), (x0, oq), (x1, oq), (x1, op)]
        return pl + [(h + op, op)]

    def quattro(self):
        """le quattro facce in fila: imposta kit.frame e rende (k, mezzo lato)."""
        prima = kit.frame[:]
        for k, (telaio, h) in enumerate(quattro(0.0, 0.0, self.H, self.H)):
            kit.frame[:] = telaio
            yield k, h
            kit.frame[:] = prima


def terreno(poi):
    """quota del terreno del gioco attorno a un luogo, dal suo terreno.json (Tools/terreno_modello.py): rende una funzione (x, d) -> metri."""
    q = json.load(open(os.path.join(kit.HERE, "..", "Tools", "sorgenti", poi, "terreno.json"), encoding="utf-8"))
    a, h = math.radians(q["verso"]), q["quote"]

    def ter(x, d):
        gx = q["punto"][0] + (x * math.cos(a) - d * math.sin(a)) / q["passo"]
        gz = q["punto"][1] + (-x * math.sin(a) - d * math.cos(a)) / q["passo"]
        i, j = min(max(int(gx), 0), len(h[0]) - 2), min(max(int(gz), 0), len(h) - 2)
        u, v, p, s = gx - i, gz - j, h[j][i], h[j + 1][i + 1]
        return p + (h[j][i + 1] - p) * u + (s - h[j][i + 1]) * v if u >= v else p + (s - h[j + 1][i]) * u + (h[j + 1][i] - p) * v
    return ter


# ---- cose attorno ------------------------------------------------------------------------------------------------------------
def scudo(mat, x, z, w, h, d0, d1):
    """stemma consunto."""
    p = [(x - w, z + h), (x - w, z - h * 0.1), (x - w * 0.7, z - h * 0.6), (x, z - h), (x + w * 0.7, z - h * 0.6), (x + w, z - h * 0.1), (x + w, z + h), (x + w * 0.35, z + h * 0.88), (x, z + h * 1.02), (x - w * 0.35, z + h * 0.88)]
    prisma(mat, p, d0, d1)


def muretto(m, punti, alto, largo, seme, sassi=1.0):
    """muretto di pietrame cementato lungo la spezzata [(x, d)]: fianchi appena inclinati, sassi in fuori, copertina tonda di ciottoli e malta."""
    caso = random.Random(seme)
    linee = {o: scultura.scosta(punti, o) for o in (-largo / 2 - 0.05, largo / 2 + 0.05, -largo / 2, largo / 2, -largo / 2 - 0.03, largo / 2 + 0.03, -largo * 0.3, largo * 0.3, 0.0)}
    for i, ((xa, da), (xb, db)) in enumerate(zip(punti, punti[1:])):
        q = lambda o, j, z: kit.P(linee[o][i + j][0], z, linee[o][i + j][1])
        h = largo / 2
        v = [q(o, j, z) for j in (0, 1) for o, z in ((-h - 0.05, -0.35), (h + 0.05, -0.35), (h, alto - 0.1), (-h, alto - 0.1))]
        kit.add(m.SE, v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        prof = ((-h - 0.03, alto - 0.13), (h + 0.03, alto - 0.13), (h + 0.03, alto - 0.06), (largo * 0.3, alto + 0.01), (0.0, alto + 0.035), (-largo * 0.3, alto + 0.01), (-h - 0.03, alto - 0.06))
        n, v = len(prof), [q(o, j, z) for j in (0, 1) for o, z in prof]
        kit.add(m.CO, v, [list(range(n))[::-1], list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)])
        L = math.hypot(xb - xa, db - da)
        ux, ud = (xb - xa) / L, (db - da) / L
        for lato in (-1, 1):
            for _ in range(int(L * 3.2 * sassi)):
                s, z, r = caso.uniform(0.3, L - 0.3), caso.uniform(0.06, alto - 0.28), caso.uniform(0.07, 0.15)
                o, sp, k = lato * (h + 0.05 * (1 - z / alto)), caso.uniform(0.02, 0.05), 6
                giri = [[(r * f * caso.uniform(0.8, 1.15) * math.cos(2 * math.pi * j / k + 0.4), r * f * 0.72 * caso.uniform(0.8, 1.15) * math.sin(2 * math.pi * j / k + 0.4)) for j in range(k)] for f in (1.0, 0.68)]
                v = [kit.P(xa + ux * (s + a) - ud * (o + lato * w), z + r * 0.5 + b, da + ud * (s + a) + ux * (o + lato * w)) for g, w in zip(giri, (-0.02, sp)) for a, b in g]
                kit.add(m.SE, v, [[j, (j + 1) % k, k + (j + 1) % k, k + j] for j in range(k)] + [list(range(k, 2 * k)), list(range(k))[::-1]])


def cespo(m, x, d, r, h, seme, foglie=150, z0=0.0, scuro=None, chiaro=None):
    """un cespuglio tondo: massa scura e foglie chiare in fuori. Anche un vaso di fiori, con i suoi colori."""
    caso = random.Random(seme)
    n, anelli = 9, []
    for f, g in ((0.62, 0.0), (0.92, 0.30), (0.88, 0.62), (0.52, 0.90)):
        anelli.append([kit.P(x + r * f * caso.uniform(0.86, 1.08) * math.cos(2 * math.pi * i / n), z0 + h * g - 0.03, d + r * f * caso.uniform(0.86, 1.08) * math.sin(2 * math.pi * i / n)) for i in range(n)])
    v = [p for a in anelli for p in a] + [kit.P(x, z0 + h, d)]
    kit.add(scuro or m.VI, v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)] + [[3 * n + i, 3 * n + (i + 1) % n, 4 * n] for i in range(n)] + [list(range(n))[::-1]])
    for _ in range(foglie):
        t, u = caso.uniform(0, 2 * math.pi), caso.uniform(-0.15, 1.0)
        c = math.sqrt(max(0.0, 1 - max(u, 0.0) ** 2))
        px, pz, pd = x + r * c * math.cos(t) * 1.02, z0 + h * (0.12 + 0.88 * max(u, 0.02)), d + r * c * math.sin(t) * 1.02
        l, g = caso.uniform(0.06, 0.12) * (0.7 + r * 0.5), caso.uniform(0, 6.3)
        a, b = (math.cos(g), caso.uniform(0.2, 0.9), math.sin(g)), (-math.sin(g), caso.uniform(-0.4, 0.4), math.cos(g))
        q = [kit.P(px + a[0] * l * i + b[0] * l * j, pz + a[1] * l * i + b[1] * l * j, pd + a[2] * l * i + b[2] * l * j) for i, j in ((1.3, 0), (0, 0.55), (0, -0.55))] + [kit.P(px - a[0] * 0.03, pz - 0.05, pd - a[2] * 0.03)]
        kit.add(chiaro or m.VF, q, [[0, 1, 2], [0, 3, 1], [1, 3, 2], [2, 3, 0]])


def ciotola(m, x, d, r, seme):
    """ciotola di terracotta coi fiori rossi."""
    kit.lathe(m.TE, x, d, 0.0, [(-0.05, r * 0.34), (0.05, r * 0.42), (0.22, r * 0.86), (0.37, r), (0.42, r * 1.04), (0.42, r * 0.9), (0.33, r * 0.85)], seg=14)
    cespo(m, x, d, r * 0.95, 0.30, seme, 90, 0.33, m.RS, m.RF)


def masso(mat, x, d, z, r, seme, alto=0.55, m=9):
    """roccia bassa e irregolare che affiora."""
    caso, giri, giro = random.Random(seme), [], random.Random(seme).uniform(0, 3)
    for f, h in ((1.15, -0.35), (1.0, 0.0), (0.82, alto * 0.7), (0.42, alto)):
        giri += [kit.P(x + r * f * caso.uniform(0.74, 1.12) * math.cos(giro + 2 * math.pi * i / m), z + r * (h + caso.uniform(-0.05, 0.05)), d + r * f * caso.uniform(0.72, 1.1) * math.sin(giro + 2 * math.pi * i / m)) for i in range(m)]
    kit.add(mat, giri, [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(3) for i in range(m)] + [list(range(3 * m, 4 * m)), list(range(m))[::-1]])


def solo_urto(f):
    """aggiunge pezzi alle sole collisioni."""
    vero, scultura._COLL["add"] = scultura._COLL["add"], lambda *a: None
    scultura._COLL["on"] = True
    f()
    scultura._COLL["add"], scultura._COLL["on"] = vero, False


def tronco(mat, a, za, b, zb):
    """tronco di piramide quadrato, mezzi lati a e b."""
    r = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    v = [kit.P(s * w, z, t * w) for w, z in ((a, za), (b, zb)) for s, t in r]
    kit.add(mat, v, [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)])
