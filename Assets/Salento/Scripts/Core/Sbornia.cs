using Salento.Missions;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Quanto ha bevuto chi gioca, e quello che gli fa: il mondo si sdoppia (PsxPost.shader) e dondola (FollowCamera, TavoloPatrunu), si cammina
    /// e si guida storto (PlayerController), correndo si può cadere, i suoni arrivano ovattati. Passa da sola in pochi minuti, prima con un caffè.
    /// Lo alzano il vino del patrunu (Missions/TavoloPatrunu.cs) e la birra del bar. Chi ha spento la scossa nelle opzioni vede il mondo fermo.
    /// </summary>
    public class Sbornia : MonoBehaviour
    {
        const float Passa = 240f;                  // secondi per smaltire tutto
        const float Soglia = 0.2f;                 // sotto non si sente: un bicchiere non fa niente

        /// <summary>Da 0 (sobrio) a 1 (crolla).</summary>
        public static float Livello { get; set; }

        /// <summary>Quanto si sente adesso, da 0 a 1: sale e scende piano dietro al livello.</summary>
        public static float Forza { get; private set; }

        /// <summary>Quanto si vede: come Forza, ma segue l'opzione della scossa.</summary>
        public static float Vista => Forza * Opzioni.Scossa;

        AudioLowPassFilter m_ovatta;
        float m_inciampaTra;

        void Awake() => Livello = Forza = 0f;

        void Update()
        {
            float dt = Time.deltaTime;
            bool missione = MissionManager.Instance != null && MissionManager.Instance.ActiveMission != null;
            // al tavolo il livello lo tiene il gioco; con una missione da fare passa in fretta
            if (!PlayerController.Seduto) Livello = Mathf.Max(0f, Livello - dt / (missione ? 12f : Passa));
            float meta = Mathf.Clamp01((Livello - Soglia) / (1f - Soglia));
            Forza = Mathf.MoveTowards(Forza, meta * meta * (3f - 2f * meta) * 0.4f + meta * 0.6f, dt * 0.35f);
            Ovatta();
            if (!missione && Forza > 0.55f) Inciampa();
        }

        /// <summary>Correndo da ubriachi, ogni tanto si finisce per terra.</summary>
        void Inciampa()
        {
            var ped = Ped.Instance;
            if (ped == null || ped.IsDead || ped.IsInCraft || ped.IsSwimming || PlayerController.UiOpen || PlayerController.CutsceneActive) return;
            if (!ped.IsRunOn || ped.Movement.sqrMagnitude < 0.2f) { m_inciampaTra = Mathf.Max(m_inciampaTra, 1.5f); return; }
            m_inciampaTra -= Time.deltaTime;
            if (m_inciampaTra > 0f) return;
            m_inciampaTra = Random.Range(5f, 12f);
            ped.Abbatti();
        }

        void Ovatta()
        {
            if (Forza <= 0.01f) { if (m_ovatta != null) m_ovatta.enabled = false; return; }
            if (m_ovatta == null)
            {
                var cam = Camera.main;
                if (cam == null || cam.GetComponent<AudioListener>() == null) return;
                m_ovatta = cam.gameObject.AddComponent<AudioLowPassFilter>();
            }
            m_ovatta.enabled = true;
            m_ovatta.cutoffFrequency = Mathf.Lerp(16000f, 1500f, Mathf.Sqrt(Forza));
        }

        /// <summary>Di quanto si gira la visuale: il mondo dondola piano, mai a scatti.</summary>
        public static Quaternion Dondola
        {
            get
            {
                float f = Vista, t = Time.time;
                return f <= 0f ? Quaternion.identity
                    : Quaternion.Euler(Mathf.Sin(t * 0.83f + 0.6f) * 1.6f * f, Mathf.Sin(t * 0.61f) * 2.4f * f, (Mathf.Sin(t * 0.71f) * 4.5f + Mathf.Sin(t * 1.27f + 2f) * 1.5f) * f);
            }
        }

        /// <summary>Chi ha bevuto non va dove vuole: i passi piegano ora da una parte ora dall'altra.</summary>
        public static Vector2 Passi(Vector2 passo)
        {
            if (Forza <= 0f || passo.sqrMagnitude < 0.001f) return passo;
            float t = Time.time, a = (Mathf.Sin(t * 1.1f) * 24f + Mathf.Sin(t * 2.3f + 1f) * 12f) * Forza * Mathf.Deg2Rad;
            float s = Mathf.Sin(a), c = Mathf.Cos(a);
            return new Vector2(passo.x * c - passo.y * s, passo.x * s + passo.y * c);
        }

        /// <summary>Lo sterzo tira da una parte e dall'altra, e risponde un po' di meno.</summary>
        public static float Sterzo(float sterzo) => Forza <= 0f ? sterzo
            : Mathf.Clamp(sterzo * (1f - 0.25f * Forza) + (Mathf.Sin(Time.time * 0.9f) * 0.22f + Mathf.Sin(Time.time * 2.1f + 0.7f) * 0.12f) * Forza, -1f, 1f);
    }
}
