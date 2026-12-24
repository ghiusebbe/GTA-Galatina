---
name: salento-grafiche
description: Disegnare per Salento Stories insegne di negozi, stemmi delle marche di auto, loghi e scritte direttamente con Claude, senza Nano Banana né altri generatori di immagini - script che danno rilievo, cromo, smalto, legno, marmo, ottone e neon, controllo a grandezza vera e installazione nel gioco. Usala quando l'utente chiede un'insegna, un logo, uno stemma, una targa di negozio o "le copertine", quando dice che una grafica è brutta, piatta o non somiglia alle altre, o quando nasce una marca nuova. Per i prompt da dare a Nano Banana c'è Docs/Salento/PROMPT_GRAFICHE.md.
---

# Insegne, stemmi e loghi fatti qui

Claude non genera immagini: qui le **costruisce**. Ogni pezzo (cornice, lettera, figura) è una sagoma pulita a cui si dà spessore,
materiale e luce. Un disegno piatto (SVG, sfumature a mano) l'utente l'ha bocciato: accanto a quelli di Nano Banana si vede subito.

| Cosa | Script | Come lavora |
|---|---|---|
| Stemmi delle marche, loghi in metallo e smalto | `python3 Tools/stemmi.py [marca...]` | rilievo calcolato in 2D: 10 s l'uno, niente Blender |
| Loghi dei paesi | `blender -b -t 1 --python Tools/loghi_figure.py -- [--prova] [figura...]`, poi `python3 Tools/loghi_paesi.py [--prova <cartella>] [paese...]` | disegnini in 3D, lettere col rilievo 2D: 20 s l'uno |
| Insegne dei negozi | `blender -b -t 1 --python Tools/insegne_galatina.py -- <cartella> [--prova] [id...]` | pezzi veri in 3D e luce di Cycles: un minuto l'una, 10 s con `--prova` |

Perché due: Blender rende bene legno, marmo e neon grandi, ma sugli stemmi piccoli veniva plastica. Il rilievo 2D dà il cromo
satinato e lo smalto degli stemmi già nel gioco.

