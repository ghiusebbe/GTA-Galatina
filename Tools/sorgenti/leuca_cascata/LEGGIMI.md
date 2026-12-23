# Leuca: cascata monumentale e scalinate, fonti

Cascata terminale dell'Acquedotto Pugliese, le due scalinate, il muro della fontana, la piazza della colonna romana e il giardino roccioso sulla
strada: `Tools/modelli/leuca_cascata.py` (senza Blender). Nessuna foto vera nel modello né nel progetto: le foto sono servite solo per guardare e misurare.

| Fonte | Che cosa ha dato |
|---|---|
| Carta Tecnica Regionale 1:5.000 (© Regione Puglia, CC BY 4.0) | pianta di scale, pianerottoli, piazza e giardino; tutte le quote |
| Ortofoto 2016, 2019 e 2023 (© Regione Puglia – SIT Puglia, CC BY 4.0) | asse, larghezze, bordo del canale, forma delle ali |
| Wikimedia Commons: "Leuca Acquedotto Pugliese spillway Cascata Monumentale-3213" e "3214", "Scalinata monumentale - Leuca" | letto di pietre, file di massi, muri a gradoni, panchine e giri a metà scala, piante |
| Wikimedia Commons: "Cascata leuca" (foto d'epoca) | cascata aperta, getti nel giardino basso, gradinate laterali, archi in cima |
| leucaweb.it (tutti i diritti riservati: solo guardata) | i due veli ai lati della lastra con la carta della Puglia, l'acqua illuminata a colori |
| Wikivoyage, italia.it, scheda ICCD16287454 (letta solo nel riassunto di una ricerca: da ricontrollare) | 1939, progetto dell'ing. Cesare Vittorio Brunetti; 296 gradini, o circa 300 per rampa |

## Misurato

- Quote sul mare: strada 10 m, piazza 15, terrazza sulla fontana 19,9, pianerottoli di mezzo 31,5 e 33,7, cima delle scale 50,8, belvedere 58,75. Margine 0,3-0,5 m.
- In pianta: 105 m dal muro della fontana al belvedere, scale larghe 3,35 m a 21,3 m l'una dall'altra, piazza tonda di 22 m. Margine 0,5 m.
- Asse girato di 17,45° rispetto all'est: scale, letto e fontana sono tutti dritti su quello.

## Stimato

- Il numero dei gradini: 261 per scala più i 30 delle gradinate laterali, alti 16-17 cm (le fonti dicono da 284 a circa 300, e non da dove contano).
- La lastra con la carta della Puglia: disegno semplice; dell'iscrizione solo righe che non si leggono.
- L'arco scuro in fondo a ogni scala, in cima: si vede solo nella foto d'epoca. Qui è una nicchia, non si entra.
- Il punto preciso di ogni pietra e pianta. Quali piante: lentischi, oleandri, palme nane ed erba, come sembrano dalle foto.
- I muri visti da dietro, dal bosco.
- Alcune quote del terreno attorno sono ritoccate di 1-4 m (`NODI` nello script), perché la griglia del gioco ha un punto ogni 25 m e il bosco finirebbe
  sopra i muri.

## L'acqua

- Dal vero si apre poche sere l'anno, di solito d'estate, con le luci colorate. **Nel gioco si apre ogni sera dalle 20:30 alle 23:30**: scelta nostra, per
  farla vedere. Si cambia in `world.json`, luogo `leuca_cascata`, `cascata.dalle` e `cascata.alle`.
- Colori: rosso e verde come in una foto; blu, giallo e viola aggiunti.
- Il rumore è quello della fontana, rallentato.

## Se si rifà

`python3 Tools/modelli/leuca_cascata.py` (`--forma` salta le texture) scrive il modello, l'acqua, i livelli in `Tools/sorgenti/terrapieni.json` e la riga
in `world.json`. Poi `python3 Tools/terrapieni.py leuca` e `python3 Tools/genera_rilievo.py`. Gli arbusti li fa `Tools/modelli/arbusti.py`.
