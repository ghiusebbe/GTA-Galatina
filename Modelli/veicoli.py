"""
Veicoli del Salento in stile "PS2": proporzioni vere, pochi poligoni, forme squadrate anni '80-'90.
Ogni veicolo è un FBX in Assets/Salento/Resources/Salento/Veicoli/<nome>.fbx con la carrozzeria e le ruote
Ruota0..3 (0-1 anteriori) come oggetti separati, muso verso -Y (in Unity: +Z).
<nome> è un id di veicoli.json oppure un "tipo" (auto, furgone, camion, ape, moto, bus, trattore).

  blender -b --python Modelli/veicoli.py                 # tutti
  blender -b --python Modelli/veicoli.py -- 410 ape      # solo alcuni
  blender -b --python Modelli/veicoli.py -- anteprima    # render di tutti in fila: Docs/Salento/veicoli_anteprima.png

Si costruisce nel piano di kit: x = lunghezza (muso a +x), z = altezza, d = larghezza. Colori solo da kit.COLORS:
"vernice" la ricolora il gioco per ogni veicolo.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

ROOT = os.path.dirname(kit.HERE)
OUT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Veicoli")


# ---- pezzi comuni ---------------------------------------------------------------
def build(name):
    """kit.build ricrea i materiali per nome: li rinominiamo, così le ruote non tolgono il "gomma" alla carrozzeria."""
    ob = kit.build(name)
    for m in ob.data.materials:
        m.name = m.name + "." + name
    return ob


def ruote(L, W, r, xf, xr, tw=0.2, inset=0.04, pairs=None):
    """4 ruote come oggetti separati. pairs = [(x, d)] per casi speciali (moto, Ape)."""
    if pairs is None:
        d = W / 2 - inset - tw / 2
        pairs = [(xf, d), (xf, -d), (xr, d), (xr, -d)]
    out = []
    for i, (x, d) in enumerate(pairs):
        kit.disc("gomma", x, r, r, d - tw / 2, d + tw / 2, seg=12)
        s = 1 if d >= 0 else -1
        kit.disc("cerchione", x, r, r * 0.58, d + s * tw / 2, d + s * (tw / 2 + 0.01), seg=10)
        out.append(build("Ruota%d" % i))
    return out


def passaruota(x, r, W, depth=0.3):
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.006), s * (W / 2 - depth)))
        kit.half_disc("gomma", x, r, r + 0.06, d0, d1, seg=8)


def frontale(L, W, z0, belt, luci="fanale", griglia=True):
    """paraurti, fari, mascherina e targa davanti (x = +L/2)."""
    x = L / 2
    kit.box("plastica", x - 0.12, x + 0.04, z0, z0 + 0.17, -W / 2 - 0.01, W / 2 + 0.01)
    zl0, zl1 = belt - 0.26, belt - 0.12
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 - 0.07), s * (W / 2 - 0.34)))
        kit.box(luci, x - 0.03, x + 0.012, zl0, zl1, d0, d1)
        e0, e1 = sorted((s * (W / 2 - 0.02), s * (W / 2 - 0.07)))
        kit.box("freccia", x - 0.06, x + 0.005, zl0, zl1, e0, e1)
    if griglia:
        kit.box("plastica", x - 0.03, x + 0.01, zl0, zl1, -(W / 2 - 0.36), W / 2 - 0.36)
    kit.box("targa", x + 0.04, x + 0.05, z0 + 0.03, z0 + 0.14, -0.26, 0.26)


def retro(L, W, z0, zl):
    x = -L / 2
    kit.box("plastica", x - 0.04, x + 0.12, z0, z0 + 0.17, -W / 2 - 0.01, W / 2 + 0.01)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 - 0.05), s * (W / 2 - 0.36)))
        kit.box("fanale_rosso", x - 0.012, x + 0.03, zl, zl + 0.16, d0, d1)
    kit.box("targa", x - 0.05, x - 0.04, z0 + 0.2, z0 + 0.32, -0.26, 0.26)


def specchietti(x, z, W):
    for s in (1, -1):
        d0, d1 = sorted((s * W / 2, s * (W / 2 + 0.13)))
        kit.box("plastica", x - 0.08, x, z, z + 0.12, d0, d1)


def dettagli_fiancata(L, W, g, belt, x_ws, x_rw, ws, rs, porte=2):
    """modanatura, linee delle portiere e maniglie: il dettaglio che dà il sapore "auto vera" da lontano."""
    zm = g + (belt - g) * 0.45
    xb = (x_ws - ws + x_rw + rs) / 2 + 0.1                 # montante centrale
    tagli = [x_ws - 0.02, xb] + ([x_rw + rs * 0.3] if porte == 4 else [])
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.008), s * (W / 2 - 0.01)))
        kit.box("plastica", -L / 2 + 0.12, L / 2 - 0.12, zm, zm + 0.06, d0, d1)
        for x in tagli:
            kit.box("plastica", x - 0.006, x + 0.006, g + 0.08, belt - 0.01, d0, d1)
        for x in tagli[1:]:
            kit.box("plastica", x - 0.16, x - 0.04, belt - 0.1, belt - 0.06, d0, d1)


# ---- auto: berline, utilitarie, station wagon, pick-up ------------------------------
def loft(mat, stations):
    """superficie per sezioni: stations = [(x, [(d, z), ...])], tutte le sezioni con lo stesso numero di punti."""
    n = len(stations[0][1])
    v, f = [], []
    for x, ring in stations:
        v += [kit.P(x, z, d) for d, z in ring]
    for i in range(len(stations) - 1):
        a, b = i * n, (i + 1) * n
        f += [[a + j, a + (j + 1) % n, b + (j + 1) % n, b + j] for j in range(n)]
    f += [list(range(n))[::-1], list(range((len(stations) - 1) * n, len(stations) * n))]
    kit.add(mat, v, f)


def specchia(half):
    """mezza sezione dal centro in basso al centro in alto -> sezione chiusa intera."""
    return half + [(-d, z) for d, z in reversed(half[1:-1])]


def interp(pts, x):
    """valore lineare a tratti: pts = [(x, y)] in x crescente."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6)
    return pts[-1][1]


