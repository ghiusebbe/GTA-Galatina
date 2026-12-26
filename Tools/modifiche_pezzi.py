"""Le forme dei pezzi dell'officina oltre a quelle di base: motori che sbucano dal cofano, alettoni, scarichi, fari, passaruota, fiamme.

Le usa Tools/modifiche_veicoli.py (si lancia quello). Ogni funzione prende l'auto misurata coi raggi (Auto) e dà i triangoli del
pezzo, o None se su quell'auto non ci sta; gli adesivi che passano sugli sportelli danno un dizionario {"": ..., "Porta0": ...}.
FORME, in fondo, è l'elenco: i nomi sono quelli delle "forme" di Resources/Salento/modifiche.json.
Misure in metri nel sistema delle ruote: x a destra, y avanti, z su.
"""
import math

from modifiche_veicoli import (BIANCO, FISSO, GRIGIO, LUCE, NERO, ROSSO, VERNICE, VETRO, Pezzo, cofano, coperto, mediana, piano_portapacchi, ponte,
                               spazio, tetto, una_presa)

# Il metallo lucido usa la categoria del vetro: nel gioco è quella che riflette di più
CROMO, ACCIAIO, GOMMA = (0.80, 0.82, 0.85), (0.58, 0.60, 0.63), (0.05, 0.05, 0.055)
ROSSO_TESTE, ORO, GIALLO = (0.62, 0.05, 0.04), (0.78, 0.55, 0.14), (0.92, 0.66, 0.06)


# ------------------------------------------------------------------------------------------------ attrezzi

def V(*p):
    from mathutils import Vector
    return Vector(p[0] if len(p) == 1 else p)


def giro_x(gradi):
    from mathutils import Matrix
    return Matrix.Rotation(math.radians(gradi), 3, "X")


def lucido(col):
    return col, VETRO


def tornito(p, c, asse, prof, colori, lati=14):
    """Solido di rotazione attorno ad asse, da c. prof: (distanza lungo l'asse, raggio); colori: (colore, categoria) di ogni tratto."""
    c, d = V(c), V(asse).normalized()
    u = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
    w = d.cross(u)
    an = [[c + d * q + (u * math.cos(2 * math.pi * k / lati) + w * math.sin(2 * math.pi * k / lati)) * max(r, 0.0008) for k in range(lati)] for q, r in prof]
    if isinstance(colori, tuple):
        colori = [colori] * (len(prof) - 1)
    p.tubo(an, lambda i, k: colori[i])


def morbida(punti, passi=5):
    """Catmull-Rom per i punti: una curva morbida che ci passa sopra."""
    q = [V(x) for x in punti]
    q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(passi):
            t = k / passi
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [q[-2]]


