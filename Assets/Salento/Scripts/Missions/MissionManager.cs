using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Esegue le missioni della storia. Pensato per il gioco in singolo (host locale):
    /// la logica gira sul server, l'HUD sul client locale.
    /// </summary>
    public class MissionManager : MonoBehaviour
    {
        public static MissionManager Instance { get; private set; }

        public KeyCode startMissionKey = KeyCode.Y;
        public KeyCode skipDialogueKey = KeyCode.Space;
        public float startMarkerRadius = 3f;

        public IReadOnlyList<MissionData> Missions => m_missions;
        public MissionData ActiveMission { get; private set; }
        public string CurrentObjective { get; private set; }
        public Vector3? CurrentTarget { get; private set; }
        public float TimeLeft { get; private set; } = -1f;
        public SalentoSave Save { get; private set; }

        readonly List<MissionData> m_missions = new List<MissionData>();
        readonly Dictionary<string, MissionMarker> m_startMarkers = new Dictionary<string, MissionMarker>();
        readonly Dictionary<string, List<GameObject>> m_tagged = new Dictionary<string, List<GameObject>>();
        readonly HashSet<string> m_mustSurvive = new HashSet<string>();
        readonly List<MissionMarker> m_stepMarkers = new List<MissionMarker>();

        Coroutine m_running;
        Ped m_playerPed;
        bool m_skipRequested;
        float m_timerEnd = -1f;
        float m_nextMarkerRefresh;
        string m_failReason;

        public MissionData NearbyAvailableMission { get; private set; }

        public event Action<string, string> onBigMessage = delegate { };   // titolo, sottotitolo
        public event Action<DialogueLine> onDialogue = delegate { };
        public event Action onDialogueEnd = delegate { };

        public void ShowBigMessage(string title, string sub) => onBigMessage(title, sub);
        public void ShowSubtitle(DialogueLine line) => onDialogue(line);

        void Awake()
        {
            Instance = this;
            Save = SalentoSave.Load();
            LoadMissions();
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        void LoadMissions()
        {
            foreach (var ta in Resources.LoadAll<TextAsset>("Salento/missions"))
            {
                try
                {
                    var m = JsonUtility.FromJson<MissionData>(ta.text);
                    if (string.IsNullOrEmpty(m.id)) m.id = ta.name;
                    m_missions.Add(m);
                }
                catch (Exception e)
                {
                    Debug.LogError($"[Salento] Missione '{ta.name}' non valida: {e.Message}");
                }
            }
            // prima la storia (capitoli 1..n), poi le secondarie (capitolo 0)
            m_missions.Sort((a, b) =>
            {
                int ca = a.IsSide ? int.MaxValue : a.chapter, cb = b.IsSide ? int.MaxValue : b.chapter;
                return ca != cb ? ca.CompareTo(cb) : string.CompareOrdinal(a.id, b.id);
            });
            Debug.Log($"[Salento] Caricate {m_missions.Count} missioni");
        }

        public bool IsAvailable(MissionData m)
        {
            if (!m.repeatable && Save.IsCompleted(m.id)) return false;
            if (m.requires != null)
                for (int i = 0; i < m.requires.Count; i++)
                    if (!Save.IsCompleted(m.requires[i])) return false;
            return true;
        }

        // ------------------------------------------------------------------ ciclo principale

        void Update()
        {
            if (SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt)
                return;

            if (Input.GetKeyDown(skipDialogueKey))
                m_skipRequested = true;

            if (ActiveMission == null)
            {
                if (Time.time >= m_nextMarkerRefresh)
                {
                    m_nextMarkerRefresh = Time.time + 1.0f;
                    RefreshStartMarkers();
                }
                NearbyAvailableMission = PlayerController.UiOpen ? null : FindNearbyMission();
                if (NearbyAvailableMission != null && Input.GetKeyDown(startMissionKey))
                    StartMission(NearbyAvailableMission);
            }
            else
            {
                NearbyAvailableMission = null;
                TimeLeft = m_timerEnd > 0 ? Mathf.Max(0f, m_timerEnd - Time.time) : -1f;
            }
        }

        void RefreshStartMarkers()
        {
            var world = SalentoWorld.Instance;
            foreach (var m in m_missions)
            {
                bool available = IsAvailable(m);
                m_startMarkers.TryGetValue(m.id, out var marker);
                if (available && marker == null)
                {
                    Vector3 p = world.FindFreeSpot(world.GetPoi(m.startPoi) + new Vector3(m.startOffset.x, 0, m.startOffset.y), 1f);
                    m_startMarkers[m.id] = MissionMarker.Create(p, startMarkerRadius,
                        m.IsSide ? MissionMarker.Kind.SideMissionStart : MissionMarker.Kind.MissionStart, m.giver);
                }
                else if (!available && marker != null)
                {
                    Destroy(marker.gameObject);
                    m_startMarkers.Remove(m.id);
                }
            }
        }

        MissionData FindNearbyMission()
        {
            var ped = Ped.Instance;
            if (ped == null) return null;
            foreach (var kv in m_startMarkers)
            {
                if (kv.Value == null) continue;
                if (Vector3.Distance(Flat(ped.transform.position), Flat(kv.Value.transform.position)) < startMarkerRadius + 1f)
                    return m_missions.First(m => m.id == kv.Key);
            }
            return null;
        }

        public void StartMission(MissionData mission)
        {
            if (ActiveMission != null) return;
            ActiveMission = mission;
            foreach (var marker in m_startMarkers.Values) if (marker != null) Destroy(marker.gameObject);
            m_startMarkers.Clear();
            m_running = StartCoroutine(RunMission(mission));
        }

        /// <summary>Annulla la missione in corso (comando di debug / menu).</summary>
        public void AbortMission() => Fail("Missione annullata");

        IEnumerator RunMission(MissionData mission)
        {
            m_playerPed = Ped.Instance;
            m_failReason = null;
            onBigMessage(mission.title.ToUpperInvariant(), mission.dialectTitle);
            yield return new WaitForSeconds(2.5f);

            foreach (var step in mission.steps)
            {
                if (m_failReason != null) break;
                IEnumerator routine = null;
                try { routine = RunStep(step); }
                catch (Exception e) { Debug.LogException(e); }
                if (routine != null)
                    yield return routine;
                ClearStepState();
            }

            if (m_failReason != null)
            {
                yield break; // Fail() ha già fatto pulizia
            }

            // completata!
            Save.Complete(mission.id, mission.reward);
            SalentoAudio.PlayUi("ui_ok");
            WantedSystem.ClearWanted();
            m_nextMarkerRefresh = 0f;
            onBigMessage("MISSIONE COMPIUTA", mission.reward > 0 ? $"+ € {mission.reward:N0}" : "");
            if (!string.IsNullOrEmpty(mission.outro))
                onDialogue(new DialogueLine { speaker = "", text = mission.outro, duration = 6f });
            Cleanup();
        }

        // Ogni passo è una coroutine che termina quando l'obiettivo è raggiunto.
        IEnumerator RunStep(MissionStep s)
        {
            var world = SalentoWorld.Instance;
            CurrentObjective = s.text;

            switch (s.type)
            {
                case "dialogue":
                    return Dialogue(s);

                case "message":
                    onBigMessage(s.text, "");
                    CurrentObjective = null;
                    return WaitSeconds(s.seconds > 0 ? s.seconds : 3f);

                case "wait":
                    return WaitSeconds(s.seconds);

                case "goto":
                case "deliver":
                    return GoTo(s, SalentoWorld.Instance.FindFreeSpot(StepPosition(s), s.radius > 4f ? 1.5f : 1f));

                case "spawnVehicle":
                {
                    Vector3 p = SalentoWorld.Instance.FindFreeSpot(StepPosition(s), 2.6f) + Vector3.up * 0.5f;
                    var v = Car.Create(s.model, p, Quaternion.Euler(0, s.heading, 0));
                    Tag(s.tag, v.gameObject, s.mustSurvive);
                    return null;
                }

                case "enterVehicle":
                    return EnterVehicle(s);

                case "spawnPeds":
                    SpawnPeds(s);
                    return null;

                case "killAll":
                    return KillAll(s);

                case "protect":
                    // attende "seconds" secondi mentre il tag deve sopravvivere
                    if (!string.IsNullOrEmpty(s.tag)) m_mustSurvive.Add(s.tag);
                    return WaitSeconds(s.seconds);

                case "escape":
                    return Escape(s);

                case "timer":
                    m_timerEnd = Time.time + s.seconds;
                    return null;

                case "clearTimer":
                    m_timerEnd = -1f;
                    return null;

                case "setHour":
                    if (s.hour >= 0)
                        SalentoGame.SetHour(s.hour, s.minute);
                    return null;

                case "giveWeapon":
                    if (m_playerPed != null && s.weapon > 0)
                    {
                        m_playerPed.Weapon = s.weapon;
                        Save.OwnWeapon(s.weapon);
                        var w = Weapons.Get(s.weapon);
                        string how = w.IsFirearm
                            ? "[Click dx] Mira · [Click sx] Spara · [Q / 1-6] Cambia arma"
                            : "[Click sx] Colpisci · [Click dx] Mira · [Q / 1-6] Cambia arma";
                        onBigMessage("ARMA: " + w.name.ToUpperInvariant(), how);
                    }
                    return null;

                case "despawn":
                    DestroyTag(s.tag);
                    return null;

                case "bet":
                    return BetStep(s);

                case "heal":
                    if (m_playerPed != null)
                    {
                        float add = s.amount > 0 ? s.amount : m_playerPed.MaxHealth;
                        m_playerPed.Health = Mathf.Min(m_playerPed.MaxHealth, m_playerPed.Health + add);
                    }
                    return null;

                default:
                    Debug.LogWarning($"[Salento] Tipo di passo sconosciuto: '{s.type}'");
                    return null;
            }
        }

        // ------------------------------------------------------------------ passi

        IEnumerator Dialogue(MissionStep s)
        {
            CurrentObjective = null;
            foreach (var line in s.lines)
            {
                m_skipRequested = false;
                onDialogue(line);
                float d = line.duration > 0 ? line.duration : Mathf.Clamp(2f + line.text.Length * 0.055f, 2.5f, 9f);
                float end = Time.time + d;
                while (Time.time < end && !m_skipRequested)
                {
                    if (CheckFail()) yield break;
                    yield return null;
                }
            }
            onDialogueEnd();
        }

        IEnumerator WaitSeconds(float seconds)
        {
            float end = Time.time + seconds;
            while (Time.time < end)
            {
                if (CheckFail()) yield break;
                yield return null;
            }
        }

        IEnumerator GoTo(MissionStep s, Vector3 target)
        {
            CurrentTarget = target;
            AddStepMarker(MissionMarker.Create(target, s.radius, MissionMarker.Kind.Destination, null));
            while (true)
            {
                if (CheckFail()) yield break;
                var ped = m_playerPed;
                bool inRequiredVehicle = string.IsNullOrEmpty(s.vehicleTag) ||
                                         (ped.CurrentVehicle != null && FirstTagged(s.vehicleTag) == ped.CurrentVehicle.gameObject);
                if (inRequiredVehicle && Vector3.Distance(Flat(ped.transform.position), Flat(target)) < s.radius)
                    yield break;
                if (!inRequiredVehicle && !string.IsNullOrEmpty(s.vehicleTag))
                    CurrentObjective = "Torna sul veicolo!";
                else
                    CurrentObjective = s.text;
                yield return null;
            }
        }

        IEnumerator EnterVehicle(MissionStep s)
        {
            var vgo = FirstTagged(s.tag);
            if (vgo == null) yield break;
            AddStepMarker(MissionMarker.Follow(vgo.transform, MissionMarker.Kind.Vehicle));
            while (true)
            {
                if (CheckFail()) yield break;
                vgo = FirstTagged(s.tag);
                if (vgo == null) { Fail("Il veicolo è andato distrutto"); yield break; }
                CurrentTarget = vgo.transform.position;
                if (m_playerPed.CurrentVehicle != null && m_playerPed.CurrentVehicle.gameObject == vgo)
                    yield break;
                yield return null;
            }
        }

        void SpawnPeds(MissionStep s)
        {
            Vector3 center = StepPosition(s);
            for (int i = 0; i < Mathf.Max(1, s.count); i++)
            {
                int model = s.models != null && s.models.Count > 0 ? s.models[i % s.models.Count] : s.model;
                if (model < 0) model = UnityEngine.Random.Range(1, 300);
                Vector3 p = center + (s.count > 1 ? (Quaternion.Euler(0, i * 360f / s.count, 0) * Vector3.forward * 2.5f) : Vector3.zero);
                p = SalentoWorld.Instance.FindFreeSpot(p, 0.6f) + Vector3.up * 0.2f;
                var rot = Quaternion.Euler(0, s.heading, 0);

                PedAI ai = PedAI.Spawn(model, p, rot);
                var ped = ai.MyPed;
                if (s.weapon > 0)
                    ped.Weapon = s.weapon;

                switch (s.behaviour)
                {
                    case "hostile":
                        if (m_playerPed != null) ai.StartChasing(m_playerPed);
                        break;
                    case "ally":
                        if (m_playerPed != null) ai.Recruit(m_playerPed);
                        break;
                    default:
                        ai.StartIdling();
                        break;
                }
                Tag(s.tag, ped.gameObject, s.mustSurvive);
            }
        }

        IEnumerator KillAll(MissionStep s)
        {
            List<GameObject> list;
            if (!m_tagged.TryGetValue(s.tag ?? "", out list)) yield break;
            foreach (var go in list)
                if (go != null) AddStepMarker(MissionMarker.Follow(go.transform, MissionMarker.Kind.Enemy));
            while (true)
            {
                if (CheckFail()) yield break;
                int alive = list.Count(IsAlive);
                if (alive == 0) yield break;
                CurrentObjective = $"{s.text} ({alive})";
                var first = list.FirstOrDefault(IsAlive);
                CurrentTarget = first != null ? first.transform.position : (Vector3?)null;
                yield return null;
            }
        }

        IEnumerator Escape(MissionStep s)
        {
            // allontanati di almeno "radius" metri da tutti i personaggi col tag
            while (true)
            {
                if (CheckFail()) yield break;
                List<GameObject> list;
                if (!m_tagged.TryGetValue(s.tag ?? "", out list)) yield break;
                float min = float.MaxValue;
                foreach (var go in list)
                    if (IsAlive(go))
                        min = Mathf.Min(min, Vector3.Distance(go.transform.position, m_playerPed.transform.position));
                if (min > s.radius) yield break;
                CurrentObjective = $"{s.text} ({Mathf.RoundToInt(min)} / {Mathf.RoundToInt(s.radius)} m)";
                yield return null;
            }
        }

        IEnumerator BetStep(MissionStep s)
        {
            var acts = SalentoActivities.Instance;
            if (acts == null) yield break;

            int minStake = Mathf.Max(10, s.minStake);
            if (Save.money < minStake)
                Save.AddMoney(minStake - Save.money);

            bool done = false;
            CurrentObjective = string.IsNullOrEmpty(s.text) ? "Piazza una scommessa al SalentoBet" : s.text;
            acts.OpenBettingForMission(minStake, CurrentObjective, (won, payout) => done = true);
            while (!done)
            {
                if (CheckFail()) yield break;
                yield return null;
            }
        }

        // ------------------------------------------------------------------ fallimento e pulizia

        bool CheckFail()
        {
            if (m_failReason != null) return true;
            if (m_playerPed == null || m_playerPed.Health <= 0) { Fail("Sei stato messo fuori gioco"); return true; }
            if (m_timerEnd > 0 && Time.time > m_timerEnd) { Fail("Tempo scaduto"); return true; }
            foreach (var tag in m_mustSurvive)
            {
                if (m_tagged.TryGetValue(tag, out var list) && list.Any(go => !IsAlive(go)))
                {
                    var dead = list.First(go => !IsAlive(go));
                    bool isVehicle = dead != null && dead.GetComponent<Car>() != null;
                    Fail(isVehicle ? "Il veicolo è andato distrutto" : "Una persona da proteggere è morta");
                    return true;
                }
            }
            return false;
        }

        void Fail(string reason)
        {
            if (ActiveMission == null || m_failReason != null) return;
            m_failReason = reason;
            onBigMessage("MISSIONE FALLITA", reason);
            if (m_running != null) StopCoroutine(m_running);
            Cleanup();
        }

        void Cleanup()
        {
            ClearStepState();
            foreach (var kv in m_tagged)
                foreach (var go in kv.Value)
                    if (go != null && (m_playerPed == null || m_playerPed.CurrentVehicle == null || m_playerPed.CurrentVehicle.gameObject != go))
                        Destroy(go, 8f);
            m_tagged.Clear();
            m_mustSurvive.Clear();
            m_timerEnd = -1f;
            TimeLeft = -1f;
            m_nextMarkerRefresh = 0f;
            ActiveMission = null;
            m_running = null;
            if (SalentoActivities.Instance != null) SalentoActivities.Instance.CancelMissionBet();
            onDialogueEnd();
        }

        void ClearStepState()
        {
            foreach (var mk in m_stepMarkers) if (mk != null) Destroy(mk.gameObject);
            m_stepMarkers.Clear();
            CurrentObjective = null;
            CurrentTarget = null;
        }

        // ------------------------------------------------------------------ utilità

        Vector3 StepPosition(MissionStep s)
        {
            Vector3 p = string.IsNullOrEmpty(s.poi)
                ? (m_playerPed != null ? m_playerPed.transform.position : Vector3.zero)
                : SalentoWorld.Instance.GetPoi(s.poi);
            return p + new Vector3(s.offset.x, 0, s.offset.y);
        }

        void Tag(string tag, GameObject go, bool mustSurvive)
        {
            if (string.IsNullOrEmpty(tag)) tag = "_";
            if (!m_tagged.TryGetValue(tag, out var list)) m_tagged[tag] = list = new List<GameObject>();
            list.Add(go);
            if (mustSurvive) m_mustSurvive.Add(tag);
        }

        GameObject FirstTagged(string tag) =>
            tag != null && m_tagged.TryGetValue(tag, out var list) ? list.FirstOrDefault(g => g != null) : null;

        void DestroyTag(string tag)
        {
            if (tag == null || !m_tagged.TryGetValue(tag, out var list)) return;
            foreach (var go in list) if (go != null) Destroy(go);
            m_tagged.Remove(tag);
            m_mustSurvive.Remove(tag);
        }

        static bool IsAlive(GameObject go)
        {
            if (go == null) return false;
            var ped = go.GetComponent<Ped>();
            if (ped != null) return ped.Health > 0;
            var v = go.GetComponent<Car>();
            if (v != null) return v.Health > 0;
            return true;
        }

        void AddStepMarker(MissionMarker m) { if (m != null) m_stepMarkers.Add(m); }

        static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0, v.z);
    }
}
