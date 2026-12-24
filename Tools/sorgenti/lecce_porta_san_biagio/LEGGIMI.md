# Porta San Biagio a Lecce: fonti

La porta fra Piazza d'Italia e il centro storico. Ricetta: `Modelli/lecce_porta_san_biagio.py`.

Rifatta nel 1774 dal governatore Tommaso Ruffo, col sindaco Oronzo Nicola Prato, sotto Ferdinando IV. Notizie da [Vivi la Puglia](https://www.vivalapuglia.it/porta-san-biagio-di-lecce/), [Visit Lecce](https://visitlecce.eu/it/luogo/porta-san-biagio) (che la dà a Emanuele Manieri: non controllato) e dalla [Fondazione Terra d'Otranto](https://www.fondazioneterradotranto.it/2013/02/03/lecce-e-il-culto-di-san-biagio/).

Testo della lapide (dalla foto ravvicinata): D·O·M / QVEM VRBIS DIGNITATI PAREM HINC ADITV / CIVES CONVENÆQ· DIV EXOPTAVERANT / TANDEM EXCITANTE D· THOMA RVFFO / EX REGNI OPTIMATIBVS / PROVINCIÆ MODERATORE / INQ· EXERCITIBVS INVICTISSIMI REGIS / FERDINANDI IV CASTRORVM PRÆFECTO / D· OR· NICOLAVS PRATO GEN· VIRTVTEQ· CLARVS / PATRIÆ CVRATOR ITERVM / ÆRE PVB· EXSTRVXIT AN· DOM· MDCCLXXIV / EIVSDEMQ· TVTELARI DIVO BLASIO STATVAM POS·

## Posizione
- Il punto del luogo sta sull'asse del passaggio, 3 m dietro il filo dell'arco; `heading` 304,5. Pianta di OpenStreetMap e ortofoto SIT Puglia 2016, 2019 e 2023: scarto entro 1,5 m circa.
- Le case ai due lati toccano la porta: sono state divise con `Tools/stacca_case.py`. `ingombro` è in due pezzi, sotto l'arco si cammina.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
Da [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Porta_San_Biagio_%28Lecce%29), serie "Porte San Biagio - Lecce (IT75) - 2026-10-26" (autori e licenze nelle pagine dei file): fronte, lapide da vicino, arco con gli stemmi, lato verso il centro, angolo con le case.

## Misurato
Tutto viene da **una foto quasi frontale**, messa in scala sull'altezza di 17,3 m fino alla cima della statua ([HMdb](https://www.hmdb.org/m.asp?m=284347)). Le misure principali sono in `misure.json`. Se l'altezza vera fosse diversa, tutta la porta cambierebbe in proporzione.

## Stimato, da correggere se arrivano foto
- **Profondità**: sporgenza delle colonne e lunghezza del passaggio (dalla pianta di OpenStreetMap).
- **Lato verso il centro**: da una foto sola. Dietro le case ai fianchi non si vede niente: muri lisci.

## Semplificato
- Stemma dei Borbone: scudo liscio come oggi, corona, insegne incrociate e collare, a pezzi grossi. Festoni e foglie d'acanto meno fitti. Cavi e lampione non ci sono.
