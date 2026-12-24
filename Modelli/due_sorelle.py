"""
Faraglioni delle Due Sorelle a Torre dell'Orso (Melendugno): i due scogli gemelli davanti alla spiaggia e il terzo, più piccolo, rimasto mezzo
crollato. Modello nuovo di dicembre 2026.

    blender -b Modelli/due_sorelle.blend --python Modelli/due_sorelle.py
    blender -b Modelli/due_sorelle.blend --python Tools/blender_landmark.py -- esporta

La forma non è disegnata a occhio: è "scolpita" dalle sagome vere (Tools/sorgenti/due_sorelle/misure.json). Un cubetto di roccia resta solo se cade
dentro la pianta della Carta Tecnica e dentro il profilo degli scogli in tutte e tre le foto, ognuna con la sua fotocamera ricostruita. Poi si
arrotondano gli spigoli, si scavano banchi, crepe e battigia, e la pelle la tira fuori Modelli/roccia.py come per la Grotta della Poesia.

Coordinate della ricetta: metri dal centro degli scogli, x = est, y = nord, z = quota del gioco (mare a -0,6).
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import roca_poesia as P  # noqa: E402
import roccia  # noqa: E402
import scultura  # noqa: E402
from roccia import distanza, firma, liscio  # noqa: E402

ID = "due_sorelle"
MIS = json.load(open(os.path.join(P.RADICE, "Tools/sorgenti/due_sorelle/misure.json"), encoding="utf-8"))
LAT, LON = 40.26982, 18.43688
PUNTO = (12.0, -60.0)                                           # il punto del luogo, sulla scogliera di fronte; gli scogli stanno nel loro punto vero
MARE = P.MARE
BA = P.BA
CR, MA, NE, SF = "due_calcare", "due_macchia", "due_nero", "due_sfumo"
kit.COLORS.update({CR: (0.92, 0.80, 0.56), MA: (0.33, 0.38, 0.17), NE: (0.36, 0.31, 0.23), SF: (0.62, 0.54, 0.40)})
kit.TILE.update({CR: 6.0, MA: 2.0, NE: 6.0, SF: 6.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (CR, MA, NE, SF)

PONENTE, LEVANTE = [tuple(p) for p in MIS["ponente"]], [tuple(p) for p in MIS["levante"]]
MASSO = (7.3, -3.6, 0.9, 1.35, 1.3, 1.9)                        # il masso incastrato fra i due: centro, quota sul mare, mezze misure
TERZO = [(76.0, -14.4), (77.6, -12.6), (81.2, -12.7), (83.4, -14.4), (82.9, -16.6), (80.6, -18.6), (78.4, -20.2), (76.8, -18.2)]     # com'è dal 2022
CIUFFI = [[(-8.0, -0.6), (-6.4, 0.9), (-4.4, 1.0), (-2.4, -0.4), (-0.7, -2.4), (-0.9, -3.9), (-2.4, -3.6), (-3.6, -4.9), (-6.2, -4.7), (-7.6, -3.2)], [(-10.2, -1.2), (-9.0, -1.4), (-9.2, -4.0), (-10.4, -3.6)],
          [(16.6, 3.8), (18.6, 3.2), (18.8, 0.2), (17.9, -2.6), (16.7, -2.4), (16.9, 0.6)]]
# la spaccatura fra i due: le pareti che non vedono mai il sole, nere d'alghe (pianta e quota a cui finiscono)
NERO = {"ponente": ([(4.4, -3.0), (5.3, 0.6), (6.6, 9.0), (11.0, 9.0), (11.0, -3.0)], 4.6), "levante": ([(4.0, 4.4), (8.9, 4.4), (9.5, 0.0), (8.9, -2.6), (8.1, -6.0), (4.0, -6.0)], 2.9)}
N1, N2, N3 = roccia.Rumore(41), roccia.Rumore(42), roccia.Rumore(43)

_g = P.Proiezione(P.MONDO).gioco(LAT, LON)
GIOCO = (float(_g[0]), float(_g[1]))
_o = (GIOCO[0] - P.GIOCO[0], GIOCO[1] - P.GIOCO[1])
_q = [(x - _o[0], y - _o[1]) for x, y in P.COSTA_GIOCO]
_v = [i for i, q in enumerate(_q) if abs(q[0]) < 420 and abs(q[1]) < 420]
SUOLO = _q[_v[0]:_v[-1] + 1] + [(-600, _q[_v[-1]][1]), (-600, _q[_v[0]][1])]


def terreno(x, y):
    return P.terreno(np.asarray(x) + _o[0], np.asarray(y) + _o[1])


def sagoma(vista, chi):
    """funzione (X, Y, quota sul mare) -> metri dentro il profilo visto da quella fotocamera (negativi = fuori)."""
    x, y, z, yaw, pit, rol, f = vista["camera"]
    w, h = vista["foto"]
    a, b, c = (math.radians(q) for q in (yaw, pit, rol))
    fw = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])
    r = np.array([math.cos(a), -math.sin(a), 0.0])
    u = np.cross(r, fw)
    r, u = r * math.cos(c) + u * math.sin(c), u * math.cos(c) - r * math.sin(c)
    passo = 4.0
    gx, gy = np.meshgrid(np.arange(0, w + passo, passo), np.arange(0, h + passo, passo), indexing="ij")
    giro = [tuple(p) for p in vista[chi]]
    basso = max(p[1] for p in giro)
    d = firma(giro, gx, gy)
    d = np.where(gy > basso - 12, np.maximum(d, 40.0), d)                          # sotto il pelo dell'acqua la foto non dice niente

    def dentro(X, Y, q):
        dx, dy, dz = X - x, Y - y, q - z
        fondo = dx * fw[0] + dy * fw[1] + dz * fw[2]
        i = np.clip((w / 2 + f * (dx * r[0] + dy * r[1] + dz * r[2]) / fondo) / passo, 0, d.shape[0] - 1.01)
        j = np.clip((h / 2 - f * (dx * u[0] + dy * u[1] + dz * u[2]) / fondo) / passo, 0, d.shape[1] - 1.01)
        m, n = i.astype(int), j.astype(int)
        s, t = i - m, j - n
        return (d[m, n] * (1 - s) * (1 - t) + d[m + 1, n] * s * (1 - t) + d[m, n + 1] * (1 - s) * t + d[m + 1, n + 1] * s * t) * fondo / f
    return dentro


def minimo(a, b, k):
    """il più piccolo dei due, con lo spigolo arrotondato su k metri."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def crepa(X, Y, x, y, gradi, largo=0.15):
    """fenditura verticale: quanto togliere alla roccia vicino a un piano che passa per x, y."""
    a = math.radians(gradi)
    d = (X - x) * math.cos(a) - (Y - y) * math.sin(a) + 0.35 * N2(X / 2.0, Y / 2.0, 3.0)
    return 0.42 * np.exp(-(d / largo) ** 2)


