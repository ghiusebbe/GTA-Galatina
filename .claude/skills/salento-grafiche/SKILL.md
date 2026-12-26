---
name: salento-grafiche
description: Disegnare per Salento Stories insegne di negozi realistiche (legno, lamiera, cassonetto, neon, cuoio, pietra...), stemmi delle marche di auto, loghi e scritte direttamente con Claude, senza Nano Banana né altri generatori di immagini - script che danno rilievo, cromo, smalto, legno, marmo, ottone e neon, controllo a grandezza vera e installazione nel gioco. Usala quando l'utente chiede un'insegna, un logo, uno stemma, una targa di negozio o "le copertine", quando dice che una grafica è brutta, piatta, finta, non somiglia alle altre o che ci vuole più varietà, o quando nasce una marca nuova. Per i prompt da dare a Nano Banana c'è Docs/Salento/PROMPT_GRAFICHE.md.
---

# Insegne, stemmi e loghi fatti qui

Claude non genera immagini: qui le **costruisce**. Ogni pezzo (cornice, lettera, figura) è una sagoma pulita a cui si dà spessore,
materiale e luce. Un disegno piatto (SVG, sfumature a mano) l'utente l'ha bocciato: accanto a quelli di Nano Banana si vede subito.

| Cosa | Script | Come lavora |
|---|---|---|
| Stemmi delle marche, loghi in metallo e smalto | `python3 Tools/stemmi.py [marca...]` | rilievo calcolato in 2D: 10 s l'uno, niente Blender |
| Loghi dei paesi | `blender -b -t 1 --python Tools/loghi_figure.py -- [--prova] [figura...]`, poi `python3 Tools/loghi_paesi.py [--prova <cartella>] [paese...]` | disegnini in 3D, lettere col rilievo 2D: 20 s l'uno |
| Loghi delle radio | `python3 Tools/stemmi_radio.py [--prova <cartella>]` | come gli stemmi, tondi e in smalto; quelli che ci sono sono provvisori |
| **Insegne dei negozi, metodo di adesso** | `python3 Tools/insegne_prove.py disegna <cartella> [--prova] <id...>`, funzioni in `Tools/insegne_vere.py` | insegne come le farebbe un artigiano, con materiali fotografati e luce di Cycles: leggi **`insegne-vere.md`** prima di cominciare |
| Insegne di prima (oggetti e scene in rilievo) | stesso comando, funzioni in `insegne_galatina.py` e `insegne_paesi.py` | restano nel gioco e si correggono lì; quelle nuove non si fanno più così |

Perché due: Blender rende bene legno, marmo e neon grandi, ma sugli stemmi piccoli veniva plastica. Il rilievo 2D dà il cromo
satinato e lo smalto degli stemmi già nel gioco.

