---
name: salento-veicolo-da-disegni
description: Fare un veicolo di GTA-Galatina che non esiste nella serie scaricata partendo da disegni in proiezione ortogonale, scheda tecnica e foto, con misure lette sui disegni e controllo sovrapponendo il modello ai disegni. Usala quando l'utente chiede un mezzo nuovo "dai disegni", "dalla proiezione", "uguale al disegno", o un veicolo da modellare in officina. Carica prima salento-modelli-3d.
---

# Veicolo da disegni (Salento Stories)

Serve a fare un mezzo che non esiste nella serie scaricata, in modo che accanto a quelle auto non stoni.
Il mezzo si costruisce da misure lette sui disegni, non a occhio, e si confronta con i disegni prima di dire "fatto".

Questa skill aggiunge solo la parte "dai disegni alle misure". Tutto il resto (ambiente, Blender, nomi dei pezzi,
materiali, livree, controlli) è nella skill del repo `salento-modelli-3d`: caricala per prima e leggi
`veicoli-stile.md`, `blender.md` e `coerenza.md`. Se qualcosa qui la contraddice, vince lei.

## 0. Prima di cominciare

1. Guarda `Modelli/veicoli_esterni/LEGGIMI.md` e la serie di Daniel Zhabotinsky su Sketchfab: se c'è un'auto con
   forma ed epoca vicine, la strada giusta è aggiungerla a `Modelli/veicoli_esterni.json`, non modellarla. Dillo
   all'utente e fermati.
2. Se il modello vero è ambiguo (più serie con carrozzerie diverse), chiedi quale: una domanda sola.
3. Niente marchi veri: nome storpiato come gli altri del gioco, nessuno stemma o scritta del costruttore.

## 1. Il metro di paragone sono le auto scaricate

Il riferimento di qualità e di triangoli è **solo** la serie scaricata (`Modelli/veicoli_esterni/*.zip`), con la
`406` Milano '95 come modello di famiglia. I mezzi di `Modelli/veicoli.py` e quelli già fatti in officina **non**
sono un riferimento: l'utente li considera brutti. Non copiarne forme, quantità di dettaglio o triangoli.

Prima di modellare, misura gli originali:

- `git lfs pull --include="Modelli/veicoli_esterni/milano_95.zip"` più i due mezzi della serie più vicini per tipo
  (utilitaria, berlina, furgone, fuoristrada...).
- Apri i glTF e scrivi una tabella dei triangoli **pezzo per pezzo** (Body, Hood, Bumper_*, Bottom, Interior,
  Headlights, Wheel_*, vetri...). Quella tabella è il tuo budget: ogni pezzo del mezzo nuovo deve stare entro il
  20% del pezzo corrispondente.
- Valori attesi dalla serie, da usare come controllo: carrozzeria 1.500-2.800, ogni ruota 900-1.150, interni
  700-3.700, sotto 3.600-6.000, in tutto 13.000-26.000. Dove stanno i triangoli conta quanto il numero: nella
  serie sono spesi in solchi delle portiere, prese d'aria, modanature, passaruota tondi.
- Guarda anche come sono fatti: spigoli vivi solo dove serve, superfici mai piatte, ruote grandi che riempiono il
  passaruota, paraurti con la parte interna scura.

Il convertitore (`Modelli/veicoli_esterni.py`) poi riduce ruote, interni e sotto ai budget del JSON. Carrozzeria,
paraurti, fanali e specchietti non si semplificano mai: vanno modellati già giusti.

## 2. Riferimenti da cercare

- **Disegno ortogonale** con fianco, davanti, dietro e sopra, meglio in una tavola unica e al tratto.
- **Scheda tecnica** da fonte affidabile: lunghezza, larghezza senza specchi, altezza, passo, carreggiate, misura
  delle gomme, altezza da terra.
- **Foto vere** a tre quarti davanti e dietro, interni, fari, cerchi: per ciò che il disegno non dice.
- **Tavola della livrea**, se serve: colori, bande, posizione e dimensione delle scritte.

Regole:

- Disegni e foto restano fuori dal repo (cartella di lavoro): sono solo riferimento, mai texture. Nel repo vanno
  le misure e l'elenco delle fonti (URL e cosa contengono) nel docstring della ricetta.
