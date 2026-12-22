# Sedile e chiesetta di San Marco, Lecce — fonti

Palazzo del Seggio (1592), loggia pubblica della città in Piazza Sant'Oronzo, con accanto la chiesetta dei Veneziani (1543). Ricetta: `Modelli/lecce_sedile.py`.

## Posizione
- Ortofoto della Regione Puglia (`Tools/controlla_aerea.py --modelli lecce_sedile`) e sagome di OpenStreetMap: i contorni combaciano.
- `heading` 237,7: la gradinata guarda la piazza. Lato -x = anfiteatro, lato +x = San Marco. `clearArea` toglie le due sagome generate.

## Foto (solo riferimento per le misure: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | Vista | Licenza |
|---|---|---|
| nom | spigolo fra piazza e anfiteatro, da `nomads-travel-guide.com/places/sedile` (foto di Enric) | CC BY-SA 4.0 |
| v02, v14 | di fronte dall'anfiteatro; lato cieco da lontano, da `visitlecce.eu/it/luogo/sedile` | non dichiarata: non ripubblicare |
| n0 | lato cieco e anfiteatro, da `leccenews24.it/turismo/viaggi-itinerari/sedile-di-lecce.htm` | non dichiarata: non ripubblicare |
| b03 | piazza e San Marco, da `arte.it/guida-arte/lecce/da-vedere/monumento/palazzo-del-sedile-3113` | non dichiarata: non ripubblicare |

Dettagli e storia: `visitlecce.eu/it/luogo/chiesetta-di-san-marco`, `tucc-per-tucc.blogspot.com/2016/01/il-sedile-e-la-chiesa-di-san-marco.html`, `corrieresalentino.it/2024/01/alla-scoperta-del-salentolo-splendido-palazzo-del-sedile/`,
`leccenelsalento.it/sedile-lecce/`, `arte.it` (schede 3113 e 3000), `zonzofox.com`, `rete.comuni-italiani.it/wiki/Lecce/Chiesetta_di_San_Marco` (scritta sul libro del leone), `lavecchiaosteriatotu.it` (statua antica dentro il Sedile).

## Misurato
- Proporzioni di pilastri, ovali, arconi, loggia, balaustra e trabeazione: cinque foto risolte insieme. Gli archi sono letti punto per punto sulla foto di fronte: non sono due archi di cerchio.
- Facciata di San Marco: portale, lunetta, oculo e cornice sulla foto b03, controllati su quelle ravvicinate.
- Grandezza vera: altezza di San Marco dalla Carta Tecnica Regionale (7,1 m), larghezza da OpenStreetMap, tetto nelle ortofoto. Il Sedile viene alto 14,8 m; la Carta Tecnica dà 13,2. Incertezza circa 7%.

## Stimato
- Grandezza vera entro il 7%: nessuna fonte pubblica le misure.
- Porta sul fianco libero di San Marco e retro della chiesetta: nessuna foto. L'epigrafe c'è, il testo no.
- Lati lunghi e corti del Sedile: la loggia è uguale sui quattro lati, sul lato di San Marco si vede solo in parte.
- Interno: volta a crociera, camino, lapide con il busto di Carlo di Borbone e porticine esistono, la posizione esatta no. Gli affreschi sono macchie di colore: non copiano quelli veri.
- La statua antica di Sant'Oronzo è quella scolpita per la colonna (`_so_statua` in `monumenti.py`); il punto della sala in cui sta è una stima.
- Trofei e stemmi: pezzi, posto e grandezza sono quelli veri, non sono copie.
- Vetrate: il gioco non ha lastre trasparenti sui monumenti. Si vedono costole, giunti e attacchi; la collisione c'è, tranne nella porta aperta in mezzo.
- Il muro romano sotto lo zoccolo verso l'anfiteatro non c'è: nel gioco il terreno lì è piano.
