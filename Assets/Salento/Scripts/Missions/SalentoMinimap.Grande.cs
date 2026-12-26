using System;
using System.Collections.Generic;
using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La mappa grande (tasto Tab), a tutto schermo come nei GTA. Lo sfondo lo disegna <see cref="CartaDisegno"/> con i dati
    /// veri: avvicinandosi compaiono vie, case, giardini, alberi, barche. Qui ci sono i comandi (rotellina verso il
    /// puntatore, trascinamento, elenco a destra) e quello che sta sopra: nomi, icone, segnaposto, scala.
    /// Col tocco: un dito trascina, due ingrandiscono, un tocco mette il segnaposto, e la riga in basso sono pulsanti (Gesti, TastiTocco).
    /// Le icone sono Maki e Temaki (Tools/genera_icone_mappa.py).
    /// </summary>
    public partial class SalentoMinimap
    {
        // ------------------------------------------------------------------ che cosa si segna

        /// <summary>I gruppi dell'elenco a destra, nell'ordine in cui si vedono.</summary>
        enum Gruppo { Missioni, Secondarie, Obiettivo, Nemici, Taglie, Pattuglie, Scommesse, Mangiare, Ferramenta, Officine, Bacheche, Treni, Parcheggi, Tamburelli, Barche, Jet, Luoghi, Botteghe }

        /// <summary>Un'icona sulla mappa.</summary>
        struct Segno
        {
            public Gruppo gruppo;
            public string nome, sotto;
            public Vector2 p;
            public int icona;            // casella del foglio; -1 = solo il tondo
            public Color32 colore;
            public bool bordo;           // sulla minimappa, se è fuori, resta sul bordo dalla sua parte
            public float vista, scritta; // mappa grande: l'icona e il nome compaiono sotto tanti metri di vista (0 = sempre)
        }

        static readonly (string nome, string icona, Color32 colore)[] s_gruppi =
        {
            ("Missioni", "missione", new Color32(240, 184, 20, 255)), ("Missioni secondarie", "secondaria", new Color32(62, 160, 74, 255)),
            ("Obiettivo", "obiettivo", new Color32(20, 142, 222, 255)), ("Nemici", null, new Color32(224, 44, 38, 255)),
            ("Ricercati", "nemico", new Color32(224, 74, 34, 255)), ("Carabinieri", "pattuglia", new Color32(40, 92, 220, 255)),
            ("Scommesse", "scommesse", new Color32(142, 68, 190, 255)), ("Bar e pasticcerie", "mangiare", new Color32(142, 68, 190, 255)),
            ("Ferramenta", "ferramenta", new Color32(142, 68, 190, 255)), ("Officine", "officina", new Color32(142, 68, 190, 255)),
            ("Bacheche delle taglie", "taglie", new Color32(142, 68, 190, 255)), ("Stazioni", "treno", new Color32(142, 68, 190, 255)),
            ("Parcheggi abusivi", "parcheggio", new Color32(62, 160, 74, 255)),
            ("Tamburelli", "tamburello", new Color32(226, 120, 14, 255)), ("Barche", "barca", new Color32(18, 142, 176, 255)),
            ("Jet", "aereo", new Color32(92, 112, 58, 255)),
            ("Luoghi", "piazza", new Color32(134, 92, 62, 255)), ("Botteghe", "negozio", new Color32(112, 116, 128, 255)),
        };

        /// <summary>L'icona di un luogo dal suo campo "landmark"; quelli che mancano si riconoscono dal nome.</summary>
        static readonly Dictionary<string, string> s_iconaLuogo = new Dictionary<string, string>
        {
            { "chiesa", "chiesa" }, { "basilica", "chiesa" }, { "guglia", "torre" }, { "castello", "castello" }, { "faro", "faro" }, { "masseria", "masseria" },
            { "porto", "porto" }, { "piazza", "piazza" }, { "frantoio", "fabbrica" }, { "fornace", "fabbrica" }, { "cava", "cava" }, { "pineta", "pineta" },
            { "palazzo", "palazzo" }, { "porta", "porta" }, { "quercia", "quercia" }, { "casa", "casa" }, { "aeroporto", "aereo" },
        };
        static readonly (string pezzo, string icona)[] s_iconaNome =
        {
            ("grotta", "grotta"), ("spiaggia", "spiaggia"), ("punta ", "grotta"), ("uliveto", "quercia"), ("mercato", "alimentari"), ("fontana", "fontana"), ("faro", "faro"), ("castello", "castello"),
            ("torre dell'orologio", "torre"), ("torre", "castello"), ("chiesa", "chiesa"), ("basilica", "chiesa"), ("cattedrale", "chiesa"), ("cappella", "chiesa"), ("convento", "chiesa"), ("san domenico", "chiesa"),
            ("palazzo", "palazzo"), ("porto", "porto"),
        };

        /// <summary>Che bottega è, dal numero dell'icona della sua insegna (Tools/genera_negozi.py).</summary>
        static readonly Dictionary<int, (string icona, string tipo)> s_botteghe = new Dictionary<int, (string icona, string tipo)>
        {
            { 0, ("mangiare", "Bar") }, { 1, ("ristorante", "Ristorante") }, { 4, ("pasticceria", "Pasticceria") }, { 5, ("panificio", "Panificio") }, { 6, ("alimentari", "Alimentari") },
            { 7, ("vino", "Enoteca") }, { 8, ("gelato", "Gelateria") }, { 9, ("tabacchi", "Tabacchi") }, { 10, ("libri", "Edicola") }, { 11, ("fiori", "Frutta e fiori") }, { 12, ("macelleria", "Macelleria") },
            { 13, ("parrucchiere", "Parrucchiere") }, { 14, ("libri", "Libreria") }, { 16, ("gioielli", "Gioielleria") }, { 17, ("vestiti", "Abbigliamento") }, { 18, ("regali", "Regali") }, { 19, ("ferramenta", "Cartoleria e casalinghi") },
            { 20, ("scarpe", "Calzature") }, { 21, ("pizza", "Rosticceria") }, { 22, ("telefoni", "Telefonia") }, { 23, ("birra", "Pub") }, { 24, ("arredamento", "Arredamento") }, { 25, ("ottica", "Ottica") },
            { 26, ("animali", "Animali") }, { 27, ("alimentari", "Alimentari") }, { 28, ("profumi", "Profumeria") },
        };

        [Serializable] class FoglioIcone { public int lato = 8; public List<string> nomi = new List<string>(); }
        FoglioIcone m_nomiIcone;
        Texture2D m_icone;
        readonly int[] m_iconaGruppo = new int[s_gruppi.Length];
        readonly List<Segno> m_segni = new List<Segno>(64);      // quelli che cambiano: missioni, attività, nemici... (tutte e due le mappe)
        List<Segno> m_fissi;                                     // luoghi, chiese e botteghe (solo la mappa grande)

        void CaricaIcone()
        {
            m_icone = Resources.Load<Texture2D>("Salento/Mappa/icone");
            var ta = Resources.Load<TextAsset>("Salento/Mappa/icone");
            m_nomiIcone = ta != null ? JsonUtility.FromJson<FoglioIcone>(ta.text) : new FoglioIcone();
            for (int i = 0; i < s_gruppi.Length; i++) m_iconaGruppo[i] = Icona(s_gruppi[i].icona);
        }

        int Icona(string nome) => nome == null ? -1 : m_nomiIcone.nomi.IndexOf(nome);

        void Aggiungi(Gruppo g, string nome, string sotto, Vector3 dove, bool bordo) => m_segni.Add(new Segno
        {
            gruppo = g, nome = nome, sotto = sotto, p = new Vector2(dove.x, dove.z), icona = m_iconaGruppo[(int)g], colore = s_gruppi[(int)g].colore, bordo = bordo,
        });

        static Gruppo GruppoDi(SalentoActivities.ActivityType tipo) => tipo switch
        {
            SalentoActivities.ActivityType.Betting => Gruppo.Scommesse, SalentoActivities.ActivityType.Food => Gruppo.Mangiare,
            SalentoActivities.ActivityType.Weapons => Gruppo.Ferramenta, SalentoActivities.ActivityType.Garage => Gruppo.Officine,
            SalentoActivities.ActivityType.Bounty => Gruppo.Bacheche, _ => Gruppo.Treni,
        };

        /// <summary>L'icona di un'attività, per il diario: la stessa che ha sulla mappa.</summary>
        public void Icona(Rect r, SalentoActivities.ActivityType tipo)
        {
            int g = (int)GruppoDi(tipo);
            if (r.width > 0f && Hud.Adesso) Bollo(r, new Segno { icona = m_iconaGruppo[g], colore = s_gruppi[g].colore }, 1f);
        }

        /// <summary>Le icone del momento, dalla meno alla più importante (l'ultima sta sopra).</summary>
        void Raccogli()
        {
            m_segni.Clear();
            var acts = SalentoActivities.Instance;
            var mm = MissionManager.Instance;
            for (int i = 0; i < Boat.All.Count; i++)
                if (Boat.All[i] != null) Aggiungi(Gruppo.Barche, Boat.All[i].DisplayName, "Barca", Boat.All[i].transform.position, false);
            for (int i = 0; i < Aereo.All.Count; i++)
                if (Aereo.All[i] != null && !Aereo.All[i].IsWrecked && Aereo.All[i].Driver == null) Aggiungi(Gruppo.Jet, "Maccarruni M-33", "Jet da addestramento", Aereo.All[i].transform.position, false);
            if (acts != null)
            {
                for (int i = 0; i < acts.Collectibles.Count; i++)
                {
                    var c = acts.Collectibles[i];
                    if (c.marker != null) Aggiungi(Gruppo.Tamburelli, c.title, "Da raccogliere", c.worldPos, false);
                }
                for (int i = 0; i < acts.Spots.Count; i++)
                {
                    var s = acts.Spots[i];
                    Aggiungi(GruppoDi(s.type), s.title, s.town, s.worldPos, false);
                }
            }

            // i parcheggi: verdi i propri, grigi quelli degli altri, rossi (e sul bordo della minimappa) quando c'è da correre
            var guerra = GuerraParcheggi.Instance;
            for (int i = 0; guerra != null && i < guerra.Quanti; i++)
            {
                var q = guerra.Segno(i);
                Aggiungi(Gruppo.Parcheggi, q.nome, q.sotto, q.dove, q.guaio);
                if (q.guaio) Colora(Mathf.FloorToInt(Time.time * 3f) % 2 == 0 ? new Color32(224, 44, 38, 255) : new Color32(240, 184, 20, 255));
                else if (!q.mio) Colora(new Color32(112, 116, 128, 255));
            }

            // inizio delle missioni disponibili (la posizione vera del cerchio a terra)
            if (mm != null && mm.ActiveMission == null)
                for (int giro = 0; giro < 2; giro++)
                    foreach (var m in mm.Missions)
                    {
                        if (m.IsSide != (giro == 0) || !mm.IsAvailable(m)) continue;
                        if (!mm.TryGetStartMarkerPosition(m.id, out var p) && !SalentoWorld.Instance.TryGetPoi(m.startPoi, out p, out _)) continue;
                        Aggiungi(m.IsSide ? Gruppo.Secondarie : Gruppo.Missioni, m.title, m.giver, p, !m.IsSide);
                    }

            // in missione: i nemici, o se non ce ne sono la destinazione
            if (mm != null && mm.ActiveMission != null)
            {
                var nemici = mm.GetActiveEnemyPositions();
                for (int i = 0; i < nemici.Count; i++) Aggiungi(Gruppo.Nemici, "Nemico", mm.ActiveMission.title, nemici[i], true);
                if (nemici.Count == 0 && mm.CurrentTarget.HasValue) Aggiungi(Gruppo.Obiettivo, "Obiettivo", mm.ActiveMission.title, mm.CurrentTarget.Value, true);
            }
            else if (SalentoJobs.Meta.HasValue && SalentoJobs.Meta != GuerraParcheggi.Meta)
                Aggiungi(Gruppo.Obiettivo, "Obiettivo", "Lavoro", SalentoJobs.Meta.Value, true);
            else if (acts != null)
            {
                var taglie = acts.GetActiveBountyPositions();
                for (int i = 0; i < taglie.Count; i++) Aggiungi(Gruppo.Taglie, "Ricercato", "Taglia", taglie[i], true);
            }

            // pattuglie dei Carabinieri durante un inseguimento: lampeggiano blu e rosso
            WantedSystem.FillPatrolPositions(m_patrolPos);
            for (int i = 0; i < m_patrolPos.Count; i++)
            {
                Aggiungi(Gruppo.Pattuglie, "Carabinieri", "Ti stanno cercando", m_patrolPos[i], true);
                if (Mathf.FloorToInt(Time.time * 6f) % 2 == 0) Colora(new Color32(224, 44, 38, 255));
            }
        }

        /// <summary>L'ultima icona aggiunta, di un altro colore.</summary>
        void Colora(Color32 colore)
        {
            var s = m_segni[m_segni.Count - 1];
            s.colore = colore;
            m_segni[m_segni.Count - 1] = s;
        }

        /// <summary>I luoghi che non cambiano mai: monumenti, chiese, botteghe. Si preparano alla prima apertura.</summary>
        void PreparaFissi()
        {
            var world = SalentoWorld.Instance;
            m_fissi = new List<Segno>(2200);
            var paesi = new Dictionary<string, string>();
            foreach (var t in world.Data.towns) paesi[t.id] = t.name;
            string Paese(string id) => id != null && paesi.TryGetValue(id, out var n) ? n : "Salento";
            var marrone = s_gruppi[(int)Gruppo.Luoghi].colore;
            var chiese = new List<Vector2>();

            foreach (var poi in world.Data.pois)
            {
                if (!world.TryGetPoi(poi.id, out var w, out _)) continue;
                var p = new Vector2(w.x, w.z);
                if (poi.landmark == "negozio")
                {
                    if (string.IsNullOrEmpty(poi.signNome) || !s_botteghe.TryGetValue(poi.icon, out var b)) continue;
                    m_fissi.Add(new Segno { gruppo = Gruppo.Botteghe, nome = poi.signNome, sotto = b.tipo, p = p, icona = Icona(b.icona), colore = s_gruppi[(int)Gruppo.Botteghe].colore, vista = 750f, scritta = 380f });
                    continue;
                }
                if (Ferrovia.EStazione(poi) || poi.landmark == "bar" || poi.landmark == "pasticceria") continue;     // sono già fra le attività
                string nome = SenzaNota(poi.name), basso = nome.ToLowerInvariant();
                if (!s_iconaLuogo.TryGetValue(poi.landmark ?? "", out string icona))
                {
                    icona = "piazza";
                    foreach (var (pezzo, i) in s_iconaNome) if (basso.Contains(pezzo)) { icona = i; break; }
                }
                bool chiesa = icona == "chiesa";
                if (chiesa) chiese.Add(p);
                bool natura = icona == "pineta" || icona == "quercia" || icona == "grotta", acqua = icona == "porto" || icona == "faro" || icona == "spiaggia";
                m_fissi.Add(new Segno
                {
                    gruppo = Gruppo.Luoghi, nome = nome, sotto = Paese(poi.town), p = p, icona = Icona(icona), vista = 7000f, scritta = 2400f,
                    colore = chiesa ? new Color32(172, 78, 58, 255) : natura ? new Color32(74, 134, 66, 255) : acqua ? new Color32(36, 108, 158, 255) : marrone,
                });
            }

            // le altre chiese col nome vero, da OpenStreetMap
            foreach (var t in world.Data.towns)
            {
                if (!world.TryGetOsmTown(t.id, out var dati)) continue;
                Vector3 c = world.GetTownCenter(t.id);
                foreach (var b in dati.buildings)
                {
                    if (string.IsNullOrEmpty(b.name) || (b.kind != "church" && b.kind != "chapel" && b.kind != "basilica" && b.kind != "cathedral")) continue;
                    var p = Vector2.zero;
                    int n = b.points.Count / 2;
                    for (int i = 0; i < n; i++) p += new Vector2(b.points[i * 2], b.points[i * 2 + 1]);
                    p = p / n + new Vector2(c.x, c.z);
                    if (chiese.Exists(q => (q - p).sqrMagnitude < 60f * 60f)) continue;
                    m_fissi.Add(new Segno { gruppo = Gruppo.Luoghi, nome = b.name, sotto = t.name, p = p, icona = Icona("chiesa"), colore = new Color32(172, 78, 58, 255), vista = 2000f, scritta = 800f });
                }
            }
        }

        /// <summary>"Bar Sport (fittizio)" diventa "Bar Sport": sulla mappa la nota non serve.</summary>
        public static string SenzaNota(string nome)
        {
            int i = nome.IndexOf(" (fittizi", StringComparison.Ordinal);
            return i < 0 ? nome : nome.Substring(0, i);
        }

        // ------------------------------------------------------------------ comandi

        const float VistaMinima = 160f, VistaApertura = 1500f;
        CartaDisegno m_carta;
        float m_vista = VistaApertura, m_vistaVoluta = VistaApertura;   // metri mostrati in altezza: adesso, e dove sta andando lo zoom
        Vector2 m_perno;                    // il punto dello schermo che resta fermo mentre si ingrandisce
        Vector2? m_viaggio;                 // la mappa sta scorrendo fin qui (voce dell'elenco scelta)
        Vector2 m_giu;                      // dove è stato premuto il mouse
        bool m_premuto, m_trascina;
        Vector2 m_strada;                   // col tocco: di quanto si è spostato il dito da quando si è posato
        readonly int[] m_dito = { -1, -1 };             // col tocco: le dita posate sulla mappa, al più due (-1 = nessuno)
        readonly Vector2[] m_ditoQui = new Vector2[2];  // e dov'erano nel fotogramma prima
        int m_aperta;                       // il fotogramma in cui si è aperta
        Vector2? m_toccato;                 // col tocco: l'ultimo punto della mappa toccato, in metri (lì non c'è un puntatore che passa sopra alle cose)
        int m_scelto = -1;                  // la voce scelta nell'elenco
        readonly int[] m_giro = new int[s_gruppi.Length], m_conta = new int[s_gruppi.Length];

        float VistaMassima => m_info.size * 1.08f;       // un po' di margine: in basso c'è la riga dei tasti
        static float Unita => Hud.U;
        static Rect Schermo => new Rect(0f, 0f, Screen.width, Screen.height);
        float PixelPerMetro => Screen.height / m_vista;
        /// <summary>Il puntatore: il mouse, o il centro dello schermo col pad. In pixel dall'alto a sinistra.</summary>
        static Vector2 Puntatore => Comandi.UsaPad ? new Vector2(Screen.width * 0.5f, Screen.height * 0.5f) : new Vector2(Input.mousePosition.x, Screen.height - Input.mousePosition.y);
        /// <summary>Il punto di cui si dicono nome e cartellino: sotto il puntatore. Col tocco è l'ultimo punto toccato; prima, il centro.</summary>
        Vector2 Indicato => !Tocco.Mostra ? Puntatore : m_toccato.HasValue ? SulloSchermo(m_toccato.Value) : new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
        /// <summary>Col tocco: da qui in giù c'è la riga dei pulsanti, e un dito posato lì non è per la mappa.</summary>
        static float FondoMappa => Screen.height - (Bordo + AltaRiga) * Unita - 2f * Tocco.Mm;
        Vector2 Mondo(Vector2 s) => new Vector2(m_bigCenter.x + (s.x - Screen.width * 0.5f) / PixelPerMetro, m_bigCenter.z - (s.y - Screen.height * 0.5f) / PixelPerMetro);
        Vector2 SulloSchermo(Vector2 p) => new Vector2((p.x - m_bigCenter.x) * PixelPerMetro + Screen.width * 0.5f, (m_bigCenter.z - p.y) * PixelPerMetro + Screen.height * 0.5f);

        void ApriGrande(Ped ped)
        {
            // si apre sul giocatore, con il paese intorno
            m_vista = m_vistaVoluta = VistaApertura;
            if (ped != null) m_bigCenter = new Vector3(ped.transform.position.x, 0f, ped.transform.position.z);
            m_viaggio = null; m_premuto = m_trascina = false; m_scelto = -1; m_toccato = null;
            m_dito[0] = m_dito[1] = -1; m_aperta = Time.frameCount;
            if (m_fissi == null) PreparaFissi();
            if (m_carta == null) m_carta = new CartaDisegno(SalentoWorld.Instance);
        }

        /// <summary>Zoom, spostamento e immagine della mappa grande, a ogni fotogramma.</summary>
        void AggiornaGrande(Ped ped)
        {
            float dt = Time.unscaledDeltaTime;
            // zoom: rotellina verso il puntatore, oppure +/- e Q/E (tenuti premuti) verso il centro
            float scatti = Input.mouseScrollDelta.y, tenuti = 0f;
            if (Comandi.Tasto(KeyCode.KeypadPlus) || Comandi.Tasto(KeyCode.Equals) || Comandi.Tasto(KeyCode.Plus) || Comandi.Tasto(KeyCode.E)) tenuti += dt * 5f;
            if (Comandi.Tasto(KeyCode.KeypadMinus) || Comandi.Tasto(KeyCode.Minus) || Comandi.Tasto(KeyCode.Q)) tenuti -= dt * 5f;
            if (scatti != 0f || tenuti != 0f)
            {
                m_perno = scatti != 0f ? Puntatore : new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
                m_vistaVoluta = Mathf.Clamp(m_vistaVoluta * Mathf.Pow(1.3f, -(scatti + tenuti)), VistaMinima, VistaMassima);
                if (scatti != 0f) m_viaggio = null;
            }
            if (Tocco.Attivo) Gesti();
            float prima = m_vista;
            m_vista = Mathf.Abs(m_vista / m_vistaVoluta - 1f) < 0.002f ? m_vistaVoluta : m_vista * Mathf.Pow(m_vistaVoluta / m_vista, 1f - Mathf.Exp(-14f * dt));
            if (m_vista != prima && !m_viaggio.HasValue)
            {
                float k = (prima - m_vista) / Screen.height;        // il punto sotto il perno resta dov'è
                m_bigCenter.x += (m_perno.x - Screen.width * 0.5f) * k;
                m_bigCenter.z -= (m_perno.y - Screen.height * 0.5f) * k;
            }

            // spostamento: WASD, frecce o levetta sinistra (il trascinamento è in Tocchi)
            var passo = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
            if (passo.sqrMagnitude > 0.01f)
            {
                m_viaggio = null;
                m_bigCenter += new Vector3(passo.x, 0f, passo.y) * (m_vista * 0.9f * dt);
            }

            if (Comandi.Giu(KeyCode.C) && ped != null)
            {
                m_viaggio = new Vector2(ped.transform.position.x, ped.transform.position.z);
                m_vistaVoluta = Mathf.Min(m_vistaVoluta, VistaApertura);
            }
            // elenco: H (croce giù) cambia voce, R (croce destra) va al prossimo di quella voce
            if (Comandi.Giu(KeyCode.H)) CambiaVoce();
            if (Comandi.Giu(KeyCode.R) && m_scelto >= 0) VaiAlProssimo(m_scelto);
            if (Comandi.UsaPad && Comandi.Giu(KeyCode.Return)) Segna(Puntatore);       // col pad si punta col mirino al centro

            if (m_viaggio.HasValue)
            {
                Vector2 qui = new Vector2(m_bigCenter.x, m_bigCenter.z), verso = Vector2.Lerp(qui, m_viaggio.Value, 1f - Mathf.Exp(-9f * dt));
                if ((m_viaggio.Value - verso).magnitude * PixelPerMetro < 0.5f) { verso = m_viaggio.Value; m_viaggio = null; }
                m_bigCenter = new Vector3(verso.x, 0f, verso.y);
            }

            // il centro non esce dal riquadro del Salento
            float mezzo = Mathf.Max(0f, (VistaMassima - m_vista) * 0.5f), cx = m_info.minX + m_info.size * 0.5f, cz = m_info.minZ + m_info.size * 0.5f;
            m_bigCenter.x = Mathf.Clamp(m_bigCenter.x, cx - mezzo, cx + mezzo);
            m_bigCenter.z = Mathf.Clamp(m_bigCenter.z, cz - mezzo, cz + mezzo);

            m_carta.Aggiorna(new Vector2(m_bigCenter.x, m_bigCenter.z), m_vista, Screen.width, Screen.height, m_percorso.Punti, m_percorso.Versione);
        }

        /// <summary>
        /// Col tocco: un dito trascina la mappa, due la ingrandiscono attorno al punto che hanno in mezzo (e la trascinano insieme),
        /// un tocco senza muoversi mette o toglie il segnaposto, un tocco sull'elenco sceglie la voce. Si legge tutto dalle dita, perché
        /// il clic di sempre ne vede una sola. Contano solo quelle posate sulla mappa da quando è aperta: non il pollice rimasto
        /// sul gas da prima, non quello che tiene premuto "+" nella riga in basso.
        /// </summary>
        void Gesti()
        {
            bool due = m_dito[0] >= 0 && m_dito[1] >= 0;        // erano già in due: se ci restano, la distanza fra loro fa lo zoom
            float prima = (m_ditoQui[0] - m_ditoQui[1]).magnitude;
            Vector2 mosso = Vector2.zero;
            int viste = 0;

            void Dito(int id, bool posato, Vector2 qui)
            {
                int k = m_dito[0] == id ? 0 : m_dito[1] == id ? 1 : -1;
                if (k < 0 && posato) k = Posato(id, qui);
                if (k < 0) return;
                mosso += qui - m_ditoQui[k];
                m_ditoQui[k] = qui;
                viste |= 1 << k;
            }

            int tocchi = Input.touchCount;
            for (int i = 0; i < tocchi; i++)
            {
                Touch t = Input.GetTouch(i);
                if (t.phase != TouchPhase.Ended && t.phase != TouchPhase.Canceled)
                    Dito(t.fingerId, t.phase == TouchPhase.Began, new Vector2(t.position.x, Screen.height - t.position.y));
            }
            // sul PC, in prova, il dito è il mouse
            if (tocchi == 0 && !Application.isMobilePlatform && Input.GetMouseButton(0))
                Dito(0, Input.GetMouseButtonDown(0), new Vector2(Input.mousePosition.x, Screen.height - Input.mousePosition.y));
            // chi non si è visto si è alzato (o è sparito senza dirlo: la finestra ha perso il fuoco)
            for (int k = 0; k < 2; k++) if ((viste & 1 << k) == 0) m_dito[k] = -1;

            if (!m_premuto) return;
            if (viste == 0)
            {
                // tutte le dita su: se nessuna si è mossa era un tocco
                m_premuto = false;
                if (m_trascina) return;
                m_toccato = SegnoSotto(m_giu, out var segno) ? segno.p : Mondo(m_giu);
                Segna(m_giu);
                return;
            }

            // la mappa segue le dita: con due, il punto che hanno in mezzo
            if (viste == 3) mosso *= 0.5f;
            m_strada += mosso;
            float soglia = 1.5f * Tocco.Mm;         // un dito che tocca non sta mai fermo del tutto
            if (m_strada.sqrMagnitude > soglia * soglia) m_trascina = true;
            if (!m_trascina) return;
            if (mosso != Vector2.zero)
            {
                m_viaggio = null;
                m_bigCenter += new Vector3(-mosso.x, 0f, mosso.y) / PixelPerMetro;
            }
            float ora = (m_ditoQui[0] - m_ditoQui[1]).magnitude;
            if (!due || viste != 3 || prima <= 1f || ora <= 1f || ora == prima) return;
            // subito, senza la rincorsa della rotellina: la mappa deve restare sotto le dita
            float nuova = Mathf.Clamp(m_vista * prima / ora, VistaMinima, VistaMassima), quanto = (m_vista - nuova) / Screen.height;
            Vector2 perno = (m_ditoQui[0] + m_ditoQui[1]) * 0.5f;
            m_bigCenter.x += (perno.x - Screen.width * 0.5f) * quanto;
            m_bigCenter.z -= (perno.y - Screen.height * 0.5f) * quanto;
            m_vista = m_vistaVoluta = nuova;
            m_viaggio = null;
        }

        /// <summary>Un dito si è appena posato: se è per la mappa prende uno dei due posti (0 o 1), se no -1.</summary>
        int Posato(int id, Vector2 qui)
        {
            // non è per la mappa il dito che l'ha appena aperta dal radar, né quello sulla riga in basso: lì preme un pulsante (Tocco.Zona)
            if (Time.frameCount == m_aperta || qui.y > FondoMappa) return -1;
            int voce = VoceSotto(qui);
            if (voce >= 0) { VaiAlProssimo(voce); return -1; }
            int k = m_dito[0] < 0 ? 0 : m_dito[1] < 0 ? 1 : -1;
            if (k < 0) return -1;       // un terzo dito
            m_dito[k] = id; m_ditoQui[k] = qui;
            if (m_dito[1 - k] < 0) { m_premuto = true; m_trascina = false; m_giu = qui; m_strada = Vector2.zero; }
            else m_trascina = true;     // con due dita non è un tocco da segnaposto
            return k;
        }

        /// <summary>Mouse: clic sull'elenco, clic sulla mappa (segnaposto), trascinamento.</summary>
        void Tocchi(Event e)
        {
            if (e.button != 0) return;
            if (Tocco.Attivo)
            {
                // col tocco si legge tutto dalle dita, che possono essere più d'una, mentre questo clic è solo della prima: Gesti
                if (e.type == EventType.MouseDown) e.Use();
                return;
            }
            if (e.type == EventType.MouseDown)
            {
                int voce = VoceSotto(e.mousePosition);
                if (voce >= 0) VaiAlProssimo(voce);
                else { m_premuto = true; m_trascina = false; m_giu = e.mousePosition; }
                e.Use();
            }
            else if (e.type == EventType.MouseDrag && m_premuto)
            {
                if ((e.mousePosition - m_giu).sqrMagnitude > 25f) m_trascina = true;
                if (m_trascina)
                {
                    m_viaggio = null;
                    m_bigCenter += new Vector3(-e.delta.x, 0f, e.delta.y) / PixelPerMetro;
                }
                e.Use();
            }
            else if (e.type == EventType.MouseUp && m_premuto)
            {
                m_premuto = false;
                if (!m_trascina) Segna(e.mousePosition);
                e.Use();
            }
        }

        /// <summary>Mette il segnaposto nel punto dello schermo (o proprio sull'icona che c'è lì), o lo toglie se il punto ci sta sopra.</summary>
        void Segna(Vector2 s)
        {
            if (Segnaposto.HasValue)
            {
                var r = Spillo(SulloSchermo(new Vector2(Segnaposto.Value.x, Segnaposto.Value.z)), 30f * Unita);
                float aria = Tocco.Attivo ? 2.5f * Tocco.Mm : 5f;       // un dito è più largo della punta del mouse
                if (new Rect(r.x - aria, r.y - aria, r.width + 2f * aria, r.height + 2f * aria).Contains(s))
                {
                    Segnaposto = null;
                    SalentoAudio.PlayUi("hit");
                    return;
                }
            }
            Vector2 p = SegnoSotto(s, out var segno) ? segno.p : Mondo(s);
            Segnaposto = new Vector3(p.x, 0f, p.y);
            SalentoAudio.PlayUi("ui_ok");
        }

        void CambiaVoce()
        {
            for (int k = 1; k <= s_gruppi.Length; k++)
            {
                int g = (Mathf.Max(m_scelto, -1) + k) % s_gruppi.Length;
                if (m_conta[g] == 0) continue;
                m_scelto = g;
                SalentoAudio.PlayUi("ui_ok");
                return;
            }
        }

        readonly List<(float d, Vector2 p)> m_vicini = new List<(float d, Vector2 p)>();

        /// <summary>Porta la mappa sul posto più vicino al giocatore fra quelli della voce; scegliendola ancora, sul seguente.</summary>
        void VaiAlProssimo(int g)
        {
            if (g != m_scelto) { m_scelto = g; m_giro[g] = 0; }
            var ped = Ped.Instance;
            var io = ped != null ? new Vector2(ped.transform.position.x, ped.transform.position.z) : Vector2.zero;
            m_vicini.Clear();
            foreach (var s in m_segni) if ((int)s.gruppo == g) m_vicini.Add(((s.p - io).sqrMagnitude, s.p));
            foreach (var s in m_fissi) if ((int)s.gruppo == g) m_vicini.Add(((s.p - io).sqrMagnitude, s.p));
            if (m_vicini.Count == 0) return;
            m_vicini.Sort((a, b) => a.d.CompareTo(b.d));
            m_viaggio = m_vicini[m_giro[g]++ % m_vicini.Count].p;
            m_vistaVoluta = Mathf.Min(m_vistaVoluta, g == (int)Gruppo.Botteghe ? 500f : 1100f);
            SalentoAudio.PlayUi("ui_ok");
        }

        // ------------------------------------------------------------------ disegno

        readonly List<Rect> m_posti = new List<Rect>(256);                              // i posti già presi: niente si copre
        readonly List<(Rect r, Segno s)> m_messi = new List<(Rect r, Segno s)>(256);    // le icone disegnate, per il puntatore
        readonly List<List<Carta.Scritta>> m_vie = new List<List<Carta.Scritta>>();
        readonly Dictionary<string, Vector2> m_ultimo = new Dictionary<string, Vector2>();   // dove sta già scritto un nome di via
        readonly Dictionary<string, float> m_larghezze = new Dictionary<string, float>();
        static readonly GUIContent s_misura = new GUIContent();
        static GUIStyle s_scritta;
        static readonly Color s_inchiostro = new Color(0.23f, 0.18f, 0.14f), s_alone = new Color(1f, 0.985f, 0.94f, 0.92f), s_fuori = new Color32(24, 16, 11, 255);

        void DisegnaGrande(Ped ped)
        {
            GUI.depth = -20;        // sopra all'HUD
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, Screen.width, Screen.height));
            Tocchi(Event.current);
            if (Event.current.type != EventType.Repaint) return;
            if (s_scritta == null)
            {
                s_scritta = new GUIStyle(GUI.skin.label) { font = Hud.Carattere(Hud.Mano.Forte), richText = false, wordWrap = false, alignment = TextAnchor.MiddleCenter, clipping = TextClipping.Overflow };
                s_scritta.normal.textColor = Color.white;       // il colore lo dà GUI.color
            }

            float u = Unita, W = Screen.width, H = Screen.height;
            var tutto = Schermo;
            GUI.color = Carta.Mare;
            GUI.DrawTexture(tutto, m_white);
            GUI.color = Color.white;
            if (m_carta.Immagine != null) GUI.DrawTexture(tutto, m_carta.Immagine, ScaleMode.StretchToFill, false);
            else Riquadri(tutto, m_bigCenter, PixelPerMetro);       // mentre si prepara (o senza shader): le immagini della minimappa

            // prima si decide chi sta dove, dal più importante; poi si disegna, col più importante sopra
            m_posti.Clear(); m_messi.Clear(); m_ultimo.Clear();
            Conta();
            // il bordo di legno, l'elenco, la riga in basso con la scala, e la N
            float legno = Bordo * u;
            m_posti.Add(new Rect(0f, 0f, W, legno + 14f * u)); m_posti.Add(new Rect(0f, 0f, legno, H)); m_posti.Add(new Rect(W - legno, 0f, legno, H));
            m_posti.Add(Elenco(u)); m_posti.Add(new Rect(0f, H - (Bordo + AltaRiga) * u, W, (Bordo + AltaRiga) * u)); m_posti.Add(new Rect(0f, H - (Bordo + AltaRiga + 44f) * u, (Bordo + 250f) * u, 44f * u));
            m_posti.Add(new Rect(W * 0.5f - 24f * u, 0f, 48f * u, (Bordo + 48f) * u));
            Vector2 io = ped != null ? SulloSchermo(new Vector2(ped.transform.position.x, ped.transform.position.z)) : new Vector2(-999f, -999f);
            m_posti.Add(Attorno(io, 26f * u));

            for (int i = m_segni.Count - 1; i >= 0; i--) MettiSegno(m_segni[i], 27f * u, true);
            int primiFissi = m_messi.Count;
            m_scritteNomi.Clear();
            NomiPaesi(u);
            for (int i = 0; i < m_fissi.Count; i++) if (m_fissi[i].gruppo == Gruppo.Luoghi && m_vista < m_fissi[i].vista) MettiSegno(m_fissi[i], 23f * u, false);
            for (int i = 0; i < m_messi.Count; i++) NomeAccanto(m_messi[i].r, m_messi[i].s, u);
            Targhe(u);
            LiberaPercorso(u);
            NomiVie(u);
            int prime = m_messi.Count;
            for (int i = 0; i < m_fissi.Count; i++) if (m_fissi[i].gruppo == Gruppo.Botteghe && m_vista < m_fissi[i].vista) MettiSegno(m_fissi[i], 18f * u, false);
            for (int i = prime; i < m_messi.Count; i++) NomeAccanto(m_messi[i].r, m_messi[i].s, u);
            Mari(u);

            for (int i = m_scritteNomi.Count - 1; i >= 0; i--) Scrivi(m_scritteNomi[i]);
            for (int i = m_messi.Count - 1; i >= primiFissi; i--) Bollo(m_messi[i].r, m_messi[i].s, 1f);
            for (int i = primiFissi - 1; i >= 0; i--) Bollo(m_messi[i].r, m_messi[i].s, 1f);

            if (Segnaposto.HasValue) GUI.DrawTexture(Spillo(SulloSchermo(new Vector2(Segnaposto.Value.x, Segnaposto.Value.z)), 30f * u), m_spillo);
            if (ped != null) Freccia(io, ped.transform.eulerAngles.y, 1.5f * u);

            RigaInBasso(u);
            Telaio(u);
            DisegnaElenco(u);
            SottoIlPuntatore(u, io);
            if (Comandi.UsaPad) Mirino(new Vector2(W * 0.5f, H * 0.5f));
            GUI.color = Color.white;
        }

        const float Bordo = 48f, AltaRiga = 48f;       // il legno attorno alla mappa, e la riga dei tasti

        /// <summary>La mappa sta dentro il tamburello: legno attorno, sonagli in alto, il nord in mezzo.</summary>
        void Telaio(float u)
        {
            float W = Screen.width, H = Screen.height, m = Mathf.Round(16f * u);
            GUI.color = s_fuori;
            float s = m + 12f * u;          // fin sotto il legno: così la mappa non spunta dagli angoli tondi
            GUI.DrawTexture(new Rect(0f, 0f, W, s), m_white); GUI.DrawTexture(new Rect(0f, H - s, W, s), m_white);
            GUI.DrawTexture(new Rect(0f, s, s, H - 2f * s), m_white); GUI.DrawTexture(new Rect(W - s, s, s, H - 2f * s), m_white);
            GUI.color = Color.white;
            Menu.Legno(new Rect(m - 2f, m - 2f, W - 2f * m + 4f, H - 2f * m + 4f), true);
            // la N lascia il posto a un'icona che si vede comunque (missione, obiettivo...)
            var nord = new Rect(W * 0.5f - 18f * u, (Bordo + 4f) * u, 36f * u, 40f * u);
            for (int i = 0; i < m_messi.Count; i++) if (m_messi[i].r.Overlaps(nord)) return;
            Hud.Scritta("N", W * 0.5f, (Bordo + 36f) * u, 28f * u, Hud.Rosso, 0.5f);
        }

        static Rect Attorno(Vector2 c, float lato) => new Rect(c.x - lato * 0.5f, c.y - lato * 0.5f, lato, lato);

        bool Libero(Rect r)
        {
            for (int i = 0; i < m_posti.Count; i++) if (m_posti[i].Overlaps(r)) return false;
            return true;
        }

        /// <summary>Un'icona, se il suo posto non è già preso da una più importante: ingrandendo si separano.</summary>
        void MettiSegno(in Segno s, float lato, bool sempre)
        {
            Vector2 p = SulloSchermo(s.p);
            if (p.x < -lato || p.y < -lato || p.x > Screen.width + lato || p.y > Screen.height + lato) return;
            if (s.icona < 0) lato *= 0.6f;
            bool prima = s.gruppo <= Gruppo.Pattuglie;      // missioni, obiettivo, nemici: si vedono comunque
            if (!prima && !Libero(Attorno(p, lato * (sempre ? 0.55f : 1.16f)))) return;
            var r = Attorno(p, lato);
            m_posti.Add(Attorno(p, lato * 1.16f));          // col suo contorno scuro
            m_messi.Add((r, s));
        }

        /// <summary>Il tondo colorato con l'icona bianca. Senza foglio delle icone resta un quadratino.</summary>
        void Bollo(Rect r, in Segno s, float alfa)
        {
            Color c = s.colore;
            c.a = alfa;
            if (m_icone == null) { GUI.color = c; GUI.DrawTexture(r, m_white); GUI.color = Color.white; return; }
            float orlo = Mathf.Max(1f, r.width * 0.07f);
            GUI.color = new Color(0f, 0f, 0f, 0.75f * alfa);
            Casella(new Rect(r.x - orlo, r.y - orlo, r.width + 2f * orlo, r.height + 2f * orlo), 0);
            GUI.color = c;
            Casella(r, 0);
            GUI.color = new Color(1f, 1f, 1f, alfa);
            if (s.icona >= 0) Casella(Attorno(r.center, r.width * 0.74f), s.icona);
            GUI.color = Color.white;
        }

        void Casella(Rect r, int i)
        {
            float l = 1f / m_nomiIcone.lato;
            GUI.DrawTextureWithTexCoords(r, m_icone, new Rect(i % m_nomiIcone.lato * l, 1f - (i / m_nomiIcone.lato + 1) * l, l, l));
        }

        void Freccia(Vector2 p, float giro, float scala)
        {
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(giro, p);
            GUI.DrawTexture(new Rect(p.x - 9.35f * scala, p.y - 11f * scala, 18.7f * scala, 22f * scala), m_arrow);
            GUI.matrix = m0;
        }

        // ---- scritte

        struct Voce { public string testo; public Vector2 p; public float angolo; public int corpo; public Color colore, alone; public bool targa; public Hud.Mano mano; public bool tufo; }
        readonly List<Voce> m_scritteNomi = new List<Voce>(128);

        /// <summary>Larghezza di un testo: misurata una volta sola, a corpo 20.</summary>
        float Larga(string testo, int corpo)
        {
            if (!m_larghezze.TryGetValue(testo, out float l))
            {
                s_misura.text = testo;
                s_scritta.fontSize = 20;
                m_larghezze[testo] = l = s_scritta.CalcSize(s_misura).x;
            }
            return l * corpo / 20f;
        }

        void Scrivi(in Voce v)
        {
            if (v.tufo) { Hud.Scritta(v.testo, v.p.x, v.p.y + v.corpo * 0.5f, v.corpo, v.colore, 0.5f); return; }
            var m0 = GUI.matrix;
            if (v.angolo != 0f) GUIUtility.RotateAroundPivot(-v.angolo, v.p);
            s_scritta.font = Hud.Carattere(v.mano);
            var r = new Rect(v.p.x - 300f, v.p.y - 40f, 600f, 80f);
            s_scritta.fontSize = v.corpo;
            if (v.targa)
            {
                var t = new Rect(v.p.x - v.corpo * 1.6f, v.p.y - v.corpo * 0.7f, v.corpo * 3.2f, v.corpo * 1.4f);
                GUI.color = Color.white;
                GUI.DrawTexture(new Rect(t.x - 1.5f, t.y - 1.5f, t.width + 3f, t.height + 3f), m_white);
                GUI.color = v.alone;
                GUI.DrawTexture(t, m_white);
            }
            else
            {
                float b = Mathf.Max(1f, v.corpo * 0.09f);
                GUI.color = v.alone;
                for (int k = 0; k < s_bordo.Length; k++) GUI.Label(new Rect(r.x + s_bordo[k].x * b, r.y + s_bordo[k].y * b, r.width, r.height), v.testo, s_scritta);
            }
            GUI.color = v.colore;
            GUI.Label(r, v.testo, s_scritta);
            GUI.color = Color.white;
            GUI.matrix = m0;
        }

        /// <summary>I nomi dei paesi da lontano: sopra l'abitato, sotto o ai lati se il posto è preso.</summary>
        void NomiPaesi(float u)
        {
            if (m_vista < 2300f) return;
            if (m_nomi == null) PreparaNomi();
            for (int i = 0; i < m_nomi.Count; i++)
            {
                var n = m_nomi[i];
                Vector2 c = SulloSchermo(new Vector2(n.centro.x, n.centro.z));
                float r = n.raggio * 0.8f * PixelPerMetro;
                if (c.x + r < 0f || c.y + r < 0f || c.x - r > Screen.width || c.y - r > Screen.height) continue;
                int corpo = Mathf.RoundToInt(Mathf.Clamp(14f + n.raggio / 95f, 17f, 27f) * (m_vista > 16000f ? 0.85f : 1f) * u);
                float w = Hud.LargaScritta(n.testo, corpo) + 10f * u, h = corpo * 1.7f;
                for (int k = 0; k < 4; k++)
                {
                    Vector2 p = k == 0 ? new Vector2(c.x, c.y - r - h * 0.6f) : k == 1 ? new Vector2(c.x, c.y + r + h * 0.6f)
                              : k == 2 ? new Vector2(c.x + r + w * 0.5f, c.y) : new Vector2(c.x - r - w * 0.5f, c.y);
                    var posto = new Rect(p.x - w * 0.5f, p.y - h * 0.5f, w, h);
                    if (!Libero(posto)) continue;
                    m_posti.Add(posto);
                    m_scritteNomi.Add(new Voce { testo = n.testo, p = p, corpo = corpo, colore = Hud.Tufo, tufo = true });
                    break;
                }
            }
        }

        /// <summary>Il nome di un luogo a destra della sua icona, o a sinistra.</summary>
        void NomeAccanto(Rect r, in Segno s, float u)
        {
            float da = s.scritta > 0f ? s.scritta : s.gruppo <= Gruppo.Obiettivo ? 12000f : s.gruppo == Gruppo.Barche || s.gruppo == Gruppo.Jet ? 700f : 1800f;
            if (m_vista > da || s.icona < 0) return;
            int corpo = Mathf.RoundToInt((s.gruppo == Gruppo.Botteghe ? 15f : s.gruppo <= Gruppo.Obiettivo ? 19f : 17f) * u);
            float w = Larga(s.nome, corpo), h = corpo * 1.2f;
            for (int k = 0; k < 2; k++)
            {
                var p = new Vector2(k == 0 ? r.xMax + 5f * u + w * 0.5f : r.x - 5f * u - w * 0.5f, r.center.y);
                var posto = new Rect(p.x - w * 0.5f - corpo * 0.12f, p.y - h * 0.5f, w + corpo * 0.24f, h);      // col suo contorno
                if (!Libero(posto)) continue;
                m_posti.Add(posto);
                m_scritteNomi.Add(new Voce { testo = s.nome, p = p, corpo = corpo, colore = Color.Lerp(s.colore, Color.black, 0.45f), alone = s_alone });
                return;
            }
        }

        /// <summary>I nomi delle vie non vanno sopra alla strada da fare: una fila di quadratini le tiene il posto.</summary>
        void LiberaPercorso(float u)
        {
            var punti = m_percorso.Punti;
            float passo = 14f * u, manca = 0f;
            for (int i = 1; i < punti.Count; i++)
            {
                Vector2 a = SulloSchermo(punti[i - 1]), b = SulloSchermo(punti[i]);
                float l = (b - a).magnitude;
                if (Mathf.Max(a.x, b.x) < 0f || Mathf.Max(a.y, b.y) < 0f || Mathf.Min(a.x, b.x) > Screen.width || Mathf.Min(a.y, b.y) > Screen.height) { manca = 0f; continue; }
                for (; manca <= l && l > 0f; manca += passo)
                {
                    Vector2 p = a + (b - a) * (manca / l);
                    if (p.x > 0f && p.y > 0f && p.x < Screen.width && p.y < Screen.height) m_posti.Add(Attorno(p, 9f * u));
                }
                manca -= l;
            }
        }

        /// <summary>I nomi delle vie, lungo le vie: prima le più importanti, e solo dove ci stanno.</summary>
        void NomiVie(float u)
        {
            m_carta.Nomi(m_vie);
            float k = PixelPerMetro, lontano = 420f * u;
            for (int classe = 0; classe < 4; classe++)
            {
                if (m_vista > (classe == 0 ? 9000f : classe == 1 ? 2400f : classe == 2 ? 1250f : 520f)) return;
                int corpo = Mathf.RoundToInt((classe == 1 ? 17f : classe == 3 ? 14f : 16f) * u);
                float h = corpo * 1.25f;
                foreach (var lista in m_vie)
                    for (int i = 0; i < lista.Count; i++)
                    {
                        var v = lista[i];
                        if (v.classe != classe) continue;
                        Vector2 p = SulloSchermo(v.p);
                        if (p.x < 0f || p.y < 0f || p.x > Screen.width || p.y > Screen.height) continue;
                        float w = Larga(v.testo, corpo);
                        if (w > v.lunga * k * 1.15f) continue;
                        if (m_ultimo.TryGetValue(v.testo, out var u0) && (u0 - p).sqrMagnitude < lontano * lontano) continue;
                        // lungo la via il posto è una fila di quadratini
                        float a = v.angolo * Mathf.Deg2Rad;
                        var d = new Vector2(Mathf.Cos(a), -Mathf.Sin(a));
                        int n = Mathf.Max(1, Mathf.CeilToInt(w / h));
                        bool libero = true;
                        for (int j = 0; j <= n && libero; j++) libero = Libero(Attorno(p + d * (w * ((float)j / n - 0.5f)), h));
                        if (!libero) continue;
                        for (int j = 0; j <= n; j++) m_posti.Add(Attorno(p + d * (w * ((float)j / n - 0.5f)), h));
                        m_ultimo[v.testo] = p;
                        m_scritteNomi.Add(new Voce { testo = v.testo, p = p, angolo = v.angolo, corpo = corpo, colore = s_inchiostro, alone = s_alone });
                    }
            }
        }

        /// <summary>Targhette blu col numero delle statali ("SS101"), una ogni tanto lungo la strada.</summary>
        void Targhe(float u)
        {
            if (m_targhe == null) PreparaTarghe();
            int corpo = Mathf.RoundToInt(14f * u), prima = m_posti.Count;
            foreach (var (sigla, dove) in m_targhe)
            {
                Vector2 p = SulloSchermo(new Vector2(dove.x, dove.z));
                var r = new Rect(p.x - corpo * 1.7f, p.y - corpo * 0.85f, corpo * 3.4f, corpo * 1.7f);
                if (r.x < 4f || r.y < 4f || r.xMax > Screen.width - 4f || r.yMax > Screen.height - 4f || !Libero(r)) continue;
                var largo = new Rect(r.x - 110f * u, r.y - 110f * u, r.width + 220f * u, r.height + 220f * u);      // non troppo fitte
                bool rada = true;
                for (int j = prima; j < m_posti.Count && rada; j++) rada = !m_posti[j].Overlaps(largo);
                if (!rada) continue;
                m_posti.Add(r);
                m_scritteNomi.Add(new Voce { testo = sigla, p = p, corpo = corpo, colore = Color.white, alone = new Color(0.08f, 0.25f, 0.58f), targa = true });
            }
        }

        void Mari(float u)
        {
            if (m_vista < 6000f) return;
            Mare_("Mar Ionio", new Vector2(-9900f, -7000f), u);
            Mare_("Mare Adriatico", new Vector2(11500f, 5200f), u);
        }

        void Mare_(string nome, Vector2 dove, float u)
        {
            int corpo = Mathf.RoundToInt(40f * u);
            Vector2 p = SulloSchermo(dove);
            float larga = Hud.LargaRiga(nome, corpo, Hud.Mano.Penna);
            if (!Libero(new Rect(p.x - larga * 0.5f, p.y - corpo * 0.7f, larga, corpo * 1.4f))) return;
            m_scritteNomi.Add(new Voce { testo = nome, p = p, corpo = corpo, mano = Hud.Mano.Penna, colore = new Color(0.90f, 0.96f, 1f), alone = new Color(0.25f, 0.48f, 0.62f, 0.5f) });
        }

        // ---- puntatore

        bool SegnoSotto(Vector2 s, out Segno segno)
        {
            segno = default;
            float meglio = float.MaxValue, aria = Tocco.Attivo ? 1.5f * Tocco.Mm : 5f;
            for (int i = 0; i < m_messi.Count; i++)
            {
                var r = m_messi[i].r;
                float d = (r.center - s).magnitude;
                if (d > r.width * 0.5f + aria || d >= meglio) continue;
                meglio = d;
                segno = m_messi[i].s;
            }
            return meglio < float.MaxValue;
        }

        /// <summary>Il cartellino con nome, tipo e distanza dell'icona sotto il puntatore.</summary>
        void SottoIlPuntatore(float u, Vector2 io)
        {
            Vector2 q = Indicato;
            if (Tocco.Mostra && !m_toccato.HasValue) return;        // col tocco il cartellino è dell'icona toccata
            if (m_trascina && m_premuto || VoceSotto(q) >= 0 || !SegnoSotto(q, out var s)) return;
            float metri = (SulloSchermo(s.p) - io).magnitude / PixelPerMetro;
            string sotto = Ped.Instance == null ? s.sotto : $"{s.sotto} · {(metri < 1000f ? $"{Mathf.Round(metri / 10f) * 10f:0} m" : $"{metri / 1000f:0.0} km")}";
            float w = Mathf.Max(Hud.LargaRiga(s.nome, 25f * u), Hud.LargaRiga(sotto, 21f * u, Hud.Mano.Corsivo)) + 44f * u, h = 72f * u, orlo = (Bordo + 4f) * u;
            Vector2 p = SulloSchermo(s.p);
            var r = new Rect(Mathf.Clamp(p.x - w * 0.5f, orlo, Screen.width - w - orlo), p.y - h - 22f * u, w, h);
            if (r.y < orlo) r.y = p.y + 22f * u;
            // non sopra all'elenco né alla riga in basso
            var elenco = Elenco(u);
            if (r.Overlaps(elenco)) r.x = elenco.x - w - 6f * u;
            r.y = Mathf.Min(r.y, Screen.height - (Bordo + AltaRiga + 6f) * u - h);
            Menu.Targa(r);
            Hud.Testo(s.nome, new Rect(r.x + 18f * u, r.y + 9f * u, r.width - 36f * u, 30f * u), 25f * u, Hud.Tufo, TextAnchor.MiddleCenter);
            Hud.Testo(sotto, new Rect(r.x + 18f * u, r.y + 37f * u, r.width - 36f * u, 26f * u), 21f * u, Menu.Tenue, TextAnchor.MiddleCenter, Hud.Mano.Corsivo);
        }

        // ---- elenco a destra

        void Conta()
        {
            Array.Clear(m_conta, 0, m_conta.Length);
            foreach (var s in m_segni) m_conta[(int)s.gruppo]++;
            foreach (var s in m_fissi) if (s.gruppo == Gruppo.Luoghi) m_conta[(int)s.gruppo]++;       // le botteghe sono troppe per girarle una a una
        }

        const float RigaElenco = 32f;

        int Voci()
        {
            int righe = 0;
            foreach (int n in m_conta) if (n > 0) righe++;
            return righe;
        }

        /// <summary>Quanto è alta una riga dell'elenco. Col tocco più di sempre, che per un dito è stretta: quanto ci sta fra il legno e la riga in basso.</summary>
        float AltaVoce(float u, int righe)
        {
            float alta = RigaElenco * u;
            if (!Tocco.Attivo || righe == 0) return alta;
            float posto = Screen.height - (2f * Bordo + AltaRiga + 48f) * u;
            return Mathf.Max(alta, Mathf.Min(posto / righe, 5.5f * Tocco.Mm));
        }

        Rect Elenco(float u)
        {
            int righe = Voci();
            float w = 286f * u, h = righe * AltaVoce(u, righe) + 20f * u;
            return new Rect(Screen.width - w - (Bordo + 14f) * u, (Bordo + 14f) * u, w, h);
        }

        int VoceSotto(Vector2 p)
        {
            float u = Unita;
            var r = Elenco(u);
            if (!r.Contains(p)) return -1;
            int riga = Mathf.FloorToInt((p.y - r.y - 10f * u) / AltaVoce(u, Voci()));
            if (riga < 0) return -1;
            for (int g = 0; g < m_conta.Length; g++) if (m_conta[g] > 0 && riga-- == 0) return g;
            return -1;
        }

        void DisegnaElenco(float u)
        {
            var r = Elenco(u);
            Menu.Targa(r);
            int sopra = Comandi.UsaPad || Tocco.Attivo ? -1 : VoceSotto(Puntatore);      // col tocco niente ci passa sopra
            float y = r.y + 10f * u, alta = AltaVoce(u, Voci());
            for (int g = 0; g < m_conta.Length; g++)
            {
                if (m_conta[g] == 0) continue;
                var riga = new Rect(r.x + 10f * u, y, r.width - 20f * u, alta);
                bool scelto = g == m_scelto;
                if (scelto) Hud.Arrotondato(riga, Hud.Tufo, 7f * u);
                else if (g == sopra) Hud.Arrotondato(riga, new Color(1f, 0.92f, 0.78f, 0.12f), 7f * u);
                Bollo(Attorno(new Vector2(riga.x + 20f * u, riga.center.y), (m_iconaGruppo[g] < 0 ? 14f : 25f) * u), new Segno { icona = m_iconaGruppo[g], colore = s_gruppi[g].colore }, 1f);
                Hud.Testo(s_gruppi[g].nome, new Rect(riga.x + 42f * u, riga.y, riga.width - 92f * u, alta), 22f * u, scelto ? Menu.Inchiostro : Hud.Panna);
                Hud.Testo(Hud.Numero(m_conta[g]), new Rect(riga.xMax - 50f * u, riga.y, 42f * u, alta), 21f * u, scelto ? Menu.Inchiostro : Menu.Tenue, TextAnchor.MiddleRight);
                y += alta;
            }
        }

        // ---- in basso: dove punta il mouse, la scala, i tasti

        // nome: come si chiama il gesto; altrimenti il tasto (None = quello che apre la mappa). Senza "cosa" sta attaccato a quello dopo
        static readonly (string nome, KeyCode tasto, string cosa)[] s_tastiMouse =
        {
            ("Rotellina", KeyCode.None, "Zoom"), ("Trascina", KeyCode.None, "Sposta"), ("Click sx", KeyCode.None, "Segnaposto"), (null, KeyCode.C, "Torna da te"), (null, KeyCode.None, "Chiudi"),
        }, s_tastiPad =
        {
            (null, KeyCode.Q, null), (null, KeyCode.Plus, "Zoom"), (null, KeyCode.W, "Sposta"), (null, KeyCode.Return, "Segnaposto"), (null, KeyCode.H, null), (null, KeyCode.R, "Elenco"), (null, KeyCode.None, "Chiudi"),
        };
        string m_dove = "";
        float m_prossimoDove;
        static readonly float[] s_scale = { 10f, 20f, 50f, 100f, 200f, 500f, 1000f, 2000f, 5000f, 10000f };

        void RigaInBasso(float u)
        {
            float b = Bordo * u, h = AltaRiga * u;
            var r = new Rect(b, Screen.height - b - h, Screen.width - 2f * b, h);
            Menu.Tinta(new Rect(r.x - 6f * u, r.y, r.width + 12f * u, r.height + 6f * u), new Color32(34, 24, 18, 250));      // i bordi finiscono sotto il legno
            Menu.Tinta(new Rect(r.x, r.y, r.width, Mathf.Max(1f, 2f * u)), new Color32(214, 206, 190, 255));
            if (Time.unscaledTime > m_prossimoDove)
            {
                m_prossimoDove = Time.unscaledTime + 0.12f;
                string dove = Dove(Mondo(Indicato));
                if (dove != m_dove) m_dove = dove;
            }
            // i tasti a destra, stretti se non ci stanno; a sinistra il posto sotto il puntatore
            float larghi = TastiInBasso(0f, r, u, false), k = Mathf.Min(1f, r.width * 0.72f / larghi);
            if (k < 1f && Tocco.Mostra) larghi = TastiInBasso(0f, r, u * k, false);      // lì gli stacchi sono in millimetri e non si stringono
            else larghi *= k;
            TastiInBasso(r.xMax - 16f * u - larghi, r, u * k, true);
            Hud.Testo(m_dove, new Rect(r.x + 16f * u, r.y, r.width - larghi - 60f * u, r.height), 26f * u, Hud.Tufo);

            // la scala: una lunghezza tonda fra 80 e 200 pixel circa
            float m = s_scale[0];
            foreach (float s in s_scale) if (s * PixelPerMetro < 200f * u) m = s;
            float l = m * PixelPerMetro, x = (Bordo + 16f) * u, y = r.y - 18f * u;
            for (int giro = 0; giro < 2; giro++)
            {
                float o = giro == 0 ? 1.5f : 0f;
                GUI.color = giro == 0 ? s_alone : s_inchiostro;
                GUI.DrawTexture(new Rect(x - o, y - o, l + 2f * o, 3f * u + 2f * o), m_white);
                GUI.DrawTexture(new Rect(x - o, y - 6f * u - o, 3f * u + 2f * o, 9f * u + 2f * o), m_white);
                GUI.DrawTexture(new Rect(x + l - 3f * u - o, y - 6f * u - o, 3f * u + 2f * o, 9f * u + 2f * o), m_white);
            }
            Scrivi(new Voce { testo = m < 1000f ? $"{m:0} m" : $"{m / 1000f:0} km", p = new Vector2(x + l * 0.5f, y - 12f * u), corpo = Mathf.RoundToInt(18f * u), colore = s_inchiostro, alone = s_alone });
        }

        /// <summary>I tasti in fila da x, grandi secondo u. Restituisce quanto sono larghi tutti insieme.</summary>
        float TastiInBasso(float x, Rect r, float u, bool disegna)
        {
            if (Tocco.Mostra) return TastiTocco(x, r, u, disegna);
            var tasti = Comandi.UsaPad ? s_tastiPad : s_tastiMouse;
            float x0 = x, t = 27f * u, corpo = 22f * u;
            for (int i = 0; i < tasti.Length; i++)
            {
                var (nome, tasto, cosa) = tasti[i];
                nome ??= Comandi.Nome(tasto == KeyCode.None ? bigMapKey : tasto);
                float w = Hud.LargaTasto(nome, t), l = cosa == null ? 0f : Hud.LargaRiga(cosa, corpo);
                if (disegna)
                {
                    Hud.Tasto(nome, x, r.center.y, t);
                    if (cosa != null) Hud.Testo(cosa, new Rect(x + w + 8f * u, r.y, l + 2f, r.height), corpo, Hud.Panna);
                }
                x += w + (cosa != null ? l + 8f * u : 0f) + (i == tasti.Length - 1 ? 0f : cosa != null ? 22f * u : 5f * u);
            }
            return x - x0;
        }

        /// <summary>
        /// La riga in basso col tocco, dove non ci sono tasti da nominare: quello che si vede si tocca. Meno e più per lo zoom (tenuti,
        /// come sulla tastiera; con due dita si fa prima), "Torna da te" e "Chiudi". Trascinare e toccare la mappa non hanno bisogno di scritte.
        /// </summary>
        float TastiTocco(float x, Rect r, float u, bool disegna)
        {
            float x0 = x, t = 27f * u, corpo = 22f * u, spazio = 8f * u;
            // un pulsante toccato prende 2 mm attorno (Tocco.Zona): staccati così non si pestano
            float stacco = Mathf.Max(22f * u, 4.5f * Tocco.Mm), aria = 0.5f * Tocco.Mm;
            float meno = Hud.LargaTasto("-", t, false), piu = Hud.LargaTasto("+", t, false), zoom = Hud.LargaRiga("Zoom", corpo);
            if (disegna)
            {
                // "-" e "+" restano disegnati come tasti: il simbolo del dito non direbbe quale dei due
                Hud.Tasto("-", x, r.center.y, t, 1f, false);
                Tocco.Zona(Rect.MinMaxRect(x - aria, r.y, x + meno + aria, r.yMax), KeyCode.Minus);
                Hud.Testo("Zoom", new Rect(x + meno + spazio, r.y, zoom + 2f, r.height), corpo, Hud.Panna);
                float xp = x + meno + zoom + 2f * spazio;
                Hud.Tasto("+", xp, r.center.y, t, 1f, false);
                Tocco.Zona(Rect.MinMaxRect(xp - aria, r.y, xp + piu + aria, r.yMax), KeyCode.Plus);
            }
            x += meno + zoom + piu + 2f * spazio + stacco;
            for (int i = 0; i < 2; i++)
            {
                string cosa = i == 0 ? "Torna da te" : "Chiudi";
                float w = Hud.LargaTasto("", t), l = Hud.LargaRiga(cosa, corpo);
                if (disegna)
                {
                    Hud.Tasto("", x, r.center.y, t);
                    Hud.Testo(cosa, new Rect(x + w + spazio, r.y, l + 2f, r.height), corpo, Hud.Panna);
                    Tocco.Zona(new Rect(x, r.y, w + spazio + l, r.height), i == 0 ? KeyCode.C : bigMapKey);
                }
                x += w + spazio + l + (i == 0 ? stacco : 0f);
            }
            return x - x0;
        }

        /// <summary>"Via Roma, Galatina": la via più vicina al punto e il paese.</summary>
        string Dove(Vector2 p) => Dove(p, Mathf.Max(9f, 12f / PixelPerMetro), m_vista < 6000f);

        /// <summary>Come si chiama un posto: la via e il paese, la strada, la campagna o il mare.</summary>
        /// <param name="vicino">Entro quanti metri una via conta.</param>
        public static string Dove(Vector2 p, float vicino, bool vie)
        {
            var world = SalentoWorld.Instance;
            var q = new Vector3(p.x, 0f, p.y);
            var t = world.GetNearestTown(q, out _);
            if (t != null && world.FuoriPaese(t, q) < 0f)
            {
                string via = null;
                Vector3 c = world.GetTownCenter(t.id);
                var qui = new Vector2(p.x - c.x, p.y - c.z);
                var f = t.Frazione(qui);
                if (vie && world.TryGetOsmTown(t.id, out var dati))
                    foreach (var w in dati.ways)
                    {
                        if (string.IsNullOrEmpty(w.name)) continue;
                        for (int i = 0; i + 3 < w.points.Count; i += 2)
                        {
                            float d = (PolygonUtil.ClosestPointOnSegment(new Vector2(w.points[i], w.points[i + 1]), new Vector2(w.points[i + 2], w.points[i + 3]), qui) - qui).magnitude;
                            if (d < vicino) { vicino = d; via = w.name; }
                        }
                    }
                string nome = f != null ? f.name : t.name;
                return via == null ? nome : $"{via}, {nome}";
            }
            if (world.DistanceToNearestRoad(p, out var strada) < vicino && strada != null) return strada.name;
            if (Aeroporto.Dentro(q)) return "Aeroporto militare di Galatina";
            if (PistaGuerra.Sopra(p)) return "Vecchia pista dei bombardieri";
            return world.IsOnLand(q) ? "Campagna salentina" : p.x < 2500f ? "Mar Ionio" : "Mare Adriatico";
        }
    }
}
