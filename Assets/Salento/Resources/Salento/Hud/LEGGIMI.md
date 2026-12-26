# HUD: icone e caratteri

La disegna `Scripts/Missions/Hud.cs`. Icone e caratteri di testo presi da raccolte libere; il logo è fatto con l'IA (Nano Banana) dall'autore del gioco.

| File | Da dove | Licenza |
|---|---|---|
| `arma_0.png` | foto del modello [Hand Front Fist](https://sketchfab.com/3d-models/6327d45995ce45dc8b11905826998b41) di replik8, girato, tagliato al polso e colorato | CC BY 4.0 |
| `arma_336.png` | foto del modello [Baseball bat](https://sketchfab.com/3d-models/2669cf86386747449611396c0409db47) di DVLT | CC BY 4.0 |
| `arma_346.png` | foto del modello [Low-Poly Beretta 92fs](https://sketchfab.com/3d-models/low-poly-beretta-92fs-859943889553467eaa0203400117c595) di TastyTony | CC BY 4.0 |
| `arma_350.png` | foto del modello [Sawed-Off Dirty / Double Barrel](https://sketchfab.com/3d-models/907aa49d5ae94bfc952d37f686f26ad1) di HenRi | CC BY 4.0 |
| `arma_352.png` | foto del modello [Low-Poly Mini Uzi](https://sketchfab.com/3d-models/low-poly-mini-uzi-4b585cdf292d4f0798ce40f0d5ff2507) di TastyTony, senza calcio | CC BY 4.0 |
| `arma_357.png` | foto del modello [Hunting Rifle](https://sketchfab.com/3d-models/5df7cc598b134b1cb19d41669df05c4b) di Charlie Tinley | CC BY 4.0 |
| `SalentoTufo.ttf` | il carattere del gioco, disegnato da `Tools/genera_carattere.py` sulle proporzioni delle lettere del logo | del progetto |
| `scritte.png`, `scritte.json` | le stesse lettere col rilievo del tufo (metà sopra il contorno, metà sotto la lettera in grigio da tingere) e le loro misure, da `Tools/genera_hud.py scritte` | del progetto |
| `tamburello.png` | l'anello del tamburello del logo, ricomposto da `Tools/genera_hud.py tamburello`: cornice del radar | del progetto |
| `cornice.png`, `sonaglio.png`, `nastro.png` | la cornice dei menu e della mappa grande: legno, sonagli e nastro del tamburello del logo, da `Tools/genera_hud.py cornice` | del progetto |
| `logo_salento_stories.png` | fatto con Nano Banana (prompt H1 in `Docs/Salento/PROMPT_GRAFICHE.md`), ritagliato con `Tools/prepara_grafica.py --logo 1024 --forte`; schermata d'apertura sopra un dipinto di caricamento a caso, poi si apre sul gioco | del progetto |
| `logo_salentobet.png` | logo della sala scommesse inventata, parodia dei loghi dei bookmaker, fatto con Nano Banana (prompt H25), sfondo verde tolto e ritagliato con ffmpeg (originale in `Tools/grafiche_ia/hud/`); in alto a destra nella diretta dei virtualini e sul terminale (`SalaBet`) | del progetto |
| `bet_console.png`, `bet_telaio.png` | la macchina attorno allo schermo del terminale SalentoBet (telaio, lettore di biglietti, banconote, stampante), fatta in 3D da `Tools/terminale_salentobet.py`. Il gioco le taglia a fette e allunga solo quelle lisce: le misure sono in `SalaBet.Terminale.cs` | del progetto |
| `bet_carta.png`, `bet_logo_nero.png`, `bet_campo.png` | la carta del biglietto, il logo come lo stampa una termica, il campo di sera sfocato dietro la scheda prima del fischio. Dallo stesso script | del progetto |
| `bet_icone.png` | simboli del terminale: [Phosphor Icons](https://phosphoricons.com), versione piena (sorgenti in `Tools/sorgenti/salentobet/`) | MIT (`Tools/sorgenti/salentobet/Phosphor-MIT.txt`) |
| `telefono_uccio.png`, `telefono_gino.png` | il corpo del telefono, con lo schermo vuoto: quello di Uccio ha un angolo del vetro crepato, quello di Gino la cover gialla. Da `Tools/genera_telefono.py corpi` | del progetto |
| `telefono_app.png`, `telefono_icone.png` | i pulsanti colorati e i simboli del telefono: [Phosphor Icons](https://phosphoricons.com), versione piena (sorgenti in `Tools/sorgenti/telefono/icone/`). L'ordine è in `Tools/genera_telefono.py`, e lo stesso in `MissionHUD.Telefono.cs` | MIT (`Phosphor-MIT.txt`, accanto alle sorgenti) |
| `tocco.png` | i pulsanti dei comandi a tocco (`Scripts/Core/Tocco.cs`): disco, anello, pomello della leva e i simboli, bianchi da tingere. Simboli di [Phosphor Icons](https://phosphoricons.com), versione piena (sorgenti in `Tools/sorgenti/tocco/icone/`). L'ordine è in `Tools/genera_tocco.py`, e lo stesso in `Tocco.cs` | MIT (`Phosphor-MIT.txt`, accanto alle sorgenti) |
| `telefono_volto_*.png` | la faccia di chi chiama: foto dei personaggi del gioco (`Tools/ritratti_telefono.py`, poi `Tools/genera_telefono.py volti`); taxi e numero privato sono icone Phosphor | come i personaggi; icone MIT |
| `telefono_sfondo_1/2/3.jpg`, `_scuro.png` | gli sfondi, ritagliati dai dipinti `caricamento_*.jpg`, e la versione scura e sfocata dietro le pagine | del progetto |
| `caricamento_1/2/3.jpg` | schermate di caricamento dipinte, fatte con Nano Banana (prompt H22-H24), 1280x720: Apetta fra gli ulivi, festa in piazza, Pandora a Porto Selvaggio (sulla mascherina lo stemma Fiet al posto di un marchio vero). Fondo della schermata d'apertura, una a caso; se ne possono aggiungere fino a `caricamento_9.jpg` | del progetto |
| `quadrante.png`, `quadrante_nodi.png`, `lancetta.png` | tachimetro delle auto (km/h) e delle barche (nodi), da `Tools/genera_hud.py pezzi` | del progetto |
| `spia.png` | la spia dell'officina sul tachimetro: l'icona `officina` della mappa (Maki/Temaki) | CC0 |
| `tasti.png` | i pulsanti del pad (prima riga PlayStation, seconda Xbox), il mouse e le frecce: [Xelu's Free Controller & Key Prompts](https://thoseawesomeguys.com/prompts/) di Nicolae (Xelu) Berbece, messi in fila da `Tools/genera_hud.py tasti` (sorgenti in `Tools/sorgenti/hud/tasti/`). L'ordine è lo stesso di `s_iconeTasti` in `Hud.cs` | CC0 |
| `motivi.png` | le schermate della missione fallita e compiuta: la pelle del tamburello (del progetto), una figura per causa nell'ordine di `MissionManager.Causa`, poi coppa, stretta di mano e corona. Cuore spezzato, manette, clessidra, lapide, coppa e corona di [Lorc](https://lorcblog.blogspot.com), gomma a terra e stretta di mano di [Delapouite](https://delapouite.com), da [game-icons.net](https://game-icons.net), con contorno e colori nostri (`Tools/genera_hud.py motivi`, sorgenti in `Tools/sorgenti/hud/motivi/`) | CC BY 3.0 |
| `ruota_4.png` … `ruota_8.png` | la ruota delle armi e della radio, col tamburello del logo: pelle a spicchi, spicchio acceso, anello coi sonagli. Il numero è quanti spicchi ha. Da `Tools/genera_hud.py ruota` | del progetto |
| `radio_*.png` | i loghi delle stazioni di `radio.json` e quello della radio spenta, da `Tools/stemmi_radio.py`. Microfono, pallone, ulivo, palma e altoparlante di [Delapouite](https://delapouite.com), da [game-icons.net](https://game-icons.net) (sorgenti in `Tools/sorgenti/hud/radio/`) | CC BY 3.0 |
| `colpo.png`, `dolore.png` | l'arco che punta verso chi ha colpito (rosso: chi gioca; ambra: il mezzo) e il rosso ai bordi dello schermo, da `Tools/genera_hud.py colpi` | del progetto |
| `freccia.png`, `velo.png` | il giocatore sul radar; la sfumatura scura dietro i titoli. Da `Tools/genera_hud.py pezzi` | del progetto |
| `BarlowSemiCondensed-Bold.ttf`, `-Medium.ttf`, `-MediumItalic.ttf` | Barlow Semi Condensed di Jeremy Tribby, da Google Fonts: sottotitoli, obiettivi, tasti, terminale SalentoBet | SIL OFL 1.1 (`Barlow-OFL.txt`) |
| `OleoScript-Bold.ttf` | Oleo Script di Soytutype, da Google Fonts: nomi in dialetto, mezzi, stazioni radio | SIL OFL 1.1 (`OleoScript-OFL.txt`) |
| `PassionOne-Bold.ttf` | Passion One di Fontstage, da Google Fonts: livree dei veicoli (`Tools/genera_livree.py`) | SIL OFL 1.1 (`PassionOne-OFL.txt`) |
| `CartaTermica.ttf` | i biglietti di SalentoBet: Share Tech Mono di Carrois, da Google Fonts, ridotto alle lettere latine e rinominato come chiede la licenza | SIL OFL 1.1 (`CartaTermica-OFL.txt`) |

Le icone delle armi si rifanno con `python3 Tools/genera_hud.py armi` dalle foto in `Tools/sorgenti/hud/armi`; le foto
si fanno con `Tools/icone_armi.py` (Blender). Quadranti e lancetta si disegnano con
`python3 Tools/genera_hud.py pezzi`; come viene il tutto: `Docs/Salento/hud/`.
