"""
Le andature: come camminano e come stanno fermi i personaggi, dal dataset 100STYLE di Ian Mason (CC BY 4.0, movimenti presi da una
persona vera), portate sullo scheletro del gioco. Senza Blender e senza Unity: scrive direttamente le clip e la tabella.

    python3 Tools/andature_100style.py --scarica <cartella>                prende da Zenodo solo gli stili di STILI (circa 6 MB l'uno)
    python3 Tools/andature_100style.py <cartella> [--solo id1,id2]         rifà clip e tabella
    python3 Tools/andature_100style.py --scarica <cartella> --stili Old,Kick    prende altri stili, per provarli

Scrive:
    Personaggi/Clip/Andatura_<id>_{Fermo,Passo,Corsa,Parla}_Loop.anim
    Resources/Salento/andature.json   id, clip e velocità vere (m/s); la legge Core/Andature.cs

Come funziona:
  1) toglie dalla camminata registrata la direzione e lo spostamento, e trova gli appoggi del piede sinistro;
  2) fra tutti i giri (sinistro -> sinistro) sceglie quello dritto, tipico dello stile e che finisce come è cominciato; il poco che
     avanza lo spalma sul giro, così si ripete senza scatti. Comincia col sinistro avanti come Walk_Loop: se no, passando
     dal passo alla corsa, le gambe si incrociano;
  3) porta le rotazioni sulle nostre ossa partendo dalla posa a T, che i due scheletri hanno uguale;
  4) alza o abbassa il bacino finché il piede più basso tocca terra.
La velocità è quella della registrazione, riportata alle nostre gambe: il gioco sposta il personaggio alla stessa, e i piedi non pattinano.

Uno stile nuovo: una voce in STILI (i 100 nomi sono in Dataset_List.csv), si rilancia con --solo, si guarda con
Tools/anteprima_andature.py e poi si assegna in personaggi.json ("andatura" di un personaggio, "andature" di un archetipo).
"""
import argparse
import io
import json
import multiprocessing
import os
import re
import urllib.request
import uuid
import zipfile

import numpy as np

import fbx_corpo as F

URL = "https://zenodo.org/records/8127870/files/100STYLE.zip"
RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "Salento", "Resources", "Salento")
CLIP = os.path.join(F.PERSONAGGI, "Clip")
FPS = 30

# id: stile = nome in 100STYLE; giri = quanti passi doppi nel ciclo (più di uno per chi cammina a caso: con uno solo si vede che si ripete);
# quanto = quanta parte dello stile si tiene: gli attori calcano la mano, il resto è la camminata normale (Neutral) dello stesso attore; braccia = lo stesso
# per le braccia, 1 dove le mani devono arrivare in un punto preciso (in tasca, giunte, all'orecchio);
# ritmo = quanto più svelto del vero (chi ha registrato cammina piano, in una stanza); passo = ripresa del passo, se non è FW;
# schiena = quanta parte della piega di busto e testa si tiene (1 = tutta); corsa = anche la corsa; parla = busto dello stile e braccia di chi parla; dita = posa delle dita presa da una nostra clip (secondi);
# mani = polsi spostati di (in fuori, su, avanti) metri, quando sui nostri corpi le mani finiscono dentro la pancia o il fianco
STILI = {
    "vecchio":    dict(stile="Old", nome="Curvo e lento", passo="FR", quanto=0.75, sta=0.4, schiena=0.65, parla=True),
    "manidietro": dict(stile="ArmsBehindBack", nome="Mani dietro la schiena", quanto=0.8, braccia=1.0, ritmo=1.15),
    "tasche":     dict(stile="HandsInPockets", nome="Mani in tasca", quanto=0.8, braccia=1.0, ritmo=1.25),
    "robusto":    dict(stile="Heavyset", nome="Grosso e minaccioso", quanto=0.45, ritmo=1.15, dita="pugno"),
    "spavaldo":   dict(stile="Strutting", nome="Spavaldo", quanto=0.5, ritmo=1.2),
    "spallate":   dict(stile="SwingShoulders", nome="A spallate", quanto=0.4, ritmo=1.2),
    "fiero":      dict(stile="Proud", nome="Dritto e fiero", quanto=0.6, ritmo=1.2),
    "marcia":     dict(stile="March", nome="A passo di marcia", quanto=0.7, dita="pugno", mani=(0.03, 0.0, 0.0)),
    "prete":      dict(stile="Monk", nome="Mani giunte davanti", quanto=0.8, braccia=1.0, ritmo=1.35, schiena=0.7, mani=(0.0, 0.02, 0.17)),
    "turista":    dict(stile="LookUp", nome="Naso all'aria", quanto=0.55, ritmo=1.3),
    "telefono":   dict(stile="OnPhoneRight", nome="Al telefono", quanto=0.8, braccia=1.0, ritmo=1.25, dita="telefono"),
    "fretta":     dict(stile="Rushed", nome="Di fretta", quanto=0.6, ritmo=0.9),
    "arrabbiato": dict(stile="Angry", nome="Arrabbiato", quanto=0.55, schiena=0.8, dita="pugno"),
    "triste":     dict(stile="Depressed", nome="Triste", quanto=0.65, ritmo=1.15, schiena=0.65),
    "felice":     dict(stile="Elated", nome="Felice", quanto=0.5),
    "zoppo":      dict(stile="LimpLeft", nome="Zoppica a sinistra", quanto=0.65, ritmo=1.2),
    "inseguito":  dict(stile="Followed", nome="Si guarda alle spalle", quanto=0.7, giri=4),
    "ubriaco":    dict(stile="Drunk", nome="Ubriaco", quanto=0.7, giri=4, corsa=True),
    "furtivo":    dict(stile="Tiptoe", nome="In punta di piedi", quanto=0.7),
}
TESTA = 10.0    # gradi: in 100STYLE tutti, anche chi cammina normale (Neutral), tengono la testa più bassa dei nostri
DITA = {"molle": ("Walk_Loop", 0.0), "pugno": ("Punch_Enter", 9.0), "telefono": ("Idle_TalkingPhone_Loop", 0.5)}

