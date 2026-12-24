# -*- coding: utf-8 -*-
"""Moto, scooter e quad presi da Sketchfab, portati nello stile delle auto della serie.

Lo chiama veicoli_esterni.py per le voci di veicoli_esterni.json che hanno il campo "moto". I modelli hanno autori
diversi, quindi qui si rendono tutti uguali:

1. **Niente texture**: ogni faccia prende un materiale del gioco (vernice, plastica, ferro, cromo, gomma...) dal nome del
   suo materiale ("materiali") o, se il modello ha una texture dipinta, dal colore che ha in quel punto. Così vanno via
   marchi, graffi e targhe straniere, e la carrozzeria (materiale "vernice") prende i colori del traffico.
2. **Ruote**: si trovano da sole le due gomme; gira con la ruota quello che è centrato sul perno (cerchio, disco, mozzo) o
   che si ripete in tondo (raggi, tasselli). Pinze e forcella restano ferme.
3. **Facce**: Unity disegna un lato solo e questi modelli contano sul doppio lato. Da ogni faccia partono dei raggi: se
   si vede solo da dietro si gira, se si vede dai due lati si raddoppia, se non si vede mai si toglie.
4. **Pezzi aggiunti** ("aggiunte"): bauletto della pizza, parabrezza e borse, fari, ruote del quad, targa.

Campi di "moto" nel JSON (misure in metri sulla moto finita: muso verso -Y, sinistra +X, terra a z = 0):
  nostra           true per i mezzi fatti in officina (Modelli/officina/kit_moto.py): sono già dritti, in metri e coi materiali del
                   gioco, e gira con la ruota quello che si chiama Wheel_F... o Wheel_R... (col "quad" Wheel_FL, FR, RL, RR); servono solo le facce sistemate
  interasse        distanza fra i perni delle ruote: dà la scala
  materiali        [[espressione su "oggetto|materiale", materiale del gioco], ...]: vince la prima; "?" = dal colore, "?luci" = dal colore ma il rosso è un fanale
  tinta            colore della carrozzeria nella texture, "rosso" o "blu": diventa "vernice"
  togli            espressione su "oggetto|materiale" dei pezzi da buttare
  togli_zona       [[x0, x1, y0, y1, z0, z1], ...]: via i pezzi staccati che stanno tutti lì dentro
  materiali_zona   [[materiale, x0, x1, y0, y1, z0, z1], ...]: come sopra, ma cambia il materiale
  facce_zona       [[materiale, x0, x1, y0, y1, z0, z1], ...]: cambia il materiale delle facce ferme col centro lì dentro
  macchie          in m2: le chiazze di colore più piccole prendono il colore attorno (scritte e graffi della texture)
  smussa           metri: arrotonda gli spigoli vivi della carrozzeria nei modelli fatti con pochi triangoli
  affina           lato minimo a cui si dividono le facce a cavallo di due colori della texture (0.02)
  adatta           [[espressione, [x, y, z], [sx, sy, sz]], ...]: rimpicciolisce un pezzo attorno a un punto (specchietti)
  angolo           oltre quanti gradi uno spigolo resta vivo (38)
  fermi            espressione su "oggetto|materiale" di ciò che non gira con la ruota
  quad             true per il quad: quattro ruote, niente da raddrizzare
  sterzo           [y, z, x0, x1, y0, y1, z0, z1]: raddrizza il davanti di chi lo ha girato, attorno al punto (y, z) del cannotto
  minimo           via i pezzetti (bulloni) più piccoli di così
  sposta           metri lungo Y: avvicina la sella al punto dove il gioco mette chi guida
  budget           triangoli massimi: {"Meccanica": n, "Ruota0": n, "Ruota2": n, "Scocca": n}
  aggiunte         [[nome della funzione, {argomenti}], ...]
"""
import math
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

COLORI = {
    "vernice": (0.80, 0.80, 0.80), "bianco_auto": (0.86, 0.86, 0.84), "plastica": (0.085, 0.085, 0.09),
    "ferro": (0.30, 0.31, 0.33), "cromo": (0.75, 0.76, 0.78), "gomma": (0.075, 0.075, 0.075),
    "interni": (0.10, 0.09, 0.09), "interni_cuoio": (0.33, 0.17, 0.08), "cerchione": (0.70, 0.71, 0.73),
    "cerchione_nero": (0.13, 0.13, 0.14), "alluminio": (0.52, 0.53, 0.55), "disco_freno": (0.55, 0.56, 0.58), "ottone": (0.72, 0.55, 0.26),
    "vetro_auto": (0.04, 0.07, 0.10), "fanale": (0.95, 0.93, 0.85), "fanale_rosso": (0.72, 0.05, 0.04),
    "fanale_freccia": (0.93, 0.42, 0.05), "arancio_trattore": (0.87, 0.27, 0.06), "blu_trattore": (0.03, 0.42, 0.61),
}
PEZZO = {"vernice": "Scocca", "arancio_trattore": "Scocca", "bianco_auto": "Scocca", "vetro_auto": "Vetro_Parabrezza", "fanale": "FariAnt",
         "fanale_rosso": "FariPost", "fanale_freccia": "Frecce", "targa": "Targhe", "bianco_auto_pizza": "Adesivi"}


# ---------------------------------------------------------------- la moto come elenco di triangoli

class Moto:
    """Triangoli sciolti: V (n,3,3) i vertici, mat il materiale del gioco, src il pezzo da cui vengono, isola il pezzo staccato."""

    def __init__(self):
        self.V, self.mat, self.src, self.isola = np.zeros((0, 3, 3)), np.zeros(0, object), np.zeros(0, object), np.zeros(0, int)
        self.gira = np.zeros(0, int)            # -1 ferma, 0 gira con la ruota davanti, 2 con quella dietro
        self.assi = None

    def aggiungi(self, tri, mat, src, gira=-1):
        tri = np.asarray(tri, float).reshape(-1, 3, 3)
        assert np.isfinite(tri).all(), f"numeri sbagliati in {src}"
        n = len(tri)
        base = self.isola.max() + 1 if len(self.isola) else 0
        self.V = np.concatenate([self.V, tri])
        self.mat = np.concatenate([self.mat, np.array([mat] * n, object)])
        self.src = np.concatenate([self.src, np.array([src] * n, object)])
        self.isola = np.concatenate([self.isola, base + isole(tri, np.zeros(n, int))])
        self.gira = np.concatenate([self.gira, np.full(n, gira)])

    def tieni(self, m):
        for a in ("V", "mat", "src", "isola", "gira"):
            setattr(self, a, getattr(self, a)[m])

    def scatole(self):
        """Per ogni isola: numero, minimo, massimo, quante facce, prima faccia."""
        ordine = np.argsort(self.isola, kind="stable")
        num, inizio, conta = np.unique(self.isola[ordine], return_index=True, return_counts=True)
        v = self.V[ordine]
        lo = np.minimum.reduceat(v.min(1), inizio) if len(num) else np.zeros((0, 3))
        hi = np.maximum.reduceat(v.max(1), inizio) if len(num) else np.zeros((0, 3))
        return num, lo, hi, conta, ordine[inizio]


