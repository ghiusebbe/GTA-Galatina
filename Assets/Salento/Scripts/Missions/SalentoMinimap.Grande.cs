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
    /// Le icone sono Maki e Temaki (Tools/genera_icone_mappa.py).
    /// </summary>
    public partial class SalentoMinimap
    {
        // ------------------------------------------------------------------ che cosa si segna

        /// <summary>I gruppi dell'elenco a destra, nell'ordine in cui si vedono.</summary>
        enum Gruppo { Missioni, Secondarie, Obiettivo, Nemici, Taglie, Pattuglie, Scommesse, Mangiare, Ferramenta, Officine, Bacheche, Treni, Tamburelli, Barche, Luoghi, Botteghe }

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
            ("Tamburelli", "tamburello", new Color32(226, 120, 14, 255)), ("Barche", "barca", new Color32(18, 142, 176, 255)),
            ("Luoghi", "piazza", new Color32(134, 92, 62, 255)), ("Botteghe", "negozio", new Color32(112, 116, 128, 255)),
        };

        /// <summary>L'icona di un luogo dal suo campo "landmark"; quelli che mancano si riconoscono dal nome.</summary>
        static readonly Dictionary<string, string> s_iconaLuogo = new Dictionary<string, string>
        {
            { "chiesa", "chiesa" }, { "basilica", "chiesa" }, { "guglia", "torre" }, { "castello", "castello" }, { "faro", "faro" }, { "masseria", "masseria" },
            { "porto", "porto" }, { "piazza", "piazza" }, { "frantoio", "fabbrica" }, { "fornace", "fabbrica" }, { "cava", "cava" }, { "pineta", "pineta" },
            { "palazzo", "palazzo" }, { "porta", "porta" }, { "quercia", "quercia" }, { "casa", "casa" },
        };
        static readonly (string pezzo, string icona)[] s_iconaNome =
        {
            ("grotta", "grotta"), ("spiaggia", "spiaggia"), ("punta ", "grotta"), ("uliveto", "quercia"), ("mercato", "alimentari"), ("fontana", "fontana"), ("faro", "faro"), ("castello", "castello"),
            ("torre dell'orologio", "torre"), ("torre", "castello"), ("chiesa", "chiesa"), ("basilica", "chiesa"), ("cattedrale", "chiesa"), ("cappella", "chiesa"), ("convento", "chiesa"), ("san domenico", "chiesa"),
            ("palazzo", "palazzo"), ("porto", "porto"),
        };

        /// <summary>L'icona di una bottega dalla prima parola del nome ("Panificio Il Panettiere"). Non dall'insegna: molte non ce l'hanno, e lì il disegno è solo simile.</summary>
        static readonly Dictionary<string, string> s_botteghe = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            { "bar", "mangiare" }, { "caffè", "mangiare" }, { "caffé", "mangiare" }, { "café", "mangiare" }, { "cafè", "mangiare" },
            { "caffetteria", "mangiare" }, { "cocktail", "mangiare" }, { "ristorante", "ristorante" }, { "restaurant", "ristorante" },
            { "trattoria", "ristorante" }, { "osteria", "ristorante" }, { "braceria", "ristorante" }, { "pescheria", "ristorante" },
            { "pizzeria", "pizza" }, { "rosticceria", "pizza" }, { "focacceria", "pizza" }, { "friggitoria", "pizza" },
            { "pasticceria", "pasticceria" }, { "dolciumi", "pasticceria" }, { "gelateria", "gelato" }, { "cremeria", "gelato" },
            { "panificio", "panificio" }, { "panetteria", "panificio" }, { "forno", "panificio" }, { "alimentari", "alimentari" },
            { "supermercato", "alimentari" }, { "market", "alimentari" }, { "discount", "alimentari" }, { "enoteca", "vino" }, { "cantina", "vino" },
            { "cantine", "vino" }, { "bevande", "vino" }, { "pub", "birra" }, { "tabacchi", "tabacchi" }, { "tabaccheria", "tabacchi" },
            { "libreria", "libri" }, { "edicola", "libri" }, { "cartoleria", "libri" }, { "copisteria", "libri" }, { "fiori", "fiori" },
            { "frutta", "fiori" }, { "erboristeria", "fiori" }, { "macelleria", "macelleria" }, { "parrucchiere", "parrucchiere" },
            { "parrucchiera", "parrucchiere" }, { "barbiere", "parrucchiere" }, { "gioielleria", "gioielli" }, { "abbigliamento", "vestiti" },
            { "boutique", "vestiti" }, { "sport", "vestiti" }, { "regali", "regali" }, { "giocattoli", "regali" }, { "bazar", "regali" },
            { "ferramenta", "ferramenta" }, { "calzature", "scarpe" }, { "borse", "scarpe" }, { "accessori", "scarpe" }, { "telefonia", "telefoni" },
            { "elettronica", "telefoni" }, { "arredamento", "arredamento" }, { "ottica", "ottica" }, { "animali", "animali" },
            { "profumeria", "profumi" }, { "estetica", "profumi" }, { "lavanderia", "profumi" },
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

        /// <summary>Le icone del momento, dalla meno alla più importante (l'ultima sta sopra).</summary>
        void Raccogli()
        {
            m_segni.Clear();
            var acts = SalentoActivities.Instance;
            var mm = MissionManager.Instance;
            for (int i = 0; i < Boat.All.Count; i++)
                if (Boat.All[i] != null) Aggiungi(Gruppo.Barche, Boat.All[i].DisplayName, "Barca", Boat.All[i].transform.position, false);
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
                    var g = s.type switch
                    {
                        SalentoActivities.ActivityType.Betting => Gruppo.Scommesse, SalentoActivities.ActivityType.Food => Gruppo.Mangiare,
                        SalentoActivities.ActivityType.Weapons => Gruppo.Ferramenta, SalentoActivities.ActivityType.Garage => Gruppo.Officine,
                        SalentoActivities.ActivityType.Bounty => Gruppo.Bacheche, _ => Gruppo.Treni,
                    };
                    Aggiungi(g, s.title, s.town, s.worldPos, false);
                }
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
            else if (SalentoJobs.Instance != null && SalentoJobs.Instance.Target.HasValue)
                Aggiungi(Gruppo.Obiettivo, "Obiettivo", "Lavoro", SalentoJobs.Instance.Target.Value, true);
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
                if (Mathf.FloorToInt(Time.time * 6f) % 2 != 0) continue;
                var s = m_segni[m_segni.Count - 1];
                s.colore = new Color32(224, 44, 38, 255);
                m_segni[m_segni.Count - 1] = s;
            }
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
            var attivita = new HashSet<string>();
            if (SalentoActivities.Instance != null) foreach (var a in SalentoActivities.Instance.Spots) attivita.Add(a.poi);

            foreach (var poi in world.Data.pois)
            {
                if (!world.TryGetPoi(poi.id, out var w, out _)) continue;
                var p = new Vector2(w.x, w.z);
                if (poi.landmark == "negozio")
                {
                    if (attivita.Contains(poi.id)) continue;        // sale scommesse, ferramenta, officine: ci sono già
                    if (!s_botteghe.TryGetValue(poi.name.Split(' ')[0], out string b)) b = "negozio";
                    m_fissi.Add(new Segno { gruppo = Gruppo.Botteghe, nome = SenzaNota(poi.name), sotto = Paese(poi.town), p = p, icona = Icona(b), colore = s_gruppi[(int)Gruppo.Botteghe].colore, vista = 750f, scritta = 380f });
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
        static string SenzaNota(string nome)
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
        int m_scelto = -1;                  // la voce scelta nell'elenco
        readonly int[] m_giro = new int[s_gruppi.Length], m_conta = new int[s_gruppi.Length];

        float VistaMassima => m_info.size * 1.08f;       // un po' di margine: in basso c'è la riga dei tasti
        static float Unita => Mathf.Clamp(Screen.height / 1080f, 0.62f, 2.2f);
        static Rect Schermo => new Rect(0f, 0f, Screen.width, Screen.height);
        float PixelPerMetro => Screen.height / m_vista;
        /// <summary>Il puntatore: il mouse, o il centro dello schermo col pad. In pixel dall'alto a sinistra.</summary>
        static Vector2 Puntatore => Comandi.UsaPad ? new Vector2(Screen.width * 0.5f, Screen.height * 0.5f) : new Vector2(Input.mousePosition.x, Screen.height - Input.mousePosition.y);
        Vector2 Mondo(Vector2 s) => new Vector2(m_bigCenter.x + (s.x - Screen.width * 0.5f) / PixelPerMetro, m_bigCenter.z - (s.y - Screen.height * 0.5f) / PixelPerMetro);
        Vector2 SulloSchermo(Vector2 p) => new Vector2((p.x - m_bigCenter.x) * PixelPerMetro + Screen.width * 0.5f, (m_bigCenter.z - p.y) * PixelPerMetro + Screen.height * 0.5f);

        void ApriGrande(Ped ped)
        {
            // si apre sul giocatore, con il paese intorno
            m_vista = m_vistaVoluta = VistaApertura;
            if (ped != null) m_bigCenter = new Vector3(ped.transform.position.x, 0f, ped.transform.position.z);
            m_viaggio = null; m_premuto = m_trascina = false; m_scelto = -1;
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

        /// <summary>Mouse: clic sull'elenco, clic sulla mappa (segnaposto), trascinamento.</summary>
        void Tocchi(Event e)
        {
            if (e.button != 0) return;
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
                if (new Rect(r.x - 5f, r.y - 5f, r.width + 10f, r.height + 10f).Contains(s))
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
        static readonly Color s_inchiostro = new Color(0.23f, 0.18f, 0.14f), s_alone = new Color(1f, 0.985f, 0.94f, 0.92f), s_pannello = new Color(0.06f, 0.06f, 0.08f, 0.78f);

        void DisegnaGrande(Ped ped)
        {
            GUI.depth = -20;        // sopra all'HUD
            Tocchi(Event.current);
            if (Event.current.type != EventType.Repaint) return;
            if (s_scritta == null)
            {
                s_scritta = new GUIStyle(GUI.skin.label) { richText = false, wordWrap = false, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, clipping = TextClipping.Overflow };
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
            m_posti.Add(Elenco(u)); m_posti.Add(new Rect(0f, H - 34f * u, W, 34f * u)); m_posti.Add(new Rect(W * 0.5f - 16f * u, 0f, 32f * u, 34f * u));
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

            SottoIlPuntatore(u, io);
            DisegnaElenco(u);
            RigaInBasso(u);
            Scrivi(new Voce { testo = "N", p = new Vector2(W * 0.5f, 16f * u), corpo = Mathf.RoundToInt(20f * u), colore = s_inchiostro, alone = s_alone });
            if (Comandi.UsaPad) Mirino(new Vector2(W * 0.5f, H * 0.5f));
            GUI.color = Color.white;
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
            if (!prima && !Libero(Attorno(p, lato * (sempre ? 0.55f : 1f)))) return;
            var r = Attorno(p, lato);
            m_posti.Add(r);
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
            GUI.DrawTexture(new Rect(p.x - 9f * scala, p.y - 11f * scala, 18f * scala, 22f * scala), m_arrow);
            GUI.matrix = m0;
        }

        // ---- scritte

        struct Voce { public string testo; public Vector2 p; public float angolo; public int corpo; public Color colore, alone; public bool targa; }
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
            var m0 = GUI.matrix;
            if (v.angolo != 0f) GUIUtility.RotateAroundPivot(-v.angolo, v.p);
            var r = new Rect(v.p.x - 300f, v.p.y - 40f, 600f, 80f);
            s_scritta.fontSize = v.corpo;
            if (v.targa)
            {
                var t = new Rect(v.p.x - v.corpo * 2.1f, v.p.y - v.corpo * 0.75f, v.corpo * 4.2f, v.corpo * 1.5f);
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
                int corpo = Mathf.RoundToInt(Mathf.Clamp(13f + n.raggio / 95f, 15f, 24f) * (m_vista > 16000f ? 0.85f : 1f) * u);
                float w = Larga(n.testo, corpo) + 8f * u, h = corpo * 1.25f;
                for (int k = 0; k < 4; k++)
                {
                    Vector2 p = k == 0 ? new Vector2(c.x, c.y - r - h * 0.6f) : k == 1 ? new Vector2(c.x, c.y + r + h * 0.6f)
                              : k == 2 ? new Vector2(c.x + r + w * 0.5f, c.y) : new Vector2(c.x - r - w * 0.5f, c.y);
                    var posto = new Rect(p.x - w * 0.5f, p.y - h * 0.5f, w, h);
                    if (!Libero(posto)) continue;
                    m_posti.Add(posto);
                    m_scritteNomi.Add(new Voce { testo = n.testo, p = p, corpo = corpo, colore = s_inchiostro, alone = s_alone });
                    break;
                }
            }
        }

        /// <summary>Il nome di un luogo a destra della sua icona, o a sinistra.</summary>
        void NomeAccanto(Rect r, in Segno s, float u)
        {
            float da = s.scritta > 0f ? s.scritta : s.gruppo <= Gruppo.Obiettivo ? 12000f : s.gruppo == Gruppo.Barche ? 700f : 1800f;
            if (m_vista > da || s.icona < 0) return;
            int corpo = Mathf.RoundToInt((s.gruppo == Gruppo.Botteghe ? 12f : s.gruppo <= Gruppo.Obiettivo ? 15f : 14f) * u);
            float w = Larga(s.nome, corpo), h = corpo * 1.2f;
            for (int k = 0; k < 2; k++)
            {
                var p = new Vector2(k == 0 ? r.xMax + 5f * u + w * 0.5f : r.x - 5f * u - w * 0.5f, r.center.y);
                var posto = new Rect(p.x - w * 0.5f, p.y - h * 0.5f, w, h);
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
                int corpo = Mathf.RoundToInt((classe == 1 ? 14f : classe == 3 ? 12f : 13f) * u);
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
            int corpo = Mathf.RoundToInt(12f * u), prima = m_posti.Count;
            foreach (var (sigla, dove) in m_targhe)
            {
                Vector2 p = SulloSchermo(new Vector2(dove.x, dove.z));
                var r = new Rect(p.x - corpo * 2.2f, p.y - corpo * 0.85f, corpo * 4.4f, corpo * 1.7f);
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
            Mare_("MAR IONIO", new Vector2(-9900f, -7000f), u);
            Mare_("MARE ADRIATICO", new Vector2(11500f, 5200f), u);
        }

        void Mare_(string nome, Vector2 dove, float u)
        {
            int corpo = Mathf.RoundToInt(24f * u);
            Vector2 p = SulloSchermo(dove);
            if (!Libero(new Rect(p.x - Larga(nome, corpo) * 0.5f, p.y - corpo, Larga(nome, corpo), corpo * 2f))) return;
            m_scritteNomi.Add(new Voce { testo = nome, p = p, corpo = corpo, colore = new Color(0.90f, 0.96f, 1f), alone = new Color(0.25f, 0.48f, 0.62f, 0.5f) });
        }

        // ---- puntatore

        bool SegnoSotto(Vector2 s, out Segno segno)
        {
            segno = default;
            float meglio = float.MaxValue;
            for (int i = 0; i < m_messi.Count; i++)
            {
                var r = m_messi[i].r;
                float d = (r.center - s).magnitude;
                if (d > r.width * 0.5f + 5f || d >= meglio) continue;
                meglio = d;
                segno = m_messi[i].s;
            }
            return meglio < float.MaxValue;
        }

        /// <summary>Il cartellino con nome, tipo e distanza dell'icona sotto il puntatore.</summary>
        void SottoIlPuntatore(float u, Vector2 io)
        {
            Vector2 q = Puntatore;
            if (m_trascina && m_premuto || VoceSotto(q) >= 0 || !SegnoSotto(q, out var s)) return;
            float metri = (SulloSchermo(s.p) - io).magnitude / PixelPerMetro;
            string sotto = Ped.Instance == null ? s.sotto : $"{s.sotto} · {(metri < 1000f ? $"{Mathf.Round(metri / 10f) * 10f:0} m" : $"{metri / 1000f:0.0} km")}";
            int c1 = Mathf.RoundToInt(17f * u), c2 = Mathf.RoundToInt(13f * u);
            float w = Mathf.Max(Larga(s.nome, c1), Larga(s.sotto, c2) + 70f * u) + 24f * u, h = 50f * u;
            Vector2 p = SulloSchermo(s.p);
            var r = new Rect(Mathf.Clamp(p.x - w * 0.5f, 6f, Screen.width - w - 6f), p.y - h - 22f * u, w, h);
            if (r.y < 6f) r.y = p.y + 22f * u;
            GUI.color = s_pannello;
            GUI.DrawTexture(r, m_white);
            GUI.color = s.colore;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width, 3f * u), m_white);
            Riga(new Rect(r.x, r.y + 6f * u, r.width, 22f * u), s.nome, c1, Color.white, TextAnchor.MiddleCenter);
            Riga(new Rect(r.x, r.y + 27f * u, r.width, 18f * u), sotto, c2, new Color(0.82f, 0.82f, 0.84f), TextAnchor.MiddleCenter);
        }

        static void Riga(Rect r, string testo, int corpo, Color colore, TextAnchor dove)
        {
            s_scritta.fontSize = corpo;
            s_scritta.alignment = dove;
            GUI.color = colore;
            GUI.Label(r, testo, s_scritta);
            s_scritta.alignment = TextAnchor.MiddleCenter;
            GUI.color = Color.white;
        }

        // ---- elenco a destra

        void Conta()
        {
            Array.Clear(m_conta, 0, m_conta.Length);
            foreach (var s in m_segni) m_conta[(int)s.gruppo]++;
            foreach (var s in m_fissi) if (s.gruppo == Gruppo.Luoghi) m_conta[(int)s.gruppo]++;       // le botteghe sono troppe per girarle una a una
        }

        Rect Elenco(float u)
        {
            int righe = 0;
            foreach (int n in m_conta) if (n > 0) righe++;
            float w = 236f * u, h = (righe * 27f + 14f) * u;
            return new Rect(Screen.width - w - 18f * u, 18f * u, w, h);
        }

        int VoceSotto(Vector2 p)
        {
            float u = Unita;
            var r = Elenco(u);
            if (!r.Contains(p)) return -1;
            int riga = Mathf.FloorToInt((p.y - r.y - 7f * u) / (27f * u));
            for (int g = 0; g < m_conta.Length; g++) if (m_conta[g] > 0 && riga-- == 0) return g;
            return -1;
        }

        void DisegnaElenco(float u)
        {
            var r = Elenco(u);
            GUI.color = s_pannello;
            GUI.DrawTexture(r, m_white);
            int sopra = Comandi.UsaPad ? -1 : VoceSotto(Puntatore), corpo = Mathf.RoundToInt(15f * u);
            float y = r.y + 7f * u;
            for (int g = 0; g < m_conta.Length; g++)
            {
                if (m_conta[g] == 0) continue;
                var riga = new Rect(r.x, y, r.width, 27f * u);
                if (g == m_scelto || g == sopra)
                {
                    GUI.color = new Color(1f, 1f, 1f, g == m_scelto ? 0.22f : 0.12f);
                    GUI.DrawTexture(riga, m_white);
                }
                Bollo(Attorno(new Vector2(riga.x + 22f * u, riga.center.y), (m_iconaGruppo[g] < 0 ? 12f : 20f) * u), new Segno { icona = m_iconaGruppo[g], colore = s_gruppi[g].colore }, 1f);
                Riga(new Rect(riga.x + 42f * u, riga.y, riga.width - 84f * u, riga.height), s_gruppi[g].nome, corpo, Color.white, TextAnchor.MiddleLeft);
                Riga(new Rect(riga.xMax - 52f * u, riga.y, 40f * u, riga.height), Numero(m_conta[g]), corpo, new Color(0.78f, 0.78f, 0.8f), TextAnchor.MiddleRight);
                y += 27f * u;
            }
        }

        static readonly string[] s_numeri = new string[200];
        static string Numero(int n) => n < s_numeri.Length ? s_numeri[n] ??= n.ToString() : n.ToString();

        // ---- in basso: dove punta il mouse, la scala, i tasti

        string m_dove = "";
        float m_prossimoDove;
        static readonly float[] s_scale = { 10f, 20f, 50f, 100f, 200f, 500f, 1000f, 2000f, 5000f, 10000f };

        void RigaInBasso(float u)
        {
            float H = Screen.height, W = Screen.width, h = 34f * u;
            GUI.color = s_pannello;
            GUI.DrawTexture(new Rect(0f, H - h, W, h), m_white);
            if (Time.unscaledTime > m_prossimoDove)
            {
                m_prossimoDove = Time.unscaledTime + 0.12f;
                string dove = Dove(Mondo(Puntatore));
                if (dove != m_dove) m_dove = dove;
            }
            Riga(new Rect(18f * u, H - h, W * 0.4f, h), m_dove, Mathf.RoundToInt(16f * u), Color.white, TextAnchor.MiddleLeft);
            string tasti = Comandi.UsaPad
                ? $"{Comandi.Nome(KeyCode.Q)} / {Comandi.Nome(KeyCode.Plus)} Zoom     {Comandi.Nome(KeyCode.W)} Sposta     {Comandi.Nome(KeyCode.Return)} Segnaposto     {Comandi.Nome(KeyCode.H)} / {Comandi.Nome(KeyCode.R)} Elenco     {Comandi.Nome(bigMapKey)} Chiudi"
                : "Rotellina Zoom     Trascina Sposta     Clic Segnaposto     C Torna da Uccio     Tab Chiudi";
            Riga(new Rect(W * 0.4f, H - h, W * 0.6f - 18f * u, h), tasti, Mathf.RoundToInt(14f * u), new Color(0.86f, 0.86f, 0.88f), TextAnchor.MiddleRight);

            // la scala: una lunghezza tonda fra 80 e 200 pixel circa
            float m = s_scale[0];
            foreach (float s in s_scale) if (s * PixelPerMetro < 200f * u) m = s;
            float l = m * PixelPerMetro, x = 20f * u, y = H - h - 16f * u;
            for (int giro = 0; giro < 2; giro++)
            {
                float b = giro == 0 ? 1.5f : 0f;
                GUI.color = giro == 0 ? s_alone : s_inchiostro;
                GUI.DrawTexture(new Rect(x - b, y - b, l + 2f * b, 3f * u + 2f * b), m_white);
                GUI.DrawTexture(new Rect(x - b, y - 6f * u - b, 3f * u + 2f * b, 9f * u + 2f * b), m_white);
                GUI.DrawTexture(new Rect(x + l - 3f * u - b, y - 6f * u - b, 3f * u + 2f * b, 9f * u + 2f * b), m_white);
            }
            Scrivi(new Voce { testo = m < 1000f ? $"{m:0} m" : $"{m / 1000f:0} km", p = new Vector2(x + l * 0.5f, y - 11f * u), corpo = Mathf.RoundToInt(13f * u), colore = s_inchiostro, alone = s_alone });
        }

        /// <summary>"Via Roma, Galatina": la via più vicina al punto e il paese.</summary>
        string Dove(Vector2 p)
        {
            var world = SalentoWorld.Instance;
            var q = new Vector3(p.x, 0f, p.y);
            float vicino = Mathf.Max(9f, 12f / PixelPerMetro);
            var t = world.GetNearestTown(q, out _);
            if (t != null && world.FuoriPaese(t, q) < 0f)
            {
                string via = null;
                Vector3 c = world.GetTownCenter(t.id);
                var qui = new Vector2(p.x - c.x, p.y - c.z);
                var f = t.Frazione(qui);
                if (m_vista < 6000f && world.TryGetOsmTown(t.id, out var dati))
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
            return world.IsOnLand(q) ? "Campagna salentina" : p.x < 2500f ? "Mar Ionio" : "Mare Adriatico";
        }
    }
}