`Tools/insegne_blender.py` è la cassetta degli attrezzi (supporti, materiali, lettere, figure), `Tools/insegne_galatina.py` ha una funzione
per insegna, `Tools/insegne_installa.py` le mette nel gioco. Le 70 della sezione I di `PROMPT_GRAFICHE.md` sono tutte fatte: 5 con Nano
Banana, 65 qui. `Tools/insegne_paesi.py` (stesso uso) ha quelle degli altri paesi.
**Quali sono fatte**: `Docs/Salento/INSEGNE.md`, scritto da `Tools/insegne_elenco.py` guardando i file nel gioco (non si modifica a mano, si rifà da solo
quando si installa). `python3 Tools/insegne_elenco.py <paese> [n]` stampa i prossimi da fare, dal più in vista, con nome, motto e colori.
Negli altri paesi il gioco compone da solo un pannello con nome e icona, e un PNG con l'id del negozio vince su quello: farlo solo per
i locali in vista (110-150 KB l'uno, i negozi sono 2.700). Le catene (`CATENE` in `insegne_elenco.py`) si disegnano una volta sola: `insegne_installa.py` copia l'insegna in tutti i loro negozi. Se manca il soggetto, viene da nome, mestiere e motto in `negozi_<paese>.json`.

## Prima di disegnare

1. **Guarda quelli che ci sono già** in `Tools/grafiche_ia/marche/` o `Tools/grafiche_ia/insegne/` e mettili in un foglio accanto
   alla prova. "Non sono abbastanza simili" vuol dire simili a quelli: si giudica solo affiancandoli.
2. Il soggetto è già scritto in `Docs/Salento/PROMPT_GRAFICHE.md` (A marche, I insegne). Niente loghi veri né quasi veri.
3. Per l'insegna: l'id e l'epoca del negozio in `Tools/negozi_<paese>.json`. Materiale secondo il negozio: pasticceria storica legno
   e corsivo, gioielleria marmo e ottone, pizzeria neon, discount cassonetto di plastica.

## Che cosa fa la differenza

- **Cornice sottile** (circa il 4% della larghezza), a due gradini, con la gola scura in mezzo. Quella grossa e lucida sembra un giocattolo.
- **Metallo satinato**: riflette cielo chiaro in alto, terra scura in basso. Lo specchio perfetto sembra finto.
- **Smalto non uniforme**: più scuro contro la cornice, qualche crepa a zone, poco sporco. I neri sono grigi scuri (0,08), mai zero.
- **Ombra di contatto** sotto ogni lettera, oltre a quella portata: senza, le lettere galleggiano.
- **Lettere**: strette e robuste sugli stemmi (Oswald), mai il carattere di sistema. Corsivi: le lettere che si toccano vanno fuse
  (lo fa `Tools/lettere.py`), se no lo smusso le buca. Aste sottili: ingrossarle con `grasso`.
- **Scritte piccole** (sotto i 12 cm): piatte, scure e quasi senza smusso. In rilievo si impastano, e l'ottone sul marmo sparisce.
- **Figure**: una sagoma sola, riconoscibile a 40 px. Da [game-icons.net](https://game-icons.net) (CC BY 3.0, va citato l'autore) in
  `Tools/sorgenti/stemmi/` o `Tools/sorgenti/insegne/`, o fatta di pezzi come la spiga di Pegiò. Un animale disegnato a punti a mano viene sempre male.
- **Un materiale per ogni negozio**, come dice il prompt: se tutte hanno la stessa cornice il corso sembra una fiera. Supporti pronti:
  `cassonetto`, `fascia` (lamiera o intonaco), `tavola` (assi, anche col bordo irregolare), `pietra`, `lastra` (marmo), `maiolica`; oppure lettere sole sul muro (Madò).
- **Non solo targhe**: il primo giro di 54 era tutto «rettangolo con cornice, figura a sinistra, nome a destra, motto sotto» e l'utente ha chiesto più varietà. In un giro
  nuovo al massimo un terzo può avere quell'impianto. Le altre, ognuna una volta sola: **l'insegna è l'oggetto** (pesce, barca, pane, occhiali, tavola da surf, spicchio di
  formaggio), **una tecnica** (mosaico, neon tagliato attorno al nome, lamiera traforata con la luce dietro, scritta dipinta sul muro, lavagna, stoffa cucita, palette
  delle partenze, luminarie), **lettere sole** (una per piatto o per dado, ferro sul muro), o **a bandiera**. Prima di disegnare guarda in `anteprime/insegne.jpg` quali ci sono già.
- **Attrezzi per farlo**: `sagoma` (pannello di qualsiasi forma), `margine` (cornici e fondi che seguono la forma; `unione=True` fonde più pezzi), `lungo` + `lampadine`,
  `mosaico`, `testo(piega=arco(r))` e `pancia`, `legno`, `tubi`. Se una figura non esiste, un pesce o una barca si fanno con due curve (sopra e sotto), non a punti.
- **Quanto può essere alta**: il gioco tiene fissa la larghezza (3,2 m) e il centro a 3,1 m da terra; l'altezza segue l'immagine, `scena(tela=(3.2, h))` fino a 1,5. Sotto
  -0,55 c'è la tenda: resta vuoto. Se il muro del negozio è alto meno di 4 m, niente oltre 1,1. A bandiera: larga e alta al massimo 1 m, e il muro alto almeno 1,2 m più di 2,75.
- **Ottone su pietra chiara e oro su legno**: poco leggibili. Alle lettere va un `contorno` scuro di 5-7 mm, oppure la scritta si fa crema.
- **Aste sottili** (Playfair, Abril, Cinzel): `MAGRI` le ingrossa da solo. Senza, in rilievo si spezzano ("Galenica" diventava "Calenica").
- **La battuta sta nel nome**: disegnala (letti d'ottone, un cece nel piatto dei Digiuni, la lampadina fulminata di Elettrobuio). Due parole di altezza diversa sulla
  stessa riga si toccano o ballano: la p e la g che scendono spostano il centro, va corretta la y. Il pannello finisce a `w`/2 meno 5 cm: guarda che niente esca.
- **Rovinate dal sole**: `sporco` 0,1-0,35; `scrosta` solo sull'intonaco, e poco: a 0,4 si mangia le lettere.
- **Neon**: solo linee di mezzo delle lettere, vista "AgX", scena quasi buia. Con la vista normale il rosso diventa rosa piatto.

## Aggiungerne una

**Stemma**: una funzione in fondo a `Tools/stemmi.py` col nome della marca minuscolo e senza accenti (come lo cerca `Stemmi.Nome()`),
aggiunta a `STEMMI`. Ordine: `cornice` → `smalto` → `crepe`/`graffi` → figura con `pezzo` → scritta. Prima `--prova <cartella>`
(768 px, non tocca il gioco), poi senza. Il file nuovo in `Marche/` vuole il suo `.meta`: copia quello di `lata.png` e cambia il `guid`.

Copiare il file **non basta perché si veda**: serve un veicolo con quella `marca` in `veicoli.json` e la sua posizione in
`stemmi_veicoli.json` (`Tools/posa_stemmi.py -- <numero>`). Sulle moto va sul serbatoio, solo per i modelli elencati in `SERBATOIO`:
per una moto nuova guarda il modello di fianco, scegli `f` e `u` in mezzo al serbatoio e rilancia; lo script si ferma se esce dal bordo.

**Logo di un paese**: una funzione con `@logo` in `Tools/loghi_paesi.py`, col nome uguale all'id in `world.json` (o della frazione); soggetto nella sezione L
di `PROMPT_GRAFICHE.md`. Ordine: disegnini (`disegno`) → `corpo` (contorno scuro, spessore, base) → bordo → faccia delle lettere. Regole prese da quelli
già nel gioco: **comanda il nome**, tre quarti della larghezza; i disegnini sono alti poco più delle lettere e ci si appoggiano senza farsi coprire; un materiale del
posto per ogni paese, mai due uguali; lettere grasse (Lilita, Alfa Slab, Archivo Black, Titan) e materiale tranquillo, se no il nome non si legge (roccia e
scacchi vanno provati a 500 px). Un disegnino nuovo è una funzione in `loghi_figure.py`: pochi solidi semplici (`tornito`, `scatola`, `tubo`, `palla`), colori
pieni, le linee scure le mette Freestyle. Le tessere di mosaico (`tessere`) seguono da sole il contorno.

**Insegna**: una funzione in `Tools/insegne_galatina.py` o `Tools/insegne_paesi.py` con `@insegna("<id>")` sopra (`"<id>_bandiera"` per quelle che sporgono dal muro: tela
grande quanto il pannello, `bandiera(larghezza, altezza)`, senza staffa perché la fa il gioco; il muro deve avere almeno 3,1 m a
sinistra del centro del negozio). Lunghezze in metri, zero al centro.
Prima `--prova` di tutte insieme in un foglio, si correggono le deboli, poi le definitive in quattro gruppi con `-t 1`, in sottofondo.
Poi `python3 Tools/insegne_installa.py <cartella>`: le copia in `Tools/grafiche_ia/insegne/` (così vincono su quelle disegnate da
`genera_negozi.py`) e in `Resources/Salento/Insegne/`, col `.meta`. Non tocca quelle che ci sono già, a meno di scriverne l'id: se una è
fatta con Nano Banana, chiedi prima di sostituirla.

Nel `.meta` delle insegne `nPOTScale` deve stare a 0 (lo mette anche `LandmarkImport.cs`): il gioco prende altezza e larghezza dalla
texture, e portata a potenza di due un'insegna 1024×320 usciva schiacciata di un quinto.

## Prima di dire "fatto"

- Guarda il disegno **a grandezza di gioco** (stemma 40-60 px, insegna 250 px) oltre che grande, su un fondo grigio e non bianco.
- Manda all'utente un'immagine sola con le nuove accanto a quelle già nel gioco.
- Carattere nuovo: in `Tools/caratteri/` col suo `-OFL.txt`. Figura nuova: riga in `Tools/sorgenti/stemmi/LEGGIMI.md` o
  `Tools/sorgenti/insegne/LEGGIMI.md` e, se l'autore è nuovo, in `CREDITI.md`.
- Una marca nuova o rinominata: `Tools/grafiche_ia/prompt_grafiche.py`, poi rilancialo (riscrive il `.json` e il `.md`).
- Librerie: `pip install numpy pillow scipy` per gli stemmi; per le insegne anche `fonttools shapely uharfbuzz scikit-image`.
