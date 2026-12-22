# Piazza Garibaldi a Tuglie: Chiesa Madre di Maria SS. Annunziata e Monumento ai Caduti — fonti

Un lato intero della piazza: facciata a due ordini con le volute, torre dell'orologio (1884), sagrato rialzato con la balaustra, canonica,
campanile (1831). A parte, il Monumento ai Caduti. Ricette: `Modelli/tuglie_chiesa_madre.py`, `Modelli/tuglie_monumento_caduti.py`.

## Posizione
- Pianta della Carta Tecnica Regionale e ortofoto della Regione Puglia del 2019 e del 2023 (`Tools/controlla_aerea.py --modelli tuglie_chiesa_madre`):
  il contorno del modello combacia, sagrato compreso.
- `heading` 27: la facciata guarda quasi a sud, verso la piazza.
- Il monumento sta sull'aiuola disegnata da OpenStreetMap: rispetto all'ortofoto può essere spostato di circa 1 m verso est.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Vista | Da dove | Autore e licenza |
|---|---|---|---|
| annunziata | da sinistra, con torre e facciata | Wikimedia Commons, `File:Chiesa Annunziata di Tuglie.jpg` | Lupiae, 20/05/2011, CC BY-SA 3.0 |
| piazza | da più lontano, con canonica e monumento | Wikimedia Commons, `File:Piazza di Tuglie.jpg` | Lupiae, 18/05/2011, CC BY-SA 3.0 |
| (solo guardata) | facciata di sera | Wikimedia Commons, `File:Tuglie - Chiesa di Maria Santissima Annunziata - 2024-09-30 00-46-56 001.jpeg` | Massi Picciotti, 30/09/2024, CC BY-SA 4.0 |
| (solo guardata) | canonica e campanile | Wikimedia Commons, `File:Tuglie01.jpg` | Claud, 10/05/2005, CC BY 2.0 |

Date e notizie: `it.wikipedia.org/wiki/Chiesa_di_Maria_Santissima_Annunziata_(Tuglie)` e `nelsalento.com/guide/tuglie.html`.

## Misurato
- Due foto risolte insieme con 39 punti e tre cerchi veri (i due occhi e il quadrante). Sono due sole, dello stesso autore e quasi dallo stesso
  lato: per questo la quota di chi fotografa è fissata (`"occhio"`: a piedi nella piazza, 1,6 m sotto il sagrato più l'altezza degli occhi).
- Controprova: le quote di gronda della Carta Tecnica, che non erano servite per la facciata. Con il sagrato a 79,8 m sul mare, torre, navata,
  campanile e canonica tornano entro 0,7 m.
- Altezze di navate laterali, cappella a destra e stanze sul retro: prese dalla Carta Tecnica (dalla piazza non si vedono).
- Terreno: la piazza è a 78,4 m (`spianata` in `world.json`) e tutto il paese passa per le quote misurate della Carta Tecnica
  (`MISURATI` in `Tools/genera_rilievo.py`): dietro la chiesa si sale di circa 10 m in 60.

## Stimato
- Retro e fianco destro della chiesa: finestre, cornici, cupolino del coro (forma dall'ortofoto, altezza a occhio).
- Porte a terra della canonica: nelle foto le nascondono gli alberi.
- Fianchi e retro del monumento, e le parti piccole della statua. Le iscrizioni non si leggono: ci sono solo righe, nessun nome.
- Alberelli nelle vasche: lecci della libreria al posto degli aranci.
- Lancette ferme: nel gioco l'orologio non cammina.
