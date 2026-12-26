using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Ciclo Giorno/Notte e Meteo Salentino:
    /// - Luce diurna e lunare sempre sopra l'orizzonte (mai luce da sottoterra attraverso il terreno!);
    /// - 4 condizioni meteo salentine con transizioni fluide: Sereno, Scirocco, Nuvoloso e TemporaleEstivo
    ///   (pioggia in world-space disattivata al chiuso + lampi + tuoni sincronizzati con SalentoAudio).
    /// </summary>
    public class SalentoAtmosphere : MonoBehaviour
    {
        public static SalentoAtmosphere Instance { get; private set; }

        public enum Weather { Sereno, Scirocco, Nuvoloso, TemporaleEstivo }

        [Tooltip("Minuti di gioco per secondo reale (0.75 = 24h in ~32 min).")]
        public float minutesPerRealSecond = 0.75f;
        /// <summary>Ora e tempo restano come sono (nella Gym).</summary>
        public bool pauseCycle;

        public float Hours { get; private set; } = 10f; // 0..24
        public int CurrentHour => Mathf.FloorToInt(Hours) % 24;
        public int CurrentMinute => Mathf.FloorToInt((Hours - Mathf.Floor(Hours)) * 60f) % 60;
        public Weather CurrentWeather => m_targetWeather;
        public bool IsIndoors => m_interno > 0.5f;
        public string TimeFormatted => $"{CurrentHour:00}:{CurrentMinute:00}";

        Weather m_fromWeather = Weather.Sereno;
        Weather m_targetWeather = Weather.Sereno;
        float m_weatherBlend = 1f;
        float m_nextWeatherChange;
        float m_lightningFlash;
        float m_nextLightning;

        /// <summary>Interni dei monumenti (box locale), registrati da LandmarkBuilder.</summary>
        public static readonly System.Collections.Generic.List<(Transform t, Bounds b)> Interni =
            new System.Collections.Generic.List<(Transform t, Bounds b)>();
        float m_interno;

        Transform m_rainRoot;
        readonly Transform[] m_drops = new Transform[48];
        readonly Vector3[] m_dropWorldPos = new Vector3[48];
        readonly float[] m_dropSpeeds = new float[48];
        bool m_rainInitialized;

        void Awake() => EnsureInitialized();

        public void EnsureInitialized()
        {
            if (Instance != null && Instance != this) { SalentoWorld.SafeDestroy(this); return; }
            Instance = this;
            m_nextWeatherChange = Time.time + 360f; // primi 6 minuti reali sempre sereno salentino
            m_nextLightning = Time.time + Random.Range(4f, 10f);
        }

        void OnDestroy()
        {
            if (Instance == this)
            {
                Instance = null;
                Interni.Clear(); // evita riferimenti a Transform distrutti tra reload di scena
            }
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
            if (instant)
            {
                Instance.m_fromWeather = w;
                Instance.m_targetWeather = w;
                Instance.m_weatherBlend = 1f;
            }
            else if (w != Instance.m_targetWeather)
            {
                // Se a metà transizione, mantieni il meteo dominante come partenza per evitare scatti bruschi
                if (Instance.m_weatherBlend > 0.5f)
                    Instance.m_fromWeather = Instance.m_targetWeather;
                Instance.m_targetWeather = w;
                Instance.m_weatherBlend = 0f;
            }
            Instance.m_nextWeatherChange = Time.time + Random.Range(320f, 600f);
            if (w == Weather.TemporaleEstivo)
                Instance.m_nextLightning = Time.time + Random.Range(3f, 9f);
            if (instant)
                Instance.ApplyLighting();
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;

            if (!pauseCycle && !PlayerController.UiOpen)
                Hours = Mathf.Repeat(Hours + (minutesPerRealSecond / 60f) * Time.deltaTime, 24f);

            // Cambio meteo naturale (raro e graduale: in Salento prevale il sereno/scirocco!)
            if (!pauseCycle && Time.time >= m_nextWeatherChange)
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
                    if (next == Weather.TemporaleEstivo)
                        m_nextLightning = Time.time + Random.Range(4f, 11f);
                }
            }

            if (m_weatherBlend < 1f)
                m_weatherBlend = Mathf.MoveTowards(m_weatherBlend, 1f, Time.deltaTime / 25f);

            UpdateLightning();
            ApplyLighting();
            UpdateRain();
        }

        Color m_bagliore;

        /// <summary>Il chiarore colorato di un fuoco d'artificio sul paesaggio: si somma alla luce d'ambiente e svanisce in mezzo secondo.
        /// Una luce vera rifarebbe il disegno di tutto quello che si vede.</summary>
        public static void Bagliore(Color colore, float forza)
        {
            if (Instance == null) return;
            Color b = Instance.m_bagliore, c = colore * forza;
            Instance.m_bagliore = new Color(Mathf.Max(b.r, c.r), Mathf.Max(b.g, c.g), Mathf.Max(b.b, c.b));     // in tanti insieme non abbagliano
        }

        void UpdateLightning()
        {
            m_bagliore *= Mathf.Exp(-5f * Time.deltaTime);
            float stormAmt = WeatherWeight(Weather.TemporaleEstivo);
            if (stormAmt > 0.4f)
            {
                if (Time.time >= m_nextLightning)
                {
                    m_nextLightning = Time.time + Random.Range(9f, 22f);
                    m_lightningFlash = 1f;
                    SalentoAudio.PlayThunder(Mathf.Lerp(0.45f, 0.85f, stormAmt));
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
            var cam = Camera.main;

            float t = Hours / 24f;
            float elevation = Mathf.Sin((t - 0.25f) * Mathf.PI * 2f) * 65f + 16f;
            float day = Mathf.Clamp01((elevation + 3f) / 20f);
            float dusk = Mathf.Clamp01(1f - Mathf.Abs(elevation - 4f) / 14f);

            // Di notte la luce direzionale passa a una luce lunare morbida SOPRA l'orizzonte (+22°..+32°),
            // MAI sotto zero (evita la luce che attraversa il terreno da sotto illuminando i sottotetti!)
            float lightPitch = elevation >= 4f
                ? elevation
                : Mathf.Lerp(26f, 4f, Mathf.Clamp01((elevation + 18f) / 22f));
            // sorge a est, a mezzogiorno sta a sud, tramonta a ovest (a Gallipoli nel mare)
            float giro = t * 360f + 180f;
            sun.transform.rotation = Quaternion.Euler(lightPitch, giro, 0f);

            float scirocco = WeatherWeight(Weather.Scirocco);
            float cloudy = WeatherWeight(Weather.Nuvoloso);
            float storm = WeatherWeight(Weather.TemporaleEstivo);

            float sunMult = 1f - cloudy * 0.35f - storm * 0.65f - scirocco * 0.12f;
            bool dentro = false;
            if (cam != null)
                for (int i = 0; i < Interni.Count; i++)
                {
                    var (tr, b) = Interni[i];
                    if (tr != null && b.Contains(tr.InverseTransformPoint(cam.transform.position))) { dentro = true; break; }
                }
            m_interno = Mathf.MoveTowards(m_interno, dentro ? 1f : 0f, Time.deltaTime * 2f);

            float outdoorFlash = m_lightningFlash * (1f - m_interno);
            // 0.95 + ambiente 0.42: con 1.15 + 0.55 (spazio colore Gamma) pavimenti chiari e piazze al sole si bruciavano in bianco
            // di notte la luna fa ombre morbide (dà forma a case e vicoli), di giorno il sole è un filo più basso: il selciato chiaro non si brucia
            float baseIntensity = Mathf.Lerp(0.40f, 0.88f, day) * sunMult + outdoorFlash * 1.35f;
            sun.intensity = baseIntensity * Mathf.Lerp(1f, 0.12f, m_interno);
            sun.shadows = sun.intensity > 0.2f ? LightShadows.Soft : LightShadows.None;
            sun.shadowStrength = Mathf.Lerp(0.55f, 0.85f, day);

            // Colore: blu lunare freddo di notte, arancio caldo al tramonto/alba, sole mediterraneo di giorno
            Color moonCol = new Color(0.50f, 0.62f, 0.95f);
            Color sunsetCol = new Color(1f, 0.52f, 0.26f);
            Color noonCol = new Color(1f, 0.93f, 0.80f);
            Color sunCol = Color.Lerp(sunsetCol, noonCol, Mathf.Clamp01(elevation / 30f));
            sunCol = Color.Lerp(moonCol, sunCol, day);
            sunCol = Color.Lerp(sunCol, new Color(1f, 0.86f, 0.62f), scirocco * 0.6f * day);
            sunCol = Color.Lerp(sunCol, new Color(0.75f, 0.80f, 0.90f), storm * 0.7f);
            sunCol = Color.Lerp(sunCol, Color.white, outdoorFlash * 0.85f);
            sun.color = sunCol;

            // ambiente a tre toni: cielo dall'alto, orizzonte di lato, riflesso caldo della pietra leccese da sotto.
            // Di notte è scuro e blu, così le pozze dei lampioni si staccano.
            Color cielo = Color.Lerp(new Color(0.14f, 0.18f, 0.32f), new Color(0.46f, 0.53f, 0.64f), day);
            Color orizz = Color.Lerp(new Color(0.10f, 0.11f, 0.18f), new Color(0.42f, 0.39f, 0.35f), day);
            Color terra = Color.Lerp(new Color(0.05f, 0.05f, 0.08f), new Color(0.34f, 0.27f, 0.19f), day);
            orizz = Color.Lerp(orizz, new Color(0.55f, 0.36f, 0.30f), dusk * 0.5f);
            cielo = Color.Lerp(cielo, new Color(0.54f, 0.40f, 0.38f), dusk * 0.5f);   // al tramonto si scalda anche il cielo, meno dell'orizzonte
            Color grigio = new Color(0.42f, 0.44f, 0.48f), tempesta = new Color(0.22f, 0.25f, 0.32f);
            cielo = Color.Lerp(Color.Lerp(cielo, grigio, cloudy * 0.45f), tempesta, storm * 0.65f);
            orizz = Color.Lerp(Color.Lerp(orizz, grigio, cloudy * 0.45f), tempesta, storm * 0.65f);
            terra = Color.Lerp(terra, tempesta * 0.6f, storm * 0.65f);
            float dentroK = Mathf.Lerp(1f, 0.7f, m_interno);
            Color lampo = Color.white * (outdoorFlash * 0.30f) + m_bagliore * (1f - m_interno);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            // niente ambientLight qui: per Unity è lo stesso valore di ambientSkyColor e cancellerebbe il colore del cielo
            RenderSettings.ambientSkyColor = (cielo + lampo) * dentroK;
            RenderSettings.ambientEquatorColor = (orizz + lampo) * dentroK;
            RenderSettings.ambientGroundColor = (terra + lampo) * dentroK;

            // correzione colore del filtro PS2 (PsxPost): contrasto, saturazione, tinta e ombre per l'ora del giorno
            float notte = 1f - day;
            Shader.SetGlobalVector("_SalentoGrade", new Vector4(
                Mathf.Lerp(1.12f, 1.08f, day),                          // contrasto
                Mathf.Lerp(0.95f, 1.12f, day) + dusk * 0.10f,          // saturazione: di notte appena spenta (il sodio dei lampioni resta arancione)
                Mathf.Lerp(0.10f, 0.22f, day),                          // spalla sulle alte luci (niente bianco bruciato)
                Mathf.Lerp(0.30f, 0.18f, day)));                        // vignetta
            Color tinta = Color.Lerp(new Color(0.96f, 0.98f, 1.04f), new Color(1.03f, 1.0f, 0.95f), day);
            tinta = Color.Lerp(tinta, new Color(1.10f, 0.96f, 0.86f), dusk * 0.6f);
            Shader.SetGlobalColor("_SalentoTint", tinta);
            Shader.SetGlobalColor("_SalentoLift", new Color(0.004f, 0.010f, 0.030f) * notte);

            Color haze = Color.Lerp(new Color(0.05f, 0.06f, 0.11f), new Color(0.70f, 0.82f, 0.93f), day);   // foschia azzurrina, come il cielo in basso
            haze = Color.Lerp(haze, new Color(0.92f, 0.55f, 0.32f), dusk * 0.72f);
            haze = Color.Lerp(haze, new Color(0.86f, 0.75f, 0.56f), scirocco * 0.65f * day);
            haze = Color.Lerp(haze, new Color(0.64f, 0.67f, 0.71f), cloudy * 0.60f * day);
            haze = Color.Lerp(haze, new Color(0.28f, 0.32f, 0.38f), storm * 0.80f);
            haze += Color.white * (outdoorFlash * 0.22f);

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = haze;

            float fogDensity = 1f - scirocco * 0.30f - cloudy * 0.18f - storm * 0.45f;
            RenderSettings.fogStartDistance = Mathf.Lerp(40f, 140f, day) * fogDensity;
            RenderSettings.fogEndDistance = Mathf.Lerp(360f, 900f, day) * fogDensity * Salento.Core.Cellulare.Vista;

            if (cam != null)
            {
                Cielo.Imposta(cam, new Cielo.Tempo
                {
                    giorno = day, tramonto = dusk, altezzaSole = elevation, scirocco = scirocco, nuvoloso = cloudy, temporale = storm,
                    lampo = outdoorFlash, nebbia = haze,
                    versoSole = Quaternion.Euler(elevation, giro, 0f) * Vector3.back,
                    versoLuna = -sun.transform.forward,              // di notte la luce del gioco è quella della luna
                });
                cam.farClipPlane = RenderSettings.fogEndDistance + 60f;
            }
        }

        void UpdateRain()
        {
            float stormAmt = WeatherWeight(Weather.TemporaleEstivo);
            // Spegne la pioggia se non piove o se la camera è dentro un monumento chiuso!
            if (stormAmt < 0.15f || m_interno > 0.5f)
            {
                if (m_rainRoot != null && m_rainRoot.gameObject.activeSelf)
                    m_rainRoot.gameObject.SetActive(false);
                return;
            }

            if (m_rainRoot == null) CreateRainSystem();
            if (!m_rainRoot.gameObject.activeSelf) m_rainRoot.gameObject.SetActive(true);
            if (PlayerController.UiOpen) return;

            var focus = Ped.Instance != null ? Ped.Instance.transform : (Camera.main != null ? Camera.main.transform : null);
            Vector3 center = focus != null ? focus.position : Vector3.zero;
            float dt = Time.deltaTime;
            int activeCount = Mathf.RoundToInt(Mathf.Lerp(12, m_drops.Length, stormAmt));
            const float BoxHalf = 14f;

            if (!m_rainInitialized)
            {
                m_rainInitialized = true;
                for (int i = 0; i < m_drops.Length; i++)
                    m_dropWorldPos[i] = center + new Vector3(Random.Range(-BoxHalf, BoxHalf), Random.Range(0f, 14f), Random.Range(-BoxHalf, BoxHalf));
            }

            // Gocce in coordinate world-space (wrap attorno al giocatore: ruotare la camera NON fa oscillare la pioggia!)
            for (int i = 0; i < m_drops.Length; i++)
            {
                var d = m_drops[i];
                if (d == null) continue;
                bool on = i < activeCount;
                if (d.gameObject.activeSelf != on) d.gameObject.SetActive(on);
                if (!on) continue;

                Vector3 p = m_dropWorldPos[i];
                p.y -= m_dropSpeeds[i] * dt;
                if (p.y < center.y - 1.5f || Mathf.Abs(p.x - center.x) > BoxHalf + 2f || Mathf.Abs(p.z - center.z) > BoxHalf + 2f)
                {
                    p = new Vector3(
                        center.x + Random.Range(-BoxHalf, BoxHalf),
                        center.y + Random.Range(9f, 16f),
                        center.z + Random.Range(-BoxHalf, BoxHalf));
                }
                m_dropWorldPos[i] = p;
                d.position = p;
            }
        }

        void CreateRainSystem()
        {
            var root = new GameObject("PioggiaSalentina");
            root.transform.SetParent(transform, false);
            m_rainRoot = root.transform;

            var sh = Shader.Find("Sprites/Default") ?? Shader.Find("Unlit/Color") ?? Shader.Find("Standard");
            var mat = new Material(sh) { color = new Color(0.80f, 0.88f, 0.96f, 0.42f) };
            for (int i = 0; i < m_drops.Length; i++)
            {
                var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
                SalentoWorld.SafeDestroy(go.GetComponent<Collider>());
                go.name = "Goccia" + i;
                go.transform.SetParent(m_rainRoot, false);
                go.transform.localScale = new Vector3(0.018f, 0.72f, 0.018f);
                go.GetComponent<MeshRenderer>().sharedMaterial = mat;
                m_drops[i] = go.transform;
                m_dropSpeeds[i] = Random.Range(22f, 30f);
            }
        }
    }
}
