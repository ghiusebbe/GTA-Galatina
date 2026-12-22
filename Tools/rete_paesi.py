"""
Le strade fra i paesi come rete, per i segnali di direzione: da ogni porta di un paese quali altri paesi si raggiungono e
quanto distano davvero. La usano segnali_minori.py (dentro i paesi) e segnali_strade.py (fuori).
"""
import heapq
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zona  # noqa: E402
from proiezione import Proiezione  # noqa: E402

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento")
# quanto un paese "chiama" sui cartelli: a parità di strada si scrivono prima i più importanti
PESO = {"lecce": 5, "gallipoli": 4, "otranto": 4, "maglie": 3, "leuca": 3, "galatina": 3, "nardo": 3, "casarano": 3, "tricase": 2}
CORTI = {"torresangiovanni": "TORRE S. GIOVANNI", "leuca": "S. M. DI LEUCA", "corigliano": "CORIGLIANO", "sogliano": "SOGLIANO", "sancataldo": "S. CATALDO",
         "santamaria": "S. MARIA AL BAGNO"}


class Paesi:
    def __init__(self):
        leggi = lambda f: json.load(open(os.path.join(RES, f), encoding="utf-8"))
        self.w, self.strade = leggi("world.json"), leggi("strade.json")["roads"]
        self.pro = Proiezione(self.w)
        self.t = {t["id"]: t for t in self.w["towns"]}
        self.centro = {k: self.pro.gioco(t["lat"], t["lon"]) for k, t in self.t.items()}
        self.larga = {r["id"]: r.get("width", 9) for r in self.w["roads"]}
        self.genere = {r["id"]: r.get("kind", "") for r in self.w["roads"]}
        self.pezzi = []                     # (voce di strade.json, punti)
        for r in self.strade:
            if self.genere.get(r["id"]) != "ferrovia":
                self.pezzi.append((r, [tuple(r["points"][i:i + 2]) for i in range(0, len(r["points"]), 2)]))
        self._rete()

    def nome(self, paese):
        return CORTI.get(paese, self.t[paese]["name"].upper().split(" D'")[0])

    def paese_di(self, p, oltre=45.0):
        """Il paese in cui cade un punto (o che gli sta entro 'oltre' metri)."""
        k = min(self.t, key=lambda k: zona.fuori(self.t[k], p[0] - self.centro[k][0], p[1] - self.centro[k][1]))
        return k if zona.fuori(self.t[k], p[0] - self.centro[k][0], p[1] - self.centro[k][1]) < oltre else None

    def _rete(self):
        g = self.g = {}
        lega = lambda a, b, m: (g.setdefault(a, []).append((b, m)), g.setdefault(b, []).append((a, m)))
        celle = {}
        for i, (r, p) in enumerate(self.pezzi):
            for j, q in enumerate(p):
                celle.setdefault((int(q[0] // 50), int(q[1] // 50)), []).append((i, j))
                if j:
                    lega((i, j - 1), (i, j), math.dist(p[j - 1], q))
        self.capi = {}                      # (pezzo, vertice) -> paese
        for i, (r, p) in enumerate(self.pezzi):
            for j in (0, len(p) - 1):
                k = self.paese_di(p[j]) if r.get("tipo") != "rampa" else None
                if k:
                    self.capi[(i, j)] = k
                    lega((i, j), k, self.t[k]["radius"])
                c = (int(p[j][0] // 50), int(p[j][1] // 50))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for u in celle.get((c[0] + dx, c[1] + dy), ()):
                            m = math.dist(self.pezzi[u[0]][1][u[1]], p[j])
                            if u[0] != i and m < (45 if r.get("tipo") else 2):
                                lega((i, j), u, m + 1)
        for i, (r, p) in enumerate(self.pezzi):     # incroci a raso: stesso vertice
            for j in range(1, len(p) - 1):
                for u in celle[(int(p[j][0] // 50), int(p[j][1] // 50))]:
                    if u[0] > i and math.dist(self.pezzi[u[0]][1][u[1]], p[j]) < 0.05:
                        lega((i, j), u, 0.1)

    def distanze(self, da, vietati=()):
        """Metri di gioco da un nodo a tutti gli altri, senza passare per i nodi vietati."""
        d, coda = {da: 0.0}, [(0.0, 0, da)]
        n = 0
        while coda:
            m, _, v = heapq.heappop(coda)
            if m > d[v]:
                continue
            for u, l in self.g.get(v, ()):
                if u not in vietati and m + l < d.get(u, 1e18):
                    d[u] = m + l
                    n += 1
                    heapq.heappush(coda, (m + l, n, u))
        return d

    def km(self, p, paese):
        """Chilometri veri, per strada, da un punto della mappa al centro di un paese."""
        a, b = self.pro.metri(*self.pro.vero(*p)), self.pro.metri(self.t[paese]["lat"], self.t[paese]["lon"])
        return max(1, round(math.dist(a, b) * 1.2 / 1000))

    def scelti(self, metri, quanti=3):
        """Da {paese: metri di gioco} i nomi da scrivere: il più vicino, poi i più importanti."""
        if not metri:
            return []
        primo = min(metri, key=metri.get)
        altri = sorted((k for k in metri if k != primo), key=lambda k: -PESO.get(k, 1) * 4000 / (metri[k] + 4000))
        return [primo] + altri[:quanti - 1]

    def porte(self, paese):
        """Le uscite del paese: [(punto, verso di chi esce, id della strada, {paese raggiunto di là prima che da altre porte: metri})]"""
        qui = [(n, self.pezzi[n[0]]) for n, k in self.capi.items() if k == paese]
        dist = {n: self.distanze(n, {paese}) for n, _ in qui}
        fuori = []
        for n, (r, p) in qui:
            a, b = (p[0], p[1]) if n[1] == 0 else (p[-1], p[-2])
            L = math.dist(a, b)
            mete = {k: dist[n][k] for k in self.t if k != paese and k in dist[n] and dist[n][k] <= min(d.get(k, 1e18) for d in dist.values()) + 1}
            fuori.append((a, ((b[0] - a[0]) / L, (b[1] - a[1]) / L), r["id"], mete))
        return fuori


if __name__ == "__main__":
    P = Paesi()
    for k in P.t:
        print(k, [(i, [f"{P.nome(x)} {P.km(p, x)}" for x in P.scelti(m, 4)]) for p, _, i, m in P.porte(k)])
