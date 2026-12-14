---
name: salento-missioni
description: Scrivere, modificare o controllare missioni, dialoghi e storia di GTA-Galatina (file JSON in Resources/Salento/missions, dialetto salentino con traduzione). Usala quando l'utente chiede una missione nuova o secondaria, di cambiare dialoghi, personaggi o capitoli, o di bilanciare tempi e difficoltà.
---

# Missioni e storia

Le missioni sono dati, non codice: un file JSON per missione in `Assets/Salento/Resources/Salento/missions/`,
letto da `Assets/Salento/Scripts/Missions/MissionManager.cs`. Il formato completo e i tipi di passo sono in
`Docs/Salento/MISSIONI.md`; trama, personaggi e tono in `Docs/Salento/STORIA.md`. Leggili prima di scrivere.

## Regole della storia

- **Tono**: storia originale sul tarantismo come metafora (i debiti e i favori di Scrascia, la cura della comunità).
  La metafora non si dice mai in una battuta. Per trama, svolte e finale usa la skill **salento-storia**.
  Tradizioni, santi e feste sono lo sfondo e la cura, **mai da prendere in giro**.
- **Dialetto + `it`**: ogni battuta in salentino ha la traduzione nel campo `it`. Il dialetto cambia da paese a paese
  (Galatina ≠ Lecce ≠ Gallipoli; griko nella Grecìa): per scriverlo usa la skill **salento-dialetto**.
- **Niente persone o clan reali**; luoghi pubblici veri sì, attività commerciali sempre inventate.
- Battute brevi (una o due frasi), da sottotitolo: chi parla si capisce dal campo `speaker`.
- Dopo aver scritto o cambiato dei dialoghi, ripassali con la skill **salento-dialoghi** (battute troppo scritte, spiegoni, chiuse a effetto).

## Come si costruisce una missione

1. `id` = `c<capitolo>_<nn>_<nome>`; `requires` collega la missione alla precedente. `startPoi` è un luogo di `world.json`.
2. Struttura tipica: `setHour` (se conta l'ora) → `spawnPeds`/`spawnVehicle` → `dialogue` → obiettivo
   (`goto`, `deliver`, `killAll`, `escape`, `protect`, `chase` = inseguimento armato in auto) → `dialogue` di chiusura → `reward` e `outro`.
3. Ogni `tag` va creato (`spawnPeds`/`spawnVehicle`) prima di essere usato da un altro passo.
4. **Offset**: in metri dal luogo, `x` = est, `y` = nord. Metti personaggi e veicoli **fuori** dagli edifici:
   se il luogo ha un modello 3D (`Assets/Salento/Modelli/`), guarda dove sta la facciata (`heading` del luogo).
5. Modelli di personaggi, veicoli e armi: per ora id di San Andreas, tabella in `MISSIONI.md`. Non inventarne di nuovi.

## Ritmo e difficoltà

- Tempi: misura la distanza tra i luoghi (coordinate in `world.json`, scala urbana 1:1) e dai un `timer` che si fa
  a ~70% della velocità massima del veicolo: deve essere teso, non frustrante.
- Una missione = un'idea. Niente più di 2 obiettivi d'azione di fila senza un dialogo o un cambio di luogo.
- Prima missione di ogni capitolo: facile, insegna o ricorda una meccanica. Ultima: la più dura del capitolo.
- `mustSurvive: true` solo su chi è davvero indispensabile alla storia: ogni vincolo in più è un modo in più di fallire.

## Controllo prima di dire "fatto"

Sul PC non c'è Python di sistema: il validatore del repo si lancia con il Python di Blender.

```bash
"/c/Program Files/Blender Foundation/Blender 4.4/blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py
```

Poi controlla il dialetto con `Tools/controlla_dialetto.py -a` (stesso comando, regole nella skill salento-dialetto): 0 errori.
Deve finire con `0 errori`. Controlla luoghi, prerequisiti, tipi di passo e tag usati prima di essere creati.
In Unity non puoi provare la missione (non è installato): dillo all'utente e indica cosa verificare giocando.
Se aggiungi un capitolo o un personaggio, aggiorna la tabella in `Docs/Salento/STORIA.md`.