- Scarta le foto in prospettiva spacciate per viste ortogonali (ruote ovali, linee che convergono).
- Se un sito non si apre o un'immagine non si scarica, non aggirare il blocco: chiedi all'utente di allegarla.

## 3. Dai disegni alle misure

1. Apri e guarda ogni immagine. Il disegno resta nella cartella di lavoro (scratchpad), mai nel repo.
2. Calibra la tavola: in cima a `Tools/sagome_da_proiezioni.py` ci sono le costanti del disegno (pixel di retro e
   muso nella vista di fianco, riga della terra, lunghezza vera, ruota davanti, quota del pavimento, colonne della
   vista di fronte, righe della vista da sopra). Per un disegno nuovo cambiale lì (o fanne una copia con le sue).
3. Controlla che le viste vadano d'accordo: altezza del tetto uguale fra fianco e davanti, lunghezza uguale fra
   fianco e sopra, assi nello stesso punto. Oltre il 2% di scarto il disegno non è affidabile: cercane un altro o
   scrivi quale vista comanda. Confronta anche con la scheda tecnica: se le schede non vanno d'accordo fra loro
   (capita), comanda il disegno e scrivi nel docstring della ricetta quali fonti hai guardato.
4. `python3 Tools/sagome_da_proiezioni.py <disegno> Modelli/officina/<nome>_sagome.json` scrive i contorni delle
   tre viste (solo carrozzeria: niente ruote, specchietti, cassone), in metri.
