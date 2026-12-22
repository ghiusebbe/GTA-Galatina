#!/usr/bin/env python3
"""
Strade, pavimenti, muretti a secco, tufo, pietra leccese, tetti e prato, con il loro rilievo (_n) e i .meta.
Tutto disegnato qui; solo prato e tufo partono da foto CC0 di Poly Haven (ref_textures/ph).
Chi usa quale versione lo decide SalentoMaterials.cs (AsfaltoDi, PietraSeccaDi, CoppiDi, PratoDi).

  asfalto (consumato), asfalto_nuovo, asfalto_rattoppato   256 px = 10 m, solo il fondo
  asfalto_difetti (1024 x 512, 32 disegni)   rappezzi, scavi, buche e crepe: li sparge a caso lo shader Salento/Asfalto
  muretto (calcare chiaro), muretto_dorato, muretto_vecchio  256 px = 2 m di lunghezza x 1 m di altezza
  coppi_tetto, coppi_nuovi, coppi_vecchi                    256 px = 2,86 m; in alto nell'immagine c'è il colmo
  prato (misto), prato_verde, prato_secco                   256 px = 4 m
  siepe (pitosforo), siepe_alloro, siepe_lentisco, siepe_oleandro... (vedi SPECIE)   256 px = 2 m
  siepe_orlo: i ciuffi ritagliati sul bordo, una riga per specie
  tenda (tele dei negozi, in grigio: il colore lo mette il gioco) 256 px = 2 m; sopra il telo nuovo, sotto il vecchio
  basolato (chianche), lastrico (marciapiedi)               512 px = 6,25 m
  sterrato 256 px = 5 m, pietrisco 256 px = 3,3 m (scala in SalentoMaterials), guaina 256 px = 2,86 m, tufo e pietra leccese 256 px = 4 m
"coppi.png" è un'altra cosa: è il tetto della Basilica di Santa Caterina, con i coppi per traverso. Non si tocca.

Uso:  python3 Tools/genera_texture_suoli.py [cartella di uscita]     (serve numpy e pillow)
"""
import os
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Textures")
PH = os.path.join(HERE, "ref_textures", "ph")
N = 512                                   # si disegna al doppio e si riduce a 256
YY, XX = np.mgrid[0:N, 0:N].astype(float)


def C(r, g, b):
    return np.array((r, g, b)) / 255.0


def rumore(beta, seme, N=N):
    """Rumore che si ripete senza giunte, media 0 e deviazione 1: beta alto = macchie larghe, 0 = grana."""
    f = np.fft.fft2(np.random.default_rng(seme).normal(size=(N, N)))
    k = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None]) * N
    k[0, 0] = 1
    f *= k ** -beta
    f[0, 0] = 0
    a = np.fft.ifft2(f).real
    return a / a.std()


def mescola(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def scala(a, k):
    return a * k[..., None]


def coppi(tinte, licheni, sporco, seme):
    """14 file di coppi da 20 cm che scendono verso il basso dell'immagine, 8 corsi."""
    rng = np.random.default_rng(seme)
    nc, nr = 14, 8
    u = XX / N * nc
    col = np.floor(u).astype(int)
    v = (YY / N * nr + rng.uniform(-.07, .07, nc)[col]) % nr
    riga = np.floor(v).astype(int) % nr
    fv = v - np.floor(v)
    x = (u - col - .5) * 2
    w = .68 + .06 * fv                    # il coppo si allarga verso la gronda
    h = np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1))
    sopra = np.abs(x) < w
    a = (np.array(tinte)[rng.integers(0, len(tinte), (nr, nc))] * rng.uniform(.94, 1.05, (nr, nc, 1)))[riga, col]
    luce = np.where(sopra, .64 + .40 * h - .08 * x, .42 + .12 * np.abs(x))
    luce = luce * np.where(fv > .93, .64, 1) * np.where(fv < .10, .78 + 2.2 * fv, 1)
    a = scala(a, luce)
    a = mescola(a, scala(np.broadcast_to(C(172, 164, 132), a.shape), luce), (rumore(1.0, seme + 1) * .5 - .6 + licheni) * sopra)
    a = scala(a, 1 - sporco * np.clip(rumore(1.2, seme + 2) * .5, 0, 1))
    return scala(a, 1 + .05 * rumore(.2, seme + 3))


def muretto(tinte, licheni, muschio, seme):
    """Pietre posate a secco, in piano, grandi e piccole mescolate. Si lavora in metri: 2 x 1, ripetibile."""
    rng = np.random.default_rng(seme)
    X = XX / N * 2 + .010 * rumore(1.5, seme + 1)
    Y = YY / N + .010 * rumore(1.5, seme + 2)
    pietre = []                           # x, y, mezza larghezza, mezza altezza
    for lato, quante in ((.17, 14), (.12, 45), (.075, 150), (.045, 500)):
        for _ in range(quante):
            px, py, l, h = rng.uniform(0, 2), rng.uniform(0, 1), lato * rng.uniform(.8, 1.2), lato * rng.uniform(.42, .68)
            if all((abs((px - q[0] + 1) % 2 - 1) / (l + q[2])) ** 2 + (abs((py - q[1] + .5) % 1 - .5) / (h + q[3])) ** 2 > .80
                   for q in pietre):
                pietre.append((px, py, l, h))
    d1 = np.full((N, N), 99.0)
    d2 = d1.copy()
    idx = np.zeros((N, N), int)
    sx, sy = np.zeros((N, N)), np.zeros((N, N))
    for i, (px, py, l, h) in enumerate(pietre):
        dx, dy = (X - px + 1) % 2 - 1, (Y - py + .5) % 1 - .5
        g = rng.uniform(-.22, .22)        # appena storta; faccia squadrata (esponente 2,8)
        rx, ry = dx * np.cos(g) + dy * np.sin(g), dy * np.cos(g) - dx * np.sin(g)
        d = ((np.abs(rx) / l) ** 2.8 + (np.abs(ry) / h) ** 2.8) ** (1 / 2.8) * h - h
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        idx, sx, sy = np.where(m, i, idx), np.where(m, rx / l, sx), np.where(m, ry / h, sy)
        d1 = np.minimum(d1, d)
    n = len(pietre)
    fuga = .003 + .004 * np.clip(rumore(1.0, seme + 3), -1, 2)
    s = np.clip((d2 - d1 - fuga) / .016, 0, 1)
    s = s * s * (3 - 2 * s)
    a = (np.array(tinte)[rng.integers(0, len(tinte), n)] * rng.uniform(.84, 1.06, (n, 1)))[idx]
    incl = rng.uniform(-.09, .09, n)[idx]                 # ogni faccia guarda da una parte diversa
    luce = .97 - .13 * np.clip(sy, -1.2, 1.2) + incl * np.clip(sx, -1.2, 1.2)
    a = scala(a, luce * (1 + .07 * rumore(.9, seme + 4) + .03 * rumore(0, seme + 5)))
    a = mescola(a, C(118, 116, 100), (rumore(1.0, seme + 6) * .6 - 1.0 + licheni) * .8)
    a = mescola(a, C(196, 160, 82), (rumore(1.1, seme + 7) * .6 - 1.25 + licheni * .6) * .8)
    a = mescola(np.broadcast_to(C(74, 66, 55), a.shape), a, s)
    if muschio:                           # erba e muschio nelle fughe
        a = mescola(a, C(98, 106, 58), (1 - s) * (rumore(1.0, seme + 8) * .6 + .1) * muschio)
    return a


