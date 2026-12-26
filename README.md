<p align="center">
  <img src="Docs/Salento/anteprime/copertina.jpg" alt="Salento Stories: il logo sopra il dipinto di un'Apetta fra gli ulivi al tramonto" width="100%">
</p>

<h3 align="center">Un open-world ambientato nel Salento vero, con una storia che parte da Galatina</h3>

<p align="center">
  <a href="#guarda">Guarda</a> ·
  <a href="#la-storia">La storia</a> ·
  <a href="#cosa-si-fa">Cosa si fa</a> ·
  <a href="#come-provarlo">Come provarlo</a> ·
  <a href="#comandi">Comandi</a> ·
  <a href="#per-chi-ci-lavora">Per chi ci lavora</a> ·
  <a href="#licenze-e-crediti">Crediti</a>
</p>

**Salento Stories** è un gioco nello stile dei GTA per PlayStation 2, fatto con Unity 6. Paesi, strade, coste e monumenti
sono quelli veri; la storia, le persone e le marche sono inventate. È ancora in lavorazione: per ora si prova aprendo il progetto in Unity.

- **32 paesi** con le vie e le case vere
- **63 missioni**: 24 della storia e 39 nei paesi
- **75 veicoli**, dall'Apetta ai pullman
- **2.900 locali** al loro posto, col nome storpiato
- **190 monumenti e luoghi** modellati sul vero
- **21 stazioni** da cui si prende il treno

## Guarda

**Tutto il Salento, da Casalabate (sopra Lecce) fino a Leuca.** Fra i paesi le distanze sono circa un terzo di quelle vere, dentro i paesi le misure sono reali.

![La mappa del gioco con i 32 paesi, le superstrade, la ferrovia e la base aerea](Docs/Salento/minimappa.png)

**I monumenti sono modellati sul vero**, misurati da foto e carte. Nel Castello Carlo V di Lecce si entra: cortile, fossato e spalti; nell'anfiteatro romano si scende fino all'arena. Lungo la costa ci sono una ventina di torri di guardia, a Leuca dieci ville dell'Ottocento. Qui il Duomo di Maglie, con un Cinquino e un'Apetta davanti.

![Il Duomo di Maglie con due veicoli del gioco nella piazza](Docs/Salento/anteprime/maglie_duomo.jpg)

