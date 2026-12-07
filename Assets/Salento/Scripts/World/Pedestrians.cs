using System.Collections.Generic;
using SanAndreasUnity.Behaviours;
using SanAndreasUnity.Net;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Gente per strada nei paesi: nasce sui marciapiedi delle vie vere attorno al giocatore,
    /// passeggia da un punto all'altro (percorso sulla NavMesh), si ferma a chiacchierare, scappa se colpita.
    /// Sostituisce il generatore di pedoni del motore, che cerca i percorsi di San Andreas.
    /// </summary>
    public class PedestrianManager : MonoBehaviour
    {
        public int maxPeds = 14;
        public float spawnMin = 35f, spawnMax = 95f, despawnDistance = 140f;
        public float checkInterval = 0.8f;
        // personaggi "civili" di San Andreas (anziani, gente comune): cambiali se qualcuno non convince
        public int[] models = { 7, 9, 10, 11, 12, 13, 14, 15, 31, 32, 33, 34, 35, 38, 39, 40, 41, 43, 44, 55, 56, 57, 58, 59, 60,
                                69, 72, 76, 88, 89, 93, 94, 95, 98, 128, 129, 130, 131, 132, 133, 141, 150, 151, 157, 158, 159,
                                160, 161, 196, 197, 198, 199, 206, 210, 211, 214, 215, 216, 218, 219, 224, 225, 226, 231, 232, 233 };

        readonly List<SalentoWalker> m_peds = new List<SalentoWalker>();
        readonly System.Random m_rng = new System.Random(77);
        float m_next;

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (!NetStatus.IsServer || world == null || !world.IsBuilt || !Loader.HasLoaded) return;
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

            for (int attempt = 0; attempt < 40; attempt++)
            {
                var sw = net.sidewalks[m_rng.Next(net.sidewalks.Count)];
                float d = Vector3.Distance(sw.pos, focus);
                if (d < spawnMin || d > spawnMax) continue;
                Vector3 side = Vector3.Cross(Vector3.up, sw.dir) * (m_rng.NextDouble() < 0.5 ? -1f : 1f);
                Vector3 pos = sw.pos + side * (sw.halfWidth + 1.1f);
                if (IsVisible(pos) && d < 60f) continue;
                if (!world.IsOnLand(pos)) continue;
                if (Physics.CheckCapsule(pos + Vector3.up * 0.5f, pos + Vector3.up * 1.6f, 0.4f, ~0, QueryTriggerInteraction.Ignore)) continue;
                try
                {
                    var ped = Ped.SpawnPed(models[m_rng.Next(models.Length)], pos + Vector3.up * 0.1f,
                        Quaternion.LookRotation(sw.dir), true);
                    var od = ped.GetComponent<OutOfRangeDestroyer>();
                    if (od != null) Destroy(od);
                    var walker = ped.gameObject.AddComponent<SalentoWalker>();
                    walker.Init(ped, m_rng.Next());
                    m_peds.Add(walker);
                }
                catch (System.Exception e)
                {
                    Debug.LogWarning("[Salento] Pedone non creato: " + e.Message);
                }
                break;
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
        float m_pauseUntil, m_giveUpAt, m_fleeUntil;
        float m_lastHealth;

        public void Init(Ped ped, int seed)
        {
            m_ped = ped;
            m_rng = new System.Random(seed);
            m_lastHealth = ped.Health;
        }

        void Update()
        {
            if (!NetStatus.IsServer || m_ped == null) return;
            if (m_ped.Health <= 0 || m_ped.IsInVehicle) return;

            // colpito: scappa lontano dal giocatore
            if (m_ped.Health < m_lastHealth - 0.5f)
            {
                m_fleeUntil = Time.time + 10f;
                var player = Ped.Instance;
                Vector3 away = player != null ? (transform.position - player.transform.position) : transform.forward;
                away.y = 0;
                m_dest = transform.position + away.normalized * 45f;
                m_ped.MovementAgent.Destination = m_dest;
                m_ped.MovementAgent.RunUpdate();
            }
            m_lastHealth = m_ped.Health;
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
                    // si ferma un po' (a guardare una vetrina, a salutare qualcuno)
                    m_pauseUntil = Time.time + 3f + (float)m_rng.NextDouble() * 6f;
                    m_dest = null;
                    Stand();
                    return;
                }
                PickDestination();
            }

            m_ped.MovementAgent.Destination = m_dest;
            m_ped.MovementAgent.StoppingDistance = 0.5f;
            Vector3 dir = m_ped.MovementAgent.DesiredDirectionXZ;
            m_ped.IsWalkOn = !fleeing;
            m_ped.IsRunOn = fleeing;
            m_ped.Movement = dir;
            if (dir != Vector3.zero) m_ped.Heading = dir;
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
                    m_ped.MovementAgent.Destination = m_dest;
                    m_ped.MovementAgent.RunUpdate();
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
