#!/usr/bin/env python3
"""
La Gym: le stanze di prova delle meccaniche (piano in Docs/Salento/GYM.md).

    python3 Tools/genera_gym.py            # scrive Resources/Salento/gym.json e gym_paesino.json, le tre texture a quadretti e la pianta per il radar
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
  barche   s, kind (gozzo o motoscafo), p, r
  persone  s, model (personaggi.json), p, r, v = vestito di Uccio (allora è un manichino)
  luoghi   id, p, r: punti che le missioni di gym_scene.json chiamano per nome; missione, prima, dopo, fuochi come i "cambi" di world.json
  coste    tipo (come in World/Riva.cs), punti [x, z, x, z...]: tutta la riva da levante a ponente, con la terra a sinistra
  prove    id, s, tipo, valore, unita, atteso (true = ci deve riuscire), da [x, y, z] dove ci si mette, a [x, y, z] dove si deve arrivare

gym_paesino.json è la stanza 8, nel formato dei paesi (towns/<paese>.json, classe OsmTownData): la costruisce OsmTownBuilder come gli altri.
Non sta in towns/ perché lì ci sono solo i paesi veri, e gli strumenti della mappa li prendono tutti.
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

gym = {"note": NOTA, "stanze": [], "strade": [], "pezzi": [], "scritte": [], "arredi": [], "mezzi": [], "nemici": [], "barche": [], "persone": [], "luoghi": [], "coste": [], "prove": []}

FATTA = 3           # le tappe pronte: lo stesso numero di Gym.TappaFatta
paese = {}          # gym_paesino.json: lo riempie paesino()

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

    def bottone(self, g, t, u, v, r, terra=False):
        """Il fungo rosso da premere con E; che cosa fa sta scritto su un cartello dietro o, con "terra", sul pavimento davanti."""
        q = math.radians(r)
        self.cilindro("cordolo", u, v, 0.4, 1.0, 0.3, y=0.06)
        self.cilindro("rosso", u, v, 0.2, 0.08, y=1.06, g="bottone_" + g)
        if terra:
            self.scritta(t, u + 1.1 * math.sin(q), 0.07, v + 1.1 * math.cos(q), r, 0.24, terra=True)
            return
        a, b = u - 0.8 * math.sin(q), v - 0.8 * math.cos(q)
        self.scatola("ferro", a, b, 0.08, 1.7, 0.08, y=0.06, r=r)
        self.scatola("bianco", a, b, 0.5 + 0.2 * len(t), 0.58, 0.08, y=1.7, r=r)
        self.scritta(t, a + 0.06 * math.sin(q), 1.99, b + 0.06 * math.cos(q), r, 0.32)

    def totem(self, id, nome, u, v, r):
        """Uno schermo in piedi col cerchio viola davanti, come quelli delle attività."""
        q, g = math.radians(r), "totem_" + id
        self.scatola("cordolo", u, v, 3.4, 0.25, 1.4, y=0.06, r=r)
        self.scatola("tufo", u, v, 2.8, 3.2, 0.8, y=0.31, r=r)
        self.scatola("scuro", u, v + 0.42 * math.cos(q), 2.3, 1.5, 0.06, y=1.2, r=r, g=g)     # lo schermo
        self.scatola("cordolo", u, v, 3.1, 0.15, 1.1, y=3.51, r=r)
        self.scritta(nome, u, 3.1, v + 0.44 * math.cos(q), r, 0.36)
        self.cilindro("viola", u, v + 2.4 * math.cos(q), 0.9, 0.02, y=0.06, g=g)              # il marcatore, viola come le attività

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
    tabellone(16.5, 155, "Le stanze", ["1 Corpo   2 Poligono", "3 Arena   4 Guida", "5 Menu   6 Vicoli", "7 Autorimessa   8 Paesino", "9 Porto   10 Camerino", "11 Missione   12 Vuota"])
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
        s.totem(id.strip(":").lower(), nome, 92 - (i % 6) * 16, 25 if nord else 5, 180 if nord else 0)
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


# ------------------------------------------------------------------ le stanze della seconda tappa

def vicoli():
    """Dove la visuale si trova i muri addosso: vicoli sempre più larghi, un gomito, un arco basso, un portico."""
    s = Stanza("vicoli", 6, "Vicoli e telecamera", 2, (10, 221, 116, 261), (6, 241, 90), "La visuale non entra nei muri, a piedi e in auto")
    s.pavimento()
    s.portale(0, 20, 270)
    alto = 5.0

    def casa(u0, v0, u1, v1):
        """Un isolato pieno, col suo cornicione dentro il filo del muro: fuori la visuale ci urterebbe."""
        s.scatola("tufo", (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, alto, v1 - v0, y=0.06)
        s.scatola("cordolo", (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0 - 0.2, 0.25, v1 - v0 - 0.2, y=0.06 + alto)

    def visuale(id, valore, da, a):
        s.prova(id, "visuale", valore, "m", True, (da[0], 0.06, da[1]), (a[0], 0.06, a[1]))

    # quattro vicoli da ovest a est, lunghi 28 m: nel primo si passa solo a piedi, nel terzo e nel quarto anche in auto
    v = 1.0
    for largo, sotto, chi in ((1.2, 4.0, "a piedi"), (1.6, 6.9, "in Vespa e in Ape"), (2.5, 6.9, "in auto"), (4.0, 6.9, "in auto")):
        casa(16, v, 44, v + sotto)
        v += sotto
        c = v + largo / 2
        id = f"vicolo_{round(largo * 100)}"
        s.scatola("gym_si", 30, c, 28, 0.01, largo, y=0.06)
        for u, r in ((13.6, 270), (46.4, 90)):
            s.scritta(numero(largo) + " m", u, 0.07, c, r, 0.8, terra=True)
        s.scritta(chi, 11.9, 0.07, c, 270, 0.42, terra=True)
        s.luce(id, 15.4, v - 0.7)
        visuale(id, largo, (16, c), (44, c))
        v += largo
    casa(16, v, 44, 39)
    # un anello largo 4 m (di meno un'auto grande non gira in una volta) con due gomiti, un'uscita a levante e, nel lato di sotto, un arco lungo 10 m
    casa(54, 10, 80, 30)
    casa(54, 34, 87, 39)
    casa(54, 1, 87, 6)
    casa(84, 6, 87, 18)
    casa(84, 22, 87, 34)
    s.scritta("Gomito", 51.5, 0.07, 32, 270, 0.8, terra=True)
    s.luce("gomito", 53.4, 29.7)
    visuale("gomito", 4, (54, 32), (82, 22))
    luce = 2.3
    s.scatola("gym_si", 65, 8, 10, alto - luce, 4, y=0.06 + luce)
    for u, r in ((59.95, 270), (70.05, 90)):
        s.scritta(numero(luce) + " m", u, 0.06 + luce + 0.5, 8, r, 0.5, CHIARO)
    s.scritta("Arco basso", 51.5, 0.07, 8, 270, 0.8, terra=True)
    s.luce("arco", 53.4, 10.4)
    visuale("arco", luce, (58, 8), (72, 8))
    # portico: pilastri sottili e un tetto a 3,4 m, da girarci in mezzo
    for i in range(4):
        for k in range(5):
            s.cilindro("tufo", 91 + i * 4, 10 + k * 5, 0.3, 3.4, y=0.06)
    s.scatola("cordolo", 97, 20, 14, 0.35, 22, y=3.46)
    s.scritta("Portico", 97, 0.07, 6.5, 180, 0.8, terra=True)
    s.luce("portico", 89.4, 17.2)
    visuale("portico", 3.4, (90, 22.5), (104, 22.5))
    for model, v in ((462, 27.5), (600, 30.5), (401, 33.5), (516, 36.5)):
        s.mezzo(model, 6, v, 90)
    return s


def misure_veicoli():
    """[(voce di veicoli.json, larghezza, altezza, quanto sporge davanti al centro delle ruote, quanto dietro)], dalle forme viste da lontano."""
    sys.path.insert(0, os.path.join(RADICE, "Tools"))
    import veicoli_lontani
    with open(os.path.join(RIS, "veicoli.json"), encoding="utf-8") as f:
        elenco = json.load(f)["veicoli"]
    for q in elenco:
        punti = veicoli_lontani.leggi(os.path.join(RIS, "VeicoliLontani", f"{q['model']}.bytes"))["pos"]
        x, y, z = ([p[i] for p in punti] for i in range(3))
        yield q, max(x) - min(x), max(y) - min(y), max(z), -min(z)


AUTO = ("utilitaria", "berlina", "sportiva", "supercar", "limousine")


def autorimessa():
    """Tutti i mezzi del gioco, uno per modello, coi loro nomi: quattro file col muso sulla corsia."""
    s = Stanza("autorimessa", 7, "Autorimessa", 2, (-116, 133, -10, 207), (-6, 170, 270), "Tutti i mezzi: sedersi, sportelli, targhe, stemmi, auto viste da lontano")
    s.pavimento()
    s.portale(106, 37, 90, luce=10)
    tutti = list(misure_veicoli())
    auto = sorted((m for m in tutti if m[0]["classe"] in AUTO), key=lambda m: AUTO.index(m[0]["classe"]))
    piccoli = [m for m in tutti if m[0]["classe"].startswith("moto") or m[0]["classe"] in ("ape", "trattore")]
    grossi = [m for m in tutti if m not in auto and m not in piccoli]
    meta = (len(auto) + 1) // 2
    # fila, muso (v), verso, passo minimo fra due mezzi, da dove comincia (da levante)
    for titolo, fila, muso, r, aria, da in (("Auto", auto[:meta], 42.0, 180, 1.85, 97), ("Auto", auto[meta:], 32.0, 0, 1.85, 97),
                                            ("Furgoni, camion e corriere", grossi, 58.5, 180, 2.4, 80), ("Moto, Ape e trattore", piccoli, 11.0, 0, 2.2, 66)):
        v = 1 if r == 180 else -1                  # da che parte sta la coda
        lungo = max(a + b for _, _, _, a, b in fila)
        u = da
        s.scatola("vernice", u, muso + v * lungo / 2, 0.1, 0.01, lungo, y=0.06)
        for q, larga, _, avanti, _ in fila:
            passo = larga + aria
            c = u - passo / 2
            s.mezzo(q["model"], c, muso + v * avanti, r)
            u -= passo
            s.scatola("vernice", u, muso + v * lungo / 2, 0.1, 0.01, lungo, y=0.06)
            for i, (t, h) in enumerate(((q["marca"], 0.24), (q["modello"], 0.34))):      # il nome per terra, davanti al muso
                h = min(h, (passo - 0.3) / (0.62 * len(t)))
                s.scritta(t, c, 0.07, muso - v * (0.55 + i * 0.5), r, h, terra=True)
        assert u > 1, f"autorimessa: la fila «{titolo}» non ci sta ({u:.1f} m)"
        s.scritta(titolo, da + 1.2 if titolo == "Auto" else da + 6 + len(titolo) * 0.2, 0.07, muso - v * 1.6 if titolo != "Auto" else muso + v * 2.5, r, 0.8, terra=True)
    # da qui le auto oltre la riga sono quelle leggere (Core/AutoLontana.cs): la visuale sta 4 m dietro a Uccio
    s.cilindro("gym_si", 97, 37, 0.8, 0.02, y=0.06)
    s.scritta("guarda da qui", 98.6, 0.07, 37, 90, 0.42, terra=True)
    s.scatola("gym_no", 97 + 4.1 - 40, 37, 0.3, 0.02, 8.6, y=0.06)
    s.scritta("40 m: di là auto leggere", 97 + 4.1 - 38.6, 0.085, 37, 90, 0.5, terra=True)
    s.cilindro("cordolo", 100.5, 32.5, 0.4, 1.0, 0.3, y=0.06)
    s.cilindro("rosso", 100.5, 32.5, 0.2, 0.08, y=1.06, g="bottone_sportelli")
    s.cartello("apri gli sportelli", 100.5, 31.2, 90)
    return s


# il paesino, in metri dal suo centro: vie larghe 8, 7 e 6,2 m, isolati da 35 m
CENTRO = (63, 331)


def paesino():
    """Quattro isolati e un incrocio col semaforo, nel formato dei paesi veri: case, traffico, passanti e cartelli li fa il gioco."""
    x0, z0, x1, z1 = 10, 271, 116, 391
    cx, cz = CENTRO
    s = Stanza("paesino", 8, "Paesino", 2, (x0, z0, x1, z1), (6, cz, 90), "Semaforo, traffico, passanti, stelle, posto di blocco")
    for u, v, lx, lz in ((53, 0, 106, 0.25), (53, 120, 106, 0.25), (0, 25, 0.25, 50), (0, 95, 0.25, 50), (106, 25, 0.25, 50), (106, 95, 0.25, 50)):
        s.scatola("cordolo", u, v, lx, 0.12, lz)
    s.portale(-0.6, 60, 270, luce=11.4)
    LUNGA, CORTA, GIRO = 44, 45, 6.2                                    # dove passano le vie del giro, e quanto sono larghe
    vie, case, segnali = [], [], {}

    def via(nome, kind, larga, punti, marciapiede=1.2, **altro):
        vie.append({"kind": kind, "name": nome, "width": larga, "marciapiede": marciapiede, **altro, "points": [n2(k) for p in punti for k in p]})

    # i punti in comune sono gli incroci; quelli in mezzo servono a far nascere traffico e passanti
    via("Corso della Prova", "tertiary", 8, [(-53, 0), (-LUNGA, 0), (-22, 0), (0, 0), (22, 0), (LUNGA, 0), (53, 0)], 1.4, limite=50, sosta=1)
    via("Via del Collaudo", "residential", 7, [(0, -CORTA), (0, -23), (0, 0), (0, 23), (0, CORTA)], limite=30)
    for q, nome in ((-1, "Via di Sotto"), (1, "Via di Sopra")):
        via(nome, "residential", GIRO, [(-LUNGA, q * CORTA), (-22, q * CORTA), (0, q * CORTA), (22, q * CORTA), (LUNGA, q * CORTA)], limite=30)
    for q, nome in ((-1, "Via di Ponente"), (1, "Via di Levante")):
        via(nome, "residential", GIRO, [(q * LUNGA, -CORTA), (q * LUNGA, -23), (q * LUNGA, 0), (q * LUNGA, 23), (q * LUNGA, CORTA)], limite=30)
    # due vicoli per seminare i Carabinieri: uno dritto, uno col gomito
    via("Vico Dritto", "pedestrian", 2.6, [(-LUNGA, -23), (0, -23)], 0)
    via("Vico Storto", "pedestrian", 2.6, [(0, 23), (-22, 23), (-22, CORTA)], 0)

    def casa(xa, ya, xb, yb, h):
        case.append(((xa, ya), (xa, yb), (xb, yb), (xb, ya), h))         # in senso orario, come quasi tutte quelle vere
    a, b, c, d, e = 4.8, 5.5, 39.6, 40.6, 8.7
    # a nord-est case basse attorno a un cortile chiuso
    for i, (sotto, sopra) in enumerate(((7.4, 4.3), (7.7, 7.2), (4.4, 7.6), (10.4, 4.5))):
        casa(a + i * e, b, a + (i + 1) * e, 16.5, sotto)
        casa(a + i * e, 29.6, a + (i + 1) * e, d, sopra)
    for i, h in enumerate((4.2, 7.3)):
        casa(a, 16.5 + i * 6.55, 14.8, 16.5 + (i + 1) * 6.55, h)
        casa(29.6, 16.5 + i * 6.55, c, 16.5 + (i + 1) * 6.55, h + 0.3)
    # a nord-ovest il vicolo col gomito
    for i, h in enumerate((7.5, 4.4, 7.8, 10.6)):
        casa(-c + i * e, b, -c + (i + 1) * e, 21.6, h)
    casa(-20.6, 24.4, -12.7, d, 7.3)
    casa(-12.7, 24.4, -a, d, 4.5)
    casa(-c, 21.6, -23.4, 31, 4.4)
    casa(-c, 31, -23.4, d, 7.6)
    # a sud-ovest i palazzi, col vicolo dritto
    casa(-c, -21.6, -22.2, -b, 13.4)
    casa(-22.2, -21.6, -a, -b, 10.5)
    casa(-c, -d, -28, -24.4, 7.4)
    casa(-28, -d, -16.4, -24.4, 4.4)
    casa(-16.4, -d, -a, -24.4, 16.5)
    # fuori dal giro una fila di case a nord e una a sud, che chiudono la vista
    for i, h in enumerate((7.4, 4.4, 10.5, 7.6, 4.3)):
        casa(-40 + i * 16, 49.5, -40 + (i + 1) * 16, 59, h)
        casa(-40 + i * 16, -59, -40 + (i + 1) * 16, -49.5, h + 0.2)

    def comuni(i):
        """I lati che per più di metà sono contro un'altra casa: lì niente porte e finestre."""
        r = []
        for k in range(4):
            p, q = case[i][k], case[i][(k + 1) % 4]
            asse = 0 if p[0] == q[0] else 1                              # 0 = lato verticale
            su = 1 - asse
            coperto = 0
            for j, altra in enumerate(case):
                if j == i or not any(abs(v[asse] - p[asse]) < 0.01 for v in altra[:4]):
                    continue
                lo, hi = min(v[su] for v in altra[:4]), max(v[su] for v in altra[:4])
                coperto += max(0, min(hi, max(p[su], q[su])) - max(lo, min(p[su], q[su])))
            if coperto > abs(q[su] - p[su]) * 0.5:
                r.append(k)
        return r

    def segnale(k, *p):
        segnali.setdefault(k, []).extend(n2(v) for v in p)
    for q in (-1, 1):                                                   # il giro si ferma sul corso, il resto dà la precedenza
        for lato in (-1, 1):
            segnale("stop", q * LUNGA, lato * 6.4, 180 if lato > 0 else 0, GIRO, 2.2)
        segnale("precedenza", 0, q * (CORTA - 5.2), 0 if q > 0 else 180, 7, 2.2)
        segnale("strisce", q * 6.9, 0, 90, 8, 0)
        segnale("strisce", 0, q * 7.6, 0, 7, 0)
    bracci = []
    for x, y, vx, vy, larga, fase in ((-9.4, 0, 1, 0, 8, 0), (9.4, 0, -1, 0, 8, 0), (0, -10.1, 0, 1, 7, 1), (0, 10.1, 0, -1, 7, 1)):
        bracci += [x, y, vx, vy, larga, fase]
    # chi guida per conto suo non esce dal paesino: le Gazzelle e chi gioca sì
    svolte = []
    for q in (-1, 1):
        for da in ((q * LUNGA, 23), (q * LUNGA, -23), (q * 22, 0)):
            svolte += [*da, q * LUNGA, 0, q * 53, 0]
    lato, cella = 100, 2                                                 # terra da pavimentare solo dentro la stanza (classe 8 = molo: si lascia stare)
    tratti = []
    for riga in range(lato):
        for col in range(lato):
            x, y = (col + 0.5) * cella - lato, (riga + 0.5) * cella - lato
            classe = 0 if abs(x) < 53 and abs(y) < 60 else 8
            if tratti and tratti[-2] == classe:
                tratti[-1] += 1
            else:
                tratti += [classe, 1]
    paese.clear()
    paese.update({
        "town": "gym_paesino", "centerLat": 0, "centerLon": 0, "radius": 80, "moderno": True, "ways": vie,
        "buildings": [{"levels": 0, "height": q[4], "gronda": q[4], "kind": "yes", "name": "", "comuni": comuni(i), "points": [n2(k) for p in q[:4] for k in p]}
                      for i, q in enumerate(case)],
        "areas": [{"kind": "piazza", "name": "Piazza Palestra", "points": [a, -25, a, -b, c, -b, c, -25]},
                  {"kind": "parcheggio", "name": "", "points": [a + 0.6, -39.4, a + 0.6, -28, c - 0.6, -28, c - 0.6, -39.4]}],
        "oggetti": [{"kind": "albero", "x": n2(a + 3 + i * 7.2), "y": -26.4} for i in range(5)],
        "muri": [{"kind": "muro", "height": 2.4, "points": [q * 51.5, k * 7.5, q * 51.5, k * 59]} for q in (-1, 1) for k in (-1, 1)],
        "semafori": [{"x": 0, "y": 0, "bracci": bracci}],
        "segnali": [{"k": k, "p": p} for k, p in segnali.items()],
        "svolte": svolte, "natura": {"cella": cella, "lato": lato, "tratti": tratti},
    })
    # appena dentro, a destra, fra il muro e la via: i bottoni e due auto per scappare (il posto di blocco è 70 m più avanti)
    for i, (g, t) in enumerate((("stella_1", "una stella"), ("stella_3", "tre stelle"), ("blocco", "posto di blocco"))):
        s.bottone(g, t, 3.2, 49.5 - i * 3.4, 90)
    for i, model in enumerate((540, 462)):
        s.mezzo(model, 3.2, 33 - i * 5, 0)
    s.prova("blocco", "blocco", 3, "stelle", True, (31, 0, 60), (75, 0, 60))        # chi scappa va da ponente a levante: il blocco è sul corso
    return s