def auto(L, W, g, belt, roof, r, hood, trunk, ws, rs, fo=None, ro=None, cabina="vetro_auto", tinta="vernice",
         spigolo=0.12, pickup=False, bed_wall=0.35, porte=4, tondo=0.1, muso=0.16, rientro=0.11,
         fari="rett", griglia="nera", paraurti="plastica", fascia=False):
    """
    g = altezza da terra del sottoscocca, belt = linea di cintura (base dei finestrini), roof = tetto,
    hood / trunk = lunghezza cofano / bagagliaio (0 = posteriore tronco, hatchback),
    ws / rs = quanto rientrano parabrezza e lunotto, fo / ro = sbalzi anteriore e posteriore.
    tondo = quanto si stringono muso e coda visti dall'alto, muso = quanto scende il cofano verso il davanti,
    rientro = quanto i finestrini si piegano verso il tetto. fari: "rett" | "tondi2"; griglia: "nera" | "barre" | "righe";
    paraurti: "plastica" | "cromo"; fascia = fascione nero in basso sulle fiancate (Pandora).
    """
    fo = fo if fo is not None else r * 2.3
    ro = ro if ro is not None else r * 2.4
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws, x_rw = L / 2 - hood, -L / 2 + trunk
    nose = belt - muso

    def hw(x):                                   # mezza larghezza: si stringe agli estremi
        f = min(1.0, (L / 2 - abs(x)) / 0.5)
        return W / 2 * (1 - tondo * (1 - f) ** 2)

    top = [(-L / 2, belt - (0.12 if trunk > 0 else 0.0)), (-L / 2 + 0.12, belt - (0.03 if trunk > 0 else 0.0)),
           (x_rw, belt), (x_ws, belt), (L / 2 - 0.15, nose + 0.03), (L / 2, nose - 0.04)]
    bottom = [(-L / 2, g + 0.1), (-L / 2 + 0.15, g), (L / 2 - 0.15, g), (L / 2, g + 0.1)]

    # carrozzeria: sezioni arrotondate dal posteriore al muso
    xs = sorted({round(x, 3) for x in [-L / 2, -L / 2 + 0.05, -L / 2 + 0.15, -L / 2 + 0.3, -L / 2 + 0.5, x_rw, xr, 0.0, xf,
                                        x_ws, L / 2 - 0.5, L / 2 - 0.3, L / 2 - 0.15, L / 2 - 0.05, L / 2] if -L / 2 <= x <= L / 2})
    stations = []
    for x in xs:
        h, zb, zt = hw(x), interp(bottom, x), interp(top, x)
        crown = 0.025 if x > x_ws or x < x_rw else 0.0
        stations.append((x, specchia([(0, zb), (h - 0.07, zb), (h, zb + 0.09), (h, zt - 0.13), (h - 0.025, zt - 0.04),
                                      (h - 0.1, zt), (0, zt + crown)])))
    loft(tinta, stations)

    # abitacolo: vetri che rientrano verso il tetto, tetto in tinta, montanti
    zr = roof - 0.06

    def zg(x):
        return interp([(x_rw, belt + 0.005), (x_rw + rs, zr), (x_ws - ws, zr), (x_ws, belt + 0.005)], x)

    def wb(x):
        return hw(x) - 0.06

    def wt(x, z):
        return wb(x) - rientro * (z - belt) / (roof - belt)

    gx = sorted({x_rw, x_rw + rs * 0.5, x_rw + rs, (x_rw + rs + x_ws - ws) / 2, x_ws - ws, x_ws - ws * 0.5, x_ws})
    loft(cabina, [(x, specchia([(0, belt), (wb(x), belt), (wt(x, zg(x)), zg(x)), (0, zg(x) + 0.01)])) for x in gx])
    rx = [x_rw + rs - 0.03, (x_rw + rs + x_ws - ws) / 2, x_ws - ws + 0.03]
    loft(tinta, [(x, specchia([(0, zr - 0.01), (wt(x, zr) + 0.012, zr - 0.01), (wt(x, zr) + 0.012, zr + 0.025),
                               (wt(x, zr) - 0.06, roof), (0, roof + 0.015)])) for x in rx])
    xb = (x_ws - ws + x_rw + rs) / 2 + 0.1
    for s in (1, -1):
        kit.tube(tinta, (x_ws, belt, s * wb(x_ws)), (x_ws - ws, zr, s * wt(x_ws - ws, zr)), 0.03, seg=4)
        kit.tube(tinta, (x_rw, belt, s * wb(x_rw)), (x_rw + rs, zr, s * wt(x_rw + rs, zr)), 0.055, seg=4)
        kit.tube(tinta, (xb, belt, s * (wb(xb) + 0.004)), (xb, zr, s * (wt(xb, zr) + 0.004)), 0.035, seg=4)

    if pickup:
        # cassone aperto: sponde sopra la linea di cintura dietro la cabina
        x0 = x_rw - 0.05
        for d0, d1 in ((W / 2 - 0.05, W / 2), (-W / 2, -W / 2 + 0.05)):
            kit.box(tinta, -L / 2 + 0.05, x0, belt, belt + bed_wall, d0, d1)
        kit.box(tinta, -L / 2 + 0.03, -L / 2 + 0.08, belt - 0.05, belt + bed_wall, -W / 2 + 0.05, W / 2 - 0.05)
        kit.box("plastica", -L / 2 + 0.08, x0, belt - 0.02, belt + 0.01, -W / 2 + 0.05, W / 2 - 0.05)

    # davanti: fari, mascherina, paraurti, targa
    hn, xn = hw(L / 2 - 0.02), L / 2
    zl1 = nose - 0.06
    zl0 = zl1 - (0.13 if fari == "tondi2" else 0.12)
    if fari == "tondi2":
        for s in (1, -1):
            for k in (0, 1):
                d = s * (hn - 0.11 - k * 0.17)
                kit.tube("fanale", (xn - 0.03, (zl0 + zl1) / 2, d), (xn + 0.012, (zl0 + zl1) / 2, d), 0.068, seg=10)
        luce_int = hn - 0.37
    else:
        for s in (1, -1):
            d0, d1 = sorted((s * (hn - 0.05), s * (hn - 0.36)))
            kit.box("fanale", xn - 0.04, xn + 0.012, zl0, zl1, d0, d1)
        luce_int = hn - 0.37
    if griglia == "pannello":                    # pannello nero a tutta larghezza con i fari dentro (Pandora)
        kit.box("plastica", xn - 0.04, xn + 0.004, zl0 - 0.05, zl1 + 0.03, -hn + 0.02, hn - 0.02)
    kit.box("plastica", xn - 0.04, xn + 0.006, zl0, zl1, -luce_int, luce_int)
    if griglia == "barre":                       # barre cromate verticali al centro (Duo)
        for i in range(5):
            d = (i - 2) * 0.03
            kit.box("cromo", xn, xn + 0.014, zl0 + 0.015, zl1 - 0.015, d - 0.006, d + 0.006)
    elif griglia == "righe":                     # listelli orizzontali con cornice cromata (132)
        for i in range(3):
            z = zl0 + 0.03 + i * (zl1 - zl0 - 0.06) / 2
            kit.box("cromo", xn, xn + 0.012, z - 0.006, z + 0.006, -luce_int, luce_int)
    zb0 = interp(bottom, L / 2) - 0.02
    for xe, sgn in ((L / 2, 1), (-L / 2, -1)):
        kit.box(paraurti, xe - sgn * 0.22, xe + sgn * 0.045, zb0, zb0 + 0.16, -hw(xe - sgn * 0.1) - 0.02, hw(xe - sgn * 0.1) + 0.02)
        kit.box("targa", xe + sgn * 0.045, xe + sgn * 0.055, zb0 + 0.02, zb0 + 0.13, -0.26, 0.26)
        for s in (1, -1):                       # frecce sugli angoli
            d0, d1 = sorted((s * (hw(xe) - 0.02), s * (hw(xe) - 0.12)))
            kit.box("freccia", xe - sgn * 0.02, xe + sgn * 0.012, zb0 + 0.18, zb0 + 0.25, d0, d1)
    # fanali posteriori
    zt_r = interp(top, -L / 2 + 0.02)
    hr = hw(-L / 2 + 0.02)
    for s in (1, -1):
        d0, d1 = sorted((s * (hr - 0.03), s * (hr - 0.33)))
        kit.box("fanale_rosso", -L / 2 - 0.012, -L / 2 + 0.03, zt_r - 0.3, zt_r - 0.12, d0, d1)
    if fascia:                                   # fascione nero sul basso delle fiancate
        for s in (1, -1):
            for x0, x1 in ((xr + r + 0.1, xf - r - 0.1),):
                d0, d1 = sorted((s * (W / 2 + 0.008), s * (W / 2 - 0.02)))
                kit.box("plastica", x0, x1, g + 0.02, g + 0.34, d0, d1)
    dettagli_fiancata(L, W, g, belt, x_ws, x_rw, ws, rs, porte)
    specchietti(x_ws - 0.05, belt + 0.02, W)
    for x in (xf, xr):
        passaruota(x, r, W)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr)