# osso nostro -> osso di 100STYLE. Dopo lo specchio i lati coincidono
MAPPA = {"DEF-hips": "Hips", "DEF-spine.001": "Chest", "DEF-spine.002": "Chest3", "DEF-spine.003": "Chest4", "DEF-neck": "Neck", "DEF-head": "Head"}
for L, S in (("Left", "L"), ("Right", "R")):
    for a, b in (("Collar", "shoulder"), ("Shoulder", "upper_arm"), ("Elbow", "forearm"), ("Wrist", "hand"), ("Hip", "thigh"), ("Knee", "shin"), ("Ankle", "foot"), ("Toe", "toe")):
        MAPPA[f"DEF-{b}.{S}"] = L + a
Z = np.diag([1.0, 1.0, -1.0])


# ---- rotazioni (matrici n x 3 x 3) ----------------------------------------------------------------------------

def asse(k, g):
    c, s, o, u = np.cos(g), np.sin(g), np.zeros_like(g), np.ones_like(g)
    r = {"X": (u, o, o, o, c, -s, o, s, c), "Y": (c, o, s, o, u, o, -s, o, c), "Z": (c, -s, o, s, c, o, o, o, u)}[k]
    return np.stack(r, -1).reshape(np.shape(g) + (3, 3))


def vettore(R):
    """Rotazione -> vettore asse per angolo (angoli sotto i 180 gradi)."""
    c = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1)
    a = np.arccos(c)
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    return v * (np.where(a < 1e-6, 0.5, a / np.maximum(2 * np.sin(a), 1e-9)))[..., None]


def matrice(v):
    a = np.linalg.norm(v, axis=-1)
    k = v / np.maximum(a, 1e-12)[..., None]
    o = np.zeros_like(a)
    K = np.stack([o, -k[..., 2], k[..., 1], k[..., 2], o, -k[..., 0], -k[..., 1], k[..., 0], o], -1).reshape(a.shape + (3, 3))
    return np.eye(3) + np.sin(a)[..., None, None] * K + (1 - np.cos(a))[..., None, None] * (K @ K)


def liscia(x, s):
    """Media pesata (gaussiana) lungo il tempo, coi bordi ripetuti."""
    n = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    p = np.pad(x, [(n, n)] + [(0, 0)] * (x.ndim - 1), mode="edge")
    return np.apply_along_axis(lambda c: np.convolve(c, k / k.sum(), "valid"), 0, p)


# ---- la registrazione -----------------------------------------------------------------------------------------

class Bvh:
    """Una ripresa: rotazioni nel mondo e posizioni di ogni osso, spazio di Unity (x a destra, y su, z avanti, metri)."""
    def __init__(self, percorso, da=0, a=None):
        testa, moto = open(percorso).read().split("MOTION")
        self.nomi, self.su, self.off, pila, dentro = [], [], [], [], False
        for r in testa.splitlines():
            p = r.split()
            if not p:
                continue
            if p[0] in ("ROOT", "JOINT"):
                self.su.append(pila[-1] if pila else -1)
                self.nomi.append(p[1])
            elif p[0] == "End":
                dentro = True
            elif p[0] == "{":
                pila.append(-2 if dentro else len(self.nomi) - 1)
            elif p[0] == "}":
                dentro = False
                pila.pop()
            elif p[0] == "OFFSET" and not dentro:
                self.off.append([float(x) for x in p[1:]])
        righe = moto.strip().split("\n")
        self.fps = round(1 / float(righe[1].split()[-1]))
        d = np.array([r.split() for r in righe[2:][da:a]], float)
        g, self.R, self.P = np.radians(d[:, 3:].reshape(len(d), -1, 3)), {}, {}
        S = np.diag([-1.0, 1.0, 1.0])
        for i, n in enumerate(self.nomi):
            L = asse("Y", g[:, i, 0]) @ asse("X", g[:, i, 1]) @ asse("Z", g[:, i, 2])
            u = self.nomi[self.su[i]] if self.su[i] >= 0 else None
            self.R[n] = self.R[u] @ L if u else L
            self.P[n] = self.P[u] + (self.R[u] @ np.array(self.off[i])) if u else d[:, :3].copy()
        for n in self.nomi:
            self.R[n], self.P[n] = S @ self.R[n] @ S, self.P[n] @ S / 100
        self.n = len(d)
        o = dict(zip(self.nomi, np.abs(self.off)))
        self.gamba = (o["LeftKnee"][1] + o["LeftAnkle"][1]) / 100


