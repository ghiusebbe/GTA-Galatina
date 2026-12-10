using System.Collections.Generic;
using Salento.Core;
using Salento.Missions;
using Salento.World;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Salento
{
    /// <summary>
    /// Punto d'ingresso: quando viene caricata la scena "Salento" crea il mondo, il gestore delle missioni,
    /// l'HUD, la telecamera, il sole e il giocatore (alla stazione di Galatina). La scena può essere vuota.
    /// </summary>
    public static class SalentoBootstrap
    {
        public const string SceneName = "Salento";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Init()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (scene.name != SceneName) return;
            if (Object.FindAnyObjectByType<SalentoWorld>() != null) return; // già presente nella scena

            var go = new GameObject("Salento Systems");
            SceneManager.MoveGameObjectToScene(go, scene);
            go.AddComponent<SalentoWorld>();
            go.AddComponent<SalentoNavMesh>();
            go.AddComponent<MissionManager>();
            go.AddComponent<MissionHUD>();
            go.AddComponent<SalentoActivities>();
            go.AddComponent<SalentoJobs>();
            go.AddComponent<SalentoRadio>();
            go.AddComponent<SalentoAudio>();
            go.AddComponent<SalentoChatter>();
            go.AddComponent<WantedSystem>();
            go.AddComponent<SalentoAtmosphere>();
            go.AddComponent<Lampioni>();
            go.AddComponent<BoatManager>();
            go.AddComponent<ParkedVehicles>();
            go.AddComponent<TrafficManager>();
            go.AddComponent<PedestrianManager>();
            go.AddComponent<SalentoMinimap>();
            go.AddComponent<SalentoGame>();
        }
    }

    /// <summary>Telecamera, sole, nascita e rinascita del giocatore.</summary>
    public class SalentoGame : MonoBehaviour
    {
        public int playerModel = 0;
        public float respawnDelay = 4f;
        float m_deadSince = -1f;

        void Start()
        {
            var cam = Camera.main;
            if (cam == null)
            {
                cam = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
                cam.gameObject.AddComponent<AudioListener>();
            }
            cam.farClipPlane = 2500f;
            cam.gameObject.AddComponent<FollowCamera>();
            cam.gameObject.AddComponent<PsxLook>();

            if (RenderSettings.sun == null)
            {
                var sun = new GameObject("Sole").AddComponent<Light>();
                sun.type = LightType.Directional;
                sun.shadows = LightShadows.Soft;
                RenderSettings.sun = sun;
            }
            SetHour(10, 0);
            var args = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(args, "-salentoFoto");
            if (i >= 0 && i + 1 < args.Length) StartCoroutine(FotoEdEsci(args[i + 1]));
        }

        /// <summary>Ora del giorno (usata dal passo "setHour" delle missioni): sposta il sole e la luce ambiente.</summary>
        public static void SetHour(int hour, int minute)
        {
            if (SalentoAtmosphere.Instance != null)
            {
                SalentoAtmosphere.SyncFromSetHour(hour, minute);
                return;
            }
            var sun = RenderSettings.sun;
            if (sun == null) return;
            float t = (hour + minute / 60f) / 24f;               // 0 = mezzanotte
            // luce estiva salentina: alba ~5:30, tramonto dorato alle 18:30-19:30, notte piena dopo le 20:30
            float elevation = Mathf.Sin((t - 0.25f) * Mathf.PI * 2f) * 65f + 16f;
            sun.transform.rotation = Quaternion.Euler(Mathf.Max(elevation, -10f), t * 360f - 90f, 0);
            float day = Mathf.Clamp01((elevation + 3f) / 20f);
            sun.intensity = Mathf.Lerp(0.05f, 1.15f, day);
            sun.color = Color.Lerp(new Color(1f, 0.6f, 0.4f), new Color(1f, 0.96f, 0.88f), Mathf.Clamp01(elevation / 30f));
            RenderSettings.ambientLight = Color.Lerp(new Color(0.08f, 0.09f, 0.16f), new Color(0.55f, 0.52f, 0.5f), day);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;

            // foschia calda in lontananza, cielo dello stesso colore (stile anni 2000): di giorno sabbia, al tramonto arancio
            float dusk = Mathf.Clamp01(1f - Mathf.Abs(elevation - 4f) / 14f);
            Color haze = Color.Lerp(new Color(0.05f, 0.06f, 0.11f), new Color(0.80f, 0.76f, 0.66f), day);
            haze = Color.Lerp(haze, new Color(0.92f, 0.55f, 0.32f), dusk * 0.7f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = haze;
            RenderSettings.fogStartDistance = Mathf.Lerp(40f, 140f, day);
            RenderSettings.fogEndDistance = Mathf.Lerp(380f, 900f, day);
            var cam = Camera.main;
            if (cam != null)
            {
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = haze;
                cam.farClipPlane = RenderSettings.fogEndDistance + 50f;   // oltre la nebbia non si disegna: gira meglio
            }
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;

            var player = Ped.Instance;
            if (player == null) { SpawnPlayer(world); return; }
            if (!player.IsDead) { m_deadSince = -1f; return; }
            if (m_deadSince < 0)
            {
                m_deadSince = Time.time;
                m_deathPos = player.transform.position;
                m_hospitalTown = NearestTown(world, m_deathPos);
            }
            if (Time.time - m_deadSince > respawnDelay)
            {
                Destroy(player.gameObject);
                Ped.Instance = null;
                m_respawnInTown = true;
            }
        }

        // ---- ricovero: si rinasce nel paese più vicino a dove si è morti, pagando le cure
        const int HospitalCost = 60;
        Vector3 m_deathPos;
        string m_hospitalTown;
        bool m_respawnInTown;
        int m_paid;
        float m_bannerUntil;
        GUIStyle m_bannerBig, m_bannerSmall;

        static string NearestTown(SalentoWorld world, Vector3 p)
        {
            string best = null;
            float bestD = float.MaxValue;
            foreach (var t in world.Data.towns)
            {
                float d = (world.GetTownCenter(t.id) - p).sqrMagnitude;
                if (d < bestD) { bestD = d; best = t.id; }
            }
            return best;
        }

        string TownName(SalentoWorld world)
        {
            foreach (var t in world.Data.towns) if (t.id == m_hospitalTown) return t.name;
            return null;
        }

        void OnGUI()
        {
            var p = Ped.Instance;
            bool dead = p != null && p.IsDead;
            if (!dead && Time.time > m_bannerUntil) return;
            if (m_bannerBig == null)
            {
                m_bannerBig = new GUIStyle(GUI.skin.label) { fontSize = 46, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, richText = true };
                m_bannerSmall = new GUIStyle(m_bannerBig) { fontSize = 20, fontStyle = FontStyle.Normal };
            }
            var world = SalentoWorld.Instance;
            string town = world != null ? TownName(world) : null;
            float h = Screen.height;
            GUI.color = new Color(0f, 0f, 0f, 0.55f);
            GUI.DrawTexture(new Rect(0, h * 0.36f, Screen.width, h * 0.2f), Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(new Rect(0, h * 0.37f, Screen.width, h * 0.1f), "<color=#ff5a4a>RICOVERATO</color>", m_bannerBig);
            string sub = dead ? "Ti portano all'ospedale" + (town != null ? " di " + town : "") + "..."
                : (town != null ? "Dimesso a " + town : "Dimesso") + (m_paid > 0 ? $" · cure: -{m_paid} €" : "");
            GUI.Label(new Rect(0, h * 0.47f, Screen.width, h * 0.06f), sub, m_bannerSmall);
        }

        // Prova automatica: "GTA-Galatina.exe -salentoFoto foto.png" fa una foto 10 s dopo la nascita del giocatore ed esce.
        System.Collections.IEnumerator FotoEdEsci(string path)
        {
            while (Ped.Instance == null) yield return null;
            // qualcosa da guardare: un'auto e un passante accanto al giocatore
            var p = Ped.Instance.transform;
            Car.Create(410, p.position + p.right * 4f + p.forward * 3f, p.rotation * Quaternion.Euler(0, 60, 0));
            Ped.Spawn(31, p.position + p.forward * 3f - p.right * 1.5f, p.rotation * Quaternion.Euler(0, 180, 0));
            yield return new WaitForSeconds(10f);
            ScreenCapture.CaptureScreenshot(path);
            yield return new WaitForSeconds(1f);
            Application.Quit();
        }

        void SpawnPlayer(SalentoWorld world)
        {
            world.TryGetPoi(world.Data.startPoi, out Vector3 pos, out Quaternion rot);
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (m_respawnInTown && m_hospitalTown != null)
            {
                pos = world.GetTownCenter(m_hospitalTown);
                m_paid = save != null ? Mathf.Min(HospitalCost, save.money) : 0;
                if (m_paid > 0) save.AddMoney(-m_paid);
                m_bannerUntil = Time.time + 4f;
                PlayerController.UiOpen = false;
            }
            m_respawnInTown = false;
            world.LoadTownsAround(pos, 50f);   // case e muri ci devono essere prima di cercare il posto libero
            pos = world.FindFreeSpot(pos, 0.8f);
            if (save != null && !string.IsNullOrEmpty(save.uccioOutfit))
                Looks.CurrentUccioOutfit = save.uccioOutfit;
            var ped = Ped.Spawn(playerModel, pos + Vector3.up * 0.2f, rot);
            ped.name = "Giocatore";
            if (save != null && save.maxHealthBonus > 0)
            {
                ped.MaxHealth = 100f + save.maxHealthBonus;
                ped.Health = ped.MaxHealth;
            }
            ped.gameObject.AddComponent<PlayerController>();
            Ped.Instance = ped;
        }
    }

    /// <summary>
    /// Qualche veicolo parcheggiato nei paesi vicino al giocatore. Gli id sono quelli di veicoli.json
    /// (462 è lo scooter, 478 il camion da campagna, ecc.).
    /// </summary>
    public class ParkedVehicles : MonoBehaviour
    {
        public int perTown = 16;
        public float activationDistance = 450f;
        public int[] models = { 462, 478, 410, 436, 466, 516, 543, 549, 422, 418, 404 };

        readonly HashSet<string> m_spawnedTowns = new HashSet<string>();
        readonly Dictionary<string, List<Car>> m_cars = new Dictionary<string, List<Car>>();

        void Start() => InvokeRepeating(nameof(Tick), 2f, 3f);

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || ped == null) return;

            var net = TrafficManager.Network;
            foreach (var town in world.Data.towns)
            {
                Vector3 c = world.GetTownCenter(town.id);
                float dist = Vector3.Distance(c, ped.transform.position);
                // lontano: via le auto parcheggiate (tranne quella del giocatore), si rimettono quando torni
                if (dist > activationDistance + town.radius + 300f && m_spawnedTowns.Remove(town.id))
                {
                    // l'auto che il giocatore guida o ha appena lasciato qui vicino resta dov'è
                    foreach (var car in m_cars[town.id])
                        if (car != null && car.Driver == null
                            && (car.transform.position - ped.transform.position).sqrMagnitude > 140f * 140f)
                            Destroy(car.gameObject);
                    m_cars.Remove(town.id);
                }
                if (m_spawnedTowns.Contains(town.id)) continue;
                if (dist > activationDistance + town.radius) continue;
                m_spawnedTowns.Add(town.id);
                var list = m_cars[town.id] = new List<Car>();

                var rng = new System.Random(SalentoWorld.Hash(town.id) + 7);
                int placed = 0;

                // 1. parcheggia lungo i bordi delle vie del paese (auto allineate al marciapiede)
                if (net != null && net.sidewalks.Count > 0)
                {
                    var localSw = new List<(Vector3 pos, Vector3 dir, float halfWidth)>();
                    float rSq = (town.radius * 0.85f) * (town.radius * 0.85f);
                    for (int k = 0; k < net.sidewalks.Count; k++)
                    {
                        var sw = net.sidewalks[k];
                        if (sw.halfWidth < 2.8f) continue;
                        Vector3 d = sw.pos - c; d.y = 0;
                        if (d.sqrMagnitude <= rSq) localSw.Add(sw);
                    }
                    int streetTarget = (perTown * 3) / 4;
                    for (int i = 0; i < localSw.Count * 2 && i < 160 && placed < streetTarget; i++)
                    {
                        var sw = localSw[rng.Next(localSw.Count)];
                        float s = rng.NextDouble() < 0.5 ? -1f : 1f;
                        Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * s;
                        Vector3 p = sw.pos + side * (sw.halfWidth - 0.55f);
                        if (!world.IsOnLand(p) || world.IsInsidePoiClearance(new Vector2(p.x, p.z), 3f)) continue;
                        Quaternion rot = Quaternion.LookRotation(s > 0 ? sw.dir : -sw.dir);
                        if (!IsFreeSpot(p, rot)) continue;
                        int model = VehicleCatalog.RandomParkedModel(rng, models[rng.Next(models.Length)]);
                        list.Add(Car.Create(model, p + Vector3.up * 0.3f, rot));
                        placed++;
                    }
                }

                // 2. resto in parcheggi e slarghi liberi del paese
                for (int i = 0; i < perTown * 10 && placed < perTown; i++)
                {
                    float a = (float)rng.NextDouble() * 360f, d = (float)rng.NextDouble() * town.radius * 0.7f;
                    Vector3 p = c + Quaternion.Euler(0, a, 0) * Vector3.forward * d;
                    if (world.IsInsidePoiClearance(new Vector2(p.x, p.z), 3f)) continue;
                    Quaternion rot = Quaternion.Euler(0, (float)rng.NextDouble() * 360f, 0);
                    if (!IsFreeSpot(p, rot)) continue;
                    int model = VehicleCatalog.RandomParkedModel(rng, models[rng.Next(models.Length)]);
                    list.Add(Car.Create(model, p + Vector3.up * 0.3f, rot));
                    placed++;
                }
            }
        }

        static bool IsFreeSpot(Vector3 p, Quaternion rot)
        {
            // libero se, guardando dall'alto, il primo oggetto colpito è il terreno e non c'è niente attorno
            if (!Physics.Raycast(p + Vector3.up * 60f, Vector3.down, out var hit, 80f)) return false;
            string hitName = hit.collider.gameObject.name;
            if (hitName != "Terra" && hitName != "Terra vera (costa)") return false;
            return !Physics.CheckBox(new Vector3(p.x, 1.2f, p.z), new Vector3(1.4f, 1f, 2.7f), rot, ~0, QueryTriggerInteraction.Ignore);
        }
    }
}