def furgone(L, W, g, belt, roof, r, hood, ws, fo=None, ro=None, tinta="vernice", finestrini=1.3):
    """furgone a muso corto: scatola in tinta, parabrezza e finestrini della cabina in vetro."""
    fo = fo if fo is not None else r * 2.2
    ro = ro if ro is not None else r * 2.6
    xf, xr = L / 2 - fo, -L / 2 + ro
    x_ws = L / 2 - hood
    kit.prism(tinta, [(-L / 2, g), (L / 2 - 0.05, g), (L / 2, g + 0.06), (L / 2, belt - 0.12),
                      (x_ws, belt), (x_ws - ws, roof - 0.04), (x_ws - ws - 0.05, roof), (-L / 2 + 0.03, roof),
                      (-L / 2, roof - 0.04)], -W / 2, W / 2)
    # parabrezza steso sulla parte inclinata, finestrini laterali della cabina
    kit.prism("vetro_auto", [(x_ws - 0.03, belt + 0.04), (x_ws + 0.01, belt + 0.04),
                             (x_ws - ws + 0.07, roof - 0.12), (x_ws - ws + 0.03, roof - 0.12)], -W / 2 + 0.1, W / 2 - 0.1)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.008), s * (W / 2 - 0.02)))
        kit.prism("vetro_auto", [(x_ws - finestrini, belt + 0.03), (x_ws - 0.08, belt + 0.03),
                                 (x_ws - ws + 0.05, roof - 0.14), (x_ws - finestrini, roof - 0.14)], d0, d1)
    frontale(L, W, g + 0.02, belt)
    retro(L, W, g + 0.02, belt - 0.2)
    specchietti(x_ws - 0.1, belt + 0.05, W)
    for x in (xf, xr):
        passaruota(x, r, W)