def asfalto(tinta, grana, seme):
    """Solo il fondo: buche, toppe e crepe le mette a caso lo shader Salento/Asfalto (vedi difetti)."""
    return scala(np.ones((N, N, 3)) * tinta, 1 + .016 * rumore(1.2, seme + 1) + .03 * rumore(.5, seme + 2) + grana * rumore(0, seme + 3))


def difetti(seme):
    """Foglio di 8 x 4 difetti dell'asfalto, ognuno dentro il cerchio della sua casella, contando dall'alto a sinistra:
    0-7 rappezzi, 8-11 scavi, 12-19 buche tappate, 20-31 crepe. Il grigio è quanto scurire o schiarire: 0,8 = lascia
    com'è. Se cambia l'ordine, cambiano anche i numeri nello shader Salento/Asfalto."""
    rng = np.random.default_rng(seme)
    L = N // 2                            # una casella: 256 punti, ridotta a 128
    yy, xx = np.mgrid[0:L, 0:L] / L - .5
    foglio = np.ones((4 * L, 8 * L))

    def chiazza(x, y, raggio, lungo, storto):
        """Distanza dal bordo (positiva dentro) di una macchia irregolare."""
        g = rng.uniform(0, 3.14)
        rx, ry = (xx - x) * np.cos(g) + (yy - y) * np.sin(g), (yy - y) * np.cos(g) - (xx - x) * np.sin(g)
        an = np.arctan2(ry * lungo, rx)
        onda = sum(rng.uniform(-.2, .2) / n ** .7 * np.cos(n * an + rng.uniform(0, 6.28)) for n in (1, 2, 3, 5, 7))
        return raggio * (1 + onda + .11 * storto) - np.hypot(rx, ry * lungo)

    def striscia(x0, x1, largo, storto):
        """Scavo che serpeggia; dà anche la sua linea di mezzo."""
        centro = rng.uniform(.04, .10) * np.sin(xx * rng.uniform(4, 9) + rng.uniform(0, 6.28))
        return np.minimum(largo - np.abs(yy - centro), np.minimum(xx - x0, x1 - xx) * .7) + .008 * storto, centro

    def rami(d, q, an, passi, spesso, curva, figli):
        """Crepa che cammina a zig zag, con qualche ramo più sottile."""
        lista = [(np.array(q) * L, an, passi, spesso)]
        while lista:
            q, an, passi, sp = lista.pop()
            verso = an
            for i in range(passi):
                an = verso + (an - verso) * .8 + rng.normal(0, curva)
                q2 = q + L * .021 * np.array((np.cos(an), np.sin(an)))
                d.line([tuple(q), tuple(q2)], fill=255, width=sp if i < passi * .65 else max(1, sp - 1))
                q = q2
                if sp > 2 and rng.random() < figli:
                    lista.append((q, an + rng.choice((-1, 1)) * rng.uniform(.5, 1.2), int(rng.integers(6, 15)), sp - 2 if sp > 3 else 2))

    def cocci(raggio, quanti, storto):
        """Pelle di coccodrillo: l'asfalto rotto in tanti pezzi; le fughe si perdono verso il bordo."""
        n = int(round(quanti ** .5))      # un centro per quadretto, spostato: pezzi di misura simile
        P = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + rng.uniform(0, 1, (n * n, 2))) / n - .5
        d = np.stack([np.hypot(xx + .012 * storto - a, yy - .012 * storto - b) for a, b in P])
        i1, i2 = np.argsort(d, axis=0)[:2]
        d1, d2 = np.take_along_axis(d, i1[None], 0)[0], np.take_along_axis(d, i2[None], 0)[0]
        fuga = (d2 ** 2 - d1 ** 2) / (2 * np.hypot(*np.moveaxis(P[i1] - P[i2], -1, 0)))      # distanza vera dalla fessura
        dentro = chiazza(0, 0, raggio, rng.uniform(1.0, 1.6), storto)
        return np.clip(1.4 - fuga / .0055, 0, 1) * np.clip(dentro / .10 + .15, 0, 1), dentro

    for t in range(32):
        storto, fine, macchia = (rumore(b, seme + 10 * t + i)[:L, :L] for i, b in enumerate((1.3, .7, 1.0)))
        k = np.ones((L, L))
        if t < 20:
            if t < 8:                     # rappezzi: soli, doppi (uno più vecchio sotto) o con un angolo in fuori
                pezzi = [chiazza(0, 0, .37, rng.uniform(1.0, 1.7), storto)] if t % 3 == 0 else \
                    [chiazza(-.12, rng.uniform(-.08, .08), .26, rng.uniform(1, 1.5), storto),
                     chiazza(.15, rng.uniform(-.12, .12), .22, rng.uniform(1, 1.6), storto)]
                if t % 3 == 2:            # fusi in uno solo
                    pezzi = [np.maximum(*pezzi)]
            elif t < 12:                  # scavi: dritti, larghi, a bivio
                a, centro = striscia(-.45, .45, rng.uniform(.05, .085), storto)
                if t >= 10:
                    x = rng.uniform(-.15, .15)
                    lato = 1 if t == 10 else -1
                    b = np.minimum(.055 - np.abs(xx - x - .25 * yy), np.minimum((yy - centro) * lato, .40 - yy * lato)) + .008 * storto
                    a = np.maximum(a, b)
                pezzi = [a]
            else:
                pezzi = [chiazza(0, 0, .34, rng.uniform(1.0, 1.7), storto)]
            for n, dentro in enumerate(pezzi):
                dentro = dentro + .006 * fine
                m = np.clip(dentro / .02 + .5, 0, 1) * np.clip(.85 + .12 * macchia, .4, 1)       # consumata a chiazze
                tono = 1.10 if t in (3, 7, 15) else rng.uniform(.68, .86)
                k = k * (1 + (tono - 1) * m)
                k *= 1 - .3 * np.exp(-(dentro / .010) ** 2) * np.clip(.35 + .5 * macchia, 0, 1)  # bitume sul bordo
            if t >= 16:                   # buca che ha ceduto: attorno l'asfalto è tutto rotto
                fughe, _ = cocci(.46, 60, storto)
                k *= 1 - .5 * fughe * np.clip(.5 - pezzi[0] / .02, 0, 1)
            elif t in (1, 6):             # rappezzo già crepato di suo
                fughe, _ = cocci(.30, 26, storto)
                k *= 1 - .4 * fughe
        else:
            im = Image.new("L", (L, L), 0)
            d = ImageDraw.Draw(im)
            fughe = 0
            if t < 24:                    # lunga, con i rami
                rami(d, (rng.uniform(.04, .08), rng.uniform(.42, .58)), 0, 42, 3, .40, .16)
            elif t < 26:                  # due o tre crepe che corrono insieme
                for y in rng.permutation((.36, .50, .63))[:t - 22]:
                    rami(d, (rng.uniform(.08, .16), y), 0, int(rng.integers(28, 36)), 3, .30, .05)
            elif t < 28:                  # a raggiera, da un punto che ha ceduto
                n = int(rng.integers(5, 8))
                for i in range(n):
                    rami(d, (.5, .5), 6.28 * i / n + rng.uniform(-.35, .35), int(rng.integers(11, 21)), 3, .30, .12)
            else:                         # pelle di coccodrillo, con una crepa che scappa via
                fughe, dentro = cocci(rng.uniform(.34, .42), int(rng.integers(45, 95)), storto)
                k *= 1 - .10 * np.clip(dentro / .12, 0, 1)
                if t % 2:
                    rami(d, (.5, .5), rng.uniform(0, 6.28), 20, 3, .35, .10)
            k *= 1 - .58 * np.maximum(np.asarray(im) / 255.0, fughe)
        cerchio = np.clip((.49 - np.hypot(xx, yy)) / .05, 0, 1)                                  # niente tocca il bordo
        r, c = divmod(t, 8)
        foglio[r * L:(r + 1) * L, c * L:(c + 1) * L] = 1 + (k - 1) * cerchio
    return np.repeat((foglio * .8)[..., None], 3, axis=2)


