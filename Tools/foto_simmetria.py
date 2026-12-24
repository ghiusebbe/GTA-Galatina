"""Misure in metri da poche foto dello stesso mezzo, usando la simmetria fra destra e sinistra (auto, furgoni, camion).

Lo stesso pezzo a destra e a sinistra vale come due punti: con 4-5 foto e una ventina di pezzi riconosciuti si ricava da dove
e' stata scattata ogni foto (stessa macchina fotografica e stesso zoom per tutte) e poi la posizione vera di ogni punto.
Per due ruote e per foto di zoom diversi: Tools/foto_veicolo.py. Le foto non servono qui, bastano i pixel letti.

Uso (python3 con numpy):
  foto_simmetria.py camere <foto.json> [camere.json]      errore medio per foto, punti in metri, letture da ricontrollare (> 4 pixel);
                                                          col secondo file salva focale e posizioni (per i render sopra le foto)
  foto_simmetria.py punto  <foto.json> <foto> x,y <foto> x,y      un punto visto in due foto; "-" davanti alla foto (-012) = e'
                                                                  il pezzo gemello, sull'altro lato. Lo scarto sotto 1 cm
  foto_simmetria.py piano  <foto.json> <foto> <asse> <metri> x,y x,y ...    punti di una foto su un piano noto (asse x, y o z)

foto.json (esempio vero: Modelli/officina/omm_gattino_foto.json). Muso verso -Y, sinistra del mezzo = +X, terra a z = 0:
  "fonte", "centro": [px, py] il mezzo delle foto (tutte della stessa misura), "focale": stima in pixel
  "foto":  {"012": {"da": [x, y, z], "verso": [x, y, z]}}         stima a occhio di dove stava chi fotografava e di cosa guardava
  "punti": {"faro": {"stima": [x, y, z], "foto": {"012": {"dx": [px, py], "sx": [px, py]}}}}
           "sx" e "dx" sono i lati del MEZZO; "mezzo" se sta sulla mezzeria, "libero" se non ha un gemello (la targa).
           "fissi": [null, -1.3, 0.43] le coordinate gia' sicure: i mozzi, a meta' passo e all'altezza del raggio. Danno la scala.
"""
import json
import sys

import numpy as np

SEGNO = {"sx": 1, "dx": -1, "mezzo": 1, "libero": 1}


def _gira(v):
    a = np.linalg.norm(v)
    if a < 1e-12:
        return np.eye(3)
    k = v / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def _guarda(da, verso):
    av = np.array(verso, float) - da
    av /= np.linalg.norm(av)
    d = np.cross(av, [0, 0, 1])
    d /= np.linalg.norm(d)
    return np.stack([d, np.cross(av, d), av])


