#!/usr/bin/env python3
"""
Toglie da un modello FBX tutto quello che sta dentro una scatola (senza Blender): serve quando un pezzo diventa un luogo a sé.

    python3 Tools/togli_pezzo_fbx.py <modello.fbx> x0 y0 z0 x1 y1 z1        # metri, nelle coordinate del file (y in alto)
    python3 Tools/togli_pezzo_fbx.py <modello.fbx> x0 y0 z0 x1 y1 z1 x=-10.1   # invece di toglierli, sposta lì i vertici della scatola
    python3 Tools/togli_pezzo_fbx.py <modello.fbx>                          # solo l'elenco delle mesh con le loro misure

Va via ogni faccia che sta tutta dentro, in ogni mesh del file (LOD0, LOD1, collisioni). Lo stesso pezzo va tolto anche dallo script
Blender del modello, se no torna alla prossima esportazione. Fatto così il 23/12/2026: la colonna della Madonna dal modello della
basilica di Leuca (4.85 -48.5 dal centro), che ora è il luogo leuca_colonna; il muretto ad archi a destra della facciata, che ora è nel
leuca_porticato; e i gradini della facciata accorciati fin dove finisce la chiesa (la texture resta della stessa misura).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fbx_corpo import Arr, Fbx  # noqa: E402


def accorcia(d, v, idx, scatola, asse, valore):
    """Porta a 'valore' (sull'asse x, y o z) i vertici dentro la scatola; le coordinate della texture seguono."""
    k = "xyz".index(asse)
    dentro = ((v >= scatola[:3]) & (v <= scatola[3:])).all(1)
    nuovo = v.copy()
    nuovo[dentro, k] = valore
    vero = np.where(idx < 0, -idx - 1, idx)
    if "LayerElementUV" in d:
        s = {c.nome: c for c in d["LayerElementUV"].figli}
        uv, ui = s["UV"].prop[0][1].v().reshape(-1, 2), s["UVIndex"].prop[0][1].v().copy()
        nuovi = []
        for f in range(0, len(vero), 3):                      # solo triangoli
            t = vero[f:f + 3]
            if not dentro[t].any():
                continue
            a, b = v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]
            M = np.linalg.lstsq(np.array([a, b]), np.array([uv[ui[f + 1]] - uv[ui[f]], uv[ui[f + 2]] - uv[ui[f]]]), rcond=None)[0]
            base = uv[ui[f]].copy()
            for q in range(3):
                nuovi.append(base + (nuovo[t[q]] - v[t[0]]) @ M)
                ui[f + q] = len(uv) + len(nuovi) - 1
        if nuovi:
            s["UV"].prop[0] = ("d", Arr.da("d", np.vstack([uv, nuovi])))
            s["UVIndex"].prop[0] = ("i", Arr.da("i", ui))
    d["Vertices"].prop[0] = ("d", Arr.da("d", nuovo))
    return int(dentro.sum())


def main():
    fbx, scatola = Fbx(sys.argv[1]), np.array([float(x) for x in sys.argv[2:8]])
    sposta = sys.argv[8].split("=") if len(sys.argv) > 8 else None
    cambiato = False
    for g in fbx.oggetti:
        if g.nome != "Geometry":
            continue
        d = {n.nome: n for n in g.figli}
        v = d["Vertices"].prop[0][1].v().reshape(-1, 3)
        idx = d["PolygonVertexIndex"].prop[0][1].v().copy()
        nome = g.prop[1][1].split(b"\0")[0].decode()
        if len(scatola) < 6:
            print(f"{nome}: {(idx < 0).sum()} facce, da {v.min(0).round(2)} a {v.max(0).round(2)}")
            continue
        if sposta:
            print(f"{nome}: spostati {accorcia(d, v, idx, scatola, sposta[0], float(sposta[1]))} vertici")
            cambiato = True
            continue
        vero = np.where(idx < 0, -idx - 1, idx)
        faccia = np.concatenate([[0], np.cumsum(idx < 0)[:-1]])
        dentro = ((v >= scatola[:3]) & (v <= scatola[3:])).all(1)[vero]
        tutta = np.bincount(faccia, dentro) == np.bincount(faccia)
        resta, angoli = ~tutta, ~tutta[faccia]
        print(f"{nome}: via {tutta.sum()} facce su {len(tutta)}")
        if not tutta.any():
            continue
        cambiato = True
        usati = np.unique(vero[angoli])                       # via anche i vertici rimasti soli: contano nelle misure del modello
        nuovo = np.full(len(v), -1)
        nuovo[usati] = np.arange(len(usati))
        q = nuovo[vero[angoli]]
        d["Vertices"].prop[0] = ("d", Arr.da("d", v[usati]))
        d["PolygonVertexIndex"].prop[0] = ("i", Arr.da("i", np.where(idx[angoli] < 0, -q - 1, q)))
        g.figli = [n for n in g.figli if n.nome != "Edges"]   # gli spigoli si ricalcolano da soli
        for strato in g.figli:
            for c in strato.figli if strato.nome.startswith("LayerElement") else ():
                if c.nome in ("NormalsIndex", "UVIndex", "Materials") and c.prop[0][1].n > 1:
                    a = c.prop[0][1].v()
                    c.prop[0] = ("i", Arr.da("i", a[angoli if len(a) == len(idx) else resta]))
    if cambiato:
        fbx.salva(sys.argv[1])


if __name__ == "__main__":
    main()