def difetti_muro(seme):
    """Foglio di 8 x 8 difetti delle facciate, contando dall'alto a sinistra: 0-15 intonaco caduto, 16-31 vernice
    sfogliata, 32-47 crepe, 48-63 macchie d'umido. Rosso = quanto si vede il muro sotto, blu = quanto si vede la vernice
    vecchia, verde = quanto scurire o schiarire (0,8 = lascia com'è). Li sparge lo shader Salento/Facciata, che conta
    sulle stesse righe."""
    rng = np.random.default_rng(seme)
    L = N // 2                            # una casella: 256 punti, ridotta a 128
    yy, xx = np.mgrid[0:L, 0:L] / L - .5
    foglio = np.zeros((8 * L, 8 * L, 3))
    bordo = np.clip((.49 - np.maximum(np.abs(xx), np.abs(yy))) / .10, 0, 1)      # niente tocca il bordo

    def giu(a, n):
        """Spostata di n punti verso il basso, senza rientrare dall'alto."""
        b = np.roll(a, n, 0)
        b[:n] = a[0]
        return b

    def macchia(pezzi, raggio, lungo, frastaglio):
        """Più chiazze che si fondono, col bordo rotto: positiva dentro."""
        d = np.full((L, L), -1.0)
        for _ in range(pezzi):
            r0 = raggio * rng.uniform(.55, 1)
            x, y = rng.uniform(-.40 + r0, .40 - r0), rng.uniform(-.34 + r0 / lungo, .34 - r0 / lungo)
            d = np.maximum(d, r0 - np.hypot(xx - x, (yy - y) * lungo))
        a, b = rumore(1.35, int(rng.integers(1e6)))[:L, :L], rumore(.85, int(rng.integers(1e6)))[:L, :L]
        return d + frastaglio * (.75 * a + .30 * b) - .25 * (1 - bordo)

    def crepa(d, q, an, passi, spesso, curva, figli):
        verso = an
        for i in range(passi):
            an = verso + (an - verso) * .75 + rng.normal(0, curva)
            q2 = q + L * .019 * np.array((np.cos(an), np.sin(an)))
            d.line([tuple(q), tuple(q2)], fill=255, width=spesso if i < passi * .55 else max(1, spesso - 1))
            q = q2
            if spesso > 1 and rng.random() < figli:
                crepa(d, q, an + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), int(rng.integers(5, 14)), spesso - 1, curva, 0)

    for t in range(64):
        rosso, blu, k = np.zeros((L, L)), np.zeros((L, L)), np.ones((L, L))
        if t < 16:                        # intonaco caduto: a chiazze, con briciole attorno e l'orlo gonfio
            grande = t % 4
            d = macchia((1, 2, 4, 6)[grande], (.13, .20, .17, .13)[grande], rng.uniform(1.1, 1.9), .045)
            rosso = np.clip(d / .010 + .5, 0, 1)
            gonfio = np.exp(-(np.minimum(d, 0) / .07) ** 2)
            for passo in (1, 2, 3, 4):
                gonfio = (gonfio + np.roll(gonfio, passo, 0) + np.roll(gonfio, -passo, 0) + np.roll(gonfio, passo, 1) + np.roll(gonfio, -passo, 1)) / 5
            k += np.clip((gonfio - giu(gonfio, 6)) * .8, -.10, .08) * (1 - rosso)
            k *= 1 - .45 * rosso * (1 - giu(rosso, 6))                                 # ombra dell'orlo in alto
            k *= 1 - .20 * rosso * (1 - np.roll(rosso, 4, 1) * np.roll(rosso, -4, 1))
            k *= 1 + .14 * (1 - rosso) * giu(rosso, 4)                                # orlo rotto in luce sotto
            k *= 1 - .08 * rosso
        elif t < 32:                      # vernice sfogliata: scaglie larghe, col bordo sollevato
            grande = t % 4
            d = macchia((2, 3, 5, 7)[grande], (.24, .20, .16, .12)[grande], rng.uniform(1.0, 1.7), .060)
            blu = np.clip(d / .012 + .5, 0, 1)
            k *= 1 + .09 * np.exp(-((d + .010) / .008) ** 2) - .10 * np.exp(-((d - .008) / .006) ** 2)
            k *= 1 + .035 * blu * rumore(1.0, seme + 700 + t)[:L, :L].clip(-2, 2)
        elif t < 48:                      # crepe
            im = Image.new("L", (L, L), 0)
            d = ImageDraw.Draw(im)
            c = t - 32
            giuso = 1.57
            if c < 7:                     # scende storta, a volte col ramo
                crepa(d, np.array((rng.uniform(.3, .7), .06)) * L, giuso + rng.uniform(-.45, .45), int(rng.integers(26, 44)), 3, .42, .07)
            elif c < 10:                  # a gradini, seguendo i conci sotto
                x, y = rng.uniform(.12, .25), rng.uniform(.10, .2)
                while y < rng.uniform(.6, .9) and x < .88:
                    a = (x + rng.uniform(.02, .13), y + rng.uniform(-.022, .022))
                    b = (a[0] + rng.uniform(-.03, .03), a[1] + rng.uniform(.05, .12))
                    d.line([(x * L, y * L), (a[0] * L, a[1] * L), (b[0] * L, b[1] * L)], fill=255, width=2)
                    x, y = b
                if c % 2:
                    im = im.transpose(Image.FLIP_LEFT_RIGHT)
            elif c < 12:                  # orizzontale, lungo il solaio
                crepa(d, np.array((.06, rng.uniform(.4, .6))) * L, rng.uniform(-.12, .12), 44, 2, .30, .05)
            elif c < 14:                  # due vicine
                for x in (.35, .58):
                    crepa(d, np.array((x + rng.uniform(-.05, .05), rng.uniform(.08, .25))) * L, giuso + rng.uniform(-.3, .3), int(rng.integers(18, 32)), 2, .40, .10)
            else:                         # ragnatela da un punto
                for i in range(6):
                    crepa(d, np.array((.5, .5)) * L, 6.28 * i / 6 + rng.uniform(-.4, .4), int(rng.integers(8, 19)), 2, .32, .15)
            fessura = np.asarray(im) / 255.0
            k = (1 - .50 * fessura) * (1 + .10 * giu(fessura, 2) * (1 - fessura))
        else:                             # macchie d'umido
            c = t - 48
            nuvola = rumore(1.5, seme + 900 + t)[:L, :L]
            fine = rumore(.9, seme + 980 + t)[:L, :L]
            if c < 7:                     # colate: partono insieme in alto e scendono ognuna quanto vuole
                largo = rng.uniform(.18, .36)
                x = np.arange(L) / L - .5
                lung = np.convolve(rng.normal(0, 1, L + 16), np.ones(17) / 4.1, "valid")
                lung = .45 + .16 * lung + .10 * np.convolve(rng.normal(0, 1, L + 4), np.ones(5) / 2.2, "valid")
                forza = np.clip(1 - (np.abs(x) / largo) ** 2, 0, 1) * np.clip(.6 + .3 * lung, .2, 1)
                y = yy + .45
                k = 1 - .26 * forza * np.clip(1 - y / np.clip(lung, .1, .9), 0, 1) ** .8 * np.clip(y / .16, 0, 1) * (1 + .12 * fine)
            else:                         # chiazza di umidità, più scura sul bordo dove si è asciugata
                d = macchia(int(rng.integers(2, 5)), rng.uniform(.20, .28), rng.uniform(.8, 1.4), .07)
                dentro = np.clip(d / .05 + .3, 0, 1)
                k = 1 - dentro * (.10 + .03 * nuvola) - .10 * np.exp(-((d - .012) / .018) ** 2) * np.clip(.7 + .5 * nuvola, 0, 1)
                if c % 3 == 0:            # con le alghe
                    k -= .12 * dentro * np.clip(fine * .6 + .1, 0, 1)
        r, c = divmod(t, 8)
        foglio[r * L:(r + 1) * L, c * L:(c + 1) * L] = np.stack([rosso * (bordo > 0), .8 * (1 + (k - 1) * bordo), blu * (bordo > 0)], -1)
    return foglio


