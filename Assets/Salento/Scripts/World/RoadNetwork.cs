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
        public readonly List<(Vector3 pos, Vector3 dir, float halfWidth)> sidewalks = new List<(Vector3, Vector3, float)>();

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
                                    net.sidewalks.Add((Rilievo.A(sp), dir, way.width * 0.5f));
                            }
                        }
                    }

                    if (!Drivable.Contains(way.kind)) continue;
                    net.AddPolyline(world, pts, TownSpeed(way.kind), way.width, TownPriority(way.kind), true);
                }
            }

            // 2) Strade extraurbane: tratti fuori dai paesi, agganciati solo se sicuri e su terraferma
            foreach (var piece in world.DrivablePieces)
            {
                var road = piece.road;
                var line = piece.line;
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
        /// priorità (non fa mai inversione a U accidentale finché esiste un'uscita alternativa).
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

            float totalW = 0f;
            int chosen = -1;
            for (int i = 0; i < node.edges.Count; i++)
            {
                var e = node.edges[i];
                if (e.to == prev) continue;
                if (chosen < 0) chosen = e.to; // primo ramo valido: garantisce di non tornare indietro su Random.value == 1
                Vector3 outDir = nodes[e.to].pos - node.pos;
                outDir.y = 0;
                float align = outDir.sqrMagnitude > 0.001f ? Vector3.Dot(inDir, outDir.normalized) : 0f;
                float w = Mathf.Lerp(0.35f, 3.2f, (align + 1f) * 0.5f) * (0.7f + e.priority * 0.55f);
                totalW += w;
                float roll = rng == null ? (Random.value * 0.9999f) : (float)rng.NextDouble();
                if (roll * totalW < w) chosen = e.to;
            }
            return chosen >= 0 ? chosen : node.edges[0].to;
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

        int NodeAt(Vector3 p, bool inTown)
        {
            var key = new Vector2Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.z));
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

        void Link(int a, int b, float speed, float width, int priority, bool senso = false)
        {
            if (a == b) return;
            var edgesA = nodes[a].edges;
            for (int i = 0; i < edgesA.Count; i++)
            {
                if (edgesA[i].to != b) continue;
                // Se il nuovo arco è più largo o ha priorità maggiore, aggiorna i metadati invece di scartarlo
                if (priority > edgesA[i].priority || width > edgesA[i].width)
                {
                    var up = new Edge
                    {
                        to = b,
                        speed = Mathf.Max(edgesA[i].speed, speed),
                        width = Mathf.Max(edgesA[i].width, width),
                        priority = Mathf.Max(edgesA[i].priority, priority)
                    };
                    edgesA[i] = up;
                    var edgesB = nodes[b].edges;
                    for (int j = 0; j < edgesB.Count; j++)
                        if (edgesB[j].to == a) { edgesB[j] = new Edge { to = a, speed = up.speed, width = up.width, priority = up.priority }; break; }
                }
                return;
            }
            edgesA.Add(new Edge { to = b, speed = speed, width = width, priority = priority });
            if (!senso) nodes[b].edges.Add(new Edge { to = a, speed = speed, width = width, priority = priority });
        }

        void AddPolyline(SalentoWorld world, List<Vector3> pts, float speed, float width, int priority, bool inTown, bool senso = false)
        {
            int prev = -1;
            for (int i = 0; i < pts.Count; i++)
            {
                if (world != null && !world.IsOnLand(pts[i])) { prev = -1; continue; }
                int cur = NodeAt(pts[i], inTown);
                if (prev >= 0) Link(prev, cur, speed, width, priority, senso);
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
