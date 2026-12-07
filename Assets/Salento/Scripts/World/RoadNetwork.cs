using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Rete stradale per il traffico e i pedoni: nodi agli incroci/curve, archi con velocità consigliata.
    /// Unisce le vie vere dei paesi (OpenStreetMap) con i tratti di strada extraurbana.
    /// </summary>
    public class RoadNetwork
    {
        public class Node
        {
            public int id;
            public Vector3 pos;
            public bool inTown;
            public readonly List<(int to, float speed, float width)> edges = new List<(int, float, float)>();
        }

        public readonly List<Node> nodes = new List<Node>();
        /// <summary>Punti sul bordo delle vie dei paesi, per i pedoni: posizione e direzione della via.</summary>
        public readonly List<(Vector3 pos, Vector3 dir, float halfWidth)> sidewalks = new List<(Vector3, Vector3, float)>();

        readonly Dictionary<Vector2Int, int> m_byKey = new Dictionary<Vector2Int, int>();
        // griglia per cercare velocemente i nodi vicini a un punto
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
                    net.AddPolyline(pts, TownSpeed(way.kind), way.width, true);
                }
            }

            // 2) strade extraurbane: tratti fuori dai paesi, agganciati alla via di paese più vicina
            foreach (var piece in world.DrivablePieces)
            {
                var road = piece.road;
                var line = piece.line;
                float speed = road.kind == "statale" ? 20f : road.kind == "sterrata" ? 9f : 16f;
                // via i punti troppo fitti (le curve hanno un punto ogni ~120 m: vanno bene così)
                net.AddPolyline(line, speed, road.width, false);
                net.LinkEndToTown(line[0], 140f);
                net.LinkEndToTown(line[line.Count - 1], 140f);
            }

            Debug.Log($"[Salento] Rete stradale: {net.nodes.Count} nodi, {net.sidewalks.Count} punti di marciapiede");
            return net;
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

        void Link(int a, int b, float speed, float width)
        {
            if (a == b) return;
            foreach (var e in nodes[a].edges) if (e.to == b) return;
            nodes[a].edges.Add((b, speed, width));
            nodes[b].edges.Add((a, speed, width));
        }

        void AddPolyline(List<Vector3> pts, float speed, float width, bool inTown)
        {
            int prev = NodeAt(pts[0], inTown);
            for (int i = 1; i < pts.Count; i++)
            {
                int cur = NodeAt(pts[i], inTown);
                Link(prev, cur, speed, width);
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
            if (best >= 0) Link(from, best, 8f, 7f);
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
