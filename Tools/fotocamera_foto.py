"""
Misure di un edificio da foto prese dal basso, senza errori di prospettiva.

Ricostruisce da dove è stata scattata ogni foto (posizione, inclinazione, focale) e, usando più foto insieme, corregge larghezza,
altezza e sporgenza dei punti segnati. Poi Tools/anteprima_modello.py --foto rende il modello dagli stessi punti di vista.

  python3 Tools/fotocamera_foto.py misure.json            (PC dell'utente: "$B" -b --python Tools/fotocamera_foto.py -- misure.json)
      stampa le misure corrette con il loro margine, i punti segnati male e l'errore in pixel; salva le camere in misure.json
  python3 Tools/fotocamera_foto.py misure.json --leggi <foto> [nome=]px,py,d ...
      a camere già trovate: dal pixel (px, py) e dalla profondità d in metri dà x e z veri. Serve a leggere le giunture di una statua,
      le pieghe, un oggetto in mano; d si legge da un'altra foto, di lato, o si stima
  python3 Tools/fotocamera_foto.py misure.json --incrocia nome=<foto>:px,py/<foto>:px,py[/...] ...
      lo stesso punto segnato su due o più foto dà x, z e anche d, senza stimare niente. "manca" = di quanti centimetri le linee di vista
      non si toccano: sotto i 5 va bene, sopra i 10 non è lo stesso punto. Più le foto sono prese da lati diversi, più d è sicura

misure.json (esempio vero: Tools/sorgenti/nardo_san_domenico/misure.json):
  {
    "modello": {"scala": 1.25, "origine": [0, -0.625], "asse": [1, 0]},       come si passa dalle misure al modello: metri per unità,
                                                            punto (x, y) del filo del muro sull'asse, direzione di x (di solito [1, 0])
    "foto":  {"fronte": {"file": "f13.jpg", "lato": [960, 1280], "focale": 0.8},    file solo per il confronto, lato = pixel
              "destra": {"file": "f15.jpg", "lato": [960, 1440]}},                  focale (/larghezza) solo se la conosci
                                                            "ritagliata": true se la foto può essere stata tagliata di lato (vedi Regole)
                                                            "intera": true se è come uscita dalla macchina (4:3, 3:2...), senza tagli
                                                            "occhio": [quota, margine] di chi fotografa: a piedi in piano, 1,6 m da terra
    "punti": {"cornicione": {"xzd": [4.5, 16.6, 1.0], "tol": [2, 2, 2],            stima iniziale e quanto può sbagliare
                             "fronte": [[204, 190], [736, 94]], "destra": [[292, 369], null]},     coppia simmetrica [sinistra, destra]
              "chiave": {"xzd": [0, 6.95, 0.3], "tol": [0.001, 0.4, 0.3], "fronte": [466, 713]}}   punto singolo, x col suo segno
    "cerchi": {"quadrante": {"xzdr": [0, 12.2, -0.2, 1.2], "tol": [0.05, 2, 0.3, 0.4],     facoltativo: cerchi veri paralleli al muro
                             "fronte": [[466, 713], [480, 720], ...]}}                      punti qualsiasi lungo il bordo (8-12)
  }
  x = distanza dall'asse della facciata, z = quota da terra, d = sporgenza dal muro. Pixel dall'angolo in alto a sinistra.

Regole perché funzioni:
  - se la quota della camera stampata è impossibile (sottoterra, sui tetti) le altezze sono sbagliate anche con lo scarto basso: metti
    "occhio", e "intera" alle foto non ritagliate;
  - se le foto sono poche o tutte di scorcio, larghezza e altezza si confondono (camera più lontana = edificio più alto): un cerchio
    vero (quadrante, rosone, arco a tutto sesto) lo impedisce. Segna 8-12 punti del bordo in "cerchi";
  - almeno 8 punti per foto, sparsi in alto, in basso e ai lati, su sporgenze diverse; almeno 3 foto per misurare una sporgenza;
  - una misura certa deve avere tolleranza stretta (0,01): dà la scala. I punti del muro tengono tol d stretta (0,02): il muro è a piombo;
  - una foto tagliata più da un lato sposta la camera e falsa le sporgenze: il segno è che la camera calcolata non potrebbe vedere
    una faccia che nella foto si vede (un fianco, il lato di una lesena). Allora metti "ritagliata": true e segna anche quella faccia;
  - se due punti di partenza diversi danno risultati diversi oltre il margine, i punti non bastano: aggiungine, non fidarti.
"""
import json
import sys

