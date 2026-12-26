using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Gente per strada nei paesi: nasce sui marciapiedi delle vie vere attorno al giocatore,
    /// passeggia da un punto all'altro (percorso sulla NavMesh), si ferma a chiacchierare in due o tre (Chiacchiera.cs), scappa se colpita.
    /// Il numero "model" sceglie l'aspetto (vedi Core/Looks.cs).
    /// </summary>
    public class PedestrianManager : MonoBehaviour
    {
        public int maxPeds = 28;
        public float spawnMin = 18f, spawnMax = 105f, despawnDistance = 145f;
        public float checkInterval = 0.35f;
        // semi per l'aspetto (o id dei prefab in Resources/Salento/Persone)
        public int[] models = { 7, 9, 10, 11, 12, 13, 14, 15, 31, 32, 33, 34, 35, 38, 39, 40, 41, 43, 44, 55, 56, 57, 58, 59, 60,
                                69, 72, 76, 88, 89, 93, 94, 95, 98, 128, 129, 130, 131, 132, 133, 141, 150, 151, 157, 158, 159,
                                160, 161, 196, 197, 198, 199, 206, 210, 211, 214, 215, 216, 218, 219, 224, 225, 226, 231, 232, 233 };

        readonly List<SalentoWalker> m_peds = new List<SalentoWalker>(), m_insieme = new List<SalentoWalker>();
        /// <summary>I passanti che ci sono adesso; vuota se non c'è chi li crea.</summary>
        public static List<SalentoWalker> Passanti => s_instance != null ? s_instance.m_peds : s_nessuno;
        static readonly List<SalentoWalker> s_nessuno = new List<SalentoWalker>();
        readonly System.Random m_rng = new System.Random(77);
        float m_next;
        static PedestrianManager s_instance;

        void Awake() => s_instance = this;

        /// <summary>Un pedone nato altrove (es. automobilista derubato) sparisce come gli altri: solo lontano e fuori vista.</summary>
        public static void Adopt(SalentoWalker w)
        {
            if (s_instance != null && w != null && !s_instance.m_peds.Contains(w)) s_instance.m_peds.Add(w);
            else if (s_instance == null && w != null) Destroy(w.gameObject, 30f);
        }

        /// <summary>Via tutti i passanti, subito.</summary>
        public void Svuota()
        {
            foreach (var w in m_peds) if (w != null) Destroy(w.gameObject);
            m_peds.Clear();
        }

        /// <summary>Indici dei marciapiedi entro 160 m dal giocatore: pescare in tutta la provincia lasciava i paesi vuoti.</summary>
        public static readonly List<int> LocalSidewalks = new List<int>();
        static Vector3 s_localCenter = new Vector3(1e9f, 0f, 0f);

        static void RefreshLocal(RoadNetwork net, Vector3 focus)
        {
            if ((focus - s_localCenter).sqrMagnitude < 30f * 30f) return;
            s_localCenter = focus;
            LocalSidewalks.Clear();
            for (int i = 0; i < net.sidewalks.Count; i++)
            {
                Vector3 d = net.sidewalks[i].pos - focus; d.y = 0f;
                if (d.sqrMagnitude < 160f * 160f) LocalSidewalks.Add(i);
            }
        }

        void OnDestroy() { LocalSidewalks.Clear(); s_localCenter = new Vector3(1e9f, 0f, 0f); }

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
            var net = TrafficManager.Network;
            if (net == null || Time.time < m_next) return;
            m_next = Time.time + checkInterval;

            var player = Ped.Instance;
            if (player == null) return;
            Vector3 focus = player.transform.position;

            for (int i = m_peds.Count - 1; i >= 0; i--)
            {
                var w = m_peds[i];
                if (w == null) { m_peds.RemoveAt(i); continue; }
                if (Vector3.Distance(w.transform.position, focus) > despawnDistance && !IsVisible(w.transform.position))
                {
                    Destroy(w.gameObject);
                    m_peds.RemoveAt(i);
                }
            }

            // solo in paese (in campagna non c'è nessuno a passeggio)
            var town = world.GetNearestTown(focus, out _);
            if (town == null || world.FuoriPaese(town, focus) > 30f) return;
            RefreshLocal(net, focus);
            if (m_peds.Count >= maxPeds || LocalSidewalks.Count == 0) return;

            int spawnBudget = m_peds.Count < maxPeds / 2 ? 2 : 1;
            for (int attempt = 0; attempt < 55 && spawnBudget > 0 && m_peds.Count < maxPeds; attempt++)
            {
                var sw = net.sidewalks[LocalSidewalks[m_rng.Next(LocalSidewalks.Count)]];
                float d = Vector3.Distance(sw.pos, focus);
                if (d < spawnMin || d > spawnMax) continue;
                Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * (m_rng.NextDouble() < 0.5 ? -1f : 1f);
                Vector3 pos = Rilievo.A(sw.pos + side * (sw.halfWidth + 1.1f));
                if (IsVisible(pos) && d < 35f) continue;
                if (!Posto(world, pos)) continue;
                // uno su cinque sta già parlando con qualcuno, in due o ogni tanto in tre
                int quanti = m_rng.NextDouble() >= 0.2 ? 1 : m_rng.NextDouble() < 0.25 ? 3 : 2;
                if (m_peds.Count + quanti > maxPeds) quanti = 1;
                for (int k = 0; k < quanti && quanti > 1; k++)
                    if (!Posto(world, Rilievo.A(Chiacchiera.Posto(pos, sw.dir, k, quanti)))) quanti = 1;
                try
                {
                    m_insieme.Clear();
                    for (int k = 0; k < quanti; k++)
                    {
                        Vector3 q = quanti > 1 ? Rilievo.A(Chiacchiera.Posto(pos, sw.dir, k, quanti)) : pos;
                        int pedModel = CharacterCatalog.PickPedestrianModel(m_rng, models);
                        var ped = Ped.Spawn(pedModel, q + Vector3.up * 0.3f,   // sopra il marciapiede rialzato
                            Quaternion.LookRotation(quanti > 1 ? new Vector3(pos.x - q.x, 0f, pos.z - q.z) : sw.dir));
                        var walker = ped.gameObject.AddComponent<SalentoWalker>();
                        walker.Init(ped, m_rng.Next());
                        m_peds.Add(walker);
                        m_insieme.Add(walker);
                    }
                    if (quanti > 1) Chiacchiera.Insieme(m_insieme, pos);
                    spawnBudget--;
                }
                catch (System.Exception e)
                {
                    Debug.LogWarning("[Salento] Pedone non creato: " + e.Message);
                    break;
                }
            }
        }

        /// <summary>Ci sta una persona in piedi?</summary>
        static bool Posto(SalentoWorld world, Vector3 p) =>
            world.IsOnLand(p) && !Physics.CheckCapsule(p + Vector3.up * 0.5f, p + Vector3.up * 1.6f, 0.4f, ~0, QueryTriggerInteraction.Ignore);

        static bool IsVisible(Vector3 p)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            Vector3 v = cam.WorldToViewportPoint(p + Vector3.up);
            return v.z > 0 && v.x > -0.1f && v.x < 1.1f && v.y > -0.1f && v.y < 1.1f;
        }
    }

    /// <summary>Passeggiata di un pedone: meta sul marciapiede, pausa, nuova meta.</summary>
    public class SalentoWalker : MonoBehaviour
    {
        Ped m_ped;
        System.Random m_rng;
        Vector3? m_dest;
        float m_pauseUntil, m_giveUpAt, m_fleeUntil, m_nextCarCheck, m_lastNearMissAt, m_coverUntil;
        static readonly string[] s_pose = { "Telefono", "Braccia", "Fuma" };
        Vector3 m_lungo;        // da che parte va il marciapiede verso cui cammina
        public Ped Ped => m_ped;
        /// <summary>Con chi sta parlando; null se va per i fatti suoi.</summary>
        public Chiacchiera Chiacchiera;
        /// <summary>Cammina senza fretta: se qualcuno lo chiama si ferma.</summary>
        public bool Libero => enabled && m_ped != null && Chiacchiera == null && !InFuga && Time.time >= m_pauseUntil && Time.time >= m_coverUntil
            && !m_ped.IsDead && !m_ped.IsInCraft && !m_ped.ATerra && !m_ped.IsSwimming;
        static float s_lastFight;
        float m_lastHealth;

        public void Init(Ped ped, int seed)
        {
            m_ped = ped;
            m_rng = new System.Random(seed);
            m_lastHealth = ped.Health;
        }

        /// <summary>Sta scappando? Chi è spento (un bagnante steso al sole) lo guarda per sapere quando alzarsi.</summary>
        public bool InFuga => Time.time < m_fleeUntil;

        /// <summary>Fa scappare il pedone da una minaccia (es. spari nelle vicinanze).</summary>
        public void PanicFrom(Vector3 threatPos, float duration = 11f)
        {
            Chiacchiera?.Lascia(this);
            m_fleeUntil = Mathf.Max(m_fleeUntil, Time.time + duration);
            m_pauseUntil = 0f;
            Vector3 away = transform.position - threatPos;
            away.y = 0f;
            if (away.sqrMagnitude < 0.01f) away = transform.forward;
            away.Normalize();
            // via dalla minaccia, ma su terraferma: prova a girare un po' se dritto c'è il mare
            var world = SalentoWorld.Instance;
            Vector3 here = transform.position;
            m_dest = here + away * 48f;
            foreach (float a in s_fleeAngles)
            {
                Vector3 p = here + Quaternion.Euler(0f, a, 0f) * away * 40f;
                if (world == null || world.IsOnLand(p)) { m_dest = p; break; }
            }
            m_giveUpAt = Time.time + duration;
        }

        /// <summary>Spari vicini: si butta giù con le mani sulla testa per qualche secondo, poi scappa.</summary>
        public void Riparati(Vector3 threatPos)
        {
            PanicFrom(threatPos, 16f);
            if (!enabled) return;                // un bagnante: prima si alza
            m_coverUntil = Time.time + 2.5f + (float)m_rng.NextDouble() * 2.5f;
            m_ped.IsTalking = false;
            m_ped.Gesto("Riparati");
        }

        /// <summary>Una rissa: chi passa vicino (e non scappa già) si ferma a guardare.</summary>
        public static void FightNearby(Vector3 pos, Ped a, Ped b)
        {
            if (Time.time - s_lastFight < 1f) return;
            s_lastFight = Time.time;
            foreach (var p in Ped.All)
            {
                if (p == null || p == a || p == b || p.IsDead || p.IsInVehicle) continue;
                var w = p.GetComponent<SalentoWalker>();
                if (w == null || !w.enabled || Time.time < w.m_fleeUntil || Flat(p.transform.position - pos).magnitude > 14f || w.m_rng.NextDouble() > 0.6) continue;
                w.Chiacchiera?.Lascia(w);
                w.m_pauseUntil = Time.time + 5f + (float)w.m_rng.NextDouble() * 5f;
                w.m_dest = null;
                w.Stand();
                p.IsTalking = false;
                Vector3 to = Flat(pos - p.transform.position);
                if (to.sqrMagnitude > 0.01f) p.transform.rotation = Quaternion.LookRotation(to);
                p.Gesto("Guarda");
            }
        }

        static readonly float[] s_fleeAngles = { 0f, 30f, -30f, 60f, -60f, 90f, -90f };

        void Update()
        {
            if (m_ped == null) return;
            if (m_ped.Health <= 0 || m_ped.IsInVehicle) return;

            // colpito: scappa lontano dal giocatore
            if (m_ped.Health < m_lastHealth - 0.5f)
            {
                var attacker = m_ped.LastAttacker != null ? m_ped.LastAttacker : Ped.Instance;
                PanicFrom(attacker != null ? attacker.transform.position : transform.position - transform.forward, 12f);
                m_coverUntil = 0f;
            }
            if (Time.time < m_coverUntil) { Stand(); return; }
            m_lastHealth = m_ped.Health;

            // schivata e protesta se un'auto veloce sfiora il pedone
            if (Time.time >= m_nextCarCheck)
            {
                m_nextCarCheck = Time.time + 0.35f;
                for (int i = 0; i < Car.All.Count; i++)
                {
                    var car = Car.All[i];
                    float spd = car != null ? car.Speed : 0f;
                    if (car == null || car.IsWrecked || Mathf.Abs(spd) < 4.5f) continue;
                    Vector3 rel = transform.position - car.transform.position;
                    rel.y = 0f;
                    // direzione in cui si muove davvero (anche in retromarcia), e zona lunga quanto il mezzo + 0,7 s di corsa
                    Vector3 vdir = car.transform.forward * Mathf.Sign(spd); vdir.y = 0f; vdir.Normalize();
                    Vector3 side = Vector3.Cross(Vector3.up, vdir);
                    float ahead = Vector3.Dot(vdir, rel), lat = Vector3.Dot(side, rel);
                    float halfLen = car.BodySize.z * 0.5f;
                    if (ahead > -halfLen && ahead < halfLen + 1.5f + Mathf.Abs(spd) * 0.7f && Mathf.Abs(lat) < car.HalfWidth + 1.3f)
                    {
                        if (lat < 0f) side = -side;
                        m_dest = transform.position + side * 6f;
                        m_giveUpAt = Time.time + 2.2f;   // altrimenti una meta scaduta cancella subito la schivata
                        m_fleeUntil = Mathf.Max(m_fleeUntil, Time.time + 2.2f);
                        if (Time.time - m_lastNearMissAt > 6f)
                        {
                            m_lastNearMissAt = Time.time;
                            SalentoChatter.SayNearMiss(transform);
                        }
                        break;
                    }
                }
            }

            bool fleeing = Time.time < m_fleeUntil;

            if (Chiacchiera != null)
            {
                if (!fleeing) { Chiacchiera.Segui(this); return; }
                Chiacchiera.Lascia(this);
            }

            if (!fleeing && Time.time < m_pauseUntil)
            {
                Stand();
                return;
            }

            if (m_dest == null || Time.time > m_giveUpAt || Flat(m_dest.Value - transform.position).magnitude < 1.5f)
            {
                if (m_dest != null && !fleeing && m_rng.NextDouble() < 0.35)
                {
                    // si ferma un po': se passa qualcuno che conosce ci parla, se no telefono, braccia conserte, sigaretta, o guarda in giro
                    bool arrivato = Flat(m_dest.Value - transform.position).magnitude < 1.5f;
                    m_pauseUntil = Time.time + 3f + (float)m_rng.NextDouble() * 6f;
                    double r = m_rng.NextDouble();
                    m_ped.IsTalking = false;
                    m_dest = null;
                    Stand();
                    if (r < 0.5 && arrivato && Chiacchiera.Incontra(this, PedestrianManager.Passanti, m_lungo)) return;
                    if (r < 0.8) m_ped.Gesto(s_pose[m_rng.Next(s_pose.Length)]);
                    return;
                }
                PickDestination();
            }

            m_ped.IsTalking = false;
            Vector3 dir = m_dest.HasValue ? m_ped.PathDirection(m_dest.Value) : Vector3.zero;
            m_ped.IsWalkOn = !fleeing;
            m_ped.IsRunOn = fleeing;
            m_ped.Movement = dir;
            m_ped.Heading = Vector3.zero;
        }

        /// <summary>Finito di parlare: un attimo, e si rimette in cammino.</summary>
        public void Riparte(float fra)
        {
            m_dest = null;
            m_pauseUntil = Time.time + fra;
        }

        public void Stand()
        {
            m_ped.IsWalkOn = false;
            m_ped.IsRunOn = false;
            m_ped.Movement = Vector3.zero;
        }

        void PickDestination()
        {
            var net = TrafficManager.Network;
            Vector3 here = transform.position;
            m_lungo = Vector3.zero;
            var local = PedestrianManager.LocalSidewalks;
            if (net != null && local.Count > 0)
            {
                for (int i = 0; i < 30; i++)
                {
                    var sw = net.sidewalks[local[m_rng.Next(local.Count)]];
                    float d = Flat(sw.pos - here).magnitude;
                    if (d < 12f || d > 70f) continue;
                    Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * (m_rng.NextDouble() < 0.5 ? -1f : 1f);
                    m_dest = Rilievo.A(sw.pos + side * (sw.halfWidth + 1.1f));
                    m_lungo = Flat(sw.dir);
                    m_giveUpAt = Time.time + 45f;
                    return;
                }
            }
            // niente marciapiedi vicini: due passi a caso, ma non in mare né dentro un muro
            var world = SalentoWorld.Instance;
            for (int i = 0; i < 8; i++)
            {
                Vector3 dir = Quaternion.Euler(0, (float)m_rng.NextDouble() * 360f, 0) * Vector3.forward;
                Vector3 p = Rilievo.A(here + dir * 15f);
                if (world != null && !world.IsOnLand(p)) continue;
                if (Physics.Raycast(here + Vector3.up, dir, 15f, ~0, QueryTriggerInteraction.Ignore)) continue;
                m_dest = p;
                m_giveUpAt = Time.time + 20f;
                return;
            }
            m_dest = null;                                // resta dov'è e riprova più tardi
            m_pauseUntil = Time.time + 4f;
        }

        static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
    }
}
