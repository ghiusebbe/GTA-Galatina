#!/usr/bin/env python3
"""
La Gym: le stanze di prova delle meccaniche (piano in Docs/Salento/GYM.md).

    python3 Tools/genera_gym.py            # scrive Resources/Salento/gym.json, le tre texture a quadretti e la pianta per il radar
    python3 Tools/genera_gym.py --prova    # controlla soltanto, non scrive niente

Tutto quello che c'è nella Gym nasce qui: misure, posti, scritte ed esito che ci si aspetta da ogni ostacolo.
Per guardarla: Tools/anteprima_gym.py (Blender).

Coordinate del gioco: x verso est, y in alto, z verso nord, in metri; (0, 0, 0) è il centro dell'atrio.
Angoli in gradi come in Unity: 0 guarda a nord, 90 a est.

gym.json
  stanze   id, numero, nome, tappa, riquadro [x0, z0, x1, z1], arrivo [x, z, angolo] (dove si compare), cosa
  strade   id, tipo (il fondo), larghezza, punti [x, z, x, z...]
  pezzi    s stanza, f forma, m materiale, p [x, y, z] centro della base, d misure, r angolo, g gruppo (un oggetto solo: sagoma, cono...)
             scatola   d = [larghezza x, altezza, profondità z]
             rampa     d = [larghezza, altezza, lunghezza]: sale verso l'angolo r
             cilindro  d = [raggio sotto, altezza, raggio sopra]
  scritte  s, t testo, p [x, y, z] centro, r da che parte guarda la scritta, h altezza delle lettere, c colore, terra = stesa sul pavimento
  arredi   s, n nome in Resources/Salento/Props, p, r
  mezzi    s, model (veicoli.json), p, r
  nemici   s, p, r, n quanti ce ne sono quando compare anche questo
  prove    id, s, tipo, valore, unita, atteso (true = ci deve riuscire), da [x, y, z] dove ci si mette, a [x, y, z] dove si deve arrivare
"""
import json
import math
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIS = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento")
CODICE = os.path.join(RADICE, "Assets", "Salento", "Scripts")

NOTA = "Scritto da Tools/genera_gym.py: non toccarlo a mano. Che cosa vuol dire ogni campo è scritto in cima a quel file."

gym = {"note": NOTA, "stanze": [], "strade": [], "pezzi": [], "scritte": [], "arredi": [], "mezzi": [], "nemici": [], "prove": []}

SCURO, CHIARO, VERDE, ROSSO, AMBRA = "scuro", "chiaro", "verde", "rosso", "ambra"


def n2(v):
    """numeri corti: millimetri, e niente ,0"""
    v = round(float(v), 3)
    return int(v) if v == int(v) else v


def numero(v):
    return f"{v:g}".replace(".", ",")


class Stanza:
    """Una stanza, coi suoi metri: u da ovest a est, v da sud a nord, dall'angolo in basso a sinistra."""

    def __init__(self, id, num, nome, tappa, riquadro, arrivo, cosa):
        self.id, self.x0, self.z0, self.x1, self.z1 = id, *riquadro
        self.num, self.nome = num, nome
        self.larga, self.lunga = self.x1 - self.x0, self.z1 - self.z0
        gym["stanze"].append({"id": id, "numero": num, "nome": nome, "tappa": tappa, "riquadro": [n2(q) for q in riquadro],
                              "arrivo": [n2(q) for q in arrivo], "cosa": cosa})

    def pos(self, u, y, v):
        return [n2(self.x0 + u), n2(y), n2(self.z0 + v)]

    def _pezzo(self, f, m, u, y, v, d, r, g):
        q = {"s": self.id, "f": f, "m": m, "p": self.pos(u, y, v), "d": [n2(k) for k in d]}
        if r:
            q["r"] = n2(r)
        if g:
            q["g"] = g
        gym["pezzi"].append(q)

    def scatola(self, m, u, v, lx, h, lz, y=0.0, r=0.0, g=None):
        self._pezzo("scatola", m, u, y, v, (lx, h, lz), r, g)

    def rampa(self, m, u, v, larga, h, lunga, r=0.0, y=0.0, g=None):
        self._pezzo("rampa", m, u, y, v, (larga, h, lunga), r, g)

    def cilindro(self, m, u, v, raggio, h, sopra=None, y=0.0, g=None):
        self._pezzo("cilindro", m, u, y, v, (raggio, h, raggio if sopra is None else sopra), 0, g)

    def scritta(self, t, u, y, v, r, h, c=SCURO, terra=False):
        q = {"s": self.id, "t": t, "p": self.pos(u, y, v), "r": n2(r), "h": n2(h), "c": c}
        if terra:
            q["terra"] = True
        gym["scritte"].append(q)

    def arredo(self, nome, u, v, r=0.0, y=0.0):
        gym["arredi"].append({"s": self.id, "n": nome, "p": self.pos(u, y, v), "r": n2(r)})

    def mezzo(self, model, u, v, r=0.0):
        gym["mezzi"].append({"s": self.id, "model": model, "p": self.pos(u, 0, v), "r": n2(r)})

    def prova(self, id, tipo, valore, unita, atteso, da, a):
        gym["prove"].append({"id": id, "s": self.id, "tipo": tipo, "valore": n2(valore), "unita": unita, "atteso": atteso,
                             "da": self.pos(*da), "a": self.pos(*a)})

    # ---- pezzi che tornano in tutte le stanze

    def pavimento(self, m="gym_griglia", bordo=True):
        """Il pavimento è spesso 6 cm: si vede il gradino della stanza, ma ci si sale camminando e in auto."""
        self.scatola(m, self.larga / 2, self.lunga / 2, self.larga, 0.06, self.lunga)
        if bordo:
            for u, v, a, b in ((self.larga / 2, 0, self.larga + 0.3, 0.3), (self.larga / 2, self.lunga, self.larga + 0.3, 0.3),
                               (0, self.lunga / 2, 0.3, self.lunga - 0.3), (self.larga, self.lunga / 2, 0.3, self.lunga - 0.3)):
                self.scatola("cordolo", u, v, a, 0.1, b)

    def portale(self, u, v, r, luce=8.0, alto=4.4):
        """L'ingresso: due piloni e una trave col numero e il nome, scritti dalla parte di chi arriva (l'angolo r) e da chi esce."""
        ca, sa = math.cos(math.radians(r)), math.sin(math.radians(r))
        for lato in (-1, 1):
            k = lato * (luce / 2 + 0.45)
            self.scatola("tufo", u + k * ca, v - k * sa, 0.9, alto, 0.9, r=r)
            self.scatola("cordolo", u + k * ca, v - k * sa, 1.1, 0.35, 1.1, r=r)
        self.scatola("tufo", u, v, luce + 2.4, 1.3, 1.0, y=alto, r=r)
        self.scatola("cordolo", u, v, luce + 2.8, 0.18, 1.3, y=alto + 1.3, r=r)
        testo = f"{self.num} {self.nome}" if self.num else self.nome
        for verso in (0, 180):
            q = math.radians(r + verso)
            self.scritta(testo, u + 0.53 * math.sin(q), alto + 0.65, v + 0.53 * math.cos(q), (r + verso) % 360, 0.72)

    def cartello(self, t, u, v, r, y=1.5, larga=None, c=SCURO, h=0.34):
        """Palina con un cartello piccolo: larga quanto basta alla scritta."""
        larga = larga or 0.5 + 0.62 * h * len(t)
        q = math.radians(r)
        self.scatola("ferro", u, v, 0.08, y, 0.08, r=r)
        self.scatola("bianco", u, v, larga, h + 0.26, 0.08, y=y, r=r)
        self.scritta(t, u + 0.06 * math.sin(q), y + (h + 0.26) / 2, v + 0.06 * math.cos(q), r, h, c)

    def luce(self, id, u, v, y=0.0):
        """La luce della prova: spenta finché non si prova, poi verde o rossa (la accende il gioco)."""
        self.cilindro("ferro", u, v, 0.06, 1.1, y=y)
        self.cilindro("spenta", u, v, 0.13, 0.26, y=y + 1.1, g="luce_" + id)


