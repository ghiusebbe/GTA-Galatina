"""Misure di un veicolo da foto vere, quando un disegno non c'è o non basta (moto, scooter, biciclette, carretti).

Da pochi punti segnati su 3-6 foto dello STESSO mezzo ricava da dove è stata scattata ogni foto. Poi:
  - dà le misure in metri dei punti segnati;
  - raddrizza una foto su un piano (il fianco): diventa una vista dritta e in scala, da leggere come un disegno;
  - dà a Tools/officina_viste.py la stessa macchina fotografica: il modello si rende dal punto di vista della foto e si sovrappone.

  python3 Tools/foto_veicolo.py griglia  misure.json <foto> <uscita.png> x0 y0 x1 y1 [passo] [larghezza]   ritaglio con le coordinate in pixel
  python3 Tools/foto_veicolo.py camere   misure.json                   calcola, stampa errori e misure, scrive <cartella>/<misure>_camere.json
  python3 Tools/foto_veicolo.py piano    misure.json <foto> <x> <uscita.png> y0 z0 y1 z1 [px per metro]     vista raddrizzata, riga ogni 5 cm
  python3 Tools/foto_veicolo.py sovrapponi misure.json <foto> <render.png> <uscita.png> [x0 y0 x1 y1]       bordi del modello sulla foto
  python3 Tools/foto_veicolo.py misura   misure.json <foto> px py y0 z0 y1 z1     dove sta quel pixel, se il pezzo passa per la retta (y0 z0)-(y1 z1)
                                                                       del fianco: dà la x, cioè le larghezze, dalle foto di tre quarti
  python3 Tools/foto_veicolo.py punto    misure.json <foto> px py <foto> px py ...     punto visto in due o più foto: x y z e scarto
  python3 Tools/foto_veicolo.py profili  misure.json <letture.json> <uscita.json>     profili letti in pixel sulle viste di `piano`, portati in metri
                                                                       alla larghezza vera del pezzo (il formato è scritto in `profili`)
  python3 Tools/foto_veicolo.py combacia misure.json <foto> <render.png> [maschera.png]     quanto coincidono le due sagome (fondo bianco, o "fondo": "sfumato")
Le foto stanno in "cartella", o in quella data con --cartella <dove>.

misure.json (esempio vero: Modelli/officina/ciaone_50_foto.json):
  {"passo": 1.025, "raggio": 0.265,                  metri, dalla scheda: distanza fra gli assi (dà la scala) e raggio della gomma
                                                      (due gomme diverse: {"ant": 0.320, "post": 0.327})
   "cannotto": 31, "fondo": "sfumato",                facoltativi: gradi dello sterzo; fondo liscio ma non bianco (vedi `combacia`)
   "cartella": "...",                                 dove stanno le foto (fuori dal progetto)
   "foto": {"b1": {"file": "b1.jpg", "lato": -1,      lato da cui si vede: +1 sinistra (+X), -1 destra
                   "ruote": {"post": [cx, cy, rx, ry], "ant": [...]},     ovale a occhio del bordo cerchio-gomma: lo affina da solo
                   "togli": [[x0, y0, x1, y1], ...]}},      zone che `combacia` non guarda (cavalletto giù, ombra)
   "punti": {"dado": {"xyz": [0.1, 0.4, 0.5], "tol": 0.1, "b1": [380, 956]},     x col suo segno
             "vite": {"xyz": [0.1, 0.4, 0.5], "coppia": true, "b1": [..], "b6": [..]}}}    coppia: uguale a destra e a sinistra
Assi come le ricette: muso -Y, sinistra +X, terra z = 0; asse ruota dietro in y = passo/2, davanti in y = -passo/2.

Regole: almeno 8 punti per foto sparsi in alto, in basso, davanti e dietro, su larghezze diverse; foto intere, non ritagliate; meglio
con lo sterzo dritto (se è un po' girato lo calcola: usa per il davanti solo la ruota, non i punti del manubrio, o segnali "sterza": true).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

INCLINAZIONE = np.radians(24.0)          # del cannotto, se misure.json non dice "cannotto"


def giro(v):
    """Rotazione da un vettore asse-angolo."""
    a = np.linalg.norm(v)
    if a < 1e-12:
        return np.eye(3)
    k = v / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def base(lato, giro_z=0.0, su=0.1):
    """Camera (righe: destra, giù, avanti) che guarda il mezzo da un lato."""
    dove = np.array([lato * np.cos(giro_z), np.sin(giro_z), su])
    avanti = -dove / np.linalg.norm(dove)
    destra = np.cross(avanti, [0, 0, 1])
    destra /= np.linalg.norm(destra)
    return np.stack([destra, np.cross(avanti, destra), avanti])


class Misure:
    def __init__(self, percorso, cartella=None):
        self.percorso = percorso
        with open(percorso, encoding="utf-8") as f:
            self.d = json.load(f)
        self.d["cartella"] = cartella or self.d["cartella"]
        r = self.d["raggio"]                                               # un numero, o {"ant": .., "post": ..} se le gomme sono diverse
        self.raggio = r if isinstance(r, dict) else {"ant": r, "post": r}
        self.foto = list(self.d["foto"])
        self.usc = os.path.join(self.d["cartella"], os.path.splitext(os.path.basename(percorso))[0] + "_camere.json")

    def immagine(self, nome):
        return Image.open(os.path.join(self.d["cartella"], self.d["foto"][nome]["file"])).convert("RGB")

    def camere(self):
        with open(self.usc, encoding="utf-8") as f:
            return json.load(f)


# ---------------------------------------------------------------- bordo del cerchio nella foto
def bordo_cerchio(grigio, ovale, n=72, banda=0.09):
    """Punti dove la gomma nera diventa cerchio chiaro, cercati lungo i raggi dell'ovale segnato a occhio."""
    cx, cy, rx, ry = ovale
    pts = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        t = np.linspace(1 + banda, 1 - banda, 70)
        x, y = cx + rx * t * np.cos(a), cy + ry * t * np.sin(a)
        ok = (x > 1) & (x < grigio.shape[1] - 2) & (y > 1) & (y < grigio.shape[0] - 2)
        if not ok.all():
            continue
        v = grigio[y.round().astype(int), x.round().astype(int)]
        v = np.convolve(np.pad(v, 2, mode="edge"), np.ones(5) / 5, "valid")
        for i in range(4, len(v) - 4):
            if v[:i].max() < 95 and v[i + 1:i + 4].mean() > 120:         # prima gomma, poi metallo
                pts.append((x[i], y[i]))
                break
    return np.array(pts).reshape(-1, 2)


