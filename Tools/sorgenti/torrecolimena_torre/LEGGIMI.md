# Torre Colimena: fonti

Torre costiera sulla marina di Manduria, una trentina di metri dalla scogliera. Ricetta: `Modelli/torrecolimena_torre.py`.

Iniziata nel 1568 da Camillo Chiarello su disegno di Giovanni Tommaso Scala e continuata da Donato Chiarello: pianta quadrata, piede a scarpa fino al cordone, caditoie e mensole in alto ("serie di Nardò"). La scala su tre archi e le stanze sul terrazzo sono aggiunte più tarde. Notizie da mondimedievali.it (scheda Torre Colimena) e Wikipedia (Torre Colimena).

## Posizione
- Il punto del luogo è il centro della torre; `heading` 180: la "facciata" è il lato nord, quello della scala. Nel modello x va verso ovest e d verso nord.
- Pianta dalle ortofoto della Regione (2011, 2016, 2019, 2023).

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
Tutte da Wikimedia Commons. Le prime quattro sono in `misure.json`.

| Foto | Autore | Licenza |
|---|---|---|
| commons_the_doc_2005 (Torre Colimena Manduria.jpg) | The Doc | CC BY-SA 3.0 |
| commons_livioandronico_2015 (Torre Colimena.jpg), più "Torre colimena.jpg" dello stesso autore | Livioandronico2013 | CC BY-SA 4.0 |
| commons_acquario51_2020 (Manduria - Torre Colimena - 2023-09-24 19-33-06 001.jpg) | Acquario51 | CC BY-SA 4.0 |
| commons_hannibal1994_2025 (Manduria - Torre Colimena - 2025-09-04 17-56-34 001.jpg), dal drone | Hannibal1994 | CC BY-SA 4.0 |
| Manduria - Torre Colimena - 2024-09-30 15-33-19 001.JPG | Arcabruno | CC BY-SA 4.0 |
| Defensive tower Torre Colimena in Apulia, Southern Italy - 50361655703.jpg | Ralf Steinberger | CC BY 2.0 |
| Manduria - Torre Colimena - 2026-09-14 04-55-05 001.jpg e 04-56-03 001.jpg | Graziano Cannoletta | CC BY-SA 4.0 |
| Tramonto a Torre Colimena.jpg (da lontano, da sud-est) | Giovanni Salinaro | CC BY-SA 4.0 |
| ortofoto | Regione Puglia - SIT Puglia | dati pubblici |

Le quattro fotocamere sono risolte insieme. Scarto medio 3-5 pixel su 1920; sulla scala, vista dal drone, si arriva a 25 pixel (circa 30 cm).

## Misurato (margine 15 cm)
- Torre: 12,2 x 12 m sopra il cordone, circa 12,9 m a terra; cordone basso a 5,9 m, cordone alto a 12,9 m, cima delle caditoie a 14,5 m, stanza più alta a 20,4 m. Tornano con le misure pubblicate (6, 14 e 21 m).
- Lato nord e lato ovest: porta, finestre, feritoia, passo delle mensole, quattro caditoie, merli rotti, colata scura, rampicanti.
- Terrazzo: stanze, vano della scala, stanzino a sbalzo sulla caditoia, canna del camino a obelisco.
- Scala: tre archi, tre rampe coi pianerottoli, muro di testa, cinque gradini iniziali da ponente.

## Stimato, da correggere se arrivano foto
- **Lato sud (mare) e lato est**: solo pianta, caditoie viste dall'alto e una foto lontana al tramonto. Muri, parapetto basso e misure delle finestre a levante sono ipotesi.
- La stanzetta bassa a levante della stanza alta.
- I conci nuovi in basso sul lato ovest: nel vero li coprono le piante, si vedono solo nella foto del 2005.

## Semplificato
- I conci consumati sono pietre in fuori di pochi centimetri, non la vera erosione.
- Porta chiusa: dentro non si entra. Telecamera, antenna, fari e il tubo moderno sul lato ovest non ci sono.
- Le piante attorno (fichi d'India, agavi, oleandri al posto della bouganville) sono quelle della libreria del gioco: campo `arredi` del luogo in `world.json`, posizioni a occhio dalle foto.
