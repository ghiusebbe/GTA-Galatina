using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I lampioni delle vie si accendono al tramonto: il vetro si illumina e i più vicini alla telecamera fanno luce vera
    /// (un cono verso il basso, giallo caldo come le lampade al sodio, con le ombre sui due più vicini).
    /// Le luci sono poche e girano tra i lampioni man mano che ti muovi: costano come 10 luci, non come mille.
    /// </summary>
    public class Lampioni : MonoBehaviour
    {
        const int Luci = 12;
        const float Altezza = 2.7f;       // le lanterne del lampione CC0 stanno a 2.6-3.3 m
        const float Portata = 60f;        // oltre, la luce si spegne piano piano (niente lampioni che "scattano")

        static readonly Dictionary<string, List<Vector3>> s_lampioni = new Dictionary<string, List<Vector3>>();

        public static void Add(string paese, Vector3 piede)
        {
            if (!s_lampioni.TryGetValue(paese, out var l)) s_lampioni[paese] = l = new List<Vector3>();
            l.Add(piede + Vector3.up * Altezza);
        }

        /// <summary>Lanterna già all'altezza giusta (quelle a muro dei vicoli).</summary>
        public static void AddTesta(string paese, Vector3 testa)
        {
            if (!s_lampioni.TryGetValue(paese, out var l)) s_lampioni[paese] = l = new List<Vector3>();
            l.Add(testa);
        }

        public static void Clear(string paese) => s_lampioni.Remove(paese);

        readonly Light[] m_luci = new Light[Luci];
        readonly List<(float d, Vector3 p)> m_vicini = new List<(float, Vector3)>();
        float m_prossimo;
        float m_accesi = -1f;

        /// <summary>0 di giorno, 1 di notte: come i crepuscolari veri, seguono il sole (stessa altezza di SalentoAtmosphere)
        /// e si accendono quando scende sotto i 16°, del tutto a 4°.</summary>
        static float Buio(float h)
        {
            float elevazione = Mathf.Sin((h / 24f - 0.25f) * Mathf.PI * 2f) * 65f + 16f;
            return Mathf.InverseLerp(16f, 4f, elevazione);
        }

        void Start()
        {
            for (int i = 0; i < Luci; i++)
            {
                var l = new GameObject("Lampione " + i).AddComponent<Light>();
                l.transform.SetParent(transform, false);
                l.type = LightType.Spot;
                l.spotAngle = 135f;
                l.innerSpotAngle = 70f;
                l.range = 24f;
                l.color = new Color(1f, 0.76f, 0.46f);
                l.renderMode = LightRenderMode.ForcePixel;
                l.shadows = i < 2 ? LightShadows.Soft : LightShadows.None;
                l.shadowStrength = 0.8f;
                l.enabled = false;
                m_luci[i] = l;
            }
        }

        void Update()
        {
            var atmo = SalentoAtmosphere.Instance;
            var cam = Camera.main;
            float buio = atmo != null ? Buio(atmo.Hours) : 0f;
            Vetro(buio);
            if (buio <= 0f || cam == null)
            {
                foreach (var l in m_luci) if (l != null) l.enabled = false;
                return;
            }
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.25f;
                // ponytail: scorre tutti i lampioni dei paesi caricati ogni 0.25 s (qualche migliaio), griglia se diventano decine di migliaia
                Vector3 c = cam.transform.position;
                m_vicini.Clear();
                foreach (var lista in s_lampioni.Values)
                    foreach (var p in lista)
                    {
                        float d = (p - c).sqrMagnitude;
                        if (d < Portata * Portata) m_vicini.Add((d, p));
                    }
                m_vicini.Sort((a, b) => a.d.CompareTo(b.d));
                for (int i = 0; i < Luci; i++)
                {
                    var l = m_luci[i];
                    if (i >= m_vicini.Count) { l.enabled = false; continue; }
                    l.transform.SetPositionAndRotation(m_vicini[i].p, Quaternion.LookRotation(Vector3.down, Vector3.forward));
                    l.enabled = true;
                }
            }
            for (int i = 0; i < Luci; i++)
            {
                var l = m_luci[i];
                if (!l.enabled) continue;
                float d = Vector3.Distance(l.transform.position, cam.transform.position);
                l.intensity = 2.8f * buio * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Portata * 0.7f, Portata, d)));
            }
        }

        /// <summary>Il vetro delle lanterne si accende (emissione), così anche i lampioni lontani si vedono accesi.</summary>
        void Vetro(float buio)
        {
            if (Mathf.Abs(buio - m_accesi) < 0.02f) return;
            m_accesi = buio;
            var mats = SalentoWorld.Instance != null ? SalentoWorld.Instance.Materials : null;
            if (mats == null) return;
            var m = mats.Lanterna;
            if (buio > 0f) m.EnableKeyword("_EMISSION"); else m.DisableKeyword("_EMISSION");
            m.SetColor("_EmissionColor", new Color(1f, 0.78f, 0.45f) * (2.2f * buio));
        }
    }
}
