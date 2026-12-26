using System;
using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il radar (in basso a sinistra): un tamburello con dentro la mappa, che gira con la visuale; la N scorre lungo il bordo. Le
    /// immagini sono già pronte (Tools/genera_minimappa.py), sopra ci vanno le icone di missioni, attività, nemici. La mappa grande (tasto Tab) è in SalentoMinimap.Grande.cs: lì il giocatore mette
    /// il suo segnaposto, e la strada viola (LineaPercorso) porta fin lì. A mappa aperta i comandi si fermano (PlayerController.UiOpen).
    /// </summary>
    public partial class SalentoMinimap : MonoBehaviour
    {
        public static SalentoMinimap Instance { get; private set; }

        public KeyCode bigMapKey = KeyCode.Tab;
        public float viewOnFoot = 250f;     // metri mostrati a piedi, da un bordo all'altro
        public float viewInVehicle = 560f;  // ... e in macchina
        public bool IsBigMapOpen => m_bigMap;
        bool m_chiesta;
        /// <summary>Apre la mappa grande al prossimo fotogramma (dal menu di pausa).</summary>
        public void ApriMappa() => m_chiesta = true;
        /// <summary>Il segnaposto messo dal giocatore sulla mappa grande (in piano). Non si salva con la partita.</summary>
        public Vector3? Segnaposto { get; private set; }
        /// <summary>Lo mette lì, come un clic sulla mappa grande.</summary>
        public void Segna(Vector3 p) => Segnaposto = new Vector3(p.x, 0f, p.z);

        [Serializable] class Paese { public string id; public float minX, minZ, size; [NonSerialized] public Texture2D tex; [NonSerialized] public bool caricato; }
        [Serializable] class Info { public float minX, minZ, size; public int tiles = 3; public Paese[] paesi; }

        Info m_info;
        Texture2D[,] m_tiles;
        Texture2D m_white, m_arrow, m_spillo, m_tamburello;
        Material m_radar;
        static readonly int s_cerchio = Shader.PropertyToID("_Cerchio"), s_mappa = Shader.PropertyToID("_Mappa"), s_giro = Shader.PropertyToID("_Giro");
        bool m_incarico;
        bool m_bigMap;
        float m_view;
        Vector3 m_bigCenter; // centro della mappa grande, in metri del mondo
        readonly List<Vector3> m_patrolPos = new List<Vector3>(8);
        readonly LineaPercorso m_percorso = new LineaPercorso();

        void Awake() => Instance = this;
        void OnDestroy() { if (Instance == this) Instance = null; m_percorso.Butta(); m_carta?.ButtaTutto(); if (m_radar != null) Destroy(m_radar); }

        void Start()
        {
            var ta = Resources.Load<TextAsset>(Gym.Attiva ? "Salento/Minimappa/gym" : "Salento/Minimappa/minimappa");
            if (ta == null) { enabled = false; return; }
            m_info = JsonUtility.FromJson<Info>(ta.text);
            m_tiles = new Texture2D[m_info.tiles, m_info.tiles];
            for (int r = 0; r < m_info.tiles; r++)
                for (int c = 0; c < m_info.tiles; c++)
                    m_tiles[r, c] = Resources.Load<Texture2D>(Gym.Attiva ? "Salento/Minimappa/gym_pianta" : $"Salento/Minimappa/r{r}c{c}");
            m_white = Texture2D.whiteTexture;
            m_arrow = Hud.Immagine("freccia");
            m_tamburello = Hud.Immagine("tamburello");
            m_radar = new Material(Resources.Load<Shader>("Salento/Radar"));
            m_spillo = MakeSpillo();
            CaricaIcone();
            m_view = viewOnFoot;
            m_bigCenter = new Vector3(m_info.minX + m_info.size * 0.5f, 0f, m_info.minZ + m_info.size * 0.5f);
        }

        void Update()
        {
            if (m_info == null) return;
            var ped = Ped.Instance;
            bool otherUiOpen = (SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen) || SalaBet.Aperto || GymStanze.Aperto || PlayerController.Seduto
                || (MissionHUD.Instance != null && (MissionHUD.Instance.IsJournalOpen || MissionHUD.Instance.FermoAFineMissione));

            bool aperta = m_bigMap;
            if (ped != null && ped.IsDead) m_bigMap = false;

            bool apri = !Gym.Attiva && (Salento.Core.Comandi.Giu(bigMapKey) || m_chiesta);      // nella Gym lo stesso tasto apre l'elenco delle stanze
            m_chiesta = false;
            if (apri && !otherUiOpen && (ped == null || !ped.IsDead) && !PlayerController.CutsceneActive)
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
                || SalentoJobs.Meta.HasValue;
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
            if (mm == null || mm.ActiveMission == null) return SalentoJobs.Meta;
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
            else if (!PlayerController.UiOpen && Hud.Adesso) Radar(center, ped);
        }

        /// <summary>Da metri sulla mappa, contati dal centro del radar, a pixel dello schermo: davanti alla visuale è in alto.</summary>
        static Vector2 Gira(float est, float nord, float cos, float sin, float pxPerM) => new Vector2(est * cos - nord * sin, -est * sin - nord * cos) * pxPerM;

        void Radar(Vector3 qui, Ped ped)
        {
            float u = Hud.U, lato = 336f * u;
            var c = new Vector2(196f * u, Screen.height - 196f * u);
            if (Tocco.Mostra) Tocco.Radar(out c, out lato);       // in basso a sinistra c'è il pollice: il radar va in alto, più piccolo
            float r = lato * 0.5f * 0.735f;        // 0.735: dove comincia il legno in tamburello.png
            float pxPerM = 2f * r / m_view;
            var cam = Camera.main;
            float giro = cam != null ? cam.transform.eulerAngles.y : 0f, cos = Mathf.Cos(giro * Mathf.Deg2Rad), sin = Mathf.Sin(giro * Mathf.Deg2Rad);

            Hud.Arrotondato(Attorno(c, 2f * r), new Color(0.16f, 0.13f, 0.1f), r);          // dove la mappa non arriva
            m_radar.SetVector(s_cerchio, new Vector4(r, 2f * r + 2f, 0f, 0f));
            m_radar.SetVector(s_giro, new Vector4(cos, sin, 0f, 0f));
            float lr = m_info.size / m_info.tiles;
            for (int i = 0; i < m_info.tiles; i++)
                for (int k = 0; k < m_info.tiles; k++)
                    Lembo(m_tiles[i, k], m_info.minX + k * lr, m_info.minZ + m_info.size - (i + 1) * lr, lr, qui, c, r, pxPerM);
            if (m_info.paesi != null)
                foreach (var pa in m_info.paesi)
                {
                    float fuori = Fuori(pa.minX, pa.minZ, pa.size, qui);
                    if (fuori > m_view * 0.5f) { if (fuori > m_view * 1.5f) Scarica(pa); continue; }
                    CaricaPaese(pa);
                    Lembo(pa.tex, pa.minX, pa.minZ, pa.size, qui, c, r, pxPerM);
                }
            // la linea si dipinge pensando a uno schermo da 1080 righe: su uno più grande si allarga con tutto il resto
            var linea = m_percorso.Dipinta(qui, m_view, pxPerM / u, out var da, out float grande);
            if (linea != null) Lembo(linea, da.x, da.y, grande, qui, c, r, pxPerM);

            if (m_tamburello != null) GUI.DrawTexture(Attorno(c, lato), m_tamburello);
            Hud.Occupa(Hud.Posto.Radar, Attorno(c, lato));
            Tocco.Zona(Attorno(c, lato), bigMapKey);        // toccare il radar apre la mappa grande

            // Le icone stanno tutte dentro la pelle, senza arrivare ai sonagli e ai fiocchi (orlo), e non si coprono: prima la N, il segnaposto e
            // il giocatore, poi dalla più importante (le ultime di Raccogli). Quelle da non perdere restano sul bordo e scorrono di lato
            // se il posto è preso; le altre svaniscono arrivando al bordo, o si saltano.
            m_sulRadar.Clear();
            float io = 22f * u, orlo = r * 0.85f;
            var nord = new Vector2(-sin, -cos) * (orlo - 13f * u);
            m_sulRadar.Add(new Vector3(nord.x, nord.y, 13f * u));
            nord += c;
            Hud.Arrotondato(Attorno(nord, 26f * u), Hud.Panna, 13f * u);
            Hud.Arrotondato(Attorno(nord, 22f * u), new Color32(14, 9, 6, 255), 11f * u);
            Hud.Scritta("N", nord.x, nord.y + 6.5f * u, 13f * u, Hud.Panna, 0.5f);
            if (Segnaposto.HasValue)
            {
                const float raggio = 20f, sopra = 19.5f;       // il cerchio attorno allo spillo, e quanto sta sopra la punta
                Vector2 p = Dentro(Gira(Segnaposto.Value.x - qui.x, Segnaposto.Value.z - qui.z, cos, sin, pxPerM) - new Vector2(0f, sopra * u), io + raggio * u, orlo - raggio * u);
                if (Trova(ref p, raggio * u, 9)) GUI.DrawTexture(Spillo(c + p + new Vector2(0f, sopra * u), 28f * u), m_spillo);
            }
            for (int i = m_segni.Count - 1; i >= 0; i--)
            {
                var s = m_segni[i];
                float larga = (s.icona < 0 ? 15f : s.bordo ? 31f : s.gruppo == Gruppo.Tamburelli || s.gruppo == Gruppo.Barche || s.gruppo == Gruppo.Jet ? 21f : 26f) * u, raggio = larga * 0.58f;
                Vector2 p = Gira(s.p.x - qui.x, s.p.y - qui.z, cos, sin, pxPerM);
                float alfa = s.bordo ? 1f : Mathf.InverseLerp(orlo - raggio, orlo - raggio - 14f * u, p.magnitude);
                if (alfa <= 0f) continue;
                p = Dentro(p, io + raggio, orlo - raggio);
                if (Trova(ref p, raggio, s.bordo ? 9 : 1)) Bottone(c + p, larga, s, alfa);
            }
            if (ped != null) Freccia(c, ped.transform.eulerAngles.y - giro, 1.82f * u);
        }

        readonly List<Vector3> m_sulRadar = new List<Vector3>(32);      // quello che c'è già: centro e raggio

        /// <summary>Un punto del radar tenuto fra due cerchi: fuori dalla freccia del giocatore e dentro il bordo.</summary>
        static Vector2 Dentro(Vector2 p, float minimo, float massimo)
        {
            float d = p.magnitude;
            if (d < 0.01f) return new Vector2(0f, -minimo);
            return p * (Mathf.Clamp(d, minimo, massimo) / d);
        }

        /// <summary>Cerca posto a un'icona: dov'è, o girando un poco attorno al centro, da una parte e dall'altra. Falso se è tutto preso.</summary>
        bool Trova(ref Vector2 p, float raggio, int prove)
        {
            float passo = raggio * 0.6f / Mathf.Max(1f, p.magnitude);
            for (int i = 0; i < prove; i++)
            {
                float a = (i % 2 == 0 ? -1f : 1f) * ((i + 1) / 2) * passo, cos = Mathf.Cos(a), sin = Mathf.Sin(a);
                var q = new Vector2(p.x * cos - p.y * sin, p.x * sin + p.y * cos);
                bool libero = true;
                for (int k = 0; k < m_sulRadar.Count && libero; k++)
                    libero = Vector2.Distance(q, new Vector2(m_sulRadar[k].x, m_sulRadar[k].y)) >= raggio + m_sulRadar[k].z + 1f;
                if (!libero) continue;
                p = q;
                m_sulRadar.Add(new Vector3(p.x, p.y, raggio));
                return true;
            }
            return false;
        }

        /// <summary>Quanti metri mancano dal punto al quadrato della mappa (0 = è dentro).</summary>
        static float Fuori(float x0, float z0, float lato, Vector3 p) =>
            new Vector2(Mathf.Max(x0 - p.x, 0f, p.x - x0 - lato), Mathf.Max(z0 - p.z, 0f, p.z - z0 - lato)).magnitude;

        /// <summary>Un'immagine quadrata della mappa (angolo a sud-ovest e lato in metri) dentro il cerchio del radar: Radar.shader.</summary>
        void Lembo(Texture2D tex, float x0, float z0, float lato, Vector3 qui, Vector2 c, float r, float pxPerM)
        {
            if (tex == null || Fuori(x0, z0, lato, qui) > r / pxPerM) return;
            m_radar.SetVector(s_mappa, new Vector4((qui.x - x0) / lato, (qui.z - z0) / lato, 1f / (pxPerM * lato), 1f / tex.width));
            Graphics.DrawTexture(Attorno(c, 2f * r + 2f), tex, m_radar);
        }

        /// <summary>Un'icona del radar: tondo colorato col giro bianco e il bordo scuro, sempre dritta.</summary>
        void Bottone(Vector2 p, float lato, in Segno s, float alfa)
        {
            if (m_icone == null) return;
            GUI.color = new Color(0.047f, 0.031f, 0.024f, alfa);
            Casella(Attorno(p, lato * 1.16f), 0);
            GUI.color = new Color(1f, 1f, 1f, alfa);
            Casella(Attorno(p, lato * 1.04f), 0);
            Color c = s.colore; c.a = alfa;
            GUI.color = c;
            Casella(Attorno(p, lato * 0.92f), 0);
            GUI.color = new Color(1f, 1f, 1f, alfa);
            if (s.icona >= 0) Casella(Attorno(p, lato * 0.7f), s.icona);
            GUI.color = Color.white;
        }

        static void CaricaPaese(Paese pa)
        {
            if (pa.caricato) return;
            pa.tex = Resources.Load<Texture2D>("Salento/Minimappa/paese_" + pa.id);
            pa.caricato = true;
        }

        /// <summary>RAM: la mappa di un paese ormai lontano si scarica (prima restavano tutte quelle già viste).</summary>
        static void Scarica(Paese pa)
        {
            if (pa.tex == null) return;
            Resources.UnloadAsset(pa.tex);
            pa.tex = null; pa.caricato = false;
        }

        /// <summary>Le immagini della mappa grande mentre si prepara: quella intera (~4.8 m per pixel) e sopra il dettaglio dei paesi (0.75 m per pixel).</summary>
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
                        if (tr.xMax < -rect.width || tr.yMax < -rect.height || tr.x > 2f * rect.width || tr.y > 2f * rect.height) Scarica(pa);
                        continue;
                    }
                    if (tr.width < 40f) continue;   // da lontano basta la mappa intera
                    CaricaPaese(pa);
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
                    m_nomi.Add(new NomePaese { testo = t.name, centro = world.GetTownCenter(t.id), raggio = t.radius });
                else
                    foreach (var f in t.frazioni)          // più località nella stessa zona: un nome per ognuna
                        m_nomi.Add(new NomePaese { testo = f.name, centro = world.GetTownCenter(t.id) + new Vector3(f.x, 0f, f.y), raggio = f.radius });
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
    }
}