import numpy as np

PIXEL = 3.0         # precisione con cui si clicca un punto, su una foto larga 960


def giro(a, b, c):
    ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    return (np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
            @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]))


def proietta(t, P, lato):
    """t = focale/larghezza, tre angoli, x, z, distanza, spostamento verticale e orizzontale del centro/larghezza;
    P = punti (x, z, d)."""
    X = np.c_[P[:, 0] - t[4], -(P[:, 1] - t[5]), t[6] - P[:, 2]] @ giro(*t[1:4]).T
    prof = np.maximum(X[:, 2], 1e-3)
    return np.c_[lato[0] * (0.5 + t[8] + t[0] * X[:, 0] / prof), lato[1] / 2 + lato[0] * (t[7] + t[0] * X[:, 1] / prof)]


def minimizza(fun, v, giri):
    lam, r = 1e-2, fun(v)
    c = r @ r
    for _ in range(giri):
        J = np.empty((len(r), len(v)))
        for i in range(len(v)):
            q = v.copy()
            q[i] += 1e-6
            J[:, i] = (fun(q) - r) / 1e-6
        H = J.T @ J
        for _ in range(12):
            passo = np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-9), -J.T @ r)
            rn = fun(v + passo)
            if np.isfinite(rn).all() and rn @ rn < c:
                break
            lam *= 4
        else:
            break
        fermo = c - rn @ rn < 1e-6 * c
        v, r, c, lam = v + passo, rn, rn @ rn, lam * 0.3
        if fermo:
            break
    return v, c


def dal_cerchio(uv, t, c, lato):
    """distanza in pixel dei punti segnati dal cerchio c = (x, z, d, raggio) visto dalla camera t (col segno: dentro o fuori)."""
    a = np.linspace(0, 2 * np.pi, 121)
    L = proietta(t, np.c_[c[0] + c[3] * np.cos(a), c[1] + c[3] * np.sin(a), np.full(len(a), c[2])], lato)
    p, ab = L[:-1], np.diff(L, axis=0)
    out = []
    for q in uv:
        k = np.clip(((q - p) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-9), 0, 1)
        e = p + ab * k[:, None] - q
        j = np.hypot(*e.T).argmin()
        out.append((ab[j, 0] * e[j, 1] - ab[j, 1] * e[j, 0]) / max(np.hypot(*ab[j]), 1e-9))
    return np.array(out)