def sorella(chi, giro, crepe, solchi, massi=()):
    h = 0.25
    g = np.array(giro)
    x, y, z = np.arange(g[:, 0].min() - 4, g[:, 0].max() + 4, h), np.arange(g[:, 1].min() - 4, g[:, 1].max() + 4, h), np.arange(-3.8, 13.0, h)
    X, Y = np.meshgrid(x, y, indexing="ij")
    mare, scogliera, spiaggia = (sagoma(v, chi) for v in MIS["viste"].values())
    pianta = firma(giro, X, Y)
    fessure = np.maximum.reduce([crepa(X, Y, *c) for c in crepe])
    f = np.empty((len(x), len(y), len(z)), np.float32)
    for k, q in enumerate(z):
        s = q - MARE                                                               # metri sul mare
        banco = N2(X / 16, Y / 16, s / 0.55 + 0.5 * N1(X / 12, Y / 12, 9.0))
        grana = N3(X / 1.5, Y / 1.5, s / 1.1)
        largo = 0.9 * liscio(0.8, 2.6, s) + 0.8 * liscio(6.0, 8.0, s) - 0.35 * math.exp(-((s - 0.35) / 0.45) ** 2) + 0.55 * max(0.0, -0.3 - s)     # sbalzo, solco di battigia, piede
        v = pianta + largo
        if s > -0.2:
            t = max(s, 0.45)
            v = minimo(minimo(np.minimum(mare(X, Y, t), spiaggia(X, Y, t) + 0.25), scogliera(X, Y, t), 0.45) + 0.14, v, 0.6) + 0.17
        v = v + 0.15 * np.sign(banco) * np.abs(banco) ** 0.6 + 0.17 * grana + 0.07 * N1(X / 0.6, Y / 0.6, s / 0.5) - fessure * liscio(8.0, 5.5, s)
        for alto, fondo, spesso in solchi:                                         # i banchi teneri mangiati dal vento, sotto quelli duri
            u = s - alto - 0.35 * N1(X / 7, Y / 7, alto)
            v = v - fondo * (0.65 + 0.5 * N2(X / 2.5, Y / 2.5, alto)) * np.exp(-(np.where(u > 0, u * 2.2, u) / spesso) ** 2)
        for a, b, c, rx, ry, rz in massi:
            u = np.sqrt(((X - a) / rx) ** 2 + ((Y - b) / ry) ** 2 + ((s - c) / rz) ** 2)
            v = np.maximum(v, (1 - u) * 1.3 + 0.16 * grana)
        f[:, :, k] = v
    v, q = roccia.superficie(f, x[0], y[0], z[0], h, h)
    # gli arbusti grassi in cima: una coltre di cuscini attorno alla roccia, che ai bordi finisce sotto la pietra
    dove = macchia(X, Y)[..., None]
    Z = z[None, None, :]
    X, Y = X[..., None], Y[..., None]
    cuscini = 0.40 + 0.42 * N1(X / 1.0, Y / 1.0, Z / 1.0) + 0.34 * N2(X / 0.6, Y / 0.6, Z / 0.6)
    alto = np.minimum(liscio(2.6, 3.4, Z), liscio(8.6, 7.8, Z))
    spesso = np.where(alto > 0, np.minimum(np.maximum(cuscini, 0.10), 0.8 * dove) * alto, -0.3)
    vm, qm = roccia.superficie((f + np.maximum(spesso, -0.3)).astype(np.float32), x[0], y[0], z[0], h, h)
    c = vm[qm].mean(1)
    n = roccia.normali(vm, qm[:, :3])
    verde = (macchia(c[:, 0], c[:, 1]) > -0.05) & (c[:, 2] > 2.7) & (c[:, 2] < 8.5) & (n[:, 2] > -0.75)
    return isolate(v, q), (vm, qm[verde])


