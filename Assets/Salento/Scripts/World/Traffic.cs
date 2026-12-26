using System.Collections.Generic;
using Salento.Missions;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Gestore del traffico stradale: genera e rimuove auto guidate da VehicleAI lungo la rete stradale
    /// (vie vere dei paesi + statali/provinciali) con guidatori e personalità randomizzati.
    /// </summary>
    public class TrafficManager : MonoBehaviour
    {
        public int maxCars = 16;
        public float spawnMin = 65f, spawnMax = 240f, despawnDistance = 330f;
        public float checkInterval = 1.0f;
        public bool soloInPaese;        // nella Gym: solo sulle vie del paesino, non sul viale e sull'anello
        public int[] driverModels = { 7, 14, 15, 17, 20, 23, 29, 32, 33, 34, 43, 44, 46, 47, 48, 57, 58, 59, 60, 72, 98, 128, 132, 133, 158, 161, 184, 185, 202, 206 };

        public static RoadNetwork Network { get; private set; }

        /// <summary>Il prossimo mezzo che nasce nel traffico è questo, poi torna a 0 (AutoSuCommissione: l'auto cercata deve passare davvero).</summary>
        public static int Chiesto;

        readonly List<TrafficDriver> m_cars = new List<TrafficDriver>();
        readonly System.Random m_rng = new System.Random(4242);
        float m_nextCheck;

        void Update()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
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
                if (takenByPlayer) { ParkedVehicles.Abbandonata(car.Vehicle); car.Release(); m_cars.RemoveAt(i); continue; }
                // oltre 420 m anche se è nell'inquadratura: se no le auto lontane dietro alle case restavano, e vicino non ne nascevano
                float dist = Vector3.Distance(car.transform.position, focus);
                if (dist > despawnDistance && (dist > 420f || !IsVisible(car.transform.position)))
                {
                    car.DestroyCar();
                    m_cars.RemoveAt(i);
                }
            }

            // nuove auto, una per volta, fuori dallo sguardo
            if (m_cars.Count < maxCars + (Chiesto > 0 ? 1 : 0))
                TrySpawn(focus);
        }

        void TrySpawn(Vector3 focus)
        {
            var net = Network;
            for (int attempt = 0; attempt < 12; attempt++)
            {
                int from = net.RandomNodeAround(focus, spawnMin, spawnMax, m_rng);
                if (from < 0) return;
                var node = net.nodes[from];
                if (IsVisible(node.pos) && Vector3.Distance(node.pos, focus) < 160f) continue;
                var edge = node.edges[m_rng.Next(node.edges.Count)];
                if (edge.contromano || edge.cieca || (edge.ztl && m_rng.NextDouble() < 0.7)) continue;
                if (soloInPaese && (!node.inTown || net.nodes[edge.to].edges.Exists(e => !net.nodes[e.to].inTown))) continue;      // né fuori, né sul punto di uscirne
                Vector3 dir = net.nodes[edge.to].pos - node.pos;
                dir.y = 0;
                if (dir.sqrMagnitude < 4f) continue;
                Vector3 right = Vector3.Cross(Vector3.up, dir.normalized);
                // Car.Create alza già di 0.3 m: niente salto di un metro all'arrivo
                Vector3 pos = Rilievo.A(node.pos + right * VehicleAI.Corsia(edge));
                if (!SalentoWorld.Instance.IsOnLand(pos)) continue;
                int model = Chiesto > 0 ? Chiesto : VehicleCatalog.RandomParkedModel(m_rng, 410);
                if (!FitsAt(model, pos, Quaternion.LookRotation(dir))) continue;

                try
                {
                    var v = Car.Create(model, pos, Quaternion.LookRotation(dir));

                    int driverModel = CharacterCatalog.PickDriverModel(m_rng, driverModels);
                    var driver = Ped.Spawn(driverModel, pos + right * 3f, Quaternion.identity, m_rng.Next());
                    driver.EnterVehicle(v);

                    var td = v.gameObject.AddComponent<TrafficDriver>();
                    td.Init(net, from, edge.to, driver, VehicleAI.DriverProfile.Random(m_rng), m_rng.Next());
                    m_cars.Add(td);
                    Chiesto = 0;
                }
                catch (System.Exception e)
                {
                    Debug.LogWarning("[Salento] Traffico: auto non creata: " + e.Message);
                }
                return;
            }
        }

        /// <summary>Via tutte le auto del traffico, subito.</summary>
        public void Svuota()
        {
            foreach (var car in m_cars) if (car != null) car.DestroyCar();
            m_cars.Clear();
        }

        void OnDestroy() { Network = null; Chiesto = 0; }   // statica: non deve sopravvivere al mondo che l'ha costruita

        /// <summary>C'è posto per questo modello (bus e camion sono ben più lunghi di un'utilitaria)?</summary>
        public static bool FitsAt(int model, Vector3 pos, Quaternion rot)
        {
            var size = VehicleSpec.For(VehicleCatalog.GetKind(model), model).size;
            Vector3 half = new Vector3(size.x * 0.5f + 0.2f, size.y * 0.5f, size.z * 0.5f + 0.3f);
            return !Physics.CheckBox(pos + Vector3.up * (half.y + 0.35f), half, rot, ~0, QueryTriggerInteraction.Ignore);
        }

        /// <summary>Da dove far spuntare un'auto che cerca qualcuno: una via fra min e max metri, verso di lui e dove non sta guardando.
        /// da e a sono i capi della via; falso se in pochi tentativi non si trova posto.</summary>
        public static bool ArrivaDa(Vector3 chi, float min, float max, int model, System.Random rng, out int da, out int a, out Vector3 pos, out Quaternion rot)
        {
            da = a = -1; pos = Vector3.zero; rot = Quaternion.identity;
            var net = Network;
            if (net == null) return false;
            for (int prova = 0; prova < 8; prova++)
            {
                da = net.RandomNodeAround(chi, min, max, rng);
                if (da < 0) return false;
                var node = net.nodes[da];
                if (node.edges.Count == 0) continue;

                // fra le vie che partono di lì, quella che punta più verso di lui
                float meglio = -2f;
                Vector3 verso = (chi - node.pos).normalized;
                foreach (var e in node.edges)
                {
                    float dot = Vector3.Dot((net.nodes[e.to].pos - node.pos).normalized, verso);
                    if (dot > meglio) { meglio = dot; a = e.to; }
                }
                Vector3 dir = net.nodes[a].pos - node.pos;
                dir.y = 0f;
                if (dir.sqrMagnitude < 4f) continue;
                dir.Normalize();
                pos = Rilievo.A(node.pos + Vector3.Cross(Vector3.up, dir) * 1.8f);
                rot = Quaternion.LookRotation(dir);
                if (!IsVisible(pos) && SalentoWorld.Instance.IsOnLand(pos) && FitsAt(model, pos, rot)) return true;
            }
            return false;
        }

        /// <summary>Rotazione di un'auto ferma in p, messa nel senso della via più vicina (entro 40 m); 'altrimenti' se non ce n'è.</summary>
        public static Quaternion LungoLaVia(Vector3 p, Quaternion altrimenti)
        {
            var net = Network;
            if (net == null) return altrimenti;
            float bestD = float.MaxValue;
            Vector3 best = Vector3.zero;
            foreach (int id in net.Near(p, 150f))   // largo: conta la distanza dal tratto, e un tratto lungo ha i capi lontani
            {
                var n = net.nodes[id];
                Vector3 a = n.pos; a.y = 0f;
                foreach (var e in n.edges)
                {
                    Vector3 b = net.nodes[e.to].pos; b.y = 0f;
                    Vector3 ab = b - a;
                    float len2 = ab.sqrMagnitude;
                    if (len2 < 1f) continue;
                    // distanza in piano dal tratto, non dal nodo: una via lunga ha i nodi lontani
                    Vector3 q = new Vector3(p.x, 0f, p.z);
                    float d = (a + ab * Mathf.Clamp01(Vector3.Dot(q - a, ab) / len2) - q).sqrMagnitude;
                    if (d < bestD) { bestD = d; best = e.contromano ? -ab : ab; }   // senso unico: nel verso giusto
                }
            }
            return bestD <= 40f * 40f ? Quaternion.LookRotation(best) : altrimenti;
        }

        /// <summary>Inquadrato e senza niente in mezzo: lì un'auto non deve comparire dal nulla.</summary>
        public static bool InVista(Vector3 p)
        {
            var cam = Camera.main;
            return cam != null && IsVisible(p)
                && !Physics.Linecast(cam.transform.position, p + Vector3.up * 1.5f, ~0, QueryTriggerInteraction.Ignore);
        }

        public static bool IsVisible(Vector3 p)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            Vector3 v = cam.WorldToViewportPoint(p + Vector3.up);
            return v.z > 0 && v.x > -0.1f && v.x < 1.1f && v.y > -0.1f && v.y < 1.1f;
        }
    }

    /// <summary>
    /// Wrapper retrocompatibile del traffico civile: delega tutta la guida al componente modulare VehicleAI.
    /// </summary>
    public class TrafficDriver : MonoBehaviour
    {
        public Car Vehicle => AI != null ? AI.Vehicle : GetComponent<Car>();
        public VehicleAI AI { get; private set; }

        public static float LaneOffset(float roadWidth) => VehicleAI.LaneOffset(roadWidth);

        public void Init(RoadNetwork net, int from, int to, Ped driver)
            => Init(net, from, to, driver, VehicleAI.DriverProfile.Default, 0);

        public void Init(RoadNetwork net, int from, int to, Ped driver, VehicleAI.DriverProfile profile, int seed)
        {
            AI = GetComponent<VehicleAI>() ?? gameObject.AddComponent<VehicleAI>();
            AI.InitTraffic(net, from, to, driver, profile, seed);
        }

        public void Release()
        {
            if (AI != null) AI.Release();
            Destroy(this);
        }

        public void DestroyCar()
        {
            if (AI != null) AI.DestroyCar();
            else Destroy(gameObject);
        }
    }
}
