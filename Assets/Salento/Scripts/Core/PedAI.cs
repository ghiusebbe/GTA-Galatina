using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// IA tattica dei personaggi delle missioni e delle pattuglie Carabinieri:
    /// - Idle, Hostile (insegue, mantiene distanza ideale per l'arma, strafa lateralmente sfruttando
    ///   l'Animator a 2 layer e si accovaccia a raffiche mentre spara), Ally (segue il giocatore e copre).
    /// </summary>
    public class PedAI : MonoBehaviour
    {
        public enum Mode { Idle, Hostile, Ally }

        public Mode mode;
        public Ped target;
        public Ped MyPed { get; private set; }

        static readonly System.Collections.Generic.List<PedAI> s_all = new System.Collections.Generic.List<PedAI>();

        float m_strafeDir = 1f;
        float m_nextTacticAt;
        float m_crouchUntil;
        float m_lastHealth;

        void Awake()
        {
            MyPed = GetComponent<Ped>();
            m_lastHealth = MyPed != null ? MyPed.Health : 100f;
            m_strafeDir = Random.value < 0.5f ? -1f : 1f;
            s_all.Add(this);
        }

        void OnDestroy() => s_all.Remove(this);

        public static PedAI Spawn(int model, Vector3 pos, Quaternion rot)
        {
            var ped = Ped.Spawn(model, pos, rot);
            var ai = ped.gameObject.AddComponent<PedAI>();
            ai.MyPed = ped;
            ai.m_lastHealth = ped.Health;
            return ai;
        }

        public void StartIdling() { mode = Mode.Idle; target = null; if (MyPed != null) MyPed.IsCrouching = false; }
        public void StartChasing(Ped who) { mode = Mode.Hostile; target = who; }
        public void Recruit(Ped leader) { mode = Mode.Ally; target = leader; }

        void Update()
        {
            var me = MyPed;
            if (me == null || me.IsDead || me.IsInVehicle || me.IsInBoat) return;

            // Se colpito, cambia subito direzione di strafe per non restare bersaglio fisso
            if (me.Health < m_lastHealth - 0.5f)
            {
                m_strafeDir = -m_strafeDir;
                m_nextTacticAt = Time.time + Random.Range(1.2f, 2.4f);
            }
            m_lastHealth = me.Health;

            me.Movement = Vector3.zero;
            me.Heading = Vector3.zero;
            me.IsRunOn = false;
            me.IsCrouching = false;

            switch (mode)
            {
                case Mode.Hostile:
                    if (target != null && !target.IsDead) Attack(target, 1f);
                    break;
                case Mode.Ally:
                    var enemy = NearestHostile(28f);
                    if (enemy != null) Attack(enemy, 0.7f);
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
            Vector3 aimAt = victim.IsInVehicle ? victim.CurrentVehicle.transform.position + Vector3.up
                          : victim.IsInBoat ? victim.CurrentBoat.transform.position + Vector3.up
                          : victim.transform.position + Vector3.up * 1.2f;
            Vector3 eye = transform.position + Vector3.up * 1.4f;
            bool canSee = !Physics.Linecast(eye, aimAt, out var hit, ~0, QueryTriggerInteraction.Ignore)
                          || hit.collider.transform.root == victim.transform.root;

            float engageRange = w.IsFirearm ? Mathf.Min(w.range * 0.78f, 34f) : w.range * 0.9f;
            if (d > engageRange || !canSee)
            {
                me.Movement = me.PathDirection(victim.transform.position);
                me.IsRunOn = true;
                return;
            }

            Vector3 dir = aimAt - eye;
            Vector3 flatDir = new Vector3(dir.x, 0f, dir.z);
            if (flatDir.sqrMagnitude > 0.001f) flatDir.Normalize();
            me.Heading = flatDir;

            // Tattica con armi da fuoco: strafe laterale in mira (2 layer Animator!) + accovacciamento periodico
            if (w.IsFirearm)
            {
                if (Time.time >= m_nextTacticAt)
                {
                    m_nextTacticAt = Time.time + Random.Range(1.6f, 3.4f);
                    if (Random.value < 0.55f) m_strafeDir = -m_strafeDir;
                    if (d > 10f && Random.value < 0.35f) m_crouchUntil = Time.time + Random.Range(1.4f, 2.6f);
                }

                bool crouch = Time.time < m_crouchUntil;
                me.IsCrouching = crouch;

                Vector3 right = Vector3.Cross(Vector3.up, flatDir);
                float preferredMin = me.Weapon == 350 ? 5.5f : 9.5f; // doppietta più vicina, pistola/fucile a distanza
                if (!crouch)
                {
                    Vector3 move = right * (m_strafeDir * 0.65f);
                    if (d < preferredMin) move -= flatDir * 0.55f;
                    else if (d > engageRange * 0.8f) move += flatDir * 0.45f;
                    me.Movement = move.normalized * 0.75f;
                }
            }

            // Mira imprecisa, più da lontano (leggermente più precisa da accovacciati)
            float accBoost = me.IsCrouching ? 0.10f : 0f;
            float spreadScale = (1f - Mathf.Clamp01(accuracy * 0.85f + accBoost)) * Mathf.Clamp01(d / 30f);
            Vector3 shotDir = (dir.normalized + Random.insideUnitSphere * spreadScale).normalized;
            me.Fire(shotDir);
        }

        Ped NearestHostile(float range)
        {
            Ped best = null;
            float bestD = range;
            for (int i = 0; i < s_all.Count; i++)
            {
                var ai = s_all[i];
                var p = ai.MyPed;
                if (ai.mode != Mode.Hostile || p == null || p.IsDead) continue;
                float d = Distance(p);
                if (d < bestD) { bestD = d; best = p; }
            }
            return best;
        }

        float Distance(Ped p) => Vector3.Distance(p.transform.position, transform.position);
    }
}