def isolate(v, q):
    """via le briciole staccate in aria: restano i pezzi grandi."""
    padre = np.arange(len(v))
    while True:                                                                    # ogni vertice prende il numero più basso dei vicini
        m = padre[q].min(1)
        nuovo = padre.copy()
        np.minimum.at(nuovo, q.ravel(), np.repeat(m, 4))
        nuovo = nuovo[nuovo]
        if (nuovo == padre).all():
            break
        padre = nuovo
    n = np.bincount(padre, minlength=len(v))
    return v, q[n[padre[q[:, 0]]] > 1500]


def terzo():
    """lo scoglio piccolo: nel 2010 era un cuneo lungo 14 metri, oggi ne resta la testa a ponente, coi banchi inclinati e le macerie sott'acqua."""
    h = 0.3
    x, y, z = np.arange(72.5, 91, h), np.arange(-23, -4.5, h), np.arange(-3.8, 7.6, h)
    X, Y = np.meshgrid(x, y, indexing="ij")
    d = firma(TERZO, X, Y)
    f = np.empty((len(x), len(y), len(z)), np.float32)
    for k, q in enumerate(z):
        s = q - MARE
        storto = s + 0.20 * (X - 80) + 0.10 * (Y + 16)                              # i banchi pendono verso ponente
        banco = N2(X / 16, Y / 16, storto / 0.6)
        filo = 1.15 * liscio(4.2, 1.2, s) * liscio(83.5, 77.0, X) + 0.13 * max(0.0, s) - 0.5 * max(0.0, -s) + 0.3 * math.exp(-((s - 0.35) / 0.45) ** 2)
        v = np.minimum(d - filo, (6.3 + 0.35 * N1(X / 2, Y / 2, 1.0) - storto) * 0.9)
        f[:, :, k] = v + 0.28 * np.sign(banco) * np.abs(banco) ** 0.6 + 0.26 * N3(X / 1.7, Y / 1.7, s / 1.2)
    Z = z[None, None, :]
    for i, (a, b, c, rx, ry, rz) in enumerate([(85.6, -11.2, -1.4, 2.3, 1.8, 1.2), (82.0, -9.4, -1.6, 1.8, 1.5, 1.0), (87.2, -14.6, -1.5, 1.6, 2.0, 0.85), (86.4, -8.2, -2.2, 1.7, 1.4, 1.0)]):
        f = np.maximum(f, P.sasso(X[..., None], Y[..., None], Z, a, b, c, rx, ry, rz, 3.0 * i))
    return roccia.superficie(f.astype(np.float32), x[0], y[0], z[0], h, h)


