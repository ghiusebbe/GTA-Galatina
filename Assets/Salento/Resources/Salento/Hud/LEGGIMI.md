# HUD: icone e carattere

Icone e carattere presi da raccolte libere; il logo è fatto con l'IA (Nano Banana) dall'autore del gioco.

| File | Da dove | Licenza |
|---|---|---|
| `arma_336/346/350/352/357.png` | "10 pixel weapons" di pixelmannen, opengameart.org/content/10-pixel-weapons-0 | CC0 |
| `arma_0.png` | "Gray Fist", openclipart.org/detail/318615 | CC0 |
| `logo_salento_stories.png` | fatto con Nano Banana (prompt H1 in `Docs/Salento/PROMPT_GRAFICHE.md`), ritagliato con `Tools/prepara_grafica.py --logo 1024 --forte`; schermata d'apertura sopra un dipinto di caricamento a caso, poi si apre sul gioco | del progetto |
| `logo_salentobet.png` | logo della sala scommesse inventata, parodia dei loghi dei bookmaker, fatto con Nano Banana (prompt H25), sfondo verde tolto e ritagliato con ffmpeg (originale in `Tools/grafiche_ia/hud/`); in alto a destra nella diretta dei virtualini (`SalaBet`) | del progetto |
| `caricamento_1/2/3.jpg` | schermate di caricamento dipinte, fatte con Nano Banana (prompt H22-H24), 1280x720: Apetta fra gli ulivi, festa in piazza, Pandora a Porto Selvaggio (sulla mascherina lo stemma Fiet al posto di un marchio vero). Fondo della schermata d'apertura, una a caso; se ne possono aggiungere fino a `caricamento_9.jpg` | del progetto |
| `PassionOne-Bold.ttf` | Passion One di Fontstage, da Google Fonts | SIL OFL 1.1 (`PassionOne-OFL.txt`) |

Le icone si rifanno con `blender -b --python Tools/icone_hud.py -- <sorgenti> <questa cartella>`: ritaglio, 128 px, bordo chiaro.
