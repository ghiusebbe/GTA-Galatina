"""
I gesti dei dialoghi: chi parla, chi ascolta, chi annuisce, dalle animazioni di Microsoft Rocketbox (MIT), portati sullo scheletro del
gioco con le dita. Senza Blender e senza Unity: scrive le clip, la tabella e gli stati del controller.

    python3 Tools/gesti_rocketbox.py <cartella Microsoft-Rocketbox> [--solo Discorre1,Annuisce1]
    python3 Tools/gesti_rocketbox.py --controller        rimette solo gli stati in Personaggio.controller

Di Rocketbox servono Assets/Animations e i due corpi Adults/Male_Adult_01 e Female_Adult_01. Tutto il deposito pesa troppo:
    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox
    cd Microsoft-Rocketbox; git sparse-checkout set --no-cone /Assets/Animations/ /Assets/Avatars/Adults/Male_Adult_01/ /Assets/Avatars/Adults/Female_Adult_01/
    git checkout

Scrive:
    Personaggi/Clip/Gesto_<id>[_Loop].anim
    Resources/Salento/gesti.json          la legge Core/Gesti.cs, e Editor/PersonaAnimator.cs quando rifà il controller
    Personaggi/Personaggio.controller     uno stato per gesto, col nome del gesto

Come funziona:
  1) i nostri corpi sono quelli di Rocketbox messi a braccia aperte da rig_ual.py: rifatta la stessa messa in posa, le rotazioni passano
     da uno scheletro all'altro senza errori;
  2) le riprese durano mezzo minuto: per i gesti che si ripetono sceglie il pezzo che finisce come è cominciato, comincia con le mani
     basse e non si agita (all'utente i gesti da teatro non piacciono);
  3) il giro di chi parla comincia un attimo prima che la mano si alzi: le battute durano 2-4 secondi;
  4) "quanto" avvicina il gesto alla posa di riposo: 1 = com'è stato registrato.

Un gesto nuovo: una voce in GESTI, si rilancia con --solo, si guarda con
    blender -b --python Tools/anteprima_andature.py -- <uscita.png> uccio:Gesto_<id>_Loop --clip
Provati e scartati: thoughtful_01 (la mano copre la faccia o entra nella pancia) e m_gestic_talk_angry_01 (troppo da teatro).
"""
import argparse
import glob
import json
import multiprocessing
import os
import re
import sys
import uuid

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import andature_100style as A
import fbx_corpo as F

CONTROLLER = os.path.join(F.PERSONAGGI, "Personaggio.controller")
TABELLA = os.path.join(A.RADICE, "gesti.json")
FPS = 30

