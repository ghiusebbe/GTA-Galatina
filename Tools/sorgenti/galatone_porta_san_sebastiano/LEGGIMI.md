# Porta San Sebastiano a Galatone: fonti

La porta principale del centro storico, su Largo San Sebastiano, con la statua del santo in cima. Ricetta: `Modelli/galatone_porta_san_sebastiano.py`.

## Posizione
- In OpenStreetMap è l'edificio "Porta San Sebastiano" (solo il passaggio). Il punto del luogo sta 5 m dietro la facciata, che guarda a sud-ovest: `heading` 26,2. Controllata sulle foto aeree 2016 e 2019 (Regione Puglia - SIT Puglia): il contorno sta sul palazzo.
- Le due case attaccate entravano nel muro della porta: divise con `python3 Tools/stacca_case.py galatone_porta_san_sebastiano` (la `clearArea` arriva a 7 m dietro il filo, 20 cm oltre il muro di dietro, così non restano fettine di casa). Va rilanciato se si reimporta Galatone.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`), quasi piano. Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py galatone_porta_san_sebastiano --controlla`.
- Via San Sebastiano (senso unico) passa sotto l'arco: la luce è di 3,5 m, un'auto passa anche 60 cm fuori asse.

## Foto (solo guardate e misurate, non sono nel progetto né sul modello)
- [nelsalento.com, "Galatone Porta San Sebastiano"](https://www.nelsalento.com/wp-content/uploads/2022/01/galatone_porta_san_sebastiano.jpg): dalla piazza, intera, con il marciapiede (`v1`).
- [hdsalento.com, "Porta di San Sebastiano, Galatone"](https://www.hdsalento.com/wp-content/uploads/2023/06/Porta-di-San-Sebastiano-galatone.jpg): più da vicino, per cornici, stemmi e statua (`v2`).
- La data 1748 viene da [Wikipedia, "Galatone"](https://en.wikipedia.org/wiki/Galatone).

## Misurato
- Le due macchine sono ricostruite insieme (`misure.json`): scarto medio 1,5 pixel. La scala viene dalla distanza fra le colonne esterne sulla foto aerea (circa 15,3 m; 15,1 nel modello).
- Colonne, piedistalli, cimasa, fascia dei capitelli, cornicione (al centro sale di 61 cm ad arco), parapetto a 7,8 m, pinnacoli a 9,2 m, arco largo 3,5 m e alto 5,7 m, statua alta 2,45 m col braccio, stemmi, mensola in chiave, battenti di legno, marciapiede.
- Il passaggio si allarga verso il centro storico: dalla pianta della carta e da quello che si vede nelle due foto.

## Stimato, da correggere se arrivano altre foto
- **Fronte verso via Milano, terrazza e fianchi**: nessuna foto; muro liscio con l'arco e una cornice.
- **Volta del passaggio**: altezza e svasatura ricavate da quello che si vede dalla piazza.
- **Statua**: posa e misure dalla foto, profondità, schiena e volto a senso. È una figura generica di San Sebastiano; il viso viene da un passante di Microsoft Rocketbox (MIT).
- **Stemmi**: consumati, si leggono poco. Le forme sono giuste, le figure dentro sono di fantasia e non vanno prese per araldica.

## Semplificato o cambiato apposta
- Cartelli stradali, sedie, bici, griglia di scolo e piante delle foto non ci sono.
- La parte alta del cornicione sopra la terza colonna è rotta come nelle foto.