def isole(tri, gruppo):
    """Numero del pezzo staccato di ogni triangolo: i vertici coincidenti (dello stesso gruppo) uniscono le facce."""
    lato = max(1e-9, float(np.ptp(tri.reshape(-1, 3), axis=0).max()))
    q = np.round(tri.reshape(-1, 3) / (lato * 2e-5)).astype(np.int64)
    chiave = np.concatenate([q, np.repeat(gruppo, 3)[:, None]], 1)
    _, v = np.unique(chiave, axis=0, return_inverse=True)
    f = v.reshape(-1, 3)
    padre = list(range(int(f.max()) + 1))

    def cima(a):
        while padre[a] != a:
            padre[a] = padre[padre[a]]
            a = padre[a]
        return a
    for a, b, c in f.tolist():
        a, b, c = cima(a), cima(b), cima(c)
        padre[b] = a
        padre[cima(c)] = a
    r = np.array([cima(a) for a in f[:, 0].tolist()])
    return np.unique(r, return_inverse=True)[1]


def immagine(mat):
    """Texture del colore (riga 0 = in basso) o colore piatto, in sRGB."""
    base, img = (0.5, 0.5, 0.5), None
    for nodo in mat.node_tree.nodes if mat and mat.use_nodes else []:
        if nodo.type == "BSDF_PRINCIPLED":
            base = nodo.inputs["Base Color"].default_value[:3]
            for l in nodo.inputs["Base Color"].links:
                da = l.from_node
                while da is not None and da.type != "TEX_IMAGE":
                    ins = [i for i in da.inputs if i.is_linked]
                    da = ins[0].links[0].from_node if ins else None
                img = da.image if da else None
    if img is None:
        return np.power(np.maximum(base, 0), 1 / 2.2).reshape(1, 1, 3)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)[..., :3]


def dipinte(t, uv, img, tinta, minimo):
    """Triangoli e materiale letto dalla texture. Le facce a cavallo di due colori si dividono in quattro finché il lato
    supera "minimo": il confine viene dritto invece che a denti di sega."""
    h, w = img.shape[:2]

    def classe(p):
        p = p % 1.0
        return dal_colore(img[(p[:, 1] * (h - 1)).astype(int), (p[:, 0] * (w - 1)).astype(int)], tinta)
    fatti, facce = [], []
    for giro in range(6):
        cen = uv.mean(1)
        k = [classe(cen)] + [classe(cen + (uv[:, i] - cen) * 0.8) for i in range(3)]
        lato = np.max([np.linalg.norm(t[:, i] - t[:, i - 1], axis=1) for i in range(3)], axis=0)
        dividi = ((k[0] != k[1]) | (k[0] != k[2]) | (k[0] != k[3])) & (lato > minimo) & (giro < 5)
        # a maggioranza, se non si divide più
        voto = np.where((k[1] == k[2]) | (k[1] == k[3]), k[1], np.where(k[2] == k[3], k[2], k[0]))
        fatti.append(t[~dividi])
        facce.append(voto[~dividi])
        if not dividi.any():
            break
        q = []
        for a in (t[dividi], uv[dividi]):
            m01, m12, m20 = (a[:, 0] + a[:, 1]) / 2, (a[:, 1] + a[:, 2]) / 2, (a[:, 2] + a[:, 0]) / 2
            q.append(np.concatenate([np.stack(x, 1) for x in ((a[:, 0], m01, m20), (m01, a[:, 1], m12), (m20, m12, a[:, 2]), (m01, m12, m20))]))
        t, uv = q
    return np.concatenate(fatti), np.concatenate(facce)


def dal_colore(col, tinta):
    """Materiale del gioco dal colore dipinto nella texture."""
    mx, mn = col.max(1), col.min(1)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = col.T
    out = np.where(mx < 0.26, "plastica", np.where(mx < 0.55, "ferro", "cromo")).astype(object)
    acceso = (s > 0.45) & (mx > 0.22)
    rosso, blu = acceso & (g < 0.3 * r) & (r > 1.8 * b), acceso & (b > r * 1.3)
    out[(s > 0.28) & (mx > 0.35) & (r > b * 1.25) & (g > b * 1.1) & ~rosso] = "ottone"
    out[acceso & (r > 0.6) & (g > 0.25 * r) & (g < 0.75 * r) & (b < 0.35 * r)] = "ottone" if tinta else "fanale_freccia"
    out[rosso] = "vernice" if tinta == "rosso" else "fanale_rosso"
    out[blu] = "vernice" if tinta == "blu" else "plastica"
    return out


def leggi(voce, ruota_z):
    """Il modello scaricato (già importato) come Moto, coi materiali del gioco."""
    spec, m = voce["moto"], Moto()
    regole = [(re.compile(p, re.I), v) for p, v in spec.get("materiali", [])]
    via = re.compile(spec["togli"], re.I) if spec.get("togli") else None
    V, S, M, G = [], [], [], []
    tot = max(max(o.dimensions) for o in bpy.context.scene.objects if o.type == "MESH")      # circa 2 m
    for k, o in enumerate([o for o in bpy.context.scene.objects if o.type == "MESH"]):
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        mat = me.materials[0] if me.materials else None
        nome = f"{o.name}|{mat.name if mat else ''}"
        if not n or (via and via.search(nome)):
            continue
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        w = np.array(ruota_z @ o.matrix_world)
        co = co.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
        vi, li = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", vi)
        me.loop_triangles.foreach_get("loops", li)
        t = co[vi].reshape(-1, 3, 3)
        if np.linalg.det(w[:3, :3]) < 0:
            t = t[:, ::-1]
        gioco = re.sub(r"\.\d+$", "", mat.name) if spec.get("nostra") else next((v for p, v in regole if p.search(nome)), "?")
        if gioco[0] == "?":
            if me.uv_layers:
                uv = np.empty(len(me.loops) * 2, np.float32)
                me.uv_layers[0].data.foreach_get("uv", uv)
                uv = uv.reshape(-1, 2)[li].reshape(-1, 3, 2)
            else:
                uv = np.zeros((n, 3, 2))
            t, gioco = dipinte(t, uv, immagine(mat), spec.get("tinta") if gioco == "?" else None, spec.get("affina", 0.02) * tot / 2)
            n = len(t)
        V.append(t)
        M.append(np.full(n, gioco, object) if isinstance(gioco, str) else gioco)
        S.append(np.array([nome] * n, object))
        G.append(np.full(n, k))
    m.V, m.mat, m.src = np.concatenate(V).astype(float), np.concatenate(M), np.concatenate(S)
    m.isola, m.gira = isole(m.V, np.concatenate(G)), np.full(len(m.V), -1)
    if spec.get("tinta"):                   # strisce e stemmi chiari dipinti sulla carrozzeria: vernice anche loro
        area = np.linalg.norm(np.cross(m.V[:, 1] - m.V[:, 0], m.V[:, 2] - m.V[:, 0]), axis=1)
        for i in np.unique(m.isola[m.mat == "vernice"]):
            q = m.isola == i
            if area[q & (m.mat == "vernice")].sum() > 0.35 * area[q].sum():
                m.mat[q & np.isin(m.mat, ("cromo", "ferro", "ottone"))] = "vernice"
    return m


# ---------------------------------------------------------------- ruote, scala, pulizia

