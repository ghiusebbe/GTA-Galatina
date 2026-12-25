# Chiesa di Sant'Antonio a Fulgenzio (Lecce): fonti

Il santuario francescano in Via Imperatore Adriano. La scheda delle foto lo data 1901-1910 (dato letto in rete, da ricontrollare). Facciata a capanna fra due campanili quadrati, in stile gotico: portale a sesto acuto con una ghiera di foglie e la lunetta di bronzo, tre finestre col cordone di pietra, rosone a vetri blu con una croce, archetti che salgono sotto il tetto, bifore e trifore con le croci traforate. Dietro la navata, la cupola a otto spicchi e tre absidi tonde coi coppi. Ricetta: `Modelli/lecce_fulgenzio.py`; rilievi in `Modelli/lecce_fulgenzio_figure.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 175. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), tetti e absidi dalle foto aeree 2013, 2016, 2019 e 2023 (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- Nella mappa il marciapiede di Via Imperatore Adriano passava sotto la cancellata e un muro di cinta chiudeva il cancello: li corregge `Tools/correggi_vie.py lecce` (voci `marciapiede` e `varco` in `Tools/sorgenti/vie.json`), da rilanciare se si reimporta il paese.
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`), e il sagrato lo segue.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, [scheda w0001691](https://mcid.mcah.columbia.edu/work/w0001691): due foto alte della facciata e una terza vista, usata per il lato sinistro.

## Misurato
- Le macchine delle due foto sono ricostruite con gli stessi punti (`misure.json`); la scala viene dalla pianta.
- Campata centrale larga 10,2 m e alta 23,4 (24,5 con la croce); campanili larghi 4,05 e alti 26,1 sopra la soglia; portale, peducci, finestre, rosone (diametro 4,26), archetti, bifore, trifore, croci traforate, dentelli, cornici.
- Il pezzo di cornicione che manca in cima al campanile sinistro manca davvero.
- I colori sono confrontati zona per zona con le foto: la patina grigia, e la pietra dorata dove è caduta.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro, cupola e absidi**: forma dalle foto aeree, altezze proporzionate a quella che dà la mappa (18,1 m); finestre della navata e delle absidi messe a passo regolare.
- **Lati dei campanili**: bifore e trifore uguali su quattro lati (si vedono su tre); sotto, i fianchi sono lisci.
- **Lunetta di bronzo**: sembra il miracolo della mula. Il santo, la mula, le due figure inginocchiate e i fasci di spighe sono al loro posto; i particolari piccoli no.
- **Gradini a destra** e parte bassa a destra: nelle foto li coprono il pilastro e le foglie.

## Semplificato o cambiato apposta
- **Cancellata**: nella mappa la strada passa più vicina del vero; i quattro pilastri stanno circa un metro e mezzo più vicini alla chiesa.
- La stella di luminarie sulla facciata è un addobbo di Natale: non c'è.
- La porta è chiusa e l'interno non c'è.
- I visi della lunetta vengono da due passanti di Microsoft Rocketbox (MIT), rimpiccioliti e senza capelli.
