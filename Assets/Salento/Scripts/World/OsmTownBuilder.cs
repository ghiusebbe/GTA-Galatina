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

            var buildingPolys = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            var stili = mats.CaseStili;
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
                Vector2 bmin = new Vector2(float.MaxValue, float.MaxValue), bmax = new Vector2(float.MinValue, float.MinValue);
                foreach (var p in pts)
                {
                    var q = new Vector2(p.x, p.z);
                    poly2.Add(q);
                    bmin = Vector2.Min(bmin, q);
                    bmax = Vector2.Max(bmax, q);
                }
                buildingPolys.Add((bmin, bmax, poly2));
                bool replaced = false;
                foreach (var spot in prefabSpots)
                    if (PolygonUtil.Contains(poly2, spot)) { replaced = true; break; }
                if (replaced) continue;

                bool isChurch = b.kind == "church" || b.kind == "basilica" || b.kind == "cathedral" || b.kind == "chapel";
                bool isIndustrial = b.kind == "industrial" || b.kind == "warehouse";
                float distNorm = (c2 - new Vector2(center.x, center.z)).magnitude / radius;
                float h;
                if (b.height > 0) h = b.height;
                else if (isChurch) h = b.kind == "chapel" ? 9f : b.kind == "basilica" ? 20f : 15f;
                else if (b.levels > 0) h = b.levels * 3.7f;
                else
                {
                    // senza dati: nel centro storico più case a due piani, in periferia quasi tutte a uno
                    int floors = R() < Mathf.Lerp(0.6f, 0.2f, distNorm) ? 2 : 1;
                    h = floors * 3.7f + R() * 0.5f;
                }

                if (isChurch || isIndustrial)
                {
                    Material mat = isChurch ? mats.PietraLeccese : mats.Lastrico;
                    Extrude(buildings.Get(mat), pts, h, true);
                    if (isChurch)
                    {
                        // cornice aggettante in pietra sulle chiese secondarie
                        ExtrudeCornice(props.Get(mats.PietraLeccese), pts, h - 0.18f, 0.28f, 0.24f);
                        // piccolo campanile a vela sul colmo
                        props.Get(mats.PietraLeccese).AddBox(new Vector3(centroid.x, h, centroid.z), new Vector3(1.6f, 2.2f, 0.5f), 0f);
                    }
                    else
                    {
                        Extrude(props.Get(mats.Lastrico), pts, 0.45f, false, h);
                    }
                }
                else
                {
                    // centro storico: più probabilità di facciate in pietra leccese e ocra
                    var stile = (distNorm < 0.35f && R() < 0.22f)
                        ? stili[stili.Length - 1]
                        : stili[rng.Next(stili.Length)];
                    BuildSalentoBuilding(buildings, props, mats, pts, centroid, h, distNorm < 0.55f, stile, rng);
                }
            }

            // --- lampioni stradali lungo le vie principali del centro (mai dentro gli edifici)
            PlaceStreetLamps(world, data, center, shift, buildingPolys, props, mats);
        }

        /// <summary>
        /// Edificio secondario salentino dettagliato: facciate texturizzate a campate intere (piano terra con zoccolo,
        /// portone ad arco e finestra ferrata; piani superiori con persiane verdi/legno e marcapiano), tetto a lastrico,
        /// cornicione in pietra leccese, parapetto ("pàramu"), balconi 3D con ringhiera in ferro e camini.
        /// </summary>
        static void BuildSalentoBuilding(MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats,
            List<Vector3> footprint, Vector3 centroid, float height, bool historic,
            SalentoMaterials.BuildingStyle stile, System.Random rng)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            if (footprint.Count < 3) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;

            const float FloorH = 3.7f;
            float groundH = Mathf.Min(height, FloorH);
            float upperH = height - groundH;
            int upperFloors = upperH > 1.2f ? Mathf.Max(1, Mathf.RoundToInt(upperH / FloorH)) : 0;

            var mbGround = buildings.Get(stile.Ground);
            var mbUpper = buildings.Get(stile.Upper);
            var mbPlain = buildings.Get(stile.Plain);
            var mbStone = props.Get(mats.PietraLeccese);
            var mbIron = props.Get(mats.Ferro);

            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 edge = b - a;
                float len = edge.magnitude;
                if (len < 0.05f) continue;

                // piano terra: su lati >= 2.8 m usa la facciata con portone/finestra a campate intere (1 campata = 3.8 m = 0.5 u)
                if (len >= 2.8f)
                {
                    int bays = Mathf.Max(1, Mathf.RoundToInt(len / 3.8f));
                    float uOff = (rng.Next(2) == 0) ? 0f : 0.5f;
                    mbGround.QuadUV(a, a + Vector3.up * groundH, b + Vector3.up * groundH, b,
                        uOff, uOff + bays * 0.5f, 0f, groundH / FloorH);
                }
                else
                {
                    mbPlain.QuadUV(a, a + Vector3.up * groundH, b + Vector3.up * groundH, b,
                        0f, len * 0.25f, 0f, groundH * 0.25f);
                }

                // piani superiori
                if (upperH > 0.2f)
                {
                    Vector3 a1 = a + Vector3.up * groundH, b1 = b + Vector3.up * groundH;
                    Vector3 up = Vector3.up * upperH;
                    if (len >= 2.6f && upperFloors > 0)
                    {
                        int bays = Mathf.Max(1, Mathf.RoundToInt(len / 3.8f));
                        float uOff = (rng.Next(2) == 0) ? 0f : 0.5f;
                        mbUpper.QuadUV(a1, a1 + up, b1 + up, b1,
                            uOff, uOff + bays * 0.5f, 0f, upperFloors);
                    }
                    else
                    {
                        mbPlain.QuadUV(a1, a1 + up, b1 + up, b1,
                            0f, len * 0.25f, 0f, upperH * 0.25f);
                    }
                }

                // balcone 3D salentino al primo piano sui fronti principali (pietra leccese + mensole + ringhiera in ferro)
                if (upperFloors >= 1 && len >= 5.2f && rng.NextDouble() < (historic ? 0.45 : 0.28))
                {
                    Vector3 dir = edge / len;
                    Vector3 outward = Vector3.Cross(Vector3.up, dir).normalized;
                    float yaw = Mathf.Atan2(outward.x, outward.z) * Mathf.Rad2Deg;
                    Vector3 mid = (a + b) * 0.5f;
                    float bw = Mathf.Min(2.5f, len * 0.42f);
                    const float bd = 0.85f;
                    Vector3 balcBase = mid + outward * (bd * 0.5f) + Vector3.up * (FloorH - 0.14f);
                    // lastra del balcone
                    mbStone.AddBox(balcBase, new Vector3(bw, 0.18f, bd), yaw);
                    // 2 mensole scolpite sotto la lastra
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 corbel = mid + dir * (s * bw * 0.34f) + outward * (bd * 0.36f) + Vector3.up * (FloorH - 0.46f);
                        mbStone.AddBox(corbel, new Vector3(0.18f, 0.34f, bd * 0.72f), yaw);
                    }
                    // ringhiera in ferro battuto (corrimano, fascia bassa, montanti)
                    float railY = FloorH + 0.04f;
                    const float railH = 0.92f;
                    Vector3 frontBar = mid + outward * (bd - 0.05f);
                    mbIron.AddBox(frontBar + Vector3.up * (railY + railH - 0.04f), new Vector3(bw, 0.045f, 0.045f), yaw);
                    mbIron.AddBox(frontBar + Vector3.up * (railY + 0.08f), new Vector3(bw, 0.035f, 0.035f), yaw);
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 sideMid = mid + dir * (s * (bw * 0.5f - 0.03f)) + outward * (bd * 0.5f);
                        mbIron.AddBox(sideMid + Vector3.up * (railY + railH - 0.04f), new Vector3(0.045f, 0.045f, bd), yaw);
                    }
                    int bars = Mathf.Clamp(Mathf.RoundToInt(bw / 0.36f), 4, 8);
                    for (int k = 0; k <= bars; k++)
                    {
                        float t = (float)k / bars - 0.5f;
                        Vector3 post = frontBar + dir * (t * (bw - 0.08f)) + Vector3.up * railY;
                        mbIron.AddBox(post, new Vector3(0.03f, railH, 0.03f), yaw);
                    }
                }
            }

            // tetto piano ("lastrico solare") con texture dedicata e collider
            var mbRoof = buildings.Get(mats.Lastrico);
            int start = mbRoof.vertices.Count;
            foreach (var p in poly)
            {
                mbRoof.vertices.Add(new Vector3(p.x, height, p.y));
                mbRoof.normals.Add(Vector3.up);
                mbRoof.uvs.Add(p * 0.35f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly))
                mbRoof.triangles.Add(start + idx);

            // cornicione aggettante in pietra leccese + parapetto del terrazzo ("pàramu")
            ExtrudeCornice(mbStone, footprint, height - 0.16f, 0.22f, 0.20f);
            Extrude(props.Get(stile.Plain), footprint, 0.55f, false, height + 0.04f);

            // camino salentino sul terrazzo (~35% degli edifici)
            if (rng.NextDouble() < 0.35)
            {
                float ch = 1.15f + (float)rng.NextDouble() * 0.55f;
                Vector3 cpos = new Vector3(centroid.x, height, centroid.z);
                props.Get(stile.Plain).AddBox(cpos, new Vector3(0.65f, ch, 0.65f), 0f);
                mbStone.AddBox(cpos + Vector3.up * ch, new Vector3(0.82f, 0.14f, 0.82f), 0f);
            }
        }

        /// <summary>Cornicione aggettante attorno al perimetro dell'edificio.</summary>
        static void ExtrudeCornice(MeshBuilder mb, List<Vector3> footprint, float baseY, float height, float outset)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            if (footprint.Count < 3) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            for (int i = 0; i < footprint.Count; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % footprint.Count];
                if (!ccw) { var t = a; a = b; b = t; }
                Vector3 edge = b - a;
                float len = edge.magnitude;
                if (len < 0.1f) continue;
                Vector3 dir = edge / len;
                Vector3 outN = Vector3.Cross(Vector3.up, dir).normalized;
                Vector3 center = (a + b) * 0.5f + outN * (outset * 0.5f) + Vector3.up * baseY;
                float yaw = Mathf.Atan2(outN.x, outN.z) * Mathf.Rad2Deg;
                mb.AddBox(center, new Vector3(len + outset * 2f, height, outset), yaw);
            }
        }

        /// <summary>Lampioni stradali in ferro battuto lungo le vie principali e pedonali del paese.</summary>
        static void PlaceStreetLamps(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> buildingPolys, MeshBatcher props, SalentoMaterials mats)
        {
            var mbIron = props.Get(mats.Ferro);
            var mbGlass = props.Get(mats.Vetro);
            var placed = new List<Vector2>();
            const float Spacing = 30f;
            const float MinDistSq = 22f * 22f;

            foreach (var way in data.ways)
            {
                if (way.kind != "pedestrian" && way.kind != "residential" && way.kind != "tertiary" && way.kind != "secondary")
                    continue;
                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;

                float acc = Spacing * 0.5f;
                int sideSign = 1;
                for (int i = 0; i < pts.Count - 1; i++)
                {
                    Vector3 a = pts[i], b = pts[i + 1];
                    float seg = Vector3.Distance(a, b);
                    if (seg < 0.5f) continue;
                    Vector3 dir = (b - a) / seg;
                    Vector3 side = Vector3.Cross(Vector3.up, dir).normalized;
                    float pos = acc;
                    while (pos < seg)
                    {
                        Vector3 p = a + dir * pos + side * (sideSign * (way.width * 0.5f + 0.45f));
                        var p2 = new Vector2(p.x, p.z);
                        if (world.IsOnLand(p) && !world.IsInsidePoiClearance(p2) && !InsideAnyBuilding(p2, buildingPolys))
                        {
                            bool farEnough = true;
                            for (int k = 0; k < placed.Count; k++)
                                if ((placed[k] - p2).sqrMagnitude < MinDistSq) { farEnough = false; break; }
                            if (farEnough)
                            {
                                placed.Add(p2);
                                // palo + braccio + lanterna
                                mbIron.AddCylinder(p, 0.11f, 0.55f, 6, 0.08f);
                                mbIron.AddCylinder(p + Vector3.up * 0.55f, 0.065f, 3.65f, 6, 0.05f);
                                mbIron.AddBox(p + Vector3.up * 4.55f, new Vector3(0.42f, 0.10f, 0.42f), 0f);
                                mbGlass.AddBox(p + Vector3.up * 4.20f, new Vector3(0.32f, 0.36f, 0.32f), 0f);
                                sideSign = -sideSign;
                            }
                        }
                        pos += Spacing;
                    }
                    acc = pos - seg;
                }
            }
        }

        static bool InsideAnyBuilding(Vector2 p, List<(Vector2 min, Vector2 max, List<Vector2> poly)> polys)
        {
            for (int i = 0; i < polys.Count; i++)
            {
                var b = polys[i];
                if (p.x < b.min.x - 0.3f || p.x > b.max.x + 0.3f || p.y < b.min.y - 0.3f || p.y > b.max.y + 0.3f)
                    continue;
                if (PolygonUtil.Contains(b.poly, p)) return true;
            }
            return false;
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
                float len = (b - a).magnitude;
                mb.QuadUV(a + b0, a + b0 + up, b + b0 + up, b + b0, 0f, len * 0.25f, 0f, height * 0.25f);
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
