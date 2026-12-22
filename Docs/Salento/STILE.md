# Stile grafico di Salento Stories

Deciso dall'utente a dicembre 2026. Vale per modelli, texture, mondo ed effetti.

## Stile PS2, misure vere

- **Stile PS2**, alla GTA San Andreas. Quando l'utente dice "psx" intende questo, non la PS1.
  - Immagine a 720 righe, morbida e con i bordi lisciati: `Core/PsxLook.cs` più `Resources/Salento/PsxPost.shader`. Fino al 22/12/2026 erano 480 righe senza lisciatura: l'utente ha chiesto un filtro più leggero.
  - Texture piccole (128–256 px) ma filtrate, non a pixel netti.
  - Niente PBR, niente vertici che tremolano, niente dithering forte. Il 240p della PS1 è stato provato e scartato perché troppo basso.
- **Dimensioni reali**. Altezze degli edifici, casa per casa, dalla Carta Tecnica della Regione Puglia, larghezze di strade e marciapiedi, piani da 4,3 m nelle case storiche e 3,3 m in quelle recenti. Lo stile cambia il look, mai le misure.
- **Dettaglio**: chiese e monumenti restano ricchi di forme e ornamenti, ma con pochi poligoni per pezzo e texture in stile PS2.
- **Cielo** (22/12/2026): azzurro con nuvole bianche morbide, disegnate da noi (`Tools/genera_cielo.py`), niente foto. In basso ha sempre il colore della nebbia, così il paese lontano ci sfuma dentro: se si cambia uno si cambia l'altro. Il giro d'orizzonte è l'unica texture grande del mondo (2048 × 256), perché copre 360 gradi.
- **Prima le meccaniche**: il gioco deve avere tante cose da fare. Come lista di idee c'è [raduacg/game-mechanics-optimizations](https://github.com/raduacg/game-mechanics-optimizations), con licenza MIT, ma è solo una lista e non ha codice.

## Due tipi di edificio, due regole diverse

| | Palazzi e monumenti storici | Case comuni (centro storico e case recenti) |
|---|---|---|
| Esempi | Chiese, Palazzo Mezio, Palazzo Mongiò-Vernaleone, Castello Castriota Scanderbeg, porte (Luce, Nuova, Cappuccini), Monumento ai Caduti | Tutte le altre case generate da OSM e DBT |
| Quanto simili al vero | **Molto simili a quell'edificio preciso** | Devono "sembrare Galatina", non una casa precisa |
| Fonte della texture | **Pietra generata, niente foto incollate** (deciso a dicembre 2026): rilievi, statue, stemmi e cornici si modellano. Le foto vere dell'edificio (Wikimedia Commons, Mapillary, foto dell'utente) servono solo come riferimento per misure e colori | Texture di tipo (`facciate.json`, stili s1-s9 e r1-r6): foto vere di case qualsiasi del paese, oppure immagini generate dall'utente |
| IA generativa | **Mai per inventare la facciata** | Ammessa |
| Lavorazione | Misure prese dalle foto e dalla sagoma OSM, dettagli modellati in geometria semplificata (vedi `gallipoli_fontana_greca`). I monumenti già fatti con la foto in facciata restano finché non si rifanno | Ritaglio di 2 campate, ripetibile in orizzontale, ridotta a 256 px |

### Formato delle texture di tipo (case comuni)
- **Piano terra** `facciata_pt_<id>`: 2 campate (circa 7,6 m) per un piano, proporzione 2:1. Al centro di ogni campata, cioè a u = 0,25 e 0,75, c'è il portone, la serranda o la finestra, perché lì il gioco mette i portoni 3D.
- **Piani sopra** `facciata_<id>`: 2 campate per 4 piani (dal basso: piano nobile, due piani normali, ultimo piano), proporzione 1:2.
- **Difetti**: crepe, intonaco caduto, vernice sfogliata e macchie non si disegnano nella facciata, perché si ripeterebbero su tutte le case. Li sparge a caso lo shader `Salento/Facciata` dal foglio `muro_difetti`. Il canale alfa della facciata dice dove può: 1 intonaco, 0,5 pietra a vista, 0 finestre, porte e cornici. Quanti, lo dice `rovina` (0-1) di ogni stile in `facciate.json`.
- Le immagini devono essere **frontali**, senza cielo, strada o auto. Il bordo sinistro deve continuare nel destro, quindi niente spigoli o pluviali sui lati. La luce va diffusa, senza ombre forti.

## Asset esterni
- Si usano solo asset **CC0** o con licenza che permette di metterli nel repo. "Characters PSX" di Elbolilloduro vieta la ridistribuzione: non va messo nel repo.
- Gli asset "PSX" di itch.io sono più poveri della PS2: si usano solo come base, con giudizio.