# id = nome dello stato nel controller. chi: "parla" e "ascolta" si ripetono, "mossa" si fa una volta sola. lei = la versione per le donne di un altro gesto.
# da: una ripresa di Rocketbox, o "=" e una clip che abbiamo già (libreria di Quaternius): se ne prende il busto, sulle gambe di chi sta fermo normale.
# umore: quelli dei "mood" delle battute (vuoto = tono normale); per chi ascolta è l'umore di chi parla, per una mossa che cosa vuol dire (si, no, boh). sec = durata cercata nella ripresa
GESTI = {
    "Discorre1":        dict(da="m_gestic_talk_neutral_01", chi="parla", nome="Parla tranquillo"),
    "Discorre2":        dict(da="m_gestic_talk_neutral_02", chi="parla", nome="Parla tranquillo, mani più vicine"),
    "Discorre3":        dict(da="m_gestic_talk_relaxed_01", chi="parla", nome="Parla rilassato", quanto=0.85),
    "Discorre4":        dict(da="m_gestic_talk_relaxed_02", chi="parla", nome="Spiega con calma", quanto=0.85),
    "Discorre5":        dict(da="m_gestic_talk_self_assured_01", chi="parla", nome="Parla sicuro di sé", quanto=0.85),
    "Discorre1_lei":    dict(da="f_gestic_talk_neutral_01", chi="parla", nome="Lei parla tranquilla"),
    "Discorre2_lei":    dict(da="f_gestic_talk_neutral_02", chi="parla", nome="Lei parla, mani basse"),
    "Discorre3_lei":    dict(da="f_gestic_talk_relaxed_02", chi="parla", nome="Lei spiega con calma"),
    "Protesta":         dict(da="m_gestic_talk_angry_02", chi="parla", umore="arrabbiato", nome="Protesta", quanto=0.65),
    "Protesta_lei":     dict(da="f_gestic_talk_angry_01", chi="parla", umore="arrabbiato", nome="Lei protesta"),
    "Accusa":           dict(da="=Arrabbiato_Loop", chi="parla", umore="arrabbiato", nome="Punta il dito", quanto=0.85),
    "Agitato":          dict(da="m_gestic_talk_nervous_01", chi="parla", umore="paura", nome="Parla agitato", quanto=0.85),
    "Agitato_lei":      dict(da="f_gestic_talk_nervous_01", chi="parla", umore="paura", nome="Lei parla agitata"),
    "Supplica":         dict(da="=Implora_Loop", chi="parla", umore="paura", nome="Prega a mani giunte", quanto=0.85),
    "Abbattuto":        dict(da="=Triste_Loop", chi="parla", umore="triste", nome="A testa bassa", quanto=0.55),
    "Manineicapelli":   dict(da="=Disperato_Loop", chi="parla", umore="disperato", nome="Mani nei capelli"),
    "Ridacchia":        dict(da="m_gestic_laugh_low", chi="parla", umore="felice", nome="Ridacchia", quanto=0.85, sec=(4, 7)),
    "Ridacchia_lei":    dict(da="f_gestic_laugh_low", chi="parla", umore="felice", nome="Lei ridacchia", quanto=0.85, sec=(4, 7)),
    "Ascolta1":         dict(da="m_gestic_listen_neutral_01", chi="ascolta", nome="Ascolta"),
    "Ascolta2":         dict(da="m_gestic_listen_neutral_02", chi="ascolta", nome="Ascolta spostando il peso"),
    "Ascolta3":         dict(da="m_gestic_listen_relaxed_01", chi="ascolta", nome="Ascolta rilassato"),
    "Ascolta1_lei":     dict(da="f_gestic_listen_neutral_01", chi="ascolta", nome="Lei ascolta"),
    "Ascolta2_lei":     dict(da="f_gestic_listen_neutral_02", chi="ascolta", nome="Lei ascolta spostando il peso"),
    "AscoltaTeso":      dict(da="m_gestic_listen_nervous_01", chi="ascolta", umore="arrabbiato", nome="Ascolta teso", quanto=0.85),
    "AscoltaTeso_lei":  dict(da="f_gestic_listen_nervous_01", chi="ascolta", umore="arrabbiato", nome="Lei ascolta tesa", quanto=0.85),
    "Annuisce1":        dict(da="m_gestic_listen_accept_01", chi="mossa", umore="si", nome="Annuisce"),
    "Annuisce2":        dict(da="m_gestic_listen_accept_04", chi="mossa", umore="si", nome="Annuisce due volte"),
    "Annuisce1_lei":    dict(da="f_gestic_listen_accept_03", chi="mossa", umore="si", nome="Lei annuisce"),
    "Nega1":            dict(da="m_gestic_listen_deny_01", chi="mossa", umore="no", nome="Fa no con la testa"),
    "Nega1_lei":        dict(da="f_gestic_listen_deny_02", chi="mossa", umore="no", nome="Lei fa no con la testa"),
    "Stupito":          dict(da="=Sorpreso", chi="mossa", umore="sorpreso", nome="Resta sorpreso", quanto=0.45),
    "Scrolla1":         dict(da="m_gestic_shrug_01", chi="mossa", umore="boh", nome="Alza appena le spalle"),
    "Scrolla1_lei":     dict(da="f_gestic_shrug_01", chi="mossa", umore="boh", nome="Lei alza appena le spalle"),
}
RIPOSO = {"m": "m_idle_breathe_01", "f": "f_idle_breathe_01"}
GAMBE = ("thigh", "shin", "foot", "toe")
CORPI = {"m": "Male_Adult_01", "f": "Female_Adult_01"}

