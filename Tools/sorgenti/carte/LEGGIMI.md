# Carte da briscola

`01.jpg` … `40.jpg` e `retro.jpg`: scansioni di un mazzo napoletano fatte da **Trocche100** (Wikipedia in italiano), rilasciate nel
**pubblico dominio**, da Wikimedia Commons, categoria [Naples deck](https://commons.wikimedia.org/wiki/Category:Naples_deck). Rimpicciolite a 480×793.

Ordine: 01-10 denari, 11-20 coppe, 21-30 spade, 31-40 bastoni; dentro ogni seme asso, 2 … 7, fante, cavallo, re.

`legno_tavolo.jpg`: "Wood Table Worn" di [Poly Haven](https://polyhaven.com/a/wood_table_worn), CC0, per `Tools/modelli/tavolo_briscola.py`.

`python3 Tools/genera_carte.py` ne fa il foglio del gioco (`Resources/Salento/Carte/carte.png`): toglie nome e marchio del fabbricante
dalle carte che li portano (asso e quattro di denari, quattro di coppe), scalda la carta e aggiunge rovescio, banconote e quaderno.

`soggetto_*.png`: foto dei modelli del gioco (`Tools/soggetti_banconote.py`) che diventano le incisioni delle banconote della Banca Impopolare Pugliese:
ulivo (5), Torre dell'orologio di Galatina (10), faro di Punta Palascia (20), guglia di Soleto (50), Santa Croce (100).
