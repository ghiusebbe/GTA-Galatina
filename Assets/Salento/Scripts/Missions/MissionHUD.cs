using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Interfaccia della storia: nome del paese, obiettivo corrente, sottotitoli (dialetto + traduzione),
    /// feedback danno rosso, messaggi grandi, soldi, timer, mirino e diario delle missioni (tasto J). Come si disegna: <see cref="Hud"/>.
    /// Coordina in modo centralizzato PlayerController.UiOpen (Diario + Attività + Mappa Grande).
    /// </summary>
    public class MissionHUD : MonoBehaviour
    {
        public static MissionHUD Instance { get; private set; }
        public static bool IsShowingDialogue { get; private set; }

        public KeyCode journalKey = KeyCode.J;
        public bool IsJournalOpen => m_journal;

        MissionManager m_hookedManager;
        DialogueLine m_line;
        float m_lineUntil;
        string m_bigTitle, m_bigSub, m_bigSopra;
        float m_bigDa = -10f;
        float m_bigUntil;
        string m_areaName, m_areaDialect;
        float m_areaUntil;
        string m_lastTownId;
        // logo del paese/luogo alla prima visita (Resources/Salento/Loghi/<id>.png)
        Texture2D m_logo;
        float m_logoStart = -100f;
        const float LogoDuration = 5f;
        System.Collections.Generic.List<(string id, string name, Vector3 pos, float radius)> m_logoPois;
        float m_nextPoiCheck;
        string m_lastPoiId;
        string m_vehicleName, m_vehicleExtra;
        float m_vehicleUntil;
        GameObject m_lastVehicle;
        float m_lastPlayerHp = -1f;
        float m_damageFlashUntil;
        bool m_journal;
        int m_journalTab; // 0 = Storia & Missioni, 1 = Attività & Salento

        GUIStyle m_objective, m_small;      // solo per il diario

        void Awake() => Instance = this;

        void Start() => TryHook();

        void OnDestroy()
        {
            Unhook();
            if (Instance == this) Instance = null;
            IsShowingDialogue = false;
        }

        void OnBigMessage(string t, string s, string sopra)
        {
            m_bigTitle = t;
            m_bigSub = s;
            m_bigSopra = sopra != t ? sopra : null;
            m_bigDa = Time.time;
            m_bigUntil = Time.time + 4.5f;
        }

        void OnDialogue(DialogueLine l)
        {
            m_line = l;
            float d = l != null ? l.Durata : 2.5f;
            m_lineUntil = Time.time + d;
        }

        void OnDialogueEnd()
        {
            m_lineUntil = Mathf.Min(m_lineUntil, Time.time + 0.35f);
        }

        void TryHook()
        {
            var mm = MissionManager.Instance;
            if (mm == m_hookedManager) return;
            Unhook();
            if (mm == null) return;
            mm.onBigMessage += OnBigMessage;
            mm.onDialogue += OnDialogue;
            mm.onDialogueEnd += OnDialogueEnd;
            m_hookedManager = mm;
        }

        void Unhook()
        {
            if (m_hookedManager == null) return;
            m_hookedManager.onBigMessage -= OnBigMessage;
            m_hookedManager.onDialogue -= OnDialogue;
            m_hookedManager.onDialogueEnd -= OnDialogueEnd;
            m_hookedManager = null;
        }

        void Update()
        {
            TryHook();
            var ped = Ped.Instance;
            bool actOpen = (SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen) || SalaBet.Aperto;
            bool mapOpen = SalentoMinimap.Instance != null && SalentoMinimap.Instance.IsBigMapOpen;

            if (ped != null && ped.IsDead) m_journal = false;
            if (!actOpen && !mapOpen && (ped == null || !ped.IsDead) && Comandi.Giu(journalKey))
                m_journal = !m_journal;
            if (m_journal && Comandi.Giu(KeyCode.Escape))
                m_journal = false;

            PlayerController.UiOpen = m_journal || actOpen || mapOpen;
            IsShowingDialogue = m_line != null && Time.time < m_lineUntil;

            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt || ped == null) return;

            // Flash rosso quando Uccio subisce danni
            if (m_lastPlayerHp >= 0f && ped.Health < m_lastPlayerHp - 0.5f)
                m_damageFlashUntil = Time.time + 0.42f;
            m_lastPlayerHp = ped.Health;

            // Nome del veicolo o della barca quando ci sali
            var veh = ped.CurrentVehicle != null ? ped.CurrentVehicle.gameObject
                    : ped.CurrentBoat != null ? ped.CurrentBoat.gameObject : ped.CurrentPlane != null ? ped.CurrentPlane.gameObject : null;
            if (veh != m_lastVehicle)
            {
                m_lastVehicle = veh;
                if (veh != null)
                {
                    m_vehicleName = ped.CurrentVehicle != null
                        ? VehicleCatalog.GetName(ped.CurrentVehicle.Model)
                        : ped.CurrentBoat != null ? ped.CurrentBoat.DisplayName : ped.CurrentPlane.DisplayName;
                    var car = ped.CurrentVehicle;
                    m_vehicleExtra = car == null ? null : Unisci(car.TurboLevel > 0 ? "Motore " + car.TurboLevel : null,
                        car.HandlingLevel > 0 ? "Assetto sportivo" : null, car.ArmorLevel > 0 ? "Rinforzata" : null);
                    m_vehicleUntil = m_vehicleName != null ? Time.time + 4f : 0f;
                }
            }

            var town = world.GetNearestTown(ped.transform.position, out _);
            string id = town != null && world.FuoriPaese(town, ped.transform.position) < 40f ? town.id : null;
            Salento.Geo.FrazioneData frazione = null;
            if (id != null && town.frazioni != null && town.frazioni.Count > 0)
            {
                Vector3 dalCentro = ped.transform.position - world.GetTownCenter(id);
                frazione = town.Frazione(new Vector2(dalCentro.x, dalCentro.z));
                id = frazione.id;
            }
            if (id != m_lastTownId)
            {
                m_lastTownId = id;
                if (town != null && id != null)
                {
                    m_areaName = frazione != null ? frazione.name : town.name;
                    m_areaDialect = frazione != null ? frazione.dialectName : town.dialectName;
                    if (m_areaDialect == m_areaName) m_areaDialect = null;
                    m_areaUntil = Time.time + 4f;
                    TryShowFirstVisitLogo(id);
                }
            }

            // luoghi fuori dai paesi con un logo proprio (es. Porto Selvaggio)
            if (Time.time >= m_nextPoiCheck)
            {
                m_nextPoiCheck = Time.time + 0.5f;
                if (m_logoPois == null) BuildLogoPois(world);
                string near = null;
                Vector3 pp = ped.transform.position;
                for (int i = 0; i < m_logoPois.Count; i++)
                {
                    var lp = m_logoPois[i];
                    float dx = pp.x - lp.pos.x, dz = pp.z - lp.pos.z;
                    if (dx * dx + dz * dz < lp.radius * lp.radius) { near = lp.id; break; }
                }
                if (near != m_lastPoiId)
                {
                    m_lastPoiId = near;
                    if (near != null) TryShowFirstVisitLogo(near);
                }
            }
        }

        static Texture2D LoadLogo(string id) => Resources.Load<Texture2D>("Salento/Loghi/" + id);

        void TryShowFirstVisitLogo(string id)
        {
            var save = MissionManager.Instance != null ? MissionManager.Instance.Save : null;
            if (save == null || save.visitedPlaces.Contains(id)) return;
            var tex = LoadLogo(id);
            save.MarkVisited(id);
            if (tex == null) return;            // senza logo resta il solo nome scritto
            m_logo = tex;
            m_logoStart = Time.time;
            m_areaUntil = 0f;                   // il logo prende il posto del nome
        }

        void BuildLogoPois(SalentoWorld world)
        {
            m_logoPois = new System.Collections.Generic.List<(string, string, Vector3, float)>();
            var pois = world.Data != null ? world.Data.pois : null;
            if (pois == null) return;
            foreach (var poi in pois)
            {
                if (string.IsNullOrEmpty(poi.id) || !string.IsNullOrEmpty(poi.town)) continue;
                if (Resources.Load<Texture2D>("Salento/Loghi/" + poi.id) == null) continue;
                if (!world.TryGetPoi(poi.id, out var pos, out _)) continue;
                m_logoPois.Add((poi.id, poi.name, pos, Mathf.Max(poi.clearRadius, 20f) + 150f));
            }
        }

        /// <summary>Le parti che ci sono, con un punto in mezzo.</summary>
        static string Unisci(params string[] parti) => string.Join(" · ", System.Array.FindAll(parti, x => !string.IsNullOrEmpty(x)));

        void InitStyles()
        {
            if (m_objective != null) return;
            m_objective = Mk(20, FontStyle.Bold, Color.white, TextAnchor.UpperCenter);
            m_small = Mk(15, FontStyle.Normal, Color.white, TextAnchor.UpperLeft);
        }

        static GUIStyle Mk(int size, FontStyle fs, Color c, TextAnchor a)
        {
            var s = new GUIStyle(GUI.skin.label) { fontSize = size, fontStyle = fs, alignment = a, wordWrap = true, richText = true };
            s.normal.textColor = c;
            return s;
        }

        void OnGUI()
        {
            var mm = MissionManager.Instance;
            var world = SalentoWorld.Instance;
            if (mm == null || world == null || !world.IsBuilt) return;
            InitStyles();
            float W = Screen.width, H = Screen.height, u = Hud.U;

            if (LogoIniziale(W, H)) return;   // durante la schermata d'apertura niente HUD sotto

            var me = Ped.Instance;

            // bande nere da cinema durante le scene
            if (PlayerController.CutsceneActive)
            {
                EnsurePixel();
                GUI.color = Color.black;
                GUI.DrawTexture(new Rect(0, 0, W, H * 0.11f), s_px);
                GUI.DrawTexture(new Rect(0, H * 0.89f, W, H * 0.11f), s_px);
                GUI.color = Color.white;
                // come nei GTA: durante la scena solo bande e sottotitoli, niente soldi, vita, comandi
                if (m_line != null && Time.time < m_lineUntil) DrawSubtitle(W, H, 36f * u);
                return;
            }

            // Flash rosso quando il giocatore viene colpito (chiaro feedback di danno!)
            if (Time.time < m_damageFlashUntil)
            {
                EnsurePixel();
                float a = Mathf.Clamp01((m_damageFlashUntil - Time.time) / 0.42f) * 0.34f;
                GUI.color = new Color(0.92f, 0.08f, 0.06f, a);
                GUI.DrawTexture(new Rect(0, 0, W, H), s_px);
                GUI.color = Color.white;
            }

            // Velo rosso nei secondi prima del ricovero (la scritta la mette SalentoBootstrap)
            if (me != null && me.IsDead)
            {
                EnsurePixel();
                GUI.color = new Color(0.18f, 0.02f, 0.02f, 0.42f);
                GUI.DrawTexture(new Rect(0, 0, W, H), s_px);
                GUI.color = Color.white;
            }

            // Arma, ora, vita e soldi: il blocco in alto a destra alla GTA
            DrawStato(mm, me, W, u);

            bool vetrina = FollowCamera.ShowroomTarget != null;       // in officina niente tachimetro
            bool strumenti = me != null && me.IsInCraft && !vetrina;

            // Nome del mezzo appena si sale: sopra gli strumenti, dove non arrivano né i comandi né i sottotitoli
            float sopra = H - (!strumenti ? 50f : me.IsInPlane ? 225f : 335f) * u;
            if (Time.time < m_vehicleUntil && m_vehicleName != null && strumenti)
            {
                float a = Mathf.Clamp01((m_vehicleUntil - Time.time) / 0.5f), x = W - 48f * u;
                if (!string.IsNullOrEmpty(m_vehicleExtra)) { Hud.Riga(m_vehicleExtra, x, sopra, 24f * u, Con(Hud.Panna, a), 1f); sopra -= 34f * u; }
                Hud.Riga(m_vehicleName, x, sopra, 40f * u, Con(Hud.Rosso, a), 1f, Hud.Mano.Penna);
                sopra -= 62f * u;
            }

            // Nome del paese, in basso a destra (sopra tutto questo, se si è al volante)
            if (Time.time < m_areaUntil && m_areaName != null && !vetrina)
            {
                float a = Mathf.Clamp01((m_areaUntil - Time.time) / 0.5f), y = sopra;
                if (m_areaDialect != null)
                {
                    Hud.Riga(m_areaDialect, W - 58f * u, y + 6f * u, 42f * u, Con(Hud.Rosso, a), 1f, Hud.Mano.Penna);
                    y -= 45f * u;
                }
                Hud.Scritta(m_areaName, W - 48f * u, y, 74f * u, Con(Hud.Tufo, a), 1f);
            }

            // Logo del paese alla prima visita: in alto al centro, sopra il personaggio; entra in dissolvenza, poi svanisce
            float lt = Time.time - m_logoStart;
            if (m_logo != null && lt >= 0f && lt < LogoDuration)
            {
                float a = Mathf.Clamp01(lt / 0.5f) * Mathf.Clamp01((LogoDuration - lt) / 0.9f);
                float grow = Mathf.Lerp(0.9f, 1f, 1f - Mathf.Pow(1f - Mathf.Clamp01(lt / 0.6f), 3f));
                float lw = Mathf.Min(W * 0.5f, 760f);
                float lh = lw * m_logo.height / m_logo.width;
                float maxH = H * 0.2f;
                if (lh > maxH) { lw *= maxH / lh; lh = maxH; }
                lw *= grow; lh *= grow;
                float top = Mathf.Max(84f, H * 0.09f);   // sotto la riga dell'obiettivo
                var lr = new Rect((W - lw) * 0.5f, top + (maxH - lh) * 0.5f, lw, lh);
                GUI.color = new Color(1f, 1f, 1f, a);
                GUI.DrawTexture(lr, m_logo, ScaleMode.ScaleToFit, true);
                GUI.color = Color.white;
            }
            else if (m_logo != null && lt >= LogoDuration) m_logo = null;

            // Strumenti del mezzo, o invito a salire (allineato alla logica di salita reale e mai sovrapposto ai sottotitoli!)
            bool dialogueActive = m_line != null && Time.time < m_lineUntil;
            if (vetrina) { }
            else if (me != null && me.CurrentVehicle != null)
            {
                var car = me.CurrentVehicle;
                int kmh = Mathf.RoundToInt(Mathf.Abs(car.Speed) * 3.6f);
                float salute = car.Health / Mathf.Max(1f, car.MaxHealth);
                Hud.Quadrante("quadrante", kmh / 240f, kmh, "km/h", salute >= 0.65f ? 0 : salute >= 0.35f ? 1 : 2);
            }
            else if (me != null && me.CurrentBoat != null)
            {
                float nodi = Mathf.Abs(me.CurrentBoat.Speed) * 1.94384f;
                Hud.Quadrante("quadrante_nodi", nodi / 60f, Mathf.RoundToInt(nodi), "nodi", 0);
            }
            else if (me != null && me.CurrentPlane != null) DisegnaVolo(me.CurrentPlane, W, H, u);
            else if (me != null && !me.IsDead && !PlayerController.UiOpen)
            {
                float promptY = H - (dialogueActive ? 255f : 165f) * u;
                Car nearCar = null;
                float bestCarD = 5.0f;
                if (!me.IsSwimming)
                {
                    for (int i = 0; i < Car.All.Count; i++)
                    {
                        var c = Car.All[i];
                        if (c == null || c.IsWrecked) continue;
                        float d = Vector3.Distance(c.transform.position, me.transform.position);
                        if (d < bestCarD) { bestCarD = d; nearCar = c; }
                    }
                }
                Boat nearBoat = null;
                float bestBoatD = 6.5f;
                for (int i = 0; i < Boat.All.Count; i++)
                {
                    var b = Boat.All[i];
                    if (b == null) continue;
                    float d = Vector3.Distance(b.transform.position, me.transform.position);
                    if (d < bestBoatD) { bestBoatD = d; nearBoat = b; }
                }

                var nearPlane = PlayerController.NearestPlane(me.transform.position, PlayerController.PortataAereo, out float bestPlaneD);
                string sali = null;
                if (nearPlane != null && !me.IsSwimming && (nearCar == null || bestPlaneD <= bestCarD)) sali = "Sali sul " + nearPlane.DisplayName;
                else if (nearCar != null && (nearBoat == null || bestCarD <= bestBoatD)) sali = "Sali su " + (VehicleCatalog.GetName(nearCar.Model) ?? "veicolo");
                else if (nearBoat != null) sali = "Sali su " + nearBoat.DisplayName;
                if (sali != null) Hud.Invito(KeyCode.F, sali, W * 0.5f, promptY, 33f * u);
            }

            // Obiettivo missione (in alto al centro)
            if (!string.IsNullOrEmpty(mm.CurrentObjective) || mm.TimeLeft >= 0f)
            {
                float? distanza = null;
                float verso = 0f;
                if (mm.CurrentTarget.HasValue && me != null) (distanza, verso) = Rotta(me.transform.position, mm.CurrentTarget.Value);
                Hud.Obiettivo(Comandi.Testo(mm.CurrentObjective), distanza, verso, mm.TimeLeft);   // "premi {E}" col nome del tasto o del pulsante
            }

            // Prompt di inizio missione
            if (mm.NearbyAvailableMission != null)
            {
                var m = mm.NearbyAvailableMission;
                Hud.InvitoLuogo(m.title, Hud.Rosso, m.giver, mm.startMissionKey, "Comincia la missione");
            }

            // Sottotitoli
            if (dialogueActive) DrawSubtitle(W, H, 0f);

            // Messaggio grande
            if (Time.time < m_bigUntil && !string.IsNullOrEmpty(m_bigTitle))
                Hud.Titolo(m_bigTitle, m_bigSopra, m_bigSub, Hud.Tufo, H * 0.43f,
                    Mathf.Clamp01((Time.time - m_bigDa) / 0.25f) * Mathf.Clamp01((m_bigUntil - Time.time) / 0.5f));

            // Mirino e suggerimento blocco mouse (nascosto durante i sottotitoli così non si sovrappone!)
            // mirino anche in auto quando si mira dal finestrino (pistola o mitraglietta, tasto destro)
            if (me != null && me.IsInVehicle && !me.CurrentVehicle.ShowsDriver && !me.IsDead && !PlayerController.UiOpen
                && Input.GetMouseButton(1) && Weapons.CanDriveBy(me.Weapon))
                DrawCrosshair(W * 0.5f, H * 0.5f, true);
            if (me != null && !me.IsInCraft && !me.IsSwimming && !me.IsDead && !PlayerController.UiOpen)
            {
                bool aiming = Comandi.Mira && Weapons.IsFirearm(me.Weapon);
                if (aiming || Weapons.IsFirearm(me.Weapon))
                    DrawCrosshair(W * 0.5f, H * 0.5f, aiming);

                if (!dialogueActive && Cursor.lockState != CursorLockMode.Locked)
                    Hud.Riga("Clicca nello schermo per bloccare il mouse", W * 0.5f, H - 24f * u, 22f * u, Hud.Tufo, 0.5f);
            }

            if (m_journal) DrawJournal(mm, W, H);
            else if (!PlayerController.UiOpen && !dialogueActive && !vetrina) DisegnaComandi(me, W, H, u);
        }

        static Color Con(Color c, float alfa) { c.a *= alfa; return c; }

        /// <summary>Quanto è lontano un punto e da che parte sta rispetto alla visuale, in gradi.</summary>
        public static (float metri, float gradi) Rotta(Vector3 da, Vector3 a)
        {
            var v = new Vector3(a.x - da.x, 0f, a.z - da.z);
            var cam = Camera.main;
            if (cam == null) return (v.magnitude, 0f);
            Vector3 davanti = cam.transform.forward;
            davanti.y = 0f;
            return (v.magnitude, Vector3.SignedAngle(davanti, v, Vector3.up));
        }

        // ------------------------------------------------------------------ comandi in fondo allo schermo
        // Si vedono qualche secondo quando cambia che cosa si sta facendo (a piedi, in auto, in barca...): gli altri sono nel diario.
        readonly List<(string tasto, string testo, float x, int riga)> m_comandi = new List<(string, string, float, int)>();
        int m_comandiPer = -1, m_righeComandi;
        float m_comandiFino;

        void DisegnaComandi(Ped me, float W, float H, float u)
        {
            if (!Hud.Adesso || me == null || me.IsDead) return;
            int per = me.IsInPlane ? 0 : me.IsInBoat ? 1 : me.IsSwimming ? 2 : me.IsInVehicle ? 3 : 4;
            if (Comandi.UsaPad) per += 8;
            if (me.IsInPlane && !me.CurrentPlane.ATerra) per += 16;
            if (per != m_comandiPer)
            {
                m_comandiPer = per;
                m_comandiFino = Time.time + (me.IsInPlane ? 12f : 8f);
                PreparaComandi(me, W, u);
            }
            if (Time.time >= m_comandiFino) return;
            if (Time.time < m_areaUntil) m_comandiFino = Mathf.Max(m_comandiFino, m_areaUntil + 5f);   // prima il nome del paese, che sta lì accanto
            else
            {
                float a = Mathf.Clamp01((m_comandiFino - Time.time) / 0.6f);
                foreach (var (tasto, testo, x, riga) in m_comandi)
                {
                    float y = H - (30f + 42f * (m_righeComandi - 1 - riga)) * u;
                    float w = Hud.Tasto(tasto, W * 0.5f + x, y, 26f * u, a);
                    Hud.Riga(testo, W * 0.5f + x + w + 8f * u, y + 8f * u, 22f * u, Con(Color.white, a));
                }
            }
        }

        void PreparaComandi(Ped me, float W, float u)
        {
            m_comandi.Clear();
            void Voce(string tasto, string testo) => m_comandi.Add((tasto, testo, 0f, 0));
            void Tasto(KeyCode k, string testo) => Voce(Comandi.Nome(k), testo);
            bool pad = Comandi.UsaPad;
            if (me.IsInPlane)
            {
                Tasto(pad ? KeyCode.Mouse0 : KeyCode.W, "Gas");
                Tasto(pad ? KeyCode.Mouse1 : KeyCode.S, "Freno");
                if (pad) Tasto(KeyCode.W, "Vira, tira a te per salire");
                else { Voce("A D", "Vira"); Voce("Freccia giù", "Sali"); Voce("Freccia su", "Scendi"); Voce("Frecce ai lati", "Rollio"); }
                Tasto(KeyCode.Space, "Cannone");
                Tasto(KeyCode.V, "Camera");
                Tasto(KeyCode.F, me.CurrentPlane.ATerra ? "Scendi" : "Paracadute");
                Tasto(KeyCode.R, "Radio");
            }
            else if (me.IsInBoat) { Tasto(KeyCode.W, "Naviga"); Tasto(KeyCode.F, "Sbarca"); Tasto(KeyCode.R, "Radio"); }
            else if (me.IsSwimming) { Tasto(KeyCode.W, "Nuota"); Tasto(KeyCode.LeftShift, "Veloce"); Tasto(KeyCode.F, "Sali in barca"); }
            else if (me.IsInVehicle)
            {
                if (pad) { Tasto(KeyCode.Mouse0, "Gas"); Tasto(KeyCode.Mouse1, "Freno"); }
                else Tasto(KeyCode.W, "Guida");
                Tasto(KeyCode.Space, "Derapa");
                Tasto(KeyCode.V, "Camera");
                Tasto(KeyCode.C, "Retro");
                Tasto(KeyCode.H, "Clacson");
                Tasto(KeyCode.F, "Scendi");
                Tasto(KeyCode.R, "Radio");
            }
            else
            {
                Tasto(KeyCode.W, "Muovi");
                Tasto(KeyCode.LeftShift, "Corri");
                Tasto(KeyCode.Mouse0, "Colpisci");
                Tasto(KeyCode.Mouse1, "Mira");
                Tasto(KeyCode.C, "Accovaccia");
                Tasto(KeyCode.Q, "Arma");
                Tasto(KeyCode.F, "Auto e barche");
                Tasto(KeyCode.Y, pad ? "Missioni e attività" : "Missioni");
                if (!pad) Tasto(KeyCode.E, "Attività");
            }
            Tasto(journalKey, "Diario");
            Tasto(KeyCode.Tab, "Mappa");

            // in righe centrate e lunghe più o meno uguali, fra il radar e il quadrante
            float stacco = 26f * u, tutto = 0f, x = 0f;
            float Largo(int i) => Hud.LargaTasto(m_comandi[i].tasto, 26f * u) + 8f * u + Hud.LargaRiga(m_comandi[i].testo, 22f * u) + stacco;
            for (int i = 0; i < m_comandi.Count; i++) tutto += Largo(i);
            int righe = Mathf.CeilToInt(tutto / Mathf.Min(W - 800f * u, 1150f * u)), prima = 0, riga = 0;
            void Chiudi(int fino)
            {
                for (int i = prima; i < fino; i++) { var c = m_comandi[i]; c.x -= (x - stacco) * 0.5f; c.riga = riga; m_comandi[i] = c; }
                prima = fino; riga++; x = 0f;
            }
            for (int i = 0; i < m_comandi.Count; i++)
            {
                var c = m_comandi[i];
                float w = Largo(i);
                if (riga < righe - 1 && x + w * 0.5f > tutto / righe) Chiudi(i);
                c.x = x; m_comandi[i] = c;
                x += w;
            }
            Chiudi(m_comandi.Count);
            m_righeComandi = riga;
        }

        // ------------------------------------------------------------------ in alto a destra: arma, ora, vita, soldi (le stelle le mette WantedSystem)
        readonly Dictionary<int, Texture2D> m_icone = new Dictionary<int, Texture2D>();
        int m_armaVista = -1;
        float m_armaFino = -10f;
        float m_scia = 1f, m_sciaDa;                 // la vita appena persa, che cala piano
        int m_soldi, m_soldiPrima, m_soldiScritti = int.MinValue, m_guadagno;
        float m_soldiDa = -10f;                      // quando sono cambiati: il numero ci arriva girando
        bool m_soldiVisti;
        string m_soldiTesto, m_guadagnoTesto;

        void DrawStato(MissionManager mm, Ped me, float W, float u)
        {
            if (!Hud.Adesso) return;
            float x1 = W - 40f * u, larga = 268f * u, x0 = x1 - larga, y = 34f * u, piede = y + 138f * u;
            if (me != null)
            {
                if (me.Weapon != m_armaVista) { if (m_armaVista >= 0) m_armaFino = Time.time + 2.5f; m_armaVista = me.Weapon; }
                if (!m_icone.TryGetValue(me.Weapon, out var icona))
                    m_icone[me.Weapon] = icona = Resources.Load<Texture2D>("Salento/Hud/arma_" + me.Weapon);
                var ri = new Rect(x0 - 184f * u, y - 14f * u, 168f * u, 168f * u);
                if (icona != null) GUI.DrawTexture(ri, icona, ScaleMode.ScaleToFit, true);
                if (Time.time < m_armaFino)
                    Hud.Riga(Weapons.Get(me.Weapon).name, ri.center.x, ri.yMax + 20f * u, 24f * u, Con(Hud.Panna, Mathf.Clamp01((m_armaFino - Time.time) / 0.4f)), 0.5f);
            }

            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null) Hud.Scritta(cielo.TimeFormatted, x1, y + 38f * u, 38f * u, Hud.Panna, 1f);
            if (me != null)
            {
                float vita = Mathf.Clamp01(me.Health / Mathf.Max(1f, me.MaxHealth));
                if (vita >= m_scia) { m_scia = vita; m_sciaDa = Time.time + 0.5f; }
                else if (Time.time > m_sciaDa) m_scia = Mathf.MoveTowards(m_scia, vita, Time.deltaTime * 0.6f);
                // sotto un quarto la barra lampeggia
                bool spenta = vita < 0.25f && !me.IsDead && Mathf.FloorToInt(Time.unscaledTime * 4f) % 2 == 0;
                Hud.Barra(new Rect(x0, y + 54f * u, larga, 24f * u), spenta ? 0f : vita, m_scia, new Color32(204, 46, 34, 255), u);
            }

            int soldi = mm.Save.money;
            if (!m_soldiVisti) { m_soldiVisti = true; m_soldi = m_soldiPrima = soldi; }
            if (soldi != m_soldi)
            {
                // due incassi di fila si sommano
                m_guadagno = soldi - m_soldi + (Time.time - m_soldiDa < 3f ? m_guadagno : 0);
                m_guadagnoTesto = m_guadagno == 0 ? null : (m_guadagno > 0 ? "+" : "") + Hud.Euro(m_guadagno);
                m_soldiPrima = m_soldi; m_soldi = soldi; m_soldiDa = Time.time;
            }
            float da = Time.time - m_soldiDa;
            int scritti = Mathf.RoundToInt(Mathf.Lerp(m_soldiPrima, m_soldi, 1f - Mathf.Pow(1f - Mathf.Clamp01(da / 0.7f), 3f)));
            if (scritti != m_soldiScritti) { m_soldiScritti = scritti; m_soldiTesto = Hud.Euro(scritti); }
            Hud.Scritta(m_soldiTesto, x1, piede, 46f * u, scritti < 0 ? Hud.Rosso : Hud.Tufo, 1f);
            bool stelle = WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0;
            if (da < 3f) Hud.Scritta(m_guadagnoTesto, x1, piede + (stelle ? 98f : 44f) * u, 30f * u, Con(m_guadagno > 0 ? Hud.Verde : Hud.Rosso, Mathf.Clamp01((3f - da) / 0.5f)), 1f);
            WantedSystem.HudTop = piede;
        }

        DialogueLine m_rigaDi;
        float m_rigaU;
        string m_rigaTesto;

        /// <summary>Sottotitoli: chi parla e la battuta, sotto la traduzione. giu: di quanto scendono (nelle scene stanno nella banda nera).</summary>
        void DrawSubtitle(float W, float H, float giu)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U;
            if (m_rigaDi != m_line || m_rigaU != u)
            {
                m_rigaDi = m_line; m_rigaU = u;
                string chi = m_line.speaker, dove = "";
                if (m_line.AlTelefono)     // voce che arriva dal telefono o dalla radio: nome azzurro
                {
                    dove = chi.Contains("(alla radio)") ? " alla radio" : " al telefono";
                    chi = chi.Replace(" (al telefono)", "").Replace(" (alla radio)", "");
                }
                m_rigaTesto = string.IsNullOrEmpty(chi) ? m_line.text
                    : $"<size={Mathf.RoundToInt(30f * u)}><color={(dove != "" ? "#96cdff" : "#ffdb92")}>{chi}{dove}</color></size>  {m_line.text}";
            }
            float y = H - 60f * u + giu, larga = giu > 0f ? W * 0.66f : Mathf.Max(W * 0.5f, W - 780f * u);      // in gioco stanno fra il radar e il quadrante
            if (!string.IsNullOrEmpty(m_line.it)) y -= Hud.Paragrafo(m_line.it, W * 0.5f, y, larga, 28f * u, Hud.Panna, false, Hud.Mano.Corsivo) + 2f * u;
            Hud.Paragrafo(m_rigaTesto, W * 0.5f, y, larga, 36f * u, Color.white);
        }

        // ------------------------------------------------------------------ logo all'avvio
        // Schermata d'apertura alla GTA: una schermata di caricamento dipinta (o un fondo scuro) a tutto schermo, il logo "Salento Stories"
        // (Nano Banana, Tools/grafiche_ia) compare, resta e sfuma; poi il fondo si apre sul gioco.
        Texture2D m_logoAvvio, m_fondoLogo, m_dipinto;
        float m_logoDa = -1f;
        const float LogoEntra = 0.8f, LogoResta = 3.2f, LogoEsce = 0.8f, FondoEsce = 1.0f;

        /// <summary>Disegna la schermata d'apertura; vero finché è sullo schermo.</summary>
        bool LogoIniziale(float W, float H)
        {
            if (m_logoDa < 0f)
            {
                m_logoDa = Time.unscaledTime;
                m_logoAvvio = Resources.Load<Texture2D>("Salento/Hud/logo_salento_stories");
                // fondo: una delle schermate di caricamento dipinte (Hud/caricamento_1..3, prompt H22-H24), a caso;
                // se non ce n'è nessuna, il marrone scuro
                var dipinti = new System.Collections.Generic.List<Texture2D>();
                for (int i = 1; i <= 9; i++)
                {
                    var d = Resources.Load<Texture2D>("Salento/Hud/caricamento_" + i);
                    if (d != null) dipinti.Add(d);
                }
                m_dipinto = dipinti.Count > 0 ? dipinti[UnityEngine.Random.Range(0, dipinti.Count)] : null;
                m_fondoLogo = m_dipinto != null ? Velatura() : FondoScuro();
            }
            if (m_logoAvvio == null) return false;
            float t = Time.unscaledTime - m_logoDa;
            float fineLogo = LogoEntra + LogoResta + LogoEsce;
            if (t > fineLogo + FondoEsce) return false;

            // fondo: pieno finché c'è il logo, poi si apre sul gioco
            float af = t < fineLogo ? 1f : 1f - (t - fineLogo) / FondoEsce;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(af));
            if (m_dipinto != null)
            {
                // il dipinto riempie lo schermo (ritagliato, mai schiacciato) e si avvicina piano; sopra una
                // velatura scura ai bordi, così il logo al centro si stacca
                float zoom = 1.04f + 0.04f * Mathf.Clamp01(t / (fineLogo + FondoEsce));
                float k = Mathf.Max(W / m_dipinto.width, H / m_dipinto.height) * zoom;
                float dw = m_dipinto.width * k, dh = m_dipinto.height * k;
                GUI.DrawTexture(new Rect((W - dw) * 0.5f, (H - dh) * 0.5f, dw, dh), m_dipinto);
            }
            GUI.DrawTexture(new Rect(0, 0, W, H), m_fondoLogo);

            float al = t < LogoEntra ? t / LogoEntra : t < LogoEntra + LogoResta ? 1f : 1f - (t - LogoEntra - LogoResta) / LogoEsce;
            float sc = 0.96f + 0.04f * Mathf.Clamp01(t / fineLogo);               // si avvicina appena, piano
            float w = Mathf.Min(W * 0.5f, H * 0.95f, 900f) * sc, h = w * m_logoAvvio.height / m_logoAvvio.width;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(al));
            GUI.DrawTexture(new Rect((W - w) * 0.5f, (H - h) * 0.5f, w, h), m_logoAvvio);
            GUI.color = Color.white;
            return true;
        }

        /// <summary>Velatura sopra il dipinto: appena scura al centro (il logo si stacca), quasi nera ai bordi.</summary>
        static Texture2D Velatura()
        {
            const int N = 64;
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N - 0.5f, dy = (y + 0.5f) / N - 0.5f;
                    float d = Mathf.Clamp01(Mathf.Sqrt(dx * dx + dy * dy) * 1.6f);
                    tex.SetPixel(x, y, new Color(0.05f, 0.03f, 0.02f, 0.3f + 0.55f * d * d));
                }
            tex.Apply();
            return tex;
        }

        /// <summary>Fondo della schermata d'apertura: marrone notte al centro che scurisce verso i bordi.</summary>
        static Texture2D FondoScuro()
        {
            const int N = 64;
            var tex = new Texture2D(N, N, TextureFormat.RGB24, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var centro = new Color(0.19f, 0.11f, 0.07f);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N - 0.5f, dy = (y + 0.5f) / N - 0.5f;
                    float d = Mathf.Clamp01(Mathf.Sqrt(dx * dx + dy * dy) * 1.6f);
                    tex.SetPixel(x, y, Color.Lerp(centro, Color.black, d * d));
                }
            tex.Apply();
            return tex;
        }

        static Texture2D s_px;
        static void EnsurePixel()
        {
            if (s_px != null) return;
            s_px = new Texture2D(1, 1);
            s_px.SetPixel(0, 0, Color.white);
            s_px.Apply();
        }

        /// <summary>Velocità, quota e avvisi mentre si pilota un aereo.</summary>
        void DisegnaVolo(Aereo jet, float W, float H, float u)
        {
            if (Hud.Adesso)
            {
                float x = W - 40f * u, xu = x - 62f * u;
                Hud.Riga("quota", x - 230f * u, H - 146f * u, 24f * u, Hud.Tufo, 1f);
                Hud.Scritta(Hud.Numero(Mathf.Max(0, Mathf.RoundToInt(jet.Altezza))), xu, H - 146f * u, 46f * u, Hud.Panna, 1f);
                Hud.Riga("m", xu + 10f * u, H - 146f * u, 24f * u, Hud.Tufo);
                Hud.Scritta(Hud.Numero(Mathf.RoundToInt(Mathf.Abs(jet.Speed) * 3.6f)), xu, H - 82f * u, 46f * u, Hud.Panna, 1f);
                Hud.Riga("km/h", xu + 10f * u, H - 82f * u, 24f * u, Hud.Tufo);
                float sano = jet.Health / 100f;
                Hud.Barra(new Rect(x - 268f * u, H - 62f * u, 268f * u, 20f * u), sano, 0f, sano >= 0.55f ? new Color32(150, 140, 124, 255) : sano >= 0.25f ? new Color32(214, 150, 50, 255) : new Color32(204, 46, 34, 255), u);

                string avviso = null;
                var colore = Hud.Tufo;
                if (jet.Rientra) avviso = "Fuori dalla zona di volo: si rientra";
                else if (jet.ATerra && jet.Speed > Aereo.VDecollo * 0.9f) avviso = Comandi.UsaPad ? "Tira su! Levetta sinistra verso di te" : "Tira su! Freccia giù";
                else if (!jet.ATerra && jet.Speed < 50f && jet.Altezza > 4f) { avviso = "Stallo: dai gas e abbassa il muso"; colore = Hud.Rosso; }
                Hud.Riga(avviso, W * 0.5f, H * 0.68f, 34f * u, colore, 0.5f);
            }

            // il mirino sta dove arrivano i colpi, non al centro: la telecamera guarda il jet da sopra
            var cam = Camera.main;
            if (cam == null || PlayerController.UiOpen) return;
            Vector3 m = cam.WorldToScreenPoint(jet.Cannone.Mira);
            if (m.z > 1f) DrawCrosshair(m.x, H - m.y, jet.Cannone.Agganciato, jet.Cannone.Agganciato);
        }

        static void DrawCrosshair(float cx, float cy, bool tight, bool nemico = false)
        {
            if (!Hud.Adesso) return;
            EnsurePixel();
            float p = Mathf.Max(1f, Mathf.Round(1.4f * Hud.U));        // un "pixel" del mirino
            float gap = (tight ? 4f : 8f) * p, len = (tight ? 9f : 11f) * p;
            bool hit = Time.time - Weapons.LastHitTime < 0.18f;
            Color col = hit ? (Weapons.LastHitKill ? new Color(1f, 0.22f, 0.22f) : new Color(1f, 0.85f, 0.2f)) : nemico ? new Color(1f, 0.5f, 0.3f) : Color.white;

            void Bar(float x, float y, float w, float h)
            {
                GUI.color = new Color(0f, 0f, 0f, 0.75f);
                GUI.DrawTexture(new Rect(x - p, y - p, w + 2f * p, h + 2f * p), s_px);
                GUI.color = col;
                GUI.DrawTexture(new Rect(x, y, w, h), s_px);
            }

            Bar(cx - gap - len, cy - p, len, 2f * p);
            Bar(cx + gap,       cy - p, len, 2f * p);
            Bar(cx - p, cy - gap - len, 2f * p, len);
            Bar(cx - p, cy + gap,       2f * p, len);
            if (tight || hit) Bar(cx - p, cy - p, 2f * p, 2f * p);
            GUI.color = Color.white;
        }

        Vector2 m_scroll;

        void DrawJournal(MissionManager mm, float W, float H)
        {
            var r = new Rect(W * 0.18f, H * 0.10f, W * 0.64f, H * 0.78f);
            GUI.Box(r, "");
            GUI.Box(r, "");
            PadMenu.Inizio("diario");
            GUILayout.BeginArea(new Rect(r.x + 16, r.y + 12, r.width - 32, r.height - 24));
            GUILayout.Label("<b>Diario — Storie della Terra d'Otranto</b>", m_objective);
            GUILayout.BeginHorizontal();
            if (PadMenu.Pulsante(m_journalTab == 0 ? "▶ Storia & Missioni" : "Storia & Missioni", GUILayout.Height(28))) m_journalTab = 0;
            if (PadMenu.Pulsante(m_journalTab == 1 ? "▶ Attività & Statistiche" : "Attività & Statistiche", GUILayout.Height(28))) m_journalTab = 1;
            GUILayout.EndHorizontal();
            GUILayout.Space(6);

            m_scroll = GUILayout.BeginScrollView(m_scroll);
            if (m_journalTab == 0)
            {
                int lastChapter = -1;
                foreach (var m in mm.Missions)
                {
                    if (m.chapter != lastChapter)
                    {
                        lastChapter = m.chapter;
                        GUILayout.Space(8);
                        GUILayout.Label(m.IsSide ? "<b>Missioni secondarie</b> <color=#7CFC00>(colonne verdi)</color>" : $"<b>Capitolo {m.chapter}</b>", m_small);
                    }
                    bool isActive = mm.ActiveMission == m;
                    string state = isActive ? "<color=#7fd4ff>▶</color>"
                        : mm.Save.IsCompleted(m.id) && !m.repeatable ? "<color=#7CFC00>✔</color>"
                        : mm.IsAvailable(m) ? "<color=#ffd24d>●</color>" : "<color=#888888>○</color>";
                    bool visible = isActive || mm.Save.IsCompleted(m.id) || mm.IsAvailable(m);
                    string extra = isActive ? " <color=#7fd4ff>(IN CORSO)</color>"
                        : m.repeatable ? " <color=#9fd8ff>(ripetibile)</color>" : "";
                    string rew = visible && m.reward > 0 ? $" · <color=#7CFC00>€ {m.reward:N0}</color>" : "";
                    GUILayout.Label($"{state}  <b>{(visible ? m.title : "???")}</b>{extra}{rew}" +
                                    (visible ? $"  <i>{m.dialectTitle}</i>\n      {m.summary}" : ""), m_small);
                }
            }
            else
            {
                var s = mm.Save;
                var acts = SalentoActivities.Instance;
                int totTamb = acts != null ? acts.Collectibles.Count : 10;
                int gotTamb = s.collectibles != null ? s.collectibles.Count : 0;
                GUILayout.Label("<b>Statistiche nel Salento</b>", m_small);
                GUILayout.Label($"  • Sala Slot & Virtualini: <b>{s.betsPlaced}</b>  (vinte: <b>{s.betsWon}</b>, bilancio: <b>{(s.totalBetProfit >= 0 ? "+" : "")}€ {s.totalBetProfit:N0}</b>)", m_small);
                GUILayout.Label($"  • Briscola al Bar: <b>{s.briscolaPlayed}</b>  (vinte: <b>{s.briscolaWon}</b>, bilancio: <b>{(s.totalBriscolaProfit >= 0 ? "+" : "")}€ {s.totalBriscolaProfit:N0}</b>)", m_small);
                GUILayout.Label($"  • Elaborazione Officina Don Mimmo: <b>Motore Liv. {s.carTurboLevel}/3</b> · Assetto: <b>{(s.carHandlingLevel > 0 ? "Sportivo" : "Base")}</b> · Carrozzeria: <b>{(s.carArmorLevel > 0 ? "Rinforzata" : "Base")}</b>", m_small);
                GUILayout.Label($"  • Taglie del Maresciallo completate: <b>{s.bountiesCompleted}</b>", m_small);
                GUILayout.Label($"  • Pasticciotti mangiati: <b>{s.pasticciottiEaten}</b>", m_small);
                GUILayout.Label($"  • Tamburelli della Taranta: <b><color=#ffd24d>{gotTamb} / {totTamb}</color></b>  (+€ 200 ciascuno, +€ 3.000 tutti)", m_small);

                GUILayout.Space(10);
                GUILayout.Label(Looks.PlayerModel == 0 ? "<b>Guardaroba di Uccio</b> <color=#9fd8ff>(cambia vestito subito)</color>" : "<b>Guardaroba di Uccio</b> <color=#9fd8ff>(lo mette quando torni a giocare con lui)</color>", m_small);
                string curOutfit = string.IsNullOrEmpty(s.uccioOutfit) ? "uccio" : s.uccioOutfit;
                GUILayout.BeginHorizontal();
                int col = 0;
                foreach (var (oid, olabel) in Looks.UccioOutfits)
                {
                    bool active = curOutfit == oid;
                    if (PadMenu.Pulsante(active ? $"▶ {olabel}" : olabel, GUILayout.Height(26)))
                    {
                        if (Looks.SetPlayerOutfit(oid))
                        {
                            s.uccioOutfit = oid;
                            s.Store();
                            // Se Uccio è dentro un'auto chiusa, mantiene nascosto il corpo dentro l'abitacolo
                            var p = Ped.Instance;
                            if (p != null && p.IsInVehicle && !p.CurrentVehicle.ShowsDriver)
                                foreach (var ren in p.GetComponentsInChildren<Renderer>()) ren.enabled = false;
                        }
                    }
                    col++;
                    if (col % 4 == 0) { GUILayout.EndHorizontal(); GUILayout.BeginHorizontal(); }
                }
                GUILayout.EndHorizontal();

                if (acts != null && acts.Collectibles.Count > 0)
                {
                    GUILayout.Space(10);
                    GUILayout.Label("<b>Checklist Tamburelli della Taranta</b>", m_small);
                    for (int i = 0; i < acts.Collectibles.Count; i++)
                    {
                        var c = acts.Collectibles[i];
                        bool got = s.IsCollected(c.id);
                        string mark = got ? "<color=#7CFC00>✔</color>" : "<color=#888888>○</color>";
                        GUILayout.Label($"  {mark} {(got ? $"<b>{c.title}</b>" : c.title)}", m_small);
                    }
                }

                GUILayout.Space(10);
                GUILayout.Label($"<b>Attività libere</b> <color=#d8a6ff>(colonne viola · premi {Comandi.Nome(KeyCode.E)})</color>", m_small);
                if (acts != null)
                {
                    foreach (var spot in acts.Spots)
                    {
                        string kind = spot.type switch
                        {
                            SalentoActivities.ActivityType.Betting => "Sala Slot & Virtualini (Calcio virtuale, Slot, Apette)",
                            SalentoActivities.ActivityType.Food => spot.pesce ? "Ristorante di pesce sull'acqua" : "Cibo, Caffè in ghiaccio & Tavolo di Briscola",
                            SalentoActivities.ActivityType.Weapons => "Ferramenta / Armi & Giubbotto",
                            SalentoActivities.ActivityType.Bounty => "Bacheca Taglie del Maresciallo Greco",
                            SalentoActivities.ActivityType.Train => "In treno da un paese all'altro, pagando il biglietto",
                            _ => "Officina, Noleggio & Tuning Veicoli"
                        };
                        GUILayout.Label($"  • <b>{spot.title}</b> ({spot.town}) — <color=#cccccc>{kind}</color>", m_small);
                    }
                }

                GUILayout.Space(10);
                GUILayout.Label("<b>Comandi rapidi</b>", m_small);
                GUILayout.Label("  • <b>Y</b> avvia missione · <b>E</b> attività · <b>F</b> sali/scendi · <b>R</b> radio (in auto) · <b>Tab</b> mappa · <b>Invio/Spazio</b> salta dialogo", m_small);
            }
            GUILayout.EndScrollView();
            GUILayout.BeginHorizontal();
            if (mm.ActiveMission != null && PadMenu.Pulsante("Abbandona missione", GUILayout.Width(200)))
            {
                mm.AbortMission();
                m_journal = false;
            }
            GUILayout.FlexibleSpace();
            if (PadMenu.Pulsante("Chiudi", GUILayout.Width(120))) m_journal = false;
            GUILayout.EndHorizontal();
            GUILayout.EndArea();
            PadMenu.Fine();
        }
    }
}
