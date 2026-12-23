# Chiesa Madre di Santa Maria Assunta a Salice Salentino: fonti

In fondo alla piazza principale, fra Via Regina Margherita e Via Vittorio Emanuele II. Ricetta: `Modelli/salice_chiesa_madre.py`.

La chiesa del Cinquecento crollò nel 1689 e fu ricostruita; la torre campanaria è finita alla fine del Settecento. Il modello segue la facciata restaurata, come si vede nelle foto del 2022. Notizie da Wikipedia (Salice Salentino) e corrieresalentino.it (gennaio 2024, progetto di restauro).

## Posizione
- Il punto del luogo sta 8 m dietro la facciata, sull'asse; `heading` 115,7. Pianta e altezze dalla Carta Tecnica e dalle ortofoto della Regione (2016 e 2023).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Da dove | Licenza |
|---|---|---|
| commons_frontale e commons_piazza, settembre 2022, di notte, di Dbuccarella | Wikimedia Commons | CC BY-SA 4.0 |
| commons_2007, 11 aprile 2007, di giorno, di Edoardo Nannotti | Wikimedia Commons | CC BY-SA 3.0 / GFDL |
| disegno del progetto di restauro (fianco destro) | corrieresalentino.it | non libera: non ripubblicare |
| pianta e altezze | ortofoto, Database Topografico e Carta Tecnica, Regione Puglia - SIT Puglia | dati pubblici |

Le tre fotocamere sono risolte insieme. Scarto medio: 4,9 pixel su 3840 (frontale), 3,7 (piazza), 0,8 su 1280 (2007). Il ballatoio del campanile e il cornicione del transetto tornano con le quote della Carta Tecnica.

## Misurato
- Facciata larga 20,6 m, corpo centrale 10,6 m; cornicioni a 9,7 e 15,95 m, cima a 20,2 m, croce a 23,1 m.
- Porta larga 2,44 m e alta 4,65 m; nicchie, statue (altezza e posa), finestre, oculo, guglie, volute, vasi.
- Campanile: 5,6 m di lato, ballatoio a 30,5 m, cima della cupolina a circa 37,8 m. La posizione da destra a sinistra può sbagliare di 30 cm.
- Pianta di tutta la chiesa e altezze dei tetti.

## Stimato, da correggere se arrivano foto
- **Fianco sinistro, sagrestia, retro e coro**: solo pianta e altezze sono vere; finestre e cornici sono inventate.
- Fianco destro: specchi, finestre e porticina con la scaletta vengono dal disegno del restauro, non da una foto.
- Navate laterali: la carta dà il tetto a 7,2-7,7 m, il modello ha il lastrico a 8,9 m dietro un parapetto a 9,5 m.
- Finestrine basse del campanile, campana, interno del tamburo.
- Volti e oggetti delle statue. I nomi dei santi vengono dalle fonti; chi sta a sinistra e chi a destra l'ho deciso dalle foto (in basso il vescovo con la mitra è Sant'Agostino; in alto è meno sicuro).
- La statua in alto a sinistra è **senza testa come nella realtà**: manca già nella foto del 2007 e manca ancora in quelle del 2022. Se la rimettono, in `sculture` basta ridare `T` a "tommaso".

## Semplificato
- Tetti piani come nelle ortofoto; il progetto del 2024 mostra sulla navata un tetto a due falde basse.
- I rilievi del portale (girali, cartiglio) hanno il ritmo giusto ma non il disegno esatto.
- Lampioni, bacheche e cartelli davanti alla chiesa non ci sono.
