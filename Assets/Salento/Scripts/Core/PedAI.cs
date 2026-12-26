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
        /// <summary>Resta dov'è (le guardie sulle altane): spara ma non insegue.</summary>
        public bool fermo;
        /// <summary>Oltre questi metri non spara: si avvicina.</summary>
        public float portata = 34f;
        /// <summary>Mira da 0 a 1; i Carabinieri hanno la loro, che cresce con le stelle.</summary>
        public float precisione = 0.5f;
        public Ped MyPed { get; private set; }

        static readonly System.Collections.Generic.List<PedAI> s_all = new System.Collections.Generic.List<PedAI>();
        public static System.Collections.Generic.IReadOnlyList<PedAI> All => s_all;

        float m_strafeDir = 1f;
        float m_nextTacticAt;
        float m_crouchUntil;
        float m_lastHealth;
        // ritmo di fuoco umano: reazione, raffiche, pause, ricarica
        float m_fireAt;
        bool m_sawTarget;
        float m_dopoRialzo;   // quanto aspetta dopo che il bersaglio steso si è rialzato
        // Risse, tarate con Tools/simula_scontri.py (dic 2026): con 0,35-1,3 s e senza turni, tre con la mazza si vincevano la metà delle volte
        const float AttesaRialzoMin = 1.5f, AttesaRialzoMax = 3f;
        const float TurnoRissa = 1f;   // secondi fra due colpi di nemici diversi sullo stesso bersaglio
        int m_burstLeft, m_magLeft = -1, m_officer = -1;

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

        public void StartIdling() { mode = Mode.Idle; target = null; m_meta = null; if (MyPed != null) MyPed.IsCrouching = false; }
        public void StartChasing(Ped who) { mode = Mode.Hostile; target = who; m_meta = null; }
        public void Recruit(Ped leader) { mode = Mode.Ally; target = leader; m_meta = null; }
        /// <summary>Smette di fare quello che faceva e cammina fin lì (l'agente che torna alla Gazzella a inseguimento finito).</summary>
        public void VaiA(Vector3 dove) { StartIdling(); m_meta = dove; }
        Vector3? m_meta;

        void Update()
        {
            var me = MyPed;
            if (me == null || me.IsDead || me.IsInCraft || PlayerController.CutsceneActive) return;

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
                case Mode.Idle:
                    if (m_meta.HasValue)
                    {
                        Vector3 verso = m_meta.Value - transform.position; verso.y = 0f;
                        if (verso.sqrMagnitude > 2.25f) me.Movement = me.PathDirection(m_meta.Value);
                    }
                    break;
                case Mode.Hostile:
                    if (target != null && !target.IsDead) Attack(target, Accuracy());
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
            if (fermo) { me.Movement = Vector3.zero; me.IsCrouching = false; }
        }

        void Attack(Ped victim, float accuracy)
        {
            var me = MyPed;
            if (me.Andatura != null) me.Andatura = null;   // chi si batte smette di passeggiare: si muove svelto come tutti
            me.InGuardia();
            var w = Weapons.Get(me.Weapon);
            float d = Distance(victim);
            // una stella: l'agente ti corre addosso e ti blocca, niente pugni (l'arresto lo decide WantedSystem)
            if (m_officer == 1 && victim == Ped.Instance && WantedSystem.SoloArresto)
            {
                if (d > 1.3f) { me.Movement = me.PathDirection(victim.transform.position); me.IsRunOn = true; }
                return;
            }
            Vector3 aimAt = victim.IsInVehicle ? victim.CurrentVehicle.transform.position + Vector3.up
                          : victim.IsInBoat ? victim.CurrentBoat.transform.position + Vector3.up
                          : victim.IsInPlane ? victim.CurrentPlane.transform.position + Vector3.up * 1.7f
                          : victim.transform.position + Vector3.up * victim.AltezzaMira;
            Vector3 eye = transform.position + Vector3.up * (me.Basso ? me.AltezzaArma : 1.4f);
            bool canSee = !Physics.Linecast(eye, aimAt, out var hit, ~0, QueryTriggerInteraction.Ignore)
                          || hit.collider.transform.root == victim.transform.root;

            float engageRange = w.IsFirearm ? Mathf.Min(w.range * 0.78f, portata) : w.range * 0.9f;
            if (d > engageRange || !canSee)
            {
                m_sawTarget = false;
                m_crouchUntil = 0f;     // se è un muretto a coprirgli la vista, si rialza e ci guarda sopra
                me.Movement = me.PathDirection(victim.transform.position);
                me.IsRunOn = true;
                return;
            }
            // appena ti vede ci mette un attimo a reagire
            if (!m_sawTarget)
            {
                m_sawTarget = true;
                m_fireAt = Mathf.Max(m_fireAt, Time.time + Random.Range(0.45f, 0.95f));
            }

            Vector3 dir = aimAt - eye;
            Vector3 flatDir = new Vector3(dir.x, 0f, dir.z);
            if (flatDir.sqrMagnitude > 0.001f) flatDir.Normalize();
            me.Heading = flatDir;

            // a mani nude o con la mazza non si infierisce su chi è a terra: si aspetta che si rialzi e gli si lascia il tempo
            // di rimettersi in guardia, ognuno col suo (in tre non colpiscono nello stesso istante)
            if (!w.IsFirearm && victim.ATerra)
            {
                if (m_dopoRialzo <= 0f) m_dopoRialzo = Random.Range(AttesaRialzoMin, AttesaRialzoMax);
                m_fireAt = Mathf.Max(m_fireAt, Time.time + m_dopoRialzo);
                return;
            }
            m_dopoRialzo = 0f;
            // uno alla volta: se un altro l'ha appena colpito, aspetta il suo turno
            if (!w.IsFirearm && Time.time - victim.UltimaBotta < TurnoRissa) return;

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
                    move = move.normalized;
                    // niente passi laterali verso il mare o contro un muro: cambia lato, o resta fermo
                    if (!FreeStep(move))
                    {
                        m_strafeDir = -m_strafeDir;
                        move = Vector3.zero;
                    }
                    me.Movement = move * 0.75f;
                }
            }

            if (Time.time < m_fireAt) return;

            // Mira imprecisa: dipende dall'abilità, dalla distanza e da quanto si muove il bersaglio
            float accBoost = me.IsCrouching ? 0.10f : 0f;
            float acc = Mathf.Clamp01(accuracy + accBoost);
            float moving = victim.IsInVehicle && victim.CurrentVehicle.RigidBody != null
                ? Mathf.Clamp01(victim.CurrentVehicle.RigidBody.linearVelocity.magnitude / 20f)
                : victim.IsInPlane ? Mathf.Clamp01(victim.CurrentPlane.Velocita.magnitude / 20f) : (victim.Movement.sqrMagnitude > 0.1f ? 0.4f : 0f);
            float spreadScale = Mathf.Lerp(0.28f, 0.025f, acc) * (0.5f + d / 30f) * (1f + moving);
            Vector3 shotDir = (dir.normalized + Random.insideUnitSphere * spreadScale).normalized;
            if (!me.Fire(shotDir)) return;

            // raffiche con pause, e ogni tanto ricarica
            if (m_magLeft < 0) m_magLeft = MagSize(me.Weapon);
            if (w.IsFirearm && --m_magLeft <= 0)
            {
                m_magLeft = MagSize(me.Weapon);
                m_burstLeft = 0;
                m_fireAt = Time.time + Random.Range(1.6f, 2.4f);   // ricarica
                return;
            }
            if (--m_burstLeft <= 0)
            {
                m_burstLeft = me.Weapon == 352 ? Random.Range(4, 8) : me.Weapon == 346 ? Random.Range(1, 4) : 1;
                m_fireAt = Time.time + Random.Range(0.9f, 2f);
            }
        }

        static int MagSize(int weapon) => weapon == 352 ? 30 : weapon == 350 ? 2 : weapon == 357 ? 5 : 12;

        /// <summary>Precisione 0..1: i Carabinieri migliorano con le stelle (1 stella = poco più che dilettanti).</summary>
        float Accuracy()
        {
            if (m_officer < 0) m_officer = GetComponent<PatrolOfficerTag>() != null ? 1 : 0;   // il tag arriva dopo lo spawn
            if (m_officer == 1)
                return 0.12f + 0.13f * (WantedSystem.Instance != null ? WantedSystem.Instance.Stars : 1);
            return precisione;
        }

        bool FreeStep(Vector3 move)
        {
            if (move.sqrMagnitude < 0.01f) return true;
            Vector3 p = transform.position + move * 1.2f;
            var world = Salento.World.SalentoWorld.Instance;
            if (world != null && !world.IsOnLand(p)) return false;
            return !Physics.Raycast(transform.position + Vector3.up * 0.9f, move, 1.2f, ~0, QueryTriggerInteraction.Ignore);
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
