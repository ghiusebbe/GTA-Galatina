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
| Insegne dei negozi | `blender -b --python Tools/insegne_blender.py -- <cartella> [id...]` | pezzi veri in 3D e luce di Cycles: circa mezzo minuto l'una |

Perché due: Blender rende bene legno, marmo e neon grandi, ma sugli stemmi piccoli veniva plastica. Il rilievo 2D dà il cromo
satinato e lo smalto degli stemmi già nel gioco.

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
  `Tools/sorgenti/stemmi/`, o fatta di pezzi come la spiga di Pegiò. Un animale disegnato a punti a mano viene sempre male.
- **Neon**: solo linee di mezzo delle lettere, vista "AgX", scena quasi buia. Con la vista normale il rosso diventa rosa piatto.

## Aggiungerne una

**Stemma**: una funzione in fondo a `Tools/stemmi.py` col nome della marca minuscolo e senza accenti (come lo cerca `Stemmi.Nome()`),
aggiunta a `STEMMI`. Ordine: `cornice` → `smalto` → `crepe`/`graffi` → figura con `pezzo` → scritta. Prima `--prova <cartella>`
(768 px, non tocca il gioco), poi senza. Il file nuovo in `Marche/` vuole il suo `.meta`: copia quello di `lata.png` e cambia il `guid`.

Copiare il file **non basta perché si veda**: serve un veicolo con quella `marca` in `veicoli.json` e la sua posizione in
`stemmi_veicoli.json` (`Tools/posa_stemmi.py -- <numero>`). Sulle moto va sul serbatoio, solo per i modelli elencati in `SERBATOIO`:
per una moto nuova guarda il modello di fianco, scegli `f` e `u` in mezzo al serbatoio e rilancia; lo script si ferma se esce dal bordo.

**Insegna**: una funzione in fondo a `Tools/insegne_blender.py` con l'id del negozio, aggiunta a `INSEGNE`. Il risultato (1024×320
trasparente) va in `Tools/grafiche_ia/insegne/` e in `Assets/Salento/Resources/Salento/Insegne/`: lì vince su quella degli script.
Se al suo posto ce n'è già una fatta con Nano Banana, chiedi prima di sostituirla.

## Prima di dire "fatto"

- Guarda il disegno **a grandezza di gioco** (stemma 40-60 px, insegna 250 px) oltre che grande, su un fondo grigio e non bianco.
- Manda all'utente un'immagine sola con le nuove accanto a quelle già nel gioco.
- Carattere nuovo: in `Tools/caratteri/` col suo `-OFL.txt`. Figura nuova: riga in `Tools/sorgenti/stemmi/LEGGIMI.md` e in `CREDITI.md`.
- Una marca nuova o rinominata: `Tools/grafiche_ia/prompt_grafiche.py`, poi rilancialo (riscrive il `.json` e il `.md`).
- Librerie: `pip install numpy pillow scipy` per gli stemmi; per le insegne anche `fonttools shapely uharfbuzz scikit-image`.
