using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Interfaccia della storia: nome del paese quando ci entri, obiettivo corrente, sottotitoli
    /// (in dialetto con traduzione), messaggi grandi, soldi, timer e diario delle missioni (tasto J).
    /// Usa IMGUI (semplice, niente prefab).
    /// </summary>
    public class MissionHUD : MonoBehaviour
    {
        public KeyCode journalKey = KeyCode.J;

        DialogueLine m_line;
        float m_lineUntil;
        string m_bigTitle, m_bigSub;
        float m_bigUntil;
        string m_areaName, m_areaDialect;
        float m_areaUntil;
        string m_lastTownId;
        string m_vehicleName;
        float m_vehicleUntil;
        GameObject m_lastVehicle;
        bool m_journal;
        int m_journalTab; // 0 = Storia & Missioni, 1 = Attività & Salento

        GUIStyle m_title, m_sub, m_objective, m_subtitle, m_subtitleIt, m_small, m_area, m_areaSmall;
        GUIStyle m_moneyStyle, m_hudRightStyle, m_timerStyle, m_speedStyle, m_tipStyle;

        void Start()
        {
            TryHook();
        }

        bool m_hooked;
        void TryHook()
        {
            var mm = MissionManager.Instance;
            if (m_hooked || mm == null) return;
            mm.onBigMessage += (t, s) => { m_bigTitle = t; m_bigSub = s; m_bigUntil = Time.time + 4.5f; };
            mm.onDialogue += l =>
            {
                m_line = l;
                float d = l.duration > 0 ? l.duration : Mathf.Clamp(2f + l.text.Length * 0.055f, 2.5f, 9f);
                m_lineUntil = Time.time + d;
            };
            mm.onDialogueEnd += () => m_lineUntil = Mathf.Min(m_lineUntil, Time.time + 0.5f);
            m_hooked = true;
        }

        void Update()
        {
            TryHook();
            bool actOpen = SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen;
            if (!actOpen && Input.GetKeyDown(journalKey)) m_journal = !m_journal;
            if (m_journal && (Input.GetKeyDown(KeyCode.Escape) || (Ped.Instance != null && Ped.Instance.IsDead))) m_journal = false;
            PlayerController.UiOpen = m_journal || actOpen;

            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (world == null || !world.IsBuilt || ped == null) return;
            // nome del veicolo o della barca quando ci sali
            var veh = ped.CurrentVehicle != null ? ped.CurrentVehicle.gameObject
                    : (ped.CurrentBoat != null ? ped.CurrentBoat.gameObject : null);
            if (veh != m_lastVehicle)
            {
                m_lastVehicle = veh;
                if (veh != null)
                {
                    m_vehicleName = ped.CurrentVehicle != null
                        ? VehicleCatalog.GetName(ped.CurrentVehicle.Model)
                        : ped.CurrentBoat.DisplayName;
                    m_vehicleUntil = m_vehicleName != null ? Time.time + 3.5f : 0f;
                }
            }

            var town = world.GetNearestTown(ped.transform.position, out float dist);
            string id = town != null && dist < town.radius + 40f ? town.id : null;
            if (id != m_lastTownId)
            {
                m_lastTownId = id;
                if (town != null && id != null)
                {
                    m_areaName = town.name;
                    m_areaDialect = town.dialectName != town.name ? town.dialectName : null;
                    m_areaUntil = Time.time + 4f;
                }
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
            m_small = Mk(16, FontStyle.Normal, Color.white, TextAnchor.UpperLeft);
            m_area = Mk(40, FontStyle.BoldAndItalic, new Color(0.95f, 0.9f, 0.75f), TextAnchor.LowerRight);
            m_areaSmall = Mk(22, FontStyle.Italic, new Color(0.95f, 0.9f, 0.75f), TextAnchor.UpperRight);
            m_moneyStyle = Mk(26, FontStyle.Bold, Color.white, TextAnchor.UpperRight);
            m_hudRightStyle = Mk(16, FontStyle.Normal, Color.white, TextAnchor.UpperRight);
            m_timerStyle = Mk(24, FontStyle.Bold, Color.white, TextAnchor.UpperRight);
            m_speedStyle = Mk(18, FontStyle.Normal, Color.white, TextAnchor.LowerRight);
            m_tipStyle = Mk(15, FontStyle.Normal, Color.white, TextAnchor.UpperCenter);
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

            // soldi
            Shadow(new Rect(W - 260, 12, 240, 30), $"<b>€ {mm.Save.money:N0}</b>", m_moneyStyle);
            // vita e arma
            var me = Ped.Instance;
            if (me != null)
                Shadow(new Rect(W - 380, 44, 360, 26), $"Vita {Mathf.CeilToInt(me.Health)}/{Mathf.CeilToInt(me.MaxHealth)}   ·   {Weapons.Get(me.Weapon).name}", m_hudRightStyle);

            // timer (sotto la riga vita/arma)
            if (mm.TimeLeft >= 0)
            {
                int t = Mathf.CeilToInt(mm.TimeLeft);
                string col = t <= 15 ? "#ff6666" : "#ffd24d";
                Shadow(new Rect(W - 260, 72, 240, 30), $"<color={col}><b>{t / 60}:{t % 60:00}</b></color>", m_timerStyle);
            }

            // nome del paese
            if (Time.time < m_areaUntil && m_areaName != null)
            {
                Shadow(new Rect(W - 620, H - 190, 580, 60), m_areaName, m_area);
                if (m_areaDialect != null)
                    Shadow(new Rect(W - 620, H - 128, 580, 30), m_areaDialect, m_areaSmall);
            }

            // nome del veicolo
            if (Time.time < m_vehicleUntil && m_vehicleName != null)
                Shadow(new Rect(W - 620, H - 250, 580, 50), m_vehicleName, m_areaSmall);

            // tachimetro compatto, stato veicolo e badge Officina Don Mimmo quando sei alla guida
            if (me != null && me.CurrentVehicle != null)
            {
                var car = me.CurrentVehicle;
                int kmh = Mathf.RoundToInt(Mathf.Abs(car.Speed) * 3.6f);
                int hpPct = Mathf.RoundToInt(car.Health / Mathf.Max(1f, car.MaxHealth) * 100f);
                string hpCol = hpPct >= 65 ? "#7CFC00" : hpPct >= 35 ? "#ffd24d" : "#ff6666";
                string tags = "";
                if (car.TurboLevel > 0) tags += $" <color=#ffd24d>[T{car.TurboLevel}]</color>";
                if (car.HandlingLevel > 0) tags += " <color=#7fd4ff>[Assetto]</color>";
                if (car.ArmorLevel > 0) tags += " <color=#b8ff9e>[Rinf.]</color>";
                Shadow(new Rect(W - 360, H - 78, 340, 52),
                    $"<b><size=28>{kmh}</size> km/h</b>  ·  Stato <color={hpCol}><b>{hpPct}%</b></color>{tags}", m_speedStyle);
            }
            else if (me != null && me.CurrentBoat != null)
            {
                var boat = me.CurrentBoat;
                int kn = Mathf.RoundToInt(Mathf.Abs(boat.Speed) * 1.94384f);
                Shadow(new Rect(W - 360, H - 78, 340, 52),
                    $"<b><size=28>{kn}</size> nodi</b>  ·  <color=#7fd4ff>{boat.DisplayName}</color>", m_speedStyle);
            }
            else if (me != null && !me.IsDead && !PlayerController.UiOpen)
            {
                // Prompt contestuale leggero vicino a auto o barche
                bool shown = false;
                for (int i = 0; i < Boat.All.Count; i++)
                {
                    var b = Boat.All[i];
                    if (b != null && Vector3.Distance(b.transform.position, me.transform.position) < 6.5f)
                    {
                        Shadow(new Rect(W / 2f - 180, H - 156, 360, 28),
                            $"<color=#7fd4ff><b>[F]</b></color> Sali su {b.DisplayName}", m_objective);
                        shown = true;
                        break;
                    }
                }
                if (!shown && !me.IsSwimming)
                {
                    Car nearCar = null;
                    float bestD = 4.6f;
                    for (int i = 0; i < Car.All.Count; i++)
                    {
                        var c = Car.All[i];
                        if (c == null || c.IsWrecked) continue;
                        float d = Vector3.Distance(c.transform.position, me.transform.position);
                        if (d < bestD) { bestD = d; nearCar = c; }
                    }
                    if (nearCar != null)
                    {
                        string cname = VehicleCatalog.GetName(nearCar.Model) ?? "veicolo";
                        Shadow(new Rect(W / 2f - 180, H - 156, 360, 28),
                            $"<color=#ffd24d><b>[F]</b></color> Sali su {cname}", m_objective);
                    }
                }
            }
            if (!string.IsNullOrEmpty(mm.CurrentObjective))
            {
                string txt = mm.CurrentObjective;
                var ped = Ped.Instance;
                if (mm.CurrentTarget.HasValue && ped != null && Camera.main != null)
                {
                    Vector3 to = mm.CurrentTarget.Value - ped.transform.position;
                    float d = new Vector2(to.x, to.z).magnitude;
                    Vector3 camF = Camera.main.transform.forward; camF.y = 0;
                    float ang = Vector3.SignedAngle(camF, new Vector3(to.x, 0, to.z), Vector3.up);
                    string arrow = Mathf.Abs(ang) < 30 ? "↑" : Mathf.Abs(ang) > 150 ? "↓" : ang > 0 ? "→" : "←";
                    txt += $"   <color=#9fd8ff>{arrow} {(d > 1000 ? (d / 1000f).ToString("0.0") + " km" : Mathf.RoundToInt(d) + " m")}</color>";
                }
                Shadow(new Rect(W * 0.15f, 14, W * 0.7f, 60), txt, m_objective);
            }

            // prompt di inizio missione
            if (mm.NearbyAvailableMission != null)
            {
                var m = mm.NearbyAvailableMission;
                Shadow(new Rect(W * 0.2f, H * 0.62f, W * 0.6f, 60),
                    $"<b>{m.giver}</b> — «{m.title}»\nPremi <b>{mm.startMissionKey}</b> per iniziare", m_objective);
            }

            // sottotitoli
            if (m_line != null && Time.time < m_lineUntil)
            {
                string who = string.IsNullOrEmpty(m_line.speaker) ? "" : $"<color=#ffd24d><b>{m_line.speaker}:</b></color> ";
                Shadow(new Rect(W * 0.1f, H - 170, W * 0.8f, 90), who + m_line.text, m_subtitle);
                if (!string.IsNullOrEmpty(m_line.it))
                    Shadow(new Rect(W * 0.1f, H - 78, W * 0.8f, 50), "(" + m_line.it + ")", m_subtitleIt);
            }

            // messaggio grande
            if (Time.time < m_bigUntil && !string.IsNullOrEmpty(m_bigTitle))
            {
                Shadow(new Rect(0, H * 0.3f, W, 70), m_bigTitle, m_title);
                if (!string.IsNullOrEmpty(m_bigSub))
                    Shadow(new Rect(0, H * 0.3f + 70, W, 40), m_bigSub, m_sub);
            }

            // mirino al centro schermo (solo a piedi, fuori dall'acqua, quando impugni un'arma da fuoco o tieni Click dx)
            if (me != null && !me.IsInVehicle && !me.IsInBoat && !me.IsSwimming && !me.IsDead && !PlayerController.UiOpen)
            {
                bool aiming = Input.GetMouseButton(1);
                if (aiming || Weapons.IsFirearm(me.Weapon))
                    DrawCrosshair(W * 0.5f, H * 0.5f, aiming);

                if (Cursor.lockState != CursorLockMode.Locked)
                {
                    Shadow(new Rect(W * 0.25f, H - 56, W * 0.5f, 24),
                        "<color=#ffd24d>Clicca nello schermo per bloccare il mouse · [Click dx] Mira · [Click sx] Spara / Colpisci</color>", m_tipStyle);
                }
            }

            if (m_journal) DrawJournal(mm, W, H);
            else
            {
                string bar = me != null && me.IsInBoat
                    ? $"[WASD] Naviga · [F] Sbarca · [R] Radio · [{journalKey}] Diario · [Tab] Mappa"
                    : me != null && me.IsSwimming
                    ? $"[WASD/Shift] Nuota · [F] Sali in barca · [{journalKey}] Diario · [Tab] Mappa"
                    : me != null && me.IsInVehicle
                    ? $"[WASD] Guida · [Spazio] Derapa · [H] Clacson · [F] Scendi · [E] Officina · [R] Radio · [{journalKey}] Diario · [Tab] Mappa"
                    : $"[Click sx] Spara/Pugno · [Click dx] Mira · [C] Accovaccia · [Q/1-6] Arma · [F] Auto/Barca · [Y] Missione · [E] Attività · [{journalKey}] Diario · [Tab] Mappa";
                GUI.Label(new Rect(10, H - 26, W - 20, 22), bar, m_small);
            }
        }

        static Texture2D s_px;

        static void DrawCrosshair(float cx, float cy, bool tight)
        {
            if (s_px == null)
            {
                s_px = new Texture2D(1, 1);
                s_px.SetPixel(0, 0, Color.white);
                s_px.Apply();
            }
            float gap = tight ? 4f : 8f;
            float len = tight ? 9f : 11f;
            bool hit = Time.time - Weapons.LastHitTime < 0.18f;
            Color col = hit ? (Weapons.LastHitKill ? new Color(1f, 0.22f, 0.22f) : new Color(1f, 0.85f, 0.2f)) : Color.white;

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
            var r = new Rect(W * 0.18f, H * 0.10f, W * 0.64f, H * 0.76f);
            GUI.Box(r, "");
            GUI.Box(r, "");
            GUILayout.BeginArea(new Rect(r.x + 16, r.y + 12, r.width - 32, r.height - 24));
            GUILayout.Label("<b>Diario — Storie della Terra d'Otranto</b>", m_objective);
            GUILayout.BeginHorizontal();
            if (GUILayout.Button(m_journalTab == 0 ? "▶ Storia & Missioni" : "Storia & Missioni", GUILayout.Height(28))) m_journalTab = 0;
            if (GUILayout.Button(m_journalTab == 1 ? "▶ Attività & Statistiche" : "Attività & Statistiche", GUILayout.Height(28))) m_journalTab = 1;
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
                    string state = mm.Save.IsCompleted(m.id) && !m.repeatable ? "<color=#7CFC00>✔</color>"
                        : mm.IsAvailable(m) ? "<color=#ffd24d>●</color>" : "<color=#888888>○</color>";
                    bool visible = mm.Save.IsCompleted(m.id) || mm.IsAvailable(m);
                    string again = m.repeatable ? " <color=#9fd8ff>(ripetibile)</color>" : "";
                    GUILayout.Label($"{state}  <b>{(visible ? m.title : "???")}</b>{again}" +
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
                GUILayout.Label($"  • Giocate in sala slot / virtualini: <b>{s.betsPlaced}</b>  (vinte: <b>{s.betsWon}</b>, bilancio: <b>{(s.totalBetProfit >= 0 ? "+" : "")}€ {s.totalBetProfit:N0}</b>)", m_small);
                GUILayout.Label($"  • Partite a Briscola al Bar: <b>{s.briscolaPlayed}</b>  (vinte: <b>{s.briscolaWon}</b>)", m_small);
                GUILayout.Label($"  • Elaborazione Officina Don Mimmo: <b>Motore Liv. {s.carTurboLevel}/3</b> · Assetto: <b>{(s.carHandlingLevel > 0 ? "Sportivo" : "Base")}</b> · Carrozzeria: <b>{(s.carArmorLevel > 0 ? "Rinforzata" : "Base")}</b>", m_small);
                GUILayout.Label($"  • Taglie del Maresciallo completate: <b>{s.bountiesCompleted}</b>", m_small);
                GUILayout.Label($"  • Pasticciotti mangiati: <b>{s.pasticciottiEaten}</b>", m_small);
                GUILayout.Label($"  • Tamburelli della Taranta trovati: <b><color=#ffd24d>{gotTamb} / {totTamb}</color></b>  (+€ 200 ciascuno, +€ 3.000 tutti)", m_small);

                GUILayout.Space(10);
                GUILayout.Label("<b>Guardaroba di Uccio</b> <color=#9fd8ff>(cambia vestito subito)</color>", m_small);
                GUILayout.BeginHorizontal();
                int col = 0;
                foreach (var (oid, olabel) in Salento.Core.Looks.UccioOutfits)
                {
                    bool active = (s.uccioOutfit ?? "uccio") == oid;
                    if (GUILayout.Button(active ? $"▶ {olabel}" : olabel, GUILayout.Height(26)))
                    {
                        if (Salento.Core.Looks.SetPlayerOutfit(oid))
                        {
                            s.uccioOutfit = oid;
                            s.Store();
                        }
                    }
                    col++;
                    if (col == 4) { GUILayout.EndHorizontal(); GUILayout.BeginHorizontal(); }
                }
                GUILayout.EndHorizontal();

                GUILayout.Space(10);
                GUILayout.Label("<b>Attività libere</b> <color=#d8a6ff>(colonne viola · premi E)</color>", m_small);
                if (acts != null)
                {
                    foreach (var spot in acts.Spots)
                    {
                        string kind = spot.type switch
                        {
                            SalentoActivities.ActivityType.Betting => "Sala Slot & Virtualini (Calcio virtuale, Slot, Apette)",
                            SalentoActivities.ActivityType.Food => "Cibo, Caffè in ghiaccio & Tavolo di Briscola",
                            SalentoActivities.ActivityType.Weapons => "Ferramenta / Armi & Giubbotto",
                            SalentoActivities.ActivityType.Bounty => "Bacheca Taglie del Maresciallo Greco",
                            _ => "Officina, Noleggio & Tuning Veicoli"
                        };
                        GUILayout.Label($"  • <b>[{spot.mapLetter}] {spot.title}</b> ({spot.town}) — <color=#cccccc>{kind}</color>", m_small);
                    }
                }

                GUILayout.Space(10);
                GUILayout.Label("<b>Comandi rapidi</b>", m_small);
                GUILayout.Label("  • <b>Y</b> avvia missione · <b>E</b> entra in attività · <b>F</b> sali/scendi veicolo · <b>R</b> cambia radio · <b>Tab</b> mappa grande · <b>Spazio</b> salta dialogo", m_small);
            }
            GUILayout.EndScrollView();
            GUILayout.BeginHorizontal();
            if (mm.ActiveMission != null && GUILayout.Button("Abbandona missione", GUILayout.Width(200))) mm.AbortMission();
            GUILayout.FlexibleSpace();
            if (GUILayout.Button("Chiudi", GUILayout.Width(120))) m_journal = false;
            GUILayout.EndHorizontal();
            GUILayout.EndArea();
        }
    }
}
