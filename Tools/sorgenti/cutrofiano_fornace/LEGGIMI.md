# Fornace delle ceramiche di Cutrofiano — note

Ricetta: `Modelli/cutrofiano_fornace.py`. È un luogo **inventato**, fatto come le vecchie fornaci a legna dei paesi di ceramisti: nessuna bottega vera
copiata, nessuna foto usata. Le scritte «ANTICA FORNACE» e «CERAMICHE» non sono di nessuno; il gallo dei piatti è disegnato dallo script (`galletto`).
Da qui partono cinque missioni: `c2_03_la_guardiania`, `c2_04_materiale_inerte`, `c2_05_la_marmotta`, `c4_05_la_cava`, `s_cutrofiano_pignate`.

## Che cosa si sa di vero
Lette nei riassunti di una ricerca, da ricontrollare: a Cutrofiano la ceramica si fa da secoli e c'è un museo comunale della ceramica; nelle vecchie
fornaci il fuoco stava in basso e i vasi in una camera sopra, un po' rialzata; «cutrubbi» sono i contenitori di terracotta.
Misure, forma del forno, ciminiera, bottega e vasche sono **inventate**.

## Posizione
- Il punto di prima (60, -50) cadeva dentro un grande palazzo vero di Piazza Cavallotti, che il gioco cancellava per farle posto. Ora il palazzo resta.
- Posto nuovo: un campo vuoto vero (foto aeree 2016 e 2019) all'ingresso nord-ovest del paese, fra Via Sogliano Cavour e Via Generale Dalla Chiesa.
  Punto (-107, 393,4) metri est, nord dal centro del paese; `heading` 259,4: il cancello guarda la via.
- Nella ricetta `x` va a destra di chi guarda il cancello dalla via e `d` verso la via:
  **est = -0,184x + 0,983d, nord = 0,983x + 0,184d**. In `arredi` e `muretti` si scrive `x,-d`.
- `clearArea` copre tutto il recinto; a tramontana il lotto lo chiude il muretto a secco del campo `muretti`.

## Misure
Lotto 53 x 46 m; cancello largo 6,4 m con la tabella a 4,5 m da terra; forno di 6,6 m su un basamento alto 1,5 m; ciminiera di 15,5 m;
bottega 12,2 x 9 m; laboratorio e portico lunghi 24 m; cortile libero di circa 18 x 26 m.

## Punti delle missioni (est, nord dal luogo)
Partenza (-6,4, -1,2), subito dentro il cancello; la persona che parla (-9,7, -0,4); camion e camioncino (-16,2, 2,6), Alfa (-14,2, 2,4),
furgone delle pignate (-11,7, -7,9), tutti col muso verso il cancello. Gli `offset` non girano con `heading`: se si sposta il luogo vanno rifatti.
«Le pignate»: il posto nuovo è circa mezzo chilometro più lontano da Maglie, quindi il tempo passa da 330 a 390 secondi (stimato, da provare).

## Peso
67 mila triangoli (quasi due terzi sono vasi), 25 mila da lontano, 1.776 di collisioni. Da lontano nelle stanze spariscono vasi e attrezzi (`lod1_dentro`).

## Controllato
- Con le collisioni del modello: camion largo 3 m dal cortile alla via, giro del cortile in auto, bottega, laboratorio, essiccatoio, portico, sei arcate,
  scala del forno su e giù, camera dei vasi, legnaia, vasche; punti delle missioni liberi; nessuna fessura nelle stanze; foto aerea; terreno in piano.
- **Non provato in gioco.**