`Tools/insegne_blender.py` è la cassetta degli attrezzi (supporti, materiali, lettere, figure), `Tools/insegne_galatina.py` ha una funzione
per insegna, `Tools/insegne_prove.py` disegna in parallelo e controlla (foglio, schegge, muri), `Tools/insegne_installa.py` le mette nel gioco. Le 71 di Galatina sono tutte fatte: 6 con Nano
Banana (non si toccano), 65 qui, a dicembre 2026 rifatte come oggetti: le descrizioni della sezione I di `PROMPT_GRAFICHE.md` sono quelle vecchie, a targa. `Tools/insegne_paesi.py` (stesso uso) ha quelle degli altri paesi.
**Quali sono fatte**: `Docs/Salento/INSEGNE.md`, scritto da `Tools/insegne_elenco.py` guardando i file nel gioco (non si modifica a mano, si rifà da solo
quando si installa). `python3 Tools/insegne_elenco.py <paese> [n]` stampa i prossimi da fare, dal più in vista, con nome, motto e colori.
Negli altri paesi il gioco compone da solo un pannello con nome e icona, e un PNG con l'id del negozio vince su quello: farlo solo per
i locali in vista (110-150 KB l'uno, i negozi sono 2.700). **Prima le catene** (`Tools/sorgenti/insegne/catene.json`, sedi contate in `INSEGNE.md`): si disegnano una volta sola e `insegne_installa.py` copia l'insegna in tutti i loro negozi. Se manca il soggetto, viene da nome, mestiere e motto in `negozi_<paese>.json`.

## Prima di disegnare

1. **Guarda quelli che ci sono già** in `Tools/grafiche_ia/marche/` o `Tools/grafiche_ia/insegne/` e mettili in un foglio accanto
   alla prova. "Non sono abbastanza simili" vuol dire simili a quelli: si giudica solo affiancandoli.
2. Per le marche il soggetto è già scritto in `Docs/Salento/PROMPT_GRAFICHE.md` (sezione A); per le insegne si inventa (`insegne-varieta.md`). Niente loghi veri né quasi veri.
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
- **Nomi semplici**: si storpiano solo cognomi e marche (Moscara → Moscarda), il dialetto va bene (Maggiu), le parole comuni si scrivono giuste (La Penisola, non «La Penisora») e
  niente battute al posto del nome. Si rileggono prima di disegnare: regole in `insegne-varieta.md`.
- **Varietà: prima si decide che cosa è l'insegna, poi si disegna.** Un pesce, una bottiglia, un filo di panni, un mosaico: non un altro rettangolo con la figura
  a sinistra e il nome a destra (l'utente l'ha chiesto due volte). Targhe al massimo una su tre. Come trovare l'idea, quali sono già usate, attrezzi, misure ed errori
  tipici: **`insegne-varieta.md`** in questa cartella, da leggere prima di ogni giro di insegne.
- **Ottone su pietra chiara e oro su legno**: poco leggibili. Alle lettere va un `contorno` scuro di 5-7 mm, oppure la scritta si fa crema.
- **Aste sottili** (Playfair, Abril, Cinzel): `MAGRI` le ingrossa da solo. Senza, in rilievo si spezzano ("Galenica" diventava "Calenica").
- **La battuta sta nel nome**: disegnala (la testiera di Sogni d'Ottone, il menù cancellato dei Digiuni, il cartello a led mezzo spento di Elettrobuio). Due parole di altezza diversa sulla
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
Il quad non ha fianchi lisci: il suo sta sul pannello davanti (`MUSO`).

**Logo di un paese**: una funzione con `@logo` in `Tools/loghi_paesi.py`, col nome uguale all'id in `world.json` (o della frazione); soggetto nella sezione L
di `PROMPT_GRAFICHE.md`. Ordine: disegnini (`disegno`) → `corpo` (contorno scuro, spessore, base) → bordo → faccia delle lettere. Regole prese da quelli
già nel gioco: **comanda il nome**, tre quarti della larghezza; i disegnini sono alti poco più delle lettere e ci si appoggiano senza farsi coprire; un materiale del
posto per ogni paese, mai due uguali; lettere grasse (Lilita, Alfa Slab, Archivo Black, Titan) e materiale tranquillo, se no il nome non si legge (roccia e
scacchi vanno provati a 500 px). Un disegnino nuovo è una funzione in `loghi_figure.py`: pochi solidi semplici (`tornito`, `scatola`, `tubo`, `palla`), colori
pieni, le linee scure le mette Freestyle. Le tessere di mosaico (`tessere`) seguono da sole il contorno.

**Insegna**: nuova in `Tools/insegne_vere.py` (vedi `insegne-vere.md`); quelle di prima in `Tools/insegne_galatina.py` o `Tools/insegne_paesi.py`. Una funzione con `@insegna("<id>")` sopra (`"<id>_bandiera"` per quelle che sporgono dal muro: tela
grande quanto il pannello, `bandiera(larghezza, altezza)`, senza staffa perché la fa il gioco; il muro deve avere almeno 3,1 m a
sinistra del centro del negozio). Lunghezze in metri, zero al centro.
Prima `python3 Tools/insegne_prove.py disegna <cartella> --prova <id...>`, che le mette tutte in un foglio; si correggono le deboli, `schegge`, poi le definitive in
sottofondo (stesso comando senza `--prova`). Poi `python3 Tools/insegne_installa.py <cartella>`: le copia in `Tools/grafiche_ia/insegne/` (così vincono su quelle disegnate da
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
