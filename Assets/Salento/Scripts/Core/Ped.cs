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
        public Aereo CurrentPlane { get; private set; }
        public bool IsInPlane => CurrentPlane != null;
        /// <summary>Su un mezzo qualsiasi: auto, barca o aereo.</summary>
        public bool IsInCraft => IsInVehicle || IsInBoat || IsInPlane;
        public bool IsSwimming { get; private set; }
        public bool IsDead => Health <= 0;

        // input del "cervello"
        public Vector3 Movement;                // direzione nel piano XZ (lunghezza 0..1)
        public bool IsRunOn, IsWalkOn, IsCrouching, IsTalking;
        public Vector3 Heading;                 // dove guarda (0 = verso il movimento)
        public bool JumpRequested;              // salta al prossimo frame se è a terra

        public float walkSpeed = 1.6f, runSpeed = 5.5f;

        CharacterController m_cc;
        Animator m_anim;
        public Animator Animatore => m_anim;
        Andatura m_andatura;
        /// <summary>Come cammina e come sta fermo (Core/Andature.cs); null = come tutti.</summary>
        public Andatura Andatura
        {
            get => m_andatura;
            set { m_andatura = value; if (Andature.Metti(m_anim, value, Donna)) RidaiParametri(); }
        }
        /// <summary>Ha una posa ferma tutta sua, e la tiene anche quando ascolta o aspetta.</summary>
        public bool FermoAModoSuo => m_andatura != null && !string.IsNullOrEmpty(m_andatura.fermo);
        /// <summary>Quanto è più svelto o più lento degli altri: vale per la clip, e quindi anche per i metri che fa.</summary>
        float Ritmo => Model != 0 ? Mathf.Clamp(walkSpeed / 1.6f, 0.85f, 1.15f) : 1f;
        readonly HashSet<int> m_animParams = new HashSet<int>();
        int m_visualWeapon = -1;
        int m_punchCombo;
        float m_cycleOffset;
        float m_vy, m_nextShot, m_airTime;
        NavMeshPath m_path;
        Vector3 m_pathDest;
        float m_pathTime = -10f;
        int m_corner;

        static readonly int P_Speed = Animator.StringToHash("Speed");
        static readonly int P_Guardia = Animator.StringToHash("Guardia");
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
        static readonly int P_Airborne = Animator.StringToHash("Airborne");
        static readonly int P_Morte = Animator.StringToHash("Morte");
        float m_stunUntil;
        // spostamento breve imposto dall'esterno: scatto verso chi si colpisce, arretramento di chi è colpito
        Vector3 m_spinta;
        float m_spintaFino, m_ultimoColpo = -10f;

        /// <summary>Sposta il personaggio di tot metri in tot secondi, qualunque cosa stia facendo.</summary>
        public void Spingi(Vector3 dir, float metri, float secondi)
        {
            dir.y = 0f;
            if (dir.sqrMagnitude < 0.0001f || metri <= 0f) return;
            m_spinta = dir.normalized * (metri / secondi);
            m_spintaFino = Time.time + secondi;
        }
        bool m_entering;

        // Il corpo che urta le cose, da accovacciati: nell'animazione la testa arriva a 1,17 m, e qui 8 cm sono di margine sotto i piedi.
        const float AltoAccovacciato = 1.1f / 1.75f;
        float m_alto;    // l'altezza in piedi, tenuta da parte
        static readonly Collider[] s_sopra = new Collider[16];

        /// <summary>Accovacciato davvero, col corpo più basso. IsCrouching è quello che vuole fare: sotto un soffitto basso non si rialza.</summary>
        public bool Basso { get; private set; }
        /// <summary>A che altezza dai piedi partono i suoi colpi (in auto, dal finestrino).</summary>
        public float AltezzaArma => IsInVehicle ? 0.95f : Basso ? 1f : 1.38f;
        /// <summary>A che altezza dai piedi mira chi gli spara.</summary>
        public float AltezzaMira => Basso ? 0.8f : 1.2f;

        /// <summary>Abbassa o rialza il corpo secondo IsCrouching; se sopra la testa non c'è posto resta giù.</summary>
        void Accovaccia()
        {
            if (IsCrouching == Basso || m_cc == null) return;
            if (!IsCrouching)
            {
                if (CiStaInPiedi()) Rialza(); else IsCrouching = true;
                return;
            }
            Basso = true;
            m_alto = m_cc.height;
            m_cc.height = m_alto * AltoAccovacciato;
            m_cc.center = new Vector3(0f, m_cc.height * 0.5f, 0f);    // i piedi restano dove sono
        }

        /// <summary>In piedi senza guardare se c'è posto: per chi sale su un mezzo o muore.</summary>
        void Rialza()
        {
            IsCrouching = false;
            if (!Basso) return;
            Basso = false;
            m_cc.height = m_alto;
            m_cc.center = new Vector3(0f, m_alto * 0.5f, 0f);
        }

        bool CiStaInPiedi()
        {
            float r = m_cc.radius * 0.9f;    // un po' più stretto del corpo: il muro accanto non conta
            Vector3 p = transform.position;
            int n = Physics.OverlapCapsuleNonAlloc(p + Vector3.up * (m_cc.height - r), p + Vector3.up * (m_alto + 0.05f - r), r, s_sopra, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
                if (s_sopra[i].transform.root != transform.root && s_sopra[i].GetComponentInParent<Ped>() == null) return false;
            return true;
        }

        // Per salire i gradini Unity a ogni passo solleva il corpo di 30 cm: sotto un architrave basso la testa ci sbatte e si resta inceppati.
        const float Gradino = 0.3f, GradinoCorto = 0.05f;
        bool m_corto;
        float m_cortoFino;

        /// <summary>
        /// Chi cammina e non va avanti prova col passo corto, che passa sotto gli architravi; se è fermo anche così (un gradino, un muro)
        /// al fotogramma dopo torna quello normale. Così i gradini si salgono come prima e non serve cercare i soffitti a ogni passo.
        /// </summary>
        void Sblocca(bool aTerra, Vector3 voluto, Vector3 fatto)
        {
            bool corto = m_corto && Time.time < m_cortoFino;
            if (aTerra && voluto.sqrMagnitude > 1e-7f && Vector3.Dot(fatto, voluto) < 0.8f * voluto.sqrMagnitude)
            {
                corto = !m_corto;
                m_cortoFino = Time.time + 0.3f;
            }
            if (corto == m_corto) return;
            m_corto = corto;
            m_cc.stepOffset = corto ? GradinoCorto : Gradino;
        }

        static int s_spawnCounter = 1;

        public static Ped Spawn(int model, Vector3 pos, Quaternion rot, int variantSeed = 0)
        {
            var go = new GameObject("Persona " + model);
            go.transform.SetPositionAndRotation(pos, rot);
            var cc = go.AddComponent<CharacterController>();
            cc.height = 1.75f; cc.radius = 0.3f; cc.center = new Vector3(0, 0.875f, 0); cc.stepOffset = Gradino;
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
            ped.m_andatura = Andature.Trova(profile.andatura);
            ped.Donna = profile.donna;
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
                if (Model != 0) m_anim.speed = Ritmo;
                Andature.Metti(m_anim, m_andatura, Donna);
                RidaiParametri();
            }
            m_visualWeapon = -1;
            SyncWeaponVisual();
            Faccia.Of(this);   // bocca e palpebre, se il modello ha le forme del viso
            // cambio vestito in auto chiusa: il modello nuovo non deve spuntare dal tetto
            if (IsInVehicle) SetVisible(CurrentVehicle.ShowsDriver);
        }

        /// <summary>I parametri che non si riscrivono a ogni fotogramma.</summary>
        void RidaiParametri()
        {
            SetAnimFloat(P_CycleOffset, m_cycleOffset);
            if (IsInVehicle)
            {
                SetAnimBool(P_InCar, true);
                SetAnimBool(P_OnMoto, CurrentVehicle != null && CurrentVehicle.ShowsDriver);
            }
            if (IsDead) SetAnimBool(P_Dead, true);
            // chi cammina telefonando ha bisogno del telefono in mano
            if (AlTelefono && GetComponent<Telefonino>() == null) gameObject.AddComponent<Telefonino>();
        }

        /// <summary>Ha il corpo di una donna ("donne" in personaggi.json): sceglie fra i gesti registrati da una donna.</summary>
        public bool Donna { get; private set; }

        /// <summary>Ha l'andatura di chi parla al telefono (Telefonino gli mette il cellulare in mano finché sta fermo o cammina).</summary>
        public bool AlTelefono => m_andatura != null && m_andatura.id == "telefono";

        public void TriggerInteract() => SetAnimTrigger(P_Interact);

        /// <summary>Fa partire uno stato del controller (pose da fermo o mosse: "Fuma", "Calcio", "Atterrato"...).
        /// ferma = secondi in cui non si muove da solo; dissolvenza = secondi per passare dalla posa di prima.</summary>
        public void Gesto(string stato, float ferma = 0f, float dissolvenza = 0.15f)
        {
            m_stunUntil = Mathf.Max(m_stunUntil, Time.time + ferma);
            if (m_anim == null || !m_anim.HasState(0, Animator.StringToHash(stato))) return;
            if (stato == "Telefono" && GetComponent<Telefonino>() == null) gameObject.AddComponent<Telefonino>();
            SetAnimFloat(P_Speed, 0f);   // se no la velocità che cala lo riporta subito a camminare
            m_anim.CrossFadeInFixedTime(stato, dissolvenza, 0);
        }

        const float Rilassa = 3f;          // secondi in guardia dopo l'ultimo colpo dato o preso
        float m_guardiaFino, m_attesaDa;
        string m_attesa;

        /// <summary>Chi si batte sta in guardia: gambe larghe e bacino di tre quarti, come vogliono le clip di mira e di pugni. Dopo un po' si rilassa.</summary>
        public void InGuardia() => m_guardiaFino = Time.time + Rilassa;

        /// <summary>Ha un'arma da fuoco in pugno: le braccia sono sue, i gesti non si vedrebbero.</summary>
        public bool Armato => Weapons.IsFirearm(Weapon) && !ManiLibere;

        /// <summary>L'arma in tasca finché dura una scena.</summary>
        public bool ArmaVia;
        bool ManiLibere => m_colTelefono || ArmaVia;

        /// <summary>Chi sta fermo senza far niente ogni tanto sposta il peso o si guarda intorno; appena ha altro da fare smette.</summary>
        void Attende(bool tranquillo)
        {
            if (!tranquillo || m_anim == null || !m_anim.isActiveAndEnabled)
            {
                m_attesaDa = Time.time + Random.Range(5f, 10f);
                if (m_attesa == null) return;
                int hash = Animator.StringToHash(m_attesa);
                m_attesa = null;
                if (m_anim != null && m_anim.isActiveAndEnabled && (m_anim.GetNextAnimatorStateInfo(0).shortNameHash == hash
                    || (m_anim.GetCurrentAnimatorStateInfo(0).shortNameHash == hash && !m_anim.IsInTransition(0))))
                    m_anim.CrossFadeInFixedTime("A piedi", m_vy > 0.5f ? 0.05f : 0.15f, 0);
                return;
            }
            if (m_attesaDa <= 0f) m_attesaDa = Time.time + Random.Range(2f, 10f);     // appena nato: non tutti insieme
            if (Time.time < m_attesaDa) return;
            m_attesaDa = Time.time + 1f;
            if (m_anim.IsInTransition(0) || m_anim.GetCurrentAnimatorStateInfo(0).shortNameHash != S_Piedi) return;   // sta facendo un gesto
            string g = Gesti.Scegli("attesa", "", Donna, m_ultimaAttesa);
            if (g == null || !m_anim.HasState(0, Animator.StringToHash(g))) return;
            m_attesa = m_ultimaAttesa = g;
            m_attesaDa = Time.time + Gesti.Trova(g).durata + Random.Range(5f, 12f);
            m_anim.CrossFadeInFixedTime(g, 0.35f, 0);
        }
        string m_ultimaAttesa;
        static readonly int S_Piedi = Animator.StringToHash("A piedi");

        /// <summary>Buttato a terra (mazzata, calcio, tirato giù dall'auto): cade e si rialza.</summary>
        public void Abbatti()
        {
            // chi è già giù, o si è appena rialzato, non ricade: se no una mazza dopo l'altra lo terrebbe a terra per sempre
            if (IsDead || IsInVehicle || Time.time < m_nonRicadeFino) return;
            Gesto("Atterrato", TempoATerra);
            m_aTerraFino = Time.time + TempoATerra;
            m_nonRicadeFino = m_aTerraFino + TempoInPiedi;
            m_nextShot = Mathf.Max(m_nextShot, m_aTerraFino);   // da terra non si spara e non si colpisce
        }

        const float TempoATerra = 2.4f;    // caduta e rialzata (clip Hit_Knockback + LayToIdle)
        const float TempoInPiedi = 2f;     // dopo essersi rialzato, per un po' i colpi pesanti lo spostano ma non lo ributtano giù
        float m_aTerraFino, m_nonRicadeFino;
        /// <summary>Steso a terra dopo una mazzata, un calcio o un'auto: non si muove e non colpisce.</summary>
        public bool ATerra => !IsDead && Time.time < m_aTerraFino;
        /// <summary>Quando ha preso l'ultimo pugno o l'ultima mazzata: chi è in tanti non colpisce tutti insieme (PedAI).</summary>
        public float UltimaBotta { get; private set; } = -100f;

        void SetAnimBool(int hash, bool val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetBool(hash, val); }
        void SetAnimFloat(int hash, float val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetFloat(hash, val); }
        void SetAnimInt(int hash, int val) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetInteger(hash, val); }
        void SetAnimTrigger(int hash) { if (m_anim != null && m_animParams.Contains(hash)) m_anim.SetTrigger(hash); }

        bool m_colTelefono;
        /// <summary>Tiene il telefono in mano e lo guarda (Telefonino): l'arma sparisce finché non lo mette via.</summary>
        public bool ColTelefono
        {
            get => m_colTelefono;
            set
            {
                if (value && GetComponent<Telefonino>() == null) gameObject.AddComponent<Telefonino>();
                m_colTelefono = value;
            }
        }

        public void SyncWeaponVisual()
        {
            int desired = (IsSwimming || IsInCraft || ManiLibere) ? 0 : Weapon;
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
            // il giocatore si riprende piano se per un po' nessuno lo tocca (il cibo resta il modo veloce)
            if (this == Instance && !IsDead && Health < MaxHealth && Time.time - m_ultimoDanno > AttesaRipresa)
                Health = Mathf.Min(MaxHealth, Health + RipresaAlSecondo * Time.deltaTime);
            if (IsDead || IsInCraft) return;
            if (m_cc != null && !m_cc.enabled) return;   // sta scavalcando un muretto

            var world = Salento.World.SalentoWorld.Instance;
            // dove l'acqua arriva sotto il petto si cammina sul fondo; più giù si nuota
            float pelo = Salento.World.Laghi.Pelo(transform.position, out float lago) ? lago : Boat.WaterY;
            bool inSea = world != null && transform.position.y < pelo - (IsSwimming ? 0.85f : 0.95f) && world.SullAcqua(transform.position, out _);
            Vector3 move = Vector3.ClampMagnitude(new Vector3(Movement.x, 0, Movement.z), 1f);
            bool stunned = Time.time < m_stunUntil;
            if (stunned) { move = Vector3.zero; JumpRequested = false; }
            if (inSea) IsCrouching = false;
            Accovaccia();

            if (inSea)
            {
                Attende(false);
                ChiudiParacadute();
                IsSwimming = true;
                IsTalking = false;
                float swimSpeed = move.sqrMagnitude < 0.01f ? 0f : (IsRunOn ? 3.4f : 2.1f);
                float targetY = pelo - 1.12f + Mathf.Sin(Time.time * 2.2f) * 0.04f;
                float dy = (targetY - transform.position.y) * Mathf.Clamp01(Time.deltaTime * 6f);
                m_vy = 0f;
                Vector3 before = transform.position;
                m_cc.Move(move * (swimSpeed * Time.deltaTime) + Vector3.up * dy);

                // davanti c'è una banchina, un pontile o uno scoglio: ci si tira su, se lassù c'è posto
                bool sullaRiva = !world.SullAcqua(transform.position, out _);
                if (sullaRiva || move.sqrMagnitude > 0.01f)
                {
                    bool free = Approdo(transform.position + (sullaRiva ? Vector3.zero : move.normalized * 0.95f), pelo, 1.7f, true, out Vector3 q);
                    if (free || sullaRiva)
                    {
                        m_cc.enabled = false;
                        transform.position = free ? q : before;
                        m_cc.enabled = true;
                    }
                    if (free) IsSwimming = false;
                }

                if (move.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(move), 360f * Time.deltaTime);

                if (m_anim != null)
                {
                    if (m_animParams.Contains(P_Speed)) m_anim.SetFloat(P_Speed, swimSpeed * move.magnitude, 0.15f, Time.deltaTime);
                    SetAnimBool(P_Swimming, IsSwimming);
                    SetAnimBool(P_Airborne, false);
                    SetAnimBool(P_Aim, false);
                    SetAnimBool(P_Armed, false);
                    SetAnimBool(P_Crouch, false);
                    SetAnimBool(P_Talking, false);
                }
                return;
            }

            IsSwimming = false;
            bool armed = Armato;
            bool aiming = Heading.sqrMagnitude > 0.01f && armed;
            float speed = move.sqrMagnitude < 0.01f ? 0f
                : IsCrouching ? walkSpeed * 0.95f
                : aiming ? walkSpeed * 1.25f
                : m_andatura != null && m_andatura.HaCorsa && (IsRunOn || !IsWalkOn) ? m_andatura.velocitaCorsa * Ritmo
                : m_andatura != null && !IsRunOn && IsWalkOn ? m_andatura.velocita * Ritmo
                : IsRunOn ? runSpeed
                : walkSpeed * (IsWalkOn ? 1f : 1.6f);
            if (m_vela != null) speed = 7f;    // appeso al paracadute si va dove si vuole
            // appena lanciato dal jet il controller può ricordare ancora "a terra" dall'ultima volta che ha camminato
            // (lo aggiorna solo Move): quel fotogramma non vale, se no la spinta in su e il paracadute si annullerebbero
            bool aTerra = m_cc.isGrounded && !m_lanciato;
            m_lanciato = false;
            if (aTerra)
            {
                ChiudiParacadute();
                // all'atterraggio m_vy è ancora la velocità di caduta: oltre 13 m/s (~9 m di volo) fa male
                if (m_vy < -13f)
                {
                    Damage((-m_vy - 13f) * 11f, null);
                    if (IsDead) return;
                    Abbatti();
                }
                else if (m_vy < -8.5f) Gesto(move.sqrMagnitude > 0.04f ? "Rotola" : "Atterrato", move.sqrMagnitude > 0.04f ? 0.5f : 1.6f);
                if (JumpRequested && !IsCrouching && move.sqrMagnitude > 0.04f && TryVault(move)) { JumpRequested = false; return; }
                m_vy = JumpRequested && !IsCrouching ? 5.2f : -1f;
            }
            else m_vy = Mathf.Max(m_vy + Physics.gravity.y * Time.deltaTime, -40f);   // velocità terminale
            if (m_paracadute) Paracadute();
            JumpRequested = false;
            Vector3 prima = transform.position, passo = (move * speed + (Time.time < m_spintaFino ? m_spinta : Vector3.zero)) * Time.deltaTime;
            m_cc.Move(passo + Vector3.up * (m_vy * Time.deltaTime));
            Sblocca(aTerra, passo, transform.position - prima);
            // in aria: subito se ha saltato, dopo un attimo se cade (niente scatti scendendo un gradino)
            m_airTime = m_cc.isGrounded ? 0f : m_airTime + Time.deltaTime;
            SetAnimBool(P_Airborne, m_vy > 0.5f || m_airTime > 0.25f);

            Vector3 look = Heading.sqrMagnitude > 0.01f ? Heading : move;
            look.y = 0;
            if (look.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(look), 540f * Time.deltaTime);

            if (m_anim != null)
            {
                float passoAnim = speed * move.magnitude;
                if (m_andatura != null && !IsCrouching) passoAnim = m_andatura.Parametro(passoAnim / Ritmo);
                if (m_animParams.Contains(P_Speed)) m_anim.SetFloat(P_Speed, passoAnim, 0.1f, Time.deltaTime);
                SetAnimBool(P_Swimming, false);
                SetAnimBool(P_Aim, aiming);
                SetAnimBool(P_Armed, armed);
                SetAnimBool(P_Crouch, IsCrouching);
                SetAnimBool(P_Talking, IsTalking && speed < 0.1f);
                bool guardia = armed || aiming || Time.time < m_guardiaFino;
                if (m_animParams.Contains(P_Guardia)) m_anim.SetFloat(P_Guardia, guardia ? 1f : 0f, 0.1f, Time.deltaTime);
                Attende(speed < 0.1f && !guardia && !IsCrouching && !IsTalking && !stunned && m_vy < 0.5f && m_airTime < 0.25f && !m_colTelefono && !FermoAModoSuo);
            }
        }

        /// <summary>Saltando contro un muretto basso (40-140 cm) ci sale sopra con le mani invece di sbatterci.</summary>
        bool TryVault(Vector3 move)
        {
            Vector3 fwd = move.normalized, foot = transform.position;
            if (!Physics.Raycast(foot + Vector3.up * 0.3f, fwd, out var wall, 0.9f, ~0, QueryTriggerInteraction.Ignore)) return false;
            if (wall.collider.GetComponentInParent<Ped>() != null || wall.collider.GetComponentInParent<Car>() != null) return false;
            if (Physics.Raycast(foot + Vector3.up * 1.55f, fwd, 1.3f, ~0, QueryTriggerInteraction.Ignore)) return false;
            Vector3 over = new Vector3(wall.point.x, foot.y, wall.point.z) + fwd * 0.35f;
            if (!Physics.Raycast(over + Vector3.up * 1.6f, Vector3.down, out var top, 1.6f, ~0, QueryTriggerInteraction.Ignore)) return false;
            float h = top.point.y - foot.y;
            if (h < 0.4f || h > 1.4f) return false;
            Vector3 dest = top.point + Vector3.up * 0.02f;
            if (Physics.CheckCapsule(dest + Vector3.up * 0.45f, dest + Vector3.up * 1.6f, 0.28f, ~0, QueryTriggerInteraction.Ignore)) return false;
            transform.rotation = Quaternion.LookRotation(fwd);
            Gesto("Scavalca", 0.75f);
            StartCoroutine(Scavalca(dest));
            return true;
        }

        System.Collections.IEnumerator Scavalca(Vector3 dest)
        {
            if (m_cc != null) m_cc.enabled = false;
            Vector3 from = transform.position;
            for (float t = 0f; t < 0.7f && !IsDead && !IsInCraft; t += Time.deltaTime)   // salito su un mezzo a metà salto: il posto lo decide il mezzo
            {
                float k = t / 0.7f;   // prima su (mani sul muretto), poi avanti
                transform.position = new Vector3(Mathf.Lerp(from.x, dest.x, Mathf.SmoothStep(0, 1, (k - 0.3f) / 0.7f)),
                    Mathf.Lerp(from.y, dest.y, Mathf.SmoothStep(0, 1, k / 0.7f)), Mathf.Lerp(from.z, dest.z, Mathf.SmoothStep(0, 1, (k - 0.3f) / 0.7f)));
                yield return null;
            }
            if (!IsDead && !IsInCraft) { transform.position = dest; if (m_cc != null) m_cc.enabled = true; }
            m_vy = -1f;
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

        /// <summary>Chi l'ha colpito per ultimo (i passanti scappano da lui, non dal giocatore a caso).</summary>
        public Ped LastAttacker { get; private set; }

        const float AttesaRipresa = 10f;      // secondi senza danni prima che la vita risalga
        const float RipresaAlSecondo = 2f;    // da zero a cento in 50 s
        float m_ultimoDanno = -100f;

        /// <summary>Chi gioca è stato colpito, lui o il mezzo in cui sta: quanto, da che punto è arrivato il colpo, e se l'ha preso il mezzo.</summary>
        public static event System.Action<float, Vector3, bool> Colpito;

        /// <summary>Hanno sparato a un mezzo: se dentro c'è chi gioca deve sapere da che parte, anche se non ha perso vita.</summary>
        public static void MezzoColpito(Component mezzo, float quanto, Vector3 da)
        {
            if (quanto > 0f && Instance != null && (Instance.CurrentVehicle == mezzo || Instance.CurrentPlane == mezzo)) Colpito?.Invoke(quanto, da, true);
        }

        /// <param name="da">Da dove è arrivato, se non da dove sta chi l'ha fatto: uno scoppio, un'auto.</param>
        public void Damage(float amount, Ped attacker, Vector3? da = null)
        {
            if (IsDead) return;
            if (attacker != null && attacker != this) { LastAttacker = attacker; InGuardia(); }
            if (this == Instance && (da.HasValue || (attacker != null && attacker != this))) Colpito?.Invoke(amount, da ?? attacker.transform.position, false);
            Health -= amount;
            m_ultimoDanno = Time.time;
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
            if (IsInPlane) ExitPlane();
            ChiudiParacadute();
            StartCoroutine(Precipita());
            Movement = Vector3.zero;
            IsSwimming = false;
            IsTalking = false;
            Rialza();
            if (m_cc != null) m_cc.enabled = false;
            if (m_anim != null && m_animParams.Contains(P_Dead))
            {
                SetAnimInt(P_Morte, Random.value < 0.5f ? 0 : 1);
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
        /// <param name="driveBy">Sparo dal finestrino: vale solo seduti in auto e solo con armi che lo permettono (Weapons.CanDriveBy).</param>
        public bool Fire(Vector3 dir, bool driveBy = false)
        {
            if (IsDead || IsInBoat || IsInPlane || IsSwimming || Time.time < m_nextShot) return false;
            if (IsInVehicle && (!driveBy || !Weapons.CanDriveBy(Weapon) || CurrentVehicle.ShowsDriver)) return false;
            // il giocatore che mira col tasto destro (Heading impostato) spara più preciso che dal fianco
            bool steady = Heading.sqrMagnitude > 0.01f;
            SyncWeaponVisual();
            var w = Weapons.Get(Weapon);
            m_nextShot = Time.time + w.interval;
            if (dir.sqrMagnitude < 0.001f) dir = transform.forward;
            dir.Normalize();

            Vector3 flatDir = new Vector3(dir.x, 0f, dir.z);
            if (flatDir.sqrMagnitude > 0.001f && !IsInVehicle)   // in auto chi spara resta seduto al volante
            {
                Heading = flatDir.normalized;
                transform.rotation = Quaternion.LookRotation(Heading);
            }

            // dal finestrino il colpo parte all'altezza del vetro (la propria auto non ferma il colpo: stesso root)
            Vector3 from = transform.position + Vector3.up * AltezzaArma;
            SalentoAudio.PlayShot(Weapon, from);

            // 1) Corpo a corpo (Pugni, Mazza): colpisce in modo affidabile chiunque sia nel cono frontale
            if (!w.IsFirearm)
            {
                // pugni: jab, diretto, calcio; mazza: mazzata con tutto il corpo. Calcio e mazza buttano a terra
                if (Time.time - m_ultimoColpo > 1.2f) m_punchCombo = 0;   // la serie jab-diretto-calcio riparte se ci si ferma
                m_ultimoColpo = Time.time;
                InGuardia();
                bool heavy = Weapon == 336 || m_punchCombo == 2;
                if (Weapon == 336) Gesto("Mazzata", 0.45f);
                else if (m_punchCombo == 2) Gesto("Calcio", 0.5f);
                else { SetAnimInt(P_PunchIndex, m_punchCombo); SetAnimTrigger(P_Punch); }
                m_punchCombo = (m_punchCombo + 1) % 3;
                Ped bestPed = null;
                // oltre la portata vera c'è 1,2 m di scatto: il personaggio si butta sul bersaglio invece di colpire l'aria
                float portata = w.range + 0.55f, bestDist = portata + 1.2f;
                Vector3 fwd = flatDir.sqrMagnitude > 0.001f ? flatDir.normalized : transform.forward;
                for (int i = 0; i < All.Count; i++)
                {
                    var other = All[i];
                    if (!CanHit(other)) continue;
                    Vector3 to = other.transform.position - transform.position;
                    if (Mathf.Abs(to.y) > 1.3f) continue;   // niente pugni al piano di sopra
                    to.y = 0f;
                    float d = to.magnitude;
                    if (d > bestDist) continue;
                    if (d > 0.35f && Vector3.Dot(fwd, to / d) < 0.30f) continue;
                    if (!InSight(from, other)) continue;    // né attraverso i muri
                    bestDist = d;
                    bestPed = other;
                }
                if (bestPed != null)
                {
                    bool wasAlive = !bestPed.IsDead;
                    Vector3 verso = bestPed.transform.position - transform.position;
                    verso.y = 0f;
                    if (verso.sqrMagnitude > 0.01f)
                    {
                        transform.rotation = Quaternion.LookRotation(verso);
                        Spingi(verso, bestDist - 1f, 0.12f);   // si ferma a un metro: niente scatto se è già addosso
                    }
                    bestPed.Damage(w.damage, this);
                    bestPed.UltimaBotta = Time.time;
                    if (heavy) bestPed.Abbatti();
                    // chi le prende arretra e perde il tempo: non può rispondere subito
                    bestPed.Spingi(verso, heavy ? 1.4f : 0.45f, heavy ? 0.25f : 0.15f);
                    bestPed.m_nextShot = Mathf.Max(bestPed.m_nextShot, Time.time + 0.45f);
                    Salento.World.SalentoWalker.FightNearby(bestPed.transform.position, this, bestPed);
                    if (this == Instance && wasAlive) Weapons.RecordPlayerHit(bestPed.IsDead);
                    return true;
                }
                // colpisce anche veicoli davanti
                if (Physics.SphereCast(from, 0.35f, fwd, out var mhit, w.range, ~0, QueryTriggerInteraction.Ignore)
                    && mhit.collider.transform.root != transform.root)
                {
                    var car = mhit.collider.GetComponentInParent<Car>();
                    if (car != null) car.HitAt(mhit.point, w.damage, this, 0.45f);   // a mazzate si spaccano i vetri
                }
                return true;
            }

            // 2) Armi da fuoco (Pistola, Doppietta, Mitraglietta, Fucile da caccia)
            SetAnimTrigger(P_Shoot);
            SalentoChatter.NotifyGunshot(from, this);
            Weapons.MuzzleFlash(from + transform.right * 0.14f, dir);
            if (this == Instance) FollowCamera.Colpo(w.recoil, w.shake);   // solo chi gioca sente il colpo nella visuale
            int pellets = Mathf.Max(1, w.pellets);
            float spread = w.spread * (this == Instance ? (steady ? 0.45f : 1.6f) : 1f);
            s_damage.Clear();

            for (int p = 0; p < pellets; p++)
            {
                Vector3 shotDir = dir;
                if (spread > 0f)
                    shotDir = (dir + Random.insideUnitSphere * spread).normalized;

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
                    // chi guida Vespa/moto/trattore sta dietro al primo collider (il mezzo): lascia un po' di margine
                    var hitCar = bestHit.HasValue ? bestHit.Value.collider.GetComponentInParent<Car>() : null;
                    float bestPedD = bestD + (hitCar != null && hitCar.ShowsDriver && hitCar.Driver != null ? 1.2f : 0f);
                    for (int i = 0; i < All.Count; i++)
                    {
                        var other = All[i];
                        if (!CanHit(other)) continue;
                        Vector3 center = other.Chest;
                        Vector3 rel = center - from;
                        float along = Vector3.Dot(rel, shotDir);
                        if (along < 0.2f || along >= bestPedD) continue;
                        Vector3 closest = from + shotDir * along;
                        Vector3 diff = center - closest;
                        if (diff.x * diff.x + diff.z * diff.z <= 0.42f * 0.42f && Mathf.Abs(diff.y) <= (other.Basso ? 0.58f : 0.92f)
                            && InSight(closest, other))   // il margine di 0.42 m non deve girare dietro gli spigoli
                        {
                            bestPedD = along;
                            hitPed = other;
                            hitPoint = closest;
                        }
                    }
                }

                if (hitPed != null && hitPed != this)
                {
                    bool head = !hitPed.IsInVehicle && hitPed.m_cc != null
                        && hitPoint.y - hitPed.transform.position.y > hitPed.m_cc.height * 0.84f;
                    s_damage.TryGetValue(hitPed, out float sum);
                    // i colpi dei PNG sul giocatore fanno meno male (come in GTA): si muore per errori, non in 3 secondi
                    float scale = hitPed == Instance && this != Instance ? 0.6f : 1f;
                    s_damage[hitPed] = sum + w.damage * (head ? 1.75f : 1f) * scale;
                }
                else if (bestHit.HasValue)
                {
                    var car = bestHit.Value.collider.GetComponentInParent<Car>();
                    if (car != null) car.HitAt(bestHit.Value.point, w.damage, this);
                    var aereo = car == null ? bestHit.Value.collider.GetComponentInParent<Aereo>() : null;
                    if (aereo != null) aereo.Danni(w.damage, this);
                    Effetti.Impatto(bestHit.Value.point, bestHit.Value.normal, car != null || aereo != null);
                    if (bestHit.Value.rigidbody != null)
                        bestHit.Value.rigidbody.AddForceAtPosition(shotDir * w.damage * 0.4f, bestHit.Value.point, ForceMode.Impulse);
                }

                Weapons.Tracer(from + transform.right * 0.14f, hitPoint);
            }

            // un solo Damage (e una sola segnalazione ai Carabinieri) per bersaglio, anche con i 5 pallini della doppietta
            bool playerHitAny = false, playerKilledAny = false;
            foreach (var kv in s_damage)
            {
                if (kv.Key == null || kv.Key.IsDead) continue;
                kv.Key.Damage(kv.Value, this);
                playerHitAny = true;
                if (kv.Key.IsDead) playerKilledAny = true;
            }
            s_damage.Clear();
            if (playerHitAny && this == Instance) Weapons.RecordPlayerHit(playerKilledAny);
            return true;
        }

        static readonly Dictionary<Ped, float> s_damage = new Dictionary<Ped, float>();
        static readonly RaycastHit[] s_sight = new RaycastHit[16];

        /// <summary>A che altezza dai piedi sta il busto: più in basso per chi è steso o seduto (Bagnante).</summary>
        [System.NonSerialized] public float Petto = 1.05f;
        Vector3 Chest => transform.position + Vector3.up * (IsInVehicle ? 0.6f : Basso ? 0.7f : Petto);

        bool CanHit(Ped o) => o != null && o != this && !o.IsDead && (!o.IsInVehicle || o.CurrentVehicle.ShowsDriver);

        /// <summary>Vero se tra from e il busto di target non c'è un muro (le altre persone non coprono).</summary>
        bool InSight(Vector3 from, Ped target)
        {
            Vector3 to = target.Chest - from;
            float d = to.magnitude;
            if (d < 0.05f) return true;
            int n = Physics.RaycastNonAlloc(from, to / d, s_sight, d, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var c = s_sight[i].collider;
                var root = c.transform.root;
                if (root == transform.root || root == target.transform.root) continue;
                if (c.GetComponentInParent<Ped>() != null) continue;
                return false;
            }
            return true;
        }

        // ------------------------------------------------------------------ auto

        public void EnterVehicle(Car car)
        {
            if (car == null || IsDead || car.IsWrecked) return;
            ChiudiParacadute();   // salito al volo: la vela non resta aperta sopra il mezzo
            if (car.Driver != null && car.Driver != this)
            {
                var robbed = car.Driver;
                if (this == Instance) WantedSystem.NotifyCarStolen(robbed);
                robbed.ExitVehicle();
                robbed.Abbatti();   // tirato giù dal posto di guida
                if (this == Instance) ReactToCarTheft(robbed);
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
            Rialza();
            SetAnimBool(P_OnMoto, car.ShowsDriver);
            SetAnimBool(P_InCar, true);
            if (car.ShowsDriver) Gesto("SaleMoto");
            if (car.Manubrio != null) ManiManubrio.Attacca(this);   // sulla moto: mani sulle manopole
        }

        /// <summary>Il giocatore apre la portiera e si infila dentro prima di sparire nell'abitacolo (Vespa e moto: sale subito).</summary>
        public void EnterVehicleAnimated(Car car)
        {
            if (car == null || m_entering) return;
            if (car.ShowsDriver || IsDead) { EnterVehicle(car); return; }
            StartCoroutine(Entra(car));
        }

        System.Collections.IEnumerator Entra(Car car)
        {
            m_entering = true;
            Vector3 door = FindSafeExitPosition(car);
            Vector3 autoDa = car.transform.position;
            if (m_cc != null) m_cc.enabled = false;
            transform.position = door;
            transform.rotation = Quaternion.Euler(0, car.transform.eulerAngles.y, 0);
            if (m_cc != null) m_cc.enabled = true;
            SalentoAudio.PlayDoor(car.transform.position);
            car.SwingDoor(true, 1.05f);   // lo sportello si apre e si richiude dietro di lui
            Gesto("Entra", 0.9f);
            yield return new WaitForSeconds(0.8f);
            m_entering = false;
            // L'auto è ancora lì? Si guarda di quanto si è spostata lei (un'auto del traffico che riparte), non quanto dista
            // dal posto dove aspetta chi sale: fra due muri quel posto è dietro o davanti all'auto, a 3,2 m dal centro, e
            // con il vecchio limite di 3 m dallo sportello lì non si saliva mai (si restava a piedi nel vicolo).
            // Nel frattempo può anche essere sparita (traffico tolto) o lui può essere salito su una barca lì accanto.
            if (car == null || IsDead || IsInCraft || car.IsWrecked) yield break;
            if ((car.transform.position - autoDa).sqrMagnitude < 2.5f * 2.5f) EnterVehicle(car);
        }

        /// <summary>Il carabiniere derubato insegue il ladro; il civile scappa invece di restare impalato.</summary>
        void ReactToCarTheft(Ped robbed)
        {
            if (robbed == null || robbed.IsDead) return;
            var ai = robbed.GetComponent<PedAI>();
            if (ai != null)
            {
                if (robbed.GetComponent<PatrolOfficerTag>() != null) ai.StartChasing(this);
                return;
            }
            var walker = robbed.GetComponent<Salento.World.SalentoWalker>();
            if (walker == null)
            {
                walker = robbed.gameObject.AddComponent<Salento.World.SalentoWalker>();
                walker.Init(robbed, Random.Range(1, int.MaxValue));
            }
            walker.PanicFrom(transform.position, 14f);
        }

        public void ExitVehicle()
        {
            var car = CurrentVehicle;
            if (car == null) return;
            SalentoAudio.PlayDoor(car.transform.position);
            if (!IsDead) car.SwingDoor(true, 0.75f);
            float exitSpeed = Mathf.Abs(car.Speed);
            CurrentVehicle = null;
            if (car.Driver == this) car.Driver = null;
            car.accelerator = car.steering = 0;
            car.handBrake = true;
            transform.SetParent(null, true);
            transform.position = FindSafeExitPosition(car);
            transform.rotation = Quaternion.Euler(0, car.transform.eulerAngles.y, 0);
            m_vy = 0f; m_airTime = 0f;
            SetAnimBool(P_Airborne, false);
            if (m_cc != null) m_cc.enabled = !IsDead;
            SetVisible(true);
            SetAnimBool(P_OnMoto, false);
            SetAnimBool(P_InCar, false);
            if (!IsDead) Gesto(car.ShowsDriver ? "ScendeMoto" : "Esci", exitSpeed > 9f ? 0f : 0.6f);
            // buttarsi giù da un mezzo lanciato fa male (oltre ~32 km/h)
            if (this == Instance && !IsDead && exitSpeed > 9f) Damage((exitSpeed - 9f) * 3.5f, null);
        }

        // ------------------------------------------------------------------ barche

        public void EnterBoat(Boat boat)
        {
            if (boat == null || IsDead) return;
            ChiudiParacadute();
            if (boat.Driver != null && boat.Driver != this) boat.Driver.ExitBoat();
            SalentoAudio.PlayDoor(boat.transform.position);
            CurrentBoat = boat;
            boat.Driver = this;
            IsSwimming = false;
            IsTalking = false;
            Rialza();
            if (m_cc != null) m_cc.enabled = false;
            transform.SetParent(boat.transform, false);
            transform.localPosition = boat.Seat;
            transform.localRotation = Quaternion.identity;
            SetVisible(true);
            SetAnimBool(P_Swimming, false);
            SetAnimBool(P_OnMoto, true);
            SetAnimBool(P_InCar, true);
        }

        /// <summary>C'è un posto asciutto dove stare in piedi in quel punto (terra, banchina, pontile, scoglio)?</summary>
        /// <param name="pelo">quota dell'acqua da cui si sale</param>
        /// <param name="alto">quanto può stare sopra il pelo dell'acqua</param>
        /// <param name="ancheBarche">vanno bene anche le barche ormeggiate e i massi del porto</param>
        static bool Approdo(Vector3 p, float pelo, float alto, bool ancheBarche, out Vector3 posto)
        {
            posto = p;
            if (!Physics.Raycast(new Vector3(p.x, pelo + alto, p.z), Vector3.down, out var h, alto - 0.05f, ~0, QueryTriggerInteraction.Ignore)) return false;
            if (!ancheBarche && h.collider.name == Salento.World.Porti.Urti) return false;
            if (h.normal.y < 0.6f || h.rigidbody != null || h.collider.GetComponentInParent<Boat>() != null || h.collider.GetComponentInParent<Ped>() != null) return false;
            posto = h.point + Vector3.up * 0.06f;
            return !Physics.CheckCapsule(posto + Vector3.up * 0.45f, posto + Vector3.up * 1.55f, 0.32f, ~0, QueryTriggerInteraction.Ignore);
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
                        if (Approdo(c + Quaternion.Euler(0f, a * 30f, 0f) * Vector3.forward * r, Boat.WaterY, 2.6f, false, out Vector3 q))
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

        // ------------------------------------------------------------------ aerei

        public void EnterPlane(Aereo aereo)
        {
            if (aereo == null || aereo.IsWrecked || IsDead) return;
            ChiudiParacadute();
            if (aereo.Driver != null && aereo.Driver != this) aereo.Driver.ExitPlane();
            SalentoAudio.PlayDoor(aereo.transform.position);
            CurrentPlane = aereo;
            aereo.Driver = this;
            IsTalking = false;
            Rialza();
            if (m_cc != null) m_cc.enabled = false;
            transform.SetParent(aereo.transform, false);
            transform.localPosition = Aereo.Seat;
            transform.localRotation = Quaternion.identity;
            SetVisible(true);
            SetAnimBool(P_OnMoto, true);
            SetAnimBool(P_InCar, true);
        }

        /// <summary>Da fermo si scende dalla scaletta; in volo o in corsa parte il seggiolino, e si apre il paracadute.</summary>
        public void ExitPlane()
        {
            var aereo = CurrentPlane;
            if (aereo == null) return;
            SalentoAudio.PlayDoor(aereo.transform.position);
            CurrentPlane = null;
            if (aereo.Driver == this) aereo.Driver = null;
            aereo.gas = aereo.cabra = aereo.vira = aereo.rolla = 0f;
            transform.SetParent(null, true);
            var piano = Quaternion.Euler(0f, aereo.transform.eulerAngles.y, 0f);
            Vector3 c = aereo.transform.position;
            m_airTime = 0f;
            m_vy = 0f;
            if (IsDead) transform.position = c + Vector3.up * 1.5f;
            else if (!aereo.ATerra || Mathf.Abs(aereo.Speed) > 12f)
            {
                transform.position = aereo.transform.TransformPoint(0f, 4.5f, 1.7f);
                m_vy = 15f + Mathf.Max(0f, aereo.Velocita.y);
                m_paracadute = true;
                m_lanciato = true;
            }
            else
            {
                Vector3 giu = c + piano * new Vector3(-1.8f, 0f, 3f);
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    Vector3 p = c + piano * new Vector3(lato * 1.8f, 0f, 3f);
                    if (Physics.Raycast(p + Vector3.up * 2f, Vector3.down, out var h, 4f, ~0, QueryTriggerInteraction.Ignore)) p.y = h.point.y;
                    if (Physics.CheckCapsule(p + Vector3.up * 0.5f, p + Vector3.up * 1.5f, 0.32f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    giu = p;
                    break;
                }
                transform.position = giu + Vector3.up * 0.06f;
            }
            transform.rotation = piano;
            if (m_cc != null) m_cc.enabled = !IsDead;
            SetVisible(true);
            SetAnimBool(P_OnMoto, false);
            SetAnimBool(P_InCar, false);
        }

        bool m_paracadute, m_lanciato;
        Transform m_vela;

        /// <summary>Lanciato dal seggiolino: finita la salita si apre la vela e si scende piano.</summary>
        void Paracadute()
        {
            if (m_vy > -3f) return;
            if (m_vela == null)
            {
                var world = Salento.World.SalentoWorld.Instance;
                var vela = world != null ? Salento.World.OsmTownBuilder.Lib(world.Materials).CreaOggetto("aer_paracadute", transform) : null;
                m_vela = vela != null ? vela.Value.oggetto : new GameObject("Paracadute").transform;
                m_vela.SetParent(transform, false);
            }
            m_vy = Mathf.MoveTowards(m_vy, -4.5f, 45f * Time.deltaTime);
        }

        void ChiudiParacadute()
        {
            m_paracadute = false;
            if (m_vela == null) return;
            Destroy(m_vela.gameObject);
            m_vela = null;
        }

        /// <summary>Chi muore per aria (abbattuto, caduto da una torre) finisce a terra invece di restare appeso.</summary>
        System.Collections.IEnumerator Precipita()
        {
            float v = 0f;
            for (float t = 0f; t < 12f; t += Time.deltaTime)
            {
                Vector3 p = transform.position;
                float suolo = Salento.World.Rilievo.Quota(p);
                if (Physics.Raycast(p + Vector3.up * 0.4f, Vector3.down, out var h, 500f, ~0, QueryTriggerInteraction.Ignore)
                    && h.collider.GetComponentInParent<Ped>() == null) suolo = h.point.y;
                if (p.y - suolo < 0.6f) yield break;
                v += Physics.gravity.magnitude * Time.deltaTime;
                p.y = Mathf.Max(suolo, p.y - v * Time.deltaTime);
                transform.position = p;
                yield return null;
            }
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
                // in salita il terreno accanto all'auto è più alto: mai sotto il suolo
                if (world != null) q.y = Mathf.Max(q.y, world.GroundHeight(q) + 0.15f);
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
