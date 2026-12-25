# Chiesa del Carmine (Galatina): fonti

Chiesa barocca con la facciata a due ordini e l'attico a volute, datata 1724 sullo stemma in cima. Sta su un sagrato rialzato fra Via Principe di Piemonte e Corso Federico Mezio. Ricetta: `Modelli/galatina_carmine.py`; le figure sono in `Modelli/galatina_carmine_figure.py`, con gli attrezzi di `Modelli/strati.py`.

## Posizione
- Il punto del luogo sta sull'asse della facciata, 5 m dietro; `heading` 142. Pianta controllata sulla foto aerea.
- Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL) e Carta Tecnica; tetti, sagrato, muro di cinta e palme sulle ortofoto. Carta e ortofoto: Regione Puglia - SIT Puglia.
- Attorno al sagrato la via scende di circa due metri verso il retro: il luogo ha `terrenoVero` e il muro di cinta segue il pendio. Il sagrato sta 60 cm sopra la quota del punto (`GIU`).

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001704`, ottobre 2020: cinque foto (portale, facciata, facciata da vicino, tre quarti da sinistra, piazza). I numeri delle macchine in `misure.json` sono per i file elencati lì accanto a `lato`.

## Misurato
- Le cinque macchine sono risolte insieme; la sagoma del modello combacia con tutte le foto.
- Facciata: larga 15 m, prima cornice a 10,9 m, seconda a 19, cornice dell'attico a 24,1, quasi 28 con la croce. Portale, nicchie, edicole, finestrone, stemma, guglie.
- Fianco sinistro: muro delle cappelle, navata, transetto, coro, finestre, pluviali, porticina murata.
- Statue: contorni, pieghe e gesti ricalcati a mano sulle foto raddrizzate.
- Croce di ferro della Sacra Missione del 1935 con la sua lapide, vasi con le cycas, lampioncini, palo verde coi fari, palme.

## Stimato, da correggere se arrivano altre foto
- **Il retro e il lato del convento**: nelle foto non si vedono. Pianta vera, muri lisci, tetti dalle ortofoto.
- **Il cancello d'ingresso a destra** e i suoi due pilastrini: larghezza dalle ortofoto, posizione con un margine di mezzo metro.
- **Quanto sporgono le statue**: le foto sono tutte dal basso e davanti.
- **Chi sono i due frati e le due monache**: nessuna fonte trovata lo dice; nella ricetta si chiamano solo «frate» e «monaca».

## Semplificato o lasciato fuori
- Foglie, girali e capitelli hanno posizione e misura vere, ma disegno più semplice.
- I visi di statue e testine sono visi generici (Microsoft Rocketbox, licenza MIT).
- Nel giardino di fianco ci sono altre due statue moderne, fra cui una di bronzo di un papa: non sono state fatte (nel gioco niente persone vere).
- La porta è chiusa e l'interno non c'è. Il giardino di fianco è chiuso dal suo cancelletto, come nella realtà.
- Le palme sono pezzi della libreria del gioco (`palma_3` e `palma_4`, `Tools/modelli/palme_ventaglio.py`), messi col campo `arredi`.
