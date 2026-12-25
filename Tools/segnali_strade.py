#!/usr/bin/env python3
"""
Segnaletica delle strade fra i paesi -> segnali_strade.json (stessi campi dei paesi, ma in coordinate di gioco).

    python3 Tools/segnali_strade.py                          # da rilanciare dopo genera_minimappa.py o bordi_strade.py
    python3 Tools/guarda_segnali.py strade <x> <z> <metri> <file.png>       # per guardare dove cadono

  segnali   [{k, p: [x, z, gradi, 0, altezza del centro, ...]}]   il punto è quello del palo. Oltre ai segnali di segnali.json e ai
            pannelli scritti ("=stile|altezza|testo"): "delineatore" e "cono", che il gioco costruisce
  terra     [{k, p: [x, z, gradi, largo, lungo, ...]}]            come in segnali_minori.py
  linee     [x, z, gradi, larghezza della corsia, 1 = stop, ...]  dove il traffico si ferma ai bivi

Regole del Codice della strada applicate alle strade del gioco: curve strette (cartello, frecce bianche e nere, riga continua, divieto
di sorpasso), bivi (stop e precedenza, preavvisi, direzioni con i chilometri veri), passaggi a livello, limiti all'uscita e all'arrivo
nei paesi, svincoli, ponti bassi, salite, chilometri, delineatori, luoghi da visitare e qualche cantiere sul ciglio.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bordi_strade import Rilievo  # noqa: E402
from rete_paesi import RES, Paesi  # noqa: E402
from segnali_minori import TERRA, alto_segno, pannelli  # noqa: E402

RAMPA = {"ferrovia": 120.0, "strada": 100.0}                   # salite dei ponti: Ferrovia.Rampa e Superstrada.Rampa
LUOGHI = {"masseria_li_ragni": "MASSERIA LI RAGNI", "portoselvaggio": "PORTO SELVAGGIO", "punta_palascia": "PUNTA PALASCIA",
          "castro_zinzulusa": "GROTTA ZINZULUSA", "cava_tufo": "CAVA DI PIETRA", "galatina_cementificio": "CEMENTIFICIO"}


class Strada:
    def __init__(self, r, p, larga, genere):
        self.r, self.p, self.larga, self.genere, self.id = r, p, larga, genere, r["id"]
        self.s = [0.0]
        for a, b in zip(p, p[1:]):
            self.s.append(self.s[-1] + math.dist(a, b))
        self.L = self.s[-1]
        q = r.get("ponti") or []
        self.ponti = [(q[i] - q[i + 1] - RAMPA["strada"], q[i] + q[i + 1] + RAMPA["strada"]) for i in range(0, len(q), 2)]
        q = r.get("bordi") or []
        self.guard = [tuple(q[i:i + 4]) for i in range(0, len(q), 4) if q[i + 1] > 1.5]

    def a(self, s):
        """Punto e direzione (verso i metri crescenti) a s metri dall'inizio."""
        s = max(0.0, min(self.L, s))
        i = next((i for i in range(1, len(self.s)) if self.s[i] >= s), len(self.s) - 1)
        a, b = self.p[i - 1], self.p[i]
        L = self.s[i] - self.s[i - 1] or 1
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        t = s - self.s[i - 1]
        return (a[0] + u[0] * t, a[1] + u[1] * t), u

    def su_ponte(self, s, oltre=0):
        return any(a - oltre < s < b + oltre for a, b in self.ponti)

    def verso(self, s, passo=15.0):
        """Direzione media attorno a s: le linee sono a pezzetti."""
        a, b = self.a(s - passo)[0], self.a(s + passo)[0]
        L = math.dist(a, b) or 1
        return (b[0] - a[0]) / L, (b[1] - a[1]) / L


