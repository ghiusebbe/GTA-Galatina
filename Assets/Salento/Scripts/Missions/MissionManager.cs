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
    /// Esegue le missioni della storia e le secondarie del Salento.
    /// Gestisce marker di avvio, passi sequenziali, fallimento pulito senza softlock,
    /// despawn sicuro dei veicoli di missione e posizioni bersagli per la minimappa.
    /// </summary>
    public partial class MissionManager : MonoBehaviour
    {
        public static MissionManager Instance { get; private set; }

        public KeyCode startMissionKey = KeyCode.Y;
        public KeyCode skipDialogueKey = KeyCode.Space;
        public float startMarkerRadius = 3f;

        public IReadOnlyList<MissionData> Missions => m_missions;
        public MissionData ActiveMission { get; private set; }
        public MissionData LastFailedMission { get; private set; }
        public string CurrentObjective { get; private set; }
        public Vector3? CurrentTarget { get; private set; }
        public float TimeLeft { get; private set; } = -1f;
        public SalentoSave Save { get; private set; }

        readonly List<MissionData> m_missions = new List<MissionData>();
        readonly Dictionary<string, MissionMarker> m_startMarkers = new Dictionary<string, MissionMarker>();
        readonly Dictionary<string, List<GameObject>> m_tagged = new Dictionary<string, List<GameObject>>();
        readonly HashSet<string> m_mustSurvive = new HashSet<string>();
        readonly List<MissionMarker> m_stepMarkers = new List<MissionMarker>();
        readonly List<Vector3> m_activeEnemyPositions = new List<Vector3>();

        Coroutine m_running;
        Ped m_playerPed;
        bool m_skipRequested;
        string m_activeHostileTag;
        float m_timerEnd = -1f;
        float m_nextMarkerRefresh;
        string m_failReason;
        /// <summary>Personaggio preso con un passo "playAs": se la missione riesce, resta lui anche dopo.</summary>
        int m_playAsOnComplete = -1;

        public MissionData NearbyAvailableMission { get; private set; }

        public event Action<string, string, string> onBigMessage = delegate { };   // titolo, riga sotto, nome in dialetto sopra
        public event Action<DialogueLine> onDialogue = delegate { };
        public event Action onDialogueEnd = delegate { };
        public event Action<string> onSquillo = delegate { };       // chi telefona ("Don Mimmo (al telefono)")

        public void ShowBigMessage(string title, string sub, string sopra = null) => onBigMessage(title, sub, sopra);
        public void ShowSubtitle(DialogueLine line) => onDialogue(line);
        /// <summary>Una telefonata fuori dalle missioni: squilla, poi le battute con ShowSubtitle e "(al telefono)" nel nome, poi si riaggancia.</summary>
        public void Squilla(string chi) => onSquillo(chi);
        public void Riaggancia() => onDialogueEnd();

        /// <summary>Ricarica il salvataggio in memoria (chiamato dopo SalentoSave.Reset).</summary>
        public void ReloadSave()
        {
            Save = SalentoSave.Load();
            m_nextMarkerRefresh = 0f;
        }

        /// <summary>Restituisce la posizione reale del marker di avvio (con offset + FindFreeSpot) per la minimappa.</summary>
        public bool TryGetStartMarkerPosition(string missionId, out Vector3 pos)
        {
            if (missionId != null && m_startMarkers.TryGetValue(missionId, out var mk) && mk != null)
            {
                pos = mk.transform.position;
                return true;
            }
            pos = Vector3.zero;
            return false;
        }

        /// <summary>Elenco live di tutti i nemici/inseguitori vivi nel passo corrente (KillAll / Escape) per la minimappa.</summary>
        public IReadOnlyList<Vector3> GetActiveEnemyPositions()
        {
            m_activeEnemyPositions.Clear();
            if (ActiveMission != null && !string.IsNullOrEmpty(m_activeHostileTag)
                && m_tagged.TryGetValue(m_activeHostileTag, out var list))
            {
                for (int i = 0; i < list.Count; i++)
                    if (IsAlive(list[i]))
                        m_activeEnemyPositions.Add(list[i].transform.position);
            }
            return m_activeEnemyPositions;
        }

        void Awake()
        {
            Instance = this;
            Save = SalentoSave.Load();
            CambiLuogo.Compiuta = id => Save != null && Save.IsCompleted(id);
            LoadMissions();
        }

        void OnDestroy()
        {
            if (Instance != this) return;
            Instance = null;
            CambiLuogo.Compiuta = null;
        }

        void LoadMissions()
        {
            if (Gym.Attiva) return;     // le stanze di prova hanno le loro scene (GymStanze)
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

            // Evita conflitto con il freno a mano in auto (Space) e con i menu aperti:
            // Invio/Backspace saltano sempre il dialogo; Space solo a piedi e senza UI aperta.
            if (!PlayerController.UiOpen)
            {
                var ped = Ped.Instance;
                bool inCar = ped != null && ped.IsInVehicle;
                if (Salento.Core.Comandi.Giu(KeyCode.Return) || Salento.Core.Comandi.Giu(KeyCode.Backspace)
                    || (!inCar && Salento.Core.Comandi.Giu(skipDialogueKey)))
                {
                    m_skipRequested = true;
                    m_saltaScena = m_vista && PlayerController.CutsceneActive;      // già vista a un tentativo prima: via tutta
                }

                // Sincronizza l'arma equipaggiata nel salvataggio
                if (ped != null && !ped.IsDead && Save != null && ped.Weapon != Save.equippedWeapon && Save.HasWeapon(ped.Weapon))
                    Save.SetEquippedWeapon(ped.Weapon);
                if (ped != null && ped.CurrentVehicle != null) m_ultimoMezzo = ped.CurrentVehicle;
            }
            if (m_saltaScena) m_skipRequested = true;

            if (ActiveMission == null)
            {
                if (Time.time >= m_nextMarkerRefresh)
                {
                    m_nextMarkerRefresh = Time.time + 1.0f;
                    RefreshStartMarkers();
                }
                NearbyAvailableMission = PlayerController.UiOpen ? null : FindNearbyMission();
                if (NearbyAvailableMission != null && Salento.Core.Comandi.Giu(startMissionKey))
                    StartMission(NearbyAvailableMission);
            }
            else
            {
                NearbyAvailableMission = null;
                TimeLeft = m_timerEnd > 0 ? Mathf.Max(0f, m_timerEnd - Time.time) : -1f;
            }
        }

        int m_markerGeometry = -1;

        void RefreshStartMarkers()
        {
            var world = SalentoWorld.Instance;
            // un paese è stato caricato o scaricato: i segnali si ripiazzano (FindFreeSpot vede i muri nuovi)
            if (world.GeometryVersion != m_markerGeometry)
            {
                m_markerGeometry = world.GeometryVersion;
                foreach (var mk in m_startMarkers.Values) if (mk != null) Destroy(mk.gameObject);
                m_startMarkers.Clear();
            }
            foreach (var m in m_missions)
            {
                bool available = IsAvailable(m);
                m_startMarkers.TryGetValue(m.id, out var marker);
                if (available && marker == null)
                {
                    if (!world.TryGetPoi(m.startPoi, out Vector3 poiPos, out _))
                    {
                        Debug.LogWarning($"[Salento] POI avvio '{m.startPoi}' mancante per missione '{m.id}'");
                        continue;
                    }
                    Vector3 p = world.FindFreeSpot(poiPos + new Vector3(m.startOffset.x, 0, m.startOffset.y), 1f);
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
            if (ped == null || ped.IsDead || SalaSlotInterno.Dentro) return null;   // dalla sala slot sotto terra no
            // il cerchio più vicino, non il primo dell'elenco: dove due si toccano si sceglie camminando sull'uno o sull'altro
            Vector3 io = Flat(ped.transform.position);
            string vicina = null;
            float meglio = startMarkerRadius + 1f;
            foreach (var kv in m_startMarkers)
            {
                if (kv.Value == null) continue;
                float d = Vector3.Distance(io, Flat(kv.Value.transform.position));
                if (d < meglio) { meglio = d; vicina = kv.Key; }
            }
            return vicina != null ? m_missions.First(m => m.id == vicina) : null;
        }

        public void StartMission(MissionData mission)
        {
            if (ActiveMission != null || mission == null) return;
            var ped = Ped.Instance;
            if (ped == null || ped.IsDead) return;
            SegnaInizio(mission, ped);
            onDialogueEnd();                                // chi parlava per conto suo, o era al telefono, smette
            ActiveMission = mission;
            LastFailedMission = null;
            Finita = null;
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
            m_playAsOnComplete = -1;
            m_stepIndex = 0;
            m_vista = m_saltaScena = false;
            Looks.SetPlayerCharacter(mission.playAs);   // le missioni di Uccio si giocano con Uccio anche dopo il finale
            onBigMessage(mission.title, "", mission.dialectTitle);

            // Controlla fallimento anche durante la schermata titolo iniziale di 2.5 s
            float titleEnd = Time.time + 2.5f;
            while (Time.time < titleEnd)
            {
                if (CheckFail()) yield break;
                yield return null;
            }

            m_prespawned.Clear();
            CompletaCast(mission);
            for (int si = 0; si < mission.steps.Count; si++)
            {
                m_stepIndex = si;
                m_vista = si < m_inizio.visto;
                m_saltaScena = false;
                m_inizio.visto = Mathf.Max(m_inizio.visto, si);
                var step = mission.steps[si];
                if (m_failReason != null) break;
                IEnumerator routine = null;
                // chi aspetta all'arrivo (spawn subito dopo il goto) viene messo lì prima, mentre il giocatore è lontano:
                // così non compare dal nulla davanti alla telecamera
                m_spawnAhead.Clear();
                if (step.type == "goto" || step.type == "deliver")
                    for (int k = si + 1; k < mission.steps.Count && (mission.steps[k].type == "spawnPeds" || mission.steps[k].type == "spawnVehicle"); k++)
                        m_spawnAhead.Add(mission.steps[k]);
                try { routine = RunStep(step); }
                catch (Exception e) { Debug.LogException(e); }
                if (routine != null)
                    yield return routine;
                ClearStepState();
            }

            if (m_failReason != null)
                yield break; // Fail() ha già fatto pulizia

            // Completata! Il titolo passa un attimo sul gioco, poi MissionHUD.Compiuta.cs apre il riepilogo: anche la frase finale (outro) si legge lì
            if (m_playAsOnComplete >= 0) Save.playerModel = m_playAsOnComplete;
            bool primaVolta = !Save.IsCompleted(mission.id);
            Save.Complete(mission.id, mission.reward);
            SalentoAudio.PlayUi("ui_ok");
            WantedSystem.ClearWanted(subito: false);   // le Gazzelle se ne vanno, non spariscono davanti agli occhi
            int reward = mission.reward;
            string titolo = string.IsNullOrEmpty(mission.dialectTitle) ? mission.title : mission.dialectTitle;
            var esito = RaccontaCompiuta(mission, primaVolta);
            Cleanup(clearDialogue: false);
            Finita = esito;
            onBigMessage("Missione compiuta", reward > 0 ? "+" + Hud.Euro(reward) : "", titolo);
        }

        // Ogni passo è una coroutine che termina quando l'obiettivo è raggiunto.
        IEnumerator RunStep(MissionStep s)
        {
            CurrentObjective = s.text;

            switch (s.type)
            {
                case "dialogue":
                    return Scene(s);

                case "message":
                    onBigMessage(s.text, "", null);
                    CurrentObjective = null;
                    return WaitSeconds(s.seconds > 0 ? s.seconds : 3f);

                case "wait":
                    return WaitSeconds(s.seconds);

                case "goto":
                case "deliver":
                    return GoTo(s, SalentoWorld.Instance.FindFreeSpot(StepPosition(s), s.radius > 4f ? 1.5f : 1f));

                case "spawnVehicle" when m_prespawned.Contains(s):
                    return null;

                case "spawnPeds" when m_prespawned.Contains(s):
                    Wake(s);   // erano già lì ad aspettare: ora fanno quello che devono
                    return null;

                case "spawnVehicle":
                {
                    Vector3 p = SalentoWorld.Instance.FindFreeSpot(StepPosition(s), 2.6f);
                    var v = Car.Create(s.model, p, Quaternion.Euler(0, s.heading, 0));
                    v.chiusaAChiave = s.locked;
                    v.nonRubata = true;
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
                    return ProtectStep(s);

                case "escape":
                    return Escape(s);

                case "chase":    // auto di scagnozzi che inseguono e sparano (MissionManager.Chase.cs)
                    return Chase(s);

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
                        Save.SetEquippedWeapon(s.weapon);
                        var w = Weapons.Get(s.weapon);
                        string how = Tocco.Mostra       // col tocco non ci sono tasti da nominare: i pulsanti, e il disegno dell'arma in alto
                            ? (w.IsFirearm ? "Mira e spara coi pulsanti" : "Colpisci col pulsante") + " · Tocca l'arma in alto per cambiarla"
                            : w.IsFirearm
                            ? "[Click dx] Mira · [Click sx] Spara · [Q / 1-6] Cambia arma"
                            : "[Click sx] Colpisci · [Click dx] Mira · [Q / 1-6] Cambia arma";
                        onBigMessage(w.name, how, "Arma nuova");
                    }
                    return null;

                case "attack":   // i personaggi col tag (magari appena usati in una scena) attaccano il giocatore
                    if (m_tagged.TryGetValue(s.tag ?? "", out var atk))
                        foreach (var go in atk)
                        {
                            var ai = go != null ? go.GetComponent<PedAI>() : null;
                            if (ai != null && m_playerPed != null) ai.StartChasing(m_playerPed);
                        }
                    return null;

                case "despawn":
                    DestroyTag(s.tag);
                    return null;

                case "incendio":   // il luogo diventa com'è dopo la missione e i suoi fuochi si accendono; "despawn" col tag li spegne
                {
                    var fuoco = CambiLuogo.Incendia(s.poi, ActiveMission.id);
                    if (fuoco != null) Tag(s.tag, fuoco.gameObject, false);
                    else Debug.LogWarning($"[Salento] incendio: '{s.poi}' non ha 'cambi' con 'fuochi' per la missione '{ActiveMission.id}'");
                    return null;
                }

                case "fuochiArtificio":   // la festa: si spara dal punto dato fino a fine missione (o al "despawn" del tag), poi gran finale
                    Tag(s.tag, FuochiArtificio.Accendi(StepPosition(s)).gameObject, false);
                    return null;

                case "scoppio":   // una carica che salta nel punto (bancomat, cassaforte): botto, fuoco e danni entro "radius" metri
                    Car.Scoppio(StepPosition(s) + Vector3.up * 0.8f, s.radius > 0f ? s.radius : 7f, m_playerPed, this);
                    return null;

                case "bet":
                    return BetStep(s);

                case "playAs":
                    PlayAs(s);
                    return null;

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
                float d = line.Durata;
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

        IEnumerator ProtectStep(MissionStep s)
        {
            bool addedTemp = !string.IsNullOrEmpty(s.tag) && !m_mustSurvive.Contains(s.tag);
            if (addedTemp) m_mustSurvive.Add(s.tag);
            float end = Time.time + s.seconds;
            while (Time.time < end)
            {
                if (CheckFail()) yield break;
                yield return null;
            }
            if (addedTemp) m_mustSurvive.Remove(s.tag);
        }

        readonly HashSet<MissionStep> m_prespawned = new HashSet<MissionStep>();
        readonly List<MissionStep> m_spawnAhead = new List<MissionStep>();

        IEnumerator GoTo(MissionStep s, Vector3 target)
        {
            CurrentTarget = target;
            AddStepMarker(MissionMarker.Create(target, s.radius, MissionMarker.Kind.Destination, null));
            var ahead = new List<MissionStep>(m_spawnAhead);
            while (true)
            {
                if (CheckFail()) yield break;
                var ped = m_playerPed;
                if (ahead.Count > 0 && Vector3.Distance(Flat(ped.transform.position), Flat(target)) < 90f)
                {
                    foreach (var a in ahead)
                    {
                        if (a.type == "spawnPeds") SpawnPeds(a, idleOnly: true); else RunStep(a);
                        m_prespawned.Add(a);
                    }
                    ahead.Clear();
                }
                bool requiresVehicle = !string.IsNullOrEmpty(s.vehicleTag);
                GameObject reqCar = requiresVehicle ? FirstTagged(s.vehicleTag) : null;
                if (requiresVehicle && !IsAlive(reqCar))
                {
                    Fail("Il veicolo della missione è andato distrutto", Causa.Veicolo);
                    yield break;
                }
                bool inRequiredVehicle = !requiresVehicle
                    || (ped.CurrentVehicle != null && reqCar == ped.CurrentVehicle.gameObject);
                if (inRequiredVehicle && Vector3.Distance(Flat(ped.transform.position), Flat(target)) < s.radius)
                {
                    if (!s.passaggio) Sbarca();
                    yield break;
                }
                if (!inRequiredVehicle)
                    CurrentObjective = "Torna sul veicolo!";
                else
                    CurrentObjective = s.text;
                yield return null;
            }
        }

        IEnumerator EnterVehicle(MissionStep s)
        {
            var vgo = FirstTagged(s.tag);
            if (!IsAlive(vgo))
            {
                Fail("Il veicolo della missione è andato distrutto", Causa.Veicolo);
                yield break;
            }
            var chiusa = vgo.GetComponent<Car>();
            if (chiusa != null) chiusa.chiusaAChiave = false;   // le chiavi adesso ci sono
            AddStepMarker(MissionMarker.Follow(vgo.transform, MissionMarker.Kind.Vehicle));
            while (true)
            {
                if (CheckFail()) yield break;
                vgo = FirstTagged(s.tag);
                if (!IsAlive(vgo))
                {
                    Fail("Il veicolo è andato distrutto", Causa.Veicolo);
                    yield break;
                }
                CurrentTarget = vgo.transform.position;
                if (m_playerPed.CurrentVehicle != null && m_playerPed.CurrentVehicle.gameObject == vgo)
                {
                    Imbarca(m_playerPed.CurrentVehicle);
                    yield break;
                }
                yield return null;
            }
        }

        void Wake(MissionStep s)
        {
            if (m_playerPed == null || !m_tagged.TryGetValue(s.tag ?? "_", out var list)) return;
            foreach (var go in list)
            {
                var ai = go != null ? go.GetComponent<PedAI>() : null;
                if (ai == null) continue;
                if (s.behaviour == "hostile") ai.StartChasing(m_playerPed);
                else if (s.behaviour == "ally") ai.Recruit(m_playerPed);
            }
        }

        void SpawnPeds(MissionStep s, bool idleOnly = false)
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
                if (!string.IsNullOrEmpty(s.andatura))
                    ped.Andatura = Andature.Trova(s.andatura);

                switch (idleOnly ? "idle" : s.behaviour)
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
            if (!m_tagged.TryGetValue(s.tag ?? "", out list))
            {
                Debug.LogWarning($"[Salento] KillAll: tag '{s.tag}' non trovato.");
                yield break;
            }
            m_activeHostileTag = s.tag;
            foreach (var go in list)
                if (IsAlive(go)) AddStepMarker(MissionMarker.Follow(go.transform, MissionMarker.Kind.Enemy));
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
            m_activeHostileTag = s.tag;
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
            // a ogni passo "bet": senza i soldi della puntata il pannello della missione non si può chiudere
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
            if (SalentoGame.InArresto) { Fail("Ti hanno arrestato", Causa.Arresto); return true; }
            if (m_playerPed == null || m_playerPed.Health <= 0) { Fail("Sei stato messo fuori gioco", Causa.Morte); return true; }
            if (m_timerEnd > 0 && Time.time > m_timerEnd) { Fail("Tempo scaduto", Causa.Tempo); return true; }
            foreach (var tag in m_mustSurvive)
            {
                if (m_tagged.TryGetValue(tag, out var list) && list.Any(go => !IsAlive(go)))
                {
                    var dead = list.First(go => !IsAlive(go));
                    bool isVehicle = dead != null && dead.GetComponent<Car>() != null;
                    Fail(isVehicle ? "Il veicolo è andato distrutto" : "Una persona da proteggere è morta", isVehicle ? Causa.Veicolo : Causa.Persona);
                    return true;
                }
            }
            return false;
        }

        /// <param name="causa">Null: l'ha lasciata il giocatore, e allora non si chiede se vuole riprovare.</param>
        void Fail(string reason, Causa? causa = null)
        {
            if (ActiveMission == null || m_failReason != null) return;
            LastFailedMission = ActiveMission;
            Finita = causa.HasValue ? Racconta(reason, causa.Value) : null;
            m_failReason = reason;
            // le Gazzelle se ne vanno, non spariscono davanti agli occhi; durante l'arresto l'agente resta addosso (pulisce SalentoGame)
            if (!SalentoGame.InArresto) WantedSystem.ClearWanted(subito: false);
            onBigMessage("Missione fallita", reason, null);
            if (m_running != null) StopCoroutine(m_running);
            Cleanup(clearDialogue: true);
        }

        void Cleanup(bool clearDialogue)
        {
            ClearStepState();
            Sbarca();
            m_vista = m_saltaScena = false;
            m_avanzi.Clear();
            foreach (var kv in m_tagged)
                foreach (var go in kv.Value)
                {
                    if (go == null) continue;
                    m_avanzi.Add(go);
                    if (!Incendio.Spegni(go) && !FuochiArtificio.Spegni(go)) StartCoroutine(DespawnWhenUnoccupied(go, 8f));
                }
            CambiLuogo.FineMissione();
            m_tagged.Clear();
            m_mustSurvive.Clear();
            m_timerEnd = -1f;
            TimeLeft = -1f;
            m_nextMarkerRefresh = 0f;
            ActiveMission = null;
            m_running = null;
            if (Save != null) Looks.SetPlayerCharacter(Save.playerModel);   // fuori missione torna chi dice il salvataggio
            if (SalentoActivities.Instance != null) SalentoActivities.Instance.CancelMissionBet();
            BattutaInCorso = null;
            if (clearDialogue) onDialogueEnd();
            SmettonoTutti();
            if (PlayerController.CutsceneActive)
            {
                PlayerController.CutsceneActive = false;
                foreach (var p in m_sceneWalk.Keys) if (p != null) p.Movement = Vector3.zero;
                m_sceneWalk.Clear();
                RidaiAndature();
            }
        }

        IEnumerator DespawnWhenUnoccupied(GameObject go, float delay)
        {
            yield return new WaitForSeconds(delay);
            while (go != null)
            {
                var p = Ped.Instance;
                // Non distrugge mai il veicolo finché il giocatore è seduto dentro o vicinissimo!
                bool playerUsing = p != null && p.CurrentVehicle != null && p.CurrentVehicle.gameObject == go;
                if (!playerUsing)
                {
                    Destroy(go);
                    yield break;
                }
                yield return new WaitForSeconds(2f);
            }
        }

        void ClearStepState()
        {
            foreach (var mk in m_stepMarkers) if (mk != null) Destroy(mk.gameObject);
            m_stepMarkers.Clear();
            CurrentObjective = null;
            CurrentTarget = null;
            m_activeHostileTag = null;
        }

        /// <summary>
        /// Passo "playAs": da qui si gioca con un altro personaggio (model di personaggi.json; 0 = Uccio).
        /// Con "poi" il giocatore riparte da lì (dove stava il personaggio, tolto prima con "despawn").
        /// Se la missione riesce il cambio resta nel salvataggio; se fallisce torna chi era.
        /// </summary>
        void PlayAs(MissionStep s)
        {
            int model = Mathf.Max(0, s.model);
            if (!Looks.SetPlayerCharacter(model))
            {
                Debug.LogWarning($"[Salento] playAs: personaggio {model} non trovato in personaggi.json.");
                return;
            }
            m_playAsOnComplete = model;
            if (!string.IsNullOrEmpty(s.poi) && m_playerPed != null && !m_playerPed.IsInVehicle)
            {
                Vector3 p = SalentoWorld.Instance.FindFreeSpot(StepPosition(s), 0.8f) + Vector3.up * 0.2f;
                var cc = m_playerPed.GetComponent<CharacterController>();
                if (cc != null) cc.enabled = false;
                m_playerPed.transform.SetPositionAndRotation(p, Quaternion.Euler(0, s.heading, 0));
                if (cc != null) cc.enabled = true;
            }
            if (!string.IsNullOrEmpty(s.text)) onBigMessage(s.text, "", null);
        }

        // ------------------------------------------------------------------ utilità

        Vector3 StepPosition(MissionStep s)
        {
            Vector3 p;
            if (string.IsNullOrEmpty(s.poi))
                p = m_playerPed != null ? m_playerPed.transform.position : Vector3.zero;
            else if (!SalentoWorld.Instance.TryGetPoi(s.poi, out p, out _))
            {
                Debug.LogWarning($"[Salento] POI passo '{s.poi}' non trovato, uso posizione giocatore.");
                p = m_playerPed != null ? m_playerPed.transform.position : Vector3.zero;
            }
            else
                return Rilievo.A(p + new Vector3(s.offset.x, 0, s.offset.y));   // il luogo spostato: alla quota del terreno lì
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
            foreach (var go in list)
            {
                if (go == null || Incendio.Spegni(go) || FuochiArtificio.Spegni(go)) continue;   // finiscono da soli, piano
                var p = Ped.Instance;
                if (p != null && p.CurrentVehicle != null && p.CurrentVehicle.gameObject == go)
                    p.ExitVehicle();
                Destroy(go);
            }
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
