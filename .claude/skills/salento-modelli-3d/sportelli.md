# Sportelli e cerniere dei veicoli

Vale per tutti i mezzi che passano da `Modelli/veicoli_esterni.py` (scaricati e dell'officina). Metodo rifatto a
dicembre 2026 perché l'utente vedeva gli sportelli "strani quando si aprono, soprattutto la giuntura", poi passato
su tutte e 43 le auto. **Niente rettangoli presi dal finestrino e niente pannelli appoggiati dietro**: era il
metodo vecchio, ed è quello che l'utente ha bocciato.

| Cosa | Dove |
|---|---|
| Linea e opzioni di ogni auto (dati) | `Modelli/sportelli.json` |
| Taglio, spessore, battuta, cerniera | `Modelli/sportelli.py` (lo chiama il convertitore da solo se c'è la linea) |
| Leggere la linea e controllare | `Tools/linea_sportelli.py` |
| Apertura in gioco (64°) | `Assets/Salento/Scripts/Core/CarParts.cs` |

## Perché venivano strani

Le auto della serie sono **un guscio di sola pelle**, senza spessore, e **Unity non disegna il retro delle facce**.
Tagliare un pezzo e girarlo quindi non basta:

- taglio dritto preso dal finestrino: non cade sul solco disegnato, a sportello chiuso si vedono due linee e
  aprendolo resta attaccato un pezzo di parafango;
- sportello senza bordo: visto di taglio sparisce, e nel vano si vede attraverso l'auto;
- cerniera sul filo della pelle: girando, lo sportello si stacca dal parafango e lascia un buco a cuneo. È la
  "giuntura" strana;
- specchietto, maniglia e modanature tagliati a metà.

## Come è fatto uno sportello giusto

1. **Linea sul solco vero** del modello, vista di fianco: giù lungo la fessura davanti, montante del parabrezza,
   gocciolatoio, montante di mezzo, sottoporta. Si taglia la pelle fino a 10 cm in dentro (5,5 accanto al vetro, dove
   ci sono rollbar e parasole). Sopra la cintura la linea passa **fuori** dal vetro di circa 2 cm: quella è la cornice.
2. **Spessore**: 3 cm la cornice del finestrino, almeno 5,5 cm sotto il vetro, chiuso tutto attorno con la vernice.
   Dentro: pannello scuro con bracciolo, tasca e maniglietta. Il pannello è un piano che segue la pendenza del fianco.
3. **Battuta** sulla scocca, cioè le pareti del vano, con la guarnizione nera: chiude la giuntura da ogni parte.
4. **Abitacolo chiuso**: la fodera (la pelle copiata e girata verso l'interno), il pavimento e la paratia davanti,
   solo dove il modello non li ha. La fodera si fa **solo** con le facce che guardano fuori: girando quelle che
   guardano già dentro spuntano macchie scure su cofano e parafanghi.
5. **Cerniera** sullo spigolo davanti, **2 cm sotto la lamiera e 2 cm dietro la fessura**, asse verticale. Aprendosi
   il bordo entra appena dietro al parafango, come nelle auto vere, e il cuneo non c'è più. L'origine di
   `Porta0`/`Porta1` è la cerniera: in gioco girano attorno a quella.
6. **Gomma nera attorno al vetro**, sui due lati, 6 mm sopra al bordo: fra vetro e lamiera non passa luce. Il
   deflettore va con lo sportello anche se nel modello sta in un altro pezzo.
7. **Accessori interi**: specchietto, maniglia, modanature e listelli restano pezzi intoccati e seguono lo sportello
   se ci stanno sopra per più di metà. Le schegge vicino alla linea si buttano.
8. Dove il modello non ha il solco (`"fessura": true`) una riga scura di 7 mm sul bordo.

## Aggiungere o correggere una linea

```bash
L="$B -b --python Tools/linea_sportelli.py --"
$L vista <scratchpad> 402                 # linea_402.png: griglia ogni 10 cm, solchi in rosso, linea attuale in verde
$L segui 402 "-0.72,0.29 -0.72,0.81 -0.56,0.98! -0.35,1.22! 0.25,1.22! 0.29,0.81 0.29,0.29"
$B -b --python Modelli/veicoli_esterni.py -- 402
$L prova <scratchpad> 402                 # sportelli_402.png: chiuso, aperto davanti e dietro, cerniera da vicino
$L controlla 402                          # raggi da fuori: a sportelli chiusi deve sembrare l'auto di prima
```

- I punti `y,z` si leggono sulla vista (muso verso -y, terra a z 0) e si danno in giro: basso davanti, su, tetto, giù
  dietro. Ogni punto scatta sul solco vicino e la linea lo segue. Con `!` il punto resta fermo e il tratto dopo è
  dritto: serve sulla cornice e dove il solco non c'è.
- Bastano 8-14 punti. Più fitti solo dove la fessura curva (passaruota di dietro, montante).
- Opzioni nella voce di `sportelli.json`: `"fessura": true`; `"verso": "su"` (si alza: 451) o `"dietro"` (controvento, cerniere sul bordo posteriore: 499); `"specchietto":
  {"x", "y", "z"}` (scatola che stacca lo specchietto fuso con la pelle); `"raccogli"` (metri fuori dalla linea entro
  cui un accessorio segue lo sportello, 0,03); `"cintura"` (quota della cintura, se il vetro non la dice bene);
  `"cerniera_y"`; `"schegge": "tieni"` (499: finestrino a meno di 6 cm dalla linea, il taglio scambiava il suo bordino per schegge); `"paratia": y` (499: la parete
  scura davanti ai piedi sta 12 cm davanti alla porta; se lì c'è già il muso buca la lamiera, e si vede solo in EEVEE, mai in `prova`. In alto dal dicembre 2026 segue da sola il cofano: con la 409 spuntava all'angolo del parabrezza);
  `"bordo": "lamiera"` (420: la linea corre sulla fessura fra due porte e il bordo dello sportello aperto
  ondeggia, perché legge il fondo del solco. Solo dove serve: su altre 13 auto, a porta chiusa, scopre un filo scuro).
- Parabrezza che di fianco finisce sul filo della porta (585, montante sottile): il taglio si porta via schegge della sua cornice.
  `"traverse": "scocca"` (i pezzi che vanno da un fianco all'altro restano interi sulla scocca) e `"profondo_su": 0.014` (sopra la
  cintura lo sportello prende solo i primi 14 mm dalla pelle). Solo dove serve: le altre auto non cambiano.
- **Auto scoperta, senza finestrini** (507): `"scoperta": [y0, y1]` (il tratto dove sopra la porta c'è il cielo), `"cintura": [[y, z], [y, z]]`
  (1,5-2 cm sotto il filo alto), `"pannello": [r, g, b]`. La linea in alto corre sul filo della porta, 1-2 mm sopra. Niente vetro, niente
  battuta lassù; il rivestimento della vasca davanti alla porta lo toglie il convertitore, se guarda verso il centro e sta entro 13 cm dal pannello.
  Plancia: unico pezzo da un fianco all'altro con `"traverse": "scocca"`, staccata di mezzo millimetro dalla lamiera, se no viene tagliata.
- **Officina**: la ricetta disegna solo il solco della portiera (`solco_vista`) e lascia lo sportello **attaccato** alla
  scocca, coi vetri `Glass_Driver`/`Glass_Passanger` (deflettore compreso). Niente pezzi `Door_*` tagliati nella ricetta.
- Se cambia la carrozzeria di un'auto (ricetta rifatta, zip nuovo, `lunghezza` diversa) la linea va riletta: è in
  metri sul modello finito. È successo con l'Ape.

## Prima di dire "fatto"

- Guarda `sportelli_<id>.png`. Il cielo è verde e il retro delle facce non si disegna: **verde dentro l'auto o nella
  giuntura = buco nel gioco**. Un render che mostra il retro delle facce nasconde proprio questi difetti.
- `controlla`: la vernice coperta da altro deve stare sotto i 20 raggi; con `"fessura"` 60-180, è la riga scura.
- Livrea dipinta: la scritta deve restare intera a sportello chiuso e girare con lui da aperto (serve
  `view_layer.update()` dopo aver spostato l'origine, il convertitore lo fa già).
- Facce larghe meno di 0,05 mm nate dal taglio hanno la normale a caso e macchiano le vicine: si buttano (`_filo`).
- Su quelle facce Blender ogni tanto restituisce una normale d'angolo **a caso** (numeri enormi, NaN), una conversione su
  dieci: la fodera ci si appoggiava e una linea attraversava il cielo. Le normali d'angolo si leggono sempre con
  `sportelli.normale_buona`. Un guasto che va e viene si cerca ripetendo la conversione 40 volte, non una.
- Il convertitore salva le normali prima di spostare e scalare i pezzi e le rimette dopo (`normali_salve`,
  `rimetti_normali`): Blender da solo le storce, e sulla vernice restano macchie scure.
- Linguetta grigia che spunta sopra la porta aperta: era la paretina del foro del vetro costruita su schegge di pelle fuori
  dalla linea. Corretto in `_cornice` (dicembre 2026) e rigenerate le auto
  che l'avevano.
- `controlla` riconverte l'auto da sé: per confrontare due versioni di `sportelli.py` serve una copia dello script vecchio
  (`git show HEAD:Modelli/sportelli.py`), non due FBX.
- Infittire i punti del bordo (45 mm) non chiude i forellini sulle pieghe della fiancata: seghetta il bordo (provato
  sulla 541).
- Righina chiara davanti al finestrino a porta chiusa: era il davanzale del pannello che usciva dalla pelle dove l'auto si
  stringe (401). Corretto in `_pannello`: davanti e dietro al vetro resta sotto la lamiera. Le auto fatte prima non sono state rigenerate.
- Una ricetta con le fessure solo colorate (`fondo=0`) non ha solchi da seguire: la linea si calcola dai punti della ricetta
  (scalati e centrati come fa il convertitore), non con `segui`.
- Due materiali con lo stesso nome (`interni_porta.001`) sfasano gli indici nell'FBX: uno solo per i due sportelli.
- Sportelli apribili solo i due davanti; bus e scooter 462 non ne hanno. Dopo aver rifatto gli FBX l'utente lancia in
  Unity `Salento > Veicoli: estrai le texture dai modelli`.
