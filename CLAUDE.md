# Salento Stories

Gioco open-world in Unity 6 ambientato nel Salento (il repository si chiama ancora GTA-Galatina). L'utente non scrive codice e non
modella a mano: chiede in italiano, spesso dal telefono, e guarda il risultato in immagini o giocando.
Rispondi in italiano, con parole semplici, e mostra anteprime quando c'è qualcosa da vedere.

## Dove sta cosa

| Cosa | Dove | Skill da usare |
|---|---|---|
| Codice di gioco (C#, namespace `Salento.*`) | `Assets/Salento/Scripts/` | `salento-unity` |
| Mondo: paesi, strade, luoghi | `Assets/Salento/Resources/Salento/world.json`, `towns/` | `salento-mondo` |
| Missioni e dialoghi (JSON) | `Assets/Salento/Resources/Salento/missions/` | `salento-missioni` |
| Dialetto salentino | battute nelle missioni, radio, passanti (`frasi_salento.json`) | `salento-dialetto` |
| Modelli 3D (script Blender) | `Modelli/`, `Tools/`, esportati in `Assets/Salento/Modelli/` | `salento-modelli-3d`; monumenti ai caduti e statue anche `salento-monumenti-statue` |
| Insegne, stemmi delle marche, loghi | `Tools/stemmi.py`, `Tools/insegne_galatina.py`, `Tools/grafiche_ia/` | `salento-grafiche` |
| Documenti | `Docs/Salento/` (`STILE.md`, `STORIA.md`, `MISSIONI.md`, `MODELLI_ELENCO.md`...) | |

Carica la skill del tema **prima** di toccare i file: contiene regole che dal codice non si vedono.
Le altre skill in `.claude/skills/` sono generiche e in inglese: quando usarle e cosa cambia qui è scritto in
`salento-unity/skill-generiche.md`. Le regole `salento-*` vincono sempre.

## Dove stai lavorando

Controlla una volta, all'inizio: `command -v blender python3`.

| | PC dell'utente (Windows) | Sessione cloud (Linux) |
|---|---|---|
| Python | Non c'è: gli script si lanciano con Blender (`"$B" -b --python <script> -- <argomenti>`) | `python3`, con numpy e pillow |
| Blender 4.4 | `B="/c/Program Files/Blender Foundation/Blender 4.4/blender.exe"` | `B=blender`, se l'ambiente del progetto lo installa; se manca, dillo invece di scaricarlo ogni volta |
| Unity 6000.6.3f1 | Installato; compilazione in batch (vedi `salento-unity`) | Non c'è. Con gli strumenti UnityMCP usa quelli (`read_console`, `run_tests`...); se rispondono "No Unity Editor instances found" l'editor non è collegato: il C# si compila lo stesso (qui sotto), ma di' che non hai provato niente in Unity |
| File pesanti (`.blend`, `.fbx`, `.glb`, `.bin`) | Presenti | Segnaposto Git LFS da 130 byte: `git lfs pull --include="<percorso>"` solo per quelli che servono |

## Controlli prima di dire "fatto"

```bash
python3 Tools/validate_salento.py        # dati di gioco: deve finire con "0 errori"
python3 Tools/controlla_dialetto.py -a   # dialetto: "0 errori"; gli avvisi si guardano uno a uno
```

Sul PC dell'utente gli stessi con `"$B" -b --python-exit-code 1 --python Tools/<script>.py` (argomenti dopo `--`).
Girano da soli, col controllo del C#, su ogni pull request e a ogni push su `main` (`.github/workflows/controlli.yml`).
Per il codice C#: compila, o di' chiaramente che non hai potuto compilare. Nelle sessioni cloud:
`bash Tools/librerie_unity.sh` (una volta, qualche minuto) e poi `python3 Tools/compila_csharp.py`: "C#: 0 errori".

## Regole fisse

- **Dati prima del codice**: missioni, luoghi, veicoli e personaggi si cambiano nei JSON.
- **Stile PS2 con misure vere** (`Docs/Salento/STILE.md`). Niente persone, clan o marchi reali.
- **README**: è corto apposta. Se cambia qualcosa che si vede o si usa, aggiorna nello stesso commit la pagina di dettaglio
  (`Docs/Salento/COSA_CE.md`, `COMANDI.md`, `STRUTTURA.md`, `CREDITI.md`); `README.md` solo per numeri, requisiti e novità grosse.
- **Modelli**: aggiorna `Docs/Salento/MODELLI_ELENCO.md` nello stesso commit quando fai, rifai o togli un modello.
- **Prima di pushare fai `git fetch`**: altre sessioni lavorano in parallelo e toccano gli stessi file (README, elenchi).
- Asset esterni solo CC0 o con licenza compatibile, annotati dove dice la skill dei modelli.