# ------------------------------------------------------------------ le stanze della terza tappa

ACQUA, RIVA = -0.6, 12      # quota del mare (Boat.WaterY), e a che metro della stanza comincia


def coste():
    """Tutta la costa della Gym, da levante a ponente: scogli, la banchina e la spiaggia del porto, ancora scogli. Oltre i 600 metri non si vede: la terra finisce e basta."""
    z = 435 + RIVA
    for tipo, punti in (("ponte", (2000, 560, 600, 560)),
                        ("scoglio", (600, 560, 505, 528, 430, 507, 362, 526, 300, 518, 262, 494, 226, 479, 190, 484, 164, 472, 140, 478, 118, 470, 101, 459, 88, 464, 76, 452, 65, z)),
                        ("banchina", (65, z, -15, z)), ("spiaggia", (-15, z, -65, z)),
                        ("scoglio", (-65, z, -77, 454, -92, 450, -108, 463, -131, 467, -152, 480, -188, 476, -226, 497, -268, 490, -318, 511, -392, 505, -470, 534, -600, 552)),
                        ("ponte", (-600, 552, -2000, 560))):
        gym["coste"].append({"tipo": tipo, "punti": [n2(q) for q in punti]})


def porto():
    coste()
    s = Stanza("porto", 9, "Porto e nuoto", 3, (-65, 435, 65, 497), (0, 431, 0), "Entrare in acqua, nuotare, risalire, tuffarsi, guidare le barche")
    s.scatola("gym_griglia", 25, RIVA / 2, 50, 0.06, RIVA)
    s.scatola("gym_griglia", 90, 5.75, 80, 0.06, 11.5)              # poi c'è il cordolo della banchina, quella vera del gioco (Riva.cs)
    for u, v, a, b in ((65, 0, 130.3, 0.3), (0, RIVA / 2, 0.3, RIVA - 0.3), (130, RIVA / 2, 0.3, RIVA - 0.3)):
        s.scatola("cordolo", u, v, a, 0.1, b)
    s.portale(65, 0, 180)

    def palo(t, u, v, h=0.34, c=SCURO):
        """Un cartello piantato sul fondo, che guarda chi arriva da terra."""
        s.scatola("ferro", u, v, 0.1, 4.0, 0.1, y=-3.1)
        s.scatola("bianco", u, v, 0.5 + 0.62 * h * len(t), h + 0.26, 0.08, y=0.7)
        s.scritta(t, u, 0.83 + h / 2, v - 0.06, 180, h, c)

    # la spiaggia scende di un metro ogni dieci: Ped.cs fa nuotare quando l'acqua supera 95 cm
    s.rampa("sabbia", 25, RIVA + 15.5, 50, 3.1, 31, r=180, y=-3.04)
    fondo = lambda v: 0.06 - 0.1 * (v - RIVA)
    for profondo in (0.5, 1.0, 1.5):
        palo(numero(profondo) + " m", 47, RIVA + (0.06 - ACQUA + profondo) * 10)
    s.scritta("Entra in acqua camminando", 17, 0.07, 6.5, 180, 0.7, terra=True)
    for u, id, t in ((13, "acqua_entra", "si nuota"), (21, "acqua_esce", "si esce")):
        s.luce(id, u, 11)
        s.scritta(t, u, 0.07, 9.8, 180, 0.34, terra=True)
        s.prova(id, id, 0.95, "m", True, (25, 0.06, 11), (25, ACQUA - 0.95, RIVA + 16.1))
    for i, (u, v) in enumerate(((4, 14.2), (8.6, 15.4), (13.4, 14.0))):
        s.arredo(f"spiaggia_ombrellone_{i + 1}", u, v, y=fondo(v) - 0.05)
        s.arredo("spiaggia_lettino_blu_1", u + 1.4, v + 0.2, 0, y=fondo(v) + 0.05)
    # in mare con l'auto: si spegne, si esce e si nuota
    s.mezzo(410, 37, 5, 0)
    s.scritta("in mare con l'auto", 37, 0.07, 9.6, 180, 0.4, terra=True)
    s.luce("auto_mare", 41.5, 11)
    s.prova("auto_mare", "auto_mare", 0, "", True, (37, 0.06, 5), (37, ACQUA, RIVA + 13))

    # il molo e le due barche
    s.scatola("cordolo", 52, RIVA + 22, 4, 3.16, 44, y=-3.1)
    for v in (26, 34, 42, 50):
        s.arredo("porto_bitta", 53.6, v, y=0.06)
    for i, (id, t) in enumerate((("barca_sali_molo", "sali dal molo"), ("barca_sali_acqua", "sali dall'acqua"), ("barca_scendi_molo", "scendi sul molo"), ("barca_scendi_mare", "scendi in mare"))):
        s.luce(id, 50.5, 16 + i * 2.6, y=0.06)
        s.scritta(t, 52.4, 0.07, 16 + i * 2.6, 180, 0.3, terra=True)
        s.prova(id, "barca", 0, "", True, (57, ACQUA, 30), (57, ACQUA, 30))
    for kind, v in (("gozzo", 31), ("motoscafo", 42)):
        gym["barche"].append({"s": s.id, "kind": kind, "p": s.pos(57.2, ACQUA, v), "r": 0})
    # cento metri di corsa, dritti davanti alle barche
    for v, m, t in ((70, "rosso", "via"), (120, "bianco", ""), (170, "rosso", "100 m")):
        for u in (47, 73):
            s.cilindro(m, u, v, 0.55, 1.5, 0.3, y=-1.0)
        if t:
            palo(t, 74.5, v, 0.8)
    s.prova("corsa_barca", "corsa", 100, "m", True, (60, ACQUA, 70), (60, ACQUA, 170))

    # una vasca da 25 metri sotto la banchina
    for u in range(62, 88, 5):
        for v in (15.4, 20.6):
            s.arredo(f"spiaggia_boa_{1 + u % 2}", u, v, y=ACQUA)
    palo("via", 62, 21.4)
    palo("25 m", 87, 21.4)
    s.scritta("Nuota 25 metri", 74.5, 0.07, 9.6, 180, 0.6, terra=True)
    s.prova("nuoto", "nuoto", 25, "m", True, (62, ACQUA, 18), (87, ACQUA, 18))
    # dall'acqua ci si tira su fino a 1,7 m
    s.scritta("Tirati su dall'acqua", 98, 0.07, 9.6, 180, 0.6, terra=True)
    for i, (h, ok) in enumerate(((0.5, 1), (1.0, 1), (1.5, 1), (2.0, 0), (2.5, 0))):
        u, v, alto = 70 + i * 11, 32, ACQUA + h
        s.scatola("gym_si" if ok else "gym_no", u, v, 4, alto + 3.1, 4, y=-3.1)
        s.scatola("ferro", u, v + 1.85, 0.08, 1.0, 0.08, y=alto)
        s.scatola("bianco", u, v + 1.85, 2.4, 0.8, 0.08, y=alto + 1.0)
        s.scritta(numero(h) + " m", u, alto + 1.4, v + 1.79, 180, 0.5)
        s.luce(f"sale_{round(h * 100)}", u + 1.7, v + 1.7, y=alto)
        s.prova(f"sale_{round(h * 100)}", "sale", h, "m", bool(ok), (u, ACQUA, v - 2), (u, alto, v))
    # il tuffo: in acqua non ci si fa male
    alto = ACQUA + 12
    s.scatola("gym_griglia", 122, 6, 4, alto - 0.36, 4, y=0.06)
    s.scatola("gym_si", 122, 10, 4, 0.3, 12, y=alto - 0.3)
    s.scritta("tuffo da 12 m", 122, 4.6, 3.96, 180, 0.42)
    s.cilindro("gym_si", 117.4, 7, 0.8, 0.06, y=0.06, g="ascensore_tuffo")
    s.scritta("su", 117.4, 0.13, 7, 180, 0.5, CHIARO, terra=True)
    s.luce("caduta_tuffo", 118.4, 10.6)
    s.prova("caduta_tuffo", "tuffo", 12, "m", True, (122, alto, 6), (122, ACQUA, 24))
    return s