def camion(L, W, g, r, cab_len, cab_h, hood, bed_h, tinta="vernice", sponde="legno", telone=False):
    """camion col muso (Fiet 615) o a cabina avanzata (hood = 0): cabina, cassone con sponde."""
    xf, xr = L / 2 - r * 2.4, -L / 2 + r * 3.0
    x_cab0 = L / 2 - hood - cab_len
    belt = g + 0.75
    # telaio
    kit.box("plastica", -L / 2 + 0.2, L / 2 - 0.2, g - 0.1, g + 0.12, -W / 2 + 0.3, W / 2 - 0.3)
    if hood > 0:
        kit.prism(tinta, [(L / 2 - hood, g + 0.1), (L / 2, g + 0.1), (L / 2, belt - 0.1), (L / 2 - 0.1, belt),
                          (L / 2 - hood, belt + 0.05)], -W / 2 + 0.25, W / 2 - 0.25)
    xc1 = L / 2 - hood
    kit.prism(tinta, [(x_cab0, g + 0.1), (xc1, g + 0.1), (xc1, cab_h - 0.12), (xc1 - 0.12, cab_h), (x_cab0, cab_h)],
              -W / 2, W / 2)
    kit.box("vetro_auto", xc1 - 0.01, xc1 + 0.012, belt + 0.12, cab_h - 0.2, -W / 2 + 0.12, W / 2 - 0.12)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.008), s * (W / 2 - 0.02)))
        kit.box("vetro_auto", x_cab0 + 0.25, xc1 - 0.15, belt + 0.12, cab_h - 0.22, d0, d1)
    # cassone (il pianale sta sopra le ruote)
    fl = max(g + 0.12, 2 * r + 0.06)
    xb1 = x_cab0 - 0.12
    kit.box(sponde, -L / 2, xb1, fl, fl + 0.12, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.06, W / 2), (-W / 2, -W / 2 + 0.06)):
        kit.box(sponde, -L / 2, xb1, fl + 0.12, fl + 0.12 + bed_h, d0, d1)
    kit.box(sponde, -L / 2, -L / 2 + 0.06, fl + 0.12, fl + 0.12 + bed_h, -W / 2, W / 2)
    kit.box(sponde, xb1 - 0.06, xb1, fl + 0.12, fl + 0.12 + bed_h + 0.3, -W / 2, W / 2)
    if telone:
        kit.prism("telone", [(-L / 2, fl + 0.12 + bed_h), (xb1, fl + 0.12 + bed_h), (xb1, cab_h + 0.1), (-L / 2, cab_h + 0.1)],
                  -W / 2 + 0.01, W / 2 - 0.01)
    frontale(L, W - 0.5 if hood > 0 else W, g + 0.05, belt if hood > 0 else g + 0.8)
    retro(L, W, g + 0.02, g + 0.15)
    specchietti(xc1 - 0.2, belt + 0.25, W)
    for x in (xf, xr):
        passaruota(x, r, W, depth=0.08)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr, tw=0.3, inset=0.06)


