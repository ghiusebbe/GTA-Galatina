# Molo di Adriano (San Cataldo): fonti

Il braccio di ponente del porto romano di Lecce (*Lupiae*), sulla spiaggia a sud del faro: una lunga lingua di conglomerato fra i blocchi squadrati, che parte dal giardino di Piazzale Adriano e finisce in mare. Ricetta: `Modelli/sancataldo_molo.py`.

## Storia
- Pausania (VI, 19, 9) dice che il porto lo fece costruire l'imperatore Adriano: II secolo dopo Cristo. Un approdo c'era già prima: qui sbarcò Ottaviano arrivando da Apollonia.
- All'inizio del Novecento le rovine erano lunghe circa 150 metri. Fra il 1901 e il 1908 si costruì sopra un molo nuovo, poi crollato: Cosimo De Giorgi fece salvare il pezzo che si vede oggi.
- I filari di blocchi in origine erano cinque: oggi se ne vedono quattro. Il ciuffo di conglomerato in punta, più alto dei blocchi, è quello che resta all'altezza del quinto.
- I blocchi sporgenti con un foro tondo (33 cm) non erano bitte: secondo lo studio reggevano le gru per scaricare le navi.
- La fonte principale è I. Ferrari, A. Quarta, *The Roman pier of San Cataldo: from archaeological data to 3D reconstruction*, Virtual Archaeology Review 10(20), 2019, pp. 28-39, https://doi.org/10.4995/var.2019.7957 (CC BY-NC-ND: guardato e misurato, niente è copiato nel progetto).
- Altre pagine lette: https://fondoambiente.it/luoghi/molo-romano-di-san-cataldo , https://iris.cnr.it/handle/20.500.14243/411072 , https://iuncturae.eu/wp-content/uploads/2021/04/Portus-Lupiarum-su-Quotid.pdf , https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Adriatic/Salento-Auriemma2001.pdf

## Posizione
- Il punto del luogo sta sull'asse del molo, a metà. `heading` 48,7: si guarda la cortina di ponente (verso la spiaggia di sud-ovest); il mare è a destra.
- `clearArea` è la pianta con circa 1,2 m di margine: toglie anche due muretti di OpenStreetMap che erano un doppione del molo.
- `terrenoVero`: il gioco non spiana niente. Il modello segue il terreno del gioco, letto con `python3 Tools/terreno_modello.py sancataldo_molo`; dopo aver rifatto il rilievo si controlla con `--controlla`.
- La riva attorno alla punta era scoglio: ora è spiaggia, come nelle foto aeree. Sta in `Tools/sorgenti/porti.json` (zona di `sancataldo`), messa con `python3 Tools/porti.py sancataldo --solo-riva`. Se cambia, cambia la forma della sabbia e va rifatto anche il modello.

## Misurato
- Pianta, prospetti e sezioni dalle figure in scala dello studio, posate sulle ortofoto 2016 e 2023 (Regione Puglia - SIT Puglia): contorno e punta combaciano. Numeri in `misure.json`.
- I giunti dei blocchi della cortina di ponente sono quelli veri, filare per filare, coi blocchi mancanti al loro posto. Filari da 54 cm.
- Veri anche i solchi lunghi nel conglomerato, le due catene di blocchi in fondo, la soletta di cemento, i blocchi forati, il resto della bitta di marmo, i massi caduti davanti alla punta e la cortina di levante sott'acqua.

## Stimato, da correggere se arrivano foto
- **Colori**: da una foto della punta e dalle figure dello studio. Le pietre del conglomerato sono messe a caso, più grosse in punta e bagnate in basso.
- **Lato di levante** (verso il faro): forma dalla pianta e dalle sezioni, superficie a occhio.
- **Attacco al giardino**: la salita di conglomerato in fondo è quella delle sezioni, ma il bordo del giardino non si vede bene in nessuna foto.
- **Blocchi sommersi**: posizione vera, profondità a occhio.

## Lasciato fuori
- Il molo del Novecento in rovina, una decina di metri più a sud-est, e i pali medievali di legno sott'acqua.
