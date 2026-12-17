# Banchi di prova: i risultati misurati

Ogni giro: un'auto della serie rifatta da zero dai riferimenti di internet, confrontata **solo alla fine** con
`Tools/confronta_modelli.py` (SKILL.md, punto 6). Obiettivo: sagome ≥ 95%, mediana delle distanze ≤ 1 cm, 80%
della superficie entro 3 cm. Finora l'obiettivo sulle distanze non è mai stato raggiunto, e ogni volta più di
metà dello scarto veniva da misure sbagliate **della serie**: per questo conta di più il controllo sul disegno
(punto 5) e sulla scheda.

| Giro | Nostra | Serie | Disegno (px/m) | Sul disegno: fianco / davanti / dietro / sopra | Contro la serie: sagome | Distanza mediana | Triangoli nostri / serie |
|---|---|---|---|---|---|---|---|
| 1 | Lancetta Epsilon (`lancetta_epsilon.py`) | `466` Asti Stradale '89 | getoutlines, 770 | n.d. | 93-96% | 2,2 cm (65-68% entro 3 cm) | 14.400 / 20.900 |
| 2 | Austena Mignon (`austena_mignon.py`) | `547` Lasley '67 | getoutlines 22816, 253 | 97,4 / 94,6 / 96,0 / 98,3 | 92,4 / 90,8 / 97,7 | 3,3 cm (44% entro 3 cm) | 12.600 / 21.000 |

## 1. Lancetta Epsilon contro la 466 (dicembre 2026)

Stesso ingombro (3,905 × 1,84 × 1,38 m). Lo scarto, diviso per zona:
- **larghezza, più di metà** (porte, minigonne, spalle, parafanghi): la nostra è 5-8 cm più larga per lato.
  Ai parafanghi la nostra fa 1,70 m come la scheda e la 466 1,58: lì sbaglia la serie. Alle porte la nostra fa
  1,68 m contro 1,62 della Delta normale: dal sopra era stata presa la larghezza delle minigonne (**errore
  nostro**, ora scritto in `attrezzi.md`);
- **altezze, un terzo** (tetto, cofano, muso): la nostra è 2-3 cm più alta. Il tetto nostro (1,38) sta nella
  scheda, quello della 466 (1,35) è basso;
- **ruote**: passo 2,46 il nostro, 2,52 la 466, 2,48 il vero;
- **pezzi mancanti**: spoiler sul tetto (il disegno ha solo un labbro: guarda anche le foto) e il sotto.

Cosa ha insegnato: il metodo a binari funziona (linee, vetri, fessure, fari e passaruota al loro posto); le
larghezze vanno lette da davanti e da dietro; serve un attrezzo per il sotto (fatto: `kit.sottoscocca`).

## 2. Austena Mignon contro la 547 (dicembre 2026)

Passo uguale (2,019 / 2,020). Quasi tutto lo scarto viene dalla serie, controllato con la scheda:
- **altezze**: la 547 ha il cofano 8 cm più basso sopra l'asse davanti (0,80 contro 0,88: la nostra segue il
  disegno al millimetro) e il tetto a 1,324 m, contro 1,35 della scheda (nostra 1,358);
- **ruote**: la 547 ha gomme da 0,472 m e carreggiata più larga di 4 cm per lato (è una Cooper coi parafanghi
  allargati); le nostre da 0,498 m tornano con la misura vera 5.20-10;
- **triangoli**: la 547 ne spende 7.000 in dettagli della scocca (fari supplementari, gocciolatoi, listelli) e
  4.200 nelle ruote (le nostre 765 l'una, sotto la serie).

Cosa ha insegnato: il metodo regge anche su un'auto tonda e piccola e con un disegno da 253 px/m; le viste di
uno stesso disegno possono avere scale diverse (corrette nella tavola); i vetri vanno letti come inviluppo
convesso; il fondo scuro si sceglie per posizione; il guscio dopo `alleggerisci`. Da qui sono nati
`tavola_disegno.py vetri / raccogli / foglio`, `Tools/officina_viste.py` e i pezzi comuni in fondo a `kit.py`.