# ------------------------------------------------------------------ le stanze della prima tappa

def atrio():
    s = Stanza("atrio", 0, "La Gym", 1, (-32, -17, 32, 17), (0, -11, 0), "Si parte da qui: il pannello porta in ogni stanza")
    s.pavimento("basolato")
    s.portale(32, 34, 180, luce=10)
    # tabelloni: di qua le stanze, di là come funziona
    def tabellone(u, r, titolo, righe):
        q = math.radians(r)
        ca, sa = math.cos(q), math.sin(q)
        for k in (-3.4, 3.4):
            s.scatola("ferro", u + k * ca, 24 - k * sa, 0.16, 5.3, 0.16, r=r)
        s.scatola("tufo", u, 24, 8.4, 4.5, 0.3, y=0.9, r=r)
        s.scatola("bianco", u + 0.17 * sa, 24 + 0.17 * ca, 7.8, 3.95, 0.06, y=1.17, r=r)
        s.scritta(titolo, u + 0.24 * sa, 4.65, 24 + 0.24 * ca, r, 0.5, ROSSO)
        for i, t in enumerate(righe):
            s.scritta(t, u + 0.24 * sa, 3.95 - i * 0.52, 24 + 0.24 * ca, r, 0.32)
    tabellone(16.5, 155, "Le stanze", ["1 Corpo   2 Poligono", "3 Arena   4 Guida", "5 Menu e schermo", "12 Stanza vuota", "le altre arrivano dopo"])
    tabellone(47.5, 205, "Come funziona", ["scegli la stanza dal pannello", "arancio: ci devi riuscire", "blu: non ci devi riuscire", "luce verde: tutto bene", "luce rossa: da sistemare"])
    s.cilindro("cordolo", 32, 12, 0.5, 0.95, 0.38)          # il pannello delle stanze
    s.scatola("ferro", 32, 12, 0.9, 0.06, 0.6, y=0.95)
    s.scritta("stanze", 32, 1.02, 12, 180, 0.2, CHIARO, terra=True)
    for u in (5, 59):
        s.arredo("lampione", u, 6)
        s.arredo("lampione", u, 30)
        s.arredo("panchina", u + (2 if u < 32 else -2), 14, 90 if u < 32 else 270)
        s.arredo("vaso_terracotta", u, 10)
        s.arredo("vaso_terracotta", u, 18)
    return s


