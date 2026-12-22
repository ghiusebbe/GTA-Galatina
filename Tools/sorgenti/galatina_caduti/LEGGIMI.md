# Galatina, Monumento ai Caduti — fonti

Modello `galatina_caduti` (`Modelli/galatina_caduti.py`). Tutto modellato, texture dipinte dallo script, nessuna foto nel modello.

## Che cos'è
Monumento ai caduti della Grande Guerra nel giardino di Piazza Alighieri: cippo di travertino su un blocco di roccia, davanti un
fante in bronzo, dietro un rilievo in bronzo con una quadriga, in cima la Patria con l'insegna romana e lo scudo.
Autore Torquato Tamagnini, inaugurato il 2 luglio 1928: lo dicono i riassunti trovati cercando la scheda ICCD12428539 del Catalogo
generale dei beni culturali. La scheda intera non si apriva (errore 503): **da ricontrollare**.

## Posto
OpenStreetMap, sagoma 424639642 (40,1750135 N, 18,1684155 E), in mezzo all'aiuola tonda. La foto aerea della Regione Puglia
(SIT Puglia) lo conferma (`Tools/controlla_aerea.py`). Fronte a sud-sud-est: azimut 156,5°, quindi `heading` 336,5.

## Foto guardate (solo come riferimento: non sono nel progetto)
Per rifare il confronto vanno riscaricate con questi nomi.
- `c4.jpg` (intero), `c5.jpg` (la Patria), `c6.jpg` (il fante): Luca Margheriti, 4/11/2007, Wikimedia Commons,
  "Category:Monumenti ai Caduti (Galatina)", CC BY-SA 3.0.
- `r_Monumento...jpg` (da vicino) e il retro con la quadriga: rete.comuni-italiani.it, 8/7/2013, tutti i diritti riservati.

## Misure
`misure.json` ha circa 27 punti presi su quattro foto; `python3 Tools/fotocamera_foto.py` ha ricostruito le quattro fotocamere con un
errore medio fra 0,6 e 2,4 pixel. Altezze da terra: fascia con la targa 1,27, roccia 2,03, piedistallo 3,35, fascia d'alloro 3,60-3,98,
cippo da 4,06 a 6,89, base di bronzo 7,12, cima dell'insegna 10,8. Cippo largo 0,99 in basso e 0,80 in alto. Gradone 6,7 m di lato.

## Visi
Le due teste partono da teste generiche già usate nel gioco (passanti `folla_uomo_02` e `folla_donna_03`, Microsoft Rocketbox, licenza
MIT); elmi, corpi, vesti e scudo sono scolpiti nello script. Somigliano ai bronzi per posa e proporzioni, non sono calchi.

## Stimato
- L'altezza totale: 10,8 m, con un margine di 20-50 cm (la scala viene dalla sagoma di OpenStreetMap).
- Gradini, pendio e costoloni della base: si vedono solo di fronte, la pianta è a occhio.
- I fianchi e il retro delle due statue; la quadriga è presa da una foto sola, in diagonale.
- **I nomi sulle lastre**: sulle foto non si leggono, e non vanno inventati. Nel modello sono incisioni illeggibili.
- Numero e posto delle palme nane, e i fiori nelle ciotole.
