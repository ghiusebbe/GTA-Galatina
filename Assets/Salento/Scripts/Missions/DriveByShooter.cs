using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Spari dal finestrino: chi è seduto in un'auto non può usare Ped.Fire, quindi qui si simula il colpo
    /// (suono, vampata, raggio) con mira peggiore quando le auto corrono.
    /// </summary>
    public class DriveByShooter : MonoBehaviour
    {
        Ped m_shooter, m_target;
        Car m_car;
        int m_weapon;
        float m_nextShot;
        int m_burst;

        public void Setup(Ped shooter, Car car, Ped target, int weapon)
        {
            m_shooter = shooter; m_car = car; m_target = target; m_weapon = weapon;
            m_nextShot = Time.time + Random.Range(2.5f, 4f);   // un attimo per avvicinarsi
        }

        void Update()
        {
            if (m_shooter == null || m_target == null || m_car == null) { Destroy(this); return; }
            if (m_shooter.IsDead || !m_shooter.IsInVehicle || m_car.IsWrecked || m_target.IsDead) return;
            if (Time.time < m_nextShot) return;

            var w = Weapons.Get(m_weapon);
            Vector3 from = m_car.transform.position + Vector3.up * 1.3f + m_car.transform.right * 0.9f;
            Vector3 aim = m_target.IsInVehicle ? m_target.CurrentVehicle.transform.position + Vector3.up * 0.9f
                                               : m_target.transform.position + Vector3.up * m_target.AltezzaMira;
            Vector3 dir = aim - from;
            float dist = dir.magnitude;
            float range = Mathf.Max(30f, w.range * 0.8f);
            if (dist > range) { m_nextShot = Time.time + 0.4f; return; }
            dir /= dist;
            if (!ClearShot(from, dir, dist)) { m_nextShot = Time.time + 0.3f; return; }

            SalentoAudio.PlayShot(m_weapon, from);
            Weapons.MuzzleFlash(from, dir);
            SalentoChatter.NotifyGunshot(from, m_shooter);

            // mira: peggiore con la distanza e la velocità di tutte e due le auto
            float mySpeed = Mathf.Abs(m_car.Speed);
            float theirSpeed = m_target.IsInVehicle ? Mathf.Abs(m_target.CurrentVehicle.Speed) : 0f;
            float hitChance = Mathf.Clamp(0.55f - dist / 90f - (mySpeed + theirSpeed) / 120f, 0.08f, 0.55f);
            int pellets = Mathf.Max(1, w.pellets);
            for (int i = 0; i < pellets; i++)
            {
                if (Random.value > hitChance) continue;
                if (m_target.IsInVehicle)
                {
                    m_target.CurrentVehicle.Damage(w.damage * 1.4f, m_shooter);
                    Ped.MezzoColpito(m_target.CurrentVehicle, w.damage, from);
                    if (Random.value < 0.22f) m_target.Damage(w.damage * 0.5f, m_shooter);   // dal vetro
                }
                else m_target.Damage(w.damage, m_shooter);
            }

            // raffiche come a piedi, poi pausa
            if (--m_burst > 0) m_nextShot = Time.time + Mathf.Max(w.interval, 0.09f);
            else
            {
                m_burst = m_weapon == 352 ? Random.Range(4, 8) : m_weapon == 346 ? Random.Range(1, 4) : 1;
                m_nextShot = Time.time + Random.Range(1.2f, 2.4f);
            }
        }

        static readonly RaycastHit[] s_hits = new RaycastHit[12];

        bool ClearShot(Vector3 from, Vector3 dir, float dist)
        {
            int n = Physics.RaycastNonAlloc(from, dir, s_hits, dist, ~0, QueryTriggerInteraction.Ignore);
            Transform targetRoot = m_target.IsInVehicle ? m_target.CurrentVehicle.transform.root : m_target.transform.root;
            for (int i = 0; i < n; i++)
            {
                var root = s_hits[i].collider.transform.root;
                if (root == transform.root || root == targetRoot || root == m_shooter.transform.root) continue;
                if (s_hits[i].collider.GetComponentInParent<Ped>() != null) continue;   // un passante non ferma la mira
                return false;
            }
            return true;
        }
    }
}
