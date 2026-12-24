# Fare insegne tutte diverse (il metodo)

Nato quando l'utente, davanti a 54 insegne pulite e leggibili, ha detto due volte «ci vorrebbe più varietà di stile». Erano tutte lo stesso
disegno: rettangolo con cornice, figura a sinistra, nome a destra, motto sotto. Cambiare colori, legno e caratteri **non conta**: da lontano si
vede la sagoma. La varietà si decide prima di disegnare, scegliendo **che cosa è** l'insegna.

## 0. Prima il nome: semplice, e deve voler dire qualcosa

Regole dell'utente, dalle sue correzioni:

- **Cognomi, nomi di persona e marche si storpiano** di una lettera: Moscara → Moscarda, Nils → Nirs, Leonardo → Leonaldo.
- **Il dialetto va bene**: Maggio → Maggiu, Salento → Salentu, da Mimmo → da Mimmu.
- **Le parole comuni si scrivono giuste**: «La Penisora», «Il Gerato», «Della Sdazione» sembrano errori. Se il nome ce l'hanno in tanti si tiene com'è (Bar della Stazione, La Lampara,
  Caffè della Libertà). Se invece è particolare, e quindi riconoscibile, si cambia una parola con un'altra vera e vicina: La Tipografia → La Stamperia, Fontana Greca → Pozzo Greco, Take Off → Decollo.
- **Niente battute al posto del nome.** Provate (Pescheria Aprile, Scarpe Diem, Bar del Treno Perso, Gozzoviglia) e bocciate. La fantasia va nel disegno, non nel nome.
- Una parola rara ma vera non è un errore: «porticciuolo» esiste. Nel dubbio si cerca sul vocabolario prima di cambiarla.

- I nomi con `ispirato_a` ma **senza** `"fonte": "overture"` in `Tools/negozi_<paese>.json` li ha fatti un programma (`negozi_auto.py`). Quelli dei paesi che ci sono già sono stati riletti tutti;
  in un paese nuovo vanno riletti subito, uno per uno: lettere scambiate nelle parole, e articoli sbagliati («Il Scoglio», «La Zuccherino Vita»).
- Si cambia in due file: `titolo`, `nome`, `motto` in `Tools/negozi_<paese>.json` e `name`, `signNome`, `signTitolo`, `signMotto` in `Resources/Salento/negozi.json`.
  **L'`id` non si tocca**: è il nome del file dell'insegna, e nessuno lo legge.
- Tanti nomi da cambiare insieme: prima se ne mostrano all'utente cinque o sei, poi si fa il resto.

## 1. Scegliere l'idea: una riga per negozio, prima di scrivere codice

Scrivi l'elenco dei negozi del giro e accanto a ognuno una riga: «che oggetto è» oppure «con che tecnica è fatta». Poi rileggi l'elenco in colonna:

- la stessa idea compare **una volta sola** in tutto il gioco (guarda `Docs/Salento/anteprime/insegne.jpg` e la tabella sotto);
- al massimo **un terzo** può essere una targa rettangolare, e sono quelle dove è giusto: lapide di marmo, targa di via, maiolica;
- due insegne dello stesso paese, o dello stesso mestiere, non hanno la stessa sagoma: se il primo panificio è un filone, il secondo è la pala del forno;
- «una lettera per oggetto» (panni, palle di Natale, casette) funziona solo con nomi corti, e non più di uno su otto.

Da dove viene l'idea, in quest'ordine:

1. **Il nome preso alla lettera.** Lungimirante è un cannocchiale, Positano il bucato sul filo, Dafni senza Cloe due cornici di cui una vuota, Natare le palle di Natale.
   Se il nome ha una battuta, la battuta è il disegno (Pesce Fresco da Amletu: è rimasta la lisca, con la corona).
2. **L'attrezzo del mestiere**, enorme: mannaia, pala del forno, gruccia, padella, brugola.
3. **Quello che vende**: pasticciotto, cono, sigaro, scarpa, pinsa.
4. **Un posto**: castello, tempio, portico, bocca del forno, dune.
5. **Una tecnica**, se il nome non dice niente: vedi la tabella.

