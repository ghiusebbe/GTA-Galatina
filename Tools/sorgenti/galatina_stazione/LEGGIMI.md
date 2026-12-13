# Stazione di Galatina: fonti

Modello tutto di geometria (`galatina_stazione()` in `Modelli/citta_salento.py`), senza foto proiettate.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL): fabbricato viaggiatori way 423859769 (28,5 x 8,5 m), pensilina
  way 423859510 (55 m lungo il primo binario), binari e marciapiedi (way 571078543, 165075210, 165075137, 165075151),
  casotto way 423859879.
- **Alzati**: due foto di Palickap su Wikimedia Commons, CC BY-SA 4.0, usate solo come riferimento:
  "Galatina, stazione (1).jpg" (fronte sul piazzale) e "Galatina, stazione (2).jpg" (pensilina e marciapiede).
  Altezze misurate sulla foto del fronte con la larghezza OSM: marcapiano 4,1 m, cornicione 8,1 m, attico 9,15 m.

Dalle foto: corpo a due piani con avancorpo, lesene a bugne, tre arcate vetrate coi portoni grigio-azzurri, nicchie
cieche, cinque finestre ad arco, attico a gradino, ali basse, quattro fioriere, insegna verde; pensilina con fascia verde,
colonne tonde bianche e travatura a piramidi con nodi a sfera, cartelli appesi, striscia gialla, panchine, lampioni tra i
binari, giardino con palme e fontanella. L'insegna dice solo "GALATINA" (niente marchio vero).

Plausibili (non visti nelle foto): tutto il fronte verso i binari (ripete quello sul piazzale, con porte nelle campate
laterali), le testate delle ali, il casotto, i muri di cinta e il cancello, la disposizione di palme e cespugli, il
numero delle colonne della pensilina (otto, a passo di 7 m).

I binari non sono nel modello: li disegna il gioco da OpenStreetMap. Le palme sono l'albero di libreria `palma_2`
(campo `arredi` del luogo in `world.json`), fatto da `Tools/modelli/palma_cc0.py` con la "Palm tree V2 - low poly
edition" di Nobiax, CC0, da OpenGameArt. Panchine, lampioni, cestino e piante delle fioriere: Poly Haven, CC0.

L'origine del modello è sul piazzale, 7 m davanti all'ingresso: è il punto del luogo (da lì parte il giocatore).
