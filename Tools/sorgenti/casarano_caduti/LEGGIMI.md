# Casarano, Monumento ai Caduti ("Vittoria Alata") — fonti

Modello `casarano_caduti` (`Modelli/casarano_caduti.py`). Tutto modellato, texture dipinte dallo script, nessuna foto nel modello.

## Che cos'è
Tre gradini tondi, uno zoccolo a otto lati, un dado di marmo coi nomi e un cippo di pietra chiara. Davanti un'aquila di bronzo stringe la lapide con la
dedica; in cima una Vittoria alata di bronzo, sul tipo della Nike di Samotracia, con un ramo nella destra alzata e uno di quercia nella sinistra.
Autore Renato Brozzi: aquila e lapidi arrivate nel gennaio e aprile 1927, la Vittoria (alta 4 metri) nel novembre 1927; inaugurato il 18 maggio 1929, restaurato nel
2015-2016. Lo scrivono i due articoli qui sotto. Il riassunto della scheda ICCD dice invece 16/6/1927: **da ricontrollare**.

## Posto
OpenStreetMap, sagoma 204276189, centro spostato di un metro sul cerchio dei gradini (40,0075459 N, 18,1631527 E) con le foto aeree 2016 e 2023 e la carta DBT del
SIT Puglia. La fronte guarda a ovest, verso il largo lastricato (azimut 264°, `heading` 84,3).

## Foto guardate (tutti i diritti riservati: solo guardate, non sono nel progetto e non si mostrano)
- Carlo Franza, "La Vittoria alata di Renato Brozzi restaurata a Casarano", 19/3/2018:
  https://blog.ilgiornale.it/franza/2018/03/19/la-vittoria-alata-di-renato-brozzi-restaurata-a-casarano-lecce-lopera-capolavoro-dello-scultore-che-fu-amico-di-gabriele-dannunzio/
  - `a`: `IMG_4451.jpg` (intero, da sinistra, 1/10/2016); `b`: `08-grossi-012-casarano.jpg` (intero, di fronte, 2008); `c`: `untitled1.png` (la Vittoria, da destra);
    `IMG_7284.jpg` (l'aquila di fronte), `IMG_7318.jpg` (braccio alzato e ala), `IMG_7224.jpg` (il viso).
- Il restauro: https://www.fondazioneterradotranto.it/2021/03/30/il-monumento-ai-caduti-di-casarano-cronaca-di-un-restauro/

I pixel di `misure.json` sono delle foto ingrandite: `a` per 4, `b` per 5,5, `c` per 5.

## Misure
`misure.json`: tre fotocamere ricostruite con `Tools/fotocamera_foto.py`, errore medio 4,2, 4,8 e 3,3 pixel sulle foto ingrandite, cioè circa un pixel su quelle vere.
Altezza totale circa 10,6 m; cippo fino a 6,4 m, largo 1,3 m al piede e 1,06 in cima; Vittoria 2,85 m di corpo e 3,95 dalla base alla punta dell'ala: torna coi 4 metri
scritti nell'articolo, e le persone nella foto `a` vengono alte 1,75 m. Gradini larghi 10,1 m (foto aerea: 10-10,8). Margine 5-10 cm sul cippo, 30 cm sui gradini.
La Vittoria è ricalcata sulla foto `c` e corretta in profondità sulla `a` (i piedi stanno 19 cm più indietro del petto); l'aquila è raddrizzata coi quattro spigoli della lapide.

## Visi
La testa parte da una testa generica già usata nel gioco (passante `folla_donna_03`, Microsoft Rocketbox, licenza MIT). Il resto è scolpito nello script.

## Stimato
- **Tutto il retro** e la schiena della Vittoria: nessuna foto li mostra. Il cippo è fatto uguale al davanti, liscio.
- Quanto sono spesse le ali e quanto sporge l'aquila; il disegno preciso dei due rami.
- **I nomi sulle lastre**: non vanno copiati. Nel modello sono righe che non si leggono.
- La scheda ICCD parla di un mortaio e di un cannoncino ai lati, e c'è una targa del 2014 per la seconda guerra: nelle foto non si vedono, quindi non ci sono.
