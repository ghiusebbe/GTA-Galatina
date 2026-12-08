using System;
using System.Collections.Generic;
using Salento.Missions;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    [Serializable]
    class ChatterData
    {
        public List<string> chiacchiere = new List<string>();
        public List<string> sera = new List<string>();
        public List<string> scirocco = new List<string>();
        public List<string> pioggia = new List<string>();
        public List<string> panico = new List<string>();
        public List<string> autoVicina = new List<string>();
        public List<string> ricercato = new List<string>();
        public List<string> autoLusso = new List<string>();
    }

    /// <summary>
    /// Vita di strada reattiva e fumetti in dialetto salentino sopra i pedoni (da Resources/Salento/frasi_salento.json):
    /// - Reagisce agli spari (panico di pedoni e auto del traffico entro raggio);
    /// - Reagisce a orario, meteo (Scirocco / Temporale), stelle Carabinieri, auto di lusso o auto che sfiorano;
    /// - Mostra al massimo 2 fumetti leggeri contemporaneamente (zero affollamento, zero allocazioni in Update).
    /// </summary>
    public class SalentoChatter : MonoBehaviour
    {
        public static SalentoChatter Instance { get; private set; }

        class Bubble
        {
            public Transform target;
            public string text;
            public float until;
            public bool urgent;
        }

        const int MaxBubbles = 2;
        readonly Bubble[] m_bubbles = new Bubble[MaxBubbles];
        ChatterData m_data;
        bool m_initialized;
        float m_nextAmbientAt;
        GUIStyle m_style, m_urgentStyle;

        void Awake() => EnsureInitialized();

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public void EnsureInitialized()
        {
            if (m_initialized) return;
            if (Instance != null && Instance != this) { SalentoWorld.SafeDestroy(this); return; }
            m_initialized = true;
            Instance = this;
            for (int i = 0; i < MaxBubbles; i++) m_bubbles[i] = new Bubble();

            var ta = Resources.Load<TextAsset>("Salento/frasi_salento");
            if (ta != null)
            {
                try { m_data = JsonUtility.FromJson<ChatterData>(ta.text); }
                catch (Exception e) { Debug.LogWarning("[Salento] Errore lettura frasi_salento.json: " + e.Message); }
            }
            if (m_data == null) m_data = new ChatterData();
        }

        public int PhraseCount =>
            (m_data?.chiacchiere?.Count ?? 0) + (m_data?.panico?.Count ?? 0) + (m_data?.autoVicina?.Count ?? 0);

        /// <summary>Propaga il panico di uno sparo ai pedoni (SalentoWalker) e al traffico (VehicleAI) vicini.</summary>
        public static void NotifyGunshot(Vector3 pos, Ped shooter)
        {
            // Pedoni entro 28 m scappano
            Transform panickedSpeaker = null;
            float bestD = 20f;
            for (int i = 0; i < Ped.All.Count; i++)
            {
                var p = Ped.All[i];
                if (p == null || p == shooter || p.IsDead || p.IsInVehicle) continue;
                float d = Vector3.Distance(p.transform.position, pos);
                if (d > 28f) continue;
                var walker = p.GetComponent<SalentoWalker>();
                if (walker != null)
                {
                    walker.PanicFrom(pos, 12f);
                    if (d < bestD) { bestD = d; panickedSpeaker = p.transform; }
                }
            }

            // Auto del traffico entro 25 m entrano in fuga (PanicFlee)
            for (int i = 0; i < Car.All.Count; i++)
            {
                var c = Car.All[i];
                if (c == null || c.IsWrecked) continue;
                if (Vector3.Distance(c.transform.position, pos) > 25f) continue;
                var ai = c.GetComponent<VehicleAI>();
                if (ai != null && ai.CurrentMode == VehicleAI.Mode.Traffic)
                    ai.TriggerPanic(14f);
            }

            if (panickedSpeaker != null && Instance != null)
                Instance.Say(panickedSpeaker, Instance.Pick(Instance.m_data.panico), 3.4f, true);
        }

        public static void SayNearMiss(Transform pedTransform)
        {
            if (Instance == null || pedTransform == null) return;
            Instance.Say(pedTransform, Instance.Pick(Instance.m_data.autoVicina), 2.8f, true);
        }

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen || Time.time < m_nextAmbientAt) return;
            m_nextAmbientAt = Time.time + UnityEngine.Random.Range(5.5f, 10.5f);

            var player = Ped.Instance;
            if (player == null || player.IsDead) return;
            // Non disturbare durante dialoghi di missione
            var mm = MissionManager.Instance;
            if (mm != null && mm.ActiveMission != null && string.IsNullOrEmpty(mm.CurrentObjective)) return;

            // Trova un pedone civile vicino e visibile
            Ped chosen = null;
            float bestD = 15f;
            Vector3 pPos = player.transform.position;
            for (int i = 0; i < Ped.All.Count; i++)
            {
                var p = Ped.All[i];
                if (p == null || p == player || p.IsDead || p.IsInVehicle) continue;
                if (p.GetComponent<SalentoWalker>() == null) continue;
                float d = Vector3.Distance(p.transform.position, pPos);
                if (d < 2.2f || d > bestD) continue;
                bestD = d;
                chosen = p;
            }
            if (chosen == null) return;

            string line = PickContextualLine(player);
            if (!string.IsNullOrEmpty(line))
                Say(chosen.transform, line, 4.2f, false);
        }

        string PickContextualLine(Ped player)
        {
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0)
                return Pick(m_data.ricercato);

            if (player.CurrentVehicle != null)
            {
                var entry = VehicleCatalog.GetEntry(player.CurrentVehicle.Model);
                if (entry != null && (entry.classe == "supercar" || entry.classe == "sportiva" || entry.classe == "limousine"))
                    if (UnityEngine.Random.value < 0.65f)
                        return Pick(m_data.autoLusso);
            }

            var atmo = SalentoAtmosphere.Instance;
            if (atmo != null)
            {
                if (atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo)
                    return Pick(m_data.pioggia);
                if (atmo.CurrentWeather == SalentoAtmosphere.Weather.Scirocco && UnityEngine.Random.value < 0.55f)
                    return Pick(m_data.scirocco);
                if ((atmo.CurrentHour >= 19 || atmo.CurrentHour < 6) && UnityEngine.Random.value < 0.5f)
                    return Pick(m_data.sera);
            }
            return Pick(m_data.chiacchiere);
        }

        string Pick(List<string> pool) => pool != null && pool.Count > 0 ? pool[UnityEngine.Random.Range(0, pool.Count)] : null;

        void Say(Transform speaker, string text, float duration, bool urgent)
        {
            if (speaker == null || string.IsNullOrEmpty(text)) return;
            int slot = -1;
            for (int i = 0; i < MaxBubbles; i++)
            {
                if (m_bubbles[i].target == speaker) { slot = i; break; }
                if (slot < 0 && (m_bubbles[i].target == null || Time.time >= m_bubbles[i].until)) slot = i;
            }
            if (slot < 0) slot = urgent ? 0 : -1;
            if (slot < 0) return;

            m_bubbles[slot].target = speaker;
            m_bubbles[slot].text = text;
            m_bubbles[slot].until = Time.time + duration;
            m_bubbles[slot].urgent = urgent;
        }

        void OnGUI()
        {
            if (PlayerController.UiOpen) return;
            var cam = Camera.main;
            if (cam == null) return;

            if (m_style == null)
            {
                m_style = new GUIStyle(GUI.skin.label)
                {
                    fontSize = 14,
                    fontStyle = FontStyle.Italic,
                    alignment = TextAnchor.MiddleCenter,
                    wordWrap = true
                };
                m_urgentStyle = new GUIStyle(m_style) { fontStyle = FontStyle.Bold };
            }

            float now = Time.time;
            for (int i = 0; i < MaxBubbles; i++)
            {
                var b = m_bubbles[i];
                if (b.target == null || now >= b.until) continue;
                Vector3 sp = cam.WorldToScreenPoint(b.target.position + Vector3.up * 2.08f);
                if (sp.z <= 0.5f || sp.z > 28f) continue;

                float x = sp.x - 135f;
                float y = Screen.height - sp.y - 24f;
                var r = new Rect(x, y, 270f, 38f);
                var st = b.urgent ? m_urgentStyle : m_style;

                st.normal.textColor = new Color(0f, 0f, 0f, 0.85f);
                GUI.Label(new Rect(r.x + 1, r.y + 1, r.width, r.height), b.text, st);
                st.normal.textColor = b.urgent ? new Color(1f, 0.86f, 0.45f) : new Color(0.96f, 0.95f, 0.90f);
                GUI.Label(r, b.text, st);
            }
        }
    }
}