def prato(verde, secco, quota, seme):
    a = np.asarray(Image.open(os.path.join(PH, "coast_sand_rocks_02.jpg")).convert("RGB").resize((N, N), Image.BOX)) / 255.0
    g = a @ np.array((.3, .59, .11))
    k = g / g.mean()
    # l'erba è dove la foto è verde; il resto (terra e sassi) resta, solo più caldo
    erba = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2])) * 14 + .95, 0, 1)
    ciuffi = mescola(np.broadcast_to(verde, a.shape), secco, quota + .30 * rumore(1.1, seme))
    ciuffi = scala(ciuffi, .35 + .65 * k)
    terra = scala(np.broadcast_to(C(150, 136, 104), a.shape), .3 + .7 * k)
    return mescola(terra, ciuffi, erba * .9)


# Specie delle siepi, nell'ordine di SalentoMaterials.Specie (e delle righe di siepe_orlo).
# foglia = (lunghezza, larghezza) in punti; secca = quota di foglie gialle e di buchi coi rami;
# fiori = (tinte, raggio in punti, quanti, soglia: alta = fiori solo in qualche chiazza)
SPECIE = {
    "siepe": dict(verdi=[C(92, 116, 60), C(80, 104, 54), C(106, 128, 70)], foglia=(17, 9), quante=850, secca=.05, seme=241),
    "siepe_alloro": dict(verdi=[C(62, 92, 50), C(72, 102, 56), C(54, 82, 46)], foglia=(25, 11), quante=620, secca=.03, seme=271),
    "siepe_lentisco": dict(verdi=[C(98, 112, 62), C(86, 100, 54), C(116, 122, 72)], foglia=(12, 5.5), quante=1500, secca=.08, seme=281,
                           fiori=([C(176, 44, 36), C(150, 32, 30), C(72, 34, 34)], 2.6, 520, .3)),
    "siepe_rosmarino": dict(verdi=[C(112, 126, 96), C(98, 114, 84), C(130, 142, 112)], foglia=(20, 2.8), quante=1700, secca=.05, seme=291,
                            fiori=([C(134, 142, 206), C(158, 164, 220)], 3.2, 420, 0)),
    "siepe_oleandro": dict(verdi=[C(90, 122, 72), C(104, 134, 84), C(78, 108, 62)], foglia=(28, 6.5), quante=720, secca=.06, seme=261,
                           fiori=([C(226, 120, 150), C(238, 160, 180), C(208, 84, 122)], 7.5, 170, -.1)),
    "siepe_bouganvillea": dict(verdi=[C(88, 114, 58), C(102, 126, 66)], foglia=(16, 9), quante=800, secca=.03, seme=301,
                               fiori=([C(186, 44, 118), C(206, 62, 138), C(162, 34, 104)], 6.0, 1500, -.35)),
    "siepe_gerani": dict(verdi=[C(104, 132, 66), C(90, 118, 58), C(118, 144, 78)], foglia=(12, 13), quante=900, secca=.05, seme=311,
                         fiori=([C(204, 40, 36), C(222, 62, 50), C(226, 116, 130)], 6.5, 330, -.4)),
    "siepe_rada": dict(verdi=[C(116, 128, 66), C(100, 116, 60), C(134, 138, 78)], foglia=(15, 7), quante=700, secca=.42, seme=251),
}


