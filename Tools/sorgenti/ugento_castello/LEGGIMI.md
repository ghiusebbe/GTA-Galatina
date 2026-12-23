# Castello di Ugento: fonti

Castello di Ugento, in Via Castello. Ricetta: `Modelli/ugento_castello.py`.

Le fondamenta più antiche sono di una torre normanna; dal Duecento è castello regio e la torre tonda è di quel tempo (angioina). Rovinato dai Turchi nel 1537 e rifatto nel Cinquecento, nel 1643 lo compra Pietro Giacomo d'Amore, che ne fa un palazzo barocco: le due logge sul bastione, la balconata del cortile e i soffitti dipinti del 1694. Restaurato dal 2013, oggi è albergo e museo. Notizie da castellodiugento.com e it.wikipedia.org.

## Posizione e terreno
- Pianta dal Database Topografico, controllata sulle ortofoto dal 2006 al 2023. Il punto del luogo sta nel corpo centrale; `heading` 270 (guarda a levante). La `clearArea` segue i muri e toglie i quattro blocchi della mappa.
- Livello suo in `Tools/sorgenti/terrapieni.json` ("castello, sotto il pavimento e il cortile", 103,7 m), nascosto dentro i muri: il gioco spiana solo quello e Via Castello resta com'è. È 30 cm più alto del vero (103,4) perché nel gioco la via davanti al portone sta un po' più su: così lo scalino è di 11 cm. I muri scendono 6 m sotto il cortile, fino alla strada di levante.
- Il cortile si può girare: si entra dal portone, che nel gioco ha i cancelli aperti.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Da dove | Licenza |
|---|---|---|
| levante, levante_2, via_castello, 2022, di Wikiubik | Wikimedia Commons, "Ugento - castello - 202212210947.jpg", "… 202212290853.jpg", "… 202212210947 3.jpg" | CC BY-SA 4.0 |
| portone (senza camera), 2022, di Wikiubik | Wikimedia Commons, "Ugento - castello - 202212210947 2.jpg" | CC BY-SA 4.0 |
| portale del cortile (senza camera), 2023, di Imago Coop | Wikimedia Commons, "Castello di Ugento 01.jpg" e altre della stessa serie | CC BY-SA 4.0 (letta sulla 01) |
| bastione_antico, giardino_antico, giardino, pergola, cortile | castellodiugento.com | non libere: non ripubblicare |
| pianta, tetti, quote | ortofoto, Database Topografico e Carta Tecnica, Regione Puglia - SIT Puglia | dati pubblici |

Le camere sono calcolate insieme ai punti dell'edificio; scarto medio da 4 a 6 pixel (su 1900) a levante, da 7 a 12 sul lato del giardino. Il formato di `misure.json` non è quello di `Tools/fotocamera_foto.py`.

## Misurato
- Torre di levante (cima 123,5 m), logge, balaustre, finestre, scarpa (37 cm in fuori per ogni metro in giù), bastione basso.
- Via Castello: portone e ventaglio di ferro, casa gialla col balcone, avancorpo di pietra con lo spigolo tondo.
- Cortile: ala di ponente (sette arcate, tre finestre, balconata), muro dell'ala dei coppi con finestre, pluviale e comignolo, aiuole.
- Torre angioina, torre quadrata coi pinnacoli, corpi verso il giardino, portico, testata con la finestra a tettuccio.

## Stimato, da correggere se arrivano foto
- Ala di tramontana sul fossato: posizione e forma delle finestre, corpo intonacato sulla terrazza.
- Finestre del muro lungo del cortile (il passo viene da una foto molto di scorcio) e quelle di Via Castello a ponente del portone.
- Lato di ponente e corpi bassi all'angolo di sud-ovest: dalle foto si vedono terrazze e una scala esterna, qui c'è un muro semplice.
- Tetti: posizioni dalle ortofoto, altezza dei colmi a occhio.
- Piano del portico (105,7 m).

## Semplificato
- Il fossato non è scavato: l'arco rampante che lo scavalca c'è, il giardino con la pergola no.
- Dentro non si entra: le porte sono chiuse. Nel cortile mancano ombrelloni e tavoli.
- Lo stemma sul portale è solo una sagoma.
