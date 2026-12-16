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

1. Apri e guarda ogni immagine. Ritaglia le viste, raddrizzale e portale tutte a **200 px per metro** (la stessa
   scala di `Tools/livree_viste.py`), calibrando il fianco sul passo e davanti/sopra sulla larghezza.
2. Controlla che le viste vadano d'accordo: altezza del tetto uguale fra fianco e davanti, lunghezza uguale fra
   fianco e sopra, assi nello stesso punto. Oltre il 2% di scarto il disegno non è affidabile: cercane un altro o
   scrivi quale vista comanda.
3. Scrivi le misure nel formato delle ricette dell'officina (`Modelli/officina/ape50.py`): muso verso -Y, sinistra
   +X, terra a z = 0, tabelle `[(z, valore)]` lette con `interpola`:
   - dal fianco: `Y_DAVANTI` e `Y_DIETRO` a ogni quota (paraurti, cofano, base e cima del parabrezza, tetto,
     lunotto, coda), centri e raggio delle ruote, archi dei passaruota, bordi di vetri e portiere;
   - da davanti e da sopra: `MEZZA_LARGHEZZA` a terra, alla cintura e al tetto, raggi degli angoli, larghezza di
     parabrezza e lunotto, posizione di fari e fanali.
   Servono almeno 14-18 quote: più fitte dove la forma cambia in fretta.

La ricetta si scrive da queste tabelle. Non tornare a "ricordare" l'immagine mentre modelli.

## 4. Modellare

Segui "Officina" in `veicoli-stile.md`: ricetta `Modelli/officina/<nome>.py` con `kit.py`, pezzi coi nomi della
serie, vernice `<nome>_Bodymat` bianca, luci e interni dagli atlanti comuni, ruote dalla raccolta di cerchi.

In più, per arrivare al livello della serie:

- Blocca prima i volumi (corpo basso e abitacolo distinti) e fai subito il controllo del punto 5: i dettagli
  vengono dopo che la sagoma combacia.
- Passaruota come archi veri, fiancate che si stringono verso il tetto, cofano e tetto leggermente bombati.
- I dettagli della carrozzeria stanno nella geometria (solchi, prese d'aria, modanature), come nella serie.
- Se a `kit.py` manca un attrezzo (per esempio il taglio dei passaruota), aggiungilo lì come funzione riusabile,
  non come trucco dentro la ricetta.

## 5. Controllo sui disegni (obbligatorio, a giri)

1. `blender -b --python Tools/livree_viste.py -- <cartella> <id>` fa fianco sinistro, destro e sopra a 200 px/m;
   aggiungi davanti e dietro con una camera ortografica alla stessa scala.
2. Sovrapponi ogni vista al disegno al 50% e **guarda l'immagine**. Misura anche lo scarto dei contorni.
3. Correggi le tabelle e ripeti finché: misure totali entro l'1% della scheda tecnica, assi entro 1 cm, sagoma
   coincidente almeno al 95% di fianco e al 92% nelle altre viste.
4. Poi i controlli della skill del repo: foglio di confronto con la `406` e i due vicini misurati al punto 1
   (stessa inquadratura, stessa luce), render EEVEE d'insieme e primo piano, ogni PNG aperto e guardato.
   Se accanto alla `406` sembra più povero o più spigoloso, non è finito.
5. Confronta la tabella dei triangoli pezzo per pezzo con quella del punto 1.

Dopo tre giri, se una zona non torna, dillo all'utente con l'immagine invece di nasconderla.

## 6. Livrea

La tavola trovata online serve per colori, bande e posizioni. La livrea si fa col metodo del progetto:
viste piatte con `Tools/livree_viste.py`, un foglio solo all'utente insieme alla tavola di riferimento, lui lo fa
dipingere, poi `Tools/livree_ritaglia.py` e il campo `"livrea": {"dipinto": ...}` nel JSON. Mai scritte disegnate
nella texture della carrozzeria e mai l'immagine scaricata usata come texture.

## 7. Consegna

- `esporta_zip`, voce in `Modelli/veicoli_esterni.json` con `"autore": "GTA-Galatina"`, poi
  `veicoli_esterni.py -- <id>` e l'anteprima.
- Ricorda all'utente il passo in Unity (`Salento > Veicoli: estrai le texture dai modelli`) e di' chiaramente se
  non hai potuto provare in gioco.
- Aggiorna `Docs/Salento/MODELLI_ELENCO.md` e il `README.md` nello stesso commit; lancia `Tools/validate_salento.py`.
- All'utente: un'immagine sola con il mezzo accanto alla `406`, la sovrapposizione col disegno e due righe su
  cosa hai dovuto stimare.
