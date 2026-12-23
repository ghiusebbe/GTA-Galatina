# Castello di Galatone (Palazzo marchesale Belmonte Pignatelli): fonti

In Piazza Santissimo Crocifisso. Ricetta: `Modelli/galatone_castello.py`.

Torre medievale a scarpa, un tempo col fossato e il ponte levatoio (sul lato del cortile si vedono ancora le fessure dei bolzoni). Accanto, dal Cinquecento, il palazzo degli Squarciafico, poi dei Pinelli, dei Pignatelli e dei Grillo; il portone lavorato è del 1698. Il fossato fu coperto a metà Ottocento, quando si aprì anche la porta della torre sulla piazza; il frantoio è del 1845. Dal 1981 è del Comune, restaurato fra il 1985 e il 2009.

## Posizione
- Il punto del luogo sta nel cortile, 20 m dietro il portale; `heading` 193,5. La `clearArea` segue il giro esterno e toglie le case della mappa che gli stanno dentro.
- `spianata` a 55,5 m: è la quota della piazza, uguale per il castello e per il Crocifisso che gli sta di fronte.

## Fonti (solo riferimento: nessuna foto è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| Q: torre e palazzo dalla piazza, 2012, di Lupiae | Wikimedia Commons, "Palazzo marchesale di Galatone.jpg" | CC BY-SA 3.0 |
| S: spigolo della torre su via Garibaldi | corrieresalentino.it | non dichiarata: non ripubblicare |
| L: palazzo e portale | luoghicomuni.regione.puglia.it | non dichiarata: non ripubblicare |
| M: cortile; R: torre dal cortile; altre dell'angolo con lo stemma | mondimedievali.net, a cura di Giuseppe Resta (2004) | riservata: non ripubblicare |
| piante del piano terra e del primo piano | scheda del palazzo, Comune di Galatone per Fondazione Con il Sud | non ripubblicare |
| ortofoto, altezze, tetti | Regione Puglia - SIT Puglia | dati pubblici |

Le camere in `misure.json` vengono da un calcolo più rigido di quello di `Tools/fotocamera_foto.py`: in più ci sono la pianta del rilievo, i muri a piombo e il filo unico della facciata. Non ci sono i `punti`: serve solo per il confronto (`anteprima_modello.py --foto`), non va rilanciato `fotocamera_foto.py`. Scarto medio: 2,8 pixel su Q (larga 1280), 3,2 su S (1600), 1,4 su L (737), 1,3 su M (800). La camera di R è meno sicura (circa 40 cm). Quella di M cade dentro la scarpa della torre: per confrontarla bisogna togliere la torre.

## Misurato
- Pianta di tutto il complesso, agganciata alla mappa con scarti sotto i 45 cm e controllata sulle ortofoto.
- Torre: 17,1 m (la Carta Tecnica dice 17,0), torretta della scala 20,2 m, toro della scarpa a 6,5 m, porta, finestre con le grate, feritoie, intonaco rimasto.
- Palazzo: 17,4 m (la Carta 17,4), marcapiani, tutte le finestre, i balconi e la porta della facciata. Portale: arco, colonne a bugne, cornicione, merli.
- Cortile: finestre, archi e porte delle ali sud e ovest, cornice di archetti, altezza delle ali (11,9 e 12,4 m).

## Stimato
- Fronte su via Castello, retro e cortile dietro, ala su via Garibaldi e frantoio: aperture dalle piante, altezze e forme delle cornici a occhio.
- Il lato del palazzo su via Castello oltre l'angolo, copiato dalla facciata.
- Quanto è più alto il cortile della piazza (55 cm, misura possibile fra 40 cm e 1 m) e come sale l'androne.

## Semplificato
- Fregi, mascheroni e stemmi: disegno generale, senza le armi vere.
- Il portone è aperto, nel gioco si entra nel cortile; tutte le stanze sono chiuse. La lapide del cortile è liscia, cartelli e bandiera non ci sono.
- Palma, alberi e siepi li mette il gioco (`arredi` in `world.json`). Delle due palme dell'ortofoto c'è quella davanti al muro: l'altra cadrebbe sulla strada.
