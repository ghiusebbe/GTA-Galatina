# Chiesa di San Matteo, Lecce — fonti

Costruita fra il 1667 e il 1700 su disegno di Giovanni Andrea (o Achille) Larducci, finita probabilmente da Giuseppe Zimbalo. Facciata convessa sotto e concava sopra, sul modello di San Carlo alle Quattro Fontane del Borromini. Ricetta: `Modelli/lecce_san_matteo.py`.

## Posizione
- Ortofoto della Regione Puglia, tutte le annate dal 2006 al 2023 (`Tools/controlla_aerea.py --modelli lecce_san_matteo`) e sagome di OpenStreetMap.
- Il punto in `world.json` sta 18 m dietro il filo della facciata. `heading` 77,1: la facciata guarda verso via dei Perroni. Le case vicine toccano i fianchi senza entrarci: `clearArea` non serve.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello; nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | Vista | Da dove |
|---|---|---|
| cic | da destra, dal basso | `ciceru.com/blog/places/italy/lecce/chiesa-di-san-matteo-eba1eec3` |
| corr | ordine basso e sagrato (panorama ricucito: il bordo in basso non è affidabile) | `corrieresalentino.it/2023/11/alla-scoperta-del-salento-la-chiesa-di-san-matteo/` |
| gps | ordine alto, da sinistra | `gpsmycity.com`, scheda 61409 |
| info1 | intera, da sinistra | `infopointlecce.it/portfolio-item/chiesa-di-san-matteo/` |
| sigec | intera, da destra (bianco e nero) | `sigecweb.beniculturali.it/sigec/item/print/ICCD11973810` |
| (senza misure) | primi piani di fastigio ed edicola | `nomads-travel-guide.com/places/chiesa-di-san-matteo` |

Storia: `visitlecce.eu/it/luogo/chiesa-di-san-matteo`; leggenda della colonna: `leccenews24.it/turismo/viaggi-itinerari/colonna-del-diavolo-chiesa-san-matteo-lecce.htm`.

## Altre fonti
- Parrocchia di San Matteo, `sanmatteolecce.it`: pagine `/prospetto/` (testo delle due epigrafi, volti barbuti, campanile a vela), `/interno/` (aula 33 x 15 m, dieci cappelle, 18 finestre a coppie più una trifora sull'altare) e `/storia-della-chiesa/`.
- Tour virtuale `lecce360.com/Vtour/San_Matteo/` (marzo 2016): facciata da vicino. Serve per porta, mensole, busti, angelo, mascheroni e fiori del cornicione.
- Primo piano di un busto: `infolecce.it/la-chiesa-di-san-matteo/`.
- Carta Tecnica Regionale 1:5.000 (`Tools/ctr_cache/lecce.json`, CC BY 4.0): pianta, muro fra navata e presbiterio, quote di gronde e piedi.

## Misurato
- Proporzioni della facciata (pianta curva dei due ordini, colonne, cornici, porta, edicola, serliana, nicchie, pinnacoli, fastigio, croce): cinque foto risolte insieme, ricontrollate sul panorama del tour.
- Grandezza vera: 1,20 volte quella della prima versione. Metri usati: distanza fra i pinnacoli interni dall'ombra sul tetto nell'ortofoto 2015 (8,15 m: da sola darebbe 1,21), larghezza al cornicione nelle ortofoto 2019 e 2022 (circa 19 m: 1,15-1,2), spazio fra le case nella carta (16,4 m: 1,14). Resta un'incertezza di circa il 5%.
- Navata: larga 16,4 m, con gli spigoli smussati, gronda a 22,1 m dalla strada (67,9 - 45,8). Presbiterio: gronda a 13,1 m (59,3 - 46,2). Nella foto "info1" il fianco spunta dietro la facciata come nel modello.
- Fianchi: archi rampanti a circa 12,5 e 18,5 m dalla facciata, dalle ortofoto 2016, 2019, 2022 e 2023.
- Campanile a vela: posizione, larghezza e altezza (circa 25 m) dall'ortofoto 2023, che lo mostra di lato, con due archi affiancati.
- Epigrafe in cima (1700): letta anche sulla foto. `DIVO MATTHÆO / APOSTOLO EVANGELISTÆ / MAGNO SVO TVTELARI / TEMPLVM MAIVS INVIDIA / VOTIS TAMEN IMPAR / MONIALES PP MDCC`.
- Epigrafe della prima pietra (1667), sotto la nicchia destra: testo della parrocchia, non riletto sulla pietra.

## Stimato
- Finestre dei fianchi e trifora sul retro: numero e disposizione vengono dalla pagina sull'interno, misure e quota no.
- Campanile a vela: cornici, timpano e grandezza delle campane. Profilo degli archi rampanti. La mezza cupola bianca ai piedi della navata si vede solo dall'alto.
- Sotto la nicchia sinistra il pannello è liscio: nessuna fonte dice se c'è scritto qualcosa.
- Muri della navata e del presbiterio sotto i tetti delle case: nessuna foto li mostra.
- Volti, mascheroni e fiori: tipo, posto e grandezza sono quelli veri, ma non sono copie.
- La metà destra e la sinistra sono specchiate, tranne la colonna strigliata e l'epigrafe del 1667.
- Non modellati: interno, lampione, cartelli.