# ---- i veicoli ------------------------------------------------------------------
def berlina():                       # tre volumi generica (Fiet 132, Tempera, Lancetta Prismo...)
    return auto(L=4.25, W=1.65, g=0.26, belt=0.92, roof=1.38, r=0.3, hood=1.15, trunk=0.85, ws=0.5, rs=0.42,
                tondo=0.06, muso=0.1, fari="tondi2", griglia="righe", paraurti="cromo")


def pandora():                       # Fiet Pandora: la scatola
    return auto(L=3.4, W=1.5, g=0.26, belt=0.9, roof=1.46, r=0.28, hood=0.62, trunk=0.0, ws=0.42, rs=0.08,
                fo=0.62, ro=0.5, spigolo=0.06, porte=2, tondo=0.04, muso=0.2, rientro=0.05, fascia=True, griglia="pannello")


def duo():                           # Fiet Duo
    return auto(L=3.65, W=1.55, g=0.25, belt=0.88, roof=1.42, r=0.28, hood=0.78, trunk=0.0, ws=0.5, rs=0.25, fo=0.7, ro=0.55, porte=4,
                tondo=0.1, muso=0.24, griglia="barre")


def primula():                       # Autonera Primula, piccola e tonda
    return auto(L=3.8, W=1.58, g=0.24, belt=0.84, roof=1.36, r=0.28, hood=0.9, trunk=0.0, ws=0.5, rs=0.45, porte=2, tondo=0.16, muso=0.2)


def bassa_marea():                   # Fiet Bassa Marea SW
    return auto(L=4.5, W=1.72, g=0.27, belt=0.93, roof=1.48, r=0.31, hood=1.05, trunk=0.0, ws=0.55, rs=0.12, tondo=0.12, muso=0.2)


def alfa():                          # Alfa Remo 157: bassa e lunga
    return auto(L=4.43, W=1.75, g=0.24, belt=0.88, roof=1.4, r=0.32, hood=1.25, trunk=0.8, ws=0.62, rs=0.5, tondo=0.16, muso=0.28, rientro=0.15)


def cinqueporte():                   # Maserotti Cinqueporte / Lancetta Tesi
    return auto(L=4.9, W=1.82, g=0.26, belt=0.92, roof=1.42, r=0.33, hood=1.35, trunk=0.95, ws=0.6, rs=0.5)


def limousine():                     # Mercedez Classe Z Limousine
    return auto(L=5.6, W=1.86, g=0.27, belt=0.95, roof=1.46, r=0.33, hood=1.4, trunk=1.0, ws=0.6, rs=0.5)


def taxi():                          # Taxi Lecce: berlina bianca con l'insegna sul tetto
    return auto(L=4.4, W=1.72, g=0.26, belt=0.92, roof=1.4, r=0.31, hood=1.15, trunk=0.85, ws=0.55, rs=0.45,
              tinta="bianco_auto")


def pickup():                        # Mitsubushi L201
    return auto(L=5.0, W=1.75, g=0.42, belt=1.1, roof=1.72, r=0.36, hood=1.15, trunk=2.0, ws=0.42, rs=0.05,
                fo=0.85, ro=1.1, pickup=True, porte=2, tondo=0.06, muso=0.12)


def campagnolo():                    # Fiet Campagnolo: fuoristrada squadrato con cappotta di tela
    L, W, r = 3.8, 1.6, 0.36
    xs = auto(L=L, W=W, g=0.42, belt=1.0, roof=1.88, r=r, hood=1.0, trunk=0.0, ws=0.12, rs=0.0, fo=0.65, ro=0.6,
              cabina="telone", spigolo=0.03, porte=2, tondo=0.02, muso=0.06, rientro=0.02, fari="tondi2", paraurti="cromo")
    return xs


def ducatone():                      # Fiet Ducatone e furgoni in genere
    L, W, r = 5.0, 1.95, 0.34
    furgone(L, W, g=0.33, belt=1.05, roof=2.3, r=r, hood=0.7, ws=0.55)
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.85, -L / 2 + 1.0)


def scudetto():                      # Fiet Scudetto: furgoncino
    L, W, r = 4.5, 1.8, 0.31
    furgone(L, W, g=0.3, belt=0.98, roof=1.9, r=r, hood=0.85, ws=0.55)
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.8, -L / 2 + 0.85)


