using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Comandi del giocatore. A piedi: WASD, Shift corre, tasto destro mira, sinistro spara/pugno, F sale in auto.
    /// In auto: W/S gas e freno/retro, A/D sterzo, Spazio freno a mano, F scende.
    /// </summary>
    public class PlayerController : MonoBehaviour
    {
        /// <summary>Impostato a true mentre è aperto un pannello UI (Diario, Centro Scommesse, Negozi).</summary>
        public static bool UiOpen;

        public KeyCode enterKey = KeyCode.F;
        public KeyCode nextWeaponKey = KeyCode.Q;
        public float speedBoostUntil;
        public bool IsAiming { get; private set; }
        Ped m_ped;

        void Awake() => m_ped = GetComponent<Ped>();

        void Update()
        {
            if (m_ped.IsDead) return;
            if (UiOpen)
            {
                m_ped.Movement = Vector3.zero;
                m_ped.Heading = Vector3.zero;
                if (m_ped.CurrentVehicle != null)
                {
                    m_ped.CurrentVehicle.accelerator = 0f;
                    m_ped.CurrentVehicle.steering = 0f;
                    m_ped.CurrentVehicle.handBrake = true;
                }
                return;
            }
            var cam = Camera.main;
            if (cam == null) return;

            m_ped.runSpeed = Time.time < speedBoostUntil ? 7.6f : 5.5f;

            if (Input.GetKeyDown(enterKey))
            {
                if (m_ped.IsInBoat) m_ped.ExitBoat();
                else if (m_ped.IsInVehicle) m_ped.ExitVehicle();
                else
                {
                    var car = NearestCar(5f);
                    if (car != null) m_ped.EnterVehicle(car);
                    else
                    {
                        var boat = NearestBoat(6.5f);
                        if (boat != null) m_ped.EnterBoat(boat);
                    }
                }
            }

            var activeBoat = m_ped.CurrentBoat;
            if (activeBoat != null)
            {
                activeBoat.throttle = Input.GetAxis("Vertical");
                activeBoat.steering = Input.GetAxis("Horizontal");
                return;
            }

            var vehicle = m_ped.CurrentVehicle;
            if (vehicle != null)
            {
                // Input diretto (Car.cs applica già sterzo progressivo adattivo alla velocità senza doppio ritardo!)
                vehicle.accelerator = Input.GetAxisRaw("Vertical");
                vehicle.steering = Input.GetAxisRaw("Horizontal");
                vehicle.handBrake = Input.GetKey(KeyCode.Space);
                return;
            }

            Vector3 f = cam.transform.forward; f.y = 0; f.Normalize();
            Vector3 r = cam.transform.right; r.y = 0; r.Normalize();
            m_ped.Movement = f * Input.GetAxis("Vertical") + r * Input.GetAxis("Horizontal");
            if (Input.GetKeyDown(KeyCode.C)) m_ped.IsCrouching = !m_ped.IsCrouching;
            m_ped.IsRunOn = Input.GetKey(KeyCode.LeftShift);
            if (m_ped.IsRunOn) m_ped.IsCrouching = false;
            HandleWeaponSwitch();

            bool aiming = Input.GetMouseButton(1);
            IsAiming = aiming;
            m_ped.Heading = aiming ? f : Vector3.zero;

            if (Input.GetMouseButton(0) && Cursor.lockState == CursorLockMode.Locked)
            {
                // mira dove guarda il centro dello schermo (ignorando il giocatore stesso)
                Vector3 aim = FindCrosshairTarget(cam);
                Vector3 from = transform.position + Vector3.up * 1.38f;
                Vector3 dir = aim - from;
                if (!aiming && !Weapons.IsFirearm(m_ped.Weapon)) dir = transform.forward;
                m_ped.Fire(dir.normalized);
            }
        }

        Vector3 FindCrosshairTarget(Camera cam)
        {
            var ray = new Ray(cam.transform.position, cam.transform.forward);
            var hits = Physics.RaycastAll(ray, 200f, ~0, QueryTriggerInteraction.Ignore);
            float bestD = float.MaxValue;
            Vector3 bestP = ray.origin + ray.direction * 200f;
            for (int i = 0; i < hits.Length; i++)
            {
                if (hits[i].collider.transform.root == transform.root) continue;
                if (hits[i].distance < 1.2f) continue;
                if (hits[i].distance < bestD) { bestD = hits[i].distance; bestP = hits[i].point; }
            }
            return bestP;
        }

        void HandleWeaponSwitch()
        {
            var mm = Salento.Missions.MissionManager.Instance;
            var save = mm != null ? mm.Save : null;
            // Tasti 1..6: selezione diretta arma posseduta
            for (int i = 0; i < Weapons.Order.Length; i++)
            {
                if (Input.GetKeyDown(KeyCode.Alpha1 + i))
                {
                    int id = Weapons.Order[i];
                    if (id == 0 || m_ped.Weapon == id || (save != null && save.HasWeapon(id)))
                        m_ped.Weapon = id;
                    return;
                }
            }
            // Q o rotellina mouse: cicla tra le armi possedute
            int delta = Input.GetKeyDown(nextWeaponKey) ? 1 : 0;
            float wheel = Input.mouseScrollDelta.y;
            if (delta == 0 && Mathf.Abs(wheel) > 0.1f) delta = wheel > 0 ? 1 : -1;
            if (delta == 0) return;

            var owned = new System.Collections.Generic.List<int>();
            foreach (int id in Weapons.Order)
                if (id == 0 || m_ped.Weapon == id || (save != null && save.HasWeapon(id)))
                    owned.Add(id);
            if (owned.Count <= 1) return;
            int cur = Mathf.Max(0, owned.IndexOf(m_ped.Weapon));
            m_ped.Weapon = owned[(cur + delta + owned.Count) % owned.Count];
        }

        Car NearestCar(float maxDist)
        {
            Car best = null;
            float bestD = maxDist;
            foreach (var c in Car.All)
            {
                if (c.IsWrecked) continue;
                float d = Vector3.Distance(c.transform.position, transform.position);
                if (d < bestD) { bestD = d; best = c; }
            }
            return best;
        }

        Boat NearestBoat(float maxDist)
        {
            Boat best = null;
            float bestD = maxDist;
            foreach (var b in Boat.All)
            {
                if (b == null) continue;
                float d = Vector3.Distance(b.transform.position, transform.position);
                if (d < bestD) { bestD = d; best = b; }
            }
            return best;
        }
    }

    /// <summary>Telecamera in terza persona: gira col mouse, segue il giocatore o la sua auto con FOV dinamico e rientro fluido, non passa nei muri.</summary>
    public class FollowCamera : MonoBehaviour
    {
        public float distanceOnFoot = 4.2f, distanceInCar = 6.6f, sensitivity = 3f;
        float m_yaw, m_pitch = 13f, m_lastMouse;
        int m_carCamMode; // 0 = normale, 1 = ravvicinata, 2 = ampia
        Vector3 m_smoothPivot;
        bool m_hasPivot;
        float m_reverseTimer;
        Camera m_cam;

        void LateUpdate()
        {
            if (m_cam == null) m_cam = GetComponent<Camera>();
            if (PlayerController.UiOpen)
            {
                Cursor.lockState = CursorLockMode.None;
                Cursor.visible = true;
            }
            else
            {
                if (Input.GetMouseButtonDown(0)) Cursor.lockState = CursorLockMode.Locked;
                if (Input.GetKeyDown(KeyCode.Escape)) Cursor.lockState = CursorLockMode.None;
                Cursor.visible = CursorLockMode.Locked != Cursor.lockState;
            }

            var ped = Ped.Instance;
            if (ped == null) return;
            var car = ped.CurrentVehicle;
            var boat = ped.CurrentBoat;
            bool inCraft = car != null || boat != null;
            Transform target = car != null ? car.transform : (boat != null ? boat.transform : ped.transform);

            if (car != null && !PlayerController.UiOpen && Input.GetKeyDown(KeyCode.V))
                m_carCamMode = (m_carCamMode + 1) % 3;

            if (!PlayerController.UiOpen && Cursor.lockState == CursorLockMode.Locked)
            {
                float mx = Input.GetAxis("Mouse X"), my = Input.GetAxis("Mouse Y");
                if (Mathf.Abs(mx) + Mathf.Abs(my) > 0.01f) m_lastMouse = Time.time;
                m_yaw += mx * sensitivity;
                m_pitch = Mathf.Clamp(m_pitch - my * sensitivity, -25f, 68f);
            }

            float craftSpeed = car != null ? car.Speed : (boat != null ? boat.Speed : 0f);
            bool lookBack = inCraft && !PlayerController.UiOpen && Input.GetKey(KeyCode.C);
            if (craftSpeed < -3.5f) m_reverseTimer += Time.deltaTime;
            else m_reverseTimer = 0f;

            // In auto/barca la telecamera rientra pronta dietro al mezzo (senza scattare di 180° per brevi manovre!)
            if (inCraft && Time.time - m_lastMouse > 0.85f && (Mathf.Abs(craftSpeed) > 0.8f || m_reverseTimer > 1.6f))
            {
                float behind = target.eulerAngles.y;
                if (car != null && car.RigidBody != null && craftSpeed > 5f)
                {
                    // In derapata fonde leggermente direzione velocità e muso per farti vedere la curva!
                    Vector3 v = car.RigidBody.linearVelocity; v.y = 0f;
                    if (v.sqrMagnitude > 25f)
                        behind = Mathf.LerpAngle(behind, Quaternion.LookRotation(v).eulerAngles.y, car.IsDrifting ? 0.45f : 0.22f);
                }
                if (m_reverseTimer > 1.6f) behind += 180f;
                float followRate = Mathf.Lerp(3.8f, 6.8f, Mathf.Clamp01(Mathf.Abs(craftSpeed) / 28f));
                m_yaw = Mathf.LerpAngle(m_yaw, behind, Time.deltaTime * followRate);
                float targetPitch = car != null && m_carCamMode == 1 ? 10f : 13.5f;
                m_pitch = Mathf.Lerp(m_pitch, targetPitch, Time.deltaTime * 3.5f);
            }

            bool aiming = !inCraft && !ped.IsSwimming && !PlayerController.UiOpen && Input.GetMouseButton(1);
            float activeYaw = lookBack ? m_yaw + 180f : m_yaw;
            Quaternion rot = Quaternion.Euler(m_pitch, activeYaw, 0);

            float carHeight = car != null ? Mathf.Clamp(car.BodySize.y * 0.85f + 0.55f, 1.45f, 3.1f) : 1.8f;
            Vector3 desiredPivot = target.position + Vector3.up * (boat != null ? 2.1f : (car != null ? carHeight : 1.58f))
                + (aiming ? rot * (Vector3.right * 0.45f) : Vector3.zero);
            if (!m_hasPivot || Vector3.SqrMagnitude(desiredPivot - m_smoothPivot) > 64f)
            {
                m_smoothPivot = desiredPivot;
                m_hasPivot = true;
            }
            else
            {
                // Smorza leggermente le micro-vibrazioni delle sospensioni sul basolato senza creare ritardo
                float damp = inCraft ? 18f : 28f;
                m_smoothPivot = Vector3.Lerp(m_smoothPivot, desiredPivot, 1f - Mathf.Exp(-damp * Time.deltaTime));
            }

            // Distanza proporzionata alla lunghezza reale del mezzo (Vespa ravvicinata, bus ampio) + tasto V
            float dist;
            if (boat != null) dist = 10.5f;
            else if (car != null)
            {
                float baseDist = Mathf.Clamp(car.BodySize.z * 1.32f + 1.15f, 4.8f, 13.5f);
                float modeMult = m_carCamMode == 1 ? 0.78f : (m_carCamMode == 2 ? 1.25f : 1.0f);
                dist = baseDist * modeMult + Mathf.Clamp(Mathf.Abs(craftSpeed) * 0.035f, 0f, 1.2f);
            }
            else dist = aiming ? 2.6f : distanceOnFoot;

            // FOV dinamico in velocità (sensazione di scatto da GTA!)
            if (m_cam != null)
            {
                float targetFov = car != null ? Mathf.Lerp(60f, 72f, Mathf.Clamp01((Mathf.Abs(craftSpeed) - 10f) / 38f)) : (aiming ? 50f : 60f);
                m_cam.fieldOfView = Mathf.Lerp(m_cam.fieldOfView, targetFov, Time.deltaTime * 5f);
            }

            Vector3 back = rot * Vector3.back;
            if (Physics.SphereCast(m_smoothPivot, 0.25f, back, out var hit, dist, ~0, QueryTriggerInteraction.Ignore)
                && hit.collider.transform.root != target.root)
                dist = Mathf.Max(0.8f, hit.distance);
            transform.SetPositionAndRotation(m_smoothPivot + back * dist, rot);
        }
    }
}
