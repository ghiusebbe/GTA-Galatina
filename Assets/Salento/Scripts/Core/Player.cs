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
        public float speedBoostUntil;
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
                if (m_ped.IsInVehicle) m_ped.ExitVehicle();
                else
                {
                    var car = NearestCar(5f);
                    if (car != null) m_ped.EnterVehicle(car);
                }
            }

            var vehicle = m_ped.CurrentVehicle;
            if (vehicle != null)
            {
                vehicle.accelerator = Input.GetAxis("Vertical");
                vehicle.steering = Input.GetAxis("Horizontal");
                vehicle.handBrake = Input.GetKey(KeyCode.Space);
                return;
            }

            Vector3 f = cam.transform.forward; f.y = 0; f.Normalize();
            Vector3 r = cam.transform.right; r.y = 0; r.Normalize();
            m_ped.Movement = f * Input.GetAxis("Vertical") + r * Input.GetAxis("Horizontal");
            m_ped.IsRunOn = Input.GetKey(KeyCode.LeftShift);
            bool aiming = Input.GetMouseButton(1);
            m_ped.Heading = aiming ? f : Vector3.zero;

            if (Input.GetMouseButton(0) && Cursor.lockState == CursorLockMode.Locked)
            {
                // mira dove guarda il centro dello schermo
                Vector3 aim = Physics.Raycast(cam.transform.position + cam.transform.forward * 3f, cam.transform.forward, out var hit, 200f, ~0, QueryTriggerInteraction.Ignore)
                    ? hit.point : cam.transform.position + cam.transform.forward * 200f;
                Vector3 dir = aim - (transform.position + Vector3.up * 1.4f);
                if (!aiming && Weapons.Get(m_ped.Weapon).range < 3f) dir = transform.forward; // pugno: davanti a sé
                m_ped.Fire(dir.normalized);
            }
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
    }

    /// <summary>Telecamera in terza persona: gira col mouse, segue il giocatore o la sua auto, non passa nei muri.</summary>
    public class FollowCamera : MonoBehaviour
    {
        public float distanceOnFoot = 4.2f, distanceInCar = 8f, sensitivity = 3f;
        float m_yaw, m_pitch = 12f, m_lastMouse;

        void LateUpdate()
        {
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
            Transform target = car != null ? car.transform : ped.transform;

            if (!PlayerController.UiOpen && Cursor.lockState == CursorLockMode.Locked)
            {
                float mx = Input.GetAxis("Mouse X"), my = Input.GetAxis("Mouse Y");
                if (Mathf.Abs(mx) + Mathf.Abs(my) > 0.01f) m_lastMouse = Time.time;
                m_yaw += mx * sensitivity;
                m_pitch = Mathf.Clamp(m_pitch - my * sensitivity, -30f, 70f);
            }
            // in auto, se non tocchi il mouse, la telecamera torna dietro
            if (car != null && Time.time - m_lastMouse > 1.5f && Mathf.Abs(car.Speed) > 2f)
            {
                float behind = target.eulerAngles.y + (car.Speed < 0 ? 180f : 0f);
                m_yaw = Mathf.LerpAngle(m_yaw, behind, Time.deltaTime * 2f);
                m_pitch = Mathf.Lerp(m_pitch, 12f, Time.deltaTime * 2f);
            }

            Vector3 pivot = target.position + Vector3.up * (car != null ? 1.8f : 1.6f);
            Quaternion rot = Quaternion.Euler(m_pitch, m_yaw, 0);
            float dist = car != null ? distanceInCar : distanceOnFoot;
            Vector3 back = rot * Vector3.back;
            if (Physics.SphereCast(pivot, 0.25f, back, out var hit, dist, ~0, QueryTriggerInteraction.Ignore)
                && hit.collider.transform.root != target.root)
                dist = Mathf.Max(0.8f, hit.distance);
            transform.SetPositionAndRotation(pivot + back * dist, rot);
        }
    }
}
