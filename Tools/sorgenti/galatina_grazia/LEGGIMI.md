# Chiesa di Santa Maria della Grazia (Galatina): fonti

Chiesa barocca su Corso Re d'Italia, davanti a Piazza Dante Alighieri. Su OpenStreetMap si chiama «Chiesa della Madonna Immacolata»; il nome Santa Maria della Grazia è quello della [scheda della Columbia University](https://mcid.mcah.columbia.edu/work/w0001735) (da ricontrollare: è l'unica fonte letta; nessuna data sicura trovata). Facciata a due ordini di pietra leccese: due mezze colonne, il portale con la Madonna col Bambino nell'ovale, i due angeli coi cartigli e lo stemma, il finestrone colorato, i raccordi a voluta e il frontone spezzato con la croce. Ricetta: `Modelli/galatina_grazia.py`; rilievi e figure in `Modelli/galatina_grazia_figure.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 338,1. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), controllata sulle foto aeree 2016, 2019 e 2023 e sulla Carta Tecnica (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- La sagoma vecchia e quella del campaniletto spariscono da sole (`clearArea`); il convento dietro a destra resta quello del gioco.
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`), e il marciapiede lo segue. La soglia sta 70 cm sopra la strada.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda w1735: cinque foto dalla piazza, quattro usate per le misure (`misure.json`).

## Misurato
- Le macchine delle quattro foto sono ricostruite insieme; la scala viene dalla pianta e torna col campaniletto della Carta Tecnica (24,5 m contro 24,2).
- Facciata intera (larga 22,1 m, alta 24 fino alle punte del frontone, 25,8 con la banderuola), portale (vano 2,60 x 5,18), riquadri, finestrone, capitelli, cornici; sagrato, gradini, rampa, lampioncini, pali della luce e i quattro pilastri del cancello.
- I colori sono confrontati zona per zona con tre foto.

## Stimato, da correggere se arrivano altre foto
- **Fianco sinistro**: copiato dal destro (dalle foto aeree anche lì le cappelle sono senza volta).
- **Retro, coro, tetti e finestre della navata**: forma dalla pianta e dalle foto aeree, altezze in parte stimate.
- **Fianco destro**: dalla piazza si vede di scorcio; archi murati e tubi della grondaia sono misurati, il resto è semplice.
- **Cortile dietro il cancello**: prato, vialetto e sedile dove si vedono; il lampione nero e gli alberelli spogli mancano.

## Semplificato o cambiato apposta
- **Cartigli degli angeli**: le scritte si leggono solo a pezzi. Nel modello ci sono trattini, non parole inventate.
- **Stemmi**: i quarti sono semplificati.
- **Angeli del portale**: nel vero hanno il petto nudo, qui portano una tunica corta.
- Le luminarie di Natale, i manifesti e i cartelli stradali delle foto non ci sono, né la scultura moderna nell'aiuola in mezzo alla strada (sta fuori dal luogo). La porta è chiusa.
- Il viso della Madonna viene da un passante di Microsoft Rocketbox (MIT), rimpicciolito e senza capelli.
