using System;
using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Minimappa del Salento (in basso a sinistra, nord in alto) e mappa grande (tasto Tab).
    /// Blocca correttamente i comandi tramite PlayerController.UiOpen, gestisce pan/zoom in metri reali
    /// con clamp ai bordi, nomi dei paesi, tutti i nemici/taglie e le posizioni esatte dei marker.
    /// Sulla mappa grande il giocatore mette il suo segnaposto: la strada viola (LineaPercorso) porta lì.
    /// </summary>
    public class SalentoMinimap : MonoBehaviour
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
        float m_bigZoom = 1f;
        Vector3 m_bigCenter; // centro mappa grande in metri reali del mondo!
        readonly List<Vector3> m_patrolPos = new List<Vector3>(8);
        readonly LineaPercorso m_percorso = new LineaPercorso();

        void Awake() => Instance = this;
        void OnDestroy() { if (Instance == this) Instance = null; m_percorso.Butta(); }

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
            m_view = viewOnFoot;
            m_bigCenter = new Vector3(m_info.minX + m_info.size * 0.5f, 0f, m_info.minZ + m_info.size * 0.5f);
        }

        void Update()
        {
            if (m_info == null) return;
            var ped = Ped.Instance;
            bool otherUiOpen = (SalentoActivities.Instance != null && SalentoActivities.Instance.IsOpen) || SalaBet.Aperto
                || (MissionHUD.Instance != null && MissionHUD.Instance.IsJournalOpen);

            if (ped != null && ped.IsDead) m_bigMap = false;

            if (Salento.Core.Comandi.Giu(bigMapKey) && !otherUiOpen && (ped == null || !ped.IsDead))
            {
                m_bigMap = !m_bigMap;
                if (m_bigMap)
                {
                    // si apre sul giocatore, con il paese intorno (circa 1.5 km)
                    m_bigZoom = m_info.size / 1500f;
                    m_bigCenter = ped != null ? new Vector3(ped.transform.position.x, 0f, ped.transform.position.z)
                        : new Vector3(m_info.minX + m_info.size * 0.5f, 0f, m_info.minZ + m_info.size * 0.5f);
                }
            }
            else if (m_bigMap && Salento.Core.Comandi.Giu(KeyCode.Escape))
            {
                m_bigMap = false;
            }

            if (m_bigMap && Salento.Core.Comandi.UsaPad && Salento.Core.Comandi.Giu(KeyCode.Return))
            {
                var r = RettangoloGrande();
                Segna(new Vector2(r.width / 2f, r.height / 2f), r);   // col pad si punta col mirino al centro
            }
            AggiornaSegnaposto(ped);
            m_percorso.Aggiorna(TrafficManager.Network, Obiettivo(ped), ped != null ? ped.transform.position : Vector3.zero, ped == null || !ped.IsInVehicle);
            if (!m_bigMap) m_percorso.ChiudiGrande();

            float wanted = ped == null || !ped.IsInCraft ? viewOnFoot : ped.IsInPlane && !ped.CurrentPlane.ATerra ? viewInVehicle * 2.5f : viewInVehicle;
            m_view = Mathf.Lerp(m_view, wanted, Time.deltaTime * 1.5f);

            if (m_bigMap)
            {
                // zoom: rotellina, oppure +/- e Q/E (tenuti premuti); da tutto il Salento fino a 250 m
                float scroll = Input.mouseScrollDelta.y;
                if (Salento.Core.Comandi.Tasto(KeyCode.KeypadPlus) || Salento.Core.Comandi.Tasto(KeyCode.Equals) || Salento.Core.Comandi.Tasto(KeyCode.Plus) || Salento.Core.Comandi.Tasto(KeyCode.E)) scroll += Time.unscaledDeltaTime * 4f;
                if (Salento.Core.Comandi.Tasto(KeyCode.KeypadMinus) || Salento.Core.Comandi.Tasto(KeyCode.Minus) || Salento.Core.Comandi.Tasto(KeyCode.Q)) scroll -= Time.unscaledDeltaTime * 4f;
                if (Mathf.Abs(scroll) > 0.001f)
                    m_bigZoom = Mathf.Clamp(m_bigZoom * Mathf.Pow(1.25f, scroll), 1f, m_info.size / 250f);

                float viewMeters = m_info.size / m_bigZoom;
                float panSpeed = viewMeters * 0.65f * Time.deltaTime;
                // frecce, WASD o levetta sinistra
                m_bigCenter.x += Input.GetAxisRaw("Horizontal") * panSpeed;
                m_bigCenter.z += Input.GetAxisRaw("Vertical") * panSpeed;

                // Tasto C: ricentra subito sul giocatore
                if (Salento.Core.Comandi.Giu(KeyCode.C) && ped != null)
                {
                    m_bigCenter = new Vector3(ped.transform.position.x, 0f, ped.transform.position.z);
                    m_bigZoom = Mathf.Max(m_bigZoom, m_info.size / 1500f);
                }

                // Clamp pulito dentro i confini reali della mappa (impossibile finire nel vuoto nero!)
                float halfView = (m_info.size / m_bigZoom) * 0.5f;
                float minCx = m_info.minX + halfView;
                float maxCx = m_info.minX + m_info.size - halfView;
                float minCz = m_info.minZ + halfView;
                float maxCz = m_info.minZ + m_info.size - halfView;
                m_bigCenter.x = minCx <= maxCx ? Mathf.Clamp(m_bigCenter.x, minCx, maxCx) : m_info.minX + m_info.size * 0.5f;
                m_bigCenter.z = minCz <= maxCz ? Mathf.Clamp(m_bigCenter.z, minCz, maxCz) : m_info.minZ + m_info.size * 0.5f;
            }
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

        /// <summary>Mette il segnaposto nel punto p della mappa grande (pixel dal suo angolo in alto a sinistra), o lo toglie se p ci sta sopra.</summary>
        void Segna(Vector2 p, Rect rect)
        {
            float pxPerM = rect.width * m_bigZoom / m_info.size;
            if (Segnaposto.HasValue)
            {
                var s = Spillo(ToMap(Segnaposto.Value, m_bigCenter, pxPerM, rect), true);
                if (new Rect(s.x - 4f, s.y - 4f, s.width + 8f, s.height + 8f).Contains(p))
                {
                    Segnaposto = null;
                    SalentoAudio.PlayUi("hit");
                    return;
                }
            }
            Segnaposto = new Vector3(m_bigCenter.x + (p.x - rect.width / 2f) / pxPerM, 0f, m_bigCenter.z - (p.y - rect.height / 2f) / pxPerM);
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

        static Rect RettangoloGrande()
        {
            float s = Mathf.Min(Screen.width, Screen.height) * 0.84f;
            return new Rect((Screen.width - s) / 2f, (Screen.height - s) / 2f - 10f, s, s);
        }

        void OnGUI()
        {
            if (m_info == null || PlayerController.CutsceneActive || SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            var ped = Ped.Instance;
            Vector3 center = ped != null ? ped.transform.position : (Camera.main != null ? Camera.main.transform.position : Vector3.zero);

            if (m_bigMap)
            {
                // Sfondo leggermente oscurato dietro la mappa grande
                GUI.color = new Color(0f, 0f, 0f, 0.55f);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), m_white);
                GUI.color = Color.white;

                var rect = RettangoloGrande();
                float view = m_info.size / m_bigZoom;
                var clic = Event.current;
                if (clic.type == EventType.MouseDown && clic.button == 0 && rect.Contains(clic.mousePosition))
                {
                    Segna(clic.mousePosition - rect.position, rect);
                    clic.Use();
                }
                DrawMap(rect, m_bigCenter, view, true);
                bool pad = Comandi.UsaPad;
                if (pad) Mirino(rect.center);
                GUI.Label(new Rect(rect.x, rect.yMax + 6, rect.width, 44), pad
                    ? $"[{Comandi.Nome(bigMapKey)} / {Comandi.Nome(KeyCode.Escape)}] Chiudi  ·  {Comandi.Nome(KeyCode.Q)} / {Comandi.Nome(KeyCode.Plus)}: Zoom ({view / 1000f:0.0} km)  ·  {Comandi.Nome(KeyCode.W)}: Sposta\n[{Comandi.Nome(KeyCode.Return)}] {(Segnaposto.HasValue ? "Sposta il segnaposto, o toglilo se è al centro" : "Metti il segnaposto al centro")}"
                    : $"[{bigMapKey} / Esc] Chiudi  ·  Rotellina o Q/E: Zoom ({view / 1000f:0.0} km)  ·  WASD/Frecce: Sposta  ·  [C] Centra su Uccio\nClick: {(Segnaposto.HasValue ? "sposta il segnaposto  ·  Click sul segnaposto: toglilo" : "metti il segnaposto, la strada viola ti porta lì")}", Small());
            }
            else if (!PlayerController.UiOpen)
            {
                var rect = new Rect(16, Screen.height - size - 40, size, size);
                DrawMap(rect, center, m_view, false);
                var atmo = SalentoAtmosphere.Instance;
                if (atmo != null)
                {
                    string wLabel = atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo ? "Temporale"
                                  : atmo.CurrentWeather.ToString();
                    GUI.Label(new Rect(rect.x, rect.y - 24, rect.width, 20), wLabel, Small());
                }
            }
        }

        void DrawMap(Rect rect, Vector3 center, float view, bool big)
        {
            GUI.color = new Color(0, 0, 0, 0.82f);
            GUI.DrawTexture(new Rect(rect.x - 3, rect.y - 3, rect.width + 6, rect.height + 6), m_white);
            GUI.color = Color.white;

            GUI.BeginGroup(rect);
            float pxPerM = rect.width / view;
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
            // sopra, il dettaglio dei paesi (0.75 m per pixel): si carica la prima volta che entra nella vista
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

            m_percorso.Disegna(rect, center, pxPerM, big);

            // Nomi dei paesi sulla mappa grande per orientarsi nel Salento
            if (big) DrawTownNames(center, pxPerM, rect);

            var mm = MissionManager.Instance;
            var acts = SalentoActivities.Instance;
            if (acts != null)
            {
                for (int i = 0; i < acts.Spots.Count; i++)
                {
                    var s = acts.Spots[i];
                    Blip(ToMap(s.worldPos, center, pxPerM, rect), new Color(0.75f, 0.35f, 1f), big ? 13 : 10, rect, false, s.mapLetter);
                }
                for (int i = 0; i < acts.Collectibles.Count; i++)
                {
                    var c = acts.Collectibles[i];
                    if (c.marker != null)
                        Blip(ToMap(c.worldPos, center, pxPerM, rect), new Color(1f, 0.65f, 0.1f), big ? 8 : 7, rect, false, null);
                }
            }

            // Inizio delle missioni disponibili (usa la posizione REALE del marker con offset!)
            if (mm != null && mm.ActiveMission == null)
            {
                foreach (var m in mm.Missions)
                {
                    if (!mm.IsAvailable(m)) continue;
                    Vector3 mp;
                    if (!mm.TryGetStartMarkerPosition(m.id, out mp) && !SalentoWorld.Instance.TryGetPoi(m.startPoi, out mp, out _))
                        continue;
                    Blip(ToMap(mp, center, pxPerM, rect), m.IsSide ? new Color(0.35f, 0.85f, 0.35f) : new Color(1f, 0.82f, 0.1f),
                        big ? 14 : 10, rect, !m.IsSide, m.IsSide ? "S" : "M");
                }
            }

            // Tutti i nemici/inseguitori attivi nella missione (rosso!) o destinazione (azzurro)
            bool drewEnemies = false;
            if (mm != null && mm.ActiveMission != null)
            {
                var enemies = mm.GetActiveEnemyPositions();
                for (int i = 0; i < enemies.Count; i++)
                {
                    Blip(ToMap(enemies[i], center, pxPerM, rect), new Color(0.96f, 0.20f, 0.16f), big ? 12 : 10, rect, true, null);
                    drewEnemies = true;
                }
                if (!drewEnemies && mm.CurrentTarget.HasValue)
                    Blip(ToMap(mm.CurrentTarget.Value, center, pxPerM, rect), new Color(0.28f, 0.78f, 1f), big ? 14 : 11, rect, true, null);
            }
            else if (SalentoJobs.Instance != null && SalentoJobs.Instance.Target.HasValue)
                Blip(ToMap(SalentoJobs.Instance.Target.Value, center, pxPerM, rect), new Color(0.28f, 0.78f, 1f), big ? 14 : 11, rect, true, "L");
            else if (acts != null)
            {
                var bounties = acts.GetActiveBountyPositions();
                for (int i = 0; i < bounties.Count; i++)
                    Blip(ToMap(bounties[i], center, pxPerM, rect), new Color(1f, 0.32f, 0.2f), big ? 13 : 10, rect, true, "T");
            }

            // Barche ormeggiate nei porti (azzurro "N" = Nautica, distinto da "B" = Bar!)
            for (int i = 0; i < Boat.All.Count; i++)
            {
                var b = Boat.All[i];
                if (b != null)
                    Blip(ToMap(b.transform.position, center, pxPerM, rect), new Color(0.25f, 0.82f, 0.96f), big ? 11 : 9, rect, false, "N");
            }

            // I jet della base: solo quelli a portata della mappa piccola, uno per gruppo sulla grande
            for (int i = 0; i < Aereo.All.Count; i++)
            {
                var a = Aereo.All[i];
                if (a != null && !a.IsWrecked && a.Driver == null && (!big || i == 0))
                    Blip(ToMap(a.transform.position, center, pxPerM, rect), new Color(0.72f, 0.80f, 0.52f), big ? 12 : 9, rect, false, "J");
            }

            // Pattuglie Carabinieri durante un inseguimento (blu/rosso lampeggiante "C")
            WantedSystem.FillPatrolPositions(m_patrolPos);
            if (m_patrolPos.Count > 0)
            {
                Color pCol = (Mathf.FloorToInt(Time.time * 6f) % 2 == 0)
                    ? new Color(0.2f, 0.45f, 1f)
                    : new Color(1f, 0.22f, 0.22f);
                for (int i = 0; i < m_patrolPos.Count; i++)
                    Blip(ToMap(m_patrolPos[i], center, pxPerM, rect), pCol, big ? 13 : 10, rect, true, "C");
            }

            if (Segnaposto.HasValue)
            {
                Rect s = Spillo(ToMap(Segnaposto.Value, center, pxPerM, rect), big);
                // sulla minimappa, se è lontano, resta sul bordo dalla sua parte
                s.x = big ? s.x : Mathf.Clamp(s.x, 0f, rect.width - s.width);
                s.y = big ? s.y : Mathf.Clamp(s.y, 0f, rect.height - s.height);
                GUI.color = Color.white;
                GUI.DrawTexture(s, m_spillo);
            }

            // Giocatore
            var ped = Ped.Instance;
            if (ped != null)
            {
                Vector2 pp = ToMap(ped.transform.position, center, pxPerM, rect);
                float yaw = ped.transform.eulerAngles.y;
                var m0 = GUI.matrix;
                GUIUtility.RotateAroundPivot(yaw, pp);
                GUI.DrawTexture(new Rect(pp.x - 9, pp.y - 11, 18, 22), m_arrow);
                GUI.matrix = m0;
            }
            GUI.EndGroup();

            GUI.Label(new Rect(rect.x + rect.width / 2f - 8, rect.y + 2, 20, 20), "<b>N</b>", Small());
        }

        /// <summary>
        /// Nomi dei paesi sulla mappa grande: sopra l'abitato (non sopra le case), più grandi per i paesi più grandi,
        /// con il bordo scuro tutto attorno. Se il posto è occupato da un altro nome si prova sotto e ai lati;
        /// quando si è dentro un paese il nome resta sul bordo della mappa.
        /// </summary>
        void DrawTownNames(Vector3 center, float pxPerM, Rect rect)
        {
            var world = SalentoWorld.Instance;
            if (world.Data == null || world.Data.towns == null) return;
            if (m_nomi == null)
            {
                m_nomi = new List<NomePaese>(world.Data.towns.Count);
                foreach (var t in world.Data.towns)
                {
                    if (t.frazioni == null || t.frazioni.Count == 0)
                        m_nomi.Add(new NomePaese { testo = new GUIContent(t.name.ToUpperInvariant()), centro = world.GetTownCenter(t.id), raggio = t.radius });
                    else
                        foreach (var f in t.frazioni)          // più località nella stessa zona: un nome per ognuna
                            m_nomi.Add(new NomePaese { testo = new GUIContent(f.name.ToUpperInvariant()), centro = world.GetTownCenter(t.id) + new Vector3(f.x, 0f, f.y), raggio = f.radius });
                }
                m_nomi.Sort((x, y) => y.raggio.CompareTo(x.raggio));   // prima i paesi grandi: scelgono il posto migliore
            }
            if (s_nome == null)
                s_nome = new GUIStyle(GUI.skin.label) { richText = false, wordWrap = false, fontStyle = FontStyle.Bold,
                                                        alignment = TextAnchor.MiddleCenter, clipping = TextClipping.Overflow };
            m_occupati.Clear();
            m_occupati.Add(new Rect(rect.width / 2f - 14f, 0f, 28f, 24f));   // la "N" del nord

            for (int i = 0; i < m_nomi.Count; i++)
            {
                var n = m_nomi[i];
                Vector2 tp = ToMap(n.centro, center, pxPerM, rect);
                float r = n.raggio * pxPerM;
                if (tp.x + r < 0 || tp.x - r > rect.width || tp.y + r < 0 || tp.y - r > rect.height) continue;

                s_nome.fontSize = Mathf.RoundToInt(Mathf.Clamp(11f + n.raggio / 110f, 12f, 18f));
                Vector2 sz = s_nome.CalcSize(n.testo);
                sz.x += 8f;
                Rect posto = default;
                for (int k = 0; k < 4; k++)
                {
                    Vector2 p = k == 0 ? new Vector2(tp.x - sz.x / 2f, tp.y - r - sz.y - 2f)      // sopra
                              : k == 1 ? new Vector2(tp.x - sz.x / 2f, tp.y + r + 2f)             // sotto
                              : k == 2 ? new Vector2(tp.x + r + 4f, tp.y - sz.y / 2f)             // a destra
                              :          new Vector2(tp.x - r - 4f - sz.x, tp.y - sz.y / 2f);     // a sinistra
                    p.x = Mathf.Clamp(p.x, 4f, Mathf.Max(4f, rect.width - sz.x - 4f));
                    p.y = Mathf.Clamp(p.y, 4f, Mathf.Max(4f, rect.height - sz.y - 4f));
                    var lr = new Rect(p.x, p.y, sz.x, sz.y);
                    bool libero = true;
                    for (int j = 0; j < m_occupati.Count && libero; j++) libero = !m_occupati[j].Overlaps(lr);
                    if (k == 0 || libero) posto = lr;
                    if (libero) break;
                }
                m_occupati.Add(posto);

                GUI.color = new Color(0.13f, 0.09f, 0.06f, 0.9f);
                for (int k = 0; k < 8; k++)
                    GUI.Label(new Rect(posto.x + s_bordo[k].x, posto.y + s_bordo[k].y, posto.width, posto.height), n.testo, s_nome);
                GUI.color = new Color(1f, 0.97f, 0.86f);
                GUI.Label(posto, n.testo, s_nome);
            }
            GUI.color = Color.white;
            DrawTarghe(center, pxPerM, rect);
        }

        /// <summary>Targhette blu col numero delle statali ("SS101"), una ogni tanto lungo la strada, dove non coprono un nome.</summary>
        void DrawTarghe(Vector3 center, float pxPerM, Rect rect)
        {
            if (m_targhe == null)
            {
                m_targhe = new List<(GUIContent, Vector3)>();
                foreach (var (road, line) in SalentoWorld.Instance.DrivablePieces)
                {
                    if (road.kind != "superstrada" && road.kind != "statale") continue;
                    var sigla = new GUIContent(road.name.Split(' ')[0]);
                    float manca = 700f;
                    for (int i = 1; i < line.Count; i++)
                    {
                        float len = Vector3.Distance(line[i - 1], line[i]), t = manca;
                        for (; t <= len; t += 1800f) m_targhe.Add((sigla, Vector3.Lerp(line[i - 1], line[i], t / len)));
                        manca = t - len;
                    }
                }
            }
            var st = Center(11);
            int nomi = m_occupati.Count;
            foreach (var (sigla, dove) in m_targhe)
            {
                Vector2 p = ToMap(dove, center, pxPerM, rect);
                var r = new Rect(p.x - 23f, p.y - 8f, 46f, 16f);
                if (r.x < 4f || r.y < 4f || r.xMax > rect.width - 4f || r.yMax > rect.height - 4f) continue;
                var largo = new Rect(r.x - 40f, r.y - 40f, r.width + 80f, r.height + 80f);   // non troppo fitte
                bool libero = true;
                for (int j = 0; j < m_occupati.Count && libero; j++) libero = !m_occupati[j].Overlaps(j < nomi ? r : largo);
                if (!libero) continue;
                m_occupati.Add(r);
                GUI.color = Color.white;
                GUI.DrawTexture(new Rect(r.x - 1f, r.y - 1f, r.width + 2f, r.height + 2f), m_white);
                GUI.color = new Color(0.08f, 0.25f, 0.58f);
                GUI.DrawTexture(r, m_white);
                GUI.color = Color.white;
                GUI.Label(r, sigla, st);
            }
        }

        List<(GUIContent sigla, Vector3 dove)> m_targhe;

        class NomePaese { public GUIContent testo; public Vector3 centro; public float raggio; }
        List<NomePaese> m_nomi;
        readonly List<Rect> m_occupati = new List<Rect>(32);
        static GUIStyle s_nome;
        static readonly Vector2[] s_bordo =
        {
            new Vector2(-1.5f, 0f), new Vector2(1.5f, 0f), new Vector2(0f, -1.5f), new Vector2(0f, 1.5f),
            new Vector2(-1f, -1f), new Vector2(1f, -1f), new Vector2(-1f, 1f), new Vector2(1f, 1f),
        };

        static Vector2 ToMap(Vector3 w, Vector3 center, float pxPerM, Rect rect) =>
            new Vector2((w.x - center.x) * pxPerM + rect.width / 2f, (center.z - w.z) * pxPerM + rect.height / 2f);

        void Blip(Vector2 p, Color col, float s, Rect area, bool clampToEdge, string letter)
        {
            if (clampToEdge)
            {
                p.x = Mathf.Clamp(p.x, s / 2f, area.width - s / 2f);
                p.y = Mathf.Clamp(p.y, s / 2f, area.height - s / 2f);
            }
            GUI.color = Color.black;
            GUI.DrawTexture(new Rect(p.x - s / 2f - 1.5f, p.y - s / 2f - 1.5f, s + 3, s + 3), m_white);
            GUI.color = col;
            GUI.DrawTexture(new Rect(p.x - s / 2f, p.y - s / 2f, s, s), m_white);
            GUI.color = Color.white;
            if (letter != null)
                GUI.Label(new Rect(p.x - s / 2f, p.y - s / 2f - 1, s, s), $"<color=black><b>{letter}</b></color>", Center((int)(s * 0.9f)));
        }

        /// <summary>Lo spillo del segnaposto: la punta sta sul punto.</summary>
        static Rect Spillo(Vector2 p, bool grande)
        {
            float w = grande ? 24f : 18f, h = w * 44f / 32f;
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

        static GUIStyle s_small, s_center;
        static GUIStyle Small()
        {
            if (s_small == null) { s_small = new GUIStyle(GUI.skin.label) { richText = true, fontSize = 13 }; s_small.normal.textColor = Color.white; }
            return s_small;
        }
        static GUIStyle Center(int size)
        {
            if (s_center == null) s_center = new GUIStyle(GUI.skin.label) { richText = true, alignment = TextAnchor.MiddleCenter };
            s_center.fontSize = Mathf.Max(8, size);
            return s_center;
        }
    }
}
