using System;
using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    // Formato prodotto da Tools/osm_to_salento.py (coordinate in metri reali rispetto al centro del paese, x = est, y = nord).
    [Serializable]
    public class OsmWay
    {
        public string kind;
        public string name;
        public float width = 7f;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmBuilding
    {
        public int levels;
        public float height;
        public string kind;
        public string name;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmArea
    {
        /// <summary>piazza, parco, campo, parcheggio</summary>
        public string kind;
        public string name;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmTownData
    {
        public string town;
        public double centerLat;
        public double centerLon;
        public float radius;
        public List<OsmWay> ways = new List<OsmWay>();
        public List<OsmBuilding> buildings = new List<OsmBuilding>();
        public List<OsmArea> areas = new List<OsmArea>();
        /// <summary>Maschera terra/mare (solo paesi di mare): lato cella in metri, celle per lato, tratti di terra per riga.</summary>
        public float maskCell;
        public int maskSize;
        public List<int> maskRuns = new List<int>();
    }

    /// <summary>
    /// Costruisce un paese a partire dai dati reali di OpenStreetMap: vie, piazze, parchi, binari
    /// e le sagome vere degli edifici (le chiese in pietra leccese e più alte).
    /// </summary>
    public static class OsmTownBuilder
    {
        public static void Build(SalentoWorld world, TownData town, Vector3 center, OsmTownData data,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, int seed)
        {
            var rng = new System.Random(seed);
            System.Func<float> R = () => (float)rng.NextDouble();
            // se il file OSM ha un centro diverso da quello di world.json, riallineiamo
            Vector2 shift = world.Projection.RealMetersBetween(town.lat, town.lon, data.centerLat, data.centerLon);

            // --- piazze, parchi, parcheggi (superfici a terra)
            foreach (var area in data.areas)
            {
                var pts = ToPoints(area.points, center, shift);
                if (pts.Count < 3) continue;
                Material m = area.kind == "piazza" ? mats.Basolato
                    : area.kind == "parcheggio" ? mats.Asfalto : mats.Prato;
                float y = area.kind == "piazza" ? 0.07f : 0.06f;
                Flat(props.Get(m), pts, y);
                if (area.kind == "parco")
                    PlantTrees(world, pts, props, buildings, mats, rng);
            }

            // --- vie e binari
            foreach (var way in data.ways)
            {
                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;
                if (way.kind == "rail")
                {
                    props.Get(mats.Pietrisco).AddRibbon(pts, 3.2f, 0.08f);
                    props.Get(mats.Ferro).AddRibbon(Offset(pts, 0.72f), 0.12f, 0.16f);
                    props.Get(mats.Ferro).AddRibbon(Offset(pts, -0.72f), 0.12f, 0.16f);
                    continue;
                }
                Material m = way.kind == "pedestrian" || way.kind == "footway" || way.kind == "living_street" ? mats.Basolato
                    : way.kind == "track" ? mats.Sterrato : mats.Asfalto;
                props.Get(m).AddRibbon(pts, way.width, way.kind == "footway" ? 0.045f : 0.05f);
            }

            // --- edifici: le sagome che contengono un monumento con un modello 3D vengono saltate
            var prefabSpots = new List<Vector2>();
            foreach (var poi in world.Data.pois)
                if (world.HasLandmarkPrefab(poi.id) && world.TryGetPoi(poi.id, out var pp, out _))
                    prefabSpots.Add(new Vector2(pp.x, pp.z));

            var palette = mats.CaseColori;
            float radius = data.radius > 0 ? data.radius : town.radius;
            foreach (var b in data.buildings)
            {
                var pts = ToPoints(b.points, center, shift);
                if (pts.Count < 3) continue;

                Vector3 centroid = Vector3.zero;
                foreach (var p in pts) centroid += p;
                centroid /= pts.Count;
                var c2 = new Vector2(centroid.x, centroid.z);
                if (!world.IsOnLand(centroid) || world.IsInsidePoiClearance(c2)) continue;

                var poly2 = new List<Vector2>(pts.Count);
                foreach (var p in pts) poly2.Add(new Vector2(p.x, p.z));
                bool replaced = false;
                foreach (var spot in prefabSpots)
                    if (PolygonUtil.Contains(poly2, spot)) { replaced = true; break; }
                if (replaced) continue;

                bool isChurch = b.kind == "church" || b.kind == "basilica" || b.kind == "cathedral" || b.kind == "chapel";
                float h;
                if (b.height > 0) h = b.height;
                else if (isChurch) h = b.kind == "chapel" ? 9f : b.kind == "basilica" ? 20f : 15f;
                else if (b.levels > 0) h = b.levels * 3.7f;
                else
                {
                    // senza dati: nel centro storico più case a due piani, in periferia quasi tutte a uno
                    float distNorm = (c2 - new Vector2(center.x, center.z)).magnitude / radius;
                    int floors = R() < Mathf.Lerp(0.6f, 0.2f, distNorm) ? 2 : 1;
                    h = floors * 3.7f + R() * 0.7f;
                }

                Material mat = isChurch ? mats.PietraLeccese
                    : (b.kind == "industrial" || b.kind == "warehouse") ? mats.Lastrico
                    : palette[rng.Next(palette.Length)];
                Extrude(buildings.Get(mat), pts, h, true);
                // parapetto della terrazza ("pàramu"): bordo sopra il tetto piano
                if (!isChurch)
                    Extrude(props.Get(mat), pts, 0.5f, false, h);
            }
        }

        static void Flat(MeshBuilder mb, List<Vector3> pts, float y)
        {
            var poly = new List<Vector2>(pts.Count);
            foreach (var p in pts) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f) poly.RemoveAt(poly.Count - 1);
            int start = mb.vertices.Count;
            foreach (var p in poly)
            {
                mb.vertices.Add(new Vector3(p.x, y, p.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(p * 0.25f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mb.triangles.Add(start + idx);
        }

        static void PlantTrees(SalentoWorld world, List<Vector3> pts, MeshBatcher deco, MeshBatcher solid, SalentoMaterials mats, System.Random rng)
        {
            var poly = new List<Vector2>(pts.Count);
            foreach (var p in pts) poly.Add(new Vector2(p.x, p.z));
            Vector2 min = poly[0], max = poly[0];
            foreach (var p in poly) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); }
            int count = Mathf.Clamp(Mathf.RoundToInt((max - min).x * (max - min).y / 120f), 1, 60);
            for (int i = 0; i < count * 3 && count > 0; i++)
            {
                var q = new Vector2(Mathf.Lerp(min.x, max.x, (float)rng.NextDouble()), Mathf.Lerp(min.y, max.y, (float)rng.NextDouble()));
                if (!PolygonUtil.Contains(poly, q)) continue;
                CountrysideGenerator.Pine(deco, solid, mats, new Vector3(q.x, 0, q.y), 7f + (float)rng.NextDouble() * 4f);
                count--;
            }
        }

        static List<Vector3> Offset(List<Vector3> pts, float d)
        {
            var res = new List<Vector3>(pts.Count);
            for (int i = 0; i < pts.Count; i++)
            {
                Vector3 dir = (pts[Mathf.Min(i + 1, pts.Count - 1)] - pts[Mathf.Max(i - 1, 0)]);
                dir.y = 0;
                Vector3 side = Vector3.Cross(Vector3.up, dir.normalized);
                res.Add(pts[i] + side * d);
            }
            return res;
        }

        static List<Vector3> ToPoints(List<float> flat, Vector3 center, Vector2 shift)
        {
            var list = new List<Vector3>(flat.Count / 2);
            for (int i = 0; i + 1 < flat.Count; i += 2)
                list.Add(center + new Vector3(flat[i] + shift.x, 0, flat[i + 1] + shift.y));
            return list;
        }

        public static void Extrude(MeshBuilder mb, List<Vector3> footprint, float height, bool roof = true, float baseY = 0f)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            // rimuovi il punto di chiusura duplicato
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            bool ccw = PolygonUtil.SignedArea(poly) > 0;

            // pareti: per un poligono antiorario (visto dall'alto) l'esterno è a destra di ogni lato; normale = up x (b-a)
            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 up = Vector3.up * height, b0 = Vector3.up * baseY;
                mb.AddQuad(a + b0, a + b0 + up, b + b0 + up, b + b0);
            }

            if (!roof) return;

            // tetto piano
            int start = mb.vertices.Count;
            foreach (var p in poly)
            {
                mb.vertices.Add(new Vector3(p.x, baseY + height, p.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(p * 0.25f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mb.triangles.Add(start + idx);
        }
    }
}