| Famiglia | Già fatte (non rifarle uguali) |
|---|---|
| L'insegna è l'oggetto | pesce spada, sgombro, lisca, gozzo, filone, pinsa, pasticciotto, ghiacciolo, cono, formaggio-casa, occhiali, cannocchiale, bottiglia col messaggio, botte, mannaia, padella, pala del forno, calderone, sigaro, scarpa, gruccia, testiera del letto, sottomarino, musicassetta, tavola da surf, smeraldo, cappello, fioriera |
| Una scena | treno e vagone, cammello sulle dune, onde di legno, sole a raggiera, vite con le radici, rete da pesca, bandiera al vento, vela sul pennone |
| Un edificio | castello, tempio, portico, bocca del forno, casette giocattolo |
| Una lettera per oggetto | dadi esagonali, piatti di ceramica, panni stesi, palle di Natale, ciondoli, casette, blocchetti da stampa, cocci di vaso |
| Lettere sole sul muro | Kòriandolo, Vossignoria, Petalo (la O è il fiore), Saromi (la O è un occhio), Molo63 (le O sono salvagenti), Palmieli, Magrio col metro da sarta |
| Una tecnica | luminarie, neon tagliato attorno al nome, mosaico, led a punti, palette delle partenze, lavagna, etichetta di stoffa, giornale, carta nautica, manifesto scrostato, lamiera traforata, freccia con le lampadine, stuoia di canne |
| A bandiera (sporge dal muro) | barba, accendino, paletta del capostazione, scudo coi leoni, lampara, stemma, padella |

Ancora libere: ombrellone, chitarra, libro aperto, valigia, ruota di bicicletta, forbici, caffettiera, ventaglio, vassoio, cassetta della posta, chiave,
cassapanca, cornice di specchio, bersaglio, dado da gioco, tamburello, ruota del mulino, tenda da circo, vetrata colorata, targa smaltata bombata, insegna
di latta pubblicitaria, biglietto del cinema, etichetta di vino.

## 2. Le misure del gioco

- Larghezza fissa **3,2 m**, centro a 3,1 m da terra; l'altezza segue l'immagine. `scena(tela=(3.2, h))`: h da 1,0 a 1,5.
- Sotto **-0,55** c'è la tenda: resta vuoto. In alto fino a +0,72.
- Muro sotto i 4 m: h al massimo 1,1. A bandiera: 0,9 × 1,0 m al massimo, muro libero 3,1 m a sinistra e alto 4 m. Lo dice
  `python3 Tools/insegne_prove.py muri <id...>`.
- **Il nome è la cosa più grossa**: lettere alte almeno 0,25 m (0,20 se sono due righe). L'oggetto deve essere lungo e basso apposta per farcelo stare:
  si corica (cono, bottiglia, cannocchiale, sigaro) invece di rimpicciolire la scritta.
- **Il motto è quello di `negozi_<paese>.json`**, alto 0,08-0,11 m. Se sull'oggetto non c'è posto va su una tavoletta o una pillola sotto (`rett(w, .17, .085)`).
- Lettere senza fondo: il muro può essere bianco, giallo o rosa. Colore scuro o molto pieno, stile `"scatola"`, oppure `contorno` crema di 26-34 mm.

## 3. Costruire la sagoma

| Che cosa serve | Attrezzo |
|---|---|
| Forma morbida (scarpa, pala, sigaro, testa di pesce) | `curva([punti])`: passa per tutti i punti, ne bastano 8-18. Aperta con `curva(p, False)` (rami, lische) |
| Forma con una formula (vela, botte, bandiera) | bordo di sopra e di sotto con la stessa funzione: `[(x, f(x)) ...] + [(x, g(x)) ...][::-1]` |
| Pannello di qualsiasi forma con cornice e filetto | `sagoma(anelli, colore, bordo, filo)`, che dà anche la quota `z` per le scritte |
| Unire, allargare, stringere, mordere | `margine(anelli, metri, tondo, unione=True, meno=[...])`; `tondo` 0,01-0,03 toglie le punte |
| Lampadine, perle, borchie, acini | `lampadine(punti, materiale, z, raggio)`; punti a passo costante con `lungo(sagoma, passo)` |
| Tubi, corde, manici, neon | `tubi([linee], materiale, z, raggio)`; per assottigliare un ramo un tubo per tratto |
| Scritta che segue un'onda o un arco | `testo(..., piega=lambda x, y: (x, y + onda(x)))`, `arco(r)`, `pancia(mezza, k)` |
| Una lettera per oggetto | `lettere(testo=c, font=..., larg=..., alt=...)` + `pezzo`, dentro un `for` |
| Mosaico, fiori, onde | `mosaico`, `fiore`, `onde` |
| Caso ripetibile (codette, crepe, mattoni) | `random.Random(numero)`, mai `random` da solo: l'insegna deve venire uguale ogni volta |

