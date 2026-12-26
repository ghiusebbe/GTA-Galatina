using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Officina "alla GTA": ci entri al volante, la telecamera gira attorno alla macchina e a sinistra c'è il menu a categorie.
    /// Tutto viene da CatalogoOfficina (modifiche.json). In cima quello che vale per ogni mezzo: elaborazioni, vernice, cerchi, vetri, fari e
    /// clacson; sotto i pezzi su misura, e si vedono solo quelli che ci sono per l'auto con cui sei entrato.
    /// Scorrendo le voci il pezzo o il colore si vede subito sull'auto; si paga solo quando si conferma.
    /// La apre e la disegna SalentoActivities (tasto E in officina mentre si è in macchina).
    /// </summary>
    public sealed class OfficinaModShop
    {
        enum Kind { Repair, Paint, Wheels, Parts, Performance, Accessories, Doors, Exit }

        sealed class Category
        {
            public string title;
            public Kind kind;
            public List<CatalogoOfficina.Pezzo> parts;
            public float yaw, pitch, dist;      // telecamera: yaw 0 = dietro l'auto, 180 = davanti
            public Vector3 look;                // punto guardato, in frazioni di larghezza, altezza e lunghezza
        }

        const int RepairCost = 40, PaintCost = 35, WheelCost = 25;

        static readonly Category
            s_ripara = new Category { title = "Riparazione", kind = Kind.Repair },
            s_vernice = new Category { title = "Verniciatura", kind = Kind.Paint, yaw = 215f, pitch = 15f, dist = 1.25f, look = new Vector3(0f, 0.45f, 0f) },
            s_coloreCerchi = new Category { title = "Colore dei cerchi", kind = Kind.Wheels, yaw = 105f, pitch = 5f, dist = 0.62f, look = new Vector3(-0.5f, 0.22f, 0.30f) },
            s_prestazioni = new Category { title = "Prestazioni", kind = Kind.Performance, yaw = 180f, pitch = 13f, dist = 1.2f, look = new Vector3(0f, 0.45f, 0.2f) },
            s_accessori = new Category { title = "Vetri, fari e clacson", kind = Kind.Accessories, yaw = 212f, pitch = 9f, dist = 1.1f, look = new Vector3(0f, 0.5f, 0.12f) },
            s_sportelli = new Category { title = "Sportelli", kind = Kind.Doors },
            s_esci = new Category { title = "Esci dall'officina", kind = Kind.Exit };

        readonly List<Category> m_cats = new List<Category>(), m_catsPezzi = new List<Category>();
        readonly List<string> m_pezzi = new List<string>();                         // i pezzi che ci sono per quest'auto
        readonly Dictionary<string, bool> m_montati = new Dictionary<string, bool>();   // com'era l'auto prima di provarne uno
        readonly List<CatalogoOfficina.Elaborazione> m_elaborazioni = new List<CatalogoOfficina.Elaborazione>();   // quelle a livelli
        readonly List<(CatalogoOfficina.Elaborazione e, int livello)> m_accessori = new List<(CatalogoOfficina.Elaborazione, int)>();   // quelle a scelta, una riga per voce
        int m_primo;            // la prima riga che si vede, quando l'elenco è più lungo del pannello
        float m_rotella;
        bool m_segui;           // la scelta mossa coi tasti resta in vista
        Car m_car;
        SalentoSave m_save;
        string m_title = "";
        int m_cat = -1, m_rootSel, m_sel;
        Color m_paint, m_wheel;
        bool m_doorsOpen;
        float m_openedAt, m_orbit, m_userYaw;
        string m_msg;
        float m_msgUntil;

        public bool Active => m_car != null;
        /// <summary>Mezzo di servizio (carabinieri, polizia, vigili del fuoco, ambulanza, taxi): si ripara e basta.</summary>
        bool Vietata => CatalogoOfficina.Vietata(m_car.Model);

        public void Open(string shopTitle, Car car, SalentoSave save)
        {
            if (car == null || save == null || car.IsWrecked) return;
            m_car = car;
            m_save = save;
            m_title = shopTitle ?? "Officina";
            m_cat = -1;
            m_rootSel = 0;
            m_sel = 0;
            m_primo = 0;
            m_doorsOpen = false;
            m_openedAt = Time.unscaledTime;
            m_orbit = 205f;
            m_userYaw = 0f;
            m_msg = null;

            // le elaborazioni già comprate valgono per ogni mezzo che porti in officina
            if (Vietata) Say("È un mezzo di servizio: qui si ripara e basta.");
            else if (save.DaElaborare(car))
            {
                ApplyTuning();
                Say("Don Mimmo ti ha rimontato le elaborazioni che hai già pagato.");
            }
            m_paint = car.CurrentPaint;
            m_wheel = car.CurrentWheelPaint;
            TrovaElaborazioni();
            TrovaPezzi();
            SnapshotModules();
            FaiMenu();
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

        /// <summary>Le modifiche standard: quelle a livelli e quelle a scelta. I vetri solo dove ci sono (una moto non ne ha).</summary>
        void TrovaElaborazioni()
        {
            m_elaborazioni.Clear();
            m_accessori.Clear();
            foreach (var e in CatalogoOfficina.Elaborazioni)
            {
                if (!e.scelta) { m_elaborazioni.Add(e); continue; }
                if (e.id == "vetri" && !m_car.HaVetri) continue;
                for (int i = 1; i <= e.livelli.Length; i++) m_accessori.Add((e, i));
            }
        }

        /// <summary>I pezzi del catalogo che ci sono per quest'auto, divisi per categoria.</summary>
        void TrovaPezzi()
        {
            m_pezzi.Clear();
            m_catsPezzi.Clear();
            foreach (var c in CatalogoOfficina.Categorie)
            {
                var suoi = new List<CatalogoOfficina.Pezzo>();
                foreach (var p in CatalogoOfficina.Pezzi)
                    if (p.categoria == c.id && m_car.HasVisualModule(p.id)) suoi.Add(p);
                if (suoi.Count == 0) continue;
                foreach (var p in suoi) m_pezzi.Add(p.id);
                m_catsPezzi.Add(new Category
                {
                    title = c.titolo, kind = Kind.Parts, parts = suoi, yaw = c.yaw, pitch = c.pitch, dist = c.dist,
                    look = c.guarda != null && c.guarda.Length == 3 ? new Vector3(c.guarda[0], c.guarda[1], c.guarda[2]) : new Vector3(0f, 0.5f, 0f)
                });
            }
            // l'alettone di serie per ultimo: smontando uno dei nostri lui torna, e nel ripristino conta l'ordine
            if (m_pezzi.Remove(VehicleCustomizer.StockSpoiler)) m_pezzi.Add(VehicleCustomizer.StockSpoiler);
        }

        /// <summary>
        /// Le voci del menu: prima quelle che valgono per ogni mezzo, poi i pezzi su misura. Il colore dei cerchi c'è solo se si possono
        /// verniciare: quelli di serie sono dipinti nella texture della ruota.
        /// </summary>
        void FaiMenu()
        {
            m_cats.Clear();
            m_cats.Add(s_ripara);
            if (Vietata)
            {
                if (m_car.HasDoors) m_cats.Add(s_sportelli);
                m_cats.Add(s_esci);
                return;
            }
            m_cats.Add(s_prestazioni);
            m_cats.Add(s_vernice);
            foreach (var c in m_catsPezzi) if (c.parts[0].ruota) m_cats.Add(c);
            if (m_car.CanPaintWheels) m_cats.Add(s_coloreCerchi);
            m_cats.Add(s_accessori);
            foreach (var c in m_catsPezzi) if (!c.parts[0].ruota) m_cats.Add(c);
            if (m_car.HasDoors) m_cats.Add(s_sportelli);
            m_cats.Add(s_esci);
        }

        void SnapshotModules()
        {
            foreach (var id in m_pezzi) m_montati[id] = m_car.IsVisualModuleActive(id);
        }

        void RestoreModules()
        {
            foreach (var id in m_pezzi)
                if (m_car.IsVisualModuleActive(id) != m_montati[id]) m_car.SetVisualModule(id, m_montati[id]);
        }

        void RevertPreview()
        {
            m_car.Paint(m_paint);
            m_car.PaintWheels(m_wheel);
            RestoreModules();
            RimettiAccessori();
        }

        /// <summary>Vetri, fari e clacson tornano quelli pagati.</summary>
        void RimettiAccessori()
        {
            m_car.provaFari = false;
            if (Vietata) return;
            foreach (var (e, _) in m_accessori) m_car.Elabora(e.id, m_save.Livello(e.id));
        }

        void ApplyTuning()
        {
            m_save.Elabora(m_car);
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
                case Kind.Parts: return c.parts.Count;
                case Kind.Performance: return m_elaborazioni.Count;
                case Kind.Accessories: return m_accessori.Count;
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
                        right = Damaged ? Hud.Euro(RepairCost) : "a posto";
                        enabled = Damaged;
                        break;
                    case Kind.Performance:
                        int fatti = 0, tutti = 0;
                        foreach (var e in m_elaborazioni) { fatti += Mathf.Min(m_save.Livello(e.id), e.livelli.Length); tutti += e.livelli.Length; }
                        right = $"{fatti} su {tutti}";
                        break;
                    case Kind.Doors: label = m_doorsOpen ? "Chiudi gli sportelli" : "Apri gli sportelli"; break;
                    case Kind.Exit: break;
                }
                return;
            }
            var cat = m_cats[m_cat];
            switch (cat.kind)
            {
                case Kind.Paint:
                    label = SalentoActivities.s_paints[i].name;
                    right = m_save.carPaintIdx == i ? "tua" : Hud.Euro(PaintCost);
                    break;
                case Kind.Wheels:
                    label = SalentoActivities.s_wheelPaints[i].name;
                    right = m_save.carWheelIdx == i ? "tuoi" : Hud.Euro(WheelCost);
                    break;
                case Kind.Parts:
                    label = cat.parts[i].nome;
                    right = ModuleOn(cat.parts[i].id) ? "montato · togli" : Hud.Euro(cat.parts[i].prezzo);
                    break;
                case Kind.Accessories:
                {
                    var (e, livello) = m_accessori[i];
                    label = e.livelli[livello - 1].nome;
                    right = m_save.Livello(e.id) == livello ? "montato · togli" : Hud.Euro(e.livelli[livello - 1].prezzo);
                    break;
                }
                default:
                {
                    var e = m_elaborazioni[i];
                    int ha = m_save.Livello(e.id), tutti = e.livelli.Length;
                    enabled = ha < tutti;
                    label = tutti == 1 ? e.nome : $"{e.nome}, livello {Mathf.Min(ha + 1, tutti)} di {tutti}";
                    right = enabled ? Hud.Euro(e.livelli[ha].prezzo) : "al massimo";
                    break;
                }
            }
        }

        bool ModuleOn(string id) => m_montati.TryGetValue(id, out bool su) && su;

        string Description()
        {
            if (m_cat < 0)
            {
                switch (m_cats[m_rootSel].kind)
                {
                    case Kind.Repair: return "Vetri nuovi, fari, paraurti e motore: come uscita dalla fabbrica.";
                    case Kind.Paint: return "Otto tinte salentine. La vedi addosso prima di pagare.";
                    case Kind.Wheels: return "La finitura dei cerchi: la vedi addosso prima di pagare.";
                    case Kind.Performance: return "Motore, freni, gomme e il resto: valgono per tutti i mezzi che porti qui.";
                    case Kind.Accessories: return "Anche questi valgono per tutti i mezzi che porti qui.";
                    case Kind.Doors: return "Per guardare gli interni.";
                    case Kind.Exit: return Vietata ? "I mezzi di servizio Don Mimmo li ripara e basta." : "Torni in strada con le modifiche pagate.";
                    default: return "Scorri i pezzi: quello evidenziato si vede subito sull'auto.";
                }
            }
            if (m_cats[m_cat].kind == Kind.Parts && !string.IsNullOrEmpty(m_cats[m_cat].parts[m_sel].dice)) return m_cats[m_cat].parts[m_sel].dice;
            if (m_cats[m_cat].kind == Kind.Accessories) return m_accessori[m_sel].e.livelli[m_accessori[m_sel].livello - 1].dice;
            if (m_cats[m_cat].kind != Kind.Performance) return "Lo vedi già addosso: paghi solo se confermi.";
            var el = m_elaborazioni[m_sel];
            int ha = m_save.Livello(el.id);
            if (ha >= el.livelli.Length) return $"{el.livelli[el.livelli.Length - 1].nome}: più di così non si può.";
            return $"{el.livelli[ha].nome}. {el.livelli[ha].dice}";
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
            m_segui = true;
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
                    if (!ModuleOn(c.parts[m_sel].id)) m_car.SetVisualModule(c.parts[m_sel].id, true);
                    break;
                case Kind.Accessories:
                {
                    var (e, livello) = m_accessori[m_sel];
                    RimettiAccessori();
                    m_car.provaFari = e.id == "fari";
                    m_car.Elabora(e.id, livello);
                    if (e.id == "clacson") SalentoAudio.PlayHorn(m_car.transform.position, e.livelli[livello - 1].suono);
                    break;
                }
            }
        }

        void Back()
        {
            if (m_cat < 0) { Close(); return; }
            RevertPreview();
            var aperta = m_cats[m_cat];
            FaiMenu();                                   // coi cerchi nuovi si aggiunge il loro colore
            m_rootSel = Mathf.Max(0, m_cats.IndexOf(aperta));
            m_primo = 0;
            m_segui = true;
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
                        else if (!m_save.TrySpend(RepairCost)) Say($"Servono {Hud.Euro(RepairCost)}!");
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
                        m_sel = m_primo = 0;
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
                    if (!mine && !m_save.TrySpend(PaintCost)) { Say($"Servono {Hud.Euro(PaintCost)} per la verniciatura!"); return; }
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
                    if (!mine && !m_save.TrySpend(WheelCost)) { Say($"Servono {Hud.Euro(WheelCost)} per i cerchioni!"); return; }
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
                    bool on = ModuleOn(p.id);
                    if (!on && !m_save.TrySpend(p.prezzo)) { Say($"Servono {Hud.Euro(p.prezzo)}!"); return; }
                    RestoreModules();
                    m_car.SetVisualModule(p.id, !on);
                    m_save.SetCarModule(p.id, !on);
                    // chi si è dovuto togliere per fargli posto (altre strisce, altri cerchi) non deve tornare da solo, e viceversa
                    foreach (var id in m_pezzi)
                    {
                        bool adesso = m_car.IsVisualModuleActive(id);
                        if (id != p.id && adesso != m_montati[id]) m_save.SetCarModule(id, adesso);
                    }
                    SnapshotModules();
                    Bought(on ? $"{p.nome}: smontato." : $"{p.nome}: montato!");
                    break;
                }
                case Kind.Accessories:
                {
                    var (e, livello) = m_accessori[m_sel];
                    var v = e.livelli[livello - 1];
                    bool on = m_save.Livello(e.id) == livello;
                    if (!on && !m_save.TrySpend(v.prezzo)) { Say($"Servono {Hud.Euro(v.prezzo)}!"); return; }
                    m_save.SetLivello(e.id, on ? 0 : livello);
                    RimettiAccessori();
                    m_car.provaFari = e.id == "fari";
                    Bought(on ? $"{v.nome}: smontati, torna tutto di serie." : $"{v.nome}: fatto!");
                    break;
                }
                case Kind.Performance:
                    BuyPerformance();
                    break;
            }
        }

        void BuyPerformance()
        {
            var e = m_elaborazioni[m_sel];
            int ha = m_save.Livello(e.id);
            if (ha >= e.livelli.Length) return;
            var l = e.livelli[ha];
            if (!m_save.TrySpend(l.prezzo)) { Say($"Servono {Hud.Euro(l.prezzo)}!"); return; }
            m_save.SetLivello(e.id, ha + 1);
            ApplyTuning();
            SnapshotModules();
            Bought($"{e.nome}: {l.nome.ToLowerInvariant()}. Fatto!");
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

        /// <summary>Da chiamare in OnGUI finché Active.</summary>
        public void Draw()
        {
            if (m_car == null) return;
            float u = Hud.U;
            int n = RowCount(), sel = m_cat < 0 ? m_rootSel : m_sel;
            const float sotto = 120f;       // spazio per la spiegazione, che va a capo
            string auto = VehicleCatalog.GetName(m_car.Model) ?? "Il tuo mezzo";
            // sopra dove sei, sotto cosa guardi: l'auto, o la categoria aperta
            var r = Menu.ApriFianco(m_cat < 0 ? auto : m_cats[m_cat].title, m_cat < 0 ? m_title : auto, 540f, 310f + n * 54f + sotto);
            // le righe si stringono fino a un certo punto, poi l'elenco scorre
            float spazio = r.height - sotto * u, riga = Mathf.Clamp(spazio / n, 42f * u, 54f * u);
            int stanno = Mathf.Clamp(Mathf.FloorToInt(spazio / riga + 0.02f), 1, n), ultimo = n - stanno;
            float larga = ultimo > 0 ? r.width - 20f * u : r.width;
            if (ultimo > 0 && Event.current.type == EventType.ScrollWheel)
            {
                m_rotella += Event.current.delta.y;
                int scatti = (int)(m_rotella / 1.5f);
                if (scatti != 0) { m_primo += scatti; m_rotella = 0f; }
                Event.current.Use();
            }
            if (m_segui) { m_segui = false; m_primo = Mathf.Clamp(m_primo, sel - stanno + 1, sel); }
            m_primo = Mathf.Clamp(m_primo, 0, ultimo);
            if (ultimo > 0 && Hud.Adesso)
            {
                var barra = new Rect(r.xMax - 8f * u, r.y, 8f * u, stanno * riga - 5f * u);
                Hud.Arrotondato(barra, new Color(0f, 0f, 0f, 0.35f), 4f * u);
                Hud.Arrotondato(new Rect(barra.x, barra.y + barra.height * m_primo / n, barra.width, barra.height * stanno / n), Hud.Tufo, 4f * u);
            }
            var colori = m_cat < 0 ? null : m_cats[m_cat].kind == Kind.Paint ? SalentoActivities.s_paints : m_cats[m_cat].kind == Kind.Wheels ? SalentoActivities.s_wheelPaints : null;
            int cliccata = -1;
            for (int i = m_primo; i < m_primo + stanno; i++)
            {
                var q = new Rect(r.x, r.y + (i - m_primo) * riga, larga, riga - 5f * u);
                RowText(i, out string label, out string right, out bool enabled);
                Menu.DisegnaVoce(q, i == sel, label, null, right, Hud.Tufo, enabled, colori != null ? 26f : 0f);
                if (colori != null) Menu.Pallino(colori[i].color);
                if (Event.current.type == EventType.MouseDown && Event.current.button == 0 && q.Contains(Event.current.mousePosition)) cliccata = i;
            }
            bool detto = !string.IsNullOrEmpty(m_msg) && Time.unscaledTime < m_msgUntil;
            Hud.Testo(detto ? m_msg : Description(), new Rect(r.x + 4f * u, r.yMax - (sotto - 12f) * u, r.width - 8f * u, 66f * u), 25f * u, detto ? Hud.Tufo : Menu.Tenue, TextAnchor.UpperLeft, Hud.Mano.Corsivo, true);
            if (!Salento.Core.Comandi.UsaPad) Hud.Testo("Il tasto destro del mouse gira la telecamera", new Rect(r.x + 4f * u, r.yMax - 38f * u, r.width - 8f * u, 32f * u), 22f * u, Menu.Ferma);

            // il pannello è stretto: prima i due tasti che servono, le frecce solo se c'è posto
            bool conferma = Menu.Comando(KeyCode.Return, m_cat < 0 ? "Apri" : "Monta"), indietro = Menu.Comando(KeyCode.Escape, m_cat < 0 ? "Esci" : "Indietro");
            Menu.ComandoScegli();
            // anche col mouse: un clic sceglie, il secondo conferma. In fondo, perché l'elenco può cambiare o l'officina chiudersi
            if (cliccata >= 0)
            {
                Event.current.Use();
                if (cliccata != sel) Highlight(cliccata);
                else Confirm();
            }
            else if (indietro) Back();
            else if (conferma) Confirm();
        }
    }
}
