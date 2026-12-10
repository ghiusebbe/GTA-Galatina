using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Programmi casuali di Radio Norma e TeleRamo FM: ogni pezzo si monta a caso da frammenti
    /// (oroscopo, telefonate, meteo, avvisi, spot), così non si sente mai due volte uguale.
    /// Le notizie di Ninetta (Radio Grecìa) restano scritte a mano. "|" = cambio di sottotitolo.
    /// </summary>
    public partial class SalentoRadio
    {
        static string Uno(string[] a) => a[Random.Range(0, a.Length)];

        static string[] Alcuni(string[] a, int n)
        {
            var copia = (string[])a.Clone();
            for (int i = 0; i < copia.Length; i++)
            {
                int j = Random.Range(i, copia.Length);
                (copia[i], copia[j]) = (copia[j], copia[i]);
            }
            var r = new string[Mathf.Min(n, copia.Length)];
            System.Array.Copy(copia, r, r.Length);
            return r;
        }

        // ---------------- Radio Norma: oroscopo de la nonna ----------------
        static readonly string[] s_oroIntro =
        {
            "Radio Norma — L'oroscopo de la nonna Assunta!",
            "Radio Norma — Nonna Assunta legge le stelle. Senza ucchiali.",
            "Radio Norma — L'oroscopo: la nonna à guardatu lu celu, e puru lu fundu de lu caffè."
        };
        static readonly string[] s_segni =
        {
            "Ariete", "Toru", "Gemelli", "Cancru", "Leone", "Vergine",
            "Bilancia", "Scorpione", "Sagittariu", "Capricornu", "Acquariu", "Pesci"
        };
        static readonly string[] s_oroPrevisioni =
        {
            "sta simana l'amore te cerca. Nu te fare truvare, ca tieni la canottiera sporca.",
            "Marte te dice cu cangi fatìa. La nonna te dice cu te nzuri. Marte nu capisce nu cazzu.",
            "nu scire a mare dopu mangiatu. E mancu prima. Stai a casa, ca è megghiu.",
            "Venere è cuntenta. Màmmata no.",
            "la furtuna gira. Gira, gira... e se ne scia a Copertino.",
            "ccatta nu bigliettu de la lotteria. Poi stràzzalu, ca tantu nu vinci.",
            "ncontri na persona speciale a lu mercatu. È la cumare, e te cunta tutti li fatti soi.",
            "nu prestare la machina a lu cumpare. Mai. Mancu sta simana.",
            "tieni la luna storta. Mìntite la maglia de lana e nu cuntare cu ciuvieddhri.",
            "la salute è bona. La panza puru troppu.",
            "nu te scurdare lu compleannu de la socra. Iddha nu se scorda de tie, purtroppu.",
            "Giove te porta sordi. Sìrata te li leva prima ca rrìvanu.",
            "sta simana nu fare nienti. Comu l'addhre simane, ma cu la cuscienza a postu."
        };
        static readonly string[] s_oroFine =
        {
            "Tutti l'addhri segni: mìntite la maglia de lana, ca lu friddu nu guarda lu calendariu!",
            "Pe' tutti l'addhri: la nonna dice ca site sciupati. Mangiati!",
            "Bona simana, e nu ve fidati de le stelle: fidàtive de la nonna."
        };

        static string Oroscopo()
        {
            var segni = Alcuni(s_segni, 3);
            var prev = Alcuni(s_oroPrevisioni, 3);
            string s = Uno(s_oroIntro);
            for (int i = 0; i < 3; i++) s += "|" + segni[i] + ": " + prev[i];
            return s + "|" + Uno(s_oroFine);
        }

        // ---------------- Radio Norma: telefonate in diretta ----------------
        static readonly string[] s_paesi = { "Sogliano", "Cutrofiano", "Nardò", "Maglie", "Soleto", "Copertino", "Aradeo", "Galatone", "Collepasso", "Noha" };
        static readonly string[] s_donne = { "Uccia", "Addolorata", "Assunta", "Lucia", "Immacolata", "Ninella" };
        static readonly string[] s_omini = { "Cosimino", "Ninu", "Pippi", "Totò", "Rocco", "Uccio de lu bar" };
        static readonly string[] s_problemiDonna =
        {
            "«Marituma è sciutu a pijare lu pane intra lu novantottu. Ogni tantu manda na cartolina de Caracas.»",
            "«Aggiu fattu le friseddhre pe' tutta la famiglia. Simu in tre. Ne aggiu fatte quattrucentu.»",
            "«Lu gattu miu se mangia sulu lu pesce de Gallipoli. Quiddhru de Taranto lu guarda stortu.»",
            "«Fìjama s'à fattu nu tatuaggiu cu lu nome de lu zitu. Lu zitu nu è cchiùi lu zitu.»",
            "«Me chiama ogni giurnu nu call center. Mo' simu amici: dumane ene a mangiare a casa.»"
        };
        static readonly string[] s_problemiOmu =
        {
            "«Aggiu pijatu na multa pe' eccessu de velocità. Cu l'Ape. In discesa. Sò fieru.»",
            "«Lu vicinu canta a le tre de notte. Se crite ca è a Sanremo.»",
            "«Màtrima ole cu me nzuru. Tegnu sessant'anni, e stau bonu cussì.»",
            "«Aggiu lassatu la machina a Lecce tre simane fa. Nu me ricordu la strada. Mancu la machina.»",
            "«Aggiu pittatu la casa de giallu. Lu Comune dice ca pare na banana. Ieu dicu ca è arte.»"
        };
        static readonly string[] s_risposte =
        {
            "Eh, {0}, a tutte vande è la stessa storia.",
            "{0}, quistu è lu Salento: o ridi, o ridi.",
            "Nu te preoccupare, {0}: ntorna a telefonare dumane e vidimu.",
            "{0}, la nonna Assunta dice ca è colpa de la luna.",
            "Oimmena, {0}! Mancu a la televisione se sentenu ste cose."
        };
        static readonly string[] s_chiusure =
        {
            "E la canzone? «Na cosa allegra.» Mena, partimu!",
            "Te dedicamu na pizzica, {0}. Bàllala, ca passa tuttu!",
            "Grazie {0}! E mo', pubblicità."
        };

        static string Telefonata()
        {
            bool donna = Random.value < 0.5f;
            string nome = Uno(donna ? s_donne : s_omini);
            return "Radio Norma: avimu " + nome + " de " + Uno(s_paesi) + " in linea. " + nome + ", ce ne cunti?"
                + "|" + Uno(donna ? s_problemiDonna : s_problemiOmu)
                + "|" + string.Format(Uno(s_risposte), nome)
                + " " + string.Format(Uno(s_chiusure), nome);
        }

        // ---------------- Radio Norma: meteo de Mesciu Pippi ----------------
        static readonly string[] s_meteo =
        {
            "Dumane: sule. Dopudumane: sule. Lu fine settimana? Sule, cu na nuvola. Ma nu è la noscia, è de Brindisi.",
            "Scirocco a Gallipoli: ci tene li capiddhri longhi, cu nu nesca. Ci li tene curti, cu li saluta.",
            "Tramuntana a Otranto: stindite li panni e salutali. Li ritrovi a Corfù.",
            "A Lecce trentottu gradi a l'ùmbra. L'ùmbra però nu se trova.",
            "Chioe su la Grecìa: dieci minuti. Poi se ne lamentanu tutti pe' na simana.",
            "Mare: calmu a Leuca, mossu a Gallipoli, agitatu a casa mia, ca màtrima à vistu la bolletta."
        };
        static readonly string[] s_meteoFine =
        {
            "Ci ole la nive, cu se ne scia a Torinu. Ieu me ne vau a la controra.",
            "Bona giurnata, e mìntite la crema.",
            "Previsioni garantite. Ci nu è veru, lamentàtive cu lu celu."
        };

        static string Meteo()
        {
            var m = Alcuni(s_meteo, 2);
            return "Radio Norma — Lu meteo cu Mesciu Pippi, ca guarda lu celu de lu balcone.|" + m[0] + "|" + m[1] + "|" + Uno(s_meteoFine);
        }

        // ---------------- Radio Norma: avvisi urgenti ----------------
        static readonly string[] s_avvVeicoli = { "na Punto grigia", "n'Ape verde", "na Panda cu lu portapacchi", "na Vespa senza specchietti", "nu trattore rossu" };
        static readonly string[] s_avvPosti =
        {
            "in doppia fila davanti a la chiesa de Galatina", "a mmenzu a la rotonda de Maglie",
            "sopra lu marciapiede a Lecce", "davanti a lu mercatu de Nardò", "intra lu parcheggiu de lu cimiteru de Soleto, de tre giurni"
        };
        static readonly string[] s_avvGuai =
        {
            "Lu vigile sta scrive la multa de mezz'ora: è rrivatu a pagina dudici, e tene nu finale a sorpresa.",
            "Na signora ci à misu sopra le friseddhre a seccare.",
            "Nu cane ci à fattu casa. Tene già lu campanellu.",
            "Nu turista la sta fotografa: crite ca è nu monumentu."
        };
        static readonly string[] s_avvFine =
        {
            "Mena, ca a pagina trenta more lu protagonista!",
            "Mena, prima ca diventa patrimoniu de l'Unesco!",
            "Mena, o se la pija lu sindacu pe' la campagna elettorale."
        };

        static string Avviso() =>
            "Radio Norma: avvisu urgente pe' ci tene " + Uno(s_avvVeicoli) + " " + Uno(s_avvPosti) + ".|" + Uno(s_avvGuai) + "|" + Uno(s_avvFine);

        static string ProgrammaNorma()
        {
            switch (Random.Range(0, 4))
            {
                case 0: return Oroscopo();
                case 1: return Telefonata();
                case 2: return Meteo();
                default: return Avviso();
            }
        }

        // ---------------- TeleRamo FM: spot montati a caso ----------------
        static readonly string[] s_spotMarchi =
        {
            "Mobilificio Sdraio d'Oro! Divani così comodi che la suocera non si alza più.",
            "Ruggine Motors! Auto usate da un solo proprietario. Più i suoi sei cugini.",
            "Ottica Vedi Lontano! Occhiali nuovi: finalmente vedrai le buche prima di finirci dentro.",
            "Ristorante Da Totò! Cucina tipica, porzioni da matrimonio, conto da divorzio.",
            "Ferramenta Il Bullone! Tutto quello che serve per finire i lavori iniziati nel 1994.",
            "Acqua Fonte Secca! Leggera, purissima, introvabile ad agosto.",
            "Lido Ombrellone Selvaggio! Prima fila a novanta euro. Il mare si vede dalla quinta, se ti alzi.",
            "Scuola di Pizzica Taranta Turbo! Impari in un weekend, il ginocchio lo recuperi in un mese."
        };
        static readonly string[] s_spotOfferte =
        {
            "Solo questa settimana: paghi uno, prendi uno! Sì, è normale. Ma detto alla radio sembra un affare.",
            "Finanziamento a tasso zero! Lo zero è il tasso. Il resto è tutto da pagare.",
            "Chiama ora: risponde mia cugina. Se non risponde, è a mare.",
            "Ci trovi a Galatina, Lecce e Maglie! Cioè, solo a Maglie. Ma il furgone gira.",
            "Ai primi cento clienti un portachiavi in omaggio! Agli altri, un portachiavi uguale.",
            "Aperti tutti i giorni, tranne la controra, la domenica, i ponti e quando gioca il Lecce."
        };
        static readonly string[] s_spotAvvertenze =
        {
            "(Offerta valida fino a esaurimento della pazienza del titolare.)",
            "(Le immagini sono puramente indicative. Anche alla radio.)",
            "(Prodotto non testato sulle suocere. Leggere attentamente le avvertenze.)",
            "(Il titolare non risponde di cugini, buche, scirocco e altre cause di forza maggiore.)",
            "(Prezzi IVA esclusa, caffè escluso, simpatia inclusa.)"
        };

        static string SpotTeleRamo() =>
            "TeleRamo FM: " + Uno(s_spotMarchi) + "|" + Uno(s_spotOfferte) + "|" + Uno(s_spotAvvertenze);
    }
}