def trova_ruote(m, spec):
    """Le due gomme: pezzi stretti, alti quanto lunghi. Raddrizza la moto sulla loro linea, la scala sull'interasse, la
    mette a terra e segna quello che gira."""
    if spec.get("nostra"):
        m.V[..., 1] -= (m.V[..., 1].min() + m.V[..., 1].max()) / 2 - spec.get("sposta", 0.0)
        m.V[..., 2] -= m.V[..., 2].min()
        m.assi = {}
        if spec.get("quad"):                # il trattore: Wheel_FL, FR, RL, RR, ognuna della sua misura
            m.quattro = []
            for k, nome in enumerate(("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR")):
                m.gira[[s.startswith(nome) for s in m.src]] = 10 + k
                p = m.V[(m.gira == 10 + k) & (m.mat == "gomma")].reshape(-1, 3)
                m.quattro.append(((p.min(0) + p.max(0)) / 2, np.ptp(p[:, 2]) / 2))
            return
        for k, nome in ((0, "Wheel_F"), (2, "Wheel_R")):
            m.gira[[s.startswith(nome) for s in m.src]] = k
            p = m.V[(m.gira == k) & (m.mat == "gomma")].reshape(-1, 3)
            lo, hi = p.min(0), p.max(0)
            m.assi[k] = ((lo + hi) / 2 * (0, 1, 1), (hi[2] - lo[2]) / 2, (hi[0] - lo[0]) / 2)
        return

    def gomme():
        num, lo, hi, conta, _ = m.scatole()
        d, tot = hi - lo, np.ptp(m.V.reshape(-1, 3), axis=0).max()
        tondi = [i for i in range(len(num)) if abs(d[i][2] - max(d[i][0], d[i][1])) < 0.07 * d[i][2]
                 and 0.2 * tot < d[i][2] < 0.42 * tot and min(d[i][0], d[i][1]) < 0.5 * d[i][2]]
        c = (lo + hi) / 2
        a = max(tondi, key=lambda i: d[i][2])
        lontane = [i for i in tondi if np.linalg.norm((c[i] - c[a])[:2]) > 0.45 * tot]
        b = min(lontane, key=lambda i: (round((d[a][2] - d[i][2]) / (0.03 * tot)), abs(c[i][0] - c[a][0])))
        return [(c[i], d[i], num[i]) for i in (a, b)]
    quad = spec.get("quad")
    if not quad:                            # c'è chi esporta la moto di traverso: prima la giro sul suo asse lungo
        p = m.V.reshape(-1, 3)[:, :2]
        asse = np.linalg.eigh(np.cov((p - p.mean(0)).T))[1][:, 1]
        asse *= np.sign(asse[1]) or 1
        m.V = m.V @ np.array(Matrix.Rotation(math.atan2(asse[0], asse[1]), 3, "Z")).T
    g = sorted(gomme(), key=lambda t: t[0][1])
    if not quad:
        def perno(i):                       # asse della gomma: la direzione in cui i suoi punti sono meno sparsi
            p = m.V[m.isola == i].reshape(-1, 3)
            a = np.linalg.eigh(np.cov((p - p.mean(0)).T))[1][:, 0]
            return a * (np.sign(a[0]) or 1)
        dietro = perno(g[1][2])             # chi l'ha appoggiata al cavalletto la esporta piegata: la rimetto dritta
        m.V = m.V @ np.array(Vector(dietro).rotation_difference(Vector((1, 0, 0))).to_matrix()).T
        g = sorted(gomme(), key=lambda t: t[0][1])
        v = g[1][0] - g[0][0]
        m.V = m.V @ np.array(Matrix.Rotation(math.atan2(v[0], v[1]), 3, "Z")).T
        g = sorted(gomme(), key=lambda t: t[0][1])
        davanti = perno(g[0][2])
        print(f"[moto] piega raddrizzata {math.degrees(math.asin(min(1, abs(dietro[2])))):.1f}°, sterzo {math.degrees(math.atan2(davanti[1], davanti[0])):.1f}°, "
              f"ruota davanti piegata {math.degrees(math.asin(davanti[2])):.1f}°")
    g = sorted(gomme(), key=lambda t: t[0][1])
    m.V *= spec["interasse"] / (g[1][0][1] - g[0][0][1])
    g = sorted(gomme(), key=lambda t: t[0][1])
    terra = min(c[2] - d[2] / 2 for c, d, _ in g)
    x, y = m.V[..., 0], m.V[..., 1]
    m.V -= np.array([(x.min() + x.max()) / 2 if quad else (g[0][0][0] + g[1][0][0]) / 2, (y.min() + y.max()) / 2 - spec.get("sposta", 0.0), terra])
    m.assi = {}
    if quad:
        return
    if spec.get("sterzo"):                  # manubrio, forcella, parafango e ruota tornano dritti attorno al cannotto
        y0, z0, *zona = spec["sterzo"]
        q = in_zona(m, zona)
        t = m.V[m.isola == min(gomme(), key=lambda t: t[0][1])[2]]      # asse della ruota pesato sulla superficie: contando i
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)      # vertici restava storto di un grado
        davanti = np.linalg.eigh(np.cov(t.mean(1).T, aweights=area))[1][:, 0]
        giro = Vector(davanti * np.sign(davanti[0])).rotation_difference(Vector((1, 0, 0)))  # solo attorno al cannotto restava piegata
        perno_ = np.array([0, y0, z0])
        m.V[q] = (m.V[q] - perno_) @ np.array(giro.to_matrix()).T + perno_
        fuori = min(gomme(), key=lambda t: t[0][1])[0][0]
        m.V[q, :, 0] -= fuori                                           # la ruota al centro, col resto del davanti
        print(f"[moto] sterzo raddrizzato di {math.degrees(giro.angle):.1f}°, ruota riportata al centro di {-100 * fuori:.1f} cm")
    for k, (c, d, _) in zip((0, 2), sorted(gomme(), key=lambda t: t[0][1])):
        m.assi[k] = (np.array([0.0, c[1], c[2]]), max(d[1], d[2]) / 2, d[0] / 2)
    for _, _, i in gomme():
        q = m.isola == i
        area = np.linalg.norm(np.cross(m.V[q, 1] - m.V[q, 0], m.V[q, 2] - m.V[q, 0]), axis=1)
        nera = m.mat[q] == "plastica"
        sola = area[nera].sum() > 0.7 * area.sum()          # gomma da sola: anche l'usura dipinta è gomma. Col cerchio unito, no
        m.mat[q & (sola | (m.mat == "plastica"))] = "gomma"
    fermi = re.compile(spec["fermi"], re.I) if spec.get("fermi") else None
    num, lo, hi, conta, prima = m.scatole()
    for k, (c, r, mezza) in m.assi.items():
        ang = np.maximum(abs(lo - c), abs(hi - c))
        dentro = (np.hypot(ang[:, 1], ang[:, 2]) < r * 1.45) & (ang[:, 1] < r * 1.02) & (ang[:, 2] < r * 1.02) & (ang[:, 0] < mezza + 0.10)
        mezzo = np.hypot(*(((lo + hi) / 2 - c)[:, 1:]).T)
        centrato = dentro & (mezzo < 0.02)
        tipo = [(int(conta[i]), m.src[prima[i]]) for i in range(len(num))]
        quanti = {}
        for i in np.nonzero(dentro & ~centrato)[0]:
            quanti[tipo[i]] = quanti.get(tipo[i], 0) + 1
        for i in np.nonzero(dentro)[0]:
            if (centrato[i] or quanti.get(tipo[i], 0) >= 6) and not (fermi and fermi.search(m.src[prima[i]])):
                m.gira[m.isola == num[i]] = k