def corpo():
    s = Stanza("corpo", 1, "Corpo", 1, (-78, 221, -10, 311), (-14, 266, 270), "Camminare, saltare, scavalcare, accovacciarsi, cadere")
    s.pavimento()
    s.portale(68, 45, 90)
    colore = lambda ok: "gym_si" if ok else "gym_no"
    # muretti da scavalcare: TryVault prende da 0,4 a 1,4 m
    s.scritta("Muretti da scavalcare", 34, 0.07, 51.5, 180, 0.9, terra=True)
    for i, (h, ok) in enumerate(((0.5, 1), (0.8, 1), (1.0, 1), (1.3, 1), (1.8, 0), (2.2, 0))):
        u = 8 + i * 10.4
        s.scatola(colore(ok), u, 60, 5, h, 0.5, y=0.06)
        s.scritta(numero(h) + " m", u, 0.07, 57.6, 180, 0.8, terra=True)
        s.luce(f"muretto_{int(h * 100)}", u + 3.1, 59.4)
        s.prova(f"muretto_{int(h * 100)}", "scavalca", h, "m", bool(ok), (u, 0.06, 55), (u, 0.06 + h, 60.1))
    # torri per le cadute: gesto oltre 8,5 m/s (3,7 m), danno oltre 13 m/s (8,6 m), morte da 100 di vita a circa 25 m
    for i, (h, esito, c) in enumerate(((3, "niente", VERDE), (6, "capriola", VERDE), (12, "si fa male", AMBRA), (26, "muore", ROSSO))):
        u = 11 + i * 15.4
        s.scatola("gym_griglia", u, 82, 5, h, 5, y=0.06)
        s.scatola("cordolo", u, 82, 5.4, 0.12, 5.4, y=h - 0.06)
        s.scritta(f"{h} m", u, min(h - 1.0, 4.6), 79.46, 180, 1.1)
        s.scritta(esito, u, min(h - 1.0, 4.6) - 1.1, 79.46, 180, 0.55, c)
        s.cilindro("gym_si", u + 4.2, 79.5, 0.8, 0.06, y=0.06, g=f"ascensore_{h}")    # ci si sale sopra e si è in cima
        s.scritta("su", u + 4.2, 0.13, 79.5, 180, 0.5, CHIARO, terra=True)
        s.scatola("vernice", u, 75.4, 5, 0.01, 0.12, y=0.06)
        s.luce(f"caduta_{h}", u - 3.2, 78.6)
        s.prova(f"caduta_{h}", "caduta", h, "m", h < 20, (u, 0.06 + h, 82), (u, 0.06, 76.5))
    # gradini camminando: il CharacterController sale da solo fino a 30 cm; salite fino a 45 gradi
    s.scritta("Gradini e salite, camminando", 34, 0.07, 39.6, 0, 0.9, terra=True)
    for i, (h, ok) in enumerate(((0.15, 1), (0.25, 1), (0.4, 0))):
        u = 8 + i * 10.4
        s.scatola(colore(ok), u, 31.5, 5, h, 4, y=0.06)
        s.scritta(f"{round(h * 100)} cm", u, 0.07, 35, 0, 0.8, terra=True)
        s.luce(f"gradino_{round(h * 100)}", u + 3.1, 33.8)
        s.prova(f"gradino_{round(h * 100)}", "cammina", round(h * 100), "cm", bool(ok), (u, 0.06, 37), (u, 0.06 + h, 31.5))
    for i, (a, ok) in enumerate(((20, 1), (40, 1), (55, 0))):
        u = 39.2 + i * 10.4
        lunga = 2.0 / math.tan(math.radians(a))
        s.rampa(colore(ok), u, 33.5 - lunga / 2, 5, 2.0, lunga, r=180, y=0.06)
        s.scatola("gym_griglia", u, 33.5 - lunga - 1.5, 5, 2.0, 3, y=0.06)
        s.scritta(f"{a}°", u, 0.07, 35, 0, 0.8, terra=True)
        s.luce(f"salita_{a}", u + 3.1, 33.8)
        s.prova(f"salita_{a}", "cammina", a, "gradi", bool(ok), (u, 0.06, 37), (u, 2.06, 33.5 - lunga - 1.5))
    # cunicoli: in piedi e accovacciati (Uccio è alto 1,75 m)
    s.scritta("Cunicoli", 50, 0.07, 25.5, 0, 0.8, terra=True)
    for u, h, come in ((44, 1.9, "in piedi"), (56, 1.3, "accovacciato")):
        for lato in (-1, 1):
            s.scatola("gym_si", u + lato * 0.95, 18.5, 0.4, h, 5, y=0.06)
        s.scatola("gym_si", u, 18.5, 2.3, 0.3, 5, y=0.06 + h)
        s.scritta(numero(h) + " m", u, h + 0.21, 21.03, 0, 0.26, CHIARO)
        s.scritta(come, u, 0.07, 22.6, 0, 0.55, terra=True)
        s.luce(f"cunicolo_{int(h * 100)}", u + 1.9, 21.3)
        s.prova(f"cunicolo_{int(h * 100)}", "cunicolo", h, "m", True, (u, 0.06, 23.5), (u, 0.06, 14.5))
    # fossi: correndo a 5,5 m/s si vola per 1,06 s, cioè 5,8 m. Ci si sale da est, si salta verso ovest
    alto, lungo, u = 1.5, 7.4, 67.0
    s.scritta("Fossi da saltare correndo", 34, 0.07, 11.5, 0, 0.9, terra=True)
    s.rampa("gym_griglia", u - 2.1, 6, 5, alto, 4.2, r=270, y=0.06)
    u -= 4.2
    for largo, ok in ((3, 1), (4, 1), (5, 1), (7, 0), (0, 0)):
        s.scatola("gym_griglia", u - lungo / 2, 6, lungo, alto, 5, y=0.06)
        if not largo:
            break
        s.scatola(colore(ok), u - lungo + 0.2, 6, 0.4, 0.02, 5, y=0.06 + alto)      # il bordo da cui si stacca
        s.scritta(f"{largo} m", u - lungo + 1.5, 0.08 + alto, 6, 90, 0.8, terra=True)
        s.luce(f"fosso_{largo}", u - lungo + 0.4, 3.9, y=0.06 + alto)
        s.prova(f"fosso_{largo}", "salta", largo, "m", bool(ok), (u - 1.0, 0.06 + alto, 6), (u - lungo - largo - 1.0, 0.06 + alto, 6))
        u -= lungo + largo
    return s


DISTANZE = ((5, "pugni e mazza no"), (24, "doppietta"), (48, "mitraglietta"), (65, "pistola"), (100, "solo fucile"), (150, "fucile"))


def sagoma(s, id, u, v, r):
    """Una persona di compensato alta 1,75 m, con la testa e il petto segnati."""
    g = "sagoma_" + id
    q = math.radians(r)
    dx, dz = math.sin(q), math.cos(q)
    s.scatola("legno", u, v, 0.7, 0.06, 0.5, y=0.06, r=r, g=g)
    s.scatola("legno", u, v, 0.4, 0.75, 0.05, y=0.12, r=r, g=g)
    s.scatola("gym_si", u, v, 0.52, 0.66, 0.06, y=0.85, r=r, g=g)
    s.scatola("gym_si", u, v, 0.2, 0.06, 0.05, y=1.51, r=r, g=g)
    s.scatola("gym_si", u, v, 0.25, 0.26, 0.06, y=1.55, r=r, g=g)
    s.scatola("bianco", u + 0.035 * dx, v + 0.035 * dz, 0.28, 0.28, 0.01, y=1.06, r=r, g=g)
    s.scatola("rosso", u + 0.042 * dx, v + 0.042 * dz, 0.12, 0.12, 0.01, y=1.14, r=r, g=g)


