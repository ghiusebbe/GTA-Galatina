using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Salento.Core
{
    /// <summary>
    /// Un personaggio (giocatore o no): cammina con un CharacterController, sale sulle auto, spara, muore.
    /// Chi lo muove (PlayerController, SalentoWalker, PedAI) imposta solo Movement / IsRunOn / Heading.
    /// </summary>
    [RequireComponent(typeof(CharacterController))]
    public class Ped : MonoBehaviour
    {
        /// <summary>Il personaggio del giocatore.</summary>
        public static Ped Instance { get; set; }
        public static readonly List<Ped> All = new List<Ped>();

        public int Model;
        public float Health = 100f, MaxHealth = 100f;
        public int Weapon;                      // 0 = pugni, altrimenti id in Weapons
        public Car CurrentVehicle { get; private set; }
        public bool IsInVehicle => CurrentVehicle != null;
        public bool IsDead => Health <= 0;

        // input del "cervello"
        public Vector3 Movement;                // direzione nel piano XZ (lunghezza 0..1)
        public bool IsRunOn, IsWalkOn;
        public Vector3 Heading;                 // dove guarda (0 = verso il movimento)

        public float walkSpeed = 1.6f, runSpeed = 5.5f;

        CharacterController m_cc;
        Animator m_anim;
        float m_vy, m_nextShot;
        NavMeshPath m_path;
        Vector3 m_pathDest;
        float m_pathTime = -10f;
        int m_corner;

        public static Ped Spawn(int model, Vector3 pos, Quaternion rot)
        {
            var go = new GameObject("Persona " + model);
            go.transform.SetPositionAndRotation(pos, rot);
            var cc = go.AddComponent<CharacterController>();
            cc.height = 1.75f; cc.radius = 0.3f; cc.center = new Vector3(0, 0.875f, 0);
            var ped = go.AddComponent<Ped>();
            ped.m_cc = cc;
            ped.Model = model;
            Looks.Person(model, go.transform);
            ped.RefreshAnimator();
            return ped;
        }

        void Awake()
        {
            m_cc = GetComponent<CharacterController>();
            m_path = new NavMeshPath();
            All.Add(this);
        }

        void Start()
        {
            if (m_anim == null) RefreshAnimator();
        }

        /// <summary>Collega l'Animator del modello corrente (usato allo spawn e al cambio vestito).</summary>
        public void RefreshAnimator()
        {
            m_anim = null;
            foreach (var a in GetComponentsInChildren<Animator>())
            {
                if (a.transform.name == "Aspetto_Old" || a.transform.parent?.name == "Aspetto_Old") continue;
                if (a.runtimeAnimatorController != null) { m_anim = a; break; }
            }
            if (m_anim != null && IsInVehicle) m_anim.SetBool("InCar", true);
        }

        void OnDestroy()
        {
            All.Remove(this);
            if (Instance == this) Instance = null;
        }

        void Update()
        {
            if (IsDead || IsInVehicle) return;

            Vector3 move = Vector3.ClampMagnitude(new Vector3(Movement.x, 0, Movement.z), 1f);
            float speed = move.sqrMagnitude < 0.01f ? 0f : IsRunOn ? runSpeed : walkSpeed * (IsWalkOn ? 1f : 1.6f);
            m_vy = m_cc.isGrounded ? -1f : m_vy + Physics.gravity.y * Time.deltaTime;
            m_cc.Move((move * speed + Vector3.up * m_vy) * Time.deltaTime);

            Vector3 look = Heading.sqrMagnitude > 0.01f ? Heading : move;
            look.y = 0;
            if (look.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(look), 540f * Time.deltaTime);

            if (m_anim != null)
            {
                m_anim.SetFloat("Speed", speed * move.magnitude, 0.1f, Time.deltaTime);
                m_anim.SetBool("Aim", Heading.sqrMagnitude > 0.01f && Weapons.Get(Weapon).range > 3f);
            }
        }

        /// <summary>Direzione da prendere per arrivare a dest seguendo la NavMesh (in linea retta se non c'è).</summary>
        public Vector3 PathDirection(Vector3 dest)
        {
            if (m_path == null) m_path = new NavMeshPath();
            Vector3 here = transform.position;
            if (Time.time - m_pathTime > 1.5f || (dest - m_pathDest).sqrMagnitude > 4f)
            {
                m_pathTime = Time.time;
                m_pathDest = dest;
                m_corner = 1;
                if (!NavMesh.SamplePosition(here, out var a, 3f, NavMesh.AllAreas) ||
                    !NavMesh.SamplePosition(dest, out var b, 6f, NavMesh.AllAreas) ||
                    !NavMesh.CalculatePath(a.position, b.position, NavMesh.AllAreas, m_path))
                    m_path.ClearCorners();
            }
            var corners = m_path.corners;
            while (m_corner < corners.Length && Flat(corners[m_corner] - here).magnitude < 0.8f) m_corner++;
            Vector3 to = m_corner < corners.Length ? corners[m_corner] - here : dest - here;
            to.y = 0;
            return to.sqrMagnitude < 0.04f ? Vector3.zero : to.normalized;
        }

        // ------------------------------------------------------------------ danni

        public void Damage(float amount, Ped attacker)
        {
            if (IsDead) return;
            Health -= amount;
            if (Health > 0) return;
            Health = 0;
            if (IsInVehicle) ExitVehicle();
            Movement = Vector3.zero;
            if (m_cc != null) m_cc.enabled = false;
            if (m_anim != null) m_anim.enabled = false;   // si ferma la posa e cade di lato
            transform.rotation = Quaternion.Euler(-90f, transform.eulerAngles.y, 0); // a terra
            transform.position += Vector3.up * 0.3f;
            if (this != Instance) Destroy(gameObject, 30f);
        }

        // ------------------------------------------------------------------ armi

        /// <summary>Spara (o tira un pugno) verso dir. Restituisce false se l'arma non è ancora pronta.</summary>
        public bool Fire(Vector3 dir)
        {
            if (IsDead || IsInVehicle || Time.time < m_nextShot) return false;
            var w = Weapons.Get(Weapon);
            m_nextShot = Time.time + w.interval;
            if (m_anim != null && w.range <= 3f) m_anim.SetTrigger("Punch");
            Vector3 from = transform.position + Vector3.up * 1.4f;
            Heading = new Vector3(dir.x, 0, dir.z);
            if (Physics.Raycast(from + dir * 0.4f, dir, out var hit, w.range, ~0, QueryTriggerInteraction.Ignore))
            {
                var ped = hit.collider.GetComponentInParent<Ped>();
                if (ped != null && ped != this) ped.Damage(w.damage, this);
                var car = hit.collider.GetComponentInParent<Car>();
                if (car != null) car.Damage(w.damage);
                if (hit.rigidbody != null) hit.rigidbody.AddForceAtPosition(dir * w.damage * 20f, hit.point);
                if (w.range > 3f) Weapons.Tracer(from, hit.point);
            }
            else if (w.range > 3f) Weapons.Tracer(from, from + dir * w.range);
            return true;
        }

        // ------------------------------------------------------------------ auto

        public void EnterVehicle(Car car)
        {
            if (car == null || IsDead || car.IsWrecked) return;
            if (car.Driver != null && car.Driver != this) car.Driver.ExitVehicle();
            CurrentVehicle = car;
            car.Driver = this;
            if (m_cc != null) m_cc.enabled = false;
            transform.SetParent(car.transform, false);
            transform.localPosition = car.Seat;
            transform.localRotation = Quaternion.identity;
            SetVisible(car.ShowsDriver);
            if (m_anim != null) m_anim.SetBool("InCar", true);
        }

        public void ExitVehicle()
        {
            var car = CurrentVehicle;
            if (car == null) return;
            CurrentVehicle = null;
            if (car.Driver == this) car.Driver = null;
            car.accelerator = car.steering = 0;
            car.handBrake = true;
            transform.SetParent(null, true);
            transform.position = FindSafeExitPosition(car);
            transform.rotation = Quaternion.Euler(0, car.transform.eulerAngles.y, 0);
            if (m_cc != null) m_cc.enabled = !IsDead;
            SetVisible(true);
            if (m_anim != null) m_anim.SetBool("InCar", false);
        }

        static Vector3 FindSafeExitPosition(Car car)
        {
            Vector3 c = car.transform.position;
            Vector3 r = car.transform.right; r.y = 0; if (r.sqrMagnitude > 0.001f) r.Normalize(); else r = Vector3.right;
            Vector3 f = car.transform.forward; f.y = 0; if (f.sqrMagnitude > 0.001f) f.Normalize(); else f = Vector3.forward;
            float sideDist = car.HalfWidth + 0.75f;
            Vector3[] candidates =
            {
                c - r * sideDist,
                c + r * sideDist,
                c - f * 3.2f,
                c + f * 3.2f,
                c - r * (sideDist + 1.2f),
                c + r * (sideDist + 1.2f),
            };
            var world = Salento.World.SalentoWorld.Instance;
            foreach (var p in candidates)
            {
                Vector3 q = new Vector3(p.x, c.y + 0.15f, p.z);
                if (world != null && !world.IsOnLand(q)) continue;
                if (!Physics.CheckCapsule(q + Vector3.up * 0.45f, q + Vector3.up * 1.55f, 0.35f, ~0, QueryTriggerInteraction.Ignore))
                    return q + Vector3.up * 0.15f;
            }
            if (world != null) return world.FindFreeSpot(c, 0.8f) + Vector3.up * 0.2f;
            return c - r * sideDist + Vector3.up * 0.3f;
        }

        void SetVisible(bool v)
        {
            foreach (var r in GetComponentsInChildren<Renderer>()) r.enabled = v;
        }

        static Vector3 Flat(Vector3 v) { v.y = 0; return v; }
    }
}
