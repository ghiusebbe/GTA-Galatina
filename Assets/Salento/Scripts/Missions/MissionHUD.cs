using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Interfaccia della storia: nome del paese, obiettivo corrente, sottotitoli (dialetto + traduzione),
    /// feedback danno rosso, messaggi grandi, soldi, timer, mirino e diario delle missioni (tasto J).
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
        string m_bigTitle, m_bigSub;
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
        string m_vehicleName;
        float m_vehicleUntil;
        GameObject m_lastVehicle;
        float m_lastPlayerHp = -1f;
        float m_damageFlashUntil;
        bool m_journal;
        int m_journalTab; // 0 = Storia & Missioni, 1 = Attività & Salento

        GUIStyle m_title, m_sub, m_objective, m_subtitle, m_subtitleIt, m_small, m_barStyle, m_area, m_areaSmall;
        GUIStyle m_moneyStyle, m_hudRightStyle, m_timerStyle, m_speedStyle, m_tipStyle;

        void Awake() => Instance = this;

        void Start() => TryHook();

        void OnDestroy()
        {
            Unhook();
            if (Instance == this) Instance = null;
            IsShowingDialogue = false;
        }

        void OnBigMessage(string t, string s)
        {
            m_bigTitle = t;
            m_bigSub = s;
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
                    m_vehicleUntil = m_vehicleName != null ? Time.time + 3.5f : 0f;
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

        void InitStyles()
        {
            if (m_title != null) return;
            m_title = Mk(46, FontStyle.Bold, new Color(1f, 0.82f, 0.2f), TextAnchor.MiddleCenter);
            m_sub = Mk(24, FontStyle.Italic, Color.white, TextAnchor.MiddleCenter);
            m_objective = Mk(20, FontStyle.Bold, Color.white, TextAnchor.UpperCenter);
            m_subtitle = Mk(22, FontStyle.Normal, Color.white, TextAnchor.LowerCenter);
            m_subtitleIt = Mk(16, FontStyle.Italic, new Color(0.85f, 0.85f, 0.85f), TextAnchor.UpperCenter);
            m_small = Mk(15, FontStyle.Normal, Color.white, TextAnchor.UpperLeft);
            m_barStyle = Mk(13, FontStyle.Normal, new Color(0.94f, 0.94f, 0.94f), TextAnchor.MiddleLeft);
            m_barStyle.wordWrap = false;
            m_area = Mk(40, FontStyle.BoldAndItalic, new Color(0.95f, 0.9f, 0.75f), TextAnchor.LowerRight);
            m_areaSmall = Mk(22, FontStyle.Italic, new Color(0.95f, 0.9f, 0.75f), TextAnchor.UpperRight);
            m_moneyStyle = Mk(26, FontStyle.Bold, Color.white, TextAnchor.UpperRight);
            m_hudRightStyle = Mk(16, FontStyle.Normal, Color.white, TextAnchor.UpperRight);
            m_timerStyle = Mk(24, FontStyle.Bold, Color.white, TextAnchor.UpperRight);
            m_speedStyle = Mk(18, FontStyle.Normal, Color.white, TextAnchor.LowerRight);
            m_tipStyle = Mk(14, FontStyle.Normal, Color.white, TextAnchor.UpperCenter);
        }

        static GUIStyle Mk(int size, FontStyle fs, Color c, TextAnchor a)
        {
            var s = new GUIStyle(GUI.skin.label) { fontSize = size, fontStyle = fs, alignment = a, wordWrap = true, richText = true };
            s.normal.textColor = c;
            return s;
        }

        static void Shadow(Rect r, string text, GUIStyle style)
        {
            var c = style.normal.textColor;
            style.normal.textColor = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), text, style);
            style.normal.textColor = c;
            GUI.Label(r, text, style);
        }

        void OnGUI()
        {
            var mm = MissionManager.Instance;
            var world = SalentoWorld.Instance;
            if (mm == null || world == null || !world.IsBuilt) return;
            InitStyles();
            float W = Screen.width, H = Screen.height;
            float u = Mathf.Clamp(H / 720f, 1f, 1.8f);   // l'HUD alla GTA cresce con lo schermo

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
                if (m_line != null && Time.time < m_lineUntil) DrawSubtitle(W, H);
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

            // Schermata "FUORI GIOCO" leggera durante i secondi prima del ricovero
            if (me != null && me.IsDead)
            {
                EnsurePixel();
                GUI.color = new Color(0.18f, 0.02f, 0.02f, 0.42f);
                GUI.DrawTexture(new Rect(0, 0, W, H), s_px);
                GUI.color = Color.white;
                Shadow(new Rect(0, H * 0.36f, W, 68), "<color=#ff5555><b>FUORI GIOCO</b></color>", m_title);
                Shadow(new Rect(0, H * 0.36f + 68, W, 38), "Ti stanno portando al pronto soccorso...", m_sub);
            }

            // Arma, ora, vita e soldi: il blocco in alto a destra alla GTA
            DrawStato(mm, me, W, u);

            // Timer
            if (mm.TimeLeft >= 0)
            {
                int t = Mathf.CeilToInt(mm.TimeLeft);
                string col = t <= 15 ? "#ff6666" : "#ffd24d";
                Shadow(new Rect(W - 260, WantedSystem.HudSotto, 240, 30), $"<color={col}><b>{t / 60}:{t % 60:00}</b></color>", m_timerStyle);
            }

            // Nome del paese
            if (Time.time < m_areaUntil && m_areaName != null)
            {
                Shadow(new Rect(W - 620, H - 190, 580, 60), m_areaName, m_area);
                if (m_areaDialect != null)
                    Shadow(new Rect(W - 620, H - 128, 580, 30), m_areaDialect, m_areaSmall);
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

            // Nome del veicolo
            if (Time.time < m_vehicleUntil && m_vehicleName != null)
                Shadow(new Rect(W - 620, H - 250, 580, 50), m_vehicleName, m_areaSmall);

            // Tachimetro / stato veicolo / prompt [F] (allineato alla logica di salita reale e mai sovrapposto ai sottotitoli!)
            bool dialogueActive = m_line != null && Time.time < m_lineUntil;
            if (FollowCamera.ShowroomTarget != null) { }   // in officina niente tachimetro
            else if (me != null && me.CurrentVehicle != null)
            {
                var car = me.CurrentVehicle;
                int kmh = Mathf.RoundToInt(Mathf.Abs(car.Speed) * 3.6f);
                int hpPct = Mathf.RoundToInt(car.Health / Mathf.Max(1f, car.MaxHealth) * 100f);
                string hpCol = hpPct >= 65 ? "#7CFC00" : hpPct >= 35 ? "#ffd24d" : "#ff6666";
                string tags = "";
                if (car.TurboLevel > 0) tags += $" <color=#ffd24d>[T{car.TurboLevel}]</color>";
                if (car.HandlingLevel > 0) tags += " <color=#7fd4ff>[Assetto]</color>";
                if (car.ArmorLevel > 0) tags += " <color=#b8ff9e>[Rinf.]</color>";
                // velocità piccola e barretta dello stato del mezzo
                float x1 = W - 16f * u, bw = 110f * u;
                m_speedStyle.fontSize = Mathf.RoundToInt(15f * u);
                Shadow(new Rect(x1 - 300f, H - 78f * u, 300f, 36f * u), $"<b><size={Mathf.RoundToInt(26f * u)}>{kmh}</size></b> km/h", m_speedStyle);
                ColorUtility.TryParseHtmlString(hpPct >= 65 ? "#e6e6e6" : hpCol, out var colStato);
                Barretta(new Rect(x1 - bw, H - 38f * u, bw, 4f * u), hpPct / 100f, colStato);
                if (tags != "") Shadow(new Rect(x1 - bw - 330f, H - 38f * u - 16f, 320f, 26f), tags, m_speedStyle);
            }
            else if (me != null && me.CurrentBoat != null)
            {
                var boat = me.CurrentBoat;
                int kn = Mathf.RoundToInt(Mathf.Abs(boat.Speed) * 1.94384f);
                Shadow(new Rect(W - 360, H - 78, 340, 52),
                    $"<b><size=28>{kn}</size> nodi</b>  ·  <color=#7fd4ff>{boat.DisplayName}</color>", m_speedStyle);
            }
            else if (me != null && me.CurrentPlane != null) DisegnaVolo(me.CurrentPlane, W, H, u);
            else if (me != null && !me.IsDead && !PlayerController.UiOpen)
            {
                float promptY = dialogueActive ? H - 212 : H - 156;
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
                if (nearPlane != null && !me.IsSwimming && (nearCar == null || bestPlaneD <= bestCarD))
                    Shadow(new Rect(W / 2f - 190, promptY, 380, 28),
                        $"<color=#c8d890><b>[{Comandi.Nome(KeyCode.F)}]</b></color> Sali sul {nearPlane.DisplayName}", m_objective);
                else if (nearCar != null && (nearBoat == null || bestCarD <= bestBoatD))
                {
                    string cname = VehicleCatalog.GetName(nearCar.Model) ?? "veicolo";
                    Shadow(new Rect(W / 2f - 190, promptY, 380, 28),
                        $"<color=#ffd24d><b>[{Comandi.Nome(KeyCode.F)}]</b></color> Sali su {cname}", m_objective);
                }
                else if (nearBoat != null)
                {
                    Shadow(new Rect(W / 2f - 190, promptY, 380, 28),
                        $"<color=#7fd4ff><b>[{Comandi.Nome(KeyCode.F)}]</b></color> Sali su {nearBoat.DisplayName}", m_objective);
                }
            }

            // Obiettivo missione (in alto al centro)
            if (!string.IsNullOrEmpty(mm.CurrentObjective))
            {
                string txt = Comandi.Testo(mm.CurrentObjective);   // "premi {E}" col nome del tasto o del pulsante
                if (mm.CurrentTarget.HasValue && me != null && Camera.main != null)
                {
                    Vector3 to = mm.CurrentTarget.Value - me.transform.position;
                    float d = new Vector2(to.x, to.z).magnitude;
                    Vector3 camF = Camera.main.transform.forward; camF.y = 0;
                    float ang = Vector3.SignedAngle(camF, new Vector3(to.x, 0, to.z), Vector3.up);
                    string arrow = Mathf.Abs(ang) < 30 ? "↑" : Mathf.Abs(ang) > 150 ? "↓" : ang > 0 ? "→" : "←";
                    txt += $"   <color=#9fd8ff>{arrow} {(d > 1000 ? (d / 1000f).ToString("0.0") + " km" : Mathf.RoundToInt(d) + " m")}</color>";
                }
                Shadow(new Rect(W * 0.16f, 14, W * 0.68f, 60), txt, m_objective);
            }

            // Prompt di inizio missione
            if (mm.NearbyAvailableMission != null)
            {
                var m = mm.NearbyAvailableMission;
                Shadow(new Rect(W * 0.2f, H * 0.62f, W * 0.6f, 60),
                    $"<b>{m.giver}</b> — «{m.title}»\nPremi <b>{Comandi.Nome(mm.startMissionKey)}</b> per iniziare", m_objective);
            }

            // Sottotitoli
            if (dialogueActive) DrawSubtitle(W, H);

            // Messaggio grande
            if (Time.time < m_bigUntil && !string.IsNullOrEmpty(m_bigTitle))
            {
                Shadow(new Rect(0, H * 0.28f, W, 70), m_bigTitle, m_title);
                if (!string.IsNullOrEmpty(m_bigSub))
                    Shadow(new Rect(0, H * 0.28f + 70, W, 40), m_bigSub, m_sub);
            }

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
                {
                    Shadow(new Rect(W * 0.2f, H - 56, W * 0.6f, 24),
                        "<color=#ffd24d>Clicca nello schermo per bloccare il mouse · [Click dx] Mira · [Click sx] Spara / Colpisci</color>", m_tipStyle);
                }
            }

            if (m_journal) DrawJournal(mm, W, H);
            else if (!PlayerController.UiOpen)
            {
                string T(KeyCode k) => "[" + Comandi.Nome(k) + "]";
                string fine = $"{T(journalKey)} Diario · {T(KeyCode.Tab)} Mappa";
                string corri = T(KeyCode.LeftShift);
                string bar = me != null && me.IsInPlane
                    ? (Comandi.UsaPad ? $"{T(KeyCode.Mouse0)} Gas · {T(KeyCode.Mouse1)} Freno · {T(KeyCode.W)} Vira, tira a te per salire"
                                      : "[W] Gas · [S] Freno · [A][D] Vira · [↓] Sali · [↑] Scendi · [←][→] Rollio")
                      + $" · {T(KeyCode.Space)} Cannone · {T(KeyCode.V)} Camera · {T(KeyCode.F)} {(me.CurrentPlane.ATerra ? "Scendi" : "Paracadute")} · {T(KeyCode.R)} Radio · {fine}"
                    : me != null && me.IsInBoat
                    ? $"{T(KeyCode.W)} Naviga · {T(KeyCode.F)} Sbarca · {T(KeyCode.R)} Radio · {fine}"
                    : me != null && me.IsSwimming
                    ? $"{T(KeyCode.W)} Nuota · {corri} Veloce · {T(KeyCode.F)} Sali in barca · {fine}"
                    : me != null && me.IsInVehicle
                    ? (Comandi.UsaPad ? $"{T(KeyCode.Mouse0)} Gas · {T(KeyCode.Mouse1)} Freno" : $"{T(KeyCode.W)} Guida")
                      + $" · {T(KeyCode.Space)} Derapa · {T(KeyCode.V)} Camera · {T(KeyCode.C)} Retro · {T(KeyCode.H)} Clacson · {T(KeyCode.F)} Scendi · {T(KeyCode.R)} Radio · {fine}"
                    : $"{T(KeyCode.W)} Muovi · {corri} Corri · {T(KeyCode.Mouse0)} Spara/Pugno · {T(KeyCode.Mouse1)} Mira · {T(KeyCode.C)} Accovaccia · {T(KeyCode.Q)} Arma · {T(KeyCode.F)} Auto/Barca · {T(KeyCode.Y)} Missione"
                      + (Comandi.UsaPad ? "/Attività" : $" · {T(KeyCode.E)} Attività") + $" · {fine}";
                GUI.Label(new Rect(10, H - 26, W - 20, 24), bar, m_barStyle);
            }
        }

        // ------------------------------------------------------------------ HUD alla GTA: icona dell'arma, ora, vita, soldi
        // Icone: disegni CC0 preparati da Tools/icone_hud.py. Carattere: Passion One (OFL). Crediti in Resources/Salento/Hud/LEGGIMI.md
        GUIStyle m_gta;
        readonly Dictionary<int, Texture2D> m_icone = new Dictionary<int, Texture2D>();
        int m_armaVista = -1;
        float m_armaFino = -10f;

        /// <summary>Barretta sottile: fondo scuro trasparente e riempimento.</summary>
        public static void Barretta(Rect r, float quanto, Color colore)
        {
            EnsurePixel();
            GUI.color = new Color(0f, 0f, 0f, 0.55f);
            GUI.DrawTexture(r, s_px);
            GUI.color = colore;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width * Mathf.Clamp01(quanto), r.height), s_px);
            GUI.color = Color.white;
        }

        /// <summary>Testo col contorno nero sottile tutto attorno.</summary>
        void Contorno(Rect r, string testo, float corpo, Color colore, TextAnchor dove = TextAnchor.MiddleRight)
        {
            if (m_gta == null)
                m_gta = new GUIStyle(GUI.skin.label) { richText = false, wordWrap = false, clipping = TextClipping.Overflow,
                    font = Resources.Load<Font>("Salento/Hud/PassionOne-Bold") };
            m_gta.fontSize = Mathf.RoundToInt(corpo);
            m_gta.alignment = dove;
            float o = Mathf.Max(1f, corpo / 18f);
            m_gta.normal.textColor = Color.black;
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                    if (dx != 0 || dy != 0) GUI.Label(new Rect(r.x + dx * o, r.y + dy * o, r.width, r.height), testo, m_gta);
            m_gta.normal.textColor = colore;
            GUI.Label(r, testo, m_gta);
        }

        void DrawStato(MissionManager mm, Ped me, float W, float u)
        {
            EnsurePixel();
            float x1 = W - 22f * u, colW = 150f * u, x0 = x1 - colW, lato = 84f * u;
            if (me != null)
            {
                if (me.Weapon != m_armaVista) { if (m_armaVista >= 0) m_armaFino = Time.time + 2.5f; m_armaVista = me.Weapon; }
                if (!m_icone.TryGetValue(me.Weapon, out var icona))
                    m_icone[me.Weapon] = icona = Resources.Load<Texture2D>("Salento/Hud/arma_" + me.Weapon);
                var ri = new Rect(x0 - lato - 10f * u, 10f * u, lato, lato);
                if (icona != null)
                {
                    // le armi lunghe stanno di sbieco, come sulle icone di GTA
                    var m = GUI.matrix;
                    if (me.Weapon != 0 && me.Weapon != 346) GUIUtility.RotateAroundPivot(-28f, ri.center);
                    GUI.DrawTexture(ri, icona, ScaleMode.ScaleToFit, true);
                    GUI.matrix = m;
                }
                if (Time.time < m_armaFino)
                    Contorno(new Rect(ri.x - 60f * u, ri.yMax - 4f * u, lato + 120f * u, 20f * u), Weapons.Get(me.Weapon).name, 17f * u,
                        Color.white, TextAnchor.MiddleCenter);
            }

            float y = 8f * u;
            var cielo = SalentoAtmosphere.Instance;
            if (cielo != null) Contorno(new Rect(x0, y, colW, 30f * u), cielo.TimeFormatted, 30f * u, new Color(0.88f, 0.88f, 0.88f));
            y += 34f * u;
            if (me != null)
            {
                float vita = me.Health / Mathf.Max(1f, me.MaxHealth);
                // sotto un quarto la barra lampeggia
                bool spenta = vita < 0.25f && !me.IsDead && Mathf.FloorToInt(Time.unscaledTime * 4f) % 2 == 0;
                var rb = new Rect(x0, y, colW, 13f * u);
                GUI.color = Color.black;
                GUI.DrawTexture(rb, s_px);
                var dentro = new Rect(rb.x + 2f * u, rb.y + 2f * u, rb.width - 4f * u, rb.height - 4f * u);
                GUI.color = new Color(0.33f, 0.05f, 0.05f);
                GUI.DrawTexture(dentro, s_px);
                GUI.color = new Color(0.78f, 0.1f, 0.1f);
                if (!spenta) GUI.DrawTexture(new Rect(dentro.x, dentro.y, dentro.width * Mathf.Clamp01(vita), dentro.height), s_px);
                GUI.color = Color.white;
            }
            y += 16f * u;
            int soldi = mm.Save.money;
            Contorno(new Rect(x0 - 100f * u, y, colW + 100f * u, 36f * u), (soldi < 0 ? "-€" : "€") + Mathf.Abs(soldi).ToString("00000000"), 34f * u,
                soldi < 0 ? new Color(0.72f, 0.16f, 0.13f) : new Color(0.23f, 0.5f, 0.22f));
            WantedSystem.HudTop = y + 40f * u;
        }

        void DrawSubtitle(float W, float H)
        {
            string who = string.IsNullOrEmpty(m_line.speaker) ? ""
                : m_line.AlTelefono   // voce che arriva dal telefono o dalla radio: nome azzurro col simbolo, senza la parentesi
                ? $"<color=#8fd3ff><b>{(m_line.speaker.Contains("(alla radio)") ? "♫" : "☎")} {m_line.speaker.Replace(" (al telefono)", "").Replace(" (alla radio)", "")}:</b></color> "
                : $"<color=#ffd24d><b>{m_line.speaker}:</b></color> ";
            Shadow(new Rect(W * 0.1f, H - 172, W * 0.8f, 88), who + m_line.text, m_subtitle);
            if (!string.IsNullOrEmpty(m_line.it))
                Shadow(new Rect(W * 0.1f, H - 82, W * 0.8f, 48), "(" + m_line.it + ")", m_subtitleIt);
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
            float x1 = W - 16f * u;
            m_speedStyle.fontSize = Mathf.RoundToInt(15f * u);
            int grande = Mathf.RoundToInt(26f * u);
            Shadow(new Rect(x1 - 400f, H - 108f * u, 400f, 36f * u), $"quota <b><size={grande}>{Mathf.RoundToInt(jet.Altezza)}</size></b> m", m_speedStyle);
            Shadow(new Rect(x1 - 400f, H - 78f * u, 400f, 36f * u), $"<b><size={grande}>{Mathf.RoundToInt(Mathf.Abs(jet.Speed) * 3.6f)}</size></b> km/h", m_speedStyle);
            float bw = 110f * u;
            ColorUtility.TryParseHtmlString(jet.Health >= 55f ? "#e6e6e6" : jet.Health >= 25f ? "#ffb84d" : "#ff5a4a", out var stato);
            Barretta(new Rect(x1 - bw, H - 38f * u, bw, 4f * u), jet.Health / 100f, stato);

            string avviso = null;
            if (jet.Rientra) avviso = "<color=#ffb84d>Fuori dalla zona di volo: si rientra</color>";
            else if (jet.ATerra && jet.Speed > Aereo.VDecollo * 0.9f)
                avviso = $"<color=#c8d890><b>[{(Comandi.UsaPad ? "Levetta sx a te" : "↓")}]</b></color> Tira su!";
            else if (!jet.ATerra && jet.Speed < 50f && jet.Altezza > 4f) avviso = "<color=#ff5a4a><b>STALLO</b></color>: dai gas e abbassa il muso";
            if (avviso != null) Shadow(new Rect(W / 2f - 260f, H * 0.66f, 520f, 30f), avviso, m_objective);

            // il mirino sta dove arrivano i colpi, non al centro: la telecamera guarda il jet da sopra
            var cam = Camera.main;
            if (cam == null || PlayerController.UiOpen) return;
            Vector3 m = cam.WorldToScreenPoint(jet.Cannone.Mira);
            if (m.z > 1f) DrawCrosshair(m.x, H - m.y, jet.Cannone.Agganciato, jet.Cannone.Agganciato);
        }

        static void DrawCrosshair(float cx, float cy, bool tight, bool nemico = false)
        {
            EnsurePixel();
            float gap = tight ? 4f : 8f;
            float len = tight ? 9f : 11f;
            bool hit = Time.time - Weapons.LastHitTime < 0.18f;
            Color col = hit ? (Weapons.LastHitKill ? new Color(1f, 0.22f, 0.22f) : new Color(1f, 0.85f, 0.2f)) : nemico ? new Color(1f, 0.5f, 0.3f) : Color.white;

            void Bar(float x, float y, float w, float h)
            {
                GUI.color = new Color(0f, 0f, 0f, 0.75f);
                GUI.DrawTexture(new Rect(x - 1, y - 1, w + 2, h + 2), s_px);
                GUI.color = col;
                GUI.DrawTexture(new Rect(x, y, w, h), s_px);
            }

            Bar(cx - gap - len, cy - 1, len, 2);
            Bar(cx + gap,       cy - 1, len, 2);
            Bar(cx - 1, cy - gap - len, 2, len);
            Bar(cx - 1, cy + gap,       2, len);
            if (tight || hit) Bar(cx - 1, cy - 1, 2, 2);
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
