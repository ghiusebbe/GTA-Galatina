# Teatro Politeama Greco (Lecce): fonti

Teatro d'opera di Lecce, su Viale XXV Luglio accanto al castello: facciata bassa color rosa con cinque portoni verdi, l'arcone in mezzo con la lunetta dipinta, quattro lanterne e le bacheche; dietro il foyer, la sala a ferro di cavallo e il palcoscenico. Ricetta: `Modelli/lecce_politeama.py`.

## Storia
- Costruito fra il 1882 e il 1884 da Donato Greco su progetto del fratello, l'ingegnere Oronzo Greco. All'inizio si chiamava "Principe di Napoli". Aperto il 15 novembre 1884 con l'Aida di Verdi: per questo una locandina del modello è l'Aida.
- Nel 1913 rifatto in pietra col palcoscenico fisso; monumento nazionale dal 1979.
- Pagine lette: https://it.wikipedia.org/wiki/Teatro_Politeama_(Lecce) , https://visitlecce.eu/it/luogo/teatro-politeama-greco , https://www.politeamagreco.it/ , https://www.italia.it/it/puglia/lecce/teatro-politeama-greco (dice 1737: data che non torna con le altre) , https://italia-cultouridea.blogspot.com/2014/06/theater-politeama-greco-di-lecce.html , https://canonbase.eu/wiki/Item:Q9760 , https://hopsa.io/en/attractions/italy,culture,teatro-politeama-greco-600cb2afd8 , https://centocitta.it/index.cfm/dettaglio/Lecce/1/Teatro-Politeama-Greco

## Posizione
- Il punto del luogo sta 3 m dietro il filo della facciata, sull'asse del portone. `heading` 88,45: guarda a ovest, sul viale. I due capi della facciata vengono in avanti di 8,5 cm a metro.
- `clearArea` e `ingombro` seguono la pianta intera, che sulla foto aerea combacia coi tetti e sfiora il bastione di `lecce_castello` senza entrarci.
- Il vialetto pedonale davanti (tre punti in `Tools/sorgenti/vie.json`) è spostato di 2,7 m verso la strada: passava sui gradini.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)

| Nome | Che cosa | Da dove |
|---|---|---|
| v19 | la facciata intera, di fronte, dal viale | visitlecce.eu |
| v20 | la facciata di sbieco, da sinistra | visitlecce.eu |
| v21 | la facciata di sbieco, da destra | visitlecce.eu |

Licenze non verificate: guardate e basta, da non ripubblicare. Attenzione: fra le foto dei teatri di Lecce c'è una lunetta con una maschera barbuta: è del Teatro Paisiello, non di questo. Ortofoto 2016, 2019 e 2023 e Carta Tecnica: Regione Puglia - SIT Puglia.

## Misurato
- Le tre fotocamere sono ricostruite insieme (`misure.json`): scarti medi 1,0 pixel di fronte, 4,1 e 2,6 di sbieco. Il modello sovrapposto alle tre foto combacia, lanterne, vasi e tetto del foyer compresi.
- Facciata larga 22,4 m e alta 5,9, arcone fino a 6,8; pianta e tetti dalle ortofoto e da OpenStreetMap, foyer col colmo a 14,1 m.

## Stimato, da correggere se arrivano foto
- **Fianchi e retro**: nessuna foto da terra. Finestre, portoni di servizio e lesene sono a occhio.
- **Altezze** di sala (13 m), palcoscenico (18 m) e corpi dietro (8,6 m).
- **Capo destro della facciata**: nella foto di fronte lo copre un albero; ripete quello sinistro, con la porta che si vede di sbieco.
- **Cortiletto a destra** fra la facciata e il castello.
- **Locandine**: inventate (Aida, La Locandiera, Carmen e una serata di pizzica), senza nomi di persone.
- **Interno**: non fatto, i portoni sono chiusi.