def poligono():
    s = Stanza("poligono", 2, "Poligono", 1, (-116, 221, -86, 391), (-101, 224, 0), "Mira, rinculo, danno, sparo dal finestrino")
    s.pavimento()
    s.portale(15, 0, 180)
    for u in (0.2, 29.8):
        s.scatola("tufo", u, 86, 0.4, 2.6, 160, y=0.06)
    s.scatola("tufo", 15, 168, 30, 6, 1, y=0.06)
    s.scatola("legno", 15, 167.3, 29, 5, 0.3, y=0.06)
    # banco con sei posti; ogni posto ha la sua sagoma, sempre più lontana
    for i, (d, arma) in enumerate(DISTANZE):
        u = 4 + i * 4.4
        s.scatola("legno", u, 9, 2.6, 0.08, 0.6, y=1.0)
        for k in (-1.1, 1.1):
            s.scatola("legno", u + k, 9, 0.12, 0.94, 0.5, y=0.06)
        s.scatola("legno", u, 8.76, 2.3, 0.5, 0.05, y=0.42)
        s.scatola("vernice", u, 8, 2.6, 0.01, 0.12, y=0.06)
        s.scritta(f"{d} m", u, 0.07, 6.9, 180, 0.7, terra=True)
        s.scritta(arma, u, 0.67, 8.72, 180, 0.2, CHIARO)
        sagoma(s, str(d), u, 8 + d, 180)
        s.scatola("vernice", 15, 8 + d, 29, 0.01, 0.12, y=0.06)
        grande = 0.5 if d < 30 else 0.9 if d < 70 else 1.5       # si deve leggere dal banco
        alto = 4.4 if d == 150 else 2.5                          # l'ultimo sopra gli altri, se no quello dei 100 m lo copre
        s.scatola("ferro", u, 8.3 + d, 0.08, alto, 0.08, y=0.06)
        s.scatola("bianco", u, 8.3 + d, 1.9 * grande + 0.4, grande + 0.3, 0.08, y=alto)
        s.scritta(f"{d} m", u, alto + (grande + 0.3) / 2, 8.24 + d, 180, grande)
        s.prova(f"tiro_{d}", "tiro", d, "m", True, (u, 0.06, 8), (u, 1.2, 8 + d))
        if i < 5:
            s.scatola("tufo", u + 2.2, 7.5, 0.15, 2.2, 3, y=0.06)
    # sparo dal finestrino: cinque sagome lungo il rettilineo di ponente dell'anello
    for i in range(5):
        v = 25 + i * 30
        sagoma(s, f"auto_{i + 1}", -13, v, 270)
        s.scatola("tufo", -11, v, 0.4, 2.4, 4)
    s.cartello("dal finestrino", -14, 8, 270, y=1.8, h=0.5)
    return s


def arena():
    s = Stanza("arena", 3, "Arena", 1, (-78, 321, -10, 391), (-15, 356, 270), "Pugni, sparatorie, chi è a terra, da che parte arrivano i colpi")
    s.pavimento()
    s.portale(68, 35, 90)
    m = "tufo"
    s.scatola(m, 34, 0.2, 68, 3, 0.4, y=0.06)
    s.scatola(m, 34, 69.8, 68, 3, 0.4, y=0.06)
    s.scatola(m, 0.2, 35, 0.4, 3, 69.2, y=0.06)
    for v, l in ((15.2, 29.6), (54.8, 29.6)):
        s.scatola(m, 67.8, v, 0.4, 3, l, y=0.06)
    # muretti da 1 m: ci si spara sopra, e serviranno per le coperture. Mai in fila: si deve sempre poter girare attorno
    for u, v, lx, lz in ((50, 46, 0.5, 5), (50, 24, 0.5, 5), (40, 35, 0.5, 6), (30, 50, 5, 0.5), (30, 20, 5, 0.5), (20, 40, 0.5, 5), (20, 28, 0.5, 5), (10, 52, 5, 0.5), (10, 18, 5, 0.5)):
        s.scatola("gym_si", u, v, lx, 1.0, lz, y=0.06)
    for u, v in ((33, 41), (33, 29), (13, 35)):              # e tre blocchi alti, per perdere di vista il nemico
        s.scatola("gym_no", u, v, 2.4, 2.6, 2.4, y=0.06)
    for i, (u, v, quanti) in enumerate(((9, 35, 1), (16, 58, 3), (16, 12, 3), (26, 62, 5), (26, 8, 5))):
        s.cilindro("rosso", u, v, 0.7, 0.02, y=0.06)
        s.scritta(str(i + 1), u, 0.09, v, 90, 0.7, CHIARO, terra=True)
        gym["nemici"].append({"s": s.id, "p": s.pos(u, 0.06, v), "r": 90, "n": quanti})
    for i, quanti in enumerate((1, 3, 5)):                   # si sceglie quanti ne arrivano
        v = 27 - i * 3
        s.cilindro("cordolo", 63, v, 0.4, 1.0, 0.3, y=0.06)
        s.cilindro("rosso", 63, v, 0.2, 0.08, y=1.06, g=f"nemici_{quanti}")
        s.scritta(str(quanti), 63.6, 0.07, v, 90, 0.8, terra=True)
    s.cartello("quanti nemici", 63, 18, 90)
    s.cartello("con la mazza o con le armi", 63, 43, 90)
    return s


