# Galatina, "Lampada senza luce" (la Pupa) — fonti

Modello `galatina_pupa` (`Modelli/piazza.py`, funzione `pupa`). Tutto modellato, nessuna foto nel modello. L'acqua non è nel
modello: la mette il gioco (`Scripts/World/Fontana.cs`) con i numeri del campo `fontana` del luogo in `world.json`.

## Che cos'è
Bronzo di Gaetano Martinez (Galatina 1892 – Roma 1951): il gesso fu esposto alla Biennale di Venezia del 1928, il bronzo sta nella
fontana di Piazza Alighieri dal 1936. In paese tutti la chiamano "la Pupa".
Pagine lette: salentoviaggi.it, galatinasette.it, radiocorriere.net, egidimadeinitaly.com, belsalento.wixsite.com, galatina.it.

## Foto guardate (solo come riferimento: non sono nel progetto)
Per rifare il confronto vanno riscaricate con questi nomi.
- `fronte.jpg`: Gigi Samueli, 2010, Flickr 5158544268, tutti i diritti riservati.
- `regione.jpg`: Regione Puglia, interregaismart.regione.puglia.it (di notte, coi fari accesi); licenza non indicata.
- `gal2019.jpg`: galatina.it, 8/12/2019 (dalla parte dei piedi); licenza non indicata.
- `bari3.jpg`: bari-e.it, giugno 2026 (da vicino, con lo zampillo davanti); licenza non indicata.

## Misure
`misure.json` ha 27 punti presi sulle quattro foto; `python3 Tools/fotocamera_foto.py` ha ricostruito le quattro fotocamere con un
errore medio di 2-3 pixel, cioè qualche centimetro. Altezze dalla pavimentazione dell'isola (nel modello è a 0,14 m da terra):
orlo della vasca 0,66, gradini 0,12 e 0,23, pelo dell'acqua 0,39, bocca degli ugelli 0,65, lastra di bronzo 0,665, cima della testa
1,84. Raggi: vasca 3,05 dentro e 3,35 fuori, gradini 3,86 e 4,40, aiuola tonda 5,9. Ugelli a 1,5 m circa dal centro nei due versi.

Isola, aiuole, palme e centro della vasca sono ricalcati dalla foto aerea della Regione Puglia (SIT Puglia).
La statua guarda a est-nord-est (azimut 60°, quindi `heading` 240): alle sue spalle l'edicola col tetto rosso sta a ovest, le
strisce a sud-ovest e i pini della villa a nord, come nelle foto. Prima nel gioco era girata dalla parte opposta.

## Viso
Viso e collo partono da una testa generica già usata nel gioco (passante `folla_donna_03`, Microsoft Rocketbox, licenza MIT); capelli,
corpo, drappo e lucerna sono scolpiti nello script. Somiglia al bronzo per posa e proporzioni, non è un calco.

## Stimato
- Il retro della statua, che nelle quattro foto non si vede mai per intero.
- La forma dei getti: altezza (0,30 m) e raggio di caduta (0,35 m) a occhio dalle foto; in quella del 2010 erano più bassi e schiumosi.
- Numero e posto dei fari: si vede bene quello davanti, gli altri tre sono messi per simmetria.
- Altezza delle palme (8-9 m, dalle ombre e dalle foto) e numero di lastre del muro della vasca (27).