# ossa di Rocketbox (Biped) -> nostre, e verso quale osso puntano: come in rig_ual.py
MAPPA = {"Pelvis": "DEF-hips", "Spine": "DEF-spine.001", "Spine1": "DEF-spine.002", "Spine2": "DEF-spine.003", "Neck": "DEF-neck", "Head": "DEF-head"}
PUNTA = {"Spine": "Spine1", "Spine1": "Spine2", "Spine2": "Neck", "Neck": "Head"}
for S in "LR":
    for m, u in (("Clavicle", "shoulder"), ("UpperArm", "upper_arm"), ("Forearm", "forearm"), ("Hand", "hand"), ("Thigh", "thigh"), ("Calf", "shin"),
                 ("Foot", "foot"), ("Toe0", "toe")):
        MAPPA[f"{S} {m}"] = f"DEF-{u}.{S}"
    for x, y in (("Clavicle", "UpperArm"), ("UpperArm", "Forearm"), ("Forearm", "Hand"), ("Hand", "Finger2"), ("Thigh", "Calf"), ("Calf", "Foot"), ("Foot", "Toe0")):
        PUNTA[f"{S} {x}"] = f"{S} {y}"
    for k, f in enumerate(("thumb", "index", "middle", "ring", "pinky")):
        for i, fine in enumerate(("", "1", "2")):
            MAPPA[f"{S} Finger{k}{fine}"] = f"DEF-thumb.0{i + 1}.{S}" if f == "thumb" else f"DEF-f_{f}.0{i + 1}.{S}"
        PUNTA[f"{S} Finger{k}"], PUNTA[f"{S} Finger{k}1"] = f"{S} Finger{k}1", f"{S} Finger{k}2"
C = np.diag([-1.0, 1.0, 1.0])       # l'FBX è destrorso (sinistra = +x), Unity no


def eulero(e):
    """Angoli di Eulero XYZ dell'FBX (n x 3, gradi) -> matrici."""
    e = np.radians(np.atleast_2d(e))
    return A.asse("Z", e[:, 2]) @ A.asse("Y", e[:, 1]) @ A.asse("X", e[:, 0])