def camerino():
    s = Stanza("camerino", 10, "Camerino", 3, (-116, 98, -10, 125), (-14, 111.5, 270), "Tutti i personaggi, i vestiti, i gesti, la luce di giorno e di notte")
    s.pavimento()
    s.portale(106, 13.5, 90)
    for u, v in ((60, 2), (60, 25), (103, 2), (103, 25), (2, 13.5)):
        s.arredo("lampione", u, v)
    # i personaggi su quattro file, due per lato: dietro stanno su un gradone, sfalsati, così si vedono tutti
    with open(os.path.join(RIS, "personaggi.json"), encoding="utf-8") as f:
        catalogo = json.load(f)
    tutti = [p for p in catalogo["personaggi"] if p["model"]]                    # Uccio no: è di là coi suoi vestiti
    passo, colonne = 2.22, 23
    file = ((8.7, 0, 0, 0.06), (18.3, 180, 0, 0.06), (5, 0, passo / 2, 0.56), (22, 180, passo / 2, 0.56))      # v, verso, sfalsata, quota
    for v in (5, 22):
        s.scatola("cordolo", 30, v, 56, 0.5, 3.2, y=0.06)
    if len(tutti) > colonne * len(file):
        raise SystemExit(f"Camerino: {len(tutti)} personaggi, ma i posti sono {colonne * len(file)}: allunga le file")
    for i, p in enumerate(tutti):
        v, r, sfalsa, y = file[i // colonne]
        u = 54.4 - (i % colonne) * passo + sfalsa
        gym["persone"].append({"s": s.id, "model": p["model"], "p": s.pos(u, y, v), "r": r})
        nome = f'{p["nome"].split(" (")[0].split(" / ")[0]} {p["model"]}'
        h, avanti = min(0.2, (passo - 0.3) / (0.62 * len(nome))), 1 if r == 0 else -1
        if y > 0.1:
            s.scritta(nome, u, 0.32, v + 1.63 * avanti, r, h)
        else:
            s.scritta(nome, u, 0.07, v + 1.0 * avanti, r, h, terra=True)
    # il guardaroba: un manichino per vestito, col suo bottone
    s.scritta("Vestiti", 81, 0.07, 13.2, 180, 0.6, terra=True)
    for i, o in enumerate(catalogo["outfitsGiocatore"]):
        u = 64 + i * 5.8
        s.cilindro("cordolo", u, 21.5, 0.9, 0.3, 0.8, y=0.06)
        gym["persone"].append({"s": s.id, "model": 0, "v": o["id"], "p": s.pos(u, 0.36, 21.5), "r": 180})
        s.bottone("vestito_" + o["id"], o["label"], u, 18, 180, terra=True)
    for i, (g, t) in enumerate((("gesti", "gesti"), ("gino", "Uccio o Gino"), ("ora", "che ora è"), ("tempo", "che tempo fa"))):
        s.bottone(g, t, 67 + i * 9.4, 6, 0)
    return s


# i passi che una missione può avere, nell'ordine in cui li fa la missione finta, e come si chiamano sul muro
PASSI = (("message", "messaggio"), ("spawnPeds", "arrivano"), ("dialogue", "dialogo"), ("goto", "vai qui"), ("spawnVehicle", "un mezzo"), ("enterVehicle", "sali"), ("timer", "a tempo"),
         ("deliver", "consegna"), ("clearTimer", "stop tempo"), ("giveWeapon", "un'arma"), ("attack", "ti attaccano"), ("killAll", "stendili"), ("heal", "vita piena"), ("despawn", "spariscono"),
         ("protect", "proteggi"), ("escape", "allontanati"), ("wait", "aspetta"), ("scoppio", "scoppio"), ("incendio", "incendio"), ("bet", "scommetti"), ("setHour", "cambia ora"),
         ("fuochiArtificio", "fuochi"), ("playAs", "sei Gino"), ("chase", "ti inseguono"))


def missione():
    s = Stanza("missione", 11, "Missione finta", 3, (-116, 66, -10, 93), (-14, 79.5, 270), "Tutti i passi di una missione in fila, e una da perdere apposta")
    s.pavimento()
    s.portale(106, 13.5, 90)
    s.totem("passi", "Tutti i passi", 96, 3, 0)
    s.totem("riprova", "Riprova", 87, 3, 0)
    s.luce("riprova", 84.4, 5)
    # il muro coi passi: ognuno ha la sua lampada
    largo = 3.2
    u0 = 101 - largo * len(PASSI)
    s.scatola("tufo", u0 + largo * len(PASSI) / 2, 25.6, largo * len(PASSI) + 0.4, 2.2, 0.4, y=0.06)
    s.scatola("cordolo", u0 + largo * len(PASSI) / 2, 25.6, largo * len(PASSI) + 0.7, 0.14, 0.7, y=2.26)
    for i, (tipo, t) in enumerate(PASSI):
        u = 101 - largo * (i + 0.5)                                     # si legge venendo dall'ingresso: il primo è a levante
        s.scatola("bianco", u, 25.38, largo - 0.24, 1.0, 0.06, y=0.85)
        s.scritta(str(i + 1), u, 1.6, 25.33, 180, 0.24, ROSSO)
        s.scritta(t, u, 1.16, 25.33, 180, min(0.36, (largo - 0.5) / (0.62 * len(t))))
        s.cilindro("spenta", u, 25.6, 0.2, 0.34, y=2.4, g="luce_passo_" + tipo)
    for u, v in ((104, 2), (104, 25), (52, 1.5), (3, 2), (3, 25)):
        s.arredo("lampione", u, v)
    for u in (30, 56, 82):
        s.scatola("vernice", u, 12, 0.12, 0.01, 18, y=0.06)
    gym["luoghi"] += [
        {"id": "gym_incendio", "p": s.pos(9, 0, 8), "r": 0, "missione": "gym_passi", "prima": "ulivo_secco_1:0,0,0.8", "dopo": "uliveto_bruciato_1:0,0,1", "fuochi": "0,0,0.8;1.4,0.9,0.5"},
        {"id": "gym_fuochi", "p": [-330, 0, 80], "r": 0},
    ]
    return s


def controlla_scene():
    """Le missioni finte (gym_scene.json) usano solo posti che ci sono, e quella dei passi li fa tutti: se nel codice ne nasce uno nuovo, qui si vede."""
    guai = []
    with open(os.path.join(RIS, "gym_scene.json"), encoding="utf-8") as f:
        scene = {m["id"]: m for m in json.load(f)["scene"]}
    posti = {"gym", "gym_arena"} | {q["id"] for q in gym["luoghi"]} | {"gym_" + e["g"][6:] for e in gym["pezzi"] if e.get("g", "").startswith("totem_")}
    for id, m in scene.items():
        nati = set()
        for i, p in enumerate(m["steps"]):
            dove = f"gym_scene.json, {id}, passo {i + 1} ({p['type']})"
            if p.get("poi") and p["poi"] not in posti:
                guai.append(f"{dove}: il posto {p['poi']} non c'è")
            for tag in {p.get("vehicleTag"), p.get("tag") if p["type"] in ("enterVehicle", "killAll", "escape", "despawn", "attack", "protect") else None} - {None}:
                if tag not in nati:
                    guai.append(f"{dove}: «{tag}» non è ancora nato, o è già sparito")
            if p["type"] == "despawn":
                nati.discard(p["tag"])
            elif p.get("tag"):
                nati.add(p["tag"])
    codice = leggi("Missions/MissionManager.cs")
    codice = codice[codice.index("IEnumerator RunStep("):codice.index("IEnumerator Dialogue(")]
    noti = set(re.findall(r'case "(\w+)"', codice))
    fatti = list(dict.fromkeys(p["type"] for p in scene["gym_passi"]["steps"]))
    if noti != set(fatti):
        guai.append(f"la missione finta non fa questi passi, o ne fa di sconosciuti: {', '.join(sorted(noti ^ set(fatti)))}")
    if fatti != [t for t, _ in PASSI]:
        guai.append("i passi sul muro (PASSI) non sono nell'ordine in cui li fa la missione finta gym_passi")
    return guai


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
        # il corso del paesino comincia e finisce sui bordi della stanza: da lì al viale e all'anello ci pensano queste due
        {"id": "paesino_ovest", "tipo": "asfalto_nuovo", "larghezza": 8, "punti": [0, CENTRO[1], CENTRO[0] - 53, CENTRO[1]]},
        {"id": "paesino_est", "tipo": "asfalto_nuovo", "larghezza": 8, "punti": [CENTRO[0] + 53, CENTRO[1], 140, CENTRO[1]]},
    ]