# ---------------------------------------------------------------- calcolo
def discesa(fun, v, giri=150):
    """Minimi quadrati (Levenberg-Marquardt)."""
    lam, r = 1e-2, fun(v)
    costo = r @ r
    for g in range(giri):
        J = np.empty((len(r), len(v)))
        for k in range(len(v)):
            q = v.copy()
            q[k] += 1e-6
            J[:, k] = (fun(q) - r) / 1e-6
        A, b = J.T @ J, J.T @ r
        guadagno = 0
        for _ in range(12):
            dv = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -b)
            rn = fun(v + dv)
            if rn @ rn < costo:
                guadagno = costo - rn @ rn
                v, r, costo, lam = v + dv, rn, rn @ rn, max(lam / 4, 1e-9)
                break
            lam *= 4
        if guadagno < costo * 1e-6:
            break
    return v, r, A, costo, g + 1


def risolvi(M):
    d, foto = M.d, M.foto
    passo = d["passo"]
    dim = {}
    cerchi = []                     # (foto, "ant"/"post", lato, punti)
    for i, n in enumerate(foto):
        im = M.immagine(n)
        dim[n] = im.size
        g = np.asarray(im.convert("L"), float)
        for q, ov in d["foto"][n].get("ruote", {}).items():
            p = bordo_cerchio(g, ov)
            print(f"[foto] {n} ruota {q}: {len(p)} punti sul cerchio")
            cerchi.append((i, q, d["foto"][n]["lato"], p))
    nomi = list(d["punti"])
    P0 = np.array([d["punti"][k]["xyz"] for k in nomi], float)
    TOL = np.array([np.broadcast_to(d["punti"][k].get("tol", 0.08), 3) for k in nomi], float)
    oss = []                        # (foto, punto, segno, sterza, px, py, peso)
    for j, k in enumerate(nomi):
        p = d["punti"][k]
        for i, n in enumerate(foto):
            if n in p:
                s = 1.0
                if p.get("coppia") and np.sign(P0[j, 0]) != d["foto"][n]["lato"]:
                    s = -1.0
                oss.append((i, j, s, bool(p.get("sterza")), *p[n], p.get("peso", 1.0)))
    F = len(foto)
    # incognite: per foto focale/larghezza (log), 3 angoli, x, y, z della camera, sterzo; poi raggio e mezza larghezza del cerchio; poi i punti
    basi = [base(d["foto"][n]["lato"], np.radians(d["foto"][n].get("giro", 0.0))) for n in foto]
    v0 = []
    for i, n in enumerate(foto):
        dist = d["foto"][n].get("distanza", 4.0)
        c = -basi[i][2] * dist + np.array([0, 0, 0.5])
        v0 += [np.log(d["foto"][n].get("focale", 1.8)), 0, 0, 0, *c, 0.0]
    v0 += [d.get("raggio_cerchio", M.raggio["ant"] * 0.84), d.get("mezzo_cerchio", 0.018)]
    v0 = np.concatenate([np.array(v0, float), P0.ravel()])
    inc = np.radians(d["cannotto"]) if "cannotto" in d else INCLINAZIONE
    asse = np.array([0, np.sin(inc), np.cos(inc)])
    perno = np.array(d.get("perno", [0, -passo / 2 + 0.25, 0.8]), float)

    def camera(v, i):
        q = v[i * 8:i * 8 + 8]
        W, H = dim[foto[i]]
        return np.exp(q[0]) * W, giro(q[1:4]) @ basi[i], q[4:7], W / 2, H / 2, q[7]

    def residui(v, k, fermo):
        P = v[F * 8 + 2:].reshape(-1, 3)
        rag, mezzo = v[F * 8], v[F * 8 + 1]
        cam = [camera(v, i) for i in range(F)]
        r = []
        for i, j, s, st, px, py, w in oss:
            f, R, c, cx, cy, ster = cam[i]
            X = P[j] * [s, 1, 1]
            if st:
                X = perno + giro(asse * ster) @ (X - perno)
            q = R @ (X - c)
            z = max(q[2], 0.05)
            r += [(cx + f * q[0] / z - px) * w, (cy + f * q[1] / z - py) * w]
        for i, qual, lato, pts in cerchi:
            f, R, c, cx, cy, ster = cam[i]
            C = np.array([0, passo / 2 if qual == "post" else -passo / 2, M.raggio[qual]])
            N = np.array([1.0, 0, 0])
            if qual == "ant":
                S = giro(asse * ster)
                C, N = perno + S @ (C - perno), S @ N
            D = np.c_[(pts[:, 0] - cx) / f, (pts[:, 1] - cy) / f, np.ones(len(pts))] @ R
            t = ((C + N * lato * mezzo - c) @ N) / (D @ N)
            X = c + D * t[:, None]
            e = (np.linalg.norm(X - C - N * lato * mezzo, axis=1) - rag) * f / np.maximum(t, 0.1)
            r += list(0.5 * e)
        n_px = len(r)
        r += list(((P - P0) / TOL).ravel() * 2.0)
        for i in range(F):
            r += [(v[i * 8] - v0[i * 8]) * 1.0, v[i * 8 + 7] * fermo]
        r += [(rag - v0[F * 8]) * 200, (mezzo - v0[F * 8 + 1]) * 1000]
        r = np.array(r)
        # oltre k pixel un punto conta sempre meno (parafanghi davanti al cerchio, punti segnati male)
        a = np.abs(r[:n_px])
        r[:n_px] = np.sign(r[:n_px]) * np.where(a < k, a, np.sqrt(np.maximum(2 * k * a - k * k, 0)))
        return r, n_px

    # a tappe: prima tutti i punti contano e lo sterzo sta dritto, poi si stringe. In un colpo solo si incastra
    v, giri = v0.copy(), 0
    for k, fermo in ((400.0, 2000.0), (60.0, 2000.0), (30.0, 5.0), (4.0, 5.0)):
        v, r, A, costo, g = discesa(lambda q: residui(q, k, fermo)[0], v)
        giri += g
    cov = np.linalg.pinv(A)
    s2 = costo / max(len(r) - len(v), 1)
    P = v[F * 8 + 2:].reshape(-1, 3)
    err = np.sqrt(np.maximum(np.diag(cov) * s2, 0))[F * 8 + 2:].reshape(-1, 3)
    out = {"raggio_cerchio": round(v[F * 8], 4), "mezzo_cerchio": round(v[F * 8 + 1], 4), "foto": {}, "punti": {}}
    print(f"[foto] {giri} giri, costo {costo:.0f}; cerchio: raggio {v[F * 8]:.4f}, mezza larghezza {v[F * 8 + 1]:.4f}")
    scarti = {n: [] for n in foto}
    for i, j, s, st, px, py, w in oss:
        f, R, c, cx, cy, ster = camera(v, i)
        X = P[j] * [s, 1, 1]
        if st:
            X = perno + giro(asse * ster) @ (X - perno)
        q = R @ (X - c)
        e = np.hypot(cx + f * q[0] / q[2] - px, cy + f * q[1] / q[2] - py)
        scarti[foto[i]].append((e, nomi[j]))
    for i, n in enumerate(foto):
        f, R, c, cx, cy, ster = camera(v, i)
        out["foto"][n] = {"file": d["foto"][n]["file"], "dim": list(dim[n]), "f": float(f), "R": R.tolist(), "c": c.tolist(),
                          "sterzo": float(np.degrees(ster))}
        e = sorted(scarti[n], reverse=True)
        print(f"[foto] {n}: focale {f / dim[n][0]:.2f} larghezze, distanza {np.linalg.norm(c - [0, 0, 0.5]):.2f} m, sterzo {np.degrees(ster):+.1f} gradi, "
              f"errore medio {np.mean([x[0] for x in e]):.1f} px; peggiori: " + ", ".join(f"{b} {a:.0f}" for a, b in e[:3]))
    out["sterzo_asse"], out["sterzo_perno"] = asse.tolist(), perno.tolist()
    for j, k in enumerate(nomi):
        out["punti"][k] = [round(float(x), 4) for x in P[j]]
        print(f"[foto]   {k:22s} x {P[j, 0]:+.3f}  y {P[j, 1]:+.3f}  z {P[j, 2]:.3f}   (+- {err[j].max() * 1000:.0f} mm)")
    with open(M.usc, "w", encoding="utf-8") as fo:
        json.dump(out, fo, indent=1)
    print("[foto]", M.usc)


