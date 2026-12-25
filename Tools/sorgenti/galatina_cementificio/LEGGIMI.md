# Cementificio di Galatina: fonti e misure

Il cementificio vero fra Galatina, Soleto e Corigliano, a grandezza naturale (715 x 700 m, torre e camino di 100 m). In gioco si chiama
**"Colacalce"**, nome inventato: niente marchi veri nel gioco. Ricetta: `Modelli/galatina_cementificio.py`. Il nome sta in `NOME` (scritta di siepe sul prato e muro
all'ingresso; le lettere della siepe in `LETTERE`) e nel `name` del luogo in `world.json`.

## Posizione
- Il punto del luogo è l'origine del modello. Gli assi dello stabilimento sono girati di 10,7° rispetto al nord: nella ricetta si lavora in (e, n, z) lungo gli assi, `gira()` rimette tutto in pianta vera.
- La pianta è controllata sull'ortofoto 2023 (`python3 Tools/controlla_aerea.py <cartella> --modelli galatina_cementificio`): il contorno combacia a meno di 1 metro, tranne i corpi alti, che nella foto sono inclinati.
- `spianata`: quota 74,5 m, in piano fino a 500 m. Il cancello è sulla provinciale del gioco (`sp_corigliano_galatina`), col bordo del piazzale tagliato lungo la strada (`SUOLI`, `PERIMETRO`). Se la strada si sposta vanno rifatti quei due punti e il campo `varchi`.
- Alberi, lampioni, `lastricato` e `clearArea` li scrive la ricetta con `-- arredi`.

## Da dove vengono le misure
- **Pianta e altezze degli edifici**: DBT 2006 e Carta Tecnica Regionale, (c) Regione Puglia - SIT Puglia; ortofoto 2016, 2019 e 2023 dello stesso servizio.
- **Reparti, camini e silos**: planimetrie e tabella dei punti di emissione pubblicate dalla [Provincia di Lecce](https://www.provincia.le.it/cds_colacem/) per l'autorizzazione ambientale. Da qui il camino del forno (100 m, diametro 5 m).
- **Strade, recinti**: OpenStreetMap (ODbL).
- **Foto, solo guardate e misurate** (diritti dei siti; non sono nel progetto né sul modello): [colacem.com](https://www.colacem.com/ww/en/News/oltre_2700_visitatori_allopen_day_colacem_a_galatina) (drone 2019, forno, silos), [ilgallo.it](https://www.ilgallo.it/attualita/gli-studenti-delliiss-don-tonino-bello-di-tricase-alla-colacem-di-galatina/) (panorama 2022, ingresso), [corrieresalentino.it](https://www.corrieresalentino.it/) e [leccenews24.it](https://www.leccenews24.it/attualita/colacem-galatina-visite-guidate-studenti.htm) (torre dal piazzale e dal prato).
- `misure.json`: 22 spigoli noti dalla carta segnati sulla foto dal drone e sul panorama. Scarto medio 3 pixel sul drone (circa 1 m) e 12 sul panorama, che è cucito da più scatti e ai lati si storce.

## Misurato (metri)
- Torre di preriscaldo 23,6 x 18,7, calcestruzzo a 75, e a ponente della striscia azzurra circa 5 più basso; colli d'oca a 100. Silo della farina raggio 10,2, alto 65.
- Filtro: zoccolo bianco 12,5, corpo 28, blocchi 38,5, collo d'oca 62. Raffreddamento 24,5 e 34,5, aperto sotto fino a 7,6. Silo tondo 40.
- Silo del clinker raggio 20, parete 45, cima 64, fasce blu a 32,4-35,2 e 36,6-37,7. Deposito a cono raggio 17,8, cima 35. Silos del cemento 58 e 36. Mulini 37 e 42.
- Officina 125,8 x 20,3 x 10. Capannone delle materie prime 212 x 27,5.
- Mulino del carbone 9,3 e 19,7. Nastro del carbone: parte da terra sotto la tettoia bassa (e -7) e sale a circa 21 alla torre delle tramogge (e 102); pendenza ricavata dall'ombra e dallo spostamento fra le ortofoto 2016 e 2023, circa un metro di margine.

## Stimato, da correggere se arrivano altre foto
- **Forno rotante**: diametro 4,7 e quota dell'asse (14 alla torre, 12 al capannone), dalle foto, circa un metro di margine.
- **Ponte fra i silos, quota dei nastri, macchine sul tetto**: a occhio dalle foto.
- **Lati a mezzogiorno e a ponente**: poche foto, quindi pianta e altezze vere ma porte e finestre a occhio.

## Semplificato o cambiato apposta
- Terreno tutto in piano: il piazzale a mezzogiorno e a ponente in realtà è circa 5 m più basso. La cava accanto non c'è.
- Il nome sul prato è vero come posto e forma delle lettere, ma dice "COLACALCE"; il muro col nome all'ingresso è inventato.
- Dentro gli edifici non si entra. Niente fumo dai camini.
