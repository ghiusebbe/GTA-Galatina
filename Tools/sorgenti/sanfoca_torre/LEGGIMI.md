# Torre di San Foca: fonti

Torre costiera sul porto di San Foca, marina di Melendugno. Ricetta: `Modelli/sanfoca_torre.py`.

Costruita nel 1568 (1567 secondo altri) dal mastro Antonio Saponaro di Lecce, detta anche Torre di Capo Sapone: pianta quadrata, corpo a tronco di piramide senza cordone, due stanze una sull'altra. Restaurata e intonacata a fine Novecento; ospita l'ufficio della Guardia Costiera. Notizie da Wikipedia (San Foca), Wikivoyage (Torri costiere del Salento) e dalla categoria di Wikimedia Commons.

## Posizione
- Il punto del luogo è il centro della torre; `heading` 58: la "facciata" è il lato sud-ovest, quello della porta, verso la strada. Nel modello x va verso sud-est e d verso sud-ovest.
- Pianta, piazzola e muretti dalle ortofoto della Regione (2006-2023; la più leggibile è del 2019).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
Tutte da Wikimedia Commons e tutte in `misure.json`.

| Foto | Autore | Licenza |
|---|---|---|
| commons_garrisi_2008_porto (08A - Torre di San Foca (Melendugno).jpg) | Fabrizio Garrisi | CC BY-SA 4.0 |
| commons_garrisi_2008_porta (08B - Torre di San Foca (Melendugno).jpg) | Fabrizio Garrisi | CC BY-SA 4.0 |
| commons_ashoppio_2022 (Melendugno - Torre San Foca.jpg) | Ashoppio | CC BY-SA 4.0 |
| commons_florixc_2011 (Torre San Foca notturna.jpg) | Florixc | pubblico dominio |
| ortofoto, Carta Tecnica | Regione Puglia - SIT Puglia | dati pubblici |

Le quattro fotocamere sono risolte insieme alla forma della torre. Scarto medio 1,5 pixel su 1920 nelle due foto di giorno, 4-7 nelle due di notte (mosse).

## Misurato (margine 15 cm)
- Torre: 9,9 x 9,8 m a terra, 8,0 x 7,8 m in cima, alta 10,4 m (torna con la Carta Tecnica: piede a 4,3 m, gronda a 14,7 m sul mare). Scarpa dritta dal basso in alto.
- Tre nicchie ad arco per faccia, col fondo inclinato che finisce a punta; quelle di mezzo hanno la finestra, ognuna diversa. Faretto sul davanzale verso il porto.
- Porta con doppio squarcio, soglia e targa; comignolo e antenna sul terrazzo.
- Macchie dell'intonaco messe dove si vedono nelle foto, su tutte e quattro le facce (`sporco`).

## Stimato, da correggere se arrivano foto
- Il piano del terrazzo (si vede solo dall'alto, nelle foto aeree) e le tre cassette dietro l'orlo.
- Quanto sono profonde le finestre, il disegno degli infissi e del battente.
- Altezza dei muretti verso il porto; il cartello marrone è alla distanza giusta entro un metro.

## Diverso dal vero
- **Terreno**: nella realtà la torre sta a 4,3 m sul mare; nel gioco la riva del porto è a quota zero e il punto della torre è a circa un metro. La soglia sta 85 cm sopra il terreno (`ALZA`), la piazzola scende con uno scivolo verso la strada e coi muretti verso il porto.
- Il corpo basso con la porta rossa allo spigolo est (foto del 2008) non c'è: nella foto del 2022 e nell'aerea del 2019 lì passa il muretto, e nel gioco resterebbe mezzo interrato.
- Porta chiusa: dentro non si entra. Sulla targa non c'è scritta.
- Le tamerici sono gli alberi della mappa; siepi, agavi e macchia sono piante della libreria del gioco (`arredi` in `world.json`), a occhio dalle foto.
