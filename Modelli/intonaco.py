"""
Muri vecchi intonacati e scrostati, e le cose che gli stanno attorno: per le torri costiere col rivestimento a pezzi (torreinserraglio_torre,
torresantisidoro_torre, torresquillace_torre). Una faccia è una griglia di triangoli tagliata lungo linee morbide: ogni macchia ha il suo materiale e il
bordo non fa scalini. Misure in metri nel piano della faccia: u a destra di chi la guarda, z in alto, d verso chi guarda (come kit.P).
"""
import math
import os

import numpy as np

import kit
import pietrame as pt
import roccia


def texture(nome, sotto, quanto, seme, n=256, chiazze=260, fuga=0.0, corsi=8, per_riga=4, macchie=0.055):
    """intonaco con le scrostature: base = colore del materiale, sotto = colore di quello che resta scoperto (coi corsi dei conci se fuga > 0),
    quanto = parte scrostata (0-1), macchie = forza degli aloni larghi. Si ripete senza giunte."""
    rng = np.random.default_rng(seme)
    a = 0.75 * roccia.nuvole(rng, n, chiazze) + 0.45 * roccia.nuvole(rng, n, chiazze / 9) + 0.16 * roccia.nuvole(rng, n, 5)
    s = np.clip((a - np.quantile(a, 1 - quanto)) * 5 + 0.5, 0, 1) if quanto > 0 else np.zeros((n, n))
    base = np.array(kit.COLORS[nome]) * (1 + macchie * roccia.nuvole(rng, n, 2600) + 0.030 * roccia.nuvole(rng, n, 30) + rng.normal(0, 0.018, (n, n)))[..., None]
    nudo = np.array(sotto) * (1 + 0.085 * roccia.nuvole(rng, n, 24) + 0.05 * roccia.nuvole(rng, n, 4) + rng.normal(0, 0.03, (n, n)))[..., None]
    if fuga:
        y, x = np.mgrid[0:n, 0:n]
        corso = y * corsi // n
        nudo = nudo * np.where(((y * corsi % n) < corsi * 1.6) | ((((x + (corso % 2) * (n // (2 * per_riga)) + corso * 29) * per_riga) % n) < per_riga * 1.6), 1 - fuga, 1.0)[..., None]
    t = base * (1 - s[..., None]) + nudo * s[..., None]
    ombra = np.clip(s - np.roll(s, -2, 0), 0, 1) + 0.5 * np.clip(s - np.roll(s, 2, 1), 0, 1)      # il bordo dell'intonaco fa ombra sul buco
    luce = np.clip(np.roll(s, -2, 0) - s, 0, 1)
    return roccia.immagine(nome, t * (1 - 0.42 * np.clip(ombra, 0, 1) + 0.10 * luce)[..., None], os.path.join(kit.HERE, "textures"))


def eroso(nome, seme, n=256, buche=0.16, forza=0.42, corsi=10, fuga=0.10, macchie=0.022, chiaro=0.12, tono=0.0):
    """muro di pietra tenera mangiata dal vento: buchi fitti e scuri con l'orlo chiaro, i corsi dei conci che si indovinano appena.
    tono = quanto un concio è più chiaro o più scuro del vicino."""
    rng = np.random.default_rng(seme)
    a = 0.9 * roccia.nuvole(rng, n, 7) + 0.30 * roccia.nuvole(rng, n, 40) + 0.45 * roccia.nuvole(rng, n, 2.0)
    s = np.clip((np.quantile(a, buche) - a) * 2.2 + 0.35, 0, 1)
    orlo = np.clip(np.roll(s, 2, 0) - s, 0, 1)                      # il bordo di sotto del buco prende luce
    y, x = np.mgrid[0:n, 0:n]
    corso = y * corsi // n
    storto = (1.2 * roccia.nuvole(rng, n, 120)).astype(int)
    riga = (((y + storto) * corsi % n) < corsi * 1.6) | ((((x + (corso % 2) * (n // 12) + corso * 31) * 6) % n < 9))
    riga = riga & (roccia.nuvole(rng, n, 90) > -0.3)
    tinte = 1.0
    if tono:
        chi = np.random.default_rng(seme + 5000).uniform(-tono, tono, (corsi, 6))
        tinte = 1 + chi[((y + storto) * corsi // n) % corsi, ((x + (corso % 2) * (n // 12) + corso * 31) * 6 // n) % 6]
    t = np.array(kit.COLORS[nome]) * (1 + macchie * roccia.nuvole(rng, n, 2400) + 0.05 * roccia.nuvole(rng, n, 26) + rng.normal(0, 0.025, (n, n)))[..., None]
    return roccia.immagine(nome, t * ((1 - forza * s + chiaro * orlo - fuga * riga) * tinte)[..., None], os.path.join(kit.HERE, "textures"))


def rumore(seme, lu, lz=None, n=5):
    """macchie morbide sul muro: rende f(u, z), circa fra -1 e 1; lu, lz = grandezza delle macchie in metri."""
    rng, lz = np.random.default_rng(seme), lz or lu
    onde = [(rng.uniform(0.6, 2.0) * 2 * math.pi / (2.4 * lu), rng.uniform(0.6, 2.0) * 2 * math.pi / (2.4 * lz), rng.uniform(0, 6.28), rng.choice((-1, 1))) for _ in range(n)]
    return lambda u, z: sum(np.sin(a * u * s + b * z + f) for a, b, f, s in onde) / (0.62 * n)


def colonne(sx, dx, z0, z1, vani, passo):
    """ascisse della griglia riga per riga: dritte in mezzo, a ventaglio verso i lati inclinati."""
    zz = sorted({round(z0 + (z1 - z0) * i / max(1, round((z1 - z0) / passo)), 4) for i in range(max(1, round((z1 - z0) / passo)) + 1)} | {q for v in vani for q in v[2:4] if z0 < q < z1})
    zz = [z for i, z in enumerate(zz) if i == 0 or z - zz[i - 1] > 0.02 or any(z in v[2:4] for v in vani)]
    a, b = max(sx(z) for z in zz), min(dx(z) for z in zz)
    tagli = {q for v in vani for q in v[:2]}
    k = max(1, round((b - a) / passo))
    dritte = sorted({a + (b - a) * i / k for i in range(k + 1)} | tagli)
    dritte = [x for x in dritte if x in tagli or all(abs(x - t) > passo * 0.3 for t in tagli)]
    ns, nd = (int(math.ceil(w / passo - 0.3)) for w in (a - min(sx(z) for z in zz), max(dx(z) for z in zz) - b))
    righe = []
    for z in zz:
        l, r = sx(z), dx(z)
        righe.append([l + (dritte[0] - l) * i / ns for i in range(ns)] + dritte + [dritte[-1] + (r - dritte[-1]) * (i + 1) / nd for i in range(nd)])
    return np.array(zz), np.array(righe)


def pelle(telaio, sx, dx, z0, z1, esce, scelta, campi=(), vani=(), passo=0.55, onda=0.014, seme=1, lontano=None):
    """la pelle di una faccia. sx, dx = u dei due spigoli alla quota z; esce(z) = sporgenza dal piano del telaio; vani = [(u0, u1, z0, z1)].
    campi = funzioni s(u, z): il muro si taglia dove s = 0; scelta(u, z) rende i materiali (vettori) e deve cambiare solo lì.
    lontano = passo della versione da lontano, più rada: i suoi materiali vanno poi in ob["lod1_via"]."""
    if lontano:
        _pelle(telaio, sx, dx, z0, z1, esce, scelta, campi, vani, lontano, onda, seme, pt.lontano)
    _pelle(telaio, sx, dx, z0, z1, esce, scelta, campi, vani, passo, onda, seme, pt.posa)


def _pelle(telaio, sx, dx, z0, z1, esce, scelta, campi, vani, passo, onda, seme, metti):
    zz, U = colonne(sx, dx, z0, z1, vani, passo)
    nr, nc = U.shape
    v = np.stack([U.ravel(), np.repeat(zz, nc), np.zeros(nr * nc)], 1)
    t = []
    for r in range(nr - 1):
        for c in range(nc - 1):
            um, zm = (U[r, c] + U[r, c + 1] + U[r + 1, c] + U[r + 1, c + 1]) / 4, (zz[r] + zz[r + 1]) / 2
            if any(q[0] < um < q[1] and q[2] < zm < q[3] for q in vani):
                continue
            a, b, e, f = r * nc + c, r * nc + c + 1, (r + 1) * nc + c + 1, (r + 1) * nc + c
            t += [[a, b, e], [a, e, f]] if (r + c) % 2 else [[a, b, f], [b, e, f]]
    t = np.array(t)
    for s in campi:
        v, t = roccia.taglia_su(v, t, s(v[:, 0], v[:, 1]), np.ones(len(t), bool))
    v = np.asarray(v, float)
    c = v[t].mean(1)
    mat = scelta(c[:, 0], c[:, 1])
    u, z = v[:, 0], v[:, 1]
    orlo = np.minimum(np.minimum(u - np.interp(z, zz, U[:, 0]), np.interp(z, zz, U[:, -1]) - u), np.minimum(z - z0, z1 - z))
    for q in vani:
        orlo = np.minimum(orlo, np.maximum(np.maximum(q[0] - u, u - q[1]), np.maximum(q[2] - z, z - q[3])))
    d = np.array([esce(q) for q in z]) + onda * rumore(seme + 900, 0.9)(u, z) * np.clip(orlo / 0.4, 0, 1)
    prima, kit.frame[:] = kit.frame[:], telaio
    p = np.array([kit.P(*q) for q in np.stack([u, z, d], 1).tolist()])
    kit.frame[:] = prima
    metti(p, t, mat)


def quadro(mat, a, b, c, e):
    """un quadrilatero (u, z, d) a una faccia sola: si vede dal lato da cui i punti girano in senso antiorario."""
    kit.add(mat, [kit.P(*q) for q in (a, b, c, e)], [[0, 1, 2, 3]])


def vano(telaio, u0, u1, z0, z1, esce, fondo, spalla, buio):
    """le spalle e il fondo di un vano aperto nella pelle; fondo = quota d del fondo."""
    prima, kit.frame[:] = kit.frame[:], telaio
    a, b, f = esce(z0), esce(z1), fondo
    quadro(spalla, (u0, z0, a), (u0, z0, f), (u0, z1, f), (u0, z1, b))
    quadro(spalla, (u1, z0, f), (u1, z0, a), (u1, z1, b), (u1, z1, f))
    quadro(spalla, (u0, z0, a), (u1, z0, a), (u1, z0, f), (u0, z0, f))
    quadro(spalla, (u0, z1, f), (u1, z1, f), (u1, z1, b), (u0, z1, b))
    if buio:
        quadro(buio, (u0, z0, f), (u1, z0, f), (u1, z1, f), (u0, z1, f))
    kit.frame[:] = prima


def tamerice(caso, legno, scuro, chiaro, x, y, z, r, h, tronchi=4, ciuffi=170):
    """tamerice di mare: più tronchi storti dal piede e una chioma piumosa e bassa. x, y, z nel mondo di Blender."""
    capi = []
    for i in range(tronchi):
        g = 2 * math.pi * (i + caso.uniform(-0.3, 0.3)) / tronchi
        p, dir_, alto = (x + 0.15 * math.cos(g), y + 0.15 * math.sin(g), z - 0.2), r * caso.uniform(0.30, 0.55), h * caso.uniform(0.55, 0.72)
        for k in range(3):
            f = (k + 1) / 3
            q = (x + dir_ * f ** 1.2 * math.cos(g) + caso.uniform(-0.12, 0.12), y + dir_ * f ** 1.2 * math.sin(g) + caso.uniform(-0.12, 0.12), z + alto * f)
            tubo(legno, p, q, 0.13 * (1 - 0.27 * k), 0.13 * (1 - 0.27 * (k + 1)))
            p = q
        capi.append(p)
    n = 9
    for cx, cy, cz in capi + [(x, y, z + h * 0.70)]:             # masse scure dentro la chioma
        rr, giri = r * caso.uniform(0.36, 0.48), []
        for f, g in ((0.45, -0.52), (0.95, -0.25), (1.0, 0.15), (0.62, 0.48)):
            giri += [(cx + rr * f * caso.uniform(0.8, 1.15) * math.cos(2 * math.pi * i / n), cy + rr * f * caso.uniform(0.8, 1.15) * math.sin(2 * math.pi * i / n), cz + rr * g * 1.25) for i in range(n)]
        kit.add(scuro, giri + [(cx, cy, cz + rr * 0.8), (cx, cy, cz - rr * 0.8)], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)]
                + [[3 * n + i, 3 * n + (i + 1) % n, 4 * n] for i in range(n)] + [[(i + 1) % n, i, 4 * n + 1] for i in range(n)])
    for _ in range(ciuffi):                                       # piume: ventagli di aghi che ricadono
        g, e = caso.uniform(0, 6.283), caso.uniform(-0.25, 1.0)
        c = math.sqrt(max(0.0, 1 - max(e, 0.0) ** 2))
        k = caso.uniform(0.62, 0.95)
        px, py, pz = x + r * k * c * math.cos(g), y + r * k * c * math.sin(g), z + h * (0.58 + 0.36 * e * k)
        l, w = r * caso.uniform(0.15, 0.27), caso.uniform(0.05, 0.095)
        gg, su = g + caso.uniform(-0.7, 0.7), caso.uniform(-0.35, 0.75) + 0.5 * max(e, 0)
        a = (math.cos(gg) * math.cos(su), math.sin(gg) * math.cos(su), math.sin(su))
        b = (-math.sin(gg), math.cos(gg), caso.uniform(-0.5, 0.5))
        q = lambda s, t, giu: (px + a[0] * l * s + b[0] * w * t, py + a[1] * l * s + b[1] * w * t, pz + a[2] * l * s + b[2] * w * t - giu)
        v = [q(-0.35, 0, 0), q(0.15, 1, 0.02), q(0.15, -1, 0.02), q(1.0, 0.2, 0.16), q(0.1, 0, -0.05)]
        kit.add(chiaro if caso.random() < 0.72 else scuro, v, [[0, 2, 4], [0, 4, 1], [4, 2, 3], [4, 3, 1], [0, 1, 3, 2]])


def tubo(mat, a, b, r0, r1, seg=6):
    """tronco fra due punti del mondo."""
    A, B = np.array(a, float), np.array(b, float)
    w = (B - A) / np.linalg.norm(B - A)
    u = np.cross(w, (0, 0, 1.0) if abs(w[2]) < 0.9 else (1.0, 0, 0))
    u /= np.linalg.norm(u)
    s = np.cross(w, u)
    v = [tuple(c + r * (u * math.cos(2 * math.pi * i / seg) + s * math.sin(2 * math.pi * i / seg))) for c, r in ((A, r0), (B, r1)) for i in range(seg)]
    kit.add(mat, v, [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)] + [list(range(seg))[::-1], list(range(seg, 2 * seg))])
