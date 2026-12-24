using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Officina "alla GTA": ci entri al volante, la telecamera gira attorno alla macchina e a sinistra c'è il menu
    /// a categorie (verniciatura, cerchi, alettoni, minigonne, cofano, tetto, fuoristrada, prestazioni).
    /// Scorrendo le voci il pezzo o il colore si vede subito sull'auto; si paga solo quando si conferma.
    /// La apre e la disegna SalentoActivities (tasto E in officina mentre si è in macchina).
    /// </summary>
    public sealed class OfficinaModShop
    {
        enum Kind { Repair, Paint, Wheels, Parts, Performance, Doors, Exit }

        sealed class Category
        {
            public string title;
            public Kind kind;
            public (string id, string label, int price)[] parts;
            public float yaw, pitch, dist;      // telecamera: yaw 0 = dietro l'auto, 180 = davanti
            public Vector3 look;                // punto guardato, in frazioni di larghezza, altezza e lunghezza
        }

        const int RepairCost = 40, PaintCost = 35, WheelCost = 25;
        static readonly int[] s_turboCost = { 250, 550, 950 };
        const int HandlingCost = 300, ArmorCost = 400;

        static readonly Category[] s_all =
        {
            new Category { title = "Riparazione", kind = Kind.Repair },
            new Category { title = "Verniciatura", kind = Kind.Paint, yaw = 215f, pitch = 15f, dist = 1.25f, look = new Vector3(0f, 0.45f, 0f) },
            new Category { title = "Cerchi", kind = Kind.Wheels, yaw = 105f, pitch = 5f, dist = 0.62f, look = new Vector3(-0.5f, 0.22f, 0.30f) },
            new Category
            {
                title = "Alettoni", kind = Kind.Parts, yaw = 28f, pitch = 17f, dist = 1.0f, look = new Vector3(0f, 0.6f, -0.3f),
                parts = new[] { (VehicleCustomizer.StockSpoiler, "Spoiler Lip", 60), (VehicleCustomizer.OptSpoiler, "Alettone GT", 180) }
            },
            new Category
            {
                title = "Minigonne", kind = Kind.Parts, yaw = 100f, pitch = 4f, dist = 0.95f, look = new Vector3(-0.5f, 0.2f, 0f),
                parts = new[] { (VehicleCustomizer.OptSkirts, "Minigonne sportive", 120) }
            },
            new Category
            {
                title = "Cofano", kind = Kind.Parts, yaw = 200f, pitch = 28f, dist = 0.95f, look = new Vector3(0f, 0.5f, 0.3f),
                parts = new[] { (VehicleCustomizer.OptScoop, "Presa d'aria", 150) }
            },
            new Category
            {
                title = "Tetto", kind = Kind.Parts, yaw = 215f, pitch = 32f, dist = 1.2f, look = new Vector3(0f, 0.7f, 0f),
                parts = new[] { ("Mod_BarreTetto", "Barre portatutto", 40), ("Mod_Bagagli", "Valigie per il mare", 60) }
            },
            new Category
            {
                title = "Fuoristrada", kind = Kind.Parts, yaw = 215f, pitch = 12f, dist = 1.25f, look = new Vector3(0f, 0.4f, 0f),
                parts = new[]
                {
                    ("Mod_Fascia", "Fasce paracolpi", 50), ("Mod_Bullbar", "Paracolpi davanti", 90),
                    ("Mod_RuotaScorta", "Ruota di scorta", 45), ("Mod_Modanatura", "Modanature", 20)
                }
            },
            new Category { title = "Prestazioni", kind = Kind.Performance, yaw = 180f, pitch = 13f, dist = 1.2f, look = new Vector3(0f, 0.45f, 0.2f) },
            new Category { title = "Sportelli", kind = Kind.Doors },
            new Category { title = "Esci dall'officina", kind = Kind.Exit },
        };

        // l'alettone GT prima del lip di serie: SetModule li rende esclusivi, e nel ripristino conta l'ordine
        static readonly string[] s_moduleIds =
        {
            VehicleCustomizer.OptSpoiler, VehicleCustomizer.StockSpoiler, VehicleCustomizer.OptSkirts, VehicleCustomizer.OptScoop,
            "Mod_BarreTetto", "Mod_Bagagli", "Mod_Fascia", "Mod_Bullbar", "Mod_RuotaScorta", "Mod_Modanatura"
        };

        readonly List<Category> m_cats = new List<Category>();
        readonly bool[] m_moduleOn = new bool[s_moduleIds.Length];
        Car m_car;
        SalentoSave m_save;
        string m_title = "";
        int m_cat = -1, m_rootSel, m_sel;
        Color m_paint, m_wheel;
        bool m_doorsOpen;
        float m_openedAt, m_orbit, m_userYaw;
        string m_msg;
        float m_msgUntil;
        GUIStyle m_titleStyle, m_row, m_rowRight, m_hint;
        Texture2D m_selTex;

        public bool Active => m_car != null;

        public void Open(string shopTitle, Car car, SalentoSave save)
        {
            if (car == null || save == null || car.IsWrecked) return;
            m_car = car;
            m_save = save;
            m_title = shopTitle ?? "Officina";
            m_cat = -1;
            m_rootSel = 0;
            m_sel = 0;
            m_doorsOpen = false;
            m_openedAt = Time.unscaledTime;
            m_orbit = 205f;
            m_userYaw = 0f;
            m_msg = null;

            // le elaborazioni già comprate valgono per ogni mezzo che porti in officina
            if (car.TurboLevel < save.carTurboLevel || car.ArmorLevel < save.carArmorLevel || car.HandlingLevel < save.carHandlingLevel)
            {
                ApplyTuning();
                Say("Don Mimmo: «Te l'aggiu rimontate tutte, le elaborazioni toe!»");
            }
            m_paint = car.CurrentPaint;
            m_wheel = car.CurrentWheelPaint;
            SnapshotModules();

            m_cats.Clear();
            foreach (var c in s_all)
            {
                if (c.kind == Kind.Parts && !HasAny(c)) continue;
                if (c.kind == Kind.Doors && !car.HasDoors) continue;
                m_cats.Add(c);
            }
            car.accelerator = car.steering = 0f;
            car.handBrake = true;
            SalentoAudio.PlayUi("ui_ok");
        }

        public void Close()
        {
            if (m_car != null)
            {
                RevertPreview();
                if (m_doorsOpen) m_car.SetDoorsOpen(false);
            }
            m_car = null;
            m_save = null;
            FollowCamera.ShowroomTarget = null;
        }

        bool HasAny(Category c)
        {
            foreach (var p in c.parts)
                if (m_car.HasVisualModule(p.id)) return true;
            return false;
        }

        void SnapshotModules()
        {
            for (int i = 0; i < s_moduleIds.Length; i++) m_moduleOn[i] = m_car.IsVisualModuleActive(s_moduleIds[i]);
        }

        void RestoreModules()
        {
            for (int i = 0; i < s_moduleIds.Length; i++)
                if (m_car.HasVisualModule(s_moduleIds[i])) m_car.SetVisualModule(s_moduleIds[i], m_moduleOn[i]);
        }

        void RevertPreview()
        {
            m_car.Paint(m_paint);
            m_car.PaintWheels(m_wheel);
            RestoreModules();
        }

        void ApplyTuning()
        {
            float ratio = Mathf.Clamp01(m_car.Health / Mathf.Max(1f, m_car.MaxHealth));
            m_car.ApplyTuning(m_save.carTurboLevel, m_save.carArmorLevel, m_save.carHandlingLevel);
            m_car.Health = Mathf.Clamp(m_car.MaxHealth * ratio, 1f, m_car.MaxHealth);   // niente riparazione gratis
            m_save.ApplySavedCarModules(m_car);
        }

        void Say(string msg)
        {
            m_msg = msg;
            m_msgUntil = Time.unscaledTime + 3.5f;
        }

        // ------------------------------------------------------------------ voci

        int RowCount()
        {
            if (m_cat < 0) return m_cats.Count;
            var c = m_cats[m_cat];
            switch (c.kind)
            {
                case Kind.Paint: return SalentoActivities.s_paints.Length;
                case Kind.Wheels: return SalentoActivities.s_wheelPaints.Length;
                case Kind.Parts: return c.parts.Length;
                case Kind.Performance: return 5;
                default: return 0;
            }
        }

        bool Damaged => m_car.Health < m_car.MaxHealth - 5f;

        void RowText(int i, out string label, out string right, out bool enabled)
        {
            enabled = true;
            right = "";
            if (m_cat < 0)
            {
                var c = m_cats[i];
                label = c.title;
                switch (c.kind)
                {
                    case Kind.Repair:
                        right = Damaged ? $"€ {RepairCost}" : "a posto";
                        enabled = Damaged;
                        break;
                    case Kind.Performance: right = $"motore {m_save.carTurboLevel}/3"; break;
                    case Kind.Doors: label = m_doorsOpen ? "Chiudi gli sportelli" : "Apri gli sportelli"; break;
                    case Kind.Exit: break;
                    default: right = "›"; break;
                }
                return;
            }
            var cat = m_cats[m_cat];
            switch (cat.kind)
            {
                case Kind.Paint:
                    label = SalentoActivities.s_paints[i].name;
                    right = m_save.carPaintIdx == i ? "tua" : $"€ {PaintCost}";
                    break;
                case Kind.Wheels:
                    label = SalentoActivities.s_wheelPaints[i].name;
                    right = m_save.carWheelIdx == i ? "tuoi" : $"€ {WheelCost}";
                    break;
                case Kind.Parts:
                {
                    var p = cat.parts[i];
                    label = p.label;
                    if (!m_car.HasVisualModule(p.id)) { right = "non per questo mezzo"; enabled = false; }
                    else right = ModuleOn(p.id) ? "montato · togli" : $"€ {p.price}";
                    break;
                }
                default:
                    if (i < 3)
                    {
                        label = $"Motore elaborato · Livello {i + 1}";
                        if (m_save.carTurboLevel > i) { right = "montato"; enabled = false; }
                        else if (m_save.carTurboLevel == i) right = $"€ {s_turboCost[i]}";
                        else { right = $"prima il livello {i}"; enabled = false; }
                    }
                    else if (i == 3)
                    {
                        label = "Assetto e freni sportivi";
                        if (m_save.carHandlingLevel > 0) { right = "montato"; enabled = false; }
                        else right = $"€ {HandlingCost}";
                    }
                    else
                    {
                        label = "Carrozzeria rinforzata";
                        if (m_save.carArmorLevel > 0) { right = "montata"; enabled = false; }
                        else right = $"€ {ArmorCost}";
                    }
                    break;
            }
        }

        bool ModuleOn(string id)
        {
            for (int i = 0; i < s_moduleIds.Length; i++)
                if (s_moduleIds[i] == id) return m_moduleOn[i];
            return false;
        }

        string Description()
        {
            if (m_cat < 0)
            {
                switch (m_cats[m_rootSel].kind)
                {
                    case Kind.Repair: return "Vetri nuovi, fari, paraurti e motore: come uscita dalla fabbrica.";
                    case Kind.Paint: return "Otto tinte salentine. La vedi addosso prima di pagare.";
                    case Kind.Wheels: return "La finitura dei cerchioni.";
                    case Kind.Performance: return "Motore, assetto e carrozzeria: valgono per tutti i mezzi che porti qui.";
                    case Kind.Doors: return "Per guardare gli interni.";
                    case Kind.Exit: return "Torni in strada con le modifiche pagate.";
                    default: return "Scorri i pezzi: quello evidenziato si vede subito sull'auto.";
                }
            }
            if (m_cats[m_cat].kind != Kind.Performance) return "Invio per comprare, Esc per tornare indietro senza cambiare niente.";
            if (m_sel < 3) return "+18% di coppia e +16% di velocità massima a ogni livello.";
            return m_sel == 3 ? "+25% di tenuta in curva, baricentro basso, +30% di frenata." : "Regge quasi il doppio e sente il 35% in meno gli urti.";
        }

        // ------------------------------------------------------------------ comandi

        /// <summary>Da chiamare in Update finché Active: tastiera e telecamera. Si chiude da sola se l'auto non c'è più.</summary>
        public void Tick()
        {
            var ped = Ped.Instance;
            if (m_car == null || m_car.IsWrecked || ped == null || ped.IsDead || ped.CurrentVehicle != m_car)
            {
                Close();
                return;
            }
            int n = RowCount();
            int sel = m_cat < 0 ? m_rootSel : m_sel;
            int old = sel;
            if (Salento.Core.Comandi.Giu(KeyCode.UpArrow) || Salento.Core.Comandi.Giu(KeyCode.W)) sel = (sel + n - 1) % n;
            if (Salento.Core.Comandi.Giu(KeyCode.DownArrow) || Salento.Core.Comandi.Giu(KeyCode.S)) sel = (sel + 1) % n;
            if (sel != old) Highlight(sel);

            bool ready = Time.unscaledTime > m_openedAt + 0.25f;   // il tasto che ha aperto il menu non deve anche comprare
            if (ready && (Salento.Core.Comandi.Giu(KeyCode.Return) || Salento.Core.Comandi.Giu(KeyCode.KeypadEnter) || Salento.Core.Comandi.Giu(KeyCode.Space)))
                Confirm();
            else if (ready && (Salento.Core.Comandi.Giu(KeyCode.Escape) || Salento.Core.Comandi.Giu(KeyCode.Backspace)))
                Back();
            if (m_car == null) return;

            if (Input.GetMouseButton(1)) m_userYaw += Input.GetAxis("Mouse X") * 4f;
            UpdateCamera();
        }

        void Highlight(int sel)
        {
            if (m_cat < 0) m_rootSel = sel;
            else
            {
                m_sel = sel;
                Preview();
            }
            m_userYaw = 0f;
            SalentoAudio.PlayUi("hit");
        }

        void Preview()
        {
            var c = m_cats[m_cat];
            switch (c.kind)
            {
                case Kind.Paint: m_car.Paint(SalentoActivities.s_paints[m_sel].color); break;
                case Kind.Wheels: m_car.PaintWheels(SalentoActivities.s_wheelPaints[m_sel].color); break;
                case Kind.Parts:
                    RestoreModules();
                    var p = c.parts[m_sel];
                    if (m_car.HasVisualModule(p.id) && !ModuleOn(p.id)) m_car.SetVisualModule(p.id, true);
                    break;
            }
        }

        void Back()
        {
            if (m_cat < 0) { Close(); return; }
            RevertPreview();
            m_cat = -1;
            m_userYaw = 0f;
            SalentoAudio.PlayUi("hit");
        }

        void Confirm()
        {
            if (m_cat < 0)
            {
                var c = m_cats[m_rootSel];
                switch (c.kind)
                {
                    case Kind.Exit: Close(); break;
                    case Kind.Repair:
                        if (!Damaged) Say("È già a posto.");
                        else if (!m_save.TrySpend(RepairCost)) Say($"Servono € {RepairCost}!");
                        else
                        {
                            m_car.Repair();
                            m_doorsOpen = false;
                            SalentoAudio.PlayUi("ui_ok");
                            Say("Come nuova! Don Mimmo ha fatto il miracolo.");
                        }
                        break;
                    case Kind.Doors:
                        m_doorsOpen = !m_doorsOpen;
                        m_car.SetDoorsOpen(m_doorsOpen);
                        SalentoAudio.PlayDoor(m_car.transform.position);
                        break;
                    default:
                        m_cat = m_rootSel;
                        m_sel = 0;
                        m_userYaw = 0f;
                        Preview();
                        SalentoAudio.PlayUi("hit");
                        break;
                }
                return;
            }

            var cat = m_cats[m_cat];
            switch (cat.kind)
            {
                case Kind.Paint:
                {
                    var (name, color) = SalentoActivities.s_paints[m_sel];
                    bool mine = m_save.carPaintIdx == m_sel;       // la tinta già comprata si ridà gratis
                    if (!mine && !m_save.TrySpend(PaintCost)) { Say($"Servono € {PaintCost} per la verniciatura!"); return; }
                    m_paint = color;
                    m_car.Paint(color);
                    m_save.carPaintIdx = m_sel;
                    m_save.Store();
                    bool persi = !mine && Salento.Core.WantedSystem.Riverniciata();
                    Bought(mine ? $"Tinta {name} ridata." : persi ? $"Riverniciata in {name}: i Carabinieri non ti riconoscono più."
                                : $"Riverniciata in {name}! Sembra uscita dalla fabbrica.");
                    break;
                }
                case Kind.Wheels:
                {
                    var (name, color) = SalentoActivities.s_wheelPaints[m_sel];
                    bool mine = m_save.carWheelIdx == m_sel;
                    if (!mine && !m_save.TrySpend(WheelCost)) { Say($"Servono € {WheelCost} per i cerchioni!"); return; }
                    m_wheel = color;
                    m_car.PaintWheels(color);
                    m_save.carWheelIdx = m_sel;
                    m_save.Store();
                    Bought($"Cerchioni {name} montati!");
                    break;
                }
                case Kind.Parts:
                {
                    var p = cat.parts[m_sel];
                    if (!m_car.HasVisualModule(p.id)) return;
                    bool on = ModuleOn(p.id);
                    if (!on && !m_save.TrySpend(p.price)) { Say($"Servono € {p.price}!"); return; }
                    RestoreModules();
                    m_car.SetVisualModule(p.id, !on);
                    m_save.SetCarModule(p.id, !on);
                    SnapshotModules();
                    Bought(on ? $"{p.label}: smontato." : $"{p.label}: montato!");
                    break;
                }
                case Kind.Performance:
                    BuyPerformance();
                    break;
            }
        }

        void BuyPerformance()
        {
            if (m_sel < 3)
            {
                if (m_save.carTurboLevel != m_sel) return;
                if (!m_save.TrySpend(s_turboCost[m_sel])) { Say("Non hai abbastanza soldi!"); return; }
                m_save.carTurboLevel = m_sel + 1;
                Bought($"Don Mimmo: «Motore a Livello {m_sel + 1}! Sienti comu canta!»");
            }
            else if (m_sel == 3)
            {
                if (m_save.carHandlingLevel > 0) return;
                if (!m_save.TrySpend(HandlingCost)) { Say($"Servono € {HandlingCost}!"); return; }
                m_save.carHandlingLevel = 1;
                Bought("Assetto sportivo montato! In curva resta incollata all'asfalto.");
            }
            else
            {
                if (m_save.carArmorLevel > 0) return;
                if (!m_save.TrySpend(ArmorCost)) { Say($"Servono € {ArmorCost}!"); return; }
                m_save.carArmorLevel = 1;
                Bought("Carrozzeria rinforzata montata! Ora regge anche gli urti più duri.");
            }
            m_save.Store();
            ApplyTuning();
            SnapshotModules();
        }

        void Bought(string msg)
        {
            SalentoAudio.PlayUi("ui_ok");
            Say(msg);
        }

        void UpdateCamera()
        {
            Vector3 size = m_car.BodySize;
            float len = Mathf.Max(2f, size.z);
            FollowCamera.ShowroomTarget = m_car.transform;
            if (m_cat < 0 || m_cats[m_cat].dist <= 0f)
            {
                if (!Input.GetMouseButton(1)) m_orbit += Time.unscaledDeltaTime * 9f;   // giro lento attorno all'auto
                FollowCamera.ShowroomYaw = m_orbit + m_userYaw;
                FollowCamera.ShowroomPitch = 14f;
                FollowCamera.ShowroomDist = len * 1.25f + 1.6f;
                FollowCamera.ShowroomLook = new Vector3(0f, size.y * 0.45f, 0f);
                return;
            }
            var c = m_cats[m_cat];
            FollowCamera.ShowroomYaw = c.yaw + m_userYaw;
            FollowCamera.ShowroomPitch = c.pitch;
            FollowCamera.ShowroomDist = len * c.dist + 1.4f;
            FollowCamera.ShowroomLook = new Vector3(c.look.x * size.x, c.look.y * size.y, c.look.z * size.z);
        }

        // ------------------------------------------------------------------ disegno

        void InitStyles()
        {
            if (m_row != null) return;
            m_titleStyle = new GUIStyle(GUI.skin.label) { fontSize = 22, fontStyle = FontStyle.Bold, richText = true };
            m_titleStyle.normal.textColor = new Color(1f, 0.85f, 0.25f);
            m_row = new GUIStyle(GUI.skin.label) { fontSize = 17, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft, richText = true };
            m_row.normal.textColor = Color.white;
            m_rowRight = new GUIStyle(m_row) { alignment = TextAnchor.MiddleRight, fontSize = 15 };
            m_hint = new GUIStyle(GUI.skin.label) { fontSize = 13, richText = true, wordWrap = true };
            m_hint.normal.textColor = new Color(0.86f, 0.89f, 0.93f);
            m_selTex = new Texture2D(1, 1);
            m_selTex.SetPixel(0, 0, new Color(1f, 0.82f, 0.30f, 0.30f));
            m_selTex.Apply();
        }

        /// <summary>Da chiamare in OnGUI finché Active.</summary>
        public void Draw()
        {
            if (m_car == null) return;
            InitStyles();
            int n = RowCount();
            const float rowH = 30f;
            float pw = Mathf.Min(390f, Screen.width * 0.42f);
            float ph = 128f + n * rowH + 86f;
            var rect = new Rect(24f, Mathf.Max(20f, (Screen.height - ph) * 0.42f), pw, ph);
            Hud.Occupa(Hud.Posto.Pannello, rect);
            GUI.Box(rect, "");
            GUI.Box(rect, "");

            float x = rect.x + 16f, w = rect.width - 32f, y = rect.y + 12f;
            GUI.Label(new Rect(x, y, w, 30f), m_title.ToUpperInvariant(), m_titleStyle);
            y += 30f;
            string carName = VehicleCatalog.GetName(m_car.Model) ?? "Veicolo";
            int health = Mathf.RoundToInt(m_car.Health / Mathf.Max(1f, m_car.MaxHealth) * 100f);
            GUI.Label(new Rect(x, y, w, 22f), $"<b>{carName}</b> · stato {health}%", m_hint);
            GUI.Label(new Rect(x, y, w, 22f), $"<color=#7CFC00><b>€ {m_save.money}</b></color>", m_rowRight);
            y += 26f;
            string crumb = m_cat < 0 ? "Scegli cosa fare" : $"‹ {m_cats[m_cat].title}";
            GUI.Label(new Rect(x, y, w, 24f), $"<color=#ffd24d>{crumb}</color>", m_row);
            y += 32f;

            int sel = m_cat < 0 ? m_rootSel : m_sel;
            for (int i = 0; i < n; i++)
            {
                var r = new Rect(x - 6f, y, w + 12f, rowH - 2f);
                RowText(i, out string label, out string right, out bool enabled);
                if (i == sel) GUI.DrawTexture(r, m_selTex);
                string col = enabled ? (i == sel ? "#ffffff" : "#d8dde4") : "#8a9099";
                GUI.Label(new Rect(x, y, w, rowH - 2f), $"<color={col}>{label}</color>", m_row);
                GUI.Label(new Rect(x, y, w, rowH - 2f), $"<color={(enabled ? "#ffd24d" : "#8a9099")}>{right}</color>", m_rowRight);
                if (GUI.Button(r, GUIContent.none, GUIStyle.none))   // anche col mouse: un clic sceglie, il secondo conferma
                {
                    if (i != sel) Highlight(i);
                    else Confirm();
                    return;   // l'elenco può essere cambiato (categoria aperta, officina chiusa): si ridisegna al prossimo giro
                }
                y += rowH;
            }

            y += 6f;
            GUI.Label(new Rect(x, y, w, 36f), Description(), m_hint);
            y += 38f;
            if (!string.IsNullOrEmpty(m_msg) && Time.unscaledTime < m_msgUntil)
                GUI.Label(new Rect(x, y, w, 40f), $"<color=#ffd24d><b>{m_msg}</b></color>", m_hint);
            else
                GUI.Label(new Rect(x, y, w, 40f), "<b>↑ ↓</b> scegli · <b>Invio</b> conferma · <b>Esc</b> indietro · tasto destro del mouse: gira la telecamera", m_hint);
        }
    }
}