def guida():
    s = Stanza("guida", 4, "Guida", 1, (10, 31, 116, 207), (20, 45, 90), "Spunto, freni, curve, salti, urti, fumo e polvere")
    s.pavimento("asfalto_nuovo")
    s.portale(0, 14, 270, luce=10)
    # i mezzi pronti: uno per tipo
    for i, model in enumerate((401, 600, 462, 540, 461, 499, 437)):
        s.mezzo(model, 34 + i * 10, 8, 0)
        for k in (-2.2, 2.2):
            s.scatola("vernice", 34 + i * 10 + k, 8, 0.12, 0.01, 13 if model == 437 else 6, y=0.06)
    def cono(id, u, v):
        s.scatola("scuro", u, v, 0.4, 0.03, 0.4, y=0.06, g=id)
        s.cilindro("gym_si", u, v, 0.15, 0.62, 0.03, y=0.09, g=id)
    # slalom
    s.scritta("Slalom", 14, 0.07, 24, 180, 1.4, CHIARO, terra=True)
    for v in (29, 158):
        s.scatola("vernice", 14, v, 9, 0.01, 0.3, y=0.06)
    for i in range(8):
        cono(f"cono_slalom_{i + 1}", 14, 41 + i * 15)
    s.prova("slalom", "slalom", 15, "m", True, (14, 0.06, 26), (14, 0.06, 158))
    # rampe da salto, tutte alte un metro e mezzo: cambia solo la pendenza
    s.scritta("Salti", 46, 0.07, 24, 180, 1.4, CHIARO, terra=True)
    for i, a in enumerate((10, 20, 30)):
        u, lunga = 34 + i * 12, 1.5 / math.tan(math.radians(a))
        s.rampa("gym_si", u, 60 - lunga / 2, 5, 1.5, lunga, y=0.06)
        s.scritta(f"{a}°", u, 0.07, 45, 180, 1.8, CHIARO, terra=True)
        for d in range(10, 61, 10):
            s.scatola("vernice", u, 60 + d, 6, 0.01, 0.15, y=0.06)
            s.scritta(str(d), u + 4.2, 0.07, 60 + d, 180, 0.9, CHIARO, terra=True)
        s.prova(f"salto_{a}", "salto_auto", a, "gradi", True, (u, 0.06, 18), (u, 0.06, 80))
    # curva stretta: una corsia da 4 m attorno a un cerchio di 9 m di raggio
    s.scritta("Curva stretta", 42, 0.07, 150, 180, 1.0, CHIARO, terra=True)
    for raggio, quanti in ((7, 14), (11, 22)):
        for i in range(quanti):
            q = 2 * math.pi * i / quanti
            cono(f"cono_curva_{raggio}_{i + 1}", 42 + raggio * math.sin(q), 150 + raggio * math.cos(q))
    s.prova("curva", "curva", 9, "m", True, (51, 0.06, 150), (51, 0.06, 150))
    # tre fondi: fumo sull'asfalto, polvere su terra e sabbia
    s.scritta("Fondi", 86, 0.07, 24, 180, 1.4, CHIARO, terra=True)
    for u, m, nome in ((74, "sterrato", "terra"), (86, "sabbia", "sabbia"), (98, "asfalto", "asfalto")):
        s.scatola(m, u, 70, 9, 0.02, 76, y=0.06)
        s.scritta(nome, u, 0.09, 29.5, 180, 1.0, SCURO if m == "sabbia" else CHIARO, terra=True)
        s.prova("fondo_" + nome, "fondo", 9, "m", True, (u, 0.08, 34), (u, 0.08, 104))
    # dossi, cordolo e fondo a tavola di lavare: le sospensioni
    s.scritta("Dossi", 86, 0.07, 116, 180, 1.4, CHIARO, terra=True)
    for v, h in ((124, 0.08), (134, 0.12)):
        for r in (0, 180):
            s.rampa("gym_si", 86, v + (-0.4 if r == 0 else 0.4), 9, h, 0.8, r=r, y=0.06)
        s.scritta(f"{round(h * 100)} cm", 92.6, 0.07, v, 180, 0.8, CHIARO, terra=True)
    s.scatola("cordolo", 86, 145, 9, 0.15, 4, y=0.06)
    s.scritta("15 cm", 92.6, 0.07, 145, 180, 0.8, CHIARO, terra=True)
    for i in range(10):
        for r in (0, 180):
            s.rampa("gym_si", 86, 154 + i * 1.2 + (-0.2 if r == 0 else 0.2), 9, 0.05, 0.4, r=r, y=0.06)
    s.scritta("tavola", 93.4, 0.07, 159, 180, 0.8, CHIARO, terra=True)
    # ---- fuori dalla stanza, sul rettilineo di levante dell'anello (x = 140): spunto, frenata e muro
    x = 130
    for z, t in ((-205, "Partenza"), (195, "Frena")):
        v = z - s.z0
        for lato in (-1, 1):
            s.scatola("ferro", x + lato * 6.2, v, 0.3, 6, 0.3)
        s.scatola("bianco", x, v, 12.8, 1.4, 0.3, y=6)
        s.scritta(t, x, 6.7, v - 0.17, 180, 0.95, ROSSO)
        s.scatola("vernice", x, v, 9.4, 0.01, 0.4, y=0.03)
    for d in range(50, 400, 50):
        s.cartello(f"{d} m", x + 7, -205 + d - s.z0, 180, y=1.4, h=0.6)
    for d in range(5, 101, 5):
        s.scatola("vernice", x, 195 + d - s.z0, 9.4 if d % 10 == 0 else 3, 0.01, 0.12, y=0.03)
        if d % 10 == 0:
            s.scritta(str(d), x + 7, 0.05, 195 + d - s.z0, 180, 1.2, CHIARO, terra=True)
    s.prova("spunto", "spunto", 100, "km/h", True, (x, 0, -207 - s.z0), (x, 0, 195 - s.z0))
    s.prova("frenata", "frenata", 7, "m", True, (x, 0, 195 - s.z0), (x, 0, 202 - s.z0))
    s.scatola("tufo", x, 449 - s.z0, 14, 1.0, 0.5)
    s.scatola("rosso", x, 449 - s.z0, 14.2, 0.12, 0.6, y=1.0)
    s.cartello("Muro da prendere in pieno", x + 9, 390 - s.z0, 180, y=2.0, h=0.7, c=ROSSO)
    s.prova("muro", "urto", 155, "km/h", True, (x, 0, 0), (x, 0, 448 - s.z0))
    return s