class Ripresa:
    """Un FBX di Rocketbox: rotazioni e posizioni nel mondo di ogni osso, spazio di Unity (metri). Senza animazione, la posa del file."""
    def __init__(self, percorso):
        f = F.Fbx(percorso)
        ogg, su, nodo, curve = {o.id: o for o in f.oggetti}, {}, {}, []
        for l in f.legami:
            a, b = ogg.get(l.p(1)), ogg.get(l.p(2))
            if a is None or b is None:
                continue
            if a.nome == "Model" and b.nome == "Model":
                su[a.etichetta] = b.etichetta
            elif a.nome == "AnimationCurveNode" and b.nome == "Model":
                nodo[a.id] = (b.etichetta, l.p(3))
            elif a.nome == "AnimationCurve" and b.nome == "AnimationCurveNode":
                curve.append((b.id, l.p(3)[-1], a))
        passo = 46186158000 / FPS
        fine = max((c.f("KeyTime").p(0)[-1] for _, _, c in curve), default=0)
        self.n = int(round(fine / passo)) + 1
        t, chiavi = np.arange(self.n) * passo, {}
        for n, asse, c in curve:
            if n in nodo:
                chiavi[nodo[n] + (asse,)] = np.interp(t, c.f("KeyTime").p(0), c.f("KeyValueFloat").p(0))
        self.R, self.P, self.su = {}, {}, {}
        for o in f.oggetti:
            nome = o.etichetta
            if o.nome != "Model" or not nome.startswith("Bip01") or "Nub" in nome or "Footsteps" in nome:
                continue
            p = {x.p(0): [x.p(i) for i in range(4, len(x.prop))] for x in o.f("Properties70").figli if x.p(0) in ("PreRotation", "Lcl Rotation", "Lcl Translation")}
            v = {k: np.stack([chiavi.get((nome, k, a), np.full(self.n, p.get(k, [0, 0, 0])[i], float)) for i, a in enumerate("XYZ")], 1) for k in ("Lcl Rotation", "Lcl Translation")}
            L, s = eulero(p.get("PreRotation", [0, 0, 0])) @ eulero(v["Lcl Rotation"]), su.get(nome, "").replace("Bip01 ", "")
            q = nome.replace("Bip01 ", "")
            self.su[q] = s
            if s in self.R:
                self.R[q], self.P[q] = self.R[s] @ L, self.P[s] + (self.R[s] @ v["Lcl Translation"][..., None])[..., 0]
            else:
                self.R[q], self.P[q] = L, v["Lcl Translation"]
        self.R = {o: C @ r @ C for o, r in self.R.items()}
        self.P = {o: p @ C / 100 for o, p in self.P.items()}


def minima(a, b):
    """La rotazione più piccola che porta la direzione a sulla b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    k = np.cross(a, b)
    s, c = np.linalg.norm(k), a @ b
    return A.matrice(k / max(s, 1e-12) * np.arctan2(s, c))


def braccia_aperte(corpo, sk):
    """La messa in posa di rig_ual.py: ogni osso girato quanto basta per puntare come nel nostro scheletro. Dà l'orientamento di ogni osso in quella posa."""
    G, T = {}, {}
    for o in corpo.R:                                             # dal bacino in fuori: chi viene dopo segue
        g = G.get(corpo.su[o], np.eye(3))
        if o in PUNTA:
            c = PUNTA[o]
            g = minima(g @ (corpo.P[c][0] - corpo.P[o][0]), sk.T[MAPPA[c]] - sk.T[MAPPA[o]]) @ g
        G[o], T[o] = g, g @ corpo.R[o][0]
    return T


def pezzo(r, sec, minimo):
    """Il tratto che si ripete meglio: finisce come è cominciato, parte con le mani basse, non si agita."""
    ossa = [o for o in ("Pelvis", "Spine2", "Head", "L UpperArm", "R UpperArm", "L Forearm", "R Forearm", "L Hand", "R Hand", "L Thigh", "R Thigh", "L Calf", "R Calf") if o in r.R]
    X = np.concatenate([r.R[o].reshape(r.n, 9) for o in ossa], 1)
    V = np.gradient(X, axis=0) * 6
    mani = np.stack([r.P[f"{s} Hand"] for s in "LR"], 1)
    su = (mani[..., 1] - r.P["Pelvis"][:, None, 1]).max(1)
    v = np.linalg.norm(np.gradient(mani, axis=0) * FPS, axis=2).mean(1)
    tot = np.r_[0, np.cumsum(v)]
    meglio = None
    for n in range(int(sec[0] * FPS), min(int(sec[1] * FPS), r.n - 12), 3):
        i = np.arange(5, r.n - 5 - n)
        if not len(i):
            continue
        moto = (tot[i + n] - tot[i]) / n
        punti = np.linalg.norm(X[i] - X[i + n], axis=1) + np.linalg.norm(V[i] - V[i + n], axis=1)
        punti = punti + 0.6 * np.maximum(moto - 0.18, 0) / 0.1 + 0.6 * np.maximum(minimo - moto, 0) / 0.05      # né frenetico né immobile
        punti = punti + 2.0 * np.maximum(su[i] - 0.10, 0)
        alto = np.lib.stride_tricks.sliding_window_view(su, n + 1)[i].max(1)
        punti = punti + 4.0 * np.maximum(alto - 0.38, 0)           # sopra il petto
        k = int(punti.argmin())
        if meglio is None or punti[k] < meglio[0]:
            meglio = (float(punti[k]), int(i[k]), int(i[k] + n), float(moto[k]), float(np.linalg.norm(X[i[k]] - X[i[k] + n])))
    return meglio


