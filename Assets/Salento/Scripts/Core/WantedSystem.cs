using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Sistema Ricercato stile GTA (1–5 stelle) con pattuglie dei Carabinieri (Alfa Remo 157 blu notte
    /// con lampeggianti blu/rossi e sirena bitonale italiana, guidate da VehicleAI in modalità Pursuit
    /// e agenti in divisa model 281 / carabiniere_01..05.fbx).
    /// Non scatta durante scontri legittimi contro nemici ostili delle missioni.
    /// </summary>
    public class WantedSystem : MonoBehaviour
    {
        public static WantedSystem Instance { get; private set; }

        public const int OfficerModel = 281;     // carabiniere di pattuglia: faccia a caso fra carabiniere_01..05 (personaggi.json)
        public const int PatrolCarModel = 414;   // Alfa Remo 157 "Gazzella": livrea blu, tetto bianco e banda rossa già nel modello

        public int Stars { get; private set; }
        public bool IsEscaping { get; private set; }
        /// <summary>Con una stella sola i Carabinieri sono a mani nude: ti corrono dietro per arrestarti, non sparano.</summary>
        public static bool SoloArresto => Instance != null && Instance.Stars == 1;
        const float TempoArresto = 1.2f;   // secondi con l'agente addosso prima delle manette
        float m_presoDa = -1f;

        /// <summary>Popola la lista con le posizioni delle pattuglie Carabinieri attive (per la minimappa, zero allocazioni).</summary>
        public static void FillPatrolPositions(List<Vector3> results)
        {
            results.Clear();
            if (Instance == null || Instance.Stars == 0) return;   // a stelle finite le Gazzelle che se ne vanno non ti cercano più
            var list = Instance.m_patrols;
            for (int i = 0; i < list.Count; i++)
            {
                var u = list[i];
                if (u.officer != null && u.officer.MyPed != null && !u.officer.MyPed.IsDead)
                    results.Add(u.officer.transform.position);
                else if (u.car != null && !u.car.IsWrecked)
                    results.Add(u.car.transform.position);
            }
        }

        class PatrolUnit
        {
            public Car car;
            public VehicleAI ai;
            public PedAI officer;
            public CarabinieriLightbar lightbar;
            public bool dismounted;
            public bool blocco;   // posto di blocco: resta di traverso sulla strada finché il giocatore non arriva
            public bool congedata;   // stelle finite: sirena spenta, torna nel traffico e sparisce appena nessuno la guarda
            public float tornaDa = -1f;   // da quando l'agente congedato cammina verso la sua Gazzella
            public float stuckSince = -1f;
        }

        readonly List<PatrolUnit> m_patrols = new List<PatrolUnit>();
        readonly System.Random m_rng = new System.Random(112112);

        float m_lastCrimeTime;
        float m_lastSeenTime;
        Vector3 m_lastKnownPos;   // dove i Carabinieri sanno che sei (reato o ultimo avvistamento)
        Car m_vistoIn;            // il mezzo su cui ti hanno visto l'ultima volta (null = a piedi)
        float m_nextBloccoAt;

        /// <summary>Sei su un mezzo diverso da quello che cercano (cambiato fuori vista): ti riconoscono solo da vicino.</summary>
        public bool Camuffato
        {
            get
            {
                var c = Ped.Instance != null ? Ped.Instance.CurrentVehicle : null;
                return c != null && c != m_vistoIn && c.Model != PatrolCarModel;
            }
        }

        /// <summary>Auto riverniciata in officina: se nessuno ti sta guardando, i Carabinieri ti perdono.</summary>
        public static bool Riverniciata()
        {
            if (Instance == null || Instance.Stars == 0 || Time.time - Instance.m_lastSeenTime < 1.5f) return false;
            ClearWanted(subito: false);
            return true;
        }
        const float FleeDistance = 60f;    // per seminarli bisogna allontanarsi da lì, non basta restare fermi
        const float GiveUpTime = 90f;      // ma se in 90 s nessuno riesce a vederti, si arrendono comunque
        float m_nextSpawnAt;
        float m_nextCheckAt;

        GUIStyle m_starStyle, m_labelStyle;
        /// <summary>Dove finisce il blocco vita e soldi dell'HUD (lo scrive MissionHUD): le stelle vanno lì sotto.</summary>
        public static float HudTop = 104f;
        /// <summary>Prima riga libera sotto le stelle, per timer e lavori.</summary>
        public static float HudSotto => HudTop + (Instance != null && Instance.Stars > 0 ? 80f * Mathf.Clamp(Screen.height / 720f, 1f, 1.8f) : 0f);

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(this); return; }
            Instance = this;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        /// <summary>Segnala un reato del giocatore (civile colpito/ucciso, furto con testimoni, attacco a un agente).</summary>
        public static void ReportCrime(int minStars, bool forceIncrement = false)
        {
            if (Instance == null) return;
            var player = Ped.Instance;
            if (player == null || player.IsDead) return;

            int next = forceIncrement ? Mathf.Max(Instance.Stars + 1, minStars) : Mathf.Max(Instance.Stars, minStars);
            next = Mathf.Clamp(next, 0, 5);
            if (next > Instance.Stars)
            {
                Instance.Stars = next;
                SalentoAudio.PlayUi("ui_ok");
            }
            Instance.m_lastCrimeTime = Time.time;
            Instance.m_lastSeenTime = Time.time;
            Instance.m_lastKnownPos = player.transform.position;
            Instance.m_vistoIn = player.CurrentVehicle;
            Instance.IsEscaping = false;
        }

        /// <summary>Chiamato da Ped.Damage quando un NPC subisce danni dal giocatore.</summary>
        public static void NotifyPedHarmed(Ped victim, Ped attacker, bool killed)
        {
            if (Instance == null || victim == null || attacker == null || attacker != Ped.Instance || victim == attacker)
                return;

            // i militari dell'aeroporto: la caccia grossa parte subito
            if (victim.GetComponent<MilitareTag>() != null)
            {
                ReportCrime(killed ? 4 : 3);
                return;
            }

            // Gli agenti Carabinieri fanno salire subito la ricercatezza
            if (victim.Model == OfficerModel && victim.GetComponent<PatrolOfficerTag>() != null)
            {
                ReportCrime(killed ? 3 : 2, forceIncrement: killed);
                return;
            }

            // Ignora nemici ostili delle missioni e bersagli delle taglie del Maresciallo Greco
            if (victim.GetComponent<BountyTargetTag>() != null) return;
            var pedAi = victim.GetComponent<PedAI>();
            if (pedAi != null && pedAi.mode == PedAI.Mode.Hostile) return;

            ReportCrime(killed ? 2 : 1, forceIncrement: killed);
        }

        /// <summary>Chiamato quando il giocatore ruba un'auto con un guidatore a bordo.</summary>
        public static void NotifyCarStolen(Ped previousDriver)
        {
            if (Instance == null || previousDriver == null || previousDriver == Ped.Instance) return;
            var pedAi = previousDriver.GetComponent<PedAI>();
            if (pedAi != null && pedAi.mode == PedAI.Mode.Hostile) return;
            // rubare la Gazzella ai Carabinieri vale subito 2 stelle
            // il derubato dà la targa: su quell'auto non sei camuffato. Vale solo se non ti cercavano già o se ti
            // stanno guardando; chi è in fuga fuori vista può ancora seminarli cambiando auto.
            bool nota = Instance.Stars == 0 || Time.time - Instance.m_lastSeenTime < 4f;
            ReportCrime(previousDriver.GetComponent<PatrolOfficerTag>() != null ? 2 : 1, forceIncrement: false);
            if (nota) Instance.m_vistoIn = previousDriver.CurrentVehicle;
        }

        /// <summary>Qualcun altro (i militari della base) tiene d'occhio il giocatore: niente fuga finché dura.</summary>
        public static void Avvistato()
        {
            var io = Ped.Instance;
            if (Instance == null || Instance.Stars == 0 || io == null) return;
            Instance.m_lastSeenTime = Time.time;
            Instance.m_lastKnownPos = io.transform.position;
            Instance.m_vistoIn = io.CurrentVehicle;
            Instance.IsEscaping = false;
        }

        /// <summary>Azzera le stelle. subito = le Gazzelle spariscono all'istante (morte, arresto: lo schermo cambia);
        /// altrimenti spengono la sirena, se ne vanno per strada e spariscono quando nessuno le guarda.</summary>
        public static void ClearWanted(bool subito = true)
        {
            if (Instance == null) return;
            Instance.Stars = 0;
            Instance.IsEscaping = false;
            Instance.m_presoDa = -1f;
            if (subito) Instance.CleanupAllPatrols();
            else Instance.m_nextCheckAt = 0f;   // il congedo parte al prossimo giro, non fra mezzo secondo
        }

        void Update()
        {
            var world = SalentoWorld.Instance;
            var player = Ped.Instance;
            if (world == null || !world.IsBuilt || player == null) return;

            // Se il giocatore muore, azzera la ricercatezza
            if (player.IsDead)
            {
                if (Stars > 0 || m_patrols.Count > 0) ClearWanted();
                return;
            }

            if (Stars == 0)
            {
                // le Gazzelle se ne vanno per strada e spariscono solo fuori vista, non davanti agli occhi
                if (m_patrols.Count > 0 && Time.time >= m_nextCheckAt)
                {
                    m_nextCheckAt = Time.time + 0.5f;
                    for (int i = m_patrols.Count - 1; i >= 0; i--)
                        if (!Congeda(m_patrols[i], player.transform.position)) m_patrols.RemoveAt(i);
                }
                return;
            }

            if (Time.time < m_nextCheckAt) return;
            m_nextCheckAt = Time.time + 0.5f;

            Vector3 pPos = player.transform.position;
            bool playerSpotted = false, preso = false;
            bool camuffato = Camuffato;
            float vista = camuffato ? 22f : 68f;

            // Aggiorna pattuglie esistenti
            for (int i = m_patrols.Count - 1; i >= 0; i--)
            {
                var u = m_patrols[i];
                bool carGone = u.car == null || u.car.IsWrecked;
                bool offGone = u.officer == null || u.officer.MyPed == null || u.officer.MyPed.IsDead;

                // agente morto: lo slot si libera (altrimenti nessuna nuova pattuglia arriva più); la Gazzella resta lì
                if (offGone)
                {
                    if (u.ai != null) Destroy(u.ai);
                    ParkedVehicles.Abbandonata(u.car);   // sparisce quando il giocatore è lontano
                    m_patrols.RemoveAt(i);
                    continue;
                }

                // se ne stava andando e le stelle sono tornate: riparte all'inseguimento
                if (u.congedata)
                {
                    u.congedata = false;
                    u.tornaDa = -1f;
                    if (u.lightbar != null) u.lightbar.Spenta = false;
                    u.dismounted = !u.officer.MyPed.IsInVehicle;
                    if (u.dismounted) u.officer.StartChasing(player);
                    else if (u.ai != null) u.ai.SetPursuit(player.transform, Mathf.Clamp01(0.65f + Stars * 0.08f));
                }

                Vector3 unitPos = u.officer.transform.position;
                float dist = Vector3.Distance(unitPos, pPos);

                // Troppo lontana: despawna per lasciare spazio a pattuglie vicine
                if (dist > 260f)
                {
                    DespawnUnit(u);
                    m_patrols.RemoveAt(i);
                    continue;
                }

                // Linea di vista sul giocatore
                if (dist < vista && HasLineOfSight(unitPos + Vector3.up * 1.5f, pPos + Vector3.up * 1.2f, player.transform, u.car))
                {
                    playerSpotted = true;
                }

                u.officer.MyPed.Weapon = WeaponForStars(Stars);   // le stelle cambiano anche mentre ti insegue
                // un agente a piedi ti è addosso (o accanto all'auto ferma)
                if (Stars == 1 && !u.officer.MyPed.IsInVehicle && u.officer.mode == PedAI.Mode.Hostile
                    && dist < (player.IsInVehicle ? 3.5f : 2.2f)
                    && (!player.IsInVehicle || Mathf.Abs(player.CurrentVehicle.Speed) < 2f)
                    && HasLineOfSight(unitPos + Vector3.up * 1.5f, pPos + Vector3.up * 1.2f, player.transform, u.car))
                    preso = true;

                // posto di blocco: l'agente aspetta accanto alla Gazzella e si muove solo quando gli arrivi addosso
                if (u.blocco)
                {
                    if (dist < 45f) { u.blocco = false; u.officer.StartChasing(player); }
                }
                // Agente a piedi senza ordini (gli hanno rubato la Gazzella, o è sceso da solo): insegue il giocatore
                else if (!u.dismounted && !u.officer.MyPed.IsInVehicle)
                {
                    u.dismounted = true;
                    if (u.ai != null) Destroy(u.ai);
                    u.officer.StartChasing(player);
                }
                // Se la pattuglia è vicina al giocatore, l'agente scende e insegue (solo ad auto quasi ferma)
                else if (!u.dismounted && u.officer.MyPed.IsInVehicle)
                {
                    // Gazzella incastrata (vicoli, muri): fuori vista la si sostituisce con una nuova su strada,
                    // in vista l'agente scende e continua a piedi
                    bool stuck = u.car != null && Mathf.Abs(u.car.Speed) < 1f;
                    if (!stuck) u.stuckSince = -1f;
                    else if (u.stuckSince < 0f) u.stuckSince = Time.time;
                    bool longStuck = u.stuckSince > 0f && Time.time - u.stuckSince > 6f;
                    if (longStuck && dist > 40f && !TrafficManager.IsVisible(u.car.transform.position))
                    {
                        DespawnUnit(u);
                        m_patrols.RemoveAt(i);
                        continue;
                    }
                    float dismountDist = longStuck ? 60f : player.IsInVehicle ? 11f : 18f;
                    bool carSlow = u.car == null || Mathf.Abs(u.car.Speed) < 5f;
                    if (dist < dismountDist && carSlow)
                    {
                        u.dismounted = true;
                        u.officer.MyPed.ExitVehicle();
                        u.officer.StartChasing(player);
                        if (u.ai != null) Destroy(u.ai);
                    }
                }
                // Se il giocatore scappa lontano in auto, l'agente a piedi rimonta se ha ancora la Gazzella vicina
                else if (u.dismounted && !u.blocco && !carGone && u.car.Driver == null && dist > 38f)
                {
                    if (Vector3.Distance(u.officer.transform.position, u.car.transform.position) < 16f)
                    {
                        Rimonta(u);
                        u.ai.SetPursuit(player.transform, Mathf.Clamp01(0.65f + Stars * 0.08f));
                    }
                }
            }

            if (!preso) m_presoDa = -1f;
            else if (m_presoDa < 0f) m_presoDa = Time.time;
            else if (Time.time - m_presoDa >= TempoArresto) { SalentoGame.Arresta(); return; }

            if (playerSpotted)
            {
                m_lastSeenTime = Time.time;
                m_lastKnownPos = pPos;
                m_vistoIn = player.CurrentVehicle;
                IsEscaping = false;
            }
            else
            {
                float hideDuration = (16f + Stars * 4f) * (camuffato ? 0.5f : 1f);
                float unseen = Time.time - m_lastSeenTime;
                // in fuga solo se nessuno ti vede E ti sei allontanato da dove ti cercano: chi resta sul posto
                // continua a ricevere pattuglie (prima bastavano 4 s senza volanti arrivate per fermarle tutte)
                Vector3 fled = pPos - m_lastKnownPos; fled.y = 0f;
                IsEscaping = unseen > 4f && (camuffato || fled.sqrMagnitude > FleeDistance * FleeDistance || unseen > GiveUpTime);
                if (IsEscaping && unseen >= hideDuration)
                {
                    // Fuga riuscita! Scende di una stella alla volta (o azzera se lontano)
                    Stars = Mathf.Max(0, Stars - 1);
                    m_lastSeenTime = Time.time - hideDuration * 0.45f;
                    if (Stars == 0)
                    {
                        IsEscaping = false;
                        m_nextCheckAt = 0f;   // seminati: le Gazzelle rimaste se ne vanno (ramo "Stars == 0" qui sopra)
                        return;
                    }
                }
            }

            // Genera nuove pattuglie fino al massimo per il livello stelle corrente
            // dentro la base sparano i militari: le Gazzelle aspettano fuori dalla rete
            // mentre il giocatore è nascosto non arrivano pattuglie nuove che sanno già dov'è
            int maxPatrols = Mathf.Clamp(Stars, 1, 4);
            if (!IsEscaping && !ZonaMilitare.Allarme && m_patrols.Count < maxPatrols && Time.time >= m_nextSpawnAt)
            {
                if (TrySpawnPatrol(player))
                    m_nextSpawnAt = Time.time + Mathf.Max(3.5f, 9f - Stars * 1.2f);
                else
                    m_nextSpawnAt = Time.time + 2f;
            }

            // da 3 stelle: un posto di blocco sulla strada davanti a chi scappa in auto (uno alla volta)
            if (Stars >= 3 && !IsEscaping && player.IsInVehicle && Time.time >= m_nextBloccoAt
                && player.CurrentVehicle.RigidBody != null && player.CurrentVehicle.RigidBody.linearVelocity.magnitude > 10f
                && !m_patrols.Exists(u => u.blocco))
                m_nextBloccoAt = Time.time + (TrySpawnBlocco(player) ? 30f : 3f);
        }

        bool TrySpawnBlocco(Ped player)
        {
            var net = TrafficManager.Network;
            var world = SalentoWorld.Instance;
            if (net == null || world == null) return false;
            Vector3 v = player.CurrentVehicle.RigidBody.linearVelocity; v.y = 0f; v.Normalize();
            int id = net.RandomNodeAround(player.transform.position + v * 190f, 0f, 45f, m_rng);
            if (id < 0) return false;
            var node = net.nodes[id];
            Vector3 dir = net.nodes[node.edges[0].to].pos - node.pos; dir.y = 0f;
            if (dir.sqrMagnitude < 4f) return false;
            dir.Normalize();
            Vector3 pos = Rilievo.A(node.pos);
            var rot = Quaternion.LookRotation(Vector3.Cross(Vector3.up, dir));   // di traverso
            if (!world.IsOnLand(pos) || !TrafficManager.FitsAt(PatrolCarModel, pos, rot)) return false;
            // sta sempre davanti a chi guida: da lontano va bene, da vicino solo dietro una curva o una casa
            if (Vector3.Distance(pos, player.transform.position) < 170f && TrafficManager.InVista(pos)) return false;

            var car = Car.Create(PatrolCarModel, pos, rot);
            Vector3 lato = Vector3.Dot(dir, v) > 0f ? -dir : dir;   // l'agente sta dal lato da cui arrivi
            var officer = PedAI.Spawn(OfficerModel, Rilievo.A(node.pos + lato * 3f), Quaternion.LookRotation(lato));
            officer.gameObject.AddComponent<PatrolOfficerTag>();
            officer.MyPed.Weapon = WeaponForStars(Stars);
            officer.MyPed.MaxHealth = 90f + Stars * 15f;
            officer.MyPed.Health = officer.MyPed.MaxHealth;
            var lightbar = car.gameObject.AddComponent<CarabinieriLightbar>();
            lightbar.Attach();
            m_patrols.Add(new PatrolUnit { car = car, officer = officer, lightbar = lightbar, dismounted = true, blocco = true });
            return true;
        }

        bool TrySpawnPatrol(Ped player)
        {
            var net = TrafficManager.Network;
            var world = SalentoWorld.Instance;
            if (net == null || world == null) return false;

            Vector3 focus = player.transform.position;
            for (int attempt = 0; attempt < 8; attempt++)
            {
                int from = net.RandomNodeAround(focus, 75f, 175f, m_rng);
                if (from < 0) return false;
                var node = net.nodes[from];
                if (node.edges.Count == 0) continue;

                // Scegli l'arco che punta più verso il giocatore
                int bestTo = node.edges[0].to;
                float bestDot = -2f;
                Vector3 toPlayer = (focus - node.pos).normalized;
                for (int i = 0; i < node.edges.Count; i++)
                {
                    Vector3 d = (net.nodes[node.edges[i].to].pos - node.pos).normalized;
                    float dot = Vector3.Dot(d, toPlayer);
                    if (dot > bestDot) { bestDot = dot; bestTo = node.edges[i].to; }
                }

                Vector3 dir = net.nodes[bestTo].pos - node.pos;
                dir.y = 0;
                if (dir.sqrMagnitude < 4f) continue;
                dir.Normalize();

                Vector3 pos = Rilievo.A(node.pos + Vector3.Cross(Vector3.up, dir) * 1.8f);
                if (TrafficManager.IsVisible(pos) || !world.IsOnLand(pos)
                    || !TrafficManager.FitsAt(PatrolCarModel, pos, Quaternion.LookRotation(dir)))
                    continue;

                var car = Car.Create(PatrolCarModel, pos, Quaternion.LookRotation(dir));
                car.ApplyTuning(Mathf.Min(Stars - 1, 2), Stars >= 3 ? 1 : 0, 1);

                var officer = PedAI.Spawn(OfficerModel, pos + Vector3.right * 2.5f, Quaternion.LookRotation(dir));
                officer.gameObject.AddComponent<PatrolOfficerTag>();
                officer.MyPed.Weapon = WeaponForStars(Stars);
                officer.MyPed.MaxHealth = 90f + Stars * 15f;
                officer.MyPed.Health = officer.MyPed.MaxHealth;
                officer.MyPed.EnterVehicle(car);

                var ai = car.gameObject.AddComponent<VehicleAI>();
                ai.InitTraffic(net, from, bestTo, officer.MyPed, VehicleAI.DriverProfile.Default, m_rng.Next());
                ai.SetPursuit(player.transform, Mathf.Clamp01(0.65f + Stars * 0.08f));

                var lightbar = car.gameObject.AddComponent<CarabinieriLightbar>();
                lightbar.Attach();

                m_patrols.Add(new PatrolUnit { car = car, ai = ai, officer = officer, lightbar = lightbar });
                return true;
            }
            return false;
        }

        static int WeaponForStars(int stars) => stars >= 4 ? 352 : stars >= 3 ? 350 : stars >= 2 ? 346 : 0;

        static readonly RaycastHit[] s_los = new RaycastHit[12];

        /// <summary>Vede il giocatore? La carrozzeria della propria Gazzella non fa da muro.</summary>
        static bool HasLineOfSight(Vector3 eye, Vector3 target, Transform targetRoot, Car ownCar)
        {
            Vector3 d = target - eye;
            float len = d.magnitude;
            if (len < 0.1f) return true;
            int n = Physics.RaycastNonAlloc(eye, d / len, s_los, len, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var root = s_los[i].collider.transform.root;
                if (root == targetRoot.root || (ownCar != null && root == ownCar.transform)) continue;
                if (s_los[i].collider.GetComponentInParent<Ped>() != null) continue;
                return false;
            }
            return true;
        }

        /// <summary>L'agente risale sulla sua Gazzella e la guida lungo la strada. false = non c'è una strada vicina.</summary>
        bool Rimonta(PatrolUnit u)
        {
            u.dismounted = false;
            u.officer.StartIdling();
            u.officer.MyPed.EnterVehicle(u.car);
            if (u.ai != null) Destroy(u.ai);
            u.ai = u.car.gameObject.AddComponent<VehicleAI>();
            u.ai.InitTraffic(TrafficManager.Network, 0, 0, u.officer.MyPed, VehicleAI.DriverProfile.Default, m_rng.Next());
            return u.ai.ResumeTraffic();   // nodi veri vicino alla Gazzella, non il nodo 0 della provincia
        }

        /// <summary>Congedata lontano da ogni strada (campi, spiaggia, pista): resta ferma lì invece di partire dritta per i campi.</summary>
        void Ferma(PatrolUnit u)
        {
            // spento subito: Destroy arriva a fine giro, e in mezzo la guida rimetterebbe il gas
            if (u.ai != null) { u.ai.enabled = false; Destroy(u.ai); u.ai = null; }
            if (u.car == null) return;
            u.car.accelerator = 0f;
            u.car.steering = 0f;
            u.car.handBrake = true;
        }

        /// <summary>Stelle finite: la pattuglia spegne la sirena e se ne va. L'agente a piedi torna alla Gazzella e riparte.
        /// Restituisce false quando la pattuglia non c'è più (sparita fuori vista, o agente morto).</summary>
        bool Congeda(PatrolUnit u, Vector3 pPos)
        {
            bool carGone = u.car == null || u.car.IsWrecked;
            if (u.officer == null || u.officer.MyPed == null || u.officer.MyPed.IsDead)
            {
                if (u.ai != null) Destroy(u.ai);
                ParkedVehicles.Abbandonata(u.car);   // sparisce quando il giocatore è lontano
                return false;
            }
            var agente = u.officer.MyPed;
            Vector3 qui = agente.transform.position;
            // via solo quando né l'agente né la sua auto sono nell'inquadratura (o sono lontanissimi);
            // la Gazzella che sta guidando il giocatore non conta: è sempre inquadrata, e l'agente resterebbe lì per sempre
            bool siVede = (TrafficManager.IsVisible(qui) && Vector3.Distance(qui, pPos) < 200f)
                       || (u.car != null && u.car.Driver != Ped.Instance && TrafficManager.IsVisible(u.car.transform.position)
                           && Vector3.Distance(u.car.transform.position, pPos) < 200f);
            if (!siVede)
            {
                DespawnUnit(u);
                return false;
            }

            u.congedata = true;
            u.blocco = false;
            u.stuckSince = -1f;
            if (u.lightbar != null) u.lightbar.Spenta = true;
            if (agente.IsInVehicle)
            {
                if (u.ai != null && u.ai.CurrentMode != VehicleAI.Mode.Traffic && !u.ai.ResumeTraffic()) Ferma(u);
                return true;
            }
            // a piedi: se la Gazzella è sua e libera ci torna e riparte, altrimenti resta lì
            if (u.ai != null) { Destroy(u.ai); u.ai = null; }
            u.dismounted = true;
            bool libera = !carGone && u.car.Driver == null && TrafficManager.Network != null;
            float allAuto = libera ? Vector3.Distance(qui, u.car.transform.position) : 0f;
            if (libera && u.tornaDa < 0f) u.tornaDa = Time.time;
            // dopo 20 s non ci è arrivato (un muretto, una rete): sale se è lì accanto, altrimenti si ferma dov'è
            bool tardi = libera && Time.time - u.tornaDa > 20f;
            if (libera && allAuto < (tardi ? 16f : 4.5f)) { if (!Rimonta(u)) Ferma(u); }
            else if (libera && !tardi) u.officer.VaiA(u.car.transform.position);
            else if (u.officer.mode != PedAI.Mode.Idle || tardi) u.officer.StartIdling();
            return true;
        }

        void DespawnUnit(PatrolUnit u)
        {
            if (u.ai != null) Destroy(u.ai);
            if (u.officer != null && u.officer.MyPed != null)
            {
                if (u.officer.MyPed.IsInVehicle) u.officer.MyPed.ExitVehicle();
                Destroy(u.officer.gameObject);
            }
            if (u.car != null && (Ped.Instance == null || Ped.Instance.CurrentVehicle != u.car))
                Destroy(u.car.gameObject);
            else ParkedVehicles.Abbandonata(u.car);   // la guida il giocatore: sparirà quando la lascia e si allontana
        }

        void CleanupAllPatrols()
        {
            for (int i = m_patrols.Count - 1; i >= 0; i--)
                DespawnUnit(m_patrols[i]);
            m_patrols.Clear();
        }

        void OnGUI()
        {
            if (Stars <= 0) return;
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;

            if (m_starStyle == null)
            {
                m_starStyle = new GUIStyle(GUI.skin.label)
                {
                    fontSize = 26,
                    fontStyle = FontStyle.Bold,
                    alignment = TextAnchor.UpperRight,
                    richText = true
                };
                m_labelStyle = new GUIStyle(GUI.skin.label)
                {
                    fontSize = 13,
                    fontStyle = FontStyle.Bold,
                    alignment = TextAnchor.UpperRight,
                    richText = true
                };
            }

            bool blinkOn = !IsEscaping || (Mathf.FloorToInt(Time.time * 4f) % 2 == 0);
            string activeCol = IsEscaping ? (blinkOn ? "#66B2FF" : "#334466") : "#FFD23F";
            string s = "";
            for (int i = 0; i < 5; i++)
                s += i < Stars ? $"<color={activeCol}>★</color>" : "<color=#444444>☆</color>";

            float W = Screen.width;
            float u = Mathf.Clamp(Screen.height / 720f, 1f, 1.8f);   // come il resto dell'HUD
            m_starStyle.fontSize = Mathf.RoundToInt(24f * u);
            m_labelStyle.fontSize = Mathf.RoundToInt(11f * u);
            var r = new Rect(W - 22f * u - 240, HudTop, 240, 32f * u);
            m_starStyle.normal.textColor = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), s, m_starStyle);
            m_starStyle.normal.textColor = Color.white;
            GUI.Label(r, s, m_starStyle);

            string tag = IsEscaping ? "<color=#8CC8FF>IN FUGA DAI CARABINIERI...</color>" : "<color=#FF7777>CARABINIERI ALL'INSEGUIMENTO</color>";
            if (ZonaMilitare.Allarme) tag = "<color=#FF7777>MILITARI ALL'ATTACCO</color>";
            if (Stars == 1 && m_presoDa >= 0f) tag = "<color=#FF7777>TI STANNO ARRESTANDO: SCAPPA!</color>";
            // come seminarli, detto chiaro
            tag += ZonaMilitare.Allarme ? "\n<color=#dddddd>Esci dalla base: oltre la rete\nnon ti inseguono</color>"
                 : Camuffato ? "\n<color=#8CC8FF>Auto cambiata: ti riconoscono solo da vicino</color>"
                             : "\n<color=#dddddd>Sparisci dalla vista, cambia auto\no rivernicia in officina</color>";
            var rl = new Rect(W - 16f * u - 400, HudTop + 30f * u, 400, 60f * u);
            m_labelStyle.normal.textColor = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(rl.x + 1, rl.y + 1, rl.width, rl.height), tag, m_labelStyle);
            m_labelStyle.normal.textColor = Color.white;
            GUI.Label(rl, tag, m_labelStyle);
        }
    }

    /// <summary>Marker leggero per distinguere gli agenti delle pattuglie dai civili.</summary>
    public class PatrolOfficerTag : MonoBehaviour { }

    /// <summary>Marker leggero per i ricercati delle taglie del Maresciallo Greco (non generano stelle Carabinieri).</summary>
    public class BountyTargetTag : MonoBehaviour { }

    /// <summary>
    /// Lampeggiante sul tetto della Gazzella + sirena bitonale italiana 3D. Se il modello ha la barra vera
    /// (Mod_Lampeggiante con le calotte LenteSx e LenteDx, Modelli/veicoli_esterni.py) lampeggiano quelle, solo blu
    /// come sulle auto dei carabinieri; altrimenti si mette una barra semplice blu/rossa.
    /// </summary>
    public class CarabinieriLightbar : MonoBehaviour
    {
        /// <summary>Inseguimento finito: luci e sirena spente anche con l'agente al volante.</summary>
        public bool Spenta;
        Light m_light;
        Renderer m_blueLens, m_redLens;
        bool m_soloBlu;
        AudioSource m_siren;
        Car m_car;
        MaterialPropertyBlock m_mpb;   // creato al primo uso: Unity non vuole oggetti nativi negli inizializzatori

        static readonly Color BlueOn = new Color(0.15f, 0.45f, 1f);
        static readonly Color RedOn = new Color(1f, 0.15f, 0.15f);
        static readonly Color Off = new Color(0.12f, 0.12f, 0.15f);

        public void Attach()
        {
            m_car = GetComponent<Car>();
            Transform bar = null;
            Renderer sx = null, dx = null;
            foreach (var t in GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Mod_Lampeggiante") bar = t;
                else if (t.name == "LenteSx") sx = t.GetComponent<Renderer>();
                else if (t.name == "LenteDx") dx = t.GetComponent<Renderer>();
            }
            Vector3 sopraBarra;
            if (bar != null && sx != null && dx != null)
            {
                bar.gameObject.SetActive(true);
                m_blueLens = sx;
                m_redLens = dx;
                m_soloBlu = true;
                sopraBarra = transform.InverseTransformPoint(sx.bounds.center) * 0.5f + transform.InverseTransformPoint(dx.bounds.center) * 0.5f
                    + Vector3.up * 0.25f;
            }
            else
            {
                if (m_car != null) m_car.SetVisualModule("Mod_Lampeggiante", false);   // la barra ferma del modello lascia il posto a quella che lampeggia
                bar = new GameObject("Lampeggiante").transform;
                bar.SetParent(transform, false);
                bar.localPosition = new Vector3(0f, m_car != null ? m_car.BodySize.y + 0.03f : 1.48f, -0.05f);   // sul tetto vero del modello

                var baseMat = Looks.Material("barra_base", new Color(0.1f, 0.1f, 0.12f));
                var lensMat = Looks.Material("barra_lente", Color.white);
                MakeCube(bar, Vector3.zero, new Vector3(0.92f, 0.06f, 0.20f), baseMat);
                m_blueLens = MakeCube(bar, new Vector3(-0.30f, 0.055f, 0f), new Vector3(0.28f, 0.08f, 0.16f), lensMat);
                m_redLens = MakeCube(bar, new Vector3(0.30f, 0.055f, 0f), new Vector3(0.28f, 0.08f, 0.16f), lensMat);
                sopraBarra = bar.localPosition + Vector3.up * 0.25f;
            }

            var lgo = new GameObject("LuceSirena");
            lgo.transform.SetParent(transform, false);
            lgo.transform.localPosition = sopraBarra;
            m_light = lgo.AddComponent<Light>();
            m_light.type = LightType.Point;
            m_light.range = 14f;
            m_light.intensity = 3.2f;
            m_light.shadows = LightShadows.None;

            var sirenClip = SalentoAudio.GetClip("siren");
            if (sirenClip != null)
            {
                m_siren = lgo.AddComponent<AudioSource>();
                m_siren.clip = sirenClip;
                m_siren.loop = true;
                m_siren.spatialBlend = 0.9f;
                m_siren.rolloffMode = AudioRolloffMode.Linear;
                m_siren.minDistance = 6f;
                m_siren.maxDistance = 120f;
                m_siren.volume = SalentoAudio.SirenVolume;
                m_siren.Play();
            }
        }

        void Update()
        {
            // accesa anche con l'agente sceso a piedi, finché l'inseguimento dura
            // chi la ruba la sirena la accende comunque
            bool rubata = m_car != null && m_car.Driver != null && m_car.Driver == Ped.Instance;
            bool active = m_car != null && !m_car.IsWrecked
                && (rubata || (!Spenta && (m_car.Driver != null || (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0))));
            if (m_light != null) m_light.enabled = active;
            if (m_siren != null)
            {
                m_siren.volume = SalentoAudio.SirenVolume;
                if (active && !m_siren.isPlaying) m_siren.Play();
                else if (!active && m_siren.isPlaying) m_siren.Stop();
            }
            if (!active) return;

            bool phase = (Mathf.FloorToInt(Time.time * 7f) % 2) == 0;
            if (m_light != null) m_light.color = phase || m_soloBlu ? BlueOn : RedOn;
            TintLens(m_blueLens, phase ? BlueOn : Off);
            TintLens(m_redLens, phase ? Off : (m_soloBlu ? BlueOn : RedOn));
        }

        void TintLens(Renderer r, Color c)
        {
            if (r == null) return;
            if (m_mpb == null) m_mpb = new MaterialPropertyBlock();
            r.GetPropertyBlock(m_mpb);
            m_mpb.SetColor("_Color", c);
            m_mpb.SetColor("_EmissionColor", c * 2f);
            r.SetPropertyBlock(m_mpb);
        }

        static Renderer MakeCube(Transform parent, Vector3 pos, Vector3 scale, Material mat)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Destroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localScale = scale;
            var r = go.GetComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            return r;
        }
    }
}
