using System.Collections.Generic;
using Salento.Missions;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// La base di Galatina è zona proibita: davanti ai cancelli arriva l'avviso, dentro la rete scattano quattro stelle,
    /// la sirena e i militari che sparano. Vale anche a sorvolarla bassi. Gli avieri di guardia (posti e altane in
    /// aeroporto.json) esistono solo vicino al giocatore; con l'allarme arrivano i rinforzi. Fuori ci pensano i Carabinieri.
    /// </summary>
    public class ZonaMilitare : MonoBehaviour
    {
        public const int ModelloAviere = 282;         // personaggi.json: "aviere"
        public const int Stelle = 4;
        const float Tolleranza = 2.5f;                // secondi per tornare indietro prima che sparino
        const float QuotaVietata = 70f;               // metri: più in alto si può passare
        const float RaggioGuardie = 170f, Sparisce = 260f, Lontano = 500f;
        const int MaxGuardie = 12, MaxAssalto = 9;

        /// <summary>I militari stanno sparando al giocatore: finché è così i Carabinieri restano fuori.</summary>
        public static bool Allarme { get; private set; }

        class Guardia { public PedAI ai; public int posto = -1; }
        readonly List<Guardia> m_guardie = new List<Guardia>();
        readonly HashSet<int> m_caduti = new HashSet<int>();         // posti rimasti vuoti finché non ci si allontana
        static readonly RaycastHit[] s_vista = new RaycastHit[12];
        float m_dentroDa = -1f, m_ultimoAvviso = -100f, m_prossimoRinforzo, m_ultimaVista = -100f;
        AudioSource m_sirena;

        void Start() => InvokeRepeating(nameof(Tick), 1.5f, 0.25f);

        void OnDestroy() => Allarme = false;

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var io = Ped.Instance;
            if (world == null || !world.IsBuilt || Aeroporto.Recinto.Count < 3 || PlayerController.CutsceneActive) return;
            if (io == null || io.IsDead) { Calma(); return; }

            Vector3 p = io.transform.position;
            bool dentro = Aeroporto.Dentro(p);
            float rete = dentro ? 0f : Aeroporto.DistanzaRete(p);
            if (rete > Lontano)
            {
                if (m_guardie.Count > 0 || m_caduti.Count > 0) { Calma(); Congeda(p, 0f); m_caduti.Clear(); }
                return;
            }

            bool basso = p.y - Rilievo.Quota(p) < QuotaVietata;
            Violazione(io, dentro && basso);
            // l'allarme resta finché è dentro, o appena fuori dalla rete mentre lo cercano ancora
            bool cercato = WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0;
            Allarme = cercato && basso && (dentro ? m_dentroDa >= 0f && Time.time - m_dentroDa >= Tolleranza : rete < 60f && (Allarme || Time.time - m_ultimaVista < 6f));
            Sirena();
            Guardie(io, p, dentro);
        }

        void Violazione(Ped io, bool violata)
        {
            var mm = MissionManager.Instance;
            if (!violata)
            {
                m_dentroDa = -1f;
                if (Time.time - m_ultimoAvviso < 90f || io.IsInPlane || mm == null) return;
                foreach (var c in Aeroporto.Dati.cancelli)
                    if ((Aeroporto.InGioco(c.x, c.y) - io.transform.position).sqrMagnitude < 45f * 45f)
                    {
                        m_ultimoAvviso = Time.time;
                        mm.ShowBigMessage("Limite invalicabile", "Zona militare: oltre la sbarra sparano");
                        return;
                    }
                return;
            }
            if (m_dentroDa < 0f)
            {
                m_dentroDa = Time.time;
                if (WantedSystem.Instance != null && WantedSystem.Instance.Stars < Stelle && Time.time - m_ultimoAvviso > 8f)
                {
                    m_ultimoAvviso = Time.time;
                    if (mm != null) mm.ShowBigMessage("Zona militare", "Torna indietro o aprono il fuoco!");
                }
            }
            if (Time.time - m_dentroDa < Tolleranza) return;
            var w = WantedSystem.Instance;
            if (w != null && w.Stars < Stelle) WantedSystem.ReportCrime(Stelle);
            // dentro la rete lo cercano finché non se ne va: per seminarli bisogna uscire
            WantedSystem.Avvistato();
        }

        void Guardie(Ped io, Vector3 p, bool dentro)
        {
            int assalto = 0;
            bool visto = false;
            for (int i = m_guardie.Count - 1; i >= 0; i--)
            {
                var g = m_guardie[i];
                bool morta = g.ai == null || g.ai.MyPed == null || g.ai.MyPed.IsDead;
                float d = morta ? 0f : Vector3.Distance(g.ai.transform.position, p);
                if (morta || d > Sparisce)
                {
                    if (morta && g.posto >= 0) m_caduti.Add(g.posto);
                    if (!morta) Destroy(g.ai.gameObject);
                    m_guardie.RemoveAt(i);          // il corpo di chi è caduto lo toglie Ped, dopo un po'
                    continue;
                }
                if (Allarme)
                {
                    if (g.ai.mode != PedAI.Mode.Hostile) g.ai.StartChasing(io);
                    if (!g.ai.fermo) assalto++;
                    visto = visto || (d < 110f && Vede(g.ai.transform.position + Vector3.up * 1.5f, io));
                }
                else if (g.ai.mode == PedAI.Mode.Hostile && (WantedSystem.Instance == null || WantedSystem.Instance.Stars == 0 || Time.time - m_ultimaVista > 12f))
                    g.ai.StartIdling();
            }
            if (visto) { m_ultimaVista = Time.time; WantedSystem.Avvistato(); }

            if (m_guardie.Count < MaxGuardie && Monta(p)) return;    // una persona nuova per volta: niente scatti
            if (Allarme && dentro && assalto < MaxAssalto && Time.time >= m_prossimoRinforzo)
                m_prossimoRinforzo = Time.time + (Rinforzo(io, p) ? 4f : 1f);
        }

        /// <summary>Mette in servizio la guardia del posto libero più vicino al giocatore.</summary>
        bool Monta(Vector3 p)
        {
            var posti = Aeroporto.Dati.posti;
            var altane = Aeroporto.Dati.altane;
            int scelto = -1;
            float migliore = RaggioGuardie * RaggioGuardie;
            for (int i = 0; i < posti.Count + altane.Count; i++)
            {
                if (m_caduti.Contains(i) || Occupato(i)) continue;
                var q = i < posti.Count ? posti[i] : altane[i - posti.Count];
                float d = (Aeroporto.InGioco(q.x, q.y) - p).sqrMagnitude;
                if (d < migliore) { migliore = d; scelto = i; }
            }
            if (scelto < 0) return false;
            bool torre = scelto >= posti.Count;
            var s = torre ? altane[scelto - posti.Count] : posti[scelto];
            var g = Arma(Aeroporto.InGioco(s.x, s.y, torre ? 5.82f : s.h + 0.05f), Quaternion.Euler(0f, s.r, 0f));
            g.posto = scelto;
            if (!torre) return true;
            g.ai.fermo = true;                      // dall'altana non si scende: spara da lì, col fucile
            g.ai.portata = 95f;
            g.ai.MyPed.Weapon = 357;
            return true;
        }

        bool Occupato(int posto)
        {
            for (int i = 0; i < m_guardie.Count; i++) if (m_guardie[i].posto == posto) return true;
            return false;
        }

        Guardia Arma(Vector3 p, Quaternion r)
        {
            var ai = PedAI.Spawn(ModelloAviere, p, r);
            ai.gameObject.AddComponent<MilitareTag>();
            ai.precisione = 0.55f;
            ai.portata = 46f;
            ai.MyPed.Weapon = 352;
            ai.MyPed.MaxHealth = ai.MyPed.Health = 130f;
            var g = new Guardia { ai = ai };
            m_guardie.Add(g);
            return g;
        }

        /// <summary>Altri militari di corsa da dove il giocatore non guarda: lungo i viali (dai lampioni), mai fuori dalla rete.</summary>
        bool Rinforzo(Ped io, Vector3 p)
        {
            var l = Aeroporto.Dati.lampioni;
            int n = l.Count / 2;
            for (int k = 0; k < 24 && n > 0; k++)
            {
                int i = Random.Range(0, n);
                Vector3 q = Aeroporto.InGioco(l[i * 2] + Random.Range(-2f, 2f), l[i * 2 + 1] + Random.Range(-2f, 2f));
                float d = (q - p).magnitude;
                if (d < 40f || d > 130f || TrafficManager.IsVisible(q) || !Aeroporto.Dentro(q)) continue;
                if (Physics.CheckCapsule(q + Vector3.up * 0.5f, q + Vector3.up * 1.5f, 0.35f, ~0, QueryTriggerInteraction.Ignore)) continue;
                Vector3 verso = p - q; verso.y = 0f;
                Arma(q + Vector3.up * 0.05f, Quaternion.LookRotation(verso)).ai.StartChasing(io);
                return true;
            }
            return false;
        }

        /// <summary>Il giocatore è allo scoperto? Persone e mezzi in mezzo non contano.</summary>
        static bool Vede(Vector3 occhio, Ped io)
        {
            Vector3 d = io.transform.position + Vector3.up * 1.2f - occhio;
            float L = d.magnitude;
            int n = Physics.RaycastNonAlloc(occhio, d / L, s_vista, L, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var c = s_vista[i].collider;
                if (c.transform.root != io.transform.root && c.attachedRigidbody == null && c.GetComponentInParent<Ped>() == null) return false;
            }
            return true;
        }

        void Calma()
        {
            Allarme = false;
            m_dentroDa = -1f;
            Sirena();
            foreach (var g in m_guardie)
                if (g.ai != null && g.ai.mode == PedAI.Mode.Hostile) g.ai.StartIdling();
        }

        void Congeda(Vector3 p, float oltre)
        {
            for (int i = m_guardie.Count - 1; i >= 0; i--)
            {
                var g = m_guardie[i];
                if (g.ai != null && (g.ai.transform.position - p).sqrMagnitude < oltre * oltre) continue;
                if (g.ai != null) Destroy(g.ai.gameObject);
                m_guardie.RemoveAt(i);
            }
        }

        /// <summary>La sirena d'allarme suona dalla torre di controllo e si sente in tutta la base.</summary>
        void Sirena()
        {
            if (m_sirena == null)
            {
                if (!Allarme) return;
                var torre = Aeroporto.Dati.modelli.Find(x => x.n == "aer_torre");
                if (torre == null) return;
                var go = new GameObject("Sirena d'allarme");
                go.transform.SetParent(transform, false);
                go.transform.position = Aeroporto.InGioco(torre.x, torre.y, 20f);
                m_sirena = go.AddComponent<AudioSource>();
                m_sirena.clip = SalentoAudio.GetClip("allarme");
                m_sirena.loop = true;
                m_sirena.spatialBlend = 0.8f;
                m_sirena.rolloffMode = AudioRolloffMode.Linear;
                m_sirena.minDistance = 120f;
                m_sirena.maxDistance = 1500f;
                m_sirena.playOnAwake = false;
            }
            float vol = Allarme ? SalentoAudio.SirenVolume * 0.8f : 0f;
            m_sirena.volume = Mathf.MoveTowards(m_sirena.volume, vol, 0.15f);
            if (Allarme && !m_sirena.isPlaying) m_sirena.Play();
            else if (!Allarme && m_sirena.volume <= 0.001f && m_sirena.isPlaying) m_sirena.Stop();
        }
    }

    /// <summary>Marker dei militari della base: colpirne uno fa salire subito le stelle.</summary>
    public class MilitareTag : MonoBehaviour { }
}
