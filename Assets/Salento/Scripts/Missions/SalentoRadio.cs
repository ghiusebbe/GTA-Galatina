using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Radio salentina (tasto R in auto/barca per cambiare stazione): Radio Norma, Radio Grecìa
    /// (con Ninetta, notizie dinamiche sui capitoli completati), TeleRamo FM e Radio Eden (reggae e raggamuffin).
    /// Ogni stazione suona i brani che trova in Resources/Salento/Radio/&lt;cartella&gt;/ (nome file = "Artista - Titolo");
    /// senza brani va avanti solo col DJ scritto.
    /// Non disturba mai i dialoghi delle missioni e si posiziona sopra la minimappa (zero sovrapposizioni HUD).
    /// </summary>
    public class SalentoRadio : MonoBehaviour
    {
        public KeyCode switchKey = KeyCode.R;

        static readonly string[] s_stations =
        {
            "Spenta",
            "Radio Norma — Pizzica & Tradizione",
            "Radio Grecìa — Con Ninetta (Notizie)",
            "TeleRamo FM — Sport & Pubblicità",
            "Radio Eden — Reggae & Raggamuffin salentino"
        };

        /// <summary>Cartella dei brani di ogni stazione, in Resources/Salento/Radio/.</summary>
        static readonly string[] s_cartelle = { null, "Norma", "Grecia", "TeleRamo", "Eden" };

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
            "Radio Norma: telefona Uccia de Sogliano. Lu maritu è sciutu a pijare lu pane intra lu novantottu. Uccia, nu lu spettare cchiùi!",
            "Radio Norma — L'oroscopo de la nonna. Ariete: mìntite la maglia de lana. Toru: la maglia de lana. Tutti l'addhri: la maglia!",
            "Radio Norma — Meteo: sule, sule, sule. Dumane? Sule. Ci ole la nive, cu se ne scia a Torinu.",
            "Radio Norma: dedica de Cosimino a la zita: «Te oiu bene comu lu mare a scirocco». Idda: «Cosimì, ridammi le chiavi de la machina.»",
            "Radio Norma: telefona nu signore de Nardò. Ole cu sàpenu li nipoti ca la Panda è de iddhru e nu se tocca. Fattu, mesciu!",
            "Radio Norma — Concorsu «Lu cchiù fessa de lu paese»: avimu ricevutu trecentu telefonate. Tutte de lu stessu numeru.",
            "Radio Norma: avvisu a ci tene na Punto grigia parcheggiata in doppia fila a Galatina. Mena, ca lu vigile sta scrive lu romanzu!"
        };

        static readonly string[] s_teleramoLines =
        {
            "TeleRamo FM: Caffè Quinta — lu caffè de Lecce, tostatu comu 'na fiata!",
            "TeleRamo FM: Birra Ruffo! Na Ruffo e passa la calura!",
            "TeleRamo FM: Forza Lupi! Domenica tutti allo stadio — e in sala slot già girano i virtualini!",
            "TeleRamo FM: Ferrovie del Sud Estremo — prima o poi arriviamo.",
            "TeleRamo FM: Banca Impopolare Pugliese — i tuoi soldi, i nostri interessi!",
            "TeleRamo FM: Sala Slot SalentoBet: virtualini ogni minuto e Slot La Taranta d'Oro!",
            "TeleRamo FM: Autoscuola Mena Mena — patente in tre giorni! La precedenza? A ci rria primu.",
            "TeleRamo FM: Materassi Ronfalò — dormi come uno zio dopo il pranzo della domenica. Rate da zero euro per novecento anni!",
            "TeleRamo FM: Viaggi Fuciddhru — le Maldive a Porto Cesareo! Palme di plastica incluse. Il ritorno? Quando vi va.",
            "TeleRamo FM: Palestra Bicipite d'Oro — primo mese gratis! Gli altri cinque li paghi doppi.",
            "TeleRamo FM: Studio Legale Torto & Ragione — tu hai sempre ragione. Noi abbiamo sempre la parcella.",
            "TeleRamo FM: Gelateria Scirocco, gusti nuovi: frisella, cozza e caffè in ghiaccio. Il cono portatelo da casa.",
            "TeleRamo FM: SalentoBet presenta «Indovina la Sagra»: punta su quante pittule si mangia il sindaco!"
        };

        /// <summary>Notizie assurde di Radio Grecìa, sempre in rotazione.</summary>
        static readonly string[] s_greciaBizzarre =
        {
            "Radio Grecìa: A Maglie un pensionato occupa la rotonda da tre giorni. «Prima o poi qualcuno mi darà la precedenza.»",
            "Radio Grecìa: Cutrofiano installa il suo primo semaforo. Ventidue auto ferme al verde: nessuno sa cosa voglia dire.",
            "Radio Grecìa: Gallipoli, un turista chiede un cappuccino alle sei di sera. Il barista è sotto shock, la piazza in silenzio.",
            "Radio Grecìa: Lecce, avvistato un parcheggio libero in centro. Era un miraggio: si cerca ancora la Fiat che ci ha provato.",
            "Radio Grecìa: Otranto, un polpo ruba il telefono a un turista. Ha già pubblicato tre storie e ha più follower del Comune.",
            "Radio Grecìa: Nardò, la sagra del cecio resta senza ceci. Gli organizzatori ripiegano sulla «sagra dell'attesa».",
            "Radio Grecìa Meteo: Tramontana così forte a Leuca che un ombrellone è arrivato in Albania. Ha chiesto asilo.",
            "Radio Grecìa: Soleto, trovata in un ufficio una pratica del 1972. È stata evasa ieri: festa grande al Comune."
        };

        static readonly string[] s_wantedFlashLines =
        {
            "Radio Grecìa — FLASH: Pattuglie dei Carabinieri in azione nel Salento! Sirene spiegate sulle provinciali.",
            "Radio Grecìa — FLASH: Posti di blocco segnalati tra Galatina e Lecce, prudenza alla guida!",
            "Radio Grecìa — FLASH: Gazzelle in inseguimento! I Carabinieri invitano a liberare le carreggiate."
        };

        int m_station = 1; // parte su Radio Norma quando si sale in macchina
        float m_bannerUntil;
        string m_currentLine;
        string m_lastLine;
        float m_lineUntil;
        float m_nextLineAt = 16f;
        bool m_wasInCar;

        AudioSource m_music;
        readonly Dictionary<int, AudioClip[]> m_brani = new Dictionary<int, AudioClip[]>();
        AudioClip m_lastClip;

        GUIStyle m_stationStyle, m_tickerStyle;
        readonly List<string> m_newsPool = new List<string>(14);

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen) return;

            var ped = Ped.Instance;
            bool inCar = ped != null && !ped.IsDead && (ped.IsInVehicle || ped.IsInBoat);

            // Se scendi dal mezzo o inizia un dialogo, silenzia subito la radio
            if (!inCar)
            {
                if (m_music != null) m_music.Stop();
                if (m_wasInCar)
                {
                    m_currentLine = null;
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
                return;
            }

            if (!m_wasInCar && m_station > 0)
            {
                m_bannerUntil = Time.time + 3.5f;
                m_nextLineAt = Time.time + 6f;
            }
            m_wasInCar = true;

            if (Input.GetKeyDown(switchKey))
            {
                m_station = (m_station + 1) % s_stations.Length;
                m_bannerUntil = Time.time + 3.5f;
                m_currentLine = null;
                m_nextLineAt = Time.time + 2.5f;
                if (m_music != null) m_music.Stop();
                SalentoAudio.PlayUi("hit");
            }

            if (m_station == 0) return;

            Musica();

            if (Time.time >= m_nextLineAt)
            {
                m_nextLineAt = Time.time + Random.Range(18f, 28f);
                var mm = MissionManager.Instance;
                m_currentLine = PickLine(mm?.Save);
                m_lastLine = m_currentLine;
                m_lineUntil = Time.time + 7f;
            }
        }

        /// <summary>Il brano dopo: a caso tra quelli della stazione, mai lo stesso due volte di fila; il titolo va nella scritta.</summary>
        void Musica()
        {
            if (!m_brani.TryGetValue(m_station, out var brani))
                m_brani[m_station] = brani = Resources.LoadAll<AudioClip>("Salento/Radio/" + s_cartelle[m_station]);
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
            m_currentLine = $"♪ {clip.name} ♪";
            m_lineUntil = Time.time + 7f;
            m_nextLineAt = Time.time + Random.Range(18f, 28f);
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
            if (m_station == 1)
                return PickNoRepeat(s_normaLines);
            if (m_station == 3)
                return PickNoRepeat(s_teleramoLines);
            if (m_station == 4)
                return PickNoRepeat(s_edenLines);

            // Radio Grecìa: notizie dinamiche in base all'avanzamento della storia!
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars >= 2 && Random.value < 0.65f)
                return PickNoRepeat(s_wantedFlashLines);

            m_newsPool.Clear();
            m_newsPool.Add("Radio Grecìa (Ninetta): Buongiorno Salento! Le nostre antenne restano accese, contro ogni minaccia.");
            m_newsPool.AddRange(s_greciaBizzarre);
            if (save == null || !save.IsCompleted("c1_01_lu_ritornu"))
                m_newsPool.Add("Radio Grecìa: A Galatina duemila euro a negozio per le luminarie della festa. Chi non paga resta al buio. Chi c'è dietro 'Li Fiacchi'?");
            else
                m_newsPool.Add("Radio Grecìa: Clamoroso a Galatina! Un ragazzo tornato dal Nord ha cacciato due esattori da Piazza San Pietro.");
            if (save != null && save.IsCompleted("c1_02b_gli_ulivi"))
                m_newsPool.Add("Radio Grecìa: Incendio negli uliveti di Galatina. Tra la cenere spunta il cartello di un misterioso «Parco Agrivoltaico San Paolo».");
            if (save != null && save.IsCompleted("c2_02b_radio_pirata"))
                m_newsPool.Add("Radio Grecìa: Siamo tornati in onda! Dopo la lettura del quaderno dei voti, il Prefetto ha sciolto il consiglio comunale di Galatina.");
            if (save != null && save.IsCompleted("c3_01_barocco"))
                m_newsPool.Add("Radio Grecìa: Terremoto a Lecce! Spariti dallo studio Carrozzo gli atti degli uliveti: tra i venditori, decine di defunti.");
            if (save != null && save.IsCompleted("c3_03_vendetta_ragno"))
                m_newsPool.Add("Radio Grecìa: Galatina non si piega! Respinto l'assalto alla pasticceria De Paolis in Piazza San Pietro.");
            if (save != null && save.IsCompleted("c4_02_porto_selvaggio"))
                m_newsPool.Add("Radio Grecìa: Sventato uno sbarco a Porto Selvaggio: sacchi di contanti e manifesti elettorali già stampati. Il Comune è sciolto, la campagna no.");
            if (save != null && save.IsCompleted("c6_01_leuca"))
                m_newsPool.Add("Radio Grecìa: EDIZIONE STRAORDINARIA! Ottavio Scrascia fermato al Faro di Leuca! La commissaria ha il suo «libro dei favori»: trema mezzo Salento.");
            if (save != null && save.IsCompleted("s_gino_01_debiti"))
                m_newsPool.Add("Radio Grecìa: Il Bar Sport di Piazza San Pietro è salvo! Stasera torneo di briscola e caffè in ghiaccio per tutti.");
            if (save != null && save.IsCompleted("s_mimmo_01_alfa_rubata"))
                m_newsPool.Add("Radio Grecìa: Ritrovata a Galatina la leggendaria Alfa Remo 157 di Don Mimmo! L'officina riapre anche per elaborazioni.");
            if (save != null && save.IsCompleted("s_greco_02_retata_copertino"))
                m_newsPool.Add("Radio Grecìa: Blitz notturno a Copertino! Il Maresciallo Greco sequestra un furgone pieno di atti falsi.");
            if (save != null && save.IsCompleted("s_corigliano_pensione"))
                m_newsPool.Add("Radio Grecìa: Corigliano, novantenne trovato nel congelatore: per il figlio era «in Svizzera». Incassate undici pensioni.");
            if (save != null && save.IsCompleted("c2_03_cava"))
                m_newsPool.Add("Radio Grecìa: Fusti di amianto sotto il futuro parco agrivoltaico di Cutrofiano. Energia pulita, sottosuolo meno.");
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

        void InitStyles()
        {
            if (m_stationStyle != null) return;
            m_stationStyle = new GUIStyle(GUI.skin.label) { fontSize = 17, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerLeft, richText = true };
            m_stationStyle.normal.textColor = new Color(1f, 0.85f, 0.35f);
            m_tickerStyle = new GUIStyle(GUI.skin.label) { fontSize = 14, fontStyle = FontStyle.Italic, alignment = TextAnchor.UpperLeft, wordWrap = true, richText = true };
            m_tickerStyle.normal.textColor = new Color(0.92f, 0.96f, 1f);
        }

        void OnGUI()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen || MissionHUD.IsShowingDialogue) return;
            InitStyles();

            // Posizionato in basso a sinistra sopra la minimappa e sopra l'orologio: ZERO sovrapposizioni HUD!
            float baseY = Screen.height - 388f;
            if (Time.time < m_bannerUntil)
                Shadow(new Rect(16, baseY, 420, 26), $"♫  {s_stations[m_station]}", m_stationStyle);

            if (!string.IsNullOrEmpty(m_currentLine) && Time.time < m_lineUntil)
                Shadow(new Rect(16, baseY + 28, 440, 48), m_currentLine, m_tickerStyle);
        }

        static void Shadow(Rect r, string text, GUIStyle style)
        {
            var c = style.normal.textColor;
            style.normal.textColor = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(r.x + 1.5f, r.y + 1.5f, r.width, r.height), text, style);
            style.normal.textColor = c;
            GUI.Label(r, text, style);
        }
    }
}
