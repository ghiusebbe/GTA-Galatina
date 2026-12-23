using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// IA modulare e riusabile per qualsiasi veicolo (traffico civile, fuga in panico, inseguimenti,
    /// pattuglie Carabinieri, gare e scorte):
    /// - Sterzo Pure Pursuit con lookahead adattivo proiettato anche sul segmento successivo (curve fluide);
    /// - Sensing multi-raggio (fronte + baffi laterali): car-following morbido, precedenza ai pedoni,
    ///   aggiramento/sorpasso di auto parcheggiate o ostacoli fermi;
    /// - Precedenze leggere agli incroci secondo priorità OSM (RoadNetwork), rosso ai semafori (Semafori), stop e precedenze (Segnaletica);
    /// - Sblocco automatico in retromarcia quando incastrata;
    /// - Personalità di guida randomizzabile (prudente, normale, frettoloso).
    /// </summary>
    public class VehicleAI : MonoBehaviour
    {
        public enum Mode { Traffic, PanicFlee, Pursuit, Waypoint }

        public struct DriverProfile
        {
            public float speedFactor;   // 0.82 .. 1.18
            public float caution;       // 0.75 .. 1.35 (distanza di sicurezza e frenata in curva)
            public float aggression;    // 0 .. 1 (propensione al sorpasso e fuga)

            public static DriverProfile Random(System.Random rng)
            {
                float r1 = (float)rng.NextDouble();
                float r2 = (float)rng.NextDouble();
                float r3 = (float)rng.NextDouble();
                return new DriverProfile
                {
                    speedFactor = Mathf.Lerp(0.84f, 1.16f, r1),
                    caution = Mathf.Lerp(0.78f, 1.32f, r2),
                    aggression = r3
                };
            }

            public static DriverProfile Default => new DriverProfile { speedFactor = 1f, caution = 1f, aggression = 0.5f };
        }

        public Car Vehicle { get; private set; }
        public Ped Driver => m_driver;
        public Mode CurrentMode => m_mode;

        static int s_nextId = 1;
        int m_aiId;
        Mode m_mode = Mode.Traffic;
        DriverProfile m_profile = DriverProfile.Default;
        RoadNetwork m_net;
        int m_prev = -1, m_cur = -1, m_next = -1;
        int m_reservedNode = -1;
        float m_edgeSpeed = 8f, m_edgeWidth = 7f, m_lane = 1.75f;
        int m_edgePriority = 1;

        Ped m_driver;
        Rigidbody m_rb;
        Transform m_pursuitTarget;
        Ped m_targetPed;
        List<Vector3> m_waypoints;
        int m_waypointIndex;
        bool m_loopWaypoints;

        System.Random m_rng;
        float m_lastHealth;
        float m_panicUntil;
        float m_blockedSince = -1f;
        float m_stuckSince = -1f;
        float m_reverseUntil = -1f;
        float m_reverseSteer;
        int m_unstickAttempts;
        float m_laneShift;       // offset laterale per aggirare auto ferme/ostacoli
        float m_laneShiftTarget;
        float m_steerSmoothed;
        bool m_rosso;            // in attesa a un semaforo (anche in coda): niente sorpassi né manovre
        Vector3 m_passata;       // linea di stop o precedenza già rispettata: si può passare
        float m_attesaDa = -1f, m_guardaAlle;
        bool m_libero;
        float m_shiftHoldUntil;  // tiene lo scarto laterale finché ha superato l'ostacolo

        enum Block { None, Pedestrian, Car, Static }
        Block m_blockKind;

        // inseguimento: percorso sulla NavMesh (aggira i palazzi invece di andarci contro)
        readonly List<Vector3> m_chasePath = new List<Vector3>();
        float m_chasePathAt = -10f;
        int m_chaseCorner;
        static readonly RaycastHit[] s_hits = new RaycastHit[12];
        static readonly Collider[] s_vicini = new Collider[64];

        public static float LaneOffset(float roadWidth) => Mathf.Clamp(roadWidth * 0.25f, 1.2f, 3f);
        /// <summary>Quanto sta a destra dell'asse: nelle vie a senso unico in mezzo, fra le auto parcheggiate.</summary>
        public static float Corsia(in RoadNetwork.Edge e) => e.unico ? 0f : LaneOffset(e.width);

        void Awake() => m_aiId = s_nextId++;

        public void InitTraffic(RoadNetwork net, int from, int to, Ped driver, DriverProfile profile, int seed = 0)
        {
            if (m_aiId == 0) m_aiId = s_nextId++;
            m_net = net;
            m_driver = driver;
            m_profile = profile;
            m_mode = Mode.Traffic;
            m_rng = new System.Random(seed != 0 ? seed : m_aiId * 7919);
            BindVehicle();

            m_prev = from;
            m_cur = to;
            ReadEdge();
            m_next = m_net != null ? m_net.PickNextNode(m_prev, m_cur, m_rng) : -1;
        }

        public void SetPursuit(Transform target, float aggression = 0.9f)
        {
            BindVehicle();
            m_mode = Mode.Pursuit;
            m_pursuitTarget = target;
            m_targetPed = target != null ? target.GetComponent<Ped>() : null;
            m_profile.aggression = Mathf.Clamp01(aggression);
            m_profile.speedFactor = Mathf.Max(m_profile.speedFactor, 1.25f);
            ReleaseReserved();
        }

        public void SetWaypoints(List<Vector3> waypoints, bool loop = false, float speedFactor = 1.15f)
        {
            BindVehicle();
            m_mode = Mode.Waypoint;
            m_waypoints = waypoints;
            m_waypointIndex = 0;
            m_loopWaypoints = loop;
            m_profile.speedFactor = speedFactor;
            ReleaseReserved();
        }

        public void TriggerPanic(float duration = 18f)
        {
            m_panicUntil = Mathf.Max(m_panicUntil, Time.time + duration);
            if (m_mode == Mode.Traffic) m_mode = Mode.PanicFlee;
            ReleaseReserved();
        }

        /// <summary>Rilascia il controllo (es. quando il giocatore ruba l'auto).</summary>
        public void Release()
        {
            ReleaseReserved();
            // i civili scesi diventano pedoni come gli altri; agenti e personaggi delle missioni (PedAI) restano a chi li gestisce
            if (m_driver != null && !m_driver.IsInVehicle && m_driver.GetComponent<PedAI>() == null)
            {
                var w = m_driver.GetComponent<Salento.World.SalentoWalker>();
                if (w == null)
                {
                    w = m_driver.gameObject.AddComponent<Salento.World.SalentoWalker>();
                    w.Init(m_driver, Random.Range(1, int.MaxValue));
                }
                Salento.World.PedestrianManager.Adopt(w);
            }
            enabled = false;   // smette subito di toccare i comandi (Destroy vale solo a fine frame)
            Destroy(this);
        }

        /// <summary>Torna a girare per le strade (fine inseguimento, o agente che rimonta in auto).</summary>
        /// <summary>Torna a girare nel traffico dall'arco più vicino. false = nessuna strada entro 300 m (campi, spiaggia, pista):
        /// in quel caso l'arco di prima non vale più e chi chiama deve fermare l'auto.</summary>
        public bool ResumeTraffic()
        {
            BindVehicle();
            m_pursuitTarget = null;
            m_mode = Mode.Traffic;
            m_profile = DriverProfile.Default;
            if (m_net == null) m_net = TrafficManager.Network;
            if (m_net == null) return false;
            // arco più vicino nella direzione del muso
            int best = -1, bestTo = -1;
            float bestScore = float.MaxValue;
            Vector3 fwd = transform.forward; fwd.y = 0f;
            for (float raggio = 60f; best < 0 && raggio <= 300f; raggio += 240f)   // prima vicino, poi largo
            foreach (int id in m_net.Near(transform.position, raggio))
            {
                var n = m_net.nodes[id];
                foreach (var e in n.edges)
                {
                    Vector3 d = m_net.nodes[e.to].pos - n.pos; d.y = 0f;
                    if (d.sqrMagnitude < 1f) continue;
                    float score = Vector3.Distance(n.pos, transform.position) - Vector3.Dot(d.normalized, fwd) * 15f + (e.contromano ? 25f : 0f);
                    if (score < bestScore) { bestScore = score; best = id; bestTo = e.to; }
                }
            }
            if (best < 0) return false;
            if (m_rng == null) m_rng = new System.Random(m_aiId * 7919);
            m_prev = best;
            m_cur = bestTo;
            ReadEdge();
            m_next = m_net.PickNextNode(m_prev, m_cur, m_rng);
            return true;
        }

        public void DestroyCar()
        {
            ReleaseReserved();
            if (m_driver != null) Destroy(m_driver.gameObject);
            if (Vehicle != null) Destroy(Vehicle.gameObject);
        }

        void BindVehicle()
        {
            if (Vehicle == null) Vehicle = GetComponent<Car>();
            if (m_rb == null && Vehicle != null) m_rb = Vehicle.RigidBody;
            if (Vehicle != null) m_lastHealth = Vehicle.Health;
        }

        void OnDestroy() => ReleaseReserved();

        void ReleaseReserved()
        {
            if (m_net != null && m_reservedNode >= 0)
            {
                m_net.ReleaseIntersection(m_reservedNode, m_aiId);
                m_reservedNode = -1;
            }
        }

        void ReadEdge()
        {
            if (m_net != null && m_net.TryGetEdge(m_prev, m_cur, out var e))
            {
                m_edgeSpeed = e.speed;
                m_edgeWidth = e.width;
                m_lane = Corsia(e);
                m_edgePriority = e.priority;
            }
        }

        void SetInput(float acc, float steer, bool brake)
        {
            Vehicle.accelerator = Mathf.Clamp(acc, -1f, 1f);
            Vehicle.steering = Mathf.Clamp(steer, -1f, 1f);
            Vehicle.handBrake = brake;
        }

        void FixedUpdate()
        {
            if (Vehicle == null) return;

            // Qualcun altro al volante (il giocatore l'ha rubata): via subito, altrimenti tiene il freno a mano tirato
            if (Vehicle.Driver != null && Vehicle.Driver != m_driver)
            {
                Release();
                return;
            }

            // Danni subiti: passa in fuga (PanicFlee) invece di bloccarsi in mezzo alla strada
            // (non per i tamponamenti leggeri del traffico: un colpetto a 8 m/s toglie ~15 e scatenava ingorghi a catena)
            if (Vehicle.Health < m_lastHealth - 40f)
                TriggerPanic(20f);
            m_lastHealth = Vehicle.Health;

            if (Vehicle.IsWrecked || m_driver == null || m_driver.IsDead || m_driver.CurrentVehicle != Vehicle)
            {
                ReleaseReserved();
                SetInput(0f, 0f, true);
                return;
            }

            if (m_mode == Mode.PanicFlee && Time.time > m_panicUntil)
                m_mode = Mode.Traffic;

            float speed = m_rb != null ? Vector3.Dot(m_rb.linearVelocity, transform.forward) : 0f;

            // 1) Manovra di sblocco in retromarcia attiva
            if (Time.time < m_reverseUntil)
            {
                // non a occhi chiusi: se dietro c'è qualcosa entro 2,5 m (un'auto in arrivo, un muro) la manovra finisce lì
                Vector3 coda = transform.position + Vector3.up * 0.9f - transform.forward * (Vehicle.BodySize.z * 0.5f);
                if (Physics.SphereCast(coda, 0.6f, -transform.forward, out var dietro, 2.5f, ~0, QueryTriggerInteraction.Ignore)
                    && dietro.collider.transform.root != transform.root)
                    m_reverseUntil = -1f;
                else
                {
                    SetInput(-0.65f, m_reverseSteer, false);
                    return;
                }
            }

            // 2) Calcola punto bersaglio (Pure Pursuit) e velocità desiderata
            Vector3 targetPoint;
            float targetSpeed;
            bool shouldYield = false;
            m_rosso = false;

            if (m_mode == Mode.Pursuit && m_pursuitTarget != null)
            {
                targetPoint = ComputePursuitTarget(out targetSpeed);
            }
            else if (m_mode == Mode.Waypoint && m_waypoints != null && m_waypoints.Count > 0)
            {
                targetPoint = ComputeWaypointTarget(out targetSpeed);
            }
            else
            {
                if (m_net == null || m_prev < 0 || m_cur < 0) { SetInput(0f, 0f, true); return; }
                targetPoint = ComputeRoadTarget(speed, out targetSpeed, out shouldYield);
            }

            // 3) Sterzo fluido Pure Pursuit (evita di lanciarsi in mare durante inseguimenti vicino ai porti)
            Vector3 fwd = transform.forward; fwd.y = 0;
            if (fwd.sqrMagnitude < 0.0001f) fwd = Vector3.forward; else fwd.Normalize();
            // velocità voluta dal percorso, prima che sensori e mare la azzerino: serve a capire se è incastrata
            bool wantsToMove = targetSpeed > 1.2f && !shouldYield;
            m_blockKind = Block.None;
            var world = SalentoWorld.Instance;
            if (world != null && !world.IsOnLand(transform.position + fwd * 6.5f))
            {
                targetSpeed = 0f;
                m_blockKind = Block.Static;
            }
            Vector3 toTarget = targetPoint - transform.position;
            toTarget.y = 0;

            float angle = Vector3.SignedAngle(fwd, toTarget, Vector3.up);
            float steerGain = Mathf.Lerp(26f, 44f, Mathf.Clamp01(Mathf.Abs(speed) / 22f));
            float rawSteer = Mathf.Clamp(angle / steerGain, -1f, 1f);
            m_steerSmoothed = Mathf.MoveTowards(m_steerSmoothed, rawSteer, Time.fixedDeltaTime * 4.5f);

            // Rallenta in curva stretta
            float absAngle = Mathf.Abs(angle);
            if (absAngle > 45f) targetSpeed = Mathf.Min(targetSpeed, 5.5f);
            else if (absAngle > 22f) targetSpeed *= Mathf.Lerp(1f, 0.52f, (absAngle - 22f) / 23f);

            // 4) Sensing multi-raggio: pedoni, auto in coda (IDM), ostacoli fissi (sorpasso)
            ApplyObstacleSensing(fwd, speed, ref targetSpeed, shouldYield);

            // 5) Controllo acceleratore / freno morbido
            float acc;
            if (targetSpeed <= 0.1f)
                acc = speed > 0.6f ? -0.85f : 0f;
            else
                acc = Mathf.Clamp((targetSpeed - speed) * 0.34f, -0.9f, 1f);

            bool handBrake = targetSpeed <= 0.1f && Mathf.Abs(speed) < 1.2f;
            SetInput(acc, m_steerSmoothed, handBrake);

            // 6) Rilevazione incastramento -> manovra automatica in retromarcia.
            //    Davanti a un pedone si aspetta; in coda dietro un'auto si aspetta di più prima di fare manovra.
            bool stuckCandidate = wantsToMove && Mathf.Abs(speed) < 0.45f && m_blockKind != Block.Pedestrian
                && (m_blockKind != Block.Car || (m_blockedSince > 0f && Time.time - m_blockedSince > 8f));
            if (stuckCandidate)
            {
                if (m_stuckSince < 0f) m_stuckSince = Time.time;
                if (Time.time - m_stuckSince > 2.4f)
                {
                    m_stuckSince = -1f;
                    m_unstickAttempts++;
                    if (m_unstickAttempts <= 4)
                    {
                        m_reverseUntil = Time.time + 1.5f;
                        // Sterza dal lato opposto per staccarsi dal muro/ostacolo
                        m_reverseSteer = m_steerSmoothed >= 0f ? -0.85f : 0.85f;
                        m_laneShiftTarget = 0f;
                    }
                    else
                    {
                        // Ultima risorsa dopo troppi blocchi consecutivi: si riaggancia alla via più vicina (passando solo al nodo
                        // dopo, a ogni giro il bersaglio si allontanava e l'auto puntava dritta contro le case)
                        m_unstickAttempts = 0;
                        if (m_mode == Mode.Traffic) ResumeTraffic();
                    }
                }
            }
            else
            {
                m_stuckSince = -1f;
                if (speed > 2.5f) m_unstickAttempts = 0;
            }
        }

        Vector3 ComputeRoadTarget(float speed, out float targetSpeed, out bool shouldYield)
        {
            shouldYield = false;
            Vector3 pos = transform.position; pos.y = 0;
            Vector3 pFrom = m_net.nodes[m_prev].pos;
            Vector3 pTo = m_net.nodes[m_cur].pos;
            Vector3 seg = pTo - pFrom; seg.y = 0;
            float segLen = seg.magnitude;
            Vector3 segDir = segLen > 0.05f ? seg / segLen : transform.forward;
            Vector3 right = Vector3.Cross(Vector3.up, segDir);

            // Avanzamento progressivo lungo il segmento corrente
            float along = Vector3.Dot(pos - pFrom, segDir);
            float distToEnd = segLen - along;

            float switchDist = Mathf.Clamp(3.8f + Mathf.Max(0f, speed) * 0.25f, 3.8f, 9f);
            if (distToEnd < switchDist)
            {
                ReleaseReserved();
                AdvanceRoadNode();
                pFrom = m_net.nodes[m_prev].pos;
                pTo = m_net.nodes[m_cur].pos;
                seg = pTo - pFrom; seg.y = 0;
                segLen = seg.magnitude;
                segDir = segLen > 0.05f ? seg / segLen : transform.forward;
                right = Vector3.Cross(Vector3.up, segDir);
                along = Mathf.Max(0f, Vector3.Dot(pos - pFrom, segDir));
                distToEnd = segLen - along;
            }

            // Velocità base del tratto + personalità (o fuga in panico)
            bool panic = m_mode == Mode.PanicFlee;
            targetSpeed = m_edgeSpeed * (panic ? 1.55f : m_profile.speedFactor);

            // Anticipo curva al prossimo nodo (rallenta prima di svoltare!)
            Vector3 nextDir = segDir;
            if (m_next >= 0 && m_next < m_net.nodes.Count)
            {
                Vector3 ns = m_net.nodes[m_next].pos - pTo; ns.y = 0;
                if (ns.sqrMagnitude > 0.05f) nextDir = ns.normalized;
                float turnAngle = Vector3.Angle(segDir, nextDir);
                float brakeZone = (12f + speed * 1.1f) * m_profile.caution;
                if (turnAngle > 28f && distToEnd < brakeZone)
                {
                    float cornerSpeed = Mathf.Lerp(11f, 4.5f, Mathf.Clamp01((turnAngle - 28f) / 70f));
                    if (panic) cornerSpeed *= 1.35f;
                    targetSpeed = Mathf.Min(targetSpeed, cornerSpeed);
                }
            }

            // Semaforo: si ferma un metro prima della linea, frenando dolcemente
            if (!panic)
            {
                float linea = Semafori.Arresto(transform.position + transform.forward * (Vehicle.BodySize.z * 0.5f), transform.forward, speed);
                if (linea < float.PositiveInfinity)
                {
                    m_rosso = shouldYield = true;
                    targetSpeed = linea < 1.3f ? 0f : Mathf.Min(targetSpeed, Mathf.Sqrt(2f * 2.2f * (linea - 1f)));
                    ReleaseReserved();   // l'incrocio resta a chi ha il verde
                }
                else if (StopOPrecedenza(speed, ref targetSpeed)) { m_rosso = shouldYield = true; ReleaseReserved(); }
            }

            // Precedenze leggere agli incroci (ignorate in PanicFlee)
            var curNode = m_net.nodes[m_cur];
            if (!panic && !m_rosso && curNode.IsIntersection && distToEnd < 13f && distToEnd > 2.5f)
            {
                if (m_net.TryReserveIntersection(m_cur, m_aiId, m_edgePriority, Time.time))
                {
                    m_reservedNode = m_cur;
                }
                else
                {
                    shouldYield = true;
                    targetSpeed = distToEnd < 7f ? 0f : Mathf.Min(targetSpeed, 2.5f);
                }
            }

            // Pure Pursuit lookahead: scorre sul segmento corrente e continua dolcemente sul segmento successivo
            m_laneShift = Mathf.MoveTowards(m_laneShift, m_laneShiftTarget, Time.fixedDeltaTime * 2.4f);
            // lo scarto non porta mai fuori dalla carreggiata (né oltre la corsia opposta)
            float laneLimit = Mathf.Max(0.3f, m_edgeWidth * 0.5f - Vehicle.HalfWidth - 0.3f);
            float lane = Mathf.Clamp(m_lane + m_laneShift, -laneLimit, laneLimit);
            float lookAhead = Mathf.Clamp(5.5f + Mathf.Max(0f, speed) * 0.52f, 5.5f, 18f);

            float targetAlong = along + lookAhead;
            if (targetAlong <= segLen || m_next < 0 || m_next >= m_net.nodes.Count)
            {
                float clamped = Mathf.Clamp(targetAlong, 0f, segLen);
                return pFrom + segDir * clamped + right * lane;
            }
            else
            {
                float overflow = targetAlong - segLen;
                Vector3 nextRight = Vector3.Cross(Vector3.up, nextDir);
                float nextLane = Mathf.Clamp((m_net.TryGetEdge(m_cur, m_next, out var dopo) ? Corsia(dopo) : m_lane) + m_laneShift * 0.5f, -laneLimit, laneLimit);
                return pTo + nextDir * Mathf.Min(overflow, 12f) + nextRight * nextLane;
            }
        }

        /// <summary>Stop: ci si ferma davvero, poi si passa quando non arriva nessuno. Precedenza: si rallenta e ci si ferma solo se serve.
        /// Vero finché deve aspettare.</summary>
        bool StopOPrecedenza(float speed, ref float targetSpeed)
        {
            float d = Segnaletica.Davanti(transform.position + transform.forward * (Vehicle.BodySize.z * 0.5f), transform.forward, out var linea, out bool stop);
            if (d == float.PositiveInfinity) { m_passata = default; m_attesaDa = -1f; return false; }
            if (linea == m_passata) return false;
            targetSpeed = Mathf.Min(targetSpeed, Mathf.Max(stop ? 0f : 3.5f, Mathf.Sqrt(2f * 2.2f * Mathf.Max(0f, d - 1f))));
            if (d > (stop ? 2f : 6f)) return false;
            if (stop && d < 1.3f) targetSpeed = 0f;
            if (stop && Mathf.Abs(speed) > 0.5f) return true;         // prima si ferma
            if (m_attesaDa < 0f) { m_attesaDa = Time.time; m_guardaAlle = Time.time + (stop ? 0.8f : 0f); m_libero = false; }
            if (Time.time >= m_guardaAlle) { m_guardaAlle = Time.time + 0.25f; m_libero = IncrocioLibero(); }
            if (m_libero || Time.time - m_attesaDa > 9f) { m_passata = linea; m_attesaDa = -1f; return false; }   // dopo un po' ci si butta
            targetSpeed = d < 1.3f ? 0f : Mathf.Min(targetSpeed, 2f);
            return true;
        }

        /// <summary>Nessuno sta arrivando dalla strada che si incrocia.</summary>
        bool IncrocioLibero()
        {
            Vector3 c = m_net.nodes[m_cur].pos, fwd = transform.forward;
            if (Vector3.Distance(c, transform.position) > 20f) c = transform.position + fwd * 8f;
            int n = Physics.OverlapSphereNonAlloc(c, 18f, s_vicini, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var rb = s_vicini[i].attachedRigidbody;
                if (rb == null || rb == m_rb) continue;
                Vector3 v = rb.linearVelocity; v.y = 0f;
                float mod = v.magnitude;
                if (mod < 1.5f || Mathf.Abs(Vector3.Dot(v / mod, fwd)) > 0.7f) continue;   // ferma, o sulla mia stessa via
                Vector3 verso = c - rb.position; verso.y = 0f;
                if (verso.magnitude < 5f || Vector3.Dot(verso, v) > 0f) return false;
            }
            return true;
        }

        Vector3 ComputePursuitTarget(out float targetSpeed)
        {
            Vector3 here = transform.position;
            Vector3 tp = m_pursuitTarget.position;
            Vector3 vel = Vector3.zero;
            var tCar = m_targetPed != null ? m_targetPed.CurrentVehicle : null;
            if (tCar != null && tCar.RigidBody != null) vel = tCar.RigidBody.linearVelocity;
            vel.y = 0f;
            float d = Vector3.Distance(new Vector3(here.x, 0f, here.z), new Vector3(tp.x, 0f, tp.z));

            // mira a dove sarà, non a dove è
            Vector3 aim = tp + vel * Mathf.Clamp(d / 25f, 0f, 1.2f);
            if (tCar != null)
                targetSpeed = d > 25f ? 30f * m_profile.speedFactor : Mathf.Max(vel.magnitude + 5f, Mathf.Lerp(8f, 26f, d / 25f));
            else   // a piedi: arriva vicino e si ferma, così l'agente scende
                targetSpeed = d < 14f ? 0f : Mathf.Lerp(7f, 30f * m_profile.speedFactor, Mathf.Clamp01((d - 14f) / 40f));

            // se un palazzo copre la linea diretta segue la rete stradale (solo vie dove passa un'auto), altrimenti punta dritto
            if (Time.time - m_chasePathAt > 1.2f)
            {
                m_chasePathAt = Time.time;
                m_chasePath.Clear();
                m_chaseCorner = 0;
                if (m_net != null && !LineClear(here + Vector3.up, aim + Vector3.up))
                    RoadPath(NearestCarNode(here), NearestCarNode(aim), m_chasePath);
            }
            while (m_chaseCorner < m_chasePath.Count && Vector3.Distance(m_chasePath[m_chaseCorner], here) < 8f) m_chaseCorner++;
            if (m_chaseCorner < m_chasePath.Count)
            {
                targetSpeed = Mathf.Min(targetSpeed, 18f);   // agli incroci non a tavoletta
                return m_chasePath[m_chaseCorner];
            }
            return aim;
        }

        const float CarRoadWidth = 3.5f;   // sotto, è un vicolo pedonale

        int NearestCarNode(Vector3 p)
        {
            int best = -1; float bd = float.MaxValue;
            foreach (int id in m_net.Near(p, 60f))
            {
                var n = m_net.nodes[id];
                bool drivable = false;
                foreach (var e in n.edges) if (e.width >= CarRoadWidth) { drivable = true; break; }
                if (!drivable) continue;
                float d = (n.pos - p).sqrMagnitude;
                if (d < bd) { bd = d; best = id; }
            }
            return best;
        }

        static readonly Dictionary<int, float> s_g = new Dictionary<int, float>();
        static readonly Dictionary<int, int> s_from = new Dictionary<int, int>();
        static readonly List<int> s_open = new List<int>();

        /// <summary>A* sui nodi della rete stradale, solo archi larghi abbastanza per un'auto.
        /// ponytail: lista aperta con ricerca lineare e limite di 2500 nodi; heap se le pattuglie diventano tante.</summary>
        void RoadPath(int start, int goal, List<Vector3> path)
        {
            if (start < 0 || goal < 0 || start == goal) return;
            Vector3 gp = m_net.nodes[goal].pos;
            s_g.Clear(); s_from.Clear(); s_open.Clear();
            s_g[start] = 0f; s_open.Add(start);
            for (int it = 0; it < 2500 && s_open.Count > 0; it++)
            {
                int bi = 0; float bf = float.MaxValue;
                for (int i = 0; i < s_open.Count; i++)
                {
                    int id = s_open[i];
                    float f = s_g[id] + Vector3.Distance(m_net.nodes[id].pos, gp);
                    if (f < bf) { bf = f; bi = i; }
                }
                int cur = s_open[bi];
                s_open[bi] = s_open[s_open.Count - 1]; s_open.RemoveAt(s_open.Count - 1);
                if (cur == goal)
                {
                    for (int n = goal; n != start; n = s_from[n]) path.Add(m_net.nodes[n].pos);
                    path.Reverse();
                    return;
                }
                var cn = m_net.nodes[cur];
                foreach (var e in cn.edges)
                {
                    if (e.width < CarRoadWidth) continue;
                    float g = s_g[cur] + Vector3.Distance(cn.pos, m_net.nodes[e.to].pos);
                    if (s_g.TryGetValue(e.to, out float old) && old <= g) continue;
                    if (!s_g.ContainsKey(e.to)) s_open.Add(e.to);
                    s_g[e.to] = g; s_from[e.to] = cur;
                }
            }
        }

        /// <summary>Niente muri tra a e b (ignora se stessa, il bersaglio e le persone).</summary>
        bool LineClear(Vector3 a, Vector3 b)
        {
            Vector3 d = b - a;
            float len = d.magnitude;
            if (len < 0.1f) return true;
            int n = Physics.RaycastNonAlloc(a, d / len, s_hits, len, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var c = s_hits[i].collider;
                var root = c.transform.root;
                if (root == transform.root || (m_pursuitTarget != null && root == m_pursuitTarget.root)) continue;
                if (c.GetComponentInParent<Ped>() != null || c.GetComponentInParent<Car>() != null) continue;
                return false;
            }
            return true;
        }

        Vector3 ComputeWaypointTarget(out float targetSpeed)
        {
            Vector3 wp = m_waypoints[m_waypointIndex];
            Vector3 to = wp - transform.position; to.y = 0;
            if (to.magnitude < 7f)
            {
                if (m_waypointIndex + 1 < m_waypoints.Count) m_waypointIndex++;
                else if (m_loopWaypoints) m_waypointIndex = 0;
            }
            targetSpeed = 18f * m_profile.speedFactor;
            return m_waypoints[m_waypointIndex];
        }

        void ApplyObstacleSensing(Vector3 fwd, float speed, ref float targetSpeed, bool alreadyYielding)
        {
            bool panic = m_mode == Mode.PanicFlee;
            bool pursuit = m_mode == Mode.Pursuit && m_pursuitTarget != null;
            if (m_rosso) m_blockedSince = -1f;   // l'attesa al rosso non conta come blocco
            float lookDist = Mathf.Clamp((5.2f + Mathf.Max(0f, speed) * 1.35f) * m_profile.caution, 5.2f, 28f);
            // parte appena davanti al muso vero (bus e camion sono lunghi, non larghi)
            Vector3 origin = transform.position + Vector3.up * 0.9f + fwd * (Vehicle.BodySize.z * 0.5f + 0.55f);
            Quaternion rot = Quaternion.LookRotation(fwd);

            // Raggio centrale leggermente ruotato verso lo sterzo (segue la curva!), primo ostacolo che non sia se stessa
            Vector3 probeDir = Quaternion.Euler(0f, m_steerSmoothed * 14f, 0f) * fwd;
            int n = Physics.BoxCastNonAlloc(origin, new Vector3(Vehicle.HalfWidth * 0.82f, 0.52f, 0.35f),
                probeDir, s_hits, rot, lookDist, ~0, QueryTriggerInteraction.Ignore);
            bool hitCenter = false;
            RaycastHit hit = default;
            for (int i = 0; i < n; i++)
            {
                if (s_hits[i].collider.transform.root == transform.root || s_hits[i].distance <= 0f) continue;
                if (s_hits[i].normal.y > 0.7f && s_hits[i].rigidbody == null) continue;   // la strada che sale (cavalcavia, dossi) non è un muro
                if (!hitCenter || s_hits[i].distance < hit.distance) { hit = s_hits[i]; hitCenter = true; }
            }

            // l'inseguitore non frena dietro al bersaglio: lo sperona
            if (hitCenter && pursuit && hit.collider.transform.root == m_pursuitTarget.root && m_targetPed != null && m_targetPed.IsInVehicle)
                hitCenter = false;

            if (!hitCenter)
            {
                m_blockedSince = -1f;
                if (Time.time > m_shiftHoldUntil) m_laneShiftTarget = 0f;
                return;
            }

            // 1) Pedone davanti: frenata decisa (anche in panico cerca di rallentare un po')
            var ped = hit.collider.GetComponentInParent<Ped>();
            if (ped != null && !ped.IsDead && !ped.IsInVehicle)
            {
                if (!panic)
                {
                    targetSpeed = hit.distance < 5f ? 0f : Mathf.Min(targetSpeed, hit.distance * 0.6f);
                    m_blockedSince = m_blockedSince < 0f ? Time.time : m_blockedSince;
                    m_blockKind = Block.Pedestrian;
                }
                return;
            }

            // 2) Altro veicolo davanti: distingue tra auto in marcia (IDM) e auto ferma/parcheggiata (sorpasso!)
            var otherCar = hit.collider.GetComponentInParent<Car>();
            if (otherCar != null && otherCar != Vehicle)
            {
                m_blockKind = Block.Car;
                float otherSpeed = otherCar.RigidBody != null ? Vector3.Dot(otherCar.RigidBody.linearVelocity, fwd) : 0f;
                // ferma davvero, non solo ferma nel mio senso di marcia: un'auto che attraversa non è un'auto parcheggiata da superare
                bool otherStopped = otherCar.RigidBody == null || otherCar.RigidBody.linearVelocity.sqrMagnitude < 0.49f;

                if (otherStopped && !alreadyYielding && m_edgeWidth >= 4.5f && hit.distance < 12f)
                {
                    // Verifica se la corsia sinistra (opposta) è libera per aggirare l'auto parcheggiata/ferma
                    Vector3 leftOrigin = origin - transform.right * (Vehicle.HalfWidth * 2.1f);
                    bool leftClear = !Physics.BoxCast(leftOrigin, new Vector3(Vehicle.HalfWidth * 0.75f, 0.5f, 0.35f),
                        fwd, Quaternion.LookRotation(fwd), lookDist * 0.85f, ~0, QueryTriggerInteraction.Ignore);
                    if (leftClear && (panic || pursuit || m_profile.aggression > 0.25f || (m_blockedSince > 0f && Time.time - m_blockedSince > 1.8f)))
                    {
                        Shift(-Mathf.Clamp(Vehicle.HalfWidth * 2.2f, 2.2f, 3.4f));
                        targetSpeed = Mathf.Min(targetSpeed, 6.5f);
                        return;
                    }
                }

                // Car-following morbido (adegua la velocità alla distanza dall'auto davanti)
                float safeGap = 4.2f + Mathf.Max(0f, speed) * 0.55f * m_profile.caution;
                if (hit.distance < safeGap)
                {
                    float ratio = Mathf.Clamp01((hit.distance - 2.6f) / Mathf.Max(1f, safeGap - 2.6f));
                    float followSpeed = Mathf.Max(0f, otherSpeed) * ratio;
                    targetSpeed = Mathf.Min(targetSpeed, followSpeed);
                }

                if (m_blockedSince < 0f) m_blockedSince = Time.time;
                // Anti-deadlock tra due auto dell'IA bloccate faccia a faccia
                if (otherStopped && Time.time - m_blockedSince > 5f && otherCar.GetComponent<VehicleAI>() != null)
                {
                    Shift(-2.0f);
                    targetSpeed = Mathf.Max(targetSpeed, 2.4f);
                }
                else if (!otherStopped && Time.time > m_shiftHoldUntil)
                    m_laneShiftTarget = 0f;   // in coda dietro un'auto che si muove: resta nella sua corsia
                return;
            }

            // 3) Ostacolo statico (muro, palo, edificio): prova a scartare lateralmente e rallenta
            if (hit.distance < 6f)
            {
                m_blockKind = Block.Static;
                Vector3 rightOrigin = origin + transform.right * 1.4f;
                Vector3 leftOrigin = origin - transform.right * 1.4f;
                bool rightBlocked = Physics.Raycast(rightOrigin, fwd, 6f, ~0, QueryTriggerInteraction.Ignore);
                bool leftBlocked = Physics.Raycast(leftOrigin, fwd, 6f, ~0, QueryTriggerInteraction.Ignore);
                if (!leftBlocked && rightBlocked) Shift(-2.2f);
                else if (!rightBlocked && leftBlocked) Shift(1.6f);
                targetSpeed = Mathf.Min(targetSpeed, hit.distance < 2.8f ? 0f : 3.5f);
            }
        }

        void Shift(float target)
        {
            m_laneShiftTarget = target;
            m_shiftHoldUntil = Time.time + 1.5f;   // finisce di superare l'ostacolo prima di rientrare
        }

        void AdvanceRoadNode()
        {
            int next = m_next >= 0 && m_next < m_net.nodes.Count
                ? m_next
                : m_net.PickNextNode(m_prev, m_cur, m_rng);
            m_prev = m_cur;
            m_cur = next;
            ReadEdge();
            m_next = m_net.PickNextNode(m_prev, m_cur, m_rng);
        }
    }
}
