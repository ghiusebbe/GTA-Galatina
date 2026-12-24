"""Immagini della HUD: la cornice del radar, le lettere scolpite nel tufo, le icone delle armi.

  python3 Tools/genera_hud.py tamburello   Hud/tamburello.png: l'anello del tamburello, ricomposto dal logo del gioco
  python3 Tools/genera_hud.py scritte      Hud/scritte.png e scritte.json: le lettere di SalentoTufo.ttf col rilievo del logo
  python3 Tools/genera_hud.py armi         Hud/arma_<id>.png, dalle foto dei modelli in Tools/sorgenti/hud/armi (Tools/icone_armi.py)
  python3 Tools/genera_hud.py pezzi        Hud/quadrante.png, quadrante_nodi.png, lancetta.png, spia.png, freccia.png, velo.png
  python3 Tools/genera_hud.py cornice      Hud/cornice.png, sonaglio.png, nastro.png: la cornice dei menu, col legno del tamburello
  python3 Tools/genera_hud.py tasti        Hud/tasti.png: pulsanti dei pad, mouse e frecce, da Tools/sorgenti/hud/tasti
  python3 Tools/genera_hud.py motivi       Hud/motivi.png: la pelle del tamburello e le figure di missione fallita e compiuta, da Tools/sorgenti/hud/motivi
  python3 Tools/genera_hud.py ruota [6]    Hud/ruota_4.png ... ruota_8.png: la ruota delle armi (6) e della radio (i loghi: Tools/stemmi_radio.py)
  python3 Tools/genera_hud.py colpi        Hud/colpo.png e dolore.png: da che parte arrivano i colpi, il rosso ai bordi dello schermo
  python3 Tools/genera_hud.py tutto        i primi nove
  python3 Tools/genera_hud.py pugno <foto.png>   colora la foto del pugno, che è di gesso, e la mette fra le altre

Niente disegni inventati: anello, sonagli e nastri sono quelli del logo, srotolati attorno al centro e ripetuti; le armi
sono modelli 3D di altri (crediti in Resources/Salento/Hud/LEGGIMI.md). Serve: pip install numpy pillow scipy fonttools
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

QUI = os.path.dirname(os.path.abspath(__file__))
HUD = os.path.join(QUI, "..", "Assets", "Salento", "Resources", "Salento", "Hud")

# ---------------------------------------------------------------- tamburello

LOGO = os.path.join(HUD, "logo_salento_stories.png")
CX, CY, R = 509.13, 331.88, 287.99       # il cerchio del legno sul logo (misurato coi minimi quadrati)
R0, R1, PASSO = R - 75, R + 55, 0.5      # la fascia srotolata: dentro, fuori, pixel per riga
GIRO = 2880                              # colonne per un giro intero; la colonna 0 è in basso


def srotola(fondo=R0):
    im = np.asarray(Image.open(LOGO).convert("RGBA"), np.float32) / 255
    im = im.copy()
    # l'alone verde rimasto dal ritaglio del logo
    im[..., 1] = np.minimum(im[..., 1], np.maximum(im[..., 0], im[..., 2]) * np.where(im[..., :3].max(-1) < 0.35, 0.9, 1.0))
    im[..., :3] *= im[..., 3:]
    t = np.pi + np.arange(GIRO) * 2 * np.pi / GIRO
    r = np.arange(R1, fondo, -PASSO)
    T, RR = np.meshgrid(t, r)
    c = [CY - RR * np.cos(T), CX + RR * np.sin(T)]
    return np.stack([nd.map_coordinates(im[..., k], c, order=1, cval=0) for k in range(4)], -1)


def anello(lato, sonagli, sottile=1.0, ruotato=False, nastri=(-22.5, 67.5)):
    """Il cerchio del tamburello ricomposto. sottile: quanto resta dello spessore (sonagli più piccoli); ruotato: in alto c'è il legno
    e non un sonaglio; nastri: a quanti gradi dall'alto stanno i due del logo. Restituisce l'immagine e dove finisce il legno, dentro."""
    p = srotola()
    campata = round(GIRO / sottile / sonagli)
    tutto = campata * sonagli
    sf = 12                                                   # colonne di sfumatura fra un pezzo e l'altro
    piatto = p[:, 1068:1284].copy()                           # un sonaglio col suo legno, senza nastri
    piatto[int((R1 - (R - 46)) / PASSO):, [i for i in range(216) if abs(i - 112) > 66]] = 0   # sotto il legno resta solo il sonaglio

    def attacca(a, b):
        w = np.linspace(0, 1, sf)[None, :, None]
        return np.concatenate([a[:, :-sf], a[:, -sf:] * (1 - w) + b[:, :sf] * w, b[:, sf:]], 1)

    # il legno fra due sonagli: le strisce pulite ai due lati, allungate lungo la venatura
    def allunga(a, b, n):
        c = np.linspace(a, b, n)
        i = np.floor(c).astype(int)
        return piatto[:, i] * (1 - (c - i))[None, :, None] + piatto[:, i + 1] * (c - i)[None, :, None]

    manca = campata + 2 * sf - piatto.shape[1]
    mezzo = (manca + 40) // 2
    dx, sx = allunga(11, 4, mezzo), allunga(4, 11, manca + 40 - mezzo)
    w = np.linspace(0, 1, 40)[None, :, None]
    legno = np.concatenate([dx[:, :-40], dx[:, -40:] * (1 - w) + sx[:, :40] * w, sx[:, 40:]], 1)
    modulo = attacca(piatto, legno)                           # lungo campata + sf: la coda sfuma nel modulo dopo
    w = np.linspace(0, 1, sf)[None, :, None]
    testa = modulo[:, campata:campata + sf] * (1 - w) + modulo[:, :sf] * w
    modulo = np.concatenate([testa, modulo[:, sf:campata]], 1)
    giro = np.tile(modulo, (1, sonagli, 1))
    centro = 1180 - 1068                                      # il centro del sonaglio dentro il modulo
    giro = np.roll(giro, tutto // 2 - centro + (campata // 2 if ruotato else 0), 1)      # un sonaglio esatto in alto

    # i due nastri del logo, fra un sonaglio e l'altro, in alto a sinistra e in alto a destra
    for a, b, gradi in ((1268, 1342, nastri[0]), (1004, 1074, nastri[1])):
        n = p[:, a:b]
        k = int(tutto / 2 + gradi / 360 * tutto - (b - a) / 2)
        w = np.minimum(1, np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / 8)[None, :, None]
        giro[:, k:k + b - a] = giro[:, k:k + b - a] * (1 - w) + n * w

    # di nuovo in tondo, disegnato grande il doppio e rimpicciolito
    n = lato * 2
    k = (R1 - 3) / (n / 2)
    y, x = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    rr = R1 - (R1 - np.hypot(x, y) * k) / sottile
    col = ((np.arctan2(x, -y) - np.pi) % (2 * np.pi)) / (2 * np.pi) * tutto
    righe = (R1 - rr) / PASSO
    e = np.stack([nd.map_coordinates(giro[..., c], [righe, col], order=1, mode="grid-wrap") for c in range(4)], -1)
    e[(rr > R1 - 1) | (rr < R0 + 1)] = 0
    e = e.reshape(lato, 2, lato, 2, 4).mean((1, 3))
    isole, _ = nd.label(e[..., 3] > 0.02)                     # via i puntini staccati
    e[isole != np.bincount(isole[isole > 0]).argmax()] = 0
    return e, (R1 - (R1 - R + 40) * sottile) / (R1 - 3)


def tamburello(lato=768):
    e, dentro = anello(lato, 8)
    a = e[..., 3:]
    fuori = np.concatenate([np.where(a > 1e-4, e[..., :3] / np.maximum(a, 1e-4), 0.08), a], -1)
    Image.fromarray((np.clip(fuori, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, "tamburello.png"))      # dentro ci va la mappa
    print(f"tamburello.png {lato}x{lato}; la mappa arriva a {dentro:.3f} del raggio dell'immagine")


# ---------------------------------------------------------------- cornice dei menu

FASCIA = (84, 195)                       # le righe del legno nella striscia srotolata, coi suoi due bordi scuri
SPESSO, ANGOLO, TRATTO = 62, 80, 192     # la cornice: spessore del legno, raggio di fuori, lato di mezzo (che il gioco allunga)


def salva_pezzo(e, nome):
    """Da colore già moltiplicato per la trasparenza a PNG normale."""
    a = e[..., 3:]
    e = np.concatenate([np.where(a > 1e-4, e[..., :3] / np.maximum(a, 1e-4), 0.08), a], -1)
    Image.fromarray((np.clip(e, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, nome + ".png"), optimize=True)


def cornice():
    """Il legno del tamburello raddrizzato e piegato attorno a un rettangolo: angoli tondi, da disegnare in nove pezzi. A parte un
    sonaglio e un nastro, che il gioco ci mette sopra."""
    p = srotola()
    k = SPESSO / (FASCIA[1] - FASCIA[0])                      # pixel della cornice per riga della striscia
    # il legno ai due lati del sonaglio, allungato lungo la venatura: così cornice e sonaglio combaciano
    w = 0.5 - 0.5 * np.cos(np.arange(600) * 2 * np.pi / 600)
    a, b = p[:, 1072:1080].mean(1), p[:, 1272:1280].mean(1)
    lungo = a[:, None] * (1 - w)[None, :, None] + b[:, None] * w[None, :, None]
    s = 2
    n = (2 * ANGOLO + TRATTO) * s
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / s
    lato = n / s
    # quanto si è dentro il rettangolo ad angoli tondi, e quanto si è avanti lungo il suo bordo
    qx, qy = np.abs(x - lato / 2) - (lato / 2 - ANGOLO), np.abs(y - lato / 2) - (lato / 2 - ANGOLO)
    dentro = ANGOLO - np.where((qx > 0) & (qy > 0), np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)), np.maximum(qx, qy))
    avanti = np.where(qy > qx, x, y) + np.where((qx > 0) & (qy > 0), np.arctan2(np.minimum(qx, qy), np.maximum(np.maximum(qx, qy), 1e-3)) * 10, 0)
    righe = FASCIA[0] + 1 + dentro / k * (1 - 2 / (FASCIA[1] - FASCIA[0]))
    e = np.stack([nd.map_coordinates(lungo[..., c], [righe, avanti / k], order=1, mode="grid-wrap") for c in range(4)], -1)
    fine = np.clip(np.minimum(dentro, SPESSO - dentro) * 2, 0, 1)[..., None]      # orlo netto: quello del ritaglio è frastagliato
    e = np.concatenate([e[..., :3] * fine, np.where(fine > 0, fine, 0)], -1)
    salva_pezzo(e.reshape(n // s, s, n // s, s, 4).mean((1, 3)), "cornice")

    def pezzo(a, nome, sfuma):
        w = np.clip(np.minimum(np.arange(a.shape[1]), np.arange(a.shape[1])[::-1]) / sfuma, 0.006, 1)[None, :, None]   # mai zero: il bordo terrebbe un colore scuro
        a = a * w
        h, l = round(a.shape[0] * k), round(a.shape[1] * k)
        a = np.stack([np.asarray(Image.fromarray(a[..., c].astype(np.float32)).resize((l, h), Image.LANCZOS)) for c in range(4)], -1)
        salva_pezzo(a, nome)
        print(f"{nome}.png {l}x{h}, il legno comincia a {FASCIA[0] * k:.0f}")

    piatto = p[:, 1068:1284].copy()
    piatto[int((R1 - (R - 46)) / PASSO):, [i for i in range(216) if abs(i - 112) > 66]] = 0
    isole, _ = nd.label(piatto[..., 3] > 0.02)                # via i puntini staccati
    piatto[isole != np.bincount(isole[isole > 0]).argmax()] = 0
    pezzo(piatto[:, 4:220], "sonaglio", 12)
    # il nastro da solo: il rosso, i buchi che racchiude e il suo contorno scuro
    q = srotola(R - 150)[:, 1200:1350]
    rosso = (q[..., 0] > 0.28) & (q[..., 0] > 1.75 * q[..., 1]) & (q[..., 1] < 1.35 * q[..., 2])
    isole, _ = nd.label(nd.binary_closing(np.pad(nd.binary_opening(rosso), 12), iterations=9)[12:-12, 12:-12])
    rosso = nd.binary_fill_holes(isole == np.bincount(isole[isole > 0]).argmax())
    dist = nd.distance_transform_edt(~rosso)
    m = np.clip(7 - dist, 0, 1)[..., None]
    scuro = np.where((dist > 2.5)[..., None], np.array([0.10, 0.045, 0.03]), q[..., :3])
    col = np.nonzero(m.max((0, 2)))[0]
    pezzo(np.concatenate([scuro * m, m], -1)[:, col[0]:col[-1] + 1], "nastro", 1)
    print(f"cornice.png {n // s}x{n // s}")


# ---------------------------------------------------------------- lettere scolpite

CORPO = 132            # pixel per em nel foglio
CONTORNO = 7           # quanto esce il bordo nero, in pixel del foglio
SOPRA = 3              # il foglio si calcola tre volte più grande


def rilievo(m, corpo):
    """Lettera chiara (da tingere) dal suo stampo: smusso con la luce da in alto a sinistra, chiara sopra e più scura sotto."""
    d = nd.distance_transform_edt(m > 0.5) - nd.distance_transform_edt(m <= 0.5)
    d = nd.gaussian_filter(d, corpo * 0.015)                   # senza, i bordi in diagonale vengono a scalini
    smusso = corpo * 0.036
    h = np.clip(d / smusso, 0, 1)
    h = nd.gaussian_filter(h, corpo * 0.004)
    gy, gx = np.gradient(h * smusso)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    luce = (gx * 0.45 + gy * 0.80 + 0.42) * nz / 0.42          # 1 sul piano
    return np.clip(luce, 0.50, 1.55)


def scritte(ttf=None, dove=HUD):
    from fontTools.ttLib import TTFont
    ttf = ttf or os.path.join(HUD, "SalentoTufo.ttf")
    f = TTFont(ttf)
    cmap, em = f.getBestCmap(), f["head"].unitsPerEm
    c0 = CORPO * SOPRA
    font = ImageFont.truetype(ttf, c0, layout_engine=ImageFont.Layout.BASIC)
    alto = 700 / em
    bordo = CONTORNO + 2
    fette = []
    seme = np.random.default_rng(7)
    grana = nd.gaussian_filter(seme.normal(size=(c0 * 2, c0 * 2)), 2.2)
    grana /= grana.std()
    macchie = nd.gaussian_filter(seme.normal(size=(c0 * 2, c0 * 2)), 26)
    macchie /= macchie.std()
    onda = np.interp(np.arange(c0 * 2), np.linspace(0, c0 * 2, 26), seme.uniform(-1, 1, 26))
    for cod in sorted(cmap):
        ch = chr(cod)
        x0, y0, x1, y1 = font.getbbox(ch, anchor="ls")
        largo = f["hmtx"][cmap[cod]][0] / em
        if x1 <= x0 or not ch.strip():
            fette.append((ch, largo, None, 0, 0))
            continue
        b = bordo * SOPRA
        w = -(-(x1 - x0 + 2 * b) // SOPRA) * SOPRA
        h = -(-(y1 - y0 + 2 * b) // SOPRA) * SOPRA
        st = Image.new("L", (w, h))
        ImageDraw.Draw(st).text((b - x0, b - y0), ch, font=font, fill=255, anchor="ls")
        m = np.asarray(st, np.float32) / 255
        yy = (np.arange(h) - (b - y0)) / -c0 / alto            # 0 al piede, 1 in cima alla maiuscola
        yy = np.repeat(yy[:, None], w, 1)
        taglio = 0.47 + 0.030 * onda[(np.arange(w) + cod * 37) % len(onda)][None, :]
        tono = 0.80 + 0.13 * np.clip(yy, 0, 1.2) + 0.085 / (1 + np.exp(-(yy - taglio) * 60))
        ty, tx = (cod * 53) % (c0 // 2), (cod * 97) % (c0 // 2)
        g, mc = grana[ty:ty + h, tx:tx + w], macchie[ty:ty + h, tx:tx + w]
        v = rilievo(m, c0) * tono * (1 + 0.018 * g + 0.028 * mc)
        nero = np.clip((CONTORNO * SOPRA + 0.5 - nd.distance_transform_edt(m < 0.5)), 0, 1)
        rid = lambda q: q.reshape(h // SOPRA, SOPRA, w // SOPRA, SOPRA).mean((1, 3))
        am = rid(m)
        vv = rid(np.clip(v, 0, 1.0) * m) / np.maximum(am, 1e-3)
        # canali: rosso = luce della lettera, verde = lettera, blu = contorno
        fette.append((ch, largo, np.stack([np.where(am > 0, vv, 0.7), am, rid(nero)], -1), (x0 - b) / c0, (-y0 + b) / c0))

    lato, pos, x, y, riga = 1024, {}, 1, 1, 0
    for ch, _, im, _, _ in sorted((q for q in fette if q[2] is not None), key=lambda q: -q[2].shape[0]):
        h, w = im.shape[:2]
        if x + w + 1 > lato: x, y, riga = 1, y + riga + 1, 0
        pos[ch] = (x, y); x += w + 1; riga = max(riga, h)
    alta = 256
    while alta < y + riga + 1: alta += 128
    # due fogli affiancati in altezza: sopra il contorno, sotto la lettera
    tela = np.zeros((alta * 2, lato, 4), np.float32)
    tela[..., :3] = 1
    voci = []
    for ch, largo, im, sx, sy in fette:
        v = {"c": ord(ch), "a": round(largo, 4)}
        if im is not None:
            (px, py), (h, w) = pos[ch], im.shape[:2]
            tela[py:py + h, px:px + w, 3] = im[..., 2]
            tela[alta + py:alta + py + h, px:px + w, :3] = im[..., :1]
            tela[alta + py:alta + py + h, px:px + w, 3] = im[..., 1]
            v.update(x=px, y=py, w=w, h=h, sx=round(sx, 4), sy=round(sy, 4))
        voci.append(v)
    Image.fromarray((np.clip(tela, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(dove, "scritte.png"), optimize=True)
    from genera_carattere import COPPIE
    coppie = []
    for (a, b), v in COPPIE.items():
        for p in sorted({a, a.lower()}):
            for q in sorted({b, b.lower()}):
                if ord(p) in cmap and ord(q) in cmap and v: coppie.append({"c": p + q, "v": round((v if p.isupper() else v * .86) / em, 4)})
    json.dump({"corpo": CORPO, "alto": alto, "larga": lato, "alta": alta, "contorno": CONTORNO / CORPO, "lettere": voci, "coppie": coppie},
              open(os.path.join(dove, "scritte.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, separators=(",", ":"))
    print(f"scritte.png {lato}x{alta * 2}, {len(voci)} caratteri, {len(coppie)} coppie")


# ---------------------------------------------------------------- quadrante e pezzi piccoli

NERO, PANNA, ROSSO = (14, 9, 6, 255), (250, 240, 218), (232, 66, 46, 255)
RAGGIO, LATO = 132, 276                  # il quadrante a 1080 righe: raggio e lato dell'immagine (qui raddoppiati)


def _scritta(im, testo, cx, y, cap, colore):
    """Le lettere di scritte.png su un'immagine, centrate in cx, col piede in y: come fa Hud.Scritta nel gioco."""
    with open(os.path.join(HUD, "scritte.json"), encoding="utf-8") as f: m = json.load(f)
    foglio, let = Image.open(os.path.join(HUD, "scritte.png")).convert("RGBA"), {chr(l["c"]): l for l in m["lettere"]}
    em = cap / m["alto"]
    x0 = cx - sum(let[c]["a"] for c in testo) * em / 2
    for giro, tinta in enumerate((NERO[:3], colore)):
        x = x0
        for c in testo:
            l = let[c]
            g = np.asarray(foglio.crop((l["x"], l["y"] + giro * m["alta"], l["x"] + l["w"], l["y"] + giro * m["alta"] + l["h"])), np.float32).copy()
            g[..., :3] *= np.array(tinta) / 255
            k = em / m["corpo"]
            g = Image.fromarray(g.astype(np.uint8)).convert("RGBa").resize((max(1, round(l["w"] * k)), max(1, round(l["h"] * k))), Image.LANCZOS).convert("RGBA")
            im.alpha_composite(g, (round(x + l["sx"] * em), round(y - l["sy"] * em)))
            x += l["a"] * em


