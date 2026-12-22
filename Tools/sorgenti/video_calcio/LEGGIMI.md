# Filmati di calcio per il televisore della sala SalentoBet

Spezzoni veri, a bassa risoluzione, che `RegiaCalcio.cs` monta a caso seguendo la partita virtuale in evidenza
(gol attesi, chi attacca, gol al momento giusto). Senza spezzoni il televisore resta quello disegnato a pixel.

## Regole

- Solo video **CC0 o CC BY** (niente NC né ND). Link, autore e licenza vanno in `tagli.json` e in `Docs/Salento/CREDITI.md`.
- Solo partite fra **adulti**, inquadrature **larghe** (giocatori piccoli, non riconoscibili): niente primi piani,
  interviste o panchine. Niente sponsor o marchi grandi e leggibili.
- Meglio una telecamera alta e fissa, da tribuna, come una diretta TV.

## Come si aggiunge un video

1. Metti l'originale in questa cartella. Resta fuori da git (`.gitignore`: le partite intere pesano centinaia di MB): chi non ce l'ha lo riscarica dal `link`, per esempio con OmniGet o yt-dlp.
2. Aggiungilo a `sorgenti` in `tagli.json`, poi i suoi spezzoni in `tagli`:

```json
{
  "sorgenti": [
    { "id": "a", "file": "partita_a.mp4", "link": "https://...", "autore": "...", "licenza": "CC BY 3.0" }
  ],
  "tagli": [
    { "sorgente": "a", "da": "3:12", "a": "3:20", "tipo": "azione", "verso": "dx" },
    { "sorgente": "a", "da": "14:02", "a": "14:12", "tipo": "gol", "verso": "sx", "momento": 6.5 }
  ]
}
```

- `tipo`: azione, tiro, parata, angolo, fallo, gol, esultanza, pubblico.
- `verso`: dove va chi attacca, `dx` (verso destra) o `sx`. La regia specchia l'immagine per far attaccare la squadra
  giusta. Si può lasciare fuori se non si capisce.
- `momento` (solo i gol): dopo quanti secondi dall'inizio del taglio la palla entra in porta.
- Servono anche spezzoni da 1,5 a 40 secondi; le azioni lunghe vanno bene, la regia ne prende pezzi a caso.

3. Lancia `python3 Tools/video_calcio.py` (serve ffmpeg): scrive gli spezzoni in
   `Assets/Salento/Resources/Salento/Video/Calcio/` (320x180, 15 fps, senza audio). `--prova` controlla e basta.

Se chi ha girato il video ci ha messo il suo logo, scrivi nella sorgente `"logo": [x, y, larghezza, altezza]` in pixel
del video originale: lo strumento lo cancella (filtro `delogo` di ffmpeg).
Se il video ha un tabellone fisso o una striscia di sponsor lungo un bordo, scrivi `"ritaglio": [x, y, larghezza, altezza]`:
lo strumento tiene solo quel rettangolo (poi lo riempie a 320x180 tagliando i lati).
