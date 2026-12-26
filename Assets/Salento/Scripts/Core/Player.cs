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
        /// <summary>Durante le scene delle missioni: niente comandi, la telecamera la muove la scena.</summary>
        public static bool CutsceneActive;
        /// <summary>Seduto a un gioco (briscola, patrunu, slot): la visuale e i comandi li tiene GiocoSeduto, sullo schermo restano solo le battute.</summary>
        public static bool Seduto;
        /// <summary>È aperta la ruota delle armi o della radio: si continua a camminare e a guidare, ma niente spari, salti o visuale.</summary>
        public static bool RuotaAperta;
        /// <summary>Il telefono è in mano: si cammina e si guida, ma non si corre, non si salta, non si spara e non si mira.</summary>
        public static bool TelefonoAperto;

        public KeyCode enterKey = KeyCode.F;
        public float speedBoostUntil;
        public bool IsAiming { get; private set; }
        Ped m_ped;

        void Awake() => m_ped = GetComponent<Ped>();

        void Update()
        {
            if (m_ped.IsDead) return;
            if (CutsceneActive)
            {
                // scena con la telecamera: auto e barca non restano con l'ultimo comando premuto (gas, retromarcia, sterzo).
                // Movement e Heading no: nelle scene li scrive MissionScene. Il jet in volo si lascia stare.
                if (m_ped.CurrentVehicle != null)
                {
                    m_ped.CurrentVehicle.accelerator = 0f;
                    m_ped.CurrentVehicle.steering = 0f;
                    m_ped.CurrentVehicle.handBrake = true;
                }
                if (m_ped.CurrentBoat != null)
                {
                    m_ped.CurrentBoat.throttle = 0f;
                    m_ped.CurrentBoat.steering = 0f;
                }
                return;
            }
            if (UiOpen || SalentoGame.InArresto)
            {
                m_ped.Movement = Vector3.zero;
                m_ped.Heading = Vector3.zero;
                if (m_ped.CurrentVehicle != null)
                {
                    m_ped.CurrentVehicle.accelerator = 0f;
                    m_ped.CurrentVehicle.steering = 0f;
                    m_ped.CurrentVehicle.handBrake = true;
                }
                if (m_ped.CurrentBoat != null)
                {
                    m_ped.CurrentBoat.throttle = 0f;
                    m_ped.CurrentBoat.steering = 0f;
                }
                var volo = m_ped.CurrentPlane;     // in volo resta in linea da solo
                if (volo != null) volo.gas = volo.cabra = volo.vira = volo.rolla = 0f;
                return;
            }
            var cam = Camera.main;
            if (cam == null) return;

            m_ped.runSpeed = Time.time < speedBoostUntil ? 7.6f : 5.5f;

            if (Comandi.Giu(enterKey) && !RuotaAperta)
            {
                if (m_ped.IsInPlane) m_ped.ExitPlane();
                else if (m_ped.IsInBoat) m_ped.ExitBoat();
                else if (m_ped.IsInVehicle) m_ped.ExitVehicle();
                else
                {
                    // vince il mezzo più vicino; in acqua si sale solo sulle barche
                    float dCar = float.MaxValue;
                    var car = m_ped.IsSwimming ? null : NearestCar(5f, out dCar);
                    var boat = NearestBoat(6.5f, out float dBoat);
                    var aereo = NearestPlane(transform.position, PortataAereo, out float dAereo);
                    if (aereo != null && !m_ped.IsSwimming && (car == null || dAereo <= dCar)) m_ped.EnterPlane(aereo);
                    else if (car != null && (boat == null || dCar <= dBoat))
                    {
                        if (!car.chiusaAChiave) m_ped.EnterVehicleAnimated(car);
                        else if (Salento.Missions.MissionManager.Instance != null)
                            Salento.Missions.MissionManager.Instance.ShowBigMessage("Chiusa a chiave", "Le chiavi le ha il padrone");
                    }
                    else if (boat != null) m_ped.EnterBoat(boat);
                }
            }

            var jet = m_ped.CurrentPlane;
            if (jet != null)
            {
                // tastiera: W/S gas e freno, A/D gira, frecce = cloche (giù = tira su). Pad: grilletti e levetta sinistra
                // col tocco come col pad: la leva sullo schermo è la cloche, i due pulsanti gas e freno
                bool pad = Comandi.UsaPad || Tocco.Attivo;
                jet.gas = pad ? Comandi.Pedali : Asse(KeyCode.W, KeyCode.S);
                jet.cabra = pad ? -Comandi.Leva.y : Asse(KeyCode.DownArrow, KeyCode.UpArrow);
                jet.vira = pad ? Comandi.Leva.x : Asse(KeyCode.D, KeyCode.A);
                jet.rolla = pad ? 0f : Asse(KeyCode.RightArrow, KeyCode.LeftArrow);
                if (!Input.GetMouseButton(0)) FollowCamera.SwallowClick = false;
                jet.Cannone.fuoco = Comandi.FuocoInVolo && !RuotaAperta;
                IsAiming = false;
                return;
            }

            var activeBoat = m_ped.CurrentBoat;
            if (activeBoat != null)
            {
                var rotta = TelefonoAperto || Tocco.Attivo ? Comandi.Cammina : new Vector2(Input.GetAxis("Horizontal"), Input.GetAxis("Vertical"));
                activeBoat.throttle = Mathf.Clamp(rotta.y + Comandi.Pedali, -1f, 1f);
                activeBoat.steering = rotta.x;
                return;
            }

            var vehicle = m_ped.CurrentVehicle;
            if (vehicle != null)
            {
                // Input diretto (Car.cs applica già sterzo progressivo adattivo alla velocità senza doppio ritardo!)
                var guida = Comandi.Cammina;
                vehicle.accelerator = Mathf.Clamp(guida.y + Comandi.Pedali, -1f, 1f);   // W/S, grilletti o pulsanti sullo schermo
                vehicle.steering = Sbornia.Sterzo(guida.x);
                vehicle.handBrake = Comandi.Tasto(KeyCode.Space) || (Comandi.PulsanteA && !TelefonoAperto);   // Spazio, X o A

                // sparo dal finestrino: tasto destro per mirare (la telecamera resta dove la giri), sinistro per sparare
                HandleWeaponSwitch();
                bool driveBy = Comandi.MiraDalMezzo && !RuotaAperta && !TelefonoAperto && Weapons.CanDriveBy(m_ped.Weapon) && !vehicle.ShowsDriver;
                IsAiming = driveBy;
                if (!Input.GetMouseButton(0)) FollowCamera.SwallowClick = false;
                if (driveBy && Comandi.FuocoDalMezzo && Comandi.ClicDiGioco)
                {
                    Vector3 aim = AiutoMira(cam, FindCrosshairTarget(cam), transform.position + Vector3.up * 0.95f, m_ped);
                    Vector3 from = transform.position + Vector3.up * 0.95f;
                    m_ped.Fire((aim - from).normalized, true);
                }
                return;
            }

            Vector3 f = cam.transform.forward; f.y = 0; f.Normalize();
            Vector3 r = cam.transform.right; r.y = 0; r.Normalize();
            // Raw: a piedi si parte e ci si ferma subito, senza l'inerzia molle di GetAxis
            var passo = Sbornia.Passi(Comandi.Cammina);
            m_ped.Movement = f * passo.y + r * passo.x;
            bool maniLibere = !RuotaAperta && !TelefonoAperto;
            if (Comandi.Giu(KeyCode.Space) && maniLibere) m_ped.JumpRequested = true;
            if (Comandi.Giu(KeyCode.C) && maniLibere) m_ped.IsCrouching = !m_ped.IsCrouching;
            m_ped.IsRunOn = Comandi.Tasto(KeyCode.LeftShift) && !TelefonoAperto;
            m_ped.IsWalkOn = TelefonoAperto;
            if (m_ped.IsRunOn) m_ped.IsCrouching = false;
            HandleWeaponSwitch();

            bool aiming = Comandi.Mira && !TelefonoAperto;
            IsAiming = aiming;
            m_ped.Heading = aiming ? f : Vector3.zero;

            if (!Input.GetMouseButton(0)) FollowCamera.SwallowClick = false;
            if (Comandi.Fuoco && maniLibere && Comandi.ClicDiGioco)
            {
                // mira dove guarda il centro dello schermo (ignorando il giocatore stesso)
                Vector3 from = transform.position + Vector3.up * m_ped.AltezzaArma;
                Vector3 aim = FindCrosshairTarget(cam);
                if (Weapons.IsFirearm(m_ped.Weapon)) aim = AiutoMira(cam, aim, from, m_ped);
                Vector3 dir = aim - from;
                if (!aiming && !Weapons.IsFirearm(m_ped.Weapon)) dir = transform.forward;
                m_ped.Fire(dir.normalized);
            }
        }

        /// <summary>
        /// Mira aiutata: se il mirino passa vicino a un nemico in vista, il colpo va al suo petto. Il cono è stretto col
        /// mouse (2°) e largo col pad (7°), dove centrare un bersaglio con la levetta è difficile. Solo sui nemici
        /// (PedAI ostili), mai sui passanti.
        /// </summary>
        public static Vector3 AiutoMira(Camera cam, Vector3 aim, Vector3 from, Ped io, float conoGradi = -1f)
        {
            if (conoGradi < 0f) conoGradi = Tocco.Attivo ? 9f : Comandi.PadRecente ? 7f : 2f;      // col dito si mira peggio che con la levetta
            float gittata = Weapons.Get(io.Weapon).range, migliore = conoGradi;
            Vector3 o = cam.transform.position, f = cam.transform.forward;
            foreach (var ai in PedAI.All)
            {
                var p = ai.MyPed;
                if (ai.mode != PedAI.Mode.Hostile || p == null || p == io || p.IsDead) continue;
                Vector3 petto = p.transform.position + Vector3.up * p.AltezzaMira;
                if ((petto - from).sqrMagnitude > gittata * gittata) continue;
                float ang = Vector3.Angle(f, petto - o);
                if (ang >= migliore) continue;
                // dietro un muro non vale
                if (Physics.Linecast(from, petto, out var h, ~0, QueryTriggerInteraction.Ignore)
                    && h.collider.transform.root != p.transform.root && h.collider.transform.root != io.transform.root) continue;
                migliore = ang;
                aim = petto;
            }
            return aim;
        }

        Vector3 FindCrosshairTarget(Camera cam)
        {
            var ray = new Ray(cam.transform.position, cam.transform.forward);
            var hits = Physics.RaycastAll(ray, 200f, ~0, QueryTriggerInteraction.Ignore);
            float bestD = float.MaxValue;
            Vector3 bestP = ray.origin + ray.direction * 200f;
            // conta solo ciò che sta davanti al giocatore: tra camera e Uccio c'è roba alle sue spalle
            float minD = Vector3.Dot(transform.position + Vector3.up * m_ped.AltezzaArma - ray.origin, ray.direction) + 0.3f;
            for (int i = 0; i < hits.Length; i++)
            {
                if (hits[i].collider.transform.root == transform.root) continue;
                if (hits[i].distance < minD) continue;
                if (hits[i].distance < bestD) { bestD = hits[i].distance; bestP = hits[i].point; }
            }
            return bestP;
        }

        /// <summary>I pugni ce li ha sempre; le altre se le ha comprate o le tiene già in mano.</summary>
        public static bool HaArma(Ped ped, int id)
        {
            var mm = Salento.Missions.MissionManager.Instance;
            return id == 0 || ped.Weapon == id || (mm != null && mm.Save != null && mm.Save.HasWeapon(id));
        }

        /// <summary>L'arma dopo (1) o prima (-1), fra quelle che ha.</summary>
        public static void CambiaArma(Ped ped, int verso)
        {
            int n = Weapons.Order.Length, i = Mathf.Max(0, System.Array.IndexOf(Weapons.Order, ped.Weapon));
            for (int k = 1; k < n; k++)
            {
                int id = Weapons.Order[(i + verso * k + n) % n];
                if (HaArma(ped, id)) { ped.Weapon = id; return; }
            }
        }

        /// <summary>I numeri e la rotellina; Q, che apre anche la ruota, sta in MissionHUD.Ruota.</summary>
        void HandleWeaponSwitch()
        {
            if (RuotaAperta) return;
            // Tasti 1..6: selezione diretta arma posseduta
            for (int i = 0; i < Weapons.Order.Length; i++)
            {
                if (!Comandi.Giu(KeyCode.Alpha1 + i)) continue;
                if (HaArma(m_ped, Weapons.Order[i])) m_ped.Weapon = Weapons.Order[i];
                return;
            }
            float wheel = TelefonoAperto ? 0f : Input.mouseScrollDelta.y;
            if (Mathf.Abs(wheel) > 0.1f) CambiaArma(m_ped, wheel > 0f ? 1 : -1);
        }

        Car NearestCar(float maxDist, out float bestD)
        {
            Car best = null;
            bestD = maxDist;
            foreach (var c in Car.All)
            {
                if (c.IsWrecked || Mathf.Abs(c.Speed) > 4f) continue;   // niente salti dentro un'auto lanciata
                float d = Vector3.Distance(c.transform.position, transform.position);
                if (d < bestD) { bestD = d; best = c; }
            }
            return best;
        }

        static float Asse(KeyCode piu, KeyCode meno) => (Comandi.Tasto(piu) ? 1f : 0f) - (Comandi.Tasto(meno) ? 1f : 0f);

        /// <summary>Da quanti metri dalla cabina si può salire su un aereo.</summary>
        public const float PortataAereo = 5.5f;

        public static Aereo NearestPlane(Vector3 da, float maxDist, out float bestD)
        {
            Aereo best = null;
            bestD = maxDist;
            for (int i = 0; i < Aereo.All.Count; i++)
            {
                var a = Aereo.All[i];
                if (a == null || a.IsWrecked || Mathf.Abs(a.Speed) > 4f) continue;
                float d = Vector3.Distance(a.transform.TransformPoint(0f, 0f, 1.5f), da);
                if (d < bestD) { bestD = d; best = a; }
            }
            return best;
        }

        Boat NearestBoat(float maxDist, out float bestD)
        {
            Boat best = null;
            bestD = maxDist;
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
        float m_dist = -1f;
        const float Libera = 0.25f;     // metri che la telecamera si tiene liberi attorno
        float m_altoAPiedi = 1.58f;     // scende con lui quando si accovaccia: sotto un soffitto basso non ci finisce dentro
        bool m_nascosto;
        Camera m_cam;
        static readonly RaycastHit[] s_hits = new RaycastHit[16];

        /// <summary>Il clic che ha bloccato il mouse non deve anche sparare: resta vero finché il tasto non si rilascia.</summary>
        public static bool SwallowClick;
        float m_levaFerma;          // fino a quando la levetta che ha scelto nella ruota non gira la visuale
        bool m_retroFermo;
        bool m_menu, m_miaPrima;

        static float? s_gira;

        /// <summary>Dopo un passaggio da una porta (gli interni, come la sala slot): la visuale riparte da dietro al
        /// giocatore, girata di tot gradi.</summary>
        public static void Gira(float gradi) => s_gira = gradi;

        /// <summary>Vetrina dell'officina: se non è null la telecamera gira attorno a questo mezzo invece di seguirlo.</summary>
        public static Transform ShowroomTarget;
        /// <summary>Angolo attorno al mezzo (0 = da dietro, 180 = da davanti), inclinazione e distanza della vetrina.</summary>
        public static float ShowroomYaw, ShowroomPitch = 14f, ShowroomDist = 7f;
        /// <summary>Punto guardato, nello spazio del mezzo.</summary>
        public static Vector3 ShowroomLook;
        float m_showYaw, m_showPitch, m_showDist, m_showFuga;

        /// <summary>Metri liberi dietro la telecamera dell'officina, girata di tot gradi rispetto a dove dovrebbe stare.</summary>
        float ShowLibero(Vector3 look, float gradi, out Quaternion view)
        {
            view = Quaternion.Euler(m_showPitch, ShowroomTarget.eulerAngles.y + m_showYaw + gradi, 0f);
            NearestHit(look, 0.2f, view * Vector3.back, m_showDist, ShowroomTarget.root, out float libero);
            // il punto guardato può già toccare la facciata (la coda dell'auto contro l'officina) e il lancio non la sente:
            // se dal centro dell'auto la telecamera non si vede, quel lato è chiuso
            Vector3 centro = ShowroomTarget.position + Vector3.up * 0.7f, versoCam = look + view * Vector3.back * libero - centro;
            if (NearestHit(centro, 0.05f, versoCam.normalized, versoCam.magnitude, ShowroomTarget.root, out _)) return 0f;
            return libero;
        }
        Vector3 m_showLook;
        bool m_showing;

        /// <summary>Quanto si sentono rinculo e scossa: 1 = normale, 0 = spenti (per chi soffre i movimenti della visuale).</summary>
        static float ForzaScossa => Opzioni.Scossa;
        // Rinculo e scossa sono scostamenti sommati alla fine, mai scritti in m_yaw/m_pitch: così non lottano col mouse
        // e tornano a zero da soli. s_rinculo è la spinta ancora da smaltire, m_rinc quella che si vede (la insegue).
        static Vector2 s_rinculo;
        static float s_trauma;
        Vector2 m_rinc;
        float m_scossaT;
        const float RinculoMax = 5f, ScossaGradi = 2f;

        /// <summary>Un colpo sparato dal giocatore: alza la visuale di tot gradi e la scuote (0..1). Nelle scene animate no.</summary>
        public static void Colpo(float gradi, float scossa)
        {
            if (PlayerController.CutsceneActive || ShowroomTarget != null) return;
            // x = verso l'alto, y = di lato (a caso, poco); i colpi si sommano fino a un tetto
            s_rinculo.x = Mathf.Min(s_rinculo.x + gradi, RinculoMax);
            s_rinculo.y = Mathf.Clamp(s_rinculo.y + gradi * Random.Range(-0.35f, 0.35f), -RinculoMax * 0.4f, RinculoMax * 0.4f);
            // la raffica non deve arrivare a scuotere più di un colpo e mezzo
            s_trauma = Mathf.Max(s_trauma, Mathf.Min(Mathf.Min(1f, scossa * 1.5f), s_trauma + scossa));
        }

        /// <summary>Rotazione in più dovuta a rinculo e scossa in questo fotogramma (identità quando tutto è fermo).</summary>
        Quaternion Scostamento()
        {
            // tempo vero: la scossa si spegne anche se un giorno il gioco rallenterà il tempo
            float dt = Time.unscaledDeltaTime;
            s_rinculo *= Mathf.Exp(-8f * dt);                                    // la spinta si esaurisce...
            m_rinc = Vector2.Lerp(m_rinc, s_rinculo, 1f - Mathf.Exp(-45f * dt));   // ...e la visuale la segue senza scatto
            s_trauma = Mathf.Max(0f, s_trauma - 3f * dt);
            if (s_trauma <= 0f && m_rinc.sqrMagnitude < 0.0001f)
            {
                m_rinc = Vector2.zero; s_rinculo = Vector2.zero;
                return Quaternion.identity;
            }
            // scossa = trauma al quadrato; seni a ritmi diversi invece di numeri a caso, che farebbero "neve"
            float s = s_trauma * s_trauma * ScossaGradi;
            m_scossaT += dt * 34f;
            float su = -m_rinc.x + s * Mathf.Sin(m_scossaT * 1.7f);
            float lato = m_rinc.y + s * Mathf.Sin(m_scossaT * 2.3f + 1.3f);
            float rollio = s * 0.6f * Mathf.Sin(m_scossaT * 1.1f + 2.1f);
            return Quaternion.Euler(su * ForzaScossa, lato * ForzaScossa, rollio * ForzaScossa);
        }

        void LateUpdate()
        {
            if (m_cam == null) m_cam = GetComponent<Camera>();
            // calcolato sempre, anche in officina o in una scena: così lì si spegne e non riparte all'uscita
            Quaternion scostamento = Scostamento();
            if (PlayerController.Seduto) return;
            if (PlayerController.UiOpen)
            {
                // un menu libera il mouse; chiuso il menu, la visuale se lo riprende se era sua
                if (!m_menu) m_miaPrima = Cursor.lockState == CursorLockMode.Locked;
                m_menu = true;
                Cursor.lockState = CursorLockMode.None;
                Cursor.visible = true;
            }
            else
            {
                if (m_menu && m_miaPrima)
                {
                    Cursor.lockState = CursorLockMode.Locked;
                    SwallowClick = Input.GetMouseButton(0);     // il clic che ha chiuso il menu non deve sparare
                }
                m_menu = false;
                if (Tocco.Attivo) { }      // sul telefono non c'è un mouse da catturare: la visuale la gira il dito
                else if (Input.GetMouseButtonDown(0) && Cursor.lockState != CursorLockMode.Locked)
                {
                    Cursor.lockState = CursorLockMode.Locked;
                    SwallowClick = true;
                }
                // col pad non c'è un clic che blocchi il mouse: lo fa il primo tocco di levetta o grilletto
                if (!Tocco.Attivo && Comandi.PadInUso && Cursor.lockState != CursorLockMode.Locked) Cursor.lockState = CursorLockMode.Locked;
                Cursor.visible = CursorLockMode.Locked != Cursor.lockState;
            }

            var ped = Ped.Instance;
            if (ped == null) return;
            if (PlayerController.CutsceneActive || ShowroomTarget != null) Nascondi(ped, false);
            if (PlayerController.CutsceneActive) return;
            if (ShowroomTarget != null)
            {
                if (!m_showing)
                {
                    m_showing = true; m_showFuga = 0f;
                    m_showYaw = ShowroomYaw; m_showPitch = ShowroomPitch; m_showDist = ShowroomDist; m_showLook = ShowroomLook;
                }
                float k = 1f - Mathf.Exp(-4.5f * Time.unscaledDeltaTime);
                m_showYaw = Mathf.LerpAngle(m_showYaw, ShowroomYaw, k);
                m_showPitch = Mathf.Lerp(m_showPitch, ShowroomPitch, k);
                m_showDist = Mathf.Lerp(m_showDist, ShowroomDist, k);
                m_showLook = Vector3.Lerp(m_showLook, ShowroomLook, k);
                Vector3 look = ShowroomTarget.TransformPoint(m_showLook);
                // muro vicino (l'officina è a 4 m): invece di schiacciare la telecamera dentro l'auto, la si gira dal lato libero
                float d = ShowLibero(look, m_showFuga, out Quaternion view);
                if (d < m_showDist * 0.7f)
                {
                    float scelta = m_showFuga;
                    for (int a = 30; a <= 180; a += 30)
                    {
                        float piu = ShowLibero(look, a, out _), meno = ShowLibero(look, -a, out _);
                        if (piu > d) { d = piu; scelta = a; }
                        if (meno > d) { d = meno; scelta = -a; }
                        if (d >= m_showDist * 0.7f) break;
                    }
                    m_showFuga = scelta;
                    d = ShowLibero(look, m_showFuga, out view);
                }
                d = Mathf.Max(1.2f, d);
                transform.SetPositionAndRotation(look + view * Vector3.back * d, view);
                if (m_cam != null) m_cam.fieldOfView = Mathf.Lerp(m_cam.fieldOfView, 52f, k);
                m_hasPivot = false;   // all'uscita la telecamera riparte da dietro l'auto, senza strappi
                return;
            }
            m_showing = false;
            if (s_gira.HasValue) { m_yaw = s_gira.Value; m_pitch = 13f; m_hasPivot = false; s_gira = null; }
            var car = ped.CurrentVehicle;
            var boat = ped.CurrentBoat;
            var jet = ped.CurrentPlane;
            bool inCraft = ped.IsInCraft;
            Transform target = car != null ? car.transform : boat != null ? boat.transform : jet != null ? jet.transform : ped.transform;

            if (inCraft && !PlayerController.UiOpen && !PlayerController.RuotaAperta && Comandi.Giu(KeyCode.V))
                m_carCamMode = (m_carCamMode + 1) % 3;

            // la ruota si prende levetta, clic e B: chiusa quella, tornano alla visuale solo dopo che si sono lasciati
            if (PlayerController.RuotaAperta)
            {
                m_levaFerma = Time.unscaledTime + 0.4f;
                m_retroFermo = true;
                SwallowClick = Input.GetMouseButton(0);
            }
            else if (PlayerController.TelefonoAperto) m_retroFermo = true;      // B torna indietro sul telefono, non guarda dietro
            else if (!Comandi.Tasto(KeyCode.C)) m_retroFermo = false;

            if (!PlayerController.UiOpen && !PlayerController.RuotaAperta && (Tocco.Attivo || Cursor.lockState == CursorLockMode.Locked))
            {
                float mx = Input.GetAxis("Mouse X") * Opzioni.Mouse, my = Input.GetAxis("Mouse Y") * Opzioni.Mouse;
                // col tocco il dito che trascina, in gradi: al posto del mouse, che lì è un dito qualunque
                if (Tocco.Attivo) { Vector2 dito = Tocco.Sguardo * (Opzioni.Mouse / sensitivity); mx = dito.x; my = dito.y; }
                if (Mathf.Abs(mx) + Mathf.Abs(my) > 0.01f) m_lastMouse = Time.time;
                // levetta destra: gradi al secondo, non dipende dai fotogrammi
                Vector2 leva = Comandi.Visuale;
                if (leva.sqrMagnitude <= 0.04f) m_levaFerma = 0f;
                else if (Time.unscaledTime >= m_levaFerma) { m_lastMouse = Time.time; leva *= Opzioni.Levetta * Time.unscaledDeltaTime / sensitivity; mx += leva.x * 150f; my += leva.y * 95f; }
                m_yaw += mx * sensitivity;
                m_pitch = Mathf.Clamp(m_pitch - my * sensitivity * Opzioni.Verticale, -25f, 68f);
            }

            float craftSpeed = car != null ? car.Speed : boat != null ? boat.Speed : jet != null ? jet.Speed : 0f;
            bool lookBack = inCraft && !PlayerController.UiOpen && !m_retroFermo && Comandi.Tasto(KeyCode.C);
            if (craftSpeed < -3.5f) m_reverseTimer += Time.deltaTime;
            else m_reverseTimer = 0f;

            // In auto/barca la telecamera rientra pronta dietro al mezzo (senza scattare di 180° per brevi manovre!)
            // mentre si mira dal finestrino la telecamera non rientra dietro all'auto
            bool driveByAim = car != null && !PlayerController.UiOpen && !PlayerController.TelefonoAperto && Comandi.MiraDalMezzo && Weapons.CanDriveBy(ped.Weapon);
            if (inCraft && !driveByAim && Time.time - m_lastMouse > 0.85f && (Mathf.Abs(craftSpeed) > 0.8f || m_reverseTimer > 1.6f))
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
                // in volo la telecamera segue il muso, restando un po' sopra la coda
                if (jet != null && !jet.ATerra)
                {
                    // in picchiata tutto quanto: così il mirino del cannone resta 9 gradi sopra il centro, mai coperto dalla coda
                    float giu = Mathf.DeltaAngle(0f, target.eulerAngles.x);
                    targetPitch = Mathf.Clamp(9f + (giu > 0f ? giu : giu * 0.75f), -22f, 68f);
                }
                m_pitch = Mathf.Lerp(m_pitch, targetPitch, Time.deltaTime * (jet != null ? 6f : 3.5f));
            }

            // zoom di mira solo con armi da fuoco, mai da morto
            bool aiming = !inCraft && !ped.IsSwimming && !ped.IsDead && !PlayerController.UiOpen
                && Comandi.Mira && !PlayerController.TelefonoAperto && Weapons.IsFirearm(ped.Weapon);
            float activeYaw = lookBack ? m_yaw + 180f : m_yaw;
            Quaternion rot = Quaternion.Euler(m_pitch, activeYaw, 0);

            float carHeight = car != null ? Mathf.Clamp(car.BodySize.y * 0.85f + 0.55f, 1.45f, 3.1f) : 1.8f;
            m_altoAPiedi = Mathf.MoveTowards(m_altoAPiedi, ped.Basso ? 0.9f : 1.58f, 3.4f * Time.deltaTime);
            Vector3 desiredPivot = target.position + Vector3.up * (boat != null ? 2.1f : jet != null ? 2.6f : (car != null ? carHeight : m_altoAPiedi));
            if (aiming)
            {
                // spalla destra, ma senza entrare nel muro accanto
                Vector3 side = rot * Vector3.right;
                float off = 0.45f;
                if (NearestHit(desiredPivot, 0.2f, side, off, target.root, out float hd)) off = Mathf.Max(0f, hd - 0.05f);
                desiredPivot += side * off;
            }
            if (!m_hasPivot || Vector3.SqrMagnitude(desiredPivot - m_smoothPivot) > 64f)
            {
                m_smoothPivot = desiredPivot;
                m_hasPivot = true;
            }
            else
            {
                // Smorza leggermente le micro-vibrazioni delle sospensioni sul basolato senza creare ritardo
                float damp = jet != null ? 45f : inCraft ? 18f : 28f;    // a 400 km/h resterebbe indietro di metri
                m_smoothPivot = Vector3.Lerp(m_smoothPivot, desiredPivot, 1f - Mathf.Exp(-damp * Time.deltaTime));
            }

            // Distanza proporzionata alla lunghezza reale del mezzo (Vespa ravvicinata, bus ampio) + tasto V
            float dist;
            float modeMult = m_carCamMode == 1 ? 0.78f : (m_carCamMode == 2 ? 1.25f : 1.0f);
            if (boat != null) dist = 10.5f * modeMult;
            else if (jet != null) dist = (15f + Mathf.Clamp(craftSpeed * 0.03f, 0f, 3f)) * modeMult;
            else if (car != null)
            {
                float baseDist = Mathf.Clamp(car.BodySize.z * 1.32f + 1.15f, 4.8f, 13.5f);
                dist = baseDist * modeMult + Mathf.Clamp(Mathf.Abs(craftSpeed) * 0.035f, 0f, 1.2f);
            }
            else dist = aiming ? 2.6f : distanceOnFoot;

            // FOV dinamico in velocità (sensazione di scatto da GTA!)
            if (m_cam != null)
            {
                float targetFov = car != null ? Mathf.Lerp(60f, 72f, Mathf.Clamp01((Mathf.Abs(craftSpeed) - 10f) / 38f))
                    : jet != null ? Mathf.Lerp(60f, 74f, Mathf.Clamp01(craftSpeed / 125f)) : (aiming ? 50f : 60f);
                m_cam.fieldOfView = Mathf.Lerp(m_cam.fieldOfView, targetFov, Time.deltaTime * 5f);
                // L'immagine comincia dove è ancora larga meno della sfera libera dai muri: se no accanto a un muro un angolo ci entra e si vede attraverso.
                // Dipende da schermo e campo visivo (16:9 a 60 gradi: 22 cm); i 2 cm di margine sono per rinculo e scossa
                m_cam.nearClipPlane = Mathf.Min(0.3f, (Libera - 0.02f) / (Mathf.Tan(m_cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * m_cam.aspect));
            }

            Vector3 back = rot * Vector3.back;
            // si avvicina di colpo davanti a un muro (mai attraverso), si allontana con calma
            if (m_dist < 0f) m_dist = dist;
            else m_dist = Mathf.Lerp(m_dist, dist, 1f - Mathf.Exp(-5f * Time.deltaTime));
            if (NearestHit(m_smoothPivot, Libera, back, m_dist, target.root, out float wall))
                m_dist = Mathf.Max(0.1f, wall);   // prima il minimo era 0,8 m: con le spalle al muro la telecamera ci finiva dentro
            // troppo vicina per inquadrarlo: il personaggio sparisce invece di riempire lo schermo visto da dentro
            Nascondi(ped, !inCraft && m_dist < 0.45f);
            Vector3 pos = m_smoothPivot + back * m_dist;
            // nuotando o in barca la telecamera non va sott'acqua
            if (ped.IsSwimming || boat != null)
                pos.y = Mathf.Max(pos.y, (boat == null && Salento.World.Laghi.Pelo(ped.transform.position, out float lago) ? lago : Boat.WaterY) + 0.4f);
            // rinculo, scossa e sbornia per ultimi: girano solo lo sguardo, la posizione (e il controllo dei muri) resta quella
            transform.SetPositionAndRotation(pos, rot * scostamento * Sbornia.Dondola);
        }

        void Nascondi(Ped ped, bool si)
        {
            if (si == m_nascosto) return;
            m_nascosto = si;
            foreach (var r in ped.GetComponentsInChildren<Renderer>()) r.forceRenderingOff = si;
        }

        /// <summary>Primo ostacolo lungo dir che non sia il giocatore o il suo mezzo (SphereCast si fermerebbe su di loro).</summary>
        static bool NearestHit(Vector3 from, float radius, Vector3 dir, float maxDist, Transform ignoreRoot, out float dist)
        {
            dist = maxDist;
            bool found = false;
            int n = Physics.SphereCastNonAlloc(from, radius, dir, s_hits, maxDist, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++)
            {
                var root = s_hits[i].collider.transform.root;
                if (root == ignoreRoot || s_hits[i].collider.GetComponentInParent<Ped>() != null) continue;
                if (s_hits[i].distance <= 0f) continue;   // già dentro all'inizio del lancio
                if (s_hits[i].distance < dist) { dist = s_hits[i].distance; found = true; }
            }
            return found;
        }
    }
}