def _liscia(larga, alta, disegna, s=8):
    """Disegna 8 volte più grande e rimpicciolisce: bordi puliti."""
    im = Image.new("RGBA", (larga * s, alta * s))
    disegna(ImageDraw.Draw(im), s)
    return im.convert("RGBa").resize((larga, alta), Image.LANCZOS).convert("RGBA")


def quadrante(nome, massimo, passo, ogni, rosso):
    """Strumento da cruscotto: 270 gradi da in basso a sinistra a in basso a destra. La lancetta e il numero li mette il gioco."""
    n, r = LATO * 2, RAGGIO

    def fondo(d, s):
        c = n / 2 * s
        def cerchio(raggio, colore): d.ellipse((c - raggio * 2 * s, c - raggio * 2 * s, c + raggio * 2 * s, c + raggio * 2 * s), fill=colore)
        cerchio(r + 4, NERO); cerchio(r, (214, 206, 190, 255)); cerchio(r - 3.5, (150, 140, 124, 255)); cerchio(r - 7, NERO); cerchio(r - 9, (38, 27, 20, 238))
        for v in range(0, massimo + 1, passo):
            a = np.radians(135 + 270 * v / massimo)
            grande, medio = v % ogni == 0, v % (ogni // 2) == 0
            r1 = r - 15
            r2 = r1 - (15 if grande else 8 if medio else 5)
            d.line([(c + np.cos(a) * q * 2 * s, c + np.sin(a) * q * 2 * s) for q in (r1, r2)],
                   fill=(236, 86, 64, 255) if v >= rosso else (250, 238, 210, 255), width=int((3.4 if grande else 2) * 2 * s))

    im = _liscia(n, n, fondo, 4)
    for v in range(0, massimo + 1, ogni):
        a = np.radians(135 + 270 * v / massimo)
        q = r - 35 - abs(np.cos(a)) * len(str(v)) * 4.3 - abs(np.sin(a)) * 6.5      # lo stesso stacco dalla tacca, che il numero sia largo o alto
        _scritta(im, str(v), n / 2 + np.cos(a) * q * 2, n / 2 + (np.sin(a) * q + 6.5) * 2, 26, PANNA)
    im.save(os.path.join(HUD, nome + ".png"), optimize=True)


def pezzi():
    quadrante("quadrante", 240, 10, 40, 180)
    quadrante("quadrante_nodi", 60, 5, 10, 50)

    lunga = RAGGIO * .51                                      # si ferma prima dei numeri: non li copre mai
    def lancetta(d, s):                                       # punta in alto, perno al centro
        cx, cy = 28 * s, LATO * s
        def p(l, o): return cx + o * 2 * s, cy - l * 2 * s
        d.polygon([p(-20, -6.5), p(lunga - 3, -3), p(lunga, 0), p(lunga - 3, 3), p(-20, 6.5)], fill=NERO)
        d.polygon([p(-17, -3.9), p(lunga - 5, -1.4), p(lunga - 5, 1.4), p(-17, 3.9)], fill=ROSSO)
        for q, c in ((13, NERO), (9, (200, 190, 172, 255))): d.ellipse((cx - q * 2 * s, cy - q * 2 * s, cx + q * 2 * s, cy + q * 2 * s), fill=c)
    _liscia(56, LATO * 2, lancetta).save(os.path.join(HUD, "lancetta.png"), optimize=True)

    def freccia(d, s):                                        # il giocatore sul radar
        for g, c in ((0, NERO), (3.2, (255, 255, 255, 255))):
            d.polygon([(x * 3 * s, y * 3 * s) for x, y in ((17, g * 1.6), (33 - g * 1.05, 38 - g), (17, 30 - g * .9), (1 + g * 1.05, 38 - g))], fill=c)
    _liscia(102, 120, freccia).save(os.path.join(HUD, "freccia.png"), optimize=True)

    # la spia del mezzo rotto: l'icona dell'officina della mappa, bianca (la colora il gioco) col bordo scuro
    mappa = os.path.join(HUD, "..", "Mappa")
    with open(os.path.join(mappa, "icone.json"), encoding="utf-8") as f: i = json.load(f)["nomi"].index("officina")
    a = np.asarray(Image.open(os.path.join(mappa, "icone.png")).convert("RGBA").crop((i % 8 * 64, i // 8 * 64, i % 8 * 64 + 64, i // 8 * 64 + 64)).getchannel("A"), np.float32) / 255
    a = np.pad(a, 6)
    bordo = np.clip(4.5 - nd.distance_transform_edt(a < 0.5), 0, 1)
    v = np.zeros(a.shape + (4,), np.float32)
    v[..., :3] = a[..., None]
    v[..., 3] = np.maximum(a, bordo)
    Image.fromarray((v * 255 + .5).astype(np.uint8)).save(os.path.join(HUD, "spia.png"), optimize=True)

    # il velo dietro i titoli: nero che sfuma tutto attorno
    y, x = np.linspace(-1.5, 1.5, 128), np.linspace(-1.25, 1.25, 128)
    v = np.zeros((128, 128, 4), np.uint8)
    v[..., 3] = np.round(255 * np.clip(np.exp(-y ** 4) - np.exp(-1.5 ** 4), 0, 1)[:, None] * np.clip(np.exp(-x ** 8) - np.exp(-1.25 ** 8), 0, 1)[None])
    Image.fromarray(v).save(os.path.join(HUD, "velo.png"), optimize=True)
    print("quadrante, quadrante_nodi, lancetta, freccia, spia, velo")


# ---------------------------------------------------------------- armi

FOTO = os.path.join(QUI, "sorgenti", "hud", "armi")
ARMI = {0: "pugno", 336: "mazza", 346: "pistola", 350: "doppietta", 352: "mitraglietta", 357: "fucile"}
GRADI = {336: 38, 346: 10, 350: 24, 352: 8, 357: 28}


def pugno(foto):
    """La mano del modello è grigia: girata, tagliata al polso e tinta di pelle tenendo le sue ombre."""
    im = Image.open(foto).convert("RGBA")
    im = im.crop(im.getbbox()).transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).rotate(20, Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox())
    im = im.crop((int(im.width * .10), 0, im.width, int(im.height * .86)))
    a = np.asarray(im, np.float32) / 255
    l, al = a[..., :3] @ np.array([.3, .59, .11]), a[..., 3]
    sfocata = nd.gaussian_filter(l * al, 14) / np.maximum(nd.gaussian_filter(al, 14), 1e-3)
    lo, hi = np.percentile(l[al > .9], [2, 98])
    l, sfocata = (np.clip((q - lo) / (hi - lo), 0, 1) for q in (l, sfocata))
    l = np.clip(l + 1.1 * (l - sfocata), 0, 1)
    pelle = ((.20, .50, .74, .90, 1), (.08, .25, .45, .62, .80), (.05, .14, .28, .44, .62))
    o = np.stack([np.interp(l, (0, .25, .5, .75, 1), c) for c in pelle] + [al], -1)
    Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(os.path.join(FOTO, "pugno.png"))


def armi(cartella=None, lato=256):
    cartella = cartella or FOTO
    for ident, nome in ARMI.items():
        im = Image.open(os.path.join(cartella, nome + ".png")).convert("RGBA")
        p = np.asarray(im, np.float32) / 255
        p[..., :3] *= p[..., 3:]
        im = Image.fromarray((p * 255).astype(np.uint8))
        if ident in GRADI: im = im.rotate(GRADI[ident], Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
        dentro = lato - 26
        k = dentro / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        p = np.zeros((lato, lato, 4), np.float32)
        y, x = (lato - im.height) // 2, (lato - im.width) // 2
        p[y:y + im.height, x:x + im.width] = np.asarray(im, np.float32) / 255
        a = np.clip(p[..., 3], 0, 1)
        rgb = np.where(a[..., None] > 1e-3, p[..., :3] / np.maximum(a[..., None], 1e-3), 0)
        # disegno più netto: ombre alzate, contrasto e colore, come i dipinti del logo
        lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
        l2 = np.clip(lum, 0, 1) ** 0.62 * 0.90 + 0.16 if ident else lum
        l2 = l2 + (0.55 if ident else 0.2) * (l2 - nd.gaussian_filter(l2 * a, 7) / np.maximum(nd.gaussian_filter(a, 7), 1e-3))
        rgb = np.clip((rgb - lum[..., None]) * (1.0 if ident == 0 else 1.12) + lum[..., None], 0, 1) * (l2 / np.maximum(lum, 0.02))[..., None]
        rgb = np.clip(rgb, 0, 1)
        d = nd.distance_transform_edt(a < 0.5)
        nero = np.clip(7.5 - d, 0, 1)
        e = np.zeros_like(p)
        e[..., :3] = rgb * a[..., None] + np.array([0.05, 0.035, 0.03]) * (1 - a[..., None])
        e[..., 3] = np.maximum(nero, a)
        Image.fromarray((np.clip(e, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, f"arma_{ident}.png"), optimize=True)
        print(f"arma_{ident}.png", nome)


# ---------------------------------------------------------------- tasti

TASTI = os.path.join(QUI, "sorgenti", "hud", "tasti")
CASELLA = 112          # le icone sono 100x100: il resto è margine, se no rimpicciolendo si sporcano fra vicine
# una riga per dispositivo, nello stesso ordine di Hud.s_iconeTasti
PAD = ["Right_Stick_Click", "Left_Stick", "Right_Stick", "Dpad", "Dpad_Up", "Dpad_Down", "Dpad_Right"]
FOGLIO = [["PS4_" + n for n in ["Cross", "Circle", "Square", "Triangle", "L1", "R1", "L2", "R2"] + PAD + ["Dpad_Left"]],
          ["XboxOne_" + n for n in ["A", "B", "X", "Y", "LB", "RB", "LT", "RT"] + PAD + ["Windows", "Menu", "Dpad_Left"]],
          ["Mouse_Left", "Mouse_Right", "Mouse_Simple", "Mouse_Middle", ("Arrow_Up", "Arrow_Left", "Arrow_Down", "Arrow_Right"),
           "Arrow_Up", "Arrow_Down", ("Arrow_Left", "Arrow_Right")]]


def _pulsante(nome):
    """L'icona di un pulsante: i grigi si schiariscono (le scritte fin quasi al bianco), il contorno scuro resta."""
    if nome.endswith("Dpad_Left"):      # la croce sinistra è la destra allo specchio
        return _pulsante(nome.replace("Left", "Right"))[:, ::-1]
    im = Image.open(os.path.join(TASTI, nome + ".png")).convert("RGBA")
    if nome[-2:] in ("L1", "R1", "L2", "R2", "LB", "RB", "LT", "RT"):
        # dorsali e grilletti: solo la faccia col suo contorno, a tutta casella, se no la scritta è troppo piccola
        e = np.asarray(im, np.float32) / 255
        faccia = nd.binary_fill_holes((e[..., :3].max(-1) > 0.25) & (e[..., 3] > 0.5))
        e[..., 3] *= np.clip(6 - nd.distance_transform_edt(~faccia), 0, 1)
        im = Image.fromarray((e * 255 + 0.5).astype(np.uint8))
        im = im.crop(im.getbbox())
        k = min(98 / im.width, 96 / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        im = im.crop(((im.width - 100) // 2, (im.height - 100) // 2, (im.width - 100) // 2 + 100, (im.height - 100) // 2 + 100))
    e = np.asarray(im, np.float32) / 255
    rgb = e[..., :3]
    alto, basso = rgb.max(-1, keepdims=True), rgb.min(-1, keepdims=True)
    grigio = np.clip(1 - (alto - basso) / np.maximum(alto, 1e-3) / 0.4, 0, 1)
    simbolo = nome.split("_")[1] in ("Cross", "Circle", "Square", "Triangle", "A", "B", "X", "Y")       # colorato: fondo più scuro e colore più acceso
    nuovo = np.interp(alto, [0, 0.17, 0.31, 0.37, 0.48, 1], [0, 0.15, 0.24, 0.55, 0.9, 1] if simbolo else [0, 0.15, 0.36, 0.55, 0.96, 1])
    colore = 1 - (1 - rgb) * 0.85 if simbolo else rgb
    return np.dstack([colore * (1 - grigio) + np.clip(rgb / np.maximum(alto, 1e-3) * nuovo, 0, 1) * grigio, e[..., 3:]])


def _tasto(nome, lato=100):
    im = Image.open(os.path.join(TASTI, nome + "_Key_Light.png")).convert("RGBA")
    if lato != 100: im = im.crop(im.getbbox()).resize((lato, lato), Image.LANCZOS)
    e = np.asarray(im, np.float32) / 255
    grigio = np.ptp(e[..., :3], axis=-1, keepdims=True) < 0.12
    return np.dstack([np.where(grigio, e[..., :3] * [0.98, 0.933, 0.824], e[..., :3]), e[..., 3:]])


def tasti():
    colonne = max(len(r) for r in FOGLIO)
    foglio = np.zeros((len(FOGLIO) * CASELLA, colonne * CASELLA, 4), np.float32)
    def metti(e, r, c, x=0, y=0):
        y, x = r * CASELLA + 6 + y, c * CASELLA + 6 + x
        foglio[y:y + e.shape[0], x:x + e.shape[1]] = e
    for r, riga in enumerate(FOGLIO):
        for c, nome in enumerate(riga):
            if r < 2: metti(_pulsante(nome), r, c)
            elif isinstance(nome, str): metti(_tasto(nome), r, c)
            elif len(nome) == 2:
                for i, n in enumerate(nome): metti(_tasto(n, 48), r, c, i * 52, 26)
            else:       # le quattro frecce come stanno sulla tastiera
                for n, (x, y) in zip(nome, [(34, 17), (0, 51), (34, 51), (68, 51)]): metti(_tasto(n, 32), r, c, x, y)
    Image.fromarray((np.clip(foglio, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, "tasti.png"), optimize=True)
    print("tasti.png", foglio.shape[1], "x", foglio.shape[0])


# ---------------------------------------------------------------- com'è finita la missione

# la prima casella è la pelle; poi le figure nell'ordine di MissionManager.Causa e di MissionHUD.Compiuta.cs
MOTIVI = ["morte", "arresto", "tempo", "veicolo", "persona", "coppa", "stretta", "corona"]
QUADRO = 320      # tre caselle per riga


def _sagoma(nome, lato, cartella="motivi"):
    """Il disegno di game-icons.net a tutta casella: bianco pieno, nero vuoto."""
    import re
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.svgLib.path import parse_path
    with open(os.path.join(QUI, "sorgenti", "hud", cartella, nome + ".svg"), encoding="utf-8") as f:
        tracciati = re.findall(r'\sd="([^"]+)"', f.read())[1:]      # il primo è lo sfondo
    piena = np.zeros((lato, lato), bool)
    for d in tracciati:
        penna = DecomposingRecordingPen(None)
        parse_path(d, penna)
        anello = []
        for che, p in penna.value + [("endPath", ())]:
            if che in ("moveTo", "closePath", "endPath"):
                if len(anello) > 2:                               # un anello dentro l'altro: pieno, buco, pieno...
                    im = Image.new("1", (lato, lato))
                    ImageDraw.Draw(im).polygon([(x * lato / 512, y * lato / 512) for x, y in anello], fill=1)
                    piena ^= np.asarray(im)
                anello = [p[0]] if che == "moveTo" else []
            elif che == "lineTo": anello.append(p[0])
            else:                                                 # curve: a trattini
                q, n = [anello[-1], *p], 14
                for t in np.linspace(0, 1, n + 1)[1:]:
                    pezzi_ = [np.array(v, float) for v in q]
                    while len(pezzi_) > 1: pezzi_ = [a * (1 - t) + b * t for a, b in zip(pezzi_, pezzi_[1:])]
                    anello.append(tuple(pezzi_[0]))
    return piena


def motivi():
    s, n = 3, QUADRO * 3
    rid = lambda q: q.reshape(QUADRO, s, QUADRO, s, *q.shape[2:]).mean((1, 3))
    foglio = np.zeros((QUADRO * 3, QUADRO * 3, 4), np.float32)

    # la pelle: chiara in mezzo, brunita verso il legno, con qualche macchia
    seme = np.random.default_rng(11)
    y, x = np.mgrid[0:QUADRO, 0:QUADRO] + 0.5 - QUADRO / 2
    r = np.hypot(x, y) / (QUADRO / 2 - 3)
    macchie = nd.gaussian_filter(seme.normal(size=(QUADRO, QUADRO)), 22, mode="wrap")
    grana = nd.gaussian_filter(seme.normal(size=(QUADRO, QUADRO)), 0.9, mode="wrap")
    luce = 1 - 0.20 * r ** 2 - 0.34 * np.clip(r - 0.78, 0, 0.22) / 0.22 + 0.030 * macchie / macchie.std() + 0.012 * grana / grana.std() - 0.05 * y / QUADRO
    luce = np.clip(luce, 0.1, 1.2)
    foglio[:QUADRO, :QUADRO, :3] = np.array([0.93, 0.83, 0.65]) * luce[..., None] ** np.array([1.0, 1.12, 1.35])
    foglio[:QUADRO, :QUADRO, 3] = np.clip((1 - r) * (QUADRO / 2 - 3) + 0.5, 0, 1)

    for i, nome in enumerate(MOTIVI, 1):
        m = _sagoma(nome, n)
        ys, xs = np.nonzero(m)
        k = (n - 14 * s * 2) / max(np.ptp(ys), np.ptp(xs))        # tutte grandi uguali, coi 14 pixel del contorno attorno
        cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
        m = nd.affine_transform(m.astype(np.float32), [1 / k, 1 / k], [cy - n / 2 / k, cx - n / 2 / k], order=1)
        m = (nd.gaussian_filter(m, 1.5 * s) > 0.5).astype(np.float32)
        faccia = np.clip(rilievo(m, n * 0.62), 0, 1.25) * 0.8 * m
        nero = np.clip(6 * s + 0.5 - nd.distance_transform_edt(m < 0.5), 0, 1)
        a, b = rid(m), rid(nero)
        v = rid(faccia) + 0.10 * (1 - a)
        r0, c0 = i // 3 * QUADRO, i % 3 * QUADRO
        foglio[r0:r0 + QUADRO, c0:c0 + QUADRO, :3] = v[..., None]
        foglio[r0:r0 + QUADRO, c0:c0 + QUADRO, 3] = b
    Image.fromarray((np.clip(foglio, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(HUD, "motivi.png"), optimize=True)
    print("motivi.png", foglio.shape[1], "x", foglio.shape[0])


# ---------------------------------------------------------------- la ruota delle armi e della radio

MOZZO = 0.47                    # dove finisce il disco in mezzo, in parti del raggio della pelle


def ruota(quali=range(4, 9), lato=768):
    """Hud/ruota_<spicchi>.png: le armi ne hanno sei, la radio uno per stazione più quello per spegnerla (da 4 a 8). Tre caselle una
    accanto all'altra, da disegnare nello stesso posto: la pelle, lo spicchio acceso (punta in alto, il gioco lo gira), il cerchio di
    legno coi sonagli sui tagli."""
    s = 3
    n = lato * s
    rid = lambda q: q.reshape(lato, s, lato, s, *q.shape[2:]).mean((1, 3))
    for quanti in quali:
        gradi = 360 / quanti
        legno, bordo = anello(lato, quanti, 0.62, True, (-gradi * 0.24, gradi * 1.74))
        bordo += 0.006                                                     # la pelle finisce sotto il legno
        y, x = (np.mgrid[0:n, 0:n] + 0.5 - n / 2) / (n / 2 * bordo)
        r, giro = np.hypot(x, y), np.arctan2(x, -y)
        seme = np.random.default_rng(23)
        grana = lambda quanto: (lambda g: g / g.std())(nd.zoom(nd.gaussian_filter(seme.normal(size=(lato, lato)), quanto, mode="wrap"), s, order=1))
        macchie, pori, vene = grana(26), grana(1.1), nd.gaussian_filter(seme.normal(size=(n, 1)), (4, 0)) * np.ones((1, n))
        vene = vene / vene.std()
        dentro = np.clip((1 - r) * n / 2 * bordo, 0, 1)

        def dipingi(m, tinta, luce):
            """Un pezzo di pelle conciata: bombato, più scuro verso i bordi, con le sue macchie."""
            d = nd.distance_transform_edt(m) / n
            v = np.clip(rilievo(m.astype(np.float32), n * 0.26), 0, 1.45)
            v = v * (0.80 + 0.20 * np.clip(d / 0.040, 0, 1)) * (luce + 0.045 * macchie + 0.022 * pori - 0.10 * y)
            return np.array(tinta) * np.clip(v, 0.05, 1.3)[..., None] ** np.array([1.0, 1.12, 1.35])

        passo = 2 * np.pi / quanti
        a = np.abs((giro + passo / 2) % passo - passo / 2)                 # dalla mezzeria del suo spicchio
        taglio = r * np.sin(np.clip(passo / 2 - a, 0, np.pi / 2))          # quanto manca al taglio
        spicchi = nd.gaussian_filter(((r < 1.02) & (r > MOZZO + 0.018) & (taglio > 0.014)).astype(np.float32), 0.005 * n) > 0.5
        primo = spicchi & (np.abs(giro) < passo / 2) & (r < 0.975)

        # il legno sotto, che si vede nei tagli, e la pelle
        c = np.array([0.23, 0.125, 0.062]) * (1 + 0.16 * vene)[..., None]
        c = np.where(spicchi[..., None], dipingi(spicchi, (0.80, 0.63, 0.42), 0.86), c)
        # il disco in mezzo: un cerchio d'ottone e dentro il fondo scuro dei menu
        h = np.clip(1 - np.abs(r - MOZZO) / 0.020, 0, 1)
        ottone = np.array([0.86, 0.64, 0.30]) * (0.55 + 0.75 * h * (0.55 + 0.45 * np.cos(giro + 0.75)))[..., None]
        c = np.where((r < MOZZO + 0.020)[..., None], ottone, c)
        c = np.where((r < MOZZO - 0.018)[..., None], np.array([0.128, 0.090, 0.068]) * (1.18 - 0.75 * np.clip(r / MOZZO, 0, 1) ** 4)[..., None], c)
        c *= (1 - 0.55 * np.exp(-np.abs(r - MOZZO - 0.022) / 0.016) * (r > MOZZO + 0.02))[..., None]      # ombra dell'ottone sulla pelle
        c *= (1 - 0.45 * np.clip((r - 0.86) / 0.14, 0, 1) ** 2)[..., None]                                 # e quella del legno
        pelle = np.concatenate([rid(c * dentro[..., None]), rid(dentro)[..., None]], -1)

        # lo spicchio acceso: pelle chiara, orlo dorato
        d = nd.distance_transform_edt(primo) / n
        c = dipingi(primo, (0.98, 0.85, 0.60), 0.97)
        orlo = np.clip(1.6 - np.abs(d - 0.006) / 0.005, 0, 1)
        c = c * (1 - orlo[..., None]) + np.array([1.0, 0.74, 0.20]) * (0.92 - 0.12 * y)[..., None] * orlo[..., None]
        m = primo.astype(np.float32)
        acceso = np.concatenate([rid(c * m[..., None]), rid(m)[..., None]], -1)

        salva_pezzo(np.concatenate([pelle, acceso, legno], 1), f"ruota_{quanti}")
        print(f"ruota_{quanti}.png {lato * 3}x{lato}; la pelle arriva a {bordo:.3f} del raggio, il disco a {bordo * MOZZO:.3f}")


# ---------------------------------------------------------------- da che parte arrivano i colpi

def colpi():
    """Hud/colpo.png: l'arco che punta verso chi ha colpito, rosso se l'hai preso tu e ambra se l'ha preso il mezzo. Punta in alto; il gioco
    lo gira attorno al mirino; la curva è quella di un cerchio di 240 (le misure sono quelle di Hud.U). Hud/dolore.png: il rosso ai bordi dello schermo."""
    s, k, larga, alta, raggio, meta = 4, 2, 176, 88, 240, 18.2
    w, h = larga * k * s, alta * k * s
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = (x + .5) / (k * s) - larga / 2, (y + .5) / (k * s) - alta / 2 - raggio
    r, g = np.hypot(x, y), np.degrees(np.arctan2(x, -y))
    spesso = np.sqrt(np.clip(1 - (g / meta) ** 2, 0, 1))
    m = (r < raggio + 7 * spesso + 17 * np.clip(1 - np.abs(g) / 4.7, 0, 1) ** 1.1) & (r > raggio - 10 * spesso) & (np.abs(g) < meta)
    dentro, fuori = nd.distance_transform_edt(m) / (k * s), nd.distance_transform_edt(~m) / (k * s)
    gy, gx = np.gradient(nd.gaussian_filter(np.minimum(dentro, 5), 1.3 * k * s), 1 / (k * s))
    luce = np.clip(-(gx * x + gy * y) / r, -1, 1)[..., None]                                       # viene dalla parte della punta
    prof = np.clip((r - raggio + 10) / 32, 0, 1)[..., None]
    caselle = []
    for base, chiaro, scuro in (((.86, .10, .06), (1, .62, .45), (.42, .02, .02)), ((.96, .60, .13), (1, .92, .70), (.55, .25, .03))):
        base, chiaro, scuro = map(np.array, (base, chiaro, scuro))
        c = (scuro * (1 - prof) + base * prof) * (1 + .35 * luce) + chiaro * np.clip(luce, 0, 1) ** 2 * .38
        c = np.where(m[..., None], c, np.array([.09, .02, .015]))
        orlo = np.where(m, 1, np.clip(2.6 - fuori, 0, 1))                                          # il contorno scuro della HUD
        alone = np.exp(-(fuori / 6.5) ** 1.4) * .5 * ~m
        c = np.where((orlo >= alone)[..., None], c, base * .8)
        a = np.maximum(orlo, alone)[..., None]
        o = np.concatenate([np.clip(c, 0, 1) * a, a], -1).reshape(alta * k, s, larga * k, s, 4).mean((1, 3))
        o[..., :3] /= np.maximum(o[..., 3:], 1e-4)
        caselle.append(o)
    Image.fromarray((np.clip(np.concatenate(caselle, 1), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(HUD, "colpo.png"), optimize=True)

    w, h = 512, 288
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    caso = np.random.default_rng(7)
    def macchie(f):                                                                                # l'orlo non è un'ellisse perfetta
        q = nd.gaussian_filter(caso.standard_normal((h, w)), f)
        return q / q.std()
    d = (np.abs((x + .5) / w * 2 - 1) ** 2.6 + np.abs((y + .5) / h * 2 - 1) ** 2.6) ** (1 / 2.6) + .035 * macchie(22) + .018 * macchie(7)
    q = np.clip((d - .52) / .58, 0, 1)
    a = q ** 1.7
    c = np.array([.80, .06, .04]) * (1 - q[..., None]) + np.array([.42, .01, .01]) * q[..., None]
    Image.fromarray((np.clip(np.concatenate([c, a[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(HUD, "dolore.png"), optimize=True)
    print("colpo.png, dolore.png")


if __name__ == "__main__":
    sys.path.insert(0, QUI)
    cosa = sys.argv[1] if len(sys.argv) > 1 else ""
    if cosa in ("tamburello", "tutto"): tamburello()
    if cosa in ("cornice", "tutto"): cornice()
    if cosa in ("scritte", "tutto"): scritte()
    if cosa in ("pezzi", "tutto"): pezzi()
    if cosa in ("armi", "tutto"): armi()
    if cosa in ("tasti", "tutto"): tasti()
    if cosa in ("motivi", "tutto"): motivi()
    if cosa in ("ruota", "tutto"): ruota([int(q) for q in sys.argv[2:]] or range(4, 9))
    if cosa in ("colpi", "tutto"): colpi()
    if cosa == "pugno": pugno(sys.argv[2])
    if cosa not in ("tamburello", "cornice", "scritte", "pezzi", "armi", "tasti", "motivi", "ruota", "colpi", "tutto", "pugno"): print(__doc__)
