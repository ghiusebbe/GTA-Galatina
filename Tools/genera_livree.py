"""Livree dei veicoli di Modelli/veicoli_esterni.py: disegni in metri (100 px = 1 m) che lo script stampa sulla carrozzeria.
  *_fianco.png: il fianco sinistro visto da fuori, muso a sinistra (in basso a sinistra = davanti, a terra);
  *_fianco_dx.png: il fianco destro visto da fuori, muso a destra (le scritte si leggono dritte su tutti e due).
  *_cofano.png: visto dall'alto, muso in basso; la colonna centrale = asse dell'auto.
Uso (sessione cloud, serve Pillow): python3 Tools/genera_livree.py  ->  Modelli/veicoli_esterni/livrea_*.png"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Modelli", "veicoli_esterni")
FONT = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Hud", "PassionOne-Bold.ttf")
PX = 100
BIANCO, ROSSO, BLU = (236, 236, 230, 255), (184, 16, 14, 255), (28, 44, 96, 255)


def tela(lung, alt):
    img = Image.new("RGBA", (round(lung * PX), round(alt * PX)), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def y(img, z):            # da metri da terra a riga dell'immagine
    return img.height - z * PX


def scritta(d, img, testo, x0, x1, z0, z1, col):
    """Testo che sta nel riquadro x0..x1 (metri dal muso) e z0..z1 (metri da terra), centrato."""
    h = int((z1 - z0) * PX)
    f = ImageFont.truetype(FONT, h)
    while d.textlength(testo, font=f) > (x1 - x0) * PX and h > 6:
        h -= 1
        f = ImageFont.truetype(FONT, h)
    w = d.textlength(testo, font=f)
    a, b = f.getbbox(testo)[1], f.getbbox(testo)[3]
    cx = (x0 + x1) / 2 * PX
    cy = (y(img, z1) + y(img, z0)) / 2
    d.text((cx - w / 2, cy - (a + b) / 2), testo, font=f, fill=col)


class Fianco:
    """Disegna lo stesso fianco a sinistra e a destra: x in metri dal muso, z in metri da terra."""
    def __init__(self, lung, alt):
        self.lung = lung
        self.sx, self.dsx = tela(lung, alt)
        self.dx, self.ddx = tela(lung, alt)

    def _x(self, x, destra):
        return self.lung - x if destra else x

    def banda(self, x0, x1, z0, z1, col):
        for img, d, destra in ((self.sx, self.dsx, False), (self.dx, self.ddx, True)):
            a, b = sorted((self._x(x0, destra), self._x(x1, destra)))
            d.rectangle((a * PX, y(img, z1), b * PX, y(img, z0)), fill=col)

    def scritta(self, testo, x0, x1, z0, z1, col):
        for img, d, destra in ((self.sx, self.dsx, False), (self.dx, self.ddx, True)):
            a, b = sorted((self._x(x0, destra), self._x(x1, destra)))
            scritta(d, img, testo, a, b, z0, z1, col)

    def emblema(self, percorso, x, z, largo):
        """Un disegno PNG (stemma) centrato in x, z, dritto su tutti e due i fianchi."""
        lato = round(largo * PX)
        fig = Image.open(percorso).convert("RGBA").resize((lato, lato), Image.LANCZOS)
        for img, destra in ((self.sx, False), (self.dx, True)):
            img.alpha_composite(fig, (round(self._x(x, destra) * PX - lato / 2), round(y(img, z) - lato / 2)))

    def onda(self, x0, z0, x1, z1, alta, gobba, col):
        """Pennellata a onda da (x0, z0) a (x1, z1): si gonfia al centro fino a `alta` metri e finisce a punta; `gobba` = quanto ondeggia."""
        k, n = 4, 60                                                          # disegnata quattro volte piu' grande: i bordi vengono morbidi
        t = [i / n for i in range(n + 1)]
        asse = [z0 + (z1 - z0) * u + gobba * math.sin(2 * math.pi * u) for u in t]
        mezzo = [alta / 2 * math.sin(math.pi * u ** 0.8) for u in t]
        giro = [(x0 + (x1 - x0) * u, a + m) for u, a, m in zip(t, asse, mezzo)] + [(x0 + (x1 - x0) * u, a - m) for u, a, m in zip(t, asse, mezzo)][::-1]
        for img, destra in ((self.sx, False), (self.dx, True)):
            maschera = Image.new("L", (img.width * k, img.height * k), 0)
            ImageDraw.Draw(maschera).polygon([(self._x(x, destra) * PX * k, y(img, z) * k) for x, z in giro], fill=255)
            velo = Image.new("RGBA", img.size, col)
            velo.putalpha(maschera.resize(img.size, Image.LANCZOS))
            img.alpha_composite(velo)

    def salva(self, nome):
        self.sx.save(os.path.join(OUT, nome + "_fianco.png"))
        self.dx.save(os.path.join(OUT, nome + "_fianco_dx.png"))


def carabinieri():
    """Gazzella: blu notte (lo mette lo script), tetto bianco, banda rossa lungo il fianco,
    CARABINIERI bianco sulla portiera e sul cofano, 112 sul parafango dietro."""
    f = Fianco(4.0, 1.7)
    f.banda(0, 4.0, 0.54, 0.59, ROSSO)                       # banda rossa, da muso a coda
    f.scritta("CARABINIERI", 1.10, 2.90, 0.63, 0.79, BIANCO)  # sulla portiera
    f.scritta("112", 3.20, 3.70, 0.63, 0.77, BIANCO)          # parafango dietro
    f.salva("livrea_carabinieri")
    img, d = tela(2.0, 2.0)                                   # cofano: larghezza 2 m (asse al centro), 2 m dal muso
    scritta(d, img, "CARABINIERI", 0.38, 1.62, 0.35, 0.52, BIANCO)
    img.save(os.path.join(OUT, "livrea_carabinieri_cofano.png"))


def furgone_pasticceria():
    """Furgone 588: l'adesivo della Pasticceria De Paolis (fittizia) sul cassone."""
    f = Fianco(4.4, 2.3)
    f.scritta("Pasticceria De Paolis", 1.85, 4.05, 1.36, 1.62, BLU)
    f.banda(2.05, 3.85, 1.29, 1.31, ROSSO)
    f.scritta("pasticciotti a domicilio", 2.05, 3.85, 1.13, 1.26, ROSSO)
    f.scritta("GALATINA", 2.45, 3.45, 0.96, 1.08, BLU)
    f.salva("livrea_furgone_pasticceria")