def condotto(p, punti, r, col, cat=VETRO, lati=8, passi=5, r2=None, bocca=False):
    """Tubo lungo una curva. bocca: il capo finale è aperto, con l'interno nero (scarichi)."""
    pp = morbida(punti, passi) if passi > 1 else [V(x) for x in punti]
    n = len(pp)
    an, u = [], None
    for i in range(n):
        d = (pp[min(i + 1, n - 1)] - pp[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
        u = (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        q = r + ((r2 if r2 is not None else r) - r) * i / (n - 1)
        an.append([pp[i] + (u * math.cos(2 * math.pi * k / lati) + w * math.sin(2 * math.pi * k / lati)) * q for k in range(lati)])
    if not bocca:
        p.tubo(an, col, cat)
        return
    c = pp[-1]
    an += [[c + (x - c) * 0.80 for x in an[-1]], [c + (x - c) * 0.78 - d * min(0.05, q * 1.5) for x in an[-1]]]
    m = len(an)
    p.tubo(an, lambda i, k: (col, cat) if i < m - 2 else (GOMMA, FISSO))


def foglio(p, griglia, spesso, fuori, dentro=None):
    """Lamiera: griglia di punti [riga][colonna] e il suo doppio spostato di "spesso" (vettore). fuori/dentro = (colore, categoria)."""
    R, C = len(griglia), len(griglia[0])
    s = V(spesso)
    pts = [V(q) for r in griglia for q in r]
    pts += [q - s for q in pts]
    n, f, chi = R * C, [], []
    for i in range(R - 1):
        for j in range(C - 1):
            a, b, c, d = i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j
            f += [(a, b, c, d), (n + a, n + d, n + c, n + b)]
            chi += [fuori, dentro or fuori]
    giro = [(0, j) for j in range(C)] + [(i, C - 1) for i in range(1, R)] + [(R - 1, j) for j in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for q, k in zip(giro, giro[1:] + giro[:1]):
        a, b = q[0] * C + q[1], k[0] * C + k[1]
        f.append((a, b, n + b, n + a))
        chi.append(fuori)
    p.solido(pts, f, lambda i: chi[i])


def fronte(a, x, z, verso=1):
    """y della carrozzeria vista da davanti (verso 1) o da dietro (-1), o None."""
    h = a.raggio((x, (a.hi.y + 1) if verso > 0 else (a.lo.y - 1), z), (0, -verso, 0))
    return h[0].y if h else None


def sotto_paraurti(a, verso):
    """Altezza del bordo basso del paraurti davanti (1) o dietro (-1)."""
    capo = a.hi.y if verso > 0 else a.lo.y
    zz = []
    for x in (-0.25, -0.08, 0.08, 0.25):
        z = a.terra + 0.08
        while z < a.terra + 0.65:
            y = fronte(a, x, z, verso)
            if y is not None and abs(capo - y) < 0.24:
                zz.append(z)
                break
            z += 0.01
    return mediana(zz) if len(zz) > 1 else None


def contorno(a, z0, z1, w, verso, n=17):
    """Il filo del paraurti visto da sopra fra le quote z0 e z1: punti (x, y) da sinistra a destra, con la normale in fuori."""
    pp, prima = [], None
    for x in spazio(-w, w, n):
        yy = [y for y in (fronte(a, x, z, verso) for z in spazio(z0, z1, 4)) if y is not None]
        pp.append([x, max(yy, key=lambda y: y * verso) if yy else None])
    centro = pp[n // 2][1]
    if centro is None:
        return None
    for giro in (range(n // 2 + 1, n), range(n // 2 - 1, -1, -1)):     # dal centro ai lati: il filo arretra piano, senza saltare nel passaruota
        prima = centro
        for i in giro:
            y = pp[i][1]
            pp[i][1] = prima - verso * 0.07 if y is None or (prima - y) * verso > 0.16 else y
            prima = pp[i][1]
    out = []
    for i, (x, y) in enumerate(pp):
        q, r = pp[max(i - 1, 0)], pp[min(i + 1, n - 1)]
        t = V(r[0] - q[0], r[1] - q[1], 0).normalized()
        out.append((x, y, V(-t.y, t.x, 0) * verso))
    return out


def fianco(a):
    """La lamiera verniciata del fianco sotto i vetri, dove stanno gli adesivi: (bordo basso, bordo alto)."""
    porta = a.parti.get("Porta0")
    y = (min(p.y for p in porta) + max(p.y for p in porta)) / 2 + 0.05 if porta else (a.y_ant + a.y_post) / 2 + 0.25
    z, vetro, tinte = a.terra + 0.22, a.terra + 0.85, []
    while z < a.hi.z:
        h = a.raggio((a.hi.x + 1, y, z), (-1, 0, 0))
        if h and h[2].startswith("vetro"):
            vetro = z
            break
        if h and h[2].startswith(a.tinta or "-"):
            tinte.append(z)
        z += 0.01
    su = [z for z in tinte if z < vetro]
    basso = su[-1] if su else a.terra + 0.4
    for z in reversed(su):                                                # giù finché è vernice: un fregio sottile non conta, una fascia sì
        if basso - z > 0.075:
            break
        basso = z
    return basso, vetro


def faro(p, c, r, verso=(0, 1, 0), corpo=(CROMO, VETRO), lungo=0.09):
    """Faro tondo: calotta, ghiera e vetro acceso. c è il centro del vetro."""
    d = V(verso).normalized()
    tornito(p, V(c) - d * lungo, d, [(0, r * 0.35), (lungo * 0.35, r * 0.82), (lungo * 0.75, r), (lungo, r * 1.02), (lungo + 0.004, r * 0.90), (lungo + 0.010, r * 0.5), (lungo + 0.012, 0)],
            [corpo, corpo, corpo, lucido(CROMO), ((0.98, 0.95, 0.80), LUCE), ((0.98, 0.95, 0.80), LUCE)], 16)


# ------------------------------------------------------------------------------------------------ alettoni

def profilo(corda, spesso, alza=0.02):
    """Sezione d'ala rovescia (y, z): naso davanti, bordo dietro più alto."""
    c, s = corda / 2, spesso
    return [(c, -s * 0.3), (c * 0.86, s * 0.55), (c * 0.2, s * 0.9), (-c * 0.5, s * 0.9 + alza * 0.35), (-c, s * 0.5 + alza), (-c, alza), (-c * 0.4, -s * 0.2), (c * 0.4, -s * 0.9), (c * 0.88, -s * 0.8)]


def ala(p, y, z, w, corda, spesso, col, cat, alza=0.02, gradi=0, cade=0.0, n=9):
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
    sez = [(fy * c + fz * s, fz * c - fy * s) for fy, fz in profilo(corda, spesso, alza)]
    p.tubo([[(x, y + fy, z + fz - cade * abs(x / w) ** 3) for fy, fz in sez] for x in spazio(-w, w, n)], col, cat)


def piastra(p, x, prof, spesso, col, cat=FISSO):
    p.tubo([[(x + d, fy, fz) for fy, fz in prof] for d in (-spesso / 2, spesso / 2)], col, cat)


def coda(a):
    """Coda d'anatra: il bordo del bagagliaio si rialza."""
    q = ponte(a)
    if not q:
        return None
    y0, zc, w = q
    w = a.mezza * 0.86
    anelli = []
    for x in spazio(-w, w, 21):
        y = a.lo.y - 0.02
        while y < y0 + 0.25:                                  # dove comincia il bagagliaio, a questa x
            z = a.alto(x, y)
            if z is not None and z > zc - 0.05:
                break
            y += 0.01
        k = 1 - 0.72 * (abs(x) / w) ** 6
        sez = [(0.20, None, -0.003), (0.13, None, 0.010), (0.06, None, 0.042), (0.0, 0.0, 0.086), (-0.022, 0.0, 0.094), (-0.026, 0.0, 0.086), (-0.006, 0.0, 0.030), (0.012, 0.0, -0.016)]
        zb = a.alto(x, y + 0.02, zc)
        anelli.append([(x, y + fy, (a.alto(x, y + fy, zb) if fz is None else zb) + h * k) for fy, fz, h in sez])
    p = Pezzo()
    p.tubo(anelli, BIANCO, VERNICE)
    return p.finito(50)


def attacco(a):
    """Dove si piantano le ali alte: (y, z, mezza larghezza, sul tetto?). Sul bagagliaio per chi ce l'ha, in fondo al tetto per gli altri."""
    q = ponte(a)
    if q:
        return q[0] + 0.02, q[1], min(a.mezza * 0.95, 0.80), False
    lun = a.lunotto()
    if not lun:
        return None
    y = lun[1] + 0.10
    z = a.alto(0.06, y)
    if z is None or z - a.terra < 0.8:
        return None
    w = 0.3
    while w < a.mezza and (a.alto(w, y, -9) > z - 0.09):
        w += 0.02
    return y, z, min(w, 0.62), True


def alto(a):
    """Ala alta e larga su due montanti sottili che la reggono da sopra (collo di cigno)."""
    q = attacco(a)
    if not q:
        return None
    y, z, w, sul_tetto = q
    p = Pezzo()
    su, dietro = (0.24, 0.20) if sul_tetto else (0.40, 0.10)
    ya, za = y - dietro, z + su
    ala(p, ya, za, w, 0.27, 0.014, NERO, FISSO, 0.05, cade=0.0)
    ala(p, ya - 0.155, za + 0.062, w, 0.075, 0.007, BIANCO, VERNICE, 0.028)
    for s in (1, -1):
        piastra(p, s * (w + 0.006), [(ya + 0.17, za - 0.07), (ya + 0.17, za + 0.03), (ya + 0.05, za + 0.075), (ya - 0.21, za + 0.125), (ya - 0.21, za - 0.02), (ya - 0.12, za - 0.10)], 0.012, BIANCO, VERNICE)
        xs = s * w * 0.50
        zb = a.alto(xs, y + 0.05, z) - 0.02
        piastra(p, xs, [(y + 0.14, zb), (y + 0.10, zb + 0.10), (ya + 0.135, za + 0.055), (ya + 0.05, za + 0.080), (ya - 0.02, za + 0.045), (ya - 0.02, za + 0.012), (ya + 0.05, za + 0.012),
                        (ya + 0.085, za - 0.01), (y + 0.02, zb + 0.09), (y - 0.02, zb)][::-1], 0.012, ACCIAIO, VETRO)
    return p.finito(35)


def biplano(a):
    """Due piani uno sopra l'altro fra due paratie: sulla coda, o alto dietro al tetto come le berline da rally."""
    q = attacco(a)
    if not q:
        return None
    y, z, w, sul_tetto = q
    p = Pezzo()
    w = w if sul_tetto else w * 0.96
    z1, z2 = (z + 0.075, z + 0.225) if sul_tetto else (z + 0.15, z + 0.32)
    y1, y2 = (y - 0.17, y - 0.24) if sul_tetto else (y + 0.01, y - 0.05)
    ala(p, y1, z1, w, 0.25, 0.014, BIANCO, VERNICE, 0.03, cade=0.0)
    ala(p, y2, z2, w, 0.19, 0.012, BIANCO, VERNICE, 0.045)
    for s in (1, -1):
        piastra(p, s * (w + 0.006), [(y1 + 0.16, z1 - 0.05), (y1 + 0.16, z1 + 0.03), (y2 + 0.13, z2 + 0.03), (y2 - 0.12, z2 + 0.085), (y2 - 0.13, z2 - 0.04), (y1 - 0.15, z1 - 0.04)], 0.012, NERO)
        xs = s * w * 0.55
        zb = a.alto(xs, y + 0.03, z) - 0.02
        piastra(p, xs, [(y + 0.12, zb), (y1 + 0.09, z1 + 0.004), (y1 - 0.07, z1 + 0.012), (y - 0.05, zb)][::-1], 0.016, NERO)
        piastra(p, xs, [(y1 + 0.05, z1 + 0.008), (y2 + 0.05, z2 + 0.002), (y2 - 0.04, z2 + 0.006), (y1 - 0.05, z1 + 0.016)][::-1], 0.010, NERO)
    if sul_tetto:
        p.scatola((0, y1 - 0.127, z1 + 0.036), (0.30, 0.014, 0.013), (0.55, 0.03, 0.03), ROSSO)
    return p.finito(35)


def visiera(a):
    """Becco sottile sopra il lunotto. Solo per chi ha il bagagliaio: sulle altre c'è già lo spoiler del tetto."""
    lun = a.lunotto()
    if not ponte(a) or not lun or lun[1] - lun[0] < 0.15:
        return None
    y = lun[1] + 0.02
    zr = a.alto(0.06, y + 0.03)
    if zr is None:
        return None
    w = 0.0
    while w < a.mezza and a.alto(w + 0.02, y + 0.05, -9) > zr - 0.09:
        w += 0.02
    if w < 0.3:
        return None
    anelli = []
    for x in spazio(-w, w, 13):
        z = a.alto(x, y + 0.05, zr)
        l = 0.125 * (1 - 0.35 * (abs(x) / w) ** 4)
        anelli.append([(x, y + 0.06, z - 0.004), (x, y + 0.04, z + 0.009), (x, y - l * 0.5, z + 0.012), (x, y - l, z + 0.010), (x, y - l - 0.003, z + 0.002), (x, y - l * 0.4, z - 0.012), (x, y, z - 0.026)])
    p = Pezzo()
    p.tubo(anelli, BIANCO, VERNICE)
    return p.finito()


def veneziana(a):
    """Lamelle nere sul lunotto inclinato."""
    lun = a.lunotto()
    if not lun or lun[1] - lun[0] < 0.26:
        return None
    y0, y1 = lun[0] + 0.03, lun[1] - 0.03

    def mezzo(y):
        w = 0.0
        while w < a.mezza:
            h = a.sopra(w + 0.02, y)
            if not h or not h[2].startswith("vetro"):
                break
            w += 0.02
        return w
    n = max(5, min(8, round((y1 - y0) / 0.075)))
    passo = (y1 - y0) / n
    p, righe = Pezzo(), []
    for i in range(n):
        y = y0 + passo * (i + 0.5)
        w, z = mezzo(y), a.alto(0.04, y)
        if w > 0.25 and z is not None:
            righe.append((y, z, w))
    if len(righe) < 4:
        return None
    for y, z, w in righe:
        zz = {x: a.alto(x, y, z) for x in spazio(-w * 0.97, w * 0.97, 9)}
        p.tubo([[(x, y + passo * 0.42, q + passo * 0.42 * 0.35 + 0.030), (x, y - passo * 0.62, q + 0.034), (x, y - passo * 0.62, q + 0.027), (x, y + passo * 0.42, q + passo * 0.42 * 0.35 + 0.023)] for x, q in zz.items()], NERO)
    for k in (-0.92, 0, 0.92):                                            # i tre longheroni che le tengono
        p.tubo([[(w * k + d, y, a.alto(w * k, y, z) + h) for d, h in ((-0.010, 0.004), (0.010, 0.004), (0.010, 0.028), (-0.010, 0.028))] for y, z, w in righe], NERO)
    return p.finito()


# ------------------------------------------------------------------------------------------------ motori

def posto_motore(a, dietro=False):
    """Dove sta il motore: (centro sul cofano, inclinazione in gradi, scala). dietro: sul cofano posteriore delle auto col motore centrale."""
    if dietro:
        lun = a.lunotto()
        if not lun:
            return None

        def su(y):
            z = a.hi.z + 1
            for _ in range(4):                                             # l'alettone di serie non conta: ci si passa attraverso
                h = a.raggio((0.04, y, z), (0, 0, -1))
                if not h or not h[3].startswith("Mod_"):
                    return h
                z = h[0].z - 0.002
            return None
        yy = [(y, h[0].z) for y in spazio(a.lo.y + 0.06, lun[0] - 0.02, 40) for h in [su(y)] if h and h[1].z > 0.7]
        if len(yy) < 8:
            return None
        y0, y1 = yy[0][0], yy[-1][0]
        y1 -= 0.03
        zz = dict(yy)
        vicino = lambda y: zz[min(zz, key=lambda q: abs(q - y))]
    else:
        q = cofano(a)
        if not q:
            return None
        y0, y1 = q
        vicino = lambda y: a.alto(0.04, y, a.alto(0.2, y, 0))
    lungo = y1 - y0
    k = min(1.0, lungo / 0.66, a.mezza / 0.72)
    if k < 0.62:
        return None
    y = y0 + lungo * (0.58 if dietro else 0.5)
    l = min(0.24, lungo * 0.36)
    za, zb = vicino(y - l), vicino(y + l)
    return V(0, y, max(vicino(y), (za + zb) / 2)), math.degrees(math.atan2(zb - za, 2 * l)), k


def monta(a, p, posto, x, y):
    """Porta il motore, disegnato attorno all'origine, sul cofano, e apre il foro nero (2x per 2y) che segue la lamiera."""
    from mathutils import Matrix
    c, g, k = posto
    m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(g), 4, "X") @ Matrix.Scale(k, 4)
    p.sposta(m)
    xx, yy = [q * k for q in spazio(-x, x, 9)], [c.y + q * k * math.cos(math.radians(g)) for q in spazio(-y, y, 9)]
    piano = lambda v: c.z + (v - c.y) * math.tan(math.radians(g))
    zz = {}
    for u in xx:
        for v in yy:
            h = a.alto(u, v)
            zz[u, v] = h if h is not None and abs(h - piano(v)) < 0.07 else piano(v)
    stretto = lambda i, u: u * (0.90 if i in (0, 8) else 1.0)              # angoli smussati
    foglio(p, [[(stretto(i, u), v, zz[u, v] + 0.008) for u in xx] for i, v in enumerate(yy)], (0, 0, 0.03), (GOMMA, FISSO))
    return p.finito(38)


def soffiante(p, z=0.0):
    """Compressore volumetrico a costole, cinghia davanti e becco con tre farfalle."""
    p.tubo([[(sx * x, sy * y, z + h) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for h, x, y in ((0.0, 0.17, 0.23), (0.05, 0.125, 0.205), (0.075, 0.125, 0.205))], *lucido(ACCIAIO))
    # cassa: un guscio con le costole per il lungo
    sez = []
    for i in range(23):
        t = math.pi * (-0.12 + 1.24 * i / 22)
        r = 1.0 if i % 2 else 0.93
        sez.append((math.cos(t) * 0.135 * r, z + 0.145 + math.sin(t) * 0.085 * r))
    p.tubo([[(x, y, h) for x, h in sez] for y in (-0.20, 0.20)], *lucido(CROMO))
    for y, d in ((0.20, 0.022), (-0.20, -0.022)):
        p.tubo([[(x * 1.05, y + q, z + 0.145 + (h - z - 0.145) * 1.06) for x, h in sez[1::2]] for q in (0, d)], *lucido(ACCIAIO))
    # puleggia e cinghia che scende nel cofano
    tornito(p, (0, 0.222, z + 0.145), (0, 1, 0), [(0, 0.030), (0.012, 0.062), (0.070, 0.062), (0.074, 0.050), (0.070, 0.020), (0.080, 0.018), (0.082, 0)], [lucido(ACCIAIO)] * 6, 18)
    sopra = [(0.066 * math.cos(math.radians(g)), z + 0.145 + 0.066 * math.sin(math.radians(g))) for g in range(-10, 191, 20)]
    giro = [(0.050, z - 0.03)] + sopra + [(-0.050, z - 0.03)]
    p.tubo([[(x * f, y, h if f == 1 or h < z else z + 0.145 + (h - z - 0.145) * f) for f, y in ((1.0, 0.236), (1.0, 0.288), (0.90, 0.288), (0.90, 0.236))] for x, h in giro], GOMMA)
    # il becco: più alto davanti, con la bocca aperta
    b = z + 0.228
    p.tubo([[(-0.115, y, b), (0.115, y, b), (0.150 * k, y, b + h * 0.55), (0.130 * k, y, b + h), (-0.130 * k, y, b + h), (-0.150 * k, y, b + h * 0.55)] for y, h, k in ((-0.17, 0.035, 0.80), (-0.10, 0.085, 0.95), (0.05, 0.118, 1.0), (0.150, 0.124, 1.0))], *lucido(CROMO))
    p.tubo([[(-0.112, y, b + 0.010), (0.112, y, b + 0.010), (0.138, y, b + 0.066), (0.120, y, b + 0.114), (-0.120, y, b + 0.114), (-0.138, y, b + 0.066)] for y in (0.130, 0.1515)], (0.02, 0.02, 0.022))
    for x in (-0.083, 0, 0.083):
        tornito(p, (x, 0.150, b + 0.062), (0, 1, 0.25), [(0, 0.039), (0.004, 0.039), (0.005, 0.0)], lucido(ROSSO_TESTE), 14)
        p.asta((x, 0.156, b + 0.018), (x, 0.158, b + 0.106), 0.004, *lucido(ORO), lati=5)
    for x in (-0.06, 0.06):
        for y in (-0.12, 0.02):
            tornito(p, (x, y, b - 0.012), (0, 0, 1), [(0, 0.014), (0.02, 0.014)], lucido(ORO), 8)


def compressore(a, dietro=False):
    q = posto_motore(a, dietro)
    if not q:
        return None
    p = Pezzo()
    soffiante(p)
    for s in (1, -1):                                                     # coperchi delle punterie ai lati
        p.scatola((s * 0.185, -0.01, 0.035), (0.075, 0.40, 0.055), *lucido(ROSSO_TESTE), smusso=0.015, gira=giro_y(s * 28))
    if dietro:
        from mathutils import Matrix
        p.sposta(Matrix.Rotation(math.pi, 4, "Z"))
    return monta(a, p, q, 0.23, 0.31)


def giro_y(gradi):
    from mathutils import Matrix
    return Matrix.Rotation(math.radians(gradi), 3, "Y")


def coperchio(p, x, w, l, z, gradi, col, alto=0.075):
    """Coperchio delle punterie con le alette, inclinato verso fuori."""
    g = giro_y(gradi)
    p.scatola((x, 0, z), (w, l, alto), *lucido(col), smusso=0.022, gira=g)
    for i in range(5):
        k = (i - 2) * w * 0.17
        q = V(x, 0, z) + g @ V(k, 0, alto / 2 + 0.003)
        p.scatola(q, (w * 0.06, l * 0.86, 0.010), *lucido(CROMO), gira=g)


def motore_v8(a):
    q = posto_motore(a)
    if not q:
        return None
    p = Pezzo()
    p.scatola((0, 0, 0.05), (0.20, 0.50, 0.10), *lucido(ACCIAIO), smusso=0.02)               # collettore d'aspirazione
    for s in (1, -1):
        coperchio(p, s * 0.165, 0.125, 0.50, 0.095, s * 32, ROSSO_TESTE)
    # filtro dell'aria tondo in mezzo
    tornito(p, (0, 0.04, 0.10), (0, 0, 1), [(0, 0.06), (0.025, 0.06), (0.030, 0.150), (0.042, 0.158), (0.044, 0.140), (0.088, 0.140), (0.090, 0.158), (0.104, 0.150), (0.112, 0.08), (0.113, 0)],
            [lucido(ACCIAIO), lucido(CROMO), lucido(CROMO), lucido(CROMO), ((0.80, 0.33, 0.06), FISSO), lucido(CROMO), lucido(CROMO), lucido(CROMO), lucido(CROMO)], 24)
    tornito(p, (0, 0.04, 0.212), (0, 0, 1), [(0, 0.014), (0.014, 0.014), (0.018, 0.0)], lucido(ORO), 8)
    # spinterogeno e cavi
    tornito(p, (0, -0.21, 0.08), (0, 0, 1), [(0, 0.030), (0.07, 0.030), (0.075, 0.040), (0.105, 0.036), (0.112, 0.0)], [lucido(ACCIAIO)] * 2 + [(GOMMA, FISSO)] * 2, 12)
    for s in (1, -1):
        for i, y in enumerate((-0.16, -0.05, 0.06, 0.17)):
            condotto(p, [(s * 0.012, -0.21 + 0.01 * i, 0.185), (s * (0.05 + 0.02 * i), -0.20 + 0.05 * i, 0.20 - 0.004 * i), (s * 0.170, y, 0.172), (s * 0.235, y + 0.01, 0.105), (s * 0.245, y + 0.01, 0.055)], 0.0055, GIALLO, FISSO, 5, 3)
            # scarichi corti, uno per cilindro, che escono di lato e puntano in su e indietro
            condotto(p, [(s * 0.20, y, 0.045), (s * 0.285, y - 0.005, 0.050), (s * 0.345, y - 0.03, 0.095), (s * 0.375, y - 0.075, 0.185)], 0.021, CROMO, VETRO, 10, 4, 0.024, bocca=True)
    # ventola e cinghia davanti
    tornito(p, (0, 0.27, 0.065), (0, 1, 0), [(0, 0.055), (0.022, 0.055), (0.024, 0.02), (0.034, 0.016), (0.035, 0)], lucido(ACCIAIO), 16)
    return monta(a, p, q, 0.27, 0.32)


def trombetta(p, c, asse, alta=0.15, r=0.024):
    tornito(p, c, asse, [(0, r * 1.05), (alta * 0.55, r), (alta * 0.86, r * 1.28), (alta, r * 1.95), (alta - 0.002, r * 1.80), (alta * 0.86, r * 1.08), (alta * 0.70, r * 0.85)],
            [lucido(CROMO)] * 5 + [(GOMMA, FISSO)], 14)


def trombette(a):
    """Quattro cilindri bialbero coi carburatori doppi e quattro trombette."""
    q = posto_motore(a)
    if not q:
        return None
    p = Pezzo()
    for x in (-0.055, 0.055):                                             # i due alberi a camme
        x -= 0.055
        p.tubo([[(x + math.cos(t) * 0.042, y, 0.075 + math.sin(t) * 0.040) for t in spazio(-0.3, math.pi + 0.3, 9)] + [(x - 0.040, y, 0.0), (x + 0.040, y, 0.0)] for y in (-0.26, 0.26)], *lucido(ROSSO_TESTE))
        for y in (-0.262, 0.262):
            tornito(p, (x, y, 0.078), (0, 1 if y > 0 else -1, 0), [(0, 0.034), (0.010, 0.034), (0.013, 0.0)], lucido(ACCIAIO), 14)
        for y in (-0.20, -0.07, 0.07, 0.20):
            tornito(p, (x, y, 0.110), (0, 0, 1), [(0, 0.008), (0.010, 0.008)], lucido(ORO), 6)
    for i, y in enumerate((-0.195, -0.065, 0.065, 0.195)):                 # cavi delle candele in mezzo
        condotto(p, [(-0.055, y, 0.06), (-0.055, y, 0.128), (-0.056, y - 0.04, 0.138), (-0.055, -0.27, 0.120 + 0.004 * i), (-0.055, -0.30, 0.03)], 0.006, GIALLO, FISSO, 5, 3)
    # cinghia di distribuzione davanti, sotto il suo carter
    p.scatola((-0.055, 0.285, 0.062), (0.20, 0.035, 0.125), GOMMA, smusso=0.012)
    asse = V(0.62, 0, 0.78).normalized()
    for y in (-0.13, 0.13):                                               # due carburatori doppi
        p.scatola((0.085, y, 0.050), (0.09, 0.19, 0.070), *lucido(ACCIAIO), smusso=0.012, gira=giro_y(-38))
        p.scatola((0.105, y, 0.100), (0.060, 0.080, 0.040), *lucido(ORO), smusso=0.010, gira=giro_y(-38))
        for d in (-0.055, 0.055):
            trombetta(p, V(0.095, y + d, 0.072), asse, 0.165, 0.026)
    condotto(p, [(0.03, 0.27, 0.05), (0.07, 0.20, 0.128), (0.075, 0.0, 0.132), (0.07, -0.20, 0.128)], 0.007, (0.70, 0.08, 0.05), FISSO, 6, 4)
    for y in (-0.195, -0.065, 0.065, 0.195):                               # scarichi dall'altro lato
        condotto(p, [(-0.14, y, 0.055), (-0.185, y, 0.060), (-0.215, y - 0.01, 0.035), (-0.225, y - 0.02, -0.02)], 0.020, (0.55, 0.42, 0.30), VETRO, 8, 3)
    return monta(a, p, q, 0.25, 0.31)


def turbina(a):
    """Il turbo coi suoi tubi: chiocciola, filtro rosso a cono, scarico corto."""
    q = posto_motore(a)
    if not q:
        return None
    p = Pezzo()
    p.scatola((0.10, -0.10, 0.045), (0.24, 0.30, 0.075), *lucido(ACCIAIO), smusso=0.02)
    for i in range(6):
        p.scatola((0.10, -0.225 + i * 0.05, 0.088), (0.22, 0.012, 0.014), *lucido(CROMO))
    c = V(-0.05, 0.08, 0.145)

    def chiocciola(cx, R, r0, r1, col, cat, da=0.0, verso=1):
        an = []
        for i in range(25):
            t = da + verso * 2 * math.pi * i / 24
            r = r0 + (r1 - r0) * i / 24
            cen = V(cx, c.y + math.cos(t) * R, c.z + math.sin(t) * R)
            rad = V(0, math.cos(t), math.sin(t))
            an.append([cen + (rad * math.cos(f) + V(1, 0, 0) * math.sin(f)) * r for f in [2 * math.pi * k / 10 for k in range(10)]])
        p.tubo(an, col, cat)
        return V(cx, c.y + math.cos(t) * R, c.z + math.sin(t) * R), V(0, -math.sin(t), math.cos(t)) * verso, r
    # lato freddo, lucido; poi il corpo in mezzo e il lato caldo, brunito
    fine, d, r = chiocciola(c.x - 0.055, 0.078, 0.020, 0.044, *lucido(CROMO), da=math.radians(-90), verso=1)
    chiocciola(c.x + 0.075, 0.070, 0.018, 0.040, (0.42, 0.30, 0.20), VETRO, da=math.radians(120), verso=-1)
    tornito(p, c + V(-0.045, 0, 0), (1, 0, 0), [(0, 0.060), (0.03, 0.045), (0.09, 0.045), (0.13, 0.055)], lucido(ACCIAIO), 16)
    tornito(p, c + V(-0.050, 0, 0), (-1, 0, 0), [(0, 0.060), (0.035, 0.056), (0.075, 0.052), (0.080, 0.052)], lucido(CROMO), 16)
    # filtro a cono, rosso con le pieghe
    b = c + V(-0.128, 0, 0)
    n = 28
    an = [[b + V(-q, 0, 0) + V(0, math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) * (r2 * (1.0 if k % 2 else 0.88)) for k in range(n)] for q, r2 in ((0.018, 0.082), (0.135, 0.060))]
    p.tubo(an, (0.70, 0.05, 0.05), FISSO)
    tornito(p, b, (-1, 0, 0), [(0, 0.055), (0.006, 0.086), (0.022, 0.086), (0.024, 0.07)], (GOMMA, FISSO), 18)
    tornito(p, b + V(-0.130, 0, 0), (-1, 0, 0), [(0, 0.064), (0.014, 0.064), (0.020, 0.045), (0.021, 0)], lucido(CROMO), 18)
    # mandata: tubo cromato con due manicotti blu, che torna nel cofano
    giu = [fine, fine + d * 0.09, V(fine.x + 0.05, fine.y + 0.155, 0.12), V(0.08, 0.235, 0.085), V(0.17, 0.20, 0.02), V(0.19, 0.17, -0.03)]
    condotto(p, giu, 0.036, CROMO, VETRO, 12, 5)
    m = morbida(giu, 5)
    for i, j in ((3, 6), (14, 17)):
        condotto(p, m[i:j + 1], 0.041, (0.06, 0.20, 0.62), FISSO, 12, 1)
    # scarico corto della turbina: su e di lato
    condotto(p, [c + V(0.12, 0, 0), c + V(0.175, 0, 0.01), c + V(0.225, -0.02, 0.055), c + V(0.255, -0.05, 0.135)], 0.034, (0.62, 0.50, 0.42), VETRO, 12, 5, 0.040, bocca=True)
    # valvola di sfiato
    tornito(p, fine + d * 0.045 + V(-0.03, 0, 0.02), (-0.6, 0, 0.8), [(0, 0.018), (0.030, 0.018), (0.032, 0.028), (0.060, 0.028), (0.064, 0)], [lucido(CROMO)] * 2 + [lucido((0.06, 0.20, 0.62))] * 2, 12)
    return monta(a, p, q, 0.25, 0.29)


def dodici(a):
    """Dodici cilindri dietro la cabina: due teste rosse e due file di sei trombette."""
    q = posto_motore(a, True)
    if not q:
        return None
    p = Pezzo()
    p.scatola((0, 0, 0.035), (0.20, 0.54, 0.07), *lucido(ACCIAIO), smusso=0.02)
    for s in (1, -1):
        coperchio(p, s * 0.200, 0.120, 0.52, 0.065, s * 24, ROSSO_TESTE, 0.065)
        condotto(p, [(s * 0.105, y, 0.092) for y in (-0.25, -0.08, 0.08, 0.25)], 0.008, ORO, VETRO, 6, 3)
        for i in range(6):
            y = -0.225 + 0.09 * i
            tornito(p, (s * 0.058, y, 0.06), (s * 0.20, 0, 1), [(0, 0.028), (0.045, 0.028)], lucido(ORO), 10)
            trombetta(p, (s * 0.066, y, 0.100), (s * 0.20, 0, 1), 0.135, 0.0205)
    for s in (1, -1):                                                     # due scarichi grossi che escono dietro
        condotto(p, [(s * 0.23, 0.10, 0.02), (s * 0.275, -0.05, 0.04), (s * 0.26, -0.22, 0.055), (s * 0.20, -0.34, 0.085)], 0.030, CROMO, VETRO, 12, 5, 0.034, bocca=True)
    return monta(a, p, q, 0.30, 0.31)


def cofano_alzato(a):
    """Motore dietro col cofano sollevato sulle astine, come le bicilindriche da corsa."""
    v = a.vetro("Vetro_Lunotto")
    if not v:
        return None
    z1 = v[2] - 0.045
    pp = a.parti.get("ParaurtiPost")
    z0 = max(p.z for p in pp) + 0.03 if pp else a.terra + 0.50
    if z1 - z0 < 0.22:
        z0 = z1 - 0.30
    w = a.mezza * 0.64
    xx, zz = spazio(-w, w, 11), spazio(z1, z0, 9)
    dorso = []
    for z in zz:
        r = []
        for x in xx:
            y = fronte(a, x, z, -1)
            r.append((x, y if y is not None else a.lo.y + 0.1, z))
        m = mediana([q[1] for q in r])
        dorso.append([(x, y if abs(y - m) < 0.12 else m, z) for x, y, z in r])
    p = Pezzo()
    foglio(p, [[(x, y - 0.022, z) for x, y, z in r] for r in dorso], (0, -0.030, 0), ((0.03, 0.03, 0.032), FISSO))          # il vano
    cy, cz = min(q[1] for q in dorso[0]), z1
    g = giro_x(-33)
    alza = lambda q: V(0, cy, cz) + g @ (V(q) - V(0, cy, cz)) + V(0, -0.012, 0.010)
    foglio(p, [[alza((x * 1.02, y - 0.016, z)) for x, y, z in r] for r in dorso], g @ V(0, -0.012, 0), (BIANCO, VERNICE), (NERO, FISSO))
    basso = dorso[-1]
    for i in (1, -2):
        p.asta(V(basso[i]) + V(0, -0.006, 0.05), alza(basso[i]) + V(0, 0.012, 0.02), 0.006, *lucido(CROMO), lati=6)
    # quello che si vede dentro e sotto: convogliatore, testata con le alette, carburatore, marmitta con due uscite
    ym = min(q[1] for r in dorso[4:] for q in r) - 0.015
    zm = z0 + (z1 - z0) * 0.40
    tornito(p, (-w * 0.42, ym + 0.03, zm + 0.02), (0, -1, 0), [(0, 0.115), (0.055, 0.115), (0.065, 0.095), (0.064, 0.055), (0.050, 0.040), (0.080, 0.034), (0.082, 0)], [lucido(ACCIAIO)] * 3 + [(GOMMA, FISSO)] + [lucido(ROSSO_TESTE)] * 2, 20)
    p.scatola((w * 0.30, ym - 0.005, zm + 0.005), (w * 0.72, 0.09, 0.075), *lucido(ROSSO_TESTE), smusso=0.015)
    for i in range(6):
        p.scatola((w * 0.30, ym - 0.004, zm - 0.050 - i * 0.016), (w * 0.66, 0.085, 0.006), *lucido(ACCIAIO))
    trombetta(p, (w * 0.10, ym - 0.02, zm + 0.045), (0, -0.75, 0.65), 0.10, 0.022)
    trombetta(p, (w * 0.42, ym - 0.02, zm + 0.045), (0, -0.75, 0.65), 0.10, 0.022)
    condotto(p, [(-w * 0.42, ym - 0.05, zm + 0.10), (-w * 0.1, ym - 0.06, zm + 0.13), (w * 0.2, ym - 0.05, zm + 0.075)], 0.006, GIALLO, FISSO, 5, 4)
    zp = max(a.terra + 0.17, z0 - 0.20)
    yp = min(y for y in (fronte(a, x, zp + h, -1) for x in (-0.2, 0, 0.2) for h in (0, 0.05)) if y is not None) if any(fronte(a, x, zp + h, -1) is not None for x in (-0.2, 0, 0.2) for h in (0, 0.05)) else a.lo.y
    p.asta((-0.21, yp - 0.03, zp), (0.21, yp - 0.03, zp), 0.058, *lucido(ACCIAIO), lati=14)
    for x in (-0.05, 0.05):
        condotto(p, [(x, yp - 0.05, zp - 0.02), (x, yp - 0.12, zp - 0.03), (x, yp - 0.20, zp - 0.015)], 0.026, CROMO, VETRO, 12, 4, 0.029, bocca=True)
    return p.finito(38)


# ------------------------------------------------------------------------------------------------ prese d'aria

def prese_doppie(a):
    q = cofano(a)
    if not q or q[1] - q[0] < 0.42:
        return None
    l = min(0.50, (q[1] - q[0]) * 0.55)
    y0 = q[0] + (q[1] - q[0] - l) * 0.5
    p = Pezzo()
    for s in (1, -1):
        una_presa(a, p, s * a.mezza * 0.36, a.mezza * 0.135, y0, l, 0.80)
    return p.finito()


def presa_tetto(a):
    t = tetto(a)
    if not t:
        return None
    y0, y1, w = t
    p = Pezzo()
    una_presa(a, p, 0.0, min(0.15, w * 0.36), y1 - 0.30, 0.30, 0.95)
    return p.finito()


# ------------------------------------------------------------------------------------------------ davanti e dietro

def labbro(a):
    """Lama bassa sotto il paraurti, coi due tiranti."""
    zb = sotto_paraurti(a, 1)
    if zb is None or zb - a.terra > 0.40:
        return None
    w = a.mezza * 0.95
    c = contorno(a, zb + 0.015, zb + 0.08, w, 1)
    if not c or max(abs(c[i + 1][1] - 2 * c[i][1] + c[i - 1][1]) for i in range(3, len(c) - 3)) > 0.10:
        return None                                                       # rostri e paraurti in due pezzi: il filo verrebbe a zigzag
    z = max(a.terra + 0.085, min(zb - 0.012, a.terra + 0.20))
    p = Pezzo()
    p.tubo([[V(x, y, z + h) + n * f for f, h in ((0.052, 0.009), (0.060, 0.0), (0.052, -0.009), (-0.14, -0.009), (-0.14, 0.009))] for x, y, n in c], NERO)
    p.tubo([[V(x, y, h) + n * f for f, h in ((0.006, zb + 0.030), (0.018, z + 0.004), (-0.05, z + 0.004), (-0.05, zb + 0.020))] for x, y, n in c], BIANCO, VERNICE)
    for i in (0, -1):
        x, y, n = c[i]
        s = 1 if x > 0 else -1
        piastra(p, x + s * 0.006, [(y + 0.045, z - 0.01), (y + 0.02, z + 0.075), (y - 0.13, z + 0.095), (y - 0.13, z - 0.01)], 0.010, NERO)
    for x0 in (-0.36, 0.36):
        x, y, n = min(c, key=lambda q: abs(q[0] - x0 * a.mezza))
        yf = fronte(a, x, zb + 0.13, 1)
        if yf is not None and yf > y - 0.12:
            p.asta((x, y + 0.045, z + 0.006), (x, yf - 0.004, zb + 0.13), 0.006, *lucido(CROMO), lati=6)
    return p.finito()


def coda_scarichi(p, a, xx, z, r, sporge=0.05, dentro=0.25):
    """Tubi di scarico cromati che escono sotto il paraurti dietro."""
    for x in xx:
        yy = [y for y in (fronte(a, x + d, z + h, -1) for d in (-r, 0, r) for h in (-r, 0, r)) if y is not None]
        y = max(a.lo.y, min(yy)) if yy else a.lo.y + 0.05
        condotto(p, [(x, y + dentro, z), (x, y + 0.05, z), (x, y - sporge, z + 0.004)], r, CROMO, VETRO, 16, 3, r * 1.04, bocca=True)


def estrattore(a):
    zb = sotto_paraurti(a, -1)
    if zb is None:
        return None
    zb = min(zb, a.terra + 0.36)
    w = a.mezza * 0.50
    c = contorno(a, zb + 0.015, zb + 0.08, w, -1, 9)
    if not c:
        return None
    p = Pezzo()
    z1, z0 = zb + 0.045, max(a.terra + 0.13, zb - 0.13)
    y_ = lambda x: min(c, key=lambda q: abs(q[0] - x))[1]
    foglio(p, [[(x, y_(x) - 0.012 + 0.24 * t * t, z1 + (z0 - z1) * t) for x, _, _ in c] for t in (0, 0.25, 0.55, 1.0)], (0, -0.012, 0.004), (NERO, FISSO))
    for i in range(6):
        x = w * (-0.92 + 1.84 * i / 5)
        y = y_(x)
        piastra(p, x, [(y - 0.045, z1 - 0.02), (y - 0.055, z0 + 0.01), (y + 0.10, z0 - 0.035), (y + 0.24, z0 - 0.01), (y + 0.02, z1 - 0.02)], 0.010, NERO)
    z = max(a.terra + 0.16, min(zb - 0.005, a.terra + 0.30))
    coda_scarichi(p, a, [s * (w + d) for s in (1, -1) for d in (0.055, 0.145)], z, 0.040)
    return p.finito()


def marmitta(a):
    zb = sotto_paraurti(a, -1)
    if zb is None:
        return None
    r = 0.064 if a.mezza > 0.6 else 0.052
    z = max(a.terra + 0.075 + r, min(zb - r * 0.45, a.terra + 0.34))
    p = Pezzo()
    x = a.mezza * 0.46
    coda_scarichi(p, a, [x], z, r, 0.085, 0.20)
    y = a.lo.y + 0.18
    tornito(p, (x, y + 0.42, z), (0, -1, 0), [(0, 0.03), (0.03, r * 1.22), (0.34, r * 1.22), (0.37, r * 0.9)], lucido(ACCIAIO), 16)
    return p.finito()


def altezza_fari(a):
    zz = [p.z for n in ("FariAnt", "Faro0", "Faro1") for p in a.parti.get(n, [])]
    zc = a.alto(0.06, a.hi.y - 0.16, a.terra + 0.75)
    return min(max(zz) - 0.075 if zz else zc - 0.14, zc - 0.05)


def fanaliera(a):
    """Quattro fari tondi davanti alla mascherina, su una barra."""
    z = altezza_fari(a)
    piccola = a.mezza < 0.62
    r = 0.074 if piccola else 0.088
    zb = sotto_paraurti(a, 1)
    z = max(z, (zb or a.terra + 0.3) + r + 0.12)
    xx = [s * k for s in (-1, 1) for k in ((0.095, 0.275) if piccola else (0.115, 0.335))]
    yy = [y for y in (fronte(a, x + d, z + h, 1) for x in xx for d in (-r, 0, r) for h in (-r, -r / 2, 0, r / 2, r)) if y is not None]
    if not yy or max(yy) < a.hi.y - 0.35:
        return None
    y = max(yy) + 0.085
    p = Pezzo()
    for x in xx:
        faro(p, (x, y + 0.02, z), r, corpo=(NERO, FISSO) if abs(x) > 0.2 else lucido(CROMO))
        p.asta((x, y - 0.03, z - r - 0.03), (x, y - 0.03, z - r * 0.8), 0.010, NERO, lati=6)
    zs = z - r - 0.03
    p.asta((-xx[-1] - 0.09, y - 0.03, zs), (xx[-1] + 0.09, y - 0.03, zs), 0.014, NERO)
    for x in (-xx[-1] * 0.72, xx[-1] * 0.72):                              # staffe fino al paraurti
        yb = max([q for q in (fronte(a, x, zs - h, 1) for h in (0.0, 0.04, 0.08)) if q is not None] or [y - 0.10])
        p.scatola((x, (y - 0.03 + yb) / 2, zs), (0.030, max(0.03, abs(y - 0.03 - yb) + 0.03), 0.014), NERO)
    return p.finito()


def bullbar(a):
    """Tubi d'acciaio davanti al muso: un arco in mezzo e due ali davanti ai fari."""
    zb = sotto_paraurti(a, 1)
    if zb is None:
        return None
    w = a.mezza * 0.90
    zt = a.alto(0.06, a.hi.y - 0.14, a.terra + 0.8) + 0.03
    zt = min(zt, zb + 0.62)
    zf = min(altezza_fari(a), zt - 0.08)
    if zt - zb < 0.22:
        return None
    basso, su = zb + 0.02, zt
    c = contorno(a, zb, zt - 0.05, w, 1)
    if not c:
        return None
    y = max(q[1] for q in c) + 0.075
    r = 0.026 if a.mezza > 0.6 else 0.020
    p, m = Pezzo(), a.mezza * 0.40
    acciaio = lucido((0.66, 0.68, 0.71))
    condotto(p, [(-m * 1.05, y - 0.10, basso - 0.03), (-m * 1.04, y - 0.01, basso + 0.03), (-m, y, (basso + su) / 2), (-m * 0.94, y - 0.005, su - 0.07), (-m * 0.72, y - 0.015, su), (0, y - 0.015, su + 0.006),
                 (m * 0.72, y - 0.015, su), (m * 0.94, y - 0.005, su - 0.07), (m, y, (basso + su) / 2), (m * 1.04, y - 0.01, basso + 0.03), (m * 1.05, y - 0.10, basso - 0.03)], r, *acciaio, lati=10, passi=4)
    p.asta((-m, y, basso + 0.07), (m, y, basso + 0.07), r * 0.85, *acciaio, lati=10)
    p.asta((-m, y, (basso + su) / 2 + 0.06), (m, y, (basso + su) / 2 + 0.06), r * 0.7, *acciaio, lati=10)
    y_ = lambda x: min(c, key=lambda q: abs(q[0] - x))
    for s in (1, -1):                                                     # ali: seguono il muso fino all'angolo (l'Apetta non ha gli angoli)
        if a.ruote[0][0] <= 0 or a.ruote[1][0] <= 0:
            faro(p, (s * m * 0.45, y + 0.075, basso + 0.07 + 0.085), 0.050, corpo=(NERO, FISSO), lungo=0.07)
            continue
        filo = lambda x, z, d=0.065: V(s * x, y_(s * x)[1], z) + y_(s * x)[2] * d
        condotto(p, [(s * m, y, zf + 0.12), filo(w * 0.70, zf + 0.12), filo(w * 0.93, zf + 0.06), filo(w * 0.97, zf - 0.10), filo(w * 0.90, basso + 0.07), (s * m, y, basso + 0.07)], r * 0.75, *acciaio, lati=8, passi=4)
        faro(p, (s * m * 0.45, y + 0.075, basso + 0.07 + 0.085), 0.058, corpo=(NERO, FISSO), lungo=0.07)
    return p.finito()


def scarichi_laterali(a):
    """Tre tubi che escono dietro la ruota davanti e finiscono in un silenziatore lungo il sottoporta."""
    y0, y1 = a.y_post + a.r_post * 1.16 + 0.05, a.y_ant - a.r_ant * 1.16 - 0.02
    if y1 - y0 < 0.75:
        return None
    p, fatti = Pezzo(), 0
    for s in (1, -1):
        zz = []
        for y in spazio(y0 + 0.1, y1 - 0.1, 7):
            z = a.terra + 0.07
            while z < a.terra + 0.55 and a.lato(y, z, s) is None:
                z += 0.01
            zz.append(z)
        zb = mediana(zz)
        z = max(a.terra + 0.13, min(zb - 0.005, a.terra + 0.30))
        xx = [x for x in (a.lato(y, zb + h, s) for y in spazio(y0 + 0.1, y1 - 0.1, 7) for h in (0.02, 0.06)) if x]
        if not xx:
            continue
        x = max(xx) + 0.038
        sf = a.lato(y1 - 0.02, z + 0.22, s)
        # silenziatore coi fori: una camicia più larga
        ym = y1 - 0.34
        tornito(p, (s * x, ym, z), (0, -1, 0), [(0, 0.034), (0.03, 0.046), (ym - y0 - 0.16, 0.046), (ym - y0 - 0.12, 0.034)], lucido(CROMO), 14)
        for k in range(int((ym - y0 - 0.25) / 0.09)):
            for g in (-15, 40):
                q = math.radians(g)
                d = V(s * math.cos(q), 0, math.sin(q))
                tornito(p, V(s * x, ym - 0.08 - k * 0.09, z) + d * 0.0455, d, [(0, 0.015), (0.0015, 0.015)], (GOMMA, FISSO), 5)
        condotto(p, [(s * x, y0 + 0.14, z), (s * x, y0 + 0.07, z), (s * (x + 0.045), y0 + 0.01, z - 0.01)], 0.032, CROMO, VETRO, 14, 4, 0.036, bocca=True)
        if sf:
            for i in range(3):
                yy = y1 + 0.005 - i * 0.075
                zs = z + 0.215 + 0.012 * i
                xs = a.lato(yy, zs, s) or sf
                condotto(p, [(s * (xs - 0.03), yy, zs), (s * (xs + 0.035), yy - 0.01, zs - 0.015), (s * (max(xs, x) + 0.030), yy - 0.06, z + 0.09), (s * x, ym - 0.005, z)], 0.022, CROMO, VETRO, 10, 5)
        fatti += 1
    return p.finito() if fatti == 2 else None


def pedane(a):
    y0, y1 = a.y_post + a.r_post * 1.16 + 0.03, a.y_ant - a.r_ant * 1.16 - 0.03
    if y1 - y0 < 0.6:
        return None
    p = Pezzo()
    acciaio = lucido((0.66, 0.68, 0.71))
    for s in (1, -1):
        zz, xx = [], []
        for y in spazio(y0 + 0.08, y1 - 0.08, 7):
            z = a.terra + 0.10
            while z < a.terra + 0.60 and a.lato(y, z, s) is None:
                z += 0.01
            zz.append(z)
            xx += [x for x in (a.lato(y, z + h, s) for h in (0.02, 0.08)) if x]
        if not xx:
            return None
        z, x = max(a.terra + 0.16, mediana(zz) - 0.03), max(xx) + 0.085
        condotto(p, [(s * (x - 0.22), y1 - 0.02, z + 0.02), (s * (x - 0.06), y1 - 0.03, z + 0.005), (s * x, y1 - 0.10, z), (s * x, (y0 + y1) / 2, z), (s * x, y0 + 0.10, z), (s * (x - 0.06), y0 + 0.03, z + 0.005), (s * (x - 0.22), y0 + 0.02, z + 0.02)],
                 0.034, *acciaio, lati=12, passi=5)
        for y in (y1 - 0.38, y0 + 0.38):
            p.scatola((s * x, y, z + 0.031), (0.070, 0.26, 0.012), GOMMA, smusso=0.02)
            p.asta((s * (x - 0.24), y, z + 0.01), (s * x, y, z), 0.016, *acciaio)
    return p.finito()


def passaruota(a):
    """Parafanghini larghi, imbullonati attorno alle quattro ruote."""
    p = Pezzo()
    for i in range(4):
        if a.ruote[i][0] <= 0:
            continue
        c, R = a.perni[i], a.ruote[i][0]
        s = 1 if c.x > 0 else -1
        larga = abs(c.x) + max(abs(a.ruote[i][1]), abs(a.ruote[i][2]))
        punti = []
        for g in range(0, 181, 9):
            t = math.radians(g)
            d = (math.cos(t), math.sin(t))
            ro = R * 0.92
            while ro < R * 1.75:                                          # dove comincia la lamiera
                x = a.lato(c.y + d[0] * ro, c.z + d[1] * ro, s)
                if x and x > a.mezza * 0.80:
                    break
                ro += 0.01
            punti.append((t, d, ro) if ro < R * 1.75 else None)
        buoni = [q for q in punti if q]
        if len(buoni) < 12:
            return None
        med = mediana([q[2] for q in buoni])
        if med > R * 1.45:
            return None
        anelli, bulloni = [], []
        for k, q in enumerate(punti):
            if not q:
                continue
            t, d, ro = q
            ro = max(med * 0.95, min(med * 1.06, ro))
            z = lambda e: c.z + d[1] * e
            y = lambda e: c.y + d[0] * e
            if z(ro) < a.terra + 0.13:
                continue
            xs = [a.lato(y(ro + h), z(ro + h), s) for h in (0.015, 0.04, 0.07, 0.10)]
            xs = [x for x in xs if x and x > a.mezza * 0.80]
            if not xs:
                continue
            xb, xa = max(xs), xs[-1]
            capo = min(g for g in (k, len(punti) - 1 - k))
            f = 0.030 + min(0.030, capo * 0.012)
            xo = max(xb + f, min(larga + 0.012, xb + 0.085))
            anelli.append([(s * x, y(e), z(e)) for x, e in ((xb - 0.03, ro - 0.006), (xo - 0.004, ro - 0.010), (xo, ro + 0.006), (xo - 0.006, ro + 0.028), (xb + (xo - xb) * 0.30, ro + 0.060), (xa + 0.006, ro + 0.105), (xa - 0.012, ro + 0.105))])
            if capo % 3 == 1 and z(ro) > a.terra + 0.2:
                bulloni.append((V(s * (xb + (xo - xb) * 0.22 + 0.002), y(ro + 0.076), z(ro + 0.076)), V(s * 0.8, d[0] * 0.6, d[1] * 0.6)))
        if len(anelli) < 8:
            return None
        p.tubo(anelli, lambda i_, k: (NERO, FISSO) if k in (0, 1) else (BIANCO, VERNICE))
        for q, d in bulloni:
            tornito(p, q - d.normalized() * 0.006, d, [(0, 0.013), (0.013, 0.011), (0.0165, 0)], lucido(ACCIAIO), 5)
    return p.finito(48)


# ------------------------------------------------------------------------------------------------ tetto e cassone

def box(a):
    """Baule da tetto, sopra il portapacchi."""
    q = piano_portapacchi(a)
    if not q:
        return None
    ya, yb, w, z, _ = q
    l = min(1.45, (yb - ya) * 1.18)
    c, m, h = (ya + yb) / 2, min(0.36, w * 0.82), 0.30
    p, an = Pezzo(), []
    for t, kw, kh in ((-0.5, 0.72, 0.42), (-0.485, 0.86, 0.66), (-0.40, 0.98, 0.95), (-0.1, 1.0, 1.0), (0.2, 0.98, 0.94), (0.40, 0.86, 0.66), (0.48, 0.68, 0.36), (0.5, 0.50, 0.16)):
        an.append([(x * m * kw, c + l * t, z + 0.035 + v * h * (kh if v > 0.4 else 1)) for x, v in ((-0.86, 0.0), (-1, 0.12), (-1.0, 0.36), (-1.02, 0.38), (-1.02, 0.42), (-0.98, 0.55), (-0.84, 0.88), (-0.5, 1.0), (0.5, 1.0), (0.84, 0.88), (0.98, 0.55), (1.02, 0.42),
                                                                                                     (1.02, 0.38), (1.0, 0.36), (1, 0.12), (0.86, 0.0))])
    p.tubo(an, lambda i, k: ((0.62, 0.63, 0.65), VETRO) if k in (2, 3, 4, 10, 11, 12) else lucido((0.16, 0.16, 0.18)))
    for y in (c - l * 0.2, c + l * 0.2):
        p.scatola((m * 1.03, y, z + 0.035 + h * 0.36), (0.014, 0.05, 0.03), *lucido(CROMO))
    return p.finito(35)


def barra_fari(a):
    """Fila di fari sul bordo davanti del tetto."""
    yy = [(y, z) for y in spazio(a.lo.y + 0.1, a.hi.y - 0.1, 90) for z in [a.alto(0.05, y)] if z is not None]
    cima = max(z for _, z in yy)
    y = max(y for y, z in yy if z > cima - 0.055) - 0.06
    z = a.alto(0.05, y)
    w = 0.2
    while w < a.mezza and a.alto(w + 0.02, y, -9) > z - 0.09:
        w += 0.02
    w = min(w, 0.62) * 0.94
    r = 0.072 if w > 0.44 else 0.058
    n = 5 if w > 0.44 else 4
    zf = max(a.alto(x, y + d, -9) for x in spazio(-w, w, 7) for d in (0, 0.05)) + r + 0.035
    p = Pezzo()
    for i in range(n):
        x = (w - r) * (-1 + 2 * i / (n - 1))
        faro(p, (x, y + 0.075, zf), r, corpo=(NERO, FISSO), lungo=0.10)
    p.asta((-w, y - 0.03, zf - 0.01), (w, y - 0.03, zf - 0.01), 0.016, *lucido((0.66, 0.68, 0.71)))
    for s in (1, -1):
        zz = a.alto(s * w * 0.95, y - 0.03, z - 0.05)
        p.asta((s * w * 0.95, y - 0.03, zz - 0.01), (s * w * 0.95, y - 0.03, zf), 0.014, *lucido((0.66, 0.68, 0.71)))
    return p.finito()


def cassone(a):
    """Il cassone di Apetta e Sentiero: (y dietro, y davanti, mezza larghezza interna, fondo, y della cabina)."""
    lun = a.lunotto()
    if not lun:
        return None
    yc = lun[0]
    tetto_ = a.alto(0.05, yc + 0.12, a.hi.z)
    while yc > a.lo.y and a.alto(0.05, yc, tetto_) > tetto_ - 0.25:        # la parete dietro della cabina
        yc -= 0.02
    y0 = a.lo.y + 0.12
    ym = (y0 + yc) / 2
    z = a.alto(0.05, ym)
    if z is None or z > tetto_ - 0.4:
        return None
    w = 0.1
    while w < a.mezza and abs(a.alto(w + 0.02, ym, 9) - z) < 0.05:
        w += 0.02
    return y0, yc - 0.03, w, z, yc


def ciminiere(a):
    q = cassone(a)
    if not q:
        return None
    y0, y1, w, z, yc = q
    p = Pezzo()
    x = min(w - 0.03, a.mezza - 0.13)
    r = 0.045 if a.mezza > 0.6 else 0.034
    alto_ = a.alto(0.05, yc + 0.20, a.hi.z)
    for s in (1, -1):
        b, y = s * x, y1 - r - 0.03
        zt = alto_ + (0.30 if a.mezza > 0.6 else 0.20)
        condotto(p, [(b, y, z - 0.01), (b, y, z + 0.2), (b, y, (z + zt) / 2), (b, y, zt - 0.12), (b, y - 0.02, zt - 0.05), (b, y - 0.085, zt + 0.02)], r, CROMO, VETRO, 14, 4, r * 1.05, bocca=True)
        tornito(p, (b, y, z + (zt - z) * 0.22), (0, 0, 1), [(0, r * 1.02), (0.012, r * 1.42), ((zt - z) * 0.40, r * 1.42), ((zt - z) * 0.40 + 0.012, r * 1.02)], lucido(ACCIAIO), 16)
        for i in range(int((zt - z) * 0.36 / 0.045)):                       # paracalore forato
            for g in (-150, -110, -70, -30):
                d = V(math.cos(math.radians(g)), math.sin(math.radians(g)), 0)
                tornito(p, V(b, y, z + (zt - z) * 0.22 + 0.04 + i * 0.045) + d * r * 1.41, d, [(0, 0.010), (0.0015, 0.010)], (GOMMA, FISSO), 6)
        p.scatola((b, y + r + 0.02, z + (zt - z) * 0.5), (0.03, 0.06, 0.03), NERO)
    return p.finito()


def impianto(a):
    """Casse, subwoofer e trombe nel cassone, girati verso la piazza."""
    q = cassone(a)
    if not q:
        return None
    y0, y1, w, z, yc = q
    p = Pezzo()
    nero, tela, cono = (0.09, 0.09, 0.10), (0.16, 0.16, 0.17), (0.30, 0.31, 0.33)
    fondo = min(0.42, (y1 - y0) * 0.55)
    y = y1 - 0.16 - fondo / 2 if y1 - y0 > 0.9 else y1 - 0.10 - fondo / 2
    larga = min(w * 2 - 0.05, 1.10)
    h = min(0.42, a.hi.z - z)
    fy = y - fondo / 2

    def altoparlante(x, zz, r):
        tornito(p, (x, fy + 0.002, zz), (0, -1, 0), [(0, r * 1.10), (0.012, r * 1.10), (0.014, r), (0.006, r * 0.88), (-0.02 * r / 0.12, r * 0.40), (-0.010, r * 0.30), (0.002, 0.0)],
                [lucido(CROMO), lucido(CROMO), (GOMMA, FISSO), (cono, FISSO), (cono, FISSO), lucido(ACCIAIO)], 20)
    p.scatola((0, y, z + h / 2 + 0.005), (larga, fondo, h), nero, smusso=0.012)                      # due sub sotto
    r = min(h * 0.40, larga * 0.21)
    for s in (1, -1):
        p.scatola((s * larga / 4, fy + 0.001, z + h / 2 + 0.005), (larga / 2 - 0.03, 0.012, h - 0.04), tela)
        fy -= 0.006
        altoparlante(s * larga / 4, z + h / 2 + 0.005, r)
        fy += 0.006
        # una cassa per lato, sopra: medio e tromba
        x, b, k = s * (larga / 2 - larga * 0.17), larga * 0.34, min(0.58, h * 1.45)
        zz = z + h + 0.008
        p.tubo([[(x + q_ * b / 2, y + fondo / 2 * 0.8 if q_ and r_ else fy + 0.02, zc) for q_, r_ in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for zc in (zz, zz + k)], nero)
        fy += 0.018
        altoparlante(x, zz + k * 0.30, b * 0.36)
        p.tubo([[(x + m_ * b * f, fy - 0.004 + d, zz + k * 0.74 + n_ * k * f * 0.42) for m_, n_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for f, d in ((0.40, 0.0), (0.42, -0.012), (0.36, -0.012), (0.14, 0.030))], lambda i, k_: lucido(ORO) if i < 2 else ((0.42, 0.30, 0.08), FISSO))
        fy -= 0.018
        # due trombe da banditore sopra, una per parte
        c = V(x, y - 0.02, zz + k + 0.10)
        tornito(p, c, (s * 0.35, -1, 0.10), [(-0.14, 0.022), (-0.06, 0.026), (0.02, 0.040), (0.10, 0.078), (0.14, 0.118), (0.144, 0.112), (0.09, 0.062), (0.0, 0.018)], [((0.72, 0.73, 0.70), FISSO)] * 5 + [((0.45, 0.46, 0.45), FISSO)] * 2, 16)
        p.asta((x, y, zz + k - 0.005), (x, y, zz + k + 0.075), 0.010, *lucido(ACCIAIO), lati=6)
    # il mixer in mezzo e i cavi
    p.scatola((0, y + 0.02, z + h + 0.03), (larga * 0.24, fondo * 0.62, 0.05), (0.20, 0.21, 0.24), smusso=0.006, gira=giro_x(12))
    for i in range(5):
        p.scatola((-larga * 0.085 + i * larga * 0.0425, y - 0.02, z + h + 0.058), (0.010, 0.020, 0.012), (0.85, 0.2, 0.1) if i % 2 else (0.9, 0.85, 0.7), gira=giro_x(12))
    for s in (1, -1):
        condotto(p, [(s * larga * 0.10, y + 0.08, z + h + 0.03), (s * larga * 0.16, y + 0.14, z + h + 0.015), (s * larga * 0.24, y + fondo * 0.42, z + h + 0.05)], 0.006, (0.75, 0.30, 0.05), FISSO, 5, 4)
    return p.finito()


# ------------------------------------------------------------------------------------------------ adesivi su misura

def taglia(poli, forma):
    """Ritaglia un poligono [(uv, punto, normale)] dentro un poligono convesso in senso antiorario."""
    for i in range(len(forma)):
        (ax, ay), (bx, by) = forma[i], forma[(i + 1) % len(forma)]
        r, m = [], len(poli)
        dd = [(bx - ax) * (q[0][1] - ay) - (by - ay) * (q[0][0] - ax) for q in poli]
        for k in range(m):
            p, q, dp, dq = poli[k], poli[(k + 1) % m], dd[k], dd[(k + 1) % m]
            if dp >= 0:
                r.append(p)
            if (dp > 0) != (dq > 0) and abs(dp - dq) > 1e-12:
                t = dp / (dp - dq)
                r.append(((p[0][0] + (q[0][0] - p[0][0]) * t, p[0][1] + (q[0][1] - p[0][1]) * t), p[1].lerp(q[1], t), p[2].lerp(q[2], t)))
        poli = r
        if len(poli) < 3:
            return []
    return poli


def pellicola(a, forme, asse, verso, minimo, out):
    """Stende le forme piatte [(poligono convesso (u, v), colore, strato)] sulla carrozzeria verniciata, guardata lungo x (asse 0) o z (2).
    u, v sono le altre due coordinate. I triangoli finiscono in out, divisi fra scocca ("") e sportelli."""
    iu, iv = (1, 2) if asse == 0 else (0, 1)
    if not a.tinta or not forme:
        return
    pronte = []
    for f, col, strato in forme:
        area = sum(f[i][0] * f[(i + 1) % len(f)][1] - f[(i + 1) % len(f)][0] * f[i][1] for i in range(len(f)))
        if abs(area) < 1e-7:
            continue
        f = f if area > 0 else f[::-1]
        uu, vv = [q[0] for q in f], [q[1] for q in f]
        pronte.append((f, tuple(round(c * 255) for c in col) + (VERNICE,), 0.0035 + 0.0011 * strato, min(uu), max(uu), min(vv), max(vv)))
    dirz = V(*[verso if i == asse else 0 for i in range(3)])
    for pts, n, mat, parte, nn in a.tri:
        porta = parte if parte[:5] == "Porta" and len(parte) == 6 else ""
        if not (porta or parte in ("Scocca", "DettagliScocca")) or not mat.startswith(a.tinta) or n[asse] * verso < minimo or asse == 0 and pts[0].x * verso < 0:
            continue
        uu, vv = [q[iu] for q in pts], [q[iv] for q in pts]
        u0, u1, v0, v1 = min(uu), max(uu), min(vv), max(vv)
        qui = [f for f in pronte if f[3] < u1 and f[4] > u0 and f[5] < v1 and f[6] > v0]
        if not qui:
            continue
        c = (pts[0] + pts[1] + pts[2]) / 3
        if a.bvh.ray_cast(c + n * 0.004, dirz)[0] is not None and a.bvh.ray_cast(c + n * 0.004, (n + dirz).normalized())[0] is not None:
            continue
        nn = [m if m.dot(n) > 0.3 else n for m in nn]
        for f, col, alza, *_ in qui:
            q = taglia([((p[iu], p[iv]), p, m) for p, m in zip(pts, nn)], f)
            for i in range(1, len(q) - 1):
                t = (q[0], q[i], q[i + 1])
                if (t[1][1] - t[0][1]).cross(t[2][1] - t[0][1]).length < 3e-6:
                    continue
                m = (t[0][1] + t[1][1] + t[2][1]) / 3
                if coperto(a, m, n):
                    continue
                out.setdefault(porta, []).append(([v[1] + v[2].normalized() * alza for v in t], [v[2].normalized() for v in t], [col] * 3))


def lingua(u0, v0, lungo, h, sale, onda, fase, passo=7):
    """Una lingua di fuoco che parte da (u0, v0) e va indietro (u cala): quadrilateri in fila, che si stringono fino alla punta."""
    r = []
    for i in range(passo + 1):
        t = i / passo
        k = h * (1 - t) ** 0.85 * (1 + 0.55 * math.sin(math.pi * min(1, t * 1.5)))
        c = v0 + sale * t + onda * math.sin(2 * math.pi * 0.75 * t + fase) * (0.15 + t)
        r.append(((u0 - lungo * t, c + k), (u0 - lungo * t, c - k)))
    return [[p[0], p[1], q[1], q[0]] for p, q in zip(r, r[1:])]


FUOCO = ((0.80, 0.10, 0.03), (0.95, 0.42, 0.04), (0.98, 0.80, 0.14))


def fiamme(a):
    """Fiamme sul cofano e lungo le fiancate, dal muso agli sportelli."""
    out = {}
    basso, vetro = fianco(a)
    basso, alto_ = max(basso, a.terra + 0.28), vetro - 0.03
    y0, H = a.hi.y - 0.10, alto_ - basso
    # (altezza, lunghezza, spessore, quanto sale, onda, fase) di ogni lingua
    lingue = [(0.10, 0.70, 0.085, 0.00, 0.035, 0.0), (0.27, 1.12, 0.095, 0.03, 0.045, 2.2), (0.46, 0.82, 0.090, 0.05, 0.040, 0.7), (0.62, 1.32, 0.100, 0.02, 0.045, 3.4), (0.78, 0.88, 0.085, 0.03, 0.035, 1.4), (0.92, 1.20, 0.075, -0.02, 0.030, 4.2)]
    scala = min(1.0, (a.hi.y - a.lo.y) / 4.1)
    # il muso è giallo, poi arancio, poi rosso in punta: ogni colore ha la sua macchia intera e le lingue che ne escono
    lati = []
    for strato, (col, kh, kl) in enumerate(zip(FUOCO, (1.0, 0.70, 0.42), (1.0, 0.80, 0.55))):
        ya = y0 - (0.52 - 0.19 * strato) * scala
        fin = y0 + 0.3 if strato == 2 else ya + 0.17 * scala                   # sotto la macchia del colore dopo non serve
        lati.append(([(fin, basso - 0.3), (fin, alto_), (ya, alto_), (ya, basso - 0.3)], col, strato))
        for q, l, h, sale, onda, fase in lingue:
            lati += [(f, col, strato) for f in lingua(ya + 0.03, basso + H * q, l * scala * kl, H * h * 1.25 * kh, H * sale, H * onda * 1.4, fase)]
    for s in (1, -1):
        pellicola(a, lati, 0, s, 0.30, out)
    q = cofano(a)
    if q:
        y1 = a.hi.y + 0.05
        lungo = y1 - q[0] - 0.04
        sopra = []
        m = a.mezza
        fila = [(0.0, 0.92, 0.0, 0.3), (0.24, 0.66, 0.02, 1.6), (0.47, 0.98, 0.03, 2.9), (0.70, 0.72, 0.03, 0.8), (0.90, 1.0, 0.0, 3.6)]
        for strato, (col, kh, kl) in enumerate(zip(FUOCO, (1.0, 0.62, 0.30), (1.0, 0.84, 0.62))):
            u0 = y1 - lungo * (0.34 - 0.12 * strato)
            fin = y1 if strato == 2 else u0 + lungo * 0.10
            sopra.append(([(-m, u0), (m, u0), (m, fin), (-m, fin)], col, strato))
            for x, l, sale, fase in fila:
                for s in ((1,) if x == 0 else (1, -1)):
                    fine = y1 - lungo * l * kl
                    if fine < u0:
                        sopra += [([(s * v, u) for u, v in f], col, strato) for f in lingua(u0 + 0.03, x * m, u0 + 0.03 - fine, 0.105 * m * kh * 1.2, sale * m, 0.035 * m, fase)]
        pellicola(a, sopra, 2, 1, 0.45, out)
    area = sum((t[0][1] - t[0][0]).cross(t[0][2] - t[0][0]).length / 2 for v in out.values() for t in v)
    return out if area > 0.5 else None


def fascia_rally(a):
    """Tre fasce lungo tutta la fiancata e il numero 73 (la sigla postale di Lecce) in un tondo bianco sugli sportelli."""
    out = {}
    basso, vetro = fianco(a)
    arco = max(basso + 0.02, a.terra + 2 * max(a.r_ant, a.r_post) + 0.05)     # sopra le ruote, se c'è posto
    larga = min(0.21, vetro - 0.04 - arco)
    if larga < 0.12:
        larga = 0.12
        arco = vetro - 0.04 - larga
    z = arco + (vetro - 0.04 - arco - larga) * 0.5
    porta = a.parti.get("Porta0")
    if not porta:
        return None
    yp = (min(p.y for p in porta) + max(p.y for p in porta)) / 2 - 0.03
    r = max(0.13, min(0.215, (vetro - 0.03 - basso) * 0.49))
    zc = vetro - 0.02 - r
    fasce = [(0.0, 0.40, (0.05, 0.10, 0.36)), (0.44, 0.70, (0.22, 0.56, 0.82)), (0.74, 1.0, (0.78, 0.06, 0.06))]
    for s in (1, -1):
        forme = [([(a.lo.y - 0.1, z + larga * b), (a.hi.y + 0.1, z + larga * b), (a.hi.y + 0.1, z + larga * c), (a.lo.y - 0.1, z + larga * c)], col, 0) for b, c, col in fasce]
        tondo = lambda k: [(yp + math.cos(2 * math.pi * i / 28) * r * k, zc + math.sin(2 * math.pi * i / 28) * r * k) for i in range(28)]
        forme += [(tondo(1.0), (0.06, 0.06, 0.07), 1), (tondo(0.93), (0.95, 0.94, 0.90), 2)]
        cifre = {"7": [[(-1, 1), (1, 1), (1, 0.62), (-1, 0.62)], [(1, 0.62), (0.45, 0.62), (-0.55, -1), (0.05, -1)]],
                 "3": [[(-1, 1), (1, 1), (1, 0.64), (-1, 0.64)], [(0.52, 0.66), (1, 0.66), (1, 0.12), (0.52, 0.12)], [(-0.45, 0.20), (0.85, 0.20), (0.85, -0.14), (-0.45, -0.14)],
                       [(0.52, -0.08), (1, -0.08), (1, -0.66), (0.52, -0.66)], [(-1, -0.64), (1, -0.64), (1, -1), (-1, -1)]]}
        for c, dx in (("7", -0.40), ("3", 0.40)):                            # da fuori, a destra dell'auto si legge verso il muso, a sinistra verso la coda
            forme += [([(yp + s * (dx + x * 0.30) * r, zc + h * 0.50 * r) for x, h in q], (0.06, 0.06, 0.07), 3) for q in cifre[c]]
        pellicola(a, forme, 0, s, 0.30, out)
    area = sum((t[0][1] - t[0][0]).cross(t[0][2] - t[0][0]).length / 2 for v in out.values() for t in v)
    return out if area > 0.25 else None


FORME = {"Mod_Opt_SpoilerCoda": coda, "Mod_Opt_SpoilerAlto": alto, "Mod_Opt_SpoilerBiplano": biplano, "Mod_Opt_Visiera": visiera, "Mod_Opt_Veneziana": veneziana,
         "Mod_Opt_Compressore": compressore, "Mod_Opt_MotoreV8": motore_v8, "Mod_Opt_Trombette": trombette, "Mod_Opt_Turbina": turbina, "Mod_Opt_DodiciTrombette": dodici,
         "Mod_Opt_CompressoreDietro": lambda a: compressore(a, True), "Mod_Opt_CofanoAlzato": cofano_alzato, "Mod_Opt_PreseDoppie": prese_doppie, "Mod_Opt_PresaTetto": presa_tetto,
         "Mod_Opt_Labbro": labbro, "Mod_Opt_Fanaliera": fanaliera, "Mod_Bullbar": bullbar, "Mod_Opt_Marmitta": marmitta, "Mod_Opt_Estrattore": estrattore,
         "Mod_Opt_ScarichiLaterali": scarichi_laterali, "Mod_Opt_Ciminiere": ciminiere, "Mod_Opt_Passaruota": passaruota, "Mod_Opt_Pedane": pedane,
         "box": box, "barra_fari": barra_fari, "Mod_Opt_Impianto": impianto, "fiamme": fiamme, "fascia_rally": fascia_rally}