def verso(b, i, j):
    """La rotazione che porta la direzione di marcia fra i fotogrammi i e j su +z."""
    d = b.P["Hips"][j] - b.P["Hips"][i]
    return asse("Y", np.array(-np.arctan2(d[0], d[2])))


def passi(b):
    """I fotogrammi in cui il piede sinistro è più avanti del bacino."""
    h, m = b.P["Hips"], b.fps // 2
    v = np.zeros_like(h)
    v[m:-m] = h[2 * m:] - h[:-2 * m]
    v = liscia(v * [1, 0, 1], b.fps / 4)
    v /= np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]
    x = liscia(((b.P["LeftAnkle"] - b.P["RightAnkle"]) * v).sum(1)[:, None], 2)[:, 0]
    k = np.where((x[1:-1] > x[:-2]) & (x[1:-1] >= x[2:]) & (x[1:-1] > 0.4 * np.percentile(x, 95)))[0] + 1
    buoni = []
    for i in k:                                  # due massimi troppo vicini sono lo stesso passo
        if buoni and i - buoni[-1] < 0.35 * b.fps:
            if x[i] > x[buoni[-1]]:
                buoni[-1] = i
        else:
            buoni.append(i)
    return np.array([i for i in buoni if m < i < b.n - m])


CONTA = [n for n in MAPPA.values()]


def diverso(b, i, Yi, j, Yj):
    """Quanto è diversa la posa (e come si sta muovendo) nel fotogramma i da quella in j, in radianti."""
    e = 0.0
    for n in CONTA:
        for k, peso in ((0, 1.0), (4, 0.5), (-4, 0.5)):
            e += peso * float(np.sum(vettore((Yi @ b.R[n][i + k]) @ (Yj @ b.R[n][j + k]).T) ** 2))
    return np.sqrt(e / len(CONTA))


def scegli(b, giri):
    """Il giro migliore: dritto, tipico, e che finisce come è cominciato."""
    k = passi(b)
    c = [(k[i], k[i + giri]) for i in range(len(k) - giri)]
    dur = np.array([j - i for i, j in c]) / b.fps
    via = np.array([np.linalg.norm((b.P["Hips"][j] - b.P["Hips"][i]) * [1, 0, 1]) for i, j in c])
    md, mv = np.median(dur), np.median(via)
    # la posa media dello stile: una braccia-gambe a 8 istanti del giro
    pose = []
    for i, j in c:
        Y = verso(b, i, j)
        pose.append(np.concatenate([(Y @ b.R[n][np.linspace(i, j, 8, endpoint=False).astype(int)]).ravel() for n in CONTA]))
    media, voti = np.median(pose, axis=0), []
    if giri > 1:
        YY, p = srotola(b, 0, b.n)
        via = np.array([p[j][2] - p[i][2] for i, j in c])
        mv = np.median(via)
        lato = np.array([YY[i] @ (b.P["RightHip"][i] - b.P["LeftHip"][i]) for i in range(b.n)])
        torto = np.abs(np.arctan2(-lato[:, 2], lato[:, 0]))          # quanto il bacino è girato rispetto alla strada
        curva_ = np.abs(np.gradient(np.unwrap(np.arctan2(YY[:, 0, 2], YY[:, 0, 0])))) * b.fps
    for q, (i, j) in enumerate(c):
        if giri > 1:                                              # niente dietrofront in mezzo (radianti al secondo)
            voti.append(diverso(b, i, YY[i], j, YY[j]) + curva_[i:j].mean() + 2 * max(0.0, np.percentile(curva_[i:j], 95) - 0.8) + 2 * abs(via[q] / mv - 1)
                        + 4 * max(0.0, torto[i:j].max() - 0.7))
            continue
        Y, m = verso(b, i, j), (i + j) // 2
        Ya, Yb = verso(b, i, m), verso(b, m, j)
        gira = abs(float(vettore(Ya @ Yb.T)[1]))                      # curva fra la prima e la seconda metà
        if abs(dur[q] / md - 1) > 0.25 or abs(via[q] / mv - 1) > 0.25 or gira > 0.30:
            voti.append(9e9)
            continue
        tipico = np.linalg.norm(pose[q] - media) / np.sqrt(len(CONTA) * 8)
        voti.append(diverso(b, i, Y, j, Y) * 1.5 + gira * 0.8 + tipico + abs(dur[q] / md - 1) + abs(via[q] / mv - 1))
    q = int(np.argmin(voti))
    return c[q], voti[q], len(c)


