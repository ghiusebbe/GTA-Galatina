# Chiesa di San Sebastiano (e San Rocco) a Galatone: fonti

La chiesa dell'ex convento dei Domenicani, in Via Convento accanto al municipio: in paese la chiamano "Sant'Antonio". Ricetta: `Modelli/galatone_san_sebastiano.py`, rilievi in `Modelli/galatone_san_sebastiano_figure.py`.

## Posizione
- In OpenStreetMap è un edificio con la sua pianta. Il punto del luogo sta 5 m dietro la facciata, che guarda a nord-ovest: `heading` 123,4. Controllata sulla foto aerea (Regione Puglia - SIT Puglia): il contorno sta sul tetto e il cortile dietro il muro bianco cade dove si vede nella foto.
- Il luogo ha `terrenoVero`: il terreno resta quello del paese (`terreno.json`). Dopo `genera_rilievo.py` si controlla con `python3 Tools/terreno_modello.py galatone_san_sebastiano --controlla`.
- `clearArea` comprende anche il corpo dietro il muro bianco e il cortile: fra le case della mappa lì c'era un buco. Le due case vicine restano intere (il loro centro è fuori).

## Foto (solo guardate e misurate, non sono nel progetto né sul modello)
- [nelsalento.com, "Galatone, chiesa di SS. Sebastiano e Rocco"](https://www.nelsalento.com/wp-content/uploads/2022/01/galatone_chiesa_di_ss_sebastiano_e_rocco.jpg): dallo slargo, intera, col muro bianco e il palazzo accanto (`v1`).
- [museionline.info, "Chiesa di San Sebastiano e San Rocco"](https://museionline.info/tipologie-museo/chiesa-di-san-sebastiano-e-san-rocco-galatone): l'ordine alto dal basso (`v2`). Dalla stessa pagina: chiesa del 1500 voluta da Giovanni Granai Castriota, veste barocca del 1712 di Mauro Capozza e Angelo Di Giovanni.
- [ilsonline.it, "Galatone"](https://www.ilsonline.it/galatone/2.html): foto piccola del portale (`v3`).

## Misurato
- Le tre macchine sono ricostruite insieme (`misure.json`): scarto medio 1,4 pixel. La scala viene dalla larghezza della facciata sulla mappa (13 m); le altezze anche dalla gronda della Carta Tecnica (16 m).
- La facciata è uno schermo più alto della navata: il cornicione arriva a 19 m, i vasi a 24 m, la navata si ferma a 16 m (si vede dallo spigolo sinistro).
- I due ordini di lesene, le due cornici, le quattro nicchie, il finestrone con la tettoia centinata e la transenna a fori, il frontone, il portale con la lapide, i gradini e i leoni.
- Il muro bianco a destra: la sua cornice si vede in due foto, che incrociate danno lo stesso piano. Tocca la facciata a 5,84 m dall'asse e ne copre lo spigolo destro.

## Stimato, da correggere se arrivano altre foto
- **Fianchi, retro e tetto**: nessuna foto. Muri lisci con lesene a passo regolare su Via Convento, senza finestre; sul tetto le due volte più alte e il corpetto che si vedono sulla foto aerea.
- **Corpo dietro il muro bianco e cortile**: posizione dalla foto aerea, altezze a senso, nessuna finestra.
- **Profondità** di cornici, rilievi e nicchie: dalle ombre e dallo scorcio delle foto.
- **Rilievi**: fogliami, scudi e grottesche seguono il disegno d'insieme, le figure dentro sono consumate e semplificate; non vanno prese per araldica. La statuetta è una figura generica di San Sebastiano.

## Semplificato o cambiato apposta
- Il muro bianco è lungo 4,7 m invece di circa 5,7: sulla mappa il palazzo accanto comincia prima. Arco, finestra e balconcino sono stretti in proporzione, le altezze sono quelle vere.
- Il palazzo accanto resta la casa del gioco, alta 11 m (dal vero di più).
- La lapide è liscia: la scritta non si legge in nessuna foto.
- Cartello turistico, bacheca, cestino, bandiere e addobbo sulla porta non ci sono.
