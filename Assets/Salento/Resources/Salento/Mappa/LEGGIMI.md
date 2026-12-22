# Icone della mappa

Le icone delle due mappe (minimappa e mappa grande) sono prese da due raccolte libere, tutte e due **CC0** (nessun obbligo):

| Raccolta | Da dove | Versione |
|---|---|---|
| Maki (Mapbox) | github.com/mapbox/maki | 8.2.0 |
| Temaki (Rapid) | github.com/rapideditor/temaki | 5.13.0 |

I disegni originali, col nome cambiato in italiano, stanno in `Tools/sorgenti/icone_mappa/`. `icone.png` (8 x 8 caselle da 64 px) e
`icone.json` (i nomi, nell'ordine delle caselle) li fa `python3 Tools/genera_icone_mappa.py`. Quale icona va a che cosa è in
`Scripts/Missions/SalentoMinimap.Grande.cs`.