def fermo(b, da=2.6, a=5.0):
    """Il pezzo da fermo che si richiude meglio, fra "da" e "a" secondi."""
    h, lato = b.P["Hips"], b.P["RightHip"] - b.P["LeftHip"]
    yaw = np.unwrap(np.arctan2(-lato[:, 2], lato[:, 0]))
    Y = asse("Y", -yaw)
    x = np.stack([Y @ b.R[n] for n in CONTA], 1).reshape(b.n, -1) / np.sqrt(2 * len(CONTA))     # distanza fra due righe = radianti circa
    f = np.c_[x, 5 * (np.roll(x, -4, 0) - np.roll(x, 4, 0)), 3 * h, yaw]
    meglio = (9e9, None)
    for w in range(int(da * b.fps), min(int(a * b.fps), b.n - 20), 4):
        i = np.arange(8, b.n - w - 8, 4)
        if len(i) == 0:
            break
        e = np.linalg.norm(f[i + w] - f[i], axis=1)
        for q in np.argsort(e)[:6]:                               # fra quelli che si richiudono, quello che si sposta e gira di meno
            k, z = i[q], i[q] + w
            v = e[q] + 1.0 * np.ptp(yaw[k:z]) + 1.0 * np.ptp(h[k:z], axis=0).max()
            if v < meglio[0]:
                meglio = (v, (k, z, asse("Y", np.array(-yaw[k:z].mean()))))
    return meglio[1], meglio[0]


def srotola(b, i, j):
    """Per chi cammina a caso e curva: gira ogni fotogramma sulla direzione del percorso (liscia) e raddrizza la strada.
    Rende rotazioni (una per fotogramma) e posizioni del bacino lungo +z."""
    h = b.P["Hips"]
    v = np.gradient(h, axis=0) * [1, 0, 1]
    s = liscia(v, b.fps * 0.9)
    psi = np.unwrap(np.arctan2(s[:, 0], s[:, 2]))
    Y = asse("Y", -psi)
    p = np.cumsum((Y @ v[:, :, None])[:, :, 0], axis=0)
    p[:, 1] = h[:, 1]
    return Y, p


# ---- sul nostro scheletro -------------------------------------------------------------------------------------

class Scheletro:
    def __init__(self):
        self.c = F.Corpo(os.path.join(F.PERSONAGGI, "uccio.fbx"))
        base = F.Clip("Walk_Loop")
        r, p = base.a(0.0)
        self.fisse = {o: r[o] for o in r}                       # Armature, root e dita: come nella camminata di sempre
        self.riposo = {o: Z @ m[:3, :3] @ Z for o, m in self.c.pose().items()}
        T = self.c.pose()
        self.T = {o: T[o][:3, 3] * [1, 1, -1] for o in T}
        self.su = {o: self.c.ossa[o][0] for o in self.c.ordine}
        self.off = {o: self.riposo[self.su[o]].T @ (self.T[o] - self.T[self.su[o]]) for o in self.c.ordine if self.su[o]}
        # nella posa a T il nostro stinco pende di quasi 5 gradi, quello di 100STYLE è a piombo: senza raddrizzarlo tutti pendono in avanti
        self.dritto = dict(self.riposo)
        for s in "LR":
            v = self.T[f"DEF-foot.{s}"] - self.T[f"DEF-shin.{s}"]
            self.dritto[f"DEF-shin.{s}"] = asse("X", np.array(-np.arctan2(-v[2], -v[1]))) @ self.riposo[f"DEF-shin.{s}"]
        # la suola: tallone, avampiede e punta, appesi al piede e alle dita
        self.suola = []
        for s in "LR":
            f, t = f"DEF-foot.{s}", f"DEF-toe.{s}"
            for osso, p in ((f, self.T[f] * [1, 0, 1] - [0, 0, 0.05]), (t, self.T[t] * [1, 0, 1]), (t, self.T[t] * [1, 0, 1] + [0, 0, 0.08])):
                self.suola.append((osso, self.riposo[osso].T @ (p - self.T[osso])))
        self.gamba = self.T["DEF-thigh.L"][1] - self.T["DEF-foot.L"][1]
        self.dita = {k: {o: q for o, q in F.Clip(n).a(t)[0].items() if "DEF-f_" in o or "DEF-thumb" in o} for k, (n, t) in DITA.items()}

    def mondo(self, W, anca):
        """Posizioni delle ossa date le rotazioni nel mondo e il bacino."""
        P = {"DEF-hips": anca}
        for o in self.c.ordine:
            if o in W and o != "DEF-hips":
                P[o] = P[self.su[o]] + W[self.su[o]] @ self.off[o]
        return P

    def a_terra(self, W, anca, chiuso=True):
        """Il bacino all'altezza giusta: il punto più basso delle suole sta a terra."""
        P = self.mondo(W, anca)
        y = np.min([(P[o] + W[o] @ p)[:, 1] for o, p in self.suola], axis=0)
        n = len(y)
        y = liscia(np.r_[y, y, y][:, None], 1.6)[n:2 * n, 0] if chiuso else liscia(y[:, None], 1.6)[:, 0]
        return anca - np.c_[0 * y, y - 0.006, 0 * y]               # la gomma sta appena sopra: come nelle clip di sempre

    def locali(self, W):
        Q = {}
        for o in W:
            su = self.su[o]
            A = W[su] if su in W else self.riposo[su]
            Q[o] = quaternioni(np.swapaxes(A, -1, -2) @ W[o])
        return Q