| | |
|:---:|:---:|
| ![Santa Croce](Docs/Salento/anteprime/lecce_santa_croce.jpg)<br>Santa Croce, Lecce | ![San Matteo](Docs/Salento/anteprime/lecce_san_matteo.jpg)<br>San Matteo, Lecce |
| ![Cattedrale di Sant'Agata](Docs/Salento/anteprime/gallipoli_cattedrale.jpg)<br>Cattedrale di Sant'Agata, Gallipoli | ![Torre dell'Orologio](Docs/Salento/anteprime/galatina_torre_orologio.jpg)<br>Torre dell'Orologio, Galatina |
| ![Guglia di Raimondello](Docs/Salento/anteprime/soleto_guglia.jpg)<br>Guglia di Raimondello, Soleto | ![Faro di Punta Palascia](Docs/Salento/anteprime/punta_palascia.jpg)<br>Faro di Punta Palascia, Otranto |

**I veicoli hanno marche storpiate.** Dietro: Fiet 128, Lancetta Stratosfera, Fiet Duo e la Gazzella dei Carabinieri. Davanti: Gilerra Saturnu, Fiet Cinquino, Apetta e Vespetta.

![Otto veicoli del gioco in due file](Docs/Salento/anteprime/veicoli.jpg)

**Ogni paese ha il suo logo**, che compare la prima volta che ci entri.

![I loghi di 32 paesi e luoghi](Docs/Salento/anteprime/loghi_paesi.jpg)

<sub>Immagini fatte fra il 22 e il 26 dicembre 2026, coi modelli e i dati attuali del gioco ma fuori dal gioco (luce e cielo sono di Blender). Non sono schermate di una partita.</sub>

## La storia

Antonio "Uccio" De Paolis torna a Galatina da Torino, senza lavoro e senza soldi. Zio Cosimo dice che va tutto bene, ma la
vetrina della pasticceria è rotta: non ha pagato il «contributo per le luminarie» della festa. Dietro la festa, i lidi, i
matrimoni e perfino il parco solare sugli ulivi secchi c'è sempre lo stesso uomo. E a Galatina il lavoro lo dà solo lui.

Sono 24 missioni in 5 atti, da Galatina al faro di Leuca, con i dialoghi in dialetto salentino e la traduzione.
La trama completa, finale compreso, è in [STORIA.md](Docs/Salento/STORIA.md).

## Cosa si fa

**In giro**
- Si guidano auto, moto, Ape, camion, gozzi e motoscafi, si nuota e si prende il treno da una stazione all'altra.
- Il traffico rispetta semafori, sensi unici e precedenze veri.
- I passanti commentano in dialetto quello che combini, si fermano a chiacchierare fra loro e ognuno cammina a modo suo; fra loro ci sono anziani veri.
- Ci sono quasi 29 km di spiagge con lidi e bagnanti, scogliere, uliveti, masserie e centri storici in pietra leccese.
- Il giorno e la notte si alternano, con scirocco e temporali. Di sera si accendono lampioni e fari.

**Nei guai**
- Si combatte a mani nude o con le armi, con la mira che si aggancia.
- I Carabinieri ti cercano con un livello da 1 a 5 stelle: sparisci dalla vista, cambia auto o rivernicia.
- A nord di Galatina c'è la base aerea: se entri scatta l'allarme, ma dentro ci sono i jet da rubare.

**Nel tempo libero**
- Sala scommesse con le slot e la corsa dei cavalli, bar con la briscola, cantine col patrunu (e l'ubriacatura).
- Officina per modificare l'auto, taglie, corse a tempo fra i paesi, auto da rubare su commissione (o da rivendere al padrone).
- A Lecce si fa il tassista abusivo; a Gallipoli ci si prende, uno alla volta, i parcheggi degli abusivi.
- Dal telefono si chiamano nonna Tetta, Gino, il taxi e Don Mimmo.
- Consegne di pasticciotti con l'Apetta e 10 Tamburelli della Taranta da trovare.
- Quattro radio in auto, dalle notizie di Ninetta al reggae salentino.

Ogni voce è spiegata per bene in **[Cosa c'è nel gioco, nei dettagli](Docs/Salento/COSA_CE.md)**.

## Come provarlo

Servono **Unity 6** (versione 6000.6.3f1, basta la licenza Personal gratuita) e **Git LFS**, che scarica i file pesanti.

1. Lancia `git lfs install` e poi clona il progetto.
2. Aprilo con Unity.
3. Dal menu scegli **Salento → 1. Crea scena Salento**. La scena nasce vuota: il resto lo costruisce il gioco.
4. Premi **Play**. Parti dalla stazione di Galatina: entra nella colonna gialla e premi **Y**.

Per fare il gioco da avviare senza Unity c'è **Salento → 4. Crea eseguibile Windows**.
Le altre voci del menu sono in [STRUTTURA.md](Docs/Salento/STRUTTURA.md#menu-salento-in-unity).

## Comandi

| Tasto | A piedi | Alla guida |
|:---:|---|---|
| **WASD** | Cammina (**Shift** corre) | Gas, freno e sterzo |
| **Mouse** | Telecamera, sinistro spara, destro mira | Telecamera |
| **Spazio** | Salta | Freno a mano |
| **F** | Sali su un mezzo | Scendi |
| **E** | Entra in un'attività (marcatore viola) | |
| **Y** | Inizia la missione (colonna gialla) | |
| **R** | | Cambia radio |
| **L** | | Consegne con l'Apetta, corsa a tempo; a Lecce, tenuto premuto, tassista abusivo |
| **T** | Telefono | Telefono |
| **Tab** / **J** | Mappa grande / diario | Mappa grande / diario |
| **Esc** | Pausa e opzioni | Pausa e opzioni |

Funziona anche col pad, Xbox o PlayStation. Tutti i tasti, compresi pad e jet, sono in **[COMANDI.md](Docs/Salento/COMANDI.md)**.

## Per chi ci lavora

Mappa, missioni, veicoli, personaggi e negozi sono file JSON: si estende il gioco senza scrivere codice.

- **Orientarsi**: [cartelle, attrezzi e menu](Docs/Salento/STRUTTURA.md) · [a che punto siamo](Docs/Salento/ROADMAP.md) · [cosa manca](Docs/Salento/DA_FARE.md) · [attività da aggiungere](Docs/Salento/ATTIVITA_IDEE.md) · [come funziona il telefono](Docs/Salento/TELEFONO.md) · [le stanze di prova (Gym)](Docs/Salento/GYM.md) · [lavorare più in fretta](Docs/Salento/WORKFLOW_VELOCE.md)
- **Aggiungere contenuti**: [scrivere una missione](Docs/Salento/MISSIONI.md) · [modding e licenze ammesse](Docs/Salento/MODDING.md)
- **Grafica**: [regole di stile](Docs/Salento/STILE.md) · [come si fanno i modelli 3D](Docs/Salento/MODELLI.md) · [elenco dei modelli](Docs/Salento/MODELLI_ELENCO.md) · [insegne dei negozi](Docs/Salento/INSEGNE.md)
- **Voci**: [copione per il doppiaggio](Docs/Salento/COPIONE_DOPPIAGGIO.md)
- **Senza installare Unity**: [farsi costruire il gioco dal sito di Unity](Docs/Salento/PROVE_CLOUD.md)

## Licenze e crediti

Il gioco è nato da [SanAndreasUnity](https://github.com/in0finite/SanAndreasUnity) (licenza MIT, vedi [LICENSE](LICENSE)) e ora ha un nucleo tutto suo.
Non usa file di altri giochi.

- **Mappa**: © contributori di [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL), Regione Puglia – SIT Puglia, Copernicus DEM.
- **Veicoli**: in gran parte di [Daniel Zhabotinsky](https://sketchfab.com/DanielZhabotinsky) e altri autori su Sketchfab (CC-BY 4.0), modificati; alcuni sono nostri.
- **Personaggi**: Microsoft Rocketbox (MIT), Quaternius, MakeHuman e Scitizia People (CC0); camminate da "The 100STYLE Dataset" di Ian Mason (CC BY 4.0), modificate.
- **Monumenti**: nostri, fatti con Blender. **Arredi e suoli**: in gran parte Poly Haven (CC0).

L'elenco completo, con tutti gli autori e i link, è in **[CREDITI.md](Docs/Salento/CREDITI.md)**.

Storia, personaggi e attività commerciali sono inventati. I luoghi pubblici sono reali.