# i pannelli del gioco che si aprono da soli: i nomi che cominciano con ":" sono ActivityType (Missions/SalentoActivities.cs)
TOTEM = ((":Betting", "SalentoBet"), ("slot", "Slot"), (":Food", "Bar"), (":Weapons", "Armi"), (":Garage", "Officina"), (":Train", "Treno"),
         (":Bounty", "Taglie"), ("telefonata", "Telefonata"), ("dialogo", "Dialogo"), ("stelle", "Stelle"), ("fallita", "Fallita"), ("compiuta", "Compiuta"))


def menu():
    s = Stanza("menu", 5, "Menu e schermo", 1, (-116, 31, -10, 61), (-15, 46, 270), "Tutti i pannelli, col mouse, con la tastiera e col pad")
    s.pavimento()
    s.portale(106, 15, 90)
    for i, (id, nome) in enumerate(TOTEM):
        nord = i < 6
        u, v, r = 92 - (i % 6) * 16, 25 if nord else 5, 180 if nord else 0
        q = math.radians(r)
        g = "totem_" + id.strip(":").lower()
        s.scatola("cordolo", u, v, 3.4, 0.25, 1.4, y=0.06, r=r)
        s.scatola("tufo", u, v, 2.8, 3.2, 0.8, y=0.31, r=r)
        s.scatola("scuro", u, v + 0.42 * math.cos(q), 2.3, 1.5, 0.06, y=1.2, r=r, g=g)     # lo schermo
        s.scatola("cordolo", u, v, 3.1, 0.15, 1.1, y=3.51, r=r)
        s.scritta(nome, u, 3.1, v + 0.44 * math.cos(q), r, 0.36)
        s.cilindro("viola", u, v + 2.4 * math.cos(q), 0.9, 0.02, y=0.06, g=g)              # il marcatore, viola come le attività
    s.scritta("Con ESC si torna qui", 50, 0.07, 15, 90, 1.0, terra=True)
    return s


def vuota():
    s = Stanza("vuota", 12, "Stanza vuota", 1, (-116, -103, 116, -29), (0, -36, 180), "Dove nasce la prossima meccanica")
    s.pavimento()
    s.portale(116, 74, 0, luce=10)
    for u in (8, 224):
        for v in (8, 66):
            s.arredo("lampione", u, v)
    # qualche pezzo di prova già pronto, da spostare
    for i, (lx, h, lz) in enumerate(((2, 2, 2), (4, 1, 0.5), (1, 1, 1), (3, 3, 0.4), (2, 0.5, 2))):
        s.scatola("gym_si", 96 + i * 10, 14, lx, h, lz, y=0.06)
    s.scritta("Qui la prossima", 116, 0.07, 36, 0, 3.0, terra=True)
    return s


# ------------------------------------------------------------------ quelle che vengono dopo: solo il posto

DOPO = (("vicoli", 6, "Vicoli e telecamera", 2, (10, 221, 116, 261)), ("autorimessa", 7, "Autorimessa", 2, (-116, 133, -10, 207)),
        ("paesino", 8, "Paesino", 2, (10, 271, 116, 391)), ("porto", 9, "Porto e nuoto", 3, (-65, 435, 65, 497)),
        ("camerino", 10, "Camerino", 3, (-116, 98, -10, 125)), ("missione", 11, "Missione finta", 3, (-116, 66, -10, 93)))


def dopo():
    for id, num, nome, tappa, (x0, z0, x1, z1) in DOPO:
        sinistra, porto = x0 < 0, id == "porto"
        arrivo = (0, z0 - 4, 0) if porto else (-6 if sinistra else 6, (z0 + z1) / 2, 270 if sinistra else 90)
        s = Stanza(id, num, nome, tappa, (x0, z0, x1, z1), arrivo, "Arriva nella " + {2: "seconda", 3: "terza"}[tappa] + " tappa")
        a, b = s.larga, s.lunga
        if porto:       # il resto è riva: il posto lo segna solo il cartello
            s.cartello(f"{num} {nome}", a / 2 + 9, 1, 180, y=2.0, h=0.7)
            continue
        for u, v, lx, lz in ((a / 2, 0, a, 0.25), (a / 2, b, a, 0.25), (0, b / 2, 0.25, b), (a, b / 2, 0.25, b)):
            s.scatola("cordolo", u, v, lx, 0.12, lz)
        s.cartello(f"{num} {nome}", a - 1.5 if sinistra else 1.5, b / 2, 90 if sinistra else 270, y=2.0, h=0.7)


# ------------------------------------------------------------------ strade e verde

def strade():
    x, sotto, sopra, raggio = 140, -267, 417, 42
    giro = []
    for cx, cz, da in ((x - raggio, sopra - raggio, 90), (-x + raggio, sopra - raggio, 180), (-x + raggio, sotto + raggio, 270), (x - raggio, sotto + raggio, 0)):
        for i in range(13):
            q = math.radians(da - 90 + i * 7.5)
            giro += [n2(cx + raggio * math.cos(q)), n2(cz + raggio * math.sin(q))]
    giro += giro[:2]
    gym["strade"] += [
        {"id": "anello", "tipo": "asfalto_nuovo", "larghezza": 10, "punti": giro},
        {"id": "fuga", "tipo": "asfalto_nuovo", "larghezza": 12, "punti": [140, 368, 140, 449]},
        {"id": "viale", "tipo": "basolato", "larghezza": 8, "punti": [0, 17, 0, 435]},
        {"id": "viale_sud", "tipo": "basolato", "larghezza": 8, "punti": [0, -29, 0, -17]},
        {"id": "traversa", "tipo": "basolato", "larghezza": 8, "punti": [0, 214, -101, 214]},
        {"id": "uscita", "tipo": "asfalto_nuovo", "larghezza": 9, "punti": [0, 24, 140, 24]},
    ]


def verde():
    """Ulivi lungo il viale, mai davanti a un ingresso."""
    ingressi = [(-1, 266), (-1, 356), (-1, 46), (1, 45), (-1, 214), (1, 24)]
    alberi = ("ulivo_1", "ulivo_2", "ulivo_3", "ulivo_4")
    k = 0
    for z in range(34, 400, 22):
        for lato in (-1, 1):
            if any(l == lato and abs(z - q) < 11 for l, q in ingressi):
                continue
            gym["arredi"].append({"s": "", "n": alberi[k % 4], "p": [7 * lato, 0, z], "r": (k * 77) % 360})
            k += 1


