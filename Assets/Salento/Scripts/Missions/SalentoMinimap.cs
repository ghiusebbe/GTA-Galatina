using System;
using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Minimappa del Salento (in basso a sinistra, nord in alto): immagini già pronte (Tools/genera_minimappa.py) con sopra le
    /// icone di missioni, attività, nemici. La mappa grande (tasto Tab) è in SalentoMinimap.Grande.cs: lì il giocatore mette
    /// il suo segnaposto, e la strada viola (LineaPercorso) porta fin lì. A mappa aperta i comandi si fermano (PlayerController.UiOpen).
    /// </summary>
    public partial class SalentoMinimap : MonoBehaviour
    {
        public static SalentoMinimap Instance { get; private set; }

        public KeyCode bigMapKey = KeyCode.Tab;
        public float size = 240f;
        public float viewOnFoot = 260f;     // metri mostrati a piedi
        public float viewInVehicle = 650f;  // ... e in macchina
        public bool IsBigMapOpen => m_bigMap;
        /// <summary>Il segnaposto messo dal giocatore sulla mappa grande (in piano). Non si salva con la partita.</summary>
        public Vector3? Segnaposto { get; private set; }

        [Serializable] class Paese { public string id; public float minX, minZ, size; [NonSerialized] public Texture2D tex; [NonSerialized] public bool caricato; }
        [Serializable] class Info { public float minX, minZ, size; public int tiles = 3; public Paese[] paesi; }

        Info m_info;
        Texture2D[,] m_tiles;
        Texture2D m_white, m_arrow, m_spillo;
        bool m_incarico;
        bool m_bigMap;
        float m_view;
        Vector3 m_bigCenter; // centro della mappa grande, in metri del mondo
        readonly List<Vector3> m_patrolPos = new List<Vector3>(8);
        readonly LineaPercorso m_percorso = new LineaPercorso();

        void Awake() => Instance = this;
        void OnDestroy() { if (Instance == this) Instance = null; m_percorso.Butta(); m_carta?.ButtaTutto(); }

        void Start()
        {
            var ta = Resources.Load<TextAsset>("Salento/Minimappa/minimappa");
            if (ta == null) { enabled = false; return; }
            m_info = JsonUtility.FromJson<Info>(ta.text);
            m_tiles = new Texture2D[m_info.tiles, m_info.tiles];
            for (int r = 0; r < m_info.tiles; r++)
                for (int c = 0; c < m_info.tiles; c++)
                    m_tiles[r, c] = Resources.Load<Texture2D>($"Salento/Minimappa/r{r}c{c}");
            m_white = Texture2D.whiteTexture;
            m_arrow = MakeArrow();
            m_spillo = MakeSpillo();
            CaricaIcone();
            m_view = viewOnFoot;
            m_bigCenter = new Vector3(m_info.minX + m_info.size * 0.5f, 0f, m_info.minZ + m_info.size * 0.5f);
        }

        void Update()
        {
            if (m_info == null) return;
            var ped = Ped.Instance;
            bool otherUiOpen = (SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen) || SalaBet.Aperto
                || (MissionHUD.Instance != null && MissionHUD.Instance.IsJournalOpen);

            bool aperta = m_bigMap;
            if (ped != null && ped.IsDead) m_bigMap = false;

            if (Salento.Core.Comandi.Giu(bigMapKey) && !otherUiOpen && (ped == null || !ped.IsDead))
            {
                m_bigMap = !m_bigMap && SalentoWorld.Instance != null && SalentoWorld.Instance.IsBuilt;
                if (m_bigMap) ApriGrande(ped);
            }
            else if (m_bigMap && Salento.Core.Comandi.Giu(KeyCode.Escape))
            {
                m_bigMap = false;
            }
            AggiornaSegnaposto(ped);
            m_percorso.Aggiorna(TrafficManager.Network, Obiettivo(ped), ped != null ? ped.transform.position : Vector3.zero, ped == null || !ped.IsInVehicle);

            float wanted = ped == null || !ped.IsInCraft ? viewOnFoot : ped.IsInPlane && !ped.CurrentPlane.ATerra ? viewInVehicle * 2.5f : viewInVehicle;
            m_view = Mathf.Lerp(m_view, wanted, Time.deltaTime * 1.5f);

            if (m_bigMap) AggiornaGrande(ped);
            else if (aperta) m_carta?.Chiudi();
        }

        /// <summary>Il segnaposto sparisce quando ci si arriva, o quando comincia un incarico: da lì in poi serve la strada per quello.</summary>
        void AggiornaSegnaposto(Ped ped)
        {
            bool incarico = (MissionManager.Instance != null && MissionManager.Instance.ActiveMission != null)
                || (SalentoJobs.Instance != null && SalentoJobs.Instance.Target.HasValue);
            if (incarico && !m_incarico) Segnaposto = null;
            m_incarico = incarico;
            if (!Segnaposto.HasValue || ped == null || m_bigMap) return;

            var io = new Vector2(ped.transform.position.x, ped.transform.position.z);
            float d = Vector2.Distance(io, new Vector2(Segnaposto.Value.x, Segnaposto.Value.z));
            // in mezzo a un isolato non ci si arriva: basta essere in fondo alla linea. In aperta campagna invece si prosegue a piedi
            bool inFondo = d < 90f && m_percorso.Capolinea.HasValue && Vector2.Distance(io, m_percorso.Capolinea.Value) < 12f;
            if (d >= 30f && !inFondo) return;
            Segnaposto = null;
            SalentoAudio.PlayUi("ui_ok");
        }

        /// <summary>Dove porta la strada disegnata: il segnaposto, se c'è, o l'obiettivo della missione o del lavoro. I nemici vicini si vedono già, niente linea.</summary>
        Vector3? Obiettivo(Ped ped)
        {
            if (ped == null || ped.IsDead || ped.IsInBoat || ped.IsInPlane) return null;
            if (Segnaposto.HasValue) return Segnaposto;
            var mm = MissionManager.Instance;
            if (mm == null || mm.ActiveMission == null) return SalentoJobs.Instance != null ? SalentoJobs.Instance.Target : null;
            var meta = mm.CurrentTarget;
            if (meta.HasValue && mm.GetActiveEnemyPositions().Count > 0 && Vector3.Distance(meta.Value, ped.transform.position) < 150f) return null;
            return meta;
        }

        // ------------------------------------------------------------------ disegno

        void OnGUI()
        {
            if (m_info == null || PlayerController.CutsceneActive || SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            var ped = Ped.Instance;
            Vector3 center = ped != null ? ped.transform.position : (Camera.main != null ? Camera.main.transform.position : Vector3.zero);

            if (Event.current.type == EventType.Repaint) Raccogli();
            if (m_bigMap && m_carta != null) DisegnaGrande(ped);
            else if (!PlayerController.UiOpen)
            {
                var rect = new Rect(16, Screen.height - size - 40, size, size);
                DrawMap(rect, center, m_view, ped);
                var atmo = SalentoAtmosphere.Instance;
                if (atmo != null)
                {
                    string wLabel = atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo ? "Temporale"
                                  : atmo.CurrentWeather.ToString();
                    GUI.Label(new Rect(rect.x, rect.y - 24, rect.width, 20), wLabel, Small());
                }
            }
        }

        void DrawMap(Rect rect, Vector3 center, float view, Ped ped)
        {
            if (Event.current.type != EventType.Repaint) return;
            GUI.color = new Color(0, 0, 0, 0.82f);
            GUI.DrawTexture(new Rect(rect.x - 3, rect.y - 3, rect.width + 6, rect.height + 6), m_white);
            GUI.color = Color.white;

            GUI.BeginGroup(rect);
            float pxPerM = rect.width / view;
            Riquadri(rect, center, pxPerM);
            m_percorso.Disegna(rect, center, pxPerM);

            for (int i = 0; i < m_segni.Count; i++)
            {
                var s = m_segni[i];
                float lato = s.icona < 0 ? 11f : s.gruppo <= Gruppo.Pattuglie ? 21f : s.gruppo == Gruppo.Tamburelli || s.gruppo == Gruppo.Barche || s.gruppo == Gruppo.Jet ? 16f : 19f;
                Vector2 p = ToMap(new Vector3(s.p.x, 0f, s.p.y), center, pxPerM, rect);
                if (s.bordo)
                {
                    p.x = Mathf.Clamp(p.x, lato / 2f + 1f, rect.width - lato / 2f - 1f);
                    p.y = Mathf.Clamp(p.y, lato / 2f + 1f, rect.height - lato / 2f - 1f);
                }
                else if (p.x < -lato || p.y < -lato || p.x > rect.width + lato || p.y > rect.height + lato) continue;
                Bollo(Attorno(p, lato), s, 1f);
            }

            if (Segnaposto.HasValue)
            {
                Rect s = Spillo(ToMap(Segnaposto.Value, center, pxPerM, rect), 18f);
                s.x = Mathf.Clamp(s.x, 0f, rect.width - s.width);      // se è lontano, resta sul bordo dalla sua parte
                s.y = Mathf.Clamp(s.y, 0f, rect.height - s.height);
                GUI.DrawTexture(s, m_spillo);
            }
            if (ped != null) Freccia(ToMap(ped.transform.position, center, pxPerM, rect), ped.transform.eulerAngles.y, 1f);
            GUI.EndGroup();

            GUI.Label(new Rect(rect.x + rect.width / 2f - 8, rect.y + 2, 20, 20), "<b>N</b>", Small());
        }

        /// <summary>Le immagini della mappa: quella intera (~4.8 m per pixel) e sopra il dettaglio dei paesi (0.75 m per pixel).</summary>
        void Riquadri(Rect rect, Vector3 center, float pxPerM)
        {
            float tileSize = m_info.size / m_info.tiles;
            for (int r = 0; r < m_info.tiles; r++)
                for (int c = 0; c < m_info.tiles; c++)
                {
                    var tex = m_tiles[r, c];
                    if (tex == null) continue;
                    float x0 = m_info.minX + c * tileSize;
                    float zTop = m_info.minZ + m_info.size - r * tileSize;
                    var tr = new Rect((x0 - center.x) * pxPerM + rect.width / 2f,
                                      (center.z - zTop) * pxPerM + rect.height / 2f,
                                      tileSize * pxPerM + 1f, tileSize * pxPerM + 1f);   // 1 px in più: fra un riquadro e l'altro restava una riga nera
                    if (tr.xMax < 0 || tr.yMax < 0 || tr.x > rect.width || tr.y > rect.height) continue;
                    GUI.DrawTexture(tr, tex);
                }
            // il dettaglio di un paese si carica la prima volta che entra nella vista
            if (m_info.paesi != null)
                foreach (var pa in m_info.paesi)
                {
                    var tr = new Rect((pa.minX - center.x) * pxPerM + rect.width / 2f,
                                      (center.z - (pa.minZ + pa.size)) * pxPerM + rect.height / 2f,
                                      pa.size * pxPerM, pa.size * pxPerM);
                    if (tr.xMax < 0 || tr.yMax < 0 || tr.x > rect.width || tr.y > rect.height)
                    {
                        // RAM: la mappa di un paese ormai lontano si scarica (prima restavano tutte quelle già viste)
                        if (pa.tex != null && (tr.xMax < -rect.width || tr.yMax < -rect.height || tr.x > 2f * rect.width || tr.y > 2f * rect.height))
                        {
                            Resources.UnloadAsset(pa.tex);
                            pa.tex = null; pa.caricato = false;
                        }
                        continue;
                    }
                    if (tr.width < 40f) continue;   // da lontano basta la mappa intera
                    if (!pa.caricato) { pa.tex = Resources.Load<Texture2D>("Salento/Minimappa/paese_" + pa.id); pa.caricato = true; }
                    if (pa.tex != null) GUI.DrawTexture(tr, pa.tex);
                }
        }

        /// <summary>I nomi per la mappa grande: prima i paesi grandi, che scelgono il posto migliore.</summary>
        void PreparaNomi()
        {
            var world = SalentoWorld.Instance;
            m_nomi = new List<NomePaese>(world.Data.towns.Count);
            foreach (var t in world.Data.towns)
            {
                if (t.frazioni == null || t.frazioni.Count == 0)
                    m_nomi.Add(new NomePaese { testo = t.name.ToUpperInvariant(), centro = world.GetTownCenter(t.id), raggio = t.radius });
                else
                    foreach (var f in t.frazioni)          // più località nella stessa zona: un nome per ognuna
                        m_nomi.Add(new NomePaese { testo = f.name.ToUpperInvariant(), centro = world.GetTownCenter(t.id) + new Vector3(f.x, 0f, f.y), raggio = f.radius });
            }
            m_nomi.Sort((x, y) => y.raggio.CompareTo(x.raggio));
        }

        void PreparaTarghe()
        {
            m_targhe = new List<(string, Vector3)>();
            foreach (var (road, line) in SalentoWorld.Instance.DrivablePieces)
            {
                if (road.kind != "superstrada" && road.kind != "statale") continue;
                string sigla = road.name.Split(' ')[0];
                float manca = 500f;
                for (int i = 1; i < line.Count; i++)
                {
                    float len = Vector3.Distance(line[i - 1], line[i]), t = manca;
                    for (; t <= len; t += 900f) m_targhe.Add((sigla, Vector3.Lerp(line[i - 1], line[i], t / len)));
                    manca = t - len;
                }
            }
        }

        List<(string sigla, Vector3 dove)> m_targhe;

        class NomePaese { public string testo; public Vector3 centro; public float raggio; }
        List<NomePaese> m_nomi;
        /// <summary>Di quanto si sposta il testo per fargli il bordo tutto attorno.</summary>
        static readonly Vector2[] s_bordo =
        {
            new Vector2(-1.5f, 0f), new Vector2(1.5f, 0f), new Vector2(0f, -1.5f), new Vector2(0f, 1.5f),
            new Vector2(-1f, -1f), new Vector2(1f, -1f), new Vector2(-1f, 1f), new Vector2(1f, 1f),
        };

        static Vector2 ToMap(Vector3 w, Vector3 center, float pxPerM, Rect rect) =>
            new Vector2((w.x - center.x) * pxPerM + rect.width / 2f, (center.z - w.z) * pxPerM + rect.height / 2f);

        /// <summary>Lo spillo del segnaposto: la punta sta sul punto.</summary>
        static Rect Spillo(Vector2 p, float w)
        {
            float h = w * 44f / 32f;
            return new Rect(p.x - w / 2f, p.y - h, w, h);
        }

        /// <summary>Croce al centro della mappa grande: col pad il segnaposto va lì.</summary>
        void Mirino(Vector2 c)
        {
            for (int giro = 0; giro < 2; giro++)   // prima il bordo scuro, poi il bianco
            {
                float b = giro == 0 ? 1.5f : 0f;
                GUI.color = giro == 0 ? new Color(0f, 0f, 0f, 0.8f) : Color.white;
                for (int k = 0; k < 4; k++)
                {
                    float dx = k == 0 ? 1f : k == 1 ? -1f : 0f, dy = k == 2 ? 1f : k == 3 ? -1f : 0f;
                    float w = dx != 0f ? 10f : 2f, h = dy != 0f ? 10f : 2f;
                    GUI.DrawTexture(new Rect(c.x + dx * 10f - w / 2f - b, c.y + dy * 10f - h / 2f - b, w + 2f * b, h + 2f * b), m_white);
                }
            }
            GUI.color = Color.white;
        }

        /// <summary>Goccia viola col bordo nero e il punto bianco, punta in basso.</summary>
        static Texture2D MakeSpillo()
        {
            const int w = 32, h = 44;
            const float raggio = 14.5f, punta = 1f, alto = h - 1f - raggio - punta - 0.5f;   // dalla punta al centro della testa
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, name = "Segnaposto" };
            float b = (punta - raggio) / alto, a = Mathf.Sqrt(1f - b * b);
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    var p = new Vector2(Mathf.Abs(x + 0.5f - w / 2f), y + 0.5f - punta - 0.5f);
                    float testa = Vector2.Distance(p, new Vector2(0f, alto)), k = p.y * a - p.x * b;
                    float d = k < 0f ? p.magnitude - punta : k > a * alto ? testa - raggio : p.x * a + p.y * b - punta;   // distanza dal bordo, negativa dentro
                    Color c = Color.Lerp(Color.black, LineaPercorso.Viola, Mathf.Clamp01(-d - 2f));
                    c = Color.Lerp(c, Color.white, Mathf.Clamp01(5.5f - testa));
                    c.a = Mathf.Clamp01(0.5f - d);
                    t.SetPixel(x, y, c);
                }
            t.Apply();
            return t;
        }

        static Texture2D MakeArrow()
        {
            const int w = 18, h = 22;
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false);
            var clear = new Color(0, 0, 0, 0);
            for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float fy = (float)y / (h - 1);
                float half = (1f - fy) * (w / 2f);
                float dx = Mathf.Abs(x + 0.5f - w / 2f);
                bool inside = dx <= half && y > 2;
                bool border = inside && (dx > half - 2f || y < 5);
                t.SetPixel(x, y, inside ? (border ? Color.black : Color.white) : clear);
            }
            t.Apply();
            return t;
        }

        static GUIStyle s_small;
        static GUIStyle Small()
        {
            if (s_small == null) { s_small = new GUIStyle(GUI.skin.label) { richText = true, fontSize = 13 }; s_small.normal.textColor = Color.white; }
            return s_small;
        }
    }
}