def tinta(c, k=1.0):
    return tuple(int(v) for v in np.clip(np.asarray(c) * k * 255, 0, 255))


def ovunque(x, y, r, disegna, alto=True):
    """Ripete un disegno oltre i bordi, così la texture non ha giunte (alto = False: solo in orizzontale)."""
    for ox in (-N, 0, N):
        for oy in (-N, 0, N) if alto else (0,):
            if -r < x + ox < N + r and (not alto or -r < y + oy < N + r):
                disegna(x + ox, y + oy)


def mazzetto(tele, rng, x, y, base, foglia, alto=True):
    """3-5 foglie dalla punta dello stesso rametto, disegnate su tutte le tele (la seconda, se c'è, è la maschera)."""
    giro, quante = rng.uniform(0, 6.28), int(rng.integers(3, 6))
    for i in range(quante):
        a = giro + 6.28 * i / quante + rng.uniform(-.3, .3)
        l, w = foglia[0] * rng.uniform(.75, 1.2), foglia[1] * rng.uniform(.8, 1.2)
        luce = 1 - .20 * np.sin(a) + rng.uniform(-.10, .10)              # chi guarda in su prende più luce
        dx, dy = np.cos(a), np.sin(a)

        def una(X, Y):
            for lato, k in ((1, 1.12), (-1, .86)):                       # le due metà della foglia
                orlo = [(X + dx * l * t - dy * w * q * lato, Y + dy * l * t + dx * w * q * lato)
                        for t, q in ((.05, 0), (.35, .42), (.72, .40), (1, 0))]
                tele[0].polygon(orlo, fill=tinta(base, luce * k))
                for m in tele[1:]:
                    m.polygon(orlo, fill=255)
        ovunque(x, y, l + 4, una, alto)


def fiore(tele, rng, x, y, c, r, alto=True):
    giro = rng.uniform(0, 6.28)

    def uno(X, Y):
        if r < 4:                                          # bacche e fiorellini: un tondo con la luce sopra
            tele[0].ellipse([X - r, Y - r, X + r, Y + r], fill=tinta(c, .82))
            tele[0].ellipse([X - r * .6, Y - r * .9, X + r * .6, Y + r * .2], fill=tinta(c, 1.15))
        else:
            for i in range(5):
                a = giro + 1.257 * i
                px, py, q = X + r * .75 * np.cos(a), Y + r * .75 * np.sin(a), r * .55
                tele[0].ellipse([px - q, py - q, px + q, py + q], fill=tinta(c, 1 - .12 * np.sin(a)))
            tele[0].ellipse([X - 2, Y - 2, X + 2, Y + 2], fill=tinta(c, .62))
        for m in tele[1:]:
            m.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
    ovunque(x, y, 20, uno, alto)


def siepe(nome):
    """Siepe fitta vista di fronte, 2 m x 2 m: strati di foglie, scure in fondo e chiare davanti."""
    q = SPECIE[nome]
    secca, seme = q["secca"], q["seme"]
    rng = np.random.default_rng(seme)
    im = Image.new("RGB", (N, N), tinta(C(30, 34, 22)))
    d = ImageDraw.Draw(im)
    for _ in range(int(60 + 240 * secca)):                 # rametti
        x, y, a, l = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(-2.4, -.7), rng.uniform(20, 70)
        c = tinta(C(104, 86, 62), rng.uniform(.5, .9))
        ovunque(x, y, 80, lambda X, Y: d.line([(X, Y), (X + l * np.cos(a), Y + l * np.sin(a))], fill=c, width=2))
    buchi = rumore(.95, seme + 1)                          # dove la siepe è rada
    chiazze = rumore(1.2, seme + 2)
    for s in range(4):
        for _ in range(q["quante"]):
            x, y = rng.uniform(0, N), rng.uniform(0, N)
            if buchi[int(y), int(x)] > 3.3 - s * .45 - 2.7 * secca:
                continue
            base = q["verdi"][int(rng.integers(len(q["verdi"])))] * (.46 + .19 * s) * (1 + .07 * chiazze[int(y), int(x)])
            if rng.random() < secca * .5:
                base = C(150, 132, 70) * (.6 + .15 * s)
            mazzetto([d], rng, x, y, base, q["foglia"])
    if "fiori" in q:
        tinte, r, quanti, soglia = q["fiori"]
        for _ in range(quanti):
            x, y = rng.uniform(0, N), rng.uniform(0, N)
            if chiazze[int(y), int(x)] > soglia:           # i fiori stanno a gruppi
                fiore([d], rng, x, y, tinte[int(rng.integers(len(tinte)))] * rng.uniform(.82, 1.05), r * rng.uniform(.8, 1.2))
    return scala(np.asarray(im) / 255.0, 1 + .05 * rumore(1.3, seme + 5))


def siepe_orlo():
    """Ciuffi che spuntano dal bordo delle siepi, ritagliati (alfa): una riga da 25 cm per specie, larga 2 m."""
    A = N // len(SPECIE)                                   # altezza di una riga in punti
    righe = []
    for nome, q in SPECIE.items():
        rng = np.random.default_rng(q["seme"] + 7)
        media = np.mean(q["verdi"], axis=0)
        im, ma = Image.new("RGB", (N, A), tinta(media, .8)), Image.new("L", (N, A), 0)
        tele = [ImageDraw.Draw(im), ImageDraw.Draw(ma)]
        cima = A * np.clip(.48 + .21 * rumore(.7, q["seme"] + 8)[0], .18, .80)       # quanto sale in ogni punto
        for s in range(3):
            for _ in range(int(q["quante"] * .16)):
                x = rng.uniform(0, N)
                y = A - cima[int(x)] * rng.uniform(0, 1) ** .8 * (.8 + .1 * s)
                y = max(y, q["foglia"][0] * 1.1 + 4)                                 # niente tocca la riga di sopra
                secca = rng.random() < q["secca"] * .5
                base = (C(150, 132, 70) if secca else q["verdi"][int(rng.integers(len(q["verdi"])))]) * (.72 + .16 * s)
                mazzetto(tele, rng, x, y, base, q["foglia"], False)
        if "fiori" in q:
            tinte, r, quanti, soglia = q["fiori"]
            for _ in range(int(quanti * .10)):
                x = rng.uniform(0, N)
                y = max(A - cima[int(x)] * rng.uniform(.2, 1), 14)
                fiore(tele, rng, x, y, tinte[int(rng.integers(len(tinte)))] * rng.uniform(.9, 1.05), r * rng.uniform(.8, 1.1), False)
        righe.append(np.dstack([np.asarray(im), np.asarray(ma)]) / 255.0)
    return np.concatenate(righe)