def risolvi(dati):
    foto, punti = list(dati["foto"]), list(dati["punti"])
    lati = [dati["foto"][f]["lato"] for f in foto]
    P0 = np.array([dati["punti"][n]["xzd"] for n in punti], float)
    tol = np.maximum(np.array([dati["punti"][n]["tol"] for n in punti], float), 1e-3)
    oss = []                                             # foto, punto, segno di x, pixel
    for i, n in enumerate(punti):
        for c, f in enumerate(foto):
            v = dati["punti"][n].get(f)
            if not v:
                continue
            for s, uv in (((-1, v[0]), (1, v[1])) if v[0] is None or isinstance(v[0], list) else ((1, v),)):
                if uv:
                    oss.append((c, i, s, uv))
    per = []
    for c, f in enumerate(foto):
        q = [o for o in oss if o[0] == c]
        if len(q) < 6:
            sys.exit(f"foto '{f}': solo {len(q)} punti, ne servono almeno 6 (meglio 8 o più)")
        per.append((np.array([o[1] for o in q]), np.array([o[2] for o in q], float), np.array([o[3] for o in q], float), PIXEL * lati[c][0] / 960))
    foc = [dati["foto"][f].get("focale") for f in foto]
    rit = [dati["foto"][f].get("ritagliata") for f in foto]
    intera, occhio = [dati["foto"][f].get("intera") for f in foto], [dati["foto"][f].get("occhio") for f in foto]

    def residui_foto(c, t, Q):
        i, s, uv, px = per[c]
        W = Q[i] * np.c_[s, np.ones(len(s)), np.ones(len(s))]
        vincoli = [(t[0] - (foc[c] or 0.95)) / (0.02 if foc[c] else 0.4), t[7] / (0.004 if intera[c] else 0.25), t[8] / (0.25 if rit[c] else 0.002)]
        if occhio[c]:
            vincoli.append((t[5] - occhio[c][0]) / occhio[c][1])
        return np.r_[((proietta(t, W, lati[c]) - uv) / px).ravel(), vincoli]

    cerchi = dati.get("cerchi", {})
    C0 = np.array([c["xzdr"] for c in cerchi.values()], float).reshape(-1, 4)
    tolC = np.maximum(np.array([c["tol"] for c in cerchi.values()], float).reshape(-1, 4), 1e-3)
    orli = [(c, i, np.array(q[f], float)) for i, q in enumerate(cerchi.values()) for c, f in enumerate(foto) if q.get(f)]

    # 1. ogni foto da sola, coi punti fermi alla stima, da più posizioni di partenza
    partenze = []
    for c in range(len(foto)):
        alto = max(P0[:, 1])
        largo = max(abs(P0[:, 0])) * 2
        prove = []
        for lungo in (0.9, 1.6, 3.2):
            for lato in (-0.7, 0.0, 0.7):
                dist = lungo * max(alto, largo)
                t = np.array([foc[c] or 0.95, -0.2, lato * 0.8, 0, -lato * dist, alto * 0.1, dist, 0.0, 0.0])
                prove += [minimizza(lambda v: residui_foto(c, v, P0), np.r_[t[:2], g * t[2], t[3:]], 40) for g in (1, -1)]
        prove.sort(key=lambda p: p[1])
        partenze.append(prove[0][0])
        print(f"foto {foto[c]}: {len(per[c][0])} punti, camera a {partenze[-1][6]:.1f} dal muro e {partenze[-1][4]:+.1f} dall'asse, quota {partenze[-1][5]:.1f}")

    # 2. tutte insieme, lasciando muovere i punti entro la loro tolleranza
    nf = len(foto)

    def residui(v):
        T, Q, C = v[:9 * nf].reshape(nf, 9), P0 + v[9 * nf:fp].reshape(-1, 3) * tol, C0 + v[fp:].reshape(-1, 4) * tolC
        return np.concatenate([residui_foto(c, T[c], Q) for c in range(nf)]
                              + [dal_cerchio(uv, T[c], C[i], lati[c]) / per[c][3] for c, i, uv in orli] + [v[9 * nf:]])

    fp = 9 * nf + 3 * len(punti)
    v, c = minimizza(residui, np.r_[np.concatenate(partenze), np.zeros(3 * len(punti) + C0.size)], 80)
    J = np.array([(residui(v + e) - residui(v)) / 1e-6 for e in np.eye(len(v)) * 1e-6]).T
    eccesso = max(1.0, np.sqrt(c / max(1, 2 * len(oss) - 9 * nf)))
    marg = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)))[9 * nf:fp].reshape(-1, 3) * tol * eccesso
    T, Q, C = v[:9 * nf].reshape(nf, 9), P0 + v[9 * nf:fp].reshape(-1, 3) * tol, C0 + v[fp:].reshape(-1, 4) * tolC
    err, conta = {}, [set() for _ in punti]
    for k, (i, s, uv, px) in enumerate(per):
        e = np.hypot(*(proietta(T[k], Q[i] * np.c_[s, np.ones(len(s)), np.ones(len(s))], lati[k]) - uv).T)
        for a, sg, x in zip(i, s, e):
            err[(foto[k], punti[a], "destra" if sg > 0 else "sinistra")] = x
            conta[a].add(k)
        print(f"foto {foto[k]}: scarto medio {np.sqrt((e ** 2).mean()):.1f} pixel, focale {T[k][0]:.2f} x larghezza")
    print(f"\n{'punto':22s}{'stima x/z/d':>22s}{'misura x/z/d':>24s}{'margine':>22s}  foto")
    for n, a, b, m, k in zip(punti, P0, Q, marg, conta):
        nota = "" if len(k) > 2 or m[2] < 0.1 else "  (sporgenza poco sicura)"
        print(f"{n:22s}" + "".join(f"{x:7.2f}" for x in a) + "   " + "".join(f"{x:7.2f}" for x in b) + "   " + "".join(f"{x:6.2f}" for x in m) + f"  {len(k)}{nota}")
    for n, q in zip(cerchi, C):
        print(f"cerchio {n}: centro x {q[0]:.2f}, z {q[1]:.2f}, d {q[2]:.2f}, raggio {q[3]:.2f}")
    peggio = sorted(err.items(), key=lambda q: -q[1])[:5]
    print("\npunti che tornano peggio (ricontrollali sulla foto): " + "; ".join(f"{n} {l} in {f} {x:.0f} px" for (f, n, l), x in peggio))
    for k, f in enumerate(foto):
        dati["foto"][f]["camera"] = [round(float(x), 5) for x in T[k]]
    return dati


