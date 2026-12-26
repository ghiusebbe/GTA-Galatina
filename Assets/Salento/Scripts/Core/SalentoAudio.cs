using System;
using System.Collections.Generic;
using Salento.Missions;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    [Serializable]
    class AudioVolumes
    {
        public float master = 0.85f;
        public float sfx = 0.85f;
        public float motori = 0.55f;
        public float ambiente = 0.30f;
        public float sirene = 0.50f;
        public float ui = 0.65f;
        public float radio = 0.6f;
    }

    [Serializable]
    class AudioClipMapping
    {
        public string id;
        public string risorsa;
    }

    [Serializable]
    class AudioConfig
    {
        public AudioVolumes volumi = new AudioVolumes();
        public List<AudioClipMapping> clip = new List<AudioClipMapping>();
    }

    /// <summary>
    /// Sistema audio modulare di Salento Stories (data-driven da Resources/Salento/audio.json):
    /// pool 3D anti-corruzione (20 sorgenti), loop procedurali privi di click/pop con integrazione di fase,
    /// urto metallico con cooldown, passi legati al movimento reale a terra, motore con fade/marce,
    /// pioggia/tuoni e ambiente cicale/mare sincronizzato con SalentoAtmosphere.
    /// </summary>
    public class SalentoAudio : MonoBehaviour
    {
        public static SalentoAudio Instance { get; private set; }

        const int SampleRate = 22050;
        const int SfxPoolSize = 20;

        AudioVolumes m_vol = new AudioVolumes();
        readonly Dictionary<string, string> m_overrides = new Dictionary<string, string>();
        readonly Dictionary<string, AudioClip> m_clips = new Dictionary<string, AudioClip>();

        AudioSource[] m_pool;
        float[] m_poolStartedAt;
        AudioSource m_uiSource;
        AudioSource m_engineSource;
        AudioSource m_skidSource;
        AudioSource m_ambientSource;

        bool m_initialized;
        float m_stepTimer;
        Vector3 m_lastPedPos;
        bool m_hasLastPedPos;
        GameObject m_lastCraft;
        float m_hornCooldown;
        float m_lastCrashAt = -10f;
        float m_lastScoppiettoAt = -10f;
        float m_lastBottoAt = -10f;
        float m_nextAmbientCheck;
        bool m_nearSea;
        AudioClip m_desiredAmbient;

        public static float RadioVolume => Instance != null ? Instance.m_vol.master * Instance.m_vol.radio * Opzioni.Radio : 0.5f;
        public static float SirenVolume => Instance != null ? Instance.m_vol.master * Instance.m_vol.sirene * Opzioni.Effetti : 0.4f;
        public static float AmbienteVolume => Instance != null ? Instance.m_vol.master * Instance.m_vol.ambiente * Opzioni.Ambiente : 0.5f;
        public static float SfxVolume => Instance != null ? Instance.m_vol.master * Instance.m_vol.sfx * Opzioni.Effetti : 0.7f;
        static float MotoriVolume => Instance.m_vol.master * Instance.m_vol.motori * Opzioni.Effetti;
        static float UiVolume => Instance.m_vol.master * Instance.m_vol.ui * Opzioni.Effetti;

        void Awake() => EnsureInitialized();

        public void EnsureInitialized()
        {
            if (m_initialized) return;
            if (Instance != null && Instance != this) { SalentoWorld.SafeDestroy(this); return; }
            m_initialized = true;
            Instance = this;
            LoadConfig();
            BuildSources();
            WarmClips();
            Opzioni.Applica();
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        void LoadConfig()
        {
            var ta = Resources.Load<TextAsset>("Salento/audio");
            if (ta == null) return;
            try
            {
                var cfg = JsonUtility.FromJson<AudioConfig>(ta.text);
                if (cfg != null)
                {
                    if (cfg.volumi != null) m_vol = cfg.volumi;
                    if (cfg.clip != null)
                        for (int i = 0; i < cfg.clip.Count; i++)
                            if (!string.IsNullOrEmpty(cfg.clip[i].id) && !string.IsNullOrEmpty(cfg.clip[i].risorsa))
                                m_overrides[cfg.clip[i].id] = cfg.clip[i].risorsa;
                }
            }
            catch (Exception e)
            {
                Debug.LogWarning("[Salento] Errore lettura audio.json: " + e.Message);
            }
        }

        void BuildSources()
        {
            m_pool = new AudioSource[SfxPoolSize];
            m_poolStartedAt = new float[SfxPoolSize];
            for (int i = 0; i < SfxPoolSize; i++)
            {
                var go = new GameObject("Sfx_" + i);
                go.transform.SetParent(transform, false);
                var s = go.AddComponent<AudioSource>();
                s.spatialBlend = 0.85f;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = 5f;
                s.maxDistance = 95f;
                s.playOnAwake = false;
                m_pool[i] = s;
            }

            m_uiSource = CreateLoopSource("Audio_UI", 0f, false);
            m_uiSource.ignoreListenerPause = true;      // i menu si sentono anche in pausa
            m_engineSource = CreateLoopSource("Audio_Motore", 0f, true);
            m_skidSource = CreateLoopSource("Audio_Gomme", 0f, true);
            m_ambientSource = CreateLoopSource("Audio_Ambiente", 0f, true);
            m_skidSource.volume = 0f;      // partono da zero e salgono da sole: la prima volta non devono scattare a volume pieno
            m_ambientSource.volume = 0f;
        }

        AudioSource CreateLoopSource(string name, float spatial, bool loop)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            var s = go.AddComponent<AudioSource>();
            s.spatialBlend = spatial;
            s.loop = loop;
            s.playOnAwake = false;
            return s;
        }

        void WarmClips()
        {
            Register("pistol",   () => SynthShot(0.16f, 220f, 55f, 0.85f, 18f));
            Register("shotgun",  () => SynthShot(0.32f, 150f, 38f, 1.00f, 9f));
            Register("smg",      () => SynthShot(0.09f, 280f, 80f, 0.65f, 26f));
            Register("rifle",    () => SynthShot(0.28f, 180f, 45f, 0.95f, 11f));
            Register("cannone",  () => SynthShot(0.24f, 125f, 34f, 1.00f, 15f));
            Register("punch",    () => SynthThud(0.11f, 130f, 42f, 0.75f));
            Register("bat",      () => SynthThud(0.15f, 190f, 65f, 0.85f));
            Register("hit",      () => SynthTone(0.055f, 1350f, 980f, 0.35f));
            Register("hit_kill", () => SynthTone(0.11f, 920f, 1480f, 0.45f));
            Register("door",     () => SynthThud(0.14f, 110f, 48f, 0.60f));
            Register("horn",     () => SynthHorn(0.38f, 410f, 515f));
            Register("horn_trombe",  () => SynthTrombe(0.10f, 1.6f, (523.3f, 659.3f, 5)));
            Register("horn_camion",  () => SynthTrombe(0.30f, 3.0f, (155.6f, 207.7f, 3)));
            // sei ottavi e una nota lunga, a tempo di tamburello
            Register("horn_pizzica", () => SynthTrombe(0.115f, 1.4f, (440f, 880f, 1), (440f, 880f, 1), (493.9f, 987.8f, 1), (523.3f, 1046.5f, 1), (493.9f, 987.8f, 1), (440f, 880f, 1), (329.6f, 659.3f, 3)));
            Register("crash",    () => SynthCrash(0.42f));
            Register("glass",    () => SynthGlass(0.34f));
            Register("footstep", () => SynthThud(0.06f, 160f, 70f, 0.32f));
            Register("carta",    () => SynthCarta(0.13f, 0.30f, 0f));
            Register("cala",     () => SynthCarta(0.16f, 0.26f, 0.55f));
            Register("sfiora",   () => SynthCarta(0.045f, 0.12f, 0f));
            Register("mazzo",    () => SynthMazzo());
            Register("versa",    () => SynthVersa(0.8f));
            Register("sorsi",    () => SynthSorsi(4));
            Register("tocco",    () => SynthTocco(0.32f));
            Register("posa",     () => SynthTocco(0.55f));
            Register("tonfo",    () => SynthThud(0.24f, 105f, 40f, 0.9f));
            Register("gesso",    () => SynthGesso(0.8f));
            Register("russa",    () => SynthRussa(2));
            Register("leva",     () => SynthLeva());
            Register("rullo",    () => SynthThud(0.09f, 240f, 90f, 0.55f));
            Register("monete",   () => SynthMonete(0.7f, 7));
            Register("jackpot",  () => SynthMonete(3.0f, 60));
            Register("galoppo",  () => SynthGaloppoLoop(2.0f));
            Register("campana",  () => SynthCampana());
            Register("squillo",  () => SynthSquillo());
            Register("vibra",    () => SynthVibra());
            Register("linea",    () => SynthLinea());
            Register("ui_ok",    () => SynthChime(0.26f, 523.25f, 659.25f, 783.99f));
            Register("engine",   () => SynthEngineLoop(1.0f));
            Register("skid",     () => SynthSkidLoop(1.0f));
            Register("cicadas",  () => SynthCicadasLoop(2.5f));
            Register("sea",      () => SynthSeaLoop(3.5f));
            Register("rain",     () => SynthRainLoop(2.8f));
            Register("fontana",  () => SynthFontanaLoop(3.2f));
            Register("thunder",  () => SynthThunder(1.8f));
            Register("botto",    () => SynthBotto(1.7f));
            Register("crepitio", () => SynthCrepitio(0.9f));
            Register("siren",    () => SynthItalianSirenLoop(1.2f));
            Register("jet",      () => SynthJetLoop(1.6f));
            Register("allarme",  () => SynthAllarmeLoop(4f));

            m_engineSource.clip = GetClip("engine");
            m_skidSource.clip = GetClip("skid");
            m_desiredAmbient = GetClip("cicadas");
            m_ambientSource.clip = m_desiredAmbient;
        }

        void Register(string id, Func<AudioClip> synth)
        {
            AudioClip custom = null;
            string defaultPath = "Salento/Audio/" + id;
            if (m_overrides.TryGetValue(id, out string res))
            {
                custom = Resources.Load<AudioClip>(res);
                if (custom == null && res != defaultPath)
                    custom = Resources.Load<AudioClip>(defaultPath);
            }
            else
            {
                custom = Resources.Load<AudioClip>(defaultPath);
            }
            m_clips[id] = custom != null ? custom : synth();
        }

        public static AudioClip GetClip(string id)
        {
            if (Instance == null || string.IsNullOrEmpty(id)) return null;
            return Instance.m_clips.TryGetValue(id, out var c) ? c : null;
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || ped == null || AudioListener.pause) return;

            UpdateEngineAndSkid(ped);
            UpdateFootsteps(ped);
            UpdateAmbient(world, ped);

            // Clacson con tasto H solo se il mezzo non è un relitto
            if (!PlayerController.UiOpen && ped.IsInVehicle && !ped.CurrentVehicle.IsWrecked
                && Comandi.Giu(KeyCode.H) && Time.time >= m_hornCooldown)
            {
                string suono = ped.CurrentVehicle.Clacson ?? "horn";
                m_hornCooldown = Time.time + (GetClip(suono) != null ? GetClip(suono).length + 0.07f : 0.45f);
                PlayHorn(ped.CurrentVehicle.transform.position, suono);
            }
        }

        void UpdateEngineAndSkid(Ped ped)
        {
            float uiDuck = PlayerController.UiOpen && !PlayerController.Seduto ? 0.25f : 1f;
            var boat = ped.CurrentBoat;
            var car = ped.CurrentVehicle;
            var jet = ped.CurrentPlane;
            GameObject curCraft = jet != null ? jet.gameObject : boat != null ? boat.gameObject : (car != null && !car.IsWrecked ? car.gameObject : null);

            if (curCraft != m_lastCraft)
            {
                m_lastCraft = curCraft;
                if (curCraft != null)
                {
                    var suono = GetClip(jet != null ? "jet" : "engine");
                    if (m_engineSource.clip != suono) { m_engineSource.Stop(); m_engineSource.clip = suono; }
                    m_engineSource.volume = 0f;
                    m_engineSource.pitch = 0.85f;
                }
            }

            if (jet != null)
            {
                if (!m_engineSource.isPlaying) m_engineSource.Play();
                FadeOutSkid();
                m_engineSource.pitch = Mathf.Lerp(m_engineSource.pitch, Mathf.Lerp(0.62f, 1.35f, jet.Motore) + jet.Speed * 0.0012f, Time.deltaTime * 2.5f);
                m_engineSource.volume = Mathf.Lerp(m_engineSource.volume, MotoriVolume * Mathf.Lerp(0.35f, 0.85f, jet.Motore) * uiDuck, Time.deltaTime * 3f);
                return;
            }

            if (boat != null)
            {
                if (!m_engineSource.isPlaying) m_engineSource.Play();
                FadeOutSkid();
                float absB = Mathf.Abs(boat.Speed);
                float rpmB = Mathf.Clamp01(0.20f + Mathf.Abs(boat.throttle) * 0.45f + absB / 28f * 0.40f);
                float baseB = boat.Kind == "motoscafo" ? 1.15f : 0.78f;
                m_engineSource.pitch = Mathf.Lerp(m_engineSource.pitch, baseB * Mathf.Lerp(0.75f, 1.75f, rpmB), Time.deltaTime * 6f);
                m_engineSource.volume = Mathf.Lerp(m_engineSource.volume, MotoriVolume * Mathf.Lerp(0.26f, 0.68f, rpmB) * uiDuck, Time.deltaTime * 6f);
                return;
            }

            if (car == null || car.IsWrecked)
            {
                // Fade morbido all'uscita dal veicolo (zero click!)
                if (m_engineSource.isPlaying)
                {
                    m_engineSource.volume = Mathf.MoveTowards(m_engineSource.volume, 0f, Time.deltaTime * 4.5f);
                    if (m_engineSource.volume <= 0.005f) m_engineSource.Stop();
                }
                FadeOutSkid();
                return;
            }

            if (!m_engineSource.isPlaying) m_engineSource.Play();

            string kind = VehicleCatalog.GetKind(car.Model);
            float basePitch = kind == "moto" ? 1.45f
                            : kind == "ape" ? 1.25f
                            : kind == "camion" || kind == "bus" || kind == "trattore" ? 0.68f
                            : kind == "furgone" ? 0.85f
                            : 1.0f;

            float absSpeed = Mathf.Abs(car.Speed);
            float throttle = Mathf.Abs(car.accelerator);
            // 5 marce progressivamente distanziate in avanti, marcia unica in retromarcia
            float gearPhase;
            if (car.Speed < -0.5f)
                gearPhase = Mathf.Clamp01(absSpeed / 11f);
            else if (absSpeed < 9f) gearPhase = absSpeed / 9f;
            else if (absSpeed < 18f) gearPhase = 0.25f + (absSpeed - 9f) / 9f * 0.75f;
            else if (absSpeed < 28f) gearPhase = 0.30f + (absSpeed - 18f) / 10f * 0.70f;
            else if (absSpeed < 40f) gearPhase = 0.35f + (absSpeed - 28f) / 12f * 0.65f;
            else gearPhase = Mathf.Clamp01(0.45f + (absSpeed - 40f) / 18f * 0.55f);

            float rpm = Mathf.Clamp01(0.18f + gearPhase * 0.52f + throttle * 0.32f + Mathf.Clamp01(absSpeed / 50f) * 0.18f);
            m_engineSource.pitch = Mathf.Lerp(m_engineSource.pitch, basePitch * Mathf.Lerp(0.72f, 1.82f, rpm), Time.deltaTime * 8f);
            float targetVol = MotoriVolume * Mathf.Lerp(0.26f, 0.70f, rpm) * uiDuck;
            m_engineSource.volume = Mathf.Lerp(m_engineSource.volume, targetVol, Time.deltaTime * 8f);

            bool skidding = !PlayerController.UiOpen && car.Stride;
            if (skidding)
            {
                if (!m_skidSource.isPlaying) m_skidSource.Play();
                m_skidSource.volume = Mathf.Lerp(m_skidSource.volume, SfxVolume * 0.34f, Time.deltaTime * 10f);
                m_skidSource.pitch = Mathf.Lerp(0.9f, 1.15f, Mathf.Clamp01(absSpeed / 28f));
            }
            else
            {
                FadeOutSkid();
            }
        }

        void FadeOutSkid()
        {
            if (!m_skidSource.isPlaying) return;
            m_skidSource.volume = Mathf.MoveTowards(m_skidSource.volume, 0f, Time.deltaTime * 4f);
            if (m_skidSource.volume <= 0.005f) m_skidSource.Stop();
        }

        void UpdateFootsteps(Ped ped)
        {
            Vector3 curPos = ped.transform.position;
            if (!m_hasLastPedPos) { m_lastPedPos = curPos; m_hasLastPedPos = true; return; }
            float dt = Mathf.Max(0.0001f, Time.deltaTime);
            float horizSpeed = new Vector2(curPos.x - m_lastPedPos.x, curPos.z - m_lastPedPos.z).magnitude / dt;
            m_lastPedPos = curPos;

            if (ped.IsDead || ped.IsInCraft || ped.IsSwimming || PlayerController.UiOpen) return;
            var cc = ped.GetComponent<CharacterController>();
            bool grounded = cc == null || cc.isGrounded;
            // Passi solo quando tocca davvero terra e si sposta realmente (mai a mezz'aria o spingendo un muro!)
            if (!grounded || horizSpeed < 0.65f || ped.Movement.sqrMagnitude < 0.02f)
            {
                m_stepTimer = Mathf.Max(m_stepTimer, 0.14f);
                return;
            }

            m_stepTimer -= Time.deltaTime;
            if (m_stepTimer <= 0f)
            {
                bool running = ped.IsRunOn && !ped.IsCrouching && horizSpeed > 3.5f;
                m_stepTimer = running ? 0.31f : (ped.IsCrouching ? 0.58f : 0.46f);
                Play3D("footstep", curPos, running ? 0.36f : 0.22f, UnityEngine.Random.Range(0.92f, 1.10f));
            }
        }

        void UpdateAmbient(SalentoWorld world, Ped ped)
        {
            var atmo = SalentoAtmosphere.Instance;
            bool storming = atmo != null && atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo;

            if (Time.time >= m_nextAmbientCheck)
            {
                m_nextAmbientCheck = Time.time + 2.5f;
                Vector3 p = ped.transform.position;
                m_nearSea = !world.IsOnLand(p)
                         || !world.IsOnLand(p + new Vector3(90f, 0, 0))
                         || !world.IsOnLand(p + new Vector3(-90f, 0, 0))
                         || !world.IsOnLand(p + new Vector3(0, 0, 90f))
                         || !world.IsOnLand(p + new Vector3(0, 0, -90f))
                         || !world.IsOnLand(p + new Vector3(65f, 0, 65f))
                         || !world.IsOnLand(p + new Vector3(-65f, 0, 65f))
                         || !world.IsOnLand(p + new Vector3(65f, 0, -65f))
                         || !world.IsOnLand(p + new Vector3(-65f, 0, -65f));
            }

            // Sotto temporale suona la pioggia (mai le cicale estive sotto il diluvio!)
            m_desiredAmbient = GetClip(storming ? "rain" : (m_nearSea ? "sea" : "cicadas"));

            // Cambio clip con fade morbido (zero taglio secco)
            if (m_desiredAmbient != null && m_ambientSource.clip != m_desiredAmbient)
            {
                m_ambientSource.volume = Mathf.MoveTowards(m_ambientSource.volume, 0f, Time.deltaTime * 1.4f);
                if (m_ambientSource.volume <= 0.005f)
                {
                    m_ambientSource.clip = m_desiredAmbient;
                    m_ambientSource.Play();
                }
                return;
            }

            if (!m_ambientSource.isPlaying && m_ambientSource.clip != null) m_ambientSource.Play();

            // Notte letta dall'orologio di SalentoAtmosphere (non da sun.intensity, che cala nei monumenti a mezzogiorno!)
            bool night = atmo != null
                ? (atmo.CurrentHour >= 20 || atmo.CurrentHour < 6)
                : (RenderSettings.sun != null && RenderSettings.sun.intensity < 0.35f);
            float mult = storming ? 0.90f : (m_nearSea ? 0.82f : (night ? 0.22f : 0.55f));
            if (ped.IsInVehicle) mult *= 0.45f;
            if (atmo != null && atmo.IsIndoors) mult *= 0.35f;
            m_ambientSource.volume = Mathf.Lerp(m_ambientSource.volume, AmbienteVolume * mult, Time.deltaTime * 2f);
        }

        // ------------------------------------------------------------------ API pubbliche

        public static void PlayShot(int weaponId, Vector3 pos)
        {
            if (Instance == null) return;
            string id = weaponId switch
            {
                0 => "punch",
                336 => "bat",
                350 => "shotgun",
                352 => "smg",
                357 => "rifle",
                Weapons.Cannone => "cannone",
                _ => "pistol"
            };
            float vol = weaponId == 0 || weaponId == 336 ? 0.65f : 0.90f;
            Instance.Play3D(id, pos, vol, UnityEngine.Random.Range(0.94f, 1.07f));
        }

        public static void PlayHit(bool kill)
        {
            if (Instance == null) return;
            var clip = GetClip(kill ? "hit_kill" : "hit");
            if (clip != null)
                Instance.m_uiSource.PlayOneShot(clip, UiVolume * (kill ? 0.75f : 0.50f));
        }

        public static void PlayDoor(Vector3 pos)
        {
            Instance?.Play3D("door", pos, 0.55f, UnityEngine.Random.Range(0.95f, 1.05f));
        }

        /// <summary>Vetro che si crepa (piano) o va in frantumi (forte).</summary>
        public static void PlayGlass(Vector3 pos, float volume = 0.8f)
        {
            Instance?.Play3D("glass", pos, Mathf.Clamp01(volume), UnityEngine.Random.Range(0.90f, 1.14f));
        }

        public static void PlayHorn(Vector3 pos, string suono = "horn")
        {
            Instance?.Play3D(suono, pos, 0.72f, suono == "horn" ? UnityEngine.Random.Range(0.96f, 1.04f) : 1f);
        }

        public static void PlayCrash(Vector3 pos, float intensity01)
        {
            if (Instance == null) return;
            // Cooldown anti-spam su sfregamenti continui contro i muri
            if (Time.time - Instance.m_lastCrashAt < 0.28f) return;
            Instance.m_lastCrashAt = Time.time;
            Instance.Play3D("crash", pos, Mathf.Clamp(intensity01, 0.22f, 0.95f), UnityEngine.Random.Range(0.86f, 1.12f));
        }

        public static void PlayThunder(float vol = 0.65f)
        {
            if (Instance == null) return;
            var clip = GetClip("thunder");
            if (clip != null)
                Instance.m_uiSource.PlayOneShot(clip, AmbienteVolume * Mathf.Clamp01(vol) * 2.2f);
        }

        /// <summary>Botto di un'auto che esplode: doppietta molto bassa + lamiere.</summary>
        public static void PlayExplosion(Vector3 pos)
        {
            if (Instance == null) return;
            Instance.Play3D("shotgun", pos, 1f, 0.42f);
            Instance.Play3D("crash", pos, 0.95f, 0.7f);
        }

        /// <summary>Colpo di cannone che scoppia: da lontano non si sente, e allora non occupa una voce.</summary>
        public static void PlayScoppietto(Vector3 pos)
        {
            if (Instance == null || Ped.Instance == null || Time.time - Instance.m_lastScoppiettoAt < 0.07f) return;
            if ((pos - Ped.Instance.transform.position).sqrMagnitude > 95f * 95f) return;
            Instance.m_lastScoppiettoAt = Time.time;
            Instance.Play3D("shotgun", pos, 0.8f, UnityEngine.Random.Range(0.55f, 0.66f));
        }

        /// <summary>Un fuoco d'artificio che scoppia lontano. Le voci in 3D tacciono a 95 m: il botto si mette a 30 m da chi gioca, dalla parte
        /// giusta. Più piano al chiuso e mentre qualcuno parla in una scena.</summary>
        public static void PlayFuoco(Vector3 pos, float volume, bool crepita)
        {
            if (Instance == null || Ped.Instance == null) return;
            if (!crepita && Time.time - Instance.m_lastBottoAt < 0.09f) return;      // nel gran finale non occupano tutte le voci
            if (!crepita) Instance.m_lastBottoAt = Time.time;
            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null && cielo.IsIndoors) volume *= 0.35f;
            if (PlayerController.CutsceneActive) volume *= 0.45f;
            Vector3 o = Ped.Instance.transform.position;
            Instance.Play3D(crepita ? "crepitio" : "botto", o + (pos - o).normalized * 30f, volume, UnityEngine.Random.Range(0.86f, 1.12f));
        }

        public static void PlayUi(string id = "ui_ok")
        {
            if (Instance == null) return;
            var clip = GetClip(id);
            if (clip != null)
                Instance.m_uiSource.PlayOneShot(clip, UiVolume * 0.7f);
        }

        /// <summary>Un assaggio del volume appena scelto nelle opzioni: il gioco è in pausa e il resto tace.</summary>
        public static void Assaggio(Opzioni.Voce volume)
        {
            if (Instance == null) return;
            var clip = GetClip(volume == Opzioni.Voce.Effetti ? "horn" : volume == Opzioni.Voce.Ambiente ? "cicadas" : "ui_ok");
            if (clip == null) return;
            Instance.m_uiSource.Stop();      // tenendo premuto non si ammucchiano
            Instance.m_uiSource.PlayOneShot(clip, volume == Opzioni.Voce.Radio ? RadioVolume : volume == Opzioni.Voce.Ambiente ? AmbienteVolume : volume == Opzioni.Voce.Effetti ? SfxVolume * 0.72f : UiVolume);
        }

        void Play3D(string id, Vector3 pos, float volume, float pitch)
        {
            if (!m_clips.TryGetValue(id, out var clip) || clip == null) return;

            // Sceglie una sorgente LIBERA (mai mutare pitch/posizione di una sorgente già in riproduzione!)
            int chosen = -1;
            float oldestTime = float.MaxValue;
            int oldestIdx = 0;
            for (int i = 0; i < m_pool.Length; i++)
            {
                if (!m_pool[i].isPlaying) { chosen = i; break; }
                if (m_poolStartedAt[i] < oldestTime) { oldestTime = m_poolStartedAt[i]; oldestIdx = i; }
            }
            if (chosen < 0)
            {
                chosen = oldestIdx;
                m_pool[chosen].Stop();
            }

            var src = m_pool[chosen];
            m_poolStartedAt[chosen] = Time.time;

            // I suoni del giocatore stesso (passi, spari, clacson) restano centrati anche con camera in 3ª persona
            var player = Ped.Instance;
            bool isPlayerSound = player != null && (pos - player.transform.position).sqrMagnitude < 9f;
            src.spatialBlend = isPlayerSound ? 0.28f : 0.85f;
            src.transform.position = pos;
            src.pitch = pitch;
            src.clip = clip;
            src.volume = Mathf.Clamp01(volume * SfxVolume);
            src.Play();
        }

        // ------------------------------------------------------------------ Sintesi procedurale pulita (zero click/pop)

        static AudioClip MakeClip(string name, float[] samples)
        {
            var clip = AudioClip.Create(name, samples.Length, 1, SampleRate, false);
            clip.SetData(samples, 0);
            return clip;
        }

        /// <summary>Sfuma la coda sulla testa del buffer per un loop perfettamente continuo senza scatti.</summary>
        static void CrossfadeLoop(float[] data, int fadeSamples)
        {
            int n = data.Length;
            int f = Mathf.Clamp(fadeSamples, 8, n / 4);
            for (int i = 0; i < f; i++)
            {
                float t = (float)i / f;
                int tailIdx = n - f + i;
                data[i] = data[i] * t + data[tailIdx] * (1f - t);
            }
        }

        static AudioClip SynthShot(float dur, float fStart, float fEnd, float noiseAmt, float decay)
        {
            int n = Mathf.Max(64, Mathf.RoundToInt(dur * SampleRate));
            var data = new float[n];
            var rng = new System.Random(n * 31 + Mathf.RoundToInt(fStart));
            float phase = 0f, lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float u = (float)i / n;
                float env = Mathf.Exp(-t * decay);
                float freq = Mathf.Lerp(fStart, fEnd, u);
                phase += 2f * Mathf.PI * freq / SampleRate;
                float rawNoise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.45f + rawNoise * 0.55f;
                float body = Mathf.Sin(phase) * (1f - u * 0.7f);
                data[i] = Mathf.Clamp((lp * noiseAmt + body * 0.55f) * env, -1f, 1f);
            }
            return MakeClip("shot", data);
        }

        static AudioClip SynthGlass(float dur)
        {
            // Vetro in frantumi: schiocco secco + tintinnii acuti che si spengono
            int n = Mathf.Max(128, Mathf.RoundToInt(dur * SampleRate));
            var data = new float[n];
            var rng = new System.Random(4242);
            float lp = 0f, p1 = 0f, p2 = 0f, p3 = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.55f + noise * 0.45f;
                float hi = noise - lp;
                p1 += 2f * Mathf.PI * 3150f / SampleRate;
                p2 += 2f * Mathf.PI * 4730f / SampleRate;
                p3 += 2f * Mathf.PI * 6210f / SampleRate;
                float sparkle = rng.NextDouble() < 0.012 ? 1f : 0f;   // singole schegge che cadono
                float s = hi * 0.85f * Mathf.Exp(-t * 26f)
                        + (Mathf.Sin(p1) * 0.22f + Mathf.Sin(p2) * 0.18f + Mathf.Sin(p3) * 0.12f) * Mathf.Exp(-t * 11f)
                        + hi * sparkle * 0.6f * Mathf.Exp(-t * 5f);
                data[i] = Mathf.Clamp(s * 0.9f, -1f, 1f);
            }
            return MakeClip("glass", data);
        }

        static AudioClip SynthCrash(float dur)
        {
            // Urto metallico automobilistico: colpo basso + risonanza lamiera inarmonica + sfrigolio vetri/detriti
            int n = Mathf.Max(128, Mathf.RoundToInt(dur * SampleRate));
            var data = new float[n];
            var rng = new System.Random(777);
            float p1 = 0f, p2 = 0f, p3 = 0f, lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float u = (float)i / n;
                float punchEnv = Mathf.Exp(-t * 14f);
                float metalEnv = Mathf.Exp(-t * 8.5f);
                float debrisEnv = Mathf.Exp(-t * 6.0f);
                p1 += 2f * Mathf.PI * Mathf.Lerp(95f, 36f, u) / SampleRate;
                p2 += 2f * Mathf.PI * 317f / SampleRate;
                p3 += 2f * Mathf.PI * 541f / SampleRate;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.65f + noise * 0.35f;
                float hi = noise - lp;
                float s = Mathf.Sin(p1) * 0.65f * punchEnv
                        + (Mathf.Sin(p2) * 0.28f + Mathf.Sin(p3) * 0.22f) * metalEnv
                        + (lp * 0.55f + hi * 0.42f) * debrisEnv;
                data[i] = Mathf.Clamp(s * 0.95f, -1f, 1f);
            }
            return MakeClip("crash", data);
        }

        /// <summary>Una carta che scivola sul panno (fruscio che si spegne) e, con 'colpo', il dito che la batte sul tavolo.</summary>
        static AudioClip SynthCarta(float dur, float gain, float colpo)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(n * 31);
            float basso = 0f, prima = 0f, fase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n, r = (float)(rng.NextDouble() * 2.0 - 1.0);
                basso += (r - basso) * Mathf.Lerp(0.55f, 0.22f, u);
                float fruscio = (basso - prima) * 1.6f * Mathf.Min(1f, u * 14f) * Mathf.Pow(1f - u, 1.6f);
                prima = basso;
                fase += 2f * Mathf.PI * Mathf.Lerp(230f, 120f, u) / SampleRate;
                data[i] = Mathf.Clamp(fruscio * gain * 2f + Mathf.Sin(fase) * colpo * Mathf.Exp(-u * 16f), -1f, 1f);
            }
            return MakeClip("carta", data);
        }

        /// <summary>Il mazzo mescolato: due volte le carte che si infilano una nell'altra, sempre più in fretta.</summary>
        /// <summary>La leva della slot: la molla che si carica a scatti, poi il fermo.</summary>
        static AudioClip SynthLeva()
        {
            int n = Mathf.RoundToInt(0.34f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(77);
            for (int k = 0; k < 6; k++)
            {
                bool fermo = k == 5;
                int da = Mathf.RoundToInt((fermo ? 0.25f : 0.02f + k * 0.042f) * SampleRate), lungo = Mathf.RoundToInt((fermo ? 0.08f : 0.016f) * SampleRate);
                float fase = 0f;
                for (int i = 0; i < lungo && da + i < n; i++)
                {
                    float env = Mathf.Exp(-6f * i / lungo);
                    fase += 2f * Mathf.PI * (fermo ? 170f : 900f + k * 60f) / SampleRate;
                    data[da + i] += (Mathf.Sin(fase) * 0.5f + (float)(rng.NextDouble() - 0.5)) * env * (fermo ? 0.7f : 0.25f);
                }
            }
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(data[i], -1f, 1f);
            return MakeClip("leva", data);
        }

        /// <summary>Monete che cadono nella vaschetta: tanti tintinnii corti, ognuno con la sua nota.</summary>
        static AudioClip SynthMonete(float dura, int quante)
        {
            int n = Mathf.RoundToInt(dura * SampleRate), lungo = Mathf.RoundToInt(0.16f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(quante);
            for (int k = 0; k < quante; k++)
            {
                int da = Mathf.RoundToInt((k + (float)rng.NextDouble() * 0.7f) / quante * (n - lungo));
                float nota = 2300f + (float)rng.NextDouble() * 1900f, forte = 0.10f + (float)rng.NextDouble() * 0.12f;
                for (int i = 0; i < lungo && da + i < n; i++)
                {
                    float t = (float)i / SampleRate;
                    data[da + i] += forte * (Mathf.Sin(2f * Mathf.PI * nota * t) * Mathf.Exp(-34f * t) + 0.6f * Mathf.Sin(2f * Mathf.PI * nota * 1.51f * t) * Mathf.Exp(-55f * t));
                }
            }
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(data[i], -1f, 1f);
            return MakeClip("monete", data);
        }

        static AudioClip SynthMazzo()
        {
            int n = Mathf.RoundToInt(0.95f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(404);
            for (int giro = 0; giro < 2; giro++)
            {
                float t = giro * 0.5f;
                for (int k = 0; k < 22; k++)
                {
                    int da = Mathf.RoundToInt(t * SampleRate), lungo = Mathf.RoundToInt(0.012f * SampleRate);
                    float forte = 0.16f + (float)rng.NextDouble() * 0.12f, prima = 0f;
                    for (int i = 0; i < lungo && da + i < n; i++)
                    {
                        float r = (float)(rng.NextDouble() * 2.0 - 1.0);
                        data[da + i] += (r - prima) * forte * Mathf.Exp(-6f * i / lungo);
                        prima = r;
                    }
                    t += Mathf.Lerp(0.024f, 0.011f, k / 21f);
                }
            }
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(data[i], -1f, 1f);
            return MakeClip("mazzo", data);
        }

        /// <summary>Il vino che scende nel bicchiere: gorgoglio che sale di tono mentre si riempie.</summary>
        static AudioClip SynthVersa(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(311);
            float lp = 0f, y1 = 0f, y2 = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n, r = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += (r - lp) * 0.35f;
                // il bicchiere che risuona: la colonna d'aria si accorcia
                float w = 2f * Mathf.PI * Mathf.Lerp(620f, 1500f, u * u) / SampleRate, q = 0.985f;
                float y = lp * 0.05f + 2f * q * Mathf.Cos(w) * y1 - q * q * y2;
                y2 = y1; y1 = y;
                float bolle = 0.65f + 0.35f * Mathf.Sin(i * 2f * Mathf.PI * (17f + 6f * Mathf.Sin(u * 9f)) / SampleRate);
                data[i] = Mathf.Clamp((y * 0.4f + (r - lp) * 0.03f) * bolle * Mathf.Min(1f, u * 18f) * Mathf.Min(1f, (1f - u) * 9f), -1f, 1f);
            }
            return MakeClip("versa", data);
        }

        /// <summary>Qualche sorso e un sospiro.</summary>
        static AudioClip SynthSorsi(int quanti)
        {
            int n = Mathf.RoundToInt((quanti * 0.27f + 0.45f) * SampleRate);
            var data = new float[n];
            var rng = new System.Random(97);
            for (int k = 0; k < quanti; k++)
            {
                int da = Mathf.RoundToInt((0.03f + k * 0.27f) * SampleRate), lungo = Mathf.RoundToInt(0.12f * SampleRate);
                float fase = 0f;
                for (int i = 0; i < lungo; i++)
                {
                    float u = (float)i / lungo;
                    fase += 2f * Mathf.PI * (150f + 210f * u * u + k * 12f) / SampleRate;
                    data[da + i] += Mathf.Sin(fase) * Mathf.Sin(u * Mathf.PI) * (1f - u * 0.5f) * 0.42f;
                }
            }
            float lp = 0f, lp2 = 0f;
            for (int i = Mathf.RoundToInt(quanti * 0.27f * SampleRate); i < n; i++)
            {
                float u = (i - quanti * 0.27f * SampleRate) / (0.45f * SampleRate), r = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += (r - lp) * 0.22f; lp2 += (lp - lp2) * 0.05f;
                data[i] += (lp - lp2) * Mathf.Sin(Mathf.Clamp01(u) * Mathf.PI) * 0.28f;
            }
            return MakeClip("sorsi", data);
        }

        /// <summary>Il bicchiere appoggiato sul legno: un colpo sordo e un filo di vetro.</summary>
        static AudioClip SynthTocco(float gain)
        {
            int n = Mathf.RoundToInt(0.16f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(51);
            float fase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate, u = (float)i / n;
                fase += 2f * Mathf.PI * Mathf.Lerp(260f, 150f, u) / SampleRate;
                data[i] = Mathf.Clamp((Mathf.Sin(fase) * Mathf.Exp(-t * 60f) + (float)(rng.NextDouble() * 2.0 - 1.0) * 0.35f * Mathf.Exp(-t * 240f)
                    + (Mathf.Sin(t * 2f * Mathf.PI * 2850f) * 0.10f + Mathf.Sin(t * 2f * Mathf.PI * 4310f) * 0.06f) * Mathf.Exp(-t * 34f)) * gain, -1f, 1f);
            }
            return MakeClip("tocco", data);
        }

        /// <summary>Il gesso sulla lavagna: qualche tratto svelto.</summary>
        static AudioClip SynthGesso(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(23);
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate, tratto = t * 6.5f % 1f, r = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += (r - lp) * 0.45f;
                float forza = tratto < 0.62f ? Mathf.Sin(tratto / 0.62f * Mathf.PI) : 0f;
                data[i] = (r - lp) * forza * 0.16f * (1f + 0.5f * Mathf.Sin(t * 2f * Mathf.PI * 95f)) + (tratto < 0.03f ? r * 0.18f : 0f);
            }
            return MakeClip("gesso", data);
        }

        /// <summary>Chi dorme sul tavolo: il respiro che gratta entrando e soffia uscendo.</summary>
        static AudioClip SynthRussa(int volte)
        {
            const float Giro = 2.4f;
            int n = Mathf.RoundToInt(volte * Giro * SampleRate);
            var data = new float[n];
            var rng = new System.Random(140);
            float lp = 0f, fase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate % Giro, r = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp += (r - lp) * 0.12f;
                if (t < 1.1f)
                {
                    float u = t / 1.1f;
                    fase += (34f + 16f * u) / SampleRate;
                    float palato = Mathf.Pow(1f - fase % 1f, 3f);      // il palato che sbatte
                    data[i] = (palato * 0.55f - 0.14f + lp * palato * 1.4f) * Mathf.Sin(u * Mathf.PI) * 0.5f;
                }
                else if (t > 1.3f && t < 2.2f) data[i] = lp * Mathf.Sin((t - 1.3f) / 0.9f * Mathf.PI) * 0.34f;
            }
            return MakeClip("russa", data);
        }

        static AudioClip SynthThud(float dur, float fStart, float fEnd, float gain)
        {
            int n = Mathf.Max(64, Mathf.RoundToInt(dur * SampleRate));
            var data = new float[n];
            var rng = new System.Random(n * 17);
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float env = Mathf.Pow(1f - u, 2.2f);
                float freq = Mathf.Lerp(fStart, fEnd, u);
                phase += 2f * Mathf.PI * freq / SampleRate;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0) * 0.25f * (1f - u);
                data[i] = Mathf.Clamp((Mathf.Sin(phase) * 0.85f + noise) * env * gain, -1f, 1f);
            }
            return MakeClip("thud", data);
        }

        /// <summary>Squillo del cellulare: due trilli brevi (due note alternate veloci).</summary>
        static AudioClip SynthSquillo()
        {
            int n = Mathf.RoundToInt(1.2f * SampleRate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float tr = t % 0.6f;                       // un trillo ogni 0.6 s, lungo 0.4 s
                if (tr > 0.4f) continue;
                float f = ((int)(tr / 0.05f) % 2 == 0) ? 1320f : 990f;
                float env = Mathf.Min(1f, tr * 60f) * Mathf.Min(1f, (0.4f - tr) * 60f);
                data[i] = Mathf.Sign(Mathf.Sin(2f * Mathf.PI * f * t)) * 0.18f * env;   // onda quadra, suono da telefonino
            }
            return MakeClip("squillo", data);
        }

        /// <summary>Il telefono che vibra in tasca: due ronzii da mezzo secondo.</summary>
        static AudioClip SynthVibra()
        {
            int n = Mathf.RoundToInt(1.3f * SampleRate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate, tr = t % 0.7f;
                if (tr > 0.5f) continue;
                float env = Mathf.Min(1f, tr * 30f) * Mathf.Min(1f, (0.5f - tr) * 30f);
                float w = 2f * Mathf.PI * 155f * t;
                data[i] = (Mathf.Sin(w) * 0.6f + Mathf.Sin(w * 2f) * 0.3f + Mathf.Sin(w * 3f + 0.4f) * 0.2f) * 0.32f * env * (0.8f + 0.2f * Mathf.Sin(2f * Mathf.PI * 27f * t));
            }
            return MakeClip("vibra", data);
        }

        /// <summary>Libero: il tono a 425 Hz di chi aspetta che dall'altra parte rispondano.</summary>
        static AudioClip SynthLinea()
        {
            const float lungo = 1f;
            int n = Mathf.RoundToInt(lungo * SampleRate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                data[i] = Mathf.Sin(2f * Mathf.PI * 425f * t) * 0.16f * Mathf.Min(1f, t * 80f) * Mathf.Min(1f, (lungo - t) * 80f);
            }
            return MakeClip("linea", data);
        }

        static AudioClip SynthTone(float dur, float f0, float f1, float gain)
        {
            int n = Mathf.Max(64, Mathf.RoundToInt(dur * SampleRate));
            var data = new float[n];
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float env = Mathf.Sin(u * Mathf.PI);
                phase += 2f * Mathf.PI * Mathf.Lerp(f0, f1, u) / SampleRate;
                data[i] = Mathf.Sin(phase) * env * gain;
            }
            return MakeClip("tone", data);
        }

        static AudioClip SynthHorn(float dur, float f1, float f2)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float u = (float)i / n;
                float env = Mathf.Clamp01(u * 16f) * Mathf.Clamp01((1f - u) * 10f);
                float s = Mathf.Sin(2f * Mathf.PI * f1 * t) * 0.45f
                        + Mathf.Sin(2f * Mathf.PI * f2 * t) * 0.40f
                        + Mathf.Sin(2f * Mathf.PI * f1 * 2f * t) * 0.15f;
                data[i] = Mathf.Clamp(s * env * 0.65f, -1f, 1f);
            }
            return MakeClip("horn", data);
        }

        /// <summary>Trombe dell'officina: note di due suoni l'una (hertz, hertz, quanti tempi), una dopo l'altra. "ottone" = quanto è aspro.</summary>
        static AudioClip SynthTrombe(float tempo, float ottone, params (float a, float b, int tempi)[] note)
        {
            int n = 0;
            foreach (var x in note) n += Mathf.RoundToInt(x.tempi * tempo * SampleRate);
            var data = new float[n];
            int k = 0;
            foreach (var (a, b, tempi) in note)
            {
                int m = Mathf.RoundToInt(tempi * tempo * SampleRate);
                for (int i = 0; i < m; i++)
                {
                    float t = (float)i / SampleRate, resta = (float)(m - i) / SampleRate, s = 0f;
                    for (int h = 1; h <= 7; h++)      // armoniche che calano piano: suona d'ottone e non di flauto
                    {
                        float g = Mathf.Pow(h, -2f / ottone);
                        if (a * h < 9000f) s += Mathf.Sin(2f * Mathf.PI * a * h * t) * g;
                        if (b * h < 9000f) s += Mathf.Sin(2f * Mathf.PI * b * h * t) * g * 0.85f;
                    }
                    data[k++] = (float)System.Math.Tanh(s * 0.42f) * Mathf.Clamp01(t / 0.012f) * Mathf.Clamp01(resta / 0.02f) * 0.62f;
                }
            }
            return MakeClip("horn", data);
        }

        static AudioClip SynthChime(float dur, float f1, float f2, float f3)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float f = u < 0.33f ? f1 : u < 0.66f ? f2 : f3;
                // Integrazione di fase continua: zero scatti sui cambi di nota!
                phase += 2f * Mathf.PI * f / SampleRate;
                float env = Mathf.Clamp01(u * 30f) * Mathf.Pow(1f - u, 1.4f);
                data[i] = Mathf.Sin(phase) * env * 0.45f;
            }
            return MakeClip("chime", data);
        }

        static AudioClip SynthEngineLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(101);
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                // Cicli interi esatti nel loop (48 / 96 / 144 cicli) + crossfade del rumore filtrato
                float hum = Mathf.Sin(2f * Mathf.PI * 48f * u) * 0.48f
                          + Mathf.Sin(2f * Mathf.PI * 96f * u) * 0.28f
                          + Mathf.Sin(2f * Mathf.PI * 144f * u) * 0.14f;
                lp = lp * 0.92f + (float)(rng.NextDouble() * 2.0 - 1.0) * 0.08f;
                data[i] = Mathf.Clamp((hum + lp * 0.5f) * 0.55f, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 12);
            return MakeClip("engine", data);
        }

        /// <summary>Gli zoccoli della corsa dei cavalli: sei al galoppo, ognuno col suo passo, sull'erba. Falcate intere, così gira senza scatti.</summary>
        static AudioClip SynthGaloppoLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate), lungo = Mathf.RoundToInt(0.16f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(1606);
            for (int cavallo = 0; cavallo < 6; cavallo++)
            {
                int falcate = cavallo % 3 == 2 ? 5 : 4;                       // nei due secondi del giro
                float sfasa = (float)rng.NextDouble(), forte = cavallo == 0 ? 0.42f : 0.14f + 0.12f * (float)rng.NextDouble();
                for (int k = 0; k < falcate * 4; k++)
                {
                    // "tatatàm": quattro zoccoli ravvicinati, poi il volo; l'ultimo è il più forte
                    float quando = (k / 4 + k % 4 * 0.14f + sfasa + (float)rng.NextDouble() * 0.012f) / falcate, colpo = forte * (k % 4 == 3 ? 1f : 0.7f), nota = 84f + 26f * (float)rng.NextDouble(), lp = 0f;
                    int da = Mathf.RoundToInt(quando * n);
                    for (int i = 0; i < lungo; i++)
                    {
                        float t = (float)i / SampleRate;
                        lp = lp * 0.72f + (float)(rng.NextDouble() * 2.0 - 1.0) * 0.28f;
                        data[(da + i) % n] += colpo * Mathf.Min(1f, t * 500f) * (Mathf.Sin(2f * Mathf.PI * (nota * t - 130f * t * t)) * Mathf.Exp(-32f * t) + 0.9f * lp * Mathf.Exp(-60f * t));
                    }
                }
            }
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(data[i], -1f, 1f);
            return MakeClip("galoppo", data);
        }

        /// <summary>La campana del via, con lo scatto delle gabbie che si aprono.</summary>
        static AudioClip SynthCampana()
        {
            int n = Mathf.RoundToInt(1.6f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(77);
            (float nota, float forte, float cala)[] parti = { (1046f, 0.30f, 5f), (2130f, 0.20f, 8f), (2790f, 0.14f, 11f), (4310f, 0.08f, 16f) };
            for (int colpo = 0; colpo < 7; colpo++)
            {
                int da = Mathf.RoundToInt(colpo * 0.115f * SampleRate);
                for (int i = 0; da + i < n; i++)
                {
                    float t = (float)i / SampleRate;
                    foreach (var (nota, forte, cala) in parti) data[da + i] += 0.5f * forte * Mathf.Sin(2f * Mathf.PI * nota * t) * Mathf.Exp(-cala * t);
                }
            }
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                data[i] += 0.35f * (float)(rng.NextDouble() * 2.0 - 1.0) * Mathf.Exp(-45f * t) + 0.3f * Mathf.Sin(2f * Mathf.PI * 190f * t) * Mathf.Exp(-30f * t);
                data[i] = Mathf.Clamp(data[i] * Mathf.Min(1f, (n - i) / 2000f), -1f, 1f);
            }
            return MakeClip("campana", data);
        }

        static AudioClip SynthSkidLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(202);
            float phase = 0f, lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.72f + noise * 0.28f;
                // Integrazione di fase FM corretta (frequenza modulata 880 ± 32 Hz a 4 cicli/loop, zero derive!)
                float freq = 880f + Mathf.Sin(2f * Mathf.PI * 4f * u) * 32f;
                phase += 2f * Mathf.PI * freq / SampleRate;
                float squeal = Mathf.Sin(phase) * 0.48f + Mathf.Sin(phase * 1.48f) * 0.14f;
                data[i] = Mathf.Clamp((squeal + (noise - lp) * 0.42f) * 0.45f, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 10);
            return MakeClip("skid", data);
        }

        /// <summary>Turbina: soffio largo e il fischio delle pale, che sale col tono quando si dà gas.</summary>
        static AudioClip SynthJetLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(1433);
            float basso = 0f, medio = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate, soffio = (float)(rng.NextDouble() * 2.0 - 1.0);
                basso = basso * 0.985f + soffio * 0.015f;
                medio = medio * 0.80f + soffio * 0.20f;
                // frequenze che fanno cicli interi in 1,6 s: il giro non si sente
                float fischio = Mathf.Sin(2f * Mathf.PI * 1250f * t) * 0.05f + Mathf.Sin(2f * Mathf.PI * 1875f * t) * 0.03f;
                data[i] = Mathf.Clamp(basso * 3.2f + medio * 0.55f + fischio, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 8);
            return MakeClip("jet", data);
        }

        /// <summary>Sirena d'allarme della base, quella a manovella: sale piano, tiene e riscende.</summary>
        static AudioClip SynthAllarmeLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            float fase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float sale = 0.5f - 0.5f * Mathf.Cos(2f * Mathf.PI * u);
                fase += 2f * Mathf.PI * Mathf.Lerp(260f, 560f, Mathf.Pow(sale, 0.6f)) / SampleRate;
                data[i] = (Mathf.Sin(fase) * 0.5f + Mathf.Sin(fase * 2f) * 0.22f + Mathf.Sin(fase * 3f) * 0.10f) * Mathf.Lerp(0.35f, 0.8f, sale);
            }
            CrossfadeLoop(data, SampleRate / 20);
            return MakeClip("allarme", data);
        }

        static AudioClip SynthCicadasLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(303);
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                // Cicli interi esatti per pulsazione e portanti (18 cicli / 8500 / 10250 cicli) -> loop perfetto!
                float pulse = 0.5f + 0.5f * Mathf.Sin(2f * Mathf.PI * 18f * u);
                float carrier = Mathf.Sin(2f * Mathf.PI * 8500f * u) * 0.14f + Mathf.Sin(2f * Mathf.PI * 10250f * u) * 0.10f;
                float breeze = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.96f + breeze * 0.04f;
                data[i] = Mathf.Clamp(carrier * pulse * 0.35f + lp * 0.45f, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 6);
            return MakeClip("cicadas", data);
        }

        static AudioClip SynthSeaLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(404);
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float wave = 0.42f + 0.58f * (0.5f - 0.5f * Mathf.Cos(2f * Mathf.PI * u));
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.93f + noise * 0.07f;
                data[i] = Mathf.Clamp(lp * wave * 1.15f, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 4);
            return MakeClip("sea", data);
        }

        static AudioClip SynthRainLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(505);
            float lp = 0f, lp2 = 0f;
            for (int i = 0; i < n; i++)
            {
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.80f + noise * 0.20f;
                lp2 = lp2 * 0.96f + noise * 0.04f;
                // Banda media (gocce fitte) + soffio morbido di fondo
                float s = (lp - lp2 * 0.55f) * 0.72f + noise * 0.14f;
                data[i] = Mathf.Clamp(s, -1f, 1f);
            }
            CrossfadeLoop(data, SampleRate / 5);
            return MakeClip("rain", data);
        }

        /// <summary>Zampilli che ricadono in una vasca: fruscio chiaro e tante gocce, ognuna un "plin" breve che sale di tono.</summary>
        static AudioClip SynthFontanaLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(808);
            float lp = 0f, lp2 = 0f;
            for (int i = 0; i < n; i++)
            {
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.62f + noise * 0.38f;
                lp2 = lp2 * 0.90f + noise * 0.10f;
                float giro = 0.85f + 0.15f * Mathf.Sin(2f * Mathf.PI * 5f * i / n);   // il getto non cade mai uguale
                data[i] = (lp - lp2) * 0.34f * giro;
            }
            CrossfadeLoop(data, SampleRate / 5);
            int gocce = Mathf.RoundToInt(dur * 85f);
            for (int g = 0; g < gocce; g++)
            {
                int da = rng.Next(n), lunga = SampleRate / 100 * rng.Next(2, 6);
                float f = 420f * Mathf.Pow(2f, (float)rng.NextDouble() * 2.3f), forza = 0.05f + 0.13f * (float)rng.NextDouble(), fase = 0f;
                for (int i = 0; i < lunga; i++)
                {
                    float u = (float)i / lunga;
                    fase += 2f * Mathf.PI * f * (1f + 0.35f * u) / SampleRate;
                    data[(da + i) % n] += Mathf.Sin(fase) * forza * (1f - u) * (1f - u) * Mathf.Min(1f, u * 12f);   // a cavallo del giro: nessuno scatto
                }
            }
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(data[i], -1f, 1f);
            return MakeClip("fontana", data);
        }

        static AudioClip SynthThunder(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(606);
            float lp = 0f, phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float u = (float)i / n;
                float attack = Mathf.Clamp01(t * 14f);
                float rumble = Mathf.Exp(-t * 1.6f) * (0.75f + 0.25f * Mathf.Sin(t * 9f));
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.975f + noise * 0.025f;
                phase += 2f * Mathf.PI * Mathf.Lerp(62f, 32f, u) / SampleRate;
                data[i] = Mathf.Clamp((lp * 3.8f + Mathf.Sin(phase) * 0.22f) * attack * rumble, -1f, 1f);
            }
            return MakeClip("thunder", data);
        }

        /// <summary>Botto di un fuoco d'artificio sentito da lontano: un colpo sordo e la coda che torna indietro dalle case.</summary>
        static AudioClip SynthBotto(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate), eco = Mathf.RoundToInt(0.23f * SampleRate);
            var data = new float[n];
            var rng = new System.Random(2906);
            float lp = 0f, phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.90f + noise * 0.10f;
                phase += 2f * Mathf.PI * Mathf.Lerp(38f, 92f, Mathf.Exp(-t * 9f)) / SampleRate;
                float s = Mathf.Sin(phase) * 0.75f * Mathf.Exp(-t * 6.5f)
                        + lp * 1.9f * Mathf.Exp(-t * 7f)
                        + noise * 0.22f * Mathf.Exp(-t * 60f)
                        + lp * 0.35f * Mathf.Exp(-t * 2.2f);
                if (i >= eco) s += data[i - eco] * 0.24f;
                data[i] = Mathf.Clamp(s * Mathf.Clamp01(t * 400f) * Mathf.Clamp01((dur - t) * 8f), -1f, 1f);
            }
            return MakeClip("botto", data);
        }

        /// <summary>Le stelle che finiscono crepitando: schiocchi secchi a caso, prima fitti e poi radi.</summary>
        static AudioClip SynthCrepitio(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(1707);
            float schiocco = 0f, lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                if (rng.NextDouble() < 0.0032 * (1f - u * 0.7f)) schiocco = 0.4f + (float)rng.NextDouble() * 0.6f;
                schiocco *= 0.986f;
                lp = lp * 0.35f + noise * 0.65f;
                data[i] = Mathf.Clamp(lp * schiocco * Mathf.Clamp01((1f - u) * 6f), -1f, 1f);
            }
            return MakeClip("crepitio", data);
        }

        static AudioClip SynthItalianSirenLoop(float dur)
        {
            // Bitonale Carabinieri italiana (440 Hz <-> 660 Hz, esattamente 264 e 396 cicli interi in 1.2 s -> ZERO click!)
            int n = Mathf.RoundToInt(dur * SampleRate);
            int half = n / 2;
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float phase;
                if (i < half)
                    phase = 2f * Mathf.PI * 264f * ((float)i / half);
                else
                    phase = 2f * Mathf.PI * 396f * ((float)(i - half) / (n - half));
                float s = Mathf.Sin(phase) * 0.65f + Mathf.Sin(phase * 2f) * 0.18f + Mathf.Sin(phase * 3f) * 0.08f;
                data[i] = Mathf.Clamp(s * 0.55f, -1f, 1f);
            }
            return MakeClip("siren", data);
        }
    }
}
