#!/usr/bin/env python3
"""
Quanto ci vuole in auto fra due punti del gioco, passando per le strade vere: quelle dei paesi (towns/*.json, in scala
1:1) e quelle fra i paesi (strade.json, in scala ridotta). Lo usa anteprima_missione.py per giudicare i timer.

Perché serve: la stima "linea d'aria x 1,4 al 70% della velocità massima" conta anche le vie di paese come se si
facessero a 130 km/h. Una consegna fra due piazze è per metà dentro i paesi, e lì la velocità la decide la strada.

Le velocità in paese sono stime, non misure prese giocando (dic 2026): se una prova in gioco le smentisce, si cambiano qui.
"""
import glob
import heapq
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rete_paesi import RES, Paesi  # noqa: E402

QUOTA = 0.7      # fuori paese: il 70% della velocità massima del mezzo (regola dei timer)
VIE = 14.5       # m/s nelle vie di paese (52 km/h): incroci, curve strette, auto in sosta
VIALI = 22.5     # m/s su viali e strade principali dentro il paese (81 km/h)
CORTILI = 9.0    # m/s nelle strade pedonali aperte alle auto
GUIDABILI = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street",
             "trunk_link", "primary_link", "secondary_link", "tertiary_link"}


def _k(p):
    return (round(p[0]), round(p[1]))


class Rete:
    def __init__(self):
        P = Paesi()
        self.nodi, self.archi, self.griglia = {}, {}, {}
        for t in P.w["towns"]:
            f = os.path.join(RES, "towns", t["id"] + ".json")
            if not os.path.exists(f):
                continue
            osm = json.load(open(f, encoding="utf-8"))
            cx, cz = P.centro[t["id"]]
            ax, az = P.pro.metri(t["lat"], t["lon"])
            bx, bz = P.pro.metri(osm["centerLat"], osm["centerLon"])
            for via in osm["ways"]:
                genere = via.get("kind", "")
                if genere not in GUIDABILI or len(via["points"]) < 4:
                    continue
                tipo = "viale" if genere.split("_")[0] in ("trunk", "primary", "secondary", "tertiary") else \
                       "cortile" if genere == "living_street" else "via"
                prima = None
                for i in range(0, len(via["points"]) - 1, 2):
                    ora = self._nodo((cx + via["points"][i] + bx - ax, cz + via["points"][i + 1] + bz - az))
                    if prima:
                        self._arco(prima, ora, tipo)
                    prima = ora
        for k in self.nodi:
            self.griglia.setdefault((k[0] // 100, k[1] // 100), []).append(k)
        # strade fra i paesi: i capi si attaccano alla via di paese più vicina, e fra loro dove si incontrano
        fuori, capi = [], {}
        for r, punti in P.pezzi:
            prima = None
            for p in punti:
                ora = self._nodo(p)
                fuori.append(ora)
                if prima:
                    self._arco(prima, ora, "fuori")
                prima = ora
            for capo in (punti[0], punti[-1]):
                vicino, _ = self.vicino(capo, 90.0)
                if vicino:
                    self._arco(_k(capo), vicino, "via")
        for k in set(fuori):
            capi.setdefault((k[0] // 50, k[1] // 50), []).append(k)
        for r, punti in P.pezzi:
            for capo in (punti[0], punti[-1]):
                k = _k(capo)
                largo = 45 if r.get("tipo") else 3   # rampe e svincoli si attaccano da più lontano
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for u in capi.get((k[0] // 50 + dx, k[1] // 50 + dz), ()):
                            if u != k and math.dist(u, k) < largo:
                                self._arco(k, u, "fuori")
        for k in set(fuori):
            self.griglia.setdefault((k[0] // 100, k[1] // 100), []).append(k)

    def _nodo(self, p):
        k = _k(p)
        self.nodi.setdefault(k, (p[0], p[1]))
        return k

    def _arco(self, a, b, tipo):
        if a == b:
            return
        m = math.dist(self.nodi[a], self.nodi[b])
        self.archi.setdefault(a, []).append((b, m, tipo))
        self.archi.setdefault(b, []).append((a, m, tipo))

    def vicino(self, p, entro):
        meglio, d_meglio = None, entro
        cx, cz, r = int(p[0] // 100), int(p[1] // 100), int(entro // 100) + 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                for k in self.griglia.get((cx + dx, cz + dz), ()):
                    d = math.dist(self.nodi[k], p)
                    if d < d_meglio:
                        meglio, d_meglio = k, d
        return meglio, d_meglio

    def viaggio(self, a, b, vmax):
        """(metri su strada, di cui in paese, secondi) fra due punti del gioco, oppure None se la rete non ci arriva."""
        na, da = self.vicino(a, 600.0)
        nb, db = self.vicino(b, 600.0)
        if not na or not nb:
            return None
        passo = {"via": min(vmax * QUOTA, VIE), "viale": min(vmax * QUOTA, VIALI), "cortile": min(vmax * QUOTA, CORTILI),
                 "fuori": vmax * QUOTA}
        best, coda = {na: (0.0, 0.0, 0.0)}, [(0.0, na)]
        while coda:
            t, u = heapq.heappop(coda)
            if u == nb:
                break
            if t > best[u][0]:
                continue
            for v, m, tipo in self.archi.get(u, ()):
                nt = t + m / passo[tipo]
                if nt < best.get(v, (1e18,))[0]:
                    best[v] = (nt, best[u][1] + m, best[u][2] + (0 if tipo == "fuori" else m))
                    heapq.heappush(coda, (nt, v))
        if nb not in best:
            return None
        t, metri, paese = best[nb]
        # dal luogo alla strada più vicina, e dalla strada al luogo: a passo di via
        return metri + da + db, paese + da + db, t + (da + db) / passo["via"]


if __name__ == "__main__":
    rete = Rete()
    print(len(rete.nodi), "nodi,", sum(len(v) for v in rete.archi.values()) // 2, "archi")