def ambulanza():                     # Ambulanza 118: furgone bianco, fascia e lampeggianti
    L, W, r = 5.4, 2.0, 0.34
    furgone(L, W, g=0.33, belt=1.05, roof=2.5, r=r, hood=0.7, ws=0.55, tinta="bianco_auto")
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.006), s * (W / 2 - 0.01)))
        kit.box("freccia", -L / 2 + 0.05, L / 2 - 0.9, 1.15, 1.3, d0, d1)
    kit.box("fanale", L / 2 - 1.0, L / 2 - 0.75, 2.5, 2.62, -0.5, 0.5)
    build("carrozzeria")
    return ruote(L, W, r, L / 2 - 0.85, -L / 2 + 1.1)


def camion_615():                    # Fiet 615 da campagna: muso lungo, cassone in legno
    return camion(L=5.9, W=2.05, g=0.62, r=0.44, cab_len=1.3, cab_h=2.35, hood=1.15, bed_h=0.45, telone=True)


def camion_682():                    # Fiet 682 Ribaltabile e camion in genere: cabina avanzata
    return camion(L=7.0, W=2.4, g=0.7, r=0.52, cab_len=1.7, cab_h=2.9, hood=0.0, bed_h=0.7, sponde="vernice")


def bus():                           # autobus delle Ferrovie del Sud Estremo
    L, W, r = 11.0, 2.5, 0.5
    g, belt, roof = 0.42, 1.25, 3.05
    kit.prism("bianco_auto", [(-L / 2, g), (L / 2, g), (L / 2, roof - 0.1), (L / 2 - 0.1, roof), (-L / 2 + 0.1, roof),
                              (-L / 2, roof - 0.1)], -W / 2, W / 2)
    for s in (1, -1):
        d0, d1 = sorted((s * (W / 2 + 0.008), s * (W / 2 - 0.02)))
        kit.box("vetro_auto", -L / 2 + 0.4, L / 2 - 0.3, belt, roof - 0.35, d0, d1)
        kit.box("verde_fse", -L / 2, L / 2, g + 0.25, g + 0.6, d0, d1)
    kit.box("vetro_auto", L / 2 - 0.01, L / 2 + 0.012, 1.0, roof - 0.25, -W / 2 + 0.1, W / 2 - 0.1)
    kit.box("vetro_auto", -L / 2 - 0.012, -L / 2 + 0.01, 1.6, roof - 0.35, -W / 2 + 0.2, W / 2 - 0.2)
    frontale(L, W, g + 0.02, 1.05)
    retro(L, W, g + 0.02, 1.0)
    specchietti(L / 2 - 0.1, 2.2, W)
    xf, xr = L / 2 - 2.5, -L / 2 + 3.0
    for x in (xf, xr):
        passaruota(x, r, W, depth=0.4)
    build("carrozzeria")
    return ruote(L, W, r, xf, xr, tw=0.32, inset=0.08)


def ape():                           # Piaggo Apetta Car: una ruota davanti, cabina e cassone
    L, W, r = 3.0, 1.35, 0.25
    g = 0.3
    x_cab0, x_cab1 = 0.3, 1.5
    # cabina tonda davanti
    kit.prism("vernice", [(x_cab0, g), (x_cab1 - 0.1, g), (x_cab1, g + 0.35), (x_cab1, 1.0), (x_cab1 - 0.25, 1.72),
                          (x_cab0, 1.75)], -0.62, 0.62)
    kit.prism("vetro_auto", [(x_cab1 - 0.02, 1.02), (x_cab1 + 0.012, 1.02), (x_cab1 - 0.22, 1.6), (x_cab1 - 0.25, 1.6)],
              -0.5, 0.5)
    for s in (1, -1):
        d0, d1 = sorted((s * 0.628, s * 0.6))
        kit.box("vetro_auto", x_cab0 + 0.2, x_cab1 - 0.35, 1.0, 1.55, d0, d1)
    kit.box("fanale", x_cab1 - 0.02, x_cab1 + 0.01, 0.75, 0.9, -0.1, 0.1)
    # cassone
    kit.box("plastica", -L / 2, x_cab0, g, g + 0.08, -0.3, 0.3)
    kit.box("vernice", -L / 2, x_cab0 - 0.05, g + 0.25, g + 0.32, -W / 2, W / 2)
    for d0, d1 in ((W / 2 - 0.04, W / 2), (-W / 2, -W / 2 + 0.04)):
        kit.box("vernice", -L / 2, x_cab0 - 0.05, g + 0.32, g + 0.72, d0, d1)
    kit.box("vernice", -L / 2, -L / 2 + 0.04, g + 0.32, g + 0.72, -W / 2, W / 2)
    for s in (1, -1):
        d0, d1 = sorted((s * 0.2, s * 0.35))
        kit.box("fanale_rosso", -L / 2 - 0.012, -L / 2 + 0.01, g + 0.4, g + 0.5, d0, d1)
    build("carrozzeria")
    xf, xr, dr = x_cab1 - 0.15, -L / 2 + 0.6, W / 2 - 0.2
    return ruote(L, W, r, xf, xr, tw=0.07, pairs=[(xf, 0.04), (xf, -0.04), (xr, dr), (xr, -dr)])


