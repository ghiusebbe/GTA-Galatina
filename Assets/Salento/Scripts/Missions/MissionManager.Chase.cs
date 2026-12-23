using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Passo "chase": auto di scagnozzi che inseguono il giocatore e sparano dal finestrino.
    /// Finisce quando ogni inseguitore è fuori gioco (auto distrutta o tiratore morto) o seminato
    /// (più lontano di "radius" metri). Se Uccio scende e loro gli sono addosso, scendono anche loro
    /// e lo attaccano a piedi.
    /// Campi: tag, count (auto), model (auto, 580 se manca), models (facce), weapon (346 se manca),
    /// radius (distanza per seminarli, 170 m se manca), text (obiettivo).
    /// </summary>
    public partial class MissionManager
    {
        static readonly System.Random s_chaseRng = new System.Random();

        class ChaseUnit
        {
            public Car car;
            public PedAI gunman;
            public VehicleAI ai;
            public DriveByShooter shooter;
            public bool done;

            public void Release()
            {
                done = true;
                if (shooter != null) Object.Destroy(shooter);
                if (ai != null) { ai.ResumeTraffic(); ai = null; }
            }
        }

        IEnumerator Chase(MissionStep s)
        {
            int carModel = s.model > 0 ? s.model : 580;
            int weapon = s.weapon > 0 ? s.weapon : 346;
            float loseDist = s.radius > 30f ? s.radius : 170f;

            var units = new List<ChaseUnit>();
            for (int i = 0; i < Mathf.Max(1, s.count); i++)
            {
                var u = SpawnChaser(s, carModel, weapon, i);
                if (u != null) units.Add(u);
            }
            if (units.Count == 0)
            {
                Debug.LogWarning("[Salento] Chase: nessun inseguitore generato, passo saltato.");
                yield break;
            }

            m_activeHostileTag = s.tag;
            foreach (var u in units)
                AddStepMarker(MissionMarker.Follow(u.car.transform, MissionMarker.Kind.Enemy));

            while (true)
            {
                if (CheckFail()) yield break;
                Vector3 pp = m_playerPed.transform.position;
                int left = 0;
                float nearest = float.MaxValue;
                Vector3? nearestPos = null;

                foreach (var u in units)
                {
                    if (u.done) continue;
                    var ped = u.gunman != null ? u.gunman.MyPed : null;
                    bool inCar = ped != null && ped.IsInVehicle;
                    if (ped == null || ped.IsDead || (inCar && (u.car == null || u.car.IsWrecked)))
                    {
                        u.Release();
                        continue;
                    }

                    Vector3 pos = inCar ? u.car.transform.position : ped.transform.position;
                    float d = Vector3.Distance(pos, pp);
                    if (d > loseDist)
                    {
                        if (!inCar) u.gunman.StartIdling();   // sceso a piedi e seminato: smette di correrti dietro
                        u.Release();    // seminato: torna a girare nel traffico
                        continue;
                    }

                    // Uccio a piedi e loro addosso: scendono e lo attaccano
                    if (inCar && !m_playerPed.IsInVehicle && d < 16f && Mathf.Abs(u.car.Speed) < 5f)
                    {
                        if (u.shooter != null) Destroy(u.shooter);
                        if (u.ai != null) Destroy(u.ai);
                        u.ai = null;
                        ped.ExitVehicle();
                        ped.Weapon = weapon;
                        u.gunman.StartChasing(m_playerPed);
                    }

                    left++;
                    if (d < nearest) { nearest = d; nearestPos = pos; }
                }

                if (left == 0) yield break;
                CurrentTarget = nearestPos;
                CurrentObjective = $"{s.text} ({left} rimasti · {Mathf.RoundToInt(nearest)} / {Mathf.RoundToInt(loseDist)} m)";
                yield return null;
            }
        }

        ChaseUnit SpawnChaser(MissionStep s, int carModel, int weapon, int index)
        {
            var world = SalentoWorld.Instance;
            var net = TrafficManager.Network;
            Vector3 focus = m_playerPed.transform.position;
            Vector3 pos = Vector3.zero, dir = Vector3.forward;
            int from = -1, to = -1;
            bool found = false;

            // un punto di strada fra 70 e 140 m, meglio se fuori vista, con l'auto che punta verso Uccio
            if (net != null && world != null)
            {
                for (int attempt = 0; attempt < 14 && !found; attempt++)
                {
                    int n = net.RandomNodeAround(focus, 70f, 140f, s_chaseRng);
                    if (n < 0) break;
                    var node = net.nodes[n];
                    if (node.edges.Count == 0) continue;
                    int best = node.edges[0].to;
                    float bestDot = -2f;
                    Vector3 toPlayer = (focus - node.pos).normalized;
                    for (int i = 0; i < node.edges.Count; i++)
                    {
                        Vector3 e = (net.nodes[node.edges[i].to].pos - node.pos).normalized;
                        float dot = Vector3.Dot(e, toPlayer);
                        if (dot > bestDot) { bestDot = dot; best = node.edges[i].to; }
                    }
                    Vector3 dd = net.nodes[best].pos - node.pos;
                    dd.y = 0f;
                    if (dd.sqrMagnitude < 4f) continue;
                    dd.Normalize();
                    Vector3 p = Rilievo.A(node.pos + Vector3.Cross(Vector3.up, dd) * 1.8f + dd * (index * 9f));
                    if (!world.IsOnLand(p)) continue;
                    if (attempt < 10 && TrafficManager.IsVisible(p)) continue;
                    if (!TrafficManager.FitsAt(carModel, p, Quaternion.LookRotation(dd))) continue;
                    pos = p; dir = dd; from = n; to = best; found = true;
                }
            }
            if (!found)
            {
                // ripiego: dietro a Uccio
                Vector3 back = -m_playerPed.transform.forward;
                back.y = 0f;
                if (back.sqrMagnitude < 0.01f) back = Vector3.back;
                back.Normalize();
                pos = world != null ? world.FindFreeSpot(focus + back * (60f + index * 10f), 2.6f) : focus + back * 60f;
                dir = -back;
            }

            var car = Car.Create(carModel, pos, Quaternion.LookRotation(dir));
            car.Paint(new Color(0.05f, 0.05f, 0.06f));   // nere, come si deve

            int model = s.models != null && s.models.Count > 0 ? s.models[index % s.models.Count] : (s.model > 0 && s.model < 400 ? s.model : 124);
            var gunman = PedAI.Spawn(model, pos + Vector3.right * 2.5f, Quaternion.LookRotation(dir));
            gunman.MyPed.Weapon = weapon;
            gunman.MyPed.EnterVehicle(car);

            VehicleAI ai = null;
            if (net != null)
            {
                ai = car.gameObject.AddComponent<VehicleAI>();
                var profile = VehicleAI.DriverProfile.Default;
                profile.aggression = 0.95f;
                profile.speedFactor = 1.12f;
                ai.InitTraffic(net, Mathf.Max(0, from), Mathf.Max(0, to), gunman.MyPed, profile, s_chaseRng.Next());
                if (from < 0) ai.ResumeTraffic();
                ai.SetPursuit(m_playerPed.transform, 0.95f);
            }

            var shooter = car.gameObject.AddComponent<DriveByShooter>();
            shooter.Setup(gunman.MyPed, car, m_playerPed, weapon);

            Tag(s.tag, car.gameObject, false);
            Tag(s.tag, gunman.gameObject, false);
            return new ChaseUnit { car = car, gunman = gunman, ai = ai, shooter = shooter };
        }
    }
}