def trova(radice, nome):
    f = glob.glob(os.path.join(radice, "Assets", "Animations", "*", nome + ".max.fbx"))
    if not f:
        raise SystemExit(f"manca {nome}.max.fbx in {radice}/Assets/Animations")
    return f[0]


def rotazioni(r, T, sk):
    return {n: r.R[o] @ T[o].T @ sk.riposo[n] for o, n in MAPPA.items() if o in r.R and o in T and n in sk.riposo}


def nostra(clip, N, sk):
    """Il busto di una clip del gioco sulle gambe della posa N (un fotogramma): rotazioni nel mondo, un fotogramma ogni trentesimo."""
    c = F.Clip(clip)
    n = int(round(c.fine * FPS)) + 1
    pose = [c.a(t)[0] for t in np.linspace(0, c.fine, n)]
    W = {}
    for o in sk.c.ordine:
        su = sk.su.get(o)
        if o in N and (su not in N or any(x in o for x in GAMBE)):
            W[o] = np.repeat(N[o], n, 0)
        elif o in N:
            L = np.stack([F.da_quat(q[o]) for q in pose]) if o in pose[0] else (sk.riposo[su].T @ sk.riposo[o])[None]
            W[o] = W[su] @ L
    return W, n - 1


def fai(radice, id, sk, stampo):
    g = GESTI[id]
    s = g["da"][0] if g["da"][0] in CORPI else "m"
    T = braccia_aperte(Ripresa(os.path.join(radice, "Assets", "Avatars", "Adults", CORPI[s], "Export", CORPI[s] + ".fbx")), sk)
    q = Ripresa(trova(radice, RIPOSO[s]))
    N = {o: R[:1] for o, R in rotazioni(q, T, sk).items()}
    giro = g["chi"] != "mossa"
    if g["da"][0] == "=":
        W, n = nostra(g["da"][1:], N, sk)
        r = argparse.Namespace(n=n + 1, P={o: np.repeat(q.P[o][:1], n + 1, 0) for o in ("Pelvis", "L Thigh", "L Foot")})
        i, j, moto, scarto = 0, n, 0, 0
    else:
        r = Ripresa(trova(radice, g["da"]))
        W = rotazioni(r, T, sk)
    if g["da"][0] == "=":
        pass
    elif giro:
        voto, i, j, moto, scarto = pezzo(r, g.get("sec", (5, 8)), 0.12 if g["chi"] == "parla" else 0.06)
    else:
        i, j, moto, scarto = 0, r.n - 1, 0, 0
    n = j - i
    k = np.linspace(-0.5, 0.5, n + 1)[:, None]
    chiudi = lambda R: (A.matrice(-A.vettore(R[-1] @ R[0].T) * k) @ R)[:-1] if giro else R
    W = {o: chiudi(R[i:j + 1]) for o, R in W.items()}
    p = r.P["Pelvis"][i:j + 1]
    p = (p - (k + 0.5) * (p[-1] - p[0]))[:-1] if giro else p
    p = (p - p.mean(0) * [1, 0, 1]) * sk.gamba / (r.P["L Thigh"][0, 1] - r.P["L Foot"][0, 1])
    quanto = g.get("quanto", 1.0)
    if quanto < 1:                                                # solo busto, testa e braccia: le gambe restano dov'erano, se no i piedi scivolano
        M = dict(W)
        for o in sk.c.ordine:
            su = sk.su[o]
            if o in W and su in W and not any(x in o for x in GAMBE + (("DEF-f_", "thumb") if g["da"][0] != "=" else ())):
                L, F0 = np.swapaxes(W[su], 1, 2) @ W[o], np.swapaxes(N[su], 1, 2) @ N[o]
                M[o] = M[su] @ F0 @ A.matrice(A.vettore(np.swapaxes(F0, 1, 2) @ L) * quanto)
            elif o in W and su in W:
                M[o] = M[su] @ np.swapaxes(W[su], 1, 2) @ W[o]
        W = M
    anca = sk.a_terra(W, p, giro)
    if g["chi"] == "parla":                                       # una battuta dura 2-4 secondi: il giro comincia appena prima che la mano si alzi
        P = sk.mondo(W, anca)
        su = np.max([np.linalg.norm(P[o] - P[o][P[o][:, 1].argmin()], axis=1) for o in ("DEF-hand.L", "DEF-hand.R")], axis=0)
        parte = [k for k in range(len(su)) if su[k - 1] < 0.10 <= su[k]]
        if parte:
            k = max(parte, key=lambda k: np.roll(su, -k)[:int(2.5 * FPS)].sum()) - 8
            W, anca = {o: np.roll(R, -k, 0) if len(R) > 1 else R for o, R in W.items()}, np.roll(anca, -k, 0)
    nome = f"Gesto_{id}" + ("_Loop" if giro else "")
    stampo.scrivi(nome, len(anca) / FPS if giro else (len(anca) - 1) / FPS, sk.locali(W), A.anca_locale(anca), sk.fisse, giro)
    peso = os.path.getsize(os.path.join(A.CLIP, nome + ".anim")) / 1e6
    print(f"{id:16s} {g['da']:32s} da {i / FPS:5.1f} a {j / FPS:5.1f} s di {r.n / FPS:4.1f}  mani a {moto:.2f} m/s  scarto {scarto:.2f}  {peso:.2f} MB", flush=True)
    return dict(id=id, nome=g["nome"], chi=g["chi"], clip=nome, **({"umore": g["umore"]} if g.get("umore") else {}), **({} if giro else {"durata": round((len(anca) - 1) / FPS, 2)}))


