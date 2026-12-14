# Armi e comandi

Leggilo quando tocchi armi, sparo, bilanciamento dei danni, tastiera, mouse o pad.

**Armi** (`Core/Weapons.cs`, sparo in `Ped.Fire`). Le armi **non** stanno in un JSON: sono un dizionario C# in
`Weapons.cs`, e i valori si cambiano lì.

I punti qui sotto sono **regole per il codice nuovo**, non la descrizione di quello che c'è. Oggi la cadenza è
`m_nextShot = Time.time + w.interval` e il colpo parte da un punto fisso a 1,38 m dai piedi: non correggerli di passaggio
se l'utente non l'ha chiesto, ma dillo se c'entrano con il difetto.

- Le armi sono dati (`damage`, `range`, `interval`, `pellets`, `spread`). Per bilanciare, calcola la tabella dei
  **secondi per uccidere**: `(colpi necessari − 1) × interval`, per ogni arma contro la vita dei bersagli. Si corregge
  la tabella, non un numero alla volta; il colpo alla testa vale ×1,75.
- **Cadenza indipendente dagli FPS**: il colpo successivo si programma con `prossimo += interval`, non con
  `prossimo = adesso + interval`, che butta via il resto del frame. La mitraglietta (0,09 s) a 30 FPS perderebbe colpi.
- **Terza persona**: un raggio dalla camera trova il punto mirato, poi il colpo parte dalla canna verso quel punto,
  così un riparo davanti all'arma blocca davvero.
- **Rinculo** come scostamento che torna a zero, non scritto nell'angolo di visuale (altrimenti lotta col giocatore).
- **Nemici**: 0,3-0,6 s prima del primo colpo dopo averti visto, e i primi colpi imprecisi. Senza, sembrano barare.
- Campi nuovi (calo del danno con la distanza, rinculo) vanno nella struttura `Weapon`, non in `if` sparsi per arma.

**Comandi** (`Core/Comandi.cs`, vecchio Input Manager: non aggiungere il pacchetto Input System):

- Il gioco legge tastiera e pad attraverso `Comandi`: una lettura nuova va lì, con il suo equivalente per il pad,
  non come `Input.GetKey` in mezzo al codice di gioco.
- **Levette**: zona morta radiale (sul vettore intero, non per asse, che taglia le diagonali), poi una curva di
  risposta separata dalla sensibilità.
- **Mouse e levetta non sono la stessa cosa**: lo spostamento del mouse è già una distanza e non va moltiplicato per
  `deltaTime`; la levetta è una velocità e sì.
- **Premuto ora o tenuto**: azioni singole (sali, spara un colpo, conferma) sul fronte, azioni continue (gas, mira)
  sullo stato. Scambiarle dà ripetizioni a ogni frame o comandi persi.
- **Pressioni in anticipo**: un comando arrivato un attimo prima che sia valido si tiene per 0,1-0,2 s di tempo di
  gioco (non di orologio: in pausa non deve scadere) e si consuma una volta sola.
- **Scritte a schermo**: mostra il tasto del dispositivo usato per ultimo (`Comandi.PadInUso`), senza riavvio.
