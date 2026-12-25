# Frantoio ipogeo di Sogliano — note

Ricetta: `Modelli/sogliano_frantoio.py`. È un luogo **inventato**, fatto come i frantoi sotterranei del Salento: nessun frantoio vero copiato,
nessuna foto usata. La data 1718 e la scritta «FRANTOIO IPOGEO» non sono di nessuno.
Serve a tre missioni: `c2_02_le_buste`, `s_galatina_olive`, `s_galatone_trattore`.

## Posizione
- In un varco vero fra due case di Via Gabriele D'Annunzio, a Sogliano: il portale chiude il varco, il cortile sta nel giardino dietro. Nessuna casa toccata.
- Il punto è (-45, 20) metri est, nord dal centro del paese (prima -40, 20); `heading` 150,5: il portale guarda la via.
- Nella ricetta `x` va a destra di chi guarda il portale dalla via e `d` verso la via: **est = -0,870x - 0,493d, nord = -0,493x + 0,870d**.

## Come sta sotto terra
- `scavo` in `world.json` toglie il terreno **solo** attorno alla scala e al lucernario (x 8..11, d -4,4..-18,9). Le sale stanno sotto il terreno intero.
- Il gioco taglia il terreno a pezzi, fino a 3 metri più in là dello scavo: lì il pavimento con le collisioni lo fa il lastrico del modello (`AIAP`).
  Se si sposta la scala vanno cambiati tutti e due, e rifatta la prova dei buchi.
- Il lastrico a ponente del portale (x sotto 4,85) è solo disegnato: sotto c'è il terreno vero, perché il gioco fa nascere auto e persone solo lì.
- `ombra()` è una lastra nascosta sotto il cortile: ripara le sale dal sole.
- **Luce**: di giorno le sale prendono solo la luce diffusa, uguale dappertutto. Di notte si accendono cinque lanterne a muro (`arredi` con quota negativa).
  Le lumiere a olio e il fuoco sono solo disegnati.
- Da lontano tutto quello che sta sotto -0,5 m sparisce (`ob["lod1_sotto"]`); al suo posto due fondi scuri nella scala e nel lucernario.

## Misure
Portale largo 4,4 m e alto 4,5 (ci passano furgone e trattore); scala di 25 gradini da 19,6 cm, larga 1,8 m; pavimento a -4,85 m;
macina con la vasca da 3,2 m; tre sale: macina, torchi, stalla col focolare.

## Punti delle missioni (est, nord dal luogo)
Le buste: arrivo in strada davanti al portale (-3,2, 4,8), furgone nel cortile (4,6, -8,9), ladri in fondo (8,3, -15,1).
Olive e trattore: nel cortile (3,3, -6,7). Gli `offset` non girano con `heading`: se si sposta il luogo vanno rifatti.

## Peso
32 mila triangoli, 4 mila da lontano, 2.445 di collisioni.

## Controllato
- Con le collisioni del modello: furgone largo 2,4 m dalla via al cortile, scala su e giù, giro della macina, torchi, stalla, terrazzo del casotto; punti delle
  missioni liberi; nessun buco nel pavimento del cortile; nessuna fessura nelle sale; foto aerea.
- **Non provato in gioco.**