def uno(x):
    sk = A.Scheletro()
    A.RADICE_OSSO = sk.riposo["root"]
    return fai(x[0], x[1], sk, A.Stampo())


# ---- gli stati nel controller ---------------------------------------------------------------------------------

def numero(nome):
    """Il fileID di un pezzo del controller: sempre lo stesso per lo stesso nome."""
    return uuid.uuid5(uuid.NAMESPACE_URL, "salento/gesti/" + nome).int >> 65


def controller(gesti):
    """Aggiunge a Personaggio.controller uno stato per gesto, uguale a quelli che farebbe Editor/PersonaAnimator.cs («Fuma» per chi si ripete, «Si» per le mosse)."""
    t = open(CONTROLLER, encoding="utf-8", newline="").read()
    testa, *pezzi = re.split(r"(?m)^(?=--- !u!)", t)
    nostri = {numero(x) for g in GESTI for x in (g, g + "/cammina", g + "/auto", g + "/fine")}
    pezzi = [p for p in pezzi if int(re.match(r"--- !u!\d+ &(-?\d+)", p).group(1)) not in nostri]
    base = next(i for i, p in enumerate(pezzi) if "AnimatorStateMachine:" in p and "m_Name: Base Layer" in p)
    pezzi[base] = re.sub(r"  - serializedVersion: 1\n    m_State: \{fileID: (-?\d+)\}\n    m_Position: \{[^}]*\}\n",
                         lambda m: "" if int(m.group(1)) in nostri else m.group(0), pezzi[base])

    def stato(nome):
        return next(p for p in pezzi if "\nAnimatorState:" in p and f"\n  m_Name: {nome}\n" in p)

    def legami(p):
        return [int(x) for x in re.findall(r"  - \{fileID: (-?\d+)\}", p[p.index("m_Transitions:"):p.index("m_StateMachineBehaviours")])]

    def cerca(n):
        return next(p for p in pezzi if re.match(r"--- !u!\d+ &%d\n" % n, p))

    nuovi, figli = [], ""
    for k, g in enumerate(gesti):
        giro = g["chi"] != "mossa"
        modello = stato("Fuma" if giro else "Si")
        s, vecchi, ids = modello, legami(modello), []
        for v, come in zip(vecchi, ("cammina", "auto") if giro else ("fine",)):
            n = numero(f"{g['id']}/{come}")
            nuovi.append(cerca(v).replace(f"&{v}\n", f"&{n}\n", 1))
            s = s.replace(f"{{fileID: {v}}}", f"{{fileID: {n}}}")
            ids.append(n)
        assert len(ids) == (2 if giro else 1) == len(vecchi)
        meta = open(os.path.join(A.CLIP, g["clip"] + ".anim.meta")).read()
        s = re.sub(r"(--- !u!1102 &)-?\d+", lambda m: m.group(1) + str(numero(g["id"])), s, count=1)
        s = s.replace("  m_Name: " + ("Fuma" if giro else "Si") + "\n", f"  m_Name: {g['id']}\n", 1)
        s = re.sub(r"guid: \w+", "guid: " + re.search(r"guid: (\w+)", meta).group(1), s, count=1)
        s = s.replace("m_CycleOffsetParameterActive: 1", "m_CycleOffsetParameterActive: 0").replace("m_CycleOffsetParameter: CycleOffset", "m_CycleOffsetParameter: ")
        nuovi.append(s)                                           # si comincia sempre dalle mani basse, non da un punto a caso
        figli += f"  - serializedVersion: 1\n    m_State: {{fileID: {numero(g['id'])}}}\n    m_Position: {{x: {900 + 240 * (k // 10)}, y: {60 * (k % 10)}, z: 0}}\n"
    m = re.search(r"  m_ChildStateMachines:", pezzi[base])
    pezzi[base] = pezzi[base][:m.start()] + figli + pezzi[base][m.start():]
    if not pezzi[-1].endswith("\n"):
        pezzi[-1] += "\n"
    open(CONTROLLER, "w", encoding="utf-8", newline="").write(testa + "".join(pezzi + nuovi))
    print(f"{len(gesti)} stati in Personaggio.controller")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("rocketbox", nargs="?")
    a.add_argument("--solo", default="")
    a.add_argument("--controller", action="store_true")
    a = a.parse_args()
    fatti = {g["id"]: g for g in json.load(open(TABELLA, encoding="utf-8"))["gesti"]} if os.path.exists(TABELLA) else {}
    if a.rocketbox:
        with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
            for g in pool.imap(uno, [(a.rocketbox, id) for id in (a.solo.split(",") if a.solo else GESTI)]):
                fatti[g["id"]] = g
    gesti = [fatti[id] for id in GESTI if id in fatti]
    nota = ("I gesti dei dialoghi: id = stato di Personaggio.controller, chi = parla, ascolta o mossa (una volta sola), umore = quello della battuta (di chi parla, anche per chi ascolta) o che cosa vuol dire la mossa. "
            "Le versioni _lei sono per le donne. La scrive Tools/gesti_rocketbox.py, non si tocca a mano. Animazioni di Microsoft Rocketbox (MIT).")
    open(TABELLA, "w", encoding="utf-8", newline="\n").write('{\n  "note": ' + json.dumps(nota, ensure_ascii=False) + ',\n  "gesti": [\n'
                                                            + ",\n".join("    " + json.dumps(g, ensure_ascii=False) for g in gesti) + "\n  ]\n}\n")
    controller(gesti)


if __name__ == "__main__":
    main()
