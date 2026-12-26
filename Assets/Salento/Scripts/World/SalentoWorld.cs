using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Costruisce la mappa del Salento a runtime partendo da Resources/Salento/world.json.
    /// Nessun file di San Andreas viene usato per il mondo: terra, mare, strade, paesi e monumenti
    /// sono generati qui. Personaggi, veicoli e armi sono in Core/ (nessun file di gioco esterno).
    /// </summary>
    [DefaultExecutionOrder(-500)]
    public partial class SalentoWorld : MonoBehaviour
    {
        public static SalentoWorld Instance { get; private set; }

        [Tooltip("Sovrascrive la scala del JSON se > 0")]
        public float mapScaleOverride = 0f;
        [Tooltip("Numero di uliveti sparsi nelle campagne")]
        public int oliveGroves = 380;
        [Tooltip("Percentuale di ulivi secchi (Xylella)")]
        [Range(0f, 1f)] public float deadOliveRatio = 0.3f;
        public bool buildOnAwake = true;
        public int seed = 1745; // seme per la generazione procedurale (stesso seme = stessa mappa)

        public SalentoWorldData Data { get; private set; }
        public GeoProjection Projection { get; private set; }
        public SalentoMaterials Materials { get; private set; }
        public bool IsBuilt { get; private set; }

        /// <summary>Costa scalata nel piano XZ (x, z).</summary>
        public List<Vector2> Coast2D { get; } = new List<Vector2>();
        /// <summary>Polilinee delle strade extraurbane (piano XZ) con la loro larghezza.</summary>
        public List<(RoadData road, List<Vector2> line)> Roads2D { get; } = new List<(RoadData, List<Vector2>)>();
        /// <summary>Tratti di strada extraurbana effettivamente costruiti (fuori dai paesi importati): li usa il traffico.</summary>
        public List<(RoadData road, List<Vector3> line)> DrivablePieces { get; } = new List<(RoadData, List<Vector3>)>();
        /// <summary>Centri dei paesi (coordinate di gioco).</summary>
        public Vector3 TownCenter(TownData t) => m_townCenters[t.id];

        readonly Dictionary<string, Vector3> m_townCenters = new Dictionary<string, Vector3>();
        readonly Dictionary<string, OsmTownData> m_osmTowns = new Dictionary<string, OsmTownData>();
        readonly List<TownLandMask> m_masks = new List<TownLandMask>();
        /// <summary>La costa vera dei paesi di mare.</summary>
        public IReadOnlyList<TownLandMask> Maschere => m_masks;
        /// <summary>I campi della campagna (li crea CountrysideGenerator).</summary>
        public Campi Campi { get; internal set; }
        readonly Dictionary<string, Vector3> m_poiPositions = new Dictionary<string, Vector3>();
        readonly Dictionary<string, Quaternion> m_poiRotations = new Dictionary<string, Quaternion>();

        Transform m_root;
        System.Random m_rng;

        void Awake()
        {
            Instance = this;
            if (buildOnAwake)
                Build();
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        // ------------------------------------------------------------------ API pubblica

        // Dentro questa classe e nei costruttori le posizioni sono "in piano" (y = altezza dal suolo): la geometria
        // viene posata sul rilievo alla fine (Rilievo.Posa). Le posizioni date al gioco sono invece già alla quota vera.

        /// <summary>Centro del paese, alla quota del terreno.</summary>
        public Vector3 GetTownCenter(string townId) =>
            m_townCenters.TryGetValue(townId, out var p) ? Rilievo.A(p) : throw new KeyNotFoundException($"Città '{townId}' non trovata");

        /// <summary>Posizione (alla quota del terreno) e orientamento di un luogo o del centro di un paese.</summary>
        public bool TryGetPoi(string id, out Vector3 position, out Quaternion rotation)
        {
            rotation = Quaternion.identity;
            if (m_poiPositions.TryGetValue(id, out position))
            {
                m_poiRotations.TryGetValue(id, out rotation);
                position = Rilievo.A(position);
                return true;
            }
            if (m_townCenters.TryGetValue(id, out position))
            {
                position = Rilievo.A(position);
                return true;
            }
            return false;
        }

        /// <summary>Quota del terreno (m) sotto il punto.</summary>
        public float GroundHeight(Vector3 p) => Rilievo.Quota(p.x, p.z);

        public Vector3 GetPoi(string id) =>
            TryGetPoi(id, out var p, out _) ? p : throw new KeyNotFoundException($"POI '{id}' non trovato");

        readonly Dictionary<string, bool> m_prefabCache = new Dictionary<string, bool>();

        /// <summary>true se per questo luogo esiste un modello 3D in Resources/Salento/Landmarks/&lt;id o modello&gt;.prefab</summary>
        public bool HasLandmarkPrefab(PoiData poi)
        {
            string poiId = poi.NomeModello;
            if (!m_prefabCache.TryGetValue(poiId, out bool has))
                m_prefabCache[poiId] = has = Resources.Load<GameObject>("Salento/Landmarks/" + poiId) != null;
            return has;
        }

        List<Vector2> m_modelli;

        /// <summary>Il locale cade su un monumento con modello 3D: dentro la sua area sgombra (l'edificio che lo
        /// ospitava non c'è più) o a meno di 8 m dal suo punto. Lì la vetrina finirebbe attaccata al monumento.</summary>
        public bool NegozioSuMonumento(Vector3 p)
        {
            if (m_modelli == null)
            {
                m_modelli = new List<Vector2>();
                foreach (var poi in Data.pois)
                    if (poi.landmark != "negozio" && HasLandmarkPrefab(poi))
                    {
                        var c = m_poiPositions[poi.id];
                        m_modelli.Add(new Vector2(c.x, c.z));
                    }
            }
            var p2 = new Vector2(p.x, p.z);
            if (IsInsidePoiClearance(p2)) return true;
            foreach (var c in m_modelli)
                if ((c - p2).sqrMagnitude < 64f) return true;
            return false;
        }

        /// <summary>Limiti giocabili del mondo (terra + fascia di mare navigabile).</summary>
        public Bounds PlayableBounds { get; private set; }

        /// <summary>
        /// Cerca il punto libero più vicino (su terraferma, fuori dagli edifici cavi, niente muri/auto/persone) attorno a p, a spirale.
        /// </summary>
        public Vector3 FindFreeSpot(Vector3 p, float halfSize = 0.8f, float maxDistance = 40f)
        {
            p = Rilievo.A(p);
            if (IsOnLand(p) && IsFree(p, halfSize)) return p;
            Vector3 firstLand = Vector3.zero;
            bool hasLand = IsOnLand(p);
            if (hasLand) firstLand = p;

            for (float r = 1.5f; r <= maxDistance; r += 1.5f)
            {
                int steps = Mathf.Max(8, Mathf.RoundToInt(r * 2f));
                for (int i = 0; i < steps; i++)
                {
                    Vector3 q = Rilievo.A(p + Quaternion.Euler(0, i * 360f / steps, 0) * Vector3.forward * r);
                    if (!IsOnLand(q)) continue;
                    if (!hasLand) { hasLand = true; firstLand = q; }
                    if (IsFree(q, halfSize)) return q;
                }
            }
            return hasLand ? firstLand : p;
        }

        bool IsFree(Vector3 q, float halfSize)
        {
            // Controllo dall'alto: impedisce di spawnare dentro edifici OSM/procedurali cavi!
            if (Physics.Raycast(new Vector3(q.x, q.y + 60f, q.z), Vector3.down, out var hit, 65f, ~0, QueryTriggerInteraction.Ignore))
            {
                if (!hit.collider.gameObject.name.StartsWith("Terra")) return false;   // "Terra_..." e "Terra vera (costa)"
            }
            // niente sotto i piedi perché lì il terreno è scavato (anfiteatro, fossato): chi compare a quota piazza cadrebbe giù
            else if (InScavo(new Vector2(q.x, q.z))) return false;
            // scatola appoggiata alla pendenza: in salita non deve toccare il terreno a monte
            Vector3 su = Rilievo.Normale(q.x, q.z);
            return !Physics.CheckBox(q + su * 1.15f, new Vector3(halfSize, 1f, halfSize), Quaternion.FromToRotation(Vector3.up, su), ~0, QueryTriggerInteraction.Ignore);
        }

        /// <summary>Posti auto con le strisce dei parcheggi veri di ogni paese (OsmTownBuilder), riempiti da ParkedVehicles.</summary>
        public readonly Dictionary<string, List<Pose>> Stalli = new Dictionary<string, List<Pose>>();

        public bool TryGetOsmTown(string townId, out OsmTownData data) => m_osmTowns.TryGetValue(townId, out data);

        /// <summary>Terra o mare? Nei paesi di mare importati vale la costa vera, altrove quella in scala.</summary>
        public bool IsOnLand(Vector3 p)
        {
            foreach (var mask in m_masks)
                if (mask.Covers(p))
                    return mask.IsLand(p);
            // griglia grossa: le celle tutte lontane dalla costa rispondono subito (la costa ha ~1300 punti)
            sbyte k = LandCellKind(Mathf.FloorToInt(p.x / LandCell), Mathf.FloorToInt(p.z / LandCell));
            if (k != 0) return k > 0;
            return PolygonUtil.Contains(Coast2D, new Vector2(p.x, p.z));
        }

        /// <summary>C'è acqua in quel punto (mare o laghetto)? pelo = la sua quota.</summary>
        public bool SullAcqua(Vector3 p, out float pelo)
        {
            if (Laghi.Pelo(p, out pelo)) return true;
            pelo = Salento.Core.Boat.WaterY;
            return !IsOnLand(p);
        }

        /// <summary>Su una spiaggia (vere nei paesi, Spiagge.cs fuori) o sul suo fondale: lì non crescono alberi né vigne.</summary>
        public bool SullaSabbia(Vector3 p) => Spiagge.Leggi(p.x, p.z, out _) || (MaskAt(p)?.Spiaggia(p) ?? false);

        /// <summary>Su che cosa poggiano le ruote. Duro = asfalto, pietra, cemento.</summary>
        public enum Fondo { Duro, Terra, Sabbia }

        /// <summary>Il fondo in un punto, per la polvere delle auto. Piazze e parcheggi sono duri dovunque; fuori dai paesi decide la strada più
        /// vicina; dentro un paese è tutto duro, anche i giardini. In acqua dice Duro: niente polvere.</summary>
        public Fondo FondoSotto(Vector3 p)
        {
            if (Gym.Attiva) return FondoGym(p);
            var q = new Vector2(p.x, p.z);
            if (InPiazza(q)) return Fondo.Duro;
            if (DistanceToNearestRoad(q, out var road) <= 0.3f && road != null) return road.kind == "sterrata" ? Fondo.Terra : Fondo.Duro;
            if (SullAcqua(p, out _)) return Fondo.Duro;
            if (SullaSabbia(p)) return IsOnTownRoad(q) ? Fondo.Duro : Fondo.Sabbia;      // un lungomare
            if (IsInsideAnyTown(q) || Aeroporto.Dentro(p) || PistaGuerra.Dura(q)) return Fondo.Duro;
            // il lastricato del paese continua un po' oltre il suo cerchio
            foreach (var suolo in Pavimenti.Values)
                if (suolo.Lastricato(q)) return Fondo.Duro;
            return Fondo.Terra;
        }

        /// <summary>Il suolo steso sotto ogni paese caricato (lo riempie OsmTownBuilder).</summary>
        internal readonly Dictionary<string, OsmTownBuilder.Suolo> Pavimenti = new Dictionary<string, OsmTownBuilder.Suolo>();

        // piazze e parcheggi di tutti i paesi, più i piazzali che stanno nel modello di un luogo (PoiData.lastricato)
        List<(List<Vector2> poly, Vector2 min, Vector2 max)> m_piazze;

        void CaricaPiazze()
        {
            m_piazze = new List<(List<Vector2>, Vector2, Vector2)>();
            void Metti(List<Vector2> poly)
            {
                if (poly.Count < 3) return;
                Vector2 min = poly[0], max = poly[0];
                foreach (var q in poly) { min = Vector2.Min(min, q); max = Vector2.Max(max, q); }
                m_piazze.Add((poly, min, max));
            }
            foreach (var t in Data.towns)
            {
                if (!m_osmTowns.TryGetValue(t.id, out var osm)) continue;
                var c = m_townCenters[t.id];
                Vector2 centro = new Vector2(c.x, c.z) + Projection.RealMetersBetween(t.lat, t.lon, osm.centerLat, osm.centerLon);
                foreach (var area in osm.areas)
                {
                    if (area.kind != "piazza" && area.kind != "parcheggio") continue;
                    var poly = new List<Vector2>(area.points.Count / 2);
                    for (int i = 0; i + 1 < area.points.Count; i += 2) poly.Add(centro + new Vector2(area.points[i], area.points[i + 1]));
                    Metti(poly);
                }
            }
            foreach (var poi in Data.pois)
                if (!string.IsNullOrEmpty(poi.lastricato) && m_poiPositions.TryGetValue(poi.id, out var p)) Metti(LeggiSagoma(poi.lastricato, p));
        }

        /// <summary>Il punto è in una piazza o in un parcheggio?</summary>
        public bool InPiazza(Vector2 p)
        {
            if (m_piazze == null) CaricaPiazze();
            foreach (var s in m_piazze)
                if (p.x >= s.min.x && p.x <= s.max.x && p.y >= s.min.y && p.y <= s.max.y && PolygonUtil.Contains(s.poly, p))
                    return true;
            return false;
        }

        const float LandCell = 200f;
        // la riempie anche la mappa grande, da un altro thread (Missions/CartaDisegno.cs)
        readonly System.Collections.Concurrent.ConcurrentDictionary<long, sbyte> m_landCells = new System.Collections.Concurrent.ConcurrentDictionary<long, sbyte>();
        readonly Dictionary<long, bool> m_fullCells = new Dictionary<long, bool>();

        /// <summary>Cella da 200 m rispetto alla costa in scala: 1 = tutta terra, -1 = tutta mare, 0 = a cavallo della costa.</summary>
        sbyte LandCellKind(int cx, int cz)
        {
            long key = ((long)cx << 32) ^ (uint)cz;
            if (!m_landCells.TryGetValue(key, out sbyte k))
            {
                var c = new Vector2((cx + 0.5f) * LandCell, (cz + 0.5f) * LandCell);
                float d = (PolygonUtil.ClosestPointOnPolygonEdge(Coast2D, c, out _) - c).magnitude;
                k = d > LandCell * 0.75f ? (PolygonUtil.Contains(Coast2D, c) ? (sbyte)1 : (sbyte)-1) : (sbyte)0;
                m_landCells[key] = k;
            }
            return k;
        }

        /// <summary>Cella da 200 m tutta di terra e fuori dai paesi di mare: lì il suolo è la griglia del rilievo così com'è.</summary>
        bool LandCellFull(int cx, int cz)
        {
            long key = ((long)cx << 32) ^ (uint)cz;
            if (m_fullCells.TryGetValue(key, out bool full)) return full;
            full = LandCellKind(cx, cz) > 0;
            if (full)
            {
                var c = new Vector2((cx + 0.5f) * LandCell, (cz + 0.5f) * LandCell);
                foreach (var mask in m_masks)
                    if (mask.Fuori(new Vector3(c.x, 0f, c.y)) < MaskOverlap + LandCell * 0.75f) { full = false; break; }
                // attorno a uno scavo (fossato) la griglia del rilievo lo coprirebbe: lì la terra si stende a pezzi piccoli (AddSplit), col buco
                if (full && ScavoVicino(new Vector2(cx * LandCell, cz * LandCell), new Vector2((cx + 1) * LandCell, (cz + 1) * LandCell), 4f)) full = false;
            }
            m_fullCells[key] = full;
            return full;
        }

        /// <summary>La cella (colonna, riga) del rilievo sta in una cella da 200 m tutta di terra?</summary>
        bool CellaPiena(int ix, int iz)
        {
            float c = Rilievo.Cella;
            return LandCellFull(Mathf.FloorToInt((Rilievo.X0 + (ix + 0.5f) * c) / LandCell), Mathf.FloorToInt((Rilievo.Z0 + (iz + 0.5f) * c) / LandCell));
        }

        /// <summary>Il triangolo cade tutto in celle da 200 m "piene" (già coperte dalla griglia del rilievo)?</summary>
        bool TuttoPieno(Vector3 a, Vector3 b, Vector3 c)
        {
            if (!Rilievo.Caricato) return false;
            int x0 = Mathf.FloorToInt(Mathf.Min(a.x, Mathf.Min(b.x, c.x)) / LandCell), x1 = Mathf.FloorToInt(Mathf.Max(a.x, Mathf.Max(b.x, c.x)) / LandCell);
            int z0 = Mathf.FloorToInt(Mathf.Min(a.z, Mathf.Min(b.z, c.z)) / LandCell), z1 = Mathf.FloorToInt(Mathf.Max(a.z, Mathf.Max(b.z, c.z)) / LandCell);
            for (int x = x0; x <= x1; x++)
                for (int z = z0; z <= z1; z++)
                    if (!LandCellFull(x, z)) return false;
            return true;
        }

        TownLandMask MaskAt(Vector3 p)
        {
            foreach (var mask in m_masks)
                if (mask.Covers(p)) return mask;
            return null;
        }

        /// <summary>Città più vicina (per l'HUD: "Galatina", "Lecce"...).</summary>
        public TownData GetNearestTown(Vector3 p, out float distance)
        {
            TownData best = null;
            distance = float.MaxValue;
            if (Data == null || Data.towns == null) return null;
            foreach (var t in Data.towns)
            {
                if (!m_townCenters.TryGetValue(t.id, out var tc)) continue;
                float d = new Vector2(p.x - tc.x, p.z - tc.z).magnitude;   // in pianta: il centro è in piano, p alla sua quota
                if (t.id == Gym.Paesino && d > t.radius) continue;          // nella Gym il paese attorno al paesino è la Gym
                if (d < distance) { distance = d; best = t; }
            }
            return best;
        }

        // ------------------------------------------------------------------ costruzione

        public void Build()
        {
            if (IsBuilt) return;
            Instance = this;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            var tempi = new System.Text.StringBuilder();
            void Lap(string fase) { tempi.Append($" {fase} {sw.Elapsed.TotalSeconds:0.0}s"); sw.Restart(); }

            Data = SalentoWorldData.LoadFromResources();
            float scale = mapScaleOverride > 0 ? mapScaleOverride : Data.mapScale;
            Projection = new GeoProjection(Data.origin.lat, Data.origin.lon, scale, Data.mapPush, Data.mapPushRadius);
            Materials = new SalentoMaterials();
            m_rng = new System.Random(seed);
            Confine.Traccia(Gym.Attiva ? null : Data, Projection);
            if (Gym.Attiva) { BuildGym(); return; }
            Rilievo.Load();

            m_root = new GameObject("Salento").transform;
            m_root.SetParent(transform, false);

            foreach (var ll in Data.coastline)
            {
                var w = Projection.ToWorld(ll);
                Coast2D.Add(new Vector2(w.x, w.z));
            }

            foreach (var t in Data.towns)
                m_townCenters[t.id] = Projection.ToWorld(t.lat, t.lon);

            // paesi importati da OpenStreetMap (vie e edifici veri, costa vera nei paesi di mare)
            foreach (var t in Data.towns)
            {
                var ta = Resources.Load<TextAsset>("Salento/towns/" + t.id);
                if (ta == null) continue;
                var osm = JsonUtility.FromJson<OsmTownData>(ta.text);
                if (osm.radius <= 0) osm.radius = t.radius;
                m_osmTowns[t.id] = osm;
                if (osm.maskSize > 0 && osm.maskRuns != null && osm.maskRuns.Count > 0)
                    m_masks.Add(new TownLandMask(m_townCenters[t.id], osm));
            }

            Lap("dati+OSM");
            ResolvePois();
            SpianaMonumenti();
            BuildLandAndSea();
            BuildTownLandPatches();
            BuildShore();
            BuildRoads();
            Confine.Dividi(this);
            Lap("terra+strade");

            var buildings = new MeshBatcher(m_root, "Edifici", true);
            var props = new MeshBatcher(m_root, "Dettagli", false);

            // i paesi (con i loro monumenti) sono pezzi a sé: in gioco si caricano solo quelli vicini (vedi Update)
            foreach (var t in Data.towns) m_townExtent[t.id] = Zona.Massimo(t.radius, t.lobi);
            foreach (var poi in Data.pois)
                if (!string.IsNullOrEmpty(poi.town) && m_townExtent.ContainsKey(poi.town) && IsLandmark(poi))
                {
                    var d = m_poiPositions[poi.id] - m_townCenters[poi.town]; d.y = 0f;
                    m_townExtent[poi.town] = Mathf.Max(m_townExtent[poi.town], d.magnitude + 40f);
                }
            if (Application.isPlaying)
            {
                TryGetPoi(Data.startPoi, out var start, out _);
                LoadTownsAround(start, LoadDistance);
            }
            else
                LoadTownsAround(Vector3.zero, 1e9f);   // anteprima nell'editor: tutto
            Lap("paesi");

            foreach (var poi in Data.pois)
                if (IsLandmark(poi) && (string.IsNullOrEmpty(poi.town) || !m_townExtent.ContainsKey(poi.town)))
                    LandmarkBuilder.Build(this, poi, m_poiPositions[poi.id], m_poiRotations[poi.id], buildings, props, Materials);

            Lap("monumenti");
            CountrysideGenerator.Build(this, buildings, props, Materials, m_rng, oliveGroves, deadOliveRatio);
            Lap("campagna");
            BillboardGenerator.Build(this, buildings, Materials);

            buildings.Flush();
            props.Flush();
            Lap("cartelloni+mesh");
            MeshBatcher.BakePendingColliders();
            Lap("collider");

            if (Application.isPlaying && Confine.Attivo) gameObject.AddComponent<Confine>().Init(this);      // reti e muri, attorno alla camera
            IsBuilt = true;
            Debug.Log($"[Salento] Mappa '{Data.name}' generata: {Data.towns.Count} paesi, {Data.roads.Count} strade, {Data.pois.Count} luoghi, scala {scale}; tempi:{tempi}");
        }

        // ------------------------------------------------------------------ paesi caricati a zone

        /// <summary>Un paese si carica entro questa distanza dal suo bordo e si scarica oltre UnloadDistance.</summary>
        public const float LoadDistance = 700f, UnloadDistance = 1200f;

        class TownChunk { public Transform root; public MeshBatcher solid, deco; public readonly List<Mesh> nav = new List<Mesh>(); public readonly List<Bounds> navBoxes = new List<Bounds>(); }
        readonly Dictionary<string, TownChunk> m_loadedTowns = new Dictionary<string, TownChunk>();
        readonly Dictionary<string, float> m_townExtent = new Dictionary<string, float>();
        float m_nextStreamCheck;

        /// <summary>Dove vanno gli oggetti creati dai costruttori (il pezzo del paese in costruzione, o la mappa).</summary>
        public Transform BuildParent => m_buildParent != null ? m_buildParent : transform;
        Transform m_buildParent;
        /// <summary>Cresce a ogni paese caricato o scaricato (la NavMesh rilegge le collisioni).</summary>
        public int GeometryVersion { get; private set; }

        bool IsLandmark(PoiData poi) => !string.IsNullOrEmpty(poi.landmark) || HasLandmarkPrefab(poi);   // anche i luoghi senza segnaposto, se hanno un modello

        public bool IsTownLoaded(string id) => m_loadedTowns.ContainsKey(id);
        /// <summary>Vero mentre un paese si sta costruendo a pezzi (dopo un teletrasporto può durare decine di secondi).</summary>
        public bool StaCaricando => m_jobTown != null;

        float DistanceToTownEdge(TownData t, Vector3 p)
        {
            var d = p - m_townCenters[t.id]; d.y = 0f;
            return d.magnitude - m_townExtent[t.id];
        }

        /// <summary>Carica subito (nello stesso fotogramma) i paesi entro <paramref name="distance"/> m da <paramref name="p"/>.</summary>
        public void LoadTownsAround(Vector3 p, float distance = 0f)
        {
            foreach (var t in Data.towns)
                if (!m_loadedTowns.ContainsKey(t.id) && DistanceToTownEdge(t, p) < distance)
                {
                    if (m_jobTown != t) { RunJob(float.MaxValue); StartJob(t); }
                    RunJob(float.MaxValue);
                }
        }

        // costruzione a fette: un paese alla volta, qualche millisecondo per fotogramma
        /// <summary>Un passo della costruzione che chiede di aspettare il fotogramma dopo (es. collider in calcolo sui core).</summary>
        public static readonly object NextFrame = new object();
        readonly Stack<System.Collections.IEnumerator> m_job = new Stack<System.Collections.IEnumerator>();
        TownData m_jobTown;
        TownChunk m_jobChunk;
        System.Diagnostics.Stopwatch m_jobTime;

        void StartJob(TownData t)
        {
            var root = new GameObject("Paese " + t.name).transform;
            root.SetParent(m_root, false);
            m_jobChunk = new TownChunk { root = root, solid = new MeshBatcher(root, "Edifici", true, 200f) { Lontano = true }, deco = new MeshBatcher(root, "Dettagli", false, 200f) };
            m_jobTown = t;
            m_jobTime = System.Diagnostics.Stopwatch.StartNew();
            m_job.Clear();
            m_job.Push(TownSteps(t, m_jobChunk));
        }

        System.Collections.IEnumerator TownSteps(TownData t, TownChunk chunk)
        {
            yield return TownGenerator.Build(this, t, m_townCenters[t.id], chunk.solid, chunk.deco, Materials, Hash(t.id));
            foreach (var poi in Data.pois)
                if (poi.town == t.id && IsLandmark(poi))
                {
                    int prima = chunk.root.childCount;
                    LandmarkBuilder.Build(this, poi, m_poiPositions[poi.id], m_poiRotations[poi.id], chunk.solid, chunk.deco, Materials);
                    // una pianta non quadrata (una L, un lato di piazza): il suo ingombro vero, non il riquadro che la contiene
                    if (!string.IsNullOrEmpty(poi.ingombro))
                    {
                        var piante = new List<List<Vector2>>();
                        foreach (string pianta in poi.ingombro.Split('|'))   // più pezzi: una porta in cui si passa sotto l'arco
                            piante.Add(LeggiSagoma(pianta, m_poiPositions[poi.id]));
                        yield return AddNavFootprints(piante);
                        continue;
                    }
                    // ingombro del modello 3D per la NavMesh (le insegne no)
                    for (int i = prima; i < chunk.root.childCount; i++)
                    {
                        var c = chunk.root.GetChild(i);
                        if (c.name.StartsWith("Insegna")) continue;
                        var rs = c.GetComponentsInChildren<Renderer>();
                        if (rs.Length == 0) continue;
                        var b = rs[0].bounds;
                        foreach (var r in rs) b.Encapsulate(r.bounds);
                        chunk.navBoxes.Add(b);
                    }
                    yield return null;
                }
            if (m_osmTowns.TryGetValue(t.id, out var osm))
                foreach (var mask in m_masks)
                    if (mask.Di(osm) && mask.ConCosta)
                        yield return Porti.Costruisci(t.id, chunk.root, osm, mask, m_townCenters[t.id], chunk.solid, Materials, OsmTownBuilder.Lib(Materials));
            if (osm != null)
            {
                var strati = Mura.Di(m_townCenters[t.id]);
                if (strati.Count > 0) yield return Mura.Costruisci(strati, osm, m_townCenters[t.id], chunk.solid, Materials, chunk.nav, chunk.root, chunk.deco);
            }
            yield return chunk.solid.FlushSteps();
            yield return chunk.deco.FlushSteps();
            yield return MeshBatcher.BakePendingCollidersSteps();
        }

        /// <summary>Porta avanti il paese in costruzione per al massimo <paramref name="budgetMs"/> ms.</summary>
        void RunJob(float budgetMs)
        {
            if (m_jobTown == null) return;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            m_buildParent = m_jobChunk.root;
            PropInstancer.Owner = Hash(m_jobTown.id);
            try
            {
                while (m_job.Count > 0)
                {
                    var top = m_job.Peek();
                    long prima = sw.ElapsedMilliseconds;
                    bool more = top.MoveNext();
                    // un passo solo che dura tanto è uno scatto in gioco: nel log, per sapere quale spezzare
                    if (budgetMs < float.MaxValue && sw.ElapsedMilliseconds - prima > 100)
                        Debug.Log($"[Salento] Passo lento ({sw.ElapsedMilliseconds - prima} ms) in {top.GetType().Name} di {m_jobTown.name}, fase: {OsmTownBuilder.Fase}, fermo al yield n. {top.GetType().GetField("<>1__state", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic)?.GetValue(top)}");
                    if (!more) { m_job.Pop(); continue; }
                    if (top.Current is System.Collections.IEnumerator inner) { m_job.Push(inner); continue; }
                    if (sw.ElapsedMilliseconds >= budgetMs || (top.Current == NextFrame && budgetMs < float.MaxValue)) return;
                }
            }
            finally { m_buildParent = null; PropInstancer.Owner = 0; }
            m_loadedTowns[m_jobTown.id] = m_jobChunk;
            GeometryVersion++;
            Debug.Log($"[Salento] Paese {m_jobTown.name} caricato in {m_jobTime.ElapsedMilliseconds} ms ({m_loadedTowns.Count} in memoria)");
            m_jobTown = null;
            m_jobChunk = null;
        }

        /// <summary>Piante delle case del paese in costruzione: diventano prismi bassi "non calpestabili" per la NavMesh.
        /// A pezzi (un passo della costruzione del paese): tutto insieme a Lecce erano 250 ms fermi.</summary>
        public System.Collections.IEnumerator AddNavFootprints(List<List<Vector2>> polys)
        {
            var chunk = m_jobChunk;
            if (chunk == null) yield break;
            string id = m_jobTown.id;
            const float H = 1.0f;   // sotto l'altezza dei pedoni (agentHeight 1.75): il suolo coperto non è calpestabile
            // a riquadri da 120 m: con una mesh sola per tutto il paese ogni pezzo di NavMesh la scorreva tutta, e i suoi
            // calcoli tenevano occupati i core tanto da fermare la fisica per 0,6 s (Lecce, 13/12/2026)
            var riquadri = new Dictionary<Vector2Int, MeshBuilder>();
            int fatti = 0;
            foreach (var poly in polys)
            {
                if ((++fatti & 255) == 0) yield return null;
                var pp = new List<Vector2>(poly);
                if (pp.Count > 3 && (pp[0] - pp[pp.Count - 1]).sqrMagnitude < 0.01f) pp.RemoveAt(pp.Count - 1);
                if (pp.Count < 3) continue;
                var kr = new Vector2Int(Mathf.FloorToInt(pp[0].x / 120f), Mathf.FloorToInt(pp[0].y / 120f));
                if (!riquadri.TryGetValue(kr, out var mb)) riquadri[kr] = mb = new MeshBuilder();
                int start = mb.vertices.Count;
                foreach (var q in pp) { mb.vertices.Add(new Vector3(q.x, H, q.y)); mb.normals.Add(Vector3.up); mb.uvs.Add(Vector2.zero); }
                foreach (int idx in PolygonUtil.Triangulate(pp)) mb.triangles.Add(start + idx);
                for (int i = 0; i < pp.Count; i++)
                {
                    Vector2 a = pp[i], b = pp[(i + 1) % pp.Count];
                    mb.AddQuad(new Vector3(a.x, 0f, a.y), new Vector3(b.x, 0f, b.y), new Vector3(b.x, H, b.y), new Vector3(a.x, H, a.y));
                }
            }
            foreach (var mb in riquadri.Values)
            {
                if (mb.VertexCount == 0) continue;
                Rilievo.Posa(mb);
                chunk.nav.Add(mb.ToMesh("NavMesh piante " + id));
                yield return null;
            }
        }

        /// <summary>Ingombri dei luoghi fuori dai paesi (l'aeroporto), già alla quota vera: i personaggi ci girano attorno.</summary>
        public readonly List<Mesh> NavLuoghi = new List<Mesh>();

        /// <summary>Aggiunge alla NavMesh i riquadri che toccano l'area da costruire (area 1 = non ci si cammina).</summary>
        static void AggiungiIngombri(List<UnityEngine.AI.NavMeshBuildSource> list, List<Mesh> ingombri, Vector3 center, float size)
        {
            foreach (var nav in ingombri)
            {
                var nb = nav.bounds;
                if (Mathf.Abs(nb.center.x - center.x) > nb.extents.x + size * 0.5f + 10f || Mathf.Abs(nb.center.z - center.z) > nb.extents.z + size * 0.5f + 10f) continue;
                list.Add(new UnityEngine.AI.NavMeshBuildSource
                {
                    shape = UnityEngine.AI.NavMeshBuildSourceShape.Mesh, sourceObject = nav,
                    transform = Matrix4x4.identity, area = 1,
                });
            }
        }

        Mesh m_navSuolo;
        readonly Dictionary<Rilievo.Terrapieno, Mesh> m_navPianori = new Dictionary<Rilievo.Terrapieno, Mesh>();

        /// <summary>Suolo per la NavMesh attorno a uno strato chiuso da mura: le celle tagliate lungo il giro, col dislivello
        /// dei muri. Una cella toccata da più strati (Otranto) la fa solo il primo.</summary>
        Mesh NavPianoro(Rilievo.Terrapieno t)
        {
            if (m_navPianori.TryGetValue(t, out var m) && m != null) return m;
            var mb = Mura.Celle(new[] { t }, (ix, iz) =>
            {
                foreach (var p in Rilievo.Terrapieni) if (Mura.Tocca(p, ix, iz)) return p != t;
                return false;
            });
            Rilievo.Posa(mb);
            return m_navPianori[t] = mb.ToMesh("NavMesh pianoro");
        }

        /// <summary>Geometria semplice per la NavMesh: suolo (le facce del rilievo) + piante delle case + ingombri dei monumenti
        /// dei paesi caricati.</summary>
        /// <param name="quote">quota più bassa e più alta del suolo nell'area (per la fascia verticale della NavMesh)</param>
        public void CollectNavSources(List<UnityEngine.AI.NavMeshBuildSource> list, Vector3 center, float size, out Vector2 quote)
        {
            list.Clear();
            quote = Vector2.zero;
            if (Rilievo.Caricato)
            {
                // il suolo dell'area: una cella del rilievo = due triangoli (come la terra vera)
                float c = Rilievo.Cella, half = size * 0.5f + 10f;
                int ix0 = Mathf.FloorToInt((center.x - half - Rilievo.X0) / c), ix1 = Mathf.CeilToInt((center.x + half - Rilievo.X0) / c);
                int iz0 = Mathf.FloorToInt((center.z - half - Rilievo.Z0) / c), iz1 = Mathf.CeilToInt((center.z + half - Rilievo.Z0) / c);
                int w = ix1 - ix0 + 1, h = iz1 - iz0 + 1;
                var verts = new Vector3[w * h];
                var tris = new int[(w - 1) * (h - 1) * 6];
                int t = 0;
                float lo = float.MaxValue, hi = float.MinValue;
                for (int z = 0; z < h; z++)
                    for (int x = 0; x < w; x++)
                    {
                        float q = Rilievo.Nodo(ix0 + x, iz0 + z);
                        if (q < lo) lo = q;
                        if (q > hi) hi = q;
                        verts[z * w + x] = new Vector3(Rilievo.X0 + (ix0 + x) * c, q, Rilievo.Z0 + (iz0 + z) * c);
                    }
                var area = Rect.MinMaxRect(center.x - half, center.z - half, center.x + half, center.z + half);
                var pianori = new List<Rilievo.Terrapieno>();
                foreach (var p in Rilievo.Terrapieni) if (p.riquadro.Overlaps(area)) pianori.Add(p);
                for (int z = 0; z < h - 1; z++)
                    for (int x = 0; x < w - 1; x++)
                    {
                        bool altrove = false;
                        foreach (var p in pianori) altrove |= Mura.Tocca(p, ix0 + x, iz0 + z);
                        if (altrove) continue;
                        int a = z * w + x, b = a + 1, d = a + w, e = d + 1;   // a = sud-ovest, e = nord-est
                        tris[t++] = a; tris[t++] = d; tris[t++] = e;
                        tris[t++] = a; tris[t++] = e; tris[t++] = b;
                    }
                if (m_navSuolo == null) m_navSuolo = new Mesh { name = "NavMesh suolo" };
                m_navSuolo.Clear();
                m_navSuolo.vertices = verts;
                if (t < tris.Length) System.Array.Resize(ref tris, t);
                m_navSuolo.triangles = tris;
                foreach (var p in pianori)
                {
                    var m = NavPianoro(p);
                    if (m.vertexCount == 0) continue;
                    lo = Mathf.Min(lo, m.bounds.min.y); hi = Mathf.Max(hi, m.bounds.max.y);
                    list.Add(new UnityEngine.AI.NavMeshBuildSource
                    {
                        shape = UnityEngine.AI.NavMeshBuildSourceShape.Mesh, sourceObject = m,
                        transform = Matrix4x4.identity, area = 0,
                    });
                }
                quote = new Vector2(lo, hi);
                list.Add(new UnityEngine.AI.NavMeshBuildSource
                {
                    shape = UnityEngine.AI.NavMeshBuildSourceShape.Mesh, sourceObject = m_navSuolo,
                    transform = Matrix4x4.identity, area = 0,
                });
            }
            else
                list.Add(new UnityEngine.AI.NavMeshBuildSource
                {
                    shape = UnityEngine.AI.NavMeshBuildSourceShape.Box,
                    size = new Vector3(size + 20f, 0.2f, size + 20f),
                    transform = Matrix4x4.Translate(new Vector3(center.x, -0.1f, center.z)),
                    area = 0,
                });
            AggiungiIngombri(list, NavLuoghi, center, size);
            foreach (var chunk in m_loadedTowns.Values)
            {
                AggiungiIngombri(list, chunk.nav, center, size);
                foreach (var b in chunk.navBoxes)
                    list.Add(new UnityEngine.AI.NavMeshBuildSource
                    {
                        shape = UnityEngine.AI.NavMeshBuildSourceShape.Box,
                        size = new Vector3(b.size.x, 1.0f, b.size.z),
                        transform = Matrix4x4.Translate(new Vector3(b.center.x, Rilievo.Quota(b.center.x, b.center.z) + 0.5f, b.center.z)),
                        area = 1,
                    });
            }
        }

        /// <summary>Toglie i pezzi del paese un po' per fotogramma: migliaia di muri tolti alla fisica tutti insieme
        /// erano uno scatto da 0,3 s (misurato lasciando Galatina il 13/12/2026). Il paese è già lontano, non si vede.</summary>
        System.Collections.IEnumerator SmontaPaese(TownChunk chunk)
        {
            var root = chunk.root;
            for (int i = root.childCount - 1, n = 0; i >= 0; i--)
            {
                Destroy(root.GetChild(i).gameObject);
                if (++n % 200 == 0) yield return null;
            }
            yield return null;
            foreach (var m in chunk.solid.Meshes) SafeDestroy(m);
            foreach (var m in chunk.deco.Meshes) SafeDestroy(m);
            SafeDestroy(root.gameObject);
            LandmarkBuilder.DimenticaOpachi();
            Resources.UnloadUnusedAssets();   // RAM: via i modelli e le texture dei monumenti del paese lasciato
        }

        void UnloadTown(TownData t)
        {
            if (!m_loadedTowns.TryGetValue(t.id, out var chunk)) return;
            m_loadedTowns.Remove(t.id);
            Debug.Log($"[Salento] Paese {t.name} scaricato");
            if (Application.isPlaying) StartCoroutine(SmontaPaese(chunk));
            else
            {
                foreach (var m in chunk.solid.Meshes) SafeDestroy(m);
                foreach (var m in chunk.deco.Meshes) SafeDestroy(m);
                SafeDestroy(chunk.root.gameObject);
            }
            foreach (var nav in chunk.nav) SafeDestroy(nav);
            PropInstancer.RemoveOwner(Hash(t.id));
            Lampioni.Clear(t.id);
            TownRoadSegs.Remove(t.id);
            Pavimenti.Remove(t.id);
            Semafori.Clear(t.id);
            Segnaletica.Clear(t.id);
            SalentoAtmosphere.Interni.RemoveAll(x => x.Item1 == null || x.Item1.IsChildOf(chunk.root));
            GeometryVersion++;
        }

        void Update()
        {
            if (!IsBuilt || !Application.isPlaying) return;
            Transform focus = Salento.Core.Ped.Instance != null ? Salento.Core.Ped.Instance.transform
                : (Camera.main != null ? Camera.main.transform : null);
            if (focus == null) return;
            Vector3 p = focus.position;
            if (m_jobTown != null)
            {
                // dentro il paese ancora vuoto (es. teletrasporto): fette più grosse, deve comparire presto
                RunJob(DistanceToTownEdge(m_jobTown, p) < 50f ? 25f : 5f);
                return;
            }
            if (Time.time < m_nextStreamCheck) return;
            m_nextStreamCheck = Time.time + 0.5f;
            foreach (var t in Data.towns)
            {
                float d = DistanceToTownEdge(t, p);
                if (d > UnloadDistance && m_loadedTowns.ContainsKey(t.id)) UnloadTown(t);
            }
            // un paese alla volta: prima quello più vicino
            TownData best = null; float bestD = LoadDistance;
            foreach (var t in Data.towns)
            {
                if (m_loadedTowns.ContainsKey(t.id)) continue;
                float d = DistanceToTownEdge(t, p);
                if (d < bestD) { bestD = d; best = t; }
            }
            if (best != null) StartJob(best);
        }

        /// <summary>Terreno in piano sotto la pianta di ogni monumento con un modello 3D (i modelli hanno il pavimento
        /// piatto): vedi Rilievo.Spiana.</summary>
        void SpianaMonumenti()
        {
            foreach (var poi in Data.pois)
            {
                if (poi.terrenoVero || !HasLandmarkPrefab(poi) || !m_poiPositions.TryGetValue(poi.id, out var p)) continue;
                var prefab = Resources.Load<GameObject>("Salento/Landmarks/" + poi.NomeModello);
                bool trovato = false, haLod = false;
                var b = new Bounds();
                var pezzi = prefab.GetComponentsInChildren<MeshFilter>();
                foreach (var mf in pezzi) haLod |= mf.name.EndsWith("_LOD0");
                foreach (var mf in pezzi)
                {
                    // modelli esportati: il pezzo _LOD0; prefab fatti a mano (senza LOD): tutti i pezzi
                    if (mf.sharedMesh == null || (haLod ? !mf.name.EndsWith("_LOD0") : mf.name.EndsWith("_collider"))) continue;
                    var mb = mf.sharedMesh.bounds;
                    var tr = prefab.transform.worldToLocalMatrix * mf.transform.localToWorldMatrix;
                    for (int i = 0; i < 8; i++)
                    {
                        var q = tr.MultiplyPoint3x4(mb.center + Vector3.Scale(mb.extents,
                            new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)));
                        if (trovato) b.Encapsulate(q); else { b = new Bounds(q, Vector3.zero); trovato = true; }
                    }
                }
                if (trovato) Rilievo.Spiana(p, m_poiRotations[poi.id] * Quaternion.Euler(0, poi.modelYaw, 0), b.min, b.max);
            }
            // RAM: per leggere gli ingombri si sono caricati i modelli di tutti i monumenti del Salento (200 MB):
            // via quelli che nessun paese caricato usa, torneranno quando si arriva nel loro paese
            Resources.UnloadUnusedAssets();
        }

        void ResolvePois()
        {
            foreach (var poi in Data.pois)
            {
                Vector3 p;
                if (!string.IsNullOrEmpty(poi.town))
                {
                    var town = Data.GetTown(poi.town);
                    if (town == null)
                    {
                        Debug.LogWarning($"[Salento] POI '{poi.id}': città '{poi.town}' sconosciuta.");
                        p = Projection.ToWorld(poi.lat, poi.lon) + new Vector3(poi.offset.x, 0, poi.offset.y);
                    }
                    else
                    {
                        Vector3 c = Projection.ToWorld(town.lat, town.lon);
                        Vector2 local = poi.offset;
                        if (poi.lat != 0 || poi.lon != 0)
                            local += Projection.RealMetersBetween(town.lat, town.lon, poi.lat, poi.lon); // scala urbana 1:1
                        p = c + new Vector3(local.x, 0, local.y);
                    }
                }
                else
                {
                    p = Projection.ToWorld(poi.lat, poi.lon) + new Vector3(poi.offset.x, 0, poi.offset.y);
                }

                Quaternion rot = Quaternion.Euler(0, poi.heading, 0);

                // porti: agganciati alla costa e orientati verso il mare; il resto: spinto dentro terra
                var p2 = new Vector2(p.x, p.z);
                bool onLand = IsOnLand(p);
                var mask = MaskAt(p);
                if (mask != null && (poi.landmark == "porto" || !onLand))
                {
                    // Se il POI parte già in mare, riportalo prima sulla terraferma vicina!
                    if (!onLand) p = FindLandNear(p, mask);
                    if (poi.landmark == "porto" && mask.NearestSea(p, 400f, out Vector3 sea))
                    {
                        Vector3 dir = sea - p; dir.y = 0;
                        if (dir.sqrMagnitude < 0.01f) dir = Vector3.forward;
                        dir.Normalize();
                        Vector3 cand = sea - dir * 5f;
                        p = IsOnLand(cand) ? cand : FindLandNear(cand, mask);
                        rot = Quaternion.LookRotation(dir);
                    }
                }
                else if (poi.landmark == "porto" || !onLand)
                {
                    Vector2 edge = PolygonUtil.ClosestPointOnPolygonEdge(Coast2D, p2, out Vector2 inward);
                    if (poi.landmark == "porto")
                    {
                        p2 = edge + inward * 4f;
                        rot = Quaternion.LookRotation(new Vector3(-inward.x, 0, -inward.y));
                    }
                    else
                    {
                        p2 = edge + inward * (poi.clearRadius + 10f);
                    }
                    Vector3 cand = new Vector3(p2.x, 0, p2.y);
                    p = IsOnLand(cand) ? cand : new Vector3(edge.x + inward.x * 2f, 0, edge.y + inward.y * 2f);
                }

                m_poiPositions[poi.id] = p;
                m_poiRotations[poi.id] = rot;
            }
        }

        Vector3 FindLandNear(Vector3 p, TownLandMask mask)
        {
            for (float r = mask.Cell; r < 300f; r += mask.Cell)
                for (int i = 0; i < 16; i++)
                {
                    Vector3 q = p + Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward * r;
                    if (IsOnLand(q)) return q;
                }
            return p;
        }

        /// <summary>
        /// Terra e riva vere dei paesi di mare (dalla loro maschera e dalla linea di costa di OpenStreetMap): il suolo a
        /// pezzi di terra, cemento e sabbia, e tutt'attorno banchine, scogli e spiagge che scendono in acqua.
        /// </summary>
        void BuildTownLandPatches()
        {
            var materiali = new[] { Materials.TerraRossa, Materials.Piazzale, Materials.Spiaggia };
            var scale = new[] { 0.05f, 0.1f };
            foreach (var mask in m_masks)
            {
                var suoli = new[] { new MeshBuilder(), new MeshBuilder(), new MeshBuilder() };
                TerraPaese.Stendi(mask, (r, c) => NeedsPatch(mask, r, c), suoli);
                // città chiusa da mura: il suolo dei suoi strati è un pezzo a parte, che finisce giusto al filo dei muri
                // (il lungomare no: è terra del paese come il resto, la posa la taglia al filo del muro e la alza)
                var strati = Mura.Di(mask.Center);
                strati.RemoveAll(s => s.genere == Rilievo.Terrapieno.Lungomare);
                var suoloStrati = strati.Count > 0 ? Mura.Suolo(strati) : null;
                var suoloViadotti = strati.Count > 0 ? Mura.SuoloViadotti(strati) : null;
                for (int k = 0; k < suoli.Length; k++)
                {
                    var mb = suoli[k];
                    if (mb.VertexCount == 0) continue;
                    if (k < 2) for (int i = 0; i < mb.uvs.Count; i++) mb.uvs[i] = new Vector2(mb.vertices[i].x, mb.vertices[i].z) * scale[k];
                    Rilievo.Posa(mb, true);
                    // la sabbia sfuma nella terra: nella uv.x quanto è sabbia (Terreno.shader, SPIAGGIA)
                    if (k == 2) for (int i = 0; i < mb.uvs.Count; i++) mb.uvs[i] = new Vector2(mask.Sabbiosa(new Vector2(mb.vertices[i].x, mb.vertices[i].z)), 0f);
                    if (suoloStrati != null)
                    {
                        Mura.Tieni(mb, strati, false);
                        if (k == 1) mb.Unisci(suoloStrati, scale[k]);
                        if (k == 0) mb.Unisci(suoloViadotti, scale[k]);
                    }
                    var go = new GameObject("Terra vera (costa)");
                    go.transform.SetParent(m_root, false);
                    go.isStatic = true;
                    var mesh = mb.ToMesh(go.name);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    go.AddComponent<MeshRenderer>().sharedMaterial = materiali[k];
                    go.AddComponent<MeshCollider>().sharedMesh = mesh;
                }
            }
        }

        /// <summary>La riva di tutta la mappa: nei paesi di mare lungo la costa vera, altrove lungo quella in scala.</summary>
        void BuildShore()
        {
            var terra = new MeshBatcher(m_root, "Terra riva", true);
            var acqua = new MeshBatcher(m_root, "Schiuma", false);
            MeshBuilder Terra(string tipo, Vector2 p) { var mb = terra.Get(Materials.RivaDi(tipo)); mb.posata = true; return mb; }
            MeshBuilder Acqua(Vector2 p) { var mb = acqua.Get(Materials.Schiuma); mb.posata = true; return mb; }
            System.Func<Vector2, MeshBuilder> schiuma = Materials.Schiuma != null ? Acqua : (System.Func<Vector2, MeshBuilder>)null;

            bool Ferma(Vector2 p) => IsOnLand(new Vector3(p.x, 0f, p.y));
            float FuoriDaiPaesi(Vector2 p)
            {
                float d = float.MaxValue;
                foreach (var m in m_masks) d = Mathf.Min(d, m.Fuori(new Vector3(p.x, 0f, p.y)));
                return d;
            }

            var spiagge = new List<Riva.Tratto>();      // tutta la costa: le spiagge si stendono alla fine, tutte insieme
            foreach (var mask in m_masks)
            {
                Riva.Costruisci(mask.Costa, Terra, schiuma, ferma: Ferma);
                spiagge.AddRange(mask.Costa);
                // sul bordo del paese la costa vera e quella in scala possono non incontrarsi: la terra che resta scoperta si chiude con gli scogli
                foreach (var (tratto, dietro) in mask.Raccordi(p => PolygonUtil.Contains(Coast2D, p)))
                {
                    if (Riva.VicinoASpiaggia(tratto, mask.Costa)) tratto.tipo = Riva.Spiaggia;
                    Riva.Costruisci(new List<Riva.Tratto> { tratto }, Terra, schiuma, 1f, dietro, ferma: Ferma);
                    spiagge.Add(tratto);
                }
            }

            // la costa in scala, con la terra a sinistra: fuori dai paesi di mare
            var giro = new List<Vector2>(Coast2D);
            if (PolygonUtil.SignedArea(giro) < 0f) giro.Reverse();
            giro.Add(giro[0]);
            var approdi = new List<Vector2>();
            foreach (var poi in Data.pois)
                if (poi.landmark == "porto" && m_poiPositions.TryGetValue(poi.id, out var c) && MaskAt(c) == null)
                    approdi.Add(PolygonUtil.ClosestPointOnPolygonEdge(Coast2D, new Vector2(c.x, c.z), out _));
            var tratti = Riva.InScala(giro, FuoriDaiPaesi, p => Suolo.Classe(p.x, p.y) == Suolo.Spiaggia ? Riva.Spiaggia : Riva.Scoglio, approdi);
            Riva.Costruisci(tratti, Terra, schiuma, 4f, ferma: Ferma);
            spiagge.AddRange(tratti);
            Spiagge.Costruisci(spiagge, FuoriDaiPaesi, p => DistanceToNearestRoad(p, out _), p => IsInsidePoiClearance(p, 5f),
                p => { var m = MaskAt(new Vector3(p.x, 0f, p.y)); return m != null && m.Sabbiosa(p) > 0.5f; }, Ormeggi(),
                Terra(Riva.Spiaggia, Vector2.zero), schiuma != null ? Acqua(Vector2.zero) : null);
            Spiagge.AcquaBassa(spiagge);
            Lidi.Posa(spiagge, m_root, OsmTownBuilder.Lib(Materials), p => DistanceToNearestRoad(p, out _),
                p => IsInsidePoiClearance(p, 5f) || CasaSullaSpiaggia(p, spiagge), p => MaskAt(new Vector3(p.x, 0f, p.y)));
            m_caseSpiaggia = null;
            Bagnanti.Avvia(this);
            terra.Flush();
            acqua.Flush();
            MeshBatcher.BakePendingColliders();
        }

        /// <summary>Dove galleggiano le barche dei porti veri, ormeggiate e guidabili.</summary>
        List<Vector2> Ormeggi()
        {
            var l = new List<Vector2>();
            foreach (var t in m_osmTowns)
            {
                var c = m_townCenters[t.Key];
                if (t.Value.barche != null)
                    for (int i = 0; i + 4 < t.Value.barche.Count; i += 5) l.Add(new Vector2(c.x + t.Value.barche[i + 1], c.z + t.Value.barche[i + 2]));
                if (t.Value.guidabili != null)
                    foreach (var g in t.Value.guidabili) l.Add(new Vector2(c.x + g.x, c.z + g.y));
            }
            return l;
        }

        List<(Vector2 min, Vector2 max, List<Vector2> poly)> m_caseSpiaggia;
        /// <summary>Su una casa dei paesi di mare, o a meno di due metri? Solo quelle vicine a una spiaggia.</summary>
        bool CasaSullaSpiaggia(Vector2 p, List<Riva.Tratto> costa)
        {
            if (m_caseSpiaggia == null)
            {
                m_caseSpiaggia = new List<(Vector2, Vector2, List<Vector2>)>();
                foreach (var mask in m_masks)
                    foreach (var t in m_osmTowns)
                    {
                        if (m_townCenters[t.Key] != mask.Center) continue;
                        foreach (var b in t.Value.buildings)
                        {
                            var poly = new List<Vector2>();
                            Vector2 min = Vector2.one * 1e9f, max = Vector2.one * -1e9f;
                            for (int i = 0; i + 1 < b.points.Count; i += 2)
                            {
                                var q = new Vector2(mask.Center.x + b.points[i], mask.Center.z + b.points[i + 1]);
                                poly.Add(q); min = Vector2.Min(min, q); max = Vector2.Max(max, q);
                            }
                            if (poly.Count > 2 && costa.Exists(x => x.tipo == Riva.Spiaggia && x.punti.Exists(q => (q - min).sqrMagnitude < 6400f)))
                                m_caseSpiaggia.Add((min, max, poly));
                        }
                    }
            }
            return OsmTownBuilder.InsideAnyBuilding(p, m_caseSpiaggia, 2f);
        }

        // dentro il cerchio di un paese di mare la terra è SOLO quella della maschera (costa vera): il terreno in scala
        // si ferma al cerchio e le toppe della maschera lo superano di MaskOverlap, così al bordo non restano buchi
        const float MaskOverlap = 8f;

        bool NeedsPatch(TownLandMask mask, int row, int col)
        {
            if (!mask.IsLandCell(row, col)) return false;
            return mask.Fuori(mask.CellCenter(row, col)) < MaskOverlap;
        }

        /// <summary>
        /// Aggiunge il triangolo abc (terreno piatto), spezzando il lato più lungo finché tutti i lati sono sotto i 400 m.
        /// I pezzi che cadono dentro il cerchio di un paese di mare vengono scartati (lì disegna la maschera).
        /// </summary>
        void AddSplit(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c)
        {
            float ab = (b - a).sqrMagnitude, bc = (c - b).sqrMagnitude, ca = (a - c).sqrMagnitude;
            float longest = Mathf.Max(ab, Mathf.Max(bc, ca));
            float max = 400f * 400f;
            Vector3 g = (a + b + c) / 3f;
            float rad = Mathf.Sqrt(Mathf.Max((a - g).sqrMagnitude, Mathf.Max((b - g).sqrMagnitude, (c - g).sqrMagnitude)));
            // attorno a uno scavo (fossato) la terra si spezza fino a 3 m, e i pezzi che lo toccano non vengono stesi
            bool scavo = ScavoVicino(new Vector2(g.x - rad, g.z - rad), new Vector2(g.x + rad, g.z + rad));
            if (scavo && longest <= ScavoEdge * ScavoEdge
                && (InScavo(new Vector2(g.x, g.z)) || InScavo(new Vector2(a.x, a.z)) || InScavo(new Vector2(b.x, b.z)) || InScavo(new Vector2(c.x, c.z))))
                return;
            if (scavo) max = ScavoEdge * ScavoEdge;
            foreach (var mask in m_masks)
            {
                float d = mask.Fuori(g);
                if (d > rad) continue;          // tutto fuori
                if (d < -rad) return;           // tutto dentro: scartato
                if (longest <= LandBorderEdge * LandBorderEdge)     // a cavallo del bordo, già piccolo
                {
                    if (d < 0f) return;
                    continue;
                }
                max = Mathf.Min(max, LandBorderEdge * LandBorderEdge);   // a cavallo del bordo: va spezzato fino a 16 m
                break;
            }
            if (longest > max)
            {
                // ruota in modo che il lato più lungo sia ab, mantenendo il verso dei triangoli
                if (bc >= ab && bc >= ca) { var t = a; a = b; b = c; c = t; }
                else if (ca >= ab && ca >= bc) { var t = a; a = c; c = b; b = t; }
                Vector3 m = (a + b) * 0.5f;
                AddSplit(mb, a, m, c);
                AddSplit(mb, m, b, c);
                return;
            }
            if (TuttoPieno(a, b, c)) return;   // lontano dalla costa la terra è la griglia del rilievo (BuildLandAndSea)
            mb.triangles.Add(LandVertex(mb, a)); mb.triangles.Add(LandVertex(mb, b)); mb.triangles.Add(LandVertex(mb, c));
        }

        /// <summary>Lato massimo dei triangoli di terra a cavallo del cerchio di un paese di mare (sotto MaskOverlap*2:
        /// la maschera del paese sborda di 8 m e copre lo scalino).</summary>
        const float LandBorderEdge = 16f;
        /// <summary>Lato massimo dei triangoli di terra attorno a uno scavo: il modello copre lo scalino con un bordo di 3,5 m.</summary>
        const float ScavoEdge = 3f;

        /// <summary>Il mare attorno alla terra: un piano trasparente, e sotto il fondale con la collisione (per non cadere nel vuoto).</summary>
        Bounds StendiMare()
        {
            Bounds bounds = new Bounds(Vector3.zero, Vector3.zero);
            foreach (var v in Coast2D) bounds.Encapsulate(new Vector3(v.x, 0, v.y));
            float size = Mathf.Max(bounds.size.x, bounds.size.z) + 6000f;

            var sea = GameObject.CreatePrimitive(PrimitiveType.Plane);
            sea.name = "Mare";
            sea.transform.SetParent(m_root, false);
            sea.transform.position = new Vector3(bounds.center.x, -0.6f, bounds.center.z);
            sea.transform.localScale = new Vector3(size / 10f, 1, size / 10f);
            SafeDestroy(sea.GetComponent<Collider>());
            sea.GetComponent<MeshRenderer>().sharedMaterial = Materials.Mare;

            var seabed = GameObject.CreatePrimitive(PrimitiveType.Cube);
            seabed.name = "Fondale";
            seabed.transform.SetParent(m_root, false);
            seabed.transform.position = new Vector3(bounds.center.x, -3.5f, bounds.center.z);
            seabed.transform.localScale = new Vector3(size, 1f, size);
            seabed.GetComponent<MeshRenderer>().sharedMaterial = Materials.Fondale;
            return bounds;
        }

        // vertici condivisi tra i triangoli della terra (prima 3 per triangolo: 1,8 milioni, 124 MB + la fisica)
        readonly Dictionary<Vector3, int> m_landVerts = new Dictionary<Vector3, int>();
        int LandVertex(MeshBuilder mb, Vector3 p)
        {
            if (m_landVerts.TryGetValue(p, out int i)) return i;
            i = mb.vertices.Count;
            mb.vertices.Add(p);
            mb.normals.Add(Vector3.up);
            mb.uvs.Add(new Vector2(p.x, p.z) * 0.05f);
            m_landVerts[p] = i;
            return i;
        }

        void BuildLandAndSea()
        {
            // terra: poligono della costa triangolato
            var mb = new MeshBuilder();
            foreach (var v in Coast2D)
            {
                mb.vertices.Add(new Vector3(v.x, 0, v.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(v * 0.05f);
            }
            // triangoli lunghi chilometri rendono instabile la fisica: si spezzano finché ogni lato è sotto i 400 m
            var tris = PolygonUtil.Triangulate(Coast2D);
            var coastVerts = new List<Vector3>(mb.vertices);
            mb.Clear();
            m_landVerts.Clear();
            for (int i = 0; i < tris.Count; i += 3)
                AddSplit(mb, coastVerts[tris[i]], coastVerts[tris[i + 1]], coastVerts[tris[i + 2]]);
            m_landVerts.Clear();
            // vicino alla costa: i triangoli della costa tagliati sulle facce del rilievo (via i pezzi nelle celle "piene")
            Rilievo.Posa(mb, true, CellaPiena);

            // pezzi "Terra_..." da 1 km: la camera scarta quelli fuori vista e la fisica lavora su mesh piccole
            var terra = new MeshBatcher(m_root, "Terra", true);
            var suolo = terra.Get(Materials.TerraRossa);   // un materiale solo: i suoli li mescola lo shader (Salento/Terreno)
            suolo.posata = true;
            suolo.vertices.AddRange(mb.vertices); suolo.normals.AddRange(mb.normals); suolo.uvs.AddRange(mb.uvs);
            suolo.triangles.AddRange(mb.triangles);
            if (Rilievo.Caricato)
            {
                // lontano dalla costa: la griglia del rilievo, due triangoli per cella (diagonale sud-ovest / nord-est)
                int nx = Rilievo.Colonne, nz = Rilievo.Righe;
                float cella = Rilievo.Cella;
                var nodo = new int[nx * nz];   // indice del vertice + 1 (0 = non ancora creato)
                int Vertice(int ix, int iz)
                {
                    int k = iz * nx + ix;
                    if (nodo[k] == 0)
                    {
                        float x = Rilievo.X0 + ix * cella, z = Rilievo.Z0 + iz * cella;
                        suolo.vertices.Add(new Vector3(x, Rilievo.Nodo(ix, iz), z));
                        suolo.normals.Add(Rilievo.Normale(x, z));
                        suolo.uvs.Add(new Vector2(x, z) * 0.05f);
                        nodo[k] = suolo.vertices.Count;
                    }
                    return nodo[k] - 1;
                }
                // piazze a più livelli dei paesi interni (Tuglie): le loro celle si tagliano al filo dei muri. In quelli sul mare lo fa BuildTownLandPatches
                var tagliate = Mura.Celle(Rilievo.Terrapieni, (ix, iz) => !CellaPiena(ix, iz) || !Tagliata(ix, iz));
                Rilievo.Posa(tagliate, true);
                suolo.Unisci(tagliate, 0.05f);
                bool Tagliata(int ix, int iz)
                {
                    foreach (var p in Rilievo.Terrapieni) if (Mura.Tocca(p, ix, iz)) return true;
                    return false;
                }
                for (int iz = 0; iz < nz - 1; iz++)
                    for (int ix = 0; ix < nx - 1; ix++)
                    {
                        if (!CellaPiena(ix, iz) || Tagliata(ix, iz)) continue;
                        int so = Vertice(ix, iz), se = Vertice(ix + 1, iz), no = Vertice(ix, iz + 1), ne = Vertice(ix + 1, iz + 1);
                        suolo.triangles.Add(so); suolo.triangles.Add(no); suolo.triangles.Add(ne);
                        suolo.triangles.Add(so); suolo.triangles.Add(ne); suolo.triangles.Add(se);
                    }
            }
            int triTerra = suolo.triangles.Count / 3;
            terra.Flush();
            MeshBatcher.BakePendingColliders();
            Debug.Log($"[Salento] Terra: {triTerra} triangoli, quota massima {Rilievo.Massima:0} m");

            Bounds bounds = StendiMare();

            // Muri sui 4 lati: a est e a sud oltre la fascia di mare navigabile; a nord e a ovest, dove la terra continua, in fondo
            // alla terra. Lì il limite vero è più dentro, la linea di Confine.cs: questi muri fermano solo chi l'ha già passata
            float seaMargin = 1800f;
            float minX = Confine.Attivo ? bounds.min.x - 5f : bounds.min.x - seaMargin;
            float maxX = bounds.max.x + seaMargin;
            float minZ = bounds.min.z - seaMargin;
            float maxZ = bounds.max.z + 5f;
            float ovest = minX, nord = maxZ;
            Confine.Estremi(ref ovest, ref nord);
            PlayableBounds = new Bounds(
                new Vector3((ovest + maxX) * 0.5f, 0f, (minZ + nord) * 0.5f),
                new Vector3(maxX - ovest, 2000f, nord - minZ));

            var walls = new GameObject("Confini");
            walls.transform.SetParent(m_root, false);
            void AddWall(Vector3 center, Vector3 wSize)
            {
                var wc = walls.AddComponent<BoxCollider>();
                wc.center = center;
                wc.size = wSize;
            }
            float spanX = (maxX - minX) + 40f;
            float spanZ = (maxZ - minZ) + 40f;
            // alti abbastanza anche dove il terreno sale (le serre arrivano a ~200 m)
            float wallH = Rilievo.Massima + 110f, wallY = wallH * 0.5f - 10f;
            AddWall(new Vector3((minX + maxX) * 0.5f, wallY, maxZ + 5f), new Vector3(spanX, wallH, 10f)); // Nord
            AddWall(new Vector3((minX + maxX) * 0.5f, wallY, minZ - 5f), new Vector3(spanX, wallH, 10f)); // Sud
            AddWall(new Vector3(maxX + 5f, wallY, (minZ + maxZ) * 0.5f), new Vector3(10f, wallH, spanZ)); // Est
            AddWall(new Vector3(minX - 5f, wallY, (minZ + maxZ) * 0.5f), new Vector3(10f, wallH, spanZ)); // Ovest
        }

        void BuildRoads()
        {
            var batch = new MeshBatcher(m_root, "Strade", false);
            var solido = new MeshBatcher(m_root, "Superstrade", true);   // cavalcavia e cartelli
            var rail = new GameObject("Guard-rail (urto)");
            rail.transform.SetParent(m_root, false);
            var urto = new MeshBatcher(rail.transform, "Guard-rail", true);
            var geometry = LoadRoadGeometry();
            var ferrovia = geometry != null && geometry.TryGetValue("ferrovia", out var binari) ? binari : new List<RoadGeo>();
            m_terrapieni.Clear();
            // tutte le strade già tracciate, per sapere fin dove possono arrivare le scarpate dei ponti
            var vie = new List<(RoadGeo geo, float mezza, string kind, Rect zona)>();
            if (geometry != null)
                foreach (var road in Data.roads)
                    if (geometry.TryGetValue(road.id, out var pezzi))
                        foreach (var g in pezzi)
                        {
                            float mezza = (g.tipo == "rampa" ? 6f : g.tipo == "raccordo" ? new RoadData().width : road.width) * 0.5f;
                            Vector2 min = new Vector2(float.MaxValue, float.MaxValue), max = -min;
                            foreach (var p in g.linea) { var q = new Vector2(p.x, p.z); min = Vector2.Min(min, q); max = Vector2.Max(max, q); }
                            vie.Add((g, mezza, string.IsNullOrEmpty(g.tipo) ? road.kind : g.tipo, Rect.MinMaxRect(min.x - 30f, min.y - 30f, max.x + 30f, max.y + 30f)));
                        }
            // metri liberi attorno a un punto: fino al ciglio delle altre strade e dei binari; dentro i paesi niente
            System.Func<Vector3, float> Posto(RoadGeo sua) => p =>
            {
                var q = new Vector2(p.x, p.z);
                if (IsInsideAnyTown(q)) return 0f;
                float libero = 30f;
                foreach (var v in vie)
                    if (v.geo != sua && v.zona.Contains(q)) libero = Mathf.Min(libero, DistanzaDa(v.geo.linea, p) - v.mezza - 1.2f);
                return libero;
            };
            foreach (var road in Data.roads)
            {
                if (road.kind == "ferrovia")        // non ci passa il traffico
                {
                    foreach (var l in ferrovia)
                    {
                        Roads2D.Add((road, l.linea.ConvertAll(p => new Vector2(p.x, p.z))));
                        Ferrovia.Linea(batch, solido, OsmTownBuilder.Lib(Materials), Materials, l.linea, l.incroci, l.rialzi, Posto(l));
                        for (int i = 0; i + 1 < l.rialzi.Count; i += 2) m_terrapieni.Add((l.linea, 9f, l.rialzi[i], l.rialzi[i + 1] + Ferrovia.Rampa));
                    }
                    continue;
                }
                var pts = new List<Vector3>();
                foreach (var id in road.towns)
                {
                    if (!TryGetPoi(id, out var p, out _))
                    {
                        Debug.LogWarning($"[Salento] Strada {road.id}: tappa '{id}' sconosciuta");
                        continue;
                    }
                    pts.Add(p);
                }
                // curve precalcolate da Tools/genera_minimappa.py (così coincidono con la minimappa)
                // sono già tratti da un paese all'altro, dall'uscita vera di uno a quella dell'altro
                var tratti = geometry != null && geometry.TryGetValue(road.id, out var g) ? g
                    : ClipOutsideOsmTowns(Curvify(pts, Hash(road.id))).ConvertAll(p => new RoadGeo { linea = p });
                // attorno a una superstrada: strade normali che la collegano ai paesi, e rampe a senso unico
                var raccordo = new RoadData { id = road.id, name = road.name, towns = road.towns };
                var rampa = new RoadData { id = road.id, name = road.name, towns = road.towns, kind = "rampa", width = 6f };
                var asse = tratti.Find(t => string.IsNullOrEmpty(t.tipo));
                foreach (var tratto in tratti)
                {
                    var tipo = tratto.tipo == "rampa" ? rampa : tratto.tipo == "raccordo" ? raccordo : road;
                    Roads2D.Add((tipo, tratto.linea.ConvertAll(p => new Vector2(p.x, p.z))));
                    DrivablePieces.Add((tipo, tratto.linea));
                    for (int i = 0; i + 3 < tratto.bordi.Count; i += 4)
                    {
                        float lato = tratto.bordi[i], da = tratto.bordi[i + 2], a = tratto.bordi[i + 3];
                        if (tratto.bordi[i + 1] > 1.5f)
                            Superstrada.GuardRail(batch, urto, Materials, tratto.linea, lato * (tipo.width * 0.5f + 1.3f), da, a);
                        else Muretti.Add((tratto.linea, lato * (tipo.width * 0.5f + 2.5f), da, a));
                    }
                    // rampe e raccordi hanno lo stesso asfalto della superstrada su cui si innestano
                    var asfalto = Materials.AsfaltoDi(tipo == raccordo ? "rampa" : tipo.kind, road.id, out float sotto);
                    for (int i = 0; i + 1 < tratto.ponti.Count; i += 2)
                    {
                        Vector3 sottoIlPonte = Superstrada.Tratto(tratto.linea, tratto.ponti[i], tratto.ponti[i], 100f)[0].c;
                        var via = vie.Find(v => (v.kind == "superstrada" || v.kind == "ferrovia") && v.geo != tratto && DistanzaDa(v.geo.linea, sottoIlPonte) < 8f);
                        Viadotti.Strada(solido, batch, urto, OsmTownBuilder.Lib(Materials), Materials, tratto.linea, tratto.ponti[i], tratto.ponti[i + 1], tipo.width,
                            tipo.kind == "superstrada", via.geo?.linea, via.kind == "ferrovia", Posto(tratto), asfalto);
                        m_terrapieni.Add((tratto.linea, tipo.width + Viadotti.Ingombro, tratto.ponti[i], tratto.ponti[i + 1] + Superstrada.Rampa));
                        Ponti.Add((tratto.linea, tratto.ponti[i], tratto.ponti[i + 1]));
                    }
                    foreach (var piece in tratto.ponti.Count > 0 ? Superstrada.SenzaPonti(tratto.linea, tratto.ponti) : new List<List<Vector3>> { tratto.linea })
                    {
                        // la sterrata passa sotto l'asfalto dove lo incrocia
                        batch.Get(tipo.kind == "sterrata" ? Materials.Sterrato : asfalto).AddRibbon(piece, tipo.width, tipo.kind == "sterrata" ? 0.033f : 0.04f - sotto);
                        if (tipo.kind == "sterrata") continue;
                        // banchina di terra battuta ai lati, mezzeria tratteggiata e linee di bordo continue
                        batch.Get(Materials.Pietrisco).AddRibbon(piece, tipo.width + 2f, 0.025f, true);
                        var vernice = batch.Get(Materials.Faro);
                        if (tipo.kind == "superstrada")
                        {
                            var aperture = new List<(List<Vector3>, float)>();
                            foreach (var t in tratti) if (t != tratto && t.ponti.Count == 0) aperture.Add((t.linea, t.tipo == "rampa" ? 3f : 4.5f));
                            Superstrada.Carreggiate(batch, urto, Materials, piece, tipo.width, aperture);
                            continue;
                        }
                        // le linee delle rampe cominciano dove la rampa si stacca dalla carreggiata
                        System.Func<Vector3, bool> salta = tipo == rampa ? null : SullIncrocio(tratto, vie);
                        bool stacca = tipo == rampa && asse != null;
                        if (stacca) salta = p => DistanzaDa(asse.linea, p) < road.width * 0.5f;
                        else vernice.AddDashes(piece, 0f, 0.15f, 0.046f, 3f, 4.5f, salta);
                        for (int s = -1; s <= 1; s += 2)
                            vernice.AddDashes(piece, s * (tipo.width * 0.5f - 0.35f), 0.15f, 0.046f, stacca ? 3f : 1f, stacca ? 0.05f : 0f, salta);
                    }
                    if (asse != null && tipo == raccordo)
                    {
                        var l = tratto.linea;
                        foreach (bool fine in new[] { false, true })
                            if (Vector3.Distance(fine ? l[l.Count - 1] : l[0], asse.linea[0]) < 1f || Vector3.Distance(fine ? l[l.Count - 1] : l[0], asse.linea[asse.linea.Count - 1]) < 1f)
                                Superstrada.Imbuto(batch.Get(asfalto), l, fine, raccordo.width, road.width);
                    }
                }
            }
            Superstrada.Cartelli(this, solido, Materials);
            var segnali = new MeshBatcher(m_root, "Dettagli", false, 400f);   // si disegnano solo da vicino, come quelli dei paesi
            Segnaletica.FraIPaesi(segnali, Materials);
            segnali.Flush();
            batch.Flush();
            solido.Flush();
            urto.Flush();
            foreach (var mr in rail.GetComponentsInChildren<MeshRenderer>()) mr.enabled = false;
        }

        /// <summary>Dove due strade si incrociano a raso hanno un vertice in comune (Tools/strade_nuove.py): lì niente strisce
        /// sull'asfalto dell'altra. Null se il tratto non ha incroci.</summary>
        static System.Func<Vector3, bool> SullIncrocio(RoadGeo sua, List<(RoadGeo geo, float mezza, string kind, Rect zona)> vie)
        {
            var incroci = new List<(Vector3 dove, List<Vector3> altra, float mezza, Vector3 verso)>();
            foreach (var v in vie)
            {
                if (v.geo == sua || v.kind == "superstrada" || v.kind == "ferrovia" || v.kind == "rampa") continue;
                foreach (var p in sua.linea)
                    if (v.zona.Contains(new Vector2(p.x, p.z)))
                        foreach (var q in v.geo.linea)
                            // dove una comincia e l'altra finisce è la stessa strada che continua
                            if ((p - q).sqrMagnitude < 0.01f && !(Capo(sua.linea, p) && Capo(v.geo.linea, q)))
                            {
                                // se l'altra finisce qui (bivio), la riga sul lato opposto continua
                                var l = v.geo.linea;
                                Vector3 verso = !Capo(l, q) ? Vector3.zero : (l[0] - q).sqrMagnitude < 0.01f ? l[1] - l[0] : l[l.Count - 2] - l[l.Count - 1];
                                incroci.Add((p, l, v.mezza, verso.normalized));
                            }
            }
            if (incroci.Count == 0) return null;
            return p =>
            {
                foreach (var i in incroci)
                    if ((i.dove - p).sqrMagnitude < 900f && Vector3.Dot(p - i.dove, i.verso) > -1f && DistanzaDa(i.altra, p) < i.mezza) return true;
                return false;
            };
        }

        static bool Capo(List<Vector3> linea, Vector3 p) => (linea[0] - p).sqrMagnitude < 0.01f || (linea[linea.Count - 1] - p).sqrMagnitude < 0.01f;

        /// <summary>Muretti a secco lungo le strade: linea, metri dall'asse (positivi a destra), da, a. Li posa CountrysideGenerator.</summary>
        public readonly List<(List<Vector3> line, float lato, float da, float a)> Muretti = new List<(List<Vector3>, float, float, float)>();

        /// <summary>Cavalcavia: linea della strada, metri dall'inizio al centro del ponte, metà luce.</summary>
        public readonly List<(List<Vector3> line, float s, float mezza)> Ponti = new List<(List<Vector3>, float, float)>();

        /// <summary>Terrapieni dei ponti, con le scarpate: linea, larghezza da tenere sgombra, centro e metri per parte.
        /// BuildRoadGrid li conta come strade, così alberi, muretti dei campi e cartelloni restano fuori.</summary>
        readonly List<(List<Vector3> line, float larga, float s, float mezza)> m_terrapieni = new List<(List<Vector3>, float, float, float)>();

        static float DistanzaDa(List<Vector3> line, Vector3 p)
        {
            float best = float.MaxValue;
            for (int i = 1; i < line.Count; i++)
                best = Mathf.Min(best, (PolygonUtil.ClosestPointOnSegment(new Vector2(line[i - 1].x, line[i - 1].z), new Vector2(line[i].x, line[i].z), new Vector2(p.x, p.z)) - new Vector2(p.x, p.z)).magnitude);
            return best;
        }

        /// <summary>
        /// Nei paesi importati da OpenStreetMap la strada extraurbana si ferma al bordo dell'abitato:
        /// dentro ci sono già le vie vere.
        /// </summary>
        List<List<Vector3>> ClipOutsideOsmTowns(List<Vector3> line)
        {
            var circles = new List<(Vector3 c, float r)>();
            foreach (var t in Data.towns)
                if (m_osmTowns.ContainsKey(t.id))
                    circles.Add((m_townCenters[t.id], t.radius * 0.8f));

            var result = new List<List<Vector3>>();
            var current = new List<Vector3>();
            bool prevInside = false;
            Vector3 prevPt = Vector3.zero;
            bool hasPrev = false;
            foreach (var p in line)
            {
                bool inside = false;
                foreach (var circle in circles)
                    if ((p - circle.c).magnitude < circle.r) { inside = true; break; }
                if (inside)
                {
                    if (current.Count > 0) current.Add(p); // chiudi sul bordo in ingresso
                    if (current.Count > 1) result.Add(current);
                    current = new List<Vector3>();
                }
                else
                {
                    if (hasPrev && prevInside && current.Count == 0)
                        current.Add(prevPt); // aggancia sul bordo anche in uscita!
                    current.Add(p);
                }
                prevInside = inside;
                prevPt = p;
                hasPrev = true;
            }
            if (current.Count > 1) result.Add(current);
            return result;
        }

        [System.Serializable]
        class RoadGeo
        {
            public string id;
            /// <summary>Vuoto: la strada stessa. "raccordo": strada normale attaccata a una superstrada. "rampa": di svincolo, a senso unico.</summary>
            public string tipo;
            public List<float> points = new List<float>();
            /// <summary>Cavalcavia: coppie (metri dall'inizio al centro, metà luce).</summary>
            public List<float> ponti = new List<float>();
            /// <summary>Muretti e guard-rail (Tools/bordi_strade.py): lato (-1 sinistra, 1 destra), tipo (1 muretto, 2 guard-rail),
            /// da, a (metri dall'inizio). Dove non c'è niente si può uscire di strada.</summary>
            public List<float> bordi = new List<float>();
            /// <summary>Solo la ferrovia. Passaggi a livello, sette numeri l'uno: x, z, direzione della strada (x, z), larghezza, seno
            /// dell'angolo, tipo (2 = con le sbarre, 1 = croce, 0 = niente). Rialzi: coppie come i ponti, il binario passa sopra.</summary>
            public List<float> incroci = new List<float>(), rialzi = new List<float>();
            [System.NonSerialized] public List<Vector3> linea;
        }
        [System.Serializable] class RoadGeoList { public List<RoadGeo> roads = new List<RoadGeo>(); }

        /// <summary>I tratti di ogni strada (strade.json ha una voce per tratto, più voci con lo stesso id).</summary>
        static Dictionary<string, List<RoadGeo>> LoadRoadGeometry()
        {
            var ta = Resources.Load<TextAsset>("Salento/strade");
            if (ta == null) return null;
            var list = JsonUtility.FromJson<RoadGeoList>(ta.text);
            var result = new Dictionary<string, List<RoadGeo>>();
            foreach (var r in list.roads)
            {
                var pts = new List<Vector3>(r.points.Count / 2);
                for (int i = 0; i + 1 < r.points.Count; i += 2)
                    pts.Add(new Vector3(r.points[i], 0, r.points[i + 1]));
                if (pts.Count < 2) continue;
                if (!result.TryGetValue(r.id, out var tratti)) result[r.id] = tratti = new List<RoadGeo>();
                r.linea = pts;
                tratti.Add(r);
            }
            return result;
        }

        /// <summary>Aggiunge curve morbide fra le tappe: le strade salentine non sono mai dritte (o quasi).</summary>
        List<Vector3> Curvify(List<Vector3> pts, int hash)
        {
            var result = new List<Vector3>();
            for (int i = 0; i < pts.Count - 1; i++)
            {
                Vector3 a = pts[i], b = pts[i + 1];
                float len = Vector3.Distance(a, b);
                int steps = Mathf.Max(2, Mathf.CeilToInt(len / 120f));
                Vector3 side = Vector3.Cross(Vector3.up, (b - a).normalized);
                for (int s = 0; s < steps; s++)
                {
                    float t = (float)s / steps;
                    float wobble = (Mathf.PerlinNoise(hash * 0.013f + i * 3.1f, t * 3f) - 0.5f) * Mathf.Min(len * 0.12f, 250f);
                    wobble *= Mathf.Sin(t * Mathf.PI); // zero agli estremi
                    result.Add(Vector3.Lerp(a, b, t) + side * wobble);
                }
            }
            if (pts.Count > 0) result.Add(pts[pts.Count - 1]);
            return result;
        }

        // ------------------------------------------------------------------ utilità per i generatori

        // segmenti delle strade extraurbane in celle da 200 m: la distanza si cerca ad anelli attorno al punto
        // invece che su tutti i segmenti (era ~90 µs a chiamata, decine di migliaia di chiamate per gli uliveti)
        const float RoadCell = 200f;
        Dictionary<Vector2Int, List<(Vector2 a, Vector2 b, RoadData road)>> m_roadGrid;
        int m_roadGridCount = -1;
        Vector2Int m_roadGridMin, m_roadGridMax;
        float m_roadMaxHalfWidth;

        static Vector2Int RoadCellOf(Vector2 p) => new Vector2Int(Mathf.FloorToInt(p.x / RoadCell), Mathf.FloorToInt(p.y / RoadCell));

        void BuildRoadGrid()
        {
            m_roadGrid = new Dictionary<Vector2Int, List<(Vector2, Vector2, RoadData)>>();
            m_roadGridCount = Roads2D.Count;
            m_roadGridMin = new Vector2Int(int.MaxValue, int.MaxValue);
            m_roadGridMax = new Vector2Int(int.MinValue, int.MinValue);
            m_roadMaxHalfWidth = 0f;
            var tutte = new List<(RoadData road, List<Vector2> line)>(Roads2D);
            foreach (var t in m_terrapieni)
                tutte.Add((new RoadData { id = "terrapieno", width = t.larga }, Superstrada.Tratto(t.line, Mathf.Max(0f, t.s - t.mezza),
                    Mathf.Min(Superstrada.Lunga(t.line), t.s + t.mezza), 1e6f).ConvertAll(z => new Vector2(z.c.x, z.c.z))));
            foreach (var (road, line) in tutte)
            {
                m_roadMaxHalfWidth = Mathf.Max(m_roadMaxHalfWidth, road.width * 0.5f);
                for (int i = 0; i < line.Count - 1; i++)
                {
                    Vector2Int c0 = RoadCellOf(Vector2.Min(line[i], line[i + 1])), c1 = RoadCellOf(Vector2.Max(line[i], line[i + 1]));
                    m_roadGridMin = Vector2Int.Min(m_roadGridMin, c0);
                    m_roadGridMax = Vector2Int.Max(m_roadGridMax, c1);
                    for (int x = c0.x; x <= c1.x; x++)
                        for (int y = c0.y; y <= c1.y; y++)
                        {
                            var k = new Vector2Int(x, y);
                            if (!m_roadGrid.TryGetValue(k, out var l)) m_roadGrid[k] = l = new List<(Vector2, Vector2, RoadData)>();
                            l.Add((line[i], line[i + 1], road));
                        }
                }
            }
        }

        public float DistanceToNearestRoad(Vector2 p, out RoadData road) => DistanceToNearestRoad(p, out road, out _);

        /// <param name="lungo">il tratto di strada più vicino, da un capo all'altro (la sua direzione)</param>
        public float DistanceToNearestRoad(Vector2 p, out RoadData road, out Vector2 lungo)
        {
            lungo = Vector2.zero;
            if (m_roadGrid == null || m_roadGridCount != Roads2D.Count) BuildRoadGrid();
            float best = float.MaxValue;
            road = null;
            if (m_roadGrid.Count == 0) return best;
            var c = RoadCellOf(p);
            // anelli fino a coprire tutta la griglia
            int maxRing = Mathf.Max(Mathf.Max(Mathf.Abs(c.x - m_roadGridMin.x), Mathf.Abs(c.x - m_roadGridMax.x)),
                                    Mathf.Max(Mathf.Abs(c.y - m_roadGridMin.y), Mathf.Abs(c.y - m_roadGridMax.y)));
            for (int ring = 0; ring <= maxRing; ring++)
            {
                // ogni cella dell'anello dista almeno (ring - 1) celle dal punto: oltre, niente può essere più vicino
                if (best + m_roadMaxHalfWidth <= (ring - 1) * RoadCell) break;
                for (int dx = -ring; dx <= ring; dx++)
                    for (int dy = -ring; dy <= ring; dy += (dx == -ring || dx == ring || ring == 0) ? 1 : 2 * ring)   // solo il bordo
                    {
                        if (!m_roadGrid.TryGetValue(new Vector2Int(c.x + dx, c.y + dy), out var segs)) continue;
                        foreach (var s in segs)
                        {
                            float d = (PolygonUtil.ClosestPointOnSegment(s.a, s.b, p) - p).magnitude - s.road.width * 0.5f;
                            if (d < best) { best = d; road = s.road; lungo = s.b - s.a; }
                        }
                    }
            }
            return best;
        }

        List<(Vector2 pos, float radius)> m_clearAreas;
        List<List<Vector2>> m_clearPolys;
        List<(Vector2 min, Vector2 max)> m_clearRiquadri;

        /// <summary>Carreggiate dei paesi OSM, paese per paese (le riempie OsmTownBuilder): per non mettere tavolini in strada.</summary>
        public readonly Dictionary<string, List<(Vector2 a, Vector2 b, float halfW)>> TownRoadSegs =
            new Dictionary<string, List<(Vector2 a, Vector2 b, float halfW)>>();

        // ponytail: scansione lineare, va bene per i pochi controlli dei locali; griglia se diventa un controllo frequente
        public bool IsOnTownRoad(Vector2 p, float margin = 0f)
        {
            foreach (var lista in TownRoadSegs.Values)
            foreach (var s in lista)
            {
                float lim = s.halfW + margin;
                if (p.x < Mathf.Min(s.a.x, s.b.x) - lim || p.x > Mathf.Max(s.a.x, s.b.x) + lim) continue;
                if (p.y < Mathf.Min(s.a.y, s.b.y) - lim || p.y > Mathf.Max(s.a.y, s.b.y) + lim) continue;
                Vector2 ab = s.b - s.a;
                float l2 = ab.sqrMagnitude;
                Vector2 q = l2 > 1e-4f ? s.a + ab * Mathf.Clamp01(Vector2.Dot(p - s.a, ab) / l2) : s.a;
                if ((p - q).sqrMagnitude < lim * lim) return true;
            }
            return false;
        }

        internal static List<Vector2> LeggiSagoma(string testo, Vector3 c)
        {
            var poly = new List<Vector2>();
            if (string.IsNullOrEmpty(testo)) return poly;
            foreach (string voce in testo.Split(';'))
            {
                string[] xz = voce.Split(',');
                if (xz.Length == 2
                    && float.TryParse(xz[0], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float x)
                    && float.TryParse(xz[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float z))
                    poly.Add(new Vector2(c.x + x, c.z + z));
            }
            return poly;
        }

        // ---- scavi (fossati): buchi nel terreno piatto, vedi PoiData.scavo
        List<(List<Vector2> poly, Vector2 min, Vector2 max)> m_scavi;

        void CaricaScavi()
        {
            m_scavi = new List<(List<Vector2>, Vector2, Vector2)>();
            foreach (var poi in Data.pois)
            {
                if (string.IsNullOrEmpty(poi.scavo) || !m_poiPositions.TryGetValue(poi.id, out var c)) continue;
                var poly = LeggiSagoma(poi.scavo, c);
                if (poly.Count < 3) continue;
                Vector2 min = poly[0], max = poly[0];
                foreach (var q in poly) { min = Vector2.Min(min, q); max = Vector2.Max(max, q); }
                m_scavi.Add((poly, min, max));
            }
        }

        /// <summary>Il punto è dentro uno scavo (fossato)?</summary>
        public bool InScavo(Vector2 p)
        {
            if (m_scavi == null) CaricaScavi();
            foreach (var s in m_scavi)
                if (p.x >= s.min.x && p.x <= s.max.x && p.y >= s.min.y && p.y <= s.max.y && PolygonUtil.Contains(s.poly, p))
                    return true;
            return false;
        }

        /// <summary>Il rettangolo (con un margine) tocca il riquadro di uno scavo?</summary>
        public bool ScavoVicino(Vector2 min, Vector2 max, float margine = 0f)
        {
            if (m_scavi == null) CaricaScavi();
            foreach (var s in m_scavi)
                if (max.x + margine >= s.min.x && min.x - margine <= s.max.x && max.y + margine >= s.min.y && min.y - margine <= s.max.y)
                    return true;
            return false;
        }

        public bool IsInsidePoiClearance(Vector2 p, float margin = 0f)
        {
            if (m_clearAreas == null)
            {
                // solo i luoghi che liberano davvero spazio (i 1.500 negozi hanno raggio 0)
                m_clearAreas = new List<(Vector2, float)>();
                foreach (var poi in Data.pois)
                    if (poi.clearRadius > 0)
                    {
                        var c = m_poiPositions[poi.id];
                        m_clearAreas.Add((new Vector2(c.x, c.z), poi.clearRadius));
                    }
                m_clearPolys = new List<List<Vector2>>();
                m_clearRiquadri = new List<(Vector2, Vector2)>();
                foreach (var poi in Data.pois)
                {
                    // anche dentro uno scavo (fossato) non vanno alberi, arredi ed edifici automatici
                    foreach (string sagoma in new[] { poi.clearArea, poi.scavo })
                    {
                        if (string.IsNullOrEmpty(sagoma)) continue;
                        var poly = LeggiSagoma(sagoma, m_poiPositions[poi.id]);
                        if (poly.Count < 3) continue;
                        m_clearPolys.Add(poly);
                        Vector2 lo = poly[0], hi = poly[0];
                        foreach (var q in poly) { lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q); }
                        m_clearRiquadri.Add((lo, hi));
                    }
                }
            }
            foreach (var area in m_clearAreas)
                if ((area.pos - p).magnitude < area.radius + margin)
                    return true;
            foreach (var poly in m_clearPolys)      // sagome (clearArea): il margine qui non conta
                if (PolygonUtil.Contains(poly, p))
                    return true;
            return false;
        }

        /// <summary>Prova veloce per un campo o un muretto intero: lo spazio libero di un luogo può arrivare entro r metri da qui?
        /// Se sì, si controlla punto per punto con IsInsidePoiClearance (una sagoma può toccare il campo solo di lato).</summary>
        public bool LuogoVicino(Vector2 p, float r)
        {
            if (IsInsidePoiClearance(p, r)) return true;
            foreach (var (min, max) in m_clearRiquadri)
                if (p.x > min.x - r && p.x < max.x + r && p.y > min.y - r && p.y < max.y + r) return true;
            return false;
        }

        Dictionary<Vector2Int, List<Vector2>> m_poiGriglia;

        /// <summary>C'è un luogo (negozio, monumento, stazione...) entro r metri (r fino a 20)?</summary>
        public bool PoiVicino(Vector2 p, float r)
        {
            const float Cella = 20f;
            if (m_poiGriglia == null)
            {
                m_poiGriglia = new Dictionary<Vector2Int, List<Vector2>>();
                foreach (var c in m_poiPositions.Values)
                {
                    var k = new Vector2Int(Mathf.FloorToInt(c.x / Cella), Mathf.FloorToInt(c.z / Cella));
                    if (!m_poiGriglia.TryGetValue(k, out var l)) m_poiGriglia[k] = l = new List<Vector2>();
                    l.Add(new Vector2(c.x, c.z));
                }
            }
            int cx = Mathf.FloorToInt(p.x / Cella), cz = Mathf.FloorToInt(p.y / Cella);
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++)
                    if (m_poiGriglia.TryGetValue(new Vector2Int(cx + dx, cz + dz), out var l))
                        foreach (var q in l)
                            if ((q - p).sqrMagnitude < r * r) return true;
            return false;
        }

        public bool IsInsideAnyTown(Vector2 p, float margin = 0f)
        {
            foreach (var t in Data.towns)
            {
                var c = m_townCenters[t.id];
                if (Zona.Fuori(t.radius, t.lobi, p - new Vector2(c.x, c.z)) < margin)
                    return true;
            }
            return false;
        }

        /// <summary>Metri fuori dal paese (negativo = dentro), in pianta.</summary>
        public float FuoriPaese(TownData t, Vector3 p)
        {
            var c = m_townCenters[t.id];
            return Zona.Fuori(t.radius, t.lobi, new Vector2(p.x - c.x, p.z - c.z));
        }

        /// <summary>Destroy a runtime, DestroyImmediate nell'editor (anteprima della mappa).</summary>
        public static void SafeDestroy(Object o)
        {
            if (o == null) return;
            // Destroy vale a fine frame: un collider resterebbe attivo e fermerebbe i raggi di questo frame
            if (o is Collider c) c.enabled = false;
            if (Application.isPlaying) Destroy(o); else DestroyImmediate(o);
        }

        public static int Hash(string s)
        {
            unchecked
            {
                int h = 23;
                foreach (char ch in s) h = h * 31 + ch;
                return h & 0x7fffffff;
            }
        }
    }
}
