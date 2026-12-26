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
        public List<string> urtato = new List<string>();
        public List<string> ricercato = new List<string>();
        public List<string> autoLusso = new List<string>();
        public List<string> spiaggia = new List<string>();
    }

    /// <summary>
    /// Vita di strada reattiva e fumetti in dialetto salentino sopra i pedoni (da Resources/Salento/frasi_salento.json):
    /// - Reagisce agli spari con cooldown (niente spam a 11 Hz con la mitraglietta);
    /// - Sceglie pedoni visibili in camera e non occlusi da muri;
    /// - Nasconde immediatamente i fumetti sui pedoni morti o durante i dialoghi di missione.
    /// </summary>
    public class SalentoChatter : MonoBehaviour
    {
        public static SalentoChatter Instance { get; private set; }

        class Bubble
        {
            public Transform target;
            public Ped ped;
            public string text;
            public float until;
            public bool urgent;
        }

        const int MaxBubbles = 2;
        readonly Bubble[] m_bubbles = new Bubble[MaxBubbles];
        ChatterData m_data;
        bool m_initialized;
        float m_nextAmbientAt;
        static float s_lastGunshotNotifyAt = -10f;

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
            (m_data?.chiacchiere?.Count ?? 0) + (m_data?.sera?.Count ?? 0)
            + (m_data?.scirocco?.Count ?? 0) + (m_data?.pioggia?.Count ?? 0)
            + (m_data?.panico?.Count ?? 0) + (m_data?.autoVicina?.Count ?? 0) + (m_data?.urtato?.Count ?? 0)
            + (m_data?.ricercato?.Count ?? 0) + (m_data?.autoLusso?.Count ?? 0) + (m_data?.spiaggia?.Count ?? 0);

        /// <summary>Propaga il panico di uno sparo ai pedoni (SalentoWalker) e al traffico (VehicleAI) vicini (con cooldown anti-spam).</summary>
        public static void NotifyGunshot(Vector3 pos, Ped shooter)
        {
            if (Time.time - s_lastGunshotNotifyAt < 0.55f) return;
            s_lastGunshotNotifyAt = Time.time;
            Bagnanti.Spari(pos);

            Ped panickedSpeaker = null;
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
                    if (d < 16f && UnityEngine.Random.value < 0.35f) walker.Riparati(pos);
                    else walker.PanicFrom(pos, 12f);
                    if (d < bestD) { bestD = d; panickedSpeaker = p; }
                }
            }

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
                Instance.Say(panickedSpeaker.transform, panickedSpeaker, Instance.Pick(Instance.m_data.panico), 3.4f, true);
        }

        public static void SayNearMiss(Transform pedTransform)
        {
            if (Instance == null || pedTransform == null) return;
            var ped = pedTransform.GetComponent<Ped>();
            if (ped != null && ped.IsDead) return;
            Instance.Say(pedTransform, ped, Instance.Pick(Instance.m_data.autoVicina), 2.8f, true);
        }

        /// <summary>Un'auto ha preso un passante che è rimasto in piedi: protesta (categoria "urtato" di frasi_salento.json).</summary>
        public static void SayHitByCar(Ped ped)
        {
            if (Instance == null || ped == null || ped.IsDead || ped.IsInVehicle || ped == Ped.Instance) return;
            if (ped.GetComponent<SalentoWalker>() == null) return;   // solo i passanti, non i personaggi delle missioni
            Instance.Say(ped.transform, ped, Instance.Pick(Instance.m_data.urtato), 3.2f, true);
        }

        /// <summary>Una frase scelta da chi la fa dire (chi chiama il taxi).</summary>
        public static void Dice(Ped ped, string frase)
        {
            if (Instance != null && ped != null && !ped.IsDead) Instance.Say(ped.transform, ped, frase, 3f, true);
        }

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            if (PlayerController.UiOpen || MissionHUD.IsShowingDialogue || Time.time < m_nextAmbientAt) return;
            m_nextAmbientAt = Time.time + UnityEngine.Random.Range(5.5f, 10.5f);

            var player = Ped.Instance;
            var cam = Camera.main;
            if (player == null || player.IsDead || cam == null) return;

            // Trova un pedone civile vicino, VISIBILE in camera e non nascosto dietro un muro
            Ped chosen = null;
            float bestD = 16f;
            Vector3 pPos = player.transform.position;
            Vector3 camPos = cam.transform.position;
            for (int i = 0; i < Ped.All.Count; i++)
            {
                var p = Ped.All[i];
                if (p == null || p == player || p.IsDead || p.IsInVehicle) continue;
                if (p.GetComponent<SalentoWalker>() == null) continue;
                float d = Vector3.Distance(p.transform.position, pPos);
                if (d < 2.2f || d > bestD) continue;
                Vector3 head = p.transform.position + Vector3.up * 1.7f;
                Vector3 vp = cam.WorldToViewportPoint(head);
                if (vp.z <= 1f || vp.x < 0.08f || vp.x > 0.92f || vp.y < 0.1f || vp.y > 0.9f) continue;
                Vector3 toHead = head - camPos;
                if (Physics.Raycast(camPos, toHead.normalized, out var hit, toHead.magnitude - 0.5f, ~0, QueryTriggerInteraction.Ignore)
                    && hit.collider.transform.root != p.transform.root && hit.collider.transform.root != player.transform.root)
                    continue;
                bestD = d;
                chosen = p;
            }
            if (chosen == null) return;
            chosen = chosen.GetComponent<SalentoWalker>().Chiacchiera?.ChiParla(4.2f) ?? chosen;   // in un gruppetto la frase è di chi sta parlando

            string line = PickContextualLine(player, chosen.GetComponent<Bagnante>() != null);
            if (!string.IsNullOrEmpty(line))
                Say(chosen.transform, chosen, line, 4.2f, false);
        }

        string PickContextualLine(Ped player, bool alMare)
        {
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0)
                return Pick(m_data.ricercato);
            if (alMare && m_data.spiaggia.Count > 0 && UnityEngine.Random.value < 0.8f)
                return Pick(m_data.spiaggia);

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

        void Say(Transform speaker, Ped ped, string text, float duration, bool urgent)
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
            m_bubbles[slot].ped = ped;
            m_bubbles[slot].text = text;
            m_bubbles[slot].until = Time.time + duration;
            m_bubbles[slot].urgent = urgent;
        }

        void OnGUI()
        {
            if (PlayerController.UiOpen || PlayerController.CutsceneActive || MissionHUD.IsShowingDialogue || (Ped.Instance != null && Ped.Instance.IsInPlane)) return;
            var cam = Camera.main;
            if (cam == null || !Hud.Adesso) return;

            float now = Time.time, u = Hud.U, largo = 400f * u;
            Rect prima = default;
            for (int i = 0; i < MaxBubbles; i++)
            {
                var b = m_bubbles[i];
                if (b.target == null || now >= b.until) continue;
                if (b.ped != null && b.ped.IsDead) { b.until = 0f; continue; }
                Vector3 sp = cam.WorldToScreenPoint(b.target.position + Vector3.up * ((b.ped != null ? b.ped.Petto : 1.05f) + 1.03f));
                if (sp.z <= 0.5f || sp.z > 28f) continue;

                // le frasi stanno sopra le persone: se lì c'è la HUD o un'altra frase, non si scrivono
                var mano = b.urgent ? Hud.Mano.Forte : Hud.Mano.Corsivo;
                float larga = Mathf.Min(largo, Hud.LargaRiga(b.text, 22f * u, mano) + 6f * u), alto = Hud.AltoParagrafo(b.text, largo, 22f * u, mano);
                var r = new Rect(sp.x - larga * 0.5f, Screen.height - sp.y + 12f * u - alto, larga, alto);
                if (r.Overlaps(prima) || !Hud.Libero(r)) continue;
                // si segna, se no un avviso che arriva in questo fotogramma ci finisce sopra
                Hud.Occupa(Hud.Posto.Frasi, prima.width > 0f ? Rect.MinMaxRect(Mathf.Min(prima.x, r.x), Mathf.Min(prima.y, r.y), Mathf.Max(prima.xMax, r.xMax), Mathf.Max(prima.yMax, r.yMax)) : r);
                prima = r;
                Hud.Paragrafo(b.text, sp.x, r.yMax, largo, 22f * u, b.urgent ? Hud.Tufo : Hud.Panna, false, mano);
            }
        }
    }
}
