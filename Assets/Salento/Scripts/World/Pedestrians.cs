using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Gente per strada nei paesi: nasce sui marciapiedi delle vie vere attorno al giocatore,
    /// passeggia da un punto all'altro (percorso sulla NavMesh), si ferma a chiacchierare, scappa se colpita.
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

        readonly List<SalentoWalker> m_peds = new List<SalentoWalker>();
        readonly System.Random m_rng = new System.Random(77);
        float m_next;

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
            var town = world.GetNearestTown(focus, out float dist);
            if (town == null || dist > town.radius + 30f) return;
            if (m_peds.Count >= maxPeds || net.sidewalks.Count == 0) return;

            int spawnBudget = m_peds.Count < maxPeds / 2 ? 2 : 1;
            for (int attempt = 0; attempt < 55 && spawnBudget > 0 && m_peds.Count < maxPeds; attempt++)
            {
                var sw = net.sidewalks[m_rng.Next(net.sidewalks.Count)];
                float d = Vector3.Distance(sw.pos, focus);
                if (d < spawnMin || d > spawnMax) continue;
                Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * (m_rng.NextDouble() < 0.5 ? -1f : 1f);
                Vector3 pos = sw.pos + side * (sw.halfWidth + 1.1f);
                if (IsVisible(pos) && d < 35f) continue;
                if (!world.IsOnLand(pos)) continue;
                if (Physics.CheckCapsule(pos + Vector3.up * 0.5f, pos + Vector3.up * 1.6f, 0.4f, ~0, QueryTriggerInteraction.Ignore)) continue;
                try
                {
                    int pedModel = CharacterCatalog.PickPedestrianModel(m_rng, models);
                    var ped = Ped.Spawn(pedModel, pos + Vector3.up * 0.1f,
                        Quaternion.LookRotation(sw.dir));
                    var walker = ped.gameObject.AddComponent<SalentoWalker>();
                    walker.Init(ped, m_rng.Next());
                    m_peds.Add(walker);
                    spawnBudget--;
                }
                catch (System.Exception e)
                {
                    Debug.LogWarning("[Salento] Pedone non creato: " + e.Message);
                    break;
                }
            }
        }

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
        float m_pauseUntil, m_giveUpAt, m_fleeUntil, m_nextCarCheck, m_lastNearMissAt;
        float m_lastHealth;

        public void Init(Ped ped, int seed)
        {
            m_ped = ped;
            m_rng = new System.Random(seed);
            m_lastHealth = ped.Health;
        }

        /// <summary>Fa scappare il pedone da una minaccia (es. spari nelle vicinanze).</summary>
        public void PanicFrom(Vector3 threatPos, float duration = 11f)
        {
            m_fleeUntil = Mathf.Max(m_fleeUntil, Time.time + duration);
            m_pauseUntil = 0f;
            Vector3 away = transform.position - threatPos;
            away.y = 0f;
            if (away.sqrMagnitude < 0.01f) away = transform.forward;
            m_dest = transform.position + away.normalized * 48f;
            m_giveUpAt = Time.time + duration;
        }

        void Update()
        {
            if (m_ped == null) return;
            if (m_ped.Health <= 0 || m_ped.IsInVehicle) return;

            // colpito: scappa lontano dal giocatore
            if (m_ped.Health < m_lastHealth - 0.5f)
            {
                var player = Ped.Instance;
                PanicFrom(player != null ? player.transform.position : transform.position - transform.forward, 12f);
            }
            m_lastHealth = m_ped.Health;

            // schivata e protesta se un'auto veloce sfiora il pedone
            if (Time.time >= m_nextCarCheck)
            {
                m_nextCarCheck = Time.time + 0.35f;
                for (int i = 0; i < Car.All.Count; i++)
                {
                    var car = Car.All[i];
                    if (car == null || car.IsWrecked || Mathf.Abs(car.Speed) < 4.5f) continue;
                    Vector3 rel = transform.position - car.transform.position;
                    rel.y = 0f;
                    if (rel.sqrMagnitude < 16f && Vector3.Dot(car.transform.forward, rel) > 0f)
                    {
                        Vector3 side = Vector3.Cross(Vector3.up, car.transform.forward);
                        if (Vector3.Dot(side, rel) < 0f) side = -side;
                        m_dest = transform.position + side.normalized * 6f;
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

            if (!fleeing && Time.time < m_pauseUntil)
            {
                Stand();
                return;
            }

            if (m_dest == null || Time.time > m_giveUpAt || Flat(m_dest.Value - transform.position).magnitude < 1.5f)
            {
                if (m_dest != null && !fleeing && m_rng.NextDouble() < 0.35)
                {
                    // si ferma un po' (a guardare una vetrina o a chiacchierare)
                    m_pauseUntil = Time.time + 3f + (float)m_rng.NextDouble() * 6f;
                    m_ped.IsTalking = m_rng.NextDouble() < 0.55;
                    m_dest = null;
                    Stand();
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

        void Stand()
        {
            m_ped.IsWalkOn = false;
            m_ped.IsRunOn = false;
            m_ped.Movement = Vector3.zero;
        }

        void PickDestination()
        {
            var net = TrafficManager.Network;
            Vector3 here = transform.position;
            if (net != null && net.sidewalks.Count > 0)
            {
                for (int i = 0; i < 30; i++)
                {
                    var sw = net.sidewalks[m_rng.Next(net.sidewalks.Count)];
                    float d = Flat(sw.pos - here).magnitude;
                    if (d < 12f || d > 70f) continue;
                    Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * (m_rng.NextDouble() < 0.5 ? -1f : 1f);
                    m_dest = sw.pos + side * (sw.halfWidth + 1.1f);
                    m_giveUpAt = Time.time + 45f;
                    return;
                }
            }
            // niente marciapiedi vicini: due passi a caso
            float a = (float)m_rng.NextDouble() * 360f;
            m_dest = here + Quaternion.Euler(0, a, 0) * Vector3.forward * 15f;
            m_giveUpAt = Time.time + 20f;
        }

        static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
    }
}
