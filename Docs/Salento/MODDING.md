# Guida Open Source & Modding — Salento Stories

*Salento Stories* è progettato con il principio **dati prima del codice**: personaggi, vestiti, veicoli, missioni, negozi e mappa sono descritti in file JSON dentro `Assets/Salento/Resources/Salento/`, così chiunque può estendere il gioco senza scrivere C#.

## Licenze ammesse (regola ferrea)

Ogni contributo deve usare **solo asset liberi**:
- **Codice e script**: MIT (`LICENSE`).
- **Personaggi**: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) (**MIT**) oppure [MPFB / MakeHuman](https://www.makehumancommunity.org/) (**CC0**).
- **Animazioni**: [Quaternius Universal Animation Library](https://quaternius.com/) (**CC0**), gesti di Microsoft Rocketbox (**MIT**) e andature dal dataset [100STYLE](https://www.ianxmason.com/100style/) (**CC BY 4.0**, l'autore va nei crediti).
- **Veicoli, monumenti, texture, arredi**: modelli nostri (Blender Python) o pack **CC0** (Poly Haven, ambientCG, Kenney, Quaternius).
- **Veicoli da Sketchfab**: ammessi anche con licenza **CC-BY 4.0**, solo se l'autore va nei crediti ([CREDITI.md](CREDITI.md) e `Modelli/veicoli_esterni/LEGGIMI.md`). Si aggiungono in `Modelli/veicoli_esterni.json`.
- **Dati geografici**: OpenStreetMap (**ODbL**, citare i contributori).

Non è ammesso alcun file estratto da giochi commerciali o con licenza non compatibile.

---

## 1. Aggiungere o sostituire personaggi (`personaggi.json`)

File: `Assets/Salento/Resources/Salento/personaggi.json`.

- **`outfitsGiocatore`**: elenco dei vestiti indossabili da Uccio nel guardaroba. Basta aggiungere una voce `{ "id": "...", "label": "...", "risorsa": "Salento/Personaggi/<file>" }` e mettere l'FBX nella cartella `Assets/Salento/Resources/Salento/Personaggi/`.
- **`personaggi`**: mappa gli ID modello usati nelle missioni (`model: 44` = Zio Cosimo, `900` = Mesciu Ninu, `280` = Maresciallo Greco, ecc.):
  - `risorsa`: il modello dedicato (se presente su disco viene caricato automaticamente).
  - `fallbackRisorsa`: modello UAL di ripiego se il modello dedicato non è ancora stato esportato.
  - `archetipo`: categoria (es. `paese`, `anziano`, `scagnozzo`, `carabiniere`).
  - `randomizza`: se `true`, abilita la variazione automatica di aspetto, tinta vestiti/pelle, altezza e passo.
  - `andatura`: come cammina e come sta fermo, un id di `andature.json` (elenco in [MISSIONI.md](MISSIONI.md)). Senza, cammina come tutti; se è `randomizza` pesca dall'archetipo.
- **`donne`**: come cominciano i nomi dei modelli di donna. Un modello nuovo di donna va aggiunto qui: nei dialoghi userà i gesti registrati da un'attrice.
- **`archetipi`**: definisce i pool di folla (pesi di comparsa, lista risorse UAL, range `scalaMin/Max`, `larghezzaMin/Max`, `velocitaMin/Max`, palette `tinteVestiti` e `tintePelle`, `andature` coi loro pesi: `normale` = come tutti).
- **`folla.preferisciUal`**: se `true`, anche tutti i pedoni e guidatori del traffico usano personaggi riggati Quaternius UAL (stessa qualità di Uccio) con randomizzazione runtime, al posto dei vecchi modelli low-poly in `Persone/`.

### Pipeline Blender per nuovi personaggi (stessa qualità di Uccio)
1. **Con Microsoft Rocketbox (MIT)**:
   - Un singolo avatar o un mix testa+corpo (`Tools/rocketbox_vestito.py`).
   - Rig sullo scheletro Quaternius UAL con `Tools/rig_ual.py` (con `--solo-mesh` per esportare solo mesh + scheletro leggero ~500 KB, condividendo la libreria di animazioni di Unity!).
2. **Con MPFB / MakeHuman (CC0)**:
   - Definisci il fenotipo in JSON e genera il `.blend` con `Tools/persona_mpfb.py`, poi rigga con `Tools/rig_ual.py`.
   - Gente in costume da bagno: `Tools/bagnanti.py`, senza Blender. I corpi e i costumi sono nell'elenco `CORPI`.
3. In Unity lancia **Salento → Crea animazioni personaggi** (ricostruisce il controller unificato).

---

## 2. Aggiungere o tarare veicoli (`veicoli.json`)

File: `Assets/Salento/Resources/Salento/veicoli.json`.

- **`classi`**: profili fisici riutilizzabili (`utilitaria`, `berlina`, `sportiva`, `supercar`, `limousine`, `moto_urbana`, `moto_sport`, `ape`, `trattore`, `furgone`, `camion`, `bus`) con `size`, `seat`, `mass`, `torque`, `maxSpeed`, `steer`, `wheelRadius`, `fwdGrip`, `sideGrip`, `showsDriver`.
- **`veicoli`**: ogni veicolo sceglie una `"classe"` e può sovrascrivere qualsiasi parametro fisico (es. `"maxSpeed": 48`, `"torque": 3200`) direttamente nel JSON. Le moto hanno anche `"seat"`: il posto di chi guida, in metri `[x, altezza, avanti]` (altezza = sella meno 0,49; avanti = 0,33 meno la distanza della seduta dietro al centro della moto); `"manubrio"`: la manopola destra, capo interno e capo esterno `[x, y, z, x, y, z]` in metri, che chi guida stringe con le mani (la sinistra è allo specchio; senza, le mani restano sulle ginocchia); `"pedane"`: dove poggia la suola destra `[x, y, z]`, cioè la faccia di sopra della pedana (la sinistra è allo specchio, o altre tre misure con x negativa se è diversa); `"gambe"`: di quanti gradi si aprono le ginocchia, perché non entrino nel serbatoio o nella carena. Per vedere il risultato: `Tools/pilota_moto.py`.
- **Targa**: `"targa"` sceglie il tipo (`bianca`, `nera`, `moto_vecchia`, `ciclomotore`, `carabinieri`, `polizia`, `vigili`; senza, la moderna). Dopo averlo aggiunto o cambiato: `blender -b --python Tools/posa_targhe.py -- <model>` (vedi `MODELLI.md`, "Targhe dei veicoli").
- **Modello 3D**: metti `<model>.fbx` in `Assets/Salento/Resources/Salento/Veicoli/`. Convenzioni:
  - Base a `Y = 0`, muso verso `+Z`.
  - Ruote nominate `Ruota0..3` (ant. sx, ant. dx, post. sx, post. dx).
  - Materiali riconosciuti automaticamente da `Looks.cs`: `vernice*` (colorabile), `cerchione*`, `vetro_auto*`, `gomma*`, `fanale_rosso*` (stop), `fanale*` (fari).

---

## 3. Personalizzare l'audio (`audio.json` e `Resources/Salento/Audio/`)

Il gioco include un sintetizzatore procedurale integrato (`SalentoAudio.cs`) così da funzionare subito senza asset pesanti: spari per ogni arma, motore dinamico per classe di mezzo, stridio gomme, clacson (`H`), urti, portiere, passi, cicale/mare salentino e sirena bitonale italiana dei Carabinieri.

Per sostituire qualsiasi suono con un file **CC0** reale (`.ogg` o `.wav`):
- Metti il file in `Assets/Salento/Resources/Salento/Audio/<id>.ogg` (es. `pistol.ogg`, `shotgun.ogg`, `siren.ogg`, `horn.ogg`, `cicadas.ogg`, `sea.ogg`).
- Oppure regola i volumi e le mappature in `Assets/Salento/Resources/Salento/audio.json`.

---

## 4. Cambiare le attività (un JSON per ognuna)

Anche le attività sono nei dati, in `Assets/Salento/Resources/Salento/`: prezzi, premi, posti, persone e battute si cambiano senza toccare il codice.
Le battute hanno `text` (dialetto) e `it` (traduzione), come nelle missioni.

| File | Che cosa si cambia |
|---|---|
| `tassista.json` | Tassista abusivo: clienti (a che ora, da dove, che cosa li spaventa, mancia, battute), posti di Lecce, tariffe, il tassista vero |
| `parcheggi.json` | Guerra dei parcheggi: dove sono, chi li tiene e chi ci metti tu, prezzi, incassi, ogni quanto arrivano i guai |
| `auto_commissione.json` | Le liste di Don Mimmo: prezzi, in quanti paesi, premi (quanto vale ogni mezzo è `valore` in `veicoli.json`) |
| `cavallo_di_ritorno.json` | I padroni delle auto rubate: che cosa dicono, chi paga e chi no, localizzatore, ore di quarantena |
| `briscola.json`, `patrunu.json` | I tavoli: dove stanno, chi ci gioca e quanto è bravo, che cosa dice e con che faccia |
| `slot.json`, `cavalli.json` | Puntate, simboli e premi della slot; nomi, quote e casacche dei cavalli |
| `telefono.json` | Chi c'è in rubrica e da quando, prezzi, che cosa risponde |
| `radio.json` | Le stazioni (da 3 a 7): nome, genere, logo, cartella dei brani |

Dopo aver cambiato le figure della slot o dei cavalli si rilanciano `Tools/genera_slot.py` e `Tools/corsa_cavalli.py`; il resto si legge all'avvio.
Che cosa fa ogni file, riga per riga, è in [STRUTTURA.md](STRUTTURA.md#cartelle-del-gioco).

---

## 5. Validazione rapida prima di una Pull Request

Senza nemmeno aprire Unity, puoi validare mappa, missioni, veicoli e personaggi con il Python incluso in Blender:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" -b --python-exit-code 1 --python Tools/validate_salento.py
```

Per verificare la compilazione C# in batch (Unity 6):

```powershell
& "C:\Program Files\Unity\Hub\Editor\6000.6.3f1\Editor\Unity.exe" -batchmode -nographics -projectPath . -quit -logFile compile.log
```