# ------------------------------------------------------------------ controlli

def leggi(percorso):
    with open(os.path.join(CODICE, percorso), encoding="utf-8") as f:
        return f.read()


def controlla():
    """Le stanze non si toccano, ogni pezzo sta nella sua, e i numeri del gioco sono ancora quelli su cui è misurata la Gym."""
    guai, avvisi = [], []
    st = {s["id"]: s for s in gym["stanze"]}
    ids = list(st)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            p, q = st[a]["riquadro"], st[b]["riquadro"]
            if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
                guai.append(f"le stanze {a} e {b} si sovrappongono")
    fuori = {"poligono": (-132, 221, -86, 391), "guida": (10, -210, 156, 452)}   # queste hanno anche un pezzo di anello
    for e in gym["pezzi"] + gym["scritte"] + gym["arredi"] + gym["mezzi"]:
        if not e["s"]:
            continue
        r = fuori.get(e["s"], st[e["s"]]["riquadro"])
        x, _, z = e["p"]
        if not (r[0] - 1.2 <= x <= r[2] + 1.2 and r[1] - 1.2 <= z <= r[3] + 1.2):
            guai.append(f"{e['s']}: {e.get('t') or e.get('n') or e.get('m') or e.get('model')} è fuori dalla stanza, a ({x}, {z})")
    doppi = [p["id"] for p in gym["prove"]]
    for d in {d for d in doppi if doppi.count(d) > 1}:
        guai.append(f"due prove si chiamano {d}")
    for a in gym["arredi"]:
        if not os.path.exists(os.path.join(RIS, "Props", a["n"] + ".json")):
            guai.append(f"arredo {a['n']} non trovato in Props")
    with open(os.path.join(RIS, "veicoli.json"), encoding="utf-8") as f:
        modelli = {v["model"] for v in json.load(f)["veicoli"]}
    for m in gym["mezzi"]:
        if m["model"] not in modelli:
            guai.append(f"mezzo {m['model']} non c'è in veicoli.json")

    ped, armi, att = leggi("Core/Ped.cs"), leggi("Core/Weapons.cs"), leggi("Missions/SalentoActivities.cs")
    for cosa, testo in (("altezza dei muretti che si scavalcano", "h < 0.4f || h > 1.4f"), ("velocità di corsa", "runSpeed = 5.5f"), ("salto", "? 5.2f : -1f"),
                        ("caduta che fa male", "m_vy < -13f"), ("caduta con capriola", "m_vy < -8.5f"), ("statura", "cc.height = 1.75f"), ("statura da accovacciati", "AltoAccovacciato = 1.1f / 1.75f")):
        if testo not in ped:
            avvisi.append(f"in Ped.cs è cambiato: {cosa} (cercavo «{testo}»). Rivedi le misure della stanza Corpo")
    # da accovacciati il gradino cambia e poi torna com'era: quello che conta per le prove è il gradino in piedi
    if re.search(r"slopeLimit\s*=|stepOffset\s*=(?!\s*(GradinoAccovacciato|m_gradino);)", ped):
        avvisi.append("in Ped.cs ora sono impostati gradini o pendenza: rivedi la stanza Corpo")
    portate = {float(q) for q in re.findall(r"range = ([\d.]+)f", armi)}
    for d in (24, 48, 65, 150):
        if d not in portate:
            avvisi.append(f"in Weapons.cs nessun'arma arriva più a {d} m: rivedi il Poligono")
    tipi = re.search(r"enum ActivityType \{([^}]*)\}", att)
    tipi = {t.strip() for t in tipi.group(1).split(",")} if tipi else set()
    for t in tipi ^ {id[1:] for id, _ in TOTEM if id.startswith(":")}:
        avvisi.append(f"attività {t}: c'è solo nel gioco o solo fra i totem della stanza Menu")
    return guai, avvisi


# ------------------------------------------------------------------ texture a quadretti

def texture():
    """Quadretti da un metro (4 m per lato, 64 punti al metro come le altre), sui materiali del gioco: si legge a occhio quanto è alta una cosa."""
    from PIL import Image, ImageChops, ImageDraw
    cart = os.path.join(RIS, "Textures")
    grana = Image.open(os.path.join(cart, "asfalto.png")).convert("L").resize((256, 256))   # il cemento ha colature: per terra fa le strisce
    media = sum(i * k for i, k in enumerate(grana.histogram())) / 65536
    for nome, colore, riga, forte in (("gym_griglia", (214, 201, 172), 0.86, 0.66), ("gym_si", (201, 104, 62), 0.84, 0.62), ("gym_no", (62, 104, 128), 0.82, 0.6)):
        im = Image.merge("RGB", [grana.point(lambda q, c=c: max(0, min(255, int(c * (1 + (q / media - 1) * 0.35))))) for c in colore])
        ombra = Image.new("L", (256, 256), 255)
        d = ImageDraw.Draw(ombra)
        for i in range(0, 256, 32):                         # mezzo metro, appena accennato; un metro; quattro metri
            f = int(255 * (forte if i == 0 else riga if i % 64 == 0 else 0.95))
            for q in ((i, 0, i + (1 if i % 64 == 0 else 0), 255), (0, 255 - i - (1 if i % 64 == 0 else 0), 255, 255 - i)):
                d.rectangle(q, fill=f)
        im = Image.merge("RGB", [ImageChops.multiply(b, ombra) for b in im.split()])
        yield os.path.join(cart, nome + ".png"), im


# il riquadro della pianta per il radar: angolo a sud-ovest e lato, in metri (attorno alle stanze c'è posto per la visuale in auto)
PIANTA = {"minX": -700, "minZ": -612, "size": 1400, "tiles": 1}


