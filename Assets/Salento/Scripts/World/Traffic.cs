using System.Collections.Generic;
using Salento.Missions;
using SanAndreasUnity.Behaviours;
using SanAndreasUnity.Behaviours.Vehicles;
using SanAndreasUnity.Net;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Traffico: auto guidate dall'IA lungo la rete stradale (vie vere dei paesi + statali/provinciali).
    /// Nascono fuori vista attorno al giocatore e spariscono quando sono lontane.
    /// Le auto usano la fisica vera del gioco: acceleratore e sterzo, come un giocatore.
    /// </summary>
    public class TrafficManager : MonoBehaviour
    {
        public int maxCars = 12;
        public float spawnMin = 90f, spawnMax = 240f, despawnDistance = 330f;
        public float checkInterval = 1.5f;
        public int[] driverModels = { 7, 14, 15, 17, 20, 23, 29, 32, 33, 34, 43, 44, 46, 47, 48, 57, 58, 59, 60, 72, 98, 128, 132, 133, 158, 161, 184, 185, 202, 206 };

        public static RoadNetwork Network { get; private set; }

        readonly List<TrafficDriver> m_cars = new List<TrafficDriver>();
        readonly System.Random m_rng = new System.Random(4242);
        float m_nextCheck;

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (!NetStatus.IsServer || world == null || !world.IsBuilt || !Loader.HasLoaded) return;
            if (Network == null) Network = RoadNetwork.Build(world);
            if (Time.time < m_nextCheck) return;
            m_nextCheck = Time.time + checkInterval;

            var ped = Ped.Instance;
            if (ped == null) return;
            Vector3 focus = ped.transform.position;

            // via le auto lontane o finite fuori servizio
            for (int i = m_cars.Count - 1; i >= 0; i--)
            {
                var car = m_cars[i];
                if (car == null || car.Vehicle == null) { m_cars.RemoveAt(i); continue; }
                bool takenByPlayer = ped.CurrentVehicle == car.Vehicle;
                if (takenByPlayer) { car.Release(); m_cars.RemoveAt(i); continue; }
                if (Vector3.Distance(car.transform.position, focus) > despawnDistance && !IsVisible(car.transform.position))
                {
                    car.DestroyCar();
                    m_cars.RemoveAt(i);
                }
            }

            // nuove auto, una per volta, fuori dallo sguardo
            if (m_cars.Count < maxCars)
                TrySpawn(focus);
        }

        void TrySpawn(Vector3 focus)
        {
            var net = Network;
            for (int attempt = 0; attempt < 6; attempt++)
            {
                int from = net.RandomNodeAround(focus, spawnMin, spawnMax, m_rng);
                if (from < 0) return;
                var node = net.nodes[from];
                if (IsVisible(node.pos) && Vector3.Distance(node.pos, focus) < 160f) continue;
                var edge = node.edges[m_rng.Next(node.edges.Count)];
                Vector3 dir = net.nodes[edge.to].pos - node.pos;
                dir.y = 0;
                if (dir.sqrMagnitude < 1f) continue;
                Vector3 right = Vector3.Cross(Vector3.up, dir.normalized);
                Vector3 pos = node.pos + right * TrafficDriver.LaneOffset(edge.width) + Vector3.up * 0.8f;
                if (Physics.CheckBox(pos + Vector3.up * 0.6f, new Vector3(1.5f, 0.8f, 3f), Quaternion.LookRotation(dir), ~0, QueryTriggerInteraction.Ignore))
                    continue;

                try
                {
                    int model = VehicleCatalog.RandomParkedModel(m_rng, 410);
                    var v = Vehicle.Create(model, pos, Quaternion.LookRotation(dir));
                    var d = v.GetComponent<OutOfRangeDestroyer>();
                    if (d != null) Destroy(d);

                    var driver = Ped.SpawnPed(driverModels[m_rng.Next(driverModels.Length)], pos + right * 3f, Quaternion.identity, true);
                    var dd = driver.GetComponent<OutOfRangeDestroyer>();
                    if (dd != null) Destroy(dd);
                    driver.EnterVehicle(v, Vehicle.SeatAlignment.FrontLeft, true);

                    var ai = v.gameObject.AddComponent<TrafficDriver>();
                    ai.Init(net, from, edge.to, driver);
                    m_cars.Add(ai);
                }
                catch (System.Exception e)
                {
                    Debug.LogWarning("[Salento] Traffico: auto non creata: " + e.Message);
                }
                return;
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

    /// <summary>Guidatore IA di un'auto del traffico.</summary>
    public class TrafficDriver : MonoBehaviour
    {
        public Vehicle Vehicle { get; private set; }
        RoadNetwork m_net;
        int m_prev, m_cur;
        float m_speed = 8f, m_width = 7f;
        Ped m_driver;
        Rigidbody m_rb;
        float m_lastHealth;
        bool m_panic;
        float m_blockedSince = -1f;
        float m_stuckSince = -1f;

        public static float LaneOffset(float roadWidth) => Mathf.Clamp(roadWidth * 0.25f, 1.2f, 3f);

        public void Init(RoadNetwork net, int from, int to, Ped driver)
        {
            m_net = net;
            m_prev = from;
            m_cur = to;
            m_driver = driver;
            Vehicle = GetComponent<Vehicle>();
            m_rb = Vehicle != null ? Vehicle.RigidBody : null;
            m_lastHealth = Vehicle != null ? Vehicle.Health : 0f;
            ReadEdge();
        }

        void ReadEdge()
        {
            foreach (var e in m_net.nodes[m_prev].edges)
                if (e.to == m_cur) { m_speed = e.speed; m_width = e.width; return; }
        }

        /// <summary>Il giocatore ha preso l'auto: l'IA smette di guidare.</summary>
        public void Release()
        {
            Destroy(this);
        }

        public void DestroyCar()
        {
            if (m_driver != null) Destroy(m_driver.gameObject);
            if (Vehicle != null) Destroy(Vehicle.gameObject);
        }

        void SetInput(float acc, float steer, bool brake)
        {
            Vehicle.Input = new Vehicle.VehicleInput { accelerator = acc, steering = steer, isHandBrakeOn = brake };
        }

        void FixedUpdate()
        {
            if (!NetStatus.IsServer || Vehicle == null || m_net == null) return;

            // colpita o senza guidatore: si ferma e resta lì (un incidente, un pistolero...)
            if (Vehicle.Health < m_lastHealth - 1f) m_panic = true;
            m_lastHealth = Vehicle.Health;
            if (m_panic || m_driver == null || m_driver.CurrentVehicle != Vehicle)
            {
                SetInput(0f, 0f, true);
                return;
            }

            Vector3 pos = transform.position; pos.y = 0;
            var from = m_net.nodes[m_prev];
            var to = m_net.nodes[m_cur];
            Vector3 seg = to.pos - from.pos; seg.y = 0;
            Vector3 segDir = seg.sqrMagnitude > 0.01f ? seg.normalized : transform.forward;
            Vector3 right = Vector3.Cross(Vector3.up, segDir);
            Vector3 target = to.pos + right * LaneOffset(m_width);

            if ((target - pos).magnitude < Mathf.Max(5f, m_speed * 0.6f))
            {
                Advance();
                return;
            }

            // sterzo verso il punto
            Vector3 fwd = transform.forward; fwd.y = 0; fwd.Normalize();
            Vector3 toTarget = target - pos;
            float angle = Vector3.SignedAngle(fwd, toTarget, Vector3.up);
            float steer = Mathf.Clamp(angle / 35f, -1f, 1f);

            // velocità: più piano in curva e vicino a un incrocio stretto
            float targetSpeed = m_speed;
            if (Mathf.Abs(angle) > 30f) targetSpeed *= 0.45f;
            if (toTarget.magnitude < 25f && to.edges.Count > 2) targetSpeed = Mathf.Min(targetSpeed, 6f);

            float speed = Vector3.Dot(m_rb != null ? m_rb.velocity : Vector3.zero, transform.forward);

            // ostacoli davanti: auto, persone, il giocatore
            float look = 4f + Mathf.Max(0f, speed) * 1.4f;
            if (Physics.BoxCast(transform.position + Vector3.up * 0.9f + fwd * 2.6f, new Vector3(0.9f, 0.5f, 0.4f), fwd,
                    out RaycastHit hit, Quaternion.LookRotation(fwd), look, ~0, QueryTriggerInteraction.Ignore))
            {
                bool movingThing = (hit.rigidbody != null && hit.rigidbody != m_rb) || hit.collider.GetComponentInParent<Ped>() != null;
                if (movingThing)
                {
                    if (m_blockedSince < 0) m_blockedSince = Time.time;
                    // dopo qualche secondo prova a passare piano (evita i blocchi fra due auto dell'IA)
                    bool otherIsTraffic = hit.collider.GetComponentInParent<TrafficDriver>() != null;
                    targetSpeed = otherIsTraffic && Time.time - m_blockedSince > 6f ? 2f : 0f;
                }
            }
            else m_blockedSince = -1f;

            float acc = Mathf.Clamp((targetSpeed - speed) * 0.3f, -1f, 1f);
            bool handBrake = targetSpeed <= 0.01f && speed < 1.5f;
            SetInput(acc, steer, handBrake);

            // incastrata (contro un muro, ribaltata...): per un po' riprova, poi si arrende
            if (speed < 0.5f && targetSpeed > 1f)
            {
                if (m_stuckSince < 0) m_stuckSince = Time.time;
                if (Time.time - m_stuckSince > 20f) m_panic = true;
            }
            else m_stuckSince = -1f;
        }

        void Advance()
        {
            var node = m_net.nodes[m_cur];
            int next = -1;
            int options = 0;
            foreach (var e in node.edges) if (e.to != m_prev) options++;
            if (options == 0) next = m_prev; // vicolo cieco: inversione
            else
            {
                int pick = Random.Range(0, options);
                foreach (var e in node.edges)
                {
                    if (e.to == m_prev) continue;
                    if (pick-- == 0) { next = e.to; break; }
                }
            }
            m_prev = m_cur;
            m_cur = next;
            ReadEdge();
        }
    }
}