class Foto:
    def __init__(self, percorso):
        with open(percorso, encoding="utf-8") as f:
            self.dati = d = json.load(f)
        self.centro, self.foto, self.nomi = np.array(d["centro"], float), list(d["foto"]), list(d["punti"])
        self.R0 = [_guarda(np.array(v["da"], float), v["verso"]) for v in d["foto"].values()]
        self.liberi = {}                                    # le coordinate da trovare di ogni punto
        for n, p in d["punti"].items():
            fissi = p.get("fissi", [None] * 3)
            if any("mezzo" in q for q in p["foto"].values()):
                fissi = [0.0, *fissi[1:]]
            self.liberi[n] = fissi
        self.letture = [(n, self.foto.index(k), SEGNO[lato], lato, np.array(uv, float))
                        for n, p in d["punti"].items() for k, q in p["foto"].items() for lato, uv in q.items()]
        self._risolvi()

    def _spacca(self, v):
        n = len(self.foto)
        cam = [(_gira(v[6 * i:6 * i + 3]) @ self.R0[i], v[6 * i + 3:6 * i + 6]) for i in range(n)]
        f, k1, i, P = v[6 * n] * 1000, v[6 * n + 1], 6 * n + 2, {}
        for nome in self.nomi:
            p = []
            for a in self.liberi[nome]:
                p.append(v[i] if a is None else a)
                i += a is None
            P[nome] = np.array(p, float)
        return cam, f, k1, P

    def _errori(self, v):
        cam, f, k1, P = self._spacca(v)
        X = np.array([P[n] * [s, 1, 1] for n, _, s, _, _ in self.letture])
        R = np.array([cam[k][0] for _, k, _, _, _ in self.letture])
        C = np.array([cam[k][1] for _, k, _, _, _ in self.letture])
        p = np.einsum("nij,nj->ni", R, X - C)
        u = p[:, :2] / p[:, 2:]
        return u * (1 + k1 * (u ** 2).sum(1, keepdims=True)) * f + self.centro - np.array([q[4] for q in self.letture])

    def _costo(self, v):
        r = self._errori(v).ravel()
        r = np.where(np.abs(r) > 4, np.sign(r) * np.sqrt(np.maximum(8 * np.abs(r) - 16, 0)), r)     # le letture sbagliate pesano meno
        n = 6 * len(self.foto)
        return np.concatenate([r, [v[n + 1] * 30, (v[n] * 1000 - self.dati["focale"]) / 200]])

    def _risolvi(self):
        v = []
        for q in self.dati["foto"].values():
            v += [0, 0, 0, *q["da"]]
        v += [self.dati["focale"] / 1000, 0]
        for n in self.nomi:
            v += [s for s, a in zip(self.dati["punti"][n]["stima"], self.liberi[n]) if a is None]
        v, passo = np.array(v, float), 1e-2
        r = self._costo(v)
        for _ in range(200):                                # minimi quadrati (Levenberg-Marquardt)
            J = np.stack([(self._costo(v + 1e-6 * e) - r) / 1e-6 for e in np.eye(len(v))], axis=1)
            A, g, prima = J.T @ J, J.T @ r, r @ r
            for _ in range(12):
                nuovo = v + np.linalg.solve(A + passo * np.diag(np.diag(A) + 1e-9), -g)
                r2 = self._costo(nuovo)
                if r2 @ r2 < prima:
                    break
                passo *= 4
            else:
                break
            v, r, passo = nuovo, r2, max(passo / 5, 1e-9)
            if prima - r @ r < 1e-7 * prima:
                break
        self.v = v
        self.cam, self.f, self.k1, self.P = self._spacca(v)

    def raggio(self, nome, uv):
        """Da dove parte e dove va lo sguardo che passa per un pixel."""
        gemello, nome = nome.startswith("-"), nome.lstrip("-")
        R, c = self.cam[self.foto.index(nome)]
        u = (np.array(uv, float) - self.centro) / self.f
        r = u.copy()
        for _ in range(5):
            r = u / (1 + self.k1 * (r ** 2).sum())
        d = np.array([*r, 1.0]) @ R
        m = np.array([-1 if gemello else 1, 1, 1])
        return c * m, d / np.linalg.norm(d) * m

    def punto(self, a, pa, b, pb):
        (ca, da), (cb, db) = self.raggio(a, pa), self.raggio(b, pb)
        s, t = np.linalg.lstsq(np.stack([da, -db], axis=1), cb - ca, rcond=None)[0]
        A, B = ca + s * da, cb + t * db
        return (A + B) / 2, float(np.linalg.norm(A - B))

    def piano(self, nome, asse, val, uv):
        c, d = self.raggio(nome, uv)
        return c + (val - c[asse]) / d[asse] * d


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("camere", "punto", "piano"):
        sys.exit(__doc__)
    cmd, F, arg = sys.argv[1], Foto(sys.argv[2]), sys.argv[3:]
    xy = lambda t: [float(q) for q in t.split(",")]
    if cmd == "camere":
        e = F._errori(F.v)
        print(f"focale {F.f:.0f} pixel, lente {F.k1:+.4f}")
        for i, k in enumerate(F.foto):
            q = np.array([x for x, l in zip(e, F.letture) if l[1] == i])
            print(f"foto {k}: errore medio {np.sqrt((q ** 2).sum(1).mean()):.2f} pixel su {len(q)} letture, scattata da {F.cam[i][1].round(2)}")
        for n in F.nomi:
            male = [f"{F.foto[l[1]]} {l[3]} {x.round(1)}" for x, l in zip(e, F.letture) if l[0] == n and abs(x).max() > 4]
            print(f"  {n:10} {F.P[n].round(3)}", "  da ricontrollare: " + "; ".join(male) if male else "")
        if arg:
            with open(arg[0], "w", encoding="utf-8") as f:
                json.dump({"f": F.f, "k1": F.k1, "foto": {k: [R.tolist(), c.tolist()] for k, (R, c) in zip(F.foto, F.cam)}}, f)
    elif cmd == "punto":
        p, s = F.punto(arg[0], xy(arg[1]), arg[2], xy(arg[3]))
        print(p.round(3), f"scarto {s * 100:.1f} cm")
    else:
        for t in arg[3:]:
            print(t, F.piano(arg[0], "xyz".index(arg[1]), float(arg[2]), xy(t)).round(3))


if __name__ == "__main__":
    main()