def verde():
    """Ulivi lungo il viale, mai davanti a un ingresso."""
    ingressi = [(-1, 266), (-1, 356), (-1, 46), (1, 45), (-1, 214), (1, 24), (1, 241), (-1, 170), (1, 331), (-1, 111.5), (-1, 79.5)]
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
    fuori = {"poligono": (-132, 221, -86, 391), "guida": (10, -210, 156, 452), "porto": (-65, 435, 65, 606)}   # un pezzo di anello, un pezzo di mare
    for e in gym["pezzi"] + gym["scritte"] + gym["arredi"] + gym["mezzi"] + gym["barche"] + gym["persone"]:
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

    # i mezzi fermi non si toccano: lunghi e larghi come sono davvero (chi è girato di traverso conta per quello che occupa)
    ingombri = {q["model"]: (larga, dietro, avanti) for q, larga, _, avanti, dietro in misure_veicoli()}
    posti = []
    for m in gym["mezzi"]:
        if m["model"] in ingombri:
            larga, dietro, avanti = ingombri[m["model"]]
            q = math.radians(m["r"])
            capi = [(m["p"][0] + math.sin(q) * k, m["p"][2] + math.cos(q) * k) for k in (-dietro, avanti)]
            lx, lz = abs(math.cos(q)) * larga / 2, abs(math.sin(q)) * larga / 2
            posti.append((m, min(x for x, _ in capi) - lx, min(z for _, z in capi) - lz, max(x for x, _ in capi) + lx, max(z for _, z in capi) + lz))
    for i, (m, *p) in enumerate(posti):
        for o, *q in posti[i + 1:]:
            if m["s"] == o["s"] and p[0] < q[2] + 0.4 and q[0] < p[2] + 0.4 and p[1] < q[3] + 0.4 and q[1] < p[3] + 0.4:
                guai.append(f"{m['s']}: i mezzi {m['model']} e {o['model']} si toccano")
    for m in modelli - {m["model"] for m in gym["mezzi"] if m["s"] == "autorimessa"}:
        guai.append(f"il mezzo {m} non è nell'autorimessa")
    # nel paesino le vie si incontrano in un punto che hanno tutte e due, e nessuna casa ci sta sopra
    for w in paese["ways"]:
        p = list(zip(w["points"][::2], w["points"][1::2]))
        mezza = w["width"] / 2 + w["marciapiede"]
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            for b in paese["buildings"]:
                xs, ys = b["points"][::2], b["points"][1::2]
                if min(xa, xb) - mezza * (ya != yb) < max(xs) - 0.01 and max(xa, xb) + mezza * (ya != yb) > min(xs) + 0.01 and \
                        min(ya, yb) - mezza * (xa != xb) < max(ys) - 0.01 and max(ya, yb) + mezza * (xa != xb) > min(ys) + 0.01:
                    guai.append(f"paesino: una casa a ({min(xs)}, {min(ys)}) sta sulla {w['name']}")

    guai += controlla_scene()
    ped, armi, att = leggi("Core/Ped.cs"), leggi("Core/Weapons.cs"), leggi("Missions/SalentoActivities.cs")
    for cosa, testo in (("altezza dei muretti che si scavalcano", "h < 0.4f || h > 1.4f"), ("velocità di corsa", "runSpeed = 5.5f"), ("salto", "? 5.2f : -1f"),
                        ("caduta che fa male", "m_vy < -13f"), ("caduta con capriola", "m_vy < -8.5f"), ("statura", "cc.height = 1.75f"), ("statura da accovacciati", "AltoAccovacciato = 1.1f / 1.75f"), ("gradino", "Gradino = 0.3f"),
                        ("dove si comincia a nuotare", "IsSwimming ? 0.85f : 0.95f"), ("quanto ci si tira su dall'acqua", "pelo, 1.7f, true")):
        if testo not in ped:
            avvisi.append(f"in Ped.cs è cambiato: {cosa} (cercavo «{testo}»). Rivedi le misure delle stanze Corpo e Porto")
    if "WaterY = -0.6f" not in leggi("Core/Boat.cs"):
        avvisi.append("in Boat.cs è cambiata la quota del mare: rivedi la stanza Porto")
    if re.search(r"slopeLimit\s*=|stepOffset\s*=(?!\s*(Gradino|corto \? GradinoCorto : Gradino);)", ped):
        avvisi.append("in Ped.cs sono cambiati i gradini o la pendenza: rivedi la stanza Corpo")
    m = re.search(r"TappaFatta = (\d+)", leggi("World/Gym.cs"))
    if not m or int(m.group(1)) != FATTA:
        guai.append(f"Gym.TappaFatta e FATTA ({FATTA}) in genera_gym.py devono essere uguali")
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

    costa = [q for c in gym["coste"] for q in zip(c["punti"][::2], c["punti"][1::2])]
    d.polygon([qui(*q) for q in costa] + [qui(costa[-1][0], 2000), qui(costa[0][0], 2000)], fill=(104, 160, 194))
    d.line([qui(*q) for q in costa], fill=(160, 138, 118), width=round(1.6 * k), joint="curve")
    cx, cz = CENTRO
    linee = [(s["larghezza"], list(zip(s["punti"][::2], s["punti"][1::2]))) for s in gym["strade"]]
    vie = [(w["width"], [(cx + x, cz + y) for x, y in zip(w["points"][::2], w["points"][1::2])]) for w in paese["ways"]]

    def traccia(linee):
        for largo, colore in ((1.6, (128, 114, 96)), (0, (255, 255, 255))):
            for larghezza, punti in linee:
                punti = [qui(x, z) for x, z in punti]
                w = round((larghezza + largo) * k)
                d.line(punti, fill=colore, width=w, joint="curve")
                for x, y in punti:
                    d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=colore)
    traccia(linee)
    for s in gym["stanze"]:
        x0, z0, x1, z1 = s["riquadro"]
        pronta = s["tappa"] <= FATTA
        if s["id"] == "porto":
            z1 = z0 + RIVA                  # il resto della stanza è acqua
        d.rectangle((*qui(x0, z1), *qui(x1, z0)), fill=(216, 212, 203) if pronta else (229, 223, 204), outline=(160, 138, 118), width=round((1.2 if pronta else 0.5) * k))
    colori = {"gym_si": (214, 128, 84), "gym_no": (92, 132, 156), "gym_griglia": (201, 181, 160), "tufo": (160, 138, 118), "sterrato": (214, 188, 146),
              "sabbia": (246, 233, 190), "asfalto_nuovo": (176, 176, 180), "asfalto": (190, 190, 192), "viola": (150, 96, 170), "cordolo": (184, 168, 148)}
    for e in sorted(gym["pezzi"], key=lambda e: e["p"][1] + e["d"][1]):
        fondo = e["m"] in ("sterrato", "sabbia", "asfalto", "asfalto_nuovo")
        if e["m"] not in colori or e["p"][1] > 1.8 or e["p"][1] + e["d"][1] < -0.5 or (e["d"][1] < 0.1 and not fondo and e["m"] != "viola"):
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
    traccia(vie)
    for b in paese["buildings"]:
        d.polygon([qui(cx + x, cz + y) for x, y in zip(b["points"][::2], b["points"][1::2])], fill=(201, 181, 160), outline=(160, 138, 118))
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
        atrio(), corpo(), poligono(), arena(), guida(), menu(), vicoli(), autorimessa(), paesino(), porto(), camerino(), missione(), vuota(), strade(), verde()


