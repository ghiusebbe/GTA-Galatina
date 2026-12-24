"""
Torre di Roca Vecchia, detta anche Torre di Maradico (Melendugno, 1568): la torre costiera mezza crollata sul suo isolotto, con la stanza a volta
aperta verso ponente, le vasche della cava antica sul lato sud e la casamatta sulla punta. Modello nuovo di dicembre 2026.

    blender -b Modelli/roca_torre.blend --python Modelli/roca_torre.py
    blender -b Modelli/roca_torre.blend --python Tools/blender_landmark.py -- esporta

Fatta come la Grotta della Poesia (roca_poesia.py: stessi materiali, stesso modo di scavare la roccia); costa e quote dell'isolotto sono quelle
della Carta Tecnica (Tools/sorgenti/roca_torre/carta.json). La torre è scolpita con lo stesso sistema, a cubetti di 20 cm: così i crolli
sono a gradoni di conci, come i veri. Nel gioco l'isolotto sta davanti alla punta a nord della Grotta, nella direzione giusta ma più vicino
(200 m invece di 320), perché fuori dai paesi le distanze sono accorciate.

Coordinate della ricetta: metri dal centro della torre, x = est, y = nord, z = quota del gioco (mare a -0,6).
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

ID = "roca_torre"
CARTA = json.load(open(os.path.join(P.RADICE, "Tools/sorgenti/roca_torre/carta.json")))
VERA = (-156.0, 280.0)                                          # la torre vera, in metri dal centro della vasca della Grotta
QUI = (-80.0, 182.0)                                            # dove sta nel gioco, sempre dal centro della vasca
PUNTO = (-81.0, -3.0)                                           # il punto del luogo (dalla torre), sulla terra del gioco
MARE = P.MARE
RO, ER, PA, FA, BA, SC = P.RO, P.ER, P.PA, P.FA, P.BA, P.SC
TO, CA, OM = "poe_torre", "poe_cemento", "poe_ombra"
kit.COLORS.update({TO: (0.82, 0.71, 0.52), CA: (0.55, 0.53, 0.48), OM: (0.10, 0.09, 0.08)})
kit.TILE.update({TO: 3.6, CA: 2.0})
kit.FLAT_SHEETS = tuple(kit.FLAT_SHEETS) + (TO, OM)

via = lambda p: (p[0] - VERA[0], p[1] - VERA[1]) + tuple(p[2:])
ISOLA = [via(p)[:2] for p in CARTA["isola"]][:-1]
QUOTE = [via(p) for p in CARTA["quote"]]
# quello che la carta non quota, dalle foto e dall'ortofoto: il ripiano di sud, la lingua bassa a nord-est, le rive
RIVE = [(-20, 16, 2.6), (-32, 6, 2.6), (-36, -4, 2.6), (-22, 22, 1.2), (-6, 21, 1.6), (6, 20, 2.2), (14, 12, 3.6), (20, 4, 4.2), (24, -8, 4.0), (28, -5.5, 3.9), (33, -11, 2.6), (18, -20, 3.2),
        (10, -28, 2.4), (2, -32, 2.2), (-8, -29, 2.5), (-26, -24, 2.7), (-34, -14, 2.4), (-14, -22, 2.4), (4, -22, 3.0), (30, 20, 0.9), (32, 30, 1.0), (26, 40, 0.8), (36, 12, 0.7), (20, 42, 0.6), (30, 6, 1.6),
        (0, 0, 5.5), (6, 4, 5.3), (-8, 6, 5.3), (-20, 4, 4.6), (-28, 0, 3.8), (10, -4, 5.6), (-4, 12, 4.4)]
BALZO = [(-60, -13), (-24, -15.5), (-10.4, -14.7), (-7, -17.5), (3, -13.5), (12, -15.1), (22, -15), (30, -12.5), (60, -13), (60, -60), (-60, -60)]     # sotto il balzo di sud il ripiano sta due metri più giù
VASCHE = [([(-14.6, -14.8), (-3.8, -20.6), (-5.6, -23.8), (-16.4, -18.2)], 0.9), ([(-17.8, -27.4), (-10, -23.2), (-7.2, -26.2), (-13, -31.5)], 0.2), ([(5, -18), (11, -20.5), (9.5, -24), (3.6, -21.4)], 1.7)]
CASAMATTA = (28.0, -5.8)
BASSO = 5.35                                                    # quota del piede della torre
GIRO = math.atan2(-3.1, 7.0)                                    # la facciata di levante guarda un po' verso sud
N1, N2, N3 = roccia.Rumore(11), roccia.Rumore(12), roccia.Rumore(13)


def quota(X, Y):
    su = [q for q in QUOTE if firma(BALZO, np.array([q[0]]), np.array([q[1]]))[0] < 0.6 and q[2] > 0.8] + [q for q in RIVE if q[1] > -16]
    giu = [q for q in QUOTE if firma(BALZO, np.array([q[0]]), np.array([q[1]]))[0] > 0.6] + [q for q in RIVE if q[1] < -12]
    ha, hb = roccia.quote(su, X, Y), roccia.quote(giu, X, Y)
    s = -firma(BALZO, X, Y) + 0.5 * N1(X / 2.3, Y / 2.3)
    h = hb + (ha - hb) * liscio(-0.4, 0.4, s)
    for giro, fondo in VASCHE:                                                     # la cava antica: vasche tagliate dritte nella roccia
        d = firma(giro, X, Y)
        h = np.where(d > -0.25, np.minimum(h, fondo + np.maximum(0, h - fondo) * liscio(0.25, -0.25, d)), h)
    piano = liscio(4.5, 7.0, np.hypot(X, Y))                                       # attorno alla torre il suolo è in piano
    h = BASSO + (h - BASSO) * piano
    rive = liscio(0.5, 9.0, distanza(ISOLA, X, Y))
    return h + (0.25 * N1(X / 5, Y / 5, 3.3) + 0.28 * (0.35 - np.abs(N2(X / 2.4, Y / 2.4, 7.7)))) * piano - 0.5 * (1 - rive) * liscio(1.5, 3.0, h)


def isola():
    hx, hz = 0.5, 0.4
    x, y, z = np.arange(-48, 43, hx), np.arange(-41, 51, hx), np.arange(-3.8, 7.4, hz)
    X, Y = np.meshgrid(x, y, indexing="ij")
    H, dc = quota(X, Y), firma(ISOLA, X, Y)
    f = np.empty((len(x), len(y), len(z)), np.float32)
    for k, q in enumerate(z):
        s = N2(X / 11, Y / 11, q / 0.75 + 0.5 * N1(X / 14, Y / 14, 9.0))
        strati = np.sign(s) * np.abs(s) ** 0.6
        filo = 0.2 + 0.18 * max(0.0, q) + 0.9 * math.exp(-((q + 0.15) / 0.5) ** 2) - 0.45 * max(0.0, -1.0 - q)
        f[:, :, k] = np.minimum(H - q, dc - filo + 0.75 * strati + 0.45 * N3(X / 2.4, Y / 2.4, q / 1.7))
    return roccia.superficie(f, x[0], y[0], z[0], hx, hz)


def erba(x, y):
    s = np.minimum(firma([(-34, 4), (-22, 15), (-8, 14.5), (6, 11), (10, 3), (10, -7), (4, -12.5), (-6, -15), (-20, -10), (-33, -4)], x, y), 4.0)
    s = np.maximum(s, firma([(-34, -15), (-27, -14), (-14, -24), (-18, -26)], x, y))
    return s + 1.8 * N1(x / 6, y / 6, 11.0) + 0.8 * N2(x / 2, y / 2, 12.0)


SENTIERI = [[(-10, -16), (-7, -10), (-6, -5), (-1, -6.5), (5, -7), (12, -8), (24, -7)], [(-7, -10), (-18, -9), (-30, -7)]]


def sentiero(x, y):
    return 0.7 - distanza(SENTIERI, x, y, False) + 0.45 * N1(x / 2.5, y / 2.5, 21.0)


def terreno():
    v, q = isola()
    vf, tf = roccia.alleggerisci(v, q, 24000)
    c, n = vf[tf].mean(1), roccia.normali(vf, tf)
    tf = tf[~((c[:, 2] < -3.05) | ((np.hypot(c[:, 0], c[:, 1]) < 3.2) & (n[:, 2] > 0.5)))]      # via il fondo e quello che sta sotto la torre
    vu, tu = roccia.alleggerisci(vf, tf, 2600)
    vf, tf = roccia.alleggerisci(vf, tf, 12500)
    for s in (erba, sentiero):
        n = roccia.normali(vf, tf)
        vf, tf = roccia.taglia_su(vf, tf, s(vf[:, 0], vf[:, 1]), (n[:, 2] > 0.66) & (vf[tf][:, :, 2].min(1) > 1.6))
    riva = lambda x, y: 0.15 + 0.4 * N1(x / 4, y / 4, 31.0)
    vf, tf = roccia.taglia_su(vf, tf, vf[:, 2] - riva(vf[:, 0], vf[:, 1]))
    n, c = roccia.normali(vf, tf), vf[tf].mean(1)
    x, y, z = c.T
    piano = n[:, 2] > 0.66
    m = np.full(len(tf), FA, object)
    m[piano] = RO
    m[piano & (z > 1.6) & (erba(x, y) > 0)] = ER
    m[piano & (z > 1.6) & (sentiero(x, y) > 0)] = PA
    m[z < riva(x, y)] = BA
    posa(vf, tf, m)
    P.solo_urto([tuple(p) for p in vu.tolist()], tu.tolist())


def posa(v, t, m):
    for k in sorted(set(m)):
        i = np.nonzero(m == k)[0]
        usati, nuovi = np.unique(t[i], return_inverse=True)
        kit.add(k, [tuple(p) for p in v[usati].tolist()], nuovi.reshape(-1, 3).tolist())


def torre():
    """tronco di piramide di conci, alto 8,6: sopra i cinque metri il lato di ponente è venuto giù e si vede la stanza a volta con la
    finestrella verso il mare."""
    h = 0.2
    u, w, z = np.arange(-4.8, 4.9, h), np.arange(-4.8, 4.9, h), np.arange(-1.0, 9.4, h)
    U, W, Z = np.meshgrid(u, w, z, indexing="ij")
    corso = np.floor(Z / 0.40 + 0.01)
    rotto = lambda a, passo, seme: N1(np.floor(a / passo) * 0.73 + seme, corso * 0.71, seme)       # denti di muro: a conci, non a onde
    lato = 4.0 - 0.142 * Z + 0.15 * N3(U / 0.7, W / 0.7, Z / 0.42) + 0.12 * N1(U / 2.2, W / 2.2, Z / 1.6) - 0.05 + 0.03 * N2(np.floor(U / 0.55), np.floor(W / 0.55), corso)
    f = lato - np.maximum(np.maximum(np.abs(U), np.abs(W)), (np.abs(U) + np.abs(W)) * 0.5 + 0.18 * (1 + rotto(U + W, 0.7, 1.0)))      # spigoli smangiati
    f = f - 0.55 * np.clip(N2(U / 1.6, W / 1.6, Z / 0.9) - 0.42, 0, 1)                       # paramento caduto a chiazze
    cima = 8.85 + 0.35 * N1(np.floor(U / 0.5) * 0.6, np.floor(W / 0.5) * 0.6, 2.2) - 0.20 * np.exp(-((W - 0.2) / 0.9) ** 2)
    f = np.minimum(f, cima - Z)
    su = Z > 4.75 + 0.45 * rotto(W, 0.5, 3.0)
    ponente = U + 4.0 - 0.142 * Z - (2.35 - 0.16 * (Z - 5) + 0.75 * rotto(W, 0.5, 5.0))
    nord = (4.0 - 0.142 * Z) - W - np.clip(0.55 - 0.12 * (Z - 5) + 0.45 * rotto(U, 0.5, 7.0), 0, 2) * (U < 0.6)
    sud = (4.0 - 0.142 * Z) + W - np.clip(0.45 - 0.06 * (Z - 5) + 0.45 * rotto(U, 0.5, 9.0), 0, 2) * (U < 0.9)
    f = np.where(su, np.minimum.reduce([f, ponente, nord, sud]), f)
    # la stanza a volta, asse levante-ponente, e la finestra strombata
    sesto = np.where(Z < 6.3, 1.75 - np.abs(W), 1.75 - np.hypot(W, Z - 6.3))
    stanza = np.minimum.reduce([sesto, Z - 4.85, 1.75 - U + 0.05 * N3(U, W * 2, Z * 2)])
    larga = 0.34 + 0.16 * np.clip(2.6 - U, 0, 1)
    buco = np.minimum.reduce([np.where(Z < 6.75, larga - np.abs(W), larga - np.hypot(W, Z - 6.75)), Z - 5.85, U - 1.2])
    f = np.minimum(f, -np.maximum(stanza, buco))
    v, q = roccia.superficie(f.astype(np.float32), u[0], w[0], z[0], h, h)
    vf, tf = roccia.alleggerisci(v, q, 6500)
    tf = tf[vf[tf][:, :, 2].max(1) > -0.9]
    vu, tu = roccia.alleggerisci(v, q, 500)
    a, b = math.cos(GIRO), math.sin(GIRO)
    gira = lambda p: np.stack([p[:, 0] * a - p[:, 1] * b, p[:, 0] * b + p[:, 1] * a, p[:, 2] + BASSO], 1)
    n, c = roccia.normali(vf, tf), vf[tf].mean(1)
    m = np.full(len(tf), TO, object)
    m[(n[:, 2] > 0.8) & (c[:, 2] > 4.4) & (N1(c[:, 0], c[:, 1], 4.0) > -0.25)] = ER                       # erba e cappero sulle rotture
    posa(gira(vf), tf, m)
    P.solo_urto([tuple(p) for p in gira(vu).tolist()], tu.tolist())


def casamatta():
    """la piccola casamatta tonda della seconda guerra sulla punta di levante: cupola di cemento con la feritoia."""
    cx, cy = CASAMATTA
    z = float(quota(np.array([[cx]]), np.array([[cy]]))[0, 0]) - 0.3
    g, prof = 14, [(1.75, 0.0), (1.70, 0.95), (1.95, 1.0), (1.85, 1.35), (1.45, 1.75), (0.8, 2.0), (0.0, 2.08)]
    v, f = [], []
    for r, h in prof[:-1]:
        v += [(cx + r * math.cos(2 * math.pi * k / g), cy + r * math.sin(2 * math.pi * k / g), z + h) for k in range(g)]
    v.append((cx, cy, z + prof[-1][1]))
    for i in range(len(prof) - 2):
        f += [[i * g + k, i * g + (k + 1) % g, (i + 1) * g + (k + 1) % g, (i + 1) * g + k] for k in range(g)]
    f += [[(len(prof) - 2) * g + k, (len(prof) - 2) * g + (k + 1) % g, len(v) - 1] for k in range(g)]
    kit.add(CA, v, f)
    P.solo_urto(v, f)
    for s in (-0.2, 1.1, 2.5, 4.3):                                                # feritoie verso il mare e porticina verso terra
        a, b = math.cos(s), math.sin(s)
        l, z0, z1 = (0.38, 0.05, 0.9) if s == 2.5 else (0.45, 0.55, 0.85)
        p = [(cx + 1.735 * a - b * t, cy + 1.735 * b + a * t, z + q) for q in (z0, z1) for t in (-l, l)]
        kit.add(OM, p, [[0, 1, 3, 2]])


def main():
    kit.start()
    sol = scultura.collisioni_inizio()
    sol(False)
    terreno()
    torre()
    casamatta()
    dx, dy = PUNTO
    zp = float(P.terreno(QUI[0] + dx, QUI[1] + dy))
    print("punto: dentro la terra del gioco di %.1f m, quota %.2f" % (firma(P.SUOLO, np.array([QUI[0] + dx]), np.array([QUI[1] + dy]))[0], zp))
    g = np.array(ISOLA) + QUI
    print("canale fra isolotto e terra: da %.1f m" % -firma(P.SUOLO, g[:, 0], g[:, 1]).max())
    print("offset nel world.json: %.1f, %.1f" % (P.VASCA[0] + QUI[0] + dx, P.VASCA[1] + QUI[1] + dy))
    sposta = lambda v: [(x - dx, y - dy, z - zp) for x, y, z in v]
    for m in kit.parts:
        kit.parts[m][0][:] = sposta(kit.parts[m][0])
    scultura._COLL["v"][:] = sposta(scultura._COLL["v"])
    for m in sorted(kit.parts, key=lambda m: -len(kit.parts[m][1])):
        print("   %-16s %6d" % (m, sum(len(f) - 2 for f in kit.parts[m][1])))
    ob = kit.build(ID)
    scultura.collisioni_fine(ID + "_collisioni")
    img = scultura.pietre_texture("roca_", 1568, {TO: ("conci", 256, 16, 8, 0.12, 0.60, 0.20), CA: ("rumore", 128, 0.10, 0.01)})
    img.update(P.texture())
    scultura.vesti(ob, img)
    ob["lod1_min"] = 0.5
    c = bpy.data.objects.get(ID + "_collisioni")
    print(f"{ID}: {kit.triangles()} triangoli, collisioni {sum(len(p.vertices) - 2 for p in c.data.polygons)}")
    print("CLEAR", ";".join(f"{x - dx:.1f},{y - dy:.1f}" for x, y in ISOLA[::5]))
    kit.save()


if __name__ == "__main__":
    main()
