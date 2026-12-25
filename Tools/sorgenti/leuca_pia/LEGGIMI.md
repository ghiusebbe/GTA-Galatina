# Villa Pia (Villino Ruggieri) a Santa Maria di Leuca: fonti

Villa a castelletto del 1891 in via Quinto Ennio, dell'ing. Giuseppe Ruggieri. Due piani, una torre a T che sale in mezzo, merli a coda di rondine sulla torre e a gradini sulle ali, finestre a quadrifoglio. Ricetta: `Modelli/leuca_pia.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 263,9. Pianta dalla carta della Regione (sagoma 406 di `leuca.json`) e dalle ortofoto 2016, 2019 e 2023 (Regione Puglia - SIT Puglia). Margine circa mezzo metro.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `terrapieni.py` o `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py leuca_pia --controlla`.
- I pini del giardino presi dalla foto aerea stanno in `towns/leuca.json`; gli `arredi` del luogo riempiono solo i vuoti.

## Foto (solo guardate e misurate: diritti del sito, non sono nel progetto né sul modello)
[leucaweb.it, scheda "Villino Ruggieri - Villa Pia"](https://www.leucaweb.it/it/leuca-guida-turistica/vie-interne-ville-storiche/villino-ruggieri/80587/): la facciata dalla strada, la torre da vicino, una del 1891 col retro e il fianco sud. Da lì vengono anche data, progettista e materiali (aperture e spigoli di carparo, muri di pietra leccese, cancellata di ferro), e la notizia che i prospetti non sono mai stati cambiati: per questo la foto del 1891 vale anche per oggi.

## Misurato
- Le macchine delle tre foto sono trovate insieme, con le stesse misure (`misure.json`): lo scarto medio è 1-1,4 pixel (3-6 cm). La scala viene dalla pianta della carta: 17,9 m di facciata, 10,8 di profondità. La torre arriva a 14,7 m da terra; la Carta Tecnica dà 13,5 m alla gronda, cioè la cornice sotto i merli.
- Facciata della torre: tre porte ad arco, balcone con le lancette e le patere su mensoloni doppi, tre finestre, archetti ciechi, fascia a traforo, tre quadrifogli, beccatelli, conchiglie negli angoli, merli.
- Ali, retro e fianco sud: finestre, denti di carparo, righe dello zoccolo, marcapiano, beccatelli e merli a gradini con feritoie e fori tondi.
- Cancello: pilastri a otto lati con la corona merlata e gli scudi "VILLA" e "PIA", ante, muretto e ringhiera a lance, paracarri.

## Stimato, da correggere se arrivano altre foto
- **Fianco nord** (via Virgilio): nessuna foto, è uguale al fianco sud.
- **Ali sulla facciata**: i cipressi le coprono quasi del tutto; si vede una finestra alta a destra, le altre tre sono messe uguali.
- **Balcone**: quanto sporge (90 cm) viene solo dalla foto di fronte.
- **Retro**: è quello del 1891. In quella foto un mucchio di terra copre il piede del muro: soglia e gradini della porta dietro sono a occhio.
- **Cinta sui lati e dietro**: solo la linea, dalle foto aeree; muretto e ringhiera sono più semplici di quelli davanti.

## Semplificato o cambiato apposta
- Il cancello sta circa 70 cm più in basso che nella foto, perché nel gioco il terreno scende un po' verso la via: davanti alla gradinata la ghiaia segue il terreno.
- Un'anta è aperta, così si entra in giardino. Le porte della villa sono chiuse e l'interno non c'è.
- I cipressi davanti sono al loro posto ma un po' più stretti, per lasciar vedere la facciata.
