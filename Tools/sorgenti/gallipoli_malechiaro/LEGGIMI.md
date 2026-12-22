# Gallipoli: il ristorante sull'acqua, fonti

`python3 Tools/modelli/gallipoli_malechiaro.py` (senza Blender) scrive il modello `Props/gallipoli_malechiaro.json` e i disegni
`Textures/props/malechiaro_*.png`. In gioco si chiama «Malechiaro», nome inventato; quello vero da cui è preso è il ristorante Marechiaro.
Nessuna foto vera nel modello né nel progetto.

- **Pianta**: foto aeree 2019 e 2023 della Regione Puglia (SIT Puglia); sagoma del fabbricato da OpenStreetMap (© contributori OSM, ODbL).
- **Quote**: Carta Tecnica Regionale 1:5.000 (Regione Puglia, SIT Puglia): piede 0,9 m, gronda 4,5 m sul mare. In gioco 0,6 m di meno.
- **Alzati**, solo per forme, misure e colori: "Restaurant Marechiaro in Gallipoli" di Pepemanuele, 24/7/2011, Wikimedia Commons (CC BY-SA 4.0).

## Dalle foto

Pontile di legno su pali, loggia coi pilastri di pietra chiara, fascia gialla con la pancia curva e l'insegna in due azzurri, ala tonda più
alta con le finestre che girano l'angolo, casotto giallo col comignolo, pergolato bianco coi teli a festone, pali rossi a tre braccia con
due sfere di vetro, fioriere bianche, tovaglie bianche, barche ormeggiate a ventaglio. Dalle foto aeree: la grande veranda a nord, la
passerella dalla banchina, la terrazza a est, il pontiletto coi lettini, il molo a elle, i massi.

## Stimato o semplificato

- L'interno: pavimento, banco del bar, vetrina del pesce, tavoli e lampade sono immaginati; la cucina è chiusa.
- La scala per il tetto (dalle foto aeree se ne vede solo l'ingombro), il corpo bianco dei servizi, il retro.
- Il pontile a sud-ovest segue la foto del 2011, circa un metro più largo di quello che si vede nel 2019.
- I pali rossi in gioco non hanno i teli tesi, come nella foto del 2011.
- La roccia sotto il pavimento non c'è: spunta solo lo scoglio a nord-ovest (`stacca` in `Tools/sorgenti/porti.json`).

Il punto del luogo in `world.json` sta sulla banchina, all'imbocco della passerella: in mare il gioco lo sposterebbe a terra col modello.