# ---------------------------------------------------------------- viste
def scritta(n=14):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", n)
    except OSError:
        return ImageFont.load_default()


def griglia(M, nome, out, x0, y0, x1, y1, passo=50, largo=1600):
    a = M.immagine(nome).crop((x0, y0, x1, y1))
    k = largo / a.width
    a = a.resize((largo, int(a.height * k)), Image.LANCZOS)
    d, F = ImageDraw.Draw(a), scritta()
    for x in range((x0 // passo + 1) * passo, x1, passo):
        d.line([((x - x0) * k, 0), ((x - x0) * k, a.height)], fill=(255, 0, 0) if x % (5 * passo) == 0 else (255, 160, 160))
        d.text(((x - x0) * k + 2, 1), str(x), fill=(200, 0, 0), font=F)
    for y in range((y0 // passo + 1) * passo, y1, passo):
        d.line([(0, (y - y0) * k), (a.width, (y - y0) * k)], fill=(0, 0, 255) if y % (5 * passo) == 0 else (160, 160, 255))
        d.text((2, (y - y0) * k + 1), str(y), fill=(0, 0, 200), font=F)
    a.save(out)


def proietta(c, X):
    """Punti in metri (n, 3) sulla foto."""
    q = (np.asarray(X, float) - c["c"]) @ np.array(c["R"]).T
    return np.c_[c["dim"][0] / 2 + c["f"] * q[:, 0] / q[:, 2], c["dim"][1] / 2 + c["f"] * q[:, 1] / q[:, 2]]


def piano(M, nome, x, out, y0, z0, y1, z1, ppm=1200):
    """La foto vista dritta di fianco, giusta per ciò che sta sul piano X = x (il resto si sposta un po')."""
    c = M.camere()["foto"][nome]
    lato = M.d["foto"][nome]["lato"]
    w, h = int(abs(y1 - y0) * ppm), int(abs(z1 - z0) * ppm)
    a, b = min(y0, y1), max(y0, y1)
    su = max(z0, z1)
    ys = np.linspace(a, b, w) if lato > 0 else np.linspace(b, a, w)       # da sinistra il muso (-Y) sta a sinistra
    Y, Z = np.meshgrid(ys, np.linspace(su, min(z0, z1), h))
    p = proietta(c, np.stack([np.full(Y.size, x), Y.ravel(), Z.ravel()], 1))
    src = np.asarray(M.immagine(nome), float)
    u, v = np.clip(p[:, 0], 0, src.shape[1] - 1.001), np.clip(p[:, 1], 0, src.shape[0] - 1.001)
    i, j = u.astype(int), v.astype(int)
    fu, fv = (u - i)[:, None], (v - j)[:, None]
    q = (src[j, i] * (1 - fu) + src[j, i + 1] * fu) * (1 - fv) + (src[j + 1, i] * (1 - fu) + src[j + 1, i + 1] * fu) * fv
    im = Image.fromarray(q.reshape(h, w, 3).round().astype(np.uint8))
    d, F = ImageDraw.Draw(im), scritta(15)
    for k in range(int(np.ceil(a / 0.05 - 1e-6)), int(b / 0.05 + 1e-6) + 1):
        X = (k * 0.05 - a) * ppm if lato > 0 else (b - k * 0.05) * ppm
        d.line([(X, 0), (X, h)], fill=(255, 0, 0) if k % 2 == 0 else (255, 150, 150))
        if k % 2 == 0:
            d.text((X + 2, 1), f"{k * 0.05:.1f}", fill=(210, 0, 0), font=F)
    for k in range(int(np.ceil(min(z0, z1) / 0.05 - 1e-6)), int(su / 0.05 + 1e-6) + 1):
        Yp = (su - k * 0.05) * ppm
        d.line([(0, Yp), (w, Yp)], fill=(0, 0, 255) if k % 2 == 0 else (150, 150, 255))
        if k % 2 == 0:
            d.text((2, Yp + 1), f"{k * 0.05:.1f}", fill=(0, 0, 210), font=F)
    im.save(out)
    print("[foto]", out, im.size)


def sovrapponi(M, nome, render, out, x0=None, y0=None, x1=None, y1=None, largo=1500):
    """A sinistra la foto coi bordi del modello in magenta, a destra il modello dallo stesso punto."""
    foto = M.immagine(nome)
    r = Image.open(render).convert("RGBA").resize(foto.size, Image.LANCZOS)
    riq = (x0, y0, x1, y1) if x0 is not None else (0, 0, *foto.size)
    k = largo / (riq[2] - riq[0])
    m = (largo, int((riq[3] - riq[1]) * k))
    foto, r = foto.crop(riq).resize(m, Image.LANCZOS), r.crop(riq).resize(m, Image.LANCZOS)
    a = np.asarray(r, float)
    fondo = np.full_like(a[..., :3], 235.0)
    alfa = a[..., 3:] / 255
    rgb = a[..., :3] * alfa + fondo * (1 - alfa)
    g = rgb.mean(2)
    gx, gy = np.zeros_like(g), np.zeros_like(g)
    gx[:, 1:-1], gy[1:-1] = np.abs(g[:, 2:] - g[:, :-2]), np.abs(g[2:] - g[:-2])
    bordo = np.maximum(gx, gy) > 26
    f = np.asarray(foto, float) * 0.6 + 100
    f[bordo] = (225, 0, 170)
    o = Image.new("RGB", (m[0] * 2 + 10, m[1]), (255, 255, 255))
    o.paste(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)), (0, 0))
    o.paste(Image.fromarray(rgb.astype(np.uint8)), (m[0] + 10, 0))
    o.save(out)
    print("[foto]", out, o.size)


def raggio(c, px, py):
    """Da dove parte e dove va lo sguardo di quel pixel."""
    d = np.array(c["R"]).T @ np.array([(px - c["dim"][0] / 2) / c["f"], (py - c["dim"][1] / 2) / c["f"], 1.0])
    return np.array(c["c"]), d / np.linalg.norm(d)


def misura(M, nome, px, py, y0, z0, y1, z1):
    o, d = raggio(M.camere()["foto"][nome], px, py)
    n = np.array([0, z1 - z0, y0 - y1])
    p = o + d * (n @ (np.array([0, y0, z0]) - o) / (n @ d))
    print(f"[foto] {nome} ({px:.0f}, {py:.0f}): x {p[0]:+.3f}  y {p[1]:+.3f}  z {p[2]:.3f}")
    return p


def punto(M, viste):
    A, b, r = np.zeros((3, 3)), np.zeros(3), []
    for nome, px, py in viste:
        o, d = raggio(M.camere()["foto"][nome], px, py)
        q = np.eye(3) - np.outer(d, d)
        A, b = A + q, b + q @ o
        r.append((o, d))
    p = np.linalg.solve(A, b)
    print(f"[foto] x {p[0]:+.3f}  y {p[1]:+.3f}  z {p[2]:.3f}   scarto", ", ".join(f"{np.linalg.norm(np.cross(p - o, d)) * 1000:.0f} mm" for o, d in r))
    return p


def davanti_al_fondo(f):
    """Sagoma di un mezzo su un fondo liscio ma non bianco (sfumato, grigio, azzurro): il fondo è una superficie di colore di terzo grado,
    ricavata dai pixel stessi scartando a giri quelli che non ci stanno; è mezzo tutto quello che dal bordo della foto non si raggiunge."""
    h, w = f.shape[:2]
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    A = np.stack([x ** i * y ** j for i in range(4) for j in range(4 - i)], -1)
    ok = (f.mean(2) > 150) & (f.max(2) - f.min(2) < 60)
    for soglia in (45, 30, 22, 22):
        k = np.linalg.lstsq(A[ok][::7], f[ok][::7], rcond=None)[0]
        scarto = np.abs(f - A @ k).max(2)
        ok = scarto < soglia
    m = Image.new("L", (w + 2, h + 2), 255)                            # un giro di fondo attorno, da cui parte il secchiello
    m.paste(Image.fromarray(np.uint8((scarto < 26) * 255)), (1, 1))
    ImageDraw.floodfill(m, (0, 0), 128)
    return np.asarray(m)[1:-1, 1:-1] != 128


def combacia(M, nome, render, largo=1000, maschera=None):
    """Sagoma della foto (tutto quello che non è fondo) contro sagoma del render. Con "fondo": "sfumato" nel JSON il fondo non è bianco: si
    ricava dalla foto e si confrontano le sagome piene, senza i buchi. I vuoti stretti si chiudono in tutte e due, le ruote contano
    piene. `maschera`: immagine di controllo, rosso = solo modello, blu = solo foto. Stampa la parte in comune e di quanto il contorno del modello sta lontano da quello della foto."""
    foto = M.immagine(nome)
    k = largo / foto.width
    m = (largo, round(foto.height * k))
    f = np.asarray(foto.resize(m, Image.LANCZOS), float)
    sfumato = M.d.get("fondo") == "sfumato"
    a = Image.fromarray(np.uint8((davanti_al_fondo(f) if sfumato else (f.max(2) - f.min(2) > 30) | (f.mean(2) < 165)) * 255))
    b = Image.fromarray(np.uint8((np.asarray(Image.open(render).convert("RGBA").resize(m, Image.LANCZOS))[..., 3] > 127) * 255))

    def chiudi(i, n=9):
        q = ImageOps.expand(i, n, 0).filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.MinFilter(n))
        return np.asarray(q.crop((n, n, n + i.width, n + i.height))) > 0
    a, b = chiudi(a), chiudi(b)
    if sfumato:                                                        # i buchi pieni in tutte e due
        q = Image.new("L", (m[0] + 2, m[1] + 2), 0)
        q.paste(Image.fromarray(np.uint8(b * 255)), (1, 1))
        ImageDraw.floodfill(q, (0, 0), 128)
        b = np.asarray(q)[1:-1, 1:-1] != 128
    c = M.camere()["foto"][nome]
    for y, rr in ((-M.d["passo"] / 2, M.raggio["ant"]), (M.d["passo"] / 2, M.raggio["post"])):     # dentro i cerchi conterebbe solo dove cade ogni raggio
        g = [(0.0, y + 0.85 * rr * np.cos(u), rr * (1 + 0.85 * np.sin(u))) for u in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
        q = (np.array(g) - c["c"]) @ np.array(c["R"]).T
        q = [(float(p[0] / p[2] * c["f"] + c["dim"][0] / 2) * k, float(p[1] / p[2] * c["f"] + c["dim"][1] / 2) * k) for p in q]
        i = Image.new("L", m)
        ImageDraw.Draw(i).polygon(q, fill=255)
        a, b = a | (np.asarray(i) > 0), b | (np.asarray(i) > 0)
    for x0, y0, x1, y1 in M.d["foto"][nome].get("togli", []):
        z = (slice(int(y0 * k), int(y1 * k)), slice(int(x0 * k), int(x1 * k)))
        a[z] = b[z] = False
    if maschera:
        Image.fromarray(np.uint8(np.stack([255 - 200 * a, 255 - 200 * (a | b) + 0 * a, 255 - 200 * b], -1))).save(maschera)

    def bordo(g):
        q = np.zeros_like(g)
        q[1:-1, 1:-1] = g[1:-1, 1:-1] & ~(g[:-2, 1:-1] & g[2:, 1:-1] & g[1:-1, :-2] & g[1:-1, 2:])
        return np.argwhere(q).astype(float)
    A, B = bordo(a), bordo(b)
    d = np.concatenate([np.sqrt(((B[i:i + 500, None] - A[None]) ** 2).sum(2)).min(1) for i in range(0, len(B), 500)])
    mm = 1000 * abs(np.linalg.norm(c["c"])) / (c["f"] * k)              # quanto vale un pixel alla distanza del mezzo
    print(f"[foto] {nome}: sagome in comune {100 * (a & b).sum() / (a | b).sum():.1f}%, contorno lontano {np.median(d) * mm:.0f} mm (metà), {np.percentile(d, 90) * mm:.0f} mm (nove decimi)")
    return a, b


def profili(M, letture, out):
    """I profili letti sulle viste raddrizzate (`piano`), portati alla larghezza vera del pezzo e in metri. File delle letture:
    {"viste": {"motore_dx": {"foto": "g1", "x": -0.11, "y0": -0.33, "z0": 0.13, "y1": 0.30, "z1": 0.75, "ppm": 3072}, ...},
     "profili": {"coperchio_cambio": ["motore_dx", -0.082, [[235, 870], [335, 868], ...]], ...}}
    y0 z0 y1 z1 sono quelli dati a `piano`; ppm = pixel per metro dell'immagine su cui si è letto (se la si è guardata rimpicciolita, meno
    di quelli chiesti). La x del profilo è quella vera del pezzo: un numero, o una per punto (tubi che girano)."""
    with open(letture, encoding="utf-8") as f:
        d = json.load(f)
    r = {}
    for nome, (vista, x, px) in d["profili"].items():
        v = d["viste"][vista]
        c, lato = M.camere()["foto"][v["foto"]], M.d["foto"][v["foto"]]["lato"]
        a, b, su = min(v["y0"], v["y1"]), max(v["y0"], v["y1"]), max(v["z0"], v["z1"])
        xs = x if isinstance(x, list) else [x] * len(px)
        q = []
        for (u, w), xv in zip(px, xs, strict=True):
            p = np.array([v["x"], a + u / v["ppm"] if lato > 0 else b - u / v["ppm"], su - w / v["ppm"]])
            o = np.array(c["c"])
            p = o + (p - o) * (xv - o[0]) / (p[0] - o[0])                  # lungo lo sguardo, fino alla x vera
            q.append([round(float(xv), 4), round(float(p[1]), 4), round(float(p[2]), 4)] if isinstance(x, list) else [round(float(p[1]), 4), round(float(p[2]), 4)])
        r[nome] = q
    with open(out, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f'"{k}": {json.dumps(q)}' for k, q in r.items()) + "\n}\n")
    print("[foto]", out, len(r), "profili")


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    dove = None
    if "--cartella" in a:
        i = a.index("--cartella")
        dove = a[i + 1]
        del a[i:i + 2]
    if len(a) < 2:
        raise SystemExit(__doc__)
    M = Misure(a[1], dove)
    if a[0] == "camere":
        risolvi(M)
    elif a[0] == "griglia":
        griglia(M, a[2], a[3], *map(int, a[4:]))
    elif a[0] == "piano":
        piano(M, a[2], float(a[3]), a[4], *map(float, a[5:]))
    elif a[0] == "sovrapponi":
        sovrapponi(M, *a[2:5], *map(int, a[5:]))
    elif a[0] == "misura":
        misura(M, a[2], *map(float, a[3:9]))
    elif a[0] == "punto":
        punto(M, [(a[i], float(a[i + 1]), float(a[i + 2])) for i in range(2, len(a), 3)])
    elif a[0] == "profili":
        profili(M, a[2], a[3])
    elif a[0] == "combacia":
        combacia(M, a[2], a[3], maschera=a[4] if len(a) > 4 else None)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
