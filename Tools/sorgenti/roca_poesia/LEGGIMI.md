# Grotta della Poesia e Torre di Roca Vecchia (Melendugno) — fonti

Due luoghi e due modelli: `roca_poesia` (il promontorio con la vasca, la Poesia Piccola, la Madonna) e `roca_torre` (l'isolotto con la torre del 1568).
Ricette: `Modelli/roca_poesia.py` e `Modelli/roca_torre.py`; la roccia la scava `Modelli/roccia.py`.

## Posizione
- Vasca vera: 40.28586, 18.42963. Fuori dai paesi la mappa è accorciata, quindi il promontorio in misure vere non entra nella costa del gioco: sporge in mare
  dalla punta che c'è lì. Il centro della vasca sta 66 m a est e 26 m a nord del punto della mappa; il punto del luogo è a terra (`offset`).
- Dentro la vasca c'è il mare del gioco: si nuota, ci si tuffa e si esce dal canale senza codice apposta. Il gioco lo permette solo perché lì, per la mappa, è mare.
- La torre vera è a 320 m verso nord-nord-ovest; nel gioco sta nella stessa direzione a 200 m, su un isolotto staccato da terra come il vero (canale di 17 m, il vero 8).
- `terrenoVero` con una `spianata` di pochi centimetri lascia il terreno com'è. Le due ricette leggono `rilievo.bytes`: se cambia il rilievo lì attorno, vanno
  rilanciate. `scavo` apre il terreno sotto la Poesia Piccola.

## Dati
- `carta.json`: costa, orli, curve di livello e viottoli della Carta Tecnica 1:5.000 (foglio 513104), in metri dal centro della vasca. Regione Puglia - SIT Puglia.
- Ortofoto della Regione Puglia 2016, 2019, 2022: erba, roccia nuda, sterrato, muretto ovale, vasche della cava accanto alla torre.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Che cos'è | Da dove | Licenza |
|---|---|---|
| vasca da sud e da nord, scaletta, volte, massi | [Wikimedia Commons, "Grotta della Poesia"](https://commons.wikimedia.org/wiki/Category:Grotta_della_Poesia) | vedi le singole pagine |
| torre da ponente, da levante e dalla grotta; statua della Madonna | [Wikimedia Commons, "Torre di Roca Vecchia"](https://commons.wikimedia.org/wiki/Category:Torre_di_Roca_Vecchia_(Melendugno)) | vedi le singole pagine |

Misure e storia: [Wikipedia, Roca Vecchia](https://it.wikipedia.org/wiki/Roca_Vecchia) (vasca di circa 30 x 18 m, la piccola 15 x 9, torre del 1568),
[showcaves.com](https://showcaves.com/english/it/karst/Poesia.html), [FAI](https://fondoambiente.it/luoghi/grotta-della-poesia) (tuffi da circa 4 m).

## Misurato
- Coste, orlo della vasca, scalino fra la piattaforma e il pianoro, quote del terreno, pianta della torre, contorno dell'isolotto: dalla carta.

## Stimato
- Dalle foto: profondità e altezza delle volte, scaletta (16 gradini), massi, altezza della torre (8,6 m), stanza a volta e crolli, statua (2,8 m) e piedistallo.
- Fondo a circa -2,8 m; canale a nuoto largo 5 m, col soffitto a più di un metro dall'acqua per tenere la testa fuori.
- Inventato: l'ultimo tratto della costa di levante a sud (la vera continua, nel gioco no), la frana di sassi con cui si risale dalla Poesia Piccola.
- Le incisioni messapiche dentro la Poesia Piccola non ci sono: non si copiano dalle foto.
