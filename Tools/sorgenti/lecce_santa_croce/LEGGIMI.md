# Sorgenti della Basilica di Santa Croce (Lecce)

| File | Cosa mostra | Autore | Licenza | Origine |
|---|---|---|---|---|
| `facciata.jpg` | Facciata intera dopo il restauro, da Piazzetta Riccardi | Fabrizio Garrisi (6 marzo 2021) | La pagina di Commons indica CC BY 4.0 nella sezione licenza e [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) nella riga della fonte: vale la più stretta, CC BY-SA 4.0 | Wikimedia Commons, `File:Basilica di Santa Croce a Lecce - FG01 - Cropped.jpg` (ridotta a 960 px) |

`Tools/modelli/lecce_santa_croce_texture.py` raddrizza la foto (omografia sugli assi delle colonne esterne,
proporzioni regolate finché il rosone torna tondo), attenua le ombre portate e ne ricava in `Modelli/textures/`:
`lecce_sc_facciata_bassa.png` e `lecce_sc_facciata_alta.png` (opere derivate: stessa licenza, autore da citare),
`lecce_sc_pietra.png` (conci generati, col colore medio del muro nella foto) e `lecce_sc_profilo.json`
(contorni di fastigio, statua e voluta ricalcati contro il cielo: la geometria segue la sagoma vera).

Ritocchi dichiarati: la statua di sinistra nella foto ha dietro Palazzo dei Celestini, quindi al suo posto c'è
quella di destra a specchio; nel portale di destra (c'era una persona) c'è il portone di sinistra a specchio.