def vespetta(cassetta=False):        # Piaggo Vespetta: scudo, pedana, scocca tonda dietro
    L, r = 1.8, 0.2
    w = 0.34
    kit.prism("vernice", [(0.5, 0.25), (0.62, 0.25), (0.7, 1.0), (0.62, 1.05), (0.55, 0.5)], -w, w)        # scudo
    kit.box("vernice", -0.35, 0.6, 0.22, 0.3, -0.2, 0.2)                                                      # pedana
    kit.prism("vernice", [(-0.82, 0.32), (-0.3, 0.3), (-0.25, 0.55), (-0.4, 0.78), (-0.75, 0.78), (-0.88, 0.6)], -w, w)
    kit.box("plastica", -0.75, -0.25, 0.78, 0.86, -0.15, 0.15)                                                # sella
    kit.tube("ferro", (0.66, 0.4, 0), (0.62, 1.05, 0), 0.03, seg=6)                                           # sterzo
    kit.tube("plastica", (0.62, 1.07, -0.35), (0.62, 1.07, 0.35), 0.02, seg=6)                                # manubrio
    kit.box("vernice", 0.55, 0.72, 1.0, 1.12, -0.1, 0.1)
    kit.box("fanale", 0.71, 0.73, 1.03, 1.1, -0.05, 0.05)
    kit.box("fanale_rosso", -0.89, -0.87, 0.62, 0.68, -0.06, 0.06)
    if cassetta:                                                                                              # Vespetta Pizza
        kit.box("bianco_auto", -0.95, -0.45, 0.86, 1.25, -0.25, 0.25)
    build("carrozzeria")
    xf, xr = 0.72, -0.62
    return ruote(L, 0.4, r, xf, xr, tw=0.06, pairs=[(xf, 0.031), (xf, -0.031), (xr, 0.031), (xr, -0.031)])


def moto():                          # Ducatti, Moto Guzzo, Aprilla, Cagivo
    r = 0.31
    xf, xr = 0.72, -0.7
    kit.prism("vernice", [(-0.05, 0.82), (0.45, 0.85), (0.55, 1.0), (0.05, 1.05), (-0.15, 0.95)], -0.17, 0.17)  # serbatoio
    kit.prism("plastica", [(-0.75, 0.85), (-0.15, 0.85), (-0.15, 0.95), (-0.7, 0.98)], -0.14, 0.14)              # sella
    kit.prism("vernice", [(-0.95, 0.8), (-0.7, 0.85), (-0.7, 0.98), (-0.98, 0.95)], -0.1, 0.1)                   # codino
    kit.box("cerchione", -0.25, 0.35, 0.35, 0.8, -0.16, 0.16)                                                     # motore
    kit.tube("ferro", (-0.2, 0.55, 0), (xr, r, 0), 0.04, seg=6)                                                  # forcellone
    for d in (0.08, -0.08):
        kit.tube("cerchione", (xf, r, d), (0.52, 1.05, d), 0.025, seg=6)                                         # forcella
    kit.tube("plastica", (0.5, 1.1, -0.36), (0.5, 1.1, 0.36), 0.02, seg=6)
    kit.box("fanale", 0.6, 0.68, 0.95, 1.07, -0.08, 0.08)
    kit.box("fanale_rosso", -0.99, -0.97, 0.85, 0.9, -0.05, 0.05)
    kit.tube("cerchione", (-0.1, 0.35, 0.17), (-0.95, 0.45, 0.17), 0.045, seg=6)                                 # marmitta
    build("carrozzeria")
    return ruote(2.0, 0.4, r, xf, xr, tw=0.07, pairs=[(xf, 0.036), (xf, -0.036), (xr, 0.036), (xr, -0.036)])