def testo(dati):
    """Il JSON con una riga per ogni cosa, così le differenze in git si leggono."""
    righe = []
    for k, v in {"note": NOTA, **dati}.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            righe.append(f'"{k}": [\n' + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in v) + "\n]")
        else:
            righe.append(f'"{k}": {json.dumps(v, ensure_ascii=False)}')
    return "{\n" + ",\n".join(righe) + "\n}\n"


SCRITTI = (("gym.json", gym), ("gym_paesino.json", paese))


def verifica():
    """Per validate_salento.py: (errori, avvisi), compreso gym.json rimasto indietro rispetto a questo script."""
    costruisci()
    guai, avvisi = controlla()
    for nome, dati in SCRITTI:
        file = os.path.join(RIS, nome)
        if not os.path.exists(file):
            guai.append(f"manca {nome}: lancia Tools/genera_gym.py")
            continue
        with open(file, encoding="utf-8") as f:
            if f.read() != testo(dati):
                guai.append(f"{nome} non è quello che scrive Tools/genera_gym.py: rilancialo (il file non si tocca a mano)")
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
        for nome, dati in SCRITTI:
            out = os.path.join(RIS, nome)
            with open(out, "w", encoding="utf-8", newline="\n") as f:
                f.write(testo(dati))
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
    print(f"Gym: {sum(1 for s in gym['stanze'] if s['tappa'] <= FATTA)} stanze pronte su {len(gym['stanze'])}, {len(gym['pezzi'])} pezzi, "
          f"{len(gym['scritte'])} scritte, {len(gym['prove'])} prove: {len(guai)} errori, {len(avvisi)} avvisi")
    return 1 if guai else 0


if __name__ == "__main__":
    sys.exit(main())