class Posa:
    def __init__(self, strade, binari):
        self.segnali, self.terra, self.linee, self.pali, self.occupato = {}, {}, [], [], {}
        self.griglia, self.gpali = {}, {}
        for st in strade + binari:
            for a, b in zip(st.p, st.p[1:]):
                for k in {(int(x // 40), int(y // 40)) for t in range(int(math.dist(a, b) // 20) + 2)
                          for x, y in [(a[0] + (b[0] - a[0]) * min(1, t * 20 / (math.dist(a, b) or 1)), a[1] + (b[1] - a[1]) * min(1, t * 20 / (math.dist(a, b) or 1)))]}:
                    self.griglia.setdefault(k, []).append((a, b, st))

    def su_strada(self, p, oltre=0.3, tranne=None):
        c = (int(p[0] // 40), int(p[1] // 40))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for a, b, st in self.griglia.get((c[0] + dx, c[1] + dy), ()):
                    if st is not tranne and distanza(p, a, b) < st.larga / 2 + oltre:
                        return st
        return None

    def cartello(self, st, s, senso, tipi, fuori=1.0, base=1.6, sinistra=False, salto=(0, 8, -8, 16, -16)):
        """Un palo con uno o più segnali (dal basso in alto) a destra di chi va nel verso 'senso' (1 = metri crescenti)."""
        for d in salto:
            x = s + d
            if not 2 < x < st.L - 2 or st.su_ponte(x, 2):
                continue
            p, u = st.a(x)
            u = st.verso(x)
            u = (u[0] * senso, u[1] * senso)
            k = -1 if sinistra else 1
            q = (p[0] + u[1] * (st.larga / 2 + fuori) * k, p[1] - u[0] * (st.larga / 2 + fuori) * k)
            if self.su_strada(q, 0.4) or any(math.dist(q, o) < 3.0 for o in self.pali):
                continue
            self.pali.append(q)
            self.esatti(q, u, tipi, base)
            return q
        return None

    def esatti(self, q, u, tipi, base):
        g = round(math.degrees(math.atan2(*u)) % 360, 1)
        for t in tipi:
            alto = alto_segno(t) if t not in ("delineatore", "cono") else 0
            self.segnali.setdefault(t, []).extend([round(q[0], 2), round(q[1], 2), g, 0, round(base + alto / 2, 2)])
            base += alto + 0.03

    def vernice(self, k, st, s, senso, dx, largo=None, lungo=None):
        if not 1 < s < st.L - 1 or st.su_ponte(s, 3):
            return
        p, _ = st.a(s)
        u = st.verso(s, 4)
        u = (u[0] * senso, u[1] * senso)
        if largo is None:
            largo, lungo = TERRA[k]["l"], TERRA[k]["h"]
        self.terra.setdefault(k, []).extend([round(p[0] + u[1] * dx, 2), round(p[1] - u[0] * dx, 2), round(math.degrees(math.atan2(*u)) % 360, 1),
                                             round(largo, 2), round(lungo, 2)])

    def riga(self, k, a, b, largo):
        L = math.dist(a, b)
        if L > 0.05:
            self.terra.setdefault(k, []).extend([round((a[0] + b[0]) / 2, 2), round((a[1] + b[1]) / 2, 2),
                                                 round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360, 1), round(largo, 2), round(L, 2)])

    def continua(self, st, da, a, dx=0.0, colore="bianco", largo=0.15, passo=6.0):
        """Riga continua lungo la strada, a dx metri dall'asse."""
        def pt(s):
            p, u = st.a(s)[0], st.verso(s, 3)
            return p[0] + u[1] * dx, p[1] - u[0] * dx
        s = max(1.0, da)
        while s < min(a, st.L - 1):
            t = min(s + passo, a, st.L - 1)
            if not st.su_ponte(s, 2) and not st.su_ponte(t, 2) and not self.incrocio(st, (s + t) / 2):
                self.riga(colore, pt(s), pt(t), largo)
            s += passo

    def pali_vicini(self, q):
        if not self.gpali:
            for o in self.pali:
                self.gpali.setdefault((int(o[0] // 5), int(o[1] // 5)), []).append(o)
        c = (int(q[0] // 5), int(q[1] // 5))
        return [o for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o in self.gpali.get((c[0] + dx, c[1] + dy), ())]

    def incrocio(self, st, s):
        return any(abs(s - x) < 9 for x in self.occupato.get(id(st), ()))


def distanza(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy or 1)))
    return math.dist(p, (a[0] + vx * t, a[1] + vy * t))


def angolo(a, b):
    return math.degrees(math.atan2(a[1] * b[0] - a[0] * b[1], a[0] * b[0] + a[1] * b[1]))


def curve(st):
    """Curve strette: [(inizio, fine, raggio, 1 = a destra per chi va nel verso dei metri)]"""
    passo, fuori, qui = 6.0, [], None
    n = int(st.L // passo)
    dire = [st.verso(i * passo, 9.0) for i in range(n + 1)]
    for i in range(2, n - 2):
        g = angolo(dire[i - 2], dire[i + 2])                    # gradi in 24 m
        r = 4 * passo / max(math.radians(abs(g)), 1e-4)
        lato = 1 if g > 0 else -1
        if r < 170:
            if qui and qui[3] == lato and i * passo - qui[1] < 25:
                qui[1], qui[2] = i * passo, min(qui[2], r)
            else:
                if qui:
                    fuori.append(tuple(qui))
                qui = [i * passo, i * passo, r, lato]
    if qui:
        fuori.append(tuple(qui))
    return [c for c in fuori if (c[1] - c[0] + 12) / c[2] > math.radians(24)]   # solo se gira davvero


def main():
    P = Paesi()
    caso = random.Random(7)
    strade, sterrate, veloci = [], [], []
    for r, p in P.pezzi:
        tipo, genere = r.get("tipo") or "", P.genere.get(r["id"])
        st = Strada(r, p, 6 if tipo == "rampa" else 9 if tipo == "raccordo" else P.larga[r["id"]], tipo or genere)
        (sterrate if st.genere == "sterrata" else veloci if st.genere == "superstrada" else strade).append(st)
    binari = [Strada(r, [tuple(r["points"][i:i + 2]) for i in range(0, len(r["points"]), 2)], 3.2, "ferrovia") for r in P.strade if P.genere.get(r["id"]) == "ferrovia"]
    X = Posa(strade + sterrate + veloci, binari)
    normali = [s for s in strade if s.genere != "rampa"]
    pezzo = {id(r): i for i, (r, _) in enumerate(P.pezzi)}
    nodo = lambda st, s: (pezzo[id(st.r)], min(range(len(st.p)), key=lambda j: abs(st.s[j] - s)))
    fuori_paese = lambda p, m=0: P.paese_di(p, m) is None

    # ---- bivi: chi finisce su un'altra strada si ferma, chi tira dritto ha la precedenza
    peso = {"statale": 4, "provinciale": 3, "raccordo": 3, "litoranea": 2}
    bivi = []                                                  # (strada, metri, altra, metri nell'altra, finisce)
    for i, a in enumerate(normali):
        for b in normali[i + 1:]:
            for ja, pa in enumerate(a.p):
                for jb, pb in enumerate(b.p):
                    if abs(pa[0] - pb[0]) < 0.05 and abs(pa[1] - pb[1]) < 0.05:
                        capo_a, capo_b = ja in (0, len(a.p) - 1), jb in (0, len(b.p) - 1)
                        if capo_a and capo_b:
                            continue                           # la stessa strada che continua
                        X.occupato.setdefault(id(a), []).append(a.s[ja])
                        X.occupato.setdefault(id(b), []).append(b.s[jb])
                        minore = capo_a or (not capo_b and (peso[a.genere], a.larga, a.L) < (peso[b.genere], b.larga, b.L))
                        m, sm, g, sg = (a, a.s[ja], b, b.s[jb]) if minore else (b, b.s[jb], a, a.s[ja])
                        bivi.append((m, sm, g, sg))
    def arrivi(st, s):
        """I versi in cui si arriva a s: 1 da prima, -1 da dopo."""
        return ([1] if s > 40 else []) + ([-1] if st.L - s > 40 else [])

    for m, sm, g, sg in bivi:
        incrocio = m.a(sm)[0]
        X.occupato.setdefault(id(m), [])
        for senso in arrivi(m, sm):
            s = sm - senso * (g.larga / 2 + 1.6)
            stop = m.genere != "raccordo"
            X.cartello(m, s, senso, ["stop" if stop else "precedenza"], base=2.0, salto=(0, 1, -1, 2, -2, 4, -4))
            p, _ = m.a(s)
            u = m.verso(s, 5)
            u = (u[0] * senso, u[1] * senso)
            corsia = m.larga / 2 - 0.6
            c = (p[0] + u[1] * m.larga / 4, p[1] - u[0] * m.larga / 4)
            X.linee += [round(c[0], 2), round(c[1], 2), round(math.degrees(math.atan2(*u)) % 360, 1), round(corsia, 2), 1 if stop else 0]
            if stop:
                X.vernice("bianco", m, s, senso, m.larga / 4, corsia, 0.5)
                X.vernice("stop", m, s - senso * 3, senso, m.larga / 4)
            else:
                X.vernice("triangolo", m, s - senso * 5, senso, m.larga / 4)
            X.cartello(m, sm - senso * 130, senso, ["=bianco|0.09|[STOP 100 m]", "precedenza"] if stop else ["precedenza"])
            X.cartello(m, sm - senso * 210, senso, ["limite_50"])
            X.continua(m, min(s, s - senso * 45), max(s, s - senso * 45))
        for senso in arrivi(g, sg):
            X.cartello(g, sg - senso * 140, senso, ["incrocio_strada"])
            X.cartello(g, sg - senso * 95, senso, ["no_sorpasso"])
            X.cartello(g, sg + senso * 22, senso, ["diritto_precedenza"])
            a = sorted((sg - senso * (m.larga / 2 + 3), sg - senso * 60))
            X.continua(g, *a)
        # direzioni con i chilometri: per ogni braccio i paesi che si raggiungono prima di là
        bracci = [(st, s, v) for st, s in ((m, sm), (g, sg)) for v in (1, -1) if (st.L - s if v > 0 else s) > 40]
        mete = {}
        nodi = {nodo(m, sm), nodo(g, sg)}
        for b in bracci:
            st, s, v = b
            n = nodo(st, s)
            mete[id(b)] = P.distanze((n[0], n[1] + v), nodi)
        for st, s, v in bracci:                                # chi arriva da questo braccio va nel verso opposto
            u = st.verso(s + v * 12, 6)
            u = (-u[0] * v, -u[1] * v)
            righe = []
            for b in bracci:
                if b[0] is st and b[2] == v and b[1] == s:
                    continue
                w = b[0].verso(b[1] + b[2] * 12, 6)
                a = angolo(u, (w[0] * b[2], w[1] * b[2]))
                mio = {k: d for k, d in mete[id(b)].items() if k in P.t and d <= min(x.get(k, 1e18) for x in mete.values()) + 1}
                f = "↑" if abs(a) < 40 else "→" if a > 0 else "←"
                for k in P.scelti(mio, 2):
                    righe.append((f, "blu", f"{P.nome(k)} {P.km(incrocio, k)}"))
            righe.sort(key=lambda r: "↑←→".index(r[0]))
            if righe:
                t = pannelli([(c, f"{t} →" if f == "→" else f"{f} {t}") for f, c, t in righe], 0.16)
                X.cartello(st, s + v * 55, -v, t[::-1], fuori=1.9, base=1.5)
    X.bivi = [(m.a(sm)[0]) for m, sm, _, _ in bivi]

    # ---- passaggi a livello: preavviso, tacche (tre, due, una) e scritta a terra
    pl = 0
    for r in P.strade:
        q = r.get("incroci") or []
        for i in range(0, len(q), 7):
            p = (q[i], q[i + 1])
            if q[i + 6] < 1:
                continue
            for st in normali:
                k = min(range(len(st.p) - 1), key=lambda j: distanza(p, st.p[j], st.p[j + 1]))
                if distanza(p, st.p[k], st.p[k + 1]) > 2:
                    continue
                s = st.s[k] + math.dist(st.p[k], p)
                pl += 1
                X.occupato.setdefault(id(st), []).append(s)
                for senso in (1, -1):
                    for metri, t in ((130, "pl_tacche_3"), (88, "pl_tacche_2"), (46, "pl_tacche_1")):
                        X.cartello(st, s - senso * metri, senso, [t] + (["pl_barriere" if q[i + 6] > 1.5 else "pl_libero"] if metri == 130 else []), base=1.0, salto=(0, 4, -4))
                    X.cartello(st, s - senso * 170, senso, ["limite_50"])
                    X.vernice("pl", st, s - senso * 30, senso, st.larga / 4)
                    a = sorted((s - senso * 9, s - senso * 60))
                    X.continua(st, *a)

    # ---- uscita e arrivo nei paesi
    for st in normali:
        lento = 70 if st.genere == "litoranea" or st.larga < 9 else 90
        for capo, senso in ((0.0, 1), (st.L, -1)):
            if not P.paese_di(st.a(capo)[0]) or st.genere == "raccordo":
                continue
            X.cartello(st, capo + senso * 45, senso, [f"limite_{lento}"])
            X.cartello(st, capo + senso * 260, -senso, ["limite_70"])
            X.vernice("limite_70", st, capo + senso * 240, -senso, st.larga / 4)
            X.cartello(st, capo + senso * 110, -senso, ["limite_50"])
            X.vernice("limite_50", st, capo + senso * 95, -senso, st.larga / 4)
            X.vernice("rallentare", st, capo + senso * 150, -senso, st.larga / 4)

    # ---- curve strette
    nc = 0
    for st in normali:
        cc = curve(st)
        for i, (a, b, r, lato) in enumerate(cc):
            if st.su_ponte((a + b) / 2, 30):
                continue
            nc += 1
            for senso in (1, -1):
                inizio = a if senso > 0 else b
                destra = lato * senso > 0
                vicina = cc[i + senso] if 0 <= i + senso < len(cc) else None
                doppia = vicina and vicina[3] != lato and (vicina[0] - b if senso > 0 else a - vicina[1]) < 110
                prima = cc[i - senso] if 0 <= i - senso < len(cc) else None
                if prima and (a - prima[1] if senso > 0 else prima[0] - b) < 110:
                    continue                                   # già annunciata dal cartello di prima
                tipi = [("curve_" if doppia else "curva_") + ("destra" if destra else "sinistra")]
                if r < 75:
                    tipi.insert(0, "limite_40" if r < 50 else "limite_50")
                X.cartello(st, inizio - senso * 105, senso, tipi)
                if r < 100 and st.larga >= 8:
                    X.cartello(st, inizio - senso * 65, senso, ["no_sorpasso"])
                    fine = b if senso > 0 else a
                    X.cartello(st, fine + senso * 60, senso, ["fine_sorpasso"])
                for k in (1, 2):                                # frecce di rientro prima della riga continua
                    X.vernice("freccia_rientro", st, inizio - senso * (35 + 30 * k), senso, 0.0)
            X.continua(st, a - 35, b + 35)
            if r < 95:                                          # frecce bianche e nere sul lato di fuori
                passo = 11 if r < 60 else 16
                s = a - 4
                while s <= b + 4:
                    for senso in (1, -1):
                        freccia = "destra" if lato * senso > 0 else "sinistra"
                        p, u = st.a(s)[0], st.verso(s, 6)
                        k = st.larga / 2 + 1.25 + (0.02 if senso > 0 else 0)
                        q = (p[0] - u[1] * k * lato, p[1] + u[0] * k * lato)
                        if not X.su_strada(q, 0.4) and not X.incrocio(st, s) and not st.su_ponte(s):
                            v = (u[0] * senso, u[1] * senso)
                            z = math.radians(25) * (1 if lato * senso > 0 else -1)   # girate un po' verso la strada
                            v = (v[0] * math.cos(z) - v[1] * math.sin(z), v[0] * math.sin(z) + v[1] * math.cos(z))
                            X.esatti((q[0] - v[0] * 0.17, q[1] - v[1] * 0.17), v, [f"curva_modulo_{freccia}"], 0.9)
                    s += passo

    # ---- raccordi e rampe degli svincoli
    for st in strade:
        if st.genere != "rampa":
            continue
        # il traffico va nel verso dei punti: se comincia sulla superstrada è un'uscita, se no un ingresso
        dal_vivo = min(distanza(st.p[0], a, b) for v in veloci if v.id == st.id for a, b in zip(v.p, v.p[1:]))
        uscita = dal_vivo < 14
        if uscita:
            X.cartello(st, 45, 1, ["curva_destra", "limite_40"])
            s = st.L - 6
            X.cartello(st, s, 1, ["precedenza"], base=2.0, salto=(0, -2, -4, -6))
            X.vernice("triangolo", st, s - 5, 1, 0)
            for lato in (False, True):                         # chi entrerebbe contromano dal raccordo
                X.cartello(st, st.L - 12, -1, ["divieto_accesso"], sinistra=lato, base=1.8, salto=(0, -2, -4))
            X.vernice("freccia_dritto", st, st.L - 45, 1, 0)
        else:
            X.cartello(st, 12, 1, ["senso_unico"], salto=(0, 3, 6))
            X.vernice("freccia_dritto", st, 30, 1, 0)
            X.cartello(st, st.L - 45, 1, ["confluenza"])
            X.cartello(st, st.L - 12, 1, ["precedenza"], base=2.0, salto=(0, -2, -4, -6))
            for lato in (False, True):
                X.cartello(st, st.L - 22, -1, ["divieto_accesso"], sinistra=lato, base=1.8, salto=(0, -3, -6))

    # ---- superstrade: limiti, controllo della velocità, animali, chilometri
    for st in veloci:
        for senso in (1, -1):
            s0 = [600, 3600, 6600, 9600, 12600]
            for k, s in enumerate(s0):
                s = s if senso > 0 else st.L - s
                X.cartello(st, s, senso, ["limite_110" if k % 2 == 0 else "limite_90"], fuori=2.2, salto=(0, 40, -40, 80, -80, 160))
            for k, t in enumerate((["velox", "limite_110"], ["animali_selvatici", "=bianco|0.09|[per 3 km]"], ["vento"], ["sdrucciolevole", "=bianco|0.09|[IN CASO DI PIOGGIA]"])):
                s = st.L * (0.18 + 0.21 * k)
                X.cartello(st, s if senso > 0 else st.L - s, senso, t[::-1], fuori=2.2, salto=(0, 40, -40, 80, -80, 160))

    # ---- sotto i ponti bassi (binari e strade che passano sopra): altezza massima
    for sopra in binari + normali + veloci:
        q = sopra.r.get("rialzi") or sopra.r.get("ponti") or []
        for i in range(0, len(q), 2):
            c = sopra.a(q[i])[0]
            for st in normali:
                if st is sopra or st.su_ponte(0):
                    continue
                k = min(range(len(st.p) - 1), key=lambda j: distanza(c, st.p[j], st.p[j + 1]))
                if distanza(c, st.p[k], st.p[k + 1]) < 3:
                    s = st.s[k] + math.dist(st.p[k], c)
                    for senso in (1, -1):
                        X.cartello(st, s - senso * 75, senso, ["altezza_40"])

    # ---- luoghi fuori dai paesi: frecce marroni
    for poi in P.w["pois"]:
        if poi["id"] in LUOGHI:
            c = P.pro.gioco(poi["lat"], poi["lon"])
            o = poi.get("offset") or {}
            c = (c[0] + o.get("x", 0), c[1] + o.get("y", 0))
            st = min(normali, key=lambda t: min(distanza(c, a, b) for a, b in zip(t.p, t.p[1:])))
            k = min(range(len(st.p) - 1), key=lambda j: distanza(c, st.p[j], st.p[j + 1]))
            d = distanza(c, st.p[k], st.p[k + 1])
            if d > 900 or not fuori_paese(st.p[k]):
                continue
            s = st.s[k] + 1
            q, u = st.a(s)
            destra = (c[0] - q[0]) * u[1] - (c[1] - q[1]) * u[0] > 0
            for senso in (1, -1):
                f = destra == (senso > 0)
                t = f"{LUOGHI[poi['id']]} →" if f else f"← {LUOGHI[poi['id']]}"
                X.cartello(st, s - senso * 60, senso, [f"=marrone|0.16|[{t}]"], fuori=1.9, base=1.8)

    # ---- avvisi sparsi: dove hanno senso (pendenze vere, costa a picco, campagna)
    ril = Rilievo()
    q = lambda st, s: ril(*st.a(s)[0])
    for st in normali:
        if st.genere == "raccordo":
            continue
        s, ultimo = 300.0, -1e9
        while s < st.L - 300:
            pend = (q(st, s + 90) - q(st, s)) / 90 * 100
            if abs(pend) > 6 and s - ultimo > 700 and not st.su_ponte(s, 100):
                su = pend > 0
                g = min(12, round(abs(pend)))
                X.cartello(st, s - 40, 1, [f"=bianco|0.1|[{g}%]", "salita" if su else "discesa"])
                X.cartello(st, s + 130, -1, [f"=bianco|0.1|[{g}%]", "discesa" if su else "salita"])
                ultimo = s
            s += 45
        gen = ["animali", "banchina", "strada_deformata", "animali_selvatici", "sdrucciolevole", "pericolo_bici"]
        if st.id == "litoranea":
            gen = ["caduta_massi", "vento", "banchina", "caduta_massi", "pericolo_bici"]
        elif st.id.startswith("litoranea"):
            gen = ["pericolo_pedoni", "vento", "pericolo_bici", "banchina"]
        s = 420 + caso.random() * 300
        while s < st.L - 420:
            X.cartello(st, s, caso.choice((1, -1)), [gen[caso.randrange(len(gen))]], salto=(0, 25, -25, 50))
            s += 900 + caso.random() * 500
    for st in sterrate:
        for senso, s in ((1, 25), (-1, st.L - 25)):
            X.cartello(st, s, senso, ["limite_30", "strada_deformata"])

    # ---- cantieri sul ciglio: cartelli gialli, barriera e coni; la carreggiata resta libera
    fatti, dritte = 0, [st for st in normali if st.genere in ("provinciale", "statale") and st.L > 2200]
    caso.shuffle(dritte)
    for st in dritte:
        if fatti >= 5:
            break
        for _ in range(20):
            s = 500 + caso.random() * (st.L - 1000)
            if any(c[0] - 140 < s < c[1] + 140 for c in curve(st)) or st.su_ponte(s, 150) or any(abs(s - x) < 200 for x in X.occupato.get(id(st), [])):
                continue
            if X.cartello(st, s - 95, 1, ["lavori"], salto=(0, 5, -5)) and X.cartello(st, s - 62, 1, ["strettoia_lavori"], salto=(0, 5, -5)):
                X.cartello(st, s - 32, 1, ["limite_30"], salto=(0, 4, -4))
                p, u = st.a(s)[0], st.verso(s)
                k = st.larga / 2 + 0.75
                X.esatti((p[0] + u[1] * k, p[1] - u[0] * k), u, ["barriera", "passa_sinistra"], 0.75)
                for i in range(1, 9):
                    p, u = st.a(s + i * 4)[0], st.verso(s + i * 4)
                    k = st.larga / 2 + 0.15
                    X.esatti((p[0] + u[1] * k, p[1] - u[0] * k), u, ["cono"], 0)
                X.cartello(st, s + 50, 1, ["fine_divieti"], salto=(0, 5, -5))
                fatti += 1
                break

    # ---- chilometri veri: la mappa è accorciata, quindi le targhe sono più fitte del vero
    sigla = {"ss275": "SS 275", "ss16": "SS 16", "ss101": "SS 101", "ss274": "SS 274"}
    conta = {}
    for st in veloci + normali:
        if st.genere == "raccordo":
            continue
        fatto = conta.get(st.id, 0.0)
        s, prec = 0.0, P.pro.metri(*P.pro.vero(*st.a(0)[0]))
        while s < st.L:
            s += 20
            ora = P.pro.metri(*P.pro.vero(*st.a(min(s, st.L))[0]))
            nuovo = fatto + math.dist(prec, ora) / 1000
            if int(nuovo) > int(fatto) and 30 < s < st.L - 30:
                nome = sigla.get(st.id, "SP")
                X.cartello(st, s, 1, pannelli([("blu" if nome != "SP" else "bianco", f"km {int(nuovo)}"), ("blu" if nome != "SP" else "bianco", nome)], 0.11), fuori=2.2 if st in veloci else 1.1, base=0.7)
            fatto, prec = nuovo, ora
        conta[st.id] = fatto

    # ---- delineatori: ogni 50 m ai due lati, più fitti in curva; dove c'è il guard-rail no
    for st in normali:
        cc = curve(st)
        s = 25.0
        while s < st.L - 10:
            stretta = any(a - 15 < s < b + 15 for a, b, _, _ in cc)
            if not st.su_ponte(s, 0) and not X.incrocio(st, s):
                p, u = st.a(s)[0], st.verso(s)
                for lato in (1, -1):
                    if any(g[0] == lato and g[2] - 2 < s < g[3] + 2 for g in st.guard):
                        continue
                    k = (st.larga / 2 + 0.75) * lato
                    q = (p[0] + u[1] * k, p[1] - u[0] * k)
                    if not X.su_strada(q, 0.5) and all(math.dist(q, o) > 1.2 for o in X.pali_vicini(q)):
                        X.esatti(q, (u[0] * lato, u[1] * lato), ["delineatore"], 0)
            s += 16 if stretta else 50

    out = {"segnali": [{"k": k, "p": p} for k, p in sorted(X.segnali.items())], "terra": [{"k": k, "p": p} for k, p in sorted(X.terra.items())], "linee": X.linee}
    json.dump(out, open(os.path.join(RES, "segnali_strade.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{len(bivi)} bivi, {pl} passaggi a livello, {nc} curve, {fatti} cantieri; "
          f"{sum(len(s['p']) // 5 for s in out['segnali'])} segnali {({k: len(p) // 5 for k, p in X.segnali.items() if k[0] != '='})}, "
          f"{sum(len(p) // 5 for k, p in X.segnali.items() if k[0] == '=')} scritte, {sum(len(p) // 5 for p in X.terra.values())} disegni a terra")
    return X, strade + sterrate + veloci, binari


if __name__ == "__main__":
    main()