def togli_macchie(m, minima):
    """Le chiazze di colore più piccole di "minima" (m2) prendono il materiale che hanno attorno: scritte, graffi, ombre dipinte."""
    lato = 1e-4
    q = np.round(m.V.reshape(-1, 3) / lato).astype(np.int64)
    _, v = np.unique(np.concatenate([q, np.repeat(m.isola, 3)[:, None]], 1), axis=0, return_inverse=True)
    v = v.reshape(-1, 3)
    area = np.linalg.norm(np.cross(m.V[:, 1] - m.V[:, 0], m.V[:, 2] - m.V[:, 0]), axis=1) / 2
    quanto_isola = np.bincount(m.isola, area)
    for _ in range(3):
        nomi, k = np.unique(m.mat.astype(str), return_inverse=True)
        mac = isole(m.V, m.isola * len(nomi) + k)
        a = np.bincount(mac, area)
        piccole = np.nonzero((a < minima) & (a < 0.5 * quanto_isola[m.isola[np.unique(mac, return_index=True)[1]]]))[0]
        if not len(piccole):
            break
        # per ogni vertice, quanta superficie di ogni materiale (solo chiazze grandi) ci arriva
        conta = np.zeros((v.max() + 1, len(nomi)))
        grandi = ~np.isin(mac, piccole)
        for j in range(3):
            np.add.at(conta, (v[grandi, j], k[grandi]), area[grandi])
        voto = np.zeros((len(a), len(nomi)))
        for j in range(3):
            np.add.at(voto, mac, conta[v[:, j]])
        for i in piccole:
            if voto[i].any():
                m.mat[mac == i] = nomi[voto[i].argmax()]


def in_zona(m, z):
    num, lo, hi, _, _ = m.scatole()
    z = np.array(z, float)
    ok = np.all(lo >= z[0::2], 1) & np.all(hi <= z[1::2], 1)
    return np.isin(m.isola, num[ok])


_g = (1 + 5 ** 0.5) / 2
RAGGI = np.array([(math.cos(2 * math.pi * i / _g) * math.sqrt(1 - z * z), math.sin(2 * math.pi * i / _g) * math.sqrt(1 - z * z), z)
                  for i in range(72) for z in [1 - (2 * i + 1) / 72]])


def facce_nostre(m):
    """Per i mezzi dell'officina: le facce guardano già fuori. Una faccia va via solo se non si vede da nessuno dei suoi punti (con
    pochi punti spariscono triangoli visibili a metà: bordi a dentini); le lamiere sottili (Parafango...) hanno anche il dietro."""
    n = np.cross(m.V[:, 1] - m.V[:, 0], m.V[:, 2] - m.V[:, 0])
    due = np.linalg.norm(n, axis=1)
    n /= np.maximum(due, 1e-12)[:, None]
    lamiera = np.array([s.startswith("Parafango") for s in m.src])
    pesi = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)], float) / 4 * 0.97 + 0.01
    visto = np.zeros((2, len(m.V)), bool)
    for gruppo in np.unique(m.gira):
        idx = np.nonzero((m.gira == gruppo) & (due > 2e-9))[0]
        albero = BVHTree.FromPolygons(m.V[idx].reshape(-1, 3).tolist(), np.arange(len(idx) * 3).reshape(-1, 3).tolist())
        for i in idx:
            P = pesi @ m.V[i]
            for k, segno in enumerate((1.0, -1.0) if lamiera[i] else (1.0,)):
                dirs = [Vector(d) for d in RAGGI[(RAGGI @ n[i]) * segno > 0.05]]
                visto[k, i] = any(albero.ray_cast(Vector(p + n[i] * segno * 4e-4), d)[0] is None for p in P for d in dirs)
    d = visto[1]
    retro = (m.V[d][:, ::-1], np.where(m.mat[d] == "vernice", "plastica", m.mat[d]), m.src[d] + "|retro", m.isola[d], m.gira[d])
    conta = (int((~visto[0]).sum()), 0, int(d.sum()))
    m.tieni(visto[0])
    for a, b in zip(("V", "mat", "src", "isola", "gira"), retro):
        setattr(m, a, np.concatenate([getattr(m, a), b]))
    return conta


