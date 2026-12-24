# Basilica di Santa Maria ad Nives (Copertino): fonti

Chiesa madre di Copertino, detta anche della Madonna della Neve: fianco lungo sul sagrato con la porta dei leoni, navata alta coi contrafforti, campanile del Tarantino, facciata a capanna su Via Margherita di Savoia. Ricetta: `Modelli/copertino_basilica.py`.

## Storia
- Fondata nel 1088 sul posto della chiesa greca di San Nicola, ingrandita nel 1235 sotto Manfredi. Basilica minore dal 14 luglio 2011: https://www.fondazioneterradotranto.it/2012/09/02/copertino-la-chiesa-matrice-di-santa-maria-ad-nives-elevata-a-basilica-pontificia-minore/ , https://gcatholic.org/churches/italia/126455
- Abside a cinque lati (1576) e campanile (1588-1603) di Giovan Maria Tarantino; all'abside lavorò anche Francesco Maria Dello Verde: https://dialnet.unirioja.es/descarga/articulo/8620672.pdf , https://dialnet.unirioja.es/descarga/articulo/8090808.pdf
- Restauro dal 1707 col vescovo Antonio Sanfelice.
- Schede del Catalogo generale dei beni culturali (ICCD), con date e misure: portale maggiore, 1700-1710, 6,50 x 3,85 m (ICCD4844218, https://sigecweb.beniculturali.it/sigec/item/print/ICCD4844218); porta dei leoni, prima metà del Seicento, 8,50 x 5,75 (ICCD4844220); leoni, prima metà del Cinquecento, alti 1,55 (ICCD4844222); Madonna in cima alla porta (ICCD4844224); porta di Sant'Anna, seconda metà del Cinquecento, 5,50 x 2,70 (ICCD4844225).
- Altre pagine lette: https://www.nelsalento.com/guide/copertino.html , https://www.hdsalento.com/en/copertino/ , https://www.italia.it/it/puglia/copertino , https://www.borghiautenticiditalia.it/borgo/copertino , https://ijcs.ro/public/IJCS-17-61_Leucci.pdf , https://iris.cnr.it/handle/20.500.14243/269833
- Iscrizioni lette dalle foto: D.MARIAE AD NIVES DICATVM sull'architrave dei leoni, STIPENDIAROM PECCATI C.6 sotto l'occhio (dalla lettera ai Romani, capitolo 6), NEC MISSA MINVIT ITER NEC ELEMOSINA OPES a Sant'Anna.

## Posizione
- Il punto del luogo sta 3 m dietro il filo della navatella, sull'asse della porta dei leoni. `heading` 174,3: quel fianco guarda a nord, verso il sagrato. La facciata principale guarda a ovest.
- `clearArea` e `ingombro` seguono la pianta intera. La pianta combacia con quella di OpenStreetMap; nessuna strada passa addosso.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)

| Nome | Che cosa | Da dove |
|---|---|---|
| s20 | porta dei leoni di fronte, bianco e nero | scheda ICCD4844220 |
| s22 | porta e leoni di sbieco, bianco e nero | scheda ICCD4844222 |
| n2 | fianco e campanile a colori, da lontano | nelsalento.com |
| n3 | corpo basso e campanile a colori, da sotto | nelsalento.com |
| dr | tutta la chiesa dall'alto, da un drone | borghiautenticiditalia.it |
| altre schede | portale maggiore, leone, Madonna, Sant'Anna | ICCD4844218, 4844222, 4844224, 4844225 |
| f_ | portale maggiore a colori, piccola | fondazioneterradotranto.it (pagina qui sopra) |

Licenze non verificate: guardate e basta, da non ripubblicare. Ortofoto 2016, 2019 e 2023 e Carta Tecnica: Regione Puglia - SIT Puglia.

## Misurato
- Fotocamere delle cinque foto ricostruite insieme e quote dei punti in `misure.json`; il modello sovrapposto alle cinque foto combacia (scarti fra 1 e 3 pixel).
- Fianco largo 23,2 m, facciata 21,5, campanile 32,3 fino al cornicione (quote della Carta Tecnica). Portali e leoni sulle misure delle schede.
- In una foto la navata alta risulta circa 30 cm più bassa del modello e in altre due un po' più alta: tenuta la via di mezzo.

## Stimato, da correggere se arrivano foto
- **Fianco sud della navata**: nessuna foto da terra, copiato da quello nord. Muro della navatella sud senza finestre.
- **Abside**: pianta e altezza vere, ma finestre e lesene a occhio. Anche il passaggio fra abside e campanile.
- **Campanile**: i lati est e sud ripetono quelli che si vedono.
- **Porta di bronzo**: composizione presa dalla foto, figure semplificate. L'autore e l'anno non li ho trovati.
- **Lapide ovale del portale maggiore**: le lettere sono segni finti, nella foto non si leggono.
- **Tetti e terrazze dietro**: dalle ortofoto e dalla foto del drone, senza particolari.