- Una costa o un confine si fanno dalle coordinate vere (longitudine × 0,737), non a occhio: la «penisola» a occhio sembrava un fagiolo.
- Le figure di game-icons vanno bene come **particolare** (il cammello, la corona), non come soggetto accanto al nome: è lì che si torna alla targa.
  Se dentro la figura si vede il muro, dare `fondo`.
- Tre piani di profondità bastano: dietro (z negativa o zero), corpo, scritte. L'ombra portata fa il resto.

## 4. Gli errori che ricapitano

| Si vede | Perché | Rimedio |
|---|---|---|
| Chiazze **nere** dove due pezzi si toccano | due forme alla stessa quota si sovrappongono | una quota diversa per ognuna: `z + .0025 * i` |
| Un pezzo o una scritta **non c'è** | sta dentro il corpo | la cima di `forma` è `z + alto + 2 * smusso`: la scritta parte 0,5-1 mm sopra |
| Spigoli che **schizzano** | smusso più largo della punta | `margine(sagoma, 0, tondo)` prima, o smusso più piccolo; lo trova `schegge` |
| Pezzo tagliato al bordo | `curva` esce dai punti dati, fino al 10% | tenersi a ±1,45, o aggiungere un punto sul lato dritto |
| Metallo **nero** in un punto piccolo | riflette il vuoto | metallo 0,2-0,3 invece di 1 |
| Scritta mangiata dalla vernice scrostata | `scrosta` sulle lettere | `scrosta` solo sul fondo |
| Parole attaccate | una lettera per oggetto senza stacco | 8-10 cm fra una parola e l'altra, con dentro qualcosa (alberelli, stelle) |

## 5. Il giro completo

```bash
python3 Tools/insegne_elenco.py <paese> 6                                   # che cosa conviene fare
python3 Tools/insegne_prove.py muri <id...>                                 # quanto può essere alta, se può sporgere
#   scrivi le funzioni in Tools/insegne_paesi.py, tutte quelle del giro insieme
python3 Tools/insegne_prove.py disegna <scratchpad>/prova --prova <id...>   # 10 s l'una: guarda foglio.png TUTTO INSIEME
#   correggi, e rifai solo quelle corrette, finché il foglio non ha difetti
python3 Tools/insegne_prove.py schegge <id...>                              # deve dire "nessuna scheggia"
python3 Tools/insegne_prove.py disegna <scratchpad>/finali <id...>          # in sottofondo: 15-30 s l'una con quattro gruppi
python3 Tools/insegne_prove.py foglio <scratchpad>/finali <file.png> --piccole <id...>   # il nome si legge a 250 px?
python3 Tools/insegne_installa.py <scratchpad>/finali <id...>               # con gli id sostituisce anche quelle che ci sono già
```

- Il foglio si guarda **due volte**: una per i difetti, una a occhi socchiusi per la varietà. Se due vicine hanno la stessa sagoma, una si rifà.
- Un'insegna che diventa a bandiera cambia nome (`<id>_bandiera`): il vecchio `<id>.png` lo toglie da solo `insegne_installa.py`.
- Una figura nuova va in `Tools/sorgenti/insegne/LEGGIMI.md`; una che nessuno usa più si toglie.
- Alla fine aggiorna la tabella delle idee già usate qui sopra.
- All'utente si manda il foglio **senza gli id**, prima e dopo se sono rifatte, e si dice che nel gioco non si sono ancora viste.
