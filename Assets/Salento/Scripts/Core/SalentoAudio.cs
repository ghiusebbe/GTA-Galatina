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
    /// Sistema audio modulare di GTA-Galatina (data-driven da Resources/Salento/audio.json):
    /// carica eventuali clip CC0 in Resources/Salento/Audio/ e sintetizza proceduralmente una volta
    /// all'avvio tutte le clip mancanti (spari per ogni arma, pugni/mazza, motore continuo per classe di mezzo,
    /// stridio gomme, clacson tasto H, urti, portiere, passi, cicale/mare salentino e sirena bitonale italiana).
    /// Zero allocazioni in Update().
    /// </summary>
    public class SalentoAudio : MonoBehaviour
    {
        public static SalentoAudio Instance { get; private set; }

        const int SampleRate = 22050;
        const int SfxPoolSize = 10;

        AudioVolumes m_vol = new AudioVolumes();
        readonly Dictionary<string, string> m_overrides = new Dictionary<string, string>();
        readonly Dictionary<string, AudioClip> m_clips = new Dictionary<string, AudioClip>();

        AudioSource[] m_pool;
        int m_poolCursor;
        AudioSource m_uiSource;
        AudioSource m_engineSource;
        AudioSource m_skidSource;
        AudioSource m_ambientSource;

        bool m_initialized;
        float m_stepTimer;
        float m_hornCooldown;
        float m_nextAmbientCheck;
        bool m_nearSea;

        public static float SirenVolume => Instance != null ? Instance.m_vol.master * Instance.m_vol.sirene : 0.4f;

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
            for (int i = 0; i < SfxPoolSize; i++)
            {
                var go = new GameObject("Sfx_" + i);
                go.transform.SetParent(transform, false);
                var s = go.AddComponent<AudioSource>();
                s.spatialBlend = 0.85f;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = 4f;
                s.maxDistance = 95f;
                s.playOnAwake = false;
                m_pool[i] = s;
            }

            m_uiSource = CreateLoopSource("Audio_UI", 0f, false);
            m_engineSource = CreateLoopSource("Audio_Motore", 0f, true);
            m_skidSource = CreateLoopSource("Audio_Gomme", 0f, true);
            m_ambientSource = CreateLoopSource("Audio_Ambiente", 0f, true);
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
            // Ogni clip tenta prima Resources/Salento/Audio/<id>, poi genera la versione procedurale
            Register("pistol",   () => SynthShot(0.16f, 220f, 55f, 0.85f, 18f));
            Register("shotgun",  () => SynthShot(0.32f, 150f, 38f, 1.00f, 9f));
            Register("smg",      () => SynthShot(0.09f, 280f, 80f, 0.65f, 26f));
            Register("rifle",    () => SynthShot(0.28f, 180f, 45f, 0.95f, 11f));
            Register("punch",    () => SynthThud(0.11f, 130f, 42f, 0.75f));
            Register("bat",      () => SynthThud(0.15f, 190f, 65f, 0.85f));
            Register("hit",      () => SynthTone(0.055f, 1350f, 980f, 0.35f));
            Register("hit_kill", () => SynthTone(0.11f, 920f, 1480f, 0.45f));
            Register("door",     () => SynthThud(0.14f, 110f, 48f, 0.60f));
            Register("horn",     () => SynthHorn(0.38f, 410f, 515f));
            Register("crash",    () => SynthShot(0.35f, 120f, 32f, 0.90f, 7f));
            Register("footstep", () => SynthThud(0.06f, 160f, 70f, 0.32f));
            Register("ui_ok",    () => SynthChime(0.26f, 523.25f, 659.25f, 783.99f));
            Register("engine",   () => SynthEngineLoop(1.0f));
            Register("skid",     () => SynthSkidLoop(1.0f));
            Register("cicadas",  () => SynthCicadasLoop(2.5f));
            Register("sea",      () => SynthSeaLoop(3.5f));
            Register("siren",    () => SynthItalianSirenLoop(1.2f));

            m_engineSource.clip = GetClip("engine");
            m_skidSource.clip = GetClip("skid");
            m_ambientSource.clip = GetClip("cicadas");
        }

        void Register(string id, Func<AudioClip> synth)
        {
            AudioClip custom = null;
            if (m_overrides.TryGetValue(id, out string res))
                custom = Resources.Load<AudioClip>(res);
            if (custom == null)
                custom = Resources.Load<AudioClip>("Salento/Audio/" + id);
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
            if (world == null || !world.IsBuilt || ped == null) return;

            UpdateEngineAndSkid(ped);
            UpdateFootsteps(ped);
            UpdateAmbient(world, ped);

            // Clacson con tasto H quando si guida
            if (!PlayerController.UiOpen && ped.IsInVehicle && Input.GetKeyDown(KeyCode.H) && Time.time >= m_hornCooldown)
            {
                m_hornCooldown = Time.time + 0.45f;
                PlayHorn(ped.CurrentVehicle.transform.position);
            }
        }

        void UpdateEngineAndSkid(Ped ped)
        {
            var boat = ped.CurrentBoat;
            if (boat != null)
            {
                if (!m_engineSource.isPlaying) m_engineSource.Play();
                if (m_skidSource.isPlaying) m_skidSource.Stop();
                float absB = Mathf.Abs(boat.Speed);
                float rpmB = Mathf.Clamp01(0.20f + Mathf.Abs(boat.throttle) * 0.45f + absB / 28f * 0.40f);
                float baseB = boat.Kind == "motoscafo" ? 1.15f : 0.78f;
                m_engineSource.pitch = Mathf.Lerp(m_engineSource.pitch, baseB * Mathf.Lerp(0.75f, 1.75f, rpmB), Time.deltaTime * 6f);
                m_engineSource.volume = Mathf.Lerp(m_engineSource.volume, m_vol.master * m_vol.motori * Mathf.Lerp(0.26f, 0.68f, rpmB), Time.deltaTime * 6f);
                return;
            }

            var car = ped.CurrentVehicle;
            if (car == null || car.IsWrecked)
            {
                if (m_engineSource.isPlaying) m_engineSource.Stop();
                if (m_skidSource.isPlaying) m_skidSource.Stop();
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
            // Simulazione marce semplice (5 marce morbide) per realismo acustico
            float gearPhase = (absSpeed % 9.5f) / 9.5f;
            float rpm = Mathf.Clamp01(0.18f + gearPhase * 0.55f + throttle * 0.30f + Mathf.Clamp01(absSpeed / 45f) * 0.25f);
            m_engineSource.pitch = Mathf.Lerp(m_engineSource.pitch, basePitch * Mathf.Lerp(0.72f, 1.85f, rpm), Time.deltaTime * 8f);
            float targetVol = m_vol.master * m_vol.motori * Mathf.Lerp(0.28f, 0.72f, rpm);
            m_engineSource.volume = Mathf.Lerp(m_engineSource.volume, targetVol, Time.deltaTime * 8f);

            // Stridio gomme in derapata o frenata brusca
            bool skidding = absSpeed > 6f && (car.handBrake || (car.accelerator < -0.5f && car.Speed > 8f));
            if (skidding)
            {
                if (!m_skidSource.isPlaying) m_skidSource.Play();
                m_skidSource.volume = Mathf.Lerp(m_skidSource.volume, m_vol.master * m_vol.sfx * 0.35f, Time.deltaTime * 10f);
                m_skidSource.pitch = Mathf.Lerp(0.9f, 1.15f, Mathf.Clamp01(absSpeed / 28f));
            }
            else if (m_skidSource.isPlaying)
            {
                m_skidSource.volume = Mathf.Lerp(m_skidSource.volume, 0f, Time.deltaTime * 12f);
                if (m_skidSource.volume < 0.01f) m_skidSource.Stop();
            }
        }

        void UpdateFootsteps(Ped ped)
        {
            if (ped.IsDead || ped.IsInVehicle || ped.IsInBoat || ped.IsSwimming) return;
            float moveMag = ped.Movement.magnitude;
            if (moveMag < 0.15f) { m_stepTimer = 0.08f; return; }

            m_stepTimer -= Time.deltaTime;
            if (m_stepTimer <= 0f)
            {
                bool running = ped.IsRunOn && !ped.IsCrouching;
                m_stepTimer = running ? 0.31f : (ped.IsCrouching ? 0.58f : 0.46f);
                Play3D("footstep", ped.transform.position, running ? 0.38f : 0.22f, UnityEngine.Random.Range(0.92f, 1.10f));
            }
        }

        void UpdateAmbient(SalentoWorld world, Ped ped)
        {
            if (Time.time >= m_nextAmbientCheck)
            {
                m_nextAmbientCheck = Time.time + 2.5f;
                Vector3 p = ped.transform.position;
                // Controlla se vicino alla costa (uno dei 4 punti a 90 m finisce in mare)
                m_nearSea = !world.IsOnLand(p + Vector3.forward * 90f)
                         || !world.IsOnLand(p - Vector3.forward * 90f)
                         || !world.IsOnLand(p + Vector3.right * 90f)
                         || !world.IsOnLand(p - Vector3.right * 90f);
                var desired = GetClip(m_nearSea ? "sea" : "cicadas");
                if (desired != null && m_ambientSource.clip != desired)
                {
                    m_ambientSource.clip = desired;
                    m_ambientSource.Play();
                }
            }

            if (!m_ambientSource.isPlaying && m_ambientSource.clip != null) m_ambientSource.Play();
            // Di notte abbassa leggermente le cicale, vicino al mare tiene la risacca
            bool night = RenderSettings.sun != null && RenderSettings.sun.intensity < 0.35f;
            float mult = m_nearSea ? 0.85f : (night ? 0.25f : 0.55f);
            if (ped.IsInVehicle) mult *= 0.45f;
            m_ambientSource.volume = Mathf.Lerp(m_ambientSource.volume, m_vol.master * m_vol.ambiente * mult, Time.deltaTime * 2f);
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
                Instance.m_uiSource.PlayOneShot(clip, Instance.m_vol.master * Instance.m_vol.ui * (kill ? 0.75f : 0.50f));
        }

        public static void PlayDoor(Vector3 pos)
        {
            Instance?.Play3D("door", pos, 0.55f, UnityEngine.Random.Range(0.95f, 1.05f));
        }

        public static void PlayHorn(Vector3 pos)
        {
            Instance?.Play3D("horn", pos, 0.72f, UnityEngine.Random.Range(0.96f, 1.04f));
        }

        public static void PlayCrash(Vector3 pos, float intensity01)
        {
            Instance?.Play3D("crash", pos, Mathf.Clamp(intensity01, 0.2f, 0.95f), UnityEngine.Random.Range(0.85f, 1.12f));
        }

        public static void PlayUi(string id = "ui_ok")
        {
            if (Instance == null) return;
            var clip = GetClip(id);
            if (clip != null)
                Instance.m_uiSource.PlayOneShot(clip, Instance.m_vol.master * Instance.m_vol.ui * 0.7f);
        }

        void Play3D(string id, Vector3 pos, float volume, float pitch)
        {
            if (!m_clips.TryGetValue(id, out var clip) || clip == null) return;
            var src = m_pool[m_poolCursor];
            m_poolCursor = (m_poolCursor + 1) % m_pool.Length;
            src.transform.position = pos;
            src.pitch = pitch;
            src.volume = Mathf.Clamp01(volume * m_vol.master * m_vol.sfx);
            src.PlayOneShot(clip);
        }

        // ------------------------------------------------------------------ Sintesi procedurale leggera

        static AudioClip MakeClip(string name, float[] samples)
        {
            var clip = AudioClip.Create(name, samples.Length, 1, SampleRate, false);
            clip.SetData(samples, 0);
            return clip;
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

        static AudioClip SynthChime(float dur, float f1, float f2, float f3)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float u = (float)i / n;
                float f = u < 0.33f ? f1 : u < 0.66f ? f2 : f3;
                float env = Mathf.Pow(1f - u, 1.4f);
                data[i] = Mathf.Sin(2f * Mathf.PI * f * t) * env * 0.45f;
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
                float t = (float)i / SampleRate;
                // Armoniche fondamentali morbide (48 Hz + 96 Hz + 144 Hz) con lieve rombo filtrato
                float hum = Mathf.Sin(2f * Mathf.PI * 48f * t) * 0.48f
                          + Mathf.Sin(2f * Mathf.PI * 96f * t) * 0.28f
                          + Mathf.Sin(2f * Mathf.PI * 144f * t) * 0.14f;
                lp = lp * 0.92f + (float)(rng.NextDouble() * 2.0 - 1.0) * 0.08f;
                data[i] = Mathf.Clamp((hum + lp * 0.5f) * 0.55f, -1f, 1f);
            }
            return MakeClip("engine", data);
        }

        static AudioClip SynthSkidLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(202);
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                float squeal = Mathf.Sin(2f * Mathf.PI * (880f + Mathf.Sin(t * 25f) * 35f) * t);
                data[i] = Mathf.Clamp((squeal * 0.55f + noise * 0.35f) * 0.45f, -1f, 1f);
            }
            return MakeClip("skid", data);
        }

        static AudioClip SynthCicadasLoop(float dur)
        {
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            var rng = new System.Random(303);
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / SampleRate;
                // Frinire caldo e morbido di cicale estive salentine (pulsazione 7 Hz)
                float pulse = 0.5f + 0.5f * Mathf.Sin(2f * Mathf.PI * 7.2f * t);
                float carrier = Mathf.Sin(2f * Mathf.PI * 3400f * t) * 0.14f + Mathf.Sin(2f * Mathf.PI * 4100f * t) * 0.10f;
                float breeze = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.96f + breeze * 0.04f;
                data[i] = Mathf.Clamp(carrier * pulse * 0.35f + lp * 0.45f, -1f, 1f);
            }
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
                float wave = 0.35f + 0.65f * Mathf.Sin(u * Mathf.PI);
                float noise = (float)(rng.NextDouble() * 2.0 - 1.0);
                lp = lp * 0.93f + noise * 0.07f;
                data[i] = Mathf.Clamp(lp * wave * 1.15f, -1f, 1f);
            }
            return MakeClip("sea", data);
        }

        static AudioClip SynthItalianSirenLoop(float dur)
        {
            // Classica bitonale Carabinieri / Polizia italiana (La4 440 Hz <-> Mi5 659 Hz, 0.6 s ciascuna)
            int n = Mathf.RoundToInt(dur * SampleRate);
            var data = new float[n];
            float phase = 0f;
            for (int i = 0; i < n; i++)
            {
                float u = (float)i / n;
                float freq = u < 0.5f ? 440f : 659.25f;
                phase += 2f * Mathf.PI * freq / SampleRate;
                float s = Mathf.Sin(phase) * 0.65f + Mathf.Sin(phase * 2f) * 0.18f + Mathf.Sin(phase * 3f) * 0.08f;
                data[i] = Mathf.Clamp(s * 0.55f, -1f, 1f);
            }
            return MakeClip("siren", data);
        }
    }
}