5. Scrivi le tabelle nella ricetta (`Modelli/officina/ape50.py` è l'esempio): muso verso -Y, sinistra +X, terra a
   z = 0, tabelle lette con `kit.interpola`. Il contorno del disegno ha tremolii del tratto: dove la forma conta,
   ricopialo in una tabella **ripulita** a mano invece di leggerlo grezzo. Nell'Ape:
   - `MUSO = [(z, y)]`: il davanti della cabina a ogni quota (base, fari, base e cima del parabrezza, tetto);
   - `PARAF_SU` / `PARAF_GIU = [(y, z)]`: sopra e sotto del parafango davanti;
   - `FIANCATA = [(y, z)]`: la fiancata sotto il cassone;
   - costanti per ruote (centri, raggio), vetri (quote e bordi), fari, cassone.
   Servono almeno 14-18 quote: più fitte dove la forma cambia in fretta.

La ricetta si scrive da queste tabelle. Non tornare a "ricordare" l'immagine mentre modelli.

## 4. Modellare

Segui "Officina" in `veicoli-stile.md`: ricetta `Modelli/officina/<nome>.py` con `kit.py`, pezzi coi nomi della
serie, vernice `<nome>_Bodymat` bianca, luci e interni dagli atlanti comuni, ruote dalla raccolta di cerchi.

Passi, nell'ordine:

1. **Carrozzeria ad anelli**: `kit.scafo_ad_anelli(sagome, Z_ANELLI, muso=..., mezza_max=..., y_pianta=...)`.
   Un anello orizzontale (rettangolo con angoli tondi) per ogni quota: muso dalla tabella, mezza larghezza dal
   fronte, larghezza lungo il fianco dalla sagoma "sopra". Quote fitte dove il profilo cambia (base del
   parabrezza, tetto), rade dove è dritto. Viene liscia, con spigoli morbidi, come la serie.
2. **Pezzi a parte** quello che nel disegno sta davanti o di lato alla carrozzeria (parafango, cassone,
   fiancate): fuori dagli anelli con `muso=` / `mezza_max=` / `y_pianta=`, poi ognuno con le sue tabelle
   (`kit.loft` di sezioni, `kit._prisma` per i pezzi piatti).
3. **Controllo subito** (punto 5) prima dei dettagli: quando la sagoma non combacia, quasi sempre manca un pezzo
   sotto (silenziatore, fiancate, paraspruzzi, parafanghi più grandi) o ne sporge uno (motore, sponde). Guarda il
   disegno **ingrandito** in quella zona prima di toccare la carrozzeria.
4. **Vetri, sportelli, interni**: tagli dritti (`kit.taglia`) e `apri_finestra`, poi `parete_interna`.
5. **Solchi e modanature** come nella serie: `rilievi=[kit.solco(z), kit.modanatura(z)]` in `scafo_ad_anelli`.
   Il fondo dei solchi e la faccia dei listelli vanno nel materiale scuro (indice 1, `UV_SCURO`): bianco su
   bianco non si leggono. Le fessure degli sportelli (`"fessure": true`) seguono da sole il taglio.
6. **Fari e fanali**: nella serie sono pezzi veri (`Headlights` + `Headlights_Glass`, vetro che sporge, cornice).
   Nell'Ape sono ancora dischi piatti con la texture: è la prima cosa da migliorare.
7. **Triangoli**: carrozzeria 3.000-4.000 se è tutta un pezzo (nella serie Body + cofano + paraurti fanno
   ~3.500). Se sfori, togli anelli dove il profilo è dritto, non dove curva.

Da non rifare (provato sull'Ape, viene male):
- intersezione delle tre sagome (`kit.scafo_da_sagome`): carrozzeria "scolpita" a facce piatte;
- anelli coi punti a distanza uguale lungo il contorno o a raggiera da un centro: pieghe;
- fette lungo Y su una griglia fissa: scalini sulle parti oblique;
- leggere il bordo di un pezzo col raggio dal centro ruota: parafango accartocciato (usa tabelle).

Se a `kit.py` manca un attrezzo, aggiungilo lì come funzione riusabile, non come trucco dentro la ricetta.

## 5. Controllo sui disegni (obbligatorio, a giri)

1. Ricostruisci: `blender -b --python Modelli/officina/<nome>.py`, poi
   `blender -b --python Modelli/veicoli_esterni.py -- <id>`.
2. `blender -b --python Tools/livree_viste.py -- <cartella> <id>` fa fianco, sopra e fronte a 200 px/m.
3. `python3 Tools/sagome_coincidenza.py <disegno> <cartella> <id>`: percentuale di coincidenza delle sagome
   per vista e un'immagine per vista (grigio coincide, rosso solo nel disegno, blu solo nel modello).
   **Guarda le immagini**: dicono dove correggere.
4. Correggi le tabelle e ripeti finché: misure totali entro l'1% del disegno, assi entro 1 cm, coincidenza
   almeno 95% di fianco e 92% nelle altre viste (Ape 50: 95 / 96 / 97). Il rosso che resta sul bordo e sulla
   linea di terra è lo spessore del tratto: non inseguirlo.
5. Poi i controlli della skill del repo: foglio di confronto con la `406` e i due vicini misurati al punto 1
   (stessa inquadratura, stessa luce, pavimento scuro: bianco su bianco non si legge), render EEVEE d'insieme e
   primo piano (davanti, di fianco da vicino, da dietro), ogni PNG aperto e guardato. Se accanto alla `406`
   sembra più povero o più spigoloso, non è finito.
6. Confronta la tabella dei triangoli pezzo per pezzo con quella del punto 1.

Dopo tre giri, se una zona non torna, dillo all'utente con l'immagine invece di nasconderla.

## 6. Livrea

La tavola trovata online serve per colori, bande e posizioni. La livrea si fa col metodo del progetto:
viste piatte con `Tools/livree_viste.py`, un foglio solo all'utente insieme alla tavola di riferimento, lui lo fa
dipingere, poi `Tools/livree_ritaglia.py` e il campo `"livrea": {"dipinto": ...}` nel JSON. Mai scritte disegnate
nella texture della carrozzeria e mai l'immagine scaricata usata come texture.

## 7. Consegna

- `esporta_zip`, voce in `Modelli/veicoli_esterni.json` con `"autore": "GTA-Galatina"`, poi
  `veicoli_esterni.py -- <id>` e l'anteprima.
- In Unity non serve un menu: l'FBX in `Assets/Salento/Resources/Salento/Veicoli/<id>.fbx` viene importato da
  solo e il gioco lo carica per id. Di' chiaramente se non hai potuto provare in gioco.
- Aggiorna `Docs/Salento/MODELLI_ELENCO.md` e il `README.md` nello stesso commit; lancia `Tools/validate_salento.py`.
- All'utente: un'immagine sola con il mezzo accanto alla `406`, la sovrapposizione col disegno e due righe su
  cosa hai dovuto stimare.