def pianta():
    """La Gym vista dall'alto, coi colori della mappa del Salento (World/Carta.cs). Senza scritte: il radar gira."""
    from PIL import Image, ImageDraw
    lato, k = 4096, 4096 / PIANTA["size"]
    im = Image.new("RGB", (lato, lato), (236, 231, 212))
    d = ImageDraw.Draw(im)

    def qui(x, z):
        return (x - PIANTA["minX"]) * k, lato - (z - PIANTA["minZ"]) * k

    for largo, colore in ((1.6, (128, 114, 96)), (0, (255, 255, 255))):
        for s in gym["strade"]:
            punti = [qui(x, z) for x, z in zip(s["punti"][::2], s["punti"][1::2])]
            w = round((s["larghezza"] + largo) * k)
            d.line(punti, fill=colore, width=w, joint="curve")
            for x, y in punti:
                d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=colore)
    for s in gym["stanze"]:
        x0, z0, x1, z1 = s["riquadro"]
        pronta = s["tappa"] == 1
        d.rectangle((*qui(x0, z1), *qui(x1, z0)), fill=(216, 212, 203) if pronta else (229, 223, 204), outline=(160, 138, 118), width=round((1.2 if pronta else 0.5) * k))
    colori = {"gym_si": (214, 128, 84), "gym_no": (92, 132, 156), "gym_griglia": (201, 181, 160), "tufo": (160, 138, 118), "sterrato": (214, 188, 146),
              "sabbia": (246, 233, 190), "asfalto_nuovo": (176, 176, 180), "asfalto": (190, 190, 192), "viola": (150, 96, 170), "cordolo": (184, 168, 148)}
    for e in sorted(gym["pezzi"], key=lambda e: e["p"][1] + e["d"][1]):
        fondo = e["m"] in ("sterrato", "sabbia", "asfalto", "asfalto_nuovo")
        if e["m"] not in colori or e["p"][1] > 1.8 or (e["d"][1] < 0.1 and not fondo and e["m"] != "viola"):
            continue
        x, _, z = e["p"]
        if e["f"] == "cilindro":
            r = max(e["d"][0], 0.6)
            d.ellipse((*qui(x - r, z + r), *qui(x + r, z - r)), fill=colori[e["m"]])
            continue
        a, c = math.radians(e.get("r", 0)), []
        for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            u, v = u * max(e["d"][0], 0.8) / 2, v * max(e["d"][2], 0.8) / 2
            c.append(qui(x + u * math.cos(a) + v * math.sin(a), z - u * math.sin(a) + v * math.cos(a)))
        d.polygon(c, fill=colori[e["m"]])
    return im.resize((2048, 2048), Image.LANCZOS).quantize(128, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)


def meta(percorso, esempio):
    """.meta copiato da un file dello stesso tipo, con un guid suo (sempre lo stesso per lo stesso nome)."""
    import hashlib
    if os.path.exists(percorso + ".meta"):
        return
    with open(esempio + ".meta", encoding="utf-8") as f:
        testo = f.read()
    rel = os.path.relpath(percorso, RADICE).replace(os.sep, "/")
    with open(percorso + ".meta", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub(r"guid: \w{32}", "guid: " + hashlib.md5(rel.encode()).hexdigest(), testo, count=1))


def costruisci():
    if not gym["stanze"]:
        atrio(), corpo(), poligono(), arena(), guida(), menu(), vuota(), dopo(), strade(), verde()


def testo():
    """gym.json: una riga per ogni cosa, così le differenze in git si leggono."""
    righe = [f'"note": {json.dumps(NOTA, ensure_ascii=False)}']
    for k, v in gym.items():
        if k != "note":
            righe.append(f'"{k}": [\n' + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in v) + "\n]")
    return "{\n" + ",\n".join(righe) + "\n}\n"


def verifica():
    """Per validate_salento.py: (errori, avvisi), compreso gym.json rimasto indietro rispetto a questo script."""
    costruisci()
    guai, avvisi = controlla()
    file = os.path.join(RIS, "gym.json")
    if not os.path.exists(file):
        guai.append("manca gym.json: lancia Tools/genera_gym.py")
    else:
        with open(file, encoding="utf-8") as f:
            if f.read() != testo():
                guai.append("gym.json non è quello che scrive Tools/genera_gym.py: rilancialo (il file non si tocca a mano)")
    for f in ("Minimappa/gym.json", "Minimappa/gym_pianta.png", "gym_scene.json"):
        if not os.path.exists(os.path.join(RIS, f)):
            guai.append(f"manca {f}: senza, nella Gym non c'è {'la prova delle missioni' if 'scene' in f else 'il radar'}")
    return guai, avvisi


def main():
    costruisci()
    guai, avvisi = controlla()
    for a in avvisi:
        print("AVVISO:", a)
    for g in guai:
        print("ERRORE:", g)
    if not guai and "--prova" not in sys.argv:
        out = os.path.join(RIS, "gym.json")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo())
        meta(out, os.path.join(RIS, "aeroporto.json"))
        try:
            for png, im in texture():
                im.save(png, optimize=True)
                meta(png, os.path.join(RIS, "Textures", "cemento.png"))
            mappa = os.path.join(RIS, "Minimappa")
            pianta().save(os.path.join(mappa, "gym_pianta.png"), optimize=True)
            meta(os.path.join(mappa, "gym_pianta.png"), os.path.join(mappa, "paese_aradeo.png"))
            with open(os.path.join(mappa, "gym.json"), "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(PIANTA) + "\n")
            meta(os.path.join(mappa, "gym.json"), os.path.join(mappa, "minimappa.json"))
        except ImportError:
            print("AVVISO: qui manca Pillow, le texture a quadretti e la pianta del radar restano quelle di prima")
    print(f"Gym: {sum(1 for s in gym['stanze'] if s['tappa'] == 1)} stanze pronte su {len(gym['stanze'])}, {len(gym['pezzi'])} pezzi, "
          f"{len(gym['scritte'])} scritte, {len(gym['prove'])} prove: {len(guai)} errori, {len(avvisi)} avvisi")
    return 1 if guai else 0


if __name__ == "__main__":
    sys.exit(main())