def leggi(dati, foto, pixel, d):
    """x e z del punto che nella foto sta nel pixel dato, sapendo quanto sporge (d)."""
    f = dati["foto"][foto]
    if "camera" not in f:
        sys.exit(f"La foto '{foto}' non ha ancora la camera: lancia prima il calcolo senza --leggi.")
    t, h = np.array(f["camera"]), 1e-4
    q = np.array([0.0, t[5]])
    vedi = lambda q: proietta(t, np.array([[q[0], q[1], d]]), f["lato"])[0]
    for _ in range(30):
        J = np.c_[(vedi(q + [h, 0]) - vedi(q)) / h, (vedi(q + [0, h]) - vedi(q)) / h]
        q = q - np.linalg.solve(J, vedi(q) - pixel)
    return q


def incrocia(dati, segni):
    """segni = [(foto, px, py), ...]: il punto (x, z, d) più vicino a tutte le linee di vista, e la distanza media da quelle."""
    A, b, rette = np.zeros((3, 3)), np.zeros(3), []
    for foto, px, py in segni:
        f = dati["foto"][foto]
        t, (w, _) = np.array(f["camera"]), f["lato"]
        v = np.array([((px / w) - 0.5 - t[8]) / t[0], ((py - f["lato"][1] / 2) / w - t[7]) / t[0], 1.0]) @ giro(*t[1:4])
        v = np.array([v[0], -v[1], -v[2]]) / np.linalg.norm(v)
        o, M = np.array([t[4], t[5], t[6]]), np.eye(3) - np.outer(v, v)
        A, b = A + M, b + M @ o
        rette.append((o, M))
    q = np.linalg.solve(A, b)
    return q, float(np.mean([np.linalg.norm(M @ (q - o)) for o, M in rette]))


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if len(arg) > 3 and arg[1] == "--leggi":
        with open(arg[0], encoding="utf-8") as f:
            dati = json.load(f)
        for voce in arg[3:]:
            nome, _, numeri = voce.rpartition("=")
            px, py, d = (float(n) for n in numeri.split(","))
            x, z = leggi(dati, arg[2], (px, py), d)
            print(f"{nome or 'punto'}: x {x:.3f}  z {z:.3f}  d {d:.3f}")
        return
    if len(arg) > 2 and arg[1] == "--incrocia":
        with open(arg[0], encoding="utf-8") as f:
            dati = json.load(f)
        for voce in arg[2:]:
            nome, _, segni = voce.rpartition("=")
            segni = [(s.split(":")[0], *(float(n) for n in s.split(":")[1].split(","))) for s in segni.split("/")]
            (x, z, d), e = incrocia(dati, segni)
            print(f"{nome or 'punto'}: x {x:.3f}  z {z:.3f}  d {d:.3f}  manca {e * 100:.0f} cm")
        return
    if len(arg) != 1:
        sys.exit(__doc__)
    with open(arg[0], encoding="utf-8") as f:
        dati = risolvi(json.load(f))
    righe = ",\n".join(f"    {json.dumps(n, ensure_ascii=False)}: {json.dumps(p, ensure_ascii=False)}" for n, p in dati["punti"].items())
    foto = ",\n".join(f"    {json.dumps(n, ensure_ascii=False)}: {json.dumps(p, ensure_ascii=False)}" for n, p in dati["foto"].items())
    with open(arg[0], "w", encoding="utf-8") as f:
        f.write('{\n  "modello": ' + json.dumps(dati.get("modello", {"scala": 1.0, "origine": [0, 0], "asse": [1, 0]})) + ',\n  "foto": {\n' + foto
                + '\n  },\n  "punti": {\n' + righe + "\n  }"
                + (',\n  "cerchi": ' + json.dumps(dati["cerchi"], ensure_ascii=False) if dati.get("cerchi") else "") + "\n}\n")
    print("camere salvate in", arg[0])


if __name__ == "__main__":
    main()