def tenda():
    """Telo delle tende dei negozi, in grigio (il colore lo mette il gioco): 2 m di larghezza, dal muro (in alto) all'orlo.
    Nella metà alta il telo nuovo, nella metà bassa quello vecchio: scolorito dal sole a chiazze, colato e ammuffito."""
    mezzi = []
    for vecchia, seme in ((0, 211), (1, 231)):
        rng = np.random.default_rng(seme)
        t = YY / N                                         # 0 al muro, 1 all'orlo
        trama = 1 + .020 * np.sin(XX * 1.57) * np.sin(YY * 1.57) + .012 * rumore(.2, seme)
        # pieghe larghe del telo teso: luce e ombra che scendono, più forti verso il basso
        onda = sum(rng.uniform(.4, 1) * np.sin(6.283 * k * XX / N + rng.uniform(0, 6.28) + .6 * t) for k in (2, 3, 5))
        k = (.95 + .018 * onda * (.4 + t)) * trama
        for x in (0, N // 2):                              # cuciture ogni metro
            dist = np.abs((XX - x + N / 2) % N - N / 2)
            k *= 1 - .13 * np.exp(-(dist / 1.6) ** 2)
        k *= 1 - .16 * np.exp(-t / .03) - .08 * np.exp(-((t - .82) / .008) ** 2)      # ombra al muro e piega del tubo
        a = np.repeat(k[..., None], 3, axis=2)
        # l'acqua porta lo sporco in basso: colate sottili e l'orlo scuro
        filo = np.roll(rumore(1.0, seme + 3), 0)[:1].repeat(N, 0)
        colate = np.clip(filo * .8 - .3, 0, 1) * np.clip(t * 1.3 - .1, 0, 1)
        a = scala(a, 1 - (.05 + .13 * vecchia) * colate)
        a = scala(a, 1 - (.05 + .09 * vecchia) * np.clip((t - .86) / .14, 0, 1) * np.clip(.7 + .4 * rumore(1.1, seme + 4), 0, 1.3))
        if vecchia:
            a = mescola(a, a * .84 + .13, .55 + .35 * rumore(1.4, seme + 5))             # scolorita
            muffa = np.clip(rumore(.9, seme + 6) * .8 - .9, 0, 1) * np.clip(.2 + t, 0, 1)
            a = a * (1 - .40 * muffa[..., None] * C(150, 140, 190))
            a = a * C(255, 250, 238)
        mezzi.append(a)
    return np.concatenate(mezzi)


def lastre(altezze, lunghe, tinta, varia, seme, N=1024, metri=6.25, storto=1.6):
    """File di lastre o conci, ognuno col suo tono; altezze e lunghezze in metri. Le file si chiudono sul bordo.
    Dà colore, centimetri dal bordo e un numero a caso 0..1 per ogni pezzo."""
    rng, rng2 = np.random.default_rng(seme), np.random.default_rng(seme + 1000)
    ppm = N / metri

    def divide(estremi):
        """Taglia N punti in pezzi di misura a caso, senza avanzi."""
        a, b = estremi
        pezzi = []
        while sum(pezzi) < metri:
            pezzi.append(rng.uniform(a, b))
        return np.concatenate([[0], np.cumsum(pezzi) / sum(pezzi) * N])

    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    y = (yy + storto * rumore(1.5, seme + 1, N)) % N         # bordi non tirati col righello
    x = xx + storto * rumore(1.5, seme + 2, N)
    ty = divide(altezze)
    riga = np.clip(np.searchsorted(ty, y, side="right") - 1, 0, len(ty) - 2)
    bordo = np.minimum(y - ty[riga], ty[riga + 1] - y)
    tono, sorte = np.zeros((N, N, 3)), np.zeros((N, N))
    for r in range(len(ty) - 1):
        m = riga == r
        tx = divide(lunghe)
        xr = (x[m] + rng.uniform(0, N)) % N
        c = np.clip(np.searchsorted(tx, xr, side="right") - 1, 0, len(tx) - 2)
        bordo[m] = np.minimum(bordo[m], np.minimum(xr - tx[c], tx[c + 1] - xr))
        k = rng.uniform(1 - 1.7 * varia, 1 + 1.7 * varia, (len(tx) - 1, 1)) \
            * (1 + rng.uniform(-varia, varia, (len(tx) - 1, 1)) * np.array((.35, 0, -.6)))        # più calda o più grigia
        tono[m] = (tinta * k)[c]
        sorte[m] = rng2.random(len(tx) - 1)[c]
    d = bordo / ppm * 100 + .25 * rumore(.8, seme + 3, N)          # centimetri dal bordo della lastra
    return tono, d, sorte


def chianche():
    """Chianche del centro storico: calcare chiaro e caldo consumato dal passaggio, file larghe e strette."""
    N = 1024
    a, d, _ = lastre((.34, .62), (.45, 1.25), C(196, 186, 164), .045, 81)
    a = scala(a, 1 + .045 * rumore(1.1, 85, N) + .025 * rumore(.3, 86, N))
    a = scala(a, .90 + .12 * np.clip(d / 9, 0, 1))                 # il centro della lastra è lucido, il bordo sporco
    a = mescola(a, C(150, 138, 114), np.clip(rumore(1.0, 87, N) * .5 - .75, 0, 1) * .6)
    a = scala(a, 1 - .22 * np.clip(rumore(.6, 88, N) - 2.2, 0, 1))  # buchini del calcare
    return mescola(np.broadcast_to(C(112, 100, 80), a.shape), a, (d - .5) / 1.1)


def pietra(tinta, varia, sporco, erosa, seme):
    """Muro in conci di pietra leccese: file da 25-30 cm e giunti sottili di calce. 4 m, ripetibile.
    sporco: patina nera che cola dalla pioggia; erosa: quota di conci mangiati dal vento ad alveoli."""
    a, d, sorte = lastre((.25, .31), (.38, .78), tinta, varia, seme, N, 4.0, .35)
    a = scala(a, 1 + .030 * rumore(1.2, seme + 5) + .030 * rumore(.4, seme + 6))
    segni = np.roll(rumore(0, seme + 7), 1, 0) + rumore(0, seme + 7) + np.roll(rumore(0, seme + 7), 1, 1)
    a = scala(a, 1 + .010 * segni)                                              # tagliata con l'ascia
    a = scala(a, 1 - .16 * np.clip(rumore(.7, seme + 8) - 1.9, 0, 1))           # buchini
    # alveoli: buchi fitti col fondo in ombra, che lasciano sano il bordo del concio
    mangiato = np.clip((erosa - sorte) * 12, 0, 1) * np.clip((d - 2.5) / 4, 0, 1) * np.clip(.8 + .6 * rumore(1.0, seme + 9), 0, 1)
    buchi = rumore(.9, seme + 10) - rumore(1.6, seme + 11) * .4
    a = scala(a, 1 - mangiato * (.04 + .17 * np.clip(buchi - .2, 0, 1)))
    # patina: larga e a colature strette, più forte sotto i giunti
    cola = np.zeros((N, N))
    righe = rumore(.8, seme + 12)
    for k in range(-24, 25, 3):
        cola += np.roll(righe, k, 0) / 17
    nero = .12 * rumore(1.3, seme + 13) + .9 * cola + .16 * (sorte - .5) + .12 * rumore(.6, seme + 14)
    a = mescola(a, a * np.array((.54, .55, .58)), np.clip(sporco * (1 + nero), 0, .8))
    giunto = np.clip(1.2 - d / .9, 0, 1)
    a = scala(a, 1 - .26 * giunto)
    luce = np.clip(1 - np.abs(d - 1.8) / 1.2, 0, 1) * (1 - giunto)
    a = scala(a, 1 + .05 * luce)                                                 # spigolo smussato
    a = a / a.reshape(-1, 3).mean(axis=0)
    return tinta * a ** np.array((.88, 1.0, 1.15))                               # dov'è scura è più calda, non verde


def marciapiede():
    """Mattonelle di cemento da 40 cm dei quartieri: grigio caldo, poco diverse fra loro, senza macchie riconoscibili."""
    N = 1024
    n = 16
    rng = np.random.default_rng(91)
    l = N // n
    k = np.kron(rng.uniform(.96, 1.04, (n, n)), np.ones((l, l)))
    yy, xx = np.mgrid[0:N, 0:N] % l
    d = np.minimum(np.minimum(xx, l - 1 - xx), np.minimum(yy, l - 1 - yy)) + .5 * rumore(.6, 92, N)
    a = scala(np.ones((N, N, 3)) * C(172, 167, 156), k * (1 + .035 * rumore(1.1, 93, N) + .05 * rumore(0, 94, N)))
    return mescola(np.broadcast_to(C(118, 112, 101), a.shape), a, (d - .6) / 1.8)


def sassi(quanti, seme):
    """Pietre spigolose fitte, quanti x quanti: (quale pietra, punti dalla fuga, dx, dy dal centro), ripetibile."""
    rng = np.random.default_rng(seme)
    n = quanti
    P = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + rng.uniform(0, 1, (n, n, 2))) / n * N
    gy, gx = (YY * n / N).astype(int), (XX * n / N).astype(int)
    d1 = np.full((N, N), 1e9)
    d2, chi, sx, sy = d1.copy(), np.zeros((N, N), int), d1 * 0, d1 * 0
    for oy in (-2, -1, 0, 1, 2):
        for ox in (-2, -1, 0, 1, 2):
            iy, ix = (gy + oy) % n, (gx + ox) % n
            q = P[iy, ix]
            dx, dy = (XX - q[..., 0] + N / 2) % N - N / 2, (YY - q[..., 1] + N / 2) % N - N / 2
            d = np.hypot(dx, dy)
            m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d))
            chi, sx, sy, d1 = np.where(m, iy * n + ix, chi), np.where(m, dx, sx), np.where(m, dy, sy), np.minimum(d1, d)
    return chi, d2 - d1, sx / N * n, sy / N * n