def sistema_facce(m):
    """Gira le facce viste solo da dietro, raddoppia quelle viste dai due lati, toglie quelle che non si vedono mai."""
    tieni, gira, doppia = np.ones(len(m.V), bool), np.zeros(len(m.V), bool), np.zeros(len(m.V), bool)
    n = np.cross(m.V[:, 1] - m.V[:, 0], m.V[:, 2] - m.V[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    tieni[area < 1e-9] = False
    n = n / np.maximum(area[:, None] * 2, 1e-12)
    for gruppo in np.unique(m.gira):
        idx = np.nonzero((m.gira == gruppo) & tieni)[0]
        ferma = idx[m.mat[idx] != "vetro_auto"]           # i vetri si rompono: dietro si deve vedere
        if not len(idx):
            continue
        albero = BVHTree.FromPolygons(m.V[ferma].reshape(-1, 3).tolist(), np.arange(len(ferma) * 3).reshape(-1, 3).tolist())
        for i in idx:
            nn = n[i]
            cos = RAGGI @ nn
            c = m.V[i].mean(0)
            punti = [c] if area[i] < 3e-4 else [c] + [(c + 2 * p) / 3 for p in m.V[i]]
            visto = [0, 0]
            for lato, segno in ((0, 1.0), (1, -1.0)):
                dirs = RAGGI[cos * segno > 0.12]
                basta = 1 if lato == 0 else 5
                for p in punti:
                    o, fuori = Vector(p + nn * segno * 4e-4), 0
                    for d in dirs:
                        if albero.ray_cast(o, Vector(d))[0] is None:
                            fuori += 1
                            if fuori >= basta:
                                break
                    visto[lato] = max(visto[lato], fuori)
                    if fuori >= basta:
                        break
            if not visto[0] and not visto[1]:
                tieni[i] = False
            elif not visto[0]:
                gira[i] = True
            elif visto[1] >= 5:
                doppia[i] = True
    m.V[gira] = m.V[gira][:, ::-1]
    d = doppia & tieni
    retro = (m.V[d][:, ::-1], np.where(m.mat[d] == "vernice", "plastica", m.mat[d]), m.src[d] + "|retro", m.isola[d], m.gira[d])
    conta = (int((~tieni).sum()), int((gira & tieni).sum()), int(d.sum()))
    m.tieni(tieni)
    for a, b in zip(("V", "mat", "src", "isola", "gira"), retro):
        setattr(m, a, np.concatenate([getattr(m, a), b]))
    return conta


# ---------------------------------------------------------------- pezzi aggiunti

def griglia(anelli, chiuso=True, tappi=False):
    """Triangoli fra anelli di punti consecutivi (n, k, 3)."""
    A = np.asarray(anelli, float)
    n, k = A.shape[:2]
    t = []
    for i in range(n - 1):
        for j in range(k if chiuso else k - 1):
            a, b, c, d = A[i, j], A[i, (j + 1) % k], A[i + 1, (j + 1) % k], A[i + 1, j]
            t += [(a, b, c), (a, c, d)]
    if tappi:
        for r in (A[0], A[-1]):
            t += [(r.mean(0), r[j], r[(j + 1) % k]) for j in range(k)]
    return np.array(t)


def tubo(punti, r, lati=8):
    P = np.asarray(punti, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    su = np.eye(3)[np.abs(T).max(0).argmin()]                # l'asse che il tubo non segue mai: niente divisioni per zero
    an = []
    for p, t in zip(P, T):
        a = np.cross(t, su); a /= np.linalg.norm(a)
        b = np.cross(t, a)
        an.append([p + r * (math.cos(u) * a + math.sin(u) * b) for u in np.linspace(0, 2 * math.pi, lati, endpoint=False)])
    return griglia(an, tappi=True)


def tornio(profilo, centro, asse="x", lati=20):
    """Solido di rotazione: profilo [(lungo l'asse, raggio)]."""
    an = []
    for a, r in profilo:
        for_ = []
        for u in np.linspace(0, 2 * math.pi, lati, endpoint=False):
            c, s = r * math.cos(u), r * math.sin(u)
            for_.append({"x": (a, c, s), "y": (c, a, s)}[asse])
        an.append(for_)
    return griglia(np.asarray(an) + np.asarray(centro, float))


def cassa(x0, x1, y0, y1, z0, z1, r=0.02, stringi=0.0):
    """Scatola con gli spigoli verticali e quelli sopra smussati; "stringi" la fa più stretta in alto."""
    def anello(z, m, s):
        X0, X1, Y0, Y1 = x0 + m + s, x1 - m - s, y0 + m + s, y1 - m - s
        q = max(1e-4, r - m * 0.5)
        return [(X0 + q, Y0, z), (X1 - q, Y0, z), (X1, Y0 + q, z), (X1, Y1 - q, z), (X1 - q, Y1, z), (X0 + q, Y1, z), (X0, Y1 - q, z), (X0, Y0 + q, z)]
    return griglia([anello(z0, r * 0.6, 0), anello(z0 + r * 0.6, 0, 0), anello(z1 - r, 0, stringi), anello(z1 - r * 0.3, r * 0.3, stringi),
                    anello(z1, r, stringi)], tappi=True)


def agg_bauletto(m, y=0.5, z=0.8, lato=0.42, alto=0.38, giu=0.2):
    """Bauletto della pizzeria sul portapacchi: cassa bianca con l'adesivo, coperchio e fascia nel colore dello scooter."""
    a = lato / 2
    m.aggiungi(cassa(-a, a, y - a, y + a, z, z + alto - 0.055, 0.03), "bianco_auto", "bauletto")
    m.aggiungi(cassa(-a - 0.012, a + 0.012, y - a - 0.012, y + a + 0.012, z + alto - 0.06, z + alto, 0.03), "vernice", "bauletto_coperchio")
    m.aggiungi(cassa(-a - 0.004, a + 0.004, y - a - 0.004, y + a + 0.004, z - 0.004, z + 0.035, 0.03), "vernice", "bauletto_fascia")
    m.aggiungi(cassa(-0.04, 0.04, y + a, y + a + 0.022, z + alto - 0.085, z + alto - 0.03, 0.006), "ferro", "bauletto_chiusura")
    q, zc = 0.105, z + (alto - 0.02) / 2
    for nome, o, dx in (("dietro", (0, y + a + 0.003), (-1, 0)), ("sinistra", (a + 0.003, y), (0, 1)), ("destra", (-a - 0.003, y), (0, -1))):
        P = [np.array((o[0] + dx[0] * u * q, o[1] + dx[1] * u * q, zc + v * q)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m.aggiungi([(P[0], P[1], P[2]), (P[0], P[2], P[3])], "bianco_auto_pizza", f"adesivo_{nome}")
    for x in (-0.12, 0.12):                                       # portapacchi
        m.aggiungi(tubo([(x, y - a + 0.02, z - 0.012), (x, y + a - 0.04, z - 0.012), (x, y + a - 0.07, z - 0.05), (x * 0.6, y - 0.09, z - giu)], 0.009, 6), "cromo", f"portapacchi{x}")
    for d in (-0.12, 0.12):
        m.aggiungi(tubo([(-0.14, y + d, z - 0.012), (0.0, y + d, z - 0.012), (0.14, y + d, z - 0.012)], 0.009, 6), "cromo", f"portapacchi_t{d}")


def agg_parabrezza(m, y=-0.45, z0=0.95, z1=1.38, largo=0.5, inclina=0.35, curva=0.10):
    """Parabrezza alto da turismo: lastra curva trasparente col bordo e le staffe."""
    righe = []
    for t in np.linspace(0, 1, 6):
        w = largo / 2 * (0.86 + 0.14 * math.sin(math.pi * min(1, t * 1.15))) * (1 if t < 0.8 else 1 - 0.32 * (t - 0.8) / 0.2)
        righe.append([(w * u, y + inclina * t * (z1 - z0) + curva * u * u, z0 + (z1 - z0) * t - 0.03 * u * u * t) for u in np.linspace(-1, 1, 9)])
    m.aggiungi(griglia(righe, chiuso=False), "vetro_auto", "parabrezza")
    R = np.array(righe)
    m.aggiungi(tubo(R[0], 0.008, 6), "cromo", "parabrezza_bordo")
    for i in (1, 7):
        m.aggiungi(tubo([R[2][i] + (0, 0.012, 0), R[0][i] + (0, 0.012, 0), R[0][i] + (0, 0.10, -0.08)], 0.007, 6), "cromo", f"staffa{i}")


def agg_borse(m, y0=0.38, y1=0.86, z0=0.42, z1=0.74, x=0.19, spessa=0.17):
    """Borse laterali rigide, col coperchio e la cerniera cromata."""
    for s in (1, -1):
        a, b = sorted((s * x, s * (x + spessa)))
        m.aggiungi(cassa(a, b, y0, y1, z0, z1 - 0.07, 0.035), "vernice", f"borsa{s}")
        m.aggiungi(cassa(a - 0.004, b + 0.004, y0 - 0.004, y1 + 0.004, z1 - 0.075, z1, 0.035), "vernice", f"borsa_sopra{s}")
        m.aggiungi(cassa(a - 0.007, b + 0.007, y0 - 0.007, y1 + 0.007, z1 - 0.085, z1 - 0.070, 0.035), "cromo", f"borsa_filo{s}")
        xe = s * (x + spessa + 0.004)
        for yy in (y0 + 0.12, y1 - 0.12):
            m.aggiungi(cassa(xe - 0.008, xe + 0.008, yy - 0.02, yy + 0.02, z1 - 0.12, z1 - 0.05, 0.005), "cromo", f"borsa_gancio{s}{yy}")
        m.aggiungi(cassa(xe - 0.006, xe + 0.006, y1 - 0.10, y1 - 0.02, z0 + 0.08, z0 + 0.12, 0.004), "fanale_rosso", f"borsa_catarifrangente{s}")


def tocca(m, x, z, verso, y=None):
    """Punto e direzione della superficie che si vede guardando la moto da davanti (verso -1) o da dietro (1) in (x, z)."""
    if y is not None:
        return np.array([x, y, z], float), np.array([0.0, verso, 0.0])
    q = m.gira == -1
    albero = BVHTree.FromPolygons(m.V[q].reshape(-1, 3).tolist(), np.arange(q.sum() * 3).reshape(-1, 3).tolist())
    p, n, _, _ = albero.ray_cast(Vector((x, verso * 3.0, z)), Vector((0, -verso, 0)))
    n = np.array(n) * (1 if n.y * verso > 0 else -1)
    n = n + np.array([0, verso * 1.0, 0])                     # a metà fra la lamiera e la strada
    return np.array(p), n / np.linalg.norm(n)


def agg_luce(m, x=0.0, y=None, z=0.8, rx=0.05, rz=0.05, spessa=0.02, verso=-1, mat="fanale", cornice="plastica", pari=False):
    """Faro o fanalino tondo o ovale, un po' a cupola, con la cornice; senza "y" si appoggia alla carrozzeria. "pari": due."""
    punti = [(tocca(m, s * x, z, verso, y), s) for s in ((1, -1) if pari else (1,))]
    for (c, n), s in punti:
        lato = np.cross(n, (0, 0, 1.0))
        lato /= np.linalg.norm(lato)
        su = np.cross(lato, n)
        for q, r, materiale in (((-1.2, 0.0, 0.25), (1.18, 1.18, 1.06), cornice), ((0.1, 0.8, 1.0), (0.92, 0.92, 0.55), mat)):
            an = [[c + n * spessa * t + lato * rx * k * math.cos(u) + su * rz * k * math.sin(u)
                   for u in np.linspace(0, 2 * math.pi, 16, endpoint=False)] for t, k in zip(q, r)]
            m.aggiungi(griglia(an, tappi=True), materiale, f"luce{x}{z}{verso}{s}{materiale}")


def agg_targa(m, y=0.95, z=0.55, inclina=0.25, lato=0.16, da=None):
    """Targa quadrata da moto dietro, col suo supporto; "da" [y, z] è il punto della coda da cui parte la staffa."""
    a, c, s = lato / 2, math.cos(inclina), math.sin(inclina)
    P = [np.array((x, y - v * s, z + v * c)) for x, v in ((a, -a), (-a, -a), (-a, a), (a, a))]
    m.aggiungi([(P[0], P[2], P[1]), (P[0], P[3], P[2])], "targa", "targa")
    d = np.array((0, -0.006, 0))
    m.aggiungi(griglia([[p + d for p in P], [p + d * 0.2 for p in P]], tappi=True), "plastica", "portatarga")
    if da:
        y1, z1 = y - a * 0.7 * s - 0.004, z + a * 0.7 * c
        m.aggiungi(griglia([[(x, da[0], da[1] + d), (x, y1, z1 + d)] for x, d in ((-0.03, 0), (0.03, 0), (0.03, -0.012), (-0.03, -0.012), (-0.03, 0))],
                           chiuso=False), "plastica", "staffa_targa")


def agg_ruota_tassellata(m, r=0.30, mezza=0.11, cerchio=0.135, lati=18):
    """Ruote da quad al posto dei cilindri del modello: gomma larga coi tasselli a V, cerchio d'acciaio a razze."""
    vecchie = np.array([bool(re.search("tire", s)) for s in m.src])
    num, lo, hi, _, _ = m.scatole()
    centri = [((lo[i] + hi[i]) / 2) for i in range(len(num)) if vecchie[m.isola == num[i]].any()]
    m.tieni(~vecchie)
    m.quattro = []
    for c in sorted(centri, key=lambda c: (c[1] > 0, -c[0])):
        lato = 1 if c[0] > 0 else -1
        k = len(m.quattro)
        m.quattro.append((np.array([c[0], c[1], r]), r))
        cc = np.array([c[0], c[1], r])
        prof = [(-mezza * 0.72, cerchio), (-mezza, cerchio + 0.035), (-mezza * 1.02, r - 0.055), (-mezza * 0.80, r - 0.022), (0, r - 0.014),
                (mezza * 0.80, r - 0.022), (mezza * 1.02, r - 0.055), (mezza, cerchio + 0.035), (mezza * 0.72, cerchio)]
        m.aggiungi(tornio(prof, cc, lati=lati), "gomma", f"gomma{k}", gira=10 + k)
        for i in range(lati):                                       # tasselli: due file a spina di pesce
            u0 = 2 * math.pi * i / lati
            for v in (1, -1):
                q = []
                for (a, du) in ((0.06, 0.0), (0.98, 0.16)):
                    for w in (0, 0.13):
                        u = u0 + (0 if v > 0 else math.pi / lati) + du + w
                        for alto in (0, 1):
                            rr = (r - 0.016 - (0.028 if a > 0.5 else 0)) + alto * 0.017
                            q.append(cc + (v * a * mezza, rr * math.cos(u), rr * math.sin(u)))
                a0, a1, b0, b1, c0, c1, d0, d1 = q
                T = []
                for A, B, C, D in ((a1, b1, d1, c1), (a0, a1, c1, c0), (b0, d0, d1, b1), (c0, c1, d1, d0), (a0, b0, b1, a1)):
                    T += [(A, B, C), (A, C, D)]
                m.aggiungi(T, "gomma", f"tassello{k}_{i}_{v}", gira=10 + k)
        f = lato * mezza
        m.aggiungi(tornio([(f * 0.80, cerchio + 0.012), (f * 0.62, cerchio - 0.012), (f * 0.30, cerchio - 0.028), (f * 0.34, 0.075), (f * 0.52, 0.052), (f * 0.52, 0.001)], cc, lati=lati),
                   "cerchione", f"cerchio{k}", gira=10 + k)
        m.aggiungi(tornio([(-f * 0.75, cerchio + 0.010), (-f * 0.35, cerchio - 0.02), (-f * 0.30, 0.001)], cc, lati=lati), "ferro", f"cerchio_dietro{k}", gira=10 + k)
        for i in range(4):
            u = math.pi / 4 + i * math.pi / 2
            m.aggiungi(tornio([(f * 0.50, 0.008), (f * 0.60, 0.008), (f * 0.60, 0.001)], cc + (0, 0.032 * math.cos(u), 0.032 * math.sin(u)), lati=6), "cromo", f"dado{k}{i}", gira=10 + k)


def agg_ruote_strada(m, lati=32, mezza=(0.055, 0.075), razze=3, cerchio="alluminio"):
    """Ruote nuove da moto sportiva al posto di quelle a pochi lati del modello: gomma tonda, canale, razze doppie, dischi."""
    m.tieni(m.gira == -1)
    for k, mz in ((0, mezza[0]), (2, mezza[1])):
        c, r, _ = m.assi[k]
        rc = r - 0.085 + 0.01 * (k == 0)
        m.aggiungi(tornio([(-mz * 0.62, rc), (-mz * 0.92, rc + 0.022), (-mz, r * 0.86), (-mz * 0.80, r * 0.945), (-mz * 0.42, r * 0.989), (0, r),
                           (mz * 0.42, r * 0.989), (mz * 0.80, r * 0.945), (mz, r * 0.86), (mz * 0.92, rc + 0.022), (mz * 0.62, rc)], c, lati=lati), "gomma", f"gomma{k}", gira=k)
        q = mz * 0.66
        m.aggiungi(tornio([(-q, rc + 0.006), (-q, rc - 0.010), (-q * 0.7, rc - 0.022), (q * 0.7, rc - 0.022), (q, rc - 0.010), (q, rc + 0.006)], c, lati=lati), cerchio, f"canale{k}", gira=k)
        m.aggiungi(tornio([(-q * 0.8, 0.001), (-q * 0.8, 0.030), (-q * 0.5, 0.038), (q * 0.5, 0.038), (q * 0.8, 0.030), (q * 0.8, 0.001)], c, lati=12), cerchio, f"mozzo{k}", gira=k)
        for i in range(razze):
            for v in (-1, 1):
                u0 = 2 * math.pi * i / razze + math.pi / 2
                an = []
                for rr, u, sp, lg in ((0.030, u0 + v * 0.35, 0.016, 0.013), ((rc + 0.03) / 2, u0 + v * 0.17, 0.013, 0.011), (rc - 0.016, u0 + v * 0.16, 0.015, 0.014)):
                    ra, tg = np.array([0, math.cos(u), math.sin(u)]), np.array([0, -math.sin(u), math.cos(u)])
                    an.append([c + ra * rr + tg * lg * a + np.array([sp * b, 0, 0]) for a, b in ((-1, -0.5), (-0.5, -1), (0.5, -1), (1, -0.5), (1, 0.5), (0.5, 1), (-0.5, 1), (-1, 0.5))])
                m.aggiungi(griglia(an), cerchio, f"razza{k}{i}{v}", gira=k)
    agg_dischi(m, 0.150, 0.105, (0.058, 0.070), campana="ottone")


def agg_dischi(m, davanti=0.155, dietro=0.115, x=(0.058, 0.060), lati=(1, -1), lati_dietro=(1,), campana="cerchione_nero"):
    """Dischi freno semplici al posto di quelli traforati del modello."""
    for k, rd, xx, ll in ((0, davanti, x[0], lati), (2, dietro, x[1], lati_dietro)):
        c = m.assi[k][0]
        for s in ll:
            m.aggiungi(tornio([(s * (xx - 0.003), rd * 0.64), (s * (xx - 0.003), rd), (s * (xx + 0.003), rd), (s * (xx + 0.003), rd * 0.64), (s * (xx - 0.003), rd * 0.64)], c, lati=28),
                       "disco_freno", f"disco{k}{s}", gira=k)
            for i in range(6):                                   # razze fra disco e mozzo
                u = i * math.pi / 3
                ra, tg = np.array([0, math.cos(u), math.sin(u)]), np.array([0, -math.sin(u), math.cos(u)])
                an = [[c + ra * r + tg * g * a + np.array([s * xx + b, 0, 0]) for a, b in ((-1, -0.002), (1, -0.002), (1, 0.002), (-1, 0.002))] for r, g in ((0.02, 0.014), (rd * 0.70, 0.010))]
                m.aggiungi(griglia(an), campana, f"campana{k}{s}{i}", gira=k)


def agg_specchi(m, x=0.25, y=-0.55, z=0.95, su=0.10, fuori=0.10, dietro=0.02, rx=0.055, rz=0.032):
    """Due specchietti col gambo, attaccati in (x, y, z)."""
    for s in (1, -1):
        c = np.array([s * (x + fuori), y + dietro, z + su])
        m.aggiungi(tubo([(s * x, y, z), (s * (x + fuori * 0.55), y + dietro * 0.4, z + su * 0.45), c + (0, -0.012, -0.01)], 0.007, 6), "plastica", f"gambo{s}")
        an = [[c + (rx * k * math.cos(u), d, rz * k * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for d, k in ((-0.03, 0.45), (-0.018, 0.9), (0.0, 1.0))]
        m.aggiungi(griglia(an, tappi=True), "plastica", f"specchio{s}")
        an = [[c + (rx * 0.88 * k * math.cos(u), 0.002, rz * 0.88 * k * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for k in (1.0, 0.3)]
        m.aggiungi(griglia(an, tappi=True), "cromo", f"vetro_specchio{s}")


def agg_scatola(m, x0, x1, y0, y1, z0, z1, mat="plastica", r=0.02, stringi=0.0):
    m.aggiungi(cassa(x0, x1, y0, y1, z0, z1, r, stringi), mat, f"scatola{x0}{y0}{z0}")


def agg_tubo(m, punti, r=0.012, mat="ferro", lati=8, pari=False):
    for s in ((1, -1) if pari else (1,)):
        m.aggiungi(tubo([(s * p[0], p[1], p[2]) for p in punti], r, lati), mat, f"tubo{punti[0]}{s}")


AGGIUNTE = {k[4:]: v for k, v in globals().items() if k.startswith("agg_")}


# ---------------------------------------------------------------- dai triangoli agli oggetti

def targa_moto(testo, font, n=128):
    """Targa quadrata su due righe (riga 0 = in basso, come vuole Blender)."""
    a = np.ones((n, n, 4), np.float32)
    a[..., :3] = (0.93, 0.93, 0.90)
    a[:, :10, :3] = a[:, -10:, :3] = (0.05, 0.16, 0.55)
    righe = [testo[:2], testo[2:]]
    for r, riga in enumerate(righe):
        k = 6 if r == 0 else 4
        larg = len(riga) * 6 * k - k
        x0, y0 = (n - larg) // 2, 14 + r * 60 + (0 if r == 0 else 8)
        for i, c in enumerate(riga):
            bit = font.get(c)
            for q, v in enumerate(bit or ""):
                if v == "1":
                    yy, xx = y0 + (q // 5) * k, x0 + i * 6 * k + (q % 5) * k
                    a[n - yy - k:n - yy, xx:xx + k, :3] = 0.05
    return a


def adesivo_pizza(font, n=128):
    """Adesivo del bauletto: la scritta PIZZA in rosso e sotto uno spicchio (riga 0 = in basso)."""
    a = np.ones((n, n, 4), np.float32)
    a[..., :3] = (0.86, 0.86, 0.84)
    rosso, crosta, formaggio, basilico = (0.72, 0.08, 0.06), (0.62, 0.36, 0.13), (0.95, 0.74, 0.26), (0.12, 0.42, 0.14)
    yy, xx = np.mgrid[0:n, 0:n]
    v = (yy - 6) / 66.0                                          # spicchio con la punta in basso
    dentro = (v > 0) & (v < 1) & (abs(xx - n / 2) < 36 * v)
    a[dentro, :3] = formaggio
    a[(abs(v - 1.0) < 0.10) & (abs(xx - n / 2) < 40), :3] = crosta
    for x, y, r, col in ((52, 58, 7, rosso), (74, 54, 7, rosso), (63, 34, 7, rosso), (64, 60, 3, basilico), (70, 40, 3, basilico)):
        a[(xx - x) ** 2 + (yy - y) ** 2 < r * r, :3] = col
    font = {"I": "01110001000010000100001000010001110", "Z": "11111000010001000100010001000011111", **font}
    k = 4
    x0 = (n - (5 * 6 * k - k)) // 2
    for i, ch in enumerate("PIZZA"):
        for q, bit in enumerate(font[ch]):
            if bit == "1":
                y, x = n - 10 - (q // 5) * k, x0 + i * 6 * k + (q % 5) * k
                a[y - k:y, x:x + k, :3] = rosso
    return a


def oggetto(m, sel, nome, mats, centro, budget=None, angolo=38, smussa=0):
    """Un oggetto di Blender dai triangoli scelti: vertici riuniti pezzo per pezzo, spigoli vivi solo oltre l'angolo."""
    V, src = m.V[sel], np.array([re.sub(r"_\d+\|.*?(\|retro)?$", r"\1", s) for s in m.src[sel]], object)
    _, g = np.unique(src.astype(str), return_inverse=True)
    q = np.round(V.reshape(-1, 3) / 2e-4).astype(np.int64)
    _, primo, idx = np.unique(np.concatenate([q, np.repeat(g, 3)[:, None]], 1), axis=0, return_index=True, return_inverse=True)
    f = idx.reshape(-1, 3)
    buone = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    me = bpy.data.meshes.new(nome)
    me.from_pydata((V.reshape(-1, 3)[primo] - centro).tolist(), [], f[buone].tolist())
    nomi = sorted(set(m.mat[sel][buone]))
    for x in nomi:
        me.materials.append(mats(x))
    me.polygons.foreach_set("material_index", np.array([nomi.index(x) for x in m.mat[sel][buone]], np.int32))
    if "bianco_auto_pizza" in nomi:                  # ogni adesivo è un quadrato: due triangoli con gli angoli in ordine
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for l, (u, v) in zip(p.loop_indices, ((0, 0), (1, 0), (1, 1)) if p.index % 2 == 0 else ((0, 0), (1, 1), (0, 1))):
                uv.data[l].uv = (u, v)
    if "targa" in nomi:
        uv, lati = me.uv_layers.new(name="UVMap"), V.reshape(-1, 3)
        lo, hi = lati.min(0), lati.max(0)
        for l in me.loops:
            p = me.vertices[l.vertex_index].co + Vector(centro)
            uv.data[l.index].uv = ((hi[0] - p.x) / (hi[0] - lo[0]), (p.z - lo[2]) / (hi[2] - lo[2]))
    me.validate()
    o = bpy.data.objects.new(nome, me)
    o.location = centro
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    if nome not in ("Targhe", "Adesivi"):
        d = o.modifiers.new("piatte", "DECIMATE")
        d.decimate_type, d.angle_limit, d.delimit = "DISSOLVE", math.radians(1.5), {"MATERIAL"}
        bpy.ops.object.modifier_apply(modifier=d.name)
        if smussa:
            b = o.modifiers.new("smusso", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap = smussa, 2, "ANGLE", math.radians(24), True
            bpy.ops.object.modifier_apply(modifier=b.name)
        t = o.modifiers.new("t", "TRIANGULATE")
        bpy.ops.object.modifier_apply(modifier=t.name)
        if budget and len(me.polygons) > budget:
            d = o.modifiers.new("budget", "DECIMATE")
            d.ratio = budget / len(me.polygons)
            bpy.ops.object.modifier_apply(modifier=d.name)
        me = o.data
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.set_sharp_from_angle(angle=math.radians(angolo))
        w = o.modifiers.new("w", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=w.name)
    return o


def costruisci(voce, materiale, salva_png, font):
    """Chiamata da veicoli_esterni.costruisci col modello già importato: ritorna i pezzi finiti."""
    spec = voce["moto"]
    bpy.context.view_layer.update()
    giro = {"+X": -math.pi / 2, "-X": math.pi / 2, "+Y": math.pi, "-Y": 0.0}[voce["muso"]]
    m = leggi(voce, Matrix.Rotation(giro, 4, "Z"))
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    letti = len(m.V)
    trova_ruote(m, spec)
    if spec.get("minimo"):
        num, lo, hi, _, _ = m.scatole()
        m.tieni(~np.isin(m.isola, num[(hi - lo).max(1) < spec["minimo"]]))
    for z in spec.get("togli_zona", []):
        m.tieni(~in_zona(m, z))
    if spec.get("macchie"):
        togli_macchie(m, spec["macchie"])
    for nome, *z in spec.get("materiali_zona", []):
        m.mat[in_zona(m, z)] = nome
    for nome, *z in spec.get("facce_zona", []):
        ce, z = m.V.mean(1), np.array(z, float)
        m.mat[(m.gira == -1) & np.all((ce >= z[0::2]) & (ce <= z[1::2]), 1)] = nome
    for reg, perno, scala in spec.get("adatta", []):
        q = np.array([bool(re.search(reg, x, re.I)) for x in m.src])
        lato = np.sign(m.V[q][..., 0].mean(1))                        # il punto vale a sinistra; a destra è specchiato
        pp = np.array(perno)[None, :] * np.stack([lato, np.ones_like(lato), np.ones_like(lato)], 1)
        m.V[q] = (m.V[q] - pp[:, None]) * scala + pp[:, None]
    for nome, arg in spec.get("aggiunte", []):
        AGGIUNTE[nome](m, **arg)
    via, girate, doppie = (facce_nostre if spec.get("nostra") else sistema_facce)(m)

    cache = {}

    def mats(nome):
        if nome not in cache:
            if nome == "targa":
                img = salva_png(f"targa_{voce['id']}", targa_moto("LE" + voce["id"] + "GT", font))
                cache[nome] = materiale("targa", (1, 1, 1), img)
            elif nome == "bianco_auto_pizza":
                cache[nome] = materiale(nome, (1, 1, 1), salva_png(nome, adesivo_pizza(font)))
            else:
                cache[nome] = materiale(nome, spec.get("colori", {}).get(nome) or COLORI[nome])
        return cache[nome]

    ferme = m.gira == -1
    pezzi = np.array([PEZZO.get(x, "Meccanica") for x in m.mat], object)
    budget, finali = spec.get("budget", {}), []
    for p in ("Scocca", "Meccanica", "Vetro_Parabrezza", "FariAnt", "FariPost", "Frecce", "Targhe", "Adesivi"):
        sel = ferme & (pezzi == p)
        if sel.any():
            finali.append(oggetto(m, sel, p, mats, (0, 0, 0), budget.get(p), spec.get("angolo", 38), spec.get("smussa", 0) if p == "Scocca" else 0))
    ruote = getattr(m, "quattro", None)
    if ruote:
        for k, (c, _) in enumerate(ruote):
            finali.append(oggetto(m, m.gira == 10 + k, f"Ruota{k}", mats, c, budget.get("Ruota")))
    else:
        for k in (0, 2):
            finali.append(oggetto(m, m.gira == k, f"Ruota{k}", mats, m.assi[k][0], budget.get(f"Ruota{k}")))
            e = bpy.data.objects.new(f"Ruota{k + 1}", None)       # Car vuole 4 ruote: l'altra è un punto vuoto
            e.location = m.assi[k][0]
            bpy.context.scene.collection.objects.link(e)
            finali.append(e)
    bpy.context.view_layer.update()
    tot = {o.name: len(o.data.polygons) for o in finali if o.type == "MESH"}
    p = m.V.reshape(-1, 3)
    d = np.ptp(p, axis=0)
    print(f"[moto] {voce['id']} {voce['nome']}: {sum(tot.values())} triangoli (letti {letti}; via {via}, girate {girate}, doppie {doppie}), "
          f"{d[1]:.2f} x {d[0]:.2f} x {p[:, 2].max():.2f} m, y {p[:, 1].min():.2f}..{p[:, 1].max():.2f}, {tot}")
    return finali
