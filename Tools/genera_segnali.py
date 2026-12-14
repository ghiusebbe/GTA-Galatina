#!/usr/bin/env python3
"""
Disegna i segnali stradali italiani (forme e colori del Regolamento del Codice della strada) per i cartelli dei paesi.

    python3 Tools/genera_segnali.py        (serve Pillow)

Scrive in Assets/Salento/Resources/Salento/:
  Textures/segnali.png        8 x 4 caselle da 128 px (la sagoma la ritaglia Segnaletica.cs)
  Textures/segnali_terra.png  la scritta STOP sull'asfalto
  Cartelli/paese_<id>.png     cartello di inizio centro abitato
  segnali.json                per ogni segnale: casella, lato della casella in metri, lati della sagoma (3, 4, 8, 12 = tondo, 2 = ZTL)
Dove vanno messi lo decide Tools/viabilita.py; li monta Scripts/World/Segnaletica.cs.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genera_cartelli import RES, carattere  # noqa: E402

L = 512                                       # si disegna a 512 e si rimpicciolisce a 128
ROSSO, BLU, BIANCO, NERO, GIALLO = (200, 16, 30), (0, 78, 158), (250, 250, 250), (18, 18, 18), (250, 200, 20)
LIMITI, ALTEZZE = (20, 30, 40, 60, 70, 80, 90), (2.3, 2.8, 3.0, 3.5, 4.0)


def tela():
    im = Image.new("RGBA", (L, L), (128, 128, 128, 0))
    return im, ImageDraw.Draw(im)


def cerchio(d, r, colore, c=(256, 256)):
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=colore)


def testo(d, t, alto, colore, c=(256, 256), largo=None):
    f = carattere(alto / 0.7)
    while largo and f.getlength(t) > largo:
        alto *= 0.95
        f = carattere(alto / 0.7)
    d.text((c[0], c[1] + alto / 2), t, font=f, fill=colore, anchor="ms")


def gira(pts, gradi, c=(256, 256)):
    a = math.radians(gradi)
    return [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]


FRECCIA = [(0, -165), (95, -55), (34, -55), (34, 165), (-34, 165), (-34, -55), (-95, -55)]


def freccia(d, gradi, colore, scala=1.0):
    d.polygon(gira([(x * scala, y * scala) for x, y in FRECCIA], gradi), fill=colore)


def curva(d, lato, colore):
    """Freccia che sale dal basso e gira: lato +1 destra, -1 sinistra."""
    s = lambda x, y: (256 + lato * x, y)
    d.polygon([s(-75, 400), s(-75, 250), s(-60, 205), s(-20, 185), s(35, 185), s(35, 130), s(135, 215), s(35, 300), s(35, 247),
               s(-8, 247), s(-15, 262), s(-15, 400)], fill=colore)


def inversione(d, colore):
    d.arc((170, 130, 330, 290), 180, 360, fill=colore, width=48)
    d.rectangle((282, 208, 330, 390), fill=colore)
    d.polygon([(124, 210), (264, 210), (194, 310)], fill=colore)


def divieto(d, sbarra=True):
    """Cerchio bianco bordato di rosso; la sbarra va messa dopo il simbolo con sbarra()."""
    cerchio(d, 250, BIANCO)
    cerchio(d, 242, ROSSO)
    cerchio(d, 190, BIANCO)


def sbarra(d, gradi=-45, larga=40):
    d.polygon(gira([(-195, -larga / 2), (195, -larga / 2), (195, larga / 2), (-195, larga / 2)], gradi + 90), fill=ROSSO)


def triangolo(d, giu=False):
    """Triangolo di pericolo, o rovesciato (precedenza)."""
    for r, col in ((1.0, BIANCO), (0.965, ROSSO), (0.70, BIANCO)):
        p = [(0, -290 * r), (251 * r, 145 * r), (-251 * r, 145 * r)]
        if giu:
            p = [(x, -y) for x, y in p]
        d.polygon([(256 + x, (200 if giu else 312) + y) for x, y in p], fill=col)


def quadro(d, colore=BLU):
    d.rounded_rectangle((4, 4, 508, 508), 36, fill=BIANCO)
    d.rounded_rectangle((16, 16, 496, 496), 28, fill=colore)


def omino(d, x, y, s, colore):
    """Pedone che cammina verso sinistra."""
    P = lambda *q: [(x + a * s, y + b * s) for a, b in q]
    cx, cy = x + 2 * s, y - 88 * s
    d.ellipse((cx - 15 * s, cy - 15 * s, cx + 15 * s, cy + 15 * s), fill=colore)
    d.polygon(P((-12, -68), (20, -70), (24, -5), (-10, -5)), fill=colore)
    d.line(P((4, -10), (-22, 35), (-44, 78)), fill=colore, width=int(17 * s), joint="curve")
    d.line(P((12, -10), (26, 35), (48, 76)), fill=colore, width=int(17 * s), joint="curve")
    d.line(P((-4, -60), (-32, -30), (-46, -8)), fill=colore, width=int(11 * s), joint="curve")
    d.line(P((16, -60), (38, -32), (44, -6)), fill=colore, width=int(11 * s), joint="curve")


def auto(d, x, y, s, colore):
    """Auto vista da dietro."""
    R = lambda a, b, c, e: (x + a * s, y + b * s, x + c * s, y + e * s)
    d.polygon([(x + a * s, y + b * s) for a, b in ((-34, -50), (34, -50), (50, 0), (-50, 0))], fill=colore)
    d.rectangle(R(-56, -4, 56, 44), fill=colore)
    d.rectangle(R(-50, 40, -28, 64), fill=colore)
    d.rectangle(R(28, 40, 50, 64), fill=colore)
    d.polygon([(x + a * s, y + b * s) for a, b in ((-26, -42), (26, -42), (34, -8), (-34, -8))], fill=BIANCO)


def camion(d, colore):
    d.rectangle((205, 190, 385, 300), fill=colore)
    d.polygon([(122, 250), (145, 212), (196, 212), (196, 300), (122, 300)], fill=colore)
    d.polygon([(136, 250), (152, 224), (176, 224), (176, 250)], fill=BIANCO)
    for x in (160, 290, 345):
        cerchio(d, 27, BIANCO, (x, 305))
        cerchio(d, 21, colore, (x, 305))


def sagoma(nome):
    return {"stop": 8, "precedenza": -3, "dosso": 3, "senso_unico": 4, "pedoni": 4, "fermata": 4, "ztl": 2}.get(nome, 12)


def disegni():
    def s(nome, metri, f):
        im, d = tela()
        f(d)
        fatti.append((nome, metri, im))
    fatti = []

    def stop(d):
        for r, c in ((254, BIANCO), (240, ROSSO)):
            d.polygon([(256 + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4) * 0.985,
                        256 + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4) * 0.985) for k in range(8)], fill=c)
        testo(d, "STOP", 150, BIANCO, largo=410)

    def accesso(d):
        cerchio(d, 250, BIANCO)
        cerchio(d, 242, ROSSO)
        d.rectangle((76, 212, 436, 300), fill=BIANCO)

    def sosta(doppia):
        def f(d):
            cerchio(d, 250, BIANCO)
            cerchio(d, 242, ROSSO)
            cerchio(d, 195, BLU)
            sbarra(d, 135)
            if doppia:
                sbarra(d, 45)
        return f

    def obbligo(f):
        def g(d):
            cerchio(d, 250, BIANCO)
            cerchio(d, 240, BLU)
            f(d)
        return g

    def vieta(f, gradi=-45):
        def g(d):
            divieto(d)
            f(d)
            sbarra(d, gradi)
        return g

    def rotatoria(d):
        for k in range(3):
            a = -90 + k * 120
            d.arc((126, 126, 386, 386), a + 22, a + 100, fill=BIANCO, width=52)
            b = math.radians(a + 14)
            px, py = 256 + 104 * math.cos(b), 256 + 104 * math.sin(b)
            t = a + 14 - 90                     # antiorario
            d.polygon([(px + u * math.cos(math.radians(t)) - v * math.sin(math.radians(t)),
                        py + u * math.sin(math.radians(t)) + v * math.cos(math.radians(t))) for u, v in ((62, 0), (-22, -62), (-22, 62))], fill=BIANCO)

    def pedoni(d):
        quadro(d)
        d.polygon([(256, 60), (470, 430), (42, 430)], fill=BIANCO)
        for k in range(5):
            x = 130 + k * 56
            d.polygon([(x, 415), (x + 28, 415), (x + 34, 380), (x + 8, 380)], fill=NERO)
        omino(d, 258, 290, 1.12, NERO)

    def fermata(d):
        quadro(d)
        d.rounded_rectangle((70, 70, 442, 330), 22, fill=BIANCO)
        d.rounded_rectangle((105, 125, 407, 262), 26, fill=NERO)
        for k in range(4):
            d.rectangle((122 + k * 70, 144, 178 + k * 70, 196), fill=BIANCO)
        for x in (165, 345):
            cerchio(d, 27, NERO, (x, 266))
            cerchio(d, 12, BIANCO, (x, 266))
        testo(d, "FERMATA", 70, BIANCO, (256, 412), 420)

    def ztl(d):
        d.rounded_rectangle((90, 4, 422, 508), 22, fill=NERO)
        d.rounded_rectangle((96, 10, 416, 502), 18, fill=BIANCO)
        cerchio(d, 112, ROSSO, (256, 140))
        cerchio(d, 86, BIANCO, (256, 140))
        for k, t in enumerate(("ZONA", "TRAFFICO", "LIMITATO")):
            testo(d, t, 48, NERO, (256, 310 + k * 72), 290)

    def sorpasso(d):
        divieto(d)
        auto(d, 186, 250, 1.05, ROSSO)
        auto(d, 326, 250, 1.05, NERO)

    def dosso(d):
        triangolo(d)
        d.chord((176, 290, 336, 450), 180, 360, fill=NERO)
        d.rectangle((140, 366, 372, 386), fill=NERO)

    def senso(d):
        quadro(d)
        freccia(d, 0, BIANCO, 1.2)

    s("stop", 0.75, stop)
    s("precedenza", 0.85, lambda d: triangolo(d, True))
    s("divieto_accesso", 0.62, accesso)
    s("senso_unico", 0.6, senso)
    s("divieto_transito", 0.62, divieto)
    s("divieto_sosta", 0.62, sosta(False))
    s("divieto_fermata", 0.62, sosta(True))
    s("obbligo_dritto", 0.62, obbligo(lambda d: freccia(d, 0, BIANCO)))
    s("obbligo_destra", 0.62, obbligo(lambda d: curva(d, 1, BIANCO)))
    s("obbligo_sinistra", 0.62, obbligo(lambda d: curva(d, -1, BIANCO)))
    s("vieta_destra", 0.62, vieta(lambda d: curva(d, 1, NERO), 45))
    s("vieta_sinistra", 0.62, vieta(lambda d: curva(d, -1, NERO)))
    s("vieta_inversione", 0.62, vieta(lambda d: inversione(d, NERO)))
    s("rotatoria", 0.62, obbligo(rotatoria))
    s("pedoni", 0.6, pedoni)
    s("fermata", 0.6, fermata)
    s("ztl", 0.95, ztl)
    s("no_camion", 0.62, lambda d: (divieto(d), camion(d, NERO)))
    s("no_sorpasso", 0.62, sorpasso)
    s("dosso", 0.85, dosso)
    for v in LIMITI:
        s(f"limite_{v}", 0.62, lambda d, v=v: (divieto(d), testo(d, str(v), 190, NERO)))
    for v in ALTEZZE:
        def alt(d, v=v):
            divieto(d)
            testo(d, f"{v:g} m".replace(".", ","), 92, NERO, largo=300)
            d.polygon([(256, 180), (222, 112), (290, 112)], fill=NERO)
            d.polygon([(256, 332), (222, 400), (290, 400)], fill=NERO)
        s(f"altezza_{int(v * 10)}", 0.62, alt)
    return fatti


def a_terra():
    """STOP: lettere alte e strette, da leggere di scorcio (la casella è 1,8 x 1,8 m)."""
    f = carattere(150, 900)
    t = Image.new("L", (int(f.getlength("STOP")) + 6, 160), 0)
    ImageDraw.Draw(t).text((3, 133), "STOP", font=f, fill=255, anchor="ls")
    t = t.crop(t.getbbox()).resize((240, 240), Image.LANCZOS)
    im = Image.new("RGBA", (256, 256), BIANCO + (0,))
    im.paste(BIANCO + (255,), (8, 8), t)
    return im


def paese(nome):
    im = Image.new("RGB", (512, 128), BIANCO)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, 506, 122), 14, outline=NERO, width=5)
    testo(d, nome.upper(), 52, NERO, (256, 64), 450)
    return im.resize((256, 64), Image.LANCZOS)


def main():
    atlante = Image.new("RGB", (1024, 512), BIANCO)
    elenco = []
    for i, (nome, metri, im) in enumerate(disegni()):
        assert i < 32
        p = im.resize((128, 128), Image.LANCZOS)
        atlante.paste(p, (i % 8 * 128, i // 8 * 128), p)
        elenco.append({"k": nome, "c": i, "m": metri, "f": sagoma(nome)})
    atlante.save(os.path.join(RES, "Textures", "segnali.png"))
    a_terra().save(os.path.join(RES, "Textures", "segnali_terra.png"))
    for t in json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))["towns"]:
        paese(t["name"]).save(os.path.join(RES, "Cartelli", f"paese_{t['id']}.png"))
    json.dump({"segni": elenco}, open(os.path.join(RES, "segnali.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(elenco), "segnali")


if __name__ == "__main__":
    main()
