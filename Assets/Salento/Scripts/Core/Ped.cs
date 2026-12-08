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
        public Boat CurrentBoat { get; private set; }
        public bool IsInVehicle => CurrentVehicle != null;
        public bool IsInBoat => CurrentBoat != null;
        public bool IsSwimming { get; private set; }
        public bool IsDead => Health <= 0;

        // input del "cervello"
        public Vector3 Movement;                // direzione nel piano XZ (lunghezza 0..1)
        public bool IsRunOn, IsWalkOn, IsCrouching, IsTalking;
        public Vector3 Heading;                 // dove guarda (0 = verso il movimento)

        public float walkSpeed = 1.6f, runSpeed = 5.5f;

        CharacterController m_cc;
        Animator m_anim;
        readonly HashSet<int> m_animParams = new HashSet<int>();
        int m_visualWeapon = -1;
        int m_punchCombo;
        float m_cycleOffset;
        float m_vy, m_nextShot;
        NavMeshPath m_path;
        Vector3 m_pathDest;
        float m_pathTime = -10f;
        int m_corner;

        static readonly int P_Speed = Animator.StringToHash("Speed");
        static readonly int P_CycleOffset = Animator.StringToHash("CycleOffset");
        static readonly int P_InCar = Animator.StringToHash("InCar");
        static readonly int P_OnMoto = Animator.StringToHash("OnMoto");
        static readonly int P_Talking = Animator.StringToHash("Talking");
        static readonly int P_Crouch = Animator.StringToHash("Crouch");
        static readonly int P_Swimming = Animator.StringToHash("Swimming");
        static readonly int P_Dead = Animator.StringToHash("Dead");
        static readonly int P_Aim = Animator.StringToHash("Aim");
        static readonly int P_Armed = Animator.StringToHash("Armed");
        static readonly int P_Punch = Animator.StringToHash("Punch");
        static readonly int P_PunchIndex = Animator.StringToHash("PunchIndex");
        static readonly int P_Shoot = Animator.StringToHash("Shoot");
        static readonly int P_Hit = Animator.StringToHash("Hit");
        static readonly int P_Interact = Animator.StringToHash("Interact");

        static int s_spawnCounter = 1;

        public static Ped Spawn(int model, Vector3 pos, Quaternion rot, int variantSeed = 0)
        {
            var go = new GameObject("Persona " + model);
            go.transform.SetPositionAndRotation(pos, rot);
            var cc = go.AddComponent<CharacterController>();
            cc.height = 1.75f; cc.radius = 0.3f; cc.center = new Vector3(0, 0.875f, 0);
            var ped = go.AddComponent<Ped>();
            ped.m_cc = cc;
            ped.Model = model;
            if (!All.Contains(ped)) All.Add(ped);
            int seed = variantSeed != 0 ? variantSeed : (s_spawnCounter++ * 7919 + model * 31);
            Looks.Person(model, go.transform, seed, out var profile);
            if (model != 0 && profile.speedScale > 0.4f)
            {
                ped.walkSpeed *= profile.speedScale;
                ped.runSpeed *= Mathf.Lerp(1f, profile.speedScale, 0.5f);
            }
            if (model != 0 && profile.heightScale > 0.5f)
            {
                cc.height = 1.75f * profile.heightScale;
                cc.center = new Vector3(0, cc.height * 0.5f, 0);
            }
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
            m_animParams.Clear();
            foreach (var a in GetComponentsInChildren<Animator>())
            {
                if (a.transform.name == "Aspetto_Old" || a.transform.parent?.name == "Aspetto_Old") continue;
                if (a.runtimeAnimatorController != null) { m_anim = a; break; }
            }
            if (m_anim != null)
            {
                foreach (var p in m_anim.parameters) m_animParams.Add(p.nameHash);
                if (m_cycleOffset <= 0f) m_cycleOffset = Random.value;
                SetAnimFloat(P_CycleOffset, m_cycleOffset);
                if (Model != 0) m_anim.speed = Mathf.Clamp(walkSpeed / 1.6f, 0.85f, 1.15f);
                if (IsInVehicle)
                {
                    SetAnimBool(P_InCar, true);
                    SetAnimBool(P_OnMoto, CurrentVehicle != null && CurrentVehicle.ShowsDriver);
                }
                if (IsDead) SetAnimBool(P_Dead, true);
            }
            m_visualWeapon = -1;
            SyncWeaponVisual();
        }

        public void TriggerInteract() => SetAnimTrigger(P_Interact);

        void SetAnimBool(int hash, bool val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetBool(hash, val); }
        void SetAnimFloat(int hash, float val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetFloat(hash, val); }
        void SetAnimInt(int hash, int val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetInteger(hash, val); }
        void SetAnimTrigger(int hash) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetTrigger(hash); }

        public void SyncWeaponVisual()
        {
            int desired = (IsSwimming || IsInBoat) ? 0 : Weapon;
            if (m_visualWeapon == desired) return;
            m_visualWeapon = desired;
            Weapons.AttachVisual(transform, desired);
        }

        void OnDestroy()
        {
            All.Remove(this);
            if (Instance == this) Instance = null;
        }

        void Update()
        {
            SyncWeaponVisual();
            if (IsDead || IsInVehicle || IsInBoat) return;

            var world = Salento.World.SalentoWorld.Instance;
            bool inSea = world != null && !world.IsOnLand(transform.position) && transform.position.y < Boat.WaterY + 0.2f;
            Vector3 move = Vector3.ClampMagnitude(new Vector3(Movement.x, 0, Movement.z), 1f);

            if (inSea)
            {
                IsSwimming = true;
                IsCrouching = false;
                IsTalking = false;
                float swimSpeed = move.sqrMagnitude < 0.01f ? 0f : (IsRunOn ? 3.4f : 2.1f);
                float targetY = Boat.WaterY - 1.12f + Mathf.Sin(Time.time * 2.2f) * 0.04f;
                float dy = (targetY - transform.position.y) * Mathf.Clamp01(Time.deltaTime * 6f);
                m_vy = 0f;
                m_cc.Move(move * (swimSpeed * Time.deltaTime) + Vector3.up * dy);

                // Se nuotando raggiunge la terraferma, risale dolcemente sulla riva
                if (world.IsOnLand(transform.position))
                {
                    m_cc.enabled = false;
                    transform.position = new Vector3(transform.position.x, 0.12f, transform.position.z);
                    m_cc.enabled = true;
                    IsSwimming = false;
                }

                if (move.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(move), 360f * Time.deltaTime);

                if (m_anim != null)
                {
                    if (m_animParams.Contains(P_Speed)) m_anim.SetFloat(P_Speed, swimSpeed * move.magnitude, 0.15f, Time.deltaTime);
                    SetAnimBool(P_Swimming, IsSwimming);
                    SetAnimBool(P_Aim, false);
                    SetAnimBool(P_Armed, false);
                    SetAnimBool(P_Crouch, false);
                    SetAnimBool(P_Talking, false);
                }
                return;
            }

            IsSwimming = false;
            bool armed = Weapons.IsFirearm(Weapon);
            bool aiming = Heading.sqrMagnitude > 0.01f && armed;
            float speed = move.sqrMagnitude < 0.01f ? 0f
                : IsCrouching ? walkSpeed * 0.95f
                : aiming ? walkSpeed * 1.25f
                : IsRunOn ? runSpeed
                : walkSpeed * (IsWalkOn ? 1f : 1.6f);
            m_vy = m_cc.isGrounded ? -1f : m_vy + Physics.gravity.y * Time.deltaTime;
            m_cc.Move((move * speed + Vector3.up * m_vy) * Time.deltaTime);

            Vector3 look = Heading.sqrMagnitude > 0.01f ? Heading : move;
            look.y = 0;
            if (look.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(look), 540f * Time.deltaTime);

            if (m_anim != null)
            {
                if (m_animParams.Contains(P_Speed)) m_anim.SetFloat(P_Speed, speed * move.magnitude, 0.1f, Time.deltaTime);
                SetAnimBool(P_Swimming, false);
                SetAnimBool(P_Aim, aiming);
                SetAnimBool(P_Armed, armed);
                SetAnimBool(P_Crouch, IsCrouching);
                SetAnimBool(P_Talking, IsTalking && speed < 0.1f);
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
            bool killed = Health <= 0f;
            WantedSystem.NotifyPedHarmed(this, attacker, killed);
            if (!killed)
            {
                SetAnimTrigger(P_Hit);
                return;
            }
            Health = 0;
            if (IsInVehicle) ExitVehicle();
            if (IsInBoat) ExitBoat();
            Movement = Vector3.zero;
            IsSwimming = false;
            IsTalking = false;
            IsCrouching = false;
            if (m_cc != null) m_cc.enabled = false;
            if (m_anim != null && m_animParams.Contains(P_Dead))
            {
                SetAnimBool(P_Aim, false);
                SetAnimBool(P_Armed, false);
                SetAnimBool(P_Dead, true);
            }
            else
            {
                if (m_anim != null) m_anim.enabled = false;   // fallback legacy senza clip Death01
                transform.rotation = Quaternion.Euler(-90f, transform.eulerAngles.y, 0);
                transform.position += Vector3.up * 0.3f;
            }
            if (this != Instance) Destroy(gameObject, 30f);
        }

        // ------------------------------------------------------------------ armi

        /// <summary>Spara (o tira un pugno/mazzata) verso dir. Restituisce false se l'arma non è ancora pronta.</summary>
        public bool Fire(Vector3 dir)
        {
            if (IsDead || IsInVehicle || IsInBoat || IsSwimming || Time.time < m_nextShot) return false;
            SyncWeaponVisual();
            var w = Weapons.Get(Weapon);
            m_nextShot = Time.time + w.interval;
            if (dir.sqrMagnitude < 0.001f) dir = transform.forward;
            dir.Normalize();

            Vector3 flatDir = new Vector3(dir.x, 0f, dir.z);
            if (flatDir.sqrMagnitude > 0.001f)
            {
                Heading = flatDir.normalized;
                transform.rotation = Quaternion.LookRotation(Heading);
            }

            Vector3 from = transform.position + Vector3.up * 1.38f;
            SalentoAudio.PlayShot(Weapon, from);

            // 1) Corpo a corpo (Pugni, Mazza): colpisce in modo affidabile chiunque sia nel cono frontale
            if (!w.IsFirearm)
            {
                SetAnimInt(P_PunchIndex, m_punchCombo);
                m_punchCombo = 1 - m_punchCombo;
                SetAnimTrigger(P_Punch);
                Ped bestPed = null;
                float bestDist = w.range + 0.55f;
                Vector3 fwd = flatDir.sqrMagnitude > 0.001f ? flatDir.normalized : transform.forward;
                for (int i = 0; i < All.Count; i++)
                {
                    var other = All[i];
                    if (other == null || other == this || other.IsDead || other.IsInVehicle) continue;
                    Vector3 to = other.transform.position - transform.position;
                    to.y = 0f;
                    float d = to.magnitude;
                    if (d > bestDist) continue;
                    if (d > 0.35f && Vector3.Dot(fwd, to / d) < 0.30f) continue;
                    bestDist = d;
                    bestPed = other;
                }
                if (bestPed != null)
                {
                    bool wasAlive = !bestPed.IsDead;
                    bestPed.Damage(w.damage, this);
                    if (this == Instance && wasAlive) Weapons.RecordPlayerHit(bestPed.IsDead);
                    return true;
                }
                // colpisce anche veicoli davanti
                if (Physics.SphereCast(from, 0.35f, fwd, out var mhit, w.range, ~0, QueryTriggerInteraction.Ignore)
                    && mhit.collider.transform.root != transform.root)
                {
                    var car = mhit.collider.GetComponentInParent<Car>();
                    if (car != null) car.Damage(w.damage);
                }
                return true;
            }

            // 2) Armi da fuoco (Pistola, Doppietta, Mitraglietta, Fucile da caccia)
            SetAnimTrigger(P_Shoot);
            SalentoChatter.NotifyGunshot(from, this);
            Weapons.MuzzleFlash(from + transform.right * 0.14f, dir);
            int pellets = Mathf.Max(1, w.pellets);
            bool playerHitAny = false, playerKilledAny = false;

            for (int p = 0; p < pellets; p++)
            {
                Vector3 shotDir = dir;
                if (w.spread > 0f)
                    shotDir = (dir + Random.insideUnitSphere * w.spread).normalized;

                // 2a. trova l'ostacolo fisico più vicino (muro, auto, ped)
                var hits = Physics.RaycastAll(from, shotDir, w.range, ~0, QueryTriggerInteraction.Ignore);
                RaycastHit? bestHit = null;
                float bestD = w.range;
                for (int i = 0; i < hits.Length; i++)
                {
                    if (hits[i].collider.transform.root == transform.root) continue;
                    if (hits[i].distance < bestD) { bestD = hits[i].distance; bestHit = hits[i]; }
                }

                // 2b. controlla anche i Ped lungo il raggio prima dell'ostacolo (tolleranza 0.42 m sul busto)
                Ped hitPed = bestHit.HasValue ? bestHit.Value.collider.GetComponentInParent<Ped>() : null;
                Vector3 hitPoint = bestHit.HasValue ? bestHit.Value.point : from + shotDir * w.range;
                if (hitPed == null || hitPed == this)
                {
                    float bestPedD = bestD;
                    for (int i = 0; i < All.Count; i++)
                    {
                        var other = All[i];
                        if (other == null || other == this || other.IsDead || other.IsInVehicle) continue;
                        Vector3 center = other.transform.position + Vector3.up * 1.05f;
                        Vector3 rel = center - from;
                        float along = Vector3.Dot(rel, shotDir);
                        if (along < 0.2f || along >= bestPedD) continue;
                        Vector3 closest = from + shotDir * along;
                        Vector3 diff = center - closest;
                        if (diff.x * diff.x + diff.z * diff.z <= 0.42f * 0.42f && Mathf.Abs(diff.y) <= 0.92f)
                        {
                            bestPedD = along;
                            hitPed = other;
                            hitPoint = closest;
                        }
                    }
                }

                if (hitPed != null && hitPed != this)
                {
                    bool wasAlive = !hitPed.IsDead;
                    hitPed.Damage(w.damage, this);
                    if (this == Instance && wasAlive)
                    {
                        playerHitAny = true;
                        if (hitPed.IsDead) playerKilledAny = true;
                    }
                }
                else if (bestHit.HasValue)
                {
                    var car = bestHit.Value.collider.GetComponentInParent<Car>();
                    if (car != null) car.Damage(w.damage);
                    if (bestHit.Value.rigidbody != null)
                        bestHit.Value.rigidbody.AddForceAtPosition(shotDir * w.damage * 18f, bestHit.Value.point);
                }

                Weapons.Tracer(from + transform.right * 0.14f, hitPoint);
            }
            if (playerHitAny) Weapons.RecordPlayerHit(playerKilledAny);
            return true;
        }

        // ------------------------------------------------------------------ auto

        public void EnterVehicle(Car car)
        {
            if (car == null || IsDead || car.IsWrecked) return;
            if (car.Driver != null && car.Driver != this)
            {
                if (this == Instance) WantedSystem.NotifyCarStolen(car.Driver);
                car.Driver.ExitVehicle();
            }
            SalentoAudio.PlayDoor(car.transform.position);
            CurrentVehicle = car;
            car.Driver = this;
            if (m_cc != null) m_cc.enabled = false;
            transform.SetParent(car.transform, false);
            transform.localPosition = car.Seat;
            transform.localRotation = Quaternion.identity;
            SetVisible(car.ShowsDriver);
            IsTalking = false;
            IsCrouching = false;
            SetAnimBool(P_OnMoto, car.ShowsDriver);
            SetAnimBool(P_InCar, true);
        }

        public void ExitVehicle()
        {
            var car = CurrentVehicle;
            if (car == null) return;
            SalentoAudio.PlayDoor(car.transform.position);
            CurrentVehicle = null;
            if (car.Driver == this) car.Driver = null;
            car.accelerator = car.steering = 0;
            car.handBrake = true;
            transform.SetParent(null, true);
            transform.position = FindSafeExitPosition(car);
            transform.rotation = Quaternion.Euler(0, car.transform.eulerAngles.y, 0);
            m_vy = 0f;
            if (m_cc != null) m_cc.enabled = !IsDead;
            SetVisible(true);
            SetAnimBool(P_OnMoto, false);
            SetAnimBool(P_InCar, false);
        }

        // ------------------------------------------------------------------ barche

        public void EnterBoat(Boat boat)
        {
            if (boat == null || IsDead) return;
            if (boat.Driver != null && boat.Driver != this) boat.Driver.ExitBoat();
            SalentoAudio.PlayDoor(boat.transform.position);
            CurrentBoat = boat;
            boat.Driver = this;
            IsSwimming = false;
            IsTalking = false;
            IsCrouching = false;
            if (m_cc != null) m_cc.enabled = false;
            transform.SetParent(boat.transform, false);
            transform.localPosition = boat.Seat;
            transform.localRotation = Quaternion.identity;
            SetVisible(true);
            SetAnimBool(P_Swimming, false);
            SetAnimBool(P_OnMoto, true);
            SetAnimBool(P_InCar, true);
        }

        public void ExitBoat()
        {
            var boat = CurrentBoat;
            if (boat == null) return;
            SalentoAudio.PlayDoor(boat.transform.position);
            CurrentBoat = null;
            if (boat.Driver == this) boat.Driver = null;
            boat.throttle = boat.steering = 0f;
            transform.SetParent(null, true);

            // Se c'è terraferma vicino (molo/spiaggia entro 8 m), sbarca direttamente all'asciutto; altrimenti in mare a nuoto
            Vector3 c = boat.transform.position;
            Vector3 exitPos = c + boat.transform.right * 2.2f;
            exitPos.y = Boat.WaterY - 0.8f;
            var world = Salento.World.SalentoWorld.Instance;
            if (world != null)
            {
                bool foundShore = false;
                for (float r = 2.5f; r <= 9f && !foundShore; r += 2f)
                {
                    for (int a = 0; a < 12; a++)
                    {
                        Vector3 q = c + Quaternion.Euler(0f, a * 30f, 0f) * Vector3.forward * r;
                        q.y = 0.2f;
                        if (world.IsOnLand(q) && !Physics.CheckCapsule(q + Vector3.up * 0.45f, q + Vector3.up * 1.55f, 0.35f, ~0, QueryTriggerInteraction.Ignore))
                        {
                            exitPos = q;
                            foundShore = true;
                            break;
                        }
                    }
                }
            }
            transform.position = exitPos;
            transform.rotation = Quaternion.Euler(0f, boat.transform.eulerAngles.y, 0f);
            if (m_cc != null) m_cc.enabled = !IsDead;
            SetVisible(true);
            SetAnimBool(P_OnMoto, false);
            SetAnimBool(P_InCar, false);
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
