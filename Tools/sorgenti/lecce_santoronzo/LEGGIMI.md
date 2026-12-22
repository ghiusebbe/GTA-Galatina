# Colonna di Sant'Oronzo (Lecce) — fonti

Colonna romana (rocchi antichi, da Brindisi) su piedistallo del Seicento, in Piazza Sant'Oronzo. Il modello è com'è **oggi**: dopo il
restauro del 2021 e con la copia in bronzo della statua, in cima dal 13 aprile 2024 (l'originale del 1739, legno e rame, è al coperto).

## Posizione
Il punto in `world.json` non è cambiato: sulle ortofoto 2016 e 2023 la base cade a 1-2 m, dentro l'errore. Piedistallo allineato ai
punti cardinali (scarto entro 3 gradi). La statua guarda a nord-est, sulla diagonale del piedistallo.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello, nessuna ha una licenza libera: **non** ripubblicarle)
| Nome in `misure.json` | File | Da dove |
|---|---|---|
| intera | fl | flickr, Marie-Hélène Cingal, aprile 2011, `flickr.com/photos/24271543@N03/5698440455` |
| dal_basso, statua | way3, stat | `waymarking.com/waymarks/WMRCNH_Colonna_di_SantOronzo_Lecce_Italy` |
| cornice | qpc | Quotidiano di Puglia, restauro del 2021, foto Roberto Carlucci (`lecce_colonna_sant_oronzo-6131009.html`) |
| piazza | mitur | `italia.it/it/puglia/lecce/piazza-sant-oronzo` |
| sedile | sed | `lavecchiaosteriatotu.it/santoronzo-torna-nel-cuore-di-lecce-sara-custodita-nel-sedile/` |

Senza camera, per i dettagli: Infopoint Lecce (statua di fronte dal drone), `ecclesiacesarina.com` 9 aprile 2024 (copia in bronzo),
primi piani dello studio dell'Università del Salento qui sotto.

## Misurato
- **Scala**: diametro massimo del fusto 1,31 m, dallo studio dell'Università del Salento
  (`dmf.unisalento.it/LaureeScientificheFisica/Download/ambiente/presentazioneSantOronzo.pdf`).
- Sei foto risolte tutte insieme con un calcolo fatto apposta: per ogni livello una sola mezza larghezza (quadrati) o un solo raggio (tondi), più la
  quota. `Tools/fotocamera_foto.py` non lo sa fare: le camere in `misure.json` vengono da lì e **non vanno ricalcolate** con quello strumento
  (non ci sono i `punti`). Scarto medio: 0,4-2,9 pixel. In `livelli` c'è [mezza larghezza o raggio, quota] di ogni livello.
- **Controprova**: base più fusto risultano 11,77 m; lo studio dice 11,75.
- Margine: 10 cm in basso, 30 cm in cima. Un secondo calcolo con più punti sulla foto della cornice sposta le quote di 5-14 cm: lasciate le prime.
- In metri: dado 4,8, cornice 5,5, fusto fino a 17,6, abaco 19,2, secondo capitello 20,7, mitria 25,5.

## Corretto rispetto alla prima versione
- Niente gradini, niente riquadri, niente iscrizione «DIVO ORONTIO…»: era inventata. Il dado è liscio.
- I capitelli sono due, uno sull'altro: quello antico (foglie, volute, angioletti) e quello del 1935-38 in cemento armato (angioletti con la frutta).
- Otto cerchiature di metallo, fusto a letti orizzontali, primo e ultimo tratto più chiari.
- Statua: braccio destro alzato in avanti, mantello gonfio a destra in due lembi, cappa corta a sinistra, mitria a due punte con le infule, pastorale.
- Panchine di pietra al posto di quelle di ghisa e legno.

## Stimato o plausibile
- **Altezza totale**: 25,5 m dalle foto. Molte guide dicono 29 m, ma non sta insieme col diametro di 1,31 m.
- Iscrizione sulla faccia est: nelle foto c'è ma non si legge. Sono trattini, non lettere.
- Retro della statua e retro del mantello. Il piede del piedistallo, coperto dalla gente in tutte le foto.
- Lampioni e panchine: del tipo che c'è in piazza, posizione indicativa. Il chiosco accanto non è fatto.
