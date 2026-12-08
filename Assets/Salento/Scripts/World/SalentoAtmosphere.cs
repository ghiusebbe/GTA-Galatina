using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Ciclo Giorno/Notte e Meteo Salentino:
    /// - Scorre il tempo (default 0.75 min/s ≈ 32 min reali per un giorno completo) e rispetta sempre
    ///   eventuali forzature di orario delle missioni tramite SalentoGame.SetHour(h, m).
    /// - 4 condizioni meteo salentine con transizioni lente e naturali: Sereno, Scirocco (foschia calda),
    ///   Nuvoloso e TemporaleEstivo (pioggia leggera attorno alla camera + lampi lontani).
    /// </summary>
    public class SalentoAtmosphere : MonoBehaviour
    {
        public static SalentoAtmosphere Instance { get; private set; }

        public enum Weather { Sereno, Scirocco, Nuvoloso, TemporaleEstivo }

        [Tooltip("Minuti di gioco per secondo reale (0.75 = 24h in ~32 min).")]
        public float minutesPerRealSecond = 0.75f;
        public bool pauseCycle;

        public float Hours { get; private set; } = 10f; // 0..24
        public int CurrentHour => Mathf.FloorToInt(Hours) % 24;
        public int CurrentMinute => Mathf.FloorToInt((Hours - Mathf.Floor(Hours)) * 60f) % 60;
        public Weather CurrentWeather => m_targetWeather;
        public string TimeFormatted => $"{CurrentHour:00}:{CurrentMinute:00}";

        Weather m_fromWeather = Weather.Sereno;
        Weather m_targetWeather = Weather.Sereno;
        float m_weatherBlend = 1f;
        float m_nextWeatherChange = 360f; // primi 6 minuti sempre sereno salentino
        float m_lightningFlash;
        float m_nextLightning;

        /// <summary>Interni dei monumenti (box locale), registrati da LandmarkBuilder. Con le ombre spente il sole
        /// passerebbe dal tetto e brucerebbe i pavimenti: quando la camera è dentro, sole e ambiente si abbassano.</summary>
        public static readonly System.Collections.Generic.List<(Transform t, Bounds b)> Interni =
            new System.Collections.Generic.List<(Transform t, Bounds b)>();
        float m_interno;

        Transform m_rainRoot;
        readonly Transform[] m_drops = new Transform[48];
        readonly Vector3[] m_dropOffsets = new Vector3[48];
        readonly float[] m_dropSpeeds = new float[48];

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(this); return; }
            Instance = this;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        public static void SyncFromSetHour(int hour, int minute)
        {
            if (Instance == null) return;
            Instance.Hours = Mathf.Repeat(hour + minute / 60f, 24f);
            Instance.ApplyLighting();
        }

        public static void SetWeather(Weather w, bool instant = false)
        {
            if (Instance == null) return;
            Instance.m_fromWeather = Instance.m_targetWeather;
            Instance.m_targetWeather = w;
            Instance.m_weatherBlend = instant ? 1f : 0f;
            Instance.m_nextWeatherChange = Time.time + Random.Range(320f, 600f);
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;

            if (!pauseCycle && !PlayerController.UiOpen)
                Hours = Mathf.Repeat(Hours + (minutesPerRealSecond / 60f) * Time.deltaTime, 24f);

            // Cambio meteo naturale (raro e graduale: in Salento prevale il sereno/scirocco!)
            if (Time.time >= m_nextWeatherChange)
            {
                m_nextWeatherChange = Time.time + Random.Range(340f, 620f);
                float r = Random.value;
                Weather next = r < 0.52f ? Weather.Sereno
                             : r < 0.76f ? Weather.Scirocco
                             : r < 0.90f ? Weather.Nuvoloso
                             : Weather.TemporaleEstivo;
                if (next != m_targetWeather)
                {
                    m_fromWeather = m_targetWeather;
                    m_targetWeather = next;
                    m_weatherBlend = 0f;
                }
            }

            if (m_weatherBlend < 1f)
                m_weatherBlend = Mathf.MoveTowards(m_weatherBlend, 1f, Time.deltaTime / 25f);

            UpdateLightning();
            ApplyLighting();
            UpdateRain();
        }

        void UpdateLightning()
        {
            float stormAmt = WeatherWeight(Weather.TemporaleEstivo);
            if (stormAmt > 0.4f)
            {
                if (Time.time >= m_nextLightning)
                {
                    m_nextLightning = Time.time + Random.Range(8f, 20f);
                    m_lightningFlash = 1f;
                }
            }
            if (m_lightningFlash > 0f)
                m_lightningFlash = Mathf.MoveTowards(m_lightningFlash, 0f, Time.deltaTime * 4.5f);
        }

        float WeatherWeight(Weather w)
        {
            float a = m_fromWeather == w ? (1f - m_weatherBlend) : 0f;
            float b = m_targetWeather == w ? m_weatherBlend : 0f;
            return a + b;
        }

        void ApplyLighting()
        {
            var sun = RenderSettings.sun;
            if (sun == null) return;

            float t = Hours / 24f;
            float elevation = Mathf.Sin((t - 0.25f) * Mathf.PI * 2f) * 65f + 16f;
            sun.transform.rotation = Quaternion.Euler(Mathf.Max(elevation, -10f), t * 360f - 90f, 0f);

            float day = Mathf.Clamp01((elevation + 3f) / 20f);
            float dusk = Mathf.Clamp01(1f - Mathf.Abs(elevation - 4f) / 14f);

            float scirocco = WeatherWeight(Weather.Scirocco);
            float cloudy = WeatherWeight(Weather.Nuvoloso);
            float storm = WeatherWeight(Weather.TemporaleEstivo);

            float sunMult = 1f - cloudy * 0.35f - storm * 0.65f - scirocco * 0.12f;
            bool dentro = false;
            var cam = Camera.main;
            if (cam != null)
                foreach (var (tr, b) in Interni)
                    if (tr != null && b.Contains(tr.InverseTransformPoint(cam.transform.position))) { dentro = true; break; }
            m_interno = Mathf.MoveTowards(m_interno, dentro ? 1f : 0f, Time.deltaTime * 2f);

            sun.intensity = (Mathf.Lerp(0.06f, 1.15f, day) * sunMult + m_lightningFlash * 1.4f) * Mathf.Lerp(1f, 0.12f, m_interno);

            Color sunCol = Color.Lerp(new Color(1f, 0.58f, 0.36f), new Color(1f, 0.96f, 0.88f), Mathf.Clamp01(elevation / 30f));
            sunCol = Color.Lerp(sunCol, new Color(1f, 0.86f, 0.62f), scirocco * 0.6f);
            sunCol = Color.Lerp(sunCol, new Color(0.75f, 0.80f, 0.90f), storm * 0.7f);
            sun.color = sunCol;

            Color amb = Color.Lerp(new Color(0.08f, 0.10f, 0.18f), new Color(0.55f, 0.52f, 0.50f), day);
            amb = Color.Lerp(amb, new Color(0.42f, 0.44f, 0.48f), cloudy * 0.45f);
            amb = Color.Lerp(amb, new Color(0.22f, 0.25f, 0.32f), storm * 0.65f);
            amb += Color.white * (m_lightningFlash * 0.35f);
            RenderSettings.ambientLight = amb * Mathf.Lerp(1f, 0.7f, m_interno);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;

            Color haze = Color.Lerp(new Color(0.05f, 0.06f, 0.11f), new Color(0.78f, 0.82f, 0.86f), day);
            haze = Color.Lerp(haze, new Color(0.92f, 0.55f, 0.32f), dusk * 0.72f);
            haze = Color.Lerp(haze, new Color(0.86f, 0.75f, 0.56f), scirocco * 0.65f * day);
            haze = Color.Lerp(haze, new Color(0.64f, 0.67f, 0.71f), cloudy * 0.60f * day);
            haze = Color.Lerp(haze, new Color(0.28f, 0.32f, 0.38f), storm * 0.80f);
            haze += Color.white * (m_lightningFlash * 0.22f);

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = haze;

            float fogDensity = 1f - scirocco * 0.30f - cloudy * 0.18f - storm * 0.45f;
            RenderSettings.fogStartDistance = Mathf.Lerp(40f, 140f, day) * fogDensity;
            RenderSettings.fogEndDistance = Mathf.Lerp(360f, 900f, day) * fogDensity;

            cam = Camera.main;
            if (cam != null)
            {
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = haze;
                cam.farClipPlane = RenderSettings.fogEndDistance + 60f;
            }
        }

        void UpdateRain()
        {
            float stormAmt = WeatherWeight(Weather.TemporaleEstivo);
            if (stormAmt < 0.15f)
            {
                if (m_rainRoot != null && m_rainRoot.gameObject.activeSelf)
                    m_rainRoot.gameObject.SetActive(false);
                return;
            }

            if (m_rainRoot == null) CreateRainSystem();
            if (!m_rainRoot.gameObject.activeSelf) m_rainRoot.gameObject.SetActive(true);

            var cam = Camera.main;
            Vector3 center = cam != null ? cam.transform.position + cam.transform.forward * 9f : Vector3.zero;
            float dt = Time.deltaTime;
            int activeCount = Mathf.RoundToInt(Mathf.Lerp(10, m_drops.Length, stormAmt));

            for (int i = 0; i < m_drops.Length; i++)
            {
                var d = m_drops[i];
                if (d == null) continue;
                bool on = i < activeCount;
                if (d.gameObject.activeSelf != on) d.gameObject.SetActive(on);
                if (!on) continue;

                m_dropOffsets[i].y -= m_dropSpeeds[i] * dt;
                if (m_dropOffsets[i].y < -4f)
                {
                    m_dropOffsets[i] = new Vector3(
                        Random.Range(-14f, 14f),
                        Random.Range(8f, 15f),
                        Random.Range(-14f, 14f));
                }
                d.position = center + m_dropOffsets[i];
            }
        }

        void CreateRainSystem()
        {
            var root = new GameObject("PioggiaSalentina");
            root.transform.SetParent(transform, false);
            m_rainRoot = root.transform;

            var mat = Looks.Material("goccia_pioggia", new Color(0.76f, 0.84f, 0.94f));
            for (int i = 0; i < m_drops.Length; i++)
            {
                var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
                SalentoWorld.SafeDestroy(go.GetComponent<Collider>());
                go.name = "Goccia" + i;
                go.transform.SetParent(m_rainRoot, false);
                go.transform.localScale = new Vector3(0.025f, 0.65f, 0.025f);
                go.GetComponent<MeshRenderer>().sharedMaterial = mat;
                m_drops[i] = go.transform;
                m_dropOffsets[i] = new Vector3(Random.Range(-14f, 14f), Random.Range(-3f, 14f), Random.Range(-14f, 14f));
                m_dropSpeeds[i] = Random.Range(22f, 30f);
            }
        }
    }
}