def quaternioni(R):
    q = np.array([F.a_quat(m) for m in R])
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    return q


def sposta_mani(sk, W, dove):
    """Sposta i polsi di (in fuori, su, avanti) metri: spalla e gomito li seguono, il gomito resta dalla sua parte, la mano non gira."""
    P = sk.mondo(W, np.zeros((len(W["DEF-hips"]), 3)))
    lungo = lambda v: v / np.linalg.norm(v, axis=1)[:, None]
    for s, segno in (("L", -1), ("R", 1)):
        braccio, avambraccio, mano = (f"DEF-{o}.{s}" for o in ("upper_arm", "forearm", "hand"))
        S, G, M = P[braccio], P[avambraccio], P[mano]
        a, b = np.linalg.norm(G - S, axis=1), np.linalg.norm(M - G, axis=1)
        verso_mano = M + np.array(dove) * [segno, 1, 1] - S
        d = np.minimum(np.linalg.norm(verso_mano, axis=1), (a + b) * 0.995)
        n = lungo(verso_mano)
        fuori = lungo((G - S) - np.sum((G - S) * n, 1)[:, None] * n)        # da che parte piega il gomito
        x = (a * a + d * d - b * b) / (2 * d)
        G2 = S + n * x[:, None] + fuori * np.sqrt(np.maximum(a * a - x * x, 0))[:, None]
        M2 = S + n * d[:, None]
        piano, piano2 = lungo(np.cross(G - S, M - G)), lungo(np.cross(G2 - S, M2 - G2))
        for osso, v, v2 in ((braccio, G - S, G2 - S), (avambraccio, M - G, M2 - G2)):
            terna = [np.stack([lungo(q), k, np.cross(lungo(q), k)], -1) for q, k in ((v, piano), (v2, piano2))]
            W[osso] = terna[1] @ np.swapaxes(terna[0], 1, 2) @ W[osso]


def misurato(sk, W, anca, fase, normale, quanto, braccia):
    """Mescola lo stile con la camminata normale alla stessa fase del passo (0 = piede sinistro tutto avanti), osso per osso rispetto a quello prima."""
    WN, ancaN = normale
    n = len(ancaN)
    x = np.mod(fase, 1.0) * n
    a = np.floor(x).astype(int) % n
    u = (x - np.floor(x))[:, None]
    succ, M = (a + 1) % n, {}
    for o in sk.c.ordine:
        if o not in W:
            continue
        su = sk.su[o]
        if su in W:
            N, L, k = np.swapaxes(WN[su], 1, 2) @ WN[o], np.swapaxes(W[su], 1, 2) @ W[o], braccia if any(q in o for q in ("shoulder", "arm", "hand")) else quanto
        else:
            N, L, k = WN[o], W[o], quanto
        N = N[a] @ matrice(vettore(np.swapaxes(N[a], 1, 2) @ N[succ]) * u)
        R = N @ matrice(vettore(np.swapaxes(N, 1, 2) @ L) * k)
        M[o] = M[su] @ R if su in W else R
    return M, anca * quanto + (ancaN[a] * (1 - u) + ancaN[succ] * u) * (1 - quanto)


def ciclo(b, sk, i, j, Y, cammina, ritmo=1.0, giri=1, schiena=1.0, mani=None, quanto=1.0, braccia=None, normale=None):
    """Fotogrammi i..j della ripresa -> rotazioni nel mondo delle nostre ossa e bacino, a FPS, chiuso su se stesso."""
    n = max(2, round((j - i) / b.fps * FPS / ritmo))
    t = np.linspace(i, j, n + 1)
    a = np.minimum(np.floor(t).astype(int), b.n - 2)
    u = (t - a)[:, None]
    k = np.linspace(-0.5, 0.5, n + 1)[:, None]
    W = {}
    if giri > 1:
        YY, h = srotola(b, i, j)
        Ya, Yb = YY[a], YY[a + 1]
    else:
        h, Ya, Yb = b.P["Hips"] @ Y.T, Y, Y
    for nostro, suo in MAPPA.items():
        A, B = Ya @ b.R[suo][a], Yb @ b.R[suo][a + 1]
        R = matrice(vettore(B @ np.swapaxes(A, 1, 2)) * u) @ A
        scarto = vettore(R[-1] @ R[0].T)
        R = matrice(-scarto * k) @ R                              # metà dello scarto all'inizio, metà alla fine: il giro si chiude
        if schiena != 1.0 and any(x in nostro for x in ("spine", "neck", "head")):
            R = matrice(vettore(R) * schiena)
        if nostro in ("DEF-neck", "DEF-head"):
            R = R @ asse("X", np.array(-np.radians(TESTA)))
        W[nostro] = (R @ sk.dritto[nostro])[:-1]
    p = h[a] * (1 - u) + h[a + 1] * u
    via = p[-1] - p[0]
    p = p - (k + 0.5) * via                                       # sul posto, e richiuso anche in altezza
    p = p[:-1] - p[:-1].mean(0) * [1, 0, 1]
    s = sk.gamba / b.gamba
    p, strada = p * s, np.linalg.norm(via[[0, 2]]) * s if cammina else 0.0
    if normale:
        segni = [i] + [k for k in passi(b) if i < k < j] + [j] if cammina else [i, j]        # un passo doppio dopo l'altro: a caso non durano uguale
        fase = np.interp(t[:-1], segni, np.arange(len(segni)))
        W, p = misurato(sk, W, p, fase, normale[:2], quanto, quanto if braccia is None else braccia)
        strada = strada * quanto + normale[2] * (len(segni) - 1) * (1 - quanto)
    if mani:
        sposta_mani(sk, W, mani)
    return W, sk.a_terra(W, p), n / FPS, strada / (n / FPS)