def pietrisco():
    """Breccia di calcare dei binari e delle banchine: ogni pezzo ha la sua faccia, girata verso una parte diversa."""
    rng = np.random.default_rng(101)
    tinte = np.array([C(166, 158, 143), C(150, 143, 131), C(178, 168, 150), C(138, 132, 122), C(160, 146, 124)])
    chi, fuga, sx, sy = sassi(44, 102)
    n = 44 * 44
    faccia = rng.uniform(.80, 1.10, n)[chi] + rng.uniform(-.22, .22, n)[chi] * sx + rng.uniform(-.22, .22, n)[chi] * sy
    a = scala(tinte[rng.integers(0, 5, n)][chi], faccia)
    return mescola(np.broadcast_to(C(92, 84, 72), a.shape), a, fuga / 3.5 + .1)


def sterrato():
    """Strada bianca di campagna: terra battuta chiara, polvere e breccia affondata qua e là."""
    rng = np.random.default_rng(111)
    a = mescola(np.broadcast_to(C(184, 156, 120), (N, N, 3)), C(162, 128, 92), .45 + .16 * rumore(1.0, 112))
    a = scala(a, 1 + .035 * rumore(.6, 113) + .05 * rumore(0, 114))
    ghiaia = rumore(.9, 117)              # dove la breccia affiora di più
    for quanti, seme in ((64, 115), (34, 116)):
        chi, fuga, sx, sy = sassi(quanti, seme)
        n = quanti * quanti
        c = scala(C(186, 168, 138) * rng.uniform(.80, 1.04, (n, 1))[chi], 1 - .20 * sy - .10 * sx)
        dentro = np.clip((.42 - np.hypot(sx, sy)) * 6, 0, 1) * np.clip(fuga / 2, 0, 1)
        a = scala(a, 1 - .16 * (rng.random(n) < .35)[chi] * np.clip((.60 - np.hypot(sx, sy)) * 5, 0, 1) * (1 - dentro))
        a = mescola(a, c, dentro * np.clip(rng.uniform(-.9, .9, n)[chi] + .35 * ghiaia, 0, .8))
    return a