def ambulanza():
    """Ambulanza 416 (118): bianca, banda arancio fluorescente con riga blu lungo il fianco, 118 blu sul vano
    sanitario, AMBULANZA scritto al contrario sul cofano (si legge giusto nello specchietto di chi sta davanti)."""
    arancio, blu = (255, 92, 18, 255), (22, 58, 156, 255)
    f = Fianco(5.3, 2.4)
    f.banda(0.12, 5.12, 0.86, 1.10, arancio)
    f.banda(0.12, 5.12, 1.13, 1.17, blu)
    f.scritta("EMERGENZA SANITARIA", 1.30, 3.45, 0.90, 1.06, BIANCO)
    f.scritta("118", 3.95, 4.85, 1.32, 1.84, blu)
    f.salva("livrea_ambulanza")
    img, d = tela(2.0, 2.0)
    scritta(d, img, "AMBULANZA", 0.40, 1.60, 0.14, 0.40, ROSSO)
    ImageOps.mirror(img).save(os.path.join(OUT, "livrea_ambulanza_cofano.png"))


def polizia():
    """Pantera 415: azzurro Polizia (lo mette lo script), banda bianca lungo il fianco con POLIZIA blu,
    113 bianco sul parafango dietro, POLIZIA bianco sul cofano."""
    blu = (20, 44, 104, 255)
    f = Fianco(4.7, 1.6)
    f.banda(0.05, 4.55, 0.50, 0.78, BIANCO)
    f.banda(0.05, 4.55, 0.48, 0.50, ROSSO)                    # filo rosso sotto la banda
    f.scritta("POLIZIA", 1.55, 3.35, 0.53, 0.76, blu)
    f.scritta("113", 3.55, 4.00, 0.81, 0.95, BIANCO)
    f.salva("livrea_polizia")
    img, d = tela(2.0, 2.0)
    scritta(d, img, "POLIZIA", 0.50, 1.50, 0.34, 0.54, BIANCO)
    img.save(os.path.join(OUT, "livrea_polizia_cofano.png"))


def taxi():
    """Taxi 420: bianco; sulle portiere davanti TAXI e COMUNE DI LECCE, il numero della licenza dietro;
    l'insegna TAXI sul tetto (nero su giallo chiaro, la monta lo script)."""
    nero = (24, 24, 28, 255)
    f = Fianco(4.6, 1.6)
    f.scritta("TAXI", 1.45, 2.30, 0.71, 0.92, nero)
    f.scritta("COMUNE DI LECCE", 1.35, 2.40, 0.57, 0.68, nero)
    f.scritta("37", 2.80, 3.25, 0.64, 0.86, nero)
    f.salva("livrea_taxi")
    img = Image.new("RGBA", (256, 64), (250, 226, 90, 255))
    d = ImageDraw.Draw(img)
    fnt = ImageFont.truetype(FONT, 54)
    w = d.textlength("TAXI", font=fnt)
    a, b = fnt.getbbox("TAXI")[1], fnt.getbbox("TAXI")[3]
    d.text(((256 - w) / 2, (64 - a - b) / 2), "TAXI", font=fnt, fill=nero)
    img.save(os.path.join(OUT, "livrea_taxi_insegna.png"))


def corriere():
    """Autobus 431 e Pullman 437 delle Ferrovie del Sud Estremo (inventate): azzurri (il colore lo mette lo script), nome della compagnia
    bianco e il suo emblema. 200 px = 1 m ("px": 200 nella voce): sui dodici metri l'emblema a 100 verrebbe impastato."""
    global PX
    PX = 200
    emblema = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "Marche", "ferrovie_del_sud_estremo.png")
    f = Fianco(12.2, 3.2)
    f.emblema(emblema, 2.78, 1.510, 0.50)
    f.scritta("FERROVIE DEL SUD ESTREMO", 6.55, 9.35, 1.42, 1.66, BIANCO)
    f.salva("livrea_autobus")
    f = Fianco(12.2, 3.2)                                       # Pullman: emblema grande fra le ruote, due onde sotto i vetri, nome in coda
    f.emblema(emblema, 4.17, 0.90, 0.78)
    f.onda(2.60, 1.86, 5.10, 1.60, 0.15, 0.035, BIANCO)
    f.onda(3.90, 1.90, 6.05, 1.68, 0.12, 0.030, (150, 205, 236, 255))
    f.scritta("FERROVIE DEL SUD ESTREMO", 7.45, 10.75, 1.74, 2.02, BIANCO)
    f.salva("livrea_pullman")
    PX = 100


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    carabinieri()
    furgone_pasticceria()
    ambulanza()
    polizia()
    taxi()
    corriere()
    print("livree in", OUT)
