using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// IA dei personaggi delle missioni: fermo (idle), ostile (insegue e attacca il bersaglio),
    /// alleato (segue il giocatore e attacca gli ostili vicini).
    /// </summary>
    public class PedAI : MonoBehaviour
    {
        public enum Mode { Idle, Hostile, Ally }

        public Mode mode;
        public Ped target;
        public Ped MyPed { get; private set; }

        static readonly System.Collections.Generic.List<PedAI> s_all = new System.Collections.Generic.List<PedAI>();

        void Awake() { MyPed = GetComponent<Ped>(); s_all.Add(this); }
        void OnDestroy() => s_all.Remove(this);

        public static PedAI Spawn(int model, Vector3 pos, Quaternion rot)
        {
            var ped = Ped.Spawn(model, pos, rot);
            var ai = ped.gameObject.AddComponent<PedAI>();
            ai.MyPed = ped;
            return ai;
        }

        public void StartIdling() { mode = Mode.Idle; target = null; }
        public void StartChasing(Ped who) { mode = Mode.Hostile; target = who; }
        public void Recruit(Ped leader) { mode = Mode.Ally; target = leader; }

        void Update()
        {
            var me = MyPed;
            if (me.IsDead || me.IsInVehicle) return;
            me.Movement = Vector3.zero;
            me.Heading = Vector3.zero;

            switch (mode)
            {
                case Mode.Hostile:
                    if (target != null && !target.IsDead) Attack(target, 1f);
                    break;
                case Mode.Ally:
                    var enemy = NearestHostile(25f);
                    if (enemy != null) Attack(enemy, 0.6f);
                    else if (target != null && Distance(target) > 4f)
                    {
                        me.Movement = me.PathDirection(target.transform.position);
                        me.IsRunOn = Distance(target) > 8f;
                    }
                    break;
            }
        }

        void Attack(Ped victim, float accuracy)
        {
            var me = MyPed;
            var w = Weapons.Get(me.Weapon);
            float d = Distance(victim);
            Vector3 aimAt = victim.IsInVehicle ? victim.CurrentVehicle.transform.position + Vector3.up : victim.transform.position + Vector3.up * 1.2f;
            Vector3 eye = transform.position + Vector3.up * 1.4f;
            bool canSee = !Physics.Linecast(eye, aimAt, out var hit, ~0, QueryTriggerInteraction.Ignore)
                          || hit.collider.transform.root == victim.transform.root;

            if (d > w.range * 0.8f || !canSee)
            {
                me.Movement = me.PathDirection(victim.transform.position);
                me.IsRunOn = true;
                return;
            }
            Vector3 dir = aimAt - eye;
            me.Heading = new Vector3(dir.x, 0, dir.z);
            // mira imprecisa, più da lontano
            dir = (dir.normalized + Random.insideUnitSphere * (1f - accuracy * 0.85f) * Mathf.Clamp01(d / 30f)).normalized;
            me.Fire(dir);
        }

        Ped NearestHostile(float range)
        {
            Ped best = null;
            float bestD = range;
            foreach (var ai in s_all)
            {
                var p = ai.MyPed;
                if (ai.mode != Mode.Hostile || p.IsDead) continue;
                float d = Distance(p);
                if (d < bestD) { bestD = d; best = p; }
            }
            return best;
        }

        float Distance(Ped p) => Vector3.Distance(p.transform.position, transform.position);
    }
}
