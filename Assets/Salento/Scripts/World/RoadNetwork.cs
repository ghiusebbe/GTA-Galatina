using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Rete stradale per traffico, IA veicoli e pedoni: nodi agli incroci/curve, archi con velocità,
    /// larghezza e priorità stradale (statale/primary > secondary > residential) e prenotazione leggera
    /// degli incroci per evitare scontri e ingorghi senza allocazioni a runtime.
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
            public readonly List<Edge> edges = new List<Edge>();

            // Prenotazione leggera dell'incrocio (anti-scontro e anti-deadlock, zero allocazioni)
            public int reservedBy;
            public int reservedPriority;
            public float reservedUntil;

            public bool IsIntersection => edges.Count > 2;
        }

        public readonly List<Node> nodes = new List<Node>();
        /// <summary>Punti sul bordo delle vie dei paesi, per i pedoni: posizione e direzione della via.</summary>
        public readonly List<(Vector3 pos, Vector3 dir, float halfWidth)> sidewalks = new List<(Vector3, Vector3, float)>();

        readonly Dictionary<Vector2Int, int> m_byKey = new Dictionary<Vector2Int, int>();
        readonly Dictionary<Vector2Int, List<int>> m_grid = new Dictionary<Vector2Int, List<int>>();
        const float GridCell = 50f;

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

            // 1) vie dei paesi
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

                    if (way.kind != "rail" && way.kind != "track")
                        for (int i = 0; i < pts.Count - 1; i++)
                        {
                            Vector3 d = pts[i + 1] - pts[i];
                            float len = d.magnitude;
                            if (len < 2f) continue;
                            for (float t = 0; t < len; t += 12f)
                                net.sidewalks.Add((pts[i] + d * (t / len), d / len, way.width * 0.5f));
                        }

                    if (!Drivable.Contains(way.kind)) continue;
                    net.AddPolyline(pts, TownSpeed(way.kind), way.width, TownPriority(way.kind), true);
                }
            }

            // 2) strade extraurbane: tratti fuori dai paesi, agganciati alla via di paese più vicina
            foreach (var piece in world.DrivablePieces)
            {
                var road = piece.road;
                var line = piece.line;
                float speed = road.kind == "statale" ? 20f : road.kind == "sterrata" ? 9f : 16f;
                int priority = road.kind == "statale" ? 3 : road.kind == "sterrata" ? 1 : 2;
                net.AddPolyline(line, speed, road.width, priority, false);
                net.LinkEndToTown(line[0], 140f);
                net.LinkEndToTown(line[line.Count - 1], 140f);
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
        /// priorità (evita che le auto si infilino in continuazione in vicoli stretti a 90°).
        /// </summary>
        public int PickNextNode(int prev, int cur, System.Random rng)
        {
            var node = nodes[cur];
            if (node.edges.Count == 0) return cur;
            if (node.edges.Count == 1) return node.edges[0].to; // vicolo cieco: inversione

            Vector3 inDir = prev >= 0 && prev < nodes.Count ? (node.pos - nodes[prev].pos) : Vector3.forward;
            inDir.y = 0;
            if (inDir.sqrMagnitude > 0.001f) inDir.Normalize();

            float totalW = 0f;
            int chosen = node.edges[0].to;
            for (int i = 0; i < node.edges.Count; i++)
            {
                var e = node.edges[i];
                if (e.to == prev) continue;
                Vector3 outDir = nodes[e.to].pos - node.pos;
                outDir.y = 0;
                float align = outDir.sqrMagnitude > 0.001f ? Vector3.Dot(inDir, outDir.normalized) : 0f;
                // Dritto pesa molto di più di una svolta secca; strade principali pesano di più dei vicoli
                float w = Mathf.Lerp(0.35f, 3.2f, (align + 1f) * 0.5f) * (0.7f + e.priority * 0.55f);
                totalW += w;
                if (rng == null)
                {
                    if (Random.value * totalW < w) chosen = e.to;
                }
                else
                {
                    if ((float)rng.NextDouble() * totalW < w) chosen = e.to;
                }
            }
            return chosen;
        }

        /// <summary>
        /// Prenota un incrocio per un veicolo. Restituisce true se può passare, false se deve dare precedenza.
        /// </summary>
        public bool TryReserveIntersection(int nodeId, int ownerId, int priority, float now, float duration = 3.2f)
        {
            if (nodeId < 0 || nodeId >= nodes.Count) return true;
            var n = nodes[nodeId];
            if (!n.IsIntersection) return true;

            if (n.reservedBy == ownerId || n.reservedBy == 0 || now > n.reservedUntil)
            {
                n.reservedBy = ownerId;
                n.reservedPriority = priority;
                n.reservedUntil = now + duration;
                return true;
            }
            // Chi arriva da una strada a priorità più alta può prendere precedenza solo se l'altra prenotazione è quasi scaduta
            if (priority > n.reservedPriority && now > n.reservedUntil - 1.2f)
            {
                n.reservedBy = ownerId;
                n.reservedPriority = priority;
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
            var key = new Vector2Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.z)); // stesso punto = stesso nodo (incroci OSM)
            if (m_byKey.TryGetValue(key, out int id)) return id;
            id = nodes.Count;
            nodes.Add(new Node { id = id, pos = new Vector3(p.x, 0, p.z), inTown = inTown });
            m_byKey[key] = id;
            var g = new Vector2Int(Mathf.FloorToInt(p.x / GridCell), Mathf.FloorToInt(p.z / GridCell));
            if (!m_grid.TryGetValue(g, out var list)) m_grid[g] = list = new List<int>();
            list.Add(id);
            return id;
        }

        void Link(int a, int b, float speed, float width, int priority)
        {
            if (a == b) return;
            var edgesA = nodes[a].edges;
            for (int i = 0; i < edgesA.Count; i++) if (edgesA[i].to == b) return;
            edgesA.Add(new Edge { to = b, speed = speed, width = width, priority = priority });
            nodes[b].edges.Add(new Edge { to = a, speed = speed, width = width, priority = priority });
        }

        void AddPolyline(List<Vector3> pts, float speed, float width, int priority, bool inTown)
        {
            int prev = NodeAt(pts[0], inTown);
            for (int i = 1; i < pts.Count; i++)
            {
                int cur = NodeAt(pts[i], inTown);
                Link(prev, cur, speed, width, priority);
                prev = cur;
            }
        }

        void LinkEndToTown(Vector3 end, float maxDist)
        {
            int from = NodeAt(end, false);
            int best = -1;
            float bestD = maxDist;
            foreach (int id in Near(end, maxDist))
            {
                var n = nodes[id];
                if (!n.inTown || n.edges.Count == 0) continue;
                float d = Vector3.Distance(n.pos, end);
                if (d < bestD) { bestD = d; best = id; }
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

        /// <summary>Un nodo collegato a distanza fra min e max da p (per far nascere le auto fuori vista).</summary>
        public int RandomNodeAround(Vector3 p, float min, float max, System.Random rng)
        {
            var cands = new List<int>();
            foreach (int id in Near(p, max))
            {
                var n = nodes[id];
                if (n.edges.Count == 0) continue;
                float d = Vector3.Distance(n.pos, p);
                if (d >= min && d <= max) cands.Add(id);
            }
            return cands.Count == 0 ? -1 : cands[rng.Next(cands.Count)];
        }
    }
}
