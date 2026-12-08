using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Radio salentina (tasto R per cambiare stazione): Radio Norma, Radio Grecìa (con Ninetta, notizie
    /// che reagiscono ai capitoli completati nella storia) e TeleRamo FM (pubblicità e calcio locale).
    /// Non disturba mai i dialoghi delle missioni.
    /// </summary>
    public class SalentoRadio : MonoBehaviour
    {
        public KeyCode switchKey = KeyCode.R;

        static readonly string[] s_stations =
        {
            "Spenta",
            "Radio Norma — Pizzica & Tradizione",
            "Radio Grecìa — Con Ninetta (Notizie)",
            "TeleRamo FM — Sport & Pubblicità"
        };

        static readonly string[] s_normaLines =
        {
            "Radio Norma: sempre accesa, comu la nonna! E pizzica la domenica!",
            "♪ Tamburelli in diretta da Piazza San Pietro: 'Pizzica de Galatina' ♪",
            "Radio Norma: chi balla la pizzica nu sente la stanchezza!",
            "♪ 'Kalinifta' — dedicata a tutti i paesi della Grecìa salentina ♪",
            "Radio Norma: ricordate, lu pasticciottu se mangia cautu!"
        };

        static readonly string[] s_teleramoLines =
        {
            "TeleRamo FM: Caffè Quinta — lu caffè de Lecce, tostatu comu 'na fiata!",
            "TeleRamo FM: Birra Ruffo! Na Ruffo e passa la calura!",
            "TeleRamo FM: Forza Lupi! Domenica tutti allo stadio — e in sala slot già girano i virtualini!",
            "TeleRamo FM: Ferrovie del Sud Estremo — prima o poi arriviamo.",
            "TeleRamo FM: Banca Impopolare Pugliese — i tuoi soldi, i nostri interessi!",
            "TeleRamo FM: Sala Slot SalentoBet: virtualini ogni minuto e Slot La Taranta d'Oro!"
        };

        int m_station = 1; // parte su Radio Norma quando si sale in macchina
        float m_bannerUntil;
        string m_currentLine;
        float m_lineUntil;
        float m_nextLineAt = 16f;
        bool m_wasInCar;

        GUIStyle m_stationStyle, m_tickerStyle;
        readonly List<string> m_newsPool = new List<string>(12);

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen) return;

            var ped = Ped.Instance;
            bool inCar = ped != null && (ped.IsInVehicle || ped.IsInBoat);
            if (inCar && !m_wasInCar && m_station > 0)
            {
                m_bannerUntil = Time.time + 3.5f;
                m_nextLineAt = Time.time + 6f;
            }
            m_wasInCar = inCar;

            if (Input.GetKeyDown(switchKey))
            {
                m_station = (m_station + 1) % s_stations.Length;
                m_bannerUntil = Time.time + 3.5f;
                m_currentLine = null;
                m_nextLineAt = Time.time + 2.5f;
                SalentoAudio.PlayUi("hit");
            }

            if (m_station == 0) return;

            // trasmette soprattutto in auto (o subito dopo aver premuto R)
            if (Time.time >= m_nextLineAt && (inCar || Time.time < m_bannerUntil + 5f))
            {
                m_nextLineAt = Time.time + Random.Range(18f, 28f);
                var mm = MissionManager.Instance;
                // non sovrapporsi durante un dialogo di missione
                if (mm != null && mm.ActiveMission != null && string.IsNullOrEmpty(mm.CurrentObjective)) return;
                m_currentLine = PickLine(mm?.Save);
                m_lineUntil = Time.time + 7f;
            }
        }

        string PickLine(SalentoSave save)
        {
            if (m_station == 1)
                return s_normaLines[Random.Range(0, s_normaLines.Length)];
            if (m_station == 3)
                return s_teleramoLines[Random.Range(0, s_teleramoLines.Length)];

            // Radio Grecìa: notizie dinamiche in base all'avanzamento della storia!
            m_newsPool.Clear();
            m_newsPool.Add("Radio Grecìa (Ninetta): Buongiorno Salento! Le nostre antenne restano accese, contro ogni minaccia.");
            if (save == null || !save.IsCompleted("c1_01_lu_ritornu"))
            {
                m_newsPool.Add("Radio Grecìa: A Galatina i commercianti denunciano nuove pressioni. Chi c'è dietro 'Li Fiacchi'?");
            }
            else
            {
                m_newsPool.Add("Radio Grecìa: Clamoroso a Galatina! Un ragazzo tornato dal Nord ha cacciato due esattori da Piazza San Pietro.");
            }
            if (save != null && save.IsCompleted("c1_02b_gli_ulivi"))
                m_newsPool.Add("Radio Grecìa: Nelle campagne di Galatina respinto un tentativo di occupazione di un uliveto secolare!");
            if (save != null && save.IsCompleted("c2_02b_radio_pirata"))
                m_newsPool.Add("Radio Grecìa: Grazie a un amico coraggioso siamo tornati in onda! I nomi del libro dei conti sono ormai di tutti.");
            if (save != null && save.IsCompleted("c3_01_barocco"))
                m_newsPool.Add("Radio Grecìa: Terremoto a Lecce! Spariti dallo studio Carrozzo i finti atti di compravendita su Porto Selvaggio.");
            if (save != null && save.IsCompleted("c3_03_vendetta_ragno"))
                m_newsPool.Add("Radio Grecìa: Galatina non si piega! Respinto l'assalto alla pasticceria De Paolis in Piazza San Pietro.");
            if (save != null && save.IsCompleted("c4_02_porto_selvaggio"))
                m_newsPool.Add("Radio Grecìa: Sventato uno sbarco misterioso nella pineta di Porto Selvaggio! Si parla di casse di contanti.");
            if (save != null && save.IsCompleted("c6_01_leuca"))
                m_newsPool.Add("Radio Grecìa: EDIZIONE STRAORDINARIA! Ottavio Spada fermato al Faro di Leuca! Porto Selvaggio resta del Salento!");
            if (save != null && save.IsCompleted("s_gino_01_debiti"))
                m_newsPool.Add("Radio Grecìa: Il Bar Sport di Piazza San Pietro è salvo! Stasera torneo di briscola e caffè in ghiaccio per tutti.");
            if (save != null && save.IsCompleted("s_mimmo_01_alfa_rubata"))
                m_newsPool.Add("Radio Grecìa: Ritrovata a Galatina la leggendaria Alfa Remo 157 di Don Mimmo! L'officina riapre anche per elaborazioni.");
            if (save != null && save.IsCompleted("s_greco_02_retata_copertino"))
                m_newsPool.Add("Radio Grecìa: Blitz notturno a Copertino! Il Maresciallo Greco sequestra un furgone pieno di atti falsi.");
            if (save != null && save.IsCompleted("s_marra_02_tradimento"))
                m_newsPool.Add("Radio Grecìa: Clamoroso! L'ingegner Corrado Marra collabora con la giustizia: crolla il castello di carte del resort!");

            // Flash live su meteo salentino e inseguimenti Carabinieri
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars >= 2)
                return "Radio Grecìa — FLASH: Pattuglie dei Carabinieri in azione nel Salento! Sirene spiegate lungo le strade provinciali.";
            var atmo = SalentoAtmosphere.Instance;
            if (atmo != null)
            {
                if (atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo)
                    m_newsPool.Add("Radio Grecìa Meteo: Temporale estivo sulla Terra d'Otranto! Prudenza su statali e litoranea.");
                else if (atmo.CurrentWeather == SalentoAtmosphere.Weather.Scirocco)
                    m_newsPool.Add("Radio Grecìa Meteo: Vento caldo di scirocco su tutto il Salento, mare mosso sullo Ionio.");
            }
            return m_newsPool[Random.Range(0, m_newsPool.Count)];
        }

        void InitStyles()
        {
            if (m_stationStyle != null) return;
            m_stationStyle = new GUIStyle(GUI.skin.label) { fontSize = 18, fontStyle = FontStyle.Bold, alignment = TextAnchor.UpperLeft, richText = true };
            m_stationStyle.normal.textColor = new Color(1f, 0.85f, 0.35f);
            m_tickerStyle = new GUIStyle(GUI.skin.label) { fontSize = 15, fontStyle = FontStyle.Italic, alignment = TextAnchor.UpperLeft, wordWrap = true, richText = true };
            m_tickerStyle.normal.textColor = new Color(0.92f, 0.96f, 1f);
        }

        void OnGUI()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen) return;
            InitStyles();

            if (Time.time < m_bannerUntil)
                Shadow(new Rect(18, 16, 460, 32), $"♫  {s_stations[m_station]}", m_stationStyle);

            if (!string.IsNullOrEmpty(m_currentLine) && Time.time < m_lineUntil)
                Shadow(new Rect(18, 48, 520, 54), m_currentLine, m_tickerStyle);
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
