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
        public float width = 7f;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmBuilding
    {
        public int levels = 1;
        public float height;
        public string kind;
        public List<float> points = new List<float>();
    }

    [Serializable]
    public class OsmTownData
    {
        public string town;
        public double centerLat;
        public double centerLon;
        public List<OsmWay> ways = new List<OsmWay>();
        public List<OsmBuilding> buildings = new List<OsmBuilding>();
    }

    /// <summary>Costruisce un paese a partire dai dati reali di OpenStreetMap (strade + sagome degli edifici).</summary>
    public static class OsmTownBuilder
    {
        public static void Build(SalentoWorld world, TownData town, Vector3 center, OsmTownData data,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, int seed)
        {
            var rng = new System.Random(seed);
            // se il file OSM ha un centro diverso da quello di world.json, riallineiamo
            Vector2 shift = world.Projection.RealMetersBetween(town.lat, town.lon, data.centerLat, data.centerLon);

            foreach (var way in data.ways)
            {
                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;
                Material m = way.kind == "pedestrian" || way.kind == "footway" ? mats.Basolato
                    : way.kind == "track" ? mats.Sterrato : mats.Asfalto;
                props.Get(m).AddRibbon(pts, way.width, 0.05f);
            }

            var palette = mats.CaseColori;
            foreach (var b in data.buildings)
            {
                var pts = ToPoints(b.points, center, shift);
                if (pts.Count < 3) continue;

                Vector3 centroid = Vector3.zero;
                foreach (var p in pts) centroid += p;
                centroid /= pts.Count;
                var c2 = new Vector2(centroid.x, centroid.z);
                if (!world.IsOnLand(centroid) || world.IsInsidePoiClearance(c2)) continue;

                float h = b.height > 0 ? b.height : Mathf.Max(1, b.levels) * 3.6f;
                Material mat = b.kind == "church" || b.kind == "cathedral" ? mats.PietraLeccese : palette[rng.Next(palette.Length)];
                Extrude(buildings.Get(mat), pts, h);
            }
        }

        static List<Vector3> ToPoints(List<float> flat, Vector3 center, Vector2 shift)
        {
            var list = new List<Vector3>(flat.Count / 2);
            for (int i = 0; i + 1 < flat.Count; i += 2)
                list.Add(center + new Vector3(flat[i] + shift.x, 0, flat[i + 1] + shift.y));
            return list;
        }

        public static void Extrude(MeshBuilder mb, List<Vector3> footprint, float height)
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
                Vector3 up = Vector3.up * height;
                mb.AddQuad(a, a + up, b + up, b);
            }

            // tetto piano
            int start = mb.vertices.Count;
            foreach (var p in poly)
            {
                mb.vertices.Add(new Vector3(p.x, height, p.y));
                mb.normals.Add(Vector3.up);
                mb.uvs.Add(p * 0.25f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mb.triangles.Add(start + idx);
        }
    }
}
