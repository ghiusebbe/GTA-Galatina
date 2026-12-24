using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il riepilogo di una missione compiuta: quanto si è guadagnato, quanto ci è voluto, che cosa si è sbloccato e com'è andata a finire.
    /// Da qui si può segnare sulla mappa la prossima. Quando si apre e si chiude è in MissionHUD.Riprova.cs, insieme alla missione fallita.
    /// </summary>
    public partial class MissionHUD
    {
        const int Coppa = 6, Stretta = 7, Corona = 8;       // le caselle di Hud/motivi.png dopo quelle delle cause
        static readonly Color32 s_oro = new Color32(246, 178, 34, 255), s_verde = new Color32(84, 158, 64, 255), s_pergamena = new Color32(222, 200, 158, 255);

        struct Novita { public string nome, valore; public Texture2D figura; public Color colore; }

        // si guarda tutto una volta sola, quando la schermata si apre
        readonly List<Novita> m_novita = new List<Novita>();
        string m_novitaTitolo, m_prossimaDove, m_aChePunto, m_premio;
        Vector3? m_prossima;
        bool m_storiaFinita;

        void ContaCompiuta(MissionManager mm, MissionManager.Esito f)
        {
            int storia = 0, storiaFatte = 0, lavori = 0, lavoriFatti = 0, lavoriPronti = 0;
            MissionData dopo = null;                        // la prossima della storia
            foreach (var m in mm.Missions)
            {
                bool fatta = mm.Save.IsCompleted(m.id);
                if (m.IsSide) { lavori++; if (fatta) lavoriFatti++; else if (mm.IsAvailable(m)) lavoriPronti++; continue; }
                storia++;
                if (fatta) storiaFatte++;
                else if (dopo == null && mm.IsAvailable(m)) dopo = m;
            }
            bool lavoro = f.missione.IsSide;
            m_storiaFinita = !lavoro && storiaFatte == storia;
            m_aChePunto = lavoro ? $"{lavoriFatti} di {lavori}" : $"{storiaFatte} di {storia}";
            m_premio = f.premio > 0 ? "+" + Hud.Euro(f.premio) : null;

            m_novita.Clear();
            foreach (int arma in f.armi) m_novita.Add(new Novita { nome = Weapons.Get(arma).name, valore = "Arma nuova", figura = Hud.Arma(arma) });
            for (int i = 0; i < f.nuove.Count; i++)
            {
                int restano = f.nuove.Count - i;
                if (m_novita.Count == 2 && restano > 1)
                {
                    m_novita.Add(new Novita { nome = $"Altre {restano} missioni", valore = "Sulla mappa", colore = new Color(1f, 1f, 1f, 0f) });
                    break;
                }
                m_novita.Add(DaFare(mm, f.nuove[i]));
            }
            m_novitaTitolo = "Hai sbloccato";
            if (m_novita.Count == 0)                        // niente di nuovo: che cosa resta
            {
                m_novitaTitolo = "E mo'?";
                if (dopo != null) m_novita.Add(DaFare(mm, dopo));
                void Resta(string nome, int quanti) { if (quanti > 0) m_novita.Add(new Novita { nome = nome, valore = Hud.Numero(quanti), colore = new Color(1f, 1f, 1f, 0f) }); }
                Resta("Lavori da fare", lavoriPronti);
                var acts = SalentoActivities.Instance;
                if (acts != null) Resta("Tamburelli da trovare", acts.Collectibles.Count - mm.Save.collectibles.Count);
            }

            // da segnare sulla mappa: la storia, se no un lavoro appena sbloccato, se no il più vicino fra quelli mai fatti
            if (dopo == null && f.nuove.Count > 0) dopo = f.nuove[0];
            if (dopo == null) dopo = PiuVicina(mm, Vicino);
            m_prossima = null;
            if (dopo == null || !Lontano(mm, dopo, out float lontano, out var dove) || lontano < Vicino) return;
            m_prossima = dove;
            m_prossimaDove = $"{dopo.title}: {Dove(dopo, dove)}, a {Hud.Metri(Mathf.RoundToInt(lontano))}";
        }

        const float Vicino = 60f;       // da qui il cerchio si vede: non serve segnarlo

        /// <summary>Fra le missioni mai fatte che si possono cominciare, la più vicina oltre tanti metri.</summary>
        static MissionData PiuVicina(MissionManager mm, float oltre)
        {
            MissionData scelta = null;
            float lontano = float.MaxValue;
            foreach (var m in mm.Missions)
                if (!mm.Save.IsCompleted(m.id) && Lontano(mm, m, out float d, out _) && d >= oltre && d < lontano) { lontano = d; scelta = m; }
            return scelta;
        }

        /// <summary>Quanto è lontano il cerchio da cui comincia. Falso se la missione non si può ancora fare.</summary>
        static bool Lontano(MissionManager mm, MissionData m, out float metri, out Vector3 dove)
        {
            metri = 0f;
            if (!mm.TryGetStartMarkerPosition(m.id, out dove)) return false;
            Vector3 io = Ped.Instance.transform.position;
            metri = Vector2.Distance(new Vector2(io.x, io.z), new Vector2(dove.x, dove.z));
            return true;
        }

        static Novita DaFare(MissionManager mm, MissionData m) => new Novita
        {
            nome = m.title,
            valore = Lontano(mm, m, out float metri, out var dove) ? metri < Vicino ? "Qui vicino" : Dove(m, dove) : "Sulla mappa",
            colore = m.IsSide ? new Color32(62, 160, 74, 255) : new Color32(240, 184, 20, 255)      // come il suo cerchio sulla mappa
        };

        /// <summary>Il paese dove comincia; in campagna il nome del posto ("Masseria Li Ragni").</summary>
        static string Dove(MissionData m, Vector3 p)
        {
            var world = SalentoWorld.Instance;
            var town = world.GetNearestTown(p, out _);
            if (town == null) return "Salento";
            if (world.FuoriPaese(town, p) > 40f)
            {
                foreach (var poi in world.Data.pois) if (poi.id == m.startPoi && !string.IsNullOrEmpty(poi.name)) return SalentoMinimap.SenzaNota(poi.name);
                return "Campagna di " + town.name;
            }
            Vector3 dalCentro = p - world.GetTownCenter(town.id);
            var frazione = town.Frazione(new Vector2(dalCentro.x, dalCentro.z));
            return frazione != null ? frazione.name : town.name;
        }

        void Compiuta(MissionManager mm)
        {
            var f = m_esito;
            float t = Time.unscaledTime - m_esitoDa;
            // i soldi in alto a destra salgono sotto gli occhi
            int soldi = mm.Save.money - Mathf.RoundToInt(f.premio * (1f - Mathf.SmoothStep(0f, 1f, (t - 0.4f) / 0.9f)));
            string sopra = string.IsNullOrEmpty(f.missione.dialectTitle) ? f.missione.title : f.missione.dialectTitle;
            var r = Menu.Apri("compiuta", 0, m_storiaFinita ? "Storia finita" : "Missione compiuta", sopra, 1260f, 800f, soldi);
            float u = Hud.U, alta = Mathf.Min(100f * u, r.height * 0.21f);
            var voce = new Rect(r.x, r.y, Mathf.Min(540f * u, r.width * 0.48f), alta - 10f * u);
            bool continua = Menu.Voce(voce, true, "Continua", "Si torna a giocare", null, Hud.Panna), segna = false;
            if (m_prossima.HasValue)
            {
                voce.y += alta;
                segna = Menu.Voce(voce, true, "Segna la prossima", m_prossimaDove, null, Hud.Panna);
            }

            if (Hud.Adesso)
            {
                float y = r.y + 420f * u;
                CheCosaCambia(new Rect(r.x + 4f * u, voce.yMax + 56f * u, voce.width - 4f * u, 40f * u));
                if (!string.IsNullOrEmpty(f.missione.outro))
                    Nota("Comu è sciuta", Comandi.Testo(f.missione.outro), Rect.MinMaxRect(r.x + 4f * u, y, r.xMax, r.yMax));
                Guadagno(f, new Rect(voce.xMax + 48f * u, r.y, r.xMax - voce.xMax - 48f * u, y - r.y));
            }

            if (m_prossima.HasValue) Menu.ComandoScegli();
            Menu.ComandoConferma("Conferma");
            continua |= Menu.Comando(KeyCode.Escape, "Continua");
            Menu.Chiudi();
            if (!SiSceglie(mm) || (!continua && !segna)) return;
            if (segna && SalentoMinimap.Instance != null) SalentoMinimap.Instance.Segna(m_prossima.Value);
            mm.LasciaStare();
            ChiudiEsito();
        }

        /// <summary>A sinistra sotto le voci, una riga per ogni cosa nuova: le armi col loro disegno, le missioni col colore del cerchio.</summary>
        void CheCosaCambia(Rect r)
        {
            if (m_novita.Count == 0) return;
            float u = Hud.U;
            Hud.Riga(m_novitaTitolo, r.x, r.y, 31f * u, Hud.Rosso, 0f, Hud.Mano.Penna);
            r.y += 10f * u;
            float posto = 0f;
            foreach (var n in m_novita) posto = Mathf.Max(posto, n.figura != null ? 72f * u : n.colore.a > 0f ? 26f * u : 0f);
            foreach (var n in m_novita)
            {
                Menu.Dato(new Rect(r.x + posto, r.y, r.width - posto, r.height), n.nome, n.valore, Hud.Tufo);
                if (n.figura != null)
                {
                    // le armi sono scure: su una targhetta chiara si riconoscono
                    var targhetta = new Rect(r.x, r.y + 2f * u, 58f * u, r.height - 6f * u);
                    Hud.Arrotondato(targhetta, s_pergamena, 7f * u);
                    GUI.DrawTexture(targhetta, n.figura, ScaleMode.ScaleToFit, true);
                }
                else if (n.colore.a > 0f) Hud.Arrotondato(new Rect(r.x + Mathf.Max(0f, posto - 12f * u) * 0.5f - 7f * u, r.center.y - 7f * u, 14f * u, 14f * u), n.colore, 14f * u);
                r.y += r.height;
            }
        }

        /// <summary>A destra: il premio, col suo disegno sulla pelle del tamburello, e i numeri della missione.</summary>
        void Guadagno(MissionManager.Esito f, Rect r)
        {
            float u = Hud.U, d = 216f * u, y = r.y + d + 12f * u, alta = 46f * u;
            bool lavoro = f.missione.IsSide;
            Tamburello(new Rect(r.x, r.y - 6f * u, d, d), m_storiaFinita ? Corona : lavoro ? Stretta : Coppa, lavoro ? s_verde : s_oro);
            float x = r.x + d + 26f * u, larga = r.xMax - x, mezzo = r.y + d * 0.5f - 6f * u;
            if (m_premio != null)
            {
                Hud.Riga("Hai guadagnato", x, mezzo - 34f * u, 26f * u, Hud.Panna);
                Hud.ScrittaACapo(m_premio, x, mezzo - 18f * u, larga, 62f * u, Hud.Tufo);
            }
            else Hud.ScrittaACapo("Stavolta niente soldi", x, mezzo - 54f * u, larga, 38f * u, Hud.Tufo);

            Menu.Dato(new Rect(r.x, y, r.width, alta), "Quanto è durata", m_durata, Hud.Tufo);
            Menu.Dato(new Rect(r.x, y + alta, r.width, alta), "Tentativi", f.tentativo == 1 ? "Al primo colpo" : m_tentativo, f.tentativo == 1 ? Hud.Verde : Hud.Tufo);
            Menu.Dato(new Rect(r.x, y + alta * 2f, r.width, alta), lavoro ? "Lavori fatti" : "Storia", m_aChePunto, Hud.Tufo);
        }
    }
}
