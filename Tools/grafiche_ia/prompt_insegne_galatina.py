#!/usr/bin/env python3
"""
Prompt per Nano Banana delle insegne di Galatina (Tools/negozi_galatina.json) e larghezza vera di ognuna.
Scrive Tools/grafiche_ia/prompt_insegne_galatina.json; quando l'utente manda l'immagine n. X:
  python3 Tools/prepara_grafica.py <immagine> Tools/grafiche_ia/insegne/<id>.png --insegna <larghezza>
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CODA = ("Immagine vista perfettamente di fronte, piatta, che riempie tutta l'inquadratura. Niente muro intorno, "
        "niente persone, niente prospettiva. Aspetto da foto vera, materiali realistici, un po' rovinata dal sole "
        "del Sud Italia. Nessun marchio reale. Sfondo verde pieno #00FF00 dove l'oggetto non è rettangolare.")
NO_CATENA = " Non deve somigliare al logo o ai colori di nessuna catena di negozi vera."

# id: (formato, larghezza in metri, descrizione dell'insegna)
INSEGNE = {
 "real_bicchiere_salentino": ("21:9", 2.6, "Tavola di legno d'ulivo verniciata scura con lettere in ottone in rilievo, corsivo elegante \"Bicchiere Salentino\", un piccolo calice inciso, sotto in stampatello piccolo \"vini · aperitivi\"."),
 "real_paradiso_3_0": ("21:9", 3.2, "Cassonetto luminoso in plexiglass bianco latte con bordo in alluminio, scritta moderna verde foglia \"PARADISO 3.0\" con una piccola ala stilizzata, sotto \"caffè · cornetti · pasticciotti\"."),
 "real_vanitoso": ("21:9", 3.0, "Lettere singole in metallo verniciato verde bottiglia con bordino dorato, corsivo elegante \"Caffè Vanitoso\", con uno specchietto ovale stilizzato al posto della o."),
 "real_cupido": ("21:9", 3.2, "Fascia in vetro dipinto color crema dentro una cornice di legno laccato bordeaux, corsivo bordeaux \"Pasticceria Cupido\" con un piccolo arco e freccia dorati, sotto \"pasticciotti · dolci salentini\"."),
 "real_anima___pancia": ("1:1", 0.9, "Insegna a bandiera: pannello di legno viola scuro appeso a una staffa di ferro battuto nero, scritta serif crema \"Anima & Pancia\" con un cuore e una forchetta incrociati."),
 "real_madò": ("21:9", 2.4, "Grandi lettere in ferro corten arrugginito \"MADÒ\" con l'accento ben visibile, illuminate da due faretti a collo di cigno, piccolo \"caffè\" in corsivo bianco sopra."),
 "real_cose_costose": ("21:9", 3.0, "Pannello di marmo bianco venato con lettere sottili in ottone lucido \"Cose Costose\", un piccolo diamante stilizzato, sotto \"oro · argento\"."),
 "real_uvs": ("21:9", 3.2, "Grande cassonetto luminoso di catena d'abbigliamento: fondo grigio antracite, lettere bianche spesse bastoni \"UVS\", sottile striscia arancione in basso." + NO_CATENA),
 "real_il_nido_della_taranta": ("21:9", 3.2, "Tavola di legno grezzo con scritta dipinta a mano in stile tradizionale \"Il Nido della Taranta\", un ragno stilizzato e un tamburello dipinti, colori rosso pompeiano e senape, sotto \"cucina salentina\"."),
 "real_cielo": ("21:9", 3.0, "Lettere singole in plexiglass azzurro retroilluminato, bastoni sottile e minimale \"CIELO\", su fascia bianca liscia."),
 "real_dekko": ("1:1", 0.7, "Insegna rotonda a bandiera in legno dipinto senape appesa a una staffa di ferro, lettere tonde marroni \"Dekko\" e un pacchetto regalo con fiocco."),
 "real_virgola": ("21:9", 2.8, "Pannello in alluminio composito viola con una grande virgola gialla e la scritta bianca minuscola \"virgola\", sotto \"cartoleria · scuola\"."),
 "real_scalone": ("21:9", 3.2, "Insegna storica anni '60: lettere in vetro opalino bordeaux su fondo crema dentro una cornice di legno scuro, \"Pasticceria Scalone\", colori un po' sbiaditi."),
 "real_frisella_corner": ("21:9", 2.8, "Cassonetto luminoso verde ulivo, scritta bianca grassa e arrotondata \"FRISELLA CORNER\", una frisella con pomodorini disegnata, sotto \"friselle · pizzi · pane\"."),
 "real_chalet_dei_gerani": ("21:9", 3.2, "Insegna in legno chiaro da chalet con bordi intagliati, corsivo verde scuro \"Chalet dei Gerani\", gerani rossi dipinti ai lati."),
 "real_stretto": ("21:9", 2.6, "Lettere scatolate nere lucide, carattere altissimo e molto stretto \"STRETTO\", su fascia rosa cipria."),
 "real_l_albero_di_osiride": ("1:1", 0.8, "Pannello quadrato blu notte con un albero stilizzato in foglia d'oro e la scritta serif dorata \"L'Albero di Osiride\", sotto \"idee regalo\"."),
 "real_fiordipagina": ("21:9", 3.0, "Fascia di legno verniciato verde petrolio, lettere dipinte crema \"Fiordipagina\" con un fiore che nasce da un libro aperto, sotto \"libri · eventi\"."),
 "real_terre___sapori_alimentari": ("21:9", 3.2, "Tavola di legno di recupero con scritta impressa a fuoco \"TERRE – Sapori Alimentari\", spighe di grano e rametti d'ulivo, sotto \"prodotti tipici salentini\"."),
 "real_la_tana_della_volpe": ("1:1", 0.8, "Insegna a bandiera in ferro battuto con una volpe sagomata in lamiera e una targa rossa \"La Tana della Volpe\"."),
 "real_carapace": ("21:9", 3.2, "Cassonetto luminoso color crema con scritta bastoni marrone cuoio \"CARAPACE\" e una piccola valigia stilizzata, sotto \"borse · valigie · accessori\". Niente tartarughe." + NO_CATENA),
 "real_favola": ("21:9", 2.6, "Fascia blu notte con scritta serif crema \"Favola\" e stelline dorate, sotto \"libri · eventi\"."),
 "real_orobella": ("21:9", 3.0, "Lettere in acciaio lucido, serif elegante molto spaziato \"OROBELLA\", su pannello bianco opaco."),
 "real_pizza_follia": ("21:9", 3.2, "Insegna al neon rosso e verde su pannello nero, corsivo \"Pizza Follia\" e uno spicchio di pizza al neon, tubi e supporti visibili."),
 "real_vento": ("21:9", 3.2, "Cassonetto luminoso turchese, scritta bianca moderna grassa \"VENTO\" con tre linee curve d'aria, sotto \"smartphone · ricariche\". Niente arancione." + NO_CATENA),
 "real_soraurora": ("21:9", 3.2, "Cassonetto luminoso bianco con plexiglass un po' ingiallito, scritta rossa arrotondata \"Rosticceria Soraurora\" e un sole arancione che sorge, sotto \"pizze · rustici · panzerotti\"."),
 "real_teatro_averno": ("21:9", 3.2, "Insegna monumentale: lettere in ottone su fascia di pietra leccese, serif classico \"GALLERIE TEATRO AVERNO\", due maschere teatrali in rilievo ai lati."),
 "real_partenopea": ("21:9", 2.8, "Fascia dipinta rosa antico, corsivo bordeaux in stile napoletano \"Pizzeria Partenopea\", un Vesuvio stilizzato."),
 "real_pilastri": ("21:9", 2.6, "Lettere scatolate in legno scuro \"Bar Pilastri\" con due colonnine disegnate ai lati, su fascia color terra."),
 "real_il_cantafavole": ("1:1", 0.8, "Insegna a bandiera in legno dipinto ocra con un cantastorie che regge un libro, scritta \"Il Cantafavole\"."),
 "real_della_via": ("21:9", 2.6, "Fascia di intonaco crema con scritta dipinta a mano in bordeaux \"Bar della Via\", stile anni '70, vernice scrostata."),
 "real_lo_sperone": ("1:1", 0.8, "Insegna da pub a bandiera in legno scuro con uno sperone da cavaliere dorato e la scritta in stile vittoriano \"Lo Sperone\", sotto \"birre · panini\"."),
 "real_il_pagliaio": ("21:9", 3.0, "Tavola di legno blu scuro con un covone di paglia dorato dipinto e lettere crema \"Il Pagliaio\"."),
 "real_tuttocento": ("21:9", 3.2, "Cassonetto luminoso giallo vivo un po' scolorito, lettere rosse grasse \"TUTTOCENTO\", sotto \"casalinghi · regali\"."),
 "real_corte_della_brace": ("21:9", 3.0, "Lettere in ferro nero \"Corte della Brace\" con una fiamma ritagliata in rame, montate su un pannello di intonaco chiaro."),
 "real_del_campanile": ("21:9", 2.8, "Fascia bordeaux con un campanile stilizzato dorato e la scritta crema \"Caffè del Campanile\", sotto \"caffè · souvenir\"."),
 "real_santa_cristina": ("21:9", 2.8, "Targa in maiolica dipinta a mano, bianca e blu, \"Trattoria Santa Cristina\" con decori di limoni e foglie."),
 "real_civico_11": ("1:1", 0.6, "Targa quadrata in ottone spazzolato su pannello verde scuro, grande numero \"11\" e scritta \"Civico\", sotto \"cucina salentina\"."),
 "real_degli_orsetti": ("21:9", 2.8, "Fascia azzurra con un orsetto simpatico che tiene una focaccia, lettere tonde \"Focacceria degli Orsetti\"."),
 "real_salento_sogno_case": ("21:9", 3.2, "Cassonetto luminoso bianco con scritta verde \"Salento Sogno Case\", una casetta col tetto e un sole, sotto \"case nel Salento\"."),
 "real_domo": ("21:9", 2.8, "Pannello blu notte con un paio di occhiali stilizzati e grandi lettere bianche \"DOMO\", sotto \"foto · ottica\"."),
 "real_bacca": ("21:9", 2.8, "Lettere scatolate rosso bacca \"BACCA\" su fascia verde petrolio, con un rametto di bacche, sotto \"pizzeria con cucina\"."),
 "real_arrostipizza": ("21:9", 3.2, "Cassonetto luminoso rosso con plexiglass ingiallito, lettere gialle grasse \"ARROSTIPIZZA\" e uno spiedo stilizzato, sotto \"pizze · rustici · panzerotti\"."),
 "real_galenica_leccese": ("21:9", 2.8, "Pannello verde salvia con un mortaio e foglie d'erbe, serif \"Galenica Leccese\", sotto \"erboristeria · cosmesi\"."),
 "real_vento_quattro": ("21:9", 3.2, "Cassonetto luminoso turchese con un grande \"4\" bianco e la scritta \"VENTO QUATTRO\", sotto \"telefonia · internet\". Niente arancione." + NO_CATENA),
 "real_coniglio_s": ("21:9", 2.8, "Cassonetto luminoso verde mela con un coniglietto stilizzato e la scritta bianca \"CONIGLIO'S\", sotto \"smartphone · ricariche\"."),
 "real_ponento": ("21:9", 3.0, "Tavola dipinta a mano verde con frutta colorata, \"Frutta e Verdura Ponento\" in lettere da bottega."),
 "real_zona_libera": ("21:9", 2.6, "Lettere in ferro bianco \"Zona Libera\" su pannello marrone scuro, sotto \"cucina salentina\"."),
 "real_bestie_house": ("21:9", 3.0, "Fascia ocra con impronte di zampe, silhouette di cane e gatto e la scritta marrone grassa \"BESTIE HOUSE\", sotto \"tutto per gli animali\"."),
 "real_viva_minerva": ("21:9", 2.8, "Fascia rosso pompeiano con una civetta dorata e la scritta serif crema \"Viva Minerva\", sotto \"libri · eventi\"."),
 "real_muscarda": ("21:9", 3.0, "Cassonetto luminoso crema con lettere rosse \"Rosticceria Muscarda\" e un panzerotto disegnato."),
 "real_muscara": ("21:9", 2.8, "Insegna anni '50 in lamiera smaltata color pastello, un cono gelato e il corsivo rosa e menta \"Cremeria Muscara\", sotto \"gelati · spumoni · creme\"."),
 "real_stazione": ("21:9", 3.0, "Pannello viola scuro con un orologio tondo da stazione a sinistra e lettere bianche \"Bar Stazione\"."),
 "real_ginnastica": ("21:9", 3.0, "Fascia blu con scritta bianca \"Caffè Ginnastica\" e, a sinistra, il cartello rettangolare blu con la grande T bianca dei tabacchi, sotto \"sali e tabacchi · caffè\"."),
 "real_dak": ("21:9", 3.2, "Grande cassonetto luminoso bianco di supermercato, lettere squadrate verde bosco \"DAK\" con un carrellino stilizzato, sotto \"spesa di tutti i giorni\"." + NO_CATENA),
 "real_il_loggiato": ("21:9", 3.0, "Lettere in ottone \"Il Loggiato\" su lastra di pietra leccese con tre archetti incisi."),
 "real_non_solo_selfie": ("21:9", 2.8, "Pannello blu con una macchina fotografica stilizzata e la scritta bianca \"Non Solo Selfie\", sotto \"stampe · fototessere\"."),
 "real_la_guglia": ("21:9", 2.8, "Fascia verde scuro con una guglia stilizzata dorata e la scritta crema \"Pizzeria La Guglia\"."),
 "real_desper": ("21:9", 3.2, "Grande cassonetto luminoso blu notte di supermercato, lettere bianche \"DESPER\" con una stella gialla, sotto \"spesa di tutti i giorni\". Niente rosso, niente verde, niente alberi." + NO_CATENA),
 "real_riva": ("21:9", 2.8, "Fascia verde acqua con un'onda stilizzata e il corsivo bianco \"Pasticceria Riva\", sotto \"pasticciotti · dolci salentini\"."),
 "real_conat": ("21:9", 3.2, "Grande cassonetto luminoso di supermercato verde e bianco, lettere tonde \"CONAT\", sotto \"spesa di tutti i giorni\". Niente rosso e niente giallo." + NO_CATENA),
 "real_valle_del_re": ("21:9", 3.0, "Tavola di legno di botte con una corona e un grappolo d'uva dorati, scritta \"Cantine Valle del Re\", sotto \"prodotti tipici\"."),
 "real_fiorentina": ("1:1", 0.8, "Insegna a bandiera in ferro battuto con un grappolo d'uva e una botticella, targa \"Cantina Fiorentina\", sotto \"vini del Salento\"."),
 "real_katy": ("21:9", 2.4, "Insegna al neon anni '80, corsivo rosa \"Katy Bar\" su pannello nero, tubi e supporti visibili."),
 "real_eurospan": ("21:9", 3.2, "Grande cassonetto luminoso rosso di discount, scritta bianca corsiva veloce \"EUROSPAN\" con una stellina bianca, sotto \"spesa di tutti i giorni\". Niente blu e niente giallo." + NO_CATENA),
 "real_cristallo": ("21:9", 2.8, "Lettere in plexiglass trasparente con bordo luminoso \"Café Cristallo\" su pannello viola."),
 "real_acqua___shampoo": ("21:9", 3.0, "Cassonetto luminoso bianco con bolle di sapone e scritta bordeaux \"Acqua & Shampoo\", sotto \"profumeria · casa\"." + NO_CATENA),
 "real_da_giampaolo": ("21:9", 2.4, "Insegna di un chiosco in lamiera dipinta crema, scritta marrone a mano \"Da Giampaolo\" con una tazzina fumante."),
 "real_familia": ("21:9", 3.2, "Grande cassonetto luminoso verde bottiglia di supermercato, lettere bianche \"FAMILIA\", sotto \"spesa di tutti i giorni\"." + NO_CATENA),
 "real_dolci_e_paraggi": ("21:9", 3.0, "Fascia blu con un pasticciotto dorato e il corsivo crema \"Dolci e Paraggi\", sotto \"bar · pasticceria\"."),
}

ORIENT = {"21:9": "orizzontale", "1:1": "quadrato"}


def main():
    negozi = json.load(open(os.path.join(HERE, "..", "negozi_galatina.json"), encoding="utf-8"))["negozi"]
    out = []
    for n in negozi:
        if n["id"] not in INSEGNE:
            continue
        fmt, larg, desc = INSEGNE[n["id"]]
        cm = round(larg * 100)
        testo = (f"Formato {fmt}, {ORIENT[fmt]}.\nInsegna di un negozio nel centro di Galatina (Salento), larga circa {cm} cm: "
                 f"{desc}\n{CODA}")
        out.append({"n": len(out) + 1, "id": n["id"], "nome": f"{n['nome']} {n['titolo'].title().replace(' E ', ' e ').replace(' Di ', ' di ').replace(' Della ', ' della ').replace(' Dei ', ' dei ').replace(' Del ', ' del ').replace(' Degli ', ' degli ')}",
                    "formato": fmt, "larghezza": larg, "prompt": testo})
    mancano = set(INSEGNE) - {o["id"] for o in out}
    assert not mancano, mancano
    json.dump(out, open(os.path.join(HERE, "prompt_insegne_galatina.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "prompt")


if __name__ == "__main__":
    main()