def macchia(x, y):
    """positivo dove sta il tappeto di arbusti grassi in cima agli scogli (dall'ortofoto)."""
    return np.maximum.reduce([firma(p, x, y) for p in CIUFFI]) + 1.1 * N1(x / 1.4, y / 1.4, 11.0) + 0.6 * N2(x / 0.7, y / 0.7, 12.0)


def posa(v, t, m):
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(t[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in v[usati].tolist()], nuovi.reshape(-1, 3).tolist())


def pelle(v, q, molti, pochi, chi=""):
    vf, tf = roccia.alleggerisci(v, q, molti)
    tf = tf[vf[tf][:, :, 2].max(1) > -3.05]
    vu, tu = roccia.alleggerisci(vf, tf, pochi)
    riva = lambda p: p[:, 2] - (MARE + 0.62 + 0.30 * N1(p[:, 0] / 2.2, p[:, 1] / 2.2, 31.0))
    nero = lambda p: np.full(len(p), -1.0)
    if chi:
        giro, quota = NERO[chi]
        nero = lambda p: np.minimum(firma(giro, p[:, 0], p[:, 1]), (quota + 1.1 * N1(p[:, 0] / 1.3, p[:, 1] / 1.3, p[:, 2] / 5) - p[:, 2]) * 0.8)
        vf, tf = roccia.taglia_su(vf, tf, nero(vf))
        vf, tf = roccia.taglia_su(vf, tf, nero(vf) + 0.75)
    sale = lambda p: riva(p) - 0.38 - 0.30 * N2(p[:, 0] / 0.9, p[:, 1] / 0.9, 33.0)
    vf, tf = roccia.taglia_su(vf, tf, riva(vf))
    vf, tf = roccia.taglia_su(vf, tf, sale(vf))
    c = vf[tf].mean(1)
    m = np.full(len(tf), CR, object)
    m[(nero(c) > -0.75) | (sale(c) < 0)] = SF
    m[nero(c) > 0] = NE
    m[riva(c) < 0] = BA
    posa(vf, tf, m)
    P.solo_urto([tuple(p) for p in vu.tolist()], tu.tolist())


