# Villa Colosso a Santa Maria di Leuca: fonti

Villa del 1881 sul lungomare Cristoforo Colombo ("Casina Adolfo Colosso"), dell'ing. Achille Rossi, lo stesso di Villa Daniele. Un blocco bianco a due piani diviso da lesene e fasce, con gli intonaci incisi a riquadri; al centro la loggia a tre archi su mensoloni a voluta che regge il balcone, persiane verdi, due corpi bassi ai lati con le terrazze sopra, davanti la terrazza con la scala larga di pietra. Ricetta: `Modelli/leuca_colosso.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 340.6 (la facciata guarda il mare). Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), terrazza e tetti dalle foto aeree (Regione Puglia - SIT Puglia), gronda dalla Carta Tecnica. Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). A Leuca vale il terreno della zona del lungomare (`terrapieni.json`): dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_colosso --controlla`.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Villa Colosso"](https://www.leucaweb.it/it/leuca-guida-turistica/ville-storiche-lungomare-levante/villa-colosso/80570/): una d'epoca di fronte, due di oggi (di fronte dal viale e di lato). Da lì vengono anche data, progettista e storia.

## Misurato
- Le macchine delle tre foto sono trovate insieme, con le stesse misure (`misure.json`): villa e foto combaciano quasi al pixel, sia nella foto d'epoca sia in quelle di oggi. La villa è fatta com'è oggi (bianca, persiane verdi, loggia chiusa dal portone a vetri); la foto d'epoca serve per leggere le cornici.
- Facciata (lesene, fasce, riquadri incisi, finestre, porte), loggia, mensoloni, balcone con la ringhiera, parapetto con i balaustrini, arco del passo carraio col graticcio sopra, finestrella ad arco murata a destra.
- Terrazza con la fascia di carparo e la porticina, scala, muretti, lampione, ombrelloni, panca.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro e cortile sulla via Fuortes**: nessuna foto. Porte e finestre sono a passo regolare, come quelle davanti.
- **Tettoia e muretti sulla terrazza di sinistra**, volte e comignoli sul tetto: si vedono solo dall'alto, le altezze sono a occhio.
- **I due gradini davanti al portone**: il pavimento della terrazza risulta più basso della soglia, ma nelle foto quel punto è coperto.
- **Tavoli e sedie** della terrazza di destra, disegno del pavimento.

## Semplificato o cambiato apposta
- Le siepi di oleandro ai lati del viale sono più rade e più basse del vero, se no dal lungomare non si vedrebbe la villa; il viale segue la strada della mappa, un paio di metri più a destra che nella foto.
- L'antenna e la parabola sul tetto non ci sono. Le porte sono chiuse e l'interno non c'è.
