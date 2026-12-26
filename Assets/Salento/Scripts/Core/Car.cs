using System.Collections.Generic;
using Salento.Missions;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Un veicolo: Rigidbody + 4 WheelCollider con barre antirollio, curva di coppia progressiva,
    /// sterzo adattivo alla velocità, controllo di stabilità (ESC) / derapata controllata col freno a mano,
    /// frenata ABS, hill-hold, deportanza alle alte velocità e piega dinamica per moto/Vespa.
    /// Prestazioni e misure dipendono dal tipo e dal modello in veicoli.json; supporta elaborazioni
    /// dell'Officina Don Mimmo, luci stop, fari notturni e fumo motore da danneggiamento.
    /// </summary>
    public class Car : MonoBehaviour
    {
        public static readonly List<Car> All = new List<Car>();

        public int Model;
        public float Health = 1000f;
        public float MaxHealth = 1000f;
        public int TurboLevel => Livello("motore");
        public int ArmorLevel => Livello("rinforzo");
        public int HandlingLevel => Livello("assetto");
        /// <summary>Il suono del clacson comprato in officina; null = quello di serie.</summary>
        public string Clacson { get; private set; }
        /// <summary>I vetri sono pezzi a parte: si possono scurire (e rompere).</summary>
        public bool HaVetri => m_parts != null && m_parts.HaVetri;
        /// <summary>Fari accesi anche di giorno, per provarne il colore in officina.</summary>
        [System.NonSerialized] public bool provaFari;
        public Rigidbody RigidBody { get; private set; }
        public Ped Driver;
        public Vector3 Seat { get; private set; }
        /// <summary>Moto: capi della manopola destra (6 misure, veicoli.json) che chi guida stringe; null se non si sa.</summary>
        public float[] Manubrio { get; private set; }
        public float[] Pedane { get; private set; }
        public float Gambe { get; private set; }
        /// <summary>Quando ha preso l'ultimo urto forte (le chiacchiere in auto si interrompono).</summary>
        public float LastCrash { get; private set; } = -99f;
        public float HalfWidth { get; private set; }
        public Vector3 BodySize => m_bodySize;
        public string Kind => m_kind;
        public bool ShowsDriver { get; private set; }   // su moto e trattori il guidatore si vede
        public bool IsWrecked => Health <= 0;
        public bool IsBurning => m_explodeAt > 0f && !IsWrecked;   // pochi secondi per scendere prima del botto
        public bool IsDrifting { get; private set; }
        /// <summary>Quante ruote toccano terra (0 = è in volo).</summary>
        public int RuoteATerra { get; private set; }
        /// <summary>Le gomme strisciano: freno a mano in corsa o frenata a fondo. Da qui lo stridio (SalentoAudio) e il fumo.</summary>
        public bool Stride => Mathf.Abs(Speed) > 6f && (IsDrifting || handBrake || (accelerator < -0.5f && Speed > 8f));
        /// <summary>Chiusa a chiave da una missione ("locked"): il giocatore non ci sale finché non arriva il suo "enterVehicle".</summary>
        [System.NonSerialized] public bool chiusaAChiave;
        /// <summary>Noleggiata, prestata o data da una missione: Don Mimmo non la compra (AutoSuCommissione).</summary>
        [System.NonSerialized] public bool nonRubata;
        float m_explodeAt = -1f, m_nextCrashDamage;
        Ped m_lastAttacker;
        CarParts m_parts;   // sportelli, vetri, paraurti: solo sui modelli che li hanno
        AutoLontana m_lontana;   // versione leggera oltre i 40 m: solo sui modelli che ce l'hanno
        ModificheAuto m_modifiche;   // pezzi dell'officina: nasce col primo che si monta, il traffico non ce l'ha
        Vector3 m_centroRuote;

        [Range(-1, 1)] public float accelerator, steering;
        public bool handBrake = true;

        string m_kind = "auto";
        float m_maxTorque, m_maxSpeed, m_maxSteer;
        float m_baseTorque, m_baseMaxSpeed, m_baseFwdStiff, m_baseSideStiff, m_baseSpring, m_baseSuspDist;
        float m_baseComY, m_baseComZ;
        float m_brakeMult = 1f, m_tenuta = 1f, m_urti = 1f;   // dalle elaborazioni: frenata, tenuta in curva, danno degli urti
        Dictionary<string, int> m_elaborazioni;               // nasce con la prima: il traffico non ce l'ha
        float[] m_colFari;
        float m_steerCurrent;
        float m_leanAngle;
        Vector3 m_bodySize;
        Transform m_visual;
        bool m_lastBrakeLights;
        Light m_headlight;
        bool m_lightsOn;
        float m_accFumo, m_accFuoco;          // contatori degli sbuffi (Effetti)
        float m_relittoDa = -1f;              // quando è esploso: il relitto brucia e fuma ancora per un po'
        const float RelittoFiamme = 12f, RelittoFumo = 40f;
        readonly WheelCollider[] m_wheels = new WheelCollider[4];
        readonly Transform[] m_wheelVisuals = new Transform[4];
        readonly Quaternion[] m_wheelOffsets = new Quaternion[4]; // rotazione propria del modello della ruota
        readonly float[] m_ruoteX = { -0.038f, 0.038f, -0.038f, 0.038f }; // moto: dove si vedono le ruote (senza modello, quasi sull'asse)
        bool m_quad;   // "moto" con le ruote ai lati: tiene la sua carreggiata e in curva non piega

        public float Speed => RigidBody != null ? Vector3.Dot(RigidBody.linearVelocity, transform.forward) : 0f;

        public static Car Create(int model, Vector3 pos, Quaternion rot)
        {
            var spec = VehicleSpec.For(VehicleCatalog.GetKind(model), model);
            var go = new GameObject("Veicolo " + (VehicleCatalog.GetName(model) ?? model.ToString()));
            // pos è il punto a terra: qui si alza di 30 cm (chi chiama non aggiunge altro, se no l'auto cade e rimbalza)
            // e si inclina come il terreno, così in salita non nasce in piano con un capo per aria
            Vector3 su = Salento.World.Rilievo.Normale(pos.x, pos.z);
            if (su.y > 0.9f) rot = Quaternion.FromToRotation(Vector3.up, su) * rot;   // oltre ~25° è un muro o un terrapieno: resta in piano
            go.transform.SetPositionAndRotation(pos + Vector3.up * 0.3f, rot);
            var car = go.AddComponent<Car>();
            car.Setup(model, spec);
            return car;
        }

        void Setup(int model, VehicleSpec s)
        {
            Model = model;
            m_kind = string.IsNullOrEmpty(s.kind) ? "auto" : s.kind;
            HalfWidth = s.size.x / 2;
            ShowsDriver = s.showsDriver;
            Seat = s.seat;
            m_baseTorque = m_maxTorque = s.torque;
            m_baseMaxSpeed = m_maxSpeed = s.maxSpeed;
            m_maxSteer = s.steer;
            m_baseFwdStiff = s.fwdGrip;
            m_baseSideStiff = s.sideGrip;
            m_baseSpring = s.mass * (m_kind == "bus" || m_kind == "camion" ? 26f : 32f);
            m_baseSuspDist = m_kind == "moto" || m_kind == "ape" ? 0.16f : 0.22f;

            RigidBody = gameObject.AddComponent<Rigidbody>();
            RigidBody.mass = s.mass;
            RigidBody.linearDamping = 0.035f;
            RigidBody.angularDamping = m_kind == "moto" ? 1.4f : 0.85f;
            RigidBody.interpolation = RigidbodyInterpolation.Interpolate;
            // A 43 m/s (63 col turbo) l'auto fa 0,9-1,3 m per passo di fisica: più dello spessore di un muretto a secco
            // (0,5-0,85 m), che con gli urti "a scatti" veniva attraversato. Continuous spazza il percorso contro il mondo fermo.
            RigidBody.collisionDetectionMode = CollisionDetectionMode.Continuous;

            // Baricentro basso e leggermente avanzato: auto piantata in curva, niente ribaltamenti facili
            m_baseComY = m_kind == "moto" ? -0.08f
                : (m_kind == "ape" || m_kind == "furgone" || m_kind == "bus" || m_kind == "camion") ? 0.02f
                : Mathf.Clamp(s.wheelRadius * 0.25f - 0.05f, -0.06f, 0.10f);
            m_baseComZ = m_kind == "moto" ? 0f : 0.10f;
            RigidBody.centerOfMass = new Vector3(0, m_baseComY, m_baseComZ);

            m_visual = Looks.Vehicle(model, s, transform);
            float wx = Mathf.Max(0.32f, s.size.x / 2 - s.wheelRadius * 0.35f), wz = s.size.z / 2 - s.wheelRadius * 1.25f;
            Vector3[] pos =
            {
                new Vector3(-wx, s.wheelRadius + 0.11f, wz), new Vector3(wx, s.wheelRadius + 0.11f, wz),
                new Vector3(-wx, s.wheelRadius + 0.11f, -wz), new Vector3(wx, s.wheelRadius + 0.11f, -wz)
            };
            Vector3 size = s.size;
            var raggi = new float[4];   // il trattore ha le ruote dietro molto più grandi di quelle davanti
            bool conRuote = FitToModel(m_visual, pos, raggi, ref s.wheelRadius, ref size);
            Vector3 centroRuote = (pos[0] + pos[1] + pos[2] + pos[3]) / 4f - Vector3.up * 0.11f;   // quello vero del modello
            if (conRuote)
            {
                HalfWidth = size.x / 2;
                Manubrio = s.manubrio;   // vale solo per il modello su cui è stato misurato
                Pedane = s.pedane;
                Gambe = s.gambe;
                if (!ShowsDriver)
                    Seat = new Vector3(-size.x * 0.2f, Seat.y, Seat.z);
            }
            m_bodySize = size;
            m_centroRuote = centroRuote;
            m_parts = CarParts.For(this, m_visual);
            Stemmi.Attacca(transform, m_visual, model, m_kind);   // stemma della marca davanti, scritta del modello dietro
            Targhe.Attacca(transform, m_visual, model, m_kind);   // targhe italiane al posto di quelle del modello
            if (conRuote) m_lontana = AutoLontana.Attacca(transform, m_visual, model, centroRuote, size);   // per ultima: conta tutti i pezzi

            // Su moto e Ape allarghiamo leggermente la carreggiata fisica invisibile così non si ribaltano mai di lato
            if (m_kind == "moto")
            {
                m_quad = conRuote && Mathf.Abs(pos[0].x - pos[1].x) > 0.3f;
                for (int i = 0; i < 4; i++)
                {
                    if (conRuote) m_ruoteX[i] = pos[i].x;
                    if (!m_quad) pos[i].x = (i % 2 == 0 ? -0.34f : 0.34f);
                }
            }
            else if (m_kind == "ape")
            {
                pos[0].x = -0.36f;
                pos[1].x = 0.36f;
            }

            // Carrozzeria sollevata da terra: il collider non striscia sull'asfalto, ci pensano le ruote
            var body = m_body = gameObject.AddComponent<BoxCollider>();
            float bottom = s.wheelRadius + 0.15f;
            body.size = new Vector3(size.x * 0.94f, Mathf.Max(0.4f, size.y - bottom + 0.08f), size.z * 0.96f);
            body.center = new Vector3(0, bottom + body.size.y / 2, 0);

            for (int i = 0; i < 4; i++)
            {
                var wgo = new GameObject("Ruota" + i);
                wgo.transform.SetParent(transform, false);
                wgo.transform.localPosition = pos[i];
                var w = wgo.AddComponent<WheelCollider>();
                w.radius = conRuote ? raggi[i] : s.wheelRadius;
                w.mass = Mathf.Clamp(s.mass * 0.02f, 15f, 45f);
                w.wheelDampingRate = 0.35f;
                w.suspensionDistance = m_baseSuspDist;
                w.forceAppPointDistance = 0.18f; // stabilizza il rollio in curva (standard WheelCollider)

                var spring = w.suspensionSpring;
                spring.spring = m_baseSpring;
                spring.damper = s.mass * 3.6f;
                spring.targetPosition = 0.5f;
                w.suspensionSpring = spring;

                // Curve di attrito morbide e progressive (addio pattinamento scivoloso di default Unity!)
                var fwd = w.forwardFriction;
                fwd.extremumSlip = 0.38f;
                fwd.extremumValue = 1.0f;
                fwd.asymptoteSlip = 0.85f;
                fwd.asymptoteValue = 0.68f;
                fwd.stiffness = m_baseFwdStiff;
                w.forwardFriction = fwd;

                var side = w.sidewaysFriction;
                side.extremumSlip = 0.26f;
                side.extremumValue = 1.0f;
                side.asymptoteSlip = 0.72f;
                side.asymptoteValue = 0.76f;
                side.stiffness = m_baseSideStiff;
                w.sidewaysFriction = side;

                m_wheels[i] = w;
                m_wheelVisuals[i] = m_visual != null ? Deep(m_visual, "Ruota" + i) : null;
                if (m_wheelVisuals[i] != null) m_wheelOffsets[i] = Quaternion.Inverse(transform.rotation) * m_wheelVisuals[i].rotation;
            }
        }

        /// <summary>
        /// Se il modello ha le ruote Ruota0..3, ruote e carrozzeria fisiche prendono le sue misure
        /// (e se è girato al contrario lo raddrizza). Restituisce false per le forme semplici senza modello.
        /// </summary>
        bool FitToModel(Transform visual, Vector3[] wheelPos, float[] raggi, ref float wheelRadius, ref Vector3 size)
        {
            var w = new Transform[4];
            for (int i = 0; i < 4; i++)
                if ((w[i] = Deep(visual, "Ruota" + i)) == null) return false;
            if (visual.GetComponentInChildren<MeshFilter>() == null) return false;

            Vector3 L(Transform t) => transform.InverseTransformPoint(t.position);
            if (L(w[0]).z < L(w[2]).z) visual.localRotation *= Quaternion.Euler(0, 180, 0);

            var b = new Bounds(L(w[0]), Vector3.zero);
            foreach (var mf in visual.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.StartsWith(VehicleCustomizer.OptPrefix)) continue;
                var mb = mf.sharedMesh.bounds;
                for (int c = 0; c < 8; c++)
                {
                    var corner = mb.center + Vector3.Scale(mb.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1));
                    b.Encapsulate(transform.InverseTransformPoint(mf.transform.TransformPoint(corner)));
                }
            }
            size = b.size;
            wheelRadius = Mathf.Max(0.2f, L(w[0]).y - b.min.y);
            for (int i = 0; i < 4; i++)
            {
                wheelPos[i] = L(w[i]) + Vector3.up * 0.11f;
                float r = L(w[i]).y - b.min.y;   // pochi centimetri di differenza non contano: resta la misura unica di sempre
                raggi[i] = Mathf.Abs(r - wheelRadius) > 0.05f ? Mathf.Max(0.2f, r) : wheelRadius;
            }
            return true;
        }

        static Transform Deep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t)
            {
                var r = Deep(c, name);
                if (r != null) return r;
            }
            return null;
        }

        void Awake() => All.Add(this);

        void Update()
        {
            if (m_parts != null && m_parts.Busy) m_parts.Tick(Time.deltaTime);
            UpdateEffetti();
            UpdateRuote();
        }

        /// <summary>Il modello ha gli sportelli che si aprono (le auto; non furgoni, camion e moto).</summary>
        public bool HasDoors => m_parts != null && m_parts.HasDoors;

        /// <summary>Apre lo sportello del guidatore (o del passeggero), che si richiude da solo dopo "hold" secondi.</summary>
        public void SwingDoor(bool driverSide = true, float hold = 0.9f)
        {
            if (m_parts != null && !IsWrecked) m_parts.Swing(driverSide, hold);
        }

        /// <summary>Spalanca o richiude tutti gli sportelli (vetrina dell'officina).</summary>
        public void SetDoorsOpen(bool open)
        {
            if (m_parts != null && !IsWrecked) m_parts.SetAllDoors(open);
        }

        /// <summary>Colpo in un punto preciso (proiettile, mazza): danno al mezzo e vetro rotto se ci passa vicino.</summary>
        public void HitAt(Vector3 worldPoint, float amount, Ped attacker = null, float glassRadius = 0.20f)
        {
            if (m_parts != null && !IsWrecked) m_parts.BreakGlassAt(worldPoint, glassRadius);
            Damage(amount, attacker);
            if (attacker != null) Ped.MezzoColpito(this, amount, attacker.transform.position);
        }
        void OnDestroy() => All.Remove(this);

        bool m_dorme;          // auto vuota e ferma: ruote spente, il corpo rigido dorme
        BoxCollider m_body;
        Vector3 m_velPrima, m_giroPrima;   // velocità prima del passo di fisica: un pedone investito non la deve azzerare
        bool m_investito, m_urtoSolido;    // nell'ultimo passo: ha preso una persona / ha preso anche qualcosa di duro
        float m_fermaDa = -1f;

        /// <summary>
        /// Un'auto vuota e ferma smette di calcolare ruote e aiuti di guida: nei paesi ce ne sono una settantina e
        /// i WheelCollider non lasciano mai dormire la fisica. Si sveglia da sola appena la tocca qualcosa o ci sale qualcuno.
        /// </summary>
        bool Dorme()
        {
            if (m_dorme)
            {
                if (Driver == null && !IsBurning && RigidBody.IsSleeping()) return true;
                m_dorme = false;
                m_fermaDa = -1f;
                foreach (var w in m_wheels) if (w != null) w.enabled = true;
                RigidBody.WakeUp();
                return false;
            }
            bool ferma = Driver == null && !IsBurning && RigidBody.linearVelocity.sqrMagnitude < 0.01f
                && RigidBody.angularVelocity.sqrMagnitude < 0.01f;
            if (!ferma) { m_fermaDa = -1f; return false; }
            if (m_fermaDa < 0f) m_fermaDa = Time.time;
            if (Time.time - m_fermaDa < 1.5f) return false;
            foreach (var w in m_wheels) if (w != null) w.enabled = false;
            RigidBody.Sleep();   // dopo aver spento le ruote: senza, il corpo cadrebbe sul telaio
            m_dorme = true;
            return true;
        }

        void FixedUpdate()
        {
            if (m_wheels[0] == null) return;
            // ha investito qualcuno nel passo appena finito: riparte con la velocità di prima, meno il peso di una persona.
            // Non se nello stesso passo ha preso anche un muro o un'altra auto: quell'urto deve restare.
            if (m_investito && !m_urtoSolido)
            {
                RigidBody.linearVelocity = m_velPrima * (RigidBody.mass / (RigidBody.mass + 75f));
                RigidBody.angularVelocity = m_giroPrima;
            }
            m_investito = m_urtoSolido = false;
            if (Dorme()) { m_velPrima = m_giroPrima = Vector3.zero; return; }
            m_velPrima = RigidBody.linearVelocity;
            m_giroPrima = RigidBody.angularVelocity;
            float dt = Time.fixedDeltaTime;
            bool dead = IsWrecked || Driver == null;
            float acc = dead ? 0f : Mathf.Clamp(accelerator, -1f, 1f);
            float targetSteerInput = dead ? 0f : Mathf.Clamp(steering, -1f, 1f);
            float speed = Speed;
            float absSpeed = Mathf.Abs(speed);

            // 1) Sterzo progressivo amico della tastiera: agile nei vicoli, fluido e preciso in velocità, ritorno scattante
            float steerSpeed = Mathf.Abs(targetSteerInput) < 0.05f
                ? 11.0f
                : Mathf.Lerp(7.2f, 3.6f, Mathf.Clamp01(absSpeed / 36f));
            m_steerCurrent = Mathf.MoveTowards(m_steerCurrent, targetSteerInput, dt * steerSpeed);

            float speedRatio = Mathf.Clamp01(absSpeed / 44f);
            float maxSteerAtSpeed = Mathf.Lerp(m_maxSteer, Mathf.Max(5.8f, m_maxSteer * 0.20f), Mathf.Pow(speedRatio, 0.72f));
            float steerAngle = m_steerCurrent * maxSteerAtSpeed;

            // 2) Gestione pulita gas / freno ABS / retromarcia / hill-hold
            bool braking = (acc < -0.05f && speed > 0.65f) || (acc > 0.05f && speed < -0.65f);
            bool hillHold = !dead && Mathf.Abs(acc) < 0.05f && absSpeed < 0.45f;
            float maxBack = Mathf.Min(12f, m_maxSpeed * 0.36f);
            bool overLimit = (acc > 0f && speed > m_maxSpeed) || (acc < 0f && speed < -maxBack);

            // Curva di coppia realistica: spunto vivo ai bassi regimi, progressivo verso la velocità massima
            float speedFrac = acc >= 0f ? Mathf.Clamp01(speed / Mathf.Max(1f, m_maxSpeed)) : Mathf.Clamp01(-speed / maxBack);
            float torqueCurve = Mathf.Lerp(0.37f, 0.35f, speedFrac * speedFrac);   // spunto da auto, non da razzo: la velocità massima resta uguale
            float torque = (braking || overLimit || (handBrake && absSpeed < 4f)) ? 0f : acc * m_maxTorque * torqueCurve;

            float brake = braking ? RigidBody.mass * 0.68f * m_brakeMult   // per ruota: circa 0,9 g in tutto, più l'aiuto ABS sotto
                : (handBrake || dead) ? m_maxTorque * 3.2f
                : hillHold ? m_maxTorque * 1.4f
                : (Mathf.Abs(acc) < 0.05f ? m_maxTorque * 0.16f : 0f);

            bool drifting = !dead && handBrake && absSpeed > 5.5f;
            IsDrifting = drifting;

            int groundedCount = 0;
            for (int i = 0; i < 4; i++)
            {
                var w = m_wheels[i];
                if (w.isGrounded) groundedCount++;

                if (i < 2)
                {
                    w.steerAngle = steerAngle;
                    w.motorTorque = torque * 0.42f;
                }
                else
                {
                    w.motorTorque = torque * 0.58f;
                    var side = w.sidewaysFriction;
                    float targetSide = drifting ? m_baseSideStiff * 0.40f : m_baseSideStiff * m_tenuta;
                    if (Mathf.Abs(side.stiffness - targetSide) > 0.02f)
                    {
                        side.stiffness = targetSide;
                        w.sidewaysFriction = side;
                    }
                }
                // Con freno a mano in curva frenano solo le posteriori per innescare una derapata fluida
                w.brakeTorque = drifting && i < 2 ? 0f : brake;

                if (m_wheelVisuals[i] != null)
                {
                    w.GetWorldPose(out var p, out var r);
                    // Sulle moto le ruote visive restano dove le ha il modello, anche con carreggiata fisica allargata, e piegano col telaio
                    if (m_kind == "moto")
                    {
                        Vector3 lp = transform.InverseTransformPoint(p);
                        lp.x = m_ruoteX[i];
                        var piega = Piega();
                        p = transform.TransformPoint(piega * lp);
                        r = transform.rotation * piega * Quaternion.Inverse(transform.rotation) * r;
                    }
                    else if (m_kind == "ape" && i < 2)
                    {
                        Vector3 lp = transform.InverseTransformPoint(p);
                        lp.x = i == 0 ? -0.045f : 0.045f;
                        p = transform.TransformPoint(lp);
                    }
                    m_wheelVisuals[i].SetPositionAndRotation(p, r * m_wheelOffsets[i]);
                }
            }

            // 3) Barre antirollio reali anteriore e posteriore (eliminano il dondolio e il sollevamento ruote)
            float antiRoll = RigidBody.mass * ((m_kind == "furgone" || m_kind == "bus" || m_kind == "camion" || m_kind == "ape") ? 7.8f : 5.6f);
            ApplyAntiRoll(0, 1, antiRoll);
            ApplyAntiRoll(2, 3, antiRoll * 0.92f);

            // 4) Aiuti di guida arcade-sim quando almeno 2 ruote toccano terra:
            //    - spunto morbido in salita/partenza, frenata ABS netta, stabilità laterale (ESC) e deportanza
            RuoteATerra = groundedCount;
            if (groundedCount >= 2 && !dead)
            {
                // Spunto pulito ai bassi regimi (evita impuntamenti su cordoli/salite)
                if (!braking && !overLimit && !handBrake && Mathf.Abs(acc) > 0.1f && absSpeed < 14f)
                {
                    float launchBoost = (1f - absSpeed / 14f) * (m_maxTorque / Mathf.Max(300f, RigidBody.mass)) * 0.3f;
                    RigidBody.AddForce(transform.forward * (acc * RigidBody.mass * launchBoost), ForceMode.Force);
                }

                // Frenata ABS netta e prevedibile (niente scivolate infinite prima degli incroci!)
                if (braking)
                {
                    float decel = Mathf.Lerp(2f, 4f, Mathf.Clamp01(absSpeed / 25f)) * m_brakeMult;   // aiuto ai freni delle ruote, che fanno già il grosso
                    RigidBody.AddForce(-transform.forward * (Mathf.Sign(speed) * RigidBody.mass * decel), ForceMode.Force);
                }

                // Stabilità laterale (ESC) e controllo imbardata: guida fluida e precisa, derapata gestibile con Spazio
                float latVel = Vector3.Dot(RigidBody.linearVelocity, transform.right);
                float latDamp = drifting ? 1.15f : (3.8f * m_tenuta);
                RigidBody.AddForce(-transform.right * (latVel * RigidBody.mass * latDamp), ForceMode.Force);

                // Limita l'imbardata eccessiva per evitare testacoda incontrollabili da tastiera
                Vector3 angVel = RigidBody.angularVelocity;
                float maxYaw = drifting ? 2.15f : Mathf.Lerp(1.9f, 1.15f, speedRatio);
                if (Mathf.Abs(angVel.y) > maxYaw)
                {
                    angVel.y = Mathf.MoveTowards(angVel.y, Mathf.Sign(angVel.y) * maxYaw, dt * 6f);
                    RigidBody.angularVelocity = angVel;
                }
                else if (!drifting && Mathf.Abs(m_steerCurrent) < 0.05f && absSpeed > 2f)
                {
                    // Raddrizzamento pulito quando rilasci A/D
                    angVel.y = Mathf.MoveTowards(angVel.y, 0f, dt * 5.5f);
                    RigidBody.angularVelocity = angVel;
                }

                // Deportanza aerodinamica proporzionale a v^2 (auto piantata anche a 160+ km/h!)
                if (absSpeed > 12f)
                {
                    float downforce = Mathf.Min(RigidBody.mass * 14f, RigidBody.mass * 0.0022f * absSpeed * absSpeed);
                    RigidBody.AddForce(-transform.up * downforce, ForceMode.Force);
                }
            }

            // 5) Piega dinamica visiva su moto e Vespa in curva!
            if (m_kind == "moto" && !m_quad && m_visual != null)
            {
                float targetLean = dead ? 0f : -m_steerCurrent * Mathf.Clamp01(absSpeed / 14f) * 24f;
                m_leanAngle = Mathf.Lerp(m_leanAngle, targetLean, dt * 8f);
                var e = m_visual.localEulerAngles;
                m_visual.localRotation = Quaternion.Euler(0f, e.y, m_leanAngle);
                if (Driver != null && ShowsDriver && Driver.transform.parent == transform)   // chi guida piega con la moto
                {
                    var piega = Piega();
                    Driver.transform.localPosition = piega * Seat;
                    Driver.transform.localRotation = piega;
                }
            }

            // Luci di stop quando freni o tieni il freno a mano
            bool brakeOn = !dead && (braking || (handBrake && absSpeed > 0.5f));
            if (brakeOn != m_lastBrakeLights)
            {
                m_lastBrakeLights = brakeOn;
                Looks.SetBrakeLights(transform, brakeOn);
                if (m_lontana != null) m_lontana.Stop(brakeOn);
                if (m_modifiche != null) m_modifiche.Stop(brakeOn);
            }

            UpdateHeadlights();
            if (IsBurning && Time.time >= m_explodeAt) Explode();

            // Anti-ribaltamento (moto/Ape sempre dritte + recupero morbido se un'auto si capovolge)
            float uprightLimit = (m_kind == "moto" || m_kind == "ape") ? 0.96f : 0.68f;
            if (!dead && transform.up.y < uprightLimit)
            {
                float mult = (m_kind == "moto" || m_kind == "ape") ? 18f : (transform.up.y < 0.15f ? 18f : 11f);
                RigidBody.AddTorque(Vector3.Cross(transform.up, Vector3.up) * RigidBody.mass * mult, ForceMode.Force);
            }

            // Se un'auto cade in mare profondo o in un laghetto: motore allagato ed espulsione sicura del guidatore (a nuoto!)
            var world = Salento.World.SalentoWorld.Instance;
            float pelo = Salento.World.Laghi.Pelo(transform.position, out float lago) ? lago : Boat.WaterY;
            if (!IsWrecked && transform.position.y < pelo - 0.55f && world != null && world.SullAcqua(transform.position, out _))
            {
                if (Driver != null) Driver.ExitVehicle();
                Wreck();   // in acqua il motore si allaga: niente incendio
            }
        }

        /// <summary>Di quanto è piegata la moto rispetto al telaio fisico, che resta dritto.</summary>
        Quaternion Piega() => m_visual == null ? Quaternion.identity
            : m_visual.localRotation * Quaternion.Inverse(Quaternion.Euler(0f, m_visual.localEulerAngles.y, 0f));

        void ApplyAntiRoll(int leftIdx, int rightIdx, float antiRollForce)
        {
            var wL = m_wheels[leftIdx];
            var wR = m_wheels[rightIdx];
            float travelL = 1f, travelR = 1f;
            bool gL = wL.GetGroundHit(out var hitL);
            if (gL) travelL = (-wL.transform.InverseTransformPoint(hitL.point).y - wL.radius) / Mathf.Max(0.05f, wL.suspensionDistance);
            bool gR = wR.GetGroundHit(out var hitR);
            if (gR) travelR = (-wR.transform.InverseTransformPoint(hitR.point).y - wR.radius) / Mathf.Max(0.05f, wR.suspensionDistance);

            float force = (travelL - travelR) * antiRollForce;
            if (gL) RigidBody.AddForceAtPosition(wL.transform.up * -force, wL.transform.position);
            if (gR) RigidBody.AddForceAtPosition(wR.transform.up * force, wR.transform.position);
        }

        void UpdateHeadlights()
        {
            bool driven = Driver != null && !IsWrecked    // giocatore, traffico e Carabinieri
                && (m_parts == null || !m_parts.FrontLightsBroken);
            bool night = RenderSettings.sun != null && RenderSettings.sun.intensity < 0.45f;
            bool on = driven && (night || provaFari);
            if (on != m_lightsOn)
            {
                m_lightsOn = on;
                if (m_parts != null) m_parts.SetLights(on);   // fari a scomparsa: su con le luci, giù senza
            }
            if (on)
            {
                if (m_headlight == null)
                {
                    var go = new GameObject("Fari");
                    go.transform.SetParent(transform, false);
                    go.transform.localPosition = new Vector3(0f, Mathf.Min(0.85f, m_bodySize.y * 0.55f), m_bodySize.z * 0.48f);
                    go.transform.localRotation = Quaternion.Euler(8f, 0f, 0f);
                    m_headlight = go.AddComponent<Light>();
                    m_headlight.type = LightType.Spot;
                    m_headlight.range = Driver == Ped.Instance ? 42f : 26f;
                    m_headlight.spotAngle = 62f;
                    m_headlight.shadows = LightShadows.None;
                    ColoraFari();
                }
                if (!m_headlight.enabled) m_headlight.enabled = true;
            }
            else if (m_headlight != null && m_headlight.enabled)
            {
                m_headlight.enabled = false;
            }
        }

        void ColoraFari()
        {
            m_headlight.color = m_colFari != null ? new Color(m_colFari[0], m_colFari[1], m_colFari[2]) : new Color(1f, 0.95f, 0.80f);
            m_headlight.intensity = 2.6f * (m_colFari != null ? m_colFari[3] : 1f);
        }

        /// <summary>
        /// Fumo e fuoco (Core/Effetti): sbuffi grigi dal cofano sotto il 40% di salute, sempre più fitti e scuri; fiamme e
        /// fumo nero mentre brucia; dopo l'esplosione il relitto arde per qualche secondo e fuma a lungo, sempre meno.
        /// </summary>
        void UpdateEffetti()
        {
            bool relitto = IsWrecked && m_relittoDa > 0f && Time.time - m_relittoDa < RelittoFumo;
            bool danneggiata = !IsWrecked && Health < MaxHealth * 0.40f;
            if (!relitto && !danneggiata && !IsBurning) return;

            var vel = RigidBody != null ? RigidBody.linearVelocity : Vector3.zero;
            Vector3 cofano = transform.TransformPoint(new Vector3(0f, Mathf.Min(0.95f, m_bodySize.y * 0.6f), m_bodySize.z * 0.36f));
            if (IsBurning)
            {
                Effetti.Fiamme(cofano, vel, 0.75f, m_bodySize.x * 0.22f, ref m_accFuoco);
                Effetti.FumoNero(cofano + Vector3.up * 0.7f, vel, 0.7f, ref m_accFumo);
            }
            else if (relitto)
            {
                float t = Time.time - m_relittoDa;
                Vector3 centro = transform.TransformPoint(new Vector3(0f, m_bodySize.y * 0.45f, 0f));
                if (t < RelittoFiamme)
                    Effetti.Fiamme(centro, vel, 1f - t / RelittoFiamme, m_bodySize.x * 0.35f, ref m_accFuoco);
                Effetti.FumoNero(centro + Vector3.up * 0.8f, vel, 1f - t / RelittoFumo, ref m_accFumo);
            }
            else
            {
                Effetti.FumoMotore(cofano, vel, 1f - Health / (MaxHealth * 0.40f), ref m_accFumo);
            }
        }

        static readonly Color FumoGomme = new Color(0.96f, 0.96f, 0.98f), PolvereTerra = new Color(0.90f, 0.70f, 0.52f), PolvereSabbia = new Color(1f, 0.92f, 0.76f);
        float m_accRuote, m_prossimoFondo;
        SalentoWorld.Fondo m_fondo;

        /// <summary>
        /// Fumo delle gomme sull'asfalto quando strisciano, polvere dietro le ruote fuori strada, sulle sterrate e sulla sabbia.
        /// Il traffico che frena al semaforo non fuma: solo il giocatore, e chiunque derapi. Sotto il temporale è tutto bagnato: niente.
        /// </summary>
        void UpdateRuote()
        {
            if (m_dorme || Driver == null || IsWrecked || RigidBody == null || m_wheels[2] == null) return;
            Vector3 vel = RigidBody.linearVelocity;
            float v = vel.magnitude;
            if (v < 5f || !Effetti.Vicino(transform.position, 120f)) return;

            var world = SalentoWorld.Instance;
            if (world == null) return;
            if (Time.time >= m_prossimoFondo)       // cercare la strada sotto le ruote costa: cinque volte al secondo bastano
            {
                m_prossimoFondo = Time.time + 0.2f;
                m_fondo = world.FondoSotto(transform.position);
            }
            bool stride = Stride && (IsDrifting || Driver == Ped.Instance);
            bool polvere = m_fondo != SalentoWorld.Fondo.Duro;
            if (!polvere && !stride) return;
            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null && cielo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo) return;

            // frenando strisciano anche quelle davanti
            int da = polvere || IsDrifting || handBrake || Random.value < 0.5f ? 2 : 0;
            bool a = m_wheels[da].GetGroundHit(out var ha), b = m_wheels[da + 1].GetGroundHit(out var hb);
            if (!a && !b) return;                   // per aria
            Vector3 pa = a ? ha.point : hb.point, pb = b ? hb.point : ha.point;
            if (m_kind == "moto" && !m_quad) pa = pb = (pa + pb) * 0.5f;     // la carreggiata larga è solo della fisica

            float forza = Mathf.InverseLerp(5f, 25f, v);
            if (polvere)
                Effetti.Ruote(pa, pb, vel, stride ? forza + 0.35f : forza, true, m_fondo == SalentoWorld.Fondo.Sabbia ? PolvereSabbia : PolvereTerra, ref m_accRuote);
            else
                Effetti.Ruote(pa, pb, vel, IsDrifting ? 0.45f + forza * 0.55f : forza * 0.6f, false, FumoGomme, ref m_accRuote);
        }

        void OnCollisionEnter(Collision c)
        {
            float hit = c.relativeVelocity.magnitude;
            if (hit <= 4f) return;
            // una persona si conta per conto suo e non entra nella pausa qui sotto: due pedoni presi insieme contano
            // tutti e due, e il muro dietro di loro fa ancora tutto il suo danno
            var ped = c.collider.GetComponentInParent<Ped>();
            if (ped != null)
            {
                if (!ped.IsDead) Investi(ped, c.collider, hit);
                return;
            }
            m_urtoSolido = true;
            if (Time.time < m_nextCrashDamage) return;
            // un urto ne genera diversi nello stesso istante (più punti di contatto): conta il primo
            m_nextCrashDamage = Time.time + 0.25f;
            if (m_parts != null && !IsWrecked && c.contactCount > 0) m_parts.Crash(c.GetContact(0).point, hit);
            if (hit > 5.0f)
                SalentoAudio.PlayCrash(transform.position, Mathf.Clamp01((hit - 4f) / 18f));
            if (hit > 6.5f)
            {
                LastCrash = Time.time;
                var other = c.collider.GetComponentInParent<Car>();
                Damage((hit - 6.5f) * 11f * m_urti, other != null ? other.Driver : null);
            }
        }

        /// <summary>
        /// Un pedone preso dall'auto. Il suo CharacterController per la fisica è un ostacolo che non si sposta: l'auto
        /// ci si fermava contro come su un palo. Al passo dopo l'auto riprende la velocità di prima dell'urto (FixedUpdate),
        /// e chi resta in piedi viene buttato di lato e non fa più ostacolo finché l'auto non è passata.
        /// </summary>
        void Investi(Ped ped, Collider col, float hit)
        {
            ped.Damage(hit * 6f, Driver, transform.position);
            SalentoChatter.SayHitByCar(ped);   // se è un passante ed è ancora in piedi, protesta
            Vector3 v = m_velPrima; v.y = 0f;
            if (v.sqrMagnitude < 9f) return;   // auto quasi ferma (è lui che le è corso addosso): resta un ostacolo
            m_investito = true;
            // una persona non è un muro: botto più piano e un quarto del danno alla carrozzeria
            SalentoAudio.PlayCrash(transform.position, Mathf.Clamp01((hit - 4f) / 18f) * 0.5f);
            if (hit > 6.5f) Damage((hit - 6.5f) * 11f * 0.25f * m_urti, null);
            if (ped.IsDead || !col.enabled) return;   // chi muore non ha più il controller: non c'è altro da fare

            Vector3 lato = transform.right; lato.y = 0f;
            if (Vector3.Dot(ped.transform.position - transform.position, lato) < 0f) lato = -lato;
            ped.Spingi(lato.normalized + v.normalized * 0.4f, Mathf.Clamp(hit * 0.3f, 1.5f, 4f), 0.3f);
            if (hit > 7f) ped.Abbatti();
            if (m_body != null)
            {
                Ignora(col, true);
                StartCoroutine(TornaOstacolo(col));
            }
        }

        /// <summary>Carrozzeria e ruote (che altrimenti gli salirebbero sopra) ignorano o tornano a sentire il pedone.</summary>
        void Ignora(Collider col, bool si)
        {
            Physics.IgnoreCollision(m_body, col, si);
            foreach (var w in m_wheels) if (w != null && w.enabled) Physics.IgnoreCollision(w, col, si);
        }

        /// <summary>Il pedone investito torna a fare ostacolo per quest'auto solo quando non le sta più addosso:
        /// riattivato mentre è ancora dentro la carrozzeria, la fisica sbalzerebbe via l'auto.</summary>
        System.Collections.IEnumerator TornaOstacolo(Collider col)
        {
            yield return new WaitForSeconds(0.5f);
            // un collider spento (è morto, o è salito su un mezzo) non si può riattivare: si aspetta che torni o che sparisca
            while (col != null && m_body != null)
            {
                if (col.enabled && col.gameObject.activeInHierarchy)
                {
                    var b = m_body.bounds; b.Expand(0.3f);
                    if (!b.Intersects(col.bounds) && !m_dorme)   // ruote spente (auto che dorme): si aspetta che si svegli
                    {
                        Ignora(col, false);
                        yield break;
                    }
                }
                yield return null;
            }
        }

        /// <summary>A che livello è un'elaborazione dell'officina (modifiche.json: motore, freni, vetri...). 0 = di serie.</summary>
        public int Livello(string id) => m_elaborazioni != null && m_elaborazioni.TryGetValue(id, out int n) ? n : 0;

        /// <summary>Tutte le elaborazioni che ha, da ridare con Elabora a un'altra uguale.</summary>
        public Dictionary<string, int> Elaborazioni() => m_elaborazioni != null ? new Dictionary<string, int>(m_elaborazioni) : new Dictionary<string, int>();

        /// <summary>Porta un'elaborazione dell'officina a un livello. I danni che aveva li tiene: non è una riparazione.</summary>
        public void Elabora(string id, int livello)
        {
            var e = CatalogoOfficina.TrovaElaborazione(id);
            if (e == null || IsWrecked) return;
            livello = Mathf.Clamp(livello, 0, e.livelli.Length);
            if (livello == Livello(id)) return;
            if (m_elaborazioni == null) m_elaborazioni = new Dictionary<string, int>();
            m_elaborazioni[id] = livello;
            if (!e.scelta) { Ricalcola(); return; }
            var v = livello > 0 ? e.livelli[livello - 1] : null;
            if (id == "vetri") m_parts?.TingiVetri(v?.vetro);
            else if (id == "fari")
            {
                m_colFari = v?.fari;
                m_parts?.TingiFari(m_colFari);
                if (m_headlight != null) ColoraFari();
            }
            else if (id == "clacson") Clacson = v?.suono;
        }

        /// <summary>Le elaborazioni delle pattuglie: motore da 0 a 3, carrozzeria rinforzata, assetto e freni sportivi.</summary>
        public void ApplyTuning(int motore, int rinforzo, int assetto)
        {
            Elabora("motore", motore);
            Elabora("rinforzo", rinforzo);
            Elabora("assetto", assetto);
            Elabora("freni", assetto > 0 ? 2 : 0);
        }

        /// <summary>Rifà i conti del mezzo dai livelli che ha: gli effetti di ogni livello comprato si sommano.</summary>
        void Ricalcola()
        {
            float coppia = 1f, velocita = 1f, presa = 1f, molla = 1f, corsa = 1f, baricentro = 0f, vita = 1000f;
            m_tenuta = m_brakeMult = m_urti = 1f;
            foreach (var e in CatalogoOfficina.Elaborazioni)
            {
                if (e.scelta) continue;
                for (int i = Livello(e.id) - 1; i >= 0; i--)
                {
                    var l = e.livelli[i];
                    coppia += l.coppia; velocita += l.velocita; presa += l.presa; molla += l.molla; corsa -= l.corsa;
                    baricentro += l.baricentro; vita += l.vita;
                    m_tenuta += l.tenuta; m_brakeMult += l.frenata; m_urti -= l.urti;
                }
            }
            m_maxTorque = m_baseTorque * coppia;
            m_maxSpeed = m_baseMaxSpeed * velocita;
            float sana = Mathf.Clamp01(Health / Mathf.Max(1f, MaxHealth));
            MaxHealth = vita;
            Health = Mathf.Max(1f, vita * sana);
            if (RigidBody != null) RigidBody.centerOfMass = new Vector3(0, m_baseComY - baricentro, m_baseComZ);

            for (int i = 0; i < 4; i++)
            {
                var w = m_wheels[i];
                if (w == null) continue;
                w.suspensionDistance = m_baseSuspDist * corsa;
                var sp = w.suspensionSpring;
                sp.spring = m_baseSpring * molla;
                w.suspensionSpring = sp;
                var fwd = w.forwardFriction;
                fwd.stiffness = m_baseFwdStiff * presa;
                w.forwardFriction = fwd;
                var side = w.sidewaysFriction;
                side.stiffness = m_baseSideStiff * m_tenuta;
                w.sidewaysFriction = side;
            }
        }

        /// <summary>
        /// Monta o smonta un pezzo della carrozzeria (es. Mod_Opt_Spoiler, Mod_Opt_NeonBlu). Se il modello ce l'ha già di suo lo accende o lo
        /// spegne, altrimenti è uno di quelli dell'officina, fatti su misura (ModificheAuto). Falso se per questo mezzo non c'è.
        /// </summary>
        public bool SetVisualModule(string moduleName, bool enabled)
        {
            const string serie = VehicleCustomizer.StockSpoiler;
            if (VehicleCustomizer.HasModule(m_visual, moduleName))
            {
                if (enabled && moduleName == serie && m_modifiche != null) m_modifiche.SmontaGruppo(CatalogoOfficina.Alettone);
                return VehicleCustomizer.SetModule(m_visual, moduleName, enabled);
            }
            if (IsWrecked || !ModificheAuto.Ha(Model, moduleName)) return false;
            if (m_modifiche == null)
            {
                if (!enabled) return true;   // non c'è niente da smontare
                m_modifiche = new ModificheAuto(this, m_visual, m_centroRuote, m_wheelVisuals, m_wheelOffsets, m_parts);
            }
            bool prima = m_modifiche.Montato(moduleName);
            m_modifiche.Monta(moduleName, enabled);
            // gli alettoni nostri prendono il posto di quello di serie, che torna quando si smontano
            if (prima != enabled && CatalogoOfficina.Trova(moduleName).gruppo == CatalogoOfficina.Alettone) VehicleCustomizer.SetModule(m_visual, serie, !enabled);
            return true;
        }

        public bool HasVisualModule(string moduleName) => VehicleCustomizer.HasModule(m_visual, moduleName) || ModificheAuto.Ha(Model, moduleName);

        public bool IsVisualModuleActive(string moduleName) => VehicleCustomizer.IsModuleActive(m_visual, moduleName)
            || (m_modifiche != null && m_modifiche.Montato(moduleName));

        /// <summary>I pezzi dell'officina che ha addosso adesso.</summary>
        public List<string> OfficinaMontata() => m_modifiche != null ? new List<string>(m_modifiche.Montati) : new List<string>();

        /// <summary>Ripara completamente il veicolo (Officina Don Mimmo) e spegne il fumo motore.</summary>
        public void Repair()
        {
            if (IsWrecked) return;   // un relitto bruciato non si resuscita
            m_explodeAt = -1f;
            Health = MaxHealth;
            if (m_parts != null) m_parts.Restore();   // vetri nuovi, fari e paraurti a posto
        }

        /// <summary>Vernicia la carrozzeria con una tinta salentina.</summary>
        public void Paint(Color color)
        {
            Looks.Paint(transform, color);
            if (m_lontana != null) m_lontana.Vernicia(color);
            if (m_modifiche != null) m_modifiche.Vernicia(color);
        }

        /// <summary>Colore attuale della carrozzeria e dei cerchioni (l'officina li rimette se non compri).</summary>
        public Color CurrentPaint => Looks.PaintOf(transform);
        public Color CurrentWheelPaint => m_modifiche != null ? m_modifiche.ColoreCerchi : Looks.WheelPaintOf(transform);

        /// <summary>I cerchi si possono verniciare: quelli dell'officina sempre, quelli di serie quasi mai (sono dipinti nella texture della gomma).</summary>
        public bool CanPaintWheels => (m_modifiche != null && m_modifiche.HaCerchi) || Looks.HaCerchioni(transform);

        /// <summary>Vernicia i cerchioni.</summary>
        public void PaintWheels(Color color)
        {
            Looks.PaintWheels(transform, color);
            if (m_modifiche != null) m_modifiche.VerniciaCerchi(color);
        }

        public void Damage(float amount, Ped attacker = null)
        {
            if (IsWrecked) return;
            if (attacker != null) m_lastAttacker = attacker;
            if (IsBurning)
            {
                // altri colpi mentre brucia anticipano il botto
                m_explodeAt = Mathf.Min(m_explodeAt, Time.time + 0.6f);
                return;
            }
            Health -= amount;
            if (Health <= 0)
            {
                // prende fuoco: qualche secondo per scendere, poi esplode
                Health = 1f;
                m_explodeAt = Time.time + 4.5f;
            }
        }

        /// <summary>Relitto annerito, senza esplosione (auto finita in mare).</summary>
        void Wreck()
        {
            if (IsWrecked) return;
            Health = 0;
            m_explodeAt = -1f;
            if (m_parts != null) m_parts.WreckAll();
            if (m_modifiche != null) m_modifiche.Spegni();
            var black = Looks.Material("bruciato", new Color(0.08f, 0.08f, 0.08f));
            // tutti i materiali neri, e via la vernice (MaterialPropertyBlock) che altrimenti lo ricolora
            foreach (var r in GetComponentsInChildren<MeshRenderer>())
            {
                if (r.GetComponentInParent<Ped>() != null) continue;
                var mats = new Material[r.sharedMaterials.Length];
                for (int i = 0; i < mats.Length; i++) { mats[i] = black; r.SetPropertyBlock(null, i); }
                r.sharedMaterials = mats;
                r.SetPropertyBlock(null);
            }
            if (Driver != null) Driver.Damage(1000f, m_lastAttacker);
        }

        static readonly Collider[] s_blast = new Collider[64];
        static readonly HashSet<Object> s_blasted = new HashSet<Object>();

        void Explode()
        {
            bool wasWreck = IsWrecked;
            Wreck();
            if (m_parts != null && !wasWreck) m_parts.BlowOff();
            m_relittoDa = Time.time;
            // salta in aria anche il relitto
            RigidBody.AddForce(Vector3.up * RigidBody.mass * 6f, ForceMode.Impulse);
            RigidBody.AddTorque(Random.onUnitSphere * RigidBody.mass * 2f, ForceMode.Impulse);
            Scoppio(transform.position + Vector3.up * 0.8f, 7.5f, m_lastAttacker, this);
        }

        /// <summary>Lo scoppio di un mezzo (auto o aereo): fuoco, botto, lampo e danni a quello che c'è intorno, di cui risponde 'colpevole'.</summary>
        public static void Scoppio(Vector3 c, float radius, Ped colpevole, Component mezzo)
        {
            SalentoAudio.PlayExplosion(c);
            Effetti.Esplosione(c);
            SalentoChatter.NotifyGunshot(c, colpevole);   // i passanti scappano

            // lampo
            var flash = new GameObject("Esplosione").AddComponent<Light>();
            flash.transform.position = c + Vector3.up;
            flash.type = LightType.Point;
            flash.color = new Color(1f, 0.6f, 0.2f);
            flash.range = 18f;
            flash.intensity = 6f;
            Destroy(flash.gameObject, 0.35f);

            Onda(c, radius, 140f, 700f, 150f, 7f, colpevole, mezzo, out _);   // reazione a catena
        }

        /// <summary>
        /// Danno ad area a persone e mezzi (una volta sola ciascuno), pieno al centro e zero al bordo, attribuito a 'colpevole'.
        /// 'spinta' in m/s; 'escluso' è il mezzo che scoppia o che spara, con chi c'è sopra. True se ha preso qualcuno o qualcosa.
        /// </summary>
        public static bool Onda(Vector3 c, float radius, float persone, float mezzi, float aerei, float spinta, Ped colpevole, Component escluso, out bool ucciso)
        {
            bool preso = false;
            ucciso = false;
            s_blasted.Clear();
            s_blasted.Add(escluso);
            int n = Physics.OverlapSphereNonAlloc(c, radius, s_blast, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var col = s_blast[i];
                var ped = col.GetComponentInParent<Ped>();
                if (ped != null && ped.transform.root != escluso.transform && s_blasted.Add(ped))
                {
                    if (ped.IsDead) continue;
                    ped.Damage(persone * Vicinanza(col, c, radius), colpevole, c);
                    preso = true;
                    ucciso |= ped.IsDead;
                    continue;
                }
                var car = col.GetComponentInParent<Car>();
                if (car != null && s_blasted.Add(car))
                {
                    preso |= !car.IsWrecked;
                    float botta = mezzi * Vicinanza(col, c, radius);
                    car.Damage(botta, colpevole);
                    Ped.MezzoColpito(car, botta, c);
                    car.RigidBody.AddExplosionForce(car.RigidBody.mass * spinta, c, radius, 1.2f, ForceMode.Impulse);
                    continue;
                }
                var aereo = col.GetComponentInParent<Aereo>();
                if (aereo != null)
                {
                    if (!s_blasted.Add(aereo)) continue;
                    preso |= !aereo.IsWrecked;
                    float colpo = aerei * Vicinanza(col, c, radius);
                    aereo.Innesca(colpo, colpevole);
                    Ped.MezzoColpito(aereo, colpo, c);
                    continue;
                }
                var rb = col.attachedRigidbody;
                if (rb != null && s_blasted.Add(rb)) rb.AddExplosionForce(rb.mass * spinta, c, radius, 1.2f, ForceMode.Impulse);
            }
            s_blasted.Clear();
            return preso;
        }

        /// <summary>1 al centro dello scoppio, 0 al bordo. ClosestPoint vale solo per le forme semplici: per le altre (ruote, mesh) basta l'ingombro.</summary>
        static float Vicinanza(Collider col, Vector3 c, float radius)
        {
            Vector3 p = col is BoxCollider || col is CapsuleCollider || col is SphereCollider ? col.ClosestPoint(c) : col.bounds.ClosestPoint(c);
            return 1f - Mathf.Clamp01(Vector3.Distance(c, p) / radius);
        }
    }

    /// <summary>Misure e prestazioni per tipo e classe di veicolo (lette da veicoli.json con fallback sicuro).</summary>
    public struct VehicleSpec
    {
        public string kind;
        public Vector3 size, seat;
        public float mass, torque, maxSpeed, steer, wheelRadius, fwdGrip, sideGrip;
        public bool showsDriver;
        public float[] manubrio, pedane;
        public float gambe;

        public static VehicleSpec For(string kind, int model = 0)
        {
            var entry = VehicleCatalog.GetEntry(model);
            string resolvedKind = !string.IsNullOrEmpty(kind) ? kind : (entry != null && !string.IsNullOrEmpty(entry.tipo) ? entry.tipo : "auto");
            string classId = entry != null && !string.IsNullOrEmpty(entry.classe) ? entry.classe : DefaultClassFor(resolvedKind);
            var cls = VehicleCatalog.GetClassSpec(classId);

            VehicleSpec spec = cls != null ? FromClass(cls, resolvedKind) : FallbackFor(resolvedKind);

            if (entry != null)
            {
                if (entry.mass > 0f) spec.mass = entry.mass;
                if (entry.torque > 0f) spec.torque = entry.torque;
                if (entry.maxSpeed > 0f) spec.maxSpeed = entry.maxSpeed;
                if (entry.steer > 0f) spec.steer = entry.steer;
                if (entry.wheelRadius > 0f) spec.wheelRadius = entry.wheelRadius;
                if (entry.fwdGrip > 0f) spec.fwdGrip = entry.fwdGrip;
                if (entry.sideGrip > 0f) spec.sideGrip = entry.sideGrip;
                if (entry.seat != null && entry.seat.Length >= 3) spec.seat = new Vector3(entry.seat[0], entry.seat[1], entry.seat[2]);
                if (entry.manubrio != null && entry.manubrio.Length >= 6) spec.manubrio = entry.manubrio;
                if (entry.pedane != null && entry.pedane.Length >= 3) spec.pedane = entry.pedane;
                spec.gambe = entry.gambe;
            }
            return spec;
        }

        static string DefaultClassFor(string kind) => kind switch
        {
            "moto" => "moto_urbana",
            "ape" => "ape",
            "trattore" => "trattore",
            "furgone" => "furgone",
            "camion" => "camion",
            "bus" => "bus",
            _ => "berlina"
        };

        static VehicleSpec FromClass(VehicleClassSpec c, string fallbackKind)
        {
            return new VehicleSpec
            {
                kind = string.IsNullOrEmpty(c.tipo) ? fallbackKind : c.tipo,
                size = c.size != null && c.size.Length >= 3 ? new Vector3(c.size[0], c.size[1], c.size[2]) : new Vector3(1.75f, 1.45f, 4.1f),
                seat = c.seat != null && c.seat.Length >= 3 ? new Vector3(c.seat[0], c.seat[1], c.seat[2]) : new Vector3(-0.38f, 0.35f, 0f),
                mass = c.mass > 0f ? c.mass : 1180f,
                torque = c.torque > 0f ? c.torque : 2500f,
                maxSpeed = c.maxSpeed > 0f ? c.maxSpeed : 43f,
                steer = c.steer > 0f ? c.steer : 33f,
                wheelRadius = c.wheelRadius > 0f ? c.wheelRadius : 0.32f,
                fwdGrip = c.fwdGrip > 0f ? c.fwdGrip : 1.55f,
                sideGrip = c.sideGrip > 0f ? c.sideGrip : 1.85f,
                showsDriver = c.showsDriver
            };
        }

        static VehicleSpec FallbackFor(string kind) => kind switch
        {
            "moto" => new VehicleSpec { kind = kind, size = new Vector3(0.8f, 1.1f, 1.95f), seat = new Vector3(0, 0.38f, -0.28f), mass = 190, torque = 460, maxSpeed = 32, steer = 32, wheelRadius = 0.30f, fwdGrip = 1.5f, sideGrip = 2.0f, showsDriver = true },
            "ape" => new VehicleSpec { kind = kind, size = new Vector3(1.3f, 1.7f, 3.0f), seat = new Vector3(0, 0.25f, 0.55f), mass = 460, torque = 520, maxSpeed = 20, steer = 34, wheelRadius = 0.25f, fwdGrip = 1.3f, sideGrip = 1.8f },
            "trattore" => new VehicleSpec { kind = kind, size = new Vector3(1.8f, 2.4f, 3.4f), seat = new Vector3(0, 0.9f, -0.5f), mass = 2500, torque = 4200, maxSpeed = 14, steer = 30, wheelRadius = 0.60f, fwdGrip = 2.0f, sideGrip = 1.8f, showsDriver = true },
            "furgone" => new VehicleSpec { kind = kind, size = new Vector3(2.0f, 2.4f, 5.0f), seat = new Vector3(-0.45f, 0.5f, 1.4f), mass = 2100, torque = 3400, maxSpeed = 36, steer = 30, wheelRadius = 0.36f, fwdGrip = 1.55f, sideGrip = 1.75f },
            "camion" => new VehicleSpec { kind = kind, size = new Vector3(2.4f, 3.0f, 7.0f), seat = new Vector3(-0.55f, 1.0f, 2.4f), mass = 5600, torque = 7200, maxSpeed = 28, steer = 28, wheelRadius = 0.50f, fwdGrip = 1.6f, sideGrip = 1.7f },
            "bus" => new VehicleSpec { kind = kind, size = new Vector3(2.5f, 3.1f, 12.1f), seat = new Vector3(-0.62f, 0.9f, 5.0f), mass = 8200, torque = 10200, maxSpeed = 28, steer = 26, wheelRadius = 0.505f, fwdGrip = 1.65f, sideGrip = 1.8f },
            _ => new VehicleSpec { kind = "auto", size = new Vector3(1.75f, 1.45f, 4.1f), seat = new Vector3(-0.38f, 0.35f, 0f), mass = 1180, torque = 2500, maxSpeed = 43, steer = 33, wheelRadius = 0.32f, fwdGrip = 1.55f, sideGrip = 1.85f }
        };
    }
}
