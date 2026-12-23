using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Lavori ripetibili alla GTA (taxi, ambulanza...): sul veicolo giusto premi L e fai consegne a livelli
    /// finché non scade il tempo. Primo lavoro: consegne di pasticciotti con l'Apetta (modello 600):
    /// si caricano 3 cassette alla pasticceria più vicina e si portano a bar, caffè e alimentari dei locali
    /// della mappa (negozi.json); ogni consegna dà paga e secondi, gli urti rompono i pasticciotti (meno mancia).
    /// </summary>
    public class SalentoJobs : MonoBehaviour
    {
        public static SalentoJobs Instance { get; private set; }
        public KeyCode jobKey = KeyCode.L;

        public const int ApeModel = 600;
        const int Cassette = 3;
        const int LivelloPremio = 10, Premio = 500;

        enum Fase { Spento, Carico, Consegna, Gara }
        Fase m_fase;
        int m_livello, m_cassette, m_guadagno;
        float m_scadenza = -1f, m_fuoriDal = -1f, m_salute;
        string m_dest, m_destNome;
        Vector3 m_destPos;
        MissionMarker m_marker;
        string m_avviso; float m_avvisoFino;
        readonly System.Random m_rng = new System.Random();
        readonly List<string> m_pasticcerie = new List<string>(), m_clienti = new List<string>();

        /// <summary>Destinazione del lavoro in corso (per la minimappa), null se nessun lavoro.</summary>
        public Vector3? Target => m_fase == Fase.Spento ? (Vector3?)null : m_destPos;
        public bool Active => m_fase != Fase.Spento;

        void Awake() { Instance = this; }
        void OnDestroy() { if (Instance == this) Instance = null; }

        void ElencaLocali(SalentoWorld w)
        {
            foreach (var p in w.Data.pois)
            {
                if (p.landmark != "negozio" || string.IsNullOrEmpty(p.name)) continue;
                if (p.name.StartsWith("Pasticceria")) m_pasticcerie.Add(p.id);
                else if (p.name.StartsWith("Bar") || p.name.StartsWith("Caffè") || p.name.StartsWith("Alimentari")
                         || p.name.StartsWith("Salumeria") || p.name.StartsWith("Ristorante") || p.name.StartsWith("Pizzeria")
                         || p.name.StartsWith("Rosticceria") || p.name.StartsWith("Trattoria"))
                    m_clienti.Add(p.id);
            }
            if (w.TryGetPoi("galatina_pasticceria", out _, out _)) m_pasticcerie.Add("galatina_pasticceria");
        }

        void Update()
        {
            var w = SalentoWorld.Instance;
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (w == null || !w.IsBuilt || mm == null) return;
            if (m_pasticcerie.Count == 0 && m_clienti.Count == 0) ElencaLocali(w);

            if (m_fase == Fase.Spento)
            {
                if (me != null && !me.IsDead && mm.ActiveMission == null && !PlayerController.UiOpen
                    && Salento.Core.Comandi.Giu(jobKey))
                {
                    if (InApe(me)) Inizia(w, me);
                    else if (InAuto(me)) IniziaGara(w, me);
                }
                return;
            }

            // fine del lavoro: morte, missione, Apetta distrutta, a piedi troppo a lungo, tempo scaduto, tasto L
            if (me == null || me.IsDead) { Finisci("Lavoro finito"); return; }
            if (mm.ActiveMission != null) { Finisci(null); return; }
            if (Salento.Core.Comandi.Giu(jobKey) && !PlayerController.UiOpen) { Finisci("Hai smesso di lavorare"); return; }
            bool gara = m_fase == Fase.Gara;
            if (gara ? !InAuto(me) : !InApe(me))
            {
                if (m_fuoriDal < 0f) m_fuoriDal = Time.time;
                if (Time.time - m_fuoriDal > 10f) { Finisci(gara ? "Sei sceso dal mezzo" : "Hai lasciato l'Apetta"); return; }
            }
            else m_fuoriDal = -1f;
            if (Time.time > m_scadenza) { Finisci(gara ? "Tempo scaduto" : "Tempo scaduto: i pasticciotti si sono freddati"); return; }
            if (gara)
            {
                Vector3 g = me.transform.position - m_destPos; g.y = 0f;
                if (g.magnitude < 25f) ArrivatoGara(w, me);   // al traguardo si passa di corsa
                return;
            }

            // arrivo: vicino alla porta e quasi fermi
            Vector3 d = me.transform.position - m_destPos; d.y = 0f;
            var car = me.CurrentVehicle;
            if (car != null && d.magnitude < 7f && Mathf.Abs(car.Speed) < 3f) Arrivato(w, car);
        }

        // ------------------------------------------------------------------ corse a tempo tra paesi
        static bool InAuto(Ped me) => me.CurrentVehicle != null && !me.CurrentVehicle.IsWrecked && me.CurrentVehicle.Model != ApeModel;

        void IniziaGara(SalentoWorld w, Ped me)
        {
            m_livello = 0; m_guadagno = 0; m_dest = null;
            if (!ProssimaTappa(w, me.transform.position)) { Avvisa("Nessun paese abbastanza vicino per una corsa"); return; }
            Avvisa($"Corsa a tempo: arriva a {m_destNome}");
            SalentoAudio.PlayUi("ui_ok");
        }

        /// <summary>Traguardo: una strada vicino al centro di un paese a 1,2-6 km, diverso dall'ultimo. Tempo sulla distanza.</summary>
        bool ProssimaTappa(SalentoWorld w, Vector3 da)
        {
            var scelti = new List<Salento.Geo.TownData>();
            foreach (var t in w.Data.towns)
            {
                float d = Vector3.Distance(w.GetTownCenter(t.id), da);
                if (t.id != m_dest && d > 1200f && d < 6000f) scelti.Add(t);
            }
            if (scelti.Count == 0) return false;
            var paese = scelti[m_rng.Next(scelti.Count)];
            Vector3 c = w.GetTownCenter(paese.id);
            var net = TrafficManager.Network;
            int nodo = net != null ? net.RandomNodeAround(c, 0f, 150f, m_rng) : -1;
            m_fase = Fase.Gara;
            m_dest = paese.id;
            m_destNome = paese.name;
            m_destPos = nodo >= 0 ? Rilievo.A(net.nodes[nodo].pos) : c;
            if (m_marker != null) Destroy(m_marker.gameObject);
            m_marker = MissionMarker.Create(m_destPos, 12f, MissionMarker.Kind.Destination, m_destNome);
            // ponytail: tempo sulla linea d'aria (x1,3 per le curve, 72 km/h di media, meno 2% a tappa); stima non provata
            // guidando: se le tappe risultano impossibili o regalate si cambia qui
            float secondi = 15f + Vector3.Distance(da, m_destPos) * 1.3f / 20f * Mathf.Max(0.8f, 1f - 0.02f * m_livello);
            m_scadenza = Time.time + secondi;
            return true;
        }

        void ArrivatoGara(SalentoWorld w, Ped me)
        {
            var save = MissionManager.Instance.Save;
            m_livello++;
            int avanzo = Mathf.Max(0, Mathf.FloorToInt(m_scadenza - Time.time));
            int paga = 40 + 15 * m_livello + Mathf.Min(avanzo, 60);
            m_guadagno += paga;
            save.AddMoney(paga);
            if (m_livello > save.jobBestGara) { save.jobBestGara = m_livello; save.Store(); }
            SalentoAudio.PlayUi("ui_ok");
            string nome = m_destNome;
            if (!ProssimaTappa(w, me.transform.position)) { Finisci("Nessun altro paese vicino"); return; }
            Avvisa($"{nome}: +{paga} € ({avanzo} s di vantaggio). Ora {m_destNome}!");
        }

        static bool InApe(Ped me) => me.CurrentVehicle != null && !me.CurrentVehicle.IsWrecked && me.CurrentVehicle.Model == ApeModel;

        void Inizia(SalentoWorld w, Ped me)
        {
            m_livello = 0; m_guadagno = 0; m_cassette = 0;
            if (!VaiA(w, Vicina(w, me.transform.position, m_pasticcerie), Fase.Carico)) { Avvisa("Nessuna pasticceria qui vicino"); m_fase = Fase.Spento; return; }
            m_scadenza = Time.time + 25f + Vector3.Distance(me.transform.position, m_destPos) / 8f;
            Avvisa("Consegne di pasticciotti: vai a caricare");
            SalentoAudio.PlayUi("ui_ok");
        }

        void Arrivato(SalentoWorld w, Car car)
        {
            var save = MissionManager.Instance.Save;
            Vector3 qui = m_destPos;
            if (m_fase == Fase.Carico)
            {
                m_cassette = Cassette;
                m_salute = car.Health;
                Avvisa($"Caricate {Cassette} cassette di pasticciotti");
            }
            else
            {
                m_livello++;
                m_cassette--;
                // mancia: piena se l'Apetta non ha preso colpi dal carico, zero se ha perso 150 punti o più
                int mancia = Mathf.RoundToInt(10f * Mathf.Clamp01(1f - (m_salute - car.Health) / 150f));
                int paga = 15 + 5 * m_livello + mancia;
                m_guadagno += paga;
                save.AddMoney(paga);
                string extra = mancia >= 8 ? "" : mancia > 0 ? " (qualche pasticciotto rotto)" : " (pasticciotti schiacciati, niente mancia)";
                Avvisa($"Consegnato a {m_destNome}: +{paga} €{extra}");
                if (m_livello > save.jobBestApe)
                {
                    bool premio = m_livello >= LivelloPremio && save.jobBestApe < LivelloPremio;
                    save.jobBestApe = m_livello;
                    if (premio)
                    {
                        save.AddMoney(Premio);
                        MissionManager.Instance.ShowBigMessage("CORRIERE DEI PASTICCIOTTI", $"Livello {LivelloPremio}: premio di {Premio} €");
                    }
                    save.Store();
                }
            }
            SalentoAudio.PlayUi("ui_ok");

            bool ok = m_cassette > 0
                ? VaiA(w, Cliente(qui), Fase.Consegna)
                : VaiA(w, Vicina(w, qui, m_pasticcerie), Fase.Carico);
            if (!ok) { Finisci("Nessun locale da servire qui"); return; }
            // secondi in più per la prossima tappa: in proporzione alla distanza (Apetta ~30 km/h su strade di paese)
            // i secondi avanzati si accumulano, ma la riserva non supera 3 minuti (o 1,5 volte la tappa lunga)
            float tappa = 10f + Vector3.Distance(qui, m_destPos) / 7f;
            m_scadenza = Mathf.Min(Mathf.Max(m_scadenza, Time.time) + tappa, Time.time + Mathf.Max(180f, tappa * 1.5f));
        }

        string Vicina(SalentoWorld w, Vector3 p, List<string> ids)
        {
            string best = null; float bd = float.MaxValue;
            foreach (var id in ids)
            {
                if (!w.TryGetPoi(id, out var q, out _)) continue;
                float d = (q - p).sqrMagnitude;
                if (d < bd) { bd = d; best = id; }
            }
            return best;
        }

        /// <summary>Locale a caso a una distanza che cresce col livello (da 150-700 m fino ai paesi vicini).</summary>
        string Cliente(Vector3 da)
        {
            var w = SalentoWorld.Instance;
            float max = Mathf.Min(700f + 180f * m_livello, 4000f), min = Mathf.Min(150f + 40f * m_livello, 900f);
            var scelti = new List<string>();
            foreach (var id in m_clienti)
                if (w.TryGetPoi(id, out var q, out _) && id != m_dest)
                {
                    float d = Vector3.Distance(q, da);
                    if (d >= min && d <= max) scelti.Add(id);
                }
            if (scelti.Count == 0)
            {
                // nessuno nella fascia: quello che ne esce di meno, mai il locale appena servito (pagherebbe di nuovo da fermi)
                string best = null; float bd = float.MaxValue;
                foreach (var id in m_clienti)
                    if (id != m_dest && w.TryGetPoi(id, out var q, out _))
                    {
                        float d = Vector3.Distance(q, da);
                        float fuori = d < min ? min - d : d - max;
                        if (fuori < bd) { bd = fuori; best = id; }
                    }
                return best;
            }
            return scelti[m_rng.Next(scelti.Count)];
        }

        bool VaiA(SalentoWorld w, string id, Fase fase)
        {
            if (id == null || !w.TryGetPoi(id, out var pos, out var rot)) return false;
            m_fase = fase;
            m_dest = id;
            m_destNome = NomeDi(w, id);
            // davanti alla vetrina, sulla strada
            m_destPos = w.FindFreeSpot(pos + rot * Vector3.forward * 3f, 1.2f);
            if (m_marker != null) Destroy(m_marker.gameObject);
            m_marker = MissionMarker.Create(m_destPos, 3f, MissionMarker.Kind.Destination, m_destNome);
            return true;
        }

        static string NomeDi(SalentoWorld w, string id)
        {
            foreach (var p in w.Data.pois) if (p.id == id) return p.name;
            return id;
        }

        void Finisci(string perche)
        {
            if (m_marker != null) Destroy(m_marker.gameObject);
            m_marker = null;
            m_scadenza = -1f;
            m_fuoriDal = -1f;
            if (perche != null)
                Avvisa($"{perche}. {(m_fase == Fase.Gara ? "Tappe" : "Consegne")}: {m_livello}, guadagno: {m_guadagno} €");
            m_fase = Fase.Spento;
        }

        void Avvisa(string s) { m_avviso = s; m_avvisoFino = Time.time + 4f; }

        // ------------------------------------------------------------------ interfaccia
        GUIStyle m_style, m_big;

        void OnGUI()
        {
            var me = Ped.Instance;
            var mm = MissionManager.Instance;
            if (me == null || mm == null) return;
            if (m_style == null)
            {
                m_style = new GUIStyle(GUI.skin.label) { fontSize = 20, alignment = TextAnchor.MiddleCenter, richText = true };
                m_big = new GUIStyle(m_style) { fontSize = 22, alignment = TextAnchor.MiddleRight };
            }
            float W = Screen.width, H = Screen.height;

            if (m_fase == Fase.Spento)
            {
                if (InApe(me) && mm.ActiveMission == null && !PlayerController.UiOpen)
                    Ombra(new Rect(W / 2f - 260, H - 156, 520, 28),
                        $"<color=#ffd24d><b>[{Salento.Core.Comandi.Nome(jobKey)}]</b></color> Consegne di pasticciotti" +
                        (mm.Save.jobBestApe > 0 ? $"  <color=#bbbbbb>(record: {mm.Save.jobBestApe})</color>" : ""), m_style);
                else if (InAuto(me) && mm.ActiveMission == null && !PlayerController.UiOpen && Mathf.Abs(me.CurrentVehicle.Speed) < 2f)
                    Ombra(new Rect(W / 2f - 260, H - 156, 520, 28),
                        $"<color=#ffd24d><b>[{Salento.Core.Comandi.Nome(jobKey)}]</b></color> Corsa a tempo tra i paesi" +
                        (mm.Save.jobBestGara > 0 ? $"  <color=#bbbbbb>(record: {mm.Save.jobBestGara} tappe)</color>" : ""), m_style);
            }
            else
            {
                string obiettivo = m_fase == Fase.Gara ? $"Corri fino a <b>{m_destNome}</b>"
                    : m_fase == Fase.Carico
                    ? $"Carica i pasticciotti da <b>{m_destNome}</b>"
                    : $"Porta i pasticciotti a <b>{m_destNome}</b>  ({m_cassette} cassette)";
                Vector3 to = m_destPos - me.transform.position;
                float d = new Vector2(to.x, to.z).magnitude;
                obiettivo += $"   <color=#9fd8ff>{(d > 1000 ? (d / 1000f).ToString("0.0") + " km" : Mathf.RoundToInt(d) + " m")}</color>";
                if (string.IsNullOrEmpty(mm.CurrentObjective))
                    Ombra(new Rect(W * 0.16f, 14, W * 0.68f, 60), obiettivo, m_style);
                int t = Mathf.Max(0, Mathf.CeilToInt(m_scadenza - Time.time));
                string col = t <= 15 ? "#ff6666" : "#ffd24d";
                Ombra(new Rect(W - 380, WantedSystem.HudSotto, 360, 30),
                    $"{(m_fase == Fase.Gara ? "Tappa" : "Livello")} {m_livello + (m_fase == Fase.Gara ? 1 : 0)}   <color={col}><b>{t / 60}:{t % 60:00}</b></color>", m_big);
                if (m_fuoriDal > 0f)
                    Ombra(new Rect(W / 2f - 260, H * 0.3f, 520, 30),
                        $"<color=#ff6666>Torna {(m_fase == Fase.Gara ? "al volante" : "sull'Apetta")}! {Mathf.CeilToInt(10f - (Time.time - m_fuoriDal))}</color>", m_style);
            }
            if (Time.time < m_avvisoFino && m_avviso != null)
                Ombra(new Rect(W * 0.2f, H * 0.22f, W * 0.6f, 30), m_avviso, m_style);
        }

        static void Ombra(Rect r, string text, GUIStyle st)
        {
            var c = GUI.color;
            GUI.color = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), System.Text.RegularExpressions.Regex.Replace(text, "<color=[^>]*>|</color>", ""), st);
            GUI.color = c;
            GUI.Label(r, text, st);
        }
    }
}