def trattore():                      # Lamborghina Trattore R1: ruote grandi dietro, cofano stretto
    rf, rr = 0.42, 0.72
    xf, xr = 1.1, -0.5
    kit.prism("vernice", [(-0.2, 0.55), (1.65, 0.6), (1.7, 1.25), (-0.2, 1.35)], -0.38, 0.38)            # cofano
    kit.box("fanale", 1.69, 1.72, 1.0, 1.15, -0.25, 0.25)
    kit.box("plastica", -0.75, -0.2, 0.5, 0.9, -0.5, 0.5)                                                 # posto guida
    kit.box("plastica", -0.75, -0.4, 0.9, 1.3, -0.3, 0.3)                                                 # sedile
    for s in (1, -1):
        d0, d1 = sorted((s * 0.62, s * 1.08))
        kit.half_disc("vernice", xr, rr, rr + 0.1, d0, d1, seg=8)                                         # parafanghi
        kit.tube("ferro", (-0.85, 0.9, s * 0.55), (-0.85, 2.4, s * 0.55), 0.04, seg=6)                    # roll-bar
    kit.tube("ferro", (-0.85, 2.4, -0.55), (-0.85, 2.4, 0.55), 0.04, seg=6)
    kit.tube("ferro", (1.2, 1.25, 0.2), (1.2, 1.9, 0.2), 0.05, seg=6)                                     # scarico
    kit.tube("plastica", (-0.1, 1.2, 0), (0.05, 1.6, 0), 0.03, seg=6)                                     # volante
    build("carrozzeria")
    pairs = [(xf, 0.62), (xf, -0.62), (xr, 0.85), (xr, -0.85)]
    out = []
    for i, (x, d) in enumerate(pairs):
        r, tw = (rf, 0.22) if i < 2 else (rr, 0.38)
        kit.disc("gomma", x, r, r, d - tw / 2, d + tw / 2, seg=14)
        s = 1 if d > 0 else -1
        kit.disc("vernice", x, r, r * 0.6, d + s * tw / 2, d + s * (tw / 2 + 0.01), seg=10)
        out.append(build("Ruota%d" % i))
    return out


VEICOLI = {
    # tipi (usati per gli id senza modello proprio)
    "auto": berlina, "furgone": ducatone, "camion": camion_682, "bus": bus, "ape": ape, "moto": moto,
    "trattore": trattore,
    # id di veicoli.json con un modello proprio
    "410": pandora, "436": duo, "547": primula, "546": duo, "404": bassa_marea, "479": bassa_marea,
    "516": alfa, "405": alfa, "551": alfa, "466": duo, "580": cinqueporte, "421": cinqueporte, "409": limousine,
    "420": taxi, "422": pickup, "543": pickup, "400": campagnolo, "418": ducatone, "482": scudetto,
    "440": ducatone, "498": ducatone, "499": scudetto, "416": ambulanza, "478": camion_615, "455": camion_682,
    "431": bus, "437": bus, "600": ape, "462": vespetta, "448": lambda: vespetta(cassetta=True), "531": trattore,
}


# ---- costruzione ed esportazione ------------------------------------------------
def costruisci(fn):
    kit.start()
    fn()
    objs = list(kit.collection().objects)
    for o in objs:
        o.rotation_euler = (0, 0, -math.pi / 2)    # muso da +X a -Y (in Unity: +Z)
    bpy.context.view_layer.update()
    for o in objs:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if o.name.startswith("Ruota"):
            bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    return objs


def esporta(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_ALL", add_leaf_bones=False, bake_anim=False,
                             mesh_smooth_type="FACE")
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"[veicolo] {name}: {tris} triangoli")


def anteprima(names, path):
    """i veicoli su due file, visti di tre quarti, sotto il sole del Salento."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rows = [names] if len(names) <= 5 else [names[: (len(names) + 1) // 2], names[(len(names) + 1) // 2:]]
    width = 0.0
    for row_i, row in enumerate(rows):
        x = 0.0
        for n in row:
            objs = costruisci(VEICOLI[n])
            pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
            length = max(p.y for p in pts) - min(p.y for p in pts)
            x += length * 0.45 + 1.0
            pivot = bpy.data.objects.new(n, None)
            kit.collection().objects.link(pivot)
            for o in objs:
                o.parent = pivot
                o.name = n + "_" + o.name
                for m in o.data.materials:        # nomi unici: build() ricrea i materiali con lo stesso nome
                    m.name = n + "|" + m.name
            pivot.rotation_euler = (0, 0, math.radians(-40))
            pivot.location = (x, -row_i * 9.0, 0)
            x += length * 0.45 + 1.0
            kit.collection().name = "fatto_" + n
        width = max(width, x)
    for m in bpy.data.materials:
        if m.name.split("|")[-1].startswith("vernice"):
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.1, 0.08, 1)
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=600, location=(width / 2, 0, 0))
    ground = bpy.context.object
    gm = bpy.data.materials.new("terra")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.40, 0.37, 1)
    ground.data.materials.append(gm)
    sun = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width * 1.08
    cy = -(len(rows) - 1) * 4.5
    cam.location = (width / 2, cy - 60 * math.cos(math.radians(35)), 60 * math.sin(math.radians(35)))
    cam.rotation_euler = (math.radians(55), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.world = bpy.data.worlds.new("cielo")
    scene.world.color = (0.55, 0.6, 0.7)
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = 2400, 900
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args[:1] == ["anteprima"]:
        names = args[1:] or ["410", "436", "auto", "516", "404", "420", "422", "400", "418", "416", "478", "455",
                             "bus", "600", "462", "moto", "531"]
        out = os.environ.get("ANTEPRIMA") or os.path.join(ROOT, "Docs", "Salento", "veicoli_anteprima.png")
        anteprima(names, out)
    else:
        for name in args or VEICOLI:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = costruisci(VEICOLI[name])
            esporta(name, objs)
