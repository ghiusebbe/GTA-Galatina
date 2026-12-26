using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Radio salentina, in auto, barca e jet: le stazioni sono in Resources/Salento/radio.json, si cambiano con R o dalla ruota
    /// (<see cref="MissionHUD"/>, Ruota). Radio Grecìa dà le notizie sui capitoli completati.
    /// Ogni stazione suona i brani che trova in Resources/Salento/Radio/&lt;cartella&gt;/ (nome file = "Artista - Titolo");
    /// senza brani va avanti solo col DJ scritto.
    /// Non disturba mai i dialoghi delle missioni e si posiziona sopra la minimappa (zero sovrapposizioni HUD);
    /// col tocco la minimappa è in alto a sinistra e la scritta le sta accanto, crescendo in giù.
    /// </summary>
    public partial class SalentoRadio : MonoBehaviour
    {
        /// <summary>Una stazione, com'è scritta in Resources/Salento/radio.json.</summary>
        [System.Serializable]
        public class Stazione
        {
            public string id, nome, genere;
            /// <summary>L'immagine in Resources/Salento/Hud; senza, la ruota scrive il nome.</summary>
            public string logo;
            /// <summary>La cartella dei brani, in Resources/Salento/Radio.</summary>
            public string brani;
            /// <summary>Chi parla fra un brano e l'altro (<see cref="PickLine"/>); senza, solo musica.</summary>
            public string voce;
            [System.NonSerialized] public string titolo;
        }
        [System.Serializable] class Elenco { public Stazione[] stazioni = new Stazione[0]; }

        static Stazione[] s_stazioni;
        /// <summary>Le stazioni in ordine; la prima è la radio spenta.</summary>
        public static Stazione[] Stazioni
        {
            get
            {
                if (s_stazioni != null) return s_stazioni;
                var ta = Resources.Load<TextAsset>("Salento/radio");
                var tutte = new List<Stazione> { new Stazione { id = "spenta", nome = "Radio spenta", genere = "Solo il rumore del motore", logo = "radio_spenta" } };
                if (ta != null) tutte.AddRange(JsonUtility.FromJson<Elenco>(ta.text).stazioni);
                foreach (var s in tutte) s.titolo = s == tutte[0] || string.IsNullOrEmpty(s.genere) ? s.nome : s.nome + " — " + s.genere;
                return s_stazioni = tutte.ToArray();
            }
        }

        static readonly string[] s_edenLines =
        {
            // le battute del DJ le scrive l'autore del copione
        };

        static readonly string[] s_normaLines =
        {
            "Radio Norma: sempre accesa, comu la nonna! E pizzica la domenica!",
            "♪ Tamburelli in diretta da Piazza San Pietro: 'Pizzica de Galatina' ♪",
            "Radio Norma: chi balla la pizzica nu sente la stanchezza!",
            "♪ 'Kalinifta' — dedicata a tutti i paesi della Grecìa salentina ♪",
            "Radio Norma: dedica de Cosimino de Cutrofiano a la zita, Addolorata: «Te oiu bene comu lu mare a scirocco, comu la frisa a lu pummitoru.»|Addolorata è in linea. Ce rispunni? «Cosimì, ridamme le chiavi de la machina. E la tessera de lu supermercatu: li punti sò mei.»|Cosimino? «Addolorata, cu li punti aggiu pijatu la pentola a pressione. È pe' tie.» «Tienitila.»|Bellu, l'amore! Mo' na pizzica pe' Cosimino, ca stasera mangia sulu.",
            "Radio Norma — Torna lu concorsu «Lu cchiùi fessa de lu paese»! Lu premiu: nu viaggiu a Leuca, sulu andata.|Avimu ricevutu trecentu telefonate. Tutte de lu stessu numeru. Signore, avimu capitu: vinci tie.|Mo' lu signore ole cu telefona n'addhra fiata pe' votare mujèrasa. Mena, ca è na famiglia de campioni!"
        };

        static readonly string[] s_teleramoLines =
        {
            "TeleRamo FM: Caffè Quinta — lu caffè de Lecce, tostatu comu 'na fiata!",
            "TeleRamo FM: Birra Ruffo! Na Ruffo e passa la calura!",
            "TeleRamo FM: Forza Lupi! Domenica tutti allo stadio — e in sala slot già girano i virtualini!",
            "TeleRamo FM: Ferrovie del Sud Estremo — prima o poi arriviamo.",
            "TeleRamo FM: Banca Impopolare Pugliese — i tuoi soldi, i nostri interessi!",
            "TeleRamo FM: Stanco di fermarti agli stop? Di guardare negli specchietti? Di frenare? Autoscuola Mena Mena!|Patente in tre giorni. Primo giorno: avanti. Secondo: retromarcia. Terzo: scappare dai vigili.|La precedenza? A ci rria primu! La rotonda? Si fa come si vuole, anche al contrario.|Autoscuola Mena Mena. (Non rispondiamo di multe, fossi, muretti a secco e cassonetti.)",
            "TeleRamo FM: Insonnia? Mal di schiena? Una moglie che russa come una Vespa senza marmitta? Materassi Ronfalò!|Memory foam, molle insacchettate e un pizzico di controra in ogni cucitura.|Dormirai come uno zio dopo il pranzo della domenica: bocca aperta e televisore acceso sul televideo.|Rate da zero euro per novecento anni. Gli eredi ringraziano. Materassi Ronfalò!",
            "TeleRamo FM: Sogni le Maldive? Sabbia bianca, acqua cristallina, palme? Viaggi Fuciddhru ti porta tutto questo...|...a Porto Cesareo! Palme di plastica incluse, pesci tropicali dipinti a mano dal cugino.|Pacchetto «Luna di Miele»: una settimana in roulotte con vista parcheggio. Suocera inclusa, non rimovibile.|Viaggi Fuciddhru. Il ritorno? Quando vi va. Il rimborso? Mai.",
            "TeleRamo FM: Quest'estate a Gallipoli vuoi farti guardare? Palestra Bicipite d'Oro!|Istruttori professionisti: Ciccio, Cosimo e Ciccio il grande. Nessun diploma, tanta convinzione.|Programma «Lido 30»: trenta giorni di panche, pesi e pittule. Il petto lo guardano. La pancia pure.|Primo mese gratis, gli altri cinque li paghi doppi. Bicipite d'Oro: aria condizionata dal 2031.",
            "TeleRamo FM: Hai tamponato? Sfondato? Investito una fontana barocca? Non è colpa tua!|Studio Legale Torto & Ragione: hai ragione anche se guidavi contromano sulla spiaggia.|Chiama ora: ti diciamo quello che vuoi sentire, a novanta euro l'ora più IVA, più caffè.|Torto & Ragione. Tu hai sempre ragione. Noi abbiamo sempre la parcella.",
            "TeleRamo FM: Gelateria Scirocco presenta i gusti dell'estate! Frisella e pomodoro. Cozza cruda. Caffè in ghiaccio.|E la novità: gusto «Controra». Non sa di niente, ma ti addormenti sulla sdraio.|Il cono? Portatelo da casa. Gelateria Scirocco: freddo fuori, caldo dentro, solo contanti.",
            "TeleRamo FM: SalentoBet presenta «Indovina la Sagra»! Punta su quante pittule si mangia il sindaco stasera.|Trenta pittule: quota uno e mezzo. Cinquanta: quota tre. Il sindaco che balla la pizzica: quota duecento.|SalentoBet. Vietato ai minori. Può causare dipendenza, debiti e cugini che ti chiedono soldi."
        };

        /// <summary>Notizie assurde di Radio Grecìa, sempre in rotazione.</summary>
        static readonly string[] s_greciaBizzarre =
        {
            "Radio Grecìa: Maglie, terzo giorno di presidio per il signor Tommaso, ottantun anni, fermo con la Panda all'ingresso della rotonda.|«Aspetto che qualcuno mi dia la precedenza», ha detto ai nostri microfoni. Dietro di lui, quattro chilometri di coda.|La moglie gli porta da mangiare tre volte al giorno. Il sindaco vuole intitolargli la rotonda. Lui: «Prima passo».",
            "Radio Grecìa: Cutrofiano inaugura il suo primo semaforo. Taglio del nastro, banda e rinfresco.|Ventidue auto sono rimaste ferme due ore al verde. «Era troppo bello per essere vero», spiega un pensionato.|Al rosso, invece, sono passati tutti. Il Comune ne valuta uno solo giallo: «Così ognuno fa come vuole, come sempre».",
            "Radio Grecìa: Tensione sul lungomare di Gallipoli: un turista ha ordinato un cappuccino alle sei di sera.|Il barista, sotto shock, è stato soccorso dai colleghi con un caffè in ghiaccio. La piazza si è ammutolita.|Il turista ha poi chiesto il pesce «ben cotto». È stato accompagnato con gentilezza fino alla statale.",
            "Radio Grecìa: Lecce, segnalato un parcheggio libero in pieno centro. Decine di automobilisti si sono precipitati.|Era un miraggio dovuto al caldo. Si cercano ancora una Multipla e il suo conducente, avvistati l'ultima volta in tangenziale.",
            "Radio Grecìa: Otranto, un polpo ha sottratto lo smartphone a un turista che faceva il bagno sotto le mura.|In poche ore ha pubblicato tre storie, un balletto e una recensione negativa di un lido. Ha più follower del Comune.|Il turista chiede la restituzione. Il polpo ha risposto con la foto di un piede. Anzi, di otto.",
            "Radio Grecìa: Nardò, la sagra del cecio resta senza ceci: il camion è finito per errore a una sagra rivale.|Gli organizzatori non si arrendono: stasera «sagra dell'attesa». Si mangia quando arrivano. Sedie portate da casa.",
            "Radio Grecìa Meteo: tramontana fortissima su Leuca. Un ombrellone del lido «La Sirenetta» si è alzato in volo alle nove.|Alle undici è stato avvistato sopra Valona. Le autorità albanesi confermano: ha chiesto asilo.|Il gestore del lido: «Lo capisco. Da noi stava al sole dieci ore al giorno, senza ferie».",
            "Radio Grecìa: Soleto, ritrovata in uno scantinato comunale una pratica edilizia del 1972.|La pratica è stata evasa ieri, con timbro e firma. Il richiedente, oggi novantaquattrenne, può costruire il garage.|«Ormai non guido più», ha detto commosso. «Ma ci metterò i nipoti»."
        };

        static readonly string[] s_wantedFlashLines =
        {
            "Radio Grecìa — FLASH: Pattuglie dei Carabinieri in azione nel Salento! Sirene spiegate sulle provinciali.",
            "Radio Grecìa — FLASH: Posti di blocco segnalati tra Galatina e Lecce, prudenza alla guida!",
            "Radio Grecìa — FLASH: Gazzelle in inseguimento! I Carabinieri invitano a liberare le carreggiate."
        };

        int m_station = 1; // quando si sale in macchina è accesa sulla prima
        float m_bannerUntil;
        string m_currentLine;
        string m_lastLine;
        float m_lineUntil;
        string[] m_segs;   // pezzo lungo diviso in battute con '|': una alla volta
        int m_segIdx;
        float m_nextLineAt = 16f;
        bool m_wasInCar;

        AudioSource m_music;
        readonly Dictionary<int, AudioClip[]> m_brani = new Dictionary<int, AudioClip[]>();
        AudioClip m_lastClip;

        readonly List<string> m_newsPool = new List<string>(14);

        /// <summary>Quella accesa, col numero che ha in <see cref="Stazioni"/>.</summary>
        public int Accesa => m_station;
        /// <summary>"Artista - Titolo" di quello che sta suonando.</summary>
        public string Brano => m_music != null && m_music.isPlaying && m_lastClip != null ? m_lastClip.name : null;

        public void Accendi(int stazione)
        {
            m_station = stazione;
            m_bannerUntil = Time.time + 3.5f;
            m_currentLine = null;
            m_segs = null;
            m_nextLineAt = Time.time + 2.5f;
            if (m_music != null) m_music.Stop();
            SalentoAudio.PlayUi("hit");
        }

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen) return;

            var ped = Ped.Instance;
            bool inCar = ped != null && !ped.IsDead && ped.IsInCraft;

            // Se scendi dal mezzo o inizia un dialogo, silenzia subito la radio
            if (!inCar)
            {
                if (m_music != null) m_music.Stop();
                if (m_wasInCar)
                {
                    m_currentLine = null;
                    m_segs = null;
                    m_bannerUntil = 0f;
                }
                m_wasInCar = false;
                return;
            }

            // la musica non si ferma per un dialogo: si abbassa, come in auto vera
            if (m_music != null)
                m_music.volume = Mathf.MoveTowards(m_music.volume, SalentoAudio.RadioVolume * (MissionHUD.IsShowingDialogue ? 0.15f : 1f), Time.deltaTime * 1.5f);

            if (MissionHUD.IsShowingDialogue)
            {
                m_currentLine = null;
                m_segs = null;
                return;
            }

            if (!m_wasInCar && m_station > 0)
            {
                m_bannerUntil = Time.time + 3.5f;
                m_nextLineAt = Time.time + 6f;
            }
            m_wasInCar = true;

            if (m_station == 0 || m_station >= Stazioni.Length) return;

            Musica();

            if (Time.time >= m_nextLineAt)
            {
                m_nextLineAt = Time.time + Random.Range(18f, 28f);
                var mm = MissionManager.Instance;
                m_lastLine = PickLine(mm?.Save);
                m_segs = m_lastLine?.Split('|');
                m_segIdx = 0;
                MostraSegmento();
                if (m_segs != null && m_segs.Length > 1)
                    m_nextLineAt += m_segs.Length * 6.5f;
            }
            else if (m_segs != null && Time.time >= m_lineUntil)
            {
                if (++m_segIdx < m_segs.Length) MostraSegmento();
                else m_segs = null;
            }
        }

        /// <summary>Il brano dopo: a caso tra quelli della stazione, mai lo stesso due volte di fila; il titolo va nella scritta.</summary>
        void Musica()
        {
            if (!m_brani.TryGetValue(m_station, out var brani))
            {
                string cartella = Stazioni[m_station].brani;        // senza, solo chi parla: "Radio/" da solo prenderebbe i brani di tutte
                m_brani[m_station] = brani = string.IsNullOrEmpty(cartella) ? new AudioClip[0] : Resources.LoadAll<AudioClip>("Salento/Radio/" + cartella);
            }
            if (brani.Length == 0 || (m_music != null && m_music.isPlaying)) return;
            if (m_music == null)
            {
                m_music = gameObject.AddComponent<AudioSource>();
                m_music.spatialBlend = 0f;
                m_music.playOnAwake = false;
                m_music.volume = SalentoAudio.RadioVolume;
            }
            var clip = brani[Random.Range(0, brani.Length)];
            if (clip == m_lastClip && brani.Length > 1) clip = brani[(System.Array.IndexOf(brani, clip) + 1) % brani.Length];
            m_lastClip = clip;
            m_music.clip = clip;
            m_music.Play();
            m_segs = null;
            m_currentLine = $"♪ {clip.name} ♪";
            m_lineUntil = Time.time + 7f;
            m_nextLineAt = Time.time + Random.Range(18f, 28f);
        }

        void MostraSegmento()
        {
            if (m_segs == null || m_segIdx >= m_segs.Length) { m_currentLine = null; return; }
            string t = m_segs[m_segIdx].Trim();
            m_currentLine = m_segIdx > 0 ? "… " + t : t;
            m_lineUntil = Time.time + Mathf.Clamp(t.Length * 0.055f, 5f, 8f);
        }

        string PickNoRepeat(IList<string> pool)
        {
            if (pool == null || pool.Count == 0) return null;
            if (pool.Count == 1) return pool[0];
            for (int k = 0; k < 5; k++)
            {
                string cand = pool[Random.Range(0, pool.Count)];
                if (cand != m_lastLine) return cand;
            }
            return pool[Random.Range(0, pool.Count)];
        }

        string PickLine(SalentoSave save)
        {
            // Radio Norma e TeleRamo: programmi montati a caso (SalentoRadio.Programmi.cs) o pezzi fissi
            string voce = Stazioni[m_station].voce;
            if (voce == "norma")
                return Random.value < 0.6f ? ProgrammaNorma() : PickNoRepeat(s_normaLines);
            if (voce == "teleramo")
                return Random.value < 0.5f ? SpotTeleRamo() : PickNoRepeat(s_teleramoLines);
            if (voce == "eden")
                return PickNoRepeat(s_edenLines);
            if (voce != "grecia")
                return null;

            // Radio Grecìa: notizie dinamiche in base all'avanzamento della storia!
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars >= 2 && Random.value < 0.65f)
                return PickNoRepeat(s_wantedFlashLines);

            m_newsPool.Clear();
            m_newsPool.Add("Radio Grecìa (Ninetta): Buongiorno Salento! Le nostre antenne restano accese, contro ogni minaccia.");
            m_newsPool.AddRange(s_greciaBizzarre);
            if (save == null || !save.IsCompleted("c1_01_lu_ritornu"))
                m_newsPool.Add("Radio Grecìa: A Galatina duemila euro a negozio per le luminarie della festa. Chi non paga resta al buio. Chi c'è dietro 'Li Fiacchi'?");
            else
                m_newsPool.Add("Radio Grecìa: Rissa nella notte alla cava di Cutrofiano. Nessuna denuncia: chi ha perso qualcosa non lo dice.");
            if (save != null && save.IsCompleted("c1_03_gli_ulivi"))
                m_newsPool.Add("Radio Grecìa: Incendio negli uliveti di Galatina. Tra la cenere spunta il cartello di un misterioso «Parco Agrivoltaico San Paolo».");
            if (save != null && save.IsCompleted("c2_04_materiale_inerte"))
                m_newsPool.Add("Radio Grecìa: Fusti sospetti in una cava di Cutrofiano, proprio dove deve sorgere il parco agrivoltaico. Energia pulita, sottosuolo meno.");
            if (save != null && save.IsCompleted("c2_05_la_marmotta"))
                m_newsPool.Add("Radio Grecìa: Salta in aria il bancomat della Banca Impopolare di Aradeo. È il terzo del mese: la banca pensa di metterlo più in alto.");
            if (save != null && save.IsCompleted("c2_06_lu_daziu"))
                m_newsPool.Add("Radio Grecìa: Porto Cesareo, rissa in un parcheggio: tre parcheggiatori al pronto soccorso. Il biglietto, intanto, è salito a sette euro.");
            if (save != null && save.IsCompleted("c2_07_l_asta"))
                m_newsPool.Add("Radio Grecìa: Lecce, all'asta quaranta ettari di uliveto secco: un solo offerente, cento euro di rilancio. Gli altri due «hanno avuto un contrattempo».");
            if (save != null && save.IsCompleted("c3_02_lassatu_pe_muertu"))
                m_newsPool.Add("Radio Grecìa: Spari nella notte in una masseria alle porte di Galatina. I proprietari: «Erano le prove dei fuochi per la festa».");
            if (save != null && save.IsCompleted("c4_02_le_bionde"))
                m_newsPool.Add("Radio Grecìa: Porto Selvaggio, spari tra gli scogli. La Finanza trova una cassa di sigarette. Una sola, e aperta.");
            if (save != null && save.IsCompleted("c4_03_lu_portavalori"))
                m_newsPool.Add("Radio Grecìa: Assalto a un portavalori sulla strada di Corigliano: un camion di traverso e centomila euro spariti. Era l'incasso delle slot.");
            if (save != null && save.IsCompleted("c4_04_ura_de_chiusura"))
                m_newsPool.Add("Radio Grecìa: Galatina, buco nel muro alla sala scommesse: i ladri sono entrati dalla casa accanto. Lunedì la sala ha riaperto, con un altro gestore.");
            if (save != null && save.IsCompleted("c5_02_in_onda"))
                m_newsPool.Add("Radio Grecìa: Sì, quelle telefonate le abbiamo mandate in onda noi. La commissaria è stata richiamata a Roma. Con una promozione.");
            if (save != null && save.IsCompleted("c5_03_santu_paulu"))
                m_newsPool.Add("Radio Grecìa: EDIZIONE STRAORDINARIA! La notte della festa Ottavio Scrascia è partito per Torino senza salutare nessuno. E le luminarie, adesso, chi le paga?");
            if (save != null && save.IsCompleted("s_gino_01_debiti"))
                m_newsPool.Add("Radio Grecìa: Il Bar Sport di Piazza San Pietro è salvo! Stasera torneo di briscola e caffè in ghiaccio per tutti.");
            if (save != null && save.IsCompleted("s_mimmo_01_alfa_rubata"))
                m_newsPool.Add("Radio Grecìa: Ritrovata a Galatina la leggendaria Alfa Remo 157 di Don Mimmo! L'officina riapre anche per elaborazioni.");
            if (save != null && save.IsCompleted("s_greco_02_retata_copertino"))
                m_newsPool.Add("Radio Grecìa: Blitz notturno a Copertino! Il Maresciallo Greco sequestra un furgone pieno di atti falsi.");
            if (save != null && save.IsCompleted("s_corigliano_pensione"))
                m_newsPool.Add("Radio Grecìa: Corigliano, novantenne trovato nel congelatore: per il figlio era «in Svizzera». Incassate undici pensioni.");
            if (save != null && save.IsCompleted("s_galatone_mozart"))
                m_newsPool.Add("Radio Grecìa: Torna sul lungomare di Gallipoli la statua rubata, venduta a Lecce come «Mozart». Mancano ancora i piedi.");
            if (save != null && save.IsCompleted("s_tricase_loculo"))
                m_newsPool.Add("Radio Grecìa: Polemica a Tricase sui loculi da settanta centimetri. Il Comune: «Erano a norma per i defunti di una volta».");
            if (save != null && save.IsCompleted("s_galatina_finto_maresciallo"))
                m_newsPool.Add("Radio Grecìa: Preso a Galatina il finto carabiniere delle truffe agli anziani. Ricordate: i carabinieri veri non chiedono mai l'oro!");
            if (save != null && save.IsCompleted("s_marra_02_tradimento"))
                m_newsPool.Add("Radio Grecìa: Clamoroso! L'ingegner Corrado Marra collabora con la giustizia: crolla il castello di carte del resort!");

            var atmo = SalentoAtmosphere.Instance;
            if (atmo != null)
            {
                if (atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo)
                    m_newsPool.Add("Radio Grecìa Meteo: Temporale estivo sulla Terra d'Otranto! Prudenza su statali e litoranea.");
                else if (atmo.CurrentWeather == SalentoAtmosphere.Weather.Scirocco)
                    m_newsPool.Add("Radio Grecìa Meteo: Vento caldo di scirocco su tutto il Salento, mare mosso sullo Ionio.");
            }
            return PickNoRepeat(m_newsPool);
        }

        void OnGUI()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen || PlayerController.CutsceneActive || MissionHUD.IsShowingDialogue || !Hud.Adesso) return;

            // sopra il radar: la stazione, e sotto quello che si sente (cresce verso l'alto)
            float u = Hud.U, x = 60f * u, larga = Mathf.Min(560f * u, Screen.width * 0.5f - 430f * u), cima = 0f;
            bool tocco = Tocco.Mostra;
            if (tocco)
            {
                // col tocco in basso a sinistra c'è il pollice e il radar è in alto: la scritta sta alla sua destra, sotto pausa e telefono, e cresce
                // in giù. Sotto il radar no: lì ci sono i pulsanti di visuale e radio (larghi 22 mm dal suo bordo) e subito dopo la leva
                Tocco.Radar(out Vector2 c, out float lato);
                x = Mathf.Max(c.x + lato * 0.5f + 14f * u, c.x - lato * 0.5f + 22f * Tocco.Mm);
                larga = Mathf.Min(560f * u, Screen.width * 0.5f - x);
                cima = c.y - lato * 0.5f;
            }
            bool frase = !string.IsNullOrEmpty(m_currentLine) && Time.time < m_lineUntil, nome = Time.time < m_bannerUntil;
            if (!frase && !nome) return;
            float hFrase = frase ? Hud.AltoParagrafo(m_currentLine, larga, 23f * u) : 0f, alto = hFrase + (nome ? 50f * u : 0f);
            var r = new Rect(x, tocco ? cima : Screen.height - 392f * u - alto, larga, alto);
            if (!(tocco ? Hud.Posa(Hud.Posto.Radio, ref r, 1, 0f, Screen.height * 0.5f) : Hud.Posa(Hud.Posto.Radio, ref r, -1, Screen.height * 0.2f))) return;
            if (frase) Hud.Colonna(m_currentLine, x, r.yMax, larga, 23f * u, Hud.Panna);
            if (!nome) return;
            string titolo = Stazioni[m_station].titolo;
            float corpo = 34f * u * Mathf.Min(1f, larga / Mathf.Max(1f, Hud.LargaRiga(titolo, 34f * u, Hud.Mano.Penna)));      // un nome lungo non esce dal suo posto
            Hud.Riga(titolo, x, r.y + 34f * u, corpo, Hud.Tufo, 0f, Hud.Mano.Penna);
        }
    }
}
