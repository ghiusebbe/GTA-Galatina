# Piazza Salandra (Nardò): fonti

Modello tutto di geometria (`nardo_piazza()` in `Modelli/citta_salento.py`), senza foto proiettate.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL): piazza way 1088768948, Guglia dell'Immacolata way 417662337
  (gradini di 5,3 m di diametro), Chiesa di San Trifone way 417669855, Antico Palazzo di Città way 417666940, casetta
  del bar way 417668220.
- **Alzati**, foto di Wikimedia Commons usate solo come riferimento:
  - "Piazza Salandra Nardò.jpg" e "Piazza Salandra di Nardò, Lecce.jpg", di Lupiae, CC BY-SA 3.0;
  - "Nardò, Piazza Salandra.jpg", di John and Jane Doe, CC BY-SA 4.0 (Palazzo di Città di notte);
  - "Nardò - Guglia dell'Immacolata.jpg" e "... sotto al sole in pausa pranzo.jpg", di Deboracapuanoph, CC BY-SA 4.0;
  - "Nardò - Guglia dell'Immacolata - 2023-09-16 18-09-33 001.jpg", di Luigi.cl, CC BY-SA 4.0;
  - Paolo Monti, Servizio fotografico (Nardò, 1978), BEIC 6355672 e 6358352, CC BY-SA 4.0 (guglia dal loggiato,
    coronamento del Sedile).

Dalle foto: Guglia dell'Immacolata (pianta ottagonale; gradini tondi; corpo basso con stemmi a scudo e mensoloni a
voluta con mascherone sugli smussi; festone; quattro statue; corpo alto a pannelli scolpiti; cornice con volute, conchiglie
e quattro pinnacoli su vaso; cuspide a tre piani con riccioli; sfera e statua bianca con l'aureola di stelle; alta 19 m); Palazzo di Città (loggiato a sette arcate su colonne, piano nobile
con lesene, finestre a timpano, arcone centrale, orologio e torretta della campana); ala gialla accanto; Sedile (cubo di
carparo con arconi vetrati a grata su due lati, attico e coronamento con tre statue, volute e pinnacoli); San Trifone
(facciata a due ordini con lesene, portale, finestrone e fastigio); casa bianca col balcone tra Sedile e San Trifone;
casetta del bar; palazzo con gli arconi vetrati e la balaustra; casa rossa col balcone in fondo; panchine e lampioni.

Plausibili (non misurati o non visti bene): tutte le altezze (stimate dalle foto), numero e posizione di porte, finestre
e balconi delle case del perimetro, i fianchi degli edifici, il numero delle finestre del Palazzo di Città (tre, arcone,
due, orologio), gli intagli della guglia e delle facciate (resi con riquadri e modanature lisce), la posizione di
panchine, lampioni, tavolini e vasi. L'insegna del bar dice solo "BAR".

Fuori dal modello: la chiesa di San Domenico e la Fontana del Toro (stanno su Piazza San Domenico, a sud).

I fronti stanno 25 cm davanti al filo OSM e sono volumi profondi 7-9 m: così coprono le case che il gioco disegna da
OpenStreetMap dietro di loro. Il prefab `Landmarks/nardo_piazza.prefab` è scritto a mano (senza Unity): le collisioni
le mette `LandmarkBuilder` usando il pezzo `nardo_piazza_collider`.

Arredi: panchine, lampioni, tavolini e vasi di Poly Haven, CC0.

Gli arabeschi dei pannelli scolpiti sono una texture generata dallo script (`_intaglio_texture`), non copiata dalle foto:
il disegno vero è diverso. I lumi a muro a due globi sono messi dove sembrava verosimile.

Dettagli aggiunti dopo (tutti plausibili, non ripresi uno per uno dalle foto): infissi con traversi bianchi e persiane verdi,
portoni a due ante con specchiature, dentelli sotto i cornicioni, balaustrini e lumi appesi del Palazzo di Città, grata e croce
di San Trifone, grondaie, comignoli, vasi (potted_plant_01, Poly Haven CC0) e tavolini.