# ---- il file di Unity -----------------------------------------------------------------------------------------

def num(x):
    s = ("%.6f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def curva(percorso, tempi, v, tolleranza=0.0):
    """Una curva con le tangenti del ciclo; v: (chiavi, 3 o 4), prima e ultima uguali. Tiene solo le chiavi che servono a restare
    entro la tolleranza."""
    n, c = len(tempi), "xyzw"[:v.shape[1]]
    d = np.zeros_like(v)
    if n > 2:
        d[1:-1] = (v[2:] - v[:-2]) / (tempi[2:] - tempi[:-2])[:, None]
        d[0] = d[-1] = (v[1] - v[0] + v[-1] - v[-2]) / (tempi[1] - tempi[0] + tempi[-1] - tempi[-2])
    if tolleranza and n > 4:
        tieni = [0, n // 2, n - 1]
        # chi fa una volta sola non ha un giro da chiudere, ma le tangenti ai capi vanno bene lo stesso: comincia e finisce fermo
        while len(tieni) < n:
            q = np.clip(np.searchsorted(tieni, np.arange(n), "right") - 1, 0, len(tieni) - 2)
            i, j = np.array(tieni)[q], np.array(tieni)[q + 1]
            L = (tempi[j] - tempi[i])[:, None]
            u = (tempi - tempi[i])[:, None] / L
            h = (2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * L * d[i] + (3 * u ** 2 - 2 * u ** 3) * v[j] + (u ** 3 - u ** 2) * L * d[j]
            e = np.linalg.norm(h - v, axis=1)
            if e.max() < tolleranza:
                break
            tieni = sorted(tieni + [int(e.argmax())])
        tempi, v, d = tempi[tieni], v[tieni], d[tieni]
    terzo = "{" + ", ".join(k + ": 0.33333334" for k in c) + "}"
    f = lambda q: "{" + ", ".join(f"{k}: {num(x)}" for k, x in zip(c, q)) + "}"
    r = ["  - curve:", "      serializedVersion: 2", "      m_Curve:"]
    for t, q, s in zip(tempi, v, d):
        r += ["      - serializedVersion: 3", f"        time: {num(t)}", f"        value: {f(q)}", f"        inSlope: {f(s)}", f"        outSlope: {f(s)}",
              "        tangentMode: 0", "        weightedMode: 0", f"        inWeight: {terzo}", f"        outWeight: {terzo}"]
    return r + ["      m_PreInfinity: 2", "      m_PostInfinity: 2", "      m_RotationOrder: 4", f"    path: {percorso}"]


class Stampo:
    """Walk_Loop.anim fa da stampo: stesse ossa, stesso ordine, stessi collegamenti; cambiano solo le chiavi.
    Le curve dell'editor (m_EditorCurves, tre quarti del file) non si scrivono: servono solo alla finestra Animation."""
    def __init__(self):
        self.t = open(os.path.join(CLIP, "Walk_Loop.anim"), encoding="utf-8").read()
        self.percorsi = F.Clip("Walk_Loop").percorsi
        self.ordine = [r.strip()[6:] for r in self.pezzo("m_RotationCurves").splitlines() if r.startswith("    path:")]
        self.pos = [r.strip()[6:] for r in self.pezzo("m_PositionCurves").splitlines() if r.startswith("    path:")]

    def pezzo(self, nome):
        i = self.t.index(f"  {nome}:")
        m = re.compile(r"^  m_\w+:", re.M).search(self.t, i + 3)
        return self.t[i:m.start()]

    def scrivi(self, nome, durata, Q, anca, fisse, giro=True):
        """giro = la clip si ripete: si chiude sulla prima posa. Se no finisce sull'ultima."""
        n = len(anca) if giro else len(anca) - 1
        tempi, due = np.linspace(0, durata, n + 1), np.array([0.0, durata])
        chiudi = lambda v: v if not giro else np.r_[v, v[:1] * (1 if v.shape[1] == 3 or v[0] @ v[-1] >= 0 else -1)]
        r = []
        for p in self.ordine:
            o = p.split("/")[-1]
            r += curva(p, tempi, chiudi(Q[o]), 0.0015 if any(x in o for x in ("hips", "thigh", "shin", "foot")) else 0.004) if o in Q else curva(p, due, np.array([fisse[o]] * 2))
        q = []
        for p in self.pos:
            q += curva(p, tempi, chiudi(anca), 0.0015) if p.endswith("DEF-hips") else curva(p, due, np.zeros((2, 3)))
        fine = num(durata)
        scala = re.sub(r"time: 1\.3333334", f"time: {fine}", self.pezzo("m_ScaleCurves"))
        t = self.t[:self.t.index("  m_EditorCurves:")]
        t = t.replace(self.pezzo("m_RotationCurves"), "  m_RotationCurves:\n" + "\n".join(r) + "\n")
        t = t.replace(self.pezzo("m_PositionCurves"), "  m_PositionCurves:\n" + "\n".join(q) + "\n")
        t = t.replace(self.pezzo("m_ScaleCurves"), scala)
        t = t.replace("m_Name: Walk_Loop", "m_Name: " + nome).replace("m_SampleRate: 24", f"m_SampleRate: {FPS}").replace("m_StopTime: 1.3333334", "m_StopTime: " + fine)
        if not giro:
            t = t.replace("m_LoopTime: 1", "m_LoopTime: 0")
        t += "  m_EditorCurves: []\n  m_EulerEditorCurves: []\n  m_HasGenericRootTransform: 0\n  m_HasMotionFloatCurves: 0\n  m_Events: []\n"
        dove = os.path.join(CLIP, nome + ".anim")
        open(dove, "w", encoding="utf-8", newline="\n").write(t)
        if not os.path.exists(dove + ".meta"):                    # l'id viene dal nome: rifatta altrove, la clip resta la stessa
            g = uuid.uuid5(uuid.NAMESPACE_URL, "salento/andature/" + nome).hex
            open(dove + ".meta", "w", newline="\n").write(f"fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: 7400000\n"
                                                          "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def parla(sk, W, anca, durata):
    """Chi parla resta nella posa dello stile (gambe, busto, testa); le braccia sono quelle di Idle_Talking_Loop, appese a quel busto."""
    c = F.Clip("Idle_Talking_Loop")
    n = round(c.fine * FPS)
    k = (np.arange(n) / n * len(anca)).astype(int) % len(anca)
    f = np.arange(n) / n * len(anca) - np.floor(np.arange(n) / n * len(anca))
    succ, W2 = (k + 1) % len(anca), {}
    for o, R in W.items():
        W2[o] = matrice(vettore(R[succ] @ np.swapaxes(R[k], 1, 2)) * f[:, None]) @ R[k]
    Q = sk.locali(W2)
    pose = [c.a(i / FPS)[0] for i in range(n)]
    for o in pose[0]:
        if any(x in o for x in ("shoulder", "upper_arm", "forearm", "hand", "DEF-f_", "thumb")):
            q = np.array([p[o] for p in pose])
            Q[o] = quaternioni(np.array([F.da_quat(x) for x in q]))
    return Q, sk.a_terra(W2, anca[k] * (1 - f[:, None]) + anca[succ] * f[:, None]), c.fine


# ---- scaricare ------------------------------------------------------------------------------------------------

class Remoto(io.RawIOBase):
    """Il file su Zenodo letto a pezzi: dallo zip di 1,5 GB si prendono solo gli stili che servono."""
    def __init__(self):
        self.p, self.n = 0, int(urllib.request.urlopen(urllib.request.Request(URL, method="HEAD"), timeout=60).headers["Content-Length"])

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.p

    def seek(self, o, w=0):
        self.p = (0, self.p, self.n)[w] + o
        return self.p

    def readinto(self, b):
        if self.p >= self.n:
            return 0
        r = urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={self.p}-{min(self.n, self.p + len(b)) - 1}"}), timeout=120)
        if r.status != 206:
            raise RuntimeError("il sito non dà pezzi di file: scaricare lo zip a mano da " + URL)
        d = r.read()
        b[:len(d)] = d
        self.p += len(d)
        return len(d)


def scarica(cartella, stili):
    os.makedirs(cartella, exist_ok=True)
    z = zipfile.ZipFile(io.BufferedReader(Remoto(), 1 << 21))
    for i in z.infolist():
        p = i.filename.split("/")
        vuole = p[0] == "100STYLE" and (i.filename.endswith(".csv") or (len(p) == 3 and p[1] in stili and p[2].endswith(("_FW.bvh", "_FR.bvh", "_ID.bvh"))))
        dove = os.path.join(cartella, os.path.basename(i.filename))
        if vuole and not (os.path.exists(dove) and os.path.getsize(dove) == i.file_size):
            open(dove, "wb").write(z.read(i))
            print("PRESO", os.path.basename(dove), flush=True)


# ---- tutto insieme --------------------------------------------------------------------------------------------

def fai(cartella, id, sk, stampo):
    v = STILI[id]
    righe = open(os.path.join(cartella, "Frame_Cuts.csv"), encoding="utf-8-sig").read().split("\n")
    colonne = righe[0].strip().split(",")
    tagli = {r.split(",")[0]: dict(zip(colonne, r.strip().split(","))) for r in righe[1:]}
    taglio = tagli[v["stile"]]
    apri = lambda k: Bvh(os.path.join(cartella, f"{v['stile']}_{k}.bvh"), int(taglio[k + "_START"]), int(taglio[k + "_STOP"]))
    dita = v.get("dita", "molle")
    fisse = {**sk.fisse, **sk.dita["molle"], **{o: q for o, q in sk.dita[dita].items() if dita != "telefono" or ".R" in o}}
    voce = {"id": id, "nome": v["nome"], "giri": v.get("giri", 1)}

    def metti(tipo, W, anca, durata, Q=None):
        nome = f"Andatura_{id}_{tipo}_Loop"
        stampo.scrivi(nome, durata, Q or sk.locali(W), anca_locale(anca), fisse)
        voce[tipo.lower()] = nome

    def normale(k):
        """La stessa ripresa fatta dall'attore senza stile: rotazioni, bacino e metri per passo doppio."""
        b = Bvh(os.path.join(cartella, f"Neutral_{k}.bvh"), int(tagli["Neutral"][k + "_START"]), int(tagli["Neutral"][k + "_STOP"]))
        if k == "ID":
            (i, j, Y), _ = fermo(b)
        else:
            (i, j), _, _ = scegli(b, 1)
            Y = verso(b, i, j)
        W, anca, durata, vel = ciclo(b, sk, i, j, Y, k != "ID")
        return W, anca, vel * durata

    come = dict(schiena=v.get("schiena", 1.0), quanto=v["quanto"], braccia=v.get("braccia"))
    b = apri("ID")
    (i, j, Y), voto = fermo(b)
    W, anca, durata, _ = ciclo(b, sk, i, j, Y, False, mani=v.get("mani"), normale=normale("ID"), **{**come, "quanto": v.get("sta", v["quanto"])})
    metti("Fermo", W, anca, durata)
    detto = f"{id:11s} {v['stile']:15s} fermo {durata:.1f} s (scarto {voto:.2f})"
    if v.get("parla"):
        Q, a2, d2 = parla(sk, W, anca, durata)
        metti("Parla", None, a2, d2, Q)
    for tipo, k, campo in (("Passo", v.get("passo", "FW"), "velocita"), ("Corsa", "FR", "velocitaCorsa")):
        if tipo == "Corsa" and not v.get("corsa"):
            continue
        b = apri(k)
        (i, j), voto, quanti = scegli(b, v.get("giri", 1))
        W, anca, durata, vel = ciclo(b, sk, i, j, verso(b, i, j), True, v.get("ritmo", 1.0) if tipo == "Passo" else 1.0, v.get("giri", 1),
                                     mani=v.get("mani") if tipo == "Passo" else None, normale=normale("FW" if tipo == "Passo" else "FR"), **come)
        metti(tipo, W, anca, durata)
        voce[campo] = round(vel, 2)
        detto += f" | {tipo.lower()} {durata:.2f} s a {vel:.2f} m/s (scarto {voto:.2f}, fra {quanti})"
    print(detto, flush=True)
    return voce


def anca_locale(p):
    """Il bacino nel sistema di Armature/root, che è girato: come lo vuole la clip (x a sinistra, y indietro, z in giù)."""
    return p @ RADICE_OSSO


RADICE_OSSO = None


def uno(x):
    global RADICE_OSSO
    sk = Scheletro()
    RADICE_OSSO = sk.riposo["root"]
    return fai(x[0], x[1], sk, Stampo())


def main():
    a = argparse.ArgumentParser()
    a.add_argument("cartella")
    a.add_argument("--scarica", action="store_true")
    a.add_argument("--stili", default="")
    a.add_argument("--solo", default="")
    a = a.parse_args()
    if a.scarica:
        return scarica(a.cartella, a.stili.split(",") if a.stili else ["Neutral"] + [v["stile"] for v in STILI.values()])
    tabella = os.path.join(RADICE, "andature.json")
    vecchie = {}
    if os.path.exists(tabella):
        vecchie = {v["id"]: v for v in json.load(open(tabella, encoding="utf-8"))["andature"]}
    solo = a.solo.split(",") if a.solo else list(STILI)
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        for voce in pool.imap(uno, [(a.cartella, id) for id in solo]):
            vecchie[voce["id"]] = voce
    righe = ",\n".join("    " + json.dumps(vecchie[k], ensure_ascii=False) for k in STILI if k in vecchie)
    nota = ("Come camminano i personaggi: clip in Personaggi/Clip e velocità vere in m/s. La scrive Tools/andature_100style.py, non si tocca a mano. "
            "Movimenti dal dataset 100STYLE di Ian Mason (CC BY 4.0).")
    open(tabella, "w", encoding="utf-8", newline="\n").write('{\n  "note": ' + json.dumps(nota, ensure_ascii=False) + ',\n  "andature": [\n' + righe + "\n  ]\n}\n")


if __name__ == "__main__":
    main()
