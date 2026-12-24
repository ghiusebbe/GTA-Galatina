# Cappella di San Paolo (Galatina): fonti

La cappella delle tarantate non è una chiesetta isolata, com'era nel primo modello (inventato): è una stanza al piano terra di
**Palazzo Tondi-Vignola** (poi Congedo), corso Garibaldi. Perciò il modello è il palazzo intero, con la cappella, l'androne e la
corte del pozzo in cui si entra. Tutto geometria (`Modelli/galatina_cappella.py`), niente foto incollate: 68.557 triangoli da
vicino, 17.001 da lontano, 344 per le collisioni.

- **Pianta e posto**: ortofoto della Regione Puglia (SIT Puglia). Il palazzo è largo 14,8 m: è la misura che dà la scala. Altezza
  14,4 m dal DBT della Regione. Il punto in `world.json` sta 1 m davanti alla porta della cappella.
- **Facciata**: cinque foto (in bianco e nero) dai siti qui sotto, usate solo come riferimento.
- **Notizie, interno e pozzo**:
  - <https://www.visitgalatina.it/it/scopri-galatina/cosa-vedere-a-galatina/i-palazzi/44-palazzo-tondi-vignola.html> e, sullo
    stesso sito, `/le-chiese/12-chiesa-di-san-paolo.html`;
  - <https://interregaismart.regione.puglia.it/-/palazzo-tondi-vignola> (Regione Puglia; foto `regione` in `misure.json`);
  - <https://fondoambiente.it/luoghi/chiesa-di-san-paolo-galatina> (FAI: una stanza sola, volta a crociera, altare tardo barocco);
  - thesecretexplorer.com (il quadro), Komoot (foto di interno e pozzo);
  - Wikimedia Commons, "Pozzo di San Paolo Galatina.jpg" (autore e licenza non letti).

## Come sono state prese le misure

Cinque foto risolte insieme con `Tools/fotocamera_foto.py`: scarto medio 1,2-3,4 pixel. I punti "gemelli" sono segnati separati a
destra e a sinistra, perché il palazzo non è simmetrico. Poi il modello è stato visto dalle stesse fotocamere: così si è ridotta
la sporgenza dei timpani delle finestre (da 44 a 31 cm).

## Stimati o plausibili

- **Quale porta è la cappella**: quella di destra (civico 5). È una deduzione: nelle foto è l'unica aperta e ha accanto il
  cartello della chiesa. Sull'altra (civico 9) c'è la data A.D. MDCCXCV (1795).
- **Interno**: arredi e colori dalle foto; le misure della stanza e il punto in cui sta il pozzo dietro l'altare sono stimati.
- **Corte, retro, tetti**: posizione dall'ortofoto, disegno e altezze stimati.
- **Colori della facciata**: pietra leccese delle altre chiese di Galatina, perché le foto sono in bianco e nero.
- **Quadro e affresco**: disegnati dallo script guardando soggetto e colori degli originali; non sono copie.
- Vasi, sedie e testo del cartello sono arredo di tipo.

## Le case attorno

Nei dati del paese (`towns/galatina.json`, edifici 644-647) il palazzo era dentro un isolato unico: è stato tolto il suo rettangolo
vero, ruotato con la strada. In coordinate del paese l'angolo sud della facciata è (1,7; -48,1), quello nord verso (-13,9; -14,3); largo
14,8 m, profondo 22,5 m. La striscia di 7,2 m a nord è alta 10 m, come la casa bassa della foto. Il taglio fatto a mano si era
perso il 23/12/2026 (`riempi_isolati.py` aveva riempito il "vuoto" con due case, davanti all'altare): ora la pianta del palazzo è nella `clearArea`
del luogo, in `world.json`, che gli strumenti e il gioco rispettano. Non toglierla.

Il prefab è quello di prima, collegato allo stesso FBX: il modello nuovo non è ancora stato visto in gioco.
