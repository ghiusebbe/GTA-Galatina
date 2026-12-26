using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Rete stradale per traffico, IA veicoli e pedoni: nodi agli incroci/curve, archi con velocità,
    /// larghezza e priorità stradale (statale/primary > secondary > residential) e prenotazione anti-deadlock
    /// degli incroci con tetto massimo di durata e zero allocazioni a runtime.
    /// </summary>
    public class RoadNetwork
    {
        public struct Edge
        {
            public int to;
            public float speed;
            public float width;
            public int priority; // 3 = statale/primary, 2 = provinciale/secondary, 1 = residential, 0 = living_street
            public bool unico;      // via a senso unico
            public bool contromano; // il verso vietato: lo usa solo chi insegue o non ha altre uscite
            public bool ztl;        // zona a traffico limitato
            public bool cieca;      // di là non si esce più (vicolo cieco, o senso unico tagliato al bordo del paese)
        }

        public class Node
        {
            public int id;
            public Vector3 pos;
            public bool inTown;
            public bool ponte;   // su un cavalcavia: sotto, a terra, c'è un'altra strada
            public readonly List<Edge> edges = new List<Edge>();

            // Prenotazione leggera dell'incrocio con scadenza massima (anti-scontro e anti-deadlock)
            public int reservedBy;
            public int reservedPriority;
            public float reservedSince;
            public float reservedUntil;

            public bool IsIntersection => edges.Count > 2;
        }

        public readonly List<Node> nodes = new List<Node>();
        /// <summary>Punti sul bordo delle vie dei paesi, per i pedoni: posizione e direzione della via.</summary>
        public readonly List<(Vector3 pos, Vector3 dir, float halfWidth, OsmWay via)> sidewalks = new List<(Vector3, Vector3, float, OsmWay)>();
        readonly HashSet<(int, int, int)> m_svolte = new HashSet<(int, int, int)>();   // vietate: da, incrocio, a

        readonly Dictionary<Vector2Int, int> m_byKey = new Dictionary<Vector2Int, int>();
        readonly Dictionary<Vector2Int, List<int>> m_grid = new Dictionary<Vector2Int, List<int>>();
        readonly List<int> m_randBuf = new List<int>(64);
        const float GridCell = 50f;
        const float MaxReserveHold = 6.5f;

        static readonly HashSet<string> Drivable = new HashSet<string>
        {
            "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street",
            "trunk_link", "primary_link", "secondary_link", "tertiary_link",
        };

        /// <summary>Un tipo di via di OSM dove passano le auto.</summary>
        public static bool Carrabile(string kind) => Drivable.Contains(kind);

        static float TownSpeed(string kind) =>
            kind.StartsWith("primary") || kind.StartsWith("trunk") ? 13f :
            kind.StartsWith("secondary") || kind.StartsWith("tertiary") ? 11f :
            kind == "living_street" ? 5f : 8f; // m/s (8 m/s ≈ 30 km/h)

        static int TownPriority(string kind) =>
            kind.StartsWith("primary") || kind.StartsWith("trunk") ? 3 :
            kind.StartsWith("secondary") || kind.StartsWith("tertiary") ? 2 :
            kind == "living_street" ? 0 : 1;

        public static RoadNetwork Build(SalentoWorld world)
        {
            var net = new RoadNetwork();

            // 1) Vie dei paesi (filtrando eventuali moli/punti finiti in acqua e superstrade dai marciapiedi)
            foreach (var town in world.Data.towns)
            {
                if (!world.TryGetOsmTown(town.id, out var osm)) continue;
                Vector3 c = world.TownCenter(town);
                Vector2 shift = world.Projection.RealMetersBetween(town.lat, town.lon, osm.centerLat, osm.centerLon);
                foreach (var way in osm.ways)
                {
                    if (way.points.Count < 4) continue;
                    var pts = new List<Vector3>(way.points.Count / 2);
                    for (int i = 0; i + 1 < way.points.Count; i += 2)
                        pts.Add(c + new Vector3(way.points[i] + shift.x, 0, way.points[i + 1] + shift.y));

                    bool goodSidewalk = way.kind != "rail" && way.kind != "track"
                        && !way.kind.StartsWith("trunk") && !way.kind.StartsWith("primary");
                    if (goodSidewalk)
                    {
                        for (int i = 0; i < pts.Count - 1; i++)
                        {
                            Vector3 d = pts[i + 1] - pts[i];
                            float len = d.magnitude;
                            if (len < 3f) continue;
                            Vector3 dir = d / len;
                            for (float t = 0; t < len; t += 12f)
                            {
                                Vector3 sp = pts[i] + dir * t;
                                if (world.IsOnLand(sp))
                                    net.sidewalks.Add((Rilievo.A(sp), dir, way.width * 0.5f, way));
                            }
                        }
                    }

                    if (!Drivable.Contains(way.kind)) continue;
                    if (way.senso < 0) pts.Reverse();
                    float v = TownSpeed(way.kind);
                    if (way.limite > 0) v = way.limite <= 50 ? Mathf.Min(v, way.limite / 3.6f) : Mathf.Min(way.limite / 3.6f, 20f);
                    net.AddPolyline(world, pts, v, way.width - way.stalli, TownPriority(way.kind), true, false, way.senso != 0, way.ztl != 0);
                }
                // sotto i viadotti la via continua; i capi stanno a un palmo dal fianco: non ci nasce nessuno
                foreach (var w in osm.sottovie)
                {
                    if (!Drivable.Contains(w.kind)) continue;
                    var pts = new List<Vector3>();
                    for (int i = 0; i + 1 < w.points.Count; i += 2) pts.Add(c + new Vector3(w.points[i] + shift.x, 0, w.points[i + 1] + shift.y));
                    net.AddPolyline(world, new List<Vector3> { pts[0], pts[pts.Count - 1] }, TownSpeed(w.kind), w.width, TownPriority(w.kind), true);
                    foreach (var p in new[] { pts[0], pts[pts.Count - 1] }) net.nodes[net.NodeAt(p, true)].ponte = true;
                }
                var sv = osm.svolte;
                for (int i = 0; i + 5 < sv.Count; i += 6)
                {
                    int N(int k) => net.m_byKey.TryGetValue(Chiave(c + new Vector3(sv[k] + shift.x, 0f, sv[k + 1] + shift.y)), out int id) ? id : -1;
                    net.m_svolte.Add((N(i), N(i + 2), N(i + 4)));
                }
            }

            // 2) Strade extraurbane: tratti fuori dai paesi, agganciati solo se sicuri e su terraferma
            foreach (var piece in world.DrivablePieces)
            {
                var road = piece.road;
                var line = Confine.FinoAlCantiere(road, piece.line);      // oltre i lavori in corso non ci va nessuno
                if (line == null || line.Count < 2) continue;
                if (road.kind == "superstrada")
                {
                    // una linea per senso di marcia, unite solo ai capi
                    foreach (var l in new[] { line, new List<Vector3>(Enumerable.Reverse(line)) })
                    {
                        var corsia = Superstrada.Accanto(l, Superstrada.Asse);
                        corsia.Insert(0, l[0]); corsia.Add(l[l.Count - 1]);
                        net.AddPolyline(world, corsia, 25f, Superstrada.Corsie, 3, false, true);
                    }
                    continue;
                }
                if (road.kind == "rampa")
                {
                    net.AddPolyline(world, line, 12f, road.width, 1, false, true);
                    net.AgganciaRampa(line);
                    continue;
                }
                float speed = road.kind == "statale" ? 20f : road.kind == "sterrata" ? 9f : 16f;
                int priority = road.kind == "statale" ? 3 : road.kind == "sterrata" ? 1 : 2;
                net.AddPolyline(world, Superstrada.Accanto(line, 0f), speed, road.width, priority, false);   // un nodo ogni 100 m almeno: lì nasce il traffico
                if (Gym.Attiva) continue;       // lì le strade finiscono dove le ha disegnate chi le ha fatte: il paesino ha già i suoi punti in comune
                net.LinkEndToTown(world, line[0], 90f);
                net.LinkEndToTown(world, line[line.Count - 1], 90f);
            }

            foreach (var p in world.Ponti)
            {
                var l = Superstrada.Accanto(p.line, 0f);
                float tot = Superstrada.Lunga(l), s = 0f;
                for (int i = 0; i < l.Count; i++)
                {
                    if (i > 0) s += Vector3.Distance(l[i - 1], l[i]);
                    if (Mathf.Abs(s - p.s) < p.mezza + Superstrada.Salita(tot, p.s, p.mezza)) net.nodes[net.NodeAt(l[i], false)].ponte = true;
                }
            }
            net.SegnaCieche();
            Debug.Log($"[Salento] Rete stradale: {net.nodes.Count} nodi, {net.sidewalks.Count} punti di marciapiede");
            return net;
        }

        public bool TryGetEdge(int from, int to, out Edge edge)
        {
            if (from >= 0 && from < nodes.Count)
            {
                var edges = nodes[from].edges;
                for (int i = 0; i < edges.Count; i++)
                {
                    if (edges[i].to == to) { edge = edges[i]; return true; }
                }
            }
            edge = default;
            return false;
        }

        /// <summary>
        /// Sceglie il nodo successivo con preferenza realistica per proseguire dritto e su strade di pari/maggiore
        /// priorità (non fa mai inversione a U accidentale finché esiste un'uscita alternativa). Rispetta sensi unici e svolte
        /// vietate, e in zona a traffico limitato entra di rado.
        /// </summary>
        public int PickNextNode(int prev, int cur, System.Random rng)
        {
            if (cur < 0 || cur >= nodes.Count) return 0;
            var node = nodes[cur];
            if (node.edges.Count == 0) return cur;
            if (node.edges.Count == 1) return node.edges[0].to; // vicolo cieco: inversione

            Vector3 inDir = prev >= 0 && prev < nodes.Count ? (node.pos - nodes[prev].pos) : Vector3.forward;
            inDir.y = 0;
            if (inDir.sqrMagnitude > 0.001f) inDir.Normalize();

            bool giaInZtl = TryGetEdge(prev, cur, out var da) && da.ztl;
            float totalW = 0f;
            int chosen = -1, indietro = -1, altro = -1;
            for (int i = 0; i < node.edges.Count; i++)
            {
                var e = node.edges[i];
                if (e.to == prev) { if (!e.contromano) indietro = prev; continue; }
                if (e.contromano || m_svolte.Contains((prev, cur, e.to))) { altro = e.to; continue; }
                if (chosen < 0) chosen = e.to; // primo ramo valido: garantisce di non tornare indietro su Random.value == 1
                Vector3 outDir = nodes[e.to].pos - node.pos;
                outDir.y = 0;
                float align = outDir.sqrMagnitude > 0.001f ? Vector3.Dot(inDir, outDir.normalized) : 0f;
                float w = Mathf.Lerp(0.35f, 3.2f, (align + 1f) * 0.5f) * (0.7f + e.priority * 0.55f);
                if (e.ztl && !giaInZtl) w *= 0.12f;
                if (e.cieca) w *= 0.0001f;   // solo se non c'è altro
                totalW += w;
                float roll = rng == null ? (Random.value * 0.9999f) : (float)rng.NextDouble();
                if (roll * totalW < w) chosen = e.to;
            }
            return chosen >= 0 ? chosen : indietro >= 0 ? indietro : altro >= 0 ? altro : node.edges[0].to;
        }

        /// <summary>
        /// Prenota un incrocio per un veicolo con tetto massimo anti-deadlock (nessun veicolo fermo blocca l'incrocio per sempre)
        /// e nessuna sottrazione anticipata della precedenza durante l'attraversamento.
        /// </summary>
        public bool TryReserveIntersection(int nodeId, int ownerId, int priority, float now, float duration = 3.2f)
        {
            if (nodeId < 0 || nodeId >= nodes.Count) return true;
            var n = nodes[nodeId];
            if (!n.IsIntersection) return true;

            // Se lo stesso veicolo detiene già l'incrocio, può estendere solo entro MaxReserveHold dall'inizio
            if (n.reservedBy == ownerId)
            {
                if (now - n.reservedSince < MaxReserveHold)
                {
                    n.reservedUntil = Mathf.Min(n.reservedSince + MaxReserveHold, now + duration);
                    return true;
                }
                // Scaduto il tetto massimo (veicolo bloccato): libera l'incrocio per sbloccare gli altri
                n.reservedBy = 0;
                return false;
            }

            if (n.reservedBy == 0 || now > n.reservedUntil)
            {
                n.reservedBy = ownerId;
                n.reservedPriority = priority;
                n.reservedSince = now;
                n.reservedUntil = now + duration;
                return true;
            }
            return false;
        }

        public void ReleaseIntersection(int nodeId, int ownerId)
        {
            if (nodeId < 0 || nodeId >= nodes.Count) return;
            var n = nodes[nodeId];
            if (n.reservedBy == ownerId) n.reservedBy = 0;
        }

        static Vector2Int Chiave(Vector3 p) => new Vector2Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.z));

        int NodeAt(Vector3 p, bool inTown)
        {
            var key = Chiave(p);
            if (m_byKey.TryGetValue(key, out int id)) return id;
            id = nodes.Count;
            nodes.Add(new Node { id = id, pos = new Vector3(p.x, Rilievo.Quota(p.x, p.z), p.z), inTown = inTown });   // alla quota del terreno
            m_byKey[key] = id;
            var g = new Vector2Int(Mathf.FloorToInt(p.x / GridCell), Mathf.FloorToInt(p.z / GridCell));
            if (!m_grid.TryGetValue(g, out var list)) m_grid[g] = list = new List<int>();
            list.Add(id);
            return id;
        }

        /// <summary>Il capo di una rampa che sta sulla superstrada si lega al punto più vicino della carreggiata che va dalla
        /// stessa parte (l'altro capo cade già sul vertice della strada che scavalca).</summary>
        void AgganciaRampa(List<Vector3> rampa)
        {
            bool trovata = false;
            for (int capo = 0; capo < 2; capo++)
            {
                Vector3 p = capo == 0 ? rampa[0] : rampa[rampa.Count - 1], d = capo == 0 ? rampa[1] - p : p - rampa[rampa.Count - 2];
                int mio = NodeAt(p, false), best = -1;
                float bestD = 12f;
                foreach (int id in Near(p, 12f))
                {
                    var n = nodes[id];
                    if (id == mio || n.edges.Count == 0 || n.edges[0].priority != 3 || n.inTown) continue;
                    Vector3 q = n.pos - p, dir = nodes[n.edges[0].to].pos - n.pos; q.y = 0f;
                    if (Vector3.Dot(dir, d) > 0f && q.magnitude < bestD) { bestD = q.magnitude; best = id; }
                }
                if (best < 0) continue;
                trovata = true;
                if (capo == 0) Link(best, mio, 12f, 6f, 1, true); else Link(mio, best, 16f, 6f, 1, true);
            }
            if (!trovata) Debug.LogWarning($"[Salento] Rampa senza superstrada vicino a {rampa[0]}");
        }

        /// <summary>senso: solo l'arco a -> b (superstrade, rampe). unico: anche il ritorno, ma segnato contromano.</summary>
        void Link(int a, int b, float speed, float width, int priority, bool senso = false, bool unico = false, bool ztl = false)
        {
            if (a == b) return;
            Arco(nodes[a].edges, new Edge { to = b, speed = speed, width = width, priority = priority, unico = unico, ztl = ztl });
            if (!senso) Arco(nodes[b].edges, new Edge { to = a, speed = speed, width = width, priority = priority, unico = unico, contromano = unico, ztl = ztl });
        }

        /// <summary>Segna gli archi da cui non si esce più senza tornare indietro o andare contromano: lì il traffico si incastrava.</summary>
        void SegnaCieche()
        {
            for (bool cambiato = true; cambiato;)
            {
                cambiato = false;
                for (int a = 0; a < nodes.Count; a++)
                {
                    var edges = nodes[a].edges;
                    for (int i = 0; i < edges.Count; i++)
                    {
                        var e = edges[i];
                        if (e.cieca || e.contromano) continue;
                        bool esce = false;
                        foreach (var x in nodes[e.to].edges) if (x.to != a && !x.contromano && !x.cieca) { esce = true; break; }
                        if (esce) continue;
                        e.cieca = true; edges[i] = e; cambiato = true;
                    }
                }
            }
        }

        static void Arco(List<Edge> edges, Edge e)
        {
            for (int i = 0; i < edges.Count; i++)
            {
                if (edges[i].to != e.to) continue;
                // due vie sullo stesso tratto: vale la più larga e importante, e il verso permesso da una delle due
                var v = edges[i];
                v.speed = Mathf.Max(v.speed, e.speed); v.width = Mathf.Max(v.width, e.width); v.priority = Mathf.Max(v.priority, e.priority);
                v.unico &= e.unico; v.contromano &= e.contromano; v.ztl &= e.ztl;
                edges[i] = v;
                return;
            }
            edges.Add(e);
        }

        void AddPolyline(SalentoWorld world, List<Vector3> pts, float speed, float width, int priority, bool inTown, bool senso = false,
            bool unico = false, bool ztl = false)
        {
            int prev = -1;
            for (int i = 0; i < pts.Count; i++)
            {
                if (world != null && !world.IsOnLand(pts[i])) { prev = -1; continue; }
                int cur = NodeAt(pts[i], inTown);
                if (prev >= 0) Link(prev, cur, speed, width, priority, senso, unico, ztl);
                prev = cur;
            }
        }

        void LinkEndToTown(SalentoWorld world, Vector3 end, float maxDist)
        {
            if (world != null && !world.IsOnLand(end)) return;
            int from = NodeAt(end, false);
            int best = -1;
            float bestD = maxDist;
            foreach (int id in Near(end, maxDist))
            {
                var n = nodes[id];
                if (!n.inTown || n.edges.Count == 0) continue;
                float d = Vector3.Distance(n.pos, end);
                if (d >= bestD) continue;
                // Non creare ponti fantasma sopra il mare
                if (world != null && (!world.IsOnLand(Vector3.Lerp(end, n.pos, 0.5f))
                    || !world.IsOnLand(Vector3.Lerp(end, n.pos, 0.25f))
                    || !world.IsOnLand(Vector3.Lerp(end, n.pos, 0.75f))))
                    continue;
                bestD = d;
                best = id;
            }
            if (best >= 0) Link(from, best, 8f, 7f, 2);
        }

        public IEnumerable<int> Near(Vector3 p, float radius)
        {
            int r = Mathf.CeilToInt(radius / GridCell);
            int gx = Mathf.FloorToInt(p.x / GridCell), gz = Mathf.FloorToInt(p.z / GridCell);
            List<int> list;
            for (int x = gx - r; x <= gx + r; x++)
            for (int z = gz - r; z <= gz + r; z++)
                if (m_grid.TryGetValue(new Vector2Int(x, z), out list))
                    foreach (int id in list)
                        yield return id;
        }

        readonly Dictionary<int, float> m_fin = new Dictionary<int, float>();
        readonly Queue<int> m_daVedere = new Queue<int>();

        /// <summary>Metri di strada da un punto all'altro, coi sensi unici; -1 se non ci si arriva entro 'max'. Costa qualche millesimo di secondo:
        /// si chiede una volta per meta, non ogni fotogramma (la linea sulla mappa la fa <see cref="Percorso"/>).</summary>
        public float Lunghezza(Vector3 da, Vector3 a, float max)
        {
            int inizio = Vicino(da), fine = Vicino(a);
            if (inizio < 0 || fine < 0) return -1f;
            m_fin.Clear();
            m_daVedere.Clear();
            m_fin[inizio] = 0f;
            m_daVedere.Enqueue(inizio);
            float meglio = max;
            while (m_daVedere.Count > 0)
            {
                int id = m_daVedere.Dequeue();
                float qui = m_fin[id];
                foreach (var e in nodes[id].edges)
                {
                    if (e.contromano) continue;
                    float d = qui + (nodes[e.to].pos - nodes[id].pos).magnitude;
                    if (d > meglio || (m_fin.TryGetValue(e.to, out float prima) && prima <= d)) continue;
                    m_fin[e.to] = d;
                    if (e.to == fine) meglio = d;
                    else m_daVedere.Enqueue(e.to);
                }
            }
            return m_fin.TryGetValue(fine, out float metri) ? metri : -1f;
        }

        int Vicino(Vector3 p)
        {
            int meglio = -1; float md = 80f * 80f;
            foreach (int id in Near(p, 80f))
            {
                float d = (nodes[id].pos - p).sqrMagnitude;
                if (d < md && nodes[id].edges.Count > 0) { md = d; meglio = id; }
            }
            return meglio;
        }

        /// <summary>Chi sta in p e va verso 'avanti' ha preso un senso unico al contrario?</summary>
        public bool Contromano(Vector3 p, Vector3 avanti)
        {
            avanti.y = 0f; avanti.Normalize();
            float vietato = 1f, permesso = 1f;                  // quanto è vicina la via, in parti della sua mezza larghezza
            foreach (int id in Near(p, 60f))
                foreach (var e in nodes[id].edges)
                {
                    Vector3 v = nodes[e.to].pos - nodes[id].pos, d = p - nodes[id].pos;
                    v.y = d.y = 0f;
                    float lungo = v.magnitude;
                    if (lungo < 1f) continue;
                    v /= lungo;
                    float t = Vector3.Dot(d, v);
                    if (t < 0f || t > lungo || Vector3.Dot(v, avanti) < 0.75f) continue;
                    float fuori = (d - v * t).magnitude / (e.width * 0.5f + 1f);
                    if (e.contromano) vietato = Mathf.Min(vietato, fuori);
                    else permesso = Mathf.Min(permesso, fuori);
                }
            return vietato < permesso;
        }

        /// <summary>Un nodo collegato a distanza fra min e max da p (zero allocazioni per chiamata).</summary>
        public int RandomNodeAround(Vector3 p, float min, float max, System.Random rng)
        {
            m_randBuf.Clear();
            float minSq = min * min, maxSq = max * max;
            foreach (int id in Near(p, max))
            {
                var n = nodes[id];
                if (n.edges.Count == 0 || n.ponte) continue;   // chi nasce qui si appoggia a terra: sotto il cavalcavia no
                float dSq = (n.pos - p).sqrMagnitude;
                if (dSq >= minSq && dSq <= maxSq) m_randBuf.Add(id);
            }
            return m_randBuf.Count == 0 ? -1 : m_randBuf[rng.Next(m_randBuf.Count)];
        }
    }
}
