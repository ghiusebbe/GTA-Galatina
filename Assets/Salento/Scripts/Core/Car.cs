using System.Collections.Generic;
using Salento.Missions;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Un veicolo: Rigidbody + 4 WheelCollider. Chi guida (giocatore o IA) scrive accelerator / steering / handBrake.
    /// La forma dipende dal "tipo" in veicoli.json (auto, moto, ape, furgone, camion, bus, trattore).
    /// </summary>
    public class Car : MonoBehaviour
    {
        public static readonly List<Car> All = new List<Car>();

        public int Model;
        public float Health = 1000f;
        public float MaxHealth = 1000f;
        public int TurboLevel { get; private set; }
        public int ArmorLevel { get; private set; }
        public Rigidbody RigidBody { get; private set; }
        public Ped Driver;
        public Vector3 Seat { get; private set; }
        public float HalfWidth { get; private set; }
        public bool ShowsDriver { get; private set; }   // su moto e trattori il guidatore si vede
        public bool IsWrecked => Health <= 0;

        [Range(-1, 1)] public float accelerator, steering;
        public bool handBrake = true;

        float m_maxTorque, m_maxSpeed, m_maxSteer;
        float m_baseTorque, m_baseMaxSpeed;
        readonly WheelCollider[] m_wheels = new WheelCollider[4];
        readonly Transform[] m_wheelVisuals = new Transform[4];
        readonly Quaternion[] m_wheelOffsets = new Quaternion[4]; // rotazione propria del modello della ruota

        public float Speed => RigidBody != null ? Vector3.Dot(RigidBody.linearVelocity, transform.forward) : 0f;

        public static Car Create(int model, Vector3 pos, Quaternion rot)
        {
            var spec = VehicleSpec.For(VehicleCatalog.GetKind(model));
            var go = new GameObject("Veicolo " + (VehicleCatalog.GetName(model) ?? model.ToString()));
            go.transform.SetPositionAndRotation(pos + Vector3.up * 0.3f, rot);
            var car = go.AddComponent<Car>();
            car.Setup(model, spec);
            return car;
        }

        void Setup(int model, VehicleSpec s)
        {
            Model = model;
            HalfWidth = s.size.x / 2;
            ShowsDriver = s.showsDriver;
            Seat = s.seat;
            m_baseTorque = m_maxTorque = s.torque;
            m_baseMaxSpeed = m_maxSpeed = s.maxSpeed;
            m_maxSteer = s.steer;

            RigidBody = gameObject.AddComponent<Rigidbody>();
            RigidBody.mass = s.mass;
            RigidBody.linearDamping = 0.05f;
            RigidBody.angularDamping = 0.5f;
            RigidBody.interpolation = RigidbodyInterpolation.Interpolate;
            RigidBody.centerOfMass = new Vector3(0, s.wheelRadius * 0.6f, 0);

            var visual = Looks.Vehicle(model, s, transform);
            float wx = Mathf.Max(0.3f, s.size.x / 2 - s.wheelRadius * 0.4f), wz = s.size.z / 2 - s.wheelRadius * 1.3f;
            Vector3[] pos =
            {
                new Vector3(-wx, s.wheelRadius + 0.1f, wz), new Vector3(wx, s.wheelRadius + 0.1f, wz),
                new Vector3(-wx, s.wheelRadius + 0.1f, -wz), new Vector3(wx, s.wheelRadius + 0.1f, -wz)
            };
            Vector3 size = s.size;
            if (FitToModel(visual, pos, ref s.wheelRadius, ref size))
            {
                HalfWidth = size.x / 2;
                Seat = new Vector3(ShowsDriver ? 0 : -size.x * 0.2f, Seat.y, Seat.z);
            }

            // carrozzeria sollevata da terra: il collider non deve toccare la strada, ci pensano le ruote
            var body = gameObject.AddComponent<BoxCollider>();
            float bottom = s.wheelRadius + 0.15f;
            body.size = new Vector3(size.x, size.y - bottom + 0.1f, size.z);
            body.center = new Vector3(0, bottom + body.size.y / 2, 0);

            for (int i = 0; i < 4; i++)
            {
                var wgo = new GameObject("Ruota" + i);
                wgo.transform.SetParent(transform, false);
                wgo.transform.localPosition = pos[i];
                var w = wgo.AddComponent<WheelCollider>();
                w.radius = s.wheelRadius;
                w.mass = 20f;
                w.suspensionDistance = 0.2f;
                var spring = w.suspensionSpring;
                spring.spring = s.mass * 25f;
                spring.damper = s.mass * 2.5f;
                spring.targetPosition = 0.5f;
                w.suspensionSpring = spring;
                var side = w.sidewaysFriction; side.stiffness = 1.6f; w.sidewaysFriction = side;
                m_wheels[i] = w;
                m_wheelVisuals[i] = visual != null ? Deep(visual, "Ruota" + i) : null;
                if (m_wheelVisuals[i] != null) m_wheelOffsets[i] = Quaternion.Inverse(transform.rotation) * m_wheelVisuals[i].rotation;
            }
        }

        /// <summary>
        /// Se il modello ha le ruote Ruota0..3, ruote e carrozzeria fisiche prendono le sue misure
        /// (e se è girato al contrario lo raddrizza). Restituisce false per le forme semplici senza modello.
        /// </summary>
        bool FitToModel(Transform visual, Vector3[] wheelPos, ref float wheelRadius, ref Vector3 size)
        {
            var w = new Transform[4];
            for (int i = 0; i < 4; i++)
                if ((w[i] = Deep(visual, "Ruota" + i)) == null) return false;
            if (visual.GetComponentInChildren<MeshFilter>() == null) return false;

            Vector3 L(Transform t) => transform.InverseTransformPoint(t.position);
            if (L(w[0]).z < L(w[2]).z) visual.localRotation *= Quaternion.Euler(0, 180, 0);

            var b = new Bounds(L(w[0]), Vector3.zero);
            foreach (var mf in visual.GetComponentsInChildren<MeshFilter>())
            {
                var mb = mf.sharedMesh.bounds;
                for (int c = 0; c < 8; c++)
                {
                    var corner = mb.center + Vector3.Scale(mb.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1));
                    b.Encapsulate(transform.InverseTransformPoint(mf.transform.TransformPoint(corner)));
                }
            }
            size = b.size;
            wheelRadius = Mathf.Max(0.2f, L(w[0]).y - b.min.y);
            for (int i = 0; i < 4; i++) wheelPos[i] = L(w[i]) + Vector3.up * 0.1f;
            return true;
        }

        static Transform Deep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t)
            {
                var r = Deep(c, name);
                if (r != null) return r;
            }
            return null;
        }

        void Awake() => All.Add(this);
        void OnDestroy() => All.Remove(this);

        void FixedUpdate()
        {
            if (m_wheels[0] == null) return;
            bool dead = IsWrecked || Driver == null;
            float acc = dead ? 0f : accelerator;
            float speed = Speed;

            // acceleratore all'indietro mentre si va avanti = freno (e viceversa)
            bool braking = (acc < -0.05f && speed > 1f) || (acc > 0.05f && speed < -1f);
            float torque = braking || Mathf.Abs(speed) > m_maxSpeed ? 0f : acc * m_maxTorque;
            float brake = braking ? m_maxTorque * 2f : (handBrake || dead) ? m_maxTorque * 3f : (Mathf.Abs(acc) < 0.05f ? m_maxTorque * 0.15f : 0f);
            float steer = (dead ? 0f : steering) * Mathf.Lerp(m_maxSteer, m_maxSteer * 0.35f, Mathf.Abs(speed) / 30f);

            for (int i = 0; i < 4; i++)
            {
                var w = m_wheels[i];
                if (i < 2) w.steerAngle = steer;
                else w.motorTorque = torque; // trazione posteriore
                w.brakeTorque = brake;
                if (m_wheelVisuals[i] != null)
                {
                    w.GetWorldPose(out var p, out var r);
                    m_wheelVisuals[i].SetPositionAndRotation(p, r * m_wheelOffsets[i]);
                }
            }

            // aiuto anti-ribaltamento per i mezzi a due ruote (le ruote fisiche sono comunque 4)
            if (!dead && transform.up.y < 0.6f)
                RigidBody.AddTorque(Vector3.Cross(transform.up, Vector3.up) * RigidBody.mass * 8f, ForceMode.Force);
        }

        void OnCollisionEnter(Collision c)
        {
            float hit = c.relativeVelocity.magnitude;
            if (hit > 6f) Damage((hit - 6f) * 12f);
            var ped = c.collider.GetComponentInParent<Ped>();
            if (ped != null && hit > 4f) ped.Damage(hit * 6f, Driver);
        }

        /// <summary>Applica l'elaborazione dell'Officina Don Mimmo (motore + carrozzeria rinforzata).</summary>
        public void ApplyTuning(int turboLevel, int armorLevel)
        {
            TurboLevel = Mathf.Clamp(turboLevel, 0, 3);
            ArmorLevel = Mathf.Clamp(armorLevel, 0, 1);
            float mult = 1f + TurboLevel * 0.17f;
            m_maxTorque = m_baseTorque * mult;
            m_maxSpeed = m_baseMaxSpeed * mult;
            MaxHealth = ArmorLevel > 0 ? 1800f : 1000f;
            Health = MaxHealth;
        }

        /// <summary>Vernicia la carrozzeria con una tinta salentina.</summary>
        public void Paint(Color color) => Looks.Paint(transform, color);

        public void Damage(float amount)
        {
            if (IsWrecked) return;
            Health -= amount;
            if (Health > 0) return;
            Health = 0;
            // carcassa annerita, ferma
            var black = Looks.Material("bruciato", new Color(0.08f, 0.08f, 0.08f));
            foreach (var r in GetComponentsInChildren<MeshRenderer>()) if (r.GetComponentInParent<Ped>() == null) r.sharedMaterial = black;
            if (Driver != null) Driver.Damage(1000f, null);
        }
    }

    /// <summary>Misure e prestazioni per tipo di veicolo.</summary>
    public struct VehicleSpec
    {
        public string kind;
        public Vector3 size, seat;
        public float mass, torque, maxSpeed, steer, wheelRadius;
        public bool showsDriver;

        public static VehicleSpec For(string kind)
        {
            switch (kind)
            {
                case "moto":     return new VehicleSpec { kind = kind, size = new Vector3(0.8f, 1.1f, 2f),  mass = 220,  torque = 260,  maxSpeed = 30, steer = 30, wheelRadius = 0.3f,  seat = new Vector3(0, 0.25f, -0.15f), showsDriver = true };
                case "ape":      return new VehicleSpec { kind = kind, size = new Vector3(1.3f, 1.7f, 3f),  mass = 450,  torque = 300,  maxSpeed = 15, steer = 32, wheelRadius = 0.25f, seat = new Vector3(0, 0.2f, 0.6f) };
                case "trattore": return new VehicleSpec { kind = kind, size = new Vector3(1.8f, 2.4f, 3.4f), mass = 2500, torque = 2500, maxSpeed = 10, steer = 30, wheelRadius = 0.6f,  seat = new Vector3(0, 0.9f, -0.5f), showsDriver = true };
                case "furgone":  return new VehicleSpec { kind = kind, size = new Vector3(2f, 2.4f, 5f),    mass = 2200, torque = 2200, maxSpeed = 30, steer = 30, wheelRadius = 0.36f, seat = new Vector3(-0.45f, 0.5f, 1.4f) };
                case "camion":   return new VehicleSpec { kind = kind, size = new Vector3(2.4f, 3f, 7f),    mass = 6000, torque = 5500, maxSpeed = 25, steer = 28, wheelRadius = 0.5f,  seat = new Vector3(-0.55f, 1f, 2.4f) };
                case "bus":      return new VehicleSpec { kind = kind, size = new Vector3(2.5f, 3.1f, 11f), mass = 9000, torque = 8000, maxSpeed = 24, steer = 26, wheelRadius = 0.5f,  seat = new Vector3(-0.7f, 0.9f, 4.6f) };
                default:         return new VehicleSpec { kind = "auto", size = new Vector3(1.75f, 1.45f, 4.1f), mass = 1100, torque = 1300, maxSpeed = 45, steer = 32, wheelRadius = 0.32f, seat = new Vector3(-0.38f, 0.35f, 0f) };
            }
        }
    }
}
