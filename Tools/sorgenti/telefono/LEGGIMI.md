# Il telefono

Le usa `python3 Tools/genera_telefono.py` per fare `Resources/Salento/Hud/telefono_*`.

| Cartella | Che cosa | Da dove |
|---|---|---|
| `icone/` | simboli dello schermo e dei pulsanti | [Phosphor Icons](https://phosphoricons.com), versione piena, licenza MIT (`icone/Phosphor-MIT.txt`), scaricate il 24/12/2026 |
| `facce/` | i volti di chi chiama, su fondo trasparente | foto dei personaggi del gioco: `blender -b --python Tools/ritratti_telefono.py`. Vanno rifatte se il personaggio cambia |

Una faccia nuova: si aggiunge il personaggio in `ritratti_telefono.py`, poi `genera_telefono.py volti` e una riga in `facce` di
`Resources/Salento/telefono.json`. Il file nuovo in `Hud/` vuole il suo `.meta` (lo scrive lo script).