def texture():
    img = {k: t for k, t in P.texture().items() if k == BA}
    rng = np.random.default_rng(77)
    N = roccia.nuvole
    t = np.ones((256, 256, 3)) * np.array(kit.COLORS[MA]) * (1 + 0.10 * N(rng, 256, 260) + 0.17 * N(rng, 256, 7) + rng.uniform(-0.12, 0.12, (256, 256)))[..., None]
    t = np.where((N(rng, 256, 9) > 1.2)[..., None], t * np.array((1.25, 1.22, 1.0)), t)
    t[N(rng, 256, 6) < -1.25] *= 0.55
    img[MA] = roccia.immagine(MA, t, os.path.join(kit.HERE, "textures"))
    # calcarenite color crema: alveoli del salmastro, banchi appena accennati, licheni grigi
    y = np.mgrid[0:256, 0:256][0]
    onda = (y + 5 * N(rng, 256, 2200)).astype(int) % 256
    banco = np.interp(np.arange(257), np.linspace(0, 256, 13), (lambda q: np.r_[q, q[:1]])(rng.uniform(-1, 1, 12)))[:256]
    t = np.ones((256, 256, 3)) * np.array(kit.COLORS[CR]) * (1 + 0.06 * banco[onda] + 0.035 * N(rng, 256, 500) + 0.03 * N(rng, 256, 30) + rng.uniform(-0.035, 0.035, (256, 256)))[..., None]
    g = np.clip(N(rng, 256, 700) - 0.8, 0, 1)[..., None]
    t = t * (1 - g * np.array((0.12, 0.10, 0.05)))
    a = np.clip(N(rng, 256, 7) - 1.0, 0, 1) * np.clip(0.6 + 0.6 * N(rng, 256, 700), 0, 1)
    t *= (1 - 0.30 * a)[..., None]
    t *= (1 + 0.08 * np.roll(a, 2, 0))[..., None]
    for k in (47, 118, 196):                                                       # tre fughe fra i banchi
        d = np.abs((onda - k + 128) % 256 - 128)
        t *= (1 - 0.22 * np.clip(0.4 + 0.6 * N(rng, 256, 500), 0, 1) * np.exp(-(d / 1.8) ** 2))[..., None]
    img[CR] = roccia.immagine(CR, t, os.path.join(kit.HERE, "textures"))
    for k in (NE, SF):
        n = np.array(kit.COLORS[k]) * (1 + 0.14 * N(rng, 256, 400) + 0.10 * N(rng, 256, 14))[..., None] * (t.mean(2, keepdims=True) / t.mean())
        img[k] = roccia.immagine(k, n, os.path.join(kit.HERE, "textures"))
    return img


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    for chi, giro, crepe, solchi, massi in (("ponente", PONENTE, [(-10.6, -2.0, 70), (-9.2, -5.4, 48), (-5.6, -6.8, 30), (1.6, -2.4, 20)], [(8.6, 0.30, 0.5), (4.3, 0.42, 0.5), (3.1, 0.28, 0.35), (1.5, 0.30, 0.4)], ()),
                                   ("levante", LEVANTE, [(11.8, -5.2, 38), (17.6, -4.0, 14)], [(9.0, 0.38, 0.55), (6.4, 0.25, 0.5), (4.6, 0.32, 0.6), (1.5, 0.22, 0.4)], (MASSO,))):
        (v, q), (vm, qm) = sorella(chi, giro, crepe, solchi, massi)
        print("   %s: alto %.1f m sul mare" % (chi, v[:, 2].max() - MARE))
        pelle(v, q, 7600, 1000, chi)
        vm, tm = roccia.alleggerisci(vm, qm, 1500 if chi == "ponente" else 600)
        posa(vm, tm, np.full(len(tm), MA, object))
    pelle(*terzo(), 2400, 420)
    dx, dy = PUNTO
    zp = float(terreno(dx, dy))
    print("punto: dentro la terra del gioco di %.1f m, quota %.2f" % (firma(SUOLO, np.array([dx]), np.array([dy]))[0], zp))
    for nome, giro in (("sorelle", PONENTE + LEVANTE), ("terzo", TERZO)):
        g = np.array(giro)
        print("   %s: a %.1f m dalla riva" % (nome, -firma(SUOLO, g[:, 0], g[:, 1]).max()))
    print("offset nel world.json: %.1f, %.1f" % (dx, dy))
    sposta = lambda v: [(x - dx, y - dy, z - zp) for x, y, z in v]
    for m in kit.parts:
        kit.parts[m][0][:] = sposta(kit.parts[m][0])
    scultura._COLL["v"][:] = sposta(scultura._COLL["v"])
    for m in sorted(kit.parts, key=lambda m: -len(kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    scultura.vesti(ob, texture())
    ob["lod1_min"] = 0.3
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    print("CLEAR", ";".join(f"{x - dx:.1f},{y - dy:.1f}" for x, y in [(-14, -9), (26, -8), (90, -22), (90, -5), (26, 10), (2, 14), (-14, 6)]))
    kit.save()


if __name__ == "__main__":
    main()