def guaina():
    """Tetto impermeabilizzato: teli di guaina ardesiata da un metro scarso, sormontati, scoloriti dal sole."""
    rng = np.random.default_rng(121)
    l = N / 3
    t = (XX // l).astype(int)
    x = XX - t * l + 1.2 * rumore(1.2, 122)
    a = scala(np.ones((N, N, 3)) * C(124, 121, 115), np.array((1.0, .95, 1.04))[t] * (1 + .045 * rumore(1.1, 123) + .07 * rumore(0, 124)))
    y = (YY - np.array((60, 250, 400))[t] + 1.2 * rumore(1.2, 125)) % N        # giunta in testa a ogni telo
    d = np.minimum(np.minimum(np.abs(x), np.abs(l - x)), np.minimum(y, N - y))
    a = scala(a, 1 - .38 * np.clip(1.4 - d / 2.5, 0, 1))
    a = scala(a, 1 + .07 * np.clip(1 - np.abs(x - 14) / 9, 0, 1))              # il sormonto prende luce
    return mescola(a, C(168, 160, 144), np.clip(rumore(1.2, 126) * .4 - .35, 0, 1) * .6)      # polvere


def tufo():
    """La foto di prima, senza le poche pietre arancioni che facevano vedere la ripetizione."""
    a = np.asarray(Image.open(os.path.join(PH, "yellow_stone_wall.jpg")).convert("RGB").resize((N, N), Image.BOX)) / 255.0
    lum = a.mean(axis=2, keepdims=True)
    tinta = a / np.maximum(lum, .02)
    media = tinta.reshape(-1, 3).mean(axis=0)
    a = lum * (media + (tinta - media) * .35)
    chiaro = lum.mean() + 1.0 * lum.std()
    a = np.where(lum > chiaro, a / lum * (chiaro + (lum - chiaro) * .6), a)     # anche le più chiare spiccavano
    return a * (np.array((.710, .600, .430)) / a.reshape(-1, 3).mean(axis=0))


CALCARE = [C(206, 198, 178), C(190, 182, 164), C(216, 207, 184), C(180, 174, 158), C(206, 192, 162)]
DORATO = [C(210, 184, 138), C(196, 170, 124), C(218, 196, 152), C(188, 164, 124), C(204, 188, 156)]
VECCHIO = [C(172, 166, 148), C(156, 150, 134), C(182, 174, 152), C(146, 142, 130), C(174, 160, 132)]
TERRA = [C(192, 126, 90), C(186, 116, 80), C(200, 140, 102), C(178, 108, 76), C(196, 146, 110), C(188, 120, 84)]
NUOVI = [C(196, 112, 74), C(190, 106, 70), C(202, 120, 80), C(186, 102, 68)]
SCOLORITI = [C(182, 138, 104), C(170, 120, 90), C(192, 156, 122), C(158, 110, 84), C(186, 148, 118), C(168, 132, 106)]

# nome -> (disegno, forza del rilievo come in Tools/normal_map.py; 0 = senza)
TUTTE = {
    "asfalto": (lambda: asfalto(C(98, 97, 95), .13, 11), 1.5),
    "asfalto_nuovo": (lambda: asfalto(C(74, 74, 75), .11, 31), 1.5),
    "asfalto_rattoppato": (lambda: asfalto(C(106, 104, 100), .14, 51), 1.5),
    "asfalto_difetti": (lambda: difetti(71), 0),
    "muro_difetti": (lambda: difetti_muro(201), 0),
    "muretto": (lambda: muretto(CALCARE, .25, 0, 3), 3.0),
    "muretto_dorato": (lambda: muretto(DORATO, .15, 0, 23), 3.0),
    "muretto_vecchio": (lambda: muretto(VECCHIO, .65, 1.0, 43), 3.0),
    "coppi_tetto": (lambda: coppi(TERRA, .25, .35, 5), 2.5),
    "coppi_nuovi": (lambda: coppi(NUOVI, 0, .12, 25), 2.5),
    "coppi_vecchi": (lambda: coppi(SCOLORITI, .55, .28, 45), 2.5),
    "basolato": (chianche, 3.0),
    "lastrico": (marciapiede, 2.0),
    "tufo": (tufo, 2.5),
    "pietra_leccese": (lambda: pietra(C(226, 190, 128), .035, .04, 0, 131), 2.5),
    "pietra_chiara": (lambda: pietra(C(230, 207, 162), .025, .03, 0, 151), 2.5),
    "pietra_vecchia": (lambda: pietra(C(200, 170, 120), .040, .20, .22, 171), 2.5),
    "pietrisco": (pietrisco, 2.5),
    "sterrato": (sterrato, 1.5),
    "guaina": (guaina, 1.5),
    **{nome: (lambda nome=nome: siepe(nome), 2.5) for nome in SPECIE},
    "siepe_orlo": (siepe_orlo, 0),
    "tenda": (tenda, 0),
    "prato": (lambda: prato(C(118, 128, 68), C(178, 162, 102), .45, 21), 0),
    "prato_verde": (lambda: prato(C(98, 122, 58), C(150, 152, 84), .25, 22), 0),
    "prato_secco": (lambda: prato(C(150, 142, 82), C(196, 176, 116), .70, 23), 0),
}


def normali(img, forza):
    """Come Tools/normal_map.py (che gira solo in Blender): scuro = incavato; righe dall'alto, quindi dy cambia segno."""
    alt = img @ np.array((.3, .59, .11))
    for _ in range(2):
        alt = (alt + np.roll(alt, 1, 0) + np.roll(alt, -1, 0) + np.roll(alt, 1, 1) + np.roll(alt, -1, 1)) / 5
    dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * .5 * forza
    dy = (np.roll(alt, 1, 0) - np.roll(alt, -1, 0)) * .5 * forza
    n = np.stack([-dx, -dy, np.ones_like(alt)], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def meta(png, modello):
    """.meta copiato da una texture dello stesso tipo, con un guid suo (sempre lo stesso per lo stesso nome)."""
    if os.path.exists(png + ".meta"):
        return
    testo = open(os.path.join(TEX, modello + ".png.meta"), encoding="utf-8").read()
    guid = "%032x" % random.Random(os.path.basename(png)).getrandbits(128)
    with open(png + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub(r"guid: [0-9a-f]+", "guid: " + guid, testo, count=1))


def fai(nome, out):
    disegna, forza = TUTTE[nome]
    im = Image.fromarray((np.clip(disegna(), 0, 1) * 255).round().astype("uint8"))
    # un canale alla volta: coi ritagli PIL annerirebbe il colore sotto il trasparente, e da lontano si vedrebbe l'alone
    im = Image.merge(im.mode, [c.resize((im.width // 2, im.height // 2), Image.BOX) for c in im.split()])
    png = os.path.join(out, nome + ".png")
    im.save(png)
    meta(png, "segnali_terra" if nome == "siepe_orlo" else "muretto")
    if forza:
        n = normali(np.asarray(im) / 255.0, forza)
        Image.fromarray((n * 255).round().astype("uint8")).save(png[:-4] + "_n.png")
        meta(png[:-4] + "_n.png", "muretto_n")
    return nome


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else TEX
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        for nome in pool.map(fai, TUTTE, [out] * len(TUTTE)):
            print("texture:", nome)


if __name__ == "__main__":
    main()
