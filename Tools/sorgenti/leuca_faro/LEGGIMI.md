# Faro di Santa Maria di Leuca, fonti

Modello: `Tools/modelli/leuca_faro.py` (senza Blender: rifà forme e colori dentro l'FBX che c'era, con `Tools/fbx_modello.py`). Nessuna foto
vera nel modello né nel progetto: le foto sono servite solo per guardare e misurare. `Modelli/leuca_faro.blend` è il modello di prima: non esportarlo.

Il faro: progetto del 1864 (Achille Rossi), acceso il 6 settembre 1866, torre ottagonale bianca alta 47 m (48 per altre fonti), luce a 102 m sul mare, tre lampi ogni 15 secondi
(Wikipedia inglese; italia.it e ilpost.it parlano di torre ottagonale e 254 gradini).

| Fonte | Per che cosa |
|---|---|
| OpenStreetMap (© contributori OSM, ODbL) | pianta dell'edificio, 23,18 x 12,9 m, e orientamento |
| Ortofoto 2016, 2019 e 2023 (© Regione Puglia, SIT Puglia) | asse della torre, corpo che sporge verso il mare, finestre del retro, giardino, cancello |
| Carta Tecnica Regionale (SIT Puglia) | controprova delle altezze: edificio 9,9 m, torre 46,2 m sopra il suolo |
| Wikimedia Commons: "Faro di Santa Maria di Leuca 01" e "02" (Bernard Gagnon, CC0), "Santa Maria di Leuca Faro-3179" (Isiwal, CC BY-SA 4.0) | facciata, cornici, torre, lanterna |
| Wikimedia Commons, solo guardate: "Lighthouse Santa Maria di Leuca" e "2", "Leuca faro 2", "Santa Maria di Leuca lighthouse (288504345)", "SantaMariaDiLeucaLighthouse (48535391957)", "Faro di Santa Maria di Leuca 1", "Faro Santa Maria di Leuca - panoramio" e "(1)", "Il faro di Santa Maria di Leuca - panoramio" | fianchi, occhio tondo, cancellata |
| Wikimedia Commons: "Faro di Santa Maria di Leuca visto dal mare by Stephen Kleckner", solo guardata | lato mare: finestrelle della scala, corpo di mezzo, finestra piccola |

## Misure

Punto di vista e lunghezza focale delle foto ricavati dalla pianta di OpenStreetMap; ogni anello della torre misurato su più foto. Margine:
pochi centimetri sulla facciata, circa 1 m sull'altezza totale (la lanterna finisce a 50 m nel modello, le fonti dicono 47-48).

- La porta guarda il piazzale, a nord; la torre sta 10 m più indietro, verso il mare. Il modello di prima era girato al contrario.
- Edificio: marcapiano a 3,8-4,1 m, cornicione a 8-8,45, parapetto a 9,58.
- Torre: ottagono regolare con una faccia verso la porta; larga 6 m alla base, 5,5 all'inizio del fusto (14 m) e 4,7 in cima (40,6 m); ballatoio a 43,6 m.
- Lanterna: passerella di ferro a 45,8 m, vetri fino a 48, cupola grigia a spicchi, lente al centro della luce del gioco (46,9 m).
- Cancellata attorno al faro: 2,2 m, con il cancello aperto davanti alla porta (`CANCELLI` in `Tools/natura_paesi.py`), largo 3,2 m.

## Stimato

- Lato mare: dalla foto presa dal mare si vedono numero e fila delle finestrelle, non i dettagli; le due quote delle finestre del piano terra sono quelle della facciata.
- Fianco est: come quello ovest. Interno: non c'è.
- Vetri della lanterna trasparenti (niente facce), lente e antenne semplificate.
