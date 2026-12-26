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
            if (Gym.Attiva) { AvviaGym(go); return; }
            go.AddComponent<SalentoWorld>();
            go.AddComponent<SalentoNavMesh>();
            go.AddComponent<MissionManager>();
            go.AddComponent<MissionHUD>();
            go.AddComponent<SalentoActivities>();
            go.AddComponent<TavoloBriscola>();
            go.AddComponent<TavoloPatrunu>();
            go.AddComponent<Sbornia>();
            go.AddComponent<SalentoJobs>();
            go.AddComponent<AutoSuCommissione>();
            go.AddComponent<CavalloDiRitorno>();
            go.AddComponent<TassistaAbusivo>();
            go.AddComponent<GuerraParcheggi>();
            go.AddComponent<SalentoRadio>();
            go.AddComponent<SalentoAudio>();
            go.AddComponent<SalentoChatter>();
            go.AddComponent<WantedSystem>();
            go.AddComponent<SalentoAtmosphere>();
            go.AddComponent<Lampioni>();
            go.AddComponent<Semafori>();
            go.AddComponent<BoatManager>();
            go.AddComponent<HangarAerei>();
            go.AddComponent<ZonaMilitare>();
            go.AddComponent<FuoriMappa>();
            go.AddComponent<ParkedVehicles>();
            go.AddComponent<TrafficManager>();
            go.AddComponent<PedestrianManager>();
            go.AddComponent<SalentoMinimap>();
            go.AddComponent<SalentoGame>();
        }

        /// <summary>Le stanze di prova (World/Gym.cs): gli stessi sistemi del Salento, senza lavori, barche e jet, e col sole fermo.</summary>
        static void AvviaGym(GameObject go)
        {
            go.AddComponent<SalentoWorld>();
            go.AddComponent<SalentoNavMesh>();
            go.AddComponent<MissionManager>();
            go.AddComponent<MissionHUD>();
            go.AddComponent<SalentoActivities>();
            go.AddComponent<Sbornia>();
            go.AddComponent<SalentoRadio>();
            go.AddComponent<SalentoAudio>();
            go.AddComponent<SalentoChatter>();
            go.AddComponent<WantedSystem>();
            go.AddComponent<SalentoAtmosphere>().pauseCycle = true;
            go.AddComponent<Lampioni>();
            go.AddComponent<Semafori>();
            go.AddComponent<ParkedVehicles>();
            // traffico e passanti li accende GymStanze quando si va nel paesino: nelle altre stanze starebbero fra i piedi
            var traffico = go.AddComponent<TrafficManager>();
            traffico.maxCars = 0;
            traffico.soloInPaese = true;
            traffico.spawnMin = 25f;
            traffico.spawnMax = 110f;
            go.AddComponent<PedestrianManager>().maxPeds = 0;
            go.AddComponent<SalentoMinimap>();
            go.AddComponent<SalentoGame>();
            go.AddComponent<GymStanze>();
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
            // misurato a Lecce il 13/12/2026: 1700 pezzi di dettagli disegnati fino a 960 m, 21 fotogrammi al secondo
            var distanze = new float[32];
            distanze[Salento.World.MeshBatcher.LayerDettagli] = Salento.World.MeshBatcher.DistanzaDettagli;
            cam.layerCullDistances = distanze;
            cam.layerCullSpherical = true;
            cam.gameObject.AddComponent<FollowCamera>();
            var psx = cam.gameObject.AddComponent<PsxLook>();
            if (Cellulare.Attivo)
            {
                psx.height = Cellulare.Righe;
                psx.bordi = Cellulare.Bordi;
                cam.allowHDR = false;   // l'immagine a colori larghi pesa il doppio e qui non serve
            }
            cam.gameObject.AddComponent<Misure>();
            if (Tocco.Attivo) cam.gameObject.AddComponent<Tocco>();      // leva e pulsanti sullo schermo

            if (RenderSettings.sun == null)
            {
                var sun = new GameObject("Sole").AddComponent<Light>();
                sun.type = LightType.Directional;
                sun.shadows = LightShadows.Soft;
                RenderSettings.sun = sun;
            }
            s_arrestoDa = -1f;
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
            sun.transform.rotation = Quaternion.Euler(Mathf.Max(elevation, -10f), t * 360f + 180f, 0);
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
            if (InArresto)
            {
                if (player.IsDead) s_arrestoDa = -1f;   // investito mentre lo ammanettavano: vale il ricovero
                else
                {
                    if (Time.time - s_arrestoDa < 3f) return;
                    s_arrestoDa = -1f;
                    m_hospitalTown = NearestTown(world, player.transform.position);
                    m_rilasciato = true;
                    WantedSystem.ClearWanted();
                    Destroy(player.gameObject);
                    Ped.Instance = null;
                    m_respawnInTown = true;
                    return;
                }
            }
            if (!player.IsDead) { m_deadSince = -1f; return; }
            if (m_deadSince < 0)
            {
                m_deadSince = Time.time;
                m_deathPos = player.transform.position;
                m_rilasciato = false;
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
        public const int HospitalCost = 60;

        // ---- arresto (una stella, agente addosso): stesso giro del ricovero, ma si esce dalla caserma con una multa
        public const int Multa = 40;
        static float s_arrestoDa = -1f;
        bool m_rilasciato;   // l'ultima rinascita viene da un arresto e non dall'ospedale
        public static bool InArresto => s_arrestoDa >= 0f;

        public static void Arresta()
        {
            var p = Ped.Instance;
            if (InArresto || p == null || p.IsDead) return;
            if (p.IsInVehicle) p.ExitVehicle();
            p.Movement = Vector3.zero;
            s_arrestoDa = Time.time;
        }

        // ---- "Riprova": si ricomincia da dove era cominciata la missione, senza ospedale né caserma
        static (Vector3 p, Quaternion r, int arma)? s_riparti;

        /// <summary>Toglie il giocatore com'è, anche morto o in manette: al prossimo fotogramma rinasce lì, sano e con quell'arma in mano.</summary>
        public static void Riparti(Vector3 p, Quaternion r, int arma)
        {
            s_arrestoDa = -1f;
            s_riparti = (p, r, arma);
            var ped = Ped.Instance;
            if (ped == null) return;
            var car = ped.CurrentVehicle;
            if (car != null) { car.Driver = null; car.accelerator = car.steering = 0f; car.handBrake = true; }
            var boat = ped.CurrentBoat;
            if (boat != null) { boat.Driver = null; boat.throttle = boat.steering = 0f; }
            if (ped.CurrentPlane != null) ped.CurrentPlane.Driver = null;
            Destroy(ped.gameObject);
            Ped.Instance = null;
        }

        static bool CiSta(Vector3 p) => !Physics.CheckCapsule(p + Vector3.up * 0.5f, p + Vector3.up * 1.55f, 0.32f, ~0, QueryTriggerInteraction.Ignore);

        Vector3 m_deathPos;
        string m_hospitalTown;
        bool m_respawnInTown;
        int m_paid;
        float m_bannerUntil;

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
            bool arresto = InArresto || (m_rilasciato && !dead);
            if (!dead && !InArresto && Time.time > m_bannerUntil) return;
            if (!Hud.Adesso) return;
            var world = SalentoWorld.Instance;
            string town = world != null ? TownName(world) : null;
            string sub = InArresto ? "Ti portano in caserma..."
                : arresto ? (town != null ? "Rilasciato a " + town : "Rilasciato") + (m_paid > 0 ? " · multa: " + Hud.Euro(-m_paid) : "")
                : dead && Gym.Attiva ? "Si ricomincia dalla porta della stanza"
                : dead ? "Ti portano all'ospedale" + (town != null ? " di " + town : "") + "..."
                : (town != null ? "Dimesso a " + town : "Dimesso") + (m_paid > 0 ? " · cure: " + Hud.Euro(-m_paid) : "");
            Hud.Titolo(Hud.Posto.Cartello, arresto ? "Arrestato" : "Ricoverato", null, sub, arresto ? Hud.Azzurro : Hud.Rosso, 1f);
        }

        // Prova automatica: "SalentoStories.exe -salentoFoto foto.png" fa una foto 10 s dopo la nascita del giocatore ed esce.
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
            var riparti = s_riparti;
            s_riparti = null;
            if (riparti.HasValue)
            {
                (pos, rot) = (riparti.Value.p, riparti.Value.r);
                m_respawnInTown = m_rilasciato = false;
                m_deadSince = -1f;
                m_bannerUntil = 0f;
            }
            bool rinascita = m_respawnInTown;   // dall'ospedale o dalla caserma si esce a mani nude
            if (m_respawnInTown && m_hospitalTown != null)
            {
                pos = world.GetTownCenter(m_hospitalTown);
                m_paid = save != null ? Mathf.Min(m_rilasciato ? Multa : HospitalCost, save.money) : 0;
                if (m_paid > 0) save.AddMoney(-m_paid);
                m_bannerUntil = Time.time + 4f;
                PlayerController.UiOpen = false;
            }
            m_respawnInTown = false;
            world.LoadTownsAround(pos, 50f);   // case e muri ci devono essere prima di cercare il posto libero
            if (!riparti.HasValue || !CiSta(pos)) pos = world.FindFreeSpot(pos, 0.8f);
            if (save != null && !string.IsNullOrEmpty(save.uccioOutfit))
                Looks.CurrentUccioOutfit = save.uccioOutfit;
            var ped = Ped.Spawn(playerModel, pos + Vector3.up * 0.2f, rot);
            ped.name = "Giocatore";
            if (save != null && save.maxHealthBonus > 0)
            {
                ped.MaxHealth = 100f + save.maxHealthBonus;
                ped.Health = ped.MaxHealth;
            }
            // all'avvio si riparte con in mano l'arma che si aveva (Gino solo con la mazza: non spara)
            if (riparti.HasValue) ped.Weapon = riparti.Value.arma;
            else if (!rinascita && save != null && save.equippedWeapon != 0 && save.HasWeapon(save.equippedWeapon)
                && (save.playerModel != 7 || !Weapons.Get(save.equippedWeapon).IsFirearm))
                ped.Weapon = save.equippedWeapon;
            ped.gameObject.AddComponent<PlayerController>();
            Ped.Instance = ped;
            // dopo il finale si gira per il Salento con Gino
            Looks.PlayerModel = 0;
            if (save != null && save.playerModel != 0) Looks.SetPlayerCharacter(save.playerModel);
        }
    }

    /// <summary>
    /// Auto parcheggiate nei paesi: nei posti con le strisce dei parcheggi veri (OsmTownBuilder) e lungo le vie,
    /// poche e piccole nel centro storico (Apette, scooter, utilitarie), di più fuori, ogni tanto una in doppia fila.
    /// I posti si decidono quando arrivi in un paese e cambiano a ogni visita; le auto vere esistono solo entro
    /// <see cref="raggio"/> dal giocatore (leggero anche sul cellulare).
    /// </summary>
    public class ParkedVehicles : MonoBehaviour
    {
        public float raggio = 170f;          // le auto compaiono entro questa distanza dal giocatore
        public float via = 230f;             // e spariscono oltre questa, se nessuno le ha spostate
        public int perGiro = 6;              // auto create al massimo per controllo, per non dare scatti

        class Posto { public Vector3 p; public Quaternion r; public bool centro, vuoto, messa; public Car car; }
        readonly Dictionary<string, List<Posto>> m_posti = new Dictionary<string, List<Posto>>();
        // auto spostate dal giocatore, rubate al traffico o rimaste senza agente: restano finché è vicino
        static readonly List<Car> m_lasciate = new List<Car>();

        /// <summary>Un'auto che non è più di nessuno (rubata al traffico e poi lasciata, Gazzella senza agente):
        /// sparisce quando è vuota e il giocatore è lontano, invece di restare nel mondo per sempre.</summary>
        public static void Abbandonata(Car car)
        {
            if (car != null && !m_lasciate.Contains(car)) m_lasciate.Add(car);
        }
        int m_visite;

        void Start() => InvokeRepeating(nameof(Tick), 2f, 1f);

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || ped == null) return;
            Vector3 io = ped.transform.position;

            for (int i = m_lasciate.Count - 1; i >= 0; i--)
            {
                var car = m_lasciate[i];
                if (car == null) { m_lasciate.RemoveAt(i); continue; }
                float lontana = (car.transform.position - io).sqrMagnitude;
                // mai davanti agli occhi: in vista resta fino a 330 m, come le auto del traffico
                if (car.Driver == null && lontana > 140f * 140f && (lontana > 330f * 330f || !TrafficManager.InVista(car.transform.position)))
                {
                    Destroy(car.gameObject);
                    m_lasciate.RemoveAt(i);
                }
            }

            int create = 0;
            foreach (var town in world.Data.towns)
            {
                if (town.id == Gym.Id) continue;        // è tutta la mappa della Gym: le vie sono quelle del paesino
                Vector3 c = world.GetTownCenter(town.id);
                float fuori = world.FuoriPaese(town, io);
                if (fuori > via + 100f)
                {
                    // andato via dal paese: alla prossima visita posti e auto nuovi
                    if (m_posti.TryGetValue(town.id, out var vecchi))
                    {
                        foreach (var po in vecchi) Togli(po);
                        m_posti.Remove(town.id);
                    }
                    continue;
                }
                if (!m_posti.TryGetValue(town.id, out var posti))
                {
                    if (fuori > raggio) continue;
                    m_posti[town.id] = posti = Prepara(world, town, c, ++m_visite);
                }
                foreach (var po in posti)
                {
                    if (po.vuoto) continue;
                    if (po.messa && po.car == null) { po.vuoto = true; continue; }   // distrutta: resta il posto libero
                    float d = (po.p - io).sqrMagnitude;
                    if (po.car == null && d < raggio * raggio && create < perGiro)
                    {
                        // mai davanti agli occhi: entro 90 m solo fuori dall'inquadratura o dietro a una casa
                        if (d < 90f * 90f && TrafficManager.IsVisible(po.p)
                            && !Physics.Linecast(Camera.main.transform.position, po.p + Vector3.up * 1.5f, ~0, QueryTriggerInteraction.Ignore)) continue;
                        // senza suolo sotto (paese ancora in costruzione) si riprova al prossimo giro, non si perde il posto
                        if (!IsFreeSpot(po.p, po.r, out bool suolo)) { if (suolo) po.vuoto = true; continue; }
                        var rng = new System.Random(po.p.GetHashCode() ^ m_visite);
                        int model = po.centro
                            ? VehicleCatalog.RandomParkedModel(rng, 410, v => v.classe == "utilitaria" || v.classe == "ape" || v.classe == "moto_urbana")
                            : VehicleCatalog.RandomParkedModel(rng, 410);
                        po.car = Car.Create(model, po.p, po.r);
                        po.messa = true;
                        create++;
                    }
                    else if (po.car != null && d > via * via)
                        Togli(po);
                }
            }
        }

        /// <summary>Toglie l'auto del posto; se il giocatore l'ha guidata o spostata resta dov'è per un po'.</summary>
        void Togli(Posto po)
        {
            if (po.car == null) return;
            if (po.car.Driver != null || (po.car.transform.position - po.p).sqrMagnitude > 9f) Abbandonata(po.car);
            else Destroy(po.car.gameObject);
            po.car = null;
            po.messa = false;
        }

        static List<Posto> Prepara(SalentoWorld world, Salento.Geo.TownData town, Vector3 c, int visita)
        {
            var rng = new System.Random(SalentoWorld.Hash(town.id) + 7919 * visita);
            var posti = new List<Posto>();
            // come le case "storiche" di OsmTownBuilder
            System.Func<Vector3, bool> centro = p => Salento.Geo.Zona.Norma(town.radius, town.lobi, new Vector2(p.x - c.x, p.z - c.z), town.moderno, town.lobiModerni) < 0.52f;

            // 1. parcheggi con le strisce: un posto su tre, poco di più nel centro
            if (world.Stalli.TryGetValue(town.id, out var stalli))
                foreach (var s in stalli)
                {
                    bool ce = centro(s.position);
                    posti.Add(new Posto { p = Rilievo.A(s.position), r = rng.NextDouble() < 0.5 ? s.rotation : s.rotation * Quaternion.Euler(0, 180f, 0),
                        centro = ce, vuoto = rng.NextDouble() > (ce ? 0.4 : 0.3) });
                }

            // 2. lungo le vie, accostate al marciapiede: poche nel centro storico, di più fuori; ogni tanto in doppia fila
            var net = TrafficManager.Network;
            if (net != null)
            {
                foreach (var sw in net.sidewalks)
                {
                    if (!SiParcheggia(sw.halfWidth, sw.via)) continue;
                    if (world.FuoriPaese(town, sw.pos) > town.radius * -0.15f) continue;
                    bool ce = centro(sw.pos);
                    for (int lato = -1; lato <= 1; lato += 2)
                    {
                        if (rng.NextDouble() > (ce ? 0.22 : 0.5)) continue;
                        bool doppia = !ce && sw.halfWidth >= 4.5f && rng.NextDouble() < 0.04;
                        if (Accostata(world, sw, lato, doppia ? 2.9f : 0.55f, out var p, out var r)) posti.Add(new Posto { p = p, r = r, centro = ce });
                    }
                }
            }
            return posti;
        }

        /// <summary>Lungo questa via si parcheggia: è larga abbastanza, senza divieto di sosta e senza posti già dipinti.</summary>
        internal static bool SiParcheggia(float mezzaLarga, OsmWay via) => mezzaLarga >= 2.8f && via.sosta == 0 && via.stalli <= 0f;

        /// <summary>Il posto accostato a un lato della via, a 'dentro' metri dal bordo. Falso se lì non si può: mare, un luogo, un incrocio.</summary>
        internal static bool Accostata(SalentoWorld world, (Vector3 pos, Vector3 dir, float halfWidth, OsmWay via) sw, int lato, float dentro, out Vector3 p, out Quaternion r)
        {
            var net = TrafficManager.Network;
            p = sw.pos + sw.dir * 6f + Vector3.Cross(Vector3.up, sw.dir) * lato * (sw.halfWidth - dentro);
            r = Quaternion.LookRotation((sw.via.senso != 0 ? sw.via.senso > 0 : lato > 0) ? sw.dir : -sw.dir);
            if (!world.IsOnLand(p) || world.IsInsidePoiClearance(new Vector2(p.x, p.z), 3f)) return false;
            // mai a ridosso di un incrocio: il bordo di una via lì è la carreggiata dell'altra, e il traffico ci sbatte
            foreach (int id in net.Near(p, 14f))
            {
                Vector3 dn = net.nodes[id].pos - p; dn.y = 0f;   // in piano: col rilievo i punti hanno una quota
                if (net.nodes[id].IsIntersection && dn.sqrMagnitude < 14f * 14f) return false;
            }
            p = Rilievo.A(p);
            return true;
        }

        internal static bool IsFreeSpot(Vector3 p, Quaternion rot, out bool suolo)
        {
            // libero se, guardando dall'alto, il primo oggetto colpito è il terreno e non c'è niente attorno
            // (le zone invisibili dei luoghi e delle missioni non contano: sono trigger)
            suolo = Physics.Raycast(p + Vector3.up * 60f, Vector3.down, out var hit, 80f, ~0, QueryTriggerInteraction.Ignore);
            if (!suolo) return false;
            string hitName = hit.collider.gameObject.name;
            if (!hitName.StartsWith("Terra")) return false;   // "Terra_..." e "Terra vera (costa)"
            // scatola inclinata come il terreno: in salita non deve toccare il suolo a monte
            Vector3 su = Rilievo.Normale(p.x, p.z);
            return !Physics.CheckBox(p + su * 1.2f, new Vector3(1.4f, 1f, 2.7f), Quaternion.FromToRotation(Vector3.up, su) * rot, ~0, QueryTriggerInteraction.Ignore);
        }
    }
}
